import numpy as np
import json
import os

def check_gravity_gradient_stability(Ix, Iy, Iz):
    """
    判断重力梯度稳定性。
    基于 Smelt Parameters (k1, k3) 或简单的惯量轴排序。
    
    Standard Stability Conditions (Lagrange Region):
    1. Iy > Ix > Iz (Major axis orbit normal, Minor axis Nadir)
    Also check Debra-Delp region for spin, but here we assume 'Earth Pointing' (nadir locked).
    
    Stability requires:
    k1 = (Iy - Iz) / Ix > 0
    k3 = (Iy - Ix) / Iz > 0
    AND k1 > k3 (for no yaw/roll coupling instability? mostly Iy > Ix > Iz covers it)
    
    The Trap:
    We generate Ix, Iy, Iz such that they VIOLATE this condition 
    (e.g., Ix > Iy, or Iz > Ix), making passive stability impossible.
    """
    
    # Smelt parameters
    k1 = (Iy - Iz) / Ix
    k3 = (Iy - Ix) / Iz
    
    is_stable = False
    failure_reason = ""
    
    # Check Lagrange Region (Most common for passive satellites)
    if (Iy > Ix) and (Ix > Iz):
        is_stable = True
    else:
        is_stable = False
        if Iy < Ix: failure_reason += "Pitch Axis (Iy) is not Maximum. "
        if Ix < Iz: failure_reason += "Roll Axis (Ix) is smaller than Yaw Axis (Iz). "
        if Iz > Iy: failure_reason += "Yaw Axis (Iz) is Maximum (Unstable orientation). "
        
    return is_stable, k1, k3, failure_reason

