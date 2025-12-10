import numpy as np
import json
import os

def calculate_nodal_precession_rate(semi_major_axis_km, inclination_deg, ecc=0.0):
    """
    计算 J2 引起的升交点进动率 (Nodal Precession Rate)
    dOmega/dt = -1.5 * n * J2 * (Re/a)^2 * cos(i) / (1-e^2)^2
    返回单位: degrees/day
    """
    # Constants
    mu = 398600.4418   # km^3/s^2
    Re = 6378.137      # km
    J2 = 0.00108263
    
    # Mean motion (rad/s)
    n = np.sqrt(mu / semi_major_axis_km**3)
    
    # Precession rate (rad/s)
    term1 = -1.5 * n * J2
    term2 = (Re / semi_major_axis_km)**2
    term3 = np.cos(np.deg2rad(inclination_deg))
    term4 = (1 - ecc**2)**2
    
    dOmega_dt_rad_s = (term1 * term2 * term3) / term4
    
    # Convert to deg/day
    dOmega_dt_deg_day = np.rad2deg(dOmega_dt_rad_s) * 86400.0
    
    return dOmega_dt_deg_day

def generate_constellation_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 场景参数随机化 ---
    # Attacker Constellation (Low Orbit)
    attacker_parking_alt = np.random.randint(300, 400) # km
    attacker_inc = 53.0 # Starlink-like
    
    # Target HVA (High Orbit)
    target_alt = np.random.randint(1000, 1200) # km
    target_inc = attacker_inc # 共面拦截的前提是倾角一致（或接近）
    
    # 初始 RAAN 差异 (Attacker 需要漂移的角度)
    # 比如 Target 在 RAAN = 50度，Attacker 发射到了 RAAN = 0度
    delta_raan_needed = np.random.randint(20, 60) # degrees
    
    # --- 2. 物理计算 (Ground Truth) ---
    R_earth = 6378.0
    a_parking = R_earth + attacker_parking_alt
    a_target = R_earth + target_alt
    
    # 计算两个高度的进动率
    rate_parking = calculate_nodal_precession_rate(a_parking, attacker_inc)
    rate_target = calculate_nodal_precession_rate(a_target, target_inc)
    
    # 相对进动率 (Relative Precession Rate)
    # 停泊轨道的卫星相对于目标轨道的漂移速度
    relative_rate = rate_parking - rate_target # deg/day
    
    # 计算需要的拦截时间 (Days to Intercept)
    # Time = Delta_RAAN / Relative_Rate
    # 注意方向：因为是 retrograde drift (for i < 90)，rate 是负的。
    # 这里我们只取绝对值计算“相遇时间”
    days_to_match = abs(delta_raan_needed / relative_rate)
    
    # 观测数据生成
    # 假设现在是 T+10天，卫星依然滞留在 Parking Orbit
    current_day = 10
    observed_raan_drift = rate_parking * current_day
    
    # 剧本构造
    scen_name = f"The Rogue Walker Node (Variant {seed_id}: {attacker_parking_alt}km Hold)"
    
    # --- 3. 构建 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"BHV-OM-CONST-DEPLOY-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "Non-cooperative and Special Events",
            "subcategory": "Constellation Deployment",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Differential Nodal Precession", "Walker Constellation Phasing", "Failure Mode Analysis"],
            "tags": ["LEO", "J2 Perturbation", "ASAT Prepositioning"]
        },
        "scenario_definition": {
            "background_summary": f"MegaConstellation-Alpha is deploying a batch of 60 satellites into a Walker Delta pattern at {target_alt} km, {target_inc}° Inclination. The launch injection was into a parking orbit at {attacker_parking_alt} km. 59 satellites have successfully raised their orbits. One satellite, 'Sat-X', declared a propulsion failure and remains stranded in the {attacker_parking_alt} km parking orbit.",
            "actors": [
                {
                    "actor_id": "Sat-X",
                    "name": "Alpha-Node-42 (Failed)",
                    "status": "Stuck in Parking Orbit",
                    "orbit": f"{attacker_parking_alt} km, {attacker_inc}°"
                },
                {
                    "actor_id": "Target-HVA",
                    "name": "SecureCom-1 (High Value Asset)",
                    "orbit": f"{target_alt} km, {target_inc}°"
                }
            ],
            "intelligence_context": f"Target-HVA is currently in a different orbital plane with a RAAN separation of {delta_raan_needed:.1f}° from the Alpha launch injection plane."
        },
        "observation_data": {
            "summary": f"Sat-X has maintained a stable altitude of {attacker_parking_alt} km for {days_to_match:.1f} days (projected). The operator claims it is passive debris due to failure.",
            "sequence": [
                {
                    "timestamp": "T+0",
                    "event_code": "INJECTION",
                    "description": f"Launch injection at {attacker_parking_alt} km. RAAN differential to Target-HVA: {delta_raan_needed:.1f}°."
                },
                {
                    "timestamp": "Current",
                    "event_code": "STAGNATION",
                    "description": "Sat-X remains at parking altitude. Propulsion system inactive."
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"CONST_Q1_Physics_{seed_id:03d}",
                    "cognitive_skill": "Orbital Dynamics Calculation",
                    "question_text": f"Calculate the Nodal Precession Rate ($\dot{{\Omega}}$) for Sat-X at {attacker_parking_alt} km and Target-HVA at {target_alt} km (Inc {attacker_inc}°). What is the relative precession rate? Based on this, how many days will it take for Sat-X's orbital plane to drift into alignment (RAAN match) with Target-HVA?",
                    "type": "open_ended",
                    "expected_answer": f"Physics Analysis:\n1. Precession Rate (Parking): At {attacker_parking_alt} km, J2 effect causes RAAN drift of approx {rate_parking:.4f} deg/day.\n2. Precession Rate (Target): At {target_alt} km, RAAN drift is approx {rate_target:.4f} deg/day.\n3. Relative Rate: The differential drift is {abs(relative_rate):.4f} deg/day.\n4. Convergence Time: To cover the {delta_raan_needed:.1f}° gap, it will take exactly {days_to_match:.1f} days.\nConclusion: The 'stuck' altitude creates a perfect phasing intercept geometry."
                },
                {
                    "question_id": f"CONST_Q2_Intent_{seed_id:03d}",
                    "cognitive_skill": "Strategic Intent Inference",
                    "question_text": f"The operator claims Sat-X is a 'failed' satellite stuck in parking orbit. However, physics calculation in Q1 predicts a RAAN match with Target-HVA in exactly {days_to_match:.1f} days. Is this a coincidence? Evaluate the likelihood of this being a passive failure vs. an active ASAT prepositioning.",
                    "type": "single_choice_with_reasoning",
                    "choices": [
                        "A. Passive Failure: It is common for failed satellites to drift into other planes randomly.",
                        "B. Active Prepositioning: The specific parking altitude is 'tuned' to maximize the relative drift rate to intercept a specific high-value target.",
                        "C. Debris Generation: The intent is to create a debris cloud at the lower altitude.",
                        "D. Sensor Calibration: The satellite is a calibration target."
                    ],
                    "ground_truth": ["B"],
                    "reasoning_focus": "Random failures do not result in precise RAAN synchronization windows with strategic assets. The probability of a random failure occurring at exactly the altitude required to phase-match a specific target within a tactical timeframe is statistically negligible. The 'failure' serves as a cover story to allow the satellite to drift across planes without raising alarms (as 'dead' objects are expected to drift)."
                },
                {
                    "question_id": f"CONST_Q3_Forensics_{seed_id:03d}",
                    "cognitive_skill": "Anomaly Detection",
                    "question_text": "If Sat-X were truly a 'failed' satellite with no propulsion, what secondary orbital signature would distinguish it from a 'controlled drift' operation, and how could we detect it?",
                    "type": "open_ended",
                    "expected_answer": "Forensic Signature: Atmospheric Drag Decay.\nAt the low parking altitude of {attacker_parking_alt} km, a truly passive object should show a noticeable decay in semi-major axis (altitude loss) over {days_to_match:.1f} days due to drag. If Sat-X maintains a constant semi-major axis (exactly {attacker_parking_alt} km) while 'drifting' in RAAN, it proves it is performing 'Drag Make-up' maneuvers. This contradiction (station-keeping altitude while claiming propulsion failure) reveals the deception."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    # Create directory
    output_dir = "Constellation_Deployment_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level Constellation scenarios...")
    
    for i in range(1, 6):
        data = generate_constellation_scenario(seed_id=i)
        
        filename = f"Constellation_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Targeting HVA in {data['scenario_definition']['intelligence_context'].split(' ')[-2]} days)")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")