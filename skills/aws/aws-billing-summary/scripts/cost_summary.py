#!/usr/bin/env python3
"""Month-to-date AWS cost by service vs. the same days of last month (Cost Explorer, read-only)."""
import argparse
import datetime as dt
import json
import subprocess
import sys


def ce_costs(start, end, metric, include_credits):
    """Return {service: amount} for [start, end) using `aws ce get-cost-and-usage`."""
    cmd = [
        "aws", "ce", "get-cost-and-usage", "--region", "us-east-1", "--output", "json",
        "--time-period", "Start={},End={}".format(start.isoformat(), end.isoformat()),
        "--granularity", "MONTHLY", "--metrics", metric,
        "--group-by", "Type=DIMENSION,Key=SERVICE",
    ]
    if not include_credits:
        cmd += ["--filter", json.dumps({"Not": {"Dimensions": {"Key": "RECORD_TYPE", "Values": ["Credit", "Refund"]}}})]
    totals, token = {}, None
    while True:
        page = cmd + (["--next-page-token", token] if token else [])
        proc = subprocess.run(page, capture_output=True, text=True)
        if proc.returncode != 0:
            sys.exit("aws ce get-cost-and-usage failed: " + proc.stderr.strip())
        data = json.loads(proc.stdout)
        for period in data.get("ResultsByTime", []):
            for group in period.get("Groups", []):
                name = group["Keys"][0]
                totals[name] = totals.get(name, 0.0) + float(group["Metrics"][metric]["Amount"])
        token = data.get("NextPageToken")
        if not token:
            return totals


def periods(today):
    """Current = 1st of this month .. today (exclusive); previous = same number of days last month,
    capped at that month's end. On the 1st there is no current data yet, so compare the last full
    month with the full month before it."""
    first = today.replace(day=1)
    if today.day == 1:
        cur_end = first
        cur_start = (first - dt.timedelta(days=1)).replace(day=1)
    else:
        cur_start, cur_end = first, today
    prev_start = (cur_start - dt.timedelta(days=1)).replace(day=1)
    if today.day == 1:
        prev_end = cur_start  # two full months
    else:
        prev_end = min(prev_start + (cur_end - cur_start), cur_start)
    return (cur_start, cur_end), (prev_start, prev_end)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--metric", default="UnblendedCost", choices=["UnblendedCost", "AmortizedCost", "NetUnblendedCost"])
    ap.add_argument("--include-credits", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--today", help=argparse.SUPPRESS)  # YYYY-MM-DD, for testing
    args = ap.parse_args()
    today = dt.date.fromisoformat(args.today) if args.today else dt.datetime.now(dt.timezone.utc).date()
    (cs, ce), (ps, pe) = periods(today)
    cur = ce_costs(cs, ce, args.metric, args.include_credits)
    prev = ce_costs(ps, pe, args.metric, args.include_credits)
    rows = []
    for svc in set(cur) | set(prev):
        c, p = cur.get(svc, 0.0), prev.get(svc, 0.0)
        rows.append({"service": svc, "current": round(c, 2), "previous": round(p, 2),
                     "change": round(c - p, 2), "change_pct": round((c - p) / p * 100, 1) if p else None})
    rows = [r for r in rows if r["current"] or r["previous"]]
    tc, tp = sum(cur.values()), sum(prev.values())
    result = {
        "metric": args.metric, "credits_included": args.include_credits,
        "current_period": [cs.isoformat(), ce.isoformat()], "previous_period": [ps.isoformat(), pe.isoformat()],
        "total": {"current": round(tc, 2), "previous": round(tp, 2), "change": round(tc - tp, 2),
                  "change_pct": round((tc - tp) / tp * 100, 1) if tp else None},
        "top_by_current": sorted(rows, key=lambda r: -r["current"])[: args.top],
        "largest_increases": [r for r in sorted(rows, key=lambda r: -r["change"]) if r["change"] > 0][: args.top],
        "largest_decreases": [r for r in sorted(rows, key=lambda r: r["change"]) if r["change"] < 0][: args.top],
    }
    if args.json:
        print(json.dumps(result, indent=2))
        return
    t = result["total"]
    pct = "n/a" if t["change_pct"] is None else "{:+.1f}%".format(t["change_pct"])
    print("{} {}..{} (end exclusive) vs {}..{}; credits {}".format(
        args.metric, cs, ce, ps, pe, "included" if args.include_credits else "excluded"))
    print("TOTAL  current {:.2f}  previous {:.2f}  change {:+.2f} ({})".format(t["current"], t["previous"], t["change"], pct))
    for title, key in (("Top services this period", "top_by_current"), ("Largest increases", "largest_increases"),
                       ("Largest decreases", "largest_decreases")):
        print("\n" + title)
        for r in result[key]:
            p = "new" if r["change_pct"] is None else "{:+.1f}%".format(r["change_pct"])
            print("  {:<45} {:>10.2f} {:>10.2f} {:>+10.2f} {:>8}".format(r["service"][:45], r["current"], r["previous"], r["change"], p))


if __name__ == "__main__":
    main()
