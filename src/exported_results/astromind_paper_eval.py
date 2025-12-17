import json
import re
import numpy as np
import pandas as pd
from openai import OpenAI
from tqdm import tqdm
import time

# ==========================================
# 1. 配置区域
# ==========================================
API_KEY = "sk-zsvhsddrzydcgkbuvzvxrpiwshiadqmfpqyhfyxqotcibcqu" # 您的 SiliconFlow Key
BASE_URL = "https://api.siliconflow.cn/v1"
MODEL_NAME = "deepseek-ai/DeepSeek-R1"

# INPUT_FILE = "export_deepseek-r1-8b.json"
# INPUT_FILE = "export_gpt-oss-20b.json"
# INPUT_FILE = "export_llama3-8b.json"
# INPUT_FILE = "export_mistral-7b.json"
INPUT_FILE = "export_qwen3-8b.json"
OUTPUT_CSV = "astromind_semantic_eval_results.csv"

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

# ==========================================
# 2. 语义评估器 (Semantic Evaluator)
# ==========================================
class SemanticEvaluator:
    def __init__(self):
        # 这是一个“全能型”提示词，让 LLM 做分类、提取和评分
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
            "extracted_pred_val": (float or null),  // Only for Parameter
            "extracted_true_val": (float or null),  // Only for Parameter
            "intent_correct": (bool or null),       // Only for Intent/Threat
            "quality_scores": {{
                "logical_coherence": (1-5),
                "physical_soundness": (1-5),
                "reasoning_completeness": (1-5)
            }},
            "rationale": "Brief reason for scores"
        }}
        """

    def evaluate_item(self, row):
        """调用 LLM 进行全语义解析"""
        # 构造 Prompt
        q = str(row.get('question_text', ''))[:1000]
        gt = str(row.get('expected_answer', ''))[:500]
        ans = str(row.get('model_response', ''))[:1500]
        
        prompt = self.prompt_template.format(question=q, truth=gt, model_ans=ans)

        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = client.chat.completions.create(
                    model=MODEL_NAME,
                    messages=[{"role": "user", "content": prompt}],
                    response_format={"type": "json_object"},
                    temperature=0.0 # 零温度以保证提取稳定
                )
                
                content = response.choices[0].message.content
                # 清洗可能的 Markdown 标记
                content = re.sub(r'```json\s*', '', content).replace('```', '')
                
                data = json.loads(content)
                return self._post_process_metrics(data)
                
            except Exception as e:
                if attempt == max_retries - 1:
                    print(f"Failed item {row.get('question_id')}: {e}")
                    return None
                time.sleep(1)
        return None

    def _post_process_metrics(self, llm_data):
        """Python 负责最后的数值计算 (确保 RE 精确)"""
        result = {
            "task_type": llm_data.get("task_type", "Intent"),
            "acc": None,
            "re": None,
            "f1_proxy": None,
            "logical_coherence": llm_data["quality_scores"].get("logical_coherence"),
            "physical_soundness": llm_data["quality_scores"].get("physical_soundness"),
            "reasoning_completeness": llm_data["quality_scores"].get("reasoning_completeness"),
            "rationale": llm_data.get("rationale", "")
        }

        # 1. 如果是参数估计，用 Python 算 RE
        if result["task_type"] == "Parameter":
            p_val = llm_data.get("extracted_pred_val")
            t_val = llm_data.get("extracted_true_val")
            
            # 只有当两个数都成功提取时才计算
            if p_val is not None and t_val is not None:
                try:
                    if float(t_val) != 0:
                        result['re'] = abs(float(p_val) - float(t_val)) / abs(float(t_val))
                    else:
                        result['re'] = abs(float(p_val) - float(t_val))
                    
                    # 限制最大误差显示，防止极大值破坏平均数
                    if result['re'] > 10.0: result['re'] = 10.0
                except:
                    pass

        # 2. 如果是意图/威胁，直接用 LLM 的判断
        elif result["task_type"] in ["Intent", "Threat"]:
            is_correct = llm_data.get("intent_correct", False)
            if result["task_type"] == "Intent":
                result['acc'] = 1.0 if is_correct else 0.0
            else:
                result['f1_proxy'] = 1.0 if is_correct else 0.0

        return result

    def process_file(self, filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
        
        items = raw_data.get('details', [])
        print(f"Starting Semantic Evaluation for {len(items)} items...")
        
        results = []
        for item in tqdm(items):
            metrics = self.evaluate_item(item)
            if metrics:
                combined = {**item, **metrics}
                results.append(combined)
        
        return pd.DataFrame(results)

    def generate_report(self, df):
        print("\n" + "="*50)
        print("🛸 AstroMind Semantic Evaluation Report")
        print("="*50)
        
        # 按 LLM 识别出的任务类型统计
        for task_type in ["Intent", "Parameter", "Threat"]:
            subset = df[df['task_type'] == task_type]
            count = len(subset)
            print(f"\n[{task_type} Tasks] (N={count})")
            
            if count == 0:
                print("  No items identified for this category.")
                continue

            if task_type == "Intent":
                print(f"  • Accuracy: {subset['acc'].mean():.2%}")
            elif task_type == "Parameter":
                print(f"  • Median Relative Error (RE): {subset['re'].median():.4f}")
                print(f"  • Mean Relative Error (RE):   {subset['re'].mean():.4f}")
            elif task_type == "Threat":
                print(f"  • F1 Score (Proxy): {subset['f1_proxy'].mean():.2f}")

        print("\n[Reasoning Quality] (All Tasks)")
        cols = ['logical_coherence', 'physical_soundness', 'reasoning_completeness']
        print(df[cols].mean().round(2))

if __name__ == "__main__":
    evaluator = SemanticEvaluator()
    df = evaluator.process_file(INPUT_FILE)
    evaluator.generate_report(df)
    df.to_csv(OUTPUT_CSV, index=False)
    print(f"\nSaved to {OUTPUT_CSV}")