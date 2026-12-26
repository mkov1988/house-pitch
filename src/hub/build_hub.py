"""Builds the family hub: the home page, one page per person, the shared pages, the styles and the script.
Run: python3 src/hub/build_hub.py   (writes into the top folder of the site)"""
import html
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import calc  # noqa: E402
import pages  # noqa: E402
import people  # noqa: E402

SITE = 'One big house'

# file name, name in the menu
MENU = [
    ('index', 'Home'),
    ('grandparents', 'Grandma and Grandpa'),
    ('mom', 'Mom'),
    ('brother', 'Brother'),
    ('sister', 'Sister'),
    ('guide', 'The whole guide'),
    ('timeline', 'The timeline'),
    ('agent', 'Pick an agent'),
    ('agreement', 'The family agreement'),
    ('money', 'The money'),
    ('who', 'Who to ask'),
    ('ask', 'Ask AI'),
    ('words', 'Words explained'),
]


def href(name):
    return './' if name == 'index' else name + '.html'


def layout(name, title, body, cls='', scripts=()):
    items = ''.join(
        f'<a href="{href(n)}"{" aria-current=\"page\"" if n == name else ""}>{label}</a>' for n, label in MENU)
    items += '<a href="slides/">The slideshow</a>'
    foot = ' · '.join(f'<a href="{href(n)}">{label}</a>' for n, label in MENU if n != name)
    back = '' if name == 'index' else '<a class="back" href="./">← Home</a>\n'
    page_id = 'home' if name == 'index' else name
    more = ''.join(f'\n<script src="{src}" defer></script>' for src in scripts)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<meta name="theme-color" content="#f6f1e7">
<meta name="color-scheme" content="light">
<title>{html.escape(title)} · {SITE}</title>
<link rel="preload" href="assets/anton.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/hub.css">
</head>
<body class="{cls}" data-page="{page_id}">
<a class="skip" href="#main">Skip to the page</a>
<header class="top">
  <a class="brand" href="./">{SITE}</a>
  <details class="menu"><summary>Menu</summary><nav class="menu-list" aria-label="All pages">{items}</nav></details>
</header>
<main id="main">
{back}{body}
</main>
<footer>
  <p>Fine print from the robot: I'm Snacky, Michael's AI. I built this to help, and I am a family cheat sheet, not
  legal, tax or lending advice. If something here is wrong, that is my fault and not Michael's. He was very clear
  about that part. Rules and rates change, so check the big decisions with the people on
  <a href="who.html">Who to ask</a>. Dollar figures are estimates from December 2026.</p>
  <p class="flinks">{foot} · <a href="slides/">The slideshow</a></p>
</footer>
<script src="assets/hub.js" defer></script>{more}
</body>
</html>
"""


SAY_LABEL = {'notice': 'Write this'}


def clean(text):
    """Scripts are written across several source lines; make them one tidy paragraph."""
    return re.sub(r'\s+', ' ', text).strip()


def render_steps(steps):
    out = []
    for i, s in enumerate(steps, 1):
        say = ''
        if s['say']:
            label = SAY_LABEL.get(s['id'], 'Say this')
            say = (f'<div class="say"><div class="sayh">{label}</div><p class="sayt">{clean(s["say"])}</p>'
                   f'<button type="button" class="copy">Copy the words</button></div>')
        done = f'<p class="donewhen"><b>Done when:</b> {s["done"]}</p>' if s['done'] else ''
        out.append(f"""<details class="step" id="s-{s['id']}" data-step="{s['id']}"{' open' if i == 1 else ''}>
<summary><span class="num">{i}</span><span class="st"><b>{s['title']}</b><small>{s['meta']}</small></span><span class="chev" aria-hidden="true"></span></summary>
<div class="sb">
{s['body']}
{say}
{done}
<p class="askrow"><a class="askstep" href="ask.html" target="_blank" rel="noopener noreferrer">Ask AI about this step</a>
<a class="askown" href="ask.html">or type your own question</a></p>
<label class="tick"><input type="checkbox"> <span>I've done this</span></label>
</div>
</details>""")
    return '\n'.join(out)


def person_page(heading, lede, steps, rules=''):
    return f"""<span class="kicker">Your steps</span>
<h1>{heading}</h1>
<p class="lede">{lede.format(n=len(steps))}</p>
<div class="next" id="next" hidden>
  <div class="nl">Your next step</div>
  <a id="nextlink" href="#"></a>
  <div class="bar"><i id="bar"></i></div>
  <div class="np" id="np"></div>
