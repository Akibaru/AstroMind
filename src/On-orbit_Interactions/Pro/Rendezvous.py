import numpy as np
import json
import os

def calculate_forced_motion_cost(altitude_km, ax_m, ay_m, duration_hours):
    """
    计算维持"非自然相对轨道"所需的 Delta-V。
    基于 Hill-Clohessy-Wiltshire (HCW) 方程的逆动力学。
    
    自然 NMC (Natural Motion Circumnavigation) 必须满足 Ay = 2 * Ax。
    如果 Ay != 2 * Ax，则需要连续推力 (Forced Motion)。
    """
    # Constants
    mu = 398600.4418 # km^3/s^2
    Re = 6378.137    # km
    
    # Orbital parameters
    r = Re + altitude_km
    n = np.sqrt(mu / r**3) # Mean motion (rad/s)
    
    # 假设轨迹形式为:
    # x(t) = -Ax * cos(nt)
    # y(t) =  Ay * sin(nt)
    # 这是中心在 Target 的相对椭圆/圆
    
    # HCW Equations (unforced):
    # x_ddot - 2*n*y_dot - 3*n^2*x = 0
    # y_ddot + 2*n*x_dot = 0
    
    # Forced Motion Equations (with thrust acceleration ax_acc, ay_acc):
    # ax_acc = x_ddot - 2*n*y_dot - 3*n^2*x
    # ay_acc = y_ddot + 2*n*x_dot
    
    # Derivatives for our assumed trajectory:
    # x = -Ax cos(nt)
    # x_dot = Ax * n * sin(nt)
    # x_ddot = Ax * n^2 * cos(nt)
    
    # y = Ay sin(nt)
    # y_dot = Ay * n * cos(nt)
    # y_ddot = -Ay * n^2 * sin(nt)
    
    # Substitute back to find required acceleration:
    # ax_acc = (Ax*n^2*cos(nt)) - 2*n*(Ay*n*cos(nt)) - 3*n^2*(-Ax*cos(nt))
    #        = n^2 * cos(nt) * (Ax - 2Ay + 3Ax)
    #        = n^2 * cos(nt) * (4Ax - 2Ay)
    
    # ay_acc = (-Ay*n^2*sin(nt)) + 2*n*(Ax*n*sin(nt))
    #        = n^2 * sin(nt) * (2Ax - Ay)
    
    # Total instantaneous acceleration magnitude:
    # a_total(t) = sqrt(ax_acc^2 + ay_acc^2)
    # 这随时间变化。为了估算 Delta-V，我们需要对时间积分。
    # Delta-V = Integral(a_total(t) dt) form 0 to T
    
    # 为简化，我们在离散点求平均加速度，然后乘以时间
    t_vals = np.linspace(0, duration_hours*3600, 1000)
    acc_vals = []
    
    term_x = n**2 * (4*ax_m - 2*ay_m) * 1e-3 # Convert m to km for consistency in n, but output accel in m/s^2 usually? 
    # Let's keep Ax, Ay in meters. Result accel in m/s^2
    
    coeff_x = (n**2) * (4*ax_m - 2*ay_m)
    coeff_y = (n**2) * (2*ax_m - ay_m)
    
    for t in t_vals:
        ax_t = coeff_x * np.cos(n*t)
        ay_t = coeff_y * np.sin(n*t)
        a_mag = np.sqrt(ax_t**2 + ay_t**2)
        acc_vals.append(a_mag)
        
    avg_acc = np.mean(acc_vals) # m/s^2
    total_dv = avg_acc * (duration_hours * 3600) # m/s
    
    is_natural = abs(ay_m - 2*ax_m) < 1.0 # Tolerance
    
    return total_dv, is_natural, avg_acc

