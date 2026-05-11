<div align="center">

<h1>AstroMind</h1>

<p><strong>基于大语言模型的航天器行为推理高保真评测基准</strong></p>

<p>首个面向航天器行为推理的高保真大语言模型评测基准。</p>

<p>
  <a href="README.md"><img src="https://img.shields.io/badge/English-README-blue?style=for-the-badge" alt="English README"></a>
  <a href="README.zh-CN.md"><img src="https://img.shields.io/badge/%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-README-red?style=for-the-badge" alt="简体中文 README"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License: MIT"></a>
</p>

<p>
  <img src="Banner.png" alt="AstroMind banner" width="95%">
</p>

</div>

---

## 🚀 概述

理解航天器为何机动，而非仅仅检测到机动本身，对于日益拥挤和对抗性增强的空间态势感知而言至关重要。AstroMind 是基于高保真轨道动力学仿真与真实观测约束构建的物理驱动基准，将航天事件转化为三类可验证推理任务：**意图推断**、**机动参数估计**和**威胁评估**。

每个场景都包含真实感测噪声，以及可靠性水平不同的多源文本情报。评测指标同时衡量语义正确性，以及物理约束下的定量一致性。

## 🧩 数据集结构

基准共包含 **133 个场景**、**399 道题目**，覆盖 **8 大类别**、**29 个子类**，基于 74+ 个历史航天事件构建。

题目类型分布：66 道意图推断 | 241 道参数估计 | 92 道威胁评估

<p align="center">
  <img src="AstroMind-Paper/figure/readme/taxonomy.png" alt="AstroMind 航天器行为层次分类图" width="95%">
</p>

| 类别 | 场景数 | 题目数 | 子类 |
|---|---:|---:|---|
| **轨道机动** | 18 | 54 | 避碰、轨道抬升、星座部署、轨道转移、轨道维持 |
| **在轨交互** | 20 | 60 | 交会、对接、编队飞行、分离 |
| **非合作行为** | 25 | 75 | 交会与近距离操作、在轨捕获、载荷操作、动能反卫星、舱外活动 |
| **碰撞与解体** | 5 | 15 | 碰撞事件、解体事件 |
| **姿态调整** | 20 | 60 | 对地定向、惯性定向、目标跟踪、动量管理 |
| **结构展开** | 10 | 30 | 部件展开、卫星分离 |
| **任务阶段** | 25 | 75 | 发射与早期运行、在轨测试、业务运行、延寿任务、离轨 |
| **异常故障** | 10 | 30 | 子系统故障、环境诱发故障 |

<p align="center">
  <img src="AstroMind-Paper/figure/dist.png" alt="AstroMind 基准场景分布" width="85%">
</p>

## 🏗️ 框架

AstroMind 采用从轨道动力学仿真到 LLM 任务评分的四层流程。该框架生成物理真值，引入观测不确定性与多源情报，构造结构化推理任务，并用任务指标和推理质量评分评估模型回答。

<p align="center">
  <img src="AstroMind-Paper/figure/readme/framework.png" alt="AstroMind 四层框架" width="95%">
</p>

## 🔁 推理环

推理环是面向物理一致回答的迭代式推理脚手架。它解析显式与隐式约束，规划适用公式，执行带单位检查的逐步计算，并在输出前进行物理合理性反思。

<p align="center">
  <img src="AstroMind-Paper/figure/readme/reasoning-loop.png" alt="AstroMind 推理环架构" width="95%">
</p>

## 📊 评测结果

以下为 9 个模型在零样本条件下、399 道题目上的评测结果。

<p align="center">
  <img src="AstroMind-Paper/figure/readme/intent-results.png" alt="意图推断准确率与模型参数规模关系" width="80%">
</p>

| 模型 | 意图准确率 | 威胁准确率 | 参数中位相对误差 | 可解析数 | 逻辑 | 物理 | 完整性 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Qwen3 (32B)** | **67.74%** | 49.38% | 0.0046 | 111/241 | 4.12 | 3.87 | 3.80 |
| **GPT-OSS (20B)** | 64.62% | 59.09% | 0.0096 | **136/241** | **4.40** | **4.25** | **4.12** |
| **QwQ (32B)** | 56.25% | **66.67%** | **0.0000** | 60/241 | 3.73 | 3.56 | 3.57 |
| Gemma-3 (27B) | 56.92% | 46.74% | 0.8511 | 135/241 | 3.73 | 3.21 | 3.39 |
| DeepSeek-R1 (8B) | 50.00% | 50.00% | 0.9999 | 5/241 | 2.92 | 2.66 | 2.40 |
| Qwen3 (8B) | 38.10% | 45.45% | 0.0498 | 85/241 | 3.39 | 3.04 | 2.89 |
| Gemma-3 (4B) | 25.76% | 26.09% | 0.9999 | 115/241 | 2.61 | 1.93 | 2.43 |
| Llama-3 (8B) | 19.70% | 18.48% | 0.9931 | 125/241 | 2.51 | 1.71 | 2.07 |
| Mistral-v0.1 (7B) | 13.64% | 19.57% | 0.9984 | 99/241 | 2.40 | 1.74 | 1.88 |

