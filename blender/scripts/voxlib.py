"""
voxlib.py - tiny Minecraft-style voxel modelling library for Blender 5.x
Used to design + render improved AlpineAtlas buildings before porting them into the plugin.

Coordinates: Minecraft grid (x east, y up, z south).  A block at (x,y,z) occupies
[x-0.5,x+0.5] x [y,y+1] x [z-0.5,z+0.5].  Blender: X=x, Y=z, Z=y.
"""
import bpy
import math

# --------------------------------------------------------------------------------------
# block state helpers
# --------------------------------------------------------------------------------------

def blk(base, **props):
    if not props:
        return base
    return base + "[" + ",".join(f"{k}={v}" for k, v in sorted(props.items())) + "]"


def parse_block(s):
    if "[" in s and s.endswith("]"):
        base, rest = s.split("[", 1)
        props = dict(kv.split("=", 1) for kv in rest[:-1].split(","))
    else:
        base, props = s, {}
    if base.startswith("minecraft:"):
        base = base[8:]
    return base, props


WOODS = {"oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry",
         "crimson", "warped", "pale_oak", "bamboo"}
ALIASES = {
    "stone_brick": "stone_bricks",
    "mossy_stone_brick": "mossy_stone_bricks",
    "cracked_stone_brick": "cracked_stone_bricks",
    "deepslate_tile": "deepslate_tiles",
    "deepslate_brick": "deepslate_bricks",
    "quartz": "quartz_block",
    "prismarine_brick": "prismarine_bricks",
    "mud_brick": "mud_bricks",
    "brick": "bricks",
    "tuff_brick": "tuff_bricks",
    "polished_blackstone_brick": "polished_blackstone_bricks",
    "nether_brick": "nether_bricks",
    "red_nether_brick": "red_nether_bricks",
    "end_stone_brick": "end_stone_bricks",
    "blackstone_brick": "blackstone_bricks",
}
SHAPE_SUFFIXES = [
    ("_fence_gate", "fence_gate"), ("_pressure_plate", "plate"), ("_hanging_sign", "sign"),
    ("_trapdoor", "trapdoor"), ("_stairs", "stairs"), ("_slab", "slab"), ("_fence", "fence"),
    ("_wall", "wall"), ("_pane", "pane"), ("_door", "door"), ("_carpet", "carpet"),
    ("_banner", "banner"), ("_sign", "sign"), ("_button", "button"), ("_chain", "chain"),
]


def classify(base):
    if base == "iron_bars":
        return "pane", "iron_bars"
    for suf, shape in SHAPE_SUFFIXES:
        if base.endswith(suf) and len(base) > len(suf):
            return shape, base[:-len(suf)]
    return "cube", base


def material_for_family(family):
    if family in WOODS:
        return family + "_planks"
    if family in ALIASES:
        return ALIASES[family]
    return family


FLOWER_HEADS = {
    "poppy": "flower_red", "dandelion": "flower_yellow", "cornflower": "flower_blue",
    "allium": "flower_purple", "azure_bluet": "flower_white", "oxeye_daisy": "flower_white",
    "lily_of_the_valley": "flower_white", "red_tulip": "flower_red", "orange_tulip": "flower_orange",
    "white_tulip": "flower_white", "pink_tulip": "flower_pink", "torchflower": "flower_orange",
    "wither_rose": "flower_dark", "blue_orchid": "flower_cyan",
}
BUSHES = {
    "rose_bush": ("bush_red", "bush_green", 0.8),
    "peony": ("flower_pink_soft", "bush_green", 0.85),
    "lilac": ("flower_lilac", "bush_green", 0.85),
    "sunflower": ("flower_yellow", "flower_stem", 0.3),
}
CROPS = {"wheat": ("crop_wheat", 0.75), "carrots": ("crop_green", 0.35),
         "potatoes": ("crop_green", 0.35), "beetroots": ("crop_green", 0.3)}
# Two-block-tall plants: a single "lower" state alone is removed by the game.
DOUBLE_PLANTS = {"rose_bush", "peony", "lilac", "sunflower", "tall_grass", "large_fern"}
NON_SOLID = set(FLOWER_HEADS) | set(BUSHES) | set(CROPS) | {
    "water", "lava", "lantern", "soul_lantern", "torch", "wall_torch", "campfire", "soul_campfire",
    "short_grass", "tall_grass", "fern", "dead_bush", "pink_petals", "moss_carpet", "snow",
    "lily_pad", "flower_pot", "vine", "glow_berries", "light", "air", "cave_air", "void_air",
}


def is_solid(key):
    if key is None:
        return False
    b, _ = parse_block(key)
    if b in NON_SOLID:
        return False
    sh, _f = classify(b)
    return sh in ("cube", "stairs", "slab")


# --------------------------------------------------------------------------------------
# material looks (procedural, tuned for Cycles + AgX)
# --------------------------------------------------------------------------------------

LOOKS = {}


def L(key, color, kind="matte", rough=0.75, metal=0.0, **kw):
    d = dict(color=color, kind=kind, rough=rough, metal=metal)
    d.update(kw)
    LOOKS[key] = d


# --- plasters / whites / marble
L("white_terracotta", "#E4DDCF", "matte", 0.82)
L("white_concrete", "#D8DBDC", "matte", 0.7)
L("white_wool", "#E9ECEC", "cloth", 0.95)
L("calcite", "#E5E2D9", "stone", 0.7)
L("quartz_block", "#EDE7DC", "marble", 0.35)
L("smooth_quartz", "#EAE4D8", "marble", 0.3)
L("quartz_bricks", "#ECE5D7", "brick", 0.5, scale=1.15, bw=0.45, rh=0.25, mortar=0.012)
L("chiseled_quartz_block", "#EAE4DA", "marble", 0.35)
L("quartz_pillar", "#EAE4DA", "marble", 0.35)
L("diorite", "#CFCFC9", "stone", 0.8)
L("polished_diorite", "#C9C9C3", "stone", 0.45)
L("polished_andesite", "#86898A", "stone", 0.42)
L("andesite", "#8C8C8A", "stone", 0.85)
L("mossy_cobblestone", "#7C8672", "cobble", 0.9)
L("smooth_stone", "#9A9A96", "stone", 0.5)
L("mossy_cobblestone_slab", "#7C8672", "cobble", 0.9)
L("cherry_planks", "#D9A8A4", "wood", 0.6)
L("cherry_log", "#3A2230", "log", 0.75)
L("stripped_cherry_log", "#DCA9A2", "log", 0.6)
L("cherry_leaves", "#F3A9C7", "leaves", 0.8)

# --- glass
for _name, _col, _a in [
    ("glass", "#BFE4EC", 0.22), ("white_stained_glass", "#E6EEF0", 0.30),
    ("pink_stained_glass", "#E8B4D0", 0.34), ("magenta_stained_glass", "#D96A9E", 0.42),
    ("light_blue_stained_glass", "#A8D0EC", 0.34), ("cyan_stained_glass", "#9ADBD2", 0.34),
    ("blue_stained_glass", "#8FA8E0", 0.40), ("yellow_stained_glass", "#F0D478", 0.38),
    ("red_stained_glass", "#D86A5A", 0.40), ("purple_stained_glass", "#A88AD8", 0.40),
    ("orange_stained_glass", "#EBA45C", 0.38), ("lime_stained_glass", "#B0D878", 0.38),
    ("gray_stained_glass", "#8A8E94", 0.40), ("black_stained_glass", "#3A3C44", 0.55),
    ("brown_stained_glass", "#9A7A5A", 0.40), ("green_stained_glass", "#7AA86A", 0.40),
    ("light_gray_stained_glass", "#C6C8CC", 0.34),
]:
    L(_name, _col, "glass", 0.04, alpha=_a)

