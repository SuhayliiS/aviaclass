const p=require('puppeteer-core');const fs=require('fs');(async()=>{const b=await p.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});const g=await b.newPage();
const files=['07','08','09','10','11','12','12-O'].map(n=>fs.readFileSync(`/home/user/aviaclass/atlas/svg/Aviaclass-${n}.svg`,'utf8'));
for(const [fmt,w,h] of [['A3','420mm','297mm'],['A4','297mm','210mm']]){
await g.goto('http://localhost:8767/404.html');
await g.evaluate((files,w,h)=>{document.open();document.write(`<html><head><title>Атлас, листы 07–12</title><link rel="stylesheet" href="/vendor/golos.css"><style>@page{size:${w} ${h};margin:0}html,body{margin:0;padding:0}.pg{width:${w};height:${h};page-break-after:always;overflow:hidden}.pg:last-child{page-break-after:auto}.pg svg{width:${w};height:${h};display:block}</style></head><body>${files.map(f=>'<div class="pg">'+f+'</div>').join('')}</body></html>`);document.close()},files,w,h);
await new Promise(r=>setTimeout(r,800));await g.evaluate(()=>document.fonts.ready);
await g.pdf({path:`/home/user/aviaclass/atlas/Aviaclass_07-12_${fmt}.pdf`,width:w,height:h,printBackground:true,preferCSSPageSize:true});}
await b.close()})();
