"""O'WOW story scenes with stylised clay figures (Blender Cycles, headless).
  worker  : a person at a workbench wearing the head mount, recording their hands at work
  captain : a Captain holding a head mount, explaining the program to three people in a shop

Usage: Blender -b --factory-startup -P owow_figures.py -- <scene> <out.png> [width] [samples]
"""
import bpy, bmesh, sys, math, random
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SCENE = argv[0] if argv else "worker"
OUT = argv[1] if len(argv) > 1 else f"/tmp/{SCENE}.png"
W = int(argv[2]) if len(argv) > 2 else 960
SAMPLES = int(argv[3]) if len(argv) > 3 else 32


def lin(hexs):
    h = hexs.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.render.resolution_x = W; sc.render.resolution_y = int(W * 0.625)
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Filmic"
sc.view_settings.look = "Medium High Contrast" if "Medium High Contrast" in [i.identifier for i in sc.view_settings.bl_rna.properties["look"].enum_items] else sc.view_settings.look
sc.view_settings.exposure = -0.3
world = bpy.data.worlds.new("W"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = lin("#141413")
world.node_tree.nodes["Background"].inputs[1].default_value = 1.0


def mat(name, base, rough=0.6, metal=0.0, coat=0.0, sss=0.0, sheen=0.0, emission=None, estr=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    def s(k, v):
        if k in p.inputs: p.inputs[k].default_value = v
    s("Base Color", lin(base)); s("Roughness", rough); s("Metallic", metal); s("Coat Weight", coat)
    s("Subsurface Weight", sss); s("Sheen Weight", sheen)
    if emission: s("Emission Color", lin(emission)); s("Emission Strength", estr)
    return m


def give(o, m, smooth=True):
    o.data.materials.clear(); o.data.materials.append(m)
    if smooth and hasattr(o.data, "polygons"):
        for f in o.data.polygons: f.use_smooth = True
    return o


def active(): return bpy.context.view_layer.objects.active


SKIN = mat("Clay", "#EDE7DE", rough=0.6, sss=0.05)
INK = mat("Ink", "#222326", rough=0.72, sheen=0.25)
ORANGE = mat("Orange", "#FF5A1F", rough=0.7, sheen=0.4)
PLASTIC = mat("Plastic", "#1D1D1C", rough=0.42)
TITAN = mat("Titanium", "#8F8D88", rough=0.32, metal=0.85)
GLASS = mat("Glass", "#050505", rough=0.05, coat=1.0)
STEEL = mat("Steel", "#A4A39E", rough=0.3, metal=1.0)
WOOD = mat("Bench", "#5A4D40", rough=0.65)
TOP = mat("BenchTop", "#7A6A58", rough=0.55)
SHELF = mat("Shelf", "#3A3A37", rough=0.6)
BOX1 = mat("Box1", "#B9A88E", rough=0.7)
BOX2 = mat("Box2", "#8F8A80", rough=0.7)
SWEEP = mat("Sweep", "#2B2B28", rough=0.6)
GLOW = mat("Glow", "#FF5A1F", rough=0.5, emission="#FF6A30", estr=6.0)
EYE = mat("Eye", "#1A1918", rough=0.25, coat=0.6)
HAIR_D = mat("HairDark", "#231C18", rough=0.5, sheen=0.5)
HAIR_B = mat("HairBrown", "#4A3426", rough=0.5, sheen=0.5)
HAIR_G = mat("HairGrey", "#8C8780", rough=0.5, sheen=0.5)


# ---------------------------------------------------------------- studio sweep + lights
def sweep():
    prof = [(-24 + i * (28 / 40), 0.0) for i in range(41)]
    R = 6.0
    for i in range(1, 33):
        a = i / 32 * (math.pi / 2); prof.append((4 + math.sin(a) * R, (1 - math.cos(a)) * R))
    for i in range(1, 8): prof.append((4 + R, R + i * 3))
    bm = bmesh.new(); rows = [[bm.verts.new((x, y, z)) for (y, z) in prof] for x in (-40, 40)]
    for j in range(len(prof) - 1): bm.faces.new((rows[0][j], rows[1][j], rows[1][j + 1], rows[0][j + 1]))
    me = bpy.data.meshes.new("Sweep"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("Sweep", me); sc.collection.objects.link(o); give(o, SWEEP)


def area(name, loc, energy, size, color="#FFFFFF", target=(0, 0, 1)):
    d = bpy.data.lights.new(name, "AREA"); d.energy = energy; d.size = size; d.color = lin(color)[:3]
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def camera(loc, target, lens, focus=None, fstop=4.0):
    cd = bpy.data.cameras.new("C"); cd.lens = lens
    c = bpy.data.objects.new("C", cd); sc.collection.objects.link(c); c.location = loc
    c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.camera = c
    if focus is not None:
        cd.dof.use_dof = True; cd.dof.focus_distance = (Vector(focus) - Vector(loc)).length; cd.dof.aperture_fstop = fstop


# ---------------------------------------------------------------- figure builder (metaballs)
def meta(name, elems, material, res=0.014, smooth=8):
    mb = bpy.data.metaballs.new(name); mb.resolution = res * 1.6; mb.render_resolution = res; mb.threshold = 0.6
    for e in elems:
        el = mb.elements.new(type="ELLIPSOID" if e[0] == "ell" else "BALL")
        el.co = e[1]; el.radius = e[2]; el.stiffness = 2.0
        if e[0] == "ell": el.size_x, el.size_y, el.size_z = e[3]
    o = bpy.data.objects.new(name, mb); sc.collection.objects.link(o)
    for ob in bpy.context.selected_objects: ob.select_set(False)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.convert(target="MESH")
    o = active(); o.select_set(False)
    if smooth:
        m = o.modifiers.new("S", "CORRECTIVE_SMOOTH"); m.iterations = smooth
    return give(o, material)


def chain(a, b, r, step=0.022):
    a, b = Vector(a), Vector(b); n = max(2, int((b - a).length / step))
    return [("ball", tuple(a.lerp(b, i / n)), r) for i in range(n + 1)]


HAIR_STYLES = {
    # (centre, radii) of the hair cap in head-group space (face toward -Y)
    "short": ((0, 0.01, 0.135), (0.104, 0.118, 0.095)),
    "crop": ((0, 0.018, 0.13), (0.107, 0.128, 0.1)),
    "full": ((0, 0.024, 0.118), (0.112, 0.134, 0.118)),
}


def figure(fid, loc, yaw, shirt, pants, arms, head_pitch=0.0, height=1.0, legs="stand", hair=None, hair_style="crop",
           head_yaw=0.0):
    """arms = (left_elbow, left_wrist, right_elbow, right_wrist) in local space; figure faces -Y."""
    root = bpy.data.objects.new(fid, None); sc.collection.objects.link(root)
    root.location = loc; root.rotation_euler = (0, 0, yaw); root.scale = (height, height, height)
    k = 1 / 0.575  # metaball radius -> visible radius
    sh_l, sh_r = Vector((-0.19, 0, 1.42)), Vector((0.19, 0, 1.42))
    le, lw, re, rw = [Vector(v) for v in arms]
    shirt_e = [("ell", (0, 0, 1.22), 0.5, (0.6, 0.4, 0.78)), ("ell", (0, -0.01, 1.36), 0.42, (0.78, 0.5, 0.5)),
               ("ball", tuple(sh_l), 0.09 * k), ("ball", tuple(sh_r), 0.09 * k)]
    shirt_e += chain(sh_l, le, 0.058 * k) + chain(le, lw, 0.05 * k) + chain(sh_r, re, 0.058 * k) + chain(re, rw, 0.05 * k)
    if legs == "stand":
        kl, kr, al, ar = (-0.1, -0.01, 0.5), (0.1, -0.01, 0.5), (-0.11, 0, 0.08), (0.11, 0, 0.08)
    else:
        kl, kr, al, ar = (-0.1, -0.03, 0.5), (0.12, 0.02, 0.5), (-0.13, -0.04, 0.08), (0.14, 0.06, 0.08)
    pants_e = [("ell", (0, 0, 0.96), 0.42, (0.62, 0.45, 0.4))]
    pants_e += chain((-0.1, 0, 0.92), kl, 0.075 * k) + chain(kl, al, 0.064 * k) + chain((0.1, 0, 0.92), kr, 0.075 * k) + chain(kr, ar, 0.064 * k)
    skin_e = chain((0, 0, 1.47), (0, -0.01, 1.58), 0.052 * k)
    for w, e in ((lw, le), (rw, re)):
        d = (w - e).normalized(); skin_e.append(("ell", tuple(w + d * 0.05), 0.07 * k, (0.7, 0.9, 1.0)))
    shoes = [("ell", (x, -0.05, 0.05), 0.13, (0.6, 1.0, 0.45)) for x in (al[0], ar[0])]
    parts = [meta(fid + "_shirt", shirt_e, shirt), meta(fid + "_pants", pants_e, pants),
             meta(fid + "_skin", skin_e, SKIN), meta(fid + "_shoes", shoes, PLASTIC, smooth=4)]
    hg = bpy.data.objects.new(fid + "_headg", None); sc.collection.objects.link(hg)
    hg.location = (0, -0.01, 1.6); hg.rotation_euler = (head_pitch, 0, head_yaw)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1, location=(0, -0.01, 0.09))
    head = active(); head.scale = (0.1, 0.112, 0.125); bpy.ops.object.transform_apply(scale=True)
    give(head, SKIN); head.parent = hg
    for ex in (-0.034, 0.034):  # simple oval eyes give each figure a facing direction
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1, location=(ex, -0.111, 0.098))
        ey = active(); ey.scale = (0.0085, 0.006, 0.012); bpy.ops.object.transform_apply(scale=True)
        give(ey, EYE); ey.parent = hg
    if hair is not None:
        c, r = HAIR_STYLES[hair_style]
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1, location=c)
        hr = active(); hr.scale = r; bpy.ops.object.transform_apply(scale=True)
        give(hr, hair); hr.parent = hg
    for p_ in parts + [hg]: p_.parent = root
    return root, hg


