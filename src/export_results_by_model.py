import os
import json
import re
from collections import defaultdict

# --- 配置区域 ---
TARGET_ROOT = "."           # 扫描当前目录及子目录
OUTPUT_DIR = "exported_results"  # 导出文件的存放目录
# ----------------

def sanitize_filename(name):
    """将模型名称中的非法字符（如 :）替换为安全字符"""
    return re.sub(r'[\\/*?:"<>|]', '-', name)

def main():
    # 1. 准备数据容器：Key=模型名, Value=该模型的所有问答数据列表
    model_groups = defaultdict(list)
    
    print(f"🔍 Scanning for result files in {os.path.abspath(TARGET_ROOT)}...")
    files_processed = 0

    # 2. 遍历文件系统
    for root, dirs, files in os.walk(TARGET_ROOT):
        # 找到所有推理结果文件 (排除 _eval.json)
        result_files = [f for f in files if f.endswith("_result.json") and "_eval" and "_loop" not in f]
        
        # 找到同目录下的原始题目文件 (用于获取标准答案 Ground Truth)
        original_candidates = [f for f in files if f.endswith(".json") and "_result" and "_loop" not in f]
        
        for res_file in result_files:
            try:
                # --- A. 读取结果文件 ---
                res_path = os.path.join(root, res_file)
                with open(res_path, 'r', encoding='utf-8') as f:
                    res_data = json.load(f)
                
                # --- B. 匹配原始题目文件 (获取 Ground Truth) ---
                matched_orig = None
                if original_candidates:
                    # 逻辑：Result 文件名通常是原始文件名的超集
                    # 按长度倒序，优先匹配最长的前缀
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
                
                # --- C. 提取并分桶 ---
                metadata = res_data.get("original_metadata", {})
                
                for res in res_data.get("results", []):
                    # 关键：获取该条结果所属的模型名称
                    # 优先从结果字段取，取不到就标记为 Unknown
                    model_name = res.get("model_name", "Unknown_Model")
                    qid = res.get("question_id")
                    
                    entry = {
                        "question_id": qid,
                        "category": metadata.get("subcategory", "Unknown"),
                        "scenario_name": metadata.get("scenario_name", "Unknown"),
                        "difficulty": metadata.get("difficulty", "Unknown"),
                        "question_text": q_text_map.get(qid, "N/A"),
                        "expected_answer": truth_map.get(qid, "N/A"),
                        "model_response": res.get("model_response", ""),
                        "inference_time": res.get("inference_time_seconds", 0)
                    }
                    
                    # 加入对应的模型分组
                    model_groups[model_name].append(entry)
                
                files_processed += 1
                
            except Exception as e:
                print(f"⚠️ Error reading {res_file}: {e}")

    # 3. 导出文件
    if not model_groups:
        print("❌ No results found!")
        return

    # 创建输出目录
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    print(f"\n📊 Export Summary (Saved to '{OUTPUT_DIR}/'):")
    print(f"{'Model Name':<30} | {'Count':<10} | {'Filename'}")
    print("-" * 60)

    for model_name, entries in model_groups.items():
        # 生成安全的文件名 (llama3:8b -> llama3-8b)
        safe_name = sanitize_filename(model_name)
        filename = f"export_{safe_name}.json"
        output_path = os.path.join(OUTPUT_DIR, filename)
        
        # 包装一下，加个统计头信息
        final_output = {
            "model_name": model_name,
            "total_questions": len(entries),
            "dataset_source": "AstroMind Benchmark",
            "details": entries
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(final_output, f, indent=2, ensure_ascii=False)
            
        print(f"{model_name:<30} | {len(entries):<10} | {filename}")

    print(f"\n✅ Done! Processed {files_processed} raw files.")

if __name__ == "__main__":
    main()