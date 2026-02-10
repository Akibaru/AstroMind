import os
import json
from collections import defaultdict, Counter
import matplotlib.pyplot as plt
import numpy as np


# 配置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

# 论文中定义的8大类和29个子类（根据论文main.tex中的描述）
PAPER_CATEGORIES = {
    "Orbital Maneuvers": [
        "Station-keeping",
        "Orbit Raising/Lowering", 
        "Plane Changes",
        "Phasing",
        "Transfer Maneuvers"
    ],
    "On-orbit Interactions": [
        "Rendezvous & Proximity Operations (RPO)",
        "Docking",
        "Formation Flight",
        "Separation/Deployment"
    ],
    "Non-cooperative Activities": [
        "RPO (Surveillance)",
        "Kinetic ASAT",
        "Co-orbital ASAT",
        "Payload Manipulation",
        "On-orbit Capture",
        "Extravehicular Activities"
    ],
    "Collision and Fragmentation Events": [
        "Collision",
        "Disintegration",
        "Debris Generation"
    ],
    "Attitude Adjustments": [
        "Earth-pointing",
        "Inertial-pointing",
        "Target Tracking",
        "Momentum Management"
    ],
    "Structural Deployments": [
        "Solar Panel Deployment",
        "Antenna Deployment",
        "Component Deployment",
        "Satellite Separation"
    ],
    "Mission Phases": [
        "Launch and Early Orbit",
        "On-orbit Testing",
        "Operational",
        "Extended Mission",
        "Deorbiting"
    ],
    "Anomalies": [
        "Subsystem Failures",
        "Environment-induced Faults"
    ]
}

# 统计代码中的事件类型
def analyze_code_events(src_path):
    """统计src目录下的事件类型"""
    code_categories = defaultdict(list)
    
    # 遍历src目录下的所有文件夹（一级分类）
    for category in os.listdir(src_path):
        category_path = os.path.join(src_path, category)
        if os.path.isdir(category_path):
            # 检查Pro目录
            pro_path = os.path.join(category_path, "Pro")
            if os.path.isdir(pro_path):
                for file in os.listdir(pro_path):
                    if file.endswith('.py'):
                        subcategory = file.replace('.py', '').replace('_', ' ').replace('-', ' ')
                        code_categories[category].append(subcategory)
    
    return dict(code_categories)

# 统计benchmark中的事件类型
def analyze_benchmark_events(benchmark_path):
    """统计benchmark数据中的事件类型"""
    benchmark_categories = defaultdict(int)
    total_tasks = 0
    
    for file in os.listdir(benchmark_path):
        if file.endswith('.json'):
            file_path = os.path.join(benchmark_path, file)
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    category = data.get('category', 'Unknown')
                    subcategory = data.get('subcategory', 'Unknown')
                    
                    if category != 'Unknown':
                        benchmark_categories[category] += 1
                        total_tasks += 1
                    elif subcategory != 'Unknown':
                        benchmark_categories[subcategory] += 1
                        total_tasks += 1
            except:
                pass
    
    return dict(benchmark_categories), total_tasks

# 主函数
def main():
    base_path = r"d:\Workspace\AstroMind"
    src_path = os.path.join(base_path, "src")
    benchmark_path = os.path.join(base_path, "data", "benchmark_tasks")
    
    print("="*60)
    print("航天器事件类型统计分析")
    print("="*60)
    
    # 1. 论文中的分类
    print("\n【论文中定义的事件分类】")
    print(f"主类别数量: {len(PAPER_CATEGORIES)}")
    total_subcats = sum(len(v) for v in PAPER_CATEGORIES.values())
    print(f"子类别总数: {total_subcats}")
    for cat, subcats in PAPER_CATEGORIES.items():
        print(f"  {cat}: {len(subcats)} 个子类")
    
    # 2. 代码中的分类
    print("\n【代码中实现的事件分类】")
    code_categories = analyze_code_events(src_path)
    print(f"主类别数量: {len(code_categories)}")
    total_code_subcats = sum(len(v) for v in code_categories.values())
    print(f"子类别总数: {total_code_subcats}")
    for cat, subcats in code_categories.items():
        print(f"  {cat}: {len(subcats)} 个实现")
    
    # 3. Benchmark中的分布
    print("\n【Benchmark数据中的事件分布】")
    benchmark_categories, total_tasks = analyze_benchmark_events(benchmark_path)
    print(f"Benchmark总任务数: {total_tasks}")
    print("事件类型分布:")
    for cat, count in sorted(benchmark_categories.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / total_tasks * 100) if total_tasks > 0 else 0
        print(f"  {cat}: {count} 次 ({percentage:.1f}%)")
    
    # 4. 对比分析
    print("\n【覆盖率分析】")
    paper_cats = set(PAPER_CATEGORIES.keys())
    code_cats = set(code_categories.keys())
    
    print(f"论文定义但代码未实现: {paper_cats - code_cats}")
    print(f"代码实现但论文未提及: {code_cats - paper_cats}")
    print(f"两者重叠: {paper_cats & code_cats}")
    
    # 保存统计结果
    results = {
        "paper_categories": {k: len(v) for k, v in PAPER_CATEGORIES.items()},
        "code_categories": {k: len(v) for k, v in code_categories.items()},
        "benchmark_distribution": benchmark_categories,
        "total_benchmark_tasks": total_tasks
    }
    
    output_file = os.path.join(base_path, "paper", "diagrams", "event_statistics.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n统计结果已保存到: {output_file}")
    
    return results

if __name__ == "__main__":
    results = main()
