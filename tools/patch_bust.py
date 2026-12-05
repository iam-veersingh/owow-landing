"""Refine the bust render: anatomy, padded strap with lining, fading beam, camera + rim light."""
import os
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '3d', 'owow_bust.py')
s = open(p).read()
R = [
('''el("ELLIPSOID", (0, 0.04, 0.32), 1.55, (0.84, 0.96, 0.93))     # cranium
el("ELLIPSOID", (0, -0.2, -0.45), 1.35, (0.62, 0.66, 0.74))    # face / jaw
el("ELLIPSOID", (0, 0.12, -1.35), 1.15, (0.52, 0.55, 0.8))     # neck
el("ELLIPSOID", (0, 0.18, -2.1), 1.75, (1.4, 0.7, 0.5))       # shoulders''',
'''el("ELLIPSOID", (0, 0.04, 0.32), 1.55, (0.84, 0.96, 0.93))     # cranium
el("ELLIPSOID", (0, -0.2, -0.42), 1.35, (0.62, 0.66, 0.74))    # face / jaw
el("ELLIPSOID", (0, -0.6, 0.02), 0.72, (0.56, 0.34, 0.28))     # brow
el("ELLIPSOID", (0, -0.97, -0.2), 0.36, (0.22, 0.42, 0.6), stiff=1.6)  # nose
el("ELLIPSOID", (0, -0.55, -0.92), 0.62, (0.5, 0.42, 0.34))    # chin
el("ELLIPSOID", (0, 0.1, -1.35), 1.15, (0.52, 0.55, 0.8))      # neck
el("ELLIPSOID", (0, 0.2, -2.15), 1.9, (1.45, 0.62, 0.42))      # shoulders
el("ELLIPSOID", (0, -0.25, -2.05), 1.3, (0.9, 0.5, 0.45))      # chest'''),
('band(0.93, 1.05, 0.26, 0.05, STRAP_Z, STRAP)',
 'band(0.915, 1.035, 0.31, 0.02, STRAP_Z, PLASTIC)\nband(0.935, 1.055, 0.3, 0.06, STRAP_Z, STRAP)'),
('band(0.955, 1.075, 0.022, 0.02, STRAP_Z + 0.13, BIND)\nband(0.955, 1.075, 0.022, 0.02, STRAP_Z - 0.13, BIND)',
 'band(0.99, 1.11, 0.024, 0.016, STRAP_Z + 0.145, BIND)\nband(0.99, 1.11, 0.024, 0.016, STRAP_Z - 0.145, BIND)'),
('bn.links.new(inv.outputs[0], mix.inputs["Fac"])',
 '''tc = bn.nodes.new("ShaderNodeTexCoord"); sep = bn.nodes.new("ShaderNodeSeparateXYZ")
bn.links.new(tc.outputs["Generated"], sep.inputs[0])
ramp = bn.nodes.new("ShaderNodeMapRange"); ramp.inputs["To Min"].default_value = 0.18; ramp.inputs["To Max"].default_value = 1.0
bn.links.new(sep.outputs["Z"], ramp.inputs["Value"])
fall = bn.nodes.new("ShaderNodeMath"); fall.operation = "MULTIPLY"
bn.links.new(inv.outputs[0], fall.inputs[0]); bn.links.new(ramp.outputs["Result"], fall.inputs[1])
bn.links.new(fall.outputs[0], mix.inputs["Fac"])'''),
('inv.inputs[0].default_value = 0.24', 'inv.inputs[0].default_value = 0.34'),
('cams = {"hero": ((6.6, -8.6, 2.5), (0.15, -1.35, -0.95), 46),', 'cams = {"hero": ((7.4, -9.4, 1.7), (0.1, -1.45, -0.85), 56),'),
('area("Top", (0, 0, 7), 160, 6)', 'area("Top", (0, 0, 7), 160, 6)\narea("Rim2", (-4.5, 4.5, 3.2), 650, 3, "#E9EEF8")'),
]
for a, b in R:
    assert a in s, a[:50]
    s = s.replace(a, b)
open(p, 'w').write(s)
print('patched')
