// Small enhancements only. Every page works with this file switched off.
(function () {
  var root = document.documentElement;

  // Theme: the choice is stored; with no stored choice the system setting decides (see the inline script in <head>).
  var btn = document.querySelector('[data-theme-toggle]');
  function label() {
    if (!btn) return;
    var dark = root.dataset.theme === 'dark';
    btn.setAttribute('aria-pressed', String(dark));
    btn.querySelector('.t').textContent = dark ? 'Dark' : 'Light';
    btn.setAttribute('aria-label', 'Colour mode: ' + (dark ? 'dark' : 'light') + '. Switch to ' + (dark ? 'light' : 'dark') + '.');
  }
  if (btn) {
    label();
    btn.addEventListener('click', function () {
      root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
      try { localStorage.setItem('theme', root.dataset.theme); } catch (e) {}
      label();
      document.dispatchEvent(new CustomEvent('themechange'));
    });
  }

  // Reveal on scroll.
  var items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && items.length) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    items.forEach(function (el) { io.observe(el); });
  } else { items.forEach(function (el) { el.classList.add('in'); }); }

  // Light that follows the pointer on glass links.
  if (window.matchMedia('(hover:hover)').matches) {
    document.addEventListener('pointermove', function (e) {
      var el = e.target.closest && e.target.closest('a.glass,.glass.glow');
      if (!el) return;
      var r = el.getBoundingClientRect();
      el.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      el.style.setProperty('--my', (e.clientY - r.top) + 'px');
    }, { passive: true });
  }

  // Work page filter.
  var filters = document.querySelectorAll('[data-filter]');
  if (filters.length) {
    var cards = document.querySelectorAll('[data-kind]');
    var count = document.querySelector('[data-count]');
    filters.forEach(function (f) {
      f.addEventListener('click', function () {
        var k = f.dataset.filter, n = 0;
        filters.forEach(function (x) { x.setAttribute('aria-pressed', String(x === f)); });
        cards.forEach(function (c) {
          var show = k === 'all' || c.dataset.kind.split(' ').indexOf(k) > -1;
          c.hidden = !show; if (show) n++;
        });
        if (count) count.textContent = n + (n === 1 ? ' project' : ' projects');
      });
    });
  }

  // Reading progress and current section, on long pages.
  var bar = document.querySelector('.progress');
  var toc = document.querySelectorAll('.toc a');
  if (bar || toc.length) {
    var heads = [].map.call(toc, function (a) { return document.getElementById(a.getAttribute('href').slice(1)); });
    var tick = false;
    function update() {
      tick = false;
      var h = document.documentElement.scrollHeight - innerHeight;
      if (bar) bar.style.transform = 'scaleX(' + (h > 0 ? Math.min(1, scrollY / h) : 0) + ')';
      var cur = 0;
      heads.forEach(function (el, i) { if (el && el.getBoundingClientRect().top < 140) cur = i; });
      toc.forEach(function (a, i) { a.classList.toggle('on', i === cur); });
    }
    addEventListener('scroll', function () { if (!tick) { tick = true; requestAnimationFrame(update); } }, { passive: true });
    update();
  }
})();