def beam(apex, tgt, half=(0.3, 0.2)):
    """Soft cone from the phone lens to the work, brightest at the hands, plus viewfinder brackets."""
    hx, hy = half
    foot = [tgt + Vector(v) for v in ((-hx, -hy, 0.002), (hx, -hy, 0.002), (hx, hy, 0.002), (-hx, hy, 0.002))]
    bm = bmesh.new(); av = bm.verts.new(apex); fv = [bm.verts.new(v) for v in foot]
    for i in range(4): bm.faces.new((av, fv[i], fv[(i + 1) % 4]))
    me = bpy.data.meshes.new("Beam"); bm.to_mesh(me); bm.free()
    bo = bpy.data.objects.new("Beam", me); sc.collection.objects.link(bo)
    bmat = bpy.data.materials.new("Beam"); bmat.use_nodes = True; nt = bmat.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = lin("#FF6A30"); em.inputs["Strength"].default_value = 2.0
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.055; mr.inputs["To Max"].default_value = 0.0
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix.inputs["Fac"]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    give(bo, bmat, smooth=False); bo.visible_shadow = False
    # viewfinder corner brackets on the work surface
    L, T = 0.08, 0.008
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = tgt.x + sx * hx, tgt.y + sy * hy
            box((L, T, 0.003), (cx - sx * L / 2, cy, tgt.z + 0.003), GLOW, 0)
            box((T, L, 0.003), (cx, cy - sy * L / 2, tgt.z + 0.003), GLOW, 0)


