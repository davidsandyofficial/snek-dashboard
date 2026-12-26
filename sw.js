// Caches only the app shell so the dashboard opens offline/instantly.
// Network-first for every shell file, so a fresh deploy always wins when online.
// Market/API data and snapshot.json are never served from this cache.
const CACHE = "snek-shell-v22";
const SHELL = ["./", "index.html", "assets/style.css", "assets/app.js", "assets/indicators.js", "assets/fx.js", "assets/live.js", "assets/history.js", "assets/wallets.js", "assets/phist.js", "assets/settings.js", "assets/share.js", "assets/layout.js", "assets/extras.js", "assets/vendor/Sortable.min.js", "assets/snapshot.js", "assets/labels.json",
  "assets/vendor/lightweight-charts.standalone.production.js", "assets/vendor/d3-hierarchy.min.js",
  "assets/icons/icon-192.png", "assets/icons/icon-512.png", "assets/icons/apple-touch-icon.png",
  "assets/brand/snek-logomark.svg", "assets/brand/favicon-64.png", "assets/brand/snek-face-happy.webp", "assets/brand/snek-face-sad.webp", "assets/brand/snek-face-love.webp", "assets/brand/snek-face-sleepy.webp", "assets/brand/snek-face-tongue.webp", "assets/brand/snek-face-grin.webp", "assets/brand/snek-face-smirk.webp", "assets/brand/snek-face-shock.webp", "assets/brand/snek-mascot-front.webp", "assets/brand/bg-space.webp", "assets/brand/bg-pipe.webp", "assets/brand/favicon-16.png", "assets/brand/favicon-32.png",
  "s/chart.html", "s/holders.html", "s/wallets.html", "favicon.ico", "manifest.webmanifest"];
const SHELL_SET = new Set(SHELL.map((u) => new URL(u, self.location.href).pathname));
self.addEventListener("install", (e) => { self.skipWaiting(); e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL.map((u) => new Request(u, { cache: "reload" })))).catch(() => {})); });
self.addEventListener("message", (e) => { if (e.data === "skipWaiting") self.skipWaiting(); });
self.addEventListener("activate", (e) => { e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || u.origin !== location.origin || !SHELL_SET.has(u.pathname)) return;
  e.respondWith(fetch(e.request, { cache: "no-cache" }).then((r) => {
    if (r.ok) { const copy = r.clone(); caches.open(CACHE).then((c) => c.put(e.request, copy)); }
    return r;
  }).catch(() => caches.match(e.request, { ignoreSearch: true })));
});
