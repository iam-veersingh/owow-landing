"""Crop a transparent PNG to its content and save as WebP. Usage: Blender -b -P crop.py -- in.png out.webp"""
import bpy, sys, numpy as np
src, dst = sys.argv[sys.argv.index("--")+1:][:2]
img = bpy.data.images.load(src)
w, h = img.size
px = np.array(img.pixels[:]).reshape(h, w, 4)
ys, xs = np.where(px[:, :, 3] > 0.02)
pad = 24
x0, x1 = max(xs.min()-pad, 0), min(xs.max()+pad, w-1)
y0, y1 = max(ys.min()-pad, 0), min(ys.max()+pad, h-1)
crop = px[y0:y1+1, x0:x1+1].copy()
out = bpy.data.images.new("c", crop.shape[1], crop.shape[0], alpha=True)
out.pixels = crop.ravel()
sc = bpy.context.scene
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
sc.render.image_settings.file_format = "WEBP"; sc.render.image_settings.color_mode = "RGBA"; sc.render.image_settings.quality = 90
out.save_render(dst, scene=sc)
print("CROP", crop.shape[1], crop.shape[0])
