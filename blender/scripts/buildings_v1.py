"""
buildings.py - 24 redesigned AlpineAtlas structures (voxel designs, before Blender build).

Each design is strictly inside |x| <= 5, |z| <= 5 (fits inside a single 16x16 chunk with
the existing placement rules) and faces south (+z).
Design y=0 is the world 'floor' layer (ground surface blocks); anything standing on the
ground (flowers, fence posts) lives at y=1.
"""
from voxlib import *  # noqa


# --------------------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------------------

def lantern(d, x, y, z, hanging=False, soul=False):
    base = "soul_lantern" if soul else "lantern"
    d.put(x, y, z, blk(base, hanging="true") if hanging else base)


def ring_rect_stairs(d, cx, cz, h, y, eave, corner=None):
    corner = corner or eave
    if h <= 0:
        d.put(cx, y, cz, corner)
        return
    for x in range(cx - h + 1, cx + h):
        stair(d, eave, x, y, cz - h, "south")
        stair(d, eave, x, y, cz + h, "north")
    for z in range(cz - h + 1, cz + h):
        stair(d, eave, cx - h, y, z, "east")
        stair(d, eave, cx + h, y, z, "west")
    for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        d.put(cx + sx * h, y, cz + sz * h, corner)


def gable(d, cx, cz, hw, hd, wall_top, eave="deepslate_tiles", axis="z", overhang=1,
          gable_mat="white_terracotta", gable_timber=None, ridge_mat=None,
          gable_window=False, window_mat="glass_pane", attic_light=True):
    """Gable roof sitting on walls whose top block row is `wall_top`."""
    ridge_mat = ridge_mat or eave
    if axis == "z":
        zlo, zhi = cz - hd - overhang, cz + hd + overhang
        for j in range(hw + overhang):
            y = wall_top + 1 - overhang + j
            xo = hw + overhang - j
            for z in range(zlo, zhi + 1):
                stair(d, eave, cx - xo, y, z, "east")
                stair(d, eave, cx + xo, y, z, "west")
        for k in range(hw):
            y = wall_top + 1 + k
            half = hw - 1 - k
            for z in (cz - hd, cz + hd):
                for x in range(cx - half, cx + half + 1):
                    mat = gable_mat
                    if gable_timber:
                        if k == 0 or half == 0 or abs(x - cx) == half:
                            mat = gable_timber
                    d.put(x, y, z, mat)
                if gable_window and k <= 1 and half >= 1:
                    for x in range(cx - min(1, half), cx + min(1, half) + 1):
                        d.put(x, y, z, window_mat)
                    if attic_light:
                        sign = 1 if z > cz else -1
                        light(d, cx, y, z - sign)
        for z in range(zlo, zhi + 1):
            slab(d, ridge_mat, cx, wall_top + hw + 1, z, "bottom")
    else:
        xlo, xhi = cx - hw - overhang, cx + hw + overhang
        for j in range(hd + overhang):
            y = wall_top + 1 - overhang + j
            zo = hd + overhang - j
            for x in range(xlo, xhi + 1):
                stair(d, eave, x, y, cz - zo, "south")
                stair(d, eave, x, y, cz + zo, "north")
        for k in range(hd):
            y = wall_top + 1 + k
            half = hd - 1 - k
            for x in (cx - hw, cx + hw):
                for z in range(cz - half, cz + half + 1):
                    mat = gable_mat
                    if gable_timber:
                        if k == 0 or half == 0 or abs(z - cz) == half:
                            mat = gable_timber
                    d.put(x, y, z, mat)
                if gable_window and k <= 1 and half >= 1:
                    for z in range(cz - min(1, half), cz + min(1, half) + 1):
                        d.put(x, y, z, window_mat)
                    if attic_light:
                        sign = 1 if x > cx else -1
                        light(d, x - sign, y, cz)
        for x in range(xlo, xhi + 1):
            slab(d, ridge_mat, x, wall_top + hd + 1, cz, "bottom")


def hip(d, cx, cz, hw, hd, wall_top, eave="dark_prismarine", overhang=1, ridge_mat=None,
        corner_mat=None):
    ridge_mat = ridge_mat or eave
    corner_mat = corner_mat or eave
    layers = max(hw, hd) + overhang
    for i in range(layers + 1):
        y = wall_top + 1 - overhang + i
        hx = max(0, hw + overhang - i)
        hz = max(0, hd + overhang - i)
        if hx == 0 and hz == 0:
            slab(d, ridge_mat, cx, y, cz, "bottom")
            break
        if hx > 0 and hz > 0:
            for x in range(cx - hx + 1, cx + hx):
                stair(d, eave, x, y, cz - hz, "south")
                stair(d, eave, x, y, cz + hz, "north")
            for z in range(cz - hz + 1, cz + hz):
                stair(d, eave, cx - hx, y, z, "east")
                stair(d, eave, cx + hx, y, z, "west")
            for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                d.put(cx + sx * hx, y, cz + sz * hz, corner_mat)
        elif hz == 0:
            for x in range(cx - hx + 1, cx + hx):
                slab(d, ridge_mat, x, y, cz, "bottom")
            stair(d, eave, cx - hx, y, cz, "east")
            stair(d, eave, cx + hx, y, cz, "west")
        else:
            for z in range(cz - hz + 1, cz + hz):
                slab(d, ridge_mat, cx, y, z, "bottom")
            stair(d, eave, cx, y, cz - hz, "south")
            stair(d, eave, cx, y, cz + hz, "north")


def pyramid(d, cx, cz, half, wall_top, eave="dark_prismarine", overhang=1, ridge_mat=None,
            corner_mat=None, upturn_tip=None):
    ridge_mat = ridge_mat or eave
    corner_mat = corner_mat or eave
    layers = half + overhang
    for i in range(layers + 1):
        y = wall_top + 1 - overhang + i
        h = half + overhang - i
        if h <= 0:
            slab(d, ridge_mat, cx, y, cz, "bottom")
            break
        for x in range(cx - h + 1, cx + h):
            stair(d, eave, x, y, cz - h, "south")
            stair(d, eave, x, y, cz + h, "north")
        for z in range(cz - h + 1, cz + h):
            stair(d, eave, cx - h, y, z, "east")
            stair(d, eave, cx + h, y, z, "west")
        for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            px, pz = cx + sx * h, cz + sz * h
            if i == 0 and upturn_tip:
                d.put(px, y, pz, blk(part_base(eave) + "_stairs", facing=("east" if sx > 0 else "west"), half="bottom"))
                d.put(px, y + 1, pz, upturn_tip)
            else:
                d.put(px, y, pz, corner_mat)


def tier_roof(d, w, y0, eave="dark_prismarine", corner="prismarine_bricks",
              gold="gold_block", platform="prismarine_bricks"):
    """Chinese pagoda roof tier for walls of half-width w whose top block row is y0+2."""
    ye = y0 + 2
    he = w + 1
    ring_rect_stairs(d, 0, 0, he, ye, eave, corner)
    if gold:
        for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            d.put(sx * he, ye + 1, sz * he, gold)
    ring_rect_stairs(d, 0, 0, w, ye + 1, eave, corner)
    h = w - 1
    for x in range(-h, h + 1):
        for z in range(-h, h + 1):
            d.put(x, ye + 2, z, platform)


def disc(d, cx, cz, r, y, key):
    for dx in range(-int(r) - 1, int(r) + 2):
        for dz in range(-int(r) - 1, int(r) + 2):
            if dx * dx + dz * dz <= r * r + 0.5:
                d.put(cx + dx, y, cz + dz, key)


def ring(d, cx, cz, r, y, key, r_in=None):
    r_in = (r - 1.0) if r_in is None else r_in
    for dx in range(-int(r) - 1, int(r) + 2):
        for dz in range(-int(r) - 1, int(r) + 2):
            d2 = dx * dx + dz * dz
            if r_in * r_in <= d2 <= r * r + 0.5:
                d.put(cx + dx, y, cz + dz, key)


def cone(d, cx, cz, radii, y0, eave="deepslate_tiles", cap=None):
    stair_base = part_base(eave)
    for i, r in enumerate(radii):
        y = y0 + i
        for dx in range(-int(r) - 1, int(r) + 2):
            for dz in range(-int(r) - 1, int(r) + 2):
                d2 = dx * dx + dz * dz
                if d2 <= r * r + 0.5:
                    if d2 > (r - 1.05) ** 2:
                        if abs(dx) >= abs(dz):
                            facing = "west" if dx > 0 else "east"
                        else:
                            facing = "north" if dz > 0 else "south"
                        d.put(cx + dx, y, cz + dz, blk(stair_base + "_stairs", facing=facing, half="bottom"))
                    else:
                        d.put(cx + dx, y, cz + dz, eave)
    if cap:
        slab(d, cap, cx, y0 + len(radii), cz, "bottom")


