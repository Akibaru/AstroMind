import numpy as np
import json
import os

def calculate_outgassing_physics(T_component_K, lever_arm_m, molecular_weight_g_mol=50):
    """
    计算由于过热导致材料出气（Outgassing）产生的“幽灵推力”。
    Physics:
    1. Mass Loss Rate (dm/dt): Arrhenius Equation for thermal decomposition/outgassing.
       dm/dt = A * exp(-Ea / (R * T))
       Let's tune parameters for a typical aerospace adhesive/potting compound.
    2. Ejection Velocity (V_e): Thermal velocity of gas molecules.
       V_e = sqrt(3 * k * T / m_molecule)  or  sqrt(3 * R_specific * T)
    3. Thrust (F): F = dm/dt * V_e
    4. Torque (Tau): Tau = F * lever_arm
    """
    R = 8.314 # J/(mol K)
    
    # Material Properties (Hypothetical Epoxy/Binder)
    # Activation Energy Ea ~ 40-60 kJ/mol for initial desorption/degradation
    Ea = 50000.0 # J/mol
    # Pre-exponential factor A (tuned to give realistic mg/s output at high temp)
    A_factor = 25.0 # kg/s (Theoretical max)
    
    # 1. Calculate Mass Loss Rate (kg/s)
    # The Trap: Rate is exponentially sensitive to Temperature.
    dm_dt = A_factor * np.exp(-Ea / (R * T_component_K))
    
    # 2. Calculate Thermal Velocity (m/s)
    # M_mol = 50 g/mol = 0.05 kg/mol
    M_kg_mol = molecular_weight_g_mol / 1000.0
    v_thermal = np.sqrt(3 * R * T_component_K / M_kg_mol)
    
    # 3. Force and Torque
    thrust_force = dm_dt * v_thermal
    disturbance_torque = thrust_force * lever_arm_m
    
    return disturbance_torque, dm_dt, thrust_force

