# Ил-10: штурмовик ОКБ С. В. Ильюшина (1944), поршневой двигатель АМ-42, бронекорпус, экипаж из двух человек.
# Конструктивная модель со съёмной обшивкой. Обводы сняты с чертежа трёх видов «Форсажа» (79,2 px/м):
# длина около 11,1 м, размах 13,4 м. Расстановка шпангоутов и агрегатов внутри — учебная.
# Вооружение — по ранним серийным машинам: две пушки ВЯ-23 и два ШКАС в крыле, УБТ на турели ВУ-8.
# Запуск: python3 il10.py -- <папка вывода>
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from jetlib import reset, mat
from structlib import *

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/il10'
os.makedirs(OUT, exist_ok=True)
reset()

# ---------------------------------------------------------------- материалы
CG = mat('Окраска: зелёный АМТ-4', (0.21, 0.28, 0.13), 0.05, 0.66)
CK = mat('Окраска: чёрно-зелёный АМТ-6', (0.07, 0.09, 0.06), 0.05, 0.7)
CB = mat('Окраска: голубой низ АМТ-7', (0.44, 0.56, 0.64), 0.05, 0.62)
CAMO = [CG, CK, CB]
ARM = mat('Броня (грунт изнутри)', (0.36, 0.38, 0.35), 0.55, 0.5)
ARMC = mat('Срез бронелиста', (0.55, 0.56, 0.57), 0.9, 0.35)
BOLT = mat('Болты крепления брони', (0.20, 0.22, 0.18), 0.6, 0.5)
FR = mat('Силовой набор (грунт)', (0.46, 0.52, 0.40), 0.15, 0.6)
DUR = mat('Дюраль', (0.66, 0.67, 0.69), 0.85, 0.35)
STL = mat('Сталь', (0.42, 0.43, 0.45), 0.9, 0.35)
ENG = mat('Блоки цилиндров', (0.22, 0.22, 0.23), 0.75, 0.45)
ALU = mat('Картер', (0.52, 0.53, 0.54), 0.85, 0.38)
EXH = mat('Выхлопные патрубки', (0.36, 0.22, 0.14), 0.7, 0.6)
CU = mat('Медные трубки', (0.62, 0.38, 0.22), 0.9, 0.35)
WIRE = mat('Провода зажигания', (0.55, 0.45, 0.30), 0.1, 0.7)
RAD = mat('Соты радиатора', (0.62, 0.48, 0.30), 0.8, 0.5)
RADF = mat('Рамка радиатора', (0.25, 0.26, 0.24), 0.5, 0.5)
DARK = mat('Ниша, туннель', (0.10, 0.10, 0.11), 0.2, 0.7)
HOLE = mat('Отверстия облегчения', (0.20, 0.22, 0.19), 0.1, 0.8)
CAB = mat('Кабина', (0.30, 0.36, 0.34), 0.1, 0.65)
BLK = mat('Приборная доска', (0.06, 0.06, 0.07), 0.1, 0.5)
DIAL = mat('Шкала прибора', (0.85, 0.85, 0.80), 0.0, 0.4)
GL = mat('Остекление', (0.55, 0.68, 0.75), 0.0, 0.05, 0.28)
BGL = mat('Бронестекло', (0.45, 0.60, 0.62), 0.0, 0.05, 0.45)
TYRE = mat('Шина', (0.05, 0.05, 0.05), 0.0, 0.85)
HUB = mat('Колёсный диск', (0.32, 0.40, 0.30), 0.4, 0.5)
GEAR = mat('Стойки шасси', (0.62, 0.63, 0.65), 0.9, 0.28)
TANK = mat('Протектированный бак', (0.24, 0.20, 0.16), 0.0, 0.85)
OILT = mat('Маслобак', (0.42, 0.33, 0.18), 0.3, 0.6)
GUN = mat('Оружие', (0.13, 0.13, 0.14), 0.85, 0.45)
AMMO = mat('Патронные ящики', (0.34, 0.39, 0.29), 0.2, 0.6)
BELT = mat('Патронная лента', (0.62, 0.50, 0.22), 0.9, 0.35)
BOMB = mat('Бомбы', (0.30, 0.33, 0.26), 0.3, 0.6)
RS = mat('Реактивные снаряды', (0.40, 0.42, 0.36), 0.5, 0.5)
PROP = mat('Лопасти винта', (0.07, 0.07, 0.07), 0.3, 0.55)
RED = mat('Звезда', (0.70, 0.05, 0.04), 0.0, 0.5)
WHT = mat('Окантовка звезды, номер', (0.90, 0.90, 0.88), 0.0, 0.5)
SEAT = mat('Кресло', (0.22, 0.24, 0.22), 0.3, 0.6)
LEATH = mat('Подушка, ремни', (0.30, 0.22, 0.15), 0.0, 0.8)
NAVR = mat('Аэронавигационный огонь, красный', (0.8, 0.05, 0.05), 0.0, 0.2)
NAVG = mat('Аэронавигационный огонь, зелёный', (0.05, 0.7, 0.2), 0.0, 0.2)
HS = []

# ---------------------------------------------------------------- вспомогательные построители
def meshm(name, V, F, mats, fm, parent=None, smooth=True, explode=None):
    """Сетка с несколькими материалами (fm — индекс материала каждой грани)."""
    o = mesh(name, V, F, mats[0], parent, smooth, explode)
    me = o.data
    for m in mats[1:]: me.materials.append(m)
    me.polygons.foreach_set('material_index', [int(i) for i in fm]); me.update()
    return o

def noise(p):
    x, y, z = np.array(p, float) * 0.9
    return (math.sin(1.15 * x + 0.83 * y + 0.4) + math.sin(0.71 * y - 1.63 * z + 1.3 * x + 1.1)
            + 0.8 * math.sin(2.05 * x - 1.07 * z + 0.6 * y + 2.0) + 0.7 * math.sin(0.57 * x + 1.91 * abs(y) + 0.5 * z + 0.7))

def camo_index(p, under):
    if under: return 2
    return 1 if noise(p) > 0.55 else 0

def camo_split(V, F, fixed, up_fn):
    """Раскладка камуфляжа по граням с ровной границей пятен: грани, через которые проходит граница
    (голубой низ / верх, зелёный / чёрно-зелёный), режутся по линии нуля поля, новые вершины общие для соседних граней."""
    V = [tuple(map(float, v)) for v in V]
    fu = [up_fn(np.array(v)) for v in V]; fd = [noise(v) - 0.55 for v in V]
    cache = {}
    def cross(i, j, fld):
        key = (min(i, j), max(i, j), fld)
        if key in cache: return cache[key]
        f = fu if fld == 0 else fd
        t = f[i] / (f[i] - f[j]); a = np.array(V[i]); b = np.array(V[j]); q = tuple(a + (b - a) * t)
        V.append(q); fu.append(fu[i] + (fu[j] - fu[i]) * t); fd.append(fd[i] + (fd[j] - fd[i]) * t)
        if fld == 0: fu[-1] = 0.0
        else: fd[-1] = 0.0
        cache[key] = len(V) - 1; return cache[key]
    def clip(poly, fld):
        f = fu if fld == 0 else fd
        pos, neg = [], []
        n = len(poly)
        for k in range(n):
            i, j = poly[k], poly[(k + 1) % n]
            (pos if f[i] >= 0 else neg).append(i)
            if (f[i] >= 0) != (f[j] >= 0) and abs(f[i] - f[j]) > 1e-12:
                m = cross(i, j, fld); pos.append(m); neg.append(m)
        return pos, neg
    F2 = []; fm = []
    for k, poly in enumerate(F):
        if fixed is not None and fixed[k] is not None:
            F2.append(tuple(poly)); fm.append(fixed[k]); continue
        top, bot = clip(list(poly), 0)
        if len(bot) >= 3: F2.append(tuple(bot)); fm.append(2)
        if len(top) >= 3:
            dk, gr = clip(top, 1)
            if len(dk) >= 3: F2.append(tuple(dk)); fm.append(1)
            if len(gr) >= 3: F2.append(tuple(gr)); fm.append(0)
    return V, F2, fm

def apply_camo(o, under_fn, nfaces=None, extra_mats=(), fixed=None):
    """Камуфляж: зелёный/чёрно-зелёный верх и голубой низ. under_fn(p) — поле: > 0 сверху, < 0 снизу (или bool: True — низ)."""
    me = o.data
    V = [tuple(v.co) for v in me.vertices]; F = [tuple(p.vertices) for p in me.polygons]
    def up(p):
        r = under_fn(p)
        if isinstance(r, (bool, np.bool_)): return -1.0 if r else 1.0
        return float(r)
    V2, F2, fm = camo_split(V, F, fixed, up)
    mats = CAMO + list(extra_mats)
    smooth = me.polygons[0].use_smooth if len(me.polygons) else True
    me2 = bpy.data.meshes.new(me.name)
    me2.from_pydata(V2, [], F2); me2.update()
    if smooth: me2.shade_smooth()
    for m in mats: me2.materials.append(m)
    me2.polygons.foreach_set('material_index', [int(i) for i in fm]); me2.update()
    o.data = me2; bpy.data.meshes.remove(me)
    return o

def boxes(name, items, material, parent=None, explode=None):
    """Много параллелепипедов одним объектом: items=[(центр, размер)]."""
    V = []; F = []
    for (cx, cy, cz), (sx, sy, sz) in items:
        b = len(V); sx, sy, sz = sx / 2, sy / 2, sz / 2
        V += [(cx + x, cy + y, cz + z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
        F += [tuple(b + i for i in f) for f in [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]]
    return mesh(name, V, F, material, parent, smooth=False, explode=explode)

def obox(name, c, ax, ay, size, material, parent=None, explode=None):
    """Параллелепипед с произвольной ориентацией: оси ax, ay (az = ax × ay)."""
    ax = np.array(ax, float); ax /= np.linalg.norm(ax); ay = np.array(ay, float); ay -= ax * np.dot(ax, ay); ay /= np.linalg.norm(ay)
    az = np.cross(ax, ay); c = np.array(c, float); sx, sy, sz = [v / 2 for v in size]
    V = [tuple(c + ax * x + ay * y + az * z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return mesh(name, V, F, material, parent, smooth=False, explode=explode)

def cyls(name, items, material, seg=8, parent=None, explode=None, smooth=False):
    """Много цилиндров одним объектом: items=[(p1, p2, r)]."""
    V = []; F = []
    for p1, p2, r in items:
        p1 = np.array(p1, float); p2 = np.array(p2, float); d = p2 - p1; L = np.linalg.norm(d); d /= L
        a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0]); u = np.cross(d, a); u /= np.linalg.norm(u); v = np.cross(d, u)
        b = len(V)
        for p in (p1, p2):
            for j in range(seg):
                t = 2 * PI * j / seg; V.append(tuple(p + r * (math.cos(t) * u + math.sin(t) * v)))
        F += [(b + j, b + (j + 1) % seg, b + seg + (j + 1) % seg, b + seg + j) for j in range(seg)]
        F.append(tuple(b + j for j in range(seg))[::-1]); F.append(tuple(b + seg + j for j in range(seg)))
    return mesh(name, V, F, material, parent, smooth=smooth, explode=explode)

def tube(name, pts, r, material, seg=10, parent=None, explode=None):
    """Труба по ломаной pts (сглаженной), круглого сечения."""
    P = np.array(pts, float)
    if len(P) > 2:
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        T = np.linspace(0, t[-1], max(len(P) * 5, 8))
        P = np.stack([np.interp(T, t, P[:, k]) for k in range(3)], 1)
        for _ in range(2):
            P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    V = []; n = len(P); u = None
    for i in range(n):
        d = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d)
        if u is None:
            a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
            u = np.cross(d, a)
        else:
            u = u - d * np.dot(u, d)
        u /= np.linalg.norm(u); v = np.cross(d, u)
        for j in range(seg):
            q = 2 * PI * j / seg; V.append(tuple(P[i] + r * (math.cos(q) * u + math.sin(q) * v)))
    F = grid_faces(n, seg, closed_m=True)
    F.append(tuple(range(seg))[::-1]); F.append(tuple(range((n - 1) * seg, n * seg)))
    return mesh(name, V, F, material, parent, explode=explode)

def extrude(name, poly, s0, s1, material, parent=None, explode=None, smooth=False):
    """Призма: сечение poly=[(y, z)] вытянуто вдоль оси от s0 до s1."""
    m = len(poly); V = [(-s, y, z) for s in (s0, s1) for y, z in poly]
    F = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(j, m + j, m + (j + 1) % m, (j + 1) % m) for j in range(m)]
    return mesh(name, V, F, material, parent, smooth=smooth, explode=explode)

