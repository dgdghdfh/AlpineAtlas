"""
scene.py - Blender render pipeline for the 24 redesigned AlpineAtlas structures.

Usage (headless):
  blender -b --factory-startup --python scripts/scene.py -- [--only 0,1,2] [--samples 64]
                                                          [--res 1200x900] [--no-title] [--no-render]
Outputs:
  renders/<NN>_<key>.png
  blueprints/<NN>_<key>.json   (block lists for the later Java plugin integration)
"""
import bpy
import math
import os
import sys
import random
import time
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import voxlib
import buildings
from voxlib import Design, build_mesh

RENDERS = os.path.join(ROOT, "renders")
BLUEPRINTS = os.path.join(ROOT, "blueprints")
os.makedirs(RENDERS, exist_ok=True)
os.makedirs(BLUEPRINTS, exist_ok=True)

TILE = 8  # tile spans -TILE .. TILE-1 (16x16)

FAMILY_LABEL = {"alpine": "ALPINE", "xianxia": "XIANXIA", "gothic": "GOTHIC", "pureland": "PURELAND"}


# --------------------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------------------
def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    opts = {"only": None, "samples": 72, "res": "1280x960", "title": True, "render": True,
            "out": RENDERS}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--only":
            opts["only"] = [int(x) for x in argv[i + 1].split(",") if x.strip() != ""]
            i += 2
        elif a == "--samples":
            opts["samples"] = int(argv[i + 1]); i += 2
        elif a == "--res":
            opts["res"] = argv[i + 1]; i += 2
        elif a == "--no-title":
            opts["title"] = False; i += 1
        elif a == "--no-render":
            opts["render"] = False; i += 1
        elif a == "--out":
            opts["out"] = argv[i + 1]; i += 2
        else:
            i += 1
    return opts


# --------------------------------------------------------------------------------------
# scene setup
# --------------------------------------------------------------------------------------
def reset_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.curves, bpy.data.lights, bpy.data.cameras):
        for blk in list(coll):
            if blk.users == 0:
                coll.remove(blk)
    bpy.context.view_layer.update()


def setup_render(samples, res):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.04
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 8
    # GPU (OptiX / CUDA) with CPU fallback
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        chosen = None
        for dt in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = dt
                prefs.get_devices()
                if any(d.type == dt for d in prefs.devices):
                    chosen = dt
                    break
            except Exception:
                continue
        if chosen:
            prefs.compute_device_type = chosen
            prefs.get_devices()
            for d in prefs.devices:
                d.use = (d.type == chosen)
            sc.cycles.device = "GPU"
        else:
            sc.cycles.device = "CPU"
    except Exception as exc:
        print("GPU setup failed, using CPU:", exc)
        sc.cycles.device = "CPU"
    w, h = [int(x) for x in res.lower().split("x")]
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "8"
    sc.render.image_settings.compression = 25
    sc.render.film_transparent = False
    sc.render.use_file_extension = True
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Punchy"
    except Exception:
        try:
            sc.view_settings.view_transform = "AgX"
            sc.view_settings.look = "AgX - Base Contrast"
        except Exception:
            pass
    sc.view_settings.exposure = 0.20
    sc.view_settings.gamma = 1.0


def setup_world():
    sc = bpy.context.scene
    world = bpy.data.worlds.get("AlpineSky")
    if world is None:
        world = bpy.data.worlds.new("AlpineSky")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    try:
        sky.sky_type = "MULTIPLE_SCATTERING"
    except Exception:
        try:
            sky.sky_type = "SINGLE_SCATTERING"
        except Exception:
            pass
    if hasattr(sky, "sun_disc"):
        sky.sun_disc = False
    for attr, val in (("sun_elevation", math.radians(34)), ("sun_rotation", math.radians(200)),
                      ("altitude", 800.0), ("air_density", 1.0), ("dust_density", 0.55),
                      ("ozone_density", 1.0)):
        if hasattr(sky, attr):
            try:
                setattr(sky, attr, val)
            except Exception:
                pass
    bg.inputs["Strength"].default_value = 0.85
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_sun():
    light_data = bpy.data.lights.new("Sun", "SUN")
    light_data.energy = 5.6
    light_data.color = (1.0, 0.92, 0.80)
    light_data.angle = math.radians(2.2)
    obj = bpy.data.objects.new("Sun", light_data)
    bpy.context.collection.objects.link(obj)
    d = Vector((0.50, -0.72, -0.48)).normalized()
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return obj