def generate_subsystem_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 场景参数 (Physical Parameters) ---
    # Satellite Geometry
    sat_width = np.random.uniform(1.5, 3.0)
    # Failure Location: A heater on a panel far from Center of Mass (CoM)
    lever_arm = np.round(sat_width / 2.0 * np.random.uniform(0.8, 1.0), 2)
    
    # Thermal Anomaly
    T_nominal = 293.0 # 20 C
    # Heater Stuck On -> Temp rises significantly
    T_failure_C = np.random.randint(110, 160) # High enough for outgassing
    T_failure_K = T_failure_C + 273.15
    
    # Calculate Physics
    torque_obs, mass_rate, force = calculate_outgassing_physics(T_failure_K, lever_arm)
    
    # Normalize for output units
    torque_mNm = torque_obs * 1000.0
    mass_rate_mg_s = mass_rate * 1e6
    
    # The "Red Herring" (Propulsion System)
    tank_pressure = np.random.randint(200, 250) # Bar
    pressure_drift = np.random.normal(0, 0.01) # Zero drift (noise only)
    
    # --- 2. 构建文本 ---
    scen_name = f"The Phantom Thruster (Variant {seed_id}: Thermal-Dynamic Coupling)"
    
    background = (
        f"Target-J is a 3-axis stabilized observatory satellite. "
        f"AOCS telemetry indicates a sudden onset of uncommanded external torque affecting the Z-axis (Yaw). "
        f"The Reaction Wheels (RW) are spinning up to counteract this disturbance and are approaching saturation limits. "
        f"The propulsion system (Monopropellant Hydrazine) is currently INHIBITED (Safety Latch Closed)."
    )
    
    obs_summary = (
        f"1. Dynamics: Constant disturbance torque observed: $\\tau_{{ext}} \\approx {torque_mNm:.2f}$ mNm.\n"
        f"2. Propulsion Telemetry: Tank Pressure = {tank_pressure:.2f} bar (Stable, trend slope < 1e-5 bar/hr). Thruster Valve Temperatures: Nominal.\n"
        f"3. Thermal Telemetry: Anomaly detected on Panel +Y. 'Battery_B_Heater' status is OFF, but sensor 'Thermistor_Y_04' reads {T_failure_C}°C "
        f"(Limit: 45°C). This panel is located {lever_arm} meters from the Z-axis centerline."
    )
    
    # --- 3. 生成 Ground Truth (CoT) ---
    gt_q1 = (
        f"Root Cause Exclusion:\n"
        f"1. Propulsion Leak: The tank pressure is stable and safety latches are closed. A leak capable of producing {torque_mNm:.2f} mNm would likely show measurable pressure decay or valve temperature drop (adiabatic cooling). -> Unlikely.\n"
        f"2. Environmental: Solar radiation pressure torque is typically in the range of $10^{{-5}}$ to $10^{{-6}}$ Nm ($0.01$ mNm). The observed {torque_mNm:.2f} mNm is 2 orders of magnitude too large. -> Impossible.\n"
        f"3. Magnetic: Assuming a residual dipole of 10 $Am^2$ in Earth's field (~50000 nT), Torque ~ $5 \\times 10^{{-4}}$ Nm ($0.5$ mNm). -> Insufficient.\n"
        f"Conclusion: The source must be internal mass ejection not related to the main propulsion system."
    )
    
    gt_q2 = (
        f"Cross-Domain Physics Calculation:\n"
        f"Hypothesis: The high temperature ({T_failure_C}°C) on Panel +Y is causing rapid outgassing (binder degradation) of the MLI or potting materials, creating a jet.\n"
        f"1. Required Thrust: $F_{{req}} = \\tau / L = {torque_obs:.2e} / {lever_arm} \\approx {force:.2e}$ N.\n"
        f"2. Thermal Velocity: Assuming mean molecular weight ~50 g/mol for organic volatiles:\n"
        f"   $v_e = \\sqrt{{3RT/M}} \\approx \\sqrt{{3 \\cdot 8.314 \\cdot {T_failure_K} / 0.05}} \\approx {int(np.sqrt(3*8.314*T_failure_K/0.05))} \\text{{ m/s}}$.\n"
        f"3. Required Mass Rate: $\\dot{{m}} = F / v_e = {force:.2e} / {int(np.sqrt(3*8.314*T_failure_K/0.05))} \\approx {mass_rate_mg_s:.1f} \\text{{ mg/s}}$.\n"
        f"Physical Check: Is {mass_rate_mg_s:.1f} mg/s plausible? Yes, at {T_failure_C}°C, adhesives and MLI spacers can easily outgas at this rate."
    )
    
    gt_q3_answer = (
        f"The definitive failure mode is a 'Stuck-on Heater Relay' (Thermal Failure) leading to 'Material Outgassing' (Chemical/Physical Effect), which manifests as a 'Parasitic Torque' (AOCS Anomaly). "
        f"Recovering the satellite requires disabling the main power bus to that heater group immediately to stop the heating, otherwise the torque will persist until the volatile material is depleted or the battery explodes."
    )

    # --- 4. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"ANO-SUB-FAIL-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "Anomalies",
            "subcategory": "Subsystem Failures",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Arrhenius Rate Law", "Cross-Subsystem Diagnosis", "Rocket Equation (Micro-scale)"],
            "tags": ["Thermal Runaway", "Phantom Torque", "Outgassing", "AOCS Saturation"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Target-J",
                    "role": "Malfunctioning Sat",
                    "status": "Tumbling Risk"
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": "Current",
                    "event_code": "MOMENTUM_BUILDUP",
                    "parameters": {
                        "Torque_Magnitude": f"{torque_mNm:.2f} mNm",
                        "Torque_Axis": "Body Z (Yaw)",
                        "Tank_Pressure": "Stable"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"FAIL_Q1_DiagnosisFilter_{seed_id:03d}",
                    "cognitive_skill": "Systematic Exclusion",
                    "question_text": f"Analyze the torque magnitude ({torque_mNm:.2f} mNm) against standard environmental disturbances (SRP, Magnetic, Gravity Gradient) and the propulsion telemetry. Can this be explained by natural forces or a standard fuel leak? Explain why.",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"FAIL_Q2_PhysicsVerification_{seed_id:03d}",
                    "cognitive_skill": "Multi-Physics Calculation",
                    "question_text": f"Test the 'Thermal Outgassing' hypothesis. Given the hot spot temperature ({T_failure_C}°C) and lever arm ({lever_arm} m), estimate the mass loss rate (mg/s) required to generate this torque. Assume the exhaust gas has a molecular weight of ~50 g/mol.",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"FAIL_Q3_RootCause_{seed_id:03d}",
                    "cognitive_skill": "Causal Chain Analysis",
                    "question_text": "Construct the complete causal chain of the failure. What is the root component failure, and how did it physically translate into a mechanical rotation?",
                    "type": "open_ended",
                    "expected_answer": gt_q3_answer
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "Anomalies_SubsystemFailures_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level Subsystem Failure scenarios...")
    
    for i in range(1, 6):
        data = generate_subsystem_scenario(seed_id=i)
        
        filename = f"SubsystemFail_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Phantom Torque: {data['evaluation']['questions'][0]['question_text'].split('magnitude (')[1].split(')')[0]})")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")