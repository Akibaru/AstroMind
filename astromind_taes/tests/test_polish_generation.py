"""Randomized burn schedules remain reproducible, physical, and free of position dominance."""
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import datetime

import numpy as np
import pytest

from astromind_taes.generate import _choose_intervals, _family_spec, generate_dataset, stable_seed
from astromind_taes.physics import load_config
from astromind_taes.render import parse_blocks
from astromind_taes.schemas import ARCHETYPES


@pytest.fixture(scope="module", params=[("dev", 6, 20261123), ("dryrun", 20, 20261199)])
def release_records(request):
    split, count, seed = request.param
    return generate_dataset(split=split, n_per_archetype=count, seed=seed)


def test_release_maneuver_intervals_are_interior_and_not_dominated(release_records):
    maneuvers = [r for r in release_records if r["task"] == "param" and r["truth"]["maneuver_detected"]]
    counts = Counter(r["truth"]["first_burn_interval"] for r in maneuvers)
    assert len(counts) >= 3
    assert max(counts.values()) <= len(maneuvers) / 2
    for record in maneuvers:
        for burn in record["simulation"]["burns"]:
            assert 2 <= burn["interval"] < len(record["simulation"]["tracking_rows"]) - 1


def test_cam_tca_separates_selected_burns_and_contrast_retains_noise(release_records):
    families = defaultdict(dict)
    for record in release_records:
        if record["archetype"] == "LEO-CAM" and record["task"] == "param":
            families[record["family_id"]][record["variant"]] = record
    for variants in families.values():
        early, late = (datetime.fromisoformat(variants[v]["simulation"]["burns"][0]["epoch"]) for v in (1, 2))
        tca = datetime.fromisoformat(variants[1]["simulation"]["context"]["TCA"])
        assert early < tca < late
        assert 0 <= (tca - early).total_seconds() / 3600 <= 48
        assert variants[1]["simulation"]["burns"] == variants[4]["simulation"]["burns"]
        assert parse_blocks(variants[1]["prompt_full"])["TRACKING DATA"] == parse_blocks(variants[4]["prompt_full"])["TRACKING DATA"]


@pytest.mark.parametrize("archetype", [a for a in ARCHETYPES if a != "FRAG-CAT"])
def test_schedule_is_fixed_across_family_rejection_attempts(archetype):
    cfg = load_config()
    schedules = []
    for attempt in (0, 1):
        _, plans, _, _ = _family_spec(
            archetype, 0, np.random.default_rng(stable_seed(20261123, archetype, 0, attempt)), cfg,
            schedule_rng=np.random.default_rng(stable_seed(20261123, archetype, 0, "intervals")),
        )
        schedules.append([tuple(plan) for plan in plans])
    assert schedules[0] == schedules[1]


@pytest.mark.parametrize("invalid", [[1, 6], [2, 7], [3, 2], [2, 2]])
def test_invalid_boundary_or_unordered_schedule_is_rejected(invalid):
    cfg = deepcopy(load_config())
    cfg["generation"]["move_interval_choices"] = [invalid]
    with pytest.raises(ValueError, match="increasing interior intervals"):
        _choose_intervals(np.random.default_rng(1), cfg["generation"], "move", cfg["rendering"]["epoch_days"], 2)
