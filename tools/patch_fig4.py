import os
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '3d', 'owow_figures.py')
s = open(p).read()
R = [
('ring = active(); ring.scale = (0.1, 0.112, 1)', 'ring = active(); ring.scale = (0.125, 0.138, 1)'),
('major_radius=0.114, minor_radius=0.008, major_segments=96', 'major_radius=0.14, minor_radius=0.009, major_segments=96'),
('rim = ring_c + flat_cam * 0.118', 'rim = ring_c + flat_cam * 0.142'),
('cl = active(); cl.scale = (0.05, 0.04, 0.03)', 'cl = active(); cl.scale = (0.06, 0.05, 0.034)'),
('ph = active(); ph.scale = (0.17, 0.085, 0.011)', 'ph = active(); ph.scale = (0.2, 0.1, 0.012)'),
('ph_m = Matrix.Translation(rim + flat_cam * 0.032) @ basis', 'ph_m = Matrix.Translation(rim + flat_cam * 0.036) @ basis'),
]
for a, b in R:
    assert a in s, a[:70]
    s = s.replace(a, b)
open(p, 'w').write(s)
print('ok')
