/* Плакат 26 «Основная опора шасси МиГ-23» — образец интерактивного плаката и задание для студента.
   Номера и подписи — по оригиналу на стене (подписи с выносками на фото плаката, фрагмент 26-1).
   Схема: img/uzly2/26-scheme.svg (собирается tools/uzly26/build.py из перерисовки 26-1).
   Ответы студента никуда не отправляются и не сохраняются: всё живёт только на открытой странице. */
(function(){
const LEG=[[1,'Верхний щиток'],[2,'Механизм верхнего щитка'],[3,'Цилиндр подъёма'],[4,'Ось вращения'],[5,'Балка'],[6,'Кинематический замок'],[7,'Указатель обжатия амортизатора'],[8,'Полувилка']];
const NOTE={1:'Щиток (створка), связанный с опорой механизмом 2. На схеме показан штриховой линией.',
2:'Рычаги и тяги, которые передают движение опоры на верхний щиток.',
3:'Силовой цилиндр, который поворачивает опору при уборке и выпуске. Это привод.',
4:'На оригинале ось показана штрихпунктирной линией: вокруг неё поворачивается опора при уборке.',
5:'Основной силовой элемент опоры: соединяет узел крепления с полувилкой колеса.',
6:'Звено между балкой и полувилкой. Удерживает положение элементов опоры. Это фиксация.',
7:'Показывает, насколько обжат амортизатор под нагрузкой.',
8:'Рычаг, на котором стоит колесо (полувилка: колесо закреплено с одной стороны).'};
const VER='Версия задания 1.0 от 19.12.2026';
let SVG=null,sel=0,view='s',zoom=1,full=false,teach=false,hide=false,variant=1,ans={},done={};
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function load(){if(SVG)return Promise.resolve(SVG);return fetch('img/uzly2/26-scheme.svg').then(r=>r.text()).then(t=>{SVG=t;return t})}

/* ---------- задание ---------- */
const FIND={1:[3,6,5,7],2:[2,4,8,1]};   // вариант 1 — входная проверка, вариант 2 — итоговая (те же типы элементов: привод, фиксация/ось, силовой элемент, мелкая деталь)
const Q={
1:[{q:'Какой элемент на схеме поворачивает опору при уборке и выпуске?',o:['3 — цилиндр подъёма','5 — балка','6 — кинематический замок','8 — полувилка'],a:0,
    r:'Привод — то, что создаёт движение. На схеме это цилиндр подъёма (3): по схеме он соединён с балкой и, меняя длину, поворачивает опору вокруг оси (4).'},
   {q:'Какой элемент на схеме удерживает положение звеньев опоры, а не двигает её?',o:['3 — цилиндр подъёма','6 — кинематический замок','2 — механизм верхнего щитка','7 — указатель обжатия'],a:1,
    r:'Фиксация — то, что удерживает уже достигнутое положение. По подписи на плакате эту роль выполняет кинематический замок (6). Цилиндр (3) двигает, замок держит.'}],
2:[{q:'Какой элемент передаёт движение опоры на верхний щиток?',o:['1 — верхний щиток','2 — механизм верхнего щитка','4 — ось вращения','7 — указатель обжатия'],a:1,
    r:'Механизм верхнего щитка (2) — тяги и рычаги. Сам он не создаёт усилия: он передаёт движение, которое создаёт цилиндр подъёма (3).'},
   {q:'Чем по назначению различаются цилиндр подъёма (3) и кинематический замок (6)?',o:['Оба только двигают опору','Цилиндр двигает опору, замок удерживает положение','Оба только показывают положение опоры','Цилиндр удерживает, замок двигает'],a:1,
    r:'Привод (3) нужен, чтобы изменить положение, фиксация (6) — чтобы сохранить его без участия привода.'}]};
const TRANSFER={t:'Перенос на другой чертёж: плакат 44 «Цилиндр подъёма и выпуска основного шасси» (Ту-104)',
  q:'На плакате 44 привод и фиксация объединены в одном агрегате: гидроцилиндр и схема работы шарикового замка «при подъёме шасси» и «при выпуске шасси». Что в этом агрегате — привод, а что — фиксация?',
  o:['Привод — поршень с штоком гидроцилиндра, фиксация — шариковый замок в крайних положениях','Привод — шариковый замок, фиксация — поршень','Привода нет, это только замок','Фиксация — масло в полостях цилиндра, замок не нужен'],a:0,
  r:'По подписям плаката 44: цилиндр перемещает шток (привод), а шариковый замок запирает шток в крайних положениях — при подъёме и при выпуске (фиксация). Тот же принцип, что на МиГ-23, но в одном агрегате.'};
const LATER={t:'Отложенное задание (через 1–2 недели, без подсказок)',
  q:'Откройте плакат 43 «Механизм распора передней ноги» (Ту-124). Найдите на нём узел, который удерживает выпущенную ногу, и объясните письменно в 2–3 предложениях, чем он по назначению отличается от цилиндра подъёма (3) на плакате 26.',
  key:'Ключ для преподавателя: по надписи на плакате 43 механизм распора работает «при выпущенной передней ноге» — это фиксация. Цилиндр подъёма (3) на плакате 26 — привод. Засчитывается ответ, где студент сам называет обе роли и опирается на надписи плаката, а не на память.'};
const RUB=[['У1. Находит элемент по названию на схеме','0 — ни одного или 1 из 4; 1 — 2–3 из 4; 2 — 4 из 4'],
 ['У2. Различает привод и фиксацию по схеме','0 — оба ответа неверны; 1 — один верный; 2 — оба верных и студент устно объясняет выбор'],
 ['У3. Переносит различие на другой агрегат','0 — неверно; 1 — верно, без объяснения; 2 — верно и с опорой на подписи чертежа']];

function legendHTML(){return `<ol class="u26leg" aria-label="Обозначения">${LEG.map(([n,t])=>`<li><button type="button" data-u26="${n}" aria-pressed="${sel===n}" class="${sel===n?'on':''}"><b>${n}</b><span class="u26nm">${hide?'?':esc(t)}</span></button></li>`).join('')}</ol>`}
function stageHTML(){
  if(view==='s')return `<div class="u26svgw" style="--z:${zoom}">${SVG||'<p class="mute">Загружаю схему…</p>'}</div>`;
  const f={a:'img/uzly2/26-3d1.svg',b:'img/uzly2/26-3d2.svg',p:'img/uzly2/26-2.jpg',o:null}[view];
  const cap={a:'3D-рендер, вид 1. Номера нанесены на рендер и совпадают с легендой.',b:'3D-рендер, вид 2. Номера 3, 4, 5.',p:'Фото фрагмента плаката: МиГ-23 на земле и при посадке.'}[view];
  return `<figure class="u26fig"><img src="${f}" alt="${esc(cap)}" data-zoom><figcaption class="small mute">${cap}</figcaption></figure>`}
function infoHTML(){if(!sel)return `<p class="small mute">Нажмите номер на схеме или в списке. Клавиши: Tab — по номерам, ↑ ↓ — по списку, Esc — сброс.</p>`;
  return `<div class="u26info" aria-live="polite"><b>${sel}. ${hide?'?':esc(LEG[sel-1][1])}</b><p class="small">${hide?'Обозначения скрыты преподавателем.':esc(NOTE[sel])}</p></div>`}
function taskHTML(){
  const F=FIND[variant],Qs=Q[variant];
  const fi=F.map((n,i)=>{const r=ans['f'+i];return `<li>Покажите на схеме: <b>${esc(LEG[n-1][1])}</b> ${done.f?`<span class="${r===n?'ok':'bad'}">${r?`выбрано ${r}`:'не выбрано'} · ${r===n?'верно':'верно: '+n}</span>`:`<button type="button" class="btn small" data-u26pick="${i}">${r?`выбрано: ${r} — выбрать снова`:'выбрать на схеме'}</button>`}</li>`}).join('');
  const qq=(arr,pre)=>arr.map((x,i)=>{const k=pre+i,r=ans[k],d=done[pre];return `<fieldset class="u26q"><legend>${esc(x.q)}</legend>${x.o.map((o,j)=>`<label><input type="radio" name="${k}" value="${j}" ${r===j?'checked':''} ${d?'disabled':''}> ${esc(o)}</label>`).join('')}${d?`<p class="small ${r===x.a?'ok':'bad'}">${r===x.a?'Верно.':'Неверно.'} ${esc(x.r)}</p>`:''}</fieldset>`}).join('');
  return `<section class="band u26task" id="u26task"><div class="wrap">
  <h2>Задание к плакату 26</h2>
  <p class="small mute">${VER}. Задание выполняется на этой странице; ответы никуда не отправляются и не сохраняются, регистрация не нужна. Эффективность задания не проверялась: варианты 1 и 2 подготовлены, чтобы сравнить результат до и после занятия.</p>
  <div class="chips" role="group" aria-label="Вариант"><button class="chip${variant===1?' on':''}" data-u26v="1" aria-pressed="${variant===1}">Вариант 1 — входная проверка</button><button class="chip${variant===2?' on':''}" data-u26v="2" aria-pressed="${variant===2}">Вариант 2 — итоговая проверка</button></div>
  <h3>Измеряемые умения</h3><ul class="small"><li>У1 — находить элемент конструкции по названию на схеме;</li><li>У2 — различать привод (создаёт движение) и фиксацию (удерживает положение);</li><li>У3 — переносить это различие на другой агрегат.</li></ul>
  <h3>Часть 1. Найдите элементы (У1)</h3><p class="small">Нажмите «выбрать на схеме», затем номер на схеме выше. Для честной проверки преподаватель может скрыть обозначения.</p><ol class="u26find">${fi}</ol>
  ${done.f?'':`<p><button type="button" class="btn" data-u26chk="f">Проверить часть 1</button></p>`}
  <h3>Часть 2. Привод и фиксация (У2)</h3>${qq(Qs,'q')}${done.q?'':`<p><button type="button" class="btn" data-u26chk="q">Проверить часть 2</button></p>`}
  <h3>Часть 3. ${esc(TRANSFER.t)} (У3)</h3><p class="small"><a href="#uzly-44">Открыть плакат 44</a></p>${qq([TRANSFER],'t')}${done.t?'':`<p><button type="button" class="btn" data-u26chk="t">Проверить часть 3</button></p>`}
  ${done.f&&done.q&&done.t?`<div class="u26score"><b>Итог: ${score()}</b> <span class="small mute">(для самопроверки; в часть У2 и У3 «2 балла» ставит преподаватель после устного объяснения)</span></div>`:''}
  <h3>Критерии оценки</h3><table class="u26rub"><thead><tr><th>Умение</th><th>Баллы</th></tr></thead><tbody>${RUB.map(r=>`<tr><td>${r[0]}</td><td>${r[1]}</td></tr>`).join('')}</tbody></table>
  <h3>${esc(LATER.t)}</h3><p>${esc(LATER.q)}</p><p class="small"><a href="#uzly-43">Открыть плакат 43</a></p>${teach?`<p class="small u26key">${esc(LATER.key)}</p>`:''}
  <h3>Для экскурсии</h3><p>Одно наблюдение у стены: найдите на плакате колесо и полувилку (8). Колесо держится на полувилке только с одной стороны — отсюда и название «полувилка».</p>
  <div class="u26teach"><h3>Режим преподавателя</h3>
  <label><input type="checkbox" data-u26t ${teach?'checked':''}> Показать ключи и разбор</label>
  <label><input type="checkbox" data-u26h ${hide?'checked':''}> Скрыть обозначения (номера остаются, названия заменяются на «?»)</label>
  <p><button type="button" class="btn" data-u26print>Печатный лист (вариант ${variant})</button> <button type="button" class="btn" data-u26reset2>Начать задание заново</button></p>
  ${teach?`<p class="small u26key">Ключ варианта ${variant}: часть 1 — ${FIND[variant].join(', ')}; часть 2 — ${Q[variant].map(x=>x.o[x.a]).join('; ')}; часть 3 — ${TRANSFER.o[TRANSFER.a]}.</p>`:''}</div>
  <div class="u26print" aria-hidden="true"><h2>Плакат 26. Основная опора шасси МиГ-23 — вариант ${variant}</h2><p>ФИО и группа: ____________________ Дата: ________ · ${VER}</p>
  <p><b>1.</b> Впишите номера элементов на схеме: ${FIND[variant].map(n=>`${esc(LEG[n-1][1])} — ____`).join('; ')}.</p>
  ${Qs.map((x,i)=>`<p><b>${i+2}.</b> ${esc(x.q)}<br>${x.o.map(o=>'□ '+esc(o)).join('<br>')}</p>`).join('')}
  <p><b>4.</b> ${esc(TRANSFER.q)}<br>_____________________________________________<br>_____________________________________________</p></div>
  </div></section>`}
function score(){const F=FIND[variant];const u1=F.filter((n,i)=>ans['f'+i]===n).length;const s1=u1===4?2:u1>=2?1:0;
  const u2=Q[variant].filter((x,i)=>ans['q'+i]===x.a).length;const s2=u2===2?2:u2===1?1:0;const s3=ans.t0===TRANSFER.a?1:0;
  return `У1: ${s1} из 2 (найдено ${u1} из 4) · У2: верных ответов ${u2} из 2 · У3: ${s3?'верно':'неверно'}`}

/* ---------- страница ---------- */
function render(p,ch){
  if(!SVG)load().then(()=>{if(location.hash==='#uzly-26')paint()});
  const ord=SITE.posters.map(x=>x[0]).sort((x,y)=>x-y),oi=ord.indexOf(26),pv=ord[oi-1],nx=ord[oi+1];
  const d=(window.UZ&&UZ.d&&UZ.d[26])||[];
  return `<section class="band uhero uph2 u26hero"><div class="wrap"><div class="crumbs"><a href="#uzly">Узлы и системы</a> / Шасси / Плакат 26</div>
   <div class="uptop"><div><span class="ueb">Шасси · МиГ-23</span><div class="u26title"><span class="u26no">26</span><h1>Основная опора шасси МиГ-23</h1></div></div>
   <nav class="upnav" aria-label="Соседние плакаты">${pv?`<a href="#uzly-${pv}">← ${pv}</a>`:''}${nx?`<a href="#uzly-${nx}">${nx} →</a>`:''}</nav></div></div></section>
  <section class="band"><div class="wrap"><div class="u26 ${sel?'sel':''} ${full?'full':''} ${hide?'hidden':''}" id="u26">
   <div class="u26main">
    <div class="u26bar" role="tablist" aria-label="Вид">${[['s','Схема с плаката'],['a','3D, вид 1'],['b','3D, вид 2'],['p','Фото с плаката']].map(([k,t])=>`<button type="button" role="tab" aria-selected="${view===k}" class="chip${view===k?' on':''}" data-u26view="${k}">${t}</button>`).join('')}
     <span class="u26tools">${view==='s'?`<button type="button" class="chip" data-u26z="-1" aria-label="Уменьшить">−</button><button type="button" class="chip" data-u26z="1" aria-label="Увеличить">+</button>`:''}<button type="button" class="chip" data-u26full aria-pressed="${full}">${full?'Закрыть':'Во весь экран'}</button><button type="button" class="chip" data-u26reset>Сбросить</button></span></div>
    <div class="u26stage" id="u26stage">${stageHTML()}</div>
    <p class="small mute">Схема перерисована с плаката; номера стоят там, где на оригинале были подписи с выносками. Подсветка работает на схеме; на 3D-видах номера нанесены на рендер.</p>
   </div>
   <aside class="u26side"><h2 class="small">Обозначения</h2><div id="u26leg">${legendHTML()}</div><div id="u26info">${infoHTML()}</div>
    ${d.length?`<details class="udata"><summary>Параметры самолёта с плаката</summary><dl class="udl">${d[0][1].map(([k,v])=>`<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join('')}</dl><p class="small mute">Переписано с фотографии плаката.</p></details>`:''}
    <details class="udata"><summary>Как проверены позиции</summary><ul class="small"><li>1, 2, 3, 5, 6, 7, 8 — конец выноски совпадает с подписью на оригинале (фрагмент 26-1).</li><li>4 — на оригинале «ось вращения» — штрихпунктирная линия к правому узлу крепления; на 3D-виде 2 номер 4 указывает на этот узел. Направление оси на рендере условное.</li><li>На 3D-видах номера 1–8 сверены с оригиналом по месту; форма деталей в 3D упрощена.</li></ul></details>
    <p class="small"><a href="#mig-23">МиГ-23 на сайте</a>${ch?` · Теория: <a href="#kurs-${ch.slug}">${esc(ch.title)}</a>`:''}</p>
    <details class="uphoto"><summary>Фото схемы на стене</summary><img ${PS('img/uzly/26.jpg')} alt="Фото схемы плаката 26 на стене" loading="lazy" data-zoom></details>
   </aside></div></div></section>${taskHTML()}`}
function paint(){if(location.hash==='#uzly-26'){const y=scrollY;const q=document.querySelector('#app .qrband');route();const app=document.getElementById('app');if(q&&app&&!app.querySelector('.qrband')){const f=app.querySelector('section.band:not(.u26hero)')||app.firstElementChild;f&&f.before(q)}scrollTo(0,y)}}
function upd(){const u=document.getElementById('u26');if(!u)return;
  u.classList.toggle('sel',!!sel);u.querySelectorAll('[data-part]').forEach(e=>e.classList.toggle('hl',+e.dataset.part===sel));
  u.querySelectorAll('[data-lead]').forEach(e=>e.classList.toggle('hl',+e.dataset.lead===sel));
  u.querySelectorAll('[data-mk]').forEach(e=>{e.classList.toggle('hl',+e.dataset.mk===sel);e.setAttribute('aria-pressed',+e.dataset.mk===sel)});
  document.getElementById('u26leg').innerHTML=legendHTML();document.getElementById('u26info').innerHTML=infoHTML()}
function pick(n){if(PICK!==null){ans['f'+PICK]=n;PICK=null;document.getElementById('u26task').outerHTML=taskHTML();sel=n;upd();const t=document.getElementById('u26task');t&&t.scrollIntoView({block:'start'});return}
  sel=sel===n?0:n;upd()}
let PICK=null;
document.addEventListener('click',e=>{if(location.hash!=='#uzly-26')return;const t=e.target;
  const mk=t.closest('[data-mk],[data-part]');if(mk&&mk.closest('#u26')){pick(+(mk.dataset.mk||mk.dataset.part));return}
  const b=t.closest('[data-u26]');if(b){const n=+b.dataset.u26;pick(n);if(PICK===null){const nb=document.querySelector(`#u26leg [data-u26="${n}"]`);nb&&nb.focus()}return}
  const v=t.closest('[data-u26view]');if(v){view=v.dataset.u26view;paint();return}
  const z=t.closest('[data-u26z]');if(z){zoom=Math.max(1,Math.min(3,zoom+(+z.dataset.u26z)*.5));const w=document.querySelector('.u26svgw');w&&w.style.setProperty('--z',zoom);return}
  if(t.closest('[data-u26full]')){full=!full;paint();return}
  if(t.closest('[data-u26reset]')){sel=0;zoom=1;upd();const w=document.querySelector('.u26svgw');w&&w.style.setProperty('--z',1);return}
  if(t.closest('[data-u26reset2]')){ans={};done={};PICK=null;document.getElementById('u26task').outerHTML=taskHTML();return}
  const vv=t.closest('[data-u26v]');if(vv){variant=+vv.dataset.u26v;ans={};done={};PICK=null;document.getElementById('u26task').outerHTML=taskHTML();return}
  const pk=t.closest('[data-u26pick]');if(pk){PICK=+pk.dataset.u26pick;if(view!=='s'){view='s';paint()}document.getElementById('u26').scrollIntoView({block:'start'});const i=document.getElementById('u26info');if(i)i.innerHTML=`<p class="small"><b>Выберите на схеме:</b> ${esc(LEG[FIND[variant][PICK]-1][1])}</p>`;return}
  const ck=t.closest('[data-u26chk]');if(ck){const k=ck.dataset.u26chk;document.querySelectorAll('#u26task input[type=radio]:checked').forEach(r=>ans[r.name]=+r.value);done[k]=1;document.getElementById('u26task').outerHTML=taskHTML();return}
  if(t.closest('[data-u26print]')){sel=0;PICK=null;upd();document.body.classList.add('u26printing');setTimeout(()=>{print();document.body.classList.remove('u26printing')},50);return}
});
document.addEventListener('change',e=>{if(location.hash!=='#uzly-26')return;const t=e.target;
  if(t.matches('[data-u26t]')){teach=t.checked;document.getElementById('u26task').outerHTML=taskHTML()}
  else if(t.matches('[data-u26h]')){hide=t.checked;document.getElementById('u26').classList.toggle('hidden',hide);document.getElementById('u26task').outerHTML=taskHTML();upd()}
  else if(t.matches('#u26task input[type=radio]')){ans[t.name]=+t.value}});
document.addEventListener('keydown',e=>{if(location.hash!=='#uzly-26')return;
  if(e.key==='Escape'){if(full){full=false;paint();return}sel=0;PICK=null;upd();return}
  const mk=e.target.closest&&e.target.closest('[data-mk]');if(mk&&(e.key==='Enter'||e.key===' ')){e.preventDefault();pick(+mk.dataset.mk);return}
  const lb=e.target.closest&&e.target.closest('[data-u26]');if(lb&&(e.key==='ArrowDown'||e.key==='ArrowUp')){e.preventDefault();const n=+lb.dataset.u26+(e.key==='ArrowDown'?1:-1);const m=n<1?8:n>8?1:n;sel=m;upd();const nb=document.querySelector(`[data-u26="${m}"]`);nb&&nb.focus()}});
const st=document.createElement('style');st.textContent=`
.u26title{display:flex;align-items:baseline;gap:14px}.u26no{font-size:56px;font-weight:700;line-height:1;color:var(--red,#c8102e)}
@media(max-width:600px){.u26title{display:block}.u26no{display:block;font-size:44px;margin:4px 0 2px}.u26title h1{margin-top:0}}
.u26{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(260px,1fr);gap:28px;align-items:start}
@media(max-width:860px){.u26{grid-template-columns:1fr}}
.u26bar{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:10px}.u26tools{margin-left:auto;display:flex;gap:6px;flex-wrap:wrap}
.u26stage{border:1px solid var(--rule,#d5dbe3);border-radius:4px;background:#fff;overflow:auto;max-height:82vh}
.u26svgw{width:calc(100% * var(--z,1));}.u26svgw svg{display:block;width:100%;height:auto}
.u26fig{margin:0;padding:10px}.u26fig img{width:100%;height:auto;display:block;max-height:78vh;object-fit:contain}
.uz26svg .ld{fill:none;stroke:#111;stroke-width:2.2}
.uz26svg .mk{cursor:pointer}.uz26svg .mk circle{fill:#fff;stroke:#111;stroke-width:4}.uz26svg .mk circle.hit{fill:transparent;stroke:none}.uz26svg .mk text{font:700 54px 'Golos Text',Arial,sans-serif;text-anchor:middle;fill:#111;pointer-events:none}
.uz26svg .mk:hover circle:not(.hit),.uz26svg .mk:focus circle:not(.hit){stroke:var(--blue,#2C609C);stroke-width:7}.uz26svg .mk:focus{outline:none}
.uz26svg [data-part]{cursor:pointer;transition:opacity .15s}
.u26.sel .uz26svg [data-part]:not(.hl){opacity:.28}
.uz26svg .hl,.uz26svg .hl *{stroke:var(--red,#c8102e)!important}.uz26svg rect.hl,.uz26svg path.w.hl,.uz26svg circle.w.hl,.uz26svg ellipse.w.hl,.uz26svg g.w.hl>*{fill:#fde8eb!important}
.uz26svg .ld.hl{stroke-width:5}.uz26svg .mk.hl circle:not(.hit){fill:var(--red,#c8102e);stroke:var(--red,#c8102e)}.uz26svg .mk.hl text{fill:#fff}
.u26leg{list-style:none;margin:0 0 12px;padding:0;display:grid;gap:4px}
.u26leg button{display:flex;gap:10px;align-items:center;width:100%;text-align:left;background:#fff;border:1px solid var(--rule,#d5dbe3);border-radius:4px;padding:7px 10px;font:inherit;cursor:pointer;color:inherit}
.u26leg b{display:inline-grid;place-items:center;min-width:28px;height:28px;border:2px solid #111;border-radius:50%;font-size:14px}
.u26leg button.on{border-color:var(--red,#c8102e);background:#fdf3f4}.u26leg button.on b{background:var(--red,#c8102e);border-color:var(--red,#c8102e);color:#fff}
.u26leg button:focus-visible{outline:3px solid var(--blue,#2C609C);outline-offset:1px}
.u26info{border-left:3px solid var(--red,#c8102e);padding:4px 10px;margin-bottom:12px}
.u26.full{position:fixed;inset:0;z-index:1000;background:#fff;padding:14px;overflow:auto;grid-template-columns:minmax(0,3fr) minmax(240px,1fr)}
.u26.full .u26stage{max-height:calc(100vh - 90px)}
@media(max-width:860px){.u26.full{grid-template-columns:1fr}}
.u26task h3{margin-top:24px}.u26q{border:1px solid var(--rule,#d5dbe3);border-radius:4px;padding:10px 14px;margin:10px 0}.u26q legend{font-weight:600;padding:0 4px}.u26q label{display:block;margin:4px 0}
.u26task .ok{color:#1f7a4d}.u26task .bad{color:var(--red,#c8102e)}.u26find li{margin:6px 0}
.u26rub{border-collapse:collapse;font-size:14px}.u26rub td,.u26rub th{border:1px solid var(--rule,#d5dbe3);padding:6px 10px;text-align:left;vertical-align:top}
.u26teach{margin-top:28px;padding:14px;border:1px dashed var(--rule,#9aa);border-radius:4px}.u26teach label{display:block;margin:6px 0}
.u26key{background:#f4f6f9;padding:8px 10px;border-radius:4px}.u26score{margin:16px 0;padding:10px;background:#f4f6f9;border-radius:4px}
.u26print{display:none}
@media print{body.u26printing .u26task>.wrap>*:not(.u26print){display:none!important}body.u26printing .u26print{display:block!important}
 body.u26printing .u26hero,body.u26printing .u26side,body.u26printing .u26bar,body.u26printing .u26main>p{display:none!important}
 body.u26printing .u26{display:block}body.u26printing .u26stage{border:0;max-height:none;overflow:visible}body.u26printing .uz26svg{max-height:150mm;width:auto;margin:0 auto}
 body.u26printing .uz26svg [data-part]{opacity:1!important}body.u26printing .uz26svg .hl{fill:none!important;stroke:#111!important}body.u26printing .uz26svg .mk.hl circle:not(.hit){fill:#fff!important;stroke:#111!important}body.u26printing .uz26svg .mk.hl text{fill:#111!important}body.u26printing header,body.u26printing .site-header,body.u26printing #readprog,body.u26printing footer,body.u26printing .qrbar{display:none!important}
 .u26stage{max-height:none!important;overflow:visible!important}.u26teach,.u26tools,.chips{display:none!important}}`;
document.head.appendChild(st);
window.UZ26={render};
{const t=document.createElement('script');t.src='uzlytx.js';t.defer=true;document.head.appendChild(t);}
})();