# --- woods
for _name, _col in [
    ("oak_planks", "#B18A55"), ("spruce_planks", "#74573B"), ("dark_oak_planks", "#3E2C1A"),
    ("birch_planks", "#C9B47D"), ("jungle_planks", "#B07F5A"), ("acacia_planks", "#B35F35"),
    ("mangrove_planks", "#7A3F33"), ("crimson_planks", "#6B2E4A"), ("bamboo_planks", "#C6B566"),
    ("bamboo_mosaic", "#C9B86C"), ("warped_planks", "#2E6A64"),
]:
    L(_name, _col, "wood", 0.62)
for _name, _col in [
    ("oak_log", "#6C5433"), ("spruce_log", "#3D2A19"), ("dark_oak_log", "#2C1E10"),
    ("birch_log", "#E2DBC9"), ("jungle_log", "#584A2A"), ("acacia_log", "#6B6754"),
    ("mangrove_log", "#5A2E23"), ("crimson_stem", "#6A2E49"),
    ("stripped_oak_log", "#B4905C"), ("stripped_spruce_log", "#AD8B5C"),
    ("stripped_dark_oak_log", "#4B3420"), ("stripped_birch_log", "#C8B77F"),
    ("stripped_jungle_log", "#B0805A"), ("stripped_acacia_log", "#B35F35"),
    ("stripped_mangrove_log", "#7B4B3B"),
]:
    L(_name, _col, "log", 0.72)

# --- stone / brick / roofs
L("stone_bricks", "#8C8C89", "brick", 0.8, scale=1.0, bw=0.5, rh=0.25, mortar=0.014)
L("mossy_stone_bricks", "#7E8A72", "brick", 0.85, scale=1.0, bw=0.5, rh=0.25, mortar=0.016)
L("cracked_stone_bricks", "#8A8A86", "brick", 0.82, scale=1.0, bw=0.5, rh=0.25, mortar=0.02)
L("chiseled_stone_bricks", "#8E8E8B", "brick", 0.8, scale=1.0, bw=0.5, rh=0.5, mortar=0.02)
L("stone", "#8F8F8B", "stone", 0.85)
L("cobblestone", "#8A8A88", "cobble", 0.88)
L("andesite", "#8C8C8A", "stone", 0.85)
L("tuff", "#6D6E66", "stone", 0.88)
L("tuff_bricks", "#70726A", "brick", 0.8, scale=1.1, bw=0.5, rh=0.25, mortar=0.014)
L("polished_tuff", "#7E8078", "stone", 0.5)
L("deepslate", "#4A4A50", "stone", 0.85)
L("cobbled_deepslate", "#4C4C54", "cobble", 0.88)
L("polished_deepslate", "#54545C", "stone", 0.5)
L("deepslate_bricks", "#454956", "brick", 0.8, scale=1.0, bw=0.5, rh=0.25, mortar=0.014)
L("deepslate_tiles", "#3B434F", "roof", 0.4, scale=1.35, bw=0.34, rh=0.34, mortar=0.02)
L("bricks", "#9E5E4E", "brick", 0.82, scale=1.1, bw=0.5, rh=0.26, mortar=0.016)
L("mud_bricks", "#8B6A5C", "brick", 0.85, scale=1.0, bw=0.5, rh=0.25, mortar=0.018)
L("sandstone", "#D6C68F", "sand", 0.82)
L("cut_sandstone", "#D9C994", "sand", 0.8)
L("smooth_sandstone", "#D8C991", "sand", 0.78)
L("polished_blackstone_bricks", "#3E3C42", "brick", 0.5, scale=1.0, bw=0.5, rh=0.25, mortar=0.012)
L("polished_blackstone", "#36363B", "stone", 0.4)

# --- teal / copper / glazed roofs
L("oxidized_copper", "#4FA68A", "glaze", 0.28, coat=0.35)
L("weathered_copper", "#86AD98", "glaze", 0.35, coat=0.3)
L("exposed_copper", "#B57A5C", "glaze", 0.4, coat=0.25)
L("copper_block", "#C0694A", "metal", 0.32, metal=0.9)
L("cut_copper", "#C0694A", "metal", 0.36, metal=0.8)
L("dark_prismarine", "#2F5B50", "glaze", 0.3, coat=0.3)
L("prismarine_bricks", "#5FA08E", "glaze", 0.32, coat=0.25)
L("prismarine", "#6BA192", "glaze", 0.36, coat=0.2)

# --- metals
L("gold_block", "#F2C24E", "metal", 0.18, metal=1.0)
L("iron_block", "#D8DADF", "metal", 0.3, metal=1.0)
L("emerald_block", "#46C77F", "metal", 0.2, metal=0.4)
L("amethyst_block", "#8E6BC9", "metal", 0.25, metal=0.2)
L("iron_bars", "#3A3D42", "metal", 0.42, metal=0.8)
L("chain", "#3A3D42", "metal", 0.42, metal=0.8)
L("red", "#A12722", "cloth", 0.9)
L("white", "#E9ECEC", "cloth", 0.95)

# --- terracotta / wool / concrete
for _name, _col in [
    ("terracotta", "#9B5B3E"), ("red_terracotta", "#9C4F3D"), ("orange_terracotta", "#A6603A"),
    ("yellow_terracotta", "#BA8524"), ("brown_terracotta", "#4D3324"),
    ("light_gray_terracotta", "#A8988F"), ("gray_terracotta", "#585A5C"),
    ("cyan_terracotta", "#576D6D"), ("blue_terracotta", "#4B5C8A"), ("pink_terracotta", "#A15B63"),
    ("lime_terracotta", "#8A9A4A"), ("black_terracotta", "#3A2722"),
]:
    L(_name, _col, "matte", 0.86)
for _name, _col in [
    ("red_wool", "#A12722"), ("yellow_wool", "#F2C430"), ("blue_wool", "#35399D"),
    ("cyan_wool", "#158991"), ("lime_wool", "#70B919"), ("green_wool", "#546D1B"),
    ("black_wool", "#1D1D21"), ("light_gray_wool", "#8E8E86"), ("gray_wool", "#3E4447"),
    ("pink_wool", "#EE99AC"), ("orange_wool", "#F07613"), ("magenta_wool", "#BD44B3"),
    ("brown_wool", "#7A5233"), ("purple_wool", "#7A2BA8"),
]:
    L(_name, _col, "cloth", 0.95)
