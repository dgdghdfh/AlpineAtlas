"""designs_d.py - v3 (indices 18-23): larger, more realistic versions."""
from voxlib import stair, slab, fence, wallp, pane
from bhelpers import *


# ------------------------------------------------------------ 18 果园
def orchard(d):
    # garden ground
    fill_mix(d, -5, 5, -5, 5, 0, [("grass_block", 55), ("dirt_path", 15), ("coarse_dirt", 12),
                                   ("moss_block", 10), ("gravel", 8)])
    # low garden wall with slab caps, gate posts at the front
    for x in range(-4, 5):
        for z in (-4, 4):
            if z == 4 and abs(x) <= 1:
                continue
            r = h3(x, 1, z, 10)
            key = "stone_bricks" if r < 5 else ("mossy_stone_bricks" if r < 8 else "cracked_stone_bricks")
            d.put(x, 1, z, key)
            slab(d, "stone_bricks", x, 2, z, "bottom")
    for z in range(-3, 4):
        for x in (-4, 4):
            r = h3(x, 1, z, 10)
            key = "stone_bricks" if r < 5 else ("mossy_stone_bricks" if r < 8 else "cracked_stone_bricks")
            d.put(x, 1, z, key)
            slab(d, "stone_bricks", x, 2, z, "bottom")
    for x in (-2, 2):
        for y in (1, 2, 3):
            d.put(x, y, 4, "stone_bricks")
        d.put(x, 4, 4, "lantern")
    # path
    for x in (-1, 0, 1):
        for z in range(-1, 6):
            d.put(x, 0, z, "dirt_path" if h3(x, 0, z, 3) else "gravel")
    # irrigation channel
    for x in range(-2, 3):
        d.put(x, 0, -3, "water")
    d.put(1, 1, -3, "lily_pad")
    d.put(-2, 1, -3, "lily_pad")
    slab(d, "stone_bricks", 0, 1, -3, "bottom")
    # crop beds either side of the path
    for sx in (-3, 2):
        for x in range(sx, sx + 2):
            for z in range(1, 4):
                d.put(x, 0, z, "farmland")
                d.put(x, 1, z, "wheat" if h3(x, 1, z, 3) else "carrots")
    # flowering cherry trees inside the wall
    def tree(tx, tz, th):
        for y in range(1, th + 1):
            d.put(tx, y, tz, "dark_oak_log")
        cy = th + 2
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                for dz in range(-2, 3):
                    if dx * dx + dy * dy + dz * dz <= 6.5:
                        if d.get(tx + dx, cy + dy, tz + dz) is None:
                            d.put(tx + dx, cy + dy, tz + dz, "cherry_leaves")

    tree(-3, -2, 5)
    tree(3, -2, 5)
    # stone lanterns, bench, blossoms
    for x in (-2, 2):
        d.put(x, 1, -1, "chiseled_stone_bricks")
        d.put(x, 2, -1, "stone_bricks")
        lantern(d, x, 3, -1)
    bench(d, "spruce", -3, -2, 1, 0, back=True)
    for (px, pz) in ((-2, -2), (2, -2), (-1, -4), (1, -4), (-3, 1), (3, 1)):
        if d.get(px, 1, pz) is None:
            d.put(px, 1, pz, "pink_petals")


