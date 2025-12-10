# -*- coding: utf-8 -*-
"""
一个经过优化的Python脚本，用于通过Ollama对本地语言模型进行并发批量测试。
"""

import os
import glob
import json
import csv
import re
import logging
from datetime import datetime
from openai import OpenAI, APIConnectionError
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Any, Optional

# --- 配置区 ---

# Ollama OpenAI兼容API端点
OLLAMA_API_BASE: str = "http://127.0.0.1:11434/v1"

# 需要进行批量测试的模型列表
MODELS_TO_TEST: List[str] = [
    # "mistral:7b"  # 请替换为您要测试的模型名称, e.g., "llama3:8b"
    # "qwen:latest",
    # "qwen3:4b",
    # "mistral:7b",
    # "qwen3:8b",
    # "llama3.1:8b",
    # "gemma3:1b",
    # "gpt-oss:20b",
    # "deepseek-r1:latest"
    "qwen2:latest",
    "qwen2.5:latest",
    "llama3.2:latest"
]

# 存放所有场景文件夹的根目录 ( '.' 代表当前目录)
SCENARIOS_ROOT_DIR: str = '.'

# 并发处理场景文件的最大工作线程数
# 可根据您的机器性能和Ollama的承载能力进行调整
MAX_WORKERS: int = 32

# --- 日志配置 ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()  # 输出到控制台
    ]
)

# --- 核心函数 ---

def build_prompt_from_scenario(scenario: Dict[str, Any]) -> Optional[str]:
    """
    从场景JSON数据构建一个要求JSON输出的Prompt。
    """
    try:
        # background = scenario["scenario_definition"]["background_summary"]
        # observations = scenario["observation_data"]["summary"]
        # questions = scenario["evaluation"]["questions"]
        intelligence_info = scenario["scenario_definition"]["intelligence_context"]
        # 2. 提取并格式化 sequence
        sequence_list = scenario["observation_data"]["sequence"]
        # [修正] 智能处理 sequence，使其可以处理字符串列表或对象列表
        # 如果是对象列表，则排除 'description' 和 'event_code' 字段
        formatted_sequence = []
        for item in sequence_list:
            if isinstance(item, str):
                # 如果是字符串，直接使用
                formatted_sequence.append(f"- {item}")
            elif isinstance(item, dict):
                # 如果是字典（对象），则过滤掉不想要的字段并格式化
                filtered_parts = [f"{k}: {v}" for k, v in item.items() if k not in ['description', 'event_code', 'event']]
                item_str = ", ".join(filtered_parts)
                formatted_sequence.append(f"- {item_str}")
        sequence_text = "\n".join(formatted_sequence)
        questions = scenario["evaluation"]["questions"]
        # print(questions)


        # [PROMPT 优化] 将示例从 "YOUR_ANSWER_HERE" 改为 "A"，为模型提供更清晰的格式引导
        json_example_parts = [f'  "{q["question_id"]}": "A"' for q in questions]
        json_example = "{\n" + ",\n".join(json_example_parts) + "\n}"

        # prompt_parts = [
        #     "You are a helpful assistant.",
        #     "Your final output must be a single JSON object containing all your answers. Do not include any other text, explanations, or markdown formatting before or after the JSON object.",
        #     f"\n**Scenario Background:**\n{background}",
        #     f"\n**Observations:**\n{observations}"
        # ]
        prompt_parts = [
            "You are a helpful assistant.",
            "Your final output must be a single JSON object containing all your answers. Do not include any other text, explanations, or markdown formatting before or after the JSON object.",
            f"\n**Intelligence Context:**\n{intelligence_info}",
            f"\n**Event Sequence:**\n{sequence_text}"
        ]
        
        for q in questions:
            question_text = q["question_text"]
            choices_text = "\n".join(q["choices"])
            prompt_parts.append(
                f"---\n**Question (ID: {q['question_id']}):**\n{question_text}\n\n**Options:**\n{choices_text}"
            )

        # [PROMPT 优化] 增加更明确的指令，要求只输出选项字母
        prompt_parts.extend([
            "\n---",
            "**Instructions:**",
            "Provide your answers for all questions in the specified JSON format. The value for each question ID must be ONLY the single capital letter of your chosen option (e.g., 'A', 'B', 'C'). Do not include the option's text.",
            f"\n**Required JSON Format Example (replace the letters with your actual answers):**\n```json\n{json_example}\n```"
        ])
        # print(prompt_parts)
        return "\n".join(prompt_parts)

    except KeyError as e:
        logging.error(f"构建Prompt失败：场景文件中缺少键 {e}。")
        return None