for _name, _col in [
    ("red_concrete", "#8E2121"), ("blue_concrete", "#2C2E8F"), ("cyan_concrete", "#157788"),
    ("light_gray_concrete", "#7D7D73"), ("black_concrete", "#080A0F"),
    ("yellow_concrete", "#F0AF15"), ("green_concrete", "#495A1E"), ("orange_concrete", "#E06100"),
    ("pink_concrete", "#D5658E"), ("purple_concrete", "#64209C"),
]:
    L(_name, _col, "matte", 0.65)

# --- natural
L("dirt", "#7A5A3C", "matte", 0.95, noise=4.0)
L("coarse_dirt", "#6D5035", "matte", 0.95, noise=5.0)
L("grass_top", "#6E9C45", "grass", 0.85)
L("path_top", "#B59A64", "cobble", 0.9)
L("podzol_top", "#6B4A2B", "matte", 0.95)
L("farmland_top", "#5A3E26", "matte", 0.95)
L("mycelium_top", "#8C7B86", "matte", 0.9)
L("snow", "#F1F5FA", "snow", 0.55)
L("snow_block", "#F1F5FA", "snow", 0.5)
L("ice", "#9AC4E6", "ice", 0.08)
L("packed_ice", "#8FB7DA", "ice", 0.15)
L("blue_ice", "#6FA0D8", "ice", 0.12)
L("water", "#2C6EA6", "water", 0.06)
L("gravel", "#8A8788", "stone", 0.9)
L("clay", "#A0A6B0", "stone", 0.7)
L("sand", "#DCD3A6", "sand", 0.85)
L("red_sand", "#C46B3C", "sand", 0.85)
L("moss_block", "#5E8A3A", "grass", 0.9)
L("moss_carpet", "#5E8A3A", "matte", 0.9)
L("lily_pad", "#4E8A3A", "leaves", 0.5)
L("hay_block", "#D2AE3E", "matte", 0.85)
L("chest", "#A97C3F", "wood", 0.6)
L("barrel", "#8A6236", "wood", 0.65)
L("crafting_table", "#9A6B3C", "wood", 0.7)
L("bookshelf", "#8A6236", "wood", 0.7)
L("pink_petals", "#F3A6C6", "matte", 0.8)

# --- leaves
for _name, _col in [
    ("oak_leaves", "#4E7A3A"), ("spruce_leaves", "#355F39"), ("dark_oak_leaves", "#3D5F2C"),
    ("birch_leaves", "#6B9443"), ("azalea_leaves", "#527A3C"),
    ("flowering_azalea_leaves", "#5C8A44"), ("mangrove_leaves", "#517A3E"),
    ("jungle_leaves", "#3F7A2E"), ("bush_green", "#3F6B32"),
]:
    L(_name, _col, "leaves", 0.82)

# --- lights and special
L("lantern_frame", "#2A2724", "metal", 0.45, metal=0.6)
L("lantern_glow", "#FFB24A", "emit", 0.5, strength=18.0)
L("lantern_glow_soul", "#7FE6E0", "emit", 0.5, strength=16.0)
L("window_glow", "#FFC57A", "emit", 0.5, strength=5.0)
L("torch_flame", "#FFC457", "emit", 0.5, strength=25.0)
L("campfire_flame", "#FF9A3C", "emit", 0.5, strength=20.0)
L("glowstone", "#FFD58A", "emit", 0.5, strength=9.0)
L("sea_lantern", "#C4F0E4", "emit", 0.5, strength=8.0)
L("shroomlight", "#FFA24E", "emit", 0.5, strength=9.0)
L("torch_stick", "#7A5A36", "wood", 0.7)
L("campfire_log", "#5B3A22", "log", 0.8)
L("flower_stem", "#4C7A35", "matte", 0.85)
L("flower_red", "#D8392E", "matte", 0.7)
L("flower_yellow", "#F2CC34", "matte", 0.7)
L("flower_blue", "#4B6FD6", "matte", 0.7)
L("flower_purple", "#B07BE0", "matte", 0.7)
L("flower_white", "#F1F1EA", "matte", 0.7)
L("flower_pink", "#F08BB0", "matte", 0.7)
L("flower_orange", "#E88C2E", "matte", 0.7)
L("flower_cyan", "#4FB8D8", "matte", 0.7)
L("flower_dark", "#3A2A30", "matte", 0.7)
L("flower_lilac", "#D0A0E0", "matte", 0.7)
L("flower_pink_soft", "#F3A3C2", "matte", 0.7)
L("bush_red", "#C73240", "matte", 0.75)
L("grass_blade", "#4F8A3A", "matte", 0.85)
L("crop_wheat", "#CDB04E", "matte", 0.85)
L("crop_green", "#5E8F3A", "matte", 0.85)
L("banner_emblem", "#E8D9A8", "cloth", 0.9)
L("door_knob", "#E8B54A", "metal", 0.3, metal=1.0)
for _name, _col in [
    ("white_banner", "#E9E9E3"), ("red_banner", "#A32B2B"), ("blue_banner", "#2E4A8A"),
    ("cyan_banner", "#2E8A8A"), ("black_banner", "#26262A"), ("gold_banner", "#D8A93C"),
]:
    L(_name, _col, "cloth", 0.9)
L("iron", "#D8DADF", "metal", 0.35, metal=1.0)


# --------------------------------------------------------------------------------------
# material node graphs
# --------------------------------------------------------------------------------------

_MATS = {}


def hex_rgb(h):
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def _mul(c, f):
    return tuple(min(1.0, x * f) for x in c)


def _ramp(nt, src, c0, c1, p0=0.35, p1=0.68):
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    el = ramp.color_ramp.elements
    el[0].position = p0
    el[0].color = (*c0, 1)
    el[1].position = p1
    el[1].color = (*c1, 1)
    nt.links.new(src, ramp.inputs["Fac"])
    return ramp


def _objcoord(nt, scale=(1, 1, 1)):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp


def _noise(nt, vec, scale, detail=3.0, rough=0.55, distortion=0.0):
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    n.inputs["Distortion"].default_value = distortion
    nt.links.new(vec, n.inputs["Vector"])
    return n


def _bump(nt, bsdf, height_socket, strength=0.2, distance=0.05):
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = strength
    b.inputs["Distance"].default_value = distance
    nt.links.new(height_socket, b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])