def hash_pick(x, y, z, mod):
    return (x * 73856093 ^ y * 19349663 ^ z * 83492791) % mod


# ======================================================================================
# 0. 山村民居 - alpine cottage
# ======================================================================================
def cottage(d):
    # foundation / floor
    d.fill(-3, 0, -4, 3, 0, 2, "stone_bricks")
    d.fill(-2, 0, -3, 2, 0, 1, "polished_andesite")
    for x in (-3, 3):
        for z in (-4, 2):
            d.put(x, 0, z, "cobblestone")
    # walls
    for y in range(1, 5):
        for x in range(-3, 4):
            for z in range(-4, 3):
                if not (x in (-3, 3) or z in (-4, 2)):
                    continue
                corner = (x in (-3, 3) and z in (-4, 2))
                mat = "dark_oak_log" if corner else ("stripped_dark_oak_log" if y == 4 else "white_terracotta")
                d.put(x, y, z, mat)
    # side + back windows
    for x in (-3, 3):
        for y in (2, 3):
            d.put(x, y, -1, "glass_pane")
            light(d, x - (1 if x > 0 else -1), y, -1)
    for y in (2, 3):
        d.put(0, y, -4, "glass_pane")
        light(d, 0, y, -3)
    # front door + windows
    for y in (1, 2):
        d.put(0, y, 2, blk("dark_oak_door", facing="south", half=("lower" if y == 1 else "upper")))
    for x in (-2, 2):
        for y in (2, 3):
            d.put(x, y, 2, "glass_pane")
            light(d, x, y, 1)
    # roof (ridge along z)
    gable(d, 0, -1, 3, 3, 4, eave="deepslate_tiles", axis="z", overhang=1,
          gable_mat="white_terracotta", gable_timber="dark_oak_log",
          ridge_mat="deepslate_bricks", gable_window=True)
    # chimney
    d.column(2, 5, 8, -3, "cobblestone")
    d.put(2, 8, -3, "stone_bricks")
    # path, flowers, lantern posts
    for z in (3, 4, 5):
        d.put(0, 0, z, "dirt_path")
    for x in (-2, 2):
        d.put(x, 1, 3, "pink_petals")
    for x in (-3, 3):
        d.put(x, 1, 3, "spruce_fence")
        lantern(d, x, 2, 3)
    d.put(-2, 1, -5, "rose_bush")
    d.put(2, 1, -5, "pink_petals")
    d.put(1, 1, 3, "poppy")


# ======================================================================================
# 1. 敞厅 - xianxia open hall
# ======================================================================================
def open_hall(d):
    # two-step marble platform
    d.fill(-4, 0, -3, 4, 0, 3, "stone_bricks")
    d.fill(-3, 1, -3, 3, 1, 3, "smooth_quartz")
    for x in range(-2, 3):
        for z in range(-2, 3):
            if abs(x) <= 1 and abs(z) <= 1:
                d.put(x, 1, z, "red_wool")
    # stairs south / north
    for x in range(-1, 2):
        d.put(x, 0, 4, "stone_bricks")
        d.put(x, 0, -4, "stone_bricks")
        stair(d, "quartz", x, 1, 4, "north")
        stair(d, "quartz", x, 1, -4, "south")
    # columns
    for x in (-3, -1, 1, 3):
        for z in (-2, 2):
            d.column(x, 2, 5, z, "quartz_pillar")
    # beams
    for x in range(-3, 4):
        d.put(x, 6, -2, "dark_oak_log")
        d.put(x, 6, 2, "dark_oak_log")
    for z in range(-1, 2):
        d.put(-3, 6, z, "dark_oak_log")
        d.put(3, 6, z, "dark_oak_log")
    # balustrade (back + sides + front edges)
    for z in (-1, 0, 1):
        for x in (-3, 3):
            if d.get(x, 2, z) is None:
                d.put(x, 2, z, "smooth_quartz")
                slab(d, "smooth_quartz", x, 3, z, "bottom")
    for x in (-2, 0, 2):
        d.put(x, 2, -2, "smooth_quartz")
        slab(d, "smooth_quartz", x, 3, -2, "bottom")
    for x in (-2, 2):
        d.put(x, 2, 2, "smooth_quartz")
        slab(d, "smooth_quartz", x, 3, 2, "bottom")
    # roof + gold upturned corners + hanging lanterns
    hip(d, 0, 0, 3, 2, 6, eave="dark_prismarine", overhang=1,
        ridge_mat="prismarine_bricks", corner_mat="prismarine_bricks")
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(4 * sx, 7, 3 * sz, "gold_block")
    for x in (-2, 2):
        for z in (-2, 2):
            lantern(d, x, 5, z, hanging=True)
    for z in (-1, 1):
        lantern(d, 3, 5, z, hanging=True)
        lantern(d, -3, 5, z, hanging=True)
    # banners on front columns
    for x in (-3, 3):
        d.put(x, 4, 3, blk("red_banner", facing="south"))
    # central altar stand
    d.column(0, 2, 3, 0, "quartz_pillar")
    d.put(0, 4, 0, "gold_block")
    d.put(0, 5, 0, "lantern")
    # platform petals + path
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(3 * sx, 2, 3 * sz, "pink_petals")
    d.put(0, 0, 5, "dirt_path")
    d.put(-1, 0, 5, "dirt_path")
    d.put(1, 0, 5, "dirt_path")
    d.put(-2, 1, 5, "pink_petals")
    d.put(2, 1, 5, "pink_petals")


# ======================================================================================
# 2. 圆塔 - gothic round tower
# ======================================================================================
def round_tower(d):
    disc(d, 0, 0, 3.45, 0, "stone_bricks")
    ring(d, 0, 0, 3.45, 0, "cobblestone", 2.9)
    # thick base ring
    for y in (1, 2):
        ring(d, 0, 0, 3.9, y, "cobblestone", 2.45)
    # main walls
    for y in range(1, 12):
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                d2 = dx * dx + dz * dz
                if 2.45 * 2.45 <= d2 <= 3.45 * 3.45 + 0.5 and d.get(dx, y, dz) is None:
                    mat = "stone_bricks"
                    if hash_pick(dx, y, dz, 13) == 0:
                        mat = "mossy_stone_bricks"
                    elif hash_pick(dx, y, dz, 17) == 0:
                        mat = "cracked_stone_bricks"
                    d.put(dx, y, dz, mat)
    # protruding string course
    ring(d, 0, 0, 3.9, 6, "deepslate_bricks", 3.45)
    # corbel ring under roof
    ring(d, 0, 0, 3.9, 12, "deepslate_bricks", 2.6)
    # door
    for y in (1, 2):
        d.put(0, y, 3, blk("dark_oak_door", facing="south", half=("lower" if y == 1 else "upper")))
    # windows (ground floor)
    for x in (-3, 3):
        for y in (4, 5):
            d.put(x, y, 0, "blue_stained_glass_pane")
            light(d, x - (1 if x > 0 else -1), y, 0)
    for z in (-3, 3):
        for y in (4, 5):
            d.put(0, y, z, "blue_stained_glass_pane")
            light(d, 0, y, z - (1 if z > 0 else -1))
    # windows (upper floor)
    for x in (-3, 3):
        for y in (8, 9):
            d.put(x, y, 0, "glass_pane")
            light(d, x - (1 if x > 0 else -1), y, 0)
    for z in (-3, 3):
        for y in (8, 9):
            d.put(0, y, z, "glass_pane")
            light(d, 0, y, z - (1 if z > 0 else -1))
    # conical roof
    cone(d, 0, 0, [3.5, 3.0, 2.45, 1.9, 1.35, 0.8], 13, eave="deepslate_tiles", cap="deepslate_bricks")
    d.put(0, 20, 0, "gold_block")
    d.put(0, 21, 0, "lantern")
    # ground decorations
    for z in (4,):
        d.put(0, 0, z, "dirt_path")
    d.put(-2, 1, 4, "poppy")
    d.put(2, 1, 4, "pink_petals")