def loft_blade(name, c0, u, v, ax, prof, material, parent=None, explode=None):
    """Лопасть: сечения [(r, хорда, толщина, угол установки)] по радиусу u; v — по хорде в плоскости вращения, ax — ось винта."""
    xs = cos_space(0, 1, 9); loop = [(x, 1) for x in xs[::-1]] + [(x, -1) for x in xs[1:-1]]
    m = len(loop); V = []
    for r, ch, t, tw in prof:
        ca, sa = math.cos(tw), math.sin(tw)
        for x, f in loop:
            px = (x - 0.35) * ch; pz = f * half_t(x, t) * ch
            q = c0 + u * r + v * (px * ca) + ax * (px * sa) + ax * (pz * ca) - v * (pz * sa)
            V.append(tuple(q))
    n = len(prof); F = grid_faces(n, m, closed_m=True)
    F.append(tuple(range(m))[::-1]); F.append(tuple(range((n - 1) * m, n * m)))
    return mesh(name, V, F, material, parent, explode=explode)

class OBody(Body):
    """Тело со смещённой по размаху осью (обтекатели шасси)."""
    def __init__(self, table, y0, p=2.2):
        Body.__init__(self, table, p); self.y0 = y0
    def pt(self, s, th, inset=0.0):
        x, y, z = Body.pt(self, s, th, inset); return (x, y + self.y0, z)

def shell(Bd, name, s0, s1, th0, th1, t, parent=None, explode=None, gap=0.006, ns=None, nt=None, under=None, plain=None):
    """Бронелист: панель обшивки толщиной t (наружная сторона в камуфляже, внутренняя — грунт, торцы — металл)."""
    r = Bd.sec((s0 + s1) / 2)[0] / 2
    s0 += gap; s1 -= gap; d = gap / max(r, 0.2); th0 += d; th1 -= d
    ns = ns or max(3, int((s1 - s0) / 0.07) + 2); nt = nt or max(3, int(abs(th1 - th0) * 12) + 2)
    S = np.linspace(s0, s1, ns); T = np.linspace(th0, th1, nt)
    V = [Bd.pt(s, th, 0.0) for s in S for th in T] + [Bd.pt(s, th, t) for s in S for th in T]
    o = ns * nt
    Fo = grid_faces(ns, nt, flip=True); Fi = [tuple(o + i for i in f) for f in grid_faces(ns, nt, flip=False)]
    E = []
    for j in range(nt - 1):
        E.append((j, j + 1, o + j + 1, o + j)); a = (ns - 1) * nt; E.append((a + j + 1, a + j, o + a + j, o + a + j + 1))
    for i in range(ns - 1):
        a = i * nt; b = (i + 1) * nt; E.append((b, a, o + a, o + b))
        a2 = a + nt - 1; b2 = b + nt - 1; E.append((a2, b2, o + b2, o + a2))
    F = Fo + Fi + E
    ob = mesh(name, V, F, ARM, parent, smooth=True, explode=explode)
    fixed = [None] * len(Fo) + [3] * len(Fi) + [4] * len(E)
    if plain is not None: fixed = [plain] * len(Fo) + fixed[len(Fo):]
    apply_camo(ob, under if under is not None else (lambda c: -1.0), fixed=fixed, extra_mats=[ARM, ARMC])
    return ob

def bolts_on(Bd, pts, name, parent, r=0.011, lift=0.004, h=0.007, seg=6, material=None):
    """Головки болтов крепления бронелистов: короткие шестигранники по нормали к обшивке."""
    items = []
    for s, th in pts:
        p = np.array(Bd.pt(s, th, -lift)); zc = Bd.sec(s)[2]
        n = p - np.array([-s, getattr(Bd, 'y0', 0.0), zc]); n[0] = 0; n /= max(np.linalg.norm(n), 1e-6)
        items.append((tuple(p - n * 0.004), tuple(p + n * h), r))
    return cyls(name, items, material or BOLT, seg=seg, parent=parent, smooth=True)

def rivets_surf(S, pts, name, parent, r=0.006):
    items = []
    for u, xc, f in pts:
        p = np.array(S.pt(u, xc, f)); n = np.array(S.normal(u, xc, f))
        items.append((tuple(p - n * 0.002), tuple(p + n * 0.003), r))
    return cyls(name, items, DUR, seg=4, parent=parent, smooth=True)

def annulus(name, c, r0, r1, thick, material, parent=None, seg=40):
    V = []; F = []
    for dz in (-thick / 2, thick / 2):
        for r in (r0, r1):
            for a in np.linspace(0, 2 * PI, seg, endpoint=False): V.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2] + dz))
    q = lambda k, j: k * seg + j % seg
    for j in range(seg):
        F += [(q(0, j), q(1, j), q(1, j + 1), q(0, j + 1)), (q(2, j), q(2, j + 1), q(3, j + 1), q(3, j)),
              (q(1, j), q(3, j), q(3, j + 1), q(1, j + 1)), (q(0, j), q(0, j + 1), q(2, j + 1), q(2, j))]
    return mesh(name, V, F, material, parent, smooth=False)

def wing_stringer(S, name, xc, face, u0, u1, material, parent, h=0.022, b=0.016):
    c = S.st((u0 + u1) / 2)[1]; dx = b / 2 / c
    us = np.linspace(u0, u1, max(3, int(abs(u1 - u0) / 0.4) + 2)); V = []
    for u in us:
        V += [S.pt(u, xc - dx, face, 0.004), S.pt(u, xc + dx, face, 0.004), S.pt(u, xc + dx, face, h), S.pt(u, xc - dx, face, h)]
    F = []
    for i in range(len(us) - 1):
        for k in range(4):
            a = i * 4 + k; b2 = i * 4 + (k + 1) % 4; F.append((a, b2, b2 + 4, a + 4))
    F.append((0, 1, 2, 3)); o = (len(us) - 1) * 4; F.append((o + 3, o + 2, o + 1, o))
    return mesh(name, V, F, material, parent, smooth=False)

def rib_holes(S, u, xcs, name, parent, kr=0.26):
    """Отверстия облегчения в нервюре: тёмные диски с отбортовкой на обеих сторонах стенки."""
    D = []; R = []
    for xc in xcs:
        le, c, off, t = S.st(u); r = half_t(xc, t) * c * kr * 2
        if r < 0.025: continue
        p = np.array(S.pt(u, xc, 1)); q = np.array(S.pt(u, xc, -1)); cen = (p + q) / 2
        ax = np.array([0, 0, 1.0]) if S.v else np.array([0, S.side * 1.0, 0])
        e1 = np.array([1.0, 0, 0]); e2 = np.cross(ax, e1)
        for sg in (1, -1):
            cc = cen + ax * sg * 0.0075
            ring = [cc + r * (math.cos(a) * e1 + math.sin(a) * e2) for a in np.linspace(0, 2 * PI, 14, endpoint=False)]
            D.append([tuple(cc)] + [tuple(x) for x in ring])
            R.append([tuple(cc + (x - cc) * 1.18) for x in ring] + [tuple(x + ax * sg * 0.008) for x in ring])
    V = []; F = []
    for d in D:
        b = len(V); V += d; n = len(d) - 1
        F += [(b, b + 1 + k, b + 1 + (k + 1) % n) for k in range(n)] + [(b, b + 1 + (k + 1) % n, b + 1 + k) for k in range(n)]
    if V: mesh(name, V, F, HOLE, parent, smooth=True)
    V = []; F = []
    for r in R:
        b = len(V); V += r; n = len(r) // 2
        F += [(b + k, b + (k + 1) % n, b + n + (k + 1) % n, b + n + k) for k in range(n)]
    if V: mesh('Отбортовка отверстий', V, F, FR, parent, smooth=True)

