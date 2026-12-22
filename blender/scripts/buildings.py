"""buildings.py - v4 registry for the 24 AlpineAtlas structures.

The design functions live in designs_a..designs_d; this module wires up the
registry, applies the shared slope fitting (terrain_fit + apron_flora) and
exposes make_design(index).
"""
import designs_a
import designs_b
import designs_c
import designs_d
from bhelpers import apron_flora, dress_terrain, terrain_fit
from voxlib import Design

# (index, key, zh, family, rx, rz, builder) - rz is 7 so the entrance can carry
# a terrain-following stair run on a slope (max 15x15 footprint, fits a chunk).
DESIGNS = [
    (0, "cottage", "山村民居", "alpine", 5, 7, designs_a.cottage),
    (1, "open_hall", "敞厅", "xianxia", 6, 7, designs_a.open_hall),
    (2, "round_tower", "圆塔", "gothic", 5, 7, designs_a.round_tower),
    (3, "pavilion", "凉亭", "xianxia", 5, 7, designs_a.pavilion),
    (4, "ruins", "石墙遗址", "gothic", 6, 7, designs_a.ruins),
    (5, "gate", "山门", "xianxia", 5, 7, designs_a.gate),
    (6, "caravanserai", "商队客栈", "alpine", 6, 7, designs_b.caravanserai),
    (7, "well", "水井", "pureland", 5, 7, designs_b.well),
    (8, "watchpost", "瞭望台", "alpine", 4, 7, designs_b.watchpost),
    (9, "shrine", "祭坛", "pureland", 5, 7, designs_b.shrine),
    (10, "waystation", "驿站", "gothic", 5, 7, designs_b.waystation),
    (11, "road_pavilion", "路亭", "xianxia", 5, 7, designs_b.road_pavilion),
    (12, "aframe", "三角木屋", "alpine", 6, 7, designs_c.aframe),
    (13, "windmill", "风车", "alpine", 6, 7, designs_c.windmill),
    (14, "lighthouse", "灯塔", "gothic", 5, 7, designs_c.lighthouse),
    (15, "pagoda", "宝塔", "xianxia", 5, 7, designs_c.pagoda),
    (16, "archway", "石拱门", "gothic", 6, 7, designs_c.archway),
    (17, "market", "集市", "alpine", 6, 7, designs_c.market),
    (18, "orchard", "果园", "pureland", 5, 7, designs_d.orchard),
    (19, "stable", "马厩", "alpine", 6, 7, designs_d.stable),
    (20, "stepped_pyramid", "阶梯金字塔", "pureland", 6, 7, designs_d.stepped_pyramid),
    (21, "balcony_house", "阳台住宅", "alpine", 5, 7, designs_d.balcony_house),
    (22, "cairn", "石冢", "gothic", 4, 7, designs_d.cairn),
    (23, "ruined_bridge", "断桥", "gothic", 6, 7, designs_d.ruined_bridge),
]

# explicit entrance lines (z_last, half-width, step material) where lamp posts,
# eaves or garden features would otherwise confuse the auto detection.
ENTRANCES = {
    3: (4, 2, "polished_diorite"),    # pavilion: 5-wide stair row at z=4
    11: (4, 2, "polished_diorite"),   # road pavilion: same stair row
    15: (4, 1, "polished_andesite"),  # pagoda: door at z=4, eave overhang at z=5
    18: (4, 1, "stone_bricks"),       # orchard: wall gate at z=4, channel slab inside
}


def make_design(index):
    kind, key, zh, family, rx, rz, fn = DESIGNS[index]
    d = Design(f"{index:02d}_{key}", family=family, rx=rx, rz=rz, kind=kind)
    fn(d)
    if key == "ruined_bridge":
        # a river crossing keeps its full water / bank plate
        dress_terrain(d, family, seed=index + 1, boulders=False)
        return d, zh
    info = terrain_fit(d, family, door_x=0, entrance=ENTRANCES.get(index))
    # Corridor cells that carry an entrance stair: at generation time these stairs are
    # dropped and placed on the terrain surface of their column so the approach follows
    # the real slope instead of a fixed run of depths.
    steps = []
    for (sx, sz) in sorted(info["corridor"]):
        for sy in range(-5, 1):
            k = d.get(sx, sy, sz)
            if k is not None and k.split("[")[0].endswith("_stairs"):
                steps.append((sx, sz))
                break
    d.steps = steps
    apron_flora(d, family, seed=index + 1, footprint=info["footprint"],
                corridor=info["corridor"])
    return d, zh
