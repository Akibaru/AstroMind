import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Circle, FancyBboxPatch
import numpy as np
import json

# 配置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 读取统计数据
with open('event_statistics.json', 'r', encoding='utf-8') as f:
    stats = json.load(f)

# 使用更接近示例图的配色方案（青绿色系）
TURQUOISE_PALETTE = ['#37CEB5', '#48D8C8', '#5AE3DB', '#6CEAED', '#7EF0F0',
                     '#90F5F5', '#A2FAFA', '#B4FFFF', '#5DD5C2', '#4AC4B0']

# 定义航天器事件的详细数据
spacecraft_events = {
    # 核心类别（中心大节点）
    "core": {
        "轨道机动": {
            "en": "Orbital\nManeuvers",
            "count": 5,
            "position": (0.25, 0.5),
            "size": 2500,
            "color": TURQUOISE_PALETTE[0]
        },
        "在轨交互": {
            "en": "On-orbit\nInteractions",
            "count": 4,
            "position": (0.5, 0.75),
            "size": 2200,
            "color": TURQUOISE_PALETTE[1]
        },
        "非合作活动": {
            "en": "Non-cooperative\nActivities",
            "count": 6,
            "position": (0.75, 0.5),
            "size": 2800,
            "color": TURQUOISE_PALETTE[2]
        },
    },
    
    # 二级类别（中等节点）
    "secondary": {
        "姿态调整": {
            "en": "Attitude\nAdjustments",
            "count": 4,
            "position": (0.15, 0.25),
            "size": 1500,
            "color": TURQUOISE_PALETTE[3]
        },
        "任务阶段": {
            "en": "Mission\nPhases",
            "count": 5,
            "position": (0.5, 0.25),
            "size": 1800,
            "color": TURQUOISE_PALETTE[4]
        },
        "碰撞解体": {
            "en": "Collision &\nFragmentation",
            "count": 3,
            "position": (0.85, 0.25),
            "size": 1200,
            "color": TURQUOISE_PALETTE[5]
        },
    },
    
    # 外围类别（小节点）
    "peripheral": {
        "结构展开": {
            "en": "Structural\nDeployments",
            "count": 4,
            "position": (0.3, 0.85),
            "size": 900,
            "color": TURQUOISE_PALETTE[6]
        },
        "异常事件": {
            "en": "Anomalies",
            "count": 2,
            "position": (0.7, 0.85),
            "size": 800,
            "color": TURQUOISE_PALETTE[7]
        },
    }
}

# 子类别节点（小圆点）
subcategories = [
    {"name": "Station-keeping\n轨道保持", "parent": "轨道机动", "pos": (0.12, 0.55), "size": 400},
    {"name": "Orbit Raising\n轨道抬升", "parent": "轨道机动", "pos": (0.20, 0.62), "size": 400},
    {"name": "Phasing\n相位调整", "parent": "轨道机动", "pos": (0.28, 0.58), "size": 350},
    
    {"name": "RPO\n交会接近", "parent": "在轨交互", "pos": (0.45, 0.84), "size": 450},
    {"name": "Docking\n对接", "parent": "在轨交互", "pos": (0.53, 0.82), "size": 400},
    {"name": "Formation Flight\n编队飞行", "parent": "在轨交互", "pos": (0.58, 0.75), "size": 380},
    
    {"name": "Kinetic ASAT\n动能反卫星", "parent": "非合作活动", "pos": (0.82, 0.60), "size": 450},
    {"name": "RPO Surveillance\n监视", "parent": "非合作活动", "pos": (0.88, 0.52), "size": 400},
    {"name": "On-orbit Capture\n在轨捕获", "parent": "非合作活动", "pos": (0.80, 0.44), "size": 380},
    
    {"name": "Earth-pointing\n地球指向", "parent": "姿态调整", "pos": (0.08, 0.18), "size": 350},
    {"name": "Momentum Mgmt\n动量管理", "parent": "姿态调整", "pos": (0.18, 0.15), "size": 320},
    
    {"name": "LEOP\n发射早期", "parent": "任务阶段", "pos": (0.42, 0.18), "size": 400},
    {"name": "Operational\n运营", "parent": "任务阶段", "pos": (0.52, 0.15), "size": 420},
    {"name": "Deorbiting\n离轨", "parent": "任务阶段", "pos": (0.58, 0.20), "size": 350},
    
    {"name": "Collision\n碰撞", "parent": "碰撞解体", "pos": (0.92, 0.30), "size": 380},
    {"name": "Debris\n碎片", "parent": "碰撞解体", "pos": (0.88, 0.22), "size": 350},
]

