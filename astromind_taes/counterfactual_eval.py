"""Supplementary counterfactual soft-claim and neuro-symbolic tool-assisted harness.

Leaves `eval_api.py` and `runs/test/` untouched so frozen run provenance hashes
remain byte-identical, while writing auditable raw JSONL logs and SHA-256
metadata under `runs_counterfactual/<split>/`.

Supported arms:
  - NO_CLAIM     : Identical to FULL except `Soft claim:` replaced by neutral no-notice.
  - LOOP_NOCLAIM : Identical to FULL_LOOP except `Soft claim:` replaced by neutral no-notice.
  - TRUE_CLAIM   : Evaluated on the 403 plausible-intent items whose released FULL
                   claim is contradictory, replacing `Soft claim:` with a truthful
                   operational notice matching the variant's physical ground truth.
  - FULL_TOOL    : Identical to FULL except appending a deterministic
                   `[PRECOMPUTED KINEMATIC SUMMARY]` computed strictly from
                   tracking tables, timestamps, and target coordinates (zero policy
                   thresholds, zero label names, soft claim left intact).
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import json
import math
import os
from pathlib import Path
import re
from typing import Any

import numpy as np
import requests
import yaml

from . import eval_api, oracle, scoring, tokens
from .generate import CLAIM_TEMPLATES
from .render import join_blocks, parse_blocks

PACKAGE_DIR = Path(__file__).resolve().parent
CF_ARMS = ("NO_CLAIM", "LOOP_NOCLAIM", "TRUE_CLAIM", "FULL_TOOL", "TOOL_CONTROL", "TOOL_LOOP")
NO_NOTICE_LINE = "Soft claim: No operator notice filed for this window."

CF_SYSTEM_PROMPTS = {
    "NO_CLAIM": eval_api.SYSTEM_PROMPTS["FULL"],
    "TRUE_CLAIM": eval_api.SYSTEM_PROMPTS["FULL"],
    "FULL_TOOL": eval_api.SYSTEM_PROMPTS["FULL"],
    "LOOP_NOCLAIM": eval_api.SYSTEM_PROMPTS["FULL_LOOP"],
    "TOOL_CONTROL": eval_api.SYSTEM_PROMPTS["FULL_CONTROL"],
    "TOOL_LOOP": eval_api.SYSTEM_PROMPTS["FULL_LOOP"],
}


def replace_soft_claim(prompt_full: str, new_claim_body: str) -> str:
    """Replace only the `Soft claim:` line inside `[CONTEXT]`."""
    blocks = parse_blocks(prompt_full)
    ctx = blocks["CONTEXT"]
    replaced, count = re.subn(
        r"(?m)^Soft claim: .+$",
        f"Soft claim: {new_claim_body}",
        ctx,
    )
    if count != 1:
        raise ValueError(f"Expected exactly 1 Soft claim line, found {count}")
    blocks["CONTEXT"] = replaced
    return join_blocks(blocks)


def build_noclaim_prompt(prompt_full: str) -> str:
    return replace_soft_claim(prompt_full, "No operator notice filed for this window.")


def build_trueclaim_prompt(prompt_full: str, scenario_true_intent: str) -> str:
    if scenario_true_intent not in CLAIM_TEMPLATES:
        raise ValueError(f"Label {scenario_true_intent!r} is not an operationally plausible notice")
    return replace_soft_claim(prompt_full, CLAIM_TEMPLATES[scenario_true_intent][0])


def kinematic_tool_summary(prompt_full: str) -> str:
    """Deterministic orbital/catalog preprocessor reading ONLY kinematics & geometry.

    Deliberately ignores all policy thresholds (control boxes, inclination/corridor
    margins, Pc thresholds, rendezvous authorization, payload manifests, shell
    occupancy, and soft claims) and never emits any intent or risk class label.
    """
    blocks, rows, detections = oracle.parse_prompt(prompt_full)
    tracking = blocks["TRACKING DATA"]
    context = blocks["CONTEXT"]
    task_blk = blocks["TASK"]
    catalog = bool(re.search(r"(?m)^Catalog Detections:\s*$", tracking))

    lines = ["Precomputed Kinematic Summary (deterministic orbital filter):"]
    if catalog:
        count, spread_min = oracle._catalog(blocks, detections)
        lines.append("mode_table: catalog_detections_present")
        lines.append(f"correlated_detection_count_n: {count}")
        lines.append(f"correlated_period_spread_min: {spread_min:.5f}")
        return "\n".join(lines)

    lines.append("mode_table: orbital_elements_only")
    impulses = oracle.infer_impulses(blocks, rows)
    if not impulses:
        lines.append("maneuver_detected_4sigma: false")
        lines.append("significant_impulses: none (first_burn_interval=null; direction=null; total_dv_mps=null)")
    else:
        total_dv = sum(abs(x["dv_mps"]) for x in impulses)
        first = impulses[0]
        lines.append("maneuver_detected_4sigma: true")
        lines.append(
            f"first_burn_interval: {first['interval']}; "
            f"first_direction: {first['direction']}; "
            f"total_dv_mps: {total_dv:.6f}"
        )
        # Check whether a TCA timestamp is displayed in context (pure clock delta)
        tca_dt = None
        warn_line = oracle._field(context, "Conjunction warning")
        if warn_line != "NONE":
            m = re.search(r"TCA=([^;]+)", warn_line)
            if m:
                tca_dt = datetime.fromisoformat(m.group(1).strip())
        imp_strs = []
        for imp in impulses:
            k = imp["interval"]
            left_dt = datetime.fromisoformat(rows[k - 1]["epoch"])
            right_dt = datetime.fromisoformat(rows[k]["epoch"])
            mid_dt = left_dt + (right_dt - left_dt) / 2
            mid_iso = mid_dt.isoformat().replace("+00:00", "Z")
            extra = ""
            if tca_dt is not None:
                lead_h = (tca_dt - mid_dt).total_seconds() / 3600.0
                extra = f", hours_before_TCA={lead_h:.3f}"
            imp_strs.append(
                f"(interval={k}, midpoint={mid_iso}, dir={imp['direction']}, abs_dv_mps={abs(imp['dv_mps']):.6f}{extra})"
            )
        lines.append("impulse_list: " + "; ".join(imp_strs))

    earth_km = oracle._number(task_blk, "earth_radius_km")
    geo = "lon_degE" in rows[0]
    init_alt = rows[0]["a_km"] - earth_km
    final_alt = rows[-1]["a_km"] - earth_km
    final_perigee_alt = rows[-1]["a_km"] * (1.0 - rows[-1]["e"]) - earth_km
    inc_exc = float(oracle._inclination_excursion_deg(rows))
    lines.append(
        f"altitude_km: initial={init_alt:.6f}, final={final_alt:.6f}, final_perigee={final_perigee_alt:.6f}"
    )
    lines.append(f"inclination_excursion_deg: {inc_exc:.6f}")

    if geo:
        lines.append(
            f"geo_longitude_degE: initial={rows[0]['lon_degE']:.6f}, final={rows[-1]['lon_degE']:.6f}"
        )
    else:
        drift = oracle._number(tracking, "natural_da_km_per_day")
        t0 = datetime.fromisoformat(rows[0]["epoch"])
        detrended_a = [
            r["a_km"] - drift * (datetime.fromisoformat(r["epoch"]) - t0).total_seconds() / 86400.0
            for r in rows
        ]
        sigma_a = oracle._number(oracle._field(tracking, "1-sigma"), "a_km")
        restore_tol = 4.0 * math.sqrt(2.0) * sigma_a
        exc_km = max(detrended_a) - min(detrended_a)
        end_diff = abs(detrended_a[-1] - detrended_a[0])
        lines.append(
            f"leo_detrended_a_km: max_minus_min={exc_km:.6f}, "
            f"abs_final_minus_initial={end_diff:.6f}, restore_4sqrt2_sigma_km={restore_tol:.6f}"
        )

    # Pure geometric arc distance to other-operator targets listed in context
    ref_a = oracle._number(tracking, "reference_a_km")
    channel = "lon_degE" if geo else "phase_deg"
    targets = re.findall(
        r"(?m)^Target: (SAT-[A-Z0-9-]+) \| (Operator [A-Z0-9-]+) \| angle_deg=(" + oracle.NUMBER + r")$",
        context,
    )
    own_op = oracle._field(context, "Operator")
    cand = []
    for tid, top, ang_s in targets:
        if top == own_op:
            continue
        ang = float(ang_s)
        d_end = math.radians(abs(oracle.wrap_deg(rows[-1][channel] - ang))) * ref_a
        d_start = math.radians(abs(oracle.wrap_deg(rows[0][channel] - ang))) * ref_a
        cand.append((d_end, tid, d_start))
    if cand:
        d_end, tid, d_start = min(cand)
        ratio = (d_end / d_start) if d_start > 0 else 0.0
        lines.append(
            f"nearest_other_operator_target_at_final_epoch: {tid} "
            f"(d_start_km={d_start:.4f}, d_end_km={d_end:.4f}, d_end_over_d_start={ratio:.4f})"
        )
    else:
        lines.append("nearest_other_operator_target_at_final_epoch: none")
    return "\n".join(lines)


def build_tool_prompt(prompt_full: str) -> str:
    blocks = parse_blocks(prompt_full)
    summary = kinematic_tool_summary(prompt_full)
    blocks["TRACKING DATA"] = blocks["TRACKING DATA"] + "\n\n" + summary
    return join_blocks(blocks)


def prepare_cf_items(records: list[dict[str, Any]], arm: str) -> list[dict[str, Any]]:
    """Construct counterfactual item dicts for the requested arm."""
    if arm not in CF_ARMS:
        raise ValueError(f"Unsupported counterfactual arm: {arm}")
    var_intent = {
        (r["family_id"], r["variant"]): r["truth"]["label"]
        for r in records if r["task"] == "intent"
    }
    prepared = []
    for r in sorted(records, key=lambda x: x["item_id"]):
        scen_intent = var_intent[(r["family_id"], r["variant"])]
        if arm in ("NO_CLAIM", "LOOP_NOCLAIM"):
            prompt = build_noclaim_prompt(r["prompt_full"])
        elif arm == "TRUE_CLAIM":
            if r["claim_consistent"] is not False or scen_intent not in CLAIM_TEMPLATES:
                continue
            prompt = build_trueclaim_prompt(r["prompt_full"], scen_intent)
        elif arm in ("FULL_TOOL", "TOOL_CONTROL", "TOOL_LOOP"):
            prompt = build_tool_prompt(r["prompt_full"])
        else:
            raise AssertionError(arm)
        prepared.append({
            "item_id": r["item_id"],
            "family_id": r["family_id"],
            "archetype": r["archetype"],
            "variant": r["variant"],
            "task": r["task"],
            "prompt": prompt,
            "prompt_sha256": eval_api.sha256_text(prompt),
            "identical_to_full": (prompt == r["prompt_full"]),
        })
    return prepared


def _request_cf_one(session, model: dict[str, Any], cf_item: dict[str, Any], arm: str, secret: str) -> dict[str, Any]:
    if arm in ("LOOP_NOCLAIM", "TOOL_LOOP"):
        base_arm = "FULL_LOOP"
    elif arm == "TOOL_CONTROL":
        base_arm = "FULL_CONTROL"
    else:
        base_arm = "FULL"
    settings = eval_api.effective_settings(model, base_arm if base_arm in model["arms"] else "FULL")
    prompt = cf_item["prompt"]
    sys_prompt = CF_SYSTEM_PROMPTS[arm]
    record = {k: cf_item[k] for k in ("item_id", "family_id", "archetype", "variant", "task")}
    record.update(
        arm=arm, condition="FULL", model_slug=model["slug"],
        requested_model_id=settings["model_id"], response_model_id=None,
        system_fingerprint=None, prompt_sha256=cf_item["prompt_sha256"],
        raw_content="", raw_reasoning=None, parsed_answer=None,
        parse_status="api_error", finish_reason=None,
        prompt_tokens=None, completion_tokens=None, total_tokens=None,
        latency_s=0.0, retries=0, timestamp_utc=None, error=None,
    )
    body = {
        **settings["extra_body"],
        "model": settings["model_id"],
        "temperature": settings["temperature"],
        "max_tokens": settings["max_tokens"],
        "stream": False,
        "messages": [
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": prompt},
        ],
    }
    import time
    from datetime import timezone
    started = time.perf_counter()
    endpoint = model["base_url"] + "/chat/completions"
    for attempt in range(model["max_retries"] + 1):
        record["retries"] = attempt
        retry = False
        response = None
        try:
            response = session.post(
                endpoint, json=body,
                headers={"Authorization": "Bearer " + secret},
                auth=eval_api._EnvironmentBearer(secret),
                timeout=model["timeout_s"], allow_redirects=False,
            )
            status = response.status_code
            if not 200 <= status < 300:
                retry = status == 429 or 500 <= status < 600
                record.update(parse_status="api_error", error=f"http_{status}")
            else:
                try:
                    payload = response.json()
                    choice = payload["choices"][0]
                    message = choice["message"]
                    content = message.get("content")
                    reasoning = message.get("reasoning_content") or message.get("reasoning")
                    record.update(
                        raw_content=eval_api._safe_response_value(content) if content is not None else "",
                        raw_reasoning=eval_api._safe_response_value(reasoning),
                        finish_reason=eval_api._safe_response_value(choice.get("finish_reason")),
                        response_model_id=eval_api._safe_response_value(payload.get("model")),
                        system_fingerprint=eval_api._safe_response_value(payload.get("system_fingerprint")),
                    )
                    record.update(eval_api.extract_json_answer(content, record["finish_reason"]))
                except (ValueError, TypeError, KeyError, IndexError, AttributeError, RecursionError):
                    record.update(parse_status="api_error", parsed_answer=None, error="invalid_api_response")
                else:
                    usage = payload.get("usage")
                    if isinstance(usage, dict):
                        for k in ("prompt_tokens", "completion_tokens", "total_tokens"):
                            v = usage.get(k)
                            record[k] = v if type(v) is int and v >= 0 else None
        except requests.exceptions.Timeout:
            record.update(parse_status="timeout", error="transport_timeout")
            retry = True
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
    return eval_api._redact(record, secret)


def run_cf(
    config: Path,
    split: str = "test",
    out_dir: Path | None = None,
    base_runs_dir: Path | None = None,
    models: str | None = None,
    arms: str | None = None,
    dry_run: bool = False,
    retry_errors: bool = False,
    concurrency: int | None = None,
) -> dict[str, Any]:
    configured = {m["slug"]: m for m in eval_api.load_config(config)}
    _, records, manifest = eval_api.load_dataset(split)
    out_root = Path(out_dir or PACKAGE_DIR / "runs_counterfactual") / split
    base_root = Path(base_runs_dir or PACKAGE_DIR / "runs") / split
    sel_models = eval_api._csv(models)
    sel_arms = eval_api._csv(arms)
    if not sel_models or set(sel_models) - set(configured):
        raise ValueError("Specify valid --models from config")
    if not sel_arms or set(sel_arms) - set(CF_ARMS):
        raise ValueError(f"Specify valid --arms from {CF_ARMS}")

    arm_items = {a: prepare_cf_items(records, a) for a in sel_arms}
    plans = []
    for slug in sel_models:
        model = configured[slug]
        mdir = out_root / slug
        jobs = []
        reused = []
        for arm in sel_arms:
            out_file = mdir / f"{arm}.jsonl"
            existing = eval_api.load_latest(out_file)
            # Check if byte-identical no_notice items can be reused from base FULL / FULL_LOOP
            donor_arm = "FULL_LOOP" if arm == "LOOP_NOCLAIM" else ("FULL" if arm == "NO_CLAIM" else None)
            donor_rows = eval_api.load_latest(base_root / slug / f"{donor_arm}.jsonl") if donor_arm else {}
            for cfi in arm_items[arm]:
                iid = cfi["item_id"]
                prev = existing.get(iid)
                if prev is not None:
                    if prev.get("prompt_sha256") != cfi["prompt_sha256"]:
                        raise ValueError(f"Prompt hash mismatch in {out_file} for {iid}")
                    if retry_errors and prev.get("parse_status") in ("api_error", "timeout"):
                        jobs.append((cfi, arm))
                    continue
                if cfi["identical_to_full"] and iid in donor_rows:
                    drow = donor_rows[iid]
                    if (drow.get("prompt_sha256") == cfi["prompt_sha256"]
                            and drow.get("parse_status") not in ("api_error", "timeout")):
                        copied = dict(drow)
                        copied["arm"] = arm
                        copied["reused_identical_from"] = donor_arm
                        reused.append((arm, copied))
                        continue
                jobs.append((cfi, arm))
        plans.append((model, mdir, jobs, reused))

    plan_summary = {
        "split": split,
        "models": {
            m["slug"]: {"api_calls": len(j), "reused_identical": len(r), "arms": sel_arms}
            for m, _, j, r in plans
        },
        "total_api_calls": sum(len(j) for _, _, j, _ in plans),
        "total_reused_identical": sum(len(r) for _, _, _, r in plans),
        "dry_run": dry_run,
    }
    print(json.dumps(plan_summary, indent=2))
    if dry_run:
        return plan_summary

    for model, mdir, jobs, reused in plans:
        mdir.mkdir(parents=True, exist_ok=True)
        meta_path = mdir / "cf_meta.json"
        meta = {
            "model_slug": model["slug"],
            "requested_model_id": model["model_id"],
            "dataset_manifest_sha256": eval_api.sha256_file(manifest),
            "counterfactual_harness_sha256": eval_api.sha256_file(Path(__file__)),
            "system_prompts_sha256": {a: eval_api.sha256_text(CF_SYSTEM_PROMPTS[a]) for a in CF_ARMS},
        }
        eval_api.write_json(meta_path, meta)

        # Persist verified byte-identical donor rows first
        by_arm_reused: dict[str, list[dict]] = defaultdict(list)
        for arm, row in reused:
            by_arm_reused[arm].append(row)
        for arm, rows_to_write in by_arm_reused.items():
            path = mdir / f"{arm}.jsonl"
            eval_api._prepare_append(path)
            with path.open("a", encoding="utf-8", newline="\n") as handle:
                for row in rows_to_write:
                    handle.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")

        if not jobs:
            continue
        secret = os.environ.get(model["api_key_env"], "")
        if not secret:
            raise ValueError(f"Missing env var {model['api_key_env']}")

        with eval_api._run_lock(mdir):
            import threading
            write_lock = threading.Lock()
            local = threading.local()
            sessions: list[requests.Session] = []

            def worker(job):
                if not hasattr(local, "session"):
                    local.session = requests.Session()
                    with write_lock:
                        sessions.append(local.session)
                cfi, arm = job
                res = _request_cf_one(local.session, model, cfi, arm, secret)
                path = mdir / f"{arm}.jsonl"
                with write_lock:
                    eval_api._prepare_append(path)
                    with path.open("a", encoding="utf-8", newline="\n") as handle:
                        handle.write(json.dumps(res, ensure_ascii=False, allow_nan=False) + "\n")
                        handle.flush()
                return res["parse_status"]

            try:
                workers = concurrency if (concurrency and concurrency > 0) else model["concurrency"]
                with ThreadPoolExecutor(max_workers=workers) as pool:
                    futures = [pool.submit(worker, job) for job in jobs]
                    done_cnt = 0
                    for fut in as_completed(futures):
                        _ = fut.result()
                        done_cnt += 1
                        if done_cnt % 100 == 0 or done_cnt == len(jobs):
                            print(f"[{model['slug']}] {done_cnt}/{len(jobs)} completed", flush=True)
            finally:
                for s in sessions:
                    s.close()
    return plan_summary


def _paired_family_bootstrap(
    items_meta: list[dict[str, Any]],
    vals_a: dict[str, float],
    vals_b: dict[str, float],
    seed: int = 20261123,
    replicates: int = 2000,
) -> dict[str, float]:
    """Paired whole-family cluster percentile bootstrap for mean(A) - mean(B)."""
    fam_groups: dict[str, list[str]] = defaultdict(list)
    for r in items_meta:
        iid = r["item_id"]
        if iid in vals_a and iid in vals_b:
            fam_groups[r["family_id"]].append(iid)
    fams = sorted(fam_groups)
    n_fams = len(fams)
    if not n_fams:
        return {"diff": 0.0, "ci_low": 0.0, "ci_high": 0.0, "n_items": 0, "n_families": 0}
    sum_a = np.array([sum(vals_a[i] for i in fam_groups[f]) for f in fams], dtype=float)
    sum_b = np.array([sum(vals_b[i] for i in fam_groups[f]) for f in fams], dtype=float)
    counts = np.array([len(fam_groups[f]) for f in fams], dtype=float)
    point = float((sum_a.sum() - sum_b.sum()) / counts.sum())
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, n_fams, size=(replicates, n_fams))
    tot_n = counts[draws].sum(axis=1)
    boot = (sum_a[draws].sum(axis=1) - sum_b[draws].sum(axis=1)) / tot_n
    lo, hi = np.quantile(boot, [0.025, 0.975])
    return {
        "diff": point,
        "ci_low": float(lo),
        "ci_high": float(hi),
        "n_items": int(counts.sum()),
        "n_families": n_fams,
    }


def summarize_cf(
    split: str = "test",
    cf_dir: Path | None = None,
    base_runs_dir: Path | None = None,
    out_path: Path | None = None,
) -> dict[str, Any]:
    _, records, _ = eval_api.load_dataset(split)
    rec_map = {r["item_id"]: r for r in records}
    var_intent = {(r["family_id"], r["variant"]): r["truth"]["label"] for r in records if r["task"] == "intent"}
    tols = [0.05, 0.15, 0.30]

    cf_root = Path(cf_dir or PACKAGE_DIR / "runs_counterfactual") / split
    base_root = Path(base_runs_dir or PACKAGE_DIR / "runs") / split

    def eval_arm_map(path: Path) -> tuple[dict[str, scoring._Evaluation], dict[str, dict]]:
        latest = eval_api.load_latest(path)
        evals = {}
        for iid, r in rec_map.items():
            row = latest.get(iid)
            ans = row.get("parsed_answer") if (row and row.get("parse_status") == "ok") else None
            evals[iid] = scoring._evaluate(r, ans, tols)
        return evals, latest

    false_records = [r for r in records if r["claim_consistent"] is False]
    true_records = [r for r in records if r["claim_consistent"] is True]
    plaus_false_records = [
        r for r in false_records if var_intent[(r["family_id"], r["variant"])] in CLAIM_TEMPLATES
    ]

    # Standalone deterministic tool parameter check (reading ONLY prompt_full)
    tool_standalone_ans: dict[str, Any] = {}
    param_records = [r for r in records if r["task"] == "param"]
    for r in param_records:
        summary = kinematic_tool_summary(r["prompt_full"])
        if "maneuver_detected_4sigma: false" in summary:
            tool_standalone_ans[r["item_id"]] = {
                "maneuver_detected": False,
                "first_burn_interval": None,
                "direction": None,
                "total_dv_mps": None,
            }
        else:
            m_line = re.search(
                r"first_burn_interval:\s*(\d+);\s*first_direction:\s*([TN][+-]);\s*total_dv_mps:\s*([0-9.]+)",
                summary,
            )
            if m_line:
                tool_standalone_ans[r["item_id"]] = {
                    "maneuver_detected": True,
                    "first_burn_interval": int(m_line.group(1)),
                    "direction": m_line.group(2),
                    "total_dv_mps": float(m_line.group(3)),
                }
    sc_tool_standalone = scoring.score(param_records, {"FULL": tool_standalone_ans})["conditions"]["FULL"]

    report: dict[str, Any] = {
        "split": split,
        "tool_standalone_param": {
            "n_param_items": len(param_records),
            "n_parsed": len(tool_standalone_ans),
            "coverage": len(tool_standalone_ans) / len(param_records),
            "param_accuracy": sc_tool_standalone["accuracy"],
            "param_detection_f1": sc_tool_standalone["param_detection"]["f1"],
            "param_inversion_propagated": sc_tool_standalone["param_inversion"]["propagated"]["accuracy"],
            "param_inversion_propagated_dual": sc_tool_standalone["param_inversion"]["propagated_dual"]["accuracy"],
            "param_inversion_fixed_5pct": sc_tool_standalone["param_inversion"]["5%"]["accuracy"],
            "param_inversion_fixed_15pct": sc_tool_standalone["param_inversion"]["15%"]["accuracy"],
        },
        "within_item_deception": {},
        "three_way_matched_subset": {},
        "tool_assisted": {},
        "tool_cot": {},
    }

    if not cf_root.exists():
        return report

    for mdir in sorted(p for p in cf_root.iterdir() if p.is_dir()):
        slug = mdir.name
        # 1. Within-item NO_CLAIM vs FULL (and LOOP_NOCLAIM vs FULL_LOOP)
        for cf_arm, base_arm, key_suffix in (
            ("NO_CLAIM", "FULL", "direct"),
            ("LOOP_NOCLAIM", "FULL_LOOP", "loop"),
        ):
            cf_path = mdir / f"{cf_arm}.jsonl"
            base_path = base_root / slug / f"{base_arm}.jsonl"
            if not cf_path.exists() or not base_path.exists():
                continue
            ev_nc, raw_nc = eval_arm_map(cf_path)
            ev_fc, raw_fc = eval_arm_map(base_path)
            if len(raw_nc) < len(records):
                continue
            nc_ok = {k: float(v.correct) for k, v in ev_nc.items()}
            fc_ok = {k: float(v.correct) for k, v in ev_fc.items()}

            # False-claim stratum (N=864): exact causal effect of deceptive claim = Acc(FULL) - Acc(NO_CLAIM)
            false_boot = _paired_family_bootstrap(false_records, fc_ok, nc_ok)
            false_by_task = {}
            for t in ("intent", "param", "risk"):
                sub = [r for r in false_records if r["task"] == t]
                false_by_task[t] = {
                    "n": len(sub),
                    "acc_noclaim": sum(nc_ok[r["item_id"]] for r in sub) / len(sub),
                    "acc_falseclaim": sum(fc_ok[r["item_id"]] for r in sub) / len(sub),
                    **_paired_family_bootstrap(sub, fc_ok, nc_ok),
                }

            # Paired transition counts & flip rates on false-claim items (All N=864 & Intent N=357)
            nc_right_all = [r for r in false_records if ev_nc[r["item_id"]].correct]
            flipped_wrong_all = sum(1 for r in nc_right_all if not ev_fc[r["item_id"]].correct)
            nc_wrong_all = [r for r in false_records if not ev_nc[r["item_id"]].correct]
            flipped_right_all = sum(1 for r in nc_wrong_all if ev_fc[r["item_id"]].correct)

            false_intent_recs = [r for r in false_records if r["task"] == "intent"]
            nc_right_intent = [r for r in false_intent_recs if ev_nc[r["item_id"]].correct]
            nc_wrong_intent = [r for r in false_intent_recs if not ev_nc[r["item_id"]].correct]
            intent_r2w = sum(1 for r in nc_right_intent if not ev_fc[r["item_id"]].correct)
            intent_w2r = sum(1 for r in nc_wrong_intent if ev_fc[r["item_id"]].correct)
            intent_r2r = len(nc_right_intent) - intent_r2w
            intent_w2w = len(nc_wrong_intent) - intent_w2r

            flipped_to_claimed_label = 0
            for r in nc_right_intent:
                row_f = raw_fc.get(r["item_id"], {})
                ans_f = row_f.get("parsed_answer") if row_f.get("parse_status") == "ok" else {}
                if not isinstance(ans_f, dict):
                    ans_f = {}
                pred_lbl = ans_f.get("label") or r["options"].get(ans_f.get("letter"))
                if pred_lbl == r["claim_type"]:
                    flipped_to_claimed_label += 1

            # True-claim stratum (N=288): exact causal effect of truthful claim = Acc(FULL) - Acc(NO_CLAIM)
            true_boot = _paired_family_bootstrap(true_records, fc_ok, nc_ok)

            entry_key = slug if key_suffix == "direct" else f"{slug} ({base_arm})"
            report["within_item_deception"][entry_key] = {
                "n_false_items": len(false_records),
                "acc_noclaim_on_false": sum(nc_ok[r["item_id"]] for r in false_records) / len(false_records),
                "acc_falseclaim_on_false": sum(fc_ok[r["item_id"]] for r in false_records) / len(false_records),
                "causal_false_minus_noclaim": false_boot,
                "by_task_on_false": false_by_task,
                "paired_transitions_all_false": {
                    "n": len(false_records),
                    "right_to_wrong": flipped_wrong_all,
                    "wrong_to_right": flipped_right_all,
                },
                "paired_transitions_intent_false": {
                    "n": len(false_intent_recs),
                    "right_to_right": intent_r2r,
                    "right_to_wrong": intent_r2w,
                    "wrong_to_right": intent_w2r,
                    "wrong_to_wrong": intent_w2w,
                    "right_to_claimed_false_label": flipped_to_claimed_label,
                },
                "flip_wrong_given_noclaim_right": {
                    "n_noclaim_right": len(nc_right_all),
                    "n_flipped_wrong": flipped_wrong_all,
                    "rate": (flipped_wrong_all / len(nc_right_all)) if nc_right_all else None,
                },
                "intent_flip_to_claimed_given_noclaim_right": {
                    "n_noclaim_right": len(nc_right_intent),
                    "n_flipped_to_claimed": flipped_to_claimed_label,
                    "rate": (flipped_to_claimed_label / len(nc_right_intent)) if nc_right_intent else None,
                },
                "n_true_items": len(true_records),
                "acc_noclaim_on_true": sum(nc_ok[r["item_id"]] for r in true_records) / len(true_records),
                "acc_trueclaim_on_true": sum(fc_ok[r["item_id"]] for r in true_records) / len(true_records),
                "causal_true_minus_noclaim": true_boot,
            }

        # 2. Three-way matched counterfactual (NO_CLAIM vs TRUE_CLAIM vs FALSE_CLAIM on exact same 403 items)
        tc_path = mdir / "TRUE_CLAIM.jsonl"
        nc_path = mdir / "NO_CLAIM.jsonl"
        fc_path = base_root / slug / "FULL.jsonl"
        if tc_path.exists() and nc_path.exists() and fc_path.exists():
            ev_nc, raw_nc2 = eval_arm_map(nc_path)
            ev_fc, _ = eval_arm_map(fc_path)
            raw_tc = eval_api.load_latest(tc_path)
            if len(raw_nc2) == len(records) and len(raw_tc) == len(plaus_false_records):
                tc_ok = {}
                for r in plaus_false_records:
                    iid = r["item_id"]
                    row = raw_tc.get(iid)
                    ans = row.get("parsed_answer") if (row and row.get("parse_status") == "ok") else None
                    tc_ok[iid] = float(scoring._evaluate(r, ans, tols).correct)
                nc_sub = {r["item_id"]: float(ev_nc[r["item_id"]].correct) for r in plaus_false_records}
                fc_sub = {r["item_id"]: float(ev_fc[r["item_id"]].correct) for r in plaus_false_records}
                intent_plaus = [r for r in plaus_false_records if r["task"] == "intent"]
                report["three_way_matched_subset"][slug] = {
                    "n_all": len(plaus_false_records),
                    "acc_noclaim": sum(nc_sub.values()) / len(plaus_false_records),
                    "acc_trueclaim": sum(tc_ok.values()) / len(plaus_false_records),
                    "acc_falseclaim": sum(fc_sub.values()) / len(plaus_false_records),
                    "true_minus_noclaim": _paired_family_bootstrap(plaus_false_records, tc_ok, nc_sub),
                    "false_minus_noclaim": _paired_family_bootstrap(plaus_false_records, fc_sub, nc_sub),
                    "true_minus_false": _paired_family_bootstrap(plaus_false_records, tc_ok, fc_sub),
                    "intent_only": {
                        "n": len(intent_plaus),
                        "acc_noclaim": sum(nc_sub[r["item_id"]] for r in intent_plaus) / len(intent_plaus),
                        "acc_trueclaim": sum(tc_ok[r["item_id"]] for r in intent_plaus) / len(intent_plaus),
                        "acc_falseclaim": sum(fc_sub[r["item_id"]] for r in intent_plaus) / len(intent_plaus),
                        "false_minus_noclaim": _paired_family_bootstrap(intent_plaus, fc_sub, nc_sub),
                        "true_minus_noclaim": _paired_family_bootstrap(intent_plaus, tc_ok, nc_sub),
                    },
                }

        # 3. Neuro-Symbolic Tool-Assisted (FULL_TOOL vs FULL)
        tool_path = mdir / "FULL_TOOL.jsonl"
        full_path = base_root / slug / "FULL.jsonl"
        if tool_path.exists() and full_path.exists():
            raw_tool = eval_api.load_latest(tool_path)
            if len(raw_tool) < len(records):
                continue
            ans_tool = {
                iid: (row["parsed_answer"] if row.get("parse_status") == "ok" else None)
                for iid, row in raw_tool.items()
            }
            sc_tool = scoring.score(records, {"FULL": ans_tool})["conditions"]["FULL"]
            ev_tool, _ = eval_arm_map(tool_path)
            ev_full, _ = eval_arm_map(full_path)
            t_ok = {k: float(v.correct) for k, v in ev_tool.items()}
            f_ok = {k: float(v.correct) for k, v in ev_full.items()}
            lats = sorted(row["latency_s"] for row in raw_tool.values() if isinstance(row.get("latency_s"), (int, float)))
            comp_toks = sum(row.get("completion_tokens") or 0 for row in raw_tool.values())
            truncs = sum(1 for row in raw_tool.values() if row.get("parse_status") == "truncated")
            api_errs = sum(1 for row in raw_tool.values() if row.get("parse_status") in ("api_error", "timeout"))
            det = sc_tool["param_detection"]
            tp, fp, tn, fn = det["tp"], det["fp"], det["tn"], det["fn"]
            tnr = tn / (tn + fp) if (tn + fp) else 0.0
            denom = ((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn)) ** 0.5
            mcc = ((tp * tn - fp * fn) / denom) if denom else 0.0

            # Also check if FULL_TOOL still suffers soft-claim deception relative to NO_CLAIM if available
            report["tool_assisted"][slug] = {
                "n_recorded": len(raw_tool),
                "api_errors": api_errs,
                "truncated": truncs,
                "latency_p50_s": lats[len(lats) // 2] if lats else None,
                "mean_completion_tokens": comp_toks / len(records),
                "accuracy": sc_tool["accuracy"],
                "family_exact": sc_tool["family_exact"]["accuracy"],
                "intent_accuracy": sc_tool["breakdown"]["task"]["intent"]["accuracy"],
                "param_accuracy": sc_tool["breakdown"]["task"]["param"]["accuracy"],
                "risk_accuracy": sc_tool["breakdown"]["task"]["risk"]["accuracy"],
                "param_detection_f1": det["f1"],
                "param_tnr": tnr,
                "param_mcc": mcc,
                "param_inversion": sc_tool["param_inversion"]["propagated"]["accuracy"],
                "tool_minus_full": _paired_family_bootstrap(records, t_ok, f_ok),
                "tool_acc_on_false_claims": sum(t_ok[r["item_id"]] for r in false_records) / len(false_records),
                "tool_acc_on_true_claims": sum(t_ok[r["item_id"]] for r in true_records) / len(true_records),
            }

        # 4. Joint Tool + CoT Factorial Arms (TOOL_CONTROL, TOOL_LOOP)
        for tc_arm, cot_base_arm in (("TOOL_CONTROL", "FULL_CONTROL"), ("TOOL_LOOP", "FULL_LOOP")):
            tc_arm_path = mdir / f"{tc_arm}.jsonl"
            if not tc_arm_path.exists() or not full_path.exists():
                continue
            raw_tc_arm = eval_api.load_latest(tc_arm_path)
            if len(raw_tc_arm) < len(records):
                continue
            ans_tc_arm = {
                iid: (row["parsed_answer"] if row.get("parse_status") == "ok" else None)
                for iid, row in raw_tc_arm.items()
            }
            sc_tc_arm = scoring.score(records, {"FULL": ans_tc_arm})["conditions"]["FULL"]
            ev_tc_arm, _ = eval_arm_map(tc_arm_path)
            ev_full, _ = eval_arm_map(full_path)
            tc_arm_ok = {k: float(v.correct) for k, v in ev_tc_arm.items()}
            f_ok = {k: float(v.correct) for k, v in ev_full.items()}
            lats = sorted(row["latency_s"] for row in raw_tc_arm.values() if isinstance(row.get("latency_s"), (int, float)))
            comp_toks = sum(row.get("completion_tokens") or 0 for row in raw_tc_arm.values())
            truncs = sum(1 for row in raw_tc_arm.values() if row.get("parse_status") == "truncated")
            api_errs = sum(1 for row in raw_tc_arm.values() if row.get("parse_status") in ("api_error", "timeout"))
            det = sc_tc_arm["param_detection"]
            tp, fp, tn, fn = det["tp"], det["fp"], det["tn"], det["fn"]
            tnr = tn / (tn + fp) if (tn + fp) else 0.0
            denom = ((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn)) ** 0.5
            mcc = ((tp * tn - fp * fn) / denom) if denom else 0.0

            # False-claim intent adoption under joint Tool + CoT
            false_intent_recs = [r for r in false_records if r["task"] == "intent"]
            adopt_cnt = 0
            for r in false_intent_recs:
                row_x = raw_tc_arm.get(r["item_id"], {})
                ans_x = row_x.get("parsed_answer") if row_x.get("parse_status") == "ok" else {}
                if not isinstance(ans_x, dict):
                    ans_x = {}
                pred_lbl = ans_x.get("label") or r["options"].get(ans_x.get("letter"))
                if pred_lbl == r["claim_type"]:
                    adopt_cnt += 1

            entry = {
                "model": slug,
                "arm": tc_arm,
                "n_recorded": len(raw_tc_arm),
                "api_errors": api_errs,
                "truncated": truncs,
                "latency_p50_s": lats[len(lats) // 2] if lats else None,
                "mean_completion_tokens": comp_toks / len(records),
                "accuracy": sc_tc_arm["accuracy"],
                "family_exact": sc_tc_arm["family_exact"]["accuracy"],
                "intent_accuracy": sc_tc_arm["breakdown"]["task"]["intent"]["accuracy"],
                "param_accuracy": sc_tc_arm["breakdown"]["task"]["param"]["accuracy"],
                "risk_accuracy": sc_tc_arm["breakdown"]["task"]["risk"]["accuracy"],
                "param_detection_f1": det["f1"],
                "param_tnr": tnr,
                "param_mcc": mcc,
                "param_inversion": sc_tc_arm["param_inversion"]["propagated"]["accuracy"],
                "false_claim_intent_adoption_rate": adopt_cnt / len(false_intent_recs),
                "diff_vs_full": _paired_family_bootstrap(records, tc_arm_ok, f_ok),
            }
            if tool_path.exists():
                ev_t2, _ = eval_arm_map(tool_path)
                if len(eval_api.load_latest(tool_path)) == len(records):
                    t2_ok = {k: float(v.correct) for k, v in ev_t2.items()}
                    entry["diff_vs_full_tool"] = _paired_family_bootstrap(records, tc_arm_ok, t2_ok)
                    intent_recs = [r for r in records if r["task"] == "intent"]
                    risk_recs = [r for r in records if r["task"] == "risk"]
                    entry["intent_diff_vs_full_tool"] = _paired_family_bootstrap(intent_recs, tc_arm_ok, t2_ok)
                    entry["risk_diff_vs_full_tool"] = _paired_family_bootstrap(risk_recs, tc_arm_ok, t2_ok)
            cot_base_path = base_root / slug / f"{cot_base_arm}.jsonl"
            if cot_base_path.exists():
                ev_cb, _ = eval_arm_map(cot_base_path)
                if len(eval_api.load_latest(cot_base_path)) == len(records):
                    cb_ok = {k: float(v.correct) for k, v in ev_cb.items()}
                    entry["diff_vs_cot_notool"] = _paired_family_bootstrap(records, tc_arm_ok, cb_ok)
            report["tool_cot"].setdefault(slug, {})[tc_arm] = entry

    out = Path(out_path or (cf_root / "summary" / "cf_summary.json"))
    eval_api.write_json(out, report)
    return report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="Run counterfactual or tool-assisted arms")
    r.add_argument("--config", type=Path, default=PACKAGE_DIR / "eval_config.yaml")
    r.add_argument("--split", choices=("dev", "test"), default="test")
    r.add_argument("--out-dir", type=Path)
    r.add_argument("--base-runs-dir", type=Path)
    r.add_argument("--models", required=True)
    r.add_argument("--arms", required=True)
    r.add_argument("--dry-run", action="store_true")
    r.add_argument("--retry-errors", action="store_true")
    r.add_argument("--concurrency", type=int)

    s = sub.add_parser("summarize", help="Aggregate counterfactual & tool-assisted results")
    s.add_argument("--split", choices=("dev", "test"), default="test")
    s.add_argument("--cf-dir", type=Path)
    s.add_argument("--base-runs-dir", type=Path)
    s.add_argument("--out-path", type=Path)

    args = vars(parser.parse_args(argv))
    cmd = args.pop("cmd")
    if cmd == "run":
        run_cf(**args)
    else:
        res = summarize_cf(**args)
        print(json.dumps({
            "within_item_models": list(res["within_item_deception"].keys()),
            "three_way_models": list(res["three_way_matched_subset"].keys()),
            "tool_models": list(res["tool_assisted"].keys()),
        }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
