# -*- coding: utf-8 -*-
import json, glob, io, collections, os

root = r"D:\新建文件夹 (2)\AlpineAtlas-Blender\blueprints"
files = sorted(glob.glob(os.path.join(root, "*.json")))
bases = collections.Counter()
props = collections.Counter()
types = collections.defaultdict(set)
total = 0
for f in files:
    bp = json.load(io.open(f, encoding="utf-8"))
    total += len(bp["blocks"])
    for b in bp["blocks"]:
        base = b["block"]
        if base.startswith("minecraft:"):
            base = base[10:]
        bases[base] += 1
        pr = b.get("props", {})
        types[base].add(tuple(sorted(pr.items())))
        for k, v in pr.items():
            props[(k, str(v))] += 1
print("total", total, "bases", len(bases))
print("prop keys", sorted(set(k for k, _ in props)))
print("values:")
for (k, v), n in sorted(props.items()):
    print(f"  {k:10s}={v:10s} {n}")
print("bases with props:")
for base in sorted(types):
    t = types[base]
    if not (len(t) == 1 and len(next(iter(t))) == 0):
        combos = sorted(" ".join(f"{k}={v}" for k, v in c) for c in t)
        print(f"  {base}: {len(t)} combos -> {combos[:8]}")