def tri_report():
    rep = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        r = o
        while r.parent is not None: r = r.parent
        rep[r.name] = rep.get(r.name, 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
    for k in sorted(rep): print(f'  {k:45s} {rep[k]:7d}')

# ---------------------------------------------------------------- фюзеляж: (s, ширина, верх, низ)
RAW = [(0.55, 0.64, 2.42, 1.78), (1.0, 0.85, 2.59, 1.67), (1.5, 0.92, 2.70, 1.57), (2.0, 0.97, 2.79, 1.50), (2.5, 1.03, 2.85, 1.45),
       (3.5, 1.06, 2.93, 1.42), (4.5, 1.04, 2.93, 1.42), (5.5, 0.95, 2.90, 1.48), (6.5, 0.70, 2.84, 1.60), (7.5, 0.56, 2.82, 1.68),
       (8.5, 0.42, 2.80, 1.79), (9.5, 0.30, 2.72, 1.91), (10.4, 0.15, 2.50, 2.06), (11.0, 0.05, 2.31, 2.18)]
B = Body([(s, w, t - b, (t + b) / 2) for s, w, t, b in RAW], p=2.35)
COCK = (3.46, 5.50); CAB_TH = (math.radians(60), math.radians(120)); ARMEND = 5.50; FW = 2.75
ZA = 2.10  # ось винта и коленчатого вала
def under_body(c):
    w, h, zc = B.sec(-c[0]); return (c[2] - zc) / (h / 2) + 0.30

# ================================================================ 01 бронекорпус (силовой набор под бронёй)
g_arm = group('01 • Бронекорпус', (0.6, 0, 0.15))
ga1 = group('Силовые шпангоуты и пояса бронекорпуса', (0, 0, 0.2), g_arm)
for s in (0.58, 1.10, 1.65, 2.20, FW, COCK[0], 4.0, 4.55, 5.0, ARMEND):
    if COCK[0] < s < COCK[1] and s != ARMEND:
        B.ring('Шпангоут бронекорпуса', s, 0.07, 0.03, STL, th0=CAB_TH[1], th1=CAB_TH[0] + 2 * PI, seg=44, parent=ga1)
    else:
        B.ring('Шпангоут бронекорпуса', s, 0.08, 0.035, STL, seg=52, parent=ga1)
# продольные пояса по стыкам бронелистов (по ним листы стягиваются болтами)
for th in (math.radians(25), math.radians(155), math.radians(-25), math.radians(205), math.radians(-90)):
    B.stringer('Продольный пояс бронекорпуса', th, 0.6, ARMEND, STL, parent=ga1, h=0.04, b=0.03, ns=24)
for th in CAB_TH:
    B.stringer('Борт выреза кабин (окантовка)', th, COCK[0], COCK[1], STL, parent=ga1, h=0.05, b=0.035, ns=16)
for th in (math.radians(75), math.radians(105)):
    B.stringer('Продольный пояс капота', th, 0.6, COCK[0], STL, parent=ga1, h=0.035, b=0.025, ns=16)
ga2 = group('Бронеперегородки и полы кабин', (0, 0, 0.45), g_arm)
zfP = 1.86; zfG = 1.90
for s0, s1, zf, nm in ((COCK[0] + 0.02, 4.53, zfP, 'Пол кабины лётчика'), (4.57, ARMEND - 0.02, zfG, 'Пол кабины стрелка')):
    w = B.sec((s0 + s1) / 2)[0] / 2 - 0.05
    plate(nm, [(-s0, w, zf), (-s1, w, zf), (-s1, -w, zf), (-s0, -w, zf)], 0.012, ARM, parent=ga2)
    boxes('Балки пола', [((-(s0 + s1) / 2, yy, zf - 0.04), (s1 - s0, 0.03, 0.07)) for yy in (-0.3, 0.0, 0.3)], STL, parent=ga2)
plate('Противопожарная перегородка', [B.pt(FW + 0.02, a, 0.03) for a in np.linspace(0, 2 * PI, 40, endpoint=False)], 0.01, ARM, normal=(1, 0, 0), parent=ga2)
for s, zt, nm in ((4.50, 3.18, 'Бронеспинка лётчика (две плиты с зазором)'), (ARMEND - 0.04, 2.95, 'Задняя бронеперегородка кабины стрелка')):
    w = B.sec(s)[0] / 2 - 0.04
    for ds in (0.0, 0.06):
        plate(nm, [(-(s + ds), w, zfP + 0.02), (-(s + ds), w * 0.9, zt - 0.1), (-(s + ds), 0, zt), (-(s + ds), -w * 0.9, zt - 0.1), (-(s + ds), -w, zfP + 0.02)],
              0.010, ARM, normal=(1, 0, 0), parent=ga2)
    cyls('Распорные втулки бронеплит', [((-s, yy, zz), (-(s + 0.06), yy, zz), 0.012) for yy in (-0.3, 0.3) for zz in (zfP + 0.3, zfP + 0.8)], STL, parent=ga2)
plate('Бронезаголовник лётчика', [(-4.47, 0.20, 3.05), (-4.47, 0.17, 3.33), (-4.47, -0.17, 3.33), (-4.47, -0.20, 3.05)], 0.02, ARM, normal=(1, 0, 0), parent=ga2)
HS.append(('Бронекорпус', B.pt(2.0, math.radians(200)), 'Стальной бронекорпус — часть силовой схемы: он закрывает двигатель, радиаторы, бензобаки и обе кабины. Листы от 4 до 8 мм стянуты болтами по продольным поясам, верхние листы капота снимаются для обслуживания мотора.'))
HS.append(('Бронеспинка', (-4.5, 0, 2.9), 'За лётчиком стоят две бронеплиты с воздушным зазором и бронезаголовник. Такими же плитами закрыта кабина стрелка сзади.'))

# ================================================================ 02 хвостовая часть
g_tail = group('02 • Хвостовая часть фюзеляжа', (-1.4, 0, 0.25))
ft1 = group('Шпангоуты хвостовой части', (0, 0, 0.2), g_tail); ft2 = group('Стрингеры хвостовой части', (0, 0, -0.2), g_tail)
ft3 = group('Оборудование и проводка управления', (0, 0, 0.5), g_tail)
TFR = list(np.arange(ARMEND + 0.36, 10.85, 0.36))
for i, s in enumerate(TFR):
    strong = abs(s - 8.75) < 0.19 or abs(s - 9.85) < 0.19 or i == 0
    B.ring(f'Шпангоут {i+1}' + (' (усиленный)' if strong else ''), float(s), 0.07 if strong else 0.035, 0.03 if strong else 0.016, FR, seg=48, parent=ft1)
for k in range(24):
    th = 2 * PI * k / 24
    B.stringer('Стрингер', th, ARMEND + 0.02, 10.75 if k % 2 == 0 else 9.9, FR, parent=ft2, h=0.022, b=0.016, ns=16)
B.stringer('Лонжерон хвостовой части (верхний)', PI / 2, ARMEND, 10.7, DUR, parent=ft2, h=0.05, b=0.03, ns=18)
for th in (math.radians(-60), math.radians(240)):
    B.stringer('Лонжерон хвостовой части (нижний)', th, ARMEND, 10.4, DUR, parent=ft2, h=0.05, b=0.03, ns=18)
# радиостанция, аккумулятор, кислородные баллоны, проводка управления
box('Радиостанция РСИ-4', (-6.15, 0.10, 2.25), (0.34, 0.26, 0.24), BLK, parent=ft3)
box('Полка радиостанции', (-6.15, 0, 2.11), (0.45, 0.52, 0.02), DUR, parent=ft3)
box('Аккумулятор', (-6.65, -0.12, 2.12), (0.22, 0.18, 0.18), BLK, parent=ft3)
for yy in (0.16, -0.16):
    cyl('Кислородный баллон', (-6.4, yy, 2.0), (-6.95, yy, 2.0), 0.06, CU, seg=14, parent=ft3)
cyls('Тяги управления рулём высоты', [((-3.9, 0.0, 1.70), (-9.0, 0.0, 2.05), 0.012)], DUR, parent=ft3)
tube('Тросы руля направления', [(-3.7, 0.12, 1.75), (-6.0, 0.13, 1.95), (-9.6, 0.05, 2.25)], 0.004, STL, seg=5, parent=ft3)
tube('Тросы руля направления', [(-3.7, -0.12, 1.75), (-6.0, -0.13, 1.95), (-9.6, -0.05, 2.25)], 0.004, STL, seg=5, parent=ft3)
cyls('Качалки управления', [((-x, -0.06, 1.88), (-x, 0.06, 1.88), 0.03) for x in (6.2, 8.0)], STL, parent=ft3)
HS.append(('Хвостовая часть фюзеляжа', B.pt(7.8, math.radians(30)), 'За бронекорпусом фюзеляж дюралевый: шпангоуты, стрингеры, лонжероны и работающая обшивка. Здесь стоят радиостанция, аккумулятор и кислородные баллоны, к оперению идут тяги и тросы управления.'))

# ================================================================ 09 двигатель АМ-42 и винт
g_eng = group('09 • Двигатель АМ-42 и винт', (1.6, 0, 0))
ge = group('Двигатель АМ-42', (0, 0, 0.35), g_eng)
S0E, S1E = 1.00, 2.42                   # блок цилиндров
BANK = math.radians(30)                 # развал 60°
def bank_pt(sg, r, off=0.0):
    """Точка в плоскости блока: r — расстояние от оси вала вдоль блока, off — поперёк."""
    d = np.array([sg * math.sin(BANK), math.cos(BANK)]); n = np.array([sg * math.cos(BANK), -math.sin(BANK)])
    q = np.array([0, ZA - 0.02]) + d * r + n * off
    return float(q[0]), float(q[1])
revolve('Картер редуктора', [(0.55, 0.11), (0.60, 0.17), (0.70, 0.24), (0.86, 0.27), (0.98, 0.25), (1.02, 0.20)], (0, ZA), ALU, seg=36, parent=ge, cap0=True, cap1=True)
cyl('Вал винта', (-0.30, 0, ZA), (-0.58, 0, ZA), 0.06, STL, seg=20, parent=ge)
cyls('Шпильки редуктора', [((-0.86, 0.265 * math.cos(a), ZA + 0.265 * math.sin(a)), (-0.90, 0.265 * math.cos(a), ZA + 0.265 * math.sin(a)), 0.01)
                           for a in np.linspace(0, 2 * PI, 16, endpoint=False)], STL, seg=6, parent=ge)
crank = [(0.0, ZA - 0.28), (0.20, ZA - 0.26), (0.26, ZA - 0.10), bank_pt(1, 0.16, 0.11), bank_pt(1, 0.16, -0.11),
         (0.0, ZA + 0.05), bank_pt(-1, 0.16, -0.11), bank_pt(-1, 0.16, 0.11), (-0.26, ZA - 0.10), (-0.20, ZA - 0.26)]
extrude('Верхний картер', crank[::-1], 0.98, 2.46, ALU, parent=ge)
extrude('Нижний картер (поддон)', [(-0.17, ZA - 0.27), (0.17, ZA - 0.27), (0.12, ZA - 0.36), (-0.12, ZA - 0.36)], 1.10, 2.30, ALU, parent=ge)
boxes('Лапы крепления мотора', [((-s, sg * 0.30, ZA - 0.16), (0.10, 0.10, 0.05)) for s in (1.15, 2.25) for sg in (1, -1)], ALU, parent=ge)
PITCH = (S1E - S0E) / 6
for sg, side in ((1, 'левый'), (-1, 'правый')):
    gb = group(f'Блок цилиндров, {side}', (0, sg * 0.25, 0.15), ge)
    blk = [bank_pt(sg, 0.15, 0.13), bank_pt(sg, 0.44, 0.13), bank_pt(sg, 0.44, -0.13), bank_pt(sg, 0.15, -0.13)]
    extrude('Блок цилиндров (рубашка)', blk if sg < 0 else blk[::-1], S0E, S1E, ENG, parent=gb)
    head = [bank_pt(sg, 0.44, 0.14), bank_pt(sg, 0.53, 0.14), bank_pt(sg, 0.53, -0.14), bank_pt(sg, 0.44, -0.14)]
    extrude('Головка блока', head if sg < 0 else head[::-1], S0E - 0.02, S1E + 0.02, ALU, parent=gb)
    cam = [bank_pt(sg, 0.53, 0.12), bank_pt(sg, 0.58, 0.10), bank_pt(sg, 0.60, 0.04), bank_pt(sg, 0.60, -0.04), bank_pt(sg, 0.58, -0.10), bank_pt(sg, 0.53, -0.12)]
    extrude('Крышка распределительных валов', cam if sg < 0 else cam[::-1], S0E, S1E, ALU, parent=gb, smooth=True)
    d = np.array([0, sg * math.sin(BANK), math.cos(BANK)]); n = np.array([0, sg * math.cos(BANK), -math.sin(BANK)])
    for i in range(7):
        s = S0E + 0.01 + i * (PITCH - 0.0033)
        yy, zz = bank_pt(sg, 0.295)
        obox('Фланец гильзы цилиндра', (-s, yy, zz), d, n, (0.30, 0.285, 0.022), ENG, parent=gb)
    plugs = []; studs = []
    for i in range(6):
        s = S0E + (i + 0.5) * PITCH
        for off in (0.15, -0.15):
            y0, z0 = bank_pt(sg, 0.48, off); y1, z1 = bank_pt(sg, 0.48, off * 1.35)
            plugs.append(((-s, y0, z0), (-s, y1, z1), 0.013))
        for ds in (-0.07, 0.07):
            y0, z0 = bank_pt(sg, 0.60, 0.0); y1, z1 = bank_pt(sg, 0.625, 0.0)
            studs.append(((-(s + ds), y0, z0), (-(s + ds), y1, z1), 0.009))
    cyls('Свечи зажигания', plugs, STL, seg=6, parent=gb)
    nuts = []
    for i in range(7):
        s = S0E + i * PITCH
        for off in (0.145, -0.145):
            y0, z0 = bank_pt(sg, 0.45, off); y1, z1 = bank_pt(sg, 0.45, off * 1.12)
            nuts.append(((-s, y0, z0), (-s, y1, z1), 0.011))
    cyls('Гайки шпилек головки', nuts, STL, seg=6, parent=gb, smooth=True)
    cyls('Гайки крышки', studs, STL, seg=6, parent=gb)
    for off in (0.20, -0.20):
        y0, z0 = bank_pt(sg, 0.47, off)
        cyl('Коллектор проводов зажигания', (-(S0E - 0.05), y0, z0), (-(S1E + 0.05), y0, z0), 0.016, WIRE, seg=8, parent=gb)
    # выхлопные патрубки на внешней стороне блока
    for i in range(6):
        s = S0E + (i + 0.5) * PITCH
        y0, z0 = bank_pt(sg, 0.45, 0.14)
        wy = B.sec(s)[0] / 2
        pts = [(-s, y0, z0), (-s - 0.02, y0 + sg * 0.05, z0 - 0.03), (-s - 0.05, sg * (wy - 0.02), z0 - 0.10), (-s - 0.12, sg * (wy + 0.07), z0 - 0.15)]
        tube('Выхлопной патрубок', pts, 0.032, EXH, seg=10, parent=gb)
    # отводящий коллектор охлаждающей жидкости над головкой
    y0, z0 = bank_pt(sg, 0.52, 0.17)
    cyl('Коллектор охлаждающей жидкости', (-(S0E + 0.05), y0, z0), (-(S1E + 0.15), y0, z0), 0.022, CU, seg=10, parent=gb)
    yb_, zb_ = bank_pt(sg, 0.50, 0.135)
    cyls('Отводы от головок', [((-(S0E + (i + 0.5) * PITCH), yb_, zb_), (-(S0E + (i + 0.5) * PITCH), y0, z0), 0.012) for i in range(6)], CU, seg=6, parent=gb)
    # впускной коллектор в развале
    y0, z0 = bank_pt(sg, 0.40, -0.16)
    cyl('Впускной коллектор', (-(S0E - 0.02), y0, z0), (-(S1E + 0.10), y0, z0), 0.045, ALU, seg=14, parent=gb)
    br = []
    for i in range(6):
        s = S0E + (i + 0.5) * PITCH; y1, z1 = bank_pt(sg, 0.47, -0.12)
        br.append(((-s, y0, z0), (-s, y1, z1), 0.025))
    cyls('Патрубки впуска', br, ALU, seg=8, parent=gb)
    tube('Трубопровод от нагнетателя', [(-2.55, 0, ZA + 0.22), (-2.50, y0 * 0.5, z0 + 0.03), (-(S1E + 0.10), y0, z0)], 0.05, ALU, seg=12, parent=gb)
# нагнетатель и агрегаты сзади
gn = group('Нагнетатель и агрегаты', (-0.3, 0, 0.1), ge)
revolve('Корпус нагнетателя', [(2.42, 0.22), (2.47, 0.30), (2.56, 0.31), (2.64, 0.24), (2.68, 0.12)], (0, ZA + 0.02), ALU, seg=36, parent=gn, cap1=True)
tube('Улитка нагнетателя', [(-2.52, 0.30 * math.cos(a), ZA + 0.02 + 0.30 * math.sin(a)) for a in np.linspace(-1.2, 4.0, 14)], 0.05, ALU, seg=10, parent=gn)
box('Карбюратор', (-2.58, 0, ZA - 0.32), (0.22, 0.22, 0.18), ALU, parent=gn)
cyl('Воздухозаборник карбюратора', (-2.58, 0, ZA - 0.42), (-2.45, 0, ZA - 0.55), 0.06, ALU, parent=gn)
for sg in (1, -1):
    cyl('Магнето', (-2.62, sg * 0.20, ZA + 0.32), (-2.40, sg * 0.20, ZA + 0.32), 0.055, BLK, seg=14, parent=gn)
cyl('Генератор', (-2.70, 0.18, ZA - 0.16), (-2.45, 0.18, ZA - 0.16), 0.06, BLK, seg=14, parent=gn)
cyl('Водяной насос', (-1.05, 0, ZA - 0.36), (-0.92, 0, ZA - 0.36), 0.08, ALU, seg=16, parent=gn)
cyl('Масляный насос', (-2.45, -0.14, ZA - 0.30), (-2.62, -0.14, ZA - 0.30), 0.045, ALU, seg=12, parent=gn)
cyl('Бензонасос', (-2.68, -0.18, ZA - 0.12), (-2.50, -0.18, ZA - 0.12), 0.04, ALU, seg=12, parent=gn)
# моторама: две балки по бортам и подкосы к противопожарной перегородке
gr = group('Подмоторная рама', (0, 0, -0.25), g_eng)
for sg in (1, -1):
    yb = sg * 0.33
    extrude('Подмоторная балка', [(yb - 0.03, ZA - 0.12), (yb + 0.03, ZA - 0.12), (yb + 0.03, ZA - 0.20), (yb - 0.03, ZA - 0.20)][::(1 if sg > 0 else -1)], 0.75, FW, STL, parent=gr)
    cyls('Подкосы моторамы', [((-0.95, yb, ZA - 0.20), (-FW, sg * 0.38, ZA - 0.48), 0.022), ((-1.9, yb, ZA - 0.20), (-FW, sg * 0.40, ZA - 0.42), 0.02),
                               ((-1.6, yb, ZA - 0.12), (-FW, sg * 0.30, ZA + 0.35), 0.02)], STL, seg=10, parent=gr)
    cyls('Амортизаторы крепления', [((-s, yb, ZA - 0.12), (-s, yb, ZA - 0.10), 0.04) for s in (1.15, 2.25)], BLK, seg=12, parent=gr)
cyl('Поперечина моторамы', (-0.80, 0.33, ZA - 0.16), (-0.80, -0.33, ZA - 0.16), 0.022, STL, parent=gr)
# винт АВ-5Л
gp = group('Воздушный винт АВ-5Л', (0.9, 0, 0), g_eng)
revolve('Втулка винта', [(0.24, 0.09), (0.30, 0.13), (0.44, 0.15), (0.55, 0.13)], (0, ZA), STL, seg=28, parent=gp, cap0=True, cap1=True)
revolve('Цилиндр механизма шага', [(0.10, 0.04), (0.14, 0.08), (0.24, 0.09)], (0, ZA), ALU, seg=24, parent=gp, cap0=True)
for k in range(3):
    a = math.radians(90 + k * 120)
    u = np.array([0, math.cos(a), math.sin(a)]); v = np.array([0, -math.sin(a), math.cos(a)]); ax = np.array([1.0, 0, 0])
    c0 = np.array([-0.38, 0, ZA])
    cyl('Стакан лопасти', tuple(c0 + u * 0.10), tuple(c0 + u * 0.30), 0.075, STL, seg=18, parent=gp)
    cyl('Противовес', tuple(c0 + u * 0.18 + v * 0.07), tuple(c0 + u * 0.18 + v * 0.20 + ax * 0.06), 0.035, STL, seg=12, parent=gp)
    prof = [(0.26, 0.16, 0.30, 1.25), (0.36, 0.22, 0.20, 1.10), (0.55, 0.27, 0.13, 0.90), (0.8, 0.29, 0.10, 0.72), (1.1, 0.28, 0.085, 0.58),
            (1.4, 0.25, 0.075, 0.48), (1.62, 0.20, 0.07, 0.42), (1.75, 0.13, 0.07, 0.38), (1.80, 0.05, 0.08, 0.36)]
    loft_blade('Лопасть', c0, u, v, ax, prof, PROP, parent=gp)
HS.append(('Двигатель АМ-42', (-1.6, 0.45, ZA + 0.35), 'Двенадцатицилиндровый V-образный мотор жидкостного охлаждения АМ-42 с развалом блоков 60°. Взлётная мощность около 2000 л. с. Сзади — приводной центробежный нагнетатель, спереди — редуктор винта, выхлопные патрубки выходят по бортам капота.'))
HS.append(('Воздушный винт', (0.0, 0, ZA + 1.4), 'Трёхлопастный винт изменяемого шага АВ-5Л диаметром около 3,6 м. Механизм шага во втулке закрыт коком.'))

# ================================================================ 10 радиаторы, баки
g_sys = group('10 • Радиаторы, бензобаки и маслобак', (0.3, 0, -0.9))
gw = group('Водяной радиатор с каналами', (0, 0, -0.2), g_sys)
SR = 3.08; ZR = 1.71
box('Рамка водяного радиатора', (-SR, 0, ZR), (0.24, 0.66, 0.34), RADF, parent=gw)
box('Соты водяного радиатора', (-SR + 0.125, 0, ZR), (0.01, 0.60, 0.29), RAD, parent=gw)
box('Соты водяного радиатора', (-SR - 0.125, 0, ZR), (0.01, 0.60, 0.29), RAD, parent=gw)
boxes('Трубки радиатора', [((-SR - 0.128, yy, ZR), (0.012, 0.006, 0.29)) for yy in np.linspace(-0.29, 0.29, 24)]
      + [((-SR + 0.128, yy, ZR), (0.012, 0.006, 0.29)) for yy in np.linspace(-0.29, 0.29, 24)], RADF, parent=gw)
for sg in (1, -1):
    revolve('Канал воздухозаборника радиатора', [(2.70, 0.105), (2.80, 0.11), (2.90, 0.12), (2.96, 0.14)],
            lambda s, sg=sg: (sg * float(np.interp(s, [2.7, 2.96], [0.66, 0.22])), float(np.interp(s, [2.7, 2.96], [1.78, ZR]))), DARK, seg=18, parent=gw)
    revolve('Обечайка воздухозаборника', [(2.66, 0.10), (2.70, 0.115), (2.73, 0.112)], (sg * 0.66, 1.78), DUR, seg=18, parent=gw)
plate('Канал выхода воздуха', [(-3.20, 0.30, 1.86), (-3.38, 0.30, 1.50), (-3.38, -0.30, 1.50), (-3.20, -0.30, 1.86)], 0.01, DARK, normal=(0.9, 0, 0.45), parent=gw)
plate('Заслонка выхода воздуха (приоткрыта)', [(-3.22, 0.30, 1.44), (-3.48, 0.30, 1.32), (-3.48, -0.30, 1.32), (-3.22, -0.30, 1.44)], 0.012, ARM, normal=(0.4, 0, 1), parent=gw)
cyl('Цилиндр управления заслонкой', (-3.25, 0.25, 1.62), (-3.42, 0.25, 1.40), 0.018, STL, parent=gw)
tube('Трубопровод охлаждающей жидкости', [(-2.30, 0.20, ZA + 0.45), (-2.70, 0.28, 2.40), (-2.92, 0.34, 2.05), (-2.98, 0.30, 1.85)], 0.035, CU, parent=gw)
tube('Трубопровод охлаждающей жидкости', [(-2.98, -0.30, 1.58), (-2.80, -0.30, 1.62), (-1.6, -0.10, ZA - 0.40), (-1.05, 0, ZA - 0.36)], 0.035, CU, parent=gw)
go = group('Масляный радиатор и маслобак', (0, 0, 0.2), g_sys)
SO = 0.92; ZO = 1.79
box('Масляный радиатор', (-SO, 0, ZO), (0.12, 0.40, 0.14), RADF, parent=go)
boxes('Соты масляного радиатора', [((-SO + 0.062, yy, ZO), (0.006, 0.010, 0.12)) for yy in np.linspace(-0.18, 0.18, 14)], RAD, parent=go)
plate('Воздухозаборник масляного радиатора', [(-0.70, 0.17, 1.72), (-0.84, 0.20, 1.72), (-0.84, -0.20, 1.72), (-0.70, -0.17, 1.72)], 0.01, DARK, parent=go)
revolve('Маслобак', [(2.84, 0.06), (2.88, 0.12), (3.00, 0.14), (3.26, 0.14), (3.38, 0.11), (3.42, 0.05)], (0, 2.02), OILT, seg=24, parent=go, cap0=True, cap1=True)
cyl('Горловина маслобака', (-3.1, 0, 2.15), (-3.1, 0, 2.22), 0.03, STL, parent=go)
tube('Маслопровод', [(-2.84, 0, 2.02), (-2.65, -0.12, 1.85), (-2.50, -0.14, ZA - 0.30)], 0.02, CU, parent=go)
tube('Маслопровод к радиатору', [(-2.3, -0.12, ZA - 0.33), (-1.4, -0.12, 1.80), (-SO - 0.06, -0.12, ZO)], 0.02, CU, parent=go)
gf = group('Бензобаки', (0, 0, 0.55), g_sys)
Bt = Body([(2.82, 0.86, 0.48, 2.50), (3.12, 0.92, 0.52, 2.52), (3.42, 0.90, 0.50, 2.52)], p=2.6)
Bt.patch('Верхний бензобак', 2.82, 3.42, 0, 2 * PI, TANK, ns=8, nt=36, parent=gf)
for s in (2.95, 3.28): Bt.ring('Лента крепления бака', s, 0.006, 0.03, STL, seg=36, parent=gf)
Bt2 = Body([(3.60, 0.74, 0.26, 1.68), (4.05, 0.80, 0.28, 1.68), (4.45, 0.74, 0.26, 1.68)], p=3)
Bt2.patch('Нижний бензобак', 3.60, 4.45, 0, 2 * PI, TANK, ns=8, nt=36, parent=gf)
for s in (3.8, 4.25): Bt2.ring('Лента крепления бака', s, 0.006, 0.03, STL, seg=36, parent=gf)
Bt3 = Body([(4.72, 0.70, 0.30, 1.70), (5.05, 0.74, 0.32, 1.70), (5.35, 0.66, 0.28, 1.70)], p=3)
Bt3.patch('Задний бензобак', 4.72, 5.35, 0, 2 * PI, TANK, ns=8, nt=36, parent=gf)
tube('Бензопровод', [(-3.6, 0.3, 1.62), (-3.2, 0.36, 1.95), (-2.9, 0.38, 2.20), (-2.68, -0.18, ZA - 0.12)], 0.016, CU, seg=8, parent=gf)
cyl('Заливная горловина', (-3.12, 0, 2.77), (-3.12, 0, 2.84), 0.04, STL, parent=gf)
HS.append(('Радиаторы', (-3.1, 0.66, 1.78), 'Водяной радиатор стоит внутри бронекорпуса за мотором. Воздух входит через заборники в носке центроплана у бортов фюзеляжа и выходит вниз, расход регулирует бронированная заслонка. Масляный радиатор — под редуктором, с заборником снизу.'))
HS.append(('Бензобаки', (-3.12, 0, 2.75), 'Три протектированных бензобака стоят внутри бронекорпуса: над водяным радиатором, под полом кабины лётчика и под кабиной стрелка. Маслобак — за противопожарной перегородкой.'))

# ================================================================ 03 кабина лётчика
g_cab = group('03 • Кабина лётчика', (0.2, 0, 1.4))
gc1 = group('Приборная доска и прицел', (0.25, 0, 0.1), g_cab)
SP = 3.60
plate('Приборная доска', [(-SP, 0.34, zfP + 0.52), (-SP, 0.34, zfP + 0.80), (-SP, 0.22, zfP + 0.88), (-SP, -0.22, zfP + 0.88), (-SP, -0.34, zfP + 0.80), (-SP, -0.34, zfP + 0.52)],
      0.03, BLK, normal=(1, 0, 0), parent=gc1)
dials = [(-0.24, 0.73, 0.045), (-0.12, 0.75, 0.05), (0.0, 0.76, 0.05), (0.12, 0.75, 0.05), (0.24, 0.73, 0.045),
         (-0.25, 0.61, 0.04), (-0.14, 0.62, 0.042), (-0.03, 0.62, 0.042), (0.08, 0.62, 0.042), (0.19, 0.62, 0.04), (0.29, 0.60, 0.035), (-0.29, 0.60, 0.035)]
cyls('Корпуса приборов', [((-SP + 0.02, yy, zfP + zz), (-SP + 0.10, yy, zfP + zz), r) for yy, zz, r in dials], BLK, seg=16, parent=gc1)
cyls('Шкалы приборов', [((-SP - 0.016, yy, zfP + zz), (-SP - 0.017, yy, zfP + zz), r * 0.86) for yy, zz, r in dials], DIAL, seg=16, parent=gc1)
cyls('Ободки приборов', [((-SP - 0.015, yy, zfP + zz), (-SP - 0.022, yy, zfP + zz), r) for yy, zz, r in dials], STL, seg=16, parent=gc1)
box('Козырёк приборной доски', (-SP + 0.08, 0, zfP + 0.90), (0.18, 0.56, 0.02), BLK, parent=gc1)
box('Прицел ПБП-1б (корпус)', (-SP + 0.02, 0, zfP + 0.97), (0.20, 0.09, 0.12), BLK, parent=gc1)
plate('Прицел: отражатель', [(-SP - 0.10, 0.05, zfP + 1.03), (-SP - 0.14, 0.05, zfP + 1.14), (-SP - 0.14, -0.05, zfP + 1.14), (-SP - 0.10, -0.05, zfP + 1.03)], 0.004, GL, normal=(1, 0, 0.35), parent=gc1)
cyl('Прицел: коллиматор', (-SP - 0.08, 0, zfP + 0.97), (-SP + 0.12, 0, zfP + 0.97), 0.03, BLK, parent=gc1)
gc2 = group('Органы управления', (0, 0, 0.25), g_cab)
cyl('Ручка управления', (-3.98, 0, zfP + 0.06), (-3.92, 0, zfP + 0.55), 0.020, BLK, seg=12, parent=gc2)
box('Рукоятка с гашетками', (-3.91, 0, zfP + 0.62), (0.05, 0.06, 0.14), LEATH, parent=gc2)
cyl('Тормозной рычаг', (-3.90, 0.035, zfP + 0.62), (-3.86, 0.06, zfP + 0.56), 0.006, STL, seg=6, parent=gc2)
cyl('Карданный узел ручки', (-3.99, -0.06, zfP + 0.05), (-3.99, 0.06, zfP + 0.05), 0.035, STL, seg=12, parent=gc2)
for sg in (1, -1):
    cyl('Рычаг педали', (-3.64, sg * 0.15, zfP + 0.02), (-3.70, sg * 0.15, zfP + 0.26), 0.014, STL, parent=gc2)
    box('Педаль', (-3.68, sg * 0.15, zfP + 0.22), (0.04, 0.10, 0.12), STL, parent=gc2)
cyl('Ось педалей', (-3.62, -0.22, zfP + 0.03), (-3.62, 0.22, zfP + 0.03), 0.018, STL, parent=gc2)
box('Сектор газа', (-4.0, 0.43, zfP + 0.42), (0.28, 0.06, 0.08), BLK, parent=gc2)
cyls('Рычаги газа и шага винта', [((-4.02, 0.41, zfP + 0.46), (-3.94, 0.40, zfP + 0.58), 0.009), ((-4.08, 0.44, zfP + 0.46), (-4.00, 0.44, zfP + 0.56), 0.008)], STL, parent=gc2)
cyl('Штурвальчик триммера', (-4.18, 0.44, zfP + 0.36), (-4.18, 0.47, zfP + 0.36), 0.06, BLK, seg=16, parent=gc2)
box('Пульт сбрасывания бомб', (-4.05, -0.42, zfP + 0.44), (0.36, 0.08, 0.08), BLK, parent=gc2)
box('Щиток электрооборудования', (-4.25, -0.44, zfP + 0.58), (0.25, 0.04, 0.18), BLK, parent=gc2)
box('Кислородный прибор', (-4.30, -0.43, zfP + 0.40), (0.14, 0.06, 0.12), BLK, parent=gc2)
cyl('Шланг маски', (-4.30, -0.40, zfP + 0.40), (-4.32, -0.20, zfP + 0.55), 0.012, BLK, seg=8, parent=gc2)
box('Пульт радиостанции', (-4.35, 0.44, zfP + 0.60), (0.18, 0.05, 0.12), BLK, parent=gc2)
cyls('Кнопки и тумблеры', [((-4.27 - 0.04 * i, -0.415, zfP + 0.60 + 0.04 * j), (-4.27 - 0.04 * i, -0.395, zfP + 0.60 + 0.04 * j), 0.006) for i in range(5) for j in range(3)], STL, seg=6, parent=gc2)
gc3 = group('Сиденье лётчика', (-0.15, 0, 0.35), g_cab)
box('Чашка сиденья', (-4.25, 0, zfP + 0.25), (0.42, 0.44, 0.04), SEAT, parent=gc3)
for sg in (1, -1): box('Боковина чашки', (-4.25, sg * 0.22, zfP + 0.32), (0.42, 0.02, 0.16), SEAT, parent=gc3)
box('Парашют (подушка)', (-4.24, 0, zfP + 0.32), (0.38, 0.38, 0.10), LEATH, parent=gc3)
plate('Спинка', [(-4.42, 0.21, zfP + 0.28), (-4.46, 0.21, zfP + 0.85), (-4.46, -0.21, zfP + 0.85), (-4.42, -0.21, zfP + 0.28)], 0.03, SEAT, normal=(1, 0, 0), parent=gc3)
cyls('Кронштейны сиденья', [((-4.10, sg * 0.18, zfP + 0.0), (-4.12, sg * 0.18, zfP + 0.24), 0.015) for sg in (1, -1)] +
     [((-4.40, sg * 0.18, zfP + 0.0), (-4.42, sg * 0.18, zfP + 0.24), 0.015) for sg in (1, -1)], STL, parent=gc3)
boxes('Плечевые ремни', [((-4.40, sg * 0.10, zfP + 0.62), (0.02, 0.05, 0.45)) for sg in (1, -1)], LEATH, parent=gc3)
HS.append(('Кабина лётчика', (-4.0, 0, zfP + 1.0), 'Кабина лётчика бронированная: пол, борта и спинка из стали, впереди — плоское бронестекло толщиной 64 мм. Перед лётчиком прицел ПБП-1б и приборная доска, слева — сектор газа, справа — пульт сбрасывания бомб.'))

# ================================================================ 04 кабина стрелка и турель
g_gun = group('04 • Кабина стрелка и турель ВУ-8', (-0.2, 0, 1.4))
box('Сиденье-ремень стрелка', (-4.95, 0, zfG + 0.42), (0.20, 0.70, 0.015), LEATH, parent=g_gun)
cyls('Крепление ремня', [((-4.95, sg * 0.36, zfG + 0.42), (-4.95, sg * 0.40, zfG + 0.60), 0.01) for sg in (1, -1)], STL, parent=g_gun)
boxes('Подножки стрелка', [((-4.75, sg * 0.18, zfG + 0.05), (0.18, 0.10, 0.02)) for sg in (1, -1)], STL, parent=g_gun)
ZT = 2.90; ST = 5.12
gt_ = group('Турель ВУ-8', (0, 0, 0.35), g_gun)
annulus('Погон турели ВУ-8', (-ST, 0, ZT), 0.36, 0.45, 0.05, STL, parent=gt_)
annulus('Подвижное кольцо турели', (-ST, 0, ZT + 0.04), 0.33, 0.41, 0.025, DUR, parent=gt_)
cyls('Ролики погона', [((-ST + 0.40 * math.cos(a), 0.40 * math.sin(a), ZT - 0.04), (-ST + 0.40 * math.cos(a), 0.40 * math.sin(a), ZT - 0.01), 0.02) for a in np.linspace(0, 2 * PI, 8, endpoint=False)], STL, parent=gt_)
box('Поворотная платформа турели', (-ST - 0.1, 0, ZT + 0.055), (0.30, 0.26, 0.02), DUR, parent=gt_)
for sg in (1, -1):
    cyl('Стойка вертлюга', (-ST - 0.05, sg * 0.10, ZT + 0.05), (-ST - 0.20, sg * 0.09, ZT + 0.22), 0.02, STL, parent=gt_)
cyl('Ось качания пулемёта', (-ST - 0.22, -0.10, ZT + 0.22), (-ST - 0.22, 0.10, ZT + 0.22), 0.02, STL, parent=gt_)
EL = math.radians(14); dg = np.array([-math.cos(EL), 0, math.sin(EL)]); pg = np.array([-ST - 0.22, 0, ZT + 0.26])
obox('Пулемёт УБТ (короб)', tuple(pg + dg * 0.12), dg, (0, 1, 0), (0.62, 0.09, 0.11), GUN, parent=gt_)
cyl('Ствол УБТ 12,7 мм', tuple(pg + dg * 0.42), tuple(pg + dg * 1.30), 0.017, GUN, seg=12, parent=gt_)
cyl('Дульный тормоз', tuple(pg + dg * 1.28), tuple(pg + dg * 1.38), 0.028, GUN, seg=12, parent=gt_)
cyl('Кожух ствола', tuple(pg + dg * 0.42), tuple(pg + dg * 0.80), 0.026, GUN, seg=12, parent=gt_)
cyls('Рукоятки', [(tuple(pg - dg * 0.20 + np.array([0, sg * 0.05, -0.02])), tuple(pg - dg * 0.20 + np.array([0, sg * 0.12, -0.10])), 0.015) for sg in (1, -1)], BLK, parent=gt_)
ring = [tuple(pg + dg * 0.70 + np.array([0, 0.07 * math.cos(a), 0.11 + 0.07 * math.sin(a)])) for a in np.linspace(0, 2 * PI, 20, endpoint=False)]
tube('Кольцевой прицел', ring + [ring[0]], 0.004, STL, seg=5, parent=gt_)
cyl('Стойка прицела', tuple(pg + dg * 0.70 + np.array([0, 0, 0.04])), tuple(pg + dg * 0.70 + np.array([0, 0, 0.11])), 0.006, STL, parent=gt_)
box('Патронный ящик УБТ', (-ST + 0.10, 0.30, ZT - 0.20), (0.25, 0.14, 0.24), AMMO, parent=gt_)
tube('Рукав подачи ленты', [(-ST + 0.10, 0.30, ZT - 0.07), (-ST - 0.05, 0.22, ZT + 0.15), (-ST - 0.25, 0.05, ZT + 0.30)], 0.025, BELT, seg=8, parent=gt_)
box('Гильзоотвод', (-ST - 0.30, -0.06, ZT + 0.10), (0.08, 0.05, 0.20), DUR, parent=gt_)
HS.append(('Кабина стрелка', (-5.6, 0, 3.25), 'Стрелок сидит на ремне спиной к лётчику и защищает заднюю полусферу из крупнокалиберного пулемёта УБТ на турели ВУ-8. Патронный ящик на 150 патронов — справа, лента идёт к пулемёту по гибкому рукаву.'))

# ================================================================ 05 фонарь
g_can = group('05 • Фонарь кабин', (0.1, 0, 1.9))
zb = 2.86
CANT = [(3.46, 0.40, 2.93), (3.70, 0.66, 3.17), (4.1, 0.74, 3.27), (4.6, 0.76, 3.28), (5.1, 0.72, 3.22), (5.50, 0.56, 3.00)]
Bc = Body([(s, w, 2 * (t - zb) + 0.02, zb) for s, w, t in CANT], p=2.6)
Bc.patch('Козырёк фонаря', COCK[0], 3.72, 0, PI, GL, ns=8, nt=28, parent=g_can)
plate('Лобовое бронестекло 64 мм', [Bc.pt(3.60, th, 0.03) for th in np.linspace(0.55, PI - 0.55, 9)] + [Bc.pt(3.50, PI - 0.55, 0.03), Bc.pt(3.50, 0.55, 0.03)],
      0.04, BGL, normal=(0.7, 0, 0.7), parent=g_can)
sl = group('Сдвижная часть фонаря лётчика', (-0.3, 0, 0.2), g_can)
Bc.patch('Остекление сдвижной части', 3.74, 4.58, 0, PI, GL, ns=14, nt=28, parent=sl)
for th in (0.04, PI / 2, PI - 0.04, 0.55, PI - 0.55):
    Bc.stringer('Продольный переплёт', th, 3.74, 4.57, STL, parent=sl, h=0.02, b=0.022, ns=8)
gl2 = group('Фонарь стрелка', (0, 0, 0.3), g_can)
Bc.patch('Остекление кабины стрелка', 4.60, 5.48, 0, PI, GL, ns=14, nt=28, parent=gl2)
for th in (0.04, PI / 2, PI - 0.04):
    Bc.stringer('Продольный переплёт', th, 4.60, 5.48, STL, parent=gl2, h=0.02, b=0.022, ns=8)
for th in (0.04, PI - 0.04, 0.55, PI - 0.55):
    Bc.stringer('Переплёт козырька', th, 3.47, 3.72, STL, parent=g_can, h=0.02, b=0.022, ns=5)
for s, par in ((3.47, g_can), (3.72, g_can), (3.75, sl), (4.02, sl), (4.30, sl), (4.57, sl), (4.61, gl2), (4.85, gl2), (5.10, gl2), (5.47, gl2)):
    Bc.ring('Переплёт фонаря', s, 0.035, 0.03, STL, th0=0.03, th1=PI - 0.03, seg=28, parent=par)
for sg in (1, -1):
    box('Направляющая сдвижной части', (-4.3, sg * 0.36, zb + 0.02), (1.1, 0.03, 0.03), STL, parent=g_can)
mast = (-3.32, 0, 2.90)
cyl('Мачта антенны', mast, (-3.42, 0, 3.92), 0.018, STL, r2=0.008, parent=g_can)
cyl('Антенный канатик', (-3.42, 0, 3.90), (-9.62, 0, 4.12), 0.0035, BLK, seg=5, parent=g_can)
HS.append(('Фонарь', Bc.pt(4.4, PI / 2), 'Общий фонарь двух кабин: козырёк с лобовым бронестеклом, сдвижная назад часть над лётчиком и остекление стрелка. Перед козырьком — мачта антенны радиостанции.'))

# ================================================================ крыло
ZW = 1.80; DIH = 0.105; UK = 2.30
def wz(y): return ZW + max(y - UK, 0) * DIH
def wst(y, le, te, t): return (y, le, te - le, wz(y), t)
WING = [wst(0.50, 2.77, 5.86, 0.18), wst(1.0, 2.77, 5.86, 0.18), wst(2.0, 2.80, 5.53, 0.165), wst(UK, 2.84, 5.45, 0.16), wst(3.0, 2.96, 5.28, 0.15),
        wst(4.0, 3.09, 5.04, 0.135), wst(5.0, 3.25, 4.79, 0.12), wst(6.0, 3.40, 4.53, 0.11), wst(6.5, 3.56, 4.32, 0.10), wst(6.7, 3.85, 4.15, 0.09)]
FLAPS = ((0.58, 1.17), (1.70, 4.20)); AIL = (4.25, 6.45); XH = 0.72
YG = 1.43                                     # ось обтекателя и колеса основной опоры
RIBS = [0.575, 0.875, 1.175, 1.70, 2.0, UK, 2.6, 2.9, 3.2, 3.5, 3.8, 4.1, 4.4, 4.7, 5.0, 5.3, 5.6, 5.9, 6.2, 6.5]
BAYS = ((0.59, 0.86), (0.89, 1.16))
WS = {}
def wing_under(S):
    return lambda c: c[2] - S.st(abs(c[1]))[2] + 0.002
for side, nm in ((1, 'левое'), (-1, 'правое')):
    W = Surf(WING, side=side); WS[side] = W
    g = group(f'0{6 if side > 0 else 7} • Крыло {nm}', (0, side * 1.6, 0.1))
    gs = group('Лонжероны, нервюры и стрингеры', (0, 0, 0), g)
    W.spar('Передний лонжерон', 0.20, 0.5, 6.6, STL, flange=0.07, parent=gs)
    W.spar('Задний лонжерон', 0.62, 0.5, 6.6, FR, flange=0.06, parent=gs)
    W.spar('Вспомогательный лонжерон (стенка закрылка и элерона)', 0.71, 0.5, 6.5, FR, flange=0.03, web=0.005, parent=gs)
    for u in RIBS:
        rb = W.rib('Нервюра', u, 0.0 if u > UK else 0.02, 0.71, FR, parent=gs, nx=14)
        rib_holes(W, u, (0.09, 0.31, 0.41, 0.51), 'Отверстия облегчения нервюры', rb)
    for u in (0.52, UK): W.rib('Стыковая нервюра', u, 0.0, 0.72, STL, thick=0.03, parent=gs, nx=14)
    for xc in (0.08, 0.32, 0.45, 0.54):
        for f in (1, -1): wing_stringer(W, 'Стрингер крыла', xc, f, 0.55, 6.45, FR, gs)
    # стыковые узлы центроплана и консоли
    items = []
    for xc in (0.20, 0.62):
        for f in (1, -1):
            p = np.array(W.pt(UK, xc, f, 0.03)); items.append((tuple(p + np.array([0, -0.06 * side, 0])), tuple(p + np.array([0, 0.06 * side, 0])), 0.025))
    cyls('Стыковые узлы консоли', items, STL, seg=10, parent=gs)
    gm = group('Элерон и щитки', (-0.35, side * 0.35, 0), g)
    ail = W.solid('Элерон', AIL[0] + 0.01, AIL[1], XH + 0.005, 0.995, CG, parent=gm, nx=10); apply_camo(ail, wing_under(W))
    tab = W.solid('Триммер элерона', AIL[0] + 0.25, AIL[0] + 0.85, 0.93, 0.995, CG, parent=ail, nx=6); apply_camo(tab, wing_under(W))
    for u in np.linspace(AIL[0] + 0.15, AIL[1] - 0.15, 4):
        p = np.array(W.pt(u, XH, -1, 0.0))
        cyl('Кронштейн подвески элерона', tuple(p + np.array([0.04, 0, 0])), tuple(p + np.array([-0.04, 0, -0.04])), 0.012, STL, parent=gm)
    for u0, u1 in FLAPS:
        fl = W.solid('Посадочный щиток', u0 + 0.01, u1 - 0.01, XH + 0.005, 0.99, CB, parent=gm, nx=8)
        apply_camo(fl, wing_under(W))
        cyl('Цилиндр выпуска щитка', W.pt(u0 + 0.2, 0.66, -1, 0.04), W.pt(u0 + 0.2, 0.76, -1, 0.02), 0.015, STL, parent=gm)
    # проводка управления элероном и щитками
    pa = [W.pt(u, 0.66, -1, 0.05) for u in (0.6, 2.0, 3.5, AIL[0] + 0.3)]
    tube('Тяга управления элероном', pa, 0.009, DUR, seg=6, parent=gm)
    cyls('Направляющие ролики тяги', [(W.pt(u, 0.655, -1, 0.04), W.pt(u, 0.665, -1, 0.04), 0.02) for u in (1.2, 2.6, 3.9)], STL, seg=10, parent=gm)
    tube('Трубопровод выпуска щитков', [W.pt(u, 0.60, -1, 0.04) for u in (0.55, 1.5, 2.8, 4.0)], 0.006, CU, seg=6, parent=gm)
    # навигационный огонь на законцовке
    tip = np.array(W.pt(6.68, 0.25, 1))
    cyl('Аэронавигационный огонь', tuple(tip + np.array([0.04, 0, 0])), tuple(tip + np.array([-0.08, side * 0.02, 0])), 0.022, NAVR if side > 0 else NAVG, seg=10, parent=g)
    # бомбоотсеки центроплана
    gb = group('Бомбоотсеки центроплана', (0, 0, -0.45), g)
    for u0, u1 in BAYS:
        lo = W.st((u0 + u1) / 2); x0 = -(lo[0] + 0.24 * lo[1]); x1 = -(lo[0] + 0.58 * lo[1]); zz = lo[2]; ym = side * (u0 + u1) / 2
        hh = 0.34
        plates = [((x0, ym, zz), (0.012, u1 - u0, hh)), ((x1, ym, zz), (0.012, u1 - u0, hh)),
                  (((x0 + x1) / 2, side * u0, zz), (abs(x1 - x0), 0.012, hh)), (((x0 + x1) / 2, side * u1, zz), (abs(x1 - x0), 0.012, hh))]
        boxes('Стенки бомбоотсека', plates, FR, parent=gb)
        box('Балка бомбодержателя', ((x0 + x1) / 2, ym, zz + 0.12), (abs(x1 - x0) - 0.05, 0.04, 0.03), STL, parent=gb)
        xb0 = x0 - 0.04; zb_ = zz - 0.02
        revolve('Бомба ФАБ-100', [(0, 0.02), (0.08, 0.09), (0.22, 0.13), (0.55, 0.13), (0.75, 0.10), (0.90, 0.05)],
                (ym, zb_), BOMB, seg=16, parent=gb, cap0=True, cap1=True).location.x = xb0
        for k in range(4):
            a = PI / 4 + k * PI / 2
            plate('Стабилизатор бомбы', [(xb0 - 0.80, ym, zb_), (xb0 - 0.98, ym + 0.12 * math.cos(a), zb_ + 0.12 * math.sin(a)),
                                          (xb0 - 1.02, ym + 0.12 * math.cos(a), zb_ + 0.12 * math.sin(a)), (xb0 - 1.02, ym, zb_)], 0.004, BOMB,
                  normal=(0, -math.sin(a), math.cos(a)), parent=gb)
        cyl('Взрыватель', (xb0 + 0.02, ym, zb_), (xb0 + 0.06, ym, zb_), 0.015, STL, parent=gb)
    # вооружение в консоли
    ga = group('Пушка ВЯ-23 и пулемёт ШКАС', (0.7, 0, -0.25), g)
    for u, ua, nm2, L, r, bl, ammo in ((2.13, 2.45, 'Пушка ВЯ-23', 0.55, 0.030, (1.05, 0.13, 0.15), (0.70, 0.24, 0.16)),
                                    (2.75, 3.05, 'Пулемёт ШКАС', 0.06, 0.012, (0.62, 0.07, 0.09), (0.45, 0.20, 0.12))):
        lo = W.st(u); xb = -(lo[0] + 0.42 * lo[1]); z0 = lo[2] - 0.01; y = side * u
        box(nm2 + ' (короб)', (xb, y, z0), bl, GUN, parent=ga)
        xe = -(lo[0] - L)
        cyl('Ствол: ' + nm2, (xb + bl[0] / 2, y, z0), (xe, y, z0), r, GUN, seg=12, parent=ga)
        if r > 0.02:
            cyl('Дульный тормоз ВЯ-23', (xe - 0.12, y, z0), (xe, y, z0), 0.042, GUN, seg=12, parent=ga)
            cyl('Кожух ствола', (xb + bl[0] / 2, y, z0), (xb + bl[0] / 2 + 0.6, y, z0), 0.045, GUN, seg=12, parent=ga)
        cyl('Труба ствола в носке крыла', (-lo[0] + 0.06, y, z0), (-lo[0] - 0.30, y, z0), r + 0.014, DUR, seg=12, parent=ga)
        boxes('Лафет', [((xb + dx, y, z0 - bl[2] / 2 - 0.02), (0.06, bl[1] + 0.08, 0.03)) for dx in (-0.3, 0.3)], STL, parent=ga)
        loa = W.st(ua); xa = -(loa[0] + 0.45 * loa[1]); ya = side * ua
        box('Патронный ящик', (xa, ya, loa[2] - 0.01), (ammo[0], ammo[1], ammo[2]), AMMO, parent=ga)
        tube('Рукав подачи ленты', [(xa + 0.15, ya, z0 + 0.07), (xb - 0.05, (ya + y) / 2, z0 + 0.08), (xb + 0.15, y, z0 + 0.06)],
             0.022 if r > 0.02 else 0.014, BELT, seg=8, parent=ga)
    # направляющие РО-82 под консолью
    for u in (3.45, 3.95):
        lo = W.st(u); zl = lo[2] - half_t(0.3, lo[3]) * lo[1] - 0.10; y = side * u
        xs0 = -(lo[0] + 0.05 * lo[1]); xs1 = -(lo[0] + 0.80 * lo[1])
        extrude('Направляющая РО-82', [(y - 0.03, zl - 0.01), (y + 0.03, zl - 0.01), (y + 0.03, zl + 0.01), (y + 0.006, zl + 0.01), (y + 0.006, zl + 0.05), (y - 0.006, zl + 0.05), (y - 0.006, zl + 0.01), (y - 0.03, zl + 0.01)][::(1 if side > 0 else -1)],
                -xs0, -xs1, STL, parent=ga)
        cyls('Стойки направляющей', [((xx, y, zl + 0.05), (xx, y, zl + 0.12), 0.012) for xx in (xs0 - 0.15, xs1 + 0.15)], STL, parent=ga)
        zr = zl - 0.06; xr0 = xs0 - 0.05
        revolve('Реактивный снаряд РС-82', [(0, 0.01), (0.04, 0.03), (0.12, 0.041), (0.70, 0.041), (0.78, 0.035)], (y, zr), RS, seg=14, parent=ga, cap0=True, cap1=True).location.x = xr0
        for k in range(4):
            a = PI / 4 + k * PI / 2
            plate('Стабилизатор РС-82', [(xr0 - 0.60, y, zr), (xr0 - 0.66, y + 0.10 * math.cos(a), zr + 0.10 * math.sin(a)),
                                          (xr0 - 0.80, y + 0.10 * math.cos(a), zr + 0.10 * math.sin(a)), (xr0 - 0.80, y, zr)], 0.003, RS,
                  normal=(0, -math.sin(a), math.cos(a)), parent=ga)
HS.append(('Крыло', WS[1].pt(4.6, 0.4, 1), 'Крыло двухлонжеронное, со стрингерами и нервюрами: центроплан без поперечного V и отъёмные консоли с V около 6°. Консоли крепятся к центроплану стыковыми узлами на поясах лонжеронов.'))
HS.append(('Бомбоотсеки', (-3.9, 1.0, 1.55), 'В центроплане по бокам фюзеляжа — четыре бомбоотсека, по два с каждой стороны. Обычная нагрузка — 400 кг бомб, например четыре ФАБ-100.'))
HS.append(('Пушки и пулемёты', WS[-1].pt(2.3, 0.05, 1), 'В каждой консоли — пушка ВЯ-23 калибра 23 мм и пулемёт ШКАС, патронные ящики стоят рядом в крыле. Под консолями — направляющие для реактивных снарядов РС-82.'))

# ================================================================ 08 оперение
g_emp = group('08 • Оперение', (-1.8, 0, 0.8))
FIN = [(2.55, 8.50, 1.90, 0, 0.10), (3.0, 8.95, 1.45, 0, 0.10), (3.5, 9.25, 1.13, 0, 0.095), (3.9, 9.45, 0.88, 0, 0.09), (4.1, 9.62, 0.62, 0, 0.085), (4.2, 9.80, 0.30, 0, 0.08)]
F = Surf(FIN, vertical=True)
gk = group('Киль', (0, 0, 0.35), g_emp)
F.spar('Лонжерон киля', 0.60, 2.55, 4.1, STL, parent=gk)
F.spar('Передняя стенка киля', 0.15, 2.55, 3.9, FR, flange=0.03, parent=gk)
for u in (2.65, 2.9, 3.15, 3.4, 3.65, 3.9, 4.08):
    rb = F.rib('Нервюра киля', u, 0.02, 0.76, FR, parent=gk); rib_holes(F, u, (0.32, 0.45), 'Отверстия облегчения нервюры', rb)
grn = group('Руль направления', (-0.3, 0, 0), g_emp)
rud = F.solid('Руль направления', 2.62, 4.12, 0.78, 0.995, CG, parent=grn); apply_camo(rud, lambda c: False)
tab = F.solid('Триммер руля направления', 2.75, 3.15, 0.93, 0.995, CG, parent=rud, nx=6); apply_camo(tab, lambda c: False)
for u in (2.8, 3.4, 3.95):
    p = np.array(F.pt(u, 0.78, 1)); cyl('Петля руля', (p[0] + 0.04, -0.02, u), (p[0] - 0.03, -0.02, u), 0.012, STL, parent=grn)
ZS = 2.57
gst = group('Стабилизатор', (0, 0, 0.6), g_emp)
gel = group('Рули высоты', (-0.4, 0, 0.6), g_emp)
STAB = [(0.15, 8.86, 1.24, ZS, 0.10), (1.5, 8.99, 0.96, ZS, 0.09), (2.1, 9.08, 0.77, ZS, 0.085), (2.33, 9.35, 0.32, ZS, 0.08)]
TS = {}
for side in (1, -1):
    S = Surf(STAB, side=side); TS[side] = S
    S.spar('Лонжерон стабилизатора', 0.35, 0.15, 2.2, STL, parent=gst)
    S.spar('Задняя стенка стабилизатора', 0.62, 0.15, 2.2, FR, flange=0.03, parent=gst)
    for u in (0.3, 0.6, 0.9, 1.2, 1.5, 1.8, 2.1):
        rb = S.rib('Нервюра стабилизатора', u, 0.02, 0.62, FR, parent=gst); rib_holes(S, u, (0.2, 0.48), 'Отверстия облегчения нервюры', rb)
    el = S.solid('Руль высоты', 0.25, 2.25, 0.64, 0.995, CG, parent=gel); apply_camo(el, wing_under(S))
    tb = S.solid('Триммер руля высоты', 0.35, 0.95, 0.90, 0.995, CG, parent=el, nx=6); apply_camo(tb, wing_under(S))
HS.append(('Киль и руль направления', F.pt(3.4, 0.45, 1), 'Киль двухлонжеронный, руль направления с весовой балансировкой и триммером.'))
HS.append(('Стабилизатор', TS[1].pt(1.2, 0.5, 1), 'Стабилизатор с рулями высоты стоит на хвостовой части фюзеляжа. На рулях — триммеры, ими лётчик снимает усилия с ручки.'))

# ================================================================ 11 шасси
g_gear = group('11 • Шасси', (0, 0, -1.1))
RW = 0.40; SW = 2.86
for side in (1, -1):
    gm = group('Основная опора ' + ('левая' if side > 0 else 'правая'), (0, side * 0.5, 0), g_gear)
    y = side * YG; ztop = 1.40
    cyl('Цилиндр амортизатора', (-SW - 0.04, y, ztop), (-SW, y, RW + 0.42), 0.065, GEAR, seg=18, parent=gm)
    cyl('Шток амортизатора', (-SW, y, RW + 0.45), (-SW, y, RW + 0.20), 0.045, STL, seg=16, parent=gm)
    box('Траверса вилки', (-SW, y, RW + 0.22), (0.10, 0.36, 0.06), GEAR, parent=gm)
    for sg in (1, -1): box('Щека вилки', (-SW, y + sg * 0.16, RW + 0.10), (0.07, 0.025, 0.26), GEAR, parent=gm)
    cyls('Шлиц-шарнир', [((-SW + 0.06, y, RW + 0.42), (-SW + 0.10, y, RW + 0.32), 0.012), ((-SW + 0.10, y, RW + 0.32), (-SW + 0.05, y, RW + 0.23), 0.012)], STL, parent=gm)
    cyl('Ось колеса', (-SW, y - 0.18, RW), (-SW, y + 0.18, RW), 0.025, STL, parent=gm)
    cyl('Складывающийся подкос', (-SW - 0.02, y, 0.95), (-3.25, y, 1.12), 0.028, GEAR, parent=gm)
    cyl('Складывающийся подкос', (-3.25, y, 1.12), (-3.55, y, ztop - 0.02), 0.028, GEAR, parent=gm)
    cyl('Шарнир подкоса', (-3.25, y - 0.04, 1.12), (-3.25, y + 0.04, 1.12), 0.035, STL, parent=gm)
    cyl('Цилиндр уборки', (-3.0, y + side * 0.06, ztop + 0.05), (-3.5, y + side * 0.06, ztop + 0.12), 0.03, STL, parent=gm)
    tube('Тормозной шланг', [(-SW - 0.07, y, ztop), (-SW - 0.07, y + side * 0.02, RW + 0.45), (-SW - 0.04, y - side * 0.12, RW + 0.18), (-SW, y - side * 0.12, RW + 0.05)], 0.007, BLK, seg=6, parent=gm)
    wheel('Колесо основной опоры 800×260', (-SW, y, RW), RW, 0.24, TYRE, HUB, parent=gm)
    cyl('Тормозной барабан', (-SW, y - side * 0.13, RW), (-SW, y - side * 0.08, RW), 0.17, STL, seg=20, parent=gm)
gtw = group('Хвостовое колесо', (-0.3, 0, -0.2), g_gear)
cyl('Стойка хвостового колеса', (-9.05, 0, 1.95), (-9.22, 0, 1.62), 0.035, GEAR, parent=gtw)
cyl('Амортизатор хвостовой опоры', (-8.80, 0, 2.05), (-9.12, 0, 1.75), 0.025, GEAR, parent=gtw)
for sg in (1, -1): box('Вилка хвостового колеса', (-9.24, sg * 0.07, 1.62), (0.05, 0.02, 0.16), GEAR, parent=gtw)
wheel('Хвостовое колесо', (-9.27, 0, 1.57), 0.17, 0.10, TYRE, HUB, parent=gtw)
for sg in (1, -1):
    plate('Створка ниши хвостового колеса', [(-8.85, sg * 0.10, 1.86), (-9.35, sg * 0.08, 1.93), (-9.35, sg * 0.14, 1.72), (-8.85, sg * 0.16, 1.66)], 0.008, CB, normal=(0, 1, 0), parent=gtw)
HS.append(('Шасси', (-SW, YG, RW + 0.6), 'Основные опоры убираются назад в обтекатели под крылом, колесо при уборке поворачивается на 90° и ложится плашмя. Стойка с масляно-воздушным амортизатором держится складывающимся подкосом. Хвостовое колесо тоже убирается.'))

# ---------------------------------------------------------------- обтекатели шасси (в обшивке) и створки
FAIR = [(2.45, 0.06, 1.66), (2.70, 0.30, 1.42), (3.10, 0.42, 1.29), (3.8, 0.44, 1.25), (4.6, 0.42, 1.30), (5.3, 0.32, 1.44), (5.85, 0.14, 1.62), (6.05, 0.04, 1.72)]
ZFT = 1.86
FB = {s: OBody([(s0, w, ZFT - zb2, (ZFT + zb2) / 2) for s0, w, zb2 in FAIR], s * YG, p=2.2) for s in (1, -1)}
OPEN = (2.72, 3.95); OTH = (math.radians(240), math.radians(300))
for side in (1, -1):
    gff = group('Каркас обтекателя ' + ('левой' if side > 0 else 'правой') + ' опоры', (0, side * 0.3, -0.35), g_gear)
    for s in (2.72, 3.10, 3.95, 4.6, 5.3):
        FB[side].ring('Шпангоут обтекателя', s, 0.03, 0.02, FR, th0=PI, th1=2 * PI, seg=20, parent=gff)
    for th in (OTH[0] - 0.05, OTH[1] + 0.05, math.radians(200), math.radians(340)):
        FB[side].stringer('Стрингер обтекателя', th, 2.6, 5.85, FR, h=0.02, b=0.015, ns=10, parent=gff)
    y = side * YG
    box('Узел крепления стойки', (-2.86, y, 1.52), (0.16, 0.30, 0.12), STL, parent=gff)
    box('Узел крепления подкоса', (-3.55, y, 1.47), (0.12, 0.20, 0.10), STL, parent=gff)
    gd = group('Створки ниши ' + ('левой' if side > 0 else 'правой') + ' опоры', (0, side * 0.3, -0.2), g_gear)
    for th, sg in ((OTH[0], -1), (OTH[1], 1)):
        a = np.array(FB[side].pt(OPEN[0] + 0.05, th)); b = np.array(FB[side].pt(OPEN[1] - 0.05, th))
        out = np.array([0, -0.07 if th < 1.5 * PI else 0.07, -0.30])
        pts = [tuple(a), tuple(b), tuple(b + out), tuple(a + out)]
        dd = plate('Створка ниши колеса', pts, 0.008, CB, normal=(0, 1, 0.1), parent=gd)

# ================================================================ обшивка
g_skin = group('12 • Обшивка', (0, 0, 0)); g_cut = group('13 • Обшивка разреза', (0, 0, 0))
# бронелисты: (s0, s1, полоса угла, толщина модели, название)
ANG = [('нижний борт левый', math.radians(-25), math.radians(25), 0.011), ('верхний борт левый', math.radians(25), math.radians(75), 0.009),
       ('верх капота', math.radians(75), math.radians(105), 0.006), ('верхний борт правый', math.radians(105), math.radians(155), 0.009),
       ('нижний борт правый', math.radians(155), math.radians(205), 0.011), ('днище правое', math.radians(205), math.radians(270), 0.012),
       ('днище левое', math.radians(270), math.radians(335), 0.012)]
ABANDS = [(0.55, 1.10), (1.10, 1.65), (1.65, 2.20), (2.20, FW), (FW, COCK[0]), (COCK[0], 4.0), (4.0, 4.55), (4.55, 5.0), (5.0, ARMEND)]
THK = {0.006: 4, 0.009: 6, 0.011: 8, 0.012: 8}
k = 0
for s0, s1 in ABANDS:
    for nm, a0, a1, t in ANG:
        cab = COCK[0] <= s0 + 1e-6 and s1 <= COCK[1] + 1e-6
        if cab and nm == 'верх капота': continue
        if cab and nm.startswith('верхний борт левый'): a1 = CAB_TH[0]
        if cab and nm.startswith('верхний борт правый'): a0 = CAB_TH[1]
        k += 1
        p = np.array(B.pt((s0 + s1) / 2, (a0 + a1) / 2)); w, h, zc = B.sec((s0 + s1) / 2)
        v = p - np.array([-(s0 + s1) / 2, 0, zc]); v[0] = 0; v = v / max(np.linalg.norm(v), 1e-6) * 0.45
        hood = s1 <= FW + 1e-6
        title = ('Бронелист капота' if hood else 'Бронелист') + f' {k}: {nm}, {THK[t]} мм, s {s0:.2f}–{s1:.2f} м'
        for root, cut in ((g_skin, False), (g_cut, True)):
            if cut and (('левый' in nm) or nm == 'днище левое'): continue
            sh = shell(B, title, s0, s1, a0, a1, t * 1.4, parent=root, explode=v, under=under_body, nt=max(4, int((a1 - a0) * 11) + 2))
            # болты по переднему краю и по продольным кромкам
            pts = [(s0 + 0.03, th) for th in np.linspace(a0 + 0.06, a1 - 0.06, max(2, int((a1 - a0) * w / 2 / 0.11)))]
            pts += [(s, th) for s in np.linspace(s0 + 0.08, s1 - 0.05, max(2, int((s1 - s0) / 0.11))) for th in (a0 + 0.045, a1 - 0.045)]
            bolts_on(B, pts, 'Болты крепления бронелиста', sh)
            if nm.startswith('верхний борт') and 0.55 < s0 < 2.3 and not cut:
                pass
# панели хвостовой части фюзеляжа (дюраль)
TBANDS = [(ARMEND, 6.2), (6.2, 6.9), (6.9, 7.6), (7.6, 8.3), (8.3, 9.0), (9.0, 9.7), (9.7, 10.4), (10.4, 11.0)]
def digits(txt, s_c, zc_, hgt, side, parent):
    """Бортовой номер: штрихи цифр, наложенные на обшивку."""
    G = {'0': [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 0)]], '1': [[(0.5, 0), (0.5, 2)], [(0.2, 1.7), (0.5, 2)]], '2': [[(0, 2), (1, 2), (1, 1), (0, 1), (0, 0), (1, 0)]],
         '3': [[(0, 2), (1, 2), (1, 0), (0, 0)], [(0.2, 1), (1, 1)]], '4': [[(0, 2), (0, 1), (1, 1)], [(0.8, 2), (0.8, 0)]], '5': [[(1, 2), (0, 2), (0, 1), (1, 1), (1, 0), (0, 0)]],
         '7': [[(0, 2), (1, 2), (0.4, 0)]], '6': [[(1, 2), (0, 2), (0, 0), (1, 0), (1, 1), (0, 1)]], '8': [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 0)], [(0, 1), (1, 1)]], '9': [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 1), (1, 1)]]}
    sc = hgt / 2; cw = 1.0 * sc; gapc = 0.55 * sc; wst_ = 0.13 * hgt
    n = len(txt); total = n * cw + (n - 1) * gapc
    V = []; Fc = []
    def surf(s, z):
        w, h, zc = B.sec(s); b = h / 2; q = min(abs((z - zc) / b), 0.999)
        si = math.copysign(q ** (B.p / 2), z - zc); th = math.asin(si)
        if side < 0: th = PI - th
        return B.pt(s, th, -0.007)
    for i, ch in enumerate(txt):
        x0 = -total / 2 + i * (cw + gapc)
        for stroke in G[ch]:
            for (a, b), (c, d) in zip(stroke[:-1], stroke[1:]):
                P0 = np.array([x0 + a * cw, (b - 1) * sc]); P1 = np.array([x0 + c * cw, (d - 1) * sc])
                dv = P1 - P0; L = np.linalg.norm(dv); dv /= L; nv = np.array([-dv[1], dv[0]])
                P0 = P0 - dv * wst_ / 2; P1 = P1 + dv * wst_ / 2
                m = max(2, int(L / 0.05) + 2); base = len(V)
                for t in np.linspace(0, 1, m):
                    for o in (-1, 1):
                        q = P0 + (P1 - P0) * t + nv * o * wst_ / 2
                        sx = s_c + q[0] * (1 if side > 0 else -1)
                        V.append(surf(sx, zc_ + q[1]))
                for j in range(m - 1):
                    a_ = base + 2 * j; f = (a_, a_ + 2, a_ + 3, a_ + 1)
                    Fc.append(f)
                nb = len(V); V += V[base:nb]
                Fc += [tuple(x + nb - base for x in f[::-1]) for f in Fc[-(m - 1):]]
    return mesh('Бортовой номер', V, Fc, WHT, parent, smooth=False)

