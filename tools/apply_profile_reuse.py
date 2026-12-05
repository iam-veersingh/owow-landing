"""Reuse the side-profile SVG where the old mannequin image still appears."""
import re, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
h = open('contributor.html').read()
svg = re.search(r'<svg class="profile".*?</svg>', h, re.S).group(0)
small = re.sub(r'<g class="pf-ann">.*?</g>', '', svg, flags=re.S).replace('class="profile"', 'class="profile mini" aria-hidden="true"', 1)
small = re.sub(r' role="img" aria-label="[^"]*"', '', small)
h = h.replace('<div class="mount"><img src="assets/headmount-illustration.webp" width="1303" height="1598" alt="" loading="lazy"></div>', '<div class="mount">' + small + '</div>')
open('contributor.html', 'w').write(h)
k = open('captain.html').read()
k = re.sub(r'<img src="assets/headmount-illustration\.webp"[^>]*>', small, k)
k = k.replace('owow.css?v=12', 'owow.css?v=15')
open('captain.html', 'w').write(k)
c = open('owow.css').read()
if '.profile.mini' not in c:
    c += '\n.app .mount .profile.mini{width:170px;height:auto}\n.paper-band .art .profile.mini{width:min(260px,80%);height:auto}\n'
open('owow.css', 'w').write(c)
print('reused')
