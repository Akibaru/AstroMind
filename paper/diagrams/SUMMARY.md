# AstroMind 航天器事件类型统计与可视化

## 📊 快速概览

本文件夹包含 AstroMind 项目中航天器事件类型的完整统计分析和可视化图表。

---

## 📁 文件清单

### 分析脚本
- `analyze_events.py` - 事件类型统计分析脚本
- `visualize_events.py` - 原始可视化图表生成脚本
- `visualize_network_v2.py` - 改进版网络图生成脚本

### 数据文件
- `event_statistics.json` - 统计数据（JSON格式）

### 可视化图表
1. **`event_taxonomy_network.png`** - 事件分类网络图（原始版）
2. **`event_taxonomy_network_v2.png`** ⭐ - 事件分类网络图（改进版，推荐）
3. **`event_distribution_comparison.png`** - 事件类型分布对比图

### 文档
- `README.md` - 完整分析报告
- `SUMMARY.md` - 本文件（快速总结）

---

## 🎯 核心发现

### 📌 论文定义
- **8 大主类别**
- **33 个精细子类别**
- 覆盖从常规操作到高风险对抗活动的全谱场景

### 💻 代码实现
- **7 大类别** (缺少独立 Orbital_Maneuvers 目录)
- **23 个模块**
- **实现率**: 70% (23/33)

### 📦 Benchmark 数据集
- **当前规模**: 1 个任务场景
- **覆盖率**: 3.0% (1/33 子类别)
- **状态**: ⚠️ 亟需扩充

---

## 📈 8 大事件类别详情

| 类别 | 中文 | 子类数 | 代码实现 | Benchmark |
|------|------|--------|----------|-----------|
| 1 | 轨道机动 Orbital Maneuvers | 5 | ⚠️ 单独目录 | ✓ 1场景 |
| 2 | 在轨交互 On-orbit Interactions | 4 | ✓ 完整 | ✗ |
| 3 | 非合作活动 Non-cooperative Activities | 6 | ✓ 83% | ✗ |
| 4 | 碰撞解体 Collision & Fragmentation | 3 | ⚠️ 33% | ✗ |
| 5 | 姿态调整 Attitude Adjustments | 4 | ✓ 完整 | ✗ |
| 6 | 结构展开 Structural Deployments | 4 | ⚠️ 50% | ✗ |
| 7 | 任务阶段 Mission Phases | 5 | ✓ 完整 | ✗ |
| 8 | 异常事件 Anomalies | 2 | ✓ 完整 | ✗ |

---

## 🔗 类别关联关系

### 强关联 (⭐⭐⭐)
- 轨道机动 ↔ 在轨交互
- 在轨交互 ↔ 非合作活动
- 结构展开 ↔ 任务阶段

### 中等关联 (⭐⭐)
- 轨道机动 ↔ 任务阶段
- 在轨交互 ↔ 碰撞解体
- 非合作活动 ↔ 碰撞解体
- 姿态调整 ↔ 轨道机动
- 异常事件 ↔ 姿态调整

### 弱关联 (⭐)
- 姿态调整 ↔ 在轨交互
- 异常事件 ↔ 轨道机动
- 任务阶段 ↔ 姿态调整

---

## 🎨 可视化图表说明

### 图表1: 事件分类网络图 (改进版) ⭐ 推荐
**文件**: `event_taxonomy_network_v2.png`

- ✨ 青绿色调，视觉效果更佳
- 🎯 三层架构：核心-二级-外围
- 🔢 29个子类别节点示例
- 🌐 中英文双语标注
- 📊 完整统计信息展示

### 图表2: 分布对比图
**文件**: `event_distribution_comparison.png`

- 左图：论文定义的事件分布（饼图）
- 右图：代码实现的模块数量（柱状图）

---

## ⚡ 关键指标速览

```
论文定义规模：    8 大类 → 33 子类
代码实现进度：    7 大类 → 23 模块 (70%)
Benchmark规模：   1 场景 (3% 覆盖)

实现率最高：      Attitude Adjustments (100%)
                Mission Phases (100%)
                On-orbit Interactions (100%)
                Anomalies (100%)

实现率最低：      Collision & Fragmentation (33%)
                Structural Deployments (50%)
```

---

## 🚀 后续建议

### 高优先级 🔴
1. **扩充 Benchmark 数据集**
   - 目标：至少 **66 个场景**（每个子类别2个）
   - 重点：轨道机动、非合作活动、碰撞事件

### 中优先级 🟡
2. **补全代码实现**
   - Collision & Fragmentation Events (需增加2个模块)
   - Structural Deployments (需增加2个模块)

### 次优先级 🟢
3. **增加复合场景**
   - 跨类别场景（如"碰撞规避机动"）
   - 多步骤推理任务
   - 对抗性欺骗场景

---

## 📖 详细报告

完整的统计分析、类别说明、覆盖率分析和关键发现，请参阅 **[README.md](README.md)**。

---

## 🛠️ 使用方法

### 重新生成统计数据
```bash
python analyze_events.py
```

### 重新生成可视化图表
```bash
# 生成原始版图表
python visualize_events.py

# 生成改进版网络图（推荐）
python visualize_network_v2.py
```

---

**生成日期**: 2026-01-09  
**项目**: AstroMind - 基于大语言模型的航天器行为推理基准测试  
**论文**: ICML 2025 Submission