def build_material(key):
    look = LOOKS[key]
    kind = look.get("kind", "matte")
    col = hex_rgb(look["color"])
    rough = look.get("rough", 0.75)
    metal = look.get("metal", 0.0)
    mat = bpy.data.materials.new("M_" + key)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*col, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    try:
        bsdf.inputs["Coat Weight"].default_value = look.get("coat", 0.0)
        if look.get("coat", 0.0) > 0:
            bsdf.inputs["Coat Roughness"].default_value = 0.08
    except Exception:
        pass

    if kind == "glass":
        bsdf.inputs["Alpha"].default_value = look.get("alpha", 0.25)
        bsdf.inputs["Roughness"].default_value = 0.03
        bsdf.inputs["Specular IOR Level"].default_value = 0.8
        return mat
    if kind == "water":
        bsdf.inputs["Alpha"].default_value = 0.72
        bsdf.inputs["Roughness"].default_value = 0.05
        bsdf.inputs["IOR"].default_value = 1.33
        mp = _objcoord(nt)
        n = _noise(nt, mp.outputs["Vector"], 1.6, 4.0, 0.6)
        _bump(nt, bsdf, n.outputs["Fac"], 0.18, 0.12)
        return mat
    if kind == "emit":
        bsdf.inputs["Base Color"].default_value = (*_mul(col, 0.25), 1)
        bsdf.inputs["Emission Color"].default_value = (*col, 1)
        bsdf.inputs["Emission Strength"].default_value = look.get("strength", 10.0)
        return mat

    mp = _objcoord(nt)
    if kind in ("matte", "cloth", "snow", "sand", "grass", "stone", "cobble", "marble"):
        scale = look.get("noise", {"snow": 3.0, "sand": 6.0, "grass": 9.0, "stone": 4.5, "cobble": 5.0,
                                    "marble": 1.4, "cloth": 8.0}.get(kind, 2.5))
        n = _noise(nt, mp.outputs["Vector"], scale, 4.0 if kind != "cloth" else 2.0, 0.6,
                   1.4 if kind == "marble" else 0.0)
        lo, hi = {"snow": (0.94, 1.03), "marble": (0.84, 1.02), "stone": (0.8, 1.14),
                  "cobble": (0.75, 1.18), "grass": (0.8, 1.14), "sand": (0.9, 1.08)}.get(kind, (0.9, 1.07))
        ramp = _ramp(nt, n.outputs["Fac"], _mul(col, lo), _mul(col, hi), 0.3, 0.7)
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        if kind == "cobble":
            vor = nt.nodes.new("ShaderNodeTexVoronoi")
            vor.inputs["Scale"].default_value = 3.2
            nt.links.new(mp.outputs["Vector"], vor.inputs["Vector"])
            ramp2 = _ramp(nt, vor.outputs["Distance"], _mul(col, 0.62), _mul(col, 1.1), 0.05, 0.35)
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.inputs[0].default_value = 0.65
            nt.links.new(ramp.outputs["Color"], mix.inputs[6])
            nt.links.new(ramp2.outputs["Color"], mix.inputs[7])
            nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
            _bump(nt, bsdf, vor.outputs["Distance"], 0.25, 0.04)
        elif kind == "stone":
            _bump(nt, bsdf, n.outputs["Fac"], 0.12, 0.04)
        elif kind == "marble":
            bsdf.inputs["Roughness"].default_value = rough
        return mat

    if kind == "brick" or kind == "roof":
        brick = nt.nodes.new("ShaderNodeTexBrick")
        brick.offset = 0.5
        brick.offset_frequency = 2
        brick.squash = 1.0
        sc = look.get("scale", 1.0)
        brick.inputs["Scale"].default_value = sc
        brick.inputs["Mortar Size"].default_value = look.get("mortar", 0.015)
        brick.inputs["Brick Width"].default_value = look.get("bw", 0.5)
        brick.inputs["Row Height"].default_value = look.get("rh", 0.25)
        brick.inputs["Color1"].default_value = (*_mul(col, 1.06), 1)
        brick.inputs["Color2"].default_value = (*_mul(col, 0.86), 1)
        brick.inputs["Mortar"].default_value = (*_mul(col, 0.5), 1)
        nt.links.new(mp.outputs["Vector"], brick.inputs["Vector"])
        n = _noise(nt, mp.outputs["Vector"], 3.0, 3.0, 0.6)
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 0.35
        nt.links.new(brick.outputs["Color"], mix.inputs[6])
        ramp = _ramp(nt, n.outputs["Fac"], (0.72, 0.72, 0.72), (1.05, 1.05, 1.05), 0.3, 0.7)
        nt.links.new(ramp.outputs["Color"], mix.inputs[7])
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        _bump(nt, bsdf, brick.outputs["Fac"], 0.22, 0.03)
        return mat

    if kind == "glaze":
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.wave_type = "BANDS"
        wave.bands_direction = "X"
        wave.wave_profile = "SIN"
        wave.inputs["Scale"].default_value = 4.0
        wave.inputs["Distortion"].default_value = 0.6
        wave.inputs["Detail"].default_value = 2.0
        nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
        ramp = _ramp(nt, wave.outputs["Fac"], _mul(col, 0.82), _mul(col, 1.12), 0.25, 0.75)
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        n = _noise(nt, mp.outputs["Vector"], 6.0, 3.0, 0.6)
        _bump(nt, bsdf, n.outputs["Fac"], 0.08, 0.03)
        return mat

    if kind == "wood":
        mp2 = _objcoord(nt, (0.8, 5.5, 5.5))
        n = _noise(nt, mp2.outputs["Vector"], 2.2, 4.0, 0.65, 0.4)
        ramp = _ramp(nt, n.outputs["Fac"], _mul(col, 0.8), _mul(col, 1.12), 0.3, 0.72)
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        _bump(nt, bsdf, n.outputs["Fac"], 0.12, 0.03)
        return mat

    if kind == "log":
        mp2 = _objcoord(nt, (2.2, 2.2, 0.55))
        n = _noise(nt, mp2.outputs["Vector"], 3.0, 4.0, 0.6, 0.6)
        ramp = _ramp(nt, n.outputs["Fac"], _mul(col, 0.72), _mul(col, 1.18), 0.3, 0.72)
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        _bump(nt, bsdf, n.outputs["Fac"], 0.2, 0.04)
        return mat

    if kind == "leaves":
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 9.0
        vor.inputs["Randomness"].default_value = 1.0
        nt.links.new(mp.outputs["Vector"], vor.inputs["Vector"])
        ramp = _ramp(nt, vor.outputs["Distance"], _mul(col, 0.45), _mul(col, 1.28), 0.05, 0.5)
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        _bump(nt, bsdf, vor.outputs["Distance"], 0.45, 0.08)
        return mat

    if kind == "metal":
        n = _noise(nt, mp.outputs["Vector"], 5.0, 3.0, 0.6)
        ramp = _ramp(nt, n.outputs["Fac"], (0.85, 0.85, 0.85), (1.05, 1.05, 1.05), 0.3, 0.7)
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 0.5
        mix.inputs[6].default_value = (*col, 1)
        nt.links.new(ramp.outputs["Color"], mix.inputs[7])
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        return mat

    if kind == "ice":
        bsdf.inputs["Alpha"].default_value = 0.85
        return mat

    return mat


def get_material(key):
    m = _MATS.get(key)
    if m is None:
        if key not in LOOKS:
            raise KeyError("missing material look: " + key)
        m = build_material(key)
        _MATS[key] = m
    return m


def reset_material_cache():
    _MATS.clear()


# --------------------------------------------------------------------------------------
# geometry accumulation
# --------------------------------------------------------------------------------------

