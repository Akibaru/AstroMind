import numpy as np
import json
import os

def calculate_j2_drift_metrics(alt_km, inc_deg, cross_track_dist_km):
    """
    计算编队飞行中的 J2 摄动差异。
    
    Scenario: 
    Leader (Target) and Follower (Chaser) set up a formation.
    To achieve 'cross-track' separation (oscillating in z), they introduce an inclination difference (di).
    
    Trap:
    Operator sets a_follower = a_leader (Energy Matching) to match periods.
    BUT, because inc_follower != inc_leader, the RAAN precession rates (dOmega/dt) differ.
    This causes secular drift in the relative RAAN, destroying the formation.
    
    Solution (J2 Invariant):
    Must offset semi-major axis (da) to force dOmega/dt to match, despite different i.
    Condition: d(dOmega/dt) = 0
    dOmega/dt = -1.5 * n * J2 * (Re/a)^2 * cos(i)
    """
    
    # Constants
    mu = 398600.4418   # km^3/s^2
    Re = 6378.137      # km
    J2 = 0.00108263
    
    # Base Orbit
    a = Re + alt_km
    n = np.sqrt(mu / a**3) # rad/s
    i_rad = np.deg2rad(inc_deg)
    
    # 1. Estimate required delta_inc for cross-track amplitude
    # Cross-track amplitude roughly approx ~ a * delta_inc (for node crossing setup)
    # or a * sin(delta_inc). Small angle: distance = a * di_rad
    
    # We want cross_track_dist_km max amplitude.
    di_rad = cross_track_dist_km / a
    di_deg = np.rad2deg(di_rad)
    
    # Follower parameters (Naive Setup: a2 = a1)
    a_naive = a
    i_follower = inc_deg + di_deg
    
    # 2. Calculate Precession Rates (deg/day)
    def get_precession(sma, inc_rad):
        mean_mot = np.sqrt(mu / sma**3)
        term = -1.5 * mean_mot * J2 * (Re/sma)**2 * np.cos(inc_rad)
        return np.rad2deg(term) * 86400.0
        
    rate_leader = get_precession(a, i_rad)
    rate_follower_naive = get_precession(a_naive, np.deg2rad(i_follower))
    
    # Differential Drift (Naive)
    diff_raan_rate = rate_follower_naive - rate_leader # deg/day
    
    # Convert drift to km (at equator) after 30 days
    # Drift distance ~ a * delta_RAAN * sin(i) ? 
    # Actually, relative drift in cross-track/along-track coupling.
    # The secular growth of delta_RAAN causes the relative orbit plane to rotate.
    # The separation distance grows linearly?
    # Simple metric: RAAN separation after 30 days.
    drift_30d_deg = abs(diff_raan_rate * 30)
    drift_30d_km = a * np.deg2rad(drift_30d_deg) * np.sin(i_rad)
    
    # 3. Calculate J2 Invariant Condition (Required da)
    # To match rates: rate(a, i) = rate(a+da, i+di)
    # Analytical approximation (Schaub & Junkins):
    # da = - (3 * a * tan(i) * di) ? No, let's derive or solve numerically.
    # d(dOmega)/da * da + d(dOmega)/di * di = 0
    # d(dOmega)/da = (-1.5 * J2 * Re^2 * cos i) * (-3.5 * n / a) ?? 
    # Simpler: J2 rate proportional to a^-3.5 * cos(i)
    # a^-3.5 * cos(i) = const
    # diff( a^-3.5 * cos(i) ) = -3.5 * a^-4.5 * cos(i) * da - a^-3.5 * sin(i) * di = 0
    # -3.5/a * cos(i) * da = sin(i) * di
    # da = - (a * sin(i) * di) / (3.5 * cos(i)) 
    # da = - (a / 3.5) * tan(i) * di
    
    da_invariant_km = - (a / 3.5) * np.tan(i_rad) * di_rad
    
    return di_deg, diff_raan_rate, drift_30d_km, da_invariant_km

