# pi-adapter-worker-tf

> **Skeleton — v2 release.** The directory structure mirrors the
> canonical `pi-adapter-template`. `training/scripts/build-dataset.py`
> still contains the template stub — it must be replaced with a
> Terraform corpus walker before the first release.

LoRA adapter for `mlx-community/Qwen3-Coder-7B-Instruct-4bit` specialized
for **Terraform / HCL**: AWS/GCP provider patterns, idiomatic module
layout, variable conventions, `for_each` and `dynamic` usage. Composes
with the worker and manager roles in
[pi-tools](https://github.com/eilidhmae/pi-tools).

The orchestrator does not use this adapter.

## v1 status

Skeleton only. The Terraform corpus is highly situational — most usefully
trained on an in-house module library. Operators with access to such a
library should fork this skeleton and customize.

## What needs filling in for v1

- `training/scripts/build-dataset.py` — walk a Terraform module library,
  pair `variables.tf` + `main.tf` + `outputs.tf` triples; extract
  resource blocks with their surrounding context.
- `training/prompt-template.md` — Terraform conventions (locals over
  hard-coding, `for_each` over `count` where keys exist, named providers,
  module composability).
- `eval/golden/*.json` — Terraform-specific prompts.
- `training/scripts/eval.py` — `format_compliance` runs
  `terraform fmt -check` and (optionally) `terraform validate` against a
  bare init in a temp dir.
- `DATASHEET.md` — corpus sources (with explicit license note: Terraform
  modules vary; only release publicly-trained adapters from public
  Apache-2.0 / MIT module sources), filtering, expected eval targets.

Everything else inherits from `pi-adapter-template`.

## Use with pi (after v1 ships)

```bash
pi --provider local-mlx --model qwen3-coder-7b+tf "..."
```

Adapter id: `qwen3-coder-7b+tf`. See
[pi-tools/MODELS.md](https://github.com/eilidhmae/pi-tools/blob/main/MODELS.md)
for installation.

## License

MIT. See [`LICENSE`](LICENSE).
