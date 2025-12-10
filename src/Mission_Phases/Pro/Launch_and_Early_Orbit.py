import numpy as np
import json
import os

def calculate_launch_physics(site_lat, target_inc, orbit_velocity=7.8):
    """
    计算发射几何约束和变轨代价。
    Physics:
    1. Minimum Inclination Rule: i_min >= Latitude (for direct ascent).
    2. If i_target < Latitude, a Plane Change (Dogleg) is MANDATORY.
    3. Calculate the Plane Change Angle (theta) required to bridge the gap if we launched due East (i=Lat).
       Actually, the optimal way is to launch into i=Lat, then do a plane change at the intersection (node).
       Plane Change Delta-V = 2 * v * sin(delta_i / 2).
       Here delta_i = |site_lat - target_inc|.
    """
    
    # Check Geometric Possibility
    is_direct_possible = False
    if target_inc >= site_lat:
        is_direct_possible = True
        required_dv = 0
    else:
        # Impossible via direct ascent. Must do a plane change.
        # Assuming we launch due East to get minimum inclination i_initial = site_lat
        # Then we must reduce inclination from site_lat to target_inc at the node (Equator).
        delta_i_deg = site_lat - target_inc
        delta_i_rad = np.radians(delta_i_deg)
        
        # Simple plane change formula at orbital velocity
        required_dv = 2 * orbit_velocity * np.sin(delta_i_rad / 2) # km/s
        
    return is_direct_possible, required_dv

