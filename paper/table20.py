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
for i in range(df.shape[0]):
    # 对重叠较多的点进行微调 (8B range)
    y_offset = 2
    x_offset = 0
    if df["Model"][i] == "Llama-3": y_offset = -4
    if df["Model"][i] == "DeepSeek-R1": y_offset = -4
    if df["Model"][i] == "QwQ": y_offset = -4
    
    plt.text(
        x=df["Size (B)"][i] + x_offset, 
        y=df["Intent Accuracy (%)"][i] + y_offset, 
        s=f"{df['Model'][i]} ({df['Size (B)'][i]}B)", 
        fontdict=dict(color='black', size=10, weight='semibold'),
        ha='center', 
        va='bottom'
    )

# 标注 SOTA 模型 (GPT-OSS)
plt.annotate(
    'SOTA: Domain Specialized\nOutperforms larger models',
    xy=(20, 79.51), 
    xytext=(10, 85),
    arrowprops=dict(facecolor='black', shrink=0.05, width=1, headwidth=8),
    fontsize=11,
    color="#c0392b",
    fontweight='bold',
    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#c0392b", alpha=0.9)
)

# 标注 "Savant Syndrome" (QwQ)
plt.annotate(
    'Savant Syndrome\n(High Math, Low Intent)',
    xy=(32, 18.42), 
    xytext=(22, 10),
    arrowprops=dict(facecolor='black', shrink=0.05, width=1, headwidth=8),
    fontsize=10,
    color="black",
    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="black", alpha=0.8)
)

# 设置轴标签和标题
plt.title("Visualizing Table 2: Impact of Model Size & Specialization on AstroMind Accuracy", fontsize=14, pad=20)
plt.xlabel("Model Parameters (Billions)", fontsize=12)
plt.ylabel("Intent Inference Accuracy (%)", fontsize=12)
plt.xticks([0, 5, 10, 15, 20, 25, 30, 35])
plt.ylim(0, 100)
plt.legend(title="Model Type", loc='upper left')

plt.tight_layout()
plt.show()