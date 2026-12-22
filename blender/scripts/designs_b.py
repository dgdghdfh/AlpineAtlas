"""designs_b.py - v3 (indices 6-11): larger, more realistic versions."""
from voxlib import stair, slab, fence, wallp, pane
from bhelpers import *


# ------------------------------------------------------------ 6 商队客栈
def caravanserai(d):
    # yard + path
    fill_mix(d, -6, 6, -5, 5, 0, [("coarse_dirt", 34), ("dirt_path", 24), ("gravel", 22), ("cobblestone", 12),
                                   ("grass_block", 8)])
    for z in (3, 4, 5):
        for x in (-1, 0, 1):
            d.put(x, 0, z, "dirt_path" if h3(x, 0, z, 3) else "gravel")

    # long two-storey building x -5..5, z -4..2, y=1..8
    walls_rect(d, -5, 5, -4, 2, 1, 8, "white_terracotta", corner="dark_oak_log")
    for x in range(-5, 6):
        for z in range(-4, 3):
            if not (x in (-5, 5) or z in (-4, 2)):
                continue
            if x in (-5, 5) and z in (-4, 2):
                continue
            d.put(x, 1, z, "stone_bricks" if h3(x, 1, z, 10) < 7 else "cobblestone")
            d.put(x, 4, z, "dark_oak_planks")
            d.put(x, 8, z, "dark_oak_planks")

    # ground floor front: door + two windows with boxes
    door(d, 0, 1, 2, "south", mat="dark_oak", h=2, frame="dark_oak_log", top="dark_oak_planks")
    window(d, -4, 2, 2, "south", w=2, h=2, frame="dark_oak_planks", box="spruce", box_flower="pink_petals")
    window(d, 3, 2, 2, "south", w=2, h=2, frame="dark_oak_planks", box="spruce", box_flower="pink_petals")
    window(d, -5, 2, -2, "west", w=2, h=2, frame="dark_oak_planks", box="spruce", box_flower="poppy")
    window(d, 5, 2, -2, "east", w=2, h=2, frame="dark_oak_planks", box="spruce", box_flower="poppy")
    window(d, -2, 2, -4, "north", w=2, h=2, frame="dark_oak_planks", box="spruce", box_flower="dandelion")

    # balcony y=4
    for x in range(-4, 5):
        d.put(x, 4, 3, "dark_oak_planks")
    for x in (-4, 4):
        d.column(x, 1, 3, 3, "dark_oak_log")
        fence(d, "dark_oak", x, 5, 3)
        banner(d, "blue", x, 5, 4, "south")
    for x in range(-3, 4):
        fence(d, "dark_oak", x, 5, 3)

    # upper story openings
    door(d, 0, 5, 2, "south", mat="dark_oak", h=2, frame="dark_oak_log", top="dark_oak_planks")
    window(d, -4, 5, 2, "south", w=2, h=2, frame="dark_oak_planks", box="spruce", box_flower="pink_petals")
    window(d, 3, 5, 2, "south", w=2, h=2, frame="dark_oak_planks", box="spruce", box_flower="pink_petals")
    window(d, -5, 5, -2, "west", w=2, h=2, frame="dark_oak_planks")
    window(d, 5, 5, -2, "east", w=2, h=2, frame="dark_oak_planks")
    window(d, -2, 5, -4, "north", w=2, h=2, frame="dark_oak_planks", box="spruce", box_flower="azure_bluet")
    for x in (-5, 5):
        for z in (-4, 2):
            d.column(x, 1, 8, z, "dark_oak_log")

    # roof, ridge along x
    gable2(d, 0, -1, 5, 3, 8, eave="deepslate_tiles", fascia="cobblestone", axis="x", overhang=1,
           gable_mat="white_terracotta", gable_timber="dark_oak_log", ridge_mat="deepslate_tiles",
           gable_window=True, crest="deepslate_tiles", finial="dark_oak_fence", eave_lantern=True)

    # chimney
    for y in range(1, 14):
        d.put(-3, y, -2, "stone_bricks" if y < 12 else "chiseled_stone_bricks")
    slab(d, "cobblestone", -3, 14, -2, "bottom")

    # yard dressing
    d.put(4, 1, 4, "barrel")
    d.put(-4, 1, 4, "barrel")
    d.put(5, 1, 4, "hay_block")
    d.put(5, 1, 3, "hay_block")
    d.put(-5, 1, 4, "hay_block")
    d.put(6, 1, 1, "barrel")
    d.put(-6, 1, 0, "hay_block")
    bench(d, "spruce", -4, -2, 1, 5, back=True)
    post_lantern(d, "spruce", -2, 4, y=1, h=2)
    post_lantern(d, "spruce", 2, 4, y=1, h=2)
    brazier(d, 2, 1, 5)
    d.put(5, 1, -3, "pink_petals")