def add_box(geo, mat, ox, oy, oz, x0, y0, z0, x1, y1, z1):
    """Add an axis aligned box given in block-local MC coordinates (ox,oy,oz = block min corner)."""
    if x1 <= x0 or y1 <= y0 or z1 <= z0:
        return
    X0, X1 = ox + x0, ox + x1
    Y0, Y1 = oz + z0, oz + z1
    Z0, Z1 = oy + y0, oy + y1
    vs, fs = geo.setdefault(mat, ([], []))
    base = len(vs)
    vs.extend([(X0, Y0, Z0), (X1, Y0, Z0), (X1, Y1, Z0), (X0, Y1, Z0),
               (X0, Y0, Z1), (X1, Y0, Z1), (X1, Y1, Z1), (X0, Y1, Z1)])
    fs.extend([(base + 0, base + 4, base + 7, base + 3), (base + 1, base + 2, base + 6, base + 5),
               (base + 0, base + 1, base + 5, base + 4), (base + 3, base + 7, base + 6, base + 2),
               (base + 0, base + 3, base + 2, base + 1), (base + 4, base + 5, base + 6, base + 7)])


HIGH_Q = {
    "north": (0, 0.5, 0, 1, 1, 0.5), "south": (0, 0.5, 0.5, 1, 1, 1),
    "west": (0, 0.5, 0, 0.5, 1, 1), "east": (0.5, 0.5, 0, 1, 1, 1),
}
BOT_Q = {
    "north": (0, 0, 0, 1, 0.5, 0.5), "south": (0, 0, 0.5, 1, 0.5, 1),
    "west": (0, 0, 0, 0.5, 0.5, 1), "east": (0.5, 0, 0, 1, 0.5, 1),
}
# full-block name -> base name used for stairs / slabs (Minecraft naming)
PART_ALIASES = {
    "stone_bricks": "stone_brick", "mossy_stone_bricks": "mossy_stone_brick",
    "cracked_stone_bricks": "cracked_stone_brick", "chiseled_stone_bricks": "chiseled_stone_brick",
    "deepslate_bricks": "deepslate_brick", "deepslate_tiles": "deepslate_tile",
    "prismarine_bricks": "prismarine_brick", "quartz_block": "quartz", "mud_bricks": "mud_brick",
    "bricks": "brick", "tuff_bricks": "tuff_brick", "polished_blackstone_bricks": "polished_blackstone_brick",
    "nether_bricks": "nether_brick", "red_nether_bricks": "red_nether_brick",
    "end_stone_bricks": "end_stone_brick", "sandstone": "sandstone", "cut_sandstone": "cut_sandstone",
}
TOP_SIDE = {
    "grass_block": ("dirt", "grass_top", 0.05),
    "dirt_path": ("dirt", "path_top", 0.08),
    "podzol": ("dirt", "podzol_top", 0.08),
    "farmland": ("dirt", "farmland_top", 0.06),
    "mycelium": ("dirt", "mycelium_top", 0.06),
}


def _connect(d, x, y, z, kind):
    out = {}
    for name, (dx, dz) in (("n", (0, -1)), ("s", (0, 1)), ("w", (-1, 0)), ("e", (1, 0))):
        nk = d.blocks.get((x + dx, y, z + dz))
        if nk is None:
            out[name] = False
            continue
        nb, _ = parse_block(nk)
        if kind == "pane":
            out[name] = classify(nb)[0] == "pane" or is_solid(nk)
        elif kind == "fence":
            out[name] = classify(nb)[0] in ("fence", "fence_gate", "wall") or is_solid(nk)
        else:
            out[name] = classify(nb)[0] in ("wall", "fence", "fence_gate") or is_solid(nk)
    return out


