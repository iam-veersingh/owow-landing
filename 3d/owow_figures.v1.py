"""O'WOW story scenes with stylised clay figures (Blender Cycles, headless).
  worker  : a person at a workbench wearing the head mount, recording their hands at work
  captain : a Captain holding a head mount, explaining the program to three people in a shop

Usage: Blender -b --factory-startup -P owow_figures.py -- <scene> <out.png> [width] [samples]
"""
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix, Euler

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
sc.view_settings.exposure = -0.35
world = bpy.data.worlds.new("W"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = lin("#161615")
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
INK = mat("Ink", "#2B2C2E", rough=0.7)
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


def camera(loc, target, lens):
    cd = bpy.data.cameras.new("C"); cd.lens = lens
    c = bpy.data.objects.new("C", cd); sc.collection.objects.link(c); c.location = loc
    c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.camera = c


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


def figure(fid, loc, yaw, shirt, pants, arms, head_pitch=0.0, height=1.0, legs="stand"):
    """arms = (left_elbow, left_wrist, right_elbow, right_wrist) in local space; figure faces -Y."""
    root = bpy.data.objects.new(fid, None); sc.collection.objects.link(root)
    root.location = loc; root.rotation_euler = (0, 0, yaw); root.scale = (height, height, height)
    k = 1 / 0.575  # metaball radius -> visible radius
    sh_l, sh_r = Vector((-0.19, 0, 1.42)), Vector((0.19, 0, 1.42))
    le, lw, re, rw = [Vector(v) for v in arms]
    # shirt: torso + sleeves
    shirt_e = [("ell", (0, 0, 1.22), 0.5, (0.6, 0.4, 0.78)), ("ell", (0, -0.01, 1.36), 0.42, (0.78, 0.5, 0.5)),
               ("ball", tuple(sh_l), 0.09 * k), ("ball", tuple(sh_r), 0.09 * k)]
    shirt_e += chain(sh_l, le, 0.058 * k) + chain(le, lw, 0.05 * k) + chain(sh_r, re, 0.058 * k) + chain(re, rw, 0.05 * k)
    # pants: hips + legs
    if legs == "stand":
        kl, kr, al, ar = (-0.1, -0.01, 0.5), (0.1, -0.01, 0.5), (-0.11, 0, 0.08), (0.11, 0, 0.08)
    else:
        kl, kr, al, ar = (-0.1, -0.03, 0.5), (0.12, 0.02, 0.5), (-0.13, -0.04, 0.08), (0.14, 0.06, 0.08)
    pants_e = [("ell", (0, 0, 0.96), 0.42, (0.62, 0.45, 0.4))]
    pants_e += chain((-0.1, 0, 0.92), kl, 0.075 * k) + chain(kl, al, 0.064 * k) + chain((0.1, 0, 0.92), kr, 0.075 * k) + chain(kr, ar, 0.064 * k)
    skin_e = chain((0, 0, 1.47), (0, -0.01, 1.58), 0.055 * k)
    for w, e in ((lw, le), (rw, re)):
        d = (w - e).normalized(); skin_e.append(("ell", tuple(w + d * 0.05), 0.07 * k, (0.7, 0.9, 1.0)))
    shoes = [("ell", (x, -0.05, 0.05), 0.13, (0.6, 1.0, 0.45)) for x in (al[0], ar[0])]
    parts = [meta(fid + "_shirt", shirt_e, shirt), meta(fid + "_pants", pants_e, pants),
             meta(fid + "_skin", skin_e, SKIN), meta(fid + "_shoes", shoes, PLASTIC, smooth=4)]
    # head: smooth ovoid, pitched forward when looking down
    hg = bpy.data.objects.new(fid + "_headg", None); sc.collection.objects.link(hg)
    hg.location = (0, -0.01, 1.6); hg.rotation_euler = (head_pitch, 0, 0)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1, location=(0, -0.01, 0.09))
    head = active(); head.scale = (0.1, 0.112, 0.125); bpy.ops.object.transform_apply(scale=True)
    give(head, SKIN); head.parent = hg
    for p_ in parts + [hg]: p_.parent = root
    return root, hg


