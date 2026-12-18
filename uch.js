/* uch.js — «Учебник кафедры»: электронный учебник «Виртуальный кабинет конструкции самолётов»
   (cnit.ssau.ru, А. В. Соловов, О. Н. Корольков). Данные: uch.json (conv/uch-conv.py), картинки: img/kurs-uch-<глава>.json.
   Маршруты: #uchebnik — оглавление, #uchebnik-<глава> — оглавление главы, #uchebnik-<глава>-<страница> — страница. */
(()=>{
  let U=null, loading=null;
  const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const load=()=>loading||(loading=fetch('uch.json').then(r=>r.json()).then(d=>{U=d;return d}));
  const CRED='Электронный учебник кафедры «Виртуальный кабинет конструкции самолётов», учебный мультимедиа-комплекс Самарского университета (авторы А. В. Соловов, О. Н. Корольков). Перенесён с сайта cnit.ssau.ru без сокращений; рисунки и нумерация сохранены.';
  const find=h=>{const m=h.match(/^uchebnik(?:-([a-z]+)(?:-([a-z0-9-]+))?)?$/);if(!m)return null;return {ch:m[1],pg:m[2]}};
  const shell=(crumbs,h1,lead,body)=>`<section class="band"><div class="wrap"><div class="crumbs" style="color:var(--mute)">${crumbs}</div><h1>${h1}</h1>${lead?`<p class="lead">${lead}</p>`:''}${body}</div></section>`;
  const toc=(c,cur)=>`<nav class="utoc">${c.pages.map(p=>`<a href="#uchebnik-${p.id}" class="lv${Math.min(p.lv,3)}${p.id===cur?' on':''}"${p.id===cur?' aria-current="page"':''}>${p.n?`<span class="un">${esc(p.n)}</span>`:''}${esc(p.t)}</a>`).join('')}</nav>`;
  function index(){
    return shell(`<a href="#kurs">Конструкция</a> / Учебник кафедры`,'Учебник кафедры',
      'Классический электронный учебник «Виртуальный кабинет конструкции самолётов»: шесть разделов, '+U.reduce((s,c)=>s+c.pages.length,0)+' страниц с рисунками, разбором конструкции Ил-28, МиГ-15, Ту-154, Су-15, Як-25, A-20 «Бостон», «Супер Аэро» и вопросами для самопроверки.',
      `<div class="ugrid">${U.map((c,i)=>`<div class="ch rise in"><span class="pn">РАЗДЕЛ ${i+1}</span><h3><a href="#uchebnik-${c.d}">${esc(c.t)}</a></h3><p class="mute small">${c.pages.length} страниц · <a href="#kurs-${c.c}">глава курса →</a></p><ol>${c.pages.filter(p=>p.lv===0).slice(0,9).map(p=>`<li><a href="#uchebnik-${p.id}">${esc(p.t)}</a></li>`).join('')}</ol></div>`).join('')}</div><p class="note">${CRED}</p>`);
  }
  function chap(c){
    return shell(`<a href="#kurs">Конструкция</a> / <a href="#uchebnik">Учебник кафедры</a> / ${esc(c.t)}`,esc(c.t),
      `Раздел учебника кафедры. <a href="#kurs-${c.c}">Конспект и материалы главы курса →</a>`,
      `<div class="uwrap">${toc(c,'')}</div><p><a class="btn" href="#uchebnik-${c.pages[0].id}">Начать чтение →</a></p><p class="note">${CRED}</p>`);
  }
  function page(c,i){
    const p=c.pages[i],pr=c.pages[i-1],nx=c.pages[i+1];
    return shell(`<a href="#kurs">Конструкция</a> / <a href="#uchebnik">Учебник кафедры</a> / <a href="#uchebnik-${c.d}">${esc(c.t)}</a>`,
      `${p.n?`<span class="un">${esc(p.n)}</span> `:''}${esc(p.t)}`,'',
      `<div class="dwrap"><article class="dart uch">${p.h||'<p class="mute">Страница-раздел: выберите подраздел в оглавлении.</p>'}
      <nav class="tour" aria-label="Листать учебник">${pr?`<a href="#uchebnik-${pr.id}"><span class="mute small">← Назад</span>${esc(pr.t)}</a>`:'<span></span>'}${nx?`<a href="#uchebnik-${nx.id}" style="text-align:right"><span class="mute small">Дальше →</span>${esc(nx.t)}</a>`:`<a href="#uchebnik" style="text-align:right"><span class="mute small">Раздел закончен</span>К оглавлению учебника</a>`}</nav>
      <p class="note">${CRED} <a href="#kurs-${c.c}">Глава курса «${esc(c.t)}» →</a></p></article>
      <aside class="dtoc"><div class="aside"><h3>${esc(c.t)}</h3>${toc(c,p.id)}</div></aside></div>`);
  }
  window.UCH={
    match:h=>!!find(h)||h==='karta-sayta',
    render(h){
      if(h==='karta-sayta') return shell('<a href="#home">Главная</a> / Схема сайта','Схема сайта','Все разделы главного меню, их страницы и переходы. Схему можно скачать в SVG и перетащить в Figma.',`<p><a class="btn" href="img/skhema-sayta.svg" download="Схема сайта.svg">Скачать SVG</a></p><div style="overflow:auto;border:1px solid var(--rule);border-radius:10px;background:#f6f3ec"><img src="img/skhema-sayta.svg" alt="Схема сайта" data-zoom style="display:block;min-width:1100px;width:100%;height:auto;margin:0"></div>`);
      const f=find(h);
      if(!U){const hh=location.hash;load().then(()=>{if(location.hash===hh||(!location.hash&&hh===''))window.route&&route()});return shell('<a href="#kurs">Конструкция</a>','Учебник кафедры','','<p class="mute">Загружаем учебник…</p>')}
      if(!f.ch) return index();
      const c=U.find(x=>x.d===f.ch); if(!c) return index();
      if(!f.pg) return chap(c);
      const i=c.pages.findIndex(p=>p.id===f.ch+'-'+f.pg); return i<0?chap(c):page(c,i);
    },
    // ссылка из главы курса: slug курса -> раздел учебника
    link(course){const c=U?U.find(x=>x.c===course):null;const d={obshchie:'obsveden',fyuzelyazh:'fuzel',krylo:'krilo',operenie:'operenie',shassi:'shassi',upravlenie:'su'}[course];
      return d?`<a class="ucard" href="#uchebnik-${d}"><span class="kon-tag">Учебник кафедры</span><b>Полный текст раздела в классическом учебнике</b><span class="small mute">Электронный учебник «Виртуальный кабинет конструкции самолётов» (А. В. Соловов, О. Н. Корольков): все страницы, рисунки и вопросы для самопроверки →</span></a>`:''},
    // разделы учебника о конкретном самолёте (по заголовкам разделов): [[id,'Крыло',...]]
    RX:{'il-28':/ил-28/,'mig-15':/миг-15/,'tu-154':/ту-154/,'su-15':/су-15/,'yak-25':/як-25/,'yak-26':/як-26/,'a-20':/бостон/,'p-63':/р63|p-63|кингкобра/,'mig-23':/миг-23/},
    forPlane(slug){const rx=this.RX[slug];if(!U||!rx)return [];const out=[];
      U.forEach(c=>c.pages.forEach(p=>{if(p.lv===0&&rx.test(p.t.toLowerCase().replace(/\s+/g,'').replace(/c/g,'с').replace(/p/g,'р')))out.push([p.id,c.t,p.t])}));return out},
    planeBlock(slug){if(!U){const hh=location.hash;load().then(()=>{if(location.hash===hh)route()});return ''}const L=this.forPlane(slug);if(!L.length)return '';
      return `<div class="ucard"><span class="kon-tag">Учебник кафедры</span><b>Конструкция этого самолёта в учебнике кафедры</b>${L.map(([id,ct,t])=>`<a href="#uchebnik-${id}">${esc(ct)}: ${esc(t)} →</a>`).join('')}</div>`},
    load
  };
  // раскрывающиеся рисунки «рис. N» внутри текста учебника
  document.addEventListener('click',e=>{const b=e.target.closest('.uch .ux');if(!b)return;const s=b.nextElementSibling&&b.nextElementSibling.matches('.uxp')?b.nextElementSibling:null;if(!s)return;
    s.hidden=!s.hidden;b.setAttribute('aria-expanded',!s.hidden);
    s.querySelectorAll('img[data-src]:not([src])').forEach(i=>fetch(`img/kurs-${i.dataset.pack}.json`).then(r=>r.json()).then(P=>{i.src=P[i.dataset.src]||''}))});
  const st=document.createElement('style');st.textContent=`
  .uch img.ui{display:block;max-width:100%;height:auto;margin:14px auto;border-radius:6px;background:#fff;cursor:zoom-in}
  .uch img.uf{display:inline;vertical-align:middle;max-height:3em;margin:0 2px}
  .uch .uc{text-align:center}.uch .uc img.ui{margin:14px auto}
  .uch table.ut{border-collapse:collapse;margin:14px 0;font-size:.92em;display:block;overflow-x:auto;max-width:100%}
  .uch table.ut td,.uch table.ut th{border:1px solid var(--line,#d5dbe3);padding:6px 8px;vertical-align:top;text-align:left}
  .uch .ux{font:inherit;color:var(--blue,#2C609C);background:none;border:0;border-bottom:1px dashed currentColor;padding:0;cursor:pointer}
  .uch .uxp{display:block;margin:8px 0}.uch .uxp[hidden]{display:none}
  .uch h4{margin:18px 0 8px}
  .un{color:var(--red,#c8102e);font-variant-numeric:tabular-nums;margin-right:.35em}
  .utoc{display:flex;flex-direction:column;gap:2px;max-height:70vh;overflow:auto}
  .uwrap .utoc{max-height:none;columns:1}
  .utoc a{display:block;padding:4px 6px;border-radius:4px;text-decoration:none;color:inherit;font-size:.93em;line-height:1.3}
  .utoc a:hover{background:rgba(44,96,156,.08)}.utoc a.on{background:rgba(44,96,156,.14);font-weight:600}
  .utoc a.lv0{font-weight:600;margin-top:6px}.utoc a.lv1{padding-left:16px}.utoc a.lv2{padding-left:30px}.utoc a.lv3{padding-left:44px;font-size:.88em}
  .ugrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:18px;margin:18px 0}
  .ugrid ol{padding-left:18px;margin:8px 0 0}.ugrid li{margin:3px 0}
  .ucard{display:flex;flex-direction:column;align-items:flex-start;gap:4px;padding:14px 16px;margin:18px 0;border:1px solid var(--line,#d5dbe3);border-left:4px solid var(--red,#c8102e);border-radius:8px;text-decoration:none;color:inherit}
  .ucard:hover{background:rgba(44,96,156,.05)}`;
  document.head.appendChild(st);
})();
/* ideas.js — идеи из старых версий сайта (AeroSpace 04.10.24, Тильда, Figma «Университет»), перенесённые 08.12.2026.
   1) Главная: «Четыре направления» (самолёты, вертолёты, двигатели, конструкция) — плитки главного экрана AeroSpace и Figma.
   2) О классе: аудиогид в виде диалога («Провести вам экскурсию? — Да») из макета страницы класса в Figma.
   Подключается после index.html, route() не меняет: дорисовывает страницы после рендера (MutationObserver). */