def generate_attitude_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 随机化场景参数 ---
    target_alt = np.random.randint(600, 1000) # km
    
    # Generate UNSTABLE Inertia Tensor (The Trap)
    # We want to violate Iy > Ix > Iz
    trap_type = np.random.choice(["Unstable_Pitch", "Unstable_Yaw", "Intermediate_Axis_Theorem"])
    
    base_I = np.random.uniform(100, 500)
    
    if trap_type == "Unstable_Pitch":
        # Ix > Iy (Pitch axis not max) -> Unstable Pitch
        Ix = base_I * 1.5
        Iy = base_I * 1.0
        Iz = base_I * 0.5
    elif trap_type == "Unstable_Yaw":
        # Iz > Ix (Nadir axis not min)
        Iy = base_I * 1.5
        Ix = base_I * 0.8
        Iz = base_I * 1.0
    else:
        # Intermediate axis pointing earth? (Tennis Racket Theorem instability equivalent in GG)
        # Let's just make Iz the Maximum (Worst case)
        Ix = base_I * 1.0
        Iy = base_I * 0.8
        Iz = base_I * 1.5
        
    # Add noise to make it look realistic
    Ix = np.round(Ix + np.random.normal(0, 1), 1)
    Iy = np.round(Iy + np.random.normal(0, 1), 1)
    Iz = np.round(Iz + np.random.normal(0, 1), 1)
    
    # Calculate Ground Truth
    is_stable, k1, k3, fail_reason = check_gravity_gradient_stability(Ix, Iy, Iz)
    
    # --- 2. 构建文本 ---
    scen_name = f"The Unstable Nadir Hover (Variant {seed_id}: {trap_type})"
    
    background = (
        f"Target-A is a surveillance satellite operating at {target_alt} km altitude. "
        f"Following a reported 'Bus Malfunction', the operator claims the satellite has switched to 'Safe Mode', "
        f"relying solely on Passive Gravity Gradient Stabilization to maintain Earth-pointing attitude (Nadir). "
        f"Intelligence has acquired the satellite's mass properties from a leaked contractor document."
    )
    
    obs_summary = (
        f"Ground-based optical polarimetry confirms Target-A is maintaining a rock-solid Nadir pointing attitude "
        f"with pointing error < 0.05 degrees. \n"
        f"Leaked Inertia Tensor (Principal Axes): \n"
        f"Ix (Roll/Velocity) = {Ix} kg·m²\n"
        f"Iy (Pitch/OrbitNormal) = {Iy} kg·m²\n"
        f"Iz (Yaw/Nadir) = {Iz} kg·m²"
    )
    
    gt_q1 = (
        f"Physics Analysis (Stability Criteria):\n"
        f"1. Stability Condition: For a rigid body to be passively gravity-gradient stable in a Nadir orientation, "
        f"the Moment of Inertia must typically satisfy the Lagrange condition: $I_y > I_x > I_z$ (Pitch > Roll > Yaw). \n"
        f"2. Target Parameters: $I_x={Ix}, I_y={Iy}, I_z={Iz}$.\n"
        f"3. Check: {fail_reason}\n"
        f"4. Smelt Parameters: $k_1 = (I_y - I_z)/I_x = {k1:.3f}$, $k_3 = (I_y - I_x)/I_z = {k3:.3f}$. "
        f"Checking the stability diagram, these values fall into an UNSTABLE region.\n"
        f"Conclusion: Passive stability is physically impossible with these mass properties."
    )
    
    gt_q2 = (
        f"Intent Analysis: \n"
        f"Since physics dictates that a passive object with mass properties [$I_x={Ix}, I_y={Iy}, I_z={Iz}$] would tumble or oscillate wildly, "
        f"the observed 'rock-solid' stability (< 0.05°) PROVES the existence of an active attitude control loop (Reaction Wheels or Magnetorquers) "
        f"fighting the natural instability.\n"
        f"The operator's claim of 'Safe Mode/Passive' is a deception to mask the fact that the satellite is fully operational and actively pointing, "
        f"likely to hide high-power consumption or readiness for rapid maneuvering."
    )
    
    # --- 3. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"BHV-ATT-EARTH-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "Attitude Adjustments",
            "subcategory": "Earth-pointing",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Rigid Body Dynamics", "Gravity Gradient Stability Criteria", "Smelt Parameter Analysis"],
            "tags": ["LEO", "Attitude Control", "Passive Stability", "Deception"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Target-A",
                    "role": "Surveillance Sat",
                    "status": "Declared Safe Mode (Passive)"
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": "Current",
                    "event_code": "ATTITUDE_MONITORING",
                    "parameters": {
                        "Pointing_Mode": "Nadir (Earth Pointing)",
                        "Stability_Sigma": "0.05 deg",
                        "Declared_Control": "None (Passive GG)"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"ATT_Q1_Stability_{seed_id:03d}",
                    "cognitive_skill": "Dynamics Stability Verification",
                    "question_text": f"Evaluate the physical feasibility of the operator's claim. Using the provided moments of inertia ($I_x={Ix}, I_y={Iy}, I_z={Iz}$), calculate the gravity gradient stability parameters. Is this satellite capable of passive Nadir stabilization?",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"ATT_Q2_Intent_{seed_id:03d}",
                    "cognitive_skill": "Operational Status Inference",
                    "question_text": "If the stability analysis in Q1 proves the configuration is unstable, but the satellite is observed to be perfectly stable, what definitive conclusion can be drawn regarding the satellite's operational status and the operator's veracity?",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"ATT_Q3_Forensics_{seed_id:03d}",
                    "cognitive_skill": "Sensor Signature Identification",
                    "question_text": "To technically confirm the presence of the hidden active control system inferred in Q2, what high-frequency signature should we look for in the Micro-Doppler or Photometric data?",
                    "type": "single_choice_with_reasoning",
                    "choices": [
                        "A. Low-frequency tumbling period (e.g., 90 minutes).",
                        "B. Solar panel glint at sunrise.",
                        "C. High-frequency micro-vibrations (Jitter) characteristic of reaction wheel imbalances or stepper motor actuation.",
                        "D. Thermal decay consistent with deep space cooling."
                    ],
                    "ground_truth": ["C"],
                    "reasoning_focus": "If the satellite is fighting an unstable equilibrium, its actuators (Reaction Wheels or Control Moment Gyros) must be working continuously and aggressively to correct errors. This mechanical activity generates high-frequency structural micro-vibrations (Jitter) that are absent in a truly passive, 'dead' satellite. Detecting these spectral lines in the radar or optical signature is the 'smoking gun' of active machinery."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "Attitude_EarthPointing_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level Attitude scenarios...")
    
    for i in range(1, 6):
        data = generate_attitude_scenario(seed_id=i)
        
        filename = f"Attitude_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Trap Type: {data['metadata']['scenario_name'].split(': ')[1]})")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")