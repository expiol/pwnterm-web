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
  var installPrompt = installText && installText.previousElementSibling;
  var ctaText = document.getElementById('cta-text');
  var ctaPrompt = ctaText && ctaText.previousElementSibling;

  function applyInstallTab(tab) {
    var cmd = tab.getAttribute('data-cmd');
    var ps = tab.getAttribute('data-ps') || '$';
    if (installText) installText.textContent = cmd;
    if (installPrompt) installPrompt.textContent = ps;
  }

  wireTablist('.install-tab', applyInstallTab);

  // Auto-select PowerShell one-liner when visiting from Windows.
  if (/Win/i.test((navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || navigator.userAgent || '')) {
    var psTab = document.querySelector('.install-tab[data-ps="PS>"]');
    var allInstallTabs = Array.prototype.slice.call(document.querySelectorAll('.install-tab'));
    if (psTab && allInstallTabs.length) {
      activate(allInstallTabs, psTab);
      applyInstallTab(psTab);
      if (ctaText) ctaText.textContent = psTab.getAttribute('data-cmd');
      if (ctaPrompt) ctaPrompt.textContent = 'PS>';
    }
  }

  // Terminal showcase. Tabs switch views; on wide screens (and without reduced motion)
  // the section is pinned and scroll position drives the view instead.
  (function () {
    var sc = document.getElementById('showcase');
    var tabs = Array.prototype.slice.call(document.querySelectorAll('.term-tab'));
    var panels = Array.prototype.slice.call(document.querySelectorAll('.term-panel'));
    if (!sc || !tabs.length) return;
    var win = sc.querySelector('.term-window');
    var prog = sc.querySelector('.term-progress');
    var wide = window.matchMedia('(min-width: 900px) and (min-height: 620px)');
    var calm = window.matchMedia('(prefers-reduced-motion: reduce)');
    var current = 0, lockUntil = 0, ticking = false;

    function clamp(v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
    function pinned() { return sc.classList.contains('is-pinned'); }

    function show(i) {
      current = i;
      tabs.forEach(function (t, k) {
        var on = k === i;
        t.classList.toggle('active', on);
        t.setAttribute('aria-selected', on ? 'true' : 'false');
        t.tabIndex = on ? 0 : -1;
      });
      var id = tabs[i].getAttribute('data-panel');
      panels.forEach(function (p) {
        var on = p.id === id;
        p.classList.toggle('active', on);
        p.setAttribute('aria-hidden', on ? 'false' : 'true');
      });
    }

    function stepTop(i) {
      var r = sc.getBoundingClientRect();
      var span = r.height - window.innerHeight;
      return window.scrollY + r.top + span * (i + 0.5) / tabs.length;
    }

    function update() {
      ticking = false;
      if (!pinned()) return;
      var r = sc.getBoundingClientRect(), vh = window.innerHeight;
      var enter = clamp(1 - r.top / vh);                 // 0 when it appears, 1 when it pins
      var e = enter * enter * (3 - 2 * enter);       // even ease, so the zoom tracks the scroll
      win.style.setProperty('--sc', (0.8 + 0.2 * e).toFixed(4));
      win.style.setProperty('--rx', (18 * (1 - e)).toFixed(3));
      var q = clamp(-r.top / (r.height - vh));           // progress while pinned
      if (prog) prog.style.setProperty('--q', q.toFixed(4));
      var i = Math.min(tabs.length - 1, Math.floor(q * tabs.length));
      if (i !== current && Date.now() > lockUntil) show(i);
    }

    function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(update); } }

    function mode() {
      var on = wide.matches && !calm.matches;
      sc.classList.toggle('is-pinned', on);
      if (!on) { win.style.removeProperty('--sc'); win.style.removeProperty('--rx'); }
      update();
    }

    tabs.forEach(function (tab, i) {
      tab.tabIndex = i === 0 ? 0 : -1;
      tab.addEventListener('click', function () {
        show(i);
        if (pinned()) {
          lockUntil = Date.now() + 900;
          window.scrollTo({ top: stepTop(i), behavior: 'smooth' });
        }
      });
      tab.addEventListener('keydown', function (e) {
        var n = e.key === 'ArrowRight' ? (i + 1) % tabs.length : e.key === 'ArrowLeft' ? (i - 1 + tabs.length) % tabs.length : -1;
        if (n < 0) return;
        e.preventDefault();
        tabs[n].focus();
        tabs[n].click();
      });
    });

    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    if (wide.addEventListener) { wide.addEventListener('change', mode); calm.addEventListener('change', mode); }
    mode();
  })();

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

  // Docs TOC scrollspy, sidebar instant filter + code block copy buttons.
  var tocLinks = Array.prototype.slice.call(document.querySelectorAll('.docs-onpage .docs-toc-list a'));
  var docSecs = Array.prototype.slice.call(document.querySelectorAll('.doc-heading[id], .doc-sec[id]'));
  if (tocLinks.length && docSecs.length) {
    var setTocActive = function () {
      var y = window.scrollY + 130;
      var activeId = docSecs[0].id;
      for (var i = 0; i < docSecs.length; i++) {
        if (docSecs[i].offsetTop <= y) activeId = docSecs[i].id;
      }
      tocLinks.forEach(function (a) {
        a.classList.toggle('active', a.getAttribute('href') === '#' + activeId);
      });
    };
    window.addEventListener('scroll', setTocActive, { passive: true });
    setTocActive();
  }

  // The sidebar scrolls on its own; bring the current chapter into view there
  // (late chapters such as the appendices sit below the fold on short screens).
  var side = document.querySelector('.docs-sidebar');
  var cur = side && side.querySelector('a.active, a[aria-current="page"]');
  if (cur && side.scrollHeight > side.clientHeight) {
    var sr = side.getBoundingClientRect(), cr = cur.getBoundingClientRect();
    if (cr.bottom > sr.bottom) side.scrollTop += cr.top - sr.top - side.clientHeight / 2;
  }

  document.querySelectorAll('.docs-filter').forEach(function (inp) {
    inp.addEventListener('input', function () {
      var q = inp.value.trim().toLowerCase();
      var root = inp.closest('.docs-sidebar, .docs-mobile-nav-inner') || document;
      root.querySelectorAll('.docs-nav-group').forEach(function (grp) {
        var any = false;
        grp.querySelectorAll('.docs-nav-list li').forEach(function (li) {
          var show = !q || li.textContent.toLowerCase().indexOf(q) !== -1;
          li.style.display = show ? '' : 'none';
          if (show) any = true;
        });
        grp.style.display = any ? '' : 'none';
      });
    });
  });

  document.querySelectorAll('.doc-code').forEach(function (box) {
    var btn = box.querySelector('.doc-code-copy');
    var pre = box.querySelector('pre');
    if (!btn || !pre) return;
    var timer;
    btn.addEventListener('click', function () {
      var text = pre.textContent;
      var p = navigator.clipboard && window.isSecureContext
        ? navigator.clipboard.writeText(text).catch(function () { return fallbackCopy(text); })
        : fallbackCopy(text);
      p.then(function () {
        btn.classList.add('copied');
        btn.textContent = btn.getAttribute('data-done') || 'Copied';
        clearTimeout(timer);
        timer = setTimeout(function () {
          btn.classList.remove('copied');
          btn.textContent = btn.getAttribute('data-label') || 'Copy';
        }, 1500);
      });
    });
  });

  // Demo recording: on phones a tap opens it full screen at a readable size.
  (function () {
    var panel = document.getElementById('p-gif');
    var img = panel && panel.querySelector('.demo-gif');
    if (!img) return;
    var zh = /^zh/i.test(document.documentElement.lang);
    var T = zh
      ? { open: '放大查看演示', hint: '左右滑动查看完整画面', close: '关闭' }
      : { open: 'Tap to view full size', hint: 'Swipe sideways to see the whole screen', close: 'Close' };
    var small = window.matchMedia('(max-width: 640px)');

    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'demo-zoom';
    btn.textContent = '⤢ ' + T.open;
    panel.parentNode.insertBefore(btn, panel.nextSibling);

    var view = document.createElement('div');
    view.className = 'gif-view';
    view.hidden = true;
    view.setAttribute('role', 'dialog');
    view.setAttribute('aria-modal', 'true');
    view.setAttribute('aria-label', img.alt);
    view.innerHTML = '<div class="gif-view-bar"><span></span><button type="button" class="gif-view-close"></button></div><div class="gif-view-scroll"></div>';
    view.querySelector('.gif-view-bar span').textContent = T.hint;
    var closeBtn = view.querySelector('.gif-view-close');
    closeBtn.textContent = T.close;
    var big = document.createElement('img');
    big.alt = img.alt;
    view.querySelector('.gif-view-scroll').appendChild(big);
    document.body.appendChild(view);

    function open() {
      if (!big.src) big.src = img.currentSrc || img.src;
      view.hidden = false;
      document.body.classList.add('gif-open');
      closeBtn.focus();
    }
    function close() {
      view.hidden = true;
      document.body.classList.remove('gif-open');
      btn.focus();
    }
    btn.addEventListener('click', open);
    img.addEventListener('click', function () { if (small.matches) open(); });
    closeBtn.addEventListener('click', close);
    view.addEventListener('click', function (e) { if (e.target === view || e.target.classList.contains('gif-view-scroll')) close(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !view.hidden) close(); });
  })();
})();

