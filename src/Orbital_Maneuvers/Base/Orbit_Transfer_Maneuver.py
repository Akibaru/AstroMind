import numpy as np
from astropy import units as u
from astropy.time import Time, TimeDelta
from poliastro.bodies import Earth
from poliastro.twobody import Orbit
from poliastro.twobody.propagation import CowellPropagator
from poliastro.twobody.perturbations import continuous_thrust

# 1. Define initial orbit
a_initial = 10000 * u.km
ecc_initial = 0.25 * u.one
orbit_initial = Orbit.from_classical(
    k=Earth.k, a=a_initial, ecc=ecc_initial, inc=7 * u.deg,
    raan=0 * u.deg, argp=0 * u.deg, nu=0 * u.deg
)

# 2. Define low-thrust acceleration (simulating electric propulsion)
# Thrust is aligned with the velocity vector (tangential)
f = 1e-7  # km/s^2 (a very small continuous acceleration)

def constant_tangential_thrust(t, state, k):
    v = state[3:]
    norm_v = np.linalg.norm(v)
    return continuous_thrust(t, state, k, f, v / norm_v)

# 3. Propagate the orbit over 14 days
# We'll get data for Day 0, Day 7, and Day 14
t_span = TimeDelta(np.linspace(0, 14, 3) * u.day)
propagator = CowellPropagator(f=constant_tangential_thrust)
results = propagator.propagate_many(orbit_initial, t_span)

print("\n--- 2. Orbit Transfer Maneuver Data ---")
for orb in results:
    print(f"Timestamp: {orb.epoch.iso}Z")
    print(f"  \"semi_major_axis_km\": {orb.a.to_value(u.km):.1f}, \"eccentricity\": {orb.ecc.to_value(u.one):.3f}")