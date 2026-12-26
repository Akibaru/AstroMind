<div align="center">

<h1>AstroMind</h1>

<p><strong>A Physics-Grounded Diagnostic Benchmark for Spacecraft Behavior Reasoning with Large Language Models</strong></p>

<p>
  <a href="README.md"><img src="https://img.shields.io/badge/English-README-blue?style=for-the-badge" alt="English README"></a>
  <a href="README.zh-CN.md"><img src="https://img.shields.io/badge/%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-README-red?style=for-the-badge" alt="简体中文 README"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License: MIT"></a>
</p>

<p>
  <img src="https://img.shields.io/badge/Frozen_Test_Split-1%2C360_Items-0f766e?style=flat-square" alt="1,360 Frozen Test Items">
  <img src="https://img.shields.io/badge/Historical_TLE_Check-10_Real_Events_(20_Items)-1d4ed8?style=flat-square" alt="10 Real TLE Events">
  <img src="https://img.shields.io/badge/Release_Gates-G1--G12_Verified-15803d?style=flat-square" alt="12 Release Gates">
  <img src="https://img.shields.io/badge/Offline_Pytest-Socket--Blocked-7c3aed?style=flat-square" alt="Offline Tests">
</p>

<p>
  <img src="Banner.png" alt="AstroMind banner" width="95%">
</p>

</div>

---

## 🚀 Overview

Operational Space Domain Awareness (SDA) requires more than detecting orbital impulses: decision-support systems must invert noisy mean-element trajectories, apply doctrinal governance rules, and discount unverified operator notices across **compact onboard processors** and **self-hosted ground servers**.

**AstroMind (`v2.1`, [`astromind_taes/`](astromind_taes/))** is an offline, deterministic, physics-grounded diagnostic benchmark built to isolate coupled astrodynamics–governance reasoning from single-modality shortcuts:

- **Observability-Scoped Contrastive Families (`1,360` Frozen Test Items + `408` Dev Items):** Projects an $8 \times 29$ doctrinal SDA taxonomy through a passive external surveillance boundary (ground- or space-based) and an irreversibility-ordered rule cascade into **11 identifiable behavior classes** across **7 four-variant contrastive archetypes** (`140` families $\times$ `4` siblings = `560` variants). Sibling variants share byte-identical orbital tracks (`Same-P`) or identical authorization records (`Same-C`) so neither kinematics nor text alone determines the answer (`0.00%` family-exactness under text-only priors).
- **Verified Orbital Physics & Historical Public TLE Check:** Self-contained circular Gauss + secular $J_2$ + exponential drag engine verified against eighth-order `DOP853` numerical integration ($\le 0.357\%$ tangential, $\le 0.068\%$ normal error across 40 stratified LEO/GEO cases), governed by **12 automated release gates (`G1`–`G12`)** across 37 SNR strata, and paired with a **10-case (`20`-item) historical public TLE check** (Shorten et al. labeled maneuver archive + CelesTrak Iridium 33 and Cosmos 2251 breakup catalogs).
- **Perception–Inversion Decoupling & False-Notice Robustness:** Evaluating 10 LLMs across five model families (`100%` coverage, `0` API errors) reveals that direct open-weight models localize up to `75.3%` of burn epochs and thrust axes yet recover Gauss $\Delta v$ in $\le 2.5\%$ of maneuvers, whereas an open-weight reasoning flagship (`DeepSeek-V4-Pro`) solves `100%` of completed items (`1,132/1,132`) but exhausts its 16K-token budget on `16.8%` (`228/1,360`) performing text-space orbital arithmetic. Holding tracks and authorizations fixed, plausible false operator notices degrade every direct model (`-3.6` to `-11.5 pp`), a vulnerability largely neutralized when explicit reasoning cross-checks claims against orbital math (`27.2%` $\to$ `2.3%` targeted flips).
- **Space–Ground Neuro-Symbolic Division of Labor & 4-Bit Onboard Risk Triage:** Pairing a prompt-only deterministic orbital preprocessor with brief CoT (`TOOL_CONTROL`) lifts self-hostable `DeepSeek-Flash` from `37.35%` to **`97.35%`** (`373` mean tokens, `2.05 s` median latency). Under the same pairing, compact `Qwen3-14B` remains bounded on 11-class behavior (`50.00%`) yet achieves conservative risk screening across full precision (**`92.19%`** accuracy, **`79/80` [`98.8%`]** `HIGH`-risk recall, `23/25` errors conservative) and local 4-bit `Q4_K_M` quantization (**`85.00%`** accuracy, **`75/80` [`93.8%`]** `HIGH`-risk recall), naturally separating onboard triage from ground-based attribution.
- **Dual-Expert-Calibrated 72-Slot Blind HSNE Audit:** Blind calibration against two aerospace domain experts ($\kappa_w = 0.684\text{--}0.792$) exposes severe leniency bias in non-thinking LLM judges (`38.9%–61.1%` wrong-answer false passes) while validating a physics-recomputing thinking verifier ($\kappa_w = 0.795$, `11.1%` [`2/18`] matched wrong-answer passes).

