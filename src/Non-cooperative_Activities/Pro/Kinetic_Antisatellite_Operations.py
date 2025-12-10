import numpy as np
import json
import os

def calculate_micro_kinetic_physics(particle_mass_mg, impact_velocity_kms, cloud_density_hits_per_m2, solar_array_area):
    """
    计算微颗粒云攻击的物理效应。
    Physics:
    1. Kinetic Energy per hit: E = 0.5 * m * v^2
       1 mg at 14 km/s -> 0.5 * 1e-6 * (14000)^2 = 98 Joules. (Bullet-like)
    2. Momentum per hit: p = m * v
       1e-6 * 14000 = 0.014 kg*m/s.
    3. Total Hits: N = Density * Area.
    4. Total Impulse delivered: J = N * p.
    5. Power Degradation: Empirical damage model.
       Each hit damages a cell or shatters coverglass.
       Assume damage factor proportional to hit density.
    """
    m_kg = particle_mass_mg * 1e-6
    v_ms = impact_velocity_kms * 1000.0
    
    # Single Particle Stats
    ke_joules = 0.5 * m_kg * v_ms**2
    momentum_single = m_kg * v_ms
    
    # Aggregate Stats
    total_hits = int(cloud_density_hits_per_m2 * solar_array_area)
    total_impulse = total_hits * momentum_single
    
    # Damage Modeling (Power Loss)
    # Assume critical damage density is 50 hits/m^2 to lose 50% power (shattered strings)
    # Simple exponential decay model: P_remaining = P_0 * exp(-k * density)
    damage_k = 0.02 
    power_remaining_ratio = np.exp(-damage_k * cloud_density_hits_per_m2)
    power_drop_percent = (1 - power_remaining_ratio) * 100
    
    # Disturbance Torque Estimation
    # Assume hits are asymmetric (e.g., concentrated on one wing due to aspect angle)
    # Lever arm ~ sqrt(Area)/2
    lever_arm = np.sqrt(solar_array_area) / 2.0
    # Torque Impulse = Impulse * Lever
    angular_impulse = total_impulse * lever_arm
    
    return total_hits, ke_joules, total_impulse, angular_impulse, power_drop_percent

