import sys, os, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import voxlib, buildings, scene
from voxlib import build_mesh

bpy.ops.wm.read_factory_settings(use_empty=True)
ok = 0
for idx, info in enumerate(buildings.DESIGNS):
    kind, key, zh, family, rx, rz, fn = info
    try:
        design, _ = buildings.make_design(idx)
        b = design.bounds()
        cx, cz = 0, 0
        over = [c for c in design.blocks if abs(c[0]) > rx or abs(c[2]) > rz or c[1] < 0]
        objs = build_mesh(design, f"smoke_{idx}")
        nmesh = sum(len(o.data.polygons) for o in objs)
        print(f"[SMOKE {idx:02d}] {key:14s} blocks={design.count():4d} bounds={b} height={b[4]+1} over={len(over)} polys={nmesh}", flush=True)
        if over:
            print("   OVER:", over[:8], flush=True)
        ok += 1
        for o in objs:
            bpy.data.objects.remove(o, do_unlink=True)
    except Exception as e:
        print(f"[FAIL {idx:02d}] {key}: {e}", flush=True)
        traceback.print_exc()
print(f"[SMOKE DONE] ok={ok}/{len(buildings.DESIGNS)}", flush=True)
