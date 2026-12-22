// Картинки к вопросам без подписей: node tools/mkqimg.js (нужен playwright).
// Из схем img/dia и img/sch, на которые ссылается tests3.js, убираются надписи и условные обозначения,
// чтобы рисунок не подсказывал ответ. Полный рисунок с подписями показывается после ответа (поле f).
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const R=path.join(__dirname,'..'),src=fs.readFileSync(path.join(R,'tests3.js'),'utf8');
const L=[...new Set([...src.matchAll(/"f": ?"img\/((?:dia|sch)\/[\w-]+)\.svg"/g)].map(m=>m[1]))];
(async()=>{const b=await chromium.launch(),p=await b.newPage();
for(const n of L){const d=n.startsWith('dia/');
  await p.setContent('<body style="margin:0">'+fs.readFileSync(path.join(R,'img',n+'.svg'),'utf8').replace(/^<\?xml[^>]*>/,''));
  const s=await p.evaluate(d=>{const v=document.querySelector('svg'),H=v.viewBox.baseVal.height;let yb=1e9;const wd=t=>/[А-Яа-яЁё]{2}/.test(t.textContent);
    v.querySelectorAll('title,desc,metadata').forEach(x=>x.remove());v.removeAttribute('aria-labelledby');v.removeAttribute('role');
    v.querySelectorAll('text.lg').forEach(t=>{const g=t.previousElementSibling;if(g&&g.matches('g.bd'))g.remove()});
    v.querySelectorAll('text').forEach(t=>{if(/^Обозначения/.test(t.textContent)&&+t.getAttribute('y')>H*.5)yb=+t.getAttribute('y')-16;if(wd(t))t.remove()});
    if(d){v.setAttribute('width',v.viewBox.baseVal.width);const o=v.getBBox(),q=v.viewBox.baseVal;
      const x=Math.max(q.x,o.x-12),y=Math.max(q.y,o.y-12);v.setAttribute('viewBox',[x,y,Math.min(q.x+q.width,o.x+o.width+12)-x,Math.min(yb,q.y+q.height,o.y+o.height+12)-y].map(Math.round).join(' '));
      const w=v.getAttribute('viewBox').split(' ');v.setAttribute('width',w[2]);v.setAttribute('height',w[3])}
    return new XMLSerializer().serializeToString(v)},d);
  fs.writeFileSync(path.join(R,'img/q',n.split('/')[1]+'.svg'),s)}
await b.close();console.log(L.length)})();
// img/q/operenie-en.svg: копия img/q/operenie.svg с индексами δe и δr для английской версии.
