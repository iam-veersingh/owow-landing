/* O'WOW landing behaviour (v4)
   - Guided stepper, sticky mobile CTA, copy buttons, invite-code prefill, form helpers
   - Scroll reveals + count-ups (only when motion is allowed)
   - Live canvases: particle globe, team network, dot-matrix horizon
   - UI sequences: clip-status flow, typed chat
   No dependencies. Everything renders a complete still frame with reduced motion. */
(function () {
  'use strict';
  var REDUCE = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var IO = 'IntersectionObserver' in window;
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var ACCENT = [255, 90, 31];

  /* ---------- stepper ----------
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
      if (last) elapsed += Math.min(ts - last, 250);           // ignore long gaps (jank); hidden tabs pause via visibilitychange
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
  });

  /* ---------- sticky mobile CTA ---------- */
  var bar = document.querySelector('.mcta'), heroCta = document.querySelector('[data-hero-form],[data-hero-cta]'), form = document.getElementById('apply');
  if (bar && heroCta && IO) {
    var heroOut = false, formIn = false;
    var sync = function () { bar.classList.toggle('show', heroOut && !formIn); };
    new IntersectionObserver(function (es) { heroOut = !es[0].isIntersecting && es[0].boundingClientRect.top < 0; sync(); }).observe(heroCta);
    if (form) new IntersectionObserver(function (es) { formIn = es[0].isIntersecting; sync(); }, { threshold: 0.1 }).observe(form);
  }

  /* ---------- copy buttons ---------- */
  function selectNode(el) { if (!el) return; var r = document.createRange(); r.selectNodeContents(el); var s = getSelection(); s.removeAllRanges(); s.addRange(r); }
  $$('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () {
      var src = document.getElementById(b.getAttribute('data-copy')), text = src ? src.textContent.trim() : '';
      var label = b.querySelector('[data-label]') || b, orig = label.textContent;
      var done = function (m) { label.textContent = m; setTimeout(function () { label.textContent = orig; }, 1800); };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(function () { done('Copied'); }, function () { selectNode(src); done('Selected, now copy'); });
      else { selectNode(src); done('Selected, now copy'); }
    });
  });

  /* ---------- invite code prefill ---------- */
  try {
    var q = new URLSearchParams(location.search), ref = q.get('ref') || q.get('captain');
    if (ref) $$('[data-ref]').forEach(function (i) {
      i.value = ref;
      var w = i.closest('[data-ref-wrap]'); if (w) w.hidden = false;
      var fm = i.closest('form'), t = fm && fm.querySelector('[data-ref-toggle]'); if (t) t.hidden = true;
    });
  } catch (e) {}

  /* ---------- form helpers ---------- */
  window.owow = {
    mark: function (el, bad, msg) {
      el.setAttribute('aria-invalid', bad ? 'true' : 'false');
      var id = el.id + '-err', e = document.getElementById(id);
      if (bad) {
        if (!e) { e = document.createElement('span'); e.className = 'err'; e.id = id; (el.closest('.field') || el.parentNode).appendChild(e); }
        e.textContent = msg; el.setAttribute('aria-describedby', id);
      } else if (e) { e.remove(); el.removeAttribute('aria-describedby'); }
      return bad;
    },
    // TODO(launch): replace the timeout with the real POST of `data`, then call done() on success.
    // `data` holds every form field plus `form` ("contributor" or "captain") and `tags`. Store the tags with the
    // sign up: "Phone not supported yet" marks people on other phone models, to contact when their phone is supported.
    submit: function (btn, data, done) {
      if (typeof data === 'function') { done = data; data = {}; }
      window.owow.lastSubmission = data;
      var html = btn.innerHTML;
      btn.setAttribute('aria-busy', 'true');
      btn.innerHTML = '<span class="spin" aria-hidden="true"></span>Sending';
      setTimeout(function () { btn.removeAttribute('aria-busy'); btn.innerHTML = html; done(); }, 700);
    }
  };

  /* ---------- reveal + count-up ---------- */
  function countUp(el) {
    var raw = el.getAttribute('data-count'), end = parseFloat(raw), dec = (raw.split('.')[1] || '').length;
    var pre = el.getAttribute('data-prefix') || '', suf = el.getAttribute('data-suffix') || '', t0 = null;
    (function step(ts) {
      if (!t0) t0 = ts;
      var k = Math.min((ts - t0) / 1400, 1), e = 1 - Math.pow(1 - k, 3);
      el.textContent = pre + (end * e).toFixed(dec) + suf;
      if (k < 1) requestAnimationFrame(step);
    })(performance.now());
  }
  if (!REDUCE && IO) {
    document.documentElement.classList.add('motion');
    var ro = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        e.target.classList.add('in');
        $$('[data-count]', e.target).forEach(countUp);
        ro.unobserve(e.target);
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
    $$('[data-reveal],[data-stagger],.track,.stats').forEach(function (el) { ro.observe(el); });
  }

  /* ---------- clip-status flow ---------- */
  $$('[data-flow]').forEach(function (ul) {
    var li = $$('li', ul), i = 0;
    function paint() {
      li.forEach(function (l, k) {
        l.classList.toggle('is-done', k < i);
        l.classList.toggle('is-cur', k === i);
        l.classList.toggle('is-final', k === i && k === li.length - 1);
      });
    }
    paint();
    if (REDUCE) { i = li.length - 1; paint(); return; }
    (function tick() {
      var hold = i === li.length - 1 ? 2800 : 1600;
      setTimeout(function () { i = (i + 1) % li.length; paint(); tick(); }, hold);
    })();
  });

  /* ---------- typed chat ---------- */
  $$('[data-chat]').forEach(function (box) {
    box.classList.add('js-chat');
    var msgs = $$('[data-msg]', box), running = false, timer = null, sp = parseFloat(box.getAttribute('data-speed') || '1');
    function visible() { return box.offsetParent !== null; }
    function reset() { msgs.forEach(function (m) { m.classList.remove('show'); }); $$('.typing', box).forEach(function (t) { t.remove(); }); }
    function run() {
      if (running || !visible()) return;
      if (REDUCE) { msgs.forEach(function (m) { m.classList.add('show'); }); return; }
      running = true; reset();
      var k = 0;
      (function next() {
        if (!visible()) { running = false; return; }
        if (k >= msgs.length) { timer = setTimeout(function () { running = false; run(); }, parseInt(box.getAttribute('data-hold') || '4200', 10)); return; }
        var m = msgs[k], who = m.getAttribute('data-msg');
        if (who === 'sys') { m.classList.add('show'); box.dispatchEvent(new CustomEvent('owow:joined', { bubbles: true })); k++; timer = setTimeout(next, 900 * sp); return; }
        var t = document.createElement('div');
        t.className = 'typing' + (who === 'them' ? ' them' : '');
        t.innerHTML = '<i></i><i></i><i></i>';
        box.insertBefore(t, m);
        timer = setTimeout(function () { t.remove(); m.classList.add('show'); k++; timer = setTimeout(next, 650 * sp); }, (who === 'me' ? 1000 : 800) * sp);
      })();
    }
    if (IO) new IntersectionObserver(function (es) { if (es[0].isIntersecting) run(); }).observe(box);
    var panel = box.closest('[role="tabpanel"]');
    if (panel) panel.addEventListener('owow:show', function () { clearTimeout(timer); running = false; run(); });
  });


  /* ---------- Captain neighbourhood: each sign-up in the chat lights a place on the map ---------- */
  $$('[data-hood]').forEach(function (root) {
    var routes = $$('[data-route]', root), n = routes.length, count = 0, out = document.getElementById('team-n');
    var lens = routes.map(function (r) { var L = r.getTotalLength ? r.getTotalLength() : 300; r.style.strokeDasharray = L; r.style.strokeDashoffset = L; return L; });
    function light(i, animate) {
      var r = routes[i]; if (!r) return;
      var b = root.querySelector('[data-target="' + i + '"]'), tg = root.querySelector('[data-tag="' + i + '"]');
      r.classList.toggle('live', true);
      if (animate) { r.style.transition = 'none'; r.style.strokeDashoffset = lens[i]; void r.getBoundingClientRect(); r.style.transition = 'stroke-dashoffset 1.2s cubic-bezier(.2,.7,.2,1), opacity .6s'; }
      r.style.strokeDashoffset = 0;
      setTimeout(function () {
        if (b) b.classList.toggle('on', true);
        if (tg && animate) { tg.classList.toggle('show', true); setTimeout(function () { tg.classList.toggle('show', false); }, 2600); }
        r.classList.toggle('done', true);
        count++; if (out) out.textContent = count;
      }, animate ? 1150 : 0);
    }
    function reset() {
      routes.forEach(function (r, i) { r.classList.toggle('live', false); r.classList.toggle('done', false); r.style.transition = 'none'; r.style.strokeDashoffset = lens[i]; });
      $$('[data-target]', root).forEach(function (b) { b.classList.toggle('on', false); });
      count = 0; if (out) out.textContent = 0;
    }
    if (REDUCE) { for (var i = 0; i < n; i++) light(i, false); return; }
    light(0, false); light(1, false);
    root.addEventListener('owow:joined', function () {
      if (count >= n) { reset(); light(0, false); light(1, false); return; }
      light(count, true);
    });
  });

  /* ======================================================================
     Canvas helpers
     ====================================================================== */
  function makeCanvas(c, draw) {
    var ctx = c.getContext('2d'), dpr = Math.min(window.devicePixelRatio || 1, 2), w = 0, h = 0, raf = 0, onScreen = true, t0 = performance.now();
    function size() {
      var r = c.getBoundingClientRect();
      w = Math.max(1, Math.round(r.width * dpr)); h = Math.max(1, Math.round(r.height * dpr));
      if (c.width !== w || c.height !== h) { c.width = w; c.height = h; }
    }
    function frame(now) {
      draw(ctx, w, h, dpr, now - t0);
      if (!REDUCE && onScreen) raf = requestAnimationFrame(frame);
    }
    size();
    if ('ResizeObserver' in window) new ResizeObserver(function () { size(); if (REDUCE || !onScreen) draw(ctx, w, h, dpr, 0); }).observe(c);
    if (IO) new IntersectionObserver(function (es) {
      var was = onScreen; onScreen = es[0].isIntersecting;
      if (onScreen && !was && !REDUCE) { cancelAnimationFrame(raf); raf = requestAnimationFrame(frame); }
    }).observe(c);
    requestAnimationFrame(frame);
    return { get w() { return w; }, get h() { return h; } };
  }
  var rgba = function (c, a) { return 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + a + ')'; };
  var D2R = Math.PI / 180;

  /* ---------- dotted-land globe with staged uplink arcs ---------- */
  // Simplified coastlines [lon, lat]. Rough on purpose: rendered as dots.
  var LAND = [
    [[-77,8],[-72,12],[-62,10.5],[-52,5],[-50,0],[-44,-2.5],[-35,-5],[-35,-9],[-39,-15],[-41,-22],[-48,-26],[-53,-34],[-58,-38],[-62,-41],[-65,-45],[-68,-50],[-69,-55],[-73,-53],[-75,-46],[-73,-37],[-71,-30],[-70,-18],[-76,-14],[-81,-6],[-80,-1],[-78,2]],
    [[-168,66],[-160,70],[-140,70],[-125,70],[-110,73],[-95,72],[-80,73],[-75,63],[-62,58],[-56,52],[-60,46],[-66,44],[-70,42],[-74,40],[-76,35],[-81,31],[-80,25],[-82,27],[-85,30],[-90,29],[-97,27],[-97,22],[-94,18],[-90,21],[-87,21],[-88,16],[-84,15],[-83,10],[-79,9],[-77,8],[-80,7.5],[-85,10],[-87,13],[-92,14.5],[-96,16],[-105,20],[-106,23],[-110,24],[-112,29],[-114,31],[-117,32],[-121,35],[-124,40],[-124,46],[-126,50],[-132,55],[-140,60],[-150,61],[-158,58],[-165,61]],
    [[-73,78],[-60,82],[-30,83],[-20,75],[-22,70],[-40,65],[-45,60],[-52,64],[-55,70],[-65,76]],
    [[-85,22],[-80,23],[-74,20],[-77,19.8],[-82,21.5]],
    [[-17,21],[-16,28],[-10,30],[-6,35.5],[10,37],[11,33],[20,31],[25,31.5],[32,31],[34,28],[38,18],[43,12],[51,12],[47,6],[42,-2],[40,-10],[40,-16],[35,-24],[33,-29],[28,-33],[20,-35],[17,-30],[12,-18],[13,-10],[9,-1],[9,4],[5,6],[-4,5],[-8,4.5],[-13,8],[-17,14]],
    [[44,-12],[50,-15],[47,-25],[44,-24]],
    [[-10,36],[-9,43],[-1,44],[-4.5,48.5],[2,51],[8,54],[9,57],[5,59],[5,62],[14,68],[22,71],[32,70],[42,67],[55,69],[70,73],[80,73],[100,77],[115,74],[130,71],[150,71],[170,70],[180,68],[180,65],[165,60],[160,55],[155,59],[142,59],[135,54],[140,48],[130,42],[127,38],[126,35],[121,31],[122,25],[115,22],[108,21],[106,17],[109,12],[105,9],[101,13],[100,7],[103,1.5],[98,8],[98,16],[94,17],[91,22],[86,20],[80,15],[78,8],[73,16],[70,21],[66,25],[57,25],[56,27],[50,30],[48,29.5],[55,22],[59,22],[52,16],[43,13],[39,21],[35,28],[34,31],[36,35],[30,36],[27,37],[26,40],[23,40],[23,37],[20,40],[19,42],[13,45],[12,44],[18,40],[16,38],[12,42],[9,44],[3,43],[0,38],[-6,36]],
    [[-5.5,50],[1,51],[2,53],[-1,55],[-2,58.5],[-5,58.5],[-6,56],[-3,54],[-4.5,52]],
    [[-10,52],[-6,52],[-6,55],[-8,55.3],[-10,54]],
    [[-24,64],[-14,64],[-14,66],[-22,66.5]],
    [[130,31],[135,34],[140,35],[141,38],[142,41],[141,45],[140,42],[138,38],[133,35]],
    [[95,5],[98,4],[104,-2],[106,-6],[102,-4],[97,1]],
    [[109,1],[115,5],[119,6],[118,1],[116,-4],[110,-3]],
    [[105,-6],[114,-7],[114,-8.5],[106,-7]],
    [[131,-1],[141,-3],[150,-6],[147,-9],[141,-9],[136,-5]],
    [[114,-22],[114,-34],[118,-35],[124,-33],[131,-31.5],[138,-35],[141,-38],[147,-39],[150,-37],[153,-31],[153,-25],[146,-19],[145,-14.5],[142,-11],[141,-17],[136,-12],[130,-12],[126,-14],[122,-17]],
    [[172,-35],[178,-38],[175,-42],[171,-44],[167,-46],[170,-41]]
  ];
  function inPoly(lon, lat, poly) {
    var inside = false;
    for (var i = 0, j = poly.length - 1; i < poly.length; j = i++) {
      var xi = poly[i][0], yi = poly[i][1], xj = poly[j][0], yj = poly[j][1];
      if (((yi > lat) !== (yj > lat)) && (lon < (xj - xi) * (lat - yi) / (yj - yi) + xi)) inside = !inside;
    }
    return inside;
  }
  function isLand(lon, lat) { for (var k = 0; k < LAND.length; k++) if (inPoly(lon, lat, LAND[k])) return true; return false; }

  function globe(c) {
    var nodes = JSON.parse(c.getAttribute('data-nodes') || '[]');
    var HUB = [37.44, -122.14];
    function ll(lat, lon) { lat *= D2R; lon *= D2R; return [Math.cos(lat) * Math.sin(lon), Math.sin(lat), Math.cos(lat) * Math.cos(lon)]; }
    // dense Fibonacci sphere, keep land dots + a sparse ocean lattice
    var land = [], sea = [], N = 14000, g = Math.PI * (3 - Math.sqrt(5));
    for (var i = 0; i < N; i++) {
      var y = 1 - (i / (N - 1)) * 2, r = Math.sqrt(1 - y * y), p = i * g;
      var v = [Math.cos(p) * r, y, Math.sin(p) * r];
      var lat = Math.asin(v[1]) / D2R, lon = Math.atan2(v[0], v[2]) / D2R;
      if (isLand(lon, lat)) land.push(v); else if (i % 7 === 0) sea.push(v);
    }
    var nv = nodes.map(function (n) { return ll(n[0], n[1]); }), hv = ll(HUB[0], HUB[1]);
    function slerp(a, b, t, lift) {
      var d = Math.acos(Math.max(-1, Math.min(1, a[0] * b[0] + a[1] * b[1] + a[2] * b[2]))), s = Math.sin(d) || 1;
      var k1 = Math.sin((1 - t) * d) / s, k2 = Math.sin(t * d) / s, h = 1 + lift * Math.sin(Math.PI * t);
      return [(a[0] * k1 + b[0] * k2) * h, (a[1] * k1 + b[1] * k2) * h, (a[2] * k1 + b[2] * k2) * h];
    }
    var arcs = [], nextArc = 0, order = [], oi = 0;
    for (var q = 0; q < nv.length; q++) order.push(q);
    order.sort(function () { return Math.random() - 0.5; });
    var mx = 0, mxT = 0, tilt = -0.28, tiltT = -0.28;
    c.addEventListener('pointermove', function (e) { var b = c.getBoundingClientRect(); mxT = ((e.clientX - b.left) / b.width - 0.5) * 0.5; tiltT = -0.28 + ((e.clientY - b.top) / b.height - 0.5) * 0.18; });
    c.addEventListener('pointerleave', function () { mxT = 0; tiltT = -0.28; });
    var font = function (dpr, px) { return ((px || 10) * dpr) + 'px "Geist Mono", ui-monospace, monospace'; };

    makeCanvas(c, function (ctx, w, h, dpr, t) {
      ctx.clearRect(0, 0, w, h);
      mx += (mxT - mx) * 0.05; tilt += (tiltT - tilt) * 0.05;
      var R = Math.min(w * 0.4, h * 0.43), cx = w * 0.54, cy = h * 0.52, P = 3.6, rs = R * P / Math.sqrt(P * P - 1);
      var a = 66 * D2R + Math.sin(t * 0.00011) * 0.26 + mx, ca = Math.cos(a), sa = Math.sin(a), ct = Math.cos(tilt), st = Math.sin(tilt);
      function pr(v) {
        var x = v[0] * ca + v[2] * sa, z = -v[0] * sa + v[2] * ca, yy = v[1];
        var y2 = yy * ct - z * st, z2 = yy * st + z * ct, s = P / (P - z2);
        return [cx + x * R * s, cy - y2 * R * s, z2];
      }
      // atmosphere + body
      var atm = ctx.createRadialGradient(cx, cy, rs * 0.9, cx, cy, rs * 1.35);
      atm.addColorStop(0, 'rgba(255,90,31,0.10)'); atm.addColorStop(1, 'rgba(255,90,31,0)');
      ctx.fillStyle = atm; ctx.beginPath(); ctx.arc(cx, cy, rs * 1.35, 0, 6.283); ctx.fill();
      var body = ctx.createRadialGradient(cx - rs * 0.35, cy - rs * 0.4, rs * 0.1, cx, cy, rs);
      body.addColorStop(0, '#1F1F1D'); body.addColorStop(1, '#121211');
      ctx.fillStyle = body; ctx.beginPath(); ctx.arc(cx, cy, rs, 0, 6.283); ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,.10)'; ctx.lineWidth = dpr; ctx.beginPath(); ctx.arc(cx, cy, rs, 0, 6.283); ctx.stroke();
      ctx.setLineDash([2 * dpr, 7 * dpr]); ctx.strokeStyle = 'rgba(255,255,255,.08)';
      ctx.beginPath(); ctx.arc(cx, cy, rs * 1.16, 0, 6.283); ctx.stroke(); ctx.setLineDash([]);
      // ocean lattice (front only, very faint)
      ctx.fillStyle = 'rgba(237,237,233,.10)';
      for (var i = 0; i < sea.length; i++) { var s0 = pr(sea[i]); if (s0[2] > 0) ctx.fillRect(s0[0], s0[1], dpr, dpr); }
      // land dots, shaded by facing
      for (var j = 0; j < land.length; j++) {
        var p = pr(land[j]); if (p[2] < -0.02) continue;
        var d = p[2], al = 0.18 + 0.72 * d, sz = (1.1 + 0.9 * d) * dpr;
        ctx.fillStyle = 'rgba(237,237,233,' + al.toFixed(3) + ')';
        ctx.fillRect(p[0] - sz / 2, p[1] - sz / 2, sz, sz);
      }
      // country markers (static, small)
      var proj = nv.map(pr);
      proj.forEach(function (p) { if (p[2] > 0.02) { ctx.fillStyle = rgba(ACCENT, 0.9); ctx.beginPath(); ctx.arc(p[0], p[1], 2.2 * dpr, 0, 6.283); ctx.fill(); } });
      // spawn arcs one at a time from visible countries
      if (!REDUCE && t > nextArc) {
        for (var tries = 0; tries < nv.length; tries++) {
          var k = order[oi % order.length]; oi++;
          if (proj[k][2] > 0.15 && !arcs.some(function (A) { return A.k === k; })) { arcs.push({ k: k, t0: t }); break; }
        }
        nextArc = t + 950;
      }
      if (REDUCE && !arcs.length) [0, 2, 5, 7].forEach(function (k) { if (nv[k]) arcs.push({ k: k, t0: -1000 }); });
      var hp = pr(hv);
      arcs = arcs.filter(function (A) { return REDUCE || t - A.t0 < 3200; });
      arcs.forEach(function (A) {
        var life = REDUCE ? 1.2 : (t - A.t0) / 1000, grow = Math.min(life / 1.2, 1), fade = life > 2.2 ? Math.max(0, 1 - (life - 2.2)) : 1;
        var from = nv[A.k], steps = 48, end = Math.floor(steps * grow);
        ctx.lineWidth = 1.4 * dpr; ctx.lineCap = 'round';
        var prev = null;
        for (var s = 0; s <= end; s++) {
          var pt = pr(slerp(from, hv, s / steps, 0.32));
          if (prev && pt[2] > -0.15) {
            var tailA = Math.max(0.15, s / Math.max(end, 1));
            ctx.strokeStyle = rgba(ACCENT, (0.85 * tailA * fade).toFixed(3));
            ctx.beginPath(); ctx.moveTo(prev[0], prev[1]); ctx.lineTo(pt[0], pt[1]); ctx.stroke();
          }
          prev = pt;
        }
        if (grow < 1 && prev) { ctx.fillStyle = '#FFD2BF'; ctx.beginPath(); ctx.arc(prev[0], prev[1], 2.6 * dpr, 0, 6.283); ctx.fill(); }
        var o = proj[A.k], ph = Math.min(life / 1.4, 1);
        ctx.strokeStyle = rgba(ACCENT, ((1 - ph) * 0.8 * fade).toFixed(3)); ctx.lineWidth = dpr;
        ctx.beginPath(); ctx.arc(o[0], o[1], (3 + ph * 14) * dpr, 0, 6.283); ctx.stroke();
        var lab = nodes[A.k][2];
        if (lab && o[2] > 0.2 && life < 1.9) {
          ctx.font = font(dpr, 10); ctx.fillStyle = 'rgba(237,237,233,' + (0.85 * fade).toFixed(2) + ')';
          ctx.fillText(lab, o[0] + 9 * dpr, o[1] + 4 * dpr);
        }
      });
      // O'WOW point with leader label
      if (hp[2] > -0.1) {
        var pulse = (t % 1800) / 1800;
        ctx.strokeStyle = 'rgba(237,237,233,' + (0.6 * (1 - pulse)).toFixed(2) + ')'; ctx.lineWidth = dpr;
        ctx.beginPath(); ctx.arc(hp[0], hp[1], (4 + pulse * 14) * dpr, 0, 6.283); ctx.stroke();
        ctx.fillStyle = '#EDEDE9'; ctx.beginPath(); ctx.arc(hp[0], hp[1], 3.4 * dpr, 0, 6.283); ctx.fill();
        var lx = hp[0] - 44 * dpr, ly = hp[1] - 36 * dpr;
        ctx.strokeStyle = 'rgba(237,237,233,.45)'; ctx.beginPath(); ctx.moveTo(hp[0] - 4 * dpr, hp[1] - 4 * dpr); ctx.lineTo(lx, ly); ctx.lineTo(lx - 18 * dpr, ly); ctx.stroke();
        ctx.textAlign = 'right'; ctx.font = font(dpr, 10);
        ctx.fillStyle = 'rgba(237,237,233,.9)'; ctx.fillText("O'WOW REVIEW", lx - 24 * dpr, ly + 3 * dpr);
        ctx.fillStyle = 'rgba(237,237,233,.45)'; ctx.fillText('PALO ALTO', lx - 24 * dpr, ly + 16 * dpr);
        ctx.textAlign = 'left';
      }
    });
  }

  /* ---------- team network: one orbital plane, radial links, members join outward ---------- */
  function network(c) {
    var RINGS = [{ r: 0.34, n: 6 }, { r: 0.62, n: 10 }, { r: 0.9, n: 14 }];
    var nodes = [];
    RINGS.forEach(function (rg, ri) {
      for (var k = 0; k < rg.n; k++) nodes.push({ ri: ri, a: (k + (ri % 2 ? 0.5 : 0)) / rg.n * Math.PI * 2, parent: -1 });
    });
    // parent = nearest-angle node on the ring inside (stable, since all rings turn together)
    nodes.forEach(function (n, i) {
      if (n.ri === 0) return;
      var best = -1, bd = 9;
      nodes.forEach(function (m, j) {
        if (m.ri !== n.ri - 1) return;
        var d = Math.abs(Math.atan2(Math.sin(n.a - m.a), Math.cos(n.a - m.a)));
        if (d < bd) { bd = d; best = j; }
      });
      n.parent = best;
    });
    var order = nodes.map(function (_, i) { return i; }); // already ring by ring
    var label = document.querySelector(c.getAttribute('data-count-el') || '#none');
    var joinedAt = nodes.map(function () { return -1; }), count = 0, nextJoin = 600, cycleEnd = -1;
    makeCanvas(c, function (ctx, w, h, dpr, t) {
      ctx.clearRect(0, 0, w, h);
      var R = Math.min(w * 0.47, h * 0.68), cx = w * 0.55, cy = h * 0.4, P = 3.4, TILT = 0.92, spin = t * 0.00007;
      var ct = Math.cos(TILT), st = Math.sin(TILT);
      function pos(r, ang) {
        var x = Math.cos(ang + spin) * r, yv = Math.sin(ang + spin) * r; // on the orbital plane
        var y2 = yv * ct, z2 = yv * st, s = P / (P - z2 * 0.9);
        return [cx + x * R * s, cy + y2 * R * s, z2];
      }
      // schedule joins
      if (REDUCE) { if (count === 0) { count = 18; for (var q = 0; q < 18; q++) joinedAt[q] = -9999; } }
      else if (cycleEnd < 0 && t > nextJoin) {
        if (count < nodes.length) { joinedAt[order[count]] = t; count++; nextJoin = t + 520; if (count === nodes.length) cycleEnd = t + 3200; }
      } else if (cycleEnd > 0 && t > cycleEnd) {
        joinedAt = nodes.map(function () { return -1; }); count = 0; cycleEnd = -1; nextJoin = t + 900;
      }
      if (label) label.textContent = count;
      var fadeAll = cycleEnd > 0 ? Math.max(0, Math.min(1, (cycleEnd - t) / 700)) : 1;
      // glow
      var gl = ctx.createRadialGradient(cx, cy, 0, cx, cy, R * 0.9);
      gl.addColorStop(0, 'rgba(255,90,31,0.10)'); gl.addColorStop(1, 'rgba(255,90,31,0)');
      ctx.fillStyle = gl; ctx.fillRect(0, 0, w, h);
      // orbits
      RINGS.forEach(function (rg, ri) {
        ctx.beginPath();
        for (var s = 0; s <= 160; s++) { var p = pos(rg.r, s / 160 * Math.PI * 2); if (s) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); }
        ctx.strokeStyle = 'rgba(237,237,233,' + (0.09 + ri * 0.02) + ')'; ctx.lineWidth = dpr;
        if (ri === 2) ctx.setLineDash([2 * dpr, 6 * dpr]);
        ctx.stroke(); ctx.setLineDash([]);
      });
      var P0 = [cx, cy, 0];
      var proj = nodes.map(function (n) { return pos(RINGS[n.ri].r, n.a); });
      // links (behind nodes)
      nodes.forEach(function (n, i) {
        var tj = joinedAt[i]; if (REDUCE ? tj !== -9999 : tj < 0) return;
        var from = n.parent < 0 ? P0 : proj[n.parent], to = proj[i];
        var age = REDUCE ? 9 : (t - tj) / 1000, grow = Math.min(age / 0.45, 1);
        var ex = from[0] + (to[0] - from[0]) * grow, ey = from[1] + (to[1] - from[1]) * grow;
        var hot = Math.max(0, 1 - age / 1.6);
        var depth = 0.55 + 0.45 * (1 - (to[2] + 1) / 2);
        ctx.strokeStyle = hot > 0 ? rgba(ACCENT, (0.35 + 0.55 * hot) * fadeAll) : 'rgba(237,237,233,' + (0.26 * depth * fadeAll).toFixed(3) + ')';
        ctx.lineWidth = dpr * (hot > 0 ? 1.4 : 1);
        ctx.beginPath(); ctx.moveTo(from[0], from[1]); ctx.lineTo(ex, ey); ctx.stroke();
        if (grow < 1) { ctx.fillStyle = '#FFD2BF'; ctx.beginPath(); ctx.arc(ex, ey, 2.4 * dpr, 0, 6.283); ctx.fill(); }
      });
      // nodes, back to front
      var idx = nodes.map(function (_, i) { return i; }).sort(function (a, b) { return proj[a][2] - proj[b][2]; });
      idx.forEach(function (i) {
        var p = proj[i], tj = joinedAt[i], on = REDUCE ? i < 18 : (tj >= 0 && t - tj > 450);
        var near = (1 - p[2]) / 2, sz = (3.2 + 2.6 * (1 - near)) * dpr;
        ctx.save(); ctx.translate(p[0], p[1]); ctx.rotate(Math.PI / 4);
        if (on) {
          ctx.fillStyle = 'rgba(237,237,233,' + (0.55 + 0.45 * (1 - near)) * fadeAll + ')';
          ctx.fillRect(-sz / 2, -sz / 2, sz, sz);
        } else {
          ctx.strokeStyle = 'rgba(237,237,233,' + (0.18 + 0.12 * (1 - near)) + ')'; ctx.lineWidth = dpr;
          ctx.strokeRect(-sz / 2, -sz / 2, sz, sz);
        }
        ctx.restore();
        if (on && !REDUCE) {
          var age = (t - tj - 450) / 1000;
          if (age < 1.1) {
            ctx.strokeStyle = rgba(ACCENT, (1 - age / 1.1) * 0.8); ctx.lineWidth = dpr;
            ctx.beginPath(); ctx.arc(p[0], p[1], (4 + age * 16) * dpr, 0, 6.283); ctx.stroke();
            ctx.fillStyle = rgba(ACCENT, Math.max(0, 1 - age / 1.1));
            ctx.font = (10 * dpr) + 'px "Geist Mono", ui-monospace, monospace';
            ctx.fillText('+1', p[0] + 8 * dpr, p[1] - (8 + age * 14) * dpr);
          }
        }
      });
      // captain
      var pulse = (t % 2400) / 2400;
      ctx.strokeStyle = rgba(ACCENT, (1 - pulse) * 0.55); ctx.lineWidth = dpr;
      ctx.beginPath(); ctx.arc(cx, cy, (10 + pulse * 30) * dpr, 0, 6.283); ctx.stroke();
      ctx.fillStyle = '#111110'; ctx.beginPath(); ctx.arc(cx, cy, 11 * dpr, 0, 6.283); ctx.fill();
      ctx.fillStyle = rgba(ACCENT, 1); ctx.beginPath(); ctx.arc(cx, cy, 7.5 * dpr, 0, 6.283); ctx.fill();
      ctx.strokeStyle = rgba(ACCENT, 0.5); ctx.beginPath(); ctx.arc(cx, cy, 11 * dpr, 0, 6.283); ctx.stroke();
      ctx.font = (10 * dpr) + 'px "Geist Mono", ui-monospace, monospace'; ctx.fillStyle = 'rgba(237,237,233,.9)';
      ctx.fillText('YOU', cx + 17 * dpr, cy + 4 * dpr);
    });
  }

  /* ---------- dot-matrix horizon ---------- */
  function matrix(c) {
    makeCanvas(c, function (ctx, w, h, dpr, t) {
      ctx.clearRect(0, 0, w, h);
      var cell = 9 * dpr, cols = Math.ceil(w / cell), rows = Math.ceil(h / cell), rad = cell * 0.32;
      var sunX = 0.76, sunY = 0.5, sunR = 0.19;
      for (var x = 0; x < cols; x++) {
        var nx = x / cols;
        var ridge = 0.6 + 0.24 * (1 - nx) * (1 - nx) + 0.08 * Math.sin(nx * 5.2 + t * 0.00018) + 0.06 * Math.sin(nx * 12.7 - t * 0.0003) + 0.035 * Math.sin(nx * 29 + t * 0.0005);
        for (var y = 0; y < rows; y++) {
          var ny = y / rows, col, a;
          if (ny > ridge) {
            var depth = Math.min((ny - ridge) * 2.4, 1);
            var k = 1 - depth;
            col = [Math.round(60 + 195 * k), Math.round(30 + 60 * k * k), Math.round(18 + 13 * k)];
            a = 0.35 + 0.65 * k;
          } else {
            var dx = (nx - sunX) * (w / h), dy = ny - sunY, inSun = dx * dx + dy * dy < sunR * sunR;
            var stripe = inSun && (y % 3 !== 0 || ny < sunY - sunR * 0.4);
            if (stripe) { col = [255, Math.round(120 + 80 * (1 - (ny - (sunY - sunR)) / (sunR * 2))), 60]; a = 0.85; }
            else { col = [237, 237, 233]; a = 0.035 + 0.04 * Math.max(0, Math.sin(t * 0.0015 + x * 7.3 + y * 3.1)); }
          }
          ctx.fillStyle = 'rgba(' + col[0] + ',' + col[1] + ',' + col[2] + ',' + a.toFixed(3) + ')';
          ctx.beginPath(); ctx.arc(x * cell + cell / 2, y * cell + cell / 2, rad, 0, 6.283); ctx.fill();
        }
      }
    });
  }

  window.owowGlobe2D = globe; window.owowLand = LAND;
  function boot() {
    $$('canvas[data-globe]').forEach(globe);
    $$('canvas[data-network]').forEach(network);
    $$('canvas[data-matrix]').forEach(matrix);
  }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(boot); else boot();
})();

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
  var TAG_OTHER_PHONE = "Phone not supported yet";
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
  function payload(form, kind, extra) {
    var d = { form: kind };
    $$("input[name],select[name]", form).forEach(function (el) {
      if (el.type === "radio" && !el.checked) return;
      d[el.name] = el.value;
    });
    for (var k in extra) d[k] = extra[k];
    return d;
  }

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
      v.innerHTML = (cOk && jOk && pOk) ? '<div class="verdict ok"><svg aria-hidden="true"><use href="#i-chk"/></svg><span><b>You match all three.</b>One more step: tell us where to send your answer.</span></div>'
        : (cOk && jOk) ? ""
        : no("We are not in your " + (!cOk ? "country" : "job type") + " yet.", "Leave your details and we will message you when we are.");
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
      f(form, "title").textContent = step === 1 ? "See if you qualify" : "Where should we send your answer?";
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
      var otherPhone = OK_PHONES.indexOf(p.value) < 0;
      var data = payload(form, "contributor", { country_code: ccOf(c), phone_supported: !otherPhone, tags: otherPhone ? [TAG_OTHER_PHONE] : [] });
      window.owow.submit(f(form, "submit"), data, function () {
        f(form, "s3-std").hidden = otherPhone; f(form, "s3-other").hidden = !otherPhone;
        go(3); steps[3].focus();
      });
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
    var hrs = f(form, "hours");
    if (hrs && hrs.tagName === "SELECT") hrs.addEventListener("change", function () { mark(hrs, false); mirror(form, "captain"); });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var n = f(form, "name"), ci = f(form, "city"), w = f(form, "wa"), first = null;
      if (mark(n, !n.value.trim(), "Enter your name")) first = first || n;
      if (mark(c, !c.value, "Choose your country")) first = first || c;
      if (mark(ci, !ci.value.trim(), "Enter your city")) first = first || ci;
      if (mark(w, w.value.replace(/\D/g, "").length < 7, "Enter a WhatsApp number we can reach")) first = first || w;
      if (hrs && hrs.tagName === "SELECT" && mark(hrs, !hrs.value, "Choose your hours")) first = first || hrs;
      if (first) { first.focus(); return; }
      window.owow.submit(f(form, "submit"), payload(form, "captain", { country_code: ccOf(c), tags: [] }), function () {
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
    var btns = $$("[aria-pressed]", root), n = document.querySelector("[data-traits-n]"), bar = document.querySelector("[data-traits-bar]"),
        msg = document.querySelector("[data-traits-msg]"), cta = document.querySelector("[data-traits-cta]");
    function upd() {
      var k = btns.filter(function (b) { return b.getAttribute("aria-pressed") === "true"; }).length;
      if (n) n.textContent = k + " of " + btns.length + " sound like you";
      if (bar) bar.style.width = (k / btns.length * 100) + "%";
      if (msg) msg.textContent = k === 0 ? "Tap the qualities that sound like you." : k < 3 ? "A good start. The Captain group teaches you the rest." : "You have what it takes. Apply now.";
      if (cta) cta.classList.toggle("on", k >= 2);
      root.parentNode.classList.toggle("strong", k >= 3);
    }
    btns.forEach(function (b) { b.addEventListener("click", function () { b.setAttribute("aria-pressed", b.getAttribute("aria-pressed") === "true" ? "false" : "true"); upd(); }); });
    upd();
  });
  /* ---------- looping scene videos: play only while on screen; keep the poster for reduced motion ---------- */
  $$("video[data-loop]").forEach(function (v) {
    if (REDUCE) { v.removeAttribute("autoplay"); v.pause(); return; }
    var play = function () { var p = v.play(); if (p && p.catch) p.catch(function () {}); };
    if (!("IntersectionObserver" in window)) { v.preload = "auto"; play(); return; }
    new IntersectionObserver(function (es) {
      if (es[0].isIntersecting) { if (v.preload === "none") v.preload = "auto"; play(); } else v.pause();
    }, { rootMargin: "200px 0px" }).observe(v);
  });

  /* ---------- hand tracking boxes follow the hands in the first person loop ---------- */
  $$("[data-track]").forEach(function (fig) {
    var v = fig.querySelector("video[data-loop]"), boxes = $$(".tbox", fig);
    if (!v || !boxes.length || REDUCE || !window.fetch) return;
    fetch(fig.getAttribute("data-track")).then(function (r) { return r.json(); }).then(function (tr) {
      (function tick() {
        if (!v.paused) {
          var f = Math.floor(v.currentTime * tr.fps) % tr.frames.length, fr = tr.frames[f];
          boxes.forEach(function (b, i) {
            var q = fr[i]; if (!q) return;
            b.style.left = q[0] + "%"; b.style.top = q[1] + "%"; b.style.width = q[2] + "%"; b.style.height = q[3] + "%";
          });
        }
        requestAnimationFrame(tick);
      })();
    }).catch(function () {});
  });

  /* ---------- "See all" dialogs (countries, jobs) ---------- */
  $$("[data-expand]").forEach(function (b) {
    var panel = document.getElementById(b.getAttribute("aria-controls")), label = b.querySelector("span");
    if (!panel || !label) return;
    var more = label.textContent, less = b.getAttribute("data-less") || "Show less";
    b.addEventListener("click", function () {
      var open = b.getAttribute("aria-expanded") !== "true";
      b.setAttribute("aria-expanded", open ? "true" : "false");
      panel.hidden = !open; label.textContent = open ? less : more;
    });
  });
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
