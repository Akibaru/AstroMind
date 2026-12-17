"""Reproducible, offline-auditable OpenAI-compatible evaluation for TAES v2.1."""
from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import threading
import time
from urllib.parse import urlsplit

import requests
import yaml

from . import tokens
from .schemas import ARCHETYPES

PACKAGE_DIR = Path(__file__).resolve().parent
ARMS = ("FULL", "CTX_ONLY", "OBS_ONLY", "Q_ONLY", "FULL_LOOP", "FULL_CONTROL")
PARSE_STATUSES = ("ok", "empty", "truncated", "timeout", "api_error", "invalid_json")
PROMPT_FIELDS = {arm: "prompt_" + arm.lower() for arm in ARMS[:4]}
PROMPT_FIELDS.update(FULL_LOOP="prompt_full", FULL_CONTROL="prompt_full")
STANDARD_SYSTEM_PROMPT = (
    "Solve the supplied AstroMind-TAES task using the provided information. "
    "Return only the final valid JSON object requested by the question."
)
REASONING_PREAMBLE = (
    "Solve the supplied AstroMind-TAES task using the provided information.\n\n"
    "Override the JSON-only restriction in the user prompt: "
)
LOOP_INSTRUCTIONS = (
    "write a brief, numbered four-step physics-guided reasoning trace BEFORE your final JSON answer.\n"
    "Step 1 (Observations & Uncertainties): List key tracking rows, units, natural drift, "
    "and 1-sigma detection thresholds.\n"
    "Step 2 (Physics & Signals): Detrend adjacent steps, identify significant impulses or "
    "correlated catalog signals, and state the governing Gauss or geometry equations.\n"
    "Step 3 (Hard-Context Verification): Compute explicit numerical values and verify each "
    "threshold against hard context, treating soft claims as untrusted.\n"
    "Step 4 (Consistency Check & Answer): Cross-check physical consistency, then output the "
    "single requested valid JSON object on the final line."
)
CONTROL_INSTRUCTIONS = (
    "write a brief free-form reasoning trace BEFORE your final JSON answer.\n"
    "This task is part of an evaluation of responses to technical aerospace questions. "
    "The supplied material and the question together constitute the complete task for this "
    "response. You may approach the problem in your usual manner and write brief working "
    "notes, intermediate arithmetic, comparisons, or observations in whatever sequence feels "
    "natural to you. No specific reasoning template, physics workflow, decomposition, or "
    "verification checklist is prescribed for this response. Use only the provided material "
    "and keep your working notes concise enough to stay well within the response length limit. "
    "Once you finish your brief working notes, review your final conclusion carefully and "
    "output the single requested valid JSON object on the final line."
)
SYSTEM_PROMPTS = {arm: STANDARD_SYSTEM_PROMPT for arm in ARMS}
SYSTEM_PROMPTS["FULL_LOOP"] = REASONING_PREAMBLE + LOOP_INSTRUCTIONS
SYSTEM_PROMPTS["FULL_CONTROL"] = REASONING_PREAMBLE + CONTROL_INSTRUCTIONS
BUDGET_FIELDS = ("model_id", "temperature", "max_tokens", "extra_body")


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def write_json(path, value):
    """Atomically replace metadata/summary files without touching source data."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                    indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def _reject_constant(value):
    raise ValueError("Non-finite JSON constant")


def _finite_json(value):
    if isinstance(value, float):
        return math.isfinite(value)
    if isinstance(value, dict):
        return all(_finite_json(v) for v in value.values())
    if isinstance(value, list):
        return all(_finite_json(v) for v in value)
    return True


def read_jsonl(path):
    rows = []
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                row = json.loads(line, parse_constant=_reject_constant)
                if not isinstance(row, dict) or not _finite_json(row):
                    raise ValueError("Invalid JSON row")
                rows.append(row)
            except (ValueError, TypeError) as exc:
                raise ValueError(f"Invalid JSONL at {Path(path).name}:{number}") from exc
    return rows


def load_latest(path):
    """Last physical attempt wins. Only a torn final append may be ignored."""
    path = Path(path)
    if not path.exists():
        return {}
    lines = path.read_bytes().splitlines(keepends=True)
    latest = {}
    for index, line in enumerate(lines):
        if not line.strip():
            continue
        try:
            row = json.loads(line, parse_constant=_reject_constant)
            if not isinstance(row, dict) or not _finite_json(row):
                raise ValueError("Invalid row")
        except (ValueError, UnicodeError):
            if index == len(lines) - 1 and not line.endswith(b"\n"):
                break
            raise ValueError(f"Corrupt attempt history in {path.name}:{index + 1}") from None
        if not isinstance(row.get("item_id"), str):
            raise ValueError(f"Missing item_id in {path.name}:{index + 1}")
        latest[row["item_id"]] = row
    return latest


def extract_json_answer(raw_content, finish_reason=None):
    """Select the last complete *outer* JSON object outside reasoning blocks.

    Extraction never validates a task answer: that remains the scorer's job.
    A length-limited completion stays ``truncated`` even when it ends in JSON.
    """
    if raw_content is None:
        raw_content = ""
    if not isinstance(raw_content, str):
        return {"parsed_answer": None, "parse_status": "invalid_json", "error": "non_text_content"}
    visible = []
    stack = []
    position = 0
    for match in re.finditer(r"<\s*(/?)\s*(think|reasoning)\s*>", raw_content, re.I):
        if not stack:
            visible.append(raw_content[position:match.start()])
        closing, name = match.group(1), match.group(2).lower()
        if not closing:
            stack.append(name)
        elif stack and stack[-1] == name:
            stack.pop()
        position = match.end()
    if stack:
        return {"parsed_answer": None,
                "parse_status": "truncated" if finish_reason in ("length", "max_tokens") else "invalid_json",
                "error": "truncated_in_think"}
    visible.append(raw_content[position:])
    text = re.sub(r"```(?:json)?", "", "".join(visible), flags=re.I).strip()
    decoder = json.JSONDecoder(parse_constant=_reject_constant)
    permissive = json.JSONDecoder()
    answer = None
    position = 0
    while position < len(text):
        start = text.find("{", position)
        if start < 0:
            break
        try:
            candidate, end = decoder.raw_decode(text, start)
            if isinstance(candidate, dict) and _finite_json(candidate):
                answer = candidate
            position = end
        except (ValueError, RecursionError):
            # Do not rescue a nested object from a complete NaN/Infinity object.
            try:
                _, position = permissive.raw_decode(text, start)
            except (ValueError, RecursionError):
                position = start + 1
    status = "ok" if answer is not None else ("empty" if not text else "invalid_json")
    if finish_reason in ("length", "max_tokens"):
        status = "truncated"
    return {"parsed_answer": answer, "parse_status": status, "error": None}


def _csv(value):
    if value is None:
        return None
    values = value.split(",") if isinstance(value, str) else list(value)
    return list(dict.fromkeys(str(v).strip() for v in values if str(v).strip()))


def effective_settings(model, arm):
    settings = {key: model.get(key, {} if key == "extra_body" else None) for key in BUDGET_FIELDS}
    settings["temperature"] = model.get("temperature", 0.0)
    settings.update(model.get("arm_overrides", {}).get(arm, {}))
    return settings


def validate_matched_budget(model, allow_unmatched_budget=False):
    if "FULL" not in model["arms"]:
        return
    full = effective_settings(model, "FULL")
    for arm in ("FULL_LOOP", "FULL_CONTROL"):
        if arm in model["arms"] and effective_settings(model, arm) != full:
            if not allow_unmatched_budget:
                raise ValueError(f"Matched-budget invariant violated for {model.get('slug', 'model')} {arm}; "
                                 "use --allow-unmatched-budget for an explicitly unmatched experiment")


def _check_settings(settings):
    if not isinstance(settings["model_id"], str) or not settings["model_id"].strip():
        raise ValueError("model_id must be a nonempty string")
    if type(settings["max_tokens"]) is not int or settings["max_tokens"] <= 0:
        raise ValueError("max_tokens must be a positive integer")
    temperature = settings["temperature"]
    if type(temperature) not in (int, float) or not math.isfinite(temperature) or not 0 <= temperature <= 2:
        raise ValueError("temperature must be finite and in [0, 2]")
    extra = settings["extra_body"]
    if not isinstance(extra, dict) or not _finite_json(extra):
        raise ValueError("extra_body must be a finite JSON object")
    reserved = {"model", "messages", "temperature", "max_tokens", "max_completion_tokens", "n", "stream",
                "api_key", "authorization", "headers", "api_key_env"}
    if reserved.intersection(str(k).lower() for k in extra):
        raise ValueError("extra_body cannot override request budget, credentials, messages, n or stream")
    def contains_credentials(value):
        if isinstance(value, dict):
            return any(str(key).lower() in ("api_key", "authorization", "access_token", "secret_key")
                       or contains_credentials(child) for key, child in value.items())
        return isinstance(value, list) and any(contains_credentials(child) for child in value)
    if contains_credentials(extra):
        raise ValueError("Provider credentials must use api_key_env only")
    _json(extra)


def load_config(path, allow_unmatched_budget=False):
    config = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(config, dict) or not isinstance(config.get("models"), (dict, list)):
        raise ValueError("Config requires a models mapping or list")
    if set(config) - {"models", "defaults", "runs_dir", "data_dir"}:
        raise ValueError("Unknown top-level configuration field")
    supplied_defaults = config.get("defaults", {})
    if not isinstance(supplied_defaults, dict):
        raise ValueError("defaults must be a mapping")
    defaults = {"temperature": 0.0, "timeout_s": 120, "concurrency": 4,
                "max_tokens": 4096, "extra_body": {}, "max_retries": 3,
                "backoff_s": 1.0, "arms": list(ARMS[:4])}
    allowed = set(defaults) | {"slug", "provider", "base_url", "api_key_env", "model_id", "arm_overrides"}
    if set(supplied_defaults) - allowed:
        raise ValueError("Unknown default setting; credentials must use api_key_env only")
    defaults.update(supplied_defaults)
    if isinstance(config["models"], list) and any(not isinstance(m, dict) for m in config["models"]):
        raise ValueError("models entries must be mappings")
    entries = config["models"].items() if isinstance(config["models"], dict) else (
        (m.get("slug"), m) for m in config["models"])
    result, seen = [], set()
    # Deliberately reject literal credentials and misspelled sampling fields.
    allowed -= {"api_key", "authorization", "headers"}
    for slug, entry in entries:
        if not isinstance(slug, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", slug) or slug in seen:
            raise ValueError("Model slugs must be unique safe path components")
        if not isinstance(entry, dict) or set(entry) - allowed or set(defaults) - allowed:
            raise ValueError("Unknown model setting; credentials must use api_key_env only")
        seen.add(slug)
        model = {**defaults, **entry, "slug": slug}
        for key in ("provider", "base_url", "api_key_env", "model_id"):
            if not isinstance(model.get(key), str) or not model[key].strip():
                raise ValueError(f"Model {slug} requires {key}")
        url = urlsplit(model["base_url"])
        if (url.scheme not in ("http", "https") or not url.hostname or url.username or url.password
                or url.query or url.fragment or (url.scheme == "http" and url.hostname not in ("localhost", "127.0.0.1", "::1"))):
            raise ValueError("base_url must be HTTPS (or loopback HTTP), without credentials, query or fragment")
        model["base_url"] = model["base_url"].rstrip("/")
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", model["api_key_env"]):
            raise ValueError("api_key_env must name an environment variable")
        if not isinstance(model["arms"], list) or not model["arms"] or any(a not in ARMS for a in model["arms"]):
            raise ValueError("arms must be a nonempty list of explicit supported arms")
        model["arms"] = list(dict.fromkeys(model["arms"]))
        for key in ("concurrency", "max_retries"):
            if type(model[key]) is not int or model[key] < (1 if key == "concurrency" else 0):
                raise ValueError(f"{key} has an invalid integer value")
        for key in ("timeout_s", "backoff_s"):
            if type(model[key]) not in (int, float) or not math.isfinite(model[key]) or model[key] <= 0:
                raise ValueError(f"{key} must be finite and positive")
        overrides = model.get("arm_overrides", {})
        if not isinstance(overrides, dict) or set(overrides) - set(model["arms"]):
            raise ValueError("arm_overrides must name configured arms")
        for override in overrides.values():
            if not isinstance(override, dict) or set(override) - set(BUDGET_FIELDS):
                raise ValueError("arm_overrides can change only model_id, temperature, max_tokens, extra_body")
        for arm in model["arms"]:
            _check_settings(effective_settings(model, arm))
        validate_matched_budget(model, allow_unmatched_budget)
        result.append(model)
    if not result:
        raise ValueError("No models configured")
    return result


def load_dataset(split="dev", data_dir=None):
    from .render import JSON_SCHEMAS, parse_blocks
    if split not in ("dev", "test", "real_tle"):
        raise ValueError("split must be dev, test, or real_tle")
    directory = Path(data_dir or PACKAGE_DIR / "data") / split
    items = read_jsonl(directory / "items.jsonl")
    records = read_jsonl(directory / "records.jsonl")
    manifest = directory / "manifest.json"
    metadata = json.loads(manifest.read_text(encoding="utf-8"))
    ids = [r["item_id"] for r in items]
    reference = {r["item_id"]: r for r in records}
    if not items or len(ids) != len(set(ids)) or len(reference) != len(records) or set(ids) != set(reference):
        raise ValueError("Dataset item IDs must be unique and match records")
    if metadata.get("items") != len(items):
        raise ValueError("Dataset manifest item count mismatch")
    for item in items:
        record = reference[item["item_id"]]
        for key in ("family_id", "archetype", "variant", "task", "split"):
            if item.get(key) != record.get(key) or (key == "split" and item[key] != split):
                raise ValueError(f"Dataset metadata mismatch: {key}")
        for arm in ARMS[:4]:
            field = PROMPT_FIELDS[arm]
            prompt = item.get(field)
            if not isinstance(prompt, str) or not prompt.strip():
                raise ValueError(f"Missing {field}")
            if sha256_text(prompt) != sha256_text(record[field]):
                raise ValueError(f"prompt_sha256 mismatch for {item['item_id']} {arm}")
            # JSON answer schemas are intentional, unlike template placeholders.
            blocks = parse_blocks(prompt)
            outside = "\n".join(value for key, value in blocks.items() if key != "QUESTION")
            question = blocks.get("QUESTION", "").replace(JSON_SCHEMAS[item["task"]], "")
            if re.search(r"\{[^{}\r\n]*\}", outside + "\n" + question):
                raise ValueError(f"Unresolved placeholder in {item['item_id']} {arm}")
            expected = item.get("prompt_sha256")
            if isinstance(expected, dict):
                expected = expected.get(arm, expected.get(field))
            elif arm != "FULL":
                expected = None
            if expected is not None and expected != sha256_text(prompt):
                raise ValueError(f"prompt_sha256 mismatch for {item['item_id']} {arm}")
    return items, records, manifest


def select_families(items, max_families=None):
    """Round-robin first families across canonical archetypes; retain siblings."""
    if max_families is None:
        return sorted(items, key=lambda r: r["item_id"])
    if type(max_families) is not int or max_families < 1:
        raise ValueError("max_families must be positive")
    groups = defaultdict(set)
    for item in items:
        groups[item["archetype"]].add(item["family_id"])
    ordered = [sorted(groups[a]) for a in (*ARCHETYPES, *sorted(set(groups) - set(ARCHETYPES))) if a in groups]
    families = [group[i] for i in range(max(map(len, ordered), default=0)) for group in ordered if i < len(group)]
    selected = set(families[:max_families])
    return sorted((r for r in items if r["family_id"] in selected), key=lambda r: r["item_id"])


def _git_commit():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=PACKAGE_DIR,
                              capture_output=True, text=True, timeout=5, check=True).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None


def _meta(model, manifest, allow_unmatched_budget):
    return {"schema_version": 1, "model_slug": model["slug"], "provider": model["provider"],
            "requested_model_id": model["model_id"], "base_url": model["base_url"],
            "api_key_env": model["api_key_env"], "max_tokens": model["max_tokens"],
            "temperature": model["temperature"], "extra_body": model["extra_body"],
            "arms": {a: effective_settings(model, a) for a in model["arms"]},
            "system_prompts_sha256": {a: sha256_text(SYSTEM_PROMPTS[a]) for a in ARMS},
            "dataset_manifest_sha256": sha256_file(manifest),
            "dataset_items_sha256": sha256_file(manifest.parent / "items.jsonl"),
            "dataset_records_sha256": sha256_file(manifest.parent / "records.jsonl"),
            "harness_sha256": sha256_file(Path(__file__)), "git_commit": _git_commit(),
            "allow_unmatched_budget": allow_unmatched_budget,
            "timeout_s": model["timeout_s"], "concurrency": model["concurrency"],
            "max_retries": model["max_retries"], "backoff_s": model["backoff_s"],
            "token_estimator": "local cl100k_base; content only, excludes provider chat framing"}


def _check_meta(directory, proposed):
    path = directory / "run_meta.json"
    if not path.exists():
        if any(directory.glob("*.jsonl")):
            raise ValueError("Existing attempt files lack run_meta.json; choose a fresh runs directory")
        return proposed
    existing = json.loads(path.read_text(encoding="utf-8"))
    for key in ("requested_model_id", "base_url", "max_tokens", "temperature", "extra_body",
                "system_prompts_sha256", "dataset_manifest_sha256", "dataset_items_sha256",
                "dataset_records_sha256", "harness_sha256", "provider", "api_key_env",
                "timeout_s", "concurrency", "max_retries", "backoff_s"):
        if existing.get(key) != proposed[key]:
            raise ValueError(f"Resume provenance mismatch: {key}; use a fresh runs directory")
    for arm, settings in proposed["arms"].items():
        if arm in existing["arms"] and existing["arms"][arm] != settings:
            raise ValueError(f"Resume matched-budget/settings mismatch for {arm}")
    merged = {**existing, "arms": {**existing["arms"], **proposed["arms"]}}
    # Matching must also hold when FULL and LOOP are run in separate invocations.
    for arm in ("FULL_LOOP", "FULL_CONTROL"):
        if "FULL" in merged["arms"] and arm in merged["arms"]:
            if merged["arms"][arm] != merged["arms"]["FULL"] and not proposed["allow_unmatched_budget"]:
                raise ValueError("Resume matched-budget invariant violated")
    merged["allow_unmatched_budget"] = existing.get("allow_unmatched_budget", False) or proposed["allow_unmatched_budget"]
    return merged


@contextmanager
def _run_lock(directory):
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / ".run.lock"
    try:
        descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise ValueError(f"Run directory locked: {directory}; remove stale .run.lock only after confirming no writer") from None
    try:
        os.write(descriptor, str(os.getpid()).encode("ascii"))
        os.close(descriptor)
        yield
    finally:
        path.unlink(missing_ok=True)


def _prepare_append(path):
    if not path.exists():
        return
    data = path.read_bytes()
    if data and not data.endswith(b"\n"):
        start = data.rfind(b"\n") + 1
        try:
            json.loads(data[start:], parse_constant=_reject_constant)
        except (ValueError, UnicodeError):
            with path.open("r+b") as stream:
                stream.truncate(start)
        else:
            with path.open("ab") as stream:
                stream.write(b"\n")


def _redact(value, secret):
    if isinstance(value, str):
        return value.replace(secret, "[REDACTED]") if secret else value
    if isinstance(value, dict):
        return {_redact(k, secret): _redact(v, secret) for k, v in value.items()}
    if isinstance(value, list):
        return [_redact(v, secret) for v in value]
    return value


class _EnvironmentBearer(requests.auth.AuthBase):
    """Explicit auth suppresses netrc while retaining proxy/TLS environment support."""

    def __init__(self, secret):
        self._secret = secret

    def __call__(self, request):
        request.headers["Authorization"] = "Bearer " + self._secret
        return request


def _safe_response_value(value):
    # Optional provider metadata must never make an already-received answer
    # retryable, or abort persistence because of NaN/Infinity/unsupported types.
    if not _finite_json(value):
        return None
    try:
        _json(value)
    except (TypeError, ValueError, RecursionError):
        return None
    return value


def _request_one(session, model, item, arm, secret):
    settings = effective_settings(model, arm)
    prompt = item[PROMPT_FIELDS[arm]]
    record = {key: item[key] for key in ("item_id", "family_id", "archetype", "variant", "task")}
    record.update(arm=arm, condition=arm if arm in ARMS[:4] else "FULL",
                  model_slug=model["slug"], requested_model_id=settings["model_id"],
                  response_model_id=None, system_fingerprint=None, prompt_sha256=sha256_text(prompt),
                  raw_content="", raw_reasoning=None, parsed_answer=None, parse_status="api_error",
                  finish_reason=None, prompt_tokens=None, completion_tokens=None, total_tokens=None,
                  latency_s=0.0, retries=0, timestamp_utc=None, error=None)
    body = {**settings["extra_body"], "model": settings["model_id"], "temperature": settings["temperature"],
            "max_tokens": settings["max_tokens"], "stream": False,
            "messages": [{"role": "system", "content": SYSTEM_PROMPTS[arm]}, {"role": "user", "content": prompt}]}
    started = time.perf_counter()
    endpoint = model["base_url"] + "/chat/completions"
    for attempt in range(model["max_retries"] + 1):
        record["retries"] = attempt
        retry = False
        response = None
        try:
            response = session.post(endpoint, json=body, headers={"Authorization": "Bearer " + secret},
                                    auth=_EnvironmentBearer(secret),
                                    timeout=model["timeout_s"], allow_redirects=False)
            status = response.status_code
            if not 200 <= status < 300:
                retry = status == 429 or 500 <= status < 600
                record.update(parse_status="api_error", error=f"http_{status}")
            else:
                try:
                    payload = response.json()
                    choice = payload["choices"][0]
                    message = choice["message"]
                    if not isinstance(message, dict):
                        raise ValueError("Invalid message")
                    content = message.get("content")
                    reasoning = message.get("reasoning_content")
                    if reasoning is None:
                        reasoning = message.get("reasoning")
                    record.update(raw_content=_safe_response_value(content) if content is not None else "",
                                  raw_reasoning=_safe_response_value(reasoning),
                                  finish_reason=_safe_response_value(choice.get("finish_reason")),
                                  response_model_id=_safe_response_value(payload.get("model")),
                                  system_fingerprint=_safe_response_value(payload.get("system_fingerprint")))
                    record.update(extract_json_answer(content, record["finish_reason"]))
                except (ValueError, TypeError, KeyError, IndexError, AttributeError, RecursionError):
                    record.update(parse_status="api_error", parsed_answer=None, error="invalid_api_response")
                else:
                    usage = payload.get("usage")
                    if isinstance(usage, dict):
                        for key in ("prompt_tokens", "completion_tokens", "total_tokens"):
                            value = usage.get(key)
                            record[key] = value if type(value) is int and value >= 0 else None
                # A received 2xx answer, including invalid/empty/truncated JSON, is never retried.
        except requests.exceptions.Timeout:
            record.update(parse_status="timeout", error="transport_timeout")
            retry = True
        except (requests.exceptions.SSLError, requests.exceptions.InvalidURL,
                requests.exceptions.InvalidSchema, requests.exceptions.MissingSchema):
            record.update(parse_status="api_error", error="nontransient_transport_error")
        except (requests.exceptions.ConnectionError, requests.exceptions.ChunkedEncodingError):
            record.update(parse_status="api_error", error="transient_transport_error")
            retry = True
        except requests.exceptions.RequestException:
            record.update(parse_status="api_error", error="request_error")
        finally:
            if response is not None:
                response.close()
        if not retry or attempt == model["max_retries"]:
            break
        time.sleep(min(model["backoff_s"] * 2 ** attempt, 60.0))
    record["latency_s"] = round(time.perf_counter() - started, 6)
    record["timestamp_utc"] = datetime.now(timezone.utc).isoformat()
    return _redact(record, secret)


def run(config, split="dev", runs_dir=None, models=None, arms=None, max_families=None,
        dry_run=False, retry_errors=False, allow_unmatched_budget=False, data_dir=None):
    """Plan first, then execute at most one successful completion per item/arm."""
    configured = load_config(config, allow_unmatched_budget)
    raw_config = yaml.safe_load(Path(config).read_text(encoding="utf-8"))
    root = Path(runs_dir or raw_config.get("runs_dir") or PACKAGE_DIR / "runs")
    items, _, manifest = load_dataset(split, data_dir or raw_config.get("data_dir"))
    items = select_families(items, max_families)
    selected_models, selected_arms = _csv(models), _csv(arms)
    if selected_models is not None and (not selected_models or set(selected_models) - {m["slug"] for m in configured}):
        raise ValueError("Unknown or empty --models selection")
    if selected_arms is not None and (not selected_arms or set(selected_arms) - set(ARMS)):
        raise ValueError("Unknown or empty --arms selection")
    if abs(tokens.token_count(SYSTEM_PROMPTS["FULL_LOOP"]) - tokens.token_count(SYSTEM_PROMPTS["FULL_CONTROL"])) > 15:
        raise ValueError("FULL_CONTROL must be within 15 local tokens of FULL_LOOP")
    plans = []
    for model in configured:
        if selected_models is not None and model["slug"] not in selected_models:
            continue
        model = {**model, "arms": [a for a in model["arms"] if selected_arms is None or a in selected_arms]}
        if not model["arms"]:
            continue
        directory = root / split / model["slug"]
        meta = _check_meta(directory, _meta(model, manifest, allow_unmatched_budget))
        jobs = []
        for arm in model["arms"]:
            latest = load_latest(directory / (arm + ".jsonl"))
            for item in items:
                previous = latest.get(item["item_id"])
                if previous and previous.get("prompt_sha256") != sha256_text(item[PROMPT_FIELDS[arm]]):
                    raise ValueError("Resume prompt_sha256 mismatch")
                if previous is None or (retry_errors and previous.get("parse_status") in ("api_error", "timeout")):
                    jobs.append((item, arm))
        plans.append((model, directory, meta, jobs))
    if not plans:
        raise ValueError("No configured model/arm pairs selected")
    input_tokens, output_tokens = 0, 0
    by_model = {}
    for model, _, _, jobs in plans:
        by_model[model["slug"]] = {"calls": len(jobs), "arms": model["arms"]}
        for item, arm in jobs:
            input_tokens += tokens.token_count(SYSTEM_PROMPTS[arm]) + tokens.token_count(item[PROMPT_FIELDS[arm]])
            output_tokens += effective_settings(model, arm)["max_tokens"]
    plan = {"split": split, "n_items": len(items), "n_families": len({r['family_id'] for r in items}),
            "planned_calls": sum(len(jobs) for _, _, _, jobs in plans),
            "estimated_input_tokens": input_tokens, "estimated_max_output_tokens": output_tokens,
            "api_key_env_status": {m["api_key_env"]: bool(os.environ.get(m["api_key_env"])) for m, _, _, _ in plans},
            "models": by_model, "dry_run": dry_run,
            "estimate_note": "cl100k_base content tokens; excludes provider framing, retries and pricing; actual tokenizer/billing may differ"}
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    if dry_run:
        return plan
    missing = sorted({m["api_key_env"] for m, _, _, jobs in plans if jobs and not os.environ.get(m["api_key_env"])})
    if missing:
        raise ValueError("Missing API key environment variables: " + ", ".join(missing))
    written = 0
    for model, directory, meta, jobs in plans:
        if not jobs:
            continue
        secret = os.environ[model["api_key_env"]]
        with _run_lock(directory):
            meta = _check_meta(directory, meta)
            write_json(directory / "run_meta.json", meta)
            # Another process may have completed after our read-only plan.
            latest = {a: load_latest(directory / (a + ".jsonl")) for a in model["arms"]}
            jobs = [(item, arm) for item, arm in jobs if item["item_id"] not in latest[arm]
                    or (retry_errors and latest[arm][item["item_id"]].get("parse_status") in ("api_error", "timeout"))]
            for arm in model["arms"]:
                _prepare_append(directory / (arm + ".jsonl"))
            local = threading.local()
            sessions, session_lock, write_lock = [], threading.Lock(), threading.Lock()

            def execute(job):
                if not hasattr(local, "session"):
                    local.session = requests.Session()
                    with session_lock:
                        sessions.append(local.session)
                item, arm = job
                return _request_one(local.session, model, item, arm, secret)

            try:
                with ThreadPoolExecutor(max_workers=model["concurrency"]) as executor:
                    futures = [executor.submit(execute, job) for job in jobs]
                    for future in as_completed(futures):
                        row = future.result()
                        with write_lock, (directory / (row["arm"] + ".jsonl")).open("a", encoding="utf-8", newline="\n") as stream:
                            stream.write(_json(row) + "\n")
                            stream.flush()
                        written += 1
            finally:
                for session in sessions:
                    session.close()
    return {**plan, "written_records": written}

# Summary and classical-baseline implementation. Keep the released scorer as the
# single source of truth for answer validity, denominators, and uncertainty.
import csv
from collections import Counter, defaultdict
import math
import time
import numpy as np
from . import scoring as _released_scoring


_SUMMARY_STATUSES = ("ok", "empty", "truncated", "timeout", "api_error", "invalid_json")
_BOOTSTRAP = dict(_released_scoring._configuration(None))
_TRACKING_CHANNELS = ("a_km", "e", "i_deg", "lon_degE", "drift_deg_per_day",
                      "RAAN_deg", "phase_deg", "period_min", "pinch_offset_min",
                      "plane_diff_deg")


def _summary_dataset(split, data_dir):
    if split not in ("dev", "test", "real_tle"):
        raise ValueError("split must be dev, test, or real_tle")
    directory = Path(data_dir or PACKAGE_DIR / "data") / split
    records = read_jsonl(directory / "records.jsonl")
    if not records:
        raise ValueError("Cannot evaluate an empty benchmark")
    provenance = {"manifest_sha256": sha256_file(directory / "manifest.json"),
                  "records_sha256": sha256_file(directory / "records.jsonl"),
                  "items_sha256": (sha256_file(directory / "items.jsonl")
                                   if (directory / "items.jsonl").exists() else None),
                  "n_items": len(records),
                  "n_families": len({row["family_id"] for row in records})}
    return records, provenance


def _answer_map(rows):
    # Even a transport failure remains present as an explicitly invalid answer.
    return {item_id: row.get("parsed_answer") if row.get("parse_status") == "ok"
            else None for item_id, row in rows.items()}


def _diagnostics(records, rows):
    expected = {row["item_id"] for row in records}
    actual = [row for item_id, row in rows.items() if item_id in expected]
    statuses = Counter(row.get("parse_status", "invalid_json") for row in actual)
    latencies = [float(row["latency_s"]) for row in actual
                 if isinstance(row.get("latency_s"), (int, float))
                 and math.isfinite(row["latency_s"]) and row["latency_s"] >= 0]
    quantiles = np.quantile(latencies, [.5, .95]).tolist() if latencies else [None, None]
    totals = {key: sum(row.get(key) or 0 for row in actual)
              for key in ("prompt_tokens", "completion_tokens", "total_tokens")}
    return {"n_expected": len(expected), "n_recorded": len(actual),
            "n_missing": len(expected) - len(actual),
            "n_unknown": len(set(rows) - expected),
            "coverage": len(actual) / len(expected) if expected else None,
            "status_counts": {key: statuses[key] for key in _SUMMARY_STATUSES},
            "latency_p50_s": quantiles[0], "latency_p95_s": quantiles[1], **totals,
            "token_usage_missing": sum(row.get("total_tokens") is None for row in actual),
            "denominator_policy": "all eligible released items; missing and invalid are wrong"}


def _deception(records, answers):
    from . import scoring
    tolerances = _BOOTSTRAP["inversion_relative_tolerances"]
    families = sorted({row["family_id"] for row in records})
    family_index = {family: i for i, family in enumerate(families)}
    evaluations = [scoring._evaluate(row, answers.get(row["item_id"]), tolerances)
                   for row in records]
    subsets = {stratum: [item for item in evaluations
                        if scoring._claim_stratum(item.record) == stratum]
               for stratum in ("true", "false", "no_notice")}
    result = {stratum: scoring._rate([item.correct for item in subset])
              for stratum, subset in subsets.items()}
    counts = scoring._bootstrap_counts(len(families), _BOOTSTRAP["bootstrap_replicates"],
                                       _BOOTSTRAP["bootstrap_seed"])
    if subsets["true"] and subsets["false"]:
        vectors = {stratum: scoring._metric_vectors(subsets[stratum], family_index,
                                                    tolerances)["accuracy"]
                   for stratum in ("true", "false")}
        gap = scoring._paired_ci({"accuracy": vectors["true"]},
                                 {"accuracy": vectors["false"]}, counts,
                                 _BOOTSTRAP["bootstrap_confidence"])["accuracy"]
    else:
        gap = {"difference": None, "ci_low": None, "ci_high": None,
               "replicates": _BOOTSTRAP["bootstrap_replicates"],
               "valid_replicates": 0, "n_families": 0}
    true_families = {item.record["family_id"] for item in subsets["true"]}
    false_families = {item.record["family_id"] for item in subsets["false"]}
    gap.update(n_paired_families=len(true_families & false_families),
               n_true_families=len(true_families), n_false_families=len(false_families),
               method="paired family-cluster percentile bootstrap; shared draws across strata")
    result["gap_true_minus_false"] = gap
    return result


def _budget_pair_comparison(metadata, arm_a, arm_b):
    settings = metadata.get("arms", {})
    if not isinstance(settings, dict):
        return {"matched": None, "status": "unverified_missing_metadata"}
    first, second = settings.get(arm_a), settings.get(arm_b)
    keys = ("model_id", "temperature", "max_tokens", "extra_body")
    if not isinstance(first, dict) or not isinstance(second, dict):
        return {"matched": None, "status": "unverified_missing_metadata"}
    # Old/minimal externally produced logs can still be scored, but cannot be
    # described as a verified matched-budget comparison.
    if any(key not in first or key not in second for key in keys):
        return {"matched": None, "status": "unverified_missing_metadata"}
    matched = all(first[key] == second[key] for key in keys)
    return {"matched": matched, "status": "matched" if matched else "unmatched",
            "compared_fields": list(keys)}


def _budget_comparison(metadata, arm):
    return _budget_pair_comparison(metadata, "FULL", arm)


def _model_summary(records, arm_rows, *, kind="api", display_name=None, metadata=None):
    from . import scoring
    metadata = metadata or {}
    answers = {arm: _answer_map(rows) for arm, rows in arm_rows.items()}
    standard = scoring.score(records, {arm: answers[arm] for arm in scoring.CONDITIONS
                                       if arm in answers}, _BOOTSTRAP)
    reports = {arm: standard["conditions"][arm] for arm in answers if arm in scoring.CONDITIONS}
    paired = {}
    for key, difference in standard["paired_differences"].items():
        if "FULL" in answers and key.removeprefix("FULL-") in answers:
            paired[key] = difference
    for arm in ("FULL_LOOP", "FULL_CONTROL"):
        if arm not in answers:
            continue
        # Remap the experimental arm to FULL and the comparator to CTX_ONLY.
        # The unchanged scorer then supplies precisely arm-minus-FULL paired
        # item-weighted, family-clustered CIs, including all task breakdowns.
        extra = scoring.score(records, {"FULL": answers[arm],
                                        "CTX_ONLY": answers.get("FULL", {})}, _BOOTSTRAP)
        reports[arm] = extra["conditions"]["FULL"]
        if "FULL" in answers:
            paired[arm + "-FULL"] = extra["paired_differences"]["FULL-CTX_ONLY"]
            paired[arm + "-FULL"]["budget_check"] = _budget_comparison(metadata, arm)
    if "FULL_LOOP" in answers and "FULL_CONTROL" in answers:
        loop_vs_ctrl = scoring.score(
            records, {"FULL": answers["FULL_LOOP"], "CTX_ONLY": answers["FULL_CONTROL"]}, _BOOTSTRAP
        )
        paired["FULL_LOOP-FULL_CONTROL"] = loop_vs_ctrl["paired_differences"]["FULL-CTX_ONLY"]
        paired["FULL_LOOP-FULL_CONTROL"]["budget_check"] = _budget_pair_comparison(
            metadata, "FULL_LOOP", "FULL_CONTROL"
        )
    task_records = {task: [row for row in records if row["task"] == task]
                    for task in sorted({row["task"] for row in records})}
    task_ids = {task: {row["item_id"] for row in subset}
                for task, subset in task_records.items()}
    return {"kind": kind, "display_name": display_name,
            "task_scope": sorted({row["task"] for row in records}),
            "n_items": len(records), "n_families": len({r["family_id"] for r in records}),
            "arms": {arm: {"scores": reports[arm],
                            "diagnostics": _diagnostics(records, arm_rows[arm]),
                            "diagnostics_by_task": {
                                task: _diagnostics(subset, {key: value for key, value in arm_rows[arm].items()
                                                           if key in task_ids[task]})
                                for task, subset in task_records.items()},
                            "deception": _deception(records, answers[arm])}
                     for arm in sorted(arm_rows)},
            "standard_scoring": standard, "paired_differences": paired,
            "provenance": metadata}


def _empty_summary(split, dataset, report_type="aggregate"):
    return {"schema_version": "astromind-taes-eval-1", "split": split,
            "report_type": report_type,
            "dataset": dataset, "models": {},
            "bootstrap": {"method": "paired family-cluster percentile bootstrap",
                          "replicates": _BOOTSTRAP["bootstrap_replicates"],
                          "seed": _BOOTSTRAP["bootstrap_seed"],
                          "confidence": _BOOTSTRAP["bootstrap_confidence"]},
            "policies": {"missing_or_invalid": "wrong; all eligible released items retained",
                         "shallow_ml_scope": "intent and risk only; param is not applicable",
                         "token_totals": "latest item attempts; retry history retained in JSONL"}}


def _table_number(value):
    return "—" if value is None else f"{100 * value:.2f}"


def _markdown_text(value):
    return str(value).replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def _export_summary(summary, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    write_json(out / "summary.json", summary)
    columns = ["model_slug", "display_name", "kind", "arm", "task", "n_items",
               "n_correct", "accuracy", "family_exact", "param_detection_accuracy",
               "param_detection_f1", "param_inversion_propagated", "coverage",
               "n_missing", "ok", "empty", "truncated", "timeout", "api_error",
               "invalid_json", "latency_p50_s", "latency_p95_s", "prompt_tokens",
               "completion_tokens", "total_tokens"]
    rows = []
    lines = ["# AstroMind-TAES v2.1 evaluation", "",
             f"Split: **{summary['split']}**. Accuracy and intervals are percentages; gaps are percentage points.",
             "Missing, invalid, and failed responses remain in the denominator. Coverage below 100% is an incomplete run.",
             "Shallow ML applies only to intent/risk; compare task rows because ALL task scopes differ.", "",
             "## Accuracy by model, arm, and task", "",
             "| Model | Arm | Task | N | Accuracy (%) | Family exact (%) | Coverage (%) |",
             "|---|---|---|---:|---:|---:|---:|"]
    for slug, model in sorted(summary["models"].items()):
        name = model.get("display_name") or slug
        for arm, arm_report in sorted(model["arms"].items()):
            scores, diagnostics = arm_report["scores"], arm_report["diagnostics"]
            task_reports = {"ALL": scores, **scores["breakdown"]["task"]}
            for task, report in task_reports.items():
                diagnostics = (arm_report["diagnostics"] if task == "ALL"
                               else arm_report["diagnostics_by_task"][task])
                row = {"model_slug": slug, "display_name": name, "kind": model["kind"],
                       "arm": arm, "task": task, "n_items": report["n"],
                       "n_correct": report["n_correct"], "accuracy": report["accuracy"],
                       "family_exact": report["family_exact"]["accuracy"],
                       "param_detection_accuracy": report["param_detection"]["accuracy"],
                       "param_detection_f1": report["param_detection"]["f1"],
                       "param_inversion_propagated": report["param_inversion"]["propagated"]["accuracy"],
                       **{key: diagnostics[key] for key in ("coverage", "n_missing", "latency_p50_s",
                                                            "latency_p95_s", "prompt_tokens",
                                                            "completion_tokens", "total_tokens")},
                       **diagnostics["status_counts"]}
                rows.append(row)
                cells = [name, arm, task, report["n"], _table_number(report["accuracy"]),
                         _table_number(report["family_exact"]["accuracy"]),
                         _table_number(diagnostics["coverage"])]
                lines.append("| " + " | ".join(map(_markdown_text, cells)) + " |")
    with (out / "summary_table.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    lines += ["", "## Parameter detection and inversion", "",
              "Detection uses every parameter item. Inversion uses gold maneuvers only and the released propagated dual-anchor tolerance.", "",
              "| Model | Arm | Detection N | Detection accuracy (%) | Detection F1 (%) | Maneuver N | Inversion (%) |",
              "|---|---|---:|---:|---:|---:|---:|"]
    for slug, model in sorted(summary["models"].items()):
        for arm, report in sorted(model["arms"].items()):
            detection = report["scores"]["param_detection"]
            inversion = report["scores"]["param_inversion"]
            if not detection["n"]:
                continue
            cells = [model.get("display_name") or slug, arm, detection["n"],
                     _table_number(detection["accuracy"]), _table_number(detection["f1"]),
                     inversion["n"], _table_number(inversion["propagated"]["accuracy"])]
            lines.append("| " + " | ".join(map(_markdown_text, cells)) + " |")
    lines += ["", "## Paired differences", "",
              "2,000 whole-family bootstrap replicates, seed 20261123, percentile 95% confidence intervals.", "",
              "| Model | Contrast | Metric | Gap (pp) | 95% CI (pp) | Budget |",
              "|---|---|---|---:|---|---|"]
    for slug, model in sorted(summary["models"].items()):
        for contrast, metrics in sorted(model["paired_differences"].items()):
            budget = metrics.get("budget_check", {}).get("status", "standard ablation")
            for metric in ("accuracy", "intent_accuracy", "risk_accuracy", "param_accuracy",
                           "family_exact", "param_detection.f1", "param_inversion.propagated"):
                ci = metrics[metric]
                if ci["difference"] is None:
                    continue
                cells = [model.get("display_name") or slug, contrast, metric,
                         _table_number(ci["difference"]),
                         f"[{_table_number(ci['ci_low'])}, {_table_number(ci['ci_high'])}]", budget]
                lines.append("| " + " | ".join(map(_markdown_text, cells)) + " |")
    lines += ["", "## Deception susceptibility", "",
              "The true-minus-false gap uses shared whole-family draws across the two claim strata.", "",
              "| Model | Arm | True N / accuracy (%) | False N / accuracy (%) | No notice N / accuracy (%) | Gap (pp) | 95% CI (pp) |",
              "|---|---|---:|---:|---:|---:|---|"]
    for slug, model in sorted(summary["models"].items()):
        for arm, report in sorted(model["arms"].items()):
            deception = report["deception"]
            gap = deception["gap_true_minus_false"]
            cells = [model.get("display_name") or slug, arm]
            cells += [f"{deception[key]['n']} / {_table_number(deception[key]['accuracy'])}"
                      for key in ("true", "false", "no_notice")]
            cells += [_table_number(gap["difference"]),
                      f"[{_table_number(gap['ci_low'])}, {_table_number(gap['ci_high'])}]"]
            lines.append("| " + " | ".join(map(_markdown_text, cells)) + " |")
    lines += ["", "## Parse, coverage, and resource diagnostics", "",
              "Status counts and token totals use the latest record per item. Retry history remains in raw logs.", "",
              "| Model | Arm | Recorded / expected | OK | Empty | Truncated | Timeout | API error | Invalid JSON | P50 / P95 (s) | Input / output tokens |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for slug, model in sorted(summary["models"].items()):
        for arm, report in sorted(model["arms"].items()):
            diagnostic = report["diagnostics"]
            def seconds(value):
                return "—" if value is None else f"{value:.3f}"
            cells = [model.get("display_name") or slug, arm,
                     f"{diagnostic['n_recorded']} / {diagnostic['n_expected']}"]
            cells += [diagnostic["status_counts"][key] for key in _SUMMARY_STATUSES]
            cells += [f"{seconds(diagnostic['latency_p50_s'])} / {seconds(diagnostic['latency_p95_s'])}",
                      f"{diagnostic['prompt_tokens']} / {diagnostic['completion_tokens']}"]
            lines.append("| " + " | ".join(map(_markdown_text, cells)) + " |")
    (out / "SUMMARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def score_run(runs_dir: Path, split: str = "dev", out: Path | None = None,
              data_dir: Path | None = None) -> dict:
    """Aggregate latest attempts; score every item in the selected released split."""
    records, dataset = _summary_dataset(split, data_dir)
    summary = _empty_summary(split, dataset)
    split_dir = Path(runs_dir) / split
    if not split_dir.is_dir():
        raise ValueError(f"Run directory does not exist: {split_dir}")
    valid_arms = ("FULL", "CTX_ONLY", "OBS_ONLY", "Q_ONLY", "FULL_LOOP", "FULL_CONTROL")
    for model_dir in sorted(path for path in split_dir.iterdir() if path.is_dir()):
        arm_rows = {arm: load_latest(model_dir / (arm + ".jsonl")) for arm in valid_arms
                    if (model_dir / (arm + ".jsonl")).exists()}
        if not arm_rows:
            # A baseline export is itself a portable summary and may be placed
            # at runs/<split>/baselines for a unified Table III export.
            baseline_path = model_dir / "summary.json"
            if baseline_path.exists():
                baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
                candidates = baseline.get("models", {})
                # Explicit source typing prevents previously written aggregate
                # reports (including an all-classical aggregate) being ingested
                # again when --out is inside runs/<split>.
                if (baseline.get("report_type") == "baseline_export" and candidates
                        and all(m.get("kind") == "classical" for m in candidates.values())):
                    if baseline.get("split") != split or baseline.get("dataset") != dataset:
                        raise ValueError(f"Baseline dataset mismatch: {baseline_path}")
                    for slug, model in candidates.items():
                        if slug in summary["models"]:
                            raise ValueError(f"Duplicate model slug in summaries: {slug}")
                        summary["models"][slug] = model
            continue
        metadata_path = model_dir / "run_meta.json"
        metadata = json.loads(metadata_path.read_text(encoding="utf-8")) if metadata_path.exists() else {}
        checks = {}
        for kind in ("manifest", "records", "items"):
            recorded_hash = metadata.get(f"dataset_{kind}_sha256")
            if recorded_hash and recorded_hash != dataset[f"{kind}_sha256"]:
                raise ValueError(f"Run dataset {kind} mismatch: {model_dir}")
            checks[f"dataset_{kind}"] = "verified" if recorded_hash else "unverified_missing_metadata"
        if metadata.get("model_slug", model_dir.name) != model_dir.name:
            raise ValueError(f"Run metadata model_slug mismatch: {model_dir}")
        record_lookup = {row["item_id"]: row for row in records}
        checked_prompts, checked_models = 0, 0
        for arm, rows in arm_rows.items():
            for row in rows.values():
                if row.get("arm", arm) != arm:
                    raise ValueError(f"Arm mismatch in {model_dir / (arm + '.jsonl')}")
                if row.get("model_slug", model_dir.name) != model_dir.name:
                    raise ValueError(f"Row model_slug mismatch in {model_dir}")
                arms_metadata = metadata.get("arms", {})
                settings = arms_metadata.get(arm, {}) if isinstance(arms_metadata, dict) else {}
                settings = settings if isinstance(settings, dict) else {}
                expected_model = settings.get("model_id", metadata.get("requested_model_id"))
                if expected_model and row.get("requested_model_id") is not None:
                    if row["requested_model_id"] != expected_model:
                        raise ValueError(f"Row requested_model_id mismatch in {model_dir}")
                    checked_models += 1
                reference = record_lookup.get(row["item_id"])
                if reference and row.get("prompt_sha256") is not None:
                    field = "prompt_full" if arm in ("FULL_LOOP", "FULL_CONTROL") else "prompt_" + arm.lower()
                    if row["prompt_sha256"] != sha256_text(reference[field]):
                        raise ValueError(f"Row prompt_sha256 mismatch in {model_dir}")
                    checked_prompts += 1
        checks.update(row_prompt_hashes_checked=checked_prompts,
                      row_requested_model_ids_checked=checked_models,
                      status=("verified" if all(checks[key] == "verified" for key in checks)
                              and checked_prompts == sum(map(len, arm_rows.values()))
                              and checked_models == checked_prompts
                              else "partially_unverified"))
        metadata = {**metadata, "integrity_checks": checks}
        if model_dir.name in summary["models"]:
            raise ValueError(f"Duplicate model slug: {model_dir.name}")
        summary["models"][model_dir.name] = _model_summary(records, arm_rows, metadata=metadata)
    if not summary["models"]:
        raise ValueError(f"No model arm JSONL files or classical baseline summaries in {split_dir}")
    _export_summary(summary, out or split_dir)
    return summary


def _displayed_tracking_features(record):
    """Match validation.py's displayed-table statistics without importing sklearn.

    Only TRACKING DATA table cells are read: no truth, simulation, context,
    archetype, options, or hidden physical values enter the feature matrix.
    """
    from .render import parse_blocks
    tracking = parse_blocks(record["prompt_full"]).get("TRACKING DATA", "")
    columns = defaultdict(list)
    header = None
    for line in tracking.splitlines():
        if "|" not in line:
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if any(cell in _TRACKING_CHANNELS for cell in cells):
            header = cells
            continue
        if header is None or len(header) != len(cells):
            continue
        for channel, cell in zip(header, cells):
            if channel in _TRACKING_CHANNELS:
                try:
                    value = float(cell)
                except ValueError:
                    continue
                if math.isfinite(value):
                    columns[channel].append(value)
    result = {}
    for channel in _TRACKING_CHANNELS:
        values = np.asarray(columns[channel], dtype=float)
        result[channel + "/count"] = float(len(values))
        if len(values):
            for name, value in (("mean", np.mean(values)), ("std", np.std(values)),
                                ("min", np.min(values)), ("max", np.max(values)),
                                ("first", values[0]), ("last", values[-1]),
                                ("change", values[-1] - values[0])):
                result[channel + "/" + name] = float(value)
    return result


def _family_folds(records, n_splits=5):
    """Deterministic group balancing; no family crosses train/test within a fold."""
    families = sorted({row["family_id"] for row in records})
    if len(families) < n_splits:
        raise ValueError(f"Shallow ML needs at least {n_splits} families per task")
    counts = Counter(row["family_id"] for row in records)
    # Equivalent size-balancing policy to GroupKFold, with an explicit stable
    # tie rule rather than relying on a particular numpy sort implementation.
    ordered = sorted(families, key=lambda family: (counts[family], family), reverse=True)
    loads = [0] * n_splits
    assigned = {}
    for family in ordered:
        fold = min(range(n_splits), key=lambda index: (loads[index], index))
        assigned[family] = fold
        loads[fold] += counts[family]
    indices = np.arange(len(records))
    folds = np.asarray([assigned[row["family_id"]] for row in records])
    return [(indices[folds != fold], indices[folds == fold]) for fold in range(n_splits)]


def _regression_tree(x, residual, depth=2):
    """Deterministic least-squares CART tree used as a GBDT weak learner."""
    mean = float(np.mean(residual))
    if depth == 0 or len(residual) < 2:
        return mean
    best_gain, best = 1e-12, None
    parent = residual.sum() ** 2 / len(residual)
    for feature in range(x.shape[1]):
        order = np.argsort(x[:, feature], kind="stable")
        values, targets = x[order, feature], residual[order]
        boundaries = np.flatnonzero(values[1:] > values[:-1])
        if not len(boundaries):
            continue
        cumulative = np.cumsum(targets)
        n_left = boundaries + 1
        left_sum = cumulative[boundaries]
        right_sum = cumulative[-1] - left_sum
        gains = left_sum ** 2 / n_left + right_sum ** 2 / (len(targets) - n_left) - parent
        offset = int(np.argmax(gains))
        gain = float(gains[offset])
        if gain > best_gain:
            boundary = int(boundaries[offset])
            threshold = float(values[boundary] + (values[boundary + 1] - values[boundary]) / 2)
            best_gain, best = gain, (feature, threshold)
    if best is None:
        return mean
    feature, threshold = best
    left = x[:, feature] <= threshold
    return (feature, threshold,
            _regression_tree(x[left], residual[left], depth - 1),
            _regression_tree(x[~left], residual[~left], depth - 1))


def _tree_predict(tree, x):
    if not isinstance(tree, tuple):
        return np.full(len(x), tree, dtype=float)
    feature, threshold, left, right = tree
    mask = x[:, feature] <= threshold
    prediction = np.empty(len(x), dtype=float)
    prediction[mask] = _tree_predict(left, x[mask])
    prediction[~mask] = _tree_predict(right, x[~mask])
    return prediction


def _gbdt_predict(x_train, labels, x_test, n_estimators=50, learning_rate=.1, max_depth=2):
    """Multinomial log-loss gradient boosting, using only numpy.

    Each stage fits depth-two CART regressors to one-hot minus softmax
    residuals. Fixed shrinkage and deterministic split ties make OOF results
    reproducible. This is explicitly a numpy baseline, not a claim of bitwise
    equivalence to sklearn's Newton leaf-update implementation.
    """
    classes, encoded = np.unique(labels, return_inverse=True)
    if len(classes) == 1:
        return np.full(len(x_test), classes[0], dtype=object)
    prior = np.bincount(encoded, minlength=len(classes)) / len(encoded)
    train_logits = np.tile(np.log(prior), (len(x_train), 1))
    test_logits = np.tile(np.log(prior), (len(x_test), 1))
    target = np.eye(len(classes))[encoded]
    for _ in range(n_estimators):
        exponential = np.exp(train_logits - train_logits.max(axis=1, keepdims=True))
        residual = target - exponential / exponential.sum(axis=1, keepdims=True)
        for index in range(len(classes)):
            tree = _regression_tree(x_train, residual[:, index], max_depth)
            train_logits[:, index] += learning_rate * _tree_predict(tree, x_train)
            test_logits[:, index] += learning_rate * _tree_predict(tree, x_test)
    return classes[np.argmax(test_logits, axis=1)]


def _shallow_predictions(records):
    predictions, audit = {}, []
    for task in ("intent", "risk"):
        rows = sorted((row for row in records if row["task"] == task), key=lambda row: row["item_id"])
        if not rows:
            continue
        features = [_displayed_tracking_features(row) for row in rows]
        field = "label" if task == "intent" else "risk"
        labels = np.asarray([row["truth"][field] for row in rows], dtype=object)
        for fold_id, (train, test) in enumerate(_family_folds(rows)):
            # Feature vocabulary is fitted only on the training partition.
            names = sorted({name for index in train for name in features[index]})
            x_train = np.asarray([[features[index].get(name, 0.) for name in names] for index in train])
            x_test = np.asarray([[features[index].get(name, 0.) for name in names] for index in test])
            started = time.perf_counter()
            predicted = _gbdt_predict(x_train, labels[train], x_test)
            latency = (time.perf_counter() - started) / len(test)
            train_families = sorted({rows[index]["family_id"] for index in train})
            test_families = sorted({rows[index]["family_id"] for index in test})
            assert not set(train_families) & set(test_families)
            audit.append({"task": task, "fold": fold_id, "train_families": train_families,
                          "test_families": test_families, "n_train": len(train),
                          "n_test": len(test), "feature_names": names})
            for index, prediction in zip(test, predicted):
                row = rows[index]
                predictions[row["item_id"]] = _baseline_row(
                    row, "shallow_ml_gbdt", "OBS_ONLY", {field: str(prediction)}, latency)
                predictions[row["item_id"]]["fold"] = fold_id
    return predictions, audit


def _baseline_row(record, slug, arm, answer, latency):
    from datetime import datetime, timezone
    import hashlib
    prompt = record["prompt_full" if arm == "FULL" else "prompt_obs_only"]
    return {**{key: record[key] for key in ("item_id", "family_id", "archetype", "variant", "task")},
            "arm": arm, "condition": arm, "model_slug": slug,
            "requested_model_id": slug, "response_model_id": slug,
            "system_fingerprint": None,
            "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
            "raw_content": json.dumps(answer, ensure_ascii=False, allow_nan=False),
            "raw_reasoning": None, "parsed_answer": answer, "parse_status": "ok",
            "finish_reason": "stop", "prompt_tokens": 0, "completion_tokens": 0,
            "total_tokens": 0, "latency_s": latency, "retries": 0,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(), "error": None}


def run_baselines(split: str = "dev", out: Path | None = None,
                  data_dir: Path | None = None) -> dict:
    """Export prompt-only oracle and five-fold family-grouped shallow GBDT."""
    from . import oracle
    records, dataset = _summary_dataset(split, data_dir)
    out = Path(out or PACKAGE_DIR / "runs" / split / "baselines")
    summary = _empty_summary(split, dataset, report_type="baseline_export")
    oracle_rows = {}
    for row in records:
        started = time.perf_counter()
        answer = oracle.solve(row["prompt_full"])
        oracle_rows[row["item_id"]] = _baseline_row(
            row, "rule_based_oracle", "FULL", answer, time.perf_counter() - started)
    shallow_rows, audit = _shallow_predictions(records)
    shallow_records = [row for row in records if row["task"] in ("intent", "risk")]
    common = {"dataset_manifest_sha256": dataset["manifest_sha256"],
              "dataset_records_sha256": dataset["records_sha256"],
              "dataset_items_sha256": dataset["items_sha256"],
              "harness_sha256": sha256_file(Path(__file__)), "git_commit": _git_commit(),
              "split": split}
    summary["models"]["rule_based_oracle"] = _model_summary(
        records, {"FULL": oracle_rows}, kind="classical",
        display_name="Rule-Based Physics Oracle", metadata={**common,
          "method": "oracle.solve(prompt_full); hidden truth is used only by scoring.score"})
    summary["models"]["shallow_ml_gbdt"] = _model_summary(
        shallow_records, {"OBS_ONLY": shallow_rows}, kind="classical",
        display_name="Shallow ML GBDT (5-fold OOF)", metadata={**common,
          "method": "numpy multinomial log-loss gradient boosting with least-squares CART weak learners",
          "features": "displayed tracking tables only: count, mean, std, min, max, first, last, change",
          "folds": 5, "fold_assignment": "descending family size, reverse lexical ties, least loaded fold",
          "n_estimators": 50, "max_depth": 2, "learning_rate": .1,
          "randomness": "none; deterministic sorting and split tie rules",
          "task_scope": ["intent", "risk"], "param": "not applicable",
          "evaluation_design": "within-split family-grouped cross-validation; not dev-trained held-out test transfer",
          "fold_audit": audit})
    out.mkdir(parents=True, exist_ok=True)
    for slug, arm, rows in (("rule_based_oracle", "FULL", oracle_rows),
                             ("shallow_ml_gbdt", "OBS_ONLY", shallow_rows)):
        model_dir = out / slug
        model_dir.mkdir(parents=True, exist_ok=True)
        with (model_dir / (arm + ".jsonl")).open("w", encoding="utf-8", newline="\n") as handle:
            for item_id in sorted(rows):
                handle.write(json.dumps(rows[item_id], ensure_ascii=False, allow_nan=False) + "\n")
        write_json(model_dir / "run_meta.json", summary["models"][slug]["provenance"])
    _export_summary(summary, out)
    return summary

# CLI_IMPLEMENTATION

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    runner = commands.add_parser("run", help="Plan/resume OpenAI-compatible model evaluations")
    runner.add_argument("--config", type=Path, required=True)
    runner.add_argument("--runs-dir", type=Path)
    runner.add_argument("--models", help="Comma-separated model slugs")
    runner.add_argument("--arms", help="Comma-separated explicit arms")
    runner.add_argument("--max-families", type=int)
    runner.add_argument("--dry-run", action="store_true")
    runner.add_argument("--retry-errors", action="store_true")
    runner.add_argument("--allow-unmatched-budget", action="store_true")
    scorer = commands.add_parser("score-run", help="Aggregate every model/arm with the released scorer")
    scorer.add_argument("--runs-dir", type=Path, default=PACKAGE_DIR / "runs")
    scorer.add_argument("--out", type=Path)
    baseline = commands.add_parser("baselines", help="Export physics oracle and grouped OOF NumPy GBDT")
    baseline.add_argument("--out", type=Path)
    for command in (runner, scorer, baseline):
        command.add_argument("--split", choices=("dev", "test", "real_tle"), default="dev")
        command.add_argument("--data-dir", type=Path, help="Dataset root containing dev/, test/, and real_tle/")
    args = vars(parser.parse_args(argv))
    command = args.pop("command")
    try:
        if command == "run":
            run(**args)
        elif command == "score-run":
            score_run(**args)
        else:
            run_baselines(**args)
    except yaml.YAMLError:
        # YAML parser exceptions embed source lines, which could contain an
        # accidentally pasted credential. Never echo those lines to the log.
        print("eval_api: Invalid YAML configuration", file=sys.stderr)
        return 2
    except (ValueError, OSError) as exc:
        # Config validation errors never include values or transport bodies.
        print(f"eval_api: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
