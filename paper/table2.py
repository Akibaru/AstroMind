import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# 数据来源于文档第9页 Table 2
data = {
    "Model": [
        "Gemma-3", "Mistral-v0.1", "Llama-3", "Gemma-3", # General Purpose
        "DeepSeek-R1", "Qwen3", "GPT-OSS", "Qwen3", "QwQ" # Reasoning & Domain
    ],
    "Size (B)": [
        4, 7, 8, 27, 
        8, 8, 20, 32, 32
    ],
    "Intent Accuracy (%)": [
        21.43, 13.55, 13.49, 41.76, 
        35.29, 45.08, 79.51, 69.12, 18.42
    ],
    "Category": [
        "General Purpose", "General Purpose", "General Purpose", "General Purpose",
        "Reasoning/Domain", "Reasoning/Domain", "Reasoning/Domain", "Reasoning/Domain", "Reasoning/Domain"
    ]
}

df = pd.DataFrame(data)

# 设置绘图风格
sns.set_theme(style="whitegrid")
plt.figure(figsize=(12, 7))

# 定义颜色映射
palette = {"General Purpose": "#95a5a6", "Reasoning/Domain": "#d35400"}

# 绘制散点图
sns.scatterplot(
    data=df, 
    x="Size (B)", 
    y="Intent Accuracy (%)", 
    hue="Category", 
    style="Category",
    palette=palette,
    s=200, # 点的大小
    alpha=0.9,
    edgecolor="black"
)

# 添加标签
# ========== 标签位置调整说明 ==========
# y_offset: 正值向上，负值向下
# x_offset: 正值向右，负值向左
# ha: 水平对齐 ('center', 'left', 'right')
# va: 垂直对齐 ('bottom', 'top', 'center')
# =====================================
label_offsets = {
    # 模型名: (x_offset, y_offset)
    "Gemma-3": (0, 2),         # 4B 和 27B 两个点
    "Mistral-v0.1": (0, 2),
    "Llama-3": (0, -5),        # 8B 区域，向下避让
    "DeepSeek-R1": (0, -5),    # 8B 区域，向下避让
    "Qwen3": (0, 2),           # 8B 和 32B 两个点
    "GPT-OSS": (0, 2),
    "QwQ": (0, -5),            # 32B 区域，向下避让
}

for i in range(df.shape[0]):
    model = df["Model"][i]
    x_offset, y_offset = label_offsets.get(model, (0, 2))
    
    plt.text(
        x=df["Size (B)"][i] + x_offset, 
        y=df["Intent Accuracy (%)"][i] + y_offset, 
        s=f"{df['Model'][i]} ({df['Size (B)'][i]}B)", 
        fontdict=dict(color='black', size=14, weight='semibold'),
        ha='center', 
        va='bottom'
    )

# 标注 SOTA 模型 (GPT-OSS)
plt.annotate(
    'SOTA: Domain Specialized\nOutperforms larger models',
    xy=(20, 79.51), 
    xytext=(10, 90),
    arrowprops=dict(facecolor='#c0392b', edgecolor='#c0392b', shrink=0.05, width=2, headwidth=10),
    fontsize=14,
    color="#c0392b",
    fontweight='bold',
    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#c0392b", alpha=0.9)
)

# 标注 "Savant Syndrome" (QwQ)
plt.annotate(
    'Savant Syndrome\n(High Math, Low Intent)',
    xy=(32, 18.42), 
    xytext=(22, 10),
    arrowprops=dict(facecolor='#2c3e50', edgecolor='#2c3e50', shrink=0.05, width=2, headwidth=10),
    fontsize=13,
    color="black",
    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="black", alpha=0.8)
)

# 设置轴标签
plt.xlabel("Model Parameters (Billions)", fontsize=16)
plt.ylabel("Intent Inference Accuracy (%)", fontsize=16)
plt.xticks([0, 5, 10, 15, 20, 25, 30, 35], fontsize=14)
plt.yticks(fontsize=14)
plt.ylim(0, 100)
plt.legend(title="Model Type", loc='upper left', fontsize=12, title_fontsize=14)

plt.tight_layout()
plt.savefig('table2.pdf', format='pdf', bbox_inches='tight', dpi=300)
print('已保存至 table2.pdf')
plt.show()