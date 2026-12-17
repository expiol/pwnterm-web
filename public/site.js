(function () {
  'use strict';

  // Tab groups: [role=tablist] buttons switch either a command (install) or a panel (terminal).
  function activate(tabs, current) {
    tabs.forEach(function (t) {
      var on = t === current;
      t.classList.toggle('active', on);
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.tabIndex = on ? 0 : -1;
    });
  }

  function wireTablist(selector, onSelect) {
    var tabs = Array.prototype.slice.call(document.querySelectorAll(selector));
    if (!tabs.length) return;
    tabs.forEach(function (tab, i) {
      tab.tabIndex = tab.classList.contains('active') ? 0 : -1;
      tab.addEventListener('click', function () {
        activate(tabs, tab);
        onSelect(tab);
      });
      tab.addEventListener('keydown', function (e) {
        var next = null;
        if (e.key === 'ArrowRight') next = tabs[(i + 1) % tabs.length];
        if (e.key === 'ArrowLeft') next = tabs[(i - 1 + tabs.length) % tabs.length];
        if (!next) return;
        e.preventDefault();
        next.focus();
        next.click();
      });
    });
  }

  var installText = document.getElementById('install-text');
  wireTablist('.install-tab', function (tab) {
    if (installText) installText.textContent = tab.getAttribute('data-cmd');
  });

  var panels = Array.prototype.slice.call(document.querySelectorAll('.term-panel'));
  wireTablist('.term-tab', function (tab) {
    var id = tab.getAttribute('data-panel');
    panels.forEach(function (p) {
      var on = p.id === id;
      p.classList.toggle('active', on);
      p.hidden = !on;
    });
  });

  // Copy buttons: data-copy-from names the element whose text is copied.
  function fallbackCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); } catch (e) { /* ignore */ }
    document.body.removeChild(ta);
    return Promise.resolve();
  }

  document.querySelectorAll('[data-copy-from]').forEach(function (btn) {
    var timer;
    btn.addEventListener('click', function () {
      var src = document.getElementById(btn.getAttribute('data-copy-from'));
      if (!src) return;
      var text = src.textContent;
      var p = navigator.clipboard && window.isSecureContext
        ? navigator.clipboard.writeText(text).catch(function () { return fallbackCopy(text); })
        : fallbackCopy(text);
      p.then(function () {
        btn.classList.add('copied');
        btn.textContent = btn.getAttribute('data-done');
        clearTimeout(timer);
        timer = setTimeout(function () {
          btn.classList.remove('copied');
          btn.textContent = btn.getAttribute('data-label');
        }, 1600);
      });
    });
  });

  // Language picker: close on outside click / Escape; keep the section anchor when switching.
  var lang = document.querySelector('.lang');
  if (lang) {
    document.addEventListener('click', function (e) {
      if (lang.open && !lang.contains(e.target)) lang.open = false;
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && lang.open) {
        lang.open = false;
        lang.querySelector('summary').focus();
      }
    });
    lang.querySelectorAll('.lang-menu a').forEach(function (a) {
      a.addEventListener('click', function () {
        if (location.hash) a.href = a.getAttribute('href').split('#')[0] + location.hash;
      });
    });
  }

  // Header gains a border once the page scrolls.
  var header = document.querySelector('.site-header');
  if (header) {
    var onScroll = function () { header.classList.toggle('scrolled', window.scrollY > 8); };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }
})();