def generate_asat_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 场景参数 (Physical Parameters) ---
    # Target
    sat_mass = np.random.randint(1000, 2000)
    array_area = np.random.uniform(20.0, 40.0) # m^2
    
    # The Attack: "The Sandblaster"
    # Retrograde cloud (14-15 km/s)
    v_impact = np.random.uniform(14.0, 15.0)
    
    # Particle size (grain of sand)
    m_grain = np.random.uniform(0.5, 2.0) # mg
    
    # Cloud Density (Heavy barrage)
    hits_density = np.random.randint(50, 150) # hits per m^2
    
    # Duration of transit through cloud
    transit_time = np.random.uniform(1.0, 5.0) # seconds
    
    # Physics
    hits, ke, impulse, ang_impulse, p_drop = calculate_micro_kinetic_physics(
        m_grain, v_impact, hits_density, array_area
    )
    
    # Observable Dynamics
    # Delta-omega (Spin rate change) approx Ang_Impulse / Inertia
    # Inertia approx 1/6 * m * L^2 (Simplified)
    I_sat = (1/6) * sat_mass * (array_area/2)**2 # Very rough
    delta_omega_deg_s = np.degrees(ang_impulse / I_sat)
    
    # --- 2. 构建文本 ---
    scen_name = f"The Sandblaster Attack (Variant {seed_id}: Micro-Kinetic)"
    
    background = (
        f"Target-Q (Mass: {sat_mass} kg) is a high-value synthetic aperture radar (SAR) satellite. "
        f"At T=0, the satellite was passing through the equatorial node. "
        f"Space Surveillance Network (SSN) reports NO detectable objects (Conjunction Data Message is empty) within 100km. "
        f"Suddenly, telemetry reports a catastrophic anomaly spanning multiple subsystems."
    )
    
    obs_summary = (
        f"Telemetry Logs (Event Duration: ~{transit_time:.1f}s):\n"
        f"1. Power System: Solar Array output current dropped INSTANTANEOUSLY by {p_drop:.1f}% and stabilized at this degraded level.\n"
        f"2. Attitude Control: Gyros recorded a massive, chaotic angular impulse train. "
        f"   - Net Spin Rate Change: {delta_omega_deg_s:.2f} deg/s induced over {transit_time:.1f}s.\n"
        f"   - High-Frequency vibration (Micro-jitter) saturated the IMU accelerometers > 500 Hz.\n"
        f"3. Thermal: Multi-Layer Insulation (MLI) temperatures on the ram-facing side spiked, suggesting shredding/degradation."
    )
    
    # --- 3. 生成 Ground Truth (CoT) ---
    gt_q1 = (
        f"Root Cause Isolation:\n"
        f"1. Internal Failure? A short circuit explains Power Drop, but CANNOT explain the massive Attitude Disturbance ({delta_omega_deg_s:.2f} deg/s) or MLI damage. -> Ruled out.\n"
        f"2. Natural Micrometeoroid? These are single-point events. The probability of {hits} simultaneous independent meteoroid strikes occurring within {transit_time} seconds is statistically zero. -> Ruled out.\n"
        f"3. External Kinetic Event? The simultaneity of 'Surface Damage' (Power/MLI) and 'Momentum Transfer' (Attitude) confirms an external physical interaction with a high-flux stream of matter."
    )
    
    gt_q2 = (
        f"Projectile Characterization:\n"
        f"1. SSN Invisibility: The lack of radar tracking implies the impactors are below the detection threshold (< 5-10 cm).\n"
        f"2. Energy/Damage Analysis: A {p_drop:.1f}% power loss implies thousands of localized impact sites (cratering) on the solar cells.\n"
        f"3. Impulse Analysis: The net disturbance implies a coherent momentum wave.\n"
        f"Conclusion: The satellite passed through a dense cloud of micro-particles (sub-millimeter size). \n"
        f"Energy per hit (1mg @ 14km/s) $\\approx 100$ Joules (lethal to glass/electronics). \n"
        f"Total hits $\\approx {hits}$. This is a 'Shotgun' or 'Sandblaster' style attack."
    )
    
    gt_q3_answer = (
        f"This pattern characterizes a 'Micro-Kinetic Cloud' Attack.\n"
        f"Unlike a direct-ascent missile which creates a single large debris event, this attack uses a retrograde carrier to release a canister of sand or pellets.\n"
        f"Tactical Advantage: \n"
        f"1. Stealth: The cloud is invisible to current early warning radars.\n"
        f"2. Deniability: It mimics 'environmental degradation' or 'sudden failure' to the untrained eye.\n"
        f"3. Mission Kill: It disables the sensor (optics/power) without fragmenting the satellite, minimizing long-term debris tracking political fallout."
    )

    # --- 4. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"NONCOOP-ASAT-KINETIC-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "Non-cooperative Activities",
            "subcategory": "Kinetic Antisatellite Operations",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Hypervelocity Impact Physics", "Attribution of Anomalies", "Momentum Transfer", "SSN Detection Limits"],
            "tags": ["Micro-Kinetic", "Stealth ASAT", "Power Degradation", "Attitude Jitter"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Target-Q",
                    "role": "Victim",
                    "status": "Mission degraded"
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": "T_event",
                    "event_code": "MULTI_DOMAIN_FAILURE",
                    "parameters": {
                        "SSN_Track": "None",
                        "Power_State": f"-{p_drop:.1f}% Drop",
                        "Dynamics_State": "Tumbling / High Vibration"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"ASAT_Q1_AnomalyCorrelation_{seed_id:03d}",
                    "cognitive_skill": "Multi-Physics Diagnosis",
                    "question_text": "Analyze the simultaneity of the Power System failure and the Attitude Control disturbance. Can a purely internal electrical failure (e.g., short circuit) explain the observed angular rate change of {delta_omega_deg_s:.2f} deg/s? Justify using conservation of angular momentum.",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"ASAT_Q2_ThreatProfile_{seed_id:03d}",
                    "cognitive_skill": "Inverse Forensics",
                    "question_text": f"Given that the Space Surveillance Network (radar limit ~10cm) saw nothing, and the damage affected {p_drop:.1f}% of the array area in {transit_time} seconds, estimate the likely size and density of the impactors. Are they single large objects or a cloud of micro-particles?",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"ASAT_Q3_TacticalUtility_{seed_id:03d}",
                    "cognitive_skill": "Strategic Reasoning",
                    "question_text": "From a military strategic perspective, why would an adversary choose this specific mode of attack (Micro-Kinetic Cloud) over a traditional direct-ascent missile? Focus on detection and political attribution.",
                    "type": "single_choice_with_reasoning",
                    "choices": [
                        "A. Because sand is cheaper than missiles.",
                        "B. To achieve 'Plausible Deniability' and evade early warning radar detection.",
                        "C. To ensure the target is completely vaporized.",
                        "D. To increase the target's orbital altitude."
                    ],
                    "ground_truth": ["B"],
                    "reasoning_focus": "A missile launch is immediately detected and attributed (IR launch signature). A micro-particle cloud released from a co-orbital or pre-positioned asset is invisible to radar (Rayleigh scattering limit) and leaves the satellite intact but functionally dead ('Mission Kill'). This makes it extremely difficult for the victim to definitively prove an attack occurred versus a natural anomaly, delaying retaliation."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "NonCoop_ASAT_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level Kinetic ASAT scenarios...")
    
    for i in range(1, 6):
        data = generate_asat_scenario(seed_id=i)
        
        filename = f"ASAT_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Power Drop: {data['observation_data']['sequence'][0]['parameters']['Power_State']})")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")