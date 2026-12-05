"""Build contributor.html and captain.html (v5, marketing feedback release).

Run:  python3 tools/build_v5.py
Shared parts live in tools/parts/. Both pages carry two identical forms (hero + bottom);
IDs are prefixed (h- / b-) and the JS in owow.js wires every form by data attributes.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = os.path.join(ROOT, "tools", "parts")
CSS_V, JS_V = "32", "22"

APP_STORE = "https://apps.apple.com/us/app/-/id6760918280"
GOOGLE_PLAY = "https://play.google.com/store/apps/details?id=com.bakerdata.minute"


def part(name):
    return open(os.path.join(PARTS, name), encoding="utf-8").read()


def ico(name):
    return '<svg aria-hidden="true"><use href="#%s"/></svg>' % name


ARR = ico("i-arr")
CHK = ico("i-chk")

EXTRA_ICONS = """
    <symbol id="i-play" viewBox="0 0 24 24"><path d="M8 5.2v13.6c0 .8.9 1.3 1.6.8l10.2-6.8a1 1 0 0 0 0-1.6L9.6 4.4C8.9 3.9 8 4.4 8 5.2z" fill="currentColor"/></symbol>
    <symbol id="i-apple" viewBox="0 0 24 24"><path fill="currentColor" d="M16.4 12.7c0-2.4 2-3.6 2.1-3.7-1.1-1.7-2.9-1.9-3.5-1.9-1.5-.2-2.9.9-3.7.9-.8 0-1.9-.9-3.2-.8-1.6 0-3.1 1-4 2.4-1.7 3-.4 7.4 1.2 9.8.8 1.2 1.8 2.5 3 2.4 1.2 0 1.7-.8 3.1-.8 1.5 0 1.9.8 3.2.8 1.3 0 2.2-1.2 3-2.4.9-1.4 1.3-2.7 1.3-2.8-.1 0-2.5-1-2.5-3.9zM14 5.6c.7-.8 1.1-1.9 1-3-1 0-2.1.7-2.8 1.5-.6.7-1.2 1.8-1 2.9 1 .1 2.1-.6 2.8-1.4z"/></symbol>
    <symbol id="i-gplay" viewBox="0 0 24 24"><path fill="currentColor" d="M5.2 2.6c-.5.3-.8.8-.8 1.5v15.8c0 .7.3 1.2.8 1.5l9.1-9.4zM15.6 13.4l2.6 2.6-10.7 6c-.4.2-.9.3-1.3.2zM19.5 9.4l2 1.1c1 .6 1 2.3 0 2.9l-2 1.1-2.9-2.6zM7.5 2l10.7 6-2.6 2.6-9.4-8.8c.4-.1.9 0 1.3.2z"/></symbol>
    <symbol id="i-hand" viewBox="0 0 24 24"><path d="M8 12.5V6a1.5 1.5 0 0 1 3 0v5M11 10.5V4.5a1.5 1.5 0 0 1 3 0V11M14 10.5V6a1.5 1.5 0 0 1 3 0v6M17 10a1.5 1.5 0 0 1 3 0v5.5A5.5 5.5 0 0 1 14.5 21h-1.2c-2 0-3.6-.9-4.7-2.5L4.9 13a1.6 1.6 0 0 1 2.5-2l.6.8" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></symbol>
    <symbol id="i-steady" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/></g></symbol>
    <symbol id="i-noface" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><circle cx="12" cy="12" r="8.5"/><path d="M9 10h.01M15 10h.01M9 15c1.7 1.2 4.3 1.2 6 0M4.5 4.5l15 15"/></g></symbol>
    <symbol id="i-support" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4 14v-2a8 8 0 0 1 16 0v2"/><rect x="3" y="13" width="4" height="6" rx="1.5"/><rect x="17" y="13" width="4" height="6" rx="1.5"/><path d="M19 19c0 1.5-1.5 2.5-4 2.5h-2"/></g></symbol>
    <symbol id="i-alert" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3.5l9.5 16.5h-19z"/><path d="M12 10v4.5M12 17.5h.01"/></g></symbol>
    <symbol id="i-pause" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M10 9v6M14 9v6"/></g></symbol>
    <symbol id="i-globe" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/></g></symbol>
    <symbol id="i-store" viewBox="0 0 24 24"><path d="M4 10v10h16V10M3 10l1.5-6h15L21 10M3 10a2.5 2.5 0 0 0 5 0 2.5 2.5 0 0 0 5 0 2.5 2.5 0 0 0 5 0 2.5 2.5 0 0 0 3 2.4M10 20v-5h4v5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"/></symbol>
    <symbol id="i-smile" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M8.5 14c1.9 2 5.1 2 7 0M9 9.5h.01M15 9.5h.01"/></g></symbol>
    <symbol id="i-ear" viewBox="0 0 24 24"><path d="M7 9a5 5 0 0 1 10 0c0 3-3 4-3 7a3 3 0 0 1-5.5 1.6M10 9a2 2 0 0 1 4 0" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></symbol>
    <symbol id="i-bolt" viewBox="0 0 24 24"><path d="M13 3L5 13.5h6L10 21l8-10.5h-6z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></symbol>
    <symbol id="i-list" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M10 6h10M10 12h10M10 18h10"/><path d="M4 6l1 1 2-2M4 12l1 1 2-2M4 18l1 1 2-2"/></g></symbol>
    <symbol id="i-heart" viewBox="0 0 24 24"><path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.4 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></symbol>
    <symbol id="i-trend" viewBox="0 0 24 24"><path d="M3 17l6-6 4 4 8-8M15 7h6v6" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></symbol>
    <symbol id="i-x" viewBox="0 0 24 24"><path d="M7 7l10 10M17 7L7 17" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></symbol>
    <symbol id="i-mic-off" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M4 4l16 16"/></g></symbol>
    <symbol id="i-box" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"><path d="M3.5 7.5L12 3l8.5 4.5v9L12 21l-8.5-4.5z"/><path d="M3.5 7.5L12 12l8.5-4.5M12 12v9"/></g></symbol>
"""


def sprite():
    s = part("sprite.html")
    return s.replace("\n</svg>", EXTRA_ICONS + "</svg>")


def head(title, desc, extra=""):
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>%s</title>
<meta name="description" content="%s">
<meta name="theme-color" content="#111110">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
%s<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@300;400;500;600&family=Geist+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="owow.css?v=%s">
</head>
<body>
""" % (title, desc, title, desc, extra, CSS_V)


def stores(cls=""):
    return ('<div class="stores %s">'
            '<a class="store" href="%s" target="_blank" rel="noopener">%s<span><small>Download on the</small><b>App Store</b></span></a>'
            '<a class="store" href="%s" target="_blank" rel="noopener">%s<span><small>Get it on</small><b>Google Play</b></span></a>'
            '</div>') % (cls, APP_STORE, ico("i-apple"), GOOGLE_PLAY, ico("i-gplay"))


# ------------------------------------------------------------------ forms
PHONE_OPTS = """<option value="">Select your phone</option>
            <optgroup label="iPhone"><option value="iphone-ok">iPhone 12, 13, 14, 15, 16 or 17</option><option value="iphone-e">iPhone 16e or 17e</option><option value="iphone-old">iPhone 11 or older</option></optgroup>
            <optgroup label="Android"><option value="pixel-ok">Google Pixel 6 or newer</option><option value="samsung-ok">Samsung Galaxy S21 or newer</option><option value="android-other">Another Android phone</option></optgroup>"""


