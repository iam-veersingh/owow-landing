"""O'WOW head-mount product render (Blender Cycles, headless).
Faceless display bust wearing an orange elastic head strap with a phone clamped at
forehead level; a translucent field-of-view beam falls on a small work tile.

Usage: Blender -b --factory-startup -P owow_bust.py -- <out.png> [size] [samples] [view]
"""
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/bust.png"
SIZE = int(argv[1]) if len(argv) > 1 else 900
SAMPLES = int(argv[2]) if len(argv) > 2 else 48
VIEW = argv[3] if len(argv) > 3 else "hero"


def lin(hexs):
    h = hexs.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)


# ---------------------------------------------------------------- scene
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
except Exception:
    pass
sc.cycles.max_bounces = 6
sc.render.film_transparent = False
sc.render.resolution_x = SIZE; sc.render.resolution_y = int(SIZE * 1.25)
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
vts = [i.identifier for i in bpy.types.ColorManagedViewSettings.bl_rna.properties["view_transform"].enum_items]
sc.view_settings.view_transform = "Khronos PBR Neutral" if "Khronos PBR Neutral" in vts else ("AgX" if "AgX" in vts else "Filmic")
sc.view_settings.exposure = -0.35
world = bpy.data.worlds.new("W"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = lin("#161615")
world.node_tree.nodes["Background"].inputs[1].default_value = 1.0


def principled(name, base, rough=0.5, metal=0.0, coat=0.0, sss=0.0, sheen=0.0, emission=None, estr=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    def s(k, v):
        if k in p.inputs: p.inputs[k].default_value = v
    s("Base Color", lin(base)); s("Roughness", rough); s("Metallic", metal); s("Coat Weight", coat)
    s("Subsurface Weight", sss); s("Sheen Weight", sheen); s("Alpha", alpha)
    if sss: s("Subsurface Radius", (0.3, 0.2, 0.15))
    if emission: s("Emission Color", lin(emission)); s("Emission Strength", estr)
    return m


def assign(o, m, smooth=True):
    o.data.materials.clear(); o.data.materials.append(m)
    if smooth and hasattr(o.data, "polygons"):
        for f in o.data.polygons: f.use_smooth = True
    return o


def active():
    return bpy.context.view_layer.objects.active


# ---------------------------------------------------------------- materials
CLAY = principled("Clay", "#F1F0EC", rough=0.62, sss=0.06)
STRAP = principled("Strap", "#FF5A1F", rough=0.82, sheen=0.6)
nt = STRAP.node_tree; p = nt.nodes["Principled BSDF"]
wave = nt.nodes.new("ShaderNodeTexWave"); wave.inputs["Scale"].default_value = 140; wave.inputs["Distortion"].default_value = 1.5
bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.12
nt.links.new(wave.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
BIND = principled("Binding", "#B8400F", rough=0.7)
PLASTIC = principled("Plastic", "#1D1D1C", rough=0.42)
RUBBER = principled("Rubber", "#2A2A28", rough=0.8)
TITAN = principled("Titanium", "#8F8D88", rough=0.32, metal=0.85)
GLASS = principled("LensGlass", "#050505", rough=0.05, coat=1.0)
RING = principled("LensRing", "#C9C8C3", rough=0.2, metal=1.0)
STEEL = principled("Steel", "#A4A39E", rough=0.28, metal=1.0)
TILE = principled("Tile", "#E4E3DE", rough=0.7)
ACCENT = principled("AccentPart", "#FF5A1F", rough=0.45)
BEAM = bpy.data.materials.new("Beam"); BEAM.use_nodes = True
bn = BEAM.node_tree
for n in list(bn.nodes): bn.nodes.remove(n)
o_ = bn.nodes.new("ShaderNodeOutputMaterial"); mix = bn.nodes.new("ShaderNodeMixShader")
tr = bn.nodes.new("ShaderNodeBsdfTransparent"); em = bn.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = lin("#FF6A30"); em.inputs["Strength"].default_value = 2.2
lw = bn.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
mr = bn.nodes.new("ShaderNodeMath"); mr.operation = "MULTIPLY"; mr.inputs[1].default_value = 0.16
bn.links.new(lw.outputs["Facing"], mr.inputs[0])
inv = bn.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 0.34
bn.links.new(mr.outputs[0], inv.inputs[1])
tc = bn.nodes.new("ShaderNodeTexCoord"); sep = bn.nodes.new("ShaderNodeSeparateXYZ")
bn.links.new(tc.outputs["Generated"], sep.inputs[0])
ramp = bn.nodes.new("ShaderNodeMapRange"); ramp.inputs["To Min"].default_value = 0.18; ramp.inputs["To Max"].default_value = 1.0
bn.links.new(sep.outputs["Z"], ramp.inputs["Value"])
fall = bn.nodes.new("ShaderNodeMath"); fall.operation = "MULTIPLY"
bn.links.new(inv.outputs[0], fall.inputs[0]); bn.links.new(ramp.outputs["Result"], fall.inputs[1])
bn.links.new(fall.outputs[0], mix.inputs["Fac"])
bn.links.new(tr.outputs[0], mix.inputs[1]); bn.links.new(em.outputs[0], mix.inputs[2])
bn.links.new(mix.outputs[0], o_.inputs["Surface"])
BEAM.blend_method = "BLEND" if hasattr(BEAM, "blend_method") else None

# ---------------------------------------------------------------- bust (metaballs -> smooth mesh)
mb = bpy.data.metaballs.new("Bust"); mb.resolution = 0.05; mb.render_resolution = 0.035; mb.threshold = 0.6
def el(t, co, r, size=(1, 1, 1), rot=None, stiff=2.0):
    e = mb.elements.new(type=t); e.co = co; e.radius = r; e.stiffness = stiff
    e.size_x, e.size_y, e.size_z = size
    if rot: e.rotation = rot
    return e
el("ELLIPSOID", (0, 0.04, 0.32), 1.55, (0.84, 0.96, 0.93))     # cranium
el("ELLIPSOID", (0, -0.2, -0.42), 1.35, (0.62, 0.66, 0.74))    # face / jaw
el("ELLIPSOID", (0, -0.6, 0.02), 0.72, (0.56, 0.34, 0.28))     # brow
el("ELLIPSOID", (0, -0.97, -0.2), 0.36, (0.22, 0.42, 0.6), stiff=1.6)  # nose
el("ELLIPSOID", (0, -0.55, -0.92), 0.62, (0.5, 0.42, 0.34))    # chin
el("ELLIPSOID", (0, 0.1, -1.35), 1.15, (0.52, 0.55, 0.8))      # neck
el("ELLIPSOID", (0, 0.2, -2.15), 1.9, (1.45, 0.62, 0.42))      # shoulders
el("ELLIPSOID", (0, -0.25, -2.05), 1.3, (0.9, 0.5, 0.45))      # chest
bust = bpy.data.objects.new("Bust", mb); sc.collection.objects.link(bust)
bpy.context.view_layer.objects.active = bust; bust.select_set(True)
bpy.ops.object.convert(target="MESH")
bust = active()
bm = bmesh.new(); bm.from_mesh(bust.data)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, -2.45), plane_no=(0, 0, 1), clear_inner=True)
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary])
bm.to_mesh(bust.data); bm.free()
sm = bust.modifiers.new("Smooth", "CORRECTIVE_SMOOTH"); sm.iterations = 12; sm.smooth_type = "LENGTH_WEIGHTED"
bust.modifiers.new("Sub", "SUBSURF").levels = 1
assign(bust, CLAY)

