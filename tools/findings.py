#!/usr/bin/env python3
"""Summarize `./film verify <film> --json` read from stdin: findings by rule, with frames and names."""
import collections, json, sys

line = next((l for l in sys.stdin if l.startswith("{")), None)
if not line:
    sys.exit("findings: no JSON on stdin; use ./film verify <film> --json | tools/findings.py")
d = json.loads(line)
print("CLEAN" if d["clean"] else "FAILED", d["frames"], "frames")
def walk(v, path):
    if isinstance(v, dict):
        for k, x in v.items(): yield from walk(x, path + [k])
    elif isinstance(v, list) and v and isinstance(v[0], dict): yield ".".join(path), v
for name, hits in walk(d, []):
    by = collections.defaultdict(list)
    for h in hits: by[h.get("rule", "")].append(h)
    for rule, hs in by.items():
        print(f"{name} {rule}: {len(hs)}")
        for h in hs[:int(sys.argv[1]) if len(sys.argv) > 1 else 6]: print("   ", json.dumps(h, ensure_ascii=False)[:260])