# ======================================================================================
# 3. 凉亭 - xianxia pavilion
# ======================================================================================
def pavilion(d):
    d.fill(-3, 0, -3, 3, 0, 3, "stone_bricks")
    d.fill(-2, 1, -2, 2, 1, 2, "smooth_quartz")
    for x in range(-1, 2):
        stair(d, "quartz", x, 1, 3, "north")
        stair(d, "quartz", x, 1, -3, "south")
    for x in (-2, 2):
        for z in (-2, 2):
            d.column(x, 2, 5, z, "quartz_pillar")
    for x in range(-2, 3):
        d.put(x, 6, -2, "dark_oak_log")
        d.put(x, 6, 2, "dark_oak_log")
    for z in (-1, 0, 1):
        d.put(-2, 6, z, "dark_oak_log")
        d.put(2, 6, z, "dark_oak_log")
    pyramid(d, 0, 0, 2, 6, eave="dark_prismarine", overhang=1, ridge_mat="prismarine_bricks",
            corner_mat="prismarine_bricks", upturn_tip="gold_block")
    # balustrade
    for x in (-1, 0, 1):
        if not (x == 0 and True):
            pass
    for x in (-1, 0, 1):
        d.put(x, 2, -2, "smooth_quartz")
        slab(d, "smooth_quartz", x, 3, -2, "bottom")
    for z in (-1, 0, 1):
        for x in (-2, 2):
            d.put(x, 2, z, "smooth_quartz")
            slab(d, "smooth_quartz", x, 3, z, "bottom")
    for x in (-1, 1):
        d.put(x, 2, 2, "smooth_quartz")
        slab(d, "smooth_quartz", x, 3, 2, "bottom")
    # hanging lanterns + banners
    for z in (-2, 2):
        lantern(d, 0, 5, z, hanging=True)
    for x in (-2, 2):
        lantern(d, x, 5, 0, hanging=True)
    for x in (-2, 2):
        d.put(x, 3, 3, blk("red_banner", facing="south"))
    # floor inlay + petals
    for x in (-1, 0, 1):
        for z in (-1, 0, 1):
            d.put(x, 1, z, "red_wool")
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(3 * sx, 1, 3 * sz, "pink_petals")


# ======================================================================================
# 4. 石墙遗址 - gothic ruins
# ======================================================================================
def ruins(d):
    # paved floor
    for x in range(-4, 5):
        for z in range(-4, 5):
            h = hash_pick(x, 0, z, 9)
            mat = "stone_bricks" if h < 5 else ("mossy_stone_bricks" if h == 5 else ("cracked_stone_bricks" if h == 6 else "cobblestone"))
            d.put(x, 0, z, mat)

    def wall(x, z, h, base="stone_bricks"):
        for y in range(1, h + 1):
            k = hash_pick(x, y, z, 11)
            mat = base
            if k == 0:
                mat = "mossy_stone_bricks"
            elif k == 1:
                mat = "cracked_stone_bricks"
            d.put(x, y, z, mat)

    # north wall (with window gap at x=-1..0)
    for x in range(-4, 5):
        if x in (-1, 0):
            wall(x, -4, 4)
            d.put(x, 2, -4, "blue_stained_glass_pane")
            d.put(x, 3, -4, "red_stained_glass_pane")
        elif x == 1:
            wall(x, -4, 1)
        elif x >= 2:
            wall(x, -4, 5)
        else:
            wall(x, -4, 4)
    # west wall
    for z in range(-4, 5):
        if z <= -1:
            wall(-4, z, 3)
        elif z <= 1:
            wall(-4, z, 1)
        else:
            wall(-4, z, 4)
    # east wall
    for z in range(-4, 5):
        if z <= -1:
            wall(4, z, 2)
        elif z <= 2:
            wall(4, z, 3)
        else:
            wall(4, z, 1)
    # south wall with an arch doorway (x=-1..1)
    wall(-4, 4, 3)
    wall(-3, 4, 2)
    wall(-2, 4, 1)
    wall(-1, 4, 4)
    wall(1, 4, 4)
    stair(d, "stone_brick", -1, 5, 4, "east")
    stair(d, "stone_brick", 1, 5, 4, "west")
    slab(d, "stone_brick", 0, 5, 4, "top")
    wall(2, 4, 2)
    wall(3, 4, 1)
    # north-east tower stump
    for y in range(1, 8):
        for x in (2, 3, 4):
            for z in (-4, -3, -2):
                if x in (2, 4) or z in (-4, -2):
                    k = hash_pick(x, y, z, 11)
                    mat = "stone_bricks"
                    if k == 0:
                        mat = "mossy_stone_bricks"
                    elif k == 1:
                        mat = "cracked_stone_bricks"
                    d.put(x, y, z, mat)
    for x in (2, 4):
        for z in (-4, -2):
            d.put(x, 8, z, "stone_bricks")
    d.put(3, 8, -4, "stone_bricks")
    d.put(3, 8, -2, "mossy_stone_bricks")
    for y in (3, 4):
        d.put(4, y, -3, "blue_stained_glass_pane")
        light(d, 3, y, -3)
    for y in (1, 2):
        d.put(3, y, -2, blk("dark_oak_door", facing="south", half=("lower" if y == 1 else "upper")))
    # rubble + fallen pillar
    d.put(1, 1, 2, "stone_bricks")
    d.put(2, 1, 2, "stone_bricks")
    d.put(3, 1, 2, "cracked_stone_bricks")
    d.put(2, 1, 1, "cobblestone")
    d.put(-2, 1, 1, "cobblestone")
    d.put(-3, 1, 0, "mossy_stone_bricks")
    # vegetation
    d.put(3, 1, 3, "rose_bush")
    d.put(-3, 1, 3, "moss_block")
    d.put(-3, 1, 2, "pink_petals")
    d.put(-2, 1, -2, "short_grass")
    d.put(0, 1, 2, "pink_petals")
    d.put(3, 1, 1, "short_grass")


# ======================================================================================
# 5. 山门 - xianxia mountain gate
# ======================================================================================
def gate(d):
    # paving
    d.fill(-4, 0, 0, 4, 0, 0, "stone_bricks")
    for z in (-2, -1, 1, 2, 3):
        for x in (-1, 0, 1):
            d.put(x, 0, z, "dirt_path")
    # pillars
    for x in (-2, 2):
        d.put(x, 0, 0, "polished_andesite")
        d.column(x, 1, 5, 0, "quartz_pillar")
    # wing walls
    for x in (-4, -3, 3, 4):
        d.put(x, 1, 0, "stone_bricks")
        d.put(x, 2, 0, "white_terracotta")
        slab(d, "dark_oak", x, 3, 0, "bottom")
    # lintel beam
    for x in range(-3, 4):
        d.put(x, 5, 0, "dark_oak_log")
    d.put(0, 6, 0, "stripped_dark_oak_log")
    # roof
    hip(d, 0, 0, 3, 1, 5, eave="dark_prismarine", overhang=1,
        ridge_mat="prismarine_bricks", corner_mat="prismarine_bricks")
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(4 * sx, 6, 2 * sz, "gold_block")
    # banner + lanterns under the lintel
    d.put(0, 4, 0, blk("red_banner", facing="south"))
    for x in (-1, 1):
        lantern(d, x, 4, 0, hanging=True)
    # flowers
    for x in (-3, 3):
        d.put(x, 1, 1, "pink_petals")
        d.put(x, 1, 2, "poppy")
    d.put(-4, 1, -1, "pink_petals")
    d.put(4, 1, -1, "pink_petals")


# ======================================================================================
# 6. 商队客栈 - alpine caravanserai
# ======================================================================================
def caravanserai(d):
    # floor
    d.fill(-4, 0, -4, 4, 0, 0, "stone_bricks")
    d.fill(-3, 0, -3, 3, 0, -1, "spruce_planks")
    d.fill(-4, 0, 1, 4, 0, 4, "dirt_path")
    # walls
    for y in range(1, 8):
        for x in range(-4, 5):
            for z in range(-4, 1):
                if not (x in (-4, 4) or z in (-4, 0)):
                    continue
                corner = (x in (-4, 4) and z in (-4, 0))
                mid = ((z in (-4, 0) and x in (-2, 2)) or (x in (-4, 4) and z == -2))
                if corner or mid:
                    mat = "dark_oak_log"
                elif y == 1:
                    mat = "stone_bricks"
                elif y in (4, 7):
                    mat = "dark_oak_log"
                else:
                    mat = "white_terracotta"
                d.put(x, y, z, mat)
    # side windows at z=-1? (posts at z=-2 on side walls); use z=-1 rows instead
    # front double door (ground) and single upper door
    for x in (-1, 0):
        for y in (1, 2):
            d.put(x, y, 0, blk("dark_oak_door", facing="south", half=("lower" if y == 1 else "upper")))
    for y in (5, 6):
        d.put(0, y, 0, blk("dark_oak_door", facing="south", half=("lower" if y == 5 else "upper")))
    # front ground windows
    for x in (-3, 3):
        for y in (2, 3):
            d.put(x, y, 0, "glass_pane")
            light(d, x, y, -1)
    for x in (-3, -1, 3):
        for y in (5, 6):
            d.put(x, y, 0, "glass_pane")
            light(d, x, y, -1)
    # side windows
    for x in (-4, 4):
        for y in (2, 3):
            d.put(x, y, -1, "glass_pane")
            light(d, x - (1 if x > 0 else -1), y, -1)
        for y in (5, 6):
            d.put(x, y, -1, "glass_pane")
            light(d, x - (1 if x > 0 else -1), y, -1)
    # back windows
    for x in (-1, 1):
        for y in (2, 3):
            d.put(x, y, -4, "glass_pane")
            light(d, x, y, -3)
        for y in (5, 6):
            d.put(x, y, -4, "glass_pane")
            light(d, x, y, -3)
    # balcony at z=1, y=4 + railing y=5
    for x in range(-3, 4):
        d.put(x, 4, 1, "spruce_planks")
    for x in (-3, -2, -1, 1, 2, 3):
        d.put(x, 5, 1, "spruce_fence")
    for x in (-3, 3):
        d.put(x, 3, 1, "spruce_fence")
    # hanging lanterns under balcony
    for x in (-1, 1):
        lantern(d, x, 3, 1, hanging=True)
    # roof (ridge along x)
    gable(d, 0, -2, 4, 2, 7, eave="deepslate_tiles", axis="x", overhang=1,
          gable_mat="white_terracotta", gable_timber="dark_oak_log",
          ridge_mat="deepslate_bricks", gable_window=True)
    # yard props
    d.put(3, 1, 2, "barrel")
    d.put(3, 1, 3, "barrel")
    d.put(-3, 1, 2, "hay_block")
    d.put(-3, 1, 3, "hay_block")
    d.put(-2, 1, 3, "pink_petals")
    d.put(-1, 1, 4, "pink_petals")
    d.put(1, 1, 4, "pink_petals")
    for x in (-4, 4):
        d.put(x, 1, 4, "spruce_fence")
        lantern(d, x, 2, 4)
    d.put(4, 1, 2, "spruce_fence")
    d.put(4, 2, 2, "lantern")


