"""O'WOW head-mount illustration (Blender, headless).
Toon-shaded mannequin head wearing an orange elastic strap with a phone mounted
at forehead level, outlined with Freestyle. Transparent background.

Usage: Blender -b --factory-startup -P owow_lineart.py -- <outdir> [view]
  view: front34 (default) | side
"""
import bpy, sys, math, bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp"
VIEW = argv[1] if len(argv) > 1 else "front34"


def lin(hexs):
    h = hexs.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)


INK = "#151514"


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    sc.render.engine = next((e for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE") if e in engines), "CYCLES")
    try:
        sc.eevee.taa_render_samples = 64
    except Exception:
        pass
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = int(argv[2]) if len(argv) > 2 else 1800
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = "ABSOLUTE"
    vl = sc.view_layers[0]
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    fs.crease_angle = math.radians(134)
    while len(fs.linesets):
        fs.linesets.active_index = 0
        bpy.ops.scene.freestyle_lineset_remove() if False else fs.linesets.remove(fs.linesets[0])
    outer = fs.linesets.new("Outer")
    outer.select_by_visibility = True
    outer.visibility = "VISIBLE"
    for k in ("select_silhouette", "select_border", "select_external_contour"):
        setattr(outer, k, True)
    for k in ("select_crease", "select_contour"):
        setattr(outer, k, False)
    so = bpy.data.linestyles.new("OuterStyle")
    so.color = lin(INK)[:3]
    so.thickness = 3.0
    so.caps = "ROUND"
    outer.linestyle = so
    inner = fs.linesets.new("Inner")
    inner.select_by_visibility = True
    inner.visibility = "VISIBLE"
    inner.select_crease = True
    for k in ("select_silhouette", "select_border", "select_external_contour", "select_contour"):
        setattr(inner, k, False)
    si = bpy.data.linestyles.new("InnerStyle")
    si.color = lin(INK)[:3]
    si.thickness = 1.5
    si.caps = "ROUND"
    inner.linestyle = si
    w = bpy.data.worlds.new("W")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.0
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 3.0
    so_ = bpy.data.objects.new("Sun", sun)
    sc.collection.objects.link(so_)
    so_.rotation_euler = (math.radians(50), math.radians(-12), math.radians(-38))
    return sc


MATS = {}


def toon(name, base, shadow, split=0.42):
    """Two-tone cel material: Diffuse -> ShaderToRGB -> constant ramp -> Emission."""
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    em = nt.nodes.new("ShaderNodeEmission")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = lin(shadow)
    ramp.color_ramp.elements[1].position = split
    ramp.color_ramp.elements[1].color = lin(base)
    nt.links.new(dif.outputs[0], s2r.inputs[0])
    nt.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    MATS[name] = m
    return m


def mat(o, m, smooth=True):
    o.data.materials.clear()
    o.data.materials.append(m)
    if smooth and hasattr(o.data, "polygons"):
        for f in o.data.polygons:
            f.use_smooth = True
    return o


def rbox(size, bevel, loc=(0, 0, 0), segs=8, parent=None, m=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new("B", "BEVEL")
    b.width, b.segments, b.limit_method = bevel, segs, "NONE"
    if m:
        mat(o, m)
    if parent:
        o.parent = parent
    return o


def band(radius_x, radius_y, height, thick, z, tilt=0.0, m=None, verts=192):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=1.0, depth=height, end_fill_type="NOTHING", location=(0, 0, z))
    o = bpy.context.active_object
    o.scale = (radius_x, radius_y, 1)
    o.rotation_euler = (tilt, 0, 0)
    bpy.ops.object.transform_apply(scale=True, rotation=True)
    s = o.modifiers.new("S", "SOLIDIFY")
    s.thickness = thick
    s.offset = 1.0
    if m:
        mat(o, m)
    return o


def head():
    """Mannequin head from metaballs (smooth blended forms), converted to mesh."""
    mb = bpy.data.metaballs.new("Head")
    mb.resolution = 0.04
    mb.render_resolution = 0.03
    mb.threshold = 0.6
    def el(t, co, r, size=(1, 1, 1)):
        e = mb.elements.new(type=t)
        e.co, e.radius = co, r
        e.size_x, e.size_y, e.size_z = size
        e.stiffness = 2.0
        return e
    # radii are generous because the 0.6 threshold shrinks each form
    el("ELLIPSOID", (0, 0.05, 0.22), 1.55, (0.88, 0.98, 0.9))     # cranium
    el("ELLIPSOID", (0, -0.25, -0.45), 1.2, (0.62, 0.68, 0.72))  # face / jaw
    el("ELLIPSOID", (0, -0.5, -0.86), 0.6, (0.62, 0.55, 0.45))  # chin
    el("ELLIPSOID", (0, -0.96, -0.2), 0.34, (0.28, 0.45, 0.7))   # nose
    for x in (-0.88, 0.88):
        el("ELLIPSOID", (x * 0.97, 0.12, -0.12), 0.46, (0.28, 0.5, 0.75))  # ears
    el("ELLIPSOID", (0, 0.18, -1.45), 0.95, (0.55, 0.55, 0.9))   # neck
    el("ELLIPSOID", (0, 0.2, -2.0), 0.95, (0.55, 0.55, 0.6))
    o = bpy.data.objects.new("Head", mb)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.convert(target="MESH")
    o = bpy.context.active_object
    # cut the neck flat at the bottom
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, -1.9), plane_no=(0, 0, 1), clear_inner=True)
    bm.to_mesh(o.data); bm.free()
    mat(o, toon("Skin", "#EEEEE9", "#C9C9C3", 0.4))
    dims = o.dimensions
    print("HEAD_DIMS", round(dims.x, 2), round(dims.y, 2), round(dims.z, 2))
    return o


