"""Encode a PNG frame folder into a web MP4 (H.264) with Blender's built-in FFmpeg.
Usage: Blender -b --factory-startup -P 3d/encode.py -- <frames_dir> <out.mp4> [fps] [quality: HIGH|MEDIUM|LOW]"""
import bpy, os, sys
a = sys.argv[sys.argv.index("--") + 1:]
src, out = a[0], a[1]
fps = int(a[2]) if len(a) > 2 else 24
quality = a[3] if len(a) > 3 else "MEDIUM"
files = sorted(f for f in os.listdir(src) if f.lower().endswith(".png"))
assert files, "no frames"
sc = bpy.context.scene
img = bpy.data.images.load(os.path.join(src, files[0]))
w, h = img.size
sc.render.resolution_x = w - (w % 2); sc.render.resolution_y = h - (h % 2); sc.render.resolution_percentage = 100
sc.render.fps = fps
sc.frame_start = 1; sc.frame_end = len(files)
se = sc.sequence_editor_create()
coll = se.strips if hasattr(se, "strips") else se.sequences
strip = coll.new_image("frames", os.path.join(src, files[0]), 1, 1)
for f in files[1:]:
    strip.elements.append(f)
sc.view_settings.view_transform = "Standard"
try:
    sc.view_settings.look = "None"
except Exception:
    pass
im = sc.render.image_settings
if hasattr(im, "media_type"):
    im.media_type = "VIDEO"
im.file_format = "FFMPEG"
ff = sc.render.ffmpeg
ff.format = "MPEG4"; ff.codec = "H264"
ff.constant_rate_factor = quality
ff.ffmpeg_preset = "BEST"
ff.gopsize = fps
ff.audio_codec = "NONE"
sc.render.filepath = out
bpy.ops.render.render(animation=True)
print("ENCODED", out, len(files), "frames", w, "x", h)