</div>
<p class="saved">Tap a step to open it. Your ticks stay on this phone or computer. Nobody else can see them, including me.</p>
<p class="tools"><button type="button" class="linkbtn" id="openall">Open all steps</button>
<button type="button" class="linkbtn" id="printbtn">Print this page</button></p>
{rules}
<div class="steps">
{render_steps(steps)}
</div>
<div class="tip"><b>Stuck on a step?</b> That is normal. Nobody is born knowing what escrow is.
<a href="who.html">Who to ask</a> says whose job your question is.
A word you don't know is on <a href="words.html">Words explained</a>.</div>
"""


PEOPLE = {
    'grandparents': dict(
        heading='Grandma and Grandpa',
        lede='You two make this whole plan possible, and you get the best deal in it: sell one house, get the '
             'first floor of a bigger one, and pay $0 a month. Here are your {n} steps, in order. The family does '
             'the heavy lifting. I would help carry, but I have no hands.',
        steps=people.GRANDPARENTS, rules='', cls='big'),
    'mom': dict(
        heading='Mom',
        lede='You have {n} steps: get on the loan, end your lease at the right moment, '
             'and move into a house where you have your own bathroom. One step at a time. I will keep your place.',
        steps=people.loan_trio('mom', '$1,400', True), rules=people.RULES_LOAN, cls=''),
    'brother': dict(
        heading='Brother',
        lede='You have {n} steps: get on the loan, end your lease at the right moment, and move into a house '
             'with a lot more room. One step at a time. I will keep your place.',
        steps=people.loan_trio('brother', '$800', True), rules=people.RULES_LOAN, cls=''),
    'sister': dict(
        heading='Sister',
        lede='You have {n} steps. You have no lease to end, so yours is the shortest list. '
             'Grandma and Grandpa would love a hand with the packing. One step at a time. I will keep your place.',
        steps=people.loan_trio('sister', '$800', False), rules=people.RULES_LOAN, cls=''),
}

SHARED = {
    'index': ('The plan', pages.HOME),
    'guide': ('The whole guide', pages.GUIDE),
    'timeline': ('The timeline', pages.TIMELINE),
    'agent': ('Pick an agent', pages.AGENT),
    'agreement': ('The family agreement', pages.AGREEMENT.replace('<!-- calculator -->', calc.CALC_HTML.strip())),
    'money': ('The money', pages.MONEY),
    'who': ('Who to ask', pages.WHO),
    'ask': ('Ask AI', pages.ASK),
    'words': ('Words explained', pages.WORDS),
}

# Pages that load a script of their own after the shared one.
EXTRA_JS = {'agreement': ('assets/calc.js',)}

CSS = r"""
@font-face{font-family:"Anton";src:url(anton.woff2) format("woff2");font-weight:400;font-style:normal;font-display:swap}
:root{--paper:#f6f1e7;--card:#fffdf8;--ink:#1b1a17;--dim:#5c574d;--line:#d9d2c4;--yellow:#ffd23f;--yellow-soft:#fff3c4;--gold:#a87900;--red:#b3261e;--red-soft:#fdeeea;--green:#1f7a3a;--head:Anton,Impact,"Arial Narrow",sans-serif}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth;scroll-padding-top:14px}
body{margin:0;background:var(--paper);color:var(--ink);font:18px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;overflow-wrap:break-word}
body.big{font-size:21px}
:focus-visible{outline:3px solid #1a5fb4;outline-offset:3px;border-radius:4px}
.skip{position:absolute;left:-999px;top:0;background:var(--ink);color:var(--paper);padding:10px 14px;z-index:20}
.skip:focus{left:8px;top:8px}

.top{position:relative;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:12px 18px;border-bottom:2px solid var(--ink)}
.brand{font-family:var(--head);text-transform:uppercase;font-size:24px;letter-spacing:.02em;line-height:1;color:var(--ink);text-decoration:none}
.menu summary{list-style:none;cursor:pointer;font-weight:800;font-size:16px;border:2px solid var(--ink);border-radius:999px;padding:8px 18px;background:var(--yellow);min-height:44px;display:flex;align-items:center}
.menu summary::-webkit-details-marker{display:none}
.menu-list{position:absolute;left:12px;right:12px;top:calc(100% + 6px);z-index:10;display:grid;gap:2px;background:var(--card);border:2px solid var(--ink);border-radius:16px;padding:8px;box-shadow:6px 6px 0 var(--ink);font-size:18px;max-height:calc(100vh - 84px);overflow-y:auto}
.menu-list a{padding:11px 14px;border-radius:10px;text-decoration:none;font-weight:600}
.menu-list a[aria-current]{background:var(--yellow-soft)}

main{max-width:740px;margin:0 auto;padding:22px 18px 56px}
a{color:inherit;text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:3px;text-decoration-color:var(--gold)}
a:hover{background:var(--yellow-soft)}
.back{display:flex;align-items:center;width:max-content;min-height:44px;font-weight:700;margin:-6px 0 8px;text-decoration:none}
.kicker{display:inline-block;background:var(--yellow);padding:4px 10px;font-weight:800;font-size:13px;letter-spacing:.08em;text-transform:uppercase}
h1,h2{font-family:var(--head);font-weight:400;text-transform:uppercase;letter-spacing:.01em;text-wrap:balance}
h1{font-size:clamp(42px,12vw,72px);line-height:1.02;margin:.22em 0 .32em}
h2{font-size:clamp(28px,7.2vw,36px);line-height:1.1;margin:1.7em 0 .5em}
h2::before{content:"";display:block;width:56px;height:8px;background:var(--yellow);margin-bottom:12px}
h3{font-size:1.12em;line-height:1.3;margin:0 0 .4em}
p,ul,ol,dl{margin:0 0 1em}
ul,ol{padding-left:1.3em}
li{margin:.4em 0}
.lede{font-size:1.16em;line-height:1.45}
.more{font-weight:800}

.warn,.tip,.take{padding:14px 16px;border-radius:12px;margin:1.3em 0;border-left:7px solid}
.warn{background:var(--red-soft);border-color:var(--red)}
.tip,.take{background:var(--yellow-soft);border-color:var(--gold)}
.warn>:last-child,.tip>:last-child,.take>:last-child{margin-bottom:0}
.warn ol,.warn ul{margin-top:.5em}

.people{display:grid;gap:16px;margin:0 6px 1.6em 0}
.person{display:grid;gap:6px;padding:18px;background:var(--card);border:2px solid var(--ink);border-radius:18px;box-shadow:6px 6px 0 var(--ink);text-decoration:none}
.person:hover{background:#fff;transform:translate(-1px,-1px)}
.person b{font-family:var(--head);font-weight:400;font-size:32px;line-height:1.05;text-transform:uppercase}
.person span{color:var(--dim)}
.person i{font-style:normal;font-weight:800;justify-self:start;background:var(--yellow);border-radius:999px;padding:6px 14px;margin-top:6px}
.cont{display:block;margin:0 0 1.2em;padding:14px 16px;background:var(--ink);color:var(--paper);border-radius:14px;font-weight:800;text-decoration:none}
.cont:hover{background:#000}

ol.plan{list-style:none;padding:0;counter-reset:p}
ol.plan li{counter-increment:p;position:relative;padding:2px 0 2px 54px;margin:.75em 0;min-height:44px}
ol.plan li::before{content:counter(p);position:absolute;left:0;top:0;width:42px;height:42px;border-radius:50%;background:var(--ink);color:var(--paper);font-family:var(--head);font-size:24px;display:grid;place-items:center}

.tiles{display:grid;gap:12px}
.tiles a{display:grid;gap:2px;padding:14px 16px;background:var(--card);border:1px solid var(--line);border-radius:14px;text-decoration:none}
.tiles a:hover{border-color:var(--ink);background:#fff}
.tiles b{font-size:1.08em}
.tiles span{color:var(--dim);font-size:.94em}

.next{position:sticky;top:8px;z-index:5;background:var(--yellow);border:2px solid var(--ink);border-radius:16px;padding:12px 16px;margin:1em 0;box-shadow:4px 4px 0 var(--ink)}
.nl{font-size:.72em;font-weight:800;letter-spacing:.08em;text-transform:uppercase}
.next a{display:block;font-weight:800;font-size:1.12em;line-height:1.25;text-decoration-color:var(--ink)}
.next a:hover{background:none}
.bar{height:8px;background:rgba(0,0,0,.16);border-radius:99px;margin:10px 0 4px;overflow:hidden}
.bar i{display:block;height:100%;width:0;background:var(--ink);border-radius:99px;transition:width .3s}
.np{font-size:.8em;font-weight:700}
.saved,.aside{color:var(--dim);font-size:.9em}
.signoff{font-weight:800;font-size:1.1em;margin:2em 0 0}
.signoff span{display:block;font-weight:400;font-size:.82em;color:var(--dim)}
.tools{display:flex;flex-wrap:wrap;gap:10px}
.linkbtn{font:inherit;font-size:.9em;font-weight:700;color:var(--ink);background:var(--card);border:1px solid var(--ink);border-radius:999px;padding:8px 16px;min-height:44px;cursor:pointer}

.steps{display:grid;gap:12px;margin:1.2em 0}
.step{background:var(--card);border:2px solid var(--ink);border-radius:16px;scroll-margin-top:120px}
.step summary{display:grid;grid-template-columns:auto 1fr auto;gap:12px;align-items:center;padding:14px;cursor:pointer;list-style:none;border-radius:14px}
.step summary::-webkit-details-marker{display:none}
.num{width:44px;height:44px;border-radius:50%;background:var(--ink);color:var(--paper);font-family:var(--head);font-size:24px;line-height:1;display:grid;place-items:center}
.st b{display:block;line-height:1.25;font-size:1.06em}
.st small{display:block;color:var(--dim);font-size:.8em;line-height:1.35;margin-top:3px}
.chev{width:24px;height:24px;display:grid;place-items:center}
.chev::before{content:"";width:10px;height:10px;border-right:3px solid var(--ink);border-bottom:3px solid var(--ink);transform:translateY(-3px) rotate(45deg);transition:transform .2s}
.step[open] .chev::before{transform:translateY(2px) rotate(225deg)}
.sb{padding:14px 16px 16px;border-top:1px solid var(--line)}
.step.done{border-color:var(--green)}
.step.done .num{background:var(--green)}
.step.done .st b{text-decoration:line-through;text-decoration-thickness:2px}
.say{background:#fff;border:2px dashed var(--ink);border-radius:14px;padding:14px 16px;margin:1.1em 0}
.sayh{font-family:var(--head);text-transform:uppercase;letter-spacing:.04em;font-size:.95em;margin-bottom:6px}
.sayt{margin:0 0 12px}
.copy{font:inherit;font-weight:800;color:var(--ink);background:var(--yellow);border:2px solid var(--ink);border-radius:999px;padding:8px 18px;min-height:44px;cursor:pointer}
.donewhen{background:var(--yellow-soft);border-radius:10px;padding:10px 14px}
.tick{display:flex;align-items:center;gap:12px;font-weight:800;padding:12px 14px;border:2px solid var(--ink);border-radius:12px;background:#fff;cursor:pointer;min-height:52px}
.tick input{width:26px;height:26px;margin:0;accent-color:var(--green);flex:none}

.askrow{display:flex;flex-wrap:wrap;align-items:center;gap:8px 16px;margin:1.1em 0}
.askstep,.askgo{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:10px 20px;background:var(--ink);color:var(--paper);border:2px solid var(--ink);border-radius:999px;font-weight:800;text-decoration:none;cursor:pointer;font:inherit;font-weight:800}
.askstep:hover,.askgo:hover{background:#000;color:#fff}
.askstep,.askgo,.chips a,.after .alt{-webkit-tap-highlight-color:transparent;-webkit-user-select:none;user-select:none}
.askown{font-size:.9em;color:var(--dim)}
.askbox{background:var(--card);border:2px solid var(--ink);border-radius:18px;padding:16px;box-shadow:6px 6px 0 var(--ink);margin:1.2em 6px 1.6em 0}
.askbox label{display:block;font-weight:800;margin-bottom:6px}
.askbox textarea{display:block;width:100%;font:inherit;color:var(--ink);background:#fff;border:2px solid var(--ink);border-radius:12px;padding:12px;min-height:5.2em;resize:vertical}
.askgo{width:100%;font-size:1.15em;min-height:58px;margin-top:12px}
.asknote{font-size:.84em;color:var(--dim);margin:10px 0 0;text-align:center}
.who-i{border:0;padding:0;margin:0 0 14px}
.who-i legend{font-weight:800;padding:0;margin-bottom:6px}
.who-i div{display:flex;flex-wrap:wrap;gap:8px}
.who-i label{display:inline-flex;align-items:center;gap:8px;margin:0;font-weight:600;padding:8px 14px;border:1px solid var(--ink);border-radius:999px;background:#fff;min-height:44px;cursor:pointer}
.who-i input{width:18px;height:18px;margin:0;accent-color:var(--ink)}
.chips{display:grid;gap:10px;margin:0 0 1.4em}
.chips a{display:block;padding:12px 16px;background:var(--card);border:1px solid var(--ink);border-radius:14px;text-decoration:none;font-weight:600}
.chips a::after{content:" →";font-weight:800}
.after{background:var(--yellow-soft);border:2px solid var(--ink);border-radius:14px;padding:14px 16px;margin:0 0 1.4em}
.after>:last-child{margin-bottom:0}
.after .copy{margin:4px 8px 4px 0}
.after .alt{display:inline-flex;align-items:center;min-height:44px;padding:8px 16px;margin:4px 8px 4px 0;border:1px solid var(--ink);border-radius:999px;background:#fff;text-decoration:none;font-weight:700}
.toc{display:flex;flex-wrap:wrap;gap:8px;margin:1.2em 0}
.toc a{padding:7px 14px;border:1px solid var(--ink);border-radius:999px;text-decoration:none;font-size:.9em;font-weight:600;background:var(--card)}
.pick{background:var(--card);border:2px solid var(--ink);border-radius:18px;padding:18px;margin:0 6px 1.4em 0;box-shadow:6px 6px 0 var(--ink)}
.runner{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px;margin:0 0 12px}
.pick h3,.runner h3{font-family:var(--head);font-weight:400;text-transform:uppercase;font-size:32px;line-height:1.05;margin:0 0 4px}
.runner h3{font-size:26px}
.where{color:var(--dim);font-weight:700;margin:0 0 .8em}
.pick li{margin:.55em 0}
.reach{display:flex;flex-wrap:wrap;gap:8px;margin:1em 0 .7em}
.reach a{display:block;max-width:100%;min-height:44px;padding:10px 16px;line-height:1.4;border:1px solid var(--ink);border-radius:22px;background:#fff;font-weight:700;text-decoration:none;overflow-wrap:anywhere}
.reach a:first-child{background:var(--yellow);border-width:2px;font-weight:800}
.pick>:last-child,.runner>:last-child{margin-bottom:0}
.nw{white-space:nowrap}
.option,.who,.cost,.phase{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px;margin:0 0 12px}
.option>:last-child,.who>:last-child,.cost>:last-child,.phase>:last-child{margin-bottom:0}
.option p,.who p,.phase p{margin-bottom:.5em}
.phase{border-left:7px solid var(--ink)}
.when{display:inline-block;background:var(--ink);color:var(--paper);border-radius:999px;padding:3px 12px;font-size:.74em;font-weight:800;letter-spacing:.06em;text-transform:uppercase;margin-bottom:8px}
.cost>b{display:block}
.cost>span{display:block;font-weight:800;color:var(--gold);margin-bottom:6px}
dl.qa dt,dl.words dt{font-weight:800;margin-top:1.1em}
dl.qa dd,dl.words dd{margin:.15em 0 0}
dl.words dt{scroll-margin-top:16px}
ol.qs li{margin:1em 0}
ol.qs span{display:block;color:var(--dim);font-size:.95em;margin-top:3px}
ol.ask li{margin:1.1em 0}
ol.ask i{display:block;font-style:normal;color:var(--dim);font-size:.94em}
ol.ask li>span{display:block;height:2.3em;border-bottom:2px solid var(--line)}
ul.blanks{list-style:none;padding:0}
ul.blanks li{margin:1.1em 0;line-height:2}
ul.blanks span{display:inline-block;min-width:8.5em;height:1.2em;border-bottom:2px solid var(--ink);vertical-align:baseline;margin:0 .35em}
ul.blanks span.short{min-width:3em}
.scroll{overflow-x:auto;margin:0 0 1em}
table.score{border-collapse:collapse;width:100%;table-layout:fixed;background:var(--card)}
table.score th,table.score td{border:1px solid var(--ink);padding:9px 8px;text-align:left;font-size:.9em}
table.score th{background:var(--yellow)}
table.score td:not(:first-child),table.score th:not(:first-child){width:17%;text-align:center;font-size:.8em}

footer{max-width:740px;margin:0 auto;padding:22px 18px 44px;border-top:2px solid var(--ink);color:var(--dim);font-size:.86em}
.flinks{line-height:2}

@media (min-width:640px){
  .people,.tiles{grid-template-columns:1fr 1fr}
  .menu-list{left:auto;width:320px}
  .cost{display:grid;grid-template-columns:1fr auto;column-gap:16px}
  .cost>span{text-align:right;margin:0}
  .cost>p{grid-column:1/-1;margin-top:6px}
}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important}}
@media print{
  body,body.big{background:#fff;font-size:11.5pt}
  .menu,.next,.saved,.tools,.copy,.skip,.back,.flinks,.chev,.cont,.askrow,.after,.askbox,.chips,.toc{display:none!important}
  .top{border:0;padding:0 0 8pt}
  main,footer{max-width:none;padding-left:0;padding-right:0}
  .person,.next{box-shadow:none}
  .step,.option,.who,.cost,.phase,.person,.say,.warn,.tip,.pick,.runner{break-inside:avoid}
  .pick{box-shadow:none}
  h2{break-after:avoid}
  a{text-decoration:none}
  main a[href^="http"]::after{content:" (" attr(href) ")";font-size:.85em;word-break:break-all}
  table.score td{height:30pt}
}
"""

JS = r"""(function () {
  var d = document, page = d.body.getAttribute('data-page') || '';
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function set(k, v) { try { if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) {} }

  // Old links to a slide number (…/#15) used to live at this address.
  if (page === 'home' && /^#\d+$/.test(location.hash)) { location.replace('slides/' + location.hash); return; }

  // The menu closes when you tap outside it or press Escape.
  var menu = d.querySelector('.menu');
  if (menu) {
    d.addEventListener('click', function (e) { if (menu.open && !menu.contains(e.target)) menu.open = false; });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && menu.open) { menu.open = false; menu.querySelector('summary').focus(); } });
  }

  // Step pages: remember ticks on this device, show the next step.
  var steps = [].slice.call(d.querySelectorAll('details.step'));
  if (steps.length) {
    set('hub:me', page);
    var next = d.getElementById('next'), link = d.getElementById('nextlink'), bar = d.getElementById('bar'), np = d.getElementById('np');
    var key = function (s) { return 'hub:' + page + ':' + s.getAttribute('data-step'); };
    var firstOpen = function () { return steps.filter(function (s) { return !s.classList.contains('done'); })[0] || null; };
    var refresh = function (openNext) {
      var done = 0;
      steps.forEach(function (s) {
        var on = get(key(s)) === '1';
        s.classList.toggle('done', on);
        s.querySelector('.tick input').checked = on;
        if (on) done++;
      });
      var f = firstOpen();
      next.hidden = false;
      bar.style.width = (100 * done / steps.length) + '%';
      np.textContent = done + ' of ' + steps.length + ' done';
      if (f) {
        link.textContent = f.querySelector('.num').textContent + '. ' + f.querySelector('summary b').textContent;
        link.setAttribute('href', '#' + f.id);
        if (openNext) steps.forEach(function (s) { s.open = (s === f); });
      } else {
        link.textContent = 'All done. I am very proud. Go enjoy the house.';
        link.removeAttribute('href');
      }
    };
    steps.forEach(function (s) {
      s.querySelector('.tick input').addEventListener('change', function (e) {
        set(key(s), e.target.checked ? '1' : null);
        refresh(e.target.checked);
        var f = firstOpen();
        if (e.target.checked && f) f.scrollIntoView({ block: 'start' });
      });
    });
    link.addEventListener('click', function () {
      var s = d.getElementById((link.getAttribute('href') || '').slice(1));
      if (s) s.open = true;
    });
    refresh(true);
    var target = location.hash && d.getElementById(location.hash.slice(1));
    if (target && target.tagName === 'DETAILS') { target.open = true; target.scrollIntoView({ block: 'start' }); }

    var all = d.getElementById('openall');
    if (all) all.addEventListener('click', function () {
      var open = all.getAttribute('data-open') !== '1';
      steps.forEach(function (s) { s.open = open; });
      all.setAttribute('data-open', open ? '1' : '0');
      all.textContent = open ? 'Close all steps' : 'Open all steps';
    });
    var pb = d.getElementById('printbtn');
    if (pb) pb.addEventListener('click', function () { window.print(); });
    window.addEventListener('beforeprint', function () { steps.forEach(function (s) { s.setAttribute('data-was', s.open ? '1' : '0'); s.open = true; }); });
    window.addEventListener('afterprint', function () { steps.forEach(function (s) { s.open = s.getAttribute('data-was') === '1'; }); });
  }

  // Home: a shortcut back to the page you used last.
  if (page === 'home') {
    var me = get('hub:me'), card = me && d.querySelector('.person[href="' + me + '.html"]');
    var people = d.querySelector('.people');
    if (card && people) {
      var a = d.createElement('a');
      a.className = 'cont';
      a.href = me + '.html';
      a.textContent = 'Pick up where you left off: ' + card.querySelector('b').textContent + ' →';
      people.parentNode.insertBefore(a, people);
    }
  }

  function copyText(text, b) {
    var ok = function () { var t = b.textContent; b.textContent = 'Copied'; setTimeout(function () { b.textContent = t; }, 1600); };
    var old = function () {
      var ta = d.createElement('textarea'); ta.value = text; ta.setAttribute('readonly', '');
      ta.style.position = 'fixed'; ta.style.opacity = '0'; d.body.appendChild(ta); ta.select();
      try { d.execCommand('copy'); ok(); } catch (e) {}
      d.body.removeChild(ta);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(ok, old); else old();
  }
  function squash(t) { return (t || '').replace(/\s+/g, ' ').trim(); }

  // "Copy the words" buttons.
  [].forEach.call(d.querySelectorAll('.copy'), function (b) {
    b.addEventListener('click', function () { copyText(squash(b.parentNode.querySelector('.sayt').textContent), b); });
  });

  // Ask AI. One tap opens a free chatbot in a new tab with the question, a few rules and the family plan
  // already typed in. The first entry is the main button; the others are offered if it does not start.
  // "max" is how many characters of prompt each one takes reliably through a link.
  // "tap" is the one button a backup makes the reader press before it answers.
  // Checked by hand in a desktop browser on 26 December 2026: ChatGPT sent and answered by itself, signed out.
  var AI = [
    { name: 'ChatGPT', pre: 'https://chatgpt.com/?q=', post: '', max: 1900 },
    { name: 'Duck.ai', pre: 'https://duckduckgo.com/?q=', post: '&ia=chat&bang=true', max: 1900, tap: 'Ask' },
    { name: 'Google', pre: 'https://www.google.com/search?udm=50&q=', post: '', max: 1200, tap: 'Yes, continue' }
  ];
  var RULES = 'Answer like a patient friend who knows real estate. Use plain words and short numbered steps, and explain any jargon. Give the answer first and do not ask me questions back. If it is a legal, tax or loan decision, say which professional should confirm it.';
  var PLAN = 'My family is pooling money to buy one house near Cleveland, Ohio, for about $500,000. My grandparents sell their house and that money is the down payment, more than half the price. My mom and her two adult children take the loan for the rest and split about $3,000 a month. Two of us rent and must not give lease notice until the new house is under contract. The grandparents see an elder-law attorney before any money moves. One real-estate agent handles both the sale and the purchase.';
  var ROLE = {
    grandparents: 'I am one of the grandparents. We are selling our house.',
    mom: 'I am the mom. I rent an apartment now and I will be on the loan.',
    brother: 'I am the brother, one of the two adult children. I rent an apartment now and I will be on the loan.',
    sister: 'I am the sister, one of the two adult children. I live with my mom now and I will be on the loan.'
  };
  var STEP_Q = 'Explain this step to me in plain words, tell me exactly what to do first, and tell me what people usually get wrong.';
  // The question goes first, so that if a link is ever cut short it is the background that is lost.
  function buildPrompt(max, q, role, stepTitle, stepBody) {
    var head = 'My question: ' + q + '\n\nHow to answer: ' + RULES;
    var me = ROLE[role] ? '\n\nAbout me: ' + ROLE[role] : '';
    var st = stepTitle ? '\n\nI am on this step of our family checklist: "' + stepTitle + '".' : '';
    var bg = '\n\nBackground: ' + PLAN;
    if (head.length + me.length + st.length + bg.length > max) bg = '';
    var room = max - head.length - me.length - st.length - bg.length - 24;
    if (st && stepBody && room > 150) {
      st += ' The checklist says: ' + (stepBody.length > room ? stepBody.slice(0, room).replace(/\s+\S*$/, '') + '…' : stepBody);
    }
    return (head + me + st + bg).slice(0, max);
  }
  function aiLink(i, q, role, title, body) { return AI[i].pre + encodeURIComponent(buildPrompt(AI[i].max, q, role, title, body)) + AI[i].post; }
  // What the reader sees on this page after the chatbot opens in its own tab.
  function afterAsk(host, q, role, title, body) {
    var box = host.nextElementSibling;
    if (!box || !box.classList.contains('after')) { box = d.createElement('div'); box.className = 'after'; host.parentNode.insertBefore(box, host.nextSibling); }
    box.hidden = false; box.textContent = ''; box.setAttribute('role', 'status');
    var p = d.createElement('p'), b = d.createElement('b');
    b.textContent = AI[0].name + ' opened in a new tab';
    p.appendChild(b); p.appendChild(d.createTextNode(' and should start answering by itself. If your question is sitting there unsent, tap the send arrow.'));
    box.appendChild(p);
    var hints = [];
    for (var j = 1; j < AI.length; j++) hints.push('On ' + AI[j].name + ', tap \u201c' + AI[j].tap + '\u201d.');
    var p2 = d.createElement('p'); p2.textContent = 'Nothing there? Try another one. ' + hints.join(' ') + ' Or copy your question and paste it into any chatbot.'; box.appendChild(p2);
    var row = d.createElement('p');
    for (var i = 1; i < AI.length; i++) {
      var a = d.createElement('a'); a.className = 'alt'; a.target = '_blank'; a.rel = 'noopener noreferrer';
      a.href = aiLink(i, q, role, title, body); a.textContent = 'Try ' + AI[i].name; row.appendChild(a);
    }
    var c = d.createElement('button'); c.type = 'button'; c.className = 'copy'; c.textContent = 'Copy my question';
    c.addEventListener('click', function () { copyText(buildPrompt(1900, q, role, title, body), c); });
    row.appendChild(c); box.appendChild(row);
  }
  // Buttons on the step pages: the step itself is the context.
  [].forEach.call(d.querySelectorAll('.askstep'), function (a) {
    a.addEventListener('click', function () {
      var s = a.closest('details.step'); if (!s) return;
      var title = squash(s.querySelector('summary b').textContent);
      var c = s.querySelector('.sb').cloneNode(true);
      [].forEach.call(c.querySelectorAll('.tick,.askrow,.copy,.after'), function (x) { x.parentNode.removeChild(x); });
      [].forEach.call(c.querySelectorAll('.sayh'), function (x) { x.textContent += ': '; });
      var body = squash(c.textContent);
      a.href = aiLink(0, STEP_Q, page, title, body);
      afterAsk(a.parentNode, STEP_Q, page, title, body);
    });
  });
  // The Ask AI page: a box to type in, and ready-made questions.
  var form = d.getElementById('askform');
  if (form) {
    var box = d.getElementById('askq'), go = d.getElementById('askgo'), note = d.getElementById('asknote');
    var saidNote = 'Opens ' + AI[0].name + ' in a new tab. Free, no account needed.';
    note.textContent = saidNote;
    var who = get('hub:askme') || get('hub:me');
    [].forEach.call(form.querySelectorAll('input[name=me]'), function (r) {
      if (r.value === who) r.checked = true;
      r.addEventListener('change', function () { set('hub:askme', r.value); });
    });
    var role = function () { var r = form.querySelector('input[name=me]:checked'); return r ? r.value : ''; };
    var ask = function (a, q, e) {
      if (!q) { e.preventDefault(); note.textContent = 'Type your question first, or tap one of the questions below.'; box.focus(); return; }
      note.textContent = saidNote;
      a.href = aiLink(0, q, role(), '', '');
      afterAsk(form, q, role(), '', '');
    };
    go.addEventListener('click', function (e) { ask(go, squash(box.value).slice(0, 700), e); });
    box.addEventListener('keydown', function (e) { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); go.click(); } });
    form.addEventListener('submit', function (e) { e.preventDefault(); });
    [].forEach.call(d.querySelectorAll('#chips a'), function (a) {
      a.addEventListener('click', function (e) { box.value = squash(a.textContent); ask(a, squash(a.textContent), e); });
    });
  }

  // Keeps a copy of the pages on this device so they open without a signal.
  if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost')) {
    navigator.serviceWorker.register('sw.js').catch(function () {});
  }
})();
"""

SW = r"""// Keeps a copy of the pages on the phone so they still open without a signal.
const C = 'house-v4';
const FIRST = %s;
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(C).then(c => c.addAll(FIRST))); });
self.addEventListener('activate', e => e.waitUntil(
  caches.keys().then(ks => Promise.all(ks.filter(k => k !== C).map(k => caches.delete(k)))).then(() => self.clients.claim())
));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(
    fetch(e.request).then(r => { if (r.ok) { const copy = r.clone(); caches.open(C).then(c => c.put(e.request, copy)); } return r; })
      .catch(() => caches.match(e.request, { ignoreSearch: true })
        .then(m => m || (e.request.mode === 'navigate' ? caches.match('./') : Response.error())))
  );
});
"""


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    return path


def main():
    made = []
    assert 'id="calcbox"' in SHARED['agreement'][1], 'the calculator is missing from the agreement page'
    for name, (title, body) in SHARED.items():
        made.append(write(name + '.html', layout(name, title, body, scripts=EXTRA_JS.get(name, ()))))
    for name, p in PEOPLE.items():
        body = person_page(p['heading'], p['lede'], p['steps'], p['rules'])
        made.append(write(name + '.html', layout(name, p['heading'], body, p['cls'])))
    write('assets/hub.css', CSS.lstrip() + calc.CALC_CSS.lstrip())
    write('assets/hub.js', JS)
    write('assets/calc.js', calc.CALC_JS)
    shutil.copyfile(os.path.join(HERE, '..', 'deck', 'font', 'anton.woff2'), os.path.join(ROOT, 'assets', 'anton.woff2'))
    first = ['./'] + [n + '.html' for n, _ in MENU if n != 'index'] + ['assets/hub.css', 'assets/hub.js', 'assets/calc.js', 'assets/anton.woff2']
    write('sw.js', SW % ('[' + ', '.join(repr(x) for x in first) + ']'))
    for p in made:
        print(os.path.relpath(p, ROOT), os.path.getsize(p))
    for name, p in PEOPLE.items():
        print(name, len(p['steps']), 'steps')


if __name__ == '__main__':
    main()
