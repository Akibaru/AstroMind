<div align="center">

<h1>AstroMind</h1>

<p><strong>基于大语言模型的物理约束航天器行为推理诊断基准</strong></p>

<p>
  <a href="README.md"><img src="https://img.shields.io/badge/English-README-blue?style=for-the-badge" alt="English README"></a>
  <a href="README.zh-CN.md"><img src="https://img.shields.io/badge/%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-README-red?style=for-the-badge" alt="简体中文 README"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License: MIT"></a>
</p>

<p>
  <img src="https://img.shields.io/badge/冻结测试集-1%2C360_题-0f766e?style=flat-square" alt="1,360 Frozen Test Items">
  <img src="https://img.shields.io/badge/真实历史_TLE_校验-10_个事件_(20_题)-1d4ed8?style=flat-square" alt="10 Real TLE Events">
  <img src="https://img.shields.io/badge/自动化发布门控-G1--G12_全通过-15803d?style=flat-square" alt="12 Release Gates">
  <img src="https://img.shields.io/badge/离线单测-全程断网校验-7c3aed?style=flat-square" alt="Offline Tests">
</p>

<p>
  <img src="Banner.png" alt="AstroMind banner" width="95%">
</p>

</div>

---

## 🚀 概述

在日益拥挤与博弈加剧的近地及地球同步轨道环境中，空间态势感知（Space Domain Awareness, SDA）不仅需要检测轨道机动脉冲，更需要在**算力受限的星上处理器**与**地面自托管服务器**之间，对含噪平均轨道根数进行机动反演、结合空间管控规则完成行为归因，并甄别未经核实的运营方文本通告。

**AstroMind（`v2.1`，位于 [`astromind_taes/`](astromind_taes/)）** 是一个完全离线、确定性、经轨道动力学严格校验的诊断评测基准，旨在阻断单模态捷径、精准剖析大模型在航天动力学反演与规则推理耦合任务中的能力边界：

- **可观测性界定的共享输入对比场景族（`1,360` 道冻结测试题 + `408` 道开发题）**：将 $8 \times 29$ 空间作战条令行为谱系投射至被动外部监视（地基或天基）可观测边界，通过按物理不可逆性排序的规则级联收敛为 **11 类外部可辨识行为**、**7 类四变体对比原型**（`140` 个场景族 $\times$ `4` 个兄弟变体 = `560` 个变体）。兄弟变体之间共享逐字节一致的轨道观测序列（`Same-P`）或完全相同的授权记录（`Same-C`），确保单靠轨道或单靠文本均无法走捷径（纯文本条件下家族全对率为 `0.00%`）。
- **八阶数值积分物理校验与真实历史公开 TLE 检验**：内置自包含圆轨道 Gauss 摄动 + $J_2$ 长期项 + 指数大气阻力引擎，经八阶 `DOP853` 数值积分独立核验（40 组 LEO/GEO 分层算例切向误差 $\le 0.357\%$、法向误差 $\le 0.068\%$），通过 **12 道自动化发布门控（`G1`–`G12`）** 与 37 层信噪比分段控制，并配套 **10 个真实历史公开 TLE 事件（`20` 道题）** 校验（涵盖 Shorten 等标注机动序列与 CelesTrak Iridium 33 / Cosmos 2251 解体碎片编目）。
- **“感知—反演解耦”与虚假通告脆弱性诊断**：对跨 5 大模型家族的 10 个大模型进行 100% 覆盖率评测发现，直接输出的开源模型最高能精确定位 `75.3%` 的点火时刻与推力轴向，但仅有 $\le 2.5\%$ 能正确反演 Gauss $\Delta v$ 量级；而开源推理旗舰（`DeepSeek-V4-Pro`）虽在未截断题目上取得 `100%` 准确率（`1,132/1,132`），却有 `16.8%`（`228/1,360`）因在纯文本空间死算轨道代数而耗尽 16K Token 预算截断。在固定轨道与硬授权条件下，看似合理的虚假运营方通告使全部 8 个直接输出模型一致性掉点（`-3.6` 至 `-11.5 pp`），而显式物理核验推理可将定向翻转率从 `27.2%` 压降至 `2.3%`。
- **星地协同神经符号分工与 4-Bit 星上风险初筛**：将仅依赖提示词观测的确定性轨道运动学预处理器与简短推理结合（`TOOL_CONTROL`），可将可自托管地面服务器模型 `DeepSeek-Flash` 的总准确率从 `37.35%` 提升至 **`97.35%`**（均值 `373` Tokens，中位延迟 `2.05 s`）。同一配置下，紧凑型 `Qwen3-14B` 模型虽在 11 类细粒度行为归因上受限于 `50.00%`，却能在全精度（风险准确率 **`92.19%`**，`HIGH` 高危召回 **`79/80` [`98.8%`]**，25 处误差中 23 处为保守上调）与本地 **4-bit `Q4_K_M` 量化**（风险准确率 **`85.00%`**，高危召回 **`75/80` [`93.8%`]**）下实现稳健保守风险初筛，自然契合“星上风险初筛调度 + 地面细粒度归因”的分层架构。
- **双航天专家校准的 72 题盲审 HSNE 解释审计**：与两位独立航天领域专家（$\kappa_w = 0.684\text{--}0.792$）盲审对标表明，非思考型大模型裁判存在严重的宽容偏置（对答错样本给出 `38.9%–61.1%` 虚假放行），而具备独立物理重算能力的思考型裁判可达到专家级核验精度（$\kappa_w = 0.795$，答错样本放行率 `11.1%` [`2/18`]，与人类专家共识完全一致）。

