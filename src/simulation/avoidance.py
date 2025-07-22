import numpy as np
import pandas as pd

from astropy import units as u
from astropy.time import Time
from poliastro.bodies import Earth
from poliastro.twobody import Orbit
from poliastro.maneuver import Maneuver


def run_maneuver_simulation():
    """
    Simulates 'Observer-1' satellite's emergency maneuver and generates an ephemeris.
    """
    # 1. Define Initial Orbit (Observer-1)
    # An equatorial orbit (inc=0) lies purely in the x-y plane.
    alt = 550 * u.km
    a = Earth.R + alt
    ecc = 0 * u.one
    inc = 0 * u.deg  # Z-axis values will be 0
    raan = 0 * u.deg
    argp = 0 * u.deg
    nu = 0 * u.deg

    epoch = Time("2025-07-21 12:00:00", scale="utc")  # T-12h

    orb_initial = Orbit.from_classical(
        attractor=Earth, a=a, ecc=ecc, inc=inc, raan=raan, argp=argp, nu=nu, epoch=epoch,
    )

    # 2. Define the Avoidance Maneuver
    dv_vec = [0, 0, 100.0] * u.m / u.s
    maneuver_time_offset = 6 * u.hour  # T-6h
    maneuver = Maneuver((maneuver_time_offset, dv_vec))
    orb_after_maneuver = orb_initial.apply_maneuver(maneuver)

    # --- LOGIC CORRECTION: TWO-PHASE PROPAGATION ---

    # == PHASE 1: Propagate PRE-maneuver orbit ==
    print("Phase 1: Propagating pre-maneuver orbit (first 6 hours)...")
    t_span_pre = np.arange(0, 6 * 3600, 60) * u.s
    r_pre_list, v_pre_list = [], []
    for time_step in t_span_pre:
        propagated_orbit = orb_initial.propagate(time_step)
        r_pre_list.append(propagated_orbit.r)
        v_pre_list.append(propagated_orbit.v)

    # == PHASE 2: Propagate POST-maneuver orbit ==
    print("Phase 2: Propagating post-maneuver orbit (next 18 hours)...")
    # The first point of the post-maneuver phase is the maneuver itself (time_step=0)
    t_span_post = np.arange(0, 18 * 3600 + 60, 60) * u.s
    r_post_list, v_post_list = [], []
    for time_step in t_span_post:
        propagated_orbit = orb_after_maneuver.propagate(time_step)
        r_post_list.append(propagated_orbit.r)
        v_post_list.append(propagated_orbit.v)

    print("Propagation complete.")

    # Combine the results from both phases
    r_vectors = u.Quantity(r_pre_list + r_post_list)
    v_vectors = u.Quantity(v_pre_list + v_post_list)

    # Create the full time array for the CSV file
    full_t_span = np.arange(0, 24 * 3600 + 60, 60) * u.s
    epochs = epoch + full_t_span

    # 4. Format and Save to CSV
    df_final_ephemeris = pd.DataFrame({
        'time_utc': epochs.to_value('iso'),
        'x_km': r_vectors[:, 0].to(u.km),
        'y_km': r_vectors[:, 1].to(u.km),
        'z_km': r_vectors[:, 2].to(u.km),
        'vx_km_s': v_vectors[:, 0].to(u.km / u.s),
        'vy_km_s': v_vectors[:, 1].to(u.km / u.s),
        'vz_km_s': v_vectors[:, 2].to(u.km / u.s),
    })

    output_filename = "observer_1_ephemeris.csv"
    df_final_ephemeris.to_csv(output_filename, index=False, float_format='%.9f')

    print(f"\nSuccessfully generated ephemeris file: {output_filename}")
    print("File preview (first 5 rows):")
    print(df_final_ephemeris.head())
    print("\nData around the maneuver point (index 360):")
    # Note: The maneuver happens *between* index 359 and 360
    print(df_final_ephemeris.iloc[358:363])


if __name__ == '__main__':
    run_maneuver_simulation()