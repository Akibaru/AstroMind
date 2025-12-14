import os
import json
import glob

# --- 配置 ---
TARGET_ROOT = "."  # 你的项目根目录
OUTPUT_FILE = "all_benchmark_results_for_gemini.json"
# -----------

def main():
    combined_data = []
    
    print(f"🔍 Scanning for result files in {os.path.abspath(TARGET_ROOT)}...")
    
    # 递归查找所有 *_result.json 文件
    # 你的结果文件通常是 *_llama3-8b_result.json 或类似格式
    result_files = []
    for root, dirs, files in os.walk(TARGET_ROOT):
        for file in files:
            if file.endswith("_result.json") and "_eval" not in file:
                result_files.append(os.path.join(root, file))

    if not result_files:
        print("❌ No result files found! Did you run the inference script?")
        return

    print(f"Found {len(result_files)} result files. Merging...")

    for file_path in result_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            # 提取文件名作为类别标识
            filename = os.path.basename(file_path)
            
            # 这里的 data 结构通常包含 "original_metadata" 和 "results"
            # 我们把它扁平化一点，方便 Gemini 阅读
            metadata = data.get("original_metadata", {})
            results = data.get("results", [])
            
            # 为了让Gemini好评判，我们需要把 "标准答案" 也放进去
            # 标准答案在原始题目文件里，不在 result 里？
            # 不，之前的推理脚本生成的 result.json 只存了 model_response。
            # 我们需要重新读取原始 json 来获取 expected_answer。
            
            # 尝试找到原始文件
            original_file_path = None
            potential_parents = [
                f for f in os.listdir(os.path.dirname(file_path)) 
                if f.endswith(".json") and "_result" not in f and filename.startswith(f.replace(".json", ""))
            ]
            
            truth_map = {}
            question_text_map = {}
            
            if potential_parents:
                orig_file = max(potential_parents, key=len)
                with open(os.path.join(os.path.dirname(file_path), orig_file), 'r', encoding='utf-8') as f_orig:
                    orig_data = json.load(f_orig)
                    questions = orig_data.get("evaluation", {}).get("questions", [])
                    for q in questions:
                        truth_map[q['question_id']] = q.get('expected_answer', '')
                        question_text_map[q['question_id']] = q.get('question_text', '')

            # 组装数据
            for res in results:
                qid = res.get("question_id")
                entry = {
                    "source_file": filename,
                    "category": metadata.get("subcategory", "Unknown"),
                    "question_id": qid,
                    "question_text": question_text_map.get(qid, "N/A"),
                    "expected_answer_ground_truth": truth_map.get(qid, "N/A"), # 关键：Gemini需要这个做参考
                    "model_response": res.get("model_response", "No response"),
                    "prompt_used": res.get("prompt_used", "") # 可选，如果文件太大可以删掉这行
                }
                combined_data.append(entry)
                
        except Exception as e:
            print(f"⚠️ Error processing {file_path}: {e}")

    # 保存合并后的文件
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(combined_data, f, indent=2, ensure_ascii=False)

    print(f"✅ Successfully exported {len(combined_data)} Q&A pairs to: {OUTPUT_FILE}")
    print("👉 Now, verify the file size. If it's < 30MB, upload it directly to Gemini chat.")

if __name__ == "__main__":
    main()