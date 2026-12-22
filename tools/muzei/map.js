// Контуры суши и границ для карты музеев: npm i topojson-client world-atlas@2, затем node tools/muzei/map.js <countries-50m.json>
const t=require('topojson-client'),fs=require('fs');
const w=JSON.parse(fs.readFileSync(process.argv[2]));
const M=(lon,lat)=>{lat=Math.max(-60,Math.min(78,lat));return [(lon+180)/360*1000,500-1000/(2*Math.PI)*Math.log(Math.tan(Math.PI/4+lat*Math.PI/360))]};
const Q=2.5; // шаг 0.4 ед.
// кольцо, пересекающее 180-й меридиан, разворачивается в непрерывное и рисуется дважды со сдвигом на 360°
const unwrap=c=>{let o=0,p=null;const r=c.map(([a,b])=>{if(p!==null&&a-p>180)o-=360;if(p!==null&&a-p<-180)o+=360;p=a;return [a+o,b]});return r};
const one=(c,close,min)=>{let p=null,out=[],xs=[],ys=[];for(const [a,b] of c){const [x,y]=M(a,b);const X=Math.round(x*Q),Y=Math.round(y*Q);if(p&&p[0]===X&&p[1]===Y)continue;out.push(p?`l${X-p[0]} ${Y-p[1]}`:`M${X} ${Y}`);xs.push(X);ys.push(Y);p=[X,Y]}
 if(xs.length<(close?4:2))return '';if(close&&(Math.max(...xs)-Math.min(...xs))*(Math.max(...ys)-Math.min(...ys))<min)return '';return out.join('').replace(/ -/g,'-')+(close?'z':'')};
const ln=(c,close,min)=>{const r=unwrap(c),L=r.map(p=>p[0]),s=one(r,close,min);return s+(Math.max(...L)>180.01?one(r.map(([a,b])=>[a-360,b]),close,min):'')+(Math.min(...L)<-180.01?one(r.map(([a,b])=>[a+360,b]),close,min):'')};
w.objects.countries.geometries=w.objects.countries.geometries.filter(g=>g.properties.name!=='Antarctica');
const land=t.merge(w,w.objects.countries.geometries);
const l=land.coordinates.map(p=>p.map(r=>ln(r,1,6)).join('')).join('');
const b=t.mesh(w,w.objects.countries,(a,b)=>a!==b).coordinates.map(r=>ln(r,0)).join('');
fs.writeFileSync('muzei-map.json',JSON.stringify({q:Q,land:l,b}));console.log(l.length,b.length)