# ======================================================================================
# 7. 水井 - pureland well
# ======================================================================================
def well(d):
    d.fill(-3, 0, -3, 3, 0, 3, "polished_diorite")
    d.fill(-1, 0, -1, 1, 0, 1, "water")
    for x in range(-2, 3):
        for z in range(-2, 3):
            if max(abs(x), abs(z)) == 2:
                d.put(x, 0, z, "smooth_quartz")
                d.put(x, 1, z, "smooth_quartz")
    # posts
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.clear(2 * sx, 0, 2 * sz, 2 * sx, 4, 2 * sz)
            d.column(2 * sx, 0, 4, 2 * sz, "quartz_pillar")
    # beams at y=4
    for x in (-1, 0, 1):
        d.put(x, 4, 2, "smooth_quartz")
        d.put(x, 4, -2, "smooth_quartz")
        d.put(2, 4, x, "smooth_quartz")
        d.put(-2, 4, x, "smooth_quartz")
    # roof
    hip(d, 0, 0, 2, 2, 4, eave="prismarine_bricks", overhang=1,
        ridge_mat="prismarine", corner_mat="oxidized_copper")
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(3 * sx, 5, 3 * sz, "gold_block")
    # rim petals + hanging lanterns
    for x, z in ((0, 2), (0, -2), (2, 0), (-2, 0)):
        d.put(x, 2, z, "pink_petals")
    for z in (-2, 2):
        lantern(d, 0, 3, z, hanging=True)
    # garden
    d.put(3, 1, 3, "rose_bush")
    d.put(-3, 1, 3, "pink_petals")
    d.put(-3, 1, -3, "poppy")
    d.put(3, 1, -3, "pink_petals")


# ======================================================================================
# 8. 瞭望台 - alpine watchpost
# ======================================================================================
def watchpost(d):
    d.fill(-2, 0, -2, 2, 0, 2, "stone_bricks")
    d.fill(-1, 0, -1, 1, 0, 1, "spruce_planks")
    for x in (-2, 2):
        for z in (-2, 2):
            d.put(x, 0, z, "cobblestone")
            d.column(x, 1, 7, z, "dark_oak_log")
    # lower walls
    for y in (1, 2):
        for x in range(-1, 2):
            d.put(x, y, 2, "spruce_planks")
            d.put(x, y, -2, "spruce_planks")
        for z in range(-1, 2):
            d.put(2, y, z, "spruce_planks")
            d.put(-2, y, z, "spruce_planks")
    for x in range(-1, 2):
        d.put(x, 3, 2, "white_terracotta")
        d.put(x, 3, -2, "white_terracotta")
    for z in range(-1, 2):
        d.put(2, 3, z, "white_terracotta")
        d.put(-2, 3, z, "white_terracotta")
    # door + windows
    for y in (1, 2):
        d.put(0, y, 2, blk("dark_oak_door", facing="south", half=("lower" if y == 1 else "upper")))
    for z in (0,):
        for x in (-2, 2):
            for y in (2, 3):
                d.put(x, y, z, "glass_pane")
                light(d, x - (1 if x > 0 else -1), y, z)
    # platform y=4
    d.fill(-2, 4, -2, 2, 4, 2, "spruce_planks")
    for x in (-2, 2):
        for z in (-2, 2):
            d.put(x, 4, z, "dark_oak_log")
    # railing y=5
    for x in range(-2, 3):
        if x != 0:
            d.put(x, 5, 2, "spruce_fence")
        d.put(x, 5, -2, "spruce_fence")
    for z in (-1, 0, 1):
        d.put(-2, 5, z, "spruce_fence")
        d.put(2, 5, z, "spruce_fence")
    # top beams y=7
    for x in range(-2, 3):
        d.put(x, 7, -2, "dark_oak_log")
        d.put(x, 7, 2, "dark_oak_log")
    for z in (-1, 0, 1):
        d.put(-2, 7, z, "dark_oak_log")
        d.put(2, 7, z, "dark_oak_log")
    hip(d, 0, 0, 2, 2, 7, eave="deepslate_tiles", overhang=1,
        ridge_mat="deepslate_bricks", corner_mat="deepslate_bricks")
    for z in (-2, 2):
        lantern(d, 0, 6, z, hanging=True)
    # path + lantern post + flowers
    for x in (-1, 0, 1):
        d.put(x, 0, 3, "dirt_path")
    d.put(2, 1, 3, "spruce_fence")
    lantern(d, 2, 2, 3)
    d.put(-2, 1, 3, "pink_petals")


# ======================================================================================
# 9. 祭坛 - pureland shrine
# ======================================================================================
def shrine(d):
    d.fill(-4, 0, -4, 4, 0, 4, "smooth_quartz")
    d.fill(-3, 1, -3, 3, 1, 3, "smooth_quartz")
    d.fill(-2, 2, -2, 2, 2, 2, "quartz_block")
    # stairs south / north
    for x in range(-3, 4):
        stair(d, "quartz", x, 1, 4, "north")
        stair(d, "quartz", x, 1, -4, "south")
    for x in range(-2, 3):
        stair(d, "quartz", x, 2, 3, "north")
        stair(d, "quartz", x, 2, -3, "south")
    # petals along the level-2 edge
    for z in range(-3, 4):
        for x in (-3, 3):
            d.put(x, 2, z, "pink_petals")
    for x in (-3, 3):
        for z in (-3, 3):
            d.put(x, 2, z, "pink_petals")
    # rose bushes on the base corners
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(4 * sx, 1, 4 * sz, "rose_bush")
    # altar centre
    d.column(0, 3, 4, 0, "quartz_pillar")
    d.put(0, 5, 0, "gold_block")
    d.put(0, 6, 0, "lantern")
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(sx, 3, sz, "rose_bush")
    for x, z in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        d.put(x, 3, z, "pink_petals")
    # columns
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.column(2 * sx, 3, 6, 2 * sz, "quartz_pillar")
    # beams y=7
    for x in range(-1, 2):
        d.put(x, 7, 2, "smooth_quartz")
        d.put(x, 7, -2, "smooth_quartz")
        d.put(2, 7, x, "smooth_quartz")
        d.put(-2, 7, x, "smooth_quartz")
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(2 * sx, 7, 2 * sz, "smooth_quartz")
    hip(d, 0, 0, 2, 2, 7, eave="prismarine_bricks", overhang=1,
        ridge_mat="prismarine", corner_mat="prismarine_bricks")
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(3 * sx, 8, 3 * sz, "gold_block")
    d.put(0, 10, 0, "gold_block")
    for z in (-2, 2):
        lantern(d, 0, 6, z, hanging=True)
    for x in (-2, 2):
        lantern(d, x, 6, 0, hanging=True)
    # front path + petals
    d.put(-1, 0, 5, "polished_diorite")
    d.put(0, 0, 5, "polished_diorite")
    d.put(1, 0, 5, "polished_diorite")
    d.put(-2, 1, 5, "pink_petals")
    d.put(2, 1, 5, "pink_petals")


