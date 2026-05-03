# prompt-template

The system prompt this adapter expects at inference time. Mirror the
shape used at training time (build-dataset.py emits `messages` chat
records with the same system content).

## Replace when forking

```
You are a [role] specialized for [domain].

[Domain-specific instructions: idioms, conventions, output format
expectations.]

When in doubt, prefer the simpler approach. Follow project conventions
visible in the file context. Do not introduce new dependencies unless
the task requires it.
```

The training pipeline reads this file and embeds it in every chat
record's `system` message during dataset construction. If you change the
prompt, **re-run** `build-dataset.py` and retrain — the adapter is
conditioned on this exact text.
