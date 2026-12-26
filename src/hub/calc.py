"""The "What comes back" calculator on the family agreement page: its HTML, its styles and its script.
build_hub.py writes the script to assets/calc.js; tests/calc_check.js checks its arithmetic."""

CALC_HTML = """
<h2 id="calc">What comes back</h2>
<p>Rent buys you one month, and then it is gone. A payment on this house buys you the same month, plus a small
piece of the house. Think of it as a savings account you can live in. A slow one.</p>
<p>This calculator shows how big that piece is, who owns which piece, and what happens when somebody moves out.
It starts with the slideshow's numbers. Change anything you like. I save nothing you type.</p>

<div class="calc" id="calcbox">
<noscript><p><b>This calculator needs JavaScript, and yours is turned off.</b> The short version, at the slideshow's
numbers: in the first year about $88 a month of Mom's $1,400 pays down the loan, and that part grows every year.</p></noscript>

<div class="cyears">
  <div class="cyl"><label for="c-years">Years after you move in</label><output id="c-years-out" for="c-years">5 years</output></div>
  <input type="range" id="c-years" min="1" max="30" step="1" value="5">
</div>
<div class="cjump" role="group" aria-label="Jump to a year">
  <span>Jump to</span><button type="button" data-year="1" aria-label="1 year">1</button><button type="button" data-year="5" aria-label="5 years">5</button><button type="button" data-year="10" aria-label="10 years">10</button><button type="button" data-year="20" aria-label="20 years">20</button><button type="button" data-year="30" aria-label="30 years">30</button>
</div>

<details class="cnums">
<summary>Change the numbers<span>Who pays what, the interest rate, the price</span></summary>
<div class="cgrid">
  <label>Mom pays, per month<span class="cin">$<input type="text" id="c-mom" inputmode="numeric" autocomplete="off" value="1,400"></span></label>
  <label>Brother pays, per month<span class="cin">$<input type="text" id="c-bro" inputmode="numeric" autocomplete="off" value="800"></span></label>
  <label>Sister pays, per month<span class="cin">$<input type="text" id="c-sis" inputmode="numeric" autocomplete="off" value="800"></span></label>
  <label>Interest rate on the bank loan<span class="cin"><input type="number" id="c-rate" inputmode="decimal" min="0" max="20" step="0.01" value="7.21">%</span></label>
  <label>Price of the new house<span class="cin">$<input type="text" id="c-price" inputmode="numeric" autocomplete="off" value="508,500"></span></label>
  <label>Grandma and Grandpa's house money<span class="cin">$<input type="text" id="c-down" inputmode="numeric" autocomplete="off" value="275,900"></span></label>
  <label>The house gains this much a year<span class="cin"><input type="number" id="c-grow" min="-5" max="10" step="0.5" value="3">%</span></label>
  <label>Cost of selling a house<span class="cin"><input type="number" id="c-sell" inputmode="decimal" min="0" max="15" step="0.5" value="7">%</span></label>
</div>
<p class="aside" id="c-fit"></p>
<p class="aside"><b>Where these came from.</b> The payments, the price and the house money are the slideshow's.
The 7.21% is the national average for a 30-year loan in the week of December 24, 2026.
<a href="https://www.freddiemac.com/pmms">Freddie Mac posts a new one every Thursday.</a>
The 3% a year is about what Cleveland-area house prices have averaged over the last 30 years, by
<a href="https://www.fhfa.gov/data/hpi">the federal housing agency's price index</a>. An average is not a promise.
From 2004 to 2014 those same prices lost about 1.5% a year. Try 0% to see the careful version.</p>
<p class="aside">Built in, the same as the slideshow: a 30-year loan, property tax and insurance at 2.35% of the
price a year, and a repair fund of 1% a year.</p>
<p><button type="button" class="linkbtn" id="c-reset">Start over with the slideshow's numbers</button></p>
</details>
<p class="aside cused" id="c-used"></p>
<div class="warn" id="c-short" hidden></div>

<h3>1. Where one payment goes</h3>
<fieldset class="who-i"><legend>Whose payment?</legend><div>
  <label><input type="radio" name="c-who" value="mom" checked> Mom</label>
  <label><input type="radio" name="c-who" value="bro"> Brother</label>
  <label><input type="radio" name="c-who" value="sis"> Sister</label>
</div></fieldset>
<p id="c-p1-lead"></p>
<div class="cbars" id="c-p1-rows">
  <div class="crow own" data-k="prin" tabindex="0"><div class="cl"><span>Pays down the loan <em>the savings part</em></span><b></b></div><div class="ctrack"><i></i></div></div>
  <div class="crow" data-k="int" tabindex="0"><div class="cl"><span>Interest to the bank</span><b></b></div><div class="ctrack"><i></i></div></div>
  <div class="crow" data-k="ti" tabindex="0"><div class="cl"><span>Property tax and home insurance</span><b></b></div><div class="ctrack"><i></i></div></div>
  <div class="crow" data-k="rep" tabindex="0"><div class="cl"><span>Repair fund, for when something breaks</span><b></b></div><div class="ctrack"><i></i></div></div>
  <div class="crow" data-k="extra" tabindex="0" hidden><div class="cl"><span>Left over, into the house account</span><b></b></div><div class="ctrack"><i></i></div></div>
</div>
<p class="aside">The savings part starts small, because the bank collects its interest first. It grows every year.
Slide the years and watch the top bar.</p>
<p class="chead" id="c-p1-when"></p>
<ul class="cledger" id="c-p1-led"></ul>
<p class="csum" id="c-p1-sum"></p>
<p class="aside">That is only the pay-down. If the house gains value, the share grows too. Part 2 has the whole picture.</p>

<h3>2. Who owns what</h3>
<p>Whose savings is it? That depends on the rule the family picks. Here are three to try.
There are no wrong answers, only unwritten ones.</p>
<fieldset class="crules"><legend>Pick a rule</legend>
  <label><input type="radio" name="c-rule" value="bought" checked><b>You own the part you bought</b>
    <span>Grandma and Grandpa's money buys one part of the house. The loan buys the rest, for the three who pay it off.</span></label>
  <label><input type="radio" name="c-rule" value="back"><b>Grandma and Grandpa get their money back first</b>
    <span>They are owed what they put in, and no more. The rest goes to the three who pay each month.</span></label>
  <label><input type="radio" name="c-rule" value="share"><b>Grandma and Grandpa own a set share</b>
    <span>Half, say, of whatever the family owns. The three who pay each month split the rest.</span></label>
</fieldset>
<div class="cgp" id="c-gp-box" hidden>
  <div class="cyl"><label for="c-gp">Grandma and Grandpa's share</label><output id="c-gp-out" for="c-gp">50%</output></div>
  <input type="range" id="c-gp" min="0" max="100" step="5" value="50">
</div>
<p id="c-p2-lead"></p>
<div class="chouse" id="c-house"><span class="fam" role="img" tabindex="0"></span><span class="bank" role="img" tabindex="0"></span></div>
<ul class="cleg">
  <li><i class="sw fam"></i><span>The family owns</span> <b id="c-fam"></b></li>
  <li><i class="sw bank"></i><span>The bank is still owed</span> <b id="c-bank"></b></li>
</ul>
<p class="chead">Under this rule, the family's part belongs to:</p>
<div class="cbars" id="c-own-rows">
  <div class="crow own" data-k="gp" tabindex="0"><div class="cl"><span>Grandma and Grandpa</span><b></b></div><div class="ctrack"><i></i></div></div>
  <div class="crow own" data-k="mom" tabindex="0"><div class="cl"><span>Mom</span><b></b></div><div class="ctrack"><i></i></div></div>
  <div class="crow own" data-k="bro" tabindex="0"><div class="cl"><span>Brother</span><b></b></div><div class="ctrack"><i></i></div></div>
  <div class="crow own" data-k="sis" tabindex="0"><div class="cl"><span>Sister</span><b></b></div><div class="ctrack"><i></i></div></div>
</div>
<p class="csum" id="c-rule-note"></p>
<p class="aside">I split Mom's, Brother's and Sister's part by what each one pays a month. You could split it evenly
instead. Either way, write it down.</p>

<h3>3. When someone moves out, or the house is sold</h3>
<fieldset class="who-i"><legend>What happens?</legend><div>
  <label><input type="radio" name="c-what" value="sold" checked> The house is sold</label>
  <label><input type="radio" name="c-what" value="gp"> Grandma and Grandpa move out</label>
  <label><input type="radio" name="c-what" value="mom"> Mom moves out</label>
  <label><input type="radio" name="c-what" value="bro"> Brother moves out</label>
  <label><input type="radio" name="c-what" value="sis"> Sister moves out</label>
</div></fieldset>
<div id="c-p3"></div>

<div class="tip"><b>Fine print from the robot.</b> These are estimates from a robot with a calculator. Nobody can
promise what a house will be worth, and I left out income tax. The loan officer and the attorney have the real
numbers, and theirs win. The attorney also has to bless whichever rule you pick, because it changes taxes and
Medicaid. Then write the rule into the agreement: questions 2, 9, 11 and 13 below.</div>
</div>
"""

