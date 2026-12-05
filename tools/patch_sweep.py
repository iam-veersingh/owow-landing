"""Replace floor + broken cyclorama with a seamless studio sweep built from a profile curve."""
import os, re
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '3d', 'owow_bust.py')
s = open(p).read()
start = s.index('bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -2.45))')
end = s.index('assign(cyc, principled("Backdrop", "#2A2A27", rough=0.6))') + len('assign(cyc, principled("Backdrop", "#2A2A27", rough=0.6))')
sweep = '''# seamless studio sweep: floor -> quarter curve -> wall, extruded along X
prof = []
for i in range(41):                      # floor (front to back)
    prof.append((-24 + i * (28 / 40), -2.45))
R_ = 7.0
for i in range(1, 33):                   # curve up
    a = i / 32 * (math.pi / 2)
    prof.append((4 + math.sin(a) * R_, -2.45 + (1 - math.cos(a)) * R_))
for i in range(1, 9):                    # wall
    prof.append((4 + R_, -2.45 + R_ + i * 3))
bm = bmesh.new()
rows = []
for x in (-40, 40):
    rows.append([bm.verts.new((x, y, z)) for (y, z) in prof])
for j in range(len(prof) - 1):
    bm.faces.new((rows[0][j], rows[1][j], rows[1][j + 1], rows[0][j + 1]))
me = bpy.data.meshes.new("Sweep"); bm.to_mesh(me); bm.free()
sweep = bpy.data.objects.new("Sweep", me); sc.collection.objects.link(sweep)
for f in me.polygons: f.use_smooth = True
assign(sweep, principled("Sweep", "#2B2B28", rough=0.6))'''
s = s[:start] + sweep + s[end:]
s = s.replace('cams = {"hero": ((7.4, -9.4, 1.9), (0.15, -1.3, -0.95), 50),', 'cams = {"hero": ((7.4, -9.4, 1.9), (0.2, -1.35, -0.75), 54),')
open(p, 'w').write(s)
print('sweep patched')
