import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

# --- 1. 数据准备 ---
# 数据源自 Table 3 (8B Models)
data = {
    'Qwen3 (8B)': {
        'Logic': [3.33, 4.66], 
        'Acc': [45.1, 47.4],    # Acc 微涨
        'RE': [0.05, 0.96],     # RE 变差
        'Marker': 'o'           # 圆点
    },
    'DeepSeek-R1 (8B)': {
        'Logic': [2.86, 3.72],
        'Acc': [35.3, 16.4],    # Acc 暴跌
        'RE': [5.50, 999],      # RE 崩塌 (999 = n/a)
        'Marker': 's'           # 方块
    },
    'Llama-3 (8B)': {
        'Logic': [2.25, 2.55],
        'Acc': [13.5, 2.7],     # Acc 归零
        'RE': [0.91, 999],      # RE 崩塌
        'Marker': '^'           # 三角
    }
}

# --- 2. 归一化处理 ---
def normalize_logic(val): return val / 5.0
def normalize_acc(val): return val / 100.0
def normalize_re_to_precision(val):
    if val > 100: return 0.0 # 崩塌
    return 1 / (1 + val)     # 物理精度得分

# --- 3. 绘图设置 ---
fig, ax = plt.subplots(figsize=(11, 8.5), constrained_layout=True)

# 样式定义
styles = {
    'Logic': {'color': '#d62728', 'ls': '-',  'lw': 3.5, 'alpha': 0.85}, # 红实线
    'Acc':   {'color': '#1f77b4', 'ls': '--', 'lw': 2.5, 'alpha': 0.6},  # 蓝虚线
    'Prec':  {'color': '#2ca02c', 'ls': ':',  'lw': 2.5, 'alpha': 0.6}   # 绿点线
}

# --- 4. 循环绘制 ---
for model_name, metrics in data.items():
    m = metrics['Marker']
    
    # 数据转换
    y_logic = [normalize_logic(v) for v in metrics['Logic']]
    y_acc   = [normalize_acc(v) for v in metrics['Acc']]
    y_prec  = [normalize_re_to_precision(v) for v in metrics['RE']]
    
    # 绘制三条线
    # Logic (Red)
    ax.plot([0, 1], y_logic, marker=m, markersize=9, **styles['Logic'])
    # Accuracy (Blue)
    ax.plot([0, 1], y_acc, marker=m, markersize=8, **styles['Acc'])
    # Precision (Green)
    ax.plot([0, 1], y_prec, marker=m, markersize=8, **styles['Prec'])

    # 特殊处理：崩溃点 (X Mark)
    if y_prec[1] == 0.0:
        ax.scatter([1], [0], color='red', marker='X', s=250, zorder=10)

# --- 5. 添加文字注释 (Crash) ---
ax.text(0.98, 0.035, 'Format Collapse (N/A)\nLlama-3 & DeepSeek-R1', 
        ha='center', va='bottom', fontsize=14, color='black', weight='bold')

# --- 6. 装饰 ---
# ax.set_title('The Illusion of Competence: "Savant Syndrome" in 8B Models', fontsize=18, weight='bold', pad=25)
ax.set_xticks([0, 1])
ax.set_xticklabels(['Direct Prompting', 'Reasoning Loop'], fontsize=18, weight='bold')
ax.set_xlim(-0.15, 1.15)
ax.set_ylim(-0.05, 1.05)
ax.set_ylabel('Normalized Score (0.0 - 1.0)', fontsize=16)
ax.tick_params(axis='y', labelsize=14)
ax.grid(axis='y', linestyle='--', alpha=0.3)

# --- 7. 制作双重图例 (核心修改) ---

# 图例 1: 指标含义 (线条颜色)
lines_legend = [
    Line2D([0], [0], color='#d62728', lw=3, label='Logic Score (Appearance) ↗'),
    Line2D([0], [0], color='#1f77b4', lw=2, linestyle='--', label='Intent Accuracy (Task) ↘'),
    Line2D([0], [0], color='#2ca02c', lw=2, linestyle=':', label='Physical Precision (Math) ↘'),
    Line2D([0], [0], color='red', marker='X', linestyle='None', markersize=12, label='Format Collapse (Failed)')
]
legend1 = ax.legend(handles=lines_legend, loc='upper center', bbox_to_anchor=(0.5, -0.08), 
                    ncol=2, title="METRICS", title_fontproperties={'weight':'bold', 'size':14}, fontsize=12, frameon=False)
ax.add_artist(legend1) # 把第一个图例固定住

# 图例 2: 模型身份 (标记形状)
models_legend = [
    Line2D([0], [0], color='gray', marker='o', linestyle='None', markersize=10, label='Qwen3 (8B)'),
    Line2D([0], [0], color='gray', marker='s', linestyle='None', markersize=10, label='DeepSeek-R1 (8B)'),
    Line2D([0], [0], color='gray', marker='^', linestyle='None', markersize=10, label='Llama-3 (8B)')
]
legend2 = ax.legend(handles=models_legend, loc='upper center', bbox_to_anchor=(0.5, -0.22), 
                    ncol=3, title="MODELS", title_fontproperties={'weight':'bold', 'size':14}, fontsize=12, frameon=False)

# 核心结论框
ax.text(0.5, 0.55, 'The "Savant Gap"\n(High Logic, Low Physics)', ha='center', va='center', fontsize=14, style='italic',
        bbox=dict(facecolor='white', alpha=0.9, edgecolor='gray', boxstyle='round,pad=0.5'))

plt.savefig('table3.pdf', format='pdf', bbox_inches='tight', dpi=300)
print('已保存至 table3.pdf')
plt.show()