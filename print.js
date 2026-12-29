/* print.js — подготовка страницы к печати: раскрыть свёрнутый текст, показать адреса ссылок,
   заменить 3D-просмотрщик снимком и дождаться картинок. После печати всё возвращается. */
(function(){
const app=document.getElementById('app'),root=document.documentElement;
// расчёты и плакаты печатаются по своим правилам
const own=()=>!!app.querySelector('.rc,.utwo,.u26');
const pics=()=>[...app.querySelectorAll('img')].filter(i=>!i.closest('.lb'));
let undo=[];
function before(){
  if(undo.length||own())return;
  // термины, части самолёта, разделы статьи, списки плакатов; ответы на вопросы остаются закрытыми
  app.querySelectorAll('details.terms:not([open]),details.part:not([open]),details.eart:not([open]),details.wlist:not([open]),details.dsec:not([open])')
    .forEach(d=>{d.open=true;undo.push(()=>{d.open=false})});
  app.querySelectorAll('a[href^="http"]').forEach(a=>{
    if(a.closest('.vidc,.gal,.exh')||a.matches('.vidc,.btn')||a.href.includes('/wiki/Category:'))return;
    const u=new URL(a.href),h=u.hostname.replace(/^www\./,'');if(a.textContent.includes(h))return;
    let s=a.href;try{s=decodeURI(s)}catch(e){}
    a.dataset.purl=s.length>110?h:s.replace(/^https?:\/\/(www\.)?/,'').replace(/\/$/,'');undo.push(()=>{delete a.dataset.purl});
  });
  const mv=app.querySelector('.vw model-viewer');
  if(mv&&mv.loaded)try{const i=new Image();i.className='psnap';i.alt='';i.src=mv.toDataURL('image/png');mv.after(i);undo.push(()=>i.remove())}catch(e){}
  if(!undo.length)undo.push(()=>{});
}
function after(){undo.forEach(f=>f());undo=[];root.classList.remove('pr-kon')}
addEventListener('beforeprint',before);
addEventListener('afterprint',after);

// картинки ниже экрана ещё не загружены: загрузить и только потом открыть окно печати (ждать не дольше 10 с)
function ready(){
  const w=pics().filter(i=>!(i.complete&&i.naturalWidth)).map(i=>{i.loading='eager';return new Promise(r=>{i.addEventListener('load',r,{once:true});i.addEventListener('error',r,{once:true})})});
  return Promise.race([Promise.all(w),new Promise(r=>setTimeout(r,10000))]);
}
document.addEventListener('click',e=>{const a=e.target.closest('[data-print]');if(!a)return;e.preventDefault();
  before();ready().then(()=>{root.classList.toggle('pr-kon',a.dataset.print==='kon');print()})});
addEventListener('keydown',e=>{
  if(!(e.ctrlKey||e.metaKey)||e.shiftKey||e.altKey||e.code!=='KeyP'||own())return;
  if(pics().every(i=>i.complete&&i.naturalWidth))return;
  e.preventDefault();before();ready().then(()=>print());
});
})();
