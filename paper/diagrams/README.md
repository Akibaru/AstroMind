# AstroMind 航天器事件类型统计分析报告

## 一、概述

本报告统计并分析了 AstroMind 项目中航天器事件类型在论文定义、代码实现和 benchmark 数据中的分布情况及关联关系。

## 二、数据来源

1. **论文定义**：`paper/main.tex` 中第 255-260 行定义的分层事件分类体系
2. **代码实现**：`src/` 目录下各模块的实际实现
3. **Benchmark 数据**：`data/benchmark_tasks/` 中的测试场景

## 三、统计结果

### 3.1 论文中定义的事件分类体系

根据论文，AstroMind 构建了一个**层次化的航天器行为分类体系**，包含：

- **8 大主类别**
- **33 个精细子类别**

#### 主类别及子类数量分布：

| 主类别 | 子类数量 | 占比 |
|--------|----------|------|
| **轨道机动 (Orbital Maneuvers)** | 5 | 15.2% |
| **在轨交互 (On-orbit Interactions)** | 4 | 12.1% |
| **非合作活动 (Non-cooperative Activities)** | 6 | 18.2% |
| **碰撞与解体 (Collision and Fragmentation Events)** | 3 | 9.1% |
| **姿态调整 (Attitude Adjustments)** | 4 | 12.1% |
| **结构展开 (Structural Deployments)** | 4 | 12.1% |
| **任务阶段 (Mission Phases)** | 5 | 15.2% |
| **异常事件 (Anomalies)** | 2 | 6.1% |
| **总计** | **33** | **100%** |

#### 详细子类别列表：

**1. 轨道机动 (Orbital Maneuvers) - 5个子类**
   - Station-keeping（轨道保持）
   - Orbit Raising/Lowering（轨道抬升/降低）
   - Plane Changes（平面变换）
   - Phasing（相位调整）
   - Transfer Maneuvers（转移机动）

**2. 在轨交互 (On-orbit Interactions) - 4个子类**
   - Rendezvous & Proximity Operations (RPO)（交会与接近操作）
   - Docking（对接）
   - Formation Flight（编队飞行）
   - Separation/Deployment（分离/部署）

**3. 非合作活动 (Non-cooperative Activities) - 6个子类**
   - RPO (Surveillance)（监视型RPO）
   - Kinetic ASAT（动能反卫星）
   - Co-orbital ASAT（共轨反卫星）
   - Payload Manipulation（载荷操纵）
   - On-orbit Capture（在轨捕获）
   - Extravehicular Activities（舱外活动）

**4. 碰撞与解体 (Collision and Fragmentation Events) - 3个子类**
   - Collision（碰撞）
   - Disintegration（解体）
   - Debris Generation（碎片生成）

**5. 姿态调整 (Attitude Adjustments) - 4个子类**
   - Earth-pointing（地球指向）
   - Inertial-pointing（惯性指向）
   - Target Tracking（目标跟踪）
   - Momentum Management（动量管理）

**6. 结构展开 (Structural Deployments) - 4个子类**
   - Solar Panel Deployment（太阳能板展开）
   - Antenna Deployment（天线展开）
   - Component Deployment（组件部署）
   - Satellite Separation（卫星分离）

**7. 任务阶段 (Mission Phases) - 5个子类**
   - Launch and Early Orbit（发射与早期轨道）
   - On-orbit Testing（在轨测试）
   - Operational（运营阶段）
   - Extended Mission（延寿任务）
   - Deorbiting（离轨）

**8. 异常事件 (Anomalies) - 2个子类**
   - Subsystem Failures（子系统故障）
   - Environment-induced Faults（环境诱发故障）

### 3.2 代码中的实现情况

代码在 `src/` 目录下实现了 **7 大类别，共 23 个模块**：

| 代码分类 | 模块数量 | 实现率 |
|----------|----------|--------|
| Anomalies | 2 | 100% |
| Attitude_Adjustments | 4 | 100% |
| Collision_and_Fragmentation_Events | 1 | 33% |
| Mission_Phases | 5 | 100% |
| Non-cooperative_Activities | 5 | 83% |
| On-orbit_Interactions | 4 | 100% |
| Structural Deployments | 2 | 50% |
| **总计** | **23** | **70%** |

**注意**：代码中缺少 `Orbital_Maneuvers` 的直接实现（在单独目录中）。

### 3.3 Benchmark 数据分布

当前 benchmark 数据集包含：
- **总任务数**: 1 个场景
- **覆盖类型**: 轨道机动事件

**分布明细**：
- 轨道机动事件: 1 次 (100%)

> ⚠️ **注意**: Benchmark 数据集规模较小，需要扩展更多场景以覆盖所有事件类型。

## 四、类别之间的关联关系

基于航天任务的逻辑关系，主要类别之间存在以下关联：

### 强关联（关联强度 = 3）
1. **轨道机动 ↔ 在轨交互**  
   许多在轨交互任务（如 RPO、对接）都需要精确的轨道机动作为前提

2. **在轨交互 ↔ 非合作活动**  
   非合作活动中的监视、捕获等操作本质上是特殊的在轨交互

3. **结构展开 ↔ 任务阶段**  
   结构展开（如太阳能板、天线）是任务不同阶段的关键节点

