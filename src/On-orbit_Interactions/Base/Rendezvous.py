import json
import numpy as np
from astropy import units as u
from astropy.constants import R_earth

from poliastro.bodies import Earth
from poliastro.twobody import Orbit
from poliastro.maneuver import Maneuver

def generate_rendezvous_data_and_json(template_path, output_path, initial_alt_km=600, phasing_alt_km=680, target_alt_km=700):
    """
    Generates realistic rendezvous data using poliastro and populates a JSON template.

    Args:
        template_path (str): Path to the JSON template file with placeholders.
        output_path (str): Path to save the populated JSON file.
        initial_alt_km (float): Initial altitude of Actor-B in kilometers.
        phasing_alt_km (float): Phasing orbit altitude in kilometers.
        target_alt_km (float): Target-A's altitude in kilometers.
    """
    # Define the orbits in poliastro
    orb_initial = Orbit.circular(
        attractor=Earth,
        alt=initial_alt_km * u.km
    )
    orb_phasing = Orbit.circular(
        attractor=Earth,
        alt=phasing_alt_km * u.km
    )
    orb_target = Orbit.circular(
        attractor=Earth,
        alt=target_alt_km * u.km
    )

    # 计算霍曼转移所需的速度变化
    def calculate_hohmann_dv(orbit1, orbit2):
        """计算霍曼转移的速度变化"""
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

    # 计算两次霍曼转移的速度变化
    dv1, dv2 = calculate_hohmann_dv(orb_initial, orb_phasing)
    dv3, dv4 = calculate_hohmann_dv(orb_phasing, orb_target)

    # 创建数据字典
    data = {
        "<initial_sma_km>": round(orb_initial.a.to(u.km).value, 2),
        "<phasing_sma_km>": round(orb_phasing.a.to(u.km).value, 2),
        "<target_sma_km>": round(orb_target.a.to(u.km).value, 2),
        "<dv1_mps>": round(dv1, 2),
        "<dv2_mps>": round(dv2, 2),
        "<dv3_mps>": round(dv3, 2),
        "<dv4_mps>": round(dv4, 2),
    }

    # Load the JSON template
    with open(template_path, 'r') as f:
        template_str = f.read()

    # Replace placeholders with calculated data
    for placeholder, value in data.items():
        template_str = template_str.replace(placeholder, str(value))

    # Save the new populated JSON file
    populated_json = json.loads(template_str)
    with open(output_path, 'w') as f:
        json.dump(populated_json, f, indent=2)

    print(f"Successfully generated populated JSON file at: {output_path}")
    print("\nGenerated Data:")
    for key, val in data.items():
        print(f"  {key.strip('<>').replace('_', ' ').title()}: {val}")


if __name__ == '__main__':
    # --- Instructions ---
    # 1. Save the JSON template above as 'rendezvous_template.json'.
    # 2. Make sure you have poliastro and astropy installed:
    #    pip install poliastro astropy
    # 3. Run this script.

    template_file = 'rendezvous.json'
    
    # Generate multiple question sets by calling the function in a loop
    for i in range(1, 4):
        # Slightly vary the parameters for each version
        initial_altitude = 600 + (i * 10)
        phasing_altitude = 680 + (i * 10)
        target_altitude = 700 + (i * 10)
        
        output_file = f'populated_rendezvous_scenario_{i}.json'

        print(f"\n--- Generating Scenario {i} ---")
        generate_rendezvous_data_and_json(
            template_path=template_file,
            output_path=output_file,
            initial_alt_km=initial_altitude,
            phasing_alt_km=phasing_altitude,
            target_alt_km=target_altitude
        )