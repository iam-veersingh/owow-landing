"""Replace the three Contributor overview glyphs with literal mini scenes."""
import re, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Workbench point-of-view art (gloved hands, engine part, wrench) — landscape crop
POV = '''<svg class="pov-art" viewBox="0 250 280 230" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
<defs><linearGradient id="sc-bench" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#34322F"/><stop offset="1" stop-color="#181817"/></linearGradient>
<radialGradient id="sc-lamp" cx=".5" cy=".55" r=".6"><stop offset="0" stop-color="#FF5A1F" stop-opacity=".22"/><stop offset="1" stop-color="#FF5A1F" stop-opacity="0"/></radialGradient></defs>
<rect y="200" width="280" height="300" fill="#22211F"/>
<polygon points="0,290 280,270 280,560 0,560" fill="url(#sc-bench)"/><path d="M0 290 L280 270" stroke="#fff" stroke-opacity=".14"/>
<ellipse cx="140" cy="380" rx="150" ry="120" fill="url(#sc-lamp)"/>
<g transform="translate(140 372)"><circle r="56" fill="#2a2a28" stroke="#8f8f8a" stroke-width="3"/><circle r="22" fill="#171716" stroke="#b5b5b0" stroke-width="3"/><g fill="#d0d0cb"><circle cx="0" cy="-40" r="5"/><circle cx="38" cy="-12" r="5"/><circle cx="24" cy="33" r="5"/><circle cx="-24" cy="33" r="5"/><circle cx="-38" cy="-12" r="5"/></g></g>
<g class="hand-l"><path d="M-10 560 L70 420" stroke="#45474c" stroke-width="58" stroke-linecap="round"/><path d="M70 420 L96 392" stroke="#55585e" stroke-width="40" stroke-linecap="round"/></g>
<g class="hand-r"><path d="M300 560 L214 432" stroke="#45474c" stroke-width="58" stroke-linecap="round"/><path d="M214 432 L190 404" stroke="#55585e" stroke-width="40" stroke-linecap="round"/><path d="M190 404 L170 346" stroke="#cbcbc6" stroke-width="9" stroke-linecap="round"/><circle cx="166" cy="336" r="12" fill="none" stroke="#cbcbc6" stroke-width="7"/></g>
</svg>'''

CHK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'

RECORD = f'''<div class="scene sc-rec" aria-hidden="true">
  <div class="vf">{POV}
    <i class="br tl"></i><i class="br tr"></i><i class="br bl"></i><i class="br bb"></i>
    <span class="vf-top"><span class="recp"><i></i>REC <b class="tnum" data-clock>00:24:16</b></span><span class="appn">Minute Data</span></span>
    <span class="vf-bot">{CHK}Hands and tools in frame</span>
    <span class="scanln"></span>
  </div>
  <div class="sc-row"><span>Clip 3 of today</span><span class="sc-prog"><i></i></span><span class="tnum">1–30 min</span></div>
</div>'''

REVIEW = f'''<div class="scene sc-rev" aria-hidden="true">
  <div class="rv-top">
    <div class="rv-thumb">{POV}<span class="rv-play"></span></div>
    <div class="rv-meta"><b>Engine repair · 24 min</b><span>Bogotá · uploaded today</span><span class="rv-who"><i>R</i>O’WOW reviewer</span></div>
  </div>
  <div class="rv-line"><i class="rv-head"></i><i class="rv-mk" style="left:22%"></i><i class="rv-mk" style="left:51%"></i><i class="rv-mk" style="left:78%"></i></div>
  <ul class="rv-checks">
    <li>{CHK}Hands and tools visible</li>
    <li>{CHK}Real work at a workplace</li>
    <li>{CHK}No faces or screens</li>
  </ul>
  <span class="rv-stamp">{CHK}Approved · 24 min</span>
</div>'''

PAID = f'''<div class="scene sc-pay" aria-hidden="true">
  <div class="py-head"><span>Earnings</span><span class="tag">Example</span></div>
  <div class="py-big"><b class="tnum">12.5 h</b><span>approved this period</span></div>
  <div class="py-bars">
    <div><i style="--h:42%"></i><i style="--h:58%"></i><span>Oct</span></div>
    <div><i style="--h:50%"></i><i style="--h:66%"></i><span>Nov</span></div>
    <div><i style="--h:61%"></i><i class="now" style="--h:78%"></i><span>Dec</span></div>
  </div>
  <div class="py-toast"><span class="py-ic">$</span><span><b>Payout sent · USD</b><small>Wise or bank transfer · 1st &amp; 15th</small></span><span class="py-amt">$•••</span></div>
</div>'''

h = open('contributor.html').read()
pat = re.compile(r'<div class="glyph" aria-hidden="true">\s*<svg viewBox="0 0 240 180".*?</svg>\s*</div>', re.S)
scenes = iter([RECORD, REVIEW, PAID])
h, n = pat.subn(lambda m: '<div class="glyph glyph-scene">' + next(scenes) + '</div>', h)
print('scenes replaced:', n)
h = h.replace('owow.css?v=12', 'owow.css?v=13').replace('owow.js?v=12', 'owow.js?v=13')
open('contributor.html', 'w').write(h)

c = open('owow.css').read()
if '.scene{' not in c:
    c += open('tools/scenes.css').read()
open('owow.css', 'w').write(c)
