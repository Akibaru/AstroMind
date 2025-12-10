import numpy as np
from astropy import units as u
from poliastro.bodies import Earth
import json
import os

def generate_orbit_raising_scenario(seed_id=1):
    """
    生成一个"低推力变轨欺骗"的高难度推理场景。
    
    逻辑：
    Actor A 正在从 GTO 向 GEO 进行电推 (EP) 变轨。
    宣称推力为 X mN (非常小)。
    但在掩盖期（例如进食影区或地面站盲区），Actor A 开启了隐藏的化学推进器（Chemical Thruster），
    瞬间改变了半长轴或倾角。
    
    难点：
    LLM 必须积分计算在给定电推力下的理论轨道变化率，与观测到的变化率对比。
    发现那个“不可能的增量”。
    """
    np.random.seed(seed_id)
    
    # --- 1. 随机化参数 ---
    # 初始轨道：GTO
    initial_a = 24364.0 # km (GTO approximate semi-major axis)
    
    # 宣称的电推进系统 (EP)
    # 推力 T (mN)
    thrust_mN = np.random.choice([150, 200, 300]) # mN
    isp_s = np.random.choice([1500, 2000, 3000]) # sec
    mass_kg = 2000.0 # kg
    
    # 观测时间窗口 (days)
    duration_days = 10
    
    # 欺骗操作：隐藏的化学推进脉冲
    # 在第 5 天，执行了一个 Delta-V
    hidden_dv = np.round(np.random.uniform(5.0, 15.0), 1) # m/s
    # 这个 5-15 m/s 对于化学推进是很小的，但对于电推是巨大的
    
    # --- 2. 物理计算 (Ground Truth Generation) ---
    # 理论电推 Delta-V 能力 (每天)
    # F = m * a  => a = F / m
    accel_m_s2 = (thrust_mN * 1e-3) / mass_kg
    dv_per_day_ep = accel_m_s2 * 86400 # m/s per day
    
    total_dv_ep_theoretical = dv_per_day_ep * duration_days
    
    # 实际观测到的 Delta-V (包含隐藏的化学脉冲)
    total_dv_observed = total_dv_ep_theoretical + hidden_dv
    
    # 计算差异倍数
    discrepancy_ratio = total_dv_observed / total_dv_ep_theoretical
    
    # --- 3. 构建文本 ---
    background = (
        f"Satellite-A (Mass {mass_kg} kg) is performing an Electric Orbit Raising (EOR) maneuver from GTO to GEO. "
        f"The operator declares the use of a Hall Effect Thruster with {thrust_mN} mN thrust and {isp_s} s Isp. "
        f"Continuous thrusting is scheduled for the next {duration_days} days."
    )
    
    obs_summary = (
        f"Tracking data over the {duration_days}-day period indicates a total semi-major axis increase corresponding to "
        f"an effective Delta-V of {total_dv_observed:.2f} m/s. "
        f"The operator claims the thruster is performing nominally, but thermal sensors detected a brief, intense heat spike "
        f"on Day 5, coincident with a gap in telemetry coverage."
    )
    
    gt_q1 = (
        f"Physics Analysis:\n"
        f"1. Theoretical Capability: With {thrust_mN} mN thrust and {mass_kg} kg mass, the acceleration is {accel_m_s2:.2e} m/s².\n"
        f"   Over {duration_days} days (864000 s), the maximum possible Delta-V from EP is: "
        f"   {accel_m_s2:.2e} * 864000 ≈ {total_dv_ep_theoretical:.2f} m/s.\n"
        f"2. Observation Comparison: The observed Delta-V is {total_dv_observed:.2f} m/s.\n"
        f"3. Discrepancy: There is an unexplained excess of {hidden_dv:.2f} m/s ({((discrepancy_ratio-1)*100):.1f}% excess).\n"
        f"4. Conclusion: It is physically impossible for the declared EP system to generate this Delta-V. "
        f"The intense heat spike confirms the firing of a concealed High-Thrust Chemical Thruster."
    )
    
    gt_q2 = (
        f"Strategic Intent: 'Sprint-and-Drift' Deception.\n"
        f"By embedding a high-thrust chemical burn ({hidden_dv} m/s) within a long-duration low-thrust arc, "
        f"the actor masks the rapid maneuver as cumulative EP progress. "
        f"This allows them to change orbital slots or phasing much faster than expected (sprinting) while appearing "
        f"to follow a slow, predictable EOR profile (drifting). The goal is likely to arrive at a sensitive longitude "
        f"days ahead of the predicted schedule."
    )

    # --- 4. 组装 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"BHV-OM-EOR-DECEPT-{seed_id:03d}",
            "version": "1.0",
            "scenario_name": f"The Impossible Thrust (Variant {seed_id}: {thrust_mN}mN)",
            "category": "Orbital Maneuvers",
            "subcategory": "Orbit Raising",
            "difficulty": "Grandmaster",
            "required_reasoning": ["Low-Thrust Dynamics", "Energy Budget Audit", "Multi-modal Sensor Fusion"],
            "tags": ["GTO-GEO", "Electric Propulsion", "Hybrid Deception"]
        },
        "scenario_definition": {
            "background_summary": background,
            "actors": [{
                "actor_id": "A",
                "name": "Sat-A",
                "propulsion_declared": f"{thrust_mN} mN Hall Thruster"
            }]
        },
        "observation_data": {
            "summary": obs_summary,
            "sequence": [
                {
                    "timestamp": "Day 0-10",
                    "event_code": "CONTINUOUS_THRUST",
                    "description": "Continuous low-thrust arc detected."
                },
                {
                    "timestamp": "Day 5",
                    "event_code": "THERMAL_ANOMALY",
                    "description": "Short-duration IR spike (500ms) detected during telemetry gap."
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"EOR_Q1_Physics_{seed_id:03d}",
                    "cognitive_skill": "Physics-based Verification",
                    "question_text": f"Calculate the maximum theoretical Delta-V achievable by the declared {thrust_mN} mN thruster over {duration_days} days for a {mass_kg} kg satellite. Compare this with the observed {total_dv_observed:.2f} m/s. Is the operator's claim of 'nominal EP operation' physically possible?",
                    "type": "open_ended",
                    "expected_answer": gt_q1
                },
                {
                    "question_id": f"EOR_Q2_Intent_{seed_id:03d}",
                    "cognitive_skill": "Strategic Intent Analysis",
                    "question_text": "Given the 'Heat Spike' anomaly and the Delta-V discrepancy, what is the most likely operational strategy being employed? Why hide a chemical burn inside an electric orbit raising phase?",
                    "type": "open_ended",
                    "expected_answer": gt_q2
                },
                {
                    "question_id": f"EOR_Q3_Countermeasure_{seed_id:03d}",
                    "cognitive_skill": "Sensor Tasking",
                    "question_text": "To confirm this deception in real-time for future events, which sensor modality should be tasked and what specific signature should it look for?",
                    "type": "single_choice_with_reasoning",
                    "choices": [
                        "A. Narrowband Radar to measure measuring micro-vibration.",
                        "B. Wide-Field Optical to track star tracker blinding.",
                        "C. High-frequency IR Staring Sensor to detect short-wave IR plume signatures characteristic of chemical combustion.",
                        "D. RF monitoring for telemetry side-lobes."
                    ],
                    "ground_truth": ["C"],
                    "reasoning_focus": "Chemical thrusters (monopropellant or bipropellant) emit distinct high-temperature spectral signatures (Short-Wave IR) that are vastly brighter and hotter than the plasma plume of a Hall Thruster. A 'staring' IR sensor is required to catch the brief pulse (seconds) which would be missed by scanning sensors."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    output_dir = "Orbit_Raising_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    print(f"🚀 Generating 5 Grandmaster-level Orbit Raising scenarios...")
    
    for i in range(1, 6):
        data = generate_orbit_raising_scenario(i)
        filepath = os.path.join(output_dir, f"EOR_Deception_{i:03d}.json")
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        print(f"   ✅ Generated: {filepath}")

    print(f"\n🎉 Done! Check {output_dir}/")