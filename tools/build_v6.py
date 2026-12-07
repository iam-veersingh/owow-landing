"""Build contributor.html and captain.html (v6, team change list of Dec 3).

Run:  python3 tools/build_v6.py
Copy rules (both pages): no contractions, no dashes in copy, "in your language", "less than four hours",
head mount "reimbursed up to $20 after your first 20 approved hours", the app is never named.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_v5 as v5

ROOT = v5.ROOT
CSS_V, JS_V = "45", "32"
v5.CSS_V = CSS_V
ico, ARR, CHK = v5.ico, v5.ARR, v5.CHK

MORE_ICONS = """
    <symbol id="i-phone" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><rect x="6.5" y="2.5" width="11" height="19" rx="2.5"/><path d="M10.5 18.5h3"/></g></symbol>
    <symbol id="i-search" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></g></symbol>
    <symbol id="i-userplus" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><circle cx="9.5" cy="8" r="3.5"/><path d="M3 20c.6-3.6 3.2-5.5 6.5-5.5s5.9 1.9 6.5 5.5M18.5 8v6M15.5 11h6"/></g></symbol>
    <symbol id="i-msg-alert" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5h16v11H9l-5 4z"/><path d="M12 8.5v3M12 13.5h.01"/></g></symbol>
"""


def sprite_v6():
    s = v5.sprite().rstrip()
    assert s.endswith("</svg>")
    return s[:-len("</svg>")] + MORE_ICONS + "</svg>\n"


def nav(links, cta, sub=""):
    sub_html = '<span class="sub">%s</span>' % sub if sub else ""
    return """<header class="nav">
  <div class="nav-in">
    <a class="logo" href="https://owowlabs.ai" aria-label="O'WOW home"><svg aria-hidden="true"><use href="#logo"/></svg>O’WOW%s</a>
    <nav class="nav-links" aria-label="Page sections">%s</nav>
    <div class="nav-cta"><a class="btn btn-primary btn-sm" href="#apply" data-to-form>%s%s</a></div>
  </div>
</header>
""" % (sub_html, "".join('<a href="%s">%s</a>' % l for l in links), cta, ARR)


def footer(cta):
    return """<div class="mcta"><a class="btn btn-primary btn-lg btn-block" href="#apply" data-to-form>%s%s</a></div>

<footer class="frame foot-simple">
  <span>© 2026 O’WOW Talents Inc · Palo Alto, California</span>
  <span><a href="https://owowlabs.ai/terms">Terms</a> · <a href="https://owowlabs.ai/privacy">Privacy</a> · <a href="https://www.linkedin.com/company/owow-talents/">LinkedIn</a> · <a href="https://x.com/OwowTalents">X</a></span>
</footer>
""" % (cta, ARR)


def faq(items):
    return "\n      ".join(
        '<details%s><summary>%s<span class="pm"><svg aria-hidden="true"><use href="#i-plus"/></svg></span></summary><p>%s</p></details>'
        % (" open" if i == 0 else "", q, a) for i, (q, a) in enumerate(items))


def dialogs():
    countries = "".join("<li>%s</li>" % c for c in v5.COUNTRIES)
    jobs = "".join("<li><span><b>%s</b><span>%s</span></span></li>" % j for j in v5.JOBS)
    x = ico("i-x")
    return """
<dialog class="dlg" id="dlg-countries" aria-labelledby="dlg-c-h">
  <div class="dlg-head"><div><span class="label">Who qualifies</span><h3 id="dlg-c-h">Our 20 countries</h3></div><button class="dlg-x" type="button" data-dialog-close aria-label="Close">%s</button></div>
  <ul class="chips">%s</ul>
  <p class="dlg-foot">Live somewhere else? Leave your details in the form and we will message you when we open there.</p>
</dialog>
<dialog class="dlg dlg-wide" id="dlg-jobs" aria-labelledby="dlg-j-h">
  <div class="dlg-head"><div><span class="label">Who qualifies</span><h3 id="dlg-j-h">All 15 jobs</h3></div><button class="dlg-x" type="button" data-dialog-close aria-label="Close">%s</button></div>
  <ul class="jobs-list two">%s</ul>
