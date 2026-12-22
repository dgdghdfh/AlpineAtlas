"""designs_c.py - v3 (indices 12-17): larger, more realistic versions."""
from voxlib import stair, slab, fence, wallp, pane
from bhelpers import *


# ------------------------------------------------------------ 12 三角木屋
def aframe(d):
    # stone plinth + timber floor
    fill_mix(d, -5, 5, -4, 2, 0, [("cobblestone", 38), ("stone_bricks", 28), ("mossy_cobblestone", 12),
                                   ("gravel", 22)])
    for x in range(-4, 5):
        for z in range(-3, 2):
            d.put(x, 0, z, "dark_oak_planks" if h3(x, 0, z, 3) else "spruce_planks")
    # path to the door
    for z in (3, 4, 5):
        for x in (-1, 0, 1):
            d.put(x, 0, z, "dirt_path" if h3(x, 0, z, 3) else "gravel")
    # knee walls: stone base course, timber above
    walls_rect(d, -5, 5, -4, 2, 1, 3, "dark_oak_planks")
    for x in range(-5, 6):
        for z in range(-4, 3):
            if x in (-5, 5) or z in (-4, 2):
                d.put(x, 1, z, "stone_bricks" if h3(x, 1, z, 10) < 6 else "cobblestone")
                d.put(x, 2, z, "dark_oak_planks" if h3(x, 2, z, 10) < 7 else "spruce_planks")
    # A-frame roof: deep overhang, white gable ends, timber trim, crest + finials
    gable2(d, 0, -1, 5, 3, 3, eave="deepslate_tiles", fascia="cobblestone", axis="z",
           overhang=1, gable_mat="white_terracotta", gable_timber="dark_oak_log",
           ridge_mat="deepslate_tiles", gable_window=False,
           crest="deepslate_tiles", finial="dark_oak_fence", eave_lantern=True)
    # front gable glazing (z = 2): y=5 half 3, y=6 half 2, y=7 half 1
    for x in range(-2, 3):
        d.put(x, 5, 2, "glass_pane")
    for x in (-1, 0, 1):
        d.put(x, 6, 2, "glass_pane")
    d.put(0, 7, 2, "glass_pane")
    # back gable glazing (z = -4): y=6 half 2, y=7 half 1
    for x in (-1, 0, 1):
        d.put(x, 6, -4, "glass_pane")
    d.put(0, 7, -4, "glass_pane")
    # interior lights below the ridge
    for y in (6, 7, 8):
        if d.get(0, y, 0) is None:
            light(d, 0, y, 0)
    # chimney
    for y in range(1, 14):
        d.put(-3, y, -2, "stone_bricks" if y < 11 else "chiseled_stone_bricks")
    slab(d, "cobblestone", -3, 14, -2, "top")
    # door + windows with timber frames and stone sills
    door(d, 0, 1, 2, "south", mat="dark_oak", h=2, frame="dark_oak_planks", top="dark_oak_planks")
    window(d, -4, 1, 2, "south", w=2, h=2, frame="dark_oak_planks", sill="stone_bricks", top="dark_oak_planks")
    window(d, 3, 1, 2, "south", w=2, h=2, frame="dark_oak_planks", sill="stone_bricks", top="dark_oak_planks")
    window(d, -5, 1, -2, "west", w=2, h=2, frame="dark_oak_planks", sill="stone_bricks", top="dark_oak_planks")
    window(d, 5, 1, -2, "east", w=2, h=2, frame="dark_oak_planks", sill="stone_bricks", top="dark_oak_planks")
    window(d, -1, 1, -4, "north", w=2, h=2, frame="dark_oak_planks", sill="stone_bricks", top="dark_oak_planks")
    # hanging lantern under the ridge
    chain(d, 0, 8, -1)
    lantern(d, 0, 7, -1, hanging=True)
    # yard details
    for (px, py, pz) in ((6, 1, -3), (6, 1, -2), (6, 2, -3)):
        d.put(px, py, pz, "oak_log")
    d.put(6, 1, 1, "barrel")
    d.put(6, 1, 0, "hay_block")
    flower_pot(d, -6, 1, 2)
    for x in (-2, 2):
        post_lantern(d, "spruce", x, 4, y=1, h=2)
    bench(d, "spruce", -3, -2, 1, 5, back=True)
    brazier(d, 2, 1, 5)


