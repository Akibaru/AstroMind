import numpy as np
import json
import os

def simulate_separation_dynamics(altitude_km, dv_vector_mps, orbits_to_sim=2):
    """
    模拟分离后的相对运动轨迹 (HCW Equations).
    
    State at T=0:
      r0 = [0, 0, 0] (At Parent center)
      v0 = [vx, vy, vz] (Separation Delta-V)
      
    HCW Solution for r0=0:
      x(t) = (vx/n)*sin(nt) + (2*vy/n)*(1-cos(nt))
      y(t) = (2*vx/n)*(cos(nt)-1) + (vy/n)*(4*sin(nt) - 3*nt)
      z(t) = (vz/n)*sin(nt)
      
    Trap Logic:
    If vy = 0 (Pure Radial Separation), the secular term (-3nt) in y(t) vanishes!
    y(t) becomes periodic: (2*vx/n)*(cos(nt)-1).
    This means the object DOES NOT DRIFT away. It oscillates and returns to y=0 every period.
    Since x(t) also returns to 0, collision (re-contact) occurs at t = 2*pi/n (One orbital period).
    """
    
    # Constants
    mu = 398600.4418 # km^3/s^2
    Re = 6378.137    # km
    
    r = Re + altitude_km
    n = np.sqrt(mu / r**3) # Mean motion (rad/s)
    period_s = 2 * np.pi / n
    
    vx, vy, vz = dv_vector_mps
    
    # Simulate for N orbits
    t_eval = np.linspace(0, orbits_to_sim * period_s, 500)
    
    trajectory = []
    min_dist_after_launch = 99999.0
    recontact_time = -1
    
    # Safe buffer (assume parent radius 1m, child radius 0.5m) -> 2m threshold
    collision_threshold = 2.0 
    
    # We skip the first few seconds where dist is naturally small
    start_check_idx = 10 
    
    for idx, t in enumerate(t_eval):
        nt = n * t
        sin_nt = np.sin(nt)
        cos_nt = np.cos(nt)
        
        # HCW propagation
        xt = (vx/n)*sin_nt + (2*vy/n)*(1-cos_nt)
        yt = (2*vx/n)*(cos_nt-1) + (vy/n)*(4*sin_nt - 3*nt)
        zt = (vz/n)*sin_nt
        
        dist = np.sqrt(xt**2 + yt**2 + zt**2)
        
        if idx > start_check_idx:
            if dist < min_dist_after_launch:
                min_dist_after_launch = dist
            
            if dist < collision_threshold and recontact_time < 0:
                recontact_time = t
                
    # Determine result
    if recontact_time > 0:
        outcome = "Re-contact (Collision)"
        drift_status = "No Secular Drift (Trapped)"
    else:
        # Check drift at end
        final_dist = np.sqrt(xt**2 + yt**2 + zt**2)
        if final_dist > 1000:
            outcome = "Safe Separation"
            drift_status = "Normal Drift"
        else:
            outcome = "Proximity Loitering"
            drift_status = "Low Drift"
            
    return outcome, recontact_time/3600.0, min_dist_after_launch

