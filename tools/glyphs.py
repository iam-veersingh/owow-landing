"""Generates the isometric line illustrations used in the overview panels.
Run: python3 tools/glyphs.py  -> prints JSON {name: svg}. Geometry is exact isometric (30°)."""
import json, math

C, S = math.cos(math.radians(30)), 0.5
def iso(x, y, z=0, ox=120, oy=118):
    return (round(ox + (x - y) * C, 1), round(oy + (x + y) * S - z, 1))
def pts(*p): return " ".join(f"{a},{b}" for a, b in p)
def poly(p, cls, extra=""): return f'<polygon class="{cls}" points="{pts(*p)}" {extra}/>'
def line(a, b, cls, extra=""): return f'<line class="{cls}" x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" {extra}/>'

def plane(x0, y0, x1, y1, z=0, grid=4, **k):
    out = [poly([iso(x0, y0, z, **k), iso(x1, y0, z, **k), iso(x1, y1, z, **k), iso(x0, y1, z, **k)], "gl-plane")]
    for i in range(1, grid):
        gx = x0 + (x1 - x0) * i / grid; gy = y0 + (y1 - y0) * i / grid
        out.append(line(iso(gx, y0, z, **k), iso(gx, y1, z, **k), "gl-grid"))
        out.append(line(iso(x0, gy, z, **k), iso(x1, gy, z, **k), "gl-grid"))
    return "".join(out)

def box(x0, y0, w, d, h, z=0, accent=False, **k):
    x1, y1 = x0 + w, y0 + d
    top = [iso(x0, y0, z + h, **k), iso(x1, y0, z + h, **k), iso(x1, y1, z + h, **k), iso(x0, y1, z + h, **k)]
    left = [iso(x0, y1, z, **k), iso(x1, y1, z, **k), iso(x1, y1, z + h, **k), iso(x0, y1, z + h, **k)]
    right = [iso(x1, y0, z, **k), iso(x1, y1, z, **k), iso(x1, y1, z + h, **k), iso(x1, y0, z + h, **k)]
    a = "-ac" if accent else ""
    return poly(left, "gl-l" + a) + poly(right, "gl-r" + a) + poly(top, "gl-t" + a)

def coin(cx, cy, rx=34, th=9, top_extra=""):
    ry = rx / 2
    side = f'<path class="gl-l" d="M{cx-rx},{cy} v{th} a{rx},{ry} 0 0 0 {2*rx},0 v-{th} a{rx},{ry} 0 0 1 -{2*rx},0z"/>'
    top = f'<ellipse class="gl-t" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/>'
    return side + top + top_extra

W = '<svg viewBox="0 0 240 180" aria-hidden="true" class="gl">'
G = {}

# 1 · Record your normal shift: phone above a work surface, field of view projected down
o = [W, '<defs><linearGradient id="fov" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF5A1F" stop-opacity=".28"/><stop offset="1" stop-color="#FF5A1F" stop-opacity=".02"/></linearGradient></defs>']
o.append(plane(-44, -44, 44, 44))
fp = [iso(-26, -26), iso(26, -26), iso(26, 26), iso(-26, 26)]
o.append(poly(fp, "gl-acs dash"))
o.append(box(-8, -8, 16, 16, 16))
lens = iso(0, 0, 78)
o.append(poly([lens, fp[1], fp[2], fp[3]], "", 'fill="url(#fov)" stroke="none"'))
for p in (fp[1], fp[2], fp[3]): o.append(line((lens[0], lens[1] + 3), p, "gl-acs", 'stroke-dasharray="2 4" opacity=".7"'))
ph = [iso(-24, -12, 80), iso(24, -12, 80), iso(24, 12, 80), iso(-24, 12, 80)]
phb = [iso(-24, 12, 76), iso(24, 12, 76), iso(24, -12, 76)]
o.append(poly([ph[3], ph[2], phb[1], phb[0]], "gl-l")); o.append(poly([ph[2], ph[1], phb[2], phb[1]], "gl-r")); o.append(poly(ph, "gl-t"))
o.append(poly([iso(-18, -8, 80), iso(18, -8, 80), iso(18, 8, 80), iso(-18, 8, 80)], "gl-dim"))
o.append(f'<circle class="g-ac" cx="{lens[0]}" cy="{lens[1]}" r="3"/><circle class="g-ac pulse" cx="{lens[0]}" cy="{lens[1]}" r="3" opacity=".6"/>')
o.append('<g transform="translate(168 20)"><rect class="gl-tag" width="50" height="16" rx="3"/><circle class="g-ac blink" cx="9" cy="8" r="2.6"/><text x="16" y="11" class="gl-txt">REC</text></g>')
o.append('<text x="18" y="168" class="gl-txt dim">FIELD OF VIEW</text>')
o.append("</svg>"); G["record"] = "".join(o)