<p align="center">
  <img src="docs/readme/v2_teaser_stack.png" alt="Conceptual Stack of AstroMind" width="72%">
</p>

---

## 🧩 Benchmark Architecture & Contrastive Design

<p align="center">
  <img src="docs/readme/v2_taxonomy_boundary.png" alt="Doctrinal SDA Taxonomy and Passive External Surveillance Observability Boundary" width="95%">
</p>

<p align="center">
  <img src="docs/readme/v2_architecture_example.png" alt="AstroMind Architecture and Contrastive Sibling Walkthrough" width="95%">
</p>

### Seven Four-Variant Contrastive Archetypes (`Test Split: 140 Families / 560 Variants / 1,360 Items`)

| Archetype | Group | Physical & Governance Mechanism | 4-Variant Ground-Truth Labels ($V_1$–$V_4$) | Beh. | Par. | Risk |
|---|---|---|---|---:|---:|---:|
| **`GEO-PROX`** | Integrated | GEO longitudinal drift + mutual RPO authorization (`Same-P` & `Same-C`) | `NONCOOP_RPO`, `COOP_RENDEZVOUS`, `STATION_KEEPING`, `NO_MANEUVER` | 80 | 80 | 80 |
| **`LEO-PHASE`** | Integrated | LEO phasing maneuver vs. neighbor slot authorization (`Same-P` & `Same-C`) | `NONCOOP_RPO`, `RELOCATION`, `STATION_KEEPING`, `NO_MANEUVER` | 80 | 80 | 80 |
| **`LEO-CAM`** | Integrated | Burn timing vs. active CDM conjunction window ($P_c \ge 10^{-4}$ / pre-TCA) | `COLLISION_AVOIDANCE`, `STATION_KEEPING`, `NO_MANEUVER`, `STATION_KEEPING` | 80 | 80 | 0 |
| **`LEO-PLANE`** | Integrated | Ascending-node normal kick ($N\pm$) + secular $J_2$ RAAN distractor | `PLANE_CHANGE`, `STATION_KEEPING`, `PLANE_CHANGE`, `NO_MANEUVER` | 80 | 80 | 80 |
| **`FRAG-CAT`** | Integrated | Co-planar breakup catalog dispersion ($\Delta P$) vs. active deployment manifest | `SATELLITE_SEPARATION`, `FRAGMENTATION`, `FRAGMENTATION`, `NO_MANEUVER` | 80 | 0 | 80 |
| **`GEO-DISP`** | Phys. Ctrl. | GEO graveyard perigee raise ($\ge h_{\text{GEO}} + 250\,\text{km}$) vs. drift relocation | `DISPOSAL`, `RELOCATION`, `STATION_KEEPING`, `NO_MANEUVER` | 80 | 80 | 0 |
| **`LEO-ALT`** | Phys. Ctrl. | LEO orbit raise / controlled deorbit ($h_p < 300\,\text{km}$) / storm drag | `ORBIT_RAISING`, `DISPOSAL`, `STATION_KEEPING`, `NO_MANEUVER` | 80 | 80 | 0 |
| **Total (7)** | **5 Integ. / 2 Ctrl.** | **11 rule-identifiable classes ($20\text{ families/archetype} \times 4\text{ variants}$)** | **1,360 frozen test items** | **560** | **480** | **320** |