</dialog>
""" % (x, countries, x, jobs)


# ------------------------------------------------------------------ forms
# "Other phone models" can still finish the sign up; owow.js tags it "Phone not supported yet".
PHONE_OPTS = """<option value="">Select your phone</option>
            <optgroup label="iPhone"><option value="iphone-ok">iPhone 12 or newer</option></optgroup>
            <optgroup label="Android"><option value="pixel-ok">Google Pixel 6 or newer</option><option value="samsung-ok">Samsung Galaxy S21 or newer</option></optgroup>
            <option value="other-phone">Other phone models</option>"""


def contributor_form(p, hero=False):
    h = "h2" if hero else "h3"
    return """<form class="form%(cls)s" id="%(p)s-form" data-form="contributor" novalidate%(attrs)s>
      <div class="form-head" data-f="head">
        <div class="prog" aria-hidden="true"><span data-f="prog-l">Step 1 of 2</span><span class="bar"><i data-f="prog-b"></i></span></div>
        <%(h)s class="form-title" data-f="title">See if you qualify</%(h)s>
      </div>
      <fieldset class="fs" data-f="s1">
        <legend class="sr">See if you qualify</legend>
        <div class="field"><label for="%(p)s-country">Where do you live?</label><select class="input" id="%(p)s-country" data-f="country" name="country" required autocomplete="country-name"><option value="">Select your country</option></select></div>
        <div class="field"><label for="%(p)s-phone">Which phone do you have?</label>
          <select class="input" id="%(p)s-phone" data-f="phone" name="phone_model" required>
            %(phones)s
          </select></div>
        <div class="field"><label for="%(p)s-job">What is your job?</label><select class="input" id="%(p)s-job" data-f="job" name="job" required><option value="">Select your job</option></select></div>
        <div data-f="verdict" aria-live="polite"></div>
        <button class="btn btn-primary btn-lg btn-block" type="button" data-f="next">See if I qualify%(arr)s</button>
      </fieldset>
      <fieldset class="fs" data-f="s2" hidden>
        <legend class="sr">Your contact details</legend>
        <div class="field"><label for="%(p)s-name">Full name</label><input class="input" id="%(p)s-name" data-f="name" name="name" autocomplete="name" placeholder="Your name" required></div>
        <div class="field"><label for="%(p)s-wa">WhatsApp number</label>
          <div class="tel"><span class="cc" data-f="cc" aria-label="Country code">+</span><input class="input" id="%(p)s-wa" data-f="wa" name="whatsapp" type="tel" inputmode="tel" autocomplete="tel-national" placeholder="300 000 0000" required></div>
          <span class="hint">We reply here in less than four hours. No spam.</span></div>
        <button type="button" class="linkbtn" data-f="ref-toggle" data-ref-toggle>I have an invite code from a Captain</button>
        <div class="field" data-f="ref-wrap" data-ref-wrap hidden><label for="%(p)s-ref">Captain invite code</label><input class="input" id="%(p)s-ref" data-f="ref" data-ref name="invite_code" placeholder="For example CAP 4821" autocomplete="off"></div>
        <button class="btn btn-primary btn-lg btn-block" type="submit" data-f="submit">Send my answers%(arr)s</button>
        <button type="button" class="linkbtn" data-f="back">Back to step 1</button>
      </fieldset>
      <div data-f="s3" hidden class="done" tabindex="-1">
        <span class="okb">%(chk)s</span>
        <h3>Answers sent. <span class="dim">Check WhatsApp.</span></h3>
        <div data-f="s3-std">
          <p class="t-2">A real person reviews your answers and replies in less than four hours with your invitation code, next steps and your hourly rate. Then:</p>
          <ol><li>Order an elastic phone head mount. It is reimbursed up to $20 after your first 20 approved hours.</li><li>Install our recording app with your invitation code and record a 1 minute test.</li><li>Record your first paid clips, as early as this week.</li></ol>
        </div>
        <p class="t-2" data-f="s3-other" hidden>A real person reviews your answers and messages you on WhatsApp with your next steps.</p>
      </div>
      <p class="formfoot" data-f="foot">Answer in less than 4 hours · No fees, ever · <a href="https://owowlabs.ai/terms">Terms</a> and <a href="https://owowlabs.ai/privacy">privacy</a></p>
    </form>""" % dict(p=p, h=h, cls=" form-hero" if hero else "", attrs=" data-hero-form" if hero else "",
                      phones=PHONE_OPTS, arr=ARR, chk=CHK)


def captain_form(p, hero=False):
    h = "h2" if hero else "h3"
    return """<form class="form%(cls)s" id="%(p)s-form" data-form="captain" novalidate%(attrs)s>
      <div class="form-head" data-f="head">
        <div class="prog" aria-hidden="true"><span>2 minute form</span><span class="bar"><i style="width:100%%"></i></span></div>
        <%(h)s class="form-title">Become a Captain</%(h)s>
      </div>
      <div class="fs" data-f="s1">
        <div class="field"><label for="%(p)s-name">Full name</label><input class="input" id="%(p)s-name" data-f="name" name="name" autocomplete="name" placeholder="Your name" required></div>
        <div class="field-row">
          <div class="field"><label for="%(p)s-country">Country</label><select class="input" id="%(p)s-country" data-f="country" name="country" required autocomplete="country-name"><option value="">Select your country</option></select></div>
          <div class="field"><label for="%(p)s-city">City</label><input class="input" id="%(p)s-city" data-f="city" name="city" autocomplete="address-level2" placeholder="Your city" required></div>
        </div>
        <div class="field"><label for="%(p)s-wa">WhatsApp number</label>
          <div class="tel"><span class="cc" data-f="cc" aria-label="Country code">+</span><input class="input" id="%(p)s-wa" data-f="wa" name="whatsapp" type="tel" inputmode="tel" autocomplete="tel-national" placeholder="Your number" required></div></div>
        <div class="field"><label for="%(p)s-hours">Hours a week you can recruit</label>
          <select class="input" id="%(p)s-hours" data-f="hours" name="hours" required><option value="">Select</option><option value="<5">Under 5 hours</option><option value="5-10">5 to 10 hours</option><option value="10-20">10 to 20 hours</option><option value="20+">More than 20 hours</option></select></div>
        <button class="btn btn-primary btn-lg btn-block" type="submit" data-f="submit">Become a Captain%(arr)s</button>
      </div>
      <div data-f="s2" hidden class="done" tabindex="-1">
        <span class="okb">%(chk)s</span>
        <h3>Application sent. <span class="dim">Check WhatsApp.</span></h3>
        <p class="t-2">Here is what happens next:</p>
        <ol><li>We review your application and reply on WhatsApp.</li><li>If you qualify, we invite you to an intro call about the program.</li><li>You join the Captain group, get your personal link and invite your first contributors.</li></ol>
      </div>
      <p class="formfoot" data-f="foot">If you qualify, we invite you to an intro call. <a href="https://owowlabs.ai/terms">Terms</a> and <a href="https://owowlabs.ai/privacy">privacy</a></p>
    </form>""" % dict(p=p, h=h, cls=" form-hero" if hero else "", attrs=" data-hero-form" if hero else "", arr=ARR, chk=CHK)


def clip_pov(cls=""):
    return """<!-- Real clip: put the file in assets/clips/ and set data-video="assets/clips/how-it-works.mp4". A play button appears. -->
      <figure class="clip%s" data-clip data-video="">
        <img src="assets/render-pov.webp" width="1920" height="1080" loading="lazy" alt="First person view from the head mounted phone: two hands at a wooden workbench holding a gear, with screwdrivers, pliers, wrenches and a toolbox nearby.">
        <i class="br tl"></i><i class="br tr"></i><i class="br bl"></i><i class="br bb"></i>
        <span class="tbox" style="left:41%%;top:51.5%%;width:8.2%%;height:11.5%%"><em>Hand</em></span>
        <span class="tbox" style="left:52.4%%;top:52%%;width:8.2%%;height:10.5%%"><em>Hand</em></span>
        <div class="clip-top"><span class="chip"><span class="rec-dot"></span>REC <span class="tnum" data-clock>00:12:40</span></span><span class="chip">What your phone sees</span></div>
        <div class="clip-bot"><span class="chip yes">%s Hands</span><span class="chip yes">%s Tools</span><span class="chip no">%s Faces</span><span class="chip no">%s Audio</span></div>
        <button class="play" type="button" data-play hidden aria-label="Play the clip">%s</button>
      </figure>""" % (cls, CHK, CHK, ico("i-x"), ico("i-x"), ico("i-play"))


# ================================================================== CONTRIBUTOR
def contributor():
    steps = [
        ("See if you qualify", "2 min", "Answer three questions. We review your answers and reply on WhatsApp in less than four hours."),
        ("Get your head mount", "3+ days", "Order any elastic phone head mount. We reimburse it, up to $20, after your first 20 approved hours."),
        ("Set up the app", "5 min", "Install our recording app with the invitation code we send you, then record a 1 minute test so we can check your setup."),
        ("Record your normal shift", "Your shift", "Put on the head mount, press record and do your job. Clips run from 1 to 30 minutes. We only need your hands and tools, never faces or audio."),
        ("Get reviewed and paid", "3 to 5 days", "A real person reviews every clip, and you always see which ones were approved. Approved hours are paid at your country rate, in US dollars, twice a month by Wise or bank transfer."),
    ]
    steps_html = "".join(
        '<li><span class="n">%02d</span><div class="hs-body"><div class="hs-top"><b>%s</b><span class="tag">%s</span></div><p>%s</p></div></li>'
        % (i + 1, t, tag, d) for i, (t, tag, d) in enumerate(steps))
    habits = [
        ("Phone at forehead level", "Tilted down a little, lens facing your work."),
        ("Hands in the middle", "Both hands and your tools in the frame."),
        ("Camera steady", "Move your head slowly. No quick turns."),
        ("Good lighting", "Your hands and tools clearly visible."),
        ("Real work at a business", "Your normal tasks at work, not at home."),
        ("No faces or screens", "Point the camera at your work, not at people."),
    ]
    habits_html = "".join('<li>%s<span><b>%s</b>%s</span></li>' % (CHK, t, d) for t, d in habits)
    days = [("Mon", "Apply and order your head mount", "on"), ("Tue", "Set up the app and send your 1 minute test", "on"),
            ("Wed", "Head mount on its way", "wait"), ("Thu", "Head mount arrives", "on"), ("Fri", "Record your first paid clips", "pay")]
    days_html = "".join('<li class="%s"><span class="d">%s%s</span><b>%s</b></li>' % (c, d, " · $" if c == "pay" else "", t) for d, t, c in days)

    H = [v5.head("Get paid to record your work · O'WOW",
                 "Press record. Do your job. Wear your phone on a head mount during your shift and get paid in US dollars for every approved hour, on top of your regular pay.",
                 '<link rel="preload" as="image" href="assets/render-worker.webp">\n'),
         sprite_v6(),
         nav([("#how", "How it works"), ("#habits", "What gets approved"), ("#qualify", "Who qualifies"), ("#faq", "FAQ")], "Check if I qualify")]
    H.append("""
