# GitHub Traffic Data

Auto-collected repository traffic data, updated daily at UTC 1:00 by `.github/workflows/track-traffic.yml`.

## Files

- `clones-history.ndjson` — One clone record per line, 14-day rolling window
- `views-history.ndjson` — One views record per line, 14-day rolling window

## Data Format

```json
{"fetched_at":"2026-04-12","clones":{"count":45,"uniques":23,"clones":[...]}}
```

## Setup

The traffic API needs the repository **Administration: read** permission, which the
built-in `GITHUB_TOKEN` cannot be granted. Create a fine-grained personal access token
limited to this repository with only **Administration: Read-only**, and save it as the
repository secret `TRAFFIC_TOKEN`. Without that secret the workflow skips collection
and commits nothing.

## Note

- GitHub Traffic API only retains the last 14 days of data
- This workflow accumulates historical data via daily auto-commits
- A response other than HTTP 200 is not recorded. Records collected before 2026-12-13
  were all HTTP 403 errors (the workflow used `GITHUB_TOKEN`) and were removed.
