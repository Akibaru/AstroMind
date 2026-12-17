# AstroMind-TAES v2.1

An offline, deterministic benchmark of eleven externally observable behavior classes across seven scenario archetypes. Read `SPEC_TAES.md` for the release contract and `REPORT.md` for measured verification and physical limitations.

Use the available offline dependencies and suppress bytecode outside this package:

```powershell
$env:PYTHONPATH='.;D:\Workspace\AstroMind\.deps\astromind_v2'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
python -m pytest astromind_taes/tests -q --junitxml=astromind_taes/data/pytest_results.xml
python -m astromind_taes release --split dev --n-per-archetype 6 --seed 20261123 --out astromind_taes/data/dev
python -m astromind_taes release --split dryrun --n-per-archetype 20 --seed 20261199 --out astromind_taes/data/dryrun_check
python -c "from astromind_taes.reporting import build_report; print(build_report())"
```

`release` generates a second tree in a fresh Python process, compares SHA-256 of **every** generated file, runs all twelve gates, and writes gate evidence and diagnostic tables beside the trees. It returns a failing exit status if any gate fails. `generate` only writes a dataset. `validate DIRECTORY --repeat-dir DIRECTORY --output FILE` validates existing runs. Dev/test use separate master seeds and ID prefixes; equal seeds are rejected. `--dev-seed` and `--test-seed` make that split explicit. No test split has been frozen.

The local vocabulary is loaded directly after SHA-256 verification; no downloader is used. No execution path calls a network service or an LLM. Pytest additionally blocks socket communication and DNS for the entire session.

Generation files:

- `items.jsonl`: public prompts and structural item descriptors. Evaluate a model on the chosen `prompt_*` string alone; variant and archetype metadata are for grouping, not model inputs.
- `answers.jsonl`: private gold answers, prompt-only `ref_from_prompt` answers, propagated tolerances, and claim strata.
- `records.jsonl`: complete private reproducibility records, including simulation and retry seeds.
- `defaults.yaml`, `manifest.json`: exact configuration and counts.
- `human_review_prompts.md`, `human_review_answers.md`: separate blind questions and answer/formula/truth key.

Each parameter answer has `maneuver_detected`, `first_burn_interval`, `direction`, and `total_dv_mps`. Intervals are one-based; direction is the first impulse; total delta-v is the sum of absolute impulse magnitudes. No-maneuver parameters are null. Intent answers accept a label, a letter, or both if consistent. Risk answers use `risk`.

Score externally prepared predictions offline:

```powershell
python -m astromind_taes score astromind_taes/data/dev predictions.json --output astromind_taes/data/score.json
```

The predictions JSON maps each of `FULL`, `CTX_ONLY`, `OBS_ONLY`, `Q_ONLY` to `{item_id: answer}`. Missing answers count as wrong. The report distinguishes parameter detection from inversion, reports exact families and all contrastive pairs, and computes paired family-clustered bootstrap confidence intervals. `oracle PROMPT_FILE` solves a complete prompt without any private metadata.

Parameter inversion uses gold maneuvers as its denominator. Relative 5%/15%/30% metrics use gold delta-v; `propagated_gold` and `propagated_ref` use the respective anchors, and `propagated_dual` accepts either within `prop_tol_mps`. `propagated` equals the dual metric and determines overall parameter correctness. Every inversion metric also requires correct detection, interval, and direction. The scorer checks structured answer keys and preserves `key_evidence` for qualitative/judge audits. Generation and G1 require reference/gold error at most `0.80 * prop_tol_mps`.