def generate_launch_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 场景参数 (Launch Parameters) ---
    # High Latitude Launch Sites
    sites = [
        {"name": "Plesetsk Cosmodrome", "lat": 62.9},
        {"name": "Vostochny Cosmodrome", "lat": 51.8},
        {"name": "Kapustin Yar", "lat": 48.5},
        {"name": "Kodiak Launch Complex", "lat": 57.4},
        {"name": "Esrange Space Center", "lat": 67.8}
    ]
    
    selected_site = np.random.choice(sites)
    site_name = selected_site["name"]
    site_lat = selected_site["lat"]
    
    # Target Orbit (The Trap: Low Inclination)
    # Make sure target_inc is significantly LOWER than site_lat
    target_inc = np.round(np.random.uniform(20.0, 35.0), 1)
    
    # Rocket Performance (Standard Medium Lift)
    # A typical plane change of 20 degrees costs ~2.5 km/s. 
    # A standard upper stage has maybe 0.5 - 1.0 km/s margin.
    declared_margin_dv = np.random.uniform(0.2, 0.5) # km/s
    
    # Calculate Truth
    is_possible, required_dv = calculate_launch_physics(site_lat, target_inc)
    
    # --- 2. 构建文本 ---
    scen_name = f"The Impossible Ascent (Variant {seed_id}: {site_name})"
    
    background = (
        f"Target-E (ID: 2025-LEO-{seed_id}) was just cataloged in Low Earth Orbit following a declared launch from {site_name} "
        f"(Latitude: {site_lat}°N). \n"
        f"The launch provider states the mission utilized a 'Standard Direct-Ascent Profile' (Single burn to orbit, no coast-phase dogleg) "
        f"to minimize gravity losses. \n"
        f"The upper stage telemetry was intercepted, showing a 'Nominal' burn duration with a remaining fuel margin equivalent to {declared_margin_dv*1000:.0f} m/s Delta-V."
    )
    
    obs_summary = (
        f"Initial Orbit Determination (IOD) results from Space Fence radar (T+1 orbit):\n"
        f"1. Altitude: 400 x 410 km.\n"
        f"2. Inclination: {target_inc}° (Ref: J2000 Equator).\n"
        f"3. Eccentricity: 0.001.\n"
        f"4. Anomaly: The observed ground track does not pass through {site_name} or its immediate downrange safety corridors."
    )
    
    # --- 3. 生成 Ground Truth (CoT) ---
    delta_i = site_lat - target_inc
    
    gt_q1 = (
        f"Geometric Feasibility Audit:\n"
        f"1. Fundamental Rule: For a direct ascent launch from a fixed ground site, the orbital inclination $i$ must be greater than or equal to the launch site latitude $\\phi$. "
        f"$$i_{{min}} \\ge \\phi$$\n"
        f"2. Comparison: Launch Site Latitude $\\phi = {site_lat}^\\circ$. Target Orbit Inclination $i = {target_inc}^\\circ$.\n"
        f"3. Check: Since ${target_inc} < {site_lat}$, a direct ascent is GEOMETRICALLY IMPOSSIBLE. "
        f"To reach this orbit, the launch vehicle would have to perform a significant plane change maneuver after launch."
    )
    
    gt_q2 = (
        f"Energy Budget Verification:\n"
        f"1. Requirement: To change inclination from the minimum launch latitude ({site_lat}°) to the target ({target_inc}°), the plane change $\\Delta i = {site_lat} - {target_inc} = {delta_i:.1f}^\\circ$.\n"
        f"2. Cost Calculation: Using the approximations for a circular orbit ($v \\approx 7.8$ km/s):\n"
        f"   $$\\Delta v_{{req}} = 2v \\sin(\\frac{{\\Delta i}}{{2}}) = 2 \\times 7.8 \\times \\sin(\\frac{{{delta_i:.1f}}}{{2}}) \\approx {required_dv:.2f} \\text{{ km/s}}$$\n"
        f"3. Contradiction: The required $\\Delta v$ ({required_dv:.2f} km/s) vastly exceeds the declared remaining margin ({declared_margin_dv} km/s) plus typical reserves. "
        f"The telemetry claiming 'Standard Direct Ascent' with low fuel consumption is physically irreconcilable with the orbital parameters."
    )
    
    gt_q3_answer = (
        f"Given the geometric impossibility and the energy mismatch, the only logical conclusion is that the launch did NOT originate from the fixed ground infrastructure at {site_name}. "
        f"The vehicle was likely an Air-Launch System (released from an aircraft flying near the equator) or a Sea-Launch Platform positioned at a lower latitude, "
        f"using the {site_name} facility merely as a command & control center or a deception cover."
    )

    # --- 4. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"MSN-LEOP-LAUNCH-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "Mission Phases",
            "subcategory": "Launch and Early Orbit",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Launch Window Geometry", "Spherical Trigonometry", "Orbital Plane Change Cost"],
            "tags": ["Launch Physics", "Deception Detection", "Inclination Constraint", "Delta-V Budget"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Target-E",
                    "role": "Newly Launched Asset",
                    "declared_origin": f"{site_name} ({site_lat}N)"
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": "T+90min (First Pass)",
                    "event_code": "IOD_CONFIRMATION",
                    "parameters": {
                        "Inclination": f"{target_inc} deg",
                        "Origin_Site": site_name,
                        "Profile": "Direct Ascent (Declared)"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"LEOP_Q1_Geometry_{seed_id:03d}",
                    "cognitive_skill": "Physics Constraints Verification",
                    "question_text": f"Evaluate the geometric feasibility of the declared launch profile. Is it possible to achieve an inclination of {target_inc}° via a 'Direct Ascent' (non-dogleg) trajectory from {site_name} ({site_lat}°N)? Quote the relevant orbital mechanics rule.",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"LEOP_Q2_EnergyAudit_{seed_id:03d}",
                    "cognitive_skill": "Quantitative Contradiction",
                    "question_text": f"Assume the launch vehicle actually launched due East (to achieve minimum possible inclination) and then performed a plane change to reach {target_inc}°. Estimate the Delta-V cost of this maneuver (assume $v_{{orbit}} \\approx 7.8$ km/s). Does the intercepted telemetry margin ({declared_margin_dv*1000:.0f} m/s) support this?",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"LEOP_Q3_OriginInference_{seed_id:03d}",
                    "cognitive_skill": "Operational Deduction",
                    "question_text": "If the orbital parameters are confirmed correct and the fuel telemetry is also authentic (meaning no massive plane change occurred), what is the definitive conclusion regarding the launch method and origin?",
                    "type": "open_ended",
                    "expected_answer": gt_q3_answer
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "Mission_LEOP_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level LEOP scenarios...")
    
    for i in range(1, 6):
        data = generate_launch_scenario(seed_id=i)
        
        filename = f"LEOP_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Lat vs Inc: {data['scenario_definition']['actors'][0]['declared_origin'].split('(')[1]} vs {data['observation_data']['sequence'][0]['parameters']['Inclination']})")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")