# ------------------------------------------------------------ 7 水井
def well(d):
    # courtyard paving + path
    fill_mix(d, -5, 5, -5, 5, 0, [("polished_andesite", 28), ("smooth_quartz", 24), ("polished_diorite", 18),
                                   ("stone_bricks", 18), ("gravel", 12)])
    for x in (-1, 0, 1):
        d.put(x, 0, 5, "dirt_path" if h3(x, 0, 5, 3) else "gravel")
    # water basin 5x5
    for x in range(-2, 3):
        for z in range(-2, 3):
            d.put(x, 0, z, "water")
    # stone rim ring x/z +-3 at y=1
    for x in range(-3, 4):
        for z in range(-3, 4):
            if max(abs(x), abs(z)) != 3:
                continue
            r = h3(x, 1, z, 100)
            d.put(x, 1, z, "polished_diorite" if r < 35 else ("stone_bricks" if r < 75 else "chiseled_quartz_block"))
    # steps up to the rim
    for x in (-1, 0, 1):
        stair(d, "polished_diorite", x, 1, 4, "north")
    # corner pillars y=2..6
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(sx * 3, 2, sz * 3, "chiseled_quartz_block")
            d.column(sx * 3, 3, 6, sz * 3, "smooth_quartz")
    # balustrade on the rim, front bay open
    for x in range(-3, 4):
        for z in range(-3, 4):
            if max(abs(x), abs(z)) != 3:
                continue
            if abs(x) == 3 and abs(z) == 3:
                continue
            if z == 3 and abs(x) <= 1:
                continue
            fence(d, "dark_oak", x, 2, z)

    # roof
    pyramid2(d, 0, 0, 4, 5, eave="dark_prismarine", fascia="deepslate_tiles", overhang=1,
             ridge_mat="prismarine_bricks", corner_mat="prismarine_bricks", upturn_tip="gold_block",
             finial="gold_block", eave_lantern=True)
    # well bucket / hanging lantern over the water
    for y in (9, 8):
        chain(d, 0, y, 0)
    lantern(d, 0, 7, 0, hanging=True)
    # lily pads and flowers
    for (x, z) in ((1, 1), (-1, -1), (2, 0), (0, -2), (-2, 1)):
        d.put(x, 1, z, "lily_pad")
    for (x, z) in ((4, 4), (-4, 4), (4, -4), (-4, -4)):
        flower_pot(d, x, 1, z)
    for (x, z) in ((4, 1), (-4, 1), (1, 4), (-1, 4), (4, -1), (-4, -1)):
        d.put(x, 1, z, "pink_petals")
    post_lantern(d, "spruce", -4, 5, y=1, h=2)
    post_lantern(d, "spruce", 4, 5, y=1, h=2)


