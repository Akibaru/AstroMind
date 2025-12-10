import numpy as np
import json
import os
import re

def calculate_structural_dynamics(L_full, tip_mass_ratio, jam_ratio, f_design):
    """
    计算基于悬臂梁模型的频率变化。
    Physics:
    Fundamental Frequency of a Cantilever Beam with Tip Mass:
    f = (1/2pi) * sqrt( 3*E*I / ( (M_tip + 0.24*M_beam) * L^3 ) )
    
    Simplified Proportionality:
    Case A: Tip Mass Dominant (M_tip >> M_beam) -> f propto L^(-1.5)
    Case B: Beam Mass Dominant (Self-weight) -> f propto L^(-2.0)
    
    We assume a "Science Boom" usually has a sensor at the end, so we use an 
    intermediate exponent or Tip Dominant. Let's use exponent = -1.5 for this scenario 
    as it's standard for instrument booms.
    
    Relationship: f_obs / f_design = (L_full / L_actual)^1.5
    """
    exponent = 1.5
    
    L_actual = L_full * jam_ratio
    
    # Calculate Observed Frequency based on physical constraint (shorter = stiffer = higher freq)
    # ratio = (L_full / L_actual) ^ 1.5
    freq_multiplier = (1.0 / jam_ratio) ** exponent
    
    f_obs = f_design * freq_multiplier
    
    return f_obs, L_actual, freq_multiplier

