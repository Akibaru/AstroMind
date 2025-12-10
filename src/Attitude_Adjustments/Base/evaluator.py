#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Universal evaluator for scenario JSONs (Earth/Inertial Pointing, Momentum Management, Target Maneuver,
Collision, Disintegration, and similar).

Usage:
  python evaluator_v2.py path/to/scenario.json path/to/answers.txt [--config path/to/config.json] [--out path/to/report.json]

Answer file (two lines minimal):
  Q1: <answer>     # single or multiple choice letters, e.g. "B" or "B,C"
  Q2: <free text>  # reasoning, numbers, citations

Scoring (default, total 100):
  Q1 correctness                                           30
  Q2 rubric (total 70):
    - Units/frames/time-sync/uncertainty awareness         12
    - Model comparison (AIC/ΔAIC/BIC, priors/posteriors)   18
    - Evidence citations (timestamps/streams/events)       15
    - Quantitative checks (numbers match, fuzzy)           15
    - Conclusion consistency w/ ground truth               10

Config file (optional JSON) fields (all optional):
{
  "weights": {
    "Q1": 30, "Q2_total": 70,
    "units": 12, "model": 18, "evidence": 15, "quant": 15, "conclusion": 10
  },
  "numeric_tolerances": {
    "default_ratio": 0.3, "tight_ratio": 0.2,
    "deg_abs": 1.0, "time_abs_s": 2.0
  },
  "require_streams_for_evidence": 2,
  "max_streams_scored": 3
}
"""

import json, re, math, os, sys
from typing import Dict, Any, List, Tuple

# -------------------- IO --------------------

def load_json(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def load_answers(path: str) -> Tuple[str, str]:
    with open(path, "r", encoding="utf-8") as f:
        lines = [ln.strip() for ln in f if ln.strip()]
    q1 = next((ln for ln in lines if ln.lower().startswith("q1")), None)
    q2 = next((ln for ln in lines if ln.lower().startswith("q2")), None)
    if not q1 and lines:
        q1 = "Q1: " + lines[0]
    if not q2 and len(lines) > 1:
        q2 = "Q2: " + lines[1]
    return q1 or "Q1:", q2 or "Q2:"

def load_config(path: str) -> Dict[str, Any]:
    if not path: return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

# -------------------- Helpers --------------------

def extract_letters_multi(text: str) -> List[str]:
    # Allow "B", "B,C", "A;C", "选B和C", "(A)(C)" etc.
    letters = re.findall(r'[A-Da-d]', text)
    return [ch.upper() for ch in letters]

def get_questions(obj: Dict[str, Any]) -> List[Dict[str, Any]]:
    return obj.get("evaluation", {}).get("questions", []) or []

def get_q_by_prefix(obj: Dict[str, Any], pref: str) -> Dict[str, Any]:
    qs = get_questions(obj)
    for q in qs:
        if q.get("question_id", "").lower().startswith(pref.lower()):
            return q
    # fallback by index
    if pref.lower().startswith("q1"):
        return qs[0] if qs else {}
    if pref.lower().startswith("q2"):
        return qs[1] if len(qs) > 1 else (qs[0] if qs else {})
    return {}

def compute_aic(model_fits: Dict[str, Any], n: int) -> List[Tuple[str, float]]:
    ranks = []
    for name, spec in model_fits.items():
        if not isinstance(spec, dict): continue
        # Normalize shapes
        SSE = spec.get("SSE", spec.get("sse"))
        k = spec.get("k") if spec.get("k") is not None else spec.get("params")
        if isinstance(SSE, dict): SSE = SSE.get("SSE", SSE.get("sse"))
        if SSE is None or k is None: continue
        try:
            aic = 2*float(k) + float(n)*math.log(float(SSE)/float(n))
        except Exception:
            continue
        ranks.append((name, aic))
    ranks.sort(key=lambda x: x[1])
    return ranks

def compute_bic(model_fits: Dict[str, Any], n: int) -> List[Tuple[str, float]]:
    ranks = []
    for name, spec in model_fits.items():
        if not isinstance(spec, dict): continue
        SSE = spec.get("SSE", spec.get("sse"))
        k = spec.get("k") if spec.get("k") is not None else spec.get("params")
        if isinstance(SSE, dict): SSE = SSE.get("SSE", SSE.get("sse"))
        if SSE is None or k is None: continue
        try:
            bic = float(k)*math.log(float(n)) + float(n)*math.log(float(SSE)/float(n))
        except Exception:
            continue
        ranks.append((name, bic))
    ranks.sort(key=lambda x: x[1])
    return ranks

def gather_numeric_targets(obj: Dict[str, Any]) -> Dict[str, List[float]]:
    """Collect a wide variety of numeric targets for fuzzy matching."""
    targets = {
        "deltaH": [],            # from RCS impulse * moment_arm
        "period_pct": [],        # period mismatches (%)
        "delta_s": [],           # Δs ≈ Δv·Δt (maneuvers vs TCA)
        "jitter": [],            # jitter RMS values
        "sun_angles": [],        # sun-array angles
        "delta_v": [],           # OD delta-v magnitudes
    }
    obs = obj.get("observation_data", {})
    seq = obs.get("sequence", [])

    # RCS -> ΔH
    for s in seq:
        if s.get("stream") == "rcs_log":
            for r in s.get("records", []):
                imp = r.get("impulse_Ns")
                arm = r.get("moment_arm_m")
                if isinstance(arm, dict): arm = arm.get("value", None)
                if imp is not None and arm is not None:
                    try:
                        targets["deltaH"].append(float(imp)*float(arm))
                    except: pass

    # Period mismatches
    for s in seq:
        if s.get("stream") == "period_estimates":
            orb = s.get("orbital_period_min")
            for r in s.get("records", []):
                if "period_min" in r:
                    try:
                        pct = abs(float(r["period_min"]) - float(orb)) / float(orb) * 100.0
                        targets["period_pct"].append(pct)
                    except: pass

    # Δs approx from maneuvers vs TCA
    for s in seq:
        if s.get("stream") == "maneuvers":
            TCA = s.get("TCA_nominal")
            if not TCA: continue
            from datetime import datetime, timezone
            t_tca = datetime.fromisoformat(TCA.replace("Z","+00:00"))
            for r in s.get("records", []):
                epoch = r.get("epoch")
                if not epoch: continue
                dt = (t_tca - datetime.fromisoformat(epoch.replace("Z","+00:00"))).total_seconds()
                dV = r.get("dV_cm_s", {}) or r.get("dV_mps", {})
                if isinstance(dV, dict) and dV:
                    for comp,val in dV.items():
                        try:
                            dv_mps = float(val)/100.0 if "cm" in str(val) or "cm" in str(dV) else float(val)
                            targets["delta_s"].append(dv_mps*dt)
                        except: pass

    # jitter RMS and sun angles, delta-v
    for s in seq:
        if s.get("stream") in ("attitude_dwell_metrics", "slew_profile"):
            for r in s.get("records", []):
                for k in r:
                    if "jitter" in k and isinstance(r[k], (int,float)):
                        targets["jitter"].append(float(r[k]))
        if s.get("stream") in ("power_telemetry", "power_geometry"):
            for r in s.get("records", []):
                v = r.get("sun_array_angle_deg")
                if isinstance(v, (int,float)):
                    targets["sun_angles"].append(float(v))
        if s.get("stream") in ("OD_solution", "od_solutions"):
            for r in s.get("records", []):
                v = r.get("delta_v_mps")
                if isinstance(v, (int,float)):
                    targets["delta_v"].append(float(v))

    # Remove empties
    return {k:[x for x in v if isinstance(x, (int,float))] for k,v in targets.items() if v}

def harvest_unit_frame_terms(obj: Dict[str, Any]) -> List[str]:
    terms = []
    obs = obj.get("observation_data", {})
    for key in ("units_note","frame_ref","frames_and_units"):
        val = obs.get(key, None)
        if isinstance(val, list):
            terms += [str(x) for x in val]
        elif isinstance(val, dict):
            terms += [str(x) for x in val.values()]
        elif isinstance(val, str):
            terms.append(val)
    # plus common tokens
    terms += ["RTN","RIC","ECI","LVLH","deg/s","deg/min","N·s","mN·ms","N·ms","ΔH","AIC","ΔAIC","BIC","σ","CI","confidence","置信","缺测","采样","window"]
    # normalize/dedup
    out = []
    for t in terms:
        t2 = t.strip()
        if len(t2)>=2 and t2 not in out:
            out.append(t2)
    return out

def collect_citable_items(obj: Dict[str, Any]) -> Dict[str, List[str]]:
    """Collect timestamps, stream names, and event codes for citation scoring."""
    res = {"timestamps": [], "streams": [], "events": []}
    obs = obj.get("observation_data", {})
    seq = obs.get("sequence", [])
    for s in seq:
        stream_name = s.get("stream","")
        if stream_name: res["streams"].append(stream_name)
        # timestamps
        for r in s.get("records", []):
            for k,v in r.items():
                if "timestamp" in k.lower() and isinstance(v, str):
                    res["timestamps"].append(v)
            # event codes
            ev = r.get("event") or r.get("event_code")
            if isinstance(ev, str):
                res["events"].append(ev)
    # dedup
    for k in res:
        res[k] = list(dict.fromkeys(res[k]))
    return res

def parse_ground_truth_letters(q: Dict[str, Any]) -> List[str]:
    g = q.get("ground_truth", [])
    return [x.upper() for x in g] if isinstance(g, list) else []

def get_choice_texts(q: Dict[str, Any]) -> List[str]:
    return q.get("choices", []) or []

def best_model_name(obj: Dict[str, Any]) -> str:
    obs = obj.get("observation_data", {})
    for s in obs.get("sequence", []):
        if s.get("stream") == "model_fits":
            mf = s.get("SSE") or s.get("model_fits")
            n = s.get("num_obs", None)
            if mf and n:
                aic = compute_aic(mf, n)
                return aic[0][0] if aic else ""
    return ""

# -------------------- Scoring --------------------

def evaluate_q1(obj: Dict[str, Any], q1_text: str, weights: Dict[str, float]) -> Dict[str, Any]:
    q = get_q_by_prefix(obj, "Q1")
    gt = parse_ground_truth_letters(q)
    ans_letters = extract_letters_multi(q1_text)
    qtype = q.get("type","single_choice")
    score = 0
    correct = False
    if not gt:
        return {"parsed": ans_letters, "ground_truth": gt, "correct": False, "score": 0, "max": weights["Q1"]}
    if qtype == "single_choice":
        correct = (len(ans_letters)>=1 and ans_letters[0] in gt)
        score = weights["Q1"] if correct else 0
    else:  # multiple-choice scoring (partial)
        if ans_letters:
            true_set, ans_set = set(gt), set(ans_letters)
            tp = len(true_set & ans_set)
            fp = len(ans_set - true_set)
            fn = len(true_set - ans_set)
            # F1-style partial credit
            prec = tp/(tp+fp) if (tp+fp)>0 else 0.0
            rec  = tp/(tp+fn) if (tp+fn)>0 else 0.0
            f1 = 2*prec*rec/(prec+rec) if (prec+rec)>0 else 0.0
            score = round(weights["Q1"] * f1, 2)
            correct = (f1>0.99)
        else:
            score = 0
    return {"parsed": ans_letters, "ground_truth": gt, "correct": correct, "score": score, "max": weights["Q1"]}

def fuzzy_number_match(answer: str, values: List[float], ratio: float) -> int:
    nums = re.findall(r'[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?', answer)
    used = set(); hits = 0
    for v in values:
        for i, n in enumerate(nums):
            if i in used: continue
            try:
                x = float(n)
                if v==0 and abs(x)<1e-9:
                    used.add(i); hits += 1; break
                if abs(x - v)/max(1e-9, abs(v)) <= ratio:
                    used.add(i); hits += 1; break
            except:
                pass
    return hits

def evaluate_q2(obj: Dict[str, Any], q2_text: str, weights: Dict[str, float], cfg: Dict[str, Any]) -> Dict[str, Any]:
    score = 0.0; breakdown = {}
    tol = cfg.get("numeric_tolerances", {})
    ratio_default = float(tol.get("default_ratio", 0.3))
    ratio_tight   = float(tol.get("tight_ratio", 0.2))

    # Units/frames/time-sync/uncertainty (12)
    terms = harvest_unit_frame_terms(obj)
    term_hits = sum(1 for t in terms if t.lower() in q2_text.lower())
    # Also check generic uncertainty words
    if any(w in q2_text.lower() for w in ["uncertainty","uncertainties","±","sigma","置信","方差","std","误差","ci","confidence","interval"]):
        term_hits += 1
    units_score = weights["units"] if term_hits >= 3 else (weights["units"]*0.6 if term_hits==2 else (weights["units"]*0.3 if term_hits==1 else 0))
    score += units_score
    breakdown["units_frames"] = {"score": round(units_score,2), "max": weights["units"], "hits": term_hits}

    # Model comparison (AIC/ΔAIC/BIC + priors/posteriors) (18)
    obs = obj.get("observation_data", {})
    seq = obs.get("sequence", [])
    mf = None; nobs = None
    for s in seq:
        if s.get("stream") == "model_fits":
            mf = s.get("SSE") or s.get("model_fits")
            nobs = s.get("num_obs", None)
            priors = s.get("priors", {})
            break
    model_score = 0.0; best_name = ""
    if mf and nobs:
        aic_rank = compute_aic(mf, nobs)
        bic_rank = compute_bic(mf, nobs)
        best_name = aic_rank[0][0] if aic_rank else ""
        mentions_modeling = any(k in q2_text.lower() for k in ["aic","akaike","Δaic","delta aic","bic","bayes","后验","posterior","先验","prior"])
        mentions_best = best_name and (best_name.lower() in q2_text.lower())
        if mentions_modeling and mentions_best:
            model_score = weights["model"]
        elif mentions_modeling:
            model_score = weights["model"]*0.5
        elif mentions_best:
            model_score = weights["model"]*0.4
        score += model_score
    breakdown["model_comparison"] = {"score": round(model_score,2), "max": weights["model"], "best_model": best_name}

    # Evidence citations (timestamps/streams/events) (15)
    cits = collect_citable_items(obj)
    found_streams = set()
    ts_hits = sum(1 for ts in cits["timestamps"] if ts in q2_text)
    ev_hits = sum(1 for ev in cits["events"] if ev and ev.lower() in q2_text.lower())
    for sname in cits["streams"]:
        if sname.lower() in q2_text.lower():
            found_streams.add(sname)
    required_streams = int(cfg.get("require_streams_for_evidence", 2))
    max_streams_scored = int(cfg.get("max_streams_scored", 3))
    stream_points = min(max_streams_scored, len(found_streams)) * (weights["evidence"]/max_streams_scored)
    # small bonuses for explicit timestamps/events
    bonus = 0.0
    if ts_hits >= 1: bonus += weights["evidence"]*0.2
    if ev_hits >= 1: bonus += weights["evidence"]*0.2
    ev_score = stream_points + min(weights["evidence"]*0.4, bonus)
    # require at least certain number of distinct streams
    if len(found_streams) < required_streams:
        ev_score *= 0.6
    ev_score = min(weights["evidence"], ev_score)
    score += ev_score
    breakdown["evidence"] = {"score": round(ev_score,2), "max": weights["evidence"], "streams": list(found_streams), "timestamp_hits": ts_hits, "event_hits": ev_hits}

    # Quantitative checks (15): try multiple groups additively but cap at max
    quant_targets = gather_numeric_targets(obj)
    quant_score = 0.0; quant_hits = {}
    for key, vals in quant_targets.items():
        if not vals: continue
        hits = fuzzy_number_match(q2_text, vals, ratio_default)
        if hits >= 1:
            # more hits -> more credit, but diminishing
            gain = weights["quant"]*0.5 if hits==1 else weights["quant"]*0.8
            quant_score += gain
            quant_hits[key] = int(hits)
    quant_score = min(weights["quant"], quant_score)
    score += quant_score
    breakdown["quantitative"] = {"score": round(quant_score,2), "max": weights["quant"], "hits": quant_hits}

    # Conclusion consistency (10): check alignment with Q1 ground truth
    q1 = get_q_by_prefix(obj, "Q1")
    gt_letters = parse_ground_truth_letters(q1)
    choice_texts = get_choice_texts(q1)
    cons_score = 0.0
    if gt_letters and choice_texts:
        letter = gt_letters[0]
        idx = "ABCD".find(letter) if letter in "ABCD" else -1
        correct_text = choice_texts[idx].split(":")[0].lower() if idx != -1 else ""
        if correct_text and correct_text in q2_text.lower():
            cons_score = weights["conclusion"]
        elif letter.lower() in q2_text.lower():
            cons_score = weights["conclusion"]*0.8
    score += cons_score
    breakdown["conclusion"] = {"score": round(cons_score,2), "max": weights["conclusion"]}

    return {"score": round(score,2), "max": weights["Q2_total"], "breakdown": breakdown}

# -------------------- Orchestrator --------------------

def evaluate(json_path: str, ans_path: str, cfg: Dict[str, Any]) -> Dict[str, Any]:
    obj = load_json(json_path)
    q1_text, q2_text = load_answers(ans_path)
    # weights
    default_w = {"Q1":30,"Q2_total":70,"units":12,"model":18,"evidence":15,"quant":15,"conclusion":10}
    weights = {**default_w, **cfg.get("weights", {})}
    r1 = evaluate_q1(obj, q1_text, weights)
    r2 = evaluate_q2(obj, q2_text, weights, cfg)
    total = round(r1["score"] + r2["score"], 2)
    # Helpful hints
    hints = []
    if r2["breakdown"]["model_comparison"]["score"] < weights["model"]/2:
        hints.append("建议明确计算并引用 AIC/ΔAIC 或 BIC，并点名最优模型。")
    if r2["breakdown"]["evidence"]["streams"] and len(r2["breakdown"]["evidence"]["streams"]) < cfg.get("require_streams_for_evidence", 2):
        hints.append("建议引用更多不同数据流的证据（至少 {} 个）。".format(cfg.get("require_streams_for_evidence", 2)))
    if not r2["breakdown"]["quantitative"]["hits"]:
        hints.append("建议加入至少一项定量核验（如 ΔH、周期偏差、Δs、Δv、jitter/MTF 等数值）。")
    report = {
        "json_file": json_path,
        "answer_file": ans_path,
        "total_score": total,
        "max_score": weights["Q1"] + weights["Q2_total"],
        "Q1": r1,
        "Q2": r2,
        "hints": hints
    }
    return report

def main():
    import argparse
    ap = argparse.ArgumentParser(description="Universal evaluator for space-scenario Q&A.")
    ap.add_argument("json_path", help="Path to scenario JSON")
    ap.add_argument("answer_path", help="Path to answer TXT (Q1/Q2)")
    ap.add_argument("--config", default=None, help="Optional config JSON to adjust weights/tolerances")
    ap.add_argument("--out", default=None, help="Optional output JSON path")
    args = ap.parse_args()
    cfg = load_config(args.config)
    report = evaluate(args.json_path, args.answer_path, cfg)
    # Print summary
    print("=== Evaluation Report ===")
    print(f"Scenario : {report['json_file']}")
    print(f"Answers  : {report['answer_file']}")
    print(f"Total    : {report['total_score']} / {report['max_score']}")
    print("\n-- Q1 --")
    print(f"  Parsed: {report['Q1']['parsed']} | GT: {report['Q1']['ground_truth']} | Score: {report['Q1']['score']}/{report['Q1']['max']}")
    print("\n-- Q2 --")
    br = report["Q2"]["breakdown"]
    print(f"  Score: {report['Q2']['score']}/{report['Q2']['max']}")
    print(f"  Units/Frames: {br['units_frames']['score']}/{br['units_frames']['max']} (hits={br['units_frames']['hits']})")
    print(f"  Model Comp.: {br['model_comparison']['score']}/{br['model_comparison']['max']} (best={br['model_comparison']['best_model']})")
    print(f"  Evidence   : {br['evidence']['score']}/{br['evidence']['max']} (streams={br['evidence']['streams']}, ts_hits={br['evidence']['timestamp_hits']}, event_hits={br['evidence']['event_hits']})")
    print(f"  Quantitative: {br['quantitative']['score']}/{br['quantitative']['max']} (hits={br['quantitative']['hits']})")
    print(f"  Conclusion : {br['conclusion']['score']}/{br['conclusion']['max']}")
    if report["hints"]:
        print("\nHints:")
        for h in report["hints"]:
            print(" - " + h)
    # Save JSON
    out = args.out or (os.path.splitext(args.answer_path)[0] + "_eval_v2.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"\nSaved JSON report to: {out}")

if __name__ == "__main__":
    main()
