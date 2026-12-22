# Цветной вид сбоку (нос влево) на прозрачном фоне: python3 side.py model.glb out.png
import bpy,sys,math,mathutils
src,out=sys.argv[-2],sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=24
try: sc.cycles.use_denoising=True
except: pass
sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'
mn=mathutils.Vector((1e9,)*3); mx=-mn
for o in bpy.data.objects:
    if o.type!='MESH': continue
    for c in o.bound_box:
        p=o.matrix_world@mathutils.Vector(c); mn=mathutils.Vector(map(min,mn,p)); mx=mathutils.Vector(map(max,mx,p))
C=(mn+mx)/2; D=mx-mn
print('D',D)
# glTF: X вперёд? определяем длинную ось в плоскости XY
L=D.x; H=D.z
W=1900; sc.render.resolution_x=W; sc.render.resolution_y=int(W*(H*1.12)/(L*1.04))+2
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.85,0.87,0.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.55
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=L*1.04; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
side=sys.argv[-3] if len(sys.argv)>3 else 'ny'
d={'ny':(0,-1,0),'py':(0,1,0),'nx':(-1,0,0),'px':(1,0,0)}[side]
d=mathutils.Vector(d); co.location=C+d*L*2; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); cam.clip_end=L*5
SUNZ=float(__import__('os').environ.get('SUNZ','150'))
sun=bpy.data.lights.new('s','SUN'); sun.energy=4.5; so=bpy.data.objects.new('s',sun); sc.collection.objects.link(so)
so.rotation_euler=mathutils.Euler((math.radians(55),0,math.radians(SUNZ)))
sc.render.filepath=out; bpy.ops.render.render(write_still=True)
