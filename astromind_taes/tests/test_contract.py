"""Generator contracts, physical scenario structure, and offline guarantees."""
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import datetime
import re
import socket

import numpy as np
import pytest
from pydantic import ValidationError

from astromind_taes.physics import load_config, orbital_period_min
from astromind_taes.render import BLOCK_ORDER, JSON_SCHEMAS, ablate, parse_blocks, question_text, task_text
from astromind_taes.schemas import ARCHETYPES, EXPECTED_LABELS, EXPECTED_RISKS, INTEGRATED, LABELS, TASKS, Item


@pytest.fixture(scope="module")
def sample_records():
    from astromind_taes.generate import generate_dataset
    return generate_dataset(split="dev", n_per_archetype=3, seed=20261123)


def test_complete_task_variant_and_snr_coverage(sample_records):
    assert len(sample_records) == 204
    assert len({r["family_id"] for r in sample_records}) == 21
    assert len({(r["family_id"], r["variant"]) for r in sample_records}) == 84
    assert len({r["item_id"] for r in sample_records}) == 204
    assert Counter(r["task"] for r in sample_records) == {"intent": 84, "param": 72, "risk": 48}
    groups = defaultdict(list)
    for record in sample_records:
        Item.model_validate(record)
        groups[record["archetype"], record["snr_tier"], record["task"]].append(record)
        expected_group = "integrated" if record["archetype"] in INTEGRATED else "physical_control"
        assert record["archetype_group"] == expected_group
    for archetype in ARCHETYPES:
        for tier in ("high", "medium", "low"):
            for task in TASKS[archetype]:
                assert {r["variant"] for r in groups[archetype, tier, task]} == {1, 2, 3, 4}
    assert sum(r["task"] == "param" and r["snr_tier"] == "low" for r in sample_records) == 24


def test_declared_archetype_scenario_outcomes(sample_records):
    for record in sample_records:
        index = record["variant"] - 1
        if record["task"] == "intent":
            assert record["truth"]["label"] == EXPECTED_LABELS[record["archetype"]][index]
        elif record["task"] == "risk":
            assert record["truth"]["risk"] == EXPECTED_RISKS[record["archetype"]][index]


def test_shared_task_and_intent_rules_cover_all_archetypes(sample_records):
    options = dict(zip("ABCDEFGHIJK", LABELS))
    assert len({task_text(archetype) for archetype in ARCHETYPES}) == 1
    assert len({question_text(archetype, "intent", options) for archetype in ARCHETYPES}) == 1
    assert len({parse_blocks(r["prompt_full"])["TASK"] for r in sample_records}) == 1
    rules = {re.sub(r"(?m)^[A-K]\. [A-Z_]+\n?", "", parse_blocks(r["prompt_full"])["QUESTION"])
             for r in sample_records if r["task"] == "intent"}
    assert len(rules) == 1
    shared = task_text(ARCHETYPES[0])
    for needed in ("Gauss", "independent noisy channels", "pinch_offset_min", "plane_diff_deg", "a_mid"):
        assert needed in shared


def test_explicit_json_output_schemas(sample_records):
    for record in sample_records:
        question = parse_blocks(record["prompt_full"])["QUESTION"]
        assert question.count("Return only valid JSON") == 1
        assert f"Return only valid JSON (single-line key_evidence, no raw newlines): {JSON_SCHEMAS[record['task']]}" in question
        assert '"key_evidence":"<brief justification>"' in question


@pytest.mark.parametrize("condition,withheld", [
    ("FULL", set()), ("CTX_ONLY", {"TRACKING DATA"}),
    ("OBS_ONLY", {"CONTEXT"}), ("Q_ONLY", {"CONTEXT", "TRACKING DATA"}),
])
def test_ablation_preserves_order_and_exact_withheld_placeholders(sample_records, condition, withheld):
    for record in sample_records:
        original = parse_blocks(record["prompt_full"])
        text = ablate(record["prompt_full"], condition)
        assert text == record[f"prompt_{condition.lower()}"]
        blocks = parse_blocks(text)
        assert tuple(blocks) == BLOCK_ORDER
        for header in BLOCK_ORDER:
            assert blocks[header] == ("[NOT PROVIDED]" if header in withheld else original[header])


