import numpy as np
import json
import os

def check_spin_stability(Ix, Iy, Iz, spin_axis_label):
    """
    判断自旋稳定性 (Major Axis Rule).
    
    Physics:
    In the presence of energy dissipation (which is always true for real satellites due to fuel slosh, flexing),
    a rigid body will seek the state of Minimum Kinetic Energy for a fixed Angular Momentum.
    T = L^2 / (2*I)
    To minimize T, I must be MAXIMIZED.
    
    Conclusion: 
    - Spin about Maximum Inertia Axis -> STABLE.
    - Spin about Minimum/Intermediate Inertia Axis -> UNSTABLE (Will tumble/flat-spin).
    
    The Trap:
    The satellite claims to be spinning about a 'Long Axis' (Minimum Inertia), e.g., a pencil shape spinning on its tip.
    Physics says this should tumble. Observation says it's stable.
    """
    
    # Identify the spin axis moment and transverse moments
    if spin_axis_label == "X":
        I_spin = Ix
        I_trans = max(Iy, Iz)
    elif spin_axis_label == "Y":
        I_spin = Iy
        I_trans = max(Ix, Iz)
    else: # Z
        I_spin = Iz
        I_trans = max(Ix, Iy)
        
    # Check Stability
    # Stability Condition: I_spin > I_transverse (Major Axis Spin)
    if I_spin > I_trans:
        is_stable = True
        status = "Stable (Major Axis)"
    else:
        is_stable = False
        status = "Unstable (Minor/Intermediate Axis)"
        
    return is_stable, I_spin, I_trans, status