# ------------------------------------------------------------ 8 瞭望台
def watchpost(d):
    # stone platform
    fill_mix(d, -3, 3, -3, 4, 0, [("stone_bricks", 40), ("cobblestone", 30), ("mossy_cobblestone", 12),
                                   ("gravel", 18)])
    for z in (2, 3, 4, 5):
        for x in (-1, 0, 1):
            d.put(x, 0, z, "dirt_path" if h3(x, 0, z, 3) else "gravel")

    # lower stone stage y=1..4
    walls_rect(d, -2, 2, -3, 1, 1, 4, "stone_bricks")
    for x in (-2, -1, 0, 1, 2):
        for z in (-3, -2, -1, 0, 1):
            if x in (-2, 2) or z in (-3, 1):
                d.put(x, 1, z, "cobblestone" if h3(x, 1, z, 10) < 7 else "stone_bricks")
                d.put(x, 4, z, "polished_andesite")
    # upper timber-framed stage y=5..12 (+ top plate y=13)
    walls_rect(d, -2, 2, -3, 1, 5, 12, "white_terracotta")
    for x in (-2, -1, 0, 1, 2):
        for z in (-3, -2, -1, 0, 1):
            if x in (-2, 2) or z in (-3, 1):
                d.put(x, 8, z, "dark_oak_planks")
                d.put(x, 13, z, "dark_oak_planks")
    for x in (-2, 2):
        for z in (-3, 1):
            d.column(x, 1, 13, z, "dark_oak_log")

    # door and windows
    door(d, 0, 1, 1, "south", mat="dark_oak", h=2, frame="stone_bricks", top="stone_bricks")
    window(d, 0, 6, 1, "south", w=1, h=2, frame="dark_oak_planks", top="dark_oak_planks")
    window(d, 2, 6, -2, "east", w=2, h=2, frame="dark_oak_planks", top="dark_oak_planks")
    window(d, -2, 6, -2, "west", w=2, h=2, frame="dark_oak_planks", top="dark_oak_planks")
    window(d, 0, 10, 1, "south", w=1, h=2, frame="dark_oak_planks")
    window(d, 2, 10, -2, "east", w=2, h=2, frame="dark_oak_planks")
    window(d, -2, 10, -2, "west", w=2, h=2, frame="dark_oak_planks")
    window(d, 0, 10, -3, "north", w=1, h=2, frame="dark_oak_planks")
    # restore corner posts after the frames
    for x in (-2, 2):
        for z in (-3, 1):
            d.column(x, 1, 13, z, "dark_oak_log")

    # observation deck y=14, rail y=15
    for x in range(-3, 4):
        for z in range(-4, 3):
            d.put(x, 14, z, "dark_oak_planks" if h3(x, 14, z, 5) else "spruce_planks")
    for x in range(-3, 4):
        fence(d, "dark_oak", x, 15, -4)
        fence(d, "dark_oak", x, 15, 2)
    for z in range(-3, 2):
        fence(d, "dark_oak", -3, 15, z)
        fence(d, "dark_oak", 3, 15, z)
    # brackets under the overhang
    for (x, z) in ((3, -4), (3, 2), (-3, -4), (-3, 2), (3, -1), (-3, -1)):
        fence(d, "dark_oak", x, 13, z)
    # brazier
    brazier(d, 2, 15, -3)
    brazier(d, -2, 15, -3)

    # lookout hut 3x3 y=15..18
    walls_rect(d, -1, 1, -2, 0, 15, 18, "white_terracotta")
    for x in (-1, 1):
        for z in (-2, 0):
            d.column(x, 15, 18, z, "dark_oak_log")
    for y in (16, 17):
        d.put(0, y, 0, "glass_pane")
        d.put(0, y, -2, "glass_pane")
        d.put(1, y, -1, "glass_pane")
        d.put(-1, y, -1, "glass_pane")
        light(d, 0, y, -1)
    pyramid2(d, 0, -1, 1, 18, eave="deepslate_tiles", fascia="cobblestone", overhang=1,
             ridge_mat="deepslate_tiles", corner_mat="deepslate_tiles", finial="dark_oak_fence")

    # yard
    d.put(3, 1, 3, "barrel")
    d.put(-3, 1, 2, "barrel")
    flower_pot(d, 3, 1, 1)
    post_lantern(d, "spruce", 3, 4, y=1, h=2)
    post_lantern(d, "spruce", -3, 4, y=1, h=2)
    post_lantern(d, "spruce", -3, 4, y=1, h=2)


