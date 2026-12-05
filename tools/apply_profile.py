"""Replace the head-mount picture with a hand-drawn side-profile SVG illustration."""
import re, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SVG = '''<svg class="profile" viewBox="0 0 470 470" role="img" aria-label="Side view of a worker wearing an orange elastic strap with a phone clamped at the forehead. The phone's lens points down at their gloved hands working on an engine part at a bench.">
<defs>
  <linearGradient id="pf-skin" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#D6D4CD"/><stop offset=".55" stop-color="#E9E7E1"/><stop offset="1" stop-color="#F2F0EB"/></linearGradient>
  <linearGradient id="pf-fov" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF5A1F" stop-opacity=".34"/><stop offset="1" stop-color="#FF5A1F" stop-opacity=".04"/></linearGradient>
  <linearGradient id="pf-shirt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#34342F"/><stop offset="1" stop-color="#22221F"/></linearGradient>
</defs>
<g class="pf-ink">
  <!-- field of view (drawn first, sits behind the figure) -->
  <polygon class="pf-fov" points="288,104 262,402 446,402"/>
  <line class="pf-fov-edge" x1="288" y1="104" x2="262" y2="402"/>
  <line class="pf-fov-edge" x1="288" y1="104" x2="446" y2="402"/>
  <line class="pf-fov-axis" x1="288" y1="104" x2="354" y2="402"/>
  <!-- bench + work -->
  <path class="pf-bench" d="M236 402 H462 L452 418 H246 Z"/>
  <ellipse class="pf-part" cx="352" cy="394" rx="34" ry="9"/>
  <ellipse class="pf-part-in" cx="352" cy="392" rx="13" ry="3.6"/>
  <path class="pf-wrench" d="M384 372 L366 392"/><circle class="pf-wrench-h" cx="388" cy="368" r="7"/>
  <path class="pf-glove" d="M296 444 L326 396"/>
  <path class="pf-glove" d="M418 446 L392 398"/>
  <path class="pf-glove-c" d="M296 444 L326 396"/>
  <path class="pf-glove-c" d="M418 446 L392 398"/>
  <!-- shirt + neck -->
  <path class="pf-skin" d="M140 300 C142 330 142 356 140 384 L228 384 C224 352 220 322 222 290 Z"/>
  <path class="pf-shirt" d="M138 334 C118 344 82 356 62 376 L50 470 L326 470 L316 384 C300 364 262 350 228 336 C206 352 160 352 138 334 Z"/>
  <path class="pf-line" d="M150 344 C170 358 206 358 224 344"/>
  <!-- head -->
  <path class="pf-skin" d="M222 290 C232 280 246 270 252 254 C256 246 262 238 260 231 C257 228 256 226 259 223 C262 220 262 216 258 213 C262 210 266 206 260 202 C268 200 279 198 277 192 C273 182 263 172 255 161 C252 152 254 146 250 136 C246 104 222 76 186 70 C146 64 110 86 100 124 C92 156 98 190 116 214 C126 228 136 246 138 268 C139 280 140 290 140 300 Z"/>
  <!-- hair -->
  <path class="pf-hair" d="M240 108 C228 78 194 62 156 68 C120 74 98 104 98 140 C98 166 106 188 118 206 C122 190 124 170 132 152 C150 134 198 122 240 108 Z"/>
  <!-- ear, eye, brow, mouth -->
  <ellipse class="pf-skin" cx="152" cy="180" rx="13" ry="22"/>
  <path class="pf-line" d="M157 167 C149 176 149 188 157 194"/>
  <path class="pf-line" d="M226 148 C234 143 242 143 248 146"/>
  <path class="pf-line" d="M230 160 C236 156 242 156 246 160"/>
  <path class="pf-line thin" d="M250 223 L258 223"/>
  <!-- top strap over the crown -->
  <path class="pf-strap-o" d="M176 118 C170 94 174 76 186 66"/>
  <path class="pf-strap" d="M176 118 C170 94 174 76 186 66"/>
  <!-- forehead strap -->
  <path class="pf-band" d="M102 132 C146 114 206 108 251 116 L253 138 C208 130 150 136 106 154 Z"/>
  <path class="pf-band-st" d="M104 143 C148 125 206 119 252 127"/>
  <rect class="pf-buckle" x="122" y="124" width="12" height="22" rx="2" transform="rotate(-18 128 135)"/>
  <!-- clamp + phone (edge-on, lens facing forward, tilted down) -->
  <rect class="pf-clamp" x="247" y="114" width="24" height="15" rx="3"/>
  <polygon class="pf-phone" points="263,88 273,86 289,152 279,154"/>
  <polygon class="pf-phone-edge" points="263,88 273,86 274,90 264,92"/>
  <polygon class="pf-lens" points="274,96 281,95 283,110 276,111"/>
  <circle class="pf-lens-dot" cx="282" cy="103" r="2.6"/>
</g>
<!-- annotations -->
<g class="pf-ann">
  <line x1="292" y1="86" x2="330" y2="52"/><line x1="330" y1="52" x2="352" y2="52"/>
  <circle cx="364" cy="52" r="9"/><text class="n" x="364" y="55.5">1</text><text x="379" y="56">PHONE AT FOREHEAD</text>
  <line x1="170" y1="112" x2="140" y2="38"/><line x1="140" y1="38" x2="118" y2="38"/>
  <circle cx="106" cy="38" r="9"/><text class="n" x="106" y="41.5">2</text><text x="92" y="42" text-anchor="end">ELASTIC STRAP</text>
  <line x1="400" y1="330" x2="430" y2="300"/>
  <circle cx="440" cy="290" r="9"/><text class="n" x="440" y="293.5">3</text><text x="452" y="270" text-anchor="end">HANDS IN FRAME</text>
</g>
</svg>'''

