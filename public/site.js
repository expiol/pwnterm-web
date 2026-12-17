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
