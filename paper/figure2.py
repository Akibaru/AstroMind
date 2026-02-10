from pyvis.network import Network
import networkx as nx

# 1. 创建一个空的网络图
# notebook=True 可以在 Jupyter 中显示，cdn_resources='remote' 使用远程资源
nt = Network(notebook=True, cdn_resources='remote', height="600px", width="100%", bgcolor="#222222", font_color="white")

# 2. 创建示例数据 (模仿你的目标图片结构)
# 核心节点
center_node = "Spacecraft"

# 围绕的节点数据：(节点名, 节点类型/形状颜色组)
surrounding_nodes = [
    # 蓝色矩形 (代表具体卫星实例)
    ("Clementine", "satellite"),
    ("SUZAKU", "satellite"),
    ("COSMOS 2251", "satellite"),
    ("GOCE", "satellite"),
    ("LANDSAT 7", "satellite"),
    ("TIROS N", "satellite"),
    
    # 青色圆角矩形 (代表机构/国家)
    ("US", "agency"),
    ("CNES", "agency"),
    ("ISRO", "agency"),
    ("ESA", "agency"),
    
    # 橙色圆形 (代表其他实体或操作者)
    ("Operator", "entity"),
    ("SomeOtherEntity", "entity") 
]

# 3. 添加节点和边
# 添加中心红点
nt.add_node(center_node, color='red', shape='circle', size=30, labelHighlightBold=True)

# 添加周围节点并连接到中心
for node_name, group_type in surrounding_nodes:
    if group_type == "satellite":
        # 蓝色矩形
        nt.add_node(node_name, color='#4169E1', shape='box')
        # 添加边，这里假设关系是 "-type->"
        nt.add_edge(node_name, center_node, title="type", label="type", color='white')
        
    elif group_type == "agency":
        # 青色圆角矩形 (PyVis中用 'box' 加圆角属性模拟，或直接用 'dot' 改颜色)
        # 这里为了视觉接近，使用一种青色
        nt.add_node(node_name, color='#20B2AA', shape='box', font={'color': 'white'})
        # 假设机构与卫星有关系，这里演示连接到中心
        nt.add_edge(node_name, center_node, label="operates", color='white')

    elif group_type == "entity":
        # 橙色圆形
        nt.add_node(node_name, color='#FF8C00', shape='dot')
        nt.add_edge(node_name, center_node, label="related_to", color='white')

# 4. 配置物理布局引擎 (关键步骤：让图自动散开成星型)
# 使用 forceAtlas2Based 布局，这是处理这种中心化网络最常用的算法
nt.set_options("""
var options = {
  "physics": {
    "forceAtlas2Based": {
      "gravitationalConstant": -100,
      "centralGravity": 0.01,
      "springLength": 200,
      "springConstant": 0.08
    },
    "maxVelocity": 50,
    "solver": "forceAtlas2Based",
    "timestep": 0.35,
    "stabilization": { "iterations": 150 }
  },
  "edges": {
    "color": { "inherit": true },
    "smooth": false,
    "arrows": { "to": { "enabled": true, "scaleFactor": 0.5 } }
  }
}
""")

# 5. 保存并展示
output_file = "star_graph.html"
nt.show(output_file)
print(f"图谱已生成，请用浏览器打开当前目录下的 {output_file}")