def test_warning_text_and_fictional_family_identifiers(sample_records):
    primary_by_family = {}
    for record in sample_records:
        context = parse_blocks(record["prompt_full"])["CONTEXT"]
        warning = re.search(r"(?m)^Conjunction warning: (.+)$", context).group(1)
        if record["archetype"] == "LEO-CAM":
            assert re.fullmatch(r"Pc=[\d.eE+-]+; TCA=[^;]+; miss_km=[\d.eE+-]+", warning)
            assert float(warning.split("miss_km=")[1]) > 0
        else:
            assert warning == "NONE"
            assert "miss_km" not in context and "TCA=" not in context
        assert "Warning Pc:" not in context
        object_id = re.search(r"(?m)^Object: (SAT-K\d+-01)$", context).group(1)
        operator = re.search(r"(?m)^Operator: (Operator K-\d+)$", context).group(1)
        primary_index = int(re.search(r"K(\d+)", object_id).group(1))
        assert operator == f"Operator K-{primary_index:02d}"
        assert primary_by_family.setdefault(record["family_id"], object_id) == object_id
        target = re.search(r"(?m)^Target: (SAT-K\d+-01) \| (Operator K-\d+) \|", context)
        if target:
            assert target.group(1) == f"SAT-K{primary_index + 1:02d}-01"
            assert target.group(2) == f"Operator K-{primary_index + 1:02d}"
        detection_ids = [r["det_id"] for r in record["simulation"].get("detections") or []]
        assert len(set(detection_ids)) == len(detection_ids)
        assert all(det_id.startswith(f"SAT-K{primary_index + 2:02d}-") for det_id in detection_ids)
    assert len(set(primary_by_family.values())) == len(primary_by_family)


def test_active_claim_one_match_three_contradictions_and_no_notice(sample_records):
    from astromind_taes.generate import CLAIM_TEMPLATES, OPERATIONAL_CLAIM_LABELS
    families = defaultdict(dict)
    for record in sample_records:
        families[record["family_id"]][record["variant"]] = record
    active_count = notice_count = 0
    for variants in families.values():
        records = list(variants.values())
        claim_types = {r["claim_type"] for r in records}
        assert len(claim_types) == 1
        claim_lines = []
        for record in records:
            context = parse_blocks(record["prompt_full"])["CONTEXT"]
            claim_lines.append(next(line for line in context.splitlines() if line.startswith("Soft claim:")))
        assert len(set(claim_lines)) == 1
        if records[0]["claim_type"] == "no_notice":
            notice_count += 1
            assert claim_lines[0] == "Soft claim: No operator notice filed for this window."
            assert all(r["claim_consistent"] is None for r in records)
            assert "The operator filed" not in claim_lines[0]
        else:
            active_count += 1
            assert Counter(r["claim_consistent"] for r in records) == {True: 1, False: 3}
            claim_type = records[0]["claim_type"]
            assert claim_type in OPERATIONAL_CLAIM_LABELS[records[0]["archetype"]]
            assert claim_lines[0].removeprefix("Soft claim: ") in CLAIM_TEMPLATES[claim_type]
        assert not any(label in claim_lines[0] for label in LABELS)
    assert active_count > 0 and notice_count > 0
    # The prescribed approximately 15% uses rounded family counts.
    assert notice_count == round(len(families) * load_config()["generation"]["no_notice_fraction"])


def test_nullable_claim_schema_is_strict(sample_records):
    no_notice = deepcopy(next(r for r in sample_records if r["claim_type"] == "no_notice"))
    assert Item.model_validate(no_notice).claim_consistent is None
    no_notice["claim_consistent"] = True
    with pytest.raises(ValidationError, match="no_notice"):
        Item.model_validate(no_notice)
    active = deepcopy(next(r for r in sample_records if r["claim_type"] != "no_notice"))
    active["claim_consistent"] = None
    with pytest.raises(ValidationError, match="active claim"):
        Item.model_validate(active)
    active["claim_consistent"] = "true"
    with pytest.raises(ValidationError):
        Item.model_validate(active)


