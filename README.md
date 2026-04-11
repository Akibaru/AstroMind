# AstroMind

**AstroMind: A High-Fidelity Benchmark for Spacecraft Behavior Reasoning Based on Large Language Models**

首个面向航天器行为推理的高保真大语言模型评测基准

---

## Overview / 概述

Understanding why a spacecraft maneuvers—rather than simply *that* it did—is an increasingly important problem for space domain awareness as Earth orbits grow crowded and contested. AstroMind is a physics-grounded benchmark designed to close that gap. It draws on high-fidelity astrodynamics simulations and real observational constraints, converting them into verifiable reasoning problems across three task types: **intent inference**, **maneuver parameter estimation**, and **threat assessment**.

理解航天器为何机动——而非仅仅检测到机动本身——对于日益拥挤和对抗性增强的空间态势感知而言至关重要。AstroMind 是基于高保真轨道动力学仿真与真实观测约束构建的物理驱动基准，将航天事件转化为三类可验证推理任务：**意图推断**、**机动参数估计**和**威胁评估**。

Each scenario includes realistic sensing noise and multi-source textual intelligence at varying reliability levels. Evaluation metrics capture both semantic correctness and quantitative consistency under physical constraints.

---

## Dataset Structure / 数据集结构

The benchmark contains **133 scenarios** and **399 questions** across **8 categories** and **29 subcategories**, grounded in 74+ historical space incidents.

基准共包含 **133 个场景**、**399 道题目**，覆盖 **8 大类别**、**29 个子类**，基于 74+ 个历史航天事件构建。

Task type breakdown: 66 intent-inference | 241 parameter-estimation | 92 threat-assessment  
题目类型分布：66 意图推断 | 241 参数估计 | 92 威胁评估

| Category / 类别 | Scenarios | Questions | Subcategories |
|---|---|---|---|
| **Orbital Maneuvers** / 轨道机动 | 18 | 54 | Collision Avoidance, Orbit Raising, Constellation Deployment, Orbit Transfer, Station-keeping |
| **On-orbit Interactions** / 在轨交互 | 20 | 60 | Rendezvous, Docking, Formation Flight, Separation |
| **Non-cooperative Activities** / 非合作行为 | 25 | 75 | Rendezvous & Proximity Ops, On-orbit Capture, Payload Manipulation, Kinetic ASAT, EVA |
| **Collision & Fragmentation** / 碰撞与解体 | 5 | 15 | Collision Events, Fragmentation Events |
| **Attitude Adjustments** / 姿态调整 | 20 | 60 | Earth-pointing, Inertial-pointing, Target Tracking, Momentum Management |
| **Structural Deployments** / 结构展开 | 10 | 30 | Component Deployment, Satellite Separation |
| **Mission Phases** / 任务阶段 | 25 | 75 | LEOP, On-orbit Testing, Operational, Extended Mission, Deorbiting |
| **Anomalies** / 异常故障 | 10 | 30 | Subsystem Failures, Environment-induced Faults |

---

## Four-Tier Framework / 四层框架

```
┌─────────────────────────────────────────────────────────────┐
│  Tier 4: Evaluation and Metrics / 评估与度量                 │
│  Accuracy · Relative Error · HSNE · LLM-as-Judge            │
├─────────────────────────────────────────────────────────────┤
│  Tier 3: Scenario Abstraction and Task Construction          │
│  场景抽象与问题构建  (Background · Observation · Q&A)         │
├─────────────────────────────────────────────────────────────┤
│  Tier 2: Synthetic Data Generation / 数据生成                │
│  74+ Historical Events · Observation Noise · Multi-source   │
├─────────────────────────────────────────────────────────────┤
│  Tier 1: Dynamics Simulation and Observational Data          │
│  动力学仿真层  (Poliastro · J2 · Cowell's Method)            │
└─────────────────────────────────────────────────────────────┘
```

---

## Benchmark Results / 评测结果

Results on 399 questions across 9 models (zero-shot).  
以下为 9 个模型在零样本条件下的评测结果（133 场景 × 3 题）。

