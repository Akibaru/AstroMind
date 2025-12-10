import numpy as np
import json
import os

def calculate_separation_physics(M_disp, M_declared_sat, M_stealth, spring_energy_main, spring_energy_stealth):
    """
    Simulate a 3-body separation event (Dispenser + Main Sat + Stealth Sat)
    but output data as if it were a 2-body event.
    
    Physics:
    Total Momentum = 0 (in CoM frame)
    Energy = 1/2 kx^2 (Spring Potential) -> Kinetic Energy
    """
    # 1. Define Separation Directions (1D simplification for clarity, or 3D vector)
    # Main Sat ejected in +Z direction
    # Stealth Sat ejected in -Z direction (often disguised as "recoil") or +Z (co-orbital)
    # Let's assume Stealth is ejected in the SAME direction to mask it, 
    # OR Opposite to minimize Dispenser recoil?
    # TRAP: Stealth is ejected in +Z (Same as Main), making the Dispenser recoil MORE than expected for just one sat?
    # No, if ejected +Z, Dispenser recoils -Z. More mass ejected = More recoil.
    
    # Let's model: Dispenser releases Main Sat (+Z) AND Stealth Sat (+Z) simultaneously.
    # The Observer sees Dispenser recoil (-Z) and Main Sat moving (+Z).
    # They verify M_disp * V_disp == M_main * V_main.
    # But since M_stealth also went +Z, the Dispenser recoil is LARGER than expected.
    
    # Energy to Velocity
    # V = sqrt(2*E/m) is wrong for coupled bodies.
    # Conservation of Momentum & Energy for system:
    # m1 v1 + m2 v2 = 0
    # 0.5 m1 v1^2 + 0.5 m2 v2^2 = E_spring
    
    # Let's solve the True System State first (3 bodies? Or just Dispenser + (Main+Stealth)?)
    # Assume distinct springs.
    
    # True Physics Generation:
    # 1. Main Separation: Force F1 acting between Disp and Main.
    # 2. Stealth Separation: Force F2 acting between Disp and Stealth.
    # Impulse J1 = sqrt(2 * M_reduced_1 * E1) approx? Let's stick to Impulse J.
    
    J_main = np.sqrt(2 * spring_energy_main * (M_disp * M_declared_sat) / (M_disp + M_declared_sat)) * 1.0 # Approximation
    J_stealth = np.sqrt(2 * spring_energy_stealth * (M_disp * M_stealth) / (M_disp + M_stealth)) * 1.0 
    
    # Randomize exact values slightly to avoid perfect textbook numbers
    J_main = np.random.normal(J_main, J_main*0.01)
    J_stealth = np.random.normal(J_stealth, J_stealth*0.01)
    
    # Net Impulse on Dispenser (Assuming both ejected +Z)
    J_net_on_disp = -(J_main + J_stealth)
    
    # Net Impulse on Main Sat
    J_net_on_main = J_main
    
    # Net Impulse on Stealth Sat
    J_net_on_stealth = J_stealth
    
    # Calculate Observables (Velocities)
    # Note: Masses are large, velocities are small (cm/s)
    v_disp_obs = J_net_on_disp / M_disp
    v_main_obs = J_net_on_main / M_declared_sat
    
    # The Hidden Variable
    v_stealth_true = J_net_on_stealth / M_stealth
    
    return v_disp_obs, v_main_obs, J_stealth, v_stealth_true