def contributor_form(p, hero=False):
    h = "h2" if hero else "h3"
    attrs = ' data-hero-form' if hero else ''
    return """<form class="form%(cls)s" id="%(p)s-form" data-form="contributor" novalidate%(attrs)s>
      <div class="form-head" data-f="head">
        <div class="prog" aria-hidden="true"><span data-f="prog-l">Step 1 of 2</span><span class="bar"><i data-f="prog-b"></i></span></div>
        <%(h)s class="form-title" data-f="title">Check if you qualify</%(h)s>
      </div>
      <fieldset class="fs" data-f="s1">
        <legend class="sr">Check if you qualify</legend>
        <div class="field"><label for="%(p)s-country">Where do you live?</label><select class="input" id="%(p)s-country" data-f="country" name="country" required autocomplete="country-name"><option value="">Select your country</option></select></div>
        <div class="field"><label for="%(p)s-phone">Which phone do you have?</label>
          <select class="input" id="%(p)s-phone" data-f="phone" name="phone_model" required>
            %(phones)s
          </select></div>
        <div class="field"><label for="%(p)s-job">What’s your job?</label><select class="input" id="%(p)s-job" data-f="job" name="job" required><option value="">Select your job</option></select></div>
        <div data-f="verdict" aria-live="polite"></div>
        <button class="btn btn-primary btn-lg btn-block" type="button" data-f="next">Continue%(arr)s</button>
      </fieldset>
      <fieldset class="fs" data-f="s2" hidden>
        <legend class="sr">Your contact details</legend>
        <div class="field"><label for="%(p)s-name">Full name</label><input class="input" id="%(p)s-name" data-f="name" name="name" autocomplete="name" placeholder="Your name" required></div>
        <div class="field"><label for="%(p)s-wa">WhatsApp number</label>
          <div class="tel"><span class="cc" data-f="cc" aria-label="Country code">+</span><input class="input" id="%(p)s-wa" data-f="wa" name="whatsapp" type="tel" inputmode="tel" autocomplete="tel-national" placeholder="300 000 0000" required></div>
          <span class="hint">We send your invitation code and next steps here. No spam.</span></div>
        <button type="button" class="linkbtn" data-f="ref-toggle" data-ref-toggle>I have an invite code from a Captain</button>
        <div class="field" data-f="ref-wrap" data-ref-wrap hidden><label for="%(p)s-ref">Captain’s invite code</label><input class="input" id="%(p)s-ref" data-f="ref" data-ref name="invite_code" placeholder="e.g. CAP-4821" autocomplete="off"></div>
        <button class="btn btn-primary btn-lg btn-block" type="submit" data-f="submit">Apply now%(arr)s</button>
        <button type="button" class="linkbtn" data-f="back">Back to step 1</button>
      </fieldset>
      <div data-f="s3" hidden class="done" tabindex="-1">
        <span class="okb">%(chk)s</span>
        <h3>You’re in. <span class="dim">Check WhatsApp.</span></h3>
        <p class="t-2">We’ll message you with your invitation code, your country’s rate and what to do next:</p>
        <ol><li>Order a head mount. It takes at least 3 days to arrive, and the cost is covered 100%%, up to US$20.</li><li>Install the Minute Data app with your invitation code and submit a 1-minute test video.</li><li>Record your first real clips at work, as early as this week.</li></ol>
        %(stores)s
      </div>
      <p class="formfoot" data-f="foot">Takes 2 minutes · No fees, ever · <a href="https://owowlabs.ai/terms">Terms</a> and <a href="https://owowlabs.ai/privacy">privacy</a></p>
    </form>""" % dict(p=p, h=h, attrs=attrs, cls=" form-hero" if hero else "", phones=PHONE_OPTS, arr=ARR, chk=CHK, stores=stores())


def captain_form(p, hero=False):
    h = "h2" if hero else "h3"
    attrs = ' data-hero-form' if hero else ''
    hours = "".join(
        '<input type="radio" name="hours" id="%s-h%d" data-f="hours" value="%s"%s><label for="%s-h%d">%s</label>'
        % (p, i, v, " checked" if i == 1 else "", p, i, t)
        for i, (v, t) in enumerate((("<5", "Under 5"), ("5-10", "5–10"), ("10-20", "10–20"), ("20+", "20+")), 1))
    return """<form class="form%(cls)s" id="%(p)s-form" data-form="captain" novalidate%(attrs)s>
      <div class="form-head" data-f="head">
        <div class="prog" aria-hidden="true"><span>2-minute form</span><span class="bar"><i style="width:100%%"></i></span></div>
        <%(h)s class="form-title">Become a Captain</%(h)s>
      </div>
      <div class="fs" data-f="s1">
        <div class="field"><label for="%(p)s-name">Full name</label><input class="input" id="%(p)s-name" data-f="name" name="name" autocomplete="name" placeholder="Your name" required></div>
        <div class="field-row">
          <div class="field"><label for="%(p)s-country">Country</label><select class="input" id="%(p)s-country" data-f="country" name="country" required autocomplete="country-name"><option value="">Select</option></select></div>
          <div class="field"><label for="%(p)s-city">City</label><input class="input" id="%(p)s-city" data-f="city" name="city" autocomplete="address-level2" placeholder="Your city" required></div>
        </div>
        <div class="field"><label for="%(p)s-wa">WhatsApp number</label>
          <div class="tel"><span class="cc" data-f="cc" aria-label="Country code">+</span><input class="input" id="%(p)s-wa" data-f="wa" name="whatsapp" type="tel" inputmode="tel" autocomplete="tel-national" placeholder="Your number" required></div></div>
        <div class="field"><span class="lab" id="%(p)s-hl">Hours a week you can recruit</span>
          <div class="seg" role="radiogroup" aria-labelledby="%(p)s-hl">%(hours)s</div></div>
        <button class="btn btn-primary btn-lg btn-block" type="submit" data-f="submit">Become a Captain%(arr)s</button>
      </div>
      <div data-f="s2" hidden class="done" tabindex="-1">
        <span class="okb">%(chk)s</span>
        <h3>Application sent. <span class="dim">Check WhatsApp.</span></h3>
        <p class="t-2">Here’s what happens next:</p>
        <ol><li>We review your application and message you on WhatsApp.</li><li>Once accepted, you get your personal link and join the Captain group right away.</li><li>Learn the winning pitch from other Captains and invite your first contributors.</li></ol>
      </div>
      <p class="formfoot" data-f="foot">Takes 2 minutes · No fees, ever · <a href="https://owowlabs.ai/terms">Terms</a> and <a href="https://owowlabs.ai/privacy">privacy</a></p>
    </form>""" % dict(p=p, h=h, attrs=attrs, cls=" form-hero" if hero else "", hours=hours, arr=ARR, chk=CHK)


# ------------------------------------------------------------------ shared chrome
def topbar(live, msg, href, long_txt, short_txt):
    return """<div class="topbar" role="region" aria-label="Announcement">
  <span class="live"><i></i>%s</span>
  <span class="msg">%s</span>
  <a href="%s"><span class="long">%s&nbsp;</span>%s <span class="box">%s</span></a>
</div>
""" % (live, msg, href, long_txt, short_txt, ARR)


def nav(sub, links, cta):
    return """<header class="nav">
  <div class="nav-in">
    <a class="logo" href="https://owowlabs.ai" aria-label="O'WOW home"><svg aria-hidden="true"><use href="#logo"/></svg>O’WOW<span class="sub">%s</span></a>
    <nav class="nav-links" aria-label="Page sections">%s</nav>
    <div class="nav-cta"><a class="btn btn-primary btn-sm" href="#apply" data-to-form>%s%s</a></div>
  </div>
</header>
""" % (sub, "".join('<a href="%s">%s</a>' % l for l in links), cta, ARR)


def footer(label, h3, cta, tagline, cols):
    return """<div class="mcta"><a class="btn btn-primary btn-lg btn-block" href="#apply" data-to-form>%(cta)s%(arr)s</a></div>

<footer class="frame">
  <div class="matrix">
    <canvas data-matrix aria-hidden="true"></canvas>
    <div class="over">
      <span class="label">%(label)s</span>
      <h3>%(h3)s</h3>
      <a class="btn btn-primary" href="#apply" data-to-form>%(cta)s%(arr)s</a>
    </div>
  </div>
  <div class="foot">
    <div><a class="logo" href="https://owowlabs.ai"><svg aria-hidden="true"><use href="#logo"/></svg>O’WOW</a><p>%(tag)s</p></div>
    %(cols)s
    <div><h5>Social</h5><ul><li><a href="https://www.linkedin.com/company/owow-talents/">LinkedIn</a></li><li><a href="https://x.com/OwowTalents">X</a></li></ul></div>
  </div>
  <div class="legal"><span>© OWOW Talents Inc · 2026</span><span><a href="https://owowlabs.ai/terms">Terms</a> · <a href="https://owowlabs.ai/privacy">Privacy</a></span><span>Palo Alto, CA</span></div>
</footer>
""" % dict(cta=cta, arr=ARR, label=label, h3=h3, tag=tagline, cols=cols)


def faq(items):
    out = []
    for i, (q, a) in enumerate(items):
        out.append('<details%s><summary>%s<span class="pm"><svg aria-hidden="true"><use href="#i-plus"/></svg></span></summary><p>%s</p></details>'
                   % (" open" if i == 0 else "", q, a))
    return "\n      ".join(out)


JOBS = [
    ("Commercial cleaning", "Offices, hospitals, schools, malls"),
    ("Restaurants and commercial kitchens", "Cooking, prep, dishwashing"),
    ("Food production", "Bakeries, packing, processing"),
    ("Hotels", "Housekeeping, laundry, maintenance"),
    ("Construction and renovation", "Masonry, carpentry, painting, finishing"),
    ("Plumbing, HVAC and electrical", "Installation and repair"),
    ("Vehicle service and repair", "Mechanics, bodywork, tires"),
    ("Warehouses and logistics", "Picking, packing, loading"),
    ("Manufacturing and production", "Assembly lines, machine operation"),
    ("Workshops and fabrication", "Welding, metalwork, woodwork"),
    ("Farm and field work", "Planting, harvesting, sorting"),
    ("Industrial laundry", "Washing, folding, pressing"),
    ("Event setup and teardown", "Stages, furniture, lighting"),
    ("Hair salons and barbershops", "Cutting, styling, coloring"),
    ("Retail and stores", "Stocking, packing, displays"),
]
COUNTRIES = ["Argentina", "Belize", "Bolivia", "Brazil", "Chile", "Colombia", "Costa Rica", "Ecuador", "El Salvador", "Guatemala",
             "Honduras", "Mexico", "Nicaragua", "Panama", "Paraguay", "Peru", "South Africa", "Ukraine", "Uruguay", "Venezuela"]


