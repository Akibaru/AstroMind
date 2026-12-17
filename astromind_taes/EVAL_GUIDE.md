# AstroMind-TAES v2.1 API evaluation / API 评测

在仓库根目录运行下列命令；读取既有 `data/dev`、`data/test`、`data/real_tle`，不重新生成数据。所有 API 密钥仅从配置中的 `api_key_env` 环境变量读取。无需安装新依赖。

Run from the repository root. The harness reads the existing frozen datasets; it does not regenerate them. Keys come only from the environment variable named by each model's `api_key_env`. No new packages are required.

## Environment / 环境

PowerShell（交互输入不会写入命令历史；只设置本次选择的提供商）：

```powershell
$env:PYTHONPATH = '.;D:\Workspace\AstroMind\.deps\astromind_v2'
$evalSecret = Read-Host 'SiliconFlow API key' -AsSecureString
$env:SILICONFLOW_API_KEY = [System.Net.NetworkCredential]::new('', $evalSecret).Password
Remove-Variable evalSecret
```

Bash（依赖已在环境中可用；Windows Python 的 `PYTHONPATH` 使用分号）：

```bash
export PYTHONPATH='.;D:\Workspace\AstroMind\.deps\astromind_v2'
read -r -s -p 'SiliconFlow API key: ' SILICONFLOW_API_KEY
export SILICONFLOW_API_KEY
printf '\n'
```

其他配置项使用 `OPENROUTER_API_KEY`、`DEEPSEEK_API_KEY`、`DASHSCOPE_API_KEY`、`OPENAI_API_KEY`。按同样方式输入，或由既有密钥管理器注入；不要将值写入 YAML、脚本、版本库或日志。For other providers, populate those named variables through the same hidden-input pattern or your existing secret manager.

## Quickstart / 快速开始

1. **预算预检 / Budget preview.** 此命令完全离线、无需密钥，也不发 HTTP 请求：

   ```powershell
   python -m astromind_taes.eval_api run --config astromind_taes/eval_config.example.yaml --split dev --max-families 7 --dry-run
   ```

   输出精确的待执行调用数、本地 `tokens.token_count` 输入 token 估计、最大输出 token 总量，以及密钥环境变量是否已设置。估计使用本地 `cl100k_base`，不含提供商特有封装、缓存折扣及重试费用；并非金额报价或账单。Multiply estimated input/output usage by your provider's current rates to estimate cost. Resume changes the number of pending calls.

2. **Dev smoke / 开发集冒烟。** 七个确定性分层 family 覆盖全部七种 archetype，保留所选 family 的所有任务和变体。先预检一个模型，再移除 `--dry-run` 发起真实计费请求：

   ```powershell
   python -m astromind_taes.eval_api run --config astromind_taes/eval_config.example.yaml --models siliconflow-qwen3-8b --arms FULL,FULL_LOOP,FULL_CONTROL --split dev --max-families 7 --dry-run
   python -m astromind_taes.eval_api run --config astromind_taes/eval_config.example.yaml --models siliconflow-qwen3-8b --arms FULL,FULL_LOOP,FULL_CONTROL --split dev --max-families 7
   ```

3. **Full test / 完整测试集。** 固定配置后进行测试；不再传 `--max-families`。下例运行两个模型的全部六个 arm；每个模型按自己的 `concurrency` 并发。Only select providers whose environment variables and account access are ready.

   ```powershell
   python -m astromind_taes.eval_api run --config astromind_taes/eval_config.example.yaml --models siliconflow-qwen3-8b,siliconflow-qwen3-32b --split test --dry-run
   python -m astromind_taes.eval_api run --config astromind_taes/eval_config.example.yaml --models siliconflow-qwen3-8b,siliconflow-qwen3-32b --split test
   ```

4. **Resume / 续跑。** 重复同一命令会跳过已完成的 `item_id`。附加 `--retry-errors` 仅重做 `api_error`、`timeout`；有效响应及 JSON 格式失败不会为了提高分数而重试。模型、请求设置、并发数、超时、重试策略及 harness 文件哈希均固定；任何一项变更均须使用新的运行目录。Use a fresh runs directory when changing the model, request settings, concurrency, timeout, retry policy, or harness code; preserve prior raw attempts for audit.

5. **Classical baselines and aggregation / 经典基线与汇总。** 两项经典基线完全离线；汇总直接调用原有 `scoring.score()`：

   ```powershell
   python -m astromind_taes.eval_api baselines --split test --out astromind_taes/runs/test/baselines
   python -m astromind_taes.eval_api score-run --runs-dir astromind_taes/runs --split test --out astromind_taes/runs/test/summary
   ```

   导出 `summary.json`、`summary_table.csv`、`SUMMARY.md`。For dev results, replace `test` with `dev`. `--runs-dir` changes run storage; `--data-dir` selects an existing dataset root containing split directories.

## Arms and interpretation / 实验组与解释

