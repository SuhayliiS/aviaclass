# Ортогональные проекции 3D-модели линиями (Freestyle, Cycles CPU): python3 proj.py model.glb outdir
import bpy,sys,math,mathutils
src,out=sys.argv[-2],sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
ROT=float(sys.argv[-4]) if len(sys.argv)>4 and sys.argv[-4].lstrip('-').replace('.','').isdigit() else 0.0
if ROT:
    import mathutils as _m
    for o in bpy.data.objects:
        if o.parent is None: o.matrix_world=_m.Matrix.Rotation(math.radians(ROT),4,'Z')@o.matrix_world
    bpy.context.view_layer.update()
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=4; sc.cycles.use_denoising=False
sc.render.resolution_x=sc.render.resolution_y=1400; sc.render.film_transparent=False
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
sc.view_settings.view_transform='Standard'
m=bpy.data.materials.new('white'); m.use_nodes=True; nt=m.node_tree; [nt.nodes.remove(n) for n in list(nt.nodes)]
e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,1,1,1); o_=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0],o_.inputs[0])
mn=mathutils.Vector((1e9,)*3); mx=-mn
for o in bpy.data.objects:
    if o.type!='MESH': continue
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index=0
    for c in o.bound_box:
        p=o.matrix_world@mathutils.Vector(c); mn=mathutils.Vector(map(min,mn,p)); mx=mathutils.Vector(map(max,mx,p))
C=(mn+mx)/2; D=mx-mn; S=max(D)*1.04
sc.render.use_freestyle=True; sc.render.line_thickness_mode='ABSOLUTE'; sc.render.line_thickness=1.6
vl=sc.view_layers[0]; fs=vl.freestyle_settings; ls=fs.linesets[0] if fs.linesets else fs.linesets.new('L')
ls.select_by_visibility=True; ls.visibility='VISIBLE'; ls.select_silhouette=True; ls.select_border=True; ls.select_crease=True; fs.crease_angle=math.radians(140)
ls.linestyle=ls.linestyle or bpy.data.linestyles.new('LS'); ls.linestyle.color=(0.1,0.1,0.1); ls.linestyle.thickness=1.6
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=S; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
views={'px':((1,0,0),),'nx':((-1,0,0),),'py':((0,1,0),),'ny':((0,-1,0),),'pz':((0,0,1),),'nz':((0,0,-1),)}
for k in sys.argv[-3].split(','):
    d=mathutils.Vector(views[k][0]); co.location=C+d*S*2
    up=mathutils.Vector((0,0,1)) if abs(d.z)<0.9 else mathutils.Vector((0,1,0))
    co.rotation_euler=(-d).to_track_quat('-Z','Y' if abs(d.z)>=0.9 else 'Y').to_euler() if False else (-d).to_track_quat('-Z','Y').to_euler()
    cam.clip_end=S*5
    sc.render.filepath=f'{out}/{k}.png'; bpy.ops.render.render(write_still=True)
print('DIMS',tuple(round(x,2) for x in D))