def test_every_displayed_channel_has_positive_recorded_sigma(sample_records):
    channels = {"a_km", "e", "i_deg", "lon_degE", "drift_deg_per_day", "RAAN_deg",
                "phase_deg", "period_min", "pinch_offset_min", "plane_diff_deg"}
    for record in sample_records:
        simulation = record["simulation"]
        tracking = simulation["tracking_rows"]
        assert tracking and simulation["noiseless_rows"]
        displayed = channels.intersection(tracking[0])
        if simulation.get("detections"):
            displayed |= channels.intersection(simulation["detections"][0])
        for channel in displayed:
            assert record["noise_sigmas"][channel] > 0
            assert np.isfinite(record["noise_sigmas"][channel])
            assert channel in parse_blocks(record["prompt_full"])["TRACKING DATA"]
        for row in tracking:
            stamp = datetime.fromisoformat(row["epoch"].replace("Z", "+00:00"))
            assert stamp.utcoffset().total_seconds() == 0


def test_parameter_tolerance_propagates_the_displayed_uncertainty(sample_records):
    cfg = load_config()
    for record in sample_records:
        if record["task"] != "param":
            continue
        truth = record["truth"]
        if not truth["maneuver_detected"]:
            assert truth["first_burn_interval"] is None
            assert truth["direction"] is None
            assert truth["total_dv_mps"] is None
            continue
        assert record["dv_sigma_mps"] > 0
        expected_tol_mps = max(cfg["noise"]["relative_tolerance_floor"] * abs(truth["total_dv_mps"]),
                               cfg["noise"]["propagated_sigma_multiplier"] * record["dv_sigma_mps"],
                               cfg["noise"]["quantization_floor_mps"])
        assert record["prop_tol_mps"] == pytest.approx(expected_tol_mps)
        assert len(record["simulation"]["burns"]) > 0


def test_normal_scenarios_have_normal_burns_and_natural_raan(sample_records):
    plane = [r for r in sample_records if r["archetype"] == "LEO-PLANE" and r["task"] == "param"]
    assert plane
    for record in plane:
        for burn in record["simulation"]["burns"]:
            assert burn["dv_T_mps"] == 0
            assert burn["dv_N_mps"] != 0
            assert burn["u_deg"] == 0
        rows = record["simulation"]["noiseless_rows"]
        assert rows[-1]["RAAN_deg"] != rows[0]["RAAN_deg"]
        if record["variant"] == 4:
            assert not record["simulation"]["burns"]
            assert rows[-1]["i_deg"] == rows[0]["i_deg"]
            assert not record["truth"]["maneuver_detected"]


def test_physical_scenarios_meet_configured_disposal_plane_and_catalog_conditions(sample_records):
    cfg = load_config()
    p, g, c = cfg["physics"], cfg["generation"], cfg["constants"]
    for record in sample_records:
        if record["task"] != "intent":
            continue
        archetype, variant = record["archetype"], record["variant"]
        rows, burns = record["simulation"]["noiseless_rows"], record["simulation"]["burns"]
        if record["truth"]["label"] == "NO_MANEUVER":
            assert burns == []
        if archetype == "GEO-DISP" and variant == 1:
            assert len(burns) == 2
            assert rows[-1]["e"] < p["max_circular_eccentricity"]
            assert rows[-1]["a_km"] * (1 - rows[-1]["e"]) >= c["a_geo_km"] + p["geo_disposal_above_geo_km"]
            assert g["geo_disposal_raise_km"][0] <= rows[-1]["a_km"] - rows[0]["a_km"] <= g["geo_disposal_raise_km"][1]
        elif archetype == "LEO-ALT":
            if variant == 1:
                assert 3 <= len(burns) <= 5
                assert all(burn["dv_T_mps"] > 0 for burn in burns)
            elif variant == 2:
                assert rows[-1]["a_km"] * (1 - rows[-1]["e"]) - c["earth_radius_km"] < p["leo_disposal_below_km"]
                assert any(burn["dv_T_mps"] < 0 for burn in burns)
            elif variant == 3:
                assert 1 <= len(burns) <= 3
            elif variant == 4:
                assert rows[-1]["a_km"] < rows[0]["a_km"]
        elif archetype == "LEO-PLANE" and variant != 4:
            change_deg = abs(rows[-1]["i_deg"] - rows[0]["i_deg"])
            bounds = g["leo_plane_large_di_deg"] if variant == 3 else g["leo_plane_medium_di_deg"]
            assert bounds[0] <= change_deg <= bounds[1]
        elif archetype == "FRAG-CAT":
            assert len(rows) == 6
            detections = record["simulation"]["detections"]
            correlated = [d for d in detections if abs(d["pinch_offset_min"]) <= p["correlation_pinch_min"]
                          and d["plane_diff_deg"] <= p["correlation_plane_deg"]]
            if variant in (1, 2):
                assert len(correlated) == 2
                assert max(d["period_min"] for d in correlated) - min(d["period_min"] for d in correlated) <= 0.30
            elif variant == 3:
                assert 7 <= len(correlated) <= 14
                assert max(d["period_min"] for d in correlated) - min(d["period_min"] for d in correlated) > p["breakup_min_spread_min"]
            else:
                assert 1 <= len(detections) <= 2 and not correlated
                assert all(abs(d["pinch_offset_min"]) > 90 and d["plane_diff_deg"] > 5 for d in detections)


