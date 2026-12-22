# Douglas A-20G Havoc: штурмовик-бомбардировщик (1943), два звездообразных мотора Wright R-2600-23 Twin Cyclone,
# сплошной нос с шестью пулемётами 12,7 мм, турель Martin 250CE. Конструктивная модель со съёмной обшивкой.
# Обводы сняты с чертежа трёх видов сайта (53,99 px/м): длина с пулемётами ≈15,0 м, размах 18,69 м.
# Расстановка шпангоутов, нервюр и агрегатов учебная.
# Запуск: python3 a20.py -- <папка вывода>
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from jetlib import reset, mat, spline
from structlib import *

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/a20'
os.makedirs(OUT, exist_ok=True)
reset()

# ---------------------------------------------------------------- материалы
OD = [mat('Окраска: оливковый верх', (0.21, 0.22, 0.13), 0.05, 0.72), mat('Окраска: оливковый верх, лист 2', (0.23, 0.24, 0.145), 0.05, 0.74)]
GR = [mat('Окраска: серый низ', (0.34, 0.36, 0.37), 0.05, 0.66), mat('Окраска: серый низ, лист 2', (0.36, 0.38, 0.39), 0.05, 0.66)]
BLUEI = mat('Знак: синий', (0.07, 0.12, 0.33), 0.0, 0.6)
WHI = mat('Знак: белый', (0.88, 0.88, 0.85), 0.0, 0.6)
YEL = mat('Бортовой номер (жёлтый)', (0.85, 0.66, 0.10), 0.0, 0.6)
FR = mat('Силовой набор (грунт)', (0.42, 0.47, 0.28), 0.15, 0.6)
DUR = mat('Дюраль', (0.66, 0.67, 0.69), 0.85, 0.35)
STL = mat('Сталь', (0.42, 0.43, 0.45), 0.9, 0.35)
ENG = mat('Цилиндры (чёрная эмаль)', (0.09, 0.09, 0.10), 0.5, 0.5)
ALU = mat('Картер, головки цилиндров', (0.60, 0.61, 0.62), 0.9, 0.3)
CASE = mat('Картер редуктора (серая эмаль)', (0.40, 0.42, 0.44), 0.5, 0.45)
EXH = mat('Выхлопной коллектор', (0.38, 0.24, 0.15), 0.7, 0.6)
WIRE = mat('Провода зажигания', (0.55, 0.45, 0.30), 0.1, 0.7)
CU = mat('Медные трубки', (0.62, 0.38, 0.22), 0.9, 0.35)
DARK = mat('Ниша, тёмный объём', (0.08, 0.08, 0.09), 0.2, 0.75)
HOLE = mat('Отверстия облегчения', (0.20, 0.22, 0.17), 0.1, 0.8)
CAB = mat('Кабина (зелёный хромат)', (0.30, 0.36, 0.22), 0.1, 0.65)
BLK = mat('Приборная доска', (0.06, 0.06, 0.07), 0.1, 0.5)
DIAL = mat('Шкала прибора', (0.85, 0.85, 0.80), 0.0, 0.4)
GLD = mat('Окно (тёмное стекло)', (0.10, 0.13, 0.15), 0.0, 0.1)
GL = mat('Остекление', (0.55, 0.68, 0.75), 0.0, 0.05, 0.28)
BGL = mat('Бронестекло', (0.45, 0.60, 0.62), 0.0, 0.05, 0.45)
ARM = mat('Бронеплиты', (0.33, 0.34, 0.33), 0.6, 0.5)
TYRE = mat('Шина', (0.05, 0.05, 0.05), 0.0, 0.85)
HUB = mat('Колёсный диск', (0.55, 0.56, 0.58), 0.7, 0.4)
GEAR = mat('Стойки шасси', (0.62, 0.63, 0.65), 0.9, 0.28)
CHROME = mat('Шток амортизатора', (0.85, 0.86, 0.88), 1.0, 0.12)
TANK = mat('Протектированный бак', (0.20, 0.17, 0.14), 0.0, 0.85)
OILT = mat('Маслобак', (0.42, 0.33, 0.18), 0.3, 0.6)
GUN = mat('Пулемёты', (0.12, 0.12, 0.13), 0.85, 0.45)
AMMO = mat('Патронные ящики', (0.34, 0.38, 0.25), 0.2, 0.7)
BELT = mat('Патронная лента', (0.62, 0.50, 0.22), 0.9, 0.35)
BOMB = mat('Авиабомба', (0.30, 0.34, 0.27), 0.2, 0.6)
BOMBY = mat('Маркировка бомбы', (0.80, 0.65, 0.12), 0.0, 0.6)
SEAT = mat('Кресло', (0.22, 0.24, 0.22), 0.3, 0.6)
LEATH = mat('Подушка, ремни', (0.30, 0.22, 0.15), 0.0, 0.8)
PROP = mat('Лопасти винта', (0.07, 0.07, 0.07), 0.3, 0.55)
TIPY = mat('Законцовки лопастей', (0.85, 0.72, 0.10), 0.0, 0.5)
NAVR = mat('Аэронавигационный огонь, красный', (0.8, 0.05, 0.05), 0.0, 0.2)
NAVG = mat('Аэронавигационный огонь, зелёный', (0.05, 0.7, 0.2), 0.0, 0.2)
HS = []
BOXF = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]

# ---------------------------------------------------------------- вспомогательные построители
def boxes(name, items, material, parent=None, explode=None):
    V = []; F = []
    for (cx, cy, cz), (sx, sy, sz) in items:
        b = len(V); sx, sy, sz = sx / 2, sy / 2, sz / 2
        V += [(cx + x, cy + y, cz + z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
        F += [tuple(b + i for i in f) for f in BOXF]
    return mesh(name, V, F, material, parent, smooth=False, explode=explode)

def obox(name, c, ax, ay, size, material, parent=None):
    ax = np.array(ax, float); ax /= np.linalg.norm(ax); ay = np.array(ay, float); ay -= ax * np.dot(ax, ay); ay /= np.linalg.norm(ay)
    az = np.cross(ax, ay); c = np.array(c, float); sx, sy, sz = [v / 2 for v in size]
    V = [tuple(c + ax * x + ay * y + az * z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    return mesh(name, V, BOXF, material, parent, smooth=False)

def cyls(name, items, material, seg=8, parent=None, smooth=False):
    V = []; F = []
    for it in items:
        p1, p2, r = it[:3]; r2 = it[3] if len(it) > 3 else r
        p1 = np.array(p1, float); p2 = np.array(p2, float); d = p2 - p1; d /= np.linalg.norm(d)
        a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0]); u = np.cross(d, a); u /= np.linalg.norm(u); v = np.cross(d, u)
        b = len(V)
        for p, rr in ((p1, r), (p2, r2)):
            for j in range(seg):
                t = 2 * PI * j / seg; V.append(tuple(p + rr * (math.cos(t) * u + math.sin(t) * v)))
        F += [(b + j, b + (j + 1) % seg, b + seg + (j + 1) % seg, b + seg + j) for j in range(seg)]
        F.append(tuple(b + j for j in range(seg))[::-1]); F.append(tuple(b + seg + j for j in range(seg)))
    return mesh(name, V, F, material, parent, smooth=smooth)

def discs(name, items, material, seg=14, parent=None):
    """Кольцевые рёбра: items=[(центр, нормаль, r0, r1, толщина)] одним объектом."""
    V = []; F = []
    for c, n, r0, r1, t in items:
        c = np.array(c, float); n = np.array(n, float); n /= np.linalg.norm(n)
        a = np.array([0, 0, 1.0]) if abs(n[2]) < 0.9 else np.array([1.0, 0, 0]); u = np.cross(n, a); u /= np.linalg.norm(u); v = np.cross(n, u)
        b = len(V)
        for dz in (-t / 2, t / 2):
            for r in (r0, r1):
                for j in range(seg):
                    q = 2 * PI * j / seg; V.append(tuple(c + n * dz + r * (math.cos(q) * u + math.sin(q) * v)))
        q_ = lambda k, j: b + k * seg + j % seg
        for j in range(seg):
            F += [(q_(0, j), q_(1, j), q_(1, j + 1), q_(0, j + 1)), (q_(2, j), q_(2, j + 1), q_(3, j + 1), q_(3, j)),
                  (q_(1, j), q_(3, j), q_(3, j + 1), q_(1, j + 1)), (q_(0, j), q_(0, j + 1), q_(2, j + 1), q_(2, j))]
    return mesh(name, V, F, material, parent, smooth=True)

def tube(name, pts, r, material, seg=10, parent=None, closed=False, explode=None):
    P = np.array(pts, float)
    if len(P) > 2 and not closed:
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        T = np.linspace(0, t[-1], min(max(len(P) * 5, 8), 60))
        P = np.stack([np.interp(T, t, P[:, k]) for k in range(3)], 1)
        for _ in range(2): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    m = len(P); V = []; F = []; prev = None
    for i in range(m):
        d = (P[(i + 1) % m] - P[i - 1]) if closed else (P[min(i + 1, m - 1)] - P[max(i - 1, 0)])
        d = d / np.linalg.norm(d)
        if prev is None:
            a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0]); u = np.cross(d, a)
        else: u = prev - d * np.dot(prev, d)
        u /= np.linalg.norm(u); v = np.cross(d, u); prev = u
        for j in range(seg):
            q = 2 * PI * j / seg; V.append(tuple(P[i] + r * (math.cos(q) * u + math.sin(q) * v)))
    for i in range(m if closed else m - 1):
        i2 = (i + 1) % m
        for j in range(seg):
            j2 = (j + 1) % seg; F.append((i * seg + j, i * seg + j2, i2 * seg + j2, i2 * seg + j))
    if not closed:
        F.append(tuple(range(seg))[::-1]); F.append(tuple((m - 1) * seg + j for j in range(seg)))
    return mesh(name, V, F, material, parent, explode=explode)

def ring_pts(c, r, n=24, ax=0):
    """Окружность вокруг оси X: c=(s, y, z)."""
    s, y, z = c
    return [(-s, y + r * math.cos(a), z + r * math.sin(a)) for a in np.linspace(0, 2 * PI, n, endpoint=False)]

def loft_blade(name, c0, u, v, ax, prof, material, parent=None):
    xs = cos_space(0, 1, 9); loop = [(x, 1) for x in xs[::-1]] + [(x, -1) for x in xs[1:-1]]
    m = len(loop); V = []
    for r, ch, t, tw in prof:
        ca, sa = math.cos(tw), math.sin(tw)
        for x, f in loop:
            px = (x - 0.35) * ch; pz = f * half_t(x, t) * ch
            V.append(tuple(c0 + u * r + v * (px * ca) + ax * (px * sa) + ax * (pz * ca) - v * (pz * sa)))
    n = len(prof); F = grid_faces(n, m, closed_m=True)
    F.append(tuple(range(m))[::-1]); F.append(tuple(range((n - 1) * m, n * m)))
    return mesh(name, V, F, material, parent)