# ------------------------------------------------------------ 19 马厩
def stable(d):
    # yard
    fill_mix(d, -5, 5, -4, 2, 0, [("dirt_path", 34), ("coarse_dirt", 26), ("gravel", 20),
                                   ("cobblestone", 12), ("grass_block", 8)])
    # timber floor inside
    for x in range(-3, 4):
        for z in range(-3, 1):
            d.put(x, 0, z, "spruce_planks" if h3(x, 0, z, 3) else "dark_oak_planks")
    # path
    for x in (-1, 0, 1):
        for z in range(2, 6):
            d.put(x, 0, z, "dirt_path" if h3(x, 0, z, 3) else "gravel")
    # barn walls y1..4
    walls_rect(d, -4, 4, -4, 1, 1, 4, "white_terracotta")
    for x in range(-4, 5):
        for z in range(-4, 2):
            if x in (-4, 4) or z in (-4, 1):
                d.put(x, 1, z, "stone_bricks" if h3(x, 1, z, 10) < 7 else "cobblestone")
                d.put(x, 4, z, "dark_oak_planks" if h3(x, 4, z, 10) < 8 else "spruce_planks")
    for x in (-4, 4):
        for z in (-4, 1):
            d.column(x, 1, 4, z, "dark_oak_log")
    # wide open entrance on the front (z = 1)
    for x in (-1, 0, 1):
        for y in (1, 2, 3):
            d.remove(x, y, 1)
    d.put(-2, 1, 1, "hay_block")
    d.put(2, 1, 1, "barrel")
    # roof: ridge along x, gable ends east/west
    gable2(d, 0, -1, 4, 3, 4, eave="deepslate_tiles", fascia="cobblestone", axis="x",
           overhang=1, gable_mat="white_terracotta", gable_timber="dark_oak_log",
           ridge_mat="deepslate_tiles", gable_window=False,
           crest="deepslate_tiles", finial="dark_oak_fence", eave_lantern=True)
    # hay-loft door in the east gable + hoist
    door(d, 4, 5, -1, "east", mat="spruce", h=2, frame="dark_oak_log", top="dark_oak_planks")
    d.put(5, 7, -1, "dark_oak_fence")
    chain(d, 5, 6, -1)
    d.put(5, 5, -1, "hay_block")
    window(d, -4, 5, -1, "west", w=1, h=2)
    # front windows
    for x in (-3, 3):
        window(d, x, 2, 1, "south", w=1, h=2, frame="dark_oak_planks", top="dark_oak_planks")
    # back windows
    for x in (-2, 2):
        window(d, x, 2, -4, "north", w=1, h=2, frame="dark_oak_planks", top="dark_oak_planks")
    # chimney
    for y in range(1, 12):
        d.put(-3, y, -2, "stone_bricks" if y < 9 else "chiseled_stone_bricks")
    slab(d, "cobblestone", -3, 12, -2, "top")
    # stalls: partition at x = 0, fronts at z = -1 with gates
    for z in (-3, -2, -1):
        fence(d, "spruce", 0, 1, z)
        fence(d, "spruce", 0, 2, z)
    for x in (-3, -1, 1, 3):
        fence(d, "spruce", x, 1, -1)
        fence(d, "spruce", x, 2, -1)
    for x in (-2, 2):
        fence_gate(d, "spruce", x, 1, -1, "south")
        fence(d, "spruce", x, 2, -1)
    # bedding, feeders, tack
    for (x, z) in ((-3, -2), (-2, -2), (1, -2), (2, -2)):
        d.put(x, 0, z, "hay_block")
    d.put(-3, 1, -3, "barrel")
    d.put(3, 1, -3, "barrel")
    d.put(0, 1, 0, "chest")
    # paddock fences either side of the path
    for x in (2, 3, 4):
        fence(d, "spruce", x, 1, 5)
    for z in (2, 3, 4):
        fence(d, "spruce", 4, 1, z)
        fence(d, "spruce", -4, 1, z)
    for x in (-4, -3, -2):
        fence(d, "spruce", x, 1, 5)
    # yard props
    d.put(-5, 1, 4, "barrel")
    d.put(5, 1, 4, "hay_block")
    d.put(5, 2, 4, "hay_block")
    for x in (-2, 2):
        post_lantern(d, "spruce", x, 4, y=1, h=2)


