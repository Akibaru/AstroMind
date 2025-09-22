import numpy as np
from astropy import units as u
from poliastro.bodies import Earth
from poliastro.twobody import Orbit
from poliastro.maneuver import Maneuver

# 1. Define pre-maneuver orbit with accumulated drift
a_before = 42163.95 * u.km
inc_before = 0.085 * u.deg
orbit_before = Orbit.from_classical(
    attractor=Earth,  
    a=a_before, 
    ecc=0.0001 * u.one, 
    inc=inc_before,
    raan=100 * u.deg, 
    argp=100 * u.deg, 
    nu=0 * u.deg
)

# 2. Design a maneuver with both normal (N-S) and tangential (E-W) components
# A typical N/S correction delta-v is much larger than E/W.
# Let's assume a delta-v of ~0.5 m/s in the normal direction and ~0.02 m/s tangentially.
delta_v = np.array([0, 0.02, 0.5]) * u.m / u.s  # [radial, tangential, normal]
maneuver = Maneuver.impulse(delta_v)

# 3. Apply maneuver
orbit_after = orbit_before.apply_maneuver(maneuver)

# 4. Print results for JSON
print("--- 1. Position Keeping Maneuver Data ---")
print("Pre-Maneuver State:")
print(f"  \"semi_major_axis_km\": {orbit_before.a.to_value(u.km):.2f}, \"inclination_deg\": {orbit_before.inc.to_value(u.deg):.3f}")
print("Post-Maneuver State:")
print(f"  \"semi_major_axis_km\": {orbit_after.a.to_value(u.km):.2f}, \"inclination_deg\": {orbit_after.inc.to_value(u.deg):.3f}")