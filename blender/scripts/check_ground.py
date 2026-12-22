# -*- coding: utf-8 -*-
import json, glob, io, os

for f in sorted(glob.glob(r"D:\新建文件夹 (2)\AlpineAtlas-Blender\blueprints\*.json")):
    bp = json.load(io.open(f, encoding="utf-8"))
    rx, rz = bp["radiusX"], bp["radiusZ"]
    have = {(b["x"], b["z"]) for b in bp["blocks"] if b["y"] == 0}
    missing = [(x, z) for x in range(-rx, rx + 1) for z in range(-rz, rz + 1) if (x, z) not in have]
    xs = [b["x"] for b in bp["blocks"]]
    zs = [b["z"] for b in bp["blocks"]]
    ys = [b["y"] for b in bp["blocks"]]
    print(os.path.basename(f), "rx", rx, "rz", rz, "x", min(xs), max(xs), "z", min(zs), max(zs),
          "y", min(ys), max(ys), "missingGround", len(missing), missing[:6])
