// Проверка листа занятия: node tools/prakt/test-list.js [ширина] [ru|en] [адрес сайта]
// Снимки и PDF: /tmp/list-<ширина>-<язык>-*
const {chromium}=require('playwright');const w=+process.argv[2]||1280,lang=process.argv[3]||'ru',base=process.argv[4]||'http://localhost:8799/',en=lang==='en',out=`/tmp/list-${w}-${lang}-`;
(async()=>{const b=await chromium.launch(),errs=[];const mk=()=>b.newContext({viewport:{width:w,height:w<500?844:900},serviceWorkers:'block',permissions:['clipboard-read','clipboard-write']});
const c=await mk();await c.addInitScript(l=>{try{localStorage.setItem('lang',l)}catch(e){}},lang);
const watch=p=>{p.on('pageerror',e=>errs.push(e.message));p.on('response',r=>{if(r.status()>=400&&r.url().startsWith(base))errs.push(r.status()+' '+r.url())})};
let ok=0;const bad=[],T=(x,m)=>{x?ok++:bad.push(m)},eq=(a,x,m)=>T(JSON.stringify(a)===JSON.stringify(x),m+' '+JSON.stringify(a));
const p=await c.newPage();watch(p);const wide=async(q,m)=>T(await q.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'h-scroll '+m);
const cat=async()=>{await p.waitForSelector('#uzres .ucard');await p.waitForFunction(()=>/\d/.test(document.querySelector('[data-x=d] span').textContent));await p.waitForTimeout(250)};
const loaded=q=>q.waitForSelector('[data-ul=print]:not(:disabled)',{timeout:20000});
const rows=q=>q.$$eval('.ulrows h2 a',a=>a.map(x=>+x.hash.slice(6)));const pick=n=>p.click(`[data-ul=pick][data-n="${n}"]`);const barT=()=>p.textContent('.ulbar p');
await p.goto(base+'#uzly');await cat();T(await p.$$eval('[data-ul=pick]',a=>a.every(x=>x.offsetParent===null))&&!await p.isVisible('.ulbar'),'hidden until asked');
await p.click('[data-ul=mode]');T(await p.isVisible('.ulbar'),'bar');T(!await p.isVisible('[data-ul=open]'),'no open at 0');
await pick(73);T(!await p.isVisible('[data-ul=open]'),'no open at 1');T(/uzly$/.test(p.url()),'pick does not navigate');await pick(53);await pick(84);T(/73, 53, 84/.test(await barT()),'order '+await barT());
await pick(18);await pick(26);T(await p.isDisabled('[data-ul=pick][data-n="39"]'),'max 5');await pick(18);await pick(26);T(!await p.isDisabled('[data-ul=pick][data-n="39"]'),'free again');await wide(p,'catalog');
await p.screenshot({path:out+'0.png'});
// отметки не теряются от поиска и перехода в карточку
await p.fill('#uzq','84');await p.waitForTimeout(400);T(await p.getAttribute('[data-ul=pick][data-n="84"]','aria-pressed')==='true','kept after search');await p.click('#uzres a.ucard');await p.waitForSelector('.prakt h2');await p.goBack();await cat();T(/73, 53, 84/.test(await barT()),'kept after card');await p.click('.upact [data-uf=reset]');
await p.click('[data-ul=open]');await loaded(p);eq(await rows(p),[73,53,84],'sheet rows');T(p.url()===base+'#list-73-53-84','url '+p.url());T(await p.isVisible('.uled'),'edit on from catalog');await wide(p,'sheet');
await p.click('[data-ul=down][data-n="73"]');eq(await rows(p),[53,73,84],'moved');T(/#list-53-73-84$/.test(p.url()),'url moved');
await p.click('.chip[data-ul=lv][data-n="1"]');T(/-k1$/.test(p.url()),'level');const n1=await p.$$eval('.ulrows .mute',a=>a.map(x=>+x.textContent.match(/(\d+) (зад|task)/)[1]));
const want=await p.evaluate(()=>Promise.all([53,73,84].map(n=>fetch(`prakt/${n}.json`).then(r=>r.json()).then(d=>[d.find.length+d.tasks.filter(q=>q.lvl===1).length,d.find.length+d.tasks.length]))));eq(n1,want.map(x=>x[0]),'count k1');await p.click('.chip[data-ul=lv][data-n="0"]');
await p.screenshot({path:out+'1.png',fullPage:true});
await p.click('[data-ul=copy]');await p.waitForTimeout(200);const url=await p.inputValue('#ullink');T(url===await p.evaluate(()=>navigator.clipboard.readText())&&url===base+(en?'?lang=en':'')+'#list-53-73-84','link '+url);await wide(p,'copied');
// чужой браузер: ни памяти, ни языка
const c2=await mk(),q=await c2.newPage();watch(q);await q.goto(url);await loaded(q);eq(await rows(q),[53,73,84],'fresh browser');T(!await q.isVisible('.uled')&&!await q.isVisible('[data-ul=key]'),'student view');T((await q.textContent('h1'))===(en?'Lesson sheet':'Лист занятия'),'lang h1');if(en)T(!/[А-Яа-яЁё]/.test(await q.innerText('#app')),'cyrillic: '+(await q.innerText('#app')).match(/.*[А-Яа-яЁё].*/));
await q.screenshot({path:out+'2.png',fullPage:true});
// печать
await q.evaluate(()=>{window.print=()=>{window.__pr=(window.__pr||0)+1}});const total=want.reduce((s,x)=>s+x[1],0);
const pdf=async(sel,name)=>{const k=await q.evaluate(()=>window.__pr||0);await q.click(sel);await q.waitForFunction(k=>window.__pr>k,k);
 const r=await q.evaluate(()=>{const o=document.getElementById('prprint');return{t:o.innerText,h:o.innerHTML,li:o.querySelectorAll('li').length,qr:o.querySelectorAll('.ulqr').length,img:[...o.querySelectorAll('img')].every(i=>i.naturalWidth),prk:o.querySelectorAll('.prk').length,title:document.title,starts:[...o.querySelectorAll('ol')].map(x=>x.start)}});await q.pdf({path:out+name+'.pdf',preferCSSPageSize:true,printBackground:true});await q.waitForTimeout(100);T(!await q.$('#prprint'),'cleaned');return r};
const s=await pdf('[data-ul=print]','print');T(s.li===total&&s.prk===0&&s.img&&s.qr===4,`sheet ${s.li}/${total} answers ${s.prk} qr ${s.qr}`);T(!/Ответ:|Answer:/.test(s.t),'no answers text');T(/p\/53\/[\s\S]*p\/73\/[\s\S]*p\/84\//.test(s.t),'poster addresses');T(/Ширинбегзода Сухайлии/.test(s.t),'signature');
await q.click('.ulkey summary');const k=await pdf('[data-ul=key]','key');T(k.li===total&&k.prk===total&&k.qr===1,`key ${k.li} ${k.prk}`);eq(k.starts,s.starts,'same numbering');if(en)for(const x of [s,k])T(!/[А-Яа-яЁё]/.test(x.t.replace(/Разработка.*/,'')),'print cyrillic: '+x.t.replace(/Разработка.*/,'').match(/.*[А-Яа-яЁё].*/));
// переход к плакату и назад, неверные адреса, пять плакатов
await q.click('.ulrows h2 a');await q.waitForSelector('.prakt h2');T(/#uzly-53$/.test(q.url()),'to poster');await q.goBack();await loaded(q);eq(await rows(q),[53,73,84],'back');
for(const [h,r,m] of [['#list-53-53-999-84',[53,84],/999/],['#list-10-18-21-23-24-25-26',[10,18,21,23,24],/25, 26/],['#list-53',[],/двух|two/],['#list-',[],/двух|two/],['#list-abc',[],/двух|two/]]){await q.goto(base+(en?'?lang=en':'')+h);await q.waitForSelector('.ulist p');await q.waitForFunction(([h,s])=>location.hash===h&&new RegExp(s).test(document.getElementById('app').innerText),[h,m.source],{timeout:15000}).catch(()=>{});eq(await rows(q),r,h);T(m.test(await q.innerText('#app')),h+' note')}
await q.goto(base+(en?'?lang=en':'')+'#list-26-57-39-62-76-k2');await loaded(q);await wide(q,'five');await q.evaluate(()=>{window.print=()=>{window.__pr=(window.__pr||0)+1}});const five=await pdf('[data-ul=print]','five');T(!/Ан-124|An-124/.test(five.h.match(/<h2>[^<]* 57\.[^<]*/)[0]),'57 without type');
await q.goto(base+(en?'?lang=en':'')+'#list-53');await q.click('[data-ul=back]');await q.waitForSelector('.ulbar:not([hidden])');T(/53/.test(await q.textContent('.ulbar p')),'to catalog with 53');
await p.click('[data-ul=back]');await cat();T(/53, 73, 84/.test(await barT()),'edited order kept');await p.click('[data-ul=clear]');await p.click('[data-ul=mode]');T(!await p.isVisible('.ulbar'),'off');
console.log(w,lang,bad.length||errs.length?'FAIL':'ok',ok,bad.join('\n  '),[...new Set(errs)].join('\n  '));await b.close();process.exit(bad.length||errs.length?1:0)})().catch(e=>{console.log('CRASH',e.message);process.exit(1)});