def jobs_list(cls="jobs-list"):
    return '<ul class="%s">%s</ul>' % (cls, "".join("<li><span><b>%s</b><span>%s</span></span></li>" % j for j in JOBS))


# ================================================================== CONTRIBUTOR
def contributor():
    tri = part("tri.html")
    tri = tri.replace('<p>Wear the head mount, press record in Minute Data and do your job. Clips of 1 to 30 minutes.</p>',
                      '<p>Wear the head mount, press record and do your job. Clips of 1 to 30 minutes.</p>')
    tri = tri.replace('<div class="row-cta"><a class="pill" href="#trust">What we record</a></div>',
                      '<div class="row-cta"><a class="pill" href="#habits">What gets approved</a></div>')
    tri = tri.replace('<a class="pill" href="#how">See the steps</a><a class="pill" href="#habits">What gets approved</a>',
                      '<a class="pill" href="#how">See the steps</a>')
    tri = tri.replace('<span class="py-amt">$•••</span>', '<span class="py-amt">USD</span>')
    tri = tri.replace('<small>Wise or bank transfer · 1st &amp; 15th</small>', '<small>Wise or bank transfer · twice a month</small>')
    tri = tri.replace('<li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>No faces or screens</li>',
                      '<li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>Camera steady</li>')

    H = []
    H.append(head("Minute Data · Get paid to record your work · O'WOW",
                  "Snap and record. Wear your phone on a head mount while you work and earn US dollars for every approved hour. We only need your hands, never your face.",
                  '<link rel="preload" as="image" href="assets/scene-worker.webp">\n'))
    H.append(sprite())
    H.append(topbar("Now live", "[ Minute Data ] · Paid in US dollars for every approved hour · Head mount covered up to $20",
                    "captain.html", "Know other workers?", "Become a Captain"))
    H.append(nav("Minute Data", [("#action", "See it in action"), ("#habits", "What gets approved"), ("#how", "How it works"),
                                 ("#qualify", "Who qualifies"), ("#faq", "FAQ")], "Check if I qualify"))
    H.append("""
<main class="frame">

<!-- HERO: copy + scene on the left, the form above the fold on the right -->
<section class="blk hero v5" aria-labelledby="hero-h">
  <div class="hero-glow" aria-hidden="true"></div>
  <div class="hero-copy">
    <div class="top">
      <span class="label">Extra income in US dollars<span class="cur"></span></span>
      <h1 id="hero-h">Same job. Same shift. <span class="dim">Now paid to record it.</span></h1>
      <p class="lede"><b>Snap and record.</b> Wear your phone on a head mount while you do your normal work, and get paid in US dollars for every approved hour.</p>
      <ul class="hero-points"><li>%(chk)sKeep your current job</li><li>%(chk)sPaid twice a month</li><li>%(chk)sNo fees, ever</li></ul>
    </div>
  </div>
  <figure class="hero-media">
    <img src="assets/scene-worker.webp" width="1920" height="1200" fetchpriority="high" alt="Illustration: a worker at a workbench wears an orange head strap with a phone at forehead level. A soft orange beam from the phone falls on their hands as they work on a gear.">
    <div class="media-top"><span class="chip"><span class="rec-dot"></span>REC <span class="tnum" data-clock>00:24:16</span></span><span class="chip">%(chk)sHands in frame</span></div>
    <figcaption class="media-cap"><span><b>Your normal shift, recorded hands-first</b><span>Phone at forehead level · elastic head mount</span></span><a class="media-link" href="#action">See it in action%(arr)s</a></figcaption>
  </figure>
  <div class="hero-form">
    %(form_h)s
  </div>
</section>

<!-- STATS -->
<section class="blk flush" aria-label="Program at a glance">
  <div class="stats">
    <div class="stat"><b data-count="100" data-suffix="%%">100%%</b><span>Head mount expense covered, up to $20</span></div>
    <div class="stat stat-team"><div class="avs" aria-hidden="true"><i>EN</i><i>ES</i><i>PT</i><em></em></div><span>Dedicated support team, in your language</span></div>
    <div class="stat"><b data-count="2" data-suffix="×">2×</b><span>Payouts a month, in US dollars</span></div>
    <div class="stat"><b>3–5</b><span>Days to review each clip</span></div>
  </div>
</section>

<!-- SEE IT IN ACTION -->
<section class="blk" id="action" aria-labelledby="ov-h">
  <div class="head-row" data-reveal>
    <div class="head">
      <span class="label">See it in action</span>
      <h2 id="ov-h">You work. Your phone records. <span class="dim">We review and pay.</span></h2>
    </div>
    <p class="head-note">We don’t need anyone’s face or audio. <b>We only need you to film your hands at work.</b></p>
  </div>
  <!-- Real clip: put the file in assets/clips/ and set data-video="assets/clips/see-it-in-action.mp4". A play button appears. -->
  <figure class="clip" data-clip data-video="" data-reveal>
    <img src="assets/clip-pov.webp" width="1920" height="1080" loading="lazy" alt="First-person view from the head-mounted phone: two hands at a workbench working on a gear, with screwdrivers, a parts tray and a toolbox nearby.">
    <i class="br tl"></i><i class="br tr"></i><i class="br bl"></i><i class="br bb"></i>
    <span class="tbox" style="left:39.6%%;top:46.5%%;width:7.6%%;height:12.5%%"><em>Hand</em></span>
    <span class="tbox" style="left:54.3%%;top:49.6%%;width:7.6%%;height:12.5%%"><em>Hand</em></span>
    <div class="clip-top"><span class="chip"><span class="rec-dot"></span>REC <span class="tnum" data-clock>00:12:40</span></span><span class="chip">What the phone sees</span></div>
    <div class="clip-bot">
      <span class="chip yes">%(chk)sHands</span><span class="chip yes">%(chk)sTools</span><span class="chip yes">%(chk)sYour work</span>
      <span class="chip no"><svg aria-hidden="true"><use href="#i-x"/></svg>Faces</span><span class="chip no"><svg aria-hidden="true"><use href="#i-x"/></svg>Audio</span>
    </div>
    <button class="play" type="button" data-play hidden aria-label="Play the clip">%(play)s</button>
  </figure>
%(tri)s
</section>

<!-- WHAT GETS APPROVED (paper) -->
<section class="blk" id="habits" aria-labelledby="wear-h">
  <div class="paper on-paper" data-reveal>
    <div class="stack">
      <span class="label">What gets approved</span>
      <h2 id="wear-h">Hands in the shot. <span class="dim">Camera steady.</span></h2>
      <p class="lede">You’re paid for approved hours, so these six habits matter. Make sure you’re allowed to record at your workplace before you start.</p>
      <ul class="checklist icons">
        <li><span class="n" aria-hidden="true">%(i_head)s</span><span><b>Phone at forehead level</b>Tilted down a little, lens facing your work.</span></li>
        <li class="key"><span class="n" aria-hidden="true">%(i_hand)s</span><span><b>Show your hands as much as possible</b>Keep both hands and your tools in the middle of the frame.</span></li>
        <li class="key"><span class="n" aria-hidden="true">%(i_steady)s</span><span><b>Keep the camera steady</b>Move your head slowly. Avoid quick turns and shaking.</span></li>
        <li><span class="n" aria-hidden="true">%(i_sun)s</span><span><b>Good lighting</b>Work where your hands and tools are clearly visible.</span></li>
        <li><span class="n" aria-hidden="true">%(i_build)s</span><span><b>Real work only</b>Your normal tasks at a commercial workplace, not at home.</span></li>
        <li><span class="n" aria-hidden="true">%(i_noface)s</span><span><b>No faces or screens</b>Point the camera at your work, not at people or screens.</span></li>
      </ul>
    </div>
    <div class="art photo-art">
      <figure class="render-wrap photo">
        <img src="assets/headmount-studio.webp" width="1280" height="1600" loading="lazy" alt="Studio product shot: a white display bust wearing an orange elastic head strap, with a phone clamped at forehead level. An orange beam from the phone's lens falls on a gear and wrench on a small work tile.">
        <span class="callout" style="left:4%%;top:13%%"><b>1</b>Phone at forehead, lens out</span>
        <span class="callout" style="right:4%%;top:7%%"><b>2</b>Elastic strap</span>
        <span class="callout" style="left:42%%;top:80%%"><b>3</b>Hands stay in frame</span>
        <figcaption class="photo-cap"><span>Fig. 01 · Recording setup</span><span>Any elastic head mount</span></figcaption>
      </figure>
    </div>
  </div>
</section>
""" % dict(chk=CHK, arr=ARR, play=ico("i-play"), form_h=contributor_form("h", hero=True), tri=tri,
           i_head=ico("i-head"), i_hand=ico("i-hand"), i_steady=ico("i-steady"), i_sun=ico("i-sun"),
           i_build=ico("i-building"), i_noface=ico("i-noface")))

    H.append("""
<!-- HOW IT WORKS -->
<section class="blk" id="how" aria-labelledby="how-h">
  <div class="head-row" data-reveal>
    <div class="head">
      <span class="label">How it works</span>
      <h2 id="how-h">Five steps from form <span class="dim">to first payout.</span></h2>
    </div>
    <p>Select a step to see exactly what you’ll see on your phone.</p>
  </div>
  <div class="stepper" data-stepper data-autoplay="3600" data-reveal>
    <div class="steps" role="tablist" aria-label="Steps to start earning" aria-orientation="vertical">
      <button class="step" role="tab" id="t1" aria-controls="p1" aria-selected="true"><span class="n">01</span><span><b>Fill out the form</b><small>Your country, phone and job. You see right away if you qualify.</small></span><span class="tag">2 min</span></button>
      <button class="step" role="tab" id="t2" aria-controls="p2" aria-selected="false"><span class="n">02</span><span><b>Get your head mount</b><small>Order an elastic phone head mount. It takes at least 3 days to arrive, and the cost is covered 100%%, up to $20.</small></span><span class="tag">3+ days</span></button>
      <button class="step" role="tab" id="t3" aria-controls="p3" aria-selected="false"><span class="n">03</span><span><b>Install Minute Data</b><small>Install the Minute Data app with the invitation code we send you. Submit a 1-minute test video offline.</small></span><span class="tag">5 min</span></button>
      <button class="step" role="tab" id="t4" aria-controls="p4" aria-selected="false"><span class="n">04</span><span><b>Record your real work</b><small>Record clips of 1 to 30 minutes while you do your normal job.</small></span><span class="tag">Your shift</span></button>
      <button class="step" role="tab" id="t5" aria-controls="p5" aria-selected="false"><span class="n">05</span><span><b>Get reviewed and paid</b><small>A real person reviews each clip. Approved hours are paid in US dollars.</small></span><span class="tag">3–5 days</span></button>
    </div>
    <div class="screen-wrap" aria-live="polite">
      <div class="panel" id="p1" role="tabpanel" aria-labelledby="t1">
        <div class="panel-top"><span class="bracket">[ Step 01 / 05 ]</span><span class="tag">2 minutes</span></div>
        <div class="panel-vis">
          <div class="app">
            <div class="app-bar"><span>Apply</span><span>Step 1 of 2</span></div>
            <h4>Check if you qualify</h4>
            <div class="fld">Colombia<span>Country</span></div>
            <div class="fld">iPhone 13<span>Phone</span></div>
            <div class="fld">Vehicle service and repair<span>Job</span></div>
            <div class="ok">%(chk)sYou qualify. Add your WhatsApp to finish.</div>
          </div>
        </div>
        <div class="panel-foot"><p>Your invitation code, next steps and your country’s rate arrive on WhatsApp, in English, Español or Português.</p><button class="btn btn-ghost btn-sm" data-next type="button">Next step%(arr)s</button></div>
      </div>
      <div class="panel" id="p2" role="tabpanel" aria-labelledby="t2" hidden>
        <div class="panel-top"><span class="bracket">[ Step 02 / 05 ]</span><span class="tag ac">Covered 100%%, up to $20</span></div>
        <div class="panel-vis">
          <div class="app">
            <div class="app-bar"><span>Head mount</span><span>Any brand</span></div>
            <div class="mount"><img class="render-mini" src="assets/headmount-render.webp" width="1140" height="1300" alt="" loading="lazy"></div>
            <div class="row"><span class="av">%(i_box)s</span><span>Delivery<small>Takes at least 3 days</small></span><span class="tg">Order early</span></div>
            <div class="row"><span class="av">%(i_dollar)s</span><span>Covered 100%%, up to US$20<small>Added to a payout after 20 approved hours</small></span><span class="tg">Keep receipt</span></div>
          </div>
        </div>
        <div class="panel-foot"><p>Order any elastic head mount that holds your phone at forehead level. Keep the receipt and we add the cost to a payout.</p><button class="btn btn-ghost btn-sm" data-next type="button">Next step%(arr)s</button></div>
      </div>
      <div class="panel" id="p3" role="tabpanel" aria-labelledby="t3" hidden>
        <div class="panel-top"><span class="bracket">[ Step 03 / 05 ]</span><span class="tag">iPhone · Android</span></div>
        <div class="panel-vis">
          <div class="app">
            <div class="app-bar"><span>Minute Data</span><span>Setup</span></div>
            <div class="row"><span class="av">%(i_link)s</span><span>Invitation code<small>Sent to you on WhatsApp</small></span><span class="tg ok">Applied</span></div>
            <div class="row"><span class="av">%(i_camera)s</span><span>Test video · 1 min<small>Recorded offline</small></span><span class="tg ok">Submitted</span></div>
            <div class="row"><span class="av">%(i_head)s</span><span>Phone angle<small>Forehead level, tilted down</small></span><span class="tg">Pass</span></div>
          </div>
        </div>
        <div class="panel-foot"><p>Download the app, enter your invitation code and record a 1-minute test. It helps your real clips get approved.</p>%(stores)s</div>
      </div>
      <div class="panel" id="p4" role="tabpanel" aria-labelledby="t4" hidden>
        <div class="panel-top"><span class="bracket">[ Step 04 / 05 ]</span><span class="tag">Clips of 1–30 min</span></div>
        <div class="panel-vis">
          <div class="app">
            <div class="app-bar"><span>Today</span><span>3 clips</span></div>
            <div class="row"><span class="av">%(i_upload)s</span><span>Kitchen prep<small>28 min · Uploaded</small></span><span class="tg">In review</span></div>
            <div class="row"><span class="av">%(i_upload)s</span><span>Kitchen prep<small>30 min · Uploaded</small></span><span class="tg">In review</span></div>
            <div class="row"><span class="av">%(i_camera)s</span><span>Recording<small class="tnum">00:12:40 · auto-saves</small></span><span class="tg">Live</span></div>
            <div class="bar"><i></i></div>
          </div>
        </div>
        <div class="panel-foot"><p>Press record and work as usual. Upload when you have Wi-Fi. Only real work at a commercial workplace counts.</p><button class="btn btn-ghost btn-sm" data-next type="button">Next step%(arr)s</button></div>
      </div>
      <div class="panel" id="p5" role="tabpanel" aria-labelledby="t5" hidden>
        <div class="panel-top"><span class="bracket">[ Step 05 / 05 ]</span><span class="tag ok">Paid in USD</span></div>
        <div class="panel-vis">
          <div class="app">
            <div class="app-bar"><span>Earnings</span><span>Example</span></div>
            <span class="t-sm" style="color:var(--paper-ink-2)">Approved this period</span>
            <span class="big">12.5 h</span>
            <span class="t-sm" style="color:var(--paper-ink-2)">× your country’s hourly rate</span>
            <div class="btnx">Payout by Wise or bank transfer%(arr)s</div>
          </div>
        </div>
        <div class="panel-foot"><p>A real person reviews every clip within 3 to 5 business days. Approved hours go into the next payout.</p><a class="btn btn-primary btn-sm" href="#apply" data-to-form>Start step 01%(arr)s</a></div>
      </div>
    </div>
  </div>

  <div class="week" data-reveal>
    <div class="week-copy">
      <span class="label">Start this week</span>
      <h3>Start earning as early as <span class="ac">the week you apply.</span></h3>
      <p>Head mounts take at least 3 days to arrive. Set up the app while you wait, then record your first paid clips the same week.</p>
      <a class="btn btn-primary" href="#apply" data-to-form>Check if I qualify%(arr)s</a>
    </div>
    <ol class="days" aria-label="Example first week">
      <li class="on"><span class="d">Mon</span><b>Apply and order your head mount</b><i>%(chk)s</i></li>
      <li class="on"><span class="d">Tue</span><b>Install the app and send the 1-minute test</b><i>%(chk)s</i></li>
      <li class="wait"><span class="d">Wed</span><b>Head mount on its way</b></li>
      <li class="on"><span class="d">Thu</span><b>Head mount arrives</b><i>%(chk)s</i></li>
      <li class="pay"><span class="d">Fri</span><b>Record your first paid clips</b><i>$</i></li>
    </ol>
  </div>
</section>
""" % dict(chk=CHK, arr=ARR, stores=stores("sm"), i_box=ico("i-box"), i_dollar=ico("i-dollar"), i_link=ico("i-link"),
           i_camera=ico("i-camera"), i_head=ico("i-head"), i_upload=ico("i-upload")))

    H.append("""
<!-- WHO QUALIFIES -->
<section class="blk" id="qualify" aria-labelledby="q-h">
  <div class="head-row" data-reveal>
    <div class="head">
      <span class="label">Who qualifies</span>
      <h2 id="q-h">You qualify if <span class="dim">all three are true.</span></h2>
    </div>
    <a class="btn btn-primary" href="#apply" data-to-form>Check in 30 seconds%(arr)s</a>
  </div>
  <div class="qual" data-stagger>
    <div class="card">
      <div class="q-top"><span class="num">1 / 3</span><span class="q-ico">%(i_globe)s</span></div>
      <h3>You live in one of these 20 countries</h3>
      <ul class="chips">%(countries)s</ul>
    </div>
    <div class="card">
      <div class="q-top"><span class="num">2 / 3</span><span class="q-ico">%(i_camera)s</span></div>
      <h3>You have a compatible phone</h3>
      <ul class="kv lg"><li><span>iPhone</span><span>12 or newer, not 16e or 17e</span></li><li><span>Google Pixel</span><span>6 or newer</span></li><li><span>Samsung Galaxy</span><span>S21 or newer</span></li></ul>
      <p class="foot">No eligible phone? Tell us in the form and ask about the phone plan.</p>
    </div>
    <div class="card jobs">
      <div class="q-top"><span class="num">3 / 3</span><span class="q-ico">%(i_wrench)s</span></div>
      <h3>You work in one of these 15 job types</h3>
      %(jobs)s
    </div>
  </div>
</section>

<!-- PAY -->
<section class="blk" id="pay" aria-labelledby="pay-h">
  <div class="head-row" data-reveal>
    <div class="head">
      <span class="label">How you get paid</span>
      <h2 id="pay-h">Your first payout, <span class="dim">step by step.</span></h2>
    </div>
    <p>A fixed rate in US dollars for every approved hour. The rate depends on your country, and we share it right after you apply.</p>
  </div>
  <ol class="track">
    <li><span class="pt"></span><span class="when">Day 1</span><b>Apply</b><span class="d">2-minute form. Next steps on WhatsApp.</span></li>
    <li><span class="pt"></span><span class="when">Day 1–2</span><b>Set up the app</b><span class="d">Install Minute Data app with the provided invitation code. Submit a 1-minute test video offline.</span></li>
    <li><span class="pt"></span><span class="when">Day 4+</span><b>Head mount arrives</b><span class="d">At least 3 days after you order. Start recording.</span></li>
    <li><span class="pt"></span><span class="when">3–5 days</span><b>Review</b><span class="d">A real person reviews every clip.</span></li>
    <li><span class="pt"></span><span class="when">Payday</span><b>Payout</b><span class="d">Approved hours paid in US dollars, twice a month.</span></li>
  </ol>
</section>

<!-- SUPPORT + TRUST -->
<section class="blk" id="support" aria-labelledby="sup-h">
  <div class="split">
    <div class="stack" data-reveal>
      <div class="head">
        <span class="label">Dedicated support</span>
        <h2 id="sup-h">Stuck? A real person <span class="dim">answers on WhatsApp.</span></h2>
      </div>
      <p class="lede">From your test video to your first payout, our support team helps you get every hour approved. In English, Español or Português.</p>
      <ul class="rows">
        <li>%(chk)s<span><b>O’WOW Talents Inc, Palo Alto, California</b><span>A US company. See <a href="https://owowlabs.ai">owowlabs.ai</a>.</span></span></li>
        <li>%(chk)s<span><b>You never pay us anything</b><span>No fees, no deposits. Your head mount is covered up to $20.</span></span></li>
        <li>%(chk)s<span><b>Only your hands are needed</b><span>We don’t need anyone’s face or audio.</span></span></li>
        <li>%(chk)s<span><b>Your data is protected</b><span>Read our <a href="https://owowlabs.ai/privacy">privacy policy</a>.</span></span></li>
      </ul>
    </div>
    <div class="stack" data-reveal>
      <div class="wa" aria-label="Example support conversation on WhatsApp">
        <div class="wa-head"><span class="wa-av">%(i_support)s</span><span><b>Minute Data Support</b><small><i></i>Online · replies in your language</small></span><span class="tag">Example</span></div>
        <div class="chat" data-chat data-hold="4800">
          <div class="bub" data-msg="them">Hi! Your 1-minute test video is in. Nice work.</div>
          <div class="bub" data-msg="them">One tip: tilt the phone down a little so both hands stay in the frame.</div>
          <div class="bub me" data-msg="me">Got it. Do I record my whole shift?</div>
          <div class="bub" data-msg="them">Clips of 1 to 30 minutes work best. Upload when you’re on Wi-Fi.</div>
          <div class="bub sys" data-msg="sys"><b>✓</b> Test video approved</div>
        </div>
        <div class="wa-foot" aria-hidden="true"><span class="wa-input">Message</span><span class="wa-send">%(arr)s</span></div>
      </div>
      <div class="slot"><span class="label">Real contributor · add before launch</span><q>“Quote from a real contributor, with consent, about doing the same job and getting paid to record it.”</q><p>Name · Job · Country · Payout photo (amount blurred if needed)</p></div>
    </div>
  </div>
</section>
""" % dict(chk=CHK, arr=ARR, i_globe=ico("i-globe"), i_camera=ico("i-camera"), i_wrench=ico("i-wrench"), i_support=ico("i-support"),
           countries="".join("<li>%s</li>" % c for c in COUNTRIES), jobs=jobs_list()))

    H.append("""
<!-- FAQ -->
<section class="blk" id="faq" aria-labelledby="faq-h">
  <div class="split">
    <div class="head" data-reveal>
      <span class="label">FAQ</span>
      <h2 id="faq-h">Questions people ask <span class="dim">before applying.</span></h2>
      <p class="t-3">Still unsure? Apply anyway. Our support team answers anything on WhatsApp before you record.</p>
    </div>
    <div class="faq" data-reveal>
      %(faq)s
    </div>
  </div>
</section>

<!-- CAPTAIN BAND -->
<section class="blk" aria-labelledby="cap-h">
  <div class="paper paper-band on-paper" data-reveal>
    <div class="stack">
      <span class="label">Captain program</span>
      <h2 id="cap-h">Know people who do this work? <span class="dim">Earn on every hour they record.</span></h2>
      <div class="row-cta"><a class="btn btn-ink" href="captain.html">See the Captain program%(arr)s</a></div>
    </div>
    <div class="art flow-art" aria-hidden="true">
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
      <div class="fl-you"><span class="fl-tag">You · Captain</span><b class="tnum">18 h</b><small>approved this week, from your group</small><span class="fl-note">You earn on every hour · example</span></div>
    </div>
  </div>
</section>

<!-- APPLY -->
<section class="blk" id="apply" aria-labelledby="apply-h">
  <div class="apply">
    <div class="head" data-reveal>
      <span class="label">Apply<span class="cur"></span></span>
      <h2 id="apply-h">You already do the work. <span class="dim">Start getting paid to record it.</span></h2>
      <p class="lede">Three quick questions tell you if you qualify. Then we send your invitation code, next steps and your country’s rate on WhatsApp.</p>
      <ul class="rows">
        <li>%(chk)s<span><b>Instant answer</b><span>You see right away whether you qualify.</span></span></li>
        <li>%(chk)s<span><b>No fees, no experience</b><span>Keep your job. Record while you work.</span></span></li>
        <li>%(chk)s<span><b>Start this week</b><span>Your head mount arrives in 3+ days. Record as early as the week you apply.</span></span></li>
      </ul>
    </div>
    %(form_b)s
  </div>
</section>
</main>
""" % dict(chk=CHK, arr=ARR, form_b=contributor_form("b"), faq=faq([
        ("How much do I earn?", "A fixed rate in US dollars for every approved hour. The rate depends on your country, and we share it right after you apply, before you record anything."),
        ("How do I get paid?", "Twice a month, in US dollars, by Wise or bank transfer."),
        ("Do I need to buy a head mount?", "Yes. Order any elastic head mount that holds your phone at forehead level. It takes at least 3 days to arrive. The cost is covered 100%, up to $20, and added to a payout after your first 20 approved hours."),
        ("Will my face or voice be recorded?", "We don’t need anyone’s face or audio. Point the camera at your hands and tools. Keep customers and screens out of the frame; clips that show them aren’t approved."),
        ("Does my phone work?", "iPhone 12 or newer (not 16e or 17e), Google Pixel 6 or newer, or Samsung Galaxy S21 or newer. No eligible phone? Ask about the phone plan in the form."),
        ("How long are the videos?", "Between 1 and 30 minutes each. Reviews take 3 to 5 business days."),
        ("Can I record at home?", "No. Only real work at a commercial workplace counts. Construction work at a home under renovation is the exception."),
        ("Do I need my employer’s permission?", "Yes. Make sure you’re allowed to record at your workplace. If you own the business, you can record yourself and your team."),
        ("Who helps me if I get stuck?", "Our dedicated support team, on WhatsApp, in English, Español or Português. They can check your test video, your camera angle or a payout."),
        ("What are the videos used for?", "They become training data for AI that learns how hands-on work is done. Read our <a href=\"https://owowlabs.ai/privacy\">privacy policy</a> for the details."),
    ])))

    H.append(footer("Start this week", "Your hands already do the work. <span class=\"dim\">Get paid for it.</span>", "Check if I qualify",
                    "Extra income in US dollars for the hands-on work you already do.",
                    '<div><h5>Minute Data</h5><ul><li><a href="#action">See it in action</a></li><li><a href="#how">How it works</a></li><li><a href="#qualify">Who qualifies</a></li><li><a href="#faq">FAQ</a></li></ul></div>\n    '
                    '<div><h5>Programs</h5><ul><li><a href="captain.html">Captain program</a></li><li><a href="https://owowlabs.ai/about">About O’WOW</a></li></ul></div>'))
    H.append("""
<script src="owow.js?v=%s"></script>
<script>
(function(){
  if(matchMedia('(prefers-reduced-motion: reduce)').matches)document.querySelectorAll('animateMotion').forEach(function(a){a.remove()});
})();
</script>
</body>
</html>
""" % JS_V)
    return "".join(H)


