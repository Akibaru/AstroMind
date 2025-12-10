import numpy as np
import json
import os

def calculate_forced_hover_physics(altitude_km, offset_vector_m, duration_hours):
    """
    计算维持"非自然悬停"所需的持续推力和Delta-V。
    Physics: Clohessy-Wiltshire (CW) Equations for forced static equilibrium.
    Mean motion n = sqrt(mu / a^3)
    
    Equations of Motion in Hill Frame (Target centered):
    x: Radial (R-bar) | y: Along-Track (V-bar) | z: Cross-Track (H-bar)
    
    CW equations with Control Acceleration (u):
    x'' - 2n*y' - 3n^2*x = u_x
    y'' + 2n*x' = u_y
    z'' + n^2*z = u_z
    
    For a STATIC HOVER (Station Keeping relative to target):
    x' = x'' = y' = y'' = z' = z'' = 0.
    
    Substiting 0 into equations:
    -3n^2*x = u_x  =>  u_x = -3n^2*x  (Radial holding thrust)
    0 = u_y        =>  u_y = 0        (Along-track is equilibrium if x=0, but wait...)
                                      (Actually if x != 0, y'' is 0, but is y' 0? Yes, we define static.)
    n^2*z = u_z    =>  u_z = n^2*z    (Normal holding thrust)
    
    So, maintaining a Radial offset requires 3*n^2*x thrust (outwards/inwards).
    Maintaining a Normal offset requires n^2*z thrust (fighting plane intersection).
    Maintaining V-bar offset (y) requires 0 thrust (neutral equilibrium).
    """
    mu = 398600.4418 # km^3/s^2
    R_earth = 6378.137 # km
    r_orbit = R_earth + altitude_km
    
    # Mean Motion (rad/s)
    n = np.sqrt(mu / r_orbit**3)
    
    x, y, z = offset_vector_m
    
    # Required Acceleration (m/s^2)
    # Be careful with units: n is in 1/s. x is in m. result is m/s^2.
    acc_x = -3 * n**2 * x
    acc_y = 0
    acc_z = n**2 * z
    
    acc_total = np.sqrt(acc_x**2 + acc_y**2 + acc_z**2)
    
    # Total Delta-V Cost (m/s)
    duration_sec = duration_hours * 3600
    dv_cost = acc_total * duration_sec
    
    return n, acc_total, dv_cost

