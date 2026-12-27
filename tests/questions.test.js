const assert = require('assert');
const { QUESTIONS: Q, DOTS, mean, day, dueDay, pickNext, grade, byType } = require('../app/src/main/assets/questions.js');
const D = 864e5, T = new Date(2027, 0, 10, 8).getTime(), ids = a => a.map(q => q.id);
assert.equal(new Set(ids(Q)).size, Q.length);
for (const q of Q) {
  for (const k of ['type', 'field', 'title', 'why', 'change', 'say']) assert(q[k], q.id + k);
  if (q.kind === 'spot') {
    assert.equal(q.slides.length, 4); assert(q.slides.at(-1).claim && !q.slides.at(-1).lines);
    let hit = 0;
    q.slides.forEach((s, i) => (s.lines || []).forEach((l, j) => { assert(l[2] || l[1], q.id + l[0]); if (l[2]) hit++; assert.equal(grade(q, [i, j]), !!l[2]); }));
    assert(hit >= 1 && hit <= 2); assert.equal(grade(q, null), false);
  } else {
    assert.equal(q.claims.length, 3); assert(q.claims.some(c => c[1]) && q.claims.some(c => !c[1])); assert(q.claims.every(c => c[2]));
    const a = q.claims.map(c => c[1]); assert(grade(q, a)); assert(!grade(q, [null, a[1], a[2]])); assert(!grade(q, a.map(x => !x)));
  }
}
// 図と文の一致
assert(Math.round(mean(DOTS.a)) === 6 && Math.round(mean(DOTS.b)) === 9 && Math.max(...DOTS.a) > mean(DOTS.b));
const bif = .3 * 90 / .7; assert.equal(Math.round(40 / (90 + bif) * 100), 31); assert.equal(Math.round(bif / 10), 4);
// CP932 にない文字を使わない
const all = require('fs').readFileSync(__dirname + '/../app/src/main/assets/questions.js', 'utf8') + require('fs').readFileSync(__dirname + '/../app/src/main/assets/index.html', 'utf8');
const dec = new TextDecoder('shift_jis'), ok = new Set(); for (let a = 0x81; a < 0xfd; a++) for (let b = 0x40; b < 0xfd; b++) for (const c of dec.decode(Uint8Array.of(a, b))) ok.add(c);
assert.deepEqual([...new Set(all)].filter(c => c > '\x7e' && !ok.has(c)), []);
// 復習の日
const L = (id, back, k) => ({ id, t: T - back * D, ok: k });
assert.equal(dueDay([], 'flask-n'), null);
assert.equal(dueDay([L('flask-n', 0, false)], 'flask-n') - day(T), 2);
assert.equal(dueDay([L('flask-n', 0, true)], 'flask-n') - day(T), 7);
assert.equal(dueDay([L('flask-n', 9, true), L('flask-n', 0, true)], 'flask-n') - day(T), 21);
assert.equal(dueDay([L('flask-n', 9, true), L('flask-n', 0, false)], 'flask-n') - day(T), 2);
assert.equal(day(new Date(2027, 0, 11, 0, 5)) - day(new Date(2027, 0, 10, 23, 55)), 1); assert.equal(day(new Date(2027, 0, 10, 23, 55)), day(new Date(2027, 0, 10, 0, 5)));
// 出題順
const first = ids(pickNext([], T)); assert.equal(first.length, 3);
const second = ids(pickNext(first.map(i => L(i, 0, true)), T)); assert(second.every(i => !first.includes(i)));
assert.equal(ids(pickNext([L(first[0], 2, false)], T))[0], first[0]);
assert.notEqual(ids(pickNext([L(first[0], 1, false)], T))[0], first[0]);
const every = Q.map((q, i) => L(q.id, 0, i !== 4)); assert.equal(ids(pickNext(every, T))[0], Q[4].id);
assert.deepEqual(byType([L('flask-n', 1, false), L('flask-n', 0, true), L('bp-nonsig', 0, true), L('unknown', 0, true)]).slice(0, 2), [{ type: '繰り返しの単位', ok: 1, n: 2 }, { type: '有意差なしの解釈', ok: 1, n: 1 }]);
console.log('questions OK');
