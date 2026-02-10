import matplotlib
matplotlib.use('Agg')  # 使用非交互后端
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, Circle
import numpy as np
import json

# 配置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 读取统计数据
with open('event_statistics.json', 'r', encoding='utf-8') as f:
    stats = json.load(f)

# 定义8大类及其子类（基于论文）
categories_data = {
    "轨道机动\nOrbital Maneuvers": {
        "count": 5,
        "subcategories": ["轨道保持\nStation-keeping", "轨道抬升/降低\nOrbit Raising/Lowering", 
                         "平面变换\nPlane Changes", "相位调整\nPhasing", "转移机动\nTransfer Maneuvers"],
        "color": "#37A2DA",
        "position": (2, 8)
    },
    "在轨交互\nOn-orbit Interactions": {
        "count": 4,
        "subcategories": ["交会接近\nRPO", "对接\nDocking", "编队飞行\nFormation Flight", "分离部署\nSeparation"],
        "color": "#32C5E9",
        "position": (8, 8)
    },
    "非合作活动\nNon-cooperative Activities": {
        "count": 6,
        "subcategories": ["监视RPO", "动能反卫星\nKinetic ASAT", "共轨反卫星\nCo-orbital ASAT", 
                         "载荷操纵", "在轨捕获", "舱外活动\nEVA"],
        "color": "#E062AE",
        "position": (14, 8)
    },
    "碰撞与解体\nCollision & Fragmentation": {
        "count": 3,
        "subcategories": ["碰撞\nCollision", "解体\nDisintegration", "碎片生成\nDebris"],
        "color": "#fb7293",
        "position": (2, 5)
    },
    "姿态调整\nAttitude Adjustments": {
        "count": 4,
        "subcategories": ["地球指向\nEarth-pointing", "惯性指向\nInertial-pointing", 
                         "目标跟踪\nTarget Tracking", "动量管理\nMomentum Mgmt"],
        "color": "#9FE6B8",
        "position": (8, 5)
    },
    "结构展开\nStructural Deployments": {
        "count": 4,
        "subcategories": ["太阳能板展开", "天线展开", "组件部署", "卫星分离"],
        "color": "#FFDB5C",
        "position": (14, 5)
    },
    "任务阶段\nMission Phases": {
        "count": 5,
        "subcategories": ["发射与早期轨道\nLEOP", "在轨测试", "运营阶段", "延寿任务", "离轨\nDeorbiting"],
        "color": "#8378EA",
        "position": (2, 2)
    },
    "异常事件\nAnomalies": {
        "count": 2,
        "subcategories": ["子系统故障", "环境诱发故障"],
        "color": "#ff9f7f",
        "position": (8, 2)
    }
}

# 定义类别之间的关联（基于逻辑关系）
# 格式: (类别1, 类别2, 关联强度)
relationships = [
    ("轨道机动\nOrbital Maneuvers", "在轨交互\nOn-orbit Interactions", 3),
    ("轨道机动\nOrbital Maneuvers", "任务阶段\nMission Phases", 2),
    ("在轨交互\nOn-orbit Interactions", "非合作活动\nNon-cooperative Activities", 3),
    ("在轨交互\nOn-orbit Interactions", "碰撞与解体\nCollision & Fragmentation", 2),
    ("非合作活动\nNon-cooperative Activities", "碰撞与解体\nCollision & Fragmentation", 2),
    ("姿态调整\nAttitude Adjustments", "轨道机动\nOrbital Maneuvers", 2),
    ("姿态调整\nAttitude Adjustments", "在轨交互\nOn-orbit Interactions", 1),
    ("结构展开\nStructural Deployments", "任务阶段\nMission Phases", 3),
    ("异常事件\nAnomalies", "姿态调整\nAttitude Adjustments", 2),
    ("异常事件\nAnomalies", "轨道机动\nOrbital Maneuvers", 1),
    ("任务阶段\nMission Phases", "姿态调整\nAttitude Adjustments", 1),
]

# 创建图形
fig, ax = plt.subplots(figsize=(18, 12), facecolor='white')
ax.set_xlim(0, 16)
ax.set_ylim(0, 10)
ax.axis('off')

# 绘制关联线（在节点后面）
for cat1, cat2, strength in relationships:
    pos1 = categories_data[cat1]["position"]
    pos2 = categories_data[cat2]["position"]
    
    # 线条粗细和透明度基于关联强度
    linewidth = strength * 0.5
    alpha = 0.15 + strength * 0.1
    
    ax.plot([pos1[0], pos2[0]], [pos1[1], pos2[1]], 
           color='#cccccc', linewidth=linewidth, alpha=alpha, zorder=1)

# 绘制主节点（大圆圈）
for category, data in categories_data.items():
    x, y = data["position"]
    count = data["count"]
    color = data["color"]
    
    # 圆圈大小基于子类数量
    radius = 0.3 + count * 0.08
    
    circle = Circle((x, y), radius, color=color, alpha=0.7, zorder=3)
    ax.add_patch(circle)
    
    # 添加中心文字
    ax.text(x, y, category, ha='center', va='center', 
           fontsize=10, fontweight='bold', color='white', zorder=4)
    
    # 显示子类数量
    ax.text(x, y - radius - 0.15, f'{count} 子类', ha='center', va='top',
           fontsize=8, color='#666666', zorder=4)

