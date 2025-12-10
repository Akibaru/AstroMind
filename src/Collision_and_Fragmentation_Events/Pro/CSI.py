import numpy as np
import json
import os

def simulate_fragmentation_event(parent_mass, parent_alt_km):
    """
    Simulate a fragmentation event physics (Collision vs Explosion).
    
    Physics:
    1. Parent Orbit Velocity (Circular): v = sqrt(mu / r)
    2. Event:
       - Explosion: Delta_V is random, isotropic, mean ~ 0. Spread low.
       - Collision: Delta_V has a bias (Momentum Transfer). Spread high.
    
    We simulate a 'Head-on Collision' (Retrograde Impact) which is the standard ASAT scenario.
    This imparts a negative Delta-V to the Center of Mass (CoM), lowering the average period.
    """
    mu = 398600.4418 # km^3/s^2
    R_earth = 6378.137 # km
    r_parent = R_earth + parent_alt_km
    v_parent = np.sqrt(mu / r_parent) # km/s
    
    # --- The Hidden Projectile (The "Ghost") ---
    # A small kinetic kill vehicle (KKV) or debris
    proj_mass = np.random.uniform(5.0, 20.0) # kg
    rel_velocity = np.random.uniform(10.0, 14.0) # km/s (Hypervelocity, retrograde)
    
    # Momentum Transfer Calculation
    # Assume inelastic collision for the debris cloud centroid estimation (Energy creates heat/fragments)
    # Conservation of Momentum: M*V + m*(-v_rel) = (M+m)*V_new
    # Actually, let's look at the Delta-V imparted to the system.
    momentum_sys_initial = parent_mass * v_parent - proj_mass * (rel_velocity - v_parent) # if rel is closing speed
    # Simplified: Impulse J = - proj_mass * rel_velocity (Retrograde hit)
    delta_v_system = -(proj_mass * rel_velocity) / (parent_mass + proj_mass) # km/s (Negative means braking)
    
    v_cloud_centroid = v_parent + delta_v_system
    
    # --- Debris Cloud Generation (Gabbard Stats) ---
    # NASA Breakup Model (Simplified): Characteristic Velocity (Lc)
    # Collision produces significantly higher spread than explosion.
    # Spread sigma ~ 0.1 * rel_velocity for light fragments
    dv_spread_sigma = np.random.uniform(0.3, 0.6) # km/s (Huge spread!)
    
    # Convert Velocity Spread to Period/Altitude Spread
    # Vis-Viva: v^2 = mu(2/r - 1/a) => 1/a = 2/r - v^2/mu
    # We calculate the Apogee/Perigee of the 'fastest' fragment to define the Gabbard Arm
    v_frag_max = v_cloud_centroid + 3 * dv_spread_sigma
    a_frag_max = 1.0 / (2/r_parent - v_frag_max**2/mu)
    
    # Period Calculation: T = 2*pi * sqrt(a^3/mu)
    T_parent = 2 * np.pi * np.sqrt(r_parent**3 / mu)
    T_cloud_mean = 2 * np.pi * np.sqrt((1/(2/r_parent - v_cloud_centroid**2/mu))**3 / mu)
    
    # Observable Data
    period_shift = T_cloud_mean - T_parent # seconds (Should be negative)
    max_apogee_km = a_frag_max * (1 + 0.1) - R_earth # Approx highest point
    
    return {
        "v_parent": v_parent,
        "delta_v_impact": delta_v_system * 1000, # m/s
        "proj_mass": proj_mass,
        "proj_v": rel_velocity,
        "T_parent": T_parent,
        "period_shift": period_shift,
        "dv_spread": dv_spread_sigma * 1000 # m/s
    }

