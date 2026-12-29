/* patches.js — a11y drop-in for the hash router (QA agent "mobile-a11y", 2026-12-07).
   Include AFTER the last inline <script> of index.html:  <script src="patches.js"></script>
   Purely additive: it does not change route() and works with the async ENC pages. */
(()=>{
  const BASE=document.title, app=document.getElementById('app');
  /* 1. Skip link (hash router → must not change location.hash) */
  const skip=document.createElement('a');skip.href='#';skip.className='skip';skip.textContent='Перейти к содержимому';
  skip.addEventListener('click',e=>{e.preventDefault();app.tabIndex=-1;app.focus()});
  document.body.prepend(skip);
  /* 2. After every render: per-route <title>, aria-current, keyboard access to zoomable images and the mobile TOC */
  let wantFocus=false,t=0;
  const after=()=>{
    if(/Загружаем/.test(app.textContent.slice(0,300)))return;           // ENC still loading
    const h1=app.querySelector('h1'), name=h1?(h1.querySelector('.ln')?[...h1.querySelectorAll('.ln')].map(x=>x.textContent).join(' '):h1.innerText||h1.textContent).replace(/\s+/g,' ').trim():''; // строки заголовка (.ln) — через пробел
    // у самолёта в названии вкладки раздел («МиГ-15 · Чертежи»), у теста — тема и уровень, у расчёта — вид расчёта
    const tx=q=>{const e=app.querySelector(q);return e?(e.innerText||e.textContent||'').split('\n')[0].trim():''}, hh=location.hash;
    const sub=/^#testy-./.test(hh)?[tx('#tbody h2'),tx('.lvbar .on')].filter(Boolean).join(', '):/^#raschet-./.test(hh)?tx('.rc-tabs .on'):/^#e-q/.test(hh)?'Энциклопедия':/^#uchebnik-[a-z-]+-/.test(hh)?[...app.querySelectorAll('.crumbs a')].map(a=>a.textContent.trim()).pop():/-(konstr|3d|chertezhi|foto|sravnenie)$/.test(hh)?tx('.tabs .on, .tab.on'):'';
    const pn=(hh.match(/^#uzly-(\d+)$/)||[])[1];let base=BASE;if(window.LANG==='en')try{base=window.__i18nT(BASE)||BASE}catch(e){} // словарь ещё не загружен
    document.title=name&&name!==BASE&&name!==base?(pn&&!name.includes(pn)?(window.LANG==='en'?'Poster ':'Плакат ')+pn+'. ':'')+name+(sub?' · '+sub:'')+' — '+base:base;
    document.querySelectorAll('#nav a').forEach(a=>a.classList.contains('on')?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
    app.querySelectorAll('img[data-zoom]:not([tabindex])').forEach(i=>{i.tabIndex=0;i.setAttribute('role','button');i.setAttribute('aria-label',(i.alt||'Схема')+': открыть крупно')});
    app.querySelectorAll('.dtoc .aside h3:not([tabindex])').forEach(h=>{h.tabIndex=0;h.setAttribute('role','button');h.setAttribute('aria-expanded',h.closest('.dtoc').classList.contains('open'))});
    if(wantFocus&&h1){wantFocus=false;h1.tabIndex=-1;h1.focus({preventScroll:true})}
  };
  new MutationObserver(()=>{clearTimeout(t);t=setTimeout(after,60)}).observe(app,{childList:true});
  addEventListener('hashchange',()=>{wantFocus=true});
  after();
  /* 3. Enter/Space on non-button elements with role=button (gallery photos, zoom images, TOC header) */
  document.addEventListener('keydown',e=>{
    if((e.key==='Enter'||e.key===' ')&&e.target.matches&&e.target.matches('[role=button]:not(button)')){e.preventDefault();e.target.click&&e.target.click()}
  });
  document.addEventListener('click',e=>{const h=e.target.closest('.dtoc .aside h3');if(h)setTimeout(()=>h.setAttribute('aria-expanded',h.closest('.dtoc').classList.contains('open')))});
  /* 4. Lightbox + search: modal semantics, focus trap, focus return */
  let opener=null;
  new MutationObserver(ms=>{for(const m of ms){
    m.addedNodes.forEach(n=>{if(n.classList&&n.classList.contains('lb')){opener=opener||document.activeElement;n.setAttribute('aria-modal','true')}});
    m.removedNodes.forEach(n=>{if(n.classList&&n.classList.contains('lb')&&opener){const o=opener;opener=null;o.focus&&o.focus()}});
  }}).observe(document.body,{childList:true});
  document.addEventListener('pointerdown',e=>{if(e.target.closest('[data-ph],[data-zoom]'))opener=e.target.closest('[data-ph],[data-zoom]')},true);
  document.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' ')opener=document.activeElement},true);
  document.addEventListener('keydown',e=>{
    if(e.key!=='Tab')return;const lb=document.querySelector('.lb');if(!lb)return;
    const f=[...lb.querySelectorAll('button')];if(!f.length)return;
    const i=f.indexOf(document.activeElement);
    if(e.shiftKey&&i<=0){e.preventDefault();f[f.length-1].focus()}else if(!e.shiftKey&&i===f.length-1){e.preventDefault();f[0].focus()}else if(i<0){e.preventDefault();f[0].focus()}
  });
  const fixSearch=()=>{const q=document.getElementById('sq');if(q&&!q.hasAttribute('aria-label')){q.setAttribute('aria-label','Поиск по сайту');q.closest('[role=dialog]').setAttribute('aria-modal','true')}};
  document.addEventListener('click',e=>{if(e.target.closest('#sbtn'))setTimeout(fixSearch,50)});
  document.addEventListener('keydown',e=>{if(e.key==='/')setTimeout(fixSearch,50)});
})();
/* Проверка доступности и вёрстки 21.12: заметная рамка фокуса у столбцов графика истории (SVG) */
(()=>{const st=document.createElement('style');
  st.textContent='svg [tabindex]:focus-visible{outline:3px solid light-dark(#b3231a,var(--red-l));outline-offset:1px}'+
   /* узкий экран 320 px: плитки справочника и длинные неразрывные фразы из глав не выходят за край; тёмная тема: светлый текст оказывался на светлом фоне (лента истории, плашки глав, подписи схем, полоса «Учебные листы») */
   '.spgrid{grid-template-columns:repeat(auto-fill,minmax(min(320px,100%),1fr))}#app p,#app li,#app td,#app button,#app figcaption{overflow-wrap:break-word}.phero .crumbs,.uhero .crumbs,.zhero .crumbs,.evhero .crumbs{color:var(--on-hero-m)!important}.hist p{color:light-dark(#d8e5f4,#3a3832)}.hist .tlx .d{color:light-dark(var(--on-hero-m),#3a3832)}.tlx a{color:light-dark(#fff,var(--bg))}.kon-tag{color:light-dark(#fff,var(--bg))}.chip.on .mute{color:light-dark(#cfe0f5,#3a3832)}'+
   '.atlink{background:light-dark(#fff,var(--soft))}.ustage figcaption,.uthumbs button{color:#1c1b19}.ustage figcaption .mute{color:#5f5b53}'+
   '.rvk.rvk{color:light-dark(var(--c),color-mix(in srgb,var(--c),#fff 55%));border-color:light-dark(var(--c),color-mix(in srgb,var(--c),#fff 40%))}.uhero .rvk{color:#fff;border-color:#ffffff80}';
  document.head.appendChild(st)})();
