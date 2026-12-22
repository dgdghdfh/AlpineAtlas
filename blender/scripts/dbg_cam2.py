import bpy, math
from mathutils import Vector
cam_d = bpy.data.cameras.new("C"); cam_d.lens = 42.0; cam_d.sensor_width = 36.0
cam = bpy.data.objects.new("C", cam_d); bpy.context.collection.objects.link(cam)
az = math.radians(32.0); el = math.radians(24.0)
A = Vector((-math.cos(el)*math.sin(az), -math.sin(el), -math.cos(el)*math.cos(az)))
cam.rotation_euler = A.to_track_quat("-Z", "Y").to_euler()
bpy.context.view_layer.update()
m = cam.matrix_world.to_3x3()
print("Xaxis", [round(v,3) for v in m.col[0]])
print("Yaxis", [round(v,3) for v in m.col[1]])
print("Zaxis", [round(v,3) for v in m.col[2]])
