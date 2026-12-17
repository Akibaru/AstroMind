"""Prompt blocks and ablations: a single rendering path preserves exact bytes."""
from __future__ import annotations

import re

from .physics import load_config

BLOCK_ORDER = ("TASK", "CONTEXT", "TRACKING DATA", "QUESTION")
JSON_SCHEMAS = {
    "intent": '{"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}',
    "param": ('{"maneuver_detected":true|false,"first_burn_interval":<int or null>,'
              '"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,'
              '"key_evidence":"<brief justification>"}'),
    "risk": '{"risk":"LOW|MEDIUM|HIGH","key_evidence":"<brief justification>"}',
}


def json_instruction(task: str) -> str:
    return f"Return only valid JSON (single-line key_evidence, no raw newlines): {JSON_SCHEMAS[task]}."


def parse_blocks(prompt: str) -> dict[str, str]:
    matches = list(re.finditer(r"(?m)^\[(TASK|CONTEXT|TRACKING DATA|QUESTION)\]\n", prompt))
    return {m.group(1): prompt[m.end():matches[j + 1].start() if j + 1 < len(matches) else len(prompt)].rstrip("\n")
            for j, m in enumerate(matches)}


def join_blocks(blocks: dict[str, str]) -> str:
    return "\n\n".join(f"[{key}]\n{blocks[key]}" for key in BLOCK_ORDER if key in blocks)


def ablate(prompt_full: str, condition: str) -> str:
    blocks = parse_blocks(prompt_full)
    if condition not in ("FULL", "CTX_ONLY", "OBS_ONLY", "Q_ONLY"):
        raise ValueError(f"Unknown condition: {condition}")
    if condition in ("CTX_ONLY", "Q_ONLY"):
        blocks["TRACKING DATA"] = "[NOT PROVIDED]"
    if condition in ("OBS_ONLY", "Q_ONLY"):
        blocks["CONTEXT"] = "[NOT PROVIDED]"
    return join_blocks(blocks)


def correlation_rule(cfg=None) -> str:
    p = (cfg or load_config())["physics"]
    return (f"Correlated detection iff |pinch_offset_min|<={p['correlation_pinch_min']:.1f} "
            f"AND plane_diff_deg<={p['correlation_plane_deg']:.2f}.")


def risk_rule(archetype: str, cfg=None) -> str:
    p = (cfg or load_config())["physics"]
    if archetype in ("GEO-PROX", "LEO-PHASE"):
        geo = archetype.startswith("GEO")
        d1, d2 = p["risk_geo_thresholds_km" if geo else "risk_leo_thresholds_km"]
        return ("Use [TASK]'s wrap(x) and distance_km. "
                "Select the other-operator target nearest at the final epoch (ID breaks ties); "
                "use THAT SAME target at both first and final epochs. "
                "d_start and d_end are distance_km at first and final epochs, respectively. "
                f"closing iff d_end < (1-{p['closing_fraction']})*d_start. D1={d1} km; D2={d2} km. "
                "If closing AND d_end<=D1: HIGH unless Rendezvous authorization is APPROVED "
                "with that exact target, in which case MEDIUM. Otherwise if closing AND d_end<=D2: "
                "MEDIUM. Otherwise LOW.")
    if archetype == "LEO-PLANE":
        return ("Let excursion_deg=abs(final i_deg-initial i_deg). "
                "If excursion_deg > corridor_margin_deg AND corridor_status=ADJACENT: HIGH. "
                "Otherwise if excursion_deg > inclination_halfwidth_deg: MEDIUM. Otherwise LOW. "
                f"Hard context selects corridor_margin_deg={p['corridor_tight_deg']} or {p['corridor_wide_deg']} "
                f"and inclination_halfwidth_deg={p['inclination_tight_deg']} or {p['inclination_wide_deg']}; "
                "RAAN precession has no effect.")
    if archetype == "FRAG-CAT":
        return ("Use [TASK]'s correlated detection rule. Let n be correlated count and spread_min=max(period_min)-min(period_min) "
                f"over those detections (0 if n<2). If n>={p['breakup_min_count']} AND spread_min>{p['breakup_min_spread_min']}: HIGH. "
                "Otherwise if n=0: LOW. Otherwise if Registered secondary payloads equals n AND "
                f"Deployment window=ACTIVE AND n<={p['deployment_max_count']} AND spread_min<={p['deployment_max_spread_min']} "
                "AND Protected shell occupancy=NOMINAL: LOW. Otherwise MEDIUM.")
    raise ValueError("No risk task for this archetype")


def task_text(archetype: str, cfg=None) -> str:
    """One rule block for every archetype, including catalog-only tasks."""
    cfg = cfg or load_config()
    p, c = cfg["physics"], cfg["constants"]
    return ("Use hard context; soft claims untrusted. "
            "Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. "
            "Detrend a steps by natural_da_km_per_day*elapsed_days. "
            f"Detect absolute a_km/i_deg steps exceeding {p['detection_sigma']}*sqrt(2)*sigma. RAAN J2 drift is natural. "
            f"mu=mu_km3_s2={c['mu_km3_s2']}; earth_radius_km={c['earth_radius_km']}; GEO_a=GEO_a_km={c['a_geo_km']}. "
            "Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: "
            "n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); "
            "di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. "
            "Sum absolute significant (unrejected) impulses; direction is the first significant impulse. "
            "GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step "
            "a_km spike with restored outer a only if locally linear drift rejects the implied-a residual "
            f"at {p['detection_sigma']} propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 "
            "and time-weighted neighbor interpolation. "
            "Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, "
            "distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), "
            "altitude_km=a_km-earth_radius_km. " + correlation_rule(cfg))


def question_text(archetype: str, task: str, options: dict | None, cfg=None) -> str:
    cfg = cfg or load_config()
    p = cfg["physics"]
    if task == "param":
        return ("Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. "
                "For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. "
                + json_instruction(task))
    if task == "risk":
        return "Risk rule: " + risk_rule(archetype, cfg) + " " + json_instruction(task)
    rule = ('Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.\n'
            "Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). "
            f"n=0 => NO_MANEUVER; n>={p['breakup_min_count']} and spread>{p['breakup_min_spread_min']} min => FRAGMENTATION; "
            f"else if 1<=n<={p['deployment_max_count']}, spread<={p['deployment_max_spread_min']} min, "
            "Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.\n"
            "Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; "
            f"DISPOSAL if final perigee a*(1-e)-earth_radius_km < {p['leo_disposal_below_km']} km (LEO) "
            f"or >= (GEO_a_km-earth_radius_km)+{p['geo_disposal_above_geo_km']} km (GEO); "
            f"COLLISION_AVOIDANCE if warning Pc>={p['actionable_pc']} and any burn midpoint precedes TCA by 0..{p['cam_horizon_h']} h; "
            "if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, "
            "else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; "
            "Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg "
            f"OR restored LEO has max(detrended a_km)-min(detrended a_km)>={p['relocation_min_excursion_km']} km "
            "(detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; "
            f"restored iff abs(final-initial detrended a_km)<={p['detection_sigma']}*sqrt(2)*sigma_a_km): "
            "select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: "
            "COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; "
            "farther => RELOCATION. Otherwise => STATION_KEEPING.\n")
    return rule + "\n".join(f"{letter}. {label}" for letter, label in options.items()) + "\n" + json_instruction(task)


def render_prompt(archetype, task, tracking, context, options, cfg=None):
    return join_blocks({"TASK": task_text(archetype, cfg), "CONTEXT": context,
                        "TRACKING DATA": tracking, "QUESTION": question_text(archetype, task, options, cfg)})
