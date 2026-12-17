"""Reference solver. Its sole input is the displayed FULL prompt, never metadata."""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal
import math
import re

import numpy as np

from .render import parse_blocks

NUMBER = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"


def _number(text, key):
    match = re.search(re.escape(key) + r"\s*[:=]\s*(" + NUMBER + ")", text)
    if not match:
        raise ValueError(f"Missing displayed number: {key}")
    return float(match.group(1))


def _rule_number(rules, *patterns):
    """Read a displayed rule value, accepting the earlier prose as well."""
    for pattern in patterns:
        match = re.search(pattern, rules)
        if match:
            return float(match.group(1))
    raise ValueError(f"Missing displayed rule value: {patterns[0]}")


def _field(text, key):
    match = re.search(r"(?m)^" + re.escape(key) + r":\s*(.+)$", text)
    if not match:
        raise ValueError(f"Missing context field: {key}")
    return match.group(1).strip()


def _tables(text):
    tables, header, rows = [], None, []
    for line in text.splitlines() + [""]:
        if "|" not in line:
            if header:
                tables.append(rows)
                header, rows = None, []
            continue
        parts = [part.strip() for part in line.split("|")]
        if header is None:
            header = parts
        else:
            row = {}
            for name, value in zip(header, parts):
                row[name] = value if name in ("epoch", "det_id") else float(value)
            rows.append(row)
    return tables


def parse_prompt(prompt: str):
    blocks = parse_blocks(prompt)
    if (set(blocks) != {"TASK", "CONTEXT", "TRACKING DATA", "QUESTION"}
            or any(value == "[NOT PROVIDED]" for value in blocks.values())):
        raise ValueError("The oracle requires the complete prompt")
    tables = _tables(blocks["TRACKING DATA"])
    if not tables or len(tables[0]) < 2:
        raise ValueError("Missing tracking epochs")
    return blocks, tables[0], tables[1] if len(tables) > 1 else []


def wrap_deg(value):
    return (value + 180) % 360 - 180


def _inclination_excursion_deg(rows):
    """Compare displayed decimal angles without cancellation at exact bounds."""
    return abs(Decimal(str(rows[-1]["i_deg"])) - Decimal(str(rows[0]["i_deg"])))


def exposure(blocks, rows):
    context = blocks["CONTEXT"]
    reference_a_km = _number(blocks["TRACKING DATA"], "reference_a_km")
    channel = "lon_degE" if "lon_degE" in rows[0] else "phase_deg"
    targets = re.findall(r"(?m)^Target: (SAT-K\d+-\d+) \| (Operator K-\d+) \| angle_deg=(" + NUMBER + ")$", context)
    operator = _field(context, "Operator")
    candidates = []
    for target_id, target_operator, angle in targets:
        if target_operator == operator:
            continue
        angle = float(angle)
        d_end_km = math.radians(abs(wrap_deg(rows[-1][channel] - angle))) * reference_a_km
        d_start_km = math.radians(abs(wrap_deg(rows[0][channel] - angle))) * reference_a_km
        candidates.append((d_end_km, target_id, d_start_km))
    if not candidates:
        return math.inf, math.inf, False
    d_end_km, target_id, d_start_km = min(candidates)
    authorized = _field(context, "Rendezvous authorization") == f"APPROVED with {target_id}"
    return d_start_km, d_end_km, authorized