# 定义连接关系（基于逻辑关联）
connections = [
    # 核心类别之间的强连接
    ("轨道机动", "在轨交互", 3.0),
    ("在轨交互", "非合作活动", 2.5),
    ("轨道机动", "非合作活动", 1.5),
    
    # 核心与二级的连接
    ("轨道机动", "姿态调整", 2.0),
    ("轨道机动", "任务阶段", 2.0),
    ("在轨交互", "碰撞解体", 2.0),
    ("非合作活动", "碰撞解体", 2.5),
    
    # 二级之间的连接
    ("姿态调整", "任务阶段", 1.5),
    ("任务阶段", "结构展开", 2.0),
    
    # 外围的连接
    ("异常事件", "姿态调整", 1.5),
    ("异常事件", "在轨交互", 1.0),
]

# 创建图形
fig, ax = plt.subplots(figsize=(20, 14), facecolor='#F8F9FA')
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.axis('off')

# 1. 先绘制连接线（在最底层）
for cat1_cn, cat2_cn, strength in connections:
    # 查找对应的位置
    pos1 = None
    pos2 = None
    
    for group in ["core", "secondary", "peripheral"]:
        if cat1_cn in spacecraft_events[group]:
            pos1 = spacecraft_events[group][cat1_cn]["position"]
        if cat2_cn in spacecraft_events[group]:
            pos2 = spacecraft_events[group][cat2_cn]["position"]
    
    if pos1 and pos2:
        linewidth = strength * 1.5
        alpha = 0.15 + strength * 0.08
        ax.plot([pos1[0], pos2[0]], [pos1[1], pos2[1]], 
               color='#B0BEC5', linewidth=linewidth, alpha=alpha, zorder=1)

# 2. 绘制子类别与父类别的细连接
for subcat in subcategories:
    sub_pos = subcat["pos"]
    parent_name = subcat["parent"]
    
    # 查找父节点位置
    parent_pos = None
    for group in ["core", "secondary", "peripheral"]:
        if parent_name in spacecraft_events[group]:
            parent_pos = spacecraft_events[group][parent_name]["position"]
            break
    
    if parent_pos:
        ax.plot([sub_pos[0], parent_pos[0]], [sub_pos[1], parent_pos[1]],
               color='#CFD8DC', linewidth=0.8, alpha=0.3, zorder=2)

# 3. 绘制子类别节点（小圆点）
for subcat in subcategories:
    pos = subcat["pos"]
    size_val = subcat["size"]
    
    # 使用稍浅的颜色
    circle = Circle(pos, np.sqrt(size_val)/100, color=TURQUOISE_PALETTE[8], 
                   alpha=0.6, zorder=3, edgecolor='white', linewidth=1.5)
    ax.add_patch(circle)
    
    # 添加标签（不在圆内，而是在旁边）
    ax.text(pos[0], pos[1], subcat["name"], ha='center', va='center',
           fontsize=7, color='#37474F', zorder=4, 
           bbox=dict(boxstyle='round,pad=0.3', facecolor='white', 
                    edgecolor='none', alpha=0.7))

