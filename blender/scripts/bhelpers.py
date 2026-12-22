"""bhelpers.py - shared detail helpers for the AlpineAtlas Blender building set (v2).

Everything here is deterministic and uses only blocks that exist in voxlib.LOOKS
so the same design can be exported to JSON and translated into Java later.
"""
import random

from voxlib import *  # noqa: F401,F403
from voxlib import Design, blk, part_base, stair, slab, fence, wallp, pane, light
import voxlib as _voxlib

# coloured carpets (real Minecraft blocks; the emitter already knows the carpet shape)
_CARPETS = {
    "white": "#E9ECEC", "red": "#A12722", "blue": "#35399D", "cyan": "#158991", "yellow": "#F2C430",
    "green": "#546D1B", "black": "#1D1D21", "pink": "#EE99AC", "orange": "#F07613", "purple": "#7B3DBF",
    "brown": "#724728", "gray": "#3E4447", "light_gray": "#8E8E86", "lime": "#70B919", "magenta": "#BD44B3",
}
for _n, _c in _CARPETS.items():
    _voxlib.LOOKS.setdefault(_n + "_carpet", dict(color=_c, kind="cloth", rough=0.95, metal=0.0))

OUT = {"south": (0, 1), "north": (0, -1), "east": (1, 0), "west": (-1, 0)}
SIDE = {"south": "z", "north": "z", "east": "x", "west": "x"}
OPP = {"south": "north", "north": "south", "east": "west", "west": "east"}


def h3(x, y, z, mod):
    """Cheap deterministic hash for weathering / colour variation."""
    return ((x * 73856093) ^ (y * 19349663) ^ (z * 83492791)) % mod


def base_of(key):
    return key.split("[")[0]


# ------------------------------------------------------------------ small parts
def lantern(d, x, y, z, hanging=False, soul=False):
    base = "soul_lantern" if soul else "lantern"
    d.put(x, y, z, blk(base, hanging="true") if hanging else base)


def trapdoor(d, wood, x, y, z, facing="south", half="bottom", open_=False):
    d.put(x, y, z, blk(wood + "_trapdoor", facing=facing, half=half, open=("true" if open_ else "false")))


def fence_gate(d, wood, x, y, z, facing="south", open_=False):
    d.put(x, y, z, blk(wood + "_fence_gate", facing=facing, open=("true" if open_ else "false")))


def chain(d, x, y, z):
    d.put(x, y, z, "chain")


def button(d, base, x, y, z, facing="south"):
    d.put(x, y, z, blk(part_base(base) + "_button", facing=facing, powered="false"))


def banner(d, color, x, y, z, facing="south"):
    d.put(x, y, z, blk(color + "_banner", facing=facing))


def post_lantern(d, wood, x, z, y=1, h=2, soul=False):
    for i in range(h):
        fence(d, wood, x, y + i, z)
    lantern(d, x, y + h, z, soul=soul)


def brazier(d, x, y, z, soul=False):
    d.put(x, y, z, "soul_campfire" if soul else "campfire")


def flower_pot(d, x, y, z):
    d.put(x, y, z, "flower_pot")


def bench(d, wood, x0, x1, y, z, back=True):
    """A bench along x at row z, facing south (+z); backrest on its north edge."""
    for x in range(x0, x1 + 1):
        slab(d, wood, x, y, z, "bottom")
        if back:
            trapdoor(d, wood, x, y + 1, z, facing="north", half="bottom", open_=True)


# ------------------------------------------------------------------ massing helpers (v3)
def fill_mix(d, x0, x1, z0, z1, y, items):
    """Fill a rectangle with a weighted, deterministic material mix."""
    total = sum(w for _, w in items)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            r = h3(x, y, z, total)
            for k, w in items:
                if r < w:
                    d.put(x, y, z, k)
                    break
                r -= w


