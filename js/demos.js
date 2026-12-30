// Simulated demos. Both draw synthetic data on a canvas. Neither uses real payments, real faces or company material.
// Each demo has two layouts: wide (960 x 400) and narrow (400 x 520), so the labels stay readable on a phone.
(function () {
  var reduce = matchMedia('(prefers-reduced-motion:reduce)').matches;
  function vars() {
    var s = getComputedStyle(document.documentElement);
    function v(n) { return s.getPropertyValue(n).trim(); }
    return { ink: v('--ink'), sub: v('--sub'), acc: v('--acc'), neutral: v('--neutral'), dot: v('--dot'), tint: v('--tint2'), hair: v('--hair'), accInk: v('--acc-ink') };
  }
  function setup(root, draw, step) {
    var cv = root.querySelector('canvas'), ctx = cv.getContext('2d'), btn = root.querySelector('[data-play]');
    var dpr = Math.min(2, window.devicePixelRatio || 1), c = vars(), running = false, last = 0, raf = 0, visible = false, g = {};
    function size() {
      g.narrow = cv.clientWidth < 560; g.W = g.narrow ? 400 : 960; g.H = g.narrow ? 520 : 400;
      cv.width = g.W * dpr; cv.height = g.H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    function frame(ts) {
      var dt = Math.min(0.05, (ts - last) / 1000 || 0.016); last = ts;
      step(dt, g); draw(ctx, c, g);
      if (running && visible) raf = requestAnimationFrame(frame);
    }
    function set(on) {
      running = on; btn.textContent = on ? 'Pause' : 'Play'; btn.setAttribute('aria-pressed', String(on));
      cancelAnimationFrame(raf); if (on && visible) { last = performance.now(); raf = requestAnimationFrame(frame); }
    }
    btn.addEventListener('click', function () { set(!running); });
    document.addEventListener('themechange', function () { c = vars(); draw(ctx, c, g); });
    var rt; addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { var was = g.narrow; size(); if (was !== g.narrow || !running) draw(ctx, c, g); }, 150); });
    new IntersectionObserver(function (es) {
      visible = es[0].isIntersecting; cancelAnimationFrame(raf);
      if (visible && running) { last = performance.now(); raf = requestAnimationFrame(frame); }
    }, { threshold: 0.2 }).observe(cv);
    size();
    for (var i = 0; i < 240; i++) step(1 / 30, g);   // warm up so the first frame is not empty
    draw(ctx, c, g); set(!reduce);
  }
  function rr(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
  function font(ctx, px, w) { ctx.font = (w || 500) + ' ' + px + 'px "Instrument Sans",system-ui,sans-serif'; }

  // 1. Heart rate from a face video: a synthetic pulse wave, the beats found in it, and the rate read from them.
  var r1 = document.querySelector('[data-demo="rppg"]');
  if (r1) (function () {
    var t = 0, phase = 0, buf = [], beats = [], hrOut = r1.querySelector('[data-hr]'), ibiOut = r1.querySelector('[data-ibi]');
    var SPAN = 8, FS = 30, acc = 0, lastVal = 0;
    function shape(p) { return Math.exp(-Math.pow((p - 0.2) / 0.085, 2)) + 0.36 * Math.exp(-Math.pow((p - 0.5) / 0.12, 2)); }
    function step(dt) {
      acc += dt;
      while (acc >= 1 / FS) {                      // sample at 30 frames per second, like a webcam
        acc -= 1 / FS; t += 1 / FS;
        var hr = 72 + 5 * Math.sin(2 * Math.PI * t / 23) + 2 * Math.sin(2 * Math.PI * t / 4.1);
        var before = phase; phase += hr / 60 / FS;
        if (Math.floor(phase + 0.8) > Math.floor(before + 0.8)) beats.push(t);   // the main peak sits at phase 0.2
        lastVal = shape(phase % 1) + (Math.random() - 0.5) * 0.05;
        buf.push({ t: t, v: lastVal });
      }
      while (buf.length && buf[0].t < t - SPAN) buf.shift();
      while (beats.length && beats[0] < t - SPAN) beats.shift();
      if (beats.length > 3) {
        var n = beats.length, k = Math.max(0, n - 6), ibi = (beats[n - 1] - beats[k]) / (n - 1 - k);
        hrOut.textContent = Math.round(60 / ibi); ibiOut.textContent = Math.round(ibi * 1000);
      }
    }
    function draw(ctx, c, g) {
      var W = g.W, H = g.H, n = g.narrow;
      ctx.clearRect(0, 0, W, H);
      var fw = n ? 180 : 270, fh = n ? 170 : 300, fx = n ? (W - fw) / 2 : 28, fy = n ? 16 : 34, cx = fx + fw / 2, k = fh / 300;
      ctx.strokeStyle = c.hair; ctx.lineWidth = 1.5; rr(ctx, fx, fy, fw, fh, 20); ctx.stroke();
      ctx.save(); rr(ctx, fx, fy, fw, fh, 20); ctx.clip();
      ctx.strokeStyle = c.sub; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.ellipse(cx, fy + 132 * k, 74 * k, 96 * k, 0, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(cx - 90 * k, fy + fh); ctx.quadraticCurveTo(cx, fy + 214 * k, cx + 90 * k, fy + fh); ctx.stroke();
      ctx.restore();
      ctx.globalAlpha = 0.18 + 0.5 * Math.max(0, Math.min(1, lastVal)); ctx.fillStyle = c.acc;
      rr(ctx, cx - 50 * k, fy + 64 * k, 100 * k, 40 * k, 8); ctx.fill(); ctx.globalAlpha = 1;
      ctx.strokeStyle = c.acc; ctx.setLineDash([5, 4]); rr(ctx, cx - 50 * k, fy + 64 * k, 100 * k, 40 * k, 8); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = c.sub; font(ctx, n ? 15 : 14); ctx.textAlign = 'center';
      if (n) ctx.fillText('Skin region. Colour change is exaggerated.', W / 2, fy + fh + 26);
      else { ctx.fillText('Skin region. Colour change', cx, fy + fh + 26); ctx.fillText('is exaggerated here.', cx, fy + fh + 45); }
      var px = n ? 16 : 340, pw = W - px - (n ? 16 : 28), py = n ? 276 : 60, ph = n ? 180 : 250;
      ctx.textAlign = 'left'; ctx.fillStyle = c.sub; font(ctx, n ? 15 : 14, 600); ctx.fillText('Estimated pulse wave, last 8 seconds', px, py - 20);
      ctx.strokeStyle = c.hair; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(px, py + ph); ctx.lineTo(px + pw, py + ph); ctx.stroke();
      function X(tt) { return px + pw * (1 - (t - tt) / SPAN); } function Y(v) { return py + ph - 18 - v * (ph - 40); }
      ctx.strokeStyle = c.acc; ctx.lineWidth = 2.5; ctx.lineJoin = 'round'; ctx.beginPath();
      buf.forEach(function (s, i) { i ? ctx.lineTo(X(s.t), Y(s.v)) : ctx.moveTo(X(s.t), Y(s.v)); }); ctx.stroke();
      beats.forEach(function (b) {
        ctx.fillStyle = c.acc; ctx.beginPath(); ctx.arc(X(b), Y(1) - 2, 5, 0, Math.PI * 2); ctx.fill();
        ctx.strokeStyle = c.hair; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(X(b), Y(1) + 8); ctx.lineTo(X(b), py + ph); ctx.stroke();
      });
      ctx.fillStyle = c.sub; font(ctx, n ? 14 : 13);
      ctx.fillText(n ? 'Each dot is one beat.' : 'Each dot is one beat. The rate comes from the time between dots.', px, py + ph + 26);
      ctx.textAlign = 'right'; ctx.fillText('now', px + pw, py + ph + (n ? 26 : 48));
    }
    setup(r1, draw, step);
  })();

  // 2. Payment stream: each payment is routed by how much history its card has. Rates are the validation slice's.
  var r2 = document.querySelector('[data-demo="fraud"]');
  if (r2) (function () {
    var dots = [], spawn = 0, n = 0, cold = 0, acted = 0;
    var out = { n: r2.querySelector('[data-n]'), cold: r2.querySelector('[data-cold]'), acted: r2.querySelector('[data-acted]') };
    var P_COLD = 0.460, P_ACT = 0.0082, RATE = 26, UG = 0.31, US = 0.63;      // progress at the gate and at the scorers
    function step(dt) {
      spawn += dt * RATE;
      while (spawn >= 1) {
        spawn -= 1; n++;
        var d = { u: -0.02, j: (Math.random() - 0.5), lane: 0, cold: Math.random() < P_COLD, act: Math.random() < P_ACT, counted: false };
        if (d.cold) cold++; dots.push(d);
      }
      dots.forEach(function (d) {
        d.u += 0.24 * dt;
        if (d.u > UG) d.lane += ((d.cold ? -1 : 1) - d.lane) * Math.min(1, dt * 6);
        if (d.u > US && d.act && !d.counted) { d.counted = true; acted++; }
      });
      dots = dots.filter(function (d) { return d.u < 1.03; });
      out.n.textContent = n.toLocaleString('en'); out.cold.textContent = Math.round(100 * cold / Math.max(1, n)) + '%'; out.acted.textContent = acted.toLocaleString('en');
    }
    function box(ctx, c, x, y, w, h, title, sub, on, fs) {
      ctx.fillStyle = on ? c.acc : c.tint; rr(ctx, x - w / 2, y - h / 2, w, h, 14); ctx.fill();
      ctx.fillStyle = on ? c.accInk : c.ink; font(ctx, fs, 600); ctx.textAlign = 'center'; ctx.fillText(title, x, y - 3);
      font(ctx, fs - 2); ctx.fillText(sub, x, y + 16);
    }
    function draw(ctx, c, g) {
      var W = g.W, H = g.H, nr = g.narrow, off = nr ? 100 : 86, mid = nr ? W / 2 : 205, top = nr ? 50 : 0, len = nr ? H - 110 : W;
      function pos(d) { var a = top + d.u * len, b = mid + d.lane * off + d.j * (nr ? 52 : 46); return nr ? [b, a] : [a, b]; }
      ctx.clearRect(0, 0, W, H);
      ctx.fillStyle = c.sub; font(ctx, nr ? 15 : 14, 600); ctx.textAlign = 'left'; ctx.fillText('Incoming payments', nr ? 20 : 24, nr ? 32 : 36);
      ctx.textAlign = 'right'; ctx.fillText(nr ? 'To the decision layer ↓' : 'To the decision layer →', W - (nr ? 16 : 24), nr ? H - 60 : 36);
      dots.forEach(function (d) {
        var p = pos(d), hit = d.act && d.u > US;
        ctx.fillStyle = hit ? c.dot : (d.u > UG && d.cold ? c.acc : c.neutral);
        ctx.globalAlpha = hit ? 1 : 0.75; ctx.beginPath(); ctx.arc(p[0], p[1], hit ? 7 : 4, 0, Math.PI * 2); ctx.fill(); ctx.globalAlpha = 1;
        if (hit) { ctx.strokeStyle = c.dot; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(p[0], p[1], 12, 0, Math.PI * 2); ctx.stroke(); }
      });
      var ag = top + UG * len, as = top + US * len, fs = nr ? 15 : 15;
      if (nr) {
        box(ctx, c, mid, ag, 240, 62, 'History check', 'earlier payments on this card', false, fs);
        box(ctx, c, mid - off, as, 190, 62, 'Cold-start risk scorer', '0 to 3 earlier payments', true, fs);
        box(ctx, c, mid + off, as, 190, 62, 'Card profile deviation', '4 or more earlier', false, fs);
      } else {
        box(ctx, c, ag, mid, 230, 66, 'History check', 'earlier payments on this card', false, fs);
        box(ctx, c, as, mid - off, 220, 66, 'Cold-start risk scorer', '0 to 3 earlier payments', true, fs);
        box(ctx, c, as, mid + off, 220, 66, 'Card profile deviation', '4 or more earlier payments', false, fs);
      }
      ctx.fillStyle = c.sub; font(ctx, nr ? 14 : 13); ctx.textAlign = 'left';
      if (nr) { ctx.fillText('Large dot: stepped up or blocked.', 20, H - 34); ctx.fillText('About 8 in every 1,000 payments.', 20, H - 14); }
      else ctx.fillText('Large dot: stepped up or blocked. About 8 in every 1,000 payments on the validation slice.', 24, H - 22);
    }
    setup(r2, draw, step);
  })();
})();
