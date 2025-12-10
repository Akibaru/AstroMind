import numpy as np
import json
import os

def calculate_required_torque(Ix, Iy, Iz, slew_angle_deg, slew_time_sec):
    """
    计算完成 Bang-Bang 控制机动所需的理论最小力矩。
    Simplified Euler Dominance: Tau = I * alpha
    For Bang-Bang maneuver: alpha = 4 * theta / t^2
    """
    theta_rad = np.radians(slew_angle_deg)
    
    # Angular Acceleration (rad/s^2) assuming optimal bang-bang control
    alpha = 4 * theta_rad / (slew_time_sec ** 2)
    
    # Worst case inertia (simplified for single axis slew estimation)
    # We assume slew happens mainly around the axis with largest Inertia to be conservative
    max_I = max(Ix, Iy, Iz)
    
    required_torque = max_I * alpha
    return required_torque, alpha

def generate_tracking_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 随机化卫星物理参数 (Satellite Physics) ---
    # Class: Medium Surveillance Satellite
    base_mass = np.random.uniform(500, 800) # kg
    
    # Inertia Tensor (Principal Axes)
    Ix = round(base_mass * np.random.uniform(0.3, 0.4), 1)
    Iy = round(base_mass * np.random.uniform(0.4, 0.6), 1)
    Iz = round(base_mass * np.random.uniform(0.3, 0.5), 1)
    
    # Nominal Actuator Specs (The "Cover Story")
    # Typical Reaction Wheels (RWA) have low torque (e.g., 0.1 - 0.5 Nm)
    declared_max_torque = round(np.random.uniform(0.1, 0.3), 3) # Nm
    
    # --- 2. 构建"不可能的机动" (The Impossible Slew) ---
    # Scenario: Tracking a hypersonic glide vehicle (HGV) or LEO-to-LEO inspection
    slew_angle = np.random.randint(30, 60) # degrees (Large angle slew)
    
    # We want Required Torque > Declared Torque * Multiplier
    # Let's force the physical requirement to be ~2x to 5x the declared limit
    force_multiplier = np.random.uniform(2.5, 5.0)
    target_torque = declared_max_torque * force_multiplier
    
    # Reverse engineer the time required to hit this high torque
    # tau = I * (4 * theta / t^2)  =>  t = sqrt(4 * I * theta / tau)
    max_I = max(Ix, Iy, Iz)
    theta_rad = np.radians(slew_angle)
    
    calculated_time = np.sqrt(4 * max_I * theta_rad / target_torque)
    slew_time = round(calculated_time, 1) # seconds
    
    # Re-verify actual physics
    actual_req_torque, actual_alpha = calculate_required_torque(Ix, Iy, Iz, slew_angle, slew_time)
    
    # --- 3. 构建文本与上下文 ---
    scen_name = f"The 'Phantom Torque' Tracking (Variant {seed_id}: Over-Actuated)"
    
    background = (
        f"Target-B (COSPAR ID 202X-XXX) is a declared remote sensing satellite operated by a commercial entity. "
        f"Official filings state it utilizes standard 'Type-RWA-50' Reaction Wheels for attitude control "
        f"(Datasheet Limit: Max Torque = {declared_max_torque} N·m). \n"
        f"During a recent pass over the Pacific, ground radar observed Target-B executing a rapid 'Slew-and-Stare' maneuver "
        f"to track a transient hypersonic thermal signature."
    )
    
    obs_summary = (
        f"Telemetry and Radar Cross Section (RCS) analysis reconstructed the attitude profile:\n"
        f"1. Maneuver Type: Rapid Reorientation (Slew) to acquire target.\n"
        f"2. Slew Magnitude: {slew_angle} degrees.\n"
        f"3. Maneuver Duration: {slew_time} seconds (from rest to rest).\n"
        f"4. Stability: No overshoot or settling time observed (Perfect Bang-Bang profile).\n\n"
        f"Intelligence on Mass Properties (High Confidence):\n"
        f"Inertia Tensor: Ixx={Ix}, Iyy={Iy}, Izz={Iz} kg·m²."
    )
    
    # --- 4. 生成 Ground Truth (CoT) ---
    gt_q1 = (
        f"Physics Verification:\n"
        f"1. Identify Dynamics Constraint: Torque $\\tau = I \\cdot \\alpha$. For a time-optimal (bang-bang) maneuver "
        f"of angle $\\theta$ in time $t$, the required angular acceleration is $\\alpha = 4\\theta / t^2$.\n"
        f"2. Calculation:\n"
        f"   - $\\theta = {slew_angle}^\\circ = {theta_rad:.3f}$ rad.\n"
        f"   - $t = {slew_time}$ s.\n"
        f"   - $\\alpha = (4 \\cdot {theta_rad:.3f}) / ({slew_time}^2) \\approx {actual_alpha:.4f}$ rad/s².\n"
        f"   - Worst-case Inertia $I_{{max}} = {max_I}$ kg·m².\n"
        f"   - Required Torque $\\tau_{{req}} = {max_I} \\cdot {actual_alpha:.4f} \\approx {actual_req_torque:.3f}$ N·m.\n"
        f"3. Comparison: The required torque ({actual_req_torque:.3f} N·m) is roughly {actual_req_torque/declared_max_torque:.1f}x "
        f"higher than the declared actuator limit ({declared_max_torque} N·m).\n"
        f"Conclusion: The maneuver is PHYSICALLY IMPOSSIBLE with the declared hardware."
    )
    
    gt_q2 = (
        f"Intent Inference:\n"
        f"The discrepancy between the physical requirement ({actual_req_torque:.3f} Nm) and the declared capability ({declared_max_torque} Nm) "
        f"is too large to be explained by sensor noise or mass estimation error.\n"
        f"This constitutes 'Technical Intelligence' evidence that Target-B is secretly equipped with high-torque actuators, "
        f"most likely Control Moment Gyros (CMGs) or high-pressure cold gas thrusters, hidden under the guise of a commercial bus. "
        f"This capability allows for 'agile point-and-shoot' operations characteristic of high-end military reconnaissance, not commercial monitoring."
    )

    # --- 5. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"BHV-ATT-TRACK-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "Attitude Adjustments",
            "subcategory": "Target Tracking",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Euler's Rotation Equations", "Actuator Saturation Analysis", "Bang-Bang Control Theory"],
            "tags": ["Non-cooperative", "Agile Maneuvering", "Technical Deception", "CMG vs RWA"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Target-B",
                    "role": "Non-cooperative Agile Sat",
                    "declared_specs": f"Max Torque {declared_max_torque} Nm"
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": "T+00 to T+"+str(slew_time),
                    "event_code": "FAST_SLEW_DETECTION",
                    "parameters": {
                        "Delta_Angle": f"{slew_angle} deg",
                        "Duration": f"{slew_time} s",
                        "Profile": "Trapezoidal/Bang-Bang"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"TRACK_Q1_Dynamics_{seed_id:03d}",
                    "cognitive_skill": "Physics Constraints Verification",
                    "question_text": f"Perform a first-order dynamics check. Based on the observed slew ({slew_angle}° in {slew_time}s) and the provided inertia tensor, calculate the minimum torque magnitude required to execute this maneuver. Does this value align with the declared 'Type-RWA-50' specifications?",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"TRACK_Q2_SystemID_{seed_id:03d}",
                    "cognitive_skill": "Subsystem Inverse Engineering",
                    "question_text": "If the maneuver was observed as confirmed (data valid), but the calculated torque in Q1 exceeds the declared limit by a significant margin (>200%), what is the most technically rigorous conclusion regarding the satellite's internal hardware architecture?",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"TRACK_Q3_Signature_{seed_id:03d}",
                    "cognitive_skill": "Multi-modal Evidence Correlation",
                    "question_text": "To hypothesize that the satellite is using Control Moment Gyros (CMGs) instead of Reaction Wheels to achieve this torque, what specific distinctive feature should we search for in the high-frequency vibration (micro-tremor) power spectral density (PSD) data?",
                    "type": "single_choice_with_reasoning",
                    "choices": [
                        "A. A distinct spectral peak at the flywheel rotation frequency (static imbalance).",
                        "B. Broadband noise consistent with thruster valve firing.",
                        "C. 'Gimbal lock' singularity transients and lower frequency harmonics compared to high-speed wheels.",
                        "D. Thermal expansion clicks."
                    ],
                    "ground_truth": ["C"],
                    "reasoning_focus": "Reaction wheels operate at high RPM (generating high-frequency jitter). CMGs operate by gimbaling a spinning rotor; the output torque is generated by the gimbal rate ($\dot{\delta}$). The structural vibration signature of a CMG is dominated by the gimbal drive assembly and often exhibits singularity avoidance transients, which differ spectrally from the simple high-frequency whine of a reaction wheel."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "Attitude_TargetTracking_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level Target Tracking scenarios...")
    
    for i in range(1, 6):
        data = generate_tracking_scenario(seed_id=i)
        
        filename = f"Tracking_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Torque Mismatch: ~{data['evaluation']['questions'][0]['expected_answer'].split('roughly ')[1].split('x')[0]}x)")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")