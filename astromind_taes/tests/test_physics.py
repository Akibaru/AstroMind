"""Analytical physics identities and genuinely independent Cartesian checks."""
from copy import deepcopy

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from astromind_taes import physics


@pytest.fixture(scope="module")
def cfg():
    return physics.load_config()


def test_geo_plus_one_mps_check(cfg):
    a_geo_km = cfg["constants"]["a_geo_km"]
    da_km = physics.gauss_da_km(a_geo_km, 1.0)
    drift_deg_per_day = physics.geo_drift_deg_day(a_geo_km + da_km)
    tolerance = cfg["validation"]["geo_check_relative_tolerance"]
    assert da_km == pytest.approx(27.4, rel=tolerance)
    assert drift_deg_per_day == pytest.approx(-0.352, rel=tolerance)
    assert physics.geo_drift_deg_day(a_geo_km) == 0


def test_leo_550_km_gauss_and_energy_check(cfg):
    a_km = cfg["constants"]["earth_radius_km"] + 550
    mu_km3_s2 = cfg["constants"]["mu_km3_s2"]
    circular_v_km_s = np.sqrt(mu_km3_s2 / a_km)
    for dv_mps in (-1.0, 1.0):
        analytical_da_km = physics.gauss_da_km(a_km, dv_mps)
        exact_a_km = 1 / (2 / a_km - (circular_v_km_s + dv_mps / 1000)**2 / mu_km3_s2)
        assert analytical_da_km == pytest.approx(dv_mps * 1.82678, rel=1e-5)
        assert exact_a_km - a_km == pytest.approx(analytical_da_km, rel=0.001)
        assert physics.dv_for_da_mps(a_km, analytical_da_km) == pytest.approx(dv_mps)


@pytest.mark.parametrize("a_km", [6928.137, 42164.17])
@pytest.mark.parametrize("dv_N_mps", [-15.0, 15.0])
@pytest.mark.parametrize("u_deg", [0.0, 180.0])
def test_signed_normal_impulses_at_nodes(a_km, dv_N_mps, u_deg):
    v_mps = float(physics.orbital_speed_mps(a_km))
    result = physics.gauss_impulse(a_km, 55, u_deg, dv_N_mps=dv_N_mps)
    node_sign = 1 if u_deg == 0 else -1
    assert result["di_deg"] == pytest.approx(node_sign * np.rad2deg(dv_N_mps / v_mps))
    assert result["dRAAN_deg"] == pytest.approx(0, abs=1e-12)
    assert result["da_km"] == 0
    assert result["de_x"] == 0 and result["de_y"] == 0
    # Exact finite Cartesian impulse changes inclination by atan(dv/v).
    state = physics.circular_cartesian_state(a_km, 55, u_deg)
    normal = np.cross(state[:3], state[3:])
    normal /= np.linalg.norm(normal)
    kicked = state.copy()
    kicked[3:] += dv_N_mps / 1000 * normal
    exact_di_deg = float(physics.osculating_i_deg(kicked) - physics.osculating_i_deg(state))
    assert exact_di_deg == pytest.approx(node_sign * np.rad2deg(np.arctan(dv_N_mps / v_mps)), abs=1e-11)
    assert exact_di_deg == pytest.approx(result["di_deg"], rel=1e-5)
    assert physics.dv_for_di_mps(a_km, result["di_deg"]) == pytest.approx(node_sign * dv_N_mps)
    assert physics.osculating_a_km(kicked) > a_km  # second-order normal kinetic energy


def test_normal_impulse_at_quadrature_changes_raan_not_inclination():
    result = physics.gauss_impulse(7000, 55, 90, dv_N_mps=15)
    assert result["di_deg"] == pytest.approx(0, abs=1e-12)
    assert result["dRAAN_deg"] > 0
    opposite = physics.gauss_impulse(7000, 55, 270, dv_N_mps=15)
    assert opposite["dRAAN_deg"] == pytest.approx(-result["dRAAN_deg"])


