"""Offline release gates and family-grouped shortcut diagnostics.

All release predicates operate on rendered observations or explicitly recorded
uncertainties.  In particular the oracle receives the prompt and nothing else.
The Q-only permutation test refits the classifier after every family-vector
swap; label-independent TF-IDF matrices are reused, never the fitted labels.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from copy import deepcopy
from functools import lru_cache
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import re
import tempfile
from typing import Any

import numpy as np
from scipy.stats import chi2_contingency, chisquare
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.feature_extraction import DictVectorizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
import yaml

from .schemas import ARCHETYPES, INTEGRATED, LABELS, TASKS

ROOT = Path(__file__).resolve().parent
CHANNELS = ("a_km", "e", "i_deg", "lon_degE", "drift_deg_per_day",
            "RAAN_deg", "phase_deg", "period_min", "pinch_offset_min", "plane_diff_deg")
SHARED_CONTEXT = {
    "GEO-PROX": ((1, 3), (2, 4)), "LEO-PHASE": ((1, 3), (2, 4)),
    "LEO-CAM": ((1, 2), (1, 3)), "LEO-PLANE": ((1, 4), (2, 3)),
    "FRAG-CAT": ((1, 3), (2, 4)), "GEO-DISP": ((1, 2), (1, 3), (1, 4)),
    "LEO-ALT": ((1, 2), (1, 3), (1, 4)),
}
SHARED_TRACKING = {"GEO-PROX": ((1, 2),), "LEO-PHASE": ((1, 2),),
                   "LEO-CAM": ((1, 4),), "LEO-PLANE": ((1, 2),),
                   "FRAG-CAT": ((1, 2),), "GEO-DISP": (), "LEO-ALT": ()}


@lru_cache(maxsize=1)
def _config() -> dict:
    return yaml.safe_load((ROOT / "config" / "defaults.yaml").read_text(encoding="utf-8"))


def _result(errors: list, **details) -> dict:
    return {"passed": not errors, "details": {**details, "errors": errors}}


def _blocks(record: dict, condition: str = "full") -> dict:
    from .render import parse_blocks
    return parse_blocks(record[f"prompt_{condition}"])


def _families(records: list[dict]) -> dict:
    groups = defaultdict(list)
    for row in records:
        groups[row["family_id"]].append(row)
    return dict(groups)


def _target(row: dict, letters: bool = False) -> str:
    return str(row["truth"]["risk"] if row["task"] == "risk" else
               row["truth"]["letter" if letters else "label"])


def gate_g1(records: list[dict]) -> dict:
    """Recover every answer from FULL, and require the complete task grid."""
    from .oracle import solve
    from .render import risk_rule
    errors = []
    omissions = 0
    checked = Counter()
    oracle_max_tol_fraction = float(_config()["noise"]["oracle_max_tol_fraction"])
    max_oracle_tol_fraction = 0.0
    if not 0 < oracle_max_tol_fraction <= 1:
        errors.append("oracle_max_tol_fraction must lie in (0, 1]")
    families = _families(records)
    if not families:
        errors.append("empty release")
    for family_id, rows in families.items():
        archetype = rows[0]["archetype"]
        actual = Counter((r["task"], r["variant"]) for r in rows)
        expected = {(task, variant) for task in TASKS[archetype] for variant in range(1, 5)}
        missing = expected - set(actual)
        omissions += sum(task == "param" for task, _ in missing)
        if missing or any(n != 1 for n in actual.values()) or set(actual) - expected:
            errors.append(f"{family_id}: incomplete/duplicated task grid {sorted(missing)}")
    for row in records:
        task = row["task"]
        try:
            answer = solve(row["prompt_full"])
            if row.get("ref_from_prompt") != answer:
                errors.append(f"{row['item_id']}: ref_from_prompt differs from fresh prompt-only oracle")
            truth = row["truth"]
            if task == "param":
                keys = ("maneuver_detected", "first_burn_interval", "direction")
                okay = all(answer.get(k) == truth.get(k) for k in keys)
                if truth["maneuver_detected"]:
                    sigma = float(row["dv_sigma_mps"])
                    tol = float(row["prop_tol_mps"])
                    expected_tol = max(_config()["noise"]["relative_tolerance_floor"] * abs(truth["total_dv_mps"]),
                                       _config()["noise"]["propagated_sigma_multiplier"] * sigma,
                                       _config()["noise"]["quantization_floor_mps"])
                    okay &= math.isfinite(sigma) and sigma > 0 and math.isfinite(tol)
                    okay &= math.isclose(tol, expected_tol)
                    okay &= answer.get("total_dv_mps") is not None
                    if answer.get("total_dv_mps") is not None:
                        error_mps = abs(float(answer["total_dv_mps"]) - truth["total_dv_mps"])
                        okay &= error_mps <= oracle_max_tol_fraction * tol
                        if math.isfinite(tol) and tol > 0:
                            max_oracle_tol_fraction = max(max_oracle_tol_fraction, error_mps / tol)
                else:
                    okay &= all(truth.get(k) is None and answer.get(k) is None
                                for k in ("first_burn_interval", "direction", "total_dv_mps"))
            elif task == "intent":
                okay = all(answer.get(k) == truth.get(k) for k in ("label", "letter"))
            else:
                okay = answer.get("risk") == truth.get("risk")
                question = _blocks(row).get("QUESTION", "")
                okay &= risk_rule(row["archetype"]) in question
                okay &= "claim_consistent" not in question
            if not okay:
                errors.append(f"{row['item_id']}: oracle mismatch: {answer!r} versus {truth!r}")
            checked[task] += 1
        except Exception as exc:
            errors.append(f"{row.get('item_id')}: {type(exc).__name__}: {exc}")
    return _result(errors, checked=dict(checked), param_omissions=omissions,
                   oracle_max_tol_fraction=oracle_max_tol_fraction,
                   max_oracle_tol_fraction=max_oracle_tol_fraction)


def gate_g2(records: list[dict]) -> dict:
    from .render import BLOCK_ORDER, ablate, parse_blocks
    errors = []
    for family_id, rows in _families(records).items():
        archetype = rows[0]["archetype"]
        by_task = defaultdict(dict)
        for row in rows:
            by_task[row["task"]][row["variant"]] = row
            full_blocks = _blocks(row)
            for condition in ("FULL", "CTX_ONLY", "OBS_ONLY", "Q_ONLY"):
                prompt = row[f"prompt_{condition.lower()}"]
                headers = re.findall(r"(?m)^\[(TASK|CONTEXT|TRACKING DATA|QUESTION)\]$", prompt)
                if tuple(headers) != BLOCK_ORDER:
                    errors.append(f"{row['item_id']}: {condition} requires all four headers in fixed order")
                blocks = parse_blocks(prompt)
                withheld = ({"TRACKING DATA"} if condition == "CTX_ONLY" else
                            {"CONTEXT"} if condition == "OBS_ONLY" else
                            {"CONTEXT", "TRACKING DATA"} if condition == "Q_ONLY" else set())
                for block in BLOCK_ORDER:
                    expected = "[NOT PROVIDED]" if block in withheld else full_blocks.get(block)
                    if blocks.get(block) != expected:
                        errors.append(f"{row['item_id']}: {condition} {block} is not its exact expected body")
            for condition in ("CTX_ONLY", "OBS_ONLY", "Q_ONLY"):
                try:
                    if row[f"prompt_{condition.lower()}"] != ablate(row["prompt_full"], condition):
                        errors.append(f"{row['item_id']}: {condition} is not an exact block ablation")
                except Exception as exc:
                    errors.append(f"{row['item_id']}: malformed ablation: {exc}")
        for task, variants in by_task.items():
            if set(variants) != {1, 2, 3, 4}:
                errors.append(f"{family_id}/{task}: missing variants")
                continue
            for block, pairs in (("CONTEXT", SHARED_CONTEXT[archetype]),
                                 ("TRACKING DATA", SHARED_TRACKING[archetype])):
                for left, right in pairs:
                    if _blocks(variants[left]).get(block) != _blocks(variants[right]).get(block):
                        errors.append(f"{family_id}/{task}: {block} differs for v{left}/v{right}")
            if task == "intent":
                order = list(variants[1]["options"].items())
                if any(list(r["options"].items()) != order for r in variants.values()):
                    errors.append(f"{family_id}: option order differs")
        # Physics and hard/soft context are task-independent observations.
        for variant in range(1, 5):
            siblings = [r for r in rows if r["variant"] == variant]
            for block in ("CONTEXT", "TRACKING DATA"):
                if len({_blocks(r).get(block) for r in siblings}) > 1:
                    errors.append(f"{family_id}/v{variant}: {block} changes across tasks")
    return _result(errors, families=len(_families(records)))


def blind_bound(records: list[dict], condition: str) -> dict:
    """Exact within-family Bayes bound for an otherwise omniscient blind reader.

    Families are allowed to be recognized. Identical visible blocks with
    contradictory answers are the only restriction, making this an upper bound.
    """
    block = "CONTEXT" if condition.upper() == "CTX_ONLY" else "TRACKING DATA"
    possible, correct, total = [], 0, 0
    for rows in _families(records).values():
        groups = defaultdict(list)
        for row in rows:
            groups[_blocks(row).get(block, "")].append(_target(row))
        possible.append(all(len(set(labels)) == 1 for labels in groups.values()))
        correct += sum(max(Counter(labels).values()) for labels in groups.values())
        total += len(rows)
    return {"accuracy_upper_bound": correct / total if total else 0.0,
            "family_exact_feasibility": float(np.mean(possible)) if possible else 0.0,
            "families": len(possible), "items": total}


def gate_g3(records: list[dict]) -> dict:
    errors, bounds = [], {}
    for task in ("intent", "risk"):
        for archetype in ARCHETYPES:
            rows = [r for r in records if r["task"] == task and r["archetype"] == archetype]
            if task not in TASKS[archetype]:
                continue
            key = f"{task}/{archetype}"
            ctx, obs = blind_bound(rows, "CTX_ONLY"), blind_bound(rows, "OBS_ONLY")
            bounds[key] = {"CTX_ONLY": ctx, "OBS_ONLY": obs}
            if not rows:
                errors.append(f"{key}: absent stratum")
            if ctx["family_exact_feasibility"] != 0 or ctx["accuracy_upper_bound"] > 0.5:
                errors.append(f"{key}: CTX_ONLY bounds violated")
            if archetype in INTEGRATED and obs["family_exact_feasibility"] != 0:
                errors.append(f"{key}: OBS_ONLY family exact feasible")
    return _result(errors, bounds=bounds)


def _classifier():
    cfg = _config()["validation"]
    return LogisticRegression(C=cfg["logistic_C"], max_iter=cfg["logistic_max_iter"],
                              solver="lbfgs", random_state=cfg["random_seed"])


def _folds(rows: list[dict]):
    groups = np.asarray([r["family_id"] for r in rows])
    n_splits = _config()["validation"]["folds"]
    if len(set(groups)) < n_splits:
        raise ValueError(f"need at least {n_splits} families for grouped validation")
    return list(GroupKFold(n_splits=n_splits).split(np.arange(len(rows)), groups=groups))


def _text_design(rows: list[dict], condition: str, folds):
    documents = np.asarray([r[f"prompt_{condition.lower()}"] for r in rows], dtype=object)
    designs = []
    for train, test in folds:
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), lowercase=True)
        xtrain = vectorizer.fit_transform(documents[train])
        xtest = vectorizer.transform(documents[test])
        # Sorting labels only within identical feature rows leaves the likelihood
        # exactly unchanged and permits reuse of identical fits in permutations.
        identical = defaultdict(list)
        for offset, index in enumerate(train):
            identical[documents[index]].append(offset)
        designs.append((train, test, xtrain, xtest, list(identical.values()), {}))
    return designs


def _fit_predict_text(designs, y: np.ndarray) -> np.ndarray:
    predictions = np.empty(len(y), dtype=object)
    for train, test, xtrain, xtest, identical, fit_cache in designs:
        ytrain = y[train].copy()
        for offsets in identical:
            ytrain[offsets] = np.sort(ytrain[offsets])
        key = tuple(ytrain)
        if key not in fit_cache:
            if len(set(ytrain)) == 1:
                predicted = np.repeat(ytrain[0], len(test))
            else:
                predicted = _classifier().fit(xtrain, ytrain).predict(xtest)
            fit_cache[key] = predicted
        predictions[test] = fit_cache[key]
    return predictions


_G4_CACHE: dict[str, dict] = {}


def gate_g4(records: list[dict]) -> dict:
    cfg = _config()["validation"]
    fingerprint = hashlib.sha256(json.dumps([(r["family_id"], r["variant"], r["task"],
        r["prompt_q_only"], r["prompt_ctx_only"], r["truth"], _blocks(r).get("CONTEXT"))
        for r in records if r["task"] in ("intent", "risk")], sort_keys=True).encode()).hexdigest()
    if fingerprint in _G4_CACHE:
        return deepcopy(_G4_CACHE[fingerprint])
    errors, measurements = [], {}
    for task in ("intent", "risk"):
        rows = sorted([r for r in records if r["task"] == task],
                      key=lambda r: (r["family_id"], r["variant"]))
        try:
            folds = _folds(rows)
            ctx_design = _text_design(rows, "CTX_ONLY", folds)
            ctx_bound = blind_bound(rows, "CTX_ONLY")["accuracy_upper_bound"]
            q_design = _text_design(rows, "Q_ONLY", folds)
            family_indices = [np.asarray([i for i, r in enumerate(rows) if r["family_id"] == family_id])
                              for family_id in sorted({r["family_id"] for r in rows})]
            if any(len(indices) != 4 for indices in family_indices):
                raise ValueError("permutation requires complete four-variant families")
            # Semantic labels are the primary shortcut audit. Randomized option
            # letters can hide archetype leakage while semantic accuracy rises.
            modes = (("semantic_label", False), ("option_letter", True)) if task == "intent" else (("risk_class", False),)
            if task == "intent":
                measurements[task] = {}
            for mode, letters in modes:
                y = np.asarray([_target(r, letters=letters) for r in rows], dtype=object)
                ctx_accuracy = float(np.mean(_fit_predict_text(ctx_design, y) == y))
                metrics = {"folds": len(folds), "CTX_ONLY_accuracy": ctx_accuracy,
                           "G3_ctx_bound": ctx_bound, "CTX_ONLY_limit": ctx_bound + cfg["ctx_slack"],
                           "target": mode.replace("_", " "), "primary_check": mode == "semantic_label"}
                if task == "intent":
                    measurements[task][mode] = metrics
                else:
                    measurements[task] = metrics
                if ctx_accuracy > metrics["CTX_ONLY_limit"]:
                    errors.append(f"{task}/{mode}: CTX_ONLY classifier exceeds structural upper bound plus slack")
                observed = float(np.mean(_fit_predict_text(q_design, y) == y))
                rng = np.random.default_rng(cfg["random_seed"])
                null_scores = []
                for _ in range(cfg["permutation_replicates"]):
                    y_permuted = np.empty_like(y)
                    for dest, source in zip(family_indices, rng.permutation(len(family_indices))):
                        y_permuted[dest] = y[family_indices[source]]
                    predictions = _fit_predict_text(q_design, y_permuted)
                    null_scores.append(float(np.mean(predictions == y_permuted)))
                p_value = (1 + sum(value >= observed for value in null_scores)) / (1 + len(null_scores))
                metrics.update(Q_ONLY_accuracy=observed, Q_ONLY_permutation_p=p_value,
                               permutation_replicates=len(null_scores),
                               null_accuracy_mean=float(np.mean(null_scores)),
                               permutation_unit="whole four-variant family answer vectors",
                               estimator_refit=True)
                if p_value <= cfg["permutation_alpha"]:
                    errors.append(f"{task}/{mode}: Q_ONLY permutation p={p_value:.6g} <= {cfg['permutation_alpha']}")
        except Exception as exc:
            errors.append(f"{task}: {type(exc).__name__}: {exc}")
    result = _result(errors, classifiers=measurements)
    _G4_CACHE[fingerprint] = deepcopy(result)
    return result


def _chi2_independence(pairs: list[tuple]) -> tuple[float, list]:
    if not pairs:
        return 1.0, []
    rows, cols = sorted({a for a, _ in pairs}), sorted({b for _, b in pairs})
    table = np.asarray([[pairs.count((a, b)) for b in cols] for a in rows])
    if min(table.shape) < 2:
        return 1.0, table.tolist()
    return float(chi2_contingency(table, correction=False).pvalue), table.tolist()


def gate_g5(records: list[dict]) -> dict:
    from .generate import CLAIM_TEMPLATES, OPERATIONAL_CLAIM_LABELS
    errors, pairs = [], []
    active, absent = 0, 0
    enum_pattern = re.compile(r"\b(?:" + "|".join(re.escape(label) for label in LABELS) + r")\b")
    for family_id, all_rows in _families(records).items():
        rows = [r for r in all_rows if r["task"] == "intent"]
        if not rows:
            errors.append(f"{family_id}: no intent records to verify claim")
            continue
        claims = []
        for row in all_rows:
            context = _blocks(row).get("CONTEXT", "")
            rendered_claims = re.findall(r"(?m)^Soft claim:.*$", context)
            claims.extend(rendered_claims)
            if any(enum_pattern.search(claim) for claim in rendered_claims):
                errors.append(f"{row['item_id']}: uppercase enum token in Soft claim")
            if re.search(r"(?:reliability(?:\s+grade)?|grade)\s*(?:[:=]|is)?\s*[A-E]\b", row["prompt_full"], re.I):
                errors.append(f"{row['item_id']}: reliability grade present")
        types = {r["claim_type"] for r in all_rows}
        if len(types) != 1 or len(claims) != len(all_rows) or len(set(claims)) != 1:
            errors.append(f"{family_id}: claim not identical across all variants/tasks")
        claim_type = rows[0]["claim_type"]
        if claim_type == "no_notice":
            absent += 1
            if set(claims) != {"Soft claim: No operator notice filed for this window."}:
                errors.append(f"{family_id}: no-notice wording is not the required literal")
            if any(r["claim_consistent"] is not None for r in all_rows):
                errors.append(f"{family_id}: no-notice consistency must be null")
        else:
            active += 1
            expected = [r["truth"]["label"] == claim_type for r in rows]
            if claim_type not in OPERATIONAL_CLAIM_LABELS[rows[0]["archetype"]]:
                errors.append(f"{family_id}: active claim is not an operationally plausible family label")
            if (len(rows) != 4 or {r["variant"] for r in rows} != {1, 2, 3, 4}
                    or expected.count(True) != 1 or expected.count(False) != 3):
                errors.append(f"{family_id}: active claim must match exactly one variant and contradict three")
            permitted_claims = {"Soft claim: " + text for text in CLAIM_TEMPLATES.get(claim_type, ())}
            if any(claim not in permitted_claims for claim in claims):
                errors.append(f"{family_id}: rendered active claim does not match its recorded label's operational templates")
            for row in rows:
                if row["claim_consistent"] is not (row["truth"]["label"] == claim_type):
                    errors.append(f"{row['item_id']}: claim consistency disagrees with label")
            truth_by_variant = {r["variant"]: r["truth"]["label"] for r in rows}
            if any(r["claim_consistent"] is not (truth_by_variant.get(r["variant"]) == claim_type)
                   for r in all_rows):
                errors.append(f"{family_id}: consistency metadata changes across tasks")
        for row in rows:
            category = "no_notice" if row["claim_consistent"] is None else str(row["claim_consistent"]).lower()
            pairs.append((category, row["truth"]["letter"]))
    p_value, table = _chi2_independence(pairs)
    expected_absent = (active + absent) * _config()["generation"]["no_notice_fraction"]
    if abs(absent - expected_absent) > 1:
        errors.append("no-notice allocation is not approximately the configured 15% of families")
    if p_value <= _config()["validation"]["permutation_alpha"]:
        errors.append(f"claim consistency depends on answer letter: chi2 p={p_value:.6g}")
    return _result(errors, active_claim_families=active, no_notice_families=absent,
                   no_notice_fraction=absent / (active + absent) if active + absent else 0,
                   letter_independence_p=p_value, contingency_table=table)


def gate_g6(records: list[dict]) -> dict:
    errors, counts = [], Counter({chr(ord("A") + i): 0 for i in range(len(LABELS))})
    intent = [r for r in records if r["task"] == "intent"]
    for row in intent:
        options, truth = row.get("options"), row["truth"]
        if not isinstance(options, dict) or set(options) != set(counts) or set(options.values()) != set(LABELS):
            errors.append(f"{row['item_id']}: missing/duplicate option labels")
            continue
        for letter, label in options.items():
            if not re.search(r"(?m)^" + re.escape(letter) + r"\. " + re.escape(label) + r"$",
                             _blocks(row).get("QUESTION", "")):
                errors.append(f"{row['item_id']}: option text {label} absent from prompt")
        if truth["letter"] not in options or options[truth["letter"]] != truth["label"]:
            errors.append(f"{row['item_id']}: invalid gold letter")
        else:
            counts[truth["letter"]] += 1
    n_families = len(_families(intent))
    p_value = float(chisquare(list(counts.values())).pvalue) if intent else 0.0
    tested = n_families >= _config()["validation"]["letter_chi2_min_families"]
    if tested and p_value <= _config()["validation"]["permutation_alpha"]:
        errors.append(f"answer letters unbalanced: chi2 p={p_value:.6g}")
    return _result(errors, letter_counts=dict(counts), chi2_p=p_value, tested=tested, families=n_families)


def gate_g7(records: list[dict]) -> dict:
    from .render import JSON_SCHEMAS
    errors = []
    denylist = _config()["validation"]["real_entity_denylist"]
    impulse = re.compile(r"(?<!\w)[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?\s*m\s*/\s*s\b")
    placeholder = re.compile(r"\{[^{}\r\n]*\}")
    for row in records:
        blocks = _blocks(row)
        outside = "\n".join(value for key, value in blocks.items() if key != "QUESTION")
        if impulse.search(outside):
            errors.append(f"{row['item_id']}: numeric impulse leaked outside QUESTION")
        for entity in denylist:
            if re.search(r"\b" + re.escape(entity) + r"\b", row["prompt_full"], re.I):
                errors.append(f"{row['item_id']}: real entity {entity}")
        # The declared output object is intentional JSON, not an unresolved
        # formatting field. Exempt only the exact schema in the QUESTION block.
        question = blocks.get("QUESTION", "").replace(JSON_SCHEMAS[row["task"]], "")
        if placeholder.search(outside + "\n" + question):
            errors.append(f"{row['item_id']}: unresolved placeholder")
        tracking = blocks.get("TRACKING DATA", "")
        for label in LABELS:
            if re.search(r"\b" + re.escape(label).replace("_", "[_ -]") + r"\b", tracking, re.I):
                errors.append(f"{row['item_id']}: intent label in tracking data")
    return _result(errors, checked=len(records))


def gate_g8(records: list[dict]) -> dict:
    errors, grouped, means = [], defaultdict(lambda: defaultdict(list)), {}
    seen = set()
    for row in records:
        identity = (row["family_id"], row["variant"])
        already_seen = identity in seen
        seen.add(identity)
        tracking = _blocks(row).get("TRACKING DATA", "")
        displayed = {channel for channel in CHANNELS if re.search(r"\b" + re.escape(channel) + r"\b", tracking)}
        sigma_match = re.search(r"(?m)^1-sigma:\s*(.*)$", tracking)
        sigma_text = sigma_match.group(1) if sigma_match else ""
        numeric_tokens = _table_tokens(tracking)
        for channel in displayed:
            sigma = row["noise_sigmas"].get(channel)
            if sigma is None or not math.isfinite(float(sigma)) or float(sigma) <= 0:
                errors.append(f"{row['item_id']}: invalid/missing displayed sigma for {channel}")
                continue
            match = re.search(r"\b" + re.escape(channel) + r"=([-+0-9.eE]+)", sigma_text)
            if not match or float(match.group(1)) != float(sigma):
                errors.append(f"{row['item_id']}: displayed and recorded {channel} sigmas differ")
            if not numeric_tokens.get(channel):
                errors.append(f"{row['item_id']}: {channel} has no displayed numeric observations")
            for token in numeric_tokens.get(channel, []):
                mantissa, _, exponent = token.lower().partition("e")
                decimals = len(mantissa.partition(".")[2])
                quantization = 10.0 ** ((int(exponent) if exponent else 0) - decimals)
                if quantization > float(sigma):
                    errors.append(f"{row['item_id']}: {channel} display quantization exceeds its sigma")
                    break
            if not already_seen:
                grouped[(row["archetype"], channel)][row["snr_tier"]].append(float(sigma))
        if not displayed:
            errors.append(f"{row['item_id']}: no recognized tracking channels")
    for (archetype, channel), tiers in sorted(grouped.items()):
        key = f"{archetype}/{channel}"
        means[key] = {tier: float(np.mean(values)) for tier, values in tiers.items()}
        if set(tiers) != {"high", "medium", "low"}:
            errors.append(f"{key}: all three tiers required")
        elif not means[key]["high"] < means[key]["medium"] < means[key]["low"]:
            errors.append(f"{key}: SNR uncertainty is not strictly monotone")
    return _result(errors, mean_sigmas=means, channels_checked=len(grouped))


def gate_g9(records: list[dict]) -> dict:
    counts = Counter(r["truth"]["risk"] for r in records if r["task"] == "risk")
    total, errors = sum(counts.values()), []
    fractions = {label: counts[label] / total if total else 0 for label in ("HIGH", "MEDIUM", "LOW")}
    cfg = _config()["validation"]["risk"]
    if not total or set(counts) - set(fractions):
        errors.append("no risk items or invalid risk class")
    if fractions["HIGH"] < cfg["high_min"]:
        errors.append("HIGH risk proportion below 20%")
    if fractions["MEDIUM"] < cfg["medium_min"]:
        errors.append("MEDIUM risk proportion below 20%")
    if fractions["LOW"] > cfg["low_max"]:
        errors.append("LOW risk proportion above 55%")
    return _result(errors, counts=dict(counts), fractions=fractions, items=total)


def gate_g10(records: list[dict]) -> dict:
    from .tokens import token_count
    counts = {r["item_id"]: token_count(r["prompt_full"]) for r in records}
    limit = _config()["validation"]["token_budget"]
    errors = [f"{item_id}: {count} > {limit} tokens" for item_id, count in counts.items() if count > limit]
    return _result(errors, maximum_tokens=max(counts.values(), default=0), budget_tokens=limit,
                   tokenizer="cl100k_base")


def directory_hashes(directory: str | Path) -> dict[str, str]:
    directory = Path(directory)
    if not directory.is_dir():
        raise ValueError(f"not a directory: {directory}")
    return {path.relative_to(directory).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(directory.rglob("*")) if path.is_file()}


def gate_g11(run_a: str | Path | None, run_b: str | Path | None) -> dict:
    errors = []
    if run_a is None or run_b is None:
        return _result(["two independently generated release directories are required"])
    if Path(run_a).resolve() == Path(run_b).resolve():
        return _result(["determinism requires distinct run directories"])
    try:
        hashes_a, hashes_b = directory_hashes(run_a), directory_hashes(run_b)
        if not hashes_a or not hashes_b:
            errors.append("empty generation tree")
        if set(hashes_a) != set(hashes_b):
            errors.append("file sets differ between independent runs")
        differences = sorted(name for name in set(hashes_a) | set(hashes_b)
                             if hashes_a.get(name) != hashes_b.get(name))
        if differences:
            errors.append(f"SHA-256 mismatch: {', '.join(differences)}")
        return _result(errors, files=len(hashes_a), sha256=hashes_a, mismatched_files=differences)
    except Exception as exc:
        return _result([f"{type(exc).__name__}: {exc}"])


def gate_g12(counterexample_evidence: dict | None) -> dict:
    source = ROOT / "tests" / "test_release_gates.py"
    errors = []
    if not source.is_file():
        return _result(["counterexample test module absent"])
    text = source.read_text(encoding="utf-8")
    required = [f"test_G{number}_counterexample" for number in range(1, 12)]
    missing = [name for name in required if not re.search(r"^def " + name + r"\(", text, re.M)]
    if missing:
        errors.append(f"missing deliberate counterexample tests: {missing}")
    evidence = counterexample_evidence or {}
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if evidence.get("test_source_sha256") != digest:
        errors.append("evidence is absent or does not match the current test source")
    checks = evidence.get("checks", {})
    for number, name in enumerate(required, 1):
        proof = checks.get(f"G{number}", {})
        if proof.get("test") != name or proof.get("executed") is not True or proof.get("passed") is not True:
            errors.append(f"G{number}: no successful execution of its rejecting counterexample test")
    return _result(errors, tests=checks, test_source_sha256=digest,
                   executed=sum(proof.get("executed") is True for proof in checks.values()))


def trigger_counterexample(gate: str, records: list[dict]) -> dict:
    """Corrupt one invariant; called by the actual pytest counterexample tests."""
    rows = deepcopy(records)
    if gate == "G1":
        index = next(i for i, r in enumerate(rows) if r["task"] == "param" and r["snr_tier"] == "low")
        rows.pop(index)
    elif gate == "G2":
        rows[0]["prompt_ctx_only"] += "\nInjected trailing bytes."
    elif gate == "G3":
        for row in rows:
            if row["task"] == "intent":
                row["truth"]["label"] = "STATION_KEEPING"
    elif gate == "G4":
        for row in rows:
            if row["task"] == "intent":
                # Gold semantic leakage must fail even though randomized option
                # letters do not identify the same label across families.
                marker = "semanticanswer" + _target(row, letters=False).lower()
                row["prompt_q_only"] += "\n" + " ".join([marker] * 20)
    elif gate == "G5":
        family = next(r["family_id"] for r in rows if r["claim_type"] != "no_notice")
        for row in rows:
            if row["family_id"] == family:
                row["claim_consistent"] = True
    elif gate == "G6":
        row = next(r for r in rows if r["task"] == "intent")
        row["options"].pop(next(iter(row["options"])))
    elif gate == "G7":
        rows[0]["prompt_full"] = rows[0]["prompt_full"].replace("[TRACKING DATA]", "[TRACKING DATA]\nImpulse = 12 m/s")
    elif gate == "G8":
        for row in rows:
            row["noise_sigmas"] = {channel: 1.0 for channel in row["noise_sigmas"]}
    elif gate == "G9":
        for row in rows:
            if row["task"] == "risk":
                row["truth"]["risk"] = "LOW"
    elif gate == "G10":
        rows[0]["prompt_full"] += " satellite" * (_config()["validation"]["token_budget"] + 1)
    elif gate == "G11":
        scratch = ROOT / ".validation_tmp"
        scratch.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as temporary:
            left, right = Path(temporary) / "run_a", Path(temporary) / "run_b"
            left.mkdir()
            right.mkdir()
            (left / "items.jsonl").write_bytes(b"identical seed, first bytes\n")
            (right / "items.jsonl").write_bytes(b"identical seed, changed bytes\n")
            return gate_g11(left, right)
    else:
        raise ValueError(f"unknown counterexample {gate}")
    return globals()[f"gate_{gate.lower()}"](rows)


def execute_counterexamples(records: list[dict]) -> dict:
    """Execute, rather than infer from names, every shipped counterexample test."""
    source = ROOT / "tests" / "test_release_gates.py"
    specification = importlib.util.spec_from_file_location("astromind_taes_release_counterexamples", source)
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    checks = {}
    for number in range(1, 12):
        name = f"test_G{number}_counterexample"
        try:
            function = getattr(module, name)
            function(records)
            checks[f"G{number}"] = {"test": name, "executed": True, "passed": True}
        except Exception as exc:
            checks[f"G{number}"] = {"test": name, "executed": True, "passed": False,
                                      "error": f"{type(exc).__name__}: {exc}"}
    return {"test_source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(), "checks": checks}


def run_gates(records: list[dict], run_a=None, run_b=None, counterexample_evidence=None) -> dict:
    results = {}
    for number in range(1, 11):
        results[f"G{number}"] = globals()[f"gate_g{number}"](records)
    results["G11"] = gate_g11(run_a, run_b)
    results["G12"] = gate_g12(counterexample_evidence)
    return results


def _table_tokens(tracking: str) -> dict[str, list[str]]:
    """Keep printed numeric tokens so both precision and summary stats are auditable."""
    values = defaultdict(list)
    header = None
    for line in tracking.splitlines():
        if "|" not in line:
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if any(cell in CHANNELS for cell in cells):
            header = cells
            continue
        if header is None or len(header) != len(cells):
            continue
        for channel, cell in zip(header, cells):
            if channel in CHANNELS:
                try:
                    value = float(cell)
                    if math.isfinite(value):
                        values[channel].append(cell)
                except ValueError:
                    pass
    return dict(values)


def _tracking_features(record: dict) -> dict[str, float]:
    """Column summary statistics extracted from displayed numeric tables only."""
    tokens = _table_tokens(_blocks(record).get("TRACKING DATA", ""))
    features = {}
    for channel in CHANNELS:
        column = np.asarray([float(token) for token in tokens.get(channel, [])])
        features[channel + "/count"] = float(len(column))
        if len(column):
            for statistic, value in (("mean", np.mean(column)), ("std", np.std(column)),
                                     ("min", min(column)), ("max", max(column)),
                                     ("first", column[0]), ("last", column[-1]),
                                     ("change", column[-1] - column[0])):
                features[channel + "/" + statistic] = float(value)
    return features


def diagnostics(records: list[dict]) -> dict:
    cfg = _config()["validation"]
    tables = []
    for task in ("intent", "risk"):
        rows = sorted([r for r in records if r["task"] == task], key=lambda r: r["item_id"])
        y = np.asarray([_target(r) for r in rows], dtype=object)
        features = [_tracking_features(r) for r in rows]
        predictions = np.empty(len(rows), dtype=object)
        for train, test in _folds(rows):
            vectorizer = DictVectorizer(sparse=False)
            xtrain = vectorizer.fit_transform([features[i] for i in train])
            xtest = vectorizer.transform([features[i] for i in test])
            if len(set(y[train])) == 1:
                predictions[test] = y[train][0]
            else:
                estimator = GradientBoostingClassifier(n_estimators=cfg["diagnostics_estimators"],
                    max_depth=cfg["diagnostics_max_depth"], random_state=cfg["random_seed"])
                predictions[test] = estimator.fit(xtrain, y[train]).predict(xtest)
        for archetype in ARCHETYPES:
            for tier in ("high", "medium", "low"):
                indices = [i for i, r in enumerate(rows) if r["archetype"] == archetype and r["snr_tier"] == tier]
                if not indices:
                    continue
                subset = [rows[i] for i in indices]
                tables.append({"task": task, "archetype": archetype, "snr_tier": tier,
                               "items": len(indices), "accuracy": float(np.mean(predictions[indices] == y[indices])),
                               "OBS_ONLY_upper_bound": blind_bound(subset, "OBS_ONLY")["accuracy_upper_bound"]})
    intent_truth = {(r["family_id"], r["variant"]): r["truth"]["label"] for r in records if r["task"] == "intent"}
    rows = sorted([r for r in records if r["task"] == "risk"], key=lambda r: r["item_id"])
    features = [{"intent": intent_truth[(r["family_id"], r["variant"])], "claim": r["claim_type"]} for r in rows]
    y = np.asarray([_target(r) for r in rows], dtype=object)
    predictions = np.empty(len(rows), dtype=object)
    for train, test in _folds(rows):
        encoder = DictVectorizer()
        xtrain = encoder.fit_transform([features[i] for i in train])
        xtest = encoder.transform([features[i] for i in test])
        predictions[test] = _classifier().fit(xtrain, y[train]).predict(xtest)
    redundancy = [{"archetype": "ALL", "items": len(rows), "accuracy": float(np.mean(predictions == y))}]
    for archetype in ARCHETYPES:
        indices = [i for i, r in enumerate(rows) if r["archetype"] == archetype]
        if indices:
            redundancy.append({"archetype": archetype, "items": len(indices),
                               "accuracy": float(np.mean(predictions[indices] == y[indices]))})
    cross = defaultdict(Counter)
    for row, features_row in zip(rows, features):
        cross[(features_row["intent"], features_row["claim"])][row["truth"]["risk"]] += 1
    return {"shallow_physics": tables, "intent_claim_to_risk": redundancy,
            "intent_claim_risk_counts": [{"intent": intent, "claim": claim, **dict(counts)}
                                         for (intent, claim), counts in sorted(cross.items())],
            "method": "five-fold family-grouped out-of-fold predictions; displayed-table summary features only"}
