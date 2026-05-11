# AstroMind

[![English](https://img.shields.io/badge/English-README-blue?style=for-the-badge)](README.md)
[![简体中文](https://img.shields.io/badge/%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-README-red?style=for-the-badge)](README.zh-CN.md)

**AstroMind: A High-Fidelity Benchmark for Spacecraft Behavior Reasoning Based on Large Language Models**

The first high-fidelity LLM benchmark for spacecraft behavior reasoning.

---

## Overview

Understanding why a spacecraft maneuvers, rather than simply *that* it did, is an increasingly important problem for space domain awareness as Earth orbits grow crowded and contested. AstroMind is a physics-grounded benchmark designed to close that gap. It draws on high-fidelity astrodynamics simulations and real observational constraints, converting them into verifiable reasoning problems across three task types: **intent inference**, **maneuver parameter estimation**, and **threat assessment**.

Each scenario includes realistic sensing noise and multi-source textual intelligence at varying reliability levels. Evaluation metrics capture both semantic correctness and quantitative consistency under physical constraints.

---

## Dataset Structure

The benchmark contains **133 scenarios** and **399 questions** across **8 categories** and **29 subcategories**, grounded in 74+ historical space incidents.

Task type breakdown: 66 intent-inference | 241 parameter-estimation | 92 threat-assessment

| Category | Scenarios | Questions | Subcategories |
|---|---:|---:|---|
| **Orbital Maneuvers** | 18 | 54 | Collision Avoidance, Orbit Raising, Constellation Deployment, Orbit Transfer, Station-keeping |
| **On-orbit Interactions** | 20 | 60 | Rendezvous, Docking, Formation Flight, Separation |
| **Non-cooperative Activities** | 25 | 75 | Rendezvous & Proximity Ops, On-orbit Capture, Payload Manipulation, Kinetic ASAT, EVA |
| **Collision & Fragmentation** | 5 | 15 | Collision Events, Fragmentation Events |
| **Attitude Adjustments** | 20 | 60 | Earth-pointing, Inertial-pointing, Target Tracking, Momentum Management |
| **Structural Deployments** | 10 | 30 | Component Deployment, Satellite Separation |
| **Mission Phases** | 25 | 75 | LEOP, On-orbit Testing, Operational, Extended Mission, Deorbiting |
| **Anomalies** | 10 | 30 | Subsystem Failures, Environment-induced Faults |

---

## Four-Tier Framework

```text
+-------------------------------------------------------------+
| Tier 4: Evaluation and Metrics                              |
| Accuracy, Relative Error, HSNE, LLM-as-Judge                 |
+-------------------------------------------------------------+
| Tier 3: Scenario Abstraction and Task Construction           |
| Background, Observation, Q&A                                 |
+-------------------------------------------------------------+
| Tier 2: Synthetic Data Generation                            |
| 74+ Historical Events, Observation Noise, Multi-source Intel |
+-------------------------------------------------------------+
| Tier 1: Dynamics Simulation and Observational Data           |
| Poliastro, J2, Cowell's Method                               |
+-------------------------------------------------------------+
```

---

## Benchmark Results

Results on 399 questions across 9 models in a zero-shot setting.

| Model | Intent Acc. | Threat Acc. | Param Median RE | Parsed N | Logic | Physics | Completeness |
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

> **Param Median RE**: Median relative error on parameter-estimation items. Lower is better.
> **Parsed N**: Number of parseable scalar answers extracted from 241 parameter-estimation items.
> **Logic / Physics / Completeness**: LLM-as-Judge scores on a 1-5 scale for logical coherence, physical soundness, and reasoning completeness.
> DeepSeek-R1 (8B) produced parseable outputs on only 5/241 parameter items.

### Impact of the Reasoning Loop on 8B Models

| Model | Intent (base -> loop) | Threat (base -> loop) | Median RE (base -> loop) | Logic (base -> loop) |
|---|---:|---:|---:|---:|
| Llama-3 (8B) | 19.70% -> 21.21% | 18.48% -> 28.26% | 0.9931 -> 0.9966 | 2.51 -> 2.54 |
| DeepSeek-R1 (8B) | 50.00% -> 50.88% | 50.00% -> 59.38% | 0.9999 -> 0.0047 | 2.92 -> 3.86 |
| Qwen3 (8B) | 38.10% -> 38.46% | 45.45% -> 44.71% | 0.0498 -> 0.0157 | 3.39 -> 3.44 |

---

## Quick Start

### Requirements

```bash
pip install openai pandas tqdm
```

AstroMind requires access to a compatible LLM inference endpoint, such as local Ollama or the SiliconFlow API.

### Run Benchmark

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

### Results Output

```text
exported_results/
|-- export_<model>.json          # Raw model responses
|-- export_<model>_eval.csv      # Graded metrics (HSNE)
`-- export_<model>_report.txt    # Summary statistics
```

---

## Repository Structure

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
|   |-- simulation/                   # Astrodynamics simulation scripts
|   |-- batch_astromind_eval.py       # HSNE evaluation pipeline
|   |-- run_benchmark_multi_model.py
|   |-- run_benchmark_multi_model_loop.py
|   `-- export_results_*.py
|-- data/                             # Sample benchmark tasks
|-- exported_results/                 # Evaluation outputs (standard)
|-- exported_results_loop/            # Evaluation outputs (reasoning loop)
|-- docs/                             # Design docs and satellite descriptions
|-- README.md                         # English README
`-- README.zh-CN.md                   # Simplified Chinese README
```

---

## Citation

```bibtex
@article{astromind2025,
  title   = {AstroMind: A High-Fidelity Benchmark for Spacecraft Behavior Reasoning
             Based on Large Language Models},
  year    = {2025},
  note    = {Preprint}
}
```

> Full citation will be updated upon publication.

---

## License

This project is released under the [MIT License](LICENSE).