# ------------------------------------------------------------ 13 风车
def windmill(d):
    # stone plinth with grass-stone mix
    for x in range(-4, 5):
        for z in range(-4, 5):
            if x * x + z * z <= 19.8 + 0.45:
                r = h3(x, 0, z, 10)
                d.put(x, 0, z, "cobblestone" if r < 5 else ("stone_bricks" if r < 8 else "mossy_cobblestone"))
    for z in (4, 5):
        for x in (-1, 0, 1):
            d.put(x, 0, z, "dirt_path" if h3(x, 0, z, 3) else "gravel")
    # lower tower: 8x8 round-ish, y1..8
    for dx, dz in ring_cells_d(4.0, 3.0):
        for y in range(1,9):
            if y <= 2:
                key = "cobblestone" if h3(dx, y, dz, 10) < 6 else "mossy_cobblestone"
            elif y == 4:
                key = "polished_andesite"
            elif y == 8:
                key = "dark_oak_planks"
            else:
                r = h3(dx, y, dz, 10)
                key = "stone_bricks" if r < 7 else ("cracked_stone_bricks" if r < 9 else "mossy_stone_bricks")
            d.put(dx, y, dz, key)
    # upper tower: 7x7 plaster, y9..16
    for dx, dz in ring_cells_d(3.5, 2.5):
        for y in range(9, 17):
            if y in (13, 16):
                key = "dark_oak_planks"
            else:
                key = "white_terracotta" if h3(dx, y, dz, 10) < 9 else "quartz_block"
            d.put(dx, y, dz, key)
    # cap skirt (overhanging eave)
    for x in range(-4, 5):
        for z in range(-4, 5):
            if x * x + z * z <= 17.64 + 0.45:
                d.put(x, 17, z, "deepslate_tiles" if h3(x, 17, z, 10) < 7 else "deepslate_bricks")
    cone2(d, 0, 0, [4.0, 3.7, 3.3, 2.9, 2.4, 1.9, 1.3, 0.7], 18,
          eave="deepslate_tiles", fascia="deepslate_bricks", cap="deepslate_tiles", finial="dark_oak_fence")
    # door + windows
    door(d, 0, 1, 4, "south", mat="dark_oak", h=2, frame="stone_bricks", top="chiseled_stone_bricks")
    for (wx, wy, wz, facing) in ((0, 5, 4, "south"), (4, 5, 0, "east"), (-4, 5, 0, "west"), (0, 5, -4, "north")):
        window(d, wx, wy, wz, facing, w=1, h=2)
    for (wx, wy, wz, facing) in ((0, 11, 3, "south"), (3, 11, 0, "east"), (-3, 11, 0, "west"), (0, 11, -3, "north")):
        window(d, wx, wy, wz, facing, w=1, h=2)
    # axle + hub
    d.put(0, 14, 4, "dark_oak_log")
    d.put(0, 14, 5, "dark_oak_log")
    # four striped sails in the plane z = 5 (spar = dark oak fence, cloth = white/red wool)
    for i in range(5):
        y = 15 + i
        cloth = "red_wool" if i in (1, 4) else "white_wool"
        d.put(0, y, 5, "dark_oak_fence")
        d.put(1, y, 5, cloth)
        d.put(2, y, 5, cloth)
    for i in range(5):
        x = 1 + i
        cloth = "red_wool" if i in (1, 4) else "white_wool"
        d.put(x, 14, 5, "dark_oak_fence")
        d.put(x, 15, 5, cloth)
        d.put(x, 16, 5, cloth)
    for i in range(5):
        y = 13 - i
        cloth = "red_wool" if i in (1, 4) else "white_wool"
        d.put(0, y, 5, "dark_oak_fence")
        d.put(-1, y, 5, cloth)
        d.put(-2, y, 5, cloth)
    for i in range(5):
        x = -1 - i
        cloth = "red_wool" if i in (1, 4) else "white_wool"
        d.put(x, 14, 5, "dark_oak_fence")
        d.put(x, 12, 5, cloth)
        d.put(x, 13, 5, cloth)
    # yard props
    d.put(4, 1, 2, "barrel")
    d.put(4, 1, 1, "barrel")
    d.put(-4, 1, 2, "hay_block")
    flower_pot(d, 3, 1, 4)
    for x in (-3, 3):
        post_lantern(d, "spruce", x, 5, y=1, h=2)


