import json
import os
import random
import subprocess
import re
import uuid
from datetime import datetime, timedelta

# --- 配置部分 ---

# 定义输出目录
OUTPUT_DIR = "generated_benchmarks"

# 定义每个场景模板及其对应的仿真脚本和参数
SCENARIO_TEMPLATES = {
    "orbit_raising": {
        "json_template": "Orbit_Raising_Boosting.json",
        "script_template": "Orbit_Raising_Boosting.py",
        "params": {
            "alt_p_before": lambda: random.uniform(350, 450),
            "alt_a_before": lambda p: p + random.uniform(1, 10),
            "alt_final": lambda: random.uniform(500, 800)
        }
    },
    "position_keeping": {
        "json_template": "Position_Keeping_Maneuver.json",
        "script_template": "Position_Keeping_Maneuver.py",
        "params": {
            "a_before": lambda: 42164 + random.uniform(-0.5, 0.5),
            "inc_before": lambda: random.uniform(0.05, 0.1),
            "delta_v_normal": lambda: random.uniform(0.4, 0.6),
            "delta_v_tangential": lambda: random.uniform(0.01, 0.05)
        }
    },
    "collision_avoidance": {
        "json_template": "Collision_Avoidance_Maneuver.json",
        "script_template": "Collision_Avoidance_Maneuver.py",
        "params": {
            "a_before": lambda: random.uniform(6900, 7100),
            "inc_before": lambda: random.uniform(97.0, 99.0),
            "raan_before": lambda: random.uniform(0, 360),
            "delta_v_normal": lambda: random.uniform(0.2, 1.0)
        }
    },
    "orbit_transfer": {
        "json_template": "Orbit_Transfer_Maneuver.json",
        "script_template": "Orbit_Transfer_Maneuver.py",
        "params": {
            "a_initial": lambda: random.uniform(8000, 12000),
            "ecc_initial": lambda: random.uniform(0.15, 0.35),
            "thrust": lambda: random.uniform(0.8e-7, 1.2e-7)
        }
    },
    "constellation_phasing": {
        "json_template": "Constellation_Deployment_Phasing.json",
        "script_template": "Constellation_Deployment_Phasing.py",
        "params": {
            "a_initial": lambda: random.uniform(6900, 7000),
            "delta_a": lambda: random.uniform(5, 15) # 要降低的高度
        }
    }
}

def parse_simulation_output(output_str):
    """
    解析仿真脚本的stdout，提取参数。
    假定输出格式为 '  "key": value, "key2": value2'
    """
    data_points = []
    # 找到所有 "key": value 格式的行
    matches = re.findall(r'\s*"([^"]+)":\s*([\d\.-]+)', output_str)
    
    # 将找到的匹配项分组到字典中
    current_params = {}
    for key, value in matches:
        # 假设当遇到一个已经存在的键时，代表一个新的数据点
        if key in current_params:
            data_points.append(current_params)
            current_params = {}
        current_params[key] = float(value)
    if current_params:
        data_points.append(current_params)
        
    return data_points


