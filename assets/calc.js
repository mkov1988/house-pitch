// The "What comes back" calculator on the family agreement page.
// It only does arithmetic on the numbers on the page. Nothing is sent anywhere and nothing is saved.
(function (root) {
  'use strict';
  var MONTHS = 360;      // a 30-year loan
  var TAXINS = 0.0235;   // property tax and insurance: share of the price per year (same as the slideshow)
  var REPAIR = 0.01;     // repair fund: share of the price per year (same as the slideshow)
  var PAYERS = ['mom', 'bro', 'sis'];

  function clamp(v, lo, hi) { v = +v; if (!isFinite(v)) v = lo; return Math.min(hi, Math.max(lo, v)); }

  // The loan, month by month, and each person's share of the monthly bill.
  function model(S) {
    var price = clamp(S.price, 0, 1e9), down = clamp(S.down, 0, price), loan = price - down;
    var i = clamp(S.rate, 0, 100) / 1200;
    var f = i > 0 ? i / (1 - Math.pow(1 + i, -MONTHS)) : 1 / MONTHS;
    var pi = loan * f, bal = [loan], cumP = [0], cumI = [0], b = loan, m, it, p;
    for (m = 1; m <= MONTHS; m++) {
      it = b * i; p = Math.min(b, pi - it); b -= p; if (b < 0.005) b = 0;
      bal.push(b); cumP.push(cumP[m - 1] + p); cumI.push(cumI[m - 1] + it);
    }
    var pay = {}, share = {}, payIn = 0;
    PAYERS.forEach(function (k) { pay[k] = clamp(S[k], 0, 1e7); payIn += pay[k]; });
    PAYERS.forEach(function (k) { share[k] = payIn > 0 ? pay[k] / payIn : 1 / 3; });
    var ti = price * TAXINS / 12, rep = price * REPAIR / 12;
    return {
      price: price, down: down, loan: loan, i: i, f: f, pi: pi, bal: bal, cumP: cumP, cumI: cumI,
      ti: ti, rep: rep, need: pi + ti + rep, pay: pay, payIn: payIn, share: share,
      grow: clamp(S.grow, -50, 50) / 100, sell: clamp(S.sell, 0, 100) / 100,
      rule: S.rule === 'back' || S.rule === 'share' ? S.rule : 'bought', gpPct: clamp(S.gpPct, 0, 100) / 100
    };
  }

  // The picture after y years: what the house is worth, what the bank is owed,
  // and where an average month's loan payment went during year y.
  function at(M, y) {
    var m = 12 * y, m0 = m - 12;
    return {
      y: y, value: M.price * Math.pow(1 + M.grow, y), owed: M.bal[m], cumPrin: M.cumP[m],
      mPrin: (M.cumP[m] - M.cumP[m0]) / 12, mInt: (M.cumI[m] - M.cumI[m0]) / 12
    };
  }

  // Who gets what out of a house worth `worth` (selling costs already taken off, if it is being sold)
  // while the bank is still owed `owed`.
  function split(M, worth, owed) {
    var left = worth - owed, gp, rest, frac;
    if (M.rule === 'back') {            // Grandma and Grandpa get their money back first
      gp = Math.min(Math.max(left, 0), M.down); rest = Math.max(0, left - gp);
    } else if (M.rule === 'share') {    // Grandma and Grandpa own a set share of what the family owns
      left = Math.max(0, left); gp = left * M.gpPct; rest = left - gp;
    } else {                            // each side owns the part of the house it bought
      frac = M.price > 0 ? M.down / M.price : 0;
      gp = frac * worth; rest = (1 - frac) * worth - owed;
      if (rest < 0) { gp = Math.max(0, gp + rest); rest = 0; }
    }
    var out = { gp: gp, rest: rest, left: Math.max(0, left) };
    PAYERS.forEach(function (k) { out[k] = rest * M.share[k]; });
    return out;
  }

  var api = { model: model, at: at, split: split };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; return; }
  root.HouseCalc = api;

  // ---------- the page ----------
  var d = root.document, box = d && d.getElementById('calcbox');
  if (!box) return;
  var NAME = { gp: 'Grandma and Grandpa', mom: 'Mom', bro: 'Brother', sis: 'Sister' };
  var DEF = { 'c-mom': 1400, 'c-bro': 800, 'c-sis': 800, 'c-rate': 7.21, 'c-price': 508500, 'c-down': 275900, 'c-grow': 3, 'c-sell': 7, 'c-gp': 50, 'c-years': 5 };
  function $(id) { return d.getElementById(id); }
  function each(sel, fn) { [].forEach.call(box.querySelectorAll(sel), fn); }
  var DOLLARS = { 'c-mom': 1, 'c-bro': 1, 'c-sis': 1, 'c-price': 1, 'c-down': 1 };
  function num(id) { var v = parseFloat(String($(id).value).replace(/[^0-9.\-]/g, '')); return isFinite(v) ? v : 0; }
  function show(id, v) { $(id).value = DOLLARS[id] ? Math.round(Math.max(0, v)).toLocaleString('en-US') : String(v); }
  function picked(name) { var r = box.querySelector('input[name="' + name + '"]:checked'); return r ? r.value : ''; }
  function money(n) { return (n < 0 ? '\u2212$' : '$') + Math.abs(n).toLocaleString('en-US'); }
  function usd(n) { return money(Math.round(n)); }
  // Big numbers are estimates, so they are rounded: to $100 above $2,000, to $10 above $200.
  function rb(n) { var a = Math.abs(n), s = a >= 2000 ? 100 : a >= 200 ? 10 : 1; return Math.round(n / s) * s; }
  function big(n) { return money(rb(n)); }
  function pct(x) { return x > 0 && x < 0.005 ? 'under 1%' : Math.round(x * 100) + '%'; }
  function yrs(y) { return y + (y === 1 ? ' year' : ' years'); }
  function tidy(n) { return String(Math.round(n * 100) / 100); }
  function el(tag, cls, text) { var e = d.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function p(host, text, cls) { var e = el('p', cls, text); host.appendChild(e); return e; }
  function line(host, label, figure, cls) { var li = el('li', cls); li.appendChild(el('span', '', label)); li.appendChild(el('b', '', figure)); host.appendChild(li); }
  function note(host, cls, strong, text) { var w = el('div', cls); w.appendChild(el('b', '', strong + ' ')); w.appendChild(d.createTextNode(text)); host.appendChild(w); }
  function list(names) { return names.length < 2 ? names.join('') : names.slice(0, -1).join(', ') + ' and ' + names[names.length - 1]; }

  // One bar row: its figure, how full the bar is, and what the pop-up says.
  function setRow(row, text, amount, max, tip) {
    row.querySelector('.cl b').textContent = text;
    var w = max > 0 ? Math.max(0, Math.min(1, amount / max)) : 0;
    row.querySelector('.ctrack i').style.width = (amount > 0.5 ? Math.max(w * 100, 0.8) : 0) + '%';
    row.setAttribute('data-tipb', text);
    row.setAttribute('data-tip', tip);
  }

  function partOne(M, A, y) {
    var who = picked('c-who') || 'mom', name = NAME[who], sh = M.share[who], pay = M.pay[who];
    var parts = { prin: A.mPrin * sh, int: A.mInt * sh, ti: M.ti * sh, rep: M.rep * sh };
    var cost = parts.prin + parts.int + parts.ti + parts.rep, extra = pay - cost, max = Math.max(pay, cost);
    var short = cost > pay + 1, whole = name + '\u2019s ' + (short ? 'share of the bills' : 'payment');
    $('c-p1-lead').textContent = !(pay > 0) ? name + ' pays $0 a month at these numbers, so there is nothing to split.'
      : short ? name + ' pays ' + usd(pay) + ' a month, and ' + name + '\u2019s share of the bills is ' + usd(cost) + '. In year ' + y + ', one month of those bills goes here:'
      : name + ' pays ' + usd(pay) + ' a month. In year ' + y + ', one month of it goes here:';
    each('#c-p1-rows .crow', function (row) {
      var k = row.getAttribute('data-k'), v = k === 'extra' ? extra : parts[k];
      if (k === 'extra') { row.hidden = !(extra > 0.5); if (row.hidden) return; }
      setRow(row, usd(v), v, max, (max > 0 ? pct(v / max) : '0%') + ' of ' + whole +
        (k === 'extra' ? '. It stays in the house account.' : ', in year ' + y + '.'));
    });
    var when = $('c-p1-when'), led = $('c-p1-led'), sum = $('c-p1-sum'), paid = pay * 12 * y, banked = sh * A.cumPrin;
    led.textContent = '';
    when.hidden = led.hidden = sum.hidden = !(pay > 0);
    if (!(pay > 0)) return;
    when.textContent = 'After ' + yrs(y) + ':';
    line(led, name + ' has paid in', big(paid));
    line(led, 'Of that, paid down the loan', big(banked));
    line(led, 'If it had been rent, what comes back', '$0');
    sum.textContent = 'The other ' + money(rb(paid) - rb(banked)) + ' paid for ' + yrs(y) + ' of living there, the same as rent would. The ' +
      big(banked) + ' is the part rent never gives back.';
  }

  function partTwo(M, A, y, paper) {
    var g = M.grow * 100, eq = Math.max(0, A.value - A.owed), owedShown = rb(A.owed), eqShown = Math.max(0, rb(A.value) - owedShown);
    $('c-p2-lead').textContent = 'After ' + yrs(y) + ' the house is worth about ' + big(A.value) +
      (g > 0 ? ', if it gains ' + tidy(g) + '% a year.' : g < 0 ? ', if it loses ' + tidy(-g) + '% a year.' : ', if its price never moves.');
    var house = $('c-house'), under = A.owed > A.value, wide = house.clientWidth - 2;
    var fs = A.value > 0 ? eq / A.value : 0, bs = under ? 1 : A.value > 0 ? A.owed / A.value : 0;
    [['.fam', fs, money(eqShown), 'The family owns'], ['.bank', bs, money(owedShown), 'The bank is still owed']].forEach(function (t) {
      var e = house.querySelector(t[0]), of = t[0] === '.bank' && under ? 'more than the house is worth' : pct(t[1]) + ' of what the house is worth';
      e.hidden = !(t[1] > 0.001);
      e.style.flexGrow = String(Math.max(t[1], 0.001));
      // A block prints its share only when the number fits inside it with room to spare.
      e.textContent = !e.hidden && !under && wide * t[1] >= 52 ? pct(t[1]) : '';
      e.setAttribute('data-tipb', t[2]);
      e.setAttribute('data-tip', t[3] + ' this much: ' + of + '.');
      e.setAttribute('aria-label', t[3] + ' ' + t[2] + ', ' + of);
    });
    $('c-fam').textContent = money(eqShown);
    $('c-bank').textContent = money(owedShown);
    each('#c-own-rows .crow', function (row) {
      var k = row.getAttribute('data-k');
      setRow(row, big(paper[k]), paper[k], eq, (eq > 0 ? pct(paper[k] / eq) : '0%') + ' of the part the family owns.');
    });
    var frac = M.price > 0 ? M.down / M.price : 0, text;
    if (M.rule === 'back') {
      text = 'Grandma and Grandpa are first in line for the ' + big(M.down) + ' they put in, and no more than that. Everything above it goes to the three who pay each month. It is the safest rule for their savings. They do not share in any growth.';
    } else if (M.rule === 'share') {
      text = M.gpPct <= 0 ? 'At 0%, Grandma and Grandpa own none of the house, and their ' + big(M.down) + ' becomes a gift to the rest of the family. The attorney needs to hear that one first.'
        : M.gpPct >= 1 ? 'At 100%, Mom, Brother and Sister pay every month and own none of the house. That is rent with extra steps.'
        : 'Grandma and Grandpa own ' + pct(M.gpPct) + ' of whatever the family owns, from day one. On day one that is ' + big(M.down * M.gpPct) +
          ' of the ' + big(M.down) + ' they put in. The other ' + money(rb(M.down) - rb(M.down * M.gpPct)) +
          ' becomes everyone else\u2019s that same day, which can count as a gift. The attorney needs to hear that one first.';
    } else {
      text = 'Grandma and Grandpa\u2019s ' + big(M.down) + ' bought ' + pct(frac) + ' of the house, so ' + pct(frac) +
        ' of what it is worth is theirs. The loan bought the other ' + pct(1 - frac) + '. That part belongs to Mom, Brother and Sister, minus what the bank is still owed. Both parts go up and down with the price of the house.';
    }
    $('c-rule-note').textContent = text;
    $('c-gp-box').hidden = M.rule !== 'share';
    $('c-gp-out').textContent = pct(M.gpPct);
  }

  function partThree(M, A, y, paper, sold) {
    var what = picked('c-what') || 'sold', host = $('c-p3'), rate = tidy(M.i * 1200);
    host.textContent = '';
    if (what === 'sold') {
      var price = rb(A.value), cost = rb(A.value * M.sell), owed = rb(A.owed), left = price - cost - owed;
      p(host, 'If the house is sold after ' + yrs(y) + ':', 'chead');
      var ul = el('ul', 'cledger');
      line(ul, 'Sale price, about', money(price));
      line(ul, 'Selling costs (' + tidy(M.sell * 100) + '%)', money(-cost));
      line(ul, 'Paid back to the bank', money(-owed));
      line(ul, 'Left to split', money(Math.max(0, left)), 'tot');
      host.appendChild(ul);
      if (!(left > 0)) { p(host, 'After the selling costs and the bank, there is nothing left to split. Selling this early costs money.', 'csum'); return; }
      var wrap = el('div', 'scroll'), table = el('table', 'cback'), head = el('thead'), hr = el('tr'), body = el('tbody');
      ['Who', 'Paid in', 'Gets back'].forEach(function (t) { var th = el('th', '', t); th.scope = 'col'; hr.appendChild(th); });
      head.appendChild(hr); table.appendChild(head);
      ['gp', 'mom', 'bro', 'sis'].forEach(function (k) {
        var tr = el('tr'), th = el('th', '', NAME[k]); th.scope = 'row'; tr.appendChild(th);
        tr.appendChild(el('td', '', big(k === 'gp' ? M.down : M.pay[k] * 12 * y)));
        tr.appendChild(el('td', '', big(sold[k])));
        body.appendChild(tr);
      });
      table.appendChild(body); wrap.appendChild(table); host.appendChild(wrap);
      p(host, 'A renter gets back $0 in that last column.', 'aside');
      var back = sold.mom + sold.bro + sold.sis, paidIn = M.payIn * 12 * y;
      if (sold.gp < M.down - 50) p(host, 'Notice that Grandma and Grandpa would get back ' + big(sold.gp) + ' of the ' + big(M.down) + ' they put in.', 'csum');
      if (back < 1) p(host, 'Mom, Brother and Sister would get back $0. This early, the selling costs are bigger than what the house has gained plus what has been paid down.', 'csum');
      else if (back >= paidIn) p(host, 'At these numbers Mom, Brother and Sister get back more than they paid in. That takes a lot of growth, and growth is the part nobody can promise.');
      else p(host, 'Mom, Brother and Sister get back less than they paid in. That is normal. Part of every payment is the cost of living there, the same as rent. The difference is that some of it comes back.');
      return;
    }
    var stake = paper[what], add = stake * M.f, name = NAME[what];
    p(host, name + '\u2019s share is about ' + big(stake) + '.', 'chead');
    if (what === 'gp') {
      if (!(stake > 0.5)) { p(host, 'Under this rule there is no share to buy out.'); return; }
      p(host, 'They put in ' + big(M.down) + '. To keep the house, the rest of the family buys out that share. If they borrow the money (30 years at ' + rate +
        '%), it adds about ' + usd(add) + ' a month. The monthly bill goes from ' + usd(M.need) + ' to about ' + usd(M.need + add) + '.');
      if (add > 0.2 * M.need) note(host, 'warn', 'This is the big one.', 'A jump like that could force a sale. Decide now what would happen instead: pay them out over several years, sell and split, or something the attorney suggests. Question 11 below is about exactly this.');
    } else {
      var paid = M.pay[what] * 12 * y, stay = PAYERS.filter(function (k) { return k !== what; });
      var before = M.payIn - M.pay[what], after = M.need + add;
      p(host, name + ' has paid in ' + big(paid) + ' over ' + yrs(y) + ', and would leave with about ' + big(stake) + '. A renter leaves with $0.');
      p(host, (stake > 0.5 ? 'To keep the house, the others buy out that share. If they borrow the money (30 years at ' + rate + '%), it adds about ' + usd(add) + ' a month. '
        : 'There is no share to buy out yet under this rule. ') +
        name + '\u2019s ' + usd(M.pay[what]) + ' a month stops too. So ' + list(stay.map(function (k) { return NAME[k]; })) +
        ' would cover about ' + usd(after) + ' a month between them, up from ' + usd(before) + ' today.');
      if (after > 1.25 * before) note(host, 'warn', 'That is a big jump.', 'Decide now what would happen: someone new takes over the payment, the share is paid out over several years, or the house is sold. Question 9 below is about exactly this.');
      p(host, 'Taking a name off the loan usually means a new loan. That one is for the loan officer.', 'aside');
    }
    p(host, 'I priced the share at what the house is worth on paper. Some families take off what a sale would have cost. Your call. Write it down.', 'aside');
  }

  function render() {
    var S = { rule: picked('c-rule'), gpPct: num('c-gp'), rate: num('c-rate'), price: num('c-price'), down: num('c-down'), grow: num('c-grow'), sell: num('c-sell'),
      mom: num('c-mom'), bro: num('c-bro'), sis: num('c-sis') };
    var M = model(S), y = Math.round(clamp(num('c-years'), 1, 30)), A = at(M, y);
    var paper = split(M, A.value, A.owed), sold = split(M, A.value * (1 - M.sell), A.owed);
    $('c-years-out').textContent = yrs(y);
    $('c-years').setAttribute('aria-valuetext', yrs(y));
    each('.cjump button', function (b) { b.setAttribute('aria-pressed', String(+b.getAttribute('data-year') === y)); });
    $('c-used').textContent = 'The numbers used: Mom ' + usd(M.pay.mom) + ', Brother ' + usd(M.pay.bro) + ' and Sister ' + usd(M.pay.sis) + ' a month. A ' + usd(M.price) +
      ' house, with ' + usd(M.down) + ' from Grandma and Grandpa. A 30-year loan at ' + tidy(M.i * 1200) + '%. The house gains ' + tidy(M.grow * 100) +
      '% a year. Selling costs ' + tidy(M.sell * 100) + '%.';
    var gap = M.payIn - M.need;
    $('c-fit').textContent = 'Together you pay ' + usd(M.payIn) + ' a month, and the house costs ' + usd(M.need) + ' a month. ' +
      (Math.abs(gap) < 1 ? 'It fits.' : gap > 0 ? 'The extra ' + usd(gap) + ' goes into the house account.' : 'That is ' + usd(-gap) + ' short.');
    var short = $('c-short');
    short.hidden = !(gap < -1);
    short.textContent = short.hidden ? '' : 'Heads up: at these numbers the three payments add up to ' + usd(M.payIn) + ' a month, and the house costs ' +
      usd(M.need) + '. That is ' + usd(-gap) + ' short every month.';
    partOne(M, A, y); partTwo(M, A, y, paper); partThree(M, A, y, paper, sold);
  }

  box.addEventListener('input', render);
  box.addEventListener('change', function (e) { if (e.target && DOLLARS[e.target.id]) show(e.target.id, num(e.target.id)); render(); });
  each('.cjump button', function (b) {
    b.addEventListener('click', function () { $('c-years').value = b.getAttribute('data-year'); render(); });
  });
  $('c-reset').addEventListener('click', function () {
    Object.keys(DEF).forEach(function (id) { show(id, DEF[id]); });
    render();
  });
  root.addEventListener('resize', render);

  // The pop-up over a bar: the figure first, then what it is. Everything in it is also on the page.
  var tip = el('div', 'ctip'); tip.hidden = true; box.appendChild(tip);
  function hideTip() { tip.hidden = true; }
  function showTip(t) {
    if (!t.getAttribute('data-tip')) { hideTip(); return; }
    tip.textContent = ''; tip.appendChild(el('b', '', t.getAttribute('data-tipb'))); tip.appendChild(d.createTextNode(t.getAttribute('data-tip')));
    tip.hidden = false;
    var r = t.getBoundingClientRect(), br = box.getBoundingClientRect();
    tip.style.left = Math.max(8, Math.min(r.left - br.left, br.width - tip.offsetWidth - 8)) + 'px';
    tip.style.top = Math.max(0, r.top - br.top - tip.offsetHeight - 6) + 'px';
  }
  function tipTarget(e) { return e.target && e.target.closest ? e.target.closest('[data-tip]') : null; }
  box.addEventListener('pointerover', function (e) { var t = tipTarget(e); if (t) showTip(t); else if (e.pointerType === 'mouse') hideTip(); });
  box.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') hideTip(); });
  box.addEventListener('focusin', function (e) { var t = tipTarget(e); if (t) showTip(t); else hideTip(); });
  box.addEventListener('focusout', hideTip);
  d.addEventListener('click', function (e) { var t = box.contains(e.target) ? tipTarget(e) : null; if (t) showTip(t); else hideTip(); });
  d.addEventListener('keydown', function (e) { if (e.key === 'Escape') hideTip(); });

  render();
})(typeof window !== 'undefined' ? window : this);
