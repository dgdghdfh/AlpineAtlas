"""designs_a.py - v3 (indices 0-5): larger, more realistic versions."""
from voxlib import stair, slab, fence, wallp, pane
from bhelpers import *


def _corners(d, xs, zs, y0, y1, key):
    for x in xs:
        for z in zs:
            d.column(x, y0, y1, z, key)


# ------------------------------------------------------------ 0 山村民居
def cottage(d):
    # stone yard + path
    fill_mix(d, -4, 4, -4, 4, 0, [("stone_bricks", 34), ("cobblestone", 30), ("mossy_cobblestone", 10),
                                   ("gravel", 18), ("dirt_path", 8)])
    for z in (3, 4, 5):
        for x in (-1, 0, 1):
            d.put(x, 0, z, "dirt_path" if h3(x, 0, z, 3) else "gravel")

    # two-storey walls 9 x 7, y=1..8
    walls_rect(d, -4, 4, -4, 2, 1, 8, "white_terracotta", corner="dark_oak_log")
    for x in range(-4, 5):
        for z in range(-4, 3):
            if not (x in (-4, 4) or z in (-4, 2)):
                continue
            if x in (-4, 4) and z in (-4, 2):
                continue
            d.put(x, 1, z, "stone_bricks" if h3(x, 1, z, 10) < 7 else "cobblestone")
            d.put(x, 4, z, "dark_oak_planks")
            d.put(x, 8, z, "dark_oak_planks")

    # ground floor openings
    door(d, 0, 1, 2, "south", mat="dark_oak", h=2, frame="dark_oak_log", top="dark_oak_planks")
    window(d, -3, 2, 2, "south", w=2, h=2, frame="dark_oak_planks", box="spruce", box_flower="pink_petals")
    window(d, 2, 2, 2, "south", w=2, h=2, frame="dark_oak_planks", box="spruce", box_flower="pink_petals")
    window(d, -4, 2, -2, "west", w=2, h=2, frame="dark_oak_planks", box="spruce", box_flower="poppy")
    window(d, 4, 2, -2, "east", w=2, h=2, frame="dark_oak_planks", box="spruce", box_flower="poppy")
    window(d, -2, 2, -4, "north", w=2, h=2, frame="dark_oak_planks", box="spruce", box_flower="dandelion")

    # upper floor openings
    window(d, -3, 5, 2, "south", w=2, h=2, frame="dark_oak_planks", box="spruce", box_flower="pink_petals")
    window(d, 2, 5, 2, "south", w=2, h=2, frame="dark_oak_planks", box="spruce", box_flower="pink_petals")
    window(d, -4, 5, -2, "west", w=2, h=2, frame="dark_oak_planks")
    window(d, 4, 5, -2, "east", w=2, h=2, frame="dark_oak_planks")
    window(d, -2, 5, -4, "north", w=2, h=2, frame="dark_oak_planks", box="spruce", box_flower="azure_bluet")
    _corners(d, (-4, 4), (-4, 2), 1, 8, "dark_oak_log")

    # balcony over the door (floor y=4, rail y=5)
    for x in range(-3, 4):
        d.put(x, 4, 3, "dark_oak_planks")
    for x in (-3, 3):
        d.column(x, 1, 3, 3, "dark_oak_log")
        fence(d, "dark_oak", x, 5, 3)
    for x in range(-2, 3):
        fence(d, "dark_oak", x, 5, 3)

    # roof: ridge along z, gable ends north/south
    gable2(d, 0, -1, 4, 3, 8, eave="deepslate_tiles", fascia="cobblestone", axis="z", overhang=1,
           gable_mat="white_terracotta", gable_timber="dark_oak_log", ridge_mat="deepslate_tiles",
           gable_window=True, crest="deepslate_tiles", finial="dark_oak_fence", eave_lantern=True)

    # chimney
    for y in range(1, 14):
        d.put(-2, y, -2, "stone_bricks" if y < 12 else "chiseled_stone_bricks")
    slab(d, "cobblestone", -2, 14, -2, "bottom")

    # yard
    d.put(4, 1, 3, "barrel")
    flower_pot(d, -4, 1, 3)
    flower_pot(d, 4, 1, 4)
    bench(d, "spruce", 2, 3, 1, 5, back=True)
    post_lantern(d, "spruce", -2, 4, y=1, h=2)
    brazier(d, -3, 1, 5)


