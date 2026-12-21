// Пересборка AR-меток targets.mind из targets/NN.jpg в порядке ar/posters.js.
// Запуск из корня репозитория:  python3 -m http.server 8790 &   node ar/tools/compile.js
// Нужен playwright (require('playwright')). Около минуты на 10 плакатов.
const fs=require('fs'),path=require('path'),vm=require('vm');
const {chromium}=require('playwright');
const ctx={window:{}};vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../posters.js'),'utf8'),ctx);
const ids=ctx.window.AR_POSTERS.map(p=>p.poster);
const out=path.join(__dirname,'../targets.mind');
(async()=>{
 const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
 const pg=await b.newPage();pg.on('pageerror',e=>console.log('E:',e.message));
 await pg.addInitScript(ids=>{window.IDS=ids},ids);
 await pg.goto('http://localhost:8790/ar/tools/_compile.html');
 for(let i=0;i<900;i++){const o=await pg.evaluate(()=>[!!window.OUT,window.PROG]);if(o[0])break;if(i%10==0)console.log('прогресс',Math.round(o[1]||0));await new Promise(r=>setTimeout(r,1000));}
 const s=await pg.evaluate(()=>window.OUT);fs.writeFileSync(out,Buffer.from(s,'base64'));console.log('готово',ids.join(','),fs.statSync(out).size,'байт');await b.close();
})();