// Hero art: a character-halftone ">_" drawn on a canvas.
// The glyph is painted on a tiny offscreen grid (one pixel per cell) and blurred so
// its edges fall off. Each frame, every cell's brightness is the glyph plus any
// passing ripple, and is drawn as a speck, a dot, a light character or a dense
// character, cross-fading between them so nothing pops. Ripples come from the
// prompt's tip every few seconds and from the pointer; the cursor bar breathes.
(function () {
  var cv = document.getElementById('halftone');
  if (!cv || !cv.getContext) return;
  var ctx = cv.getContext('2d');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  // Ink colours come from the page's CSS tokens, so the art follows light/dark mode.
  var BLUE, INK;
  function rgbOf(name, fallback) {
    var v = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
    var m = /^#([0-9a-f]{6})$/i.exec(v);
    if (!m) return fallback;
    var n = parseInt(m[1], 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255].join(',');
  }
  function readInk() { BLUE = rgbOf('--blue', '58,73,162'); INK = rgbOf('--ink', '27,28,36'); }
  readInk();
  var HI = '#%@&8B', MID = '+*=x:', BAND = 'PWNTERM.SH · ATTACK GRAPH · PINNED EGRESS · ';
  var BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
  var T_DOT = 0.2, T_MID = 0.47, T_HI = 0.7, FADE = 0.07;
  var SPEED = 18, WIDTH = 2.0, LIFE = 2.2, PERIOD = 3800, FRAME = 1000 / 40;
  var W, H, dpr, cs, cols, rows, base, rnd, isBand, cursor, tip, font;
  var ripples = [], start = 0, lastFrame = 0, lastAuto = -1e9, lastPointer = 0, visible = true, running = false;

  function hash(i) { var x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function clamp(v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
  function smooth(e0, e1, v) { var t = clamp((v - e0) / (e1 - e0)); return t * t * (3 - 2 * t); }

  function blur(src, w, h, r) {
    var tmp = new Float32Array(w * h), out = new Float32Array(w * h), x, y, k, sum, n;
    for (y = 0; y < h; y++) for (x = 0; x < w; x++) {
      sum = 0; n = 0;
      for (k = -r; k <= r; k++) { var xx = x + k; if (xx >= 0 && xx < w) { sum += src[y * w + xx]; n++; } }
      tmp[y * w + x] = sum / n;
    }
    for (y = 0; y < h; y++) for (x = 0; x < w; x++) {
      sum = 0; n = 0;
      for (k = -r; k <= r; k++) { var yy = y + k; if (yy >= 0 && yy < h) { sum += tmp[yy * w + x]; n++; } }
      out[y * w + x] = sum / n;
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
    font = '600 ' + (cs * 1.08) + 'px "IBM Plex Mono", ui-monospace, monospace';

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
    tip = { x: x0 + s * 0.42, y: y0 + s * 0.38 };
    var bandRow = Math.round(y0 + s * 0.38);

    var d = o.getImageData(0, 0, cols, rows).data, n = cols * rows, crisp = new Float32Array(n), i;
    for (i = 0; i < n; i++) crisp[i] = d[i * 4] / 255;
    var halo = blur(crisp, cols, rows, Math.max(2, Math.round(s * 0.07)));
    base = new Float32Array(n); rnd = new Float32Array(n); isBand = new Uint8Array(n);
    for (var y = 0; y < rows; y++) for (var x = 0; x < cols; x++) {
      i = y * cols + x;
      var light = 0.62 + 0.38 * ((x / cols) * 0.55 + (y / rows) * 0.45);
      base[i] = Math.max(crisp[i] * (0.78 + 0.22 * hash(i * 3.1)), halo[i] * 0.62) * light;
      rnd[i] = hash(i);
      isBand[i] = y === bandRow && base[i] > 0.5 ? 1 : 0;
    }
    return true;
  }

  function addRipple(x, y, amp, now) {
    ripples.push({ x: x, y: y, amp: amp, t0: now });
    if (ripples.length > 4) ripples.shift();
  }

  function rippleAt(x, y, now) {
    var sum = 0;
    for (var k = 0; k < ripples.length; k++) {
      var rp = ripples[k], age = (now - rp.t0) / 1000;
      var radius = age * SPEED, dx = x - rp.x, dy = y - rp.y;
      var dist = Math.sqrt(dx * dx + dy * dy), fade = Math.exp(-age / LIFE * 1.6) * rp.amp;
      var crest = dist - radius, trough = dist - radius + WIDTH * 2.2;
      sum += fade * (Math.exp(-(crest * crest) / (2 * WIDTH * WIDTH)) - 0.45 * Math.exp(-(trough * trough) / (2 * WIDTH * WIDTH)));
    }
    return sum;
  }

  function cell(cx, cy, v, r, band, bandChar) {
    // speck → dot → light glyph → dense glyph, each step cross-faded
    if (v < T_DOT + FADE) {
      var bt = 1 - BAYER[((cy / cs | 0) % 4) * 4 + ((cx / cs | 0) % 4)] / 16;
      var speck = smooth(0.03, 0.16, v) * smooth(bt * 0.7, bt * 0.7 + 0.25, v / 0.2);
      var dotA = smooth(T_DOT - FADE, T_DOT + FADE, v);
      if (speck * (1 - dotA) > 0.02) {
        ctx.fillStyle = 'rgba(' + BLUE + ',' + (0.55 * speck * (1 - dotA)) + ')';
        ctx.fillRect(cx - 0.75, cy - 0.75, 1.5, 1.5);
      }
      if (dotA <= 0.01) return;
    }
    var glyphA = smooth(T_MID - FADE, T_MID + FADE, v);
    if (glyphA < 0.99) {
      var rad = Math.max(0.7, cs * 0.62 * v);
      var a = smooth(T_DOT - FADE, T_DOT + FADE, v) * (1 - glyphA);
      ctx.fillStyle = 'rgba(' + BLUE + ',' + a + ')';
      ctx.beginPath(); ctx.arc(cx, cy, rad, 0, 6.2832); ctx.fill();
    }
    if (glyphA > 0.01) {
      var dense = v > T_HI, ink = band || (dense && r < 0.1);
      var ch = band ? bandChar : dense ? HI[Math.floor(r * HI.length)] : MID[Math.floor(r * MID.length)];
      ctx.fillStyle = 'rgba(' + (ink ? INK : BLUE) + ',' + glyphA * (dense || band ? 1 : 0.9) + ')';
      ctx.fillText(ch, cx, cy);
    }
  }

  function draw(now) {
    if (!base) return;
    var t = now - start;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);
    ctx.font = font; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    var breathe = reduce ? 1 : 0.72 + 0.28 * (0.5 + 0.5 * Math.cos(t / 1700 * Math.PI * 2));
    var front = reduce ? 1e9 : t / 1000 * SPEED * 2.2; // intro: ink spreads out from the tip
    var bandI = 0, hasRipples = ripples.length > 0;
    for (var y = 0; y < rows; y++) {
      for (var x = 0; x < cols; x++) {
        var i = y * cols + x, v = base[i], r = rnd[i];
        if (front < 1e8) {
          var dx = x - tip.x, dy = y - tip.y, dist = Math.sqrt(dx * dx + dy * dy);
          var grow = smooth(dist - 4, dist + 2, front + r * 5);
          if (grow <= 0) continue;
          v *= grow;
        }
        if (x >= cursor.x && x < cursor.x + cursor.w && y >= cursor.y && y < cursor.y + cursor.h) v *= breathe;
        if (hasRipples) v = clamp(v + rippleAt(x, y, now) * (0.3 + 0.7 * smooth(0, 0.35, base[i])));
        if (v < 0.03) continue;
        var band = isBand[i] === 1;
        cell(x * cs + cs / 2, y * cs + cs / 2, v, r, band, band ? BAND[bandI++ % BAND.length] : '');
      }
    }
    // drop ripples that have faded out
    while (ripples.length && (now - ripples[0].t0) / 1000 > LIFE * 2) ripples.shift();
  }

  function loop(now) {
    // Not built yet (fonts still loading): stop instead of reading `tip` before it
    // exists. An exception here would leave `running` stuck at true, and boot()'s
    // kick() would then never start the animation.
    if (!visible || reduce || !base) { running = false; return; }
    running = true;
    if (now - lastFrame >= FRAME) {
      lastFrame = now;
      if (now - start > 1400 && now - lastAuto > PERIOD) { lastAuto = now; addRipple(tip.x, tip.y, 0.28, now); }
      draw(now);
    }
    requestAnimationFrame(loop);
  }

  function kick() { if (!running && visible && !reduce && base) requestAnimationFrame(loop); }

  function boot() {
    if (!build()) return;
    start = performance.now();
    if (reduce) { draw(start); return; }
    kick();
  }

  // Wait briefly for the web font, but never let a slow or blocked font host keep the
  // art blank: draw() reads `font` every frame, so the glyphs switch once it arrives.
  var fontsReady = document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();
  var booted = false;
  function bootOnce() { if (!booted) { booted = true; boot(); } }
  fontsReady.then(bootOnce, bootOnce);
  setTimeout(bootOnce, 1000);

  var scheme = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)');
  if (scheme) {
    var onScheme = function () { readInk(); if (base) draw(performance.now()); };
    if (scheme.addEventListener) scheme.addEventListener('change', onScheme);
    else if (scheme.addListener) scheme.addListener(onScheme);
  }

  var resizeT;
  window.addEventListener('resize', function () {
    clearTimeout(resizeT);
    resizeT = setTimeout(function () { if (build()) draw(performance.now()); }, 150);
  });

  // Pointer ripples: the art is aria-hidden and decorative, so this is purely visual.
  var art = cv.parentElement;
  function fromEvent(e, amp, minGap) {
    if (reduce || !base) return;
    var now = performance.now();
    if (now - lastPointer < minGap) return;
    lastPointer = now;
    var r = cv.getBoundingClientRect();
    addRipple((e.clientX - r.left) / cs, (e.clientY - r.top) / cs, amp, now);
    kick();
  }
  art.addEventListener('pointermove', function (e) { if (e.pointerType === 'mouse') fromEvent(e, 0.2, 420); });
  art.addEventListener('pointerdown', function (e) { fromEvent(e, 0.36, 0); });

  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      visible = entries[0].isIntersecting;
      kick();
    }).observe(cv);
  }
})();
