"""Crop a plain plank strip out of the Poly Haven shelf atlas into tileable bench-top maps (3d/tex/benchwood)."""
import bpy, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "vendor", "polyhaven", "wooden_display_shelves_01", "textures")
OUT = os.path.join(HERE, "tex", "benchwood"); os.makedirs(OUT, exist_ok=True)
for key, cs in (("diff", "sRGB"), ("nor_gl", "Non-Color"), ("arm", "Non-Color")):
    f = [x for x in os.listdir(SRC) if key in x][0]
    im = bpy.data.images.load(os.path.join(SRC, f)); im.colorspace_settings.name = cs
    w, h = im.size
    px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
    # top-origin box: x 0.005..0.93, y 0.80..0.975 -> numpy rows are bottom-up
    x0, x1 = int(0.005 * w), int(0.93 * w); y0, y1 = int((1 - 0.975) * h), int((1 - 0.80) * h)
    crop = px[y0:y1, x0:x1].copy()
    out = bpy.data.images.new("c", crop.shape[1], crop.shape[0], alpha=True, float_buffer=False)
    out.colorspace_settings.name = cs
    out.pixels = crop.ravel()
    out.filepath_raw = os.path.join(OUT, f"benchwood_{key}.png"); out.file_format = "PNG"; out.save()
    print("WOOD", key, crop.shape)
