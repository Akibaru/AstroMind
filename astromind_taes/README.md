# AstroMind-TAES v2.1

An offline, deterministic diagnostic benchmark scoping an $8\times 29$ doctrinal Space Domain Awareness (SDA) taxonomy to **11 externally observable behavior classes** across **7 four-variant contrastive archetypes**, paired with quantitative maneuver $\Delta v$ inversion and policy-bound risk triage.

## Frozen Benchmark Splits

All generation, eighth-order `DOP853` orbital integration checks, 12 automated release gates (`G1`--`G12`), and primary scoring execute completely offline without network or LLM calls:

- **`astromind_taes/data/test`** (*Frozen Primary Test Split*): `140` families $\times$ `4` contrastive sibling variants = `560` variants, `1,360` items (`560` behavior/intent, `480` maneuver parameter inversion, `320` policy risk; master seed `20261201`; `records.jsonl` SHA-256: `5512a878415f6aa88789c07224af359905c110862f06dd88040cc0cbd3f39392`).
- **`astromind_taes/data/dev`** (*Frozen Development Split*): `42` families (`6` per archetype), `168` variants, `408` items (master seed `20261123`, disjoint `DEV-` ID prefix).
- **`astromind_taes/data/real_tle`** (*Frozen Historical Public TLE Check*): `10` real orbital events (`8` ground-truth maneuver tracks from Shorten et al.'s labeled TLE archive + `2` CelesTrak GP breakup debris catalogs for Iridium 33 and Cosmos 2251), `20` items (`10` behavior + `10` parameter).

## Offline Verification & Dataset CLI

Install standard scientific Python dependencies (`pip install numpy pydantic pyyaml scipy tiktoken requests pytest`) and run from the repository root:

```powershell
$env:PYTHONPATH = '.'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:OMP_NUM_THREADS = '1'
$env:OPENBLAS_NUM_THREADS = '1'

# Run the full offline test suite (all socket & DNS calls are blocked by conftest.py)
python -m pytest astromind_taes/tests -q

# Verify dry-run release gate generation (generates two trees in fresh processes, compares SHA-256, runs G1-G12)
python -m astromind_taes release --split dryrun --n-per-archetype 20 --seed 20261199 --out astromind_taes/data/dryrun_check

# Solve a prompt deterministically using only prompt-observable tracking & hard context (zero private metadata)
python -m astromind_taes oracle astromind_taes/data/dev/items.jsonl
```

### Split File Schema

- `items.jsonl`: Public prompts (`prompt_full`, `prompt_obs_only`, `prompt_ctx_only`, `prompt_q_only`) and structural descriptors. Models receive only the chosen `prompt_*` string.
- `answers.jsonl`: Ground-truth labels, prompt-derived `ref_from_prompt` Gauss estimates, propagated $2.5\sigma$ tolerances (`prop_tol_mps`), and operator-notice strata.
- `records.jsonl`: Complete reproducibility records including orbital state histories, noise draws, and retry seeds.
- `defaults.yaml`, `manifest.json`: Exact generator configuration and item counts.
- `human_review_prompts.md`, `human_review_answers.md`: Blind human review packet and separate physics truth key.

### Offline Scoring Contract

```powershell
python -m astromind_taes score astromind_taes/data/test predictions.json --output score_test.json
```

- **Behavior (`intent` field in JSON schema)**: Accepts exact class label, option letter, or consistent letter+label across the 11 identifiable classes.
- **Parameter (`param`)**: Four-stage recovery funnel (`maneuver_detected`, 1-based `first_burn_interval`, first-impulse `direction`, and `total_dv_mps` sum of impulse magnitudes; `null` for non-maneuvers). Reports non-maneuver specificity (TNR), Matthews correlation (MCC), fixed 5%/15%/30% tolerances, and dual-anchor propagated $2.5\sigma$ tolerance (`propagated_dual`, primary).
- **Policy Risk (`risk`)**: Three-tier operational risk (`HIGH`, `MEDIUM`, `LOW`) across third-party exposure archetypes (`GEO-PROX`, `LEO-PHASE`, `LEO-PLANE`, `FRAG-CAT`).
- All missing, malformed, or truncated outputs remain in the denominator (`N = 1,360`) and are scored incorrect; 95% confidence intervals use 2,000 whole-family cluster bootstrap replicates.

See [`EVAL_GUIDE.md`](EVAL_GUIDE.md) for API model evaluation, within-item false-notice counterfactuals, `Tool x CoT` kinematic preprocessing, local 4-bit `Q4_K_M` onboard risk triage, and the 72-slot blind HSNE judge audit.
