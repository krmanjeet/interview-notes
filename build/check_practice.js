// Runs every Java example of build/programming_practice.txt (compiled for Java 8, the way the editor does it) and
// compares each printed line with the comment after its println.  Needs a JDK (21 or newer).   node build/check_practice.js
const fs = require('fs'), os = require('os'), path = require('path'), { execFileSync } = require('child_process');
const { prepare, complete, inMain, key } = require('../assets/java.js');
const listed = fs.readFileSync(path.join(__dirname, '..', 'assets', 'java-ok.js'), 'utf8').split(/[' ]/);
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'practice-')), want = {};
let q = 0, n = 0, title = '';
const text = fs.readFileSync(path.join(__dirname, 'programming_practice.txt'), 'utf8').replace(/\r/g, '');
for (const part of text.split(/^(?=\? )/m).slice(1)) {
  q++; title = part.split('\n')[0].slice(2);
  for (const m of part.matchAll(/```java\n([\s\S]*?)```/g)) {
    const id = String(q).padStart(2, '0') + '-' + String(++n).padStart(3, '0');
    const lines = m[1].split('\n').filter(l => /System\.out\.println\(/.test(l));
    want[id] = { title, lines: lines.map(l => { const c = /;\s*\/\/ (.*)$/.exec(l); return c ? c[1].trim() : null; }) };
    fs.writeFileSync(path.join(dir, id + '.java'), prepare(inMain(complete(m[1]), listed.some(k => k.startsWith(key(m[1])) && k.endsWith('!')))).source);
  }
}
const out = JSON.parse(execFileSync('java', [path.join(__dirname, 'RunAll.java'), dir], { encoding: 'utf8', maxBuffer: 1 << 26 }));
fs.rmSync(dir, { recursive: true });
let bad = 0, checked = 0;
for (const id in want) {
  const got = out[id].replace(/\r/g, '').replace(/\n$/, '').split('\n'), w = want[id].lines;
  checked += w.length;
  if (w.includes(null) || !w.length || w.join('\n') !== got.join('\n')) { bad++; console.log('\n' + id, want[id].title, '\n  shown:', w, '\n  got:  ', got.slice(0, 12)); }
}
console.log(q + ' questions, ' + n + ' examples, ' + checked + ' printed lines checked, ' + bad + ' examples with a problem');
process.exitCode = bad || !n ? 1 : 0;
