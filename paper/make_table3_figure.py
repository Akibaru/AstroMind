import matplotlib.pyplot as plt
import numpy as np

# 设置绘图风格
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial']
plt.rcParams['axes.unicode_minus'] = False

# 数据准备
models = ['Llama-3 (8B)', 'DeepSeek-R1 (8B)', 'Qwen3 (8B)']
colors = ['#1f77b4', '#d62728', '#2ca02c'] # 蓝、红、绿
markers = ['o', 's', '^']

# 1. Intent Accuracy Data (%, higher is better)
acc_base = [13.5, 35.3, 45.1]
acc_loop = [2.7, 16.4, 47.4]

# 2. Median RE Data (lower is better)
# Handle n/a by setting them to a "ceiling" value for visualization
re_ceiling = 6.5  # 设定的视觉上限，代表"爆炸"
re_base = [0.91, 5.50, 0.05]
re_loop_raw = [None, None, 0.96] # None represents n/a
re_loop_plot = [re_ceiling, re_ceiling, 0.96] # Plot points

# 3. Logic Score Data (1-5, higher is better)
logic_base = [2.25, 2.86, 3.33]
logic_loop = [2.55, 3.72, 4.66]

# 创建画布：1行3列
fig, axes = plt.subplots(1, 3, figsize=(18, 6), constrained_layout=True)
fig.suptitle('The Illusion of Competence: Impact of Reasoning Loop on 8B Models', fontsize=20, weight='bold', y=1.05)

# --- Subplot 1: Intent Accuracy ---
ax1 = axes[0]
for i, model in enumerate(models):
    ax1.plot([0, 1], [acc_base[i], acc_loop[i]], marker=markers[i], color=colors[i], linewidth=2.5, markersize=8, label=model)
    # 添加数值标签
    ax1.text(-0.05, acc_base[i], f'{acc_base[i]}%', ha='right', va='center', fontsize=11, color=colors[i], weight='bold')
    ax1.text(1.05, acc_loop[i], f'{acc_loop[i]}%', ha='left', va='center', fontsize=11, color=colors[i], weight='bold')

ax1.set_title('Intent Inference Accuracy\n(Higher is Better)', fontsize=14, weight='bold')
ax1.set_ylabel('Accuracy (%)', fontsize=12)
ax1.set_ylim(0, 55)
ax1.set_xticks([0, 1])
ax1.set_xticklabels(['Base', 'Reasoning\nLoop'], fontsize=12, weight='bold')
ax1.grid(axis='y', linestyle='--', alpha=0.5)

# --- Subplot 2: Median RE (The Crash) ---
ax2 = axes[1]
for i, model in enumerate(models):
    if re_loop_raw[i] is None: # 处理 n/a 情况
        # 画虚线表示崩溃
        ax2.plot([0, 1], [re_base[i], re_loop_plot[i]], marker='', color=colors[i], linewidth=2.5, linestyle='--')
        ax2.scatter([0], [re_base[i]], marker=markers[i], color=colors[i], s=80)
        ax2.scatter([1], [re_loop_plot[i]], marker='X', color=colors[i], s=150, zorder=10) # 崩溃标记
        
        # 标签
        ax2.text(-0.05, re_base[i], f'{re_base[i]:.2f}', ha='right', va='center', fontsize=11, color=colors[i], weight='bold')
        ax2.text(1.05, re_loop_plot[i], 'Format\nCollapse', ha='left', va='center', fontsize=11, color=colors[i], weight='bold')
    else:
        # 正常连线
        ax2.plot([0, 1], [re_base[i], re_loop_plot[i]], marker=markers[i], color=colors[i], linewidth=2.5)
        ax2.text(-0.05, re_base[i], f'{re_base[i]:.2f}', ha='right', va='center', fontsize=11, color=colors[i], weight='bold')
        ax2.text(1.05, re_loop_plot[i], f'{re_loop_plot[i]:.2f}', ha='left', va='center', fontsize=11, color=colors[i], weight='bold')

ax2.set_title('Parameter Estimation Error (Median RE)\n(Lower is Better)', fontsize=14, weight='bold')
ax2.set_ylabel('Relative Error (Log Scale Visual)', fontsize=12)
ax2.set_ylim(0, 7)
ax2.set_yticks([]) # 隐藏具体Y轴刻度，因为主要是展示趋势
ax2.set_xticks([0, 1])
ax2.set_xticklabels(['Base', 'Reasoning\nLoop'], fontsize=12, weight='bold')
# 添加背景区域表示"Failure Zone"
ax2.axhspan(6, 7, color='gray', alpha=0.1)
ax2.text(0.5, 6.5, 'FAILURE ZONE (n/a)', ha='center', va='center', color='gray', fontsize=10, style='italic')

# --- Subplot 3: Logic Score ---
ax3 = axes[2]
for i, model in enumerate(models):
    ax3.plot([0, 1], [logic_base[i], logic_loop[i]], marker=markers[i], color=colors[i], linewidth=2.5, markersize=8)
    # 添加数值标签
    ax3.text(-0.05, logic_base[i], f'{logic_base[i]}', ha='right', va='center', fontsize=11, color=colors[i], weight='bold')
    ax3.text(1.05, logic_loop[i], f'{logic_loop[i]}', ha='left', va='center', fontsize=11, color=colors[i], weight='bold')

ax3.set_title('Human-Evaluated Logic Score\n(Higher is Better)', fontsize=14, weight='bold')
ax3.set_ylabel('Logic Score (1-5)', fontsize=12)
ax3.set_ylim(2, 5)
ax3.set_xticks([0, 1])
ax3.set_xticklabels(['Base', 'Reasoning\nLoop'], fontsize=12, weight='bold')
ax3.grid(axis='y', linestyle='--', alpha=0.5)

# 统一图例
handles, labels = ax1.get_legend_handles_labels()
fig.legend(handles, labels, loc='lower center', ncol=3, bbox_to_anchor=(0.5, -0.05), fontsize=12, frameon=False)

plt.tight_layout()
plt.show()