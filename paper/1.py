import matplotlib.pyplot as plt
import numpy as np
import math

# ==========================================
# 1. 配置与配色 (Deep Space Theme)
# ==========================================
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans', 'Liberation Sans']
plt.rcParams['axes.unicode_minus'] = False # Fix minus sign

# 用户提供的【深空冷艳】配色方案
deep_space_palette = [
    '#37A2DA', '#32C5E9', '#67E0E3', '#9FE6B8', '#FFDB5C',
    '#ff9f7f', '#fb7293', '#E062AE', '#E690D1', '#e7bcf3',
    '#9d96f5', '#8378EA', '#96BFFF', '#5C7BD9', '#2E5BFF',
    '#37A2DA', '#32C5E9'
]

# 提取几个关键色用于强调
COLOR_MAIN = deep_space_palette[0]   # 蓝色
COLOR_ACCENT = deep_space_palette[6] # 粉色/红色
COLOR_HIGHLIGHT = deep_space_palette[4] # 黄色
COLOR_NEUTRAL = '#888888'

def setup_style():
    # 设置一个适合论文发表但带有深空配色的风格
    plt.style.use('seaborn-v0_8-whitegrid')
    plt.rcParams.update({
        'figure.figsize': (10, 6),
        'axes.titlesize': 16,
        'axes.labelsize': 14,
        'xtick.labelsize': 12,
        'ytick.labelsize': 12,
        'legend.fontsize': 12,
        'figure.dpi': 150
    })

# ==========================================
# Chart 1: The "Savant Syndrome" Scatter Plot
# ==========================================
def plot_scatter_savant():
    setup_style()
    fig, ax = plt.subplots(figsize=(10, 7))

    # 数据来源: Table 2 
    # Name, Intent Acc (%), Median RE, Size
    models = [
        {'name': 'GPT-OSS', 'acc': 79.51, 're': 0.0059, 'size': 200, 'type': 'SOTA'},
        {'name': 'Qwen3-32B', 'acc': 69.12, 're': 0.0063, 'size': 180, 'type': 'SOTA'},
        {'name': 'QwQ-32B', 'acc': 18.42, 're': 0.00001, 'size': 180, 'type': 'Savant'}, # RE 0.0000 treated as epsilon
        {'name': 'Gemma-27B', 'acc': 41.76, 're': 0.0014, 'size': 150, 'type': 'General'},
        {'name': 'Qwen3-8B', 'acc': 45.08, 're': 0.0483, 'size': 100, 'type': 'General'},
        {'name': 'DeepSeek-R1', 'acc': 35.29, 're': 5.5000, 'size': 100, 'type': 'Weak'},
        {'name': 'Gemma-4B', 'acc': 21.43, 're': 0.8248, 'size': 80, 'type': 'Weak'},
        {'name': 'Llama-3', 'acc': 13.49, 're': 0.9119, 'size': 80, 'type': 'Weak'},
    ]

    # 解析数据
    xs = [m['re'] for m in models]
    ys = [m['acc'] for m in models]
    sizes = [m['size'] for m in models]
    
    # 颜色映射
    colors = []
    for m in models:
        if m['type'] == 'SOTA': colors.append(deep_space_palette[0]) # Blue
        elif m['type'] == 'Savant': colors.append(deep_space_palette[6]) # Pink/Red
        else: colors.append(deep_space_palette[12]) # Greyish Blue

    # 绘制散点
    scatter = ax.scatter(xs, ys, s=sizes, c=colors, alpha=0.8, edgecolors='white', linewidth=1.5)

    # 设置 Log Scale X轴
    ax.set_xscale('log')
    ax.set_xlim(10, 0.000005) # 反向坐标轴：左边是更小的值（更好）

    # 标签与注释
    ax.set_xlabel(r'Parameter Estimation Error (Median RE, Log Scale) $\leftarrow$ Better', fontweight='bold')
    ax.set_ylabel(r'Intent Inference Accuracy (%) $\rightarrow$ Better', fontweight='bold')
    ax.set_title('The "Savant Syndrome": Computation vs. Strategic Intelligence', pad=20)

    # 添加特定标注
    for m in models:
        x_pos = m['re']
        y_pos = m['acc']
        label = m['name']
        
        # 微调标注位置以防重叠
        xytext = (10, 10)
        if 'QwQ' in label: 
            xytext = (10, -20)
            label += "\n(High Precision,\nLow Intelligence)"
        if 'DeepSeek' in label:
            xytext = (-60, 10)
        if 'GPT-OSS' in label:
            label += "\n(Balanced SOTA)"
            
        ax.annotate(label, (x_pos, y_pos), xytext=xytext, 
                    textcoords='offset points', fontsize=9, fontweight='bold',
                    arrowprops=dict(arrowstyle='->', color='gray'))

    # 添加区域背景色 (可选，增加层次感)
    ax.axvspan(0.000001, 0.01, ymin=0.6, ymax=1.0, color=deep_space_palette[3], alpha=0.1, label='Ideal Zone')
    
    plt.tight_layout()
    plt.show()

