import os
import json

TARGET_ROOT = "."
OUTPUT_FILE = "all_models_benchmark_export.json"


def infer_model_name(result_name, matched_original, embedded_name):
    if embedded_name:
        return embedded_name

    if matched_original:
        prefix = matched_original.replace(".json", "")
        suffix = result_name[len(prefix):]
        suffix = suffix.replace("_result.json", "").lstrip("_")
        if suffix:
            import re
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
    combined_data = []
    files_processed = 0
    print(f"Scanning for result files in {os.path.abspath(TARGET_ROOT)}...")

    for root, _, files in os.walk(TARGET_ROOT):
        result_files = [name for name in files if name.endswith("_result.json") and "_eval" not in name]
        original_candidates = [name for name in files if name.endswith(".json") and "_result" not in name]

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

                    combined_data.append(
                        {
                            "model": model_name,
                            "category": metadata.get("subcategory", "Unknown"),
                            "scenario": metadata.get("scenario_name", "Unknown"),
                            "question_id": question_id,
                            "question": question.get("question_text", "N/A"),
                            "question_type": question.get("question_type", ""),
                            "ground_truth": question.get("expected_answer", "N/A"),
                            "choice_ground_truth": question.get("ground_truth", []),
                            "choices": question.get("choices", []),
                            "reasoning_focus": question.get("reasoning_focus", ""),
                            "task_family": question.get("task_family", "Intent"),
                            "model_response": result.get("model_response", "Error"),
                            "inference_time": result.get("inference_time_seconds", 0),
                        }
                    )

                files_processed += 1
            except Exception as exc:
                print(f"Warning: error reading {result_name}: {exc}")

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(combined_data, f, indent=2, ensure_ascii=False)

    print(f"Done. Processed {files_processed} files.")
    print(f"Exported {len(combined_data)} Q&A pairs to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
