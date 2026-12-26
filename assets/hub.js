(function () {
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
