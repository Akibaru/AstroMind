import os
import json
import requests
import time
from tqdm import tqdm

# --- 核心配置区域 ---
# 在这里填入你想测试的所有模型列表
TARGET_MODELS = [
    # "llama3:8b",
    # "qwen3:8b",
    # "qwen3:32b",
    # "deepseek-r1:8b",
    # "mistral:7b",
    # "gpt-oss:20b",
    # 第二批
    "gemma3:4b",
    "gemma3:27b",
    "qwq:32b"
]

TARGET_DIR_KEYWORD = "Pro"           # 目标文件夹关键词
OLLAMA_API_URL = "http://localhost:11434/api/chat"
# --------------------

def construct_prompt(data, question):
    """构建 Prompt (同前)"""
    scen_def = data.get("scenario_definition", {})
    background = scen_def.get("background_summary", "No background provided.")
    intel_context = scen_def.get("intelligence_context", "") or data.get("intelligence_context", "")
    
    actors_info = ""
    for actor in scen_def.get("actors", []):
        actor_str = ", ".join([f"{k}: {v}" for k, v in actor.items()])
        actors_info += f"- {actor_str}\n"
    if actors_info: actors_info = "Detected Actors:\n" + actors_info

    obs_data = data.get("observation_data", {})
    obs_summary = obs_data.get("summary", "")
    
    seq_text = ""
    for event in obs_data.get("sequence", []):
        ts = event.get('timestamp', 'Unknown')
        code = event.get('event_code', 'Unknown')
        seq_text += f"- [T={ts}] {code}\n"
        for k, v in event.get('parameters', {}).items():
            seq_text += f"    * {k}: {v}\n"

    q_text = question.get("question_text", "")
    q_type = question.get("type", "")
    
    prompt = f"""### 1. SCENARIO BACKGROUND
{background}

"""
    if actors_info: prompt += f"### 2. ACTOR PROFILES\n{actors_info}\n"
    if intel_context: prompt += f"### 3. INTELLIGENCE REPORTS\n{intel_context}\n\n"

    prompt += f"""### 4. OBSERVATIONAL DATA
**Summary:**
{obs_summary}

**Event Sequence:**
{seq_text}

---

### 5. YOUR MISSION
You are a Principal Space Domain Awareness Analyst. Based strictly on the physics, orbital mechanics, and intelligence provided above, answer the following question.

**Question:** {q_text}
"""
    if "choice" in q_type:
        prompt += "\n**Format:** Please select the correct option and provide a step-by-step deductive reasoning chain to justify your choice."
    else:
        prompt += "\n**Format:** Please provide a detailed quantitative analysis (including rough calculations where necessary) and a definitive qualitative conclusion."
    return prompt

def call_ollama_api(prompt, model_name):
    """调用 Ollama API"""
    payload = {
        "model": model_name,
        "messages": [
            {"role": "system", "content": "You are an expert in astrodynamics. Be rigorous with physics and math."},
            {"role": "user", "content": prompt}
        ],
        "stream": False,
        "options": {"temperature": 0.2, "num_ctx": 4096}
    }
    try:
        response = requests.post(OLLAMA_API_URL, json=payload, timeout=300)
        response.raise_for_status()
        return response.json().get("message", {}).get("content", "")
    except Exception as e:
        # print(f"\n❌ API Fail ({model_name}): {e}") # 保持静默，只在日志记录
        return None

def process_file(file_path, category_name, model_name):
    """处理单个文件"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"❌ Error reading {file_path}: {e}")
        return

    # 生成目标输出文件名
    output_filename = file_path.replace(".json", f"_{model_name.replace(':','-')}_result.json")
    
    # [关键优化] 如果结果文件已存在，直接跳过，实现断点续传
    if os.path.exists(output_filename):
        # print(f"⏩ Skipping {os.path.basename(file_path)} (Result exists for {model_name})")
        return

    questions = data.get("evaluation", {}).get("questions", [])
    results = []
    file_basename = os.path.basename(file_path)

    # 这里的 tqdm 用于显示单文件的进度，设为 False 可以减少刷屏，或者保留
    for q in questions: # 去掉了内部 tqdm，防止多层进度条混乱
        prompt = construct_prompt(data, q)
        
        start_time = time.time()
        model_answer = call_ollama_api(prompt, model_name)
        end_time = time.time()
        
        if model_answer:
            results.append({
                "question_id": q.get("question_id"),
                "prompt_used": prompt,
                "model_name": model_name,
                "model_response": model_answer,
                "inference_time_seconds": round(end_time - start_time, 2)
            })
        else:
            results.append({"question_id": q.get("question_id"), "error": "API Failed"})

    # 保存结果
    output_data = {"original_metadata": data.get("metadata", {}), "results": results}
    with open(output_filename, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    
    # 简单的进度反馈
    # print(f"✅ [{model_name}] Saved: {os.path.basename(output_filename)}")

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"🚀 Starting Multi-Model Benchmark in: {base_dir}")
    print(f"🤖 Models to test: {TARGET_MODELS}")
    
    # 1. 扫描所有待测文件
    all_tasks = []
    for root, dirs, files in os.walk(base_dir):
        path_parts = root.split(os.sep)
        if TARGET_DIR_KEYWORD in path_parts:
            # 提取分类名
            try:
                pro_index = path_parts.index(TARGET_DIR_KEYWORD)
                cat_name = path_parts[pro_index - 1] if pro_index > 0 else "Root"
            except: cat_name = "Unknown"
            
            for file in files:
                if file.endswith(".json") and "_result" not in file:
                    all_tasks.append((os.path.join(root, file), cat_name))

    if not all_tasks:
        print("⚠️ No tasks found.")
        return

    print(f"📂 Found {len(all_tasks)} scenario files.")

    # 2. 外层循环：模型 (减少显存切换)
    for model in TARGET_MODELS:
        print(f"\n==========================================")
        print(f"🔵 Switching to Model: {model}")
        print(f"==========================================")
        
        # 预热/检查模型是否存在
        try:
            # 发一个空请求触发 Ollama 加载模型
            requests.post(OLLAMA_API_URL, json={"model": model, "messages": []}, timeout=5)
            print(f"   Model {model} loaded/ready.")
        except:
            print(f"   ⚠️ Warning: Could not pre-load {model}. Ensure you have pulled it.")
        
        # 3. 内层循环：文件
        # 使用 tqdm 显示该模型在所有文件上的总进度
        pbar = tqdm(all_tasks, desc=f"Testing {model}", unit="file")
        
        success_count = 0
        for file_path, cat_name in pbar:
            # 更新进度条后缀，显示当前正在跑哪个文件
            pbar.set_postfix_str(f"{cat_name}/{os.path.basename(file_path)}")
            
            process_file(file_path, cat_name, model)
            success_count += 1
            
        print(f"✅ {model} finished processing {success_count} files.")

    print("\n🎉 All models completed!")

if __name__ == "__main__":
    main()