// Бланки всех номеров без браузерной печати: ответы не попадают в лист без ответов, ключ идёт в той же нумерации.
// node tools/prakt/test-blank.js [адрес сайта]
const {chromium}=require('playwright');const base=process.argv[2]||'http://localhost:8799/';
(async()=>{const b=await chromium.launch(),bad=[];let N=0;for(const lang of ['ru','en']){const p=await b.newPage();await p.goto(base+'?lang='+lang+'#list-53-62-73');await p.waitForSelector('[data-ul=print]:not(:disabled)');
const r=await p.evaluate(async()=>{const out=[],L=t=>Array.isArray(t)?(LANG==='en'?t[1]||t[0]:t[0]):String(t),I=await fetch('prakt/index.json').then(r=>r.json());
for(const n of I){const d=await UPRAKT.data(n),mk=k=>{const e=document.createElement('div');e.innerHTML=UPRAKT.sheet(n,d,k,{start:5}).list;return [...e.querySelectorAll('li')]},a=mk(false),k=mk(true);
 if(a.length!==k.length||a.length!==(d.find||[]).length+d.tasks.length)out.push(n+' count');if(a.some(x=>x.querySelector('.prk')))out.push(n+' has answers');if(k.some(x=>!x.querySelector('.prk')))out.push(n+' key gap');
 (d.find||[]).forEach((f,i)=>{const q=d.pts.find(x=>x.id===f.p),no=String(q.no||q.id);if(!k[i].querySelector('.prk').textContent.includes(' '+no+','))out.push(n+' key number '+no);
  a.forEach((x,j)=>{const m=[...x.textContent.matchAll(/\(([^()]*)\)/g)].find(m=>m[1].split(/[\s,–]+/).includes(no));if(m)out.push(`${n} blank ${j+1} shows ${no}: ${x.textContent.slice(0,120)}`)})});
 d.tasks.forEach((q,j)=>{const x=a[(d.find||[]).length+j],o=[...x.querySelectorAll('div')].map(y=>y.textContent);if(new Set(o).size!==o.length)out.push(`${n} ${q.id} equal lines: ${o}`);o.forEach((t,i)=>{if(!t.includes('(')&&o.some((y,k)=>k!==i&&y.replace(/\s*\(.*?\)/g,'')===t))out.push(`${n} ${q.id} alike: ${o}`)});if(q.k==='order'&&q.mix.every((v,i)=>v===i))out.push(n+' '+q.id+' already in order')})}
return {out,n:I.length}});N+=r.n;bad.push(...r.out.map(x=>lang+' '+x));await p.close()}
console.log(bad.length?'FAIL':'ok',N,'\n'+bad.join('\n'));await b.close()})();
