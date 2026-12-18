# Сборка общего вида: сверху (слева, нос вверх), сбоку (справа вверху, нос влево), спереди (справа внизу) -> SVG c PNG внутри
import sys,base64,io
from PIL import Image,ImageOps
d,side,front,top,out,title=sys.argv[1:7]
flip_side=len(sys.argv)>7 and sys.argv[7]=='flip'
def crop(k):
    im=Image.open(f'{d}/{k}.png').convert('L').point(lambda v:255 if v>215 else v); bb=ImageOps.invert(im).point(lambda v:255 if v>25 else 0).getbbox(); return im.crop(bb)
T,S,F=crop(top),crop(side),crop(front)
if flip_side: S=ImageOps.mirror(S)
if len(sys.argv)>8 and sys.argv[8]=='rot': T=T.rotate(-90,expand=True,fillcolor=255)
W,H=2400,1100; pad=60
# единый масштаб: верхний вид в левой половине, боковой и фронтальный в правой
k=min((W*0.42)/T.width,(H-2*pad)/T.height,(W*0.5)/S.width,(H*0.42)/S.height,(W*0.5)/F.width,(H*0.42)/F.height)
def emb(im):
    im=im.resize((max(1,int(im.width*k)),max(1,int(im.height*k))),Image.LANCZOS)
    a=ImageOps.invert(im.convert('L')); z=Image.new('L',im.size,20); la=Image.merge('LA',(z,a)); b=io.BytesIO(); la.save(b,'PNG',optimize=True); return im.size,base64.b64encode(b.getvalue()).decode()
(tw,th),tb=emb(T);(sw,sh),sb=emb(S);(fw,fh),fb=emb(F)
tx,ty=int(W*0.25-tw/2),int((H-th)/2)
sx,sy=int(W*0.73-sw/2),int(H*0.27-sh/2)
fx,fy=int(W*0.73-fw/2),int(H*0.75-fh/2)
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><title>{title}</title>
<image x="{tx}" y="{ty}" width="{tw}" height="{th}" xlink:href="data:image/png;base64,{tb}"/>
<image x="{sx}" y="{sy}" width="{sw}" height="{sh}" xlink:href="data:image/png;base64,{sb}"/>
<image x="{fx}" y="{fy}" width="{fw}" height="{fh}" xlink:href="data:image/png;base64,{fb}"/></svg>'''
open(out,'w').write(svg); print(out,len(svg)//1024,'KB')
