# Вид 3/4 спереди-слева на белом фоне 1280x720: python3 q34.py model.glb out.png
import bpy,sys,math,mathutils
src,out=sys.argv[-2],sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=24
sc.cycles.use_denoising=True
sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'
mn=mathutils.Vector((1e9,)*3); mx=-mn
for o in bpy.data.objects:
    if o.type!='MESH': continue
    for c in o.bound_box:
        p=o.matrix_world@mathutils.Vector(c); mn=mathutils.Vector(map(min,mn,p)); mx=mathutils.Vector(map(max,mx,p))
C=(mn+mx)/2; D=mx-mn; R=D.length
sc.render.resolution_x=1280; sc.render.resolution_y=720
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.9,0.92,0.95,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.55
cam=bpy.data.cameras.new('c'); cam.lens=70; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
az=math.radians(-35); el=math.radians(12)  # нос +X, левый борт +Y
d=mathutils.Vector((math.cos(el)*math.cos(az),-math.cos(el)*math.sin(az),math.sin(el)))
co.location=C+d*R*1.55; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); cam.clip_end=R*10
sun=bpy.data.lights.new('s','SUN'); sun.energy=4.5; so=bpy.data.objects.new('s',sun); sc.collection.objects.link(so)
so.rotation_euler=mathutils.Euler((math.radians(55),0,math.radians(210)))
sc.render.filepath=out; bpy.ops.render.render(write_still=True)
