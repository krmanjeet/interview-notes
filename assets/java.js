/* Java editor: write, compile and run code over the notes. It floats, half of the screen high; drag its
   title bar up and down, or stretch its top and bottom edges. A button puts it beside the notes instead.
   The site has no server, so the code is sent to Compiler Explorer (godbolt.org), and to
   Wandbox (wandbox.org) when that cannot be reached. Nothing is sent until Run is pressed. */
(function () {
  'use strict';
  // ------------------------------------------------------------ from notes code to a full program
  // the same text with comments, strings and characters blanked out, so that braces can be counted
  function mask(s) {
    return s.replace(/\/\*[\s\S]*?(?:\*\/|$)|\/\/[^\n]*|"""[\s\S]*?(?:"""|$)|"(?:\\.|[^"\\\n])*"?|'(?:\\.|[^'\\\n])*'?/g, function (m) {
      return m.replace(/[^\n]/g, m[0] === '/' ? ' ' : '_');
    });
  }
  var COMMON = ['java.util.*', 'java.util.function.*', 'java.util.stream.*', 'java.util.concurrent.*', 'java.util.concurrent.atomic.*',
    'java.util.concurrent.locks.*', 'java.time.*', 'java.math.*', 'java.io.*', 'java.net.*', 'java.nio.file.*'].map(function (p) { return 'import ' + p + ';'; }).join(' ');
  var MOD = '(?:(?:public|private|protected|static|final|abstract|sealed|non-sealed|strictfp|synchronized|default)\\s+|@(?!interface)[\\w.]+(?:\\s*\\([^)]*\\))?\\s*)*';
  var TYPE = new RegExp('^' + MOD + '(?:class|interface|enum|record|@interface)\\s+\\w+');
  var METHOD = new RegExp('^' + MOD + '(?:<[^{};()]*>\\s*)?([\\w.]+)(?:\\s*<[^{};()]*>)?(?:\\s*\\[\\s*\\])*\\s+(\\w+)\\s*\\(([^{};]*)\\)\\s*(?:throws\\s+[\\w.,\\s]+)?\\{');
  var NOT_TYPE = /^(?:new|return|else|throw|case|do|try|assert|yield)$/;
  var UTF8 = ' try { System.setOut(new java.io.PrintStream(new java.io.FileOutputStream(java.io.FileDescriptor.out), true, "UTF-8")); } catch (Exception e__) { }';

  function blank(s) { return s.replace(/[^\n]/g, ' '); }
  function pieces(code, m) {                          // cuts the code into its top level pieces
    var n = m.length, i = 0, parts = [];
    while (i < n) {
      if (/\s/.test(m[i])) { i++; continue; }
      var rest = m.slice(i), kind = 'code', hit, end = i, depth = 0, name = '';
      if (/^package\s/.test(rest)) kind = 'package';
      else if (/^import\s/.test(rest)) kind = 'import';
      else if (TYPE.test(rest)) { kind = 'type'; name = /(?:class|interface|enum|record)\s+(\w+)/.exec(rest)[1]; }
      else if ((hit = METHOD.exec(rest)) && !NOT_TYPE.test(hit[1])) { kind = 'method'; name = hit[2]; }
      for (; end < n; end++) {
        var c = m[end];
        if (c === '{' || c === '(') depth++;
        else if (c === '}' || c === ')') { depth--; if (c === '}' && depth <= 0 && kind !== 'code') break; if (c === '}' && depth <= 0 && !/^\s*[;,.)]/.test(m.slice(end + 1))) break; }
        else if (c === ';' && depth <= 0) break;
      }
      parts.push({ kind: kind, name: name, args: hit ? hit[3].trim() : '', from: i, to: Math.min(n, end + 1) });
      i = end + 1;
    }
    return parts;
  }
  // Gives {source, line(n), empty}. Code without a class or a main method gets them, the way JShell allows.
  // line(n) turns a line of the program that was sent into the line the person sees (0 for added lines).
  function prepare(code) {
    code = code.replace(/\r\n?/g, '\n').replace(/\u00a0/g, ' ');
    var m = mask(code), parts = pieces(code, m);
    var of = function (k) { return parts.filter(function (p) { return p.kind === k; }); };
    var fix = function (p) {                          // public types would need a file of the same name
      var t = code.slice(p.from, p.to), mt = m.slice(p.from, p.to);
      if (p.kind === 'package') return blank(t);
      if (p.kind === 'type') { var at = mt.search(/\bpublic\s/), kw = mt.search(/\b(?:class|interface|enum|record)\s/); if (at >= 0 && at < kw) t = t.slice(0, at) + '      ' + t.slice(at + 6); }
      return t;
    };
    var hasMain = of('type').some(function (p) { return /\bvoid\s+main\s*\(/.test(m.slice(p.from, p.to)); });
    var utf = /[^\x00-\x7f]|\\u[0-9a-fA-F]{4}/.test(code) ? UTF8 : '';
    var out = [], map = [], open = '';
    function add(text, line) { String(text).split('\n').forEach(function (l, k) { out.push(l); map.push(line ? line + k : 0); }); }
    function put(p, before) {
      var t = fix(p), line = code.slice(0, p.from).split('\n').length;
      add((before || '') + t, line);
    }
    add(COMMON);
    of('import').forEach(function (p) { put(p); });
    var stmts = of('code'), methods = of('method'), types = of('type');
    if (hasMain && !stmts.length && !methods.length) {
      types.forEach(function (p) { put(p); });
      if (utf) {
        var src = out.join('\n'), mm = mask(src), at = /\bvoid\s+main\s*\([^)]*\)[^{;]*\{/.exec(mm);
        if (at) out = (src.slice(0, at.index + at[0].length) + utf + src.slice(at.index + at[0].length)).split('\n');
      }
      return done(false);
    }
    var cls = types.some(function (p) { return p.name === 'Main'; }) ? 'Program' : 'Main';
    var own = methods.filter(function (p) { return p.name === 'main'; })[0];
    add('class ' + cls + ' {');
    types.forEach(function (p) {
      var head = m.slice(p.from, p.to), k = head.search(/\b(?:class|interface|enum|record)\s/);
      put(p, /\bstatic\s/.test(head.slice(0, k)) ? '' : 'static ');
    });
    methods.forEach(function (p) {
      var head = m.slice(p.from, p.to); head = head.slice(0, head.indexOf('('));
      put(p, /\bstatic\s/.test(head) ? '' : 'static ');
    });
    if (!own || !own.args) {
      add('public static void main(String[] args) throws Throwable {' + utf);
      stmts.forEach(function (p) { put(p); });
      if (own) add('main();');
      add('}');
    } else if (stmts.length) {                        // values used by the methods and main
      stmts.forEach(function (p) { put(p, 'static '); });
    }
    add('}');
    return done(!stmts.length && !own);
    function done(empty) {
      return { source: out.join('\n') + '\n', empty: empty, line: function (k) { return map[k - 1] || 0; } };
    }
  }
  // what an example leaves out: classes LeetCode provides, the employee list of the stream notes, last braces
  var HELP = {
    employees: 'List<Employee> employees = Arrays.asList(\n    new Employee(1, "Asha", "IT", 95000),\n    new Employee(2, "Ravi", "IT", 70000),\n    new Employee(3, "Meera", "IT", 95000),\n    new Employee(4, "Karan", "IT", 60000),\n    new Employee(5, "Zoya", "IT", 82000),\n    new Employee(6, "Arjun", "IT", 48000),\n    new Employee(7, "Neha", "HR", 50000),\n    new Employee(8, "Vikram", "HR", 62000),\n    new Employee(9, "Priya", "HR", 62000),\n    new Employee(10, "Rohan", "Sales", 78000),\n    new Employee(11, "Sara", "Sales", 45000),\n    new Employee(12, "Dev", "Sales", 66000));',
    Employee: 'class Employee {\n    private final int id;\n    private final String name, department;\n    private final double salary;\n    Employee(int id, String name, String department, double salary) {\n        this.id = id; this.name = name; this.department = department; this.salary = salary;\n    }\n    int getId() { return id; }\n    String getName() { return name; }\n    String getDepartment() { return department; }\n    double getSalary() { return salary; }\n    @Override public String toString() { return name; }\n}',
    ListNode: 'class ListNode {\n    int val;\n    ListNode next;\n    ListNode() { }\n    ListNode(int val) { this.val = val; }\n    ListNode(int val, ListNode next) { this.val = val; this.next = next; }\n}',
    TreeNode: 'class TreeNode {\n    int val;\n    TreeNode left, right;\n    TreeNode() { }\n    TreeNode(int val) { this.val = val; }\n    TreeNode(int val, TreeNode left, TreeNode right) { this.val = val; this.left = left; this.right = right; }\n}',
    emps: 'record Emp(String name, String dept, String city, int age, double salary) { }\n\nList<Emp> emps = List.of(\n    new Emp("Asha", "IT", "Pune", 30, 900),\n    new Emp("Ravi", "IT", "Delhi", 41, 700),\n    new Emp("Meera", "HR", "Pune", 35, 500),\n    new Emp("Karan", "HR", "Delhi", 28, 650),\n    new Emp("Zoya", "Sales", "Pune", 45, 800));'
  };
  function complete(code) {
    code = code.replace(/\r\n?/g, '\n').replace(/\u00a0/g, ' ').replace(/\s+$/, '');
    var m = mask(code), depth = 0, low = 0, add = [];
    for (var i = 0; i < m.length; i++) { if (m[i] === '{') depth++; else if (m[i] === '}') low = Math.min(low, --depth); }
    if (low === 0) while (depth-- > 0) code += '\n' + new Array(depth + 1).join('    ') + '}';
    ['ListNode', 'TreeNode'].forEach(function (c) { if (new RegExp('\\b' + c + '\\b').test(m) && !new RegExp('\\b(?:class|record)\\s+' + c + '\\b').test(m)) add.push(HELP[c]); });
    if (/\bemps\b/.test(m) && !/\bemps\s*(?:=|:|\)|,)/.test(m) && !/\b(?:class|record)\s+Emp\b/.test(m)) add.push(HELP.emps);
    if (/\b[eE]mployees?\b/.test(m) && !/\b(?:class|record|interface)\s+Employee\b/.test(m) && /\bEmployee\b/.test(m)) {
      if (/\bemployees\b/.test(m) && !/[\w>\]]\s+employees\s*[=:,)]/.test(m)) add.push(HELP.employees);
      code += '\n\n' + HELP.Employee;
    }
    if (!add.length) return code + '\n';
    var at = 0, im = /^[ \t]*(?:import|package)\s[^;]*;/gm, hit;
    while ((hit = im.exec(m))) at = hit.index + hit[0].length;
    return (at ? code.slice(0, at) + '\n\n' : '') + add.join('\n\n') + '\n\n' + code.slice(at).replace(/^\s*\n/, '') + '\n';
  }
  // Puts an example into the starter: its statements inside main(), its methods and classes below, imports on top.
  // Code that already is a class with a main method stays as it is.  throwing: main() needs "throws Exception".
  function inMain(code, throwing) {
    var m = mask(code), parts = pieces(code, m), at = 0, got = { import: '', code: '', method: '', type: '' };
    var of = function (k) { return parts.filter(function (p) { return p.kind === k; }); };
    var own = of('method').filter(function (p) { return p.name === 'main'; })[0];
    var whole = of('type').some(function (p) { return /\bvoid\s+main\s*\(/.test(m.slice(p.from, p.to)); });
    if (!parts.length || own && !own.args || whole && !of('code').length && !of('method').length) return code;
    parts.forEach(function (p, i) {                   // a piece takes the comments above it and the one behind it along
      var end = i === parts.length - 1 ? code.length : p.to + /^(?:[ \t]*(?:\/\/[^\n]*|\/\*[\s\S]*?\*\/)?[ \t]*(?=\n))?/.exec(code.slice(p.to))[0].length;
      var above = code.slice(at, p.from), t = code.slice(p.from, end), h = m.slice(p.from, p.to); at = end;
      var head = p.kind === 'method' ? h.slice(0, h.indexOf('(', h.search(/[\w>\]]\s+\w+\s*\(/))) : h.slice(0, Math.max(0, h.search(/\bclass\s/)));
      var add = p.kind === 'method' || p.kind === 'type' && /^\s*class\s/.test(h.slice(head.length)) && h.search(/\bclass\s/) >= 0 && !/\b(?:interface|enum|record)\s+\w/.test(head) || p.kind === 'code' && own;
      if (add && !/\bstatic\s/.test(head)) {
        var k = /^(?:@(?!interface)[\w.]+(?:\s*\([^)]*\))?\s*)*(?:(?:public|private|protected)\s+)?/.exec(h)[0].length;
        t = t.slice(0, k) + 'static ' + t.slice(k);
      }
      if (p.kind !== 'package') got[p.kind] += above + t;
    });
    function block(t, pad) {                          // moves a block of lines to its new depth
      var a = t.replace(/^(?:[ \t]*\n)+/, '').replace(/\s+$/, '').split('\n'), min = 99;
      a.forEach(function (l) { if (l.trim()) min = Math.min(min, /^ */.exec(l)[0].length); });
      return a.map(function (l) { return l.trim() ? pad + l.slice(min) : ''; }).join('\n') + '\n';
    }
    var name = of('type').some(function (p) { return p.name === 'Demo'; }) ? 'Main' : 'Demo';
    var src = got.import ? block(got.import, '') + '\n' : '';
    src += 'class ' + name + ' {\n';
    if (own) src += got.code ? block(got.code, '    ') + '\n' : '';
    else src += '    public static void main(String[] args) ' + (throwing ? 'throws Exception ' : '') + '{\n' + (got.code ? block(got.code, '        ') : '        // testing code\n        \n') + '    }\n';
    if (got.method) src += (own ? '' : '\n') + block(got.method, '    ');
    if (got.type) src += '\n' + block(got.type, '    ');
    return src + '}\n';
  }
  // a short, stable name for a piece of code: the list of examples that compile uses it
  function key(s) {
    var h = 5381; s = s.replace(/\s+/g, '');
    for (var i = 0; i < s.length; i++) h = (h * 33 ^ s.charCodeAt(i)) >>> 0;
    return h.toString(36);
  }
  if (typeof module !== 'undefined' && module.exports) { module.exports = { prepare: prepare, complete: complete, inMain: inMain, key: key }; return; }

  // ------------------------------------------------------------ running it
  var VERSIONS = [['25', 'java2502'], ['21', 'java2102'], ['17', 'java1702'], ['11', 'java1102'], ['8', 'java8u402b06']];
  function post(url, body, signal) {
    return fetch(url, { method: 'POST', signal: signal, referrerPolicy: 'no-referrer', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); });
  }
  function text(a) { return (a || []).map(function (l) { return l.text; }).join('\n').replace(/\u001b\[[0-9;]*[mK]/g, ''); }
  // gives {built, compile, out, err, late, cut, ms, on}
  function execute(version, source, input, signal) {
    var id = VERSIONS.filter(function (v) { return v[0] === version; })[0][1];
    return post('https://godbolt.org/api/compiler/' + id + '/compile', {
      source: source, lang: 'java', allowStoreCodeDebug: false,
      options: { userArguments: '', executeParameters: { args: [], stdin: input }, compilerOptions: { executorRequest: true }, filters: { execute: true }, tools: [], libraries: [] }
    }, signal).then(function (r) {
      if (!r.buildResult) throw new Error('no result');
      var built = r.buildResult.code === 0;
      return { built: built, compile: text(r.buildResult.stderr) || text(r.buildResult.stdout), out: built ? text(r.stdout) : '', err: built ? text(r.stderr) : '', late: r.timedOut, cut: r.truncated, ms: r.execTime, code: r.code, on: version };
    }).catch(function (e) {
      if (signal.aborted || +version < 17) throw e;
      return post('https://wandbox.org/api/compile.json', { compiler: 'openjdk-jdk-21+35', code: source, stdin: input, save: false }, signal).then(function (r) {
        var built = !r.compiler_error || !/\berror:/.test(r.compiler_error);
        return { built: built, compile: r.compiler_error || '', out: r.program_output || '', err: r.program_error || '', late: !!r.signal, cut: false, ms: 0, code: +r.status, on: '21' };
      });
    });
  }

  // ------------------------------------------------------------ what is remembered
  // a sample is: name, code, input, the oldest Java it runs on
  var EMPTY = 'class Demo {\n    public static void main(String[] args) {\n        // testing code\n        \n    }\n}\n';
  var EMPTY_1 = 'import java.util.*;\n\npublic class Main {\n    public static void main(String[] args) {\n        \n    }\n}\n';   // the starter of version 1.7
  var KEY = 'notes-java', SAMPLES = [
    ['Empty main()', EMPTY, '', '8'],
    ['Read input', 'public class Main {\n    public static void main(String[] args) {\n        // Type the values in the Input tab first, for example: 5 7\n        Scanner in = new Scanner(System.in);\n        int a = in.nextInt();\n        int b = in.nextInt();\n        System.out.println("Sum = " + (a + b));\n    }\n}\n', '5 7', '8'],
    ['Streams: groupingBy', 'record Emp(String name, String dept, double salary) { }\n\nList<Emp> emps = List.of(\n    new Emp("Asha", "IT", 90000),\n    new Emp("Ravi", "HR", 50000),\n    new Emp("Meena", "IT", 70000));\n\nMap<String, Double> average = emps.stream()\n    .collect(Collectors.groupingBy(Emp::dept, TreeMap::new, Collectors.averagingDouble(Emp::salary)));\n\nSystem.out.println(average);\nSystem.out.println(emps.stream().mapToDouble(Emp::salary).sum());\n', '', '17'],
    ['Virtual threads (Java 21)', 'try (var pool = Executors.newVirtualThreadPerTaskExecutor()) {\n    for (int i = 1; i <= 3; i++) {\n        int id = i;\n        pool.submit(() -> {\n            Thread.sleep(100);\n            System.out.println("Task " + id + " on a virtual thread: " + Thread.currentThread().isVirtual());\n            return id;\n        });\n    }\n}\nSystem.out.println("All tasks are done");\n', '', '21']
  ];
  // y and h are parts of the window height; y: 1 means as low as it goes
  var st = { open: false, version: '8', exVer: '8', mode: 'float', y: 1, h: 0.5, w: 50, slot: 'mine', mine: EMPTY, mineIn: '', ex: '', exIn: '', exName: '', exFrom: '' };
  try {
    var old = JSON.parse(localStorage.getItem(KEY) || '{}');
    if (old.mine === EMPTY_1) delete old.mine;
    if (!old.exVer) { delete old.version; if (/^public class Main \{\n    public static void main\(String\[\] args\) \{\n        System\.out\.println\("Hello, Java"\);\n    \}\n\}\n$/.test(old.mine)) delete old.mine; } // saved before Java 8 became the default
    Object.keys(st).forEach(function (k) { if (typeof old[k] === typeof st[k]) st[k] = old[k]; });
  } catch (e) { }
  st.open = false;
  if (st.mode !== 'side') st.mode = 'float';
  if (!st.ex) st.slot = 'mine';
  if (!VERSIONS.some(function (v) { return v[0] === st.version; })) st.version = '8';
  if (!VERSIONS.some(function (v) { return v[0] === st.exVer; })) st.exVer = '21';
  function version() { return st.slot === 'ex' ? st.exVer : st.version; }
  var timer = 0;
  function save() { clearTimeout(timer); timer = 0; try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) { } }
  function later() { clearTimeout(timer); timer = setTimeout(save, 400); }
  window.addEventListener('pagehide', function () { if (timer) save(); });

  // ------------------------------------------------------------ the panel
  var root = document.createElement('section');
  root.className = 'jr'; root.hidden = true; root.setAttribute('aria-label', 'Java editor');
  root.innerHTML =
    '<i class="jr-grip" role="separator" aria-orientation="vertical" aria-label="Width of the Java editor" tabindex="0" title="Drag to change the width. Double-click for half."></i>' +
    '<i class="jr-edge jr-top" data-e="t" role="separator" aria-orientation="horizontal" aria-label="Top edge of the Java editor" tabindex="0" title="Drag to change the height"></i>' +
    '<i class="jr-edge jr-bottom" data-e="b" role="separator" aria-orientation="horizontal" aria-label="Bottom edge of the Java editor" tabindex="0" title="Drag to change the height"></i>' +
    '<div class="jr-head"><span class="jr-move" role="button" tabindex="0" aria-label="Move the Java editor with the up and down arrow keys" title="Drag up or down. Double-click for half of the screen.">⠿</span><b>Java</b>' +
    '<select class="jr-pick" aria-label="Which code to show"></select>' +
    '<select class="jr-ver" aria-label="Java version">' + VERSIONS.map(function (v) { return '<option value="' + v[0] + '">Java ' + v[0] + '</option>'; }).join('') + '</select>' +
    '<button type="button" class="jr-run" title="Compile and run (Ctrl+Enter)">▶ Run</button>' +
    '<button type="button" class="vid-b jr-mode" data-j="mode"></button>' +
    '<button type="button" class="vid-b" data-j="close" aria-label="Close the Java editor" title="Close">✕</button></div>' +
    '<div class="jr-ed"><pre class="jr-nums" aria-hidden="true"></pre><div class="jr-code"><pre class="hl" aria-hidden="true"></pre>' +
    '<textarea aria-label="Java code. Press Escape, then Tab, to leave the editor." spellcheck="false" autocapitalize="off" autocomplete="off" autocorrect="off" wrap="off"></textarea></div></div>' +
    '<div class="jr-low"><div class="vid-tabs" role="tablist" aria-label="Output and input">' +
    '<button type="button" role="tab" data-t="out" aria-selected="true">Output</button><button type="button" role="tab" data-t="in" aria-selected="false">Input</button>' +
    '<span class="jr-state" role="status"></span></div>' +
    '<div class="jr-out" tabindex="0" aria-label="Output"></div>' +
    '<textarea class="jr-in" aria-label="Input for the program" spellcheck="false" placeholder="Type here what the program reads from System.in, one value or line at a time, then press Run." hidden></textarea></div>' +
    '<div class="jr-foot">Runs on <a href="https://godbolt.org" target="_blank" rel="noopener noreferrer">Compiler Explorer</a>, a public service. Do not paste passwords or company code.</div>';
  document.body.appendChild(root);
  var el = function (s) { return root.querySelector(s); };
  var area = el('.jr-code textarea'), paint = el('.jr-code pre'), nums = el('.jr-nums'), out = el('.jr-out'), input = el('.jr-in');
  var pick = el('.jr-pick'), ver = el('.jr-ver'), runBtn = el('.jr-run'), state = el('.jr-state'), grip = el('.jr-grip'), topBtn = document.getElementById('javaBtn');

  function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  var TOKENS = /(\/\*[\s\S]*?(?:\*\/|$)|\/\/[^\n]*)|("""[\s\S]*?(?:"""|$)|"(?:\\.|[^"\\\n])*"?|'(?:\\.|[^'\\\n])*'?)|(@\w+)|\b(\d[\w.]*)|\b(abstract|assert|break|case|catch|class|continue|default|do|else|enum|extends|final|finally|for|if|implements|import|instanceof|interface|native|new|package|permits|private|protected|public|record|return|sealed|static|super|switch|synchronized|this|throw|throws|transient|try|var|volatile|while|yield|true|false|null)\b|\b(boolean|byte|char|double|float|int|long|short|void)\b|\b([A-Z]\w*)/g;
  function colour(s) {
    var at = 0, html = '';
    s.replace(TOKENS, function (m, c, str, ann, num, kw, prim, type, pos) {
      html += esc(s.slice(at, pos)) + '<span class="' + (c ? 'c' : str ? 's' : ann ? 'nd' : num ? 'mi' : kw ? 'k' : prim ? 'kt' : 'nc') + '">' + esc(m) + '</span>';
      at = pos + m.length; return m;
    });
    return html + esc(s.slice(at));
  }
  var bad = {};
  function draw() {
    var s = area.value, n = s.split('\n').length, h = '';
    paint.innerHTML = colour(s) + '\n ';
    for (var i = 1; i <= n; i++) h += (bad[i] ? '<b>' + i + '</b>' : i) + '\n';
    nums.innerHTML = h;
  }
  function options() {
    pick.innerHTML = '<option value="mine">My code</option>' + (st.ex ? '<option value="ex"></option>' : '') +
      '<optgroup label="Samples">' + SAMPLES.map(function (s, i) { return '<option value="' + i + '">' + esc(s[0]) + '</option>'; }).join('') + '</optgroup>' +
      (st.slot === 'ex' ? '<optgroup label="This example"><option value="reset">Undo my changes</option></optgroup>' : '');
    if (st.ex) pick.querySelector('[value="ex"]').textContent = st.exName;
    pick.value = st.slot; pick.title = st.slot === 'ex' ? st.exName : 'My code';
  }
  function show(slot) {
    stop(); st.slot = slot; bad = {};
    area.value = slot === 'ex' ? st.ex : st.mine; input.value = slot === 'ex' ? st.exIn : st.mineIn;
    ver.value = version(); options(); draw(); el('.jr-ed').scrollTop = el('.jr-ed').scrollLeft = 0;
    state.textContent = ''; say('<p class="jr-hint">Write your code inside main(), then press Run or Ctrl+Enter. Common imports are added for you.</p>');
    tab('out'); save();
  }
  function example(name, code, inp, needs, throwing) {   // runs on Java 8, or on the oldest version it needs
    st.exVer = needs && +needs > +st.version ? needs : st.version;
    st.ex = st.exFrom = inMain(complete(code), throwing); st.exIn = inp || ''; st.exName = name; show('ex');
    if (st.exVer !== st.version) say('<p class="jr-hint">This example needs Java ' + st.exVer + ', so that version is selected.</p>');
  }
  function tab(t) {
    root.querySelectorAll('[data-t]').forEach(function (b) { b.setAttribute('aria-selected', b.dataset.t === t); });
    out.hidden = t !== 'out'; input.hidden = t !== 'in';
  }
  function say(html) { out.innerHTML = html; out.scrollTop = 0; }

  // ------------------------------------------------------------ Run
  var job = null, tick = 0;
  function stop() { if (job) { job.abort(); job = null; } clearInterval(tick); runBtn.textContent = '▶ Run'; runBtn.classList.remove('busy'); }
  function lineLinks(s) { return esc(s).replace(/\bline (\d+)/g, '<button type="button" class="jr-line" data-line="$1">line $1</button>'); }
  function compileText(s, prog) {
    return s.split('\n').map(function (l) {
      return l.replace(/^(?:<source>|[\w./-]*\.java):(\d+):\s*/, function (m, k) { var n = prog.line(+k); if (n && /error:/.test(l)) bad[n] = true; return n ? 'line ' + n + ': ' : ''; });
    }).join('\n').replace(/^Note: .*\n?/gm, '').trim();
  }
  var NEWER = /\brecord\s+\w+\s*[(<]|"""|\bvar\s+\w+\s*[=:]|\b(?:List|Set|Map)\.(?:of|copyOf|entry)\w*\(|\.toList\(\)|\bsealed\b|\bcase\b[^:\n]*->|\binstanceof\s+[\w.<>?]+\s+\w+|\.(?:isBlank|strip|repeat|lines)\(|ofVirtual|newVirtualThread/;
  function run() {
    if (job) { stop(); state.textContent = 'Stopped'; return; }
    var code = area.value, prog, mine, t0 = Date.now();
    tab('out'); bad = {}; draw();
    if (!code.trim()) { say('<p class="jr-hint">Write some code first.</p>'); return; }
    if (navigator.onLine === false) { state.textContent = ''; say('<p class="jr-hint">Running code needs an internet connection. Your code is saved here.</p>'); return; }
    prog = prepare(code); mine = job = new AbortController();
    runBtn.textContent = '■ Stop'; runBtn.classList.add('busy');
    say(''); state.textContent = 'Running…';
    tick = setInterval(function () { var s = Math.round((Date.now() - t0) / 1000); state.textContent = 'Running… ' + s + ' s'; if (s > 45) mine.abort(); }, 1000);
    var on = version();
    execute(on, prog.source, input.value, mine.signal).then(function (r) {
      if (job !== mine) return;
      stop();
      if (!r.built) {
        state.textContent = 'Did not compile';
        say('<pre class="jr-bad">' + lineLinks(compileText(r.compile, prog)) + '</pre>' + (+on < 17 && NEWER.test(code) ? '<p class="jr-hint">This code seems to use a newer Java. Choose Java 21 at the top and run it again.</p>' : '')); draw(); return;
      }
      var err = r.err.replace(/\n?Killed - execution timed out[^\n]*|\n?Program terminated with signal[^\n]*/g, '').replace(/\((?:example|prog|Main)\.java:(\d+)\)/g, function (m, k) { var n = prog.line(+k); return n ? '(line ' + n + ')' : '(added code)'; }).trim();
      var html = r.out ? '<pre>' + esc(r.out) + '</pre>' : '';
      if (err) html += '<pre class="jr-bad">' + lineLinks(err) + '</pre>';
      if (r.cut) html += '<p class="jr-hint">The output was too long, so the rest is not shown.</p>';
      if (r.late) html += '<p class="jr-hint">Stopped, because the program was still running after 20 seconds. Look for a loop that never ends.</p>';
      if (/NoSuchElementException/.test(err) && /System\.in/.test(code)) html += '<p class="jr-hint">The program wanted more input than it got. Type it in the Input tab and run again.</p>';
      if (!html) html = '<p class="jr-hint">' + (prog.empty || /\bvoid\s+main\s*\([^)]*\)[^{;]*\{\s*\}/.test(mask(code)) ? 'It compiled, but main() is empty. Add a line inside it, such as <code>System.out.println(…);</code>, to see a result.' : 'It ran and printed nothing.') + '</p>';
      state.textContent = (r.late ? 'Stopped' : r.code && err ? 'Ended with an error' : 'Done') + (r.ms ? ' in ' + (r.ms < 1000 ? r.ms + ' ms' : (r.ms / 1000).toFixed(1) + ' s') : '') + (r.on !== on ? ', on Java ' + r.on : '');
      say(html);
    }).catch(function () {
      if (job !== mine) return;
      stop(); state.textContent = 'Not run';
      say('<p class="jr-hint">The Java service could not be reached. Check your connection and try again in a minute. Your code is saved here.</p>');
    });
  }

  // ------------------------------------------------------------ typing
  function type(s) { if (!document.execCommand('insertText', false, s)) { area.setRangeText(s, area.selectionStart, area.selectionEnd, 'end'); area.dispatchEvent(new Event('input')); } }
  var leave = false;
  function lines(change) {                            // applies to each selected line, and Ctrl+Z still works
    var v = area.value, a = v.lastIndexOf('\n', area.selectionStart - 1) + 1, b = area.selectionEnd;
    if (b > a && v[b - 1] === '\n') b--;
    var e = v.indexOf('\n', b); if (e < 0) e = v.length;
    var before = v.slice(a, e), after = change(before.split('\n')).join('\n');
    if (before === after) return;
    area.setSelectionRange(a, e); type(after); area.setSelectionRange(a, a + after.length);
  }
  area.addEventListener('keydown', function (e) {
    var v = area.value, a = area.selectionStart, b = area.selectionEnd, c = e.ctrlKey || e.metaKey;
    if (e.isComposing) return;
    if (e.key === 'Escape') { leave = true; return; }
    if (e.key === 'Tab' && !leave && !c && !e.altKey) {
      e.preventDefault();
      if (e.shiftKey) lines(function (l) { return l.map(function (x) { return x.replace(/^( {1,4}|\t)/, ''); }); });
      else if (v.slice(a, b).indexOf('\n') >= 0) lines(function (l) { return l.map(function (x) { return x ? '    ' + x : x; }); });
      else type('    ');
    } else if (e.key === 'Enter' && !c && !e.shiftKey) {
      var line = v.slice(v.lastIndexOf('\n', a - 1) + 1, a), pad = /^\s*/.exec(line)[0], open = /[{(]\s*$/.test(line);
      e.preventDefault(); type('\n' + pad + (open ? '    ' : ''));
      if (open && /^[ \t]*[})]/.test(v.slice(b))) { var at = area.selectionStart; type('\n' + pad); area.setSelectionRange(at, at); }
    } else if (e.key === '}' && a === b) {
      var s = v.lastIndexOf('\n', a - 1) + 1;
      if (/^\s{4,}$/.test(v.slice(s, a))) { e.preventDefault(); area.setSelectionRange(a - 4, a); type('}'); }
    } else if (c && e.key === '/') {
      e.preventDefault();
      lines(function (l) { var on = l.every(function (x) { return !x.trim() || /^\s*\/\//.test(x); }); return l.map(function (x) { return !x.trim() ? x : on ? x.replace(/^(\s*)\/\/ ?/, '$1') : x.replace(/^(\s*)/, '$1// '); }); });
    }
    if (e.key !== 'Shift') leave = false;
  });
  area.addEventListener('blur', function () { leave = false; });
  area.addEventListener('input', function () { bad = {}; if (st.slot === 'ex') st.ex = area.value; else st.mine = area.value; draw(); later(); });
  input.addEventListener('input', function () { if (st.slot === 'ex') st.exIn = input.value; else st.mineIn = input.value; later(); });
  root.addEventListener('keydown', function (e) { if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') { e.preventDefault(); if (!job) run(); } });
  runBtn.addEventListener('click', run);
  ver.addEventListener('change', function () { if (st.slot === 'ex') st.exVer = ver.value; else st.version = ver.value; save(); });
  pick.addEventListener('change', function () {
    var v = pick.value;
    if (v === 'mine' || v === 'ex') show(v);
    else if (v === 'reset') { st.ex = st.exFrom; show('ex'); }
    else example(SAMPLES[v][0], SAMPLES[v][1], SAMPLES[v][2], SAMPLES[v][3]);
  });
  root.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    if (b.dataset.j === 'close') toggle(false);
    else if (b.dataset.j === 'mode') { st.mode = st.mode === 'side' ? 'float' : 'side'; layout(); save(); }
    else if (b.dataset.t) { tab(b.dataset.t); if (b.dataset.t === 'in') input.focus(); }
    else if (b.dataset.line) {
      var l = area.value.split('\n'), k = Math.min(+b.dataset.line, l.length), at = l.slice(0, k - 1).join('\n').length + (k > 1 ? 1 : 0);
      area.focus({ preventScroll: true }); area.setSelectionRange(at, at + l[k - 1].length);
      var ed = el('.jr-ed'), h = parseFloat(getComputedStyle(area).lineHeight); ed.scrollLeft = 0; ed.scrollTop = Math.max(0, (k - 1) * h - ed.clientHeight / 2);
    }
  });

  // ------------------------------------------------------------ open, close, width
  var MIN = 230;
  function topH() { return parseInt(getComputedStyle(document.documentElement).getPropertyValue('--top-h'), 10) || 60; }
  function box() {                                    // where the floating panel is now, in pixels
    var all = window.innerHeight, t = topH(), h = Math.round(Math.min(all - t, Math.max(MIN, st.h * all)));
    return { y: Math.round(Math.min(all - h, Math.max(t, st.y * all))), h: h };
  }
  function setBox(y, h) {
    var all = window.innerHeight, t = topH();
    h = Math.min(all - t, Math.max(MIN, h)); y = Math.min(all - h, Math.max(t, y));
    st.h = h / all; st.y = all - h - y < 2 ? 1 : y / all;
    place();
  }
  function place() {
    var on = st.mode === 'float', b = box();
    root.style.top = on ? b.y + 'px' : ''; root.style.height = on ? b.h + 'px' : '';
    document.documentElement.style.setProperty('--java-h', b.h + 'px');
  }
  function layout() {
    var w = Math.min(75, Math.max(30, st.w)), side = st.mode === 'side', m = el('.jr-mode');
    document.documentElement.style.setProperty('--java-w', w + 'vw');
    grip.setAttribute('aria-valuenow', Math.round(w)); grip.setAttribute('aria-valuemin', 30); grip.setAttribute('aria-valuemax', 75);
    root.hidden = !st.open; root.classList.toggle('float', !side);
    document.body.classList.toggle('java-open', st.open && side); document.body.classList.toggle('java-float', st.open && !side);
    m.textContent = side ? '❐' : '◨'; m.title = side ? 'Float over the page' : 'Put it beside the notes'; m.setAttribute('aria-label', m.title);
    if (topBtn) topBtn.setAttribute('aria-pressed', st.open);
    window.dispatchEvent(new Event('resize'));        // places this panel, and the video makes room
  }
  window.addEventListener('resize', place);
  var from = null;
  function toggle(on) {
    on = on === undefined ? !st.open : on;
    if (on === st.open) return;
    if (on) from = document.activeElement; else stop();
    st.open = on; layout();
    if (on) {
      if (window.innerWidth > 900) area.focus({ preventScroll: true });
      var at = area.value.indexOf('// testing code\n        \n') + 24;
      if (at > 24) { area.setSelectionRange(at, at); }   // ready to type inside main
    }
    else if (from && document.contains(from)) from.focus({ preventScroll: true });
  }
  function track(e, target, move) {                   // follows the pointer until it is released
    if (e.button) return;
    e.preventDefault(); target.setPointerCapture(e.pointerId); document.body.classList.add('java-drag');
    var y0 = e.clientY;
    function mv(ev) { move(ev.clientY - y0, ev); }
    function end() { target.removeEventListener('pointermove', mv); target.removeEventListener('pointerup', end); target.removeEventListener('pointercancel', end); document.body.classList.remove('java-drag'); save(); }
    target.addEventListener('pointermove', mv); target.addEventListener('pointerup', end); target.addEventListener('pointercancel', end);
  }
  function half() { st.y = 1; st.h = 0.5; place(); save(); }
  var head = el('.jr-head');
  head.addEventListener('pointerdown', function (e) {
    if (st.mode !== 'float' || e.target.closest('button, select')) return;
    var b = box(); track(e, head, function (dy) { setBox(b.y + dy, b.h); });
  });
  head.addEventListener('dblclick', function (e) { if (st.mode === 'float' && !e.target.closest('button, select')) half(); });
  el('.jr-move').addEventListener('keydown', function (e) {
    var d = { ArrowUp: -40, ArrowDown: 40 }[e.key]; if (!d) return;
    e.preventDefault(); var b = box(); setBox(b.y + d, b.h); save();
  });
  function stretch(edge, b, dy) {                     // the other edge stays where it is
    if (edge === 't') { dy = Math.min(b.h - MIN, Math.max(topH() - b.y, dy)); setBox(b.y + dy, b.h - dy); }
    else setBox(b.y, Math.min(window.innerHeight - b.y, b.h + dy));
  }
  root.querySelectorAll('.jr-edge').forEach(function (g) {
    g.addEventListener('pointerdown', function (e) { var b = box(); track(e, g, function (dy) { stretch(g.dataset.e, b, dy); }); });
    g.addEventListener('dblclick', half);
    g.addEventListener('keydown', function (e) { var d = { ArrowUp: -40, ArrowDown: 40 }[e.key]; if (d) { e.preventDefault(); stretch(g.dataset.e, box(), d); save(); } });
  });
  grip.addEventListener('pointerdown', function (e) {
    track(e, grip, function (dy, ev) { st.w = Math.min(75, Math.max(30, 100 - 100 * ev.clientX / window.innerWidth)); if (Math.abs(st.w - 50) < 1.5) st.w = 50; layout(); });
  });
  grip.addEventListener('dblclick', function () { st.w = 50; layout(); save(); });
  grip.addEventListener('keydown', function (e) { var d = { ArrowLeft: 5, ArrowRight: -5 }[e.key]; if (d) { e.preventDefault(); st.w = Math.min(75, Math.max(30, st.w + d)); layout(); save(); } });
  if (topBtn) topBtn.addEventListener('click', function () { toggle(); });
  document.addEventListener('keydown', function (e) {
    if (e.ctrlKey || e.metaKey || e.altKey || e.key.toLowerCase() !== 'j' || /input|textarea|select/i.test(document.activeElement.tagName)) return;
    e.preventDefault(); toggle();
  });

  // ------------------------------------------------------------ "Try it" on the examples that compile
  var ok = {}, page = document.getElementById('main');
  (window.NOTES_JAVA_OK || '').split(' ').forEach(function (k) { var p = k.replace('!', '').split(':'); ok[p[0]] = { on: p[1] || '8', throwing: k.indexOf('!') > 0 }; });   // code:version, and ! when main() throws
  function mark() {
    page.querySelectorAll('.code-bar:not([data-java])').forEach(function (bar) {
      bar.dataset.java = '1';
      var code = bar.parentNode.querySelector('code');
      if (!code || bar.firstElementChild.textContent !== 'java' || !ok[key(code.textContent)]) return;
      var it = ok[key(code.textContent)];
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'copy jr-try'; b.textContent = '▶ Try it'; b.title = 'Open in the Java editor';
      b.addEventListener('click', function (e) {
        e.stopPropagation();
        var card = bar.closest('.qcard'), h = card && card.querySelector('h3');
        toggle(true); example(h ? h.textContent : 'Example from the notes', code.textContent, '', it.on, it.throwing);
      });
      bar.insertBefore(b, bar.querySelector('.copy'));
    });
  }
  if (page) { new MutationObserver(mark).observe(page, { childList: true, subtree: true }); mark(); }

  show(st.slot); layout();
  window.NotesJava = { open: function () { toggle(true); }, close: function () { toggle(false); }, load: function (name, code, inp, needs) { toggle(true); example(name, code, inp, needs); } };
})();
