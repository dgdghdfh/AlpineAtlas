import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, r"D:\新建文件夹 (2)\AlpineAtlas-Blender\scripts")
import buildings
d, zh = buildings.make_design(15)
print("H", max(p[1] for p in d.blocks), "ymin", min(p[1] for p in d.blocks))
H = max(p[1] for p in d.blocks)
D = max(33.0, (H + 8.0) / 0.55)
az = math.radians(32.0); el = math.radians(24.0); ty = H*0.5 - 2.0
cam_pos = Vector((D*math.cos(el)*math.sin(az), ty + D*math.sin(el), D*math.cos(el)*math.cos(az)))
target = Vector((0, ty, 0))
from bpy_extras.object_utils import world_to_camera_view
cam_d = bpy.data.cameras.new("C"); cam_d.lens = 42.0; cam_d.sensor_width = 36.0
cam = bpy.data.objects.new("C", cam_d); bpy.context.collection.objects.link(cam)
cam.location = cam_pos; cam.rotation_euler = (target - cam_pos).to_track_quat("-Z", "Y").to_euler()
bpy.context.scene.camera = cam
bpy.context.scene.render.resolution_x = 800; bpy.context.scene.render.resolution_y = 600
bpy.context.view_layer.update()
for y in (0, 6, 8, 10, 14, 16, 18):
    p = world_to_camera_view(bpy.context.scene, cam, Vector((0, y, 0)))
    print("y", y, "ndc", round(p.x,3), round(p.y,3))
for p in ((4,7,4), (-4,7,-4), (0,0,7), (0,0,-8)):
    v = world_to_camera_view(bpy.context.scene, cam, Vector(p))
    print(p, "ndc", round(v.x,3), round(v.y,3))
