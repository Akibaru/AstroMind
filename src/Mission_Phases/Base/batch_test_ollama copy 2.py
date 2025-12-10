import os
import glob
import json
import csv
import re
from datetime import datetime
from openai import OpenAI
from tqdm import tqdm

# --- 配置区 ---

# 您提供的Ollama OpenAI兼容API端点
OLLAMA_API_BASE = "http://127.0.0.1:11434/v1"

# 需要进行批量测试的模型列表
MODELS_TO_TEST = [
    "qwen3:8b"
]

# 存放所有场景文件夹的根目录 ( '.' 代表当前目录)
SCENARIOS_ROOT_DIR = '.'

# --- 脚本核心功能 ---

# 初始化OpenAI客户端，指向本地Ollama服务
# api_key对于本地Ollama不是必需的，但通常需要提供一个非空字符串
client = OpenAI(
    base_url=OLLAMA_API_BASE,
    api_key='ollama' 
)

def build_prompt_from_scenario(scenario):
    """从场景JSON数据构建一个标准化的Prompt"""
    try:
        background = scenario["scenario_definition"]["background_summary"]
        observations = scenario["observation_data"]["summary"]
        # 支持多问题和单问题格式
        questions = scenario["evaluation"]["questions"]
        
        prompt_text = f"""
You are a world-class space domain awareness expert. Analyze the following satellite behavior scenario and answer the question(s). For each question, provide only the letter of the correct option as your final answer.

1. Follow the reasoning steps below, ensuring each step logically follows from the previous one and cites relevant evidence (such as background information, observation sequences, or intelligence events). If the question involves quantitative parameters (e.g., velocity increment), include estimation logic in the appropriate step. If the evidence is insufficient to draw a single conclusion, discuss the uncertainty in Step 5.

2. Analyze the Initial State: Summarize the initial orbits, statuses, and background environment of Target A and Target B, including orbital altitude, inclination, potential threats, etc. Explain how these states might influence subsequent possible events (e.g., orbital congestion could increase collision risk).

3. Identify Key Events: Based on observation sequences and intelligence/events, describe any unusual changes or events that occurred, including the time, changes in orbital parameters (such as the direction of velocity increment), and any external factors (like warnings). Link back to the initial state to explain how these events deviated from expectations.

4. Assess Possible Causes: Based on the information from Steps 1 and 2, as well as general space knowledge (such as principles of orbital dynamics), list at least 3-5 possible causes for the behavior. For each cause, briefly explain the supporting evidence and assign a preliminary confidence level (High/Medium/Low). Use a table format for clarity, for example:

Possible Cause	Supporting Evidence	Preliminary Confidence
Example: Routine Orbit Maintenance	Orbital decay is common	Medium

5. Conduct Logical Elimination: Systematically eliminate implausible options based on principles of astrodynamics (e.g., tangential maneuvers affect altitude, normal maneuvers affect inclination) and common sense. Explain the reasoning for each elimination and discuss the strength of the evidence for the remaining options. If the question requires parameter prediction (such as Δv direction or magnitude), use basic formulas in this step for estimation (e.g., Δv≈(change in inclination×orbital velocity)/sin(inclination)) and state your assumptions. If multiple options cannot be fully ruled out, prioritize the remaining options.

6. Draw a Final Conclusion: Based on the preceding steps, select the most probable behavior or parameter (if uncertain, list the top 2-3 options with their probabilities). Explain your final judgment, including key assumptions, potential uncertainties (such as data noise), and why it is superior to other options.

Now, please answer the question following the steps above.

**Scenario Background:**
{background}

**Observations:**
{observations}
"""
        # 遍历所有问题并附加到Prompt
        for i, q in enumerate(questions):
            question_text = q["question_text"]
            choices_text = "\n".join(q["choices"])
            prompt_text += f"""
---
**Question {i+1}:**
{question_text}

**Options:**
{choices_text}

**Your Answer for Question {i+1} (A, B, C, or D):**
"""
        return prompt_text
        
    except KeyError as e:
        print(f"Error: Missing key {e} in scenario file.")
        return None