# ======================================================================================
# 10. 驿站 - gothic waystation
# ======================================================================================
def waystation(d):
    d.fill(-3, 0, -4, 3, 0, 2, "stone_bricks")
    d.fill(-2, 0, -3, 2, 0, 1, "polished_andesite")
    # walls
    for y in range(1, 6):
        for x in range(-3, 4):
            for z in range(-4, 3):
                if not (x in (-3, 3) or z in (-4, 2)):
                    continue
                mat = "chiseled_stone_bricks" if y == 5 else "stone_bricks"
                d.put(x, y, z, mat)
    # door
    for y in (1, 2):
        d.put(0, y, 2, blk("dark_oak_door", facing="south", half=("lower" if y == 1 else "upper")))
    # windows
    for x in (-2, 2):
        for y in (3, 4):
            d.put(x, y, 2, "blue_stained_glass_pane")
            light(d, x, y, 1)
    for z in (-1,):
        for x in (-3, 3):
            for y in (2, 3, 4):
                d.put(x, y, z, "blue_stained_glass_pane")
                light(d, x - (1 if x > 0 else -1), y, z)
    for y in (3, 4):
        d.put(0, y, -4, "blue_stained_glass_pane")
        light(d, 0, y, -3)
    # buttresses
    for sx in (-1, 1):
        for z in (-3, -1, 1):
            for y in range(1, 4):
                d.put(4 * sx, y, z, "stone_brick_wall")
            stair(d, "stone_brick", 4 * sx, 4, z, ("west" if sx > 0 else "east"))
    # roof (ridge along x)
    gable(d, 0, -1, 3, 3, 5, eave="deepslate_tiles", axis="x", overhang=1,
          gable_mat="stone_bricks", ridge_mat="deepslate_bricks",
          gable_window=True, window_mat="blue_stained_glass_pane")
    # ridge cross
    for y in range(10, 14):
        d.put(0, y, -1, "stone_brick_wall")
    d.put(0, 12, -2, "stone_brick_wall")
    d.put(0, 12, 0, "stone_brick_wall")
    # porch lantern + path + garden
    lantern(d, 0, 4, 3, hanging=True)
    for x in (-1, 0, 1):
        d.put(x, 0, 3, "dirt_path")
        d.put(x, 0, 4, "dirt_path")
        d.put(x, 0, 5, "dirt_path")
    d.put(2, 1, 4, "spruce_fence")
    lantern(d, 2, 2, 4)
    d.put(-2, 1, 4, "poppy")
    d.put(2, 1, 5, "pink_petals")


# ======================================================================================
# 11. 路亭 - xianxia roadside pavilion
# ======================================================================================
def road_pavilion(d):
    d.fill(-2, 0, -2, 2, 0, 2, "stone_bricks")
    d.fill(-2, 1, -2, 2, 1, 2, "smooth_quartz")
    for x in range(-1, 2):
        d.put(x, 0, 3, "stone_bricks")
        d.put(x, 0, -3, "stone_bricks")
        stair(d, "quartz", x, 1, 3, "north")
        stair(d, "quartz", x, 1, -3, "south")
    for x in (-2, 2):
        for z in (-2, 2):
            d.column(x, 2, 5, z, "quartz_pillar")
    for x in range(-2, 3):
        d.put(x, 6, -2, "dark_oak_log")
        d.put(x, 6, 2, "dark_oak_log")
    for z in range(-1, 2):
        d.put(-2, 6, z, "dark_oak_log")
        d.put(2, 6, z, "dark_oak_log")
    hip(d, 0, 0, 2, 2, 6, eave="dark_prismarine", overhang=1,
        ridge_mat="prismarine_bricks", corner_mat="prismarine_bricks")
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(3 * sx, 7, 3 * sz, "gold_block")
    # benches
    for x in (-1, 0, 1):
        d.put(x, 2, -2, blk("dark_oak_slab", type="bottom"))
    for z in (-1, 0, 1):
        d.put(-2, 2, z, blk("dark_oak_slab", type="bottom"))
        d.put(2, 2, z, blk("dark_oak_slab", type="bottom"))
    # red carpet inlay
    for x in (-1, 0, 1):
        for z in (-1, 0, 1):
            d.put(x, 1, z, "red_wool")
    for z in (-2, 2):
        lantern(d, 0, 5, z, hanging=True)
    # flowers
    d.put(-3, 1, 0, "pink_petals")
    d.put(3, 1, 1, "rose_bush")
    d.put(-3, 1, -1, "poppy")


# ======================================================================================
# 12. 三角木屋 - alpine A-frame
# ======================================================================================
def aframe(d):
    d.fill(-5, 0, -4, 5, 0, 3, "stone_bricks")
    d.fill(-4, 0, -3, 4, 0, 2, "spruce_planks")
    for x in (-5, 5):
        for z in (-4, 3):
            d.put(x, 0, z, "cobblestone")
    # big A-frame roof, base 9 wide (x=-4..4), front/back gables at z=+-3
    gable(d, 0, 0, 4, 3, 0, eave="deepslate_tiles", axis="z", overhang=1,
          gable_mat="white_terracotta", gable_timber="dark_oak_log",
          ridge_mat="deepslate_bricks", gable_window=False)
    # front gable: door + large glazing (z=3)
    for y in (1, 2):
        d.put(0, y, 3, blk("dark_oak_door", facing="south", half=("lower" if y == 1 else "upper")))
    for x in (-2, -1, 1, 2):
        d.put(x, 2, 3, "glass_pane")
        light(d, x, 2, 2)
    d.put(0, 3, 3, "glass_pane")
    light(d, 0, 3, 2)
    # back gable glazing (z=-3)
    for x in (-1, 0, 1):
        d.put(x, 2, -3, "glass_pane")
        light(d, x, 2, -2)
    # timber corner posts
    for z in (-3, 3):
        for x in (-3, 3):
            d.put(x, 1, z, "dark_oak_log")
    # path + flowers + lantern post
    for z in (4, 5):
        d.put(0, 0, z, "dirt_path")
    for x in (-2, 2):
        d.put(x, 1, 4, "pink_petals")
    d.put(3, 1, 4, "spruce_fence")
    lantern(d, 3, 2, 4)
    d.put(-3, 1, 4, "rose_bush")


# ======================================================================================
# 13. 风车 - alpine windmill
# ======================================================================================
def windmill(d):
    disc(d, 0, 0, 2.3, 0, "stone_bricks")
    # base + walls
    for y in (1, 2):
        ring(d, 0, 0, 2.6, y, "cobblestone", 1.3)
    for y in range(1, 12):
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                d2 = dx * dx + dz * dz
                if 1.3 * 1.3 <= d2 <= 2.3 * 2.3 + 0.5 and d.get(dx, y, dz) is None:
                    d.put(dx, y, dz, "white_terracotta")
    # timber bands
    ring(d, 0, 0, 2.9, 9, "dark_oak_log", 1.3)
    ring(d, 0, 0, 2.6, 3, "dark_oak_log", 1.3)
    ring(d, 0, 0, 2.9, 12, "deepslate_bricks", 1.0)
    # door
    for y in (1, 2):
        d.put(0, y, 2, blk("dark_oak_door", facing="south", half=("lower" if y == 1 else "upper")))
    # windows
    for x in (-2, 2):
        for y in (5, 6):
            d.put(x, y, 0, "glass_pane")
            light(d, x - (1 if x > 0 else -1), y, 0)
    for z in (-2, 2):
        for y in (5, 6):
            d.put(0, y, z, "glass_pane")
            light(d, 0, y, z - (1 if z > 0 else -1))
    # conical cap
    cone(d, 0, 0, [2.9, 2.3, 1.6, 0.9], 13, eave="deepslate_tiles", cap="deepslate_bricks")
    # hub + sails (plane z=3)
    d.put(0, 9, 3, "dark_oak_log")
    for y in (10, 11, 12, 13):
        d.put(0, y, 3, "spruce_fence")
        d.put(1, y, 3, "white_wool")
    for y in (5, 6, 7, 8):
        d.put(0, y, 3, "spruce_fence")
        d.put(-1, y, 3, "white_wool")
    for x in (1, 2, 3, 4):
        d.put(x, 9, 3, "spruce_fence")
        d.put(x, 10, 3, "white_wool")
    for x in (-4, -3, -2, -1):
        d.put(x, 9, 3, "spruce_fence")
        d.put(x, 8, 3, "white_wool")
    # path + lantern + flowers
    for z in (3, 4, 5):
        d.put(0, 0, z, "dirt_path")
    for x in (-2, 2):
        d.put(x, 1, 4, "spruce_fence")
        lantern(d, x, 2, 4)
    d.put(-3, 1, 4, "pink_petals")
    d.put(3, 1, 4, "poppy")


