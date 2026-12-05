import os
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '3d', 'owow_figures.py')
s = open(p).read()
R = [
('mr.inputs["To Min"].default_value = 0.05; mr.inputs["To Max"].default_value = 0.17', 'mr.inputs["To Min"].default_value = 0.03; mr.inputs["To Max"].default_value = 0.11'),
('camera((1.75, -2.75, 1.78), (0.0, -0.32, 1.18), 38)', 'camera((1.85, -2.95, 1.86), (0.0, -0.32, 1.14), 36)'),
('''    yaw_c = math.radians(58)''', '''    cam_xy = Vector((0.6, -4.3, 0)); dir_c = (cam_xy - Vector((hold.x, hold.y, 0))).normalized()
    yaw_c = math.atan2(dir_c.x, -dir_c.y)'''),
]
for a, b in R:
    assert a in s, a[:60]
    s = s.replace(a, b)
open(p, 'w').write(s)
print('ok')