# ------------------------------------------------------------ 1 敞厅
def open_hall(d):
    fill_mix(d, -6, 6, -4, 4, 0, [("polished_andesite", 30), ("stone_bricks", 26), ("smooth_quartz", 12),
                                   ("mossy_stone_bricks", 8), ("gravel", 24)])
    fill_mix(d, -5, 5, -3, 3, 1, [("polished_diorite", 44), ("smooth_quartz", 30), ("stone_bricks", 26)])
    for x in range(-2, 3):
        stair(d, "polished_diorite", x, 1, 4, "north")
    for x in (-1, 0, 1):
        d.put(x, 0, 5, "dirt_path" if h3(x, 0, 5, 3) else "gravel")

    # eight red columns, outer ring shorter than the two inner ones
    for x in (-4, -2, 2, 4):
        for z in (-2, 2):
            top = 8 if abs(x) == 4 else 9
            d.put(x, 2, z, "smooth_quartz")
            d.column(x, 3, top, z, "red_terracotta")
    # beams y=8
    for z in (-2, 2):
        for x in (-3, -1, 0, 1, 3):
            d.put(x, 8, z, "dark_oak_planks")
    for x in (-4, -2, 2, 4):
        for z in (-1, 0, 1):
            d.put(x, 8, z, "dark_oak_planks")

    hip2(d, 0, 0, 5, 4, 7, eave="dark_prismarine", fascia="deepslate_tiles", overhang=1,
         ridge_mat="prismarine_bricks", corner_mat="prismarine_bricks", upturn_tip="gold_block",
         crest="prismarine_brick_slab", finial="gold_block", eave_lantern=True)

    # red carpet
    for x in (-1, 0, 1):
        for z in range(-3, 4):
            d.put(x, 2, z, "red_carpet")
    # railings around the terrace
    for x in list(range(-5, -2)) + list(range(3, 6)):
        fence(d, "dark_oak", x, 3, 3)
        fence(d, "dark_oak", x, 3, -3)
    for z in range(-2, 3):
        fence(d, "dark_oak", -5, 3, z)
        fence(d, "dark_oak", 5, 3, z)
    # benches, planters, banners, chandelier
    bench(d, "dark_oak", -4, -3, 2, 1, back=True)
    bench(d, "dark_oak", 3, 4, 2, 1, back=True)
    for (x, z) in ((5, 3), (-5, 3), (5, -3), (-5, -3)):
        flower_pot(d, x, 2, z)
    for (x, z) in ((3, 3), (-3, 3), (3, -3), (-3, -3)):
        d.put(x, 2, z, "pink_petals")
    banner(d, "red", -4, 6, 3, "south")
    banner(d, "red", 4, 6, 3, "south")
    for y in (12, 11):
        chain(d, 0, y, 0)
    lantern(d, 0, 10, 0, hanging=True)


# ------------------------------------------------------------ 2 圆塔
def round_tower(d):
    # stone plinth
    for x in range(-5, 6):
        for z in range(-5, 6):
            if x * x + z * z <= 4.45 * 4.45 + 0.45:
                r = h3(x, 0, z, 100)
                d.put(x, 0, z, "stone_bricks" if r < 36 else ("cobblestone" if r < 66 else
                      ("mossy_cobblestone" if r < 86 else "gravel")))
    for x in (-1, 0, 1):
        d.put(x, 0, 5, "dirt_path" if h3(x, 0, 5, 3) else "gravel")

    # round wall, y=1..14
    for (dx, dz) in ring_cells_d(4.0, 3.0):
        for y in range(1, 15):
            if y == 1:
                key = "cobblestone"
            elif y in (5, 12):
                key = "polished_andesite"
            else:
                r = h3(dx, y, dz, 100)
                key = "mossy_stone_bricks" if r < 10 else ("cracked_stone_bricks" if r < 20 else "stone_bricks")
            d.put(dx, y, dz, key)

    # buttresses
    for (bx, bz) in ((4, 1), (4, -1), (-4, 1), (-4, -1), (1, 4), (-1, 4), (1, -4), (-1, -4)):
        for y in range(1, 6):
            d.put(bx, y, bz, "cobblestone" if y < 3 else "stone_bricks")
        slab(d, "polished_andesite", bx, 6, bz, "bottom")

    # door + windows
    door(d, 0, 1, 4, "south", mat="dark_oak", h=2, frame="stone_bricks", top="chiseled_stone_bricks")
    window(d, 0, 8, 4, "south", w=1, h=3)
    window(d, 4, 8, 0, "east", w=1, h=3)
    window(d, -4, 8, 0, "west", w=1, h=3)
    window(d, 0, 8, -4, "north", w=1, h=3)
    window(d, 4, 3, 0, "east", w=1, h=2)
    window(d, -4, 3, 0, "west", w=1, h=2)
    window(d, 0, 3, -4, "north", w=1, h=2)
    window(d, 0, 4, 4, "south", w=1, h=2)

    # corbelled cornice + conical roof
    for (dx, dz) in ring_cells_d(4.6, 4.0):
        d.put(dx, 15, dz, "polished_andesite")
    cone2(d, 0, 0, [4.4, 4.1, 3.7, 3.3, 2.9, 2.4, 1.9, 1.4, 0.85], 16,
          eave="deepslate_tiles", fascia="deepslate_bricks", cap="deepslate_tiles", finial="dark_oak_fence")

    # yard
    d.put(3, 1, 3, "barrel")
    flower_pot(d, -3, 1, 3)
    flower_pot(d, 3, 1, -3)
    d.put(-3, 1, -3, "pink_petals")
    post_lantern(d, "spruce", -2, 5, y=1, h=2)
    post_lantern(d, "spruce", 2, 5, y=1, h=2)