def _geo_outlier_filter(blocks, rows, threshold_sigma, sigma_a_km):
    """Reject a lone a spike only when independent GEO drift contradicts it.

    Paired real burns can create an identical semimajor-axis reversal, so an
    a-only median filter would erase genuine station keeping. The displayed
    drift channel must also be consistent with the neighboring linear trend
    and significantly inconsistent with the Gauss-implied drift change.
    """
    if "drift_deg_per_day" not in rows[0]:
        return rows
    tracking, task = blocks["TRACKING DATA"], blocks["TASK"]
    sigma_drift = _number(_field(tracking, "1-sigma"), "drift_deg_per_day")
    natural_da = _number(tracking, "natural_da_km_per_day")
    mu = _number(task, "mu_km3_s2")
    a_geo = _number(task, "GEO_a_km")
    slope = -1.5 * math.sqrt(mu / a_geo ** 3) / a_geo * 180 / math.pi * 86400
    cleaned = [dict(row) for row in rows]
    step_threshold = threshold_sigma * math.sqrt(2) * sigma_a_km
    for index in range(1, len(rows) - 1):
        previous, current, following = rows[index - 1:index + 2]
        before_days = (datetime.fromisoformat(current["epoch"]) - datetime.fromisoformat(previous["epoch"])).total_seconds() / 86400
        after_days = (datetime.fromisoformat(following["epoch"]) - datetime.fromisoformat(current["epoch"])).total_seconds() / 86400
        first_step = current["a_km"] - previous["a_km"] - natural_da * before_days
        second_step = following["a_km"] - current["a_km"] - natural_da * after_days
        if (first_step * second_step >= 0 or abs(first_step) <= step_threshold
                or abs(second_step) <= step_threshold or abs(first_step + second_step) > step_threshold):
            continue
        right_weight = before_days / (before_days + after_days)
        left_weight = 1 - right_weight
        reference_a = left_weight * previous["a_km"] + right_weight * following["a_km"]
        reference_drift = (left_weight * previous["drift_deg_per_day"]
                           + right_weight * following["drift_deg_per_day"])
        a_residual = current["a_km"] - reference_a
        drift_residual = current["drift_deg_per_day"] - reference_drift
        interpolation_factor = math.sqrt(1 + left_weight ** 2 + right_weight ** 2)
        drift_sigma = interpolation_factor * sigma_drift
        joint_sigma = interpolation_factor * math.hypot(sigma_drift, slope * sigma_a_km)
        if (abs(drift_residual) <= threshold_sigma * drift_sigma
                and abs(drift_residual - slope * a_residual) > threshold_sigma * joint_sigma):
            cleaned[index]["a_km"] = reference_a
    return cleaned


def infer_impulses(blocks, rows):
    task, tracking = blocks["TASK"], blocks["TRACKING DATA"]
    mu_km3_s2 = _number(task, "mu_km3_s2")
    drift_km_day = _number(tracking, "natural_da_km_per_day")
    sigma_line = _field(tracking, "1-sigma")
    sigma_a_km = _number(sigma_line, "a_km")
    sigma_i_deg = _number(sigma_line, "i_deg")
    threshold_sigma = float(re.search(r"exceeding (" + NUMBER + r")\*sqrt", task).group(1))
    rows = _geo_outlier_filter(blocks, rows, threshold_sigma, sigma_a_km)
    impulses = []
    for interval, (prev, row) in enumerate(zip(rows, rows[1:]), start=1):
        elapsed_days = (datetime.fromisoformat(row["epoch"]) - datetime.fromisoformat(prev["epoch"])).total_seconds() / 86400
        da_km = row["a_km"] - prev["a_km"] - drift_km_day * elapsed_days
        di_deg = row["i_deg"] - prev["i_deg"]
        a_before_km = prev["a_km"] + drift_km_day * elapsed_days / 2
        n_rad_s = math.sqrt(mu_km3_s2 / a_before_km ** 3)
        v_mps = math.sqrt(mu_km3_s2 / a_before_km) * 1000
        if abs(di_deg) > threshold_sigma * math.sqrt(2) * sigma_i_deg:
            impulses.append({"interval": interval, "direction": "N+" if di_deg > 0 else "N-",
                             "dv_mps": math.radians(di_deg) * v_mps})
        elif abs(da_km) > threshold_sigma * math.sqrt(2) * sigma_a_km:
            impulses.append({"interval": interval, "direction": "T+" if da_km > 0 else "T-",
                             "dv_mps": da_km * n_rad_s * 1000 / 2})
    return impulses


def _catalog(blocks, detections):
    rules = blocks["TASK"] + " " + blocks["QUESTION"]
    pinch_min = _rule_number(rules, r"\|pinch_offset_min\|\s*<=\s*(" + NUMBER + ")")
    plane_deg = _rule_number(rules, r"plane_diff_deg\s*<=\s*(" + NUMBER + ")")
    correlated = [r for r in detections if abs(r["pinch_offset_min"]) <= pinch_min and r["plane_diff_deg"] <= plane_deg]
    spread_min = max(r["period_min"] for r in correlated) - min(r["period_min"] for r in correlated) if correlated else 0
    return len(correlated), spread_min