def emit_block(d, x, y, z, key, geo):
    base, props = parse_block(key)
    if base in ("air", "cave_air", "void_air", "light"):
        return
    ox, oy, oz = x - 0.5, y, z - 0.5

    def add(mat, x0, y0, z0, x1, y1, z1):
        add_box(geo, mat, ox, oy, oz, x0, y0, z0, x1, y1, z1)

    # ---- natural top/side blocks
    if base in TOP_SIDE:
        side, top, thick = TOP_SIDE[base]
        add(side, 0, 0, 0, 1, 1 - thick, 1)
        add(top, 0, 1 - thick, 0, 1, 1, 1)
        return

    if base == "water":
        add("water", 0, 0, 0, 1, 0.875, 1)
        return
    if base == "snow":
        layers = int(props.get("layers", 1))
        add("snow", 0, 0, 0, 1, min(1.0, layers / 8.0), 1)
        return
    if base in ("short_grass", "tall_grass", "grass", "fern"):
        for bx, bz, h, w in ((0.3, 0.3, 0.55, 0.09), (0.62, 0.42, 0.45, 0.08),
                             (0.45, 0.68, 0.6, 0.08), (0.22, 0.6, 0.4, 0.07)):
            add("grass_blade", bx - w, 0, bz - w, bx + w, h, bz + w)
        return
    if base in CROPS:
        mat, h = CROPS[base]
        for bx, bz in ((0.25, 0.25), (0.7, 0.3), (0.35, 0.72), (0.75, 0.72)):
            add(mat, bx - 0.05, 0, bz - 0.05, bx + 0.05, h, bz + 0.05)
        return
    if base in FLOWER_HEADS:
        mat = FLOWER_HEADS[base]
        add("flower_stem", 0.46, 0, 0.46, 0.54, 0.5, 0.54)
        add(mat, 0.32, 0.45, 0.32, 0.68, 0.72, 0.68)
        add(mat, 0.42, 0.68, 0.42, 0.58, 0.8, 0.58)
        return
    if base in BUSHES:
        petal, leaf, h = BUSHES[base]
        add(leaf, 0.12, 0, 0.12, 0.88, h, 0.88)
        if base == "sunflower":
            add("flower_stem", 0.44, h, 0.44, 0.56, 1.5, 0.56)
            add("flower_yellow", 0.18, 1.3, 0.38, 0.82, 1.75, 0.62)
        else:
            for (px, py, pz) in ((0.3, 0.45, 0.3), (0.62, 0.6, 0.4), (0.4, 0.7, 0.65), (0.7, 0.35, 0.7),
                                 (0.25, 0.25, 0.6), (0.6, 0.8, 0.25)):
                add(petal, px - 0.1, py, pz - 0.1, px + 0.1, py + 0.16, pz + 0.1)
        return
    if base == "pink_petals":
        for bx, bz in ((0.25, 0.3), (0.6, 0.25), (0.4, 0.6), (0.72, 0.62), (0.3, 0.75)):
            add("pink_petals", bx - 0.09, 0, bz - 0.09, bx + 0.09, 0.03, bz + 0.09)
        return
    if base == "lily_pad":
        add("lily_pad", 0.12, 0.87, 0.12, 0.88, 0.9, 0.88)
        return
    if base in ("vine", "glow_berries"):
        mat = "bush_green"
        for i in range(3):
            add(mat, 0.1, i * 0.33, 0.09, 0.9, i * 0.33 + 0.1, 0.13)
        if base == "glow_berries":
            add("lantern_glow", 0.35, 0.4, 0.08, 0.5, 0.55, 0.16)
            add("lantern_glow", 0.6, 0.72, 0.08, 0.75, 0.87, 0.16)
        return
    if base == "flower_pot":
        add("terracotta", 0.3, 0, 0.3, 0.7, 0.36, 0.7)
        return
    if base in ("campfire", "soul_campfire"):
        add("campfire_log", 0.12, 0, 0.2, 0.88, 0.16, 0.4)
        add("campfire_log", 0.2, 0.16, 0.12, 0.4, 0.3, 0.88)
        add("campfire_log", 0.2, 0.16, 0.6, 0.88, 0.3, 0.8)
        add("campfire_flame" if base == "campfire" else "lantern_glow_soul", 0.32, 0.3, 0.32, 0.68, 0.7, 0.68)
        add("stone", 0.05, 0, 0.05, 0.2, 0.18, 0.2)
        add("stone", 0.82, 0, 0.1, 0.95, 0.16, 0.3)
        return
    if base == "chest":
        add("chest", 0.06, 0, 0.06, 0.94, 0.88, 0.94)
        add("chest", 0.04, 0.88, 0.04, 0.96, 0.98, 0.96)
        add("lantern_frame", 0.42, 0.62, 0.945, 0.58, 0.82, 0.99)
        return
    if base == "barrel":
        add("barrel", 0.08, 0, 0.08, 0.92, 1, 0.92)
        add("lantern_frame", 0.06, 0.16, 0.06, 0.94, 0.24, 0.94)
        add("lantern_frame", 0.06, 0.76, 0.06, 0.94, 0.84, 0.94)
        return
    if base == "hay_block":
        add("hay_block", 0, 0, 0, 1, 1, 1)
        add("crop_wheat", -0.01, 0.2, -0.01, 1.01, 0.27, 1.01)
        add("crop_wheat", -0.01, 0.72, -0.01, 1.01, 0.79, 1.01)
        return
    if base in ("lantern", "soul_lantern"):
        soul = base == "soul_lantern"
        glow = "lantern_glow_soul" if soul else "lantern_glow"
        hanging = props.get("hanging", "false") == "true"
        if hanging:
            add("lantern_frame", 0.45, 0.68, 0.45, 0.55, 1.0, 0.55)
            add("lantern_frame", 0.28, 0.58, 0.28, 0.72, 0.68, 0.72)
            add("lantern_frame", 0.3, 0.12, 0.3, 0.7, 0.58, 0.7)
            add(glow, 0.35, 0.2, 0.35, 0.65, 0.52, 0.65)
        else:
            add("lantern_frame", 0.3, 0, 0.3, 0.7, 0.42, 0.7)
            add(glow, 0.35, 0.08, 0.35, 0.65, 0.36, 0.65)
            add("lantern_frame", 0.26, 0.42, 0.26, 0.74, 0.52, 0.74)
        return
    if base == "torch":
        add("torch_stick", 0.44, 0, 0.44, 0.56, 0.62, 0.56)
        add("torch_flame", 0.4, 0.62, 0.4, 0.6, 0.84, 0.6)
        return
    if base == "wall_torch":
        add("torch_stick", 0.44, 0.55, 0.3, 0.56, 0.7, 0.75)
        add("torch_flame", 0.4, 0.68, 0.65, 0.6, 0.9, 0.85)
        return

    shape, family = classify(base)
    mat = material_for_family(family)

    if shape == "cube":
        if base == "glass" or base.endswith("_stained_glass"):
            add(mat, 0, 0, 0, 1, 1, 1)
        else:
            add(mat, 0, 0, 0, 1, 1, 1)
        return

    if shape == "slab":
        t = props.get("type", "bottom")
        if t == "double":
            add(mat, 0, 0, 0, 1, 1, 1)
        elif t == "top":
            add(mat, 0, 0.5, 0, 1, 1, 1)
        else:
            add(mat, 0, 0, 0, 1, 0.5, 1)
        return

    if shape == "stairs":
        facing = props.get("facing", "north")
        half = props.get("half", "bottom")
        if half == "top":
            add(mat, 0, 0.5, 0, 1, 1, 1)
            add(mat, *BOT_Q.get(facing, BOT_Q["north"]))
        else:
            add(mat, 0, 0, 0, 1, 0.5, 1)
            add(mat, *HIGH_Q.get(facing, HIGH_Q["north"]))
        return

    if shape == "fence":
        conns = _connect(d, x, y, z, "fence")
        add(mat, 0.375, 0, 0.375, 0.625, 1, 0.625)
        for side, on in conns.items():
            if not on:
                continue
            if side == "n":
                add(mat, 0.4375, 0.38, 0, 0.5625, 0.53, 0.5)
                add(mat, 0.4375, 0.74, 0, 0.5625, 0.89, 0.5)
            elif side == "s":
                add(mat, 0.4375, 0.38, 0.5, 0.5625, 0.53, 1)
                add(mat, 0.4375, 0.74, 0.5, 0.5625, 0.89, 1)
            elif side == "w":
                add(mat, 0, 0.38, 0.4375, 0.5, 0.53, 0.5625)
                add(mat, 0, 0.74, 0.4375, 0.5, 0.89, 0.5625)
            else:
                add(mat, 0.5, 0.38, 0.4375, 1, 0.53, 0.5625)
                add(mat, 0.5, 0.74, 0.4375, 1, 0.89, 0.5625)
        return

    if shape == "fence_gate":
        facing = props.get("facing", "north")
        along_x = facing in ("north", "south")
        if along_x:
            for px in (0.04, 0.8):
                add(mat, px, 0, 0.38, px + 0.16, 1, 0.62)
            for yy in (0.3, 0.62, 0.9):
                add(mat, 0.2, yy, 0.44, 0.8, yy + 0.12, 0.56)
        else:
            for pz in (0.04, 0.8):
                add(mat, 0.38, 0, pz, 0.62, 1, pz + 0.16)
            for yy in (0.3, 0.62, 0.9):
                add(mat, 0.44, yy, 0.2, 0.56, yy + 0.12, 0.8)
        return

    if shape == "wall":
        conns = _connect(d, x, y, z, "wall")
        add(mat, 0.25, 0, 0.25, 0.75, 1, 0.75)
        for side, on in conns.items():
            if not on:
                continue
            if side == "n":
                add(mat, 0.3125, 0, 0, 0.6875, 0.875, 0.5)
            elif side == "s":
                add(mat, 0.3125, 0, 0.5, 0.6875, 0.875, 1)
            elif side == "w":
                add(mat, 0, 0, 0.3125, 0.5, 0.875, 0.6875)
            else:
                add(mat, 0.5, 0, 0.3125, 1, 0.875, 0.6875)
        return

    if shape == "pane":
        conns = _connect(d, x, y, z, "pane")
        t = 0.055 if family not in ("iron_bars", "iron") else 0.07
        conn_x = conns["e"] or conns["w"]
        conn_z = conns["n"] or conns["s"]
        if conn_x or not conn_z:
            x0 = 0.0 if conns["w"] else 0.5 - t
            x1 = 1.0 if conns["e"] else 0.5 + t
            add(mat, x0, 0, 0.5 - t, x1, 1, 0.5 + t)
        if conn_z:
            z0 = 0.0 if conns["n"] else 0.5 - t
            z1 = 1.0 if conns["s"] else 0.5 + t
            add(mat, 0.5 - t, 0, z0, 0.5 + t, 1, z1)
        # window glow behind panes that sit next to a light block
        if family not in ("iron_bars", "iron"):
            for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nk = d.blocks.get((x + dx, y, z + dz))
                if nk and parse_block(nk)[0] == "light":
                    if dx == 1:
                        add("window_glow", 0.9, 0.08, 0.08, 0.94, 0.92, 0.92)
                    elif dx == -1:
                        add("window_glow", 0.06, 0.08, 0.08, 0.1, 0.92, 0.92)
                    elif dz == 1:
                        add("window_glow", 0.08, 0.08, 0.9, 0.92, 0.92, 0.94)
                    else:
                        add("window_glow", 0.08, 0.08, 0.06, 0.92, 0.92, 0.1)
        return

    if shape == "trapdoor":
        facing = props.get("facing", "south")
        half = props.get("half", "bottom")
        is_open = props.get("open", "false") == "true"
        if not is_open:
            if half == "top":
                add(mat, 0, 0.8125, 0, 1, 1, 1)
            else:
                add(mat, 0, 0, 0, 1, 0.1875, 1)
        else:
            if facing == "south":
                add(mat, 0, 0, 0.8125, 1, 1, 1)
            elif facing == "north":
                add(mat, 0, 0, 0, 1, 1, 0.1875)
            elif facing == "east":
                add(mat, 0.8125, 0, 0, 1, 1, 1)
            else:
                add(mat, 0, 0, 0, 0.1875, 1, 1)
        return

    if shape == "door":
        facing = props.get("facing", "south")
        half = props.get("half", "lower")
        is_open = props.get("open", "false") == "true"
        if not is_open:
            if facing in ("north", "south"):
                zc = 0.91 if facing == "south" else 0.09
                add(mat, 0.06, 0, zc - 0.04, 0.94, 1, zc + 0.04)
                if half == "upper":
                    add("glass", 0.26, 0.25, zc - 0.055, 0.74, 0.72, zc + 0.055)
                else:
                    add("door_knob", 0.8, 0.42, zc + (0.04 if facing == "south" else -0.08),
                        0.88, 0.52, zc + (0.08 if facing == "south" else -0.04))
            else:
                xc = 0.91 if facing == "east" else 0.09
                add(mat, xc - 0.04, 0, 0.06, xc + 0.04, 1, 0.94)
                if half == "upper":
                    add("glass", xc - 0.055, 0.25, 0.26, xc + 0.055, 0.72, 0.74)
                else:
                    add("door_knob", xc + (0.04 if facing == "east" else -0.08), 0.42, 0.8,
                        xc + (0.08 if facing == "east" else -0.04), 0.52, 0.88)
        else:
            # open door: swung inward, parallel to the facing axis, at the hinge side
            hinge = props.get("hinge", "left")
            if facing in ("north", "south"):
                x0 = 0.06 if hinge == "left" else 0.82
                z0 = 0.1 if facing == "south" else 0.52
                add(mat, x0, 0, z0, x0 + 0.12, 1, z0 + 0.42)
            else:
                z0 = 0.06 if hinge == "left" else 0.82
                x0 = 0.52 if facing == "east" else 0.1
                add(mat, x0, 0, z0, x0 + 0.42, 1, z0 + 0.12)
        return

    if shape == "carpet":
        add(mat, 0, 0, 0, 1, 0.0625, 1)
        return

    if shape == "banner":
        facing = props.get("facing", "south")
        mat = family + "_banner"
        if facing in ("north", "south"):
            add(mat, 0.2, 0.08, 0.46, 0.8, 0.96, 0.5)
            add("banner_emblem", 0.39, 0.36, 0.44, 0.61, 0.66, 0.48)
            add("lantern_frame", 0.16, 0.95, 0.45, 0.84, 1.0, 0.51)
        else:
            add(mat, 0.46, 0.08, 0.2, 0.5, 0.96, 0.8)
            add("banner_emblem", 0.44, 0.36, 0.39, 0.48, 0.66, 0.61)
            add("lantern_frame", 0.45, 0.95, 0.16, 0.51, 1.0, 0.84)
        return

    if shape == "button":
        add(mat, 0.32, 0.9, 0.32, 0.68, 1, 0.68)
        return
    if shape == "plate":
        add(mat, 0.06, 0, 0.06, 0.94, 0.05, 0.94)
        return
    if shape == "chain":
        add("lantern_frame", 0.44, 0, 0.44, 0.56, 1, 0.56)
        return

    # unknown shape -> plain cube
    add(mat, 0, 0, 0, 1, 1, 1)


