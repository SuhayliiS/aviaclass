// Печатные векторные PDF блока листов. Запуск: node tools/atlas/atlpdf.js 13-19 13 14 15 16 17 18 19 19-O
// Без ответов:   node tools/atlas/atlpdf.js 13-19_bez-otvetov 13 14 15 16 17 18 19
// Ключ:          node tools/atlas/atlpdf.js otvety 12-O 19-O 26-O 33-O 40-O
// Нужен локальный сервер в корне сайта: python3 -m http.server 8767
const p=require('puppeteer-core');const fs=require('fs');const path=require('path');
const ROOT=path.resolve(__dirname,'../..');
const [block,...ids]=process.argv.slice(2);
const title=block==='otvety'?'Атлас, ответы к практикумам':'Атлас, листы '+block.replace('_bez-otvetov',' без ответов').replace(/(\d)-(\d)/,'$1–$2');
(async()=>{const b=await p.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome',args:['--no-sandbox']});const g=await b.newPage();
const files=ids.map(n=>fs.readFileSync(`${ROOT}/atlas/svg/Aviaclass-${n}.svg`,'utf8'));
for(const [fmt,w,h] of [['A3','420mm','297mm'],['A4','297mm','210mm']]){
await g.goto('http://localhost:8767/404.html');
await g.evaluate((files,w,h,block)=>{document.open();document.write(`<html><head><link rel="stylesheet" href="/vendor/golos.css"><style>@page{size:${w} ${h};margin:0}html,body{margin:0;padding:0}.pg{width:${w};height:${h};page-break-after:always;overflow:hidden}.pg:last-child{page-break-after:auto}.pg svg{width:${w};height:${h};display:block}</style></head><body>${files.map(f=>'<div class="pg">'+f+'</div>').join('')}</body></html>`);document.close()},files,w,h,block);
await new Promise(r=>setTimeout(r,800));await g.evaluate(()=>document.fonts.ready);
await g.evaluate(t=>{document.title=t},title);
await g.pdf({path:`${ROOT}/atlas/Aviaclass_${block}_${fmt}.pdf`,width:w,height:h,printBackground:true,preferCSSPageSize:true});}
await b.close()})();