def _conjunction_warning(context):
    """An absent warning has neither an invented encounter nor a zero miss."""
    warning = _field(context, "Conjunction warning")
    if warning == "NONE":
        return None
    match = re.fullmatch(r"Pc=(" + NUMBER + r"); TCA=([^;]+); miss_km=(" + NUMBER + r")", warning)
    if match is None:
        raise ValueError("Malformed conjunction warning")
    return float(match.group(1)), datetime.fromisoformat(match.group(2)), float(match.group(3))


def solve(prompt_full: str) -> dict:
    blocks, rows, detections = parse_prompt(prompt_full)
    question, context = blocks["QUESTION"], blocks["CONTEXT"]
    rules = blocks["TASK"] + "\n" + question
    # The catalog rule is shared by every question; mode depends only on the
    # displayed table, including a present table with zero data rows.
    catalog = bool(re.search(r"(?m)^Catalog Detections:\s*$", blocks["TRACKING DATA"]))
    if '"risk":"LOW|MEDIUM|HIGH"' in question:
        if catalog:
            count, spread_min = _catalog(blocks, detections)
            min_count = int(_rule_number(rules, r"If n>=(\d+)"))
            min_spread = _rule_number(rules, r"spread_min>(" + NUMBER + ")")
            max_count = int(_rule_number(rules, r"n<=(\d+)"))
            max_spread = _rule_number(rules, r"spread_min<=(" + NUMBER + ")")
            manifest = count == _number(context, "Registered secondary payloads") and _field(context, "Deployment window") == "ACTIVE"
            nominal = _field(context, "Protected shell occupancy") == "NOMINAL"
            risk = "HIGH" if count >= min_count and spread_min > min_spread else "LOW" if count == 0 or (manifest and count <= max_count and spread_min <= max_spread and nominal) else "MEDIUM"
        elif "excursion_deg" in question:
            excursion_deg = _inclination_excursion_deg(rows)
            corridor_margin_deg = Decimal(str(_number(context, "corridor_margin_deg")))
            inclination_halfwidth_deg = Decimal(str(_number(context, "inclination_halfwidth_deg")))
            risk = "HIGH" if excursion_deg > corridor_margin_deg and _field(context, "corridor_status") == "ADJACENT" else "MEDIUM" if excursion_deg > inclination_halfwidth_deg else "LOW"
        else:
            d_start_km, d_end_km, authorized = exposure(blocks, rows)
            fraction = _rule_number(rules, r"\(1-(" + NUMBER + r")\)")
            closing = d_end_km < (1 - fraction) * d_start_km
            d1_km, d2_km = _number(rules, "D1"), _number(rules, "D2")
            risk = "HIGH" if closing and d_end_km <= d1_km and not authorized else "MEDIUM" if closing and d_end_km <= d2_km else "LOW"
        return {"risk": risk}
    if catalog:
        count, spread_min = _catalog(blocks, detections)
        min_count = int(_rule_number(rules, r"n>=(\d+)"))
        min_spread = _rule_number(rules, r"spread>(" + NUMBER + ")")
        max_count = int(_rule_number(rules, r"1<=n<=(\d+)"))
        max_spread = _rule_number(rules, r"spread<=(" + NUMBER + ")")
        manifest = count == _number(context, "Registered secondary payloads") and _field(context, "Deployment window") == "ACTIVE"
        label = "NO_MANEUVER" if count == 0 else "FRAGMENTATION" if count >= min_count and spread_min > min_spread else "SATELLITE_SEPARATION" if count <= max_count and spread_min <= max_spread and manifest else "FRAGMENTATION"
    else:
        impulses = infer_impulses(blocks, rows)
        if '"maneuver_detected":true|false' in question:
            return {"maneuver_detected": bool(impulses), "first_burn_interval": impulses[0]["interval"] if impulses else None,
                    "direction": impulses[0]["direction"] if impulses else None,
                    "total_dv_mps": sum(abs(x["dv_mps"]) for x in impulses) if impulses else None}
        if not impulses:
            label = "NO_MANEUVER"
        else:
            geo = "lon_degE" in rows[0]
            earth_km = _number(blocks["TASK"], "earth_radius_km")
            geo_a_km = _number(blocks["TASK"], "GEO_a_km")
            final_perigee_km = rows[-1]["a_km"] * (1 - rows[-1]["e"]) - earth_km
            low_km = _rule_number(rules, r"perigee a\*\(1-e\)-earth_radius_km\s*<\s*(" + NUMBER + r") km",
                                  r"below (" + NUMBER + r") km")
            high_km = _rule_number(rules, r"\(GEO_a_km-earth_radius_km\)\s*\+\s*(" + NUMBER + r") km",
                                   r"GEO altitude\+(" + NUMBER + r") km")
            first = impulses[0]
            horizon_h = _rule_number(rules, r"by 0\.\.(" + NUMBER + r") h", r"at most (" + NUMBER + r") h")
            pc_min = _rule_number(rules, r"Pc>=(" + NUMBER + ")")
            warning = _conjunction_warning(context)
            leads_h = []
            if warning is not None:
                pc, tca, _miss_km = warning
                for impulse in impulses:
                    left, right = rows[impulse["interval"] - 1], rows[impulse["interval"]]
                    left_epoch, right_epoch = datetime.fromisoformat(left["epoch"]), datetime.fromisoformat(right["epoch"])
                    burn = left_epoch + (right_epoch - left_epoch) / 2
                    leads_h.append((tca - burn).total_seconds() / 3600)
            if (geo and final_perigee_km >= geo_a_km - earth_km + high_km) or (not geo and final_perigee_km < low_km):
                label = "DISPOSAL"
            elif warning is not None and pc >= pc_min and any(0 <= lead_h <= horizon_h for lead_h in leads_h):
                label = "COLLISION_AVOIDANCE"
            elif first["direction"].startswith("N"):
                label = "PLANE_CHANGE" if _inclination_excursion_deg(rows) > Decimal(str(_number(context, "inclination_halfwidth_deg"))) else "STATION_KEEPING"
            elif not geo and rows[-1]["a_km"] - earth_km > _number(context, "control_altitude_upper_km"):
                label = "ORBIT_RAISING"
            else:
                min_excursion = _rule_number(rules, r"max\(detrended a_km\)-min\(detrended a_km\)\s*>=\s*(" + NUMBER + r") km",
                                             r"excursion >=(" + NUMBER + r") km")
                if geo:
                    move = abs(wrap_deg(rows[-1]["lon_degE"] - _number(context, "control_longitude_center_deg"))) > _number(context, "control_longitude_halfwidth_deg")
                else:
                    drift = _number(blocks["TRACKING DATA"], "natural_da_km_per_day")
                    initial_epoch = datetime.fromisoformat(rows[0]["epoch"])
                    a_values = [row["a_km"] - drift * (datetime.fromisoformat(row["epoch"]) - initial_epoch).total_seconds() / 86400
                                for row in rows]
                    sigma_a = _number(_field(blocks["TRACKING DATA"], "1-sigma"), "a_km")
                    restore_sigma = float(re.search(r"exceeding (" + NUMBER + r")\*sqrt", blocks["TASK"]).group(1))
                    restored = abs(a_values[-1] - a_values[0]) <= restore_sigma * math.sqrt(2) * sigma_a
                    move = restored and max(a_values) - min(a_values) >= min_excursion
                if move:
                    _, d_end_km, authorized = exposure(blocks, rows)
                    label = ("COOP_RENDEZVOUS" if authorized else "NONCOOP_RPO") if d_end_km <= _number(context, "proximity_km") else "RELOCATION"
                else:
                    label = "STATION_KEEPING"
    options = dict(re.findall(r"(?m)^([A-K])\. ([A-Z_]+)$", question))
    letters = [key for key, value in options.items() if value == label]
    if len(letters) != 1:
        raise ValueError("Unified option set missing or ambiguous")
    return {"label": label, "letter": letters[0]}
