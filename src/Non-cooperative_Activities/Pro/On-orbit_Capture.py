import numpy as np
import json
import os

def calculate_tractor_physics(mass_target, mass_chaser, separation_m, voltage_target, voltage_chaser, radius_m=2.0):
    """
    对比万有引力拖船和静电拖船的力学量级。
    Physics:
    1. Gravity Force: F_g = G * m1 * m2 / r^2
    2. Electrostatic Force (Coulomb): F_e = k_e * Q1 * Q2 / r^2
       Approximation: Sphere Capacitance C = 4 * pi * eps_0 * R
       Q = C * V
       F_e = k_e * (4*pi*eps_0*R*V1) * (4*pi*eps_0*R*V2) / r^2
       Simplifies to: F_e = 4 * pi * eps_0 * R^2 * V1 * V2 / r^2  (Interaction term needs care, this is rough upper bound)
       Let's use the interaction force between two charged spheres:
       F_e approx (Q1 * Q2) / (4 * pi * eps_0 * r^2)
    """
    G = 6.674e-11
    eps_0 = 8.854e-12
    k_e = 1 / (4 * np.pi * eps_0)
    
    # 1. Gravity Calculation
    F_gravity = G * mass_target * mass_chaser / (separation_m**2)
    
    # 2. Electrostatic Calculation
    # Capacitance of isolated sphere approx
    C_target = 4 * np.pi * eps_0 * radius_m
    C_chaser = 4 * np.pi * eps_0 * radius_m
    
    Q_target = C_target * voltage_target
    Q_chaser = C_chaser * voltage_chaser
    
    # Force (Attractive if signs opposite)
    # Note: If r is small relative to radius, induction effects increase force. 
    # At separation >> radius, point charge approx holds.
    F_coulomb = abs(k_e * Q_target * Q_chaser / (separation_m**2))
    
    # Acceleration induced on Target
    acc_target_coulomb = F_coulomb / mass_target
    acc_target_gravity = F_gravity / mass_target
    
    return F_gravity, F_coulomb, acc_target_coulomb