<p align="center">
  <img src="docs/readme/v2_teaser_stack.png" alt="AstroMind 四层概念架构" width="72%">
</p>

---

## 🧩 基准架构与对比场景族设计

<p align="center">
  <img src="docs/readme/v2_taxonomy_boundary.png" alt="空间条令行为分类谱系与被动外部监视可观测边界" width="95%">
</p>

<p align="center">
  <img src="docs/readme/v2_architecture_example.png" alt="AstroMind 系统架构与共享输入兄弟变体示例" width="95%">
</p>

### 七类四变体对比场景原型（`冻结测试集：140 个场景族 / 560 个变体 / 1,360 道题`）

| 原型代号 | 原型分组 | 物理与管控耦合机制 | 四变体真值行为标签（$V_1$–$V_4$） | 行为题 | 参数题 | 风险题 |
|---|---|---|---|---:|---:|---:|
| **`GEO-PROX`** | 综合耦合型 | GEO 经度漂移逼近 + 双边交会授权核验（含 `Same-P` 与 `Same-C`） | `NONCOOP_RPO`, `COOP_RENDEZVOUS`, `STATION_KEEPING`, `NO_MANEUVER` | 80 | 80 | 80 |
| **`LEO-PHASE`** | 综合耦合型 | LEO 星座调相机动与邻星轨位授权核验（含 `Same-P` 与 `Same-C`） | `NONCOOP_RPO`, `RELOCATION`, `STATION_KEEPING`, `NO_MANEUVER` | 80 | 80 | 80 |
| **`LEO-CAM`** | 综合耦合型 | 点火时刻与有效交会预警窗口（$P_c \ge 10^{-4}$ / TCA 前窗口）核验 | `COLLISION_AVOIDANCE`, `STATION_KEEPING`, `NO_MANEUVER`, `STATION_KEEPING` | 80 | 80 | 0 |
| **`LEO-PLANE`** | 综合耦合型 | 升交点法向倾角脉冲（$N\pm$）+ $J_2$ 升交点赤经长期漂移干扰项 | `PLANE_CHANGE`, `STATION_KEEPING`, `PLANE_CHANGE`, `NO_MANEUVER` | 80 | 80 | 80 |
| **`FRAG-CAT`** | 综合耦合型 | 共面解体碎片编目周期离散度（$\Delta P$）与有效释放清单核验 | `SATELLITE_SEPARATION`, `FRAGMENTATION`, `FRAGMENTATION`, `NO_MANEUVER` | 80 | 0 | 80 |
| **`GEO-DISP`** | 物理控制型 | GEO 坟墓轨道抬升（$\ge h_{\text{GEO}} + 250\,\text{km}$）与轨位重定位辨析 | `DISPOSAL`, `RELOCATION`, `STATION_KEEPING`, `NO_MANEUVER` | 80 | 80 | 0 |
| **`LEO-ALT`** | 物理控制型 | LEO 轨道抬升 / 受控离轨（$h_p < 300\,\text{km}$） / 磁暴阻力暴涨辨析 | `ORBIT_RAISING`, `DISPOSAL`, `STATION_KEEPING`, `NO_MANEUVER` | 80 | 80 | 0 |
| **合计（7 类）** | **5 综合 / 2 控制** | **11 类规则可辨识行为（每类原型 $20\text{ 族} \times 4\text{ 变体}$）** | **共 1,360 道冻结测试题** | **560** | **480** | **320** |

