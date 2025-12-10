import numpy as np
from astropy import units as u
from poliastro.bodies import Earth
from poliastro.twobody import Orbit
from poliastro.maneuver import Maneuver

# 1. Define initial parking orbit
orbit_before = Orbit.from_classical(
    attractor=Earth, a=6928.1 * u.km, ecc=0.001 * u.one, inc=53 * u.deg,
    raan=10 * u.deg, argp=10 * u.deg, nu=0 * u.deg
)

# 2. Design a retrograde burn to lower the orbit by 10 km
# This will increase its angular velocity to 'lap' other satellites
target_a = 6918.1 * u.km
# We can use Hohmann, but just the first burn
hohmann = Maneuver.hohmann(orbit_before, target_a)
first_burn = hohmann[0]  # This is a tuple (time, delta_v)
maneuver = Maneuver.impulse(first_burn[1])


# 3. Apply maneuver
orbit_after = orbit_before.apply_maneuver(maneuver)

# 4. Print results for JSON
print("\n--- 5. Constellation Deployment/Phasing Data ---")
print("Pre-Maneuver State:")
print(f"  \"semi_major_axis_km\": {orbit_before.a.to_value(u.km):.1f}")
print("Post-Maneuver State:")
print(f"  \"semi_major_axis_km\": {orbit_after.a.to_value(u.km):.1f}")