---

## 📊 Key Experimental Results

### 1. Main Benchmark Evaluation (`N = 1,360` Frozen Test Items)

<p align="center">
  <img src="docs/readme/v2_main_results.png" alt="Main 10-LLM Evaluation Results and Four-Stage Maneuver Inversion Funnel" width="95%">
</p>

| Model | Regime | Overall (%) | Family-Exact (%) | Behavior (%) | Parameter (%) | Det. TNR (%) | MCC | Burn Loc+Dir (%) | $\Delta v$ Inv. (%) | Risk (%) | Beh. $\Delta_{\text{CF}}$ (pp) | Trunc. |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Physics Oracle (Rule)** | Deterministic | 100.00 | 100.00 | 100.00 | 100.00 | 100.0 | +1.00 | 100.0 | 100.0 | 100.00 | +0.0 | 0 |
| **GBDT (5-fold OOF)** | Shallow ML (`OBS`) | 77.95 | 15.00 | 79.82 | — | — | — | — | — | 74.69 | +0.0 | 0 |
| **Gemini-3.8-Flash** | Closed / Think | **100.00** | **100.00** | **100.00** | **100.00** | 100.0 | +1.00 | **100.0** | **100.0** | **100.00** | — (0% adopt) | 0 |
| **DeepSeek-V4-Pro** | Open / Think | 83.24 | 68.82 | 98.39 | 54.37 | 100.0 | +0.37 | 39.2 | 39.2 | **100.00** | — (0% adopt) | 228 |
| **DeepSeek-Flash** | Open / Direct | 37.35 | 4.71 | 45.36 | 9.38 | 35.0 | +0.20 | 14.4 | 0.8 | 65.31 | **-10.1** | 67 |
| **Kimi-K2.6** | Open / Direct | 32.72 | 0.59 | 42.50 | 8.96 | 29.2 | +0.26 | **75.3** | 2.2 | 51.25 | **-4.5** | 78 |
| **Qwen2.5-72B-Instruct** | Open / Direct | 31.10 | 0.29 | 39.46 | 7.92 | 24.2 | +0.44 | 49.2 | 2.5 | 51.25 | **-7.6** | 0 |
| **Qwen3-32B** | Open / Direct | 30.88 | 1.76 | 28.57 | 15.00 | 55.8 | +0.57 | 31.7 | 1.4 | 58.75 | **-11.2** | 0 |
| **Qwen2.5-7B-Instruct** | Open / Direct | 30.07 | 0.00 | 23.21 | 24.79 | 99.2 | +0.13 | 0.3 | 0.0 | 50.00 | **-3.6** | 0 |
| **Qwen3-14B** | Open / Direct | 29.63 | 0.59 | 28.21 | 17.29 | 69.2 | +0.52 | 4.4 | 0.0 | 50.62 | **-6.7** | 0 |
| **GLM-4-9B-0414** | Open / Direct | 26.62 | 0.00 | 23.21 | 14.37 | 57.5 | +0.45 | 1.9 | 0.0 | 50.94 | **-5.3** | 0 |
| **GLM-4-32B-0414** | Open / Direct | 24.78 | 0.29 | 30.89 | 0.00 | 0.0 | +0.00 | 40.8 | 0.0 | 51.25 | **-11.5** | 0 |

### 2. Modality Complementarity, False-Notice Counterfactuals, & Space–Ground Neuro-Symbolic Partitioning

<p align="center">
  <img src="docs/readme/v2_ablations_false_notice.png" alt="Cross-Modality Ablations and Within-Item False-Notice Counterfactuals" width="95%">
</p>

<p align="center">
  <img src="docs/readme/v2_neuro_symbolic_triage.png" alt="2x2 Tool x CoT Neuro-Symbolic Division of Labor Across Model Scales" width="95%">