---

## 📊 核心评测结果

### 1. 主基准 10 模型评测结果（`N = 1,360` 冻结测试集，含截断严格分母）

<p align="center">
  <img src="docs/readme/v2_main_results.png" alt="主测试集 10 模型综合评测与四阶段机动反演漏斗" width="95%">
</p>

| 模型 | 推理模式 | 总准确率 (%) | 家族全对 (%) | 行为归因 (%) | 参数总评 (%) | 非机动特异度 TNR (%) | MCC | 时段+轴向定位 (%) | $\Delta v$ 反演 (%) | 策略风险 (%) | 虚假通告偏移 $\Delta_{\text{CF}}$ (pp) | 截断数 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Physics Oracle（规则解算）** | 确定性物理 | 100.00 | 100.00 | 100.00 | 100.00 | 100.0 | +1.00 | 100.0 | 100.0 | 100.00 | +0.0 | 0 |
| **GBDT（五折家族交叉）** | 浅层机器学习 | 77.95 | 15.00 | 79.82 | — | — | — | — | — | 74.69 | +0.0 | 0 |
| **Gemini-3.8-Flash** | 闭源 / 原生思考 | **100.00** | **100.00** | **100.00** | **100.00** | 100.0 | +1.00 | **100.0** | **100.0** | **100.00** | —（0% 采信） | 0 |
| **DeepSeek-V4-Pro** | 开源 / 原生思考 | 83.24 | 68.82 | 98.39 | 54.37 | 100.0 | +0.37 | 39.2 | 39.2 | **100.00** | —（0% 采信） | 228 |
| **DeepSeek-Flash** | 开源 / 直接输出 | 37.35 | 4.71 | 45.36 | 9.38 | 35.0 | +0.20 | 14.4 | 0.8 | 65.31 | **-10.1** | 67 |
| **Kimi-K2.6** | 开源 / 直接输出 | 32.72 | 0.59 | 42.50 | 8.96 | 29.2 | +0.26 | **75.3** | 2.2 | 51.25 | **-4.5** | 78 |
| **Qwen2.5-72B-Instruct** | 开源 / 直接输出 | 31.10 | 0.29 | 39.46 | 7.92 | 24.2 | +0.44 | 49.2 | 2.5 | 51.25 | **-7.6** | 0 |
| **Qwen3-32B** | 开源 / 直接输出 | 30.88 | 1.76 | 28.57 | 15.00 | 55.8 | +0.57 | 31.7 | 1.4 | 58.75 | **-11.2** | 0 |
| **Qwen2.5-7B-Instruct** | 开源 / 直接输出 | 30.07 | 0.00 | 23.21 | 24.79 | 99.2 | +0.13 | 0.3 | 0.0 | 50.00 | **-3.6** | 0 |
| **Qwen3-14B** | 开源 / 直接输出 | 29.63 | 0.59 | 28.21 | 17.29 | 69.2 | +0.52 | 4.4 | 0.0 | 50.62 | **-6.7** | 0 |
| **GLM-4-9B-0414** | 开源 / 直接输出 | 26.62 | 0.00 | 23.21 | 14.37 | 57.5 | +0.45 | 1.9 | 0.0 | 50.94 | **-5.3** | 0 |
| **GLM-4-32B-0414** | 开源 / 直接输出 | 24.78 | 0.29 | 30.89 | 0.00 | 0.0 | +0.00 | 40.8 | 0.0 | 51.25 | **-11.5** | 0 |

### 2. 模态消融、虚假通告反事实与星地协同神经符号分工

<p align="center">
  <img src="docs/readme/v2_ablations_false_notice.png" alt="四条件模态消融与单题固定物理虚假通告反事实实验" width="95%">
</p>

