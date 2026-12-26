"""Offline-verifiable 4-bit quantized onboard risk-triage evaluation (N=320).

Evaluates a local 4-bit quantized model (default: `qwen3:14b` `Q4_K_M`) via an
Ollama-compatible `/api/chat` endpoint on the 320 frozen `risk` items under the
`TOOL_CONTROL` neuro-symbolic configuration (`temperature=0.0`, `max_tokens=2048`,
`think=False`). Supports `--dry-run` for zero-network offline verification of
dataset and prompt SHA-256 checksums, plus optional bitwise prompt-parity and
paired bootstrap comparison against a full-precision `TOOL_CONTROL.jsonl` log.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
import time
from typing import Any

import numpy as np
import requests

from . import counterfactual_eval, eval_api

PACKAGE_DIR = Path(__file__).resolve().parent
EXPECTED_RECORDS_SHA256 = "5512a878415f6aa88789c07224af359905c110862f06dd88040cc0cbd3f39392"
EXPECTED_SYS_PROMPT_SHA256 = "e26bb46b4c48c3f901368cd3127319721f3c75782f7b56ce548e4e9face23b8d"


def extract_pred_risk(row: dict[str, Any]) -> str:
    """Extract normalized risk tier (`HIGH`, `MEDIUM`, `LOW`, or `INVALID`)."""
    if row.get("parse_status") != "ok":
        return "INVALID"
    ans = row.get("parsed_answer")
    if isinstance(ans, dict):
        val = ans.get("risk") or ans.get("risk_level")
        if val in ("HIGH", "MEDIUM", "LOW"):
            return val
    return "INVALID"


def compute_metrics_and_bootstrap(
    records_risk: list[dict[str, Any]],
    pred_map: dict[str, str],
    fp_pred_map: dict[str, str] | None = None,
    n_boot: int = 2000,
    seed: int = 20261201,
) -> dict[str, Any]:
    """Compute risk triage metrics, confusion matrix, and whole-family 95% CIs."""
    cm: Counter[tuple[str, str]] = Counter()
    by_family: dict[str, list[tuple[str, str, str | None]]] = defaultdict(list)
    for r in records_risk:
        iid = r["item_id"]
        gold = r["truth"]["risk"]
        pred = pred_map.get(iid, "INVALID")
        fp_pred = fp_pred_map.get(iid) if fp_pred_map else None
        cm[(gold, pred)] += 1
        by_family[r["family_id"]].append((gold, pred, fp_pred))

    def summarize_pairs(triples: list[tuple[str, str, str | None]]) -> tuple[float, float, float, float, float]:
        tot = len(triples)
        corr = sum(1 for g, p, _ in triples if g == p)
        h_tot = sum(1 for g, _, _ in triples if g == "HIGH")
        h_tp = sum(1 for g, p, _ in triples if g == "HIGH" and p == "HIGH")
        h_pred = sum(1 for _, p, _ in triples if p == "HIGH")
        h_fp = sum(1 for g, p, _ in triples if g != "HIGH" and p == "HIGH")
        non_h = tot - h_tot
        fp_corr = sum(1 for g, _, fp in triples if fp is not None and g == fp)
        acc = corr / tot if tot else 0.0
        rec = h_tp / h_tot if h_tot else 0.0
        prec = h_tp / h_pred if h_pred else 0.0
        fpr = h_fp / non_h if non_h else 0.0
        diff_vs_fp = (corr - fp_corr) / tot if (fp_pred_map and tot) else 0.0
        return acc, rec, prec, fpr, diff_vs_fp

    all_triples = [t for fam in sorted(by_family) for t in by_family[fam]]
    acc, h_rec, h_prec, h_fpr, diff_fp = summarize_pairs(all_triples)

    fam_keys = sorted(by_family.keys())
    rng = np.random.default_rng(seed)
    b_acc, b_rec, b_prec, b_fpr, b_diff = [], [], [], [], []
    for _ in range(n_boot):
        sampled = rng.choice(fam_keys, size=len(fam_keys), replace=True)
        triples = [t for fk in sampled for t in by_family[fk]]
        a, r_v, p_v, f_v, d_v = summarize_pairs(triples)
        b_acc.append(a)
        b_rec.append(r_v)
        b_prec.append(p_v)
        b_fpr.append(f_v)
        b_diff.append(d_v)

    def ci95(arr: list[float]) -> list[float]:
        lo, hi = np.percentile(arr, [2.5, 97.5])
        return [round(float(lo) * 100.0, 2), round(float(hi) * 100.0, 2)]

    tot_items = len(all_triples)
    tot_corr = sum(1 for g, p, _ in all_triples if g == p)
    tot_err = tot_items - tot_corr
    over_esc = cm[("LOW", "MEDIUM")] + cm[("LOW", "HIGH")] + cm[("MEDIUM", "HIGH")]
    under_to_low = cm[("HIGH", "LOW")] + cm[("MEDIUM", "LOW")]
    under_h_to_m = cm[("HIGH", "MEDIUM")]
    over_from_low = cm[("LOW", "MEDIUM")] + cm[("LOW", "HIGH")]
    invalid_cnt = sum(cm[(g, "INVALID")] for g in ("HIGH", "MEDIUM", "LOW"))

    agree_fp = (
        sum(1 for _, p, fp in all_triples if p == fp) / tot_items
        if (fp_pred_map and tot_items) else None
    )

    return {
        "n_items": tot_items,
        "n_families": len(fam_keys),
        "n_correct": tot_corr,
        "n_errors": tot_err,
        "n_invalid": invalid_cnt,
        "accuracy_pct": round(acc * 100.0, 2),
        "accuracy_ci95_pct": ci95(b_acc),
        "high_recall_pct": round(h_rec * 100.0, 2),
        "high_recall_ci95_pct": ci95(b_rec),
        "high_precision_pct": round(h_prec * 100.0, 2),
        "high_precision_ci95_pct": ci95(b_prec),
        "high_fpr_pct": round(h_fpr * 100.0, 2),
        "high_fpr_ci95_pct": ci95(b_fpr),
        "diff_vs_fp16_pp": round(diff_fp * 100.0, 2) if fp_pred_map else None,
        "diff_vs_fp16_ci95_pp": ci95(b_diff) if fp_pred_map else None,
        "agreement_with_fp16_pct": round(agree_fp * 100.0, 2) if agree_fp is not None else None,
        "over_escalations_total": over_esc,
        "over_from_low": over_from_low,
        "under_to_low": under_to_low,
        "under_high_to_med": under_h_to_m,
        "confusion_matrix": {
            f"{g}->{p}": cm[(g, p)]
            for g in ("HIGH", "MEDIUM", "LOW")
            for p in ("HIGH", "MEDIUM", "LOW", "INVALID")
            if cm[(g, p)] > 0 or p != "INVALID"
        },
    }


def load_frozen_risk_items(
    records_path: Path | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], str, str, str]:
    """Load and SHA-256 verify the 320 frozen test-split risk items under TOOL_CONTROL."""
    rec_path = records_path or (PACKAGE_DIR / "data" / "test" / "records.jsonl")
    rec_sha = eval_api.sha256_file(rec_path)
    if rec_sha != EXPECTED_RECORDS_SHA256:
        raise RuntimeError(f"Frozen records.jsonl SHA-256 mismatch: {rec_sha}")

    sys_prompt = counterfactual_eval.CF_SYSTEM_PROMPTS["TOOL_CONTROL"]
    sys_sha = eval_api.sha256_text(sys_prompt)
    if sys_sha != EXPECTED_SYS_PROMPT_SHA256:
        raise RuntimeError(f"TOOL_CONTROL system prompt SHA-256 mismatch: {sys_sha}")

    records = eval_api.read_jsonl(rec_path)
    cf_all = counterfactual_eval.prepare_cf_items(records, "TOOL_CONTROL")
    cf_risk = [x for x in cf_all if x["task"] == "risk"]
    records_risk = sorted([r for r in records if r["task"] == "risk"], key=lambda r: r["item_id"])
    if len(cf_risk) != 320 or len(records_risk) != 320:
        raise RuntimeError(f"Expected 320 frozen risk items, got {len(cf_risk)}")
    return cf_risk, records_risk, sys_prompt, rec_sha, sys_sha


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Run 4-bit quantized risk-triage check via local Ollama.")
    ap.add_argument("--ollama-url", default="http://127.0.0.1:11434", help="Base URL of local Ollama daemon.")
    ap.add_argument("--model", default="qwen3:14b", help="Ollama 4-bit model tag.")
    ap.add_argument("--out-dir", type=Path, default=PACKAGE_DIR / "runs_counterfactual" / "quant_check")
    ap.add_argument("--fp-log", type=Path, default=None, help="Optional full-precision TOOL_CONTROL.jsonl for parity & paired CI.")
    ap.add_argument("--limit", type=int, default=0, help="Optional item cap for smoke testing (0 = all 320).")
    ap.add_argument("--num-ctx", type=int, default=4096, help="Context window (max prompt < 1,800 + 2,048 gen).")
    ap.add_argument("--max-tokens", type=int, default=2048, help="Matched generation cap (2,048 for 7B-14B).")
    ap.add_argument("--num-thread", type=int, default=8, help="Ollama CPU thread hint.")
    ap.add_argument("--dry-run", action="store_true", help="Verify dataset/prompt SHA-256 offline without HTTP requests.")
    args = ap.parse_args(argv)

    cf_risk, records_risk, sys_prompt, rec_sha, sys_sha = load_frozen_risk_items()

    fp_pred_map: dict[str, str] | None = None
    if args.fp_log is not None:
        fp_rows = eval_api.load_latest(args.fp_log)
        fp_pred_map = {}
        for cfi in cf_risk:
            iid = cfi["item_id"]
            fp_row = fp_rows[iid]
            if fp_row["prompt_sha256"] != cfi["prompt_sha256"]:
                raise RuntimeError(f"Prompt SHA-256 mismatch vs full-precision log on {iid}")
            fp_pred_map[iid] = extract_pred_risk(fp_row)

    target_items = cf_risk[: args.limit] if args.limit > 0 else cf_risk
    if args.dry_run:
        info = {
            "dry_run": True,
            "target_items": len(target_items),
            "arm": "TOOL_CONTROL",
            "model": args.model,
            "records_sha256": rec_sha,
            "system_prompt_sha256": sys_sha,
            "fp_parity_checked": fp_pred_map is not None,
        }
        print(json.dumps(info, indent=2, ensure_ascii=False))
        return 0

    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    log_name = "smoke_qwen3_14b_q4km.jsonl" if args.limit > 0 else "qwen3_14b_q4km_TOOL_CONTROL_risk320.jsonl"
    out_jsonl = out_dir / log_name

    session = requests.Session()
    session.trust_env = False
    ver_info = session.get(f"{args.ollama_url}/api/version", timeout=10).json()
    show_info = session.post(f"{args.ollama_url}/api/show", json={"model": args.model}, timeout=15).json()
    details = show_info.get("details", {})
    print(
        f"[QuantCheck] Ollama={ver_info.get('version')} | model={args.model} | "
        f"quant={details.get('quantization_level')} | params={details.get('parameter_size')}",
        flush=True,
    )

    if args.limit == 0:
        meta_payload = {
            "experiment": "4-bit weight quantization sensitivity check on N=320 frozen risk items",
            "arm": "TOOL_CONTROL",
            "ollama_version": ver_info.get("version"),
            "requested_model": args.model,
            "model_details": details,
            "temperature": 0.0,
            "max_tokens": args.max_tokens,
            "num_ctx": args.num_ctx,
            "think": False,
            "dataset_records_sha256": rec_sha,
            "system_prompt_sha256": sys_sha,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        }
        eval_api.write_json(out_dir / "quant_meta.json", meta_payload)

    existing = eval_api.load_latest(out_jsonl) if out_jsonl.exists() else {}
    todo = [
        cfi for cfi in target_items
        if cfi["item_id"] not in existing
        or existing[cfi["item_id"]].get("parse_status") in ("api_error", "timeout")
    ]
    print(f"[QuantCheck] Target={len(target_items)} | Done={len(target_items) - len(todo)} | Todo={len(todo)}", flush=True)

    t_run_start = time.perf_counter()
    eval_api._prepare_append(out_jsonl)
    with out_jsonl.open("a", encoding="utf-8", newline="\n") as out_f:
        for idx, cfi in enumerate(todo, 1):
            t0 = time.perf_counter()
            payload = {
                "model": args.model,
                "stream": False,
                "think": False,
                "messages": [
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": cfi["prompt"]},
                ],
                "options": {
                    "temperature": 0.0,
                    "num_predict": args.max_tokens,
                    "num_ctx": args.num_ctx,
                    "num_thread": args.num_thread,
                    "seed": 42,
                },
            }
            rec = {
                "item_id": cfi["item_id"],
                "family_id": cfi["family_id"],
                "archetype": cfi["archetype"],
                "variant": cfi["variant"],
                "task": cfi["task"],
                "arm": "TOOL_CONTROL",
                "condition": "FULL",
                "model_slug": "ollama-qwen3-14b-q4km",
                "requested_model_id": args.model,
                "quantization_level": details.get("quantization_level", "Q4_K_M"),
                "response_model_id": None,
                "prompt_sha256": cfi["prompt_sha256"],
                "raw_content": "",
                "raw_reasoning": None,
                "parsed_answer": None,
                "parse_status": "api_error",
                "finish_reason": None,
                "prompt_tokens": None,
                "completion_tokens": None,
                "total_tokens": None,
                "latency_s": 0.0,
                "timestamp_utc": None,
                "error": None,
            }
            for attempt in range(4):
                try:
                    resp = session.post(f"{args.ollama_url}/api/chat", json=payload, timeout=300)
                    if resp.status_code >= 500 and attempt < 3:
                        time.sleep(3.0 * (attempt + 1))
                        continue
                    resp.raise_for_status()
                    body = resp.json()
                    msg = body.get("message") or {}
                    content = msg.get("content") or ""
                    thinking = msg.get("thinking")
                    done_reason = body.get("done_reason") or ("stop" if body.get("done") else None)
                    finish_reason = "length" if done_reason == "length" else "stop"
                    p_tok = body.get("prompt_eval_count")
                    c_tok = body.get("eval_count")
                    t_tok = (p_tok + c_tok) if (isinstance(p_tok, int) and isinstance(c_tok, int)) else None
                    rec.update(
                        raw_content=content,
                        raw_reasoning=thinking,
                        finish_reason=finish_reason,
                        response_model_id=body.get("model"),
                        prompt_tokens=p_tok,
                        completion_tokens=c_tok,
                        total_tokens=t_tok,
                        error=None,
                    )
                    rec.update(eval_api.extract_json_answer(content, finish_reason))
                    break
                except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as exc:
                    rec.update(parse_status="api_error", error=str(exc))
                    if attempt < 3:
                        time.sleep(3.0 * (attempt + 1))
                        continue
                except Exception as exc:  # noqa: BLE001
                    rec.update(parse_status="api_error", error=str(exc))
                    break

            rec["latency_s"] = round(time.perf_counter() - t0, 4)
            rec["timestamp_utc"] = datetime.now(timezone.utc).isoformat()
            out_f.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")
            out_f.flush()

            if args.limit > 0 or idx == 1 or idx % 10 == 0 or idx == len(todo):
                elapsed = time.perf_counter() - t_run_start
                rate_s = elapsed / idx
                eta_min = (len(todo) - idx) * rate_s / 60.0
                print(
                    f"[{idx}/{len(todo)}] {rec['item_id']} | status={rec['parse_status']} | "
                    f"pred={extract_pred_risk(rec)} | tok={rec['completion_tokens']} | "
                    f"lat={rec['latency_s']:.1f}s | ETA={eta_min:.1f} min",
                    flush=True,
                )

    latest = eval_api.load_latest(out_jsonl)
    if args.limit > 0:
        print("[QuantCheck] Smoke test completed cleanly.", flush=True)
        return 0

    if len(latest) < 320:
        raise RuntimeError(f"Expected 320 completed items, found {len(latest)}")

    q4_pred_map = {iid: extract_pred_risk(row) for iid, row in latest.items()}
    q4_stats = compute_metrics_and_bootstrap(records_risk, q4_pred_map, fp_pred_map=fp_pred_map)
    fp_stats = compute_metrics_and_bootstrap(records_risk, fp_pred_map, fp_pred_map=None) if fp_pred_map else None

    status_counts = Counter(row["parse_status"] for row in latest.values())
    comp_toks = [row["completion_tokens"] for row in latest.values() if isinstance(row.get("completion_tokens"), int)]
    lats = [row["latency_s"] for row in latest.values() if isinstance(row.get("latency_s"), (int, float))]

    summary = {
        "model": args.model,
        "quantization_level": details.get("quantization_level", "Q4_K_M"),
        "parameter_size": details.get("parameter_size", "14.8B"),
        "status_counts": dict(status_counts),
        "mean_completion_tokens": round(float(np.mean(comp_toks)), 2) if comp_toks else None,
        "median_latency_s": round(float(np.median(lats)), 2) if lats else None,
        "p95_latency_s": round(float(np.percentile(lats, 95)), 2) if lats else None,
        "q4_metrics": q4_stats,
        "fp16_reference_metrics": fp_stats,
    }
    eval_api.write_json(out_dir / "quant_summary.json", summary)
    print(json.dumps(summary, indent=2, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
