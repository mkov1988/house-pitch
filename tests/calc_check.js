// Checks the arithmetic of the "What comes back" calculator (assets/calc.js) against the textbook loan formulas.
// Run: node tests/calc_check.js
'use strict';
const path = require('path');
const calc = require(path.join(__dirname, '..', 'assets', 'calc.js'));

let failed = 0;
function near(label, got, want, tol) {
  const ok = Math.abs(got - want) <= tol;
  if (!ok) failed++;
  console.log((ok ? 'ok   ' : 'FAIL ') + label + ': ' + got.toFixed(2) + (ok ? '' : '  (wanted ' + want.toFixed(2) + ')'));
}
function yes(label, ok) { if (!ok) failed++; console.log((ok ? 'ok   ' : 'FAIL ') + label); }

// The slideshow's starting numbers.
const BASE = { price: 508500, down: 275900, rate: 7.21, mom: 1400, bro: 800, sis: 800, grow: 3, sell: 7 };
const M = calc.model(BASE);

// Textbook formulas, written out separately from the calculator's month-by-month loop.
const L = BASE.price - BASE.down, i = BASE.rate / 1200, n = 360;
const pay = L * i / (1 - Math.pow(1 + i, -n));
const balance = k => L * Math.pow(1 + i, k) - pay * (Math.pow(1 + i, k) - 1) / i;

near('loan', M.loan, 232600, 0.001);
near('monthly loan payment', M.pi, pay, 0.001);
near('monthly loan payment, in dollars', M.pi, 1580.44, 0.01);
near('monthly bill (loan, tax and insurance, repair fund)', M.need, 3000, 0.5);
[1, 5, 10, 20, 29].forEach(y => near('owed after ' + y + ' years', M.bal[12 * y], balance(12 * y), 0.01));
near('owed after 30 years', M.bal[360], 0, 0.01);
near('all the principal is paid by the end', M.cumP[360], L, 0.01);
near('all the interest paid by the end', M.cumI[360], pay * n - L, 0.05);
near('principal paid in year 1', M.cumP[12], L - balance(12), 0.01);
near('principal paid in year 1, in dollars', M.cumP[12], 2269, 1);
near('shares of the monthly bill add up to 1', M.share.mom + M.share.bro + M.share.sis, 1, 1e-12);
near("Mom's share of the monthly bill", M.share.mom, 1400 / 3000, 1e-12);

const A1 = calc.at(M, 1), A5 = calc.at(M, 5);
near('an average month of year 1: principal + interest = the payment', A1.mPrin + A1.mInt, pay, 0.001);
near("Mom's part of the pay-down, a month, in year 1", A1.mPrin * M.share.mom, 88.23, 0.01);
near('house value after 5 years at 3% a year', A5.value, 508500 * Math.pow(1.03, 5), 0.001);

// The split hands out exactly what the family owns, no more and no less.
[1, 5, 10, 30].forEach(y => {
  const A = calc.at(M, y);
  [1, 0.93].forEach(keep => {
    const s = calc.split(M, A.value * keep, A.owed), tag = 'year ' + y + (keep < 1 ? ', sold' : ', on paper');
    near(tag + ': the parts add up', s.gp + s.mom + s.bro + s.sis, Math.max(0, A.value * keep - A.owed), 0.01);
    yes(tag + ': nobody is below zero', s.gp >= 0 && s.mom >= 0 && s.bro >= 0 && s.sis >= 0);
  });
});

// The split, checked by hand at year 5: each side owns the part of the house its money paid for.
const V5 = 508500 * Math.pow(1.03, 5), O5 = balance(60), frac = 275900 / 508500;
const paper5 = calc.split(M, A5.value, A5.owed), sold5 = calc.split(M, A5.value * 0.93, A5.owed);
near('on paper: Grandma and Grandpa own their part of the house', paper5.gp, frac * V5, 0.01);
near('on paper: Mom', paper5.mom, ((1 - frac) * V5 - O5) * 1400 / 3000, 0.01);
near('sold: Brother', sold5.bro, ((1 - frac) * V5 * 0.93 - O5) * 800 / 3000, 0.01);
near('sold: Mom, in dollars', sold5.mom, 14625, 1);
// What comes back is what was paid down, plus the gain on that part of the house, minus its selling costs.
near('sold: Mom = paid down + gain - selling costs', sold5.mom,
  (1400 / 3000) * (A5.cumPrin + (1 - frac) * (V5 - 508500) - (1 - frac) * V5 * 0.07), 0.01);

// The year-by-year curve the charts draw is the same arithmetic, one year at a time.
const CV = calc.curve(M);
yes('the curve has 30 years of everything', [CV.back.gp, CV.back.mom, CV.back.bro, CV.back.sis, CV.prin, CV.int].every(v => v.length === 30));
near('curve: Mom, sold after 5 years', CV.back.mom[4], sold5.mom, 1e-9);
near('curve: Grandma and Grandpa, sold after 1 year', CV.back.gp[0], calc.split(M, calc.at(M, 1).value * 0.93, calc.at(M, 1).owed).gp, 1e-9);
near('curve: pay-down a month in year 1', CV.prin[0], A1.mPrin, 1e-9);
near('curve: interest a month in year 30', CV.int[29], calc.at(M, 30).mInt, 1e-9);
yes('curve: the pay-down grows every year', CV.prin.every((v, k) => k === 0 || v > CV.prin[k - 1]));
yes('curve: the interest shrinks every year', CV.int.every((v, k) => k === 0 || v < CV.int[k - 1]));
near('curve: the pay-down overtakes the interest in year 21', CV.prin.findIndex((v, k) => v >= CV.int[k]) + 1, 21, 0);

// Someone moves out and is paid out over a few years.
const bm = calc.buyout(M, 'mom', 23400, 5);
near('Mom moves out: paid out a month over 5 years', bm.perMonth, 390, 1e-9);
near('Mom moves out: what Brother and Sister pay now', bm.before, 1600, 1e-9);
near('Mom moves out: what they pay after', bm.after, M.need + 390, 1e-9);
const bg = calc.buyout(M, 'gp', 319800, 10);
near('Grandma and Grandpa move out: paid out a month over 10 years', bg.perMonth, 2665, 1e-9);
near('Grandma and Grandpa move out: the three payers pay the same house bill as before', bg.before, 3000, 1e-9);
near('nothing to pay out means nothing added', calc.buyout(M, 'sis', 0, 5).after, M.need, 1e-9);

// Odd inputs must not break it.
const Z = calc.model(Object.assign({}, BASE, { rate: 0 }));
near('at 0% interest the payment is the loan divided by 360', Z.pi, L / 360, 1e-9);
near('at 0% interest nothing is owed at the end', Z.bal[360], 0, 0.01);
const C = calc.model(Object.assign({}, BASE, { down: 999999 }));
near('more house money than the price means no loan', C.loan, 0, 0);
const N = calc.model(Object.assign({}, BASE, { mom: 0, bro: 0, sis: 0 }));
near('nobody paying: the shares fall back to thirds', N.share.mom, 1 / 3, 1e-12);
const D = calc.model(Object.assign({}, BASE, { grow: -5 }));
const sd = calc.split(D, calc.at(D, 10).value * 0.93, calc.at(D, 10).owed);
yes('falling prices: nobody is below zero', sd.gp >= 0 && sd.mom >= 0 && sd.bro >= 0 && sd.sis >= 0);

console.log(failed ? '\n' + failed + ' CHECK(S) FAILED' : '\nALL CHECKS PASSED');
process.exit(failed ? 1 : 0);
