/* Занятия в классе: план аудитории 117, тренажёр «Найди ошибку», лаборатория «Путь нагрузки»,
   практикум по вариантам. Режим преподавателя показывает ответы (хранится до закрытия вкладки). */
(function(){
const S=window.SITE||{};
const esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
const nf=(x,d=0)=>Number(x).toLocaleString('ru-RU',{minimumFractionDigits:d,maximumFractionDigits:d});
const G=9.81;
const CAT={wing:'Крыло и оперение',body:'Фюзеляж',gear:'Шасси',control:'Управление',sys:'Системы'};
let TEACH=false;try{TEACH=sessionStorage.getItem('teach')==='1'}catch(e){}
const teachBtn=()=>`<button type="button" class="btn kteach" data-teach aria-pressed="${TEACH}">${TEACH?'Скрыть ответы':'Режим преподавателя'}</button>`;
const crumbs=t=>`<div class="crumbs"><a href="#zanyatiya">Занятия в классе</a> / ${t}</div>`;

/* ---------- 1. План аудитории ---------- */
function walls(){
  const ac=(S.aircraft||[]).filter(a=>a.slug!=='mozhaysky').map(a=>({k:a.slug,n:'',t:a.name,c:'ac',h:'#'+a.slug}));
  const tp=(S.posters||[]).slice().sort((a,b)=>a[0]-b[0]).map(p=>({k:'p'+p[0],n:p[0],t:p[1],a:p[3],c:p[2],h:'#uzly-'+p[0]}));
  const B=tp.slice(0,18),C=tp.slice(18,44),D=tp.slice(44);
  return [['Стена 1 · самолёты класса',ac,'top'],['Стена 2',B,'right'],['Стена 3',C,'bottom'],['Стена 4',D,'left']];
}
function plan(){
  const W=walls(),X0=60,Y0=60,RW=1080,RH=640;let g='';
  W.forEach(([nm,L,side])=>{
    const horiz=side==='top'||side==='bottom',a0=horiz?52:68,len=(horiz?RW:RH)-a0-52,step=len/L.length,sz=Math.min(step-6,horiz?78:40);
    L.forEach((p,i)=>{
      const c=a0+(i+.5)*step;let x,y,w,h;
      if(side==='top'){w=sz;h=56;x=X0+c-w/2;y=Y0+6}
      else if(side==='bottom'){w=sz;h=40;x=X0+RW-c-w/2;y=Y0+RH-6-h}
      else if(side==='right'){w=40;h=sz;x=X0+RW-6-w;y=Y0+c-h/2}
      else{w=40;h=sz;x=X0+6;y=Y0+RH-(c-a0+52)-h/2}
      const lab=p.n||p.t;
      g+=`<a href="${p.h}" class="pslot c-${p.c}" data-pk="${p.k}" data-t="${esc((p.n?p.n+'. ':'')+p.t+(p.a?' · '+p.a:''))}" aria-label="${esc((p.n?'Плакат '+p.n+': ':'')+p.t)}"><rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}"/>`+
        `<text x="${(x+w/2).toFixed(1)}" y="${(y+h/2+5).toFixed(1)}" text-anchor="middle"${p.n?'':' class="sm"'}${side==='left'||side==='right'||p.n?'':''}>${esc(p.n?String(p.n):lab.replace(/^Бостон /,'').replace(/ «.*»/,''))}</text></a>`;
    });
  });
  const lbl=`<text class="wl" x="${X0+RW/2}" y="${Y0-14}" text-anchor="middle">Стена 1</text><text class="wl" x="${X0+RW+30}" y="${Y0+RH/2}" text-anchor="middle" transform="rotate(90 ${X0+RW+30} ${Y0+RH/2})">Стена 2</text><text class="wl" x="${X0+RW/2}" y="${Y0+RH+34}" text-anchor="middle">Стена 3</text><text class="wl" x="${X0-30}" y="${Y0+RH/2}" text-anchor="middle" transform="rotate(-90 ${X0-30} ${Y0+RH/2})">Стена 4</text>`;
  const svg=`<div class="roomw" tabindex="0" role="group" aria-label="План аудитории 117"><svg class="room" viewBox="0 0 1200 760" role="img" aria-label="План аудитории 117"><rect class="rm" x="${X0}" y="${Y0}" width="${RW}" height="${RH}"/>${lbl}<g class="desks">${[0,1,2,3].map(r=>[0,1,2].map(c=>`<rect x="${X0+250+c*230}" y="${Y0+170+r*85}" width="180" height="44"/>`).join('')).join('')}<rect x="${X0+420}" y="${Y0+92}" width="240" height="40"/></g>${g}</svg></div>`;
  const legend=Object.entries({ac:'Самолёты',...CAT}).map(([k,v])=>`<button type="button" class="rlg c-${k}" data-cat="${k}"><i></i>${v}</button>`).join('');
  const lists=W.map(([nm,L])=>`<details class="wlist"><summary>${nm} <span class="mute">· ${L.length}</span></summary><ul>${L.map(p=>`<li><a href="${p.h}" data-pk="${p.k}">${p.n?`<b>${p.n}</b> `:''}${esc(p.t)}${p.a?` <span class="mute">· ${esc(p.a)}</span>`:''}</a></li>`).join('')}</ul></details>`).join('');
  return `<section class="band"><div class="wrap">${crumbs('План аудитории 117')}<h1>План аудитории 117</h1>
  <p class="note">Плакаты расставлены по номерам. Точная расстановка на стенах будет уточнена по фотографиям аудитории.</p>
  <div class="rtools"><label class="rfind">Номер плаката <input type="number" min="1" max="99" inputmode="numeric" data-rfind></label><div class="lgs">${legend}</div></div>
  <div class="rwrap">${svg}<div class="rinfo" data-rinfo>Наведите на плакат или нажмите на него.</div></div>
  <h2>Плакаты по стенам</h2>${lists}</div></section>`;
}

/* ---------- 2. Найди ошибку ---------- */
const st='fill="none" stroke="#222" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"';
const thin='fill="none" stroke="#222" stroke-width="1"';
const co=(x,y,tx,ty,n)=>`<line x1="${x}" y1="${y}" x2="${tx}" y2="${ty}" stroke="#222" stroke-width="1"/><circle cx="${x}" cy="${y}" r="2.5" fill="#222"/><circle cx="${tx}" cy="${ty}" r="11" fill="#fff" stroke="#222" stroke-width="1.4"/><text x="${tx}" y="${ty+4.5}" text-anchor="middle" font-size="13" font-weight="600">${n}</text>`;
const D={
 wingPlan:()=>{ // полукрыло, вид сверху: корень слева
  let s=`<path d="M60 70 L470 110 L470 170 L60 230 Z" ${st}/>`;
  s+=`<path d="M60 105 L470 125" ${st}/><path d="M60 190 L470 158" ${st}/>`;  // лонжероны
  for(const x of [130,200,270,340,410]){const yt=70+(x-60)*40/410,yb=230-(x-60)*60/410;s+=`<line x1="${x}" y1="${yt+1}" x2="${x}" y2="${yb-1}" stroke="#222" stroke-width="1.4"/>`}
  for(const k of [.35,.55,.75]){s+=`<path d="M60 ${105+85*k} L470 ${125+33*k}" stroke="#222" stroke-width=".8" stroke-dasharray="5 4" fill="none"/>`}
  s+=`<path d="M330 189.6 L330 199.5 M455 171 L455 173" ${thin}/><path d="M330 189.5 L465 169.8" ${st}/><path d="M80 217 L80 227.1 M260 191 L260 200.8" ${thin}/><path d="M80 217 L260 191" ${st}/>`;
  s+=co(60,105,30,40,1)+co(250,175,250,270,2)+co(200,97,200,30,3)+co(395,184,420,250,4)+co(170,205,120,270,5);
  return s},
 box:()=>{ // сечение кессона
  let s=`<path d="M40 150 C40 95 110 70 220 66 C330 64 440 100 500 150 C440 172 330 190 220 192 C110 194 40 185 40 150 Z" ${st}/>`;
  for(const x of [140,360]){const t=x===140?72:72,b=x===140?190:183;s+=`<line x1="${x}" y1="${t+6}" x2="${x}" y2="${b-6}" stroke="#222" stroke-width="2.5"/><rect x="${x-14}" y="${t}" width="28" height="7" fill="#222"/><rect x="${x-14}" y="${b-7}" width="28" height="7" fill="#222"/>`}
  for(const x of [190,240,290]){s+=`<path d="M${x-6} 70 v10 h12" ${thin} stroke-width="1.6"/><path d="M${x-6} 189 v-10 h12" ${thin} stroke-width="1.6"/>`}
  s+=co(140,72,120,30,1)+co(360,130,440,240,2)+co(240,79,260,30,3)+co(420,110,470,60,4)+co(60,150,30,230,5);
  return s},
 tail:()=>{ // слева вид сбоку на киль, справа вид сверху на стабилизатор
  let s=`<text x="20" y="290" font-size="12" fill="#6d675d">вид сбоку</text><text x="300" y="290" font-size="12" fill="#6d675d">вид сверху</text>`;
  s+=`<path d="M20 230 L200 222 L250 218 L250 240 L200 248 L20 255" ${st}/><path d="M120 224 L200 70 L238 70 L248 219" ${st}/><path d="M222 70 L228 220" ${st}/>`;
  s+=`<path d="M300 150 L480 60 L500 60 L500 150 Z" ${st}/><path d="M460 70 L460 150" ${st}/><rect x="462" y="128" width="20" height="20" fill="none" stroke="#222" stroke-width="1.4"/><path d="M300 150 L500 150" ${st}/>`;
  s+=`<path d="M300 165 L480 255 L500 255 L500 165 Z" stroke="#222" stroke-width="1" fill="none" stroke-dasharray="4 3"/>`;
  s+=co(175,150,110,110,1)+co(236,160,280,40,2)+co(400,115,360,60,3)+co(480,100,510,30,4)+co(472,140,420,215,5);
  return s},
 fus:()=>{ // фюзеляж, силовой набор сбоку
  let s=`<path d="M30 150 C30 100 80 80 140 80 L470 80 L500 150 L470 220 L140 220 C80 220 30 200 30 150 Z" ${st}/>`;
  for(const x of [140,180,220,260,300,340,380,420,460]){const w=x===300?3.5:1.3;s+=`<line x1="${x}" y1="80" x2="${x}" y2="220" stroke="#222" stroke-width="${w}"/>`}
  for(const y of [105,130,175,195]){s+=`<line x1="120" y1="${y}" x2="480" y2="${y}" stroke="#222" stroke-width=".8" stroke-dasharray="5 4"/>`}
  s+=`<line x1="120" y1="160" x2="480" y2="160" stroke="#222" stroke-width="2.2"/>`;
  s+=co(220,95,200,40,1)+co(250,105,300,40,2)+co(90,90,60,40,3)+co(300,200,320,270,4)+co(400,160,440,270,5);
  return s},
 gear:()=>{ // основная опора: телескопическая стойка
  let s=`<rect x="235" y="30" width="34" height="140" rx="3" ${st}/><rect x="243" y="170" width="18" height="88" ${st}/>`;
  s+=`<circle cx="252" cy="262" r="34" ${st}/><circle cx="252" cy="262" r="10" ${st}/>`;
  s+=`<path d="M269 140 L300 162 L261 200" ${st}/><circle cx="300" cy="162" r="3" fill="#222"/>`;
  s+=`<path d="M235 60 L120 30" ${st}/><circle cx="120" cy="30" r="5" ${st}/>`;
  s+=co(252,90,330,60,1)+co(252,200,180,190,2)+co(296,165,360,150,3)+co(276,282,350,275,4)+co(170,43,150,90,5);
  return s},
 moment:()=>{ // консоль с равномерной нагрузкой и эпюры
  let s=`<rect x="40" y="40" width="12" height="70" fill="#222"/><line x1="52" y1="75" x2="470" y2="75" stroke="#222" stroke-width="5"/>`;
  for(let x=70;x<=460;x+=30)s+=`<line x1="${x}" y1="30" x2="${x}" y2="68" stroke="#222" stroke-width="1"/><path d="M${x-4} 62 L${x} 70 L${x+4} 62" fill="#222"/>`;
  s+=`<line x1="66" y1="30" x2="464" y2="30" stroke="#222" stroke-width="1"/>`;
  s+=`<line x1="52" y1="150" x2="470" y2="150" ${thin}/><path d="M52 150 L52 110 L470 150 Z" fill="#e9e5dc" stroke="#222" stroke-width="1.6"/><text x="30" y="135" font-size="14">Q</text>`;
  let p='M52 250 L52 190';for(let i=0;i<=20;i++){const x=52+418*i/20,u=1-i/20;p+=` L${x.toFixed(1)} ${(250-60*u*u).toFixed(1)}`}
  s+=`<line x1="52" y1="250" x2="470" y2="250" ${thin}/><path d="${p} Z" fill="#e9e5dc" stroke="#222" stroke-width="1.6"/><text x="28" y="230" font-size="14">M</text>`;
  s+=co(200,30,200,10,1)+co(150,140,200,110,2)+co(150,232,230,190,3)+co(52,190,100,285,4);
  return s}
};
const ERR=[
 {id:'krylo-nabor',t:'Силовой набор крыла',d:'wingPlan',ch:'krylo',P:[10,51],
  L:['1 — передний лонжерон','2 — задний лонжерон','3 — стрингер','4 — элерон','5 — закрылок'],e:2,
  a:'Элемент 3 — нервюра: он идёт поперёк размаха от передней кромки к задней и задаёт форму профиля. Стрингеры идут вдоль размаха, на схеме они показаны штриховыми линиями.'},
 {id:'krylo-keson',t:'Сечение кессона крыла',d:'box',ch:'krylo',P:[51,65],
  L:['1 — пояс лонжерона','2 — нервюра','3 — стрингер','4 — обшивка','5 — носок крыла'],e:1,
  a:'Элемент 2 — стенка лонжерона: вертикальная стенка между верхним и нижним поясами. Нервюра в этом сечении не видна, потому что плоскость сечения сама проходит вдоль нервюры.'},
 {id:'operenie',t:'Хвостовое оперение',d:'tail',ch:'operenie',P:[18,21],
  L:['1 — киль','2 — руль направления','3 — стабилизатор','4 — руль высоты','5 — элерон'],e:4,
  a:'Элемент 5 — триммер на руле высоты: он снимает усилие с ручки управления. Элероны стоят на крыле, а не на оперении.'},
 {id:'fyuzelyazh',t:'Силовой набор фюзеляжа',d:'fus',ch:'fyuzelyazh',P:[],
  L:['1 — нервюра','2 — стрингер','3 — обшивка','4 — силовой шпангоут','5 — балка пола'],e:0,
  a:'Элемент 1 — шпангоут. Поперечный набор фюзеляжа называют шпангоутами, нервюры есть у крыла и оперения.'},
 {id:'shassi',t:'Основная опора шасси',d:'gear',ch:'shassi',P:[24,25,26],
  L:['1 — цилиндр амортстойки','2 — шток','3 — амортизатор','4 — колесо','5 — подкос'],e:2,
  a:'Элемент 3 — шлиц-шарнир: два шарнирных звена между цилиндром и штоком, они не дают штоку проворачиваться. Сам амортизатор находится внутри цилиндра стойки.'},
 {id:'epyury',t:'Эпюры для консоли с равномерной нагрузкой',d:'moment',ch:'krylo',P:[65],
  L:['1 — равномерная распределённая нагрузка q','2 — эпюра Q растёт линейно от конца к заделке','3 — эпюра M растёт по параболе','4 — наибольший изгибающий момент на конце консоли'],e:3,
  a:'Изгибающий момент наибольший в заделке, то есть у корня крыла: там M = qL²/2. На конце консоли и Q, и M равны нулю.'},
 {id:'silovaya-rabota',t:'Кто какую нагрузку воспринимает',ch:'krylo',P:[65,72],
  L:['Пояса лонжеронов в основном воспринимают изгибающий момент','Стенки лонжеронов воспринимают перерезывающую силу','Крутящий момент воспринимает замкнутый контур из обшивки и стенок','Нервюры воспринимают изгибающий момент всего крыла'],e:3,
  a:'Нервюры сохраняют форму профиля и передают местную воздушную нагрузку с обшивки и стрингеров на лонжероны и контур кессона. Изгибающий момент крыла воспринимают пояса лонжеронов и обшивка со стрингерами.'},
 {id:'upravlenie',t:'Отклонение рулей',ch:'upravlenie',P:[47,48],
  L:['Ручку отклонили влево: левый элерон поднимается, правый опускается','Ручку взяли на себя: руль высоты отклоняется вверх','Нажали левую педаль: руль направления отклоняется вправо','Триммер отклоняется в сторону, противоположную рулю'],e:2,
  a:'Левая педаль отклоняет руль направления влево, и нос самолёта поворачивает влево.'},
 {id:'mekhanizatsiya',t:'Механизация и элероны',ch:'krylo',P:[10],
  L:['Закрылок увеличивает подъёмную силу на взлёте и посадке','Предкрылок задерживает срыв потока на больших углах атаки','Интерцепторы уменьшают подъёмную силу крыла','Элероны обычно стоят у корня крыла, ближе к фюзеляжу'],e:3,
  a:'Элероны обычно ставят в концевой части крыла: там плечо до оси самолёта больше, и момент крена получается больше при той же силе.'}
];
function oshibka(){
  const cards=ERR.map((q,i)=>`<article class="ecase" id="o-${q.id}" data-e="${q.e}"><h2>${i+1}. ${q.t}</h2>${q.d?`<svg class="esvg" viewBox="0 0 520 300" font-family="Golos Text, sans-serif" role="img" aria-label="${esc(q.t)}">${D[q.d]()}</svg>`:''}
   <p class="qn">${q.d?'Какая подпись неверна?':'Какое утверждение неверно?'}</p><div class="qo">${q.L.map((x,j)=>`<button type="button" data-j="${j}"><span>${'АБВГД'[j]}</span>${esc(x)}</button>`).join('')}</div>
   <p class="eres" role="status" hidden></p><p class="ans"${TEACH?'':' hidden'}><b>Ответ: ${'АБВГД'[q.e]}.</b> ${esc(q.a)}</p>
   <p class="small">Глава: <a href="#kurs-${q.ch}">${esc((S.course||[]).find(c=>c.slug===q.ch)?.title||'')}</a>${q.P.length?` · плакаты ${q.P.map(n=>`<a href="#uzly-${n}">${n}</a>`).join(', ')}`:''}</p></article>`).join('');
  return `<section class="band"><div class="wrap">${crumbs('Найди ошибку')}<h1>Найди ошибку на схеме</h1><div class="ktop"><span class="mute" data-score>Отвечено 0 из ${ERR.length}</span>${teachBtn()}</div>${cards}<p><button type="button" class="btn" data-eagain hidden>Пройти заново</button></p></div></section>`;
}

/* ---------- 3. Лаборатория «Путь нагрузки» ---------- */
function lab(){
  return `<section class="band"><div class="wrap">${crumbs('Путь нагрузки')}<h1>Путь нагрузки в крыле</h1>
  <div class="lab" data-lab>
   <div class="lctl">
    <label>Масса самолёта, кг <input type="number" data-l="m" value="23200" min="100" step="100"></label>
    <label>Размах крыла, м <input type="number" data-l="b" value="21.45" min="2" step="0.05"></label>
    <label>Перегрузка n <input type="range" data-l="n" min="1" max="9" step="0.5" value="3"><output data-o="n">3</output></label>
    <label>Высота лонжерона у корня, м <input type="number" data-l="h" value="0.6" min="0.05" step="0.01"></label>
    <label>Допускаемое напряжение, МПа <input type="number" data-l="s" value="400" min="50" step="10"></label>
    <fieldset><legend>Распределение подъёмной силы</legend><label class="rb"><input type="radio" name="ld" value="u" checked> равномерное</label><label class="rb"><input type="radio" name="ld" value="e"> эллиптическое</label></fieldset>
    <label>Самолёт класса <select data-l="ac">${LACS.map(a=>`<option value="${a[0]}">${esc(a[1])}</option>`).join('')}<option value="">свои значения</option></select></label>
   </div>
   <div class="lout"><svg class="lsvg" viewBox="0 0 600 400" font-family="Golos Text, sans-serif" data-lsvg></svg><dl class="lres" data-lres></dl></div>
  </div>
  <p class="note">Упрощение: крыло прямое, консоль закреплена на оси самолёта, фюзеляж подъёмной силы не создаёт, вес крыла не учитывается.</p>
  ${chain()}
  <h2>Куда идёт нагрузка</h2>
  <ol class="lpath"><li><b>Обшивка</b> принимает давление воздуха и передаёт его на стрингеры и нервюры.</li><li><b>Стрингеры</b> подкрепляют обшивку и вместе с ней работают на изгиб крыла.</li><li><b>Нервюры</b> держат форму профиля и передают нагрузку на лонжероны и контур кессона.</li><li><b>Стенки лонжеронов</b> воспринимают перерезывающую силу Q.</li><li><b>Пояса лонжеронов</b> с обшивкой и стрингерами воспринимают изгибающий момент M: верхний пояс сжат, нижний растянут.</li><li><b>Замкнутый контур</b> из обшивки и стенок воспринимает крутящий момент.</li><li><b>Узлы стыка</b> передают всё это на силовые шпангоуты фюзеляжа.</li></ol>
  <p class="small">Источник: Комаров В. А. Конструкция и проектирование несущих поверхностей летательных аппаратов. Самара: СГАУ, 2002, с. 13–16 и 23–25. Листы атласа: <a href="atlas.html#s13">13 «Нагрузки»</a>, <a href="atlas.html#s15">15 «Путь нагрузки»</a>. Плакаты <a href="#uzly-65">65</a>, <a href="#uzly-72">72</a>.</p>
  </div></section>`;
}
// Массы — из таблиц характеристик на сайте; размахи — Русская Википедия (см. KLASS.SPAN_SRC).
const LACS=[['il-28','Ил-28',23200,21.45],['tu-154','Ту-154 (Ту-154М)',100000,37.55],['an-24','Ан-24',21000,29.2],['mig-15','МиГ-15',6105,10.08],['a-20','A-20',13608,18.69],['p-63','P-63',4763,11.62],['yak-25','Як-25',9450,10.94],['a-27m','А-27М',750,10.12]];
function calc(m,b,n,dist){
  const L=b/2,Y=n*m*G/2,N=60,Q=[],M=[];
  // q(z): равномерно q0, эллиптически q0·√(1−(z/L)²), z от корня
  const qf=dist==='e'?(z=>4*Y/(Math.PI*L)*Math.sqrt(Math.max(0,1-(z/L)**2))):(z=>Y/L);
  for(let i=0;i<=N;i++){const z=L*i/N;let q=0,mm=0;const K=200;for(let k=0;k<K;k++){const zz=z+(L-z)*(k+.5)/K,w=qf(zz)*(L-z)/K;q+=w;mm+=w*(zz-z)}Q.push([z,q]);M.push([z,mm])}
  return {L,Y,Q,M,q:qf};
}
function labDraw(root){
  const v=k=>parseFloat(root.querySelector(`[data-l="${k}"]`).value)||0;
  const m=v('m'),b=v('b'),n=v('n'),h=v('h'),sg=v('s'),dist=root.querySelector('input[name=ld]:checked').value;
  root.querySelector('[data-o="n"]').textContent=nf(n,1);
  const bad=[['m',m],['b',b],['h',h],['s',sg]].filter(x=>!(x[1]>0)).map(x=>x[0]);
  root.querySelectorAll('[data-l]').forEach(i=>bad.includes(i.dataset.l)?i.setAttribute('aria-invalid','true'):i.removeAttribute('aria-invalid'));
  if(bad.length){root.querySelector('[data-lsvg]').innerHTML='';root.querySelector('[data-lres]').innerHTML='<dt>Введите положительные числа во всех полях.</dt>';chainDraw(root,false);return}
  const r=calc(m,b,n,dist),Q0=r.Q[0][1],M0=r.M[0][1],Nc=M0/h,F=Nc/(sg*1e6)*1e4;chainDraw(root,true,m,n,r.L,dist,M0);
  const X=z=>70+500*z/r.L,qmax=Math.max(...r.Q.map((_,i)=>r.q(r.L*i/60)));
  let s=`<text x="10" y="22" font-size="13">q</text><text x="10" y="170" font-size="13">Q</text><text x="10" y="318" font-size="13">M</text>`;
  s+=`<rect x="58" y="20" width="12" height="110" fill="#222"/><line x1="70" y1="100" x2="570" y2="100" stroke="#222" stroke-width="5"/>`;
  let pq='M70 92';for(let i=0;i<=60;i++){const z=r.L*i/60;pq+=` L${X(z).toFixed(1)} ${(92-62*r.q(z)/qmax).toFixed(1)}`}pq+=' L570 92 Z';
  s+=`<path d="${pq}" fill="#e9e5dc" stroke="#222" stroke-width="1.2"/>`;
  const plot=(A,y0,col)=>{const mx=A[0][1]||1;let p=`M70 ${y0}`;A.forEach(([z,val])=>p+=` L${X(z).toFixed(1)} ${(y0-100*val/mx).toFixed(1)}`);return `<line x1="70" y1="${y0}" x2="570" y2="${y0}" stroke="#222" stroke-width="1"/><path d="${p} L570 ${y0} Z" fill="${col}" stroke="#222" stroke-width="1.4"/>`};
  s+=plot(r.Q,250,'#e9e5dc')+`<text x="76" y="${150+4}" font-size="13">${nf(Q0/1000,1)} кН</text>`;
  s+=plot(r.M,395,'#f1ddd6')+`<text x="76" y="${295+4}" font-size="13">${nf(M0/1000,1)} кН·м</text>`;
  s+=`<text x="570" y="122" font-size="12" text-anchor="end">конец крыла</text><text x="74" y="122" font-size="12">корень</text>`;
  root.querySelector('[data-lsvg]').innerHTML=s;
  root.querySelector('[data-lres]').innerHTML=[
   ['Подъёмная сила полукрыла Y = n·m·g / 2',nf(r.Y/1000,1)+' кН'],
   ['Перерезывающая сила у корня Q',nf(Q0/1000,1)+' кН'],
   ['Изгибающий момент у корня M',nf(M0/1000,1)+' кН·м'],
   ['Усилие в поясе лонжерона N ≈ M / H',nf(Nc/1000,0)+' кН'],
   ['Площадь сечения пояса F = N / σ',nf(F,1)+' см²']].map(([a,b])=>`<dt>${a}</dt><dd>${b}</dd>`).join('');
}

/* ---------- 4. Практикум по вариантам ---------- */
const PV=[['il-28',3.5,0.62],['tu-154',2.5,1.1],['an-24',2.5,0.75],['mig-15',8,0.32],['a-20',3.5,0.55],['p-63',7,0.38],['yak-25',7,0.4],['a-27m',3.8,0.16]];
function praktikum(){
  const rows=PV.map(([slug,n,h],i)=>{const a=LACS.find(x=>x[0]===slug),[,nm,m,b]=a;
    const ru=calc(m,b,n,'u'),re=calc(m,b,n,'e'),Mu=ru.M[0][1],Me=re.M[0][1];
    const ans=[['Y',nf(ru.Y/1000,1)+' кН'],['Q у корня',nf(ru.Q[0][1]/1000,1)+' кН'],['M (равномерно) = Y·L/2',nf(Mu/1000,1)+' кН·м'],['M (эллипс) = 4·Y·L/(3π)',nf(Me/1000,1)+' кН·м'],['N = M/H (эллипс)',nf(Me/h/1000,0)+' кН'],['F при σ = 400 МПа',nf(Me/h/400e6*1e4,1)+' см²']];
    return `<article class="pvar"><h2>Вариант ${i+1}. ${esc(nm)}</h2>
    <table class="pdat"><tr><th>Масса m</th><td>${nf(m)} кг</td></tr><tr><th>Размах b</th><td>${nf(b,2)} м</td></tr><tr><th>Перегрузка n</th><td>${nf(n,1)}</td></tr><tr><th>Высота лонжерона H</th><td>${nf(h,2)} м</td></tr></table>
    <div class="ans"${TEACH?'':' hidden'}><table class="pans">${ans.map(([a,b])=>`<tr><th>${a}</th><td>${b}</td></tr>`).join('')}</table></div>
    <p class="small"><a href="#${slug}">Страница самолёта</a> · <a href="#laboratoriya-nagruzki" data-labv="${slug}|${n}|${h}">Проверить в лаборатории</a></p></article>`}).join('');
  return `<section class="band"><div class="wrap">${crumbs('Практикум по вариантам')}<h1>Практикум: нагрузки на крыло</h1><div class="ktop"><button type="button" class="btn" onclick="print()">Печать</button>${teachBtn()}</div>
  <h2>Задание</h2><ol><li>Найдите подъёмную силу полукрыла Y = n·m·g / 2 (g = 9,81 м/с²).</li><li>Найдите перерезывающую силу у корня и изгибающий момент при равномерном распределении: Q = Y, M = Y·L/2, где L = b/2.</li><li>Найдите момент при эллиптическом распределении: M = 4·Y·L / (3π). Объясните, почему он меньше.</li><li>Найдите усилие в поясе лонжерона N = M / H и площадь пояса при σ = 400 МПа.</li><li>Назовите элементы, которые воспринимают Q, M и крутящий момент, и покажите их на плакате 65 или 72.</li></ol>
  <p class="note">Масса — из таблицы характеристик самолёта на сайте, размах — по Русской Википедии (у А-27М — по странице самолёта). Перегрузка и высота лонжерона заданы условием задачи. Крыло считается прямым, фюзеляж подъёмной силы не создаёт.</p>
  <h2>Критерии</h2><table class="pans"><tr><th>Отлично</th><td>все пять пунктов, единицы измерения, ответ на вопрос 3 с эпюрами</td></tr><tr><th>Хорошо</th><td>расчёт верен, объяснение неполное</td></tr><tr><th>Удовлетворительно</th><td>верны пункты 1–2</td></tr></table>
  <div class="pvars">${rows}</div></div></section>`;
}

/* ---------- 5. Оперение: разбор темы, экскурсия на 3 минуты, занятие на 45 минут ---------- */
const EN=()=>window.LANG==='en',L=(r,e)=>EN()?e:r;
const CN='http://cnit.ssau.ru/operenie/';
const tick=(x,y,tx,ty,n,k)=>`<line x1="${x}" y1="${y}" x2="${tx}" y2="${ty}" stroke="#222" stroke-width="${1.2*k}"/><circle cx="${x}" cy="${y}" r="${3*k}" fill="#222"/><circle cx="${tx}" cy="${ty}" r="${13*k}" fill="#fff" stroke="#222" stroke-width="${1.4*k}"/><text x="${tx}" y="${ty+5*k}" text-anchor="middle" font-size="${15*k}" font-weight="600">${n}</text>`;
const pic=(f,W,H,alt,over)=>`<svg class="tpic" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(alt)}" font-family="Golos Text, sans-serif"><image href="img/${f}" width="${W}" height="${H}"/>${over||''}</svg>`;
const T182=()=>pic('sch/18-2.svg',1344,1026,L('Хвостовая часть Ил-28, вид сбоку, с выносками','Il-28 tail section, side view, with callouts'),tick(552.0,432.0,360.0,228.0,'1',2.4)+tick(948.0,216.0,1176.0,216.0,'2',2.4)+tick(576.0,583.2,1200.0,516.0,'3',2.4));
const T3V=()=>pic('il-28-3v.svg',2500,1400,L('Ил-28 в трёх видах','Il-28, three views'));
const ask=(q,o,e,a,back)=>`<div class="ecase tq" data-e="${e}"><p><b>${q}</b></p><div class="qo">${o.map((t,j)=>`<button type="button" data-j="${j}">${t}</button>`).join('')}</div><p class="eres" role="status" hidden></p><div class="ans"${TEACH?'':' hidden'}><p>${a}</p>${back||''}</div></div>`;
function theme(){
  return `<section class="kon ktema" id="tema" data-noi18n><h3 class="dh">${L('Разбор темы: схемы оперения','Worked topic: tail unit layouts')}</h3>
  <p><b>${L('Цель.','Goal.')}</b> ${L('По виду сбоку и сзади определить схему оперения и объяснить, что она даёт и чем за это платят.','Identify the tail layout from the side and rear views and explain its benefit and its cost.')}</p>
  <p><b>${L('Термин.','Term.')}</b> ${L('Схема оперения — число его поверхностей и их взаимное расположение. Если стабилизатор стоит на конце киля, оперение называют Т-образным.','The tail layout is the number of its surfaces and their relative position. If the stabilizer sits on top of the fin, the layout is called a T-tail.')}</p>
  <figure class="dfig"><img src="img/dia/operenie-tipy.svg" alt="${L('Обычное, Т-образное, крестообразное и V-образное оперение: вид сбоку и сзади','Conventional, T-, cruciform and V-tail: side and rear views')}" data-zoom></figure>
  <p><b>${L('Задача.','Task.')}</b> ${L('Откройте чертежи <a href="#il-28-chertezhi">Ил-28</a>, <a href="#tu-154-chertezhi">Ту-154</a> и <a href="#mig-15-chertezhi">МиГ-15</a>. Для каждого найдите место крепления стабилизатора и назовите схему.','Open the drawings of the <a href="#il-28-chertezhi">Il-28</a>, <a href="#tu-154-chertezhi">Tu-154</a> and <a href="#mig-15-chertezhi">MiG-15</a>. Find where the stabilizer is attached on each and name the layout.')}</p>
  ${ask(L('Почему киль при Т-образном оперении делают прочнее и тяжелее, чем при обычном?','Why is the fin of a T-tail stronger and heavier than that of a conventional tail?'),
    [L('На него передаются нагрузки стабилизатора','It also carries the stabilizer loads'),L('На нём нет руля направления','It has no rudder'),L('Он стоит в спутной струе крыла','It sits in the wing wake')],0,
    L('Стабилизатор закреплён на вершине киля, поэтому его нагрузки проходят через киль к фюзеляжу. Руль направления у Т-образного оперения есть. В спутную струю крыла может попасть стабилизатор обычной схемы: наверх его поднимают, чтобы увести из этой струи.','The stabilizer is attached to the fin tip, so its loads pass through the fin into the fuselage. A T-tail does have a rudder. It is the stabilizer of a conventional tail that can fall into the wing wake; it is raised to keep it out of that flow.'))}
  <p class="small">${L('По учебнику','Based on the textbook')}: <a href="#uchebnik-operenie-o1-2">${L('1.2 Формы оперения','1.2 Tail unit shapes')}</a>, <a href="${CN}o1_2.htm" target="_blank" rel="noopener">${L('эта страница в прежнем кабинете','the same page on the former site')}</a>. ${L('Плакат','Poster')} <a href="#uzly-18">18</a>, <a href="#zanyatiya-ekskursiya">${L('экскурсия на 3 минуты','3-minute tour')}</a>.</p></section>`;
}
function tour(){
  return `<section class="band" data-noi18n><div class="wrap tles"><div class="crumbs"><a href="#zanyatiya">${L('Занятия в классе','Classroom lessons')}</a> / ${L('Экскурсия на 3 минуты','3-minute tour')}</div><h1>${L('Вертикальное оперение за 3 минуты','The vertical tail in 3 minutes')}</h1>
  <p>${L('Начните у <a href="#uzly-18">плаката 18</a> «Ил-28: оперение и характеристики».','Start at <a href="#uzly-18">poster 18</a>, “Il-28: tail unit and data”.')}</p>
  <h2 id="ts1">${L('Найдите киль и руль направления','Find the fin and the rudder')}</h2>${T182()}
  <p>${L('1 — киль, он неподвижен. 2 — руль направления, он подвешен к килю сзади и отклоняется педалями. 3 — стабилизатор. Киль и руль направления вместе — вертикальное оперение.','1 is the fixed fin. 2 is the rudder, hinged to the back of the fin and moved by the pedals. 3 is the stabilizer. The fin and rudder together form the vertical tail.')}</p>
  <h2>${L('Тот же киль на общем виде','The same fin on the general view')}</h2>${T3V()}
  <p>${L('На виде сбоку киль виден целиком. На видах спереди и сверху он превращается в узкую полосу в плоскости симметрии самолёта.','The side view shows the whole fin. In the front and top views it becomes a narrow strip in the plane of symmetry.')}</p>
  <h2>${L('Чем отличается горизонтальное','How the horizontal tail differs')}</h2>
  <p>${L('Вертикальное оперение отвечает за путевую устойчивость и управляемость: нос влево и вправо. Горизонтальное, то есть стабилизатор с рулём высоты, — за продольную: нос вверх и вниз.','The vertical tail provides directional stability and control: nose left and right. The horizontal tail, that is the stabilizer with the elevator, provides longitudinal stability and control: nose up and down.')}</p>
  <h2>${L('Один вопрос','One question')}</h2>
  ${ask(L('Какую поверхность на первом рисунке отклоняют педали?','Which surface in the first drawing do the pedals move?'),[L('1','1'),L('2','2'),L('3','3')],1,
    L('Педали отклоняют руль направления, на рисунке это 2. Боковая сила на хвосте поворачивает нос самолёта. Киль 1 неподвижен, стабилизатор 3 относится к продольному управлению.','The pedals move the rudder, number 2. The side force on the tail turns the nose. The fin, 1, is fixed; the stabilizer, 3, belongs to pitch control.'),
    `<p><button type="button" class="btn" data-to="ts1">${L('Вернуться к рисунку','Back to the drawing')}</button></p>`)}
  <h2>${L('Дальше','Next')}</h2>
  <p>${L('Следующий объект — <a href="#uzly-21">плакат 21</a>: характеристики оперения Як-26. Сравните его киль с килем Ил-28. Отвечать на вопрос для перехода не обязательно.','The next object is <a href="#uzly-21">poster 21</a>, Yak-26 tail data. Compare its fin with that of the Il-28. You can move on without answering the question.')}</p>
  <p class="small"><a href="#kurs-operenie">${L('Глава «Оперение»','Chapter “Tail unit”')}</a> · <a href="#uchebnik-operenie-o1-1">${L('Учебник, 1.1 Оперение','Textbook, 1.1 Tail unit (in Russian)')}</a></p></div></section>`;
}
function les45(){
  const pl=[[5,L('Исходный вопрос','Opening question'),L('Куда действует сила на киль, когда отклонён руль направления? Студенты записывают предположение.','Which way does the force on the fin act when the rudder is deflected? Students write down a guess.')],
   [10,L('Сопоставление видов','Matching the views'),L('На трёх видах Ил-28 найти киль, стабилизатор и плоскость симметрии. Пункт 1 листа.','Find the fin, the stabilizer and the plane of symmetry on the three views of the Il-28. Item 1 of the sheet.')],
   [10,L('Поиск узла','Finding the unit'),L('У <a href="#uzly-18">плаката 18</a> назвать обозначенные элементы и их назначение. Пункты 2 и 3.','At <a href="#uzly-18">poster 18</a>, name the marked parts and their purpose. Items 2 and 3.')],
   [15,L('Расчёт','Calculation'),L('Момент в корне киля и усилие в поясе лонжерона. Пункт 4.','Moment at the fin root and spar cap force. Item 4.')],
   [5,L('Объяснение','Explanation'),L('Вернуться к исходному вопросу и исправить свою запись. Пункт 5.','Return to the opening question and correct the first answer. Item 5.')]];
  const ln=n=>'<span class="wl1"></span>'.repeat(n);
  const key=[[L('1. Три вида','1. Three views'),L('Киль на виде сбоку показан целиком, спереди и сверху — узкой полосой в плоскости симметрии. Стабилизатор целиком виден сверху.','The fin is fully visible from the side and is a narrow strip in the front and top views. The stabilizer is fully visible from above.'),L('Отмечают стабилизатор вместо киля на виде спереди.','Marking the stabilizer instead of the fin in the front view.'),L('Киль верно отмечен на всех трёх видах.','The fin is marked correctly in all three views.')],
   [L('2. Элементы','2. Parts'),L('1 — киль, 2 — руль направления, 3 — стабилизатор.','1 — fin, 2 — rudder, 3 — stabilizer.'),L('Путают руль направления с рулём высоты, киль называют стабилизатором.','Confusing the rudder with the elevator, or calling the fin a stabilizer.'),L('Все три названия точны.','All three names are exact.')],
   [L('3. Функция и нагрузка','3. Function and load'),L('Киль даёт путевую устойчивость, руль направления — путевую управляемость. Воздушная нагрузка действует поперёк плоскости киля: на виде спереди стрелка горизонтальна.','The fin gives directional stability, the rudder directional control. The air load acts across the plane of the fin: in the front view the arrow is horizontal.'),L('Рисуют стрелку вдоль киля или вниз, как вес.','Drawing the arrow along the fin or downwards like weight.'),L('Направление стрелки верно, функция связана с поворотом носа влево и вправо.','The arrow is correct and the function is linked to turning the nose left and right.')],
   [L('4. Расчёт','4. Calculation'),L('Q = Z = 20 кН; M = Z·h = 20·1,8 = 36 кН·м; N = M/H = 36/0,3 = 120 кН. Один пояс растянут, другой сжат.','Q = Z = 20 kN; M = Z·h = 20·1.8 = 36 kN·m; N = M/H = 36/0.3 = 120 kN. One cap is in tension, the other in compression.'),L('Умножают на H вместо деления, теряют единицы измерения.','Multiplying by H instead of dividing; losing the units.'),L('Верны M и N, указаны единицы, назван растянутый или сжатый пояс.','M and N are correct, with units, and the cap in tension or compression is named.')],
   [L('5. Вывод','5. Conclusion'),L('Боковая сила на хвосте создаёт момент относительно центра масс и поворачивает нос. Киль работает как консоль, наибольший момент — у корня.','The side force on the tail creates a moment about the centre of mass and turns the nose. The fin works as a cantilever with the largest moment at the root.'),L('Говорят «руль толкает самолёт вбок» без плеча и момента.','Saying “the rudder pushes the aircraft sideways” without a lever arm or moment.'),L('Названы сила, плечо и место наибольшего момента.','The force, the arm and the place of the largest moment are named.')]];
  return `<section class="band" data-noi18n><div class="wrap tles"><div class="lnop"><div class="crumbs"><a href="#zanyatiya">${L('Занятия в классе','Classroom lessons')}</a> / ${L('Занятие на 45 минут','45-minute lesson')}</div><h1>${L('Оперение: занятие на 45 минут','Tail unit: a 45-minute lesson')}</h1>
  <p>${L('Для первого курса. До начала раздайте студентам лист A4, ответов на нём нет.','For first-year students. Hand out the A4 sheet before the lesson; it has no answers.')}</p>
  <div class="ktop"><button type="button" class="btn blue" data-lprint="list">${L('Печать листа','Print the sheet')}</button>${`<button type="button" class="btn kteach" data-teach aria-pressed="${TEACH}">${tl()}</button>`}</div>
  <h2>${L('План','Plan')}</h2><table class="pans lplan">${pl.map(([m,t,d])=>`<tr><th scope="row">${m} ${L('мин','min')}</th><td><b>${t}.</b> ${d}</td></tr>`).join('')}</table></div>
  <div class="lsheet"><h2>${L('Лист студента: вертикальное оперение Ил-28','Student sheet: Il-28 vertical tail')}</h2>
  <p class="lname">${L('Фамилия, группа','Name, group')} <span></span> ${L('Дата','Date')} <span></span></p>
  <div class="lcols"><div><p><b>1.</b> ${L('Обведите киль на каждом из трёх видов.','Circle the fin in each of the three views.')}</p>${T3V()}</div>
  <div><p><b>2.</b> ${L('Назовите элементы 1, 2 и 3.','Name parts 1, 2 and 3.')}</p>${T182()}</div></div>${ln(1)}
  <p><b>3.</b> ${L('Для чего нужны элементы 1 и 2? Покажите стрелкой на виде спереди, куда действует нагрузка при отклонённом руле направления.','What are parts 1 and 2 for? In the front view, draw an arrow showing the load when the rudder is deflected.')}</p>${ln(2)}
  <p><b>4.</b> ${L('Боковая сила на киле Z = 20 кН приложена на высоте h = 1,8 м от корня. Высота лонжерона у корня H = 0,3 м. Найдите поперечную силу Q и момент M в корне, усилие в поясе N = M/H. Числа заданы условием задачи, это не данные Ил-28.','A side force Z = 20 kN acts on the fin at h = 1.8 m above the root. The spar depth at the root is H = 0.3 m. Find the shear force Q and moment M at the root and the cap force N = M/H. The numbers are set for the exercise; they are not Il-28 data.')}</p>${ln(3)}
  <p><b>5.</b> ${L('Почему отклонение руля поворачивает нос самолёта и где киль нагружен сильнее всего?','Why does rudder deflection turn the nose, and where is the fin loaded most?')}</p>${ln(2)}</div>
  <div class="ans lkey"${TEACH?'':' hidden'}><h2>${L('Ключ преподавателя','Teacher key')}</h2><p><button type="button" class="btn" data-lprint="key">${L('Печать ключа','Print the key')}</button></p>
  <div class="lkt">${key.map(([t,a,e,k])=>`<h3>${t}</h3><p>${a}</p><p><b>${L('Типичная ошибка.','Typical mistake.')}</b> ${e}</p><p><b>${L('Зачтено, если','Accept if')}:</b> ${k[0].toLowerCase()+k.slice(1)}</p>`).join('')}</div></div>
  <p class="small lnop">${L('После занятия','After the lesson')}: <a href="#testy-operenie-nach">${L('тест по теме','topic test')}</a>, <a href="#kurs-operenie">${L('глава «Оперение»','chapter “Tail unit”')}</a>, <a href="#raschet-izgib">${L('расчёт на изгиб','bending calculator')}</a>.</p></div></section>`;
}
const tl=()=>TEACH?L('Скрыть ответы','Hide answers'):L('Режим преподавателя','Teacher mode');
document.addEventListener('click',e=>{const b=e.target.closest('[data-lprint]');if(!b)return;document.body.dataset.lp=b.dataset.lprint;const off=()=>{delete document.body.dataset.lp;removeEventListener('afterprint',off)};addEventListener('afterprint',off);print()});

/* Старшие курсы: одни и те же m, n, L в трёх расчётах, затем меняется только высота сечения */
const SEC3={B:250,tf:50,tw:10},HS=[500,600,700];
const sig3=(M,H)=>{const {B,tf,tw}=SEC3,h=H-2*tf,I=B*H**3/12-(B-tw)*h**3/12;return M*1e3*H/2/I};
function chain(){
  return `<div data-noi18n data-chain><h2>${L('Задача: от нагрузки к напряжению','Exercise: from load to stress')}</h2>
  <ol class="lpath"><li>${L('Запишите M у корня из лаборатории.','Write down M at the root from this page.')}</li>
  <li>${L('Откройте расчёт крыла с теми же m, n, распределением и длиной L = b/2 и сравните M. Обе величины эксплуатационные и должны совпасть с точностью до 0,1 %.','Open the wing calculator with the same m, n, distribution and length L = b/2 and compare M. Both are limit loads and must agree to within 0.1%.')}<br><button type="button" class="btn blue" data-chgo>${L('Перейти к расчёту крыла','Go to the wing calculator')}</button> <span class="small" data-chv></span></li>
  <li>${L('Под результатом нажмите «Проверить лонжерон на изгиб»: момент перейдёт сам. Сечение уже задано: двутавр 600 мм, полки 250×50 мм, стенка 10 мм, Д16Т. Он условно заменяет весь силовой набор корневого сечения.','Below the result, choose the spar bending check: the moment is carried over. The section is preset: an I-beam 600 mm deep, 250×50 mm flanges, 10 mm web, D16T alloy. It stands in for the whole primary structure of the root section.')}</li>
  <li>${L('Измените только высоту H: 500, 600 и 700 мм. Запишите напряжение и запас. Объясните разницу.','Change only the depth H: 500, 600 and 700 mm. Record the stress and the margin. Explain the difference.')}</li></ol>
  <p><button type="button" class="btn kteach" data-teach aria-pressed="${TEACH}">${tl()}</button></p>
  <div class="ans"${TEACH?'':' hidden'}><table class="pans"><tr><th>H, ${L('мм','mm')}</th><th>σ, ${L('МПа','MPa')}</th></tr>${HS.map(h=>`<tr><td>${h}</td><td data-chs="${h}"></td></tr>`).join('')}</table>
  <p>${L('Момент один и тот же, а плечо между полками растёт, поэтому усилие в полках и напряжение падают. Момент сопротивления растёт почти пропорционально H, масса — только за счёт стенки. Типичная ошибка: изменить вместе с H толщину полок или перенести расчётный момент и умножить на f второй раз.','The moment is the same, but the arm between the flanges grows, so the flange force and the stress fall. The section modulus grows almost in proportion to H, while mass grows only through the web. Typical mistakes: changing the flange thickness together with H, or carrying over the ultimate moment and applying f twice.')}</p></div></div>`;
}
function chainDraw(root,ok,m,n,Ln,dist,M0){
  const c=document.querySelector('[data-chain]');if(!c)return;const b=c.querySelector('[data-chgo]'),d=b.dataset;b.disabled=!ok;
  c.querySelectorAll('[data-chs]').forEach(x=>x.textContent=ok?nf(sig3(M0,+x.dataset.chs),1):'');
  c.querySelector('[data-chv]').textContent=ok?`m = ${nf(m)} ${L('кг','kg')}, n = ${nf(n,1)}, L = ${nf(Ln,3)} ${L('м','m')}, M = ${nf(M0/1000,1)} ${L('кН·м','kN·m')}`:'';
  if(!ok){delete d.rcGo;return}
  Object.assign(d,{rcGo:'krylo',ac:root.querySelector('[data-l=ac]').value,wm:m,wn:n,wl:+Ln.toFixed(4),wd:dist==='e'?'ell':'uni',wf:1.5,f:1.5,shape:'ibeam',mat:'d16t',basis:'sv',H:600,B:SEC3.B,tf:SEC3.tf,tw:SEC3.tw});
}

/* ---------- 0. Хаб ---------- */
function hub(){
  const T=[['auditoriya','План аудитории 117','Все плакаты на стенах. Нажатие открывает страницу плаката, как QR-код.'],['trenazher-oshibki','Найди ошибку','Девять схем и утверждений, в каждом одна ошибка.'],['laboratoriya-nagruzki','Путь нагрузки','Эпюры Q и M для крыла самолётов класса.'],['praktikum','Практикум по вариантам','Восемь вариантов расчёта крыла с критериями.'],['zanyatiya-ekskursiya','Экскурсия на 3 минуты','Вертикальное оперение: от плаката 18 к общему виду Ил-28.'],['zanyatiya-45','Занятие на 45 минут','Оперение: план, лист A4 для студентов и ключ преподавателя.']];
  return `<section class="band"><div class="wrap"><h1>Занятия в классе</h1><ul class="zlist">${T.map(([h,t,p])=>`<li><a href="#${h}"><b>${t}</b><span>${p}</span></a></li>`).join('')}</ul>
  <p class="small">Тесты по уровням — в разделе <a href="#testy">Тесты</a>, учебные листы — в <a href="atlas.html">атласе</a>.</p>${topics()}</div></section>`;
}
/* Занятия по темам: глава курса, плакаты в классе, листы атласа и тест одной строкой (22.12.2026) */
function topics(){
  const en=window.LANG==='en',L=(r,e)=>en?e:r;
  const TP=[['obshchie','Общие сведения о самолёте','General aircraft data','kurs-obshchie',[23],[1,2,3,4,5,6]],
    ['fyuzelyazh','Фюзеляж и компоновка','Fuselage and layout','kurs-fyuzelyazh',[61,70,75,78],[7,8]],
    ['krylo','Крыло','Wing','kurs-krylo',[10,53,54,56,65,66,72,73,74,84],[9,10,13,14,15,16,17,19]],
    ['operenie','Оперение','Tail unit','kurs-operenie',[18,21],[3,18]],
    ['shassi','Шасси','Landing gear','kurs-shassi',[24,25,26,27,28,29,31,37,38,39,40,41,42,43,44,45,46,64,83],[11,12]],
    ['upravlenie','Система управления','Flight controls','kurs-upravlenie',[32,33,34,35,36,47,48,49,50,51,52,57,58,60,62,63,71,76,77,79,80,81],[20,21,22,23,24,25,26]],
    ['silovaya','Силовая установка','Powerplant','kurs-silovaya',[55],[27,28,29,30,31,32,33]],
    ['sistemy','Бортовые системы','Aircraft systems','sp-sistemy',[59,68,69],[]]];
  const two=n=>String(n).padStart(2,'0');
  return `<div data-noi18n><h2 style="margin-top:36px">${L('Занятия по темам','Lessons by topic')}</h2>
  <p>${L('Для каждой темы курса: глава с теорией, плакаты этой темы в аудитории 117 (на странице плаката есть объяснение и вопрос), листы атласа и тест начального уровня.','For each topic: the course chapter, the posters on this topic in room 117 (each poster page has an explanation and a question), atlas sheets and an entry-level test. Atlas sheets are in Russian.')}</p>
  <ul class="ztopics">${TP.map(([k,r,e,ch,ps,at])=>`<li><b><a href="#${ch}">${L(r,e)}</a></b><br>${L('Плакаты','Posters')}: ${ps.map(n=>`<a href="#uzly-${n}">${n}</a>`).join(', ')}${at.length?`<br>${L('Листы атласа','Atlas sheets')}: ${at.map(n=>`<a href="atlas.html#s${n}">${two(n)}</a>`).join(', ')}`:''}<br><a href="#testy-${k}-nach">${L('Тест по теме','Topic test')}</a></li>`).join('')}</ul></div>`;
}

const R={zanyatiya:hub,auditoriya:plan,'trenazher-oshibki':oshibka,'laboratoriya-nagruzki':lab,praktikum,'zanyatiya-ekskursiya':tour,'zanyatiya-45':les45};
window.KLASS={match:h=>h in R,render:h=>R[h](),theme,SPAN_SRC:'ru.wikipedia.org, статьи о самолётах'};

/* ---------- поведение ---------- */
document.addEventListener('click',e=>{
  const t=e.target.closest('[data-teach]');if(t){TEACH=!TEACH;try{sessionStorage.setItem('teach',TEACH?'1':'0')}catch(_){}
    document.querySelectorAll('.ans').forEach(a=>a.hidden=!TEACH);document.querySelectorAll('[data-teach]').forEach(b=>{b.textContent=b.closest('[data-noi18n]')?tl():TEACH?'Скрыть ответы':'Режим преподавателя';b.setAttribute('aria-pressed',TEACH)});return}
  const ob=e.target.closest('.ecase .qo button');if(ob){const c=ob.closest('.ecase');if(c.dataset.done)return;c.dataset.done=1;const ok=+ob.dataset.j===+c.dataset.e;
    c.querySelectorAll('.qo button').forEach(b=>{b.disabled=true;if(+b.dataset.j===+c.dataset.e)b.classList.add('ok')});if(!ok)ob.classList.add('no');
    const r=c.querySelector('.eres');r.hidden=false;r.textContent=c.closest('[data-noi18n]')?(ok?L('Верно.','Correct.'):L('Неверно.','Not correct.')):ok?'Верно.':'Неверно.';c.querySelector('.ans').hidden=false;
    const d=document.querySelectorAll('.ecase[data-done]').length,g=document.querySelectorAll('.ecase .qo button.ok:not(.no)').length;
    const right=[...document.querySelectorAll('.ecase[data-done]')].filter(x=>!x.querySelector('.no')).length;
    const sc=document.querySelector('[data-score]');if(sc){sc.textContent=window.LANG==='en'?`Answered ${d} of ${ERR.length}, ${right} correct`:`Отвечено ${d} из ${ERR.length}, верно ${right}`;document.querySelector('[data-eagain]').hidden=false}return}
  if(e.target.closest('[data-eagain]')){document.querySelectorAll('.ecase[data-done]').forEach(c=>{delete c.dataset.done;c.querySelectorAll('.qo button').forEach(b=>{b.disabled=false;b.classList.remove('ok','no')});c.querySelector('.eres').hidden=true;c.querySelector('.ans').hidden=!TEACH});
    const sc=document.querySelector('[data-score]');sc.textContent=window.LANG==='en'?`Answered 0 of ${ERR.length}`:`Отвечено 0 из ${ERR.length}`;e.target.hidden=true;scrollTo(0,0);return}
  const lv=e.target.closest('[data-labv]');if(lv){sessionStorage.setItem('labv',lv.dataset.labv)}
  const lg=e.target.closest('[data-cat]');if(lg){const on=!lg.classList.contains('on');document.querySelectorAll('[data-cat]').forEach(b=>b.classList.remove('on'));const svg=document.querySelector('.room');if(on)lg.classList.add('on');if(svg){svg.dataset.f=on?lg.dataset.cat:''}}
});
function info(el){const box=document.querySelector('[data-rinfo]');if(!box||!el)return;box.innerHTML=`<a href="${el.getAttribute('href')}">${esc(el.dataset.t)}</a>`;document.querySelectorAll('.pslot.hl').forEach(x=>x.classList.remove('hl'));el.classList.add('hl')}
document.addEventListener('mouseover',e=>{const s=e.target.closest&&e.target.closest('.pslot');if(s)info(s)});
document.addEventListener('focusin',e=>{const s=e.target.closest&&e.target.closest('.pslot');if(s)info(s)});
document.addEventListener('input',e=>{
  if(e.target.matches('[data-rfind]')){const n=e.target.value.trim();const s=document.querySelector(`.pslot[data-pk="p${n}"]`);if(s)info(s);else{document.querySelectorAll('.pslot.hl').forEach(x=>x.classList.remove('hl'));const b=document.querySelector('[data-rinfo]');if(b&&n)b.textContent=`Плаката ${n} нет в списке.`}return}
  const lab=e.target.closest('[data-lab]');if(lab){if(e.target.matches('[data-l=ac]')){const a=LACS.find(x=>x[0]===e.target.value);if(a){lab.querySelector('[data-l=m]').value=a[2];lab.querySelector('[data-l=b]').value=a[3]}}
    else if(e.target.matches('[data-l=m],[data-l=b]'))lab.querySelector('[data-l=ac]').value='';labDraw(lab)}
});
document.addEventListener('change',e=>{const lab=e.target.closest('[data-lab]');if(lab)labDraw(lab)});
new MutationObserver(()=>{const lab=document.querySelector('[data-lab]:not([data-ready])');if(!lab)return;lab.dataset.ready=1;
  let v=null;try{v=sessionStorage.getItem('labv');sessionStorage.removeItem('labv')}catch(_){}
  if(v){const [s,n,h]=v.split('|'),a=LACS.find(x=>x[0]===s);if(a){lab.querySelector('[data-l=ac]').value=s;lab.querySelector('[data-l=m]').value=a[2];lab.querySelector('[data-l=b]').value=a[3];lab.querySelector('[data-l=n]').value=n;lab.querySelector('[data-l=h]').value=h;lab.querySelector('input[name=ld][value=e]').checked=true}}
  labDraw(lab)}).observe(document.getElementById('app')||document.body,{childList:true,subtree:true});

const css=document.createElement('style');css.textContent=`
.ktop{display:flex;gap:12px;align-items:center;justify-content:space-between;flex-wrap:wrap;margin:8px 0 20px}
.ecase{border-top:1px solid var(--rule);padding:22px 0}.ecase h2{font-size:22px;margin:0 0 12px}
.esvg{display:block;width:100%;max-width:560px;height:auto;background:#fff;border:1px solid var(--rule);border-radius:3px;margin:0 0 14px}
.ecase .qo{max-width:640px}.ecase .qo button.ok{border-color:#2e6b3a;background:#e7f1e8}.ecase .qo button.no{border-color:var(--red);background:#f7e4df}
.eres{font-weight:600;margin:10px 0 4px}.ans{margin:8px 0;padding:10px 14px;border-left:3px solid var(--ink);background:var(--soft)}
.room{display:block;width:100%;height:auto;background:#fff;border:1px solid var(--rule);border-radius:3px}
.roomw{overflow-x:auto}@media(max-width:700px){.roomw .room{width:860px;max-width:none}}@media print{.roomw .room{width:100%!important}}
.room .rm{fill:#faf8f3;stroke:#222;stroke-width:3}.room .desks rect{fill:none;stroke:#b9b2a5;stroke-width:1.2}.room .wl{font:500 15px "Golos Text";fill:#6d675d}
.pslot rect{fill:#fff;stroke:#222;stroke-width:1.2}.pslot text{font:600 13px "Golos Text";fill:#222;pointer-events:none}.pslot text.sm{font-size:10px;font-weight:500}
.pslot:hover rect,.pslot:focus rect,.pslot.hl rect{fill:#222}.pslot:hover text,.pslot:focus text,.pslot.hl text{fill:#fff}
.pslot.c-ac rect{stroke-width:2}.room[data-f] .pslot{opacity:.18}.room[data-f=ac] .c-ac,.room[data-f=wing] .c-wing,.room[data-f=body] .c-body,.room[data-f=gear] .c-gear,.room[data-f=control] .c-control,.room[data-f=sys] .c-sys{opacity:1}
.rtools{display:flex;gap:16px;flex-wrap:wrap;align-items:end;margin:6px 0 14px}.rfind{display:grid;gap:4px;font-size:14px}.rfind input{width:110px;padding:8px;border:1px solid var(--rule);border-radius:3px;font:inherit}
.lgs{display:flex;gap:6px;flex-wrap:wrap}.rlg{font:inherit;font-size:14px;padding:6px 10px;border:1px solid var(--rule);border-radius:3px;background:var(--bg);color:var(--ink);cursor:pointer}.rlg.on{background:var(--ink);color:var(--bg)}.rlg i{display:none}
.rinfo{margin:10px 0 0;min-height:1.6em}.wlist{border-bottom:1px solid var(--rule);padding:10px 0}.wlist summary{cursor:pointer;font-weight:600}.wlist ul{columns:2;column-gap:32px;margin:10px 0 0;padding-left:0;list-style:none}.wlist li{break-inside:avoid;padding:3px 0}
.lab{display:grid;grid-template-columns:300px minmax(0,1fr);gap:28px;align-items:start}.lctl{display:grid;gap:12px}.lctl label{display:grid;gap:4px;font-size:14px}
.lctl input[type=number],.lctl select{padding:8px;border:1px solid var(--rule);border-radius:3px;font:inherit;background:var(--bg);color:var(--ink)}.lctl fieldset{border:1px solid var(--rule);border-radius:3px;padding:8px 12px}.lctl .rb{display:flex;gap:8px;align-items:center}
.lctl output{font-weight:600}.lsvg{display:block;width:100%;height:auto;background:#fff;border:1px solid var(--rule);border-radius:3px}
.lres{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:6px 16px;margin:14px 0}.lres dt{color:var(--mute)}.lres dd{margin:0;font-weight:600;text-align:right;font-variant-numeric:tabular-nums}
.lpath li{margin:6px 0}
.pvars{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;margin-top:20px}.pvar{border:1px solid var(--rule);border-radius:3px;padding:16px}.pvar h2{font-size:20px;margin:0 0 10px}.pvar p,.ecase p,.zlist span{text-align:left;hyphens:manual}.pdat td,.pans td{white-space:nowrap}
.pdat,.pans{border-collapse:collapse;width:100%;font-size:15px}.pdat th,.pdat td,.pans th,.pans td{border:1px solid var(--rule);padding:6px 8px;text-align:left}.pdat th,.pans th{font-weight:500;color:var(--mute)}
.ztopics{list-style:none;padding:0;margin:0;border-top:1px solid var(--rule)}.ztopics li{padding:14px 0;border-bottom:1px solid var(--rule);line-height:1.7}.ztopics b{font-size:19px;font-weight:500}.zlist{list-style:none;padding:0;margin:0;border-top:1px solid var(--rule)}.zlist a{display:grid;gap:4px;padding:16px 0;border-bottom:1px solid var(--rule);text-decoration:none;color:var(--ink)}.zlist b{font-size:20px;font-weight:500}.zlist span{color:var(--mute)}.zlist a:hover b{color:var(--red-t)}
@media(max-width:860px){.lab{grid-template-columns:minmax(0,1fr)}.pvars{grid-template-columns:minmax(0,1fr)}.wlist ul{columns:1}}
.tpic{display:block;width:100%;max-width:640px;height:auto;background:#fff;border:1px solid var(--rule);margin:0 0 14px}
.tq{border-top:0;padding:6px 0}.lab [aria-invalid]{border-color:var(--red)!important}.lplan td{white-space:normal!important}.lplan th{white-space:nowrap}
.lsheet{border-top:1px solid var(--rule);margin-top:24px;padding-top:8px}.lcols{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}.wl1{display:block;border-bottom:1px solid #999;height:30px}.lsheet .lname{text-align:left}.lname span{display:inline-block;border-bottom:1px solid #999;width:min(220px,60vw);margin-right:16px}
@media(max-width:700px){.pdat td,.pans td,.pdat th,.pans th{white-space:normal}.lcols{grid-template-columns:minmax(0,1fr)}}
@media print{.lnop{display:none!important}.lsheet{border:0;margin:0;padding:0;font-size:11pt}.lsheet h2{margin:0 0 6px;font-size:15pt}.lsheet p{margin:6px 0}.lsheet .lcols{grid-template-columns:repeat(2,minmax(0,1fr));gap:8mm}.lsheet .tpic{border:0;margin:0;max-height:62mm}.wl1{height:9mm}.lkey{display:none!important}body[data-lp=key] .lsheet{display:none!important}body[data-lp=key] .lkey{display:block!important;border:0;background:none;padding:0}.lkey button{display:none}.ktop,.site-head,header,footer,nav{display:none!important}.pvar{break-inside:avoid}}`;
document.head.appendChild(css);
})();
