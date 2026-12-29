// Офлайн-кэш: страницы и скрипты — сначала сеть, картинки, модели и шрифты — сначала кэш.
const C='aviaclass-v11';
// Без сети вложенный адрес QR (a/…, p/…) нельзя отдать как index.html: относительные пути сломаются. Переводим на главную с нужным разделом.
const QRT={'3d':'-3d',draw:'-chertezhi',foto:'-foto'};
function offNav(u){const base=self.registration.scope,rel=new URL(u).href.slice(base.length).replace(/[?#].*$/,'');let m=rel.match(/^a\/([a-z0-9-]+)\/(?:(3d|draw|foto)\/)?(?:index\.html)?$/),h='';
 if(m)h=m[1]+(m[2]?QRT[m[2]]:'');else if(m=rel.match(/^p\/(\d+)\/(?:index\.html)?$/))h='uzly-'+m[1];
 if(h||rel)return Response.redirect(base+(h?'#'+h:''),302);return caches.match('index.html')}
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(['./','index.html','vendor/golos.css'])).catch(()=>{}))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('aviaclass-')&&x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);if(u.origin!==location.origin)return;
 const heavy=/\.(webp|jpe?g|png|svg|glb|woff2?|pdf)$/i.test(u.pathname);
 // картинки, модели и шрифты отдаём из кэша сразу, а свежую версию проверяем в фоне (без изменений сервер отвечает 304)
 if(heavy&&!r.headers.has('range')){const net=o=>fetch(r,o).then(x=>x.ok&&x.status===200?caches.open(C).then(c=>c.put(r,x.clone())).catch(()=>{}).then(()=>x):x);
  const hit=caches.open(C).then(c=>c.match(r));
  e.respondWith(hit.then(m=>m||net()));
  e.waitUntil(hit.then(m=>m&&net({cache:'no-cache'})).catch(()=>{}));return}
 // страницы, скрипты и данные всегда сверяем с сервером, чтобы не смешивались разные версии
 e.respondWith(fetch(r,r.mode==='navigate'?undefined:{cache:'no-cache'}).then(x=>{if(x.ok&&x.status===200){const y=x.clone();caches.open(C).then(c=>c.put(r,y))}return x}).catch(()=>caches.match(r).then(m=>m||(r.mode==='navigate'?offNav(r.url):Response.error()))))});
