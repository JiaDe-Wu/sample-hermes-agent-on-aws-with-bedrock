#!/usr/bin/env python3
"""Most frequent error lines in CloudWatch Logs groups over a time window (Logs Insights, read-only)."""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

MAX_GROUPS = 50
DEFAULT_PATTERN = "(?i)(error|exception|fatal|traceback)"


def region_default():
    for var in ("AWS_REGION", "AWS_DEFAULT_REGION"):
        if os.environ.get(var):
            return os.environ[var]
    saved = Path.home() / ".hermes" / "region.txt"
    return saved.read_text().strip() if saved.exists() else None


def aws(args, region):
    cmd = ["aws"] + args + ["--output", "json"] + (["--region", region] if region else [])
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.exit("aws {} failed: {}".format(" ".join(args[:2]), proc.stderr.strip()))
    return json.loads(proc.stdout or "{}")


def list_groups(prefix, region):
    data = aws(["logs", "describe-log-groups", "--log-group-name-prefix", prefix,
                "--query", "logGroups[].logGroupName"], region)
    return data or []


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--log-group", action="append", default=[])
    ap.add_argument("--prefix")
    ap.add_argument("--hours", type=float, default=24)
    ap.add_argument("--pattern", default=DEFAULT_PATTERN)
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--region", default=region_default())
    ap.add_argument("--list", action="store_true", help="only list log groups for --prefix")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if "/" in args.pattern:
        sys.exit("--pattern must not contain '/' (it is placed inside /.../ in the query)")

    groups = list(args.log_group)
    if args.prefix:
        groups += list_groups(args.prefix, args.region)
    groups = list(dict.fromkeys(groups))
    if args.list:
        print("\n".join(groups) if groups else "no log groups found")
        return
    if not groups:
        sys.exit("no log groups: pass --log-group or a --prefix that matches")
    truncated = len(groups) > MAX_GROUPS
    groups = groups[:MAX_GROUPS]

    query = ("fields @timestamp, @log, substr(@message, 0, 200) as msg"
             " | filter @message like /{}/"
             " | stats count(*) as n, max(@timestamp) as last_seen by msg, @log"
             " | sort n desc | limit {}").format(args.pattern, args.limit)
    end = int(time.time())
    start = end - int(args.hours * 3600)
    qid = aws(["logs", "start-query", "--start-time", str(start), "--end-time", str(end),
               "--query-string", query, "--log-group-names"] + groups, args.region)["queryId"]
    deadline = time.time() + 60
    while True:
        res = aws(["logs", "get-query-results", "--query-id", qid], args.region)
        if res.get("status") in ("Complete", "Failed", "Cancelled", "Timeout"):
            break
        if time.time() > deadline:
            aws(["logs", "stop-query", "--query-id", qid], args.region)
            sys.exit("query did not finish in 60 s; narrow --hours or the groups")
        time.sleep(2)
    if res.get("status") != "Complete":
        sys.exit("query ended with status " + str(res.get("status")))

    rows = [{f["field"]: f["value"] for f in row} for row in res.get("results", [])]
    stats = res.get("statistics", {})
    out = {"region": args.region, "hours": args.hours, "groups": groups, "groups_truncated": truncated,
           "query": query, "bytes_scanned": stats.get("bytesScanned"), "records_matched": stats.get("recordsMatched"),
           "top": [{"count": int(float(r.get("n", 0))), "log_group": r.get("@log"), "last_seen": r.get("last_seen"),
                    "message": r.get("msg")} for r in rows]}
    if args.json:
        print(json.dumps(out, indent=2))
        return
    print("Region {}, last {:g} h, {} log group(s){}".format(args.region, args.hours, len(groups),
                                                          " (first 50 only)" if truncated else ""))
    print("Query: " + query)
    scanned = out["bytes_scanned"] or 0
    print("Scanned {:.1f} MB, matched {} records".format(float(scanned) / 1e6, int(out["records_matched"] or 0)))
    if not out["top"]:
        print("No matching lines.")
    for r in out["top"]:
        message = " ".join((r["message"] or "").split())
        print("{:>6}  {}  {}\n        {}".format(r["count"], r["last_seen"], r["log_group"], message))


if __name__ == "__main__":
    main()