CALC_CSS = r"""
.calc{position:relative;background:var(--card);border:2px solid var(--ink);border-radius:18px;padding:0 16px 16px;margin:0 6px 1.8em 0;box-shadow:6px 6px 0 var(--ink);--own:#1f7a3a;--own-soft:#d9eadd;--other:#9a9284;--other-soft:#f1ede3}
.calc h3{font-family:var(--head);font-weight:400;text-transform:uppercase;letter-spacing:.01em;font-size:26px;line-height:1.1;margin:1.3em 0 .55em;padding-top:.9em;border-top:2px solid var(--ink)}
.calc>.tip{margin-bottom:0}
.calc>noscript>p{margin:16px 0 0}
.cyears{position:sticky;top:0;z-index:4;margin:0 -16px;padding:10px 16px 2px;background:var(--card);border-bottom:1px solid var(--line);border-radius:16px 16px 0 0}
.cyl{display:flex;justify-content:space-between;align-items:baseline;gap:12px;line-height:1.3}
.cyl label{font-weight:800}
.cyl output{font-weight:800;font-size:1.2em;white-space:nowrap;font-variant-numeric:tabular-nums}
.cyears input,.cgp input{display:block;width:100%;height:44px;margin:0;accent-color:var(--ink)}
.cjump{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-top:12px;color:var(--dim);font-size:.9em}
.cjump span{margin-right:2px}
.cjump button{font:inherit;font-weight:700;color:var(--ink);background:#fff;border:1px solid var(--ink);border-radius:999px;min-width:42px;min-height:44px;padding:6px 8px;cursor:pointer}
.cjump button[aria-pressed="true"]{background:var(--ink);color:var(--paper)}
.cnums{margin:14px 0 0;border:1px solid var(--ink);border-radius:14px;background:#fff}
.cnums summary{cursor:pointer;font-weight:800;padding:12px 14px;border-radius:13px}
.cnums summary span{display:block;font-weight:400;font-size:.88em;color:var(--dim);padding-left:1.15em}
.cnums>p{margin:10px 14px}
.cused{display:none}
.cgrid{display:grid;gap:12px;padding:2px 14px 4px}
.cgrid label{display:block;font-weight:700;font-size:.92em}
.cin{display:flex;align-items:center;gap:6px;margin-top:4px;padding:0 12px;min-height:48px;border:2px solid var(--ink);border-radius:12px;background:#fff;font-weight:800;font-size:1.1em}
.cin input{flex:1;min-width:0;width:100%;font:inherit;font-weight:800;color:var(--ink);background:transparent;border:0;outline:0;padding:8px 0}
.cin:focus-within{outline:3px solid #1a5fb4;outline-offset:2px}
.cgp{margin:0 0 14px;padding:10px 14px 2px;border:1px solid var(--ink);border-radius:14px;background:#fff}
.crules{display:grid;gap:8px;border:0;padding:0;margin:0 0 14px;min-width:0}
.crules legend{font-weight:800;padding:0;margin-bottom:6px}
.crules label{display:grid;grid-template-columns:auto 1fr;gap:2px 10px;padding:12px 14px;border:1px solid var(--ink);border-radius:14px;background:#fff;cursor:pointer}
.crules input{width:20px;height:20px;margin:3px 0 0;accent-color:var(--ink)}
.crules span{grid-column:2;color:var(--dim);font-size:.92em}
.crules label:has(input:checked){background:var(--yellow-soft);box-shadow:inset 0 0 0 1px var(--ink)}
.cbars{margin:0 0 14px}
.crow{margin:0 0 12px;border-radius:6px}
.crow[hidden]{display:none}
.cl{display:flex;justify-content:space-between;align-items:baseline;gap:14px}
.cl b{white-space:nowrap;font-variant-numeric:tabular-nums}
.cl em{display:inline-block;font-style:normal;font-size:.72em;font-weight:800;letter-spacing:.05em;text-transform:uppercase;background:var(--yellow);border-radius:999px;padding:1px 9px;white-space:nowrap}
.ctrack{height:14px;margin-top:5px;background:var(--other-soft);border-radius:0 4px 4px 0}
.ctrack i{display:block;height:100%;width:0;background:var(--other);border-radius:0 4px 4px 0;transition:width .25s}
.crow.own .ctrack{background:var(--own-soft)}
.crow.own .ctrack i{background:var(--own)}
.chouse{display:flex;gap:2px;height:28px;margin:10px 0 8px}
.chouse span{flex:1 1 0;min-width:0;display:flex;align-items:center;padding:0 8px;border-radius:4px;font-size:13px;font-weight:800;white-space:nowrap;transition:flex-grow .25s}
.chouse .fam{background:var(--own);color:#fff}
.chouse .bank{background:var(--other);color:#1b1a17}
.chouse span[hidden]{display:none}
.cleg{list-style:none;padding:0;margin:0 0 14px}
.cleg li{display:flex;align-items:baseline;gap:8px;margin:.3em 0}
.cleg li span{flex:1}
.cleg b{white-space:nowrap;font-variant-numeric:tabular-nums}
.sw{flex:none;display:inline-block;width:14px;height:14px;border-radius:3px;transform:translateY(2px)}
.sw.fam{background:var(--own)}
.sw.bank{background:var(--other)}
.chead{font-weight:800;margin-bottom:.5em}
.csum{background:var(--yellow-soft);border-radius:10px;padding:10px 14px}
.cledger{list-style:none;padding:0;margin:0 0 14px}
.cledger li{display:flex;justify-content:space-between;align-items:baseline;gap:14px;margin:0;padding:8px 0;border-bottom:1px solid var(--line)}
.cledger li.tot{border-bottom:0;border-top:2px solid var(--ink);font-weight:800}
.cledger b{white-space:nowrap;font-variant-numeric:tabular-nums}
table.cback{border-collapse:collapse;width:100%;background:#fff;margin:0 0 4px}
table.cback th,table.cback td{border:1px solid var(--ink);padding:9px 6px;text-align:right;font-size:.92em;font-variant-numeric:tabular-nums;white-space:nowrap}
table.cback th:first-child{text-align:left;white-space:normal}
table.cback thead th{background:var(--yellow)}
.ctip{position:absolute;z-index:6;pointer-events:none;max-width:250px;background:var(--ink);color:var(--paper);border-radius:8px;padding:7px 11px;font-size:.84em;line-height:1.3;box-shadow:0 2px 10px rgba(0,0,0,.25)}
.ctip b{display:block;font-size:1.15em}
#calc,#own,#pays,#life{scroll-margin-top:12px}
@media (min-width:520px){.cgrid{grid-template-columns:1fr 1fr}}
@media (forced-colors:active){
  .ctrack,.chouse span,.sw{border:1px solid CanvasText}
  .ctrack i{background:CanvasText}
}
@media print{
  .calc{box-shadow:none}
  .cyears{position:static}
  .calc :focus-visible{outline:0}
  .cnums:not([open]){display:none}
  .cused{display:block;margin-top:12px}
  .chouse,.cleg{break-inside:avoid}
  .chouse{break-after:avoid}
  .cyears input,.cgp input,.cjump,#c-reset,.ctip{display:none!important}
  .ctrack,.ctrack i,.chouse span,.sw,.cl em,.csum,table.cback thead th,.crules label{-webkit-print-color-adjust:exact;print-color-adjust:exact}
  .crow,.cledger,table.cback,.crules label{break-inside:avoid}
  .calc h3{break-after:avoid}
}
"""

CALC_JS = r"""// The "What comes back" calculator on the family agreement page.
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
"""
