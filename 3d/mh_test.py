import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mh_lib as L
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/mh_test.png"

L.reset_scene(720, 1.0, 48)
L.world_hdri(0.9)
body, rig = L.human("Worker", sex="male", age=0.42, skin="young_caucasian_male2", hair="short02",
                    clothes=("male_worksuit01", "shoes02"), race=(0.2, 0.55, 0.25))
print("RIG", rig and rig.name, "BODY", body.name)
print("BONES", L.bone_names(rig)[:80])
print("CHILDREN", [c.name for c in body.children] + [c.name for c in rig.children])
L.area("Key", (-1.6, -2.4, 2.6), 400, 2, target=(0, 0, 1.4))
L.area("Rim", (1.6, 1.8, 2.4), 300, 1.5, "#FFD9C4", target=(0, 0, 1.5))
L.camera((0.5, -2.6, 1.55), (0, 0, 1.25), 50)
L.render(OUT)
print("DONE")
