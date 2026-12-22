import sys
sys.path.insert(0, r"D:\新建文件夹 (2)\AlpineAtlas-Blender\scripts")
import buildings
from voxlib import Design
from bhelpers import base_of, GROUND_DECO, terrain_fit
for i, (kind, key, zh, family, rx, rz, fn) in enumerate(buildings.DESIGNS):
    if key == "ruined_bridge": continue
    d = Design(f"{i:02d}_{key}", family=family, rx=rx, rz=rz, kind=kind)
    fn(d)
    info = terrain_fit(d, family)   # note: after fit; support cells may be trimmed !!
    # recompute structural support on original? use saved info but also print blocks rows y1..3 at z>=2
    rows = {}
    for z in range(2, 7):
        xs = []
        for (x,y,zz),k in d.blocks.items():
            if zz == z and 1 <= y <= 3 and base_of(k) not in GROUND_DECO:
                xs.append(x)
        if xs:
            rows[z] = (min(xs), max(xs), len(set(xs)))
    print(f"{i:02d} {key:14s} z_last={info['z_last']} half={info['half']} step={info['step_base']} rows={rows}")
