import numpy as np
import json
import os

def calculate_dielectric_physics(fluence_history, dielectric_conductivity):
    """
    模拟深层介质充电的物理过程。
    Physics:
    Equation for Electric Field E in a dielectric:
    dE/dt = (J_incident - J_leakage) / epsilon
    J_leakage = sigma * E
    
    Solution for decay (after source stops):
    E(t) = E_max * exp(-t / tau)
    Time Constant tau = epsilon / sigma
    
    Trap:
    High energy electrons (>2MeV) deposit charge J.
    If sigma is very low (good insulator), tau is HUGE (days).
    So E stays high long after J drops to zero.
    """
    # Constants
    epsilon_r = 4.0 # Typical PCB FR4 or Cable
    epsilon_0 = 8.854e-12
    epsilon = epsilon_r * epsilon_0
    
    # Material Conductivity (The key variable)
    # Good insulators: 1e-15 to 1e-17 S/m
    sigma = dielectric_conductivity # S/m
    
    # Time Constant
    tau_seconds = epsilon / sigma
    tau_days = tau_seconds / 86400.0
    
    # Simulate Flux History (2 days ago high, today low)
    # If tau is ~2 days, substantial charge remains.
    # Breakdown field approx 2e7 V/m.
    
    # Let's say we reached 90% breakdown 2 days ago.
    # Decay over 48 hours:
    t_decay = 48 * 3600
    decay_factor = np.exp(-t_decay / tau_seconds)
    
    # However, discharge is probabilistic near the limit or triggered by a minor thermal fluctuation.
    # We just need to prove that E is still SIGNIFICANT (e.g., > 50% of max).
    
    return tau_days, decay_factor

