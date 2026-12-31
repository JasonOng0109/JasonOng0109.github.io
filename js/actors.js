// Pixel Jason. He runs to the control you point at and acts there. Decoration only:
// hidden from assistive technology, no travel when the visitor asks for reduced motion.
// He never stands on top of text or pictures: he looks for free room on top of the control,
// then beside it, and if there is little room he only peeks over its top edge.
(function () {
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var canHover = matchMedia('(hover: hover)').matches;
  var S = 80, FEET = 76, MID = 41, SPEED = 300;   // sprite box, feet line, body centre (px); run speed (px per second)
  var TALL = { jump: 76, cheer: 76, pulse: 72, think: 70, sleep: 70, mail: 70 };   // actions that need more head room
  var SOLID = 'img,picture,svg,canvas,video,a,button,input,figure,.glass,.card,.btn,.chip';
  var root = document.documentElement;
  var layer = document.createElement('div');
  layer.className = 'px-layer';
  layer.setAttribute('aria-hidden', 'true');
  document.body.appendChild(layer);

  var css = document.querySelector('link[href*="sprites/sprites.css"]');
  if (css && !reduce) ['run', 'run-dark'].forEach(function (n) { new Image().src = css.href.replace('sprites.css', n + '.png'); });

  function action(a) { return a === 'theme' ? (root.dataset.theme === 'dark' ? 'hang-sleep' : 'hang-shades') : a; }

  function ownText(e) {
    for (var n = e.firstChild; n; n = n.nextSibling) if (n.nodeType === 3 && n.nodeValue.trim()) return true;
    return false;
  }
  // True when the box (viewport coordinates) is off screen or touches text, a picture or another control.
  function taken(b, el) {
    if (b.t < 0 || b.l < 0 || b.r > root.clientWidth) return true;
    var seen = [];
    for (var i = 0; i < 3; i++) for (var j = 0; j < 4; j++) {
      var stack = document.elementsFromPoint(b.l + (b.r - b.l) * (i + 0.5) / 3, b.t + (b.b - b.t) * (j + 0.5) / 4);
      for (var k = 0; k < stack.length; k++) {
        var e = stack[k];
        if (e === el || e === root || e === document.body || el.contains(e) || seen.indexOf(e) >= 0) continue;
        seen.push(e);
        if (!e.contains(el) && e.matches(SOLID)) return true;
        if (!ownText(e)) continue;
        var range = document.createRange();
        range.selectNodeContents(e);
        var rects = range.getClientRects();
        for (var q = 0; q < rects.length; q++) {
          var t = rects[q];
          if (t.right > b.l && t.left < b.r && t.bottom > b.t && t.top < b.b) return true;
        }
      }
    }
    return false;
  }
  function box(cx, ground, h) { return { l: cx - 20, r: cx + 20, t: ground - h, b: ground - 3 }; }
  // How far he can run in (px) before he would cross something.
  function freeRun(cx, ground, h, dir, el, max) {
    var d = 0;
    while (d + 40 <= max) {
      var c = cx - dir * (d + 40);
      if (taken(box(c, ground, 50), el)) break;
      d += 40;
    }
    return d;
  }

  function plan(el, inside) {
    var r = el.getBoundingClientRect(), from = el.dataset.actorFrom || 'left', a = el.dataset.actor;
    if (!el.matches('.btn,.glass,.card,.chip,button,[data-actor-box]')) {   // a plain link can be wider than its words: use the words
      var rg = document.createRange();
      rg.selectNodeContents(el);
      var t = rg.getBoundingClientRect();
      if (t.width > 0) r = t;
    }
    if (from === 'under') {
      var bar = (el.closest('.nav') || el).getBoundingClientRect();
      return { mode: 'under', x: r.left + r.width / 2 - MID, y: bar.bottom - 6 };
    }
    var want = (el.dataset.actorAt || '').split(/\s+/).filter(Boolean);
    var xpos = want.filter(function (w) { return w === 'left' || w === 'center' || w === 'right'; })[0] || (from === 'right' ? 'right' : 'left');
    var inset = el.dataset.actorStage === 'self' ? 54 : 26;   // keep clear of a card's round corner
    var topX = xpos === 'right' ? r.right - inset : xpos === 'center' ? r.left + r.width / 2 : r.left + inset;
    if (inside) return { mode: 'top', inside: true, x: topX - MID - r.left, y: -FEET, dx: -Math.min(140, Math.max(r.left + topX - r.left - 30, 0)), face: 1 };
    var h = TALL[a] || 56, platform = el.dataset.actorStage === 'self';
    var order = want.filter(function (w) { return w === 'before' || w === 'after'; }).concat(platform ? ['top', 'peek'] : ['top', 'after', 'before', 'peek']);
    for (var i = 0; i < order.length; i++) {
      var m = order[i], cx, ground, dir;
      if (m === 'top') { cx = topX; ground = r.top; dir = from === 'right' ? -1 : 1; }
      else if (m === 'after') { cx = r.right + 30; ground = r.bottom + 2; dir = -1; }
      else if (m === 'before') { cx = r.left - 30; ground = r.bottom + 2; dir = 1; }
      else {
        var rise = 0;
        for (var p = 8; p <= 58; p += 2) { if (taken({ l: topX - 20, r: topX + 20, t: r.top - p, b: r.top - 2 }, el)) break; rise = p; }
        if (rise < 20) continue;   // under 20 px his eyes would not show
        return { mode: 'peek', x: topX - MID + scrollX, y: r.top - rise + 2 + scrollY, rise: rise - 2 };
      }
      if (taken(box(cx, ground, h), el)) continue;
      var run = freeRun(cx, ground, h, dir, el, platform ? Math.min(r.width - 60, 380) : 260);
      return { mode: m === 'top' ? 'top' : 'beside', x: cx - MID + scrollX, y: ground - FEET + scrollY, dx: -dir * run, face: dir };
    }
    return null;
  }

  function make(el, inside) {
    var g = plan(el, inside);
    if (!g) return null;
    var wrap = document.createElement('span'), spr = document.createElement('i');
    wrap.className = 'px-actor';
    spr.className = 'px';
    wrap.setAttribute('aria-hidden', 'true');
    wrap.appendChild(spr);
    var c = { el: el, box: wrap, spr: spr, a: el.dataset.actor, g: g };
    if (g.mode === 'under') { wrap.classList.add('under'); document.body.appendChild(wrap); }
    else {
      if (g.mode === 'peek') { wrap.classList.add('peek'); wrap.style.height = g.rise + 'px'; wrap.style.setProperty('--rise', g.rise + 'px'); }
      (inside ? el : layer).appendChild(wrap);
    }
    wrap.style.left = g.x + 'px';
    wrap.style.top = g.y + 'px';
    return c;
  }

  function still(c) { return c.g.mode === 'under' || c.g.mode === 'peek' || reduce || Math.abs(c.g.dx) < 40; }
  function act(c) {
    c.spr.dataset.a = c.g.mode === 'peek' ? 'peek' : action(c.a);
    c.spr.classList.toggle('flip', c.el.dataset.actorFace === 'left');
    if (c.a === 'jump' && c.g.mode === 'top' && !c.g.inside) c.el.classList.add('px-bounce');
  }
  function enter(c) {
    if (still(c)) { act(c); c.box.getBoundingClientRect(); requestAnimationFrame(function () { c.box.classList.add('on'); }); return; }
    var ms = Math.abs(c.g.dx) / SPEED * 1000;
    c.spr.dataset.a = 'run';
    c.spr.classList.toggle('flip', c.g.face < 0);
    c.box.style.transform = 'translateX(' + c.g.dx + 'px)';
    c.box.getBoundingClientRect();
    c.box.style.transition = 'transform ' + ms + 'ms linear, opacity .18s';
    c.box.classList.add('on');
    c.box.style.transform = 'none';
    c.t = setTimeout(function () { act(c); }, ms);
  }
  function exit(c) {
    clearTimeout(c.t);
    c.el.classList.remove('px-bounce');
    if (still(c)) { c.box.classList.remove('on'); setTimeout(function () { c.box.remove(); }, 320); return; }
    var back = c.g.dx * 0.6, ms = Math.abs(back) / SPEED * 1000;   // he runs back the way he came
    c.spr.dataset.a = 'run';
    c.spr.classList.toggle('flip', c.g.face > 0);
    c.box.style.transition = 'transform ' + ms + 'ms linear, opacity .2s ' + Math.max(ms - 200, 0) + 'ms';
    c.box.style.transform = 'translateX(' + back + 'px)';
    c.box.classList.remove('on');
    setTimeout(function () { c.box.remove(); }, ms + 80);
  }

  // One visitor-driven actor at a time.
  var cur = null;
  function show(el) { if (cur && cur.el === el) return; hide(); cur = make(el, false); if (cur) enter(cur); }
  function hide() { if (cur) { exit(cur); cur = null; } }
  document.querySelectorAll('[data-actor]:not([data-actor-auto])').forEach(function (el) {
    if (canHover) {
      el.addEventListener('mouseenter', function () { show(el); });
      el.addEventListener('mouseleave', function () { if (cur && cur.el === el) hide(); });
    }
    el.addEventListener('focus', function () { if (el.matches(':focus-visible')) show(el); });
    el.addEventListener('blur', function () { if (cur && cur.el === el) hide(); });
  });
  addEventListener('scroll', function () { if (cur && cur.g.mode === 'under') hide(); }, { passive: true });
  addEventListener('resize', hide);
  document.addEventListener('themechange', function () { if (cur && cur.a === 'theme') act(cur); });

  // Actors that arrive by themselves when their host scrolls into view, and stay.
  var autos = document.querySelectorAll('[data-actor-auto]');
  if (autos.length && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        io.unobserve(e.target);
        setTimeout(function () { enter(make(e.target, true)); }, +e.target.dataset.actorDelay || 0);
      });
    });
    autos.forEach(function (el) { io.observe(el); });
  }

  // Achievement boxes: the still Jason in a box cheers while the pointer or the keyboard focus is on that box.
  document.querySelectorAll('.win').forEach(function (w) {
    var spr = w.querySelector('.px');
    if (!spr) return;
    var still = spr.dataset.a;
    function on() { spr.dataset.a = 'cheer'; }
    function off() { spr.dataset.a = still; }
    w.addEventListener('mouseenter', on); w.addEventListener('mouseleave', off);
    w.addEventListener('focus', on); w.addEventListener('blur', off);
  });

  // Ask my students: a question button plays its answers one by one, like a chat.
  document.querySelectorAll('.chat').forEach(function (chat) {
    var log = chat.querySelector('.chat-log'), turns = [].slice.call(log.querySelectorAll('.turn')), asks = [].slice.call(chat.querySelectorAll('.ask'));
    if (!turns.length) return;
    if (reduce || !('IntersectionObserver' in window)) {   // everything stays on the page; a button only scrolls to its answers
      asks.forEach(function (b) { b.addEventListener('click', function () { log.scrollTop = turns[+b.dataset.ask].offsetTop - log.offsetTop - 8; }); });
      return;
    }
    var dots = document.createElement('p'), busy = false;
    dots.className = 'typing';
    dots.setAttribute('aria-hidden', 'true');
    dots.innerHTML = '<i></i><i></i><i></i>';
    chat.classList.add('live');
    function play(k) {
      if (busy) return;
      busy = true;
      var turn = turns[k], msgs = [].slice.call(turn.querySelectorAll('.msg')), i = 1;
      msgs.forEach(function (m) { m.classList.remove('shown'); });
      log.appendChild(turn);            // the newest question goes to the bottom
      log.appendChild(dots);
      turn.classList.add('shown');
      asks[k].classList.add('used');
      msgs[0].classList.add('shown');
      (function step() {
        if (i >= msgs.length) { chat.classList.remove('busy'); busy = false; return; }
        chat.classList.add('busy');
        log.scrollTop = log.scrollHeight;
        setTimeout(function () {
          chat.classList.remove('busy');
          msgs[i].classList.add('shown');
          i += 1;
          log.scrollTop = log.scrollHeight;
          setTimeout(step, 1000);
        }, 850);
      })();
    }
    asks.forEach(function (b) { b.addEventListener('click', function () { play(+b.dataset.ask); }); });
    var seen = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { seen.disconnect(); play(0); } }, { threshold: 0.35 });
    seen.observe(chat);
  });

  // Photo album: arrows and small pictures move the stage; pixel Jason says the caption.
  document.querySelectorAll('.album').forEach(function (al) {
    var track = al.querySelector('.album-track'), cap = al.querySelector('.album-cap'), n = track.children.length;
    var thumbs = [].slice.call(al.querySelectorAll('[data-shot]'));
    function at() { return Math.max(0, Math.min(n - 1, Math.round(track.scrollLeft / track.clientWidth))); }
    function go(k) { track.scrollTo({ left: ((k + n) % n) * track.clientWidth, behavior: reduce ? 'auto' : 'smooth' }); }
    function label() {
      var k = at();
      cap.textContent = track.children[k].dataset.caption || 'Photo ' + (k + 1) + ' of ' + n;
      thumbs.forEach(function (b, i) { if (i === k) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
    }
    al.querySelectorAll('[data-album]').forEach(function (b) { b.addEventListener('click', function () { go(at() + +b.dataset.album); }); });
    thumbs.forEach(function (b) { b.addEventListener('click', function () { go(+b.dataset.shot); }); });
    var t;
    track.addEventListener('scroll', function () { clearTimeout(t); t = setTimeout(label, 80); }, { passive: true });
  });

  // The short version: a button opens the summary pane; a click outside it closes it.
  document.querySelectorAll('[data-open-dialog]').forEach(function (b) {
    var d = document.querySelector('dialog[data-dialog="' + b.dataset.openDialog + '"]');
    if (!d || !d.showModal) return;
    b.addEventListener('click', function () { hide(); d.showModal(); });
    d.addEventListener('click', function (e) { if (e.target === d) d.close(); });
  });

  // The tab icon winks now and then. When the visitor switches to another tab, the title says so.
  var ico = document.querySelector('link[rel="icon"][sizes="32x32"]');
  if (ico && !reduce) {
    var open = ico.href, wink = open.replace('favicon-32', 'favicon-wink-32');
    setInterval(function () { if (document.hidden) return; ico.href = wink; setTimeout(function () { ico.href = open; }, 340); }, 5200);
  }
  var title = document.title;
  document.addEventListener('visibilitychange', function () { document.title = document.hidden ? 'Jason misses you (\u2565\uFE4F\u2565)' : title; });
})();
