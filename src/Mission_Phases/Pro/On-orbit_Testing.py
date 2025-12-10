import numpy as np
import json
import os

def calculate_transient_thermal_power(mass, cp, area, epsilon, T_start, T_peak, duration_sec):
    """
    计算非稳态热平衡下的真实输入功率。
    Physics:
    Energy Balance: P_in = P_out (Radiative) + P_stored (Thermal Inertia)
    
    1. Radiative Loss (Approximate at average temp for simplicity, or peak for worst case):
       P_rad = epsilon * sigma * Area * (T^4 - T_space^4)
       Let's use T_avg for the interval to be fair.
       
    2. Thermal Storage (The hidden term):
       P_store = mass * cp * (dT / dt)
    
    Sigmoid-like heating implies P_in is constant, T rises until equilibrium.
    But we are looking at the initial ramp-up phase where dT/dt is high.
    """
    sigma = 5.67e-8
    T_space = 3.0 # K
    
    dT = T_peak - T_start
    dT_dt = dT / duration_sec
    
    T_avg = (T_start + T_peak) / 2.0
    
    # 1. Radiative Power (The visible part)
    P_rad = epsilon * sigma * area * (T_avg**4 - T_space**4)
    
    # 2. Storage Power (The invisible part, usually dominant in fast heating)
    P_store = mass * cp * dT_dt
    
    P_total_required = P_rad + P_store
    
    return P_total_required, P_rad, P_store

