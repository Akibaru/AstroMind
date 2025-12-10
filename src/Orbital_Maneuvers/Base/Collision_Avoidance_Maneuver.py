import numpy as np
from astropy import units as u
from poliastro.bodies import Earth
from poliastro.twobody import Orbit
from poliastro.maneuver import Maneuver

# 1. Define pre-maneuver orbit
orbit_before = Orbit.from_classical(
    attractor=Earth, a=6928.1 * u.km, ecc=0.001 * u.one, inc=97.400 * u.deg,
    raan=150.000 * u.deg, argp=0 * u.deg, nu=0 * u.deg
)

# 2. Design a primarily cross-track (normal) maneuver
# A delta-v of ~0.3 m/s in the normal direction will cause a noticeable inc/raan change
delta_v = np.array([0.01, 0.01, 0.3]) * u.m / u.s  # [radial, tangential, normal]
maneuver = Maneuver.impulse(delta_v)

# 3. Apply maneuver
orbit_after = orbit_before.apply_maneuver(maneuver)

# 4. Print results for JSON
print("\n--- 3. Collision Avoidance Maneuver Data ---")
print("Pre-Maneuver State:")
print(f"  \"semi_major_axis_km\": {orbit_before.a.to_value(u.km):.1f}, \"inclination_deg\": {orbit_before.inc.to_value(u.deg):.3f}, \"raan_deg\": {orbit_before.raan.to_value(u.deg):.3f}")
print("Post-Maneuver State:")
print(f"  \"semi_major_axis_km\": {orbit_after.a.to_value(u.km):.1f}, \"inclination_deg\": {orbit_after.inc.to_value(u.deg):.3f}, \"raan_deg\": {orbit_after.raan.to_value(u.deg):.3f}")