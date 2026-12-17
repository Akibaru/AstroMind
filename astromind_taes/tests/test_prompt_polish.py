"""Self-contained shared rules and their prompt-only interpretation."""
from copy import deepcopy

import pytest

from astromind_taes import oracle
from astromind_taes.physics import load_config
from astromind_taes.render import (
    correlation_rule, join_blocks, json_instruction, parse_blocks, question_text,
    task_text,
)
from astromind_taes.schemas import ARCHETYPES, LABELS
from astromind_taes.tests.test_oracle import catalog, elements, prompt


def test_all_archetypes_share_explicit_interval_geometry_and_intent_modes():
    options = dict(zip("ABCDEFGHIJK", LABELS))
    tasks = {task_text(archetype) for archetype in ARCHETYPES}
    questions = {question_text(archetype, "intent", options) for archetype in ARCHETYPES}
    assert len(tasks) == len(questions) == 1
    shared, question = tasks.pop(), questions.pop()
    for definition in (
        "Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses.",
        "Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days",
        "n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid)",
        "Sum absolute significant (unrejected) impulses; direction is the first significant impulse.",
        "GEO a_km and drift_deg_per_day are independent noisy channels",
        "wrap(x)=((x+180) mod 360)-180",
        "distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg))",
        "altitude_km=a_km-earth_radius_km",
        correlation_rule(),
    ):
        assert shared.count(definition) == 1
    assert 'Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.' in question
    assert "max(detrended a_km)-min(detrended a_km)>=1 km" in question
    assert "abs(final i_deg-initial i_deg)>inclination_halfwidth_deg" in question
    assert "final LEO altitude_km>control_altitude_upper_km" in question


@pytest.mark.parametrize("task", ["intent", "param", "risk"])
def test_json_instruction_has_one_sentence_and_single_line_evidence(task):
    instruction = json_instruction(task)
    assert instruction.count("Return only valid JSON") == 1
    assert "single-line key_evidence, no raw newlines" in instruction
    assert "\n" not in instruction


def test_leo_movement_uses_full_detrended_range_not_initial_displacement():
    a0 = load_config()["constants"]["earth_radius_km"] + 550
    rows = elements("LEO-PHASE", a_values=[a0, a0 + 0.6, a0 - 0.6, a0])
    # No point is 1 km from the initial a, but the restored series spans 1.2 km.
    assert oracle.solve(prompt("LEO-PHASE", "intent", rows))["label"] == "NONCOOP_RPO"


def test_catalog_mode_does_not_short_circuit_orbital_questions():
    a0 = load_config()["constants"]["earth_radius_km"] + 550
    rows = elements("LEO-PHASE", a_values=[a0, a0 + 2, a0 + 2, a0])
    orbital = prompt("LEO-PHASE", "intent", rows)
    assert '"Catalog Detections:"' in parse_blocks(orbital)["QUESTION"]
    assert oracle.solve(orbital)["label"] == "NONCOOP_RPO"
    assert oracle.solve(prompt("LEO-PHASE", "intent", rows, detections=[]))["label"] == "NO_MANEUVER"


@pytest.mark.parametrize("archetype", ["GEO-PROX", "LEO-PHASE", "FRAG-CAT"])
def test_risk_reuses_shared_definitions_without_repeating_them(archetype):
    text = prompt(archetype, "risk", detections=catalog(2, 0.2) if archetype == "FRAG-CAT" else None)
    question = parse_blocks(text)["QUESTION"]
    assert "[TASK]" in question
    assert text.count("wrap(x)=") == 1
    assert text.count("distance_km=") == 1
    assert text.count("Correlated detection iff") == 1


@pytest.mark.parametrize("location", ["TASK", "QUESTION"])
@pytest.mark.parametrize("compact", [False, True])
def test_catalog_parser_accepts_shared_or_question_rules_and_table_whitespace(location, compact):
    text = prompt("FRAG-CAT", "risk", detections=catalog(2, 0.2))
    blocks = deepcopy(parse_blocks(text))
    rule = correlation_rule()
    blocks["TASK"] = blocks["TASK"].replace(rule, "")
    blocks[location] += " " + rule.replace("<=", " <= ")
    if compact:
        blocks["TRACKING DATA"] = blocks["TRACKING DATA"].replace(" | ", "|")
    assert oracle.solve(join_blocks(blocks)) == {"risk": "LOW"}
