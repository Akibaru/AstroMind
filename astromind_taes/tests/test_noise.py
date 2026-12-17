"""Independent finite differences verify the propagated inversion uncertainty."""
from datetime import datetime

import numpy as np
import pytest

from astromind_taes.generate import generate_dataset
from astromind_taes.physics import load_config, orbital_n_rad_s, orbital_speed_mps


@pytest.mark.parametrize("archetype,variant,channel", [("GEO-PROX", 3, "a_km"), ("LEO-PLANE", 1, "i_deg")])
def test_propagated_sigma_matches_finite_difference(archetype, variant, channel):
    cfg = load_config()
    record = next(r for r in generate_dataset(n_per_archetype=1) if r["archetype"] == archetype and r["variant"] == variant and r["task"] == "param")
    rows = record["simulation"]["noiseless_rows"]
    burns = record["simulation"]["burns"]
    natural_rate = record["simulation"]["natural_da_km_per_day"]
    observations = np.asarray([row[channel] for row in rows])

    def invert(values):
        total = 0.0
        for burn in burns:
            j = burn["interval"]
            dt_days = (datetime.fromisoformat(rows[j]["epoch"]) - datetime.fromisoformat(rows[j-1]["epoch"])).total_seconds() / cfg["constants"]["seconds_per_day"]
            a_before_km = (values[j-1] if channel == "a_km" else rows[j-1]["a_km"]) + natural_rate * dt_days / 2
            if channel == "a_km":
                residual = values[j] - values[j-1] - natural_rate * dt_days
                total += abs(residual * orbital_n_rad_s(a_before_km) * cfg["constants"]["m_per_km"] / 2)
            else:
                total += abs(np.deg2rad(values[j] - values[j-1]) * orbital_speed_mps(a_before_km))
        return total

    epsilon = 10 ** (-cfg["rendering"]["decimals"][channel] + 1)
    gradient = []
    for j in range(len(rows)):
        high, low = observations.copy(), observations.copy()
        high[j] += epsilon
        low[j] -= epsilon
        gradient.append((invert(high) - invert(low)) / (2 * epsilon))
    expected_sigma = np.linalg.norm(gradient) * record["noise_sigmas"][channel]
    assert record["dv_sigma_mps"] == pytest.approx(expected_sigma, rel=1e-6)


def test_adjacent_opposite_burns_retain_shared_epoch_covariance():
    record = next(r for r in generate_dataset(n_per_archetype=1) if r["archetype"] == "GEO-PROX" and r["variant"] == 3 and r["task"] == "param")
    sigma_a_km = record["noise_sigmas"]["a_km"]
    factor = orbital_n_rad_s(record["simulation"]["noiseless_rows"][0]["a_km"]) * load_config()["constants"]["m_per_km"] / 2
    wrongly_independent_sigma = np.sqrt(2 * len(record["simulation"]["burns"])) * factor * sigma_a_km
    assert record["dv_sigma_mps"] > wrongly_independent_sigma
