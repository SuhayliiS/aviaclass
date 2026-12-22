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
  const svg=`<svg class="room" viewBox="0 0 1200 760" role="img" aria-label="План аудитории 117"><rect class="rm" x="${X0}" y="${Y0}" width="${RW}" height="${RH}"/>${lbl}<g class="desks">${[0,1,2,3].map(r=>[0,1,2].map(c=>`<rect x="${X0+250+c*230}" y="${Y0+170+r*85}" width="180" height="44"/>`).join('')).join('')}<rect x="${X0+420}" y="${Y0+92}" width="240" height="40"/></g>${g}</svg>`;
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
   <p class="eres" hidden></p><p class="ans"${TEACH?'':' hidden'}><b>Ответ: ${'АБВГД'[q.e]}.</b> ${esc(q.a)}</p>
   <p class="small">Глава: <a href="#kurs-${q.ch}">${esc((S.course||[]).find(c=>c.slug===q.ch)?.title||'')}</a>${q.P.length?` · плакаты ${q.P.map(n=>`<a href="#uzly-${n}">${n}</a>`).join(', ')}`:''}</p></article>`).join('');
  return `<section class="band"><div class="wrap">${crumbs('Найди ошибку')}<h1>Найди ошибку на схеме</h1><div class="ktop"><span class="mute" data-score>Отвечено 0 из ${ERR.length}</span>${teachBtn()}</div>${cards}</div></section>`;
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
  if(!(m>0&&b>0&&h>0&&sg>0))return;
  const r=calc(m,b,n,dist),Q0=r.Q[0][1],M0=r.M[0][1],Nc=M0/h,F=Nc/(sg*1e6)*1e4;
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

/* ---------- 0. Хаб ---------- */
function hub(){
  const T=[['auditoriya','План аудитории 117','Все плакаты на стенах. Нажатие открывает страницу плаката, как QR-код.'],['trenazher-oshibki','Найди ошибку','Девять схем и утверждений, в каждом одна ошибка.'],['laboratoriya-nagruzki','Путь нагрузки','Эпюры Q и M для крыла самолётов класса.'],['praktikum','Практикум по вариантам','Восемь вариантов расчёта крыла с критериями.']];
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

const R={zanyatiya:hub,auditoriya:plan,'trenazher-oshibki':oshibka,'laboratoriya-nagruzki':lab,praktikum};
window.KLASS={match:h=>h in R,render:h=>R[h](),SPAN_SRC:'ru.wikipedia.org, статьи о самолётах'};

/* ---------- поведение ---------- */
document.addEventListener('click',e=>{
  const t=e.target.closest('[data-teach]');if(t){TEACH=!TEACH;try{sessionStorage.setItem('teach',TEACH?'1':'0')}catch(_){}
    document.querySelectorAll('.ans').forEach(a=>a.hidden=!TEACH);document.querySelectorAll('[data-teach]').forEach(b=>{b.textContent=TEACH?'Скрыть ответы':'Режим преподавателя';b.setAttribute('aria-pressed',TEACH)});return}
  const ob=e.target.closest('.ecase .qo button');if(ob){const c=ob.closest('.ecase');if(c.dataset.done)return;c.dataset.done=1;const ok=+ob.dataset.j===+c.dataset.e;
    c.querySelectorAll('.qo button').forEach(b=>{b.disabled=true;if(+b.dataset.j===+c.dataset.e)b.classList.add('ok')});if(!ok)ob.classList.add('no');
    const r=c.querySelector('.eres');r.hidden=false;r.textContent=ok?'Верно.':'Неверно.';c.querySelector('.ans').hidden=false;
    const d=document.querySelectorAll('.ecase[data-done]').length,g=document.querySelectorAll('.ecase .qo button.ok:not(.no)').length;
    const right=[...document.querySelectorAll('.ecase[data-done]')].filter(x=>!x.querySelector('.no')).length;
    const sc=document.querySelector('[data-score]');if(sc)sc.textContent=`Отвечено ${d} из ${ERR.length}, верно ${right}`;return}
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
@media print{.ktop,.site-head,header,footer,nav{display:none!important}.pvar{break-inside:avoid}}`;
document.head.appendChild(css);
})();
