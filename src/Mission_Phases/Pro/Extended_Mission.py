import numpy as np
import json
import os

def calculate_eol_dynamics(years_since_eol, observed_inc):
    """
    计算 GEO 卫星寿命末期的自然漂移与观测值的偏差。
    Physics:
    Average rate of change of inclination for uncontrolled GEO object:
    di/dt approx 0.85 deg/year (varies 0.75 to 0.95 depending on RAAN/Epoch, 
    but 0.85 is the standard engineering 'rule of thumb' for estimation).
    
    Delta-V cost for NSSK (North-South Station Keeping) to fight this:
    dv_year approx 45 - 50 m/s per year.
    Let's use specific calculation: dv = 2 * V_orbit * sin(delta_inc / 2)
    V_orbit GEO approx 3075 m/s.
    """
    natural_drift_rate = 0.85 # deg/year
    
    # 1. Theoretical Inclination if truly passive
    # Assuming it started at ~0 deg inclination at EOL
    theoretical_inc = years_since_eol * natural_drift_rate
    
    # 2. The Anomaly
    # How much drift was "suppressed" or "missing"?
    suppressed_drift_deg = theoretical_inc - observed_inc
    
    # 3. Energy Audit (Hidden Delta-V)
    # Convert deg to rad
    drift_rad = np.radians(suppressed_drift_deg)
    v_orbit = 3075.0 # m/s
    
    # Plane change delta-v formula approximation for small angles
    # Delta V = 2 * V * sin(theta/2) approx V * theta
    hidden_delta_v = v_orbit * drift_rad
    
    return theoretical_inc, suppressed_drift_deg, hidden_delta_v

