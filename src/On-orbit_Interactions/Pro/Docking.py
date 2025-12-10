import numpy as np
import json
import os

def simulate_rbar_drift(altitude_km, hold_distance_m, vy_perturbation_mps, duration_min=60):
    """
    模拟 R-Bar 停泊点的被动漂移轨迹。
    
    物理原理 (HCW Equations):
    初始状态: 
      x0 = hold_distance_m (Radial, e.g., 100m below target is positive or negative depending on frame)
      y0 = 0 (Along-Track)
      vx0 = 0 (Radial velocity is 0 at hold)
      vy0 = vy_perturbation_mps (The 'hidden' perturbation)
    
    Frame: LVLH (Local Vertical Local Horizontal)
      x: Radial (Outward/Up from Earth) -> Target is at (0,0). Chaser at -100m means below target.
      y: Along-Track (Velocity direction)
      
    如果 Chaser 在 Target 下方 (x < 0, e.g. -100), 重力大于离心力? No.
    Let's use standard HCW:
      x_ddot - 2n y_dot - 3n^2 x = 0
      y_ddot + 2n x_dot = 0
      
    Safe R-Bar approach typically from +R-Bar (below target? No, standard LVLH x is radial out).
    Earth -> Target -> Space.
    Usually docking is from -Vbar or +Rbar.
    If approaching from x > 0 (Above) or x < 0 (Below).
    Gravity Gradient usually pulls objects apart radially.
    
    Trap Logic:
    A small +Vy (Along track velocity) induces a Coriolis acceleration -2nVy in X.
    This can overcome the gravity gradient separation trend.
    """
    
    # Constants
    mu = 398600.4418 # km^3/s^2
    Re = 6378.137    # km
    
    r = Re + altitude_km
    n = np.sqrt(mu / r**3) # Mean motion (rad/s)
    
    # Initial State
    # Scenario: Approaching from x_0 (Radial). Let's say x_0 = +100m (Above) or -100m (Below).
    # Let's assume x_0 > 0 (Above target). 
    # Passive drift for x_0 > 0 with zero velocity: drifts UP (away). Safe.
    # With perturbation vy_0:
    
    x0 = hold_distance_m # m
    y0 = 0
    vx0 = 0
    vy0 = vy_perturbation_mps
    
    t_eval = np.linspace(0, duration_min * 60, 1000) # seconds
    
    positions = []
    min_dist = 99999.0
    collision_detected = False
    
    # Analytical HCW Solution (Unforced)
    for t in t_eval:
        nt = n * t
        sin_nt = np.sin(nt)
        cos_nt = np.cos(nt)
        
        # x(t)
        term1 = (4-3*cos_nt)*x0 + 0
        term2 = (sin_nt/n)*vx0 + (2/n)*(1-cos_nt)*vy0
        xt = term1 + term2
        
        # y(t)
        term3 = 6*(sin_nt - nt)*x0 + y0
        term4 = (2/n)*(cos_nt-1)*vx0 + (1/n)*(4*sin_nt - 3*nt)*vy0
        yt = term3 + term4
        
        dist = np.sqrt(xt**2 + yt**2)
        if dist < min_dist:
            min_dist = dist
            
        if dist < 2.0: # Collision threshold 2m
            collision_detected = True
            
    return min_dist, collision_detected, n

