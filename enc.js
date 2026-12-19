// Энциклопедия авиатехники: каталог, карточки, хронология.
// Данные: enc.json (Викиданные, CC0) и enc-tx.json (вступления статей Русской Википедии, CC BY-SA 4.0).
// Сборка данных: /mnt/project-files/site/enc/build-enc.py
(function(){
const S=window.SITE;
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const norm=s=>String(s||'').toLowerCase().replace(/ё/g,'е').replace(/[\s\-–—«»"'.,()/]/g,'');
const T={a:['Самолёт','Самолёты','samolety'],h:['Вертолёт','Вертолёты','vertolety'],g:['Планёр','Планёры','planery'],e:['Двигатель','Двигатели','dvigateli'],p:['Деятель авиации','Люди авиации','lyudi'],o:['Организация','КБ, заводы и фирмы','org'],m:['Музей','Авиационные музеи','muzei']};
const TSLUG=Object.fromEntries(Object.entries(T).map(([k,v])=>[v[2],k]));
const ENC={d:null,tx:null,p:null,ptx:null,rerender:null};
window.ENC=ENC;
ENC.load=()=>ENC.p||(ENC.p=fetch('enc.json').then(r=>r.json()).then(d=>{prep(d);ENC.d=d;return d}));
ENC.loadArt=()=>ENC.part||(ENC.part=fetch('enc-art.json').then(r=>r.json()).then(t=>{ENC.art=t;return t}));
ENC.loadTx=()=>ENC.ptx||(ENC.ptx=fetch('enc-tx.json').then(r=>r.json()).then(t=>{ENC.tx=t;return t}));

const ECL={pd:'поршневой',trd:'турбореактивный (ТРД)',trdf:'турбореактивный с форсажной камерой (ТРДФ)',trdd:'турбореактивный двухконтурный (ТРДД)',tvd:'турбовинтовой (ТВД)',tvvd:'турбовинтовентиляторный (ТВВД)',vtd:'турбовальный (ГТД для вертолётов)',prd:'прямоточный воздушно-реактивный (ПВРД)',rd:'ракетный',el:'электрический или плазменный'};
const N2KGF=9.80665, HPW=735.49875;
function prep(d){
  const E=d.e;
  for(const id in E){const o=E[id];o.id=id;o.mods=[];o.fam=[];o.exh=[];o.used=[];o.made=[];o.des=[];o.deriv=[];o.evs=[];o.accs=[]}
  for(const id in E){const o=E[id];
    (o.f||[]).forEach(p=>E[p]&&E[p].mods.push(id));
    if(o.fa&&E[o.fa])E[o.fa].fam.push(id);
    (o.mu||[]).forEach(x=>E[x[0]]&&!E[x[0]].exh.includes(id)&&E[x[0]].exh.push(id));
    (o.g||[]).forEach(p=>E[p]&&E[p].used.push(id));
    (o.m||[]).forEach(p=>E[p]&&E[p].made.push(id));
    (o.d||[]).forEach(p=>E[p]&&E[p].des.push(id));
    (o.o||[]).forEach(p=>E[p]&&E[p].deriv.push(id));
    o.key=norm(o.n+' '+(o.sn||'')+' '+(o.w||'')+' '+(o.sup||[]).join(' ')+' '+(o.et||'')+' '+(o.loc||'')+' '+(ECL[o.ec||o.gt]||'')+' '+(o.al||[]).join(' '));
  }
  for(const id in E){const o=E[id];const extra=[...(o.m||[]),...(o.d||[])].map(x=>E[x]&&norm(E[x].n)).join(' ');if(extra)o.key+=' '+extra}
  (d.acc||[]).forEach((x,i)=>x[3].forEach(a=>E[a]&&E[a].accs.push(i)));
  d.ev.forEach((ev,i)=>{ev.i=i;ev.a.forEach(a=>E[a]&&E[a].evs.push(i))});
  const by=(a,b)=>(E[a].y||9999)-(E[b].y||9999);
  for(const id in E){const o=E[id];['mods','used','made','des','deriv'].forEach(k=>o[k].sort(by))}
  d.list=Object.values(E);
}
ENC.searchItems=()=>ENC.d?ENC.d.list.map(o=>[T[o.t][0]+(o.y?' · '+o.y:''),o.key,o.n,'#e-'+o.id]):[];

// ---------- общие куски ----------
const E=id=>ENC.d.e[id];
const yrs=o=>o.t==='p'?(o.y?o.y+(o.y2?'–'+o.y2:''):''):(o.y||'');
const RL=c=>ENC.d.roles[c]||c;
const link=id=>{const o=E(id);return o?`<a href="#e-${id}">${esc(o.n)}</a>`:''};
const links=(ids,max=40)=>{const L=ids.slice(0,max).map(link).join(', ');return L+(ids.length>max?` <span class="mute">и ещё ${ids.length-max}</span>`:'')};
const fmtN=n=>{const [a,b]=String(n).split('.');return a.replace(/\B(?=(\d{3})+(?!\d))/g,' ')+(b?','+b:'')};
const acImg=s=>{const a=S.aircraft.find(x=>x.slug===s);return a&&a.img?`img/${s}-cut.webp`:''};
function thSt(t){const [a,b]=String(t).split('.').map(Number);return `background-image:url(img/ths/${a}.jpg?v=${ENC.d.tv||1});background-position:${(b%8)/7*100}% ${Math.floor(b/8)/5*100}%`}
function ecard(o){
  const sub=[T[o.t][0],o.t==='p'?yrs(o):(o.y?(o.t==='a'||o.t==='h'||o.t==='g'?'полёт '+o.y:o.y):''),o.k].filter(Boolean).join(' · ');
  const r=(o.r||[]).map(RL).slice(0,2).join(', ')||(o.t==='e'?(o.et||''):o.t==='m'?(o.loc||''):o.t==='o'?(o.made.length?'продукция в каталоге: '+o.made.length:''):o.t==='p'?(o.des.length?'машин в каталоге: '+o.des.length:''):'');
  const im=o.s&&acImg(o.s);
  const th=!im&&o.th?`<span class="eth" style="${thSt(o.th)}" role="img" aria-label="Фото: ${esc(o.n)}"></span>`:'';
  return `<a class="ecard${th?' hasth':''}${o.s?' cls':''}" href="#e-${o.id}">${im?`<img src="${im}" alt="" loading="lazy">`:th}<span class="et">${esc(sub)}</span><b>${esc(o.n)}</b>${r?`<span class="er">${esc(r)}</span>`:''}${o.b?`<span class="er">построено: ${fmtN(o.b)}</span>`:''}${o.s?'<span class="badge">в самолётном классе</span>':''}${o.ar&&!o.s?'<span class="er">есть подробная статья</span>':''}</a>`;
}
const crumbs=(...p)=>`<p class="crumbs"><a href="#enc">Энциклопедия</a>${p.map(([h,t])=>` › ${h?`<a href="${h}">${esc(t)}</a>`:esc(t)}`).join('')}</p>`;
const loading=()=>`<section class="band"><div class="wrap">${crumbs()}<h1>Энциклопедия</h1><p class="mute">Загружаем каталог…</p></div></section>`;

// ---------- маршруты ----------
ENC.match=h=>h==='enc'||h==='strany'||/^strana-[a-z0-9-]+$/.test(h)||/^sobytie-\d+$/.test(h)||h==='istoriya'||h==='podborki'||h.startsWith('podborka-')||h==='enc-sravnenie'||h.startsWith('enc-sravnenie-')||h==='katalog'||h.startsWith('katalog-')||h==='khronologiya'||h==='temy'||h==='istoriya-aviatsii'||h.startsWith('tema-')||h==='enc-istochniki'||/^e-q\d+$/.test(h);
ENC.render=h=>{
  if(h==='enc-istochniki') return about();
  if(!ENC.d){ENC.load().then(()=>{if(location.hash.slice(1)===h&&ENC.rerender)ENC.rerender()});return loading()}
  if(h==='enc') return landing();
  if(h==='katalog') {CF.t='';return katalog()}
  if(h.startsWith('katalog-')){const t=TSLUG[h.slice(8)];if(t){if(CF.t!==t){CF.t=t;CF.r='';CF.page=1}return katalog()}}
  if(/^sobytie-\d+$/.test(h)) return sobytie(+h.slice(8));
  if(h==='strany') return strany();
  if(h.startsWith('strana-')) return strana(h.slice(7));
  if(h==='khronologiya') return khron();
  if(h==='istoriya-aviatsii'||h==='istoriya') return istAv();
  if(h==='temy') return temy();
  if(h.startsWith('tema-')) return tema(h.slice(5));
  if(h==='podborki') return podborki();
  if(h.startsWith('podborka-')) return podborka(h.slice(9));
  if(h==='enc-sravnenie'||h.startsWith('enc-sravnenie-')) return sravnenie(h.slice(14));
  if(/^e-q\d+$/.test(h)){const o=E(h.slice(2));return o?entity(o):`<section class="band"><div class="wrap">${crumbs()}<h1>Не найдено</h1><p>В каталоге нет такой записи. <a href="#katalog">Открыть каталог</a></p></div></section>`}
  return '';
};
ENC.after=h=>{ if(/^e-q\d+$/.test(h)&&ENC.d){const o=E(h.slice(2));if(o&&o.ar)ENC.loadArt().then(t=>{const el=document.getElementById('warts'),a=t[o.id];if(!el||!a)return;el.innerHTML=a.s.map(([hd,tx])=>`<details class="eart"${a.s.length<4?' open':''}><summary>${esc(hd)}</summary>${tx.split(/\n+/).map(p=>`<p>${esc(p)}</p>`).join('')}</details>`).join('')+`<p class="small mute">Разделы статьи «<a href="https://ru.wikipedia.org/w/index.php?oldid=${a.rev}" target="_blank" rel="noopener">${esc(a.t)}</a>» Русской Википедии (версия ${a.rev}), авторы — участники Википедии, лицензия <a href="https://creativecommons.org/licenses/by-sa/4.0/deed.ru" target="_blank" rel="noopener">CC BY-SA 4.0</a>. Выбраны разделы об истории, конструкции и эксплуатации; длинные разделы сокращены по границе предложения, в остальном текст не изменён. Факты не проверялись редакцией сайта.</p>`});if(o&&o.w)ENC.loadTx().then(t=>{const el=document.getElementById('wq');if(el&&t[o.id]!==undefined)el.innerHTML=t[o.id].split(/\n+/).map(p=>`<p>${esc(p)}</p>`).join('')})}
  if((h==='katalog'||h.startsWith('katalog-'))&&ENC.d) bindKat();
  if(h.startsWith('enc-sravnenie')&&ENC.d) bindCmp();
};

// ---------- главная энциклопедии ----------
function landing(){
  const L=ENC.d.list, c=t=>L.filter(o=>o.t===t).length;
  const tiles=`<a class="tile" href="#strany"><span class="n">${new Set(ENC.d.list.filter(o=>o.k&&KTYPES.includes(o.t)).map(o=>o.k)).size} стран</span><h3>Техника по странам: СССР, Россия, США и другие</h3></a>`+['a','h','g','e','p','o','m'].map(t=>`<a class="tile" href="#katalog-${T[t][2]}"><span class="n">${fmtN(c(t))}</span><h3>${T[t][1]}</h3></a>`).join('')+`<a class="tile" href="#istoriya-aviatsii"><span class="n">${HERAS.length} эпох</span><h3>История авиации от первых опытов до наших дней</h3></a><a class="tile" href="#khronologiya"><span class="n">${PLW(ENC.d.ev.length,'событие','события','событий')}</span><h3>Хронология</h3></a><a class="tile" href="#temy"><span class="n">${PLW(TEMY.length,'тема','темы','тем')}</span><h3>Темы истории авиации</h3></a><a class="tile" href="#podborki"><span class="n">${COLL.length} подборок</span><h3>Подборки по эпохам и технологиям</h3></a><a class="tile" href="#enc-sravnenie"><span class="n">до 4 машин</span><h3>Сравнение характеристик</h3></a>`;
  const cls=L.filter(o=>o.s).map(ecard).join('');
  return `<section class="band"><div class="wrap">
  <h1>Энциклопедия авиатехники</h1>
  <p class="lead">Каталог самолётов, вертолётов, планёров и двигателей, их создателей, заводов и музеев. Записи связаны между собой: от машины можно перейти к её двигателю, конструктору, изготовителю и модификациям, а от двигателя — ко всем машинам, где он стоял.</p>
  <form class="esrch" onsubmit="event.preventDefault();ENC.go(this.q.value)"><input name="q" type="search" placeholder="Например: Ил-28, Tu-16, Fulcrum, Туполев, АЛ-31Ф" aria-label="Поиск по энциклопедии"><button class="btn blue">Найти</button></form>
  <p class="kband equick"><b>Быстро найти:</b> <a href="#katalog-lyudi">Люди авиации</a><a href="#sp-aerodromy">Аэродромы и аэропорты</a><a href="#katalog-org">КБ и фирмы</a><a href="#aviazavody">Авиазаводы</a><a href="#katalog-muzei">Музеи</a><a href="#katalog-dvigateli">Двигатели</a><a href="#istoriya-aviatsii">История по эпохам</a></p>
  <div class="tiles etiles">${tiles}</div>
  <h2 class="grph">Машины самолётного класса</h2><p class="mute small">У этих машин есть подробные страницы с 3D-моделью, чертежами и описанием по частям.</p>
  <div class="egrid">${cls}</div>
  <h2 class="grph">Подробные статьи: история и конструкция</h2><p class="mute small">Для этих самолётов и двигателей на странице есть разделы об истории создания, конструкции и эксплуатации по Русской Википедии.</p>
  <div class="egrid sm">${L.filter(o=>o.ar&&!o.s).sort((a,b)=>(a.t==='e')-(b.t==='e')||(a.y||0)-(b.y||0)).map(ecard).join('')}</div>
  <h2 class="grph">Откуда данные</h2>
  <p>Основа каталога — открытая база <a href="https://www.wikidata.org/" target="_blank" rel="noopener">Викиданные</a> (лицензия CC0) и вступления статей Русской Википедии (лицензия CC BY-SA 4.0, у каждой выдержки указана статья). Фотографии — с Викисклада: миниатюры показаны только для файлов со свободной лицензией, автор и лицензия подписаны под фото на странице записи. Подробнее, а также какие идеи взяты у музейных каталогов и авиационных энциклопедий, — на странице <a href="#enc-istochniki">«Источники и лицензии»</a>.</p>
  <p class="note">Каталог собран автоматически и будет пополняться. Данные открытых баз могут содержать неточности; характеристики машин самолётного класса сверены отдельно и приведены на их страницах.</p>
  </div></section>`;
}
ENC.go=q=>{CF.q=q||'';CF.t='';CF.page=1;if(location.hash==='#katalog'&&ENC.rerender)ENC.rerender();else location.hash='katalog'};

// ---------- каталог ----------
const CF={q:'',t:'',r:'',k:'',dec:'',ec:'',sort:'pop',page:1};
const PER=48;
function filtered(){
  const q=norm(CF.q);
  let L=ENC.d.list.filter(o=>(!CF.t||o.t===CF.t)&&(!q||o.key.includes(q))&&(!CF.r||(o.r||[]).includes(CF.r))&&(!CF.k||o.k===CF.k)&&(!CF.ec||o.ec===CF.ec)&&(!CF.dec||(o.y&&Math.floor(o.y/10)*10===+CF.dec)));
  const s=CF.sort;
  const pop=o=>(o.s?1e9:0)+(o.w?1e7:0)+(o.b||0)+(o.made?o.made.length*50+o.des.length*50+o.used.length*50:0);
  L.sort(s==='pop'?(a,b)=>pop(b)-pop(a)||a.n.localeCompare(b.n,'ru'):s==='year'?(a,b)=>(a.y||9999)-(b.y||9999)||a.n.localeCompare(b.n,'ru'):s==='built'?(a,b)=>(b.b||0)-(a.b||0):(a,b)=>(a.sn||a.n).localeCompare(b.sn||b.n,'ru'));
  if(q&&(s==='name'||s==='pop')){const ex=L.filter(o=>norm(o.n).startsWith(q));L=ex.concat(L.filter(o=>!norm(o.n).startsWith(q)))}
  return L;
}
function katalog(){
  const base=ENC.d.list.filter(o=>!CF.t||o.t===CF.t);
  const cnt=(arr)=>{const m={};arr.forEach(v=>{if(v)m[v]=(m[v]||0)+1});return m};
  if(CF.t!=='e')CF.ec='';
  const kc=cnt(base.map(o=>o.k)), dc=cnt(base.map(o=>o.y?String(Math.floor(o.y/10)*10):''));
  const rc={};base.forEach(o=>(o.r||[]).forEach(r=>rc[r]=(rc[r]||0)+1));
  const opt=(m,cur,lab,f=v=>v)=>Object.entries(m).sort((a,b)=>b[1]-a[1]).map(([v,n])=>`<option value="${esc(v)}"${cur===v?' selected':''}>${esc(f(v))} (${n})</option>`).join('');
  const dopt=Object.keys(dc).sort().map(v=>`<option value="${v}"${CF.dec===v?' selected':''}>${v}-е (${dc[v]})</option>`).join('');
  const title=CF.t?T[CF.t][1]:'Каталог';
  return `<section class="band"><div class="wrap">${crumbs([null,title])}
  <h1>${esc(title)}</h1>
  <p class="estat">Справочный каталог из открытых данных (Wikidata, Википедия). Записи кафедрой не проверялись; проверенные материалы — в разделах «Самолёты класса» и «Конструкция».</p>
  <div class="kbar"><input id="eq" type="search" value="${esc(CF.q)}" placeholder="Название, конструктор, завод, тип…" aria-label="Поиск в каталоге" autocomplete="off"></div>
  <details class="filters"${innerWidth>700?' open':''}><summary>Фильтры${CF.r||CF.k||CF.dec||CF.ec?' (выбраны)':''}</summary><div class="frow"><span class="flab">Раздел</span><div class="chips"><button class="chip${!CF.t?' on':''}" data-kt="">Все</button>${Object.keys(T).map(t=>`<button class="chip${CF.t===t?' on':''}" data-kt="${t}">${T[t][1]}</button>`).join('')}</div></div>
  ${Object.keys(rc).length?`<div class="frow"><span class="flab">Назначение</span><div class="chips"><button class="chip${!CF.r?' on':''}" data-kr="">Любое</button>${Object.entries(rc).sort((a,b)=>b[1]-a[1]).map(([r,n])=>`<button class="chip${CF.r===r?' on':''}" data-kr="${r}">${esc(RL(r))} <span class="cn">${n}</span></button>`).join('')}</div></div>`:''}
  ${CF.t==='e'?(()=>{const ec=cnt(base.map(o=>o.ec));return `<div class="frow"><span class="flab">Тип двигателя</span><div class="chips"><button class="chip${!CF.ec?' on':''}" data-kec="">Любой</button>${Object.entries(ec).sort((a,b)=>b[1]-a[1]).map(([c,n])=>`<button class="chip${CF.ec===c?' on':''}" data-kec="${c}">${esc(ECL[c].replace(/ \(.*\)/,''))} <span class="cn">${n}</span></button>`).join('')}</div></div>`})():''}
  <div class="ksel"><label>Страна <select id="ek"><option value="">Все страны</option>${opt(kc,CF.k)}</select></label>
  <label>${CF.t==='p'?'Год рождения':CF.t==='o'||CF.t==='m'?'Основание':'Первый полёт'}: десятилетие <select id="ed"><option value="">Любое</option>${dopt}</select></label>
  <label>Сортировка <select id="es"><option value="pop"${CF.sort==='pop'?' selected':''}>сначала известные</option><option value="name"${CF.sort==='name'?' selected':''}>по названию</option><option value="year"${CF.sort==='year'?' selected':''}>по году</option><option value="built"${CF.sort==='built'?' selected':''}>по числу построенных</option></select></label>
  <button class="chip" id="ereset">Сбросить</button></div></details>
  <div id="kres">${kres()}</div>
  </div></section>`;
}
function kres(){
  const L=filtered(), n=Math.min(L.length,CF.page*PER);
  return `<p class="small mute">Найдено: ${fmtN(L.length)}${L.length>n?`, показано ${n}`:''}.</p>${L.length?`<div class="egrid">${L.slice(0,n).map(ecard).join('')}</div>`:'<p class="mute">Ничего не найдено. Попробуйте другое написание или сбросьте фильтры.</p>'}${L.length>n?`<p style="text-align:center;margin-top:20px"><button class="btn" id="emore">Показать ещё</button></p>`:''}`;
}
function bindKat(){
  const app=document.getElementById('app'); if(app.dataset.kb) return; app.dataset.kb=1;
  const upd=()=>{const r=document.getElementById('kres');if(r)r.innerHTML=kres()};
  const full=()=>{const y=scrollY;const d=app.querySelector('details.filters');const op=d?d.open:true;app.innerHTML=katalog();const d2=app.querySelector('details.filters');if(d2)d2.open=op;scrollTo(0,y)};
  app.addEventListener('input',e=>{if(e.target.id==='eq'){CF.q=e.target.value;CF.page=1;upd()}});
  app.addEventListener('change',e=>{const id=e.target.id;if(id==='ek'){CF.k=e.target.value;CF.page=1;upd()}else if(id==='ed'){CF.dec=e.target.value;CF.page=1;upd()}else if(id==='es'){CF.sort=e.target.value;upd()}});
  app.addEventListener('click',e=>{
    if(!document.getElementById('kres')) return;
    const t=e.target.closest('[data-kt]'); if(t){const v=t.dataset.kt;CF.t=v;CF.r='';CF.k='';CF.dec='';CF.ec='';CF.page=1;history.replaceState(null,'','#'+(v?'katalog-'+T[v][2]:'katalog'));full();return}
    const r=e.target.closest('[data-kr]'); if(r){CF.r=r.dataset.kr;CF.page=1;full();return}
    const ec=e.target.closest('[data-kec]'); if(ec){CF.ec=ec.dataset.kec;CF.page=1;full();return}
    if(e.target.id==='emore'){CF.page++;upd();return}
    if(e.target.id==='ereset'){Object.assign(CF,{q:'',r:'',k:'',dec:'',ec:'',sort:'pop',page:1});full();return}
  });
}

// ---------- карточка записи ----------
function summary(o){
  const p=[];
  const r=(o.r||[]).map(RL);
  if(o.t==='a'||o.t==='h'||o.t==='g'){
    const noun=(o.r||[]).slice(0,2).length>0&&(o.r||[]).slice(0,2).every(x=>['ist','ib','bom','sht','raz','gidro'].includes(x));
    p.push(`${o.n} — ${r.length?r.slice(0,2).join(', ')+(noun?'':' '+T[o.t][0].toLowerCase()):T[o.t][0].toLowerCase()}${o.k?` (${o.k})`:''}.`);
    if(o.y) p.push(`Первый полёт — ${o.y} год${o.y2?`, в эксплуатации с ${o.y2} года`:''}${o.y3?`, снят с эксплуатации в ${o.y3} году`:''}.`);
    else if(o.y2) p.push(`В эксплуатации с ${o.y2} года.`);
    if(o.b) p.push(`Построено: ${fmtN(o.b)} экз. (Викиданные)${o.bn?`; ${o.bn}`:''}.`.replace('.).','.)').replace('экз. (Викиданные).','экз. (по Викиданным).'));
    if((o.g||[]).length) p.push(`${o.g.length>1?'Двигатели':'Двигатель'}: ${o.g.map(g=>E(g).n).join(', ')}.`);
    if((o.d||[]).length) p.push(`Конструктор${o.d.length>1?'ы':''}: ${o.d.map(g=>E(g).n).join(', ')}.`);
  } else if(o.t==='e'){
    p.push(`${o.n} — ${o.ec?ECL[o.ec].replace(/ \(.*\)/,'')+' двигатель':o.et&&/двигател|engine/i.test(o.et)?o.et.toLowerCase():'двигатель'}${o.k?` (${o.k})`:''}${o.y?`, ${o.y} год`:''}.`);
    if(o.fa) p.push(`Модификация или развитие двигателя ${E(o.fa).n}.`);
    if(o.fam.length) p.push(`В каталоге ${o.fam.length} ${pl(o.fam.length,'модификация','модификации','модификаций')} этого двигателя.`);
    if((o.m||[]).length) p.push(`Разработчик или производитель: ${o.m.map(g=>E(g).n).join(', ')}.`);
    if(o.used.length) p.push(`В каталоге ${o.used.length} ${pl(o.used.length,'машина','машины','машин')} с этим двигателем.`);
  } else if(o.t==='p'){
    p.push(`${o.n}${o.y?` (${yrs(o)})`:''}.`);
    if(o.des.length) p.push(`В каталоге ${o.des.length} ${pl(o.des.length,'машина','машины','машин')}, где этот человек указан конструктором.`);
  } else if(o.t==='o'){
    p.push(`${o.n}${o.k?` (${o.k})`:''}${o.y?`, основана в ${o.y} году`:''}${o.y2?`, прекратила существование в ${o.y2} году`:''}.`);
    if(o.made.length) p.push(`В каталоге ${o.made.length} ${pl(o.made.length,'изделие','изделия','изделий')} этой организации.`);
  } else if(o.t==='m'){
    p.push(`${o.n}${o.loc?` — ${o.loc}`:''}${o.k?` (${o.k})`:''}${o.y?`, открыт в ${o.y} году`:''}.`);
    if(o.exh.length) p.push(`В каталоге ${o.exh.length} ${pl(o.exh.length,'тип машины','типа машин','типов машин')} из его экспозиции.`);
  }
  return p.join(' ');
}
const pl=(n,a,b,c)=>{n=Math.abs(n)%100;const n1=n%10;return n>10&&n<20?c:n1>1&&n1<5?b:n1===1?a:c};
function facts(o){
  const R=[];const add=(k,v)=>{if(v!==undefined&&v!==null&&v!==''&&v!==false)R.push(`<dt>${k}</dt><dd>${v}</dd>`)};
  add('Раздел',`<a href="#katalog-${T[o.t][2]}">${T[o.t][1]}</a>`);
  if(o.t==='p'){add('Годы жизни',yrs(o))}
  else if(o.t==='a'||o.t==='h'||o.t==='g'){add('Первый полёт',o.y);add('Начало эксплуатации',o.y2);add('Снят с эксплуатации',o.y3);add('Построено',o.b&&fmtN(o.b));
    if(o.sp){const v=o.sp,f=(x,k=1)=>x==null?'':fmtN(+(x*k).toFixed(x*k<100?1:0));add('Размах крыла',v[0]!=null&&f(v[0])+' м');add('Длина',v[1]!=null&&f(v[1])+' м');add('Высота',v[2]!=null&&f(v[2])+' м');add('Макс. скорость',v[3]!=null&&f(v[3],3.6)+' км/ч');add('Масса',v[4]!=null&&f(v[4])+' кг');add('Дальность',v[5]!=null&&f(v[5],0.001)+' км');R.push('<dd class="spn">Характеристики — из Викиданных; если указано несколько значений (для разных модификаций), показано наибольшее.</dd>')}}
  else if(o.t==='e'){add('Тип',o.ec&&`<a href="#katalog-${T.e[2]}" data-setec="${o.ec}">${esc(ECL[o.ec])}</a>`);add('Год',o.y);add('Построено',o.b&&fmtN(o.b));
    if(o.es){const v=o.es,f=(x,d=0)=>fmtN(+x.toFixed(d));
      if(v[0])add('Тяга',`${f(v[0]/1000,v[0]<1e4?2:1)} кН (${f(v[0]/N2KGF)} кгс)`);
      if(v[1])add('Мощность',`${f(v[1]/1000)} кВт (${f(v[1]/HPW)} л. с.)`);
      if(v[2])add('Масса',f(v[2])+' кг');
      if(v[0]&&v[2])add('Тяговооружённость',f(v[0]/(v[2]*N2KGF),1)+' кгс/кг');
      if(v[1]&&v[2])add('Удельная мощность',f(v[1]/HPW/v[2],2)+' л. с./кг');
      if(v[3])add('Длина',f(v[3],2)+' м');if(v[4])add('Диаметр',f(v[4],2)+' м');
      R.push('<dd class="spn">Характеристики — из Викиданных (тяга, мощность, масса, длина, диаметр), пересчитаны в СИ; кгс и л. с. (метрическая) — для сравнения со старыми справочниками. Для разных режимов и модификаций показано наибольшее значение.</dd>')}}
  else if(o.t==='o'||o.t==='m'){add(o.t==='m'?'Открыт':'Основана',o.y);add('Закрыта',o.y2)}
  else add('Год',o.y);
  add('Страна',o.k?esc(o.k)+(o.ki?' <span class="mute small">(по стране изготовителя)</span>':''):'');
  if((o.r||[]).length) add('Назначение',o.r.map(r=>`<a href="#katalog-${T[o.t][2]}" data-setr="${r}">${esc(RL(r))}</a>`).join(', '));
  if((o.sup||[]).length) add('Класс в Викиданных',esc(o.sup.join('; ')));
  if((o.al||[]).length) add('Другие обозначения',o.al.map(esc).join(', ')+' <span class="mute small">(НАТО — Викиданные)</span>');
  if(o.et&&o.t!=='e') add('Тип или прототип (Викиданные)',esc(o.et));
  if(o.gt&&!(o.g||[]).length) add('Тип двигателя',esc(ECL[o.gt]));
  if(o.loc) add('Место',esc(o.loc));
  if(o.xy) add('Координаты',`<a href="https://www.openstreetmap.org/?mlat=${o.xy[0]}&mlon=${o.xy[1]}#map=14/${o.xy[0]}/${o.xy[1]}" target="_blank" rel="noopener">${o.xy[0]}, ${o.xy[1]} — карта</a>`);
  return `<dl class="efacts">${R.join('')}</dl>`;
}

const cmu=t=>`https://commons.wikimedia.org/wiki/Category:${encodeURIComponent(t.replace(/ /g,'_'))}`;
function museumBlock(o){
  if(!(o.mu||[]).length) return '';
  const by={};o.mu.forEach(([m,t,n])=>{(by[m]=by[m]||[]).push([t,n])});
  return `<div class="erel"><h3>В музеях <span class="mute small">${Object.keys(by).length}</span></h3><ul class="mul">${Object.entries(by).map(([m,L])=>`<li>${link(m)}${E(m).loc?` <span class="mute small">· ${esc(E(m).loc)}</span>`:E(m).k?` <span class="mute small">· ${esc(E(m).k)}</span>`:''}<br><span class="small">${L.map(([t,n])=>`<a href="${cmu(t)}" target="_blank" rel="noopener">фото экспоната${/\(([^)]+)\)/.test(t)?' '+esc(t.match(/\(([^)]+)\)/)[1]):''}${n?` (${n})`:''}</a>`).join(', ')}</span></li>`).join('')}</ul><p class="small mute">Экспонаты найдены по категориям Викисклада вида «тип at музей»; фото открываются на Викискладе, у каждого файла свой автор и лицензия. Список неполный: показаны только экспонаты, для которых на Викискладе есть отдельная категория.</p></div>`;
}
function rel(title,ids,max){return ids&&ids.length?`<div class="erel"><h3>${title} <span class="mute small">${ids.length}</span></h3><p>${links(ids,max||60)}</p></div>`:''}
function relCards(title,ids,max=24){return ids&&ids.length?`<div class="erel"><h3>${title} <span class="mute small">${ids.length}</span></h3><div class="egrid sm">${ids.slice(0,max).map(i=>ecard(E(i))).join('')}</div>${ids.length>max?`<p class="small mute">Показаны первые ${max}. Остальные: ${links(ids.slice(max),200)}</p>`:''}</div>`:''}
function entity(o){
  const evs=o.evs.map(i=>ENC.d.ev[i]);
  let R='';
  if(o.t==='a'||o.t==='h'||o.t==='g'){
    R+=rel('Изготовители',o.m)+rel('Конструкторы',o.d)+rel('Двигатели',o.g)+rel('Входит в семейство',o.f)+relCards('Модификации и варианты',o.mods)+rel('Создан на основе',o.o)+relCards('На его основе созданы',o.deriv);
    R+=museumBlock(o);
    if(o.y){const same=ENC.d.list.filter(x=>x!==o&&x.y===o.y&&x.t===o.t&&(x.b||x.s||x.w)).sort((a,b)=>(b.b||0)-(a.b||0)).slice(0,12).map(x=>x.id);R+=rel(`Также впервые поднялись в воздух в ${o.y} году`,same)}
  } else if(o.t==='m'){
    R+=relCards('Экспонаты из каталога',o.exh.sort((a,b)=>(E(a).y||9999)-(E(b).y||9999)),60)+(o.cc?`<p><a class="btn" href="${cmu(o.cc)}" target="_blank" rel="noopener">Все фото музея на Викискладе →</a></p>`:'');
  } else if(o.t==='e'){
    const fam=o.fa?[o.fa]:[];const sib=o.fa?E(o.fa).fam.filter(x=>x!==o.id):[];
    const famUsed=[...new Set([...o.fam,...sib,...fam].flatMap(x=>E(x).used))].filter(x=>!o.used.includes(x));
    R+=rel('Разработчик / производитель',o.m)+rel('Базовый двигатель',fam)+relCards('Модификации и развитие',o.fam)+rel('Другие модификации того же двигателя',sib)
      +(o.used.length?relCards('Где применялся',o.used,36):`<div class="erel"><h3>Где применялся</h3><p class="mute small">В каталоге пока нет машин, у которых в Викиданных указан этот двигатель.</p></div>`)+relCards('Машины с другими двигателями этого семейства',famUsed,24);
  } else if(o.t==='p'){
    R+=relCards('Машины',o.des,36);
    const orgs=[...new Set(o.des.flatMap(i=>E(i).m||[]))];R+=rel('Эти машины выпускали',orgs);
  } else if(o.t==='o'){
    const by=t=>o.made.filter(i=>E(i).t===t);
    R+=relCards('Самолёты',by('a'),36)+relCards('Вертолёты',by('h'))+relCards('Планёры',by('g'))+relCards('Двигатели',by('e'));
    const ppl=[...new Set(o.made.flatMap(i=>E(i).d||[]))];R+=rel('Конструкторы этих машин',ppl);
  }
  const accs=o.accs.map(i=>ENC.d.acc[i]);
  const accH=accs.length?`<div class="erel"><h3>Авиационные происшествия <span class="mute small">${accs.length}</span></h3><ul class="evl acl">${accs.slice(0,25).map(x=>accli(x,false)).join('')}</ul>${accs.length>25?`<p class="small mute">Показаны первые 25 по дате.</p>`:''}<p class="small mute">Список — по Викиданным (происшествия, о которых есть статья в Русской Википедии); ссылки ведут на статьи. Связь с типом машины установлена по Викиданным или по названию типа в заголовке статьи.</p></div>`:'';
  const evH=evs.length?`<div class="erel"><h3>События</h3><ul class="evl">${evs.map(evli).join('')}</ul></div>`:'';
  const art=o.ar?`<div class="ewiki"><h2>История и конструкция</h2><div id="warts"><p class="mute">Загружаем разделы статьи…</p></div></div>`:'';
  const wq=o.w?`<div class="ewiki"><h2>Из Википедии</h2><div id="wq" class="wq"><p class="mute">Загружаем текст…</p></div><p class="small mute">Текст: вступление статьи «<a href="https://ru.wikipedia.org/wiki/${encodeURIComponent(o.w.replace(/ /g,'_'))}" target="_blank" rel="noopener">${esc(o.w)}</a>» Русской Википедии, авторы — участники Википедии, лицензия <a href="https://creativecommons.org/licenses/by-sa/4.0/deed.ru" target="_blank" rel="noopener">CC BY-SA 4.0</a>. Текст приведён без изменений, сокращён до вступления.</p></div>`:'';
  const qid=o.id.replace('q','Q');
  const src=`<div class="aside esrc"><h3>Источники</h3><ul>
   <li><a href="https://www.wikidata.org/wiki/${qid}" target="_blank" rel="noopener">Викиданные, ${qid}</a> — факты карточки (CC0)</li>
   ${o.w?`<li><a href="https://ru.wikipedia.org/wiki/${encodeURIComponent(o.w.replace(/ /g,'_'))}" target="_blank" rel="noopener">Википедия: «${esc(o.w)}»</a> (CC BY-SA 4.0)</li>`:o.w0?`<li><a href="https://ru.wikipedia.org/wiki/${encodeURIComponent(o.w0.replace(/ /g,'_'))}" target="_blank" rel="noopener">Википедия: «${esc(o.w0)}»</a></li>`:''}
   ${o.im?`<li>Фото: <a href="https://commons.wikimedia.org/wiki/File:${encodeURIComponent(o.im.replace(/ /g,'_'))}" target="_blank" rel="noopener">Викисклад, «${esc(o.im)}»</a>${o.ia?`, автор — ${esc(o.ia)}`:''}${o.il?`, лицензия ${esc(o.il)}`:''}. Подробности — на странице файла.</li>`:''}
   ${o.s?`<li>Страница самолётного класса: <a href="#${o.s}">${esc(o.n)}</a> — сверенные характеристики, источники по машине</li>`:''}
   </ul><p class="small mute">Сводка вверху страницы составлена автоматически по данным Викиданных и может быть неполной.</p></div>`;
  const im=o.s&&acImg(o.s);
  return `<section class="band"><div class="wrap">${crumbs([`#katalog-${T[o.t][2]}`,T[o.t][1]],[null,o.n])}
  <div class="ehead">${im?`<img src="${im}" alt="${esc(o.n)}, вид сбоку">`:o.th?`<figure class="eph"><span class="eth" style="${thSt(o.th)}" role="img" aria-label="${esc(o.n)}"></span><figcaption>Фото: ${o.ia?esc(o.ia)+', ':''}${esc(o.il)}, <a href="https://commons.wikimedia.org/wiki/File:${encodeURIComponent(o.im.replace(/ /g,'_'))}" target="_blank" rel="noopener">Викисклад</a></figcaption></figure>`:''}<div><span class="et">${esc(T[o.t][0])}${o.cl&&o.t==='a'?' · семейство модификаций':''}</span><h1>${esc(o.n)}</h1><p class="estat ${o.s?'ok':''}">${o.s?'Самолёт учебного класса: основные данные сверены с карточкой на сайте.':'Данные открытого каталога (Wikidata, Википедия). Кафедрой не проверялись.'}</p><p class="lead">${esc(summary(o))}</p>
  ${o.s?`<p><a class="btn blue" href="#${o.s}">Страница в самолётном классе: описание, 3D, чертежи →</a></p>`:''}${canCmp(o)?`<p><a class="btn" href="#enc-sravnenie-${cmpAdd(o.id)}">Сравнить с другими →</a></p>`:''}</div></div>
  <div class="two"><div>${wq}${art}${R||''}${evH}${accH}</div><aside>${facts(o)}${src}</aside></div>
  </div></section>`;
}
const evsrc=t=>{if(t.startsWith('txt:'))return esc(t.slice(4));if(t.startsWith('url:')){const u=t.slice(4);const wm=u.match(/^https?:\/\/(ru|en)\.(?:m\.)?wikipedia\.org\/wiki\/([^#?]+)/);if(wm){let n=wm[2];try{n=decodeURIComponent(n)}catch(e){}n=n.replace(/_/g,' ');return `<a href="${esc(u)}" target="_blank" rel="noopener">${wm[1]==='en'?'Википедия (англ.)':'Википедия'}, «${esc(n)}»</a>`}return `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(u.replace(/^https?:\/\/(www\.)?/,'').split('/')[0])} ↗</a>`}const en=t.startsWith('en:');const n=en?t.slice(3):t;return `<a href="https://${en?'en':'ru'}.wikipedia.org/wiki/${encodeURIComponent(n.replace(/ /g,'_'))}" target="_blank" rel="noopener">${en?'Википедия (англ.)':'Википедия'}, «${esc(n)}»</a>`};
const MN=['января','февраля','марта','апреля','мая','июня','июля','августа','сентября','октября','ноября','декабря'],MN1=['январь','февраль','март','апрель','май','июнь','июль','август','сентябрь','октябрь','ноябрь','декабрь'];
const evDate=ev=>{const d=ev.d.split('-');return d.length===3?`${+d[2]} ${MN[+d[1]-1]} ${d[0]}`:d.length===2?`${MN1[+d[1]-1]} ${d[0]}`:d[0]};
function evli(ev){
  return `<li id="ev${ev.i}"><span class="d">${evDate(ev)}</span><div><a class="evt" href="#sobytie-${ev.i}">${esc(ev.n)}</a></div></li>`;
}
let EVL=null,EVLP=null;
function sobytie(i){
  if(!EVL){EVLP=EVLP||fetch('ev-long.json').then(r=>r.json()).catch(()=>({})).then(d=>{EVL=d;if(location.hash==='#sobytie-'+i&&ENC.rerender)ENC.rerender()})}
  const ev=ENC.d.ev[i], LX=EVL&&EVL[ev&&ev.n]; if(!ev) return `<section class="band"><div class="wrap">${crumbs(['#istoriya-aviatsii','История авиации'])}<h1>Событие не найдено</h1></div></section>`;
  const y=+ev.d.slice(0,4), h=HERAS.find(h=>y>=h[2]&&y<=h[3]);
  const S=ENC.d.ev.slice().sort((a,b)=>a.d.localeCompare(b.d)), k=S.indexOf(ev), pv=S[k-1], nx=S[k+1];
  const rel=ev.a.map(E).filter(Boolean);
  const same=S.filter(e=>e!==ev&&+e.d.slice(0,4)===y);
  const ff=ENC.d.list.filter(o=>'ahg'.includes(o.t)&&o.y===y&&(o.s||o.ar||o.w||(o.b||0)>=100)).sort((a,b)=>(b.s?1e9:0)+(b.b||0)-((a.s?1e9:0)+(a.b||0))).slice(0,24);
  return `<section class="band evhero"><div class="wrap">${crumbs(['#istoriya-aviatsii','История авиации'],[null,evDate(ev)])}
  <span class="et">${evDate(ev)}${ev.tp&&TPL[ev.tp]?' · '+TPL[ev.tp]:''}</span><h1>${esc(ev.n)}</h1>${ev.fl?`<p><span class="disp">источники расходятся</span> <span class="small" style="color:var(--on-hero-m)">Разные источники дают разные даты или цифры. В чём расхождение, сказано в тексте ниже.</span></p>`:''}
  <p class="lead">${esc(ev.x)}</p></div></section>
  <section class="band"><div class="wrap"><div class="two"><div>
  ${LX?`<div class="sptext evlong">${LX.p.map(x=>`<p>${esc(x)}</p>`).join('')}</div>`:''}
  ${rel.length?`<h2${LX?' style="margin-top:32px"':''}>Кто и что связано с событием</h2><div class="egrid">${rel.map(ecard).join('')}</div>`:''}
  ${same.length?`<h2 style="margin-top:32px">Ещё в ${y} году</h2><ul class="evl">${same.map(evli).join('')}</ul>`:''}
  ${ff.length?`<h2 style="margin-top:32px">Первые полёты ${y} года</h2><p>${ff.map(o=>`<a href="#e-${o.id}"${o.s?' class="cls"':''}>${esc(o.n)}</a>`).join(', ')}</p>`:''}
  <nav class="evnav">${pv?`<a href="#sobytie-${pv.i}"><span class="small mute">← ${evDate(pv)}</span><b>${esc(pv.n)}</b></a>`:'<span></span>'}${nx?`<a href="#sobytie-${nx.i}" style="text-align:right"><span class="small mute">${evDate(nx)} →</span><b>${esc(nx.n)}</b></a>`:''}</nav>
  </div><aside class="aside"><h3>Период истории</h3><p>${h?`<a href="#istoriya-aviatsii">${esc(h[1])}</a><br><span class="small mute">${esc(h[4])}</span>`:'—'}</p>${(ev.th||[]).length?`<h3>Темы</h3><p>${ev.th.map(t=>{const x=TEMY.find(z=>z[1]===t);return x?`<a href="#tema-${x[0]}">${esc(x[2])}</a>`:''}).join(' · ')}</p>`:''}<p class="small"><a href="#khronologiya">Вся хронология →</a></p></aside></div></div></section>
  <section class="band srcband"><div class="wrap"><h2>Источники</h2><ul>${ev.src.map(s=>`<li>${evsrc(s)}</li>`).join('')}${LX?LX.s.filter(u=>!ev.src.some(x=>x==='url:'+u)).map(u=>`<li>${evsrc('url:'+u)}</li>`).join(''):''}</ul><p class="small mute">Текст события написан редакцией сайта по этим источникам.</p></div></section>`;
}

const wl=t=>`https://ru.wikipedia.org/wiki/${encodeURIComponent(t.replace(/ /g,'_'))}`;
const MON=['января','февраля','марта','апреля','мая','июня','июля','августа','сентября','октября','ноября','декабря'];
const dfmt=d=>{const p=d.split('-');return p.length===3&&p[1]!=='00'?`${+p[2]?+p[2]+' ':''}${MON[+p[1]-1]} ${p[0]}`:p[0]};
function accli(x,showType){return `<li><span class="d">${dfmt(x[0])}</span><div><a href="${wl(x[1])}" target="_blank" rel="noopener">${esc(x[2]||x[1])}</a>${x[4]?` <span class="mute small">погибли: ${x[4]}</span>`:x[4]===0?' <span class="mute small">без жертв</span>':''}${showType&&x[3].length?` <span class="small">· ${x[3].map(link).join(', ')}</span>`:''}</div></li>`}
// ---------- хронология ----------
const ERAS=[['','Все эпохи',0,9999],['p','Пионеры авиации, до 1914',0,1913],['w1','Первая мировая, 1914–1918',1914,1918],['iw','Между войнами, 1919–1938',1919,1938],['w2','Вторая мировая, 1939–1945',1939,1945],['jet','Реактивная эпоха, 1946–1969',1946,1969],['cw','1970–1991',1970,1991],['now','С 1992 года',1992,9999]];
const KTY=[['','Все события'],['key','Ключевые события'],['полёт','Первые полёты'],['эксплуатация','Ввод в эксплуатацию'],['рекорд','Рекорды'],['веха','Важные события'],['acc','Происшествия']];
const TPL={'полёт':'первый полёт','эксплуатация':'начало службы','рекорд':'рекорд','веха':'важное событие'};
let KE='',KT='',KC='';
function khron(){
  const notable=o=>o.s||(o.b||0)>=300||o.w||['СССР','Россия','Российская империя'].includes(o.k);
  const era=ERAS.find(e=>e[0]===KE)||ERAS[0];
  const inEra=y=>y>=era[2]&&y<=era[3];
  const cOK=k=>!KC||k===KC;
  const want=t=>!KT||KT===t||(KT==='key'&&t!=='acc'&&t!=='auto');
  const items={};const N=()=>({ev:[],ff:[],sv:[],ac:[]});const put=(y,f,x)=>{if(!y||!inEra(y))return;(items[y]=items[y]||N())[f].push(x)};
  const allC={};
  ENC.d.ev.forEach(ev=>{const y=+ev.d.slice(0,4);if(ev.k)allC[ev.k]=(allC[ev.k]||0)+1;if((KT==='key'||!KT||KT===ev.tp)&&KT!=='acc'&&cOK(ev.k))put(y,'ev',ev)});
  const L=ENC.d.list.filter(o=>'ahg'.includes(o.t)&&notable(o));
  L.forEach(o=>{if(o.k&&o.y)allC[o.k]=(allC[o.k]||0)+1;if(!cOK(o.k))return;
    if(!KT||KT==='полёт')put(o.y,'ff',o);
    if((!KT||KT==='эксплуатация')&&o.y2&&o.y2!==o.y&&(o.t!=='g'))put(o.y2,'sv',o)});
  if(!KT||KT==='acc')(ENC.d.acc||[]).forEach(x=>{if(KC&&!x[3].some(i=>{const o=E(i);return o&&o.k===KC}))return;put(+x[0].slice(0,4),'ac',x)});
  const years=Object.keys(items).map(Number).sort((a,b)=>a-b);
  const cs=Object.entries(allC).sort((a,b)=>b[1]-a[1]).slice(0,30).map(x=>x[0]).sort((a,b)=>a.localeCompare(b,'ru'));
  const cnt=years.reduce((s,y)=>{const it=items[y];return s+it.ev.length+it.ff.length+it.sv.length+it.ac.length},0);
  const chip=(attr,v,lab,cur)=>`<button class="chip${cur===v?' on':''}" data-${attr}="${v}">${lab}</button>`;
  return `<section class="band"><div class="wrap">${crumbs([null,'Хронология'])}
  <h1>Хронология авиации</h1>
  <p><a href="#istoriya-aviatsii">История авиации по эпохам</a> · Тематические страницы: ${TEMY.map(x=>`<a href="#tema-${x[0]}">${esc(x[2])}</a>`).join(' · ')}</p>
  <p class="lead">Ключевые события с источниками, рекорды, первые полёты и ввод в эксплуатацию машин из каталога, авиационные происшествия. События связаны с карточками машин, конструкторов и заводов.</p>
  <details class="filters"${innerWidth>700?' open':''}><summary>Фильтры${KT||KE||KC?' (выбраны)':''}</summary>
  <p class="small mute">Тип события</p><div class="chips kdec">${KTY.map(t=>chip('kt',t[0],t[1],KT)).join('')}</div>
  <p class="small mute">Эпоха</p><div class="chips kdec">${ERAS.map(e=>chip('ke',e[0],e[1],KE)).join('')}</div>
  <div class="ksel"><label>Страна <select id="kc"><option value="">Все страны</option>${cs.map(c=>`<option${c===KC?' selected':''}>${esc(c)}</option>`).join('')}</select></label>${KT||KE||KC?'<button class="btn" data-kreset="1">Сбросить</button>':''}</div>
  </details>
  <p class="small mute">Найдено записей: ${fmtN(cnt)}. Ключевые события (${ENC.d.ev.length}) отобраны вручную, у каждого указан источник. Первые полёты и ввод в эксплуатацию — по Викиданным для массовых (от 300 построенных), отечественных машин и машин со статьёй в Википедии. Происшествия — по Викиданным, ${fmtN((ENC.d.acc||[]).length)} случаев со статьёй в Русской Википедии.</p>
  ${years.length?`<ul class="ktl">${years.map(y=>{const it=items[y];it.ff.sort((a,b)=>(b.s?1:0)-(a.s?1:0)||(b.b||0)-(a.b||0));it.sv.sort((a,b)=>(b.b||0)-(a.b||0));
    const ln=o=>`<a href="#e-${o.id}"${o.s?' class="cls"':''}>${esc(o.n)}</a>`;
    return `<li><span class="ky">${y}</span><div>${it.ev.length?`<ul class="evl">${it.ev.map(evli).join('')}</ul>`:''}${it.ff.length?`<p class="kff"><span class="mute small">Первый полёт:</span> ${it.ff.map(ln).join(', ')}</p>`:''}${it.sv.length?`<p class="kff"><span class="mute small">Начало эксплуатации:</span> ${it.sv.map(ln).join(', ')}</p>`:''}${it.ac.length?`<details class="kac"${KT==='acc'?' open':''}><summary>Авиационные происшествия: ${it.ac.length}</summary><ul class="evl acl">${it.ac.map(x=>accli(x,true)).join('')}</ul></details>`:''}</div></li>`}).join('')}</ul>`:'<p class="mute">Нет событий для выбранных фильтров.</p>'}
  </div></section>`;
}
document.addEventListener('change',e=>{if(e.target.id==='kc'&&document.querySelector('.ktl,#kc')){KC=e.target.value;document.getElementById('app').innerHTML=khron()}});
document.addEventListener('click',e=>{
  const kt=e.target.closest('[data-kt]'); if(kt&&document.getElementById('kc')){KT=kt.dataset.kt;document.getElementById('app').innerHTML=khron();return}
  if(e.target.closest('[data-kreset]')){KT='';KE='';KC='';document.getElementById('app').innerHTML=khron();return}
  const ke=e.target.closest('[data-ke]'); if(ke&&document.getElementById('kc')){KE=ke.dataset.ke;document.getElementById('app').innerHTML=khron();return}
  const se=e.target.closest('[data-setec]'); if(se){CF.t='e';CF.ec=se.dataset.setec;CF.r='';CF.k='';CF.dec='';CF.q='';CF.page=1}
  const r=e.target.closest('[data-setr]'); if(r){CF.t=TSLUG[r.getAttribute('href').slice(9)]||'';CF.r=r.dataset.setr;CF.k='';CF.dec='';CF.q='';CF.page=1}
});


// ---------- подборки по эпохам и технологиям ----------
const engT=o=>(o.g||[]).map(g=>E(g)&&E(g).ec).filter(Boolean).concat(o.gt?[o.gt]:[]);
const AIR=o=>o.t==='a'||o.t==='h'||o.t==='g';
const COLL=[
 ['pionery','Пионеры авиации','Самолёты, впервые поднявшиеся в воздух до 1914 года.',o=>o.t==='a'&&o.y&&o.y<1914,'y'],
 ['pervaya-mirovaya','Авиация Первой мировой','Машины с первым полётом в 1914–1918 годах.',o=>AIR(o)&&o.y>=1914&&o.y<=1918,'y'],
 ['mezhvoennye','Между войнами','Машины 1919–1938 годов: металлические монопланы, рекордные перелёты, первые авиалинии.',o=>AIR(o)&&o.y>=1919&&o.y<=1938,'pop'],
 ['vtoraya-mirovaya','Вторая мировая','Машины с первым полётом в 1939–1945 годах.',o=>AIR(o)&&o.y>=1939&&o.y<=1945,'pop'],
 ['pervye-reaktivnye','Первые реактивные','Самолёты с турбореактивными двигателями, поднявшиеся до 1952 года.',o=>o.t==='a'&&o.y&&o.y<1952&&engT(o).some(c=>c==='trd'||c==='trdf'),'y'],
 ['sverkhzvukovye','Сверхзвуковые','Максимальная скорость по Викиданным больше 1235 км/ч (скорость звука у земли).',o=>AIR(o)&&o.sp&&o.sp[3]>343,'spd'],
 ['turbovintovye','Турбовинтовые','Самолёты с турбовинтовыми двигателями.',o=>o.t==='a'&&engT(o).includes('tvd'),'pop'],
 ['reaktivnye-passazhirskie','Реактивные пассажирские','Пассажирские самолёты с ТРД и ТРДД.',o=>o.t==='a'&&(o.r||[]).includes('pas')&&engT(o).some(c=>c==='trd'||c==='trdd'),'y'],
 ['sovetskie-passazhirskie','Советские пассажирские','Пассажирские самолёты СССР.',o=>o.t==='a'&&o.k==='СССР'&&(o.r||[]).includes('pas'),'y'],
 ['gidrosamolety','Гидросамолёты и амфибии','Машины, которые взлетают с воды.',o=>AIR(o)&&(o.r||[]).includes('gidro'),'y'],
 ['vertolety-kamova','Вертолёты соосной схемы','Вертолёты ОКБ Камова: два несущих винта на одной оси, без хвостового винта.',o=>o.t==='h'&&/^Ка-/.test(o.n),'y'],
 ['tyazhelye','Самые тяжёлые','Наибольшая масса по Викиданным — от 100 тонн.',o=>AIR(o)&&o.sp&&o.sp[4]>=1e5,'mass'],
 ['massovye','Самые массовые','Построено больше 5000 экземпляров.',o=>AIR(o)&&o.b>=5000,'b'],
 ['bespilotnye','Беспилотные','Беспилотные летательные аппараты.',o=>AIR(o)&&(o.r||[]).includes('bpla'),'y'],
 ['dvigateli-porshnevye','Поршневые двигатели','Авиационные поршневые двигатели.',o=>o.t==='e'&&o.ec==='pd','pop'],
 ['dvigateli-reaktivnye','Реактивные двигатели','ТРД, ТРДФ и ТРДД.',o=>o.t==='e'&&['trd','trdf','trdd'].includes(o.ec),'pop'],
 ['dvigateli-raketnye','Ракетные двигатели','ЖРД и другие ракетные двигатели.',o=>o.t==='e'&&o.ec==='rd','y'],
];
const csort={y:(a,b)=>(a.y||9999)-(b.y||9999),spd:(a,b)=>b.sp[3]-a.sp[3],mass:(a,b)=>b.sp[4]-a.sp[4],b:(a,b)=>b.b-a.b,pop:(a,b)=>(b.s?1e9:0)+(b.w?1e7:0)+(b.b||0)-((a.s?1e9:0)+(a.w?1e7:0)+(a.b||0))};
const cl=c=>ENC.d.list.filter(c[3]).sort(csort[c[4]]);
function podborki(){
  return `<section class="band"><div class="wrap">${crumbs([null,'Подборки'])}<h1>Подборки по эпохам и технологиям</h1>
  <p class="lead">Готовые списки из каталога: по эпохам, типам двигателей и рекордным характеристикам. Состав подборок собирается автоматически по данным карточек и пополняется вместе с каталогом.</p>
  <div class="tiles etiles">${COLL.map(c=>`<a class="tile" href="#podborka-${c[0]}"><span class="n">${fmtN(cl(c).length)}</span><h3>${esc(c[1])}</h3><p class="small mute">${esc(c[2])}</p></a>`).join('')}</div></div></section>`;
}
function podborka(id){
  const c=COLL.find(x=>x[0]===id);if(!c)return `<section class="band"><div class="wrap">${crumbs(['#podborki','Подборки'])}<h1>Не найдено</h1></div></section>`;
  const L=cl(c);
  return `<section class="band"><div class="wrap">${crumbs(['#podborki','Подборки'],[null,c[1]])}<h1>${esc(c[1])}</h1><p class="lead">${esc(c[2])}</p>
  <p class="small mute">В подборке ${fmtN(L.length)} ${pl(L.length,'запись','записи','записей')}. Отбор — по данным Викиданных в карточках; если у машины не указаны двигатель, назначение или характеристики, она в подборку не попадёт.</p>
  <div class="egrid">${L.slice(0,240).map(ecard).join('')}</div>${L.length>240?`<p class="small mute">Показаны первые 240.</p>`:''}</div></section>`;
}

// ---------- тематические страницы истории ----------
const TEMY=[
 ['rannie','ran','Ранние эксперименты','От схем Кейли и планёров Лилиенталя до первых управляемых полётов, гидросамолётов и многомоторных машин.',
  'Здесь собраны опыты до 1914 года: схемы и модели, подскоки паровых аппаратов, управляемые полёты братьев Райт и первые рекорды. Одни события надёжно задокументированы, другие известны по воспоминаниям участников, и такие помечены «спорно».',
  o=>(o.t==='a'||o.t==='g'||o.t==='h')&&o.y&&o.y<1914],
 ['grazhdanskaya','grazh','Массовая гражданская авиация','Первые авиалинии, авиалайнеры, турбовинтовые и реактивные пассажирские самолёты, широкофюзеляжные и композитные машины.',
  'Путь от летающей лодки с одним пассажиром до лайнеров на сотни мест: первые полёты основных пассажирских самолётов, начало регулярных рейсов и технические вехи. Отдельно показаны советские и российские машины.',
  o=>o.t==='a'&&(o.r||[]).includes('pas')],
 ['vertolety','vert','Развитие вертолётов','От первых подскоков 1907 года и автожиров до классической схемы Сикорского, газотурбинных и сверхтяжёлых вертолётов.',
  'Вертолёту понадобилось почти сорок лет, чтобы перейти от подскоков на привязи к серийным машинам. Главные шаги: автомат перекоса, автожир, схема с рулевым винтом, газотурбинный двигатель. Рекорды подтверждены источниками, неофициальные отмечены в тексте.',
  o=>o.t==='h'],
 ['planerizm','plan','Планеризм','Балансирные планёры Лилиенталя, планёры Райтов, состязания на Вассеркуппе и в Коктебеле, учебные и стеклопластиковые планёры.',
  'Планёр был лабораторией авиации: на нём отрабатывали управление и аэродинамику. Позже планеризм стал спортом и школой конструкторов и лётчиков.',
  o=>o.t==='g'],
 ['dvigateli','dvig','Авиационные двигатели','Ротативные моторы, первые турбореактивные двигатели Уиттла и фон Охайна, серийные ТРД, двухконтурные и современные двигатели.',
  'Возможности самолёта во многом определял двигатель. Здесь собраны вехи от поршневых моторов до турбореактивных и двухконтурных двигателей с большой степенью двухконтурности. У каждой вехи есть источник; характеристики конкретных двигателей смотрите в их карточках.',
  o=>o.t==='e'],
];
const temaEv=k=>ENC.d.ev.filter(ev=>(ev.th||[]).includes(k)).sort((a,b)=>a.d.localeCompare(b.d));
function temy(){
  return `<section class="band"><div class="wrap">${crumbs(['#khronologiya','Хронология'],[null,'Темы истории'])}<h1>Темы истории авиации</h1>
  <p class="lead">Тематические страницы: события с датами и источниками, связанные машины, двигатели, конструкторы, производители и музеи.</p>
  <div class="tiles etiles">${TEMY.map(t=>`<a class="tile" href="#tema-${t[0]}"><span class="n">${PLW(temaEv(t[1]).length,'событие','события','событий')}</span><h3>${esc(t[2])}</h3><p class="small mute">${esc(t[3])}</p></a>`).join('')}</div></div></section>`;
}
function tema(slug){
  const t=TEMY.find(x=>x[0]===slug);if(!t)return `<section class="band"><div class="wrap">${crumbs(['#temy','Темы истории'])}<h1>Не найдено</h1></div></section>`;
  const EV=temaEv(t[1]);
  const pop=(a,b)=>(b.s?1e9:0)+(b.ar?1e8:0)+(b.w?1e7:0)+(b.b||0)-((a.s?1e9:0)+(a.ar?1e8:0)+(a.w?1e7:0)+(a.b||0));
  const evIds=new Set(EV.flatMap(ev=>ev.a));
  const evObjs=[...evIds].map(E).filter(Boolean);
  const mach=[...new Set([...evObjs.filter(o=>'ahge'.includes(o.t)),...ENC.d.list.filter(t[5]).sort(pop).slice(0,24)])].slice(0,36);
  const ppl=evObjs.filter(o=>o.t==='p');
  const orgs=[...new Set([...evObjs.filter(o=>o.t==='o'),...mach.flatMap(o=>(o.m||[]).slice(0,1)).map(E).filter(o=>o&&o.t==='o')])];
  const dsg=[...new Set(mach.flatMap(o=>(o.d||[]).slice(0,2)).map(E).filter(o=>o&&o.t==='p'&&!ppl.includes(o)))];
  const mus={};mach.concat(ENC.d.list.filter(t[5])).forEach(o=>(o.mu||[]).forEach(m=>{(mus[m[0]]=mus[m[0]]||new Set()).add(o.id)}));
  const MU=Object.entries(mus).map(([m,s])=>[E(m),s.size]).filter(x=>x[0]).sort((a,b)=>b[1]-a[1]).slice(0,12);
  const src=[...new Set(EV.flatMap(ev=>ev.src))];
  const nAll=ENC.d.list.filter(t[5]).length;
  const others=TEMY.filter(x=>x!==t).map(x=>`<a href="#tema-${x[0]}">${esc(x[2])}</a>`).join(' · ');
  return `<section class="band"><div class="wrap">${crumbs(['#temy','Темы истории'],[null,t[2]])}<h1>${esc(t[2])}</h1>
  <p class="lead">${esc(t[4])}</p>
  <div class="two"><div>
  <h2>События</h2><p class="small mute">${EV.length} ${pl(EV.length,'событие','события','событий')}</p>
  <ul class="evl">${EV.map(evli).join('')}</ul>
  </div><aside>
  ${ppl.length?`<div class="aside esrc"><h3>Люди в событиях темы</h3><p>${ppl.map(o=>link(o.id)).join(', ')}</p></div>`:''}
  ${dsg.length?`<div class="aside esrc"><h3>Конструкторы машин темы</h3><p>${dsg.slice(0,30).map(o=>link(o.id)).join(', ')}</p></div>`:''}
  ${orgs.length?`<div class="aside esrc"><h3>Производители и ОКБ</h3><p>${orgs.slice(0,30).map(o=>link(o.id)).join(', ')}</p></div>`:''}
  ${MU.length?`<div class="aside esrc"><h3>Где увидеть</h3><ul class="mul">${MU.map(([m,n])=>`<li>${link(m.id)} <span class="mute small">· ${n} ${pl(n,'экспонат','экспоната','экспонатов')} темы</span></li>`).join('')}</ul></div>`:''}
  <div class="aside esrc"><h3>Источники событий</h3><ul class="small">${src.map(s=>`<li>${evsrc(s)}</li>`).join('')}</ul><p class="small mute">Тексты событий написаны редакцией по этим статьям. Даты первых полётов сверены с Викиданными.</p></div>
  </aside></div>
  <h2>Машины и двигатели темы</h2><p class="small mute">Сначала машины из событий, затем самые известные по каталогу. Всего в каталоге по теме: ${fmtN(nAll)}.</p>
  <div class="egrid">${mach.map(ecard).join('')}</div>
  <p class="small">Другие темы: ${others}. <a href="#khronologiya">Полная хронология →</a></p>
  </div></section>`;
}
// ---------- сравнение характеристик ----------
const canCmp=o=>(AIR(o)&&o.sp)||(o.t==='e'&&o.es);
let CMP=[];
const cmpAdd=id=>[...new Set([...CMP.filter(x=>x!==id),id])].slice(-4).join('-');
const CROW={air:[['Первый полёт',o=>o.y,v=>v,0],['Построено',o=>o.b,v=>fmtN(v)+' экз.',1],['Размах крыла',o=>o.sp&&o.sp[0],v=>fmtN(+v.toFixed(1))+' м',1],['Длина',o=>o.sp&&o.sp[1],v=>fmtN(+v.toFixed(1))+' м',1],['Высота',o=>o.sp&&o.sp[2],v=>fmtN(+v.toFixed(1))+' м',1],['Макс. скорость',o=>o.sp&&o.sp[3],v=>fmtN(Math.round(v*3.6))+' км/ч',1],['Масса (наибольшая)',o=>o.sp&&o.sp[4],v=>fmtN(Math.round(v))+' кг',1],['Дальность',o=>o.sp&&o.sp[5],v=>fmtN(Math.round(v/1000))+' км',1]],
 eng:[['Тип',o=>o.ec&&ECL[o.ec],v=>esc(v),0],['Год',o=>o.y,v=>v,0],['Тяга',o=>o.es&&o.es[0],v=>`${fmtN(+(v/1000).toFixed(1))} кН (${fmtN(Math.round(v/N2KGF))} кгс)`,1],['Мощность',o=>o.es&&o.es[1],v=>`${fmtN(Math.round(v/1000))} кВт (${fmtN(Math.round(v/HPW))} л. с.)`,1],['Масса',o=>o.es&&o.es[2],v=>fmtN(Math.round(v))+' кг',1],['Длина',o=>o.es&&o.es[3],v=>fmtN(+v.toFixed(2))+' м',1],['Диаметр',o=>o.es&&o.es[4],v=>fmtN(+v.toFixed(2))+' м',1]]};
function sravnenie(arg){
  CMP=(arg||'').split('-').filter(id=>E(id)&&canCmp(E(id))).slice(0,4);
  const L=CMP.map(E), kind=L.length&&L[0].t==='e'?'eng':'air';
  const rows=CROW[kind].map(([lab,get,fmt,bar])=>{const vals=L.map(get);if(vals.every(v=>v==null))return '';const mx=Math.max(...vals.filter(v=>typeof v==='number'));
    return `<tr><th>${lab}</th>${vals.map(v=>`<td>${v==null?'<span class="mute">нет данных</span>':fmt(v)}${bar&&typeof v==='number'&&mx>0?`<span class="cbar"><i style="width:${Math.max(3,v/mx*100).toFixed(0)}%"></i></span>`:''}</td>`).join('')}</tr>`}).join('');
  const rm=id=>CMP.filter(x=>x!==id).join('-');
  const table=L.length?`<div class="ctw"><table class="ctab"><thead><tr><th></th>${L.map(o=>`<th><a href="#e-${o.id}">${esc(o.n)}</a><br><a class="small" href="#enc-sravnenie-${rm(o.id)}">убрать</a></th>`).join('')}</tr></thead><tbody>${rows}</tbody></table></div>
   <p class="small mute">Значения — из Викиданных (CC0), пересчитаны в единицы СИ; для старых справочников рядом даны кгс и л. с. Если у машины несколько модификаций, показано наибольшее значение, поэтому сравнивайте с оглядкой на модификацию. Полоска показывает долю от наибольшего значения в строке.</p>`:'<p class="mute">Пока ничего не выбрано. Найдите машину или двигатель ниже, или откройте карточку и нажмите «Сравнить с другими».</p>';
  return `<section class="band"><div class="wrap">${crumbs([null,'Сравнение'])}<h1>Сравнение характеристик</h1>
  <p class="lead">До четырёх машин или двигателей рядом: размеры, скорость, масса, дальность, тяга и мощность с единицами измерения.</p>${table}
  ${L.length<4?`<div class="kbar"><input id="cq" type="search" placeholder="${kind==='eng'&&L.length?'Добавить двигатель: АЛ-31Ф, Д-30…':'Добавить: Ту-154, Boeing 747, МиГ-21…'}" aria-label="Добавить к сравнению" autocomplete="off"></div><div id="cres" class="chips"></div>`:''}
  </div></section>`;
}
function bindCmp(){
  const i=document.getElementById('cq');if(!i)return;
  const kind=CMP.length?(E(CMP[0]).t==='e'?'e':'air'):null;
  i.addEventListener('input',()=>{const q=norm(i.value);const r=document.getElementById('cres');if(q.length<2){r.innerHTML='';return}
    const L=ENC.d.list.filter(o=>canCmp(o)&&!CMP.includes(o.id)&&(!kind||(kind==='e'?o.t==='e':AIR(o)))&&o.key.includes(q)).sort((a,b)=>norm(b.n).startsWith(q)-norm(a.n).startsWith(q)||(b.b||0)-(a.b||0)).slice(0,10);
    r.innerHTML=L.length?L.map(o=>`<a class="chip" href="#enc-sravnenie-${[...CMP,o.id].join('-')}">${esc(o.n)}${o.y?` <span class="cn">${o.y}</span>`:''}</a>`).join(''):'<span class="mute small">Не нашлось машин с характеристиками для сравнения.</span>'});
}

// ---------- источники и лицензии ----------
function about(){
  return `<section class="band"><div class="wrap">${crumbs([null,'Источники и лицензии'])}
  <h1>Источники и лицензии</h1>
  <div class="two"><div>
  <h2>Откуда берутся данные</h2>
  <p><b>Викиданные</b> — открытая база структурированных данных фонда Викимедиа. Из неё взяты названия, годы первого полёта и эксплуатации, число построенных машин, страна, изготовители, конструкторы, двигатели, связи «семейство — модификация» и «создан на основе». Данные Викиданных распространяются по лицензии CC0 (общественное достояние). У каждой карточки есть ссылка на запись-источник.</p>
  <p><b>Русская Википедия</b> — вступления статей приведены дословно, с названием статьи и ссылкой на неё. Лицензия CC BY-SA 4.0: авторы — участники Википедии; при повторном использовании нужно указать источник и сохранить лицензию.</p>
  <p><b>Викисклад</b> — у записей указан файл фотографии с автором и лицензией из метаданных файла (у некоторых файлов автор в метаданных не указан). Точные условия — на странице файла. В сам сайт снимки из каталога пока не встроены.</p>
  <p><b>Собственные материалы самолётного класса</b> — описания, 3D-модели, чертежи и фотографии 13 машин класса. Источники по каждой машине — на её странице. Модели по описаниям (например, самолёт Можайского) помечены отдельно от документальных фактов.</p>
  <h2>Как помечаются спорные сведения</h2>
  <p>Если источники расходятся, событие помечено меткой <span class="disp">спорно</span>, а в тексте сказано, в чём расхождение. Страна, определённая не напрямую, а по стране изготовителя, подписана «по стране изготовителя». Автоматическая сводка в начале карточки строится только из полей Викиданных.</p>
  <h2>Что взято у аналогов</h2>
  <ul>
   <li><b>Музейные онлайн-каталоги</b> (например, коллекция Национального музея авиации и космонавтики США): поиск с фильтрами по типу, стране и периоду, отдельная карточка на каждый предмет со ссылкой на источник и правами на изображение.</li>
   <li><b>Авиационные энциклопедии</b> («Уголок неба» airwar.ru, Википедия): навигация по странам и конструкторским бюро, единая структура статьи — история, конструкция, модификации, характеристики, — хронология по годам.</li>
   <li><b>Викиданные</b>: связи между записями в обе стороны — от двигателя к машинам, от конструктора к его машинам, от семейства к модификациям.</li>
   <li><b>Музейные экспозиции</b> (Монино, Вадим Задорожный и др.): раздел музеев с местом и координатами — чтобы знать, где машину можно увидеть вживую.</li>
  </ul>
  <h2>Как пополняется каталог</h2>
  <p>Каталог собирается скриптом из выгрузки Викиданных и Википедии, затем к нему добавляются собственные материалы класса. Повторная выгрузка обновит записи и добавит новые. Скрипт сборки и исходные выгрузки хранятся вместе с проектом сайта.</p>
  </div><aside class="aside"><h3>Лицензии кратко</h3><ul class="small">
   <li>Факты из Викиданных — <a href="https://creativecommons.org/publicdomain/zero/1.0/deed.ru" target="_blank" rel="noopener">CC0</a></li>
   <li>Тексты Википедии — <a href="https://creativecommons.org/licenses/by-sa/4.0/deed.ru" target="_blank" rel="noopener">CC BY-SA 4.0</a></li>
   <li>Фото Викисклада — по лицензии конкретного файла</li>
   <li>Материалы класса — авторы проекта; источники на страницах машин</li></ul>
   <p class="small mute">Версия данных: 6 декабря 2026.</p></aside></div>
  </div></section>`;
}
// ---------- сквозная история авиации по эпохам ----------
const HERAS=[
 ['do-1903','До первого самолёта',0,1902,'Воздушные шары, схемы и планёры','Первыми в воздух поднялись аэростаты. В XIX веке Джордж Кейли описал схему самолёта с неподвижным крылом, а Отто Лилиенталь совершил сотни полётов на балансирных планёрах. Паровые аппараты, в том числе самолёт А. Ф. Можайского, отрывались от земли лишь на разбеге или подскоке. Не хватало лёгкого двигателя и понимания, как управлять машиной в воздухе.'],
 ['pionery','Пионеры авиации',1903,1913,'Первые управляемые полёты','В 1903 году братья Райт выполнили управляемые полёты на самолёте с двигателем. За следующие десять лет появились гидросамолёт, первые рекорды скорости и дальности, перелёты через Ла-Манш и многомоторные машины, такие как «Русский витязь» и «Илья Муромец» И. И. Сикорского.'],
 ['pervaya-mirovaya','Первая мировая война',1914,1918,'Авиация становится оружием','За четыре года самолёт прошёл путь от разведчика до истребителя и бомбардировщика. Появились синхронизаторы стрельбы через винт, цельнометаллические конструкции и серийное производство тысячами машин. Росла мощность моторов, а лётчиков стали готовить массово.'],
 ['mezhvoennye','Между войнами',1919,1938,'Авиалинии, рекорды и металлические монопланы','После войны открылись первые регулярные авиалинии, в том числе советские. Рекордные перелёты через океаны и полюс показали дальность самолётов. К середине 1930-х годов основной схемой стал цельнометаллический моноплан с убирающимся шасси, как Douglas DC-3. Автожиры подготовили почву для вертолётов.'],
 ['vtoraya-mirovaya','Вторая мировая война',1939,1945,'Массовое производство и первые реактивные самолёты','Самолётов строили десятками тысяч. Штурмовик Ил-2 стал одним из самых массовых боевых самолётов в истории. В эти же годы поднялись в воздух первые самолёты с турбореактивными двигателями, а вертолёт Сикорского с одним несущим и рулевым винтом пошёл в серию.'],
 ['reaktivnaya','Реактивная эпоха',1946,1969,'Звуковой барьер, реактивные лайнеры и вертолёты с турбинами','В 1947 году самолёт впервые превысил скорость звука. Пассажирские перевозки перешли на реактивные лайнеры: Comet, Ту-104, Boeing 707. Вертолёты получили газотурбинные двигатели. В конце 1960-х годов взлетели широкофюзеляжный Boeing 747 и сверхзвуковые Ту-144 и «Конкорд».'],
 ['1970-1991','1970–1991',1970,1991,'Широкофюзеляжные лайнеры и электродистанционное управление','Широкофюзеляжные самолёты сделали перелёты массовыми. Появились электродистанционные системы управления, двигатели с большой степенью двухконтурности и самые большие транспортные самолёты Ан-124 и Ан-225. В конце периода началось широкое применение композитов.'],
 ['1992-2009','1992–2009',1992,2009,'Цифровые технологии и пятое поколение','Самолёты стали проектировать целиком в компьютере. Поднялись в воздух истребители пятого поколения F-22 и F-35, вышли на линии Airbus A380 и Boeing 777. Сверхзвуковые пассажирские рейсы прекратились в 2003 году.'],
 ['nashi-dni','С 2010 года до наших дней',2010,9999,'Композиты, экономичные двигатели и новые схемы','Лайнеры Boeing 787 и Airbus A350 в основном сделаны из композитов. Российские МС-21 и Ил-114-300 летают с отечественными двигателями ПД-14 и ТВ7-117СТ-01. Вертолёт впервые поднялся в воздух на другой планете, а экспериментальные самолёты ищут путь к тихому сверхзвуковому полёту.'],
];
const RUK=['Российская империя','РСФСР','СССР','Россия'];
let HS=[],HP='',HK='';  // HS: выбранные страны (несколько сразу); пусто = весь мир
const HCN=[['ru','Россия и СССР',null],['США','США'],['Великобритания','Великобритания'],['Германия','Германия'],['Франция','Франция'],['Япония','Япония'],['Италия','Италия'],['Китай','Китай'],['dr','Другие страны']];
const HMAIN=['США','Великобритания','Германия','Франция','Япония','Италия','Китай'];
const HCOL={ru:'var(--red)','США':'#3c6fb0','Великобритания':'#5f8f4a','Германия':'#8a7550','Франция':'#7d5ba6','Япония':'#c08a2c','Италия':'#3e9a9a','Китай':'#b5566b',dr:'color-mix(in srgb,var(--ink) 40%,transparent)'};
const MILR=['ist','bom','sht','raz','mnog'],CIVR=['pas','ona'];
const hgrp=k=>RUK.includes(k)?'ru':HMAIN.includes(k)?k:'dr';
function oPur(o){const r=o.r||[];if(r.some(x=>MILR.includes(x)))return 'mil';if(r.some(x=>CIVR.includes(x)))return 'civ';return ''}
function ePur(e){if((e.th||[]).includes('grazh'))return 'civ';const p=e.a.map(E).filter(o=>o&&'ahg'.includes(o.t)).map(oPur);if(p.includes('mil'))return 'mil';if(p.includes('civ'))return 'civ';return ''}
function evOrgs(ev){const r=new Set();ev.a.forEach(id=>{const o=E(id);if(!o)return;if(o.t==='o')r.add(o.id);(o.m||[]).forEach(x=>r.add(x));(o.d||[]).forEach(x=>{const d=E(x);if(d&&d.t==='o')r.add(x)})});return r}
function oOrgs(o){return new Set([...(o.m||[]),...(o.d||[]).filter(x=>{const d=E(x);return d&&d.t==='o'})])}
function hsC(k){if(!HS.length)return true;return HS.some(s=>s==='ru'?RUK.includes(k):s==='dr'?(!!k&&hgrp(k)==='dr'):k===s)}
function hsOK(k,orgs,pur){if(!hsC(k))return false;if(HK&&!orgs.has(HK))return false;if(HP&&pur!==HP)return false;return true}
const oOK=o=>hsOK(o.k,oOrgs(o),oPur(o)), eOK=e=>hsOK(e.k,evOrgs(e),ePur(e))||(!HS.length&&!HK&&!HP);
function histChart(){
  const AL=ENC.d.list.filter(o=>'ahg'.includes(o.t)&&o.y>=1900&&o.y<=2025&&oOK(o));
  const G=HS.length?['ru',...HMAIN,'dr'].filter(g=>HS.includes(g)):['ru',...HMAIN,'dr'];const cnt={};AL.forEach(o=>{const g=hgrp(o.k);(cnt[o.y]=cnt[o.y]||{})[g]=(cnt[o.y][g]||0)+1});
  const Y0=1900,Y1=2025,W=1000,H=260,PL=44,PB=34,PT=14,bw=(W-PL-10)/(Y1-Y0+1);let mx=1;for(let y=Y0;y<=Y1;y++)mx=Math.max(mx,Object.values(cnt[y]||{}).reduce((a,b)=>a+b,0));
  const st=mx<=5?1:mx<=10?2:mx<=25?5:mx<=50?10:20;const top=Math.ceil(mx/st)*st;const sy=v=>(H-PB-PT)*v/top;
  let grid='';for(let v=0;v<=top;v+=st){const y=H-PB-sy(v);grid+=`<line x1="${PL}" x2="${W-6}" y1="${y}" y2="${y}" class="hgl"/><text x="${PL-6}" y="${y+4}" class="hyt">${v}</text>`}
  let bars='';
  for(let y=Y0;y<=Y1;y++){const c=cnt[y];if(!c)continue;const x=PL+(y-Y0)*bw;let acc=0,rs='';const tot=Object.values(c).reduce((a,b)=>a+b,0);
    G.forEach(g=>{const v=c[g]||0;if(!v)return;rs+=`<rect x="${x}" y="${H-PB-sy(acc+v)}" width="${Math.max(1,bw-1)}" height="${sy(v)}" style="fill:${HCOL[g]||HCOL.dr}"/>`;acc+=v});
    const tip=G.filter(g=>c[g]).map(g=>`${(HCN.find(h=>h[0]===g)||[0,g])[1]}: ${c[g]}`).join(', ');
    bars+=`<g class="hcb" data-hy="${y}" tabindex="0" aria-label="${y}: ${tot} первых полётов">${rs}<rect x="${x}" y="${PT}" width="${bw}" height="${H-PB-PT}" fill="transparent"/><title>${y}: ${tot} (${tip})</title></g>`}
  let lx=-99;const eras=HERAS.filter(h=>h[3]>=Y0).map(h=>{const x0=PL+(Math.max(h[2],Y0)-Y0)*bw;const t=x0-lx>34?`<text x="${x0}" y="${H-PB+16}" class="het">${h[2]>=Y0?h[2]:Y0}</text>`:'';if(t)lx=x0;return `<line x1="${x0}" y1="${PT}" x2="${x0}" y2="${H-PB}" class="hel"/>${t}`}).join('');
  const axes=`<line x1="${PL}" y1="${H-PB}" x2="${W-6}" y2="${H-PB}" class="hax"/><text x="12" y="${(H-PB+PT)/2}" class="hyl" transform="rotate(-90 12 ${(H-PB+PT)/2})">машин в год</text><text x="${W-8}" y="${H-4}" class="hxl">год первого полёта</text>`;
  const leg=G.map(g=>`<span class="lg" style="background:${HCOL[g]||HCOL.dr}"></span>${(HCN.find(h=>h[0]===g)||[0,g])[1]}`).join(' ');
  return `<figure class="hchart"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Первые полёты машин из каталога по годам">${grid}${eras}${bars}${axes}</svg><figcaption>${leg}<br>Сколько машин из каталога впервые поднялось в воздух в каждом году${HP==='mil'?' (военные)':HP==='civ'?' (гражданские)':''}${HK&&E(HK)?' · '+esc(E(HK).n):''}. Нажмите на столбик (или наведите на него указатель), чтобы увидеть числа и открыть события этого года.<br><span class="small">Как считали: каждая запись каталога учтена один раз, в году первого полёта. Модификация считается отдельно, только если у неё в каталоге своя запись. Машины без известного года первого полёта не учтены. СССР и Россия показаны одним цветом; совместные проекты отнесены к стране, указанной в карточке каталога. Каталог собран из открытых данных Wikidata и неполон, поэтому график показывает тенденцию, а не точную статистику.</span></figcaption><div class="hyear" id="hyear" hidden></div></figure>`}
function hyear(y){const el=document.getElementById('hyear');if(!el)return;const ev=ENC.d.ev.filter(e=>+e.d.slice(0,4)===y&&eOK(e));
  const ff=ENC.d.list.filter(o=>'ahg'.includes(o.t)&&o.y===y&&oOK(o)&&(o.s||o.ar||o.w||(o.b||0)>=50)).slice(0,30);
  el.hidden=false;el.innerHTML=`<h3>${y} год</h3>${ev.length?`<ul class="evl">${ev.map(evli).join('')}</ul>`:''}${ff.length?`<p><b>Первые полёты:</b> ${ff.map(o=>`<a href="#e-${o.id}">${esc(o.n)}</a>`).join(', ')}</p>`:''}${!ev.length&&!ff.length?'<p class="mute">Событий нет.</p>':''}`;el.classList.remove('hyin');void el.offsetWidth;el.classList.add('hyin')}
function istAv(){
  const pop=(a,b)=>(b.s?1e9:0)+(b.ar?1e8:0)+(b.w?1e7:0)+(b.b||0)-((a.s?1e9:0)+(a.ar?1e8:0)+(a.w?1e7:0)+(a.b||0));
  const EV=ENC.d.ev.slice().sort((a,b)=>a.d.localeCompare(b.d)).filter(eOK);
  const AL=ENC.d.list.filter(o=>'ahg'.includes(o.t)&&o.y&&oOK(o));
  const kbc={};ENC.d.list.filter(o=>'ahg'.includes(o.t)&&hsC(o.k)).forEach(o=>oOrgs(o).forEach(x=>kbc[x]=(kbc[x]||0)+1));
  const kbs=Object.entries(kbc).filter(x=>x[1]>=3&&E(x[0])&&(!HS.length||hsC(E(x[0]).k)||!E(x[0]).k)).sort((a,b)=>b[1]-a[1]).slice(0,40).map(x=>E(x[0])).sort((a,b)=>a.n.localeCompare(b.n,'ru'));
  const sc=(v,l)=>`<button class="chip${(v===''?!HS.length:HS.includes(v))?' on':''}" data-hs="${v}" aria-pressed="${v===''?!HS.length:HS.includes(v)}">${l}</button>`, sp=(v,l)=>`<button class="chip${HP===v?' on':''}" data-hp="${v}">${l}</button>`;
  const scope=`<div class="hscope"><span class="flab">Страны <small class="mute">можно выбрать несколько</small></span>${sc('','Весь мир')}${HCN.map(h=>sc(h[0],h[1])).join('')}</div><div class="hscope"><span class="flab">Авиация</span>${sp('','Вся')}${sp('mil','Военная')}${sp('civ','Гражданская')}<label class="hkb">КБ или фирма${HS.length?` (${HS.map(v=>esc((HCN.find(h=>h[0]===v)||[0,v])[1])).join(', ')})`:''} <select id="hkb"><option value="">любое</option>${kbs.map(o=>`<option value="${o.id}"${HK===o.id?' selected':''}>${esc(o.n)}</option>`).join('')}</select></label></div>`;
  const toc=HERAS.map(h=>`<a class="chip" href="#istoriya-aviatsii" data-hgo="${h[0]}">${esc(h[1])}</a>`).join('');
  const body=HERAS.map((h,i)=>{
    const ev=EV.filter(e=>{const y=+e.d.slice(0,4);return y>=h[2]&&y<=h[3]});
    const evIds=new Set(ev.flatMap(e=>e.a));
    const m=[...new Set([...[...evIds].map(E).filter(o=>o&&'ahg'.includes(o.t)&&o.y>=h[2]&&o.y<=h[3]&&oOK(o)),...AL.filter(o=>o.y>=h[2]&&o.y<=h[3]).sort(pop)])].slice(0,8);
    const per=h[3]>3000?`с ${h[2]} года`:h[2]?`${h[2]}–${h[3]}`:`до ${h[3]+1} года`;
    const nM=AL.filter(o=>o.y>=h[2]&&o.y<=h[3]).length;
    if((HS.length||HP||HK)&&!ev.length&&!m.length)return '';
    return `<section class="hera" id="hera-${h[0]}"><div class="hhead"><span class="hnum">${i+1}</span><div><span class="et">${per}</span><h2>${esc(h[1])}</h2><p class="small mute">${esc(h[4])}</p></div></div>
    <p class="lead">${esc(h[5])}</p>
    ${ev.length?`<ul class="evl">${ev.map(evli).join('')}</ul>`:''}
    ${m.length?`<h3>Самолёты и вертолёты этого периода</h3><div class="egrid">${m.map(ecard).join('')}</div>`:''}
    </section>`}).join('');
  return `<section class="band"><div class="wrap">${crumbs([null,'История авиации'])}
  <h1>История авиации: от первых опытов до наших дней</h1>${location.hash==='#istoriya'?`<p class="small"><a href="#samolety">Самолёты нашего класса</a> выделены в списках.</p>`:''}
  <p class="lead">Рассказ по периодам: что изменилось в каждом, главные события с датами и источниками и главные машины. Можно выбрать страну (Россия и СССР, США, Великобритания, Германия, Франция, Япония и другие), только военную или только гражданскую авиацию и историю одного КБ или фирмы.</p>
  ${scope}
  ${histChart()}
  <p class="small">Подробнее по темам: ${TEMY.map(x=>`<a href="#tema-${x[0]}">${esc(x[2])}</a>`).join(' · ')}.</p>
  <nav class="chips hnav" aria-label="Периоды">${toc}</nav>
  ${body||'<p class="note">Для этого выбора событий нет.</p>'}
  </div></section>`;
}
document.addEventListener('click',e=>{
  const hs=e.target.closest('[data-hs]');if(hs&&hs.closest('.hscope')){const v=hs.dataset.hs;HS=v===''?[]:HS.includes(v)?HS.filter(x=>x!==v):[...HS,v];HK='';const y=scrollY;document.getElementById('app').innerHTML=istAv();scrollTo(0,y);return}
  const hp=e.target.closest('[data-hp]');if(hp){HP=hp.dataset.hp;document.getElementById('app').innerHTML=istAv();return}
  const hb=e.target.closest('[data-hy]');if(hb){hyear(+hb.dataset.hy);return}
});
document.addEventListener('change',e=>{if(e.target.id==='hkb'){HK=e.target.value||'';document.getElementById('app').innerHTML=istAv()}});
document.addEventListener('keydown',e=>{if(e.key==='Enter'){const hb=e.target.closest&&e.target.closest('[data-hy]');if(hb)hyear(+hb.dataset.hy)}});
document.addEventListener('click',e=>{
  const g=e.target.closest('[data-hgo]');if(g){e.preventDefault();const t=document.getElementById('hera-'+g.dataset.hgo);if(t)t.scrollIntoView({behavior:'smooth',block:'start'});return}
  const k=e.target.closest('[data-hke]');if(k){KE=k.dataset.hke;KT='';KC=''}
});

// ---------- техника по странам ----------
const TRL={а:'a',б:'b',в:'v',г:'g',д:'d',е:'e',ё:'e',ж:'zh',з:'z',и:'i',й:'y',к:'k',л:'l',м:'m',н:'n',о:'o',п:'p',р:'r',с:'s',т:'t',у:'u',ф:'f',х:'kh',ц:'ts',ч:'ch',ш:'sh',щ:'sch',ъ:'',ы:'y',ь:'',э:'e',ю:'yu',я:'ya'};
const KSL=k=>k.toLowerCase().split('').map(c=>TRL[c]!==undefined?TRL[c]:/[a-z0-9]/.test(c)?c:'-').join('').replace(/-+/g,'-').replace(/^-|-$/g,'');
const KTOP=['Российская империя','СССР','Россия'];
const KTYPES=['a','h','g','e'];
const kStat=()=>{const M={};ENC.d.list.forEach(o=>{if(!o.k||!KTYPES.includes(o.t))return;const m=M[o.k]||(M[o.k]={k:o.k,n:0,t:{},y0:9999,y1:0,L:[]});m.n++;m.t[o.t]=(m.t[o.t]||0)+1;if(o.y&&o.y<=2030){m.y0=Math.min(m.y0,o.y);m.y1=Math.max(m.y1,o.y)}m.L.push(o)});return Object.values(M).sort((a,b)=>(KTOP.indexOf(b.k)>=0)-(KTOP.indexOf(a.k)>=0)||KTOP.indexOf(a.k)-KTOP.indexOf(b.k)||b.n-a.n)};
const kpop=(a,b)=>(b.s?1e9:0)+(b.ar?1e8:0)+(b.th?1e7:0)+(b.b||0)-((a.s?1e9:0)+(a.ar?1e8:0)+(a.th?1e7:0)+(a.b||0));
function strany(){
  const K=kStat(), big=K.filter(m=>m.n>=5), small=K.filter(m=>m.n<5);
  const card=m=>`<a class="kcard${KTOP.includes(m.k)?' kru':''}" href="#strana-${KSL(m.k)}"><span class="kn">${fmtN(m.n)}</span><h3>${esc(m.k)}</h3><span class="kt">${KTYPES.filter(t=>m.t[t]).map(t=>`${T[t][1]}: ${m.t[t]}`).join(' · ')}</span>${m.y1?`<span class="ky">${m.y0}–${m.y1}</span>`:''}<span class="kex">${m.L.slice().sort(kpop).slice(0,3).map(o=>esc(o.n)).join(', ')}</span></a>`;
  return `<section class="band"><div class="wrap">${crumbs([null,'Техника по странам'])}<h1>Техника по странам</h1>
  <p class="lead">Самолёты, вертолёты, планёры и двигатели из каталога, разложенные по странам-создателям. Отечественная техника — первой: Российская империя, СССР, Россия.</p>
  <div class="kgrid">${big.map(card).join('')}</div>
  ${small.length?`<h2 class="grph">Другие страны</h2><p>${small.map(m=>`<a href="#strana-${KSL(m.k)}">${esc(m.k)}</a> <span class="mute small">${m.n}</span>`).join(' · ')}</p>`:''}
  <p class="note">Страна — по данным Викиданных о стране происхождения машины. Для машин СССР, России и Российской империи страна указана по месту разработки.</p></div></section>`;
}
function strana(sl){
  const m=kStat().find(x=>KSL(x.k)===sl); if(!m) return `<section class="band"><div class="wrap">${crumbs(['#strany','Техника по странам'])}<h1>Страна не найдена</h1></div></section>`;
  const dec={};m.L.forEach(o=>{if(o.y&&o.y<=2030&&o.t!=="e"){const d=Math.floor(o.y/10)*10;dec[d]=(dec[d]||0)+1}});const DK=Object.keys(dec).sort(),mx=Math.max(1,...Object.values(dec));
  const ev=ENC.d.ev.filter(e=>e.k===m.k).sort((a,b)=>a.d.localeCompare(b.d));
  const org=ENC.d.list.filter(o=>o.t==='o'&&o.k===m.k&&o.made&&o.made.length).sort((a,b)=>b.made.length-a.made.length).slice(0,12);
  const sec=t=>{const L=m.L.filter(o=>o.t===t).sort(kpop);if(!L.length)return '';return `<h2 class="grph" id="k-${t}">${T[t][1]} <span class="mute">${L.length}</span></h2><div class="egrid sm">${L.slice(0,24).map(ecard).join('')}</div>${L.length>24?`<p><a class="btn" href="#katalog-${T[t][2]}" data-setk="${esc(m.k)}" data-sett="${t}">Все ${L.length} в каталоге →</a></p>`:''}`};
  return `<section class="band khero"><div class="wrap">${crumbs(['#strany','Техника по странам'],[null,m.k])}<h1>${esc(m.k)}</h1>
  <div class="ustats">${KTYPES.filter(t=>m.t[t]).map(t=>`<button type="button" data-kgo="${t}"><b>${fmtN(m.t[t])}</b><span>${T[t][1]}</span></button>`).join('')}${m.y1?`<div><b>${m.y0}–${m.y1}</b><span>годы первых полётов</span></div>`:''}</div></div></section>
  <section class="band"><div class="wrap">
  ${DK.length>1?`<h2 class="grph">По десятилетиям</h2><div class="kbars">${DK.map(d=>`<div><span class="kb" style="height:${Math.round(dec[d]/mx*100)}%"><i>${dec[d]}</i></span><small>${d}-е</small></div>`).join('')}</div>`:''}
  ${KTYPES.map(sec).join('')}
  ${org.length?`<h2 class="grph">ОКБ и заводы</h2><div class="egrid sm">${org.map(ecard).join('')}</div>`:''}
  ${ev.length?`<h2 class="grph">Ключевые события</h2><ul class="evl">${ev.map(evli).join('')}</ul>`:''}
  </div></section>`;
}
document.addEventListener('click',e=>{
  const k=e.target.closest('[data-setk]');if(k){CF.t=k.dataset.sett;CF.k=k.dataset.setk;CF.r='';CF.dec='';CF.ec='';CF.q='';CF.page=1}
  const g=e.target.closest('[data-kgo]');if(g){e.preventDefault();const t=document.getElementById('k-'+g.dataset.kgo);if(t)t.scrollIntoView({behavior:'smooth',block:'start'})}
});
})();