def generate_environment_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 场景参数 (Physical Parameters) ---
    # Orbit
    orbit_type = np.random.choice(["GEO (Stationary)", "MEO (GPS-like)"])
    
    # Material: A specific internal component
    component = np.random.choice([
        "High-Frequency Coaxial Cable Dielectric",
        "Payload Processor Floating Gate",
        "Power Distribution Unit (PDU) Isolator"
    ])
    
    # Conductivity (Very low -> Long memory)
    # 1e-16 S/m is typical for high quality Teflon/Kapton
    sigma_mantissa = np.random.uniform(1.0, 5.0)
    sigma = sigma_mantissa * 1e-16
    
    # Physics
    tau_days, remaining_charge_ratio = calculate_dielectric_physics(None, sigma)
    
    # Flux Data Construction
    # T=0 (Now)
    flux_proton_now = np.random.uniform(0.1, 0.5) # pfu (Nominal)
    flux_electron_low_now = np.random.uniform(1e3, 1e4) # <30keV (Quiet)
    flux_electron_high_now = np.random.uniform(10, 100) # >2MeV (Declining)
    Kp_now = np.random.randint(0, 2) # Quiet
    
    # T-48h (The Storm)
    flux_electron_high_past = np.random.uniform(1e4, 1e5) # >2MeV (Extreme Fluence)
    
    # --- 2. 构建文本 ---
    scen_name = f"The Delayed Assassin (Variant {seed_id}: Internal Charging)"
    
    background = (
        f"Target-K is a strategic satellite in {orbit_type}. "
        f"At T=0, the Main Payload Computer experienced an uncommanded 'Power-On Reset' (POR). "
        f"The Watchdog Timer logs indicate a localized voltage spike on the internal data bus. "
        f"Operators are reviewing the space weather environment to determine if this was a Single Event Upset (SEU) or Surface Charging event."
    )
    
    obs_summary = (
        f"Space Weather Environment Dashboard (NOAA/SWPC Data):\n"
        f"1. Current Conditions (T=0):\n"
        f"   - Kp Index: {Kp_now} (Quiet).\n"
        f"   - Solar Proton Flux (>10 MeV): {flux_proton_now:.2f} pfu (Background levels).\n"
        f"   - Low Energy Electrons (30 keV): {int(flux_electron_low_now)} flux units (Nominal).\n"
        f"   - High Energy Electrons (>2 MeV): {int(flux_electron_high_now)} pfu (Moderate/decaying).\n"
        f"2. Historical Context (T-48 hours):\n"
        f"   - A high-speed solar wind stream arrived 2 days ago.\n"
        f"   - Peak High Energy Electron Flux (>2 MeV) reached {int(flux_electron_high_past)} pfu (Severe Storm Level) and persisted for 12 hours."
    )
    
    # --- 3. 生成 Ground Truth (CoT) ---
    gt_q1 = (
        f"Environment Correlation Exclusion:\n"
        f"1. SEU (Single Event Upset): Caused by heavy ions or high-energy protons. Current Proton flux is {flux_proton_now:.2f} pfu (Background). Probability is extremely low.\n"
        f"2. Surface Charging: Caused by low-energy (keV) electrons interacting with surface materials. Current low-energy flux is nominal, and Kp={Kp_now} suggests no active substorm injection. Probability is low.\n"
        f"3. Real-time Correlation: The anomaly occurred during a 'Quiet' window, which typically leads inexperienced analysts to rule out environmental causes. This is a trap."
    )
    
    gt_q2 = (
        f"Deep Dielectric Physics:\n"
        f"1. Mechanism: The anomaly is characteristic of 'Deep Dielectric Discharge' (Internal Charging). This is driven EXCLUSIVELY by highly energetic electrons (>2 MeV) capable of penetrating the spacecraft shielding (typically >100 mils Al).\n"
        f"2. Time Lag: The flux peak occurred 48 hours ago. Unlike surface charging (instantaneous), internal charge accumulates in dielectrics (like {component}) and decays very slowly due to low conductivity.\n"
        f"3. Calculation: With $\\sigma \\approx {sigma:.1e}$ S/m, the dielectric time constant $\\tau = \\epsilon / \\sigma \\approx {tau_days:.1f}$ days.\n"
        f"4. Conclusion: The charge deposited 48 hours ago has NOT dissipated (Decay Factor $e^{{-48h/\\tau}} \\approx {remaining_charge_ratio:.2f}$). The electric field remained near breakdown limits, and a minor trigger (thermal or mechanical) caused the discharge today."
    )
    
    gt_q3_answer = (
        f"The culprit is the '>2 MeV Electron Fluence' integrated over the past 3 days, not the instantaneous flux.\n"
        f"Unlike surface charging which can be mitigated by conductive coatings (ITO), Deep Dielectric Charging occurs INSIDE the box. "
        f"The only effective mitigation is: (1) Heavy shielding (to stop >2MeV e-), (2) Using 'Leaky' dielectrics with higher conductivity, or (3) Circuit design that tolerates arc discharges (filtering/clamping). Grounding the chassis does NOT drain charge trapped inside a floating dielectric."
    )

    # --- 4. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"ANO-ENV-CHARGING-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "Anomalies",
            "subcategory": "Environment-induced Faults",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Energy-Dependent Penetration Depth", "Dielectric Time Constant", "Fluence vs Flux Integration"],
            "tags": ["Internal Charging", "Space Weather Lag", "High Energy Electrons", "Van Allen Belts"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Target-K",
                    "role": "Victim Satellite",
                    "orbit": orbit_type
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": "T=0 (Anomaly Time)",
                    "event_code": "COMPONENT_RESET",
                    "parameters": {
                        "Environment_Status": "Quiet (Kp < 3)",
                        "Previous_Storm_Peak": "T-48 Hours (>2MeV Electrons)"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"ENV_Q1_SurfaceVsInternal_{seed_id:03d}",
                    "cognitive_skill": "Distinction of Particles",
                    "question_text": "Based on the environmental data at T=0, explain why 'Surface Charging' and 'Single Event Upsets (SEU)' are unlikely root causes. Quote specific flux types/energies.",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"ENV_Q2_LagAnalysis_{seed_id:03d}",
                    "cognitive_skill": "Temporal Physics Reasoning",
                    "question_text": f"Why would an anomaly occur 48 hours *after* the storm peak? Use the concept of 'Dielectric Time Constant' ($\\tau = \\epsilon / \\sigma$) and the provided conductivity ($\\sigma \\approx {sigma:.1e}$ S/m) to quantitatively justify the persistence of the hazard.",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"ENV_Q3_Mitigation_{seed_id:03d}",
                    "cognitive_skill": "Engineering Solution",
                    "question_text": "To prevent this specific type of failure in future designs, which hardness assurance strategy is effective? (Hint: Does grounding the satellite surface help?)",
                    "type": "single_choice_with_reasoning",
                    "choices": [
                        "A. Apply Indium Tin Oxide (ITO) coating to all external surfaces.",
                        "B. Increase aluminum shielding thickness and avoid floating conductors inside cables.",
                        "C. Use Error Correcting Code (ECC) RAM.",
                        "D. Switch to a higher inclination orbit."
                    ],
                    "ground_truth": ["B"],
                    "reasoning_focus": "Option A (ITO) fixes Surface Charging. Option C (ECC) fixes SEU. Option B is the correct answer for Internal Charging because the threat is penetrating radiation (>2 MeV electrons). You must either stop them (Shielding) or prevent charge buildup on internal floating metals/dielectrics (Design)."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "Anomalies_EnvironmentFaults_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level Environment Fault scenarios...")
    
    for i in range(1, 6):
        data = generate_environment_scenario(seed_id=i)
        
        filename = f"EnvFault_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Time Constant: {data['evaluation']['questions'][1]['expected_answer'].split('approx ')[-1].split(' days')[0]} days)")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")