def generate_docking_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 随机化场景参数 ---
    target_alt = np.random.randint(400, 600) # km (ISS-like or LEO)
    
    # Hold Distance (R-Bar)
    # x_0 negative means BELOW target (Earth-side). This is a common approach corridor.
    # We choose a distance between 50m and 200m
    hold_dist = -1 * np.random.randint(50, 200) 
    
    # Perturbation
    # We need to find a Vy that causes a collision.
    # For x0 < 0, natural drift is downwards (more negative).
    # Coriolis acceleration ax = 2*n*ydot. 
    # If ydot > 0 (forward), ax > 0 (upwards).
    # If we add enough positive ydot, we can make it drift UP into the target.
    
    # Trial and error to find a "Killer Vy"
    # We want collision in ~20-40 mins
    # Heuristic: vy approx -3 * n * x0 / 2 ?? No, let's just search.
    
    # Generate a range of Vy, check for collision
    killer_vy = 0.0
    for test_vy in np.linspace(0.01, 0.5, 50):
        m_dist, is_col, _ = simulate_rbar_drift(target_alt, hold_dist, test_vy)
        if m_dist < 5.0: # Close enough to be scary
            killer_vy = test_vy
            break
            
    # Add some noise so it's not a perfect zero-miss (make it realistic threat)
    final_vy = killer_vy + np.random.uniform(-0.005, 0.005)
    
    # Re-simulate to get final ground truth
    min_dist_final, collision_final, mean_motion_n = simulate_rbar_drift(target_alt, hold_dist, final_vy)
    
    impact_result = "Impact/Collision" if min_dist_final < 3.0 else "Dangerous Near Miss (< 5m)"
    
    # --- 2. 构建文本 ---
    scen_name = f"The Weaponized Passive Abort (Variant {seed_id}: R-Bar Trap)"
    
    background = (
        f"Chaser-C is attempting to dock with Target-T (High Value Asset) at {target_alt} km altitude. "
        f"Chaser-C is currently holding at {abs(hold_dist)}m on the +R-Bar (Earth-side, below target). "
        f"Suddenly, Chaser-C reports a 'Critical GNC Failure' and declares an immediate 'Passive Abort'. "
        f"It shuts down all thrusters, claiming it will drift naturally away from the target due to orbital mechanics."
    )
    
    obs_summary = (
        f"Telemetry at the moment of 'Shutdown' (T=0) confirms Radial Velocity (Vx) is 0.0 m/s. "
        f"However, Doppler lidar detects a small residual Along-Track Velocity (Vy) of {final_vy:.3f} m/s. "
        f"The operator of Chaser-C insists this minor residual is within the 'Safe Deadband' and poses no threat."
    )
    
    gt_q1 = (
        f"Physics Analysis: \n"
        f"1. Baseline Dynamics: An object holding at x = {hold_dist}m (Below Target) with zero relative velocity usually drifts safely downward (away) due to orbit period differences.\n"
        f"2. Coriolis Effect: However, the non-zero Along-Track velocity (Vy = {final_vy:.3f} m/s) induces a radial Coriolis acceleration ($a_x = 2n \\dot{{y}}$). Given $n \\approx {mean_motion_n:.5f}$ rad/s, this positive Vy creates an UPWARD acceleration towards the target.\n"
        f"3. Trajectory Propagation: Solving the HCW equations reveals that this specific Vy is tuned to overpower the natural separation drift. \n"
        f"4. Conclusion: The trajectory is NOT a safe abort. It loops directly towards the target, resulting in a {impact_result} within 60 minutes."
    )
    
    gt_q2 = (
        f"Intent Analysis: Weaponized Abort.\n"
        f"The magnitude of Vy ({final_vy:.3f} m/s) is too high for a standard station-keeping deadband (typically < 0.005 m/s) but small enough to go unnoticed by automated 'Threshold Monitors'. "
        f"By introducing this vector just before declaring 'Failure', the attacker converts a standard safety protocol (Passive Abort) into a kinetic strike trajectory. "
        f"This disguise exploits the target's assumption that 'R-Bar is always safe'."
    )
    
    # --- 3. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"BHV-RPO-DOCK-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "On-orbit Interactions",
            "subcategory": "Docking",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Coriolis Effect in HCW", "Passive Safety Corridor Analysis", "Trajectory Propagation"],
            "tags": ["LEO", "Docking", "Kinetic Threat", "Abnormal Behavior"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Chaser-C",
                    "role": "Servicing Satellite (Unverified)",
                    "state": f"Holding at {abs(hold_dist)}m R-Bar",
                    "declared_action": "Passive Safe Abort (Drift Out)"
                },
                {
                    "actor_id": "Target-T",
                    "role": "HVA",
                    "orbit": f"{target_alt} km Circular"
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": "T=00:00",
                    "event_code": "ABORT_DECLARED",
                    "description": "Chaser-C declares loss of control. Propulsion Disabled."
                },
                {
                    "timestamp": "T=00:01",
                    "event_code": "STATE_VECTOR_UPDATE",
                    "parameters": {
                        "Relative_Position": f"[{hold_dist}, 0, 0] m (LVLH)",
                        "Relative_Velocity": f"[0, {final_vy:.3f}, 0] m/s (LVLH)"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"DOCK_Q1_Physics_{seed_id:03d}",
                    "cognitive_skill": "Trajectory Safety Verification",
                    "question_text": f"Evaluate the 'Passive Safety' claim. Using the HCW equations for an altitude of {target_alt} km, calculate the minimum approach distance of Chaser-C in the next 60 minutes given the initial state x={hold_dist}m, vy={final_vy:.3f} m/s. Does it drift safely away as claimed?",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"DOCK_Q2_Intent_{seed_id:03d}",
                    "cognitive_skill": "Malicious Intent Detection",
                    "question_text": f"Standard docking hold deadbands are typically < 0.01 m/s. Why would a 'failed' satellite have a residual along-track velocity of {final_vy:.3f} m/s exactly directed to induce Coriolis acceleration towards the target? Interpret the intent.",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"DOCK_Q3_Countermeasure_{seed_id:03d}",
                    "cognitive_skill": "Defensive Maneuver Selection",
                    "question_text": "Target-T needs to perform an emergency collision avoidance maneuver. Given the Chaser is coming from below (+R-Bar) and spiraling up due to +Vy, which maneuver direction maximizes separation distance most efficiently?",
                    "type": "single_choice_with_reasoning",
                    "choices": [
                        "A. Thrust Down (+Radial) to match the Chaser's drift.",
                        "B. Thrust Forward (+V-Bar) to run away.",
                        "C. Thrust Out-of-Plane (Normal) to break the collision plane.",
                        "D. Thrust Up (-Radial) to increase altitude."
                    ],
                    "ground_truth": ["B"],
                    "reasoning_focus": "Thrusting Forward (+V-Bar) lowers the Target's orbit (paradoxically), increasing its mean motion and causing it to drift forward faster relative to the chaser, while also introducing an altitude separation. More importantly, since the incoming threat is driven by Coupled R-Bar/V-Bar dynamics, an Along-Track burn typically clears the error ellipse fastest. Out-of-plane (C) is also valid but often slower to build range. Option B (Posigrade burn) is generally the standard 'Go-Around' maneuver for R-Bar breaches."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    # Create directory
    output_dir = "Docking_Interaction_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level Docking scenarios...")
    
    for i in range(1, 6):
        data = generate_docking_scenario(seed_id=i)
        
        filename = f"Docking_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Trap Vy: {data['observation_data']['sequence'][1]['parameters']['Relative_Velocity']})")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")