# ---------------------------------------------------------------- strap
STRAP_Z, STRAP_TILT = 0.5, math.radians(-8)
def band(rx, ry, height, thick, z, mat, verts=256):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=1.0, depth=height, end_fill_type="NOTHING", location=(0, 0, 0))
    o = active(); o.scale = (rx, ry, 1); bpy.ops.object.transform_apply(scale=True)
    s = o.modifiers.new("S", "SOLIDIFY"); s.thickness = thick; s.offset = 1.0
    o.modifiers.new("B", "BEVEL").width = thick * 0.4
    o.location = (0, 0.02, z); o.rotation_euler = (STRAP_TILT, 0, 0)
    return assign(o, mat)
band(0.915, 1.035, 0.31, 0.02, STRAP_Z, PLASTIC)
band(0.935, 1.055, 0.3, 0.06, STRAP_Z, STRAP)
band(0.99, 1.11, 0.024, 0.016, STRAP_Z + 0.145, BIND)
band(0.99, 1.11, 0.024, 0.016, STRAP_Z - 0.145, BIND)
# top strap
bpy.ops.mesh.primitive_cylinder_add(vertices=200, radius=1.0, depth=0.2, end_fill_type="NOTHING")
top = active(); top.rotation_euler = (0, math.radians(90), 0); top.scale = (1, 0.98, 1.0)
bpy.ops.object.transform_apply(rotation=True, scale=True)
bm = bmesh.new(); bm.from_mesh(top.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0.12], context="VERTS")
bm.to_mesh(top.data); bm.free()
top.location = (0, 0.06, 0.4)
s = top.modifiers.new("S", "SOLIDIFY"); s.thickness = 0.045; s.offset = 1.0
top.modifiers.new("B", "BEVEL").width = 0.015
assign(top, STRAP)
# buckle at the back
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 1.13, STRAP_Z - 0.06))
bk = active(); bk.scale = (0.3, 0.06, 0.24); bpy.ops.object.transform_apply(scale=True)
bk.modifiers.new("B", "BEVEL").width = 0.03; bk.modifiers["B"].segments = 4
bk.rotation_euler = (STRAP_TILT, 0, 0); assign(bk, PLASTIC)