def get_model_answers(model_name, prompt):
    """使用Ollama进行推理，并返回解析后的答案列表"""
    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": prompt}],
            temperature=0, # 设置为0以获得更确定的输出
            max_tokens=50  # 为多个答案留出足够空间
        )
        model_output = response.choices[0].message.content.strip()
        
        # 使用正则表达式查找所有A, B, C, D的选项
        parsed_answers = re.findall(r'[A-D]', model_output.upper())
        return parsed_answers if parsed_answers else ["N/A"]

    except Exception as e:
        print(f"\nAn error occurred while calling Ollama for model {model_name}: {e}")
        return ["ERROR"]

def main():
    """主执行函数"""
    print("--- Starting Batch Test for Local Ollama Models ---")
    
    # 递归查找所有场景JSON文件
    scenario_files = glob.glob(os.path.join(SCENARIOS_ROOT_DIR, '**/*_Scenario_*.json'), recursive=True)
    
    if not scenario_files:
        print(f"Error: No scenario files found matching pattern '*_Scenario_*.json' in '{SCENARIOS_ROOT_DIR}'.")
        print("Please ensure this script is in the same root directory as the scenario folders.")
        return

    print(f"Found {len(scenario_files)} scenario files to test.")
    
    all_results = []
    summary_results = []
    
    # 外层循环：遍历每个模型
    for model in MODELS_TO_TEST:
        print(f"\n===== Testing Model: {model} =====")
        model_correct_count = 0
        model_total_questions = 0
        
        # 内层循环：遍历每个场景文件
        for filepath in tqdm(scenario_files, desc=f"Testing {model}"):
            with open(filepath, 'r', encoding='utf-8') as f:
                scenario_data = json.load(f)

            prompt = build_prompt_from_scenario(scenario_data)
            print(prompt)  # 打印生成的prompt以供调试
            if not prompt:
                print(f"Skipping file due to parsing error: {filepath}")
                continue

            model_answers = get_model_answers(model, prompt)
            questions = scenario_data["evaluation"]["questions"]

            # 评估每个问题的答案
            for i, q in enumerate(questions):
                model_total_questions += 1
                correct_answer = q["ground_truth"][0]
                model_answer = model_answers[i] if i < len(model_answers) else "N/A"
                
                is_correct = (model_answer == correct_answer)
                if is_correct:
                    model_correct_count += 1
                
                all_results.append({
                    "model_name": model,
                    "scenario_file": filepath,
                    "question_id": q["question_id"],
                    "model_answer": model_answer,
                    "correct_answer": correct_answer,
                    "is_correct": is_correct
                })
        
        # 计算并存储该模型的总结
        accuracy = (model_correct_count / model_total_questions) * 100 if model_total_questions > 0 else 0
        summary_line = f"Model: {model} | Accuracy: {accuracy:.2f}% ({model_correct_count}/{model_total_questions})"
        print(summary_line)
        summary_results.append(summary_line)

    # --- 生成报告 ---
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 1. 写入详细的CSV报告
    detailed_report_filename = f'Batch_Test_Detailed_Report_{timestamp}.csv'
    with open(detailed_report_filename, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ["model_name", "scenario_file", "question_id", "model_answer", "correct_answer", "is_correct"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_results)
    print(f"\nDetailed report saved to: {detailed_report_filename}")

    # 2. 写入总结的TXT报告
    summary_report_filename = f'Batch_Test_Summary_{timestamp}.txt'
    with open(summary_report_filename, 'w', encoding='utf-8') as f:
        f.write("--- Ollama Batch Test Summary ---\n")
        f.write(f"Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total Scenarios: {len(scenario_files)}\n")
        f.write("----------------------------------\n")
        for line in summary_results:
            f.write(line + "\n")
    print(f"Summary report saved to: {summary_report_filename}")


if __name__ == "__main__":
    main()