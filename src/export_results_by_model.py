import os
import json
import re
from collections import defaultdict

TARGET_ROOT = "."
OUTPUT_DIR = "exported_results"


def sanitize_filename(name):
    return re.sub(r'[\\/*?:"<>|]', '-', name)


def infer_model_name(result_name, matched_original, embedded_name):
    if embedded_name:
        return embedded_name

    if matched_original:
        prefix = matched_original.replace(".json", "")
        suffix = result_name[len(prefix):]
        suffix = suffix.replace("_result.json", "").lstrip("_")
        if suffix:
            return re.sub(r"-(\d+b)$", r":\1", suffix)

    return "Unknown_Model"


def infer_task_family(question_id="", question_text="", question_type=""):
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


def load_question_metadata(path):
    with open(path, "r", encoding="utf-8") as f:
        original = json.load(f)

    meta = {}
    for question in original.get("evaluation", {}).get("questions", []):
        question_id = question.get("question_id")
        if not question_id:
            continue

        question_text = question.get("question_text", "")
        question_type = question.get("type", "")
        meta[question_id] = {
            "question_text": question_text,
            "question_type": question_type,
            "expected_answer": question.get("expected_answer", ""),
            "ground_truth": question.get("ground_truth", []),
            "choices": question.get("choices", []),
            "reasoning_focus": question.get("reasoning_focus", ""),
            "task_family": infer_task_family(question_id, question_text, question_type),
        }
    return meta


def main():
    model_groups = defaultdict(list)

    print(f"Scanning for result files in {os.path.abspath(TARGET_ROOT)}...")
    files_processed = 0

    for root, _, files in os.walk(TARGET_ROOT):
        result_files = [
            name for name in files
            if name.endswith("_result.json") and "_eval" not in name and "_loop" not in name
        ]
        original_candidates = [
            name for name in files
            if name.endswith(".json") and "_result" not in name and "_loop" not in name
        ]

        for result_name in result_files:
            try:
                result_path = os.path.join(root, result_name)
                with open(result_path, "r", encoding="utf-8") as f:
                    result_data = json.load(f)

                matched_original = None
                for original_name in sorted(original_candidates, key=len, reverse=True):
                    if result_name.startswith(original_name.replace(".json", "")):
                        matched_original = original_name
                        break

                question_meta = {}
                if matched_original:
                    question_meta = load_question_metadata(os.path.join(root, matched_original))

                metadata = result_data.get("original_metadata", {})
                for result in result_data.get("results", []):
                    question_id = result.get("question_id")
                    question = question_meta.get(question_id, {})
                    model_name = infer_model_name(
                        result_name,
                        matched_original,
                        result.get("model_name", ""),
                    )

                    model_groups[model_name].append(
                        {
                            "question_id": question_id,
                            "category": metadata.get("subcategory", "Unknown"),
                            "scenario_name": metadata.get("scenario_name", "Unknown"),
                            "difficulty": metadata.get("difficulty", "Unknown"),
                            "question_text": question.get("question_text", "N/A"),
                            "question_type": question.get("question_type", ""),
                            "expected_answer": question.get("expected_answer", "N/A"),
                            "ground_truth": question.get("ground_truth", []),
                            "choices": question.get("choices", []),
                            "reasoning_focus": question.get("reasoning_focus", ""),
                            "task_family": question.get("task_family", "Intent"),
                            "model_response": result.get("model_response", ""),
                            "inference_time": result.get("inference_time_seconds", 0),
                        }
                    )

                files_processed += 1
            except Exception as exc:
                print(f"Warning: error reading {result_name}: {exc}")

    if not model_groups:
        print("No results found.")
        return

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print(f"\nExport summary (saved to '{OUTPUT_DIR}/'):")
    print(f"{'Model Name':<30} | {'Count':<10} | Filename")
    print("-" * 60)

    for model_name, entries in model_groups.items():
        safe_name = sanitize_filename(model_name)
        filename = f"export_{safe_name}.json"
        output_path = os.path.join(OUTPUT_DIR, filename)

        payload = {
            "model_name": model_name,
            "total_questions": len(entries),
            "dataset_source": "AstroMind Benchmark",
            "details": entries,
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

        print(f"{model_name:<30} | {len(entries):<10} | {filename}")

    print(f"\nDone. Processed {files_processed} raw files.")


if __name__ == "__main__":
    main()