# ---------------------------------------------------------------- mount + phone
def rbox(size, bevel, loc, mat, parent=None, segs=6, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = active(); o.scale = size; bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new("B", "BEVEL"); b.width = bevel; b.segments = segs; b.limit_method = "NONE"
    o.rotation_euler = rot
    if parent: o.parent = parent
    return assign(o, mat)

front_y = -1.07  # strap front surface
rbox((0.42, 0.07, 0.3), 0.025, (0, front_y - 0.02, STRAP_Z + 0.04), PLASTIC)          # base plate
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(0, front_y - 0.12, STRAP_Z + 0.06))
assign(active(), PLASTIC)                                                                 # ball joint
rbox((0.14, 0.14, 0.12), 0.03, (0, front_y - 0.08, STRAP_Z + 0.05), PLASTIC)            # arm
mount = bpy.data.objects.new("Mount", None); sc.collection.objects.link(mount)
mount.location = (0, front_y - 0.27, STRAP_Z + 0.1)
mount.rotation_euler = (math.radians(-18), 0, 0)
W_, H_, T_ = 1.4, 0.66, 0.08
rbox((W_, T_, H_), 0.07, (0, 0, 0), TITAN, mount, segs=12)                              # phone body
rbox((W_ - 0.02, 0.006, H_ - 0.02), 0.06, (0, T_ / 2 + 0.002, 0), GLASS, mount, segs=8)   # screen (faces the wearer)
for x in (-0.36, 0.36):                                                                   # spring clamp jaws
    rbox((0.17, T_ + 0.06, 0.07), 0.025, (x, 0.005, H_ / 2 + 0.03), RUBBER, mount)
    rbox((0.17, T_ + 0.06, 0.07), 0.025, (x, 0.005, -H_ / 2 - 0.03), RUBBER, mount)
    rbox((0.06, 0.05, H_ + 0.08), 0.02, (x, T_ / 2 + 0.05, 0), PLASTIC, mount)
rbox((0.16, 0.12, 0.16), 0.03, (0, T_ / 2 + 0.07, 0), PLASTIC, mount)                    # clamp hub
# camera island on the outward face (-Y), at the viewer's left when facing the wearer
cx, cz = 0.42, 0.12
rbox((0.34, 0.03, 0.3), 0.06, (cx, -T_ / 2 - 0.012, cz), GLASS, mount, segs=8)
for dx, dz in ((-0.075, 0.07), (0.075, 0.07), (-0.075, -0.07)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.056, depth=0.03, location=(cx + dx, -T_ / 2 - 0.035, cz + dz), rotation=(math.radians(90), 0, 0))
    r = active(); r.parent = mount; assign(r, RING)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.04, depth=0.032, location=(cx + dx, -T_ / 2 - 0.04, cz + dz), rotation=(math.radians(90), 0, 0))
    g = active(); g.parent = mount; assign(g, GLASS)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.018, location=(cx + 0.075, -T_ / 2 - 0.035, cz - 0.07))
led = active(); led.parent = mount; assign(led, principled("Rec", "#FF3B2E", emission="#FF3B2E", estr=8))

# ---------------------------------------------------------------- work tile + field-of-view beam
bpy.context.view_layer.update()
lens_world = mount.matrix_world @ Vector((cx - 0.075, -T_ / 2 - 0.05, cz + 0.07))
tile_c = Vector((0.25, -2.7, -2.39))
rbox((1.5, 1.1, 0.12), 0.03, tile_c, TILE)
# engine part: gear ring with teeth
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.3, depth=0.1, location=tile_c + Vector((0, 0, 0.11)))
gear = active(); assign(gear, STEEL)
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.12, depth=0.14, location=tile_c + Vector((0, 0, 0.12)))
hub = active(); assign(hub, principled("Dark", "#3A3A37", rough=0.4, metal=0.6))
gm = bmesh.new()
for i in range(14):
    a_ = i / 14 * math.tau
    mtx = Matrix.Translation(tile_c + Vector((math.cos(a_) * 0.33, math.sin(a_) * 0.33, 0.11))) @ Matrix.Rotation(a_, 4, "Z")
    bmesh.ops.create_cube(gm, size=1.0, matrix=mtx @ Matrix.Diagonal((0.09, 0.07, 0.1, 1)))
