import pandas as pd
from datetime import datetime, timedelta
import numpy as np

# Astropy
from astropy.time import Time
from astropy import units as u

# Poliastro
from poliastro.bodies import Earth
from poliastro.twobody import Orbit

# Skyfield
from skyfield.api import Loader, wgs84
from skyfield.positionlib import Geocentric
from skyfield import constants

# --- 1. Define Orbit Parameters (unchanged) ---
a = Earth.R + 800 * u.km
ecc = 0.001 * u.one
inc = 98.6 * u.deg
raan = 0 * u.deg
argp = 0 * u.deg
nu = 0 * u.deg

epoch_dt = datetime(2025, 7, 10, 12, 0, 0)
epoch = Time(epoch_dt)

duration_days = 3
time_step_seconds = 60

# --- 2. Propagate Orbit with Poliastro (unchanged) ---
sso_orbit = Orbit.from_classical(
    attractor=Earth, a=a, ecc=ecc, inc=inc, raan=raan, argp=argp, nu=nu, epoch=epoch,
)

time_points = Time(
    [epoch_dt + timedelta(seconds=s) for s in range(0, int(duration_days * 24 * 3600), time_step_seconds)]
)

print(f"Generating ephemeris from {epoch_dt} to {epoch_dt + timedelta(days=duration_days)}...")
print(f"Total points: {len(time_points)} (Propagating step-by-step).")

r_list = []
for t in time_points:
    propagated_orbit = sso_orbit.propagate(t)
    r_list.append(propagated_orbit.r)

# --- FIX #1: Remove the transpose (.T) to keep the shape as (3, N) ---
r_gcrs_km = np.array([vec.to_value(u.km) for vec in r_list]).T

# --- 3. Coordinate Conversion with Skyfield (unchanged) ---
load = Loader('~/skyfield-data', verbose=False)
ts = load.timescale()

print("Converting coordinates (using Skyfield v1.53 vectorized method)...")

skyfield_times = ts.from_astropy(time_points)

r_au = r_gcrs_km / constants.AU_KM
satellite_geocentric = Geocentric(r_au, t=skyfield_times)

lat, lon = wgs84.latlon_of(satellite_geocentric)
alt = wgs84.height_of(satellite_geocentric)

print("Conversion complete.")

# --- 4. Save to CSV (Corrected for the new array shape) ---
# --- FIX #2: Access data using the correct index for a (3, N) shape ---
df = pd.DataFrame({
    'Timestamp_UTC': time_points.to_datetime(),
    'GCRS_X_km': r_gcrs_km[0], # First row is all X values
    'GCRS_Y_km': r_gcrs_km[1], # Second row is all Y values
    'GCRS_Z_km': r_gcrs_km[2], # Third row is all Z values
    'Latitude_deg': lat.degrees,
    'Longitude_deg': lon.degrees,
    'Altitude_km': alt.km
})

df.set_index('Timestamp_UTC', inplace=True)
output_filename = 'sso_800km_ephemeris_final.csv'
df.to_csv(output_filename)

print(f"\nEphemeris data successfully saved to: {output_filename}")
print("\nFile preview:")
print(df.head())