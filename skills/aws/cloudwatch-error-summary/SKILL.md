---
name: cloudwatch-error-summary
description: Summarize recent errors in CloudWatch Logs groups.
version: 1.0.0
author: JiaDe Wu (@JiaDe-Wu)
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [aws, cloudwatch, logs, troubleshooting]
    category: aws
---

# CloudWatch Error Summary Skill

Runs a CloudWatch Logs Insights query over one or more log groups and returns the most frequent error lines for a time window, with counts and last-seen times. It only reads logs; it never changes retention, subscriptions or alarms.

## When to Use

- The user asks what is failing in a service, Lambda function or application that logs to CloudWatch.
- A scheduled check wants a short error digest for known log groups.

Do not use it for metrics or alarms (CloudWatch metrics APIs) or for logs outside CloudWatch.

## Prerequisites

- AWS CLI v2 on `PATH` and credentials allowed to call `logs:DescribeLogGroups`, `logs:StartQuery`, `logs:GetQueryResults` and `logs:StopQuery` (the instance role when the stack was created with `EnableCloudWatchSkill=true`).
- Python 3.8+ (standard library only).

## How to Run

Use `terminal` to run the helper from this skill's directory, naming log groups or a prefix:

```bash
python3 scripts/error_summary.py --prefix /aws/lambda/ --hours 24
```

Options: `--log-group NAME` (repeatable), `--prefix PREFIX` (up to 50 groups), `--hours N` (default 24), `--pattern REGEX` (default matches error, exception, fatal, traceback, case-insensitive), `--limit N` (default 20), `--region`, `--json`.

## Quick Reference

| Need | Command |
|---|---|
| List candidate groups | `python3 scripts/error_summary.py --prefix /aws/lambda/ --list` |
| One group, last 6 hours | `python3 scripts/error_summary.py --log-group /aws/lambda/my-fn --hours 6` |
| Custom pattern | `python3 scripts/error_summary.py --prefix /ecs/ --pattern "(?i)timeout"` |

## Procedure

1. If the user did not name log groups, run with `--list` and a likely prefix, and confirm which groups to scan.
2. Run the query for the agreed groups and window.
3. Report the total matches, then the top messages with counts, log group and last-seen time.
4. Group obviously related lines (same exception, different IDs) in your summary and say they were grouped.
5. Mention the scanned data size the script prints, since Logs Insights bills per GB scanned.

## Pitfalls

- Logs Insights is billed per GB scanned (USD 0.005 per GB at the time of writing). Prefer narrow prefixes and short windows on busy groups.
- A query covers at most 50 log groups; the script stops at 50 and says so.
- Messages are grouped by their first 200 characters, so lines that differ only in IDs or timestamps appear separately.
- Queries time out after 60 seconds in the script; narrow the window if that happens.

## Verification

The script prints the query string, the groups scanned, the time window and the bytes scanned. Rerun the printed query in the Logs Insights console to compare.
