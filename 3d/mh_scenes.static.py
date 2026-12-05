"""Realistic O'WOW scenes (MakeHuman people + Poly Haven props).
Usage: Blender -b --factory-startup -P 3d/mh_scenes.py -- <scene> <out.png> [width] [samples]
scenes: worker, pov, studio, captain, bench, counter
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mh_lib as L
import bpy
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SCENE = argv[0] if argv else "worker"
OUT = argv[1] if len(argv) > 1 else f"/tmp/{SCENE}.png"
W = int(argv[2]) if len(argv) > 2 else 960
SAMPLES = int(argv[3]) if len(argv) > 3 else 32
TEX = os.path.join(L.HERE, "tex")

ASPECT = {"headtest": 0.8, "worker": 0.625, "pov": 0.5625, "studio": 1.25, "captain": 0.625, "bench": 0.375, "counter": 0.5625}[SCENE]
L.reset_scene(W, ASPECT, SAMPLES)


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


def gear_part(loc, r=0.06, mat=None):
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
    hole = L.cylinder("GearHole", r * 0.12, 0.036, L.pbr("Dark", "#0C0C0C", rough=0.6)); hole.location = loc
    L.give(g, mat)
    return g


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


def workshop_props(top_z, cx=0.0, cy=-0.55):
    tb, _ = L.prop("metal_toolbox", (cx - 0.62, cy + 0.12, top_z), rot_z=math.radians(8))
    L.prop("combination_wrench", (cx - 0.33, cy - 0.12, top_z + 0.006), rot_z=math.radians(62))
    L.prop("screwdrivers_02", (cx + 0.55, cy - 0.06, top_z + 0.014), rot_z=math.radians(-24))
    L.prop("pliers", (cx + 0.36, cy + 0.14, top_z + 0.009), rot=(math.radians(90), 0, math.radians(40)))
    L.prop("cross_pein_hammer", (cx - 0.25, cy + 0.2, top_z + 0.012), rot=(math.radians(90), 0, math.radians(-70)))
    # parts tray
    tray = L.pbr("Tray", "#2D2E30", rough=0.5, metal=0.3)
    L.box((0.2, 0.13, 0.03), (cx - 0.12, cy + 0.2, top_z + 0.015), tray, bevel=0.003)
    nut = L.pbr("Nut", "#A4A29D", rough=0.3, metal=1.0)
    random.seed(3)
    for i in range(9):
        o = L.cylinder("Nut", 0.007, 0.006, nut, verts=6)
        o.location = (cx - 0.19 + (i % 3) * 0.06 + random.uniform(-0.01, 0.01), cy + 0.17 + (i // 3) * 0.03, top_z + 0.034)


def back_shelves(x, wall_y=0.95, rot=0.0):
    root, objs = L.prop("steel_frame_shelves_02", (x, wall_y - 0.27, 0), rot_z=rot)
    mn, mx = L.bounds(objs)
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
    """Heights of upward-facing surfaces under (x, y), found by casting rays down."""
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
        root, objs = L.prop("wooden_display_shelves_01", (x, wall_y - 0.2, 0), rot_z=math.radians(90))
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
    # counter with register
    wood = L.tex_material("Counter", os.path.join(TEX, "benchwood"), scale=(1 / 0.95, 1 / 0.18, 1 / 0.18), box=True, rough_mult=0.85)
    paint = L.pbr("CounterPaint", "#2E3A36", rough=0.55)
    L.box((1.5, 0.6, 0.9), (1.45, 0.2, 0.45), paint, bevel=0.006, name="CounterBody")
    L.box((1.56, 0.66, 0.04), (1.45, 0.2, 0.92), wood, bevel=0.004, name="CounterTop")
    L.prop("CashRegister_01", (1.85, 0.25, 0.94), rot_z=math.radians(200), scale=0.75)
    L.prop("potted_plant_01", (-1.0, 0.55, 0), rot_z=math.radians(30), scale=0.95)
    return units


def captain_pose(rig, mount_toward, look=None):
    """Right hand holds the head mount out, left hand open toward the listeners."""
    L.rot(rig, "spine01", x=2)
    arm_ik(rig, "R", L.local(rig, (-0.1, -0.36, 1.17)), L.local(rig, (-0.55, 0.15, 0.95)))
    arm_ik(rig, "L", L.local(rig, (0.3, -0.26, 1.03)), L.local(rig, (0.6, 0.2, 0.9)))
    fingers(rig, "R", 40, 30); fingers(rig, "L", 8, 6)
    L.rot(rig, "wrist.L", x=10, z=-25)
    bpy.context.view_layer.update()
    c = L.local(rig, (-0.07, -0.47, 1.22))
    L.held_mount(c, mount_toward)


# ------------------------------------------------------------------ people
def mechanic(name="Mateo", loc=(0, 0.06, 0), yaw=0):
    body, rig = L.human(name, sex="male", age=0.5, weight=0.55, muscle=0.6, height=0.55, race=(0.25, 0.5, 0.25),
                        skin="young_caucasian_male2", hair="short01", eyebrows="eyebrow006", clothes=("male_worksuit01", "shoes02"))
    L.tint_skin(body, "#C2916A", 0.6)
    L.brown_eyes(rig)
    L.place(rig, loc, yaw)
    return body, rig


def captain(name="Lucia", loc=(0, 0, 0), yaw=0):
    body, rig = L.human(name, sex="female", age=0.4, weight=0.48, muscle=0.5, height=0.5, race=(0.2, 0.55, 0.25),
                        skin="young_caucasian_female", hair="ponytail01", eyebrows="eyebrow010", clothes=("female_casualsuit01", "shoes01"))
    recolor_top(rig, "orange")
    L.tint_skin(body, "#CFA27C", 0.5)
    L.brown_eyes(rig)
    L.place(rig, loc, yaw)
    return body, rig


# ================================================================== scenes
def worker_set():
    L.world_hdri(0.2, rot=math.radians(40))
    room()
    top_z = workbench()
    workshop_props(top_z)
    gear_part((0.05, -0.47, top_z + 0.012), r=0.07)
    L.prop("adjustable_wrench", (-0.1, -0.5, top_z + 0.008), rot=(math.radians(90), 0, math.radians(-35)))
    back_shelves(-1.05)
    pegboard(-0.35, 1.25, 1.0, 2.05)
    hanging_lamp(0.15, -0.4, 1.95, light=90)
    body, rig = mechanic(loc=(0.02, 0.1, 0))
    # pose: lean in, look down at the hands on the gear
    L.rot(rig, "spine03", x=6); L.rot(rig, "spine02", x=10); L.rot(rig, "spine01", x=10)
    L.rot(rig, "neck02", x=8); L.rot(rig, "head", x=14)
    arm_ik(rig, "R", (-0.07, -0.4, top_z + 0.075), (-0.6, 0.65, 0.95))
    arm_ik(rig, "L", (0.15, -0.42, top_z + 0.075), (0.6, 0.65, 0.95))
    L.rot(rig, "wrist.R", x=-20, z=10); L.rot(rig, "wrist.L", x=-20, z=-10)
    fingers(rig, "R", 25, 12); fingers(rig, "L", 25, 12)
    bpy.context.view_layer.update()
    eyes = child(rig, "high-poly")
    before = set(bpy.data.objects)
    lens, axis = L.headmount(rig, body, eyes, tilt=14, phone_down=26)
    gear = [o for o in bpy.data.objects if o not in before]
    return body, rig, lens, axis, gear, top_z


if SCENE == "worker":
    body, rig, lens, axis, gear, top_z = worker_set()
    L.spot("Key", (-1.5, -2.0, 3.1), 900, 48, (0.05, -0.35, 1.15), "#FFF2E4", blend=0.85, radius=0.35)
    L.area("Fill", (2.6, -2.4, 1.4), 30, 3, "#E6EEF8", target=(0, -0.3, 1.1))
    L.spot("Rim", (1.3, 0.75, 2.5), 420, 40, (0.02, 0.05, 1.45), "#FFC9A8", blend=0.7, radius=0.2)
    L.spot("Kick", (-1.4, 0.7, 1.9), 180, 45, (0.0, 0.05, 1.3), "#DCE6F5", blend=0.7, radius=0.2)
    L.spot("Wash", (0.6, -1.0, 2.9), 90, 70, (0.4, 0.9, 1.5), "#FFE2C8", blend=1.0, radius=0.4)
    L.camera((1.38, -2.15, 1.6), (0.07, -0.25, 1.22), 46, focus=(0.05, -0.5, 1.0), fstop=2.8)

elif SCENE == "pov":
    body, rig, lens, axis, gear, top_z = worker_set()
    for o in gear:
        o.visible_camera = False
    L.spot("Key", (-0.9, -1.4, 2.9), 700, 55, (0.05, -0.45, 0.95), "#FFF2E4", blend=0.9, radius=0.35)
    L.area("Fill", (1.6, -1.6, 1.8), 60, 2, "#E6EEF8", target=(0, -0.45, 0.95))
    tgt = Vector((0.05, -0.47, top_z))
    L.camera(tuple(lens + axis * 0.01), tuple(tgt), 18, focus=tuple(tgt), fstop=4.0)

elif SCENE == "studio":
    L.world_hdri(0.25)
    sweep = L.pbr("Sweep", "#1C1B1A", rough=0.7)
    L.plane((12, 12), (0, 0, 0), sweep, name="Floor"); L.plane((12, 6), (0, 1.2, 3), sweep, rot=(math.radians(90), 0, 0), name="Back")
    body, rig = mechanic(loc=(0, 0, 0))
    L.rot(rig, "spine02", x=6); L.rot(rig, "neck02", x=8); L.rot(rig, "head", x=16)
    gear_part((0.04, -0.34, 1.16), r=0.07)
    arm_ik(rig, "R", (-0.08, -0.3, 1.19), (-0.6, 0.2, 0.9))
    arm_ik(rig, "L", (0.16, -0.3, 1.19), (0.6, 0.2, 0.9))
    fingers(rig, "R", 35, 15); fingers(rig, "L", 35, 15)
    bpy.context.view_layer.update()
    L.headmount(rig, body, child(rig, "high-poly"), tilt=14, phone_down=28)
    L.spot("Key", (-1.3, -1.6, 2.6), 650, 40, (0.0, -0.1, 1.45), "#FFF2E4", blend=0.85, radius=0.4)
    L.spot("Rim", (1.0, 0.9, 2.3), 500, 40, (0.0, 0.0, 1.5), "#FFC9A8", blend=0.7, radius=0.2)
    L.spot("Rim2", (-1.0, 0.9, 2.1), 260, 40, (0.0, 0.0, 1.45), "#DCE6F5", blend=0.7, radius=0.2)
    L.area("Fill", (1.4, -1.6, 1.4), 40, 2, target=(0, 0, 1.4))
    L.camera((-0.6, -1.3, 1.46), (0.02, -0.1, 1.34), 50, focus=(0.0, -0.18, 1.45), fstop=3.2)

elif SCENE == "captain":
    L.world_hdri(0.25, rot=math.radians(-30))
    shop_set()
    hanging_lamp(0.4, -0.2, 2.05, light=80)
    CAM = Vector((0.35, -4.1, 1.52))
    cap_loc = (-0.5, -0.78, 0)
    b, cap = person("Lucia", "female", cap_loc, (0.7, -0.15), ("female_casualsuit01", "shoes01"), "ponytail01", "young_caucasian_female",
                    age=0.38, top="orange", tint=("#CFA27C", 0.5), brows="eyebrow010")
    # turn her partly to camera
    cap.rotation_euler.z = math.radians(yaw_to(cap_loc, (0.7, -0.15)) * 0.6 + yaw_to(cap_loc, (CAM.x, CAM.y)) * 0.4)
    bpy.context.view_layer.update()
    captain_pose(cap, (CAM - L.local(cap, (-0.07, -0.47, 1.22))).normalized())
    L.rot(cap, "head", y=12); L.rot(cap, "neck02", y=6)
    listeners = [
        ("Andres", "male", (0.85, -0.82, 0), ("male_casualsuit01", "shoes03"), "short03", "middleage_caucasian_male", 0.55, None, "crossed"),
        ("Sofia", "female", (1.25, -0.12, 0), ("female_casualsuit01", "shoes01"), "bob01", "young_caucasian_female", 0.35, "white", "relaxed"),
        ("Jorge", "male", (0.5, 0.25, 0), ("male_casualsuit05", "shoes02"), "short04", "old_caucasian_male", 0.75, None, "relaxed"),
    ]
    for name, sex, loc, clothes, hair, skin, age, top, pose in listeners:
        bb, rr = person(name, sex, loc, (cap_loc[0] + 0.1, cap_loc[1]), clothes, hair, skin, age=age, top=top)
        if pose == "crossed":
            arm_ik(rr, "R", L.local(rr, (0.12, -0.2, 1.1)), L.local(rr, (-0.2, -0.6, 1.0)))
            arm_ik(rr, "L", L.local(rr, (-0.12, -0.22, 1.13)), L.local(rr, (0.2, -0.6, 1.0)))
        else:
            L.relaxed_arms(rr)
        fingers(rr, "R", 25, 15); fingers(rr, "L", 25, 15)
        L.rot(rr, "head", x=-3)
    L.spot("Key", (-1.6, -2.6, 3.2), 1100, 55, (0.1, -0.35, 1.2), "#FFF2E4", blend=0.85, radius=0.4)
    L.area("Fill", (2.8, -2.6, 1.6), 50, 3, "#E6EEF8", target=(0.2, -0.3, 1.1))
    L.spot("Rim", (1.2, 1.0, 2.6), 500, 50, (0.2, -0.3, 1.5), "#FFC9A8", blend=0.7, radius=0.25)
    L.spot("Rim2", (-1.8, 0.8, 2.4), 380, 45, (-0.7, -0.4, 1.45), "#DCE6F5", blend=0.7, radius=0.2)
    L.spot("Wash", (0.4, -1.2, 3.0), 160, 80, (0.5, 0.9, 1.3), "#FFE2C8", blend=1.0, radius=0.4)
    L.camera(tuple(CAM), (0.3, -0.3, 1.14), 38, focus=(-0.45, -1.1, 1.2), fstop=4.5)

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
    mb, mech = mechanic(loc=(-0.12, 0.1, 0))
    mech.rotation_euler.z = math.radians(18)
    bpy.context.view_layer.update()
    L.rot(mech, "spine02", x=4)
    arm_ik(mech, "R", L.local(mech, (-0.14, -0.42, top_z + 0.07)), L.local(mech, (-0.6, 0.5, 0.9)))
    arm_ik(mech, "L", L.local(mech, (0.24, -0.3, 1.0)), L.local(mech, (0.6, 0.4, 0.8)))
    fingers(mech, "R", 25, 12); fingers(mech, "L", 15, 10)
    L.rot(mech, "head", y=30, x=4); L.rot(mech, "neck02", y=12)
    cap_loc = (1.25, -0.82, 0)
    b, cap = person("Lucia", "female", cap_loc, (-0.1, -0.2), ("female_casualsuit01", "shoes01"), "ponytail01", "young_caucasian_female",
                    age=0.38, top="orange", tint=("#CFA27C", 0.5), brows="eyebrow010")
    cap.rotation_euler.z = math.radians(yaw_to(cap_loc, (-0.1, -0.2)) * 0.62 + yaw_to(cap_loc, (CAM.x, CAM.y)) * 0.38)
    bpy.context.view_layer.update()
    captain_pose(cap, (CAM - L.local(cap, (-0.07, -0.47, 1.22))).normalized())
    L.rot(cap, "head", y=-16)
    L.spot("Key", (-1.2, -2.8, 3.2), 1100, 55, (0.5, -0.45, 1.2), "#FFF2E4", blend=0.85, radius=0.4)
    L.area("Fill", (3.0, -2.6, 1.6), 50, 3, "#E6EEF8", target=(0.5, -0.4, 1.1))
    L.spot("Rim", (0.4, 0.8, 2.6), 520, 50, (0.3, -0.3, 1.5), "#FFC9A8", blend=0.7, radius=0.25)
    L.spot("Rim2", (2.4, 0.4, 2.4), 380, 45, (1.2, -0.8, 1.45), "#DCE6F5", blend=0.7, radius=0.2)
    L.spot("Wash", (0.2, -1.0, 2.9), 90, 75, (0.0, 0.9, 1.5), "#FFE2C8", blend=1.0, radius=0.4)
    L.camera(tuple(CAM), (0.5, -0.4, 1.2), 36, focus=(1.0, -0.8, 1.25), fstop=5.0)

elif SCENE == "counter":
    L.world_hdri(0.25, rot=math.radians(-30))
    shop_set()
    hanging_lamp(1.3, 0.1, 2.05, light=70)
    CAM = Vector((0.75, -3.45, 1.5))
    ob, owner = person("Ramon", "male", (1.4, 0.72, 0), (0.45, -0.25), ("male_casualsuit03", "shoes03"), "short01", "middleage_caucasian_male",
                       age=0.62, weight=0.6, tint=("#B98B63", 0.55))
    arm_ik(owner, "R", L.local(owner, (-0.18, -0.42, 0.99)), L.local(owner, (-0.55, 0.2, 0.9)))
    arm_ik(owner, "L", L.local(owner, (0.18, -0.42, 0.99)), L.local(owner, (0.55, 0.2, 0.9)))
    fingers(owner, "R", 12, 8); fingers(owner, "L", 12, 8)
    L.rot(owner, "spine01", x=6); L.rot(owner, "head", x=-2)
    cap_loc = (0.3, -0.38, 0)
    b, cap = person("Lucia", "female", cap_loc, (1.4, 0.72), ("female_casualsuit01", "shoes01"), "ponytail01", "young_caucasian_female",
                    age=0.38, top="orange", tint=("#CFA27C", 0.5), brows="eyebrow010")
    cap.rotation_euler.z = math.radians(yaw_to(cap_loc, (1.4, 0.72)) * 0.55 + yaw_to(cap_loc, (CAM.x, CAM.y)) * 0.45)
    bpy.context.view_layer.update()
    captain_pose(cap, (CAM - L.local(cap, (-0.07, -0.47, 1.22))).normalized())
    L.rot(cap, "head", y=14)
    L.spot("Key", (-0.8, -2.4, 3.2), 1000, 55, (0.8, 0.0, 1.2), "#FFF2E4", blend=0.85, radius=0.4)
    L.area("Fill", (3.0, -2.2, 1.6), 50, 3, "#E6EEF8", target=(0.8, 0.0, 1.1))
    L.spot("Rim", (2.4, 1.3, 2.6), 520, 50, (1.4, 0.7, 1.5), "#FFC9A8", blend=0.7, radius=0.25)
    L.spot("Rim2", (-0.8, 0.6, 2.4), 380, 45, (0.3, -0.4, 1.45), "#DCE6F5", blend=0.7, radius=0.2)
    L.spot("Wash", (0.6, -1.2, 3.0), 150, 80, (0.6, 0.9, 1.3), "#FFE2C8", blend=1.0, radius=0.4)
    L.camera(tuple(CAM), (0.85, 0.15, 1.18), 36, focus=(0.4, -0.5, 1.25), fstop=5.0)

elif SCENE == "headtest":
    L.world_hdri(0.5)
    room()
    body, rig = mechanic(loc=(0, 0, 0))
    L.rot(rig, "head", x=18)
    bpy.context.view_layer.update()
    L.headmount(rig, body, child(rig, "high-poly"), tilt=14, phone_down=30)
    L.area("Key", (-1.2, -1.6, 2.4), 260, 1.2, target=(0, 0, 1.6))
    L.area("Rim", (1.0, 0.8, 2.2), 200, 1.0, "#FFD7BE", target=(0, 0, 1.6))
    L.camera((0.55, -0.75, 1.72), (0.0, -0.05, 1.6), 60, focus=(0.0, -0.12, 1.62), fstop=4)

L.render(OUT)
print("DONE", SCENE)
