"""Isometric neighbourhood map for the Captain hero.
Run: python3 tools/neighborhood.py > /tmp/nb.svg  (prints the <svg> markup).
Buildings with data-target are the places a Captain recruits from; routes run along streets."""
import math, random
random.seed(11)
C = math.cos(math.radians(30))
OX, OY = 360, 190
def iso(x, y, z=0): return (round(OX + (x - y) * C, 1), round(OY + (x + y) * 0.5 - z, 1))
def P(*p): return " ".join(f"{a},{b}" for a, b in p)

BL, ST = 58, 20                      # block size, street width
starts = [-156, -78, 0, 78]          # block origins on each axis
streets = [s + BL + ST / 2 for s in starts[:-1]]  # street centre lines: -88, -10, 68
out = ['<svg class="nb" viewBox="0 0 720 540" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">']
# ground
g0, g1 = -170, 150
out.append(f'<polygon class="nb-ground" points="{P(iso(g0,g0),iso(g1,g0),iso(g1,g1),iso(g0,g1))}"/>')
# street centre dashes
for s in streets:
    out.append(f'<line class="nb-lane" x1="{iso(s,g0)[0]}" y1="{iso(s,g0)[1]}" x2="{iso(s,g1)[0]}" y2="{iso(s,g1)[1]}"/>')
    out.append(f'<line class="nb-lane" x1="{iso(g0,s)[0]}" y1="{iso(g0,s)[1]}" x2="{iso(g1,s)[0]}" y2="{iso(g1,s)[1]}"/>')

def box(x0, y0, w, d, h, cls="", attrs=""):
    x1, y1 = x0 + w, y0 + d
    top = P(iso(x0, y0, h), iso(x1, y0, h), iso(x1, y1, h), iso(x0, y1, h))
    left = P(iso(x0, y1, 0), iso(x1, y1, 0), iso(x1, y1, h), iso(x0, y1, h))
    right = P(iso(x1, y0, 0), iso(x1, y1, 0), iso(x1, y1, h), iso(x1, y0, h))
    return f'<g class="nb-b {cls}" {attrs}><polygon class="l" points="{left}"/><polygon class="r" points="{right}"/><polygon class="t" points="{top}"/></g>'

TARGETS = {  # (bx, by): (label, height)
    (1, 0): ("Workshop", 30), (3, 1): ("Restaurant", 22), (2, 2): ("Factory", 46),
    (0, 1): ("Hotel", 60), (3, 3): ("Laundry", 18), (1, 3): ("Salon", 16),
}
PARK = {(0, 2), (0, 3)}               # bottom-left stays open (the chat sits here)
items = []
for bx, x0 in enumerate(starts):
    for by, y0 in enumerate(starts):
        depth = x0 + y0
        out.append(f'<polygon class="nb-block" points="{P(iso(x0,y0),iso(x0+BL,y0),iso(x0+BL,y0+BL),iso(x0,y0+BL))}"/>')
        if (bx, by) in PARK:
            for _ in range(7):  # trees
                tx, ty = x0 + random.uniform(8, BL - 8), y0 + random.uniform(8, BL - 8)
                c = iso(tx, ty, 0)
                items.append((tx + ty, f'<g class="nb-tree"><ellipse cx="{c[0]}" cy="{c[1]}" rx="5" ry="2.6"/><circle cx="{c[0]}" cy="{c[1]-7}" r="5"/></g>'))
            continue
        if (bx, by) in TARGETS:
            name, h = TARGETS[(bx, by)]
            i = list(TARGETS).index((bx, by))
            items.append((depth + BL, box(x0 + 8, y0 + 8, BL - 16, BL - 16, h, "tg", f'data-target="{i}" data-name="{name}"')))
            top = iso(x0 + BL / 2, y0 + BL / 2, h + 26)
            items.append((9999 + i, f'<g class="nb-tag" data-tag="{i}" transform="translate({top[0]} {top[1]})"><rect x="-44" y="-11" width="88" height="22" rx="3"/><text x="0" y="4">+1 · {name.upper()}</text><line x1="0" y1="11" x2="0" y2="24"/></g>'))
        else:
            # two filler buildings per block
            w1 = random.choice((22, 26)); h1 = random.choice((14, 20, 28, 36))
            items.append((depth + 10, box(x0 + 4, y0 + 4, w1, BL - 8, h1)))
            h2 = random.choice((10, 16, 24))
            items.append((depth + 40, box(x0 + w1 + 10, y0 + 6, BL - w1 - 14, BL - 12, h2)))
for _, svg in sorted(items, key=lambda t: t[0]):
    if 'nb-tag' not in svg: out.append(svg)

# routes: captain at the centre crossing, walk along streets to each target's kerb
cap = (streets[1], streets[1])
def route(bx, by):
    x0, y0 = starts[bx], starts[by]
    kx = min(streets, key=lambda s: abs(s - (x0 + BL / 2)))
    door = (x0 + BL / 2, kx if abs(kx - (y0 + BL / 2)) < BL else y0 + BL / 2)
    sy = min(streets, key=lambda s: abs(s - (y0 + BL / 2)))
    path = [cap, (cap[0], sy), (x0 + BL / 2, sy)]
    return path
for i, (bx, by) in enumerate(TARGETS):
    pts = route(bx, by)
    out.append(f'<polyline class="nb-route" data-route="{i}" points="{P(*[iso(x, y, 1) for x, y in pts])}"/>')
for _, svg in sorted(items, key=lambda t: t[0]):
    if 'nb-tag' in svg: out.append(svg)
c = iso(*cap, 0)
out.append(f'<g class="nb-cap" transform="translate({c[0]} {c[1]})"><ellipse class="pulse-e" rx="16" ry="8"/><ellipse rx="7" ry="3.5" class="sh"/><path class="pin" d="M0,0 c-8,-10 -12,-15 -12,-21 a12,12 0 0 1 24,0 c0,6 -4,11 -12,21z"/><circle cy="-21" r="4.5" class="dot"/><text x="18" y="-26">YOU</text></g>')
out.append("</svg>")
print("".join(out))