def generate_testing_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 场景参数 (Physical Parameters) ---
    # Radiator Panel Specs (Aluminum Honeycomb)
    panel_mass = np.random.randint(20, 50) # kg (effective thermal mass)
    panel_cp = 900 # J/kg*K (Aluminum approx)
    panel_area = np.round(np.random.uniform(2.0, 4.0), 1) # m^2
    panel_epsilon = np.round(np.random.uniform(0.75, 0.85), 2) # OSR Radiator
    
    # The Event: Rapid Heating in Eclipse
    T_start = np.random.randint(250, 270) # K (Cold soak start)
    delta_T = np.random.randint(40, 60) # K (Massive jump)
    T_peak = T_start + delta_T
    
    # Fast duration (Pulse heating)
    duration = np.random.randint(60, 120) # seconds
    
    # Declared Intent (The Cover Story)
    declared_power = np.random.randint(50, 150) # W (e.g., "CCD Cooling" or "Heater")
    
    # Calculate Physics
    P_total, P_rad, P_store = calculate_transient_thermal_power(
        panel_mass, panel_cp, panel_area, panel_epsilon, T_start, T_peak, duration
    )
    
    # Battery Implication
    # Assume 28V bus. Current = P / V.
    bus_voltage = 28
    current_draw = P_total / bus_voltage
    
    # --- 2. 构建文本 ---
    scen_name = f"The Dark Fire (Variant {seed_id}: Transient Thermal)"
    
    background = (
        f"Target-F (Mass: ~2000kg) entered the Earth's shadow (Eclipse) at T+0. "
        f"Operators declared the satellite would enter 'Safe Mode' with a minor 'Instrument Calibration' "
        f"consuming {declared_power} Watts nominal power. "
        f"The satellite is equipped with a primary radiator panel (Area: {panel_area} $m^2$, "
        f"Effective Thermal Mass: {panel_mass} kg, Specific Heat: {panel_cp} J/kg·K, $\\epsilon$: {panel_epsilon})."
    )
    
    obs_summary = (
        f"Space-based Infrared System (SBIRS) staring sensors detected a significant thermal anomaly during the eclipse.\n"
        f"Radiometric Temperature Profile of the Radiator:\n"
        f"- T=0s: {T_start} K (Stable)\n"
        f"- T={duration}s: {T_peak} K (Peak)\n"
        f"- Linear heating rate observed: {delta_T/duration:.2f} K/s.\n"
        f"No orbital maneuvers were performed."
    )
    
    # --- 3. 生成 Ground Truth (CoT) ---
    gt_q1 = (
        f"Transient Thermodynamics Analysis:\n"
        f"1. Physics Model: The total power dissipated ($P_{{in}}$) equals the sum of radiative loss ($P_{{rad}}$) and the rate of change of internal energy ($P_{{store}}$).\n"
        f"   $$P_{{in}} = \\epsilon \\sigma A (T^4 - T_{{space}}^4) + m C_p \\frac{{dT}}{{dt}}$$\n"
        f"2. Radiative Term (Approx using average T={int((T_start+T_peak)/2)}K):\n"
        f"   $$P_{{rad}} \\approx {panel_epsilon} \\times 5.67e-8 \\times {panel_area} \\times ({int((T_start+T_peak)/2)}^4) \\approx {int(P_rad)} \\text{{ W}}$$\n"
        f"3. Storage Term (Thermal Inertia):\n"
        f"   $$P_{{store}} = {panel_mass} \\text{{ kg}} \\times {panel_cp} \\text{{ J/kgK}} \\times \\frac{{{delta_T}}}{{{duration}}} \\text{{ K/s}} \\approx {int(P_store)} \\text{{ W}}$$\n"
        f"4. Total Power:\n"
        f"   $$P_{{total}} = {int(P_rad)} + {int(P_store)} \\approx {int(P_total)} \\text{{ W}}$$\n"
        f"5. Verification: The calculated power ({int(P_total)} W) is roughly {int(P_total/declared_power)}x higher than the declared value ({declared_power} W)."
    )
    
    gt_q2 = (
        f"Power Subsystem Inference:\n"
        f"Drawing ~{int(P_total)} W from a standard 28V bus implies a discharge current of $I = P/V \\approx {int(current_draw)}$ Amps. "
        f"Standard satellite batteries (Li-Ion) are typically designed for steady-state housekeeping loads (e.g., C/2 or 1C rates). "
        f"A discharge of this magnitude in Eclipse implies the presence of a specialized 'Burst Power' subsystem, "
        f"likely involving Supercapacitors or High-Discharge-Rate Lithium Polymer banks, typically reserved for high-energy payloads."
    )
    
    gt_q3_answer = (
        f"Given the Eclipse timing (to hide visible signatures) and the multi-kilowatt thermal dump ({int(P_total/1000)} kW) into a dummy load (no RF output detected), "
        f"the most likely mission profile is a 'Dry Fire' test of a Directed Energy Weapon (Laser or High-Power Microwave) cooling loop. "
        f"The heat spike corresponds to the inefficiency waste heat of a weapon system being tested without opening the shutter."
    )

    # --- 4. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"MSN-TEST-THERMAL-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "Mission Phases",
            "subcategory": "On-orbit Testing",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Transient Heat Transfer", "Thermal Inertia Calculation", "Battery Discharge Analysis"],
            "tags": ["Thermal Anomaly", "Directed Energy Weapon", "Power Systems", "Eclipse Ops"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Target-F",
                    "role": "High Energy Platform",
                    "declared_state": f"Idle ({declared_power}W)"
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": f"T+{duration}s",
                    "event_code": "IR_FLARE_DETECTION",
                    "parameters": {
                        "T_peak": f"{T_peak} K",
                        "Heating_Rate": f"{delta_T/duration:.2f} K/s",
                        "Eclipse_Status": "In Shadow"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"TEST_Q1_PowerAudit_{seed_id:03d}",
                    "cognitive_skill": "Transient Physics Analysis",
                    "question_text": f"Calculate the true electrical power dissipation required to generate this temperature rise. You MUST account for both the radiative heat loss ($P_{{rad}}$) and the thermal energy stored in the panel mass ($P_{{store}}$). Is the operator's claim of {declared_power}W physically possible?",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"TEST_Q2_BusConstraint_{seed_id:03d}",
                    "cognitive_skill": "Subsystem Sizing",
                    "question_text": f"Assuming a standard 28V DC bus, calculate the current draw implied by your result in Q1. What does this magnitude (~{int(current_draw)} A) suggest about the satellite's battery technology, considering this occurred during an eclipse?",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"TEST_Q3_PayloadID_{seed_id:03d}",
                    "cognitive_skill": "Strategic Inference",
                    "question_text": "Synthesizing the eclipse timing, the lack of external RF signals, and the multi-kilowatt 'Dark Fire' thermal signature, what specific type of payload test was likely performed?",
                    "type": "single_choice_with_reasoning",
                    "choices": [
                        "A. Calibration of a Cryocooler for a sensitive IR sensor.",
                        "B. 'Dry Fire' test of a Directed Energy Weapon (Laser/HPM) dumping heat to a dummy load.",
                        "C. Rapid battery charging using solar panels.",
                        "D. Standard station-keeping thruster warm-up."
                    ],
                    "ground_truth": ["B"],
                    "reasoning_focus": "Option A (Cryocooler) typically consumes hundreds of Watts, not kilowatts. Option C is impossible in Eclipse. Option D (Thrusters) are localized and don't heat the main radiator to such extremes. The multi-kW signature without external emission is the hallmark of a DEW system dumping its waste heat into the thermal bus during a closed-shutter test."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "Mission_OnOrbitTesting_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level On-orbit Testing scenarios...")
    
    for i in range(1, 6):
        data = generate_testing_scenario(seed_id=i)
        
        filename = f"Testing_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Hidden Power: {data['evaluation']['questions'][0]['expected_answer'].split('approx ')[-1].split(' W')[0]} W)")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")