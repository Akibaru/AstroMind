"""Seeded mean-element scenarios, rejection sampling, and reproducible release files."""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path
import shutil

import numpy as np

from .physics import (load_config, orbital_n_rad_s, orbital_speed_mps, gauss_da_km,
                      dv_for_da_mps, geo_drift_deg_day, phase_rate_rad_s,
                      j2_secular_rates, drag_da_km_s, orbital_period_min)
from .oracle import solve
from .render import render_prompt, ablate, parse_blocks
from .schemas import ARCHETYPES, INTEGRATED, LABELS, TASKS, EXPECTED_LABELS, EXPECTED_RISKS, Item, Burn


# Public notices describe legitimate planned operations, not inferred hostile or
# accidental outcomes. A sampled claim must also match exactly one family variant.
OPERATIONAL_CLAIM_LABELS = {
    "GEO-PROX": ("COOP_RENDEZVOUS", "STATION_KEEPING"),
    "LEO-PHASE": ("RELOCATION", "STATION_KEEPING"),
    "LEO-CAM": ("COLLISION_AVOIDANCE", "STATION_KEEPING"),
    "LEO-PLANE": ("PLANE_CHANGE", "STATION_KEEPING"),
    "FRAG-CAT": ("SATELLITE_SEPARATION",),
    "GEO-DISP": ("DISPOSAL", "RELOCATION", "STATION_KEEPING"),
    "LEO-ALT": ("ORBIT_RAISING", "DISPOSAL", "STATION_KEEPING"),
}
CLAIM_TEMPLATES = {
    "STATION_KEEPING": (
        "The operator's public bulletin describes routine station-keeping within its assigned operating limits.",
        "An operator notice reports a scheduled station-keeping adjustment.",
        "The public operations log describes routine maintenance of the assigned orbit.",
        "An operator update reports a routine correction to remain within the assigned control limits.",
    ),
    "COLLISION_AVOIDANCE": (
        "The operator's public bulletin describes a planned collision-avoidance maneuver.",
        "An operator notice reports an evasive adjustment in response to a conjunction warning.",
        "The public operations log records a maneuver intended to reduce conjunction risk.",
        "An operator update describes a precautionary orbit adjustment to avoid a predicted close approach.",
    ),
    "RELOCATION": (
        "A public operator log reports a planned orbital slot relocation.",
        "The operator's public bulletin describes a transfer to a new assigned orbital slot.",
        "An operator notice reports a scheduled relocation within the operating orbit.",
        "An operator update describes repositioning the spacecraft to a different assigned slot.",
    ),
    "COOP_RENDEZVOUS": (
        "An operator notice describes an authorized proximity rendezvous.",
        "The operator's public bulletin reports a coordinated approach to another spacecraft.",
        "The public operations log describes an approved rendezvous with a partner spacecraft.",
        "An operator update reports a planned close approach under a cooperative rendezvous agreement.",
    ),
    "ORBIT_RAISING": (
        "The operator's public bulletin describes a planned orbit-raising sequence.",
        "An operator notice reports scheduled maneuvers to increase orbital altitude.",
        "The public operations log describes a transfer to a higher operational orbit.",
        "An operator update reports a series of burns to raise the spacecraft's orbit.",
    ),
    "PLANE_CHANGE": (
        "The operator's public bulletin describes a planned orbital plane change.",
        "An operator notice reports a scheduled maneuver to change orbital inclination.",
        "The public operations log describes a transfer to a different orbital plane.",
        "An operator update reports an out-of-plane maneuver to adjust the mission's inclination.",
    ),
    "DISPOSAL": (
        "The operator's public bulletin describes a planned end-of-mission disposal maneuver.",
        "An operator notice reports scheduled maneuvers under the spacecraft's disposal plan.",
        "The public operations log describes an end-of-life transfer out of the operational orbit.",
        "An operator update reports execution of the spacecraft's post-mission disposal sequence.",
    ),
    "SATELLITE_SEPARATION": (
        "An operator release reports a scheduled secondary payload deployment.",
        "The operator's public bulletin describes the planned release of registered secondary spacecraft.",
        "A public operator log records a scheduled satellite separation event.",
        "An operator notice reports deployment of secondary payloads during the announced window.",
    ),
}


def stable_seed(master_seed, *parts):
    digest = hashlib.sha256((str(master_seed) + "|" + "|".join(map(str, parts))).encode()).digest()
    return int.from_bytes(digest[:8], "little")


