# Запуск: python3 tools/3d/detailed_site.py <модель с деталировкой.blend> <out-raw.glb>; затем npx @gltf-transform/cli draco out-raw.glb models/revers/<slug>-blender.glb
# Облегчённая версия детальной модели для сайта (revers.js): без заклёпок и анимации,
# «13 • Обшивка разреза» = панели обшивки без признака cut, extras.explode сохраняются.
import bpy, sys, numpy as np
blend, out, dec = sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene; sc.frame_set(sc.frame_start)
for o in bpy.data.objects:
    if o.animation_data: 
        loc = o.location.copy(); o.animation_data_clear(); o.location = loc
for o in list(bpy.data.objects):
    if o.name.startswith('Заклёпки') or (o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'Заклёпки'):
        bpy.data.objects.remove(o, do_unlink=True)
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.update()
skin = bpy.data.objects.get('12 • Обшивка')
g13 = bpy.data.objects.new('13 • Обшивка разреза', None); bpy.context.collection.objects.link(g13)
g13.location = skin.location; g13.rotation_euler = skin.rotation_euler
if 'explode' in skin.keys(): g13['explode'] = list(skin['explode'])
LEFT_SKIN = ('верх левая', 'борт левый', 'низ левая', 'Обшивка крыла (левая): верхняя', 'Гондола внутренняя левая: капот верх', 'Гондола внешняя левая: капот верх',
             'Обшивка киля: левая', 'Обшивка стабилизатора (левая): верхняя', 'Дверь', 'Аварийный')
HAS_CUT = any('cut' in c.keys() for c in skin.children_recursive)
def cutflag(o):
    if not HAS_CUT:  # Ил-62: разрез задан по именам панелей (render.py)
        return o.parent == skin and any(k in o.name for k in LEFT_SKIN)
    while o is not None and o != skin:
        if o.get('cut', 0) == 1: return True
        o = o.parent
    return False
def copy_tree(src, dst_parent):
    n = src.copy(); bpy.context.collection.objects.link(n); n.parent = dst_parent
    n.matrix_parent_inverse = src.matrix_parent_inverse.copy()
    for c in src.children:
        if not cutflag(c): copy_tree(c, n)
    return n
for c in skin.children:
    if not cutflag(c): copy_tree(c, g13)
# прореживание тяжёлых деталей (кроме обшивки): только если dec < 1
if dec < 1.0:
    seen = set()
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.data.name in seen: continue
        seen.add(o.data.name)
        top = o
        while top.parent: top = top.parent
        if top.name.startswith(('12 ', '13 ')): continue
        if len(o.data.polygons) < 3000: continue
        m = o.modifiers.new('dec', 'DECIMATE'); m.ratio = dec
# на сайте разборка идёт до 2,2 × explode, а в VR — до 1 × explode: приводим к тому же разлёту
for o in bpy.data.objects:
    if 'explode' in o.keys(): o['explode'] = [float(v) / 2.2 for v in o['explode']]
for o in bpy.data.objects:
    for k in ('cut',):
        if k in o.keys(): del o[k]
tri = 0; seen = set()
dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type == 'MESH':
        e = o.evaluated_get(dg); tri += sum(len(p.vertices) - 2 for p in e.data.polygons)
print('TRIS', tri)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_extras=True, export_yup=True, export_apply=True,
    export_animations=False, export_cameras=False, export_lights=False, export_texcoords=False, export_normals=True)
