"""owow.js for v6: form copy without contractions, Captain hours dropdown, See-all dialogs, trait counter."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, "owow.js")
s = open(p).read()
R = [
    ("""      v.innerHTML = (cOk && jOk && pOk) ? '<div class="verdict ok"><svg aria-hidden="true"><use href="#i-chk"/></svg><span><b>Great news, you qualify.</b>One more step: tell us where to send your invitation code.</span></div>'
        : (cOk && jOk) ? no("Your phone isn’t supported yet.", "You can still apply. We’ll tell you about the phone plan on WhatsApp.")
        : no("We’re not in your " + (!cOk ? "country" : "job type") + " yet.", "Leave your details and we’ll message you when we are.");""",
     """      v.innerHTML = (cOk && jOk && pOk) ? '<div class="verdict ok"><svg aria-hidden="true"><use href="#i-chk"/></svg><span><b>You match all three.</b>One more step: tell us where to send your answer.</span></div>'
        : (cOk && jOk) ? no("Your phone is not supported.", "Other phone models cannot run the recording app properly, so clips recorded on them cannot be approved. You can still leave your details.")
        : no("We are not in your " + (!cOk ? "country" : "job type") + " yet.", "Leave your details and we will message you when we are.");"""),
    ('f(form, "title").textContent = step === 1 ? "Check if you qualify" : "Where should we send your invitation code?";',
     'f(form, "title").textContent = step === 1 ? "See if you qualify" : "Where should we send your answer?";'),
    ("""    $$("input[type=radio]", form).forEach(function (r) { r.addEventListener("change", function () { mirror(form, "captain"); }); });""",
     """    $$("input[type=radio]", form).forEach(function (r) { r.addEventListener("change", function () { mirror(form, "captain"); }); });
    var hrs = f(form, "hours");
    if (hrs && hrs.tagName === "SELECT") hrs.addEventListener("change", function () { mark(hrs, false); mirror(form, "captain"); });"""),
    ("""      if (mark(w, w.value.replace(/\\D/g, "").length < 7, "Enter a WhatsApp number we can reach")) first = first || w;
      if (first) { first.focus(); return; }
      window.owow.submit(f(form, "submit"), function () {
        f(form, "s1").hidden = true;""",
     """      if (mark(w, w.value.replace(/\\D/g, "").length < 7, "Enter a WhatsApp number we can reach")) first = first || w;
      if (hrs && hrs.tagName === "SELECT" && mark(hrs, !hrs.value, "Choose your hours")) first = first || hrs;
      if (first) { first.focus(); return; }
      window.owow.submit(f(form, "submit"), function () {
        f(form, "s1").hidden = true;"""),
    ("""    var btns = $$("[aria-pressed]", root), n = document.querySelector("[data-traits-n]"), bar = document.querySelector("[data-traits-bar]"), msg = document.querySelector("[data-traits-msg]");
    function upd() {
      var k = btns.filter(function (b) { return b.getAttribute("aria-pressed") === "true"; }).length;
      n.textContent = k + " of " + btns.length;
      bar.style.width = (k / btns.length * 100) + "%";
      msg.textContent = k === 0 ? "Tap the qualities that sound like you."
        : k < 3 ? "A good start. The Captain group teaches you the rest."
        : k < 6 ? "You’ve got what it takes. Most great Captains start right here."
        : "You’re a natural Captain. Apply now and claim your area.";
      root.parentNode.classList.toggle("strong", k >= 3);
    }""",
     """    var btns = $$("[aria-pressed]", root), n = document.querySelector("[data-traits-n]"), bar = document.querySelector("[data-traits-bar]"),
        msg = document.querySelector("[data-traits-msg]"), cta = document.querySelector("[data-traits-cta]");
    function upd() {
      var k = btns.filter(function (b) { return b.getAttribute("aria-pressed") === "true"; }).length;
      if (n) n.textContent = k + " of " + btns.length + " sound like you";
      if (bar) bar.style.width = (k / btns.length * 100) + "%";
      if (msg) msg.textContent = k === 0 ? "Tap the qualities that sound like you." : k < 3 ? "A good start. The Captain group teaches you the rest." : "You have what it takes. Apply now.";
      if (cta) cta.classList.toggle("on", k >= 2);
      root.parentNode.classList.toggle("strong", k >= 3);
    }"""),
]
for a, b in R:
    assert a in s, a[:70]
    s = s.replace(a, b)

DLG = """
  /* ---------- "See all" dialogs (countries, jobs) ---------- */
  $$("[data-dialog]").forEach(function (b) {
    b.addEventListener("click", function (e) {
      var d = document.getElementById(b.getAttribute("data-dialog"));
      if (!d) return;
      e.preventDefault();
      if (d.showModal) d.showModal(); else d.setAttribute("open", "");
    });
  });
  $$("dialog.dlg").forEach(function (d) {
    d.addEventListener("click", function (e) { if (e.target === d && d.close) d.close(); });   // tap outside the panel
    $$("[data-dialog-close]", d).forEach(function (x) { x.addEventListener("click", function () { if (d.close) d.close(); else d.removeAttribute("open"); }); });
  });
})();
"""
end = s.rstrip()
assert end.endswith("})();")
s = end[:-len("})();")] + DLG.lstrip("\n")
open(p, "w").write(s)
print("ok")