# 绘制一些子类节点（示例）
subcategory_positions = [
    ("轨道保持\nStation-keeping", (1.2, 9.5), "#67E0E3", 0.25),
    ("交会接近\nRPO", (7.2, 9.5), "#67E0E3", 0.25),
    ("动能反卫星\nKinetic ASAT", (15, 9.5), "#E690D1", 0.25),
    ("碰撞\nCollision", (1.2, 3.5), "#E690D1", 0.22),
    ("地球指向\nEarth-pointing", (7.2, 3.5), "#9FE6B8", 0.22),
    ("发射与早期轨道\nLEOP", (1.2, 0.5), "#96BFFF", 0.25),
]

for label, pos, color, radius in subcategory_positions:
    circle = Circle(pos, radius, color=color, alpha=0.6, zorder=2)
    ax.add_patch(circle)
    ax.text(pos[0], pos[1], label, ha='center', va='center',
           fontsize=7, color='#333333', zorder=4)
    
    # 连接到主类别
    for category, data in categories_data.items():
        main_pos = data["position"]
        # 简单的距离判断
        dist = np.sqrt((pos[0] - main_pos[0])**2 + (pos[1] - main_pos[1])**2)
        if dist < 1.5:
            ax.plot([pos[0], main_pos[0]], [pos[1], main_pos[1]], 
                   color='#dddddd', linewidth=0.8, alpha=0.5, zorder=0)

# 添加标题
ax.text(8, 9.8, 'AstroMind 航天器事件分类体系关系图', 
       ha='center', va='top', fontsize=18, fontweight='bold', color='#333333')

# 添加图例
legend_items = [
    ('主要类别', '#37A2DA'),
    ('子类别', '#67E0E3'),
    ('高关联', '#cccccc'),
]

legend_patches = [mpatches.Patch(color=color, label=label, alpha=0.7) 
                 for label, color in legend_items]
ax.legend(handles=legend_patches, loc='upper right', fontsize=10, framealpha=0.9)

# 添加统计信息文本框
info_text = f"""数据统计:
• 论文定义: 8 大类, 33 子类
• 代码实现: 7 大类, 23 个模块
• Benchmark: {stats['total_benchmark_tasks']} 个任务场景
"""

ax.text(0.5, 0.2, info_text, fontsize=9, 
       bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.3),
       verticalalignment='bottom')

plt.tight_layout()
plt.savefig('event_taxonomy_network.png', dpi=300, bbox_inches='tight', facecolor='white')
print("✓ 网络关系图已保存: event_taxonomy_network.png")
# plt.show() # 已移除，使用非交互模式

# 创建第二张图：占比分布图
fig2, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))

# 左图：论文分类饼图
paper_data = stats['paper_categories']
colors1 = [categories_data.get(k.replace('_', ' ').replace(' ', '\n'), {}).get('color', '#cccccc') 
          for k in paper_data.keys()]

wedges1, texts1, autotexts1 = ax1.pie(
    paper_data.values(), 
    labels=[k.replace('_', ' ') for k in paper_data.keys()],
    colors=colors1,
    autopct='%1.1f%%',
    startangle=90,
    textprops={'fontsize': 9}
)

for autotext in autotexts1:
    autotext.set_color('white')
    autotext.set_fontweight('bold')

ax1.set_title('论文定义的事件类型分布\n(子类数量占比)', fontsize=14, fontweight='bold', pad=20)

# 右图：代码实现条形图
code_data = stats['code_categories']
categories = list(code_data.keys())
counts = list(code_data.values())

# 匹配颜色
colors2 = []
for cat in categories:
    # 尝试匹配颜色
    matched = False
    for key in categories_data.keys():
        if cat.replace('_', ' ').lower() in key.lower().replace('\n', ' '):
            colors2.append(categories_data[key]['color'])
            matched = True
            break
    if not matched:
        colors2.append('#cccccc')

bars = ax2.barh(categories, counts, color=colors2, alpha=0.7, edgecolor='white', linewidth=2)

# 在条形上显示数值
for i, (bar, count) in enumerate(zip(bars, counts)):
    ax2.text(count + 0.1, i, str(count), va='center', fontsize=10, fontweight='bold')

ax2.set_xlabel('子类/模块数量', fontsize=12, fontweight='bold')
ax2.set_title('代码中实现的事件类型\n(模块数量)', fontsize=14, fontweight='bold', pad=20)
ax2.grid(axis='x', alpha=0.3, linestyle='--')
ax2.set_axisbelow(True)

plt.tight_layout()
plt.savefig('event_distribution_comparison.png', dpi=300, bbox_inches='tight', facecolor='white')
print("✓ 分布对比图已保存: event_distribution_comparison.png")
# plt.show() # 已移除，使用非交互模式

print("\n✓ 所有图表生成完成！")
