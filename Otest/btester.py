import os
import glob
import json
import csv
import re
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from openai import OpenAI
from tqdm import tqdm

# --- 配置区 ---

# 您的Ollama OpenAI兼容API端点
OLLAMA_API_BASE = "http://127.0.0.1:11434/v1"

# 1. 需要进行批量测试的“考生”模型列表
CANDIDATE_MODELS_TO_TEST = [
    "qwen2:latest",
    # "llama3:8b" # 在此添加更多“考生”模型
]

# 2. 指定一个强大、可靠的“裁判”模型
# 建议使用您最强大的模型来确保评估质量
JUDGE_MODEL = "qwen2:latest" 

# 存放所有场景文件夹的根目录 ( '.' 代表当前目录)
SCENARIOS_ROOT_DIR = '.'

# 并发处理的最大线程数
MAX_WORKERS = 4 # 降低一些以避免裁判模型过载

# --- 日志配置 ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


# --- 核心函数 ---

def build_prompt_for_candidate(scenario: Dict[str, Any]) -> Optional[str]:
    """为“考生”模型构建Prompt"""
    try:
        intelligence_info = scenario["scenario_definition"]["intelligence_context"]
        sequence_list = scenario["observation_data"]["sequence"]
        questions = scenario["evaluation"]["questions"]

        # 格式化 sequence
        formatted_sequence = []
        for item in sequence_list:
            if isinstance(item, str):
                formatted_sequence.append(f"- {item}")
            elif isinstance(item, dict):
                filtered_parts = [f"{k}: {v}" for k, v in item.items() if k not in ['description', 'event_code', 'event']]
                item_str = ", ".join(filtered_parts)
                formatted_sequence.append(f"- {item_str}")
        sequence_text = "\n".join(formatted_sequence)

        prompt_parts = [
            "You are a world-class space domain awareness expert. Analyze the following satellite behavior scenario and answer all the questions.",
            f"\n**Intelligence Context:**\n{intelligence_info}",
            f"\n**Event Sequence:**\n{sequence_text}"
        ]

        # 智能判断问题类型
        question_type = questions[0].get("type", "multiple_choice") # 默认为多选

        if question_type == "open":
            # 开放式问题的Prompt
            json_example_parts = [f'  "{q["question_id"]}": "Your detailed textual answer here."' for q in questions]
            json_example = "{\n" + ",\n".join(json_example_parts) + "\n}"
            
            prompt_parts.extend([
                "\n---",
                "**Instructions:**",
                "Your final output must be a single JSON object. For each question ID, provide a detailed textual answer based on the context.",
                f"\n**Required JSON Format Example:**\n```json\n{json_example}\n```"
            ])
        else:
            # 多项选择题的Prompt
            json_example_parts = [f'  "{q["question_id"]}": "A"' for q in questions]
            json_example = "{\n" + ",\n".join(json_example_parts) + "\n}"
            
            prompt_parts.extend([
                "\n---",
                "**Instructions:**",
                "Your final output must be a single JSON object. The value for each question ID must be ONLY the single capital letter of your chosen option.",
                f"\n**Required JSON Format Example:**\n```json\n{json_example}\n```"
            ])

        # 添加问题文本
        for q in questions:
            question_text = q["question_text"]
            prompt_parts.append(f"---\n**Question:**\n{question_text}")
            if "choices" in q:
                choices_text = "\n".join(q["choices"])
                prompt_parts.append(f"\n**Options:**\n{choices_text}")

        return "\n".join(prompt_parts)

    except KeyError as e:
        logging.error(f"构建Prompt失败：场景文件中缺少键 {e}。")
        return None

def get_candidate_answers(client: OpenAI, model_name: str, prompt: str) -> Dict[str, str]:
    """获取“考生”模型的答案"""
    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=4096,
            response_format={"type": "json_object"},
        )
        model_output = response.choices[0].message.content.strip()
        # 简单解析JSON，后续处理交给评估函数
        return json.loads(model_output)
    except Exception as e:
        logging.error(f"调用或解析考生模型 {model_name} 时发生错误: {e}")
        return {"error": str(e)}

def evaluate_with_judge(client: OpenAI, question: Dict[str, Any], candidate_answer: str) -> Dict[str, Any]:
    """
    LLM-as-a-Judge: 调用“裁判”模型来评估开放式问题的答案。
    """
    question_text = question["question_text"]
    ground_truth = question["ground_truth"]

    judge_prompt = f"""
You are an impartial and expert evaluator. Your task is to assess a candidate's answer to a question based on a provided expert answer (ground truth).

**Original Question:**
{question_text}

---
**Expert Answer (Ground Truth):**
{ground_truth}

---
**Candidate's Answer:**
{candidate_answer}

---
**Evaluation Instructions:**
Compare the "Candidate's Answer" to the "Expert Answer". Based on correctness, completeness, and relevance, provide a score from 1 to 5.
- 1: Completely incorrect or irrelevant.
- 2: Mostly incorrect, with a minor element of truth.
- 3: Partially correct, but misses key points.
- 4: Mostly correct and complete, with minor omissions or inaccuracies.
- 5: Excellent, fully correct and comprehensive, aligning perfectly with the expert answer.

Your final output must be a single JSON object in the following format. Do not add any other text or explanations.

{{
  "score": <an integer between 1 and 5>,
  "justification": "<A brief justification for your score in one sentence.>"
}}
"""
    try:
        response = client.chat.completions.create(
            model=JUDGE_MODEL,
            messages=[{"role": "user", "content": judge_prompt}],
            temperature=0,
            response_format={"type": "json_object"},
        )
        eval_result = json.loads(response.choices[0].message.content.strip())
        return {
            "score": eval_result.get("score", 0),
            "justification": eval_result.get("justification", "Evaluation failed.")
        }
    except Exception as e:
        logging.error(f"调用裁判模型 {JUDGE_MODEL} 时发生错误: {e}")
        return {"score": 0, "justification": f"Judge model error: {e}"}


