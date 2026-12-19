# Собирает интерактивную схему плаката 26 из перерисовки 26-1 (img/sch-pack.json → 26-1.svg).
# Точки номеров = внешние концы выносок, где на оригинале стояли подписи (координаты совпадают с фото плаката).
import re,json,sys,os
src=open(os.path.join(os.path.dirname(__file__),'26-1-source.svg'),encoding='utf-8').read()
P={
1:['<path d="M515,365 L780,190 L795,205 L770,225 L540,385 Z"/>','<circle cx="793" cy="190" r="10" class="w"/>'],
2:['<path d="M700,265 L930,450 M870,385 L915,375 L945,420 L905,450 Z M880,480 L960,460 M900,525 L960,495"/>'],
3:['<rect x="970" y="105" width="105" height="60" class="w"/>','<rect x="1060" y="110" width="15" height="50" class="w"/>','<path class="w" d="M995,165 L1050,165 L1085,205 L1085,230 L965,230 L965,205 Z"/>','<circle cx="1020" cy="190" r="10" class="w"/>','<rect x="978" y="230" width="100" height="40" class="w"/>','<rect x="988" y="270" width="88" height="262" class="w"/>','<path class="t" d="M1005,280 L1005,525 M1060,280 L1060,525"/>','<rect x="985" y="532" width="108" height="58" class="w"/>','<path class="t" d="M985,548 h108 M985,575 h108"/>','<rect x="992" y="590" width="94" height="50" class="w"/>','<rect x="1017" y="640" width="70" height="380" class="w"/>','<line class="m" x1="1078" y1="650" x2="1078" y2="1010"/>'],
4:['<line x1="530" y1="885" x2="1300" y2="885"/>','<path class="w" d="M1300,895 L1390,895 L1390,1000 L1340,1030 L1305,1010 Z"/>','<ellipse cx="1345" cy="930" rx="45" ry="42" class="w"/>','<ellipse cx="1345" cy="930" rx="28" ry="26" class="t"/>'],
5:['<path class="w" d="M590,1105 L1000,1095 L1290,935 L1345,1035 L1110,1212 L630,1222 Z"/>','<path class="t" d="M640,1125 L1000,1120 M650,1195 L1095,1190 L1320,1040"/>','<g class="w"><rect x="830" y="1092" width="22" height="125"/><rect x="858" y="1092" width="22" height="125"/></g>','<g class="w"><path d="M1165,1030 L1190,1015 L1260,1110 L1235,1125 Z"/><path d="M1195,1012 L1218,998 L1288,1092 L1265,1107 Z"/></g>','<circle cx="590" cy="1160" r="55" class="w"/>','<circle cx="590" cy="1160" r="38" class="t"/>','<path class="w" d="M995,1090 L1040,1015 L1095,1015 L1140,1055 Z"/>','<circle cx="1067" cy="1042" r="24" class="w"/>','<circle cx="1067" cy="1042" r="10" class="w"/>'],
6:['<path class="w" d="M520,1310 L690,1290 L695,1310 L525,1330 Z"/>','<path class="w" d="M690,1290 L780,1240 L790,1260 L700,1310 Z"/>','<path class="w" d="M770,1245 L900,1215 L975,1195 L960,1260 L925,1265 L790,1270 Z"/>','<circle cx="690" cy="1300" r="13" class="w"/>','<circle cx="782" cy="1250" r="13" class="w"/>','<circle cx="930" cy="1250" r="14" class="w"/>','<circle cx="510" cy="1325" r="13" class="w"/>'],
7:['<rect x="650" y="1340" width="25" height="35" class="w"/>'],
8:['<rect x="548" y="1215" width="88" height="45" class="w"/>','<path class="w" d="M500,1280 L520,1265 L655,1265 L665,1365 L640,1370 L600,1450 L555,1640 L490,1620 L535,1440 L505,1360 Z"/>','<path class="w" d="M510,1440 L605,1470 L600,1500 L505,1470 Z"/>','<path class="t" d="M560,1500 L520,1630 M590,1510 L545,1640"/>'],
}
# выноски: (номер, путь выноски, точка номера)
L={1:('M525,185 L660,290',(497,168)),2:('M405,432 L880,405',(377,434)),3:('M620,765 L1035,815',(592,760)),4:('M530,885 L870,885',(502,885)),
   5:('M325,995 L680,1110',(297,986)),6:('M760,1310 L770,1310 L800,1395',(806,1426)),7:('M745,1590 L685,1370',(752,1618)),8:('M745,1775 L560,1550',(768,1795))}
s=src
s=re.sub(r'<g class="s">.*?</g>','',s,flags=re.S)        # подписи убираем: их заменяют номера
s=re.sub(r'<g class="ld">.*?</g>','',s,flags=re.S)       # выноски рисуем заново, с номерами
s=s.replace('<rect x="-5000" y="-5000" width="20000" height="20000" fill="#fff"/>','<rect width="1487" height="1990" fill="#fff"/>')
for n,els in P.items():
  for e in els:
    assert e in s,(n,e[:50])
    tag=e.split(' ')[0]
    s=s.replace(e,e.replace(tag,tag+' data-part="%d"'%n,1),1)
lead=''.join('<path class="ld" data-lead="%d" d="%s"/>'%(n,d) for n,(d,_) in L.items())
marks=''.join('<g class="mk" data-mk="%d" tabindex="0" role="button" aria-label="Деталь %d"><circle class="hit" cx="%d" cy="%d" r="70"/><circle cx="%d" cy="%d" r="42"/><text x="%d" y="%d">%d</text></g>'%(n,n,x,y,x,y,x,y+18,n) for n,(_,(x,y)) in L.items())
s=s.replace('</svg>','<g class="leads">'+lead+'</g><g class="marks">'+marks+'</g></svg>')
s=re.sub(r'<svg [^>]*>','<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1487 1990" class="uz26svg" role="img" aria-labelledby="uz26t"><title id="uz26t">Основная опора шасси МиГ-23: схема с номерами деталей</title>',s,1)
s=s.replace('<title>Основная опора шасси (26)</title>','')
s=re.sub(r'\s+xmlns:c2pa="[^"]*"','',s)
open(sys.argv[1],'w',encoding='utf-8').write(s)
print(len(s))
