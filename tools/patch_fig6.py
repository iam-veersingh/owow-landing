import os
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '3d', 'owow_figures.py')
s = open(p).read()
R = [
('top.matrix_world = Matrix.Translation(ring_c) @ Matrix((flat_cam, axis, flat_cam.cross(axis))).transposed().to_4x4()',
 'sd = axis.cross(flat_cam).normalized()\n    top.matrix_world = Matrix.Translation(ring_c) @ Matrix((sd, axis, sd.cross(axis))).transposed().to_4x4()'),
('''    ln = active(); give(ln, GLASS)
    ln.matrix_world = ph_m @ Matrix.Rotation(math.radians(-14), 4, "X") @ Matrix.Translation((0.05, 0.018, 0.008))''',
'''    ln = active(); give(ln, GLASS)
    pm = ph_m @ Matrix.Rotation(math.radians(-14), 4, "X")
    ln.matrix_world = pm @ Matrix.Translation((0.06, 0.028, 0.011))
    bpy.ops.mesh.primitive_cube_add(size=1)
    bump = active(); bump.scale = (0.062, 0.034, 0.006); bpy.ops.object.transform_apply(scale=True)
    bv = bump.modifiers.new("B", "BEVEL"); bv.width = 0.008; bv.segments = 6; give(bump, mat("Bump", "#2A2A28", 0.3, 0.4))
    bump.matrix_world = pm @ Matrix.Translation((0.06, 0.028, 0.007))
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.011, depth=0.006)
    l2 = active(); give(l2, GLASS); l2.matrix_world = pm @ Matrix.Translation((0.037, 0.028, 0.011))'''),
('''led.matrix_world = ph_m @ Matrix.Rotation(math.radians(-14), 4, "X") @ Matrix.Translation((-0.06, 0.025, 0.008))''',
 '''led.matrix_world = pm @ Matrix.Translation((0.088, 0.028, 0.011))'''),
]
for a, b in R:
    assert a in s, a[:70]
    s = s.replace(a, b)
open(p, 'w').write(s)
print('ok')
