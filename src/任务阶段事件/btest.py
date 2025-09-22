import os
import glob
import json
import csv
import re
import time # 新增：导入时间模块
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

# 新增：为每个请求之间增加延迟（秒）。对于大模型，可以从10-15秒开始尝试。
# 如果依然失败，可以适当增加这个值。
SECONDS_BETWEEN_REQUESTS = 15

# 存放所有场景文件夹的根目录 ( '.' 代表当前目录)
SCENARIOS_ROOT_DIR = '.'

# --- 脚本核心功能 ---

client = OpenAI(
    base_url=OLLAMA_API_BASE,
    api_key='ollama' 
)

def build_prompt_from_scenario(scenario):
    """从场景JSON数据构建一个标准化的Prompt"""
    try:
        background = scenario["scenario_definition"]["background_summary"]
        observations = scenario["observation_data"]["summary"]
        questions = scenario["evaluation"]["questions"]
        
        prompt_text = f"""
You are a world-class space domain awareness expert. Analyze the following satellite behavior scenario and answer the question(s). For each question, provide only the letter of the correct option as your final answer.

**Scenario Background:**
{background}

**Observations:**
{observations}
"""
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
    """使用Ollama进行推理，并返回原始输出和解析后的答案列表"""
    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=150
        )
        model_output = response.choices[0].message.content.strip()
        parsed_answers = re.findall(r'[A-D]', model_output.upper())
        return model_output, parsed_answers if parsed_answers else ["N/A"]
    except Exception as e:
        print(f"\nAn error occurred while calling Ollama for model {model_name}: {e}")
        return f"API_ERROR: {e}", ["ERROR"]

def main():
    """主执行函数 (已增加延迟功能)"""
    print("--- Starting Batch Test for Local Ollama Models (with delay) ---")
    
    scenario_files = glob.glob(os.path.join(SCENARIOS_ROOT_DIR, '**/*_Scenario_*.json'), recursive=True)
    
    if not scenario_files:
        print(f"Error: No scenario files found matching pattern '*_Scenario_*.json' in '{SCENARIOS_ROOT_DIR}'.")
        return

    print(f"Found {len(scenario_files)} scenario files to test.")
    
    all_results = []
    summary_results = []
    
    for model in MODELS_TO_TEST:
        print(f"\n===== Testing Model: {model} =====")
        model_correct_count = 0
        model_total_questions = 0
        
        for filepath in tqdm(scenario_files, desc=f"Testing {model}"):
            with open(filepath, 'r', encoding='utf-8') as f:
                scenario_data = json.load(f)

            prompt = build_prompt_from_scenario(scenario_data)
            if not prompt:
                continue

            # !!! 新增的关键代码 !!!
            # 在每次API请求前暂停一段时间，给系统喘息之机
            time.sleep(SECONDS_BETWEEN_REQUESTS)

            raw_output, model_answers = get_model_answers(model, prompt)
            questions = scenario_data["evaluation"]["questions"]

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
                    "is_correct": is_correct,
                    "raw_model_output": raw_output
                })
        
        accuracy = (model_correct_count / model_total_questions) * 100 if model_total_questions > 0 else 0
        summary_line = f"Model: {model} | Accuracy: {accuracy:.2f}% ({model_correct_count}/{model_total_questions})"
        print(summary_line)
        summary_results.append(summary_line)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    detailed_report_filename = f'Batch_Test_Detailed_Report_{timestamp}.csv'
    with open(detailed_report_filename, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ["model_name", "scenario_file", "question_id", "model_answer", "correct_answer", "is_correct", "raw_model_output"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_results)
    print(f"\nDetailed report saved to: {detailed_report_filename}")

    summary_report_filename = f'Batch_Test_Summary_{timestamp}.txt'
    with open(summary_report_filename, 'w', encoding='utf-8') as f:
        f.write("--- Ollama Batch Test Summary ---\n")
        f.write(f"Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total Scenarios: {len(scenario_files)}\n")
        f.write(f"Delay Between Requests: {SECONDS_BETWEEN_REQUESTS} seconds\n")
        f.write("----------------------------------\n")
        for line in summary_results:
            f.write(line + "\n")
    print(f"Summary report saved to: {summary_report_filename}")

if __name__ == "__main__":
    main()