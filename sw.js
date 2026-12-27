// Keeps a copy of the pages on the phone so they still open without a signal.
const C = 'house-v5';
const FIRST = ['./', 'grandparents.html', 'mom.html', 'brother.html', 'sister.html', 'guide.html', 'timeline.html', 'agent.html', 'agreement.html', 'money.html', 'who.html', 'ask.html', 'words.html', 'assets/hub.css', 'assets/hub.js', 'assets/calc.js', 'assets/anton.woff2'];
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
