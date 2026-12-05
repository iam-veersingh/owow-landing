"""Stepper autoplay v2: never switches off for good, pauses instead of resetting, per-step timing."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

OLD_START = "  /* ---------- stepper ---------- */"
OLD_END = """    $$('[data-next]', root).forEach(function (n) {
      n.addEventListener('click', function () {
        var i = tabs.findIndex(function (t) { return t.getAttribute('aria-selected') === 'true'; });
        select(tabs[Math.min(i + 1, tabs.length - 1)], true);
      });
    });
  });"""

NEW = r"""  /* ---------- stepper ----------
     Autoplay runs while the stepper is in the middle of the screen. It pauses (never resets) when it
     scrolls away, when the tab is hidden or while a keyboard user is moving through it. Picking a step
     jumps there and carries on from it. The active step's underline is the progress bar (--p, 0→1). */
  $$('[data-stepper]').forEach(function (root) {
    var tabs = $$('[role="tab"]', root);
    var ap = parseInt(root.getAttribute('data-autoplay') || '0', 10);
    var auto = ap > 0 && !REDUCE && IO;
    var cur = tabs[0], dur = ap, elapsed = 0, last = 0, raf = 0, inView = false, kbd = false;

    function panelOf(t) { return document.getElementById(t.getAttribute('aria-controls')); }
    function durFor(t) {
      var d = parseInt(t.getAttribute('data-dur') || '0', 10); if (d) return d;
      var chat = panelOf(t) && panelOf(t).querySelector('[data-chat]');
      if (!chat) return ap;
      var sp = parseFloat(chat.getAttribute('data-speed') || '1'), n = chat.querySelectorAll('[data-msg]').length;
      return Math.max(ap, Math.round(n * 1550 * sp + 1800));   // let the typed chat finish, then a beat to read it
    }
    function select(t, focus, extra) {
      tabs.forEach(function (b) {
        var on = b === t;
        b.setAttribute('aria-selected', on ? 'true' : 'false');
        b.tabIndex = on ? 0 : -1;
        b.style.setProperty('--p', 0);
        var p = panelOf(b);
        if (p) { p.hidden = !on; if (on) p.dispatchEvent(new CustomEvent('owow:show', { bubbles: true })); }
      });
      cur = t; elapsed = 0; dur = Math.round(durFor(t) * (extra || 1));
      if (focus) t.focus();
    }
    function running() { return auto && inView && !kbd && !document.hidden; }
    function frame(ts) {
      raf = 0;
      if (!running()) return;
      if (last) elapsed += Math.min(ts - last, 100);           // ignore long gaps (tab switches, jank)
      last = ts;
      var p = Math.min(elapsed / dur, 1);
      cur.style.setProperty('--p', p.toFixed(4));
      if (p >= 1) select(tabs[(tabs.indexOf(cur) + 1) % tabs.length]);
      raf = requestAnimationFrame(frame);
    }
    function sync() {
      root.classList.toggle('autoplay', auto);
      root.classList.toggle('paused', auto && !running());
      if (running() && !raf) { last = 0; raf = requestAnimationFrame(frame); }
    }

    tabs.forEach(function (b, i) {
      b.tabIndex = i === 0 ? 0 : -1;
      b.addEventListener('click', function () { if (b !== cur) select(b, false, 1.6); else elapsed = 0; sync(); });
      b.addEventListener('keydown', function (e) {
        var d = (e.key === 'ArrowDown' || e.key === 'ArrowRight') ? 1 : (e.key === 'ArrowUp' || e.key === 'ArrowLeft') ? -1 : 0;
        if (d) { e.preventDefault(); select(tabs[(i + d + tabs.length) % tabs.length], true, 1.6); }
      });
    });
    $$('[data-next]', root).forEach(function (n) {
      n.addEventListener('click', function () {
        var i = tabs.indexOf(cur);
        select(tabs[Math.min(i + 1, tabs.length - 1)], true, 1.6); sync();
      });
    });
    select(cur);
    if (auto) {
      new IntersectionObserver(function (es) { inView = es[0].isIntersecting; sync(); },
        { rootMargin: '-22% 0px -22% 0px', threshold: 0 }).observe(root);
      document.addEventListener('visibilitychange', sync);
      // Keyboard users steer it themselves: pause while focus-visible is inside, resume when they leave.
      root.addEventListener('focusin', function (e) { try { kbd = e.target.matches(':focus-visible'); } catch (x) { kbd = false; } sync(); });
      root.addEventListener('focusout', function (e) { if (!root.contains(e.relatedTarget)) { kbd = false; sync(); } });
    }
  });"""

s = open("owow.js").read()
i = s.index(OLD_START)
j = s.index(OLD_END, i) + len(OLD_END)
s = s[:i] + NEW + s[j:]

# typed chat: optional data-speed so chats inside steppers fit a shorter step
R = [
    ("    var msgs = $$('[data-msg]', box), running = false, timer = null;",
     "    var msgs = $$('[data-msg]', box), running = false, timer = null, sp = parseFloat(box.getAttribute('data-speed') || '1');"),
    ("k++; timer = setTimeout(next, 900); return; }", "k++; timer = setTimeout(next, 900 * sp); return; }"),
    ("timer = setTimeout(function () { t.remove(); m.classList.add('show'); k++; timer = setTimeout(next, 650); }, who === 'me' ? 1000 : 800);",
     "timer = setTimeout(function () { t.remove(); m.classList.add('show'); k++; timer = setTimeout(next, 650 * sp); }, (who === 'me' ? 1000 : 800) * sp);"),
]
for a, b in R:
    assert a in s, a[:60]
    s = s.replace(a, b)
open("owow.js", "w").write(s)

css_old = '.stepper.autoplay .step[aria-selected="true"]::after{transition:width var(--dur,5s) linear}'
css_new = ('.stepper.autoplay .step[aria-selected="true"]::after{width:calc(var(--p,0) * 100%)}\n'
           '.stepper .step small{transition:max-height 380ms cubic-bezier(.2,.7,.2,1),opacity 280ms ease,margin 280ms}\n'
           '.step[aria-selected="true"] small{max-height:150px}\n'
           '.stepper.paused .step[aria-selected="true"]::after{opacity:.55}')
c = open("owow.css").read()
assert css_old in c
c = c.replace(css_old, css_new)
# phones: keep every step description visible so the page doesn't jump while autoplay moves
mob = """
/* stepper on phones: descriptions stay open so the page height doesn't change as steps advance */
@media (max-width:960px){
  .step small{max-height:none;opacity:1;margin-top:var(--sp-1)}
  .step:not([aria-selected="true"]) small{color:var(--fg-3);opacity:.75}
}
"""
if "/* stepper on phones" not in c:
    c = c.rstrip() + "\n" + mob
open("owow.css", "w").write(c)

# builder: shorter default step time; faster chats inside the Captain stepper
b = open("tools/build_v5.py").read()
R2 = [
    ('data-stepper data-autoplay="5600"', 'data-stepper data-autoplay="3600"'),
    ('data-stepper data-autoplay="6500"', 'data-stepper data-autoplay="3600"'),
    ('<div class="chat" data-chat>\n            <div class="bub me" id="script"', '<div class="chat" data-chat data-speed="0.6">\n            <div class="bub me" id="script"'),
    ('<div class="chat" data-chat>\n              <div class="bub sys" data-msg="sys"><b>+1</b> You joined', '<div class="chat" data-chat data-speed="0.6">\n              <div class="bub sys" data-msg="sys"><b>+1</b> You joined'),
    ('CSS_V, JS_V = "31", "20"', 'CSS_V, JS_V = "32", "21"'),
]
for a, bb in R2:
    assert a in b, a[:50]
    b = b.replace(a, bb)
open("tools/build_v5.py", "w").write(b)
print("ok")