def add_ground_plane():
    mesh = bpy.data.meshes.new("Ground")
    s = 400.0
    mesh.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    mesh.update()
    obj = bpy.data.objects.new("Ground", mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = (0, 0, -8.0)
    mat = bpy.data.materials.get("lawn_plane")
    if mat is None:
        mat = bpy.data.materials.new("lawn_plane")
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (0.105, 0.150, 0.075, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.95
    mesh.materials.append(mat)
    return obj


# --------------------------------------------------------------------------------------
# diorama tile + decoration
# --------------------------------------------------------------------------------------
FLOWER_CHOICES = ["poppy", "dandelion", "cornflower", "allium", "oxeye_daisy", "red_tulip",
                  "pink_tulip", "white_tulip", "azure_bluet", "lily_of_the_valley",
                  "pink_petals", "short_grass", "fern"]


def voxel_tree(d, x, z, family, rnd, base=1):
    if family == "alpine":
        wood, leaves, h, style = "spruce_log", "spruce_leaves", rnd.choice([6, 7, 8]), "spruce"
    elif family == "xianxia":
        wood, leaves, h, style = "cherry_log", "cherry_leaves", rnd.choice([4, 5]), "cherry"
    elif family == "gothic":
        wood, leaves, h, style = "dark_oak_log", "dark_oak_leaves", rnd.choice([5, 6]), "dark"
    else:
        wood, leaves, h, style = "cherry_log", "cherry_leaves", rnd.choice([4, 5]), "cherry"
    for y in range(base, base + h):
        d.put(x, y, z, wood)

    def leaf(dx, y, dz):
        d.put(x + dx, base + y, z + dz, leaves)

    if style == "spruce":
        for y, r in ((h - 3, 2), (h - 2, 2), (h - 1, 1), (h, 1)):
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    if r == 2 and abs(dx) == 2 and abs(dz) == 2:
                        continue
                    if abs(dx) + abs(dz) > r + 1:
                        continue
                    if y == h - 1 and abs(dx) + abs(dz) > 1:
                        continue
                    leaf(dx, y, dz)
        d.put(x, base + h + 1, z, leaves)
    elif style == "cherry":
        for y, r in ((h - 1, 2), (h, 2), (h + 1, 1)):
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    if r == 2 and abs(dx) == 2 and abs(dz) == 2:
                        continue
                    if r == 2 and (dx == 0 and dz == 0):
                        continue
                    leaf(dx, y, dz)
        d.put(x, base + h, z, wood)
    else:
        for y, r in ((h - 2, 2), (h - 1, 2), (h, 1)):
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    if r == 2 and abs(dx) == 2 and abs(dz) == 2:
                        continue
                    if r == 1 and abs(dx) + abs(dz) == 2:
                        continue
                    leaf(dx, y, dz)
        d.put(x, base + h + 1, z, leaves)


TILE_BASE = -8
FOUNDATION = {"alpine": "stone_bricks", "xianxia": "polished_andesite",
              "gothic": "cobblestone", "pureland": "stone_bricks"}


def noise_at(x, z, seed):
    h = ((x * 73856093) ^ (z * 19349663) ^ (seed * 83492791)) & 0xffff
    return h / 65535.0


def rise_raw(z, z_last, rz):
    """Height above the building floor: rises behind (north), falls along the entrance side."""
    if z > z_last:
        return -min(z - z_last, 5)
    return min(3, int(round((z_last - z) * 0.45)))


def floor_for(z_last, rz):
    lo, hi = -rz, rz
    high = max(rise_raw(z, z_last, rz) for z in range(lo, hi + 1))
    return max(rise_raw(0, z_last, rz), high - 2)


def ground_at(x, z, z_last, kind, near, seed, floor=None):
    """Showcase slope relative to the building base (floor): 1 step down per corridor cell."""
    if kind == 23:  # ruined bridge carries its own river bed
        return 0
    if floor is None:
        floor = floor_for(z_last, 7)
    if z > z_last:
        g = floor - min(z - z_last, 5)
    else:
        g = floor - 1 + rise_raw(z, z_last, 7)
    if x >= 5:
        g += 1
    elif x <= -6:
        g -= 1
    if (x, z) not in near and not (abs(x) <= 3 and z > z_last - 1):
        n = noise_at(x, z, seed)
        if n < 0.10:
            g += 1
        elif n > 0.90:
            g -= 1
    return g


def prepare_site(design, z_last, kind, rx, rz, family, seed):
    """Re-seat entrance stairs on the terrain (like the plugin) and return placement data."""
    blocked = set((x, z) for (x, _y, z) in design.blocks)
    near = set()
    for (bx, bz) in blocked:
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                near.add((bx + dx, bz + dz))
    floor = 0 if kind == 23 else floor_for(z_last, rz)

    def g(x, z):
        return ground_at(x, z, z_last, kind, near, seed, floor=floor)
    cols = {}
    for (x, y, z), key in design.blocks.items():
        cols.setdefault((x, z), []).append((y, key))
    steps = set((x, z) for x, z in getattr(design, "steps", []))
    step_stair = {}
    for (x, z) in steps:
        for y, key in cols.get((x, z), []):
            if y <= 0 and key.split("[")[0].endswith("_stairs"):
                step_stair[(x, z)] = (y, key)
                break
    static = {}
    for (x, z), lst in cols.items():
        st = step_stair.get((x, z))
        static[(x, z)] = [(y, k) for (y, k) in lst if not (st and y == st[0] and k == st[1])]
    placed = Design(design.name, design.family, rx, rz)
    for (x, y, z), key in design.blocks.items():
        st = step_stair.get((x, z))
        if st and y == st[0] and key == st[1]:
            continue
        placed.put(x, floor + y, z, key)
    for (x, z), (y, key) in step_stair.items():
        placed.put(x, g(x, z), z, key)
    return {"g": g, "floor": floor, "placed": placed, "blocked": blocked,
            "near": near, "static": static, "step_stair": step_stair}


def make_tile(i, info, design=None, site=None):
    kind, key, zh, family, rx, rz, fn = info
    if design is None:
        design, _ = buildings.make_design(i)
    if site is None:
        steps = getattr(design, "steps", [])
        z_last = (min(sz for (_sx, sz) in steps) - 1) if steps else 0
        site = prepare_site(design, z_last, kind, rx, rz, family, 20261221 + i * 97)
    g = site["g"]
    floor = site["floor"]
    placed = site["placed"]
    blocked, near = site["blocked"], site["near"]
    static, step_stair = site["static"], site["step_stair"]
    t = Design("tile")
    rnd = random.Random(20261221 + i * 97)
    foundation = FOUNDATION.get(family, "stone_bricks")

    for x in range(-TILE, TILE):
        for z in range(-TILE, TILE):
            gy = g(x, z)
            top = gy
            foundation_from = None
            st = step_stair.get((x, z))
            stat = static.get((x, z))
            if st is not None:
                top = gy - 1  # the stair replaces the surface block
            elif stat:
                ys = [y for (y, _k) in stat]
                min_s, max_s = min(ys), max(ys)
                if min_s <= 0:
                    if max_s >= 0:
                        top = min(top, floor + max_s)  # terrain above the roof line is carved away
                    if gy + 1 < floor + min_s:
                        foundation_from = gy + 1
                        top = floor + min_s - 1  # plinth carried down to the slope
            for y in range(TILE_BASE, top + 1):
                if foundation_from is not None and y >= foundation_from:
                    blk = foundation
                elif y == gy and top == gy:
                    if family in ("xianxia", "pureland") and noise_at(x, z, i * 31) < 0.2:
                        blk = "moss_block"
                    else:
                        blk = "grass_block"
                elif y >= top - 2:
                    blk = "dirt"
                else:
                    blk = "stone"
                t.put(x, y, z, blk)

    placed_columns = set((x, z) for (x, _y, z) in placed.blocks) | set((x, z) for (x, _y, z) in design.blocks)
    corridor = set()
    for (sx, sz) in step_stair:
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                corridor.add((sx + dx, sz + dz))

    # corner trees only where they keep clear of the building footprint
    corners = [(-6, -6), (-6, 6), (6, -6)]
    corners = [c for c in corners if c not in near]
    for cx, cz in rnd.sample(corners, min(2, len(corners))):
        voxel_tree(t, cx, cz, family, rnd, base=g(cx, cz) + 1)

    # boulders
    for _ in range(2):
        bx = rnd.choice([-6, 6, -7, 7])
        bz = rnd.randrange(-3, 5)
        if (bx, bz) in near or (bx, bz) in corridor or (bx, bz) in placed_columns:
            continue
        t.put(bx, g(bx, bz) + 1, bz, "mossy_cobblestone")
        if rnd.random() < 0.5:
            t.put(bx, g(bx, bz) + 2, bz, "mossy_cobblestone")

    # flowers and grass along the terraced sides / front corners
    for x in (-6, 6, -7, 7):
        for z in range(-4, 6):
            if (x, z) in near or (x, z) in corridor or (x, z) in placed_columns:
                continue
            if t.get(x, g(x, z) + 1, z) is not None:
                continue
            r = rnd.random()
            if r < 0.30:
                t.put(x, g(x, z) + 1, z, rnd.choice(FLOWER_CHOICES))
            elif r < 0.55:
                t.put(x, g(x, z) + 1, z, "short_grass")
    for x in (-3, 3, -2, 2):
        for z in (5, 6):
            if (x, z) in near or (x, z) in corridor or (x, z) in placed_columns:
                continue
            if t.get(x, g(x, z) + 1, z) is None and rnd.random() < 0.5:
                t.put(x, g(x, z) + 1, z,
                      "pink_petals" if family in ("xianxia", "pureland") else rnd.choice(FLOWER_CHOICES))
    return t


# --------------------------------------------------------------------------------------
# camera + overlay title
# --------------------------------------------------------------------------------------
def overlay_material(name, color, strength=1.0, alpha=None):
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    if alpha is None:
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*color, 1.0)
        em.inputs["Strength"].default_value = strength
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    else:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = 1.0
        bsdf.inputs["Alpha"].default_value = alpha
        try:
            bsdf.inputs["Specular IOR Level"].default_value = 0.0
        except Exception:
            pass
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def load_title_font():
    for path in (r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\msyh.ttc",
                 r"C:\Windows\Fonts\simhei.ttf", r"C:\Windows\Fonts\arial.ttf"):
        if os.path.exists(path):
            try:
                return bpy.data.fonts.load(path)
            except Exception:
                continue
    return None


def cam_plane(cam, name, x0, y0, x1, y1, z, mat):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = cam
    mesh.materials.append(mat)
    obj.visible_shadow = False
    return obj


def add_title(cam, index, zh, family, count):
    font = load_title_font()
    white = overlay_material("overlay_white", (1.0, 0.98, 0.94), strength=2.2)
    dim = overlay_material("overlay_dim", (0.86, 0.90, 0.84), strength=1.3)
    plate = overlay_material("overlay_plate", (0.02, 0.025, 0.03), alpha=0.50)

    def text(body, x, y, size, mat, align="LEFT"):
        cu = bpy.data.curves.new("txt", "FONT")
        cu.body = body
        if font is not None:
            cu.font = font
        cu.size = size
        cu.align_x = align
        cu.align_y = "BOTTOM_BASELINE"
        cu.materials.append(mat)
        ob = bpy.data.objects.new("txt", cu)
        bpy.context.collection.objects.link(ob)
        ob.parent = cam
        ob.location = (x, y, -2.0)
        ob.visible_shadow = False
        return ob

    # bottom-left main title
    t1 = text(f"{index:02d}  {zh}", -0.655, -0.505, 0.064, white)
    bpy.context.view_layer.update()
    w = max(0.08, t1.dimensions.x)
    cam_plane(cam, "plate1", -0.675, -0.535, -0.655 + w + 0.020, -0.455, -2.01, plate)
    # top-left small tag
    t2 = text(f"ALPINEATLAS  /  {FAMILY_LABEL.get(family, family)}  /  {count} BLOCKS", -0.670, 0.560, 0.027, dim)
    bpy.context.view_layer.update()
    w2 = max(0.08, t2.dimensions.x)
    cam_plane(cam, "plate2", -0.682, 0.545, -0.670 + w2 + 0.016, 0.605, -2.01, plate)
    return t1, t2


def setup_camera(index, zh, family, design, with_title, max_y=None):
    sc = bpy.context.scene
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 42.0
    cam_data.sensor_width = 36.0
    cam = bpy.data.objects.new("Cam", cam_data)
    bpy.context.collection.objects.link(cam)
    sc.camera = cam
    ys = [p[1] for p in design.blocks] or [0]
    H = max(ys) if max_y is None else max_y
    D = max(33.0, (H + 8.0) / 0.55)
    az = math.radians(32.0)
    el = math.radians(24.0)
    ty = H * 0.50 - 2.0
    # Blender is Z-up: MC (x, y, z) -> Blender (x, z, y)
    target = Vector((0.0, 0.0, ty))
    cam.location = Vector((D * math.cos(el) * math.sin(az), D * math.cos(el) * math.cos(az),
                           ty + D * math.sin(el)))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    if with_title:
        add_title(cam, index, zh, family, len(design.blocks))
    return cam


# --------------------------------------------------------------------------------------
# main per-design render
# --------------------------------------------------------------------------------------
def render_design(index, opts):
    info = buildings.DESIGNS[index]
    kind, key, zh, family, rx, rz, fn = info
    t0 = time.time()
    reset_scene()
    design, _ = buildings.make_design(index)
    name = f"{index:02d}_{key}"
    steps = getattr(design, "steps", [])
    z_last = (min(sz for (_sx, sz) in steps) - 1) if steps else 0
    site = prepare_site(design, z_last, kind, rx, rz, family, 20261221 + index * 97)
    placed = site["placed"]
    tile = make_tile(index, info, design, site)
    H = max([p[1] for p in placed.blocks] + [p[1] for p in tile.blocks] + [0])

    build_mesh(tile, "tile")
    build_mesh(placed, name)

    setup_world()
    add_sun()
    add_ground_plane()
    setup_camera(index, zh, family, placed, opts["title"], max_y=H)

    if opts.get("blueprint", True):
        voxlib.export_blueprint(design, os.path.join(BLUEPRINTS, name + ".json"))

    out_dir = opts["out"]
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, name + ".png")
    if opts["render"]:
        bpy.context.scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
    print(f"[render] {name} {zh}: H={max(p[1] for p in design.blocks)} blocks={len(design.blocks)} "
          f"time={time.time() - t0:.1f}s -> {path}")
    return path


def main():
    opts = parse_args()
    setup_render(opts["samples"], opts["res"])
    n = len(buildings.DESIGNS)
    indices = opts["only"] if opts["only"] is not None else list(range(n))
    for i in indices:
        render_design(i, opts)
    print("[scene] done:", indices)


if __name__ == "__main__":
    main()
