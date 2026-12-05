"""Use the Blender head-mount render everywhere the old drawings appeared."""
import re, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

HERO = '''<div class="render-wrap">
        <img src="assets/headmount-render.webp" width="1140" height="1300" alt="A white display bust wearing an orange elastic head strap. A phone is clamped at forehead level, and an orange beam from its lens falls on a gear and wrench on a work tile below." loading="lazy">
        <span class="callout" style="left:6%;top:9%"><b>1</b>Phone at forehead, lens out</span>
        <span class="callout r" style="right:0;top:3%"><b>2</b>Elastic strap</span>
        <span class="callout" style="left:52%;top:79%"><b>3</b>Your hands stay in frame</span>
      </div>'''
SMALL = '<img class="render-mini" src="assets/headmount-render.webp" width="1140" height="1300" alt="" loading="lazy">'

h = open('contributor.html').read()
h, n1 = re.subn(r'<svg class="profile" viewBox.*?</svg>', HERO, h, count=1, flags=re.S)
h, n2 = re.subn(r'<svg class="profile mini".*?</svg>', SMALL, h, flags=re.S)
h = re.sub(r'owow\.css\?v=\d+', 'owow.css?v=16', h)
open('contributor.html', 'w').write(h)
k = open('captain.html').read()
k, n3 = re.subn(r'<svg class="profile mini".*?</svg>', SMALL, k, flags=re.S)
k = re.sub(r'owow\.css\?v=\d+', 'owow.css?v=16', k)
open('captain.html', 'w').write(k)
c = open('owow.css').read()
if '.render-wrap' not in c:
    c += '''
/* ---------- head-mount product render ---------- */
.render-wrap{position:relative;width:min(440px,100%);margin-inline:auto}
.render-wrap img{display:block;width:100%;height:auto}
.callout{position:absolute;display:inline-flex;align-items:center;gap:8px;padding:5px 10px 5px 5px;border-radius:999px;background:rgba(244,244,240,.92);box-shadow:0 0 0 1px var(--paper-line),0 6px 16px -8px rgba(0,0,0,.25);font-family:var(--mono);font-size:var(--t-2xs);letter-spacing:.08em;text-transform:uppercase;color:var(--paper-ink);white-space:nowrap}
.callout b{display:grid;place-items:center;width:18px;height:18px;border-radius:50%;background:var(--accent);color:var(--paper-ink);font-weight:500;font-size:10px}
.app .mount .render-mini{width:150px;height:auto}
.paper-band .art .render-mini{width:min(230px,70%);height:auto}
@media (max-width:520px){.callout{font-size:9px;padding:4px 8px 4px 4px}}
'''
open('owow.css', 'w').write(c)
print('replaced', n1, n2, n3)