def generate_rpo_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 场景参数 (Physical Parameters) ---
    # Orbit Regime
    orbit_type = np.random.choice(["LEO", "GEO"])
    if orbit_type == "LEO":
        alt = np.random.randint(500, 800)
    else:
        alt = 35786
    
    # The Trap: A "Static" Hover at a non-equilibrium point
    # V-bar (y-axis) is "safe/easy". We want R-bar or H-bar.
    trap_axis = np.random.choice(["Radial (R-bar)", "Cross-Track (H-bar)", "Combined"])
    
    if trap_axis == "Radial (R-bar)":
        offset = [np.random.randint(50, 200), 0, 0] # x, y, z
    elif trap_axis == "Cross-Track (H-bar)":
        offset = [0, 0, np.random.randint(50, 200)]
    else:
        offset = [np.random.randint(30, 100), 0, np.random.randint(30, 100)]
    
    duration = np.random.uniform(2.0, 6.0) # hours
    
    # Calculate Physics
    n, acc, dv = calculate_forced_hover_physics(alt, offset, duration)
    
    # Chaser Details
    chaser_mass = np.random.randint(100, 500) # Small inspector
    
    # --- 2. 构建文本 ---
    scen_name = f"The Anti-Keplerian Hover (Variant {seed_id}: {orbit_type} {trap_axis})"
    
    background = (
        f"Target-M (High-Value Asset) is operating in a circular {orbit_type} orbit (Altitude: {alt} km). "
        f"Ground radar tracking identified a Non-Cooperative Chaser (Chaser-X, est. mass {chaser_mass} kg) "
        f"performing proximity operations. "
        f"The Chaser has asserted a 'Passive Safe Hold' status via unencrypted beacon, claiming to be drifting safely nearby."
    )
    
    obs_summary = (
        f"Relative State Vector Analysis (Hill/CW Frame, Centered on Target-M):\n"
        f"1. Coordinate System: X=Radial (Away from Earth), Y=Along-Track, Z=Cross-Track (Angular Momentum).\n"
        f"2. Observation Period: {duration:.1f} hours.\n"
        f"3. Observed State: Throughout the entire window, Chaser-X maintained a FIXED relative position of "
        f"P_rel = [{offset[0]}, {offset[1]}, {offset[2]}] meters (StdDev < 0.5m). No relative drift was observed."
    )
    
    # --- 3. 生成 Ground Truth (CoT) ---
    # Format math strings
    axis_desc = ""
    if offset[0] != 0: axis_desc += "Radial "
    if offset[2] != 0: axis_desc += "Cross-Track "
    
    gt_q1 = (
        f"Dynamics Feasibility Audit:\n"
        f"1. Physics Principle: In the Clohessy-Wiltshire (CW) frame, unpowered 'static equilibrium' (hovering) is ONLY possible along the V-bar (Y-axis) where $x=z=0$. "
        f"Any offset in Radial ($x$) or Cross-Track ($z$) introduces tidal or restorative accelerations.\n"
        f"2. CW Analysis:\n"
        f"   - Radial Acceleration required to hold $x={offset[0]}$m: $a_x = -3n^2 x$.\n"
        f"   - Normal Acceleration required to hold $z={offset[2]}$m: $a_z = n^2 z$.\n"
        f"   - Mean Motion $n \\approx {n:.2e}$ rad/s.\n"
        f"3. Calculation: The Chaser MUST be firing thrusters continuously with $|a| \\approx {acc:.2e} \\text{{ m/s}}^2$ to cancel these natural forces. "
        f"Total $\\Delta V$ spent = $a \\cdot t \\approx {dv:.2f}$ m/s.\n"
        f"Conclusion: The claim of 'Passive Safe Hold' is FALSE. This is an active 'Forced Motion' maneuver."
    )
    
    gt_q2 = (
        f"Tactical Intent Inference:\n"
        f"Maintaining a forced hover in the {axis_desc}axis is energetically expensive (consuming ~{dv:.2f} m/s in just {duration:.1f} hours). "
        f"A cooperative servicer would park on the V-bar (Energy $\\approx 0$) or use a Natural Motion Circumnavigation (NMC). "
        f"Spending fuel to hold a forced {axis_desc}position indicates a specific need for a constant viewing geometry (e.g., staring at a specific antenna or sensor face) "
        f"or preparation for a 'Zero-Relative-Velocity' grapple/docking from an unexpected vector."
    )
    
    gt_q3_answer = (
        f"To confirm this non-cooperative behavior, sensors should look for the 'Thermal Bloom' or 'Plume Signature'. "
        f"Since the thrusters must fire continuously (or at high duty cycle) to fight orbital mechanics, the Chaser will exhibit a sustained infrared signature "
        f"that is significantly brighter than a passive satellite. "
        f"Doppler analysis of the plume exhaust might also reveal the thrust vector direction."
    )

    # --- 4. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"RPO-HOVER-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "Non-cooperative Activities",
            "subcategory": "Rendezvous and Proximity Operations",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Clohessy-Wiltshire (CW) Equations", "Forced Relative Motion", "Orbital Perturbation Forces"],
            "tags": ["RPO", "Active vs Passive", "Continuous Thrust", "Inspection Tactics"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Chaser-X",
                    "role": "Non-cooperative Inspector",
                    "declared_status": "Passive Hold"
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": "Start to End",
                    "event_code": "STATIC_REL_POS",
                    "parameters": {
                        "Relative_Position": f"{offset} m",
                        "Relative_Velocity": "[0, 0, 0] m/s",
                        "Frame": "LVLH / Hill"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"RPO_Q1_PhysicsAudit_{seed_id:03d}",
                    "cognitive_skill": "Dynamics Constraints Verification",
                    "question_text": f"Evaluate the claim of 'Passive Safe Hold'. Using the Clohessy-Wiltshire equations for the observed position {offset} m, prove mathematically whether unpowered station-keeping is possible. If not, calculate the continuous acceleration magnitude required.",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"RPO_Q2_IntentAnalysis_{seed_id:03d}",
                    "cognitive_skill": "Strategic Cost-Benefit Analysis",
                    "question_text": f"Why is a forced hover in this specific geometry ({axis_desc}) considered a 'Non-cooperative/Hostile' indicator compared to a standard V-bar hold? Discuss in terms of energy cost and operational geometry.",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"RPO_Q3_Detection_{seed_id:03d}",
                    "cognitive_skill": "Sensor Phenomenology",
                    "question_text": "Given the physics conclusion in Q1 (Continuous Thrust), what is the most reliable specific sensor phenomenology (Signature) to detect and confirm this maneuver in real-time, differentiating it from a drifting debris piece?",
                    "type": "single_choice_with_reasoning",
                    "choices": [
                        "A. Radar Cross Section (RCS) fluctuation.",
                        "B. Continuous Infrared (IR) Plume/Nozzle Signature.",
                        "C. Solar Panel Glint magnitude.",
                        "D. periodic light curve dimming."
                    ],
                    "ground_truth": ["B"],
                    "reasoning_focus": "Drifting debris is cold. A chaser fighting orbital mechanics to hover requires active propulsion. Even cold-gas thrusters generate a distinct thermal or density signature compared to the vacuum background. Continuous thruster firing creates a sustained IR 'hot spot' or plume that is the smoking gun of forced motion."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "NonCoop_RPO_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level RPO scenarios...")
    
    for i in range(1, 6):
        data = generate_rpo_scenario(seed_id=i)
        
        filename = f"RPO_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Offset: {data['observation_data']['sequence'][0]['parameters']['Relative_Position']})")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")