# ======================================================================================
# 14. 灯塔 - gothic lighthouse
# ======================================================================================
def lighthouse(d):
    disc(d, 0, 0, 2.3, 0, "stone_bricks")
    for y in (1, 2):
        ring(d, 0, 0, 2.6, y, "cobblestone", 1.4)
    # striped shaft
    for y in range(3, 13):
        if y in (3, 4, 7, 8, 11, 12):
            mat = "white_terracotta"
        else:
            mat = "stone_bricks"
        if y == 12:
            mat = "deepslate_bricks"
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                d2 = dx * dx + dz * dz
                if 1.45 * 1.45 <= d2 <= 2.55 * 2.55 + 0.5 and d.get(dx, y, dz) is None:
                    d.put(dx, y, dz, mat)
    # door
    for y in (1, 2):
        d.put(0, y, 2, blk("dark_oak_door", facing="south", half=("lower" if y == 1 else "upper")))
    # windows
    for x in (-2, 2):
        for y in (5, 6):
            d.put(x, y, 0, "blue_stained_glass_pane")
            light(d, x - (1 if x > 0 else -1), y, 0)
    for z in (-2, 2):
        for y in (9, 10):
            d.put(0, y, z, "blue_stained_glass_pane")
            light(d, 0, y, z - (1 if z > 0 else -1))
    # gallery floor at y=12 (full disc r=3.4)
    disc(d, 0, 0, 3.4, 12, "deepslate_bricks")
    # gallery railing y=13
    ring(d, 0, 0, 3.4, 13, "dark_oak_fence", 2.6)
    # lantern room y=13..15 glass walls + sea lantern core
    for y in (13, 14, 15):
        ring(d, 0, 0, 2.55, y, "glass", 1.45)
    d.column(0, 13, 15, 0, "sea_lantern")
    # cap ring y=16 + roof cone
    ring(d, 0, 0, 2.75, 16, "deepslate_bricks", 1.0)
    cone(d, 0, 0, [2.9, 2.2, 1.5, 0.8], 17, eave="deepslate_tiles", cap="deepslate_bricks")
    d.put(0, 22, 0, "gold_block")
    # path + lanterns + flowers
    for z in (3, 4):
        d.put(0, 0, z, "dirt_path")
    for x in (-2, 2):
        d.put(x, 1, 4, "spruce_fence")
        lantern(d, x, 2, 4)
    d.put(-3, 1, 3, "pink_petals")
    d.put(3, 1, 3, "poppy")


# ======================================================================================
# 15. 宝塔 - xianxia pagoda (3 tiers)
# ======================================================================================
def pagoda(d):
    # base
    d.fill(-4, 0, -4, 4, 0, 4, "stone_bricks")
    d.fill(-3, 1, -3, 3, 1, 3, "smooth_quartz")
    for x in range(-1, 2):
        d.put(x, 0, 5, "stone_bricks")
        stair(d, "quartz", x, 1, 5, "north")
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(4 * sx, 1, 4 * sz, "pink_petals")
    # tier 1 walls: w=3, y=2..4
    for y in (2, 3, 4):
        for x in range(-3, 4):
            for z in range(-3, 4):
                if not (x in (-3, 3) or z in (-3, 3)):
                    continue
                corner = (x in (-3, 3) and z in (-3, 3))
                mat = "dark_oak_log" if corner else "quartz_block"
                if y == 2 and not corner:
                    mat = "white_terracotta"
                d.put(x, y, z, mat)
    # tier1 door + windows
    for y in (2, 3):
        d.put(0, y, 3, blk("dark_oak_door", facing="south", half=("lower" if y == 2 else "upper")))
    for x in (-2, 2):
        for y in (3, 4):
            d.put(x, y, 3, "white_stained_glass_pane")
            light(d, x, y, 2)
    for z in (-1, 0, 1):
        for x in (-3, 3):
            for y in (3, 4):
                d.put(x, y, z, "white_stained_glass_pane")
        # lights for side windows
    for x in (-3, 3):
        for y in (3, 4):
            light(d, x - (1 if x > 0 else -1), y, 0)
    for y in (3, 4):
        d.put(0, y, -3, "white_stained_glass_pane")
        light(d, 0, y, -2)
    # roof 1
    tier_roof(d, 3, 2)
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(4 * sx, 3, 4 * sz, "lantern")
    # tier 2 walls: w=2, y=7..9
    for y in (7, 8, 9):
        for x in range(-2, 3):
            for z in range(-2, 3):
                if not (x in (-2, 2) or z in (-2, 2)):
                    continue
                corner = (x in (-2, 2) and z in (-2, 2))
                d.put(x, y, z, "dark_oak_log" if corner else "smooth_quartz")
    for x in (-2, 2):
        for y in (8,):
            d.put(x, y, 0, "white_stained_glass_pane")
            light(d, x - (1 if x > 0 else -1), y, 0)
    for z in (-2, 2):
        for y in (8,):
            d.put(0, y, z, "white_stained_glass_pane")
            light(d, 0, y, z - (1 if z > 0 else -1))
    tier_roof(d, 2, 7)
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(3 * sx, 8, 3 * sz, "lantern")
    # tier 3 walls: w=1, y=12..14
    for y in (12, 13, 14):
        for x in range(-1, 2):
            for z in range(-1, 2):
                if not (x in (-1, 1) or z in (-1, 1)):
                    continue
                d.put(x, y, z, "smooth_quartz")
    for z in (-1, 1):
        d.put(0, 13, z, "white_stained_glass_pane")
    for x in (-1, 1):
        d.put(x, 13, 0, "white_stained_glass_pane")
    light(d, 0, 13, 0)
    light(d, 0, 14, 0)
    tier_roof(d, 1, 12)
    # finial
    d.put(0, 17, 0, "gold_block")
    d.put(0, 18, 0, "lantern")
    # hanging lanterns under eave 1
    for x in (-4, 4):
        lantern(d, x, 3, 0, hanging=True)
    for z in (-4, 4):
        lantern(d, 0, 3, z, hanging=True)


# ======================================================================================
# 16. 石拱门 - gothic archway
# ======================================================================================
def archway(d):
    # paving + path
    d.fill(-3, 0, -1, 3, 0, 1, "stone_bricks")
    for z in range(-2, 5):
        for x in (-1, 0, 1):
            d.put(x, 0, z, "dirt_path")
    # piers
    for x in (-3, -2, 2, 3):
        for z in (-1, 0, 1):
            d.put(x, 1, z, "cobblestone")
            for y in (2, 3, 4):
                d.put(x, y, z, "stone_bricks")
            d.put(x, 5, z, "deepslate_bricks")
    # arch lintel
    for x in (-1, 0, 1):
        for z in (-1, 0, 1):
            d.put(x, 5, z, "stone_bricks")
            d.put(x, 6, z, "deepslate_bricks")
    for x in range(-3, 4):
        for z in (-1, 0, 1):
            d.put(x, 7, z, "deepslate_bricks")
    # little roof ridge
    for x in range(-2, 3):
        d.put(x, 8, 0, "deepslate_tiles")
    slab(d, "deepslate_tiles", 0, 9, 0, "bottom")
    # cross finial
    for y in range(9, 12):
        d.put(0, y, 0, "stone_brick_wall")
    d.put(0, 11, 1, "stone_brick_wall")
    d.put(0, 11, -1, "stone_brick_wall")
    # lanterns on piers
    for x in (-3, 3):
        lantern(d, x, 6, 1)
    # path flowers + lantern posts
    for x in (-2, 2):
        d.put(x, 1, 3, "pink_petals")
    for x in (-3, 3):
        d.put(x, 1, 2, "spruce_fence")
        lantern(d, x, 2, 2)
    d.put(-4, 1, 0, "rose_bush")
    d.put(4, 1, 0, "pink_petals")


# ======================================================================================
# 17. 集市 - alpine market (3 stalls, striped awnings)
# ======================================================================================
def market(d):
    # central path
    for z in (2, 3, 4):
        for x in range(-3, 4):
            d.put(x, 0, z, "dirt_path")
    goods = [("dandelion", "poppy", "cornflower"),
             ("barrel", "pumpkinish", "allium"),
             ("hay_block", "barrel", None)]
    for si, x0 in enumerate((-4, -1, 2)):
        # base (2 wide x 3 deep)
        d.fill(x0, 0, -2, x0 + 1, 0, 0, "stone_bricks")
        # back posts
        for x in (x0, x0 + 1):
            d.column(x, 1, 3, -2, "dark_oak_log")
        # side walls (y=1..2) at z=-1
        for x in (x0, x0 + 1):
            for y in (1, 2):
                d.put(x, y, -1, "spruce_planks")
        # counter front y=1 + front posts y=2..3
        for x in (x0, x0 + 1):
            d.put(x, 1, 0, "oak_planks")
            d.put(x, 2, 0, "dark_oak_log")
            d.put(x, 3, 0, "dark_oak_log")
        # goods
        g = goods[si]
        for gi, key in enumerate(g):
            if key is None or key == "pumpkinish":
                continue
            d.put(x0 + gi % 2, 2, 0, key) if d.get(x0 + gi % 2, 2, 0) is None else None
        if si == 1:
            d.put(x0 + 1, 2, 0, "allium") if d.get(x0 + 1, 2, 0) is None else None
        # awning y=4, striped red/white along x, overhang 1
        for x in range(x0 - 1, x0 + 3):
            for z in range(-3, 2):
                d.put(x, 4, z, "red_wool" if (x % 2 == 0) else "white_wool")
        # hanging lantern
        lantern(d, x0, 3, 1, hanging=True)
    # barrels / hay outside
    d.put(-5, 1, 0, "hay_block")
    d.put(4, 1, 2, "barrel")
    d.put(4, 1, 3, "barrel")
    # flowers + lantern posts
    for x in (-5, 5):
        d.put(x, 1, 3, "spruce_fence")
        lantern(d, x, 2, 3)
    d.put(-4, 1, 2, "pink_petals")
    d.put(0, 1, 4, "pink_petals")