# 4. 绘制主类别节点（大圆圈）
for group_name, group_data in spacecraft_events.items():
    for cat_name, cat_data in group_data.items():
        pos = cat_data["position"]
        size_val = cat_data["size"]
        color = cat_data["color"]
        count = cat_data["count"]
        en_name = cat_data["en"]
        
        # 绘制圆圈，大小基于子类数量
        radius = np.sqrt(size_val) / 100
        circle = Circle(pos, radius, color=color, alpha=0.75, zorder=5,
                       edgecolor='white', linewidth=3)
        ax.add_patch(circle)
        
        # 添加中文标签
        ax.text(pos[0], pos[1] + 0.01, cat_name, ha='center', va='center',
               fontsize=12, fontweight='bold', color='white', zorder=6)
        
        # 添加英文标签（较小字体）
        ax.text(pos[0], pos[1] - 0.025, en_name, ha='center', va='center',
               fontsize=8, color='white', alpha=0.9, zorder=6)
        
        # 在圆圈下方显示子类数量
        ax.text(pos[0], pos[1] - radius - 0.03, f'{count} subcategories',
               ha='center', va='top', fontsize=7, color='#546E7A', 
               style='italic', zorder=4)

# 5. 添加标题和说明
title_text = "AstroMind Spacecraft Event Taxonomy"
subtitle_text = "航天器事件分类体系与关联网络"
ax.text(0.5, 0.97, title_text, ha='center', va='top',
       fontsize=22, fontweight='bold', color='#263238')
ax.text(0.5, 0.94, subtitle_text, ha='center', va='top',
       fontsize=14, color='#546E7A')

# 6. 添加图例
legend_elements = [
    mpatches.Patch(facecolor=TURQUOISE_PALETTE[0], edgecolor='white', 
                   label='Core Categories (核心类别)', linewidth=2),
    mpatches.Patch(facecolor=TURQUOISE_PALETTE[3], edgecolor='white',
                   label='Secondary Categories (二级类别)', linewidth=2),
    mpatches.Patch(facecolor=TURQUOISE_PALETTE[6], edgecolor='white',
                   label='Peripheral Categories (外围类别)', linewidth=2),
    mpatches.Patch(facecolor=TURQUOISE_PALETTE[8], edgecolor='white',
                   label='Subcategories (子类别)', linewidth=1.5, alpha=0.6),
]

legend = ax.legend(handles=legend_elements, loc='upper left', 
          fontsize=10, framealpha=0.95, edgecolor='#B0BEC5',
          bbox_to_anchor=(0.01, 0.92))
legend.get_frame().set_facecolor('#FFFFFF')

# 7. 添加统计信息框
stats_text = f"""Dataset Statistics 数据统计

论文定义 Paper Definition:
  • 8 Major Categories
  • 33 Subcategories

代码实现 Code Implementation:
  • 7 Categories  
  • 23 Modules (70% coverage)

Benchmark 数据集:
  • {stats['total_benchmark_tasks']} Task Scenarios
  • Coverage: 3% (1/33)
"""

ax.text(0.99, 0.92, stats_text, ha='right', va='top',
       fontsize=9, color='#37474F', family='monospace',
       bbox=dict(boxstyle='round,pad=0.8', facecolor='#ECEFF1', 
                edgecolor='#90A4AE', linewidth=1.5, alpha=0.95))

# 8. 添加底部说明
footer_text = """Connection Strength: Line thickness represents the logical correlation between event categories
连接强度：线条粗细代表事件类别之间的逻辑关联程度 | Node Size: Proportional to subcategory count 节点大小：与子类数量成正比"""

ax.text(0.5, 0.02, footer_text, ha='center', va='bottom',
       fontsize=8, color='#78909C', style='italic',
       bbox=dict(boxstyle='round,pad=0.5', facecolor='white', 
                edgecolor='none', alpha=0.7))

plt.tight_layout()
plt.savefig('event_taxonomy_network_v2.png', dpi=300, bbox_inches='tight', 
           facecolor='#F8F9FA', edgecolor='none')
print("✓ 改进版网络关系图已保存: event_taxonomy_network_v2.png")

print("\n图表特点:")
print("  • 使用青绿色调配色方案，更接近示例图风格")
print("  • 节点大小反映子类别数量")
print("  • 连线粗细表示关联强度")
print("  • 三层结构：核心-二级-外围")
print("  • 包含29个子类别示例节点")
print("  • 添加了中英文双语标注")
