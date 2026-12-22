import bpy
sc = bpy.context.scene
vs = sc.view_settings
for vt in ("AgX", "Filmic", "Standard", "Khronos PBR Neutral", "ACES 1.3", "ACES 2.0"):
    try:
        vs.view_transform = vt
        print("VT OK:", vt)
    except Exception as e:
        print("VT FAIL:", vt)
vs.view_transform = "AgX"
for lk in ("None", "AgX - Punchy", "AgX - Greyscale", "AgX - Very High Contrast", "AgX - High Contrast",
           "AgX - Medium High Contrast", "AgX - Base Contrast", "AgX - Medium Low Contrast",
           "AgX - Low Contrast", "AgX - Very Low Contrast"):
    try:
        vs.look = lk
        print("LOOK OK:", lk)
    except Exception as e:
        print("LOOK FAIL:", lk, str(e)[:80])
