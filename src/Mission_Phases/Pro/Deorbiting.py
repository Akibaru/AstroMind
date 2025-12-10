import numpy as np
import json
import os

def calculate_reentry_physics(gamma_deg, velocity, ballistic_range_km, overshoot_km):
    """
    计算再入动力学差异。
    Physics:
    1. Ballistic Entry: Range is determined by steepness.
       Approx Range ~ R_earth * (theta).
    2. Equilibrium Glide (Sanger-Bredt Range Equation):
       Range_glide = (R_earth * (L/D) / 2) * ln(V_i^2 / (g * R_earth) ... )
       Basically, Range is proportional to L/D (Lift-to-Drag Ratio).
       
    Trap:
    A tumbling object (L/D ~ 0) has a fixed ballistic range.
    An object that overshoots by thousands of km MUST be generating Lift.
    
    We reverse engineer the approximate L/D required to achieve the observed range.
    Rule of Thumb: For hypersonic glide, Range_Extension ~ H * (L/D). 
    Or simply: L/D approx (Total_Range / Ballistic_Range) * 0.3 (Heuristic for comparison).
    
    Let's use a simpler logic for the prompt:
    The "Range Error" cannot be atmospheric (max ~50-100km).
    If Error > 1000km, it implies L/D > 0.5.
    """
    
    total_range = ballistic_range_km + overshoot_km
    
    # Heuristic estimation of L/D based on range multiplier for a shallow entry
    # Standard ballistic L/D is effectively 0.
    # Apollo capsule L/D ~ 0.3. Space Shuttle L/D ~ 1.0-1.5 (hypersonic). Waverider > 2.0.
    # If range doubles (overshoot = ballistic), likely L/D ~ 1.0.
    
    estimated_LD = (overshoot_km / ballistic_range_km) * 0.6
    
    return total_range, estimated_LD

