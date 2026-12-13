// Service worker (feature 003, research R3): the app is NEVER cached, so every start loads the
// newest version. Only the no-connection page and the two files it needs are kept on the phone.
// Bump CACHE_NAME when offline.html, theme.css or the icon change.
const CACHE_NAME = "fidgy-offline-v1";
const OFFLINE_FILES = ["/offline.html", "/theme.css", "/img/icons/icon-192.png"];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => cache.addAll(OFFLINE_FILES))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((names) => Promise.all(names.filter((n) => n !== CACHE_NAME).map((n) => caches.delete(n))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const request = event.request;
  if (request.method !== "GET") return;

  if (request.mode === "navigate") {
    // Network first; without a connection show the friendly offline page (FR-009).
    event.respondWith(fetch(request).catch(() => caches.match("/offline.html")));
    return;
  }

  const path = new URL(request.url).pathname;
  if (OFFLINE_FILES.includes(path)) {
    // The offline page's own files: network first, cached copy only without a connection.
    event.respondWith(fetch(request).catch(() => caches.match(path)));
  }
  // Everything else (app code, images, /api/*) goes to the network untouched.
});
