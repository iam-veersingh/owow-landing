"""Write 3d/owow_scenes2.py: the figure toolkit from owow_figures.py plus two Captain scenes.
  bench   : a Captain shows the head mount to a mechanic at his workbench (wide, 8:3)
  counter : a Captain talks with a shop owner across the counter (16:9)
Usage after generating: Blender -b --factory-startup -P 3d/owow_scenes2.py -- <bench|counter> <out.png> [width] [samples]
"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, "3d", "owow_figures.py")).read()
cut = src.index('if SCENE in ("worker", "pov"):')
toolkit = src[:cut]

SCENES = r'''
CAPTAIN_ARMS = ((-0.26, -0.16, 1.14), (-0.1, -0.42, 1.24), (0.27, -0.1, 1.16), (0.42, -0.3, 1.2))
CAPTAIN_WRIST = (-0.1, -0.47, 1.25)


def yaw_to(src_xy, dst_xy):
    d = (Vector((dst_xy[0], dst_xy[1], 0)) - Vector((src_xy[0], src_xy[1], 0))).normalized()
    return math.atan2(d.x, -d.y)


def held_mount(cap, CAM):
    """Elastic head mount held in the Captain's hand: strap ring, over-the-top strap, clamp and phone facing the camera."""
    wrist = cap.matrix_world @ Vector(CAPTAIN_WRIST)
    hz = (Vector((CAM.x, CAM.y, wrist.z)) - wrist).normalized()
    ring_c = wrist + Vector((0, 0, 0.05)) + hz * 0.11
    to_cam = (CAM - ring_c).normalized()
    axis = (Vector((0, 0, 1)) * 0.86 + to_cam * 0.52).normalized()
    ring_m = Matrix.Translation(ring_c) @ axis.to_track_quat("Z", "Y").to_matrix().to_4x4()
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=1, depth=0.035, end_fill_type="NOTHING")
    ring = active(); ring.scale = (0.125, 0.138, 1); bpy.ops.object.transform_apply(scale=True)
    s_ = ring.modifiers.new("S", "SOLIDIFY"); s_.thickness = 0.009; give(ring, ORANGE)
    ring.matrix_world = ring_m
    flat_cam = (to_cam - axis * to_cam.dot(axis)).normalized()
    bpy.ops.mesh.primitive_torus_add(major_radius=0.14, minor_radius=0.009, major_segments=96, minor_segments=16)
    top = active()
    tb = bmesh.new(); tb.from_mesh(top.data)
    bmesh.ops.delete(tb, geom=[v for v in tb.verts if v.co.y < -0.004], context="VERTS")
    tb.to_mesh(top.data); tb.free(); give(top, ORANGE)
    sd = axis.cross(flat_cam).normalized()
    top.matrix_world = Matrix.Translation(ring_c) @ Matrix((sd, axis, sd.cross(axis))).transposed().to_4x4()
    rim = ring_c + flat_cam * 0.142
    basis = Matrix((sd, axis, flat_cam)).transposed().to_4x4()
    ph_m = Matrix.Translation(rim + flat_cam * 0.036) @ basis
    bpy.ops.mesh.primitive_cube_add(size=1)
    cl = active(); cl.scale = (0.06, 0.05, 0.034); bpy.ops.object.transform_apply(scale=True); give(cl, PLASTIC)
    cl.matrix_world = Matrix.Translation(rim + flat_cam * 0.012) @ basis
    pm = ph_m @ Matrix.Rotation(math.radians(-14), 4, "X")
    bpy.ops.mesh.primitive_cube_add(size=1)
    ph = active(); ph.scale = (0.2, 0.1, 0.012); bpy.ops.object.transform_apply(scale=True)
    b = ph.modifiers.new("B", "BEVEL"); b.width = 0.007; b.segments = 6; give(ph, TITAN)
    ph.matrix_world = pm
    bpy.ops.mesh.primitive_cube_add(size=1)
    bump = active(); bump.scale = (0.062, 0.034, 0.006); bpy.ops.object.transform_apply(scale=True)
    bv = bump.modifiers.new("B", "BEVEL"); bv.width = 0.008; bv.segments = 6; give(bump, mat("Bump", "#2A2A28", 0.3, 0.4))
    bump.matrix_world = pm @ Matrix.Translation((0.06, 0.028, 0.007))
    for x in (0.06, 0.037):
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.012, depth=0.006)
        l = active(); give(l, GLASS); l.matrix_world = pm @ Matrix.Translation((x, 0.028, 0.011))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.005)
    led = active(); give(led, GLOW); led.matrix_world = pm @ Matrix.Translation((0.088, 0.028, 0.011))
    return ring_c