| Model | Intent Acc. | Threat Acc. | Param Median RE | Parsed N | Logic | Physics | Completeness |
|---|---|---|---|---|---|---|---|
| **Qwen3 (32B)** | **67.74%** | 49.38% | 0.0046 | 111/241 | 4.12 | 3.87 | 3.80 |
| **GPT-OSS (20B)** | 64.62% | 59.09% | 0.0096 | **136/241** | **4.40** | **4.25** | **4.12** |
| **QwQ (32B)** | 56.25% | **66.67%** | **0.0000** | 60/241 | 3.73 | 3.56 | 3.57 |
| Gemma-3 (27B) | 56.92% | 46.74% | 0.8511 | 135/241 | 3.73 | 3.21 | 3.39 |
| DeepSeek-R1 (8B) † | 50.00% | 50.00% | 0.9999 | 5/241 | 2.92 | 2.66 | 2.40 |
| Qwen3 (8B) | 38.10% | 45.45% | 0.0498 | 85/241 | 3.39 | 3.04 | 2.89 |
| Gemma-3 (4B) | 25.76% | 26.09% | 0.9999 | 115/241 | 2.61 | 1.93 | 2.43 |
| Llama-3 (8B) | 19.70% | 18.48% | 0.9931 | 125/241 | 2.51 | 1.71 | 2.07 |
| Mistral-v0.1 (7B) | 13.64% | 19.57% | 0.9984 | 99/241 | 2.40 | 1.74 | 1.88 |

> **Param Median RE**: Median relative error on parameter-estimation items (lower is better).  
> **Parsed N**: Number of parseable scalar answers extracted from 241 parameter-estimation items.  
> **Logic / Physics / Completeness**: LLM-as-Judge scores on a 1–5 scale (logical coherence, physical soundness, reasoning completeness).  
> † DeepSeek-R1 (8B) produced parseable outputs on only 5/241 parameter items.

### Impact of Reasoning Loop on 8B Models / 推理环对 8B 模型的影响

| Model | Intent (base → loop) | Threat (base → loop) | Median RE (base → loop) | Logic (base → loop) |
|---|---|---|---|---|
| Llama-3 (8B) | 19.70% → 21.21% | 18.48% → 28.26% | 0.9931 → 0.9966 | 2.51 → 2.54 |
| DeepSeek-R1 (8B) | 50.00% → 50.88% | 50.00% → 59.38% | 0.9999 → 0.0047 | 2.92 → 3.86 |
| Qwen3 (8B) | 38.10% → 38.46% | 45.45% → 44.71% | 0.0498 → 0.0157 | 3.39 → 3.44 |

---

## Quick Start / 快速上手

### Requirements / 依赖

```bash
pip install openai pandas tqdm
```

Requires access to a compatible LLM inference endpoint (Ollama local or SiliconFlow API).  
需要配置兼容的 LLM 推理接口（本地 Ollama 或 SiliconFlow API）。

### Run Benchmark / 运行评测

```bash
# Run multi-model benchmark (standard)
python src/run_benchmark_multi_model.py

# Run with reasoning loop
python src/run_benchmark_multi_model_loop.py

# Grade responses with LLM-as-Judge (HSNE protocol)
python src/batch_astromind_eval.py

# Export results by model
python src/export_results_by_model.py
```

### Results Output / 结果输出

```
exported_results/
├── export_<model>.json          # Raw model responses
├── export_<model>_eval.csv      # Graded metrics (HSNE)
└── export_<model>_report.txt    # Summary statistics
```

---

## Repository Structure / 仓库结构

```
AstroMind/
├── src/
│   ├── Anomalies/
│   ├── Attitude_Adjustments/
│   ├── Collision_and_Fragmentation_Events/
│   ├── Mission_Phases/
│   ├── Non-cooperative_Activities/
│   ├── On-orbit_Interactions/
│   ├── Orbital_Maneuvers/
│   ├── Structural_Deployments/
│   ├── simulation/                   # Astrodynamics simulation scripts
│   ├── batch_astromind_eval.py       # HSNE evaluation pipeline
│   ├── run_benchmark_multi_model.py
│   ├── run_benchmark_multi_model_loop.py
│   └── export_results_*.py
├── data/                             # Sample benchmark tasks
├── exported_results/                 # Evaluation outputs (standard)
├── exported_results_loop/            # Evaluation outputs (reasoning loop)
├── docs/                             # Design docs & satellite descriptions
└── README.md
```

---

## Citation / 引用

```bibtex
@article{astromind2025,
  title   = {AstroMind: A High-Fidelity Benchmark for Spacecraft Behavior Reasoning
             Based on Large Language Models},
  year    = {2025},
  note    = {Preprint}
}
```

> Full citation will be updated upon publication. / 完整引用格式将在论文发表后更新。

---

## License / 许可证

This project is released under the [MIT License](LICENSE).