def paint(o, field, top=None, bot=None):
    """Окраска: грани делятся по нулю поля field(p): > 0 — оливковый верх, < 0 — серый низ."""
    top = top or OD[0]; bot = bot or GR[0]
    me = o.data
    V = [tuple(v.co) for v in me.vertices]; F = [tuple(p.vertices) for p in me.polygons]
    fv = [float(field(np.array(v))) for v in V]
    if all(f >= 0 for f in fv) or all(f < 0 for f in fv):
        me.materials.clear(); me.materials.append(top if fv[0] >= 0 else bot); return o
    cache = {}
    def cross(i, j):
        key = (min(i, j), max(i, j))
        if key in cache: return cache[key]
        t = fv[i] / (fv[i] - fv[j]); a = np.array(V[i]); b = np.array(V[j])
        V.append(tuple(a + (b - a) * t)); fv.append(0.0); cache[key] = len(V) - 1; return cache[key]
    F2 = []; fm = []
    for poly in F:
        pos, neg = [], []
        n = len(poly)
        for k in range(n):
            i, j = poly[k], poly[(k + 1) % n]
            (pos if fv[i] >= 0 else neg).append(i)
            if (fv[i] >= 0) != (fv[j] >= 0) and abs(fv[i] - fv[j]) > 1e-12:
                m = cross(i, j); pos.append(m); neg.append(m)
        if len(pos) >= 3: F2.append(tuple(pos)); fm.append(0)
        if len(neg) >= 3: F2.append(tuple(neg)); fm.append(1)
    smooth = me.polygons[0].use_smooth if len(me.polygons) else True
    me2 = bpy.data.meshes.new(me.name); me2.from_pydata(V, [], F2); me2.update()
    if smooth: me2.shade_smooth()
    me2.materials.append(top); me2.materials.append(bot)
    me2.polygons.foreach_set('material_index', fm); me2.update()
    o.data = me2; bpy.data.meshes.remove(me)
    return o

def decal(name, polys, mapf, material, parent, sub=2):
    """Наклейка: плоские многоугольники polys=[[(a,b),...]] переносятся на поверхность функцией mapf(a, b) -> точка.
    Материалы двусторонние, поэтому одна сторона граней; общие вершины."""
    V = []; F = []; idx = {}
    def vid(p):
        key = (round(float(p[0]), 5), round(float(p[1]), 5))
        if key not in idx: idx[key] = len(V); V.append(tuple(mapf(*key)))
        return idx[key]
    def tri(p0, p1, p2, k):
        if k == 0:
            F.append((vid(p0), vid(p1), vid(p2))); return
        m01 = (p0 + p1) / 2; m12 = (p1 + p2) / 2; m20 = (p2 + p0) / 2
        for t in ((p0, m01, m20), (m01, p1, m12), (m20, m12, p2), (m01, m12, m20)): tri(*t, k - 1)
    for poly in polys:
        P = [np.array(p, float) for p in poly]; c = sum(P) / len(P)
        for i in range(len(P)): tri(c, P[i], P[(i + 1) % len(P)], sub)
    return mesh(name, V, F, material, parent, smooth=False)

def circle2(R, n=32, c=(0, 0)): return [(c[0] + R * math.cos(a), c[1] + R * math.sin(a)) for a in np.linspace(0, 2 * PI, n, endpoint=False)]
def rect2(a0, a1, b0, b1): return [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
def star2(R): return [((R if k % 2 == 0 else R * 0.382) * math.cos(PI / 2 + k * PI / 5), (R if k % 2 == 0 else R * 0.382) * math.sin(PI / 2 + k * PI / 5)) for k in range(10)]

def insignia(mapf_lift, R, parent):
    """Опознавательный знак ВВС США образца 1943 г.: белая звезда в синем круге, белые полосы с синей окантовкой."""
    e = R / 8
    decal('Знак: синий круг и окантовка полос', [circle2(R, 36), rect2(-2 * R - e, 2 * R + e, -R / 4 - e, R / 4 + e)], lambda a, b: mapf_lift(a, b, 0.004), BLUEI, parent)
    decal('Знак: белые полосы', [rect2(0.95 * R, 2 * R, -R / 4, R / 4), rect2(-2 * R, -0.95 * R, -R / 4, R / 4)], lambda a, b: mapf_lift(a, b, 0.009), WHI, parent)
    star_ = star2(R * 0.97)
    decal('Знак: белая звезда', [star_], lambda a, b: mapf_lift(a, b, 0.014), WHI, parent, sub=2)

GLY = {'0': [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 0)]], '1': [[(0.5, 0), (0.5, 2)], [(0.2, 1.7), (0.5, 2)]], '2': [[(0, 2), (1, 2), (1, 1), (0, 1), (0, 0), (1, 0)]],
       '3': [[(0, 2), (1, 2), (1, 0), (0, 0)], [(0.2, 1), (1, 1)]], '4': [[(0, 2), (0, 1), (1, 1)], [(0.8, 2), (0.8, 0)]], '5': [[(1, 2), (0, 2), (0, 1), (1, 1), (1, 0), (0, 0)]],
       '6': [[(1, 2), (0, 2), (0, 0), (1, 0), (1, 1), (0, 1)]], '7': [[(0, 2), (1, 2), (0.4, 0)]], '8': [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 0)], [(0, 1), (1, 1)]],
       '9': [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 1), (1, 1)]], 'T': [[(0, 2), (1, 2)], [(0.5, 2), (0.5, 0)]]}
def text_polys(txt, H, wfrac=0.13, gap=0.55):
    sc = H / 2; cw = sc; g = gap * sc; w = wfrac * H; n = len(txt); total = n * cw + (n - 1) * g; out = []
    for i, ch in enumerate(txt):
        x0 = -total / 2 + i * (cw + g)
        for st_ in GLY[ch]:
            for (a, b), (c, d) in zip(st_[:-1], st_[1:]):
                P0 = np.array([x0 + a * cw, (b - 1) * sc]); P1 = np.array([x0 + c * cw, (d - 1) * sc])
                dv = P1 - P0; dv /= np.linalg.norm(dv); nv = np.array([-dv[1], dv[0]])
                P0 = P0 - dv * w / 2; P1 = P1 + dv * w / 2
                out.append([tuple(P0 - nv * w / 2), tuple(P1 - nv * w / 2), tuple(P1 + nv * w / 2), tuple(P0 + nv * w / 2)])
    return out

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

def rib_holes(S, u, xcs, parent, kr=0.26):
    D = []
    for xc in xcs:
        le, c, off, t = S.st(u); r = half_t(xc, t) * c * kr * 2
        if r < 0.025: continue
        p = np.array(S.pt(u, xc, 1)); q = np.array(S.pt(u, xc, -1)); cen = (p + q) / 2
        ax = np.array([0, 0, 1.0]) if S.v else np.array([0, S.side * 1.0, 0])
        e1 = np.array([1.0, 0, 0]); e2 = np.cross(ax, e1)
        for sg in (1, -1):
            cc = cen + ax * sg * 0.0075
            D.append([tuple(cc)] + [tuple(cc + r * (math.cos(a) * e1 + math.sin(a) * e2)) for a in np.linspace(0, 2 * PI, 14, endpoint=False)])
    V = []; F = []
    for d in D:
        b = len(V); V += d; n = len(d) - 1
        F += [(b, b + 1 + k, b + 1 + (k + 1) % n) for k in range(n)] + [(b, b + 1 + (k + 1) % n, b + 1 + k) for k in range(n)]
    if V: mesh('Отверстия облегчения', V, F, HOLE, parent, smooth=True)

def rivets_surf(S, pts, parent, r=0.006):
    items = []
    for u, xc, f in pts:
        p = np.array(S.pt(u, xc, f)); n = np.array(S.normal(u, xc, f))
        items.append((tuple(p - n * 0.002), tuple(p + n * 0.003), r))
    return cyls('Заклёпки', items, DUR, seg=3, parent=parent, smooth=True)

class OBody(Body):
    """Тело со смещённой по размаху осью (мотогондолы)."""
    def __init__(self, table, y0, p=2.2):
        Body.__init__(self, table, p); self.y0 = y0
    def pt(self, s, th, inset=0.0):
        x, y, z = Body.pt(self, s, th, inset); return (x, y + self.y0, z)

_stringer = Body.stringer
def _stringer2(self, name, th, s0, s1, material, h=0.035, b=0.018, parent=None, ns=None, explode=None):
    return _stringer(self, name, th, s0, s1, material, h, b, parent, ns or max(4, int(abs(s1 - s0) / 0.3) + 2), explode)
Body.stringer = _stringer2

