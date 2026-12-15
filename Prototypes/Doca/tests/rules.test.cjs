const test = require('node:test');
const assert = require('node:assert/strict');
const r = JSON.parse(require('node:fs').readFileSync(process.env.DOCK_RULES, 'utf8'));
test('baked floor and sound masks', () => {
  const n = r.rows.join('').length;
  assert.equal(r.route.length, n*n);
  assert.equal(r.senses.length, n*n*3);
  const i = (18*n+21)*3, bits = parseInt(r.senses.slice(i,i+3),16);
  assert.ok((bits & 1) && (bits & 64) && !(bits & 32));
  assert.equal(r.route[21*n+18],'0');
});
test('alert, solo balance, carrying and contested hold', () => {
  assert.deepEqual(r.alert[0][0][1],[1,80]);
  assert.deepEqual(r.alert[2][1][0],[3,120]);
  assert.deepEqual(r.alert[3][1][0],[0,0]);
  assert.equal(r.bot[2|16],4);
  assert.equal(r.target,9);
  assert.equal(r.pickup[2][2],-1);
  assert.equal(r.deliver[r.pickup[0][2]],5);
  assert.ok(Math.abs(r.hold/r.hz-3)<=1/r.hz);
});
