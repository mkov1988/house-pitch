"""The "What comes back" calculator on the family agreement page: its HTML, its styles and its script.
build_hub.py writes the script to assets/calc.js; tests/calc_check.js checks its arithmetic."""

CALC_HTML = """
<h2 id="calc">What comes back</h2>
<p>Rent buys you one month, and then it is gone. A payment on this house buys you the same month, plus a small
piece of the house. Think of it as a savings account you can live in.</p>
<p>There are two ways to cash it out. The house is sold, and everyone gets their part. Or you move out, and the
ones staying buy your part. Both are below. They start with the slideshow's numbers. Change anything you like.
I save nothing you type.</p>

<div id="calcbox">
<noscript><p class="warn"><b>This calculator needs JavaScript, and yours is turned off.</b> The short version, at the
slideshow's numbers: if the house is sold after 10 years, Mom gets back about $42,100 of the $168,000 paid in.
Rent gives back $0.</p></noscript>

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

<section class="calc" aria-labelledby="c-h1">
<h3 id="c-h1">1. If the house is sold</h3>
<div class="cyears">
  <div class="cyl"><label for="c-years">Sold after</label><output id="c-years-out" for="c-years">5 years</output></div>
  <input type="range" id="c-years" min="1" max="30" step="1" value="5">
</div>
<div class="cjump" role="group" aria-label="Jump to a year">
  <span>Jump to</span><button type="button" data-year="1" aria-label="1 year">1</button><button type="button" data-year="5" aria-label="5 years">5</button><button type="button" data-year="10" aria-label="10 years">10</button><button type="button" data-year="20" aria-label="20 years">20</button><button type="button" data-year="30" aria-label="30 years">30</button>
</div>
<p id="c-sale"></p>
<div class="scroll"><table class="cback">
<thead><tr><th scope="col">Who</th><th scope="col">Paid in</th><th scope="col">Gets back</th></tr></thead>
<tbody>
<tr id="c-row-gp"><th scope="row">Grandma and Grandpa</th><td></td><td></td></tr>
<tr id="c-row-mom"><th scope="row">Mom</th><td></td><td></td></tr>
<tr id="c-row-bro"><th scope="row">Brother</th><td></td><td></td></tr>
<tr id="c-row-sis"><th scope="row">Sister</th><td></td><td></td></tr>
</tbody>
</table></div>
<p class="aside">Someone paying rent pays in the same and gets back $0.</p>
<div class="cinfos">
  <button type="button" aria-expanded="false" aria-controls="c-why"><i aria-hidden="true">i</i>Why not all of it?</button>
  <button type="button" aria-expanded="false" aria-controls="c-how"><i aria-hidden="true">i</i>How is it split?</button>
  <div class="cnote" id="c-why" hidden>
    <p>Most of every payment pays for living there: interest to the bank, property tax, insurance and repairs.
    Rent pays for living somewhere too, and gives back $0.</p>
    <p>What comes back here is the part that paid down the loan, plus your part of what the house gained, minus
    the cost of selling.</p>
  </div>
  <div class="cnote" id="c-how" hidden>
    <p id="c-how-1"></p>
    <p>That is one fair way to do it, not the only one. The family picks the real rule in
    <a href="#own">question 2 below</a>, with the attorney.</p>
  </div>
</div>
<p class="csum" id="c-sale-note" hidden></p>

<p class="chead">See it grow</p>
<fieldset class="who-i"><legend>Whose money?</legend><div>
  <label><input type="radio" name="c-who" value="mom" checked> Mom</label>
  <label><input type="radio" name="c-who" value="bro"> Brother</label>
  <label><input type="radio" name="c-who" value="sis"> Sister</label>
</div></fieldset>
<p class="ctitle" id="c-ch1-t"></p>
<div class="cchart" id="c-ch1"></div>
<p class="aside">Tap any year on the chart to jump to it.</p>

<details class="cdrill" id="c-drill">
<summary>Where each payment goes<span>Most of it is the cost of living there. See the savings part grow.</span></summary>
<p id="c-p1-lead"></p>
<ul class="cledger" id="c-p1-led"></ul>
<p class="ctitle" id="c-ch2-t">The top two, every year of the loan</p>
<ul class="ckey">
  <li><i class="sw fam"></i>Pays down the loan</li>
  <li><i class="sw bank"></i>Interest to the bank</li>
</ul>
<div class="cchart" id="c-ch2"></div>
<p class="aside" id="c-p1-how"></p>
<p class="csum" id="c-p1-sum"></p>
</details>
</section>

<section class="calc" aria-labelledby="c-h2">
<h3 id="c-h2">2. If someone moves out</h3>
<p>Nobody has to wait for a sale. When someone moves out, the ones staying buy that person's part of the house.
It can be paid out over a few years.</p>
<fieldset class="who-i"><legend>Who moves out?</legend><div>
  <label><input type="radio" name="c-out" value="mom" checked> Mom</label>
  <label><input type="radio" name="c-out" value="bro"> Brother</label>
  <label><input type="radio" name="c-out" value="sis"> Sister</label>
  <label><input type="radio" name="c-out" value="gp"> Grandma and Grandpa</label>
</div></fieldset>
<div class="cslide">
  <div class="cyl"><label for="c-years2">After</label><output id="c-years2-out" for="c-years2">5 years</output></div>
  <input type="range" id="c-years2" min="1" max="30" step="1" value="5">
</div>
<fieldset class="who-i"><legend>Paid out over</legend><div>
  <label><input type="radio" name="c-over" value="1"> 1 year</label>
  <label><input type="radio" name="c-over" value="5" checked> 5 years</label>
  <label><input type="radio" name="c-over" value="10"> 10 years</label>
</div></fieldset>

<p class="cbig"><span id="c-out-lead"></span><b id="c-out-amt"></b></p>
<p id="c-out-why"></p>

<p class="chead">What the ones staying pay each month</p>
<div class="cbars" id="c-out-rows">
  <div class="crow" data-k="now" tabindex="0"><div class="cl"><span></span><b></b></div><div class="ctrack"><i></i></div></div>
  <div class="crow" data-k="after" tabindex="0"><div class="cl"><span></span><b></b></div><div class="ctrack two"><i></i><i class="buy"></i></div></div>
</div>
<ul class="cleg">
  <li><i class="sw bank"></i><span>The house bill</span> <b id="c-out-house"></b></li>
  <li id="c-out-buyrow"><i class="sw fam"></i><span id="c-out-buyl"></span> <b id="c-out-buy"></b></li>
</ul>
<p id="c-out-sum"></p>
<div class="warn" id="c-out-warn" hidden></div>
<p class="aside" id="c-out-alt"></p>
</section>

<div class="tip"><b>Fine print from the robot.</b> These are estimates from a robot with a calculator. Nobody can
promise what a house will be worth, and I left out income tax. The loan officer and the attorney have the real
numbers, and theirs win. Taking a name off the loan usually means a new loan, so ask the loan officer about that
one early. Then write what you decide into the agreement: questions 2, 9, 11 and 13 below.</div>
</div>
"""