> **参数中位相对误差**：参数估计题目的中位相对误差，越低越好。
> **可解析数**：从 241 道参数估计题中成功抽取到可解析标量答案的数量。
> **逻辑 / 物理 / 完整性**：基于 LLM-as-Judge 的 1-5 分评分，分别衡量逻辑一致性、物理合理性和推理完整性。
> DeepSeek-R1 (8B) 在 241 道参数估计题中只有 5 道输出可解析结果。

<p align="center">
  <img src="AstroMind-Paper/figure/readme/capability-profile.png" alt="代表性模型的多维能力画像" width="75%">
</p>

<p align="center">
  <img src="AstroMind-Paper/figure/readme/reasoning-comparison.png" alt="推理型模型的任务准确率与推理质量对比" width="75%">
</p>

### 推理环对 8B 模型的影响

| 模型 | 意图（基础 -> 推理环） | 威胁（基础 -> 推理环） | 中位相对误差（基础 -> 推理环） | 逻辑（基础 -> 推理环） |
|---|---:|---:|---:|---:|
| Llama-3 (8B) | 19.70% -> 21.21% | 18.48% -> 28.26% | 0.9931 -> 0.9966 | 2.51 -> 2.54 |
| DeepSeek-R1 (8B) | 50.00% -> 50.88% | 50.00% -> 59.38% | 0.9999 -> 0.0047 | 2.92 -> 3.86 |
| Qwen3 (8B) | 38.10% -> 38.46% | 45.45% -> 44.71% | 0.0498 -> 0.0157 | 3.39 -> 3.44 |

<p align="center">
  <img src="AstroMind-Paper/figure/readme/loop-impact.png" alt="推理环对 8B 模型的混合影响" width="95%">
</p>

## ⚡ 快速上手

### 依赖

```bash
pip install openai pandas tqdm
```

AstroMind 需要配置兼容的 LLM 推理接口，例如本地 Ollama 或 SiliconFlow API。

### 运行评测

```bash
# 运行多模型标准评测
python src/run_benchmark_multi_model.py

# 运行带推理环的评测
python src/run_benchmark_multi_model_loop.py

# 使用 LLM-as-Judge 按 HSNE 协议评分
python src/batch_astromind_eval.py

# 按模型导出结果
python src/export_results_by_model.py
```

### 结果输出

```text
exported_results/
|-- export_<model>.json          # 原始模型回答
|-- export_<model>_eval.csv      # 评分指标（HSNE）
`-- export_<model>_report.txt    # 汇总统计
```

## 📁 仓库结构

```text
AstroMind/
|-- src/
|   |-- Anomalies/
|   |-- Attitude_Adjustments/
|   |-- Collision_and_Fragmentation_Events/
|   |-- Mission_Phases/
|   |-- Non-cooperative_Activities/
|   |-- On-orbit_Interactions/
|   |-- Orbital_Maneuvers/
|   |-- Structural_Deployments/
|   |-- simulation/                   # 轨道动力学仿真脚本
|   |-- batch_astromind_eval.py       # HSNE 评估流程
|   |-- run_benchmark_multi_model.py
|   |-- run_benchmark_multi_model_loop.py
|   `-- export_results_*.py
|-- data/                             # 示例评测任务
|-- exported_results/                 # 标准评测输出
|-- exported_results_loop/            # 推理环评测输出
|-- docs/                             # 设计文档与卫星描述
|-- README.md                         # 英文 README
`-- README.zh-CN.md                   # 简体中文 README
```

## 📚 引用

```bibtex
@article{astromind2025,
  title   = {AstroMind: A High-Fidelity Benchmark for Spacecraft Behavior Reasoning
             Based on Large Language Models},
  year    = {2025},
  note    = {Preprint}
}
```

> 完整引用格式将在论文发表后更新。

## 📄 许可证

本项目基于 [MIT License](LICENSE) 发布。
