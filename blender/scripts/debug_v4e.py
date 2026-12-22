import sys
sys.path.insert(0, r"D:\新建文件夹 (2)\AlpineAtlas-Blender\scripts")
import buildings
from bhelpers import terrain_fit
from voxlib import Design

for i in range(24):
    kind, key, zh, family, rx, rz, fn = buildings.DESIGNS[i]
    d = Design(f"{i:02d}_{key}", family=family, rx=rx, rz=rz, kind=kind)
    fn(d)
    if key == "ruined_bridge":
        print(f"{i:02d} {key:18s} bridge-special")
        continue
    info = terrain_fit(d, family, door_x=0, entrance=buildings.ENTRANCES.get(i))
    steps = sorted({(z, d.get(0, y, z)) for z in range(info['z_last'] + 1, rz + 1)
                    for y in range(-5, 1) if d.get(0, y, z) and "_stairs" in d.get(0, y, z)})
    print(f"{i:02d} {key:18s} z_last={info['z_last']} half={info['half']} base={info['step_base']} corridor={len(info['corridor'])} fp={len(info['footprint'])} center_y={[y for (yy, b) in steps for y in [yy]]}")
print("DONE")
