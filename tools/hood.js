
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
