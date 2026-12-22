// Генерирует короткие адреса для QR: a/<слаг>/, a/<слаг>/3d/, a/<слаг>/draw/, a/<слаг>/foto/, p/<номер плаката>/
const fs=require('fs'),path=require('path');
const root=process.argv[2];global.window=global;require(path.join(root,'data.js'));if(fs.existsSync(path.join(root,'aircraft2.js')))require(path.join(root,'aircraft2.js'));
const S=global.SITE;const out=[];
function page(rel,hash,title){
  const depth=rel.split('/').filter(Boolean).length;const up='../'.repeat(depth);
  const dir=path.join(root,rel);fs.mkdirSync(dir,{recursive:true});
  fs.writeFileSync(path.join(dir,'index.html'),`<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>${title}</title><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url=${up}#${hash}"><link rel="canonical" href="${up}#${hash}"><script>try{sessionStorage.setItem('qr','1')}catch(e){}location.replace('${up}#${hash}')</script></head><body><a href="${up}#${hash}">${title}</a></body></html>`);
  out.push([rel,hash,title]);}
for(const a of S.aircraft){page(`a/${a.slug}/`,a.slug,a.name);page(`a/${a.slug}/3d/`,a.slug+'-3d',a.name+' — 3D-модель');page(`a/${a.slug}/draw/`,a.slug+'-chertezhi',a.name+' — чертежи');page(`a/${a.slug}/foto/`,a.slug+'-foto',a.name+' — фото');}
for(const p of S.posters){page(`p/${p[0]}/`,'uzly-'+p[0],'Плакат '+p[0]+' — '+p[1]);}
fs.writeFileSync(path.join(root,'qr-links.json'),JSON.stringify(out.map(([r,h,t])=>({path:r,route:'#'+h,title:t})),null,1));
console.log(out.length);