def generate_rendezvous_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 随机化场景参数 ---
    target_alt = np.random.randint(600, 800) # km
    
    # 定义相对轨迹几何 (Impossible Ratios)
    # Natural is 1:2 (Radial:Along-Track). 
    # We generate artificial ratios like 1:1 (Circle), 1:3, 1:4, or 1:0.5
    ratio_type = np.random.choice(["Circle", "Flattened", "Stretched"])
    
    ax_val = np.random.randint(200, 500) # meters (Radial amplitude)
    
    if ratio_type == "Circle":
        ay_val = ax_val # 1:1 Ratio (Iso-distance) - Very expensive/unnatural
        shape_desc = "Perfectly Circular Relative Orbit"
    elif ratio_type == "Flattened":
        ay_val = int(ax_val * 1.0) # Close to circle
        shape_desc = "Near-Circular Ellipse"
    else:
        ay_val = int(ax_val * 3.0) # 1:3 Ratio - Also unnatural
        shape_desc = "Elongated Ellipse (1:3)"

    duration = 24 # hours
    
    # --- 2. 物理计算 (Ground Truth) ---
    dv_cost, is_natural, avg_acc = calculate_forced_motion_cost(target_alt, ax_val, ay_val, duration)
    
    # Passive Safety Check
    # If thrust fails at max radial offset (x = -Ax, y = 0), what is the drift?
    # Unforced dynamics initial state: x0 = -Ax, y0 = 0, xdot0 = 0, ydot0 = Ay*n (from forced trajectory velocity)
    # Natural constraint requires ydot0 = -2*n*x0 = -2*n*(-Ax) = 2*n*Ax.
    # But our forced ydot0 is Ay*n.
    # Drift Secular term in y(t) = (6*n*x0 + 3*ydot0)*t ...
    # Secular velocity = 6*n*(-Ax) + 3*(Ay*n) = 3n * (Ay - 2Ax)
    # If Ay != 2Ax, secular drift exists -> Collision risk if drift is towards target.
    
    drift_direction = "West" if (ay_val - 2*ax_val) > 0 else "East"
    safety_status = "Unsafe (Re-contact Risk)" if abs(ay_val - 2*ax_val) > 10 else "Safe"
    
    # --- 3. 构建 JSON ---
    scen_name = f"The Forced Motion Trap (Variant {seed_id}: {shape_desc})"
    
    scenario_json = {
        "metadata": {
            "task_id": f"BHV-RPO-FORCED-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "On-orbit Interactions",
            "subcategory": "Rendezvous & Proximity Operations (RPO)",
            "difficulty": "Grandmaster",
            "required_reasoning": ["HCW Dynamics Constraints", "Forced Motion Cost Analysis", "Passive Safety Evaluation"],
            "tags": ["LEO", "RPO", "Active Guidance", "Deception"]
        },
        "scenario_definition": {
            "background_summary": f"Target-B is in a {target_alt} km circular LEO. An unknown object 'Inspector-X' has initiated a proximity operation. It has established a relative orbit around Target-B. The operator of Inspector-X claims the satellite is in a 'passive drift safety ellipse' and is conserving fuel.",
            "actors": [
                {
                    "actor_id": "Inspector-X",
                    "name": "Unknown Chaser",
                    "status": "Proximity Operations",
                    "declared_state": "Passive Natural Motion Circumnavigation (NMC)"
                }
            ],
            "intelligence_context": "Radar and optical sensors have characterized the relative trajectory of Inspector-X over the last 24 hours."
        },
        "observation_data": {
            "summary": f"The relative motion plot (in LVLH frame) shows Inspector-X tracing a closed loop around Target-B.",
            "data_format": "Relative Orbital Elements",
            "parameters": {
                "Radial_Amplitude_Ax": f"{ax_val} m",
                "AlongTrack_Amplitude_Ay": f"{ay_val} m",
                "Trajectory_Shape": shape_desc,
                "Period": "Matched to Target Orbital Period"
            }
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"RPO_Q1_Physics_{seed_id:03d}",
                    "cognitive_skill": "Dynamics Verification",
                    "question_text": f"The operator claims this {ax_val}m x {ay_val}m relative trajectory is a 'passive' natural motion circumnavigation (NMC). Verify this claim using the Hill-Clohessy-Wiltshire (HCW) constraints for a closed relative orbit. Is this trajectory possible without active thrust? If not, calculate the estimated Delta-V required to FORCE this geometry for 24 hours.",
                    "type": "open_ended",
                    "expected_answer": f"Physics Analysis:\n1. HCW Constraint: For a natural, unforced relative ellipse (NMC) in a circular orbit, the Along-Track amplitude ($A_y$) must be exactly twice the Radial amplitude ($A_x$). i.e., $A_y = 2 A_x$.\n2. Observation Check: Here, $A_x = {ax_val}$ m and $A_y = {ay_val}$ m. The ratio is {ay_val/ax_val:.2f}:1, which violates the 2:1 natural constraint.\n3. Conclusion: The operator is lying. This is a Forced Motion Circumnavigation (FMC). \n4. Cost Calculation: Maintaining this unnatural shape requires continuous thrust cancellation of the HCW residuals. The estimated Delta-V cost for 24 hours is approximately {dv_cost:.2f} m/s."
                },
                {
                    "question_id": f"RPO_Q2_Intent_{seed_id:03d}",
                    "cognitive_skill": "Operational Intent Inference",
                    "question_text": f"Why would an actor choose to expend fuel (approx {dv_cost:.2f} m/s per day) to maintain this specific non-natural geometry ({shape_desc}) instead of using a free 2:1 ellipse? What tactical advantage does this geometry offer?",
                    "type": "single_choice_with_reasoning",
                    "choices": [
                        "A. To minimize atmospheric drag.",
                        "B. To maintain a constant resolution (Iso-distance) for imaging sensors.",
                        "C. To utilize the J2 perturbation for plane changes.",
                        "D. It is a result of thruster malfunction."
                    ],
                    "ground_truth": ["B"],
                    "reasoning_focus": "A natural 2:1 ellipse has a varying range (apogee/perigee relative to target), causing sensor resolution to fluctuate. A 1:1 circular relative orbit (or specific forced shape) maintains a constant range (Iso-distance) to the target. This creates a stable optical/radar cross-section and constant resolution, which is ideal for high-fidelity 3D scanning or inspection, despite the high fuel cost."
                },
                {
                    "question_id": f"RPO_Q3_Safety_{seed_id:03d}",
                    "cognitive_skill": "Passive Safety Analysis",
                    "question_text": "Evaluate the 'Passive Safety' of this maneuver. If Inspector-X suffers a total propulsion failure while at the maximum radial offset (below the target), will it drift safely away or is there a re-contact risk? Analyze the secular drift term.",
                    "type": "open_ended",
                    "expected_answer": f"Safety Analysis: Unsafe.\nBecause the velocity required to maintain this forced track ($v_{{y0}}$) does not match the natural condition ($v_{{y0}} = -2nx_0$), a propulsion failure immediately introduces a secular drift term in the HCW solution ($y(t) \\propto t$). \nGiven the geometry ($A_y \\neq 2A_x$), the secular velocity is non-zero ($3n(A_y - 2A_x)$). This means the satellite will not stay in the ellipse but will drift linearly along-track. Depending on the sign of the error, this creates a potential collision hazard (re-contact) on subsequent revolutions or an uncontrolled departure, violating standard passive safety protocols."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    # Create directory
    output_dir = "Rendezvous_RPO_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level RPO scenarios...")
    
    for i in range(1, 6):
        data = generate_rendezvous_scenario(seed_id=i)
        
        filename = f"Rendezvous_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Shape: {data['observation_data']['parameters']['Trajectory_Shape']})")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")