<main class="frame v6">

<!-- HERO -->
<section class="blk hero v5" aria-labelledby="hero-h">
  <div class="hero-glow" aria-hidden="true"></div>
  <div class="hero-copy">
    <div class="top">
      <h1 id="hero-h">Same job. Same shift. <span class="dim">Now paid to record it.</span></h1>
      <p class="lede"><b>Press record. Do your job.</b> Wear your phone on a head mount during your shift, and get paid in US dollars for every approved hour, on top of your regular pay.</p>
      <ul class="hero-points"><li>%(chk)sKeep your current job</li><li>%(chk)sPaid twice a month</li><li>%(chk)sYou never pay anything</li></ul>
    </div>
  </div>
  <figure class="hero-media">
    <img src="assets/render-worker.webp" width="1920" height="1200" fetchpriority="high" alt="3D render: a mechanic in work overalls stands at a wooden workbench with an orange elastic head strap holding a phone at forehead level, his hands working on a gear. Tools hang on a pegboard behind him.">
    <div class="media-top"><span class="chip"><span class="rec-dot"></span>REC <span class="tnum" data-clock>00:24:16</span></span><span class="chip">%(chk)sHands in frame</span></div>
    <figcaption class="media-cap"><span><b>Your normal shift, with your hands in frame</b><span>Phone at forehead level · elastic head mount</span></span><a class="media-link" href="#how">See how it works%(arr)s</a></figcaption>
  </figure>
  <div class="hero-form">
    %(form_h)s
  </div>
