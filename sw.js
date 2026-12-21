// Офлайн-кэш: страницы и скрипты — сначала сеть, картинки, модели и шрифты — сначала кэш.
const C='aviaclass-v1';
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(['./','index.html','vendor/golos.css'])).catch(()=>{}))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);if(u.origin!==location.origin)return;
 const heavy=/\.(webp|jpe?g|png|svg|glb|woff2?|pdf)$/i.test(u.pathname);
 if(heavy){e.respondWith(caches.open(C).then(c=>c.match(r).then(m=>m||fetch(r).then(x=>{if(x.ok&&x.status===200)c.put(r,x.clone());return x}))));return}
 e.respondWith(fetch(r).then(x=>{if(x.ok&&x.status===200){const y=x.clone();caches.open(C).then(c=>c.put(r,y))}return x}).catch(()=>caches.match(r).then(m=>m||(r.mode==='navigate'?caches.match('index.html'):Response.error()))))});
