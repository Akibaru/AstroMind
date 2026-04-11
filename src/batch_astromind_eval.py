import argparse
import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd
from openai import OpenAI
from tqdm import tqdm

# ==========================================
# 1. Configuration
# ==========================================
API_KEY = os.getenv("SILICONFLOW_API_KEY") or os.getenv("OPENAI_API_KEY")
BASE_URL = os.getenv("SILICONFLOW_BASE_URL", "https://api.siliconflow.cn/v1")
MODEL_NAME = os.getenv("ASTROMIND_JUDGE_MODEL", "deepseek-ai/DeepSeek-R1")
MAX_WORKERS = 4


def infer_task_family(row):
    """Use dataset-exported task labels first, then deterministic fallback rules."""
    task_family = str(row.get("task_family", "")).strip()
    if task_family in {"Intent", "Parameter", "Threat"}:
        return task_family

    question_id = str(row.get("question_id", ""))
    question_text = str(row.get("question_text", ""))
    question_type = str(row.get("question_type", ""))
    text = f"{question_id} {question_text}".lower()

    threat_markers = [
        "threat", "safety", "security", "risk", "adversary", "military",
        "attribution", "detection", "forensics", "asset", "hostile",
        "counterspace", "battle", "attack", "surveillance",
    ]
    parameter_markers = [
        "calculate", "estimate", "quantify", "delta-v", "delta v", "torque",
        "magnitude", "unit vector", "rate", "current draw", "mass", "ratio",
        "time constant", "drift", "frequency", "damping", "range error",
        "lift-to-drag", "l/d", "semi-major axis", "raan", "inclination",
        "velocity", "momentum", "power dissipation", "effective projected area",
    ]

    if any(marker in text for marker in threat_markers):
        return "Threat"
    if any(marker in text for marker in parameter_markers):
        return "Parameter"
    if question_type == "single_choice_with_reasoning":
        return "Intent"
    return "Intent"


