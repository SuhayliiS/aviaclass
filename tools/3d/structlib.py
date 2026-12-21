# Построитель конструктивных моделей (каркас + съёмная обшивка) в Blender (bpy).
# Оси Blender: X — к носу (s — расстояние от носа назад, X = -s), Y — влево, Z — вверх, z = 0 — земля.
# Соглашения для сайта (revers.js): узлы «NN • Название» с extras.explode (вектор разборки, Z-вверх),
# обшивка — в узле «12 • Обшивка», обшивка для режима «Разрез» — в узле «13 • Обшивка разреза».
import bpy, math, json
import numpy as np
from jetlib import spline, mat, MATS

PI = math.pi

def mesh(name, V, F, material, parent=None, smooth=True, explode=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(f) for f in F]); me.update()
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.data.materials.append(material)
    if parent is not None: o.parent = parent
    if explode is not None: o['explode'] = [float(x) for x in explode]
    return o

def group(name, explode=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e)
    e['explode'] = [float(x) for x in explode]
    if parent is not None: e.parent = parent
    return e

def grid_faces(n, m, closed_m=False, flip=False):
    F = []
    mm = m if closed_m else m - 1
    for i in range(n - 1):
        for j in range(mm):
            a = i * m + j; b = i * m + (j + 1) % m
            q = (a, b, b + m, a + m)
            F.append(q[::-1] if flip else q)
    return F

# ---------------------------------------------------------------- фюзеляж
class Body:
    """Тело по таблице [(s, ширина, высота, z центра)], сечение — суперэллипс с показателем p.
    Угол th: 0 — левый борт (+Y), 90° — верх, 180° — правый борт, 270° — низ."""
    def __init__(self, table, p=2.1, n=400):
        T = spline(table, n); self.T = T; self.p = p
        self.s0, self.s1 = T[0, 0], T[-1, 0]
    def sec(self, s):
        T = self.T
        return [float(np.interp(s, T[:, 0], T[:, k])) for k in (1, 2, 3)]
    def pt(self, s, th, inset=0.0):
        w, h, zc = self.sec(s); p = self.p
        c, si = math.cos(th), math.sin(th)
        a = max(w / 2 - inset, 0.001); b = max(h / 2 - inset, 0.001)
        y = a * math.copysign(abs(c) ** (2 / p), c); z = zc + b * math.copysign(abs(si) ** (2 / p), si)
        return (-s, y, z)
    def patch(self, name, s0, s1, th0, th1, material, ns=None, nt=None, inset=0.0, parent=None, explode=None, gap=0.0):
        r = self.sec((s0 + s1) / 2)[0] / 2
        if gap:
            s0 += gap; s1 -= gap; d = gap / max(r, 0.2); th0 += d; th1 -= d
        ns = ns or max(3, int((s1 - s0) / 0.06) + 2); nt = nt or max(3, int(abs(th1 - th0) * 14) + 2)
        V = [self.pt(s, th, inset) for s in np.linspace(s0, s1, ns) for th in np.linspace(th0, th1, nt)]
        return mesh(name, V, grid_faces(ns, nt, flip=True), material, parent, explode=explode)
    def ring(self, name, s, depth, thick, material, th0=0.0, th1=2 * PI, seg=64, parent=None, explode=None, solid_inner=False):
        """Шпангоут: кольцо прямоугольного сечения (глубина depth внутрь от обшивки, толщина thick по оси)."""
        closed = abs(th1 - th0 - 2 * PI) < 1e-6
        ths = np.linspace(th0, th1, seg, endpoint=not closed)
        m = len(ths); V = []
        for ds, ins in ((-thick / 2, 0.004), (thick / 2, 0.004), (thick / 2, depth), (-thick / 2, depth)):
            for th in ths: V.append(self.pt(s + ds, th, ins))
        F = []
        for k in range(4):
            a0 = k * m; b0 = ((k + 1) % 4) * m
            for j in range(m if closed else m - 1):
                j2 = (j + 1) % m
                F.append((a0 + j, a0 + j2, b0 + j2, b0 + j))
        if not closed:
            for j in (0, m - 1):
                F.append(tuple(k * m + j for k in range(4)))
        if solid_inner:  # глухая перегородка
            base = len(V); w, h, zc = self.sec(s)
            for th in ths: V.append(self.pt(s, th, depth))
            V.append((-s, 0, zc)); c = len(V) - 1
            F += [(base + j, base + (j + 1) % m, c) for j in range(m)]
        return mesh(name, V, F, material, parent, smooth=False, explode=explode)
    def stringer(self, name, th, s0, s1, material, h=0.035, b=0.018, parent=None, ns=None, explode=None):
        ns = ns or max(4, int((s1 - s0) / 0.1))
        r = self.sec((s0 + s1) / 2)[0] / 2; dth = b / 2 / max(r, 0.2)
        ss = np.linspace(s0, s1, ns); V = []
        for s in ss:
            V += [self.pt(s, th - dth, 0.004), self.pt(s, th + dth, 0.004), self.pt(s, th + dth, h), self.pt(s, th - dth, h)]
        F = []
        for i in range(ns - 1):
            for k in range(4):
                a = i * 4 + k; b2 = i * 4 + (k + 1) % 4
                F.append((a, b2, b2 + 4, a + 4))
        F.append((0, 1, 2, 3)); o = (ns - 1) * 4; F.append((o + 3, o + 2, o + 1, o))
        return mesh(name, V, F, material, parent, smooth=False, explode=explode)

