"""Independent synthetic scorer checks (no generated gold used as a shortcut)."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile

import numpy as np
import pytest

from astromind_taes.scoring import CONDITIONS, report_json, score, write_report


LABELS = (
    "STATION_KEEPING", "COLLISION_AVOIDANCE", "RELOCATION", "COOP_RENDEZVOUS",
    "NONCOOP_RPO", "ORBIT_RAISING", "PLANE_CHANGE", "DISPOSAL", "FRAGMENTATION",
    "SATELLITE_SEPARATION", "NO_MANEUVER",
)
CONFIG = {
    "bootstrap_replicates": 61,
    "bootstrap_seed": 37,
    "bootstrap_confidence": 0.95,
    "inversion_relative_tolerances": [0.05, 0.15, 0.30],
}


def family(family_id="DEV-001", *, task="intent", group="integrated", claim=True,
           snr="high"):
    options = dict(zip("ABCDEFGHIJK", LABELS))
    labels = ["NONCOOP_RPO", "COOP_RENDEZVOUS", "STATION_KEEPING", "NO_MANEUVER"]
    contexts = ["context one", "context two", "context one", "context two"]
    physics = ["physics one", "physics one", "physics two", "physics three"]
    if group == "physical_control":
        contexts = ["shared control context"] * 4
        physics = [f"physical trajectory {variant}" for variant in range(1, 5)]
    result = []
    for variant in range(1, 5):
        if task == "param":
            truth = {"maneuver_detected": variant != 4,
                     "first_burn_interval": 1 if variant != 4 else None,
                     "direction": "T+" if variant != 4 else None,
                     "total_dv_mps": 10.0 if variant != 4 else None}
        elif task == "risk":
            truth = {"risk": ["HIGH", "MEDIUM", "LOW", "LOW"][variant - 1]}
        else:
            truth = {"label": labels[variant - 1],
                     "letter": next(letter for letter, label in options.items()
                                    if label == labels[variant - 1])}
        prompt = ("[TASK]\nIndependent synthetic task.\n\n[CONTEXT]\n" + contexts[variant - 1]
                  + "\n\n[TRACKING DATA]\n" + physics[variant - 1]
                  + "\n\n[QUESTION]\nReturn the requested fields.")
        result.append({
            "item_id": f"{family_id}-v{variant}-{task}", "family_id": family_id,
            "variant": variant, "task": task,
            "archetype": "GEO-PROX" if group == "integrated" else "GEO-DISP",
            "archetype_group": group, "snr_tier": snr,
            "claim_type": "NONCOOP_RPO" if claim else "no_notice",
            "claim_consistent": (variant == 1) if claim else None,
            "split": "dev", "options": options if task == "intent" else None,
            "prompt_full": prompt, "prompt_ctx_only": "", "prompt_obs_only": "",
            "prompt_q_only": "", "truth": truth, "ref_from_prompt": deepcopy(truth),
            "prop_tol_mps": 1.0, "dv_sigma_mps": 0.4,
            "noise_sigmas": {}, "simulation": {},
        })
    return result


def gold_predictions(records):
    return {condition: {record["item_id"]: deepcopy(record["truth"]) for record in records}
            for condition in CONDITIONS}


def full_score(records, answers):
    return score(records, {"FULL": answers}, CONFIG)["conditions"]["FULL"]


@pytest.mark.parametrize("task", ["intent", "param", "risk"])
def test_json_schema_answers_with_key_evidence_score_all_variants(task):
    records = family(task=task)
    answers = {
        row["item_id"]: json.loads(json.dumps({
            **row["truth"], "key_evidence": "The displayed observations satisfy the stated rule."
        }))
        for row in records
    }
    result = full_score(records, answers)
    assert result["accuracy"] == 1.0
    assert result["family_exact"]["accuracy"] == 1.0


def test_parameter_detection_and_inversion_have_distinct_denominators():
    records = family(task="param")
    answers = {record["item_id"]: deepcopy(record["truth"]) for record in records}
    answers[records[0]["item_id"]]["total_dv_mps"] = 10.6
    answers[records[1]["item_id"]] = deepcopy(records[3]["truth"])
    answers[records[2]["item_id"]]["direction"] = "T-"
    answers[records[3]["item_id"]] = deepcopy(records[0]["truth"])
    result = full_score(records, answers)
    assert result["param_detection"]["n"] == 4
    assert result["param_detection"]["accuracy"] == 0.5
    assert result["param_detection"]["f1"] == pytest.approx(2 / 3)
    assert {key: result["param_detection"][key] for key in ("tp", "fp", "fn", "tn")} == {
        "tp": 2, "fp": 1, "fn": 1, "tn": 0,
    }
    assert result["param_inversion"]["n"] == 3
    assert result["param_inversion"]["5%"]["accuracy"] == 0.0
    for tolerance in ("15%", "30%", "propagated_gold", "propagated_ref",
                      "propagated_dual", "propagated"):
        assert result["param_inversion"][tolerance]["accuracy"] == pytest.approx(1 / 3)
    assert result["accuracy"] == 0.25


def test_each_relative_tolerance_and_propagated_tolerance_are_independent():
    records = family(task="param")
    answers = gold_predictions(records)["FULL"]
    for record, magnitude in zip(records[:3], [10.4, 11.4, 12.9]):
        answers[record["item_id"]]["total_dv_mps"] = magnitude
    result = full_score(records, answers)
    assert result["param_inversion"]["5%"]["n_correct"] == 1
    assert result["param_inversion"]["15%"]["n_correct"] == 2
    assert result["param_inversion"]["30%"]["n_correct"] == 3
    for key in ("propagated_gold", "propagated_ref", "propagated_dual", "propagated"):
        assert result["param_inversion"][key]["n_correct"] == 1
    assert result["param_detection"]["accuracy"] == 1.0


@pytest.mark.parametrize("predicted_dv, gold_pass, ref_pass", [
    (10.0, True, True),  # Exact noiseless estimator.
    (10.7, True, True),  # Exact prompt-formula solver.
    (9.0, True, False),  # Inclusive lower gold boundary.
    (8.999, False, False),
    (11.7, False, True),  # Inclusive upper prompt-reference boundary.
    (11.701, False, False),
])
def test_dual_anchor_accepts_either_propagated_interval(predicted_dv, gold_pass, ref_pass):
    record = family(task="param")[0]
    record["ref_from_prompt"]["total_dv_mps"] = (
        record["truth"]["total_dv_mps"] + 0.7 * record["prop_tol_mps"])
    answer = {**record["truth"], "total_dv_mps": predicted_dv}
    result = full_score([record], {record["item_id"]: answer})
    inversion = result["param_inversion"]
    assert inversion["n"] == 1
    assert inversion["propagated_gold"]["n_correct"] == int(gold_pass)
    assert inversion["propagated_ref"]["n_correct"] == int(ref_pass)
    assert inversion["propagated_dual"]["n_correct"] == int(gold_pass or ref_pass)
    assert inversion["propagated"] == inversion["propagated_dual"]
    assert result["accuracy"] == float(gold_pass or ref_pass)
    for key, fraction in (("5%", 0.05), ("15%", 0.15), ("30%", 0.30)):
        assert inversion[key]["n_correct"] == int(abs(predicted_dv - 10.0) <= fraction * 10.0)


def test_anchor_metrics_propagate_through_breakdowns_and_paired_bootstrap():
    records = family(task="param")
    predictions = gold_predictions(records)
    for record in records[:3]:
        record["ref_from_prompt"]["total_dv_mps"] = 10.7
        for condition in CONDITIONS:
            predictions[condition][record["item_id"]]["total_dv_mps"] = (
                11.7 if condition == "FULL" else 9.0)
    result = score(records, predictions, CONFIG)
    full = result["conditions"]["FULL"]
    assert full["accuracy"] == full["family_exact"]["accuracy"] == 1
    for dimension in full["breakdown"].values():
        for stratum in dimension.values():
            inversion = stratum["param_inversion"]
            assert inversion["propagated"] == inversion["propagated_dual"]
            if inversion["n"]:
                assert inversion["propagated_gold"]["accuracy"] == 0
                assert inversion["propagated_ref"]["accuracy"] == 1
                assert inversion["propagated_dual"]["accuracy"] == 1
    for comparison in result["paired_differences"].values():
        assert comparison["param_inversion.propagated_gold"]["difference"] == -1
        assert comparison["param_inversion.propagated_ref"]["difference"] == 1
        assert comparison["param_inversion.propagated_dual"]["difference"] == 0
        assert comparison["param_inversion.propagated"] == comparison["param_inversion.propagated_dual"]


@pytest.mark.parametrize("changed_fields", [
    {"first_burn_interval": 2}, {"direction": "T-"},
    {"maneuver_detected": False, "first_burn_interval": None,
     "direction": None, "total_dv_mps": None},
])
def test_prompt_anchor_still_requires_gold_detection_interval_and_direction(changed_fields):
    record = family(task="param")[0]
    record["ref_from_prompt"]["total_dv_mps"] = 10.7
    answer = {**record["ref_from_prompt"], **changed_fields}
    result = full_score([record], {record["item_id"]: answer})
    for key in ("propagated_gold", "propagated_ref", "propagated_dual", "propagated"):
        assert result["param_inversion"][key]["n"] == 1
        assert result["param_inversion"][key]["n_correct"] == 0
    assert result["accuracy"] == 0


@pytest.mark.parametrize("reference", [None, {}, {"total_dv_mps": None},
                                       {"total_dv_mps": True}, {"total_dv_mps": -1},
                                       {"total_dv_mps": float("nan")}])
def test_maneuver_scoring_requires_a_real_stored_prompt_reference(reference):
    record = family(task="param")[0]
    record["ref_from_prompt"] = reference
    with pytest.raises(ValueError, match="requires ref_from_prompt.total_dv_mps"):
        full_score([record], {record["item_id"]: record["truth"]})
    record.pop("ref_from_prompt")
    with pytest.raises(ValueError, match="regenerate legacy records"):
        full_score([record], {record["item_id"]: record["truth"]})


@pytest.mark.parametrize("magnitude", [True, float("nan"), float("inf"), -1, "10", None, 10 ** 1000])
def test_invalid_magnitude_fails_inversion_without_erasing_detection(magnitude):
    record = family(task="param")[0]
    answer = deepcopy(record["truth"])
    answer["total_dv_mps"] = magnitude
    result = full_score([record], {record["item_id"]: answer})
    assert result["param_detection"]["accuracy"] == 1.0
    assert result["param_inversion"]["propagated"]["accuracy"] == 0.0
    assert result["n_valid_responses"] == 0
    assert result["accuracy"] == 0.0


@pytest.mark.parametrize("detected", [1, 0, "true", None, [], {}])
def test_detection_requires_an_actual_boolean(detected):
    records = [family(task="param")[0], family(task="param")[3]]
    answers = gold_predictions(records)["FULL"]
    for answer in answers.values():
        answer["maneuver_detected"] = detected
    result = full_score(records, answers)
    assert result["param_detection"]["accuracy"] == 0
    assert result["param_detection"]["f1"] == 0
    assert result["param_detection"]["fn"] == 1
    assert result["param_detection"]["fp"] == 1


@pytest.mark.parametrize("interval", [True, 1.0, 0, "1", None])
def test_inversion_requires_correct_integer_interval(interval):
    record = family(task="param")[0]
    answer = deepcopy(record["truth"])
    answer["first_burn_interval"] = interval
    result = full_score([record], {record["item_id"]: answer})
    assert result["param_inversion"]["30%"]["accuracy"] == 0


def test_no_maneuvers_are_scored_for_detection_only_and_require_null_fields():
    record = family(task="param")[3]
    valid = full_score([record], {record["item_id"]: record["truth"]})
    assert valid["accuracy"] == 1.0
    assert valid["param_detection"]["accuracy"] == 1.0
    assert valid["param_detection"]["f1"] == 0.0
    assert valid["param_inversion"]["n"] == 0
    for key in ("propagated_gold", "propagated_ref", "propagated_dual", "propagated"):
        assert valid["param_inversion"][key]["n"] == 0
        assert valid["param_inversion"][key]["accuracy"] is None
    invalid = full_score([record], {record["item_id"]: {"maneuver_detected": False}})
    assert invalid["param_detection"]["accuracy"] == 1.0
    assert invalid["accuracy"] == 0.0


def test_missing_and_malformed_responses_remain_in_every_denominator():
    records = family()
    answers = {records[0]["item_id"]: deepcopy(records[0]["truth"]),
               records[1]["item_id"]: "B", records[2]["item_id"]: None,
               "not-an-item": {"letter": "A"}}
    result = full_score(records, answers)
    assert result["n"] == 4
    assert result["accuracy"] == 0.25
    assert result["n_missing_predictions"] == 1
    assert result["n_unknown_predictions"] == 1
    assert result["family_exact"]["accuracy"] == 0
    assert result["param_detection"]["accuracy"] is None


def test_intent_label_letter_acceptance_and_conflict_rejection():
    records = family()
    answers = {
        records[0]["item_id"]: {"label": records[0]["truth"]["label"]},
        records[1]["item_id"]: {"letter": records[1]["truth"]["letter"]},
        records[2]["item_id"]: {"label": "NO_MANEUVER", "letter": "A"},
        records[3]["item_id"]: {"letter": []},
    }
    result = full_score(records, answers)
    assert result["accuracy"] == 0.5
    assert result["n_valid_responses"] == 2


def test_risk_is_exact_classification():
    records = family(task="risk")
    answers = {
        records[0]["item_id"]: {"risk": "HIGH"},
        records[1]["item_id"]: {"risk": "LOW"},
        records[2]["item_id"]: {"risk": "low"},
        records[3]["item_id"]: {"label": "LOW"},
    }
    result = full_score(records, answers)
    assert result["accuracy"] == 0.25
    assert result["n_valid_responses"] == 2


def test_family_exact_counts_task_quartets_and_incomplete_groups():
    records = family(task="intent") + family(task="param")
    records += family("DEV-002", task="intent")[:3]
    answers = gold_predictions(records)["FULL"]
    answers.pop(records[0]["item_id"])
    result = full_score(records, answers)
    assert result["family_exact"]["n"] == 2
    assert result["family_exact"]["n_correct"] == 1
    assert result["family_exact"]["incomplete_groups"] == 1
    assert result["family_exact"]["accuracy"] == 0.5


def test_every_contrastive_pair_is_counted_including_six_control_pairs():
    records = family() + family("DEV-002", group="physical_control")
    answers = gold_predictions(records)["FULL"]
    answers.pop(records[1]["item_id"])
    result = full_score(records, answers)
    pairs = result["contrastive_pair_exact"]
    # Integrated pairs: (v1,v3) same C; (v2,v4) same C; (v1,v2) same P.
    # The physical control quartet adds C(4,2)=6 same-C/different-P pairs.
    assert pairs["n"] == 9
    assert pairs["n_correct"] == 7
    assert pairs["same_C_diff_P"]["n"] == 8
    assert pairs["same_C_diff_P"]["n_correct"] == 7
    assert pairs["same_P_diff_C"]["n"] == 1
    assert pairs["same_P_diff_C"]["n_correct"] == 0


def test_all_required_dimensional_breakdowns_preserve_counts():
    records = family(snr="high") + family("DEV-002", task="risk", snr="medium")
    records += family("DEV-003", group="physical_control", claim=False, snr="low")
    answers = gold_predictions(records)["FULL"]
    for record in records[:8]:
        if record["claim_consistent"] is False:
            answers.pop(record["item_id"])
    result = full_score(records, answers)
    groups = result["breakdown"]["archetype_group"]
    assert groups["integrated"]["n"] == 8
    assert groups["integrated"]["accuracy"] == 0.25
    assert groups["physical_control"]["n"] == 4
    assert groups["physical_control"]["accuracy"] == 1.0
    claims = result["breakdown"]["claim_consistent"]
    assert claims["true"]["n"] == 2 and claims["true"]["accuracy"] == 1
    assert claims["false"]["n"] == 6 and claims["false"]["accuracy"] == 0
    assert claims["no_notice"]["n"] == 4 and claims["no_notice"]["accuracy"] == 1
    assert set(result["breakdown"]["task"]) == {"intent", "risk"}
    assert set(result["breakdown"]["archetype"]) == {"GEO-PROX", "GEO-DISP"}
    assert set(result["breakdown"]["snr_tier"]) == {"high", "medium", "low"}
    for dimension in result["breakdown"].values():
        assert sum(stratum["n"] for stratum in dimension.values()) == len(records)


def test_paired_bootstrap_is_clustered_joint_and_item_weighted():
    # Family A contributes eight items; B contributes four. Per-family score
    # differences are +1 and -1, respectively. The correct item-weighted point
    # difference is +1/3; averaging the family differences would give zero.
    records = family("DEV-A") + family("DEV-A", task="risk") + family("DEV-B")
    predictions = gold_predictions(records)
    for record in records:
        if record["family_id"] == "DEV-A":
            for condition in CONDITIONS[1:]:
                predictions[condition].pop(record["item_id"])
        else:
            predictions["FULL"].pop(record["item_id"])
    config = {**CONFIG, "bootstrap_replicates": 2000}
    result = score(records, predictions, config)
    rng = np.random.default_rng(config["bootstrap_seed"])
    samples = rng.integers(2, size=(2000, 2))
    expected = []
    for sample in samples:
        a = int(np.sum(sample == 0))
        b = int(np.sum(sample == 1))
        expected.append((8 * a - 4 * b) / (8 * a + 4 * b))
    low, high = np.quantile(expected, [0.025, 0.975])
    for condition in CONDITIONS[1:]:
        ci = result["paired_differences"][f"FULL-{condition}"]["accuracy"]
        assert ci["difference"] == pytest.approx(1 / 3)
        assert ci["ci_low"] == low and ci["ci_high"] == high
        assert ci["replicates"] == ci["valid_replicates"] == 2000
        assert ci["n_families"] == 2
    assert result["paired_differences"]["FULL-CTX_ONLY"] == result["paired_differences"]["FULL-OBS_ONLY"]
    assert result["paired_differences"]["FULL-CTX_ONLY"] == result["paired_differences"]["FULL-Q_ONLY"]


def test_paired_bootstrap_recomputes_f1_and_zero_difference_has_zero_ci():
    records = family(task="param") + family("DEV-002", task="param")
    predictions = gold_predictions(records)
    # Identical conditions with heterogeneous family performance must have a
    # point-mass zero difference. Independent condition resampling fails this.
    for condition in CONDITIONS:
        for record in records[4:]:
            predictions[condition].pop(record["item_id"])
    result = score(records, predictions, CONFIG)
    for comparison in result["paired_differences"].values():
        for key in ("accuracy", "family_exact", "contrastive_pair_exact", "param_detection.f1",
                    "param_detection.accuracy", "param_inversion.propagated_gold",
                    "param_inversion.propagated_ref", "param_inversion.propagated_dual",
                    "param_inversion.propagated"):
            assert comparison[key]["difference"] == 0
            assert comparison[key]["ci_low"] == comparison[key]["ci_high"] == 0
        assert comparison["breakdown"]["archetype_group"]["integrated"]["accuracy"]["ci_high"] == 0


def test_serialization_and_input_order_are_deterministic_and_finite():
    records = family()
    predictions = gold_predictions(records)
    first = score(records, predictions, CONFIG)
    second = score(list(reversed(records)), dict(reversed(list(predictions.items()))), CONFIG)
    assert report_json(first) == report_json(second)
    decoded = json.loads(report_json(first), parse_constant=lambda text: pytest.fail(text))
    assert decoded["n_items"] == 4
    with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temporary:
        destination = Path(temporary) / "score.json"
        write_report(first, destination)
        assert destination.read_bytes() == report_json(first).encode("utf-8")


def test_rejects_duplicate_items_and_empty_benchmarks():
    record = family()[0]
    with pytest.raises(ValueError, match="Duplicate"):
        score([record, record], {}, CONFIG)
    with pytest.raises(ValueError, match="empty"):
        score([], {}, CONFIG)


def test_default_config_requests_all_required_2000_replicates():
    records = family()
    result = score(records, gold_predictions(records))
    assert result["bootstrap"]["replicates"] == 2000
    assert result["bootstrap"]["confidence"] == 0.95
    assert set(result["conditions"]["FULL"]["param_inversion"]) == {
        "5%", "15%", "30%", "propagated_gold", "propagated_ref",
        "propagated_dual", "propagated", "n", "denominator",
    }
