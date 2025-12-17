import os
import json

# --- 配置 ---
TARGET_ROOT = "."  # 扫描当前目录及子目录
OUTPUT_FILE = "all_models_benchmark_export.json"
# -----------

def main():
    combined_data = []
    print(f"🔍 Scanning for result files in {os.path.abspath(TARGET_ROOT)}...")
    
    files_processed = 0

    for root, dirs, files in os.walk(TARGET_ROOT):
        # 寻找所有 _result.json 但排除 _eval.json
        result_files = [f for f in files if f.endswith("_result.json") and "_eval" not in f]
        
        # 为了找到 Ground Truth，我们需要同目录下的原始文件
        # 原始文件通常是同目录下名字最短的那个 .json (不含 result)
        original_candidates = [f for f in files if f.endswith(".json") and "_result" not in f]
        
        for res_file in result_files:
            try:
                # 1. 读取模型推理结果
                res_path = os.path.join(root, res_file)
                with open(res_path, 'r', encoding='utf-8') as f:
                    res_data = json.load(f)
                
                # 2. 尝试匹配原始文件以获取标准答案
                # 逻辑：Result 文件名通常包含原始文件名
                # e.g., "Trap_01_llama3_result.json" startswith "Trap_01"
                matched_orig = None
                if original_candidates:
                    # 找到当前目录下，是 res_file 前缀的那个原始文件
                    # 排序：按长度倒序，防止前缀重叠 (e.g. Trap_1 vs Trap_10)
                    for orig in sorted(original_candidates, key=len, reverse=True):
                        if res_file.startswith(orig.replace(".json", "")):
                            matched_orig = orig
                            break
                
                truth_map = {}
                q_text_map = {}
                
                if matched_orig:
                    with open(os.path.join(root, matched_orig), 'r', encoding='utf-8') as f:
                        orig_data = json.load(f)
                        for q in orig_data.get("evaluation", {}).get("questions", []):
                            truth_map[q['question_id']] = q.get('expected_answer', '')
                            q_text_map[q['question_id']] = q.get('question_text', '')
                
                # 3. 组装数据
                metadata = res_data.get("original_metadata", {})
                for res in res_data.get("results", []):
                    qid = res.get("question_id")
                    
                    # 提取模型名称 (优先用 result 里的字段，如果没有则从文件名猜)
                    model_name = res.get("model_name", "Unknown_Model")
                    
                    entry = {
                        "model": model_name,  # 关键：区分是哪个模型
                        "category": metadata.get("subcategory", "Unknown"),
                        "scenario": metadata.get("scenario_name", "Unknown"),
                        "question_id": qid,
                        "question": q_text_map.get(qid, "N/A"),
                        "ground_truth": truth_map.get(qid, "N/A"),
                        "model_response": res.get("model_response", "Error"),
                        "inference_time": res.get("inference_time_seconds", 0)
                    }
                    combined_data.append(entry)
                
                files_processed += 1
                
            except Exception as e:
                print(f"⚠️ Error reading {res_file}: {e}")

    # 保存
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(combined_data, f, indent=2, ensure_ascii=False)

    print(f"✅ Processed {files_processed} files.")
    print(f"📦 Exported {len(combined_data)} Q&A pairs to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()