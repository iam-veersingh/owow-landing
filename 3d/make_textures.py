"""Recolor the MakeHuman female casual top (remove the logo, plain colored shirt, dark trims).
Usage: Blender -b -P 3d/make_textures.py
Writes 3d/tex/top_<name>_diffuse.png for each color in COLORS."""
import bpy, os, numpy as np, colorsys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "vendor", "makehuman", "data", "clothes", "female_casualsuit01", "female_casualsuit01_diffuse.png")
OUT = os.path.join(HERE, "tex"); os.makedirs(OUT, exist_ok=True)
COLORS = {"orange": (0.93, 0.36, 0.13), "sage": (0.55, 0.62, 0.52), "white": (0.86, 0.86, 0.84), "rust": (0.55, 0.24, 0.16)}

img = bpy.data.images.load(SRC)
w, h = img.size
px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)   # bottom-up rows
rgb = px[..., :3]
H = np.zeros((h, w)); S = np.zeros((h, w)); V = rgb.max(axis=2)
mx = rgb.max(axis=2); mn = rgb.min(axis=2); S = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
# hue (degrees)
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
d = np.maximum(mx - mn, 1e-6)
Hh = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
lum = 0.2126 * r + 0.7152 * g + 0.0722 * b

yy, xx = np.mgrid[0:h, 0:w]
fy = 1 - yy / h            # 0 = top of image
fx = xx / w
shirt_zone = (fy < 0.43) | ((fx > 0.745) & (fy > 0.57) & (fy < 0.98))     # shirt panels + sleeve pieces
blue = shirt_zone & (Hh > 195) & (Hh < 245) & (S > 0.35)
orange = shirt_zone & (Hh > 12) & (Hh < 45) & (S > 0.45)

# patch the logo on the front panel with plain fabric from the back panel (same height)
L0, L1, T0, T1 = 0.70, 0.93, 0.16, 0.34        # logo box (fractions, top-origin)
x0, x1 = int(L0 * w), int(L1 * w); y0, y1 = int((1 - T1) * h), int((1 - T0) * h)
dx = int(0.49 * w)
src = px[y0:y1, x0 - dx:x1 - dx].copy()
px[y0:y1, x0:x1] = src
rgb = px[..., :3]
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
mx = rgb.max(axis=2); mn = rgb.min(axis=2); S = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
d = np.maximum(mx - mn, 1e-6)
Hh = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
blue = shirt_zone & (Hh > 195) & (Hh < 245) & (S > 0.3)
orange = shirt_zone & (Hh > 12) & (Hh < 45) & (S > 0.45)
ref = np.median(lum[blue]) if blue.any() else 0.2

for name, col in COLORS.items():
    out = px.copy()
    k = np.clip(lum / ref, 0.55, 1.6)[..., None]
    fabric = np.array(col, dtype=np.float32)[None, None, :] * k
    out[..., :3] = np.where(blue[..., None], fabric, out[..., :3])
    trim = np.array((0.09, 0.09, 0.085), dtype=np.float32)[None, None, :] * np.clip(lum / max(np.median(lum[orange]) if orange.any() else 0.4, 1e-3), 0.6, 1.4)[..., None]
    out[..., :3] = np.where(orange[..., None], trim, out[..., :3])
    im = bpy.data.images.new("t_" + name, w, h, alpha=True)
    im.pixels = out.ravel()
    im.filepath_raw = os.path.join(OUT, f"top_{name}_diffuse.png"); im.file_format = "PNG"
    im.save()
    print("TEX", name)