</section>

<!-- STATS -->
<section class="blk flush" aria-label="Program at a glance">
  <div class="stats">
    <div class="stat"><b data-count="2" data-suffix="×">2×</b><span>Payouts a month, in US dollars</span></div>
    <div class="stat"><b>Under 4 h</b><span>To hear back after you apply</span></div>
    <div class="stat"><b data-count="20" data-prefix="$">$20</b><span>Head mount reimbursed, at most</span></div>
    <div class="stat"><b class="live">Always on<i aria-hidden="true"></i></b><span>Support on WhatsApp, in your language</span></div>
  </div>
</section>

<!-- HOW IT WORKS -->
<section class="blk" id="how" aria-labelledby="how-h">
  <div class="head-row" data-reveal>
    <div class="head">
      <span class="label">How it works</span>
      <h2 id="how-h">From form to first payout <span class="dim">in five steps.</span></h2>
    </div>
    <p class="sub">No experience needed. You work, your phone records, a real person reviews, and you get paid.</p>
  </div>
  <div class="how">
    <ol class="how-steps" data-stagger>%(steps)s</ol>
    <div class="how-media" data-reveal>
      %(clip)s
      <p class="how-cap"><b>What your phone sees</b> · Hands, tools and your work. Never faces or audio.</p>
      <a class="btn btn-primary" href="#apply" data-to-form>Start with step 01%(arr)s</a>
    </div>
  </div>
</section>

<!-- START THIS WEEK -->
<section class="blk band-blk" aria-labelledby="week-h">
  <div class="band-orange" data-reveal>
    <div class="bo-top">
      <div class="bo-copy">
        <span class="label">Start this week</span>
        <h2 id="week-h">Apply on Monday. Record paid clips by Friday.</h2>
        <p>Your head mount takes a few days to arrive. Set up the app while you wait, so you can start recording the day it lands.</p>
      </div>
      <a class="btn btn-ink btn-lg" href="#apply" data-to-form>See if I qualify%(arr)s</a>
    </div>
    <ol class="days2" aria-label="Example first week">%(days)s</ol>
  </div>
</section>

<!-- WHAT GETS APPROVED -->
<section class="blk" id="habits" aria-labelledby="wear-h">
  <div class="approve">
    <div class="approve-art" data-reveal>
      <figure class="render-wrap photo">
        <img src="assets/render-studio.webp" width="1280" height="1600" loading="lazy" alt="3D render: a worker in overalls wears an orange elastic head strap with a phone clamped at forehead level, the lens tilted down at the gear in his hands.">
        <span class="callout" style="right:3%%;top:19%%"><b>1</b>Phone at forehead, lens out</span>
        <span class="callout" style="left:4%%;top:9%%"><b>2</b>Elastic strap</span>
        <span class="callout" style="left:8%%;top:80%%"><b>3</b>Hands stay in frame</span>
      </figure>
    </div>
    <div class="stack" data-reveal>
      <div class="head">
        <span class="label">What gets approved</span>
        <h2 id="wear-h">More approved hours <span class="dim">mean a bigger payout.</span></h2>
      </div>
      <p class="t-2">Six simple habits get almost every clip approved. Make sure you are allowed to record at your workplace before you start.</p>
      <ul class="habits">%(habits)s</ul>
    </div>
  </div>
</section>

<!-- WHO QUALIFIES -->
<section class="blk" id="qualify" aria-labelledby="q-h">
  <div class="head-row" data-reveal>
    <div class="head">
      <span class="label">Who qualifies</span>
      <h2 id="q-h">Three things. <span class="dim">That is it.</span></h2>
    </div>
    <a class="btn btn-ghost" href="#apply" data-to-form>Check in 30 seconds%(arr)s</a>
  </div>
  <div class="tiles" data-stagger>
    <div class="tile">
      <span class="q-ico">%(i_globe)s</span>
      <h3>You live in Latin America, South Africa or Ukraine</h3>
      <p>20 countries, from Mexico to Argentina.</p>
      <div class="tile-more" id="q-countries" hidden><ul class="chips">%(countries)s</ul></div>
      <button class="more" type="button" data-expand aria-expanded="false" aria-controls="q-countries" data-less="Show less"><span>See all 20 countries</span>%(arr)s</button>
    </div>
    <div class="tile">
      <span class="q-ico">%(i_phone)s</span>
      <h3>You have a supported phone model</h3>
      <p>iPhone 12 or newer (not 16e or 17e), Google Pixel 6 or newer, or Samsung Galaxy S21 or newer.</p>
      <p class="note">Other phone models cannot launch the recording app.</p>
    </div>
    <div class="tile">
      <span class="q-ico">%(i_wrench)s</span>
      <h3>You work with your hands</h3>
      <p>Cleaning, kitchens, construction, repair shops, factories, warehouses, salons and more.</p>
      <div class="tile-more" id="q-jobs" hidden><ul class="tile-list">%(jobs)s</ul></div>
      <button class="more" type="button" data-expand aria-expanded="false" aria-controls="q-jobs" data-less="Show less"><span>See all 15 jobs</span>%(arr)s</button>
    </div>
  </div>
