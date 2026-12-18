# glTF JSON со встроенными data: буферами/картинками -> один бинарный .glb
import sys,glob,os,json,base64,struct
def dec(u): return base64.b64decode(u.split(',',1)[1])
def conv(f):
    g=json.load(open(f,encoding='utf8'))
    bin=bytearray();base=[]
    def add(b):
        while len(bin)%4: bin.append(0)
        o=len(bin);bin.extend(b);return o
    for b in g.get('buffers',[]):
        base.append(add(dec(b['uri'])))
    for v in g.get('bufferViews',[]):
        v['byteOffset']=v.get('byteOffset',0)+base[v['buffer']];v['buffer']=0
    for im in g.get('images',[]):
        u=im.get('uri')
        if u and u.startswith('data:'):
            mt=u[5:u.index(';')];d=dec(u);o=add(d)
            g.setdefault('bufferViews',[]).append({'buffer':0,'byteOffset':o,'byteLength':len(d)})
            im.pop('uri');im['bufferView']=len(g['bufferViews'])-1;im['mimeType']=mt
        elif u: raise Exception('external image '+u[:60])
    while len(bin)%4: bin.append(0)
    g['buffers']=[{'byteLength':len(bin)}]
    js=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
    js+=b' '*((4-len(js)%4)%4)
    out=struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(bin))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(bin),0x004E4942)+bin
    o=f[:-5]+'.glb';open(o,'wb').write(out);return os.path.getsize(f),len(out)
root=sys.argv[1];t0=t1=0
for f in sorted(glob.glob(root+'/models/**/*.json',recursive=True)):
    try:
        a,b=conv(f);t0+=a;t1+=b
    except Exception as e: print('FAIL',f,e)
print('TOTAL MB',round(t0/1e6,1),'->',round(t1/1e6,1))