for s0, s1 in TBANDS:
    for nm, t0, t1 in QUAD:
        k += 1
        p = np.array(B.pt((s0 + s1) / 2, (t0 + t1) / 2)); w, h, zc = B.sec((s0 + s1) / 2)
        v = p - np.array([-(s0 + s1) / 2, 0, zc]); v[0] = 0; v = v / max(np.linalg.norm(v), 1e-6) * 0.45 + np.array([-0.6, 0, 0])
        name = f'Панель обшивки {k}: {nm} сторона, s {s0:.2f}–{s1:.2f} м'
        for root, cut in ((g_skin, False), (g_cut, True)):
            if cut and nm.endswith('левая') and s1 <= 10.4: continue
            pp = B.patch(name, s0, s1, t0, t1, CG, parent=root, explode=v, gap=0.005)
            apply_camo(pp, under_body)
            rr = B.sec(s0)[0] / 2
            rp = [(s0 + 0.02, th) for th in np.linspace(t0 + 0.03, t1 - 0.03, max(3, int((t1 - t0) * rr / 0.07)))]
            rp += [(sx, th) for sx in np.linspace(s0 + 0.08, s1 - 0.04, max(2, int((s1 - s0) / 0.08))) for th in (t0 + 0.03,)]
            rp += [(sx, th) for sx in TFR if s0 + 0.05 < sx < s1 - 0.05 for th in np.linspace(t0 + 0.08, t1 - 0.08, max(2, int((t1 - t0) * rr / 0.09)))]
            bolts_on(B, rp, 'Заклёпки', pp, r=0.0065, lift=0.001, h=0.003, seg=4, material=DUR)
            if s0 == 6.9 and nm.startswith('верх'):
                th = 0.15 if nm == 'верх левая' else PI - 0.15
                c = np.array(B.pt(7.25, th)); n = np.array([0, 1 if th < 1 else -1, 0.12])
                star('Звезда (окантовка)', c, n, (0, 0, 1), 0.36, WHT, parent=pp, lift=0.006)
                star('Звезда', c, n, (0, 0, 1), 0.30, RED, parent=pp, lift=0.010)
            if s0 == 6.2 and nm.startswith('верх'):
                digits('27', 6.55, 2.42, 0.34, 1 if nm == 'верх левая' else -1, pp)