def captain(pos, CAM, face_xy, cam_share=0.42, head_yaw=-18):
    yaw = yaw_to(pos, face_xy) * (1 - cam_share) + yaw_to(pos, (CAM.x, CAM.y)) * cam_share
    cap, _ = figure("C", (pos[0], pos[1], 0), yaw, ORANGE, mat("CPants", "#1F2022", 0.75), arms=CAPTAIN_ARMS,
                    head_pitch=math.radians(2), legs="relaxed", hair=HAIR_D, hair_style="crop", head_yaw=math.radians(head_yaw))
    bpy.context.view_layer.update()
    return held_mount(cap, CAM)


def bench_set():
    BZ = 0.92
    box((2.1, 0.8, 0.06), (0, -0.62, BZ), TOP, 0.01)
    for x in (-1.0, 1.0):
        for y in (-0.97, -0.28):
            box((0.06, 0.06, 0.9), (x, y, 0.45), WOOD, 0.005)
    box((2.0, 0.66, 0.03), (0, -0.62, 0.25), WOOD, 0.005)
    tz = BZ + 0.03
    gear((-0.2, -0.66, tz + 0.02))
    box((0.04, 0.3, 0.015), (0.18, -0.6, tz + 0.008), ORANGE, 0.005, rot=(0, 0, math.radians(28)))
    screwdriver((-0.62, -0.74, tz + 0.016), math.radians(-18), ORANGE)
    screwdriver((0.42, -0.84, tz + 0.016), math.radians(200), PLASTIC)
    box((0.22, 0.14, 0.035), (-0.5, -0.42, tz + 0.018), mat("Tray", "#3B3B38", 0.5), 0.006)
    for i in range(6):
        cyl(0.011, 0.012, (-0.56 + (i % 3) * 0.05, -0.44 + (i // 3) * 0.04, tz + 0.04), TITAN, verts=6)
    box((0.36, 0.22, 0.16), (-0.8, -0.5, tz + 0.08), mat("Toolbox", "#B23A14", 0.5), 0.012)
    box((0.372, 0.232, 0.014), (-0.8, -0.5, tz + 0.135), mat("Lid", "#8E2C0F", 0.5), 0.004)
    box((3.2, 0.03, 1.3), (0.2, 0.6, 1.6), SHELF, 0.0)
    for i, x in enumerate((-1.25, -1.0, -0.78, 0.3, 0.52, 0.75, 0.92, 1.35, 1.58)):
        h = 0.22 + 0.07 * (i % 3)
        box((0.03, 0.012, h), (x, 0.57, 1.75 - h / 2), STEEL, 0.004)
        if i % 2 == 0:
            box((0.05, 0.02, 0.09), (x, 0.565, 1.75 - h - 0.04), ORANGE if i % 4 == 0 else PLASTIC, 0.008)
    return tz


def shop_set():
    box((1.6, 0.62, 0.95), (1.2, 0.95, 0.475), mat("Counter", "#4A4440", 0.6), 0.015)
    box((1.62, 0.64, 0.04), (1.2, 0.95, 0.97), TOP, 0.01)
    box((0.3, 0.24, 0.16), (1.72, 0.95, 1.07), PLASTIC, 0.02)
    box((0.26, 0.02, 0.12), (1.72, 0.87, 1.2), mat("Screen", "#242422", 0.3), 0.01, rot=(math.radians(-15), 0, 0))
    box((0.34, 0.22, 0.14), (0.7, 0.98, 1.06), BOX1, 0.008)
    for z in (0.9, 1.4, 1.9):
        box((3.2, 0.35, 0.03), (0.7, 2.0, z), SHELF, 0.005)
    random.seed(11)
    for z in (0.92, 1.42, 1.92):
        x = -0.85
        while x < 2.2:
            w = random.uniform(0.12, 0.28); h = random.uniform(0.14, 0.3)
            box((w, 0.25, h), (x + w / 2, 2.0, z + h / 2 + 0.015), random.choice((BOX1, BOX2, SHELF, BOX1)), 0.006)
            x += w + random.uniform(0.02, 0.08)
    box((0.06, 0.4, 2.1), (-0.9, 2.0, 1.05), SHELF, 0); box((0.06, 0.4, 2.1), (2.3, 2.0, 1.05), SHELF, 0)


def lights(center):
    cx, cy = center
    area("Key", (cx - 2.6, cy - 4.0, 4.2), 1000, 4, target=(cx, cy, 1.1))
    area("Fill", (cx + 4.0, cy - 2.6, 1.8), 260, 5, "#F3F1EC", target=(cx, cy, 1.1))
    area("Rim", (cx + 1.8, cy + 3.4, 3.4), 850, 3, "#FFD9C4", target=(cx, cy + 0.3, 1.3))
    area("Rim2", (cx - 3.4, cy + 2.8, 2.6), 650, 3, "#E9EEF8", target=(cx, cy + 0.2, 1.3))


if SCENE == "bench":
    sc.render.resolution_y = int(W * 0.375)
    tz = bench_set()
    CAM = Vector((0.6, -4.9, 1.5))
    cap_pos = (1.42, -0.78)
    mech_pos = (-0.2, 0.06)
    # mechanic: one hand on the gear, turning to look at the Captain
    figure("M", (mech_pos[0], mech_pos[1], 0), math.radians(8), mat("MShirt", "#39414B", 0.7, sheen=0.3), mat("MPants", "#1F2022", 0.75),
           arms=((-0.26, -0.14, 1.16), (-0.14, -0.5, 1.0), (0.27, -0.12, 1.14), (0.3, -0.3, 1.02)),
           head_pitch=math.radians(-4), hair=HAIR_B, hair_style="full", head_yaw=math.radians(46))
    ring_c = captain(cap_pos, CAM, (mech_pos[0] + 0.3, mech_pos[1] - 0.4), cam_share=0.4, head_yaw=-24)
    lights((0.6, -0.4))
    area("Spot", (1.1, -1.8, 3.0), 260, 1.2, "#FFF1E6", target=(0.9, -0.5, 1.2))
    camera(tuple(CAM), (0.34, -0.4, 1.18), 34, focus=tuple(ring_c), fstop=6.3)

elif SCENE == "counter":
    sc.render.resolution_y = int(W * 0.5625)
    shop_set()
    CAM = Vector((0.85, -3.3, 1.5))
    owner_pos = (1.35, 1.48)
    # shop owner behind the counter, hands resting on it, facing the Captain
    figure("O", (owner_pos[0], owner_pos[1], 0), yaw_to(owner_pos, (0.3, 0.1)), mat("OShirt", "#C8B79E", 0.7, sheen=0.3),
           mat("OPants", "#2B2A28", 0.75), arms=((-0.24, -0.14, 1.14), (-0.16, -0.44, 1.02), (0.24, -0.14, 1.14), (0.16, -0.44, 1.02)),
           head_pitch=math.radians(-4), hair=HAIR_G, hair_style="crop", height=1.02)
    ring_c = captain((0.22, 0.32), CAM, owner_pos, cam_share=0.45, head_yaw=-14)
    lights((0.7, 0.7))
    area("Spot", (0.4, -1.0, 3.0), 240, 1.2, "#FFF1E6", target=(0.5, 0.4, 1.2))
    camera(tuple(CAM), (0.86, 0.75, 1.2), 34, focus=tuple(ring_c), fstop=5.6)

sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("DONE", SCENE)
'''
open(os.path.join(ROOT, "3d", "owow_scenes2.py"), "w").write(toolkit + SCENES)
print("ok")
