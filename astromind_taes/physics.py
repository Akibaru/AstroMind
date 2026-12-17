"""Offline near-circular mean-element physics and independent Cartesian checks.

Distances use km, velocities supplied to impulses use m/s, and exported angles
use degrees unless explicitly suffixed ``_rad_s``. The synthetic mean model is
not an orbit determination system: its circular, first-order assumptions are
recorded in config/defaults.yaml and tested against two-body plus J2 dynamics.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
from scipy.integrate import solve_ivp
import yaml


@lru_cache(maxsize=1)
def load_config() -> dict[str, Any]:
    """Load bundled settings without any environment or network dependency."""
    return yaml.safe_load((Path(__file__).parent / "config" / "defaults.yaml").read_text(encoding="utf-8"))


def _cfg(cfg: dict | None) -> dict:
    return load_config() if cfg is None else cfg


def orbital_n_rad_s(a_km: float | np.ndarray, cfg: dict | None = None):
    a_km = np.asarray(a_km)
    if np.any(a_km <= 0):
        raise ValueError("semimajor axis a_km must be positive")
    return np.sqrt(_cfg(cfg)["constants"]["mu_km3_s2"] / a_km**3)


def orbital_speed_mps(a_km: float | np.ndarray, cfg: dict | None = None):
    return orbital_n_rad_s(a_km, cfg) * np.asarray(a_km) * 1000.0


def orbital_period_min(a_km: float | np.ndarray, cfg: dict | None = None):
    return 2 * np.pi / orbital_n_rad_s(a_km, cfg) / 60.0


def gauss_da_km(a_km: float | np.ndarray, dv_T_mps: float | np.ndarray, cfg: dict | None = None):
    """Circular first-order Gauss equation: da = 2 dv_T / n."""
    return 2 * np.asarray(dv_T_mps) / 1000.0 / orbital_n_rad_s(a_km, cfg)


def dv_for_da_mps(a_km: float | np.ndarray, da_km: float | np.ndarray, cfg: dict | None = None):
    return np.asarray(da_km) * orbital_n_rad_s(a_km, cfg) * 1000.0 / 2


def dv_for_di_mps(a_km: float | np.ndarray, di_deg: float | np.ndarray, cfg: dict | None = None):
    """Normal impulse inversion at the ascending node (argument of latitude 0)."""
    return np.deg2rad(np.asarray(di_deg)) * orbital_speed_mps(a_km, cfg)


def gauss_impulse(a_km: float, i_deg: float, u_deg: float,
                  dv_T_mps: float = 0.0, dv_R_mps: float = 0.0,
                  dv_N_mps: float = 0.0, cfg: dict | None = None) -> dict[str, float]:
    """Near-circular RTN impulse; positive N follows the orbital angular momentum.

    At u=0, di=dv_N/v and dRAAN=0; at u=180 the inclination sign reverses.
    da=0 for a pure normal impulse only to first order: its kinetic energy is
    second order, which the Cartesian validation deliberately retains.
    """
    cfg = _cfg(cfg)
    u_rad, i_rad = np.deg2rad([u_deg, i_deg])
    v_mps = float(orbital_speed_mps(a_km, cfg))
    if dv_N_mps and abs(np.sin(i_rad)) < cfg["physics"]["singular_inclination_rad"]:
        raise ValueError("RAAN is singular for equatorial normal impulses")
    di_rad = dv_N_mps / v_mps * np.cos(u_rad)
    draan_rad = dv_N_mps / v_mps * np.sin(u_rad) / np.sin(i_rad) if dv_N_mps else 0.0
    return {
        "da_km": float(gauss_da_km(a_km, dv_T_mps, cfg)),
        "di_deg": float(np.rad2deg(di_rad)),
        "dRAAN_deg": float(np.rad2deg(draan_rad)),
        "de_x": float((2 * dv_T_mps * np.cos(u_rad) + dv_R_mps * np.sin(u_rad)) / v_mps),
        "de_y": float((2 * dv_T_mps * np.sin(u_rad) - dv_R_mps * np.cos(u_rad)) / v_mps),
    }


def geo_drift_deg_day(a_km: float | np.ndarray, cfg: dict | None = None):
    """Linearized Earth-fixed GEO longitude rate relative to nominal GEO."""
    cfg = _cfg(cfg)
    a_geo_km = cfg["constants"]["a_geo_km"]
    return np.rad2deg(-1.5 * orbital_n_rad_s(a_geo_km, cfg) *
                     (np.asarray(a_km) - a_geo_km) / a_geo_km) * cfg["constants"]["seconds_per_day"]


def geo_longitude_accel_deg_day2(lon_degE: float | np.ndarray, cfg: dict | None = None):
    cfg = _cfg(cfg)
    return -cfg["physics"]["geo_accel_deg_day2"] * np.sin(
        2 * np.deg2rad(np.asarray(lon_degE) - cfg["physics"]["geo_equilibrium_lon_degE"]))


def atmospheric_density_kg_m3(altitude_km: float | np.ndarray, cfg: dict | None = None):
    p = _cfg(cfg)["physics"]
    return p["atmosphere_reference_density_kg_m3"] * np.exp(
        -(np.asarray(altitude_km) - p["atmosphere_reference_altitude_km"]) / p["atmosphere_scale_height_km"])


def drag_da_km_s(a_km: float | np.ndarray, B_m2_kg: float,
                 storm_multiplier: float = 1.0, cfg: dict | None = None):
    """Circular mean drag da/dt, with B=Cd A/m and stationary atmosphere."""
    cfg = _cfg(cfg)
    if B_m2_kg < 0 or storm_multiplier < 0:
        raise ValueError("drag coefficient and density multiplier must be nonnegative")
    rho_kg_m3 = atmospheric_density_kg_m3(np.asarray(a_km) - cfg["constants"]["earth_radius_km"], cfg)
    return -rho_kg_m3 * storm_multiplier * B_m2_kg * np.sqrt(
        cfg["constants"]["mu_km3_s2"] * np.asarray(a_km)) * 1000.0


def phase_rate_rad_s(a_km: float | np.ndarray, a_ref_km: float, cfg: dict | None = None):
    return -1.5 * orbital_n_rad_s(a_ref_km, cfg) * (np.asarray(a_km) - a_ref_km) / a_ref_km


def perigee_altitude_km(a_km: float | np.ndarray, e: float | np.ndarray, cfg: dict | None = None):
    return np.asarray(a_km) * (1 - np.asarray(e)) - _cfg(cfg)["constants"]["earth_radius_km"]


def j2_secular_rates(a_km: float, e: float, i_deg: float, cfg: dict | None = None) -> dict[str, float]:
    """First-order J2 secular rates Ω, ω and M (M includes Keplerian n)."""
    cfg = _cfg(cfg)
    if not 0 <= e < 1:
        raise ValueError("elliptic eccentricity e must be in [0, 1)")
    c = cfg["constants"]
    n_rad_s = float(orbital_n_rad_s(a_km, cfg))
    p_km = a_km * (1 - e * e)
    cos_i = np.cos(np.deg2rad(i_deg))
    factor_rad_s = c["j2"] * n_rad_s * (c["earth_radius_km"] / p_km)**2
    return {
        "RAAN_rad_s": float(-1.5 * factor_rad_s * cos_i),
        "arg_perigee_rad_s": float(0.75 * factor_rad_s * (5 * cos_i**2 - 1)),
        "mean_anomaly_rad_s": float(n_rad_s + 0.75 * factor_rad_s * np.sqrt(1 - e * e) * (3 * cos_i**2 - 1)),
    }


def cartesian_j2_rhs(t_s: float, state: np.ndarray, cfg: dict | None = None) -> np.ndarray:
    """Cartesian two-body + zonal J2, independent of the Gauss mean model."""
    c = _cfg(cfg)["constants"]
    r_km, v_km_s = state[:3], state[3:]
    radius_km = np.linalg.norm(r_km)
    z2_r2 = (r_km[2] / radius_km)**2
    factor_km_s2 = 1.5 * c["j2"] * c["mu_km3_s2"] * c["earth_radius_km"]**2 / radius_km**5
    a_j2_km_s2 = factor_km_s2 * r_km * np.array([5 * z2_r2 - 1, 5 * z2_r2 - 1, 5 * z2_r2 - 3])
    return np.concatenate((v_km_s, -c["mu_km3_s2"] * r_km / radius_km**3 + a_j2_km_s2))


def osculating_a_km(states: np.ndarray, cfg: dict | None = None):
    states = np.asarray(states)
    radius_km = np.linalg.norm(states[..., :3], axis=-1)
    speed2_km2_s2 = np.sum(states[..., 3:]**2, axis=-1)
    return 1 / (2 / radius_km - speed2_km2_s2 / _cfg(cfg)["constants"]["mu_km3_s2"])


def osculating_i_deg(states: np.ndarray):
    """Inclination from Cartesian angular momentum, including retrograde orbits."""
    states = np.asarray(states)
    h_km2_s = np.cross(states[..., :3], states[..., 3:])
    return np.rad2deg(np.arctan2(np.linalg.norm(h_km2_s[..., :2], axis=-1), h_km2_s[..., 2]))


def osculating_RAAN_deg(states: np.ndarray):
    states = np.asarray(states)
    h_km2_s = np.cross(states[..., :3], states[..., 3:])
    return np.rad2deg(np.arctan2(h_km2_s[..., 0], -h_km2_s[..., 1])) % 360


def circular_cartesian_state(a_km: float, i_deg: float, u_deg: float = 0.0,
                             RAAN_deg: float = 0.0, cfg: dict | None = None) -> np.ndarray:
    """Circular osculating state, with velocity in km/s (RAAN rotates about z)."""
    u_rad, i_rad, node_rad = np.deg2rad([u_deg, i_deg, RAAN_deg])
    rhat = np.array([np.cos(u_rad), np.sin(u_rad) * np.cos(i_rad), np.sin(u_rad) * np.sin(i_rad)])
    that = np.array([-np.sin(u_rad), np.cos(u_rad) * np.cos(i_rad), np.cos(u_rad) * np.sin(i_rad)])
    rotation = np.array([[np.cos(node_rad), -np.sin(node_rad), 0],
                         [np.sin(node_rad), np.cos(node_rad), 0], [0, 0, 1]])
    return np.r_[rotation @ (a_km * rhat), rotation @ (float(orbital_speed_mps(a_km, cfg)) / 1000 * that)]


def _error_summary(records: list[dict]) -> dict[str, Any]:
    errors = np.asarray([r["relative_error"] for r in records])
    instant_errors = np.asarray([r["instantaneous_relative_error"] for r in records])
    return {"n_samples": len(records), "mean_relative_error": float(errors.mean()),
            "max_relative_error": float(errors.max()),
            "rms_relative_error": float(np.sqrt(np.mean(errors**2))),
            "max_instantaneous_relative_error": float(instant_errors.max()), "samples": records}


def numerical_impulse_validation(seed: int | None = None, n_samples: int | None = None,
                                 cfg: dict | None = None) -> dict[str, Any]:
    """DOP853 pre-burn/control/kicked validation for both T and N impulses.

    ``n_samples`` is the count *per impulse component*. Every circular orbit is
    first propagated one period under two-body + J2. At the next ascending node
    independent T and N kicks are applied to copies, and each copy and the
    unburned control are integrated over a further orbit. Differential orbit
    averages remove common J2 oscillations. Energy gives da and the Cartesian
    angular momentum gives di, independently of the Gauss equations.

    Orbit regime and impulse signs are stratified, so any run with >=4 samples
    covers positive and negative impulses in both LEO and GEO.
    """
    cfg = _cfg(cfg)
    settings, c, p = cfg["validation"], cfg["constants"], cfg["physics"]
    n_samples = settings["numerical_samples"] if n_samples is None else n_samples
    seed = settings["numerical_seed"] if seed is None else seed
    if n_samples < 1:
        raise ValueError("n_samples must be positive")
    rng = np.random.default_rng(seed)
    records: dict[str, list] = {"tangential": [], "normal": []}
    solve_args = dict(method="DOP853", rtol=settings["dop853_rtol"], atol=settings["dop853_atol"])
    rhs = lambda t_s, state: cartesian_j2_rhs(t_s, state, cfg)
    for sample in range(n_samples):
        regime = "LEO" if sample % 2 == 0 else "GEO"
        a_initial_km = float(c["a_geo_km"] if regime == "GEO" else c["earth_radius_km"] + rng.uniform(*p["leo_altitude_km"]))
        inclination_deg = float(rng.uniform(*settings["numerical_inclination_deg"]))
        state = circular_cartesian_state(a_initial_km, inclination_deg, cfg=cfg)
        period_s = 2 * np.pi / float(orbital_n_rad_s(a_initial_km, cfg))
        # Start just before the first nominal completed orbit so the event is
        # unambiguously the next ascending-node crossing, never the initial one.
        pre = solve_ivp(rhs, (0, period_s / 2), state, **solve_args)
        if not pre.success:
            raise RuntimeError(pre.message)
        def ascending_node(t_s, node_state):
            return node_state[2]
        ascending_node.direction = 1
        ascending_node.terminal = True
        node = solve_ivp(rhs, (period_s / 2, period_s * 2), pre.y[:, -1], events=ascending_node, **solve_args)
        if not node.success or not node.t_events[0].size:
            raise RuntimeError("DOP853 ascending-node search failed")
        burn_state = node.y_events[0][0]
        a_before_km = float(osculating_a_km(burn_state, cfg))
        i_before_deg = float(osculating_i_deg(burn_state))
        normal_unit = np.cross(burn_state[:3], burn_state[3:])
        normal_unit /= np.linalg.norm(normal_unit)
        transverse_unit = np.cross(normal_unit, burn_state[:3] / np.linalg.norm(burn_state[:3]))
        times_s = np.linspace(0, period_s, settings["numerical_orbit_samples"])
        control = solve_ivp(rhs, (0, period_s), burn_state, t_eval=times_s, **solve_args)
        if not control.success:
            raise RuntimeError(control.message)
        sign = 1 if (sample // 2) % 2 == 0 else -1
        for component, direction, dv_key in (("tangential", transverse_unit, "numerical_dv_mps"),
                                             ("normal", normal_unit, "numerical_normal_dv_mps")):
            dv_mps = float(sign * rng.uniform(*settings[dv_key]))
            kicked_state = burn_state.copy()
            kicked_state[3:] += dv_mps / 1000 * direction
            post = solve_ivp(rhs, (0, period_s), kicked_state, t_eval=times_s, **solve_args)
            if not post.success:
                raise RuntimeError(post.message)
            record = {"sample": sample, "regime": regime, "impulse_type": component,
                      "a_before_km": a_before_km, "i_deg": i_before_deg,
                      "burn_epoch_s": float(node.t_events[0][0]), "u_deg": 0.0}
            if component == "tangential":
                analytic = float(gauss_da_km(a_before_km, dv_mps, cfg))
                instant = float(osculating_a_km(kicked_state, cfg) - a_before_km)
                delta = osculating_a_km(post.y.T, cfg) - osculating_a_km(control.y.T, cfg)
                integrated = float(np.trapezoid(delta, times_s) / period_s)
                record.update(dv_T_mps=dv_mps, analytic_da_km=analytic,
                              instantaneous_da_km=instant, integrated_mean_da_km=integrated)
            else:
                analytic = float(gauss_impulse(a_before_km, i_before_deg, 0.0, dv_N_mps=dv_mps, cfg=cfg)["di_deg"])
                instant = float(osculating_i_deg(kicked_state) - i_before_deg)
                delta = osculating_i_deg(post.y.T) - osculating_i_deg(control.y.T)
                integrated = float(np.trapezoid(delta, times_s) / period_s)
                record.update(dv_N_mps=dv_mps, analytic_di_deg=analytic,
                              instantaneous_di_deg=instant, integrated_mean_di_deg=integrated,
                              second_order_da_km=float(osculating_a_km(kicked_state, cfg) - a_before_km))
            record.update(instantaneous_relative_error=abs(instant / analytic - 1),
                          relative_error=abs(integrated / analytic - 1))
            records[component].append(record)
    result = _error_summary(records["tangential"] + records["normal"])
    result.update(n_samples=n_samples, n_impulse_checks=2 * n_samples, seed=seed,
                  method="DOP853 two-body + J2; pre-burn orbit; ascending-node T and N kicks; kicked-minus-control orbit averages",
                  tangential=_error_summary(records["tangential"]), normal=_error_summary(records["normal"]))
    return result
