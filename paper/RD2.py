import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# --- 1. 数据准备 ---
# 根据您的输入更新数据
data = {
    'Model': ['QwQ-32B', 'DeepSeek-R1 8B'],
    'Intent Accuracy': [0.9, 1.8],
    'Parameter Precision': [5.0, 1.0],      
    'Logic Coherence': [2.3, 2.9],
    'Physical Soundness': [2.1, 2.9],
    'Reasoning Completeness': [2.0, 2.1]
}
df = pd.DataFrame(data)

# 维度顺序 (保持 AstroMind 标准顺序)
categories = ['Intent Accuracy', 'Parameter Precision', 'Reasoning Completeness', 'Physical Soundness', 'Logic Coherence']
N = len(categories)

# 颜色设置
colors = {
    'QwQ-32B': '#FF4500',    # 红橙色 (突出 QwQ)
    'DeepSeek-R1 8B': '#20B2AA' # 青色 (突出 DeepSeek)
}

# --- 2. 图表初始化 ---
fig, ax = plt.subplots(figsize=(12, 12), subplot_kw=dict(polar=True))
ax.set_theta_offset(np.pi / 2)
ax.set_theta_direction(-1) # 顺时针

# 计算角度
angles = [n / float(N) * 2 * np.pi for n in range(N)]
angles += [angles[0]]

# 隐藏默认元素
ax.grid(False)
ax.set_xticks([])
ax.set_yticks([])
ax.spines['polar'].set_visible(False)

# --- 3. 绘制五边形交替背景 (灰/白) ---
grid_color_line = '#D3D3D3'
bg_color_grey = '#F5F5F5'
bg_color_white = 'white'

# 从外向内绘制
for i in range(5, 0, -1):
    outer_values = [i] * N
    outer_values += [outer_values[0]]

    # 交替填充颜色
    if i % 2 != 0: 
        fill_color = bg_color_grey
    else: 
        fill_color = bg_color_white

    # 填充背景
    ax.fill(angles, outer_values, color=fill_color, zorder=0)
    # 绘制轮廓线
    ax.plot(angles, outer_values, color=grid_color_line, linewidth=1, linestyle='-', zorder=1)

# 绘制轴线
for angle in angles[:-1]:
    ax.plot([angle, angle], [0, 5], color=grid_color_line, linewidth=1, zorder=1)

# --- 4. 绘制数据点与填充 ---
# 为每个模型设置不同的标签偏移，避免重叠
label_offsets = {
    'QwQ-32B': (0.8, 0.02),        # (径向偏移, 角度偏移) - 右上
    'DeepSeek-R1 8B': (-0.8, -0.02)  # 左下
}

for _, row in df.iterrows():
    model_name = row['Model']
    color = colors.get(model_name, 'black')
    values = row[categories].values.flatten().tolist()
    values_closed = values + [values[0]]

    # 绘制线条
    ax.plot(angles, values_closed, color=color, linewidth=2, linestyle='-', marker='o', markersize=6, label=model_name, zorder=3)
    
    # 绘制半透明填充
    ax.fill(angles, values_closed, color=color, alpha=0.15, zorder=2)

    # 添加数值标注（带偏移避免重叠）
    r_offset, angle_offset = label_offsets.get(model_name, (0.35, 0))
    for angle, value in zip(angles[:-1], values):
        ax.text(angle + angle_offset, value + r_offset, str(value), color=color, size=12, ha='center', va='center', fontweight='bold', zorder=4)

# --- 5. 标签与图例 ---
label_radius = 5.8
for angle, label in zip(angles[:-1], categories):
    ha = 'center'
    if 0 < angle < np.pi: ha = 'left'
    elif np.pi < angle < 2*np.pi: ha = 'right'
    va = 'center'
    if angle == 0: va = 'bottom'
    elif angle == np.pi: va = 'top'
    
    # 轴标签 (大字体 + 加粗)
    ax.text(angle, label_radius, label, size=16, color='black', ha=ha, va=va, fontweight='bold')

plt.legend(loc='upper right', bbox_to_anchor=(1.2, 1.1), fontsize=14, frameon=True)
plt.ylim(0, 6.5)

# --- 6. 保存 PDF ---
plt.savefig('Savant_Syndrome_Comparison.pdf', format='pdf', bbox_inches='tight')

plt.show()