# ---------------------------------------------------------------- несущие поверхности
def half_t(xc, t):
    xc = min(max(xc, 0.0), 1.0)
    return 5 * t * (0.2969 * math.sqrt(xc) - 0.1260 * xc - 0.3516 * xc ** 2 + 0.2843 * xc ** 3 - 0.1036 * xc ** 4 + 0.0021 * xc)

def cos_space(a, b, n):
    return a + (b - a) * 0.5 * (1 - np.cos(np.linspace(0, PI, n)))

class Surf:
    """Крыло/оперение по сечениям [(u, s_ПК, хорда, смещение, относительная толщина)].
    Горизонтальная поверхность: u = |y|, смещение = z; side = +1 левая, -1 правая.
    Вертикальная: u = z, смещение = y."""
    def __init__(self, stations, vertical=False, side=1):
        self.S = np.array(stations, float); self.v = vertical; self.side = side
    def st(self, u):
        S = self.S
        return [float(np.interp(u, S[:, 0], S[:, k])) for k in (1, 2, 3, 4)]
    def pt(self, u, xc, face, inset=0.0):
        le, c, off, t = self.st(u)
        hh = max(half_t(xc, t) * c - inset, 0.0005)
        x = -(le + xc * c)
        if self.v: return (x, off + face * hh, u)
        return (x, self.side * u, off + face * hh)
    def patch(self, name, u0, u1, x0, x1, face, material, nu=None, nx=None, parent=None, explode=None, gap=0.0, inset=0.0):
        if gap:
            u0 += gap; u1 -= gap
            c = self.st((u0 + u1) / 2)[1]; x0 = x0 + gap / c if x0 > 0.001 else x0; x1 = x1 - gap / c if x1 < 0.999 else x1
        nu = nu or max(2, int(abs(u1 - u0) / 0.15) + 2); nx = nx or 18
        xs = cos_space(x0, x1, nx)
        V = [self.pt(u, x, face, inset) for u in np.linspace(u0, u1, nu) for x in xs]
        flip = (face > 0) != (self.side < 0 and not self.v)
        return mesh(name, V, grid_faces(nu, nx, flip=flip), material, parent, explode=explode)
    def solid(self, name, u0, u1, x0, x1, material, nu=None, nx=14, parent=None, explode=None, round_le=None):
        """Замкнутый отсек (руль, элерон, закрылок, целая консоль)."""
        nu = nu or max(2, int(abs(u1 - u0) / 0.15) + 2)
        xs = cos_space(x0, x1, nx)
        loop = [(x, 1) for x in xs[::-1]] + [(x, -1) for x in xs[1:-1]]
        m = len(loop); V = []
        for u in np.linspace(u0, u1, nu):
            for x, f in loop: V.append(self.pt(u, x, f))
        F = grid_faces(nu, m, closed_m=True, flip=(self.side < 0 and not self.v))
        for row, rev in ((0, True), (nu - 1, False)):
            o = row * m
            face = tuple(o + j for j in range(m))
            F.append(face[::-1] if rev != (self.side < 0 and not self.v) else face)
        return mesh(name, V, F, material, parent, explode=explode)
    def rib(self, name, u, x0, x1, material, inset=0.004, thick=0.012, parent=None, explode=None, nx=12):
        xs = cos_space(x0, x1, nx)
        loop = [(x, 1) for x in xs] + [(x, -1) for x in xs[::-1]]
        m = len(loop); V = []
        for du in (-thick / 2, thick / 2):
            for x, f in loop: V.append(self.pt(u + du, x, f, inset))
        F = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))]
        for j in range(m):
            j2 = (j + 1) % m; F.append((j, j2, m + j2, m + j))
        return mesh(name, V, F, material, parent, smooth=False, explode=explode)
    def spar(self, name, xc, u0, u1, material, inset=0.004, web=0.008, flange=0.05, parent=None, explode=None):
        """Лонжерон: стенка + верхний и нижний пояса."""
        nu = max(2, int(abs(u1 - u0) / 0.2) + 2); us = np.linspace(u0, u1, nu)
        c = self.st((u0 + u1) / 2)[1]; dx = web / 2 / c; fx = flange / 2 / c
        V = []; F = []
        def box(pts_fn):
            base = len(V)
            for u in us:
                V.extend(pts_fn(u))
            for i in range(nu - 1):
                for k in range(4):
                    a = base + i * 4 + k; b = base + i * 4 + (k + 1) % 4
                    F.append((a, b, b + 4, a + 4))
            F.append((base, base + 1, base + 2, base + 3)); o = base + (nu - 1) * 4; F.append((o + 3, o + 2, o + 1, o))
        # стенка
        box(lambda u: [self.pt(u, xc - dx, 1, inset + 0.012), self.pt(u, xc + dx, 1, inset + 0.012), self.pt(u, xc + dx, -1, inset + 0.012), self.pt(u, xc - dx, -1, inset + 0.012)])
        for f in (1, -1):
            box(lambda u, f=f: [self.pt(u, xc - fx, f, inset), self.pt(u, xc + fx, f, inset), self.pt(u, xc + fx, f, inset + 0.014), self.pt(u, xc - fx, f, inset + 0.014)])
        return mesh(name, V, F, material, parent, smooth=False, explode=explode)
    def normal(self, u, xc, face):
        a = np.array(self.pt(u, xc, face)); b = np.array(self.pt(u + 0.05, xc, face)); c = np.array(self.pt(u, xc + 0.05, face))
        n = np.cross(b - a, c - a); n /= np.linalg.norm(n)
        if np.dot(n, np.array([0, 0, 1.0]) if not self.v else np.array([0, 1.0, 0])) * face < 0: n = -n
        return n

