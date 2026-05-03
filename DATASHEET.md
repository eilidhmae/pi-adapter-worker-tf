# DATASHEET — pi-adapter-template

> Replace this file with concrete information about your adapter when forking.
> Sections marked **required** are non-negotiable for the release to be
> considered complete.

## Identity (required)

- **Adapter name**: `<name>`
- **Base model**: `mlx-community/Qwen3-Coder-7B-Instruct-4bit`
- **Base model SHA / commit**: `<from huggingface revision>`
- **Adapter version**: `vN`
- **Trained on**: `<ISO date>`
- **License**: MIT (see `LICENSE`)

## Intended use (required)

- **Primary use**: e.g. "in-process worker for pi-tools when the active
  task domain is Go".
- **Composes with role**: worker | adversary | manager
- **Out-of-scope use**: e.g. "not a general chat model; not for
  production user-facing chat without a safety layer above it".

## Training data (required)

- **Corpus sources** (with licenses):
  - `<source 1>` — `<license>` — `<count of examples>`
  - `<source 2>` — `<license>` — `<count of examples>`
- **Dataset size**: `<train / valid / test counts>`
- **Build script**: `training/scripts/build-dataset.py` — pinned at commit `<sha>`
- **Filtering applied**: license, length, dedupe, etc.

## Hyperparameters (required)

- **Method**: LoRA (QLoRA on 4-bit base)
- **Rank / alpha**: `<r=16, alpha=32>`
- **Target layers**: `<list>`
- **Iterations**: `<N>`
- **Batch size / sequence length**: `<...>`
- **Learning rate / schedule**: `<...>`
- **Optimizer**: AdamW (defaults from mlx_lm.lora unless overridden)
- **Total training time**: `<minutes on M5 Max>`

## Evaluation (required)

| Metric                          | Score | How measured                        |
| ------------------------------- | ----- | ----------------------------------- |
| Held-out loss                   |       | `eval.py` on `datasets/test.jsonl`  |
| Format compliance               |       | parser pass rate on synthetic tasks |
| Domain-specific (e.g. go vet)   |       | `eval.py` mechanical checks         |

Detailed per-prompt results live in `eval/results/<version>.json`.

## Known biases and failure modes

- e.g. "tends to over-flag pointer receivers as un-idiomatic in Go"
- e.g. "format compliance drops to ~85% above 4k token outputs"

## Versioning policy

- **vN.0**: new corpus or new hyperparams.
- **vN.x**: same corpus, retraining for fixes (parser regression, etc).

## Reproducibility

```bash
git checkout <name>-vN
./training/scripts/build-dataset.py
./training/scripts/train.sh
./training/scripts/eval.py --compare-to eval/results/<name>-vN.json
```

Eval scores must match within ±1% of the pinned results.

## Distribution

Released on GitHub at `https://github.com/eilidhmae/pi-adapter-<name>/releases/tag/<name>-vN`
with the five artifacts listed in the README.
