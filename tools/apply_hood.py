"""One-off patch: Captain neighbourhood hero + chat sync + globe size/glow."""
import re, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
NB = "/private/tmp/claude-501/-Users-veer-Library-Application-Support-Claude-scratch-workspaces-229dc80c-51b8-464a-b290-6389a5f0d81f-56efc922-e2fe-4ed6-bc56-6af200aa2ac7-scratch-2026-12-01-29743c/85f7f8f2-6a10-4bcd-b124-f5fff487d333/scratchpad/nb.svg"
svg = open(NB).read().strip()

k = open('captain.html').read()
m = re.search(r'  <div class="hero-vis">.*?\n  </div>\n</section>', k, re.S)
assert m, 'captain hero-vis'
new = '''  <div class="hero-vis hood-vis" data-hood>
    <div class="hood-map" role="img" aria-label="An isometric neighbourhood. Each time an invite ends in a sign-up, a route draws from you to a workshop, restaurant, factory, hotel, laundry or salon, and that place joins your team.">
      SVG_HERE
    </div>
    <span class="coord" style="top:2%;left:0">[ YOUR TEAM · <span id="team-n" class="ac">0</span> PLACES ]</span>
    <span class="coord" style="top:2%;right:0">ILLUSTRATION</span>
    <div class="ui pos-bl hood-chat" aria-label="Example invite conversation">
      <div class="ui-head"><span class="bracket">Invite in 30 seconds</span><span class="tag">Example</span></div>
      <div class="chat" data-chat data-hold="2200">
        <div class="bub me" data-msg="me">Want to earn extra in dollars doing the same work you already do?</div>
        <div class="bub" data-msg="them">How?</div>
        <div class="bub me" data-msg="me">Sign up here, takes 2 min: <u>owow.link/c/your-code</u></div>
        <div class="bub sys" data-msg="sys"><b>+1</b> joined your team</div>
      </div>
    </div>
  </div>
</section>'''.replace('SVG_HERE', svg)
k = k.replace(m.group(0), new)
k = k.replace('owow.css?v=11', 'owow.css?v=12').replace('owow.js?v=11', 'owow.js?v=12')
open('captain.html', 'w').write(k)

j = open('owow.js').read()
j = j.replace("        if (who === 'sys') { m.classList.add('show'); k++; timer = setTimeout(next, 900); return; }",
              "        if (who === 'sys') { m.classList.add('show'); box.dispatchEvent(new CustomEvent('owow:joined', { bubbles: true })); k++; timer = setTimeout(next, 900); return; }")
j = j.replace("if (k >= msgs.length) { timer = setTimeout(function () { running = false; run(); }, 4200); return; }",
              "if (k >= msgs.length) { timer = setTimeout(function () { running = false; run(); }, parseInt(box.getAttribute('data-hold') || '4200', 10)); return; }")
HOOD = open(os.path.join(ROOT, 'tools', 'hood.js')).read()
marker = "  /* ======================================================================\n     Canvas helpers"
if 'data-hood' not in j:
    j = j.replace(marker, HOOD + "\n" + marker)
open('owow.js', 'w').write(j)

c = open('owow.css').read()
if '.hood-vis' not in c:
    c += open(os.path.join(ROOT, 'tools', 'hood.css')).read()
open('owow.css', 'w').write(c)

g = open('globe3d.js').read()
g = g.replace("camera.position.z = camera.aspect < 0.9 ? 5.6 : 4.9;", "camera.position.z = camera.aspect < 0.9 ? 6.6 : 6.2;")
g = g.replace("new T.SphereGeometry(1.16, 96, 96)", "new T.SphereGeometry(1.09, 96, 96)")
g = g.replace("gl_FragColor = vec4(1.0, 0.4, 0.18, 1.0) * i * 0.32;", "gl_FragColor = vec4(1.0, 0.42, 0.2, 1.0) * i * 0.22;")
g = g.replace("vec3 rim = vec3(0.16, 0.085, 0.05);", "vec3 rim = vec3(0.09, 0.06, 0.045);")
g = g.replace("gl_PointSize = aSize*uPR*(4.9/-mv.z);", "gl_PointSize = aSize*uPR*(6.2/-mv.z);")
open('globe3d.js', 'w').write(g)
print('patched')