def headmount(head_group, beam_target=None):
    """Orange strap + clamp + phone on the head group (local head space, face toward -Y)."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=1, depth=0.035, end_fill_type="NOTHING", location=(0, -0.012, 0.13))
    band = active(); band.scale = (0.106, 0.118, 1); bpy.ops.object.transform_apply(scale=True)
    band.rotation_euler = (math.radians(-10), 0, 0)
    s = band.modifiers.new("S", "SOLIDIFY"); s.thickness = 0.008; s.offset = 1
    give(band, ORANGE).parent = head_group
    bpy.ops.mesh.primitive_torus_add(major_radius=0.112, minor_radius=0.007, location=(0, 0.0, 0.12), rotation=(0, math.radians(90), 0))
    give(active(), ORANGE).parent = head_group
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.135, 0.13))
    clamp = active(); clamp.scale = (0.045, 0.02, 0.035); give(clamp, PLASTIC).parent = head_group
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.158, 0.135))
    ph = active(); ph.scale = (0.15, 0.009, 0.075); ph.rotation_euler = (math.radians(-22), 0, 0)
    b = ph.modifiers.new("B", "BEVEL"); b.width = 0.006; b.segments = 6
    give(ph, TITAN).parent = head_group
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.011, depth=0.006, location=(0.045, -0.166, 0.15), rotation=(math.radians(68), 0, 0))
    lens = active(); give(lens, GLASS).parent = head_group
    bpy.context.view_layer.update()
    if beam_target is not None:
        apex = lens.matrix_world.translation
        tgt = Vector(beam_target)
        foot = [tgt + Vector(v) for v in ((-0.32, -0.2, 0.002), (0.32, -0.2, 0.002), (0.32, 0.18, 0.002), (-0.32, 0.18, 0.002))]
        bm = bmesh.new(); av = bm.verts.new(apex); fv = [bm.verts.new(v) for v in foot]
        for i in range(4): bm.faces.new((av, fv[i], fv[(i + 1) % 4]))
        me = bpy.data.meshes.new("Beam"); bm.to_mesh(me); bm.free()
        beam = bpy.data.objects.new("Beam", me); sc.collection.objects.link(beam)
        bmat = bpy.data.materials.new("Beam"); bmat.use_nodes = True; nt = bmat.node_tree
        for n in list(nt.nodes): nt.nodes.remove(n)
        out = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = lin("#FF6A30"); em.inputs["Strength"].default_value = 2.0
        tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.03; mr.inputs["To Max"].default_value = 0.11
        nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], mix.inputs["Fac"]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        give(beam, bmat, smooth=False); beam.visible_shadow = False


def box(size, loc, m, bevel=0.01, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = active(); o.scale = size; bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new("B", "BEVEL"); b.width = bevel; b.segments = 3
    return give(o, m)


def gear(c, r=0.11):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=0.04, location=c); give(active(), STEEL)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r * 0.4, depth=0.06, location=c); give(active(), mat("Hub", "#3A3A37", 0.4, 0.6))
    gm = bmesh.new()
    for i in range(14):
        a = i / 14 * math.tau
        mtx = Matrix.Translation(Vector(c) + Vector((math.cos(a) * r * 1.1, math.sin(a) * r * 1.1, 0))) @ Matrix.Rotation(a, 4, "Z")
        bmesh.ops.create_cube(gm, size=1.0, matrix=mtx @ Matrix.Diagonal((0.03, 0.025, 0.04, 1)))
    me = bpy.data.meshes.new("T"); gm.to_mesh(me); gm.free()
    t = bpy.data.objects.new("T", me); sc.collection.objects.link(t); give(t, STEEL, smooth=False)


sweep()

if SCENE == "worker":
    # workbench
    box((1.7, 0.75, 0.06), (0, -0.62, 0.92), TOP, 0.01)
    for x in (-0.78, 0.78):
        for y in (-0.95, -0.3):
            box((0.06, 0.06, 0.9), (x, y, 0.45), WOOD, 0.005)
    box((1.6, 0.6, 0.03), (0, -0.62, 0.25), WOOD, 0.005)
    gear((0.02, -0.66, 0.97)); box((0.04, 0.32, 0.015), (0.32, -0.62, 0.96), ORANGE, 0.005, rot=(0, 0, math.radians(30)))
    box((0.36, 0.22, 0.16), (-0.55, -0.55, 1.03), mat("Toolbox", "#B23A14", 0.5), 0.01)
    # pegboard + tools behind
    box((2.4, 0.03, 1.2), (0, 0.55, 1.55), SHELF, 0.0)
    for i, x in enumerate((-0.9, -0.62, -0.36, 0.4, 0.66, 0.92)):
        box((0.035, 0.012, 0.28 + 0.06 * (i % 3)), (x, 0.52, 1.6), STEEL, 0.004)
    worker, head = figure("W", (0, 0.05, 0), 0, INK, mat("Pants", "#1F2022", 0.75),
                          arms=((-0.26, -0.14, 1.16), (-0.14, -0.5, 1.0), (0.26, -0.14, 1.16), (0.16, -0.52, 1.0)),
                          head_pitch=math.radians(-24))
    bpy.context.view_layer.update()
    headmount(head, beam_target=(0.0, -0.62, 0.955))
    area("Key", (-3.2, -4.2, 4.2), 900, 4, target=(0, -0.3, 1.1))
    area("Fill", (4, -2.5, 1.6), 260, 5, "#F3F1EC", target=(0, -0.3, 1.1))
    area("Rim", (2, 3.5, 3.2), 700, 3, "#FFE3D3", target=(0, 0, 1.3))
    area("Rim2", (-3.5, 3.0, 2.6), 600, 3, "#E9EEF8", target=(0, 0, 1.3))
    camera((1.85, -2.95, 1.86), (0.0, -0.32, 1.14), 36)

elif SCENE == "captain":
    # shop: counter + shelves
    box((1.4, 0.55, 0.95), (1.25, 0.9, 0.475), mat("Counter", "#4A4440", 0.6), 0.015)
    box((1.42, 0.57, 0.04), (1.25, 0.9, 0.97), TOP, 0.01)
    for z in (0.9, 1.4, 1.9):
        box((2.6, 0.35, 0.03), (0.5, 1.75, z), SHELF, 0.005)
    import random
    random.seed(4)
    for z in (0.92, 1.42, 1.92):
        x = -0.7
        while x < 1.7:
            w = random.uniform(0.12, 0.28); h = random.uniform(0.14, 0.3)
            box((w, 0.25, h), (x + w / 2, 1.75, z + h / 2 + 0.015), random.choice((BOX1, BOX2, SHELF)), 0.006)
            x += w + random.uniform(0.02, 0.08)
    box((0.06, 0.4, 2.1), (-0.85, 1.75, 1.05), SHELF, 0); box((0.06, 0.4, 2.1), (1.85, 1.75, 1.05), SHELF, 0)
    # Captain: orange shirt, holding a head mount up, other hand gesturing
    cap, chead = figure("C", (-0.75, -0.35, 0), math.radians(58), ORANGE, mat("CPants", "#1F2022", 0.75),
                        arms=((-0.27, -0.2, 1.27), (-0.18, -0.44, 1.44), (0.28, -0.06, 1.18), (0.36, -0.24, 1.12)),
                        head_pitch=math.radians(4), legs="relaxed")
    bpy.context.view_layer.update()
    # head mount held in the Captain's right hand
    hold = cap.matrix_world @ Vector((-0.16, -0.55, 1.6))
    cam_xy = Vector((0.6, -4.3, 0)); dir_c = (cam_xy - Vector((hold.x, hold.y, 0))).normalized()
    yaw_c = math.atan2(dir_c.x, -dir_c.y)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.12, depth=0.035, end_fill_type="NOTHING", location=hold, rotation=(math.radians(90), 0, yaw_c))
    ring = active(); s_ = ring.modifiers.new("S", "SOLIDIFY"); s_.thickness = 0.012; give(ring, ORANGE)
    fwd = Vector((math.sin(yaw_c), -math.cos(yaw_c), 0))
    bpy.ops.mesh.primitive_cube_add(size=1, location=hold + fwd * 0.135)
    ph = active(); ph.scale = (0.16, 0.012, 0.08); ph.rotation_euler = (0, 0, yaw_c)
    b = ph.modifiers.new("B", "BEVEL"); b.width = 0.007; b.segments = 6; give(ph, TITAN)
    bpy.ops.mesh.primitive_cube_add(size=1, location=hold + fwd * 0.12)
    cl = active(); cl.scale = (0.05, 0.03, 0.04); cl.rotation_euler = (0, 0, yaw_c); give(cl, PLASTIC)
    # audience: three shop workers facing the Captain
    tones = [("#C9CCCF", "#2E3033"), ("#7C8A8E", "#26282A"), ("#C8B79E", "#2B2A28")]
    spots = [((0.45, -0.75, 0), math.radians(-72), 1.0), ((0.85, -0.15, 0), math.radians(-62), 1.05), ((0.35, 0.35, 0), math.radians(-52), 0.95)]
    for i, ((x, y, z), yaw, hgt) in enumerate(spots):
        shirt, pants = tones[i]
        arms = ((-0.22, -0.02, 1.15), (-0.22, -0.06, 0.88), (0.22, -0.02, 1.15), (0.22, -0.06, 0.88))
        if i == 1:  # arms crossed / listening
            arms = ((-0.24, -0.12, 1.2), (0.06, -0.2, 1.24), (0.24, -0.12, 1.2), (-0.06, -0.2, 1.26))
        figure(f"A{i}", (x, y, z), yaw, mat(f"S{i}", shirt, 0.7), mat(f"P{i}", pants, 0.75), arms=arms, height=hgt,
               head_pitch=math.radians(-4))
    area("Key", (-2.5, -4.6, 4.4), 950, 4, target=(0.1, 0.0, 1.1))
    area("Fill", (4.2, -2.2, 1.8), 280, 5, "#F3F1EC", target=(0.1, 0, 1.1))
    area("Rim", (1.8, 3.6, 3.4), 700, 3, "#FFE3D3", target=(0, 0.5, 1.3))
    area("Rim2", (-3.4, 2.6, 2.6), 600, 3, "#E9EEF8", target=(0, 0.3, 1.3))
    camera((0.6, -4.3, 1.75), (0.05, -0.15, 1.12), 34)

sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("DONE", SCENE)
