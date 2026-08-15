const CACHE_NAME = 'taxi-price-ml-v1';
const APP_SHELL = [
    './index.html',
    './style.css',
    './app.js',
    './manifest.json'
];

// Install: cache app shell (bagian statis UI) supaya app bisa dibuka
// meski offline. TIDAK meng-cache endpoint /estimate atau /predict -
// prediksi harga tetap butuh koneksi ke backend FastAPI yang live.
self.addEventListener('install', (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME).then(cache => cache.addAll(APP_SHELL))
    );
    self.skipWaiting();
});

self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys().then(keys =>
            Promise.all(keys.filter(k => k !== CACHE_NAME).map(k => caches.delete(k)))
        )
    );
    self.clients.claim();
});

// Fetch: app shell dari cache dulu (offline-friendly), tapi request ke
// backend API (localhost:8000) selalu diteruskan ke network, tidak di-cache.
self.addEventListener('fetch', (event) => {
    const url = new URL(event.request.url);

    if (url.pathname.startsWith('/estimate') || url.pathname.startsWith('/predict')) {
        return; // biarkan lewat ke network langsung, tidak diintersep
    }

    event.respondWith(
        caches.match(event.request).then(cached => cached || fetch(event.request))
    );
});