import os
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '3d', 'owow_figures.py')
s = open(p).read()
R = [
('mr.inputs["To Min"].default_value = 0.075', 'mr.inputs["To Min"].default_value = 0.055'),
('    box((0.38, 0.04, 0.02), (-0.75, -0.48, tz + 0.17), PLASTIC, 0.006)\n', '    box((0.372, 0.232, 0.014), (-0.75, -0.48, tz + 0.135), mat("Lid", "#8E2C0F", 0.5), 0.004)\n'),
('camera((1.55, -2.35, 1.82), (-0.02, -0.38, 1.2), 42, focus=(0.02, -0.62, 1.0), fstop=3.2)',
 'camera((1.8, -2.65, 1.86), (-0.04, -0.36, 1.27), 40, focus=(0.02, -0.62, 1.0), fstop=3.2)'),
('CAM = Vector((0.35, -4.5, 1.62))', 'CAM = Vector((0.3, -4.3, 1.48))'),
('cap_pos = Vector((-0.8, -0.45, 0))', 'cap_pos = Vector((-0.62, -0.55, 0))'),
('spots = [((0.55, -0.85, 0), 1.0), ((0.95, -0.2, 0), 1.05), ((0.35, 0.3, 0), 0.96)]',
 'spots = [((0.78, -0.95, 0), 1.0), ((1.18, -0.25, 0), 1.05), ((0.5, 0.22, 0), 0.96)]'),
('    ring_c = wrist + Vector((0.0, -0.02, 0.06)) + (Vector((CAM.x, CAM.y, wrist.z)) - wrist).normalized() * 0.08\n',
 '    hz = (Vector((CAM.x, CAM.y, wrist.z)) - wrist).normalized()\n    ring_c = wrist + Vector((0, 0, 0.05)) + hz * 0.11\n'),
('axis = (up * 0.62 + to_cam * 0.78).normalized()', 'axis = (up * 0.86 + to_cam * 0.52).normalized()'),
('camera(tuple(CAM), (0.12, -0.25, 1.1), 36, focus=tuple(ring_c), fstop=5.6)', 'camera(tuple(CAM), (0.22, -0.3, 1.12), 38, focus=tuple(ring_c), fstop=5.6)'),
]
for a, b in R:
    assert a in s, a[:70]
    s = s.replace(a, b)
open(p, 'w').write(s)
print('ok')