</p>

| Deployment Tier & Configuration | Overall (%) | Family-Exact (%) | Behavior (%) | Parameter (%) | Risk Acc. (%) | `HIGH`-Risk Recall | `HIGH` Prec. / FPR | Mean Tokens | Median Latency |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Ground Pure-Thinking Ref.** (`DeepSeek-V4-Pro`, `FULL`) | 83.24 | 68.82 | 98.39 | 54.37 | 100.00 | — | — | 7,774 | 91.71 s |
| **Ground Self-Hostable Server** (`DeepSeek-Flash`, `FULL`) | 37.35 | 4.71 | 45.36 | 9.38 | 65.31 | — | — | 341 | 1.34 s |
| **Ground Self-Hostable + `TOOL_CONTROL`** (`Filter + CoT`) | **97.35** | **90.29** | **94.11** | **99.38** | **100.00** | **100.0%** (`80/80`) | **100.0%** / `0.0%` | **373** | **2.05 s** |
| **Onboard Compact 14B** (`Qwen3-14B`, `FULL`) | 29.63 | 0.59 | 28.21 | 17.29 | 50.62 | 75.0% (`60/80`) | 38.2% / 40.4% | 62 | 7.21 s |
| **Onboard Compact 14B + `TOOL_CONTROL`** (Full Precision) | **76.69** | **51.18** | 50.00 | **97.50** | **92.19** | **98.8%** (`79/80`) | **97.5%** / **`0.8%`** | 265 | 11.55 s |
| **Onboard Compact 14B + `TOOL_CONTROL`** (Local **4-Bit `Q4_K_M`**) | — | — | — | — | **85.00** | **93.8%** (`75/80`) | **72.8%** / `11.7%` | 267 | — |

---

## ⚡ Quick Start (`astromind_taes` v2.1)

### 1. Installation & Offline Verification

All physics propagation, dataset validation gates (`G1`–`G12`), deterministic oracle solving, and scoring execute **100% offline** (outgoing sockets and DNS are blocked during `pytest`):

```bash
pip install numpy pydantic pyyaml scipy tiktoken requests pytest
```

```powershell
$env:PYTHONPATH = '.'
$env:PYTHONDONTWRITEBYTECODE = '1'

# Run the offline unit & release-gate contract test suite
python -m pytest astromind_taes/tests -q

# Verify frozen test-split SHA-256 integrity (expected: 5512a878415f6aa88789c07224af359905c110862f06dd88040cc0cbd3f39392)
Get-FileHash astromind_taes/data/test/records.jsonl -Algorithm SHA256

# Verify 4-bit onboard risk-triage prompt & checksum parity offline (zero network calls)
python -m astromind_taes.quant_risk_eval --dry-run
```

### 2. Reproducing LLM Evaluations & Neuro-Symbolic Experiments

API keys are read strictly from environment variables (`SILICONFLOW_API_KEY`, `DEEPSEEK_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY`). See [`astromind_taes/EVAL_GUIDE.md`](astromind_taes/EVAL_GUIDE.md) for full options:

```powershell
# 1) Offline token & budget preview on dev split (no API calls)
python -m astromind_taes.eval_api run --config astromind_taes/eval_config.example.yaml --split dev --max-families 7 --dry-run

# 2) Deterministic prompt-only physics oracle & 5-fold family-grouped GBDT baselines
python -m astromind_taes.eval_api baselines --split test --out astromind_taes/runs/test/baselines

# 3) Main evaluation & modality / CoT arms (FULL, OBS_ONLY, CTX_ONLY, Q_ONLY, FULL_CONTROL, FULL_LOOP)
python -m astromind_taes.eval_api run --config astromind_taes/eval_config.yaml --models deepseek-flash,sf-qwen3-14b --split test
python -m astromind_taes.eval_api score-run --runs-dir astromind_taes/runs --split test --out astromind_taes/runs/test/summary

# 4) Within-item false-notice counterfactuals & deterministic kinematic preprocessor (FULL_TOOL, TOOL_CONTROL)
python -m astromind_taes.counterfactual_eval --config astromind_taes/eval_config.yaml --dry-run

# 5) 10-case (20-item) historical public TLE check (Shorten et al. maneuvers + CelesTrak breakup catalogs)
python -m astromind_taes.real_tle_bench

# 6) Local 4-bit Q4_K_M onboard risk-triage check via Ollama (N = 320 frozen risk items)
python -m astromind_taes.quant_risk_eval --ollama-url http://127.0.0.1:11434 --model qwen3:14b

# 7) Stratified 72-slot blind HSNE explanation judge pipeline
python -m astromind_taes.hsne_judge --config astromind_taes/judge_config.example.yaml --dry-run
```