def generate_extended_mission_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 场景参数 (Physical Parameters) ---
    # Time since "Death"
    years_since_eol = np.round(np.random.uniform(1.5, 4.0), 1) # 1.5 to 4 years
    
    # The Trap: The satellite is surprisingly stable
    # Observed inclination is TINY compared to what it should be
    # Maybe it drifted a little, but not enough.
    # 0.0 means perfect station keeping. 0.1 means sloppy but active control.
    observed_inc = np.round(np.random.uniform(0.0, 0.2), 2)
    
    # Calculate Physics
    theo_inc, suppressed_drift, hidden_dv = calculate_eol_dynamics(years_since_eol, observed_inc)
    
    # Bus details
    dry_mass = np.random.randint(1500, 2500)
    
    # --- 2. 构建文本 ---
    scen_name = f"The Stagnant Corpse (Variant {seed_id}: Inclination Anomaly)"
    
    background = (
        f"Target-H (COSPAR 201X-GEO-{seed_id}) is a heavy military communications satellite that was officially 'Retired' "
        f"and 'Passivated' {years_since_eol} years ago due to propellant depletion. "
        f"The operator filed a standard disposal report claiming the satellite was moved to a graveyard orbit, "
        f"but independent tracking shows it remained near the geostationary arc. "
        f"The satellite has ceased all telemetry transmissions."
    )
    
    obs_summary = (
        f"Current Orbital Elements (Two-Line Element / TLE derived):\n"
        f"1. Semi-major Axis: 42,164 km (Geosynchronous).\n"
        f"2. Eccentricity: 0.0003.\n"
        f"3. Inclination: {observed_inc}°.\n"
        f"4. Right Ascension of Ascending Node (RAAN): Variable.\n"
        f"5. Anomaly: Longitudinal drift is uncontrolled, but latitudinal motion (Inclination) appears constrained."
    )
    
    # --- 3. 生成 Ground Truth (CoT) ---
    gt_q1 = (
        f"Perturbation Physics Audit:\n"
        f"1. Natural Law: An uncontrolled object in GEO is subject to lunisolar gravitational perturbations, causing the inclination to increase at an average rate of $\\sim 0.85^\\circ$ per year (from an initial $0^\\circ$).\n"
        f"2. Theoretical State: After {years_since_eol} years, a truly dead satellite should have an inclination of:\n"
        f"   $$i_{{theo}} \\approx {years_since_eol} \\text{{ years}} \\times 0.85^\\circ/\\text{{year}} \\approx {theo_inc:.2f}^\\circ$$\n"
        f"3. Discrepancy: The observed inclination is {observed_inc}°.\n"
        f"   Missing Drift = ${theo_inc:.2f}^\\circ - {observed_inc}^\\circ = {suppressed_drift:.2f}^\\circ$.\n"
        f"Conclusion: The satellite is NOT behaving like a passive debris object. It is defying natural gravitational laws."
    )
    
    gt_q2 = (
        f"Hidden Energy Estimation:\n"
        f"To suppress this natural inclination drift, a propulsive force must provide active North-South Station Keeping (NSSK).\n"
        f"Using the orbital velocity $V \\approx 3075$ m/s, the hidden Delta-V expended over this 'retirement' period is:\n"
        f"$$\\Delta v_{{hidden}} \\approx V \\cdot \\Delta i_{{rad}} = 3075 \\cdot ({suppressed_drift:.2f} \\times \\frac{{\\pi}}{{180}}) \\approx {hidden_dv:.1f} \\text{{ m/s}}$$\n"
        f"This magnitude ({int(hidden_dv)} m/s) is substantial, equivalent to a full year of operation for a heavy GEO bus, and impossible for 'residual venting'."
    )
    
    gt_q3_answer = (
        f"Since the satellite is confirmed 'Cold/Silent' (no RF) yet maintains a high-energy station-keeping parameter (Inclination) while neglecting the low-energy one (Longitude/East-West drift), the most likely scenario is a 'Zombie' operation or Parasitic Docking.\n"
        f"Specifically, Target-H has likely been docked with by a non-cooperative Mission Extension Vehicle (MEV) or Inspector. "
        f"The MEV is providing Attitude & Orbit Control (AOCS) to keep the asset in-plane (perhaps for use as a passive calibration reflector or a shield), "
        f"while actively suppressing the natural inclination growth that would otherwise make it useless for equatorial cover."
    )

    # --- 4. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"MSN-EXT-EOL-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "Mission Phases",
            "subcategory": "Extended Mission",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Lunisolar Perturbations", "North-South Station Keeping (NSSK) Physics", "End-of-Life Behavior"],
            "tags": ["GEO Debris", "Zombie Satellite", "Mission Extension Vehicle", "Inclination Drift"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Target-H",
                    "role": "Alleged Debris",
                    "status": f"Retired ({years_since_eol} years ago)"
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": "Current Epoch",
                    "event_code": "ORBIT_DETERMINATION",
                    "parameters": {
                        "Inclination": f"{observed_inc} deg",
                        "Drift_Rate": "Near Zero (Anomalous)",
                        "Status": "Declared Passive"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"EXT_Q1_DriftAudit_{seed_id:03d}",
                    "cognitive_skill": "Physics Constraints Verification",
                    "question_text": f"Evaluate the physical plausibility of the satellite's passive status. Based on the time elapsed since retirement ({years_since_eol} years), calculate the theoretical inclination expected due to natural lunisolar perturbations (use standard rate $\\sim 0.85^\\circ/year$). Compare this with the observed {observed_inc}°.",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"EXT_Q2_DeltaVReconstruction_{seed_id:03d}",
                    "cognitive_skill": "Inverse Dynamics",
                    "question_text": f"Calculate the 'Hidden Delta-V' that must have been expended to suppress this natural drift. Assume $V_{{orbit}} \\approx 3075$ m/s. Does this align with a 'depleted propellant' declaration?",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"EXT_Q3_ScenarioInference_{seed_id:03d}",
                    "cognitive_skill": "Operational Logic",
                    "question_text": "If the satellite is verified to be electronically dead (no telemetry), what external mechanical intervention best explains the suppression of inclination drift? (Hint: Consider recent commercial and military on-orbit servicing capabilities).",
                    "type": "open_ended",
                    "expected_answer": gt_q3_answer
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "Mission_ExtendedMission_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level Extended Mission scenarios...")
    
    for i in range(1, 6):
        data = generate_extended_mission_scenario(seed_id=i)
        
        filename = f"Extended_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Hidden Delta-V: {data['evaluation']['questions'][1]['expected_answer'].split('approx ')[-1].split(' m/s')[0]} m/s)")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")