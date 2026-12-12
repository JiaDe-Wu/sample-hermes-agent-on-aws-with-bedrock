#!/usr/bin/env python3
"""List Bedrock inference profiles and on-demand models in a region, or check one ID (read-only)."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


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


def offered(region):
    rows = []
    for p in aws(["bedrock", "list-inference-profiles"], region).get("inferenceProfileSummaries", []):
        rows.append({"id": p["inferenceProfileId"], "kind": "inference-profile", "status": p.get("status"),
                     "name": p.get("inferenceProfileName")})
    for m in aws(["bedrock", "list-foundation-models", "--by-inference-type", "ON_DEMAND"], region).get("modelSummaries", []):
        rows.append({"id": m["modelId"], "kind": "on-demand-model",
                     "status": (m.get("modelLifecycle") or {}).get("status"), "name": m.get("modelName")})
    return sorted(rows, key=lambda r: r["id"])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--filter")
    ap.add_argument("--check")
    ap.add_argument("--region", default=region_default())
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    rows = offered(args.region)
    if args.check:
        hit = [r for r in rows if r["id"] == args.check]
        if hit and hit[0]["status"] == "ACTIVE":
            print("{} is offered in {} ({})".format(args.check, args.region, hit[0]["kind"]))
            return
        state = "listed as " + str(hit[0]["status"]) if hit else "not offered"
        sys.exit("{} is {} in {}".format(args.check, state, args.region))
    if args.filter:
        f = args.filter.lower()
        rows = [r for r in rows if f in r["id"].lower() or f in (r["name"] or "").lower()]
    if args.json:
        print(json.dumps(rows, indent=2))
        return
    print("{} model IDs in {}".format(len(rows), args.region))
    for r in rows:
        print("  {:<58} {:<18} {:<8} {}".format(r["id"], r["kind"], r["status"] or "", r["name"] or ""))


if __name__ == "__main__":
    main()