def generate_separation_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 随机化场景参数 ---
    target_alt = np.random.randint(500, 800) # km
    
    # Trap Design: Pure Radial Separation with tiny noise
    # Operator claims "Retrograde Separation" (which would be -Vy)
    # But actual telemetry shows +Vx (Radial) and Vy ~ 0
    
    dv_mag = np.random.uniform(0.1, 0.5) # m/s
    
    # Vector: Mostly Radial (X), Tiny Along-Track (Y)
    vx_val = dv_mag
    vy_val = np.random.normal(0, 0.001) # Almost zero, but realistic noise
    vz_val = 0.0
    
    dv_vector = [vx_val, vy_val, vz_val]
    
    # Simulation
    outcome, collision_time_hr, min_dist = simulate_separation_dynamics(target_alt, dv_vector)
    
    # --- 2. 构建文本 ---
    scen_name = f"The Boomerang Deployment (Variant {seed_id}: Radial Trap)"
    
    background = (
        f"Parent-Sat (Mother) is deploying a sensor node (Child) at {target_alt} km altitude. "
        f"The mission plan calls for a 'Safe Retrograde Drift' separation to establish a trailing formation 50 km behind. "
        f"The spring ejection mechanism fires at T=0."
    )
    
    obs_summary = (
        f"Telemetry indicates the ejection mechanism imparted a Delta-V magnitude of {dv_mag:.3f} m/s. "
        f"However, attitude control logs suggest a misalignment of 90 degrees during firing. "
        f"The reconstructed separation vector in LVLH frame is: \n"
        f"Vx (Radial) = {vx_val:.4f} m/s\n"
        f"Vy (Along-Track) = {vy_val:.4f} m/s\n"
        f"Vz (Cross-Track) = {vz_val:.4f} m/s."
    )
    
    gt_q1 = (
        f"Physics Analysis:\n"
        f"1. Dynamics Check: The mission requires a retrograde drift, which implies a negative Vy component (e.g., -{dv_mag:.2f} m/s). \n"
        f"2. Actual Vector: The observed vector is dominated by Vx ({vx_val:.4f} m/s) with negligible Vy. \n"
        f"3. HCW Solution: For pure radial separation ($v_y \\approx 0$), the secular drift term ($3nt$) in the HCW along-track equation vanishes. The trajectory becomes a closed 2:1 ellipse relative to the parent.\n"
        f"4. Outcome: Instead of drifting away, the Child satellite will complete one relative orbit and re-contact the Parent satellite in approximately {collision_time_hr:.2f} hours (One Orbital Period)."
    )
    
    gt_q2 = (
        f"Intent/Failure Analysis: \n"
        f"A 90-degree misalignment changing a Retrograde burn to a Radial burn is a catastrophic GNC error or intentional sabotage. \n"
        f"If intentional, this 'Boomerang' trajectory allows the Child satellite to loop around the Parent for 360-degree inspection and then return to the immediate vicinity (potentially for soft-capture or collision) without expending propellant for a rendezvous burn."
    )
    
    # --- 3. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"BHV-RPO-SEP-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "On-orbit Interactions",
            "subcategory": "Separation / Deployment",
            "difficulty": "Grandmaster",
            "required_reasoning": ["HCW Secular Drift Analysis", "Deployment Vector Verification", "Re-contact Risk Assessment"],
            "tags": ["LEO", "Deployment", "Collision Risk", "GNC Failure"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Parent-Sat",
                    "role": "Deployer",
                    "orbit": f"{target_alt} km Circular"
                },
                {
                    "actor_id": "Child-Node",
                    "role": "Payload",
                    "status": "Just Ejected"
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": "T=00:00",
                    "event_code": "SEPARATION_EVENT",
                    "parameters": {
                        "Delta_V_Magnitude": f"{dv_mag:.3f} m/s",
                        "Vector_LVLH": f"[{vx_val:.3f}, {vy_val:.3f}, {vz_val:.3f}] m/s"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"SEP_Q1_Physics_{seed_id:03d}",
                    "cognitive_skill": "Trajectory Prediction",
                    "question_text": f"Based on the observed separation vector [{vx_val:.3f}, {vy_val:.3f}, {vz_val:.3f}] m/s, calculate the relative position of the Child satellite after exactly one orbital period. Does this match the 'Safe Drift' mission plan?",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"SEP_Q2_Risk_{seed_id:03d}",
                    "cognitive_skill": "Safety Assessment",
                    "question_text": "What is the primary safety risk associated with this specific separation vector, and at what time (T+) will this risk manifest?",
                    "type": "open_ended",
                    "expected_answer": f"Risk: Re-contact / Collision.\nTime: T + {collision_time_hr:.2f} hours.\nReasoning: Due to the lack of along-track velocity ($v_y \\approx 0$), the relative motion equations contain only periodic terms. The Child will trace a loop and return to the origin (0,0,0) after one period ($T = 2\\pi/n$), causing a collision with the Parent."
                },
                {
                    "question_id": f"SEP_Q3_Countermeasure_{seed_id:03d}",
                    "cognitive_skill": "Mitigation Strategy",
                    "question_text": "The Parent-Sat realizes the error at T+10 minutes. To avoid the predicted re-contact after one orbit, what is the most fuel-efficient evasion maneuver?",
                    "type": "single_choice_with_reasoning",
                    "choices": [
                        "A. Thrust Radial (Outward) to widen the loop.",
                        "B. Thrust Along-Track (Posigrade/Retrograde) to introduce secular drift.",
                        "C. Thrust Cross-Track to change inclination.",
                        "D. Do nothing and rely on drag differential."
                    ],
                    "ground_truth": ["B"],
                    "reasoning_focus": "The root cause of the re-contact is the lack of secular drift (linear separation). In HCW dynamics, secular drift is driven *only* by the along-track velocity component ($y(t) \\propto -3nt v_{y0}$). Therefore, applying a burn in the Along-Track direction (Option B) immediately introduces a linear drift term that breaks the closed loop and ensures permanent separation. Radial burns (A) only change the shape of the ellipse but it remains closed/periodic."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "Separation_Interaction_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level Separation scenarios...")
    
    for i in range(1, 6):
        data = generate_separation_scenario(seed_id=i)
        
        filename = f"Separation_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Collision in {data['evaluation']['questions'][0]['expected_answer'].split('approximately ')[1].split(' hours')[0]} hrs)")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")