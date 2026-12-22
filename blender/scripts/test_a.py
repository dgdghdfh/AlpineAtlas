import sys, os, traceback
sys.path.insert(0, r"D:\新建文件夹 (2)\AlpineAtlas-Blender\scripts")
import bhelpers
from voxlib import Design
import designs_a

TESTS = [("cottage", "alpine", 4, 5), ("open_hall", "xianxia", 4, 5), ("roundtower", "gothic", 3, 4),
         ("pavilion", "xianxia", 3, 3), ("ruins", "gothic", 4, 4), ("gate", "xianxia", 4, 3)]
funcs = [designs_a.cottage, designs_a.open_hall, designs_a.roundtower, designs_a.pavilion,
         designs_a.ruins, designs_a.gate]
for (name, fam, rx, rz), fn in zip(TESTS, funcs):
    d = Design(name, fam, rx, rz)
    try:
        fn(d)
    except Exception as e:
        print("ERROR", name, repr(e))
        traceback.print_exc()
        continue
    pts = list(d.blocks)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
    over = [(x, y, z) for (x, y, z) in pts if abs(x) > 5 or abs(z) > 5]
    outr = [(x, y, z) for (x, y, z) in pts if abs(x) > rx or abs(z) > rz]
    print(f"{name:12s} blocks={len(pts):4d} y={min(ys)}..{max(ys)} x={min(xs)}..{max(xs)} z={min(zs)}..{max(zs)} over={len(over)} overR={len(outr)}")
    if outr:
        print("   outR sample:", outr[:8])
