/* calc.js — расчётный модуль виртуального кабинета (ВКР, раздел 3.5; ТЗ, этап 5).
   Подключается ПОСЛЕ основного inline-скрипта index.html: <script src="calc.js"></script>
   Самодостаточный: свои стили, свой адрес #raschet и #raschet-<вид>, пункт меню «Расчёты».
   index.html правится только одной строкой подключения. */
(()=>{
const $=s=>document.querySelector(s);
const E=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const g=9.80665;

/* ---------- стили ---------- */
const css=`
.rc-grp{font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:var(--mute);margin:18px 0 -10px}
.rc-intro{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:24px;align-items:stretch}.rc-intro .rc-box+.rc-box{margin-top:0}.rc-intro p{text-align:left}
.rc-anim{background:var(--soft);border-radius:4px}
@media (max-width:860px){.rc-intro{grid-template-columns:1fr}}
.rc-hero{padding-block:clamp(28px,4vw,56px) 8px}
.rc-tabs{display:flex;gap:6px;flex-wrap:wrap;margin:18px 0 6px}
.rc-tabs a{color:var(--ink);display:grid;gap:2px;text-decoration:none;padding:10px 14px;border:1px solid var(--rule);border-radius:4px;background:var(--bg);min-width:150px}
.rc-tabs a b{font-weight:500}.rc-tabs a span{font-size:13px;color:var(--mute);font-variant-numeric:tabular-nums}
.rc-tabs a.on{color:var(--ink);background:var(--soft);border-color:var(--ink);box-shadow:inset 0 -3px 0 var(--red)}
.rc{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:24px;align-items:start}
.rc-box{border:1px solid var(--rule);border-radius:4px;padding:18px 20px;background:var(--bg)}
.rc-box+.rc-box{margin-top:16px}
.rc-box h3{font-size:17px;margin-bottom:10px}
.rc-f{font-size:clamp(22px,2.6vw,30px);letter-spacing:.01em;margin:4px 0 10px;font-variant-numeric:tabular-nums}
.rc-fld{display:grid;grid-template-columns:minmax(0,1fr) 128px;gap:4px 10px;align-items:center;padding:7px 0;border-top:1px dashed var(--rule)}
.rc-fld:first-of-type{border-top:0}
.rc-fld label{font-size:15px;line-height:1.3}
.rc-fld.sl{grid-template-columns:1fr}.rc,.rc p,.rc li{text-align:left;hyphens:manual}
.rc-fld small{grid-column:1/-1;color:var(--mute);font-size:13px;line-height:1.35}
.rc-fld input,.rc-fld select,.rc-sel{width:100%;font:inherit;font-variant-numeric:tabular-nums;padding:7px 9px;border:1px solid var(--rule);border-radius:3px;background:var(--soft);color:var(--ink)}
.rc-fld input:focus,.rc-fld select:focus{outline:2px solid var(--red-l);outline-offset:0}
.rc-fld input.bad{border-color:var(--red);background:color-mix(in srgb,var(--red) 10%,var(--soft))}
.rc-u{color:var(--mute);font-size:13px}
.rc-row{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
.rc-row .btn{min-height:40px;font-size:15px;padding:0 16px}
.rc-res{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:4px 0 12px}
.rc-res div{background:var(--soft);border-radius:4px;padding:10px 12px}
.rc-res span{display:block;font-size:13px;color:var(--mute)}
.rc-res b{font-size:24px;font-weight:500;font-variant-numeric:tabular-nums}
.rc-res i{font-style:normal;font-size:14px;color:var(--mute);margin-left:4px}
.rc-ok,.rc-no,.rc-warn{display:flex;gap:10px;align-items:baseline;padding:10px 14px;border-radius:4px;margin:6px 0 12px;font-weight:500}
.rc-ok{background:color-mix(in srgb,#2e7d4f 14%,var(--bg));color:light-dark(#1f5c39,#8fd3aa)}
.rc-no{background:color-mix(in srgb,var(--red) 14%,var(--bg));color:var(--red-t)}
.rc-e{display:block;color:light-dark(#a3271b,#ff9b8f)!important;font-size:.85em;margin-top:3px}
#rc input.bad{border-color:light-dark(#a3271b,#ff9b8f)!important;outline:1px solid light-dark(#a3271b,#ff9b8f)}
.rc-warn{background:color-mix(in srgb,#c99a12 16%,var(--bg));color:light-dark(#6d5300,#f1cf6b)}
.rc-steps{margin:0;padding-left:22px;font-variant-numeric:tabular-nums}
.rc-steps li{margin:4px 0}
.rc-why p{margin-bottom:8px}
.rc-svg{width:100%;height:auto;display:block;margin:6px 0 2px}
.rc-svg text{font:13px "Golos Text",sans-serif;fill:var(--ink)}
.rc-svg .m{fill:var(--mute)}
.rc-err{color:var(--red-t);font-size:14px;margin:6px 0 0}
.rc-ai textarea{width:100%;min-height:150px;font:14px/1.45 "Golos Text",sans-serif;padding:10px;border:1px solid var(--rule);border-radius:4px;background:var(--soft);color:var(--ink)}
.rc-ai summary{cursor:pointer;font-weight:500}
.rc-note{font-size:14px;color:var(--mute)}
.rc-links{display:flex;gap:8px;flex-wrap:wrap}
.rc-links a{font-size:14px;padding:6px 12px;border-radius:4px;background:var(--soft);text-decoration:none}
@media (max-width:860px){.rc{grid-template-columns:1fr}.rc-tabs a{min-width:0;flex:1 1 140px}}
`;
document.head.insertAdjacentHTML('beforeend',`<style id="rc-css">${css}</style>`);

/* ---------- числа ---------- */
const fmt=(x,d)=>{if(!isFinite(x))return '—';const a=Math.abs(x);if(d==null)d=a>=1000?0:a>=100?1:a>=10?2:a>=1?3:a>=0.01?4:6;
  let s=x.toFixed(d);if(s.includes('.'))s=s.replace(/0+$/,'').replace(/\.$/,'');
  const [i,f]=s.split('.');return i.replace(/\B(?=(\d{3})+(?!\d))/g,' ').replace('-','\u2212')+(f?','+f:'')};
/* Строгий разбор: всё поле должно быть одним числом (12abc, 1,2,3 и пустое — не число). Запятая или точка как десятичный знак. */
const num=v=>{const t=String(v==null?'':v).replace(/[\s\u00a0\u202f]/g,'').replace(/^[\u2212\u2013]/,'-');if(!/^[+-]?(\d+([.,]\d+)?|[.,]\d+)$/.test(t))return NaN;const x=parseFloat(t.replace(',','.'));return isFinite(x)?x:NaN};

/* ---------- материалы (ориентировочные справочные значения) ---------- */
const MAT={
  d16t:{n:'Д16Т (дюралюминий)',sv:440,s02:290,E:72000,use:'обшивка, стрингеры, нервюры, полки лонжеронов'},
  v95t1:{n:'В95Т1 (высокопрочный алюминиевый)',sv:540,s02:470,E:70000,use:'сжатые панели крыла, полки лонжеронов'},
  amg6:{n:'АМг6 (алюминиево-магниевый)',sv:320,s02:160,E:71000,use:'сварные баки, трубопроводы, малонагруженные детали'},
  vt6:{n:'ВТ6 (титановый сплав)',sv:950,s02:850,E:115000,use:'узлы навески, детали у двигателя, крепёж'},
  x30:{n:'30ХГСА (сталь, термообработанная)',sv:1100,s02:850,E:210000,use:'узлы шасси, кронштейны, болты'},
  x30n2:{n:'30ХГСН2А (сталь высокопрочная)',sv:1600,s02:1300,E:210000,use:'стойки и цилиндры шасси, силовые болты'},
  own:{n:'Свои значения',sv:400,s02:300,E:70000,use:''}
};

/* ---------- состояние (общее для всех расчётов, чтобы переносить результаты) ---------- */
const DEF={shape:'ibeam',b:40,h:80,H:120,B:60,tf:8,tw:4,D:60,t:3,I:500,ym:60,A:10,Sm:50,bm:4,
  mat:'d16t',sv:440,s02:290,E:72000,basis:'sv',own:400,f:1.5,
  M:20,N:60,Q:40,l:800,mu:1,yq:-1,
  wm:23200,wn:4,wf:1.5,wl:9,wd:'ell',ac:'il-28',
  V:902,Hh:0,vq:39000,vS:6,vf:1.5};
let ST={...DEF};
try{const o=JSON.parse(localStorage.getItem('rc-state')||'{}');if(!('lac' in o))delete o.lm;Object.assign(ST,o)}catch(e){}
const save=()=>{try{localStorage.setItem('rc-state',JSON.stringify(ST))}catch(e){}};

/* ---------- сечение: набор горизонтальных полос [y0,y1,ширина] снизу вверх, мм ---------- */
const SHAPES={
  ibeam:{n:'Двутавр (лонжерон, балка пола)',f:[['H','Высота сечения H','мм'],['B','Ширина полки B','мм'],['tf','Толщина полки','мм'],['tw','Толщина стенки','мм']]},
  rect:{n:'Прямоугольник (сплошной брус, полоса)',f:[['b','Ширина b','мм'],['h','Высота h','мм']]},
  tavr:{n:'Тавр (стрингер, пояс нервюры)',f:[['H','Высота H','мм'],['B','Ширина полки B','мм'],['tf','Толщина полки','мм'],['tw','Толщина стенки','мм']]},
  tube:{n:'Труба (подкос, тяга, ось)',f:[['D','Наружный диаметр D','мм'],['t','Толщина стенки t','мм']]},
  manual:{n:'Задать характеристики вручную',f:[['I','Момент инерции I','см⁴'],['ym','Расстояние до крайнего волокна y','мм'],['A','Площадь A','см²'],['Sm','Статический момент S у нейтральной оси','см³'],['bm','Ширина b у нейтральной оси','мм']]}
};
function section(s){
  const err=[];let seg=[],Hs=0,tube=null;
  const pos=k=>{const v=num(s[k]);if(!(v>0))err.push(k);return v};
  if(s.shape==='rect'){const b=pos('b'),h=pos('h');seg=[[0,h,b]];Hs=h}
  else if(s.shape==='ibeam'||s.shape==='tavr'){const H=pos('H'),B=pos('B'),tf=pos('tf'),tw=pos('tw');
    if(tw>B)err.push('tw');if(s.shape==='ibeam'&&2*tf>=H)err.push('tf');if(s.shape==='tavr'&&tf>=H)err.push('tf');
    seg=s.shape==='ibeam'?[[0,tf,B],[tf,H-tf,tw],[H-tf,H,B]]:[[0,H-tf,tw],[H-tf,H,B]];Hs=H}
  else if(s.shape==='tube'){const D=pos('D'),t=pos('t');if(2*t>D)err.push('t');const R=D/2,r=R-t,n=600;Hs=D;tube={R,r};
    for(let i=0;i<n;i++){const y0=D*i/n,y1=D*(i+1)/n,y=(y0+y1)/2-R;const w=2*(Math.sqrt(Math.max(0,R*R-y*y))-(Math.abs(y)<r?Math.sqrt(r*r-y*y):0));seg.push([y0,y1,w])}}
  else{const I=pos('I'),ym=pos('ym'),A=pos('A'),Sm=pos('Sm'),bm=pos('bm');
    return {err,manual:true,I:I*1e4,A:A*100,yc:ym,Ht:ym,ytop:ym,ybot:ym,S0:Sm*1e3,b0:bm}}
  if(err.length)return {err};
  let A=0,Sy=0;seg.forEach(([a,b,w])=>{A+=w*(b-a);Sy+=w*(b*b-a*a)/2});
  const yc=Sy/A;let I=0;seg.forEach(([a,b,w])=>{I+=w*((b-yc)**3-(a-yc)**3)/3});
  if(tube){const {R,r}=tube;A=Math.PI*(R*R-r*r);I=Math.PI*(R**4-r**4)/4}
  const Sat=y=>{let S=0;seg.forEach(([a,b,w])=>{const lo=Math.max(a,y);if(b>lo)S+=w*(b-lo)*((b+lo)/2-yc)});return S};
  const bat=y=>{for(const [a,b,w] of seg)if(y>=a&&y<=b)return w;return 0};
  return {err,seg,A,yc,I,Ht:Hs,ytop:Hs-yc,ybot:yc,Sat,bat,S0:Sat(yc),b0:bat(yc),tube,W:I/Math.max(Hs-yc,yc)};
}
const matv=()=>{const m=MAT[ST.mat]||MAT.d16t;return ST.mat==='own'?{...m,sv:num(ST.sv),s02:num(ST.s02),E:num(ST.E)}:m};
const allow=()=>{const m=matv();return ST.basis==='sv'?m.sv:ST.basis==='s02'?m.s02:num(ST.own)};
const basisName=()=>ST.basis==='sv'?'σв (предел прочности)':ST.basis==='s02'?'σ0,2 (предел текучести)':'заданное [σ]';

/* ---------- поля ввода ---------- */
const fld=(k,label,unit,hint,attr='')=>`<div class="rc-fld"><label for="rc-${k}">${label}${unit?` <span class="rc-u">${unit}</span>`:''}</label><input id="rc-${k}" data-k="${k}" inputmode="decimal" value="${E(String(ST[k]).replace('.',','))}" ${attr}>${hint?`<small>${hint}</small>`:''}</div>`;
const sel=(k,label,opts,hint)=>`<div class="rc-fld sl"><label for="rc-${k}">${label}</label><select id="rc-${k}" data-k="${k}">${opts.map(([v,t])=>`<option value="${v}"${String(ST[k])===String(v)?' selected':''}>${E(t)}</option>`).join('')}</select>${hint?`<small>${hint}</small>`:''}</div>`;
const secBox=()=>`<div class="rc-box"><h3>Сечение</h3>
  <div class="rc-fld" style="grid-template-columns:1fr"><select class="rc-sel" data-k="shape" aria-label="Форма сечения">${Object.entries(SHAPES).map(([k,v])=>`<option value="${k}"${ST.shape===k?' selected':''}>${v.n}</option>`).join('')}</select></div>
  ${SHAPES[ST.shape].f.map(([k,l,u])=>fld(k,l,u)).join('')}</div>`;
const matBox=(mode)=>{const m=matv();if(mode==='E')return `<div class="rc-box"><h3>Материал</h3>${sel('mat','Материал',Object.entries(MAT).map(([k,v])=>[k,v.n]))}${ST.mat==='own'?fld('E','Модуль упругости E','МПа')+fld('s02','Предел текучести σ0,2','МПа'):`<p class="rc-note" style="margin:6px 0">E ≈ ${fmt(m.E)} МПа, σ0,2 ≈ ${fmt(m.s02)} МПа.</p>`}</div>`;return `<div class="rc-box"><h3>Материал и допускаемое напряжение</h3>
  ${sel('mat','Материал',Object.entries(MAT).map(([k,v])=>[k,v.n]),m.use?'Где применяется: '+m.use+'.':'')}
  ${ST.mat==='own'?fld('sv','Предел прочности σв','МПа')+fld('s02','Предел текучести σ0,2','МПа')+fld('E','Модуль упругости E','МПа'):`<p class="rc-note" style="margin:6px 0">σв ≈ ${fmt(m.sv)} МПа, σ0,2 ≈ ${fmt(m.s02)} МПа, E ≈ ${fmt(m.E)} МПа. Ориентировочные справочные значения; для курсового проекта берите данные по ОСТ для своего полуфабриката и толщины.</p>`}
  ${sel('basis','С чем сравнивать',[['sv','[σ] = σв, нагрузка расчётная (авиационный подход)'],['s02','[σ] = σ0,2, без остаточных деформаций'],['own','Своё допускаемое [σ]']])}
  ${ST.basis==='own'?fld('own','Допускаемое напряжение [σ]','МПа'):''}
  ${fld('f','Коэффициент безопасности f','','Нагрузки вводятся эксплуатационные, расчётная = f · эксплуатационная. В авиации обычно f = 1,5. Если вводите уже расчётные нагрузки, поставьте 1.')}</div>`};

/* ---------- проверка прочности и пояснение (ТЗ 12.5, 12.6) ---------- */
function check(sigE,kind){
  const f=num(ST.f),base=allow(),lim=kind==='tau'?0.6*base:base,sr=Math.abs(sigE)*f,n=lim/sr;
  const sym=kind==='tau'?'τ':'σ';
  let box;
  if(sr===0)box=`<div class="rc-warn">Нагрузка равна нулю: напряжений нет, запас прочности не определяется.</div>`;
  else if(!(sr>0))box='';
  else if(sr===lim)box=`<div class="rc-ok">✓ Условие прочности выполняется на границе: ${sym}расч = [${sym}] = ${fmt(lim)} МПа, запаса нет</div>`;
  else if(n>=1)box=`<div class="rc-ok">✓ Условие прочности выполняется: ${sym}расч = ${fmt(sr)} МПа ≤ [${sym}] = ${fmt(lim)} МПа</div>`;
  else box=`<div class="rc-no">✕ Условие прочности по выбранному критерию не выполняется: ${sym}расч = ${fmt(sr)} МПа > [${sym}] = ${fmt(lim)} МПа</div>`;
  return {f,base,lim,sr,n,box};
}
function why(c,extra){
  const p=[];
  if(!(c.sr>0))return '';
  if(c.n<1)p.push(`Запас прочности n = ${fmt(c.n,2)} меньше единицы, значит, условие прочности по выбранному критерию не выполняется: расчётное напряжение больше допускаемого в ${fmt(1/c.n,2)} раза. Если допускаемое напряжение взято по пределу текучести σ0,2, в материале появятся остаточные деформации; если по пределу прочности σв, возможно разрушение. Чтобы выполнить условие, уменьшите напряжение, например увеличив сечение или взяв более прочный материал.`);
  else if(c.n<1.1)p.push(`Запас прочности n = ${fmt(c.n,2)}: условие выполняется почти впритык. Для учебного проекта это хороший результат, но любая неточность в нагрузке или в справочных данных может его съесть.`);
  else if(c.n<=2)p.push(`Запас прочности n = ${fmt(c.n,2)}: сечение выдерживает расчётную нагрузку с запасом ${fmt((c.n-1)*100,0)} %.`);
  else p.push(`Запас прочности n = ${fmt(c.n,2)}: сечение заметно «перетяжелено». В авиации лишний материал означает лишнюю массу, поэтому такое сечение обычно облегчают: уменьшают толщины или переходят на менее прочный, но более технологичный материал.`);
  if(extra)p.push(extra);
  return `<div class="rc-why">${p.map(t=>`<p>${t}</p>`).join('')}</div>`;
}

/* ---------- рисунок сечения и эпюры ---------- */
function drawSec(sc,fn,label){
  if(!sc.seg&&!sc.manual)return '';
  if(sc.manual)return '';
  const W=560,Hh=240,pad=24,secW=200,H=sc.Ht,maxw=Math.max(...sc.seg.map(s=>s[2])),k=Math.min((Hh-2*pad)/H,(secW-20)/maxw),cx=pad+secW/2,y=v=>Hh-pad-v*k;
  let shp='';
  if(sc.tube){const R=sc.tube.R*k,r=sc.tube.r*k,cy=y(H/2);shp=`<path d="M${cx-R},${cy}a${R},${R} 0 1,0 ${2*R},0a${R},${R} 0 1,0 ${-2*R},0M${cx-r},${cy}a${r},${r} 0 1,1 ${2*r},0a${r},${r} 0 1,1 ${-2*r},0" fill="var(--soft)" fill-rule="evenodd" stroke="var(--ink)" stroke-width="1.5"/>`}
  else{const rs=[];let last=null;sc.seg.forEach(([a,b,w])=>{if(last&&last[2]===w){last[1]=b}else{last=[a,b,w];rs.push(last)}});
    shp=rs.map(([a,b,w])=>`<rect x="${cx-w*k/2}" y="${y(b)}" width="${w*k}" height="${(b-a)*k}" fill="var(--soft)" stroke="var(--ink)" stroke-width="1.5"/>`).join('')}
  const yn=y(sc.yc);
  const ex=pad+secW+60,ew=W-ex-80;
  const pts=[];for(let i=0;i<=240;i++){const v=H*i/240;pts.push([v,fn(v)])}
  const mx=Math.max(1e-9,...pts.map(p=>Math.abs(p[1])));
  const sx=v=>ex+ew/2+v/mx*ew/2;
  const poly=`M${sx(0)},${y(0)}`+pts.map(([v,s])=>`L${sx(s)},${y(v)}`).join('')+`L${sx(0)},${y(H)}Z`;
  const top=pts[pts.length-1][1],bot=pts[0][1],imax=pts.reduce((a,p)=>Math.abs(p[1])>Math.abs(a[1])?p:a);
  const lbl=(v,s,anchor)=>`<text x="${sx(s)+(s>=0?6:-6)}" y="${y(v)+(v>H/2?14:-6)}" text-anchor="${s>=0?'start':'end'}">${fmt(s)} МПа</text>`;
  return `<svg class="rc-svg" viewBox="0 0 ${W} ${Hh}" role="img" aria-label="Сечение и эпюра: ${label}">
  ${shp}<line x1="${pad-6}" x2="${W-pad}" y1="${yn}" y2="${yn}" stroke="var(--red)" stroke-dasharray="6 5" stroke-width="1.2"/>
  <text x="${pad-6}" y="${yn-6}" class="m">нейтральная ось</text>
  <line x1="${sx(0)}" x2="${sx(0)}" y1="${y(H)-8}" y2="${y(0)+8}" stroke="var(--mute)"/>
  <path d="${poly}" fill="color-mix(in srgb,var(--red) 22%,transparent)" stroke="var(--red)" stroke-width="1.5"/>
  ${Math.abs(top)>1e-9?lbl(H,top):''}${Math.abs(bot)>1e-9?lbl(0,bot):''}
  ${Math.abs(imax[1])>Math.abs(top)*1.01&&Math.abs(imax[1])>Math.abs(bot)*1.01?`<text x="${sx(imax[1])+6}" y="${y(imax[0])+4}">${fmt(imax[1])} МПа</text>`:''}
  <text x="${ex+ew/2}" y="14" text-anchor="middle" class="m">${label}</text></svg>`;
}

/* ---------- расчёты ---------- */
const LINK={
  krylo:['#kurs-krylo','Глава «Крыло»'],operenie:['#kurs-operenie','Глава «Оперение»'],shassi:['#kurs-shassi','Глава «Шасси»'],
  fyuz:['#kurs-fyuzelyazh','Глава «Фюзеляж»'],upr:['#kurs-upravlenie','Глава «Система управления»'],skhemy:['#skhemy','Схемы и анимации'],testy:['#testy','Тесты']};
const links=ks=>`<div class="rc-links">${ks.map(k=>`<a href="${LINK[k][0]}">${LINK[k][1]}</a>`).join('')}</div>`;

const C={};
C.izgib={t:'Изгиб',f:'σ = M · y / I',lead:'Нормальные напряжения в сечении балки от изгибающего момента. Так считают полки лонжеронов крыла и оперения, балки пола, пояса шпангоутов.',
  where:'Крыло работает как консольная балка, защемлённая у фюзеляжа: подъёмная сила изгибает его вверх, верхние панели и верхняя полка лонжерона сжимаются, нижние растягиваются. Напряжение растёт линейно от нейтральной оси, поэтому материал выгодно уносить подальше от неё: так устроены двутавровый лонжерон и кессон с толстыми панелями.',lk:['krylo','operenie','skhemy'],
  form:()=>fld('M','Изгибающий момент M','кН·м','Эксплуатационный. Положительный момент сжимает верх сечения, как подъёмная сила в крыле.')+secBox(),
  calc(){const sc=section(ST);if(sc.err.length)return {err:sc.err};const M=num(ST.M);if(!isFinite(M))return {err:['M']};
    const Mn=M*1e6,st=-Mn*sc.ytop/sc.I,sb=Mn*sc.ybot/sc.I,smax=Math.max(Math.abs(st),Math.abs(sb)),ym=Math.max(sc.ytop,sc.ybot),c=check(smax);
    const hl=ST.shape==='ibeam'?`Почти весь момент воспринимают полки: если удвоить высоту двутавра, напряжение упадёт примерно вдвое, а если удвоить толщину стенки, почти не изменится.`:ST.shape==='rect'?`Для прямоугольника I = b·h³/12, поэтому увеличение высоты h вдвое снижает напряжение в 4 раза, а увеличение ширины b вдвое — только в 2 раза.`:ST.shape==='tube'?`Труба одинаково работает на изгиб в любом направлении, поэтому её ставят там, где направление нагрузки меняется: подкосы, тяги, оси.`:'';
    return {c,html:`<div class="rc-res"><div><span>σ в верхнем волокне</span><b>${fmt(st)}</b><i>МПа</i></div><div><span>σ в нижнем волокне</span><b>${fmt(sb)}</b><i>МПа</i></div><div><span>Запас прочности n</span><b>${fmt(c.n,2)}</b></div></div>${c.box}
      ${drawSec(sc,v=>Mn*(v-sc.yc)/sc.I*-1,'эпюра σ (минус — сжатие)')}
      <h3>Ход решения</h3><ol class="rc-steps">
      ${sc.manual?'':`<li>Положение нейтральной оси от низа сечения: y<sub>c</sub> = ${fmt(sc.yc)} мм; площадь A = ${fmt(sc.A/100)} см².</li>`}
      <li>Момент инерции I = ${fmt(sc.I/1e4)} см⁴ = ${fmt(sc.I)} мм⁴.</li>
      <li>Наибольшее расстояние до крайнего волокна y = ${fmt(ym)} мм; момент сопротивления W = I/y = ${fmt(sc.I/ym/1e3)} см³.</li>
      <li>σ = M·y/I = ${fmt(M)}·10⁶ Н·мм · ${fmt(ym)} мм / ${fmt(sc.I)} мм⁴ = <b>${fmt(smax)} МПа</b> (эксплуатационное).</li>
      <li>Расчётное напряжение σрасч = f·σ = ${fmt(c.f)}·${fmt(smax)} = <b>${fmt(c.sr)} МПа</b>.</li>
      <li>Допускаемое [σ] = ${basisName()} = ${fmt(c.lim)} МПа; n = [σ]/σрасч = <b>${fmt(c.n,2)}</b>.</li></ol>`,
      why:why(c,hl),ai:`изгиб, M = ${fmt(M)} кН·м, ${SHAPES[ST.shape].n.toLowerCase()}, I = ${fmt(sc.I/1e4)} см⁴, y = ${fmt(ym)} мм, σ = ${fmt(smax)} МПа, σрасч = ${fmt(c.sr)} МПа`}}};

C.rastyazhenie={t:'Растяжение и сжатие',f:'σ = N / A',lead:'Нормальные напряжения от продольной силы. Так считают тяги управления, подкосы шасси, стрингеры и пояса, работающие на растяжение или сжатие.',
  where:'Стержни в конструкции самолёта обычно работают на растяжение или сжатие: тяги проводки управления, подкосы и раскосы шасси, стрингеры в составе панели крыла. Растянутый стержень разрушается по σв. Сжатый длинный стержень раньше теряет устойчивость, поэтому для него дополнительно проверяется критическая сила Эйлера.',lk:['upr','shassi','fyuz'],
  form:()=>fld('N','Продольная сила N','кН','Плюс — растяжение, минус — сжатие.')+(num(ST.N)<0?fld('l','Длина стержня l','мм','Нужна для проверки устойчивости сжатого стержня.')+sel('mu','Закрепление концов',[[1,'Шарнир — шарнир (μ = 1): тяга, подкос'],[0.7,'Заделка — шарнир (μ = 0,7)'],[0.5,'Заделка — заделка (μ = 0,5)'],[2,'Заделка — свободный конец (μ = 2)']]):'')+secBox(),
  calc(){const sc=section(ST);if(sc.err.length)return {err:sc.err};const N=num(ST.N);if(!isFinite(N)||N===0)return {err:['N']};
    const s=N*1e3/sc.A,c=check(s);let eu='',euw='',n2=c.n;
    if(N<0){const l=num(ST.l),mu=num(ST.mu),E=matv().E;if(!(l>0))return {err:['l']};
      const ip=Math.sqrt(sc.I/sc.A),lam=mu*l/ip,scr=Math.PI**2*E/lam**2,Pcr=scr*sc.A/1e3,ncr=scr/c.sr;n2=Math.min(c.n,ncr);
      eu=`<li>Радиус инерции i = √(I/A) = ${fmt(ip)} мм; гибкость λ = μ·l/i = ${fmt(mu)}·${fmt(l)}/${fmt(ip)} = ${fmt(lam,1)}.</li>
        <li>Критическое напряжение по Эйлеру σкр = π²E/λ² = ${fmt(scr)} МПа; критическая сила Pкр = ${fmt(Pcr)} кН.</li>
        <li>Запас по устойчивости n<sub>уст</sub> = σкр/σрасч = <b>${fmt(ncr,2)}</b>.</li>`;
      euw=ncr<c.n?`Для этого стержня опаснее потеря устойчивости, чем разрушение материала: n<sub>уст</sub> = ${fmt(ncr,2)} меньше, чем запас по прочности ${fmt(c.n,2)}. Помогает увеличение диаметра трубы при той же толщине стенки (растёт радиус инерции) или промежуточная опора, уменьшающая длину.`:'Устойчивость здесь не определяющая: стержень короткий или жёсткий, и раньше будет исчерпана прочность материала.';
      if(scr>matv().s02)euw+=' Формула Эйлера справедлива только в упругой области, а здесь σкр выше предела текучести σ0,2. Реальная критическая сила будет меньше, её уточняют по формуле Ясинского (Тетмайера).';
      if(ncr<1)c.box+=`<div class="rc-no">✕ Стержень теряет устойчивость: σкр = ${fmt(scr)} МПа < σрасч = ${fmt(c.sr)} МПа</div>`;
    }
    return {c,html:`<div class="rc-res"><div><span>${N>0?'Растягивающее':'Сжимающее'} напряжение</span><b>${fmt(Math.abs(s))}</b><i>МПа</i></div><div><span>Площадь A</span><b>${fmt(sc.A/100)}</b><i>см²</i></div><div><span>Запас n</span><b>${fmt(n2,2)}</b></div></div>${c.box}
      <h3>Ход решения</h3><ol class="rc-steps"><li>Площадь сечения A = ${fmt(sc.A)} мм².</li>
      <li>σ = N/A = ${fmt(Math.abs(N))}·10³ Н / ${fmt(sc.A)} мм² = <b>${fmt(Math.abs(s))} МПа</b>.</li>
      <li>σрасч = f·σ = ${fmt(c.f)}·${fmt(Math.abs(s))} = <b>${fmt(c.sr)} МПа</b>; n = [σ]/σрасч = ${fmt(c.lim)}/${fmt(c.sr)} = <b>${fmt(c.n,2)}</b>.</li>${eu}</ol>`,
      why:why({...c,n:n2},euw||'При растяжении напряжение одинаково по всему сечению, поэтому важна только площадь, а форма сечения значения не имеет.'),ai:`${N>0?'растяжение':'сжатие'}, N = ${fmt(N)} кН, A = ${fmt(sc.A/100)} см², σ = ${fmt(Math.abs(s))} МПа${N<0?', l = '+fmt(num(ST.l))+' мм':''}`}}};

C.sdvig={t:'Сдвиг при изгибе',f:'τ = Q · S / (I · b)',lead:'Касательные напряжения от поперечной силы по формуле Журавского. Так считают стенки лонжеронов, нервюр и шпангоутов.',
  where:'Поперечную силу в балке воспринимает в основном стенка. Касательные напряжения распределены по высоте неравномерно: на кромках сечения они равны нулю, наибольшие — у нейтральной оси. Тонкая стенка лонжерона при больших τ может потерять устойчивость (образовать складки), поэтому её подкрепляют стойками.',lk:['krylo','fyuz','skhemy'],
  form:()=>fld('Q','Поперечная сила Q','кН','Эксплуатационная.')+fld('yq','Уровень точки от низа сечения','мм','−1 — точка на нейтральной оси, где τ обычно наибольшее.')+secBox(),
  calc(){const sc=section(ST);if(sc.err.length)return {err:sc.err};const Q=num(ST.Q);if(!isFinite(Q)||Q===0)return {err:['Q']};
    let yq=num(ST.yq);const na=!(yq>=0)||sc.manual;if(na)yq=sc.yc;if(!sc.manual&&yq>sc.Ht)return {err:['yq']};
    const S=sc.manual?sc.S0:sc.Sat(yq),b=sc.manual?sc.b0:sc.bat(yq),Qn=Q*1e3,tau=Qn*S/(sc.I*b);
    let tmax=tau;if(!sc.manual){for(let i=1;i<400;i++){const v=sc.Ht*i/400,bb=sc.bat(v);if(bb>0)tmax=Math.max(tmax,Math.abs(Qn*sc.Sat(v)/(sc.I*bb)))}}
    const c=check(Math.max(Math.abs(tau),Math.abs(tmax)),'tau');
    const sh=ST.shape==='ibeam'?`Для двутавра есть простая проверка: τ ≈ Q/(h·tст), где h — высота стенки. Здесь это ${fmt(Qn/((num(ST.H)-2*num(ST.tf))*num(ST.tw)))} МПа, близко к точному значению. Полки почти не участвуют в работе на сдвиг.`:ST.shape==='rect'?'Для прямоугольника τmax = 1,5·Q/A: в полтора раза больше среднего значения.':ST.shape==='tube'?'Для тонкостенной трубы τmax ≈ 2·Q/A.':'';
    return {c,html:`<div class="rc-res"><div><span>τ в точке${na?' (нейтральная ось)':''}</span><b>${fmt(Math.abs(tau))}</b><i>МПа</i></div>${sc.manual?'':`<div><span>Наибольшее τ в сечении</span><b>${fmt(tmax)}</b><i>МПа</i></div>`}<div><span>Запас n</span><b>${fmt(c.n,2)}</b></div></div>${c.box}
      ${drawSec(sc,v=>{const bb=sc.bat(v);return bb>0?Qn*sc.Sat(v)/(sc.I*bb):0},'эпюра τ по высоте сечения')}
      <h3>Ход решения</h3><ol class="rc-steps"><li>Момент инерции I = ${fmt(sc.I/1e4)} см⁴.</li>
      <li>Статический момент отсечённой части выше точки S = ${fmt(S/1e3)} см³; ширина сечения в точке b = ${fmt(b)} мм.</li>
      <li>τ = Q·S/(I·b) = ${fmt(Q)}·10³·${fmt(S)} / (${fmt(sc.I)}·${fmt(b)}) = <b>${fmt(Math.abs(tau))} МПа</b>.</li>
      <li>τрасч = f·τmax = ${fmt(c.f)}·${fmt(Math.max(Math.abs(tau),tmax))} = <b>${fmt(c.sr)} МПа</b>.</li>
      <li>Допускаемое касательное [τ] ≈ 0,6·[σ] = ${fmt(c.lim)} МПа; n = <b>${fmt(c.n,2)}</b>.</li></ol>`,
      why:why(c,sh),ai:`сдвиг по Журавскому, Q = ${fmt(Q)} кН, I = ${fmt(sc.I/1e4)} см⁴, S = ${fmt(S/1e3)} см³, b = ${fmt(b)} мм, τ = ${fmt(Math.abs(tau))} МПа`}}};

C.krylo={t:'Нагрузка на крыло',f:'M = Yк · zцд',lead:'Поперечная сила и изгибающий момент в корне консоли крыла от подъёмной силы при манёвре. Результат можно перенести в расчёт на изгиб и сдвиг.',
  where:'При перегрузке nэ подъёмная сила крыла равна nэ·G. Каждая консоль несёт половину, а момент в корне равен этой силе, умноженной на расстояние до центра давления по размаху. Это упрощённая учебная схема: не учитываются разгрузка от массы крыла и топлива, нагрузка на оперение и подъёмная сила подфюзеляжной части.',lk:['krylo','skhemy'],
  form:()=>sel('ac','Самолёт класса (подставить массу)',[['','— не выбран —'],...acList()])+fld('wm','Масса самолёта m','кг','Обычно берётся максимальная взлётная.')+fld('wn','Эксплуатационная перегрузка nэ','','Ориентиры: пассажирский 2,5; фронтовой бомбардировщик 4–5; истребитель 7–8.')+fld('wf','Коэффициент безопасности f','')+fld('wl','Длина консоли l (от борта до конца крыла)','м')+sel('wd','Распределение подъёмной силы по размаху',[['uni','Равномерное (zцд = l/2)'],['ell','Эллиптическое (zцд = 4l/3π ≈ 0,42 l)'],['tri','Треугольное (zцд = l/3)']]),
  calc(){const m=num(ST.wm),n=num(ST.wn),f=num(ST.wf),l=num(ST.wl);const bad=[];if(!(m>0))bad.push('wm');if(!(n>0))bad.push('wn');if(!(f>=1))bad.push('wf');if(!(l>0))bad.push('wl');if(bad.length)return {err:bad};
    const G=m*g,Y=n*G,Yk=Y/2,z=ST.wd==='uni'?l/2:ST.wd==='tri'?l/3:4*l/(3*Math.PI),M=Yk*z;
    return {c:null,html:`<div class="rc-res"><div><span>Поперечная сила в корне Qэ</span><b>${fmt(Yk/1e3)}</b><i>кН</i></div><div><span>Изгибающий момент Mэ</span><b>${fmt(M/1e3)}</b><i>кН·м</i></div><div><span>Расчётный момент Mр = f·Mэ</span><b>${fmt(f*M/1e3)}</b><i>кН·м</i></div></div>
      <h3>Ход решения</h3><ol class="rc-steps"><li>Вес G = m·g = ${fmt(m)}·9,81 = ${fmt(G/1e3)} кН.</li>
      <li>Подъёмная сила при манёвре Y = nэ·G = ${fmt(n)}·${fmt(G/1e3)} = ${fmt(Y/1e3)} кН; на одну консоль Yк = ${fmt(Yk/1e3)} кН.</li>
      <li>Центр давления по размаху zцд = ${fmt(z)} м.</li>
      <li>Mэ = Yк·zцд = ${fmt(Yk/1e3)}·${fmt(z)} = <b>${fmt(M/1e3)} кН·м</b>; Qэ = <b>${fmt(Yk/1e3)} кН</b>.</li>
      <li>Расчётные значения: Mр = ${fmt(f)}·${fmt(M/1e3)} = ${fmt(f*M/1e3)} кН·м, Qр = ${fmt(f*Yk/1e3)} кН.</li></ol>
      <div class="rc-row"><button class="btn blue" data-rc-go="izgib" data-m="${(M/1e3).toFixed(3)}" data-q="${(Yk/1e3).toFixed(3)}" data-f="${f}">Проверить лонжерон на изгиб</button><button class="btn" data-rc-go="sdvig" data-m="${(M/1e3).toFixed(3)}" data-q="${(Yk/1e3).toFixed(3)}" data-f="${f}">Проверить стенку на сдвиг</button></div>`,
      why:`<div class="rc-why"><p>Момент в корне крыла растёт пропорционально размаху: при той же массе самолёт с длинным крылом получает больший изгибающий момент, поэтому у планеров и транспортных самолётов крыло тяжелее в корне. Эллиптическое распределение ближе к реальному, чем равномерное, и даёт момент на ${fmt((1-4/(3*Math.PI)/0.5)*100,0)} % меньше.</p><p>Если весь момент передать на полки двутаврового лонжерона высотой H, усилие в каждой полке примерно равно M/H. Для H = 0,3 м это ${fmt(f*M/0.3/1e3)} кН расчётного усилия.</p></div>`,
      ai:`нагрузка на консоль крыла, m = ${fmt(m)} кг, nэ = ${fmt(n)}, l = ${fmt(l)} м, Mэ = ${fmt(M/1e3)} кН·м, Qэ = ${fmt(Yk/1e3)} кН`}}};

function isa(H){const R=287.05;let T,p;if(H<=11000){T=288.15-0.0065*H;p=101325*(T/288.15)**5.25588}else{T=216.65;p=22632.06*Math.exp(-g*(H-11000)/(R*T))}return {T,p,rho:p/(R*T),a:Math.sqrt(1.4*R*T)}}
C.napor={t:'Скоростной напор',f:'q = ρ · V² / 2',lead:'Скоростной напор по стандартной атмосфере (ГОСТ 4401-81). От него зависят все аэродинамические нагрузки на крыло, оперение и органы управления.',
  where:'Аэродинамические нагрузки пропорциональны скоростному напору, а он растёт как квадрат скорости и падает с высотой вместе с плотностью воздуха. Поэтому наибольший напор q_max получается на большой скорости у земли, и именно он задаётся в нормах прочности для расчёта оперения и рулей.',lk:['operenie','krylo'],
  form:()=>sel('ac','Самолёт класса (подставить скорость)',[['','— не выбран —'],...acList()])+fld('V','Скорость V','км/ч','Для сверхзвуковых самолётов максимальная скорость достигается на высоте 10–13 км.')+fld('Hh','Высота H','м','0–20 000 м.'),
  calc(){const V=num(ST.V),H=num(ST.Hh);const bad=[];if(!(V>0))bad.push('V');if(!(H>=0&&H<=20000))bad.push('Hh');if(bad.length)return {err:bad};
    const at=isa(H),v=V/3.6,q=at.rho*v*v/2,M=v/at.a;
    return {c:null,html:`<div class="rc-res"><div><span>Скоростной напор q</span><b>${fmt(q/1e3)}</b><i>кПа</i></div><div><span>То же</span><b>${fmt(q/g)}</b><i>кгс/м²</i></div><div><span>Число Маха</span><b>${fmt(M,2)}</b></div></div>
      <h3>Ход решения</h3><ol class="rc-steps"><li>Стандартная атмосфера на H = ${fmt(H)} м: T = ${fmt(at.T,1)} K, p = ${fmt(at.p/1e3,1)} кПа, ρ = ${fmt(at.rho,4)} кг/м³.</li>
      <li>V = ${fmt(V)} км/ч = ${fmt(v,1)} м/с.</li><li>q = ρV²/2 = ${fmt(at.rho,4)}·${fmt(v,1)}²/2 = <b>${fmt(q)} Па</b>.</li><li>Скорость звука a = √(kRT) = ${fmt(at.a,1)} м/с; M = V/a = ${fmt(M,2)}.</li></ol>
      <div class="rc-row"><button class="btn blue" data-rc-go="normy1941" data-vq="${Math.round(q)}">Взять q для расчёта оперения</button></div>`,
      why:`<div class="rc-why"><p>Тот же самолёт на той же скорости у земли и на высоте 11 км испытывает разный напор: плотность на 11 км в ${fmt(1.225/isa(11000).rho,1)} раза меньше. Поэтому истребитель, разогнанный у земли, нагружен сильнее, чем на большой высоте на той же истинной скорости. На одной и той же приборной (индикаторной) скорости напор, наоборот, одинаков на любой высоте: её для этого и показывает указатель скорости.</p>${M>0.8?'<p>При числе Маха больше 0,8 появляются местные скачки уплотнения, и простые формулы для нагрузок нужно уточнять с учётом сжимаемости.</p>':''}</div>`,
      ai:`скоростной напор, V = ${fmt(V)} км/ч, H = ${fmt(H)} м, q = ${fmt(q)} Па, M = ${fmt(M,2)}`}}};

C.normy1941={t:'Оперение по Нормам 1941',f:'Pэ = ±0,37 · q_max · S',lead:'Нагрузки на вертикальное оперение по Нормам прочности самолётов 1941 года: манёвренная и демпфирующая. Этот расчёт был в первой версии виртуального кабинета.',
  where:'Вертикальное оперение нагружается при отклонении руля направления (манёвр) и при гашении рыскания самолёта (демпфирование). Нормы задают нагрузку через скоростной напор и площадь оперения; расчётная нагрузка получается умножением на коэффициент безопасности.',lk:['operenie','skhemy'],
  form:()=>fld('vq','Максимальный скоростной напор q_max','Па','Можно посчитать во вкладке «Скоростной напор». 1 кгс/м² = 9,81 Па.')+fld('vS','Площадь всего вертикального оперения S','м²')+fld('vf','Коэффициент безопасности f',''),
  calc(){const q=num(ST.vq),S=num(ST.vS),f=num(ST.vf);const bad=[];if(!(q>0))bad.push('vq');if(!(S>0))bad.push('vS');if(!(f>=1))bad.push('vf');if(bad.length)return {err:bad};
    const Pm=0.37*q*S,Pd=0.19*q*S;
    return {c:null,html:`<div class="rc-res"><div><span>Манёвренная Pэ</span><b>±${fmt(Pm/1e3)}</b><i>кН</i></div><div><span>Манёвренная расчётная Pр</span><b>±${fmt(f*Pm/1e3)}</b><i>кН</i></div><div><span>Демпфирующая Pэ</span><b>±${fmt(Pd/1e3)}</b><i>кН</i></div><div><span>Демпфирующая расчётная Pр</span><b>±${fmt(f*Pd/1e3)}</b><i>кН</i></div></div>
      <h3>Ход решения</h3><ol class="rc-steps"><li>Манёвренная: Pэ = ±0,37·q_max·S = 0,37·${fmt(q)}·${fmt(S)} = ±${fmt(Pm)} Н (±${fmt(Pm/g)} кгс).</li>
      <li>Демпфирующая: Pэ = ±0,19·q_max·S = 0,19·${fmt(q)}·${fmt(S)} = ±${fmt(Pd)} Н (±${fmt(Pd/g)} кгс).</li>
      <li>Расчётные: Pр = f·Pэ, f = ${fmt(f)}.</li><li>Удельная нагрузка на оперение: ${fmt(f*Pm/S/g)} кгс/м² (манёвренная, расчётная).</li></ol>`,
      why:`<div class="rc-why"><p>Манёвренная нагрузка почти вдвое больше демпфирующей, поэтому она обычно определяет прочность лонжерона киля и узлов его крепления к фюзеляжу. Дальше эту силу распределяют по площади оперения, строят эпюры Q и M по высоте киля и проверяют сечения во вкладках «Изгиб» и «Сдвиг при изгибе».</p></div>`,
      ai:`вертикальное оперение по Нормам прочности 1941 г., q_max = ${fmt(q)} Па, S = ${fmt(S)} м², манёвренная Pр = ${fmt(f*Pm/1e3)} кН, демпфирующая Pр = ${fmt(f*Pd/1e3)} кН`}}};

const ORDER=['izgib','rastyazhenie','sdvig','krylo','napor','normy1941'];
function acList(){const S=window.SITE;return (S&&S.aircraft||[]).filter(a=>(a.specs||[]).length).map(a=>[a.slug,a.name])}
function acVal(slug,re){const a=(window.SITE.aircraft||[]).find(a=>a.slug===slug);if(!a)return NaN;const s=(a.specs||[]).find(s=>re.test(s[0]));if(!s)return NaN;
  const m=s[1].replace(/ /g,' ').match(/\d[\d ]*(?:,\d+)?/);if(!m)return NaN;let v=num(m[0].replace(/ /g,''));if(/\d\s*т\b|–[\d,]+\s*т/.test(s[1])&&!/кг/.test(s[1]))v*=1000;return v}

/* ---------- новые расчёты (08.12, вторая очередь) ---------- */
Object.assign(DEF,{Mk:15,kB:400,kH:120,kd:1.5,kds:2.5,kL:3,
  pT:'P',pP:5,pq:3,pl:1.5,
  ob:120,od:1.5,oT:'szh',oK:'4',os:20,
  jP:12,jd:4,jn:8,ji:'1',jdl:1.5,jt:190,js:550,jf:1.5,
  vV:500,vg:60,vm:6000,
  lm:20000,lac:'',lvy:3,ls:300,le:0.7,lk:'2'});
for(const k in DEF)if(!(k in ST))ST[k]=DEF[k];

C.kruchenie={t:'Кручение кессона',f:'τ = Mк / (2·Ω·δ)',sec:false,mat:true,
  lead:'Касательные напряжения и угол закручивания замкнутого тонкостенного контура по формуле Бредта. Так считают кессон крыла и стабилизатора, фюзеляж на кручение.',
  where:'Крыло закручивается, когда подъёмная сила приложена не на линии центров жёсткости: при отклонении элерона, закрылка, при манёвре. Крутящий момент воспринимает замкнутый контур из обшивки и стенок лонжеронов (кессон). Если контур разрезать, например вырезом под люк, жёсткость на кручение падает в сотни раз, поэтому вырезы окантовывают.',lk:['krylo','fyuz','skhemy'],
  form:()=>fld('Mk','Крутящий момент Mк','кН·м','Эксплуатационный.')+fld('kB','Ширина кессона B (между лонжеронами)','мм')+fld('kH','Высота кессона H (средняя высота стенок)','мм')+fld('kd','Толщина обшивки δ','мм')+fld('kds','Толщина стенок лонжеронов δс','мм')+fld('kL','Длина участка L','м','Для угла закручивания.'),
  calc(){const Mk=num(ST.Mk),B=num(ST.kB),H=num(ST.kH),d=num(ST.kd),ds=num(ST.kds),L=num(ST.kL);const bad=[];[['Mk',Mk],['kB',B],['kH',H],['kd',d],['kds',ds],['kL',L]].forEach(([k,v])=>{if(!(v>0))bad.push(k)});if(bad.length)return {err:bad};
    const Om=B*H,q=Mk*1e6/(2*Om),t1=q/d,t2=q/ds,tm=Math.max(t1,t2),c=check(tm,'tau'),G=matv().E/2.6,ds_=2*B/d+2*H/ds,th=Mk*1e6/(4*Om*Om*G)*ds_,phi=th*L*1000*180/Math.PI;
    const Jc=4*Om*Om/ds_,Jo=(2*B*d**3+2*H*ds**3)/3,rat=Jc/Jo;
    return {c,html:`<div class="rc-res"><div><span>Поток касательных усилий q</span><b>${fmt(q)}</b><i>Н/мм</i></div><div><span>τ в обшивке</span><b>${fmt(t1)}</b><i>МПа</i></div><div><span>τ в стенках</span><b>${fmt(t2)}</b><i>МПа</i></div><div><span>Угол закручивания на L</span><b>${fmt(phi,2)}</b><i>°</i></div><div><span>Запас n</span><b>${fmt(c.n,2)}</b></div></div>${c.box}
      <h3>Ход решения</h3><ol class="rc-steps"><li>Площадь, охватываемая контуром, Ω = B·H = ${fmt(B)}·${fmt(H)} = ${fmt(Om)} мм².</li>
      <li>Поток касательных усилий q = Mк/(2Ω) = ${fmt(Mk)}·10⁶/(2·${fmt(Om)}) = <b>${fmt(q)} Н/мм</b>. Он одинаков по всему контуру.</li>
      <li>τ = q/δ: в обшивке ${fmt(q)}/${fmt(d)} = <b>${fmt(t1)} МПа</b>, в стенках ${fmt(q)}/${fmt(ds)} = <b>${fmt(t2)} МПа</b>.</li>
      <li>Модуль сдвига G ≈ E/(2(1+μ)) = ${fmt(G)} МПа; ∮ds/δ = 2B/δ + 2H/δс = ${fmt(ds_,1)}.</li>
      <li>Погонный угол θ = Mк·∮ds/δ / (4Ω²G) = ${fmt(th*1000,6)} рад/м; на длине L = ${fmt(L)} м φ = <b>${fmt(phi,2)}°</b>.</li>
      <li>τрасч = f·τmax = ${fmt(c.f)}·${fmt(tm)} = ${fmt(c.sr)} МПа; [τ] ≈ 0,6·[σ] = ${fmt(c.lim)} МПа; n = <b>${fmt(c.n,2)}</b>.</li></ol>`,
      why:why(c,`Если этот же контур разрезать вдоль (открытый профиль из тех же листов), его жёсткость на кручение упадёт примерно в ${fmt(rat,0)} раз. Поэтому силовой кессон крыла всегда замкнут, а вырезы под люки и ниши шасси окантовывают и закрывают силовыми крышками.`),
      ai:`кручение кессона по Бредту, Mк = ${fmt(Mk)} кН·м, B×H = ${fmt(B)}×${fmt(H)} мм, δ = ${fmt(d)} мм, δс = ${fmt(ds)} мм, τmax = ${fmt(tm)} МПа, φ = ${fmt(phi,2)}° на ${fmt(L)} м`}}};

C.progib={t:'Прогиб консоли',f:'f = P·l³ / (3·E·I)',sec:true,mat:true,
  lead:'Прогиб и угол поворота конца консольной балки. Так оценивают жёсткость крыла, стабилизатора, кронштейнов и рычагов.',
  where:'Крыло большого удлинения заметно изгибается в полёте: у пассажирских самолётов конец крыла поднимается на метр и больше. Прочность может быть достаточной, а жёсткости не хватить: большой прогиб меняет углы атаки по размаху, вызывает реверс элеронов и флаттер. Поэтому в конструкции проверяют и напряжения, и перемещения.',lk:['krylo','operenie'],
  form:()=>sel('pT','Нагрузка',[['P','Сосредоточенная сила P на конце'],['q','Равномерно распределённая q']])+(ST.pT==='q'?fld('pq','Погонная нагрузка q','кН/м'):fld('pP','Сила на конце P','кН'))+fld('pl','Вылет консоли l','м')+secBox(),
  calc(){const sc=section(ST);if(sc.err.length)return {err:sc.err};const l=num(ST.pl)*1000,isq=ST.pT==='q',P=num(ST.pP)*1e3,q=num(ST.pq);const E_=matv().E;
    if(!(l>0))return {err:['pl']};if(isq?!(q>0):!(P>0))return {err:[isq?'pq':'pP']};
    const f=isq?q*l**4/(8*E_*sc.I):P*l**3/(3*E_*sc.I),th=isq?q*l**3/(6*E_*sc.I):P*l**2/(2*E_*sc.I),M=isq?q*l*l/2:P*l,ym=Math.max(sc.ytop,sc.ybot),s=M*ym/sc.I,c=check(s);
    return {c,html:`<div class="rc-res"><div><span>Прогиб конца f</span><b>${fmt(f)}</b><i>мм</i></div><div><span>Относительный прогиб f/l</span><b>${fmt(f/l*100,2)}</b><i>%</i></div><div><span>Угол поворота конца</span><b>${fmt(th*180/Math.PI,2)}</b><i>°</i></div><div><span>σ в заделке</span><b>${fmt(s)}</b><i>МПа</i></div><div><span>Запас n</span><b>${fmt(c.n,2)}</b></div></div>${c.box}
      <h3>Ход решения</h3><ol class="rc-steps"><li>Жёсткость сечения на изгиб EI = ${fmt(E_)}·${fmt(sc.I)} = ${fmt(E_*sc.I/1e6)} Н·м².</li>
      ${isq?`<li>f = q·l⁴/(8EI) = ${fmt(q)}·${fmt(l)}⁴/(8·${fmt(E_)}·${fmt(sc.I)}) = <b>${fmt(f)} мм</b>.</li><li>θ = q·l³/(6EI) = ${fmt(th,5)} рад.</li><li>Момент в заделке M = q·l²/2 = ${fmt(M/1e6)} кН·м.</li>`
      :`<li>f = P·l³/(3EI) = ${fmt(P)}·${fmt(l)}³/(3·${fmt(E_)}·${fmt(sc.I)}) = <b>${fmt(f)} мм</b>.</li><li>θ = P·l²/(2EI) = ${fmt(th,5)} рад.</li><li>Момент в заделке M = P·l = ${fmt(M/1e6)} кН·м.</li>`}
      <li>σ = M·y/I = ${fmt(s)} МПа; σрасч = f·σ = ${fmt(c.sr)} МПа; n = ${fmt(c.n,2)}.</li></ol>`,
      why:why(c,`Прогиб растёт как куб длины консоли${isq?' (при распределённой нагрузке — как четвёртая степень)':''}: удлините консоль вдвое, и конец опустится в ${isq?16:8} раз сильнее. Материал влияет через модуль E: титан почти в 1,6 раза жёстче дюралюминия, сталь — в 3 раза. ${f/l>0.1?'Прогиб больше 10 % длины: формулы линейной теории здесь уже неточны.':''}`),
      ai:`прогиб консоли, ${isq?'q = '+fmt(q)+' кН/м':'P = '+fmt(P/1e3)+' кН'}, l = ${fmt(l/1000)} м, I = ${fmt(sc.I/1e4)} см⁴, E = ${fmt(E_)} МПа, f = ${fmt(f)} мм`}}};

C.obshivka={t:'Устойчивость обшивки',f:'σкр = k·π²E/(12(1−μ²))·(δ/b)²',sec:false,mat:'E',
  lead:'Критическое напряжение потери устойчивости тонкой панели обшивки между стрингерами при сжатии или сдвиге.',
  where:'Тонкая обшивка при сжатии не разрушается, а выпучивается волнами задолго до предела прочности материала. Поэтому её подкрепляют стрингерами и нервюрами: чем меньше шаг стрингеров b, тем выше критическое напряжение. В сжатой верхней панели крыла стрингеры ставят чаще, чем в растянутой нижней.',lk:['krylo','fyuz'],
  form:()=>sel('oT','Вид нагружения',[['szh','Сжатие вдоль стрингеров'],['sdv','Сдвиг (кручение, поперечная сила)']])+sel('oK','Закрепление кромок',ST.oT==='sdv'?[['5.35','Шарнирное опирание (k = 5,35)'],['8.98','Заделка (k = 8,98)']]:[['4','Шарнирное опирание (k = 4)'],['6.97','Заделка (k = 6,97)']])+fld('ob','Шаг стрингеров b (ширина панели)','мм')+fld('od','Толщина обшивки δ','мм')+fld('os',ST.oT==='sdv'?'Действующее касательное τ':'Действующее сжимающее σ','МПа','Эксплуатационное. Из расчёта панели на изгиб или кручение.')+fld('f','Коэффициент безопасности f',''),
  calc(){let k=num(ST.oK);if(ST.oT==='sdv'&&k<5)k=5.35;if(ST.oT!=='sdv'&&k>5&&k!==6.97)k=4;const b=num(ST.ob),d=num(ST.od),s=num(ST.os),f=num(ST.f),m=matv();const bad=[];if(!(b>0))bad.push('ob');if(!(d>0)||d>=b)bad.push('od');if(!(s>0))bad.push('os');if(!(f>=1))bad.push('f');if(bad.length)return {err:bad};
    const scr=k*Math.PI**2*m.E/(12*(1-0.09))*(d/b)**2,sr=f*s,n=scr/sr,sym=ST.oT==='sdv'?'τ':'σ',lim=ST.oT==='sdv'?0.6*m.s02:m.s02,bneed=b*Math.sqrt(n);
    const box=n>=1?`<div class="rc-ok">✓ Обшивка устойчива: ${sym}расч = ${fmt(sr)} МПа ≤ ${sym}кр = ${fmt(scr)} МПа</div>`:`<div class="rc-no">✕ Обшивка выпучится: ${sym}расч = ${fmt(sr)} МПа > ${sym}кр = ${fmt(scr)} МПа</div>`;
    const c={f,lim:scr,sr,n};
    return {c,html:`<div class="rc-res"><div><span>Критическое ${sym}кр</span><b>${fmt(scr)}</b><i>МПа</i></div><div><span>Расчётное ${sym}</span><b>${fmt(sr)}</b><i>МПа</i></div><div><span>Запас устойчивости</span><b>${fmt(n,2)}</b></div><div><span>Шаг стрингеров при n = 1</span><b>${fmt(bneed)}</b><i>мм</i></div></div>${box}
      <h3>Ход решения</h3><ol class="rc-steps"><li>Коэффициент устойчивости k = ${fmt(k)} (${ST.oT==='sdv'?'сдвиг':'сжатие'}, длинная пластина).</li>
      <li>${sym}кр = k·π²E/(12(1−μ²))·(δ/b)² = ${fmt(k)}·9,87·${fmt(m.E)}/(12·0,91)·(${fmt(d)}/${fmt(b)})² = <b>${fmt(scr)} МПа</b>.</li>
      <li>${sym}расч = f·${sym} = ${fmt(f)}·${fmt(s)} = ${fmt(sr)} МПа; запас n = ${sym}кр/${sym}расч = <b>${fmt(n,2)}</b>.</li>
      <li>Шаг стрингеров, при котором обшивка теряет устойчивость ровно на расчётной нагрузке: b = ${fmt(bneed)} мм.</li></ol>`,
      why:`<div class="rc-why"><p>Критическое напряжение пропорционально квадрату отношения δ/b: уменьшить шаг стрингеров вдвое — то же самое, что вдвое утолстить обшивку, но намного легче.</p>${scr>lim?`<p>Получилось ${sym}кр выше предела текучести (${fmt(lim)} МПа). Формула справедлива только в упругой области, поэтому реальное критическое напряжение будет ниже: его ограничивают пределом текучести.</p>`:''}<p>В металлических самолётах обшивке часто разрешают терять устойчивость при нагрузке ниже расчётной: после выпучивания она продолжает нести растяжение по диагонали, а сжатие берут стрингеры («работа обшивки после потери устойчивости»).</p></div>`,
      ai:`устойчивость обшивки, ${ST.oT==='sdv'?'сдвиг':'сжатие'}, b = ${fmt(b)} мм, δ = ${fmt(d)} мм, k = ${fmt(k)}, ${sym}кр = ${fmt(scr)} МПа, ${sym}расч = ${fmt(sr)} МПа`}}};

C.soedinenie={t:'Заклёпочный шов',f:'τ = P / (n·i·πd²/4)',sec:false,mat:false,
  lead:'Проверка заклёпочного или болтового соединения на срез и на смятие листа. Так соединяют обшивку со стрингерами, стенки с поясами, стыкуют панели.',
  where:'Планер металлического самолёта собран на сотнях тысяч заклёпок. Соединение может разрушиться двумя путями: заклёпки срежутся по плоскости между листами или заклёпка продавит (сомнёт) край отверстия в тонком листе. Шаг, диаметр и число рядов заклёпок подбирают так, чтобы шов был не слабее соединяемых листов.',lk:['krylo','fyuz'],
  form:()=>fld('jP','Сила на соединение P','кН','Эксплуатационная.')+fld('jd','Диаметр заклёпки d','мм','Типичные: 2,6; 3; 3,5; 4; 5; 6 мм.')+fld('jn','Число заклёпок n','шт')+sel('ji','Плоскостей среза',[['1','Одна (внахлёстку)'],['2','Две (с двумя накладками)']])+fld('jdl','Толщина самого тонкого листа δ','мм')+fld('jt','Разрушающее напряжение среза заклёпки τср','МПа','Д18П ≈ 190 МПа, В65 ≈ 250 МПа.')+fld('js','Разрушающее напряжение смятия листа σсм','МПа','Для Д16Т примерно 1,3·σв ≈ 550 МПа.')+fld('jf','Коэффициент безопасности f',''),
  calc(){const P=num(ST.jP)*1e3,d=num(ST.jd),n=num(ST.jn),i=num(ST.ji),dl=num(ST.jdl),tt=num(ST.jt),ss=num(ST.js),f=num(ST.jf);const bad=[];[['jP',P],['jd',d],['jn',n],['jdl',dl],['jt',tt],['js',ss]].forEach(([k,v])=>{if(!(v>0))bad.push(k)});if(n>0&&!Number.isInteger(n))bad.push('jn');if(!(f>=1))bad.push('jf');if(bad.length)return {err:bad};
    const Ac=Math.PI*d*d/4,tau=f*P/(n*i*Ac),sm=f*P/(n*d*dl),n1=tt/tau,n2=ss/sm,nn=Math.min(n1,n2),need=Math.ceil(n/nn);
    const box=nn>=1?`<div class="rc-ok">✓ Соединение выдерживает расчётную нагрузку (определяет ${n1<n2?'срез заклёпок':'смятие листа'})</div>`:`<div class="rc-no">✕ Соединение не выдерживает: разрушится по ${n1<n2?'срезу заклёпок':'смятию листа'}. Нужно не меньше ${need} заклёпок.</div>`;
    return {c:{f,lim:0,sr:0,n:nn},html:`<div class="rc-res"><div><span>τ среза в заклёпке</span><b>${fmt(tau)}</b><i>МПа</i></div><div><span>σ смятия листа</span><b>${fmt(sm)}</b><i>МПа</i></div><div><span>Запас по срезу</span><b>${fmt(n1,2)}</b></div><div><span>Запас по смятию</span><b>${fmt(n2,2)}</b></div></div>${box}
      <h3>Ход решения</h3><ol class="rc-steps"><li>Расчётная сила Pр = f·P = ${fmt(f)}·${fmt(P/1e3)} = ${fmt(f*P/1e3)} кН.</li>
      <li>Площадь среза одной заклёпки πd²/4 = ${fmt(Ac)} мм²; всего срезов n·i = ${n}·${i} = ${n*i}.</li>
      <li>τ = Pр/(n·i·πd²/4) = ${fmt(f*P)}/(${n*i}·${fmt(Ac)}) = <b>${fmt(tau)} МПа</b>; запас ${fmt(tt)}/${fmt(tau)} = ${fmt(n1,2)}.</li>
      <li>σсм = Pр/(n·d·δ) = ${fmt(f*P)}/(${n}·${fmt(d)}·${fmt(dl)}) = <b>${fmt(sm)} МПа</b>; запас ${fmt(ss)}/${fmt(sm)} = ${fmt(n2,2)}.</li></ol>`,
      why:`<div class="rc-why"><p>Срез зависит от площади заклёпки (d²), а смятие — от площади «отпечатка» заклёпки в листе (d·δ). Поэтому в тонком листе толстая заклёпка бесполезна: она не срежется, но продавит лист. Равнопрочным соединение получается, когда оба запаса близки${Math.abs(n1-n2)/Math.min(n1,n2)<0.25?', как здесь':''}: здесь ${n1<n2?'слабее заклёпки, помогут вторая плоскость среза или больший диаметр':'слабее лист, помогут больше заклёпок меньшего диаметра или утолщение листа в зоне шва (подкладка)'}.</p></div>`,
      ai:`заклёпочный шов, P = ${fmt(P/1e3)} кН, d = ${fmt(d)} мм, n = ${n}, i = ${i}, δ = ${fmt(dl)} мм, τ = ${fmt(tau)} МПа, σсм = ${fmt(sm)} МПа`}}};

C.virazh={t:'Перегрузка в вираже',f:'n = 1 / cos γ',sec:false,mat:false,
  lead:'Перегрузка, радиус и время разворота самолёта в установившемся вираже с креном γ.',
  where:'В вираже подъёмная сила наклонена вместе с крылом: её вертикальная часть держит вес, горизонтальная заворачивает самолёт. Чтобы не терять высоту, подъёмную силу приходится увеличивать, и крыло нагружается в n раз сильнее, чем в горизонтальном полёте. Отсюда берутся эксплуатационные перегрузки для расчёта крыла.',lk:['krylo','skhemy'],
  form:()=>fld('vV','Скорость V','км/ч')+fld('vg','Угол крена γ','°','От 0 до 85°. Пассажирские самолёты обычно до 30°, пилотажные до 80°.')+fld('vm','Масса самолёта m','кг','Для подъёмной силы.'),
  calc(){const V=num(ST.vV)/3.6,gm=num(ST.vg),m=num(ST.vm);const bad=[];if(!(V>0))bad.push('vV');if(!(gm>0&&gm<=85))bad.push('vg');if(!(m>0))bad.push('vm');if(bad.length)return {err:bad};
    const r=gm*Math.PI/180,n=1/Math.cos(r),R=V*V/(g*Math.tan(r)),T=2*Math.PI*R/V,Y=n*m*g,om=360/T;
    return {c:null,html:`<div class="rc-res"><div><span>Перегрузка n</span><b>${fmt(n,2)}</b></div><div><span>Радиус виража R</span><b>${fmt(R)}</b><i>м</i></div><div><span>Время полного виража</span><b>${fmt(T,1)}</b><i>с</i></div><div><span>Подъёмная сила Y</span><b>${fmt(Y/1e3)}</b><i>кН</i></div></div>
      ${n>2.5?`<div class="rc-warn">Перегрузка ${fmt(n,2)} больше 2,5 — предела для пассажирских самолётов. Такой вираж доступен только манёвренным самолётам.</div>`:''}
      <h3>Ход решения</h3><ol class="rc-steps"><li>Вертикальная составляющая подъёмной силы уравновешивает вес: Y·cos γ = G, отсюда n = Y/G = 1/cos ${fmt(gm)}° = <b>${fmt(n,2)}</b>.</li>
      <li>Горизонтальная составляющая Y·sin γ создаёт центростремительное ускорение: R = V²/(g·tg γ) = ${fmt(V,1)}²/(9,81·${fmt(Math.tan(r),3)}) = <b>${fmt(R)} м</b>.</li>
      <li>Время виража T = 2πR/V = ${fmt(T,1)} с; угловая скорость ${fmt(om,2)} °/с.</li>
      <li>Подъёмная сила Y = n·m·g = ${fmt(Y/1e3)} кН.</li></ol>
      <div class="rc-row"><button class="btn blue" data-rc-go="krylo" data-wn="${n.toFixed(2)}" data-wm="${m}">Посчитать нагрузку на крыло при n = ${fmt(n,2)}</button></div>`,
      why:`<div class="rc-why"><p>Перегрузка зависит только от крена и не зависит от скорости и массы: при 60° она всегда равна 2, при 75° почти 4. А радиус растёт как квадрат скорости: реактивный самолёт на тех же 60° крена разворачивается по кругу в несколько километров.</p></div>`,
      ai:`вираж, V = ${fmt(V*3.6)} км/ч, крен ${fmt(gm)}°, n = ${fmt(n,2)}, R = ${fmt(R)} м`}}};

C.posadka={t:'Посадочный удар',f:'nэ = Vy² / (2·g·η·s)',sec:false,mat:false,
  lead:'Перегрузка и сила на опору шасси при посадке: кинетическая энергия вертикального снижения поглощается амортизатором на его ходе.',
  where:'При касании полосы самолёт имеет вертикальную скорость 2–3,5 м/с. Её энергию за доли секунды должен поглотить амортизатор основной опоры: газ и жидкость в цилиндре сжимаются, жидкость продавливается через отверстия и превращает энергию в тепло. Чем больше ход амортизатора и его коэффициент полноты, тем мягче удар и легче конструкция.',lk:['shassi','skhemy'],
  form:()=>sel('lac','Самолёт класса',[['','— не выбран —'],...acList()])+fld('lm','Посадочная масса m','кг',ST.lac&&String(ST.lm).trim()!==''&&num(ST.lm)===acVal(ST.lac,/[Пп]осадочная масса/)?`Максимальная посадочная масса из карточки самолёта. Версия: <span>${E(((window.SITE.aircraft||[]).find(a=>a.slug===ST.lac)||{}).mod||((window.SITE.aircraft||[]).find(a=>a.slug===ST.lac)||{}).name||'')}</span>.`:ST.lac&&String(ST.lm).trim()===''?'Для этого самолёта на сайте нет подтверждённой посадочной массы. Введите её сами, например по руководству по лётной эксплуатации; максимальная взлётная масса сюда не подставляется.':'')+fld('lvy','Вертикальная скорость касания Vy','м/с','По нормам обычно 2,5–3,7 м/с.')+fld('ls','Ход амортизатора s','мм')+fld('le','Коэффициент полноты диаграммы η','','0,5 — пружина, 0,7–0,85 — жидкостно-газовый амортизатор.')+sel('lk','Число основных опор',[['2','2'],['3','3'],['4','4']]),
  calc(){const m=num(ST.lm),vy=num(ST.lvy),s=num(ST.ls)/1000,e=num(ST.le),k=num(ST.lk);const bad=[];if(!(m>0))bad.push('lm');if(!(vy>0))bad.push('lvy');if(!(s>0))bad.push('ls');if(!(e>0&&e<=1))bad.push('le');if(bad.length)return {err:bad};
    const A=m*vy*vy/2,P=A/(e*s),n=P/(m*g),Pk=P/k,tm=2*s/vy;
    return {c:null,html:`<div class="rc-res"><div><span>Перегрузка nэ</span><b>${fmt(n,2)}</b></div><div><span>Сила на все опоры</span><b>${fmt(P/1e3)}</b><i>кН</i></div><div><span>Сила на одну опору</span><b>${fmt(Pk/1e3)}</b><i>кН</i></div><div><span>Энергия удара</span><b>${fmt(A/1e3)}</b><i>кДж</i></div></div>
      <h3>Ход решения</h3><ol class="rc-steps"><li>Кинетическая энергия вертикального движения A = m·Vy²/2 = ${fmt(m)}·${fmt(vy)}²/2 = ${fmt(A)} Дж.</li>
      <li>Подъёмная сила в момент касания принята равной весу, поэтому вся энергия A поглощается амортизаторами: A = η·P·s.</li>
      <li>P = A/(η·s) = ${fmt(A)}/(${fmt(e)}·${fmt(s,3)}) = <b>${fmt(P/1e3)} кН</b>; на одну опору ${fmt(Pk/1e3)} кН.</li>
      <li>Перегрузка nэ = P/(m·g) = <b>${fmt(n,2)}</b>; время обжатия примерно 2s/Vy = ${fmt(tm,2)} с.</li></ol>`,
      why:`<div class="rc-why"><p>Энергия удара растёт как квадрат вертикальной скорости: «жёсткая» посадка с 4 м/с вместо 3 даёт почти вдвое большую нагрузку на шасси. Удвоить ход амортизатора — значит вдвое снизить силу, но стойка станет длиннее и тяжелее, поэтому ход выбирают компромиссом.</p><p>Это упрощённая схема с одним амортизатором. В реальном расчёте учитывают обжатие пневматика, раскрутку колеса и работу подъёмной силы.</p></div>`,
      ai:`посадочный удар, m = ${fmt(m)} кг, Vy = ${fmt(vy)} м/с, s = ${fmt(s*1000)} мм, η = ${fmt(e)}, nэ = ${fmt(n,2)}, P на опору = ${fmt(Pk/1e3)} кН`}}};

/* ---------- «Что это такое» ---------- */
const WHAT={
  izgib:'Изгиб — это когда балку нагружают поперёк её оси, и она гнётся. Волокна с одной стороны растягиваются, с другой сжимаются, а посередине проходит нейтральный слой, длина которого не меняется. Чем дальше волокно от нейтрального слоя, тем сильнее оно нагружено, поэтому опасны крайние точки сечения.',
  rastyazhenie:'Растяжение и сжатие — самый простой вид нагружения: сила направлена вдоль стержня. Напряжение одинаково во всех точках сечения и равно силе, делённой на площадь. Сжатый длинный стержень опасен по-другому: при некоторой силе он внезапно выгибается вбок (теряет устойчивость), даже если напряжение ещё далеко от предела прочности.',
  sdvig:'При изгибе в балке кроме нормальных возникают касательные напряжения: слои материала стремятся сдвинуться друг относительно друга, как листы в пачке бумаги, которую сгибают. Формула Журавского показывает, как эти напряжения распределены по высоте сечения: на верхней и нижней кромке нуль, в середине максимум.',
  krylo:'Крыло в полёте — консольная балка, закреплённая у фюзеляжа и нагруженная подъёмной силой по всему размаху. Подъёмная сила складывается из небольших сил на каждом участке, и в корне крыла собирается самая большая перерезывающая сила и самый большой изгибающий момент. Именно там ставят самые мощные полки лонжеронов и узлы стыковки.',
  napor:'Скоростной напор — это давление, которое создаёт набегающий поток, если его полностью остановить. Он равен половине произведения плотности воздуха на квадрат скорости. Через напор выражаются все аэродинамические силы: подъёмная сила, сопротивление, нагрузки на рули.',
  normy1941:'Нормы прочности — свод правил, по которым конструктор определяет, на какие нагрузки рассчитывать каждый агрегат. Для вертикального оперения Нормы 1941 года задают два случая: манёвренный (лётчик резко отклоняет руль направления) и демпфирующий (оперение гасит колебания самолёта по рысканию).',
  kruchenie:'Кручение — нагружение, при котором сечения поворачиваются друг относительно друга вокруг оси балки. В тонкостенном замкнутом контуре (кессоне) крутящий момент передаётся потоком касательных усилий, который бежит по кругу вдоль всего контура и одинаков в каждой его точке. Формулу для этого получил немецкий инженер Р. Бредт в 1896 году.',
  progib:'Прогиб — перемещение точки балки поперёк её оси под нагрузкой. Прочность отвечает на вопрос «не сломается ли», а жёсткость — «не слишком ли сильно деформируется». Для крыла и оперения важно и то и другое: излишне гибкое крыло меняет свою аэродинамику и может попасть во флаттер.',
  obshivka:'Тонкий лист легко держит растяжение, но при сжатии или сдвиге внезапно выпучивается волнами — теряет устойчивость. Критическое напряжение, при котором это происходит, зависит от отношения толщины листа к ширине панели и от модуля упругости, а не от прочности материала. Поэтому обшивку дробят на узкие панели стрингерами и нервюрами.',
  soedinenie:'Заклёпка соединяет два листа и передаёт силу с одного на другой. Если листы тянуть в разные стороны, заклёпку стремится разрезать по плоскости между ними (срез), а её стержень давит на стенку отверстия в листе (смятие). Соединение рассчитывают на оба случая и берут меньший запас.',
  virazh:'Вираж — разворот самолёта в горизонтальной плоскости с креном. Подъёмная сила наклоняется вместе с крылом и раскладывается на две части: вертикальная держит самолёт, горизонтальная тянет его по кругу. Перегрузка показывает, во сколько раз подъёмная сила больше веса; лётчик ощущает её как увеличение собственного веса.',
  posadka:'При посадке самолёт касается полосы с вертикальной скоростью, и шасси должно погасить её за короткий ход амортизатора. Работа, которую совершает сила в амортизаторе на его ходе, равна кинетической энергии удара. Коэффициент полноты η показывает, насколько равномерно амортизатор держит силу на всём ходе.'
};

/* ---------- анимации процесса (SVG + SMIL) ---------- */
const AN={},sv=(body,cap)=>`<svg class="rc-svg rc-anim" viewBox="0 0 520 230" role="img" aria-label="${E(cap)}">${body}</svg><p class="rc-note" style="margin:4px 0 0">${cap}</p>`;
const kts=v=>{const n=v.split(';').length;return Array.from({length:n},(_,i)=>(i/(n-1)).toFixed(3)).join(';')};
const an=(attr,vals,dur=3,kt)=>{kt=kt||kts(vals);return `<animate attributeName="${attr}" values="${vals}" dur="${dur}s" repeatCount="indefinite"${kt?` keyTimes="${kt}"`:''} calcMode="spline" keySplines="${Array(vals.split(';').length-1).fill('.45 0 .55 1').join(';')}"/>`};
const tr=(vals,dur=3,type='translate',kt)=>{kt=kt||kts(vals);return `<animateTransform attributeName="transform" type="${type}" values="${vals}" dur="${dur}s" repeatCount="indefinite"${kt?` keyTimes="${kt}"`:''} calcMode="spline" keySplines="${Array(vals.split(';').length-1).fill('.45 0 .55 1').join(';')}"/>`};
const arrow=(x1,y1,x2,y2,col='var(--red)',w=2.5)=>{const a=Math.atan2(y2-y1,x2-x1),h=9;return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${col}" stroke-width="${w}"/><path d="M${x2},${y2}L${x2-h*Math.cos(a-0.45)},${y2-h*Math.sin(a-0.45)}L${x2-h*Math.cos(a+0.45)},${y2-h*Math.sin(a+0.45)}Z" fill="${col}"/>`};
const wall=x=>`<line x1="${x}" y1="40" x2="${x}" y2="190" stroke="var(--ink)" stroke-width="3"/>${Array.from({length:10},(_,i)=>`<line x1="${x}" y1="${46+i*15}" x2="${x-12}" y2="${58+i*15}" stroke="var(--mute)"/>`).join('')}`;
const T=(x,y,t,cls='',anc='start')=>`<text x="${x}" y="${y}" class="${cls}" text-anchor="${anc}">${t}</text>`;

AN.beam=(lbl,dist,up)=>{const st='M40,98 Q300,98 470,98 L470,122 Q300,122 40,122 Z',bt=up?'M40,98 Q300,98 462,47 L466,70 Q300,122 40,122 Z':'M40,98 Q300,98 466,150 L462,173 Q300,122 40,122 Z';
  const arr=dist?Array.from({length:8},(_,i)=>{const x=80+i*52;return `<g>${arrow(x,40,x,88,'var(--red)',2)}${tr('0,0;0,'+(Math.pow((x-40)/430,2)*52).toFixed(1)+';0,0')}</g>`}).join(''):(up?`<g>${arrow(466,190,466,130)}${tr('0,0;0,-52;0,0')}</g>`:`<g>${arrow(466,30,466,90)}${tr('0,0;0,52;0,0')}</g>`);
  return sv(`${wall(40)}<path d="${st}" fill="var(--soft)" stroke="var(--ink)" stroke-width="1.6">${an('d',st+';'+bt+';'+st)}</path>
  <path d="M40,110 Q300,110 468,110" fill="none" stroke="var(--red)" stroke-dasharray="6 5">${an('d','M40,110 Q300,110 468,110;M40,110 Q300,110 '+(up?'464,59':'464,161')+';M40,110 Q300,110 468,110')}</path>${arr}
  <g opacity="0">${an('opacity','0;1;0')}${T(56,88,up?'сжатие':'растяжение','m')}${T(56,142,up?'растяжение':'сжатие','m')}</g>
  ${T(250,214,'нейтральный слой — длина не меняется','m','middle')}`,lbl)};
AN.izgib=()=>AN.beam('Консоль под силой на конце, направленной вверх, как подъёмная сила на крыле. Положительный момент M: верхние волокна сжимаются (σ < 0), нижние растягиваются (σ > 0), пунктир — нейтральный слой.',false,true);
AN.progib=()=>AN.beam(ST.pT==='q'?'Консоль под распределённой нагрузкой: прогиб растёт к концу пропорционально четвёртой степени расстояния.':'Консоль под силой на конце: конец опускается на величину прогиба f и поворачивается на угол θ.',ST.pT==='q');
AN.rastyazhenie=()=>{const cmp=num(ST.N)<0;
  if(!cmp)return sv(`<rect x="110" y="95" width="300" height="40" fill="var(--soft)" stroke="var(--ink)" stroke-width="1.6">${an('x','110;95;110')}${an('width','300;330;300')}</rect>
    ${Array.from({length:9},(_,i)=>`<line x1="${140+i*30}" y1="95" x2="${140+i*30}" y2="135" stroke="var(--mute)" stroke-dasharray="3 3">${an('x1',`${140+i*30};${127+i*33.3};${140+i*30}`)}${an('x2',`${140+i*30};${127+i*33.3};${140+i*30}`)}</line>`).join('')}
    <g>${arrow(105,115,40,115)}${tr('0,0;-15,0;0,0')}</g><g>${arrow(415,115,480,115)}${tr('0,0;15,0;0,0')}</g>
    ${T(260,170,'N','','middle')}${T(260,195,'сечения остаются плоскими и расходятся равномерно: σ = N/A во всех точках','m','middle')}`,'Растяжение: стержень удлиняется на Δl, расстояния между сечениями растут одинаково.');
  const fl='M110,105 C210,105 310,105 410,105 L410,125 C310,125 210,125 110,125 Z',bw='M118,105 C210,55 310,55 402,105 L402,125 C310,75 210,75 118,125 Z';
  return sv(`<path d="${fl}" fill="var(--soft)" stroke="var(--ink)" stroke-width="1.6">${an('d',fl+';'+fl+';'+bw+';'+fl,4,'0;.35;.7;1')}</path>
    <g>${arrow(40,115,104,115)}${tr('0,0;0,0;8,0;0,0',4,'translate','0;.35;.7;1')}</g><g>${arrow(480,115,416,115)}${tr('0,0;0,0;-8,0;0,0',4,'translate','0;.35;.7;1')}</g>
    ${T(260,170,'сжатие: при P > Pкр стержень выпучивается вбок','m','middle')}${T(260,195,'Pкр = π²EI/(μl)²','','middle')}`,'Сжатый стержень: пока сила меньше критической, он только укорачивается; при P > Pкр внезапно выгибается — теряет устойчивость.')};
AN.sdvig=()=>{const sq='M200,60 L320,60 L320,180 L200,180 Z',sk='M232,60 L352,60 L320,180 L200,180 Z';
  return sv(`<path d="${sq}" fill="var(--soft)" stroke="var(--ink)" stroke-width="1.6">${an('d',sq+';'+sk+';'+sq)}</path>
    <g>${arrow(210,48,320,48)}${tr('0,0;32,0;0,0')}</g>${arrow(310,194,200,194)}
    <g>${arrow(336,170,336,70)}${tr('0,0;16,0;0,0')}</g>${arrow(184,70,184,170)}
    ${T(80,100,'τ сдвигает','m')}${T(80,120,'верхнюю грань','m')}${T(80,140,'относительно','m')}${T(80,160,'нижней','m')}
    <g opacity="0">${an('opacity','0;1;0')}${T(370,130,'угол сдвига γ','m')}</g>`,'Элемент стенки балки при сдвиге: квадрат перекашивается в параллелограмм, касательные напряжения действуют парами по всем граням.')};
AN.kruchenie=()=>sv(`<rect x="130" y="70" width="260" height="90" rx="4" fill="var(--soft)" stroke="var(--ink)" stroke-width="1.6"/>
  <rect x="130" y="70" width="260" height="90" rx="4" fill="none" stroke="var(--red)" stroke-width="3" stroke-dasharray="16 12"><animate attributeName="stroke-dashoffset" values="0;-56" dur="1.2s" repeatCount="indefinite"/></rect>
  <g transform="translate(260,115)"><g><path d="M-30,0 A30,30 0 1,1 0,30" fill="none" stroke="var(--ink)" stroke-width="2"/><path d="M0,30 l10,-8 l-2,12 z" fill="var(--ink)"/><animateTransform attributeName="transform" type="rotate" values="0;360" dur="4s" repeatCount="indefinite"/></g></g>
  ${T(260,58,'обшивка δ','m','middle')}${T(400,118,'стенка δс','m')}${T(260,190,'поток q = Mк/(2Ω) бежит по замкнутому контуру','m','middle')}${T(262,120,'Mк','','middle')}`,'Сечение кессона крыла: крутящий момент передаётся потоком касательных усилий, который одинаков по всему контуру.');
AN.obshivka=()=>{const N=41,pts=w=>Array.from({length:N},(_,i)=>{const x=60+400*i/(N-1);const y=120+(w?(ST.oT==='sdv'?14:18)*Math.sin(Math.PI*4*i/(N-1)):0);return `${x.toFixed(1)},${y.toFixed(1)}`}).join(' ');
  const strs=[60,160,260,360,460].map(x=>`<rect x="${x-4}" y="120" width="8" height="26" fill="var(--ink)"/>`).join('');
  return sv(`<polyline points="${pts(0)}" fill="none" stroke="var(--ink)" stroke-width="2.4">${an('points',pts(0)+';'+pts(0)+';'+pts(1)+';'+pts(0),4,'0;.35;.65;1')}</polyline>${strs}
    <g>${arrow(10,120,52,120)}</g><g>${arrow(510,120,468,120)}</g>
    ${T(260,70,'панель между стрингерами шириной b выпучивается полуволнами','m','middle')}${T(110,175,'стрингер','m','middle')}`,ST.oT==='sdv'?'Обшивка при сдвиге: появляются наклонные складки между стрингерами и нервюрами.':'Обшивка при сжатии: пока σ < σкр, лист плоский; выше σкр он выпучивается волнами, а стрингеры продолжают держать нагрузку.')};
AN.soedinenie=()=>{const r=x=>{const a=`M${x-5},82 L${x+5},82 L${x+5},128 L${x-5},128 Z`,b=`M${x-9},82 L${x+1},82 L${x+9},128 L${x-1},128 Z`;return `<path d="${a}" fill="var(--red)">${an('d',a+';'+b+';'+a)}</path>`};
  return sv(`<g><rect x="40" y="90" width="300" height="14" fill="var(--soft)" stroke="var(--ink)"/>${tr('0,0;-6,0;0,0')}</g>
    <g><rect x="180" y="106" width="300" height="14" fill="var(--soft)" stroke="var(--ink)"/>${tr('0,0;6,0;0,0')}</g>
    ${[215,255,295].map(r).join('')}<g>${arrow(36,97,8,97)}${tr('0,0;-6,0;0,0')}</g><g>${arrow(484,113,512,113)}${tr('0,0;6,0;0,0')}</g>
    ${T(255,170,'срез — по плоскости между листами','m','middle')}${T(255,192,'смятие — стержень давит на стенку отверстия','m','middle')}`,'Соединение внахлёстку: листы тянут в разные стороны, заклёпки перекашиваются и работают на срез и смятие.')};
AN.krylo=()=>{const L=t=>`M234,118 Q140,118 40,${118-t} L40,${125-t} Q140,125 234,127 Z`,R=t=>`M286,118 Q380,118 480,${118-t} L480,${125-t} Q380,125 286,127 Z`;
  const ar=[60,100,140,180,340,380,420,460].map(x=>{const d=Math.pow(Math.abs(x-260)/220,2)*34;const h=36*Math.sqrt(Math.max(0.15,1-Math.pow((Math.abs(x-260)-26)/200,2)));return `<g>${arrow(x,118-d*0+0,x,118-h)}${tr('0,0;0,'+(-d).toFixed(1)+';0,0')}</g>`}).join('');
  return sv(`<path d="${L(0)}" fill="var(--soft)" stroke="var(--ink)" stroke-width="1.5">${an('d',L(0)+';'+L(34)+';'+L(0))}</path><path d="${R(0)}" fill="var(--soft)" stroke="var(--ink)" stroke-width="1.5">${an('d',R(0)+';'+R(34)+';'+R(0))}</path>
    <circle cx="260" cy="122" r="28" fill="var(--soft)" stroke="var(--ink)" stroke-width="1.6"/>${ar}
    ${arrow(260,150,260,205,'var(--ink)')}${T(270,200,'G','')}${T(260,30,'подъёмная сила распределена по размаху','m','middle')}`,'Вид спереди: подъёмная сила изгибает консоли вверх, наибольший момент — в корне крыла у фюзеляжа.')};
AN.napor=()=>sv(`${[60,90,120,150,180].map((y,i)=>{const d=y===120?'M20,120 L330,120':`M20,${y} C200,${y} 300,${y+(y<120?-1:1)*(20+Math.abs(120-y)*0.15)} 500,${y+(y<120?-1:1)*(20+Math.abs(120-y)*0.15)}`;return `<path d="${d}" fill="none" stroke="var(--mute)" stroke-width="1.4" stroke-dasharray="10 14"><animate attributeName="stroke-dashoffset" values="0;-48" dur="${0.9}s" repeatCount="indefinite"/></path>`}).join('')}
  <rect x="330" y="80" width="12" height="80" fill="var(--ink)"/><circle cx="330" cy="120" r="6" fill="var(--red)">${an('r','5;9;5',1.2)}</circle>
  ${T(160,212,'поток V, плотность ρ','m','middle')}${T(20,30,'в точке торможения давление выше на q','m')}`,'Набегающий поток тормозится перед препятствием, и давление в точке торможения вырастает ровно на скоростной напор q = ρV²/2.');
AN.normy1941=()=>{return sv(`<line x1="40" y1="115" x2="320" y2="115" stroke="var(--ink)" stroke-width="10" stroke-linecap="round"/>
  <path d="M220,115 L340,115" stroke="var(--ink)" stroke-width="5"/>
  <g><line x1="340" y1="115" x2="420" y2="115" stroke="var(--red)" stroke-width="5" stroke-linecap="round"/>${tr('0 340 115;-22 340 115;0 340 115;22 340 115;0 340 115',4,'rotate')}</g>
  <g opacity="0">${arrow(290,115,290,55)}${an('opacity','0;1;0;0;0',4)}</g><g opacity="0">${arrow(290,115,290,175)}${an('opacity','0;0;0;1;0',4)}</g>
  ${T(90,100,'фюзеляж (вид сверху)','m')}${T(260,205,'руль отклоняется — на киль действует боковая сила ±P','m','middle')}`,'Вид сверху на хвост: лётчик отклоняет руль направления, и на вертикальное оперение действует манёвренная боковая нагрузка то в одну, то в другую сторону.')};
AN.virazh=()=>{const gm=Math.min(85,Math.max(0,num(ST.vg)||0));
  return sv(`<circle cx="120" cy="108" r="72" fill="none" stroke="var(--mute)" stroke-dasharray="4 6"/>
    <g><path d="M0,-10 L4,0 L14,2 L14,5 L4,5 L3,12 L7,14 L-7,14 L-3,12 L-4,5 L-14,5 L-14,2 L-4,0 Z" fill="var(--ink)" transform="rotate(90) scale(1.2)"/><animateMotion dur="6s" repeatCount="indefinite" rotate="auto" path="M192,108 A72,72 0 1,1 48,108 A72,72 0 1,1 192,108"/></g>
    ${T(120,222,'вид сверху: радиус R','m','middle')}
    <g transform="translate(380,120)"><g>${tr(`0;${-gm};${-gm};0`,5,'rotate','0;.3;.8;1')}
      <line x1="-90" y1="0" x2="90" y2="0" stroke="var(--ink)" stroke-width="5" stroke-linecap="round"/><circle r="12" fill="var(--soft)" stroke="var(--ink)" stroke-width="2"/>
      ${arrow(0,0,0,-80)}${T(8,-70,'Y','')}</g>
      ${arrow(0,0,0,70,'var(--ink)')}${T(8,66,'G','')}</g>
    ${T(380,222,`вид спереди: крен ${fmt(gm)}°`,'m','middle')}`,`Слева самолёт идёт по кругу, справа — вид спереди: подъёмная сила Y наклонена на угол крена, её вертикальная часть равна весу G, поэтому Y = G/cos γ.`)};
AN.posadka=()=>{const kt='0;.4;.6;.75;1';
  return sv(`<line x1="20" y1="200" x2="500" y2="200" stroke="var(--ink)" stroke-width="2"/>${Array.from({length:16},(_,i)=>`<line x1="${30+i*30}" y1="200" x2="${20+i*30}" y2="212" stroke="var(--mute)"/>`).join('')}
    <g>${tr('0,0;0,60;0,96;0,88;0,60',4,'translate',kt)}<rect x="140" y="20" width="240" height="40" rx="20" fill="var(--soft)" stroke="var(--ink)" stroke-width="1.6"/><rect x="252" y="60" width="16" height="50" fill="var(--ink)"/></g>
    <g>${tr('0,0;0,60;0,60;0,60;0,60',4,'translate',kt)}<rect x="255" y="96" width="10" height="44" fill="var(--red)"/><circle cx="260" cy="140" r="20" fill="var(--soft)" stroke="var(--ink)" stroke-width="3"/></g>
    <g opacity="0">${an('opacity','0;0;1;0;0',4,kt)}${T(300,130,'амортизатор обжимается на ход s','m')}</g>
    ${T(80,60,'Vy','')}${arrow(100,40,100,90,'var(--ink)',2)}`,'Посадка: колесо касается полосы, корпус продолжает двигаться вниз, амортизатор сжимается на ход s и гасит энергию удара.')};

ORDER.length=0;ORDER.push('izgib','rastyazhenie','sdvig','kruchenie','progib','obshivka','soedinenie','krylo','virazh','posadka','napor','normy1941');
const GROUPS=[['Сопротивление материалов',['izgib','rastyazhenie','sdvig','kruchenie','progib','obshivka','soedinenie']],['Нагрузки на самолёт',['krylo','virazh','posadka','napor','normy1941']]];
['izgib','rastyazhenie','sdvig'].forEach(k=>{C[k].sec=true;C[k].mat=true});

/* ---------- страница ---------- */
function page(id){
  const c=C[id]||C.izgib;id=C[id]?id:'izgib';
  const tabs=GROUPS.map(([gn,ks])=>`<div class="rc-grp">${gn}</div><nav class="rc-tabs" aria-label="${gn}">${ks.map(k=>`<a href="#raschet-${k}"${k===id?' class="on" aria-current="page"':''}><b>${C[k].t}</b><span>${C[k].f}</span></a>`).join('')}</nav>`).join('');
  return `<section class="band rc-hero"><div class="wrap"><h1>Расчёты</h1>${tabs}</div></section>
  <section class="band" style="padding-block:12px 0"><div class="wrap rc-intro"><div class="rc-box" id="rc-anim">${AN[id]?AN[id]():''}</div><div class="rc-box"><h3>Что это такое</h3><div class="rc-f">${c.f}</div><p>${WHAT[id]||''}</p></div></div></section>
  <section class="band" style="padding-top:16px"><div class="wrap rc" id="rc" data-id="${id}">
  <div><div class="rc-box"><h3>${c.t}</h3><p class="small mute" style="margin:0 0 8px">${c.lead}</p>${c.form()}</div>${c.mat?matBox(c.mat):''}
    <div class="rc-row"><button class="btn blue" data-rc-run>Рассчитать</button><button class="btn" data-rc-reset>Сбросить значения</button><button class="btn" type="button" data-rc-print onclick="window.print()">Распечатать решение</button></div></div>
  <div><div class="rc-box" id="rc-out" aria-live="polite"></div>
    <div class="rc-box"><h3>Где это в конструкции</h3><p>${c.where}</p>${links(c.lk)}</div>
    <div class="rc-box rc-ai"><details><summary>Условие задачи с вашими числами</summary><p class="rc-note">Готовый текст условия и результата. Его можно скопировать в отчёт или отправить преподавателю.</p><textarea id="rc-ai" readonly></textarea><div class="rc-row"><button class="btn" data-rc-copy>Скопировать</button></div></details></div>
  </div></div></section>`;
}
const RM=matchMedia('(prefers-reduced-motion: reduce)');
function animInit(){document.querySelectorAll('#rc-anim svg').forEach(s=>{if(RM.matches&&s.pauseAnimations){s.setCurrentTime(1.5);s.pauseAnimations()}})}
/* Английская версия: обозначения с русскими индексами и текст «Условие задачи» (i18n.js переводит остальное по en.json). */
const EN=()=>window.LANG==='en'||document.documentElement.lang==='en';
const SYM=[['σрасч','σd'],['τрасч','τd'],['σкр','σcr'],['τкр','τcr'],['σсм','σbr'],['τср','τsh'],['Mк','Mt'],['Yк','Yr'],['zцд','zcp'],['nэ','nL'],['Pэ','PL'],['Pр','Pu'],['Qэ','QL'],['Qр','Qu'],['Mэ','ML'],['Mр','Mu'],['δс','δw'],['nуст','nst'],['ycт','yst'],['σв','σu'],['tст','tw']];
function symTx(t){for(const [a,b] of SYM)t=t.split(a).join(b);return t}
function enSym(){const box=document.getElementById('app');if(!box)return;const w=document.createTreeWalker(box,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const t=n.nodeValue;if(/[στMYzQPnδt][а-яё]/.test(t)){const v=window.__i18nT?window.__i18nT(t):null,u=symTx(v==null?t:t.match(/^\s*/)[0]+v+t.match(/\s*$/)[0]);if(u!==t)n.nodeValue=u}}}
const AIW=[['Учебный расчёт','Training calculation'],['Источник: сайт «Виртуальный кабинет конструкции самолётов», раздел «Расчёты».','Source: website "Virtual classroom of aircraft structures", section "Calculations".'],['запас прочности','safety margin'],['Материал','Material'],
 ['сдвиг по Журавскому','shear (Zhuravsky formula)'],['нагрузка на консоль крыла','load on the wing panel'],['скоростной напор','dynamic pressure'],['вертикальное оперение по Нормам прочности 1941 г.','vertical tail per the 1941 Strength Standards'],['манёвренная','manoeuvring'],['демпфирующая','damping'],
 ['кручение кессона по Бредту','wing box torsion (Bredt formula)'],['прогиб консоли','cantilever deflection'],['устойчивость обшивки','skin buckling'],['заклёпочный шов','riveted joint'],['посадочный удар','landing impact'],['P на опору','P per gear leg'],
 ['растяжение','tension'],['сжатие','compression'],['изгиб','bending'],['сдвиг','shear'],['вираж','level turn'],['крен','bank'],[' на ',' over '],
 ['двутавр (лонжерон, балка пола)','I-beam (spar, floor beam)'],['прямоугольник (сплошной брус, полоса)','rectangle (solid bar, strip)'],['тавр (стрингер, пояс нервюры)','T-section (stringer, rib cap)'],['труба (подкос, тяга, ось)','tube (strut, rod, axle)'],['задать характеристики вручную','properties entered manually'],
 ['Д16Т (дюралюминий)','D16T (duralumin)'],['В95Т1 (высокопрочный алюминиевый)','V95T1 (high-strength aluminium)'],['АМг6 (алюминиево-магниевый)','AMg6 (aluminium-magnesium)'],['ВТ6 (титановый сплав)','VT6 (titanium alloy)'],['30ХГСА (сталь, термообработанная)','30KhGSA (heat-treated steel)'],['30ХГСН2А (сталь высокопрочная)','30KhGSN2A (high-strength steel)'],['Свои значения','custom values'],
 ['кН·м','kN·m'],['кН/м','kN/m'],['кН','kN'],['МПа','MPa'],['Па','Pa'],['км/ч','km/h'],['м/с','m/s'],['см⁴','cm⁴'],['см³','cm³'],['см²','cm²'],['м²','m²'],['мм','mm'],['кг','kg'],[' м,',' m,'],[' м.',' m.'],[' м\n',' m\n']];
function enAI(t){t=symTx(t);for(const [a,b] of AIW)t=t.split(a).join(b);return t.replace(/(\d),(\d)/g,'$1.$2').replace(/[\u00a0\u202f](?=\d{3})/g,',')}
function errMsg(k,v){const t=String(v).trim();if(t==='')return k==='lm'?'Введите посадочную массу.':'Введите значение.';
  if(isNaN(num(t)))return 'Не число. Введите одно число с запятой или точкой, например 1,5 или 1.5.';
  if(k==='jn')return 'Число заклёпок: целое, не меньше 1.';
  if(/^(f|wf|jf|vf)$/.test(k))return 'Коэффициент безопасности: не меньше 1.';
  if(k==='le')return 'Коэффициент полноты: больше 0 и не больше 1.';
  if(k==='N'||k==='Q')return 'Сила не может быть равна нулю. Знак задаёт направление.';
  if(k==='yq')return 'Точка должна лежать в сечении: от 0 до полной высоты; −1 — нейтральная ось.';
  if(SHAPES[ST.shape]&&SHAPES[ST.shape].f.some(x=>x[0]===k))return 'Размер не согласован с сечением: нужно число больше нуля, стенка не толще полки, полки не перекрывают высоту.';
  return 'Нужно число больше нуля.'}
function run(){
  const box=$('#rc');if(!box)return;const id=box.dataset.id,c=C[id];
  box.querySelectorAll('input.bad').forEach(i=>i.classList.remove('bad'));box.querySelectorAll('.rc-e').forEach(x=>x.remove());
  const fe=[...box.querySelectorAll('input[data-k]')].filter(i=>isNaN(num(i.value))||(/^(f|wf|jf|vf)$/.test(i.dataset.k)&&num(i.value)<1)).map(i=>i.dataset.k);
  let r;if(fe.length)r={err:fe};else{try{r=c.calc()}catch(e){r={err:['?']}}}
  const out=$('#rc-out');
  if(id==='virazh'){const A_=$('#rc-anim');if(A_&&A_.dataset.g!==String(ST.vg)){A_.dataset.g=ST.vg;A_.innerHTML=AN.virazh();animInit()}}
  const pb=box.querySelector('[data-rc-print]');if(pb)pb.disabled=!!r.err;box.classList.toggle('rc-bad',!!r.err);
  box.querySelectorAll('[aria-invalid]').forEach(i=>i.removeAttribute('aria-invalid'));
  if(r.err){const ai0=$('#rc-ai');if(ai0)ai0.value='';r.err.forEach(k=>{const i=box.querySelector(`[data-k="${k}"]`);if(!i)return;i.classList.add('bad');i.setAttribute('aria-invalid','true');if(i.tagName==='INPUT')i.insertAdjacentHTML('afterend',`<small class="rc-e" role="alert">${errMsg(k,i.value)}</small>`)});
    out.innerHTML=`<h3>Результат</h3><div class="rc-warn">Исправьте отмеченные поля. Пока данные неверны, результат и ход решения не показываются и не печатаются.</div>`;return}
  out.innerHTML=`<h3>Результат</h3>${r.html}${r.why?`<h3 style="margin-top:14px">Что это значит</h3>${r.why}`:''}`;
  const ai=$('#rc-ai');if(ai){const t=`Учебный расчёт: ${r.ai}.${r.c&&r.c.lim>0?` Материал ${matv().n}, f = ${fmt(r.c.f)}, [${id==='sdvig'?'τ':'σ'}] = ${fmt(r.c.lim)} МПа, запас прочности n = ${fmt(r.c.n,2)}.`:''}\nИсточник: сайт «Виртуальный кабинет конструкции самолётов», раздел «Расчёты».`;ai.value=EN()?enAI(t):t}
  if(EN())(window.__i18nReady||Promise.resolve()).then(()=>{setTimeout(enSym,60);setTimeout(enSym,400)}); // ключи словаря содержат русские индексы: заменять их можно только после его загрузки
}

/* ---------- события ---------- */
const app=document.getElementById('app');
let tm=0;
app.addEventListener('input',e=>{const k=e.target.dataset&&e.target.dataset.k;if(!k||!$('#rc'))return;ST[k]=e.target.value;save();clearTimeout(tm);tm=setTimeout(run,150)});
app.addEventListener('change',e=>{const k=e.target.dataset&&e.target.dataset.k;if(!k||!$('#rc'))return;ST[k]=e.target.value;if(e.target.tagName!=='SELECT'&&k!=='N'){save();return}
  if(k==='ac'&&ST.ac){const v=acVal(ST.ac,/Макс\. скорость/),m=acVal(ST.ac,/взлётная масса/);if(isFinite(v))ST.V=v;if(isFinite(m))ST.wm=m}
  if(k==='lac'&&ST.lac){const lm=acVal(ST.lac,/[Пп]осадочная масса/);ST.lm=isFinite(lm)?lm:''}
  save();const y=scrollY;rerender();scrollTo(0,y)});
app.addEventListener('click',e=>{
  if(e.target.closest('[data-rc-run]')){run();return}
  if(e.target.closest('[data-rc-reset]')){ST={...DEF};save();rerender();return}
  const cp=e.target.closest('[data-rc-copy]');if(cp){const t=$('#rc-ai');t.select();(navigator.clipboard?navigator.clipboard.writeText(t.value):Promise.reject()).then(()=>cp.textContent='Скопировано',()=>{try{document.execCommand('copy');cp.textContent='Скопировано'}catch(_){cp.textContent='Выделите текст и скопируйте'}});return}
  const go=e.target.closest('[data-rc-go]');if(go){const d=go.dataset;const mp={m:'M',q:'Q'};for(const [k,v] of Object.entries(d))if(k!=='rcGo')ST[mp[k]||k]=v;save();location.hash='raschet-'+d.rcGo}
});
function rerender(){const box=$('#rc');if(!box)return;app.innerHTML=page(box.dataset.id);run();animInit()}

/* ---------- маршрут ----------
   route() в index.html объявлен внутри блока {…}, снаружи его не подменить.
   Поэтому: route() рисует «Страница не найдена» для #raschet…, а наблюдатель сразу (до отрисовки кадра) ставит сюда калькулятор. */
const want=()=>{const m=(location.hash||'').slice(1).match(/^raschet(?:-([a-z0-9]+))?$/);return m?(C[m[1]]?m[1]:'izgib'):null};
function show(){const id=want();if(!id)return;const box=$('#rc');if(box&&box.dataset.id===id)return;
  app.innerHTML=page(id);document.querySelectorAll('#nav a').forEach(a=>a.classList.toggle('on',a.dataset.n==='raschet'));
  if(!box)scrollTo(0,0);run();animInit()}
new MutationObserver(show).observe(app,{childList:true});

/* пункт меню «Расчёты» перед «Тестами» */
const nav=document.getElementById('nav');
if(nav&&!nav.querySelector('[data-n=raschet]')){const a=document.createElement('a');a.href='#raschet';a.dataset.n='raschet';a.textContent='Расчёты';const t=nav.querySelector('[data-n=testy]');nav.insertBefore(a,t||null)}

/* плитка на странице «Устройство самолёта» */
new MutationObserver(()=>{const g=app.querySelector('.spgrid');if(g&&!g.querySelector('[href="#raschet"]'))g.insertAdjacentHTML('beforeend',`<a class="sptile" href="#raschet"><h2>Расчёты</h2><p>Учебный калькулятор с анимациями: изгиб, кручение кессона, прогиб, устойчивость обшивки, заклёпки, нагрузка на крыло, вираж, посадка и другие.</p><span class="small mute">12 расчётов с анимацией и ходом решения</span></a>`)}).observe(app,{childList:true});

show();
window.RC={C,section,isa,check};
})();