# ------------------------------------------------------------ 3 凉亭
def pavilion(d):
    fill_mix(d, -5, 5, -4, 4, 0, [("polished_andesite", 30), ("stone_bricks", 30), ("smooth_quartz", 12),
                                   ("mossy_stone_bricks", 8), ("gravel", 20)])
    fill_mix(d, -4, 4, -3, 3, 1, [("smooth_quartz", 40), ("polished_diorite", 40), ("stone_bricks", 20)])
    for x in range(-2, 3):
        stair(d, "polished_diorite", x, 1, 4, "north")
    for x in (-1, 0, 1):
        d.put(x, 0, 5, "dirt_path" if h3(x, 0, 5, 3) else "gravel")

    # six columns: four corners + mid sides
    for x in (-4, 4):
        for z in (-3, 0, 3):
            d.put(x, 2, z, "smooth_quartz")
            d.column(x, 3, 6, z, "red_terracotta")
    # beams y=6
    for z in (-3, 0, 3):
        for x in (-3, -2, -1, 1, 2, 3):
            d.put(x, 6, z, "dark_oak_planks")
    for x in (-4, 4):
        for z in (-2, -1, 1, 2):
            d.put(x, 6, z, "dark_oak_planks")

    hip2(d, 0, 0, 4, 4, 6, eave="dark_prismarine", fascia="deepslate_tiles", overhang=1,
         ridge_mat="prismarine_bricks", corner_mat="prismarine_bricks", upturn_tip="gold_block",
         crest="prismarine_brick_slab", finial="gold_block", eave_lantern=True)

    # low balustrades (middle bays open)
    for x in (-3, -2, -1, 1, 2, 3):
        fence(d, "dark_oak", x, 3, 3)
        fence(d, "dark_oak", x, 3, -3)
    for x in (-4, 4):
        for z in (-2, -1, 1, 2):
            fence(d, "dark_oak", x, 3, z)

    # furniture
    bench(d, "dark_oak", -3, -1, 2, 2, back=True)
    bench(d, "dark_oak", 1, 3, 2, 2, back=True)
    fence(d, "dark_oak", 0, 2, 0)
    slab(d, "dark_oak", 0, 3, 0, "bottom")
    for (x, z) in ((4, 2), (-4, 2), (4, -2), (-4, -2)):
        flower_pot(d, x, 2, z)
    for (x, z) in ((2, 1), (-2, 1), (2, -1), (-2, -1)):
        d.put(x, 2, z, "pink_petals")
    banner(d, "red", -4, 5, 4, "south")
    banner(d, "red", 4, 5, 4, "south")
    chain(d, 0, 10, 0)
    lantern(d, 0, 9, 0, hanging=True)
    post_lantern(d, "spruce", -2, 5, y=1, h=2)
    post_lantern(d, "spruce", 2, 5, y=1, h=2)


