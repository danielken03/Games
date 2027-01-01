// Tests for blocks/core.js:  node tools/test_blocks.js [boards per size]
// With "print N size" it writes N boards' X's for tools/blocks_solver.cpp instead.
const B = require('../blocks/core.js'), a = process.argv;
if (a[2] === 'print') { const out = []; for (let i = 0; i < +a[3]; i++) out.push(a[4] + ' ' + B.make(+a[4], 'p' + i).x.join(' ')); process.stdout.write(out.join('\n') + '\n', () => process.exit()); return; }
const N = +a[2] || 20000; let bad = 0;
for (const size of [6, 9]) {
  const S = B.SIZES[size], seen = new Set(), t0 = Date.now(), use = new Array(size * size).fill(0); let slow = 0;
  const cells = S.set.reduce((s, k) => s + B.P[k].length, 0); if (cells + S.x !== size * size) { bad++; console.log(size, 'pieces do not add up'); }
  for (let i = 0; i < N; i++) {
    const t = performance.now(), b = B.make(size, 't' + i); slow = Math.max(slow, performance.now() - t);
    if (b.x.length !== S.x || !B.solved(size, b.x, b.answer)) { bad++; console.log('BAD', size, i); }
    if (B.solved(size, b.x, b.answer.slice(1)) || B.solved(size, b.x, [...b.answer.slice(1), b.answer[1]])) { bad++; console.log('accepted a wrong answer', size, i); }
    seen.add(b.x.join()); for (const q of b.x) use[q]++;
  }
  console.log(`${size}x${size}: ${N} boards, ${seen.size} different, ${((Date.now() - t0) / N).toFixed(3)} ms each, slowest ${slow.toFixed(1)} ms; X's per square ${(Math.min(...use) / N * 100).toFixed(1)}% to ${(Math.max(...use) / N * 100).toFixed(1)}%`);
}
if (JSON.stringify(B.make(9, 'same')) !== JSON.stringify(B.make(9, 'same'))) { bad++; console.log('same seed, different board'); }
console.log(bad ? bad + ' problems' : 'ok'); process.exit(bad ? 1 : 0);