def headmount(head_group, beam_target=None, half=(0.3, 0.2)):
    """Orange strap + clamp + phone on the head group (local head space, face toward -Y)."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=1, depth=0.035, end_fill_type="NOTHING", location=(0, -0.012, 0.13))
    band = active(); band.scale = (0.106, 0.118, 1); bpy.ops.object.transform_apply(scale=True)
    band.rotation_euler = (math.radians(-10), 0, 0)
    s = band.modifiers.new("S", "SOLIDIFY"); s.thickness = 0.008; s.offset = 1
    give(band, ORANGE).parent = head_group
    bpy.ops.mesh.primitive_torus_add(major_radius=0.116, minor_radius=0.008, location=(0, 0.0, 0.12), rotation=(0, math.radians(90), 0))
    give(active(), ORANGE).parent = head_group
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.135, 0.13))
    clamp = active(); clamp.scale = (0.045, 0.02, 0.035); give(clamp, PLASTIC).parent = head_group
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.158, 0.135))
    ph = active(); ph.scale = (0.15, 0.009, 0.075); ph.rotation_euler = (math.radians(-22), 0, 0)
    b = ph.modifiers.new("B", "BEVEL"); b.width = 0.006; b.segments = 6
    give(ph, TITAN).parent = head_group
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.011, depth=0.006, location=(0.045, -0.166, 0.15), rotation=(math.radians(68), 0, 0))
    lens = active(); give(lens, GLASS).parent = head_group
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.004, location=(-0.05, -0.165, 0.155))
    give(active(), GLOW).parent = head_group  # recording light
    bpy.context.view_layer.update()
    if beam_target is not None:
        beam(lens.matrix_world.translation.copy(), Vector(beam_target), half)


def box(size, loc, m, bevel=0.01, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = active(); o.scale = size; bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new("B", "BEVEL"); b.width = bevel; b.segments = 3
    return give(o, m)


def cyl(r, depth, loc, m, rot=(0, 0, 0), verts=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    return give(active(), m)


def gear(c, r=0.11):
    cyl(r, 0.04, c, STEEL, verts=64)
    cyl(r * 0.4, 0.06, c, mat("Hub", "#3A3A37", 0.4, 0.6))
    gm = bmesh.new()
    for i in range(14):
        a = i / 14 * math.tau
        mtx = Matrix.Translation(Vector(c) + Vector((math.cos(a) * r * 1.1, math.sin(a) * r * 1.1, 0))) @ Matrix.Rotation(a, 4, "Z")
        bmesh.ops.create_cube(gm, size=1.0, matrix=mtx @ Matrix.Diagonal((0.03, 0.025, 0.04, 1)))
    me = bpy.data.meshes.new("T"); gm.to_mesh(me); gm.free()
    t = bpy.data.objects.new("T", me); sc.collection.objects.link(t); give(t, STEEL, smooth=False)


def screwdriver(loc, yaw, handle):
    d = Vector((math.cos(yaw), math.sin(yaw), 0))
    rot = (0, math.radians(90), yaw)
    cyl(0.016, 0.1, Vector(loc), handle, rot=rot, verts=24)
    cyl(0.004, 0.11, Vector(loc) + d * 0.105, STEEL, rot=rot, verts=12)


sweep()

if SCENE in ("worker", "pov"):
    BZ = 0.92
    box((2.1, 0.8, 0.06), (0, -0.62, BZ), TOP, 0.01)
    for x in (-1.0, 1.0):
        for y in (-0.97, -0.28):
            box((0.06, 0.06, 0.9), (x, y, 0.45), WOOD, 0.005)
    tz = BZ + 0.03
    gear((0.02, -0.66, tz + 0.02))
    box((0.04, 0.3, 0.015), (0.36, -0.6, tz + 0.008), ORANGE, 0.005, rot=(0, 0, math.radians(28)))
    screwdriver((-0.42, -0.74, tz + 0.016), math.radians(-18), ORANGE)
    screwdriver((0.55, -0.82, tz + 0.016), math.radians(200), PLASTIC)
    # small parts tray
    box((0.22, 0.14, 0.035), (-0.3, -0.42, tz + 0.018), mat("Tray", "#3B3B38", 0.5), 0.006)
    for i in range(6):
        cyl(0.011, 0.012, (-0.36 + (i % 3) * 0.05, -0.44 + (i // 3) * 0.04, tz + 0.04), TITAN, verts=6)
    box((0.36, 0.22, 0.16), (-0.75, -0.48, tz + 0.08), mat("Toolbox", "#B23A14", 0.5), 0.012)
    box((0.372, 0.232, 0.014), (-0.75, -0.48, tz + 0.135), mat("Lid", "#8E2C0F", 0.5), 0.004)
    # pegboard + tools behind
    box((2.6, 0.03, 1.3), (0, 0.6, 1.6), SHELF, 0.0)
    random.seed(7)
    for i, x in enumerate((-1.05, -0.8, -0.58, 0.5, 0.72, 0.95, 1.12)):
        h = 0.22 + 0.07 * (i % 3)
        box((0.03, 0.012, h), (x, 0.57, 1.75 - h / 2), STEEL, 0.004)
        if i % 2 == 0:
            box((0.05, 0.02, 0.09), (x, 0.565, 1.75 - h - 0.04), ORANGE if i % 4 == 0 else PLASTIC, 0.008)
    worker, head = figure("W", (0, 0.05, 0), 0, INK, mat("Pants", "#1F2022", 0.75),
                          arms=((-0.26, -0.14, 1.16), (-0.14, -0.5, 1.0), (0.26, -0.14, 1.16), (0.16, -0.52, 1.0)),
                          head_pitch=math.radians(-26), hair=HAIR_D, hair_style="short")
    bpy.context.view_layer.update()
    if SCENE == "worker":
        headmount(head, beam_target=(0.01, -0.64, tz + 0.001), half=(0.3, 0.2))
    else:
        # first-person: camera where the phone lens sits; hide the head so we look out from it
        eye = head.matrix_world @ Vector((0.0, -0.17, 0.15))
        for ch in head.children: ch.hide_render = True
        sc.render.resolution_y = int(W * 0.5625)
    area("Key", (-2.6, -3.6, 4.0), 900, 3.5, target=(0, -0.4, 1.1))
    area("Fill", (3.6, -2.8, 1.6), 220, 5, "#F3F1EC", target=(0, -0.3, 1.1))
    area("Rim", (2.2, 3.2, 3.0), 900, 2.5, "#FFD9C4", target=(0, 0, 1.4))
    area("Rim2", (-3.2, 2.8, 2.6), 600, 3, "#E9EEF8", target=(0, 0, 1.3))
    area("Top", (0, -0.6, 3.2), 260, 1.6, "#FFF4EA", target=(0, -0.6, 0.9))
    if SCENE == "worker":
        camera((1.8, -2.65, 1.86), (-0.04, -0.36, 1.27), 40, focus=(0.02, -0.62, 1.0), fstop=3.2)
    else:
        camera(tuple(eye), (0.02, -0.6, tz), 19, focus=(0.02, -0.64, tz + 0.03), fstop=2.8)

elif SCENE == "captain":
    # shop: counter + shelves
    box((1.5, 0.6, 0.95), (1.35, 0.95, 0.475), mat("Counter", "#4A4440", 0.6), 0.015)
    box((1.52, 0.62, 0.04), (1.35, 0.95, 0.97), TOP, 0.01)
    box((0.3, 0.24, 0.16), (1.7, 0.92, 1.07), PLASTIC, 0.02)  # register
    box((0.26, 0.02, 0.12), (1.7, 0.84, 1.2), mat("Screen", "#242422", 0.3), 0.01, rot=(math.radians(-15), 0, 0))
    for z in (0.9, 1.4, 1.9):
        box((2.9, 0.35, 0.03), (0.55, 1.85, z), SHELF, 0.005)
    random.seed(4)
    for z in (0.92, 1.42, 1.92):
        x = -0.85
        while x < 1.9:
            w = random.uniform(0.12, 0.28); h = random.uniform(0.14, 0.3)
            box((w, 0.25, h), (x + w / 2, 1.85, z + h / 2 + 0.015), random.choice((BOX1, BOX2, SHELF, BOX1)), 0.006)
            x += w + random.uniform(0.02, 0.08)
    box((0.06, 0.4, 2.1), (-0.95, 1.85, 1.05), SHELF, 0); box((0.06, 0.4, 2.1), (2.05, 1.85, 1.05), SHELF, 0)

    CAM = Vector((0.3, -4.3, 1.48))
    cap_pos = Vector((-0.62, -0.55, 0))
    # audience in a loose arc on the right, each turned toward the Captain
    tones = [("#C9CCCF", "#2E3033", HAIR_B, "full"), ("#7C8A8E", "#26282A", HAIR_D, "crop"), ("#C8B79E", "#2B2A28", HAIR_G, "crop")]
    spots = [((0.78, -0.95, 0), 1.0), ((1.18, -0.25, 0), 1.05), ((0.5, 0.22, 0), 0.96)]
    look_at = cap_pos + Vector((0.1, -0.1, 0))
    for i, ((x, y, z), hgt) in enumerate(spots):
        shirt, pants, hair, style = tones[i]
        d = (look_at - Vector((x, y, 0))).normalized(); yaw = math.atan2(d.x, -d.y)
        arms = ((-0.22, -0.02, 1.15), (-0.22, -0.06, 0.88), (0.22, -0.02, 1.15), (0.22, -0.06, 0.88))
        if i == 1:  # arms crossed / listening
            arms = ((-0.24, -0.12, 1.2), (0.06, -0.2, 1.24), (0.24, -0.12, 1.2), (-0.06, -0.2, 1.26))
        if i == 2:  # hands in front, curious
            arms = ((-0.22, -0.08, 1.14), (-0.06, -0.24, 1.06), (0.22, -0.08, 1.14), (0.06, -0.24, 1.06))
        figure(f"A{i}", (x, y, z), yaw, mat(f"S{i}", shirt, 0.7, sheen=0.3), mat(f"P{i}", pants, 0.75), arms=arms, height=hgt,
               head_pitch=math.radians(-6), hair=hair, hair_style=style)

    # Captain: orange shirt, holds the head mount out toward the group, other hand open
    d = (Vector((0.6, -0.3, 0)) - cap_pos).normalized(); toward_group = math.atan2(d.x, -d.y)
    dc = (Vector((CAM.x, CAM.y, 0)) - cap_pos).normalized(); toward_cam = math.atan2(dc.x, -dc.y)
    cap_yaw = toward_group * 0.55 + toward_cam * 0.45
    cap, chead = figure("C", tuple(cap_pos), cap_yaw, ORANGE, mat("CPants", "#1F2022", 0.75),
                        arms=((-0.26, -0.16, 1.14), (-0.1, -0.42, 1.24), (0.27, -0.1, 1.16), (0.42, -0.3, 1.2)),
                        head_pitch=math.radians(2), legs="relaxed", hair=HAIR_D, hair_style="crop",
                        head_yaw=math.radians(-22))
    bpy.context.view_layer.update()
    # held head mount: strap ring as worn, tilted toward the viewer, phone on the far rim facing the camera
    wrist = cap.matrix_world @ Vector((-0.1, -0.47, 1.25))
    hz = (Vector((CAM.x, CAM.y, wrist.z)) - wrist).normalized()
    ring_c = wrist + Vector((0, 0, 0.05)) + hz * 0.11
    to_cam = (CAM - ring_c).normalized()
    up = Vector((0, 0, 1))
    axis = (up * 0.86 + to_cam * 0.52).normalized()  # ring normal: tilted so the camera sees an open ellipse
    rot_q = axis.to_track_quat("Z", "Y")
    ring_m = Matrix.Translation(ring_c) @ rot_q.to_matrix().to_4x4()
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=1, depth=0.035, end_fill_type="NOTHING")
    ring = active(); ring.scale = (0.125, 0.138, 1); bpy.ops.object.transform_apply(scale=True)
    s_ = ring.modifiers.new("S", "SOLIDIFY"); s_.thickness = 0.009; give(ring, ORANGE)
    ring.matrix_world = ring_m
    flat_cam = (to_cam - axis * to_cam.dot(axis)).normalized()
    # over-the-head strap: half torus arcing above the band, front-to-back
    bpy.ops.mesh.primitive_torus_add(major_radius=0.14, minor_radius=0.009, major_segments=96, minor_segments=16)
    top = active()
    tb = bmesh.new(); tb.from_mesh(top.data)
    bmesh.ops.delete(tb, geom=[v for v in tb.verts if v.co.y < -0.004], context="VERTS")
    tb.to_mesh(top.data); tb.free(); give(top, ORANGE)
    sd = axis.cross(flat_cam).normalized()
    top.matrix_world = Matrix.Translation(ring_c) @ Matrix((sd, axis, sd.cross(axis))).transposed().to_4x4()
    # phone + clamp on the rim nearest the camera
    rim = ring_c + flat_cam * 0.142
    side = axis.cross(flat_cam).normalized()
    basis = Matrix((side, axis, flat_cam)).transposed().to_4x4()  # x=side, y=up(ring axis), z=out toward camera
    ph_m = Matrix.Translation(rim + flat_cam * 0.036) @ basis
    bpy.ops.mesh.primitive_cube_add(size=1)
    cl = active(); cl.scale = (0.06, 0.05, 0.034); bpy.ops.object.transform_apply(scale=True); give(cl, PLASTIC)
    cl.matrix_world = Matrix.Translation(rim + flat_cam * 0.012) @ basis
    bpy.ops.mesh.primitive_cube_add(size=1)
    ph = active(); ph.scale = (0.2, 0.1, 0.012); bpy.ops.object.transform_apply(scale=True)
    b = ph.modifiers.new("B", "BEVEL"); b.width = 0.007; b.segments = 6; give(ph, TITAN)
    ph.matrix_world = ph_m @ Matrix.Rotation(math.radians(-14), 4, "X")
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.013, depth=0.006)
    ln = active(); give(ln, GLASS)
    pm = ph_m @ Matrix.Rotation(math.radians(-14), 4, "X")
    ln.matrix_world = pm @ Matrix.Translation((0.06, 0.028, 0.011))
    bpy.ops.mesh.primitive_cube_add(size=1)
    bump = active(); bump.scale = (0.062, 0.034, 0.006); bpy.ops.object.transform_apply(scale=True)
    bv = bump.modifiers.new("B", "BEVEL"); bv.width = 0.008; bv.segments = 6; give(bump, mat("Bump", "#2A2A28", 0.3, 0.4))
    bump.matrix_world = pm @ Matrix.Translation((0.06, 0.028, 0.007))
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.011, depth=0.006)
    l2 = active(); give(l2, GLASS); l2.matrix_world = pm @ Matrix.Translation((0.037, 0.028, 0.011))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.005)
    led = active(); give(led, GLOW)
    led.matrix_world = pm @ Matrix.Translation((0.088, 0.028, 0.011))

    area("Key", (-2.4, -4.4, 4.2), 950, 4, target=(0.0, -0.2, 1.1))
    area("Fill", (4.2, -2.4, 1.8), 260, 5, "#F3F1EC", target=(0.1, 0, 1.1))
    area("Rim", (1.6, 3.4, 3.4), 800, 3, "#FFD9C4", target=(0, 0.2, 1.3))
    area("Rim2", (-3.4, 2.6, 2.6), 650, 3, "#E9EEF8", target=(-0.6, 0.0, 1.3))
    area("Spot", (-0.9, -1.4, 3.0), 240, 1.2, "#FFF1E6", target=(-0.8, -0.45, 1.3))
    camera(tuple(CAM), (0.22, -0.3, 1.12), 38, focus=tuple(ring_c), fstop=5.6)

sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("DONE", SCENE)