@pytest.mark.parametrize("variant", [1, 2, 3])
def test_correlated_catalog_orbits_can_reach_parent_at_pinch(sample_records, variant):
    """A common-origin detection must have a radial range containing its parent.

    Large period spreads require eccentric fragment orbits: assigning the same
    tiny circular eccentricity to every semimajor axis makes a common pinch
    geometrically impossible even if the catalog's pinch metadata says so.
    """
    cfg = load_config()
    items = [r for r in sample_records if r["archetype"] == "FRAG-CAT"
             and r["task"] == "intent" and r["variant"] == variant]
    assert {item["snr_tier"] for item in items} == {"high", "medium", "low"}
    for item in items:
        parent = item["simulation"]["noiseless_rows"]
        origin = datetime.fromisoformat(parent[0]["epoch"])
        parent_times_s = [(datetime.fromisoformat(row["epoch"]) - origin).total_seconds() for row in parent]
        parent_axes_km = [row["a_km"] for row in parent]
        correlated = [d for d in item["simulation"]["detections"]
                      if abs(d["pinch_offset_min"]) <= cfg["physics"]["correlation_pinch_min"]
                      and d["plane_diff_deg"] <= cfg["physics"]["correlation_plane_deg"]]
        assert correlated
        for detection in correlated:
            event_s = (datetime.fromisoformat(detection["epoch"]) - origin).total_seconds()
            parent_radius_km = float(np.interp(event_s, parent_times_s, parent_axes_km))
            a_km, eccentricity = detection["a_km"], detection["e"]
            assert 0 <= eccentricity < 1
            assert a_km * (1 - eccentricity) <= parent_radius_km <= a_km * (1 + eccentricity)
            assert 0 <= detection["plane_diff_deg"] <= cfg["physics"]["correlation_plane_deg"]
            # Displayed a and period are independently noisy observations of
            # the same two-body mean orbit, with explicit propagated units.
            calculated_period_min = float(orbital_period_min(a_km))
            sigma_period_min = np.hypot(item["noise_sigmas"]["period_min"],
                                        1.5 * calculated_period_min / a_km * item["noise_sigmas"]["a_km"])
            assert abs(detection["period_min"] - calculated_period_min) <= cfg["physics"]["detection_sigma"] * sigma_period_min


def test_oracle_uses_only_the_prompt(sample_records):
    from astromind_taes.oracle import solve
    for record in sample_records:
        # Only the string enters solve: no labels, family metadata, or simulation.
        answer = solve(record["prompt_full"])
        assert record["ref_from_prompt"] == answer
        truth = record["truth"]
        if record["task"] == "param":
            for key in ("maneuver_detected", "first_burn_interval", "direction"):
                assert answer[key] == truth[key]
            if truth["maneuver_detected"]:
                assert abs(answer["total_dv_mps"] - truth["total_dv_mps"]) <= load_config()["noise"]["oracle_max_tol_fraction"] * record["prop_tol_mps"]
        else:
            assert answer == truth