### 中等关联（关联强度 = 2）
- 轨道机动 ↔ 任务阶段
- 在轨交互 ↔ 碰撞与解体
- 非合作活动 ↔ 碰撞与解体
- 姿态调整 ↔ 轨道机动
- 异常事件 ↔ 姿态调整

### 弱关联（关联强度 = 1）
- 姿态调整 ↔ 在轨交互
- 异常事件 ↔ 轨道机动
- 任务阶段 ↔ 姿态调整

## 五、覆盖率分析

### 5.1 论文与代码的对比
- **论文定义但代码未完整实现的类别**:
  - Collision and Fragmentation Events（仅实现33%）
  - Structural Deployments（仅实现50%）
  
- **代码实现但论文未强调的扩展**:
  - 无（代码实现均基于论文定义）

- **两者重叠**:
  - Anomalies ✓
  - Attitude Adjustments ✓
  - Mission Phases ✓
  - Non-cooperative Activities ✓
  - On-orbit Interactions ✓
  - Structural Deployments（部分）

### 5.2 Benchmark 覆盖率

| 事件类型 | 论文定义 | 代码实现 | Benchmark覆盖 |
|----------|----------|----------|--------------|
| 轨道机动 | ✓ (5子类) | ⚠️ (单独目录) | ✓ (1场景) |
| 在轨交互 | ✓ (4子类) | ✓ (4模块) | ✗ |
| 非合作活动 | ✓ (6子类) | ✓ (5模块) | ✗ |
| 碰撞与解体 | ✓ (3子类) | ⚠️ (1模块) | ✗ |
| 姿态调整 | ✓ (4子类) | ✓ (4模块) | ✗ |
| 结构展开 | ✓ (4子类) | ⚠️ (2模块) | ✗ |
| 任务阶段 | ✓ (5子类) | ✓ (5模块) | ✗ |
| 异常事件 | ✓ (2子类) | ✓ (2模块) | ✗ |

**Benchmark 覆盖率**: 12.5% (1/8 主类别)
**Benchmark 场景饱和度**: 3.0% (1/33 子类别)

## 六、可视化图表说明

### 图表1：事件分类体系关系网络图（原始版）
- **文件**: `event_taxonomy_network.png`
- **说明**: 
  - 大圆圈代表 8 个主类别，大小与子类数量成正比
  - 小圆圈展示典型子类别示例
  - 连线表示类别间的逻辑关联，粗细代表关联强度
  - 颜色区分不同领域（机动、交互、攻防、阶段等）

### 图表1.5：事件分类体系关系网络图（改进版）⭐
- **文件**: `event_taxonomy_network_v2.png`
- **说明**:
  - **配色方案**: 采用青绿色调（Turquoise），更接近示例图的视觉风格
  - **三层架构**: 
    - 核心类别（轨道机动、在轨交互、非合作活动）- 大圆圈
    - 二级类别（姿态调整、任务阶段、碰撞解体）- 中等圆圈
    - 外围类别（结构展开、异常事件）- 小圆圈
  - **子类别展示**: 包含 29 个具体子类别的小节点示例
  - **关联网络**: 连线粗细表示类别间的强、中、弱关联
  - **双语标注**: 中英文对照，便于国际交流
  - **统计信息**: 右上角数据框展示论文定义、代码实现和 benchmark 的完整统计

### 图表2：事件类型分布对比图
- **文件**: `event_distribution_comparison.png`
- **说明**:
  - 左图：论文定义的事件类型分布（饼图）
  - 右图：代码实现的模块数量对比（柱状图）
  - 通过颜色匹配可快速识别论文定义与代码实现的对应关系

## 七、关键发现

1. **体系完整性**: 论文定义了包含8大类33个子类的完整航天器行为分类体系，涵盖从常规操作到高风险对抗活动的全谱场景

2. **实现进度**: 代码实现覆盖了70%的子类别（23/33），其中 Anomalies、Attitude Adjustments、Mission Phases 和 On-orbit Interactions 达到100%实现

3. **数据缺口**: Benchmark 数据集需要大幅扩展，当前仅覆盖1个场景，建议至少为每个子类别创建2-3个典型场景

4. **优先级建议**:
   - **高优先级**: 补充 Orbital Maneuvers 的更多场景（Station-keeping、Phasing等）
   - **中优先级**: 添加 Non-cooperative Activities 场景（RPO Surveillance、ASAT等战略任务）
   - **次优先级**: 扩展 Collision/Fragmentation 和 Structural Deployments 的代码实现

5. **类别关联**: 
   - 轨道机动、在轨交互、非合作活动形成核心三角关系
   - 任务阶段与结构展开强关联，是时间维度的关键节点
   - 异常事件作为突发因素，与多个类别存在弱-中等关联

## 八、总结

AstroMind 的事件分类体系设计科学合理，覆盖了航天器行为分析的所有主要维度。当前代码实现进度良好（70%），但 benchmark 数据集亟需扩充，以充分验证模型在不同事件类型下的推理能力。

建议后续工作重点：
1. 将 benchmark 规模扩大至至少 **66 个场景**（每个子类别 2个场景）
2. 补全 Collision/Fragmentation 和 Structural Deployments 的代码实现
3. 增加跨类别的复合场景（如"碰撞规避机动"同时涉及轨道机动和碰撞事件）

---

**生成时间**: 2026-01-09  
**分析工具**: `analyze_events.py`, `visualize_events.py`  
**数据文件**: `event_statistics.json`
