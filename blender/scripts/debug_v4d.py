import sys
sys.path.insert(0, r"D:\新建文件夹 (2)\AlpineAtlas-Blender\scripts")
import buildings
from bhelpers import terrain_fit

for i in range(24):
    kind, key, zh, family, rx, rz, fn = buildings.DESIGNS[i]
    d, _ = buildings.make_design(i)
    xs = [k[0] for k in d.blocks]
    ys = [k[1] for k in d.blocks]
    zs = [k[2] for k in d.blocks]
    over = max(max(abs(x) for x in xs) - rx, max(abs(z) for z in zs) - rz)
    # reconstruct entrance info quickly from a fresh design
    d2, _ = buildings.make_design(i)
    info = terrain_fit(d2, family, door_x=0, entrance=buildings.ENTRANCES.get(i)) if False else None
    # count stair columns in corridor region (single stair y<=0)
    cols = {}
    for (x, y, z), k in d.blocks.items():
        cols.setdefault((x, z), []).append((y, k))
    stairs = 0
    for (x, z), vals in cols.items():
        if len(vals) == 1 and z > 0 and abs(x) <= 1 and vals[0][0] <= 0 and "_stairs" in vals[0][1]:
            stairs += 1
    print(f"{i:02d} {key:18s} x[{min(xs)},{max(xs)}] y[{min(ys)},{max(ys)}] z[{min(zs)},{max(zs)}] n={len(d.blocks)} over={over} stairs={stairs}")
print("DONE")