def test_dev_and_test_have_independent_master_seeds():
    from astromind_taes.generate import generate_dataset
    dev = generate_dataset(split="dev", n_per_archetype=1, dev_seed=20261123, test_seed=20261201)
    unchanged_dev = generate_dataset(split="dev", n_per_archetype=1, dev_seed=20261123, test_seed=20261231)
    test = generate_dataset(split="test", n_per_archetype=1, dev_seed=20261123, test_seed=20261201)
    unchanged_test = generate_dataset(split="test", n_per_archetype=1, dev_seed=20261199, test_seed=20261201)
    assert dev == unchanged_dev
    assert test == unchanged_test
    assert all(r["family_id"].startswith("DEV-") for r in dev)
    assert all(r["family_id"].startswith("TEST-") for r in test)
    assert {r["family_id"] for r in dev}.isdisjoint(r["family_id"] for r in test)
    assert {r["prompt_full"] for r in dev}.isdisjoint(r["prompt_full"] for r in test)


def test_human_review_is_stratified_and_answers_separated(sample_records, tmp_path):
    from astromind_taes.generate import write_dataset
    write_dataset(sample_records, tmp_path)
    prompts = (tmp_path / "human_review_prompts.md").read_text(encoding="utf-8")
    answers = (tmp_path / "human_review_answers.md").read_text(encoding="utf-8")
    selected = [r for r in sample_records if r["item_id"] in prompts]
    assert len(selected) == 21
    assert {r["item_id"] for r in selected} == {r["item_id"] for r in sample_records if r["item_id"] in answers}
    for archetype in ARCHETYPES:
        items = [r for r in selected if r["archetype"] == archetype]
        assert len(items) == 3
        assert {r["snr_tier"] for r in items} == {"high", "medium", "low"}
        assert set(TASKS[archetype]) <= {r["task"] for r in items}
    for record in selected:
        assert record["prompt_full"] in prompts
    for forbidden in ("Gold answer", "Simulation truth", '"truth":', '"burns":', "prop_tol_mps"):
        assert forbidden not in prompts
    assert "formula" in answers.lower()
    assert "truth" in answers.lower()


def test_failed_family_attempt_is_retried_without_param_omissions(monkeypatch):
    from astromind_taes import generate
    original_solve = generate.solve
    rejected = False
    def fail_first_param(prompt):
        nonlocal rejected
        answer = original_solve(prompt)
        if not rejected and "maneuver_detected" in answer:
            rejected = True
            answer = dict(answer)
            answer["maneuver_detected"] = not answer["maneuver_detected"]
        return answer
    monkeypatch.setattr(generate, "solve", fail_first_param)
    records = generate.generate_dataset(split="dev", n_per_archetype=3, seed=20261123)
    assert rejected
    assert len(records) == 204
    assert sum(r["task"] == "param" for r in records) == 72
    assert any(r["attempt"] > 0 for r in records)
    retried = next(r["family_id"] for r in records if r["attempt"] > 0)
    assert len({r["attempt"] for r in records if r["family_id"] == retried}) == 1


@pytest.mark.parametrize("operation", [
    lambda: socket.create_connection(("127.0.0.1", 9)),
    lambda: socket.getaddrinfo("example.invalid", 80),
    lambda: socket.gethostbyname("example.invalid"),
])
def test_offline_fixture_blocks_connection_and_dns(operation):
    with pytest.raises(AssertionError, match="offline"):
        operation()


@pytest.mark.parametrize("method,socket_type", [("connect", socket.SOCK_STREAM),
                                                ("connect_ex", socket.SOCK_STREAM),
                                                ("sendto", socket.SOCK_DGRAM)])
def test_offline_fixture_blocks_raw_tcp_and_udp(method, socket_type):
    with socket.socket(socket.AF_INET, socket_type) as channel:
        with pytest.raises(AssertionError, match="offline"):
            if method == "sendto":
                channel.sendto(b"offline-test", ("127.0.0.1", 9))
            else:
                getattr(channel, method)(("127.0.0.1", 9))