CALC_CSS = r"""
#calcbox{position:relative;--own:#1f7a3a;--own-soft:#d9eadd;--other:#9a9284;--other-soft:#f1ede3;--grid:#e9e3d6}
.calc{background:var(--card);border:2px solid var(--ink);border-radius:18px;padding:0 16px 16px;margin:0 6px 1.6em 0;box-shadow:6px 6px 0 var(--ink)}
.calc>h3{font-family:var(--head);font-weight:400;text-transform:uppercase;letter-spacing:.01em;font-size:26px;line-height:1.1;margin:0;padding:18px 0 12px}
.cyears{position:sticky;top:0;z-index:4;margin:0 -16px;padding:8px 16px 2px;background:var(--card);border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.cyl{display:flex;justify-content:space-between;align-items:baseline;gap:12px;line-height:1.3}
.cyl label{font-weight:800}
.cyl output{font-weight:800;font-size:1.2em;white-space:nowrap;font-variant-numeric:tabular-nums}
.cyears input,.cslide input{display:block;width:100%;height:44px;margin:0;accent-color:var(--ink)}
.cslide{margin:0 0 14px;padding:10px 14px 2px;border:1px solid var(--ink);border-radius:14px;background:#fff}
.cjump{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:12px 0 14px;color:var(--dim);font-size:.9em}
.cjump span{margin-right:2px}
.cjump button{font:inherit;font-weight:700;color:var(--ink);background:#fff;border:1px solid var(--ink);border-radius:999px;min-width:42px;min-height:44px;padding:6px 8px;cursor:pointer}
.cjump button[aria-pressed="true"]{background:var(--ink);color:var(--paper)}
.cnums,.cdrill{border:1px solid var(--ink);border-radius:14px}
.cnums{margin:0 6px 1.2em 0;background:#fff}
.cdrill{margin:18px 0 0}
.cnums summary,.cdrill summary{cursor:pointer;font-weight:800;padding:12px 14px;border-radius:13px}
.cnums summary span,.cdrill summary span{display:block;font-weight:400;font-size:.88em;color:var(--dim);padding-left:1.15em}
.cnums>p,.cdrill>p,.cdrill>ul,.cdrill>.cchart{margin-left:14px;margin-right:14px}
.cnums>p{margin-top:10px;margin-bottom:10px}
.cdrill>:last-child{margin-bottom:14px}
.cused{display:none}
.cgrid{display:grid;gap:12px;padding:2px 14px 4px}
.cgrid label{display:block;font-weight:700;font-size:.92em}
.cin{display:flex;align-items:center;gap:6px;margin-top:4px;padding:0 12px;min-height:48px;border:2px solid var(--ink);border-radius:12px;background:#fff;font-weight:800;font-size:1.1em}
.cin input{flex:1;min-width:0;width:100%;font:inherit;font-weight:800;color:var(--ink);background:transparent;border:0;outline:0;padding:8px 0}
.cin:focus-within{outline:3px solid #1a5fb4;outline-offset:2px}
table.cback{border-collapse:collapse;width:100%;background:#fff;margin:0 0 4px}
table.cback th,table.cback td{border:1px solid var(--ink);padding:9px 6px;text-align:right;font-size:.92em;font-variant-numeric:tabular-nums;white-space:nowrap}
table.cback th:first-child{text-align:left;white-space:normal}
table.cback thead th{background:var(--yellow)}
.calc .scroll{margin-bottom:.4em}
.cinfos{position:relative;display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 4px;padding-bottom:6px}
.cinfos button{display:inline-flex;align-items:center;gap:8px;font:inherit;font-size:.92em;font-weight:700;color:var(--ink);background:#fff;border:1px solid var(--ink);border-radius:999px;min-height:44px;padding:6px 14px 6px 9px;cursor:pointer}
.cinfos button i{display:inline-flex;align-items:center;justify-content:center;flex:none;width:24px;height:24px;border-radius:50%;background:var(--ink);color:var(--paper);font-style:normal;font-weight:800;font-size:.9em}
.cinfos button[aria-expanded="true"]{background:var(--yellow-soft)}
.cnote{position:absolute;left:0;right:0;top:100%;z-index:5;background:var(--ink);color:var(--paper);border-radius:12px;padding:12px 14px;font-size:.92em;line-height:1.45;box-shadow:0 4px 14px rgba(0,0,0,.25)}
.cnote p{margin:0 0 .6em}
.cnote p:last-child{margin:0}
.cnote a{color:inherit}
.chead{font-weight:800;margin:1.2em 0 .5em}
.ctitle{font-weight:700;font-size:.95em;margin:.4em 0 .3em}
.csum{background:var(--yellow-soft);border-radius:10px;padding:10px 14px}
.cchart{margin:0 0 4px}
.cchart svg{display:block;width:100%;height:auto;overflow:visible;cursor:pointer;touch-action:pan-y}
.cchart text{font-size:12px;fill:var(--dim)}
.cchart .grid{stroke:var(--grid);stroke-width:1}
.cchart .ref{stroke:var(--dim);stroke-width:1.5;stroke-dasharray:6 4}
.cchart .reft,.cchart .val{paint-order:stroke;stroke:var(--card);stroke-width:4px;stroke-linejoin:round}
.cchart .ln{fill:none;stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.cchart .l-own{stroke:var(--own)}
.cchart .l-oth{stroke:var(--other)}
.cchart .dot{stroke:var(--card);stroke-width:2}
.cchart .d-own{fill:var(--own)}
.cchart .d-oth{fill:var(--other)}
.cchart .pick{stroke:var(--ink);stroke-width:1;opacity:.45}
.cchart .hov{stroke:var(--ink);stroke-width:1;opacity:.25}
.cchart .val{font-size:13px;font-weight:800;fill:var(--ink)}
.cchart .yr{font-weight:800;fill:var(--ink)}
.ckey{list-style:none;display:flex;flex-wrap:wrap;gap:4px 16px;padding:0;margin-top:0;margin-bottom:4px;font-size:.9em}
.ckey li{display:flex;align-items:baseline;gap:7px;margin:0}
.cledger{list-style:none;padding:0;margin-top:0;margin-bottom:14px}
.cledger li{display:flex;justify-content:space-between;align-items:baseline;gap:14px;margin:0;padding:8px 0;border-bottom:1px solid var(--line)}
.cledger b{white-space:nowrap;font-variant-numeric:tabular-nums}
.cledger .sw{margin-right:8px}
.cl em,.cledger em{display:inline-block;font-style:normal;font-size:.72em;font-weight:800;letter-spacing:.05em;text-transform:uppercase;background:var(--yellow);border-radius:999px;padding:1px 9px;white-space:nowrap}
.sw{flex:none;display:inline-block;width:14px;height:14px;border-radius:3px;transform:translateY(2px)}
.sw.fam{background:var(--own)}
.sw.bank{background:var(--other)}
.cbig{margin:1.1em 0 .25em}
.cbig span{display:block;font-weight:800}
.cbig b{display:block;font-size:48px;line-height:1.1;font-weight:800;letter-spacing:-.01em}
.cbars{margin:0 0 10px}
.crow{margin:0 0 12px;border-radius:6px}
.cl{display:flex;justify-content:space-between;align-items:baseline;gap:14px}
.cl b{white-space:nowrap;font-variant-numeric:tabular-nums}
.ctrack{height:14px;margin-top:5px;background:var(--other-soft);border-radius:0 4px 4px 0}
.ctrack i{display:block;height:100%;width:0;background:var(--other);border-radius:0 4px 4px 0;transition:width .25s}
.ctrack.two{display:flex;gap:2px}
.ctrack.two i{flex:none;border-radius:0}
.ctrack.two i.buy{background:var(--own)}
.ctrack.two i.end{border-radius:0 4px 4px 0}
.ctrack.two i[hidden]{display:none}
.cleg{list-style:none;padding:0;margin:0 0 14px}
.cleg li{display:flex;align-items:baseline;gap:8px;margin:.3em 0}
.cleg li[hidden]{display:none}
.cleg li span{flex:1}
.cleg b{white-space:nowrap;font-variant-numeric:tabular-nums}
.ctip{position:absolute;z-index:6;pointer-events:none;max-width:250px;background:var(--ink);color:var(--paper);border-radius:8px;padding:7px 11px;font-size:.84em;line-height:1.35;box-shadow:0 2px 10px rgba(0,0,0,.25)}
.ctip b,.ctip span{display:block}
.ctip b{font-size:1.1em}
#calc,#own,#pays,#life{scroll-margin-top:12px}
@media (min-width:520px){.cgrid{grid-template-columns:1fr 1fr}}
@media (max-width:359px){table.cback th,table.cback td{font-size:.8em;padding:8px 4px}}
@media (forced-colors:active){
  .ctrack,.sw{border:1px solid CanvasText}
  .ctrack i{background:CanvasText}
  .cchart .l-own,.cchart .l-oth,.cchart .pick{stroke:CanvasText}
  .cchart .l-oth{stroke-dasharray:2 5}
  .cchart .ref,.cchart .grid{stroke:GrayText}
  .cchart .dot{fill:CanvasText;stroke:Canvas}
  .cchart text{fill:CanvasText;stroke:none}
}
@media print{
  .calc{box-shadow:none}
  .cyears{position:static}
  #calcbox :focus-visible{outline:0}
  .cnums:not([open]),.cinfos button,.cchart+.aside{display:none}
  .cused{display:block;margin-top:12px}
  .cinfos{display:block;padding:0}
  .cnote,.cnote[hidden]{display:block!important;position:static;background:none;color:inherit;box-shadow:none;padding:0;margin:0 0 .6em;font-size:.9em}
  .cyears input,.cslide input,.cjump,#c-reset,.ctip{display:none!important}
  .ctrack,.ctrack i,.sw,.cl em,.cledger em,.csum,table.cback thead th{-webkit-print-color-adjust:exact;print-color-adjust:exact}
  .crow,.cledger li,table.cback,.cchart,.cbig{break-inside:avoid}
  .calc>h3,.chead,.ctitle{break-after:avoid}
}
"""