# ======================================================================================
# 18. 果园 - pureland orchard
# ======================================================================================
def orchard(d):
    # cross paths
    for z in range(-4, 5):
        for x in (-4, 4):
            pass
    for z in range(-4, 5):
        d.put(0, 0, z, "dirt_path")
    for x in range(-4, 5):
        d.put(x, 0, 0, "dirt_path")
    # low marble wall around perimeter r=4 with gates at the cross paths
    for x in range(-4, 5):
        for z in range(-4, 5):
            if max(abs(x), abs(z)) != 4:
                continue
            if x == 0 or z == 0:
                continue
            d.put(x, 1, z, "smooth_quartz")
            slab(d, "smooth_quartz", x, 2, z, "bottom")
    # basin at centre
    d.put(0, 0, 0, "water")
    for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d.put(x, 0, z, "smooth_quartz")
    d.put(-1, 1, 1, "pink_petals") if False else None
    # cherry trees at four corners
    for sx in (-1, 1):
        for sz in (-1, 1):
            tx, tz = 3 * sx, 3 * sz
            for y in range(1, 5):
                d.put(tx, y, tz, "cherry_log")
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if dx == 0 and dz == 0:
                        continue
                    d.put(tx + dx, 3, tz + dz, "cherry_leaves")
                    d.put(tx + dx, 4, tz + dz, "cherry_leaves")
                    d.put(tx + dx, 5, tz + dz, "cherry_leaves")
            d.put(tx, 5, tz, "lantern")
            d.put(tx, 4, tz, "cherry_log")
    # roses + petals
    d.put(2, 1, 2, "rose_bush")
    d.put(-2, 1, -2, "rose_bush")
    d.put(-2, 1, 2, "pink_petals")
    d.put(2, 1, -2, "pink_petals")
    # lantern posts at the south gate
    for x in (-1, 1):
        d.put(x, 1, 4, "smooth_quartz")
        d.put(x, 2, 4, "smooth_quartz")
        lantern(d, x, 3, 4)


# ======================================================================================
# 19. 马厩 - alpine stable
# ======================================================================================
def stable(d):
    d.fill(-4, 0, -3, 4, 0, 1, "stone_bricks")
    d.fill(-3, 0, -2, 3, 0, 0, "spruce_planks")
    d.put(0, 0, -2, "water")
    # posts
    for z in (-3, 1):
        for x in (-4, -1, 1, 4):
            d.column(x, 1, 2, z, "dark_oak_log")
    # back wall
    for z in (-3,):
        for x in range(-3, 4):
            if x in (-1, 1):
                continue
            for y in (1, 2):
                d.put(x, y, z, "spruce_planks")
    # side walls
    for x in (-4, 4):
        for z in (-2, -1, 0):
            for y in (1, 2):
                d.put(x, y, z, "spruce_planks")
        d.put(x, 2, -1, "glass_pane")
        light(d, x - (1 if x > 0 else -1), 2, -1)
    # top beams y=3
    for x in range(-4, 5):
        d.put(x, 3, -3, "dark_oak_log")
        d.put(x, 3, 1, "dark_oak_log")
    for z in range(-2, 1):
        d.put(-4, 3, z, "dark_oak_log")
        d.put(4, 3, z, "dark_oak_log")
    # front low fences (leave centre bay x=0 open)
    for x in (-3, -2, 2, 3):
        d.put(x, 1, 1, "spruce_fence")
    # hay in the back of the side bays
    for x in (-3, -2, 2, 3):
        d.put(x, 1, -2, "hay_block")
    # hanging lanterns
    for x in (-2, 0, 2):
        lantern(d, x, 2, 1, hanging=True)
    # roof (ridge along x)
    gable(d, 0, -1, 4, 2, 3, eave="deepslate_tiles", axis="x", overhang=1,
          gable_mat="white_terracotta", gable_timber="dark_oak_log",
          ridge_mat="deepslate_bricks", gable_window=True)
    # yard
    for z in (2, 3, 4):
        for x in range(-3, 4):
            d.put(x, 0, z, "dirt_path")
    d.put(-3, 1, 2, "barrel")
    d.put(-3, 1, 3, "barrel")
    d.put(3, 1, 3, "barrel")
    d.put(-2, 1, 3, "spruce_fence")
    d.put(2, 1, 3, "spruce_fence")
    for x in (-4, 4):
        d.put(x, 1, 2, "spruce_fence")
        lantern(d, x, 2, 2)
    d.put(-1, 1, 4, "pink_petals")
    d.put(1, 1, 4, "pink_petals")


# ======================================================================================
# 20. 阶梯金字塔 - pureland stepped shrine pyramid
# ======================================================================================
def stepped_pyramid(d):
    d.fill(-5, 0, -5, 5, 0, 5, "smooth_quartz")
    d.fill(-4, 1, -4, 4, 1, 4, "smooth_quartz")
    d.fill(-3, 2, -3, 3, 2, 3, "quartz_block")
    d.fill(-2, 3, -2, 2, 3, 2, "smooth_quartz")
    # stairs on all four sides between levels
    for x in range(-4, 5):
        stair(d, "quartz", x, 1, 5, "north")
        stair(d, "quartz", x, 1, -5, "south")
    for z in range(-4, 5):
        stair(d, "quartz", 5, 1, z, "west")
        stair(d, "quartz", -5, 1, z, "east")
    for x in range(-3, 4):
        stair(d, "quartz", x, 2, 4, "north")
        stair(d, "quartz", x, 2, -4, "south")
    for z in range(-3, 4):
        stair(d, "quartz", 4, 2, z, "west")
        stair(d, "quartz", -4, 2, z, "east")
    for x in range(-2, 3):
        stair(d, "quartz", x, 3, 3, "north")
        stair(d, "quartz", x, 3, -3, "south")
    for z in range(-2, 3):
        stair(d, "quartz", 3, 3, z, "west")
        stair(d, "quartz", -3, 3, z, "east")
    # petals at corners of level edges
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(4 * sx, 2, 4 * sz, "pink_petals")
            d.put(3 * sx, 3, 3 * sz, "pink_petals")
            d.put(4 * sx, 1, 4 * sz, "rose_bush")
    # top shrine: 4 pillars + roof
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.column(2 * sx, 4, 6, 2 * sz, "quartz_pillar")
    for x in range(-1, 2):
        d.put(x, 7, 2, "smooth_quartz")
        d.put(x, 7, -2, "smooth_quartz")
        d.put(2, 7, x, "smooth_quartz")
        d.put(-2, 7, x, "smooth_quartz")
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(2 * sx, 7, 2 * sz, "smooth_quartz")
    d.column(0, 4, 5, 0, "quartz_pillar")
    d.put(0, 6, 0, "gold_block")
    d.put(0, 7, 0, "lantern")
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(sx, 4, sz, "rose_bush")
    d.put(0, 4, 1, "pink_petals")
    d.put(0, 4, -1, "pink_petals")
    d.put(1, 4, 0, "pink_petals")
    d.put(-1, 4, 0, "pink_petals")
    pyramid(d, 0, 0, 2, 7, eave="prismarine_bricks", overhang=1,
            ridge_mat="prismarine", corner_mat="prismarine_bricks", upturn_tip="gold_block")
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(3 * sx, 9, 3 * sz, "gold_block")