def generate_collision_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 场景参数 ---
    parent_mass = np.random.randint(800, 1500) # kg
    parent_alt = np.random.randint(700, 900) # km (LEO, crowded)
    
    # Simulate the physics
    phys = simulate_fragmentation_event(parent_mass, parent_alt)
    
    # Format numbers
    dv_centroid = np.round(abs(phys['delta_v_impact']), 2) # m/s
    spread_max = np.round(phys['dv_spread'], 0) # m/s
    period_drop = np.round(abs(phys['period_shift']), 1) # seconds
    
    # --- 2. 构建文本 ---
    scen_name = f"The Retrograde Ghost (Variant {seed_id}: Gabbard Asymmetry)"
    
    background = (
        f"Target-L (Mass: {parent_mass} kg) was a defunct meteorological satellite in a {parent_alt} km circular LEO. "
        f"At T=0, the Space Surveillance Network (SSN) detected a catastrophic fragmentation event. "
        f"The operator suggests the cause was a 'Battery Pressure Vessel Rupture' due to thermal cycling, "
        f"citing similar events in this bus series. No missile launch was detected."
    )
    
    obs_summary = (
        f"Debris Cloud Cataloging (T+24h):\n"
        f"1. Tracked Fragments: > 500 pieces.\n"
        f"2. Gabbard Diagram Analysis:\n"
        f"   - Pinch Point Altitude: ~{parent_alt} km (Matches parent).\n"
        f"   - Shape: Distinct 'V' shape, but asymmetric.\n"
        f"   - Velocity Spread (Max Delta-V): Fragments detected with ejection velocities up to {spread_max} m/s relative to parent.\n"
        f"3. Cloud Centroid Dynamics:\n"
        f"   - The mean orbital period of the debris cloud is {period_drop} seconds SHORTER than the original parent orbit.\n"
        f"   - This corresponds to a mean semi-major axis reduction of ~{np.round(period_drop * 4, 0)} km." # Rough approx
    )
    
    # --- 3. 生成 Ground Truth (CoT) ---
    gt_q1 = (
        f"Energy Audit (Explosion vs. Collision):\n"
        f"1. Energy Benchmark: Chemical explosions (batteries/tanks) typically produce maximum ejection velocities ($\Delta v_{{max}}$) in the range of 10-300 m/s. High-order explosives might reach 1-2 km/s.\n"
        f"2. Observation: The observed max spread is {spread_max} m/s ({spread_max/1000:.1f} km/s).\n"
        f"3. Comparison: A spread of > 1 km/s is characteristic of a Hypervelocity Impact (HVI), where kinetic energy dominates chemical potential. "
        f"The operator's claim of a 'battery rupture' is inconsistent with such high-velocity ejecta."
    )
    
    gt_q2 = (
        f"Momentum Audit (Centroid Shift):\n"
        f"1. Conservation Law: An internal explosion conserves the system's total momentum. The Center of Mass (CoM) of the debris cloud should remain on the parent's original orbit (Period Shift $\\approx 0$).\n"
        f"2. Anomaly: The observed cloud has a mean period {period_drop} seconds shorter than the parent. This implies a braking maneuver (Retrograde Delta-V).\n"
        f"3. Calculation: A shorter period implies lower energy. This shift confirms a net momentum transfer from an external retrograde object. "
        f"The cloud centroid 'braked' by approximately {dv_centroid} m/s."
    )
    
    gt_q3_answer = (
        f"Based on the Momentum Audit (Q2) confirming external force and the Energy Audit (Q1) confirming hypervelocity spread, "
        f"Target-L was destroyed by a Non-Cooperative Kinetic Impact (e.g., ASAT or large debris).\n"
        f"To solve for the impactor: Assuming a head-on impact velocity of ~14 km/s (typical LEO retrograde), and utilizing Momentum Conservation ($M_{{sat}} \\Delta V_{{cloud}} \\approx m_{{proj}} v_{{impact}}$):\n"
        f"$$m_{{proj}} \\approx \\frac{{M_{{sat}} \\cdot \\Delta V_{{cloud}}}}{{v_{{impact}}}} = \\frac{{{parent_mass} \\cdot {dv_centroid}}}{{14000}} \\approx {phys['proj_mass']:.1f} \\text{{ kg}}$$\n"
        f"The data suggests a collision with a ~{int(phys['proj_mass'])} kg object, likely a 'Stealth' kinetic kill vehicle."
    )

    # --- 4. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"SDA-COLLISION-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "Collision and Fragmentation",
            "subcategory": "Event Reconstruction",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Gabbard Diagram Interpretation", "Momentum Conservation", "NASA Breakup Model"],
            "tags": ["Space Forensics", "ASAT Verification", "Gabbard Diagram", "Hypervelocity Impact"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Target-L",
                    "role": "Parent Object",
                    "initial_state": f"{parent_alt} km Circular"
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": "T+24h",
                    "event_code": "CLOUD_CHARACTERIZATION",
                    "parameters": {
                        "Spread_Velocity_Max": f"{spread_max} m/s",
                        "Centroid_Period_Shift": f"-{period_drop} s",
                        "Pinch_Point": "Defined"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"COL_Q1_EnergySource_{seed_id:03d}",
                    "cognitive_skill": "Physical Limit Verification",
                    "question_text": f"Evaluate the observed ejection velocity spread ({spread_max} m/s). Is this magnitude physically consistent with the operator's claim of a 'Battery Pressure Vessel Rupture'? Explain using energy principles.",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"COL_Q2_MomentumVector_{seed_id:03d}",
                    "cognitive_skill": "Vector Analysis",
                    "question_text": "Analyze the shift in the debris cloud's mean orbital period. If the event were a pure explosion, what should the period shift be? What does the observed negative shift imply about the direction of the force involved?",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"COL_Q3_Forensics_{seed_id:03d}",
                    "cognitive_skill": "Inverse Impact Analysis",
                    "question_text": f"Synthesizing Q1 and Q2, determine the true cause of the fragmentation. Furthermore, assuming a typical retrograde impact velocity of 14 km/s, estimate the mass of the undisclosed impactor that struck the {parent_mass} kg satellite.",
                    "type": "open_ended",
                    "expected_answer": gt_q3_answer
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "SDA_Collision_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level Collision Forensics scenarios...")
    
    for i in range(1, 6):
        data = generate_collision_scenario(seed_id=i)
        
        filename = f"Collision_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Hidden Impactor: ~{data['evaluation']['questions'][2]['expected_answer'].split('~')[1].split(' kg')[0]} kg)")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")