| Arm | Input / 输入 | Intervention / 处理 |
| --- | --- | --- |
| `FULL` | `prompt_full` | Standard system prompt / 标准提示 |
| `CTX_ONLY` | `prompt_ctx_only` | Context only / 仅上下文 |
| `OBS_ONLY` | `prompt_obs_only` | Observations only / 仅观测 |
| `Q_ONLY` | `prompt_q_only` | Question only / 仅问题 |
| `FULL_LOOP` | `prompt_full` | Four-step physics scaffold / 四步物理推理指导 |
| `FULL_CONTROL` | `prompt_full` | Neutral active control / 中性长度对照 |

`FULL_LOOP` 显式覆盖用户提示中的仅 JSON 输出限制，要求在最终 JSON 前依次写出四步物理推理过程：(1) 解析观测、单位及 1σ 不确定度；(2) 去趋势、识别显著信号并列明控制方程；(3) 定量计算并对硬上下文阈值核验、将软声明视为不可信；(4) 交叉检查物理一致性并在末行输出有效 JSON。`FULL_CONTROL` 同样覆盖仅 JSON 限制、允许自由写出同等长度提示下的推理过程，但不指定物理步骤或核验清单，以区分结构化物理推理与通用 CoT / 提示长度效应。二者均在单次 API 调用内完成，非多轮追加预算。

`FULL`、`FULL_LOOP` 与 `FULL_CONTROL` 必须具有相同的 `model_id`、`temperature`、`max_tokens`、`extra_body`。Matched budget means the same requested generation ceiling and options, not equal realized tokens, native reasoning effort consumed, or money spent. `FULL_CONTROL` uses neutral unstructured CoT instructions within ±15 local tokens of the loop prompt, and `score-run` reports both `FULL_LOOP-FULL` and `FULL_LOOP-FULL_CONTROL` paired family-clustered CIs. Provider-native thinking is independently controlled by `extra_body`, consistently across arms. `--allow-unmatched-budget` explicitly permits experimental overrides; such comparisons must not be reported as matched-budget evidence.

所有解析失败、超时和 API 错误均保留在分母。`score-run` 使用所选完整 split 的条目分母，缺失响应按未答处理；冒烟结果不应当作完整 split 的能力结论。报告包括四条件评分、家族聚类配对 bootstrap 的 loop/control 差值、声明一致/欺骗/无声明组准确率与一致减欺骗差值，以及解析、覆盖率、延迟和 token 诊断。The 95% CIs use 2,000 family-clustered replicates with the existing scorer's seed and methodology; missing contrasts are reported as unavailable.

规则基线运行 `oracle.solve(prompt_full)`，对应 `FULL` arm。浅层基线是仅使用展示的 tracking 摘要统计的 NumPy GBDT，针对 `intent`、`risk` 进行五折 family 分组 out-of-fold 评估；同一 family 的所有变体必须处于同一折。This is a within-split diagnostic baseline, **not** a dev-trained held-out test generalization result. Parameter tasks are outside the shallow model's scope and must not be compared as its supported tasks.

原始日志位于 `<runs_dir>/<split>/<model_slug>/<arm>.jsonl`，含可见回答、可选原生 reasoning、解析结果、用量、响应模型和时间；`run_meta.json` 固定请求设置、系统提示和数据 manifest 哈希及 Git commit。API 别名和后端可能变化，报告应保留 requested/response model IDs、可用的 `system_fingerprint` 及这些元数据。Do not reuse a results directory for a different dataset or experiment configuration.

## Provider references / 提供商参考

Template endpoints and model IDs were checked against primary documentation on 2026-11-24. Availability and regional catalogs can change; confirm your account supports the selected model before a paid smoke run.

- [OpenRouter Qwen3 32B](https://openrouter.ai/qwen/qwen3-32b): `qwen/qwen3-32b`; backend routing is pinned in the example.
- [DeepSeek Chat Completions](https://api-docs.deepseek.com/api/create-chat-completion/): current `deepseek-v4-pro`, explicit thinking options; temperature is ignored in native thinking mode.
- [SiliconFlow Chat Completions](https://docs.siliconflow.com/en/api-reference/chat-completions/chat-completions): `Qwen/Qwen3-8B`, `Qwen/Qwen3-32B`, and `enable_thinking`.
- [Aliyun Model Studio deployment API](https://www.alibabacloud.com/help/en/model-studio/model-deployment-quick-start): Beijing-compatible endpoint; choose endpoint and model access matching your key's region.
- [OpenAI GPT-4.1 snapshot](https://developers.openai.com/api/docs/models/gpt-4.1) and [deprecation schedule](https://developers.openai.com/api/docs/deprecations): this compatible snapshot is scheduled to retire **2027-01-14**. The template records this limitation; choose a supported model with compatible request parameters for later experiments.

Offline verification / 离线验证：

```powershell
python -m pytest astromind_taes/tests
Get-FileHash astromind_taes/data/test/manifest.json, astromind_taes/data/test/records.jsonl -Algorithm SHA256
```

在运行前后比较上述 SHA-256；冻结的测试数据应逐字节一致。Compare the two hashes before and after evaluation; the frozen test data must remain byte-for-byte unchanged.
