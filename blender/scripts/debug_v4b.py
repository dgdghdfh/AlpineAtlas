import sys
sys.path.insert(0, r"D:\新建文件夹 (2)\AlpineAtlas-Blender\scripts")
import buildings
from voxlib import Design
from bhelpers import base_of, GROUND_DECO
for i, (kind, key, zh, family, rx, rz, fn) in enumerate(buildings.DESIGNS):
    if key == "ruined_bridge": continue
    d = Design(f"{i:02d}_{key}", family=family, rx=rx, rz=rz, kind=kind)
    fn(d)
    if key in ("open_hall","pavilion","well","road_pavilion","pagoda","windmill","shrine","round_tower","waystation","lighthouse","cairn"):
        cells = [(x,z,d.get(x,y,z)) for (x,y,z) in d.blocks if y>=1 and abs(x)<=2 and z>=3 and not (base_of(d.get(x,y,z)) in GROUND_DECO)]
        print(key, sorted(set(cells))[:14])