CSS = '''
/* ---------- head-mount side profile ---------- */
.paper .art .profile{width:min(470px,100%);height:auto;overflow:visible}
.profile .pf-ink *{stroke:#151514;stroke-width:1.6;stroke-linejoin:round;stroke-linecap:round}
.profile .pf-skin{fill:url(#pf-skin)}
.profile .pf-hair{fill:#3A3A36}
.profile .pf-shirt{fill:url(#pf-shirt)}
.profile .pf-line{fill:none}
.profile .pf-line.thin{stroke-width:1.2}
.profile .pf-band{fill:#FF5A1F}
.profile .pf-band-st{fill:none;stroke:#B83A10!important;stroke-width:1.2!important;stroke-dasharray:3 4}
.profile .pf-strap-o{fill:none;stroke-width:12!important}
.profile .pf-strap{fill:none;stroke:#FF5A1F!important;stroke-width:9!important}
.profile .pf-buckle,.profile .pf-clamp{fill:#2A2A28}
.profile .pf-phone{fill:#9C9C96}
.profile .pf-phone-edge{fill:#C8C8C2}
.profile .pf-lens{fill:#1B1B1A}
.profile .pf-lens-dot{fill:#FF5A1F;stroke:none!important}
.profile .pf-fov{fill:url(#pf-fov);stroke:none!important}
.profile .pf-fov-edge{stroke:#FF5A1F!important;stroke-width:1.2!important;stroke-dasharray:4 5;animation:dash 1.4s linear infinite}
.profile .pf-fov-axis{stroke:#FF5A1F!important;stroke-width:1!important;stroke-dasharray:1 6;opacity:.7}
.profile .pf-bench{fill:#C9C9C3}
.profile .pf-part{fill:#8E8E88}
.profile .pf-part-in{fill:#5B5B56}
.profile .pf-wrench{fill:none;stroke:#E4E4DF!important;stroke-width:5!important}
.profile .pf-wrench-h{fill:none;stroke:#E4E4DF!important;stroke-width:4!important}
.profile .pf-glove{fill:none;stroke-width:20!important}
.profile .pf-glove-c{fill:none;stroke:#55585E!important;stroke-width:17!important}
.profile .pf-ann line{stroke:#4A4A46;stroke-width:1}
.profile .pf-ann circle{fill:#FF5A1F}
.profile .pf-ann text{font-family:var(--mono);font-size:10px;letter-spacing:.1em;fill:#4A4A46}
.profile .pf-ann text.n{fill:#141413;text-anchor:middle;font-weight:500}
@media (max-width:520px){.profile .pf-ann{display:none}}
'''

h = open('contributor.html').read()
m = re.search(r'<img src="assets/headmount-illustration\.webp"[^>]*alt="Illustration of a mannequin[^"]*"[^>]*>\s*(<span class="annot".*?</span>\s*){3}', h, re.S)
assert m, 'paper art block'
h = h.replace(m.group(0), SVG + '\n    ')
h = h.replace('owow.css?v=13', 'owow.css?v=14')
open('contributor.html', 'w').write(h)
c = open('owow.css').read()
if '.profile .pf-ink' not in c:
    c += CSS
c = c.replace('.sc-rev{padding:12px;', '.sc-rev{padding:12px 12px 46px;')
open('owow.css', 'w').write(c)
print('profile installed')
