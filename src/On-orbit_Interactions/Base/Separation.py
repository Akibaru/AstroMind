import json
import numpy as np
from astropy import units as u
from poliastro.bodies import Earth
from poliastro.twobody import Orbit
from poliastro.maneuver import Maneuver

def calculate_hohmann_transfer(orbit1, orbit2):
    """
    计算霍曼转移所需的速度变化
    
    Args:
        orbit1: 初始轨道
        orbit2: 目标轨道
    
    Returns:
        tuple: (第一次速度变化量, 第二次速度变化量) 单位：m/s
    """
    # 获取轨道半长轴
    r1 = orbit1.a
    r2 = orbit2.a
    
    # 计算转移轨道
    a_transfer = (r1 + r2) / 2
    
    # 计算初始和终末圆轨道的速度
    v1 = np.sqrt(Earth.k / r1)
    v2 = np.sqrt(Earth.k / r2)
    
    # 计算转移轨道在近地点和远地点的速度
    v_trans_p = np.sqrt(Earth.k * (2/r1 - 1/a_transfer))
    v_trans_a = np.sqrt(Earth.k * (2/r2 - 1/a_transfer))
    
    # 计算两次速度变化
    dv1 = abs(v_trans_p - v1)
    dv2 = abs(v2 - v_trans_a)
    
    return dv1.to(u.m/u.s).value, dv2.to(u.m/u.s).value

def generate_separation_data_and_json(template_path, output_path, sma_change_km=-20):
    """
    Generates realistic data for a post-separation formation-flying maneuver
    and populates a JSON template.

    Args:
        template_path (str): Path to the JSON template file with placeholders.
        output_path (str): Path to save the populated JSON file.
        sma_change_km (float): The change in semi-major axis in kilometers.
                               A negative value lowers the orbit.
    """
    # 1. Define the initial GEO orbit
    GEO_ALTITUDE = 35786 * u.km
    orb_initial = Orbit.circular(Earth, alt=GEO_ALTITUDE)

    # 2. Define the final orbit
    final_sma = orb_initial.a + sma_change_km * u.km
    orb_final = Orbit.from_classical(
        Earth,
        a=final_sma,
        ecc=0 * u.one,
        inc=orb_initial.inc,
        raan=0 * u.deg,
        argp=0 * u.deg,
        nu=0 * u.deg
    )

    # 3. Calculate the Hohmann transfer using our new function
    dv1, dv2 = calculate_hohmann_transfer(orb_initial, orb_final)

    # 4. Calculate the relative drift rate in degrees per day
    period_initial = orb_initial.period.to(u.day).value
    period_final = orb_final.period.to(u.day).value
    # Drift rate is the difference in revolutions per day, converted to degrees
    drift_rate_deg_per_day = (1/period_final - 1/period_initial) * 360

    # 5. Prepare data dictionary for JSON population
    data = {
        "<initial_sma_km>": round(orb_initial.a.to(u.km).value, 2),
        "<final_sma_km>": round(orb_final.a.to(u.km).value, 2),
        "<dv1_mps>": round(dv1, 3),
        "<dv2_mps>": round(dv2, 3),
        "<drift_rate>": round(drift_rate_deg_per_day, 3)
    }

    # 6. Load template, replace placeholders, and save the new file
    try:
        with open(template_path, 'r', encoding='utf-8') as f:
            template_str = f.read()
    except FileNotFoundError:
        print(f"Error: Template file not found at '{template_path}'")
        return

    for placeholder, value in data.items():
        template_str = template_str.replace(str(placeholder), str(value))

    populated_json = json.loads(template_str)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(populated_json, f, indent=2, ensure_ascii=False)

    print(f"Successfully generated populated JSON file: {output_path}")
    print("\n--- Generated Data ---")
    for key, val in data.items():
        print(f"  {key}: {val}")

if __name__ == '__main__':
    # --- Instructions for use ---
    # 1. Save the JSON template above as 'Separation.json'.
    # 2. Make sure you have poliastro and astropy installed:
    #    pip install poliastro astropy
    # 3. Run this script. It will generate 3 versions with slightly different parameters.

    template_file = 'Separation.json'

    for i in range(1, 4):
        # Create slightly different scenarios
        sma_delta = -15 - (i * 5) # e.g., -20, -25, -30 km change
        output_file = f'Separation_Scenario_{i}.json'

        print(f"\n--- Generating Scenario {i} (SMA change: {sma_delta} km) ---")
        generate_separation_data_and_json(
            template_path=template_file,
            output_path=output_file,
            sma_change_km=sma_delta
        )