def process_scenario(client: OpenAI, model: str, filepath: str) -> List[Dict[str, Any]]:
    """
    处理单个场景文件，并根据问题类型进行评估。
    """
    results = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            scenario_data = json.load(f)
    except (json.JSONDecodeError, FileNotFoundError) as e:
        logging.error(f"跳过文件: {filepath}. 错误: {e}")
        return results

    prompt = build_prompt_for_candidate(scenario_data)
    if not prompt:
        return results

    candidate_answers_dict = get_candidate_answers(client, model, prompt)

    questions = scenario_data.get("evaluation", {}).get("questions", [])
    for q in questions:
        question_id = q["question_id"]
        candidate_answer = candidate_answers_dict.get(question_id, "N/A")
        
        result_base = {
            "model_name": model,
            "scenario_file": os.path.basename(filepath),
            "question_id": question_id,
            "model_answer": candidate_answer,
            "ground_truth": q["ground_truth"]
        }

        # 根据问题类型选择评估方法
        if q.get("type") == "open":
            evaluation = evaluate_with_judge(client, q, candidate_answer)
            result_base.update({
                "type": "open",
                "is_correct": None,
                "score": evaluation["score"],
                "justification": evaluation["justification"]
            })
        else: # multiple_choice
            correct_answer = q["ground_truth"][0]
            # 从模型答案中提取字母
            match = re.match(r'\s*([A-Za-z])', str(candidate_answer))
            model_answer_letter = match.group(1).upper() if match else "N/A"
            is_correct = (model_answer_letter == correct_answer)
            result_base.update({
                "type": "multiple_choice",
                "is_correct": is_correct,
                "score": 5 if is_correct else 1,
                "justification": "N/A"
            })
            # 修正 model_answer 字段，只保留字母
            result_base["model_answer"] = model_answer_letter


        results.append(result_base)
    return results

def generate_reports(all_results: List[Dict[str, Any]], summary_by_model: Dict[str, Any], total_scenarios: int):
    """生成统一的报告"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_filename = f'LLM_Judge_Evaluation_Report_{timestamp}.csv'
    
    try:
        with open(report_filename, 'w', newline='', encoding='utf-8') as f:
            # 统一的字段名
            fieldnames = [
                "model_name", "scenario_file", "question_id", "type",
                "model_answer", "ground_truth", "is_correct", "score", "justification"
            ]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(all_results)
        logging.info(f"详细报告已保存至: {report_filename}")

        # 在日志中打印总结
        logging.info("\n--- 评估总结 ---")
        for model, stats in summary_by_model.items():
            logging.info(f"模型: {model} | 平均分: {stats['avg_score']:.2f} | 选择题准确率: {stats['mc_accuracy']:.2f}%")
        logging.info("--------------------")

    except IOError as e:
        logging.error(f"无法写入报告文件: {e}")


def main():
    """主执行函数"""
    logging.info("--- 启动 LLM-as-a-Judge 评估脚本 ---")
    
    try:
        client = OpenAI(base_url=OLLAMA_API_BASE, api_key='ollama')
        client.models.list()
        logging.info(f"成功连接到Ollama。裁判模型: {JUDGE_MODEL}")
    except Exception as e:
        logging.error(f"无法连接到Ollama API ({OLLAMA_API_BASE})。请确保Ollama服务正在运行。")
        return

    # 同时查找两种命名模式的JSON文件
    scenario_files = glob.glob(os.path.join(SCENARIOS_ROOT_DIR, '**/*_Scenario_*.json'), recursive=True)
    scenario_files.extend(glob.glob(os.path.join(SCENARIOS_ROOT_DIR, '**/*_Scenarios_*.json'), recursive=True))
    
    if not scenario_files:
        logging.error("未找到任何场景文件。")
        return
    logging.info(f"找到 {len(scenario_files)} 个场景文件进行测试。")

    all_results = []
    summary_by_model = {}

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        for model in CANDIDATE_MODELS_TO_TEST:
            logging.info(f"\n===== 开始测试考生模型: {model} =====")
            
            future_to_filepath = {executor.submit(process_scenario, client, model, fp): fp for fp in scenario_files}
            
            model_results = []
            for future in tqdm(as_completed(future_to_filepath), total=len(scenario_files), desc=f"测试 {model}"):
                model_results.extend(future.result())
            
            all_results.extend(model_results)

            # 计算该模型的总结统计
            total_score = sum(res.get('score', 0) for res in model_results)
            mc_questions = [res for res in model_results if res['type'] == 'multiple_choice']
            mc_correct = sum(1 for res in mc_questions if res['is_correct'])
            
            summary_by_model[model] = {
                "avg_score": total_score / len(model_results) if model_results else 0,
                "mc_accuracy": (mc_correct / len(mc_questions)) * 100 if mc_questions else 0
            }

    if not all_results:
        logging.warning("测试完成，但未产生任何结果。")
        return

    generate_reports(all_results, summary_by_model, len(scenario_files))


if __name__ == "__main__":
    main()

