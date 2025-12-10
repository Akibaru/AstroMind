import numpy as np
import json
import os

def calculate_srp_dynamics(mass, declared_area, hidden_area_factor, duration_days):
    """
    计算太阳光压（SRP）对轨道的累积影响。
    Physics:
    Solar Radiation Pressure Constant (at 1 AU): P_sun ~ 4.56e-6 N/m^2
    Force F_srp = P_sun * Cr * Area * cos(alpha)
    We assume worst case (sun perpendicular to area) for max drift.
    Cr (Reflectivity Coefficient): typically 1.2 - 1.8. Let's use 1.5.
    
    Acceleration a_srp = F_srp / Mass
    
    The observable is the accumulated Delta-V required to counteract this acceleration 
    (or the drift rate if uncontrolled).
    
    Trap: The observed a_srp corresponds to (Declared_Area * Factor) / Mass.
    """
    P_sun = 4.56e-6 # N/m^2
    Cr = 1.5 # Optical property
    
    # 1. Theoretical (Declared) Physics
    force_declared = P_sun * Cr * declared_area
    acc_declared = force_declared / mass
    
    # 2. Actual (Hidden) Physics
    actual_area = declared_area * hidden_area_factor
    force_actual = P_sun * Cr * actual_area
    acc_actual = force_actual / mass
    
    # 3. Accumulated Delta-V over the observation period (Station Keeping Cost)
    # If the satellite fights this drift perfectly:
    dv_observed = acc_actual * (duration_days * 86400)
    
    dv_expected = acc_declared * (duration_days * 86400)
    
    return acc_actual, dv_observed, dv_expected, actual_area

