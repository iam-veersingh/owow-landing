"""Realistic O'WOW scenes (MakeHuman people + Poly Haven props), each acting out a short task on a loop.

Usage: Blender -b --factory-startup -P 3d/mh_scenes.py -- <scene> <out> [width] [samples] [mode]
  scenes: worker, pov, studio, captain, bench, counter
  mode:   still (frame 1 to <out>.png) | anim (PNG frames into folder <out>) | track (hand boxes json)
          | keys:t1,t2,...  (stills at those seconds into folder <out>)

Stories (loop = 12 s, bench 14 s):
  worker / pov  Mateo tightens the nut on a gear: picks up the wrench, three strokes, puts it back,
                lifts the gear to check it, sets it down. pov is the same take from his head mounted phone.
  studio        Mateo files the edge of a gear held in his other hand, checks it, files again.
  captain       Lucia explains the head mount to three people: points at the phone, holds it up to her
                forehead to show where it goes, keeps talking; they watch, nod and look at each other.
  bench         Lucia hands the mount to a mechanic; he looks at it, puts it on, checks the view at his
                bench, nods, takes it off and hands it back.
  counter       Lucia shows the mount to a shop owner, he leans in, they shake hands on it.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mh_lib as L
import mh_anim as A
import bpy
from mathutils import Vector, Matrix, Euler

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SCENE = argv[0] if argv else "worker"
OUT = argv[1] if len(argv) > 1 else f"/tmp/{SCENE}"
W = int(argv[2]) if len(argv) > 2 else 960
SAMPLES = int(argv[3]) if len(argv) > 3 else 32
MODE = argv[4] if len(argv) > 4 else "still"
TEX = os.path.join(L.HERE, "tex")
DUR = {"worker": 12.0, "pov": 12.0, "studio": 12.0, "captain": 12.0, "bench": 14.0, "counter": 12.0}
T = DUR[SCENE]
V = Vector
R_ = math.radians

ASPECT = {"worker": 0.625, "pov": 0.5625, "studio": 1.25, "captain": 0.625, "bench": 0.375, "counter": 0.5625}[SCENE]
L.reset_scene(W, ASPECT, SAMPLES)
STEP = []      # per-frame functions, run in order


# ------------------------------------------------------------------ helpers
def child(rig, suffix):
    for o in bpy.data.objects:
        if o.name.startswith(rig.name + ".") and suffix in o.name:
            return o


def recolor_top(rig, tex_name):
    """Swap the casual top texture (logo removed, recolored) on a character wearing female_casualsuit01."""
    img = bpy.data.images.load(os.path.join(TEX, f"top_{tex_name}_diffuse.png"), check_existing=True)
    for o in bpy.data.objects:
        if o.name.startswith(rig.name + ".") and "casualsuit01" in o.name:
            for slot in o.material_slots:
                if slot.material and slot.material.use_nodes:
                    for n in slot.material.node_tree.nodes:
                        if n.type == "TEX_IMAGE" and n.image and "diffuse" in n.image.name.lower():
                            n.image = img


def fingers(rig, side, curl=30, thumb=15, spread=0):
    for f in range(2, 6):
        for k in (1, 2, 3):
            b = f"finger{f}-{k}.{side}"
            if b in rig.pose.bones:
                L.rot(rig, b, x=curl * (0.8 if k == 1 else 1.0))
    for k in (1, 2, 3):
        b = f"finger1-{k}.{side}"
        if b in rig.pose.bones:
            L.rot(rig, b, x=thumb)


def arm_ik(rig, side, wrist, pole):
    return L.ik(rig, f"lowerarm02.{side}", wrist, pole_loc=pole, chain=4, name=f"{rig.name}_{side}")


def gear_part(loc, r=0.06, mat=None, nut=False):
    """Steel gear on a pivot empty. nut=True puts a hex nut on a bolt through the hub (returns pivot, nut pivot)."""
    import bmesh
    mat = mat or L.pbr("GearSteel", "#8E8C87", rough=0.32, metal=1.0)
    bm = bmesh.new()
    teeth = 18
    outer, inner = r, r * 0.86
    pts = []
    for i in range(teeth * 4):
        a = i / (teeth * 4) * math.tau
        rr = outer if (i % 4) in (1, 2) else inner
        pts.append((math.cos(a) * rr, math.sin(a) * rr))
    top = [bm.verts.new((x, y, 0.012)) for x, y in pts]; bot = [bm.verts.new((x, y, -0.012)) for x, y in pts]
    bm.faces.new(top); bm.faces.new(list(reversed(bot)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts); bm.faces.new((bot[i], bot[j], top[j], top[i]))
    me = bpy.data.meshes.new("Gear"); bm.to_mesh(me); bm.free()
    g = bpy.data.objects.new("Gear", me); bpy.context.scene.collection.objects.link(g); g.location = loc
    bv = g.modifiers.new("B", "BEVEL"); bv.width = 0.0012; bv.segments = 2; bv.limit_method = "ANGLE"
    hub = L.cylinder("GearHub", r * 0.32, 0.034, L.pbr("Hub", "#3E3D3A", rough=0.4, metal=0.8)); hub.location = loc
    L.give(g, mat)
    pivot = bpy.data.objects.new("GearPivot", None); bpy.context.scene.collection.objects.link(pivot); pivot.location = loc
    parts = [(g, (0, 0, 0)), (hub, (0, 0, 0))]
    nutp = None
    if nut:
        steel = L.pbr("NutSteel", "#B9B6B0", rough=0.26, metal=1.0)
        bolt = L.cylinder("Bolt", 0.0048, 0.016, steel, verts=24); parts.append((bolt, (0, 0, 0.025)))
        nutp = bpy.data.objects.new("NutPivot", None); bpy.context.scene.collection.objects.link(nutp)
        n = L.cylinder("Nut", 0.0105, 0.009, steel, verts=6)
        n.parent = nutp; n.location = (0, 0, 0)
        parts.append((nutp, (0, 0, 0.017 + 0.0045)))
    else:
        hole = L.cylinder("GearHole", r * 0.12, 0.036, L.pbr("Dark", "#0C0C0C", rough=0.6)); parts.append((hole, (0, 0, 0)))
    for o, off in parts:
        o.parent = pivot; o.location = off
    bpy.context.view_layer.update()
    return pivot, nutp


def screwfile():
    """Hand file: wooden handle along local X around the origin, steel blade from x=0.06 to 0.21."""
    wood = L.tex_material("FileHandle", os.path.join(TEX, "benchwood"), scale=(1 / 0.2, 1 / 0.05, 1 / 0.05), box=True, rough_mult=0.8)
    steel = L.pbr("FileSteel", "#5F605E", rough=0.55, metal=1.0)
    ferrule = L.pbr("Ferrule", "#B08D57", rough=0.3, metal=1.0)
    root = bpy.data.objects.new("File", None); bpy.context.scene.collection.objects.link(root)
    h = L.cylinder("FileHandleMesh", 0.0125, 0.11, wood, verts=32); h.rotation_euler = (0, R_(90), 0); h.location = (-0.005, 0, 0)
    fe = L.cylinder("FileFerrule", 0.0115, 0.012, ferrule, verts=32); fe.rotation_euler = (0, R_(90), 0); fe.location = (0.055, 0, 0)
    bl = L.box((0.15, 0.017, 0.0042), (0.137, 0, 0), steel, bevel=0.0008, name="FileBlade")
    # cut teeth: fine diagonal bands
    nt = steel.node_tree; p = nt.nodes["Principled BSDF"]
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "DIAGONAL"; wv.inputs["Scale"].default_value = 900
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35
    nt.links.new(wv.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    for o in (h, fe, bl):
        o.parent = root
    return root


# ------------------------------------------------------------------ sets
def room(wall_y=0.95, wall_tint="#3F3C38", floor_scale=3.2, floor_tint="#8C8986"):
    L.plane((16, 16), (0, 0, 0), L.tex_material("Floor", "concrete_floor_worn_001", scale=floor_scale, rough_mult=1.05, tint=floor_tint), name="Floor")
    L.plane((16, 5), (0, wall_y, 2.5), L.tex_material("Wall", "painted_plaster_wall", scale=2.2, tint=wall_tint), rot=(math.radians(90), 0, 0), name="Wall")


def workbench(cx=0.0, cy=-0.55, length=1.8, depth=0.66, top_z=0.92):
    wood = L.tex_material("BenchTop", os.path.join(TEX, "benchwood"), scale=(1 / 0.95, 1 / 0.18, 1 / 0.18), box=True, rough_mult=0.85)
    steel = L.pbr("BenchSteel", "#2F3133", rough=0.42, metal=0.85)
    L.box((length, depth, 0.05), (cx, cy, top_z - 0.025), wood, bevel=0.004, name="BenchTop")
    for sx in (-1, 1):
        for sy in (-1, 1):
            L.box((0.045, 0.045, top_z - 0.05), (cx + sx * (length / 2 - 0.06), cy + sy * (depth / 2 - 0.06), (top_z - 0.05) / 2), steel, bevel=0.003)
        L.box((0.04, depth - 0.12, 0.04), (cx + sx * (length / 2 - 0.06), cy, 0.22), steel, bevel=0.003)
    L.box((length - 0.12, 0.04, 0.06), (cx, cy - depth / 2 + 0.06, top_z - 0.08), steel, bevel=0.003)
    L.box((length - 0.1, depth - 0.1, 0.022), (cx, cy, 0.25), wood, bevel=0.003, name="BenchShelf")
    return top_z


def workshop_props(top_z, cx=0.0, cy=-0.55, layout="bench"):
    if layout == "worker":   # keep the space right of the gear clear for the wrench strokes
        P = dict(tb=(-0.68, 0.13, 8), wrench=None, sd=(0.6, -0.11, -24), pl=(0.44, 0.05, 40), ham=(-0.47, -0.2, 18), tray=(0.27, 0.23))
    else:
        P = dict(tb=(-0.62, 0.12, 8), wrench=(-0.33, -0.12, 62), sd=(0.55, -0.06, -24), pl=(0.36, 0.14, 40), ham=(-0.25, 0.2, -70), tray=(-0.12, 0.2))
    tb, _ = L.prop("metal_toolbox", (cx + P["tb"][0], cy + P["tb"][1], top_z), rot_z=math.radians(P["tb"][2]))
    if P["wrench"]:
        L.prop("combination_wrench", (cx + P["wrench"][0], cy + P["wrench"][1], top_z + 0.006), rot_z=math.radians(P["wrench"][2]))
    L.prop("screwdrivers_02", (cx + P["sd"][0], cy + P["sd"][1], top_z + 0.014), rot_z=math.radians(P["sd"][2]))
    L.prop("pliers", (cx + P["pl"][0], cy + P["pl"][1], top_z + 0.009), rot=(math.radians(90), 0, math.radians(P["pl"][2])))
    L.prop("cross_pein_hammer", (cx + P["ham"][0], cy + P["ham"][1], top_z + 0.012), rot=(math.radians(90), 0, math.radians(P["ham"][2])))
    tray = L.pbr("Tray", "#2D2E30", rough=0.5, metal=0.3)
    tx, ty = cx + P["tray"][0], cy + P["tray"][1]
    L.box((0.2, 0.13, 0.03), (tx, ty, top_z + 0.015), tray, bevel=0.003)
    nut = L.pbr("Nut", "#A4A29D", rough=0.3, metal=1.0)
    random.seed(3)
    for i in range(9):
        o = L.cylinder("Nut", 0.007, 0.006, nut, verts=6)
        o.location = (tx - 0.07 + (i % 3) * 0.06 + random.uniform(-0.01, 0.01), ty - 0.03 + (i // 3) * 0.03, top_z + 0.034)


def back_shelves(x, wall_y=0.95, rot=0.0):
    root, objs = L.prop("steel_frame_shelves_02", (x, wall_y - 0.27, 0), rot_z=rot)
    levels = [0.42, 0.98, 1.54]
    for i, z in enumerate(levels):
        if i % 2 == 0:
            L.prop("plastic_crate_01", (x - 0.12, wall_y - 0.29, z), rot_z=math.radians(90), scale=0.9)
            L.prop("cardboard_box_01", (x + 0.15, wall_y - 0.3, z), rot_z=math.radians(88), scale=0.62)
        else:
            L.prop("cardboard_box_01", (x - 0.12, wall_y - 0.3, z), rot_z=math.radians(92), scale=0.7)
            L.prop("russian_food_cans_01", (x + 0.16, wall_y - 0.3, z), rot_z=math.radians(10), scale=1.2)


def pegboard(x0, x1, z0, z1, wall_y=0.95):
    m = bpy.data.materials.new("Pegboard"); m.use_nodes = True; nt = m.node_tree
    p = nt.nodes["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.75
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    def op(o, a, b=None, v=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = o
        nt.links.new(a, n.inputs[0])
        if b is not None: nt.links.new(b, n.inputs[1])
        elif v is not None: n.inputs[1].default_value = v
        return n.outputs[0]
    sx = op("FRACT", op("MULTIPLY", sep.outputs["X"], v=1 / 0.0254)); sz = op("FRACT", op("MULTIPLY", sep.outputs["Z"], v=1 / 0.0254))
    dx = op("SUBTRACT", sx, v=0.5); dz = op("SUBTRACT", sz, v=0.5)
    r = op("SQRT", op("ADD", op("MULTIPLY", dx, dx), op("MULTIPLY", dz, dz)))
    hole = op("LESS_THAN", r, v=0.16)
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 60
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = L.lin("#4A3727"); ramp.color_ramp.elements[1].color = L.lin("#5F4733")
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; nt.links.new(hole, mix.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], mix.inputs[6]); mix.inputs[7].default_value = L.lin("#0E0C0A")
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.6; bump.invert = True
    nt.links.new(hole, bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    L.box((x1 - x0, 0.012, z1 - z0), ((x0 + x1) / 2, wall_y - 0.02, (z0 + z1) / 2), m, bevel=0.002, name="Pegboard")
    y = wall_y - 0.035
    L.prop("combination_wrench", (x0 + 0.18, y, z1 - 0.28), rot=(math.radians(90), 0, 0))
    L.prop("adjustable_wrench", (x0 + 0.32, y, z1 - 0.24))
    L.prop("pliers", (x0 + 0.46, y, z1 - 0.2))
    L.prop("cross_pein_hammer", (x0 + 0.66, y, z1 - 0.25))
    L.prop("screwdrivers_02", (x0 + 0.9, y, z1 - 0.3), rot=(math.radians(90), 0, 0))
    L.prop("pliers", (x0 + 1.08, y, z1 - 0.22), rot_z=math.radians(180))


def hanging_lamp(x, y, shade_z, light=60):
    root, objs = L.prop("hanging_industrial_lamp", (x, y, shade_z + 1.34))
    for o in objs: o.visible_camera = False
    p = bpy.data.lights.new("LampBulb", "POINT"); p.energy = light; p.color = (1.0, 0.82, 0.6); p.shadow_soft_size = 0.05
    o = bpy.data.objects.new("LampBulb", p); bpy.context.scene.collection.objects.link(o); o.location = (x, y, shade_z + 0.06)
    return root


def yaw_to(src, dst):
    d = Vector((dst[0] - src[0], dst[1] - src[1], 0)).normalized()
    return math.degrees(math.atan2(d.x, -d.y))


def person(name, sex, loc, face, clothes, hair, skin, age=0.45, top=None, tint=("#C9996F", 0.5), weight=0.5, height=0.5, brows="eyebrow003"):
    body, rig = L.human(name, sex=sex, age=age, weight=weight, height=height, race=(0.25, 0.5, 0.25), skin=skin, hair=hair,
                        eyebrows=brows, clothes=clothes)
    if top:
        recolor_top(rig, top)
    L.tint_skin(body, tint[0], tint[1]); L.brown_eyes(rig)
    L.place(rig, loc, yaw_to(loc, face))
    return body, rig


def shelf_surfaces(x, y, z_top=2.2):
    dg = bpy.context.evaluated_depsgraph_get(); out = []; z = z_top
    while z > 0.05:
        hit, loc, nor, idx, obj, mat = bpy.context.scene.ray_cast(dg, Vector((x, y, z)), Vector((0, 0, -1)))
        if not hit or loc.z < 0.05:
            break
        if nor.z > 0.7:
            out.append(loc.z)
        z = loc.z - 0.03
    return out


def shop_set(wall_y=0.95):
    room(wall_y=wall_y, wall_tint="#4A443F", floor_tint="#9A948C")
    units = []
    for x in (-0.1, 1.05):
        L.prop("wooden_display_shelves_01", (x, wall_y - 0.2, 0), rot_z=math.radians(90))
        units.append(x)
    bpy.context.view_layer.update()
    random.seed(21)
    for ux in units:
        for zx in (-0.33, 0.0, 0.33):
            for z in shelf_surfaces(ux + zx, wall_y - 0.2)[:4]:
                kind = random.random()
                if kind < 0.45:
                    for k in range(2):
                        L.prop("russian_food_cans_01", (ux + zx - 0.06 + k * 0.12, wall_y - 0.2, z), rot_z=math.radians(random.uniform(-8, 8)), scale=1.25)
                elif kind < 0.8:
                    L.prop("cardboard_box_01", (ux + zx, wall_y - 0.2, z), rot_z=math.radians(90 + random.uniform(-5, 5)), scale=0.42)
                else:
                    L.prop("plastic_crate_01", (ux + zx, wall_y - 0.2, z), rot_z=math.radians(90), scale=0.6)
    wood = L.tex_material("Counter", os.path.join(TEX, "benchwood"), scale=(1 / 0.95, 1 / 0.18, 1 / 0.18), box=True, rough_mult=0.85)
    paint = L.pbr("CounterPaint", "#2E3A36", rough=0.55)
    L.box((1.5, 0.6, 0.9), (1.45, 0.2, 0.45), paint, bevel=0.006, name="CounterBody")
    L.box((1.56, 0.66, 0.04), (1.45, 0.2, 0.92), wood, bevel=0.004, name="CounterTop")
    L.prop("CashRegister_01", (1.85, 0.25, 0.94), rot_z=math.radians(200), scale=0.75)
    L.prop("potted_plant_01", (-1.0, 0.55, 0), rot_z=math.radians(30), scale=0.95)
    return units


def mechanic(name="Mateo", loc=(0, 0.06, 0), yaw=0):
    body, rig = L.human(name, sex="male", age=0.5, weight=0.55, muscle=0.6, height=0.55, race=(0.25, 0.5, 0.25),
                        skin="young_caucasian_male2", hair="short01", eyebrows="eyebrow006", clothes=("male_worksuit01", "shoes02"))
    L.tint_skin(body, "#C2916A", 0.6)
    L.brown_eyes(rig)
    L.place(rig, loc, yaw)
    return body, rig


def lucia(loc, face, cam):
    b, cap = person("Lucia", "female", loc, face, ("female_casualsuit01", "shoes01"), "ponytail01", "young_caucasian_female",
                    age=0.38, top="orange", tint=("#CFA27C", 0.5), brows="eyebrow010")
    return b, cap


# ------------------------------------------------------------------ shared motion bits
def dp_of(h):
    _, y, n = h.axes()
    return y.copy(), n.copy()


def to_local(M, v):
    return M.to_3x3().normalized().inverted() @ v


def breathe(rig, phase=0.0, amp=0.7, sway=0.9):
    """Breathing (3 per loop) and a slow weight shift; returns a per-frame function."""
    b2, b1, bp = A.base_rot(rig, "spine02"), A.base_rot(rig, "spine01"), A.base_rot(rig, "spine03")
    br = A.sine(T, amp, 3, phase); ws = A.sine(T, sway, 1, phase + 0.3)
    extra = {"spine02": [], "spine01": []}

    def fn(t, lean2=0.0, lean1=0.0, twist1=0.0):
        A.set_bone(rig, "spine02", x=br(t) + lean2, base=b2)
        A.set_bone(rig, "spine01", x=lean1, y=twist1, z=ws(t), base=b1)
    return fn


def mount_points():
    """Points on the held mount strap in its root space (X = side, Y = phone side, Z = loop normal)."""
    return {"sideP": V((0.092, 0, 0)), "sideN": V((-0.092, 0, 0)), "back": V((0, -0.11, 0)),
            "backP": V((0.065, -0.078, 0)), "backN": V((-0.065, -0.078, 0)), "frontP": V((0.065, 0.078, 0)), "frontN": V((-0.065, 0.078, 0)),
            "phone": V((0.0, 0.135, 0.02))}


def captain_setup(rig, mount_toward):
    """Right hand holds the head mount out, left hand open toward the listeners. Returns hands, mount root, grips."""
    L.rot(rig, "spine01", x=2)
    tR = arm_ik(rig, "R", L.local(rig, (-0.1, -0.36, 1.17)), L.local(rig, (-0.55, 0.15, 0.95)))
    tL = arm_ik(rig, "L", L.local(rig, (0.3, -0.26, 1.03)), L.local(rig, (0.6, 0.2, 0.9)))
    fingers(rig, "R", 40, 30); fingers(rig, "L", 8, 6)
    L.rot(rig, "wrist.L", x=10, z=-25)
    bpy.context.view_layer.update()
    c = L.local(rig, (-0.07, -0.47, 1.22))
    root = L.held_mount(c, mount_toward)
    hR = A.Hand(rig, "R", tR); hL = A.Hand(rig, "L", tL)
    A.update()
    K0 = root.matrix_world.copy()
    g = hR.points()["grip"]
    pts = mount_points()
    gname = min(("sideP", "sideN", "back", "backP", "backN"), key=lambda k: ((K0 @ pts[k]) - g).length)
    dR, pR = dp_of(hR)
    dL, pL = dp_of(hL)
    return dict(rig=rig, hR=hR, hL=hL, root=root, K0=K0, grip=pts[gname], gname=gname,
                dR=to_local(K0, dR), pR=to_local(K0, pR), dL=dL, pL=pL, tL0=tL.location.copy(), tR0=tR.location.copy())


def held_on(root, local_pt, d_loc, p_loc, meas="grip"):
    """Target that follows a point on the held mount, hand turned with the mount."""
    def fn(t):
        M = root.matrix_world; R = M.to_3x3().normalized()
        return M @ local_pt, R @ d_loc, R @ p_loc, meas
    return fn


def strap_grip(root, local_pt, meas="grip"):
    """Hold the strap at local_pt: palm toward the loop centre, fingers wrapping down over the strap."""
    def fn(t):
        M = root.matrix_world; R = M.to_3x3().normalized()
        pin = (M.translation - M @ local_pt); pin.normalize()
        return M @ local_pt, R @ V((0, 0, -1)) * 0.8 + pin * 0.2, pin, meas
    return fn


def fixed(goal, d, p, meas="wrist"):
    goal, d, p = V(goal), V(d), V(p)
    return lambda t: (goal, d, p, meas)


def finger_curve(keys):
    return A.Curve(T, keys)


def run_hands(pairs):
    """pairs: (hand, plan, finger_curve)"""
    tasks = []
    for h, plan, fc in pairs:
        c = fc(t_now[0]); h.fingers(c[0], c[1], c[2])
        tasks.append((h,) + tuple(plan(t_now[0])))
    A.solve(tasks)
    if os.environ.get("HDEBUG") and abs(t_now[0] * A.FPS - round(t_now[0] * A.FPS)) < 1e-6 and int(round(t_now[0] * A.FPS)) % int(os.environ.get("HDEVERY", "24")) == 0:
        for (h, goal, d, p, meas) in tasks:
            cur = A._pt(h, meas)
            sh = h.rig.matrix_world @ h.rig.pose.bones[f"upperarm01.{h.side}"].head
            _, y, n = h.axes()
            print("HD t=%.1f %s.%s err=%.3f reach=%.3f goal=%s cur=%s ydot=%.2f ndot=%.2f" % (
                t_now[0], h.rig.name, h.side, (V(goal) - cur).length, (V(goal) - sh).length,
                tuple(round(c, 3) for c in goal), tuple(round(c, 3) for c in cur),
                y.dot(V(d).normalized()) if d is not None else 0, n.dot(V(p).normalized()) if p is not None else 0))


t_now = [0.0]
OPEN, RELAX, FIST, PALM, POINT, HOLD = (8, 6, 8), (22, 12, 22), (62, 35, 62), (14, 8, 14), (78, 40, 4), (50, 30, 50)


# ================================================================== scenes
def worker_set():
    L.world_hdri(0.2, rot=math.radians(40))
    room()
    top_z = workbench()
    workshop_props(top_z, layout="worker")
    pivot, nutp = gear_part((0.05, -0.42, top_z + 0.012), r=0.07, nut=True)
    wrench, _ = L.prop("combination_wrench", (0, 0, 0))
    back_shelves(-1.05)
    pegboard(-0.35, 1.25, 1.0, 2.05)
    hanging_lamp(0.15, -0.4, 1.95, light=90)
    body, rig = mechanic(loc=(0.02, -0.01, 0))
    L.rot(rig, "spine03", x=6); L.rot(rig, "spine02", x=11); L.rot(rig, "spine01", x=11)
    L.rot(rig, "neck02", x=8); L.rot(rig, "head", x=14)
    tR = arm_ik(rig, "R", (-0.07, -0.4, top_z + 0.075), (-0.6, 0.65, 0.95))
    tL = arm_ik(rig, "L", (0.15, -0.42, top_z + 0.075), (0.6, 0.65, 0.95))
    L.rot(rig, "wrist.R", x=-20, z=10); L.rot(rig, "wrist.L", x=-20, z=-10)
    fingers(rig, "R", 25, 12); fingers(rig, "L", 25, 12)
    bpy.context.view_layer.update()
    eyes = child(rig, "high-poly")
    before = set(bpy.data.objects)
    lens, axis = L.headmount(rig, body, eyes, tilt=14, phone_down=26)
    gear = [o for o in bpy.data.objects if o not in before]
    L.parent_bone(gear, rig, "head")
    worker_story(rig, tR, tL, pivot, nutp, wrench, top_z)
    return body, rig, lens, axis, gear, top_z


def worker_story(rig, tR, tL, pivot, nutp, wrench, top_z):
    hR = A.Hand(rig, "R", tR); hL = A.Hand(rig, "L", tL)
    G0 = pivot.matrix_world.copy()
    A.update()
    N0 = nutp.matrix_world.translation.copy()
    RC = V((0, -0.142, 0.005)); GR = V((0, 0.06, 0.0))

    def wpose(ring, ang):
        Rz = Matrix.Rotation(R_(ang - 90), 4, "Z")
        return Matrix.Translation(V(ring) - (Rz.to_3x3() @ RC)) @ Rz

    REST = V((-0.14, -0.56, top_z + 0.011)); A_REST, A0 = 118.0, 150.0
    lift = V((0, 0, 0.014))
    up1 = REST.lerp(N0, 0.45) + V((0, 0, 0.08)); hover = N0 + V((0, 0, 0.03))
    pk = [(0, REST), (1.9, REST), (2.35, up1), (2.7, hover), (2.95, N0)]
    ak = [(0, A_REST), (1.9, A_REST), (2.7, A0), (2.95, A0)]
    S = [3.0 + 1.25 * k for k in range(3)]
    for s in S:
        pk += [(s, N0), (s + 0.7, N0), (s + 0.82, N0 + lift), (s + 1.12, N0 + lift), (s + 1.25, N0)]
        ak += [(s, A0), (s + 0.7, A0 - 60), (s + 0.82, A0 - 60), (s + 1.12, A0), (s + 1.25, A0)]
    pk += [(7.0, N0), (7.3, hover + V((0, 0, 0.04))), (7.65, REST + V((0, 0, 0.05))), (8.0, REST)]
    ak += [(7.0, A0), (7.65, A_REST), (8.0, A_REST)]
    pos, ang = A.Curve(T, pk), A.Curve(T, ak)

    def nut_angle(t):
        tot = 0.0
        for s in S:
            if t >= s + 0.7:
                tot -= 60.0
            elif t >= s:
                tot -= (A0 - ang(t))
        return tot

    gl = A.Curve(T, [(0, (0, 0, 0)), (9.3, (0, 0, 0)), (9.95, (0, 0.05, 0.075)), (10.85, (0, 0.05, 0.075)), (11.5, (0, 0, 0))])
    gr = A.Curve(T, [(0, (0, 0, 0)), (9.3, (0, 0, 0)), (9.95, (-32, 0, 0)), (10.4, (-32, 0, 14)), (10.85, (-32, 0, 0)), (11.5, (0, 0, 0))])

    def gearM(t):
        r = gr(t)
        return Matrix.Translation(G0.translation + gl(t)) @ Euler((R_(r.x), R_(r.y), R_(r.z))).to_matrix().to_4x4()

    RIM = {"R": (V((-0.05, 0.004, 0.02)), V((-0.7, -0.35, -0.62)), V((0.25, 0, -1))),
           "L": (V((0.05, 0.004, 0.02)), V((0.7, -0.35, -0.62)), V((-0.25, 0, -1)))}

    def rim(side):
        pt, d, p = RIM[side]
        def fn(t):
            M = pivot.matrix_world; R = M.to_3x3().normalized()
            return M @ pt, R @ d, R @ p, "palm"
        return fn

    def wgrip(t):
        M = wrench.matrix_world; a = R_(ang(t))
        return M @ GR, V((-math.sin(a), math.cos(a), -0.35)), V((0, 0, -1)), "grip"

    planR = A.Plan(T).add(0, 0, rim("R")).add(0.8, 1.6, wgrip, arc=0.06).add(8.3, 9.1, rim("R"), arc=0.06)
    planL = A.Plan(T).add(0, 0, rim("L"))
    RIMF = (36, 18, 36)
    fR = finger_curve([(0, RIMF), (0.8, RIMF), (1.25, OPEN), (1.55, OPEN), (1.85, FIST), (8.0, FIST), (8.3, OPEN), (8.8, OPEN), (9.2, RIMF)])
    fL = finger_curve([(0, RIMF)])

    # body: lean into each stroke, turn toward the wrench, straighten when lifting the gear
    lean = [(0, 0.0), (2.9, 0.0)]
    for s in S:
        lean += [(s, 0.0), (s + 0.4, 1.8), (s + 0.7, 0.6), (s + 1.25, 0.0)]
    lean += [(9.3, 0.0), (9.95, -2.5), (10.85, -2.5), (11.5, 0.0)]
    lean = A.Curve(T, lean)
    twist = A.Curve(T, [(0, 0), (0.8, 0), (1.5, -3.5), (2.6, -1.0), (3.0, 0), (6.9, 0), (7.6, -3.0), (8.3, -1.0), (9.0, 0)])
    body = breathe(rig, 0.1)

    gz = A.Gaze(rig, T, head=0.55)
    gear_c = lambda: pivot.matrix_world.translation + V((0, 0, 0.012))
    wr_pt = lambda: wrench.matrix_world @ V((0, -0.05, 0))
    nut_pt = lambda: nutp.matrix_world.translation.copy()
    gz.at(0, gear_c); gz.at(0.7, wr_pt); gz.at(2.2, nut_pt); gz.at(6.95, wr_pt); gz.at(8.15, gear_c)
    gz.nod = A.Curve(T, [(0, 0), (10.95, 0), (11.2, 7), (11.5, 0)])
    A.reg_obj(nutp, "rotation_euler")

    def step(t):
        A.set_world(pivot, gearM(t))
        nutp.rotation_euler = (0, 0, R_(nut_angle(t)))
        A.set_world(wrench, wpose(pos(t), ang(t)))
        body(t, lean2=lean(t), twist1=twist(t))
        A.update()
        gz.apply(t)
        run_hands([(hR, planR, fR), (hL, planL, fL)])
    STEP.append(step)


def studio_story(rig, pivot, tR, tL):
    hL = A.Hand(rig, "L", tL); hR = A.Hand(rig, "R", tR)
    C0 = pivot.matrix_world.translation.copy()
    dL0, pL0 = V((0.1, -1, -0.3)), V((-1, 0, 0.15))
    GL0 = C0 + V((0.072, 0, 0))
    hL.fingers(40, 26, 40)
    A.solve([(hL, GL0, dL0, pL0, "pinch")])
    L.parent_bone([pivot], rig, "wrist.L")
    # file in the right fist, blade pointing forward
    T0, P0 = V((0, -1, -0.12)).normalized(), V((0.2, 0, -1)).normalized()
    ready_off = V((-0.10, 0.07, 0.06))
    hR.fingers(*FIST)
    A.solve([(hR, C0 + ready_off, hR.tool_dir(T0, P0), P0, "grip")])
    _, y, n = hR.axes(); a = (n.cross(y) * hR.s).normalized(); z = n.normalized(); yy = z.cross(a).normalized()
    fil = screwfile()
    Fm = Matrix.Translation(hR.points()["grip"]) @ Matrix((a, yy, z)).transposed().to_4x4()
    fil.matrix_world = Fm
    A.update()
    L.parent_bone([fil], rig, "wrist.R")
    Wi = hR.W().inverted()
    b0 = Wi @ (Fm @ V((0, 0, 0.0028))); b1 = Wi @ (Fm @ V((1, 0, 0.0028))); bax = b1 - b0
    CP = V((-0.05, 0.0, 0.012))          # contact on the gear's top face, near its edge

    S1 = [1.0 + 0.8 * k for k in range(5)]
    S2 = [7.0 + 0.8 * k for k in range(4)]
    uk, lk = [(0, 0.19)], [(0, 0.0)]
    for s in S1 + S2:
        uk += [(s, 0.19), (s + 0.45, 0.09), (s + 0.53, 0.09), (s + 0.8, 0.19)]
        lk += [(s, 0.0), (s + 0.45, 0.0), (s + 0.52, 0.009), (s + 0.73, 0.009), (s + 0.8, 0.0)]
    u, lf = A.Curve(T, uk), A.Curve(T, lk)

    def gearR():
        return pivot.matrix_world.to_3x3().normalized()

    def ready(t):
        return pivot.matrix_world.translation + ready_off, hR.tool_dir(T0, P0), P0, "grip"

    def filing(t):
        R = gearR(); Tb = R @ V((0, -1, 0)); P = R @ V((0, 0, -1))
        goal = pivot.matrix_world @ CP + (R @ V((0, 0, 1))) * lf(t)
        return goal, hR.tool_dir(Tb, P), P, (lambda h, uu=u(t): h.W() @ (b0 + bax * uu))

    planR = A.Plan(T).add(0, 0, ready).add(0.55, 1.0, filing, arc=0.02).add(5.0, 5.45, ready, arc=0.03).add(6.55, 7.0, filing, arc=0.02).add(10.45, 10.95, ready, arc=0.03)
    dI = dL0.normalized(); pI = V((-0.77, 0, -0.64))
    hold = fixed(GL0, dL0, pL0, "pinch")
    insp = fixed(GL0 + V((-0.01, 0.05, 0.05)), dI, pI, "pinch")
    planL = A.Plan(T).add(0, 0, hold).add(5.3, 5.9, insp, arc=0.0).add(6.25, 6.8, hold, arc=0.0).add(10.6, 11.15, insp, arc=0.0).add(11.45, 11.95, hold, arc=0.0)
    fR = finger_curve([(0, FIST)]); fL = finger_curve([(0, (40, 26, 40))])
    push = [(0, 0.0)]
    for s in S1 + S2:
        push += [(s, 0.0), (s + 0.45, 1.6), (s + 0.8, 0.0)]
    push = A.Curve(T, push)
    body = breathe(rig, 0.3, amp=0.6)
    gz = A.Gaze(rig, T, head=0.5)
    cpt = lambda: pivot.matrix_world @ CP
    gcen = lambda: pivot.matrix_world.translation.copy()
    gz.at(0, cpt); gz.at(5.15, gcen); gz.at(6.7, cpt); gz.at(10.5, gcen); gz.at(11.8, cpt)
    gz.nod = A.Curve(T, [(0, 0), (6.0, 0), (6.2, 4), (6.45, 0)])

    def step(t):
        body(t, twist1=-push(t) * 0.8, lean2=push(t) * 0.4)
        A.update()
        gz.apply(t)
        run_hands([(hL, planL, fL)])
        run_hands([(hR, planR, fR)])
    STEP.append(step)


def temple_tap(cap, spot=(0.065, 0.1, 0.07)):
    """Left index finger to her own forehead: 'it goes here'."""
    def fn(t):
        hwc = A.head_world(cap)
        goal = hwc @ V(spot)
        sh2 = cap.matrix_world @ cap.pose.bones["upperarm01.L"].head
        d = (goal - sh2 + V((0, 0, 0.15))).normalized()
        return goal, d, hwc.to_3x3() @ V((-1, 0, 0)), (lambda h: h.bw(f"finger2-3.{h.side}", "tail"))
    return fn


def captain_story(C, listeners):
    cap, hR, hL, root, K0 = C["rig"], C["hR"], C["hL"], C["root"], C["K0"]
    pts = mount_points()
    andres, sofia, jorge = listeners
    # show the phone to the group: raise it a little toward them and turn it their way
    grp = sum((rg.matrix_world.translation for rg in listeners), V()) / 3
    c0 = K0.translation.copy(); f0 = K0.to_3x3().normalized() @ V((0, 1, 0))
    to = grp - c0; to.z = 0; to.normalize()
    turn = math.atan2(to.y, to.x) - math.atan2(f0.y, f0.x)
    turn = (turn + math.pi) % (2 * math.pi) - math.pi
    Rz = Matrix.Rotation(turn * 0.55, 4, "Z")
    Kshow = Matrix.Translation(c0 + to * 0.02 + V((0, 0, 0.05))) @ Rz @ K0.to_3x3().normalized().to_4x4()
    wS = lambda t: A.window(t, 2.9, 3.8, 5.7, 6.6)
    mountM = lambda t: A.mat_blend(K0, Kshow, wS(t))

    rgrip = held_on(root, C["grip"], C["dR"], C["pR"])
    beats = A.Curve(T, [(0, (0, 0, 0)), (0.35, (0, 0, 0.03)), (0.7, (0, 0, -0.01)), (1.05, (0, 0, 0.025)), (1.4, (0, 0, 0)),
                        (6.8, (0, 0, 0)), (7.15, (0, -0.02, 0.03)), (7.5, (0, 0, 0)), (7.85, (0, -0.02, 0.03)), (8.2, (0, 0, 0)),
                        (8.55, (0, -0.02, 0.025)), (8.9, (0, 0, 0)), (9.6, (0, 0, 0)), (10.3, (0.02, -0.07, 0.04)), (11.2, (0.02, -0.07, 0.04)), (11.9, (0, 0, 0))])
    rr = A.rigrot(cap)
    base = lambda t: (C["tL0"] + rr @ beats(t), C["dL"], C["pL"], "wrist")

    def point(t):
        tip = root.matrix_world @ V((0.035, 0.12, 0.03))
        sh2 = cap.matrix_world @ cap.pose.bones["upperarm01.L"].head
        d = (tip - sh2).normalized()
        return tip, d, V((0, 0, -1)), (lambda h: h.bw(f"finger2-3.{h.side}", "tail"))

    planR = A.Plan(T).add(0, 0, rgrip)
    planL = A.Plan(T).add(0, 0, base).add(1.4, 2.2, point, arc=0.03).add(3.5, 4.3, temple_tap(cap, (0.015, 0.105, 0.115)), arc=0.05).add(5.4, 6.3, base, arc=0.04)
    fR = finger_curve([(0, (40, 30, 40))])
    fL = finger_curve([(0, OPEN), (1.45, OPEN), (1.9, POINT), (5.4, POINT), (5.9, OPEN)])
    lean1 = A.Curve(T, [(0, 0), (1.4, 0), (2.0, 2.5), (2.8, 2.5), (3.6, 1.5), (5.6, 1.5), (6.4, 0), (9.6, 0), (10.3, 2.0), (11.2, 2.0), (11.9, 0)])
    body = breathe(cap, 0.0)
    face = A.face_point
    mount = lambda: root.matrix_world.translation.copy()
    phone = lambda: root.matrix_world @ pts["phone"]
    gC = A.Gaze(cap, T, head=0.75)
    gC.at(0, lambda: face(andres)); gC.at(1.35, phone); gC.at(2.7, lambda: face(sofia)); gC.at(3.9, lambda: face(jorge))
    gC.at(5.6, lambda: face(andres)); gC.at(8.9, lambda: face(sofia)); gC.at(10.4, lambda: face(andres))
    gC.nod = A.Curve(T, [(0, 0), (4.3, 0), (4.55, 4), (4.8, 0), (7.3, 0), (7.5, 3), (7.75, 0), (9.5, 0), (9.75, 4), (10.0, 0)])
    gazes = [gC]
    nods = [[(4.9, 6), (8.0, 5)], [(4.6, 4), (8.6, 5)], [(5.2, 5), (10.7, 4)]]
    for i, rg in enumerate(listeners):
        g = A.Gaze(rg, T, head=0.7)
        g.at(0, lambda: face(cap)); g.at(1.5 + 0.15 * i, phone); g.at(4.1 + 0.12 * i, lambda: face(cap))
        if i == 1:
            g.at(7.0, lambda: face(jorge)); g.at(7.8, lambda: face(cap))
        if i == 2:
            g.at(7.2, lambda: face(sofia)); g.at(7.9, lambda: face(cap))
        nk = [(0, 0)]
        for tt, a in nods[i]:
            nk += [(tt - 0.25, 0), (tt, a), (tt + 0.25, 0), (tt + 0.45, a * 0.6), (tt + 0.7, 0)]
        g.nod = A.Curve(T, nk)
        gazes.append(g)
    lb = [breathe(rg, 0.2 + 0.31 * i) for i, rg in enumerate(listeners)]
    lean_in = [A.Curve(T, [(0, 0), (1.6 + 0.2 * i, 0), (2.4 + 0.2 * i, a), (5.4, a), (6.3, 0)]) for i, a in enumerate((2.5, 5.0, 3.0))]

    def step(t):
        body(t, lean1=lean1(t))
        for i in range(3):
            lb[i](t, lean1=lean_in[i](t))
        A.update()
        for g in gazes:
            g.apply(t)
        A.update()
        A.set_world(root, mountM(t))
        run_hands([(hR, planR, fR), (hL, planL, fL)])
    STEP.append(step)


def bench_story(mech, mb, C, top_z):
    cap, hCR, hCL, root, K0 = C["rig"], C["hR"], C["hL"], C["root"], C["K0"]
    pts = mount_points()
    tMR = arm_ik(mech, "R", L.local(mech, (-0.16, -0.42, top_z + 0.07)), L.local(mech, (-0.6, 0.5, 0.9)))
    tML = arm_ik(mech, "L", L.local(mech, (0.21, -0.4, top_z + 0.07)), L.local(mech, (0.6, 0.4, 0.8)))
    hMR = A.Hand(mech, "R", tMR); hML = A.Hand(mech, "L", tML)
    # the head mount he will wear (hidden until it is on)
    A.update()
    before = set(bpy.data.objects)
    L.headmount(mech, mb, child(mech, "high-poly"), tilt=14, phone_down=26)
    worn = [o for o in bpy.data.objects if o not in before]
    L.parent_bone(worn, mech, "head")
    A.update()
    wphone = [o for o in worn if o.type == "EMPTY" and o.name.startswith("Phone")][0]
    hphone = [o for o in bpy.data.objects if o.type == "EMPTY" and o.name.startswith("HeldPhone")][0]
    Kw = A.head_world(mech).inverted() @ wphone.matrix_world @ (K0.inverted() @ hphone.matrix_world).inverted()
    held_parts = [o for o in bpy.data.objects if o.type == "MESH" and _under(o, root)]
    worn_parts = [o for o in worn if o.type == "MESH"]
    for o in held_parts + worn_parts:
        A.reg_obj(o, "hide_render")
    # which strap side ends up on his left when worn
    hw = A.head_world(mech) @ Kw
    hl = A.head_world(mech) @ V((0.09, 0.06, 0.0))
    sL = min(("sideP", "sideN"), key=lambda k: ((hw @ pts[k]) - hl).length)
    sR = "sideN" if sL == "sideP" else "sideP"
    rr = A.rigrot(mech)
    shL = mech.matrix_world @ mech.pose.bones["upperarm01.L"].head
    shC = cap.matrix_world @ cap.pose.bones["upperarm01.R"].head
    H = shL.lerp(shC, 0.47); H.z = 1.18
    H = H - (K0.to_3x3() @ C["grip"]) * 0.0
    F1 = L.local(mech, (0.0, -0.46, 1.22))
    Ppre = L.local(mech, (0.0, -0.28, 1.6))
    fwd = rr @ V((0, -1, 0)); f0 = K0.to_3x3().normalized() @ V((0, 1, 0))
    phi = math.degrees(math.atan2(fwd.y, fwd.x) - math.atan2(f0.y, f0.x))
    phi = (phi + 180) % 360 - 180
    K0loc = K0.translation.copy(); KR = K0.to_3x3().normalized()
    shR = mech.matrix_world @ mech.pose.bones["upperarm01.R"].head

    def at_f1(ph):
        return Matrix.Translation(F1) @ KR.to_4x4() @ Euler((R_(-15), 0, R_(ph))).to_matrix().to_4x4()
    left_f1 = min(("sideP", "sideN"), key=lambda k: ((at_f1(phi) @ pts[k]) - shL).length)
    if left_f1 != sL:          # mount would be upside down relative to how it is worn: turn it the other way
        phi = phi + 180 if phi < 0 else phi - 180
    if os.environ.get("HDEBUG"):
        M1 = at_f1(phi)
        print("SIDES sL", sL, "sR", sR, "phi", round(phi, 1), "L->shL", round(((M1 @ pts[sL]) - shL).length, 3), "R->shR", round(((M1 @ pts[sR]) - shR).length, 3),
              "back->chest", round(((M1 @ pts["back"]) - L.local(mech, (0, 0, 1.3))).length, 3), "front->chest", round(((M1 @ V((0, 0.11, 0))) - L.local(mech, (0, 0, 1.3))).length, 3),
              "local sL", [round(c, 3) for c in mech.matrix_world.inverted() @ (M1 @ pts[sL])], "local sR", [round(c, 3) for c in mech.matrix_world.inverted() @ (M1 @ pts[sR])],
              "local shL", [round(c, 3) for c in mech.matrix_world.inverted() @ shL])
    pl = A.Curve(T, [(0, K0loc), (1.5, K0loc), (2.6, H), (2.9, H), (4.0, F1), (4.6, F1 + V((0, 0, 0.02))), (5.2, F1), (5.6, Ppre),
                     (10.0, Ppre), (10.8, F1), (11.8, H), (12.2, H), (13.2, K0loc)])
    pr = A.Curve(T, [(0, (0, 0, 0)), (1.5, (0, 0, 0)), (2.9, (0, 0, 0)), (4.0, (-15, 0, phi)), (4.6, (-28, 0, phi + 12)), (5.2, (-15, 0, phi)),
                     (5.6, (0, 0, phi)), (10.0, (0, 0, phi)), (10.8, (-15, 0, phi)), (11.8, (0, 0, 0)), (13.2, (0, 0, 0))])
    wW = lambda t: A.window(t, 5.6, 6.4, 10.0, 10.8)

    def mountM(t):
        r = pr(t)
        path = Matrix.Translation(pl(t)) @ KR.to_4x4() @ Euler((R_(r.x), R_(r.y), R_(r.z))).to_matrix().to_4x4()
        w = wW(t)
        return path if w <= 0 else A.mat_blend(path, A.head_world(mech) @ Kw, w)

    benchL = fixed(L.local(mech, (0.2, -0.38, 0)) * V((1, 1, 0)) + V((0, 0, top_z)), rr @ V((0.15, -1, -0.3)), V((0, 0, -1)), "palm")
    benchR = fixed(L.local(mech, (-0.16, -0.38, 0)) * V((1, 1, 0)) + V((0, 0, top_z)), rr @ V((-0.15, -1, -0.3)), V((0, 0, -1)), "palm")
    planML = A.Plan(T).add(0, 0, benchL).add(1.5, 2.6, strap_grip(root, pts["back"]), arc=0.04).add(4.0, 4.5, strap_grip(root, pts[sL]), arc=0.02) \
        .add(7.0, 7.8, benchL, arc=0.05).add(9.4, 10.0, strap_grip(root, pts[sL]), arc=0.05).add(12.2, 13.0, benchL, arc=0.04)
    planMR = A.Plan(T).add(0, 0, benchR).add(3.4, 4.0, strap_grip(root, pts[sR]), arc=0.04).add(7.0, 7.8, benchR, arc=0.05) \
        .add(9.4, 10.0, strap_grip(root, pts[sR]), arc=0.05).add(10.9, 11.6, benchR, arc=0.04)
    rrc = A.rigrot(cap)
    relaxedR = fixed(L.local(cap, (-0.2, -0.04, 0.87)), V((0, 0, -1)), rrc @ V((1, 0, 0)), "wrist")
    planCR = A.Plan(T).add(0, 0, held_on(root, C["grip"], C["dR"], C["pR"])).add(2.9, 3.6, relaxedR, arc=0.0) \
        .add(11.0, 11.8, held_on(root, C["grip"], C["dR"], C["pR"]), arc=0.03)
    baseL = fixed(C["tL0"], C["dL"], C["pL"], "wrist")

    planCL = A.Plan(T).add(0, 0, baseL).add(4.2, 4.9, temple_tap(cap), arc=0.04).add(5.6, 6.4, baseL, arc=0.03)

    fML = finger_curve([(0, PALM), (1.5, PALM), (2.2, OPEN), (2.5, OPEN), (2.75, HOLD), (4.0, HOLD), (4.15, (20, 15, 20)), (4.4, HOLD), (6.9, HOLD),
                        (7.3, PALM), (9.4, PALM), (9.75, OPEN), (10.0, HOLD), (12.2, HOLD), (12.5, PALM)])
    fMR = finger_curve([(0, PALM), (3.4, PALM), (3.7, OPEN), (3.95, HOLD), (6.9, HOLD), (7.3, PALM), (9.4, PALM), (9.75, OPEN), (10.0, HOLD),
                        (10.9, HOLD), (11.2, PALM)])
    fCR = finger_curve([(0, (40, 30, 40)), (2.9, (40, 30, 40)), (3.2, RELAX), (11.3, RELAX), (11.55, OPEN), (11.85, (40, 30, 40))])
    fCL = finger_curve([(0, OPEN), (4.2, OPEN), (4.6, POINT), (5.6, POINT), (6.0, OPEN)])

    face = A.face_point
    mount = lambda: root.matrix_world.translation.copy()
    gM = A.Gaze(mech, T, head=0.7)
    gM.at(0, lambda: face(cap)); gM.at(1.3, mount); gM.at(4.2, lambda: face(cap)); gM.at(4.9, mount)
    gM.at(5.6, lambda: L.local(mech, (0, -2.0, 1.55))); gM.at(7.3, V((-0.12, -0.5, top_z + 0.02))); gM.at(8.7, lambda: face(cap))
    gM.at(10.2, mount); gM.at(11.2, lambda: face(cap))
    gM.nod = A.Curve(T, [(0, 0), (8.85, 0), (9.1, 8), (9.35, 0), (9.55, 5), (9.8, 0), (12.5, 0), (12.75, 5), (13.0, 0)])
    gC = A.Gaze(cap, T, head=0.75)
    gC.at(0, lambda: face(mech)); gC.at(1.5, mount); gC.at(3.1, lambda: face(mech)); gC.at(11.1, mount); gC.at(12.0, lambda: face(mech))
    gC.nod = A.Curve(T, [(0, 0), (6.8, 0), (7.05, 5), (7.3, 0), (9.0, 0), (9.25, 6), (9.5, 0)])
    bM, bC = breathe(mech, 0.15), breathe(cap, 0.5)
    leanM = A.Curve(T, [(0, 0), (7.3, 0), (7.9, 5), (8.6, 5), (9.0, 0)])
    twM = A.Curve(T, [(0, 0), (1.5, 0), (2.4, 6), (3.2, 2), (4.0, 0), (11.0, 0), (11.8, 6), (12.4, 2), (13.0, 0)])
    leanC = A.Curve(T, [(0, 0), (1.5, 0), (2.5, 3), (2.9, 3), (3.6, 0), (11.0, 0), (11.7, 3), (12.2, 3), (12.9, 0)])

    def step(t):
        bM(t, lean2=leanM(t), twist1=twM(t)); bC(t, lean1=leanC(t))
        A.update()
        gM.apply(t); gC.apply(t)
        A.update()
        A.set_world(root, mountM(t))
        on = 6.4 <= t < 10.0
        for o in held_parts:
            o.hide_render = on
        for o in worn_parts:
            o.hide_render = not on
        run_hands([(hMR, planMR, fMR), (hML, planML, fML), (hCR, planCR, fCR), (hCL, planCL, fCL)])
    STEP.append(step)


def _under(o, root):
    p = o.parent
    while p is not None:
        if p is root:
            return True
        p = p.parent
    return False


def counter_story(owner, C):
    cap, hCR, hCL, root, K0 = C["rig"], C["hR"], C["hL"], C["root"], C["K0"]
    pts = mount_points()
    rro = A.rigrot(owner)
    cz = 0.94
    tOR = arm_ik(owner, "R", L.local(owner, (-0.17, -0.4, 0.99)), L.local(owner, (-0.55, 0.2, 0.9)))
    tOL = arm_ik(owner, "L", L.local(owner, (0.17, -0.4, 0.99)), L.local(owner, (0.55, 0.2, 0.9)))
    hOR = A.Hand(owner, "R", tOR); hOL = A.Hand(owner, "L", tOL)
    onR = fixed(L.local(owner, (-0.17, -0.4, 0)) * V((1, 1, 0)) + V((0, 0, cz)), rro @ V((-0.15, -1, -0.3)), V((0, 0, -1)), "palm")
    onL = fixed(L.local(owner, (0.17, -0.4, 0)) * V((1, 1, 0)) + V((0, 0, cz)), rro @ V((0.15, -1, -0.3)), V((0, 0, -1)), "palm")
    shO = owner.matrix_world @ owner.pose.bones["upperarm01.R"].head
    shC = cap.matrix_world @ cap.pose.bones["upperarm01.R"].head
    HS = shO.lerp(shC, 0.5); HS.z = 1.06
    u = (shO - shC); u.z = 0; u.normalize()
    up = V((0, 0, 1))
    pump = lambda t: 0.024 * math.sin(2 * math.pi * 2.1 * (t - 6.6)) * A.window(t, 6.6, 6.8, 7.8, 8.0)

    def shake(side):
        def fn(t):
            g = HS + V((0, 0, pump(t)))
            d = (u if side == "C" else -u) + V((0, 0, -0.25))
            p = up.cross(u if side == "C" else -u)
            return g, d, p, "palm"
        return fn

    # mount: right hand -> both -> left hand (by her left side) -> both -> right hand
    sh = cap.matrix_world @ cap.pose.bones["upperarm01.L"].head
    side_L = min(("sideP", "sideN"), key=lambda k: ((K0 @ pts[k]) - sh).length)
    rrc = A.rigrot(cap)
    Kl = Matrix.Translation(sh + rrc @ V((0.1, -0.2, -0.42))) @ K0.to_3x3().to_4x4()   # mount down by her left hip during the handshake
    wl = lambda t: A.window(t, 5.6, 6.2, 8.8, 9.4)
    mountM = lambda t: A.mat_blend(K0, Kl, wl(t))
    rgrip = held_on(root, C["grip"], C["dR"], C["pR"])
    lgrip = strap_grip(root, pts[side_L])
    beats = A.Curve(T, [(0, (0, 0, 0)), (0.4, (0, -0.02, 0.03)), (0.8, (0, 0, 0)), (1.2, (0, -0.02, 0.025)), (1.6, (0, 0, 0)),
                        (10.4, (0, 0, 0)), (10.8, (0, -0.02, 0.03)), (11.2, (0, 0, 0)), (11.6, (0, -0.02, 0.02)), (11.95, (0, 0, 0))])
    base = lambda t: (C["tL0"] + rrc @ beats(t), C["dL"], C["pL"], "wrist")

    def point(t):
        tip = root.matrix_world @ V((0.035, 0.12, 0.03))
        sh2 = cap.matrix_world @ cap.pose.bones["upperarm01.L"].head
        return tip, (tip - sh2).normalized(), V((0, 0, -1)), (lambda h: h.bw(f"finger2-3.{h.side}", "tail"))
    planCR = A.Plan(T).add(0, 0, rgrip).add(5.6, 6.6, shake("C"), arc=0.03).add(8.0, 9.2, rgrip, arc=0.03)
    planCL = A.Plan(T).add(0, 0, base).add(1.8, 2.4, point, arc=0.03).add(3.2, 3.8, base, arc=0.02).add(4.8, 5.4, lgrip, arc=0.04).add(9.6, 10.4, base, arc=0.03)
    planOR = A.Plan(T).add(0, 0, onR).add(5.8, 6.6, shake("O"), arc=0.04).add(8.0, 8.8, onR, arc=0.04)
    planOL = A.Plan(T).add(0, 0, onL)
    SH = (45, 30, 45)
    fCR = finger_curve([(0, (40, 30, 40)), (5.6, (40, 30, 40)), (5.9, OPEN), (6.4, OPEN), (6.65, SH), (7.95, SH), (8.2, OPEN), (8.9, OPEN), (9.2, (40, 30, 40))])
    fCL = finger_curve([(0, OPEN), (1.85, OPEN), (2.2, POINT), (3.2, POINT), (3.5, OPEN), (5.0, OPEN), (5.35, HOLD), (9.6, HOLD), (9.9, OPEN)])
    fOR = finger_curve([(0, PALM), (5.8, PALM), (6.1, OPEN), (6.4, OPEN), (6.65, SH), (7.95, SH), (8.2, OPEN), (8.6, PALM)])
    fOL = finger_curve([(0, PALM)])
    face = A.face_point
    phone = lambda: root.matrix_world @ pts["phone"]
    mount = lambda: root.matrix_world.translation.copy()
    gO = A.Gaze(owner, T, head=0.72)
    gO.at(0, lambda: face(cap)); gO.at(1.8, phone); gO.at(3.6, lambda: face(cap)); gO.at(6.0, V(HS)); gO.at(6.7, lambda: face(cap))
    gO.at(9.0, mount); gO.at(9.8, lambda: face(cap))
    gO.nod = A.Curve(T, [(0, 0), (2.8, 0), (3.05, 6), (3.3, 0), (3.5, 4), (3.75, 0), (4.4, 0), (4.65, 5), (4.9, 0), (6.9, 0), (7.15, 4), (7.4, 0)])
    gC = A.Gaze(cap, T, head=0.75)
    gC.at(0, lambda: face(owner)); gC.at(1.9, phone); gC.at(3.4, lambda: face(owner)); gC.at(5.0, mount); gC.at(6.0, lambda: face(owner))
    gC.at(8.6, mount); gC.at(9.8, lambda: face(owner))
    gC.nod = A.Curve(T, [(0, 0), (4.2, 0), (4.45, 5), (4.7, 0), (7.0, 0), (7.25, 4), (7.5, 0)])
    bO, bC = breathe(owner, 0.4), breathe(cap, 0.0)
    leanO = A.Curve(T, [(0, 0), (1.8, 0), (2.5, 7), (3.9, 7), (4.6, 0), (5.8, 0), (6.6, 6), (8.0, 6), (8.8, 0)])
    leanC = A.Curve(T, [(0, 0), (5.6, 0), (6.6, 4), (8.0, 4), (8.8, 0)])

    def step(t):
        bO(t, lean1=leanO(t)); bC(t, lean1=leanC(t))
        A.update()
        gO.apply(t); gC.apply(t)
        A.set_world(root, mountM(t))
        run_hands([(hCR, planCR, fCR), (hCL, planCL, fCL), (hOR, planOR, fOR), (hOL, planOL, fOL)])
    STEP.append(step)


# ================================================================== build
if SCENE == "worker":
    body, rig, lens, axis, gear, top_z = worker_set()
    L.spot("Key", (-1.5, -2.0, 3.1), 900, 48, (0.05, -0.35, 1.15), "#FFF2E4", blend=0.85, radius=0.35)
    L.area("Fill", (2.6, -2.4, 1.4), 30, 3, "#E6EEF8", target=(0, -0.3, 1.1))
    L.spot("Rim", (1.3, 0.75, 2.5), 420, 40, (0.02, 0.05, 1.45), "#FFC9A8", blend=0.7, radius=0.2)
    L.spot("Kick", (-1.4, 0.7, 1.9), 180, 45, (0.0, 0.05, 1.3), "#DCE6F5", blend=0.7, radius=0.2)
    L.spot("Wash", (0.6, -1.0, 2.9), 90, 70, (0.4, 0.9, 1.5), "#FFE2C8", blend=1.0, radius=0.4)
    L.camera((1.38, -2.15, 1.6), (0.0, -0.3, 1.18), 44, focus=(0.0, -0.5, 1.0), fstop=2.8)

elif SCENE == "pov":
    body, rig, lens, axis, gear, top_z = worker_set()
    for o in gear:
        o.visible_camera = False
    L.spot("Key", (-0.9, -1.4, 2.9), 700, 55, (0.05, -0.45, 0.95), "#FFF2E4", blend=0.9, radius=0.35)
    L.area("Fill", (1.6, -1.6, 1.8), 60, 2, "#E6EEF8", target=(0, -0.45, 0.95))
    tgt = Vector((0.0, -0.66, top_z))
    cam = L.camera(tuple(lens + axis * 0.01), tuple(tgt), 17, focus=(0.0, -0.45, top_z), fstop=4.0)
    L.parent_bone([cam], rig, "head")

elif SCENE == "studio":
    L.world_hdri(0.25)
    sweep = L.pbr("Sweep", "#1C1B1A", rough=0.7)
    L.plane((12, 12), (0, 0, 0), sweep, name="Floor"); L.plane((12, 6), (0, 1.2, 3), sweep, rot=(math.radians(90), 0, 0), name="Back")
    body, rig = mechanic(loc=(0, 0, 0))
    L.rot(rig, "spine02", x=6); L.rot(rig, "neck02", x=8); L.rot(rig, "head", x=16)
    pivot, _ = gear_part((0.05, -0.33, 1.15), r=0.07)
    tR = arm_ik(rig, "R", (-0.12, -0.26, 1.2), (-0.6, 0.2, 0.9))
    tL = arm_ik(rig, "L", (0.16, -0.3, 1.19), (0.6, 0.2, 0.9))
    bpy.context.view_layer.update()
    before = set(bpy.data.objects)
    L.headmount(rig, body, child(rig, "high-poly"), tilt=14, phone_down=28)
    L.parent_bone([o for o in bpy.data.objects if o not in before], rig, "head")
    studio_story(rig, pivot, tR, tL)
    L.spot("Key", (-1.3, -1.6, 2.6), 650, 40, (0.0, -0.1, 1.45), "#FFF2E4", blend=0.85, radius=0.4)
    L.spot("Rim", (1.0, 0.9, 2.3), 500, 40, (0.0, 0.0, 1.5), "#FFC9A8", blend=0.7, radius=0.2)
    L.spot("Rim2", (-1.0, 0.9, 2.1), 260, 40, (0.0, 0.0, 1.45), "#DCE6F5", blend=0.7, radius=0.2)
    L.area("Fill", (1.4, -1.6, 1.4), 40, 2, target=(0, 0, 1.4))
    L.camera((-0.6, -1.3, 1.46), (0.02, -0.12, 1.33), 48, focus=(0.0, -0.2, 1.4), fstop=3.2)

elif SCENE == "captain":
    L.world_hdri(0.25, rot=math.radians(-30))
    shop_set()
    hanging_lamp(0.4, -0.2, 2.05, light=80)
    CAM = Vector((0.35, -4.1, 1.52))
    cap_loc = (-0.5, -0.78, 0)
    b, cap = lucia(cap_loc, (0.7, -0.15), CAM)
    cap.rotation_euler.z = math.radians(yaw_to(cap_loc, (0.7, -0.15)) * 0.6 + yaw_to(cap_loc, (CAM.x, CAM.y)) * 0.4)
    bpy.context.view_layer.update()
    L.rot(cap, "head", y=12); L.rot(cap, "neck02", y=6)
    C = captain_setup(cap, (CAM - L.local(cap, (-0.07, -0.47, 1.22))).normalized())
    listeners_def = [
        ("Andres", "male", (0.85, -0.82, 0), ("male_casualsuit01", "shoes03"), "short03", "middleage_caucasian_male", 0.55, None, "crossed"),
        ("Sofia", "female", (1.25, -0.12, 0), ("female_casualsuit01", "shoes01"), "bob01", "young_caucasian_female", 0.35, "white", "relaxed"),
        ("Jorge", "male", (0.5, 0.25, 0), ("male_casualsuit05", "shoes02"), "short04", "old_caucasian_male", 0.75, None, "relaxed"),
    ]
    listeners = []
    for i, (name, sex, loc, clothes, hair, skin, age, top, pose) in enumerate(listeners_def):
        bb, rr = person(name, sex, loc, (cap_loc[0] + 0.1, cap_loc[1]), clothes, hair, skin, age=age, top=top)
        if pose == "crossed":
            arm_ik(rr, "R", L.local(rr, (0.12, -0.2, 1.1)), L.local(rr, (-0.2, -0.6, 1.0)))
            arm_ik(rr, "L", L.local(rr, (-0.12, -0.22, 1.13)), L.local(rr, (0.2, -0.6, 1.0)))
        else:
            L.relaxed_arms(rr)
        fingers(rr, "R", 25, 15); fingers(rr, "L", 25, 15)
        listeners.append(rr)
    captain_story(C, listeners)
    L.spot("Key", (-1.6, -2.6, 3.2), 1100, 55, (0.1, -0.35, 1.2), "#FFF2E4", blend=0.85, radius=0.4)
    L.area("Fill", (2.8, -2.6, 1.6), 50, 3, "#E6EEF8", target=(0.2, -0.3, 1.1))
    L.spot("Rim", (1.2, 1.0, 2.6), 500, 50, (0.2, -0.3, 1.5), "#FFC9A8", blend=0.7, radius=0.25)
    L.spot("Rim2", (-1.8, 0.8, 2.4), 380, 45, (-0.7, -0.4, 1.45), "#DCE6F5", blend=0.7, radius=0.2)
    L.spot("Wash", (0.4, -1.2, 3.0), 160, 80, (0.5, 0.9, 1.3), "#FFE2C8", blend=1.0, radius=0.4)
    L.camera(tuple(CAM), (0.3, -0.3, 1.18), 38, focus=(-0.45, -1.1, 1.3), fstop=4.5)

elif SCENE == "bench":
    L.world_hdri(0.22, rot=math.radians(40))
    room()
    top_z = workbench(cx=-0.1)
    workshop_props(top_z, cx=-0.1)
    gear_part((-0.12, -0.5, top_z + 0.012), r=0.07)
    back_shelves(-1.45)
    pegboard(-0.75, 0.85, 1.0, 2.05)
    hanging_lamp(-0.1, -0.4, 1.95, light=80)
    CAM = Vector((0.55, -4.25, 1.5))
    mb, mech = mechanic(loc=(-0.12, 0.02, 0))
    mech.rotation_euler.z = math.radians(18)
    bpy.context.view_layer.update()
    L.rot(mech, "spine02", x=4)
    L.rot(mech, "head", y=20, x=4); L.rot(mech, "neck02", y=8)
    cap_loc = (0.9, -0.5, 0)
    b, cap = lucia(cap_loc, (-0.1, -0.1), CAM)
    cap.rotation_euler.z = math.radians(yaw_to(cap_loc, (-0.1, -0.1)) * 0.7 + yaw_to(cap_loc, (CAM.x, CAM.y)) * 0.3)
    bpy.context.view_layer.update()
    L.rot(cap, "head", y=-10)
    C = captain_setup(cap, (CAM - L.local(cap, (-0.07, -0.47, 1.22))).normalized())
    bench_story(mech, mb, C, top_z)
    L.spot("Key", (-1.2, -2.8, 3.2), 1100, 55, (0.5, -0.45, 1.2), "#FFF2E4", blend=0.85, radius=0.4)
    L.area("Fill", (3.0, -2.6, 1.6), 50, 3, "#E6EEF8", target=(0.5, -0.4, 1.1))
    L.spot("Rim", (0.4, 0.8, 2.6), 520, 50, (0.3, -0.3, 1.5), "#FFC9A8", blend=0.7, radius=0.25)
    L.spot("Rim2", (2.4, 0.4, 2.4), 380, 45, (1.0, -0.6, 1.45), "#DCE6F5", blend=0.7, radius=0.2)
    L.spot("Wash", (0.2, -1.0, 2.9), 90, 75, (0.0, 0.9, 1.5), "#FFE2C8", blend=1.0, radius=0.4)
    L.camera(tuple(CAM), (0.42, -0.35, 1.22), 36, focus=(0.45, -0.3, 1.3), fstop=5.0)

elif SCENE == "counter":
    L.world_hdri(0.25, rot=math.radians(-30))
    shop_set()
    hanging_lamp(1.1, 0.1, 2.05, light=70)
    CAM = Vector((1.5, -2.15, 1.48))
    own_loc = (1.0, 0.71, 0)
    ob, owner = person("Ramon", "male", own_loc, (0.55, -0.35), ("male_casualsuit03", "shoes03"), "short01", "middleage_caucasian_male",
                       age=0.62, weight=0.6, tint=("#B98B63", 0.55))
    L.rot(owner, "spine01", x=6); L.rot(owner, "head", x=-2)
    cap_loc = (0.5, 0.08, 0)
    b, cap = lucia(cap_loc, own_loc, CAM)
    cap.rotation_euler.z = math.radians(yaw_to(cap_loc, own_loc) * 0.7 + yaw_to(cap_loc, (CAM.x, CAM.y)) * 0.3)
    bpy.context.view_layer.update()
    C = captain_setup(cap, (CAM - L.local(cap, (-0.07, -0.47, 1.22))).normalized())
    counter_story(owner, C)
    L.spot("Key", (-0.8, -2.4, 3.2), 1000, 55, (0.8, 0.0, 1.2), "#FFF2E4", blend=0.85, radius=0.4)
    L.area("Fill", (3.0, -2.2, 1.6), 50, 3, "#E6EEF8", target=(0.8, 0.0, 1.1))
    L.spot("Rim", (2.4, 1.3, 2.6), 520, 50, (1.2, 0.7, 1.5), "#FFC9A8", blend=0.7, radius=0.25)
    L.spot("Rim2", (-0.8, 0.6, 2.4), 380, 45, (0.4, 0.0, 1.45), "#DCE6F5", blend=0.7, radius=0.2)
    L.spot("Wash", (0.6, -1.2, 3.0), 150, 80, (0.6, 0.9, 1.3), "#FFE2C8", blend=1.0, radius=0.4)
    L.camera(tuple(CAM), (0.86, 0.36, 1.17), 38, focus=(0.78, 0.4, 1.2), fstop=4.0)


# ------------------------------------------------------------------ camera drift + bake
cam = bpy.context.scene.camera
if SCENE != "pov" and cam.parent is None:
    aim = cam.location + (cam.matrix_world.to_3x3() @ Vector((0, 0, -1))) * 3.0
    rigc = bpy.data.objects.new("CamRig", None); bpy.context.scene.collection.objects.link(rigc); rigc.location = aim
    L.parent_keep([cam], rigc)
    A.reg_obj(rigc, "rotation_euler")
    dy, dz = A.sine(T, 0.3, 1, 0.25), A.sine(T, 1.3, 1)
    STEP.insert(0, lambda t: setattr(rigc, "rotation_euler", (0, R_(dy(t)), R_(dz(t)))))

FRAMES = int(round(T * A.FPS))


def step_all(t, f):
    t_now[0] = t
    for s in STEP:
        s(t)


A.bake(FRAMES, step_all)
sc = bpy.context.scene
print("BAKED", SCENE, FRAMES)

if MODE == "track":
    import json
    from bpy_extras.object_utils import world_to_camera_view
    frames = []
    for f in range(1, FRAMES + 1):
        sc.frame_set(f)
        boxes = []
        for side in ("R", "L"):
            pts = []
            for k in range(1, 6):
                b1 = rig.pose.bones.get(f"finger{k}-1.{side}"); b3 = rig.pose.bones.get(f"finger{k}-3.{side}")
                if b1: pts.append(rig.matrix_world @ b1.head)
                if b3: pts.append(rig.matrix_world @ b3.tail)
            co = [world_to_camera_view(sc, sc.camera, q) for q in pts]
            xs = [c.x for c in co]; ys = [1 - c.y for c in co]; pad = 0.012
            l, r_, t_, b_ = min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad
            boxes.append([round(l * 100, 2), round(t_ * 100, 2), round((r_ - l) * 100, 2), round((b_ - t_) * 100, 2)])
        frames.append(boxes)
    json.dump({"fps": A.FPS, "frames": frames}, open(OUT, "w"))
    print("TRACK", OUT, len(frames))
elif MODE.startswith("keys:"):
    os.makedirs(OUT, exist_ok=True)
    sc.render.use_persistent_data = True
    for i, ts in enumerate(MODE[5:].split(",")):
        f = int(round(float(ts) * A.FPS)) + 1
        sc.frame_set(f)
        sc.render.filepath = os.path.join(OUT, "k_%02d_%s.png" % (i, ts))
        bpy.ops.render.render(write_still=True)
    print("KEYS", OUT)
elif MODE == "anim":
    os.makedirs(OUT, exist_ok=True)
    sc.render.use_persistent_data = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.use_overwrite = False          # resumable: frames already on disk are skipped
    sc.render.use_placeholder = False
    sc.render.filepath = os.path.join(OUT, "f_")
    bpy.ops.render.render(animation=True)
else:
    sc.frame_set(1)
    L.render(OUT)
print("DONE", SCENE)