# ------------------------------------------------------------ 4 石墙遗址
def ruins(d):
    # floor / path
    fill_mix(d, -5, 5, -4, 3, 0, [("stone_bricks", 34), ("cobblestone", 26), ("mossy_cobblestone", 14),
                                   ("gravel", 18), ("coarse_dirt", 8)])
    for z in (3, 4, 5):
        for x in (-1, 0, 1):
            d.put(x, 0, z, "dirt_path" if h3(x, 0, z, 3) else "gravel")

    def wall_col(x, z, h, orient="x", moss=18):
        for y in range(1, h + 1):
            r = h3(x, y, z, 100)
            if y == 1:
                key = "cobblestone"
            elif r < moss:
                key = "mossy_stone_bricks"
            elif r < moss + 10:
                key = "cracked_stone_bricks"
            elif r < moss + 16:
                key = "mossy_cobblestone"
            else:
                key = "stone_bricks"
            d.put(x, y, z, key)
        # ragged top
        r = h3(x, 0, z, 7)
        if h >= 4 and r < 3:
            if orient == "x":
                stair(d, "stone_bricks", x, h + 1, z, "east" if h3(x, 0, z, 2) else "west")
            else:
                stair(d, "stone_bricks", x, h + 1, z, "south" if h3(x, 0, z, 2) else "north")
        elif h >= 3 and r < 5:
            slab(d, "stone_bricks", x, h + 1, z, "bottom")

    # west wall x=-5, z=-4..2
    for z, h in zip(range(-4, 3), (9, 8, 10, 7, 9, 5, 4)):
        wall_col(-5, z, h, "z")
    # east wall x=5, z=-4..2
    for z, h in zip(range(-4, 3), (11, 10, 8, 6, 8, 7, 3)):
        wall_col(5, z, h, "z")
    # north wall z=-4, x=-5..5
    for x, h in zip(range(-5, 6), (9, 10, 8, 6, 5, 7, 6, 8, 9, 11, 11)):
        wall_col(x, -4, h, "x")
    # south wall fragments z=2
    for x, h in ((-5, 4), (-4, 5), (-3, 3), (-2, 2), (1, 2), (2, 3), (3, 5), (4, 4), (5, 3)):
        wall_col(x, 2, h, "x")
    # south-west doorway arch remnants at z=2, x=-1..1 stays open

    # tower NE corner: x 2..5, z -4..-1, hollow, up to y=17
    for (x, z) in ((2, -4), (3, -4), (4, -4), (5, -4), (2, -3), (5, -3), (2, -2), (5, -2),
                   (2, -1), (3, -1), (4, -1), (5, -1)):
        tall = 17 if z == -4 or x == 5 else 14
        if x == 2 and z in (-3, -2):
            tall = 12
        for y in range(1, tall + 1):
            r = h3(x, y, z, 100)
            key = "stone_bricks" if r < 70 else ("mossy_stone_bricks" if r < 82 else "cracked_stone_bricks")
            if y == 15:
                key = "polished_andesite"
            d.put(x, y, z, key)
    # tower battlements
    for (x, z) in ((2, -4), (3, -4), (5, -4), (2, -3), (5, -3), (2, -1), (3, -1), (5, -1)):
        if (x + z) % 2 == 0:
            d.put(x, 18, z, "stone_bricks")
    # tower window (hollow interior, so the glow light fits)
    window(d, 3, 9, -4, "north", w=2, h=3, frame="stone_bricks", top="chiseled_stone_bricks", glow=False)
    d.put(3, 11, -3, "light[level=15]")
    d.put(4, 11, -3, "light[level=15]")
    # tower door on the courtyard side
    for y in (1, 2):
        d.put(2, y, -2, "spruce_door[facing=west,half=" + ("lower" if y == 1 else "upper") + ",hinge=left,open=false]")
        d.put(2, y, -3, "stone_bricks")

    # windows in the long walls
    window(d, -3, 4, -4, "north", w=1, h=3, frame="stone_bricks", top="chiseled_stone_bricks", glow=False)
    window(d, -1, 4, -4, "north", w=1, h=2, frame="stone_bricks", glow=False)
    window(d, 5, 4, -3, "east", w=1, h=3, frame="stone_bricks", top="chiseled_stone_bricks", glow=False)
    window(d, -5, 4, -2, "west", w=1, h=3, frame="stone_bricks", top="chiseled_stone_bricks", glow=False)
    window(d, -5, 5, 0, "west", w=1, h=2, frame="stone_bricks", glow=False)
    # a broken gable window in the north wall
    window(d, 0, 8, -4, "north", w=2, h=3, frame="stone_bricks", top="chiseled_stone_bricks", glow=False)

    # buttresses
    for (bx, zs) in ((-6, (-3, -1)), (6, (-3, 0))):
        for bz in zs:
            for y in range(1, 6):
                d.put(bx, y, bz, "cobblestone" if y < 3 else "stone_bricks")
            slab(d, "polished_andesite", bx, 6, bz, "bottom")

    # fallen masonry, column stumps, graves
    for (x, z, key, y) in ((-4, 1, "cobblestone", 1), (-4, 2, "mossy_stone_bricks", 2), (3, 0, "stone_bricks", 1),
                           (3, 1, "stone_bricks", 2), (4, 1, "cracked_stone_bricks", 1), (-2, -2, "mossy_cobblestone", 1),
                           (-3, -2, "stone_bricks", 1)):
        d.put(x, y, z, key)
    for (x, z, h) in ((-3, -2, 3), (2, 1, 2)):
        for y in range(1, h + 1):
            d.put(x, y, z, "chiseled_stone_bricks" if y == h else "stone_bricks")
        slab(d, "stone_bricks", x, h + 1, z, "bottom")
    for (x, z) in ((3, 4), (-3, 4)):
        wallp(d, "cobblestone", x, 1, z)
        slab(d, "cobblestone", x, 2, z, "bottom")
        d.put(x, 1, z + 1, "poppy" if x > 0 else "cornflower")
    d.put(-4, 1, 4, "moss_block")
    d.put(4, 1, 4, "moss_block")