<p align="center">
  <img src="docs/readme/v2_neuro_symbolic_triage.png" alt="运动学预处理器 x 推理脚手架跨模型规模增益" width="95%">
</p>

| 部署层级与系统配置 | 总准确率 (%) | 家族全对 (%) | 行为归因 (%) | 参数总评 (%) | 风险准确率 (%) | `HIGH` 高危召回率 | `HIGH` 精确率 / 误报率 | 平均输出 Tokens | 中位延迟 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **地面纯思考旗舰参照**（`DeepSeek-V4-Pro`, `FULL`） | 83.24 | 68.82 | 98.39 | 54.37 | 100.00 | — | — | 7,774 | 91.71 s |
| **地面自托管基线**（`DeepSeek-Flash`, `FULL`） | 37.35 | 4.71 | 45.36 | 9.38 | 65.31 | — | — | 341 | 1.34 s |
| **地面自托管 + `TOOL_CONTROL`**（轨道预处理 + 简短 CoT） | **97.35** | **90.29** | **94.11** | **99.38** | **100.00** | **100.0%** (`80/80`) | **100.0%** / `0.0%` | **373** | **2.05 s** |
| **星上紧凑 14B 基线**（`Qwen3-14B`, `FULL`） | 29.63 | 0.59 | 28.21 | 17.29 | 50.62 | 75.0% (`60/80`) | 38.2% / 40.4% | 62 | 7.21 s |
| **星上紧凑 14B + `TOOL_CONTROL`**（全精度） | **76.69** | **51.18** | 50.00 | **97.50** | **92.19** | **98.8%** (`79/80`) | **97.5%** / **`0.8%`** | 265 | 11.55 s |
| **星上紧凑 14B + `TOOL_CONTROL`**（本地 **4-Bit `Q4_K_M`**） | — | — | — | — | **85.00** | **93.8%** (`75/80`) | **72.8%** / `11.7%` | 267 | — |

---

## ⚡ 快速上手（`astromind_taes` v2.1）

### 1. 环境安装与完全离线校验

所有轨道动力学传播、12 道发布门控（`G1`–`G12`）、确定性规则解算器与主评分流程均支持 **100% 离线运行**（`pytest` 会话级自动阻断一切外部 Socket 与 DNS 请求）：

```bash
pip install numpy pydantic pyyaml scipy tiktoken requests pytest
```

```powershell
$env:PYTHONPATH = '.'
$env:PYTHONDONTWRITEBYTECODE = '1'

# 运行完整离线单元测试与门控契约验证
python -m pytest astromind_taes/tests -q

# 校验冻结测试集 SHA-256 哈希（期望值：5512a878415f6aa88789c07224af359905c110862f06dd88040cc0cbd3f39392）
Get-FileHash astromind_taes/data/test/records.jsonl -Algorithm SHA256

# 离线核验 4-bit 星上风险初筛的 320 道提示词与哈希一致性（零网络请求）
python -m astromind_taes.quant_risk_eval --dry-run
```

### 2. 复现大模型评测与星地协同实验

所有 API 密钥仅从环境变量读取（`SILICONFLOW_API_KEY`、`DEEPSEEK_API_KEY`、`GEMINI_API_KEY`、`OPENROUTER_API_KEY`），完整参数说明见 [`astromind_taes/EVAL_GUIDE.md`](astromind_taes/EVAL_GUIDE.md)：

```powershell
# 1) 开发集离线 Token 预算预检（不发起任何 HTTP 请求）
python -m astromind_taes.eval_api run --config astromind_taes/eval_config.example.yaml --split dev --max-families 7 --dry-run

# 2) 运行确定性物理规则基线与五折家族分组 GBDT 基线
python -m astromind_taes.eval_api baselines --split test --out astromind_taes/runs/test/baselines

# 3) 运行主测试集与模态/CoT 对照组（FULL, OBS_ONLY, CTX_ONLY, Q_ONLY, FULL_CONTROL, FULL_LOOP）
python -m astromind_taes.eval_api run --config astromind_taes/eval_config.yaml --models deepseek-flash,sf-qwen3-14b --split test
python -m astromind_taes.eval_api score-run --runs-dir astromind_taes/runs --split test --out astromind_taes/runs/test/summary

# 4) 单题虚假通告反事实实验与确定性轨道预处理器实验（FULL_TOOL, TOOL_CONTROL）
python -m astromind_taes.counterfactual_eval --config astromind_taes/eval_config.yaml --dry-run

# 5) 10 个真实历史公开 TLE 事件（20 题）校验（Shorten 等机动集 + CelesTrak 碎片集）
python -m astromind_taes.real_tle_bench

# 6) 本地 Ollama 4-bit Q4_K_M 星上风险初筛实验（N = 320 道冻结风险题）
python -m astromind_taes.quant_risk_eval --ollama-url http://127.0.0.1:11434 --model qwen3:14b

# 7) 72 题盲审分层抽样 HSNE 多裁判解释质量校准
python -m astromind_taes.hsne_judge --config astromind_taes/judge_config.example.yaml --dry-run
```