def walls_rect(d, x0, x1, z0, z1, y0, y1, mat, corner=None, fn=None):
    """Perimeter walls of a rectangle between y0..y1 inclusive.
    corner = optional corner-post material; fn(x, y, z) -> key or None overrides."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if not (x in (x0, x1) or z in (z0, z1)):
                    continue
                key = corner if (corner and x in (x0, x1) and z in (z0, z1)) else mat
                if fn:
                    k = fn(x, y, z)
                    if k:
                        key = k
                d.put(x, y, z, key)


def ring_cells_d(r_out, r_in, lim=6):
    """Round tower wall cells (annulus around the origin)."""
    out = []
    for dx in range(-lim, lim + 1):
        for dz in range(-lim, lim + 1):
            d2 = dx * dx + dz * dz
            if r_in * r_in + 0.4 < d2 <= r_out * r_out + 0.45:
                out.append((dx, dz))
    return out


# ------------------------------------------------------------------ ground shapes
def disc(d, cx, cz, r, y, key):
    for dx in range(-int(r) - 1, int(r) + 2):
        for dz in range(-int(r) - 1, int(r) + 2):
            if dx * dx + dz * dz <= r * r + 0.4:
                d.put(cx + dx, y, cz + dz, key)


def ring(d, cx, cz, r, y, key, r_in=None):
    r_in = r - 1 if r_in is None else r_in
    for dx in range(-int(r) - 1, int(r) + 2):
        for dz in range(-int(r) - 1, int(r) + 2):
            d2 = dx * dx + dz * dz
            if r_in * r_in + 0.4 < d2 <= r * r + 0.45:
                d.put(cx + dx, y, cz + dz, key)


def ring_rect_stairs(d, cx, cz, h, y, eave, corner):
    for x in range(cx - h + 1, cx + h):
        stair(d, eave, x, y, cz - h, "south")
        stair(d, eave, x, y, cz + h, "north")
    for z in range(cz - h + 1, cz + h):
        stair(d, eave, cx - h, y, z, "east")
        stair(d, eave, cx + h, y, z, "west")
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(cx + sx * h, y, cz + sz * h, corner)


# ------------------------------------------------------------------ wall openings
def window(d, x, y, z, facing, w=1, h=2, mat="glass_pane", frame=None, sill=None,
           glow=True, box=None, box_flower=None, bars=False, top=None):
    """Window in a wall plane. (x, y, z) is the min corner of the opening:
    south/north: spans x..x+w-1 ; east/west: spans z..z+w-1.
    frame/sill/top are full block keys placed ON the wall plane around the opening.
    box = wood name -> trapdoor shelf + flower outside the window (upper floors)."""
    ox, oz = OUT[facing]
    along_x = facing in ("south", "north")

    def cell(dd, yy):
        return (x + dd, yy, z) if along_x else (x, yy, z + dd)

    for dy in range(h):
        for dd in range(w):
            px, py, pz = cell(dd, y + dy)
            d.put(px, py, pz, mat)
            if glow and not bars and d.get(px - ox, py, pz - oz) is None:
                light(d, px - ox, py, pz - oz)

    if frame or sill or top:
        bottom = sill or frame
        for dd in range(-1, w + 1):
            px, py, pz = cell(dd, y - 1)
            if bottom:
                d.put(px, py, pz, bottom)
            px, py, pz = cell(dd, y + h)
            if top or frame:
                d.put(px, py, pz, top or frame)
        if frame:
            for dy in range(h):
                for dd in (-1, w):
                    px, py, pz = cell(dd, y + dy)
                    d.put(px, py, pz, frame)

    if box:
        wood = box
        for dd in range(w):
            px, py, pz = cell(dd, y - 1)
            sx_, sz_ = px + ox, pz + oz
            if d.get(sx_, py, sz_) is None:
                trapdoor(d, wood, sx_, py, sz_, facing=facing, half="top", open_=False)
        flower = box_flower or "pink_petals"
        spots = [0] if w == 1 else sorted({0, w - 1, w // 2})
        for dd in spots:
            px, py, pz = cell(dd, y)
            sx_, sz_ = px + ox, pz + oz
            if d.get(sx_, py, sz_) is None:
                d.put(sx_, py, sz_, flower)


def door(d, x, y, z, facing="south", mat="dark_oak", h=2, frame=None, top=None, hinge="left"):
    """Two-tall door; (x, y, z) is the lower cell.  frame/top = trim blocks on the wall plane."""
    ox, oz = OUT[facing]
    along_x = facing in ("south", "north")
    for i in range(h):
        d.put(x, y + i, z, blk(mat + "_door", facing=facing, half=("lower" if i == 0 else "upper"),
                                open="false", hinge=hinge))
    if frame:
        for i in range(h):
            for dd in (-1, 1):
                px, pz = (x + dd, z) if along_x else (x, z + dd)
                d.put(px, y + i, pz, frame)
        for dd in (-1, 0, 1):
            px, pz = (x + dd, z) if along_x else (x, z + dd)
            d.put(px, y + h, pz, top or frame)


# ------------------------------------------------------------------ roofs
def _gable_end_z(d, cx, z, inner_z, hw, wall_top, gable_mat, gable_timber, gable_window, window_mat):
    y0 = wall_top + 1
    for k in range(hw):
        y = y0 + k
        half = hw - 1 - k
        for x in range(cx - half, cx + half + 1):
            mat = gable_mat
            if gable_timber and (k == 0 or abs(x - cx) == half or (k == hw - 1 and half == 0)):
                mat = gable_timber
            d.put(x, y, z, mat)
    if gable_window:
        for k in (1, 2):
            if k >= hw:
                break
            half = hw - 1 - k
            if half <= 0:
                continue
            wspan = min(1, half - 1)
            for x in range(cx - wspan, cx + wspan + 1):
                d.put(x, y0 + k, z, window_mat)
            if d.get(cx, y0 + k, inner_z) is None:
                light(d, cx, y0 + k, inner_z)


def _gable_end_x(d, cz, x, inner_x, hd, wall_top, gable_mat, gable_timber, gable_window, window_mat):
    y0 = wall_top + 1
    for k in range(hd):
        y = y0 + k
        half = hd - 1 - k
        for z in range(cz - half, cz + half + 1):
            mat = gable_mat
            if gable_timber and (k == 0 or abs(z - cz) == half or (k == hd - 1 and half == 0)):
                mat = gable_timber
            d.put(x, y, z, mat)
    if gable_window:
        for k in (1, 2):
            if k >= hd:
                break
            half = hd - 1 - k
            if half <= 0:
                continue
            wspan = min(1, half - 1)
            for z in range(cz - wspan, cz + wspan + 1):
                d.put(x, y0 + k, z, window_mat)
            if d.get(inner_x, y0 + k, cz) is None:
                light(d, inner_x, y0 + k, cz)


def gable2(d, cx, cz, hw, hd, wall_top, eave="deepslate_tiles", fascia=None, axis="z", overhang=1,
           gable_mat="white_terracotta", gable_timber=None, ridge_mat=None,
           gable_window=True, window_mat="glass_pane",
           crest=None, finial=None, eave_lantern=False, crest_step=1):
    """Gable roof with a heavier eave course, ridge crest and corner lanterns.
    axis='z': ridge runs along z, gable ends at cz+-hd (span x +-hw).
    axis='x': ridge runs along x, gable ends at cx+-hw (span z +-hd).
    Returns the y of the ridge slab."""
    ridge_mat = ridge_mat or eave
    y0 = wall_top + 1
    if axis == "z":
        rw = hw + overhang
        zlo, zhi = cz - hd - overhang, cz + hd + overhang
        for j in range(rw):
            y = y0 - overhang + j
            mat = fascia if (j == 0 and fascia) else eave
            xl, xr = cx - rw + j, cx + rw - j
            for z in range(zlo, zhi + 1):
                stair(d, mat, xl, y, z, "east")
                stair(d, mat, xr, y, z, "west")
        yr = wall_top + hw + 1
        for z in range(zlo, zhi + 1):
            slab(d, ridge_mat, cx, yr, z, "bottom")
        for z in (cz - hd, cz + hd):
            _gable_end_z(d, cx, z, z - 1 if z > cz else z + 1, hw, wall_top,
                         gable_mat, gable_timber, gable_window, window_mat)
        for z in range(zlo, zhi + 1):
            if z in (zlo, zhi):
                if finial:
                    d.put(cx, yr + 1, z, finial)
            elif crest:
                d.put(cx, yr + 1, z, crest)
        if eave_lantern:
            for sx in (-1, 1):
                for z in (zlo, zhi):
                    lantern(d, cx + sx * rw, wall_top - 1, z, hanging=True)
        return yr
    rw = hd + overhang
    xlo, xhi = cx - hw - overhang, cx + hw + overhang
    for j in range(rw):
        y = y0 - overhang + j
        mat = fascia if (j == 0 and fascia) else eave
        zl, zr = cz - rw + j, cz + rw - j
        for x in range(xlo, xhi + 1):
            stair(d, mat, x, y, zl, "south")
            stair(d, mat, x, y, zr, "north")
    yr = wall_top + hd + 1
    for x in range(xlo, xhi + 1):
        slab(d, ridge_mat, x, yr, cz, "bottom")
    for x in (cx - hw, cx + hw):
        _gable_end_x(d, cz, x, x - 1 if x > cx else x + 1, hd, wall_top,
                     gable_mat, gable_timber, gable_window, window_mat)
    for x in range(xlo, xhi + 1):
        if x in (xlo, xhi):
            if finial:
                d.put(x, yr + 1, cz, finial)
        elif crest:
            d.put(x, yr + 1, cz, crest)
    if eave_lantern:
        for sz in (-1, 1):
            for x in (xlo, xhi):
                lantern(d, x, wall_top - 1, cz + sz * rw, hanging=True)
    return yr


def hip2(d, cx, cz, hw, hd, wall_top, eave="dark_prismarine", fascia=None, overhang=1,
         ridge_mat="prismarine_bricks", corner_mat="prismarine_bricks",
         upturn_tip=None, crest=None, finial=None, eave_lantern=False):
    """Hip roof with layered eave (fascia course), upturned corners and ridge ornaments.
    Returns the y of the apex slab (or ridge)."""
    ridge_mat = ridge_mat or eave
    corner_mat = corner_mat or eave
    y0 = wall_top + 1
    hw2, hd2 = hw + overhang, hd + overhang
    layers = max(hw2, hd2)
    apex_y = y0 - overhang
    eave_corner_y = y0 - overhang
    for i in range(layers + 1):
        y = y0 - overhang + i
        hx = max(0, hw2 - i)
        hz = max(0, hd2 - i)
        mat = fascia if (i == 0 and fascia) else eave
        if hx == 0 and hz == 0:
            slab(d, ridge_mat, cx, y, cz, "bottom")
            apex_y = y
            if finial:
                d.put(cx, y + 1, cz, finial)
            break
        if hx > 0 and hz > 0:
            for x in range(cx - hx + 1, cx + hx):
                stair(d, mat, x, y, cz - hz, "south")
                stair(d, mat, x, y, cz + hz, "north")
            for z in range(cz - hz + 1, cz + hz):
                stair(d, mat, cx - hx, y, z, "east")
                stair(d, mat, cx + hx, y, z, "west")
            for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                px, pz = cx + sx * hx, cz + sz * hz
                if i == 0 and upturn_tip:
                    stair(d, mat, px, y, pz, "east" if sx > 0 else "west")
                    d.put(px, y + 1, pz, upturn_tip)
                else:
                    d.put(px, y, pz, corner_mat)
        elif hz == 0:
            for x in range(cx - hx + 1, cx + hx):
                slab(d, ridge_mat, x, y, cz, "bottom")
            stair(d, mat, cx - hx, y, cz, "east")
            stair(d, mat, cx + hx, y, cz, "west")
            if crest:
                for x in range(cx - hx + 2, cx + hx - 1):
                    d.put(x, y + 1, cz, crest)
            if finial:
                d.put(cx - hx, y + 1, cz, finial)
                d.put(cx + hx, y + 1, cz, finial)
            apex_y = y
        else:
            for z in range(cz - hz + 1, cz + hz):
                slab(d, ridge_mat, cx, y, z, "bottom")
            stair(d, mat, cx, y, cz - hz, "south")
            stair(d, mat, cx, y, cz + hz, "north")
            if crest:
                for z in range(cz - hz + 2, cz + hz - 1):
                    d.put(cx, y + 1, z, crest)
            if finial:
                d.put(cx, y + 1, cz - hz, finial)
                d.put(cx, y + 1, cz + hz, finial)
            apex_y = y
    if eave_lantern:
        for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            lantern(d, cx + sx * hw2, eave_corner_y - 1, cz + sz * hd2, hanging=True)
    return apex_y


def pyramid2(d, cx, cz, half, wall_top, eave="dark_prismarine", fascia=None, overhang=1,
             ridge_mat="prismarine_bricks", corner_mat="prismarine_bricks", upturn_tip=None,
             finial=None, eave_lantern=False, crest=None):
    """Square pyramid roof (eave at wall_top).  Returns apex y."""
    ridge_mat = ridge_mat or eave
    corner_mat = corner_mat or eave
    y0 = wall_top + 1
    layers = half + overhang
    apex_y = y0 - overhang
    for i in range(layers + 1):
        y = y0 - overhang + i
        h = half + overhang - i
        mat = fascia if (i == 0 and fascia) else eave
        if h <= 0:
            slab(d, ridge_mat, cx, y, cz, "bottom")
            apex_y = y
            if finial:
                d.put(cx, y + 1, cz, finial)
            break
        for x in range(cx - h + 1, cx + h):
            stair(d, mat, x, y, cz - h, "south")
            stair(d, mat, x, y, cz + h, "north")
        for z in range(cz - h + 1, cz + h):
            stair(d, mat, cx - h, y, z, "east")
            stair(d, mat, cx + h, y, z, "west")
        for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            px, pz = cx + sx * h, cz + sz * h
            if i == 0 and upturn_tip:
                stair(d, mat, px, y, pz, "east" if sx > 0 else "west")
                d.put(px, y + 1, pz, upturn_tip)
            else:
                d.put(px, y, pz, corner_mat)
    if eave_lantern:
        for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            lantern(d, cx + sx * (half + overhang), y0 - overhang - 1, cz + sz * (half + overhang), hanging=True)
    return apex_y


def cone2(d, cx, cz, radii, y0, eave="deepslate_tiles", fascia=None, cap=None, finial=None):
    """Finial-capped stone cone (round tower roofs / lighthouse).  Returns top layer y."""
    top_y = y0
    for i, r in enumerate(radii):
        y = y0 + i
        base_mat = fascia if (i == 0 and fascia) else eave
        for dx in range(-int(r) - 1, int(r) + 2):
            for dz in range(-int(r) - 1, int(r) + 2):
                d2 = dx * dx + dz * dz
                if d2 > r * r + 0.45:
                    continue
                if d2 > (r - 1.05) ** 2:
                    if dx == 0 and dz == 0:
                        stair(d, base_mat, cx, y, cz, "north")
                    elif abs(dx) >= abs(dz):
                        stair(d, base_mat, cx + dx, y, cz + dz, "west" if dx > 0 else "east")
                    else:
                        stair(d, base_mat, cx + dx, y, cz + dz, "north" if dz > 0 else "south")
                else:
                    d.put(cx + dx, y, cz + dz, base_mat)
        top_y = y
    if cap:
        slab(d, cap, cx, top_y + 1, cz, "bottom")
    if finial:
        d.put(cx, top_y + 2, cz, finial)
    return top_y


def tier_roof2(d, w, y0, eave="dark_prismarine", corner="prismarine_bricks", gold="gold_block",
               platform="prismarine_bricks", fascia="deepslate_tiles", lanterns=True):
    """Pagoda-tier roof for a tower of half-width w whose walls end at y0+2."""
    ye = y0 + 2
    he = w + 1
    ring_rect_stairs(d, 0, 0, he, ye, eave, corner)
    if fascia:
        for x in range(-he, he + 1):
            for z in range(-he, he + 1):
                if max(abs(x), abs(z)) == he:
                    d.put(x, ye - 1, z, fascia)
    for sx in (-1, 1):
        for sz in (-1, 1):
            if gold:
                d.put(sx * he, ye + 1, sz * he, gold)
            if lanterns:
                lantern(d, sx * he, ye - 2, sz * he, hanging=True)
    ring_rect_stairs(d, 0, 0, w, ye + 1, eave, corner)
    h = w - 1
    for x in range(-h, h + 1):
        for z in range(-h, h + 1):
            d.put(x, ye + 2, z, platform)
    return ye


# ------------------------------------------------------------------ terrain dressing
GROUND_MIX = {
    "alpine": [("grass_block", 62), ("moss_block", 9), ("coarse_dirt", 9), ("podzol", 7),
               ("gravel", 7), ("cobblestone", 4), ("stone_bricks", 2)],
    "xianxia": [("grass_block", 60), ("moss_block", 15), ("gravel", 8), ("stone_bricks", 6),
                ("smooth_quartz", 3), ("dirt_path", 8)],
    "gothic": [("grass_block", 54), ("coarse_dirt", 14), ("moss_block", 12), ("gravel", 9),
               ("cobblestone", 7), ("mossy_cobblestone", 4)],
    "pureland": [("grass_block", 63), ("moss_block", 10), ("gravel", 8), ("smooth_quartz", 5),
                 ("polished_diorite", 6), ("dirt_path", 8)],
}

FLORA = {
    "alpine": ["short_grass", "short_grass", "short_grass", "fern", "dandelion", "poppy",
               "cornflower", "oxeye_daisy", "azure_bluet", "white_tulip", "pink_petals"],
    "xianxia": ["short_grass", "short_grass", "fern", "pink_petals", "pink_petals", "allium",
                "peony", "lilac", "pink_tulip", "azure_bluet"],
    "gothic": ["short_grass", "short_grass", "fern", "fern", "lily_of_the_valley",
               "oxeye_daisy", "poppy", "azure_bluet", "white_tulip"],
    "pureland": ["short_grass", "short_grass", "fern", "oxeye_daisy", "white_tulip",
                 "azure_bluet", "lily_of_the_valley", "pink_petals", "peony"],
}

GROUNDY = {"grass_block", "moss_block", "coarse_dirt", "podzol"}
PATHY = {"dirt_path", "gravel", "cobblestone", "stone_bricks", "polished_diorite",
         "smooth_quartz", "mossy_cobblestone", "polished_andesite"}


def _weighted(rnd, items):
    total = sum(w for _, w in items)
    r = rnd.uniform(0, total)
    for k, w in items:
        r -= w
        if r <= 0:
            return k
    return items[-1][0]


def dress_terrain(d, family, seed=0, flora=True, boulders=True, ground=True, density=0.13):
    """Fill the footprint with family ground cover, connect the path and scatter
    flora / boulders / bushes so every building sits in a believable plot."""
    rnd = random.Random(seed * 7919 + 13)
    rx, rz = d.rx, d.rz
    filled = set()
    if ground:
        for x in range(-rx, rx + 1):
            for z in range(-rz, rz + 1):
                if d.get(x, 0, z) is None:
                    d.put(x, 0, z, _weighted(rnd, GROUND_MIX[family]))
                    filled.add((x, z))
    # extend the entrance path to the plot edge (z = rz) so it meets the tile path
    for cx in (0, -1, 1):
        key = d.get(cx, 0, rz - 1)
        if key and base_of(key) in PATHY:
            for x in (-1, 0, 1):
                if (x, rz) in filled or d.get(x, 0, rz) is None:
                    d.put(x, 0, rz, key)
                    filled.add((x, rz))
            break
    if flora:
        pal = FLORA[family]
        for x in range(-rx, rx + 1):
            for z in range(-rz, rz + 1):
                if abs(x) <= 1 and z >= 0:
                    continue
                top = d.get(x, 0, z)
                if not top or base_of(top) not in GROUNDY:
                    continue
                if d.get(x, 1, z) is not None:
                    continue
                if rnd.random() < density:
                    d.put(x, 1, z, rnd.choice(pal))
        ring_cells = [(x, z) for x in range(-rx, rx + 1) for z in range(-rz, rz + 1)
                      if (abs(x) == rx or abs(z) == rz) and not (abs(x) <= 1 and z >= 0)]
        rnd.shuffle(ring_cells)
        placed = 0
        for x, z in ring_cells:
            if placed >= 3:
                break
            top = d.get(x, 0, z)
            if top and base_of(top) in GROUNDY and d.get(x, 1, z) is None:
                d.put(x, 1, z, rnd.choice(["rose_bush", "peony", "lilac"]))
                placed += 1
    if boulders:
        cands = [(x, z) for x in range(-rx, rx + 1) for z in range(-rz, rz + 1)
                 if (abs(x) == rx or abs(z) == rz) and not (abs(x) <= 1 and z >= 0)]
        rnd.shuffle(cands)
        n = 0
        for x, z in cands:
            if n >= 2:
                break
            if d.get(x, 1, z) is None and d.get(x, 2, z) is None:
                d.put(x, 1, z, rnd.choice(["mossy_cobblestone", "cobblestone", "stone"]))
                if x + 1 <= rx and d.get(x + 1, 1, z) is None:
                    d.put(x + 1, 1, z, "mossy_cobblestone")
                n += 1


# ------------------------------------------------------------------ slope fitting (v4)
SKIRT_MIX = {
    "alpine": [("stone_bricks", 62), ("cobblestone", 24), ("mossy_cobblestone", 10),
               ("stone", 4)],
    "xianxia": [("polished_andesite", 60), ("stone_bricks", 22), ("mossy_stone_bricks", 8),
                ("smooth_quartz", 10)],
    "gothic": [("stone_bricks", 55), ("cracked_stone_bricks", 12), ("mossy_stone_bricks", 20),
               ("cobblestone", 13)],
    "pureland": [("polished_diorite", 60), ("stone_bricks", 22), ("smooth_quartz", 12),
                 ("mossy_stone_bricks", 6)],
}
STEP_FALLBACK = {"alpine": "stone_bricks", "xianxia": "polished_andesite",
                 "gothic": "stone_bricks", "pureland": "polished_diorite"}

# blocks that sit *on* the ground and must not drive the apron / entrance line
GROUND_DECO = {
    "short_grass", "tall_grass", "fern", "large_fern", "dead_bush",
    "dandelion", "poppy", "blue_orchid", "allium", "azure_bluet", "red_tulip",
    "orange_tulip", "white_tulip", "pink_tulip", "oxeye_daisy", "cornflower",
    "lily_of_the_valley", "torchflower", "wither_rose", "pink_petals", "lily_pad",
    "brown_mushroom", "red_mushroom", "flower_pot", "vine", "glow_berries",
    "rose_bush", "peony", "lilac", "sunflower",
}


def _hash_mix(x, y, z, items):
    total = sum(w for _, w in items)
    r = h3(x, y, z, total)
    for k, w in items:
        r -= w
        if r < 0:
            return k
    return items[-1][0]


def _stair_base_at(d, x, y, z):
    k = d.get(x, y, z)
    if k is None:
        return None
    b = base_of(k)
    return b[:-7] if b.endswith("_stairs") else None


def terrain_fit(d, family, door_x=0, keep_y0=False, skirt=True, steps=True,
                entrance=None):
    """Fit a design onto sloped terrain.

    - trims the full-plot ground plate (y <= 0) down to a one-block apron
      around the standing structure (Chebyshev dilation of y>=1 columns);
    - hangs a stone plinth y=-1..-5 under the apron plus a one-block footing
      ring at y=-3..-5 (invisible when buried, a stepped base on the low side);
    - turns the entrance approach south of the last standing step into a
      north-facing stair run that descends one block per cell (z_last+1..rz,
      y = 0, -1, -2, ...; deepest -5).
    Ground plants (flowers, grass, petals, pots) are dropped when their ground
    is trimmed and never count as structure.
    `entrance` optionally overrides the auto-detected (z_last, half, step_base)
    for designs whose real entrance line is hard to infer (lamp posts, eaves).
    Returns a dict describing footprint / corridor / z_last / support.
    """
    info = {"footprint": set(), "corridor": set(), "z_last": None, "half": 1,
            "step_base": None, "support": set()}
    if keep_y0:
        return info
    # structural support: columns carrying something low (walls, posts, floors,
    # porches, furniture). Roof eaves, sails and other high-only elements are
    # ignored, and ground plants never count as structure.
    col_low = {}
    for (x, y, z), key in d.blocks.items():
        if y < 1:
            continue
        base = base_of(key)
        if y <= 2 and (base in GROUND_DECO or base.endswith("_trapdoor")
                       or base in ("pink_petals", "lily_pad", "flower_pot")):
            continue
        c = (x, z)
        if c not in col_low or y < col_low[c]:
            col_low[c] = y
    support = {c for c, low in col_low.items() if low <= 3}
    info["support"] = support
    if not support:
        return info
    if entrance is not None:
        z_last, half, step_base = entrance
    else:
        # entrance line + corridor width (widen to an existing symmetric stair row)
        half = 1
        z_last = None
        step_base = None
        for _ in range(4):
            line = [z for (x, z) in support if abs(x - door_x) <= half]
            if not line:
                line = [z for (x, z) in support if abs(x - door_x) <= 1]
            zl = max(line) if line else max(z for (_, z) in support)
            sb = _stair_base_at(d, door_x, 1, zl)
            new_half = half
            if sb is not None:
                h = 0
                while (_stair_base_at(d, door_x - h - 1, 1, zl) is not None
                       and _stair_base_at(d, door_x + h + 1, 1, zl) is not None):
                    h += 1
                if h > 0:
                    new_half = h
            if zl == z_last and new_half == half:
                break
            z_last, half, step_base = zl, new_half, sb
        if z_last is None:
            z_last = max(z for (_, z) in support)
        if step_base is None:
            for y in range(0, 4):
                b = _stair_base_at(d, door_x, y, z_last + 1)
                if b is not None:
                    step_base = b
                    break
    if step_base is None:
        step_base = STEP_FALLBACK[family]
    corridor = {(x, z) for x in range(door_x - half, door_x + half + 1)
                for z in range(z_last + 1, d.rz + 1)}
    footprint = set()
    for (sx, sz) in support:
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                x, z = sx + dx, sz + dz
                if abs(x) > d.rx or abs(z) > d.rz:
                    continue
                if (x, z) in corridor:
                    continue
                footprint.add((x, z))
    # drop ground plate + ground deco outside the apron
    for (x, y, z) in list(d.blocks.keys()):
        if (x, z) in footprint:
            continue
        key = d.get(x, y, z)
        if key is None:
            continue
        base = base_of(key)
        if y <= 0:
            d.put(x, y, z, None)
        elif y <= 2 and base in GROUND_DECO:
            d.put(x, y, z, None)
    # apron plinth + footing ring
    if skirt:
        mix = SKIRT_MIX[family]
        for (x, z) in sorted(footprint):
            if not any(d.get(x, y, z) is not None for y in range(0, 3)):
                continue
            for y in range(-1, -6, -1):
                if d.get(x, y, z) is None:
                    d.put(x, y, z, _hash_mix(x, y, z, mix))
        ring = set()
        for (x, z) in footprint:
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if dx == 0 and dz == 0:
                        continue
                    fx, fz = x + dx, z + dz
                    if abs(fx) > d.rx or abs(fz) > d.rz:
                        continue
                    if (fx, fz) in footprint or (fx, fz) in corridor:
                        continue
                    ring.add((fx, fz))
        for (x, z) in sorted(ring):
            if any(d.get(x, y, z) is not None for y in range(0, 3)):
                continue
            for y in (-3, -4, -5):
                if d.get(x, y, z) is None:
                    d.put(x, y, z, _hash_mix(x, y, z, mix))
    # descending entrance steps
    if steps:
        for z in range(z_last + 1, d.rz + 1):
            y = -(z - z_last - 1)
            if y < -5:
                break
            for x in range(door_x - half, door_x + half + 1):
                for yy in range(0, 4):          # nothing of the old approach may float above
                    kk = d.get(x, yy, z)
                    if kk is not None and base_of(kk) in GROUND_DECO:
                        d.put(x, yy, z, None)
                d.put(x, y, z, None)
                stair(d, step_base, x, y, z, "north")
    info.update(footprint=footprint, corridor=corridor, z_last=z_last, half=half,
                step_base=step_base)
    return info


def apron_flora(d, family, seed=0, footprint=None, corridor=None, density=0.22, boulders=True):
    """Light vegetation + a couple of mossy boulders only on the kept apron."""
    if not footprint:
        return
    rnd = random.Random(seed * 7919 + 29)
    footprint = set(footprint)
    corridor = corridor or set()
    pal = FLORA[family]
    cand = []
    for (x, z) in sorted(footprint):
        if (x, z) in corridor or (abs(x) <= 1 and z > 0):
            continue
        top = d.get(x, 0, z)
        if not top or base_of(top) not in GROUNDY:
            continue
        if d.get(x, 1, z) is not None:
            continue
        cand.append((x, z))
    rnd.shuffle(cand)
    for (x, z) in cand:
        if rnd.random() < density:
            d.put(x, 1, z, rnd.choice(pal))
    if boulders:
        edge = []
        for (x, z) in sorted(footprint):
            if abs(x) <= 1 and z > 0:
                continue
            top = d.get(x, 0, z)
            if not top or base_of(top) not in (GROUNDY | {"stone_bricks", "cobblestone",
                                                          "mossy_cobblestone", "gravel",
                                                          "mossy_stone_bricks", "cracked_stone_bricks"}):
                continue
            if d.get(x, 1, z) is not None or d.get(x, 2, z) is not None:
                continue
            if any((x + dx, z + dz) not in footprint for dx in (-1, 0, 1) for dz in (-1, 0, 1)):
                edge.append((x, z))
        rnd.shuffle(edge)
        n = 0
        for (x, z) in edge:
            if n >= 2:
                break
            if d.get(x, 1, z) is not None:
                continue
            d.put(x, 1, z, rnd.choice(["mossy_cobblestone", "cobblestone", "stone"]))
            if (x + 1, z) in footprint and d.get(x + 1, 1, z) is None:
                d.put(x + 1, 1, z, "mossy_cobblestone")
            n += 1
