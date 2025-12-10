import os
import json
import requests
import time
from tqdm import tqdm

# --- 配置区域 ---
TARGET_MODEL = "llama3:8b"           # 你的模型名称
TARGET_DIR_KEYWORD = "Pro"           # 只要路径里包含这个词，就处理
OLLAMA_API_URL = "http://localhost:11434/api/chat"
# ----------------

def construct_prompt(data, question):
    """
    根据 AstroMind JSON 结构构建 Prompt (包含 Intelligence Context 和 Actors)
    """
    scen_def = data.get("scenario_definition", {})
    background = scen_def.get("background_summary", "No background provided.")
    
    # 提取情报上下文 (你的数据可能没有，但代码留着防万一)
    intel_context = scen_def.get("intelligence_context", "")
    if not intel_context:
        intel_context = data.get("intelligence_context", "")
        
    # 提取行为体列表
    actors_info = ""
    actors = scen_def.get("actors", [])
    if actors:
        actors_info = "Detected Actors:\n"
        for actor in actors:
            actor_str = ", ".join([f"{k}: {v}" for k, v in actor.items()])
            actors_info += f"- {actor_str}\n"

    obs_data = data.get("observation_data", {})
    obs_summary = obs_data.get("summary", "")
    obs_sequence = obs_data.get("sequence", [])
    
    seq_text = ""
    for event in obs_sequence:
        ts = event.get('timestamp', 'Unknown Time')
        code = event.get('event_code', 'Unknown Event')
        seq_text += f"- [T={ts}] EVENT: {code}\n"
        params = event.get('parameters', {})
        for k, v in params.items():
            seq_text += f"    * {k}: {v}\n"

    q_text = question.get("question_text", "")
    q_type = question.get("type", "")
    
    prompt = f"""
### 1. SCENARIO BACKGROUND
{background}

"""
    if actors_info:
        prompt += f"### 2. ACTOR PROFILES\n{actors_info}\n"

    if intel_context:
        prompt += f"### 3. INTELLIGENCE REPORTS\n{intel_context}\n\n"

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
    payload = {
        "model": model_name,
        "messages": [
            {"role": "system", "content": "You are an expert in astrodynamics, spacecraft subsystems, and space situational awareness (SDA). You are rigorous with physics and math."},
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
        print(f"\n❌ API Fail: {e}")
        return None

def process_file(file_path, category_name):
    """读取单个 JSON 文件并推理"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"❌ Error reading {file_path}: {e}")
        return

    # 跳过已生成的结果文件
    if "model_evaluation_results" in data or "_result" in file_path:
        return

    questions = data.get("evaluation", {}).get("questions", [])
    results = []
    
    file_name = os.path.basename(file_path)
    # 进度条显示分类名，让你知道在跑哪个数据集
    desc_str = f"[{category_name}] {file_name}"

    for q in tqdm(questions, desc=desc_str, leave=False):
        prompt = construct_prompt(data, q)
        
        start_time = time.time()
        model_answer = call_ollama_api(prompt, TARGET_MODEL)
        end_time = time.time()
        
        if model_answer:
            results.append({
                "question_id": q.get("question_id"),
                "prompt_used": prompt,
                "model_name": TARGET_MODEL,
                "model_response": model_answer,
                "inference_time_seconds": round(end_time - start_time, 2)
            })
        else:
            results.append({"question_id": q.get("question_id"), "error": "API Failed"})

    # 保存结果
    output_path = file_path.replace(".json", f"_{TARGET_MODEL.replace(':','-')}_result.json")
    output_data = {"original_metadata": data.get("metadata", {}), "results": results}
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    
    # 打印简短日志
    print(f"✅ [{category_name}] Saved: {os.path.basename(output_path)}")

def main():
    # 获取脚本所在的绝对路径
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    print(f"🚀 Starting Benchmark in: {base_dir}")
    print(f"📡 API: {OLLAMA_API_URL} | Model: {TARGET_MODEL}")
    
    try:
        requests.get(OLLAMA_API_URL.replace("/api/chat", ""), timeout=2)
    except:
        print("⚠️  Error: Ollama is NOT running. Please run 'ollama serve'.")
        return

    files_found = 0
    
    # --- 修改后的核心遍历逻辑 ---
    for root, dirs, files in os.walk(base_dir):
        # 获取当前路径的各个部分 (例如 ['src', 'Structural Deployments', 'Pro', 'Structure_ComponentDeployment_Dataset'])
        path_parts = root.split(os.sep)
        
        # 只要路径里包含 "Pro"，我们就进去找文件
        if TARGET_DIR_KEYWORD in path_parts:
            
            # 尝试提取分类名 (Pro 的上一级) 用于显示
            try:
                pro_index = path_parts.index(TARGET_DIR_KEYWORD)
                # 如果 Pro 是第一个，那就没上一级
                if pro_index > 0:
                    category_name = path_parts[pro_index - 1]
                else:
                    category_name = "Root"
            except ValueError:
                category_name = "Unknown"

            for file in files:
                if file.endswith(".json") and "_result" not in file:
                    files_found += 1
                    file_path = os.path.join(root, file)
                    process_file(file_path, category_name)

    if files_found == 0:
        print("⚠️ No valid JSON files found. Make sure you have 'Pro' folders with JSONs.")
    else:
        print(f"\n🎉 All done! Processed {files_found} files.")

if __name__ == "__main__":
    main()