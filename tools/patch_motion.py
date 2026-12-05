"""Add looping motion to the realistic scenes (3d/mh_scenes.py)."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, "3d", "mh_scenes.py")
s = open(p).read()
W = L_ = None

R = [
# --- args: optional frame count -> animation mode (OUT is then a folder of PNG frames)
('SAMPLES = int(argv[3]) if len(argv) > 3 else 32\n',
 'SAMPLES = int(argv[3]) if len(argv) > 3 else 32\nFRAMES = int(argv[4]) if len(argv) > 4 else 0\nwv = L.wave\n'),
# --- gear on a pivot so hands can turn it
('''    L.give(g, mat)
    return g
''', '''    L.give(g, mat)
    pivot = bpy.data.objects.new("GearPivot", None); bpy.context.scene.collection.objects.link(pivot); pivot.location = loc
    for o in (g, hub, hole):
        o.parent = pivot; o.location = (0, 0, 0)
    return pivot
'''),
# --- Captain pose: return IK targets, mount follows the right hand
('''    L.rot(rig, "spine01", x=2)
    arm_ik(rig, "R", L.local(rig, (-0.1, -0.36, 1.17)), L.local(rig, (-0.55, 0.15, 0.95)))
    arm_ik(rig, "L", L.local(rig, (0.3, -0.26, 1.03)), L.local(rig, (0.6, 0.2, 0.9)))''',
 '''    L.rot(rig, "spine01", x=2)
    tR = arm_ik(rig, "R", L.local(rig, (-0.1, -0.36, 1.17)), L.local(rig, (-0.55, 0.15, 0.95)))
    tL = arm_ik(rig, "L", L.local(rig, (0.3, -0.26, 1.03)), L.local(rig, (0.6, 0.2, 0.9)))'''),
('''    c = L.local(rig, (-0.07, -0.47, 1.22))
    L.held_mount(c, mount_toward)
''', '''    c = L.local(rig, (-0.07, -0.47, 1.22))
    before = set(bpy.data.objects)
    L.held_mount(c, mount_toward)
    L.parent_bone([o for o in bpy.data.objects if o not in before], rig, "wrist.R")
    return tR, tL


def captain_motion(rig, tR, tL, look=9.0):
    """Talking: the free hand gestures, the mount hand presents, head looks across the group and nods."""
    L.move(tL, lambda t: (wv(t, 0.012, 2, 0.1), wv(t, 0.02, 2), wv(t, 0.035, 2, 0.15)))
    L.sway(rig, "wrist.L", lambda t: (wv(t, 6, 2, 0.2), 0, wv(t, 10, 2)))
    L.move(tR, lambda t: (wv(t, 0.01, 1, 0.3), wv(t, 0.008, 1), wv(t, 0.014, 1, 0.3)))
    L.sway(rig, "head", lambda t: (wv(t, 2.0, 2, 0.05), wv(t, look, 1), 0))
    L.sway(rig, "neck02", lambda t: (0, wv(t, look * 0.4, 1), 0))
    L.sway(rig, "spine02", lambda t: (wv(t, 0.8, 1), 0, 0))
    L.sway(rig, "spine01", lambda t: (0, 0, wv(t, 1.4, 1, 0.5)))


def idle_motion(rig, i=0, nod=0.0, tilt=0.0, look=0.0, arms=()):
    """Breathing and small weight shifts, with optional nod / head tilt / glance."""
    ph = i * 0.27
    L.sway(rig, "spine02", lambda t: (wv(t, 0.9, 1, ph), 0, 0))
    L.sway(rig, "spine01", lambda t: (0, 0, wv(t, 1.2, 1, ph + 0.4)))
    L.sway(rig, "head", lambda t: (wv(t, nod, 2, ph), wv(t, look, 1, ph + 0.2), wv(t, tilt, 1, ph + 0.1)))
    for a in arms:
        L.move(a, lambda t: (0, wv(t, 0.008, 1, ph), wv(t, 0.006, 1, ph + 0.25)))


def hands_on_gear_motion(rig, pivot, turn=11.0):
    """Turning the gear back and forth; the hands are children of the gear pivot so they follow it."""
    L.turn(pivot, lambda t: (0, 0, wv(t, turn, 2)))
    L.sway(rig, "head", lambda t: (wv(t, 1.6, 2, 0.1), wv(t, 2.5, 1, 0.25), 0))
    L.sway(rig, "spine02", lambda t: (wv(t, 0.8, 1), 0, 0))
    L.sway(rig, "spine01", lambda t: (0, 0, wv(t, 1.0, 1, 0.3)))
'''),
# --- worker set: keep targets + pivot, hands ride the gear, mount follows the head
('''    gear_part((0.05, -0.47, top_z + 0.012), r=0.07)
    L.prop("adjustable_wrench", (-0.1, -0.5, top_z + 0.008), rot=(math.radians(90), 0, math.radians(-35)))''',
 '''    pivot = gear_part((0.05, -0.47, top_z + 0.012), r=0.07)
    L.prop("adjustable_wrench", (-0.1, -0.5, top_z + 0.008), rot=(math.radians(90), 0, math.radians(-35)))'''),
('''    arm_ik(rig, "R", (-0.07, -0.4, top_z + 0.075), (-0.6, 0.65, 0.95))
    arm_ik(rig, "L", (0.15, -0.42, top_z + 0.075), (0.6, 0.65, 0.95))
    L.rot(rig, "wrist.R", x=-20, z=10); L.rot(rig, "wrist.L", x=-20, z=-10)''',
 '''    tR = arm_ik(rig, "R", (-0.07, -0.4, top_z + 0.075), (-0.6, 0.65, 0.95))
    tL = arm_ik(rig, "L", (0.15, -0.42, top_z + 0.075), (0.6, 0.65, 0.95))
    L.parent_keep([tR, tL], pivot)
    L.rot(rig, "wrist.R", x=-20, z=10); L.rot(rig, "wrist.L", x=-20, z=-10)'''),
('''    lens, axis = L.headmount(rig, body, eyes, tilt=14, phone_down=26)
    gear = [o for o in bpy.data.objects if o not in before]
    return body, rig, lens, axis, gear, top_z''',
 '''    lens, axis = L.headmount(rig, body, eyes, tilt=14, phone_down=26)
    gear = [o for o in bpy.data.objects if o not in before]
    L.parent_bone(gear, rig, "head")
    hands_on_gear_motion(rig, pivot)
    return body, rig, lens, axis, gear, top_z'''),
# --- pov camera rides the wearer's head
('''    L.camera(tuple(lens + axis * 0.01), tuple(tgt), 18, focus=tuple(tgt), fstop=4.0)''',
 '''    cam = L.camera(tuple(lens + axis * 0.01), tuple(tgt), 18, focus=tuple(tgt), fstop=4.0)
    L.parent_bone([cam], rig, "head")'''),
# --- studio
('''    gear_part((0.04, -0.34, 1.16), r=0.07)
    arm_ik(rig, "R", (-0.08, -0.3, 1.19), (-0.6, 0.2, 0.9))
    arm_ik(rig, "L", (0.16, -0.3, 1.19), (0.6, 0.2, 0.9))
    fingers(rig, "R", 35, 15); fingers(rig, "L", 35, 15)
    bpy.context.view_layer.update()
    L.headmount(rig, body, child(rig, "high-poly"), tilt=14, phone_down=28)''',
 '''    pivot = gear_part((0.04, -0.34, 1.16), r=0.07)
    tR = arm_ik(rig, "R", (-0.08, -0.3, 1.19), (-0.6, 0.2, 0.9))
    tL = arm_ik(rig, "L", (0.16, -0.3, 1.19), (0.6, 0.2, 0.9))
    L.parent_keep([tR, tL], pivot)
    fingers(rig, "R", 35, 15); fingers(rig, "L", 35, 15)
    bpy.context.view_layer.update()
    before = set(bpy.data.objects)
    L.headmount(rig, body, child(rig, "high-poly"), tilt=14, phone_down=28)
    L.parent_bone([o for o in bpy.data.objects if o not in before], rig, "head")
    hands_on_gear_motion(rig, pivot, turn=14.0)'''),
# --- captain scene
('''    captain_pose(cap, (CAM - L.local(cap, (-0.07, -0.47, 1.22))).normalized())
    L.rot(cap, "head", y=12); L.rot(cap, "neck02", y=6)''',
 '''    tR, tL = captain_pose(cap, (CAM - L.local(cap, (-0.07, -0.47, 1.22))).normalized())
    L.rot(cap, "head", y=12); L.rot(cap, "neck02", y=6)
    captain_motion(cap, tR, tL, look=10)'''),
('''    for name, sex, loc, clothes, hair, skin, age, top, pose in listeners:
        bb, rr = person(name, sex, loc, (cap_loc[0] + 0.1, cap_loc[1]), clothes, hair, skin, age=age, top=top)
        if pose == "crossed":
            arm_ik(rr, "R", L.local(rr, (0.12, -0.2, 1.1)), L.local(rr, (-0.2, -0.6, 1.0)))
            arm_ik(rr, "L", L.local(rr, (-0.12, -0.22, 1.13)), L.local(rr, (0.2, -0.6, 1.0)))
        else:
            L.relaxed_arms(rr)
        fingers(rr, "R", 25, 15); fingers(rr, "L", 25, 15)
        L.rot(rr, "head", x=-3)''',
 '''    for i, (name, sex, loc, clothes, hair, skin, age, top, pose) in enumerate(listeners):
        bb, rr = person(name, sex, loc, (cap_loc[0] + 0.1, cap_loc[1]), clothes, hair, skin, age=age, top=top)
        arms = ()
        if pose == "crossed":
            arm_ik(rr, "R", L.local(rr, (0.12, -0.2, 1.1)), L.local(rr, (-0.2, -0.6, 1.0)))
            arm_ik(rr, "L", L.local(rr, (-0.12, -0.22, 1.13)), L.local(rr, (0.2, -0.6, 1.0)))
        else:
            arms = L.relaxed_arms(rr)
        fingers(rr, "R", 25, 15); fingers(rr, "L", 25, 15)
        L.rot(rr, "head", x=-3)
        idle_motion(rr, i, nod=(3.0, 0.0, 1.2)[i], tilt=(0.0, 3.0, 0.0)[i], look=(0.0, 0.0, 4.0)[i], arms=arms)'''),
# --- bench scene
('''    L.rot(mech, "head", y=30, x=4); L.rot(mech, "neck02", y=12)''',
 '''    L.rot(mech, "head", y=30, x=4); L.rot(mech, "neck02", y=12)
    idle_motion(mech, 1, nod=2.8)'''),
('''    captain_pose(cap, (CAM - L.local(cap, (-0.07, -0.47, 1.22))).normalized())
    L.rot(cap, "head", y=-16)''',
 '''    tR, tL = captain_pose(cap, (CAM - L.local(cap, (-0.07, -0.47, 1.22))).normalized())
    L.rot(cap, "head", y=-16)
    captain_motion(cap, tR, tL, look=6)'''),
# --- counter scene
('''    L.rot(owner, "spine01", x=6); L.rot(owner, "head", x=-2)''',
 '''    L.rot(owner, "spine01", x=6); L.rot(owner, "head", x=-2)
    idle_motion(owner, 2, nod=3.0)'''),
('''    captain_pose(cap, (CAM - L.local(cap, (-0.07, -0.47, 1.22))).normalized())
    L.rot(cap, "head", y=14)''',
 '''    tR, tL = captain_pose(cap, (CAM - L.local(cap, (-0.07, -0.47, 1.22))).normalized())
    L.rot(cap, "head", y=14)
    captain_motion(cap, tR, tL, look=6)'''),
# --- output
('''L.render(OUT)
print("DONE", SCENE)''',
 '''if FRAMES:
    L.render_anim(OUT, FRAMES)
else:
    L.render(OUT)
print("DONE", SCENE)'''),
]
for a, b in R:
    assert a in s, a[:80]
    s = s.replace(a, b)
open(p, "w").write(s)
print("ok")
