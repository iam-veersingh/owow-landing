"""Refine figure scenes: framing, beam strength, facing directions, held head mount."""
import os
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '3d', 'owow_figures.py')
s = open(p).read()
R = [
('mr.inputs["To Max"].default_value = 0.28', 'mr.inputs["To Max"].default_value = 0.17'),
('camera((2.9, -4.3, 2.05), (0.0, -0.3, 1.12), 42)', 'camera((1.75, -2.75, 1.78), (0.0, -0.32, 1.18), 38)'),
# captain faces the group (+X) and slightly toward camera; holds the mount out in the near (left) hand
('''    cap, chead = figure("C", (-0.85, -0.25, 0), math.radians(-62), ORANGE, mat("CPants", "#1F2022", 0.75),
                        arms=((-0.3, -0.06, 1.2), (-0.36, -0.26, 1.15), (0.3, -0.16, 1.28), (0.24, -0.38, 1.46)),
                        head_pitch=math.radians(4), legs="relaxed")''',
'''    cap, chead = figure("C", (-0.75, -0.35, 0), math.radians(58), ORANGE, mat("CPants", "#1F2022", 0.75),
                        arms=((-0.27, -0.2, 1.27), (-0.18, -0.44, 1.44), (0.28, -0.06, 1.18), (0.36, -0.24, 1.12)),
                        head_pitch=math.radians(4), legs="relaxed")'''),
('''    hold = cap.matrix_world @ Vector((0.24, -0.46, 1.5))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.11, minor_radius=0.012, location=hold, rotation=(math.radians(80), 0, math.radians(-62)))
    give(active(), ORANGE)
    bpy.ops.mesh.primitive_cube_add(size=1, location=hold + Vector((0.0, 0, -0.1)))
    ph = active(); ph.scale = (0.075, 0.01, 0.15); ph.rotation_euler = (0, 0, math.radians(-62 + 90))
    b = ph.modifiers.new("B", "BEVEL"); b.width = 0.007; b.segments = 6; give(ph, TITAN)''',
'''    hold = cap.matrix_world @ Vector((-0.16, -0.55, 1.6))
    yaw_c = math.radians(58)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.12, depth=0.035, end_fill_type="NOTHING", location=hold, rotation=(math.radians(90), 0, yaw_c))
    ring = active(); s_ = ring.modifiers.new("S", "SOLIDIFY"); s_.thickness = 0.012; give(ring, ORANGE)
    fwd = Vector((math.sin(yaw_c), -math.cos(yaw_c), 0))
    bpy.ops.mesh.primitive_cube_add(size=1, location=hold + fwd * 0.135)
    ph = active(); ph.scale = (0.16, 0.012, 0.08); ph.rotation_euler = (0, 0, yaw_c)
    b = ph.modifiers.new("B", "BEVEL"); b.width = 0.007; b.segments = 6; give(ph, TITAN)
    bpy.ops.mesh.primitive_cube_add(size=1, location=hold + fwd * 0.12)
    cl = active(); cl.scale = (0.05, 0.03, 0.04); cl.rotation_euler = (0, 0, yaw_c); give(cl, PLASTIC)'''),
('spots = [((0.35, -0.55, 0), math.radians(118), 1.0), ((0.75, 0.05, 0), math.radians(128), 1.05), ((0.15, 0.45, 0), math.radians(140), 0.95)]',
 'spots = [((0.45, -0.75, 0), math.radians(-72), 1.0), ((0.85, -0.15, 0), math.radians(-62), 1.05), ((0.35, 0.35, 0), math.radians(-52), 0.95)]'),
('camera((1.2, -4.9, 1.95), (0.05, 0.05, 1.05), 38)', 'camera((0.6, -4.3, 1.75), (0.05, -0.15, 1.12), 34)'),
]
for a, b in R:
    assert a in s, a[:70]
    s = s.replace(a, b)
open(p, 'w').write(s)
print('figures patched')
