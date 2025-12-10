import numpy as np
import json
import os

def calculate_coupled_dynamics(declared_mass, lever_arm, delta_H):
    """
    计算基于宣称质量的理论 Delta-V。
    Physics:
    1. Momentum Dump: Delta_H = Torque * t = (Force * Lever_Arm) * t
    2. Impulse: J = Force * t = Delta_H / Lever_Arm
    3. Delta_V = J / Mass
    """
    # Impulse (N*s) derived from Rotational change
    impulse = delta_H / lever_arm
    
    # Expected Delta V if the satellite mass is as declared
    delta_v_expected = impulse / declared_mass
    
    return impulse, delta_v_expected

def generate_momentum_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 随机化场景参数 (Satellite Physics) ---
    # Scenario: A "Standard" Comms or Weather Sat (Bus type: Express-2000 or similar)
    declared_mass = np.random.randint(1000, 2500) # kg
    
    # The Trap: Hidden Mass Factor (e.g., Docked service vehicle, hidden heavy payload)
    # Mass Discrepancy: 1.5x to 2.5x heavier than declared
    mass_multiplier = np.random.uniform(1.8, 2.5)
    actual_mass = int(declared_mass * mass_multiplier)
    
    # Thruster Geometry
    # Thrusters are mounted on the corners, firing to create torque.
    # Lever arm from Center of Mass (CoM) to thruster vector
    lever_arm = np.round(np.random.uniform(0.8, 1.5), 2) # meters
    
    # Momentum Dump Event
    # A significant desaturation event (accumulated over days)
    delta_H = np.random.randint(50, 150) # Nms (Newton-meter seconds)
    
    # Calculate Physics
    impulse_generated = delta_H / lever_arm
    
    # The Observable Truth (What the radar sees)
    # We add a tiny bit of measurement noise (1-2%) to make it realistic
    delta_v_true_physics = impulse_generated / actual_mass
    measurement_noise = np.random.normal(0, delta_v_true_physics * 0.01)
    observed_delta_v = np.round(delta_v_true_physics + measurement_noise, 4) # m/s
    
    # The "Cover Story" Expectation
    expected_delta_v_if_honest = impulse_generated / declared_mass
    
    # --- 2. 构建文本 ---
    scen_name = f"The Heavy Shadow (Variant {seed_id}: Mass Discrepancy)"
    
    background = (
        f"Target-C is registered as a civilian Earth Observation satellite (Declared Dry Mass: {declared_mass} kg). "
        f"Operators reported a routine 'Reaction Wheel Desaturation' maneuver to manage accumulated momentum drift. "
        f"The maneuver utilized the standard monopropellant thrusters mounted on the +/-Y panels "
        f"(Thruster Lever Arm relative to CoM: {lever_arm} m). "
        f"No orbital slot change was scheduled."
    )
    
    obs_summary = (
        f"1. Telemetry Intercept: Reaction wheel speeds dropped significantly, corresponding to a total angular momentum dump of "
        f"$\Delta H = {delta_H}$ Nms.\n"
        f"2. Space Surveillance Network (SSN) Data: High-precision radar tracked the satellite during the burn window. "
        f"A residual translational velocity change (Delta-v) of {observed_delta_v} m/s was detected along the thruster firing vector."
    )
    
    # --- 3. 生成 Ground Truth (CoT) ---
    ratio = expected_delta_v_if_honest / observed_delta_v
    
    gt_q1 = (
        f"Coupled Dynamics Analysis:\n"
        f"1. Impulse Derivation: The firing was for momentum management. The relationship between Angular Momentum change ($\Delta H$) "
        f"and Translational Impulse ($J$) is governed by the lever arm ($L$): \n"
        f"   $$J = F \\cdot \\Delta t = \\frac{{\\tau \\cdot \\Delta t}}{{L}} = \\frac{{\\Delta H}}{{L}}$$\n"
        f"   Substituting values: $J = {delta_H} / {lever_arm} \\approx {impulse_generated:.2f}$ Ns.\n"
        f"2. Mass Estimation (Inverse Problem): Using the observed translational change $\Delta v_{{obs}} = {observed_delta_v}$ m/s:\n"
        f"   $$M_{{effective}} = \\frac{{J}}{{\\Delta v_{{obs}}}} = \\frac{{{impulse_generated:.2f}}}{{{observed_delta_v}}} \\approx {int(impulse_generated/observed_delta_v)} \text{{ kg}}$$\n"
        f"3. Discrepancy Check: The declared mass is {declared_mass} kg. The physics-derived effective mass is ~{int(impulse_generated/observed_delta_v)} kg.\n"
        f"   Ratio: The satellite is approximately {ratio:.1f}x heavier than its official specification."
    )
    
    gt_q2 = (
        f"Intent Inference:\n"
        f"A mass discrepancy of this magnitude ({ratio:.1f}x) cannot be explained by fuel load or sensor error. "
        f"It indicates that Target-C is not the standalone civilian bus it claims to be. "
        f"The most likely strategic intent is that Target-C is acting as a 'Host' for a massive undisclosed parasitic payload, "
        f"or it has clandestinely docked with another object (e.g., a non-cooperative service vehicle or debris removal testbed) "
        f"without reporting the conjunction. The 'Momentum Dump' was likely timed to mask the station-keeping required for this extra mass."
    )

    # --- 4. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"BHV-ATT-MOMENTUM-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "Attitude Adjustments",
            "subcategory": "Momentum Management",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Rotational-Translational Coupling", "Impulse Derivation", "Mass Property Inverse Estimation"],
            "tags": ["Coupled Dynamics", "Mass Deception", "Hidden Payload", "Space Forensics"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Target-C",
                    "role": "Suspected Host / Deceptive Actor",
                    "declared_mass": f"{declared_mass} kg"
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": "T_event",
                    "event_code": "MOMENTUM_DUMP_MANEUVER",
                    "parameters": {
                        "Delta_H_Telemetry": f"{delta_H} Nms",
                        "Observed_Delta_V": f"{observed_delta_v} m/s",
                        "Thruster_Config": "Coupled Force/Torque"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"MOM_Q1_MassAudit_{seed_id:03d}",
                    "cognitive_skill": "Inverse Dynamics",
                    "question_text": "Perform a 'Physics Audit' of the event. By coupling the rotational data ($\Delta H$) with the translational observation ($\Delta v$), calculate the 'Effective Inertial Mass' of the satellite during this maneuver. Does it match the declared registry?",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"MOM_Q2_Strategic_{seed_id:03d}",
                    "cognitive_skill": "Anomaly Interpretation",
                    "question_text": "Based on the mass discrepancy identified in Q1, what is the most plausible strategic explanation for the satellite's configuration? Why would an operator use a standard momentum dump to hide this?",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"MOM_Q3_Confirmation_{seed_id:03d}",
                    "cognitive_skill": "Oscillation Analysis",
                    "question_text": "If the satellite is indeed heavily laden with an attached undeclared payload (increasing moments of inertia $I_{new}$), how would the frequency of its Nutation (wobble after thruster firing) compare to the nominal baseline? Assumes major-axis spin or bias momentum.",
                    "type": "single_choice_with_reasoning",
                    "choices": [
                        "A. Nutation frequency would increase (wobble faster).",
                        "B. Nutation frequency would decrease (wobble slower).",
                        "C. Nutation frequency is independent of transverse inertia.",
                        "D. The satellite would immediately become unstable and tumble."
                    ],
                    "ground_truth": ["B"],
                    "reasoning_focus": "Nutation frequency $\omega_n$ for a spinner or bias-momentum satellite is proportional to the ratio of Inertias (e.g., $\lambda = \omega_s (I_s/I_t - 1)$ or similar Euler forms). If a large payload is attached, the Transverse Inertia ($I_t$) generally increases significantly more than the Spin Axis Inertia ($I_s$) (unless the payload is a flat disk on the spin axis, which is rare). Increasing the 'resistance' to wobble ($I_t$) typically slows down the nutation rate/frequency, making the motion more sluggish."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "Attitude_MomentumManagement_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level Momentum Management scenarios...")
    
    for i in range(1, 6):
        data = generate_momentum_scenario(seed_id=i)
        
        filename = f"Momentum_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Mass Ratio Discrepancy: {data['metadata']['scenario_name'].split('Variant ')[1]})")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")