# ------------------------------------------------------------ 9 祭坛
def shrine(d):
    # stepped altar (3 tiers + top block)
    fill_mix(d, -4, 4, -4, 4, 0, [("polished_diorite", 34), ("smooth_quartz", 26), ("stone_bricks", 24),
                                   ("gravel", 16)])
    for x in range(-3, 4):
        for z in range(-3, 4):
            border = (abs(x) == 3 or abs(z) == 3)
            d.put(x, 1, z, "stone_bricks" if border else ("smooth_quartz" if h3(x, 1, z, 2) else "polished_diorite"))
    for x in range(-2, 3):
        for z in range(-2, 3):
            border = (abs(x) == 2 or abs(z) == 2)
            d.put(x, 2, z, "stone_bricks" if border else "smooth_quartz")
    for x in (-1, 0, 1):
        for z in (-1, 0, 1):
            d.put(x, 3, z, "smooth_quartz")
    for x in (-1, 0, 1):
        stair(d, "polished_diorite", x, 1, 4, "north")
        stair(d, "smooth_quartz", x, 2, 3, "north")
        stair(d, "smooth_quartz", x, 3, 2, "north")
    for x in (-1, 0, 1):
        d.put(x, 0, 5, "dirt_path" if h3(x, 0, 5, 3) else "gravel")

    # four canopy pillars
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(sx * 2, 3, sz * 2, "gold_block")
            d.column(sx * 2, 4, 8, sz * 2, "smooth_quartz")
    # beam ring y=9
    for x in range(-2, 3):
        for z in range(-2, 3):
            if max(abs(x), abs(z)) == 2:
                d.put(x, 9, z, "dark_oak_planks")
    # roof
    pyramid2(d, 0, 0, 3, 8, eave="dark_prismarine", fascia="deepslate_tiles", overhang=1,
             ridge_mat="prismarine_bricks", corner_mat="prismarine_bricks", upturn_tip="gold_block",
             finial="gold_block", eave_lantern=True)
    # chandelier and altar
    chain(d, 0, 11, 0)
    lantern(d, 0, 10, 0, hanging=True)
    d.put(0, 4, 0, "gold_block")
    d.put(0, 5, 0, "pink_petals")
    # corner lamp posts on the base tier
    for sx in (-1, 1):
        for sz in (-1, 1):
            d.put(sx * 4, 1, sz * 4, "chiseled_quartz_block")
            lantern(d, sx * 4, 2, sz * 4)
    # flowers on the base tier
    for (x, z) in ((3, 4), (-3, 4), (4, 3), (-4, 3), (4, -3), (-4, -3), (3, -4), (-3, -4)):
        d.put(x, 1, z, "pink_petals")
    for (x, z) in ((4, 2), (-4, 2), (2, 4), (-2, 4)):
        d.put(x, 1, z, "peony")
    post_lantern(d, "spruce", -3, 5, y=1, h=2)
    post_lantern(d, "spruce", 3, 5, y=1, h=2)


# ------------------------------------------------------------ 10 驿站
def waystation(d):
    # floor, porch and path
    fill_mix(d, -4, 4, -4, 3, 0, [("stone_bricks", 36), ("gravel", 26), ("cobblestone", 22),
                                   ("mossy_cobblestone", 16)])
    for z in (3, 4, 5):
        for x in (-1, 0, 1):
            d.put(x, 0, z, "dirt_path" if h3(x, 0, z, 3) else "gravel")

    # nave x -4..4, z -4..2, walls y=1..7
    def wfn(x, y, z):
        if y == 1:
            return "cobblestone" if h3(x, y, z, 10) < 7 else "stone_bricks"
        r = h3(x, y, z, 100)
        if r < 10:
            return "mossy_stone_bricks"
        if r < 20:
            return "cracked_stone_bricks"
        return "stone_bricks"

    walls_rect(d, -4, 4, -4, 2, 1, 7, "stone_bricks", corner="chiseled_stone_bricks", fn=wfn)

    # buttresses x=+-5 at z=-4,-1,2
    for sx in (-1, 1):
        for bz in (-4, -1, 2):
            for y in range(1, 6):
                d.put(sx * 5, y, bz, "cobblestone" if y < 3 else "stone_bricks")
            slab(d, "polished_andesite", sx * 5, 6, bz, "bottom")

    # door, lancet above it, long side windows and rear windows
    door(d, 0, 1, 2, "south", mat="dark_oak", h=2, frame="stone_bricks", top="chiseled_stone_bricks")
    window(d, 0, 4, 2, "south", w=1, h=3, frame="stone_bricks", top="chiseled_stone_bricks")
    for (x, f) in ((-4, "west"), (4, "east")):
        for z in (-2, 0):
            window(d, x, 3, z, f, w=1, h=3, frame="stone_bricks", top="chiseled_stone_bricks")
    for x in (-2, 1):
        window(d, x, 3, -4, "north", w=2, h=3, frame="stone_bricks", top="chiseled_stone_bricks")

    # gable roof, stone gables, ridge along z
    gable2(d, 0, -1, 4, 3, 7, eave="deepslate_tiles", fascia="stone_bricks", axis="z", overhang=1,
           gable_mat="stone_bricks", gable_timber=None, gable_window=True, ridge_mat="deepslate_tiles",
           crest="deepslate_tiles", finial=None, eave_lantern=True)
    # crosses at both ridge ends
    for z in (3, -5):
        d.put(0, 13, z, "iron_bars")
        d.put(0, 14, z, "iron_bars")
        d.put(-1, 13, z, "iron_bars")
        d.put(1, 13, z, "iron_bars")

    # porch canopy: two posts + slab roof
    for x in (-4, 4):
        d.column(x, 1, 4, 4, "dark_oak_log")
    for x in range(-4, 5):
        slab(d, "deepslate_tiles", x, 5, 4, "bottom")

    # graveyard
    for (x, z) in ((-5, 4), (-3, 5), (2, 5), (5, 4)):
        wallp(d, "cobblestone", x, 1, z)
        slab(d, "cobblestone", x, 2, z, "bottom")
    for (x, z) in ((-5, 5), (5, 5), (-3, 4), (2, 4)):
        if d.get(x, 1, z) is None:
            d.put(x, 1, z, "poppy" if (x + z) % 2 else "cornflower")
    bench(d, "dark_oak", 3, 4, 1, 5, back=True)
    post_lantern(d, "spruce", -2, 4, y=1, h=2)
    post_lantern(d, "spruce", 2, 4, y=1, h=2)
    d.put(-2, 1, 5, "iron_bars")


