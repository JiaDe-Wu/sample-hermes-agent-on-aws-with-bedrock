---
name: bedrock-model-switch
description: List Bedrock models in this region and switch to one.
version: 1.0.0
author: JiaDe Wu (@JiaDe-Wu)
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [aws, bedrock, models]
    category: aws
---

# Bedrock Model Switch Skill

Lists the Amazon Bedrock inference profiles and on-demand models offered in the configured region, checks that a requested model ID exists there, and switches Hermes to it. It does not request model access or change quotas.

## When to Use

- The user wants a different Bedrock model (faster, cheaper, larger context, another vendor).
- A model call fails with "model identifier is invalid" or "on-demand throughput isn't supported" and a valid ID is needed.

## Prerequisites

- Hermes configured with `model.provider: bedrock`.
- AWS CLI v2 on `PATH` and credentials allowed to call `bedrock:ListInferenceProfiles` and `bedrock:ListFoundationModels` (the template's instance role already has both).
- Python 3.8+ (standard library only).

## How to Run

Use `terminal` from this skill's directory:

```bash
python3 scripts/list_models.py --filter claude
```

Options: `--filter TEXT` (substring, case-insensitive), `--check MODEL_ID` (exit code 0 when offered in the region), `--region`, `--json`.

## Quick Reference

| Need | Command |
|---|---|
| All models in the region | `python3 scripts/list_models.py` |
| Check one ID | `python3 scripts/list_models.py --check global.anthropic.claude-haiku-5-5` |
| Switch for new sessions | `hermes config set model.default global.anthropic.claude-haiku-5-5` |
| Switch this session only | `/model global.anthropic.claude-haiku-5-5` |

## Procedure

1. Ask what the user is optimizing for (quality, speed, cost, context length, data location) if they did not say.
2. Run `scripts/list_models.py` with a filter and propose one or two IDs. Prefer `global.` or geographic (`us.`, `eu.`, `jp.`, `apac.`) inference profile IDs; bare model IDs work only where they support on-demand use.
3. Run `scripts/list_models.py --check <id>` before switching.
4. For the current conversation, tell the user to type `/model <id>`. To make it the default, run `hermes config set model.default <id>` with `terminal` and say that new sessions and the gateway pick it up after a restart (`hermes gateway restart` if a gateway service runs).
5. Send one short test message and confirm the reply came from the new model.

## Pitfalls

- A listed model can still fail if the account has no access or a zero quota for it (AccessDeniedException or ThrottlingException); report the error instead of retrying in a loop.
- `global.` profiles can serve requests from any commercial AWS Region; use a geographic profile when data must stay in one geography.
- Some models do not support tool use; Hermes needs tool calling for most tasks.

## Verification

`hermes config get model.default` prints the new ID, and a one-line `hermes chat -q "Reply with OK"` succeeds.