# ------------------------------------------------------------ 14 灯塔
def lighthouse(d):
    # rock plinth
    for x in range(-4, 5):
        for z in range(-4, 5):
            if x * x + z * z <= 19.8 + 0.45:
                r = h3(x, 0, z, 10)
                key = "cobblestone" if r < 4 else ("stone_bricks" if r < 7 else ("mossy_cobblestone" if r < 9 else "gravel"))
                d.put(x, 0, z, key)
    for x in (-1, 0, 1):
        for z in (4, 5):
            d.put(x, 0, z, "dirt_path" if h3(x, 0, z, 3) else "gravel")
    # tapering tower y1..19
    for dx, dz in ring_cells_d(3.6, 2.4):
        for y in range(1, 20):
            if y <= 2:
                key = "cobblestone" if h3(dx, y, dz, 10) < 6 else "mossy_cobblestone"
            elif y == 3:
                key = "stone_bricks" if h3(dx, y, dz, 10) < 7 else "cracked_stone_bricks"
            elif y in (8, 9, 14, 15):
                key = "deepslate_tiles" if h3(dx, y, dz, 10) < 7 else "deepslate_bricks"
            else:
                key = "white_terracotta" if h3(dx, y, dz, 10) < 9 else "quartz_block"
            d.put(dx, y, dz, key)
    door(d, 0, 1, 3, "south", mat="dark_oak", h=2, frame="stone_bricks", top="chiseled_stone_bricks")
    for wy in (5, 11, 17):
        for (wx, wz, facing) in ((0, 3, "south"), (3, 0, "east"), (-3, 0, "west"), (0, -3, "north")):
            window(d, wx, wy, wz, facing, w=1, h=2)
    # eight buttresses
    for bx, bz in ((4, 1), (4, -1), (-4, 1), (-4, -1), (1, 4), (-1, 4), (1, -4), (-1, -4)):
        d.put(bx, 1, bz, "cobblestone")
        d.put(bx, 2, bz, "cobblestone" if (bx + bz) % 2 else "mossy_cobblestone")
        for y in (3, 4, 5):
            d.put(bx, y, bz, "stone_bricks" if (bx + bz + y) % 3 else "cracked_stone_bricks")
        slab(d, "polished_andesite", bx, 6, bz, "bottom")
    # gallery deck y=20 + railing y=21
    for x in range(-4, 5):
        for z in range(-4, 5):
            if x * x + z * z <= 17.64 + 0.45:
                d.put(x, 20, z, "polished_andesite" if (abs(x) + abs(z)) % 2 else "stone_bricks")
    for dx, dz in ring_cells_d(4.2, 3.5):
        if dx == 0 or dz == 0:
            wallp(d, "andesite", dx, 21, dz)
        else:
            fence(d, "dark_oak", dx, 21, dz)
    # lamp room y21..23
    for x in (-1, 0, 1):
        for z in (-1, 0, 1):
            if abs(x) == 1 and abs(z) == 1:
                for y in (21, 22, 23):
                    d.put(x, y, z, "stone_bricks")
    for (x, z) in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        for y in (21, 22, 23):
            d.put(x, y, z, "glass_pane")
    for y in (21, 22, 23):
        light(d, 0, y, 0)
    cone2(d, 0, 0, [2.9, 2.6, 2.2, 1.8, 1.4, 1.0, 0.5], 24,
          eave="deepslate_tiles", fascia="deepslate_bricks", cap="deepslate_tiles", finial="iron_bars")
    # yard
    d.put(3, 1, 3, "barrel")
    flower_pot(d, -3, 1, 3)
    for x in (-2, 2):
        post_lantern(d, "spruce", x, 5, y=1, h=2)


