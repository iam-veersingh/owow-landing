"""Print prop sizes and full bone list (layout planning)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mh_lib as L
import bpy

L.reset_scene(320, 1.0, 4)
for n in ["WoodenTable_02", "bench_vice_01", "metal_toolbox", "adjustable_wrench", "combination_wrench", "screwdrivers_02", "pliers",
          "cross_pein_hammer", "hanging_industrial_lamp", "steel_frame_shelves_02", "wooden_display_shelves_01", "CashRegister_01",
          "cardboard_box_01", "russian_food_cans_01", "plastic_crate_01", "potted_plant_01"]:
    root, objs = L.prop(n)
    mn, mx = L.bounds(objs)
    print("PROP %-26s size %.3f x %.3f x %.3f  min %s" % (n, mx.x - mn.x, mx.y - mn.y, mx.z - mn.z, tuple(round(v, 3) for v in mn)))
    for o in objs: o.hide_render = True
body, rig = L.human("P", sex="male", clothes=("male_worksuit01",), subdiv=0)
print("ALLBONES", [b.name for b in rig.data.bones if not b.name.startswith(("toe", "finger", "metacarpal"))])
for b in ("head", "neck01", "neck02", "neck03", "spine01", "lowerarm02.L", "wrist.L", "upperarm01.L", "clavicle.L"):
    if b in rig.data.bones:
        pb = rig.pose.bones[b]
        print("BONE", b, "head", tuple(round(v, 3) for v in rig.matrix_world @ pb.head), "tail", tuple(round(v, 3) for v in rig.matrix_world @ pb.tail))
mn, mx = L.bounds([body])
print("BODY bounds", tuple(round(v, 3) for v in mn), tuple(round(v, 3) for v in mx))
