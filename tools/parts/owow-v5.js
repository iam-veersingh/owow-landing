
/* =========================================================================
   v5 · forms (any number per page, kept in sync), clip player,
   scroll-to-form, REC clocks, Captain trait meter
   ========================================================================= */
(function () {
  'use strict';
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var REDUCE = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  var PROGRAM = [["Argentina","+54"],["Belize","+501"],["Bolivia","+591"],["Brazil","+55"],["Chile","+56"],["Colombia","+57"],["Costa Rica","+506"],["Ecuador","+593"],["El Salvador","+503"],["Guatemala","+502"],["Honduras","+504"],["Mexico","+52"],["Nicaragua","+505"],["Panama","+507"],["Paraguay","+595"],["Peru","+51"],["South Africa","+27"],["Ukraine","+380"],["Uruguay","+598"],["Venezuela","+58"]];
  var JOBS = ["Commercial cleaning","Restaurants and commercial kitchens","Food production","Hotels","Construction and renovation","Plumbing, HVAC and electrical","Vehicle service and repair","Warehouses and logistics","Manufacturing and production","Workshops and fabrication","Farm and field work","Industrial laundry","Event setup and teardown","Hair salons and barbershops","Retail and stores"];
  var OK_PHONES = ["iphone-ok", "pixel-ok", "samsung-ok"];
  var ALL = ("Afghanistan|93;Albania|355;Algeria|213;Andorra|376;Angola|244;Antigua and Barbuda|1;Argentina|54;Armenia|374;Australia|61;Austria|43;Azerbaijan|994;Bahamas|1;Bahrain|973;Bangladesh|880;Barbados|1;Belarus|375;Belgium|32;Belize|501;Benin|229;Bhutan|975;Bolivia|591;Bosnia and Herzegovina|387;Botswana|267;Brazil|55;Brunei|673;Bulgaria|359;Burkina Faso|226;Burundi|257;Cambodia|855;Cameroon|237;Canada|1;Cape Verde|238;Central African Republic|236;Chad|235;Chile|56;China|86;Colombia|57;Comoros|269;Congo|242;Costa Rica|506;Côte d’Ivoire|225;Croatia|385;Cuba|53;Cyprus|357;Czechia|420;DR Congo|243;Denmark|45;Djibouti|253;Dominica|1;Dominican Republic|1;Ecuador|593;Egypt|20;El Salvador|503;Equatorial Guinea|240;Eritrea|291;Estonia|372;Eswatini|268;Ethiopia|251;Fiji|679;Finland|358;France|33;Gabon|241;Gambia|220;Georgia|995;Germany|49;Ghana|233;Greece|30;Grenada|1;Guatemala|502;Guinea|224;Guinea-Bissau|245;Guyana|592;Haiti|509;Honduras|504;Hong Kong|852;Hungary|36;Iceland|354;India|91;Indonesia|62;Iran|98;Iraq|964;Ireland|353;Israel|972;Italy|39;Jamaica|1;Japan|81;Jordan|962;Kazakhstan|7;Kenya|254;Kiribati|686;Kosovo|383;Kuwait|965;Kyrgyzstan|996;Laos|856;Latvia|371;Lebanon|961;Lesotho|266;Liberia|231;Libya|218;Liechtenstein|423;Lithuania|370;Luxembourg|352;Madagascar|261;Malawi|265;Malaysia|60;Maldives|960;Mali|223;Malta|356;Marshall Islands|692;Mauritania|222;Mauritius|230;Mexico|52;Micronesia|691;Moldova|373;Monaco|377;Mongolia|976;Montenegro|382;Morocco|212;Mozambique|258;Myanmar|95;Namibia|264;Nauru|674;Nepal|977;Netherlands|31;New Zealand|64;Nicaragua|505;Niger|227;Nigeria|234;North Macedonia|389;Norway|47;Oman|968;Pakistan|92;Palau|680;Palestine|970;Panama|507;Papua New Guinea|675;Paraguay|595;Peru|51;Philippines|63;Poland|48;Portugal|351;Puerto Rico|1;Qatar|974;Romania|40;Russia|7;Rwanda|250;Saint Kitts and Nevis|1;Saint Lucia|1;Saint Vincent and the Grenadines|1;Samoa|685;San Marino|378;São Tomé and Príncipe|239;Saudi Arabia|966;Senegal|221;Serbia|381;Seychelles|248;Sierra Leone|232;Singapore|65;Slovakia|421;Slovenia|386;Solomon Islands|677;Somalia|252;South Africa|27;South Korea|82;South Sudan|211;Spain|34;Sri Lanka|94;Sudan|249;Suriname|597;Sweden|46;Switzerland|41;Syria|963;Taiwan|886;Tajikistan|992;Tanzania|255;Thailand|66;Timor-Leste|670;Togo|228;Tonga|676;Trinidad and Tobago|1;Tunisia|216;Turkey|90;Turkmenistan|993;Tuvalu|688;Uganda|256;Ukraine|380;United Arab Emirates|971;United Kingdom|44;United States|1;Uruguay|598;Uzbekistan|998;Vanuatu|678;Venezuela|58;Vietnam|84;Yemen|967;Zambia|260;Zimbabwe|263")
    .split(";").map(function (x) { var p = x.split("|"); return [p[0], "+" + p[1]]; });

  // Best guess at the visitor's country from the browser language (e.g. es-CO → Colombia). Always editable.
  var GUESS = (function () {
    try {
      var tag = (navigator.languages && navigator.languages[0]) || navigator.language || "";
      var region = (tag.split("-")[1] || "").toUpperCase();
      if (!region || !window.Intl || !Intl.DisplayNames) return "";
      return new Intl.DisplayNames(["en"], { type: "region" }).of(region) || "";
    } catch (e) { return ""; }
  })();

  function opt(sel, v, t, cc) { var o = document.createElement("option"); o.value = v; o.textContent = t; if (cc) o.dataset.cc = cc; sel.appendChild(o); return o; }
  function f(form, k) { return form.querySelector('[data-f="' + k + '"]'); }
  function ccOf(sel) { var o = sel.selectedOptions && sel.selectedOptions[0]; return (o && o.dataset.cc) || "+"; }
  function guess(sel) { if (GUESS && [].some.call(sel.options, function (o) { return o.value === GUESS; })) sel.value = GUESS; }
  var mark = function (el, bad, msg) { return window.owow.mark(el, bad, msg); };

  /* twin forms (hero + bottom) share what the visitor typed, so nobody types twice */
  function mirror(form, kind) {
    $$('form[data-form="' + kind + '"]').forEach(function (other) {
      if (other === form) return;
      $$("input[data-f],select[data-f]", form).forEach(function (el) {
        if (el.type === "radio") {
          if (el.checked) { var r = other.querySelector('input[type=radio][data-f="' + el.getAttribute("data-f") + '"][value="' + el.value + '"]'); if (r) r.checked = true; }
          return;
        }
        var twin = f(other, el.getAttribute("data-f"));
        if (twin && twin !== document.activeElement) twin.value = el.value;
      });
      if (other._refresh) other._refresh();
    });
  }

  /* ---------- contributor form: qualify (step 1) → contact (step 2) → done ---------- */
  function contributor(form) {
    var c = f(form, "country"), p = f(form, "phone"), j = f(form, "job"), v = f(form, "verdict");
    PROGRAM.forEach(function (x) { opt(c, x[0], x[0], x[1]); }); opt(c, "other", "Another country");
    JOBS.forEach(function (x) { opt(j, x, x); }); opt(j, "other", "None of these");
    guess(c);
    var steps = [null, f(form, "s1"), f(form, "s2"), f(form, "s3")];
    function verdict() {
      if (!c.value || !p.value || !j.value) { v.innerHTML = ""; return; }
      var cOk = c.value !== "other", jOk = j.value !== "other", pOk = OK_PHONES.indexOf(p.value) > -1;
      var no = function (t, d) { return '<div class="verdict no"><svg aria-hidden="true"><use href="#i-info"/></svg><span><b>' + t + "</b>" + d + "</span></div>"; };
      v.innerHTML = (cOk && jOk && pOk) ? '<div class="verdict ok"><svg aria-hidden="true"><use href="#i-chk"/></svg><span><b>Great news, you qualify.</b>One more step: tell us where to send your invitation code.</span></div>'
        : (cOk && jOk) ? no("Your phone isn’t supported yet.", "You can still apply. We’ll tell you about the phone plan on WhatsApp.")
        : no("We’re not in your " + (!cOk ? "country" : "job type") + " yet.", "Leave your details and we’ll message you when we are.");
    }
    function refresh() {
      verdict(); f(form, "cc").textContent = ccOf(c);
      var ref = f(form, "ref"); if (ref.value) { f(form, "ref-wrap").hidden = false; f(form, "ref-toggle").hidden = true; }
    }
    form._refresh = refresh;
    function go(step) {
      for (var k = 1; k <= 3; k++) steps[k].hidden = k !== step;
      f(form, "head").hidden = step === 3; f(form, "foot").hidden = step === 3;
      f(form, "prog-l").textContent = "Step " + Math.min(step, 2) + " of 2";
      f(form, "prog-b").style.width = step === 1 ? "50%" : "100%";
      f(form, "title").textContent = step === 1 ? "Check if you qualify" : "Where should we send your invitation code?";
    }
    [c, p, j].forEach(function (el) { el.addEventListener("change", function () { mark(el, false); refresh(); mirror(form, "contributor"); }); });
    f(form, "next").addEventListener("click", function () {
      var first = null;
      [[c, "Choose your country"], [p, "Choose your phone"], [j, "Choose your job"]].forEach(function (x) { if (mark(x[0], !x[0].value, x[1]) && !first) first = x[0]; });
      if (first) { first.focus(); return; }
      go(2); f(form, "name").focus();
    });
    f(form, "back").addEventListener("click", function () { go(1); c.focus(); });
    f(form, "ref-toggle").addEventListener("click", function () { f(form, "ref-wrap").hidden = false; this.hidden = true; f(form, "ref").focus(); });
    ["name", "wa", "ref"].forEach(function (k) { var el = f(form, k); el.addEventListener("input", function () { mark(el, false); mirror(form, "contributor"); }); });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var n = f(form, "name"), w = f(form, "wa"), first = null;
      if (mark(n, !n.value.trim(), "Enter your name")) first = first || n;
      if (mark(w, w.value.replace(/\D/g, "").length < 7, "Enter a WhatsApp number we can reach")) first = first || w;
      if (first) { first.focus(); return; }
      window.owow.submit(f(form, "submit"), function () { go(3); steps[3].focus(); });
    });
    go(1); refresh();
  }

  /* ---------- Captain form: one step → done ---------- */
  function captain(form) {
    var c = f(form, "country");
    ALL.forEach(function (x) { opt(c, x[0], x[0], x[1]); });
    guess(c);
    function refresh() { f(form, "cc").textContent = ccOf(c); }
    form._refresh = refresh;
    c.addEventListener("change", function () { mark(c, false); refresh(); mirror(form, "captain"); });
    ["name", "city", "wa"].forEach(function (k) { var el = f(form, k); el.addEventListener("input", function () { mark(el, false); mirror(form, "captain"); }); });
    $$("input[type=radio]", form).forEach(function (r) { r.addEventListener("change", function () { mirror(form, "captain"); }); });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var n = f(form, "name"), ci = f(form, "city"), w = f(form, "wa"), first = null;
      if (mark(n, !n.value.trim(), "Enter your name")) first = first || n;
      if (mark(c, !c.value, "Choose your country")) first = first || c;
      if (mark(ci, !ci.value.trim(), "Enter your city")) first = first || ci;
      if (mark(w, w.value.replace(/\D/g, "").length < 7, "Enter a WhatsApp number we can reach")) first = first || w;
      if (first) { first.focus(); return; }
      window.owow.submit(f(form, "submit"), function () {
        f(form, "s1").hidden = true; f(form, "head").hidden = true; f(form, "foot").hidden = true;
        var d = f(form, "s2"); d.hidden = false; d.focus();
      });
    });
    refresh();
  }

  $$('form[data-form="contributor"]').forEach(contributor);
  $$('form[data-form="captain"]').forEach(captain);

  /* ---------- CTAs: if the hero form is on screen, focus it instead of jumping away ---------- */
  var heroForm = document.querySelector("[data-hero-form]");
  $$("[data-to-form]").forEach(function (a) {
    a.addEventListener("click", function (e) {
      if (!heroForm) return;
      var r = heroForm.getBoundingClientRect();
      if (r.top < innerHeight * 0.85 && r.bottom > 120) {
        e.preventDefault();
        var first = $$("select,input", heroForm).filter(function (el) { return el.offsetParent !== null && el.type !== "radio"; })[0];
        if (first) first.focus({ preventScroll: true });
        heroForm.classList.remove("nudge"); void heroForm.offsetWidth; heroForm.classList.add("nudge");
      }
    });
  });

  /* ---------- clip player: set data-video="assets/clips/name.mp4" to show a play button ---------- */
  $$("[data-clip]").forEach(function (el) {
    var src = el.getAttribute("data-video"), btn = el.querySelector("[data-play]");
    if (!src || !btn) return;
    el.classList.add("has-video"); btn.hidden = false;
    btn.addEventListener("click", function () {
      var vid = document.createElement("video");
      vid.src = src; vid.controls = true; vid.playsInline = true; vid.setAttribute("playsinline", "");
      el.appendChild(vid); el.classList.add("playing");
      var pr = vid.play(); if (pr && pr.catch) pr.catch(function () {});
    });
  });

  /* ---------- REC clocks ---------- */
  $$("[data-clock]").forEach(function (el) {
    var p = el.textContent.split(":").map(Number), t = p[0] * 3600 + p[1] * 60 + p[2];
    if (REDUCE) return;
    setInterval(function () {
      t++;
      el.textContent = [Math.floor(t / 3600), Math.floor(t % 3600 / 60), t % 60].map(function (x) { return String(x).padStart(2, "0"); }).join(":");
    }, 1000);
  });

  /* ---------- Captain traits: tap what sounds like you ---------- */
  $$("[data-traits]").forEach(function (root) {
    var btns = $$("[aria-pressed]", root), n = document.querySelector("[data-traits-n]"), bar = document.querySelector("[data-traits-bar]"), msg = document.querySelector("[data-traits-msg]");
    function upd() {
      var k = btns.filter(function (b) { return b.getAttribute("aria-pressed") === "true"; }).length;
      n.textContent = k + " of " + btns.length;
      bar.style.width = (k / btns.length * 100) + "%";
      msg.textContent = k === 0 ? "Tap the qualities that sound like you."
        : k < 3 ? "A good start. The Captain group teaches you the rest."
        : k < 6 ? "You’ve got what it takes. Most great Captains start right here."
        : "You’re a natural Captain. Apply now and claim your area.";
      root.parentNode.classList.toggle("strong", k >= 3);
    }
    btns.forEach(function (b) { b.addEventListener("click", function () { b.setAttribute("aria-pressed", b.getAttribute("aria-pressed") === "true" ? "false" : "true"); upd(); }); });
    upd();
  });
})();