# кок винта (снимается вместе с обшивкой, в разрезе — только правая половина)
def spinner(name, a0, a1, parent):
    prof = spline([(0.08, 0.0), (0.12, 0.09), (0.22, 0.18), (0.36, 0.255), (0.50, 0.29), (0.56, 0.295)], 18)
    seg = 32; aa = np.linspace(a0, a1, seg + 1 if a1 - a0 < 2 * PI - 1e-6 else seg, endpoint=a1 - a0 < 2 * PI - 1e-6)
    m = len(aa); V = [(-s, r * math.cos(a), ZA + r * math.sin(a)) for s, r in prof for a in aa]
    Fq = grid_faces(len(prof), m, closed_m=m == seg)
    o = mesh(name, V, Fq, CB, parent, explode=(1.2, 0, 0)); apply_camo(o, lambda c: False)
    return o
spinner('Кок винта', 0, 2 * PI, g_skin); spinner('Кок винта (правая половина)', PI / 2, 1.5 * PI, g_cut)
# обтекатели шасси
for side in (1, -1):
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and side > 0: continue
        FBs = FB[side]; ex = (0, side * 0.35, -0.5)
        segs = [(FAIR[0][0], OPEN[0], PI, 2 * PI), (OPEN[0], OPEN[1], PI, OTH[0]), (OPEN[0], OPEN[1], OTH[1], 2 * PI), (OPEN[1], FAIR[-1][0], PI, 2 * PI), (5.55, FAIR[-1][0] - 0.01, 0, PI)]
        for s0, s1, a0, a1 in segs:
            pp = FBs.patch('Обтекатель шасси ' + ('левый' if side > 0 else 'правый'), s0, s1, a0, a1, CB, parent=root, explode=ex, gap=0.003, nt=max(4, int((a1 - a0) * 9)))
            apply_camo(pp, lambda c: c[2] - 1.60)

