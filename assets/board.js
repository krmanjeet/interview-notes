/* Whiteboard / blackboard docked to the bottom of the screen.
   Vector items in world coordinates, saved per board in IndexedDB (localStorage as fallback).
   A board is either "general" or belongs to one question ("q:<id>"). */
(function () {
  'use strict';
  var PREF_KEY = 'notes-board', LS_KEY = 'notes-boards-ls';
  var GENERAL = 'general';
  var FONT = '"Segoe UI", system-ui, -apple-system, Roboto, Arial, sans-serif';
  var LINE_H = 1.35, MIN_H = 150;
  var BG = { white: '#ffffff', black: '#15181f', green: '#1f4a3a' };
  var COLORS = ['ink', '#2f7bf6', '#e5484d', '#17a673', '#f08c00', '#a855f7'];
  var WIDTHS = [2, 4, 8], TEXT = [16, 22, 34];
  var TEMPLATES = {
    star: ['STAR answer', ['Situation\n- Where, when, which project?\n- ', 'Task\n- What was I responsible for?\n- ', 'Action\n- What did I do, step by step?\n- ', 'Result\n- Outcome with a number\n- What I learned\n- ']],
    design: ['System design', ['1. Requirements\n- Functional:\n- Non-functional:\n- Scale (users, QPS, data):', '2. API and data model\n- Endpoints:\n- Tables / keys:', '3. High-level design\n(draw boxes and arrows here)', '4. Deep dive\n- Cache, queue, sharding:\n- Failure cases:\n- Trade-offs:']],
    code: ['Coding problem', ['1. Understand\n- Input / output:\n- Constraints:\n- Edge cases:', '2. Approach\n- Brute force:\n- Better idea:', '3. Code\n', '4. Check\n- Dry run:\n- Time:\n- Space:']]
  };

  // ------------------------------------------------------------ preferences
  var narrow = window.innerWidth < 900;
  var pref = { open: !narrow, h: 0.5, bg: 'white', rule: 'grid', tool: 'pen', color: 'ink', size: 0, finger: null };
  try { var saved = JSON.parse(localStorage.getItem(PREF_KEY) || '{}'); for (var k in pref) if (saved[k] !== undefined) pref[k] = saved[k]; } catch (e) { }
  if (!BG[pref.bg]) pref.bg = 'white';
  function savePref() { try { localStorage.setItem(PREF_KEY, JSON.stringify(pref)); } catch (e) { } }

  // ------------------------------------------------------------ storage
  var boards = {}, db = null, ready = false, wanted = null;
  function openDB(cb) {
    var done = false;
    function end(d) { if (!done) { done = true; cb(d); } }
    try {
      var r = indexedDB.open('notes-boards', 1);
      r.onupgradeneeded = function () { r.result.createObjectStore('boards', { keyPath: 'id' }); };
      r.onsuccess = function () { end(r.result); };
      r.onerror = r.onblocked = function () { end(null); };
    } catch (e) { end(null); }
  }
  function isEmpty(rec) { return rec.pages.every(function (p) { return !p.length; }); }
  function writeRec(rec, cb) {
    var drop = isEmpty(rec) && rec.id !== GENERAL;
    if (db) {
      try {
        var tx = db.transaction('boards', 'readwrite'), st = tx.objectStore('boards');
        if (drop) st.delete(rec.id); else st.put(rec);
        tx.oncomplete = function () { cb(true); };
        tx.onerror = tx.onabort = function () { cb(false); };
      } catch (e) { cb(false); }
    } else {
      try {
        var all = {};
        Object.keys(boards).forEach(function (id) { if (!isEmpty(boards[id])) all[id] = boards[id]; });
        localStorage.setItem(LS_KEY, JSON.stringify(all)); cb(true);
      } catch (e) { cb(false); }
    }
  }
  function num(v) { v = Number(v); return isFinite(v) ? v : 0; }
  // records can come from an imported file, so keep only what the canvas understands
  function cleanItem(o) {
    if (!o || typeof o !== 'object') return null;
    var c = COLORS.indexOf(o.c) >= 0 ? o.c : 'ink';
    if (o.t === 'p' && Array.isArray(o.pts) && o.pts.length >= 3) { var s = { t: 'p', c: c, w: num(o.w) || 2, pts: o.pts.map(num) }; if (o.h) s.h = 1; return s; }
    if (/^(line|arrow|rect|oval)$/.test(o.t) && Array.isArray(o.a) && o.a.length === 4) return { t: o.t, c: c, w: num(o.w) || 2, a: o.a.map(num) };
    if (o.t === 't' && typeof o.s === 'string') return { t: 't', c: c, z: num(o.z) || 16, x: num(o.x), y: num(o.y), mw: num(o.mw) || 400, s: o.s };
    return null;
  }
  function cleanRec(r) {
    if (!r || typeof r.id !== 'string' || !Array.isArray(r.pages)) return null;
    var pages = r.pages.filter(Array.isArray).map(function (p) { return p.map(cleanItem).filter(Boolean); });
    return { id: r.id, title: String(r.title || ''), updated: num(r.updated), pages: pages.length ? pages : [[]] };
  }

  var chan = null;
  try {
    chan = new BroadcastChannel('notes-boards');
    chan.onmessage = function (e) { // another tab saved a board: show its version unless we have unsaved ink
      var id = e.data;
      if (!db || !cur || dirty[id] || op || (editor && cur.id === id)) return;
      db.transaction('boards').objectStore('boards').get(id).onsuccess = function () {
        var rec = this.result && cleanRec(this.result);
        if (!rec || dirty[id]) return;
        boards[id] = rec;
        if (cur.id === id) { cur = rec; page = Math.min(page, rec.pages.length - 1); undo = []; redo = []; refresh(); }
      };
    };
  } catch (e) { chan = null; }

  var dirty = {}, saveTimer;
  function touch() {
    cur.updated = Date.now(); dirty[cur.id] = 1;
    setStatus('Saving…');
    clearTimeout(saveTimer); saveTimer = setTimeout(flush, 400);
  }
  function flush() {
    clearTimeout(saveTimer);
    Object.keys(dirty).forEach(function (id) {
      delete dirty[id];
      writeRec(boards[id], function (ok) {
        if (ok) { setStatus('Saved'); if (chan) chan.postMessage(id); }
        else { dirty[id] = 1; setStatus('Not saved: browser storage is full or blocked', true); }
      });
    });
  }

  // ------------------------------------------------------------ DOM
  function btn(act, label, title, cls) { return '<button type="button" class="bd-b ' + (cls || '') + '" data-b="' + act + '" title="' + title + '" aria-label="' + title + '">' + label + '</button>'; }
  var TOOLS = [['pen', '✏️', 'Pen (P)'], ['mark', '🖍️', 'Highlighter'], ['erase', '🧽', 'Eraser, removes whole strokes (E)'], ['text', '<b>T</b>', 'Type text: click where the text should start (T)'],
    ['line', '╱', 'Line'], ['arrow', '➜', 'Arrow'], ['rect', '▭', 'Box'], ['oval', '◯', 'Circle'], ['move', '✥', 'Move: drag an item, or drag empty space to scroll']];
  var root = document.createElement('section');
  root.className = 'board'; root.id = 'board'; root.hidden = true; root.setAttribute('aria-label', 'Whiteboard');
  root.innerHTML =
    '<div class="bd-grip" role="separator" aria-orientation="horizontal" aria-label="Resize the board" tabindex="0" title="Drag to stretch the board. Double-click for full or half screen."><i></i></div>' +
    '<div class="bd-bar">' +
      '<select class="bd-pick" title="Choose a board" aria-label="Choose a board"></select>' +
      '<span class="bd-g">' + TOOLS.map(function (t) { return btn('tool:' + t[0], t[1], t[2]); }).join('') + '</span>' +
      '<span class="bd-g">' + COLORS.map(function (c, i) { return btn('color:' + c, '<i style="background:' + (c === 'ink' ? 'var(--bd-ink)' : c) + '"></i>', ['Black / white ink', 'Blue', 'Red', 'Green', 'Orange', 'Purple'][i], 'bd-c'); }).join('') + '</span>' +
      '<span class="bd-g">' + [6, 10, 15].map(function (d, i) { return btn('size:' + i, '<i style="width:' + d + 'px;height:' + d + 'px"></i>', ['Thin', 'Medium', 'Thick'][i], 'bd-s'); }).join('') + '</span>' +
      '<span class="bd-g">' + btn('undo', '↶', 'Undo (Ctrl+Z)') + btn('redo', '↷', 'Redo (Ctrl+Y)') + btn('clear', '🗑', 'Clear this page (Undo brings it back)') + '</span>' +
      '<span class="bd-g">' + btn('prev', '‹', 'Previous page') + '<span class="bd-page"></span>' + btn('next', '›', 'Next page') + btn('add', '＋', 'Add a page') + btn('del', '－', 'Delete this page') + '</span>' +
      '<span class="bd-g">' + btn('out', '−', 'Zoom out') + btn('zoom0', '100%', 'Back to 100% and the top of the page', 'bd-zoom') + btn('in', '+', 'Zoom in') + '</span>' +
      '<select class="bd-tpl" title="Insert an answer template" aria-label="Insert an answer template"><option value="">Template…</option>' + Object.keys(TEMPLATES).map(function (k) { return '<option value="' + k + '">' + TEMPLATES[k][0] + '</option>'; }).join('') + '</select>' +
      '<span class="bd-g">' + btn('bg', '◧', 'Whiteboard / blackboard / green board') + btn('rule', '▦', 'Grid / lines / plain') + btn('finger', '☝️', 'Finger draws. Turn off to write with the pen only and scroll with a finger.') + btn('png', '⤓', 'Save this page as an image') + '</span>' +
      '<span class="bd-status" role="status"></span>' +
      '<span class="bd-g bd-end">' + btn('full', '⛶', 'Full or half screen') + btn('close', '✕', 'Hide the board (B)') + '</span>' +
    '</div>' +
    '<div class="bd-stage"><canvas class="bd-base"></canvas><canvas class="bd-live"></canvas></div>';
  var fab = document.createElement('button');
  fab.type = 'button'; fab.className = 'bd-fab'; fab.innerHTML = '✍️ <span>Board</span>'; fab.title = 'Open the board (B)';
  document.body.appendChild(root); document.body.appendChild(fab);
  function el(s) { return root.querySelector(s); }
  var stage = el('.bd-stage'), base = el('.bd-base'), live = el('.bd-live'), pick = el('.bd-pick'), grip = el('.bd-grip');
  var bctx = base.getContext('2d'), lctx = live.getContext('2d');
  var W = 0, H = 0, dpr = 1;

  function setStatus(t, bad) { var s = el('.bd-status'); s.textContent = t; s.classList.toggle('bad', !!bad); }
  function ink() { return pref.bg === 'white' ? '#1c2233' : '#f4f4ef'; }
  function col(c) { return c === 'ink' ? ink() : c; }

  // ------------------------------------------------------------ current page
  var cur = null, page = 0, undo = [], redo = [], view = { x: 0, y: 0, s: 1 };
  function items() { return cur.pages[page]; }
  function setItems(list) { cur.pages[page] = list; }
  function commit(list, before) {
    undo.push(before || items()); if (undo.length > 100) undo.shift();
    redo = []; setItems(list); touch(); refresh();
  }
  function showPage(n) { endText(); page = n; undo = []; redo = []; view = { x: 0, y: 0, s: 1 }; refresh(); }
  function show(id, title) {
    if (!ready) { wanted = [id, title]; return; }
    endText(); cancelOp();
    if (!boards[id]) boards[id] = { id: id, title: title || id, updated: 0, pages: [[]] };
    else if (title) boards[id].title = title;
    cur = boards[id];
    showPage(0);
  }
  function fillPick() {
    var ids = Object.keys(boards).filter(function (id) { return id !== GENERAL && (id === cur.id || !isEmpty(boards[id])); })
      .sort(function (a, b) { return boards[b].updated - boards[a].updated; });
    var sig = ids.join('|') + '>' + cur.id;
    if (pick.dataset.sig === sig) return;
    pick.dataset.sig = sig; pick.textContent = '';
    [GENERAL].concat(ids).forEach(function (id) {
      var o = document.createElement('option'); o.value = id;
      o.textContent = id === GENERAL ? '📒 General notes' : '❓ ' + boards[id].title;
      pick.appendChild(o);
    });
    pick.value = cur.id;
  }
  function refresh() {
    if (!cur) return;
    fillPick();
    root.style.setProperty('--bd-bg', BG[pref.bg]); root.style.setProperty('--bd-ink', ink());
    root.querySelectorAll('[data-b]').forEach(function (b) {
      var a = b.dataset.b.split(':'), on = null;
      if (a[0] === 'tool') on = pref.tool === a[1];
      else if (a[0] === 'color') on = pref.color === a[1];
      else if (a[0] === 'size') on = pref.size === +a[1];
      else if (a[0] === 'finger') on = pref.finger !== false;
      if (on !== null) { b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }
    });
    el('[data-b="undo"]').disabled = !undo.length; el('[data-b="redo"]').disabled = !redo.length;
    el('[data-b="clear"]').disabled = !items().length;
    el('[data-b="prev"]').disabled = page === 0; el('[data-b="next"]').disabled = page >= cur.pages.length - 1;
    el('[data-b="del"]').disabled = cur.pages.length < 2;
    el('.bd-page').textContent = (page + 1) + ' / ' + cur.pages.length;
    el('.bd-zoom').textContent = Math.round(view.s * 100) + '%';
    live.dataset.tool = pref.tool;
    draw();
  }

  // ------------------------------------------------------------ drawing
  var boxes = new WeakMap(), lines = new WeakMap(), queued = false;
  function textLines(o) {
    var l = lines.get(o); if (l) return l;
    bctx.save(); bctx.setTransform(1, 0, 0, 1, 0, 0); bctx.font = o.z + 'px ' + FONT;
    l = [];
    o.s.split('\n').forEach(function (par) {
      var line = '';
      par.split(/(\s+)/).forEach(function (w) {
        if (bctx.measureText(line + w).width <= o.mw) { line += w; return; }
        if (line.trim()) { l.push(line); line = ''; if (/^\s+$/.test(w)) return; }
        for (var i = 0; i < w.length; i++) { // a single word wider than the block
          if (line && bctx.measureText(line + w[i]).width > o.mw) { l.push(line); line = ''; }
          line += w[i];
        }
      });
      l.push(line);
    });
    l.width = Math.max.apply(null, l.map(function (s) { return bctx.measureText(s).width; }));
    bctx.restore(); lines.set(o, l); return l;
  }
  function box(o) {
    var b = boxes.get(o); if (b) return b;
    if (o.t === 't') { var l = textLines(o); b = [o.x, o.y, o.x + l.width, o.y + l.length * o.z * LINE_H]; }
    else {
      b = [Infinity, Infinity, -Infinity, -Infinity];
      var a = o.pts || o.a, step = o.pts ? 3 : 2, pad = o.w * 1.5 + (o.t === 'arrow' ? 12 : 0);
      for (var i = 0; i < a.length; i += step) { b[0] = Math.min(b[0], a[i]); b[1] = Math.min(b[1], a[i + 1]); b[2] = Math.max(b[2], a[i]); b[3] = Math.max(b[3], a[i + 1]); }
      b = [b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad];
    }
    boxes.set(o, b); return b;
  }
  function paint(c, o) {
    c.strokeStyle = c.fillStyle = col(o.c); c.lineCap = c.lineJoin = 'round'; c.lineWidth = o.w;
    if (o.t === 't') {
      c.font = o.z + 'px ' + FONT; c.textBaseline = 'middle';
      textLines(o).forEach(function (s, i) { c.fillText(s, o.x, o.y + (i + 0.5) * o.z * LINE_H); });
    } else if (o.t === 'p') {
      var p = o.pts, n = p.length, i;
      if (n === 3) { c.globalAlpha = o.h ? 0.35 : 1; c.beginPath(); c.arc(p[0], p[1], o.w / 2, 0, 7); c.fill(); c.globalAlpha = 1; return; }
      if (o.h) {
        c.globalAlpha = 0.35; c.beginPath(); c.moveTo(p[0], p[1]);
        for (i = 3; i < n - 3; i += 3) c.quadraticCurveTo(p[i], p[i + 1], (p[i] + p[i + 3]) / 2, (p[i + 1] + p[i + 4]) / 2);
        c.lineTo(p[n - 3], p[n - 2]); c.stroke(); c.globalAlpha = 1; return;
      }
      var x = p[0], y = p[1];
      for (i = 3; i < n; i += 3) { // one curve per point so that the width can follow pen pressure
        var last = i === n - 3, mx = last ? p[i] : (p[i] + p[i + 3]) / 2, my = last ? p[i + 1] : (p[i + 1] + p[i + 4]) / 2;
        c.lineWidth = o.w * (0.4 + 1.2 * p[i + 2]);
        c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(p[i], p[i + 1], mx, my); c.stroke();
        x = mx; y = my;
      }
    } else {
      var a = o.a; c.beginPath();
      if (o.t === 'rect') c.rect(Math.min(a[0], a[2]), Math.min(a[1], a[3]), Math.abs(a[2] - a[0]), Math.abs(a[3] - a[1]));
      else if (o.t === 'oval') c.ellipse((a[0] + a[2]) / 2, (a[1] + a[3]) / 2, Math.abs(a[2] - a[0]) / 2, Math.abs(a[3] - a[1]) / 2, 0, 0, 7);
      else {
        c.moveTo(a[0], a[1]); c.lineTo(a[2], a[3]);
        if (o.t === 'arrow') {
          var g = Math.atan2(a[3] - a[1], a[2] - a[0]), r = 10 + o.w * 1.5;
          c.moveTo(a[2] - r * Math.cos(g - 0.45), a[3] - r * Math.sin(g - 0.45)); c.lineTo(a[2], a[3]); c.lineTo(a[2] - r * Math.cos(g + 0.45), a[3] - r * Math.sin(g + 0.45));
        }
      }
      c.stroke();
    }
  }
  function world(c) { c.setTransform(dpr * view.s, 0, 0, dpr * view.s, -view.x * view.s * dpr, -view.y * view.s * dpr); }
  function rule(c) {
    if (pref.rule === 'plain') return;
    var step = 28 * view.s; while (step < 14) step *= 2;
    c.fillStyle = pref.bg === 'white' ? 'rgba(40,60,120,.13)' : 'rgba(255,255,255,.11)';
    var m = function (v) { return ((-v * view.s) % step + step) % step; };
    for (var y = m(view.y); y < H; y += step) c.fillRect(0, Math.round(y), W, 1);
    if (pref.rule === 'grid') for (var x = m(view.x); x < W; x += step) c.fillRect(Math.round(x), 0, 1, H);
  }
  function drawNow() {
    queued = false;
    if (!cur || !W) return;
    bctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    bctx.fillStyle = BG[pref.bg]; bctx.fillRect(0, 0, W, H); rule(bctx);
    world(bctx);
    var x1 = view.x + W / view.s, y1 = view.y + H / view.s;
    items().forEach(function (o) {
      if (o === hidden) return;
      var b = box(o);
      if (b[2] >= view.x && b[0] <= x1 && b[3] >= view.y && b[1] <= y1) paint(bctx, o);
    });
    if (!items().length && !editor && !op) {
      bctx.setTransform(dpr, 0, 0, dpr, 0, 0); bctx.fillStyle = pref.bg === 'white' ? '#8a93ad' : 'rgba(255,255,255,.5)';
      bctx.font = '14px ' + FONT; bctx.textAlign = 'center'; bctx.textBaseline = 'middle';
      bctx.fillText(W < 520 ? 'Write here, or pick T and tap to type' : 'Write here with a pen, finger or mouse, or press T and click to type', W / 2, H / 2); bctx.textAlign = 'left';
    }
  }
  function draw() { if (!queued) { queued = true; requestAnimationFrame(drawNow); } }
  function wipeLive() { lctx.setTransform(1, 0, 0, 1, 0, 0); lctx.clearRect(0, 0, live.width, live.height); }
  function drawLive(o) { wipeLive(); world(lctx); paint(lctx, o); }

  // ------------------------------------------------------------ hit testing
  function segDist(px, py, x1, y1, x2, y2) {
    var dx = x2 - x1, dy = y2 - y1, l = dx * dx + dy * dy, t = l ? Math.max(0, Math.min(1, ((px - x1) * dx + (py - y1) * dy) / l)) : 0;
    return Math.hypot(px - x1 - t * dx, py - y1 - t * dy);
  }
  function hit(o, x, y, r) {
    var b = box(o), i;
    if (x < b[0] - r || x > b[2] + r || y < b[1] - r || y > b[3] + r) return false;
    if (o.t === 't') return true;
    r += o.w / 2;
    if (o.t === 'p') {
      var p = o.pts;
      if (p.length === 3) return Math.hypot(x - p[0], y - p[1]) <= r;
      for (i = 3; i < p.length; i += 3) if (segDist(x, y, p[i - 3], p[i - 2], p[i], p[i + 1]) <= r) return true;
      return false;
    }
    var a = o.a;
    if (o.t === 'rect') return segDist(x, y, a[0], a[1], a[2], a[1]) <= r || segDist(x, y, a[2], a[1], a[2], a[3]) <= r || segDist(x, y, a[2], a[3], a[0], a[3]) <= r || segDist(x, y, a[0], a[3], a[0], a[1]) <= r;
    if (o.t === 'oval') {
      var rx = Math.abs(a[2] - a[0]) / 2 || 1, ry = Math.abs(a[3] - a[1]) / 2 || 1, d = Math.hypot((x - (a[0] + a[2]) / 2) / rx, (y - (a[1] + a[3]) / 2) / ry);
      return Math.abs(d - 1) * Math.min(rx, ry) <= r;
    }
    return segDist(x, y, a[0], a[1], a[2], a[3]) <= r;
  }
  function topHit(x, y, r, only) {
    for (var l = items(), i = l.length - 1; i >= 0; i--) if ((!only || l[i].t === only) && hit(l[i], x, y, r)) return l[i];
    return null;
  }
  function shifted(o, dx, dy) {
    var c = Object.assign({}, o);
    if (o.t === 't') { c.x += dx; c.y += dy; }
    else if (o.pts) c.pts = o.pts.map(function (v, i) { return i % 3 === 0 ? v + dx : i % 3 === 1 ? v + dy : v; });
    else c.a = [o.a[0] + dx, o.a[1] + dy, o.a[2] + dx, o.a[3] + dy];
    return c;
  }

  // ------------------------------------------------------------ pointer input
  var op = null, hidden = null, touches = {}, pinch = null, justClosed = false;
  var r1 = function (v) { return Math.round(v * 10) / 10; };
  function pt(e) { var r = live.getBoundingClientRect(); return { sx: e.clientX - r.left, sy: e.clientY - r.top, x: (e.clientX - r.left) / view.s + view.x, y: (e.clientY - r.top) / view.s + view.y }; }
  function cancelOp() {
    if (!op) return;
    if (op.kind === 'erase') setItems(op.before);
    op = null; hidden = null; wipeLive(); draw();
  }
  function touchList() { return Object.keys(touches).map(function (k) { return touches[k]; }); }

  live.addEventListener('pointerdown', function (e) {
    if (!ready) return;
    justClosed = endText();
    var p = pt(e), tool = pref.tool;
    if (e.pointerType === 'pen') {
      if (pref.finger === null) { pref.finger = false; savePref(); refresh(); } // first pen contact: fingers and palm stop drawing
      if (op) cancelOp();
      pinch = null; touches = {};
      if (e.button === 5 || e.buttons & 32) tool = 'erase'; // the eraser end of the pen
    } else if (e.pointerType === 'touch') {
      if (op && op.pen) return; // palm resting while the pen writes
      touches[e.pointerId] = p;
      var t = touchList();
      if (t.length === 2) {
        cancelOp(); justClosed = true;
        pinch = { d: Math.hypot(t[0].sx - t[1].sx, t[0].sy - t[1].sy) || 1, s: view.s, wx: (t[0].x + t[1].x) / 2, wy: (t[0].y + t[1].y) / 2 };
      }
      if (t.length > 1) return;
      if (pref.finger === false && tool !== 'text' && tool !== 'move') tool = 'pan';
    } else if (e.button === 1) { e.preventDefault(); tool = 'pan'; }
    else if (e.button !== 0) return;
    if (op || tool === 'text') return; // text opens on click, once focus has settled
    try { live.setPointerCapture(e.pointerId); } catch (x) { }
    op = { id: e.pointerId, pen: e.pointerType === 'pen', kind: tool, sx: p.sx, sy: p.sy, x: p.x, y: p.y, vx: view.x, vy: view.y };
    if (!items().length) draw(); // take the hint away
    var w = WIDTHS[pref.size];
    if (tool === 'pen' || tool === 'mark') {
      op.kind = 'draw';
      op.item = { t: 'p', c: pref.color, w: tool === 'mark' ? w * 6 : w, pts: [r1(p.x), r1(p.y), press(e)] };
      if (tool === 'mark') op.item.h = 1;
      drawLive(op.item);
    } else if (tool === 'erase') { op.kind = 'erase'; op.before = items(); eraseAt(p.x, p.y); }
    else if (tool === 'move') {
      var o = topHit(p.x, p.y, 8 / view.s);
      if (o) { op.kind = 'drag'; op.src = op.item = o; hidden = o; drawLive(o); draw(); } else op.kind = 'pan';
    } else if (tool !== 'pan') { op.kind = 'shape'; op.item = { t: tool, c: pref.color, w: w, a: [r1(p.x), r1(p.y), r1(p.x), r1(p.y)] }; }
  });
  function press(e) { return e.pointerType === 'pen' && e.pressure ? Math.round(e.pressure * 100) / 100 : 0.5; }
  function eraseAt(x, y) {
    var r = (8 + pref.size * 8) / view.s, l = items(), keep = l.filter(function (o) { return !hit(o, x, y, r); });
    if (keep.length !== l.length) { setItems(keep); draw(); }
  }
  live.addEventListener('pointermove', function (e) {
    var p = pt(e);
    if (e.pointerType === 'touch' && touches[e.pointerId]) {
      touches[e.pointerId] = p;
      if (pinch) {
        var t = touchList(); if (t.length < 2) return;
        view.s = zoomClamp(pinch.s * Math.hypot(t[0].sx - t[1].sx, t[0].sy - t[1].sy) / pinch.d);
        view.x = pinch.wx - (t[0].sx + t[1].sx) / 2 / view.s; view.y = pinch.wy - (t[0].sy + t[1].sy) / 2 / view.s;
        refresh(); return;
      }
    }
    if (!op || op.id !== e.pointerId) return;
    if (op.kind === 'draw') {
      var ev = e.getCoalescedEvents ? e.getCoalescedEvents() : [], a = op.item.pts;
      (ev.length ? ev : [e]).forEach(function (c) {
        var q = pt(c), n = a.length;
        if (Math.hypot(q.x - a[n - 3], q.y - a[n - 2]) * view.s >= 1.2) a.push(r1(q.x), r1(q.y), press(c));
      });
      drawLive(op.item);
    } else if (op.kind === 'erase') {
      var d = Math.hypot(p.x - op.x, p.y - op.y), n = Math.ceil(d * view.s / 6) || 1;
      for (var i = 1; i <= n; i++) eraseAt(op.x + (p.x - op.x) * i / n, op.y + (p.y - op.y) * i / n);
      op.x = p.x; op.y = p.y;
    } else if (op.kind === 'drag') { op.item = shifted(op.src, p.x - op.x, p.y - op.y); op.moved = true; drawLive(op.item); }
    else if (op.kind === 'pan') { view.x = op.vx - (p.sx - op.sx) / view.s; view.y = op.vy - (p.sy - op.sy) / view.s; draw(); }
    else if (op.kind === 'shape') { op.item.a = [op.item.a[0], op.item.a[1], r1(p.x), r1(p.y)]; boxes.delete(op.item); drawLive(op.item); }
  });
  function up(e) {
    delete touches[e.pointerId];
    if (pinch && touchList().length < 2) pinch = null;
    if (!op || op.id !== e.pointerId) return;
    if (e.type === 'pointercancel') { cancelOp(); return; }
    var o = op; op = null; hidden = null; wipeLive();
    if (o.kind === 'draw') commit(items().concat(o.item));
    else if (o.kind === 'shape') { var a = o.item.a; if (Math.hypot(a[2] - a[0], a[3] - a[1]) * view.s > 4) commit(items().concat(o.item)); }
    else if (o.kind === 'erase') { if (items() !== o.before) commit(items(), o.before); }
    else if (o.kind === 'drag' && o.moved) commit(items().map(function (i) { return i === o.src ? o.item : i; }));
    draw();
  }
  live.addEventListener('pointerup', up);
  live.addEventListener('pointercancel', up);
  live.addEventListener('contextmenu', function (e) { e.preventDefault(); });
  function zoomClamp(s) { return Math.max(0.2, Math.min(5, s)); }
  function zoomAt(s, sx, sy) { s = zoomClamp(s); view.x += sx / view.s - sx / s; view.y += sy / view.s - sy / s; view.s = s; refresh(); }
  live.addEventListener('wheel', function (e) {
    e.preventDefault(); endText();
    if (op || !ready) return;
    var p = pt(e), m = e.deltaMode ? 20 : 1;
    if (e.ctrlKey) zoomAt(view.s * Math.exp(-e.deltaY * m * 0.002), p.sx, p.sy);
    else { view.x += (e.shiftKey ? e.deltaY : e.deltaX) * m / view.s; view.y += (e.shiftKey ? 0 : e.deltaY) * m / view.s; draw(); }
  }, { passive: false });

  // ------------------------------------------------------------ typed text
  var editor = null;
  live.addEventListener('click', function (e) {
    if (!ready || pref.tool !== 'text' || justClosed) { justClosed = false; return; }
    var p = pt(e), o = topHit(p.x, p.y, 2 / view.s, 't'), z = TEXT[pref.size];
    startText(o || { t: 't', c: pref.color, z: z, x: r1(p.x), y: r1(p.y - z * LINE_H / 2), mw: Math.round(Math.max(160, (W - p.sx) / view.s - 16)), s: '' }, !!o);
  });
  function startText(o, exists) {
    var ta = document.createElement('textarea');
    ta.className = 'bd-text'; ta.value = o.s; ta.spellcheck = false; ta.setAttribute('aria-label', 'Text on the board');
    ta.style.cssText = 'left:' + (o.x - view.x) * view.s + 'px;top:' + (o.y - view.y) * view.s + 'px;width:' + (o.mw * view.s + 2) + 'px;color:' + col(o.c) + ';font:' + o.z * view.s + 'px/' + LINE_H + ' ' + FONT;
    stage.appendChild(ta);
    editor = { ta: ta, item: o, exists: exists };
    if (exists) hidden = o;
    function grow() { ta.style.height = '0'; ta.style.height = ta.scrollHeight + 'px'; }
    ta.addEventListener('input', grow);
    ta.addEventListener('keydown', function (e) { e.stopPropagation(); if (e.key === 'Escape' || (e.key === 'Enter' && (e.ctrlKey || e.metaKey))) { e.preventDefault(); endText(); } });
    ta.addEventListener('blur', function () { endText(); });
    grow(); ta.focus(); draw();
  }
  function endText() {
    if (!editor) return false;
    var ed = editor, s = ed.ta.value.replace(/\s+$/, ''); editor = null; hidden = null;
    ed.ta.remove();
    if (ed.exists) {
      if (s !== ed.item.s) commit(s ? items().map(function (i) { return i === ed.item ? Object.assign({}, ed.item, { s: s }) : i; }) : items().filter(function (i) { return i !== ed.item; }));
    } else if (s) commit(items().concat(Object.assign({}, ed.item, { s: s })));
    draw(); return true;
  }
  function template(key) {
    var parts = TEMPLATES[key][1], cols = W / view.s > 760 ? parts.length : 2, gap = 24;
    var bottom = items().reduce(function (m, o) { return Math.max(m, box(o)[3]); }, 0);
    var cw = Math.max(150, Math.min(300, (W / view.s - gap * (cols + 1)) / cols)), y0 = items().length ? bottom + 40 : 24, add = [], rowH = 0;
    parts.forEach(function (s, i) {
      if (i && i % cols === 0) { y0 += rowH + 90; rowH = 0; }
      var o = { t: 't', c: 'ink', z: 16, x: gap + (i % cols) * (cw + gap), y: y0, mw: cw, s: s.replace(/\s+$/, '') };
      rowH = Math.max(rowH, box(o)[3] - o.y); add.push(o);
    });
    view.x = 0; view.y = Math.max(0, add[0].y - 24);
    commit(items().concat(add));
  }

  // ------------------------------------------------------------ toolbar
  function png() {
    var l = items(); if (!l.length) { setStatus('This page is empty'); return; }
    var b = l.map(box).reduce(function (a, c) { return [Math.min(a[0], c[0]), Math.min(a[1], c[1]), Math.max(a[2], c[2]), Math.max(a[3], c[3])]; });
    var pad = 24, w = b[2] - b[0] + pad * 2, h = b[3] - b[1] + pad * 2, s = Math.min(2, 8000 / Math.max(w, h));
    var c = document.createElement('canvas'); c.width = Math.ceil(w * s); c.height = Math.ceil(h * s);
    var x = c.getContext('2d'); x.fillStyle = BG[pref.bg]; x.fillRect(0, 0, c.width, c.height);
    x.setTransform(s, 0, 0, s, (pad - b[0]) * s, (pad - b[1]) * s);
    l.forEach(function (o) { paint(x, o); });
    c.toBlob(function (blob) { download(blob, (cur.id === GENERAL ? 'general-notes' : cur.title.toLowerCase().replace(/[^a-z0-9]+/g, '-').slice(0, 50)) + '-page-' + (page + 1) + '.png'); });
  }
  function download(blob, name) {
    var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 5000);
  }
  function step(from, to) { if (!from.length || op) return; to.push(items()); setItems(from.pop()); touch(); refresh(); }
  var cycle = function (list, v) { return list[(list.indexOf(v) + 1) % list.length]; };
  root.addEventListener('click', function (e) {
    var b = e.target.closest('[data-b]'); if (!b) return;
    var a = b.dataset.b.split(':'), v = a[1];
    if (a[0] === 'close') { toggle(false); return; }
    if (a[0] === 'full') { full(); return; }
    if (!ready) return;
    endText();
    switch (a[0]) {
      case 'tool': pref.tool = v; break;
      case 'color': pref.color = v; if (pref.tool === 'erase' || pref.tool === 'move') pref.tool = 'pen'; break;
      case 'size': pref.size = +v; break;
      case 'undo': step(undo, redo); break;
      case 'redo': step(redo, undo); break;
      case 'clear': commit([]); break;
      case 'prev': showPage(page - 1); break;
      case 'next': showPage(page + 1); break;
      case 'add': cur.pages.splice(page + 1, 0, []); touch(); showPage(page + 1); break;
      case 'del':
        if (items().length && !confirm('Delete page ' + (page + 1) + '? This cannot be undone.')) return;
        cur.pages.splice(page, 1); touch(); showPage(Math.max(0, page - 1)); break;
      case 'in': zoomAt(view.s * 1.25, W / 2, H / 2); break;
      case 'out': zoomAt(view.s / 1.25, W / 2, H / 2); break;
      case 'zoom0': view = { x: 0, y: 0, s: 1 }; break;
      case 'bg': pref.bg = cycle(['white', 'black', 'green'], pref.bg); break;
      case 'rule': pref.rule = cycle(['grid', 'lines', 'plain'], pref.rule); break;
      case 'finger': pref.finger = pref.finger === false; break;
      case 'png': png(); break;
    }
    savePref(); refresh();
  });
  pick.addEventListener('change', function () { show(pick.value); });
  el('.bd-tpl').addEventListener('change', function () { var v = this.value; this.value = ''; if (v && ready) { endText(); template(v); } });

  // ------------------------------------------------------------ open, close, stretch
  function topH() { return parseInt(getComputedStyle(document.documentElement).getPropertyValue('--top-h'), 10) || 60; }
  var quiet = false; // the landing page keeps the board closed until it is asked for
  function isOpen() { return pref.open && !quiet; }
  function layout() {
    var max = window.innerHeight - topH(), h = Math.round(Math.min(max, Math.max(Math.min(MIN_H, max), pref.h * window.innerHeight)));
    root.hidden = !isOpen(); fab.hidden = isOpen();
    document.body.classList.toggle('board-open', isOpen());
    document.documentElement.style.setProperty('--board-h', isOpen() ? h + 'px' : '0px');
    grip.setAttribute('aria-valuenow', Math.round(100 * h / window.innerHeight));
    if (!isOpen()) return;
    var r = stage.getBoundingClientRect(), d = window.devicePixelRatio || 1;
    if (r.width === W && r.height === H && d === dpr) return;
    W = r.width; H = r.height; dpr = d;
    [base, live].forEach(function (c) { c.width = Math.round(W * dpr); c.height = Math.round(H * dpr); });
    drawNow();
  }
  function toggle(on) { endText(); cancelOp(); pref.open = on === undefined ? !isOpen() : on; quiet = false; savePref(); layout(); if (pref.open) refresh(); }
  function full() { endText(); pref.h = pref.h > 0.8 ? 0.5 : 1; savePref(); layout(); }
  fab.addEventListener('click', function () { toggle(true); });
  grip.addEventListener('pointerdown', function (e) {
    if (e.button) return;
    e.preventDefault(); endText(); grip.setPointerCapture(e.pointerId);
    var off = e.clientY - root.getBoundingClientRect().top;
    function mv(ev) { pref.h = Math.max(MIN_H, window.innerHeight - ev.clientY + off) / window.innerHeight; layout(); }
    function end() { grip.removeEventListener('pointermove', mv); grip.removeEventListener('pointerup', end); grip.removeEventListener('pointercancel', end); pref.h = Math.min(1, pref.h); savePref(); }
    grip.addEventListener('pointermove', mv); grip.addEventListener('pointerup', end); grip.addEventListener('pointercancel', end);
  });
  grip.addEventListener('dblclick', full);
  grip.addEventListener('keydown', function (e) {
    var d = { ArrowUp: 0.05, ArrowDown: -0.05 }[e.key]; if (!d) return;
    e.preventDefault(); pref.h = Math.max(MIN_H / window.innerHeight, Math.min(1, pref.h + d)); savePref(); layout();
  });
  window.addEventListener('resize', layout);
  document.addEventListener('keydown', function (e) {
    if (/input|textarea|select/i.test(document.activeElement.tagName)) return;
    var c = e.ctrlKey || e.metaKey, key = e.key.toLowerCase();
    if (!c && !e.altKey && key === 'b') { toggle(); return; }
    if (!isOpen() || !ready) return;
    if (c && key === 'z') { e.preventDefault(); if (e.shiftKey) step(redo, undo); else step(undo, redo); }
    else if (c && key === 'y') { e.preventDefault(); step(redo, undo); }
    else if (!c && !e.altKey && { t: 1, p: 1, e: 1 }[key]) { pref.tool = { t: 'text', p: 'pen', e: 'erase' }[key]; savePref(); refresh(); }
  });
  function leaving() { endText(); flush(); }
  document.addEventListener('visibilitychange', function () { if (document.hidden) leaving(); });
  window.addEventListener('pagehide', leaving);

  // ------------------------------------------------------------ start
  function start(list) {
    list.forEach(function (r) { r = cleanRec(r); if (r) boards[r.id] = r; });
    if (!boards[GENERAL]) boards[GENERAL] = { id: GENERAL, title: 'General notes', updated: 0, pages: [[]] };
    ready = true;
    if (wanted) show(wanted[0], wanted[1]); else show(GENERAL);
  }
  function startLocal() { var all = {}; db = null; try { all = JSON.parse(localStorage.getItem(LS_KEY) || '{}') || {}; } catch (e) { } start(Object.keys(all).map(function (id) { return all[id]; })); }
  layout();
  openDB(function (d) {
    db = d;
    if (!db) { startLocal(); return; }
    var rq = db.transaction('boards').objectStore('boards').getAll();
    rq.onsuccess = function () { start(rq.result); };
    rq.onerror = startLocal;
  });

  window.NotesBoard = {
    open: function () { toggle(true); },
    // true hides the board without changing the saved open/closed choice
    quiet: function (on) { if (quiet === on) return; endText(); cancelOp(); quiet = on; layout(); if (isOpen()) refresh(); },
    // open the board that belongs to a question
    write: function (q) { if (!isOpen()) toggle(true); show('q:' + q.id, q.q); },
    // practice moved to another question: switch too, but only if the board is already open
    follow: function (q) { if (isOpen()) show('q:' + q.id, q.q); },
    has: function (id) { return !!(boards['q:' + id] && !isEmpty(boards['q:' + id])); },
    download: download,
    exportAll: function () { endText(); return Object.keys(boards).map(function (id) { return boards[id]; }).filter(function (r) { return !isEmpty(r); }); },
    // newer version of each board wins
    importAll: function (list) {
      endText();
      var n = 0;
      (Array.isArray(list) ? list : []).forEach(function (r) {
        r = cleanRec(r);
        if (!r || (boards[r.id] && !isEmpty(boards[r.id]) && boards[r.id].updated >= r.updated)) return;
        boards[r.id] = r; dirty[r.id] = 1; n++;
      });
      flush(); show(cur.id); return n;
    }
  };
})();
