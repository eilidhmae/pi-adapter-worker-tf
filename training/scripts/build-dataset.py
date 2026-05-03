#!/usr/bin/env python3
"""build-dataset.py — corpus → train/valid/test JSONL chat records.

This is the **template stub**. Replace the `iter_examples()` function
with corpus walking logic specific to your adapter.

The output JSONL format is what mlx_lm.lora consumes:

    {"messages": [
        {"role": "system", "content": "<from prompt-template.md>"},
        {"role": "user",   "content": "..."},
        {"role": "assistant", "content": "..."}
    ]}

One record per line. Splits: 80% train / 10% valid / 10% test (deterministic
hash partition for reproducibility).

Runs anywhere with Python 3.10+; no MLX dependency.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path
from typing import Iterable

REPO_ROOT = Path(__file__).resolve().parents[2]
DATASETS_DIR = REPO_ROOT / "datasets"
PROMPT_FILE = REPO_ROOT / "training" / "prompt-template.md"


def load_system_prompt() -> str:
    text = PROMPT_FILE.read_text()
    # Conventionally take the body after the first fenced block as the prompt.
    if "```" in text:
        parts = text.split("```")
        if len(parts) >= 3:
            return parts[1].strip()
    return text.strip()


def iter_examples(corpus_root: Path) -> Iterable[dict]:
    """Yield (user_prompt, assistant_response) pairs from your corpus.

    REPLACE THIS for each adapter. Examples:
      - worker-go:        walk *.go files, pair function bodies with their
                          test files; pair PR titles with diffs; etc.
      - adversary-general: read tier-{1,2}.jsonl from
                           ~/.pi/agent/training/adversary-captures/
                           and emit (artifact, structured-review) pairs.

    The template's stub yields nothing so the script is runnable but
    produces empty splits — replace before training.
    """
    return iter([])


def partition(key: str) -> str:
    """Deterministic train/valid/test split from a stable hash."""
    h = int(hashlib.sha256(key.encode()).hexdigest(), 16) % 100
    if h < 80:
        return "train"
    if h < 90:
        return "valid"
    return "test"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", type=Path, default=Path.cwd(),
                        help="Root of the source corpus to walk")
    parser.add_argument("--out", type=Path, default=DATASETS_DIR,
                        help="Output directory for the JSONL splits")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--limit", type=int, default=None,
                        help="Cap on examples (for smoke testing)")
    args = parser.parse_args()

    random.seed(args.seed)
    args.out.mkdir(parents=True, exist_ok=True)

    system = load_system_prompt()
    splits: dict[str, list[dict]] = {"train": [], "valid": [], "test": []}

    count = 0
    for ex in iter_examples(args.corpus):
        record = {
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": ex["user"]},
                {"role": "assistant", "content": ex["assistant"]},
            ]
        }
        key = ex.get("key") or ex["user"][:200]
        splits[partition(key)].append(record)
        count += 1
        if args.limit and count >= args.limit:
            break

    for name, rows in splits.items():
        out_path = args.out / f"{name}.jsonl"
        with out_path.open("w") as f:
            for row in rows:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"  {name:5s}  {len(rows):6d} rows  → {out_path}")

    if count == 0:
        print()
        print("WARNING: iter_examples() returned no records.")
        print("This is the template stub. Replace iter_examples() in")
        print(f"  {Path(__file__).resolve()}")
        print("with your corpus walker before training.")


if __name__ == "__main__":
    main()
