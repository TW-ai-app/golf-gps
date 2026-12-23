/* Offline support: keeps the page and course data on the phone so it works with no signal on the course.
   Bump VERSION whenever any file changes, so phones pick up the new copy. */
const VERSION = 'golf-gps-v16';
const FILES = ['./', 'index.html', 'courses.js', 'trees.js', 'elev.js', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' })))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

/* network first (so updates arrive when there is signal), falling back to the saved copy.
   cache: 'no-cache' makes the browser check GitHub every time instead of reusing its own copy (GitHub lets browsers keep files for 10 minutes) */
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(
    fetch(e.request.url, { cache: 'no-cache' })
      .then(r => { const copy = r.clone(); caches.open(VERSION).then(c => c.put(e.request, copy)); return r; })
      .catch(() => caches.match(e.request).then(r => r || caches.match('index.html')))
  );
});