# ---------------------------------------------------------------- простые тела
def revolve(name, profile, axis_pt, material, seg=40, parent=None, explode=None, cap0=False, cap1=False, n=None):
    """Тело вращения вокруг оси, параллельной X: profile=[(s, r)], axis_pt=(y, z) или функция s->(y,z)."""
    P = spline(profile, n or max(len(profile) * 6, 12)) if len(profile) > 2 else np.array(profile, float)
    V = []
    for s, r in P:
        y, z = axis_pt(s) if callable(axis_pt) else axis_pt
        for j in range(seg):
            a = 2 * PI * j / seg; V.append((-s, y + r * math.cos(a), z + r * math.sin(a)))
    k = len(P); F = grid_faces(k, seg, closed_m=True)
    if cap0:
        y, z = axis_pt(P[0, 0]) if callable(axis_pt) else axis_pt
        V.append((-P[0, 0], y, z)); c = len(V) - 1; F += [(c, (j + 1) % seg, j) for j in range(seg)]
    if cap1:
        y, z = axis_pt(P[-1, 0]) if callable(axis_pt) else axis_pt
        V.append((-P[-1, 0], y, z)); c = len(V) - 1; o = (k - 1) * seg; F += [(c, o + j, o + (j + 1) % seg) for j in range(seg)]
    return mesh(name, V, F, material, parent, explode=explode)

def cyl(name, p1, p2, r, material, seg=16, parent=None, explode=None, r2=None):
    p1 = np.array(p1, float); p2 = np.array(p2, float); d = p2 - p1; L = np.linalg.norm(d); d /= L
    a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0]); u = np.cross(d, a); u /= np.linalg.norm(u); v = np.cross(d, u)
    V = []
    for p, rr in ((p1, r), (p2, r if r2 is None else r2)):
        for j in range(seg):
            t = 2 * PI * j / seg; V.append(tuple(p + rr * (math.cos(t) * u + math.sin(t) * v)))
    F = [(j, (j + 1) % seg, seg + (j + 1) % seg, seg + j) for j in range(seg)]
    F.append(tuple(range(seg))[::-1]); F.append(tuple(range(seg, 2 * seg)))
    return mesh(name, V, F, material, parent, smooth=True, explode=explode)

