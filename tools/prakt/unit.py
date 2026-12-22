"""Модель узла для практикума: .blend плаката -> models/uzly/N.glb, где каждая деталь — отдельный узел сцены.

python3 tools/prakt/unit.py N [N ...]      (нужны pip-пакет bpy и npx @gltf-transform/cli для сжатия Draco)
Настройки — tools/prakt/units/N.json: {"blend": путь, "coll": рег. выражение коллекций (по умолчанию все видимые),
  "skip": рег. выражение имён, "tris": предел треугольников, "parts": {"id": {"re": рег. выражение имён объектов, "ex": [x, y, z], "box": [x0, x1, y0, y1, z0, z1], "own": 1}}}
ex — смещение детали при разнесении, метры в осях Blender (Z вверх). Объекты без своей детали (болты, шайбы)
относятся к ближайшей детали; в отчёте видно, сколько их и куда они попали.
"""
import bpy, json, os, re, subprocess, sys
from collections import Counter
from mathutils import kdtree

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CFG = lambda n: json.load(open(os.path.join(ROOT, f'tools/prakt/units/{n}.json'), encoding='utf-8'))
SRC = os.environ.get('UNIT_SRC', '/mnt/project-files/posters/')


def base_color(m):
    """Цвет материала без процедурных узлов: первый заданный цвет перед Base Color."""
    if not m or not m.use_nodes:
        return tuple(m.diffuse_color) if m else (.6, .62, .64, 1), .2, .5
    p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not p:
        return tuple(m.diffuse_color), .2, .5
    sock, col = p.inputs['Base Color'], None
    seen = set()
    while sock is not None and sock.is_linked and sock not in seen:
        seen.add(sock)
        n = sock.links[0].from_node
        if n.type == 'VALTORGB':
            es = n.color_ramp.elements
            col = tuple(sum(e.color[i] for e in es) / len(es) for i in range(4))
            break
        nxt = next((s for s in n.inputs if s.type == 'RGBA' and s.is_linked), None)
        flat = next((s for s in n.inputs if s.type == 'RGBA' and not s.is_linked), None)
        if nxt is None:
            col = tuple(flat.default_value) if flat else tuple(m.diffuse_color)
            break
        sock = nxt
    if col is None:
        col = tuple(sock.default_value) if sock is not None else tuple(m.diffuse_color)
    g = lambda k, d: d if p.inputs[k].is_linked else p.inputs[k].default_value
    return col, min(g('Metallic', .3), .6), max(g('Roughness', .5), .35)


def build(n):
    c = CFG(n)
    path = c['blend'] if os.path.isabs(c['blend']) else SRC + c['blend']
    bpy.ops.wm.open_mainfile(filepath=path)
    sc = bpy.context.scene
    pat = re.compile(c.get('coll', '.')); skip = re.compile(c['skip']) if c.get('skip') else None
    objs, seen = [], set()

    def walk(col, on):
        on = on or (col != sc.collection and bool(pat.search(col.name)))
        for o in col.objects:
            if on and o.type in ('MESH', 'CURVE') and o.name not in seen and not (skip and skip.search(o.name)):
                seen.add(o.name); objs.append(o)
        for ch in col.children:
            walk(ch, on)
    walk(sc.collection, c.get('coll') is None)
    dg = bpy.context.evaluated_depsgraph_get()
    mats, geo, simple = {}, [], []
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
        if not me or not me.polygons:
            continue
        me.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0:
            me.flip_normals()
        for i, m in enumerate(me.materials):
            if m is None:
                continue
            if m.name not in mats:
                (r, g, b, _), mt, ro = base_color(m)
                k = bpy.data.materials.new('p_' + m.name); k.use_nodes = True
                q = k.node_tree.nodes['Principled BSDF']
                q.inputs['Base Color'].default_value = (r, g, b, 1); q.inputs['Metallic'].default_value = mt; q.inputs['Roughness'].default_value = ro
                k.use_backface_culling = False
                mats[m.name] = k
            me.materials[i] = mats[m.name]
        nm = re.sub(r'\.\d+$', '', o.name)
        pid = next((k for k, v in c['parts'].items() if re.search(v['re'], nm)), None)
        if pid is None:  # box: общие имена (link, pin) внутри заданной области
            q = [sum(getattr(v.co, a) for v in me.vertices) / len(me.vertices) for a in 'xyz']
            pid = next((k for k, v in c['parts'].items() if 'box' in v and all(v['box'][2 * i] <= q[i] <= v['box'][2 * i + 1] for i in range(3))), None)
        geo.append([nm, me, pid])
    trees = {}
    for k in c['parts']:
        vs = [v.co for nm, me, p in geo if p == k for v in me.vertices]
        if not vs:
            print('!! пустая деталь', k); continue
        vs = vs[::max(1, len(vs) // 20000)]
        t = kdtree.KDTree(len(vs))
        for i, v in enumerate(vs):
            t.insert(v, i)
        t.balance()
        if not c['parts'][k].get('own'):  # own: не собирать к этой детали чужую мелочь
            trees[k] = t
    rest = Counter()
    for g in geo:
        if g[2] is None:
            vs = g[1].vertices; st = max(1, len(vs) // 40)
            smp = [vs[i].co for i in range(0, len(vs), st)]
            g[2] = min(trees, key=lambda k: sum(trees[k].find(v)[2] for v in smp))
            rest[(g[0], g[2])] += 1
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    total = sum(sum(len(p.vertices) - 2 for p in me.polygons) for _, me, _ in geo)
    ratio = min(1, c.get('tris', 120000) / total)
    for k, v in c['parts'].items():
        L = []
        for nm, me, p in geo:
            if p == k:
                o = bpy.data.objects.new(nm, me); sc.collection.objects.link(o); L.append(o)
        if not L:
            continue
        bpy.ops.object.select_all(action='DESELECT')
        for o in L:
            o.select_set(True)
        bpy.context.view_layer.objects.active = L[0]
        if len(L) > 1:
            bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active
        o.name = 'part_' + k; o['part'] = k; o['explode'] = [float(x) for x in v.get('ex', [0, 0, 0])]
        if ratio < 1 and len(o.data.polygons) > 300:
            m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ratio
            bpy.ops.object.modifier_apply(modifier='d')
    out = os.path.join(ROOT, 'models/uzly', n + '.glb'); raw = f'/tmp/unit_{n}.glb'
    bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB', export_extras=True, export_yup=True, export_animations=False, export_cameras=False, export_lights=False, export_texcoords=False)
    subprocess.run(['npx', '--yes', '@gltf-transform/cli', 'draco', raw, out], check=True, capture_output=True)
    print(f'№ {n}: {len(geo)} объектов, {total} -> {int(total * ratio)} треугольников, {os.path.getsize(out) / 1e6:.2f} МБ')
    for (a, b), q in rest.most_common(40):
        print(f'   {a} x{q} -> {b}')


for n in sys.argv[1:]:
    build(n)