---

## 📁 仓库目录结构

```text
AstroMind/
|-- astromind_taes/                  # AstroMind v2.1 核心诊断基准包
|   |-- config/defaults.yaml         # 物理常数、信噪比分段与场景原型主配置
|   |-- data/
|   |   |-- dev/                     # 冻结开发集（42 个场景族，408 题）
|   |   |-- test/                    # 冻结主测试集（140 个场景族，1,360 题）
|   |   |-- real_tle/                # 冻结真实历史公开 TLE 检验集（10 个事件，20 题）
|   |   |-- physics_checks.json      # 40 组 DOP853 八阶数值积分独立核验报告
|   |   `-- test_gates.json          # 12 道自动化发布门控（G1-G12）审计证书
|   |-- real_tle/raw/                # 公开历史 TLE 原始序列、机动标注与溯源哈希
|   |-- resources/                   # 经 SHA-256 校验的离线 cl100k_base 词表
|   |-- tests/                       # 全程断网的离线 pytest 契约测试集
|   |-- physics.py                   # 圆轨道 Gauss + J2 + 指数阻力引擎与 DOP853 校验器
|   |-- generate.py                  # 确定性四变体对比场景族生成器
|   |-- validation.py                # 12 道自动化发布门控（G1-G12）
|   |-- oracle.py                    # 仅依赖提示词输入的确定性物理与规则解算器
|   |-- scoring.py                   # 四阶段反演漏斗、双锚点 2.5-sigma 容差与家族自助法
|   |-- eval_api.py                  # 多提供商 OpenAI 兼容评测框架
|   |-- counterfactual_eval.py       # 虚假通告反事实与 Tool x CoT 预处理器评测
|   |-- quant_risk_eval.py           # 本地 4-bit (Q4_K_M) Ollama 星上风险初筛评测
|   |-- real_tle_bench.py            # 历史公开 TLE 评测构建与验证脚本
|   |-- hsne_judge.py                # 72 题盲审 HSNE 多裁判校准流水线
|   |-- README.md                    # 核心包与离线 CLI 规范说明
|   `-- EVAL_GUIDE.md                # API 与本地复现操作指南
|-- docs/readme/                     # 架构与实验结果配图
|-- src/, data/, exported_results*/  # AstroMind v1 早期探索版归档（向后兼容保留）
|-- README.md                        # 英文 README
`-- README.zh-CN.md                  # 简体中文 README
```

<details>
<summary><strong>📦 AstroMind v1 早期探索版归档（133 场景 / 399 题）</strong></summary>

早期探索版（v1）脚本与评测输出仍归档保留在 `src/`、`data/`、`exported_results/` 及 `exported_results_loop/` 目录下供向后兼容参考：

```bash
python src/run_benchmark_multi_model.py
python src/run_benchmark_multi_model_loop.py
python src/batch_astromind_eval.py
```

开展新实验与基准对比请统一使用上方的 **`astromind_taes/`（v2.1）**。

</details>

---

## 📚 引用

```bibtex
@misc{liu2026astromind,
  title  = {AstroMind: A Physics-Grounded Diagnostic Benchmark for Spacecraft Behavior Reasoning with Large Language Models},
  author = {Liu, Hao and Yang, Siyuan and Hu, Qinglei and Li, Dongyu},
  year   = {2026},
  note   = {Preprint}
}
```

## 📄 许可证

本项目基于 [MIT License](LICENSE) 开源发布。
