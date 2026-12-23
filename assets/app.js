(function () {
  'use strict';
  var IDX = window.NOTES_INDEX;
  var Q = IDX.questions;
  var TOPICS = IDX.topics;
  var TOPIC = {};
  TOPICS.forEach(function (t) { TOPIC[t.slug] = t; });
  var BYID = {};
  Q.forEach(function (q, i) {
    q.n = i;
    BYID[q.id] = q;
    q._hay = (q.q + ' ' + q.x + ' ' + (q.sec || '') + ' ' + (TOPIC[q.t] ? TOPIC[q.t].name : '')).toLowerCase();
    q._title = q.q.toLowerCase();
  });
  var byTopic = {};
  Q.forEach(function (q) { (byTopic[q.t] = byTopic[q.t] || []).push(q); });

  var $ = function (s, r) { return (r || document).querySelector(s); };
  var main = $('#main');
  var searchEl = $('#search');
  var state = { filter: 'all', query: '' };

  // ------------------------------------------------------------ storage
  var STAR_KEY = 'notes-revised';
  var revised = {};
  try { revised = JSON.parse(localStorage.getItem(STAR_KEY) || '{}'); } catch (e) { revised = {}; }
  function saveRevised() { localStorage.setItem(STAR_KEY, JSON.stringify(revised)); updateCounts(); }

  // ------------------------------------------------------------ lazy answer loading (works from file://)
  var answers = window.__NOTES_PRE || {};
  var waiting = {};
  window.NOTES_LOAD = function (slug, map) {
    answers[slug] = map;
    (waiting[slug] || []).forEach(function (cb) { cb(map); });
    delete waiting[slug];
  };
  function loadTopic(slug, cb) {
    if (answers[slug]) return cb(answers[slug]);
    if (waiting[slug]) return waiting[slug].push(cb);
    waiting[slug] = [cb];
    var s = document.createElement('script');
    s.src = 'data/a-' + slug + '.js';
    s.onerror = function () { (waiting[slug] || []).forEach(function (f) { f(null); }); delete waiting[slug]; };
    document.body.appendChild(s);
  }

  // ------------------------------------------------------------ helpers
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function tokens(s) { return s.toLowerCase().split(/[^a-z0-9@#+.]+/).filter(function (w) { return w.length > 1 || /\d/.test(w); }); }
  function highlight(text, toks) {
    var h = esc(text);
    if (!toks || !toks.length) return h;
    var re = new RegExp('(' + toks.map(function (t) { return t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }).join('|') + ')', 'gi');
    return h.replace(re, '<mark>$1</mark>');
  }
  function fmtTitle(q) {
    return esc(q.q).replace(/`([^`]+)`/g, '<code>$1</code>');
  }
  function badges(q, showTopic) {
    var b = [];
    if (showTopic && TOPIC[q.t]) b.push('<span class="badge topic">' + TOPIC[q.t].icon + ' ' + esc(TOPIC[q.t].name) + '</span>');
    if (q.sc) b.push('<span class="badge scen">scenario</span>');
    if (q.ex) b.push('<span class="badge expl">explained</span>');
    if (q.an) b.push('<span class="badge anim-b">▶ animation</span>');
    if (q.k === 'n') b.push('<span class="badge">concept</span>');
    if (q.c) b.push('<span class="badge code">code</span>');
    if (q.tb) b.push('<span class="badge table">table</span>');
    if (q.i) b.push('<span class="badge diagram">diagram</span>');
    if (q.m > 1) b.push('<span class="badge merged" title="This question appeared in ' + q.m + ' places in your notes; the answers were merged">merged ×' + q.m + '</span>');
    return b.join('');
  }

  function cardHTML(q, num, opts) {
    opts = opts || {};
    var title = opts.toks ? highlight(q.q, opts.toks) : fmtTitle(q);
    return '<article class="qcard' + (revised[q.id] ? ' revised' : '') + '" data-id="' + q.id + '">' +
      '<div class="qhead" role="button" tabindex="0" aria-expanded="false">' +
      '<span class="qnum">' + num + '</span>' +
      '<div class="qtitle"><h3>' + title + '</h3>' +
      '<div class="qmeta">' + badges(q, opts.showTopic) + '</div>' +
      (q.x ? '<div class="qsnip">' + (opts.toks ? highlight(q.x, opts.toks) : esc(q.x)) + '</div>' : '') +
      '</div><span class="chev">▶</span></div>' +
      '<div class="qbody"></div></article>';
  }

  function fillBody(card, q) {
    var body = card.querySelector('.qbody');
    if (body.dataset.filled) return;
    body.innerHTML = '<div class="loading">Loading answer…</div>';
    loadTopic(q.t, function (map) {
      var html = map && map[q.id];
      body.dataset.filled = '1';
      body.innerHTML = '<div class="answer">' + (html || '<p>Answer not found.</p>') + '</div>' +
        '<div class="qactions"><span class="src">From: ' + q.s.map(esc).join(' · ') + '</span>' +
        '<button class="small-btn star' + (revised[q.id] ? ' on' : '') + '" data-act="star">' + (revised[q.id] ? '✓ Revised' : '☆ Mark revised') + '</button>' +
        '<button class="small-btn" data-act="write">✍️ ' + (window.NotesBoard && window.NotesBoard.has(q.id) ? 'My board' : 'Write notes') + '</button>' +
        '<button class="small-btn" data-act="link">🔗 Copy link</button></div>';
      if (window.NotesAnim) window.NotesAnim.mountAll(body);
    });
  }

  function toggleCard(card, open) {
    var q = BYID[card.dataset.id];
    var isOpen = open !== undefined ? open : !card.classList.contains('open');
    card.classList.toggle('open', isOpen);
    card.querySelector('.qhead').setAttribute('aria-expanded', isOpen);
    if (isOpen) { fillBody(card, q); card.dispatchEvent(new CustomEvent('qopen', { bubbles: true })); }
  }

  // ------------------------------------------------------------ filters
  var FILTERS = [
    ['all', 'All'], ['sc', 'Scenario'], ['an', 'Animated'], ['ex', 'Explained'], ['q', 'Questions'], ['n', 'Concept notes'], ['code', 'Has code'], ['table', 'Has table'],
    ['diagram', 'Has diagram'], ['merged', 'Merged duplicates'], ['todo', 'Not revised']
  ];
  function passFilter(q) {
    switch (state.filter) {
      case 'sc': return !!q.sc;
      case 'an': return !!q.an;
      case 'ex': return !!q.ex;
      case 'q': return q.k === 'q';
      case 'n': return q.k === 'n';
      case 'code': return !!q.c;
      case 'table': return !!q.tb;
      case 'diagram': return !!q.i;
      case 'merged': return q.m > 1;
      case 'todo': return !revised[q.id];
      default: return true;
    }
  }
  function toolbarHTML(count, total, extra) {
    return '<div class="toolbar">' + FILTERS.map(function (f) {
      return '<button class="chip' + (state.filter === f[0] ? ' on' : '') + '" data-filter="' + f[0] + '">' + f[1] + '</button>';
    }).join('') + '<span class="spacer"></span><span class="result-note">' + count + (count !== total ? ' of ' + total : '') + ' shown</span>' +
      '<button class="small-btn" data-act="expand">Expand all</button><button class="small-btn" data-act="collapse">Collapse all</button>' + (extra || '') + '</div>';
  }

  // ------------------------------------------------------------ views
  var LIST_LIMIT = 400;

  function renderList(list, opts) {
    var shown = list.filter(passFilter);
    var html = toolbarHTML(shown.length, list.length);
    if (!shown.length) return html + '<div class="empty">No questions match this filter.</div>';
    html += '<div class="qlist">' + shown.slice(0, LIST_LIMIT).map(function (q, i) { return cardHTML(q, i + 1, opts); }).join('') + '</div>';
    if (shown.length > LIST_LIMIT) html += '<p class="result-note">Showing the first ' + LIST_LIMIT + '. Narrow your search to see more.</p>';
    return html;
  }

  function viewTopic(slug) {
    var t = TOPIC[slug];
    if (!t) return viewHome();
    var list = byTopic[slug] || [];
    var done = list.filter(function (q) { return revised[q.id]; }).length;
    var vis = IDX.visuals.filter(function (v) { return v.t === slug; });
    main.innerHTML =
      '<div class="crumbs"><a href="#/overview">Overview</a> / Topic</div>' +
      '<div class="page-head"><div class="page-ico">' + t.icon + '</div><div><h1>' + esc(t.name) + '</h1><p>' + esc(t.desc) +
      '</p><p class="result-note">' + list.length + ' questions · ' + done + ' revised</p></div></div>' +
      (vis.length ? '<div class="topic-visuals"><div class="gallery">' + vis.map(visualFig).join('') + '</div></div>' : '') +
      renderList(list, {});
    loadTopic(slug, function () {});
  }

  function visualFig(v) {
    return '<figure><img loading="lazy" src="' + esc(v.src) + '" alt="' + esc(v.title) + '"><figcaption>' + esc(v.title) +
      (TOPIC[v.t] ? '<br><a href="#/topic/' + v.t + '">' + esc(TOPIC[v.t].name) + '</a>' : '') + '</figcaption></figure>';
  }

  function viewVisual() {
    main.innerHTML = '<div class="page-head"><div class="page-ico">🖼️</div><div><h1>Visual notes</h1><p>Hand-drawn diagram sheets from your Images folder. Click any sheet to open it full size.</p></div></div>' +
      '<div class="gallery">' + IDX.visuals.map(visualFig).join('') + '</div>';
  }

  function viewScenarios() {
    var list = Q.filter(function (q) { return q.sc; });
    main.innerHTML = '<div class="page-head"><div class="page-ico">🧭</div><div><h1>Scenario questions</h1><p>Real-world "what would you do" questions on Kafka, payments, system design, circuit breakers / Resilience4j and design patterns, each with a worked answer and code.</p></div></div>' +
      renderList(list, { showTopic: true });
  }

  function viewAnimations(only) {
    var list = window.NotesAnim ? window.NotesAnim.list : [];
    var toc = '<div class="anim-toc">' + list.map(function (a) { return '<a class="chip' + (only === a.id ? ' on' : '') + '" href="#/animations/' + a.id + '">' + esc(a.title.split(/[(:]/)[0].trim()) + '</a>'; }).join('') + '</div>';
    var items = list.filter(function (a) { return !only || a.id === only; });
    main.innerHTML = '<div class="page-head"><div class="page-ico">🎬</div><div><h1>Animations</h1><p>Step-by-step animated explanations. Press <b>Play</b>, or use ◀ ▶ to go one step at a time.</p></div></div>' + toc +
      '<div class="anim-list">' + items.map(function (a) {
        var rel = Q.filter(function (q) { return q.an === a.id; }).slice(0, 8);
        return '<section><div class="anim" data-anim="' + a.id + '"></div>' + (rel.length ? '<p class="result-note">Related questions: ' + rel.map(function (q) { return '<a href="#/q/' + q.id + '">' + esc(q.q) + '</a>'; }).join(' · ') + '</p>' : '') + '</section>';
      }).join('') + '</div>';
    window.NotesAnim.mountAll(main);
  }

  function viewRevised() {
    var list = Q.filter(function (q) { return revised[q.id]; });
    main.innerHTML = '<div class="page-head"><div class="page-ico">⭐</div><div><h1>Marked as revised</h1><p>Questions you ticked with “Mark revised”. Saved in this browser only.</p></div></div>' +
      (list.length ? renderList(list, { showTopic: true }) : '<div class="empty">Nothing marked yet. Open a question and press “Mark revised”.</div>');
  }

  function search(query) {
    var toks = tokens(query);
    if (!toks.length) return [];
    var res = [];
    for (var i = 0; i < Q.length; i++) {
      var q = Q[i], score = 0, ok = true;
      for (var j = 0; j < toks.length; j++) {
        var t = toks[j];
        var inTitle = q._title.indexOf(t) >= 0;
        if (inTitle) score += 10;
        else if (q._hay.indexOf(t) >= 0) score += 2;
        else { ok = false; break; }
      }
      if (!ok) continue;
      if (q._title.indexOf(query.toLowerCase()) >= 0) score += 15;
      if (q.k === 'q') score += 2;
      score += Math.min(q.m, 5);
      res.push([score, q]);
    }
    res.sort(function (a, b) { return b[0] - a[0] || a[1].n - b[1].n; });
    return { toks: toks, list: res.map(function (r) { return r[1]; }) };
  }

  function viewSearch(query) {
    var r = search(query);
    var list = r.list || [];
    main.innerHTML = '<div class="page-head"><div class="page-ico">⌕</div><div><h1>Search: “' + esc(query) + '”</h1><p>' +
      list.length + ' matching questions across all topics. Results match every word in titles, answers and topic names.</p></div></div>' +
      (list.length ? renderList(list, { showTopic: true, toks: r.toks }) : '<div class="empty">No questions match. Try fewer or shorter words.</div>');
    // auto-open the single best match
    if (list.length === 1) { var c = main.querySelector('.qcard'); if (c) toggleCard(c, true); }
  }

  function viewQuestion(id) {
    var q = BYID[id];
    if (!q) return viewHome();
    var t = TOPIC[q.t];
    main.innerHTML = '<div class="crumbs"><a href="#/overview">Overview</a> / <a href="#/topic/' + q.t + '">' + esc(t.name) + '</a></div>' +
      '<div class="qlist">' + cardHTML(q, q.n + 1, { showTopic: true }) + '</div>' +
      '<div class="quiz-actions"><a class="btn secondary" href="#/topic/' + q.t + '">All ' + esc(t.name) + ' questions</a></div>';
    toggleCard(main.querySelector('.qcard'), true);
  }

  var quizPool = null;
  function viewQuiz(topic) {
    var pool = Q.filter(function (q) { return q.k === 'q' && (!topic || q.t === topic); });
    var q = pool[Math.floor(Math.random() * pool.length)];
    main.innerHTML = '<div class="quiz"><div class="page-head"><div class="page-ico">🎲</div><div><h1>Quiz me</h1><p>Read the question, answer it out loud, then reveal the notes.</p></div></div>' +
      '<div class="toolbar"><button class="chip' + (!topic ? ' on' : '') + '" data-quiz="">All topics</button>' +
      TOPICS.map(function (t) { return '<button class="chip' + (topic === t.slug ? ' on' : '') + '" data-quiz="' + t.slug + '">' + t.icon + ' ' + esc(t.name) + '</button>'; }).join('') + '</div>' +
      '<div class="qlist hide-snip">' + cardHTML(q, '?', { showTopic: true }) + '</div>' +
      '<div class="quiz-actions"><button class="btn secondary" data-act="write">✍️ Write my answer</button><button class="btn" data-act="reveal">Reveal answer</button><button class="btn secondary" data-act="next">Next question →</button></div></div>';
    quizPool = topic || '';
  }

  var PALETTE = ['#4f46e5', '#0ea5e9', '#10b981', '#f59e0b', '#ef4444', '#a855f7', '#14b8a6', '#f97316', '#64748b', '#ec4899', '#84cc16', '#06b6d4'];

  function viewHome() {
    var s = IDX.stats;
    var max = Math.max.apply(null, TOPICS.map(function (t) { return t.n; }));
    var sorted = TOPICS.slice().sort(function (a, b) { return b.n - a.n; });
    var withCode = {}, withTable = {}, withDia = {};
    Q.forEach(function (q) {
      if (q.c) withCode[q.t] = (withCode[q.t] || 0) + 1;
      if (q.tb) withTable[q.t] = (withTable[q.t] || 0) + 1;
      if (q.i) withDia[q.t] = (withDia[q.t] || 0) + 1;
    });
    var bars = sorted.map(function (t) {
      var c = withCode[t.slug] || 0;
      var w = 100 * t.n / max, wc = 100 * c / max;
      return '<a class="bar-row" href="#/topic/' + t.slug + '"><span class="bar-name">' + t.icon + ' ' + esc(t.name) + '</span>' +
        '<span class="bar-track"><i style="width:' + wc + '%;background:#4f46e5"></i><i style="width:' + (w - wc) + '%;background:#a5b4fc"></i></span>' +
        '<span class="bar-val">' + t.n + '</span></a>';
    }).join('');
    var doneTotal = Q.filter(function (q) { return revised[q.id]; }).length;
    var srcRows = s.sources.filter(function (x) { return x.found; }).sort(function (a, b) { return b.found - a.found; }).map(function (x) {
      return '<tr><td>' + esc(x.label) + '</td><td style="text-align:right">' + x.found + '</td></tr>';
    }).join('');
    var mix = [
      ['Has code example', s.code, '#4f46e5'], ['Has table', s.tables, '#a855f7'], ['Has diagram / image', s.visual, '#10b981'],
      ['Merged from duplicates', Q.filter(function (q) { return q.m > 1; }).length, '#f59e0b']
    ];
    var mixMax = s.unique;
    main.innerHTML =
      '<section class="hero"><h1>Interview questions & answers</h1><p>Every question from your notes folder, grouped by topic. Duplicate questions that appeared in several documents were merged into one card, with the extra answers kept underneath.</p>' +
      '<div class="hero-actions"><a class="hbtn" href="#/practice">🧠 Daily practice</a><a class="hbtn" href="#/mock">⏱️ Mock interview</a><a class="hbtn" href="#/prep">🎯 My plan</a><a class="hbtn" href="#/animations">🎬 Animations</a><a class="hbtn" href="#/scenarios">🧭 Scenario questions</a><a class="hbtn" href="#/quiz">🎲 Quiz me</a><a class="hbtn" href="#/visual">🖼️ Visual notes</a><a class="hbtn" href="#/topic/' + sorted[0].slug + '">Start with ' + esc(sorted[0].name) + ' →</a></div></section>' +
      '<div class="stats">' +
      stat(s.unique, 'unique questions') + stat(s.raw, 'question entries found') + stat(s.merged, 'duplicates merged') +
      stat(TOPICS.length, 'topics') + stat(s.code, 'with code examples') + stat(s.scenarios || 0, 'scenario questions') + stat(s.animated || 0, 'with animations') + stat(doneTotal, 'marked revised') + '</div>' +
      '<div class="two-col"><div class="panel"><h2>Questions per topic</h2><p class="sub">Dark part of each bar = questions with a code example. Click a topic to open it.</p>' +
      '<div class="legend"><span style="--c:#4f46e5">with code</span><span style="--c:#a5b4fc">without code</span></div><div class="bars">' + bars + '</div></div>' +
      '<div><div class="panel"><h2>What the answers contain</h2><p class="sub">Share of the ' + s.unique + ' questions.</p><div class="bars">' +
      mix.map(function (m) {
        return '<div class="bar-row" style="grid-template-columns:170px 1fr 70px"><span class="bar-name">' + m[0] + '</span><span class="bar-track"><i style="width:' + (100 * m[1] / mixMax) + '%;background:' + m[2] + '"></i></span><span class="bar-val">' + m[1] + ' · ' + Math.round(100 * m[1] / mixMax) + '%</span></div>';
      }).join('') + '</div></div>' +
      '<div class="panel"><h2>Sources</h2><p class="sub">Question entries taken from each document (before merging).</p><div class="tbl"><table><thead><tr><th>Document</th><th style="text-align:right">Entries</th></tr></thead><tbody>' + srcRows + '</tbody></table></div></div></div></div>' +
      '<div class="panel"><h2>Topics</h2><p class="sub">Pick a topic to study.</p><div class="topic-grid">' +
      TOPICS.map(function (t, i) {
        var d = (byTopic[t.slug] || []).filter(function (q) { return revised[q.id]; }).length;
        return '<a class="topic-card" href="#/topic/' + t.slug + '"><span class="tc-head"><span class="tc-ico">' + t.icon + '</span>' + esc(t.name) + '</span><span class="tc-desc">' + esc(t.desc) + '</span><span class="tc-n">' + t.n + ' questions' + (d ? ' · ' + d + ' revised' : '') + '</span></a>';
      }).join('') + '</div></div>';
  }
  function stat(n, label) { return '<div class="stat"><b>' + Number(n).toLocaleString() + '</b><span>' + label + '</span></div>'; }

  // ------------------------------------------------------------ landing page
  // short questions that came up more than once in the notes, so likely ones to be asked
  var heroPool = Q.filter(function (q) { return q.m > 1 && q.q.length >= 28 && q.q.length <= 80 && /\?$/.test(q.q) && q.q.indexOf('`') < 0; });
  if (!heroPool.length) heroPool = Q;
  var heroQ = null;
  function heroNext() {
    var q;
    do { q = heroPool[Math.floor(Math.random() * heroPool.length)]; } while (q === heroQ && heroPool.length > 1);
    heroQ = q;
    $('#lpQ').textContent = q.q;
    $('#lpMeta').textContent = TOPIC[q.t].name + (q.m > 1 ? ', seen ' + q.m + ' times in your notes' : '');
    $('#lpAnswer').href = '#/q/' + q.id;
  }
  function viewLanding() {
    var s = IDX.stats, p = window.NotesPrep.summary();
    var days = function (n) { return n + (n === 1 ? ' day' : ' days'); };
    var row = function (attrs, name, text, note) {
      var tag = attrs.indexOf('href') === 0 ? 'a' : 'button type="button"';
      return '<' + tag + ' class="lp-row" ' + attrs + '><b>' + name + '</b><span>' + text + '</span><em>' + note + '</em></' + tag.split(' ')[0] + '>';
    };
    main.innerHTML = '<div class="lp">' +
      '<section class="lp-hero"><div><h1>Say it out loud before they ask.</h1>' +
      '<p>' + s.unique.toLocaleString() + ' Java full-stack interview questions from your own notes, each with its answer. Read them, practise them, and draw them out on a whiteboard.</p>' +
      '<div class="lp-cta"><a class="btn" href="#/practice">' + (p.due ? 'Review ' + p.due + ' due question' + (p.due === 1 ? '' : 's') : 'Start daily practice') + '</a><a class="btn secondary" href="#/overview">Browse the notes</a></div></div>' +
      '<div class="lp-board"><p class="lp-meta" id="lpMeta"></p><p class="lp-q" id="lpQ" aria-live="polite"></p>' +
      '<div class="lp-tray"><a id="lpAnswer">See the answer</a><button type="button" data-act="hero-write">Answer on the board</button><button type="button" data-act="hero-next">Another question</button></div></div></section>' +
      '<section><h2>Get ready</h2><div class="lp-rows">' +
      row('href="#/practice"', 'Daily practice', 'Rate each answer. The ones you forget come back the same day.', p.streak ? days(p.streak) + ' in a row' : 'A few minutes a day') +
      row('href="#/mock"', 'Mock interview', 'Random questions with a timer on each, then a report by topic.', 'Timed') +
      row('data-act="board"', 'Whiteboard', 'Draw a system design or write out code. Each question can have its own board.', '<span class="lp-key">Press <kbd>B</kbd></span><span class="lp-tap">Open the board</span>') +
      row('href="#/prep"', 'My plan', 'Your interview date, daily goal and weakest topics in one place.', p.left === null ? 'Set your date' : p.left ? days(p.left) + ' to go' : 'Interview today') +
      '</div></section>' +
      '<section><h2>Pick a topic</h2><div class="lp-topics">' +
      TOPICS.map(function (t) { return '<a href="#/topic/' + t.slug + '"><span>' + esc(t.name) + '</span><i>' + t.n + '</i></a>'; }).join('') + '</div>' +
      '<p class="lp-more">Or go by format: <a href="#/scenarios">scenario questions</a>, <a href="#/animations">animations</a>, <a href="#/visual">hand-drawn visual notes</a>, or <a href="#/quiz">one random question</a>.</p></section>' +
      '<p class="lp-foot">Works offline. Your progress and boards are saved only in this browser. <a href="#/prep">Save a backup</a> to keep a copy.</p></div>';
    heroNext();
  }

  // ------------------------------------------------------------ nav
  function buildNav() {
    $('#topicNav').innerHTML = TOPICS.map(function (t) {
      return '<a class="nav-item" href="#/topic/' + t.slug + '" data-route="topic/' + t.slug + '"><span class="nav-ico">' + t.icon + '</span><span class="nav-name">' + esc(t.name) + '</span><span class="nav-count">' + t.n + '</span></a>' +
        '<div class="nav-progress" data-prog="' + t.slug + '"><i></i></div>';
    }).join('');
    $('#visCount').textContent = IDX.visuals.length;
    $('#scCount').textContent = Q.filter(function (q) { return q.sc; }).length;
    $('#animCount').textContent = window.NotesAnim ? window.NotesAnim.list.length : '';
    updateCounts();
  }
  function updateCounts() {
    var n = Object.keys(revised).length;
    $('#starCount').textContent = n || '';
    TOPICS.forEach(function (t) {
      var el = document.querySelector('[data-prog="' + t.slug + '"] i');
      if (!el) return;
      var d = (byTopic[t.slug] || []).filter(function (q) { return revised[q.id]; }).length;
      el.style.width = (100 * d / Math.max(1, t.n)) + '%';
    });
  }
  function setActive(route) {
    document.querySelectorAll('.nav-item').forEach(function (a) { a.classList.toggle('active', a.dataset.route === route); });
  }

  // ------------------------------------------------------------ router
  function route() {
    var h = decodeURIComponent(location.hash.replace(/^#\/?/, ''));
    var parts = h.split('/');
    document.body.classList.remove('nav-open');
    document.body.classList.toggle('landing', !h);
    if (window.NotesBoard) window.NotesBoard.quiet(!h);
    if (window.NotesPrep) window.NotesPrep.leave();
    if (parts[0] === 'search' && parts[1]) {
      var qq = parts.slice(1).join('/');
      if (searchEl.value !== qq) searchEl.value = qq;
      $('#searchClear').hidden = false;
      setActive('');
      viewSearch(qq);
    } else {
      if (parts[0] !== 'search' && document.activeElement !== searchEl) { searchEl.value = ''; $('#searchClear').hidden = true; }
      if (!h) { setActive(''); viewLanding(); }
      else if (parts[0] === 'topic') { setActive('topic/' + parts[1]); viewTopic(parts[1]); }
      else if (parts[0] === 'q') { setActive(''); viewQuestion(parts[1]); }
      else if (parts[0] === 'visual') { setActive('visual'); viewVisual(); }
      else if (parts[0] === 'revised') { setActive('revised'); viewRevised(); }
      else if (parts[0] === 'scenarios') { setActive('scenarios'); viewScenarios(); }
      else if (parts[0] === 'animations') { setActive('animations'); viewAnimations(parts[1]); }
      else if (parts[0] === 'quiz') { setActive(''); viewQuiz(parts[1] || ''); }
      else if (window.NotesPrep && window.NotesPrep.view(parts)) setActive(parts[0]);
      else { setActive('home'); viewHome(); }
    }
    if (!h.startsWith('search')) window.scrollTo(0, 0);
  }
  var lastView = null;
  window.addEventListener('hashchange', route);

  // ------------------------------------------------------------ events
  var timer;
  searchEl.addEventListener('input', function () {
    clearTimeout(timer);
    var v = searchEl.value.trim();
    $('#searchClear').hidden = !v;
    timer = setTimeout(function () {
      state.filter = 'all';
      if (v) history.replaceState(null, '', '#/search/' + encodeURIComponent(v));
      else history.replaceState(null, '', '#/overview');
      route();
    }, 180);
  });
  $('#searchClear').addEventListener('click', function () { searchEl.value = ''; $('#searchClear').hidden = true; location.hash = '#/overview'; searchEl.focus(); });
  document.addEventListener('keydown', function (e) {
    if (e.key === '/' && document.activeElement !== searchEl && !/input|textarea/i.test(document.activeElement.tagName)) { e.preventDefault(); searchEl.focus(); searchEl.select(); }
    if (e.key === 'Escape') {
      if (!$('#lightbox').hidden) { $('#lightbox').hidden = true; return; }
      if (document.activeElement === searchEl) { if (searchEl.value) { searchEl.value = ''; location.hash = '#/overview'; } searchEl.blur(); }
    }
  });

  main.addEventListener('click', function (e) {
    var t = e.target;
    var head = t.closest('.qhead');
    if (head) { toggleCard(head.parentNode); return; }
    var chip = t.closest('[data-filter]');
    if (chip) { state.filter = chip.dataset.filter; route(); return; }
    var qz = t.closest('[data-quiz]');
    if (qz) { location.hash = '#/quiz' + (qz.dataset.quiz ? '/' + qz.dataset.quiz : ''); return; }
    var act = t.closest('[data-act]');
    if (act) {
      var a = act.dataset.act;
      var card = act.closest('.qcard');
      if (a === 'expand') main.querySelectorAll('.qcard').forEach(function (c) { toggleCard(c, true); });
      else if (a === 'collapse') main.querySelectorAll('.qcard').forEach(function (c) { toggleCard(c, false); });
      else if (a === 'star') {
        var id = card.dataset.id;
        if (revised[id]) delete revised[id]; else revised[id] = 1;
        saveRevised();
        card.classList.toggle('revised', !!revised[id]);
        act.classList.toggle('on', !!revised[id]);
        act.textContent = revised[id] ? '✓ Revised' : '☆ Mark revised';
      } else if (a === 'write') {
        var wc = card || main.querySelector('.qcard');
        if (window.NotesBoard && wc) window.NotesBoard.write(BYID[wc.dataset.id]);
      } else if (a === 'link') {
        var url = location.href.split('#')[0] + '#/q/' + card.dataset.id;
        copyText(url, act, '🔗 Copied');
      } else if (a === 'reveal') { var c = main.querySelector('.qcard'); if (c) toggleCard(c, true); }
      else if (a === 'next') { viewQuiz(quizPool); }
      else if (a === 'hero-next') heroNext();
      else if (a === 'hero-write') { if (window.NotesBoard) window.NotesBoard.write(heroQ); }
      else if (a === 'board') { if (window.NotesBoard) window.NotesBoard.open(); }
      return;
    }
    var cp = t.closest('.copy');
    if (cp) { copyText(cp.closest('.code').querySelector('code').innerText, cp, 'Copied'); return; }
    var img = t.closest('img');
    if (img && (t.closest('.answer') || t.closest('.gallery'))) { openLightbox(img.src); }
  });
  main.addEventListener('keydown', function (e) {
    if ((e.key === 'Enter' || e.key === ' ') && e.target.classList.contains('qhead')) { e.preventDefault(); toggleCard(e.target.parentNode); }
  });

  function copyText(text, btn, label) {
    var old = btn.textContent;
    function done() { btn.textContent = label; setTimeout(function () { btn.textContent = old; }, 1200); }
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(done, fallback); else fallback();
    function fallback() {
      var ta = document.createElement('textarea'); ta.value = text; document.body.appendChild(ta); ta.select();
      try { document.execCommand('copy'); } catch (e) { }
      document.body.removeChild(ta); done();
    }
  }
  function openLightbox(src) { var lb = $('#lightbox'); lb.querySelector('img').src = src; lb.hidden = false; }
  $('#lightbox').addEventListener('click', function () { this.hidden = true; });

  $('#themeBtn').addEventListener('click', function () {
    var cur = document.documentElement.getAttribute('data-theme');
    var dark = cur ? cur === 'dark' : window.matchMedia('(prefers-color-scheme: dark)').matches;
    var next = dark ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    localStorage.setItem('notes-theme', next);
  });
  $('#menuBtn').addEventListener('click', function () { document.body.classList.toggle('nav-open'); });
  $('#scrim').addEventListener('click', function () { document.body.classList.remove('nav-open'); });

  buildNav();
  if (window.NotesPrep) window.NotesPrep.init({
    Q: Q, BYID: BYID, TOPICS: TOPICS, TOPIC: TOPIC, main: main, esc: esc, cardHTML: cardHTML, toggleCard: toggleCard,
    getRevised: function () { return revised; },
    setRevised: function (r) { revised = r; saveRevised(); }
  });
  route();
})();