---

## 📁 Repository Structure

```text
AstroMind/
|-- astromind_taes/                  # Primary AstroMind v2.1 diagnostic benchmark package
|   |-- config/defaults.yaml         # Master physical, SNR, and archetype configuration
|   |-- data/
|   |   |-- dev/                     # Frozen development split (42 families, 408 items)
|   |   |-- test/                    # Frozen primary test split (140 families, 1,360 items)
|   |   |-- real_tle/                # Frozen historical public TLE check (10 events, 20 items)
|   |   |-- physics_checks.json      # 40-case DOP853 numerical integration verification report
|   |   `-- test_gates.json          # Automated release gate (G1-G12) audit certificate
|   |-- real_tle/raw/                # Raw public TLE archives, maneuver labels, & provenance hashes
|   |-- resources/                   # Checksum-verified offline cl100k_base vocabulary
|   |-- tests/                       # Socket-blocked offline pytest suite
|   |-- physics.py                   # Circular Gauss + J2 + exponential drag & DOP853 verifier
|   |-- generate.py                  # Deterministic contrastive family generator
|   |-- validation.py                # 12 automated release gates (G1-G12)
|   |-- oracle.py                    # Prompt-only deterministic physics & governance solver
|   |-- scoring.py                   # Four-stage funnel, dual-anchor 2.5-sigma, & cluster bootstrap
|   |-- eval_api.py                  # Multi-provider OpenAI-compatible evaluation harness
|   |-- counterfactual_eval.py       # False-notice counterfactuals & Tool x CoT preprocessor arms
|   |-- quant_risk_eval.py           # Local 4-bit (Q4_K_M) Ollama onboard risk-triage evaluator
|   |-- real_tle_bench.py            # Historical public TLE benchmark builder & evaluator
|   |-- hsne_judge.py                # 72-slot blind HSNE multi-rater judge calibration harness
|   |-- README.md                    # Package & offline CLI specification
|   `-- EVAL_GUIDE.md                # Step-by-step API & local reproduction guide
|-- docs/readme/                     # Benchmark architecture & evaluation figures
|-- src/, data/, exported_results*/  # Legacy AstroMind v1 exploratory suite (preserved for archive)
|-- README.md                        # English README
`-- README.zh-CN.md                  # Simplified Chinese README
```

<details>
<summary><strong>📦 Legacy AstroMind v1 Archive (Exploratory 133-Scenario / 399-Question Suite)</strong></summary>

The initial exploratory v1 scripts and outputs remain archived under `src/`, `data/`, `exported_results/`, and `exported_results_loop/` for backward compatibility:

```bash
python src/run_benchmark_multi_model.py
python src/run_benchmark_multi_model_loop.py
python src/batch_astromind_eval.py
```

For all new evaluations, please use **`astromind_taes/` (v2.1)** above.

</details>

---

## 📚 Citation

```bibtex
@misc{liu2026astromind,
  title  = {AstroMind: A Physics-Grounded Diagnostic Benchmark for Spacecraft Behavior Reasoning with Large Language Models},
  author = {Liu, Hao and Yang, Siyuan and Hu, Qinglei and Li, Dongyu},
  year   = {2026},
  note   = {Preprint}
}
```

## 📄 License

This project is released under the [MIT License](LICENSE).