def skin_wing(S, title, spans, x1, cut_faces, tip, nx=22, stars=None, under=None, rivet=None):
    for i, (u0, u1) in enumerate(spans):
        for face in (1, -1):
            fn = ('левая' if face > 0 else 'правая') if S.v else ('верхняя' if face > 0 else 'нижняя')
            ex = np.array([0, face * 0.5, 0.2]) if S.v else S.normal((u0 + u1) / 2, 0.4, face) * 0.5 + np.array([0, S.side * 0.9, 0])
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and face in cut_faces: continue
                p = S.patch(f'{title}, {fn} панель {i+1}', u0, u1, 0.0, x1, face, CG, nx=nx, parent=root, explode=ex, gap=0.004)
                apply_camo(p, under)
                if rivet:
                    rp = [(u, xc, face) for xc in rivet for u in np.linspace(u0 + 0.05, u1 - 0.05, max(2, int((u1 - u0) / 0.09)))]
                    rivets_surf(S, rp, 'Заклёпки', p)
                if tip is not None and i == len(spans) - 1 and tip > u1:
                    q = S.patch(f'{title}, законцовка', u1 - 0.004, tip, 0.0, 0.985, face, CG, nx=16, nu=4, parent=p); apply_camo(q, under)
                if stars and (i, face) in stars:
                    u, xc, R, up = stars[(i, face)]
                    c = np.array(S.pt(u, xc, face)); n = np.array(S.normal(u, xc, face))
                    star('Звезда (окантовка)', c, n, up, R * 1.15, WHT, parent=p, lift=0.005)
                    star('Звезда', c, n, up, R, RED, parent=p, lift=0.009)