# ------------------------------------------------------------ 5 山门
def gate(d):
    # plaza, terrace, stairs, path
    fill_mix(d, -5, 5, -4, 5, 0, [("polished_andesite", 26), ("stone_bricks", 30), ("smooth_quartz", 14),
                                   ("gravel", 22), ("mossy_stone_bricks", 8)])
    fill_mix(d, -5, 5, -2, 2, 1, [("smooth_quartz", 46), ("polished_diorite", 36), ("stone_bricks", 18)])
    for x in range(-3, 4):
        stair(d, "polished_diorite", x, 1, 3, "north")
    for z in (4, 5):
        for x in (-1, 0, 1):
            d.put(x, 0, z, "dirt_path" if h3(x, 0, z, 3) else "gravel")
    # red carpet up the centre
    for z in (-1, 0, 1):
        d.put(0, 2, z, "red_carpet")
    d.put(0, 2, 2, "red_carpet")
    for x in (-1, 0, 1):
        stair(d, "bricks", x, 1, 3, "north")

    # four columns: outer at x=-4/4, inner at x=-2/2
    for x in (-4, 4):
        d.put(x, 2, 0, "smooth_quartz")
        d.column(x, 3, 8, 0, "red_terracotta")
    for x in (-2, 2):
        d.put(x, 2, 0, "smooth_quartz")
        d.column(x, 3, 9, 0, "red_terracotta")
    # beams y=8
    for x in (-3, -1, 0, 1, 3):
        d.put(x, 8, 0, "dark_oak_planks")
    # side screen walls x=+-4, z=-1..1
    for x in (-4, 4):
        for z in (-1, 0, 1):
            for y in (2, 3, 4, 5):
                d.put(x, y, z, "white_terracotta")
            d.put(x, 2, z, "stone_bricks")
        d.put(x, 6, 0, "gold_block")
        d.put(x, 3, 0, "glass_pane")
        d.put(x, 4, 0, "glass_pane")
        d.put(x, 3, 1, "glass_pane")
        d.put(x, 4, 1, "glass_pane")
        d.put(x, 3, -1, "glass_pane")
        d.put(x, 4, -1, "glass_pane")

    # roof
    hip2(d, 0, 0, 4, 1, 8, eave="dark_prismarine", fascia="deepslate_tiles", overhang=1,
         ridge_mat="prismarine_bricks", corner_mat="prismarine_bricks", upturn_tip="gold_block",
         crest="prismarine_brick_slab", finial="gold_block", eave_lantern=True)

    # plaque
    d.put(0, 9, 1, "chiseled_quartz_block")
    d.put(0, 10, 1, "gold_block")
    # banners
    for x in (-2, 2, -4, 4):
        banner(d, "blue", x, 6, 1, "south")
    # lamp pedestals on the terrace ends
    for x in (-3, 3):
        d.put(x, 2, 2, "chiseled_stone_bricks")
        d.put(x, 3, 2, "stone_bricks")
        lantern(d, x, 4, 2)
    # flowers
    for x in (-5, 5):
        for z in (-1, 1):
            d.put(x, 2, z, "pink_petals")
        flower_pot(d, x, 2, 0)
    post_lantern(d, "spruce", -4, 4, y=1, h=2)
    post_lantern(d, "spruce", 4, 4, y=1, h=2)
    d.put(5, 1, 4, "barrel")
