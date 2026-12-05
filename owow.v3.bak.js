/* Shared behaviour for O'WOW landing pages:
   guided stepper, sticky mobile CTA, copy buttons, invite-code prefill, submit feedback. */
(function () {
  // Guided stepper: role="tab" buttons switch panels; arrow keys move between steps.
  document.querySelectorAll('[data-stepper]').forEach(function (root) {
    var tabs = [].slice.call(root.querySelectorAll('[role="tab"]'));
    function select(t, focus) {
      tabs.forEach(function (b) {
        var on = b === t;
        b.setAttribute('aria-selected', on ? 'true' : 'false');
        b.tabIndex = on ? 0 : -1;
        var p = document.getElementById(b.getAttribute('aria-controls'));
        if (p) p.hidden = !on;
      });
      if (focus) t.focus();
    }
    tabs.forEach(function (b, i) {
      b.tabIndex = i === 0 ? 0 : -1;
      b.addEventListener('click', function () { select(b); });
      b.addEventListener('keydown', function (e) {
        var d = (e.key === 'ArrowDown' || e.key === 'ArrowRight') ? 1 : (e.key === 'ArrowUp' || e.key === 'ArrowLeft') ? -1 : 0;
        if (d) { e.preventDefault(); select(tabs[(i + d + tabs.length) % tabs.length], true); }
      });
    });
    root.querySelectorAll('[data-next]').forEach(function (n) {
      n.addEventListener('click', function () {
        var i = tabs.findIndex(function (t) { return t.getAttribute('aria-selected') === 'true'; });
        select(tabs[Math.min(i + 1, tabs.length - 1)], true);
      });
    });
  });

  // Sticky mobile CTA: shows once the hero CTA scrolls away, hides while the form is on screen.
  var bar = document.querySelector('.mcta');
  var heroCta = document.querySelector('[data-hero-cta]');
  var form = document.getElementById('apply');
  if (bar && heroCta && 'IntersectionObserver' in window) {
    var heroOut = false, formIn = false;
    var sync = function () { bar.classList.toggle('show', heroOut && !formIn); };
    new IntersectionObserver(function (es) { heroOut = !es[0].isIntersecting && es[0].boundingClientRect.top < 0; sync(); }).observe(heroCta);
    if (form) new IntersectionObserver(function (es) { formIn = es[0].isIntersecting; sync(); }, { threshold: 0.1 }).observe(form);
  }

  // Copy buttons: data-copy="<id of element with the text>"
  function selectNode(el) {
    if (!el) return;
    var r = document.createRange(); r.selectNodeContents(el);
    var s = window.getSelection(); s.removeAllRanges(); s.addRange(r);
  }
  document.querySelectorAll('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () {
      var src = document.getElementById(b.getAttribute('data-copy'));
      var text = src ? src.textContent.trim() : '';
      var label = b.querySelector('[data-label]') || b;
      var orig = label.textContent;
      var done = function (msg) { label.textContent = msg; setTimeout(function () { label.textContent = orig; }, 1800); };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () { done('Copied'); }, function () { selectNode(src); done('Selected, now copy'); });
      } else { selectNode(src); done('Selected, now copy'); }
    });
  });

  // Captain invite code from ?ref= or ?captain= fills [data-ref] and reveals its field.
  try {
    var q = new URLSearchParams(location.search);
    var ref = q.get('ref') || q.get('captain');
    if (ref) document.querySelectorAll('[data-ref]').forEach(function (i) {
      i.value = ref;
      var wrap = i.closest('[data-ref-wrap]'); if (wrap) wrap.hidden = false;
      var t = document.querySelector('[data-ref-toggle]'); if (t) t.hidden = true;
    });
  } catch (e) {}

  // Field validation helpers shared by both forms.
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
    // Show a loading state on the submit button, then run done().
    // TODO(launch): replace the timeout with the real POST and call done() on success.
    submit: function (btn, done) {
      var html = btn.innerHTML;
      btn.setAttribute('aria-busy', 'true');
      btn.innerHTML = '<span class="spin" aria-hidden="true"></span>Sending';
      setTimeout(function () { btn.removeAttribute('aria-busy'); btn.innerHTML = html; done(); }, 700);
    }
  };
})();

/* v3 motion: scroll reveals, count-ups, card spotlight, tape duplication */
(function () {
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var io = 'IntersectionObserver' in window;

  // Duplicate tape content so the marquee loops seamlessly.
  document.querySelectorAll('.tape-track').forEach(function (t) {
    var ul = t.querySelector('ul'); if (!ul) return;
    var copy = ul.cloneNode(true); copy.setAttribute('aria-hidden', 'true'); t.appendChild(copy);
  });

  // Count-up numbers: <b data-count="20" data-suffix="+">20+</b>. Text is final at rest.
  function countUp(el) {
    var end = parseFloat(el.getAttribute('data-count')), dec = (el.getAttribute('data-count').split('.')[1] || '').length;
    var pre = el.getAttribute('data-prefix') || '', suf = el.getAttribute('data-suffix') || '';
    var t0 = null, dur = 1400;
    function step(ts) {
      if (!t0) t0 = ts;
      var k = Math.min((ts - t0) / dur, 1), e = 1 - Math.pow(1 - k, 3);
      el.textContent = pre + (end * e).toFixed(dec) + suf;
      if (k < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  if (!reduce && io) {
    document.documentElement.classList.add('motion');
    var obs = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        e.target.classList.add('in');
        e.target.querySelectorAll('[data-count]').forEach(countUp);
        if (e.target.hasAttribute('data-count')) countUp(e.target);
        obs.unobserve(e.target);
      });
    }, { threshold: 0.15, rootMargin: '0px 0px -40px 0px' });
    document.querySelectorAll('[data-reveal],[data-reveal-stagger],.tl,.stats').forEach(function (el) { obs.observe(el); });
  }

  // Pointer spotlight on cards.
  document.querySelectorAll('.card').forEach(function (c) {
    c.classList.add('spot');
    c.addEventListener('pointermove', function (e) {
      var r = c.getBoundingClientRect();
      c.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      c.style.setProperty('--my', (e.clientY - r.top) + 'px');
    });
  });
})();
