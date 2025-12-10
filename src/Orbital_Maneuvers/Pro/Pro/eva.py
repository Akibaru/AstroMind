import os
import json
import requests
import argparse
import time
import re
from datetime import datetime

# --- 配置区域 ---
OLLAMA_API_URL = "http://localhost:11434/api/generate"

def clean_json_text(text):
    """
    尝试修复 JSON 中常见的 LaTeX 转义错误。
    改进版：增加负向回顾 (?<!\\)，防止破坏原本正确的双反斜杠 (\\)
    """
    # 正则逻辑详解：
    # (?<!\\)      负向回顾：确保当前匹配的 \ 前面没有另一个 \
    # \\           匹配一个字面量的反斜杠
    # ([^\\"/bfnrtu]) 捕获组1：匹配后面紧跟的字符（非标准转义字符）
    pattern = r'(?<!\\)\\([^\\"/bfnrtu])'
    
    # 替换为：两个反斜杠 (\\) + 捕获到的那个字符 (\1)
    fixed_text = re.sub(pattern, r'\\\\\1', text)
    return fixed_text

def robust_json_load(file_path):
    """
    健壮的 JSON 加载器，带有错误自动修复和详细报错功能
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        raw_content = f.read()

    try:
        # 第一次尝试：直接加载
        return json.loads(raw_content)
    except json.JSONDecodeError as e:
        # 如果失败，尝试自动修复
        print(f"   ⚠️  Standard JSON parse failed, attempting auto-fix for LaTeX escapes...")
        try:
            fixed_content = clean_json_text(raw_content)
            return json.loads(fixed_content)
        except json.JSONDecodeError as e2:
            # 如果还失败，打印详细错误位置帮助调试
            lines = fixed_content.splitlines()
            error_line_idx = e2.lineno - 1
            error_line = lines[error_line_idx] if error_line_idx < len(lines) else "Unknown Line"
            
            print(f"   ❌ FATAL JSON ERROR in {os.path.basename(file_path)}")
            print(f"      Line {e2.lineno}, Column {e2.colno}: {e2.msg}")
            print(f"      Context (After Auto-Fix Attempt):")
            print(f"      >> {error_line.strip()}")
            return None

def build_prompt(json_data, question_obj):
    """
    根据 AstroMind 的 JSON 结构构建 Prompt。
    """
    # 1. 提取场景背景
    scenario = json_data.get("scenario_definition", {})
    background = scenario.get("background_summary", "No background provided.")
    actors = scenario.get("actors", [])
    
    actor_text = "\n".join([f"- {a.get('name', 'Unknown')} ({a.get('actor_id', '?')}): {a.get('type', 'Unknown')} in {a.get('orbit_regime', 'Unknown')}" for a in actors])

    # 2. 提取观测数据
    obs_data = json_data.get("observation_data", {})
    obs_summary = obs_data.get("summary", "")
    obs_sequence = obs_data.get("sequence", [])
    
    obs_seq_text = ""
    for event in obs_sequence:
        timestamp = event.get('timestamp', 'Unknown Time')
        code = event.get('event_code', 'EVENT')
        desc = event.get('description', '')
        obs_seq_text += f"[{timestamp}] {code}: {desc}\n"
        if "parameters" in event:
            obs_seq_text += f"   Params: {event['parameters']}\n"

    # 3. 提取问题
    q_text = question_obj.get("question_text", "")
    choices = question_obj.get("choices", [])

    # 4. 组装最终 Prompt
    prompt = f"""
### INSTRUCTION
You are an expert in orbital mechanics and space domain awareness (SDA). 
Analyze the following scenario and answer the question provided.

### SCENARIO CONTEXT
{background}

### ACTORS
{actor_text}

### OBSERVATION DATA
Summary: {obs_summary}
Event Sequence:
{obs_seq_text}

### QUESTION
{q_text}
"""

    if choices:
        prompt += "\n### OPTIONS\n"
        for choice in choices:
            prompt += f"{choice}\n"
        prompt += "\nPlease select the correct option and provide your reasoning."
    else:
        prompt += "\nPlease provide a detailed analysis and calculation if necessary."

    return prompt

def query_ollama(model_name, prompt):
    """
    向本地 Ollama API 发送请求
    """
    payload = {
        "model": model_name,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1, 
            "num_ctx": 4096     
        }
    }

    try:
        response = requests.post(OLLAMA_API_URL, json=payload)
        response.raise_for_status()
        return response.json().get("response", "")
    except requests.exceptions.RequestException as e:
        print(f"Error communicating with Ollama: {e}")
        return None

def process_directory(root_dir, model_name):
    """
    递归遍历目录，处理所有 benchmark json 文件
    """
    print(f"🚀 Starting evaluation using model: {model_name}")
    print(f"📂 Scanning directory: {root_dir}")

    count = 0
    
    for dirpath, dirnames, filenames in os.walk(root_dir):
        for filename in filenames:
            if filename.endswith(".json") and not filename.endswith("_result.json"):
                file_path = os.path.join(dirpath, filename)
                result_filename = f"{os.path.splitext(filename)[0]}_{model_name.replace(':','-')}_result.json"
                result_path = os.path.join(dirpath, result_filename)

                if os.path.exists(result_path):
                    print(f"⏩ Skipping {filename} (Result already exists)")
                    continue

                print(f"🔍 Processing: {filename}...")
                
                # 使用 Robust Loader
                data = robust_json_load(file_path)
                
                # 如果加载失败（data 为 None），则跳过此文件
                if data is None:
                    continue

                try:
                    evaluation_results = {
                        "original_file": filename,
                        "model": model_name,
                        "timestamp": datetime.now().isoformat(),
                        "model_responses": []
                    }

                    questions = data.get("evaluation", {}).get("questions", [])
                    if not questions:
                        print(f"⚠️  No questions found in {filename}")
                        continue

                    for q in questions:
                        prompt = build_prompt(data, q)
                        print(f"   waiting for LLM response on QID: {q.get('question_id', 'Unknown')}...")
                        
                        start_time = time.time()
                        response_text = query_ollama(model_name, prompt)
                        duration = time.time() - start_time
                        
                        if response_text is None:
                            response_text = "ERROR: LLM Request Failed"

                        evaluation_results["model_responses"].append({
                            "question_id": q.get("question_id"),
                            "prompt_used": prompt,
                            "model_output": response_text,
                            "inference_time_seconds": round(duration, 2)
                        })

                    with open(result_path, 'w', encoding='utf-8') as outfile:
                        json.dump(evaluation_results, outfile, indent=2, ensure_ascii=False)
                    
                    print(f"✅ Saved results to: {result_filename}")
                    count += 1

                except Exception as e:
                    print(f"❌ Error processing logic for {filename}: {str(e)}")

    print(f"\n🎉 Evaluation complete! Processed {count} files.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run AstroMind Benchmark on local Ollama files")
    parser.add_argument("--dir", type=str, default=".", help="Root directory to scan for JSON files")
    parser.add_argument("--model", type=str, default="llama3.1:8b", help="Ollama model name")
    
    args = parser.parse_args()
    
    # 简单的存活检查
    try:
        requests.get(OLLAMA_API_URL.replace("/api/generate", ""))
    except:
        print("❌ Error: Ollama is not running. Please start it with 'ollama serve'")
        exit(1)

    process_directory(args.dir, args.model)