def generate_capture_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 场景参数 (Physical Parameters) ---
    # Target (The Victim)
    m_target = np.random.randint(2000, 3000) # kg
    r_target = 2.5 # m (radius approx)
    # Natural GEO charging (Negative)
    v_target = np.random.randint(-5000, -1000) # Volts (e.g., -2kV)
    
    # Chaser (The Aggressor)
    m_chaser = np.random.randint(400, 800) # kg
    # Active Charging (Positive High Voltage)
    v_chaser = np.random.randint(20000, 40000) # Volts (+30kV is feasible)
    
    # Geometry
    separation = np.random.randint(15, 30) # meters (Close formation)
    
    # Physics
    F_g, F_e, a_target = calculate_tractor_physics(m_target, m_chaser, separation, v_target, v_chaser, r_target)
    
    # Convert to readable units
    F_e_mN = F_e * 1000.0
    F_g_pN = F_g * 1e12
    ratio = F_e / F_g
    
    # Drift Observables
    # Distance moved in 24 hours: d = 0.5 * a * t^2
    t_sec = 24 * 3600
    drift_distance = 0.5 * a_target * t_sec**2
    
    # --- 2. 构建文本 ---
    scen_name = f"The Coulomb Heist (Variant {seed_id}: Electrostatic Tractor)"
    
    background = (
        f"Target-N (Mass: {m_target} kg) is a GEO communications satellite. "
        f"A non-cooperative servicer, Chaser-Y (Mass: ~{m_chaser} kg), has approached and established a relative hover "
        f"at a range of {separation} meters. "
        f"Visual sensors confirm NO physical contact (no grappling arm deployed, no net). "
        f"Chaser-Y is maintaining position using minor cold-gas thruster firings."
    )
    
    obs_summary = (
        f"Orbital Dynamics Anomaly (T+24h):\n"
        f"1. Target-N is experiencing an unexplained continuous acceleration of magnitude $a \\approx {a_target:.2e} m/s^2$ towards Chaser-Y.\n"
        f"2. Total Displacement: Target-N has drifted {drift_distance:.1f} meters off its predicted slot in 24 hours.\n"
        f"3. Target Status: No telemetry indicates propulsion leaks or venting. \n"
        f"4. Chaser Status: Emitting a faint, continuous broad-spectrum RF noise and weak ion signature."
    )
    
    # --- 3. 生成 Ground Truth (CoT) ---
    gt_q1 = (
        f"Force Magnitude Audit (Gravity vs. Unknown):\n"
        f"1. Hypothesis 1: Gravity Tractor ($F_g$).\n"
        f"   $$F_g = \\frac{{G m_1 m_2}}{{r^2}} = \\frac{{6.67e-11 \\cdot {m_target} \\cdot {m_chaser}}}{{{separation}^2}} \\approx {F_g:.2e} \\text{{ N}}$$\n"
        f"   Induced Acceleration: $a_g = F_g / m_{{target}} \\approx {F_g/m_target:.2e} m/s^2$.\n"
        f"2. Observation Comparison: The observed acceleration is ${a_target:.2e} m/s^2$.\n"
        f"3. Ratio: $a_{{obs}} / a_g \\approx {ratio:.1e}$.\n"
        f"Conclusion: The Gravity Tractor effect is {ratio:.1e} times too weak to explain the drift. The force must be electromagnetic in origin."
    )
    
    gt_q2 = (
        f"Electrostatic Physics Feasibility:\n"
        f"1. Hypothesis 2: Electrostatic Tractor (Coulomb Force).\n"
        f"   Target-N is naturally charged (e.g., $V_t \\approx {v_target}V$ in GEO plasma). \n"
        f"   If Chaser-Y actively charges itself to high voltage (e.g., $V_c$), it can induce an attractive force.\n"
        f"2. Required Force: $F_{{obs}} = m_t \\cdot a_{{obs}} \\approx {F_e:.2e} \\text{{ N}}$ ({F_e_mN:.2f} mN).\n"
        f"3. Voltage Check: Is this force achievable? \n"
        f"   Using $F \\approx \\frac{{4\\pi\\epsilon_0 R^2 V_t V_c}}{{r^2}}$, we find that if $V_c$ is in the range of 20-40kV (achievable with standard electron guns), "
        f"the resulting force matches the observation perfectly.\n"
        f"   This confirms the 'Coulomb Tractor' mechanism."
    )
    
    gt_q3_answer = (
        f"The definitive signature of an Electrostatic Tractor is the active charge control mechanism.\n"
        f"To maintain a high potential difference (e.g., +30kV) against the ambient plasma current, Chaser-Y must continuously operate an Electron Gun or Ion Emitter to eject charge.\n"
        f"Therefore, the 'Smoking Gun' evidence is the detection of a directed particle beam (local plasma wake anomaly) or the Bremsstrahlung X-ray/RF signature associated with the high-voltage emitter operation."
    )

    # --- 4. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"NONCOOP-CAPTURE-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "Non-cooperative Activities",
            "subcategory": "On-orbit Capture",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Coulomb's Law vs Newton's Law of Gravitation", "Spacecraft Charging Physics", "Non-contact Actuation"],
            "tags": ["Electrostatic Tractor", "Touchless Capture", "Gravity Tractor Debunk", "GEO Environment"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Target-N",
                    "role": "Victim",
                    "status": "Drifting Uncontrollably"
                },
                {
                    "actor_id": "Chaser-Y",
                    "role": "Aggressor",
                    "status": "Hovering"
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": "T+24h",
                    "event_code": "ANOMALOUS_ACCELERATION",
                    "parameters": {
                        "Acceleration_Vector": "Towards Chaser",
                        "Magnitude": f"{a_target:.2e} m/s^2",
                        "Physical_Contact": "None Verified"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"CAP_Q1_GravityCheck_{seed_id:03d}",
                    "cognitive_skill": "Order-of-Magnitude Physics",
                    "question_text": f"A common theory for non-contact towing is the 'Gravity Tractor'. Calculate the gravitational attraction force between the two satellites ({m_target} kg and {m_chaser} kg at {separation} m). Is this force sufficient to explain the observed acceleration of {a_target:.2e} $m/s^2$?",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"CAP_Q2_MechanismID_{seed_id:03d}",
                    "cognitive_skill": "Electromagnetic Inference",
                    "question_text": f"Given that gravity is negligible, what physical interaction mechanism allows a spacecraft to exert a force of ~{F_e_mN:.2f} mN over {separation} meters in a vacuum without physical contact? (Hint: Consider the natural environment of GEO).",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"CAP_Q3_SignatureDetection_{seed_id:03d}",
                    "cognitive_skill": "Sensor Phenomenology",
                    "question_text": "To technically prove the Chaser is actively generating this force (rather than it being an accidental environmental anomaly), what active emission signature must be detected from the Chaser?",
                    "type": "single_choice_with_reasoning",
                    "choices": [
                        "A. High-intensity Laser ranging pulses.",
                        "B. Continuous Electron/Ion beam emission (Charge Ejection).",
                        "C. Strong Magnetic dipole field (>1 Tesla).",
                        "D. Acoustic vibrations."
                    ],
                    "ground_truth": ["B"],
                    "reasoning_focus": "To maintain the kilo-volt potentials required for electrostatic towing, the Chaser must fight the natural plasma neutralizing currents. This requires an active 'Charge Control System' (e.g., electron gun) continuously ejecting particles to maintain the potential difference. This particle beam and its associated plasma interaction is the unavoidable signature of the operation."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "NonCoop_Capture_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level Capture scenarios...")
    
    for i in range(1, 6):
        data = generate_capture_scenario(seed_id=i)
        
        filename = f"Capture_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Force Ratio E/G: {data['evaluation']['questions'][0]['expected_answer'].split('approx ')[-1].split(' times')[0]})")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")