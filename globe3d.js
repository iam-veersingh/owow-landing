/* O'WOW hero globe — WebGL (Three.js r160 UMD).
   - Dotted Earth from Natural Earth 110m (world-atlas), program countries lit orange
   - Drag to rotate freely (yaw + pitch) with inertia; slow auto-rotation when idle
   - Uplink arcs from program cities to O'WOW Review (Palo Alto) with on-globe labels
   - Atmosphere glow, orbit ring, faint star field
   Falls back to the 2D canvas globe (window.owowGlobe2D) when WebGL or Three.js is missing. */
(function () {
  'use strict';
  var canvas = document.querySelector('canvas[data-globe3d]');
  if (!canvas) return;
  var REDUCE = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var overlay = canvas.parentElement.querySelector('[data-globe-overlay]');

  function fallback() {
    canvas.setAttribute('data-globe', '');
    if (window.owowGlobe2D) window.owowGlobe2D(canvas);
  }
  var gl = null;
  try { gl = canvas.getContext('webgl2') || canvas.getContext('webgl'); } catch (e) {}
  if (!window.THREE || !gl) { fallback(); return; }

  var T = window.THREE, D2R = Math.PI / 180;
  var ACC = new T.Color('#FF5A1F'), INK = new T.Color('#EDEDE9');
  // ISO 3166 numeric ids for the 20 program countries
  var PROGRAM = { '032': 1, '084': 1, '068': 1, '076': 1, '152': 1, '170': 1, '188': 1, '218': 1, '222': 1, '320': 1, '340': 1, '484': 1, '558': 1, '591': 1, '600': 1, '604': 1, '710': 1, '804': 1, '858': 1, '862': 1 };
  var CITIES = JSON.parse(canvas.getAttribute('data-nodes') || '[]');
  var HUB = [37.44, -122.14];

  function vec(lat, lon, r) {
    lat *= D2R; lon *= D2R; r = r || 1;
    return new T.Vector3(Math.cos(lat) * Math.sin(lon) * r, Math.sin(lat) * r, Math.cos(lat) * Math.cos(lon) * r);
  }

  /* ---------- renderer / scene ---------- */
  var renderer = new T.WebGLRenderer({ canvas: canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.setClearColor(0x000000, 0);
  var scene = new T.Scene();
  var camera = new T.PerspectiveCamera(28, 1, 0.1, 100);
  camera.position.set(0, 0, 4.9);
  var globe = new T.Group();
  scene.add(globe);
  var rig = new T.Group(); rig.position.x = 0.12; scene.add(rig); scene.remove(globe); rig.add(globe);
  var uTime = { value: 0 }, uPR = { value: Math.min(window.devicePixelRatio || 1, 2) };

  // occluder sphere with a soft inner rim
  globe.add(new T.Mesh(new T.SphereGeometry(0.985, 96, 96), new T.ShaderMaterial({
    uniforms: {},
    vertexShader: 'varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }',
    fragmentShader: 'varying vec3 vN; varying vec3 vV; void main(){ float f = pow(1.0 - max(dot(vN, vV), 0.0), 2.6); vec3 base = vec3(0.072, 0.072, 0.068); vec3 rim = vec3(0.09, 0.06, 0.045); gl_FragColor = vec4(base + rim*f, 1.0); }'
  })));
  // atmosphere (additive, back faces)
  scene.add(new T.Mesh(new T.SphereGeometry(1.09, 96, 96), new T.ShaderMaterial({
    side: T.BackSide, transparent: true, blending: T.AdditiveBlending, depthWrite: false,
    vertexShader: 'varying vec3 vN; void main(){ vN = normalize(normalMatrix*normal); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: 'varying vec3 vN; void main(){ float i = pow(max(0.0, 0.6 - dot(vN, vec3(0.,0.,1.))), 5.0); gl_FragColor = vec4(1.0, 0.42, 0.2, 1.0) * i * 0.22; }'
  })));

  /* ---------- dotted earth ---------- */
  var points = null;
  var dotMat = new T.ShaderMaterial({
    uniforms: { uTime: uTime, uPR: uPR },
    transparent: true, depthWrite: false,
    vertexShader: [
      'attribute float aSize; attribute vec3 aColor; attribute float aKind;',
      'uniform float uTime; uniform float uPR; varying vec3 vC; varying float vFace; varying float vKind;',
      'void main(){',
      '  vec4 wp = modelMatrix*vec4(position,1.);',
      '  vFace = dot(normalize(wp.xyz), normalize(cameraPosition - wp.xyz));',
      '  float tw = aKind > 1.5 ? 0.72 + 0.28*sin(uTime*1.6 + position.x*47.0 + position.y*31.0) : 1.0;',
      '  vC = aColor*tw; vKind = aKind;',
      '  vec4 mv = viewMatrix*wp; gl_Position = projectionMatrix*mv;',
      '  gl_PointSize = aSize*uPR*(6.2/-mv.z);',
      '}'].join('\n'),
    fragmentShader: [
      'varying vec3 vC; varying float vFace; varying float vKind;',
      'void main(){',
      '  float d = length(gl_PointCoord - 0.5); if (d > 0.5) discard;',
      '  float a = smoothstep(0.5, 0.28, d) * smoothstep(-0.05, 0.45, vFace);',
      '  if (vKind < 0.5) a *= 0.35;',
      '  gl_FragColor = vec4(vC, a);',
      '}'].join('\n')
  });

  function buildDots(sample) {
    var N = 42000, g = Math.PI * (3 - Math.sqrt(5));
    var pos = [], col = [], size = [], kind = [];
    for (var i = 0; i < N; i++) {
      var y = 1 - (i / (N - 1)) * 2, r = Math.sqrt(1 - y * y), p = i * g;
      var x = Math.cos(p) * r, z = Math.sin(p) * r;
      var lat = Math.asin(y) / D2R, lon = Math.atan2(x, z) / D2R;
      var k = sample(lon, lat); // 0 ocean, 1 land, 2 program country
      if (k === 0 && (Math.sin(i * 12.9898) * 43758.5453 % 1 + 1) % 1 > 0.07) continue;
      pos.push(x, y, z);
      var c = k === 2 ? ACC.clone().multiplyScalar(0.72 + 0.28 * ((i * 7919) % 97) / 97) : INK;
      col.push(c.r, c.g, c.b);
      size.push(k === 2 ? 2.7 : k === 1 ? 2.3 : 1.5);
      kind.push(k);
    }
    var geo = new T.BufferGeometry();
    geo.setAttribute('position', new T.Float32BufferAttribute(pos, 3));
    geo.setAttribute('aColor', new T.Float32BufferAttribute(col, 3));
    geo.setAttribute('aSize', new T.Float32BufferAttribute(size, 1));
    geo.setAttribute('aKind', new T.Float32BufferAttribute(kind, 1));
    if (points) { globe.children.splice(globe.children.indexOf(points), 1); points.geometry.dispose(); }
    points = new T.Points(geo, dotMat);
    globe.add(points);
  }

  // equirectangular land mask: R = land, G = program country
  var MW = 2048, MH = 1024;
  function maskFromRings(rings) {
    var cv = document.createElement('canvas'); cv.width = MW; cv.height = MH;
    var cx = cv.getContext('2d');
    rings.forEach(function (rg) {
      cx.fillStyle = rg.program ? 'rgb(255,255,0)' : 'rgb(255,0,0)';
      // unwrap longitudes so rings crossing the antimeridian stay continuous, then draw at three offsets
      var pts = [], prev = null;
      rg.ring.forEach(function (p) {
        var lon = p[0];
        if (prev !== null) { while (lon - prev > 180) lon -= 360; while (lon - prev < -180) lon += 360; }
        pts.push([lon, p[1]]); prev = lon;
      });
      [-360, 0, 360].forEach(function (off) {
        cx.beginPath();
        pts.forEach(function (p, i) {
          var X = (p[0] + off + 180) / 360 * MW, Y = (90 - p[1]) / 180 * MH;
          if (i) cx.lineTo(X, Y); else cx.moveTo(X, Y);
        });
        cx.closePath(); cx.fill();
      });
    });
    var data = cx.getImageData(0, 0, MW, MH).data;
    return function (lon, lat) {
      var X = Math.min(MW - 1, Math.max(0, Math.floor((lon + 180) / 360 * MW)));
      var Y = Math.min(MH - 1, Math.max(0, Math.floor((90 - lat) / 180 * MH)));
      var o = (Y * MW + X) * 4;
      if (data[o + 1] > 128) return 2;
      if (data[o] > 128) return 1;
      return 0;
    };
  }
  function crudeRings() {
    return (window.owowLand || []).map(function (r) { return { ring: r, program: false }; });
  }

  /* ---------- markers, hub, arcs ---------- */
  var cityGeo = new T.SphereGeometry(0.009, 12, 12), cityMat = new T.MeshBasicMaterial({ color: 0xffd2bf });
  CITIES.forEach(function (c) { var m = new T.Mesh(cityGeo, cityMat); m.position.copy(vec(c[0], c[1], 1.004)); globe.add(m); });
  var hubV = vec(HUB[0], HUB[1], 1.004);
  var hub = new T.Mesh(new T.SphereGeometry(0.018, 16, 16), new T.MeshBasicMaterial({ color: 0xffffff }));
  hub.position.copy(hubV); globe.add(hub);
  var ringGeo = new T.RingGeometry(0.03, 0.036, 48);
  var hubRing = new T.Mesh(ringGeo, new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, side: T.DoubleSide, depthWrite: false }));
  hubRing.position.copy(hubV.clone().multiplyScalar(1.002));
  hubRing.quaternion.setFromUnitVectors(new T.Vector3(0, 0, 1), hubV.clone().normalize());
  globe.add(hubRing);

  function arcPoints(a, b, n) {
    var va = a.clone().normalize(), vb = b.clone().normalize(), ang = va.angleTo(vb), out = [];
    var lift = 0.12 + ang * 0.28;
    for (var i = 0; i <= n; i++) {
      var t = i / n, s = Math.sin(ang) || 1;
      var p = va.clone().multiplyScalar(Math.sin((1 - t) * ang) / s).add(vb.clone().multiplyScalar(Math.sin(t * ang) / s));
      out.push(p.multiplyScalar(1.005 + lift * Math.sin(Math.PI * t)));
    }
    return out;
  }
  var arcs = [], SEG = 96;
  var headGeo = new T.SphereGeometry(0.011, 12, 12);
  function spawnArc(idx) {
    var c = CITIES[idx], from = vec(c[0], c[1], 1);
    var pts = arcPoints(from, hubV, SEG);
    var geo = new T.BufferGeometry().setFromPoints(pts);
    var base = new T.Line(geo, new T.LineBasicMaterial({ color: ACC, transparent: true, opacity: 0.0, depthWrite: false }));
    var cometGeo = new T.BufferGeometry().setFromPoints(pts);
    var comet = new T.Line(cometGeo, new T.LineBasicMaterial({ color: 0xffb08f, transparent: true, opacity: 1, blending: T.AdditiveBlending, depthWrite: false }));
    var head = new T.Mesh(headGeo, new T.MeshBasicMaterial({ color: 0xffe3d6, transparent: true }));
    var ring = new T.Mesh(ringGeo, new T.MeshBasicMaterial({ color: ACC, transparent: true, side: T.DoubleSide, depthWrite: false }));
    ring.position.copy(from.clone().multiplyScalar(1.003));
    ring.quaternion.setFromUnitVectors(new T.Vector3(0, 0, 1), from.clone().normalize());
    [base, comet, head, ring].forEach(function (o) { globe.add(o); });
    var label = null;
    if (overlay) {
      label = document.createElement('div');
      label.className = 'g-evt';
      label.innerHTML = '<b>' + c[2] + '</b><span>Clip uploading</span>';
      overlay.appendChild(label);
    }
    arcs.push({ idx: idx, t0: uTime.value, pts: pts, base: base, comet: comet, head: head, ring: ring, label: label, from: from, stage: 0 });
  }
  function disposeArc(A) {
    [A.base, A.comet, A.head, A.ring].forEach(function (o) {
      var k = globe.children.indexOf(o); if (k > -1) globe.children.splice(k, 1);
      if (o.geometry !== headGeo && o.geometry !== ringGeo) o.geometry.dispose();
      o.material.dispose();
    });
    if (A.label && A.label.parentNode) A.label.parentNode.removeChild(A.label);
  }

  /* ---------- orbit ring + stars (scene space, gives depth while rotating) ---------- */
  var orbitPts = [];
  for (var i = 0; i <= 256; i++) { var a = i / 256 * Math.PI * 2; orbitPts.push(new T.Vector3(Math.cos(a) * 1.42, 0, Math.sin(a) * 1.42)); }
  var orbit = new T.Line(new T.BufferGeometry().setFromPoints(orbitPts), new T.LineDashedMaterial({ color: 0xededE9, transparent: true, opacity: 0.16, dashSize: 0.02, gapSize: 0.035 }));
  orbit.computeLineDistances();
  var orbitG = new T.Group(); orbitG.add(orbit); orbitG.rotation.set(1.18, 0.2, -0.32); scene.add(orbitG);
  var sat = new T.Mesh(new T.SphereGeometry(0.016, 12, 12), new T.MeshBasicMaterial({ color: ACC }));
  orbitG.add(sat);
  var starPos = [];
  for (var s = 0; s < 700; s++) { var v = new T.Vector3().randomDirection().multiplyScalar(7 + Math.random() * 6); if (v.z > 2) v.z = -v.z; starPos.push(v.x, v.y, v.z); }
  var stars = new T.Points(new T.BufferGeometry().setAttribute('position', new T.Float32BufferAttribute(starPos, 3)), new T.PointsMaterial({ color: 0xededE9, size: 0.03, transparent: true, opacity: 0.35, depthWrite: false }));
  scene.add(stars);

  /* ---------- rotation: drag with inertia, idle auto-rotate ---------- */
  var yaw = 62 * D2R, pitch = -12 * D2R, vYaw = 0, vPitch = 0, dragging = false, lastX = 0, lastY = 0, lastMove = 0, idleSpin = REDUCE ? 0 : 0.0016;
  canvas.style.touchAction = 'pan-y';
  canvas.addEventListener('pointerdown', function (e) {
    dragging = true; lastX = e.clientX; lastY = e.clientY; vYaw = vPitch = 0;
    canvas.setPointerCapture(e.pointerId); canvas.classList.add('grabbing');
  });
  canvas.addEventListener('pointermove', function (e) {
    if (!dragging) return;
    var dx = e.clientX - lastX, dy = e.clientY - lastY; lastX = e.clientX; lastY = e.clientY;
    vYaw = dx * 0.0062; vPitch = dy * 0.0062; yaw += vYaw; pitch += vPitch;
    lastMove = performance.now();
  });
  function endDrag(e) { if (!dragging) return; dragging = false; canvas.classList.remove('grabbing'); try { canvas.releasePointerCapture(e.pointerId); } catch (x) {} }
  canvas.addEventListener('pointerup', endDrag); canvas.addEventListener('pointercancel', endDrag);

  /* ---------- sizing / visibility ---------- */
  function resize() {
    var r = canvas.getBoundingClientRect();
    renderer.setPixelRatio(uPR.value);
    renderer.setSize(Math.max(1, r.width), Math.max(1, r.height), false);
    camera.aspect = r.width / Math.max(1, r.height);
    camera.position.z = camera.aspect < 0.9 ? 6.6 : 6.2;
    camera.updateProjectionMatrix();
  }
  resize();
  if ('ResizeObserver' in window) new ResizeObserver(resize).observe(canvas);
  var onScreen = true;
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { onScreen = es[0].isIntersecting; }).observe(canvas);

  /* ---------- loop ---------- */
  var hubLabel = overlay && overlay.querySelector('[data-hub-label]');
  var tmp = new T.Vector3(), camDir = new T.Vector3();
  var nextSpawn = 0.6, order = CITIES.map(function (_, i) { return i; }), oi = 0;
  order.sort(function () { return Math.random() - 0.5; });
  function place(el, worldV, minFace) {
    tmp.copy(worldV);
    camDir.copy(camera.position).sub(tmp).normalize();
    var face = tmp.clone().normalize().dot(camDir);
    tmp.project(camera);
    var r = canvas.getBoundingClientRect(), pr = canvas.parentElement.getBoundingClientRect();
    var x = (tmp.x * 0.5 + 0.5) * r.width + (r.left - pr.left), y = (-tmp.y * 0.5 + 0.5) * r.height + (r.top - pr.top);
    el.style.transform = 'translate(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px)';
    el.style.opacity = face > minFace ? '' : '0';
    return face;
  }
  var clock = new T.Clock(), last = 0;
  function frame() {
    requestAnimationFrame(frame);
    if (!onScreen) return;
    var dt = Math.min(clock.getDelta(), 0.05), t = (uTime.value += dt);
    if (!dragging) {
      vYaw *= 0.94; vPitch *= 0.9;
      yaw += vYaw + (performance.now() - lastMove > 1800 ? idleSpin : 0);
      pitch += vPitch;
      pitch += (-12 * D2R - pitch) * 0.004; // ease back toward a pleasant tilt
    }
    pitch = Math.max(-1.1, Math.min(1.1, pitch));
    globe.rotation.set(pitch, yaw, 0);
    stars.rotation.y = yaw * 0.08; stars.rotation.x = pitch * 0.08;
    var sa = t * 0.35; sat.position.set(Math.cos(sa) * 1.42, 0, Math.sin(sa) * 1.42);
    // hub pulse
    var hp = (t % 1.8) / 1.8; hubRing.scale.setScalar(1 + hp * 2.2); hubRing.material.opacity = 0.7 * (1 - hp);
    // arcs
    if (!REDUCE && t > nextSpawn && arcs.length < 3) {
      for (var tries = 0; tries < order.length; tries++) {
        var k = order[oi++ % order.length];
        var w = globe.localToWorld(vec(CITIES[k][0], CITIES[k][1], 1));
        camDir.copy(camera.position).sub(w).normalize();
        if (w.clone().normalize().dot(camDir) > 0.25) { spawnArc(k); break; }
      }
      nextSpawn = t + 1.5;
    }
    arcs = arcs.filter(function (A) {
      var life = t - A.t0, TRAVEL = 1.6, HOLD = 1.4, FADE = 0.7;
      var g = Math.min(life / TRAVEL, 1), ease = 1 - Math.pow(1 - g, 3);
      var end = Math.max(2, Math.floor(ease * SEG)), start = Math.max(0, end - 26);
      A.comet.geometry.setDrawRange(start, end - start + 1);
      A.base.geometry.setDrawRange(0, end + 1);
      var fade = life > TRAVEL + HOLD ? Math.max(0, 1 - (life - TRAVEL - HOLD) / FADE) : 1;
      A.base.material.opacity = 0.35 * fade;
      A.comet.material.opacity = (g < 1 ? 1 : Math.max(0, 1 - (life - TRAVEL) / 0.5)) * fade;
      A.head.position.copy(A.pts[end]); A.head.material.opacity = g < 1 ? 1 : 0;
      var rp = Math.min(life / 1.2, 1); A.ring.scale.setScalar(1 + rp * 3); A.ring.material.opacity = (1 - rp) * 0.9;
      if (A.label) {
        if (A.stage === 0 && g >= 1) { A.stage = 1; A.label.classList.add('ok'); A.label.querySelector('span').textContent = 'Approved · paid in USD'; }
        place(A.label, globe.localToWorld(A.from.clone().multiplyScalar(1.01)), 0.2);
        A.label.style.opacity = A.label.style.opacity === '0' ? '0' : String(fade);
      }
      if (life > TRAVEL + HOLD + FADE) { disposeArc(A); return false; }
      return true;
    });
    if (hubLabel) place(hubLabel, globe.localToWorld(hubV.clone()), 0.05);
    renderer.render(scene, camera);
  }

  // first paint immediately with the coarse coastline, then upgrade to Natural Earth borders
  buildDots(maskFromRings(crudeRings()));
  frame();
  if (REDUCE) [0, 2, 5].forEach(spawnArc);
  if (window.topojson && window.fetch) {
    var ctl = 'AbortController' in window ? new AbortController() : null;
    var to = setTimeout(function () { if (ctl) ctl.abort(); }, 6000);
    fetch('https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/countries-110m.json', ctl ? { signal: ctl.signal } : {})
      .then(function (r) { return r.json(); })
      .then(function (topo) {
        clearTimeout(to);
        var fc = window.topojson.feature(topo, topo.objects.countries), rings = [];
        fc.features.forEach(function (f) {
          var prog = !!PROGRAM[String(f.id).padStart(3, '0')], gm = f.geometry; if (!gm) return;
          var polys = gm.type === 'Polygon' ? [gm.coordinates] : gm.type === 'MultiPolygon' ? gm.coordinates : [];
          polys.forEach(function (poly) { poly.slice(0, 1).forEach(function (ring) { rings.push({ ring: ring, program: prog }); }); });
        });
        buildDots(maskFromRings(rings));
        canvas.parentElement.classList.add('globe-ready');
      })
      .catch(function () { /* keep the coarse coastline */ });
  }
})();