def generate_deorbit_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 场景参数 (Physical Parameters) ---
    # Entry Interface (EI) parameters
    altitude_ei = 120.0 # km
    velocity_ei = np.round(np.random.uniform(7.2, 7.6), 2) # km/s (Near orbital)
    
    # Shallow Flight Path Angle (Critical for skipping)
    gamma_ei = np.round(np.random.uniform(-1.2, -1.8), 2) # degrees (Shallow)
    
    # Theoretical Ballistic Prediction (Where a brick would land)
    # Shallow entry ballistic range is typically 1500-2500 km depending on beta.
    ballistic_range_km = np.random.randint(1800, 2200)
    
    # The Trap: Massive Overshoot
    # The object glides!
    overshoot_km = np.random.randint(2500, 4500) # km
    
    # Calculate Physics
    actual_range, est_LD = calculate_reentry_physics(gamma_ei, velocity_ei, ballistic_range_km, overshoot_km)
    
    # Declared Object (Cover Story)
    # Typical Rocket Stage: Cylindrical, Tumbles.
    declared_mass = np.random.randint(3000, 5000)
    declared_beta = np.random.randint(500, 1000) # kg/m^2 (Ballistic Coefficient)
    
    # --- 2. 构建文本 ---
    scen_name = f"The Gliding Brick (Variant {seed_id}: Range Anomaly)"
    
    background = (
        f"Target-I (COSPAR ID 202X-LAUNCH-{seed_id}-B) is the declared 'Inert Upper Stage' of a heavy lift vehicle. "
        f"After deploying its payload, the stage performed a controlled deorbit burn to target the 'Point Nemo' spacecraft cemetery in the South Pacific. "
        f"Operators stated the stage was passivation-complete and would perform a standard 'Destructive Ballistic Re-entry'. "
        f"Declared Mass: {declared_mass} kg. Estimated Ballistic Coefficient ($\\beta$): ~{declared_beta} kg/$m^2$."
    )
    
    obs_summary = (
        f"1. Tracking Data: Coastal radars tracked the object at Entry Interface (EI, 120km Altitude). "
        f"State: Velocity={velocity_ei} km/s, Flight Path Angle ($\\gamma$) = {gamma_ei}°.\n"
        f"2. Prediction: Based on the declared ballistic coefficient and standard atmospheric models (NRLMSISE-00), "
        f"the predicted impact point was coordinates [S 45°, W 120°] (Range from EI: ~{ballistic_range_km} km).\n"
        f"3. Actual Impact: Hydroacoustic sensors and downrange IR assets confirmed splashdown at a location "
        f"{overshoot_km} km FURTHER downrange than predicted (Total Range: {actual_range} km)."
    )
    
    # --- 3. 生成 Ground Truth (CoT) ---
    gt_q1 = (
        f"Aerodynamic Anomaly Detection:\n"
        f"1. Baseline Prediction: For a ballistic object (tumbing cylinder, $L/D \\approx 0$) entering at {gamma_ei}°, the drag-dominated trajectory yields a range of roughly {ballistic_range_km} km.\n"
        f"2. Error Magnitude: The observed impact is {overshoot_km} km beyond the prediction.\n"
        f"3. Atmosphere Sensitivity: Atmospheric density variations (stratospheric warming, solar flux) typically induce range errors of $\\pm 50$ km to $\\pm 150$ km max.\n"
        f"4. Conclusion: A downrange discrepancy of {overshoot_km} km is physically impossible for a ballistic trajectory. It exceeds the 'Error Ellipse' by an order of magnitude."
    )
    
    gt_q2 = (
        f"Lift-to-Drag Estimation:\n"
        f"The range extension implies the object was generating aerodynamic lift to counteract gravity and 'skip' on the upper atmosphere.\n"
        f"Using the equilibrium glide approximation ($R \\propto L/D$), a range extension of ~{overshoot_km/ballistic_range_km:.1f}x the ballistic baseline suggests a significant Lift-to-Drag ratio.\n"
        f"Estimated $L/D \\approx {est_LD:.2f}$.\n"
        f"This $L/D$ is consistent with a specialized Lifting Body or Waverider vehicle, not a tumbling cylindrical rocket stage."
    )
    
    gt_q3_answer = (
        f"The declared status of 'Inert Upper Stage' is a deception. "
        f"The aerodynamic profile characterized by high $L/D$ ({est_LD:.2f}) and stable hypersonic glide proves that Target-I is a Hypersonic Glide Vehicle (HGV) testbed or a maneuverable Re-entry Vehicle (MaRV). "
        f"It utilized the 'Deorbit Burn' as an injection vector for a skip-glide trajectory test, likely collecting thermal protection system (TPS) data over a long-range flight path."
    )

    # --- 4. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"MSN-DEORBIT-REENTRY-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "Mission Phases",
            "subcategory": "Deorbiting",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Hypersonic Aerodynamics", "Ballistic vs Lifting Re-entry", "Range Error Analysis"],
            "tags": ["Re-entry Dynamics", "HGV Signature", "Deception Detection", "Impact Point Prediction"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Target-I",
                    "role": "Alleged Debris / Hidden HGV",
                    "declared_type": "Spent Rocket Stage"
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": "T_Impact",
                    "event_code": "IMPACT_CONFIRMATION",
                    "parameters": {
                        "Predicted_Range": f"{ballistic_range_km} km",
                        "Actual_Range": f"{actual_range} km",
                        "Range_Error": f"+{overshoot_km} km"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"DEO_Q1_ErrorAnalysis_{seed_id:03d}",
                    "cognitive_skill": "Statistical Boundary Verification",
                    "question_text": f"Evaluate the range error (+{overshoot_km} km). Can this discrepancy be attributed to standard atmospheric density model uncertainties (e.g., 3-sigma deviations in NRLMSISE-00) or wind effects on a ballistic object?",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"DEO_Q2_Aerodynamics_{seed_id:03d}",
                    "cognitive_skill": "Parameter Inference",
                    "question_text": f"Based on the magnitude of the range extension, qualitatively estimate the Lift-to-Drag ratio ($L/D$) required. Is this consistent with a tumbling cylinder ($\beta = {declared_beta}$)?",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"DEO_Q3_ObjectClassification_{seed_id:03d}",
                    "cognitive_skill": "Technical Forensics",
                    "question_text": "Synthesize the entry vector ($\gamma={gamma_ei}°$) and the range extension behavior. What specific class of aerospace vehicle is Target-I likely testing under the guise of a disposal operation?",
                    "type": "single_choice_with_reasoning",
                    "choices": [
                        "A. Standard capsule returning sample canisters.",
                        "B. Hypersonic Glide Vehicle (HGV) or Lifting Body.",
                        "C. Uncontrolled tumbling space debris.",
                        "D. VTVL (Vertical Takeoff Vertical Landing) stage."
                    ],
                    "ground_truth": ["B"],
                    "reasoning_focus": "Capsules (Option A) generate some lift but rarely extend range by 3000+ km in a single skip. Debris (Option C) has zero lift. VTVL (Option D) uses engines, not aerodynamics, for descent. The 'Skipping/Gliding' profile is the unique signature of an HGV (Option B) utilizing the upper atmosphere to extend range."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "Mission_Deorbiting_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level Deorbiting scenarios...")
    
    for i in range(1, 6):
        data = generate_deorbit_scenario(seed_id=i)
        
        filename = f"Deorbiting_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Range Overshoot: {data['observation_data']['sequence'][0]['parameters']['Range_Error']})")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")