CALC_JS = r"""// The "What comes back" calculator on the family agreement page.
// It only does arithmetic on the numbers on the page. Nothing is sent anywhere and nothing is saved.
(function (root) {
  'use strict';
  var MONTHS = 360;      // a 30-year loan
  var YEARS = 30;
  var TAXINS = 0.0235;   // property tax and insurance: share of the price per year (same as the slideshow)
  var REPAIR = 0.01;     // repair fund: share of the price per year (same as the slideshow)
  var PAYERS = ['mom', 'bro', 'sis'], EVERYONE = ['gp', 'mom', 'bro', 'sis'];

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
      grow: clamp(S.grow, -50, 50) / 100, sell: clamp(S.sell, 0, 100) / 100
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
  // while the bank is still owed `owed`. Each side owns the part of the house its money paid for:
  // Grandma and Grandpa the part their house money bought, the three who pay the loan the rest,
  // less what the bank is still owed, split by what each one pays a month.
  function split(M, worth, owed) {
    var frac = M.price > 0 ? M.down / M.price : 0, gp = frac * worth, rest = (1 - frac) * worth - owed;
    if (rest < 0) { gp = Math.max(0, gp + rest); rest = 0; }
    var out = { gp: gp, rest: rest, left: Math.max(0, worth - owed) };
    PAYERS.forEach(function (k) { out[k] = rest * M.share[k]; });
    return out;
  }

  // Every year of the loan at once, for the charts: what each person gets back from a sale in that year,
  // and where an average month's loan payment goes.
  function curve(M) {
    var out = { back: { gp: [], mom: [], bro: [], sis: [] }, prin: [], int: [] }, y, a, s;
    for (y = 1; y <= YEARS; y++) {
      a = at(M, y); s = split(M, a.value * (1 - M.sell), a.owed);
      out.back.gp.push(s.gp); out.back.mom.push(s.mom); out.back.bro.push(s.bro); out.back.sis.push(s.sis);
      out.prin.push(a.mPrin); out.int.push(a.mInt);
    }
    return out;
  }

  // Someone moves out and the ones staying buy that person's part (`stake`), paid out evenly over `years` years.
  function buyout(M, who, stake, years) {
    var before = 0;
    PAYERS.forEach(function (k) { if (k !== who) before += M.pay[k]; });
    var perMonth = stake > 0 && years > 0 ? stake / (12 * years) : 0;
    return { stake: Math.max(0, stake), perMonth: perMonth, before: before, house: M.need, after: M.need + perMonth };
  }

  var api = { model: model, at: at, split: split, curve: curve, buyout: buyout };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; return; }
  root.HouseCalc = api;

  // ---------- the page ----------
  var d = root.document, box = d && d.getElementById('calcbox');
  if (!box) return;
  var NAME = { gp: 'Grandma and Grandpa', mom: 'Mom', bro: 'Brother', sis: 'Sister' };
  var DEF = { 'c-mom': 1400, 'c-bro': 800, 'c-sis': 800, 'c-rate': 7.21, 'c-price': 508500, 'c-down': 275900, 'c-grow': 3, 'c-sell': 7 };
  var year = 5;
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
  function list(names) { return names.length < 2 ? names.join('') : names.slice(0, -1).join(', ') + ' and ' + names[names.length - 1]; }
  function line(host, label, figure, sw, tag) {
    var li = el('li'), s = el('span');
    if (sw) s.appendChild(el('i', 'sw ' + sw));
    s.appendChild(d.createTextNode(label));
    if (tag) { s.appendChild(d.createTextNode(' ')); s.appendChild(el('em', '', tag)); }
    li.appendChild(s); li.appendChild(el('b', '', figure)); host.appendChild(li);
  }
  // Whole dollars that still add up to the rounded total: the biggest leftovers get the spare dollars.
  function whole(parts) {
    var sum = 0, fl = parts.map(function (v) { sum += v; return Math.floor(v); }), spare = Math.round(sum), i;
    fl.forEach(function (v) { spare -= v; });
    var order = parts.map(function (v, k) { return k; }).sort(function (a, b) { return (parts[b] - fl[b]) - (parts[a] - fl[a]); });
    for (i = 0; i < spare && i < order.length; i++) fl[order[i]]++;
    return fl;
  }
  // One month of one person's payment in year y: pay-down, interest, tax and insurance, repair fund.
  function monthParts(M, C, who, y) {
    var sh = M.share[who];
    return [C.prin[y - 1] * sh, C.int[y - 1] * sh, M.ti * sh, M.rep * sh];
  }

  // ---------- the pop-up: a few short lines beside the pointer; everything in it is also on the page ----------
  var tip = el('div', 'ctip'); tip.hidden = true; box.appendChild(tip);
  function hideTip() { tip.hidden = true; }
  function tipAt(lines, cx, cy, side) {
    tip.textContent = '';
    lines.forEach(function (t, i) { tip.appendChild(el(i ? 'span' : 'b', '', t)); });
    tip.hidden = false;
    var br = box.getBoundingClientRect(), w = tip.offsetWidth, h = tip.offsetHeight, x = cx - br.left + side;
    if (x + w > br.width - 4) x = side ? cx - br.left - w - side : br.width - w - 4;
    tip.style.left = Math.max(4, x) + 'px';
    tip.style.top = Math.max(0, cy - br.top - h - 8) + 'px';
  }

  // ---------- line charts ----------
  var NS = 'http://www.w3.org/2000/svg';
  function sv(tag, attrs, text) { var e = d.createElementNS(NS, tag), k; for (k in attrs) e.setAttribute(k, attrs[k]); if (text != null) e.textContent = text; return e; }
  function niceTop(max) {
    if (!(max > 1)) return { top: 100, step: 50 };
    var raw = max / 3, pow = Math.pow(10, Math.floor(Math.log(raw) / Math.LN10)), m = raw / pow;
    var step = (m <= 1 ? 1 : m <= 2 ? 2 : m <= 2.5 ? 2.5 : m <= 5 ? 5 : 10) * pow;
    return { top: Math.ceil(max / step - 1e-9) * step, step: step };
  }
  function axis(n) { return n >= 1e6 ? '$' + tidy(n / 1e6) + 'M' : n >= 10000 ? '$' + tidy(n / 1000) + 'k' : money(Math.round(n)); }

  // o: { series: [{ cls: 'own' | 'oth', v: [30 numbers] }], ref: text for a dashed line at $0 (or none),
  //      sel: the picked year, selText: figure printed over the picked year (or none),
  //      label: the chart read aloud, tip: function (year) -> lines for the pop-up }
  function draw(host, o) {
    var W = host.clientWidth, H = 210;
    host._c = null;
    if (!(W > 0)) return;
    var max = 0;
    o.series.forEach(function (s) { s.v.forEach(function (v) { if (v > max) max = v; }); });
    var nt = niceTop(max), top = nt.top, ticks = [], t, widest = 0;
    for (t = 0; t <= top + 1e-6; t += nt.step) { ticks.push(t); widest = Math.max(widest, axis(t).length); }
    var L = Math.max(30, Math.round(widest * 7 + 10)), R = 16, T = 26, B = 40, pw = W - L - R, ph = H - T - B;
    function X(y) { return L + (y - 1) / (YEARS - 1) * pw; }
    function Y(v) { return T + ph - (top > 0 ? v / top : 0) * ph; }
    var svg = sv('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img', 'aria-label': o.label });
    ticks.forEach(function (v) {
      if (v > 0 || !o.ref) svg.appendChild(sv('line', { 'class': 'grid', x1: L, x2: W - R, y1: Y(v), y2: Y(v) }));
      svg.appendChild(sv('text', { x: L - 8, y: Y(v) + 4, 'text-anchor': 'end' }, axis(v)));
    });
    [1, 5, 10, 15, 20, 25, 30].forEach(function (yy) {
      if (yy !== o.sel && Math.abs(X(yy) - X(o.sel)) >= 18) svg.appendChild(sv('text', { x: X(yy), y: T + ph + 18, 'text-anchor': 'middle' }, String(yy)));
    });
    svg.appendChild(sv('text', { 'class': 'yr', x: X(o.sel), y: T + ph + 18, 'text-anchor': 'middle' }, String(o.sel)));
    svg.appendChild(sv('text', { x: L + pw / 2, y: H - 4, 'text-anchor': 'middle' }, 'Years after you move in'));
    if (o.ref) svg.appendChild(sv('line', { 'class': 'ref', x1: L, x2: W - R, y1: Y(0), y2: Y(0) }));
    svg.appendChild(sv('line', { 'class': 'pick', x1: X(o.sel), x2: X(o.sel), y1: T - 5, y2: T + ph }));
    o.series.forEach(function (s) {
      var path = s.v.map(function (v, i) { return (i ? 'L' : 'M') + X(i + 1).toFixed(1) + ' ' + Y(v).toFixed(1); }).join('');
      svg.appendChild(sv('path', { 'class': 'ln l-' + s.cls, d: path }));
    });
    if (o.ref) svg.appendChild(sv('text', { 'class': 'reft', x: W - R, y: Y(0) - 7, 'text-anchor': 'end' }, o.ref));
    var hov = sv('g', { visibility: 'hidden' });
    hov.appendChild(sv('line', { 'class': 'hov', y1: T, y2: T + ph }));
    o.series.forEach(function (s) { hov.appendChild(sv('circle', { 'class': 'dot d-' + s.cls, r: 4 })); });
    svg.appendChild(hov);
    o.series.forEach(function (s) { svg.appendChild(sv('circle', { 'class': 'dot d-' + s.cls, r: 5, cx: X(o.sel), cy: Y(s.v[o.sel - 1]) })); });
    if (o.selText) {
      // The figure sits on top of the picked year's line, above the plot, where no line can run through it.
      var half = o.selText.length * 4.2 + 2;
      svg.appendChild(sv('text', { 'class': 'val', x: Math.max(L + half - 12, Math.min(X(o.sel), W - half - 2)), y: T - 10, 'text-anchor': 'middle' }, o.selText));
    }
    host.textContent = ''; host.appendChild(svg);
    host._c = { o: o, X: X, Y: Y, L: L, pw: pw, W: W, hov: hov };
  }
  function yearAt(host, clientX) {
    var c = host._c, r = host.getBoundingClientRect(), x = (clientX - r.left) * (c.W / r.width);
    return Math.round(clamp(1 + (x - c.L) / c.pw * (YEARS - 1), 1, YEARS));
  }
  each('.cchart', function (host) {
    host.addEventListener('pointermove', function (e) {
      var c = host._c;
      if (!c || e.pointerType !== 'mouse') return;
      var yy = yearAt(host, e.clientX), kids = c.hov.childNodes, r = host.getBoundingClientRect(), k = r.width / c.W;
      kids[0].setAttribute('x1', c.X(yy)); kids[0].setAttribute('x2', c.X(yy));
      c.o.series.forEach(function (s, i) { kids[i + 1].setAttribute('cx', c.X(yy)); kids[i + 1].setAttribute('cy', c.Y(s.v[yy - 1])); });
      c.hov.setAttribute('visibility', 'visible');
      var high = c.o.series.reduce(function (a, s) { return Math.max(a, s.v[yy - 1]); }, 0);
      tipAt(c.o.tip(yy), r.left + c.X(yy) * k, r.top + c.Y(high) * k, 14);
    });
    host.addEventListener('pointerleave', function () { if (host._c) host._c.hov.setAttribute('visibility', 'hidden'); hideTip(); });
    host.addEventListener('click', function (e) { if (!host._c) return; year = yearAt(host, e.clientX); hideTip(); render(); });
  });

  // ---------- part 1: the house is sold ----------
  // The figures as printed: rounded, and made to add up, so the table matches the sentence above it.
  function saleShown(M, A, sold) {
    var price = rb(A.value), cost = rb(A.value * M.sell), owed = rb(A.owed), out = { price: price, cost: cost, owed: owed, left: Math.max(0, price - cost - owed) };
    PAYERS.forEach(function (k) { out[k] = Math.min(rb(sold[k]), out.left); });
    out.gp = Math.max(0, out.left - out.mom - out.bro - out.sis);
    return out;
  }

  function partSale(M, A, y, sold, shown, C) {
    var g = M.grow * 100, frac = M.price > 0 ? M.down / M.price : 0;
    $('c-sale').textContent = 'After ' + yrs(y) + ' the house sells for about ' + money(shown.price) +
      (g > 0 ? ', if it gains ' + tidy(g) + '% a year' : g < 0 ? ', if it loses ' + tidy(-g) + '% a year' : ', if its price never moves') +
      '. Selling costs take ' + money(shown.cost) + (shown.owed > 0 ? ' and the bank is still owed ' + money(shown.owed) + '. ' : ' and the bank is already paid off. ') +
      (shown.left > 0 ? 'That leaves ' + money(shown.left) + ' for the family.' : 'That leaves nothing to split.');
    EVERYONE.forEach(function (k) {
      var tr = $('c-row-' + k);
      tr.cells[1].textContent = big(k === 'gp' ? M.down : M.pay[k] * 12 * y);
      tr.cells[2].textContent = money(shown[k]);
    });
    $('c-how-1').textContent = 'Grandma and Grandpa\u2019s ' + big(M.down) + ' paid for ' + pct(frac) + ' of the house, so ' + pct(frac) +
      ' of a sale is theirs. The rest, after the bank is paid, goes to Mom, Brother and Sister, by how much each one pays a month.';
    var back = shown.mom + shown.bro + shown.sis, paidIn = M.payIn * 12 * y, low = shown.gp < rb(M.down) - 50, note = $('c-sale-note'), text = '';
    if (!(shown.left > 0)) text = 'After the selling costs and the bank, there is nothing left to split. Selling this early costs money.';
    else if (back < 1 && low) text = 'Selling this early costs money. Grandma and Grandpa would get back ' + money(shown.gp) + ' of the ' + big(M.down) +
      ' they put in, and nothing has built up for Mom, Brother and Sister yet. This account wants time.';
    else if (back < 1) text = 'Nothing has built up for Mom, Brother and Sister yet. This early, the selling costs are bigger than what has been paid down. This account wants time.';
    else if (low) text = 'Notice that Grandma and Grandpa would get back ' + money(shown.gp) + ' of the ' + big(M.down) + ' they put in. Selling this early costs money.';
    else if (paidIn > 0 && back >= paidIn) text = 'At these numbers Mom, Brother and Sister get back more than they paid in. That takes a lot of growth, and growth is the part nobody can promise.';
    note.hidden = !text; note.textContent = text;

    var who = picked('c-who') || 'mom', name = NAME[who], v = C.back[who];
    $('c-ch1-t').textContent = 'What ' + name + ' gets back if the house is sold, year by year';
    draw($('c-ch1'), {
      series: [{ cls: 'own', v: v }], ref: 'Rent gives back $0', sel: y, selText: money(shown[who]),
      label: 'Line chart. If the house is sold, ' + name + ' gets back about ' + big(v[0]) + ' after 1 year, ' + money(shown[who]) + ' after ' + yrs(y) +
        ' and ' + big(v[YEARS - 1]) + ' after 30 years. Rent gives back $0 every year.',
      tip: function (yy) { return ['After ' + yrs(yy), name + ' gets back ' + big(v[yy - 1]), 'Paid in ' + big(M.pay[who] * 12 * yy), 'Rent gives back $0']; }
    });
  }

  // ---------- the drill-down: where each payment goes ----------
  function partPay(M, A, y, sold, shown, C) {
    var who = picked('c-who') || 'mom', name = NAME[who], sh = M.share[who], pay = M.pay[who];
    var raw = monthParts(M, C, who, y), cost = raw[0] + raw[1] + raw[2] + raw[3], w = whole(raw), short = cost > pay + 1;
    var extra = Math.round(pay) - (w[0] + w[1] + w[2] + w[3]), led = $('c-p1-led'), how = $('c-p1-how'), sum = $('c-p1-sum');
    $('c-p1-lead').textContent = !(pay > 0) ? name + ' pays $0 a month at these numbers, so there is nothing to split.'
      : short ? name + ' pays ' + usd(pay) + ' a month, and ' + name + '\u2019s share of the bills is ' + usd(cost) + '. In year ' + y + ', one month of those bills goes here:'
      : name + ' pays ' + usd(pay) + ' a month. In year ' + y + ', one month of it goes here:';
    led.textContent = '';
    line(led, 'Pays down the loan', money(w[0]), 'fam', 'the savings part');
    line(led, 'Interest to the bank', money(w[1]), 'bank');
    line(led, 'Property tax and home insurance', money(w[2]));
    line(led, 'Repair fund, for when something breaks', money(w[3]));
    if (extra > 0) line(led, 'Left over, into the house account', money(extra));

    var prin = C.prin.map(function (v) { return v * sh; }), intr = C.int.map(function (v) { return v * sh; }), cross = 0, yy;
    for (yy = 1; yy <= YEARS && !cross; yy++) if (prin[yy - 1] >= intr[yy - 1]) cross = yy;
    draw($('c-ch2'), {
      series: [{ cls: 'oth', v: intr }, { cls: 'own', v: prin }], sel: y,
      label: 'Line chart. Of ' + name + '\u2019s monthly payment, the part that pays down the loan grows from ' + usd(prin[0]) + ' in year 1 to ' + usd(prin[YEARS - 1]) +
        ' in year 30. Interest to the bank shrinks from ' + usd(intr[0]) + ' to ' + usd(intr[YEARS - 1]) + '.',
      tip: function (hy) { var p = whole(monthParts(M, C, who, hy)); return ['Year ' + hy, 'Pays down the loan ' + money(p[0]), 'Interest to the bank ' + money(p[1])]; }
    });
    how.textContent = !(M.loan > 0.5) ? 'At these numbers there is no loan, so nothing goes to the bank.'
      : !(M.i > 0) ? 'At 0% there is no interest, so the whole loan payment is savings.'
      : cross <= 1 ? 'The savings part is the bigger of the two from the first year.'
      : 'The savings part starts small, because the bank collects its interest first. It grows every year, and from year ' + cross + ' it is the bigger of the two.';

    sum.hidden = !(pay > 0);
    if (!(pay > 0)) return;
    var frac = M.price > 0 ? M.down / M.price : 0, paid = pay * 12 * y, sB = rb(sh * A.cumPrin), sC = rb(sh * (1 - frac) * A.value * M.sell);
    var sGain = shown[who] - sB + sC, head = 'After ' + yrs(y) + ', ' + money(sB) + ' of the ' + big(paid) + ' ' + name + ' has paid in has gone to the loan. ';
    sum.textContent = !(sold.rest > 0 && shown[who] > 0) ? head + 'Selling costs would eat all of it for now, which is why the table says $0.'
      : sGain >= 0 ? head + 'Add ' + name + '\u2019s part of what the house gained (' + money(sGain) + '), take off ' + name + '\u2019s part of the selling costs (' + money(sC) +
        '), and that is the ' + money(shown[who]) + ' in the table.'
      : head + 'Take off ' + name + '\u2019s part of what the house lost (' + money(-sGain) + ') and of the selling costs (' + money(sC) + '), and that is the ' +
        money(shown[who]) + ' in the table.';
  }

  // ---------- part 2: someone moves out ----------
  function setRow(row, label, figure, tipText) {
    row.querySelector('.cl span').textContent = label;
    row.querySelector('.cl b').textContent = figure;
    row.setAttribute('data-tipb', figure);
    row.setAttribute('data-tip', tipText);
  }

  function partOut(M, A, y, paper, shown) {
    var who = picked('c-out') || 'mom', name = NAME[who], gp = who === 'gp', over = Math.round(clamp(picked('c-over'), 1, 30));
    var stake = Math.max(0, rb(paper[who])), B = buyout(M, who, stake, over), stay = list(PAYERS.filter(function (k) { return k !== who; }).map(function (k) { return NAME[k]; }));
    var per = Math.round(B.perMonth), house = Math.round(B.house), before = Math.round(B.before), after = house + per, max = Math.max(after, before, 1);
    var part = gp ? 'their part' : name + '\u2019s part';
    $('c-out-lead').textContent = 'After ' + yrs(y) + ', ' + name + (gp ? ' leave with about' : ' leaves with about');
    $('c-out-amt').textContent = money(stake);

    var base = gp ? rb(M.down) : rb(M.share[who] * A.cumPrin), gain = stake - base, why;
    if (!(stake > 0)) why = 'Nothing has built up to pay out yet at these numbers.';
    else if (gp) why = 'That is the ' + money(base) + ' they put in, ' + (gain >= 0 ? 'plus ' + money(gain) + ' of what the house gained.' : 'minus ' + money(-gain) + ' of what the house lost.');
    else why = 'That is ' + money(base) + ' paid down on the loan, ' + (gain >= 0 ? 'plus ' + money(gain) + ' of what the house gained.' : 'minus ' + money(-gain) + ' of what the house lost.') +
      ' A renter leaves with $0.';
    $('c-out-why').textContent = why;

    var rows = $('c-out-rows'), now = rows.querySelector('[data-k="now"]'), aft = rows.querySelector('[data-k="after"]'), segs = aft.querySelectorAll('.ctrack i');
    setRow(now, stay + ' pay now', money(before), 'What ' + stay + ' pay between them each month today.');
    setRow(aft, 'After ' + name + (gp ? ' move out' : ' moves out'), money(after),
      per > 0 ? money(house) + ' for the house, plus ' + money(per) + ' to pay out ' + part + '.' : 'The house costs the same ' + money(house) + ' a month.');
    now.querySelector('.ctrack i').style.width = (before / max * 100) + '%';
    segs[0].style.width = per > 0 ? 'calc(' + (house / max * 100) + '% - 2px)' : (house / max * 100) + '%';
    segs[1].style.width = (per / max * 100) + '%';
    segs[1].hidden = !(per > 0);
    segs[0].className = per > 0 ? '' : 'end';
    segs[1].className = 'buy end';
    $('c-out-house').textContent = money(house);
    $('c-out-buyrow').hidden = !(per > 0);
    $('c-out-buyl').textContent = (gp ? 'Their' : name + '\u2019s') + ' payout, for ' + yrs(over);
    $('c-out-buy').textContent = money(per);

    var buys = per > 0 ? 'The extra ' + money(per) + ' buys ' + part + ' of the house, and stops after ' + yrs(over) + '.' : 'There is no part to buy out yet.';
    $('c-out-sum').textContent = gp ? 'Grandma and Grandpa pay nothing each month, so the house bill stays the same. ' + buys
      : M.pay[who] > 0 ? name + '\u2019s ' + usd(M.pay[who]) + ' a month stops, so ' + stay + ' cover the whole house bill. ' + buys
      : name + ' pays $0 a month at these numbers, so the house bill does not change. ' + buys;

    var warn = $('c-out-warn'), strong = '', text = '';
    if (gp && per > 0.2 * house) { strong = 'This is the big one.'; text = 'It could force a sale, so plan for it now. A longer payout helps. See question 11 below.'; }
    else if (!gp && after > 1.25 * before) { strong = 'That is a big jump.'; text = 'A longer payout softens it. So does someone new moving in and taking over the payment. See question 9 below.'; }
    warn.hidden = !strong; warn.textContent = '';
    if (strong) { warn.appendChild(el('b', '', strong + ' ')); warn.appendChild(d.createTextNode(text)); }

    $('c-out-alt').textContent = 'The other way is to sell the house and split it, as in part 1. ' + name + ' would get about ' +
      (shown[who] < stake ? money(shown[who]) + ' instead of ' + money(stake) + ', because selling costs come out first, and everybody has to move.' : 'the same, and everybody has to move.') +
      ' I would keep that as the emergency exit.';
  }

  function render() {
    var S = { rate: num('c-rate'), price: num('c-price'), down: num('c-down'), grow: num('c-grow'), sell: num('c-sell'), mom: num('c-mom'), bro: num('c-bro'), sis: num('c-sis') };
    var M = model(S), y = year, A = at(M, y), C = curve(M);
    var paper = split(M, A.value, A.owed), sold = split(M, A.value * (1 - M.sell), A.owed), shown = saleShown(M, A, sold);
    ['c-years', 'c-years2'].forEach(function (id) {
      $(id).value = y; $(id).setAttribute('aria-valuetext', yrs(y)); $(id + '-out').textContent = yrs(y);
    });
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
    partSale(M, A, y, sold, shown, C); partPay(M, A, y, sold, shown, C); partOut(M, A, y, paper, shown);
  }

  box.addEventListener('input', function (e) {
    var id = e.target && e.target.id;
    if (id === 'c-years' || id === 'c-years2') year = Math.round(clamp(e.target.value, 1, YEARS));
    render();
  });
  box.addEventListener('change', function (e) { if (e.target && DOLLARS[e.target.id]) show(e.target.id, num(e.target.id)); render(); });
  each('.cjump button', function (b) {
    b.addEventListener('click', function () { year = +b.getAttribute('data-year'); render(); });
  });
  $('c-reset').addEventListener('click', function () {
    Object.keys(DEF).forEach(function (id) { show(id, DEF[id]); });
    year = 5; render();
  });
  $('c-drill').addEventListener('toggle', render);   // its chart can only be drawn once it has a width
  root.addEventListener('resize', render);

  // The two "i" notes under the table: they open on hover, on a tap or click, and from the keyboard.
  var infos = box.querySelector('.cinfos'), notes = [];
  function setNote(st, open) { st.n.hidden = !open; st.b.setAttribute('aria-expanded', String(open)); }
  function closeNotes() { notes.forEach(function (st) { st.pinned = false; setNote(st, false); }); }
  function pinned() { return notes.some(function (st) { return st.pinned; }); }
  each('.cinfos button', function (b) {
    var st = { b: b, n: $(b.getAttribute('aria-controls')), pinned: false };
    notes.push(st);
    b.addEventListener('click', function () { var open = !st.pinned; closeNotes(); st.pinned = open; setNote(st, open); });
    b.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse' && !pinned()) { closeNotes(); setNote(st, true); } });
  });
  infos.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse' && !pinned()) closeNotes(); });

  // The pop-up over a bar: the figure first, then what it is.
  function showTip(t) {
    if (!t.getAttribute('data-tip')) { hideTip(); return; }
    var r = t.getBoundingClientRect();
    tipAt([t.getAttribute('data-tipb'), t.getAttribute('data-tip')], r.left, r.top, 0);
  }
  function tipTarget(e) { return e.target && e.target.closest ? e.target.closest('[data-tip]') : null; }
  function inChart(e) { return !!(e.target && e.target.closest && e.target.closest('.cchart')); }
  box.addEventListener('pointerover', function (e) { var t = tipTarget(e); if (t) showTip(t); else if (e.pointerType === 'mouse' && !inChart(e)) hideTip(); });
  box.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') hideTip(); });
  box.addEventListener('focusin', function (e) { var t = tipTarget(e); if (t) showTip(t); else hideTip(); });
  box.addEventListener('focusout', hideTip);
  d.addEventListener('click', function (e) {
    var t = box.contains(e.target) ? tipTarget(e) : null;
    if (t) showTip(t); else hideTip();
    if (!infos.contains(e.target)) closeNotes();
  });
  d.addEventListener('keydown', function (e) { if (e.key === 'Escape') { hideTip(); closeNotes(); } });

  render();
})(typeof window !== 'undefined' ? window : this);
"""
