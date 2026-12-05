import os
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '3d', 'owow_figures.py')
s = open(p).read()
R = [
('''    give(head, SKIN); head.parent = hg
''', '''    give(head, SKIN); head.parent = hg
    for ex in (-0.034, 0.034):  # simple oval eyes give each figure a facing direction
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1, location=(ex, -0.111, 0.098))
        ey = active(); ey.scale = (0.0085, 0.006, 0.012); bpy.ops.object.transform_apply(scale=True)
        give(ey, EYE); ey.parent = hg
'''),
('HAIR_D = mat(', 'EYE = mat("Eye", "#1A1918", rough=0.25, coat=0.6)\nHAIR_D = mat('),
('INK = mat("Ink", "#2B2C2E", rough=0.7, sheen=0.3)', 'INK = mat("Ink", "#222326", rough=0.72, sheen=0.25)'),
]
for a, b in R:
    assert a in s, a[:70]
    s = s.replace(a, b)
open(p, 'w').write(s)
print('ok')