# ------------------------------------------------------------ 15 宝塔
def pagoda(d):
    fill_mix(d, -5, 5, -5, 5, 0, [("stone_bricks", 40), ("polished_diorite", 25), ("smooth_quartz", 15),
                                   ("gravel", 12), ("cobblestone", 8)])
    for x in (-1, 0, 1):
        d.put(x, 0, 5, "dirt_path" if h3(x, 0, 5, 3) else "gravel")

    def tier(w, y0):
        for x in range(-w, w + 1):
            for z in range(-w, w + 1):
                if max(abs(x), abs(z)) != w:
                    continue
                for y in (y0, y0 + 1, y0 + 2):
                    if abs(x) == w and abs(z) == w:
                        key = "red_terracotta"
                    elif y == y0:
                        key = "stone_bricks" if h3(x, y, z, 10) < 7 else "polished_diorite"
                    elif y == y0 + 2:
                        key = "dark_oak_planks"
                    else:
                        key = "white_terracotta" if h3(x, y, z, 10) < 8 else "quartz_block"
                    d.put(x, y, z, key)
        for (wx, wz) in ((0, w), (0, -w), (w, 0), (-w, 0)):
            d.put(wx, y0 + 1, wz, "glass_pane")
            d.put(wx, y0 + 2, wz, "glass_pane")
        if w >= 2:
            for (fx, fz) in ((1, w), (-1, w), (1, -w), (-1, -w), (w, 1), (w, -1), (-w, 1), (-w, -1)):
                d.put(fx, y0 + 1, fz, "dark_oak_planks")
                d.put(fx, y0 + 2, fz, "dark_oak_planks")
            for (lx, lz) in ((0, w - 1), (0, -(w - 1)), (w - 1, 0), (-(w - 1), 0)):
                if d.get(lx, y0 + 1, lz) is None:
                    light(d, lx, y0 + 1, lz)
        else:
            light(d, 0, y0 + 1, 0)
            light(d, 0, y0 + 2, 0)

    tier(4, 1)
    tier_roof2(d, 4, 1, eave="dark_prismarine", corner="prismarine_bricks", gold="gold_block",
               platform="prismarine_bricks", fascia="deepslate_tiles", lanterns=True)
    tier(3, 6)
    tier_roof2(d, 3, 6, eave="dark_prismarine", corner="prismarine_bricks", gold="gold_block",
               platform="prismarine_bricks", fascia="deepslate_tiles", lanterns=True)
    tier(2, 11)
    tier_roof2(d, 2, 11, eave="dark_prismarine", corner="prismarine_bricks", gold="gold_block",
               platform="prismarine_bricks", fascia="deepslate_tiles", lanterns=True)
    tier(1, 16)
    tier_roof2(d, 1, 16, eave="dark_prismarine", corner="prismarine_bricks", gold="gold_block",
               platform="prismarine_bricks", fascia="deepslate_tiles", lanterns=True)
    # ground-floor door, lintel plaque, flank windows
    door(d, 0, 1, 4, "south", mat="dark_oak", h=2, frame="red_terracotta", top="dark_oak_planks")
    d.put(0, 3, 4, "gold_block")
    for x in (-2, 2):
        for y in (2, 3):
            d.put(x, y, 4, "glass_pane")
        for y in (2, 3):
            if d.get(x, y, 3) is None:
                light(d, x, y, 3)
    # spire: gold cap, chain, gold orb, hanging lantern
    d.put(0, 21, 0, "gold_block")
    chain(d, 0, 22, 0)
    d.put(0, 23, 0, "gold_block")
    lantern(d, 0, 24, 0, hanging=True)
    # base dressing
    for (px, pz) in ((5, 2), (-5, 2), (5, -2), (-5, -2)):
        d.put(px, 1, pz, "pink_petals")
    for (px, pz) in ((2, 5), (-2, 5)):
        d.put(px, 1, pz, "peony")


# ------------------------------------------------------------ 16 石拱门
def archway(d):
    def stone(x, y, z, moss=14):
        r = h3(x, y, z, 100)
        if y == 1:
            return "cobblestone" if r < 55 else ("mossy_cobblestone" if r < 75 else "stone_bricks")
        if r < moss:
            return "mossy_stone_bricks"
        if r < moss + 12:
            return "cracked_stone_bricks"
        return "stone_bricks"

    # paved forecourt + lane
    fill_mix(d, -5, 5, -3, 4, 0, [("stone_bricks", 34), ("cobblestone", 26), ("gravel", 20),
                                   ("mossy_cobblestone", 10), ("dirt_path", 10)])
    for z in range(-5, 6):
        for x in (-1, 0, 1):
            d.put(x, 0, z, "dirt_path" if h3(x, 0, z, 3) else "gravel")
    # flanking gate towers
    for (x0, x1) in ((-5, -3), (3, 5)):
        for x in range(x0, x1 + 1):
            for z in range(-2, 1):
                if not (x in (x0, x1) or z in (-2, 0)):
                    continue
                for y in range(1, 14):
                    d.put(x, y, z, "polished_andesite" if y == 12 else stone(x, y, z))
                d.put(x, 14, z, "stone_bricks" if (x + z) % 2 else "mossy_stone_bricks")
                if (x + z) % 2 == 0:
                    d.put(x, 15, z, "stone_bricks")
        cx = x0 + 1
        slab(d, "stone_bricks", cx, 14, -1, "top")
        d.put(cx, 15, -1, "iron_bars")
        d.put(cx, 16, -1, "iron_bars")
    # central wall with arched opening
    for x in range(-2, 3):
        for z in range(-2, 1):
            for y in range(1, 10):
                d.put(x, y, z, stone(x, y, z))
    for x in range(-2, 3):
        for z in range(-2, 1):
            for y in range(1, 7):
                d.remove(x, y, z)
    for z in range(-2, 1):
        stair(d, "stone_bricks", -2, 6, z, "east")
        stair(d, "stone_bricks", 2, 6, z, "west")
    # wall battlements
    for x in (-2, 0, 2):
        for z in (-2, 0):
            d.put(x, 10, z, "stone_bricks")
    # portcullis + hanging lantern
    for x in (-1, 0, 1):
        d.put(x, 6, 0, "iron_bars")
    chain(d, 0, 6, -1)
    lantern(d, 0, 5, -1, hanging=True)
    # tower windows + banners
    window(d, -4, 6, 0, "south", w=1, h=2)
    window(d, 4, 6, 0, "south", w=1, h=2)
    window(d, 5, 6, -1, "east", w=1, h=2)
    window(d, -5, 6, -1, "west", w=1, h=2)
    banner(d, "blue", -4, 8, 1, "south")
    banner(d, "blue", 4, 8, 1, "south")
    banner(d, "blue", -3, 5, 1, "south")
    banner(d, "blue", 3, 5, 1, "south")
    # stone lantern pedestals
    for x in (-3, 3):
        d.put(x, 1, 3, "chiseled_stone_bricks")
        d.put(x, 2, 3, "stone_bricks")
        lantern(d, x, 3, 3)
    # side buttresses
    for x in (-6, 6):
        for y in range(1, 5):
            d.put(x, y, -1, stone(x, y, -1))
        slab(d, "polished_andesite", x, 5, -1, "bottom")
    # plaza props
    d.put(4, 1, 4, "barrel")
    d.put(-4, 1, 4, "hay_block")
    flower_pot(d, -4, 1, 1)
    flower_pot(d, 4, 1, 1)


