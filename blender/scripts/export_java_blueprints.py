# -*- coding: utf-8 -*-
"""Pack the 24 Blender blueprints into blueprints.bin for the Java plugin.

Binary layout (big-endian DataOutputStream friendly):
  int    magic 0x41414250 ("AABP")
  int    version 2
  int    paletteSize
  for each palette entry: UTF string  (Bukkit.createBlockData format)
  int    designCount
  for each design (kind 0..23):
      int kind, int radiusX, int radiusZ, int blockCount, int stepCount
      blockCount * (short x, short y, short z, short stateIndex)
      stepCount * (short x, short z)     entrance cells re-seated on the real terrain

Blocks may have negative y: the plinth hangs down to y = -5 under the apron and the
entrance stair cells carry the flat-terrain stair depth only as a fallback; at
generation time the entrance stairs are seated on the terrain surface of their column.
"""
import glob
import io
import json
import os
import struct
import sys

SRC = r"D:\新建文件夹 (2)\AlpineAtlas-Blender\blueprints"
OUT = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\1\Documents\Codex\2026-12-19\gpt-paper-26-4-1-1\outputs\AlpineAtlas\src\main\resources\blueprints.bin"

ALIASES = {
    # Minecraft 1.21.9+ split the chain block into iron_chain / copper_chain.
    "chain": "iron_chain",
}

# Banners use a 16-step `rotation` instead of `facing` since 1.20.5.
BANNER_ROTATION = {"south": 0, "west": 4, "north": 8, "east": 12}

designs = []
for f in sorted(glob.glob(os.path.join(SRC, "*.json"))):
    bp = json.load(io.open(f, encoding="utf-8"))
    blocks = []
    for b in bp["blocks"]:
        base = b["block"]
        if base.startswith("minecraft:"):
            base = base[10:]
        base = ALIASES.get(base, base)
        props = dict(b.get("props") or {})
        if base.endswith("_banner") and "facing" in props:
            props = {"rotation": BANNER_ROTATION[props["facing"]]}
        state = "minecraft:" + base
        if props:
            state += "[" + ",".join(f"{k}={props[k]}" for k in sorted(props)) + "]"
        blocks.append((int(b["x"]), int(b["y"]), int(b["z"]), state))
    blocks.sort(key=lambda t: (t[1], t[0], t[2]))
    rx, rz = int(bp["radiusX"]), int(bp["radiusZ"])
    for x, y, z, _ in blocks:
        assert -rx <= x <= rx and -rz <= z <= rz and y >= -6, (f, x, y, z, rx, rz)
    steps = [(int(s[0]), int(s[1])) for s in bp.get("steps", [])]
    for sx, sz in steps:
        assert -rx <= sx <= rx and -rz <= sz <= rz, (f, sx, sz, rx, rz)
        # each entrance cell must actually hold a stair at y <= 0 (the block that is
        # dropped and re-seated on the terrain surface at generation time)
        col = [(y, st) for x, y, z, st in blocks if x == sx and z == sz]
        assert any(y <= 0 and "_stairs" in st for y, st in col), (f, sx, sz, col)
    designs.append(dict(kind=int(bp["kind"]), rx=rx, rz=rz, blocks=blocks, steps=steps, name=bp["name"]))
designs.sort(key=lambda d: d["kind"])
assert [d["kind"] for d in designs] == list(range(24)), [d["kind"] for d in designs]

# Global palette in first-seen order.
palette = []
index = {}
for d in designs:
    for _, _, _, state in d["blocks"]:
        if state not in index:
            index[state] = len(palette)
            palette.append(state)
assert len(palette) < 32767

def write_utf(out, s):
    data = s.encode("utf-8")
    out.write(struct.pack(">H", len(data)))
    out.write(data)

out = io.BytesIO()
out.write(struct.pack(">ii", 0x41414250, 2))
out.write(struct.pack(">i", len(palette)))
for s in palette:
    write_utf(out, s)
out.write(struct.pack(">i", len(designs)))
total = 0
total_steps = 0
for d in designs:
    out.write(struct.pack(">iiiii", d["kind"], d["rx"], d["rz"], len(d["blocks"]), len(d["steps"])))
    for x, y, z, state in d["blocks"]:
        out.write(struct.pack(">hhhh", x, y, z, index[state]))
    for sx, sz in d["steps"]:
        out.write(struct.pack(">hh", sx, sz))
    total += len(d["blocks"])
    total_steps += len(d["steps"])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "wb") as fh:
    fh.write(out.getvalue())
print(f"wrote {OUT} bytes={len(out.getvalue())} palette={len(palette)} designs={len(designs)} blocks={total} steps={total_steps}")
for d in designs:
    print(f"  {d['kind']:2d} {d['name']:24s} rx={d['rx']} rz={d['rz']} blocks={len(d['blocks'])} steps={len(d['steps'])}")