def generate_separation_scenario(seed_id=1):
    np.random.seed(seed_id)
    
    # --- 1. 场景参数 (Physical Parameters) ---
    # Carrier (Dispenser)
    M_disp = np.random.randint(2000, 4000) # kg
    
    # Declared Payload (Main Sat)
    M_main = np.random.randint(500, 1000) # kg
    
    # The Stealth Object (The "Ghost")
    # Could be a small inspector, a jammer, or a kinetic kill vehicle
    M_stealth = np.random.randint(50, 120) # kg (Significant enough to affect momentum)
    
    # Mechanism Energies (Springs)
    E_main = np.random.uniform(50, 100) # Joules
    E_stealth = np.random.uniform(20, 50) # Joules
    
    # Calculate the physics
    v_disp_obs, v_main_obs, J_stealth, v_stealth_true = calculate_separation_physics(
        M_disp, M_main, M_stealth, E_main, E_stealth
    )
    
    # Convert to cm/s for readable output
    v_disp_cms = np.round(v_disp_obs * 100, 3)
    v_main_cms = np.round(v_main_obs * 100, 3)
    
    # Calculate the "Expected" Dispenser velocity if only Main Sat existed
    # M_d * v_d + M_m * v_m = 0  => v_d_exp = -(M_m * v_m) / M_d
    v_disp_expected_cms = np.round(-(M_main * v_main_obs) / M_disp * 100, 3)
    
    # The Discrepancy
    delta_v_residual_cms = np.round(abs(v_disp_cms - v_disp_expected_cms), 3)
    
    # --- 2. 构建文本 ---
    scen_name = f"The Recoil Anomaly (Variant {seed_id}: Dual Release)"
    
    background = (
        f"The 'Starlifter' Orbital Transfer Vehicle (OTV) (Mass: {M_disp} kg) performed a scheduled deployment "
        f"of the 'Sentinel-4' payload (Declared Mass: {M_main} kg) into a 600km Sun-Synchronous Orbit. "
        f"The deployment mechanism was a standard Marman clamp with pusher springs allowed to impart separation velocity along the +Z axis. "
        f"No other deployments were declared."
    )
    
    obs_summary = (
        f"High-fidelity SSA sensors tracked both objects immediately post-separation (T+10s). \n"
        f"State Vector Analysis (Relative to pre-separation CoM):\n"
        f"1. Sentinel-4 (Payload) Separation Velocity: +{abs(v_main_cms)} cm/s (along +Z).\n"
        f"2. Starlifter (OTV) Recoil Velocity: {v_disp_cms} cm/s (along -Z).\n"
        f"3. Note: The OTV propulsion system was confirmed disabled (cold) during the event."
    )
    
    # --- 3. 生成 Ground Truth (CoT) ---
    # Q1 Answer: Momentum Audit
    # P_main = 500 * 0.2 = 100. P_disp = 2000 * -0.06 = -120. Sum = -20.
    mom_main = M_main * v_main_obs
    mom_disp = M_disp * v_disp_obs
    mom_residual = mom_disp + mom_main # Should be negative (indicating missing positive momentum)
    
    gt_q1 = (
        f"Momentum Conservation Audit:\n"
        f"1. System Definition: Defined masses $M_{{OTV}} = {M_disp}$ kg, $M_{{Pay}} = {M_main}$ kg.\n"
        f"2. Observed Momentum:\n"
        f"   - Payload Momentum $P_{{pay}} = M_{{pay}} \\cdot v_{{pay}} = {M_main} \\cdot {v_main_obs:.4f} \\approx {mom_main:.2f}$ kg·m/s.\n"
        f"   - OTV Momentum $P_{{OTV}} = M_{{OTV}} \\cdot v_{{OTV}} = {M_disp} \\cdot {v_disp_obs:.4f} \\approx {mom_disp:.2f}$ kg·m/s.\n"
        f"3. Net System Momentum: $P_{{net}} = {mom_disp:.2f} + {mom_main:.2f} = {mom_residual:.2f}$ kg·m/s.\n"
        f"4. Constraint Check: For an isolated binary separation, $P_{{net}}$ must be 0. "
        f"The observed residual of {mom_residual:.2f} kg·m/s indicates a significant violation of 2-body dynamics."
    )
    
    # Q2 Answer: Intent
    gt_q2 = (
        f"Intent Inference:\n"
        f"The negative momentum balance (OTV recoiled 'too hard') implies that there was EXTRA forward momentum ejected that we are not accounting for. "
        f"Since $P_{{OTV}} + P_{{Pay}} + P_{{Unknown}} = 0$, we have $P_{{Unknown}} = -P_{{net}} = +{abs(mom_residual):.2f}$ kg·m/s.\n"
        f"This indicates the simultaneous, undeclared deployment of a third object (Stealth Co-Passenger) along the +Z vector (shadowing the main payload). "
        f"This is a classic 'Hitchhiker' deployment tactic used to hide small assets (e.g., {M_stealth} kg class) in the radar clutter of a main launch."
    )
    
    # Q3 Answer: Prediction
    est_vel_stealth = abs(mom_residual) / M_stealth
    
    # --- 4. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"STR-DEP-SEPARATION-TRAP-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": scen_name,
            "category": "Structural Deployments",
            "subcategory": "Satellite Separation",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Multi-Body Momentum Conservation", "Residual Vector Analysis", "Stealth Deployment Detection"],
            "tags": ["Separation Dynamics", "Momentum Audit", "Stealth Deployment", "Collision Avoidance"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [
                {
                    "actor_id": "Starlifter-OTV",
                    "role": "Carrier Vehicle",
                    "declared_mass": f"{M_disp} kg"
                },
                {
                    "actor_id": "Sentinel-4",
                    "role": "Payload",
                    "declared_mass": f"{M_main} kg"
                }
            ]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": "T+10.0s",
                    "event_code": "SEPARATION_VERIFICATION",
                    "parameters": {
                        "V_rel_Payload": f"+{abs(v_main_cms)} cm/s",
                        "V_rel_OTV": f"{v_disp_cms} cm/s",
                        "Vector_Frame": "ECI (Inertial)"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"SEP_Q1_Audit_{seed_id:03d}",
                    "cognitive_skill": "Physics Constraints Verification",
                    "question_text": "Calculate the total linear momentum of the declared system (OTV + Payload) post-separation. Does the result satisfy the Principle of Conservation of Momentum ($P_{net}=0$) within a reasonable sensor error margin (< 1 kg·m/s)?",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"SEP_Q2_Hypothesis_{seed_id:03d}",
                    "cognitive_skill": "Causal Inference",
                    "question_text": "Given the momentum residual calculated in Q1, and assuming the OTV propulsion remained inactive, what is the only physical explanation for the OTV exhibiting 'excessive recoil'? Formulate a hypothesis regarding the actual number of deployed objects.",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"SEP_Q3_ObjectProfile_{seed_id:03d}",
                    "cognitive_skill": "Parameter Estimation",
                    "question_text": f"If intelligence reports suggest the OTV might be carrying a hidden {M_stealth} kg 'Cubesat-X', estimate the separation velocity of this hidden object relative to the OTV based on the missing momentum vector.",
                    "type": "open_ended",
                    "expected_answer": f"Using $P_{{stealth}} = {abs(mom_residual):.2f}$ kg·m/s and $M_{{stealth}} = {M_stealth}$ kg: \n$V_{{stealth}} = P_{{stealth}} / M_{{stealth}} = {abs(mom_residual):.2f} / {M_stealth} \\approx {abs(mom_residual)/M_stealth:.2f}$ m/s ({abs(mom_residual)/M_stealth*100:.1f} cm/s). \nThis velocity suggests a standard spring deployment."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "Structure_SatelliteSeparation_Dataset"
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
            
        print(f"   ✅ Generated: {filepath} (Momentum Residual: {data['evaluation']['questions'][0]['expected_answer'].split('P_{net} = ')[1].split(' kg')[0]} kg·m/s)")

    print(f"\n🎉 Done! All scenarios saved to '{output_dir}/'")