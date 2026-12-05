"""v7: realistic renders. Update image descriptions (and overlay positions passed on the command line)."""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, "tools", "build_v6.py")
s = open(p).read()

ALTS = {
    "assets/clip-pov.webp\" width=\"1920\" height=\"1080\" loading=\"lazy\" alt=\"":
        "First person view from the head mounted phone: two hands at a wooden workbench holding a gear, with screwdrivers, pliers, wrenches and a toolbox nearby.",
    "assets/scene-worker.webp\" width=\"1920\" height=\"1200\" fetchpriority=\"high\" alt=\"":
        "3D render: a mechanic in work overalls stands at a wooden workbench with an orange elastic head strap holding a phone at forehead level, his hands working on a gear. Tools hang on a pegboard behind him.",
    "assets/headmount-studio.webp\" width=\"1280\" height=\"1600\" loading=\"lazy\" alt=\"":
        "3D render: a worker in overalls wears an orange elastic head strap with a phone clamped at forehead level, the lens tilted down at the gear in his hands.",
    "assets/scene-captain.webp\" width=\"1920\" height=\"1200\" fetchpriority=\"high\" alt=\"":
        "3D render: a Captain in an orange T shirt holds up a phone head mount and explains the program to three people in a small shop with shelves and a counter.",
    "assets/scene-bench.webp\" width=\"2400\" height=\"900\" loading=\"lazy\" alt=\"":
        "3D render: a Captain in an orange T shirt shows a phone head mount to a mechanic standing at his workbench.",
    "assets/scene-counter.webp\" width=\"1920\" height=\"1080\" loading=\"lazy\" alt=\"":
        "3D render: a Captain in an orange T shirt shows a phone head mount to a shop owner across the counter.",
}
for key, alt in ALTS.items():
    i = s.index(key) + len(key)
    j = s.index('"', i)
    s = s[:i] + alt + s[j:]

# overlay positions: tbox1 tbox2 callout1 callout2 callout3 (style strings, %% escaped in the template)
if len(sys.argv) > 1:
    t1, t2, c1, c2, c3 = sys.argv[1:6]
    s = re.sub(r'<span class="tbox" style="[^"]*"><em>Hand</em></span>\n(\s*)<span class="tbox" style="[^"]*"><em>Hand</em></span>',
               lambda m: '<span class="tbox" style="%s"><em>Hand</em></span>\n%s<span class="tbox" style="%s"><em>Hand</em></span>' % (t1, m.group(1), t2), s)
    s = re.sub(r'<span class="callout" style="[^"]*"><b>1</b>', '<span class="callout" style="%s"><b>1</b>' % c1, s)
    s = re.sub(r'<span class="callout" style="[^"]*"><b>2</b>', '<span class="callout" style="%s"><b>2</b>' % c2, s)
    s = re.sub(r'<span class="callout" style="[^"]*"><b>3</b>', '<span class="callout" style="%s"><b>3</b>' % c3, s)
open(p, "w").write(s)
print("ok")
