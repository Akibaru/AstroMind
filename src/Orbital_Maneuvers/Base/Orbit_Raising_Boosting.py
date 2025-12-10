import numpy as np
from astropy import units as u
from poliastro.bodies import Earth
from poliastro.twobody import Orbit
from poliastro.maneuver import Maneuver

# 1. Define the decaying orbit of the combined stack
alt_p_before = 379 * u.km
alt_a_before = 381 * u.km
r_p_before = Earth.R + alt_p_before
r_a_before = Earth.R + alt_a_before
a_before = (r_p_before + r_a_before) / 2
ecc_before = (r_a_before - r_p_before) / (r_a_before + r_p_before)
orbit_before = Orbit.from_classical(
    attractor=Earth, a=a_before, ecc=ecc_before, inc=28.5 * u.deg,
    raan=0 * u.deg, argp=0 * u.deg, nu=0 * u.deg
)

# 2. Design a Hohmann transfer to a 500 km circular orbit
alt_final = 500 * u.km
r_final = Earth.R + alt_final
maneuver = Maneuver.hohmann(orbit_before, r_final)

# 3. Apply the full maneuver to get the final orbit
orbit_after = orbit_before.apply_maneuver(maneuver, intermediate=True)[-1]


# 4. Print results for JSON
print("\n--- 4. Orbit Raising/Boosting Data ---")
print("Pre-Maneuver State:")
print(f"  \"apogee_km\": {orbit_before.r_a.to_value(u.km) - Earth.R.to_value(u.km):.1f}, \"perigee_km\": {orbit_before.r_p.to_value(u.km) - Earth.R.to_value(u.km):.1f}")
print("Post-Maneuver State:")
print(f"  \"apogee_km\": {orbit_after.r_a.to_value(u.km) - Earth.R.to_value(u.km):.1f}, \"perigee_km\": {orbit_after.r_p.to_value(u.km) - Earth.R.to_value(u.km):.1f}")