# ------------------------------------------------------------ 20 阶梯金字塔
def stepped_pyramid(d):
    # five solid tiers, y=0..4
    for k in range(5):
        h = 5 - k
        for x in range(-h, h + 1):
            for z in range(-h, h + 1):
                if abs(x) == h or abs(z) == h:
                    key = "smooth_quartz" if (x + z) % 2 else "polished_diorite"
                else:
                    key = "smooth_stone"
                d.put(x, k, z, key)
        for (sx, sz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            d.put(sx * h, k, sz * h, "gold_block")
    # front flights + gold-trimmed flight corners
    for j in range(4):
        w = 3 - j
        for x in range(-w, w + 1):
            stair(d, "smooth_quartz", x, j + 1, 4 - j, "north")
        for sx in (-1, 1):
            d.put(sx * (w + 1), j + 1, 4 - j, "gold_block")
    # shrine on the summit
    for x in (-1, 0, 1):
        for z in (-1, 0, 1):
            if x == 0 and z == 0:
                continue
            if abs(x) == 1 and abs(z) == 1:
                for y in (5, 6, 7):
                    d.put(x, y, z, "smooth_quartz")
            else:
                d.put(x, 5, z, "stone_bricks")
                d.put(x, 6, z, "glass_pane")
                d.put(x, 7, z, "glass_pane")
    for y in (5, 6, 7):
        light(d, 0, y, 0)
    pyramid2(d, 0, 0, 1, 7, eave="dark_prismarine", corner_mat="prismarine_bricks",
             upturn_tip="gold_block", ridge_mat="prismarine_bricks",
             finial="gold_block", eave_lantern=True)
    # terraces
    for z in (-4, -2, 0, 2, 4):
        for x in (-5, 5):
            if d.get(x, 1, z) is None:
                d.put(x, 1, z, "pink_petals" if z % 4 else "flower_pot")
    for x in (-4, 4):
        d.put(x, 1, 5, "flower_pot")
    for x in (-4, 4):
        post_lantern(d, "birch", x, 5, y=1, h=2)


# ------------------------------------------------------------ 21 阳台住宅
def balcony_house(d):
    fill_mix(d, -4, 4, -4, 4, 0, [("cobblestone", 30), ("stone_bricks", 24), ("dirt_path", 24),
                                   ("coarse_dirt", 14), ("gravel", 8)])
    for x in range(-3, 4):
        for z in range(-3, 2):
            d.put(x, 0, z, "dark_oak_planks" if h3(x, 0, z, 3) else "spruce_planks")
    for x in (-1, 0, 1):
        for z in range(3, 6):
            d.put(x, 0, z, "dirt_path" if h3(x, 0, z, 3) else "gravel")
    # walls y1..11, three storeys
    walls_rect(d, -4, 4, -4, 2, 1, 11, "white_terracotta")
    for x in range(-4, 5):
        for z in range(-4, 3):
            if x in (-4, 4) or z in (-4, 2):
                d.put(x, 1, z, "stone_bricks" if h3(x, 1, z, 10) < 7 else "cobblestone")
                for y in (4, 8, 11):
                    d.put(x, y, z, "dark_oak_planks" if h3(x, y, z, 10) < 8 else "spruce_planks")
    for x in (-4, 4):
        for z in (-4, 2):
            d.column(x, 1, 11, z, "dark_oak_log")
    # interior floors
    for x in range(-3, 4):
        for z in range(-3, 2):
            d.put(x, 4, z, "dark_oak_planks")
            d.put(x, 8, z, "dark_oak_planks")
    # roof
    gable2(d, 0, -1, 4, 3, 11, eave="deepslate_tiles", fascia="cobblestone", axis="z",
           overhang=1, gable_mat="white_terracotta", gable_timber="dark_oak_log",
           ridge_mat="deepslate_tiles", gable_window=True,
           crest="deepslate_tiles", finial="dark_oak_fence", eave_lantern=True)
    # ground floor: door + windows
    door(d, 0, 1, 2, "south", mat="dark_oak", h=2, frame="dark_oak_log", top="dark_oak_planks")
    window(d, -3, 2, 2, "south", w=2, h=2, frame="dark_oak_planks", sill="stone_bricks", top="dark_oak_planks")
    window(d, 2, 2, 2, "south", w=2, h=2, frame="dark_oak_planks", sill="stone_bricks", top="dark_oak_planks")
    window(d, -4, 2, -2, "west", w=2, h=2, frame="dark_oak_planks", sill="stone_bricks", top="dark_oak_planks")
    window(d, 4, 2, -2, "east", w=2, h=2, frame="dark_oak_planks", sill="stone_bricks", top="dark_oak_planks")
    window(d, -1, 2, -4, "north", w=2, h=2, frame="dark_oak_planks", sill="stone_bricks", top="dark_oak_planks")
    # balcony 1 (floor y=4) with posts
    for x in range(-4, 5):
        d.put(x, 4, 3, "dark_oak_planks")
    for x in (-4, 4):
        d.column(x, 1, 3, 3, "dark_oak_log")
    for x in (-4, -2, -1, 0, 1, 2, 4):
        fence(d, "spruce", x, 5, 3)
    for x in (-3, 3):
        flower_pot(d, x, 5, 3)
    door(d, 0, 5, 2, "south", mat="dark_oak", h=2, frame="dark_oak_log", top="dark_oak_planks")
    window(d, -3, 5, 2, "south", w=2, h=2, frame="dark_oak_planks", top="dark_oak_planks")
    window(d, 2, 5, 2, "south", w=2, h=2, frame="dark_oak_planks", top="dark_oak_planks")
    window(d, -4, 5, -2, "west", w=2, h=2, frame="dark_oak_planks", top="dark_oak_planks")
    window(d, 4, 5, -2, "east", w=2, h=2, frame="dark_oak_planks", top="dark_oak_planks")
    # balcony 2 (floor y=8) on upper posts
    for x in range(-4, 5):
        d.put(x, 8, 3, "dark_oak_planks")
    for x in (-4, 4):
        d.column(x, 5, 7, 3, "dark_oak_log")
    for x in (-4, -2, -1, 0, 1, 2, 4):
        fence(d, "spruce", x, 9, 3)
    for x in (-3, 3):
        flower_pot(d, x, 9, 3)
    door(d, 0, 9, 2, "south", mat="dark_oak", h=2, frame="dark_oak_log", top="dark_oak_planks")
    window(d, -3, 9, 2, "south", w=2, h=2, frame="dark_oak_planks", top="dark_oak_planks")
    window(d, 2, 9, 2, "south", w=2, h=2, frame="dark_oak_planks", top="dark_oak_planks")
    window(d, -4, 9, -2, "west", w=2, h=2, frame="dark_oak_planks", top="dark_oak_planks")
    window(d, 4, 9, -2, "east", w=2, h=2, frame="dark_oak_planks", top="dark_oak_planks")
    window(d, -1, 9, -4, "north", w=2, h=2, frame="dark_oak_planks", top="dark_oak_planks")
    # chimney
    for y in range(1, 19):
        d.put(-3, y, -3, "stone_bricks" if y < 15 else "chiseled_stone_bricks")
    slab(d, "cobblestone", -3, 19, -3, "top")
    # yard
    d.put(5, 1, 4, "barrel")
    flower_pot(d, -5, 1, 4)
    for x in (-3, 3):
        post_lantern(d, "spruce", x, 5, y=1, h=2)
    bench(d, "spruce", 2, 3, 1, 5, back=True)
    d.put(0, 1, 3, "pink_petals")


# ------------------------------------------------------------ 22 石冢
def cairn(d):
    # stony mound base
    for x in range(-4, 5):
        for z in range(-4, 5):
            if x * x + z * z <= 17.64 + 0.45:
                r = h3(x, 0, z, 100)
                if r < 30:
                    key = "stone"
                elif r < 55:
                    key = "cobblestone"
                elif r < 80:
                    key = "mossy_cobblestone"
                elif r < 92:
                    key = "gravel"
                else:
                    key = "moss_block"
                d.put(x, 0, z, key)
    for (x, z) in ((0, 4), (0, -4), (4, 0), (-4, 0)):
        pass
    # path
    for x in (-1, 0, 1):
        for z in (3, 4, 5):
            d.put(x, 0, z, "dirt_path" if h3(x, 0, z, 3) else "gravel")
    # tiers
    tiers = [
        (1, 11.3, [("stone_bricks", 40), ("cracked_stone_bricks", 20), ("mossy_stone_bricks", 25), ("cobblestone", 15)]),
        (2, 6.65, [("stone", 40), ("cobblestone", 30), ("mossy_cobblestone", 20), ("stone_bricks", 10)]),
        (3, 3.3, [("stone_bricks", 50), ("mossy_stone_bricks", 30), ("cracked_stone_bricks", 20)]),
        (4, 1.25, [("smooth_stone", 50), ("stone_bricks", 50)]),
    ]
    for y, lim, items in tiers:
        for x in range(-4, 5):
            for z in range(-4, 5):
                if x * x + z * z <= lim:
                    r = h3(x, y, z, 100)
                    acc = 0
                    key = items[-1][0]
                    for k, w in items:
                        acc += w
                        if r < acc:
                            key = k
                            break
                    d.put(x, y, z, key)
    d.put(0, 5, 0, "chiseled_stone_bricks")
    chain(d, 0, 6, 0)
    lantern(d, 0, 7, 0, hanging=True)
    # standing stones round the mound
    stones = [(-3, -3, 4), (3, -3, 5), (-3, 3, 3), (3, 3, 4), (-4, 0, 2), (4, 0, 3), (0, -4, 4)]
    for i, (sx, sz, sh) in enumerate(stones):
        key = ("stone_bricks", "mossy_stone_bricks", "cracked_stone_bricks", "cobblestone")[i % 4]
        for y in range(1, sh + 1):
            d.put(sx, y, sz, key if y < sh else "mossy_stone_bricks")
        slab(d, "stone_bricks", sx, sh + 1, sz, "bottom")
    # fallen blocks and tufts
    d.put(-2, 1, 4, "mossy_cobblestone")
    d.put(2, 1, -3, "cracked_stone_bricks")
    d.put(1, 1, 4, "cobblestone")
    for (px, pz) in ((4, 2), (-4, -2), (2, 0), (-2, 0)):
        if d.get(px, 1, pz) is None:
            d.put(px, 1, pz, "fern" if (px + pz) % 2 else "pink_petals")


# ------------------------------------------------------------ 23 断桥
def ruined_bridge(d):
    # river (flows along x), z -2..2
    for x in range(-5, 6):
        for z in range(-2, 3):
            d.put(x, 0, z, "water")
    # natural banks: stone abutments under the bridge, soft ground elsewhere
    for x in range(-5, 6):
        for z in (-3, 3):
            if abs(x) <= 3:
                d.put(x, 0, z, "stone_bricks" if h3(x, 0, z, 7) < 4 else "mossy_stone_bricks")
            else:
                r = h3(x, 0, z, 10)
                d.put(x, 0, z, "gravel" if r < 3 else ("mossy_cobblestone" if r < 5 else ("clay" if r < 6 else "grass_block")))
    # paths on both banks
    for x in (-1, 0, 1):
        for z in (4, 5, -4, -5):
            d.put(x, 0, z, "dirt_path" if h3(x, 0, z, 3) else "gravel")
    # deck y=1 across the river; north-east corner has collapsed
    missing = {(0, -2), (1, -2), (2, -2), (3, -2), (1, -1), (2, -1), (3, -1)}
    for x in range(-3, 4):
        for z in range(-2, 3):
            if (x, z) in missing:
                continue
            r = h3(x, 1, z, 10)
            d.put(x, 1, z, "stone_bricks" if r < 7 else ("mossy_stone_bricks" if r < 9 else "cracked_stone_bricks"))
    # bank steps
    for x in (-2, -1, 0, 1, 2):
        stair(d, "stone_bricks", x, 1, 3, "north")
        stair(d, "stone_bricks", x, 1, -3, "south")
    # parapets: intact on the south half, a ragged remnant on the north-west
    for x in (-3, 3):
        for z in range(0, 3):
            if d.has(x, 1, z):
                wallp(d, "cobblestone", x, 2, z)
                if z in (0, 2):
                    slab(d, "cobblestone", x, 3, z, "top")
    for z in (-2, -1):
        if d.has(-3, 1, z):
            wallp(d, "cobblestone", -3, 2, z)
    slab(d, "cobblestone", -3, 3, -2, "top")
    # fallen masonry at the break and on the bank
    d.put(1, 0, -2, "cracked_stone_bricks")
    d.put(2, 0, -1, "mossy_cobblestone")
    d.put(0, 0, -2, "cobblestone")
    d.put(3, 0, -2, "cracked_stone_bricks")
    d.put(3, 1, 4, "cracked_stone_bricks")
    d.put(4, 1, 4, "mossy_cobblestone")
    slab(d, "cobblestone", 4, 2, 4, "bottom")
    d.put(-4, 1, 4, "mossy_cobblestone")
    # reeds on the banks, lily pads on the open water
    for (px, pz) in ((4, 3), (-4, 3), (4, -3), (-4, -3), (-5, 3), (5, -3)):
        if d.get(px, 1, pz) is None:
            d.put(px, 1, pz, "tall_grass" if (px + pz) % 2 else "short_grass")
    for (px, pz) in ((4, 1), (-4, -1), (4, -2), (-4, 2)):
        d.put(px, 1, pz, "lily_pad")
    # two lantern posts on the south bank, one shorter on the north
    for x in (-3, 3):
        post_lantern(d, "spruce", x, 4, y=1, h=2)
    post_lantern(d, "spruce", -3, -4, y=1, h=1)