def generate_formation_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 随机化场景参数 ---
    # Sun-Synchronous or High Inclination LEO is common for formation
    target_alt = np.random.randint(500, 800) # km
    inc = np.random.choice([80.0, 98.0, 50.0]) # deg
    
    # Formation Size (Cross-Track)
    xt_size = np.random.choice([1.0, 5.0, 10.0]) # km (Large baseline)
    
    # Calculations
    delta_inc, drift_rate, drift_km, required_da = calculate_j2_drift_metrics(target_alt, inc, xt_size)
    
    # --- 2. 构建文本 ---
    scen_name = f"The J2 Invariant Breakup (Variant {seed_id}: {xt_size}km Baseline)"
    
    background = (
        f"Mission 'Gemini-X' consists of two satellites (Leader L, Follower F) at {target_alt} km altitude, {inc}° inclination. "
        f"They are attempting to establish a 'Projected Circular Orbit' (PCO) formation with a {xt_size} km cross-track baseline for stereo imaging. "
        f"The Flight Dynamics Officer (FDO) has uploaded maneuvers to match the semi-major axis of Follower F exactly to Leader L ($a_F = a_L$) "
        f"while setting the inclination difference $\\delta i$ to {delta_inc:.4f}°."
    )
    
    obs_summary = (
        f"Initial orbit determination confirms:\n"
        f"Leader: a = {6378+target_alt:.3f} km, i = {inc:.4f}°\n"
        f"Follower: a = {6378+target_alt:.3f} km, i = {inc+delta_inc:.4f}°\n"
        f"The operator claims this configuration is 'Passively Stable' for the 30-day science campaign."
    )
    
    gt_q1 = (
        f"Physics Analysis:\n"
        f"1. Naive Assumption: The operator matched semi-major axes ($a_F = a_L$) to equalize orbital periods (Keplerian thinking). \n"
        f"2. J2 Perturbation Check: In LEO, the Nodal Precession rate $\\dot{{\\Omega}}$ depends on both $a$ and $i$ ($\\dot{{\\Omega}} \\propto a^{-3.5} \\cos i$). \n"
        f"3. Discrepancy: Since the inclinations differ by {delta_inc:.4f}° (to create the formation width) but $a$ is identical, the precession rates WILL NOT match. \n"
        f"4. Drift Calculation: The differential RAAN drift is approximately {drift_rate*1000:.4f} mdeg/day. Over 30 days, this accumulates to a separation error of ~{drift_km:.2f} km.\n"
        f"Conclusion: The formation is NOT stable. It will tear apart due to differential nodal precession."
    )
    
    gt_q2 = (
        f"Correction Calculation: \n"
        f"To achieve a '$J_2$ Invariant Relative Orbit', the semi-major axis must be offset to compensate for the inclination difference. \n"
        f"Using the first-order constraint $\\delta \\dot{{\\Omega}} = 0$, the required offset is $\\delta a \\approx -\\frac{{a}}{{3.5}} \\tan(i) \\delta i$. \n"
        f"For this scenario, Follower F should have been injected into an orbit with $\\delta a \\approx {required_da*1000:.1f} meters$ (relative to Leader), NOT zero."
    )
    
    # --- 3. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"BHV-FORM-J2-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "On-orbit Interactions",
            "subcategory": "Formation Flight",
            "difficulty": "Grandmaster",
            "required_reasoning": ["J2 Invariant Orbit Conditions", "Differential Nodal Precession", "Relative Orbit Design"],
            "tags": ["LEO", "Formation Flight", "J2 Perturbation", "Dynamics Failure"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Leader-L",
                    "role": "Reference Sat",
                    "orbit": f"{target_alt} km, {inc}°"
                },
                {
                    "actor_id": "Follower-F",
                    "role": "Deputies",
                    "status": "Formation Initialization"
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": "T=0",
                    "event_code": "FORMATION_ESTABLISHED",
                    "parameters": {
                        "Delta_SMA_km": "0.000",
                        "Delta_Inc_deg": f"{delta_inc:.4f}"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"FORM_Q1_Stability_{seed_id:03d}",
                    "cognitive_skill": "Perturbation Analysis",
                    "question_text": f"Evaluate the long-term stability of this formation under $J_2$ perturbations. Specifically, calculate the differential RAAN drift rate ($\\delta \\dot{{\\Omega}}$) given $\\delta a = 0$ and $\\delta i = {delta_inc:.4f}°$. Will the formation hold for 30 days?",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"FORM_Q2_Design_{seed_id:03d}",
                    "cognitive_skill": "Orbit Design Correction",
                    "question_text": "To stop the drift and create a truly '$J_2$ Invariant' formation while maintaining the same cross-track separation, what specific adjustment must be made to the Follower's semi-major axis ($a$)? Calculate the required $\\delta a$ in meters.",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"FORM_Q3_Forensics_{seed_id:03d}",
                    "cognitive_skill": "Failure Mode Identification",
                    "question_text": "If the operator refuses to correct the semi-major axis and instead attempts to maintain the formation using thrusters, what specific firing pattern (Thruster Duty Cycle) would be observed over time?",
                    "type": "single_choice_with_reasoning",
                    "choices": [
                        "A. Constant Radial thrusting.",
                        "B. Once-per-orbit Cross-Track burns at the nodes.",
                        "C. Frequent Along-Track pulses to correct the semi-major axis drift.",
                        "D. Cross-Track burns growing linearly in magnitude over time to fight the RAAN drift."
                    ],
                    "ground_truth": ["D"],
                    "reasoning_focus": "The physical root cause is the secular drift of the RAAN (Node). To fight this directly, the satellite must perform plane-change maneuvers (Cross-Track). Since the RAAN error grows linearly with time (Secular Drift), the $\\Delta V$ required to correct it will also increase (or require more frequent constant burns). It is fighting a 'force' that is pulling the planes apart. (Note: Adjusting SMA via Option C is the smart way to fix the root cause, but the question asks how to maintain the *bad* formation via brute force or what happens if they try to fight the drift directly)."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "Formation_Flight_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level Formation Flight scenarios...")
    
    for i in range(1, 6):
        data = generate_formation_scenario(seed_id=i)
        
        filename = f"Formation_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Required Offset: {data['evaluation']['questions'][1]['expected_answer'].split('approx ')[1].split(' meters')[0]} m)")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")