# ==========================================
# 2. Judge-based evaluator
# ==========================================
class SemanticEvaluator:
    def __init__(self, api_key, base_url, model_name):
        if not api_key:
            raise ValueError(
                "Missing API key. Set SILICONFLOW_API_KEY (or OPENAI_API_KEY) before running evaluation."
            )
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model_name = model_name
        self.prompt_template = """
You are an expert Astrodynamics Evaluator for the AstroMind Benchmark.

[INPUT]
- Fixed Task Type: {task_type}
- Question Type: {question_type}
- Question: {question}
- Ground Truth Reference: {truth}
- Multiple-Choice Answer Key: {answer_key}
- Multiple-Choice Rationale: {reasoning_focus}
- Model Response: {model_ans}

[TASK]
1. Use the provided Fixed Task Type exactly. Do not re-classify the task.
2. If the task type is Parameter:
   - Extract the final predicted numeric value from the model response.
   - Extract the numeric target value from the ground-truth reference.
   - Ignore intermediate calculations.
   - Convert units if needed.
3. If the task type is Intent or Threat:
   - Judge whether the model response matches the answer key and/or semantic reference.
   - Prefer the explicit answer key for multiple-choice questions.
   - Use the reasoning rationale only as supporting context.
4. Rate the response on three rubric axes:
   - Logical Coherence (1-5)
   - Physical Soundness (1-5)
   - Reasoning Completeness (1-5)

[OUTPUT JSON FORMAT]
{{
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
        model_response_raw = str(row.get("model_response", "")).strip()
        if not model_response_raw:
            # Explicitly skip empty responses — do not score API/generation failures
            return None

        question = str(row.get("question_text", ""))[:2000]
        truth = str(row.get("expected_answer", ""))[:1000]
        answer_key = str(row.get("ground_truth", ""))[:500]
        reasoning_focus = str(row.get("reasoning_focus", ""))[:500]
        question_type = str(row.get("question_type", ""))[:100]
        model_answer = model_response_raw[:6000]  # raised from 1500; covers full reasoning chains
        task_type = infer_task_family(row)

        prompt = self.prompt_template.format(
            task_type=task_type,
            question_type=question_type,
            question=question,
            truth=truth,
            answer_key=answer_key,
            reasoning_focus=reasoning_focus,
            model_ans=model_answer,
        )

        max_retries = 3
        for _ in range(max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[{"role": "user", "content": prompt}],
                    response_format={"type": "json_object"},
                    temperature=0.0,
                )
                content = response.choices[0].message.content
                content = re.sub(r"```json\s*", "", content).replace("```", "")
                data = json.loads(content)
                return self._post_process_metrics(data, task_type)
            except Exception:
                time.sleep(2)
        return None

    @staticmethod
    def _post_process_metrics(llm_data, task_type):
        scores = llm_data.get("quality_scores", {})
        result = {
            "task_type": task_type,
            "acc": None,
            "re": None,
            "f1_proxy": None,
            "logical_coherence": scores.get("logical_coherence"),
            "physical_soundness": scores.get("physical_soundness"),
            "reasoning_completeness": scores.get("reasoning_completeness"),
            "rationale": llm_data.get("rationale", ""),
        }

        if task_type == "Parameter":
            pred = llm_data.get("extracted_pred_val")
            truth = llm_data.get("extracted_true_val")
            if pred is not None and truth is not None:
                try:
                    pred_f = float(pred)
                    truth_f = float(truth)
                    if truth_f != 0:
                        result["re"] = abs(pred_f - truth_f) / (abs(truth_f) + 1e-9)
                    else:
                        result["re"] = abs(pred_f)
                    if result["re"] > 10.0:
                        result["re"] = 10.0
                except Exception:
                    pass
        elif task_type in {"Intent", "Threat"}:
            is_correct = llm_data.get("intent_correct", False)
            if task_type == "Intent":
                result["acc"] = 1.0 if is_correct else 0.0
            else:
                result["f1_proxy"] = 1.0 if is_correct else 0.0

        return result

    @staticmethod
    def generate_report_string(df, model_filename):
        lines = []
        lines.append("=" * 50)
        lines.append(f"AstroMind Evaluation Report: {model_filename}")
        lines.append("=" * 50 + "\n")

        for task_type in ["Intent", "Parameter", "Threat"]:
            subset = df[df["task_type"] == task_type]
            count = len(subset)
            lines.append(f"[{task_type} Tasks] (N={count})")
            if count == 0:
                lines.append("  No items identified.\n")
                continue
            if task_type == "Intent":
                lines.append(f"  - Accuracy: {subset['acc'].mean():.2%}\n")
            elif task_type == "Parameter":
                lines.append(f"  - Median RE: {subset['re'].median():.4f}")
                lines.append(f"  - Mean RE:   {subset['re'].mean():.4f}\n")
            else:
                lines.append(f"  - Threat Accuracy: {subset['f1_proxy'].mean():.2f}\n")

        lines.append("[Reasoning Quality] (All Tasks)")
        cols = ["logical_coherence", "physical_soundness", "reasoning_completeness"]
        means = df[cols].mean().round(2)
        lines.append(means.to_string())
        return "\n".join(lines)


# ==========================================
# 3. Worker
# ==========================================
def process_single_model(json_path):
    file_name = os.path.basename(json_path)
    base_name = os.path.splitext(file_name)[0]
    dir_name = os.path.dirname(json_path)

    output_csv = os.path.join(dir_name, f"{base_name}_eval.csv")
    output_log = os.path.join(dir_name, f"{base_name}_report.txt")

    print(f"[Start] {file_name}...")

    try:
        with open(json_path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        items = raw.get("details", []) if isinstance(raw, dict) else raw

        evaluator = SemanticEvaluator(API_KEY, BASE_URL, MODEL_NAME)
        results = []
        skipped_empty = 0

        for item in tqdm(items, desc=f"Evaluating {file_name[:10]}...", leave=False):
            if not str(item.get("model_response", "")).strip():
                skipped_empty += 1
                continue
            metrics = evaluator.evaluate_item(item)
            if metrics:
                results.append({**item, **metrics})

        if skipped_empty:
            print(f"  [Warning] {skipped_empty}/{len(items)} items skipped — empty model_response (API/generation failures, not scored)")

        df = pd.DataFrame(results)
        df.to_csv(output_csv, index=False)

        report = evaluator.generate_report_string(df, file_name)
        # Prepend coverage note to report
        coverage_note = f"[Coverage] Scored {len(results)}/{len(items)} items; {skipped_empty} skipped (empty response).\n\n"
        report = coverage_note + report
        with open(output_log, "w", encoding="utf-8") as f:
            f.write(report)

        print(f"[Done] {file_name} -> saved csv & report.")
        return f"{file_name}: Success"
    except Exception as exc:
        print(f"[Error] {file_name}: {exc}")
        return f"{file_name}: Failed"


# ==========================================
# 4. Entry
# ==========================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Parallel AstroMind Batch Evaluator")
    parser.add_argument("--input", type=str, required=True, help="Folder containing JSONs OR single JSON file")
    parser.add_argument("--workers", type=int, default=MAX_WORKERS, help="Number of parallel threads")
    args = parser.parse_args()

    targets = []
    if os.path.isdir(args.input):
        for filename in os.listdir(args.input):
            if filename.endswith(".json"):
                targets.append(os.path.join(args.input, filename))
    elif os.path.isfile(args.input):
        targets.append(args.input)
    else:
        print("Invalid input path.")
        raise SystemExit(1)

    print(f"Found {len(targets)} files to evaluate. Parallelism={args.workers}")
    print("-" * 40)

    start_time = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        future_to_file = {executor.submit(process_single_model, path): path for path in targets}
        for future in as_completed(future_to_file):
            file_path = future_to_file[future]
            try:
                future.result()
            except Exception as exc:
                print(f"{file_path} generated an exception: {exc}")

    elapsed = time.time() - start_time
    print("-" * 40)
    print(f"All tasks completed in {elapsed:.1f} seconds.")