// Hero art: a character-halftone ">_" drawn on a canvas.
// The glyph is painted on a tiny offscreen grid (one pixel per cell), blurred so its
// edges fall off, and every cell is then rendered by brightness: dense characters at
// the core, lighter characters, then dots, then ordered-dither specks at the fringe.
(function () {
  var cv = document.getElementById('halftone');
  if (!cv || !cv.getContext) return;
  var ctx = cv.getContext('2d');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var BLUE = '#3a49a2', INK = '#1b1c24';
  var HI = '#%@&8B', MID = '+*=x:', BAND = 'SCOPE ENFORCED · 127.0.0.1:54190 · EGRESS · ';
  var BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
  var W, H, dpr, cs, cols, rows, cells, rnd, cursor, bandRow, start = 0, timer, visible = true;

  function hash(i) { var x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }

  function blur(src, w, h, r) {
    var tmp = new Float32Array(w * h), out = new Float32Array(w * h), x, y, k, s, n;
    for (y = 0; y < h; y++) for (x = 0; x < w; x++) {
      s = 0; n = 0;
      for (k = -r; k <= r; k++) { var xx = x + k; if (xx >= 0 && xx < w) { s += src[y * w + xx]; n++; } }
      tmp[y * w + x] = s / n;
    }
    for (y = 0; y < h; y++) for (x = 0; x < w; x++) {
      s = 0; n = 0;
      for (k = -r; k <= r; k++) { var yy = y + k; if (yy >= 0 && yy < h) { s += tmp[yy * w + x]; n++; } }
      out[y * w + x] = s / n;
    }
    return out;
  }

  function build() {
    var r = cv.getBoundingClientRect();
    W = r.width; H = r.height;
    if (!W || !H) return false;
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    cs = W < 520 ? 7 : 9;
    cols = Math.floor(W / cs); rows = Math.floor(H / cs);

    var off = document.createElement('canvas');
    off.width = cols; off.height = rows;
    var o = off.getContext('2d');
    o.fillStyle = '#000'; o.fillRect(0, 0, cols, rows);
    var s = Math.min(cols * 0.78, rows * 1.02);
    var x0 = cols * 0.5 - s * 0.52, y0 = rows * 0.5 - s * 0.44;
    o.strokeStyle = '#fff'; o.fillStyle = '#fff';
    o.lineWidth = s * 0.15; o.lineCap = 'butt'; o.lineJoin = 'miter';
    o.beginPath(); o.moveTo(x0, y0); o.lineTo(x0 + s * 0.42, y0 + s * 0.38); o.lineTo(x0, y0 + s * 0.76); o.stroke();
    cursor = { x: Math.round(x0 + s * 0.56), y: Math.round(y0 + s * 0.7), w: Math.round(s * 0.5), h: Math.max(2, Math.round(s * 0.12)) };
    o.fillRect(cursor.x, cursor.y, cursor.w, cursor.h);
    bandRow = Math.round(y0 + s * 0.38);

    var d = o.getImageData(0, 0, cols, rows).data, n = cols * rows, crisp = new Float32Array(n), i;
    for (i = 0; i < n; i++) crisp[i] = d[i * 4] / 255;
    var halo = blur(crisp, cols, rows, Math.max(2, Math.round(s * 0.07)));
    cells = new Float32Array(n); rnd = new Float32Array(n);
    for (var y = 0; y < rows; y++) for (var x = 0; x < cols; x++) {
      i = y * cols + x;
      var light = 0.62 + 0.38 * ((x / cols) * 0.55 + (y / rows) * 0.45); // darker toward the lower right
      var v = Math.max(crisp[i] * (0.78 + 0.22 * hash(i * 3.1)), halo[i] * 0.62) * light;
      cells[i] = v; rnd[i] = hash(i);
    }
    return true;
  }

  function draw(now) {
    if (!cells) return;
    var t = reduce ? 1e9 : now - start;
    var reveal = Math.min(1, t / 1100);
    var cursorOn = reduce || Math.floor(t / 560) % 2 === 0;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);
    ctx.font = '600 ' + (cs * 1.08) + 'px "IBM Plex Mono", ui-monospace, monospace';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    var bandI = 0;
    for (var y = 0; y < rows; y++) {
      for (var x = 0; x < cols; x++) {
        var i = y * cols + x, v = cells[i], r = rnd[i];
        if (v < 0.03 || r > reveal * 1.02 + v * 0.3) continue;
        if (!cursorOn && x >= cursor.x && x < cursor.x + cursor.w && y >= cursor.y && y < cursor.y + cursor.h) v *= 0.18;
        var cx = x * cs + cs / 2, cy = y * cs + cs / 2;
        if (y === bandRow && v > 0.5) {
          ctx.fillStyle = INK;
          ctx.fillText(BAND[bandI++ % BAND.length], cx, cy);
        } else if (v > 0.7) {
          ctx.fillStyle = r < 0.1 ? INK : BLUE;
          ctx.fillText(HI[Math.floor(r * HI.length)], cx, cy);
        } else if (v > 0.47) {
          ctx.fillStyle = BLUE;
          ctx.globalAlpha = 0.9;
          ctx.fillText(MID[Math.floor(r * MID.length)], cx, cy);
          ctx.globalAlpha = 1;
        } else if (v > 0.2) {
          ctx.fillStyle = BLUE;
          ctx.beginPath(); ctx.arc(cx, cy, Math.max(0.7, cs * 0.5 * v * 1.25), 0, 6.283); ctx.fill();
        } else if (v > BAYER[(y % 4) * 4 + (x % 4)] / 16 * 0.32) {
          ctx.fillStyle = BLUE;
          ctx.globalAlpha = 0.55;
          ctx.fillRect(cx - 0.75, cy - 0.75, 1.5, 1.5);
          ctx.globalAlpha = 1;
        }
      }
    }
  }

  function loop(now) {
    draw(now);
    if (reduce) return;
    if (now - start < 1200) { requestAnimationFrame(loop); return; }
    clearTimeout(timer);
    timer = setTimeout(function () { if (visible) requestAnimationFrame(loop); }, 560);
  }

  function boot() {
    if (!build()) return;
    start = performance.now();
    requestAnimationFrame(loop);
  }

  var fontsReady = document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();
  fontsReady.then(boot);

  var resizeT;
  window.addEventListener('resize', function () {
    clearTimeout(resizeT);
    resizeT = setTimeout(function () { if (build()) draw(performance.now()); }, 150);
  });

  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      var was = visible;
      visible = entries[0].isIntersecting;
      if (visible && !was && !reduce) requestAnimationFrame(loop);
    }).observe(cv);
  }
})();