def test_radial_impulse_eccentricity_and_equatorial_singularity():
    result = physics.gauss_impulse(7000, 55, 0, dv_R_mps=1)
    assert result["da_km"] == 0 and result["di_deg"] == 0
    assert result["de_y"] < 0 and result["de_x"] == 0
    with pytest.raises(ValueError, match="singular"):
        physics.gauss_impulse(7000, 0, 0, dv_N_mps=1)
    assert physics.gauss_impulse(7000, 0, 0, dv_T_mps=1)["da_km"] > 0


def test_j2_secular_rate_sign_magnitudes_and_critical_inclination(cfg):
    a_km = cfg["constants"]["earth_radius_km"] + 550
    rates = physics.j2_secular_rates(a_km, 0, 55)
    raan_deg_day = np.rad2deg(rates["RAAN_rad_s"]) * cfg["constants"]["seconds_per_day"]
    assert raan_deg_day == pytest.approx(-4.27857, rel=1e-5)
    assert rates["arg_perigee_rad_s"] > 0
    assert rates["mean_anomaly_rad_s"] > 0
    assert physics.j2_secular_rates(a_km, 0, 90)["RAAN_rad_s"] == pytest.approx(0, abs=1e-20)
    assert physics.j2_secular_rates(a_km, 0, 125)["RAAN_rad_s"] == pytest.approx(-rates["RAAN_rad_s"])
    critical_i_deg = np.rad2deg(np.arccos(1 / np.sqrt(5)))
    assert physics.j2_secular_rates(a_km, 0, critical_i_deg)["arg_perigee_rad_s"] == pytest.approx(0, abs=1e-20)
    with pytest.raises(ValueError, match="eccentricity"):
        physics.j2_secular_rates(a_km, 1.1, 55)


def test_j2_raan_rate_independent_dop853(cfg):
    a_km = cfg["constants"]["earth_radius_km"] + 550
    i_deg = 55
    period_s = float(physics.orbital_period_min(a_km)) * 60
    times_s = np.linspace(0, 8 * period_s, 2049)
    state = physics.circular_cartesian_state(a_km, i_deg)
    result = solve_ivp(physics.cartesian_j2_rhs, (0, times_s[-1]), state,
                       t_eval=times_s, method="DOP853",
                       rtol=cfg["validation"]["dop853_rtol"],
                       atol=cfg["validation"]["dop853_atol"])
    assert result.success
    raan_rad = np.unwrap(np.deg2rad(physics.osculating_RAAN_deg(result.y.T)))
    fitted_rate_rad_s = np.polyfit(times_s, raan_rad, 1)[0]
    predicted_rate_rad_s = physics.j2_secular_rates(a_km, 0, i_deg)["RAAN_rad_s"]
    assert fitted_rate_rad_s == pytest.approx(predicted_rate_rad_s, rel=cfg["validation"]["numerical_max_relative_error"])


@pytest.fixture(scope="module")
def numerical_results():
    return physics.numerical_impulse_validation()


@pytest.mark.parametrize("component,key", [("tangential", "dv_T_mps"), ("normal", "dv_N_mps")])
def test_dop853_impulse_validation_both_signs_and_regimes(numerical_results, cfg, component, key):
    results = numerical_results[component]
    assert "DOP853 two-body + J2" in numerical_results["method"]
    assert results["n_samples"] == cfg["validation"]["numerical_samples"]
    assert results["max_relative_error"] < cfg["validation"]["numerical_max_relative_error"]
    assert results["max_instantaneous_relative_error"] < cfg["validation"]["numerical_max_relative_error"]
    assert results["rms_relative_error"] > 0
    for regime in ("LEO", "GEO"):
        records = [record for record in results["samples"] if record["regime"] == regime]
        assert {np.sign(record[key]) for record in records} == {-1, 1}
        for record in records:
            assert record["burn_epoch_s"] > 0
            assert record["u_deg"] == 0
            if component == "normal":
                assert np.sign(record["integrated_mean_di_deg"]) == np.sign(record[key])
                assert abs(record["instantaneous_di_deg"] / record["analytic_di_deg"] - 1) < cfg["validation"]["numerical_max_relative_error"]
            else:
                assert np.sign(record["integrated_mean_da_km"]) == np.sign(record[key])


