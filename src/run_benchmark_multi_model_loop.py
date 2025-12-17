import os
import json
import requests
import time
from tqdm import tqdm

# --- 核心配置区域 ---
# 在这里填入你想测试的所有模型列表
TARGET_MODELS = [
    "llama3:8b",
    "qwen3:8b",
    # "qwen3:32b",
    "deepseek-r1:8b",
    # "mistral:7b",
    # "gpt-oss:20b",
    # 第二批
    # "gemma3:4b",
    # "gemma3:27b",
    # "qwq:32b"
]

TARGET_DIR_KEYWORD = "Pro"           # 目标文件夹关键词
OLLAMA_API_URL = "http://localhost:11434/api/chat"

# --- 新增：AstroMind 推理环模板 (英文版) ---
ASTROMIND_REASONING_LOOP = """
### 5. REASONING INSTRUCTION: THE ASTROMIND LOOP
You are an expert in Astrodynamics. To solve the problem below, you must strictly follow the **AstroMind Reasoning Loop** architecture. Do not jump to the answer.

**Phase 1: Condition Parsing**
* **Extract:** List explicit physical quantities (COE, State Vectors) and implicit constraints (FOV, fuel, J2 perturbation).
* **Formalize:** Convert inputs to standard units (km, s, rad, kg).
* **Check:** Watch for "Attention Slippage" (missing constraints).

**Phase 2: Strategy Planning**
* **Plan:** Choose the correct physical laws (e.g., Kepler's 3rd Law, Vis-viva Equation, Hohmann Transfer).
* **Explain:** Briefly justify why this formula applies to this specific orbit type.

**Phase 3: Step-wise Execution**
* **Execute:** Decompose calculation into atomic steps.
* **Verify:** For each step, perform a **Dimensionality/Unit Check** to ensure physics makes sense.

**Phase 4: Reflection and Refinement (Core Mechanism)**
* **Physical Plausibility:** Is the result physically possible? (e.g., Is the Delta-V too high for chemical propulsion? Does the perigee intersect Earth?).
* **Backtracking:** If a physical contradiction is found, go back to Phase 2 and revise your intent assumption (e.g., change from "Hohmann" to "Phasing Maneuver").

**Final Output Format:**
After the loop, provide your final answer in this format:
【Inferred Conclusion】: [Intent/Parameter/Choice]
【Confidence Level】: [High/Medium/Low]
【Physical Rationale】: [Why is this the only physically reasonable outcome?]
"""
# --------------------

def construct_prompt(data, question):
    """构建 Prompt (集成 AstroMind 推理环)"""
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

{ASTROMIND_REASONING_LOOP}

---

### 6. CURRENT MISSION
Based on the data and the reasoning architecture above, answer the following question:

**Question:** {q_text}
"""
    return prompt

def call_ollama_api(prompt, model_name):
    """调用 Ollama API"""
    payload = {
        "model": model_name,
        "messages": [
            {"role": "system", "content": "You are a Principal Space Domain Awareness Analyst. You strictly follow the AstroMind Reasoning Loop architecture to solve problems with rigorous physics verification."},
            {"role": "user", "content": prompt}
        ],
        "stream": False,
        "options": {"temperature": 0.2, "num_ctx": 8192} 
    }
    try:
        response = requests.post(OLLAMA_API_URL, json=payload, timeout=300)
        response.raise_for_status()
        return response.json().get("message", {}).get("content", "")
    except Exception as e:
        return None

def process_file(file_path, category_name, model_name):
    """处理单个文件"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"❌ Error reading {file_path}: {e}")
        return

    # [修改点]：文件名结尾增加 _loop
    output_filename = file_path.replace(".json", f"_{model_name.replace(':','-')}_result_loop.json")
    
    # 断点续传检查（会检查带loop的文件是否存在）
    if os.path.exists(output_filename):
        return

    questions = data.get("evaluation", {}).get("questions", [])
    results = []
    
    for q in questions:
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

    output_data = {"original_metadata": data.get("metadata", {}), "results": results}
    with open(output_filename, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"🚀 Starting Multi-Model Benchmark (AstroMind Loop Edition) in: {base_dir}")
    print(f"🤖 Models to test: {TARGET_MODELS}")
    
    all_tasks = []
    for root, dirs, files in os.walk(base_dir):
        path_parts = root.split(os.sep)
        if TARGET_DIR_KEYWORD in path_parts:
            try:
                pro_index = path_parts.index(TARGET_DIR_KEYWORD)
                cat_name = path_parts[pro_index - 1] if pro_index > 0 else "Root"
            except: cat_name = "Unknown"
            
            for file in files:
                # 排除已有的结果文件（包括普通的 result 和 loop result）
                if file.endswith(".json") and "_result" not in file:
                    all_tasks.append((os.path.join(root, file), cat_name))

    if not all_tasks:
        print("⚠️ No tasks found.")
        return

    print(f"📂 Found {len(all_tasks)} scenario files.")

    for model in TARGET_MODELS:
        print(f"\n==========================================")
        print(f"🔵 Switching to Model: {model}")
        print(f"==========================================")
        
        try:
            requests.post(OLLAMA_API_URL, json={"model": model, "messages": []}, timeout=5)
            print(f"   Model {model} loaded/ready.")
        except:
            print(f"   ⚠️ Warning: Could not pre-load {model}. Ensure you have pulled it.")
        
        pbar = tqdm(all_tasks, desc=f"Testing {model}", unit="file")
        
        success_count = 0
        for file_path, cat_name in pbar:
            pbar.set_postfix_str(f"{cat_name}/{os.path.basename(file_path)}")
            process_file(file_path, cat_name, model)
            success_count += 1
            
        print(f"✅ {model} finished processing {success_count} files.")

    print("\n🎉 All models completed!")

if __name__ == "__main__":
    main()