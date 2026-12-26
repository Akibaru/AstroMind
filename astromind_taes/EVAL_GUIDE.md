# AstroMind-TAES v2.1 Evaluation Guide / 评测指南

Run all commands from the repository root (`AstroMind/`). The evaluation suite reads the frozen datasets under `astromind_taes/data/{dev,test,real_tle}` without mutating them. API keys are read exclusively from the environment variables named in `api_key_env`—never hardcode keys in YAML files, scripts, or logs.

在仓库根目录运行下列命令；评测脚本只读读取 `astromind_taes/data/{dev,test,real_tle}` 冻结数据集，绝不修改原数据。所有 API 密钥仅从环境变量读取。

---

## 1. Environment Setup / 环境配置

```bash
pip install numpy pydantic pyyaml scipy tiktoken requests pytest
```

**PowerShell** (hidden interactive key entry / 隐藏输入密钥，不留命令历史):

```powershell
$env:PYTHONPATH = '.'
$evalSecret = Read-Host 'SiliconFlow API key' -AsSecureString
$env:SILICONFLOW_API_KEY = [System.Net.NetworkCredential]::new('', $evalSecret).Password
Remove-Variable evalSecret
```

**Bash**:

```bash
export PYTHONPATH='.'
read -r -s -p 'SiliconFlow API key: ' SILICONFLOW_API_KEY
export SILICONFLOW_API_KEY
printf '\n'
```

Supported environment variables across `eval_config.yaml` / `eval_config.example.yaml`: `SILICONFLOW_API_KEY`, `DEEPSEEK_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY`, `DASHSCOPE_API_KEY`, `OPENAI_API_KEY`.

---

## 2. Primary Benchmark & Modality / CoT Arms (`eval_api.py`)

1. **Offline budget & token preview / 离线 Token 预算预检** (zero HTTP calls, uses local verified `cl100k_base`):

   ```powershell
   python -m astromind_taes.eval_api run --config astromind_taes/eval_config.example.yaml --split dev --max-families 7 --dry-run
   ```

2. **Full test evaluation / 完整测试集评测** (`N = 1,360` frozen items):

   ```powershell
   python -m astromind_taes.eval_api run --config astromind_taes/eval_config.yaml --models deepseek-flash,sf-qwen3-14b --arms FULL,FULL_CONTROL,FULL_LOOP --split test
   ```

   Re-running the same command automatically resumes skipped completed items; add `--retry-errors` to retry only transient `api_error` / `timeout` rows (never `invalid_json` or `truncated`).

3. **Deterministic physics oracle, 5-fold family-grouped GBDT baseline, & run scoring / 经典基线与汇总评分**:

   ```powershell
   python -m astromind_taes.eval_api baselines --split test --out astromind_taes/runs/test/baselines
   python -m astromind_taes.eval_api score-run --runs-dir astromind_taes/runs --split test --out astromind_taes/runs/test/summary
   ```

| Arm | Prompt Input | System Intervention |
| --- | --- | --- |
| `FULL` | `prompt_full` | Direct JSON-only output / 标准直接输出 JSON |
| `OBS_ONLY` | `prompt_obs_only` | Tracking data + question only / 仅轨道观测 |
| `CTX_ONLY` | `prompt_ctx_only` | Hard governance + operator notice only / 仅文本上下文 |
| `Q_ONLY` | `prompt_q_only` | Question schema prior only / 仅问题先验 |
| `FULL_LOOP` | `prompt_full` | Four-step physics reasoning trace before JSON / 四步物理推理 |
| `FULL_CONTROL` | `prompt_full` | Length-matched neutral CoT control ($\pm 15$ tokens) / 等长自由推理对照 |

---

## 3. Within-Item False-Notice Counterfactuals, Real TLEs, & `Tool × CoT` (`counterfactual_eval.py`)

`counterfactual_eval.py` runs within-item operator-notice counterfactuals (editing only the `Soft claim:` line while holding orbital tracks, hard authorizations, and ground truth fixed: `NO_CLAIM`, `TRUE_CLAIM`, `FALSE_CLAIM`), evaluates the 10-case (`20`-item) historical public TLE check (`real_tle`), and runs the deterministic kinematic preprocessor arms (`FULL_TOOL`, `TOOL_CONTROL`, `TOOL_LOOP`):

```powershell
# Offline dry-run check of counterfactual & preprocessor arms
python -m astromind_taes.counterfactual_eval --config astromind_taes/eval_config.yaml --dry-run

# Evaluate historical public TLE benchmark (Shorten et al. maneuvers + CelesTrak debris)
python -m astromind_taes.real_tle_bench
```

- **`FULL_TOOL`**: Appends the deterministic prompt-only orbital preprocessor block (`kinematic_tool_summary(prompt_full)`, zero access to latent simulation state) with direct JSON output.
- **`TOOL_CONTROL` / `TOOL_LOOP`**: Pairs the deterministic orbital preprocessor with brief free-form CoT (`TOOL_CONTROL`) or four-step structured CoT (`TOOL_LOOP`).

---

## 4. Local 4-Bit (`Q4_K_M`) Onboard Risk-Triage Check (`quant_risk_eval.py`)

Evaluates local 4-bit quantized `qwen3:14b` (`Q4_K_M`) via Ollama on the `N = 320` frozen `risk` items under `TOOL_CONTROL` (`temperature = 0.0`, `max_tokens = 2048`, `think = false`):

```powershell
# Offline checksum & prompt verification (zero network calls)
python -m astromind_taes.quant_risk_eval --dry-run

# Run full 320-item 4-bit evaluation against local Ollama daemon
python -m astromind_taes.quant_risk_eval --ollama-url http://127.0.0.1:11434 --model qwen3:14b
```

---

## 5. Blind 72-Slot HSNE Explanation Audit (`hsne_judge.py`)

Builds the stratified 72-slot blind human/judge explanation audit packet and runs multi-family automated HSNE judges (`judge_config.yaml` for non-thinking judges, `judge_config_thinking.yaml` for physics-recomputing thinking verifiers):

```powershell
python -m astromind_taes.hsne_judge --config astromind_taes/judge_config.example.yaml --dry-run
```

---

## 6. Frozen Dataset Integrity Check / 数据集哈希完整性校验

```powershell
python -m pytest astromind_taes/tests -q
Get-FileHash astromind_taes/data/test/records.jsonl, astromind_taes/resources/cl100k_base.tiktoken -Algorithm SHA256
```

Expected SHA-256 digests:
- `astromind_taes/data/test/records.jsonl`: `5512a878415f6aa88789c07224af359905c110862f06dd88040cc0cbd3f39392`
- `astromind_taes/resources/cl100k_base.tiktoken`: `223921b76ee99bde995b7ff738513eef100fb51d18c93597a113bcffe865b2a7`
