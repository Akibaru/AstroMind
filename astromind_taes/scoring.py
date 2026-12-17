"""Offline answer scoring with paired, family-clustered uncertainty estimates.

Every item in the released records is in the scoring denominator; a missing
prediction is never silently dropped. Parameter detection is evaluated from its
boolean field independently of inversion, whose denominator contains only true
maneuvers. Family exactness is evaluated separately for each task. Its eligible
groups contain all four variants (partial groups are reported explicitly).
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import json
import math
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import yaml


CONDITIONS = ("FULL", "CTX_ONLY", "OBS_ONLY", "Q_ONLY")
PROPAGATED_METRICS = (
    "propagated_gold", "propagated_ref", "propagated_dual", "propagated",
)
BREAKDOWN_DIMENSIONS = (
    "archetype_group", "task", "archetype", "snr_tier", "claim_consistent"
)


def _configuration(config: Mapping[str, Any] | None) -> dict[str, Any]:
    if config is None:
        path = Path(__file__).parent / "config" / "defaults.yaml"
        config = yaml.safe_load(path.read_text(encoding="utf-8"))
    settings = dict(config.get("scoring", config))
    required = (
        "bootstrap_replicates", "bootstrap_seed", "bootstrap_confidence",
        "inversion_relative_tolerances",
    )
    missing = [key for key in required if key not in settings]
    if missing:
        raise ValueError(f"Missing scorer configuration: {', '.join(missing)}")
    if (type(settings["bootstrap_replicates"]) is not int
            or settings["bootstrap_replicates"] <= 0):
        raise ValueError("bootstrap_replicates must be a positive integer")
    if not 0 < settings["bootstrap_confidence"] < 1:
        raise ValueError("bootstrap_confidence must lie strictly between zero and one")
    tolerances = settings["inversion_relative_tolerances"]
    if not tolerances or any(not _finite_number(x) or x <= 0 for x in tolerances):
        raise ValueError("inversion_relative_tolerances must be finite and positive")
    return settings


def _finite_number(value: Any) -> bool:
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _ratio(numerator: float, denominator: float) -> float | None:
    return float(numerator / denominator) if denominator else None


def _rate(values: Sequence[bool]) -> dict[str, Any]:
    return {"n": len(values), "n_correct": sum(values),
            "accuracy": _ratio(sum(values), len(values))}


def _tolerance_key(fraction: float) -> str:
    return f"{fraction * 100:g}%"


def _variant(record: Mapping[str, Any]) -> int:
    value = record["variant"]
    if isinstance(value, str):
        value = value.removeprefix("v")
    return int(value)


def _claim_stratum(record: Mapping[str, Any]) -> str:
    value = record.get("claim_consistent")
    if value is None:
        return "no_notice"
    if type(value) is not bool:
        raise ValueError("claim_consistent must be a boolean or null")
    return "true" if value else "false"


def _stratum(record: Mapping[str, Any], dimension: str) -> str:
    if dimension == "claim_consistent":
        return _claim_stratum(record)
    return str(record[dimension])


@dataclass(frozen=True)
class _Evaluation:
    record: Mapping[str, Any]
    correct: bool
    response_valid: bool
    detection_correct: bool | None
    detection_prediction: bool | None
    inversion: Mapping[str, bool]


def _evaluate(record: Mapping[str, Any], answer: Any,
              tolerances: Sequence[float]) -> _Evaluation:
    truth = record["truth"]
    task = record["task"]
    answer = answer if isinstance(answer, Mapping) else {}
    detection_correct = None
    detection_prediction = None
    inversion: dict[str, bool] = {}
    if task == "intent":
        options = record["options"]
        present = "label" in answer or "letter" in answer
        label_valid = "label" not in answer or (
            isinstance(answer["label"], str) and answer["label"] in options.values()
        )
        letter_valid = "letter" not in answer or (
            isinstance(answer["letter"], str) and answer["letter"] in options
        )
        consistent = ("label" not in answer or "letter" not in answer
                      or (letter_valid and options[answer["letter"]] == answer["label"]))
        valid = bool(present and label_valid and letter_valid and consistent)
        label = answer.get("label", options.get(answer.get("letter"))) if valid else None
        correct = valid and label == truth["label"]
    elif task == "risk":
        valid = isinstance(answer.get("risk"), str) and answer["risk"] in (
            "LOW", "MEDIUM", "HIGH"
        )
        correct = valid and answer["risk"] == truth["risk"]
    elif task == "param":
        detected = answer.get("maneuver_detected")
        detection_valid = type(detected) is bool
        detection_correct = detection_valid and detected == truth["maneuver_detected"]
        # Invalid/missing detection counts as an error for both accuracy and F1.
        # Its confusion-matrix assignment is the opposite of the gold class.
        detection_prediction = detected if detection_valid else not truth["maneuver_detected"]
        if detected is True:
            valid = (type(answer.get("first_burn_interval")) is int
                     and answer["first_burn_interval"] >= 1
                     and answer.get("direction") in ("T+", "T-", "N+", "N-")
                     and _finite_number(answer.get("total_dv_mps"))
                     and answer["total_dv_mps"] >= 0)
        elif detected is False:
            valid = all(key in answer and answer[key] is None for key in (
                "first_burn_interval", "direction", "total_dv_mps"
            ))
        else:
            valid = False
        if truth["maneuver_detected"]:
            jointly_correct = (valid and detected is True
                               and answer["first_burn_interval"] == truth["first_burn_interval"]
                               and answer["direction"] == truth["direction"])
            error_gold_mps = (abs(answer["total_dv_mps"] - truth["total_dv_mps"])
                              if jointly_correct else math.inf)
            error_ref_mps = (abs(answer["total_dv_mps"]
                                 - record["ref_from_prompt"]["total_dv_mps"])
                             if jointly_correct else math.inf)
            inversion = {
                _tolerance_key(fraction): bool(jointly_correct and error_gold_mps <=
                                               fraction * abs(truth["total_dv_mps"]))
                for fraction in tolerances
            }
            inversion["propagated_gold"] = bool(
                jointly_correct and error_gold_mps <= record["prop_tol_mps"])
            inversion["propagated_ref"] = bool(
                jointly_correct and error_ref_mps <= record["prop_tol_mps"])
            inversion["propagated_dual"] = (
                inversion["propagated_gold"] or inversion["propagated_ref"])
            inversion["propagated"] = inversion["propagated_dual"]
            correct = inversion["propagated"]
        else:
            correct = bool(valid and detection_correct)
    else:
        raise ValueError(f"Unknown task: {task!r}")
    return _Evaluation(record, bool(correct), bool(valid), detection_correct,
                       detection_prediction, inversion)


def _family_groups(evaluations: Sequence[_Evaluation]) -> list[list[_Evaluation]]:
    groups: dict[tuple[str, str], list[_Evaluation]] = defaultdict(list)
    for item in evaluations:
        groups[(item.record["family_id"], item.record["task"])].append(item)
    return [groups[key] for key in sorted(groups)]


def _complete(group: Sequence[_Evaluation]) -> bool:
    return len(group) == 4 and {_variant(item.record) for item in group} == {1, 2, 3, 4}


def _contrastive_pairs(evaluations: Sequence[_Evaluation]):
    # Deliberately derive equality from the released prompt bytes, not archetype
    # names or a manually enumerated subset of the eligible variant pairs.
    from .render import parse_blocks
    for group in _family_groups(evaluations):
        blocks = [parse_blocks(item.record["prompt_full"]) for item in group]
        for left in range(len(group)):
            for right in range(left + 1, len(group)):
                same_context = blocks[left]["CONTEXT"] == blocks[right]["CONTEXT"]
                same_physics = blocks[left]["TRACKING DATA"] == blocks[right]["TRACKING DATA"]
                if same_context and not same_physics:
                    yield "same_C_diff_P", group[left], group[right]
                elif same_physics and not same_context:
                    yield "same_P_diff_C", group[left], group[right]


def _confusion(evaluations: Sequence[_Evaluation]) -> dict[str, int]:
    counts = {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
    for item in evaluations:
        if item.record["task"] != "param":
            continue
        expected = item.record["truth"]["maneuver_detected"]
        predicted = item.detection_prediction
        key = ("tp" if predicted else "fn") if expected else ("fp" if predicted else "tn")
        counts[key] += 1
    return counts


def _summary(evaluations: Sequence[_Evaluation], tolerances: Sequence[float]) -> dict[str, Any]:
    parameters = [item for item in evaluations if item.record["task"] == "param"]
    maneuvered = [item for item in parameters if item.record["truth"]["maneuver_detected"]]
    confusion = _confusion(parameters)
    detection = _rate([bool(item.detection_correct) for item in parameters])
    detection.update(confusion)
    f1_denominator = 2 * confusion["tp"] + confusion["fp"] + confusion["fn"]
    detection["f1"] = (float(2 * confusion["tp"] / f1_denominator) if f1_denominator
                       else (0.0 if parameters else None))
    detection["positive_class"] = "maneuver_detected=True"
    keys = [_tolerance_key(value) for value in tolerances] + list(PROPAGATED_METRICS)
    inversion = {key: _rate([item.inversion[key] for item in maneuvered]) for key in keys}
    inversion["n"] = len(maneuvered)
    inversion["denominator"] = "gold maneuver_detected == True"
    groups = _family_groups(evaluations)
    complete = [group for group in groups if _complete(group)]
    family_exact = _rate([all(item.correct for item in group) for group in complete])
    family_exact["incomplete_groups"] = len(groups) - len(complete)
    family_exact["unit"] = "family_id × task (all four variants)"
    pairs = list(_contrastive_pairs(evaluations))
    contrastive = _rate([left.correct and right.correct for _, left, right in pairs])
    for kind in ("same_C_diff_P", "same_P_diff_C"):
        contrastive[kind] = _rate([left.correct and right.correct
                                  for pair_kind, left, right in pairs if pair_kind == kind])
    return {
        **_rate([item.correct for item in evaluations]),
        "n_valid_responses": sum(item.response_valid for item in evaluations),
        "param_detection": detection,
        "param_inversion": inversion,
        "family_exact": family_exact,
        "contrastive_pair_exact": contrastive,
    }


@dataclass
class _Metric:
    numerator: np.ndarray
    denominator: np.ndarray
    support: np.ndarray
    zero_division: bool = False


def _metric_vectors(evaluations: Sequence[_Evaluation], family_index: Mapping[str, int],
                    tolerances: Sequence[float]) -> dict[str, _Metric]:
    count = len(family_index)
    names = ["accuracy", "intent_accuracy", "risk_accuracy", "param_accuracy",
             "param_detection.accuracy", "param_detection.f1", "family_exact",
             "contrastive_pair_exact", "contrastive_pair_exact.same_C_diff_P",
             "contrastive_pair_exact.same_P_diff_C"]
    names += [f"param_inversion.{key}" for key in
              [_tolerance_key(value) for value in tolerances] + list(PROPAGATED_METRICS)]
    result = {name: _Metric(np.zeros(count), np.zeros(count), np.zeros(count),
                           zero_division=name == "param_detection.f1") for name in names}

    def add(name: str, family: str, numerator: float, denominator: float = 1):
        index = family_index[family]
        result[name].numerator[index] += numerator
        result[name].denominator[index] += denominator
        result[name].support[index] += 1

    for item in evaluations:
        family = item.record["family_id"]
        task = item.record["task"]
        add("accuracy", family, item.correct)
        add(f"{task}_accuracy", family, item.correct)
        if task == "param":
            add("param_detection.accuracy", family, item.detection_correct)
            gold = item.record["truth"]["maneuver_detected"]
            predicted = item.detection_prediction
            tp = bool(gold and predicted)
            mistake = gold != predicted
            add("param_detection.f1", family, 2 * tp, 2 * tp + mistake)
            for key, correct in item.inversion.items():
                add(f"param_inversion.{key}", family, correct)
    for group in _family_groups(evaluations):
        if _complete(group):
            add("family_exact", group[0].record["family_id"], all(item.correct for item in group))
    for kind, left, right in _contrastive_pairs(evaluations):
        correct = left.correct and right.correct
        add("contrastive_pair_exact", left.record["family_id"], correct)
        add(f"contrastive_pair_exact.{kind}", left.record["family_id"], correct)
    return result


def _bootstrap_counts(n_families: int, replicates: int, seed: int) -> np.ndarray:
    """One draw of family multiplicities reused across conditions and metrics."""
    rng = np.random.default_rng(seed)
    sampled = rng.integers(n_families, size=(replicates, n_families))
    counts = np.zeros((replicates, n_families), dtype=np.int64)
    for replicate, indices in enumerate(sampled):
        counts[replicate] = np.bincount(indices, minlength=n_families)
    return counts


def _paired_ci(full: Mapping[str, _Metric], ablated: Mapping[str, _Metric],
               counts: np.ndarray, confidence: float) -> dict[str, Any]:
    result: dict[str, Any] = {}
    tail = (1.0 - confidence) / 2.0
    for name in full:
        left, right = full[name], ablated[name]
        support = left.support.sum()
        if not support:
            result[name] = {"difference": None, "ci_low": None, "ci_high": None,
                            "replicates": len(counts), "valid_replicates": 0, "n_families": 0}
            continue

        def estimates(metric: _Metric):
            numerator = counts @ metric.numerator
            denominator = counts @ metric.denominator
            fill = 0.0 if metric.zero_division else np.nan
            values = np.divide(numerator, denominator, out=np.full(len(counts), fill),
                               where=denominator != 0)
            values[counts @ metric.support == 0] = np.nan
            point = (_ratio(metric.numerator.sum(), metric.denominator.sum())
                     if metric.denominator.sum() else 0.0)
            return float(point), values

        left_point, left_values = estimates(left)
        right_point, right_values = estimates(right)
        differences = left_values - right_values
        differences = differences[np.isfinite(differences)]
        low, high = (np.quantile(differences, [tail, 1 - tail]).tolist()
                     if len(differences) else (None, None))
        result[name] = {
            "difference": left_point - right_point,
            "ci_low": low, "ci_high": high,
            "replicates": len(counts), "valid_replicates": len(differences),
            "n_families": int(np.count_nonzero(left.support)),
        }
    return result


def score(records: Sequence[Mapping[str, Any]],
          predictions: Mapping[str, Mapping[str, Any]],
          config: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Score all four conditions, retaining missing predictions as errors.

    ``predictions[condition][item_id]`` is a decoded answer dictionary. Intent
    accepts ``label`` or ``letter``; if both are supplied they must agree. Risk
    uses ``risk``. Parameters use the four fields in the released question.
    Invalid parameter magnitudes do not erase an otherwise valid detection
    decision, but always fail inversion and the overall item score.
    Relative tolerances are gold-anchored. Propagated tolerances report gold,
    stored prompt-reference, and either-anchor success separately; the latter
    is also the ``propagated`` alias used for overall parameter correctness.

    Bootstrap resamples whole family IDs jointly for every condition, then
    recomputes each statistic from all their items (not an unweighted mean of
    family accuracies). The same draws serve every difference and breakdown.
    """
    settings = _configuration(config)
    records = sorted(records, key=lambda record: record["item_id"])
    item_ids = [record["item_id"] for record in records]
    if len(set(item_ids)) != len(item_ids):
        raise ValueError("Duplicate item_id in scoring records")
    if not records:
        raise ValueError("Cannot score an empty benchmark")
    for record in records:
        if _variant(record) not in {1, 2, 3, 4}:
            raise ValueError("variant must be one of 1, 2, 3, 4")
        if record["task"] == "param" and record["truth"]["maneuver_detected"]:
            reference = record.get("ref_from_prompt")
            if (not isinstance(reference, Mapping)
                    or not _finite_number(reference.get("total_dv_mps"))
                    or reference["total_dv_mps"] < 0):
                raise ValueError(
                    "PARAM maneuver scoring requires ref_from_prompt.total_dv_mps; "
                    "regenerate legacy records to store the prompt-only reference")
    tolerances = settings["inversion_relative_tolerances"]
    families = sorted({record["family_id"] for record in records})
    family_index = {family: index for index, family in enumerate(families)}
    counts = _bootstrap_counts(len(families), settings["bootstrap_replicates"],
                               settings["bootstrap_seed"])
    evaluated = {}
    condition_reports = {}
    vectors: dict[str, dict[str, Any]] = {}
    for condition in CONDITIONS:
        answers = predictions.get(condition, {})
        if not isinstance(answers, Mapping):
            answers = {}
        evaluations = [_evaluate(record, answers.get(record["item_id"]), tolerances)
                       for record in records]
        evaluated[condition] = evaluations
        report = _summary(evaluations, tolerances)
        report["breakdown"] = {}
        vectors[condition] = {"overall": _metric_vectors(evaluations, family_index, tolerances),
                              "breakdown": {}}
        for dimension in BREAKDOWN_DIMENSIONS:
            strata = sorted({_stratum(record, dimension) for record in records})
            report["breakdown"][dimension] = {}
            vectors[condition]["breakdown"][dimension] = {}
            for stratum in strata:
                subset = [item for item in evaluations if _stratum(item.record, dimension) == stratum]
                report["breakdown"][dimension][stratum] = _summary(subset, tolerances)
                vectors[condition]["breakdown"][dimension][stratum] = _metric_vectors(
                    subset, family_index, tolerances)
        unknown_ids = sorted(set(answers) - set(item_ids))
        report["n_unknown_predictions"] = len(unknown_ids)
        report["n_missing_predictions"] = sum(item_id not in answers for item_id in item_ids)
        condition_reports[condition] = report
    paired = {}
    for condition in CONDITIONS[1:]:
        comparison = _paired_ci(vectors["FULL"]["overall"], vectors[condition]["overall"],
                                 counts, settings["bootstrap_confidence"])
        comparison["breakdown"] = {}
        for dimension in BREAKDOWN_DIMENSIONS:
            comparison["breakdown"][dimension] = {}
            for stratum, full in vectors["FULL"]["breakdown"][dimension].items():
                ablated = vectors[condition]["breakdown"][dimension][stratum]
                comparison["breakdown"][dimension][stratum] = _paired_ci(
                    full, ablated, counts, settings["bootstrap_confidence"])
        paired[f"FULL-{condition}"] = comparison
    return {
        "n_items": len(records), "n_families": len(families),
        "conditions": condition_reports,
        "paired_differences": paired,
        "bootstrap": {
            "method": "paired family-cluster percentile bootstrap",
            "replicates": settings["bootstrap_replicates"],
            "seed": settings["bootstrap_seed"],
            "confidence": settings["bootstrap_confidence"],
            "weighting": "item-weighted metrics recomputed after whole-family resampling",
        },
        "policies": {
            "missing_or_invalid": "wrong; all released items retained in denominators",
            "param_detection": "boolean field scored independently; invalid detection assigned the wrong class",
            "param_inversion": "gold maneuvers only; detection, interval, direction and magnitude must all match",
            "param_inversion_anchors": "relative tolerances use gold; propagated_gold/ref use their respective anchors; propagated_dual accepts either and propagated aliases propagated_dual",
            "family_exact": "all four variants correct within family_id × task; incomplete groups reported separately",
            "contrastive_pair_exact": "every unordered same-C/different-P or same-P/different-C pair within family_id × task",
            "empty_strata": "null metrics and confidence intervals; never NaN",
        },
    }


def report_json(report: Mapping[str, Any]) -> str:
    """Stable UTF-8-compatible JSON; rejects NaN and infinities."""
    return json.dumps(report, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def write_report(report: Mapping[str, Any], path: str | Path) -> None:
    Path(path).write_text(report_json(report), encoding="utf-8", newline="\n")