# 2 · A real person reviews every clip: stack of clip frames, the top one scanned and approved
o = [W, '<defs><clipPath id="topclip"><polygon points="{}"/></clipPath></defs>'.format(pts(iso(-32, -20, 44), iso(32, -20, 44), iso(32, 20, 44), iso(-32, 20, 44)))]
for i, z in enumerate((0, 22, 44)):
    o.append(box(-32, -20, 64, 40, 4, z=z - 4))
    inner = [iso(-24, -13, z), iso(24, -13, z), iso(24, 13, z), iso(-24, 13, z)]
    o.append(poly(inner, "gl-dim"))
    for s in range(-24, 25, 8):
        o.append(f'<rect class="gl-perf" x="{iso(s, -17, z)[0]-1.4}" y="{iso(s, -17, z)[1]-1}" width="2.8" height="2"/>')
c = iso(0, 0, 44)
a, b = iso(0, -24, 44), iso(0, 24, 44)
o.append(f'<g clip-path="url(#topclip)"><line class="gl-scan" x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}"><animateTransform attributeName="transform" type="translate" values="-30,-17;30,17;-30,-17" dur="3.2s" repeatCount="indefinite"/></line></g>')
o.append(f'<circle class="g-ac" cx="{c[0]}" cy="{c[1]}" r="9"/><path d="M{c[0]-4},{c[1]} l3,3 l5,-6" fill="none" stroke="#141413" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')
o.append('<g transform="translate(160 24)"><rect class="gl-tag" width="64" height="16" rx="3"/><text x="8" y="11" class="gl-txt">APPROVED</text></g>')
o.append(line((192, 40), (c[0] + 12, c[1] - 6), "gl-dim", 'stroke-dasharray="2 3"'))
o.append('<text x="18" y="168" class="gl-txt dim">3–5 DAY REVIEW</text>')
o.append("</svg>"); G["review"] = "".join(o)

# 3 · Get paid in US dollars: coin stack with payouts rising
o = [W, '<path class="gl-dim" d="M58,118 a62,24 0 0 1 124,0" stroke-dasharray="2 5"/>']
for i in range(3):
    cy = 128 - i * 12
    extra = ""
    if i == 2:
        extra = f'<ellipse class="gl-dim" cx="120" cy="{cy}" rx="25" ry="12.5"/><text x="120" y="{cy+5}" text-anchor="middle" class="gl-dollar" transform="translate(0 {cy*0.5}) scale(1 .5)">$</text>'
    o.append(coin(120, cy, top_extra=extra))
o.append('<path id="orbfront" class="gl-dim" d="M58,118 a62,24 0 0 0 124,0" stroke-dasharray="2 5"/>')
o.append('<circle class="g-ac" r="3.5"><animateMotion dur="3.6s" repeatCount="indefinite"><mpath href="#orbfront"/></animateMotion><animate attributeName="opacity" values="0;1;1;0" dur="3.6s" repeatCount="indefinite"/></circle>')
for i, (x, d) in enumerate(((108, 0), (122, 0.6), (134, 1.2))):
    o.append(f'<rect class="g-ac" x="{x}" y="84" width="4" height="4" opacity="0"><animate attributeName="y" values="88;48" dur="2.4s" begin="{d}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;1;0" dur="2.4s" begin="{d}s" repeatCount="indefinite"/></rect>')
