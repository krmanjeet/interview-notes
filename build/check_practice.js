// Runs every Java example of the four practice files (compiled for Java 8, the way the editor does it) and
// compares each printed line with the comment after its println.  Needs a JDK (21 or newer).   node build/check_practice.js
const fs = require('fs'), os = require('os'), path = require('path'), { execFileSync } = require('child_process');
const { prepare, complete, inMain } = require('../assets/java.js');
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'practice-')), want = {};
let n = 0, skipped = 0;
for (const file of ['programming_practice', 'executor_framework', 'advanced_questions', 'hibernate_struts']) {
  const text = fs.readFileSync(path.join(__dirname, file + '.txt'), 'utf8').replace(/\r/g, ''), before = n;
  let q = 0;
  for (const part of text.split(/^(?=\? )/m).slice(1)) {
    q++; const title = part.split('\n')[0].slice(2);
    for (const m of part.matchAll(/```java\n([\s\S]*?)```/g)) {
      const lines = m[1].split('\n').filter(l => /System\.out\.println\(/.test(l));
      if (/^@(?:Bean|Configuration)/.test(m[1]) || (file === 'hibernate_struts' && !lines.length)) { skipped++; continue; }      // Spring, Hibernate and Struts need their libraries
      const id = file[0] + String(q).padStart(2, '0') + '-' + String(++n).padStart(3, '0') + (/VirtualThread/.test(m[1]) ? '-21' : '');
      want[id] = { title, lines: lines.map(l => { const c = /;\s*\/\/ (.*)$/.exec(l); return c ? c[1].trim() : null; }) };
      fs.writeFileSync(path.join(dir, id + '.java'), prepare(inMain(complete(m[1]))).source);
    }
  }
  console.log(file + ': ' + q + ' questions, ' + (n - before) + ' examples');
}
const out = JSON.parse(execFileSync('java', [path.join(__dirname, 'RunAll.java'), dir], { encoding: 'utf8', maxBuffer: 1 << 26 }));
fs.rmSync(dir, { recursive: true });
let bad = 0, checked = 0;
for (const id in want) {
  const got = out[id].replace(/\r/g, '').replace(/\n$/, '').split('\n'), w = want[id].lines;
  checked += w.length;
  if (w.includes(null) || !w.length || w.join('\n') !== got.join('\n')) { bad++; console.log('\n' + id, want[id].title, '\n  shown:', w, '\n  got:  ', got.slice(0, 12)); }
}
console.log(n + ' examples, ' + skipped + ' library examples not run, ' + checked + ' printed lines checked, ' + bad + ' examples with a problem');
process.exitCode = bad || !n ? 1 : 0;
