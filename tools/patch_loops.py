"""v8: swap the still renders for muted looping videos (poster = first frame)."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, "tools", "build_v6.py")
s = open(p).read()
DIMS = {"worker": (1120, 700), "pov": (1120, 630), "studio": (720, 900), "captain": (1120, 700), "bench": (1600, 600), "counter": (960, 540)}
HERO = {"worker", "captain"}

pat = re.compile(r'<img src="assets/render-(\w+)\.webp" width="\d+" height="\d+" (?:loading="lazy"|fetchpriority="high") alt="([^"]*)">')


def repl(m):
    name, alt = m.group(1), m.group(2)
    w, h = DIMS[name]
    hero = name in HERO
    return ('<video class="loop" data-loop muted loop playsinline%s preload="%s" width="%d" height="%d" poster="assets/poster-%s.webp" aria-label="%s">'
            '<source src="assets/loops/loop-%s.mp4" type="video/mp4"></video>') % (" autoplay" if hero else "", "auto" if hero else "none", w, h, name, alt, name)


s, n = pat.subn(repl, s)
assert n == 6, n
s = s.replace('href="assets/render-worker.webp">', 'href="assets/poster-worker.webp">').replace('href="assets/render-captain.webp">', 'href="assets/poster-captain.webp">')
s = s.replace('CSS_V, JS_V = "42", "30"', 'CSS_V, JS_V = "43", "31"')
open(p, "w").write(s)
print("swapped", n)
