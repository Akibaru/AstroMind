import json
import re
import os
import argparse
import time
import pandas as pd
from openai import OpenAI
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed

# ==========================================
# 1. 配置区域
# ==========================================
API_KEY = "sk-zsvhsddrzydcgkbuvzvxrpiwshiadqmfpqyhfyxqotcibcqu"  # 替换您的 Key
BASE_URL = "https://api.siliconflow.cn/v1"
MODEL_NAME = "deepseek-ai/DeepSeek-R1"

# 并发数控制 (建议 2-5，过高可能触发 API Rate Limit 报错)
MAX_WORKERS = 4 

# ==========================================
# 2. 核心评估类 (逻辑微调版)
# ==========================================
class SemanticEvaluator:
    def __init__(self, api_key, base_url, model_name):
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model_name = model_name
        self.prompt_template = """
        You are an expert Astrodynamics Evaluator for the AstroMind Benchmark.
        
        [INPUT]
        - Question: {question}
        - Ground Truth: {truth}
        - Model Response: {model_ans}

        [TASK]
        1. **Classify**: Determine the task type based on the Question and Truth.
           - "Parameter": Involves calculating physical values (Delta-V, Mass, Time, etc.).
           - "Intent": Involves multiple-choice, classification, or explaining 'Why'.
           - "Threat": Involves assessing risk levels (Low/Medium/High).
        
        2. **Extract/Evaluate (Hard Metrics)**:
           - If "Parameter": Extract the numerical values for the *final conclusion*. 
             (Ignore intermediate steps. Convert units to match if necessary).
           - If "Intent": Judge if the Model Response semantically matches the Ground Truth (True/False).
           - If "Threat": Judge if the risk level matches (True/False).

        3. **Rate Quality (Soft Metrics 1-5)**:
           - Logical Coherence, Physical Soundness, Reasoning Completeness.

        [OUTPUT JSON FORMAT]
        {{
            "task_type": "Parameter" | "Intent" | "Threat",
            "extracted_pred_val": (float or null),
            "extracted_true_val": (float or null),
            "intent_correct": (bool or null),
            "quality_scores": {{
                "logical_coherence": (1-5),
                "physical_soundness": (1-5),
                "reasoning_completeness": (1-5)
            }},
            "rationale": "Brief reason for scores"
        }}
        """

    def evaluate_item(self, row):
        q = str(row.get('question_text', ''))[:1000]
        gt = str(row.get('expected_answer', ''))[:500]
        ans = str(row.get('model_response', ''))[:1500]
        
        prompt = self.prompt_template.format(question=q, truth=gt, model_ans=ans)

        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[{"role": "user", "content": prompt}],
                    response_format={"type": "json_object"},
                    temperature=0.0
                )
                content = response.choices[0].message.content
                content = re.sub(r'```json\s*', '', content).replace('```', '')
                data = json.loads(content)
                return self._post_process_metrics(data)
            except Exception as e:
                time.sleep(2) # 遇到错误稍微多歇一会
        return None

    def _post_process_metrics(self, llm_data):
        result = {
            "task_type": llm_data.get("task_type", "Intent"),
            "acc": None, "re": None, "f1_proxy": None,
            "logical_coherence": llm_data["quality_scores"].get("logical_coherence"),
            "physical_soundness": llm_data["quality_scores"].get("physical_soundness"),
            "reasoning_completeness": llm_data["quality_scores"].get("reasoning_completeness"),
            "rationale": llm_data.get("rationale", "")
        }
        if result["task_type"] == "Parameter":
            p = llm_data.get("extracted_pred_val")
            t = llm_data.get("extracted_true_val")
            if p is not None and t is not None:
                try:
                    result['re'] = abs(float(p) - float(t)) / (abs(float(t)) + 1e-9) if float(t) != 0 else abs(float(p))
                    if result['re'] > 10.0: result['re'] = 10.0
                except: pass
        elif result["task_type"] in ["Intent", "Threat"]:
            is_correct = llm_data.get("intent_correct", False)
            if result["task_type"] == "Intent": result['acc'] = 1.0 if is_correct else 0.0
            else: result['f1_proxy'] = 1.0 if is_correct else 0.0
        return result

    def generate_report_string(self, df, model_filename):
        """生成字符串格式的报告，用于保存到文件"""
        lines = []
        lines.append("="*50)
        lines.append(f"🛸 AstroMind Evaluation Report: {model_filename}")
        lines.append("="*50 + "\n")
        
        for task_type in ["Intent", "Parameter", "Threat"]:
            subset = df[df['task_type'] == task_type]
            count = len(subset)
            lines.append(f"[{task_type} Tasks] (N={count})")
            if count == 0:
                lines.append("  No items identified.\n")
                continue
            if task_type == "Intent":
                lines.append(f"  • Accuracy: {subset['acc'].mean():.2%}\n")
            elif task_type == "Parameter":
                lines.append(f"  • Median RE: {subset['re'].median():.4f}")
                lines.append(f"  • Mean RE:   {subset['re'].mean():.4f}\n")
            elif task_type == "Threat":
                lines.append(f"  • F1 Proxy:  {subset['f1_proxy'].mean():.2f}\n")

        lines.append("[Reasoning Quality] (All Tasks)")
        cols = ['logical_coherence', 'physical_soundness', 'reasoning_completeness']
        means = df[cols].mean().round(2)
        lines.append(means.to_string())
        
        return "\n".join(lines)

