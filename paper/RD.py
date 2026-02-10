import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# --- 1. 数据准备 ---
# 映射关系:
# Intent -> Intent Accuracy
# Precision -> Parameter Precision
# Logic -> Logic Coherence
# Physics -> Physical Soundness
# Completeness -> Reasoning Completeness

data = {
    'Model': ['GPT-OSS (20B)', 'Qwen3 (32B)', 'DeepSeek-R1 (8B)', 'Llama-3 (8B)'],
    'Intent Accuracy': [4.0, 3.5, 1.8, 0.7],
    'Parameter Precision': [5.0, 4.8, 1.0, 1.5],
    'Logic Coherence': [4.4, 4.0, 2.9, 2.3],
    'Physical Soundness': [4.5, 4.1, 2.9, 1.7],
    'Reasoning Completeness': [3.7, 3.2, 2.1, 1.5]
}
df = pd.DataFrame(data)

# 维度顺序
categories = ['Intent Accuracy', 'Parameter Precision', 'Reasoning Completeness', 'Physical Soundness', 'Logic Coherence']
N = len(categories)

# 颜色设置
colors = {
    'GPT-OSS (20B)': '#8A2BE2',  # 紫色
    'Qwen3 (32B)': '#FF4500',    # 红橙色
    'DeepSeek-R1 (8B)': '#20B2AA', # 青色
    'Llama-3 (8B)': '#FFA500'     # 橙色
}

# --- 2. 图表初始化 ---
# 使用 bbox_inches='tight' 确保保存时标签不被裁切
fig, ax = plt.subplots(figsize=(12, 12), subplot_kw=dict(polar=True))
ax.set_theta_offset(np.pi / 2)
ax.set_theta_direction(-1) # 顺时针

# 计算角度
angles = [n / float(N) * 2 * np.pi for n in range(N)]
angles += [angles[0]]

# 隐藏默认网格
ax.grid(False)
ax.set_xticks([])
ax.set_yticks([])
ax.spines['polar'].set_visible(False)

# --- 3. 绘制五边形交替背景 (灰白灰白渐变效果) ---
grid_color_line = '#D3D3D3' # 网格线颜色
bg_color_grey = '#F5F5F5'   # 浅灰色背景
bg_color_white = 'white'    # 白色背景

# 从外向内绘制 (5 -> 1)
for i in range(5, 0, -1):
    outer_values = [i] * N
    outer_values += [outer_values[0]]

    # 奇数层灰，偶数层白
    if i % 2 != 0: 
        fill_color = bg_color_grey
    else: 
        fill_color = bg_color_white

    # 填充背景
    ax.fill(angles, outer_values, color=fill_color, zorder=0)
    # 绘制网格线
    ax.plot(angles, outer_values, color=grid_color_line, linewidth=1, linestyle='-', zorder=1)

# 绘制放射轴线
for angle in angles[:-1]:
    ax.plot([angle, angle], [0, 5], color=grid_color_line, linewidth=1, zorder=1)


# --- 4. 绘制数据 (含填充和数值标注) ---
# 为每个模型设置不同的标签偏移，避免重叠
label_offsets = {
    'GPT-OSS (20B)': (0.32, 0.015),      # (径向偏移, 角度偏移) - 右上
    'Qwen3 (32B)': (-0.4, -0.015),       # 右下
    'DeepSeek-R1 (8B)': (-0.4, -0.01),  # 左上（负值表示向内）
    'Llama-3 (8B)': (-0.4, -0.015)      # 左下
}

for _, row in df.iterrows():
    model_name = row['Model']
    color = colors.get(model_name, '#333333')
    values = row[categories].values.flatten().tolist()
    values_closed = values + [values[0]]

    # 绘制线条
    ax.plot(angles, values_closed, color=color, linewidth=2, linestyle='-', marker='o', markersize=6, label=model_name, zorder=3)
    
    # 填充半透明颜色
    ax.fill(angles, values_closed, color=color, alpha=0.15, zorder=2)

    # 添加数值标签（带偏移避免重叠）
    r_offset, angle_offset = label_offsets.get(model_name, (0.35, 0))
    for angle, value in zip(angles[:-1], values):
        ax.text(angle + angle_offset, value + r_offset, str(value), color=color, size=14, ha='center', va='center', fontweight='bold', zorder=4)

# --- 5. 标签与图例 ---
label_radius = 5.8
for angle, label in zip(angles[:-1], categories):
    ha = 'center'
    if 0 < angle < np.pi: ha = 'left'
    elif np.pi < angle < 2*np.pi: ha = 'right'
    va = 'center'
    if angle == 0: va = 'bottom'
    elif angle == np.pi: va = 'top'
    ax.text(angle, label_radius, label, size=16, color='black', ha=ha, va=va, fontweight='bold')

plt.legend(loc='upper right', bbox_to_anchor=(1.2, 1.1), fontsize=14, frameon=True)
plt.ylim(0, 6.5)

# --- 6. 保存为 PDF ---
# 注意：这行代码会保存文件到当前目录
plt.savefig('AstroMind_Eval_Radar_v2.pdf', format='pdf', bbox_inches='tight')

# 显示图表
plt.show()