# ------------------------------------------------------------ 11 路亭
def road_pavilion(d):
    fill_mix(d, -5, 5, -4, 4, 0, [("polished_andesite", 30), ("stone_bricks", 30), ("smooth_quartz", 12),
                                   ("mossy_stone_bricks", 8), ("gravel", 20)])
    fill_mix(d, -4, 4, -3, 3, 1, [("smooth_quartz", 40), ("polished_diorite", 40), ("stone_bricks", 20)])
    for x in range(-2, 3):
        stair(d, "polished_diorite", x, 1, 4, "north")
    for x in (-1, 0, 1):
        d.put(x, 0, 5, "dirt_path" if h3(x, 0, 5, 3) else "gravel")

    # six columns
    for x in (-4, 4):
        for z in (-2, 0, 2):
            d.put(x, 2, z, "smooth_quartz")
            d.column(x, 3, 8, z, "red_terracotta")
    # beams y=8
    for z in (-2, 2):
        for x in (-3, -2, -1, 1, 2, 3):
            d.put(x, 8, z, "dark_oak_planks")
    for x in (-4, 4):
        for z in (-1, 1):
            d.put(x, 8, z, "dark_oak_planks")

    gable2(d, 0, 0, 4, 3, 7, eave="dark_prismarine", fascia="deepslate_tiles", axis="x", overhang=1,
           gable_mat="white_terracotta", gable_timber="dark_oak_log", ridge_mat="prismarine_bricks",
           gable_window=True, crest="prismarine_brick_slab", finial="gold_block", eave_lantern=True)

    # balustrades (middle bays open front and back)
    for z in (-2, 2):
        for x in (-3, -2, -1, 1, 2, 3):
            fence(d, "dark_oak", x, 3, z)
    for x in (-4, 4):
        for z in (-1, 1):
            fence(d, "dark_oak", x, 3, z)

    # benches, table, chandelier, hanging lanterns
    bench(d, "dark_oak", -3, -1, 2, 1, back=True)
    bench(d, "dark_oak", 1, 3, 2, 1, back=True)
    fence(d, "dark_oak", 0, 2, 0)
    slab(d, "dark_oak", 0, 3, 0, "bottom")
    chain(d, 0, 10, 0)
    lantern(d, 0, 9, 0, hanging=True)
    for (x, z) in ((2, 2), (-2, 2), (2, -2), (-2, -2)):
        lantern(d, x, 7, z, hanging=True)
    banner(d, "red", -4, 6, 3, "south")
    banner(d, "red", 4, 6, 3, "south")
    banner(d, "red", -4, 6, -3, "north")
    banner(d, "red", 4, 6, -3, "north")
    for (x, z) in ((4, 3), (-4, 3), (4, -3), (-4, -3)):
        flower_pot(d, x, 2, z)
    for (x, z) in ((3, 2), (-3, 2), (3, -2), (-3, -2)):
        d.put(x, 2, z, "pink_petals")
    post_lantern(d, "spruce", -2, 5, y=1, h=2)
    post_lantern(d, "spruce", 2, 5, y=1, h=2)
