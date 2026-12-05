import os
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '3d', 'owow_figures.py')
s = open(p).read()
R = [
('if SCENE == "worker":', 'if SCENE in ("worker", "pov"):'),
('''    headmount(head, beam_target=(0.01, -0.64, tz + 0.001), half=(0.3, 0.2))
''', '''    if SCENE == "worker":
        headmount(head, beam_target=(0.01, -0.64, tz + 0.001), half=(0.3, 0.2))
    else:
        # first-person: camera where the phone lens sits; hide the head so we look out from it
        eye = head.matrix_world @ Vector((0.0, -0.17, 0.15))
        for ch in head.children: ch.hide_render = True
        sc.render.resolution_y = int(W * 0.5625)
'''),
('''    camera((1.8, -2.65, 1.86), (-0.04, -0.36, 1.27), 40, focus=(0.02, -0.62, 1.0), fstop=3.2)
''', '''    if SCENE == "worker":
        camera((1.8, -2.65, 1.86), (-0.04, -0.36, 1.27), 40, focus=(0.02, -0.62, 1.0), fstop=3.2)
    else:
        camera(tuple(eye), (0.01, -0.66, tz), 17, focus=(0.02, -0.64, tz + 0.03), fstop=2.8)
'''),
]
for a, b in R:
    assert a in s, a[:70]
    s = s.replace(a, b)
open(p, 'w').write(s)
print('ok')
