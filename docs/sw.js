// Scope and version keep this cache separate from other trips on the same host.
const SCOPE = self.registration.scope;
const PREFIX = `travel-itinerary:${SCOPE}:`;
const CACHE = PREFIX + 'seoul-2027-weather-climate-v4';
const HOME = new URL('./itinerar.html', SCOPE).href;
const ASSETS = ["./index.html", "./itinerar.html", "./pruvodce.html", "./manifest.webmanifest", "./icon-180.png?v=seoul-home-v2", "./icon-192.png?v=7b8e03974e55", "./icon-512.png?v=7b8e03974e55", "./fonts/DSEG7Classic-Bold.woff2", "./fonts/electrolize.woff2", "./fonts/inter-latin-ext.woff2", "./fonts/inter.woff2", "./fonts/orbitron.woff2", "./fonts/oxanium-latin-ext.woff2", "./fonts/oxanium.woff2"].map(path => new URL(path, SCOPE).href);

self.addEventListener('install', event => {
    event.waitUntil((async () => {
        const cache = await caches.open(CACHE);
        // Cache separately, but only activate if the complete offline guide is ready.
        try {
            for (const url of ASSETS) await cache.add(new Request(url, { cache: 'reload' }));
        } catch (error) {
            await caches.delete(CACHE);
            throw error;
        }
        await self.skipWaiting();
    })());
});

self.addEventListener('activate', event => {
    event.waitUntil((async () => {
        const old = (await caches.keys()).filter(key => key.startsWith(PREFIX) && key !== CACHE);
        await Promise.all(old.map(key => caches.delete(key)));
        await self.clients.claim();
    })());
});

self.addEventListener('fetch', event => {
    const request = event.request;
    if (request.method !== 'GET') return;
    const url = new URL(request.url);
    const path = url.origin + url.pathname;
    const page = request.mode === 'navigate' && (path === SCOPE || ASSETS.includes(path));
    if (!page && !ASSETS.includes(url.href)) return;
    const fallback = path === SCOPE ? HOME : path;
    event.respondWith((async () => {
        const cache = await caches.open(CACHE);
        if (!page) return (await cache.match(request)) || fetch(request);
        try {
            // Don't overwrite the offline snapshot with files from a different build.
            const response = await fetch(request, { cache: 'no-cache' });
            if (response.ok || response.status < 500) return response;
            return (await cache.match(fallback)) || response;
        } catch (error) {
            return (await cache.match(fallback)) || Response.error();
        }
    })());
});