# --------------------------------------------------------------------------------------
# Design container + meshing
# --------------------------------------------------------------------------------------

class Design:
    def __init__(self, name, family="alpine", rx=5, rz=5, kind=None):
        self.name = name
        self.family = family
        self.rx = rx
        self.rz = rz
        self.kind = kind
        self.blocks = {}

    def put(self, x, y, z, key):
        if key is None:
            self.blocks.pop((x, y, z), None)
            return
        base = key.split("[", 1)[0]
        # Double-height plants occupy two blocks in game; emit both halves.
        if base in DOUBLE_PLANTS and "half=" not in key:
            self.blocks[(x, y, z)] = key + "[half=lower]"
            self.blocks[(x, y + 1, z)] = key + "[half=upper]"
        else:
            self.blocks[(x, y, z)] = key

    def get(self, x, y, z):
        return self.blocks.get((x, y, z))

    def has(self, x, y, z):
        return (x, y, z) in self.blocks

    def remove(self, x, y, z):
        self.blocks.pop((x, y, z), None)

    def fill(self, x1, y1, z1, x2, y2, z2, key):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for y in range(min(y1, y2), max(y1, y2) + 1):
                for z in range(min(z1, z2), max(z1, z2) + 1):
                    self.blocks[(x, y, z)] = key

    def clear(self, x1, y1, z1, x2, y2, z2):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for y in range(min(y1, y2), max(y1, y2) + 1):
                for z in range(min(z1, z2), max(z1, z2) + 1):
                    self.blocks.pop((x, y, z), None)

    def column(self, x, y1, y2, z, key):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.blocks[(x, y, z)] = key

    def sym_x(self):
        for (x, y, z), k in list(self.blocks.items()):
            if x > 0:
                self.blocks[(-x, y, z)] = k

    def sym_z(self):
        for (x, y, z), k in list(self.blocks.items()):
            if z > 0:
                self.blocks[(x, y, -z)] = k

    def bounds(self):
        if not self.blocks:
            return (0, 0, 0, 0, 0, 0)
        xs = [p[0] for p in self.blocks]
        ys = [p[1] for p in self.blocks]
        zs = [p[2] for p in self.blocks]
        return (min(xs), min(ys), min(zs), max(xs), max(ys), max(zs))

    def count(self):
        return len(self.blocks)


def build_mesh(design, name=None, bevel=False):
    """Create Blender mesh objects for a Design. Returns list of objects."""
    name = name or design.name
    geo = {}
    for (x, y, z), key in design.blocks.items():
        emit_block(design, x, y, z, key, geo)
    objs = []
    coll = bpy.context.collection
    for mat_key, (vs, fs) in geo.items():
        mesh = bpy.data.meshes.new(f"{name}__{mat_key}")
        mesh.from_pydata(vs, [], fs)
        mesh.update()
        obj = bpy.data.objects.new(f"{name}__{mat_key}", mesh)
        mesh.materials.append(get_material(mat_key))
        coll.objects.link(obj)
        if bevel:
            mod = obj.modifiers.new("Bevel", "BEVEL")
            mod.width = 0.012
            mod.segments = 1
            mod.limit_method = "ANGLE"
            mod.angle_limit = math.radians(40)
        objs.append(obj)
    return objs


