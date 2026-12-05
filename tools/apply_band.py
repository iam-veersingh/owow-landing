"""Replace the Contributor page's Captain-band diagram with a workers -> you hours flow."""
import re, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

FLOW = '''<div class="art flow-art" aria-hidden="true">
  <div class="fl-workers">
    <div class="fl-w"><span class="fl-av"><svg><use href="#i-wrench"/></svg></span><span><b>Mechanic</b><small>Workshop</small></span><span class="fl-h">+6 h</span></div>
    <div class="fl-w"><span class="fl-av"><svg><use href="#i-kitchen"/></svg></span><span><b>Cook</b><small>Restaurant</small></span><span class="fl-h">+4 h</span></div>
    <div class="fl-w"><span class="fl-av"><svg><use href="#i-factory"/></svg></span><span><b>Operator</b><small>Factory</small></span><span class="fl-h">+8 h</span></div>
  </div>
  <svg class="fl-lines" viewBox="0 0 80 180" preserveAspectRatio="none">
    <path id="fl1" d="M0 30 C40 30 40 90 80 90"/><path id="fl2" d="M0 90 L80 90"/><path id="fl3" d="M0 150 C40 150 40 90 80 90"/>
    <circle r="2.6"><animateMotion dur="1.8s" repeatCount="indefinite"><mpath href="#fl1"/></animateMotion></circle>
    <circle r="2.6"><animateMotion dur="1.8s" begin=".6s" repeatCount="indefinite"><mpath href="#fl2"/></animateMotion></circle>
    <circle r="2.6"><animateMotion dur="1.8s" begin="1.2s" repeatCount="indefinite"><mpath href="#fl3"/></animateMotion></circle>
  </svg>
  <div class="fl-you"><span class="fl-tag">You · Captain</span><b class="tnum">18 h</b><small>approved this week, from your team</small><span class="fl-note">You earn on every hour · example</span></div>
</div>'''

CSS = '''
/* ---------- captain band: team hours flow ---------- */
.paper .flow-art{display:grid;grid-template-columns:minmax(0,1.2fr) 64px minmax(0,1fr);align-items:center;gap:0;min-height:0}
.fl-workers{display:flex;flex-direction:column;gap:10px}
.fl-w{display:grid;grid-template-columns:30px 1fr auto;gap:10px;align-items:center;padding:8px 10px;border-radius:8px;background:#E6E6E1;box-shadow:0 0 0 1px var(--paper-line)}
.fl-w b{display:block;font-weight:500;font-size:var(--t-sm);color:var(--paper-ink)}
.fl-w small{display:block;font-size:var(--t-xs);color:var(--paper-ink-2)}
.fl-av{width:30px;height:30px;border-radius:50%;background:var(--paper-ink);color:var(--paper);display:grid;place-items:center}
.fl-av svg{width:15px;height:15px}
.fl-h{font-family:var(--mono);font-size:var(--t-xs);color:var(--accent);font-weight:500}
.fl-lines{width:100%;height:180px;overflow:visible}
.fl-lines path{fill:none;stroke:var(--paper-ink-2);stroke-width:1.2;stroke-dasharray:3 4;vector-effect:non-scaling-stroke}
.fl-lines circle{fill:var(--accent)}
.fl-you{display:flex;flex-direction:column;gap:4px;padding:16px;border-radius:10px;background:var(--paper-ink);color:var(--paper);box-shadow:0 20px 40px -20px rgba(0,0,0,.5)}
.fl-you b{font-weight:300;font-size:2.4rem;line-height:1;letter-spacing:-.04em}
.fl-you small{color:#A3A39E;font-size:var(--t-xs)}
.fl-tag{font-family:var(--mono);font-size:var(--t-2xs);letter-spacing:.12em;text-transform:uppercase;color:var(--accent)}
.fl-note{margin-top:6px;padding-top:8px;border-top:1px solid rgba(255,255,255,.12);font-family:var(--mono);font-size:var(--t-2xs);letter-spacing:.08em;text-transform:uppercase;color:#A3A39E}
@media (max-width:640px){.paper .flow-art{grid-template-columns:1fr}.fl-lines{display:none}.fl-you{margin-top:10px}}
'''

h = open('contributor.html').read()
m = re.search(r'<div class="art" aria-hidden="true">\s*<svg viewBox="0 0 320 200".*?</svg>\s*</div>', h, re.S)
assert m, 'band art'
h = h.replace(m.group(0), FLOW)
h = h.replace('owow.css?v=14', 'owow.css?v=15')
open('contributor.html', 'w').write(h)
c = open('owow.css').read()
if '.flow-art' not in c:
    c += CSS
open('owow.css', 'w').write(c)
print('band installed')
