"""Crop a PNG to an explicit box (top-left origin) and save WebP.
Usage: Blender -b -P crop_box.py -- in.png out.webp x0 y0 x1 y1"""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
src, dst = a[0], a[1]
x0, y0, x1, y1 = map(int, a[2:6])
img = bpy.data.images.load(src)
w, h = img.size
px = np.array(img.pixels[:]).reshape(h, w, 4)[::-1]  # flip to top-left origin
crop = px[y0:y1, x0:x1][::-1].copy()                  # flip back for Blender
out = bpy.data.images.new("c", crop.shape[1], crop.shape[0], alpha=True)
out.pixels = crop.ravel()
sc = bpy.context.scene
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
sc.render.image_settings.file_format = "WEBP"; sc.render.image_settings.color_mode = "RGBA"; sc.render.image_settings.quality = 90
out.save_render(dst, scene=sc)
print("CROP", crop.shape[1], crop.shape[0])
