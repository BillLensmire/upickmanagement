/**
 * U-Pick Manager Service Worker
 * Handles offline caching, background sync, and push notifications
 */

const CACHE_VERSION = 'v1';
const STATIC_CACHE = `upick-static-${CACHE_VERSION}`;
const DYNAMIC_CACHE = `upick-dynamic-${CACHE_VERSION}`;
const OFFLINE_URL = '/offline/';

// Static assets to pre-cache on install
const STATIC_ASSETS = [
    '/offline/',
    '/static/css/style.css',
    '/static/img/icons/icon-192x192.png',
    '/static/img/icons/icon-512x512.png',
    '/static/manifest.json',
];

// CDN assets to pre-cache
const CDN_ASSETS = [
    'https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css',
    'https://cdn.jsdelivr.net/npm/bootstrap-icons@1.10.0/font/bootstrap-icons.css',
];

// URL patterns that should use network-first strategy
const NETWORK_FIRST_PATTERNS = [
    /^\/home\//,
    /^\/schedule\//,
    /^\/reminders\//,
    /^\/weather\//,
    /^\/plants\//,
    /^\/produce\//,
    /^\/planning\//,
    /^\/log\//,
    /^\/foliars\//,
    /^\/soiltests\//,
    /^\/seedmgr\//,
    /^\/growroom\//,
    /^\/chemistry\//,
    /^\/perennialplants\//,
    /^\/calculators\//,
    /^\/research\//,
    /^\/sops\//,
    /^\/cpoi\//,
    /^\/accounts\//,
];

// URL patterns to never cache (auth, admin, API writes)
const NEVER_CACHE_PATTERNS = [
    /^\/auth\//,
    /^\/admin\//,
    /^\/pwa\//,
    /\/api\//,
];

// ─── Install ─────────────────────────────────────────────────────────────────
self.addEventListener('install', (event) => {
    event.waitUntil(
        Promise.all([
            caches.open(STATIC_CACHE).then((cache) => {
                return cache.addAll(STATIC_ASSETS);
            }),
            caches.open(STATIC_CACHE).then((cache) => {
                return Promise.allSettled(
                    CDN_ASSETS.map(url => cache.add(url).catch(() => {}))
                );
            }),
        ]).then(() => self.skipWaiting())
    );
});

// ─── Activate ────────────────────────────────────────────────────────────────
self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys().then((cacheNames) => {
            return Promise.all(
                cacheNames
                    .filter((name) => name.startsWith('upick-') && name !== STATIC_CACHE && name !== DYNAMIC_CACHE)
                    .map((name) => caches.delete(name))
            );
        }).then(() => self.clients.claim())
    );
});

// ─── Fetch ───────────────────────────────────────────────────────────────────
self.addEventListener('fetch', (event) => {
    const { request } = event;
    const url = new URL(request.url);

    // Skip non-GET requests
    if (request.method !== 'GET') return;

    // Skip chrome-extension and non-http requests
    if (!url.protocol.startsWith('http')) return;

    // Skip never-cache patterns
    if (NEVER_CACHE_PATTERNS.some(p => p.test(url.pathname))) return;

    // Static assets — cache first
    if (url.pathname.startsWith('/static/') || url.hostname !== self.location.hostname) {
        event.respondWith(cacheFirst(request));
        return;
    }

    // App pages — network first with offline fallback
    if (NETWORK_FIRST_PATTERNS.some(p => p.test(url.pathname))) {
        event.respondWith(networkFirst(request));
        return;
    }

    // Default — network first
    event.respondWith(networkFirst(request));
});

async function cacheFirst(request) {
    const cached = await caches.match(request);
    if (cached) return cached;
    try {
        const response = await fetch(request);
        if (response.ok) {
            const cache = await caches.open(STATIC_CACHE);
            cache.put(request, response.clone());
        }
        return response;
    } catch {
        return new Response('Resource unavailable offline', { status: 503 });
    }
}

async function networkFirst(request) {
    try {
        const response = await fetch(request);
        if (response.ok) {
            const cache = await caches.open(DYNAMIC_CACHE);
            cache.put(request, response.clone());
        }
        return response;
    } catch {
        const cached = await caches.match(request);
        if (cached) return cached;
        // Return offline page for navigation requests
        if (request.mode === 'navigate') {
            const offlinePage = await caches.match(OFFLINE_URL);
            if (offlinePage) return offlinePage;
        }
        return new Response('You are offline', { status: 503, headers: { 'Content-Type': 'text/plain' } });
    }
}

// ─── Push Notifications ──────────────────────────────────────────────────────
self.addEventListener('push', (event) => {
    let data = {
        title: 'U-Pick Manager',
        body: 'You have a new notification.',
        url: '/home/',
        icon: '/static/img/icons/icon-192x192.png',
        badge: '/static/img/icons/icon-96x96.png',
        tag: 'upick-notification',
    };

    if (event.data) {
        try {
            const payload = event.data.json();
            data = { ...data, ...payload };
        } catch (e) {
            data.body = event.data.text();
        }
    }

    const options = {
        body: data.body,
        icon: data.icon,
        badge: data.badge,
        tag: data.tag || 'upick-notification',
        data: { url: data.url },
        requireInteraction: data.requireInteraction || false,
        actions: data.actions || [],
        vibrate: [200, 100, 200],
    };

    event.waitUntil(
        self.registration.showNotification(data.title, options)
    );
});

// ─── Notification Click ──────────────────────────────────────────────────────
self.addEventListener('notificationclick', (event) => {
    event.notification.close();

    const targetUrl = (event.notification.data && event.notification.data.url) || '/home/';

    event.waitUntil(
        clients.matchAll({ type: 'window', includeUncontrolled: true }).then((clientList) => {
            // Try to focus existing window at target URL
            for (const client of clientList) {
                if (client.url === targetUrl && 'focus' in client) {
                    return client.focus();
                }
            }
            // Try to focus any existing window and navigate
            for (const client of clientList) {
                if ('focus' in client) {
                    return client.focus().then(() => client.navigate(targetUrl));
                }
            }
            // Open a new window
            if (clients.openWindow) {
                return clients.openWindow(targetUrl);
            }
        })
    );
});

// ─── Push Subscription Change ─────────────────────────────────────────────────
self.addEventListener('pushsubscriptionchange', (event) => {
    event.waitUntil(
        self.registration.pushManager.subscribe({
            userVisibleOnly: true,
            applicationServerKey: event.oldSubscription ? event.oldSubscription.options.applicationServerKey : null,
        }).then((subscription) => {
            return fetch('/pwa/push/subscribe/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    endpoint: subscription.endpoint,
                    p256dh: btoa(String.fromCharCode(...new Uint8Array(subscription.getKey('p256dh')))),
                    auth: btoa(String.fromCharCode(...new Uint8Array(subscription.getKey('auth')))),
                }),
            });
        })
    );
});

// ─── Background Sync ─────────────────────────────────────────────────────────
self.addEventListener('sync', (event) => {
    if (event.tag === 'upick-sync') {
        event.waitUntil(doBackgroundSync());
    }
});

async function doBackgroundSync() {
    // Placeholder for future background sync logic
    console.log('[SW] Background sync triggered');
}
