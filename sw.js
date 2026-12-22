// Офлайн-кэш: страницы и скрипты — сначала сеть, картинки, модели и шрифты — сначала кэш.
const C='aviaclass-v6';
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(['./','index.html','vendor/golos.css'])).catch(()=>{}))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);if(u.origin!==location.origin)return;
 const heavy=/\.(webp|jpe?g|png|svg|glb|woff2?|pdf)$/i.test(u.pathname);
 // картинки, модели и шрифты отдаём из кэша сразу, а свежую версию проверяем в фоне (без изменений сервер отвечает 304)
 if(heavy&&!r.headers.has('range')){const net=o=>fetch(r,o).then(x=>x.ok&&x.status===200?caches.open(C).then(c=>c.put(r,x.clone())).catch(()=>{}).then(()=>x):x);
  const hit=caches.open(C).then(c=>c.match(r));
  e.respondWith(hit.then(m=>m||net()));
  e.waitUntil(hit.then(m=>m&&net({cache:'no-cache'})).catch(()=>{}));return}
 // страницы, скрипты и данные всегда сверяем с сервером, чтобы не смешивались разные версии
 e.respondWith(fetch(r,r.mode==='navigate'?undefined:{cache:'no-cache'}).then(x=>{if(x.ok&&x.status===200){const y=x.clone();caches.open(C).then(c=>c.put(r,y))}return x}).catch(()=>caches.match(r).then(m=>m||(r.mode==='navigate'?caches.match('index.html'):Response.error()))))});
