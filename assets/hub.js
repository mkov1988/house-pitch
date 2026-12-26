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
        link.textContent = 'All done. Go enjoy the house.';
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

  // "Copy the words" buttons.
  [].forEach.call(d.querySelectorAll('.copy'), function (b) {
    b.addEventListener('click', function () {
      var text = b.parentNode.querySelector('.sayt').textContent.replace(/\s+/g, ' ').trim();
      var ok = function () { var t = b.textContent; b.textContent = 'Copied'; setTimeout(function () { b.textContent = t; }, 1600); };
      var old = function () {
        var ta = d.createElement('textarea'); ta.value = text; ta.setAttribute('readonly', '');
        ta.style.position = 'fixed'; ta.style.opacity = '0'; d.body.appendChild(ta); ta.select();
        try { d.execCommand('copy'); ok(); } catch (e) {}
        d.body.removeChild(ta);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(ok, old); else old();
    });
  });

  // Keeps a copy of the pages on this device so they open without a signal.
  if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost')) {
    navigator.serviceWorker.register('sw.js').catch(function () {});
  }
})();
