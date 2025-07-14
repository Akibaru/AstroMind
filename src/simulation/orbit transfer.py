import numpy as np
from astropy import units as u
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

from poliastro.bodies import Earth
from poliastro.twobody import Orbit
from poliastro.maneuver import Maneuver

# 1. Define Initial and Final Orbits (Unchanged)
orb_initial = Orbit.circular(Earth, alt=800 * u.km)
r_final = Earth.R + 1650 * u.km
orb_final = Orbit.circular(Earth, alt=1650 * u.km)

# 2. Calculate the Hohmann Transfer (Unchanged)
hohmann_maneuver = Maneuver.hohmann(orb_initial, r_final)
total_dv = hohmann_maneuver.get_total_cost()
print(f"Total Delta-V for Hohmann transfer: {total_dv:.5f}")

# 3. Apply the maneuver to get the transfer orbit (Unchanged)
orb_transfer, _ = orb_initial.apply_maneuver(hohmann_maneuver, intermediate=True)

# 4. Manually Create the Visualization with Matplotlib
print("\nBypassing poliastro.plotting and creating plot manually with Matplotlib...")

# Create a figure and axes for our plot
fig, ax = plt.subplots(figsize=(10, 10))
ax.set_aspect('equal') # Ensure the plot is circular and not elliptical

# Get the plotting data for each orbit using the .sample() method
rr_initial = orb_initial.sample()
rr_transfer = orb_transfer.sample()
rr_final = orb_final.sample()

# Plot the orbit paths
ax.plot(rr_initial.x.to_value(u.km), rr_initial.y.to_value(u.km), label="Initial Orbit (800 km)")
ax.plot(rr_transfer.x.to_value(u.km), rr_transfer.y.to_value(u.km), linestyle="--", label="Hohmann Transfer Orbit")
ax.plot(rr_final.x.to_value(u.km), rr_final.y.to_value(u.km), label="Final Orbit (850 km)")

# Plot the Earth in the center
earth_radius = Earth.R.to_value(u.km)
earth_circle = Circle((0, 0), earth_radius, color='dodgerblue', alpha=0.8, label='Earth')
ax.add_patch(earth_circle)

# Mark the maneuver points
# First impulse point
dv1_point = orb_initial.sample(1)
ax.scatter(dv1_point.x.to_value(u.km), dv1_point.y.to_value(u.km), color='red', s=100, marker='X', label="Δv₁ Impulse")
# Second impulse point (at 180 degrees on the transfer orbit)
dv2_point = orb_transfer.propagate(orb_transfer.period / 2).sample(1)
ax.scatter(dv2_point.x.to_value(u.km), dv2_point.y.to_value(u.km), color='purple', s=100, marker='X', label="Δv₂ Impulse")

# Finalize and show the plot
ax.set_title("Hohmann Transfer: 800 km to 1650 km", fontsize=16)
ax.set_xlabel("X (km)", fontsize=12)
ax.set_ylabel("Y (km)", fontsize=12)
ax.legend(loc='upper right')
ax.grid(True, linestyle='--')

# This will open a standard Matplotlib window with the plot
plt.show()

print("Visualization window displayed successfully.")