def box(name, c, size, material, parent=None, explode=None, rot_z=0.0):
    cx, cy, cz = c; sx, sy, sz = [v / 2 for v in size]
    V = [(cx + x, cy + y, cz + z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    if rot_z:
        cr, sr = math.cos(rot_z), math.sin(rot_z)
        V = [(cx + (x - cx) * cr - (y - cy) * sr, cy + (x - cx) * sr + (y - cy) * cr, z) for x, y, z in V]
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return mesh(name, V, F, material, parent, smooth=False, explode=explode)

def plate(name, pts, thick, material, normal=(0, 0, 1), parent=None, explode=None):
    """Плоская пластина по контуру pts (3D), толщина thick вдоль normal."""
    n = np.array(normal, float); n /= np.linalg.norm(n); m = len(pts)
    V = [tuple(np.array(p) - n * thick / 2) for p in pts] + [tuple(np.array(p) + n * thick / 2) for p in pts]
    F = [tuple(range(m))[::-1], tuple(range(m, 2 * m))]
    F += [(j, (j + 1) % m, m + (j + 1) % m, m + j) for j in range(m)]
    return mesh(name, V, F, material, parent, smooth=False, explode=explode)

def wheel(name, c, r, w, tyre, hub, seg=32, parent=None, explode=None, axis='y'):
    x, y, z = c; V = []; F = []; ring = 12
    for i in range(seg):
        a = 2 * PI * i / seg
        for j in range(ring):
            b = 2 * PI * j / ring; rr = r - w * 0.5 + w * 0.5 * math.cos(b)
            V.append((x + rr * math.cos(a), y + w * 0.5 * math.sin(b), z + rr * math.sin(a)))
    for i in range(seg):
        for j in range(ring):
            a = i * ring + j; b = i * ring + (j + 1) % ring; c2 = ((i + 1) % seg) * ring + j; d = ((i + 1) % seg) * ring + (j + 1) % ring
            F.append((a, c2, d, b))
    t = mesh(name, V, F, tyre, parent, explode=explode)
    h = cyl(name + ' · диск', (x, y - w * 0.4, z), (x, y + w * 0.4, z), r - w * 0.48, hub, seg=24, parent=t)
    cyl(name + ' · ступица', (x, y - w * 0.55, z), (x, y + w * 0.55, z), r * 0.28, hub, seg=16, parent=t)
    return t

def star(name, center, normal, up, R, material, parent=None, explode=None, lift=0.004):
    """Пятиконечная звезда (опознавательный знак) на поверхности."""
    c = np.array(center, float); n = np.array(normal, float); n /= np.linalg.norm(n)
    u = np.array(up, float); u -= n * np.dot(u, n); u /= np.linalg.norm(u); v = np.cross(n, u)
    pts = []
    for k in range(10):
        a = PI / 2 + k * PI / 5; rr = R if k % 2 == 0 else R * 0.382
        pts.append(c + n * lift + rr * (math.cos(a) * v + math.sin(a) * u))
    V = [tuple(c + n * lift)] + [tuple(p) for p in pts]
    F = [(0, 1 + k, 1 + (k + 1) % 10) for k in range(10)]
    return mesh(name, V, F, material, parent, smooth=False, explode=explode)

def bounds(objs):
    mn = np.array([1e9] * 3); mx = -mn
    for o in objs:
        if o.type != 'MESH': continue
        M = o.matrix_world
        for v in o.data.vertices:
            p = np.array(M @ v.co); mn = np.minimum(mn, p); mx = np.maximum(mx, p)
    return mn, mx

def export(path, roots_keep=None, center=None):
    """Экспорт GLB. roots_keep — имена корневых узлов, которые нужно оставить (остальные временно скрыть из выделения)."""
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    sel = []
    for o in bpy.data.objects:
        r = o
        while r.parent is not None: r = r.parent
        if roots_keep is None or r.name in roots_keep:
            o.select_set(True); sel.append(o)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True,
                              export_yup=True, export_extras=True)
    return sel

# ---------------------------------------------------------------- общие шаги для всех самолётов
QUAD = [('верх левая', 0, PI / 2), ('верх правая', PI / 2, PI), ('низ правая', PI, 1.5 * PI), ('низ левая', 1.5 * PI, 2 * PI)]

def skin_fuselage(B, bands, mats, g_skin, g_cut, open_top=None, cut_rule=None, tail_from=None, tail_shift=(-0.6, 0, 0), label='фюзеляжа'):
    """Обшивка тела B панелями: bands=[(s0,s1)], четыре четверти по окружности.
    open_top=(s0,s1,th0,th1) — вырез сверху (кабина), cut_rule(s0,s1,имя)->True, если панель снята в режиме «Разрез»."""
    k = 0
    for (s0, s1) in bands:
        for nm, t0, t1 in QUAD:
            pieces = [(t0, t1)]
            if open_top and open_top[0] <= s0 + 1e-6 and s1 <= open_top[1] + 1e-6 and nm.startswith('верх'):
                pieces = [(t0, open_top[2])] if t0 == 0 else [(open_top[3], t1)]
            for a0, a1 in pieces:
                k += 1
                p = np.array(B.pt((s0 + s1) / 2, (a0 + a1) / 2)); w, h, zc = B.sec((s0 + s1) / 2)
                v = p - np.array([-(s0 + s1) / 2, 0, zc]); v[0] = 0; v = v / max(np.linalg.norm(v), 1e-6) * 0.45
                if tail_from is not None and s0 >= tail_from - 1e-6: v = v + np.array(tail_shift)
                name = f'Панель {label} {k}: {nm} сторона, s {s0:.2f}–{s1:.2f} м'
                for root, cut in ((g_skin, False), (g_cut, True)):
                    if cut and cut_rule and cut_rule(s0, s1, nm): continue
                    B.patch(name, s0, s1, a0, a1, mats[k % len(mats)], parent=root, explode=v, gap=0.006)
    return k

def skin_surface(S, title, spans, x1, mats, g_skin, g_cut, cut_faces=(), ex_out=0.9, tip=None, nx=22):
    """Обшивка несущей поверхности: spans=[(u0,u1)], верх/низ (для киля — левая/правая сторона).
    cut_faces — номера граней (+1/-1), снятые в режиме «Разрез»; tip — u конца, до которого закрывается законцовка."""
    out = []
    for i, (u0, u1) in enumerate(spans):
        for face in (1, -1):
            fn = ('левая' if face > 0 else 'правая') if S.v else ('верхняя' if face > 0 else 'нижняя')
            if S.v: ex = np.array([0, face * 0.5, 0.2])
            else: ex = S.normal((u0 + u1) / 2, 0.4, face) * 0.5 + np.array([0, S.side * ex_out, 0])
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and face in cut_faces: continue
                p = S.patch(f'{title}, {fn} панель {i+1}', u0, u1, 0.0, x1, face, mats[(i + (face > 0)) % len(mats)], nx=nx, parent=root, explode=ex, gap=0.004)
                if tip is not None and i == len(spans) - 1 and tip > u1:
                    S.patch(f'{title}, законцовка', u1 - 0.004, tip, 0.0, 0.985, face, mats[0], nx=16, nu=4, parent=p)
                out.append((p, face, cut))
    return out

def finish(OUT, base, HS, drop_ext, slug):
    """Центрирование, сохранение .blend, полная модель (для «Реверс-инжиниринга») и внешний вид (для страницы самолёта)."""
    import os
    mn, mx = bounds(list(bpy.data.objects)); c = (mn + mx) / 2
    print('dims', (mx - mn).round(3))
    for o in bpy.data.objects:
        if o.parent is None:
            o.location.x -= c[0]; o.location.y -= c[1]; o.location.z -= c[2]
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, base + '.blend'))
    export(os.path.join(OUT, base + '-blender.glb'))
    for o in bpy.data.objects:
        if 'explode' in o.keys(): del o['explode']
    keep = {o.name for o in bpy.data.objects if o.parent is None and o.name not in drop_ext and not o.name.startswith('13 ')}
    export(os.path.join(OUT, slug + '.glb'), roots_keep=keep)
    tri = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
    groups = [(o.name, sum(1 for ch in o.children_recursive if ch.type == 'MESH')) for o in sorted(bpy.data.objects, key=lambda o: o.name) if o.parent is None]
    hs = []
    for n, p, d in HS:
        q = np.array(p, float) - c
        hs.append([n, f'{q[0]:.2f} {q[2]:.2f} {-q[1]:.2f}', d])
    json.dump({'center': list(map(float, c)), 'size': list(map(float, mx - mn)), 'tris': tri, 'groups': groups, 'hotspots': hs},
              open(os.path.join(OUT, slug + '-hs.json'), 'w'), ensure_ascii=False, indent=1)
    print('tris', tri)
