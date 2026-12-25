/* Video panel: one tab per teacher. It opens on half of the screen, can be dragged anywhere by its
   title bar and stretched by its edges. The last floating place is remembered in this browser.   */
(function () {
  'use strict';
  var KEY = 'notes-video', SITE = 'https://krmanjeet.github.io/interview-notes/';
  var MIN_W = 280, MIN_H = 220;
  var pref = { docked: true, box: null };
  try { var saved = JSON.parse(localStorage.getItem(KEY) || '{}'); if (saved.box) pref.box = saved.box; if (saved.docked === false && saved.box) pref.docked = false; } catch (e) { }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(pref)); } catch (e) { } }

  var root = document.createElement('section');
  root.className = 'vid'; root.hidden = true; root.setAttribute('aria-label', 'Video tutorial');
  root.innerHTML = '<div class="vid-head"><span class="vid-dots" aria-hidden="true">⠿</span><b class="vid-title"></b>' +
    '<button type="button" class="vid-b" data-v="dock"></button>' +
    '<button type="button" class="vid-b" data-v="close" aria-label="Close video" title="Close">✕</button></div>' +
    '<div class="vid-tabs" role="tablist" aria-label="Teachers"></div>' +
    '<div class="vid-stage"></div>' +
    '<div class="vid-foot"><span class="vid-note"></span><a target="_blank" rel="noopener"></a></div>' +
    ['l', 'r', 't', 'b', 'tl', 'tr', 'bl', 'br'].map(function (d) { return '<i class="vid-rs rs-' + d + '" data-dir="' + d + '"></i>'; }).join('');
  document.body.appendChild(root);
  var el = function (s) { return root.querySelector(s); };
  var head = el('.vid-head'), tabs = el('.vid-tabs'), stage = el('.vid-stage'), dockBtn = el('[data-v="dock"]');
  var videos = [], title = '', current = -1, opener = null;

  // ------------------------------------------------------------ place and size
  function topH() { return parseInt(getComputedStyle(document.documentElement).getPropertyValue('--top-h'), 10) || 60; }
  function clamp(b) {
    var w = Math.min(Math.max(MIN_W, b.w), window.innerWidth), h = Math.min(Math.max(MIN_H, b.h), window.innerHeight);
    return { w: w, h: h, x: Math.min(Math.max(0, b.x), window.innerWidth - w), y: Math.min(Math.max(0, b.y), window.innerHeight - h) };
  }
  function layout() {
    var java = document.body.classList.contains('java-open'), open = !root.hidden, half = pref.docked && !java;
    root.classList.toggle('docked', half);
    document.body.classList.toggle('video-docked', open && half);
    dockBtn.hidden = java;
    dockBtn.textContent = pref.docked ? '❐' : '◧';
    dockBtn.title = pref.docked ? 'Make it a small window' : 'Back to half of the screen';
    dockBtn.setAttribute('aria-label', dockBtn.title);
    if (half) { root.style.cssText = ''; return; }
    var b = clamp(pref.box || small());
    root.style.cssText = 'left:' + b.x + 'px;top:' + b.y + 'px;width:' + b.w + 'px;height:' + b.h + 'px';
  }
  function small() {
    var java = document.body.classList.contains('java-open'), w = Math.min(java ? 440 : 560, window.innerWidth - 24), h = Math.round(w * 9 / 16) + 130;
    return java ? { w: w, h: h, x: 12, y: window.innerHeight - h - 12 } : { w: w, h: h, x: window.innerWidth - w - 16, y: topH() + 16 };
  }
  function dock(on) {
    pref.docked = on;
    if (!on && !pref.box) pref.box = small();
    save(); layout();
  }
  // follows the pointer until it is released; the iframe must not swallow the moves
  function track(e, target, move) {
    if (e.button) return;
    e.preventDefault();
    target.setPointerCapture(e.pointerId);
    root.classList.add('moving');
    var x0 = e.clientX, y0 = e.clientY;
    function mv(ev) { move(ev.clientX - x0, ev.clientY - y0, ev); }
    function end() {
      target.removeEventListener('pointermove', mv); target.removeEventListener('pointerup', end); target.removeEventListener('pointercancel', end);
      root.classList.remove('moving');
      if (pref.box) pref.box = clamp(pref.box);
      save(); layout();
    }
    target.addEventListener('pointermove', mv); target.addEventListener('pointerup', end); target.addEventListener('pointercancel', end);
  }
  head.addEventListener('pointerdown', function (e) {
    if (e.target.closest('button')) return;
    var r = root.getBoundingClientRect(), start = null, fx = (e.clientX - r.left) / r.width, y = r.top;
    track(e, head, function (dx, dy, ev) {
      if (!start) {
        if (Math.abs(dx) + Math.abs(dy) < 5) return;
        if (root.classList.contains('docked')) {               // pulled off the half screen: becomes a window under the pointer
          var old = pref.box || { w: Math.min(560, window.innerWidth - 24), h: 0 };
          var w = Math.min(old.w, window.innerWidth - 24), h = old.h || Math.round(w * 9 / 16) + 130;
          start = { w: w, h: h, x: e.clientX - fx * w, y: y };
          pref.docked = false;
        } else { pref.docked = false; start = { w: r.width, h: r.height, x: r.left, y: r.top }; }
      }
      pref.box = clamp({ w: start.w, h: start.h, x: start.x + dx, y: start.y + dy });
      layout();
    });
  });
  head.addEventListener('dblclick', function (e) { if (!e.target.closest('button')) dock(!pref.docked); });
  root.addEventListener('pointerdown', function (e) {
    var dir = e.target.dataset && e.target.dataset.dir;
    if (!dir) return;
    var r = root.getBoundingClientRect();
    track(e, e.target, function (dx, dy) {
      var b = { x: r.left, y: r.top, w: r.width, h: r.height };
      if (dir.indexOf('r') >= 0) b.w = Math.min(window.innerWidth - r.left, Math.max(MIN_W, r.width + dx));
      if (dir.indexOf('b') >= 0) b.h = Math.min(window.innerHeight - r.top, Math.max(MIN_H, r.height + dy));
      if (dir.indexOf('l') >= 0) { b.w = Math.min(r.right, Math.max(MIN_W, r.width - dx)); b.x = r.right - b.w; }
      if (dir.indexOf('t') >= 0) { b.h = Math.min(r.bottom, Math.max(MIN_H, r.height - dy)); b.y = r.bottom - b.h; }
      pref.docked = false; pref.box = b; layout();
    });
  });
  window.addEventListener('resize', layout);

  // ------------------------------------------------------------ videos
  function watchUrl(v) { return 'https://www.youtube.com/watch?v=' + v.id + (v.start ? '&t=' + v.start + 's' : ''); }
  function searchUrl(v) { return 'https://www.youtube.com/results?search_query=' + encodeURIComponent(v.by + ' ' + title.replace(/^LC (\d+): /, 'leetcode $1 ')); }
  function clock(s) { var m = Math.floor(s / 60), h = Math.floor(m / 60), p = function (n) { return (n < 10 ? '0' : '') + n; }; return (h ? h + ':' + p(m % 60) : m) + ':' + p(s % 60); }
  function play(i) {
    var v = videos[i], link = el('.vid-foot a'), note = el('.vid-note');
    current = i;
    tabs.querySelectorAll('button').forEach(function (b, n) { b.setAttribute('aria-selected', n === i); b.tabIndex = n === i ? 0 : -1; });
    stage.textContent = '';
    if (!v.id) {
      stage.innerHTML = '<div class="vid-empty"><p></p></div>';
      stage.querySelector('p').textContent = 'No ' + v.tab + ' video found for this problem. Pick another teacher, or search YouTube.';
      note.textContent = ''; link.textContent = 'Search YouTube'; link.href = searchUrl(v);
      return;
    }
    if (navigator.onLine === false) {
      stage.innerHTML = '<div class="vid-empty"><p>Videos need an internet connection.</p></div>';
    } else {
      var f = document.createElement('iframe');
      f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; f.allowFullscreen = true;
      f.referrerPolicy = 'strict-origin-when-cross-origin'; f.title = v.by + ': ' + title;
      f.src = (/^https?:$/.test(location.protocol) ? 'player.html#' : SITE + 'player.html#') + v.id + (v.start ? ',' + v.start : '');
      stage.appendChild(f);
    }
    note.textContent = v.related ? 'Similar lesson, same technique' : v.start ? 'Starts at ' + clock(v.start) + ' of a longer lesson' : 'By ' + v.by;
    link.textContent = 'Open on YouTube'; link.href = watchUrl(v);
  }
  tabs.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) play(+b.dataset.i); });
  tabs.addEventListener('keydown', function (e) {
    var d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (!d) return;
    e.preventDefault(); play((current + d + videos.length) % videos.length); tabs.children[current].focus();
  });
  function close() {
    root.hidden = true; stage.textContent = ''; videos = []; current = -1; layout();
    if (opener && document.contains(opener)) opener.focus({ preventScroll: true });
    opener = null;
  }
  root.addEventListener('click', function (e) {
    var b = e.target.closest('[data-v]'); if (!b) return;
    if (b.dataset.v === 'close') close(); else dock(!pref.docked);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !root.hidden && document.getElementById('lightbox').hidden && !/input|textarea|select/i.test(document.activeElement.tagName)) close();
  });

  window.NotesVideo = {
    // list: [{tab, by, id, start, related}], index: tab to start with; without it the first tab that has a video
    open: function (name, list, index) {
      opener = document.activeElement;
      title = name; videos = list;
      el('.vid-title').textContent = name;
      tabs.innerHTML = '';
      list.forEach(function (v, i) {
        var b = document.createElement('button');
        b.type = 'button'; b.dataset.i = i; b.setAttribute('role', 'tab'); b.textContent = v.tab;
        if (!v.id) { b.className = 'none'; b.title = 'No video found'; }
        tabs.appendChild(b);
      });
      if (index === undefined) { index = 0; while (index < list.length - 1 && !list[index].id) index++; }
      root.hidden = false; layout(); play(index);
    }
  };
})();