# ------------------------------------------------------------ 17 集市
def market(d):
    # paved square
    for x in range(-5, 6):
        for z in range(-4, 5):
            r = h3(x, 0, z, 20)
            if r < 10:
                key = "stone_bricks"
            elif r < 15:
                key = "cobblestone"
            elif r < 18:
                key = "gravel"
            else:
                key = "dirt_path"
            d.put(x, 0, z, key)
    for x in (-1, 0, 1):
        for z in range(-1, 5):
            d.put(x, 0, z, "dirt_path" if h3(x, 0, z, 3) else "gravel")

    def stall(xs, czc, colors, goods):
        x0, x1 = xs[0], xs[-1]
        for x in (x0, x1):
            for y in range(1, 7):
                d.put(x, y, czc - 2, "dark_oak_log")
            for y in range(1, 4):
                d.put(x, y, czc, "dark_oak_log")
        for i, x in enumerate(xs):
            c = colors[i % 2]
            d.put(x, 6, czc - 2, c)
            stair(d, c, x, 5, czc - 1, "north")
            stair(d, c, x, 4, czc, "north")
            stair(d, c, x, 3, czc + 1, "north")
        inner = xs[1:-1]
        for x in inner:
            d.put(x, 1, czc - 2, "spruce_planks")
            d.put(x, 2, czc - 2, "spruce_planks")
            d.put(x, 3, czc - 2, "spruce_planks")
        for x in inner:
            slab(d, "dark_oak", x, 1, czc, "top")
        for i, x in enumerate(inner):
            d.put(x, 2, czc, goods[i % len(goods)])
        d.put(inner[0], 1, czc - 1, "barrel")
        if len(inner) > 1:
            d.put(inner[-1], 1, czc - 1, "chest")
        lantern(d, inner[len(inner) // 2], 3, czc, hanging=True)

    stall([-5, -4, -3, -2], 0, ["bricks", "quartz_block"], ["flower_pot", "dandelion"])
    stall([2, 3, 4, 5], 0, ["prismarine", "quartz_block"], ["flower_pot", "poppy"])
    stall([-1, 0, 1], -2, ["bricks", "quartz_block"], ["flower_pot"])
    # crates & barrels around the square
    d.put(6, 1, 2, "barrel")
    d.put(-6, 1, 2, "hay_block")
    d.put(6, 1, 1, "barrel")
    d.put(-6, 1, 1, "barrel")
    # lantern posts + pots at the entrance
    for x in (-3, 3):
        post_lantern(d, "spruce", x, 4, y=1, h=2)
    for x in (-2, 2):
        flower_pot(d, x, 1, 4)
    d.put(0, 1, 4, "pink_petals")
    d.put(0, 1, 1, "pink_petals")
