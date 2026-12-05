"""Switch the bust render to an opaque dark studio set (portrait 4:5 frame)."""
import os
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '3d', 'owow_bust.py')
s = open(p).read()
R = [
('sc.render.film_transparent = True', 'sc.render.film_transparent = False'),
('sc.render.resolution_x = sc.render.resolution_y = SIZE', 'sc.render.resolution_x = SIZE; sc.render.resolution_y = int(SIZE * 1.25)'),
('world.node_tree.nodes["Background"].inputs[0].default_value = lin("#D8D8D3")', 'world.node_tree.nodes["Background"].inputs[0].default_value = lin("#161615")'),
('world.node_tree.nodes["Background"].inputs[1].default_value = 0.35', 'world.node_tree.nodes["Background"].inputs[1].default_value = 1.0'),
('bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -2.45))\nfloor = active(); floor.is_shadow_catcher = True',
 '''bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -2.45))
floor = active(); assign(floor, principled("Floor", "#2A2A27", rough=0.55), smooth=False)
# curved backdrop (cyclorama) behind the subject
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=9, depth=40, location=(0, 6.5, 6.55), rotation=(0, math.radians(90), 0))
cyc = active()
bm = bmesh.new(); bm.from_mesh(cyc.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0 or v.co.y < 0], context="VERTS")  # keep the quarter facing the camera-floor seam
bm.to_mesh(cyc.data); bm.free()
assign(cyc, principled("Backdrop", "#2A2A27", rough=0.6))'''),
('area("Key", (-4.5, -5.5, 5.5), 900, 5)', 'area("Key", (-4.5, -5.5, 5.5), 1100, 5)'),
('area("Rim2", (-4.5, 4.5, 3.2), 650, 3, "#E9EEF8")', 'area("Rim2", (-4.5, 4.5, 3.2), 900, 3, "#E9EEF8")\narea("Spot", (1.5, -3.5, 7.5), 700, 2.5, "#FFFFFF", target=(0.2, -1.6, -1.5))'),
('cams = {"hero": ((7.4, -9.4, 1.7), (0.1, -1.45, -0.85), 56),', 'cams = {"hero": ((7.4, -9.4, 1.9), (0.15, -1.3, -0.95), 50),'),
('sc.view_settings.exposure = -0.6', 'sc.view_settings.exposure = -0.35'),
]
for a, b in R:
    assert a in s, a[:60]
    s = s.replace(a, b)
open(p, 'w').write(s)
print('studio patched')
