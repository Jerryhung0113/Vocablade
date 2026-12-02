// Offline support. The page is fetched fresh when online; pictures and other files are served from cache first and refreshed in the background.
// beta/ (test) and game/ (live) share one site, so each keeps its own cache and only clears its own old ones.
const PREFIX = self.location.pathname.indexOf("/beta/") >= 0 ? "vocablade-beta-" : "vocablade-";
const CACHE = PREFIX + "v3";
const FILES = ["./", "index.html", "manifest.webmanifest", "icon-192.png", "icon-512.png"];
self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE && k.indexOf(PREFIX) === 0 && (PREFIX === "vocablade-beta-" || k.indexOf("vocablade-beta-") !== 0)).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  // Only this site's own files are cached. Save data and logins (Supabase, Google) always go straight to the network.
  if (new URL(e.request.url).origin !== self.location.origin) return;
  // version.txt tells an open game that a new version is out, so it is never served from the cache.
  if (new URL(e.request.url).pathname.endsWith("/version.txt")) return;
  // The game page itself: always try the network first so players get new versions right away; fall back to the saved copy when offline.
  if (e.request.mode === "navigate" || e.request.url.endsWith(".html")) {
    e.respondWith(
      fetch(e.request).then(res => {
        if (res && res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); }
        return res;
      }).catch(() => caches.match(e.request))
    );
    return;
  }
  e.respondWith(
    caches.open(CACHE).then(cache =>
      cache.match(e.request).then(hit => {
        const net = fetch(e.request).then(res => {
          if (res && res.ok) cache.put(e.request, res.clone());
          return res;
        }).catch(() => hit);
        return hit || net;
      })
    )
  );
});
