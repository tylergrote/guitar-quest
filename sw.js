// Offline support: serve the app from the cache and refresh it in the background.
// Change VERSION on each release so old files are cleared. Only this game's caches (gq-) are touched:
// Piano Quest lives on the same website and keeps its own (pq-).
const VERSION = 'gq-2026-12-17a';
const ART = []; // painted art goes here when it arrives, e.g. 'art/map-bg.webp'
const SHELL = ['./', 'index.html', 'cloud.js', 'firebase-config.js', 'vendor/firebase.js', 'vendor/qrcode.js', 'manifest.webmanifest',
  'icons/icon-192.png', 'icons/icon-512.png', 'icons/apple-touch-icon.png', ...ART];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('gq-') && k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const u = new URL(e.request.url);
  const mine = u.origin === location.origin;
  const fonts = u.hostname === 'fonts.googleapis.com' || u.hostname === 'fonts.gstatic.com';
  if (!mine && !fonts) return;            // the database talks to Firebase directly
  e.respondWith(caches.open(VERSION).then(async c => {
    const hit = await c.match(e.request, { ignoreSearch: mine });
    const net = fetch(e.request).then(r => { if (r.ok) c.put(mine ? new Request(u.origin + u.pathname) : e.request, r.clone()); return r; }).catch(() => hit);
    return hit || net;
  }));
});
