const p=require('puppeteer-core');const fs=require('fs');(async()=>{const b=await p.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});const g=await b.newPage();await g.setViewport({width:1200,height:849,deviceScaleFactor:1});
const only=process.argv[2];await g.goto('http://localhost:8767/vendor/golos.css');
for(const f of fs.readdirSync('/home/user/aviaclass/atlas/svg')){if(!f.endsWith('.svg')||(only&&!f.includes(only)))continue;const svg=fs.readFileSync('/home/user/aviaclass/atlas/svg/'+f,'utf8');
await g.goto('http://localhost:8767/404.html');await g.evaluate(s=>{document.open();document.write('<html><head><link rel="stylesheet" href="/vendor/golos.css"><style>body{margin:0}svg{width:1200px;height:auto;display:block}</style></head><body>'+s+'</body></html>');document.close()},svg);
await new Promise(r=>setTimeout(r,600));await g.evaluate(()=>document.fonts.ready);
await g.screenshot({path:'/tmp/atl/'+f.replace('.svg','.png')})}
await b.close()})();
