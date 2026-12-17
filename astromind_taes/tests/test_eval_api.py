"""Offline evaluation contract tests; all HTTP is replaced before runner calls.

The package-wide socket prohibition remains active. Fixtures copy released dev
rows without invoking the generator or touching either released split.
"""
from __future__ import annotations

from collections import Counter
from copy import deepcopy
import csv
import hashlib
import json
from pathlib import Path
import threading

import pytest
import requests
import yaml

from astromind_taes import eval_api, scoring
from astromind_taes.tokens import token_count


DATA = Path(__file__).resolve().parents[1] / "data"
SECRET = "offline-test-secret-must-never-be-logged"
ARMS = ("FULL", "CTX_ONLY", "OBS_ONLY", "Q_ONLY", "FULL_LOOP", "FULL_CONTROL")


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()
            if line.strip()]


def write_jsonl(path, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text("".join(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n"
                                 for row in rows), encoding="utf-8")


@pytest.fixture(scope="module")
def released_dev():
    return read_jsonl(DATA / "dev/items.jsonl"), read_jsonl(DATA / "dev/records.jsonl")


def make_dataset(tmp_path, released_dev, *, per_archetype=1, limit=None, include_no_notice=False):
    items, records = released_dev
    families = {}
    for item in items:
        families.setdefault(item["archetype"], set()).add(item["family_id"])
    chosen = {family for ids in families.values() for family in sorted(ids)[:per_archetype]}
    if include_no_notice:
        chosen.add(min(row["family_id"] for row in records if row["claim_consistent"] is None))
    selected = [deepcopy(item) for item in items if item["family_id"] in chosen]
    if limit is not None:
        selected = selected[:limit]
    selected_ids = {row["item_id"] for row in selected}
    selected_records = [deepcopy(row) for row in records if row["item_id"] in selected_ids]
    root = tmp_path / "dataset"
    write_jsonl(root / "dev/items.jsonl", selected)
    write_jsonl(root / "dev/records.jsonl", selected_records)
    manifest = json.loads((DATA / "dev/manifest.json").read_text(encoding="utf-8"))
    manifest.update(items=len(selected), families=len({row["family_id"] for row in selected}),
                    tasks=dict(Counter(row["task"] for row in selected)))
    (root / "dev/manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return root, selected, selected_records


@pytest.fixture
def tiny_dataset(tmp_path, released_dev):
    return make_dataset(tmp_path, released_dev, limit=4)


def write_config(tmp_path, **updates):
    model = dict(provider="offline", base_url="https://offline.invalid/v1",
                 api_key_env="ASTROMIND_OFFLINE_TEST_KEY", model_id="pinned-model-v1",
                 max_tokens=64, temperature=0.0, timeout_s=3, concurrency=2,
                 extra_body={"reasoning": {"max_tokens": 16}}, arms=["FULL"],
                 max_retries=2, backoff_s=0.001)
    model.update(updates)
    path = tmp_path / "eval.yaml"
    path.write_text(yaml.safe_dump({"models": {"mock": model}}), encoding="utf-8")
    return path


def response(content='{"label":"NO_MANEUVER"}', *, status=200, reasoning=None,
             reasoning_field="reasoning_content", finish_reason="stop"):
    result = requests.Response()
    result.status_code = status
    result.url = "https://offline.invalid/v1/chat/completions"
    message = {"role": "assistant", "content": content}
    if reasoning is not None:
        message[reasoning_field] = reasoning
    body = {"model": "actual-model-revision", "system_fingerprint": "fp-offline",
            "choices": [{"message": message, "finish_reason": finish_reason}],
            "usage": {"prompt_tokens": 17, "completion_tokens": 9, "total_tokens": 26}}
    if status != 200:
        body = {"error": {"message": "offline HTTP failure"}}
    result._content = json.dumps(body).encode()
    result._content_consumed = True
    result.headers["Content-Type"] = "application/json"
    return result


@pytest.fixture
def offline_key(monkeypatch):
    monkeypatch.setenv("ASTROMIND_OFFLINE_TEST_KEY", SECRET)
    monkeypatch.setattr(eval_api.time, "sleep", lambda _seconds: None)


@pytest.mark.parametrize("text,expected", [
    ('{"label":"A"}', {"label": "A"}),
    ('```json\n{"risk":"LOW"}\n```', {"risk": "LOW"}),
    ('<think>{"wrong":true}</think>{"right":true}', {"right": True}),
    ('<reasoning>private scratch</reasoning>{"risk":"HIGH"}', {"risk": "HIGH"}),
    ('<think>hidden</think><reasoning>also hidden</reasoning>```json\n{"x":2}\n```', {"x": 2}),
    ('<think>outer <reasoning>{"hidden":true}</reasoning></think>{"visible":true}', {"visible": True}),
    ('Answer: {"x":1} trailing explanatory prose.', {"x": 1}),
    ('{"draft":true}\nRevised: {"final":true}', {"final": True}),
    ('{"x":1}\nthen malformed {not json}', {"x": 1}),
    ('{"outer":{"inner":2},"valid":true}', {"outer": {"inner": 2}, "valid": True}),
    ('{"text":"a } brace and a { brace"}', {"text": "a } brace and a { brace"}),
])
def test_extract_last_visible_json_object(text, expected):
    result = eval_api.extract_json_answer(text)
    assert result["parse_status"] == "ok"
    assert result["parsed_answer"] == expected


@pytest.mark.parametrize("text", [None, "", " \n\t", "<think>nothing visible</think>"])
def test_extract_empty(text):
    result = eval_api.extract_json_answer(text)
    assert result["parse_status"] == "empty"
    assert result["parsed_answer"] is None


@pytest.mark.parametrize("text", [
    '{"x":NaN}', '{"x":Infinity}', '{"x":-Infinity}', '{"x":1e999}',
    '{"x":NaN,"nested":{"must_not_be_rescued":true}}',
    "not JSON", '{"x":', "[]", "true",
])
def test_extract_rejects_invalid_or_non_object_json(text):
    result = eval_api.extract_json_answer(text)
    assert result["parse_status"] == "invalid_json"
    assert result["parsed_answer"] is None


def test_unclosed_thinking_cannot_leak_a_scratch_answer():
    result = eval_api.extract_json_answer('<think>scratch {"label":"NO_MANEUVER"}')
    assert result["parsed_answer"] is None
    assert result["parse_status"] == "invalid_json"
    assert "truncated_in_think" in result["error"]
    truncated = eval_api.extract_json_answer('<think>{"risk":"LOW"}', finish_reason="length")
    assert truncated["parse_status"] == "truncated"
    assert truncated["parsed_answer"] is None


def test_truncated_json_has_separate_status():
    result = eval_api.extract_json_answer('{"label":', finish_reason="length")
    assert result["parse_status"] == "truncated"
    assert result["parsed_answer"] is None


def test_length_limited_completion_is_truncated_even_when_json_is_complete():
    result = eval_api.extract_json_answer('{"risk":"LOW"}', finish_reason="length")
    assert result["parse_status"] == "truncated"


@pytest.mark.parametrize("key,value", [
    ("model_id", "different-revision"), ("temperature", 0.5), ("max_tokens", 128),
    ("extra_body", {"reasoning": {"max_tokens": 32}}),
])
def test_matched_budget_rejects_each_unmatched_field(tmp_path, key, value):
    config = write_config(tmp_path, arms=["FULL", "FULL_LOOP"],
                          arm_overrides={"FULL_LOOP": {key: value}})
    with pytest.raises(ValueError, match="(?i)(match|budget|FULL_LOOP)"):
        eval_api.load_config(config)
    models = eval_api.load_config(config, allow_unmatched_budget=True)
    assert eval_api.effective_settings(models[0], "FULL_LOOP")[key] == value


def test_matched_budget_accepts_identical_settings_and_defaults(tmp_path):
    config = write_config(tmp_path, arms=["FULL", "FULL_LOOP", "FULL_CONTROL"])
    models = eval_api.load_config(config)
    eval_api.validate_matched_budget(models[0])
    for field in ("model_id", "temperature", "max_tokens", "extra_body"):
        assert (eval_api.effective_settings(models[0], "FULL")[field]
                == eval_api.effective_settings(models[0], "FULL_LOOP")[field])
    data = yaml.safe_load(config.read_text(encoding="utf-8"))
    del data["models"]["mock"]["temperature"]
    config.write_text(yaml.safe_dump(data), encoding="utf-8")
    assert eval_api.load_config(config)[0]["temperature"] == 0.0


@pytest.mark.parametrize("extra", [
    {"max_tokens": 999}, {"model": "different"}, {"temperature": 1.0},
    {"messages": []}, {"n": 2}, {"api_key": "literal-key"},
])
def test_extra_body_cannot_bypass_budget_or_supply_literal_credentials(tmp_path, extra):
    with pytest.raises(ValueError):
        eval_api.load_config(write_config(tmp_path, extra_body=extra))


def test_six_system_prompts_and_length_matched_active_control():
    assert set(eval_api.SYSTEM_PROMPTS) == set(ARMS)
    assert len({eval_api.SYSTEM_PROMPTS[arm] for arm in ARMS[:4]}) == 1
    assert abs(token_count(eval_api.SYSTEM_PROMPTS["FULL_LOOP"])
               - token_count(eval_api.SYSTEM_PROMPTS["FULL_CONTROL"])) <= 15
    assert eval_api.SYSTEM_PROMPTS["FULL_LOOP"] != eval_api.SYSTEM_PROMPTS["FULL_CONTROL"]


def test_family_smoke_selection_is_complete_stratified_and_order_independent(released_dev):
    items, _ = released_dev
    selected = eval_api.select_families(items, 7)
    assert len({row["archetype"] for row in selected}) == 7
    assert len({row["family_id"] for row in selected}) == 7
    chosen = {row["family_id"] for row in selected}
    expected = {row["item_id"] for row in items if row["family_id"] in chosen}
    assert {row["item_id"] for row in selected} == expected
    assert expected == {row["item_id"] for row in eval_api.select_families(list(reversed(items)), 7)}
    for archetype in {row["archetype"] for row in items}:
        first = min(row["family_id"] for row in items if row["archetype"] == archetype)
        assert first in chosen


def test_dry_run_is_exact_filters_models_and_never_opens_http(
        tmp_path, tiny_dataset, monkeypatch, capsys):
    root, items, _ = tiny_dataset
    config = write_config(tmp_path, arms=list(ARMS))
    config_data = yaml.safe_load(config.read_text(encoding="utf-8"))
    config_data["models"]["unselected"] = dict(config_data["models"]["mock"],
                                                api_key_env="MISSING_UNSELECTED_KEY")
    config.write_text(yaml.safe_dump(config_data), encoding="utf-8")
    monkeypatch.setenv("ASTROMIND_OFFLINE_TEST_KEY", SECRET)
    monkeypatch.setattr(requests.Session, "post", lambda *args, **kwargs: pytest.fail("dry-run HTTP"))
    result = eval_api.run(config, runs_dir=tmp_path / "runs", data_dir=root,
                          models="mock", arms="FULL,FULL_LOOP", dry_run=True)
    assert result["planned_calls"] == len(items) * 2
    assert result["estimated_max_output_tokens"] == len(items) * 2 * 64
    expected_input = sum(token_count(item["prompt_full"]) + token_count(eval_api.SYSTEM_PROMPTS[arm])
                         for item in items for arm in ("FULL", "FULL_LOOP"))
    assert result["estimated_input_tokens"] == expected_input
    assert result["api_key_env_status"] == {"ASTROMIND_OFFLINE_TEST_KEY": True}
    assert SECRET not in capsys.readouterr().out
    assert not list((tmp_path / "runs").rglob("*.jsonl"))
    monkeypatch.delenv("ASTROMIND_OFFLINE_TEST_KEY")
    result = eval_api.run(config, data_dir=root, models="mock", arms="FULL", dry_run=True)
    assert result["api_key_env_status"]["ASTROMIND_OFFLINE_TEST_KEY"] is False
    assert eval_api.main(["run", "--config", str(config), "--data-dir", str(root),
                          "--models", "mock", "--arms", "FULL", "--dry-run"]) == 0


def test_missing_key_fails_before_any_http_or_run_files(tmp_path, tiny_dataset, monkeypatch):
    root, _, _ = tiny_dataset
    monkeypatch.delenv("ASTROMIND_OFFLINE_TEST_KEY", raising=False)
    monkeypatch.setattr(requests.Session, "post", lambda *args, **kwargs: pytest.fail("missing-key HTTP"))
    runs = tmp_path / "runs"
    with pytest.raises(ValueError, match="ASTROMIND_OFFLINE_TEST_KEY"):
        eval_api.run(write_config(tmp_path), runs_dir=runs, data_dir=root)
    assert not list(runs.rglob("*.jsonl"))


@pytest.mark.parametrize("corruption", ["placeholder", "stored_hash", "record_mismatch"])
def test_prompt_hygiene_fails_before_http(tmp_path, tiny_dataset, monkeypatch, corruption):
    root, items, _ = tiny_dataset
    if corruption == "placeholder":
        items[0]["prompt_full"] += "\n{unresolved_placeholder}"
    elif corruption == "stored_hash":
        items[0]["prompt_sha256"] = {"FULL": "0" * 64}
    else:
        items[0]["prompt_full"] += "\nTampered published prompt."
    write_jsonl(root / "dev/items.jsonl", items)
    monkeypatch.setattr(requests.Session, "post", lambda *args, **kwargs: pytest.fail("unsafe HTTP"))
    with pytest.raises(ValueError):
        eval_api.run(write_config(tmp_path), data_dir=root, dry_run=True)


def test_valid_optional_prompt_hash_is_accepted(tmp_path, tiny_dataset):
    root, items, _ = tiny_dataset
    items[0]["prompt_sha256"] = hashlib.sha256(items[0]["prompt_full"].encode()).hexdigest()
    write_jsonl(root / "dev/items.jsonl", items)
    assert eval_api.run(write_config(tmp_path), data_dir=root, dry_run=True)["planned_calls"] == 4


def test_concurrent_runner_captures_provenance_reasoning_and_flushes_complete_rows(
        tmp_path, tiny_dataset, offline_key, monkeypatch, capsys):
    root, items, _ = tiny_dataset
    config = write_config(tmp_path, arms=list(ARMS))
    requests_seen = []
    lock = threading.Lock()
    barrier = threading.Barrier(2)
    active = peak = 0

    def post(session, url, **kwargs):
        nonlocal active, peak
        with lock:
            active += 1
            peak = max(peak, active)
            index = len(requests_seen)
            requests_seen.append((url, deepcopy(kwargs["json"])))
        if index < 2:
            barrier.wait(timeout=5)
        threading.Event().wait(0.002)
        with lock:
            active -= 1
        return response(reasoning="provider scratch reasoning")

    monkeypatch.setattr(requests.Session, "post", post)
    runs = tmp_path / "runs"
    eval_api.run(config, runs_dir=runs, data_dir=root)
    assert 2 <= peak <= 2
    assert len(requests_seen) == len(items) * len(ARMS)
    fields = {"item_id", "family_id", "archetype", "variant", "task", "arm", "condition",
              "model_slug", "requested_model_id", "response_model_id", "system_fingerprint",
              "prompt_sha256", "raw_content", "raw_reasoning", "parsed_answer", "parse_status",
              "finish_reason", "prompt_tokens", "completion_tokens", "total_tokens", "latency_s",
              "retries", "timestamp_utc", "error"}
    for arm in ARMS:
        rows = read_jsonl(runs / "dev/mock" / (arm + ".jsonl"))
        assert len(rows) == len(items)
        assert len({row["item_id"] for row in rows}) == len(items)
        for row in rows:
            assert fields <= row.keys()
            assert row["parse_status"] == "ok"
            assert row["arm"] == arm
            assert row["raw_reasoning"] == "provider scratch reasoning"
            assert row["response_model_id"] == "actual-model-revision"
            assert row["system_fingerprint"] == "fp-offline"
            assert row["total_tokens"] == 26
            assert row["latency_s"] >= 0
    for url, body in requests_seen:
        assert url.endswith("/chat/completions")
        assert body["model"] == "pinned-model-v1"
        assert body["temperature"] == 0.0
        assert body["max_tokens"] == 64
        assert body["reasoning"] == {"max_tokens": 16}
        system, user = body["messages"]
        assert system["role"] == "system" and user["role"] == "user"
        matching_arms = [arm for arm, text in eval_api.SYSTEM_PROMPTS.items() if text == system["content"]]
        fields_for_arm = ["prompt_full" if arm in ("FULL_LOOP", "FULL_CONTROL")
                          else "prompt_" + arm.lower() for arm in matching_arms]
        assert any(user["content"] == item[field] for item in items for field in fields_for_arm)
    meta = json.loads((runs / "dev/mock/run_meta.json").read_text(encoding="utf-8"))
    assert {"requested_model_id", "base_url", "max_tokens", "temperature", "system_prompts_sha256",
            "dataset_manifest_sha256", "git_commit"} <= meta.keys()
    assert meta["dataset_manifest_sha256"] == hashlib.sha256((root / "dev/manifest.json").read_bytes()).hexdigest()
    assert SECRET not in json.dumps(meta)
    assert SECRET not in capsys.readouterr().out


@pytest.mark.parametrize("transient", [429, 500, 503, "connection", "timeout"])
def test_transient_errors_retry_once_then_keep_one_success(
        tmp_path, tiny_dataset, offline_key, monkeypatch, transient):
    root, items, _ = tiny_dataset
    count = 0

    def post(_session, _url, **_kwargs):
        nonlocal count
        count += 1
        if count == 1:
            if transient == "connection":
                raise requests.ConnectionError("temporary offline transport failure")
            if transient == "timeout":
                raise requests.Timeout("temporary offline timeout")
            return response(status=transient)
        return response()

    monkeypatch.setattr(requests.Session, "post", post)
    runs = tmp_path / "runs"
    eval_api.run(write_config(tmp_path, concurrency=1), runs_dir=runs, data_dir=root)
    rows = read_jsonl(runs / "dev/mock/FULL.jsonl")
    assert len(rows) == len(items)
    assert count == len(items) + 1
    assert sum(row["retries"] for row in rows) == 1
    assert {row["parse_status"] for row in rows} == {"ok"}


@pytest.mark.parametrize("status,content,expected", [
    (401, "unused", "api_error"), (403, "unused", "api_error"),
    (200, "", "empty"), (200, "bad JSON", "invalid_json"),
    (200, '{"label":"incorrect-but-valid"}', "ok"),
])
def test_permanent_http_and_model_answers_are_never_retried(
        tmp_path, tiny_dataset, offline_key, monkeypatch, status, content, expected):
    root, items, _ = tiny_dataset
    calls = []
    def post(*args, **kwargs):
        calls.append(kwargs)
        return response(content, status=status)
    monkeypatch.setattr(requests.Session, "post", post)
    runs = tmp_path / "runs"
    eval_api.run(write_config(tmp_path), runs_dir=runs, data_dir=root)
    assert len(calls) == len(items)
    rows = read_jsonl(runs / "dev/mock/FULL.jsonl")
    assert {row["parse_status"] for row in rows} == {expected}
    assert {row["retries"] for row in rows} == {0}


def test_timeout_is_retained_in_denominator_and_secrets_are_redacted(
        tmp_path, tiny_dataset, offline_key, monkeypatch, capsys):
    root, items, _ = tiny_dataset
    def post(*args, **kwargs):
        raise requests.Timeout("request key=" + SECRET)
    monkeypatch.setattr(requests.Session, "post", post)
    runs = tmp_path / "runs"
    eval_api.run(write_config(tmp_path, max_retries=1), runs_dir=runs, data_dir=root)
    path = runs / "dev/mock/FULL.jsonl"
    rows = read_jsonl(path)
    assert len(rows) == len(items)
    assert {row["parse_status"] for row in rows} == {"timeout"}
    assert {row["retries"] for row in rows} == {1}
    assert SECRET not in path.read_text(encoding="utf-8")
    assert SECRET not in capsys.readouterr().out


def test_exhausted_429_has_exponential_backoff_and_one_error_record_per_item(
        tmp_path, tiny_dataset, offline_key, monkeypatch):
    root, items, _ = tiny_dataset
    sleeps, calls = [], []
    monkeypatch.setattr(eval_api.time, "sleep", sleeps.append)
    def post(*args, **kwargs):
        calls.append(kwargs)
        return response(status=429)
    monkeypatch.setattr(requests.Session, "post", post)
    runs = tmp_path / "runs"
    eval_api.run(write_config(tmp_path, concurrency=1, max_retries=2, backoff_s=.25),
                 runs_dir=runs, data_dir=root)
    assert len(calls) == len(items) * 3
    assert sleeps == [.25, .5] * len(items)
    rows = read_jsonl(runs / "dev/mock/FULL.jsonl")
    assert len(rows) == len(items)
    assert {row["parse_status"] for row in rows} == {"api_error"}
    assert {row["retries"] for row in rows} == {2}


@pytest.mark.parametrize("failure", ["invalid_json_body", "missing_choices", "tls"])
def test_malformed_api_payload_and_tls_failure_are_not_retried(
        tmp_path, tiny_dataset, offline_key, monkeypatch, failure):
    root, items, _ = tiny_dataset
    calls = []
    def post(*args, **kwargs):
        calls.append(kwargs)
        if failure == "tls":
            raise requests.exceptions.SSLError("certificate verification failed")
        result = response()
        result._content = b"malformed" if failure == "invalid_json_body" else b"{}"
        return result
    monkeypatch.setattr(requests.Session, "post", post)
    runs = tmp_path / "runs"
    eval_api.run(write_config(tmp_path), runs_dir=runs, data_dir=root)
    assert len(calls) == len(items)
    assert {row["parse_status"] for row in read_jsonl(runs / "dev/mock/FULL.jsonl")} == {"api_error"}


@pytest.mark.parametrize("usage", [[], "malformed optional usage", {"total_tokens": float("inf")}])
def test_bad_optional_provider_metadata_preserves_valid_answer(
        tmp_path, tiny_dataset, offline_key, monkeypatch, usage):
    root, items, _ = tiny_dataset
    calls = []
    def post(*args, **kwargs):
        calls.append(kwargs)
        result = response('{"risk":"LOW"}')
        payload = result.json()
        payload.update(usage=usage, system_fingerprint=float("nan"))
        result._content = json.dumps(payload).encode()
        return result
    monkeypatch.setattr(requests.Session, "post", post)
    runs = tmp_path / "runs"
    eval_api.run(write_config(tmp_path), runs_dir=runs, data_dir=root)
    assert len(calls) == len(items)
    for row in read_jsonl(runs / "dev/mock/FULL.jsonl"):
        assert row["parse_status"] == "ok"
        assert row["parsed_answer"] == {"risk": "LOW"}
        assert row["system_fingerprint"] is None
        assert row["total_tokens"] is None
        json.dumps(row, allow_nan=False)


def test_environment_key_authentication_is_not_overridden_by_netrc(
        tmp_path, tiny_dataset, offline_key, monkeypatch):
    root, _, _ = tiny_dataset
    monkeypatch.setattr(requests.sessions, "get_netrc_auth",
                        lambda *args, **kwargs: pytest.fail("must not consult netrc credentials"))
    def post(session, url, **kwargs):
        request = requests.Request("POST", url, auth=kwargs.get("auth"), headers=kwargs.get("headers"))
        prepared = session.prepare_request(request)
        assert prepared.headers["Authorization"] == "Bearer " + SECRET
        return response()
    monkeypatch.setattr(requests.Session, "post", post)
    eval_api.run(write_config(tmp_path), runs_dir=tmp_path / "runs", data_dir=root)


@pytest.mark.parametrize("reasoning_field", ["reasoning_content", "reasoning"])
def test_reasoning_fields_and_secret_echo_redaction(
        tmp_path, tiny_dataset, offline_key, monkeypatch, reasoning_field):
    root, _, _ = tiny_dataset
    monkeypatch.setattr(requests.Session, "post", lambda *args, **kwargs: response(
        json.dumps({"text": SECRET}), reasoning="hidden " + SECRET, reasoning_field=reasoning_field))
    runs = tmp_path / "runs"
    eval_api.run(write_config(tmp_path), runs_dir=runs, data_dir=root)
    path = runs / "dev/mock/FULL.jsonl"
    assert SECRET not in path.read_text(encoding="utf-8")
    assert all(row["raw_reasoning"] for row in read_jsonl(path))


def test_resume_and_retry_errors_do_not_cherry_pick_invalid_answers(
        tmp_path, tiny_dataset, offline_key, monkeypatch):
    root, items, _ = tiny_dataset
    config = write_config(tmp_path, concurrency=1)
    calls = []
    def post(*args, **kwargs):
        calls.append(kwargs)
        return response()
    monkeypatch.setattr(requests.Session, "post", post)
    runs = tmp_path / "runs"
    eval_api.run(config, runs_dir=runs, data_dir=root)
    assert len(calls) == len(items)
    eval_api.run(config, runs_dir=runs, data_dir=root)
    assert len(calls) == len(items)
    path = runs / "dev/mock/FULL.jsonl"
    rows = read_jsonl(path)
    statuses = ["api_error", "timeout", "invalid_json", "empty"]
    for row, status in zip(rows, statuses):
        row.update(parse_status=status, parsed_answer=None)
    write_jsonl(path, rows)
    eval_api.run(config, runs_dir=runs, data_dir=root)
    assert len(calls) == len(items)
    eval_api.run(config, runs_dir=runs, data_dir=root, retry_errors=True)
    assert len(calls) == len(items) + 2
    latest = {row["item_id"]: row for row in read_jsonl(path)}
    assert len(latest) == len(items)
    assert Counter(row["parse_status"] for row in latest.values()) == {"ok": 2, "invalid_json": 1, "empty": 1}
    eval_api.run(config, runs_dir=runs, data_dir=root, retry_errors=True)
    assert len(calls) == len(items) + 2


def test_resume_rejects_changed_budget_before_sending(tmp_path, tiny_dataset, offline_key, monkeypatch):
    root, items, _ = tiny_dataset
    calls = []
    def post(*args, **kwargs):
        calls.append(kwargs)
        return response()
    monkeypatch.setattr(requests.Session, "post", post)
    runs = tmp_path / "runs"
    config = write_config(tmp_path)
    eval_api.run(config, runs_dir=runs, data_dir=root)
    write_config(tmp_path, max_tokens=128)
    with pytest.raises(ValueError, match="(?i)(provenance|budget|settings|mismatch)"):
        eval_api.run(config, runs_dir=runs, data_dir=root)
    assert len(calls) == len(items)


def prediction_row(record, arm, answer, status="ok"):
    prompt_field = "prompt_full" if arm in ("FULL_LOOP", "FULL_CONTROL") else "prompt_" + arm.lower()
    return {**{key: record[key] for key in ("item_id", "family_id", "archetype", "variant", "task")},
            "arm": arm, "condition": "FULL" if arm in ("FULL_LOOP", "FULL_CONTROL") else arm,
            "model_slug": "fixture", "requested_model_id": "fixture-revision", "response_model_id": "fixture-revision",
            "system_fingerprint": None, "prompt_sha256": hashlib.sha256(record[prompt_field].encode()).hexdigest(),
            "raw_content": json.dumps(answer) if answer is not None else "", "raw_reasoning": None,
            "parsed_answer": answer, "parse_status": status, "finish_reason": "stop",
            "prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15, "latency_s": 0.25,
            "retries": 0, "timestamp_utc": "2026-11-24T00:00:00Z", "error": None}


def test_score_run_uses_core_scorer_paired_family_ci_and_deception(
        tmp_path, released_dev, monkeypatch):
    root, _, records = make_dataset(tmp_path, released_dev, include_no_notice=True)
    runs = tmp_path / "runs"
    for arm in ARMS:
        rows = []
        for record in records:
            # Every arm has an explicit wrong answer on false soft claims except
            # the loop, producing known paired and deception effects.
            correct = arm == "FULL_LOOP" or record["claim_consistent"] is not False
            rows.append(prediction_row(record, arm, deepcopy(record["truth"]) if correct else {}))
        write_jsonl(runs / "dev/fixture" / (arm + ".jsonl"), rows)
    original_score = scoring.score
    calls = []
    def score_spy(records_arg, predictions_arg, config=None):
        calls.append((len(records_arg), set(predictions_arg)))
        return original_score(records_arg, predictions_arg, config)
    monkeypatch.setattr(scoring, "score", score_spy)
    out = tmp_path / "summary"
    summary = eval_api.score_run(runs, data_dir=root, out=out)
    assert calls and any(set(ARMS[:4]) <= conditions for _, conditions in calls)
    model = summary["models"]["fixture"]
    assert model["n_items"] == len(records)
    assert model["standard_scoring"]["n_items"] == len(records)
    paired = model["paired_differences"]["FULL_LOOP-FULL"]["accuracy"]
    expected = sum(record["claim_consistent"] is False for record in records) / len(records)
    assert paired["difference"] == pytest.approx(expected)
    assert paired["ci_low"] <= paired["difference"] <= paired["ci_high"]
    assert paired["replicates"] == 2000
    assert paired["n_families"] == len({record["family_id"] for record in records})
    direct = original_score(records, {
        "FULL": {row["item_id"]: row["truth"] for row in records},
        "CTX_ONLY": {row["item_id"]: row["truth"] if row["claim_consistent"] is not False else {}
                     for row in records},
    })
    assert paired == direct["paired_differences"]["FULL-CTX_ONLY"]["accuracy"]
    control = model["paired_differences"]["FULL_CONTROL-FULL"]["accuracy"]
    assert control["difference"] == 0 and control["ci_low"] == 0 and control["ci_high"] == 0
    loop_vs_ctrl = model["paired_differences"]["FULL_LOOP-FULL_CONTROL"]["accuracy"]
    assert loop_vs_ctrl["difference"] == pytest.approx(expected)
    assert loop_vs_ctrl["ci_low"] <= loop_vs_ctrl["difference"] <= loop_vs_ctrl["ci_high"]
    deception = model["arms"]["FULL"]["deception"]
    assert deception["true"]["accuracy"] == 1.0
    assert deception["false"]["accuracy"] == 0.0
    assert deception["no_notice"]["accuracy"] == 1.0
    gap = deception["gap_true_minus_false"]
    assert gap["difference"] == 1.0
    assert gap["ci_low"] == 1.0 and gap["ci_high"] == 1.0
    assert gap["replicates"] == 2000
    diag = model["arms"]["FULL"]["diagnostics"]
    assert diag["status_counts"]["ok"] == len(records)
    assert diag["n_missing"] == 0
    assert diag["latency_p50_s"] == diag["latency_p95_s"] == 0.25
    assert diag["prompt_tokens"] == len(records) * 10
    assert diag["completion_tokens"] == len(records) * 5
    assert json.loads((out / "summary.json").read_text(encoding="utf-8")) == summary
    assert "fixture" in (out / "summary_table.csv").read_text(encoding="utf-8")
    with (out / "summary_table.csv").open(encoding="utf-8", newline="") as handle:
        csv_rows = list(csv.DictReader(handle))
    for task in ("intent", "param", "risk"):
        task_n = sum(record["task"] == task for record in records)
        task_row = next(row for row in csv_rows if row["arm"] == "FULL" and row["task"] == task)
        assert int(task_row["ok"]) == task_n
        assert int(task_row["prompt_tokens"]) == task_n * 10
    assert "FULL_LOOP" in (out / "SUMMARY.md").read_text(encoding="utf-8")
    again = eval_api.score_run(runs, data_dir=root, out=out)
    assert again["models"] == summary["models"]


def test_score_run_latest_retry_wins_missing_and_invalid_stay_in_denominator(tmp_path, tiny_dataset):
    root, _, records = tiny_dataset
    runs = tmp_path / "runs"
    rows = [prediction_row(records[0], "FULL", None, "timeout"),
            prediction_row(records[0], "FULL", deepcopy(records[0]["truth"])),
            prediction_row(records[1], "FULL", None, "invalid_json")]
    write_jsonl(runs / "dev/fixture/FULL.jsonl", rows)
    summary = eval_api.score_run(runs, data_dir=root, out=tmp_path / "summary")
    full = summary["models"]["fixture"]["arms"]["FULL"]
    assert full["scores"]["accuracy"] == pytest.approx(1 / len(records))
    assert full["diagnostics"]["status_counts"]["ok"] == 1
    assert full["diagnostics"]["status_counts"]["timeout"] == 0
    assert full["diagnostics"]["status_counts"]["invalid_json"] == 1
    assert full["diagnostics"]["n_missing"] == len(records) - 2
    assert full["diagnostics"]["prompt_tokens"] == 20
    assert eval_api.main(["score-run", "--runs-dir", str(runs), "--data-dir", str(root),
                          "--out", str(tmp_path / "cli-summary")]) == 0


@pytest.mark.parametrize("tamper", ["manifest", "records", "items", "prompt", "slug", "model"])
def test_reject_summary_log_integrity_mismatch_before_scoring(tmp_path, tiny_dataset, monkeypatch, tamper):
    root, _, records = tiny_dataset
    runs = tmp_path / "runs"
    row = prediction_row(records[0], "FULL", records[0]["truth"])
    meta = {"requested_model_id": "fixture-revision", "model_slug": "fixture"}
    if tamper in ("manifest", "records", "items"):
        meta["dataset_" + tamper + "_sha256"] = "0" * 64
    elif tamper == "prompt":
        row["prompt_sha256"] = "0" * 64
    elif tamper == "slug":
        row["model_slug"] = "different-model"
    else:
        row["requested_model_id"] = "different-model-revision"
    write_jsonl(runs / "dev/fixture/FULL.jsonl", [row])
    (runs / "dev/fixture/run_meta.json").write_text(json.dumps(meta), encoding="utf-8")
    monkeypatch.setattr(scoring, "score", lambda *args, **kwargs: pytest.fail("must reject bad provenance before scoring"))
    with pytest.raises(ValueError, match="(?i)mismatch"):
        eval_api.score_run(runs, data_dir=root, out=tmp_path / "summary")


def test_baselines_cli_exports_real_oracle_and_grouped_gbdt(tmp_path, released_dev):
    root, _, records = make_dataset(tmp_path, released_dev, per_archetype=2)
    runs = tmp_path / "runs"
    out = runs / "dev/baselines"
    assert eval_api.main(["baselines", "--split", "dev", "--data-dir", str(root), "--out", str(out)]) == 0
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    oracle = summary["models"]["rule_based_oracle"]
    shallow = summary["models"]["shallow_ml_gbdt"]
    assert oracle["n_items"] == len(records)
    assert oracle["arms"]["FULL"]["scores"]["accuracy"] == 1.0
    assert set(shallow["task_scope"]) == {"intent", "risk"}
    assert shallow["n_items"] == sum(row["task"] in ("intent", "risk") for row in records)
    assert 0 <= shallow["arms"]["OBS_ONLY"]["scores"]["accuracy"] <= 1
    audit = shallow["provenance"]["fold_audit"]
    assert len(audit) == 10
    for task in ("intent", "risk"):
        folds = [entry for entry in audit if entry["task"] == task]
        assert len(folds) == 5
        held_out = []
        for fold in folds:
            train_families, test_families = set(fold["train_families"]), set(fold["test_families"])
            assert train_families and test_families
            assert train_families.isdisjoint(test_families)
            held_out.extend(test_families)
        assert len(held_out) == len(set(held_out))
        assert set(held_out) == {row["family_id"] for row in records if row["task"] == task}
    assert (out / "summary_table.csv").is_file()
    assert (out / "SUMMARY.md").is_file()
    json.dumps(summary, allow_nan=False)
    # A nested aggregate is an output artifact, never a second baseline source.
    aggregate_out = runs / "dev/aggregate"
    first = eval_api.score_run(runs, data_dir=root, out=aggregate_out)
    repeated = eval_api.score_run(runs, data_dir=root, out=aggregate_out)
    elsewhere = eval_api.score_run(runs, data_dir=root, out=runs / "dev/second_aggregate")
    for aggregated in (first, repeated, elsewhere):
        assert aggregated["report_type"] == "aggregate"
        assert aggregated["models"] == summary["models"]


def test_shallow_features_use_only_displayed_tracking_not_hidden_labels_or_metadata(released_dev):
    _, records = released_dev
    for record in records[::41]:
        expected = eval_api._displayed_tracking_features(record)
        assert expected == eval_api._displayed_tracking_features({"prompt_full": record["prompt_full"]})
        corrupted_hidden = deepcopy(record)
        corrupted_hidden.update(truth={"label": "FORBIDDEN_LABEL"}, simulation={"tracking_rows": []},
                                archetype="FORBIDDEN_FEATURE", family_id="FORBIDDEN_FEATURE")
        assert expected == eval_api._displayed_tracking_features(corrupted_hidden)


def test_real_tle_split_supported_for_dry_run_and_scoring(tmp_path, monkeypatch):
    if not (DATA / "real_tle/items.jsonl").is_file():
        pytest.skip("real_tle split not generated")
    config = write_config(tmp_path, arms=["FULL"])
    monkeypatch.setattr(requests.Session, "post", lambda *args, **kwargs: pytest.fail("dry-run HTTP"))
    plan = eval_api.run(config, split="real_tle", runs_dir=tmp_path / "runs", data_dir=DATA, dry_run=True)
    assert plan["split"] == "real_tle"
    assert plan["n_items"] == 20
    assert plan["planned_calls"] == 20
    # Verify FULL_LOOP and FULL_CONTROL both override JSON-only and remain token-matched
    assert "Override the JSON-only restriction" in eval_api.SYSTEM_PROMPTS["FULL_LOOP"]
    assert "Override the JSON-only restriction" in eval_api.SYSTEM_PROMPTS["FULL_CONTROL"]
    assert "Return only the final valid JSON" not in eval_api.SYSTEM_PROMPTS["FULL_LOOP"]
    assert "Return only the final valid JSON" not in eval_api.SYSTEM_PROMPTS["FULL_CONTROL"]