# ======================================================================================
# 21. 阳台住宅 - alpine balcony house
# ======================================================================================
def balcony_house(d):
    # floor
    d.fill(-3, 0, -4, 3, 0, 0, "stone_bricks")
    d.fill(-2, 0, -3, 2, 0, -1, "polished_andesite")
    d.fill(-4, 0, 1, 4, 0, 4, "dirt_path")
    # walls y=1..11
    for y in range(1, 12):
        for x in range(-3, 4):
            for z in range(-4, 1):
                if not (x in (-3, 3) or z in (-4, 0)):
                    continue
                corner = (x in (-3, 3) and z in (-4, 0))
                mid = ((z in (-4, 0) and x in (-1, 1)) or (x in (-3, 3) and z == -2))
                if corner or mid:
                    mat = "dark_oak_log"
                elif y in (4, 8, 11):
                    mat = "dark_oak_log"
                else:
                    mat = "white_terracotta"
                d.put(x, y, z, mat)
    # interior floors at y=4 and y=8
    for y in (4, 8):
        d.fill(-2, y, -3, 2, y, -1, "spruce_planks")
    # balconies y=4/8 z=1
    for y in (4, 8):
        for x in range(-3, 4):
            d.put(x, y, 1, "spruce_planks")
        for x in (-3, -2, -1, 1, 2, 3):
            d.put(x, y + 1, 1, "spruce_fence")
        for x in (-3, 3):
            d.put(x, y - 1, 1, "spruce_fence")
    # doors front (x=0) at y=1..2, 5..6, 9..10
    for base in (1, 5, 9):
        for y in (base, base + 1):
            d.put(0, y, 0, blk("dark_oak_door", facing="south", half=("lower" if y == base else "upper")))
    # front windows
    for x in (-2, 2):
        for y in (2, 3):
            d.put(x, y, 0, "glass_pane")
            light(d, x, y, -1)
        for y in (6, 7):
            d.put(x, y, 0, "glass_pane")
            light(d, x, y, -1)
        for y in (9, 10):
            d.put(x, y, 0, "glass_pane")
            light(d, x, y, -1)
    # side windows
    for x in (-3, 3):
        for z in (-3, -1):
            for y in (2, 3):
                d.put(x, y, z, "glass_pane")
                light(d, x - (1 if x > 0 else -1), y, z)
            for y in (6, 7):
                d.put(x, y, z, "glass_pane")
                light(d, x - (1 if x > 0 else -1), y, z)
            for y in (9, 10):
                d.put(x, y, z, "glass_pane")
                light(d, x - (1 if x > 0 else -1), y, z)
    # back windows
    for y in (2, 3):
        d.put(0, y, -4, "glass_pane")
        light(d, 0, y, -3)
    for y in (6, 7):
        d.put(0, y, -4, "glass_pane")
        light(d, 0, y, -3)
    for y in (9, 10):
        d.put(0, y, -4, "glass_pane")
        light(d, 0, y, -3)
    # roof
    gable(d, 0, -2, 3, 2, 11, eave="deepslate_tiles", axis="z", overhang=1,
          gable_mat="white_terracotta", gable_timber="dark_oak_log",
          ridge_mat="deepslate_bricks", gable_window=True)
    # hanging lanterns under balconies + path flowers
    for y, z in ((3, 1), (7, 1)):
        for x in (-2, 2):
            lantern(d, x, y, z, hanging=True)
    for x in (-2, 2):
        d.put(x, 1, 3, "pink_petals")
    for x in (-3, 3):
        d.put(x, 1, 3, "spruce_fence")
        lantern(d, x, 2, 3)
    d.put(0, 1, 4, "pink_petals")


# ======================================================================================
# 22. 石冢 - gothic/pureland cairn
# ======================================================================================
def cairn(d):
    layers = [(3.4, "cobblestone"), (2.7, "stone_bricks"), (2.0, "cobblestone"),
              (1.35, "stone_bricks"), (0.7, "deepslate_bricks")]
    for y, (r, mat) in enumerate(layers):
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                if dx * dx + dz * dz <= r * r + 0.5:
                    k = hash_pick(dx, y, dz, 9)
                    m = mat
                    if mat == "cobblestone" and k in (0, 1):
                        m = "mossy_cobblestone"
                    elif mat == "stone_bricks" and k == 0:
                        m = "mossy_stone_bricks"
                    elif mat == "stone_bricks" and k == 1:
                        m = "cracked_stone_bricks"
                    elif mat == "deepslate_bricks" and k == 0:
                        m = "deepslate_tiles"
                    d.put(dx, y, dz, m)
    # marker post + lantern on top
    d.put(0, 5, 0, "stone_brick_wall")
    d.put(0, 6, 0, "lantern")
    # patch of exposed slab stones on the mound
    slab(d, "stone_brick", 1, 2, 1, "bottom")
    slab(d, "stone_brick", -1, 1, -2, "bottom")
    # flowers around
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(3 * sx, 1, 3 * sz, "pink_petals")
    d.put(2, 1, -3, "rose_bush")
    d.put(-2, 1, -3, "poppy")
    d.put(-3, 1, 2, "pink_petals")


# ======================================================================================
# 23. 断桥 - gothic ruined bridge
# ======================================================================================
def ruined_bridge(d):
    # river + banks
    for x in range(-3, 4):
        for z in range(-5, 6):
            d.put(x, 0, z, "water")
    for x in (-5, -4, 4, 5):
        for z in range(-5, 6):
            d.put(x, 0, z, "stone_bricks")
    # abutments
    for x in (-5, -4, 4, 5):
        for z in (-1, 0, 1):
            d.put(x, 1, z, "stone_bricks")
    # piers
    for x in (-2, 2):
        for z in (-1, 0, 1):
            d.put(x, 1, z, "stone_bricks")
    # deck left (-5..-2) and right (2..5)
    for x in range(-5, -1):
        for z in (-1, 0, 1):
            k = hash_pick(x, 2, z, 10)
            mat = "stone_bricks" if k < 7 else ("mossy_stone_bricks" if k == 7 else ("cracked_stone_bricks" if k == 8 else "cobblestone"))
            d.put(x, 2, z, mat)
    for x in range(2, 6):
        for z in (-1, 0, 1):
            k = hash_pick(x, 2, z, 10)
            mat = "stone_bricks" if k < 7 else ("mossy_stone_bricks" if k == 7 else ("cracked_stone_bricks" if k == 8 else "cobblestone"))
            d.put(x, 2, z, mat)
    # broken stubs
    d.put(-1, 2, 1, "stone_brick_slab[type=bottom]")
    d.put(-1, 2, 0, "cobblestone")
    d.put(1, 2, -1, "stone_brick_slab[type=bottom]")
    # balustrades y=3 on the sides (some broken)
    for x in range(-5, -1):
        for z in (-1, 1):
            if (x + z) % 4 != 0:
                d.put(x, 3, z, "stone_brick_wall")
    for x in range(2, 6):
        for z in (-1, 1):
            if (x + z) % 3 != 0:
                d.put(x, 3, z, "stone_brick_wall")
    # lanterns on balustrade posts
    lantern(d, -4, 4, 1)
    lantern(d, 4, 4, -1)
    # lily pads + bank flowers
    d.put(0, 1, 3, "lily_pad")
    d.put(-1, 1, -2, "lily_pad")
    d.put(2, 1, 2, "lily_pad")
    d.put(-4, 1, 2, "pink_petals")
    d.put(4, 1, -2, "pink_petals")
    d.put(5, 1, 0, "rose_bush")
    d.put(-5, 1, 0, "poppy")


# ======================================================================================
# registry
# ======================================================================================
DESIGNS = [
    (0, "cottage", "山村民居", "alpine", 4, 5, cottage),
    (1, "open_hall", "敞厅", "xianxia", 4, 5, open_hall),
    (2, "round_tower", "圆塔", "gothic", 3, 4, round_tower),
    (3, "pavilion", "凉亭", "xianxia", 3, 3, pavilion),
    (4, "ruins", "石墙遗址", "gothic", 4, 4, ruins),
    (5, "gate", "山门", "xianxia", 4, 3, gate),
    (6, "caravanserai", "商队客栈", "alpine", 5, 5, caravanserai),
    (7, "well", "水井", "pureland", 3, 3, well),
    (8, "watchpost", "瞭望台", "alpine", 3, 3, watchpost),
    (9, "shrine", "祭坛", "pureland", 4, 5, shrine),
    (10, "waystation", "驿站", "gothic", 4, 5, waystation),
    (11, "road_pavilion", "路亭", "xianxia", 3, 3, road_pavilion),
    (12, "aframe", "三角木屋", "alpine", 5, 5, aframe),
    (13, "windmill", "风车", "alpine", 4, 5, windmill),
    (14, "lighthouse", "灯塔", "gothic", 3, 4, lighthouse),
    (15, "pagoda", "宝塔", "xianxia", 4, 5, pagoda),
    (16, "archway", "石拱门", "gothic", 4, 4, archway),
    (17, "market", "集市", "alpine", 5, 4, market),
    (18, "orchard", "果园", "pureland", 4, 4, orchard),
    (19, "stable", "马厩", "alpine", 5, 4, stable),
    (20, "stepped_pyramid", "阶梯金字塔", "pureland", 5, 5, stepped_pyramid),
    (21, "balcony_house", "阳台住宅", "alpine", 4, 5, balcony_house),
    (22, "cairn", "石冢", "gothic", 3, 3, cairn),
    (23, "ruined_bridge", "断桥", "gothic", 5, 5, ruined_bridge),
]


def make_design(index):
    kind, key, zh, family, rx, rz, fn = DESIGNS[index]
    d = Design(f"{index:02d}_{key}", family=family, rx=rx, rz=rz, kind=kind)
    fn(d)
    return d, zh