</section>

<!-- SUPPORT -->
<section class="blk" id="support" aria-labelledby="sup-h">
  <div class="support">
    <div class="stack" data-reveal>
      <div class="head">
        <span class="label">Support, always available</span>
        <h2 id="sup-h">Got a question? <span class="dim">Message us on WhatsApp, any time.</span></h2>
      </div>
      <p class="t-2">Our support team is always available to answer your questions in your language. From your first test video to your first payout, you are never on your own.</p>
      <ul class="dots"><li>Replies in your language</li><li>Setup, recording and payouts</li><li>A US company, O’WOW Talents Inc</li></ul>
    </div>
    <div class="wa inbox" data-reveal aria-label="Illustration of support chats on WhatsApp">
      <div class="wa-head"><span class="wa-av">O</span><span><b>O’WOW Support</b><small><i></i>Always available</small></span></div>
      <div class="chat" data-chat data-hold="5200" data-speed="0.8">
        <div class="msg them" data-msg="them"><div class="bub">¿Mi teléfono sirve para grabar?</div><small>Español</small></div>
        <div class="msg me" data-msg="me"><div class="bub">Sí. Tu Samsung Galaxy S23 es compatible. Te enviamos tu código ahora.</div><small>Español</small></div>
        <div class="msg them" data-msg="them"><div class="bub">Quando recebo meu primeiro pagamento?</div><small>Português</small></div>
        <div class="msg them" data-msg="them"><div class="bub">Is my camera angle right?</div><small>English</small></div>
      </div>
      <div class="wa-foot"><span class="illus">Illustration</span></div>
    </div>
  </div>
</section>
""" % dict(chk=CHK, arr=ARR, form_h=contributor_form("h", hero=True), steps=steps_html, clip=clip_pov(), days=days_html,
           habits=habits_html, i_globe=ico("i-globe"), i_phone=ico("i-phone"), i_wrench=ico("i-wrench"),
           countries="".join("<li>%s</li>" % c for c in v5.COUNTRIES),
           jobs="".join("<li><b>%s</b><span>%s</span></li>" % j for j in v5.JOBS)))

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

<!-- CAPTAIN PROGRAM -->
<section class="blk band-blk" aria-labelledby="cap-h">
  <div class="mini-band" data-reveal>
    <div><span class="label">Captain program</span><h2 id="cap-h">Know people who do this work? <span class="dim">Earn on every hour they record.</span></h2></div>
    <a class="btn btn-ghost" href="captain.html">See the Captain program%(arr)s</a>
  </div>
</section>

<!-- APPLY -->
<section class="blk" id="apply" aria-labelledby="apply-h">
  <div class="apply">
    <div class="head" data-reveal>
      <span class="label">Apply<span class="cur"></span></span>
      <h2 id="apply-h">You already do the work. <span class="dim">Start getting paid to record it.</span></h2>
      <p class="t-2">Answer three questions. We review your answers and reply on WhatsApp in less than four hours with your invitation code, next steps and your hourly rate.</p>
      <ul class="rows">
        <li>%(chk)s<span><b>A follow up in less than four hours</b></span></li>
        <li>%(chk)s<span><b>Keep your job, record while you work</b></span></li>
        <li>%(chk)s<span><b>Record your first paid clips this week</b></span></li>
      </ul>
    </div>
    %(form_b)s
  </div>
</section>
</main>
%(dialogs)s""" % dict(chk=CHK, arr=ARR, form_b=contributor_form("b"), dialogs="", faq=faq([
        ("How much do I earn?", "A fixed rate in US dollars for every approved hour. The rate depends on your country, and we send it to you after you apply, before you record anything."),
        ("How do I get paid?", "Twice a month, in US dollars, by Wise or bank transfer."),
        ("Do I need to buy a head mount?", "Yes. Any elastic head mount that holds your phone at forehead level works. It takes at least 3 days to arrive. We reimburse it, up to $20, in a payout after your first 20 approved hours."),
        ("Will my face or voice be recorded?", "No. We only need your hands and tools. Keep customers and screens out of the frame, because clips that show them are not approved."),
        ("Does my phone work?", "Supported models are iPhone 12 or newer (not 16e or 17e), Google Pixel 6 or newer, and Samsung Galaxy S21 or newer. Other models cannot run the recording app properly, so clips recorded on them cannot be approved."),
        ("How long are the clips?", "Between 1 and 30 minutes each. Each clip is reviewed within 3 to 5 business days."),
        ("Can I record at home?", "No. Only real work at a business counts. Construction work at a home under renovation is the exception."),
        ("Do I need my employer’s permission?", "Yes. Make sure you are allowed to record at your workplace. If you own the business, you can also onboard your team to record."),
        ("Who can I ask if I have a question?", "Our support team is always available on WhatsApp, in your language. Ask us anything, from setting up your test video to checking a payout."),
        ("What are the videos used for?", "They become training data for AI that learns how skilled manual work is done. Read our <a href=\"https://owowlabs.ai/privacy\">privacy policy</a> for the details."),
    ])))
    H.append(footer("Check if I qualify"))
    H.append("""
<script src="owow.js?v=%s"></script>
</body>
</html>
""" % JS_V)
    return "".join(H)


