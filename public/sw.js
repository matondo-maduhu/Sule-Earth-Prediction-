const V = "ep-v23", SHELL = ["/", "/i18n.js", "/icon.svg", "/icon-192.png", "/icon-512.png", "/manifest.json"];
self.addEventListener("install", e => e.waitUntil(caches.open(V).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())));
self.addEventListener("activate", e => e.waitUntil(
  caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener("fetch", e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== "GET") return;
  if (u.origin === location.origin && u.pathname.startsWith("/api/")) return; // data haihifadhiwi kamwe
  if (r.mode === "navigate" && u.origin === location.origin && u.pathname !== "/") return; // kurasa za sheria (privacy/terms) zipite moja kwa moja
  if (r.mode === "navigate") { // network-first, offline inarudisha ukurasa uliohifadhiwa
    e.respondWith(fetch(r).then(res => { const c = res.clone(); caches.open(V).then(x => x.put("/", c)); return res; })
      .catch(() => caches.match("/")));
    return;
  }
  const font = /(^|\.)fonts\.(googleapis|gstatic)\.com$/.test(u.hostname);
  if (u.origin === location.origin || font) { // stale-while-revalidate
    e.respondWith(caches.match(r).then(hit => {
      const net = fetch(r).then(res => { if (res.ok || res.type === "opaque") { const c = res.clone(); caches.open(V).then(x => x.put(r, c)); } return res; }).catch(() => hit);
      return hit || net;
    }));
  }
});
self.addEventListener("push", e => {
  let d = {}; try { d = e.data.json(); } catch (_) {}
  e.waitUntil(self.registration.showNotification(d.title || "Earth Prediction", {
    body: d.body || "", icon: "/icon-192.png", badge: "/icon-192.png", data: { url: d.url || "#/" }
  }));
});
self.addEventListener("notificationclick", e => {
  e.notification.close();
  const url = new URL((e.notification.data && e.notification.data.url) || "#/", self.location.origin + "/").href;
  e.waitUntil(self.clients.matchAll({ type: "window", includeUncontrolled: true }).then(cs => {
    for (const c of cs) if ("focus" in c) { c.navigate(url); return c.focus(); }
    return self.clients.openWindow(url);
  }));
});