def build():
    sc = reset()
    head()
    orange = toon("Strap", "#FF5A1F", "#C93E0E", 0.38)
    dark = toon("Dark", "#3B3B38", "#262624", 0.4)
    phone_m = toon("Phone", "#AEAEA8", "#83837E", 0.42)
    glass = toon("Glass", "#1B1B1A", "#0F0F0E", 0.4)
    ring_m = toon("Ring", "#E3E3DE", "#B8B8B2", 0.4)

    band(0.9, 1.0, 0.24, 0.045, 0.42, tilt=math.radians(-7), m=orange)
    bpy.ops.mesh.primitive_cylinder_add(vertices=160, radius=1.0, depth=0.18, end_fill_type="NOTHING")
    top = bpy.context.active_object
    top.rotation_euler = (0, math.radians(90), 0)
    top.scale = (1, 0.93, 1.04)
    bpy.ops.object.transform_apply(rotation=True, scale=True)
    bm = bmesh.new(); bm.from_mesh(top.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0.38], context="VERTS")
    bm.to_mesh(top.data); bm.free()
    top.location = (0, 0.02, 0.29)
    top.modifiers.new("S", "SOLIDIFY").thickness = 0.04
    mat(top, orange)
    rbox((0.06, 0.2, 0.3), 0.025, loc=(0.93, 0.05, 0.44), segs=4, m=dark)

    rbox((0.36, 0.08, 0.3), 0.03, loc=(0, -1.02, 0.44), segs=4, m=dark)
    rbox((0.12, 0.2, 0.12), 0.02, loc=(0, -1.14, 0.52), segs=3, m=dark)
    ph = bpy.data.objects.new("Phone", None)
    sc.collection.objects.link(ph)
    ph.location = (0, -1.28, 0.6)
    ph.rotation_euler = (math.radians(-18), 0, 0)
    ph.scale = (0.9, 0.9, 0.9)
    rbox((1.34, 0.085, 0.64), 0.075, segs=10, parent=ph, m=phone_m)
    for x in (-0.48, 0.48):
        rbox((0.16, 0.13, 0.76), 0.03, loc=(x, 0.03, 0), segs=3, parent=ph, m=dark)
    rbox((0.36, 0.035, 0.32), 0.06, loc=(0.38, -0.055, 0.1), segs=6, parent=ph, m=glass)
    for (dx, dz) in ((-0.075, 0.07), (0.075, 0.07), (-0.075, -0.075)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.058, depth=0.03, location=(0.38 + dx, -0.08, 0.1 + dz))
        r = bpy.context.active_object
        r.rotation_euler = (math.radians(90), 0, 0)
        mat(r, ring_m).parent = ph
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.038, depth=0.032, location=(0.38 + dx, -0.085, 0.1 + dz))
        g = bpy.context.active_object
        g.rotation_euler = (math.radians(90), 0, 0)
        mat(g, glass).parent = ph
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.022, location=(0.455, -0.08, 0.025))
    mat(bpy.context.active_object, orange).parent = ph

    if VIEW == "side":
        cam_loc, target = (5.2, -2.6, 1.1), (0, -0.5, -0.05)
    else:
        cam_loc, target = (3.3, -4.9, 1.75), (0.05, -0.45, -0.08)
    c = bpy.data.cameras.new("C")
    c.lens = 62
    co = bpy.data.objects.new("C", c)
    sc.collection.objects.link(co)
    co.location = cam_loc
    co.rotation_euler = (Vector(target) - Vector(cam_loc)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = co
    sc.render.filepath = f"{OUT}/lineart-headmount-{VIEW}.png"
    bpy.ops.render.render(write_still=True)


build()
print("DONE")