def test_numerical_physics_is_deterministic():
    first = physics.numerical_impulse_validation(seed=104729, n_samples=4)
    second = physics.numerical_impulse_validation(seed=104729, n_samples=4)
    assert first == second
    assert first["n_impulse_checks"] == 8
    with pytest.raises(ValueError, match="positive"):
        physics.numerical_impulse_validation(n_samples=0)


def test_two_body_energy_is_conserved_without_j2(cfg):
    pure_two_body_cfg = deepcopy(cfg)
    pure_two_body_cfg["constants"]["j2"] = 0
    a_km = cfg["constants"]["earth_radius_km"] + 550
    state = physics.circular_cartesian_state(a_km, 55)
    period_s = float(physics.orbital_period_min(a_km)) * 60
    result = solve_ivp(lambda t_s, y: physics.cartesian_j2_rhs(t_s, y, pure_two_body_cfg),
                       (0, period_s), state, method="DOP853",
                       rtol=cfg["validation"]["dop853_rtol"],
                       atol=cfg["validation"]["dop853_atol"])
    assert result.success
    assert physics.osculating_a_km(result.y.T) == pytest.approx(np.full(len(result.t), a_km), rel=1e-9)
    assert physics.osculating_i_deg(result.y.T) == pytest.approx(np.full(len(result.t), 55), abs=1e-9)


def test_density_drag_phase_and_perigee_units(cfg):
    a_km = cfg["constants"]["earth_radius_km"] + 550
    assert physics.atmospheric_density_kg_m3(550) == cfg["physics"]["atmosphere_reference_density_kg_m3"]
    assert physics.atmospheric_density_kg_m3(610) / physics.atmospheric_density_kg_m3(550) == pytest.approx(np.exp(-1))
    nominal = physics.drag_da_km_s(a_km, 0.01)
    assert nominal < 0
    assert physics.drag_da_km_s(a_km, 0.01, 3) == pytest.approx(3 * nominal)
    # SI formula da/dt=-rho*B*sqrt(mu_SI*a_m), divided by 1000 to km/s.
    independent_km_s = -3e-13 * 0.01 * np.sqrt(cfg["constants"]["mu_km3_s2"] * 1e9 * a_km * 1000) / 1000
    assert nominal == pytest.approx(independent_km_s)
    assert physics.phase_rate_rad_s(a_km + 5, a_km) < 0
    assert physics.phase_rate_rad_s(a_km - 5, a_km) > 0
    assert physics.perigee_altitude_km(a_km, 0) == pytest.approx(550)
    assert physics.perigee_altitude_km(a_km, 0.01) < 550
    assert physics.geo_longitude_accel_deg_day2(cfg["physics"]["geo_equilibrium_lon_degE"]) == 0
    with pytest.raises(ValueError, match="positive"):
        physics.orbital_n_rad_s(-1)
    with pytest.raises(ValueError, match="nonnegative"):
        physics.drag_da_km_s(a_km, -0.1)


def test_array_vectorization():
    axes_km = np.array([7000.0, 42164.17])
    impulse_mps = np.array([-1.0, 2.0])
    changes_km = physics.gauss_da_km(axes_km, impulse_mps)
    assert physics.dv_for_da_mps(axes_km, changes_km) == pytest.approx(impulse_mps)
    states = np.array([physics.circular_cartesian_state(a_km, 55) for a_km in axes_km])
    assert physics.osculating_a_km(states) == pytest.approx(axes_km)
    assert physics.osculating_i_deg(states) == pytest.approx([55, 55])