def export_blueprint(design, path):
    import json
    blocks = []
    for (x, y, z), key in sorted(design.blocks.items(), key=lambda kv: (kv[0][1], kv[0][2], kv[0][0])):
        base, props = parse_block(key)
        blocks.append({"x": x, "y": y, "z": z, "block": "minecraft:" + base, "props": props})
    data = {"name": design.name, "family": design.family, "kind": design.kind,
            "radiusX": design.rx, "radiusZ": design.rz, "count": len(blocks), "blocks": blocks}
    steps = getattr(design, "steps", None)
    if steps:
        # Entrance approach cells whose stair block is dropped and re-seated on the
        # local terrain surface at generation time.
        data["steps"] = [[int(x), int(z)] for x, z in steps]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))


# --------------------------------------------------------------------------------------
# shape helpers
# --------------------------------------------------------------------------------------

def part_base(base):
    return PART_ALIASES.get(base, base)


def stair(d, base, x, y, z, facing="north", half="bottom"):
    d.put(x, y, z, blk(part_base(base) + "_stairs", facing=facing, half=half))


def slab(d, base, x, y, z, kind="bottom"):
    d.put(x, y, z, blk(part_base(base) + "_slab", type=kind))


def fence(d, base, x, y, z):
    d.put(x, y, z, part_base(base) + "_fence")


def wallp(d, base, x, y, z):
    d.put(x, y, z, part_base(base) + "_wall")


def pane(d, x, y, z, mat="glass_pane"):
    d.put(x, y, z, mat)


def light(d, x, y, z):
    d.put(x, y, z, "light[level=15]")


def gable_roof(d, cx, cz, hw, hd, wall_top, eave, axis="z", overhang=1,
               gable_mat="white_terracotta", gable_timber=None, ridge_mat=None,
               gable_window=True, attic_light=True):
    """Gable roof. axis='z' => ridge runs along z (slopes toward +-x); axis='x' => ridge along x."""
    y0 = wall_top + 1
    ridge_mat = ridge_mat or eave
    if axis == "z":
        rw = hw + overhang
        zlo, zhi = cz - hd - overhang, cz + hd + overhang
        for i in range(rw):
            y = y0 + i
            xl, xr = cx - rw + i, cx + rw - i
            for z in range(zlo, zhi + 1):
                stair(d, eave, xl, y, z, "east")
                stair(d, eave, xr, y, z, "west")
        for z in range(zlo, zhi + 1):
            slab(d, ridge_mat, cx, y0 + rw, z, "bottom")
        for z in (cz - hd, cz + hd):
            for i in range(rw):
                half = rw - i - 1
                if half < 0:
                    continue
                y = y0 + i
                for x in range(cx - half, cx + half + 1):
                    mat = gable_mat
                    if gable_timber:
                        if i == 0:
                            mat = gable_timber
                        elif half >= 1 and abs(x - cx) == half:
                            mat = gable_timber
                        elif half == 0:
                            mat = gable_timber
                    d.put(x, y, z, mat)
            if gable_window and hw >= 1:
                inner = 1 if z > cz else -1
                for yy in (y0 + 1, y0 + 2):
                    x0 = cx - (1 if hw >= 2 else 0)
                    x1 = cx + (1 if hw >= 2 else 0)
                    for x in range(x0, x1 + 1):
                        d.put(x, yy, z, "glass_pane")
                    if attic_light:
                        light(d, cx, yy, z + inner)
    else:
        rw = hd + overhang
        xlo, xhi = cx - hw - overhang, cx + hw + overhang
        for i in range(rw):
            y = y0 + i
            zn, zs = cz - rw + i, cz + rw - i
            for x in range(xlo, xhi + 1):
                stair(d, eave, x, y, zn, "south")
                stair(d, eave, x, y, zs, "north")
        for x in range(xlo, xhi + 1):
            slab(d, ridge_mat, x, y0 + rw, cz, "bottom")
        for x in (cx - hw, cx + hw):
            for i in range(rw):
                half = rw - i - 1
                if half < 0:
                    continue
                y = y0 + i
                for z in range(cz - half, cz + half + 1):
                    mat = gable_mat
                    if gable_timber:
                        if i == 0:
                            mat = gable_timber
                        elif half >= 1 and abs(z - cz) == half:
                            mat = gable_timber
                        elif half == 0:
                            mat = gable_timber
                    d.put(x, y, z, mat)
            if gable_window and hd >= 1:
                inner = 1 if x > cx else -1
                for yy in (y0 + 1, y0 + 2):
                    z0 = cz - (1 if hd >= 2 else 0)
                    z1 = cz + (1 if hd >= 2 else 0)
                    for z in range(z0, z1 + 1):
                        d.put(x, yy, z, "glass_pane")
                    if attic_light:
                        light(d, x + inner, yy, cz)


def hip_roof(d, cx, cz, hw, hd, wall_top, eave, overhang=1, ridge_mat=None, corner_mat=None):
    y0 = wall_top + 1
    ridge_mat = ridge_mat or eave
    corner_mat = corner_mat or eave
    hw2, hd2 = hw + overhang, hd + overhang
    for i in range(max(hw2, hd2) + 1):
        y = y0 + i
        hx = max(0, hw2 - i)
        hz = max(0, hd2 - i)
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


def pyramid_roof(d, cx, cz, half, y0, eave, ridge_mat=None, corner_mat=None, trim=None, upturn_tip=None):
    """Square eave-to-apex roof starting at y0; half = eave half-width. Upturned corners when trim/upturn_tip given."""
    ridge_mat = ridge_mat or eave
    corner_mat = corner_mat or eave
    for i in range(half + 1):
        y = y0 + i
        h = half - i
        if h == 0:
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
                # upturned eave corner: a stair whose high side points outward, plus an ornament
                facing = "east" if sx > 0 else "west"
                d.put(px, y, pz, blk(eave + "_stairs", facing=facing, half="bottom"))
                d.put(px, y + 1, pz, upturn_tip)
            else:
                d.put(px, y, pz, corner_mat)


def ring(d, cx, cz, r, y, key, r_in=None):
    """Hollow circle/disk of blocks (Chebyshev-free, true circle)."""
    r_in = r if r_in is None else r_in
    ir = int(r) + 1
    for dx in range(-ir, ir + 1):
        for dz in range(-ir, ir + 1):
            d2 = dx * dx + dz * dz
            if r_in * r_in <= d2 <= r * r + 0.5:
                d.put(cx + dx, y, cz + dz, key)


def box_shell(d, x1, x2, z1, z2, y1, y2, key):
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if x in (x1, x2) or z in (z1, z2):
                    d.put(x, y, z, key)


def frame_rect(d, x1, x2, z1, z2, y, key):
    for x in range(x1, x2 + 1):
        d.put(x, y, z1, key)
        d.put(x, y, z2, key)
    for z in range(z1 + 1, z2):
        d.put(x1, y, z, key)
        d.put(x2, y, z, key)