def generate_scenario_variant(scenario_name, index):
    """
    为给定的场景生成一个变体。
    """
    config = SCENARIO_TEMPLATES[scenario_name]
    
    # 1. 读取并修改仿真脚本模板
    with open(config["script_template"], 'r') as f:
        script_content = f.read()

    # 随机化参数
    params = config["params"]
    # 特殊处理依赖性参数
    if scenario_name == "orbit_raising":
        p_before = params["alt_p_before"]()
        a_before = params["alt_a_before"](p_before)
        final_alt = params["alt_final"]()
        script_content = script_content.replace(
            "alt_p_before = 379 * u.km", f"alt_p_before = {p_before:.2f} * u.km"
        ).replace(
            "alt_a_before = 381 * u.km", f"alt_a_before = {a_before:.2f} * u.km"
        ).replace(
            "alt_final = 500 * u.km", f"alt_final = {final_alt:.2f} * u.km"
        )
    elif scenario_name == "position_keeping":
        script_content = script_content.replace(
            "a_before = 42163.95 * u.km", f"a_before = {params['a_before']():.2f} * u.km"
        ).replace(
            "inc_before = 0.085 * u.deg", f"inc_before = {params['inc_before']():.3f} * u.deg"
        ).replace(
            "delta_v = np.array([0, 0.02, 0.5]) * u.m / u.s",
            f"delta_v = np.array([0, {params['delta_v_tangential']():.3f}, {params['delta_v_normal']():.3f}]) * u.m / u.s"
        )
    elif scenario_name == "collision_avoidance":
         script_content = script_content.replace(
             "orbit_before = Orbit.from_classical(\n    attractor=Earth, a=6928.1 * u.km, ecc=0.001 * u.one, inc=97.400 * u.deg,\n    raan=150.000 * u.deg, argp=0 * u.deg, nu=0 * u.deg\n)",
             f"orbit_before = Orbit.from_classical(\n    attractor=Earth, a={params['a_before']():.1f} * u.km, ecc=0.001 * u.one, inc={params['inc_before']():.3f} * u.deg,\n    raan={params['raan_before']():.3f} * u.deg, argp=0 * u.deg, nu=0 * u.deg\n)"
         ).replace(
             "delta_v = np.array([0.01, 0.01, 0.3]) * u.m / u.s",
             f"delta_v = np.array([0.01, 0.01, {params['delta_v_normal']():.2f}]) * u.m / u.s"
         )
    elif scenario_name == "orbit_transfer":
        script_content = script_content.replace(
            "a_initial = 10000 * u.km", f"a_initial = {params['a_initial']():.1f} * u.km"
        ).replace(
            "ecc_initial = 0.25 * u.one", f"ecc_initial = {params['ecc_initial']():.3f} * u.one"
        ).replace(
            "f = 1e-7", f"f = {params['thrust']():.2e}"
        )
    elif scenario_name == "constellation_phasing":
        a_init = params['a_initial']()
        a_final = a_init - params['delta_a']()
        script_content = script_content.replace(
            "orbit_before = Orbit.from_classical(\n    attractor=Earth, a=6928.1 * u.km",
            f"orbit_before = Orbit.from_classical(\n    attractor=Earth, a={a_init:.1f} * u.km"
        ).replace(
            "target_a = 6918.1 * u.km", f"target_a = {a_final:.1f} * u.km"
        )

    # 2. 运行修改后的脚本并捕获输出
    temp_script_path = "temp_simulation.py"
    with open(temp_script_path, 'w') as f:
        f.write(script_content)
    
    result = subprocess.run(["python", temp_script_path], capture_output=True, text=True)
    os.remove(temp_script_path)

    if result.returncode != 0:
        print(f"--- ERROR running simulation for {scenario_name} ---")
        print(result.stderr)
        return

    # 3. 解析仿真输出
    sim_data = parse_simulation_output(result.stdout)
    if not sim_data or not all(sim_data):
        print(f"--- ERROR parsing output for {scenario_name} ---")
        print(result.stdout)
        return
        
    # 4. 读取JSON模板并注入新数据
    with open(config["json_template"], 'r') as f:
        json_data = json.load(f)

    # 更新 observation_data.sequence
    for i, data_point in enumerate(sim_data):
        if i < len(json_data["observation_data"]["sequence"]):
            json_data["observation_data"]["sequence"][i]["parameters"] = data_point

    # 更新元数据以确保唯一性
    base_task_id = json_data["metadata"]["task_id"]
    json_data["metadata"]["task_id"] = f"{base_task_id}_VAR_{index}"
    
    # 更新时间戳
    start_time = datetime.now()
    for i in range(len(json_data["observation_data"]["sequence"])):
        # 假设事件之间有固定的时间间隔
        event_time = start_time + timedelta(hours=i*2)
        json_data["observation_data"]["sequence"][i]["timestamp"] = event_time.isoformat() + "Z"


    # 5. 保存新的JSON文件
    output_filename = os.path.join(OUTPUT_DIR, f"{scenario_name}_{index:03d}.json")
    with open(output_filename, 'w') as f:
        json.dump(json_data, f, indent=2)

    print(f"Successfully generated: {output_filename}")


def main():
    """
    主函数，用于生成所有场景的变体。
    """
    num_each = int(input("您希望为每个场景类型生成多少个变体? "))
    
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        print(f"Created output directory: {OUTPUT_DIR}")

    for scenario_name in SCENARIO_TEMPLATES:
        print(f"\n--- Generating scenarios for: {scenario_name.upper()} ---")
        for i in range(1, num_each + 1):
            generate_scenario_variant(scenario_name, i)

if __name__ == "__main__":
    main()