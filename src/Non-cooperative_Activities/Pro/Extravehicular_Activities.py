import numpy as np
import json
import os

def calculate_damping_physics(peak1, peak2, period_sec):
    """
    通过振动衰减率识别操作者类型（人类 vs 机器人）。
    Physics:
    Logarithmic Decrement (delta):
    delta = ln(A1 / A2)
    
    Damping Ratio (zeta):
    zeta = delta / sqrt(4*pi^2 + delta^2)
    Approx for small damping: zeta = delta / (2*pi)
    
    Benchmarks:
    - Space Structure (Al/CFRP): zeta ~ 0.001 to 0.01 (Rings for a long time)
    - Robotic Arm (Servo locked): zeta ~ 0.03 to 0.05
    - Human Arm (Spacesuit + Tissue): zeta ~ 0.15 to 0.30 (Absorbs energy rapidly)
    """
    
    delta = np.log(peak1 / peak2)
    zeta = delta / np.sqrt(4 * np.pi**2 + delta**2)
    
    # Natural Frequency
    fn = 1.0 / period_sec
    
    return delta, zeta, fn

def generate_eva_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 场景参数 (Physical Parameters) ---
    # Scenario: A manned EVA tampering event (The Trap)
    # Human damping is HIGH.
    
    # Initial Shock Amplitude (Micro-g)
    amp_1 = np.random.uniform(500, 1000)
    
    # Decay: Human arm absorbs energy quickly. 
    # Let's target a zeta of ~0.2 (Human). 
    # If zeta = 0.2, delta = 2*pi*zeta / sqrt(1-zeta^2) ~ 1.28
    # ratio = exp(delta) ~ 3.6
    
    target_zeta = np.random.uniform(0.15, 0.25) # Clearly Biological
    delta_target = 2 * np.pi * target_zeta / np.sqrt(1 - target_zeta**2)
    ratio = np.exp(delta_target)
    
    amp_2 = amp_1 / ratio
    
    # Add some noise
    amp_2 = amp_2 * np.random.uniform(0.95, 1.05)
    
    # Vibration Period (Structural mode of the solar panel or antenna being touched)
    period = np.random.uniform(0.5, 1.5) # seconds (Low freq mode)
    
    # Calculate Ground Truth
    delta_true, zeta_true, fn_true = calculate_damping_physics(amp_1, amp_2, period)
    
    # Robot benchmark for comparison logic
    zeta_robot = 0.02
    
    # --- 2. 构建文本 ---
    scen_name = f"The Soft Touch (Variant {seed_id}: Viscoelastic Forensics)"
    
    background = (
        f"Target-S is a secure communications satellite in GEO. "
        f"The onboard high-frequency accelerometer (IMU) triggered a 'Tamper Alert' at T=0. "
        f"Telemetry indicates a transient physical disturbance on the +X Service Panel (Access Hatch). "
        f"No known space debris or micrometeoroids were tracked in the vicinity."
    )
    
    obs_summary = (
        f"Vibration Transient Analysis (Time-Domain):\n"
        f"1. Excitation: Single impulse event (e.g., wrench slip or latch release).\n"
        f"2. Response: The structural vibration exhibited a rapid decay profile.\n"
        f"   - Peak 1 (T=0.0s): {amp_1:.1f} $\\mu g$\n"
        f"   - Peak 2 (T={period:.2f}s): {amp_2:.1f} $\\mu g$\n"
        f"   - Subsequent peaks were below the noise floor.\n"
        f"3. Structural Context: The manipulated panel is standard honeycomb aluminum."
    )
    
    # --- 3. 生成 Ground Truth (CoT) ---
    gt_q1 = (
        f"Damping Ratio Calculation:\n"
        f"1. Formula: Use the Logarithmic Decrement method for successive peaks $x_1$ and $x_2$:\n"
        f"   $$\\delta = \\ln(\\frac{{x_1}}{{x_2}}) = \\ln(\\frac{{{amp_1:.1f}}}{{{amp_2:.1f}}}) \\approx {delta_true:.3f}$$\n"
        f"2. Damping Ratio ($\\zeta$):\n"
        f"   $$\\zeta = \\frac{{\\delta}}{{\\sqrt{{4\\pi^2 + \\delta^2}}}} \\approx \\frac{{{delta_true:.3f}}}{{6.41}} \\approx {zeta_true:.3f}$$\n"
        f"3. Result: The calculated damping ratio is {zeta_true:.3f} ({zeta_true*100:.1f}%)."
    )
    
    gt_q2 = (
        f"Actuator Identification:\n"
        f"1. Material Baselines:\n"
        f"   - Space Structures (Aluminum/Composite): $\\zeta < 0.01$ (Very low damping).\n"
        f"   - Rigid Robotic Arms (Geared motors): $\\zeta \\approx 0.03 - 0.05$.\n"
        f"   - Biological Systems (Human Arm in Pressure Suit): $\\zeta \\approx 0.15 - 0.30$ (High viscoelastic damping).\n"
        f"2. Comparison: The observed damping ($\\zeta={zeta_true:.3f}$) is an order of magnitude higher than typical aerospace materials or rigid robotics.\n"
        f"3. Conclusion: The rapid energy dissipation proves the manipulator was a 'Soft/Viscoelastic' system, definitively identifying a Human Astronaut performing a manual EVA."
    )
    
    gt_q3_answer = (
        f"To corroborate the presence of a human EVA astronaut, look for the 'Life Support Effluent' signature.\n"
        f"Current Spacesuit Portable Life Support Systems (PLSS) utilize a water sublimator for cooling. "
        f"This continuously vents water vapor ($H_2O$) and trace metabolic $CO_2$. "
        f"Detection of a localized, transient water vapor cloud or specific OH- radical spectral lines around the target is the chemical 'smoking gun' of a manned operation."
    )

    # --- 4. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"NONCOOP-EVA-DAMPING-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "Non-cooperative Activities",
            "subcategory": "Extravehicular Activities",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Logarithmic Decrement", "Structural Damping Analysis", "Biomechanics vs Robotics", "Life Support Systems"],
            "tags": ["Stealth EVA", "Vibration Forensics", "Viscoelasticity", "Human vs Machine"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Target-S",
                    "role": "Tampered Asset",
                    "material": "Aluminum Honeycomb"
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": "T_event",
                    "event_code": "STRUCTURAL_TRANSIENT",
                    "parameters": {
                        "Peak_1": f"{amp_1:.1f} micro-g",
                        "Peak_2": f"{amp_2:.1f} micro-g",
                        "Period": f"{period:.2f} s"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"EVA_Q1_DampingCalc_{seed_id:03d}",
                    "cognitive_skill": "Dynamics Calculation",
                    "question_text": f"Using the provided vibration peaks ($A_1={amp_1:.1f}, A_2={amp_2:.1f}$), calculate the Logarithmic Decrement ($\\delta$) and the system's Damping Ratio ($\\zeta$).",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"EVA_Q2_Forensics_{seed_id:03d}",
                    "cognitive_skill": "Material Physics Inference",
                    "question_text": f"Compare your calculated $\\zeta$ ({zeta_true:.3f}) with standard values for metallic space structures ($\zeta \\approx 0.005$) and robotic manipulators ($\zeta \\approx 0.04$). What does the high damping imply about the physical nature (material properties) of the entity touching the satellite?",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"EVA_Q3_ChemSignature_{seed_id:03d}",
                    "cognitive_skill": "Multi-Modal Confirmation",
                    "question_text": "Having inferred a 'Biological' presence in Q2, what specific chemical effluent signature should local spectrometers search for to confirm the operation of a standard Spacesuit Life Support System?",
                    "type": "single_choice_with_reasoning",
                    "choices": [
                        "A. Hydrazine ($N_2H_4$) leakage.",
                        "B. Sublimated Water Vapor ($H_2O$) and Metabolic $CO_2$.",
                        "C. Xenon plasma traces.",
                        "D. Liquid Nitrogen boil-off."
                    ],
                    "ground_truth": ["B"],
                    "reasoning_focus": "Spacesuits (like the EMU or Orlan) cool the astronaut by sublimating water into vacuum. They also scrub CO2 but often vent trace amounts. Detecting a localized cloud of water molecules in GEO (where it shouldn't exist) is the definitive chemical signature of a human presence, distinguishing it from cold-gas thrusters (Nitrogen) or ion engines (Xenon)."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "NonCoop_EVA_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level EVA Forensics scenarios...")
    
    for i in range(1, 6):
        data = generate_eva_scenario(seed_id=i)
        
        filename = f"EVA_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Damping Ratio: {data['evaluation']['questions'][0]['expected_answer'].split('approx ')[-1].split(' (')[0]})")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")