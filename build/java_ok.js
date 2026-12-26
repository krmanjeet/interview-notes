// Compiles every Java example in the notes the way the Java editor does, and lists the ones that
// compile in assets/java-ok.js, so that only those get a "Try it" button.  Needs a JDK (21 or newer).
// Run after build.py:   node build/java_ok.js
const fs = require('fs'), os = require('os'), path = require('path'), { execFileSync } = require('child_process');
const root = path.dirname(__dirname), { prepare, complete, inMain, key } = require(path.join(root, 'assets', 'java.js'));
const unhtml = s => s.replace(/<[^>]+>/g, '').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#(x?)([0-9a-f]+);/gi, (m, x, n) => String.fromCodePoint(parseInt(n, x ? 16 : 10))).replace(/&amp;/g, '&');
const blocks = new Map();
let total = 0;
for (const f of fs.readdirSync(path.join(root, 'data')).filter(f => f.startsWith('a-'))) {
  global.window = { NOTES_LOAD: (slug, map) => {
    for (const id in map) for (const m of String(map[id]).matchAll(/<span>java<\/span>[\s\S]*?<code>([\s\S]*?)<\/code>/g)) {
      const code = unhtml(m[1]); total++; if (!blocks.has(key(code))) blocks.set(key(code), { id, code });
    }
  } };
  new Function('window', fs.readFileSync(path.join(root, 'data', f), 'utf8'))(global.window);
}
const ok = [];
let bad = [...blocks.keys()].map(k => [k, '']);
for (const throwing of [false, true]) {      // main() gets "throws Exception" only where the code needs it
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'notes-java-'));
  for (const [k] of bad) fs.writeFileSync(path.join(dir, k + '.java'), prepare(inMain(complete(blocks.get(k).code), throwing)).source);
  const report = execFileSync('java', [path.join(__dirname, 'CompileAll.java'), dir], { encoding: 'utf8', maxBuffer: 1 << 28 });
  bad = [];
  for (const line of report.trim().split(/\r?\n/)) { const [k, why, on] = line.split('\t'); if (why === 'ok') ok.push(k + (on === '8' ? '' : ':' + on) + (throwing ? '!' : '')); else bad.push([k, why]); }
  fs.rmSync(dir, { recursive: true });
}
fs.writeFileSync(path.join(root, 'assets', 'java-ok.js'), "/* made by build/java_ok.js: Java examples that compile, with the oldest Java for those that need more than 8, and ! when main() throws */\nwindow.NOTES_JAVA_OK='" + ok.sort().join(' ') + "';\n");
console.log(total + ' Java examples, ' + blocks.size + ' different, ' + ok.length + ' compile, ' + ['11', '17', '21'].map(v => ok.filter(k => k.replace('!', '').endsWith(':' + v)).length + ' need Java ' + v).join(', ') + ', ' + ok.filter(k => k.endsWith('!')).length + ' with a main() that throws');
if (process.argv[2]) fs.writeFileSync(process.argv[2], bad.map(([k, why]) => k + '\t' + why + '\t' + blocks.get(k).id + '\n' + blocks.get(k).code + '\n----').join('\n'));
