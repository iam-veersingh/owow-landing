"""v5 polish: no network probing for clips, favicon, readable stat labels."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

js_old = """    if (!src || !btn || location.protocol === "file:" || !window.fetch) return;
    fetch(src, { method: "HEAD" }).then(function (r) {
      var ct = r.headers.get("content-type") || "";
      if (!r.ok || ct.indexOf("video") !== 0) return;
      el.classList.add("has-video"); btn.hidden = false;
      btn.addEventListener("click", function () {
        var vid = document.createElement("video");
        vid.src = src; vid.controls = true; vid.playsInline = true; vid.setAttribute("playsinline", "");
        el.appendChild(vid); el.classList.add("playing");
        var pr = vid.play(); if (pr && pr.catch) pr.catch(function () {});
      });
    }).catch(function () {});"""
js_new = """    if (!src || !btn) return;
    el.classList.add("has-video"); btn.hidden = false;
    btn.addEventListener("click", function () {
      var vid = document.createElement("video");
      vid.src = src; vid.controls = true; vid.playsInline = true; vid.setAttribute("playsinline", "");
      el.appendChild(vid); el.classList.add("playing");
      var pr = vid.play(); if (pr && pr.catch) pr.catch(function () {});
    });"""
for p in ("owow.js", "tools/parts/owow-v5.js"):
    s = open(p).read()
    assert js_old in s, p
    s = s.replace(js_old, js_new)
    s = s.replace("clip player: shows a play button only when the video file exists",
                  'clip player: set data-video="assets/clips/name.mp4" to show a play button')
    open(p, "w").write(s)

p = "tools/build_v5.py"
s = open(p).read()
R = [
    ('<figure class="clip" data-clip data-video="assets/clips/see-it-in-action.mp4" data-reveal>',
     '<!-- Real clip: put the file in assets/clips/ and set data-video="assets/clips/see-it-in-action.mp4". A play button appears. -->\n  <figure class="clip" data-clip data-video="" data-reveal>'),
    ('<figure class="hero-media" data-clip data-video="assets/clips/captain-pitch.mp4">',
     '<!-- Real clip: put the file in assets/clips/ and set data-video="assets/clips/captain-pitch.mp4". A play button appears. -->\n  <figure class="hero-media" data-clip data-video="">'),
    ('<meta name="theme-color" content="#111110">',
     '<meta name="theme-color" content="#111110">\n<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">'),
]
for a, b in R:
    assert a in s, a[:50]
    s = s.replace(a, b)
open(p, "w").write(s)

add = """
/* stats: longer labels read as sentences */
.stats .stat span{font-family:var(--sans);font-size:var(--t-sm);letter-spacing:0;text-transform:none;color:var(--fg-2);line-height:1.45;max-width:24ch}
.stats .stat span::after{display:none}
"""
for p in ("owow.css", "tools/parts/v5.css"):
    s = open(p).read()
    if "/* stats: longer labels" not in s:
        s = s.rstrip() + "\n" + add
    open(p, "w").write(s)

# favicon from the logo symbol
spr = open("tools/parts/sprite.html").read()
i = spr.index('<symbol id="logo"')
j = spr.index("</symbol>", i)
inner = spr[spr.index(">", i) + 1:j].replace("currentColor", "#FF5A1F")
fav = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-24 -24 252 252"><rect x="-24" y="-24" width="252" height="252" rx="52" fill="#111110"/>'
       + inner + "</svg>\n")
open("assets/favicon.svg", "w").write(fav)
print("ok")
