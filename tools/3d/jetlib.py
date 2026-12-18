# Параметрический построитель реактивного самолёта в Blender (bpy). Оси Blender: X — к носу, Y — по размаху (влево +), Z — вверх.
# Размеры в метрах, s — расстояние от носа назад. glTF-экспорт переводит в Y-вверх.
import bpy, bmesh, math
import numpy as np

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

MATS={}
def mat(name,col,metal=0.0,rough=0.5,alpha=1.0):
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    if alpha<1:
        b.inputs['Alpha'].default_value=alpha
        try: m.surface_render_method='BLENDED'
        except Exception: m.blend_method='BLEND'
    MATS[name]=m; return m

def obj_from(name,verts,faces,material,smooth=True,parent=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in verts],[],faces); me.update()
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    o.data.materials.append(material)
    if parent: o.parent=parent
    return o

def spline(pts,n):
    """Сглаживание табличной функции: pts=[(s,v...)] -> n точек (монотонная кубическая интерполяция по каждому столбцу)."""
    P=np.array(pts,float); s=P[:,0]; S=np.linspace(s[0],s[-1],n); out=[S]
    for k in range(1,P.shape[1]):
        y=P[:,k]; d=np.diff(y)/np.diff(s); m=np.zeros_like(y)
        m[1:-1]=np.where(d[:-1]*d[1:]>0,2/(1/np.where(d[:-1]==0,1e-9,d[:-1])+1/np.where(d[1:]==0,1e-9,d[1:])),0)
        m[0]=d[0]; m[-1]=d[-1]
        i=np.clip(np.searchsorted(s,S)-1,0,len(s)-2); h=s[i+1]-s[i]; t=(S-s[i])/h
        h00=2*t**3-3*t**2+1; h10=t**3-2*t**2+t; h01=-2*t**3+3*t**2; h11=t**3-t**2
        out.append(h00*y[i]+h10*h*m[i]+h01*y[i+1]+h11*h*m[i+1])
    return np.stack(out,1)

def loft(name,table,material,n=90,seg=40,pexp=2.0,cap_front=True,cap_back=True,y0=0.0,clip_bottom=None):
    """table: [(s, ширина, высота, z_центра)] -> гладкое тело. Сечение — суперэллипс."""
    T=spline(table,n); V=[];F=[]
    for s,w,h,zc in T:
        for j in range(seg):
            a=2*math.pi*j/seg; c,si=math.cos(a),math.sin(a)
            y=w/2*math.copysign(abs(c)**(2/pexp),c); z=zc+h/2*math.copysign(abs(si)**(2/pexp),si)
            V.append((-s,y0+y,z))
    for i in range(n-1):
        for j in range(seg):
            a=i*seg+j; b=i*seg+(j+1)%seg; F.append((a,b,b+seg,a+seg))
    if cap_front:
        V.append((-T[0,0]+0.0,y0,T[0,3])); c=len(V)-1; F+= [(c,(j+1)%seg,j) for j in range(seg)]
    if cap_back:
        V.append((-T[-1,0],y0,T[-1,3])); c=len(V)-1; o=(n-1)*seg; F+= [(c,o+j,o+(j+1)%seg) for j in range(seg)]
    return obj_from(name,V,F,material)

def naca(t,m=40):
    """Симметричный профиль NACA 00xx: контур от задней кромки по верху к носку и по низу назад (ЗК не замкнута)."""
    b=0.5*(1-np.cos(np.linspace(0,math.pi,m)))  # 0..1
    yt=5*t*(0.2969*np.sqrt(b)-0.1260*b-0.3516*b**2+0.2843*b**3-0.1036*b**4)
    up=[(x,y) for x,y in zip(b[::-1],yt[::-1])]; lo=[(x,-y) for x,y in zip(b[1:],yt[1:])]
    return up+lo

def lifting(name,stations,material,t=0.08,vertical=False,mirror=True,tip_cap=True):
    """stations: [(s_ПК, хорда, y, z)] от корня к концу. vertical=True — киль (толщина по Y)."""
    prof=naca(t); k=len(prof); V=[];F=[]
    def build(sign):
        base=len(V)
        for (sl,c,y,z) in stations:
            for (x,h) in prof:
                if vertical: V.append((-(sl+x*c),y+h*c,z))
                else: V.append((-(sl+x*c),sign*y,z+h*c))
        for i in range(len(stations)-1):
            for j in range(k-1):
                a=base+i*k+j; b=a+1; q=(a,b,b+k,a+k) if sign>0 else (a,a+k,b+k,b)
                F.append(q)
        if tip_cap:
            o=base+(len(stations)-1)*k; half=k//2
            for j in range(half):
                a,b=o+j,o+k-1-j
                if b-1>a+1: F.append(((a,a+1,b-1,b) if sign>0 else (b,b-1,a+1,a)))
            o=base
            for j in range(half):
                a,b=o+j,o+k-1-j
                if b-1>a+1: F.append(((b,b-1,a+1,a) if sign>0 else (a,a+1,b-1,b)))
    build(1)
    if mirror and not vertical: build(-1)
    return obj_from(name,V,F,material)

