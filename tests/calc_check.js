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
const BASE = { price: 508500, down: 275900, rate: 7.21, mom: 1400, bro: 800, sis: 800, grow: 3, sell: 7, rule: 'bought', gpPct: 50 };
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

// Every rule hands out exactly what the family owns, no more and no less.
['bought', 'back', 'share'].forEach(rule => {
  const R = calc.model(Object.assign({}, BASE, { rule }));
  [1, 5, 10, 30].forEach(y => {
    const A = calc.at(R, y);
    [1, 0.93].forEach(keep => {
      const s = calc.split(R, A.value * keep, A.owed);
      near(rule + ', year ' + y + (keep < 1 ? ', sold' : ', on paper') + ': the parts add up',
        s.gp + s.mom + s.bro + s.sis, Math.max(0, A.value * keep - A.owed), 0.01);
      yes(rule + ', year ' + y + (keep < 1 ? ', sold' : ', on paper') + ': nobody is below zero',
        s.gp >= 0 && s.mom >= 0 && s.bro >= 0 && s.sis >= 0);
    });
  });
});

// Each rule, checked by hand at year 5.
const paper = rule => { const R = calc.model(Object.assign({}, BASE, { rule })); const A = calc.at(R, 5); return calc.split(R, A.value, A.owed); };
const V5 = 508500 * Math.pow(1.03, 5), O5 = balance(60), frac = 275900 / 508500;
near('"bought": Grandma and Grandpa own their part of the house', paper('bought').gp, frac * V5, 0.01);
near('"bought": Mom', paper('bought').mom, ((1 - frac) * V5 - O5) * 1400 / 3000, 0.01);
near('"back": Grandma and Grandpa get what they put in', paper('back').gp, 275900, 0.01);
near('"back": Brother', paper('back').bro, (V5 - O5 - 275900) * 800 / 3000, 0.01);
near('"share" at 50%: Grandma and Grandpa own half', paper('share').gp, (V5 - O5) / 2, 0.01);
near('"share" at 50%: Sister', paper('share').sis, (V5 - O5) / 2 * 800 / 3000, 0.01);

// Odd inputs must not break it.
const Z = calc.model(Object.assign({}, BASE, { rate: 0 }));
near('at 0% interest the payment is the loan divided by 360', Z.pi, L / 360, 1e-9);
near('at 0% interest nothing is owed at the end', Z.bal[360], 0, 0.01);
const C = calc.model(Object.assign({}, BASE, { down: 999999 }));
near('more house money than the price means no loan', C.loan, 0, 0);
const N = calc.model(Object.assign({}, BASE, { mom: 0, bro: 0, sis: 0 }));
near('nobody paying: the shares fall back to thirds', N.share.mom, 1 / 3, 1e-12);
const D = calc.model(Object.assign({}, BASE, { grow: -5, rule: 'bought' }));
const sd = calc.split(D, calc.at(D, 10).value * 0.93, calc.at(D, 10).owed);
yes('falling prices: nobody is below zero', sd.gp >= 0 && sd.mom >= 0 && sd.bro >= 0 && sd.sis >= 0);

console.log(failed ? '\n' + failed + ' CHECK(S) FAILED' : '\nALL CHECKS PASSED');
process.exit(failed ? 1 : 0);