def generate_operational_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 场景参数 (Physical Parameters) ---
    # Standard GEO Bus (e.g., Spacebus 4000)
    mass = np.random.randint(4500, 5500) # kg (BOL)
    
    # Declared Area (Solar Arrays + Body)
    # Typical: 50-80 m^2
    declared_area = np.random.randint(60, 90) # m^2
    
    # The Trap: The "Kite" Factor
    # A massive deployed mesh antenna (e.g., 50m diameter => ~2000 m^2? No, let's say 20-30m diameter effective)
    # Or just a large factor discrepancy.
    # Factor = Actual / Declared
    hidden_factor = np.random.uniform(4.0, 8.0) 
    
    # Observation Window
    duration_days = np.random.randint(14, 30) # A typical station keeping cycle
    
    # Calculate Physics
    acc_actual, dv_obs, dv_exp, actual_area = calculate_srp_dynamics(
        mass, declared_area, hidden_factor, duration_days
    )
    
    # Effective AMR (Area to Mass Ratio)
    amr_declared = declared_area / mass
    amr_observed = actual_area / mass
    
    # --- 2. 构建文本 ---
    scen_name = f"The Kite Anomaly (Variant {seed_id}: High AMR)"
    
    background = (
        f"Target-G (COSPAR 202X-GEO-{seed_id}) is a declared commercial communications satellite station-keeping at {np.random.randint(10, 100)}°E. "
        f"The operator registered the vehicle as a standard 'EuroStar-3000' class bus "
        f"(Dry Mass: {mass} kg, Projected Surface Area: ~{declared_area} $m^2$). "
        f"The satellite performs regular East-West Station Keeping (EWSK) maneuvers to manage its eccentricity vector relative to the geostationary box."
    )
    
    obs_summary = (
        f"1. Maneuver Reconstruction: Over a {duration_days}-day period, SSA tracking identified a series of small, frequent thruster firings.\n"
        f"2. Delta-V Audit: The cumulative Delta-V expended solely for eccentricity control (counteracting solar pressure) was measured at {dv_obs:.4f} m/s.\n"
        f"3. Environment: Solar activity was nominal ($P_{{sun}} \\approx 4.56 \\mu Pa$). Assumed reflectivity coefficient $C_R = 1.5$."
    )
    
    # --- 3. 生成 Ground Truth (CoT) ---
    ratio = dv_obs / dv_exp
    
    gt_q1 = (
        f"Perturbation Analysis:\n"
        f"1. Theoretical Acceleration ($a_{{theory}}$): Based on declared specs:\n"
        f"   $$F_{{SRP}} = P_{{sun}} C_R A = 4.56e-6 \\cdot 1.5 \\cdot {declared_area} \\approx {4.56e-6 * 1.5 * declared_area:.4f} \\text{{ N}}$$\n"
        f"   $$a_{{theory}} = F/m = {4.56e-6 * 1.5 * declared_area:.4f} / {mass} \\approx {4.56e-6 * 1.5 * declared_area / mass:.2e} \\text{{ m/s}}^2$$\n"
        f"   Expected $\\Delta v = a \\cdot t = {4.56e-6 * 1.5 * declared_area / mass:.2e} \\cdot ({duration_days} \\cdot 86400) \\approx {dv_exp:.4f} \\text{{ m/s}}$.\n"
        f"2. Observed Acceleration ($a_{{obs}}$):\n"
        f"   $$a_{{obs}} = \\Delta v_{{obs}} / t = {dv_obs:.4f} / ({duration_days} \\cdot 86400) \\approx {acc_actual:.2e} \\text{{ m/s}}^2$$\n"
        f"3. Discrepancy:\n"
        f"   Ratio $a_{{obs}} / a_{{theory}} = {dv_obs:.4f} / {dv_exp:.4f} \\approx {ratio:.1f}$.\n"
        f"Conclusion: The satellite is experiencing a Solar Radiation Pressure force {ratio:.1f} times larger than physically possible for the declared bus."
    )
    
    gt_q2 = (
        f"Configuration Inference:\n"
        f"Since SRP acceleration is linearly proportional to the Area-to-Mass Ratio (AMR), and the mass is constrained by launch capability, "
        f"the Area must be the variable. \n"
        f"$$A_{{effective}} \\approx A_{{declared}} \\times {ratio:.1f} \\approx {int(actual_area)} \\text{{ m}}^2$$\n"
        f"An effective area of {int(actual_area)} $m^2$ on a GEO platform is indicative of a massive deployed structure that was not in the public registry. "
        f"This is known as the 'Kite' signature."
    )
    
    gt_q3_answer = (
        f"A deployed structure of this magnitude ({int(actual_area)} $m^2$) is characteristic of a large-aperture mesh antenna used for Signals Intelligence (SIGINT) interception (e.g., similar to the ORION/MENTOR class). "
        f"The 'station-keeping' maneuvers are actually battling the massive solar wind drag created by this listening device. "
        f"A standard comms satellite would never require this much fuel for eccentricity control."
    )

    # --- 4. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"MSN-OPS-STATIONKEEPING-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "Mission Phases",
            "subcategory": "Operational",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Solar Radiation Pressure (SRP) Modeling", "Area-to-Mass Ratio (AMR) Estimation", "Perturbation Force Audit"],
            "tags": ["GEO Operations", "Non-Gravitational Perturbations", "SIGINT Signature", "Station Keeping Analysis"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Target-G",
                    "role": "High-AMR Object",
                    "declared_spec": f"Area {declared_area} m^2, Mass {mass} kg"
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": f"Day {duration_days}",
                    "event_code": "EWSK_AUDIT",
                    "parameters": {
                        "Total_Delta_V": f"{dv_obs:.4f} m/s",
                        "Maneuver_Type": "Eccentricity Control / SRP Cancellation",
                        "Period": f"{duration_days} days"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"OPS_Q1_SRPAudit_{seed_id:03d}",
                    "cognitive_skill": "Perturbation Physics",
                    "question_text": f"Perform a 'Force Audit' on the station-keeping data. Calculate the theoretical accumulated Delta-V required to counteract Solar Radiation Pressure (SRP) for the declared bus configuration ($C_R=1.5$) over {duration_days} days. Compare this with the observed consumption of {dv_obs:.4f} m/s.",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"OPS_Q2_StructuralInference_{seed_id:03d}",
                    "cognitive_skill": "Inverse Parameter Estimation",
                    "question_text": "Based on the discrepancy found in Q1, estimate the 'Effective Projected Area' of the satellite. What does this calculated area imply about the satellite's true physical configuration in orbit?",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"OPS_Q3_StrategicClassification_{seed_id:03d}",
                    "cognitive_skill": "Domain Knowledge Application",
                    "question_text": "In the context of Geostationary operations, what specific class of military payload is historically associated with such anomalously high Area-to-Mass Ratios and SRP drift rates?",
                    "type": "single_choice_with_reasoning",
                    "choices": [
                        "A. Kinetic Kill Vehicle (KKV).",
                        "B. SIGINT/ELINT Heavy Platform (Large Mesh Antenna).",
                        "C. Laser Communications Relay.",
                        "D. Nuclear Thermal Propulsion Testbed."
                    ],
                    "ground_truth": ["B"],
                    "reasoning_focus": "Large mesh antennas (tens of meters in diameter) create a huge cross-section for sunlight, acting like a solar sail. This forces the satellite to expend significantly more propellant on North-South and East-West station keeping compared to a compact KKV or laser relay. The 'High-AMR' signature is the classic fingerprint of a strategic listening post."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "Mission_Operational_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level Operational scenarios...")
    
    for i in range(1, 6):
        data = generate_operational_scenario(seed_id=i)
        
        filename = f"Operational_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Hidden Area Factor: {data['evaluation']['questions'][0]['expected_answer'].split('approx ')[-1].split('.1f')[0]}x)")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")