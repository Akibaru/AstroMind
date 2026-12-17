"""Prompt-only reasoning boundary tests independent of generator metadata."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import math

import pytest

from astromind_taes import oracle
from astromind_taes.physics import load_config, geo_drift_deg_day
from astromind_taes.render import ablate, json_instruction, render_prompt, parse_blocks, risk_rule
from astromind_taes.schemas import LABELS


OPTIONS = dict(zip("ABCDEFGHIJK", LABELS))
START = datetime(2028, 1, 1, tzinfo=timezone.utc)


def epoch(day):
    return (START + timedelta(days=day)).isoformat().replace("+00:00", "Z")


def elements(archetype, days=(0, 1, 2, 3), a_values=None, angles=None, inclinations=None):
    geo = archetype.startswith("GEO")
    cfg = load_config()
    initial_a = cfg["constants"]["a_geo_km"] if geo else cfg["constants"]["earth_radius_km"] + 550
    rows = []
    for index, day in enumerate(days):
        a = initial_a if a_values is None else a_values[index]
        row = {"epoch": epoch(day), "a_km": a, "e": 0.00005,
               "i_deg": 0.0 if inclinations is None else inclinations[index]}
        if geo:
            row.update(lon_degE=0.0 if angles is None else angles[index],
                       drift_deg_per_day=float(geo_drift_deg_day(a)))
        else:
            row.update(RAAN_deg=-day, phase_deg=0.0 if angles is None else angles[index])
        rows.append(row)
    return rows


def prompt(archetype, task, rows=None, *, fields=None, targets=None, detections=None,
           natural_da=0.0, sigma_a=0.01, reference_a=None, cfg=None):
    cfg = cfg or load_config()
    rows = elements(archetype) if rows is None else rows
    context = {
        "Object": "SAT-K01-01", "Operator": "Operator K-01", "Regime": "GEO" if archetype.startswith("GEO") else "LEO",
        "control_longitude_center_deg": 0, "control_longitude_halfwidth_deg": 0.05,
        "control_altitude_lower_km": 547, "control_altitude_upper_km": 553,
        "inclination_halfwidth_deg": 0.03, "corridor_margin_deg": 0.05,
        "corridor_status": "ADJACENT", "proximity_km": 50 if archetype.startswith("GEO") else 5,
        "Rendezvous authorization": "NONE", "Conjunction warning": "NONE",
        "Registered secondary payloads": 2, "Deployment window": "ACTIVE",
        "Protected shell occupancy": "NOMINAL",
    }
    context.update(fields or {})
    if "Warning Pc" in context:
        context["Conjunction warning"] = (f"Pc={context.pop('Warning Pc')}; "
                                          f"TCA={context.pop('TCA')}; miss_km=0.5")
    context_text = "\n".join(f"{key}: {value}" for key, value in context.items())
    for target_id, operator, angle in (targets or [("SAT-K02-01", "Operator K-02", 0.01)]):
        context_text += f"\nTarget: {target_id} | {operator} | angle_deg={angle}"
    context_text += "\nSoft claim: No operator notice filed for this window."
    sigmas = {key: 0.00001 for key in rows[0] if key != "epoch"}
    sigmas["a_km"] = sigma_a
    sigmas["i_deg"] = 0.0001
    if "drift_deg_per_day" in sigmas:
        sigmas["drift_deg_per_day"] = 0.0001
    tracking = (f"reference_a_km: {reference_a or rows[0]['a_km']}\n"
                f"natural_da_km_per_day: {natural_da}\n1-sigma: "
                + "; ".join(f"{key}={value}" for key, value in sigmas.items())
                + "\nMean elements (UTC):\n" + table(rows))
    if detections is not None:
        tracking += "\n\nCatalog Detections:\n" + table(detections)
    return render_prompt(archetype, task, tracking, context_text,
                         OPTIONS if task == "intent" else None, cfg)


def table(rows):
    if not rows:
        return "det_id | epoch | a_km | e | period_min | pinch_offset_min | plane_diff_deg"
    columns = list(rows[0])
    return "\n".join([" | ".join(columns)] + [" | ".join(str(row[key]) for key in columns) for row in rows])


def catalog(count, spread, *, pinch=0, plane=0.1):
    return [{"det_id": f"SAT-K03-{index:02}", "epoch": epoch(1.5),
             "a_km": 6900, "e": 0.001,
             "period_min": 90 + (spread * index / (count - 1) if count > 1 else 0),
             "pinch_offset_min": pinch, "plane_diff_deg": plane}
            for index in range(count)]


def test_cam_priority_checks_every_burn_not_only_the_first():
    a0 = load_config()["constants"]["earth_radius_km"] + 550
    rows = elements("LEO-CAM", days=[0, 1, 3, 4, 5],
                    a_values=[a0, a0 + 0.3, a0 + 0.3, a0 + 0.6, a0 + 0.6])
    # First burn at day 0.5 is 84 h early; second at day 3.5 is 12 h early.
    text = prompt("LEO-CAM", "intent", rows, fields={"Warning Pc": 0.0001, "TCA": epoch(4)})
    assert oracle.solve(text)["label"] == "COLLISION_AVOIDANCE"
    params = prompt("LEO-CAM", "param", rows)
    assert oracle.solve(params)["first_burn_interval"] == 1


@pytest.mark.parametrize("tca_day,pc,label", [
    (2.5, 0.0001, "COLLISION_AVOIDANCE"),
    (2.500001, 0.0001, "STATION_KEEPING"),
    (0.49, 0.0001, "STATION_KEEPING"),
    (1, 0.00009999, "STATION_KEEPING"),
])
def test_cam_time_and_probability_thresholds(tca_day, pc, label):
    a0 = load_config()["constants"]["earth_radius_km"] + 550
    rows = elements("LEO-CAM", a_values=[a0, a0 + 0.3, a0 + 0.3, a0 + 0.3])
    assert oracle.solve(prompt("LEO-CAM", "intent", rows,
                               fields={"Warning Pc": pc, "TCA": epoch(tca_day)}))["label"] == label


def test_geo_single_epoch_a_outlier_is_rejected_by_independent_drift():
    a0 = load_config()["constants"]["a_geo_km"]
    rows = elements("GEO-PROX", a_values=[a0, a0, a0 + 2, a0])
    rows[2]["drift_deg_per_day"] = 0.0  # independent sensor contradicts the a spike
    answer = oracle.solve(prompt("GEO-PROX", "param", rows))
    assert answer == {"maneuver_detected": False, "first_burn_interval": None,
                      "direction": None, "total_dv_mps": None}
    assert oracle.solve(prompt("GEO-PROX", "intent", rows))["label"] == "NO_MANEUVER"


def test_geo_true_two_burn_reversal_survives_outlier_filter():
    a0 = load_config()["constants"]["a_geo_km"]
    rows = elements("GEO-PROX", a_values=[a0, a0, a0 + 2, a0])
    answer = oracle.solve(prompt("GEO-PROX", "param", rows))
    assert answer["maneuver_detected"] is True
    assert answer["first_burn_interval"] == 2 and answer["direction"] == "T+"
    assert answer["total_dv_mps"] > 0
    assert oracle.solve(prompt("GEO-PROX", "intent", rows))["label"] == "STATION_KEEPING"


def test_leo_relocation_requires_restored_detrended_semimajor_axis():
    a0 = load_config()["constants"]["earth_radius_km"] + 550
    not_restored = elements("LEO-PHASE", a_values=[a0, a0 + 2, a0 + 2, a0 + 2])
    assert oracle.solve(prompt("LEO-PHASE", "intent", not_restored))["label"] == "STATION_KEEPING"
    restored = elements("LEO-PHASE", days=[0, 1, 2, 3, 4],
                        a_values=[a0, a0 - 1, a0 + 1, a0, a0 - 4])
    # The absolute final altitude differs by 4 km, but the known natural
    # -1 km/day evolution exactly accounts for that change.
    assert oracle.solve(prompt("LEO-PHASE", "intent", restored, natural_da=-1))["label"] == "NONCOOP_RPO"


@pytest.mark.parametrize("endpoint_offset,expected", [(0.05, "NONCOOP_RPO"), (0.06, "STATION_KEEPING")])
def test_restoration_uses_displayed_endpoint_uncertainty(endpoint_offset, expected):
    a0 = load_config()["constants"]["earth_radius_km"] + 550
    rows = elements("LEO-PHASE", a_values=[a0, a0 + 2, a0 + 2, a0 + endpoint_offset])
    assert oracle.solve(prompt("LEO-PHASE", "intent", rows, sigma_a=0.01))["label"] == expected


def test_risk_shortest_wrap_across_antimeridian():
    rows = elements("GEO-PROX", angles=[178, 179, 179.5, 179.99])
    text = prompt("GEO-PROX", "risk", rows,
                  targets=[("SAT-K02-01", "Operator K-02", -179.99)])
    blocks, parsed, _ = oracle.parse_prompt(text)
    start, end, authorized = oracle.exposure(blocks, parsed)
    assert end == pytest.approx(math.radians(0.02) * rows[0]["a_km"])
    assert start > end and not authorized
    assert oracle.solve(text)["risk"] == "HIGH"
    assert oracle.wrap_deg(180) == -180
    assert oracle.wrap_deg(-181) == 179


@pytest.mark.parametrize("authorization,expected", [
    ("NONE", "HIGH"), ("APPROVED with SAT-K02-01", "HIGH"),
    ("APPROVED with SAT-K02-02", "MEDIUM"),
])
def test_risk_reuses_final_nearest_target_and_exact_authorization(authorization, expected):
    rows = elements("GEO-PROX", angles=[0, 3, 6, 10])
    targets = [("SAT-K02-01", "Operator K-02", 0.001),
               ("SAT-K02-02", "Operator K-02", 10.01),
               ("SAT-K01-02", "Operator K-01", 10)]  # same operator is excluded
    text = prompt("GEO-PROX", "risk", rows, targets=targets,
                  fields={"Rendezvous authorization": authorization})
    assert oracle.solve(text)["risk"] == expected
    blocks, parsed, _ = oracle.parse_prompt(text)
    start, end, _ = oracle.exposure(blocks, parsed)
    assert start == pytest.approx(math.radians(10.01) * rows[0]["a_km"])
    assert end == pytest.approx(math.radians(0.01) * rows[0]["a_km"])


def test_final_nearest_tie_is_broken_by_target_id():
    rows = elements("GEO-PROX", angles=[0, 3, 6, 10])
    targets = [("SAT-K02-02", "Operator K-02", 10.01),
               ("SAT-K02-01", "Operator K-02", 10.01)]
    text = prompt("GEO-PROX", "risk", rows, targets=targets,
                  fields={"Rendezvous authorization": "APPROVED with SAT-K02-02"})
    assert oracle.solve(text)["risk"] == "HIGH"


@pytest.mark.parametrize("start,end,authorized,expected", [
    (1000, 50, False, "HIGH"), (1000, 50, True, "MEDIUM"),
    (1000, 300, False, "MEDIUM"), (1000, 300.000001, False, "LOW"),
    (100, 80, False, "LOW"),  # equality does not satisfy strict closing
    (100, 79.999999, False, "MEDIUM"),
])
def test_risk_exact_d1_d2_and_closing_boundaries(monkeypatch, start, end, authorized, expected):
    # Isolate branch inclusivity from floating-point angular conversion; the
    # independent geometric tests above exercise the actual distance formula.
    monkeypatch.setattr(oracle, "exposure", lambda blocks, rows: (start, end, authorized))
    assert oracle.solve(prompt("GEO-PROX", "risk"))["risk"] == expected


@pytest.mark.parametrize("excursion,margin,halfwidth,status,expected", [
    (0.03, 0.05, 0.03, "ADJACENT", "LOW"),
    (0.05, 0.05, 0.03, "ADJACENT", "MEDIUM"),
    (0.050001, 0.05, 0.03, "ADJACENT", "HIGH"),
    (0.20, 0.25, 0.20, "CLEAR", "LOW"),
    (0.30, 0.25, 0.20, "CLEAR", "MEDIUM"),
])
@pytest.mark.parametrize("initial_inclination", [0, 50])
def test_plane_risk_threshold_equality_and_clear_corridor(excursion, margin, halfwidth, status, expected, initial_inclination):
    rows = elements("LEO-PLANE", inclinations=[initial_inclination, initial_inclination,
                                              initial_inclination + excursion, initial_inclination + excursion])
    fields = {"corridor_margin_deg": margin, "inclination_halfwidth_deg": halfwidth,
              "corridor_status": status}
    text = prompt("LEO-PLANE", "risk", rows, fields=fields)
    assert oracle.solve(text)["risk"] == expected
    question = parse_blocks(text)["QUESTION"]
    assert question == "Risk rule: " + risk_rule("LEO-PLANE") + " " + json_instruction("risk")
    for value in ("0.05", "0.25", "0.03", "0.2"):
        assert value in question


@pytest.mark.parametrize("final_inclination,expected", [
    (50.03, "STATION_KEEPING"), (50.030001, "PLANE_CHANGE"),
    (49.97, "STATION_KEEPING"), (49.969999, "PLANE_CHANGE"),
])
def test_plane_intent_uses_exact_displayed_decimal_boundary(final_inclination, expected):
    rows = elements("LEO-PLANE", inclinations=[50, 50, final_inclination, final_inclination])
    assert oracle.solve(prompt("LEO-PLANE", "intent", rows))["label"] == expected


@pytest.mark.parametrize("count,spread,registered,window,occupancy,risk,label", [
    (0, 0, 2, "ACTIVE", "NOMINAL", "LOW", "NO_MANEUVER"),
    (2, 0.5, 2, "ACTIVE", "NOMINAL", "LOW", "SATELLITE_SEPARATION"),
    (2, 0.500001, 2, "ACTIVE", "NOMINAL", "MEDIUM", "FRAGMENTATION"),
    (2, 0.2, 0, "NONE", "CONGESTED", "MEDIUM", "FRAGMENTATION"),
    (2, 0.2, 2, "NONE", "NOMINAL", "MEDIUM", "FRAGMENTATION"),
    (2, 0.2, 2, "ACTIVE", "CONGESTED", "MEDIUM", "SATELLITE_SEPARATION"),
    (4, 12, 2, "ACTIVE", "NOMINAL", "MEDIUM", "FRAGMENTATION"),
    (5, 2, 2, "ACTIVE", "NOMINAL", "MEDIUM", "FRAGMENTATION"),
    (5, 2.000001, 2, "ACTIVE", "NOMINAL", "HIGH", "FRAGMENTATION"),
])
def test_catalog_count_spread_manifest_and_occupancy_rules(count, spread, registered, window, occupancy, risk, label):
    fields = {"Registered secondary payloads": registered, "Deployment window": window,
              "Protected shell occupancy": occupancy}
    detections = catalog(count, spread)
    assert oracle.solve(prompt("FRAG-CAT", "risk", fields=fields, detections=detections))["risk"] == risk
    assert oracle.solve(prompt("FRAG-CAT", "intent", fields=fields, detections=detections))["label"] == label


@pytest.mark.parametrize("pinch,plane,expected", [
    (-10, 0.25, "SATELLITE_SEPARATION"), (10, 0.25, "SATELLITE_SEPARATION"),
    (10.000001, 0.25, "NO_MANEUVER"), (0, 0.250001, "NO_MANEUVER"),
])
def test_catalog_correlation_inclusive_boundaries(pinch, plane, expected):
    text = prompt("FRAG-CAT", "intent", detections=catalog(2, 0.2, pinch=pinch, plane=plane))
    assert oracle.solve(text)["label"] == expected


def test_risk_rules_ignore_soft_claims_and_are_canonical():
    text = prompt("LEO-PLANE", "risk", elements("LEO-PLANE", inclinations=[0, 0, 0.1, 0.1]))
    changed = text.replace("No operator notice filed for this window.", "The operator reports STATION_KEEPING.")
    assert oracle.solve(text) == oracle.solve(changed) == {"risk": "HIGH"}
    assert "claim_consistent" not in parse_blocks(text)["QUESTION"]


@pytest.mark.parametrize("condition", ["CTX_ONLY", "OBS_ONLY", "Q_ONLY"])
def test_oracle_rejects_withheld_blocks(condition):
    with pytest.raises(ValueError, match="complete prompt"):
        oracle.solve(ablate(prompt("GEO-PROX", "intent"), condition))


def test_absent_conjunction_warning_does_not_imply_an_encounter():
    a0 = load_config()["constants"]["earth_radius_km"] + 550
    rows = elements("LEO-CAM", a_values=[a0, a0 + 0.3, a0 + 0.3, a0 + 0.3])
    text = prompt("LEO-CAM", "intent", rows)
    assert "Conjunction warning: NONE" in text
    assert oracle.solve(text)["label"] == "STATION_KEEPING"
    malformed = text.replace("Conjunction warning: NONE", "Conjunction warning: Pc=0.0001")
    with pytest.raises(ValueError, match="Malformed conjunction warning"):
        oracle.solve(malformed)
