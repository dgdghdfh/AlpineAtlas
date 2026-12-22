import sys, os
sys.path.insert(0, r"D:\新建文件夹 (2)\AlpineAtlas-Blender\scripts")
import buildings
from voxlib import Design
from bhelpers import terrain_fit
for i, (kind, key, zh, family, rx, rz, fn) in enumerate(buildings.DESIGNS):
    if key == "ruined_bridge":
        print(f"{i:02d} bridge skipped"); continue
    d = Design(f"{i:02d}_{key}", family=family, rx=rx, rz=rz, kind=kind)
    fn(d)
    info = terrain_fit(d, family)
    corr = info["corridor"]
    floating = [(x,y,z, d.get(x,y,z)) for (x,y,z) in d.blocks if (x,z) in corr and y >= 1]
    zl = info["z_last"]; half = info["half"]
    print(f"{i:02d} {key:14s} z_last={zl:2d} half={half} step={info['step_base']:16s} F={len(info['footprint']):3d} corr={len(corr):2d} float={len(floating)} {floating[:2]}")