# ==========================================
# Chart 2: The "Reasoning Trap" Dual Axis
# ==========================================
def plot_dual_axis_trap():
    setup_style()
    fig, ax1 = plt.subplots(figsize=(8, 6))

    # 数据来源: Table 3 (Qwen3 8B Comparison) 
    categories = ['Base Model', 'Reasoning Loop']
    logic_scores = [3.33, 4.66]   # Left Axis (Higher is better)
    re_errors = [0.05, 0.96]      # Right Axis (Lower is better, but here it goes UP)

    x = np.arange(len(categories))
    width = 0.35

    # 绘制 Logic Score (柱状图)
    bars = ax1.bar(x - width/2, logic_scores, width, label='Logic Score (Human Eval)', color=deep_space_palette[0], alpha=0.8)
    ax1.set_ylabel(r'Logic Score (1-5 Scale) $\uparrow$', color=deep_space_palette[0], fontweight='bold')
    ax1.tick_params(axis='y', labelcolor=deep_space_palette[0])
    ax1.set_ylim(0, 5.5)

    # 绘制 RE Error (折线图)
    ax2 = ax1.twinx()
    line = ax2.plot(x + width/2, re_errors, marker='o', markersize=12, linewidth=3, 
                    color=deep_space_palette[6], label='Parameter Error (Median RE)')
    
    # 标注点的值
    for i, val in enumerate(re_errors):
        ax2.annotate(f'{val:.2f}', (i + width/2, val), xytext=(0, 10), 
                     textcoords='offset points', color=deep_space_palette[6], fontweight='bold')

    ax2.set_ylabel(r'Execution Error (Median RE) $\downarrow$', color=deep_space_palette[6], fontweight='bold')
    ax2.tick_params(axis='y', labelcolor=deep_space_palette[6])
    ax2.set_ylim(0, 1.2)

    # 设置X轴
    ax1.set_xticks(x)
    ax1.set_xticklabels(categories, fontsize=12, fontweight='bold')
    
    # 标题
    plt.title('The Reasoning Trap: Illusion of Competence (Qwen3-8B)', pad=20)
    
    # 箭头注释 - 解释图意
    ax1.annotate('Looks Smarter', xy=(0.85, 4.7), xytext=(0.3, 4.8),
                 arrowprops=dict(facecolor=deep_space_palette[0], shrink=0.05),
                 color=deep_space_palette[0], fontweight='bold')
                 
    ax2.annotate('Calculates Worse!', xy=(1.18, 0.96), xytext=(0.5, 0.8),
                 arrowprops=dict(facecolor=deep_space_palette[6], shrink=0.05),
                 color=deep_space_palette[6], fontweight='bold')

    plt.tight_layout()
    plt.show()

# ==========================================
# Chart 3: Radar Chart
# ==========================================
def plot_radar_holistic():
    # 设置
    labels = np.array(['Intent Inference', 'Logic Coherence', 'Physics Soundness', 
                       'Completeness', 'Param. Precision'])
    num_vars = len(labels)
    
    # 数据来源: Table 2 
    # Parameter Precision is normalized: 1 / (1 + RE) scaled roughly to 0-5 for visualization
    # GPT-OSS: Intent ~80%->4, Logic 4.4, Phys 4.5, Comp 3.65, Param(0.005) -> 5
    gpt_oss = [4.0, 4.41, 4.52, 3.65, 5.0]
    
    # DeepSeek-R1: Intent ~35%->1.8, Logic 2.86, Phys 2.91, Comp 2.14, Param(5.5) -> 1.0
    ds_r1 = [1.8, 2.86, 2.91, 2.14, 1.0]
    
    # Llama-3: Intent ~13%->0.7, Logic 2.25, Phys 1.74, Comp 1.54, Param(0.9) -> 2.5
    llama = [0.7, 2.25, 1.74, 1.54, 2.5]

    angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
    angles += angles[:1] # Close the loop

    gpt_oss += gpt_oss[:1]
    ds_r1 += ds_r1[:1]
    llama += llama[:1]

    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
    
    # 画线和填充
    # GPT-OSS (Star)
    ax.plot(angles, gpt_oss, color=deep_space_palette[0], linewidth=2, label='GPT-OSS (SOTA)')
    ax.fill(angles, gpt_oss, color=deep_space_palette[0], alpha=0.2)
    
    # DeepSeek-R1 (Skewed)
    ax.plot(angles, ds_r1, color=deep_space_palette[4], linewidth=2, label='DeepSeek-R1')
    ax.fill(angles, ds_r1, color=deep_space_palette[4], alpha=0.2)
    
    # Llama-3 (Base)
    ax.plot(angles, llama, color=deep_space_palette[10], linewidth=2, linestyle='--', label='Llama-3 (Baseline)')
    
    # 设置标签
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, fontsize=11, fontweight='bold')
    
    # 移除Y轴刻度或美化
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_yticklabels(['', '', '', '', ''], color='grey', size=7)
    ax.set_ylim(0, 5)
    
    plt.title('Holistic Capability Assessment', size=20, y=1.1)
    plt.legend(loc='upper right', bbox_to_anchor=(1.1, 1.1))
    
    plt.tight_layout()
    plt.show()

# ==========================================
# Run Plots
# ==========================================
if __name__ == "__main__":
    print("Generating Figure 1: Savant Syndrome Scatter Plot...")
    plot_scatter_savant()
    
    print("Generating Figure 2: The Reasoning Trap Dual Axis...")
    plot_dual_axis_trap()
    
    print("Generating Figure 3: Holistic Radar Chart...")
    plot_radar_holistic()