# ==========================================
# 3. 任务调度逻辑 (Worker)
# ==========================================
def process_single_model(json_path):
    """单个模型处理函数，将在线程中运行"""
    file_name = os.path.basename(json_path)
    base_name = os.path.splitext(file_name)[0]
    dir_name = os.path.dirname(json_path)
    
    # 自动生成输出文件名
    output_csv = os.path.join(dir_name, f"{base_name}_eval.csv")
    output_log = os.path.join(dir_name, f"{base_name}_report.txt")
    
    print(f"🚀 [Start] {file_name}...")
    
    try:
        # 加载数据
        with open(json_path, 'r', encoding='utf-8') as f:
            raw = json.load(f)
        items = raw.get('details', []) if isinstance(raw, dict) else raw
        
        # 初始化评测器 (每个线程独立的 Client 实例)
        evaluator = SemanticEvaluator(API_KEY, BASE_URL, MODEL_NAME)
        
        results = []
        # 使用 tqdm 显示单个文件的进度 (position参数避免多进度条冲突)
        for item in tqdm(items, desc=f"Evaluating {file_name[:10]}...", leave=False):
            metrics = evaluator.evaluate_item(item)
            if metrics:
                results.append({**item, **metrics})
        
        df = pd.DataFrame(results)
        
        # 1. 保存 CSV
        df.to_csv(output_csv, index=False)
        
        # 2. 生成并保存 报告文本
        report_str = evaluator.generate_report_string(df, file_name)
        with open(output_log, 'w', encoding='utf-8') as f:
            f.write(report_str)
            
        print(f"✅ [Done] {file_name} -> Saved csv & report.")
        return f"{file_name}: Success"
        
    except Exception as e:
        print(f"❌ [Error] {file_name}: {str(e)}")
        return f"{file_name}: Failed"

# ==========================================
# 4. 主程序入口
# ==========================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Parallel AstroMind Batch Evaluator")
    parser.add_argument("--input", type=str, required=True, help="Folder containing JSONs OR single JSON file")
    parser.add_argument("--workers", type=int, default=MAX_WORKERS, help="Number of parallel threads")
    args = parser.parse_args()

    # 1. 扫描文件
    targets = []
    if os.path.isdir(args.input):
        for f in os.listdir(args.input):
            if f.endswith(".json"):
                targets.append(os.path.join(args.input, f))
    elif os.path.isfile(args.input):
        targets.append(args.input)
    else:
        print("Invalid input path.")
        exit(1)

    print(f"Found {len(targets)} files to evaluate. Parallelism={args.workers}")
    print("-" * 40)

    # 2. 并行执行
    start_time = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        # 提交任务
        future_to_file = {executor.submit(process_single_model, f): f for f in targets}
        
        for future in as_completed(future_to_file):
            file_p = future_to_file[future]
            try:
                future.result()
            except Exception as exc:
                print(f"{file_p} generated an exception: {exc}")

    elapsed = time.time() - start_time
    print("-" * 40)
    print(f"🎉 All tasks completed in {elapsed:.1f} seconds.")