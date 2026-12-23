// Проверка подбора практикума в каталоге: node tools/prakt/test-podbor.js [ширина] [ru|en] [адрес сайта]
// По умолчанию локальный сервер (python3 -m http.server 8799 из корня сайта). Снимки: /tmp/podbor-<ширина>-<язык>-*.png
const {chromium}=require('playwright');const w=+process.argv[2]||1280,lang=process.argv[3]||'ru',base=process.argv[4]||'http://localhost:8799/',en=lang==='en';
(async()=>{const b=await chromium.launch(),errs=[];const c=await b.newContext({viewport:{width:w,height:w<500?844:900},serviceWorkers:'block',permissions:['clipboard-read','clipboard-write'],deviceScaleFactor:1});
await c.addInitScript(l=>{try{localStorage.setItem('lang',l)}catch(e){}},lang);
const watch=p=>{p.on('pageerror',e=>errs.push(e.message));p.on('response',r=>{if(r.status()>=400&&r.url().startsWith(base))errs.push(r.status()+' '+r.url())})};
const p=await c.newPage();watch(p);let ok=0;const bad=[];const T=(x,m)=>{x?ok++:bad.push(m)};
const ready=async q=>{await q.waitForSelector('#uzres .ucard,.upnone',{timeout:20000});await q.waitForFunction(()=>/\d/.test(document.querySelector('[data-x=d] span').textContent));await q.waitForTimeout(250)};
const nums=q=>q.$$eval('#uzres .ucard',a=>a.map(x=>+x.hash.slice(6)).sort((x,y)=>x-y));
const cnt=async q=>+(await q.textContent('#uzn')).match(/\d+/)[0];
const chip=(k,q=p)=>q.click(`.upod [data-x="${k}"]`);const find=async t=>{await p.fill('#uzq',t);await p.waitForTimeout(60);return nums(p)};
const eq=(a,x,m)=>T(JSON.stringify(a)===JSON.stringify(x),m+' '+JSON.stringify(a));
await p.goto(base+'#uzly');await ready(p);
const F=await p.evaluate(()=>fetch('prakt/podbor.json').then(r=>r.json()));const flt=f=>Object.keys(F).map(Number).filter(n=>f(F[n]));
T((await nums(p)).length===62&&await cnt(p)===62,'62 at start');T(!await p.isVisible('.upact'),'no reset at start');
await p.screenshot({path:`/tmp/podbor-${w}-${lang}-0.png`});
// поиск
for(const q of ['№ 53','№53','No. 53','53','плакат 53','poster 53'])eq(await find(q),[53],q);eq(await find('84'),[84],'84');eq(await find('№ 73'),[73],'№ 73');
const TU=[10,24,25,58,60,77];for(const q of ['Ту-154','Ту154','ту 154','Tu-154','tu154','154','Tу-154'])eq(await find(q),TU,q);
for(const q of ['Ил-28','ил28','Il-28'])eq(await find(q),[18,23],q);eq(await find('P-63'),[28],'P-63 lat');eq(await find('Р-63'),[28],'Р-63 cyr');eq(await find('ту-4'),[37],'ту-4');eq(await find('Ту-134'),[38,72,78],'Ту-134');
T((await find('стойки')).includes(25),'стойки');T((await find('элероны')).includes(48),'элероны');T((await find('aileron')).includes(48),'aileron');eq(await find('предкрылок Ту-154'),[10],'two words');eq(await find('КТ-85'),[39],'КТ-85');
// пустое состояние
eq(await find('№ 99'),[],'№ 99');T(await p.isVisible('.upnone')&&await cnt(p)===0,'empty shown');await p.screenshot({path:`/tmp/podbor-${w}-${lang}-1.png`});await p.click('.upnone [data-uf=reset]');T((await nums(p)).length===62,'reset from empty');
eq(await find('<b>x"'),[],'markup');T(!await p.$('#uzres b'),'escaped');await find('');
// признаки
await chip('d');eq(await nums(p),flt(f=>f.d),'3d');const d=await nums(p);T([53,73,84].every(n=>d.includes(n))&&[18,21,23,38,55,57,61,70,78].every(n=>!d.includes(n))&&d.length===53,'3d set');
await chip('r');eq(await nums(p),flt(f=>f.d&&f.r.length),'3d+calc');await chip('k1');eq(await nums(p),flt(f=>f.d&&f.r.includes(1)),'3d+calc+1');await chip('k2');eq(await nums(p),flt(f=>f.d&&f.r.includes(1)&&f.r.includes(2)),'+2');await chip('k1');await chip('d');eq(await nums(p),flt(f=>f.r.includes(2)),'calc 2-4');
for(const n of [53,73,84])T(flt(f=>f.r.length).includes(n),'calc '+n);
// число у кнопки совпадает с тем, что будет после нажатия
for(const k of ['wing','gear','control']){const x=+await p.textContent(`.upod [data-x="${k}"] span`);await chip(k);T((await nums(p)).length===x,'count '+k)}
await p.click('.upact [data-uf=reset]');T((await nums(p)).length===62&&!/[?]/.test(p.url()),'reset 62 '+p.url());
T(await p.$$eval('.upod .chip.on',a=>a.length===1&&a[0].dataset.x==='all'),'chips off');
// несовместимое: предлагает, что убрать
await chip('d');await p.fill('#uzq','Ил-28');await p.waitForTimeout(400);T(await p.isVisible('.upnone'),'il-28 has no 3d');await p.click('.upnone [data-uf=f]');eq(await nums(p),[18,23],'drop 3d');await p.click('.upact [data-uf=reset]');
// возврат из карточки
await chip('d');await chip('r');for(const how of ['back','crumb','calc']){const a=p.locator(`#uzres a[href="#uzly-${how==='calc'?53:84}"]`);await a.scrollIntoViewIfNeeded();await p.waitForTimeout(150);const y=await p.evaluate(()=>scrollY),u=p.url();T(y>200,'scrolled '+y);await a.click();await p.waitForSelector('.prakt h2');T(!/[?](kurs|est)/.test(p.url()),'card url '+p.url());
 if(how==='crumb'){await p.click('.crumbs a[href="#uzly"]')}
 else{if(how==='calc'){await p.waitForTimeout(400);await p.click('.prcmd [data-pr=go]').catch(()=>{});await p.waitForTimeout(400)}await p.goBack()}
 await ready(p);const y2=await p.evaluate(()=>scrollY);T(Math.abs(y2-y)<4,`${how}: scroll ${y} ${y2}`);eq(await nums(p),flt(f=>f.d&&f.r.length),how+' kept');T(p.url()===u,how+' url')}
// ссылка в новой вкладке, без памяти этой вкладки
await chip('wing');await p.fill('#uzq','крыла');await p.waitForTimeout(400);const want=await nums(p);T(want.includes(73)&&want.length<20,'wing '+want);await p.click('[data-uf=copy]');await p.waitForTimeout(200);const url=await p.inputValue('#uzlink');T(await p.evaluate(()=>navigator.clipboard.readText())===url,'clipboard');T(/est=raschet,3d&tema=wing&q=/.test(url)&&en===/lang=en/.test(url),'url '+url);
await p.screenshot({path:`/tmp/podbor-${w}-${lang}-2.png`});
const [t]=await Promise.all([c.waitForEvent('page'),p.click('#uzopen')]);watch(t);await ready(t);eq(await nums(t),want,'new tab');T(await t.inputValue('#uzq')==='крыла','q kept');eq(await t.$$eval('.upod .on',a=>a.map(x=>x.dataset.x)),['wing','r','d'],'chips');await t.reload();await ready(t);eq(await nums(t),want,'reload');
if(en)T(await t.evaluate(()=>window.LANG)==='en','en tab');await t.close();
// прямые адреса
const q=await c.newPage();watch(q);await q.goto(base+'?kurs=7&est=x&tema=zz#uzly');await ready(q);T((await nums(q)).length===62,'junk params');
await q.goto(base+'p/53/');await q.waitForFunction(()=>location.hash==='#uzly-53');await q.waitForSelector('.prakt h2');T(await q.$$eval('.qrband',a=>a.length)<=1,'qr');await q.goto(base+'?est=3d#uzly-73');await q.waitForSelector('.prakt h2');T(/\/#uzly-73$/.test(q.url()),'strip '+q.url());
// вёрстка
await p.click('.upact [data-uf=reset]');await p.waitForTimeout(100);const lay=async m=>{const r=await p.evaluate(()=>({o:document.documentElement.scrollWidth-innerWidth,s:[...document.querySelectorAll('.upod button,.upod a,.upnone button')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.height<41.5}).length,ru:document.querySelector('.upod').innerText.match(/[а-яё]{3,}/gi)}));T(r.o<=0&&!r.s,m+JSON.stringify(r));if(en)T(!r.ru,'ru left '+r.ru)};await lay('layout');await chip('k1');await lay('layout on');await p.click('[data-uf=copy]');await lay('layout link');
console.log(w,lang,bad.length||errs.length?'BAD':'ok',ok,bad.concat(errs).join('\n'));await b.close()})();