def tri_report():
    rep = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        r = o
        while r.parent is not None: r = r.parent
        rep[r.name] = rep.get(r.name, 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
    for k in sorted(rep): print(f'  {k:45s} {rep[k]:7d}')

# ================================================================ фюзеляж: (s, ширина, верх, низ); s от среза стволов
RAW = [(0.30, 0.12, 2.10, 1.96), (0.40, 0.40, 2.22, 1.80), (0.6, 0.64, 2.38, 1.64), (1.0, 0.94, 2.58, 1.43), (1.5, 1.17, 2.69, 1.30), (2.0, 1.30, 2.75, 1.19),
       (2.8, 1.33, 2.81, 1.10), (4.3, 1.37, 2.92, 1.04), (6.0, 1.42, 2.96, 1.00), (8.0, 1.43, 2.96, 1.00), (9.4, 1.39, 2.82, 1.00),
       (10.5, 1.35, 2.66, 1.09), (11.5, 1.30, 2.58, 1.24), (12.5, 1.12, 2.50, 1.40), (13.5, 0.80, 2.40, 1.55), (14.3, 0.42, 2.30, 1.75), (14.85, 0.10, 2.18, 2.02)]
B = Body([(s, w, t - b, (t + b) / 2) for s, w, t, b in RAW], p=2.3)
COCK = (2.80, 4.30); CAB_TH = (math.radians(58), math.radians(122)); SPLIT = 10.4
BAY = (5.40, 7.80); TUR = 8.80; ZTR = 2.93
FR_S = [round(x, 2) for x in np.arange(0.7, 14.7, 0.4)]
STRONG = [COCK[0], COCK[1], BAY[0], BAY[1], SPLIT, 12.6]
def under_fus(p):
    s = -p[0]; w, h, zc = B.sec(s)
    return p[2] - (zc - 0.10 * h) + 0.025 * math.sin(2.3 * s)
g_fus = group('01 • Фюзеляж: носовая и средняя часть', (0.6, 0, 0.45))
g_tail = group('02 • Хвостовая часть фюзеляжа', (-2.4, 0, 0.35))
f1 = group('Шпангоуты носовой и средней части', (0, 0, 0.3), g_fus); f2 = group('Стрингеры и лонжероны фюзеляжа', (0, 0, -0.25), g_fus)
f3 = group('Шпангоуты хвостовой части', (0, 0, 0.25), g_tail); f4 = group('Стрингеры хвостовой части', (0, 0, -0.25), g_tail)
for i, s in enumerate(FR_S):
    par = f3 if s > SPLIT else f1
    strong = any(abs(s - a) < 0.21 for a in STRONG)
    d = 0.10 if strong else 0.05; t = 0.035 if strong else 0.02
    if COCK[0] < s < COCK[1]:
        B.ring(f'Шпангоут {i+1}', s, d, t, FR, th0=CAB_TH[1], th1=CAB_TH[0] + 2 * PI, seg=44, parent=par)
    elif BAY[0] < s < BAY[1]:
        B.ring(f'Шпангоут {i+1} (над бомбоотсеком)', s, d, t, FR, th0=math.radians(-62), th1=math.radians(242), seg=44, parent=par)
    else:
        B.ring(f'Шпангоут {i+1}' + (' (усиленный)' if strong else ''), s, d, t, STL if strong else FR, seg=48, parent=par)
for k in range(20):
    th = 2 * PI * k / 20
    if CAB_TH[0] - 0.05 < th < CAB_TH[1] + 0.05:
        B.stringer('Стрингер', th, 0.75, COCK[0], FR, parent=f2); B.stringer('Стрингер', th, COCK[1], SPLIT - 0.02, FR, parent=f2)
    elif math.radians(240) < th < math.radians(300):
        B.stringer('Стрингер', th, 0.75, BAY[0], FR, parent=f2); B.stringer('Стрингер', th, BAY[1], SPLIT - 0.02, FR, parent=f2)
    else:
        B.stringer('Стрингер', th, 0.75, SPLIT - 0.02, FR, parent=f2)
    B.stringer('Стрингер', th, SPLIT + 0.06, 14.6, FR, parent=f4, h=0.03)
for th in (math.radians(25), math.radians(155), math.radians(232), math.radians(308)):
    B.stringer('Лонжерон фюзеляжа', th, 1.0, SPLIT - 0.05, STL, h=0.07, b=0.045, parent=f2)
    B.stringer('Лонжерон хвостовой части', th, SPLIT + 0.06, 13.6, STL, h=0.05, b=0.035, parent=f4)
for th in CAB_TH:
    B.stringer('Окантовка выреза кабины', th, COCK[0] - 0.05, COCK[1] + 0.05, STL, h=0.06, b=0.04, parent=f2, ns=12)
# нос: перегородка носового отсека и проводка управления
plate('Перегородка носового отсека', [B.pt(2.62, a, 0.03) for a in np.linspace(math.radians(-90), math.radians(270), 40, endpoint=False)], 0.012, FR, normal=(1, 0, 0), parent=f1)
ft = group('Проводка управления и оборудование хвостовой части', (0, 0, 0.5), g_tail)
cyls('Тяга руля высоты', [((-4.2, 0.0, 1.30), (-12.9, 0.0, 1.80), 0.013)], DUR, parent=ft)
for sg in (1, -1):
    tube('Тросы руля направления', [(-3.9, sg * 0.15, 1.35), (-8.0, sg * 0.30, 1.40), (-12.5, sg * 0.10, 1.90), (-13.3, sg * 0.02, 2.15)], 0.005, STL, seg=5, parent=ft)
cyls('Качалки управления', [((-x, -0.08, z), (-x, 0.08, z), 0.035) for x, z in ((10.6, 1.62), (12.4, 1.75))], STL, parent=ft)
for yy in (0.32, -0.32):
    cyl('Кислородный баллон', (-11.0, yy, 1.70), (-11.6, yy, 1.70), 0.08, CU, seg=14, parent=ft)
box('Аккумулятор', (-11.9, 0.0, 1.55), (0.30, 0.26, 0.20), BLK, parent=ft)
ga_ = group('Антенна', (0, 0, 0.3), g_fus)
cyl('Мачта антенны', (-4.95, 0, 2.90), (-4.78, 0, 3.42), 0.018, OD[0], parent=ga_, r2=0.008)
tube('Антенный провод', [(-4.80, 0, 3.40), (-9.0, 0, 3.75), (-13.0, 0, 5.24)], 0.003, BLK, seg=4, parent=ga_)
HS.append(('Фюзеляж', B.pt(11.6, math.radians(45)), 'Узкий высокий фюзеляж-полумонокок: шпангоуты, 20 стрингеров, четыре лонжерона и работающая обшивка. Кабины лётчика и стрелка разделены бомбоотсеком.'))

# ================================================================ 03 кабина лётчика и носовая батарея
g_cab = group('03 • Кабина лётчика и носовая батарея', (1.2, 0, 1.2))
gn = group('Носовая батарея', (0.8, 0, 0.1), g_cab)
zf = 1.55
GUNS = [(0.13, 2.26), (-0.13, 2.26), (0.30, 2.00), (-0.30, 2.00), (0.18, 1.74), (-0.18, 1.74)]
for i, (yy, zz) in enumerate(GUNS):
    sr = 1.22 + 0.10 * (i // 2)  # затворы в шахматном порядке
    box('Пулемёт M2 12,7 мм (короб)', (-(sr + 0.38), yy, zz), (0.76, 0.12, 0.17), GUN, parent=gn)
    cyl('Ствол пулемёта', (-sr, yy, zz + 0.02), (-0.02 - 0.04 * (i // 2), yy, zz + 0.02), 0.016, GUN, seg=10, parent=gn)
    cyl('Перфорированный кожух ствола', (-sr, yy, zz + 0.02), (-(sr - 0.40), yy, zz + 0.02), 0.032, GUN, seg=12, parent=gn)
    cyls('Буфер и рукоятка затвора', [((-(sr + 0.76), yy, zz), (-(sr + 0.86), yy, zz), 0.035), ((-(sr + 0.55), yy + 0.06 * np.sign(yy), zz), (-(sr + 0.55), yy + 0.10 * np.sign(yy), zz), 0.012)], GUN, parent=gn)
boxes('Станок носовой батареи', [((-1.70, 0, zz - 0.10), (1.0, 0.80, 0.03)) for zz in (1.74, 2.00, 2.26)] +
      [((-x, sg * 0.42, 2.0), (0.05, 0.04, 0.75)) for x in (1.25, 2.1) for sg in (1, -1)], STL, parent=gn)
ga = group('Патронные ящики и рукава', (-0.3, 0, -0.3), g_cab)
for i, (yy, zz) in enumerate(GUNS):
    sgn = 1 if yy > 0 else -1; row = i // 2
    bz = 1.28 + row * 0.0; bs = 2.20 + row * 0.16
    box('Патронный ящик (400 патронов)', (-bs, sgn * 0.32, bz), (0.15, 0.30, 0.34), AMMO, parent=ga)
    tube('Рукав подачи ленты', [(-bs, sgn * 0.32, bz + 0.17), (-(bs - 0.25), sgn * 0.36, (bz + zz) / 2 + 0.1), (-(1.22 + 0.1 * row + 0.40), yy + sgn * 0.08, zz)], 0.035, BELT, seg=8, parent=ga)
gc = group('Кабина лётчика', (0, 0, 0.45), g_cab)
w0 = B.sec(3.5)[0] / 2 - 0.06
plate('Пол кабины лётчика', [(-2.70, w0, zf), (-4.40, w0, zf), (-4.40, -w0, zf), (-2.70, -w0, zf)], 0.02, CAB, parent=gc)
boxes('Балки пола', [((-3.55, yy, zf - 0.05), (1.7, 0.04, 0.08)) for yy in (-0.35, 0.0, 0.35)], STL, parent=gc)
SPN = 3.00
plate('Приборная доска', [(-SPN, 0.40, zf + 0.62), (-SPN, 0.40, zf + 0.95), (-SPN, 0.25, zf + 1.04), (-SPN, -0.25, zf + 1.04), (-SPN, -0.40, zf + 0.95), (-SPN, -0.40, zf + 0.62)],
      0.03, BLK, normal=(1, 0, 0), parent=gc)
dials = [(yy, zz, 0.045) for yy in (-0.30, -0.18, -0.06, 0.06, 0.18, 0.30) for zz in (0.90,)] + [(yy, zz, 0.042) for yy in (-0.33, -0.21, -0.09, 0.09, 0.21, 0.33) for zz in (0.76,)] + [(0.0, 0.72, 0.05)]
cyls('Корпуса приборов', [((-SPN + 0.02, yy, zf + zz), (-SPN + 0.10, yy, zf + zz), r) for yy, zz, r in dials], BLK, seg=16, parent=gc)
cyls('Шкалы приборов', [((-SPN - 0.016, yy, zf + zz), (-SPN - 0.017, yy, zf + zz), r * 0.86) for yy, zz, r in dials], DIAL, seg=16, parent=gc)
cyls('Ободки приборов', [((-SPN - 0.015, yy, zf + zz), (-SPN - 0.022, yy, zf + zz), r) for yy, zz, r in dials], STL, seg=16, parent=gc)
box('Козырёк приборной доски', (-SPN + 0.07, 0, zf + 1.06), (0.16, 0.70, 0.02), BLK, parent=gc)
box('Прицел N-3B (корпус)', (-SPN + 0.02, 0, zf + 1.13), (0.20, 0.10, 0.12), BLK, parent=gc)
plate('Прицел: отражатель', [(-SPN - 0.08, 0.06, zf + 1.19), (-SPN - 0.12, 0.06, zf + 1.31), (-SPN - 0.12, -0.06, zf + 1.31), (-SPN - 0.08, -0.06, zf + 1.19)], 0.004, GL, normal=(1, 0, 0.35), parent=gc)
cyl('Прицел: коллиматор', (-SPN - 0.06, 0, zf + 1.13), (-SPN + 0.14, 0, zf + 1.13), 0.03, BLK, parent=gc)
plate('Бронестекло козырька', [(-2.86, 0.22, 2.84), (-2.98, 0.20, 3.08), (-2.98, -0.20, 3.08), (-2.86, -0.22, 2.84)], 0.03, BGL, normal=(0.9, 0, 0.45), parent=gc)
# штурвал
cyl('Колонка штурвала', (-3.40, 0, zf + 0.02), (-3.34, 0, zf + 0.68), 0.035, BLK, seg=12, parent=gc)
cyl('Узел качания колонки', (-3.40, -0.08, zf + 0.06), (-3.40, 0.08, zf + 0.06), 0.045, STL, seg=12, parent=gc)
tube('Штурвал', [(-3.31, 0.19 * math.cos(a), zf + 0.78 + 0.13 * math.sin(a)) for a in np.linspace(math.radians(200), math.radians(-20), 16)], 0.017, BLK, seg=8, parent=gc)
cyls('Ступица и спицы штурвала', [((-3.33, 0, zf + 0.68), (-3.31, 0, zf + 0.78), 0.03), ((-3.31, -0.17, zf + 0.73), (-3.31, 0.17, zf + 0.73), 0.012)], BLK, parent=gc)
for sg in (1, -1):
    cyl('Рычаг педали', (-3.02, sg * 0.18, zf + 0.02), (-3.08, sg * 0.18, zf + 0.30), 0.016, STL, parent=gc)
    box('Педаль', (-3.06, sg * 0.18, zf + 0.25), (0.04, 0.12, 0.14), STL, parent=gc)
box('Сектор газа и шага винтов', (-3.70, 0.50, zf + 0.58), (0.42, 0.10, 0.10), BLK, parent=gc)
cyls('Рычаги газа, шага и смеси', [((-3.72 + 0.07 * k, 0.48 + 0.02 * (k % 2), zf + 0.63), (-3.65 + 0.07 * k, 0.48 + 0.02 * (k % 2), zf + 0.78), 0.009) for k in range(4)], STL, parent=gc)
box('Пульт сбрасывания бомб и оружия', (-3.75, -0.50, zf + 0.60), (0.42, 0.10, 0.10), BLK, parent=gc)
cyls('Тумблеры', [((-3.60 - 0.05 * i, -0.45, zf + 0.66), (-3.60 - 0.05 * i, -0.45, zf + 0.70), 0.006) for i in range(6)], STL, seg=6, parent=gc)
cyl('Штурвальчик триммера', (-3.95, 0.52, zf + 0.42), (-3.95, 0.56, zf + 0.42), 0.07, BLK, seg=16, parent=gc)
gs_ = group('Кресло и бронеспинка', (-0.3, 0, 0.3), g_cab)
SS = 3.90
box('Чашка кресла', (-SS, 0, zf + 0.34), (0.44, 0.46, 0.04), SEAT, parent=gs_)
for sg in (1, -1): box('Боковина чашки', (-SS, sg * 0.23, zf + 0.42), (0.44, 0.02, 0.16), SEAT, parent=gs_)
box('Парашют (подушка)', (-SS + 0.01, 0, zf + 0.42), (0.40, 0.40, 0.12), LEATH, parent=gs_)
plate('Спинка кресла', [(-SS - 0.21, 0.22, zf + 0.36), (-SS - 0.25, 0.22, zf + 0.98), (-SS - 0.25, -0.22, zf + 0.98), (-SS - 0.21, -0.22, zf + 0.36)], 0.03, SEAT, normal=(1, 0, 0), parent=gs_)
cyls('Стойки кресла', [((-SS + dx, sg * 0.18, zf), (-SS + dx, sg * 0.18, zf + 0.33), 0.016) for dx in (0.15, -0.15) for sg in (1, -1)], STL, parent=gs_)
boxes('Плечевые ремни', [((-SS - 0.20, sg * 0.10, zf + 0.75), (0.02, 0.05, 0.45)) for sg in (1, -1)], LEATH, parent=gs_)
plate('Бронеспинка', [(-SS - 0.32, 0.30, zf + 0.30), (-SS - 0.32, 0.30, zf + 1.05), (-SS - 0.32, 0.18, zf + 1.38), (-SS - 0.32, -0.18, zf + 1.38), (-SS - 0.32, -0.30, zf + 1.05), (-SS - 0.32, -0.30, zf + 0.30)],
      0.03, ARM, normal=(1, 0, 0), parent=gs_)
cyls('Болты бронеспинки', [((-SS - 0.30, yy, zz), (-SS - 0.35, yy, zz), 0.012) for yy in (-0.24, 0.24) for zz in (zf + 0.4, zf + 0.95)], STL, seg=6, parent=gs_)
HS.append(('Носовая батарея', (-1.4, 0.45, 2.05), 'Сплошной нос A-20G: шесть пулемётов M2 калибра 12,7 мм в три ряда, по 400 патронов на ствол. Ленты идут из ящиков у перегородки по рукавам. Стреляет лётчик.'))
HS.append(('Кабина лётчика', (-3.6, 0, 3.15), 'Одноместная кабина: приборная доска, прицел N-3B, штурвал, слева сектор газа, справа пульт сбрасывания. За креслом — бронеспинка, впереди — бронестекло.'))

# фонарь лётчика: оболочка над вырезом кабины
def canopy_pt(s, t, lift=0.0):
    yL = np.array(B.pt(s, CAB_TH[0])); yR = np.array(B.pt(s, CAB_TH[1]))
    zb = (yL[2] + yR[2]) / 2; hw = yL[1]
    ztop = float(np.interp(s, [COCK[0], 3.05, 3.40, 4.0, COCK[1]], [zb + 0.02, 3.00, 3.08, 3.08, zb + 0.10]))
    y = hw * math.cos(t) * (1 + lift); z = zb + (ztop - zb + lift) * (math.sin(t) ** 0.55)
    return (-s, y, z)
def canopy_mesh(name, s0, s1, t0, t1, material, parent, lift=0.0, ns=14, nt=20):
    V = [canopy_pt(s, t, lift) for s in np.linspace(s0, s1, ns) for t in np.linspace(t0, t1, nt)]
    return mesh(name, V, grid_faces(ns, nt), material, parent)
gcan = group('Фонарь лётчика', (0.3, 0, 0.6), g_cab)
canopy_mesh('Остекление фонаря', COCK[0], COCK[1], 0.0, PI, GL, gcan)
items = []
for s in (COCK[0] + 0.01, 3.05, 3.40, 3.70, 4.00, COCK[1] - 0.01):
    pts = [canopy_pt(s, t, 0.012) for t in np.linspace(0.02, PI - 0.02, 14)]
    tube('Переплёт фонаря', pts, 0.014, OD[0], seg=6, parent=gcan)
for t in (PI / 2, 0.75, PI - 0.75):
    tube('Продольный переплёт фонаря', [canopy_pt(s, t, 0.012) for s in np.linspace(3.05, COCK[1], 8)], 0.012, OD[0], seg=6, parent=gcan)

# ================================================================ 04 кабина стрелка и турель Martin 250CE
g_gun = group('04 • Кабина стрелка и турель', (-0.4, 0, 1.6))
zg = 1.30
w1 = B.sec(9.2)[0] / 2 - 0.06
plate('Пол кабины стрелка', [(-7.95, w1, zg), (-10.6, w1, zg), (-10.6, -w1, zg), (-7.95, -w1, zg)], 0.02, CAB, parent=g_gun)
plate('Перегородка бомбоотсека', [B.pt(7.85, a, 0.04) for a in np.linspace(math.radians(-90), math.radians(270), 40, endpoint=False)], 0.012, FR, normal=(1, 0, 0), parent=g_gun)
gt = group('Турель Martin 250CE', (0, 0, 0.6), g_gun)
def ann(name, c, r0, r1, thick, material, parent, seg=40):
    V = []; F = []
    for dz in (-thick / 2, thick / 2):
        for r in (r0, r1):
            for a in np.linspace(0, 2 * PI, seg, endpoint=False): V.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2] + dz))
    q = lambda k, j: k * seg + j % seg
    for j in range(seg):
        F += [(q(0, j), q(1, j), q(1, j + 1), q(0, j + 1)), (q(2, j), q(2, j + 1), q(3, j + 1), q(3, j)),
              (q(1, j), q(3, j), q(3, j + 1), q(1, j + 1)), (q(0, j), q(0, j + 1), q(2, j + 1), q(2, j))]
    return mesh(name, V, F, material, parent, smooth=False)
RT = 0.52
# корпус-юбка турели: цилиндр от обшивки до кольца
V = []; F = []; segT = 48
for j in range(segT):
    a = 2 * PI * j / segT; x = -TUR + RT * math.cos(a); y = RT * math.sin(a)
    s_ = -x; w, h, zc = B.sec(s_); hw = w / 2
    yy = min(abs(y), hw - 0.01); q = (yy / hw) ** 2.3; zsk = zc + h / 2 * max(1 - q, 0) ** (1 / 2.3)
    V += [(x, y, zsk - 0.05), (x, y, ZTR + 0.06)]
for j in range(segT):
    a, b = 2 * j, 2 * ((j + 1) % segT); F.append((a, b, b + 1, a + 1))
paint(mesh('Корпус турели (юбка)', V, F, OD[0], gt), lambda p: 1.0)
ann('Погон турели', (-TUR, 0, ZTR + 0.06), RT - 0.08, RT + 0.01, 0.04, STL, gt)
DOME = [(0.0, RT - 0.01), (0.10, RT - 0.02), (0.22, RT - 0.06), (0.32, RT - 0.13), (0.40, RT - 0.24), (0.45, RT - 0.36), (0.47, 0.0)]
DP = spline([(z, r) for z, r in DOME], 20)
V = []; F = []; segD = 40
for z, r in DP:
    for j in range(segD):
        a = 2 * PI * j / segD; V.append((-TUR + r * math.cos(a), r * math.sin(a), ZTR + 0.08 + z))
F = grid_faces(len(DP), segD, closed_m=True, flip=True)
mesh('Колпак турели (остекление)', V, F, GL, gt)
for k in range(8):
    a = 2 * PI * k / 8 + PI / 8
    tube('Переплёт колпака', [(-TUR + r * 1.01 * math.cos(a), r * 1.01 * math.sin(a), ZTR + 0.08 + z) for z, r in DP[::2]], 0.010, STL, seg=5, parent=gt)
for zz in (0.18, 0.33):
    r = float(np.interp(zz, DP[:, 0], DP[:, 1])) * 1.01
    tube('Кольцевой переплёт колпака', [(-TUR + r * math.cos(a), r * math.sin(a), ZTR + 0.08 + zz) for a in np.linspace(0, 2 * PI, 33)], 0.009, STL, seg=5, parent=gt)
plate('Бронещиток турели', [(-TUR + 0.40, 0.26, ZTR + 0.10), (-TUR + 0.40, 0.26, ZTR + 0.42), (-TUR + 0.40, -0.26, ZTR + 0.42), (-TUR + 0.40, -0.26, ZTR + 0.10)], 0.02, ARM, normal=(1, 0, 0), parent=gt)
for sg in (1, -1):
    yy = sg * 0.14; zz = ZTR + 0.24
    box('Пулемёт M2 турели (короб)', (-TUR - 0.05, yy, zz), (0.80, 0.11, 0.16), GUN, parent=gt)
    cyl('Ствол пулемёта турели', (-TUR - 0.45, yy, zz + 0.02), (-TUR - 1.55, yy, zz + 0.05), 0.017, GUN, seg=10, parent=gt)
    cyl('Кожух ствола', (-TUR - 0.45, yy, zz + 0.02), (-TUR - 0.85, yy, zz + 0.03), 0.030, GUN, seg=12, parent=gt)
    box('Патронный ящик турели', (-TUR + 0.05, sg * 0.40, ZTR - 0.45), (0.36, 0.16, 0.42), AMMO, parent=gt)
    tube('Рукав подачи ленты', [(-TUR + 0.05, sg * 0.40, ZTR - 0.24), (-TUR + 0.05, sg * 0.30, ZTR + 0.05), (-TUR + 0.05, yy + sg * 0.07, zz)], 0.035, BELT, seg=8, parent=gt)
box('Сиденье стрелка', (-TUR, 0, ZTR - 0.62), (0.36, 0.40, 0.06), SEAT, parent=gt)
cyl('Стойка сиденья', (-TUR, 0, zg), (-TUR, 0, ZTR - 0.65), 0.04, STL, parent=gt)
box('Электропривод турели', (-TUR + 0.25, 0, ZTR - 0.10), (0.22, 0.30, 0.18), BLK, parent=gt)
box('Прицел стрелка', (-TUR - 0.08, 0, ZTR + 0.40), (0.14, 0.08, 0.10), BLK, parent=gt)
gv = group('Нижняя люковая установка', (0, 0, -0.5), g_gun)
SV = 10.0
plate('Люк нижней установки (открыт внутрь)', [(-9.70, 0.28, zg + 0.02), (-9.70, -0.28, zg + 0.02), (-9.62, -0.28, zg + 0.55), (-9.62, 0.28, zg + 0.55)], 0.015, FR, normal=(1, 0, 0), parent=gv)
EL = math.radians(-18); dg = np.array([math.cos(EL) * -1, 0, math.sin(EL)])
pg = np.array([-SV, 0, 1.35])
obox('Пулемёт M2 нижней установки (короб)', tuple(pg - dg * 0.35), dg, (0, 1, 0), (0.80, 0.11, 0.16), GUN, parent=gv)
cyl('Ствол нижнего пулемёта', tuple(pg + dg * 0.05), tuple(pg + dg * 1.10), 0.017, GUN, seg=10, parent=gv)
cyl('Шкворень установки', (-SV + 0.1, 0, zg + 0.02), tuple(pg - dg * 0.1 + np.array([0, 0, -0.06])), 0.025, STL, parent=gv)
box('Патронный ящик нижнего пулемёта', (-SV + 0.5, 0.35, zg + 0.20), (0.30, 0.16, 0.36), AMMO, parent=gv)
tube('Рукав подачи ленты', [(-SV + 0.5, 0.35, zg + 0.38), (-SV + 0.3, 0.2, zg + 0.40), tuple(pg - dg * 0.35 + np.array([0, 0.07, 0.02]))], 0.03, BELT, seg=8, parent=gv)
HS.append(('Турель Martin 250CE', (-TUR, 0, 3.5), 'Электрическая турель Martin 250CE со спаренными пулемётами 12,7 мм под плексигласовым колпаком. Стрелок сидит под ней, ящики с лентами — по бортам.'))
HS.append(('Нижний пулемёт', (-SV - 0.6, 0, 1.0), 'Через люк в полу за турелью стрелок ведёт огонь назад и вниз из пятого пулемёта 12,7 мм.'))

# ================================================================ 09 бомбоотсек и баки
g_bb = group('09 • Бомбоотсек и баки', (0, 0, -1.5))
gbb = group('Бомбоотсек', (0, 0, -0.2), g_bb)
for sg in (1, -1):
    boxes('Вертикальные кассеты', [((-x, sg * 0.20, 1.85), (0.06, 0.05, 1.3)) for x in (5.65, 7.55)], STL, parent=gbb)
    box('Балка бомбодержателей', (-6.60, sg * 0.20, 2.42), (2.1, 0.06, 0.08), STL, parent=gbb)
    for row, zb in ((0, 1.42), (1, 1.88)):
        s0 = 5.75
        revolve('Фугасная бомба 500 фунтов', [(s0, 0.0), (s0 + 0.12, 0.12), (s0 + 0.32, 0.18), (s0 + 0.80, 0.18), (s0 + 1.10, 0.13), (s0 + 1.28, 0.06)], (sg * 0.22, zb), BOMB, seg=18, parent=gbb, cap1=True)
        revolve('Маркировочный поясок', [(s0 + 0.40, 0.183), (s0 + 0.48, 0.183)], (sg * 0.22, zb), BOMBY, seg=18, parent=gbb)
        for k in range(4):
            a = PI / 4 + k * PI / 2
            plate('Стабилизатор бомбы', [(-(s0 + 1.15), sg * 0.22, zb), (-(s0 + 1.40), sg * 0.22 + 0.15 * math.cos(a), zb + 0.15 * math.sin(a)),
                                          (-(s0 + 1.62), sg * 0.22 + 0.15 * math.cos(a), zb + 0.15 * math.sin(a)), (-(s0 + 1.62), sg * 0.22, zb)], 0.004, BOMB,
                  normal=(0, -math.sin(a), math.cos(a)), parent=gbb)
        cyl('Взрыватель', (-s0 + 0.04, sg * 0.22, zb), (-s0, sg * 0.22, zb), 0.025, STL, parent=gbb)
# створки бомбоотсека (открыты)
def door_pts(s, th_h, ang, th):
    """Точка створки: исходная обшивка в угле th повёрнута вокруг петли (угол th_h) на ang."""
    p = np.array(B.pt(s, th)); h = np.array(B.pt(s, th_h))
    d = p - h; ca, sa = math.cos(ang), math.sin(ang)
    return (p[0], h[1] + d[1] * ca - d[2] * sa, h[2] + d[1] * sa + d[2] * ca)
for nm, th_h, th_f, ang in (('левая', math.radians(300), math.radians(270), math.radians(85)), ('правая', math.radians(240), math.radians(270), math.radians(-85))):
    ss = np.linspace(BAY[0] + 0.02, BAY[1] - 0.02, 14); ts = np.linspace(th_h, th_f, 6)
    V = [door_pts(s, th_h, ang, t) for s in ss for t in ts]
    d = paint(mesh(f'Створка бомбоотсека {nm}', V, grid_faces(len(ss), len(ts)), GR[0], gbb), lambda p: -1.0)
    Vi = [door_pts(s, th_h, ang, t) for s in ss for t in ts]
    Vi = [(x, y + (-0.012 if nm == 'левая' else 0.012), z) for x, y, z in Vi]
    mesh('Внутренняя сторона створки', Vi, grid_faces(len(ss), len(ts), flip=True), FR, d)
    cyls('Петли створки', [(tuple(np.array(B.pt(s, th_h)) + np.array([0.05, 0, 0])), tuple(np.array(B.pt(s, th_h)) - np.array([0.05, 0, 0])), 0.018) for s in (5.7, 6.6, 7.5)], STL, parent=d)
gtk = group('Фюзеляжный бак', (0, 0, 0.9), g_bb)
Bt = Body([(4.50, 0.90, 0.70, 2.15), (4.85, 1.02, 0.80, 2.15), (5.25, 0.96, 0.74, 2.15)], p=3.0)
Bt.patch('Фюзеляжный бак', 4.50, 5.25, 0, 2 * PI, TANK, ns=8, nt=36, parent=gtk)
for s in (4.65, 5.1): Bt.ring('Лента крепления бака', s, 0.006, 0.03, STL, seg=36, parent=gtk)
cyl('Заливная горловина', (-4.85, 0.2, 2.55), (-4.85, 0.2, 2.62), 0.04, STL, parent=gtk)
HS.append(('Бомбоотсек', (-6.6, 0.75, 1.1), 'Бомбоотсек под центропланом: четыре бомбы по 500 фунтов (227 кг) на вертикальных кассетах. Створки открываются вниз. Перед отсеком — протектированный фюзеляжный бак.'))

# ================================================================ крыло
ZW0 = 2.40; YE = 2.60; UB = 3.40
def wz(y): return ZW0 + 0.02 * (min(y, UB) - 0.7) + 0.085 * max(y - UB, 0)
def wst(y, le, te, t): return (y, le, te - le, wz(y), t)
WING = [wst(0.7, 4.95, 8.30, 0.170), wst(2.0, 4.96, 7.98, 0.165), wst(UB, 4.97, 7.62, 0.160), wst(5.0, 4.98, 7.26, 0.145), wst(7.0, 5.00, 6.78, 0.125),
        wst(8.5, 5.02, 6.41, 0.110), wst(9.05, 5.08, 6.15, 0.100), wst(9.25, 5.22, 5.92, 0.09), wst(9.34, 5.42, 5.72, 0.08)]
XH = 0.74
FLAPS = [(0.76, 1.95), (3.30, 6.0)]; AIL = (6.05, 9.0)
RIBS = [float(u) for u in np.r_[np.arange(0.95, 1.95, 0.42), np.arange(3.45, 9.0, 0.42)]]
WS = {}
def wing_under(S): return lambda p: p[2] - S.st(abs(p[1]))[2] + 0.002
for side, nm in ((1, 'левое'), (-1, 'правое')):
    W = Surf(WING, side=side); WS[side] = W
    g = group(f'0{5 if side > 0 else 6} • Крыло {nm}', (0, side * 2.6, 0.25))
    gs = group('Лонжероны, нервюры и стрингеры', (0, 0, 0), g)
    W.spar('Передний лонжерон', 0.20, 0.72, 9.0, STL, flange=0.08, parent=gs)
    W.spar('Задний лонжерон', 0.62, 0.72, 8.9, STL, flange=0.07, parent=gs)
    W.spar('Стенка закрылков и элерона', 0.72, 0.72, 8.9, FR, flange=0.03, web=0.005, parent=gs)
    for u in RIBS:
        W.rib('Нервюра', u, 0.0, 0.72, FR, parent=gs, nx=14)
        rib_holes(W, u, (0.10, 0.31, 0.41, 0.51), gs)
    for u in (2.0, 3.25, UB): W.rib('Силовая нервюра', u, 0.0, 0.73, STL, thick=0.03, parent=gs, nx=14)
    for xc in (0.08, 0.32, 0.45, 0.54):
        for f in (1, -1): wing_stringer(W, 'Стрингер крыла', xc, f, 0.75, 8.8, FR, gs)
    items = []
    for xc in (0.20, 0.62):
        for f in (1, -1):
            p = np.array(W.pt(UB, xc, f, 0.03)); items.append((tuple(p + np.array([0, -0.06 * side, 0])), tuple(p + np.array([0, 0.06 * side, 0])), 0.028))
    cyls('Стыковые узлы консоли', items, STL, seg=10, parent=gs)
    gm = group('Закрылки и элерон', (-0.5, side * 0.45, 0), g)
    for u0, u1 in FLAPS:
        fl = W.solid('Закрылок', u0 + 0.01, u1 - 0.01, XH + 0.005, 0.99, GR[0], parent=gm, nx=10); paint(fl, wing_under(W))
        for u in np.linspace(u0 + 0.25, u1 - 0.25, max(2, int((u1 - u0) / 0.9) + 1)):
            cyls('Кронштейн закрылка', [(W.pt(u, 0.70, -1, 0.0), W.pt(u, 0.82, -1, -0.06), 0.014)], STL, parent=gm)
        cyl('Цилиндр выпуска закрылка', W.pt(u0 + 0.35, 0.60, -1, 0.05), W.pt(u0 + 0.35, 0.72, -1, 0.03), 0.018, STL, parent=gm)
    ail = W.solid('Элерон', AIL[0] + 0.01, AIL[1], XH + 0.005, 0.995, OD[0], parent=gm, nx=10); paint(ail, wing_under(W))
    tb = W.solid('Триммер элерона', AIL[0] + 0.30, AIL[0] + 1.10, 0.92, 0.997, OD[0], parent=ail, nx=6); paint(tb, wing_under(W))
    cyls('Тяга триммера', [(W.pt(AIL[0] + 0.7, 0.86, -1, -0.005), W.pt(AIL[0] + 0.7, 0.95, -1, -0.02), 0.006)], STL, parent=tb)
    for u in np.linspace(AIL[0] + 0.2, AIL[1] - 0.2, 4):
        cyls('Кронштейн подвески элерона', [(W.pt(u, XH - 0.02, -1, 0.0), W.pt(u, XH + 0.03, -1, -0.04), 0.012)], STL, parent=gm)
    tube('Тяга управления элероном', [W.pt(u, 0.66, -1, 0.05) for u in (0.8, 3.0, 5.0, AIL[0] + 0.4)], 0.009, DUR, seg=6, parent=gm)
    tip = np.array(W.pt(9.30, 0.3, 1))
    cyl('Аэронавигационный огонь', tuple(tip + np.array([0.05, 0, 0])), tuple(tip + np.array([-0.10, side * 0.02, 0])), 0.025, NAVR if side > 0 else NAVG, seg=10, parent=g)
    gk = group('Баки в крыле', (0, 0, -0.4), g)
    Wk = Surf([(u, le, c, z, t * 0.78) for (u, le, c, z, t) in WING], side=side)
    Wk.solid('Бак центроплана', 0.85, 1.90, 0.24, 0.58, TANK, parent=gk, nu=3)
    Wk.solid('Бак консоли', 3.55, 5.4, 0.24, 0.58, TANK, parent=gk, nu=4)
    Wk.solid('Дополнительный бак консоли', 5.5, 6.6, 0.24, 0.55, TANK, parent=gk, nu=3)
HS.append(('Крыло', WS[1].pt(7.0, 0.4, 1), 'Двухлонжеронное крыло с нервюрами и стрингерами: плоский центроплан и консоли с поперечным V. На задней кромке — щелевые закрылки и элероны с триммерами.'))
HS.append(('Баки', WS[-1].pt(4.5, 0.4, 1), 'Протектированные бензобаки стоят между лонжеронами в центроплане и консолях, ещё один — в фюзеляже перед бомбоотсеком.'))

# ================================================================ 08 двигатели R-2600 и винты
g_eng = group('08 • Двигатели R-2600 и винты', (1.6, 0, 0))
ZE = 1.95; SP = 3.95
S_F, S_R = 4.56, 4.82  # плоскости переднего и заднего рядов
for sg, nm in ((1, 'левый'), (-1, 'правый')):
    ge = group(f'Двигатель R-2600 {nm}', (0, sg * 0.45, 0.35), g_eng)
    yc = sg * YE; ax = (yc, ZE); C = lambda s, u, r: (-s, yc + u[0] * r, ZE + u[1] * r)
    revolve('Картер редуктора', [(4.10, 0.14), (4.14, 0.24), (4.24, 0.30), (4.36, 0.32), (4.44, 0.31)], ax, CASE, seg=36, parent=ge, cap0=True)
    revolve('Картер', [(4.44, 0.30), (4.50, 0.33), (4.70, 0.34), (4.92, 0.33), (4.98, 0.30)], ax, ALU, seg=36, parent=ge)
    revolve('Корпус нагнетателя', [(4.98, 0.36), (5.02, 0.44), (5.12, 0.46), (5.20, 0.42), (5.24, 0.33)], ax, ALU, seg=36, parent=ge)
    revolve('Корпус агрегатов', [(5.24, 0.33), (5.30, 0.30), (5.45, 0.27), (5.52, 0.18)], ax, CASE, seg=28, parent=ge, cap1=True)
    cyl('Вал винта', (-3.95, yc, ZE), (-4.12, yc, ZE), 0.07, STL, seg=20, parent=ge)
    cyl('Регулятор винта', (-4.28, yc, ZE + 0.30), (-4.28, yc, ZE + 0.40), 0.05, CASE, seg=14, parent=ge)
    fins = []; barrels = []; heads = []; rock = []; pr = []; ip = []; ep = []; plugs = []
    for row, s in ((0, S_F), (1, S_R)):
        for k in range(7):
            a = 2 * PI * k / 7 + PI / 2 + row * PI / 7
            u = (math.cos(a), math.sin(a)); un = np.array([0, u[0], u[1]]); tn = np.array([0, -u[1], u[0]])
            p0 = np.array(C(s, u, 0.32)); p1 = np.array(C(s, u, 0.52)); p2 = np.array(C(s, u, 0.66))
            barrels.append((tuple(p0), tuple(p1), 0.072))
            for f in np.linspace(0.35, 0.51, 8): fins.append((C(s, u, f), un, 0.072, 0.098, 0.006))
            heads.append((tuple(p1), tuple(p2), 0.085, 0.070))
            for f in np.linspace(0.535, 0.64, 6): fins.append((C(s, u, f), un, 0.07, 0.112 - (f - 0.535) * 0.25, 0.005))
            for sgn in (1, -1):  # коробки клапанов
                q = np.array(C(s, u, 0.635)) + tn * 0.05 * sgn
                rock.append((tuple(q + np.array([0.05, 0, 0])), tuple(q - np.array([0.05, 0, 0])), 0.028))
                plugs.append((tuple(np.array(C(s, u, 0.56)) + tn * 0.09 * sgn), tuple(np.array(C(s, u, 0.56)) + tn * 0.125 * sgn), 0.010))
            # толкатели — от картера спереди к коробкам клапанов
            for sgn in (1, -1):
                q = np.array(C(s - 0.06, u, 0.62)) + tn * 0.05 * sgn
                pr.append((C(4.42, (math.cos(a + 0.06 * sgn), math.sin(a + 0.06 * sgn)), 0.30), tuple(q), 0.009))
            # впускной патрубок от нагнетателя к цилиндру сзади
            ip.append((tuple(np.array(C(s + 0.06, u, 0.50))), C(5.02, (math.cos(a + 0.12), math.sin(a + 0.12)), 0.42), 0.022))
            # выхлопной патрубок к кольцевому коллектору
            ep.append((tuple(np.array(C(s + 0.06, u, 0.60))), C(5.06, (math.cos(a - 0.10), math.sin(a - 0.10)), 0.60), 0.026))
    cyls('Гильзы цилиндров', barrels, ENG, seg=12, parent=ge, smooth=True)
    discs('Рёбра охлаждения цилиндров', fins, ENG, seg=12, parent=ge)
    cyls('Головки цилиндров', heads, ALU, seg=12, parent=ge, smooth=True)
    cyls('Коробки клапанов', rock, ALU, seg=10, parent=ge, smooth=True)
    cyls('Кожухи толкателей', pr, ALU, seg=6, parent=ge)
    cyls('Свечи зажигания', plugs, STL, seg=6, parent=ge)
    cyls('Впускные патрубки', ip, ALU, seg=8, parent=ge, smooth=True)
    cyls('Выхлопные патрубки', ep, EXH, seg=8, parent=ge, smooth=True)
    tube('Кольцевой выхлопной коллектор', [C(5.08, (math.cos(a), math.sin(a)), 0.60) for a in np.linspace(0, 2 * PI, 41)], 0.045, EXH, seg=10, parent=ge)
    tube('Кольцо проводов зажигания', [C(4.40, (math.cos(a), math.sin(a)), 0.36) for a in np.linspace(0, 2 * PI, 41)], 0.018, WIRE, seg=8, parent=ge)
    cyls('Провода к свечам', [(C(4.40, (math.cos(2 * PI * k / 14 + PI / 2), math.sin(2 * PI * k / 14 + PI / 2)), 0.37), p[0], 0.006) for k, p in enumerate(plugs[::2])], WIRE, seg=4, parent=ge)
    for side_out in (1, -1):  # выходные патрубки коллектора по бокам капота
        a = PI / 2 - side_out * sg * 1.9
        tube('Выходной патрубок выхлопа', [C(5.08, (math.cos(a), math.sin(a)), 0.60), C(5.35, (math.cos(a), math.sin(a)), 0.66), C(5.70, (math.cos(a), math.sin(a)), 0.74)], 0.055, EXH, seg=12, parent=ge)
    for k, a in enumerate((PI / 2 + 0.5, PI / 2 - 0.5)):
        cyl('Магнето', C(5.30, (math.cos(a), math.sin(a)), 0.22), C(5.48, (math.cos(a), math.sin(a)), 0.22), 0.06, BLK, seg=14, parent=ge)
    cyl('Генератор', C(5.30, (0.4, -0.55), 0.38), C(5.55, (0.4, -0.55), 0.38), 0.065, BLK, seg=14, parent=ge)
    cyl('Стартер', C(5.48, (0, 0), 0), C(5.62, (0, 0), 0), 0.09, BLK, seg=16, parent=ge)
    box('Карбюратор', C(5.36, (0, 1), 0.40), (0.24, 0.26, 0.22), ALU, parent=ge)
    tube('Воздухопровод карбюратора', [C(5.36, (0, 1), 0.50), C(5.10, (0, 1), 0.62), C(4.75, (0, 1), 0.72)], 0.08, ALU, seg=14, parent=ge)
    # моторама: кольцо крепления и подкосы к противопожарной перегородке
    gr = group('Моторама', (0, 0, -0.3), ge)
    tube('Кольцо моторамы', [C(5.28, (math.cos(a), math.sin(a)), 0.44) for a in np.linspace(0, 2 * PI, 41)], 0.025, STL, seg=8, parent=gr)
    mm = []
    for k in range(8):
        a = 2 * PI * k / 8 + PI / 8
        q0 = C(5.28, (math.cos(a), math.sin(a)), 0.44)
        for da in (-0.25, 0.25):
            mm.append((q0, C(6.02, (math.cos(a + da), math.sin(a + da)), 0.56), 0.022))
    cyls('Трубы моторамы', mm, STL, seg=8, parent=gr)
    cyls('Амортизаторы крепления мотора', [(C(5.24, (math.cos(2 * PI * k / 8 + PI / 8), math.sin(2 * PI * k / 8 + PI / 8)), 0.44), C(5.32, (math.cos(2 * PI * k / 8 + PI / 8), math.sin(2 * PI * k / 8 + PI / 8)), 0.44), 0.04) for k in range(8)], BLK, seg=10, parent=gr)
    # винт Hamilton Standard Hydromatic
    gp = group('Винт Hamilton Standard', (1.0, 0, 0), ge)
    revolve('Колпак механизма шага', [(3.62, 0.02), (3.66, 0.09), (3.74, 0.14), (3.84, 0.16), (3.92, 0.16)], ax, STL, seg=28, parent=gp, cap0=True)
    revolve('Втулка винта', [(3.90, 0.20), (3.95, 0.23), (4.06, 0.23), (4.10, 0.17)], ax, STL, seg=28, parent=gp, cap0=True, cap1=True)
    for k in range(3):
        a = math.radians(90 + k * 120 + 25)
        u = np.array([0, math.cos(a), math.sin(a)]); v = np.array([0, -math.sin(a), math.cos(a)]); axv = np.array([1.0, 0, 0])
        c0 = np.array([-3.99, yc, ZE])
        cyl('Стакан лопасти', tuple(c0 + u * 0.15), tuple(c0 + u * 0.34), 0.085, STL, seg=18, parent=gp)
        prof = [(0.32, 0.14, 0.40, 1.30), (0.42, 0.22, 0.22, 1.10), (0.6, 0.27, 0.13, 0.90), (0.9, 0.28, 0.10, 0.70), (1.2, 0.27, 0.085, 0.55),
                (1.45, 0.24, 0.075, 0.46), (1.60, 0.21, 0.07, 0.42)]
        loft_blade('Лопасть', c0, u, v, axv, prof, PROP, parent=gp)
        loft_blade('Жёлтая законцовка лопасти', c0, u, v, axv, [(1.598, 0.21, 0.07, 0.42), (1.68, 0.17, 0.07, 0.40), (1.715, 0.08, 0.08, 0.39)], TIPY, parent=gp)
HS.append(('Двигатели R-2600', (-4.7, YE + 0.9, ZE + 0.3), 'Wright R-2600-23 Twin Cyclone: двухрядная звезда из 14 цилиндров воздушного охлаждения, около 1600 л. с. Спереди редуктор, сзади нагнетатель и агрегаты, мотор висит на моторамe.'))
HS.append(('Винты', (-3.9, YE, ZE + 1.75), 'Трёхлопастные винты изменяемого шага Hamilton Standard Hydromatic. Шаг меняет гидравлический механизм в колпаке втулки.'))

# ================================================================ 11 мотогондолы: каркас, маслобаки, противопожарные перегородки
g_nac = group('11 • Мотогондолы: каркас и маслобаки', (0, 0, -0.6))
NAC = [(5.45, 1.42, 1.44, 1.95), (6.5, 1.40, 1.46, 1.94), (7.5, 1.26, 1.36, 1.88), (8.3, 0.96, 1.02, 1.78), (8.9, 0.56, 0.58, 1.66), (9.42, 0.06, 0.08, 1.56)]
NB = {sd: OBody(NAC, sd * YE, p=2.2) for sd in (1, -1)}
def under_nac(sd):
    return lambda p: p[2] - (NB[sd].sec(-p[0])[2] - 0.12)
NFR = [5.6, 6.05, 6.6, 7.2, 7.8, 8.4, 8.9]
for sd in (1, -1):
    gnf = group('Мотогондола ' + ('левая' if sd > 0 else 'правая'), (0, sd * 0.4, 0), g_nac)
    for s in NFR:
        if 6.0 < s < 8.5:  # ниша шасси снизу открыта
            NB[sd].ring('Шпангоут мотогондолы', s, 0.04, 0.025, FR, th0=math.radians(-55), th1=math.radians(235), seg=36, parent=gnf)
        else:
            NB[sd].ring('Шпангоут мотогондолы', s, 0.05 if s == 6.05 else 0.035, 0.03, STL if s == 6.05 else FR, seg=40, parent=gnf)
    for th in (math.radians(20), math.radians(60), math.radians(90), math.radians(120), math.radians(160), math.radians(205), math.radians(335)):
        NB[sd].stringer('Стрингер мотогондолы', th, 5.5, 9.1, FR, h=0.025, b=0.018, ns=12, parent=gnf)
    plate('Противопожарная перегородка', [NB[sd].pt(6.05, a, 0.04) for a in np.linspace(0, 2 * PI, 40, endpoint=False)], 0.012, STL, normal=(1, 0, 0), parent=gnf)
    Bo = OBody([(5.62, 0.60, 0.30, 2.42), (5.80, 0.66, 0.34, 2.42), (5.98, 0.60, 0.30, 2.42)], sd * YE, p=2.6)
    Bo.patch('Маслобак', 5.62, 5.98, 0, 2 * PI, OILT, ns=6, nt=28, parent=gnf)
    cyl('Горловина маслобака', (-5.8, sd * YE + 0.12, 2.58), (-5.8, sd * YE + 0.12, 2.64), 0.035, STL, parent=gnf)
    tube('Маслопровод', [(-5.62, sd * YE - 0.2, 2.35), (-5.45, sd * YE - 0.25, 2.2), (-5.35, sd * YE - 0.25, ZE + 0.15)], 0.02, CU, parent=gnf)
    tube('Бензопровод', [(-6.05, sd * (YE - 0.4), 2.25), (-5.70, sd * (YE - 0.35), 2.30), (-5.40, sd * YE, ZE + 0.45)], 0.016, CU, parent=gnf)

# ================================================================ 07 оперение
g_emp = group('07 • Оперение', (-2.4, 0, 1.3))
FIN = [(2.40, 11.75, 2.90, 0, 0.11), (3.2, 12.10, 2.45, 0, 0.11), (4.0, 12.38, 2.05, 0, 0.10), (4.6, 12.55, 1.75, 0, 0.10), (5.0, 12.78, 1.35, 0, 0.09),
       (5.2, 13.00, 0.95, 0, 0.085), (5.30, 13.25, 0.45, 0, 0.08)]
F = Surf(FIN, vertical=True)
XR = 0.70
gkl = group('Киль', (0, 0, 0.45), g_emp)
F.spar('Лонжерон киля', 0.25, 2.45, 5.15, STL, parent=gkl); F.spar('Задний лонжерон киля', 0.68, 2.45, 5.1, STL, parent=gkl)
for u in np.arange(2.75, 5.15, 0.30):
    F.rib('Нервюра киля', float(u), 0.02, 0.68, FR, parent=gkl); rib_holes(F, float(u), (0.38, 0.52), gkl)
grn = group('Руль направления', (-0.45, 0, 0.1), g_emp)
rud = F.solid('Руль направления', 2.50, 5.18, XR + 0.005, 0.995, OD[0], parent=grn); paint(rud, lambda p: 1.0)
tb = F.solid('Триммер руля направления', 2.70, 3.40, 0.90, 0.997, OD[0], parent=rud, nx=6); paint(tb, lambda p: 1.0)
for u in (2.8, 3.7, 4.6):
    p = np.array(F.pt(u, XR, 1)); cyl('Петля руля', (p[0] + 0.04, 0, u), (p[0] - 0.05, 0, u), 0.014, STL, parent=grn)
ZS = 2.50
def sz(y): return ZS + y * 0.13
STAB = [(0.5, 12.42, 2.00, sz(0.5), 0.11), (1.5, 12.67, 1.69, sz(1.5), 0.10), (2.5, 12.89, 1.24, sz(2.5), 0.09), (3.0, 13.04, 0.82, sz(3.0), 0.085),
        (3.25, 13.25, 0.30, sz(3.25), 0.08)]
XE = 0.66
TS = {}
gst = group('Стабилизатор', (0, 0, 0.55), g_emp); gel = group('Рули высоты', (-0.5, 0, 0.55), g_emp)
for side in (1, -1):
    S = Surf(STAB, side=side); TS[side] = S
    S.spar('Лонжерон стабилизатора', 0.25, 0.5, 3.1, STL, parent=gst); S.spar('Задний лонжерон', XE - 0.02, 0.5, 3.05, STL, flange=0.04, parent=gst)
    for u in np.arange(0.75, 3.1, 0.32):
        S.rib('Нервюра стабилизатора', float(u), 0.02, XE - 0.02, FR, parent=gst); rib_holes(S, float(u), (0.35, 0.48), gst)
    el = S.solid('Руль высоты', 0.55, 3.15, XE + 0.005, 0.995, OD[0], parent=gel); paint(el, wing_under(S))
    tbe = S.solid('Триммер руля высоты', 0.75, 1.55, 0.90, 0.997, OD[0], parent=el, nx=6); paint(tbe, wing_under(S))
HS.append(('Оперение', TS[1].pt(1.8, 0.5, 1), 'Однокилевое оперение: стабилизатор с поперечным V и рулями высоты, высокий киль с рулём направления. На всех рулях — триммеры.'))

# ================================================================ 10 шасси
g_gear = group('10 • Шасси', (0, 0, -1.5))
SN = 2.20; RN = 0.33
gnw = group('Носовая опора', (0.7, 0, 0), g_gear)
cyl('Цилиндр амортизатора', (-SN + 0.08, 0, 1.22), (-SN + 0.02, 0, 0.78), 0.06, GEAR, seg=16, parent=gnw)
cyl('Шток амортизатора', (-SN + 0.02, 0, 0.80), (-SN, 0, 0.55), 0.042, CHROME, seg=14, parent=gnw)
box('Траверса вилки', (-SN, 0, 0.56), (0.10, 0.30, 0.05), GEAR, parent=gnw)
for sg in (1, -1): box('Щека вилки', (-SN - 0.02, sg * 0.13, 0.44), (0.07, 0.025, 0.24), GEAR, parent=gnw)
cyls('Шлиц-шарнир', [((-SN - 0.06, 0, 0.75), (-SN - 0.12, 0, 0.66), 0.012), ((-SN - 0.12, 0, 0.66), (-SN - 0.05, 0, 0.58), 0.012)], STL, parent=gnw)
cyl('Подкос носовой опоры', (-SN + 0.03, 0, 0.95), (-SN + 0.62, 0, 1.25), 0.026, GEAR, parent=gnw)
cyl('Цилиндр уборки', (-SN - 0.10, 0, 1.10), (-SN - 0.70, 0, 1.30), 0.03, STL, parent=gnw)
cyl('Ось колеса', (-SN - 0.02, -0.15, RN), (-SN - 0.02, 0.15, RN), 0.022, STL, parent=gnw)
wheel('Колесо носовой опоры', (-SN - 0.02, 0, RN), RN, 0.17, TYRE, HUB, parent=gnw)
for sg in (1, -1):
    d = plate('Створка ниши носовой опоры', [(-1.75, sg * 0.24, 1.20), (-2.85, sg * 0.24, 1.10), (-2.85, sg * 0.26, 0.72), (-1.75, sg * 0.26, 0.86)], 0.012, GR[0], normal=(0, 1, 0), parent=gnw)
plate('Ниша носовой опоры', [(-1.75, 0.22, 1.30), (-2.85, 0.22, 1.18), (-2.85, -0.22, 1.18), (-1.75, -0.22, 1.30)], 0.01, DARK, parent=gnw)
SG = 6.30; RW = 0.56
for side in (1, -1):
    gm = group('Основная опора ' + ('левая' if side > 0 else 'правая'), (0, side * 0.6, 0), g_gear)
    y = side * YE
    cyl('Цилиндр амортизатора', (-SG + 0.12, y, 2.05), (-SG + 0.04, y, 1.05), 0.085, GEAR, seg=18, parent=gm)
    cyl('Шток амортизатора', (-SG + 0.04, y, 1.08), (-SG, y, 0.80), 0.060, CHROME, seg=16, parent=gm)
    box('Траверса вилки', (-SG, y, 0.80), (0.14, 0.50, 0.08), GEAR, parent=gm)
    for sg in (1, -1): box('Щека вилки', (-SG - 0.02, y + sg * 0.22, 0.66), (0.09, 0.03, 0.30), GEAR, parent=gm)
    cyls('Шлиц-шарнир', [((-SG + 0.10, y, 1.02), (-SG + 0.20, y, 0.92), 0.014), ((-SG + 0.20, y, 0.92), (-SG + 0.08, y, 0.82), 0.014)], STL, parent=gm)
    cyl('Ось колеса', (-SG - 0.02, y - 0.2, RW), (-SG - 0.02, y + 0.2, RW), 0.03, STL, parent=gm)
    for sg in (1, -1):
        cyl('Боковой подкос', (-SG + 0.06, y, 1.45), (-SG + 0.0, y + sg * 0.48, 2.12), 0.026, GEAR, parent=gm)
    cyl('Складывающийся подкос (нижнее звено)', (-SG + 0.06, y, 1.30), (-7.05, y, 1.55), 0.032, GEAR, parent=gm)
    cyl('Складывающийся подкос (верхнее звено)', (-7.05, y, 1.55), (-7.75, y, 2.10), 0.032, GEAR, parent=gm)
    cyl('Шарнир подкоса', (-7.05, y - 0.06, 1.55), (-7.05, y + 0.06, 1.55), 0.045, STL, parent=gm)
    cyl('Цилиндр уборки', (-6.45, y + side * 0.10, 2.15), (-7.0, y + side * 0.10, 1.60), 0.038, STL, parent=gm)
    cyl('Шток цилиндра уборки', (-7.0, y + side * 0.10, 1.60), (-7.05, y + side * 0.06, 1.55), 0.02, CHROME, parent=gm)
    box('Узел крепления стойки', (-SG + 0.12, y, 2.12), (0.22, 1.0, 0.10), STL, parent=gm)
    tube('Тормозной шланг', [(-SG + 0.20, y, 2.0), (-SG + 0.14, y + side * 0.06, 1.2), (-SG + 0.06, y + side * 0.16, 0.85), (-SG - 0.02, y + side * 0.16, 0.62)], 0.008, BLK, seg=6, parent=gm)
    wheel('Колесо основной опоры', (-SG - 0.02, y, RW), RW, 0.32, TYRE, HUB, parent=gm)
    cyl('Тормозной барабан', (-SG - 0.02, y - side * 0.17, RW), (-SG - 0.02, y - side * 0.11, RW), 0.24, STL, seg=20, parent=gm)
    NBs = NB[side]
    for nmd, th_h, ang in (('левая', math.radians(305), math.radians(85)), ('правая', math.radians(235), math.radians(-85))):
        ss = np.linspace(6.08, 8.40, 12); ts = np.linspace(th_h, math.radians(270), 5)
        def dp(s_, t_, th_h=th_h, ang=ang):
            p_ = np.array(NBs.pt(s_, t_)); h_ = np.array(NBs.pt(s_, th_h)); d_ = p_ - h_; ca, sa = math.cos(ang), math.sin(ang)
            return (p_[0], h_[1] + d_[1] * ca - d_[2] * sa, h_[2] + d_[1] * sa + d_[2] * ca)
        dd = paint(mesh(f'Створка ниши шасси, {nmd}', [dp(s_, t_) for s_ in ss for t_ in ts], grid_faces(len(ss), len(ts)), GR[0], gm), lambda q: -1.0)
        mesh('Внутренняя сторона створки', [tuple(np.array(dp(s_, t_)) + np.array([0, -0.012 if nmd == 'левая' else 0.012, 0])) for s_ in ss for t_ in ts],
             grid_faces(len(ss), len(ts), flip=True), FR, dd)
        hp = np.array(NBs.pt(6.7, th_h)); fp = np.array(dp(6.7, math.radians(270)))
        cyls('Тяга створки', [(tuple(hp + (fp - hp) * 0.6), tuple(np.array([-6.7, y, 1.75])), 0.012)], STL, parent=dd)
    plate('Ниша шасси (свод)', [(-6.05, y + 0.48, 1.95), (-8.45, y + 0.36, 1.85), (-8.45, y - 0.36, 1.85), (-6.05, y - 0.48, 1.95)], 0.01, DARK, parent=gm)
HS.append(('Шасси', (-SG, YE + 0.7, 1.0), 'Трёхопорное шасси с носовым колесом. Основные опоры с масляно-воздушными амортизаторами убираются назад в мотогондолы гидроцилиндрами, носовая — назад в фюзеляж.'))

# ================================================================ обшивка
g_skin = group('12 • Обшивка', (0, 0, 0)); g_cut = group('13 • Обшивка разреза', (0, 0, 0))
BANDS = [(0.30, 0.9), (0.9, 1.8), (1.8, COCK[0]), (COCK[0], COCK[1]), (COCK[1], BAY[0]), (BAY[0], BAY[1]), (BAY[1], 8.4), (8.4, 9.3), (9.3, SPLIT),
         (SPLIT, 11.6), (11.6, 12.8), (12.8, 14.0), (14.0, 14.85)]
k = 0
for (s0, s1) in BANDS:
    for nm, t0, t1 in QUAD:
        pieces = [(t0, t1)]
        if (s0, s1) == COCK and nm.startswith('верх'): pieces = [(t0, CAB_TH[0])] if t0 == 0 else [(CAB_TH[1], t1)]
        if (s0, s1) == BAY and nm.startswith('низ'): pieces = [(t0, math.radians(240))] if nm == 'низ правая' else [(math.radians(300), t1)]
        for a0, a1 in pieces:
            k += 1
            p = np.array(B.pt((s0 + s1) / 2, (a0 + a1) / 2)); w, h, zc = B.sec((s0 + s1) / 2)
            v = p - np.array([-(s0 + s1) / 2, 0, zc]); v[0] = 0; v = v / max(np.linalg.norm(v), 1e-6) * 0.5
            if s0 >= SPLIT - 1e-6: v = v + np.array([-1.0, 0, 0])
            name = f'Панель фюзеляжа {k}: {nm} сторона, s {s0:.2f}–{s1:.2f} м'
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and nm.endswith('левая') and s0 >= 0.89 and s1 <= 14.01: continue
                pn = B.patch(name, s0, s1, a0, a1, OD[k % 2], parent=root, explode=v, gap=0.006, ns=max(4, int((s1 - s0) / 0.09) + 2))
                paint(pn, under_fus, OD[k % 2], GR[k % 2])
                # заклёпочные швы по шпангоутам
                rr = w / 2; items = []
                for sx in [x for x in FR_S if s0 + 0.04 < x < s1 - 0.04]:
                    for th in np.linspace(a0 + 0.05, a1 - 0.05, max(3, int((a1 - a0) * rr / 0.09))):
                        q = np.array(B.pt(sx, th, -0.001)); c = np.array([-sx, 0, B.sec(sx)[2]]); n = q - c; n[0] = 0; n /= np.linalg.norm(n)
                        items.append((tuple(q - n * 0.003), tuple(q + n * 0.002), 0.006))
                if items: cyls('Заклёпки', items, DUR, seg=3, parent=pn, smooth=True)
                if (s0, s1) == (SPLIT, 11.6) and nm in ('верх левая', 'верх правая'):
                    sd = 1 if nm == 'верх левая' else -1
                    def mf(a, b, lift, sd=sd):
                        s_ = 10.95 + a * sd; z_ = 1.98 + b; w_, h_, zc_ = B.sec(s_)
                        q_ = min(abs((z_ - zc_) / (h_ / 2)), 0.999); si = math.copysign(q_ ** (B.p / 2), z_ - zc_); th = math.asin(si)
                        if sd < 0: th = PI - th
                        return B.pt(s_, th, -lift)
                    insignia(mf, 0.42, pn)
# остекление в обшивке: боковые окна носового отсека и кабины стрелка
for sd in (1, -1):
    for s_c, z_c, R_ in ((9.75, 2.35, 0.14),):
        def mfw(a, b, lift, sd=sd, s_c=s_c, z_c=z_c):
            s_ = s_c + a; z_ = z_c + b; w_, h_, zc_ = B.sec(s_)
            q_ = min(abs((z_ - zc_) / (h_ / 2)), 0.999); si = math.copysign(q_ ** (B.p / 2), z_ - zc_); th = math.asin(si)
            if sd < 0: th = PI - th
            return B.pt(s_, th, -lift)
        decal('Окно', [[(x * 1.5, y) for x, y in circle2(R_, 24)]], lambda a, b, f=mfw: f(a, b, 0.004), GLD, g_skin)
# мотогондолы: кольцо капота, капот, створки, юбка, гондола
def nax(sd): return (sd * YE, ZE)
for sd in (1, -1):
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and sd > 0: continue
        ex_c = (1.0, sd * 0.6, 0.4); ex_n = (0, sd * 0.9, -0.6)
        lip = revolve('Кольцо капота', [(4.02, 0.56), (4.04, 0.62), (4.10, 0.67), (4.20, 0.70)], nax(sd), OD[0], seg=48, parent=root, explode=ex_c)
        paint(lip, lambda p, sd=sd: p[2] - (ZE - 0.25))
        revolve('Внутренняя обечайка капота', [(4.02, 0.56), (4.12, 0.57), (4.30, 0.58)], nax(sd), DARK, seg=40, parent=lip)
        for qn, a0, a1 in (('верхняя', PI / 4, 3 * PI / 4), ('левая', -PI / 4, PI / 4), ('нижняя', 5 * PI / 4, 7 * PI / 4), ('правая', 3 * PI / 4, 5 * PI / 4)):
            As = np.linspace(a0 + 0.006, a1 - 0.006, 14); Ps = spline([(4.205, 0.70), (4.6, 0.72), (5.0, 0.72), (5.27, 0.705)], 12)
            V = [(-s, sd * YE + r * math.cos(a), ZE + r * math.sin(a)) for s, r in Ps for a in As]
            cp = mesh(f'Капот, {qn} панель', V, grid_faces(len(Ps), len(As)), OD[0], root, explode=(0.9, sd * 0.5 + 0.6 * math.cos((a0 + a1) / 2), 0.6 * math.sin((a0 + a1) / 2)))
            paint(cp, lambda p: p[2] - (ZE - 0.25))
            if qn == 'верхняя':
                scp = revolve('Воздухозаборник карбюратора', [(4.45, 0.10), (4.55, 0.13), (4.9, 0.13), (5.2, 0.06)], (sd * YE, ZE + 0.72), OD[0], seg=16, parent=cp)
                revolve('Вход воздухозаборника', [(4.44, 0.085), (4.46, 0.09)], (sd * YE, ZE + 0.72), DARK, seg=16, parent=scp, cap0=True)
                cyls('Замки капота', [((-s, sd * YE + 0.72 * math.cos(a), ZE + 0.72 * math.sin(a)), (-s, sd * YE + 0.735 * math.cos(a), ZE + 0.735 * math.sin(a)), 0.012) for s in (4.5, 4.9) for a in (a0, a1)], STL, parent=cp)
        # створки капота (юбка), приоткрыты
        fl = []
        nfl = 18
        for j in range(nfl):
            a = 2 * PI * (j + 0.5) / nfl; da = PI / nfl * 0.92
            r0 = 0.705; r1 = 0.79
            pts = [(-5.28, r0, a - da), (-5.28, r0, a + da), (-5.62, r1, a + da * 0.95), (-5.62, r1, a - da * 0.95)]
            fl.append([(x, sd * YE + r * math.cos(t), ZE + r * math.sin(t)) for x, r, t in pts])
        V = []; Fq = []
        for P_ in fl:
            b = len(V); V += P_; Fq += [(b, b + 1, b + 2, b + 3), (b + 3, b + 2, b + 1, b)]
        cf = mesh('Створки капота (приоткрыты)', V, Fq, OD[0], root, smooth=False, explode=(0.5, sd * 0.8, 0.2))
        paint(cf, lambda p: p[2] - (ZE - 0.25))
        cyls('Тяги створок', [((-5.30, sd * YE + 0.66 * math.cos(2 * PI * (j + 0.5) / nfl), ZE + 0.66 * math.sin(2 * PI * (j + 0.5) / nfl)),
                               (-5.52, sd * YE + 0.74 * math.cos(2 * PI * (j + 0.5) / nfl), ZE + 0.74 * math.sin(2 * PI * (j + 0.5) / nfl)), 0.007) for j in range(0, nfl, 2)], STL, parent=cf)
        sk = revolve('Юбка капота', [(5.40, 0.705), (5.47, 0.715), (5.58, 0.72)], nax(sd), DARK, seg=40, parent=cf)
        # гондола: четверти, снизу — вырез ниши шасси
        NBs = NB[sd]
        segs = [(5.55, 6.05, 0, 2 * PI), (6.05, 8.45, math.radians(-55), math.radians(235)), (8.45, 9.40, 0, 2 * PI)]
        for i, (s0, s1, a0, a1) in enumerate(segs):
            for j, (b0, b1) in enumerate(((a0, (a0 + a1) / 2), ((a0 + a1) / 2, a1))):
                pp = NBs.patch(f'Обшивка мотогондолы {i * 2 + j + 1}', s0, s1, b0, b1, OD[0], parent=root, explode=ex_n, gap=0.004,
                               ns=max(4, int((s1 - s0) / 0.1) + 2), nt=max(6, int((b1 - b0) * 10)))
                paint(pp, under_nac(sd))
for side in (1, -1):
    W = WS[side]; nmS = 'левая' if side > 0 else 'правая'
    spans = [(0.7, 2.0), (2.0, 3.3), (3.3, 4.6), (4.6, 7.3), (7.3, 9.25)]
    for p, face, cut in skin_surface(W, f'Обшивка крыла: {nmS} половина', spans, XH, OD, g_skin, g_cut, cut_faces=((1,) if side > 0 else ()), tip=9.34, ex_out=1.6):
        paint(p, wing_under(W), OD[0], GR[0])
        for ch in list(p.children):
            if ch.type == 'MESH': paint(ch, wing_under(W), OD[0], GR[0])
        import re; i = int(re.search(r'панель (\d+)', p.name).group(1)) - 1; u0, u1 = spans[i]
        rivets_surf(W, [(u, xc, face) for xc in (0.20, 0.62) for u in np.linspace(u0 + 0.05, u1 - 0.05, max(2, int((u1 - u0) / 0.09)))]
                    + [(u, xc, face) for u in RIBS if u0 + 0.05 < u < u1 - 0.05 for xc in np.linspace(0.05, 0.70, 9)], p)
        if (side > 0 and face > 0 and 'панель 4' in p.name) or (side < 0 and face < 0 and 'панель 4' in p.name):
            uc = 5.9; le, c, off, t = W.st(uc); sc = le + 0.42 * c
            def mw(a, b, lift, W=W, face=face, sc=sc):
                u = uc + a; s_ = sc - b; le_, c_, o_, t_ = W.st(u); xc = (s_ - le_) / c_
                q = np.array(W.pt(u, xc, face)); return tuple(q + np.array([0, 0, face * lift]))
            insignia(mw, 0.55, p)
for p, face, cut in skin_surface(F, 'Обшивка киля', [(2.40, 3.9), (3.9, 5.18)], XR, OD, g_skin, g_cut, cut_faces=(1,), tip=5.30, nx=20):
    paint(p, lambda q: 1.0)
    for ch in list(p.children):
        if ch.type == 'MESH': paint(ch, lambda q: 1.0)
    if 'панель 2' in p.name or 'панель 1' in p.name:
        for txt, sc_, zc_, H in (('321476', 13.02, 4.02, 0.20), ('T', 13.08, 4.62, 0.36)):
            if not (('панель 2' in p.name) == (zc_ > 3.9)): continue
            def mfin(a, b, lift, face=face, sc_=sc_, zc_=zc_):
                s_ = sc_ + a * face; z_ = zc_ + b; le_, c_, o_, t_ = F.st(z_); xc = (s_ - le_) / c_
                q = np.array(F.pt(z_, min(max(xc, 0.01), 0.99), face)); return tuple(q + np.array([0, face * lift, 0]))
            decal('Бортовой номер' if txt != 'T' else 'Буква на киле', text_polys(txt, H), lambda a, b, f=mfin: f(a, b, 0.006), YEL, p, sub=1)
for side in (1, -1):
    for p, face, cut in skin_surface(TS[side], f'Обшивка стабилизатора: {"левая" if side > 0 else "правая"} половина', [(0.5, 1.8), (1.8, 3.15)], XE, OD, g_skin, g_cut,
                 cut_faces=((1,) if side > 0 else ()), tip=3.25, nx=16):
        paint(p, wing_under(TS[side]), OD[0], GR[0])
        for ch in list(p.children):
            if ch.type == 'MESH': paint(ch, wing_under(TS[side]), OD[0], GR[0])
HS.append(('Обшивка и окраска', B.pt(7.0, math.radians(35)), 'Окраска ВВС США: оливковый верх, серый низ, опознавательные знаки образца 1943 года, серийный номер на киле. В режиме «Разрез» сняты левый борт, верх левой половины крыла и левая мотогондола.'))

tri_report()
finish(OUT, 'a-20', HS, set(), 'a-20')