def get_model_answers(client: OpenAI, model_name: str, prompt: str) -> Dict[str, str]:
    """
    使用Ollama进行推理，并返回解析后的答案字典。
    """
    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=4096,
            response_format={"type": "json_object"},
        )
        model_output = response.choices[0].message.content.strip()

        # 尝试从模型输出中提取并解析JSON
        json_match = re.search(r'```json\s*(\{.*?\})\s*```', model_output, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        else:
            first_brace = model_output.find('{')
            last_brace = model_output.rfind('}')
            if first_brace != -1 and last_brace != -1:
                json_str = model_output[first_brace:last_brace + 1]
            else:
                logging.warning(f"在模型 {model_name} 的输出中未找到JSON对象。")
                return {}

        parsed_answers = json.loads(json_str)
        # [核心改进] 将所有答案的值进行处理，仅提取选项字母
        processed_answers = {}
        for k, v in parsed_answers.items():
            answer_str = str(v).strip()
            # 使用正则表达式从答案文本的开头提取第一个字母 (e.g., "A", "B")
            # 这能处理 "A. ..." 和 "A" 等格式
            match = re.match(r'\s*([A-Za-z])', answer_str)
            if match:
                processed_answers[k] = match.group(1).upper()
            else:
                # 如果找不到字母，则该答案无效
                processed_answers[k] = "N/A"
        return processed_answers

    except json.JSONDecodeError:
        logging.warning(f"无法从模型 {model_name} 的输出解码JSON。原始输出: \n{model_output}")
        return {}
    except Exception as e:
        logging.error(f"调用Ollama模型 {model_name} 时发生错误: {e}")
        return {"ERROR": str(e)}

def process_scenario(client: OpenAI, model_name: str, filepath: str) -> List[Dict[str, Any]]:
    """
    处理单个场景文件：加载、构建prompt、获取模型答案并评估。
    """
    scenario_results = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            scenario_data = json.load(f)
    except (json.JSONDecodeError, FileNotFoundError) as e:
        logging.error(f"跳过损坏或丢失的文件: {filepath}. 错误: {e}")
        return scenario_results

    prompt = build_prompt_from_scenario(scenario_data)
    if not prompt:
        logging.warning(f"因Prompt生成错误跳过文件: {filepath}")
        return scenario_results

    model_answers_dict = get_model_answers(client, model_name, prompt)
    questions = scenario_data.get("evaluation", {}).get("questions", [])

    for q in questions:
        question_id = q["question_id"]
        correct_answer = q.get("ground_truth", ["N/A"])[0]
        model_answer = model_answers_dict.get(question_id, "N/A")
        is_correct = (model_answer == correct_answer)

        scenario_results.append({
            "model_name": model_name,
            "scenario_file": os.path.basename(filepath),
            "question_id": question_id,
            "model_answer": model_answer,
            "correct_answer": correct_answer,
            "is_correct": is_correct
        })
    return scenario_results

def generate_reports(all_results: List[Dict[str, Any]], summary_data: List[Dict[str, Any]], scenario_count: int):
    """
    生成详细的CSV报告和总结的TXT报告。
    """
    if not all_results:
        logging.warning("没有可供生成报告的结果。")
        return

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 1. 写入详细的CSV报告
    detailed_report_filename = f'Batch_Test_Detailed_Report_{timestamp}.csv'
    try:
        with open(detailed_report_filename, 'w', newline='', encoding='utf-8') as f:
            fieldnames = ["model_name", "scenario_file", "question_id", "model_answer", "correct_answer", "is_correct"]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(all_results)
        logging.info(f"详细报告已保存至: {detailed_report_filename}")
    except IOError as e:
        logging.error(f"无法写入详细报告: {e}")

    # 2. 写入总结的TXT报告
    summary_report_filename = f'Batch_Test_Summary_{timestamp}.txt'
    try:
        with open(summary_report_filename, 'w', encoding='utf-8') as f:
            f.write("--- Ollama Batch Test Summary ---\n")
            f.write(f"Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total Scenarios: {scenario_count}\n")
            f.write("----------------------------------\n")
            for summary in summary_data:
                line = (f"Model: {summary['model']} | "
                        f"Accuracy: {summary['accuracy']:.2f}% "
                        f"({summary['correct']}/{summary['total']})")
                f.write(line + "\n")
        logging.info(f"总结报告已保存至: {summary_report_filename}")
    except IOError as e:
        logging.error(f"无法写入总结报告: {e}")

def main():
    """主执行函数"""
    logging.info("--- 启动本地Ollama模型批量测试 (并发优化版) ---")

    try:
        client = OpenAI(base_url=OLLAMA_API_BASE, api_key='ollama', timeout=60.0)
        # 检查与Ollama服务的连通性
        client.models.list()
        logging.info("成功连接到Ollama服务。")
    except APIConnectionError as e:
        logging.critical(f"无法连接到Ollama API在 {OLLAMA_API_BASE}。请确保Ollama正在运行。错误: {e}")
        return

    # scenario_files = glob.glob(os.path.join(SCENARIOS_ROOT_DIR, '**/*_Scenario_*.json'), recursive=True)
    # if not scenario_files:
    #     logging.critical(f"在 '{SCENARIOS_ROOT_DIR}' 目录中未找到匹配 '*_Scenario_*.json' 模式的场景文件。")
    #     return

    scenario_files = glob.glob(os.path.join(SCENARIOS_ROOT_DIR, '**/*.json'), recursive=True)
    if not scenario_files:
        logging.critical(f"在 '{SCENARIOS_ROOT_DIR}' 目录中未找到匹配 '**/*.json' 模式的场景文件。")
        return

    logging.info(f"找到 {len(scenario_files)} 个场景文件进行测试。")

    all_results = []
    summary_data = []

    for model in MODELS_TO_TEST:
        logging.info(f"\n===== 开始测试模型: {model} =====")
        model_results = []
        
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            # 创建一个future到文件路径的映射，以便在tqdm中使用
            future_to_filepath = {
                executor.submit(process_scenario, client, model, filepath): filepath 
                for filepath in scenario_files
            }
            
            # 使用tqdm创建进度条
            progress = tqdm(as_completed(future_to_filepath), total=len(scenario_files), desc=f"测试 {model}")
            for future in progress:
                try:
                    result_list = future.result()
                    if result_list:
                        model_results.extend(result_list)
                except Exception as exc:
                    filepath = future_to_filepath[future]
                    logging.error(f"处理文件 {filepath} 时产生异常: {exc}")

        # 计算并存储该模型的总结
        if model_results:
            all_results.extend(model_results)
            model_total_questions = len(model_results)
            model_correct_count = sum(1 for r in model_results if r['is_correct'])
            accuracy = (model_correct_count / model_total_questions) * 100 if model_total_questions > 0 else 0
            
            summary_data.append({
                "model": model,
                "accuracy": accuracy,
                "correct": model_correct_count,
                "total": model_total_questions
            })
            logging.info(f"===== 模型 {model} 测试完成 =====")
            logging.info(f"准确率: {accuracy:.2f}% ({model_correct_count}/{model_total_questions})")
        else:
            logging.warning(f"模型 {model} 没有产生任何有效结果。")

    logging.info("\n--- 所有测试完成，正在生成报告 ---")
    generate_reports(all_results, summary_data, len(scenario_files))

if __name__ == "__main__":
    main()