# ================================================================== CAPTAIN
def captain():
    traits = [
        ("You start conversations easily", "Talking to someone new feels natural."),
        ("You walk into businesses with confidence", "You are comfortable talking to owners and managers."),
        ("A no does not stop you", "You smile and move on to the next person."),
        ("You explain things simply", "You can describe the program in one minute."),
        ("You like helping people get started", "You help them set up the head mount and record their first clip."),
        ("You follow up", "You check back with people who said maybe."),
        ("You communicate proactively", "You tell us early about a slow month or a break."),
        ("You are self motivated", "You set your own goals and keep going."),
    ]
    traits_html = "".join('<button class="trait2" type="button" aria-pressed="false"><span class="tick">%s</span><span><b>%s</b><span>%s</span></span></button>'
                          % (CHK, t, d) for t, d in traits)
    reasons = [
        ("Get paid every month, not once", "You earn on every approved hour your people record, month after month, for as long as they keep recording."),
        ("No limit on your team", "Every person you bring in adds their hours to your monthly total, and they keep counting every month. The more people you bring in, the more you earn."),
        ("No experience needed", "If you like talking to people, you can do this. Our team trains you and supports you from day one."),
        ("Work when you have time", "Recruit in person or online, on your own schedule. Keep your job and do this on the side."),
    ]
    reasons_html = "".join('<li><span class="n">%02d</span><span><b>%s</b><p>%s</p></span></li>' % (i + 1, t, d) for i, (t, d) in enumerate(reasons))
    cards = [("i-search", "Find", "Visit workshops, restaurants, hotels and factories, or post online to find people who work with their hands."),
             ("i-box", "Onboard", "Help them get a head mount, set up the app and record their first clip."),
             ("i-dollar", "Earn", "You earn on every approved hour they record. Paid in US dollars, twice a month."),
             ("i-support", "Get support", "Join the Captain group on WhatsApp to get the support you need, whenever you need it.")]
    cards_html = "".join('<div class="fcard"><div class="fc-top"><span class="q-ico">%s</span><span class="num">%02d</span></div><h3>%s</h3><p>%s</p></div>'
                         % (ico(i), k + 1, t, d) for k, (i, t, d) in enumerate(cards))

    H = [v5.head("Captain program · Build a team, get paid every hour they work · O'WOW",
                 "Find people who work with their hands and invite them to record their shifts. You earn in US dollars on every approved hour your group records, for as long as they keep recording.",
                 '<link rel="preload" as="image" href="assets/render-captain.webp">\n'),
         sprite_v6(),
         nav([("#earnings", "Earnings"), ("#how", "How it works"), ("#who", "Who we are looking for"), ("#faq", "FAQ")], "Become a Captain", sub="Captain program")]
    H.append("""
<main class="frame v6">

<!-- HERO -->
<section class="blk hero v5" aria-labelledby="hero-h">
  <div class="hero-glow" aria-hidden="true"></div>
  <div class="hero-copy">
    <div class="top">
      <h1 id="hero-h">Build a team. <span class="dim">Get paid every hour they work.</span></h1>
      <p class="lede"><b>Find people who work with their hands and invite them to record their shifts.</b> You earn in US dollars on every approved hour your group records, for as long as they keep recording.</p>
      <ul class="hero-points"><li>%(chk)sPaid in US dollars</li><li>%(chk)sIncome that grows every month</li><li>%(chk)sYour own schedule</li></ul>
    </div>
  </div>
  <!-- Real clip: put the file in assets/clips/ and set data-video="assets/clips/captain-pitch.mp4". A play button appears. -->
  <figure class="hero-media" data-clip data-video="">
    <img src="assets/render-captain.webp" width="1920" height="1200" fetchpriority="high" alt="3D render: a Captain in an orange T shirt holds up a phone head mount and explains the program to three people in a small shop with shelves and a counter.">
    <div class="media-top"><span class="chip"><span class="live-dot"></span>Captain pitch</span><span class="chip">%(i_store)sLocal shop</span></div>
    <button class="play" type="button" data-play hidden aria-label="Play the Captain pitch">%(play)s</button>
    <figcaption class="media-cap"><span><b>One visit can bring a whole team</b><span>Show the head mount · share your link</span></span><a class="media-link" href="#how">See how it works%(arr)s</a></figcaption>
  </figure>
  <div class="hero-form">
    %(form_h)s
  </div>
</section>

<!-- HOW YOUR INCOME GROWS -->
<section class="blk" id="earnings" aria-labelledby="earn-h">
  <div class="earn">
    <div class="stack" data-reveal>
      <div class="head">
        <span class="label">How your income grows</span>
        <h2 id="earn-h">The bigger your team, <span class="dim">the more you earn.</span></h2>
      </div>
      <ol class="reasons">%(reasons)s</ol>
    </div>
    <div class="calc2" data-reveal>
      <div class="cc2-head"><span class="label">Run your own numbers</span><span class="tag">Example</span></div>
      <div class="range"><div class="range-top"><label for="c-new">New people you bring in each month</label><output id="o-new" for="c-new">3</output></div><input type="range" id="c-new" min="1" max="10" value="3"></div>
      <div class="range"><div class="range-top"><label for="c-hours">Hours each person records per week</label><output id="o-hrs" for="c-hours">10</output></div><input type="range" id="c-hours" min="1" max="40" value="10"></div>
      <p class="cc2-sum" aria-live="polite">Bring in <b class="ac" id="o-rate">3 people a month</b>. After 12 months, <b id="o-ppl">36 people</b> are recording for you. That means:</p>
      <div class="cc2-big"><b id="o-big" class="tnum">1,559</b><span>approved hours a month by month 12, and you earn on every one</span></div>
      <div class="cc2-chart" id="cc-chart" aria-hidden="true"></div>
      <div class="cc2-axis" aria-hidden="true"><span id="ax1"></span><span id="ax6"></span><span id="ax12"></span></div>
      <div class="cc2-legend"><span><i class="lg-new"></i>New people that month</span><span><i class="lg-old"></i>People you brought in earlier, still recording</span></div>
      <p class="cc2-note">Example only. Assumes every hour is approved and everyone keeps recording.</p>
    </div>
  </div>
</section>

<!-- ANGEL -->
<section class="blk band-blk" id="angel" aria-label="Real Captain story">
  <div class="angel" data-reveal>
    <div class="angel-media"><span>Photo or 15 second video of Angel</span></div>
    <div class="angel-body">
      <span class="label">Real Captain · Angel, <span class="fill">City</span></span>
      <blockquote>“I started with <span class="fill">the mechanic shop near my house</span>. I talked to <span class="fill">the owner</span>, and <span class="fill">6</span> of his mechanics signed up that same week. Now my group records about <span class="fill">400</span> hours a month, and I earn on every one.”</blockquote>
      <p class="angel-note">Captain since <span class="fill">month, year</span> · Replace every bracket with Angel’s real numbers before launch</p>
    </div>
    <dl class="angel-stats">
      <div><dt><span class="fill">N</span></dt><dd>People in group</dd></div>
      <div><dt><span class="fill">N</span></dt><dd>Businesses</dd></div>
      <div><dt><span class="fill">N</span> h</dt><dd>Per week recruiting</dd></div>
    </dl>
  </div>
</section>

<!-- HOW IT WORKS -->
<section class="blk" id="how" aria-labelledby="how-h">
  <div class="head" data-reveal>
    <span class="label">How it works</span>
    <h2 id="how-h">Find. Onboard. <span class="dim">Then you earn.</span></h2>
  </div>
  <figure class="wide-art" data-reveal>
    <img src="assets/render-bench.webp" width="2400" height="900" loading="lazy" alt="3D render: a Captain in an orange T shirt shows a phone head mount to a mechanic standing at his workbench.">
    <figcaption><span class="chip"><span class="live-dot"></span>Show the head mount at the bench</span></figcaption>
  </figure>
  <div class="fcards" data-stagger>%(cards)s</div>
  <div class="invite-row" data-reveal>
    <p><span class="bracket">Who to invite</span> People who work with their hands and live in one of our 20 countries. They need a supported phone (iPhone 12 or newer, not 16e or 17e; Google Pixel 6 or newer; Samsung Galaxy S21 or newer) and an elastic phone head mount, which we reimburse up to $20 after their first 20 approved hours.</p>
    <div class="invite-links"><button class="more" type="button" data-dialog="dlg-countries">See the 20 countries%(arr)s</button><button class="more" type="button" data-dialog="dlg-jobs">See all 15 jobs%(arr)s</button></div>
  </div>
</section>
""" % dict(chk=CHK, arr=ARR, play=ico("i-play"), i_store=ico("i-store"), form_h=captain_form("h", hero=True), reasons=reasons_html, cards=cards_html))

    H.append("""
<!-- WHO WE ARE LOOKING FOR -->
<section class="blk" id="who" aria-labelledby="who-h">
  <div class="who">
    <div class="stack" data-reveal>
      <div class="head">
        <span class="label">Who we are looking for</span>
        <h2 id="who-h">People who love talking to others. <span class="dim">No sales experience needed.</span></h2>
      </div>
      <p class="t-3">Tap the ones that sound like you.</p>
      <div class="traits2" data-traits>%(traits)s</div>
      <div class="traits-cta" data-traits-cta><a class="btn" href="#apply" data-to-form>You should be a Captain. Apply now%(arr)s</a><span class="bracket" data-traits-n>0 of 8 sound like you</span></div>
    </div>
    <div class="stack" data-reveal>
      <figure class="who-art"><img src="assets/render-counter.webp" width="1920" height="1080" loading="lazy" alt="3D render: a Captain in an orange T shirt shows a phone head mount to a shop owner across the counter."></figure>
      <div class="expect">
        <span class="label">What we expect from Captains</span>
        <ul>
          <li>%(i_up)s<span>Bring in at least one new contributor every month.</span></li>
          <li>%(i_ma)s<span>Slow month? Tell the Captain group early and we will help you.</span></li>
          <li>%(i_pause)s<span>Need a break? Short breaks are fine. Just let us know in advance.</span></li>
        </ul>
        <p class="expect-warn"><b>Communicate proactively.</b> If you stop bringing in new contributors and do not tell us about a slow month or a break, we stop paying your earnings from your existing group.</p>
      </div>
    </div>
  </div>
</section>

<!-- WHY START NOW -->
<section class="blk band-blk" aria-labelledby="now-h">
  <div class="band-orange now" data-reveal>
    <div class="bo-copy">
      <span class="label">Why start now</span>
      <h2 id="now-h">Each person counts for one Captain. The first Captain to reach them gets their hours.</h2>
      <p>Other Captains may already be talking to the businesses near you.</p>
    </div>
    <div class="now-side">
      <div class="now-item taken"><span>Workshop on 5th street</span><span class="tag">Taken</span></div>
      <div class="now-item"><span>The restaurant near you</span><span class="tag">Open</span></div>
      <div class="now-item"><span>The factory across town</span><span class="tag">Open</span></div>
      <a class="btn btn-ink" href="#apply" data-to-form>Get there first%(arr)s</a>
    </div>
  </div>
</section>

<!-- FAQ -->
<section class="blk" id="faq" aria-labelledby="faq-h">
  <div class="split">
    <div class="head" data-reveal>
      <span class="label">FAQ</span>
      <h2 id="faq-h">Questions <span class="dim">Captains ask.</span></h2>
      <p class="t-3">Anything else? Apply and ask us on WhatsApp. There is no commitment.</p>
    </div>
    <div class="faq" data-reveal>
      %(faq)s
    </div>
  </div>
</section>

<!-- RECORD YOUR OWN -->
<section class="blk band-blk" aria-labelledby="rec-h">
  <div class="mini-band with-thumb" data-reveal>
    <img class="mb-thumb" src="assets/render-pov.webp" width="1920" height="1080" alt="" loading="lazy">
    <h2 id="rec-h">Work in one of these jobs yourself? <span class="dim">You can record your own shifts too.</span></h2>
    <a class="btn btn-ghost" href="contributor.html">Record your own work%(arr)s</a>
  </div>
</section>

<!-- APPLY -->
<section class="blk" id="apply" aria-labelledby="apply-h">
  <div class="apply">
    <div class="head" data-reveal>
      <span class="label">Become a Captain<span class="cur"></span></span>
      <h2 id="apply-h">Your next contributors are out there. <span class="dim">Start building your team today.</span></h2>
      <p class="t-2">Fill out the 2 minute form. If you qualify, we invite you to an intro call about the program, and our team helps you get started.</p>
      <ul class="rows">
        <li>%(chk)s<span><b>An intro call and a team to help you get started</b></span></li>
        <li>%(chk)s<span><b>No experience needed. If you like talking to people, you are ready</b></span></li>
        <li>%(chk)s<span><b>Recruit in person or online, whenever you have time</b></span></li>
      </ul>
    </div>
    %(form_b)s
  </div>
</section>
</main>
%(dialogs)s""" % dict(chk=CHK, arr=ARR, traits=traits_html, form_b=captain_form("b"), dialogs=dialogs(),
                      i_up=ico("i-userplus"), i_ma=ico("i-msg-alert"), i_pause=ico("i-pause"), faq=faq([
        ("How do I earn?", "You earn on every approved hour recorded by the people who signed up with your link, for as long as they keep recording. You never earn for sign ups alone."),
        ("Where can I recruit?", "Anywhere. Recruit in person or online, in your neighborhood or beyond. The people you invite need to live in one of our 20 countries."),
        ("Do I need to know people already?", "No. Captains start conversations in shops, workshops and online groups. If you enjoy talking to people, you have what it takes, and the Captain group teaches you the pitch."),
        ("When and how am I paid?", "Twice a month, in US dollars."),
        ("Do I have to record anything myself?", "No. Your job is to find people and help them get started. If you also work with your hands, you can <a href=\"contributor.html\">record too</a>."),
        ("What do the people I invite need?", "A job where they work with their hands, a home in one of our 20 countries, a supported phone (iPhone 12 or newer, not 16e or 17e; Google Pixel 6 or newer; Samsung Galaxy S21 or newer) and an elastic phone head mount. We reimburse the head mount up to $20 after their first 20 approved hours."),
        ("What is expected of me?", "Bring in at least one new contributor every month. If you have a slow month, tell the Captain group early and we will help you. Short breaks are fine if you let us know in advance. If you stop bringing in new contributors and do not tell us about a slow month or a break, we stop paying your earnings from your existing group."),
    ])))
    H.append(footer("Become a Captain"))
    H.append("""
<script src="owow.js?v=%s"></script>
<script>
(function(){
  var $=function(id){return document.getElementById(id)};
  var n=$('c-new'),h=$('c-hours'),chart=$('cc-chart'),cols=[];
  for(var m=1;m<=12;m++){var c=document.createElement('div');c.className='cb';c.innerHTML='<span class="cb-v"></span><i class="new"></i><i class="old"></i>';chart.appendChild(c);cols.push(c);}
  function fmt(x){return Math.round(x).toLocaleString('en-US');}
  function ppl(k){return k+(k===1?' person':' people');}
  function calc(){
    var k=+n.value,hr=+h.value,per=hr*4.33,max=12*k*per;
    $('o-new').textContent=k;$('o-hrs').textContent=hr;
    cols.forEach(function(c,i){
      var mo=i+1,tot=mo*k*per,nw=k*per,v=c.querySelector('.cb-v');
      c.querySelector('.old').style.height=((tot-nw)/max*100)+'%%';
      c.querySelector('.new').style.height=(nw/max*100)+'%%';
      v.textContent=(mo===6||mo===12)?fmt(tot)+' h':'';v.style.bottom='calc('+(tot/max*100)+'%% + 6px)';
    });
    $('o-rate').textContent=ppl(k)+' a month';$('o-ppl').textContent=ppl(12*k);$('o-big').textContent=fmt(max);
    $('ax1').textContent='Month 1 · '+ppl(k);$('ax6').textContent='Month 6 · '+ppl(6*k);$('ax12').textContent='Month 12 · '+ppl(12*k);
  }
  n.addEventListener('input',calc);h.addEventListener('input',calc);calc();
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