(()=>{
  const app=document.getElementById('app'); if(!app) return;
  const IC={
    plane:'<path d="M28 6c2 0 3 2 3 5v10l17 9v5l-17-5v10l5 4v4l-8-2-8 2v-4l5-4V35L8 40v-5l17-9V11c0-3 1-5 3-5z"/>',
    heli:'<path d="M6 12h44M28 12v6"/><path d="M16 24c0-3 4-6 12-6s14 4 14 10-6 8-14 8h-6c-4 0-6-3-6-6z"/><path d="M42 28h10l2-6M20 40v4M34 40v4M14 44h28"/>',
    eng:'<circle cx="18" cy="28" r="12"/><circle cx="18" cy="28" r="4"/><path d="M18 16v24M6 28h24M30 22h14l6 6-6 6H30"/>',
    konstr:'<path d="M6 30h44M10 30l8-12h20l8 12M18 18v12M28 18v12M38 18v12M10 30l4 10h28l4-10"/>'};
  const DIRS=[['#samolety','plane','Самолёты','Машины класса: 3D, чертежи, фото, сравнение'],
              ['#katalog-vertolety','heli','Вертолёты','Винтокрылые машины в энциклопедии'],
              ['#katalog-dvigateli','eng','Двигатели','Поршневые, турбореактивные, ракетные'],
              ['#kurs','konstr','Конструкция','Курс, учебник кафедры, узлы и схемы']];
  const dirsHTML=()=>`<section class="band dirs" id="dirs"><div class="wrap"><div class="sec-h"><div><span class="k">НАПРАВЛЕНИЯ</span><h2>С чего начать</h2></div></div>
    <div class="dgrid">${DIRS.map(([h,i,t,p])=>`<a class="dtile" href="${h}"><svg viewBox="0 0 56 56" aria-hidden="true">${IC[i]}</svg><b>${t}</b><span>${p}</span><i aria-hidden="true">→</i></a>`).join('')}</div></div></section>`;
  // аудиогид-диалог
  function chat(ag){
    if(ag.dataset.chat) return; ag.dataset.chat=1;
    const items=[...ag.querySelectorAll('.agl li')].map(li=>[li.querySelector('b').textContent,li.querySelector('p').textContent]);
    if(!items.length) return;
    const list=ag.querySelector('.agl'); list.hidden=true;
    const box=document.createElement('div'); box.className='agc'; box.setAttribute('aria-live','polite');
    let k=-1;
    const say=(who,t,cls='')=>{const d=document.createElement('div');d.className='agm '+who+' '+cls;d.innerHTML=t;box.append(d);return d};
    const act=(btns)=>{box.querySelectorAll('.aga').forEach(x=>x.remove());const d=document.createElement('div');d.className='aga';
      btns.forEach(([t,f])=>{const b=document.createElement('button');b.type='button';b.className='btn';b.textContent=t;b.onclick=()=>{say('me',t);f()};d.append(b)});box.append(d)};
    const next=()=>{k++;if(k<items.length){say('bot',`<b>${k+1}. ${items[k][0]}</b><br>${items[k][1]}`);act(k<items.length-1?[['Дальше',next],['Закончить',end]]:[['Спасибо',end]])}else end()};
    const end=()=>{say('bot','Экскурсия окончена. Отсканируйте QR-код на любом плакате, чтобы открыть его страницу. Начать заново?');act([['Да, сначала',()=>{k=-1;next()}],['Показать все остановки списком',()=>{list.hidden=false}]])};
    say('bot','<b>Аудиогид:</b> здравствуйте! Провести вам экскурсию по самолётному классу?');
    act([['Да',next],['Показать списком',()=>{list.hidden=false}]]);
    list.before(box);
  }
  const after=()=>{
    const h=location.hash.slice(1)||'home';
    if((h==='home')&&!document.getElementById('dirs')){const st=app.querySelector('section.hero ~ section.band');if(st){st.insertAdjacentHTML('beforebegin',dirsHTML())}}
    if(h==='o-klasse'){const ag=app.querySelector('.ag');if(ag)chat(ag)}
  };
  let t=0; new MutationObserver(()=>{clearTimeout(t);t=setTimeout(after,30)}).observe(app,{childList:true}); after();
  const st=document.createElement('style');st.textContent=`
  .dirs{padding-top:40px;padding-bottom:40px}
  .dgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
  @media(max-width:900px){.dgrid{grid-template-columns:repeat(2,1fr)}}
  .dtile{position:relative;display:flex;flex-direction:column;gap:6px;padding:20px 18px 22px;border:1px solid var(--rule,#d5dbe3);border-radius:10px;text-decoration:none;color:var(--ink,#1d1d1b);background:var(--bg,#fff);transition:transform .2s,box-shadow .2s,border-color .2s}
  .dtile:hover{transform:translateY(-3px);box-shadow:0 10px 24px rgba(0,0,0,.08);border-color:var(--blue,#2C609C)}
  .dtile svg{width:46px;height:46px;fill:none;stroke:var(--blue,#2C609C);stroke-width:2;stroke-linecap:round;stroke-linejoin:round;margin-bottom:6px}
  .dtile b{font-size:19px}.dtile span{color:var(--mute,#667);font-size:14px;line-height:1.4}
  .dtile i{position:absolute;right:16px;top:18px;font-style:normal;color:var(--red,#c8102e);font-size:20px}
  .agc{display:flex;flex-direction:column;gap:10px;margin:14px 0;max-width:640px}
  .agm{padding:10px 14px;border-radius:14px;line-height:1.45;max-width:88%;font-size:15px;text-align:left}
  .agm.bot{background:var(--soft,#eef2f7);border-top-left-radius:4px;align-self:flex-start}
  .agm.me{background:var(--blue,#2C609C);color:#fff;border-top-right-radius:4px;align-self:flex-end}
  .aga{display:flex;gap:8px;flex-wrap:wrap}`;
  document.head.appendChild(st);
})();

