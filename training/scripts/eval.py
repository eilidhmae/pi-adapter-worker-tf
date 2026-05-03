#!/usr/bin/env python3
"""eval.py — held-out evaluation + format-compliance scoring.

Runs on M5 Max (loads the trained adapter via mlx_lm) but the scoring
logic itself is portable.

Outputs JSON to eval/results/<git-describe-or-timestamp>.json.

Format-compliance scoring is adapter-specific and lives in
`format_compliance(text)` below — replace the stub when forking.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TEST = REPO_ROOT / "datasets" / "test.jsonl"
DEFAULT_ADAPTER = REPO_ROOT / "adapters"
RESULTS_DIR = REPO_ROOT / "eval" / "results"


def version_tag() -> str:
    try:
        out = subprocess.run(
            ["git", "describe", "--tags", "--always"],
            cwd=REPO_ROOT, capture_output=True, text=True, check=True
        )
        return out.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())


def format_compliance(text: str) -> bool:
    """Return True if the model's output meets the adapter's format contract.

    REPLACE THIS for each adapter. Examples:
      - worker-go:        text parses as syntactically valid Go
                          (shell out to gofmt -e on a tempfile)
      - adversary-general: parseAdversaryReview(text).ok == True
      - worker-tf:        terraform fmt -check passes on the snippet
    """
    return True  # template stub


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", type=Path, default=DEFAULT_TEST)
    parser.add_argument("--adapter", type=Path, default=DEFAULT_ADAPTER)
    parser.add_argument("--base", type=Path,
                        default=Path.home() / "models" / "qwen3-coder-7b-4bit")
    parser.add_argument("--max-tokens", type=int, default=512)
    parser.add_argument("--limit", type=int, default=None,
                        help="Cap on test examples (for smoke testing)")
    parser.add_argument("--compare-to", type=Path, default=None,
                        help="Compare resulting scores to a previous results JSON")
    args = parser.parse_args()

    try:
        from mlx_lm import load, generate
    except ImportError:
        print("ERROR: mlx_lm not installed. This script must run on Apple Silicon.", file=sys.stderr)
        sys.exit(1)

    model, tokenizer = load(str(args.base), adapter_path=str(args.adapter))

    if not args.test.exists():
        print(f"ERROR: test set not found: {args.test}", file=sys.stderr)
        sys.exit(1)

    examples = [json.loads(line) for line in args.test.read_text().splitlines() if line.strip()]
    if args.limit:
        examples = examples[:args.limit]

    fmt_pass = 0
    losses_proxy = []  # token-overlap as a cheap proxy; replace with real loss if needed

    for i, ex in enumerate(examples):
        msgs = ex["messages"]
        prompt = tokenizer.apply_chat_template(msgs[:-1], tokenize=False, add_generation_prompt=True)
        gold = msgs[-1]["content"]
        out = generate(model, tokenizer, prompt=prompt, max_tokens=args.max_tokens, verbose=False)
        if format_compliance(out):
            fmt_pass += 1
        gold_tokens = set(gold.split())
        out_tokens = set(out.split())
        if gold_tokens:
            losses_proxy.append(1.0 - len(gold_tokens & out_tokens) / len(gold_tokens))
        if i % 10 == 0:
            print(f"  [{i}/{len(examples)}]  fmt_ok={fmt_pass}/{i+1}", flush=True)

    summary = {
        "version": version_tag(),
        "adapter": str(args.adapter),
        "base": str(args.base),
        "test_set": str(args.test),
        "n_examples": len(examples),
        "format_compliance_rate": fmt_pass / max(1, len(examples)),
        "token_loss_proxy_mean": sum(losses_proxy) / max(1, len(losses_proxy)),
        "token_loss_proxy_p95": sorted(losses_proxy)[int(0.95 * len(losses_proxy))] if losses_proxy else None,
    }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = RESULTS_DIR / f"{summary['version']}.json"
    out_path.write_text(json.dumps(summary, indent=2))

    print()
    print(json.dumps(summary, indent=2))
    print(f"\nWrote {out_path}")

    if args.compare_to and args.compare_to.exists():
        prev = json.loads(args.compare_to.read_text())
        delta_fmt = summary["format_compliance_rate"] - prev["format_compliance_rate"]
        delta_loss = summary["token_loss_proxy_mean"] - prev["token_loss_proxy_mean"]
        print(f"\nvs {args.compare_to}:")
        print(f"  format_compliance: {delta_fmt:+.4f}")
        print(f"  token_loss_proxy : {delta_loss:+.4f}")


if __name__ == "__main__":
    main()
