#!/usr/bin/env python3
"""Recompute every headline number from runs/*/tasks.jsonl and check it against runs/*/run.json.

Usage: python3 scripts/scorecard.py
"""
import json, statistics, sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
runs = {}
for d in sorted((root / "runs").iterdir()):
    meta = json.loads((d / "run.json").read_text())
    tasks = [json.loads(l) for l in (d / "tasks.jsonl").read_text().splitlines()]
    runs[d.name] = (meta, tasks)

ok = True
for name, (meta, tasks) in runs.items():
    solved = sum(t["solved"] for t in tasks)
    mean = round(sum(t["score"] for t in tasks) / len(tasks), 2)
    check = solved == meta["solved"] and abs(mean - meta["mean_score"]) < 0.05 and len(tasks) == meta["tasks"]
    ok &= check
    print(f"{name:14s} {solved}/{len(tasks)} = {100*solved/len(tasks):.1f}%  mean score {mean}  {'OK' if check else 'MISMATCH vs run.json'}")

med = [sum(t["solved"] for t in runs[n][1]) for n in runs if n.startswith("vee-medium")]
if len(med) > 1:
    print(f"default effort: {100*statistics.mean(med)/82:.1f}% +/- {100*statistics.stdev(med)/82:.1f} (sd of {len(med)} run counts)")
xh = [sum(t["solved"] for t in runs[n][1]) for n in runs if n.startswith("vee-xhigh")]
if len(xh) > 1:
    print(f"xhigh: {100*statistics.mean(xh)/82:.1f}% +/- {100*statistics.stdev(xh)/82:.1f} (sd of {len(xh)} run counts)")
for n in runs:
    for t in runs[n][1]:
        tr = root / "runs" / n / "traces" / f"{t['task']}.json"
        if tr.exists() and json.loads(tr.read_text())["judge"]["solved"] != t["solved"]:
            ok = False; print("trace/judge mismatch", n, t["task"])
sys.exit(0 if ok else 1)