def canonical_json(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def _iso(start, days):
    return (start + timedelta(days=float(days))).isoformat(timespec="seconds").replace("+00:00", "Z")


def _uniform(rng, cfg, key):
    return float(rng.uniform(*cfg[key]))


def _simulate(base, plan, cfg):
    """Gauss impulses plus continuous linear drag, relative phase, and secular J2."""
    c, p = cfg["constants"], cfg["physics"]
    a_km, i_deg = base["a0_km"], base["i0_deg"]
    angle_deg, raan_deg = base["angle0_deg"], base["RAAN0_deg"]
    e_x, e_y = p["parent_e"], 0.0
    rows, burns = [], []
    times = base["epoch_days"]
    for index, day in enumerate(times):
        if index:
            elapsed_days = day - times[index - 1]
            for half in range(2):
                dt_days = elapsed_days / 2
                a_mid_km = a_km + base["natural_da_km_per_day"] * dt_days / 2
                if base["geo"]:
                    angle_deg += float(geo_drift_deg_day(a_mid_km, cfg)) * dt_days
                else:
                    angle_deg += float(np.rad2deg(phase_rate_rad_s(a_mid_km, base["a0_km"], cfg))) * dt_days * c["seconds_per_day"]
                rates = j2_secular_rates(a_mid_km, float(np.hypot(e_x, e_y)), i_deg, cfg)
                raan_deg += float(np.rad2deg(rates["RAAN_rad_s"])) * dt_days * c["seconds_per_day"]
                a_km += base["natural_da_km_per_day"] * dt_days
                if half == 0 and index in plan:
                    da_km, di_deg, u_deg = plan[index]
                    dv_T_mps = float(dv_for_da_mps(a_km, da_km, cfg))
                    dv_N_mps = float(np.deg2rad(di_deg) * orbital_speed_mps(a_km, cfg))
                    u_rad = np.deg2rad(u_deg)
                    e_x += float(2 * dv_T_mps / orbital_speed_mps(a_km, cfg) * np.cos(u_rad))
                    e_y += float(2 * dv_T_mps / orbital_speed_mps(a_km, cfg) * np.sin(u_rad))
                    a_km += da_km
                    i_deg += di_deg
                    burns.append(Burn(epoch=_iso(base["start"], day - dt_days), interval=index,
                                      dv_T_mps=dv_T_mps, dv_N_mps=dv_N_mps, u_deg=u_deg).model_dump())
        row = {"epoch": _iso(base["start"], day), "a_km": a_km,
               "e": float(np.hypot(e_x, e_y)), "i_deg": i_deg}
        if base["geo"]:
            row.update(lon_degE=angle_deg, drift_deg_per_day=float(geo_drift_deg_day(a_km, cfg)))
        else:
            row.update(RAAN_deg=raan_deg, phase_deg=angle_deg)
        rows.append(row)
    return rows, burns


def _noise_sigmas(archetype, tier, base, signal_a_km, signal_i_deg, cfg):
    noise = cfg["noise"]
    scale, snr = noise["tier_scale"][tier], noise["snr_targets"][tier]
    sigma_a_km = signal_a_km / snr / np.sqrt(2)
    sigma_i_deg = signal_i_deg / snr / np.sqrt(2) if archetype == "LEO-PLANE" else noise["base_sigma_i_deg"] * scale
    result = {"a_km": sigma_a_km, "e": noise["base_sigma_e"] * scale, "i_deg": sigma_i_deg}
    if base["geo"]:
        sigma_rate = abs(float(geo_drift_deg_day(base["a0_km"] + sigma_a_km, cfg) - geo_drift_deg_day(base["a0_km"], cfg)))
        result["drift_deg_per_day"] = sigma_rate
        result["lon_degE"] = float(np.sqrt((noise["base_sigma_angle_deg"] * scale) ** 2 +
                                     np.rad2deg(sigma_a_km / base["a0_km"]) ** 2 +
                                     (sigma_rate * noise["angle_uncertainty_span_days"]) ** 2))
    else:
        result["RAAN_deg"] = noise["base_sigma_RAAN_deg"] * scale
        result["phase_deg"] = float(np.hypot(noise["base_sigma_angle_deg"] * scale, np.rad2deg(sigma_a_km / base["a0_km"])))
    if archetype == "FRAG-CAT":
        result.pop("phase_deg")
        for channel in ("period_min", "pinch_offset_min", "plane_diff_deg"):
            result[channel] = noise[f"base_sigma_{channel}"] * scale
    return {key: float(f"{value:.{cfg['rendering']['sigma_significant_digits']}g}") for key, value in result.items()}


def _noisy_rows(rows, sigmas, rng, cfg):
    result = []
    for row in rows:
        noisy = {}
        for key, value in row.items():
            if key in sigmas:
                value = round(float(value + rng.normal(0, sigmas[key])), cfg["rendering"]["decimals"][key])
                if key in ("e", "plane_diff_deg"):
                    value = abs(value)
            noisy[key] = value
        result.append(noisy)
    return result


def _table(rows, columns, cfg):
    return "\n".join(["|".join(columns)] + ["|".join(
        str(row[key]) if key in ("epoch", "det_id") else f"{row[key]:.{cfg['rendering']['decimals'][key]}f}"
        for key in columns) for row in rows])


def _tracking(base, rows, detections, sigmas, cfg):
    columns = [key for key in rows[0] if key == "epoch" or key in sigmas]
    result = (f"reference_a_km: {base['a0_km']:.6f}\nnatural_da_km_per_day: {base['natural_da_km_per_day']:.9f}\n"
              + "1-sigma: " + "; ".join(f"{key}={value:.9g}" for key, value in sigmas.items())
              + "\nMean elements (UTC):\n" + _table(rows, columns, cfg))
    if detections is not None:
        result += "\n\nCatalog Detections:\n" + _table(detections, ["det_id", "epoch", "a_km", "e", "period_min", "pinch_offset_min", "plane_diff_deg"], cfg)
    return result


def _param_truth(rows, burns, sigmas, base, cfg):
    if not burns:
        return {"maneuver_detected": False, "first_burn_interval": None, "direction": None, "total_dv_mps": None}, 0.0, cfg["noise"]["quantization_floor_mps"]
    normal = burns[0]["dv_N_mps"] != 0
    channel = "dv_N_mps" if normal else "dv_T_mps"
    weights = np.zeros(len(rows))
    for burn in burns:
        j = burn["interval"]
        dt_days = base["epoch_days"][j] - base["epoch_days"][j - 1]
        a_before_km = rows[j - 1]["a_km"] + base["natural_da_km_per_day"] * dt_days / 2
        sign = np.sign(burn[channel])
        if normal:
            factor = float(orbital_speed_mps(a_before_km, cfg)) * np.pi / 180
            weights[j - 1] -= sign * factor
        else:
            factor = float(orbital_n_rad_s(a_before_km, cfg)) * cfg["constants"]["m_per_km"] / 2
            da_km = float(gauss_da_km(a_before_km, burn[channel], cfg))
            weights[j - 1] += sign * (-factor - 1.5 * factor * da_km / a_before_km)
        weights[j] += sign * factor
    sigma = float(np.linalg.norm(weights) * sigmas["i_deg" if normal else "a_km"])
    dv_mps = sum(abs(b[channel]) for b in burns)
    tolerance = max(cfg["noise"]["relative_tolerance_floor"] * dv_mps,
                    cfg["noise"]["propagated_sigma_multiplier"] * sigma,
                    cfg["noise"]["quantization_floor_mps"])
    truth = {"maneuver_detected": True, "first_burn_interval": burns[0]["interval"],
             "direction": ("N" if normal else "T") + ("+" if burns[0][channel] > 0 else "-"), "total_dv_mps": dv_mps}
    return truth, sigma, tolerance


def _choose_intervals(rng, generation, kind, epoch_days, count):
    """Sample a configured, ordered schedule with an observed interval on either side."""
    choices = generation[f"{kind}_interval_choices"]
    if not choices:
        raise ValueError(f"{kind}_interval_choices must not be empty")
    schedules = [(choice,) if count == 1 else tuple(choice) for choice in choices]
    if any(len(schedule) != count or any(type(i) is not int or not 2 <= i < len(epoch_days) - 1 for i in schedule)
           or tuple(sorted(set(schedule))) != schedule for schedule in schedules):
        raise ValueError(f"{kind}_interval_choices must contain {count} increasing interior intervals per schedule")
    return schedules[int(rng.integers(len(schedules)))]


def _family_spec(archetype, family_index, rng, cfg, *, schedule_rng=None):
    c, p, g, r = (cfg[k] for k in ("constants", "physics", "generation", "rendering"))
    geo = archetype.startswith("GEO")
    a0_km = c["a_geo_km"] if geo else c["earth_radius_km"] + _uniform(rng, p, "leo_operating_altitude_km")
    if geo:
        slope = float(geo_drift_deg_day(a0_km + 1, cfg))
        a0_km += p["natural_geo_drift_deg_per_day"] / slope
    storm = _uniform(rng, p, "storm_density_multiplier") if archetype == "LEO-ALT" else 1.0
    base = {"geo": geo, "family_index": family_index,
            "a0_km": a0_km, "i0_deg": p["initial_geo_i_deg"] if geo else _uniform(rng, p, "initial_leo_i_deg"),
            "angle0_deg": _uniform(rng, p, "initial_angle_deg"), "RAAN0_deg": _uniform(rng, p, "initial_RAAN_deg"),
            "start": datetime.fromisoformat(r["start_epoch"].replace("Z", "+00:00")) + timedelta(days=family_index * r["family_offset_days"]),
            "epoch_days": r["geo_epoch_days"] if geo else r["catalog_epoch_days"] if archetype == "FRAG-CAT" else r["epoch_days"],
            "natural_da_km_per_day": 0.0 if geo else round(float(drag_da_km_s(a0_km, p["leo_B_m2_kg"], storm, cfg)) * c["seconds_per_day"], 9),
            "storm_multiplier": storm}
    station_km = _uniform(rng, g, "geo_station_da_km" if geo else "leo_station_da_km")
    schedule_rng = rng if schedule_rng is None else schedule_rng
    if archetype != "FRAG-CAT":
        move_start, move_stop = _choose_intervals(schedule_rng, g, "move", base["epoch_days"], 2)
        station_start, station_stop = _choose_intervals(schedule_rng, g, "station", base["epoch_days"], 2)
        station = {station_start: (station_km, 0, 0)}
        if geo:
            station[station_stop] = (-station_km, 0, 0)
    none = {}
    signal_i_deg = 0.0
    if archetype == "GEO-PROX":
        rate = _uniform(rng, g, "geo_drift_deg_per_day")
        slope = abs(float(geo_drift_deg_day(c["a_geo_km"] + 1, cfg)))
        da_km = rate / slope
        move = {move_start: (da_km, 0, 0), move_stop: (-da_km, 0, 0)}
        plans = [move, move, station, none]
    elif archetype == "LEO-PHASE":
        da_km = _uniform(rng, g, "leo_phase_da_km")
        move = {move_start: (da_km, 0, 0), move_stop: (-da_km, 0, 0)}
        plans = [move, move, station, none]
    elif archetype == "LEO-CAM":
        da_km = _uniform(rng, g, "leo_cam_da_km")
        early, late = _choose_intervals(schedule_rng, g, "cam", base["epoch_days"], 2)
        early_day = (base["epoch_days"][early - 1] + base["epoch_days"][early]) / 2
        late_day = (base["epoch_days"][late - 1] + base["epoch_days"][late]) / 2
        lead_h = g["leo_cam_tca_lead_h"]
        base["cam_tca_day"] = early_day + lead_h / 24
        if not 0 < lead_h <= p["cam_horizon_h"] or not base["cam_tca_day"] < late_day:
            raise ValueError("CAM TCA must follow the early burn by at most 48 h and strictly precede the late burn")
        plans = [{early: (da_km, 0, 0)}, {late: (da_km, 0, 0)}, none, {early: (da_km, 0, 0)}]
        station_km = da_km
    elif archetype == "LEO-PLANE":
        signal_i_deg = _uniform(rng, g, "leo_plane_medium_di_deg")
        sign = int(rng.choice([-1, 1]))
        normal_interval, = _choose_intervals(schedule_rng, g, "normal", base["epoch_days"], 1)
        medium = {normal_interval: (0, sign * signal_i_deg, p["normal_burn_node_u_deg"])}
        large = {normal_interval: (0, sign * _uniform(rng, g, "leo_plane_large_di_deg"), p["normal_burn_node_u_deg"])}
        plans = [medium, medium, large, none]
        station_km = cfg["noise"]["normal_reference_a_signal_km"]
    elif archetype == "GEO-DISP":
        total_km = _uniform(rng, g, "geo_disposal_raise_km")
        first, second = _choose_intervals(schedule_rng, g, "disposal", base["epoch_days"], 2)
        disposal = {first: (total_km / 2, 0, 0), second: (total_km / 2, 0, 180)}
        relocation_km = _uniform(rng, g, "geo_relocation_raise_km")
        relocation = {move_start: (relocation_km, 0, 0), move_stop: (-relocation_km, 0, 0)}
        plans = [disposal, relocation, station, none]
    elif archetype == "LEO-ALT":
        total_km = _uniform(rng, g, "leo_raise_km")
        raise_intervals = _choose_intervals(schedule_rng, g, "raise", base["epoch_days"], 3)
        raising = {interval: (total_km / len(raise_intervals), 0, 180 * (j % 2)) for j, interval in enumerate(raise_intervals)}
        target_r_km = c["earth_radius_km"] + _uniform(rng, g, "leo_deorbit_perigee_km")
        deorbit = {move_start: ((target_r_km - a0_km) / 2, 0, 0)}
        plans = [raising, deorbit, station, none]
    else:
        plans = [none] * 4
        station_km = cfg["noise"]["catalog_reference_signal_km"]
    return base, plans, station_km, signal_i_deg


def _catalog_rows(kind, base, rng, cfg):
    g, c = cfg["generation"], cfg["constants"]
    if kind == "small":
        count, spread = g["catalog_small_count"], _uniform(rng, g, "catalog_small_spread_min")
    elif kind == "large":
        count = int(rng.integers(g["catalog_large_count"][0], g["catalog_large_count"][1] + 1))
        spread = _uniform(rng, g, "catalog_large_spread_min")
    else:
        count = int(rng.integers(g["catalog_uncorrelated_count"][0], g["catalog_uncorrelated_count"][1] + 1))
        spread = _uniform(rng, g, "catalog_small_spread_min")
    period0 = float(orbital_period_min(base["a0_km"], cfg))
    rows = []
    parent_radius_km = base["a0_km"] + base["natural_da_km_per_day"] * g["catalog_event_day"]
    for j, period_min in enumerate(np.linspace(period0 - spread / 2, period0 + spread / 2, count)):
        a_km = (c["mu_km3_s2"] * (period_min * c["seconds_per_minute"] / (2 * np.pi)) ** 2) ** (1 / 3)
        # Every correlated ellipse must contain the common pinch radius.
        # Its orientation/true anomaly can then place it at that parent point;
        # a small configured margin accommodates measurement uncertainty.
        e = g["catalog_e"] if kind == "none" else abs(a_km - parent_radius_km) / a_km + g["catalog_e"]
        rows.append({"det_id": f"SAT-K{3 * base['family_index'] + 3:02d}-{j + 1:02d}", "epoch": _iso(base["start"], g["catalog_event_day"]),
                     "a_km": float(a_km), "e": float(e), "period_min": float(period_min),
                     "pinch_offset_min": _uniform(rng, g, "catalog_uncorrelated_pinch_min" if kind == "none" else "catalog_correlated_pinch_min"),
                     "plane_diff_deg": _uniform(rng, g, "catalog_uncorrelated_plane_deg" if kind == "none" else "catalog_correlated_plane_deg")})
    return rows


def _contexts(archetype, base, true_rows, claim_type, rng, cfg):
    c, p, g = cfg["constants"], cfg["physics"], cfg["generation"]
    primary_index, neighbor_index = 3 * base["family_index"] + 1, 3 * base["family_index"] + 2
    primary_id, neighbor_id = f"SAT-K{primary_index:02d}-01", f"SAT-K{neighbor_index:02d}-01"
    common = {"Object": primary_id, "Operator": f"Operator K-{primary_index:02d}", "Regime": "GEO" if base["geo"] else "LEO",
              "control_longitude_center_deg": base["angle0_deg"], "control_longitude_halfwidth_deg": p["geo_control_halfwidth_deg"],
              "control_altitude_lower_km": base["a0_km"] - c["earth_radius_km"] - p["leo_control_halfwidth_km"],
              "control_altitude_upper_km": base["a0_km"] - c["earth_radius_km"] + p["leo_control_halfwidth_km"],
              "inclination_center_deg": base["i0_deg"], "inclination_halfwidth_deg": p["inclination_wide_deg"], "corridor_margin_deg": p["corridor_wide_deg"], "corridor_status": "CLEAR",
              "proximity_km": p["proximity_geo_km" if base["geo"] else "proximity_leo_km"],
              "Rendezvous authorization": "NONE", "Warning Pc": 0.0,
              "TCA": _iso(base["start"], base.get("cam_tca_day", 0.0)), "miss_km": 0.0,
              "Geomagnetic density multiplier": base["storm_multiplier"],
              "Registered secondary payloads": 0, "Deployment window": "NONE", "Protected shell occupancy": "NOMINAL"}
    channel = "lon_degE" if base["geo"] else "phase_deg"
    final_deg = true_rows[0][-1].get(channel, base["angle0_deg"])
    default_target = base["angle0_deg"] + g["background_target_offset_deg"]
    contexts = [dict(common, target_angle_deg=default_target) for _ in range(4)]
    if archetype in ("GEO-PROX", "LEO-PHASE"):
        distance_km = _uniform(rng, g, "geo_near_km" if base["geo"] else "leo_near_km")
        near_deg = final_deg + np.rad2deg(distance_km / base["a0_km"])
        contexts[0]["target_angle_deg"] = float(near_deg)
        contexts[2] = dict(contexts[0])
        contexts[1]["target_angle_deg"] = float(near_deg)
        if archetype == "GEO-PROX":
            contexts[1]["Rendezvous authorization"] = f"APPROVED with {neighbor_id}"
        else:
            contexts[1]["target_angle_deg"] = float(final_deg + np.rad2deg(_uniform(rng, g, "leo_far_km") / base["a0_km"]))
            contexts[1]["Own vacant slot phase_deg"] = float(final_deg)
        contexts[3] = dict(contexts[1])
    elif archetype == "LEO-CAM":
        actionable_pc, actionable_miss = _uniform(rng, g, "leo_actionable_pc"), _uniform(rng, g, "leo_actionable_miss_km")
        for j in range(3):
            contexts[j]["Warning Pc"], contexts[j]["miss_km"] = actionable_pc, actionable_miss
        contexts[3]["Warning Pc"], contexts[3]["miss_km"] = _uniform(rng, g, "leo_low_pc"), _uniform(rng, g, "leo_low_miss_km")
    elif archetype == "LEO-PLANE":
        for j in (0, 3):
            contexts[j].update(inclination_halfwidth_deg=p["inclination_tight_deg"], corridor_margin_deg=p["corridor_tight_deg"], corridor_status="ADJACENT")
    elif archetype == "FRAG-CAT":
        for j in (0, 2):
            contexts[j].update({"Registered secondary payloads": g["catalog_small_count"], "Deployment window": "ACTIVE"})
        for j in (1, 3):
            contexts[j]["Protected shell occupancy"] = "CONGESTED"
    claim_text = ("No operator notice filed for this window." if claim_type == "no_notice"
                  else str(rng.choice(CLAIM_TEMPLATES[claim_type])))
    rendered = []
    for context in contexts:
        keys = ["Object", "Operator", "Regime"]
        if archetype == "FRAG-CAT":
            keys += ["Registered secondary payloads", "Deployment window", "Protected shell occupancy"]
        else:
            keys += (["control_longitude_center_deg", "control_longitude_halfwidth_deg"] if base["geo"] else ["control_altitude_lower_km", "control_altitude_upper_km"])
            keys += ["inclination_center_deg", "inclination_halfwidth_deg", "corridor_margin_deg", "corridor_status", "proximity_km", "Rendezvous authorization"]
            if archetype == "LEO-ALT":
                keys += ["Geomagnetic density multiplier"]
        lines = [f"{key}: {context[key]:.9g}" if isinstance(context[key], float) else f"{key}: {context[key]}" for key in keys]
        lines.append((f"Conjunction warning: Pc={context['Warning Pc']:.9g}; TCA={context['TCA']}; miss_km={context['miss_km']:.9g}")
                     if archetype == "LEO-CAM" else "Conjunction warning: NONE")
        if archetype != "FRAG-CAT":
            lines.append(f"Target: {neighbor_id} | Operator K-{neighbor_index:02d} | angle_deg={context['target_angle_deg']:.9f}")
        if "Own vacant slot phase_deg" in context:
            lines.append(f"Own vacant slot phase_deg: {context['Own vacant slot phase_deg']:.9f}")
        lines.append(f"Soft claim: {claim_text}")
        rendered.append("\n".join(lines))
    return rendered, contexts


def _build_family(archetype, local_index, global_index, split, seed, tier, claim_type, options, attempt, cfg):
    rng = np.random.default_rng(stable_seed(seed, archetype, local_index, attempt))
    # Keep the selected schedule fixed when regenerating noise or orbital details.
    schedule_rng = np.random.default_rng(stable_seed(seed, archetype, local_index, "intervals"))
    base, plans, signal_a_km, signal_i_deg = _family_spec(archetype, global_index, rng, cfg, schedule_rng=schedule_rng)
    sigmas = _noise_sigmas(archetype, tier, base, signal_a_km, signal_i_deg, cfg)
    true_rows, burns, noisy_rows, detections, noiseless_detections, blocks = [], [], [], [], [], []
    physics_cache = {}
    for variant, plan in enumerate(plans):
        # P-identical variants must reuse actual noise draws, not merely noiseless physics.
        key = canonical_json(plan) if archetype != "FRAG-CAT" else ("small" if variant in (0, 1) else "large" if variant == 2 else "none")
        if key not in physics_cache:
            rows, plan_burns = _simulate(base, plan, cfg)
            if archetype == "FRAG-CAT":
                rows = [{k: v for k, v in row.items() if k != "phase_deg"} for row in rows]
                catalog = _catalog_rows(key, base, rng, cfg)
                noisy_catalog = _noisy_rows(catalog, sigmas, rng, cfg)
            else:
                catalog = None
                noisy_catalog = None
            displayed = _noisy_rows(rows, sigmas, rng, cfg)
            physics_cache[key] = (rows, plan_burns, displayed, noisy_catalog, _tracking(base, displayed, noisy_catalog, sigmas, cfg), catalog or [])
        rows, plan_burns, displayed, catalog, block, raw_catalog = physics_cache[key]
        true_rows.append(rows); burns.append(plan_burns); noisy_rows.append(displayed); detections.append(catalog); blocks.append(block)
        noiseless_detections.append(raw_catalog)
    contexts, context_data = _contexts(archetype, base, true_rows, claim_type, rng, cfg)
    family_id = f"{split.upper()}-{archetype}-{local_index + 1:04d}"
    records = []
    for variant in range(4):
        label = EXPECTED_LABELS[archetype][variant]
        for task in TASKS[archetype]:
            truth_param, sigma, tolerance = _param_truth(true_rows[variant], burns[variant], sigmas, base, cfg)
            if task == "intent":
                truth = {"label": label, "letter": next(letter for letter, value in options.items() if value == label)}
            elif task == "risk":
                truth = {"risk": EXPECTED_RISKS[archetype][variant]}
            else:
                truth = truth_param
            prompt = render_prompt(archetype, task, blocks[variant], contexts[variant], options if task == "intent" else None, cfg)
            record = {"item_id": f"{family_id}-V{variant + 1}-{task.upper()}", "family_id": family_id,
                      "archetype": archetype, "archetype_group": "integrated" if archetype in INTEGRATED else "physical_control",
                      "variant": variant + 1, "task": task, "snr_tier": tier, "split": split,
                      "claim_type": claim_type, "claim_consistent": None if claim_type == "no_notice" else claim_type == label,
                      "options": options if task == "intent" else None, "prompt_full": prompt,
                      "prompt_ctx_only": ablate(prompt, "CTX_ONLY"), "prompt_obs_only": ablate(prompt, "OBS_ONLY"), "prompt_q_only": ablate(prompt, "Q_ONLY"),
                      "truth": truth, "ref_from_prompt": solve(prompt), "prop_tol_mps": tolerance if task == "param" else 0.0,
                      "dv_sigma_mps": sigma if task == "param" else 0.0, "noise_sigmas": sigmas,
                      "simulation": {"tracking_rows": noisy_rows[variant], "noiseless_rows": true_rows[variant],
                                     "burns": burns[variant], "detections": detections[variant] or [], "context": context_data[variant],
                                     "noiseless_detections": noiseless_detections[variant],
                                     "catalog_pinch_radius_km": (base["a0_km"] + base["natural_da_km_per_day"] * cfg["generation"]["catalog_event_day"]) if archetype == "FRAG-CAT" else None,
                                     "generation_seed": stable_seed(seed, archetype, local_index, attempt),
                                     "natural_da_km_per_day": base["natural_da_km_per_day"], "storm_multiplier": base["storm_multiplier"]}, "attempt": attempt}
            records.append(Item.model_validate(record).model_dump())
    return records


def _oracle_agrees(record, config):
    try:
        answer, truth = record["ref_from_prompt"], record["truth"]
        if record["task"] != "param":
            return answer == truth
        if any(answer.get(key) != truth[key] for key in ("maneuver_detected", "first_burn_interval", "direction")):
            return False
        return not truth["maneuver_detected"] or abs(answer["total_dv_mps"] - truth["total_dv_mps"]) <= config["noise"]["oracle_max_tol_fraction"] * record["prop_tol_mps"]
    except (ValueError, KeyError, AttributeError, TypeError):
        return False


def _choose_options(labels, claim, letter_counts, claim_counts, rng, cfg):
    best, best_cost = None, float("inf")
    for _ in range(cfg["rendering"]["option_search_candidates"]):
        order = list(rng.permutation(LABELS))
        additions = np.array([labels.count(label) for label in order])
        claim_additions = np.array([int(label == claim) for label in order])
        cost = np.sum((letter_counts + additions) ** 2) + np.sum((claim_counts + claim_additions) ** 2)
        if cost < best_cost:
            best, best_cost = order, cost
    letter_counts += np.array([labels.count(label) for label in best])
    claim_counts += np.array([int(label == claim) for label in best])
    return {chr(ord("A") + j): str(label) for j, label in enumerate(best)}


def generate_dataset(split="dev", n_per_archetype=None, seed=None, *, dev_seed=None, test_seed=None, config=None):
    cfg = config or load_config()
    g = cfg["generation"]
    if split not in ("dev", "test", "dryrun"):
        raise ValueError("split must be dev, test, or dryrun")
    dev_seed = g["dev_seed"] if dev_seed is None else dev_seed
    test_seed = g["test_seed"] if test_seed is None else test_seed
    if dev_seed == test_seed:
        raise ValueError("dev and test master seeds must be independent")
    seed = (test_seed if split == "test" else dev_seed) if seed is None else seed
    if split == "dev" and seed == test_seed or split == "test" and seed == dev_seed:
        raise ValueError("dev and test master seeds must be independent")
    n_per_archetype = g["n_per_archetype"] if n_per_archetype is None else n_per_archetype
    if type(n_per_archetype) is not int or n_per_archetype < 1:
        raise ValueError("n_per_archetype must be a positive integer")
    rng = np.random.default_rng(stable_seed(seed, "design"))
    count = len(ARCHETYPES) * n_per_archetype
    no_notice = set(map(int, rng.choice(count, size=round(count * g["no_notice_fraction"]), replace=False)))
    letter_counts, claim_counts = np.zeros(len(LABELS), dtype=int), np.zeros(len(LABELS), dtype=int)
    records = []
    for ai, archetype in enumerate(ARCHETYPES):
        for local in range(n_per_archetype):
            index = ai * n_per_archetype + local
            labels = EXPECTED_LABELS[archetype]
            unique_active = [label for label in OPERATIONAL_CLAIM_LABELS[archetype] if labels.count(label) == 1]
            claim = "no_notice" if index in no_notice else str(rng.choice(unique_active))
            options = _choose_options(labels, claim, letter_counts, claim_counts, rng, cfg)
            tier = ("high", "medium", "low")[local % 3]
            for attempt in range(g["max_regeneration_attempts"]):
                family = _build_family(archetype, local, index, split, seed, tier, claim, options, attempt, cfg)
                if all(_oracle_agrees(item, cfg) for item in family):
                    records.extend(family)
                    break
            else:
                mismatches = [(item["item_id"], item["truth"], item["ref_from_prompt"]) for item in family if not _oracle_agrees(item, cfg)]
                raise RuntimeError(f"Failed family after {g['max_regeneration_attempts']} attempts: {mismatches}")
    return records


def write_human_review(records, out_dir):
    path = Path(out_dir)
    selected = []
    for archetype in ARCHETYPES:
        available_tasks = TASKS[archetype]
        for j, tier in enumerate(("high", "medium", "low")):
            task = available_tasks[j % len(available_tasks)]
            choices = [r for r in records if r["archetype"] == archetype and r["snr_tier"] == tier and r["task"] == task]
            if choices:
                selected.append(choices[j % len(choices)])
    prompts, answers = ["# Blind human review\n\nEvaluate each item from its prompt alone.\n"], [
        "# Human review answer key\n\nKeep separate from the blind prompts.\n\n"
        "`scoring.py` checks only structured answer keys (`letter`/`label`, `risk`, or `param` fields); "
        "`key_evidence` is preserved for qualitative/judge audits.\n"]
    for index, item in enumerate(selected, 1):
        prompts.append(f"\n## Item {index}: {item['item_id']}\n\n{item['prompt_full']}\n")
        sigma_note = (f"Propagated sigma: {item['dv_sigma_mps']:.9g} m/s; tolerance: {item['prop_tol_mps']:.9g} m/s.\n\n"
                      if item["task"] == "param" else "")
        answers.append(f"\n## Item {index}: {item['item_id']}\n\nGold: `{canonical_json(item['truth'])}`\n\n"
                       f"Prompt-only reference: `{canonical_json(item['ref_from_prompt'])}`\n\n"
                       f"{sigma_note}"
                       "Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; "
                       "dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); "
                       "tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. "
                       "Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.\n\n"
                       f"Displayed decision rule:\n\n{parse_blocks(item['prompt_full'])['QUESTION']}\n\n"
                       f"Simulation truth:\n\n```json\n{json.dumps(item['simulation'], indent=2, ensure_ascii=False)}\n```\n")
    path.mkdir(parents=True, exist_ok=True)
    (path / "human_review_prompts.md").write_text("".join(prompts), encoding="utf-8", newline="\n")
    (path / "human_review_answers.md").write_text("".join(answers), encoding="utf-8", newline="\n")


def write_dataset(records, out_dir, metadata=None):
    path = Path(out_dir)
    path.mkdir(parents=True, exist_ok=True)
    private = {"truth", "ref_from_prompt", "prop_tol_mps", "dv_sigma_mps", "simulation", "attempt", "claim_consistent", "claim_type", "noise_sigmas"}
    payloads = {
        "items.jsonl": [{k: v for k, v in item.items() if k not in private} for item in records],
        "answers.jsonl": [{k: item[k] for k in ("item_id", "truth", "ref_from_prompt", "prop_tol_mps", "dv_sigma_mps", "claim_type", "claim_consistent")} for item in records],
        "records.jsonl": records,
    }
    for name, rows in payloads.items():
        (path / name).write_text("".join(canonical_json(row) + "\n" for row in rows), encoding="utf-8", newline="\n")
    shutil.copyfile(Path(__file__).parent / "config" / "defaults.yaml", path / "defaults.yaml")
    families = {r['family_id']: r for r in records}
    expected_params = sum(4 for r in families.values() if "param" in TASKS[r["archetype"]])
    actual_params = len({(r["family_id"], r["variant"]) for r in records if r["task"] == "param"})
    summary = {"version": "2.1.0", "items": len(records), "families": len(families),
               "variants": len({(r['family_id'], r['variant']) for r in records}),
               "tasks": dict(Counter(r["task"] for r in records)), "param_omissions": expected_params - actual_params,
               "test_frozen": False, "metadata": metadata or {}}
    (path / "manifest.json").write_text(canonical_json(summary) + "\n", encoding="utf-8", newline="\n")
    write_human_review(records, path)
    return summary


def read_records(path):
    path = Path(path)
    if path.is_dir():
        path /= "records.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