// ссылка «Схема сайта» в подвале
(()=>{const f=document.querySelector('footer .foot');if(f&&!f.querySelector('[href="#karta-sayta"]')){const a=document.createElement('a');a.href='#karta-sayta';a.textContent='Схема сайта';a.style.color='inherit';f.append(a)}})();
// обложки глав курса — фотографии с главной страницы дипломного сайта (Тильда), один пакет img/kurs-tilda-glavy.json
(()=>{const app=document.getElementById('app');if(!app)return;let P=null,t=0;
 const CAP={obshchie:'Су-15',fyuzelyazh:'Сборка фюзеляжа в цехе',shassi:'Основная опора шасси',krylo:'Сборка крыла в стапеле',operenie:'Крыло и оперение на сборке',upravlenie:'Кабина экипажа: командные посты управления'};
 const put=()=>{const m=(location.hash||'').match(/^#kurs-([a-z]+)$/);if(!m||!CAP[m[1]]||app.querySelector('.kcover'))return;const h1=app.querySelector('h1');if(!h1)return;
  const go=()=>{if(app.querySelector('.kcover')||!P[m[1]])return;const band=app.querySelector('section.band:not(.phero)')||app.firstElementChild;const w=band.querySelector('.wrap');if(!w)return;
   w.insertAdjacentHTML('afterbegin',`<figure class="kcover"><img src="${P[m[1]]}" alt="${CAP[m[1]]}" data-zoom><figcaption>${CAP[m[1]]} · фото с дипломного сайта «Виртуальный кабинет конструкции самолётов»</figcaption></figure>`)};
  if(P)go();else fetch('img/kurs-tilda-glavy.json').then(r=>r.json()).then(x=>{P=x;go()})};
 new MutationObserver(()=>{clearTimeout(t);t=setTimeout(put,80)}).observe(app,{childList:true});put();
 const st=document.createElement('style');st.textContent='.kcover{margin:0 0 24px}.kcover img{display:block;width:100%;max-height:380px;object-fit:cover;border-radius:12px;cursor:zoom-in}.kcover figcaption{font-size:13px;color:var(--mute);margin-top:6px}';document.head.appendChild(st)})();
