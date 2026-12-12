---
name: aws-billing-summary
description: Summarize this month's AWS cost change by service.
version: 1.0.0
author: JiaDe Wu (@JiaDe-Wu)
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [aws, billing, cost-explorer, finops]
    category: aws
---

# AWS Billing Summary Skill

Compares month-to-date AWS cost with the same days of last month, per service, using the Cost Explorer API through the AWS CLI. It reads cost data only; it never changes budgets, billing settings or resources.

## When to Use

- The user asks how much AWS costs this month, what changed since last month, or which service grew.
- A scheduled check-in wants a short billing digest.

Do not use it for invoices, payment methods or forecasts; those need other APIs and permissions.

## Prerequisites

- AWS CLI v2 on `PATH` and credentials allowed to call `ce:GetCostAndUsage` (the instance role when the stack was created with `EnableBillingSkill=true`).
- Cost Explorer enabled for the account (Billing console, once). In an AWS Organizations member account, the management account may restrict access.
- Python 3.8+ (standard library only).

## How to Run

Use `terminal` to run the helper from this skill's directory:

```bash
python3 scripts/cost_summary.py
```

Options: `--top 10` (services shown), `--metric UnblendedCost|AmortizedCost|NetUnblendedCost`, `--include-credits` (by default credits and refunds are excluded so the comparison reflects usage), `--json`.

## Quick Reference

| Need | Command |
|---|---|
| Default digest | `python3 scripts/cost_summary.py` |
| Top 5 services, JSON | `python3 scripts/cost_summary.py --top 5 --json` |
| Include credits | `python3 scripts/cost_summary.py --include-credits` |

## Procedure

1. Run the helper with `terminal`.
2. Lead with the total: current period, previous period, change in USD and percent.
3. List the services with the largest absolute increase, then the largest decreases.
4. Say which periods were compared (the script prints them) and that the current month is partial.
5. If the user wants detail on one service, rerun with `--top 30` and point to the Cost Explorer console for usage-type breakdowns.

## Pitfalls

- Each Cost Explorer request is billed (USD 0.01 per request at the time of writing); one run makes two requests, more if results are paginated.
- Cost data lags by up to 24 hours; today's spend is usually incomplete.
- `AccessDeniedException` or "not enabled" means the role lacks `ce:GetCostAndUsage` or Cost Explorer is off; report that rather than retrying.
- Totals are in the account's billing currency as returned (normally USD).

## Verification

The script prints both periods and a total line. Spot-check one service against the Cost Explorer console for the same dates.