o.append('<g transform="translate(166 24)"><rect class="gl-tag" width="54" height="16" rx="3"/><text x="8" y="11" class="gl-txt">USD · 2×</text></g>')
o.append('<text x="18" y="168" class="gl-txt dim">PAID TWICE A MONTH</text>')
o.append("</svg>"); G["paid"] = "".join(o)

# 4 · Captain: find people who do real work (city block + pin)
o = [W]
o.append(plane(-48, -40, 48, 40, grid=6))
for (x, y, w, d, h) in ((-40, -32, 22, 18, 26), (-10, -34, 20, 22, 44), (18, -30, 22, 20, 18), (-38, 0, 18, 22, 14), (16, 4, 26, 20, 32)):
    o.append(box(x, y, w, d, h))
o.append(box(-12, 4, 20, 20, 10, accent=True))
pin = iso(-2, 14, 42)
o.append(f'<ellipse class="gl-acs pulse" cx="{iso(-2,14,10)[0]}" cy="{iso(-2,14,10)[1]}" rx="10" ry="5"/>')
o.append(line(iso(-2, 14, 10), pin, "gl-acs", 'stroke-dasharray="2 3"'))
o.append(f'<g class="bob"><path class="g-ac" d="M{pin[0]},{pin[1]+10} c-7,-8 -10,-12 -10,-17 a10,10 0 0 1 20,0 c0,5 -3,9 -10,17z"/><circle cx="{pin[0]}" cy="{pin[1]-7}" r="3.5" fill="#141413"/></g>')
o.append('<text x="18" y="168" class="gl-txt dim">WORKSHOP · KITCHEN · FACTORY</text>')
o.append("</svg>"); G["find"] = "".join(o)

# 5 · Captain: invite with one question (conversation)
o = [W]
o.append('<g><rect x="34" y="34" width="132" height="44" rx="10" class="gl-bub-me"/><path d="M152,78 l10,10 l-2,-10z" class="gl-bub-me"/><rect x="48" y="48" width="96" height="4" rx="2" fill="#141413" opacity=".75"/><rect x="48" y="58" width="64" height="4" rx="2" fill="#141413" opacity=".45"/></g>')
o.append('<g><rect x="74" y="96" width="132" height="40" rx="10" class="gl-bub"/><path d="M88,136 l-10,10 l2,-10z" class="gl-bub"/>')
for i, x in enumerate((96, 108, 120)):
    o.append(f'<circle cx="{x}" cy="116" r="3" class="g-dot"><animate attributeName="opacity" values=".25;1;.25" dur="1.2s" begin="{i*0.2}s" repeatCount="indefinite"/></circle>')
o.append('<rect x="138" y="108" width="54" height="16" rx="3" class="gl-tag"/><rect x="144" y="114" width="4" height="4" class="g-ac"/><text x="152" y="119.5" class="gl-txt">LINK</text></g>')
o.append('<text x="18" y="168" class="gl-txt dim">ONE QUESTION · 30 SEC</text>')
o.append("</svg>"); G["invite"] = "".join(o)

# 6 · Captain: earn on every approved hour (rising iso bars)
o = [W]
o.append(plane(-52, -22, 52, 22, grid=6))
hs = (10, 16, 22, 30, 40, 54)
for i, h in enumerate(hs):
    x = -48 + i * 16
    o.append(box(x, -8, 10, 10, h, accent=(i == len(hs) - 1)))
tops = [iso(-48 + i * 16 + 5, -3, h + 10) for i, h in enumerate(hs)]
o.append(f'<polyline class="gl-acs dash" fill="none" points="{pts(*tops)}"/>')
o.append(f'<circle class="g-ac pulse" cx="{tops[-1][0]}" cy="{tops[-1][1]}" r="4" opacity=".6"/><circle class="g-ac" cx="{tops[-1][0]}" cy="{tops[-1][1]}" r="3.5"/>')
o.append('<text x="18" y="168" class="gl-txt dim">EVERY APPROVED HOUR</text>')
o.append("</svg>"); G["earn"] = "".join(o)

print(json.dumps(G))