WSP = [(0.5, BAYS[0][1]), (BAYS[0][1], BAYS[1][1]), (BAYS[1][1], 1.70), (1.70, UK), (UK, 3.3), (3.3, 4.25), (4.25, 5.4), (5.4, 6.62)]
for side in (1, -1):
    skin_wing(WS[side], f'Обшивка крыла: {"левая" if side > 0 else "правая"} половина', WSP, XH,
              (1,) if side > 0 else (), 6.7, stars={(6, -1): (5.1, 0.36, 0.42, (1, 0, 0))},
              under=wing_under(WS[side]), rivet=(0.20, 0.62))
    skin_wing(TS[side], f'Обшивка стабилизатора: {"левая" if side > 0 else "правая"} половина', [(0.15, 1.2), (1.2, 2.25)], 0.64, (1,) if side > 0 else (), 2.33, nx=16,
              under=wing_under(TS[side]))
skin_wing(F, 'Обшивка киля', [(2.55, 3.3), (3.3, 4.12)], 0.78, (1,), 4.2, nx=20, stars={(0, 1): (2.98, 0.40, 0.27, (0, 0, 1)), (0, -1): (2.98, 0.40, 0.27, (0, 0, 1))},
          under=lambda c: False)
HS.append(('Окраска', B.pt(8.3, math.radians(25)), 'Камуфляж: пятна зелёной и чёрно-зелёной краски сверху и по бортам, голубой низ. Звёзды с белой окантовкой — на фюзеляже, киле и снизу на консолях, бортовой номер белый.'))

tri_report()
finish(OUT, 'il-10', HS, set(), 'il-10')
