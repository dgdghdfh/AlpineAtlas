import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: F401
import voxlib
import buildings

missing = set()
names = set()

def check_design(i):
    d, zh = buildings.make_design(i)
    b = d.bounds()
    over = []
    ymin = 0
    for (x, y, z), key in d.blocks.items():
        base = voxlib.parse_block(key)[0]
        if base not in voxlib.LOOKS:
            missing.add(base)
        names.add(key)
        if not (-d.rx <= x <= d.rx and -d.rz <= z <= d.rz):
            over.append((x, y, z, key))
        if y < -5:
            over.append((x, y, z, key))
        ymin = min(ymin, y)
    negs = sum(1 for (_x, y, _z) in d.blocks if y < 0)
    print(f"{i:02d} {zh:8s} blocks={len(d.blocks):5d} ymin={ymin:2d} neg={negs:4d} "
          f"bounds={b} over={len(over)}")
    if over:
        print("   OVER:", over[:5])
    return d

for i in range(len(buildings.DESIGNS)):
    check_design(i)

print("MISSING LOOKS:", sorted(missing))
print("total distinct block states:", len(names))