def generate_deployment_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 场景参数 (Physical Parameters) ---
    # Boom Specs
    L_full = np.random.randint(6, 15) # meters (Long boom)
    f_design = np.round(np.random.uniform(0.2, 0.8), 2) # Hz (Low freq flexible structure)
    
    # The Trap: Boom Jamming (Partial Deployment)
    # Jammed at 40% to 80% of length
    jam_ratio = np.random.uniform(0.4, 0.8) 
    
    # Calculate Physics
    f_obs, L_actual, multiplier = calculate_structural_dynamics(L_full, "TipDominant", jam_ratio, f_design)
    f_obs = np.round(f_obs, 2)
    
    # Magnetic Noise Physics (B propto 1/r^3)
    # Interference Factor increase
    mag_noise_increase = (L_full / L_actual) ** 3
    
    # --- 2. 构建文本 ---
    scen_name = f"The Harmonic Anomaly (Variant {seed_id}: Frequency Shift)"
    
    background = (
        f"Target-D is a scientific magnetosphere probe designed to measure weak magnetic fields. "
        f"It features a {L_full}-meter deployable lattice boom (Model: ATK-COIL) with a Fluxgate Magnetometer mounted at the tip. "
        f"The boom is critical to isolate the sensor from the spacecraft bus's magnetic noise. "
        f"The declared structural design specification states the 1st Fundamental Mode (Cantilever Bending) is {f_design} Hz at full extension."
    )
    
    obs_summary = (
        f"1. Deployment Telemetry: The limit switches indicated 'LOCKED' status. The motor current trace showed a premature cutoff compared to ground tests.\n"
        f"2. Attitude Dynamics: Following a reaction wheel slew maneuver, the Attitude Determination and Control System (ADCS) "
        f"recorded residual structural vibrations in the gyro data. \n"
        f"3. Spectral Analysis: Fast Fourier Transform (FFT) of the settling phase reveals a dominant spectral peak at {f_obs} Hz."
    )
    
    # --- 3. 生成 Ground Truth (CoT) ---
    gt_q1 = (
        f"Structural Dynamics Audit:\n"
        f"1. Physics Principle: For a cantilever beam with a tip mass, the natural frequency $\\omega_n$ scales inversely with the length $L$ according to "
        f"$\\omega_n \\propto L^{{-1.5}}$ (approx). \n"
        f"2. Ratio Analysis: We compare observed vs. design frequencies:\n"
        f"   $$Ratio = \\frac{{f_{{obs}}}}{{f_{{design}}}} = \\frac{{{f_obs}}}{{{f_design}}} \\approx {multiplier:.2f}$$\n"
        f"3. Length Inversion: Since $f \\propto L^{{-1.5}}$, the length ratio is:\n"
        f"   $$\\frac{{L_{{actual}}}}{{L_{{full}}}} = (Ratio)^{{-1/1.5}} = ({multiplier:.2f})^{{-0.667}} \\approx {jam_ratio:.2f}$$\n"
        f"4. Calculation: $L_{{actual}} \\approx {L_full} \\times {jam_ratio:.2f} = {L_actual:.1f}$ meters.\n"
        f"Conclusion: The observed frequency is significantly HIGHER than design, indicating the boom is SHORTER than intended."
    )
    
    gt_q2 = (
        f"Anomaly Diagnosis:\n"
        f"Despite the 'LOCKED' sensor reading (likely a false positive or an intermediate latch engaged), "
        f"the structural stiffness analysis proves the boom failed to fully extend. "
        f"It is physically impossible for the fully deployed {L_full}m structure to oscillate at {f_obs} Hz. "
        f"The boom is jammed at approximately {int(jam_ratio*100)}% of its intended length. "
        f"The premature motor current cutoff mentioned in the background supports this 'mechanical jam' hypothesis."
    )
    
    # --- 4. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"STR-DEP-COMPONENT-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "Structural Deployments",
            "subcategory": "Component Deployment",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Modal Analysis", "Stiffness-Length Scaling", "Sensor Noise vs Physical Reality"],
            "tags": ["Vibration Analysis", "Partial Deployment", "Payload Impact", "ADCS"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Target-D",
                    "role": "Science Probe",
                    "declared_spec": f"Boom Length: {L_full}m, Nat Freq: {f_design}Hz"
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": "T+30min",
                    "event_code": "STRUCTURAL_ID_MANEUVER",
                    "parameters": {
                        "Observed_Eigenfrequency": f"{f_obs} Hz",
                        "Telemetry_Status": "LOCKED (Nominal)",
                        "Motor_Current": "Anomalous Short Duration"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"CMP_Q1_ModalAudit_{seed_id:03d}",
                    "cognitive_skill": "Physics Constraints Verification",
                    "question_text": "Analyze the structural state. Using the proportionality between natural frequency and beam length for a tip-loaded cantilever ($f \\propto L^{-1.5}$), calculate the estimated actual length of the boom based on the observed frequency shift.",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"CMP_Q2_StatusInference_{seed_id:03d}",
                    "cognitive_skill": "Conflict Resolution",
                    "question_text": "Reconcile the conflict between the 'LOCKED' telemetry status and your calculation in Q1. What is the definitive physical status of the deployment?",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"CMP_Q3_MissionImpact_{seed_id:03d}",
                    "cognitive_skill": "Multi-Physics Extrapolation",
                    "question_text": f"Assuming the spacecraft bus generates a magnetic dipole noise field which decays as $1/r^3$, quantify the impact of this failure on the science mission's noise floor compared to the nominal design.",
                    "type": "single_choice_with_reasoning",
                    "choices": [
                        "A. Noise floor decreases by ~50% (Better performance).",
                        f"B. Noise floor increases by factor of ~{mag_noise_increase:.1f}x (Critical Degradation).",
                        "C. Noise floor remains unchanged as frequency does not affect magnetism.",
                        "D. The boom acts as an antenna, increasing RF interference only."
                    ],
                    "ground_truth": ["B"],
                    "reasoning_focus": f"Magnetic field intensity from a dipole source falls off as $B \\propto r^{{-3}}$. If the sensor is now at $r_{{actual}} \\approx {jam_ratio:.2f} r_{{design}}$, the noise intensity scales as $(1/{jam_ratio:.2f})^3 \\approx {mag_noise_increase:.1f}$. This drastic increase in magnetic contamination likely compromises the scientific validity of the data."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "Structure_ComponentDeployment_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level Component Deployment scenarios...")
    
    for i in range(1, 6):
        data = generate_deployment_scenario(seed_id=i)
        
        filename = f"Deployment_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        # Extract jam ratio from Q2's expected_answer which contains "approximately X%"
        try:
            q2_answer = data['evaluation']['questions'][1]['expected_answer']
            # Find the percentage value after "approximately "
            match = re.search(r'approximately (\d+)%', q2_answer)
            jam_percent = int(match.group(1)) if match else 0
        except:
            jam_percent = 0
            
        print(f"   ✅ Generated: {filepath} (Jam Ratio: {jam_percent}%)")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")