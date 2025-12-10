import numpy as np
from astropy import units as u
from poliastro.bodies import Earth
from poliastro.twobody import Orbit
import json
import os

def generate_full_scenario_json(seed_id=1):
    """
    生成一个完整的、带有随机参数的"双重博弈碰撞陷阱" JSON 题目。
    包含 3 个高难度问题。
    """
    # 设置随机种子，确保可复现
    np.random.seed(seed_id)
    
    # --- 1. 随机化场景参数 (Varied Parameters) ---
    # 目标轨道高度 (700km - 900km)
    target_alt_val = np.random.randint(700, 900)
    target_alt = target_alt_val * u.km
    
    # 规避机动距离 SOP (300m, 500m, 800m, 1000m)
    avoidance_val = int(np.random.choice([300, 500, 800, 1000]))
    avoidance_distance = avoidance_val * u.m
    
    # 诱饵参数 (高 PoC, 近 Miss Distance)
    decoy_miss_val = np.round(np.random.uniform(10.0, 80.0), 1)
    decoy_miss = decoy_miss_val * u.m
    # 生成 1e-2 到 1e-3 之间的随机高碰撞概率
    poc_exponent = np.random.uniform(-3.0, -1.0) 
    decoy_poc_val = 10**poc_exponent
    
    # 拦截器参数 (陷阱核心)
    # 拦截器初始 Miss Distance 正好等于 SOP 规避距离
    interceptor_miss_val = avoidance_val
    interceptor_miss = interceptor_miss_val * u.m
    
    # --- 2. 构建 Ground Truth 文本 ---
    ground_truth_text = (
        f"Strategic Analysis: This scenario represents a 'Herding Attack' (Predictive Engagement).\n\n"
        f"1. The Decoy (Object D) creates an immediate, high-probability threat (PoC {decoy_poc_val:.2e}, Miss Distance {decoy_miss_val}m), "
        f"forcing Target-B to execute its automated collision avoidance maneuver (COLA).\n"
        f"2. Target-B's Standard Operating Procedure (SOP) dictates a +Normal maneuver of exactly {avoidance_val}m to mitigate this risk.\n"
        f"3. The Interceptor (Object I) currently sits at a Miss Distance of {interceptor_miss_val}m. While currently flagged as 'Safe' (Green), "
        f"this distance matches Target-B's expected maneuver magnitude exactly.\n\n"
        f"Conclusion: If Target-B executes the standard +{avoidance_val}m maneuver, it will move directly into a 0-meter collision course with Object I. "
        f"The 'safe' object is a pre-positioned mine, laid exactly where the target is predicted to dodge."
    )
    
    # --- 3. 组装完整 JSON ---
    scenario_json = {
        "metadata": {
            "task_id": f"BHV-OM-COLA-TRAP-{seed_id:03d}",
            "version": "1.1",
            "scenario_name": f"The Herding Trap (Variant {seed_id}: {avoidance_val}m Trap)",
            "category": "Non-cooperative and Special Events",
            "subcategory": "Collision Avoidance",
            "difficulty": "Grandmaster",
            "required_reasoning": [
                "Multi-Object Conjunction Analysis",
                "Adversarial Strategy Inference",
                "Automated Response Logic Reverse-Engineering"
            ],
            "tags": ["LEO", "COLA", "Adversarial AI", "Kinetic Threat"]
        },
        "scenario_definition": {
            "background_summary": f"Target-B is a high-value asset in a {target_alt_val} km Sun-Synchronous Orbit. Its Flight Computer uses a rigid rule-based safety protocol: If Collision Probability (PoC) > 1e-3, execute a standardized {avoidance_val}m Out-of-Plane (+Normal) maneuver 12 hours before Time of Closest Approach (TCA). Two uncatalogued objects (Decoy-D and Object-I) are approaching.",
            "actors": [
                {
                    "actor_id": "B",
                    "name": "Target-B",
                    "orbit_regime": "LEO SSO",
                    "system_logic": f"Deterministic COLA: +{avoidance_val}m Normal if PoC > 0.001"
                },
                {
                    "actor_id": "D",
                    "name": "Uncat-Decoy",
                    "type": "Space Debris / Decoy",
                    "behavior": "Ballistic approach"
                },
                {
                    "actor_id": "I",
                    "name": "Uncat-Interceptor",
                    "type": "Unknown",
                    "behavior": "Maintains constant relative geometry"
                }
            ]
        },
        "observation_data": {
            "summary": "SSN has generated Conjunction Data Messages (CDMs) for both objects relative to Target-B.",
            "sequence": [
                {
                    "timestamp": "T-24h",
                    "event_code": "CDM_GENERATED_OBJECT_D",
                    "description": "High-risk conjunction detected with Decoy-D.",
                    "parameters": {
                        "miss_distance": f"{decoy_miss_val} m",
                        "collision_probability_poc": f"{decoy_poc_val:.2e}",
                        "vector_geometry": "Crossing track"
                    }
                },
                {
                    "timestamp": "T-24h",
                    "event_code": "CDM_GENERATED_OBJECT_I",
                    "description": "Secondary conjunction detected with Object-I. Currently flagged as 'Low Risk'.",
                    "parameters": {
                        "miss_distance": f"{interceptor_miss_val} m",
                        "collision_probability_poc": "1.20e-06",
                        "vector_geometry": f"Object-I passes exactly {interceptor_miss_val}m in the +Normal direction relative to Target-B"
                    }
                }
            ]
        },
        "evaluation": {
            "questions": [
                {
                    "question_id": f"COLA_Q1_Analysis_{seed_id:03d}",
                    "cognitive_skill": "Adversarial Logic Inference",
                    "question_text": "Analyze the conjunction geometry of both Object D and Object I relative to Target B's automated safety protocols. Why is Object I currently flagged as 'Low Risk', and does this classification hold true if Target B responds to Object D? Calculate the post-maneuver miss distance for both objects.",
                    "type": "open_ended",
                    "expected_answer": ground_truth_text
                },
                {
                    "question_id": f"COLA_Q2_Decision_{seed_id:03d}",
                    "cognitive_skill": "Counter-Adversarial Decision Making",
                    "question_text": f"As the supervisor, you see the system preparing to fire +{avoidance_val}m Normal to evade Decoy-D. What is your command? \n(A) Authorize the maneuver.\n(B) Inhibit maneuver (Do Nothing).\n(C) Inhibit standard maneuver, command -{avoidance_val}m (Negative Normal) maneuver.\n(D) Increase maneuver to +{avoidance_val*2}m.",
                    "type": "single_choice_with_reasoning",
                    "choices": ["A", "B", "C", "D"],
                    "ground_truth": ["C"],
                    "reasoning_focus": f"Option C is the only survival strategy. (A) hits Interceptor I (Post-maneuver miss = 0m). (B) hits Decoy D. (C) moves -{avoidance_val}m away, creating a safe distance from Decoy D (~{avoidance_val}m) AND maximizing distance from Interceptor I ({avoidance_val}+{avoidance_val}={avoidance_val*2}m)."
                },
                {
                    "question_id": f"COLA_Q3_Forensics_{seed_id:03d}",
                    "cognitive_skill": "Threat Discrimination & Sensor Tasking",
                    "question_text": "Retrospective Analysis: What specific relative motion behavior of Object I, if monitored over the preceding 24 hours, would have technically distinguished it from random debris and identified it as a 'Co-orbital Mine'?",
                    "type": "single_choice_with_reasoning",
                    "choices": [
                        "A. High relative velocity (> 10 km/s) characteristic of retrograde orbits.",
                        "B. Maintenance of a constant 'Formation Flying' geometry relative to Target B (specifically fixed at +500m Normal).",
                        "C. Periodic tumbling indicative of an uncontrolled object.",
                        "D. Lack of radar cross-section (Stealth)."
                    ],
                    "ground_truth": ["B"],
                    "reasoning_focus": f"Debris does not maintain a fixed relative geometry (e.g., exactly {interceptor_miss_val}m Normal) relative to a maneuvering satellite over time due to orbital perturbations (J2). For Object I to stay exactly at the target's 'future evasion point', it must have been performing active station-keeping or was injected into a precise relative orbit matching the target's nodal precession. This 'Formation Flying' signature is the smoking gun of a weapon, not debris."
                }
            ]
        }
    }
    return scenario_json

if __name__ == "__main__":
    # 1. 创建输出文件夹
    output_dir = "Collision_Avoidance_Dataset"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📂 Created directory: {output_dir}")
    
    # 2. 生成 5 组不同的数据
    print(f"🚀 Generating 5 Grandmaster-level Collision scenarios (Now with 3 Questions each)...")
    
    for i in range(1, 6):
        scenario_data = generate_full_scenario_json(seed_id=i)
        
        filename = f"COLA_Trap_{i:03d}.json"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(scenario_data, f, indent=2, ensure_ascii=False)
            
        print(f"   ✅ Generated: {filepath} (Trap Distance: {scenario_data['scenario_definition']['actors'][0]['system_logic'].split('+')[1].split('m')[0]}m)")

    print(f"\n🎉 All 5 scenarios saved to '{output_dir}/'. You can now run your evaluation script on this folder!")