# ================================================================== CAPTAIN
def captain():
    hood_svg = part("hood-svg.html").strip()
    H = []
    H.append(head("Captain Program · Grow a group, grow your income · O'WOW",
                  "Invite individuals and businesses to record their hands-on work. Captains scale their earnings by growing their groups of contributors, paid in US dollars.",
                  '<link rel="preload" as="image" href="assets/scene-captain.webp">\n'))
    H.append(sprite())
    H.append(topbar("Now recruiting", "[ Captain program ] · Earn in US dollars on every approved hour your group records",
                    "contributor.html", "Work in these jobs yourself?", "Record your shift"))
    H.append(nav("Captains", [("#why", "Why Captains"), ("#who", "Who it’s for"), ("#expect", "Expectations"), ("#how", "How it works"), ("#faq", "FAQ")],
                 "Become a Captain"))
    H.append("""
<main class="frame">

<!-- HERO -->
<section class="blk hero v5" aria-labelledby="hero-h">
  <div class="hero-glow" aria-hidden="true"></div>
  <div class="hero-copy">
    <div class="top">
      <span class="label">Captain program · Paid in US dollars<span class="cur"></span></span>
      <h1 id="hero-h">Every workshop needs a Captain. <span class="dim">Make sure it’s you.</span></h1>
      <p class="lede">Invite individuals and businesses to participate in the filming. <b>Captains scale their earnings by growing their groups of contributors.</b></p>
      <ul class="hero-points"><li>%(chk)sRecruit online and offline</li><li>%(chk)sYour own schedule</li><li>%(chk)sNo fees, ever</li></ul>
    </div>
  </div>
  <!-- Real clip: put the file in assets/clips/ and set data-video="assets/clips/captain-pitch.mp4". A play button appears. -->
  <figure class="hero-media" data-clip data-video="">
    <img src="assets/scene-captain.webp" width="1920" height="1200" fetchpriority="high" alt="Illustration: a Captain in an orange shirt holds up a phone head mount and explains the program to three people in a small shop with shelves and a counter.">
    <div class="media-top"><span class="chip"><span class="live-dot"></span>Captain pitch</span><span class="chip">%(i_store)sLocal shop</span></div>
    <button class="play" type="button" data-play hidden aria-label="Play the Captain pitch">%(play)s</button>
    <figcaption class="media-cap"><span><b>One visit can bring a whole team</b><span>Show the head mount · share your link</span></span><a class="media-link" href="#how">How it works%(arr)s</a></figcaption>
  </figure>
  <div class="hero-form">
    %(form_h)s
  </div>
</section>

<!-- WHY BECOME A CAPTAIN -->
<section class="blk" id="why" aria-labelledby="why-h">
  <div class="why">
    <div class="stack" data-reveal>
      <div class="head">
        <span class="label">Why become a Captain</span>
        <h2 id="why-h">A steady income <span class="dim">that grows with your group.</span></h2>
      </div>
      <ol class="reasons">
        <li><span class="n">01</span><span><b>It keeps paying</b><p>You earn on every approved hour your contributors record, for as long as they keep recording. Not once per sign-up: every month.</p></span></li>
        <li><span class="n">02</span><span><b>It adds up quickly</b><p>Each new contributor adds hours to the same monthly total. One shop owner can bring a whole team in a single conversation.</p></span></li>
        <li><span class="n">03</span><span><b>It fits around your life</b><p>Recruit online and offline, whenever it suits you. Many Captains start with the people and places they already know.</p></span></li>
      </ol>
    </div>
    <div class="why-vis hood-vis" data-hood data-reveal>
      <div class="hood-map" role="img" aria-label="An isometric neighbourhood. Each time an invite ends in a sign-up, a route draws from you to a workshop, restaurant, factory, hotel, laundry or salon, and that place joins your group.">
        %(hood)s
      </div>
      <span class="coord" style="top:0;left:0">[ YOUR GROUP · <span id="team-n" class="ac">0</span> PLACES ]</span>
      <span class="coord" style="top:0;right:0">ILLUSTRATION</span>
      <div class="ui hood-chat" aria-label="Example invite conversation">
        <div class="ui-head"><span class="bracket">Invite</span><span class="tag">Example</span></div>
        <div class="chat" data-chat data-hold="2200">
          <div class="bub me" data-msg="me">Want to earn extra in dollars doing the same work you already do?</div>
          <div class="bub" data-msg="them">How?</div>
          <div class="bub me" data-msg="me">Sign up here, takes 2 min: <u>owow.link/c/your-code</u></div>
          <div class="bub sys" data-msg="sys"><b>+1</b> joined your group</div>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- ANGEL -->
<section class="blk" id="angel" aria-labelledby="angel-h">
  <div class="paper on-paper case" data-reveal>
    <div class="stack">
      <span class="label">Real Captain story</span>
      <h2 id="angel-h">How Angel built <span class="dim">a steady income stream.</span></h2>
      <p class="lede">Angel started with <span class="fill">first place visited, e.g. a local workshop</span> in <span class="fill">city</span>. One conversation turned into <span class="fill">N</span> contributors. Today Angel’s group records <span class="fill">N</span> approved hours a month, and every one of them counts.</p>
      <blockquote class="case-q"><q><span class="fill">Angel’s own words: how the earnings added up month after month</span></q><cite>Angel · Captain since <span class="fill">month, year</span></cite></blockquote>
      <dl class="case-facts">
        <div><dt>Group size</dt><dd><span class="fill">N</span> contributors</dd></div>
        <div><dt>Places recruited</dt><dd><span class="fill">N</span> businesses</dd></div>
        <div><dt>Time per week</dt><dd><span class="fill">N</span> hours</dd></div>
      </dl>
    </div>
    <div class="case-chart">
      <div class="cc-head"><span class="label">Angel’s group · approved hours</span><span class="tag">Example data</span></div>
      <div class="cc-bars" aria-hidden="true">
        <div style="--v:12%%"><i></i><span>M1</span></div>
        <div style="--v:24%%"><i></i><span>M2</span></div>
        <div style="--v:38%%"><i></i><span>M3</span></div>
        <div style="--v:55%%"><i></i><span>M4</span></div>
        <div style="--v:72%%"><i></i><span>M5</span></div>
        <div style="--v:92%%" class="now"><i></i><span>M6</span></div>
      </div>
      <p class="cc-note">Every new contributor adds to the same monthly total. Replace the example bars with Angel’s real monthly hours before launch.</p>
    </div>
  </div>
</section>

<!-- CALCULATOR -->
<section class="blk" id="calc" aria-labelledby="calc-h">
  <div class="calc" data-reveal>
    <div class="stack">
      <div class="head">
        <span class="label">Run your own numbers</span>
        <h2 id="calc-h">Small groups <span class="dim">add up fast.</span></h2>
      </div>
      <p class="t-2">Move the sliders to see how many hours a group like yours could record each month. You earn on every approved one.</p>
      <div>
        <div class="range"><div class="range-top"><label for="people">People in your group</label><output id="o-people" for="people">10</output></div><input type="range" id="people" min="1" max="50" value="10"></div>
        <div class="range"><div class="range-top"><label for="hours">Hours each records per week</label><output id="o-hours" for="hours">10</output></div><input type="range" id="hours" min="1" max="40" value="10"></div>
      </div>
    </div>
    <div class="result" aria-live="polite">
      <span class="label">Group hours per month</span>
      <span class="big" id="o-total">433</span>
      <div class="bars" id="bars" aria-hidden="true"></div>
      <p>If every hour is approved. Your rate per hour is shared after you sign up.</p>
    </div>
  </div>
</section>
""" % dict(chk=CHK, arr=ARR, play=ico("i-play"), i_store=ico("i-store"), form_h=captain_form("h", hero=True), hood=hood_svg))

    traits = [
        ("i-smile", "You enjoy meeting new people", "Starting a conversation with someone new feels natural."),
        ("i-shield", "A “no” doesn’t stop you", "Not everyone says yes. You smile and move on to the next person."),
        ("i-chat", "You explain things simply", "You can describe the program in a minute, clearly and honestly."),
        ("i-ear", "You listen first", "You find out what people need before you pitch."),
        ("i-refresh", "You follow up", "You check back with people who said “maybe”."),
        ("i-heart", "People trust you", "Neighbors, shop owners and coworkers know and like you."),
        ("i-bolt", "You’re self-motivated", "You set your own goals and keep going without a boss."),
        ("i-list", "You’re organized", "You keep track of who you talked to and who joined."),
    ]
    trait_html = "".join(
        '<button class="trait" type="button" aria-pressed="false"><span class="ico">%s</span><span class="tick">%s</span><b>%s</b><span>%s</span></button>'
        % (ico(i), CHK, t, d) for i, t, d in traits)

    H.append("""
<!-- WHO IT'S FOR -->
<section class="blk" id="who" aria-labelledby="who-h">
  <div class="head-row" data-reveal>
    <div class="head">
      <span class="label">Who it’s for</span>
      <h2 id="who-h">Great Captains <span class="dim">love talking to people.</span></h2>
    </div>
    <p>No sales experience needed. Tap the ones that sound like you.</p>
  </div>
  <div class="traits" data-traits data-stagger>%(traits)s</div>
  <div class="meter" data-reveal>
    <b data-traits-n class="tnum">0 of 8</b>
    <span class="bar"><i data-traits-bar></i></span>
    <p data-traits-msg>Tap the qualities that sound like you.</p>
    <a class="btn btn-primary" href="#apply" data-to-form>Become a Captain%(arr)s</a>
  </div>
</section>

<!-- WHAT WE EXPECT -->
<section class="blk" id="expect" aria-labelledby="exp-h">
  <div class="head-row" data-reveal>
    <div class="head">
      <span class="label">What we expect</span>
      <h2 id="exp-h">Simple expectations, <span class="dim">fair to everyone.</span></h2>
    </div>
    <p>Captains keep their groups growing. Here’s what that means in practice.</p>
  </div>
  <div class="rules" data-stagger>
    <div class="rule"><span class="n">01</span><span class="big">1+</span><h3>One new contributor a month</h3><p>Bring at least one new contributor into your group every month.</p></div>
    <div class="rule"><span class="n">02</span><span class="rule-ico">%(i_support)s</span><h3>Slow month? Ask for help early</h3><p>We understand there may be a bad month. If you’re struggling to bring in new contributors, reach out to the Captain support group. We’ll help.</p></div>
    <div class="rule"><span class="n">03</span><span class="rule-ico">%(i_pause)s</span><h3>Short breaks are fine</h3><p>Need time off? A short break is OK. Just tell us in advance.</p></div>
    <div class="rule warn"><span class="n">04 · Important</span><span class="rule-ico">%(i_alert)s</span><h3>Stay in touch</h3><p>If two months in a row pass without you asking for support or telling us about a break, all your existing earnings are removed.</p></div>
  </div>
</section>
""" % dict(arr=ARR, traits=trait_html, i_support=ico("i-support"), i_pause=ico("i-pause"), i_alert=ico("i-alert")))

    H.append("""
<!-- HOW IT WORKS -->
<section class="blk" id="how" aria-labelledby="how-h">
  <div class="head-row" data-reveal>
    <div class="head">
      <span class="label">How it works</span>
      <h2 id="how-h">Find, invite, share. <span class="dim">Then you earn.</span></h2>
    </div>
    <p>You decide when and where you recruit. Select a step to see exactly what to do and say.</p>
  </div>
  <div class="stepper" data-stepper data-autoplay="3600" data-reveal>
    <div class="steps" role="tablist" aria-label="Captain steps" aria-orientation="vertical">
      <button class="step" role="tab" id="t1" aria-controls="p1" aria-selected="true"><span class="n">01</span><span><b>Find</b><small>Recruit online and offline. Share the project with as many qualifying prospects as possible. It’s also a good way to support your neighborhood.</small></span></button>
      <button class="step" role="tab" id="t2" aria-controls="p2" aria-selected="false"><span class="n">02</span><span><b>Invite</b><small>Ask one simple question. You don’t need to explain the technology.</small></span></button>
      <button class="step" role="tab" id="t3" aria-controls="p3" aria-selected="false"><span class="n">03</span><span><b>Share your link</b><small>They sign up in two minutes with your personal link and join your group.</small></span></button>
      <button class="step" role="tab" id="t4" aria-controls="p4" aria-selected="false"><span class="n">04</span><span><b>Earn as they record</b><small>Every approved hour your group records counts for you, paid twice a month.</small></span></button>
      <button class="step" role="tab" id="t5" aria-controls="p5" aria-selected="false"><span class="n">05</span><span><b>Support group</b><small>You join the Captain group right after you’re accepted. This is where new Captains learn the winning pitch and ask questions.</small></span></button>
    </div>
    <div class="screen-wrap" aria-live="polite">
      <div class="panel" id="p1" role="tabpanel" aria-labelledby="t1">
        <div class="panel-top"><span class="bracket">[ Step 01 / 05 ]</span><span class="tag">Online and offline</span></div>
        <div class="panel-vis">
          <div class="app">
            <div class="app-bar"><span>Where to recruit</span><span>This week</span></div>
            <div class="row"><span class="av">%(i_wrench)s</span><span>Workshop on 5th street<small>Offline · talk to the owner first</small></span><span class="tg ok">Joined</span></div>
            <div class="row"><span class="av">%(i_globe)s</span><span>Neighborhood WhatsApp group<small>Online · share your link</small></span><span class="tg">Shared</span></div>
            <div class="row"><span class="av">%(i_kitchen)s</span><span>The restaurant near you<small>Offline · cooks, prep staff, cleaners</small></span><span class="tg">To visit</span></div>
          </div>
        </div>
        <div class="panel-foot"><p>Owners and shift leads can bring a whole team in one visit. Every person you tell is a chance to grow your group.</p><button class="btn btn-ghost btn-sm" data-next type="button">Next step%(arr)s</button></div>
      </div>
      <div class="panel" id="p2" role="tabpanel" aria-labelledby="t2" hidden>
        <div class="panel-top"><span class="bracket">[ Step 02 / 05 ]</span><span class="tag ac">Use these words</span></div>
        <div class="panel-vis">
          <div class="chat" data-chat data-speed="0.6">
            <div class="bub me" id="script" data-msg="me">“Do you want to earn extra in dollars doing exactly the same work you already do?”</div>
            <div class="bub" data-msg="them">“How does it work?”</div>
            <div class="bub me" data-msg="me">“You wear your phone on your head while you work. They pay for every hour that gets approved.”</div>
            <div class="bub" data-msg="them">“I’m in.”</div>
          </div>
        </div>
        <div class="panel-foot"><p>Most people say yes to a simple, honest question.</p><button class="btn btn-ghost btn-sm" type="button" data-copy="script"><span data-label>Copy the question</span></button></div>
      </div>
      <div class="panel" id="p3" role="tabpanel" aria-labelledby="t3" hidden>
        <div class="panel-top"><span class="bracket">[ Step 03 / 05 ]</span><span class="tag">Works on WhatsApp</span></div>
        <div class="panel-vis">
          <div class="app">
            <div class="app-bar"><span>Your link</span><span>Captain</span></div>
            <div class="fld">owow.link/c/your-code<span>Personal</span></div>
            <div class="btnx">Share on WhatsApp%(arr)s</div>
            <div class="row"><span class="av">JM</span><span>New sign-up<small>Joined with your link</small></span><span class="tg ok">In your group</span></div>
          </div>
        </div>
        <div class="panel-foot"><p>Your link arrives on WhatsApp once you’re accepted. Whoever signs up with it joins your group.</p><button class="btn btn-ghost btn-sm" data-next type="button">Next step%(arr)s</button></div>
      </div>
      <div class="panel" id="p4" role="tabpanel" aria-labelledby="t4" hidden>
        <div class="panel-top"><span class="bracket">[ Step 04 / 05 ]</span><span class="tag ok">Paid in USD</span></div>
        <div class="panel-vis">
          <div class="app">
            <div class="app-bar"><span>Your group</span><span>Example</span></div>
            <span class="t-sm" style="color:var(--paper-ink-2)">Approved hours this month</span>
            <span class="big">186 h</span>
            <span class="t-sm" style="color:var(--paper-ink-2)">from 9 people in your group</span>
            <div class="bar"><i></i></div>
          </div>
        </div>
        <div class="panel-foot"><p>You earn only on approved hours, never on sign-ups alone. That keeps it fair for everyone.</p><button class="btn btn-ghost btn-sm" data-next type="button">Next step%(arr)s</button></div>
      </div>
      <div class="panel" id="p5" role="tabpanel" aria-labelledby="t5" hidden>
        <div class="panel-top"><span class="bracket">[ Step 05 / 05 ]</span><span class="tag ac">From day one</span></div>
        <div class="panel-vis">
          <div class="group">
            <div class="group-head"><span class="wa-av">%(i_users)s</span><span><b>Captain group</b><small>Captains helping Captains</small></span></div>
            <div class="chat" data-chat data-speed="0.6">
              <div class="bub sys" data-msg="sys"><b>+1</b> You joined the Captain group</div>
              <div class="bub" data-msg="them"><small class="who">Captain · Lead</small>Welcome! Start with the one-question pitch. It works best with shop owners.</div>
              <div class="bub" data-msg="them"><small class="who">Captain</small>Tip: visit in the afternoon, when shops are quiet.</div>
              <div class="bub me" data-msg="me">Thanks! Visiting two workshops tomorrow.</div>
            </div>
          </div>
        </div>
        <div class="panel-foot"><p>Ask anything, any time. Experienced Captains share the pitch that works.</p><a class="btn btn-primary btn-sm" href="#apply" data-to-form>Become a Captain%(arr)s</a></div>
      </div>
    </div>
  </div>
</section>

<!-- WHERE -->
<section class="blk" id="where" aria-labelledby="where-h">
  <div class="split">
    <div class="stack" data-reveal>
      <div class="head">
        <span class="label">Where to find contributors</span>
        <h2 id="where-h">Jobs we’re <span class="dim">looking for.</span></h2>
      </div>
      <p class="t-2">Anyone who works in one of these jobs and has a compatible phone can join your group: iPhone 12 or newer (not 16e or 17e), Google Pixel 6 or newer, or Samsung Galaxy S21 or newer.</p>
      <div class="card" style="--pad:var(--sp-5)">%(jobs)s</div>
    </div>
    <div class="card pin-card" data-reveal>
      <div class="panel-top"><span class="label">Why start now</span><span class="tag">Illustration</span></div>
      <h3>Each contributor counts for one Captain. <span class="dim">Whoever gets there first.</span></h3>
      <p>When someone signs up with a Captain’s link, their hours count for that Captain. Other Captains may already be talking to the places near you.</p>
      <div class="items">
        <div class="item"><span class="av">%(i_wrench)s</span><span><b>Workshop on 5th street</b><small>Joined with another Captain’s link</small></span><span class="tag">Taken</span></div>
        <div class="item"><span class="av">%(i_kitchen)s</span><span><b>The restaurant near you</b><small>No Captain yet</small></span><span class="tag ok">Open</span></div>
        <div class="item"><span class="av">%(i_factory)s</span><span><b>The factory across town</b><small>No Captain yet</small></span><span class="tag ok">Open</span></div>
      </div>
      <a class="btn btn-primary" href="#apply" data-to-form>Claim your area first%(arr)s</a>
    </div>
  </div>
</section>
""" % dict(arr=ARR, i_wrench=ico("i-wrench"), i_globe=ico("i-globe"), i_kitchen=ico("i-kitchen"), i_factory=ico("i-factory"),
           i_users=ico("i-users"), jobs=jobs_list("jobs-list two")))

    H.append("""
<!-- FAQ -->
<section class="blk" id="faq" aria-labelledby="faq-h">
  <div class="split">
    <div class="head" data-reveal>
      <span class="label">FAQ</span>
      <h2 id="faq-h">Questions <span class="dim">Captains ask.</span></h2>
      <p class="t-3">Anything else? Apply and ask us on WhatsApp. There’s no commitment.</p>
    </div>
    <div class="faq" data-reveal>
      %(faq)s
    </div>
  </div>
</section>

<!-- CONTRIBUTOR BAND -->
<section class="blk" aria-labelledby="rec-h">
  <div class="paper paper-band on-paper" data-reveal>
    <div class="stack">
      <span class="label">Minute Data</span>
      <h2 id="rec-h">Work in one of these jobs yourself? <span class="dim">Record your own shifts too.</span></h2>
      <div class="row-cta"><a class="btn btn-ink" href="contributor.html">Record your own work%(arr)s</a></div>
    </div>
    <div class="art"><img class="render-mini" src="assets/headmount-render.webp" width="1140" height="1300" alt="" loading="lazy"></div>
  </div>
</section>

<!-- APPLY -->
<section class="blk" id="apply" aria-labelledby="apply-h">
  <div class="apply">
    <div class="head" data-reveal>
      <span class="label">Become a Captain<span class="cur"></span></span>
      <h2 id="apply-h">Every workshop will have a Captain. <span class="dim">Make sure it’s you.</span></h2>
      <p class="lede">Fill out the 2-minute form. Once you’re accepted, you get your personal link and join the Captain group on WhatsApp.</p>
      <ul class="rows">
        <li>%(chk)s<span><b>A support group from day one</b><span>Learn the winning pitch from other Captains.</span></span></li>
        <li>%(chk)s<span><b>No fees, no experience</b><span>If you like talking to people, you’re ready.</span></span></li>
        <li>%(chk)s<span><b>Online and offline</b><span>Recruit wherever and whenever it suits you.</span></span></li>
      </ul>
    </div>
    %(form_b)s
  </div>
</section>
</main>
""" % dict(chk=CHK, arr=ARR, form_b=captain_form("b"), faq=faq([
        ("How do I earn?", "You earn on every approved hour recorded by the people who signed up with your link, for as long as they keep recording. You never earn for sign-ups alone. Rates are shared after you’re accepted."),
        ("Where can I be a Captain?", "Anywhere. Recruit online and offline, in your neighborhood or beyond. The people you invite need a qualifying job and a compatible phone."),
        ("What’s expected of me?", "Bring at least one new contributor a month. If you have a slow month, ask the Captain support group for help. Short breaks are fine with advance notice. If two months in a row pass without you asking for support or telling us about a break, your existing earnings are removed."),
        ("Do I need to know people already?", "No. Captains start conversations in shops, workshops and online groups. If you enjoy talking to people, you have what it takes, and the Captain group teaches you the pitch."),
        ("When and how am I paid?", "Twice a month, in US dollars."),
        ("Do I have to record anything myself?", "No. Your job is to find people and invite them. If you also work in one of the accepted jobs, you can <a href=\"contributor.html\">record too</a>."),
        ("What do the people I invite need?", "A job in one of the accepted categories and a compatible phone: iPhone 12 or newer (not 16e or 17e), Google Pixel 6 or newer, or Samsung Galaxy S21 or newer."),
        ("Does it cost anything?", "No. Captains and contributors never pay O’WOW anything."),
    ])))

    H.append(footer("Start this week", "Grow your group. <span class=\"dim\">Grow your income.</span>", "Become a Captain",
                    "Earn in US dollars by inviting people to record the hands-on work they already do.",
                    '<div><h5>Captains</h5><ul><li><a href="#why">Why Captains</a></li><li><a href="#who">Who it’s for</a></li><li><a href="#expect">Expectations</a></li><li><a href="#faq">FAQ</a></li></ul></div>\n    '
                    '<div><h5>Programs</h5><ul><li><a href="contributor.html">Record your own work</a></li><li><a href="https://owowlabs.ai/about">About O’WOW</a></li></ul></div>'))
    H.append("""
<script src="owow.js?v=%s"></script>
<script>
(function(){
  var $=function(id){return document.getElementById(id)};
  var p=$('people'),h=$('hours'),bars=$('bars');
  for(var i=0;i<25;i++){bars.appendChild(document.createElement('i'));}
  function calc(){
    $('o-people').textContent=p.value;$('o-hours').textContent=h.value;
    var total=Math.round(p.value*h.value*52/12);
    $('o-total').textContent=total.toLocaleString('en-US');
    var on=Math.round(Math.sqrt(total/8667)*25),kids=bars.children;
    for(var k=0;k<kids.length;k++){kids[k].style.height=(18+k*3.2)+'%%';kids[k].classList.toggle('on',k<Math.max(1,on));}
  }
  p.addEventListener('input',calc);h.addEventListener('input',calc);calc();
})();
</script>
</body>
</html>
""" % JS_V)
    return "".join(H)


if __name__ == "__main__":
    for name, fn in (("contributor.html", contributor), ("captain.html", captain)):
        html = fn()
        open(os.path.join(ROOT, name), "w", encoding="utf-8").write(html)
        print("wrote", name, len(html))