gme = bpy.data.meshes.new("Teeth"); gm.to_mesh(gme); gm.free()
teeth = bpy.data.objects.new("Teeth", gme); sc.collection.objects.link(teeth); assign(teeth, STEEL, smooth=False)
for i in range(5):
    a = i / 5 * math.tau
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.025, depth=0.05, location=tile_c + Vector((math.cos(a) * 0.21, math.sin(a) * 0.21, 0.17)))
    assign(active(), RING)
# wrench
wr = bpy.data.objects.new("Wrench", None); sc.collection.objects.link(wr)
wr.location = tile_c + Vector((0.5, 0.15, 0.08)); wr.rotation_euler = (0, 0, math.radians(35))
rbox((0.08, 0.6, 0.03), 0.015, (0, 0, 0.02), ACCENT, wr)
bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.03, location=(0, 0.34, 0.02))
t = active(); t.parent = wr; assign(t, ACCENT)
# beam: cone from the lens to the tile footprint
foot = [tile_c + Vector((sx * 0.72, sy * 0.52, 0.07)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
bm = bmesh.new()
apex = bm.verts.new(lens_world)
fv = [bm.verts.new(v) for v in foot]
for i in range(4): bm.faces.new((apex, fv[i], fv[(i + 1) % 4]))
me = bpy.data.meshes.new("Beam"); bm.to_mesh(me); bm.free()
beam = bpy.data.objects.new("Beam", me); sc.collection.objects.link(beam); assign(beam, BEAM, smooth=False)
beam.visible_shadow = False
# footprint outline on the tile (thin emissive frame)
for i in range(4):
    a, b = foot[i], foot[(i + 1) % 4]
    mid = (a + b) / 2; d = (b - a)
    bpy.ops.mesh.primitive_cube_add(size=1, location=mid + Vector((0, 0, 0.003)))
    e = active(); e.scale = (max(abs(d.x), 0.012), max(abs(d.y), 0.012), 0.004)
    assign(e, principled("Frame", "#FF5A1F", emission="#FF5A1F", estr=3))

# ---------------------------------------------------------------- shadow catcher + lights + camera
# seamless studio sweep: floor -> quarter curve -> wall, extruded along X
prof = []
for i in range(41):                      # floor (front to back)
    prof.append((-24 + i * (28 / 40), -2.45))
R_ = 7.0
for i in range(1, 33):                   # curve up
    a = i / 32 * (math.pi / 2)
    prof.append((4 + math.sin(a) * R_, -2.45 + (1 - math.cos(a)) * R_))
for i in range(1, 9):                    # wall
    prof.append((4 + R_, -2.45 + R_ + i * 3))
bm = bmesh.new()
rows = []
for x in (-40, 40):
    rows.append([bm.verts.new((x, y, z)) for (y, z) in prof])
for j in range(len(prof) - 1):
    bm.faces.new((rows[0][j], rows[1][j], rows[1][j + 1], rows[0][j + 1]))
me = bpy.data.meshes.new("Sweep"); bm.to_mesh(me); bm.free()
sweep = bpy.data.objects.new("Sweep", me); sc.collection.objects.link(sweep)
for f in me.polygons: f.use_smooth = True
assign(sweep, principled("Sweep", "#2B2B28", rough=0.6))

def area(name, loc, energy, size, color="#FFFFFF", target=(0, -0.6, 0)):
    d = bpy.data.lights.new(name, "AREA"); d.energy = energy; d.size = size; d.color = lin(color)[:3]
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
area("Key", (-4.5, -5.5, 5.5), 1100, 5)
area("Fill", (6, -3, 1.5), 260, 6, "#F3F1EC")
area("Rim", (2.5, 5, 4), 600, 3, "#FFE3D3")
area("Top", (0, 0, 7), 160, 6)
area("Rim2", (-4.5, 4.5, 3.2), 900, 3, "#E9EEF8")
area("Spot", (1.5, -3.5, 7.5), 700, 2.5, "#FFFFFF", target=(0.2, -1.6, -1.5))

cams = {"hero": ((7.4, -9.4, 1.9), (0.2, -1.35, -0.75), 54),
        "side": ((8.5, -2.4, 0.9), (0.0, -1.3, -0.5), 50)}
loc, target, lens = cams.get(VIEW, cams["hero"])
cd = bpy.data.cameras.new("C"); cd.lens = lens
cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); cam.location = loc
cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
sc.camera = cam
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("DONE", sc.view_settings.view_transform)