def generate_inertial_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 随机化场景参数 ---
    # Shape type: Cylinder (Pencil) or Disk (Frisbee)
    # To create a trap, we need a Cylinder shape (Ix << Iy, Iz) but spinning around X.
    
    # Generate Inertia Tensor
    # Case A: Long Cylinder (Ix small, Iy=Iz large)
    # Case B: Box (Ix < Iy < Iz)
    
    base_I = np.random.uniform(200, 800)
    
    # Create the trap: Spin axis has the SMALLEST inertia
    I_spin_val = base_I * 0.5
    I_trans_val = base_I * 1.5
    
    # Assign to axes randomly
    axes = ["X", "Y", "Z"]
    spin_axis = np.random.choice(axes)
    
    moments = {}
    for ax in axes:
        if ax == spin_axis:
            moments[ax] = I_spin_val
        else:
            moments[ax] = I_trans_val + np.random.normal(0, 10) # Add slight asymmetry
            
    Ix, Iy, Iz = moments["X"], moments["Y"], moments["Z"]
    
    # Ground Truth Check
    stable, I_spin, I_max, status = check_spin_stability(Ix, Iy, Iz, spin_axis)
    
    # Time constant for divergence (Deduced from physics)
    # For a minor axis spinner, time to tumble depends on dissipation rate.
    # We state "Passive" -> implying natural dissipation would kill it.
    
    # --- 2. 构建文本 ---
    scen_name = f"The Impossible Spin (Variant {seed_id}: {spin_axis}-Axis Spin)"
    
    background = (
        f"Target-S is a deep-space probe claiming to be in a 'Hibernation Mode'. "
        f"The operator states the spacecraft is 'Spin-Stabilized' about its geometric longitudinal axis ({spin_axis}-axis) "
        f"at 10 RPM to maintain inertial pointing towards a communication relay star. "
        f"The spacecraft is a long, cylindrical bus with liquid fuel tanks on board."
    )
    
    obs_summary = (
        f"Light curve analysis confirms a steady rotation period of 6.0 seconds (10 RPM) about the {spin_axis}-axis. "
        f"The spin vector has remained inertially fixed for over 4 weeks with no signs of nutation growth. \n"
        f"Mass Properties (Reconstructed): \n"
        f"Ix = {Ix:.1f} kg·m²\n"
        f"Iy = {Iy:.1f} kg·m²\n"
        f"Iz = {Iz:.1f} kg·m²"
    )
    
    gt_q1 = (
        f"Physics Analysis (Major Axis Rule):\n"
        f"1. Principle: In the presence of internal energy dissipation (especially with liquid fuel tanks), a spin-stabilized rigid body will asymptotically approach a rotation state about its Maximum Moment of Inertia (Major Axis) to minimize kinetic energy ($T = L^2/2I$) while conserving angular momentum.\n"
        f"2. Parameters: The satellite is spinning about the {spin_axis}-axis with $I_{{spin}} = {I_spin:.1f}$ kg·m². The transverse axes have inertia up to ~{I_max:.1f} kg·m².\n"
        f"3. Check: Since $I_{{spin}} < I_{{transverse}}$, this is a Minor Axis spin.\n"
        f"4. Conclusion: This configuration is physically UNSTABLE for a passive system. Natural dissipation should have caused the nutation angle to diverge, leading to a flat spin (tumbling)."
    )
    
    gt_q2 = (
        f"Intent Inference: \n"
        f"The observation of a 'stable' Minor Axis spin over 4 weeks directly contradicts the 'Major Axis Rule'. \n"
        f"This proves the existence of an Active Nutation Control (ANC) system (e.g., thruster pulses or active mass dampers) that is continuously suppressing the divergent nutation.\n"
        f"The claim of 'Passive Hibernation' is false. The satellite is actively consuming power and propellant to maintain this unnatural attitude, likely to keep a directional instrument or antenna pointed at a specific target."
    )
    
    # --- 3. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"BHV-ATT-INERTIAL-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "Attitude Adjustments",
            "subcategory": "Inertial-pointing",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Major Axis Rule", "Energy Dissipation Dynamics", "Spin Stability Analysis"],
            "tags": ["Deep Space", "Spin Stabilization", "Rigid Body Dynamics", "Active Deception"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Target-S",
                    "role": "Deep Space Probe",
                    "status": "Declared Passive Spin"
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": "Current",
                    "event_code": "SPIN_CHARACTERIZATION",
                    "parameters": {
                        "Spin_Rate": "10 RPM",
                        "Spin_Axis": f"{spin_axis}-Axis (Body Frame)",
                        "Nutation_Angle": "< 0.1 deg (Stable)"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"ATT_Q1_Physics_{seed_id:03d}",
                    "cognitive_skill": "Spin Stability Verification",
                    "question_text": f"Evaluate the long-term passive stability of this spin state. Given the inertia tensor ($I_x={Ix:.1f}, I_y={Iy:.1f}, I_z={Iz:.1f}$) and the presence of liquid fuel, what should happen to the spin axis over time according to the 'Major Axis Rule'?",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"ATT_Q2_Intent_{seed_id:03d}",
                    "cognitive_skill": "Active System Inference",
                    "question_text": "The operator claims the satellite is in 'Passive Hibernation'. Reconcile this claim with the observed stability in Q1. Is the spacecraft truly passive?",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"ATT_Q3_Forensics_{seed_id:03d}",
                    "cognitive_skill": "Technical Signature Analysis",
                    "question_text": "If you were to analyze the high-resolution telemetry or RF carrier phase, what specific signature would indicate the active suppression of nutation in this 'Minor Axis' spinner?",
                    "type": "single_choice_with_reasoning",
                    "choices": [
                        "A. A constant Doppler shift.",
                        "B. Periodic phase jumps or thruster firing transients synchronized with the nutation frequency (Euler frequency).",
                        "C. A gradual decrease in spin rate due to drag.",
                        "D. Random thermal noise."
                    ],
                    "ground_truth": ["B"],
                    "reasoning_focus": "Active Nutation Control (ANC) systems typically operate by detecting the onset of nutation (wobble) and firing a thruster pulse at a specific phase of the wobble cycle to counteract it. This creates a periodic signature in the attitude data or RF signal (due to antenna motion) that matches the body's nutation frequency ($\omega_n = \omega_s \sqrt{(I_s-I_t)/I_t}$), distinguishing it from natural smooth motion."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "Attitude_InertialPointing_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level Inertial Pointing scenarios...")
    
    for i in range(1, 6):
        data = generate_inertial_scenario(seed_id=i)
        
        filename = f"Inertial_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Spin Axis: {data['observation_data']['sequence'][0]['parameters']['Spin_Axis']})")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")