def revolve(name,profile,y,z,material,seg=36,s0=0.0,cap_front=False,cap_back=True,inner=None):
    """Тело вращения вдоль X: profile=[(s, r)] (s от носа самолёта). inner — радиус канала на входе (кольцо воздухозаборника)."""
    T=spline(profile,60); V=[];F=[]
    for s,r in T:
        for j in range(seg):
            a=2*math.pi*j/seg; V.append((-s,y+r*math.cos(a),z+r*math.sin(a)))
    n=len(T)
    for i in range(n-1):
        for j in range(seg):
            a=i*seg+j; b=i*seg+(j+1)%seg; F.append((a,a+seg,b+seg,b))
    if inner is not None:  # губа и тёмный канал
        s0,ri,depth=T[0,0],inner,0.6
        base=len(V)
        for d in (0.0,depth):
            for j in range(seg):
                a=2*math.pi*j/seg; V.append((-(s0+d),y+ri*math.cos(a),z+ri*math.sin(a)))
        for j in range(seg):
            a=j;b=(j+1)%seg; F.append((base+j,base+b,b,a))  # губа
            F.append((base+seg+j,base+seg+b,base+b,base+j))
        V.append((-(s0+depth),y,z)); c=len(V)-1; F+=[(c,base+seg+(j+1)%seg,base+seg+j) for j in range(seg)]
    elif cap_front:
        V.append((-T[0,0],y,z)); c=len(V)-1; F+=[(c,(j+1)%seg,j) for j in range(seg)]
    if cap_back:
        V.append((-T[-1,0]+0.25,y,z)); c=len(V)-1; o=(n-1)*seg; F+=[(c,o+j,o+(j+1)%seg) for j in range(seg)]
    return obj_from(name,V,F,material)

def cyl(name,p1,p2,r,material,seg=16):
    p1=np.array(p1,float);p2=np.array(p2,float);d=p2-p1;L=np.linalg.norm(d);d/=L
    a=np.array([0,0,1.0]) if abs(d[2])<0.9 else np.array([1.0,0,0]); u=np.cross(d,a);u/=np.linalg.norm(u);v=np.cross(d,u)
    V=[];F=[]
    for p in (p1,p2):
        for j in range(seg):
            t=2*math.pi*j/seg; V.append(tuple(p+r*(math.cos(t)*u+math.sin(t)*v)))
    for j in range(seg):
        b=(j+1)%seg; F.append((j,b,seg+b,seg+j))
    F.append(tuple(range(seg))[::-1]); F.append(tuple(range(seg,2*seg)))
    return obj_from(name,V,F,material)

def wheel(name,c,r,w,tyre,hub,seg=28):
    """Колесо с осью по Y: шина (тор-подобная) + диск."""
    x,y,z=c; V=[];F=[]; ring=10
    for i in range(seg):
        a=2*math.pi*i/seg
        for j in range(ring):
            b=2*math.pi*j/ring; rr=r-w*0.5+w*0.5*math.cos(b)
            V.append((x+rr*math.cos(a),y+w*0.5*math.sin(b),z+rr*math.sin(a)))
    for i in range(seg):
        for j in range(ring):
            a=i*ring+j; b=i*ring+(j+1)%ring; c2=((i+1)%seg)*ring+j; d=((i+1)%seg)*ring+(j+1)%ring
            F.append((a,c2,d,b))
    t=obj_from(name,V,F,tyre)
    h=cyl(name+' диск',(x,y-w*0.42,z),(x,y+w*0.42,z),r-w*0.45,hub,seg=20)
    return [t,h]

def join(objs,name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join(); objs[0].name=name; return objs[0]

def center_and_export(path,ground=None):
    objs=[o for o in bpy.data.objects if o.type=='MESH']
    import mathutils
    mn=np.array([1e9]*3);mx=-mn
    for o in objs:
        for v in o.data.vertices:
            p=np.array(o.matrix_world@v.co); mn=np.minimum(mn,p); mx=np.maximum(mx,p)
    c=(mn+mx)/2
    for o in objs:
        if o.parent is None:
            o.location.x-=c[0]; o.location.y-=c[1]; o.location.z-=c[2]
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',export_apply=True,export_yup=True)
    return c,mn,mx
