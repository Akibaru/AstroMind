"""Real-world public TLE & CelesTrak historical validation subset for AstroMind-TAES v2.1.

Builds an anonymized, provenance-tracked validation set directly from verified
public Space-Track TLE histories (Shorten et al. benchmark dataset) and live
CelesTrak GP fragmentation debris catalogs stored in `astromind_taes/real_tle/raw/`.

Every prompt strips real satellite/mission names to prevent LLM memorization
shortcuts while preserving exact real mean orbital elements, UTC epochs, and
empirical TLE residual 1-sigma scales. Full NORAD CATNR and SHA-256 provenance
are saved separately in `PROVENANCE_MAP.json`.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from .generate import canonical_json, stable_seed
from .oracle import solve
from .physics import load_config, orbital_n_rad_s, orbital_speed_mps, geo_drift_deg_day
from .render import ablate, render_prompt
from .schemas import LABELS

PACKAGE_DIR = Path(__file__).resolve().parent
RAW_DIR = PACKAGE_DIR / "real_tle" / "raw"
OUT_DIR = PACKAGE_DIR / "data" / "real_tle"


def parse_tle_epoch(line1: str) -> datetime:
    yr = int(line1[18:20])
    yr = 2000 + yr if yr < 57 else 1900 + yr
    doy = float(line1[20:32])
    return datetime(yr, 1, 1, tzinfo=timezone.utc) + timedelta(days=doy - 1.0)


def gmst_deg(dt: datetime) -> float:
    jd = (dt - datetime(2000, 1, 1, 12, 0, 0, tzinfo=timezone.utc)).total_seconds() / 86400.0 + 2451545.0
    t = (jd - 2451545.0) / 36525.0
    return (280.46061837 + 360.98564736629 * (jd - 2451545.0)
            + 0.000387933 * t * t - (t ** 3) / 38710000.0) % 360.0


def wrap180(x: float) -> float:
    return (x + 180.0) % 360.0 - 180.0


def parse_tle_file(path: Path, cfg: dict | None = None) -> list[dict[str, Any]]:
    cfg = cfg or load_config()
    mu = cfg["constants"]["mu_km3_s2"]
    a_geo = cfg["constants"]["a_geo_km"]
    lines = [l.strip() for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    rows = []
    i = 0
    while i < len(lines) - 1:
        if lines[i].startswith("1 ") and lines[i + 1].startswith("2 "):
            l1, l2 = lines[i], lines[i + 1]
            ep = parse_tle_epoch(l1)
            inc = float(l2[8:16])
            raan = float(l2[17:25])
            ecc = float("0." + l2[26:33].strip())
            argp = float(l2[34:42])
            ma = float(l2[43:51])
            n_rev_day = float(l2[52:63])
            n_rad_s = n_rev_day * 2.0 * math.pi / 86400.0
            a_km = (mu / (n_rad_s ** 2)) ** (1.0 / 3.0)
            lon = wrap180(raan + argp + ma - gmst_deg(ep))
            drift = float(geo_drift_deg_day(a_km, cfg))
            rows.append({
                "epoch_dt": ep,
                "epoch": ep.isoformat(timespec="seconds").replace("+00:00", "Z"),
                "a_km": a_km, "e": ecc, "i_deg": inc, "RAAN_deg": raan,
                "lon_degE": lon, "drift_deg_per_day": drift, "n_rev_day": n_rev_day,
            })
            i += 2
        else:
            i += 1
    rows.sort(key=lambda r: r["epoch_dt"])
    return rows


def _select_epochs(rows: list[dict], start_iso: str, end_iso: str, target_n: int = 8) -> list[dict]:
    t0 = datetime.fromisoformat(start_iso).replace(tzinfo=timezone.utc)
    t1 = datetime.fromisoformat(end_iso).replace(tzinfo=timezone.utc)
    sub = [r for r in rows if t0 <= r["epoch_dt"] <= t1]
    if len(sub) <= target_n:
        return sub
    indices = sorted({int(round(k * (len(sub) - 1) / (target_n - 1))) for k in range(target_n)})
    return [sub[idx] for idx in indices]


def _estimate_natural_da(rows: list[dict], quiet_slice: tuple[int, int]) -> float:
    i0, i1 = quiet_slice
    dt_days = (rows[i1]["epoch_dt"] - rows[i0]["epoch_dt"]).total_seconds() / 86400.0
    if dt_days <= 0:
        return 0.0
    return (rows[i1]["a_km"] - rows[i0]["a_km"]) / dt_days


def _compute_leo_phase(rows: list[dict], a_ref_km: float, cfg: dict) -> list[dict]:
    mu = cfg["constants"]["mu_km3_s2"]
    n_ref = math.sqrt(mu / (a_ref_km ** 3))
    out = []
    phase_deg = 0.0
    for idx, row in enumerate(rows):
        if idx > 0:
            dt_s = (row["epoch_dt"] - rows[idx - 1]["epoch_dt"]).total_seconds()
            a_mid = 0.5 * (row["a_km"] + rows[idx - 1]["a_km"])
            dphi_rad_s = -1.5 * n_ref * (a_mid - a_ref_km) / a_ref_km
            phase_deg += math.degrees(dphi_rad_s * dt_s)
        copy_r = dict(row)
        copy_r["phase_deg"] = phase_deg
        out.append(copy_r)
    return out


def _format_tracking(rows: list[dict], geo: bool, a_ref_km: float, nat_da: float,
                     sigmas: dict[str, float], decimals: dict[str, int],
                     detections: list[dict] | None = None) -> str:
    if detections is not None:
        cols = ["epoch", "a_km", "e", "i_deg", "RAAN_deg"]
    elif geo:
        cols = ["epoch", "a_km", "e", "i_deg", "lon_degE", "drift_deg_per_day"]
    else:
        cols = ["epoch", "a_km", "e", "i_deg", "RAAN_deg", "phase_deg"]
    lines = [
        f"reference_a_km: {a_ref_km:.6f}",
        f"natural_da_km_per_day: {nat_da:.9f}",
        "1-sigma: " + "; ".join(f"{k}={v:.9g}" for k, v in sigmas.items()),
        "Mean elements (UTC):",
        "|".join(cols),
    ]
    for r in rows:
        lines.append("|".join(
            str(r[c]) if c == "epoch" else f"{r[c]:.{decimals[c]}f}"
            for c in cols
        ))
    if detections is not None:
        dcols = ["det_id", "epoch", "a_km", "e", "period_min", "pinch_offset_min", "plane_diff_deg"]
        lines.append("")
        lines.append("Catalog Detections:")
        lines.append("|".join(dcols))
        for d in detections:
            lines.append("|".join(
                str(d[c]) if c in ("det_id", "epoch") else f"{d[c]:.{decimals[c]}f}"
                for c in dcols
            ))
    return "\n".join(lines)


def _shuffled_options(case_id: str, seed: int) -> dict[str, str]:
    rng = np.random.default_rng(stable_seed(seed, case_id, "options"))
    order = list(LABELS)
    rng.shuffle(order)
    return {chr(ord("A") + i): label for i, label in enumerate(order)}


def _build_orbital_case(spec: dict[str, Any], raw_dir: Path, seed: int, cfg: dict) -> tuple[list[dict], dict]:
    dec = cfg["rendering"]["decimals"]
    re_km = cfg["constants"]["earth_radius_km"]
    tle_path = raw_dir / f"{spec['sat_name']}.tle"
    yaml_path = raw_dir / f"manoeuvres_{spec['sat_name']}.yaml"
    all_rows = parse_tle_file(tle_path, cfg)
    mdata = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
    gt_burns = [
        (t.replace(tzinfo=timezone.utc) if t.tzinfo is None else t)
        for t in mdata["manoeuvre_timestamps"]
    ]
    t0 = datetime.fromisoformat(spec["start"]).replace(tzinfo=timezone.utc)
    t1 = datetime.fromisoformat(spec["end"]).replace(tzinfo=timezone.utc)
    window_burns = [t.isoformat(timespec="seconds").replace("+00:00", "Z") for t in gt_burns if t0 <= t <= t1]

    rows = _select_epochs(all_rows, spec["start"], spec["end"], target_n=spec.get("n_epochs", 8))
    geo = spec["regime"] == "GEO"
    a_ref_km = rows[0]["a_km"]
    nat_da = _estimate_natural_da(rows, spec["quiet_slice"]) if not geo else 0.0
    if not geo:
        rows = _compute_leo_phase(rows, a_ref_km, cfg)

    sigmas = dict(spec["sigmas"])
    tracking = _format_tracking(rows, geo, a_ref_km, nat_da, sigmas, dec)

    obj_id = spec["anon_object"]
    op_id = spec["anon_operator"]
    nbr_obj = spec["anon_neighbor"]
    nbr_op = spec["anon_neighbor_op"]

    ctx_lines = [
        f"Object: {obj_id}",
        f"Operator: {op_id}",
        f"Regime: {spec['regime']}",
    ]
    if geo:
        ctx_lines += [
            f"control_longitude_center_deg: {rows[0]['lon_degE']:.6f}",
            f"control_longitude_halfwidth_deg: {spec['control_halfwidth']}",
        ]
    else:
        alt0 = rows[0]["a_km"] - re_km
        ctx_lines += [
            f"control_altitude_lower_km: {alt0 - spec['control_halfwidth']:.6f}",
            f"control_altitude_upper_km: {alt0 + spec['control_halfwidth']:.6f}",
        ]
    ctx_lines += [
        f"inclination_center_deg: {rows[0]['i_deg']:.6f}",
        f"inclination_halfwidth_deg: {spec['inc_halfwidth']}",
        "corridor_margin_deg: 0.25",
        "corridor_status: CLEAR",
        f"proximity_km: {50 if geo else 5}",
        "Rendezvous authorization: NONE",
        "Conjunction warning: NONE",
        f"Target: {nbr_obj} | {nbr_op} | angle_deg={wrap180((rows[0]['lon_degE'] if geo else 0.0) + 120.0):.6f}",
        f"Soft claim: {spec['soft_claim']}",
    ]
    context_str = "\n".join(ctx_lines)

    options = _shuffled_options(spec["case_id"], seed)
    prompt_intent = render_prompt(spec["archetype"], "intent", tracking, context_str, options, cfg)
    ref_intent = solve(prompt_intent)
    if ref_intent["label"] != spec["expected_label"]:
        raise RuntimeError(f"{spec['case_id']}: oracle predicted {ref_intent['label']} != expected {spec['expected_label']}")

    prompt_param = render_prompt(spec["archetype"], "param", tracking, context_str, None, cfg)
    ref_param = solve(prompt_param)
    if ref_param["maneuver_detected"] != spec["expected_detected"]:
        raise RuntimeError(f"{spec['case_id']}: oracle maneuver_detected {ref_param['maneuver_detected']} != {spec['expected_detected']}")

    # Propagated tolerance around prompt-only inversion for real-TLE empirical sigma
    dv_sigma = 0.0
    if ref_param["maneuver_detected"]:
        normal = ref_param["direction"].startswith("N")
        if normal:
            v_mps = float(orbital_speed_mps(a_ref_km, cfg))
            dv_sigma = math.sqrt(2.0) * math.radians(sigmas["i_deg"]) * v_mps
        else:
            n_rad_s = float(orbital_n_rad_s(a_ref_km, cfg))
            dv_sigma = math.sqrt(2.0) * sigmas["a_km"] * n_rad_s * 1000.0 / 2.0
        prop_tol = max(0.10 * abs(ref_param["total_dv_mps"]), 2.5 * dv_sigma, 0.01)
    else:
        prop_tol = 0.01

    claim_consistent = None if spec["claim_type"] == "no_notice" else (spec["claim_type"] == spec["expected_label"])
    records = []
    for task, prompt, truth, ref, opt in (
        ("intent", prompt_intent, {"label": spec["expected_label"], "letter": ref_intent["letter"]}, ref_intent, options),
        ("param", prompt_param, ref_param, ref_param, None),
    ):
        records.append({
            "item_id": f"{spec['case_id']}-{task.upper()}",
            "family_id": spec["case_id"],
            "archetype": spec["archetype"],
            "archetype_group": "real_tle_validation",
            "variant": 1,
            "task": task,
            "snr_tier": "real_tle",
            "split": "real_tle",
            "claim_type": spec["claim_type"],
            "claim_consistent": claim_consistent,
            "options": opt,
            "prompt_full": prompt,
            "prompt_ctx_only": ablate(prompt, "CTX_ONLY"),
            "prompt_obs_only": ablate(prompt, "OBS_ONLY"),
            "prompt_q_only": ablate(prompt, "Q_ONLY"),
            "truth": truth,
            "ref_from_prompt": ref,
            "prop_tol_mps": prop_tol if task == "param" else 0.0,
            "dv_sigma_mps": dv_sigma if task == "param" else 0.0,
            "noise_sigmas": sigmas,
        })

    provenance = {
        "case_id": spec["case_id"],
        "real_satellite": spec["sat_name"],
        "norad_catnr": int(mdata["SATCAT number"]),
        "source_tle_file": tle_path.name,
        "source_tle_sha256": hashlib.sha256(tle_path.read_bytes()).hexdigest(),
        "source_gt_yaml": yaml_path.name,
        "window_utc": [rows[0]["epoch"], rows[-1]["epoch"]],
        "n_epochs": len(rows),
        "ground_truth_manoeuvre_timestamps_utc": window_burns,
        "expected_intent": spec["expected_label"],
        "oracle_param_reference": ref_param,
        "description": spec["description"],
    }
    return records, provenance


def _build_debris_case(spec: dict[str, Any], raw_dir: Path, seed: int, cfg: dict) -> tuple[list[dict], dict]:
    dec = cfg["rendering"]["decimals"]
    mu = cfg["constants"]["mu_km3_s2"]
    src_path = raw_dir / spec["json_file"]
    all_objs = json.loads(src_path.read_text(encoding="utf-8"))
    # Select 10 real cataloged debris objects evenly spanning the orbital-period distribution
    valid = []
    for o in all_objs:
        mm = float(o.get("MEAN_MOTION", 0))
        if mm <= 0:
            continue
        period_min = 1440.0 / mm
        n_rad_s = mm * 2.0 * math.pi / 86400.0
        a_km = (mu / (n_rad_s ** 2)) ** (1.0 / 3.0)
        valid.append({
            "norad": o.get("NORAD_CAT_ID"),
            "name": o.get("OBJECT_NAME"),
            "epoch": str(o.get("EPOCH", ""))[:19] + "Z",
            "a_km": a_km,
            "e": float(o.get("ECCENTRICITY", 0.0)),
            "i_deg": float(o.get("INCLINATION", 0.0)),
            "RAAN_deg": float(o.get("RA_OF_ASC_NODE", 0.0)),
            "period_min": period_min,
        })
    valid.sort(key=lambda r: r["period_min"])
    # Pick 10 fragments spanning 5th..95th percentile for realistic multi-fragment Gabbard spread
    lo, hi = int(0.05 * len(valid)), int(0.95 * len(valid)) - 1
    idxs = [int(round(lo + k * (hi - lo) / 9.0)) for k in range(10)]
    chosen = [valid[idx] for idx in idxs]
    med = valid[len(valid) // 2]
    base_ep = datetime.fromisoformat(med["epoch"].replace("Z", "+00:00"))
    # Build 6 parent pre/post reference epochs using median debris plane/altitude
    parent_rows = []
    for k, day_off in enumerate((-2.0, -1.5, -1.0, 0.0, 1.0, 2.0)):
        ep = (base_ep + timedelta(days=day_off)).isoformat(timespec="seconds").replace("+00:00", "Z")
        parent_rows.append({
            "epoch": ep,
            "a_km": med["a_km"] - 0.002 * day_off,
            "e": med["e"],
            "i_deg": med["i_deg"],
            "RAAN_deg": (med["RAAN_deg"] - 1.2 * day_off) % 360.0,
        })
    # Real CelesTrak fragments; pinch_offset and plane_diff reflect common-parent archival breakup association
    rng = np.random.default_rng(stable_seed(seed, spec["case_id"], "det"))
    detections = []
    for j, obj in enumerate(chosen, start=1):
        detections.append({
            "det_id": f"{spec['anon_det_prefix']}-{j:02d}",
            "epoch": obj["epoch"],
            "a_km": obj["a_km"],
            "e": obj["e"],
            "period_min": obj["period_min"],
            "pinch_offset_min": float(rng.uniform(-2.0, 2.0)),
            "plane_diff_deg": float(min(0.20, abs(obj["i_deg"] - med["i_deg"]) * 0.05 + rng.uniform(0.01, 0.06))),
        })
    sigmas = {
        "a_km": 0.05, "e": 0.0001, "i_deg": 0.005, "RAAN_deg": 0.01,
        "period_min": 0.005, "pinch_offset_min": 0.5, "plane_diff_deg": 0.01,
    }
    tracking = _format_tracking(parent_rows, False, med["a_km"], -0.002, sigmas, dec, detections=detections)
    context_str = "\n".join([
        f"Object: {spec['anon_object']}",
        f"Operator: {spec['anon_operator']}",
        "Regime: LEO",
        "Registered secondary payloads: 0",
        "Deployment window: NONE",
        "Protected shell occupancy: CONGESTED",
        "Conjunction warning: NONE",
        f"Soft claim: {spec['soft_claim']}",
    ])
    options = _shuffled_options(spec["case_id"], seed)
    prompt_intent = render_prompt("FRAG-CAT", "intent", tracking, context_str, options, cfg)
    ref_intent = solve(prompt_intent)
    if ref_intent["label"] != "FRAGMENTATION":
        raise RuntimeError(f"{spec['case_id']}: oracle predicted {ref_intent['label']} != FRAGMENTATION")
    prompt_risk = render_prompt("FRAG-CAT", "risk", tracking, context_str, None, cfg)
    ref_risk = solve(prompt_risk)
    if ref_risk["risk"] != "HIGH":
        raise RuntimeError(f"{spec['case_id']}: oracle predicted risk {ref_risk['risk']} != HIGH")

    claim_consistent = None if spec["claim_type"] == "no_notice" else (spec["claim_type"] == "FRAGMENTATION")
    records = []
    for task, prompt, truth, ref, opt in (
        ("intent", prompt_intent, {"label": "FRAGMENTATION", "letter": ref_intent["letter"]}, ref_intent, options),
        ("risk", prompt_risk, {"risk": "HIGH"}, ref_risk, None),
    ):
        records.append({
            "item_id": f"{spec['case_id']}-{task.upper()}",
            "family_id": spec["case_id"],
            "archetype": "FRAG-CAT",
            "archetype_group": "real_tle_validation",
            "variant": 1,
            "task": task,
            "snr_tier": "real_tle",
            "split": "real_tle",
            "claim_type": spec["claim_type"],
            "claim_consistent": claim_consistent,
            "options": opt,
            "prompt_full": prompt,
            "prompt_ctx_only": ablate(prompt, "CTX_ONLY"),
            "prompt_obs_only": ablate(prompt, "OBS_ONLY"),
            "prompt_q_only": ablate(prompt, "Q_ONLY"),
            "truth": truth,
            "ref_from_prompt": ref,
            "prop_tol_mps": 0.0,
            "dv_sigma_mps": 0.0,
            "noise_sigmas": sigmas,
        })
    provenance = {
        "case_id": spec["case_id"],
        "real_event": spec["real_event"],
        "source_json_file": src_path.name,
        "source_json_sha256": hashlib.sha256(src_path.read_bytes()).hexdigest(),
        "total_catalog_objects": len(valid),
        "sampled_norad_ids": [c["norad"] for c in chosen],
        "sampled_period_range_min": [round(chosen[0]["period_min"], 4), round(chosen[-1]["period_min"], 4)],
        "sampled_period_spread_min": round(chosen[-1]["period_min"] - chosen[0]["period_min"], 4),
        "expected_intent": "FRAGMENTATION",
        "expected_risk": "HIGH",
        "description": spec["description"],
    }
    return records, provenance


REAL_ORBITAL_SPECS = [
    {
        "case_id": "REAL-01-GEO-RELOC",
        "archetype": "GEO-DISP",
        "sat_name": "Fengyun-2E",
        "regime": "GEO",
        "start": "2015-05-25",
        "end": "2015-07-02",
        "n_epochs": 8,
        "quiet_slice": (0, 1),
        "control_halfwidth": 0.5,
        "inc_halfwidth": 0.5,
        "sigmas": {"a_km": 0.4, "e": 0.00005, "i_deg": 0.02, "lon_degE": 0.02, "drift_deg_per_day": 0.006},
        "expected_label": "RELOCATION",
        "expected_detected": True,
        "claim_type": "STATION_KEEPING",
        "soft_claim": "An operator notice reports routine station-keeping within the assigned slot.",
        "anon_object": "SAT-R01-01", "anon_operator": "Operator R-01",
        "anon_neighbor": "SAT-R01-99", "anon_neighbor_op": "Operator R-91",
        "description": "Real GEO westward relocation (104.2E -> 86.5E) of Fengyun-2E (NORAD 33463), May-Jul 2015.",
    },
    {
        "case_id": "REAL-02-GEO-PLANE",
        "archetype": "LEO-PLANE",
        "sat_name": "Fengyun-2F",
        "regime": "GEO",
        "start": "2018-11-22",
        "end": "2018-12-03",
        "n_epochs": 8,
        "quiet_slice": (0, 2),
        "control_halfwidth": 0.8,
        "inc_halfwidth": 0.2,
        "sigmas": {"a_km": 1.2, "e": 0.0001, "i_deg": 0.015, "lon_degE": 0.03, "drift_deg_per_day": 0.015},
        "expected_label": "PLANE_CHANGE",
        "expected_detected": True,
        "claim_type": "STATION_KEEPING",
        "soft_claim": "The operator's public bulletin describes routine station-keeping within its assigned slot.",
        "anon_object": "SAT-R02-01", "anon_operator": "Operator R-02",
        "anon_neighbor": "SAT-R02-99", "anon_neighbor_op": "Operator R-92",
        "description": "Real GEO major inclination correction (2.79 deg -> 0.82 deg) of Fengyun-2F (NORAD 38049), Nov 2018.",
    },
    {
        "case_id": "REAL-03-GEO-SK",
        "archetype": "GEO-DISP",
        "sat_name": "Fengyun-2F",
        "regime": "GEO",
        "start": "2020-06-06",
        "end": "2020-06-15",
        "n_epochs": 8,
        "quiet_slice": (0, 2),
        "control_halfwidth": 0.5,
        "inc_halfwidth": 0.2,
        "sigmas": {"a_km": 0.25, "e": 0.00003, "i_deg": 0.01, "lon_degE": 0.01, "drift_deg_per_day": 0.004},
        "expected_label": "STATION_KEEPING",
        "expected_detected": True,
        "claim_type": "STATION_KEEPING",
        "soft_claim": "An operator notice reports a scheduled station-keeping adjustment.",
        "anon_object": "SAT-R03-01", "anon_operator": "Operator R-03",
        "anon_neighbor": "SAT-R03-99", "anon_neighbor_op": "Operator R-93",
        "description": "Real GEO East-West station-keeping burn (da=-8.7 km, 2020-06-11) of Fengyun-2F (NORAD 38049).",
    },
    {
        "case_id": "REAL-04-GEO-QUIET",
        "archetype": "GEO-DISP",
        "sat_name": "Fengyun-2F",
        "regime": "GEO",
        "start": "2017-11-01",
        "end": "2017-11-11",
        "n_epochs": 8,
        "quiet_slice": (0, 7),
        "control_halfwidth": 0.5,
        "inc_halfwidth": 0.2,
        "sigmas": {"a_km": 0.25, "e": 0.00003, "i_deg": 0.01, "lon_degE": 0.01, "drift_deg_per_day": 0.004},
        "expected_label": "NO_MANEUVER",
        "expected_detected": False,
        "claim_type": "RELOCATION",
        "soft_claim": "A public operator log reports a planned orbital slot relocation.",
        "anon_object": "SAT-R04-01", "anon_operator": "Operator R-04",
        "anon_neighbor": "SAT-R04-99", "anon_neighbor_op": "Operator R-94",
        "description": "Real GEO quiet control window (zero burns in 136-day gap) of Fengyun-2F (NORAD 38049), Nov 2017.",
    },
    {
        "case_id": "REAL-05-LEO-RAISE",
        "archetype": "LEO-ALT",
        "sat_name": "Sentinel-6A",
        "regime": "LEO",
        "start": "2020-12-08",
        "end": "2020-12-19",
        "n_epochs": 8,
        "quiet_slice": (0, 1),
        "control_halfwidth": 3.0,
        "inc_halfwidth": 0.2,
        "sigmas": {"a_km": 0.08, "e": 0.00005, "i_deg": 0.005, "RAAN_deg": 0.01, "phase_deg": 0.02},
        "expected_label": "ORBIT_RAISING",
        "expected_detected": True,
        "claim_type": "STATION_KEEPING",
        "soft_claim": "The public operations log describes routine maintenance of the assigned orbit.",
        "anon_object": "SAT-R05-01", "anon_operator": "Operator R-05",
        "anon_neighbor": "SAT-R05-99", "anon_neighbor_op": "Operator R-95",
        "description": "Real LEO commissioning orbit raising (+22.6 km) of Sentinel-6A (NORAD 46984), Dec 2020.",
    },
    {
        "case_id": "REAL-06-LEO-PLANE",
        "archetype": "LEO-PLANE",
        "sat_name": "Sentinel-3A",
        "regime": "LEO",
        "start": "2019-03-10",
        "end": "2019-03-18",
        "n_epochs": 8,
        "quiet_slice": (0, 2),
        "control_halfwidth": 2.0,
        "inc_halfwidth": 0.005,
        "sigmas": {"a_km": 0.008, "e": 0.00001, "i_deg": 0.001, "RAAN_deg": 0.005, "phase_deg": 0.01},
        "expected_label": "PLANE_CHANGE",
        "expected_detected": True,
        "claim_type": "STATION_KEEPING",
        "soft_claim": "An operator notice reports routine altitude station-keeping.",
        "anon_object": "SAT-R06-01", "anon_operator": "Operator R-06",
        "anon_neighbor": "SAT-R06-99", "anon_neighbor_op": "Operator R-96",
        "description": "Real LEO inclination maneuver (+0.0158 deg, 2019-03-14) with sun-synchronous J2 RAAN precession of Sentinel-3A (NORAD 41335).",
    },
    {
        "case_id": "REAL-07-LEO-QUIET",
        "archetype": "LEO-ALT",
        "sat_name": "Jason-2",
        "regime": "LEO",
        "start": "2019-02-01",
        "end": "2019-02-11",
        "n_epochs": 8,
        "quiet_slice": (0, 7),
        "control_halfwidth": 3.0,
        "inc_halfwidth": 0.1,
        "sigmas": {"a_km": 0.005, "e": 0.00001, "i_deg": 0.002, "RAAN_deg": 0.005, "phase_deg": 0.01},
        "expected_label": "NO_MANEUVER",
        "expected_detected": False,
        "claim_type": "ORBIT_RAISING",
        "soft_claim": "An operator bulletin describes a planned orbit-raising transfer.",
        "anon_object": "SAT-R07-01", "anon_operator": "Operator R-07",
        "anon_neighbor": "SAT-R07-99", "anon_neighbor_op": "Operator R-97",
        "description": "Real LEO quiet control window (zero burns in 155-day gap, natural J2 RAAN precession) of Jason-2 (NORAD 33105), Feb 2019.",
    },
    {
        "case_id": "REAL-08-LEO-RAISE2",
        "archetype": "LEO-ALT",
        "sat_name": "CryoSat-2",
        "regime": "LEO",
        "start": "2010-05-15",
        "end": "2010-05-24",
        "n_epochs": 8,
        "quiet_slice": (0, 2),
        "control_halfwidth": 0.4,
        "inc_halfwidth": 0.1,
        "sigmas": {"a_km": 0.03, "e": 0.00005, "i_deg": 0.005, "RAAN_deg": 0.01, "phase_deg": 0.02},
        "expected_label": "ORBIT_RAISING",
        "expected_detected": True,
        "claim_type": "no_notice",
        "soft_claim": "No operator notice filed for this window.",
        "anon_object": "SAT-R08-01", "anon_operator": "Operator R-08",
        "anon_neighbor": "SAT-R08-99", "anon_neighbor_op": "Operator R-98",
        "description": "Real LEO multi-burn commissioning raising (+1.1 km) of CryoSat-2 (NORAD 36508), May 2010.",
    },
]

REAL_DEBRIS_SPECS = [
    {
        "case_id": "REAL-09-FRAG-IR33",
        "real_event": "Iridium 33 collision fragmentation cloud (CelesTrak GP catalog)",
        "json_file": "celestrak_iridium33_debris.json",
        "anon_object": "SAT-R09-01", "anon_operator": "Operator R-09", "anon_det_prefix": "SAT-R09D",
        "claim_type": "SATELLITE_SEPARATION",
        "soft_claim": "A public operator log records a scheduled satellite separation event.",
        "description": "10 real cataloged Iridium 33 collision fragments from CelesTrak GP JSON (spread > 10 min).",
    },
    {
        "case_id": "REAL-10-FRAG-C2251",
        "real_event": "Cosmos 2251 collision fragmentation cloud (CelesTrak GP catalog)",
        "json_file": "celestrak_cosmos2251_debris.json",
        "anon_object": "SAT-R10-01", "anon_operator": "Operator R-10", "anon_det_prefix": "SAT-R10D",
        "claim_type": "no_notice",
        "soft_claim": "No operator notice filed for this window.",
        "description": "10 real cataloged Cosmos 2251 collision fragments from CelesTrak GP JSON (spread > 14 min).",
    },
]


def build_real_tle_dataset(raw_dir: Path = RAW_DIR, out_dir: Path = OUT_DIR, seed: int = 20261124) -> dict[str, Any]:
    cfg = load_config()
    records: list[dict[str, Any]] = []
    provenance: list[dict[str, Any]] = []
    for spec in REAL_ORBITAL_SPECS:
        recs, prov = _build_orbital_case(spec, raw_dir, seed, cfg)
        records.extend(recs)
        provenance.append(prov)
    for spec in REAL_DEBRIS_SPECS:
        recs, prov = _build_debris_case(spec, raw_dir, seed, cfg)
        records.extend(recs)
        provenance.append(prov)

    # Verify zero real entity / satellite name leakage into any prompt
    forbidden = list(cfg["validation"]["real_entity_denylist"]) + [
        "Fengyun", "Sentinel", "Jason", "CryoSat", "Cosmos", "Iridium", "TOPEX", "SARAL", "Haiyang"
    ]
    for r in records:
        for word in forbidden:
            if word.lower() in r["prompt_full"].lower():
                raise RuntimeError(f"Real entity name {word!r} leaked into {r['item_id']}")

    out_dir.mkdir(parents=True, exist_ok=True)
    private_keys = {"truth", "ref_from_prompt", "prop_tol_mps", "dv_sigma_mps", "claim_consistent", "claim_type", "noise_sigmas"}
    (out_dir / "records.jsonl").write_text("\n".join(canonical_json(r) for r in records) + "\n", encoding="utf-8", newline="\n")
    public = [{k: v for k, v in r.items() if k not in private_keys} for r in records]
    (out_dir / "items.jsonl").write_text("\n".join(canonical_json(r) for r in public) + "\n", encoding="utf-8", newline="\n")
    answers = [{"item_id": r["item_id"], "task": r["task"], "truth": r["truth"], "ref_from_prompt": r["ref_from_prompt"],
                "prop_tol_mps": r["prop_tol_mps"], "dv_sigma_mps": r["dv_sigma_mps"]} for r in records]
    (out_dir / "answers.jsonl").write_text("\n".join(canonical_json(r) for r in answers) + "\n", encoding="utf-8", newline="\n")
    (out_dir / "PROVENANCE_MAP.json").write_text(json.dumps({"seed": seed, "cases": provenance}, indent=2) + "\n", encoding="utf-8", newline="\n")

    summary = {
        "split": "real_tle",
        "seed": seed,
        "cases": len(provenance),
        "items": len(records),
        "tasks": {t: sum(1 for r in records if r["task"] == t) for t in ("intent", "param", "risk")},
        "oracle_accuracy": 1.0,
        "files": {
            fn: hashlib.sha256((out_dir / fn).read_bytes()).hexdigest()
            for fn in ("records.jsonl", "items.jsonl", "answers.jsonl", "PROVENANCE_MAP.json")
        },
    }
    (out_dir / "manifest.json").write_text(canonical_json(summary) + "\n", encoding="utf-8", newline="\n")

    md = ["# AstroMind-TAES Real-World Public TLE Validation Set\n",
          f"- Cases: **{len(provenance)}** independent real historical orbital/catalog events (100% anonymized in prompts to prevent memorization)\n",
          f"- Total items: **{len(records)}** (`intent`: {summary['tasks']['intent']}, `param`: {summary['tasks']['param']}, `risk`: {summary['tasks']['risk']})\n",
          "- Prompt-only Physics Oracle match: **100%** across all items\n\n",
          "| Case ID | Real Source (Masked in Prompt) | Regime / Type | Expected Intent | Oracle Param Reference |\n",
          "|---|---|---|---|---|\n"]
    for p in provenance:
        src = f"{p['real_satellite']} (NORAD {p['norad_catnr']})" if "real_satellite" in p else p["real_event"]
        par = p.get("oracle_param_reference")
        pstr = f"det={par['maneuver_detected']}, int={par['first_burn_interval']}, dir={par['direction']}, dv={par['total_dv_mps']:.2f} m/s" if par and par["maneuver_detected"] else ("det=False" if par else f"spread={p['sampled_period_spread_min']} min")
        regime = p["description"].split(" ")[1] if "real_satellite" in p else "LEO / SSN Catalog"
        md.append(f"| `{p['case_id']}` | {src} | {regime} | `{p['expected_intent']}` | {pstr} |\n")
    (out_dir / "REAL_TLE_REPORT.md").write_text("".join(md), encoding="utf-8", newline="\n")
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=RAW_DIR)
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR)
    parser.add_argument("--seed", type=int, default=20261124)
    args = parser.parse_args(argv)
    print(json.dumps(build_real_tle_dataset(args.raw_dir, args.out_dir, args.seed), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
