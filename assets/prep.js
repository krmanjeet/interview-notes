/* Interview preparation: daily practice with spaced repetition, timed mock interviews,
   and a plan page (interview date, daily goal, weak topics, backup). app.js calls init/view/leave. */
(function () {
  'use strict';
  var KEY = 'notes-prep', DAY = 864e5;
  var app, main, esc;
  var RATE = ['Forgot', 'Hard', 'Good', 'Easy'];
  var data;
  function clean(d) {
    d = d && typeof d === 'object' ? d : {};
    var out = { srs: {}, days: {}, date: /^\d{4}-\d\d-\d\d$/.test(d.date) ? d.date : '', goal: Math.max(1, Math.min(200, Math.round(+d.goal) || 10)), mocks: [] };
    var n = function (v) { v = Number(v); return isFinite(v) ? v : 0; };
    Object.keys(d.srs || {}).forEach(function (id) { var c = d.srs[id]; if (c) out.srs[id] = { due: n(c.due), i: n(c.i), e: n(c.e) || 2.3, r: Math.max(0, Math.min(3, Math.round(n(c.r)))) }; });
    Object.keys(d.days || {}).forEach(function (k) { if (/^\d+$/.test(k)) out.days[k] = n(d.days[k]); });
    if (Array.isArray(d.mocks)) out.mocks = d.mocks.slice(-20).map(function (m) { return { at: n(m.at), n: n(m.n), score: n(m.score), secs: n(m.secs) }; });
    return out;
  }
  try { data = clean(JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (e) { data = clean({}); }
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(data)); } catch (e) { alert('Your practice progress could not be saved: browser storage is full or blocked.'); }
    badge();
  }

  // ------------------------------------------------------------ dates and scheduling
  function today() { var d = new Date(); return Math.floor((d.getTime() - d.getTimezoneOffset() * 60000) / DAY); }
  function interviewDay() { return data.date ? Math.floor(Date.parse(data.date + 'T00:00:00Z') / DAY) : null; }
  function nextInterval(c, r) {
    if (r === 0) return 0;
    var i = c ? c.i : 0, e = c ? c.e : 2.3;
    var n = r === 1 ? Math.max(1, i * 1.2) : r === 2 ? (i ? Math.max(i + 1, i * e) : 2) : (i ? Math.max(i + 2, i * e * 1.4) : 5);
    n = Math.min(180, Math.round(n));
    var left = interviewDay() === null ? 0 : interviewDay() - today();
    if (left > 1) n = Math.min(n, left - 1); // always see it once more before the interview
    return n;
  }
  function rate(id, r) {
    var c = data.srs[id], i = nextInterval(c, r), e = c ? c.e : 2.3;
    data.srs[id] = { due: today() + i, i: i, e: Math.max(1.4, Math.min(3, e + [-0.2, -0.1, 0, 0.1][r])), r: r };
    data.days[today()] = (data.days[today()] || 0) + 1;
    save();
  }
  function dueList(topic) {
    var t = today();
    return Object.keys(data.srs).filter(function (id) { var q = app.BYID[id]; return q && data.srs[id].due <= t && (!topic || q.t === topic); })
      .sort(function (a, b) { return data.srs[a].due - data.srs[b].due || data.srs[a].r - data.srs[b].r; });
  }
  function streak() {
    var d = today(), n = 0;
    if (!data.days[d]) d--; // today is still open
    while (data.days[d]) { n++; d--; }
    return n;
  }
  function shuffle(a) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function plural(n, w) { return n + ' ' + w + (n === 1 ? '' : 's'); }
  function badge() { var n = app ? dueList().length : 0; var el = document.getElementById('dueCount'); if (el) el.textContent = n || ''; }

  function head(ico, title, sub) { return '<div class="page-head"><div class="page-ico">' + ico + '</div><div><h1>' + title + '</h1><p>' + sub + '</p></div></div>'; }
  function b(act, label, cls) { return '<button type="button" class="' + (cls || 'btn secondary') + '" data-prep="' + act + '">' + label + '</button>'; }
  function rateRow(id) {
    return '<div class="rate-row" hidden><p class="result-note">How well did you answer? (keys 1 to 4)</p>' + RATE.map(function (l, r) {
      var i = nextInterval(data.srs[id], r);
      return b('rate:' + r, '<b>' + l + '</b><small>' + (i ? 'in ' + plural(i, 'day') : 'again today') + '</small>', 'rate r' + r);
    }).join('') + '</div>';
  }
  function questionBlock(q, n) {
    return '<div class="qlist hide-snip">' + app.cardHTML(q, n, { showTopic: true }) + '</div>' +
      '<div class="quiz-actions">' + b('write', '✍️ Write my answer') + b('reveal', 'Show answer', 'btn') + b('skip', 'Skip →') + '</div>' + rateRow(q.id);
  }

  // ------------------------------------------------------------ daily practice
  var ses = null;
  function startPractice(topic, extra) {
    var due = dueList(topic), left = extra ? 10 : Math.max(0, data.goal - (data.days[today()] || 0) - due.length);
    var fresh = app.Q.filter(function (q) { return q.k === 'q' && !data.srs[q.id] && (!topic || q.t === topic); }).map(function (q) { return q.id; });
    ses = { topic: topic, queue: due.concat(shuffle(fresh).slice(0, left)), done: 0 };
  }
  function viewPractice(topic) {
    if (!app.TOPIC[topic]) topic = '';
    if (!ses || ses.topic !== topic || !ses.queue.length) startPractice(topic);
    drawPractice();
  }
  function drawPractice() {
    var done = data.days[today()] || 0, q = app.BYID[ses.queue[0]];
    var h = '<div class="quiz">' + head('🧠', 'Daily practice', 'Answer first, then check. Questions you forget come back today, and the ones you know come back later.') +
      '<div class="goal"><span>' + done + ' of ' + data.goal + ' today</span><span class="bar-track"><i style="width:' + Math.min(100, 100 * done / data.goal) + '%;background:var(--good)"></i></span><span>' + (q ? ses.queue.length + ' left in this round' : '') + '</span></div>' +
      '<div class="toolbar"><select class="prep-in" data-topic aria-label="Topic"><option value="">All topics</option>' + app.TOPICS.map(function (t) { return '<option value="' + t.slug + '"' + (t.slug === ses.topic ? ' selected' : '') + '>' + esc(t.name) + '</option>'; }).join('') + '</select></div>';
    if (q) h += questionBlock(q, ses.done + 1);
    else h += '<div class="panel"><h2>Nothing left for now 🎉</h2><p class="sub">You have no questions due' + (ses.topic ? ' in this topic' : '') + '. You can stop here or go further.</p><div class="quiz-actions">' + b('more', '10 more questions', 'btn') + '<a class="btn secondary" href="#/mock">⏱️ Mock interview</a></div></div>';
    main.innerHTML = h + '</div>';
    if (q && window.NotesBoard) window.NotesBoard.follow(q);
  }

  // ------------------------------------------------------------ mock interview
  var mock = null, tick = null, setup = { topics: {}, n: 10, min: 3 };
  function viewMock() { if (!mock) drawSetup(); else if (mock.end) drawReport(); else { mock.t0 = Date.now(); drawMock(); } }
  function chips(name, list, val, unit) { return list.map(function (v) { return '<button type="button" class="chip' + (v === val ? ' on' : '') + '" data-prep="' + name + ':' + v + '">' + v + unit + '</button>'; }).join(''); }
  function drawSetup() {
    var any = Object.keys(setup.topics).length;
    main.innerHTML = '<div class="quiz">' + head('⏱️', 'Mock interview', 'Random questions against the clock. Say or write each answer, rate yourself, and get a report of weak spots.') +
      '<div class="panel"><h2>Topics</h2><div class="toolbar"><button type="button" class="chip' + (any ? '' : ' on') + '" data-prep="mt:">All topics</button>' +
      app.TOPICS.map(function (t) { return '<button type="button" class="chip' + (setup.topics[t.slug] ? ' on' : '') + '" data-prep="mt:' + t.slug + '">' + t.icon + ' ' + esc(t.name) + '</button>'; }).join('') + '</div>' +
      '<h2>Questions</h2><div class="toolbar">' + chips('mn', [5, 10, 15, 20], setup.n, '') + '</div>' +
      '<h2>Time for each question</h2><div class="toolbar">' + chips('mm', [1, 2, 3, 5, 10], setup.min, ' min') + '</div>' +
      b('mstart', 'Start interview', 'btn') + '</div></div>';
  }
  function startMock() {
    var any = Object.keys(setup.topics).length;
    var pool = shuffle(app.Q.filter(function (q) { return q.k === 'q' && (!any || setup.topics[q.t]); }));
    // take topics in turn so that a big topic does not fill the whole interview
    var by = {}, order = [], pick = [];
    pool.forEach(function (q) { if (!by[q.t]) { by[q.t] = []; order.push(q.t); } by[q.t].push(q.id); });
    while (pick.length < setup.n && order.length) order = order.filter(function (t) { if (pick.length < setup.n) pick.push(by[t].pop()); return by[t].length; });
    if (!pick.length) return;
    mock = { ids: shuffle(pick), at: 0, res: [], used: 0, t0: Date.now(), limit: setup.min * 60 };
    drawMock(); window.scrollTo(0, 0);
  }
  function used() { return Math.floor((mock.used + Date.now() - mock.t0) / 1000); }
  function clock(s) { var a = Math.abs(s); return Math.floor(a / 60) + ':' + ('0' + a % 60).slice(-2); }
  function showClock() {
    var el = document.getElementById('mockClock'); if (!el || !mock) return;
    var left = mock.limit - used();
    el.textContent = (left < 0 ? '+' : '') + clock(left); el.className = 'mock-clock' + (left <= 0 ? ' over' : left <= 30 ? ' low' : '');
    el.title = left < 0 ? 'Over time' : 'Time left';
  }
  function drawMock() {
    var q = app.BYID[mock.ids[mock.at]];
    main.innerHTML = '<div class="quiz"><div class="mock-top"><b>Question ' + (mock.at + 1) + ' of ' + mock.ids.length + '</b><span id="mockClock" role="timer"></span>' + b('mend', 'End interview', 'small-btn') + '</div>' + questionBlock(q, mock.at + 1) + '</div>';
    clearInterval(tick); tick = setInterval(showClock, 500); showClock();
    if (window.NotesBoard) window.NotesBoard.follow(q);
  }
  function answerMock(r) {
    var id = mock.ids[mock.at];
    mock.res.push({ id: id, r: r, secs: used() });
    if (r >= 0) rate(id, r);
    mock.at++; mock.used = 0; mock.t0 = Date.now();
    if (mock.at < mock.ids.length) { drawMock(); window.scrollTo(0, 0); } else finishMock();
  }
  function finishMock() {
    clearInterval(tick);
    if (!mock.res.length) { mock = null; drawSetup(); return; }
    var pts = 0, secs = 0;
    mock.res.forEach(function (x) { pts += Math.max(0, x.r); secs += x.secs; });
    mock.score = Math.round(100 * pts / (3 * mock.res.length)); mock.secs = secs; mock.end = 1;
    data.mocks.push({ at: Date.now(), n: mock.res.length, score: mock.score, secs: secs }); data.mocks = data.mocks.slice(-20); save();
    drawReport(); window.scrollTo(0, 0);
  }
  function drawReport() {
    var by = {};
    mock.res.forEach(function (x) { var t = app.BYID[x.id].t, o = by[t] = by[t] || { n: 0, p: 0 }; o.n++; o.p += Math.max(0, x.r); });
    main.innerHTML = '<div class="quiz">' + head('📋', 'Interview report', 'Scores come from your own ratings; a skipped question counts as zero. Everything you rated is now in your daily practice.') +
      '<div class="stats"><div class="stat"><b>' + mock.score + '%</b><span>score</span></div><div class="stat"><b>' + mock.res.length + '</b><span>questions</span></div><div class="stat"><b>' + clock(Math.round(mock.secs / mock.res.length)) + '</b><span>average time</span></div><div class="stat"><b>' + mock.res.filter(function (x) { return x.secs > mock.limit; }).length + '</b><span>over time</span></div></div>' +
      '<div class="panel"><h2>By topic, weakest first</h2><div class="bars">' + bars(by) + '</div></div>' +
      '<div class="panel"><h2>Questions</h2><div class="tbl"><table><tbody>' + mock.res.map(function (x) {
        return '<tr><td><a href="#/q/' + x.id + '">' + esc(app.BYID[x.id].q) + '</a></td><td>' + (x.r < 0 ? 'Skipped' : RATE[x.r]) + '</td><td>' + clock(x.secs) + '</td></tr>';
      }).join('') + '</tbody></table></div></div><div class="quiz-actions">' + b('mnew', 'New interview', 'btn') + '<a class="btn secondary" href="#/prep">My plan</a></div></div>';
  }
  // by: { topic: { n: questions, p: points out of 3 each } }
  function bars(by) {
    return Object.keys(by).map(function (t) { return { t: app.TOPIC[t], n: by[t].n, s: Math.round(100 * by[t].p / (3 * by[t].n)) }; })
      .sort(function (a, c) { return a.s - c.s; }).map(function (r) {
        var c = r.s < 40 ? '#e5484d' : r.s < 70 ? '#f59e0b' : '#10b981';
        return '<a class="bar-row" href="#/practice/' + r.t.slug + '" title="' + plural(r.n, 'question') + '. Click to practise this topic."><span class="bar-name">' + r.t.icon + ' ' + esc(r.t.name) + '</span><span class="bar-track"><i style="width:' + r.s + '%;background:' + c + '"></i></span><span class="bar-val">' + r.s + '%</span></a>';
      }).join('');
  }

  // ------------------------------------------------------------ plan page
  function viewPlan() {
    var left = interviewDay() === null ? null : interviewDay() - today();
    var by = {};
    Object.keys(data.srs).forEach(function (id) { var q = app.BYID[id]; if (!q) return; var o = by[q.t] = by[q.t] || { n: 0, p: 0 }; o.n++; o.p += data.srs[id].r; });
    var when = left === null ? 'not set' : left > 0 ? plural(left, 'day') : left === 0 ? 'today' : 'passed';
    main.innerHTML = head('🎯', 'My plan', 'Set your interview date and a daily goal, then practise a little every day.') +
      '<div class="stats"><div class="stat"><b>' + when + '</b><span>until the interview</span></div><div class="stat"><b>' + (data.days[today()] || 0) + ' / ' + data.goal + '</b><span>answered today</span></div><div class="stat"><b>' + dueList().length + '</b><span>due for review</span></div><div class="stat"><b>' + plural(streak(), 'day') + '</b><span>streak</span></div></div>' +
      '<div class="panel"><div class="prep-form"><label>Interview date <input class="prep-in" type="date" data-set="date" value="' + data.date + '"></label><label>Questions a day <input class="prep-in" type="number" min="1" max="200" data-set="goal" value="' + data.goal + '"></label><a class="btn" href="#/practice">🧠 Start today\'s practice</a><a class="btn secondary" href="#/mock">⏱️ Mock interview</a></div></div>' +
      '<div class="panel"><h2>Topics you have practised, weakest first</h2><p class="sub">Based on your last rating of each question. Click a topic to practise it.</p>' + (Object.keys(by).length ? '<div class="bars">' + bars(by) + '</div>' : '<p>Nothing yet. Your weak topics appear here after your first practice.</p>') + '</div>' +
      (data.mocks.length ? '<div class="panel"><h2>Mock interviews</h2><div class="tbl"><table><thead><tr><th>Date</th><th>Questions</th><th>Score</th><th>Time</th></tr></thead><tbody>' + data.mocks.slice().reverse().map(function (m) { return '<tr><td>' + esc(new Date(m.at).toLocaleString()) + '</td><td>' + m.n + '</td><td>' + m.score + '%</td><td>' + clock(m.secs) + '</td></tr>'; }).join('') + '</tbody></table></div></div>' : '') +
      '<div class="panel"><h2>Backup</h2><p class="sub">Boards and progress are kept only in this browser. Save a backup file to keep them safe or to move them to another device.</p>' + b('export', '⤓ Save backup') + ' ' + b('import', '⤒ Load backup') + '<input type="file" accept=".json,application/json" data-file hidden></div>';
  }
  function exportAll() {
    var out = { app: 'interview-notes', v: 1, revised: app.getRevised(), prep: data, boards: window.NotesBoard.exportAll() };
    window.NotesBoard.download(new Blob([JSON.stringify(out)], { type: 'application/json' }), 'interview-notes-backup-' + new Date().toISOString().slice(0, 10) + '.json');
  }
  function importFile(f) {
    var r = new FileReader();
    r.onload = function () {
      var d; try { d = JSON.parse(r.result); } catch (e) { d = null; }
      if (!d || d.app !== 'interview-notes') { alert('This is not a backup file from Interview Notes.'); return; }
      if (!confirm('Load this backup? It replaces your practice progress and revised marks. For boards, the newer version of each one is kept.')) return;
      data = clean(d.prep); ses = null; save();
      var rev = {}; Object.keys(d.revised || {}).forEach(function (id) { if (app.BYID[id]) rev[id] = 1; });
      app.setRevised(rev);
      var n = window.NotesBoard.importAll(d.boards);
      viewPlan(); alert('Backup loaded. Boards updated: ' + n + '.');
    };
    r.readAsText(f);
  }

  // ------------------------------------------------------------ events
  var view = '';
  function current() { var c = main.querySelector('.qcard'); return c && app.BYID[c.dataset.id]; }
  function doRate(r) {
    if (view === 'mock') { answerMock(r); return; }
    var id = ses.queue.shift(); rate(id, r); ses.done++;
    if (r === 0) ses.queue.splice(Math.min(3, ses.queue.length), 0, id);
    drawPractice(); window.scrollTo(0, 0);
  }
  function act(a, v) {
    if (a === 'reveal') app.toggleCard(main.querySelector('.qcard'), true);
    else if (a === 'write') window.NotesBoard.write(current());
    else if (a === 'rate') doRate(+v);
    else if (a === 'skip') { if (view === 'mock') answerMock(-1); else { ses.queue.shift(); drawPractice(); } }
    else if (a === 'more') { startPractice(ses.topic, true); drawPractice(); }
    else if (a === 'mt') { if (!v) setup.topics = {}; else if (setup.topics[v]) delete setup.topics[v]; else setup.topics[v] = 1; drawSetup(); }
    else if (a === 'mn') { setup.n = +v; drawSetup(); }
    else if (a === 'mm') { setup.min = +v; drawSetup(); }
    else if (a === 'mstart') startMock();
    else if (a === 'mend') finishMock();
    else if (a === 'mnew') { mock = null; drawSetup(); }
    else if (a === 'export') exportAll();
    else if (a === 'import') main.querySelector('[data-file]').click();
  }
  function init(api) {
    app = api; main = api.main; esc = api.esc; badge();
    main.addEventListener('click', function (e) { var t = e.target.closest('[data-prep]'); if (t) { var p = t.dataset.prep.split(':'); act(p[0], p[1]); } });
    main.addEventListener('qopen', function () {
      var r = main.querySelector('.rate-row'), s = main.querySelector('[data-prep="reveal"]');
      if (r) r.hidden = false;
      if (s) s.hidden = true;
    });
    main.addEventListener('change', function (e) {
      var t = e.target;
      if (t.matches('[data-topic]')) location.hash = '#/practice' + (t.value ? '/' + t.value : '');
      else if (t.matches('[data-file]')) { if (t.files[0]) importFile(t.files[0]); t.value = ''; }
      else if (t.dataset.set) { data[t.dataset.set] = t.value; data = clean(data); save(); viewPlan(); }
    });
    document.addEventListener('keydown', function (e) {
      if (!view || e.ctrlKey || e.metaKey || e.altKey || /input|textarea|select/i.test(document.activeElement.tagName)) return;
      var r = main.querySelector('.rate-row');
      if (r && !r.hidden && /^[1-4]$/.test(e.key)) doRate(+e.key - 1);
    });
  }
  window.NotesPrep = {
    init: init,
    // for the landing page; left is null when no date is set or it has passed
    summary: function () {
      var left = interviewDay() === null ? null : interviewDay() - today();
      return { due: dueList().length, streak: streak(), left: left !== null && left >= 0 ? left : null };
    },
    // returns true when the route belongs to this module
    view: function (parts) {
      if (parts[0] === 'practice') { view = 'practice'; viewPractice(parts[1] || ''); }
      else if (parts[0] === 'mock') { view = 'mock'; viewMock(); }
      else if (parts[0] === 'prep') viewPlan();
      else return false;
      return true;
    },
    // called before every page change; the interview clock pauses while another page is open
    leave: function () { if (view === 'mock' && mock && !mock.end) mock.used += Date.now() - mock.t0; clearInterval(tick); view = ''; }
  };
})();
