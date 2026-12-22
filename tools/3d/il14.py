# Ил-14П: пассажирский самолёт ОКБ С. В. Ильюшина (1950), два звездообразных мотора АШ-82Т с винтами АВ-50.
# Конструктивная модель со съёмной обшивкой. Обводы сняты с чертежа трёх видов «Форсажа» (33,47 px/м):
# длина ≈21,3 м, размах 31,7 м, фюзеляж ≈3,0 × 2,8 м. Расстановка шпангоутов, нервюр и кресел учебная.
# Запуск: python3 il14.py -- <папка вывода>
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from jetlib import reset, mat, spline
from structlib import *

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/il14'
os.makedirs(OUT, exist_ok=True)
reset()

# ---------------------------------------------------------------- материалы
WHITE = [mat('Окраска: белый верх', (0.90, 0.90, 0.89), 0.05, 0.32), mat('Окраска: белый верх, лист 2', (0.87, 0.875, 0.87), 0.05, 0.35)]
METAL = [mat('Дюралевая обшивка', (0.72, 0.73, 0.75), 0.85, 0.30), mat('Дюралевая обшивка, лист 2', (0.66, 0.67, 0.69), 0.85, 0.34),
         mat('Дюралевая обшивка, лист 3', (0.76, 0.765, 0.76), 0.82, 0.28)]
BLUE = mat('Окраска: синяя полоса и надписи', (0.05, 0.14, 0.40), 0.1, 0.38)
RED = mat('Флаг: красный', (0.62, 0.05, 0.04), 0.0, 0.5)
GOLD = mat('Флаг: золотой', (0.90, 0.68, 0.15), 0.3, 0.45)
FR = mat('Силовой набор (грунт)', (0.58, 0.60, 0.45), 0.2, 0.6)
DUR = mat('Дюраль', (0.66, 0.67, 0.69), 0.85, 0.35)
STL = mat('Сталь', (0.42, 0.43, 0.45), 0.9, 0.35)
ENG = mat('Цилиндры (чёрная эмаль)', (0.10, 0.10, 0.11), 0.5, 0.5)
ALU = mat('Картер, головки цилиндров', (0.60, 0.61, 0.62), 0.9, 0.3)
CASE = mat('Картер редуктора (серая эмаль)', (0.38, 0.40, 0.42), 0.5, 0.45)
EXH = mat('Выхлопной коллектор', (0.40, 0.25, 0.16), 0.7, 0.6)
WIRE = mat('Провода зажигания', (0.55, 0.45, 0.30), 0.1, 0.7)
CU = mat('Медные трубки', (0.62, 0.38, 0.22), 0.9, 0.35)
DARK = mat('Ниша, тёмный объём', (0.08, 0.08, 0.09), 0.2, 0.75)
HOLE = mat('Отверстия облегчения', (0.24, 0.25, 0.19), 0.1, 0.8)
CAB = mat('Кабина (серо-зелёная)', (0.33, 0.39, 0.36), 0.1, 0.65)
BLK = mat('Приборы, чёрная эмаль', (0.06, 0.06, 0.07), 0.1, 0.5)
DIAL = mat('Шкала прибора', (0.85, 0.85, 0.80), 0.0, 0.4)
GL = mat('Остекление кабины', (0.55, 0.68, 0.75), 0.0, 0.05, 0.25)
GLW = mat('Стекло иллюминатора', (0.20, 0.28, 0.34), 0.0, 0.05, 0.45)
TYRE = mat('Шина', (0.05, 0.05, 0.05), 0.0, 0.85)
HUB = mat('Колёсный диск', (0.55, 0.56, 0.58), 0.7, 0.4)
GEAR = mat('Стойки шасси', (0.62, 0.63, 0.65), 0.9, 0.28)
CHROME = mat('Шток амортизатора', (0.85, 0.86, 0.88), 1.0, 0.12)
TANK = mat('Топливный бак', (0.45, 0.35, 0.22), 0.3, 0.7)
OILT = mat('Маслобак', (0.42, 0.33, 0.18), 0.3, 0.6)
SEAT = mat('Кресла экипажа (кожа)', (0.28, 0.20, 0.14), 0.0, 0.7)
SEATM = mat('Обивка кресел салона', (0.20, 0.27, 0.42), 0.0, 0.85)
COVER = mat('Белые чехлы подголовников', (0.92, 0.91, 0.86), 0.0, 0.8)
FLOOR = mat('Пол салона', (0.36, 0.31, 0.26), 0.0, 0.8)
CARPET = mat('Ковровая дорожка', (0.48, 0.10, 0.10), 0.0, 0.9)
PART = mat('Перегородки и отделка', (0.78, 0.74, 0.64), 0.0, 0.7)
WOOD = mat('Столы (полированное дерево)', (0.42, 0.25, 0.13), 0.1, 0.45)
BAG = [mat('Багаж: коричневый', (0.36, 0.22, 0.12), 0.0, 0.7), mat('Багаж: серый', (0.40, 0.42, 0.42), 0.1, 0.6), mat('Багаж: зелёный', (0.22, 0.30, 0.22), 0.0, 0.7)]
PROP = mat('Лопасти винта', (0.08, 0.08, 0.085), 0.3, 0.55)
TIPY = mat('Законцовки лопастей', (0.85, 0.72, 0.10), 0.0, 0.5)
NAVR = mat('Аэронавигационный огонь, красный', (0.8, 0.05, 0.05), 0.0, 0.2)
NAVG = mat('Аэронавигационный огонь, зелёный', (0.05, 0.7, 0.2), 0.0, 0.2)
NAVW = mat('Хвостовой огонь, белый', (0.95, 0.95, 0.9), 0.0, 0.2)
HS = []
BOXF = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
OD = WHITE; GR = METAL

# ---------------------------------------------------------------- вспомогательные построители (как в a20.py)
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


_rev = revolve
def revolve(name, profile, axis_pt, material, seg=40, parent=None, explode=None, cap0=False, cap1=False, n=None):
    return _rev(name, profile, axis_pt, material, seg, parent, explode, cap0, cap1, n or max(len(profile) * 3, 8))

# ---------------------------------------------------------------- шрифт для надписей (сетка 1 × 2)
GLY = {'0': [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 0)]], '1': [[(0.5, 0), (0.5, 2)], [(0.15, 1.65), (0.5, 2)]],
       '2': [[(0, 2), (1, 2), (1, 1), (0, 1), (0, 0), (1, 0)]], '3': [[(0, 2), (1, 2), (1, 0), (0, 0)], [(0.25, 1), (1, 1)]],
       '4': [[(0, 2), (0, 1), (1, 1)], [(0.8, 2), (0.8, 0)]], '5': [[(1, 2), (0, 2), (0, 1), (1, 1), (1, 0), (0, 0)]],
       '6': [[(1, 2), (0, 2), (0, 0), (1, 0), (1, 1), (0, 1)]], '7': [[(0, 2), (1, 2), (0.4, 0)]], '8': [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 0)], [(0, 1), (1, 1)]],
       '9': [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 1), (1, 1)]], '-': [[(0.15, 1), (0.85, 1)]],
       'С': [[(1, 2), (0, 2), (0, 0), (1, 0)]], 'Р': [[(0, 0), (0, 2), (1, 2), (1, 1), (0, 1)]], 'А': [[(0, 0), (0.5, 2), (1, 0)], [(0.22, 0.85), (0.78, 0.85)]],
       'Э': [[(0, 2), (1, 2), (1, 0), (0, 0)], [(0.3, 1), (1, 1)]], 'О': [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 0)]],
       'Ф': [[(-0.1, 0.5), (1.1, 0.5), (1.1, 1.6), (-0.1, 1.6), (-0.1, 0.5)], [(0.5, 0), (0.5, 2)]], 'Л': [[(-0.05, 0), (0.4, 2), (1, 2), (1, 0)]],
       'Т': [[(0, 2), (1, 2)], [(0.5, 2), (0.5, 0)]]}

class Acc:
    """Много простых деталей одним объектом."""
    def __init__(self): self.V = []; self.F = []
    def obox(self, c, ax, ay, size):
        ax = np.array(ax, float); ax /= np.linalg.norm(ax); ay = np.array(ay, float); ay -= ax * np.dot(ax, ay); ay /= np.linalg.norm(ay)
        az = np.cross(ax, ay); c = np.array(c, float); sx, sy, sz = [v / 2 for v in size]; b = len(self.V)
        self.V += [tuple(c + ax * x + ay * y + az * z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
        self.F += [tuple(b + i for i in f) for f in BOXF]
    def box(self, c, size): self.obox(c, (1, 0, 0), (0, 1, 0), size)
    def cyl(self, p1, p2, r, seg=8, r2=None):
        p1 = np.array(p1, float); p2 = np.array(p2, float); d = p2 - p1; d /= np.linalg.norm(d)
        a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0]); u = np.cross(d, a); u /= np.linalg.norm(u); v = np.cross(d, u)
        b = len(self.V)
        for p, rr in ((p1, r), (p2, r if r2 is None else r2)):
            for j in range(seg):
                t = 2 * PI * j / seg; self.V.append(tuple(p + rr * (math.cos(t) * u + math.sin(t) * v)))
        self.F += [(b + j, b + (j + 1) % seg, b + seg + (j + 1) % seg, b + seg + j) for j in range(seg)]
        self.F.append(tuple(b + j for j in range(seg))[::-1]); self.F.append(tuple(b + seg + j for j in range(seg)))
    def quad(self, pts):
        b = len(self.V); self.V += [tuple(p) for p in pts]; self.F.append(tuple(range(b, b + len(pts))))
    def emit(self, name, material, parent, smooth=False):
        if not self.V: return None
        return mesh(name, self.V, self.F, material, parent, smooth=smooth)

class HSurf(Surf):
    """Поверхность с прямой осью руля s = sh: параметр xc ∈ [0, XR] ложится на часть хорды до оси, [XR, 1] — на руль."""
    def __init__(self, stations, sh, XR, vertical=False, side=1):
        Surf.__init__(self, stations, vertical, side); self.sh = sh; self.XR = XR
    def xphys(self, u, xc):
        le, c, off, t = self.st(u); h = min(max((self.sh - le) / c, 0.25), 0.9)
        return xc / self.XR * h if xc <= self.XR else h + (xc - self.XR) / (1 - self.XR) * (1 - h)
    def ptp(self, u, x, face, inset=0.0):
        le, c, off, t = self.st(u)
        hh = max(half_t(x, t) * c - inset, 0.0005); X = -(le + x * c)
        if self.v: return (X, off + face * hh, u)
        return (X, self.side * u, off + face * hh)
    def pt(self, u, xc, face, inset=0.0):
        return self.ptp(u, self.xphys(u, xc), face, inset)

def bez(P0, P1, P2, n):
    P0, P1, P2 = map(lambda q: np.array(q, float), (P0, P1, P2))
    return [tuple((1 - t) ** 2 * P0 + 2 * (1 - t) * t * P1 + t * t * P2) for t in np.linspace(0, 1, n)]

def loft(name, rows, material, parent, explode=None, closed=False, smooth=True):
    m = len(rows[0]); V = [p for r in rows for p in r]
    return mesh(name, V, grid_faces(len(rows), m, closed_m=closed), material, parent, explode=explode, smooth=smooth)

# ================================================================ фюзеляж: (s, ширина, верх, низ)
RAW = [(0.0, 0.04, 3.25, 3.21), (0.1, 0.66, 3.48, 2.98), (0.3, 1.05, 3.65, 2.86), (0.6, 1.62, 3.80, 2.69), (1.0, 2.06, 3.92, 2.58), (1.2, 2.28, 4.01, 2.52),
       (1.4, 2.42, 4.30, 2.48), (1.6, 2.54, 4.52, 2.45), (1.8, 2.64, 4.66, 2.42), (2.0, 2.72, 4.75, 2.40), (2.4, 2.86, 4.83, 2.35), (3.0, 2.96, 4.85, 2.29),
       (3.5, 3.00, 4.86, 2.24), (4.5, 3.00, 4.86, 2.18), (5.5, 3.00, 4.86, 2.15), (9.0, 3.00, 4.86, 2.12), (12.0, 3.00, 4.86, 2.18), (13.0, 3.00, 4.86, 2.24),
       (14.0, 2.96, 4.86, 2.32), (15.0, 2.84, 4.84, 2.38), (16.0, 2.63, 4.80, 2.49), (17.0, 2.30, 4.71, 2.64), (18.0, 1.80, 4.59, 2.79), (19.0, 1.35, 4.44, 2.94),
       (20.0, 0.90, 4.14, 3.12), (20.8, 0.45, 3.92, 3.36), (21.25, 0.10, 3.76, 3.58)]
B = Body([(s, w, t - b, (t + b) / 2) for s, w, t, b in RAW], p=2.1)
ZFL = 2.78; ZCK = 2.95; SPLIT = 14.4
WINS = [6.42, 7.43, 8.44, 9.45, 10.46, 11.47, 12.48]; WIN_F = 3.06; WHW = 0.20
DOOR = (14.85, 15.60)
def kth(k): return math.copysign(math.asin(min(abs(k), 0.999) ** (B.p / 2)), k)
def th_z(s, z, sd=1):
    w, h, zc = B.sec(s); th = kth((z - zc) / (h / 2))
    return th if sd > 0 else PI - th
def ywall(s, z, inset=0.0):
    w, h, zc = B.sec(s); a = w / 2 - inset; b = h / 2 - inset; q = min(abs(z - zc) / b, 1.0)
    return a * max(1 - q ** B.p, 0) ** (1 / B.p)
zc9, hh9 = B.sec(9.0)[2], B.sec(9.0)[1] / 2
TH_LO = kth(-0.30); TH_B0 = kth(0.036); TH_B1 = kth(0.416)
TH_W0 = kth((3.62 - zc9) / hh9); TH_W1 = kth((3.98 - zc9) / hh9)
TH_D0 = th_z(15.2, 2.86); TH_D1 = th_z(15.2, 4.36)
# окна кабины экипажа (s0, s1, th0, th1) для левого борта
CK_WS = (1.22, 1.62, math.radians(48), PI / 2)
CK_UP = (1.66, 2.40, math.radians(40), math.radians(66))
CK_LO = (1.36, 2.40, math.radians(25), math.radians(37))
def mirror_th(h): return (h[0], h[1], PI - h[3], PI - h[2])
WIN_HOLES = [(w - WHW, w + WHW) for w in WINS + [WIN_F]]

FR_S = [round(x, 3) for x in np.arange(0.5, 5.6, 0.5)] + [round(6.17 + 0.505 * k - 0.505, 3) for k in range(16)] + [round(x, 3) for x in np.arange(13.75, 20.9, 0.5)]
FR_S = sorted(set(FR_S))
STRONG = {min(FR_S, key=lambda x: abs(x - a)) for a in (4.45, 7.69, 9.38, 13.24, 15.95, 18.25, 19.75)}
WBOX = (6.85, 11.10)
g_fus = group('01 • Фюзеляж: носовая и средняя часть', (0.5, 0, 0.5))
g_tail = group('02 • Хвостовая часть фюзеляжа', (-2.4, 0, 0.5))
f1 = group('Шпангоуты носовой и средней части', (0, 0, 0.35), g_fus); f2 = group('Стрингеры фюзеляжа', (0, 0, -0.3), g_fus)
f3 = group('Шпангоуты хвостовой части', (0, 0, 0.3), g_tail); f4 = group('Стрингеры хвостовой части', (0, 0, -0.3), g_tail)
for i, s in enumerate(FR_S):
    par = f3 if s > SPLIT else f1
    strong = s in STRONG
    d = 0.11 if strong else 0.065; t = 0.035 if strong else 0.022
    nm = f'Шпангоут {i + 1}' + (' (усиленный)' if strong else '')
    if WBOX[0] < s < WBOX[1]:
        a = th_z(s, 2.64)
        B.ring(nm + ', над центропланом', s, d, t, STL if strong else FR, th0=a, th1=PI - a, seg=48, parent=par)
    else:
        B.ring(nm, s, d, t, STL if strong else FR, seg=56, parent=par)
# стрингеры с вырезами под окна, дверь и остекление кабины
def blocked(th):
    bl = []
    for sd in (1, -1):
        a0, a1 = (TH_W0, TH_W1) if sd > 0 else (PI - TH_W1, PI - TH_W0)
        if a0 - 0.03 < th < a1 + 0.03: bl += [(s0 - 0.02, s1 + 0.02) for s0, s1 in WIN_HOLES]
    if TH_D0 - 0.03 < th < TH_D1 + 0.03: bl.append((DOOR[0] - 0.05, DOOR[1] + 0.05))
    if math.radians(22) < th < math.radians(158): bl.append((0.0, 2.45))
    return bl
for k in range(24):
    th = 2 * PI * k / 24 + PI / 48
    if th > 1.5 * PI: th -= 2 * PI
    for (s0, s1, par, h) in ((0.6, SPLIT - 0.03, f2, 0.035), (SPLIT + 0.04, 20.8, f4, 0.03)):
        cuts = sorted(b for b in blocked(th) if b[1] > s0 and b[0] < s1); a = s0
        for b0, b1 in cuts + [(s1, s1)]:
            if b0 - a > 0.15: B.stringer('Стрингер', th, a, b0, FR, parent=par, h=h)
            a = max(a, b1)
# рамы окон и двери (изнутри)
for sd in (1, -1):
    a0, a1 = (TH_W0, TH_W1) if sd > 0 else (PI - TH_W1, PI - TH_W0)
    for s0, s1 in WIN_HOLES:
        pts = [B.pt(s, a, 0.02) for s, a in ((s0 - 0.03, a0 - 0.02), (s1 + 0.03, a0 - 0.02), (s1 + 0.03, a1 + 0.02), (s0 - 0.03, a1 + 0.02))]
        tube('Рама окна', pts, 0.016, FR, seg=6, parent=f1, closed=True)
for s in DOOR:
    B.ring('Окантовка двери', s, 0.08, 0.05, STL, th0=TH_D0 - 0.05, th1=TH_D1 + 0.05, seg=12, parent=f4)
for th in (TH_D0 - 0.03, TH_D1 + 0.03):
    B.stringer('Окантовка двери', th, DOOR[0] - 0.1, DOOR[1] + 0.1, STL, h=0.07, b=0.05, parent=f4, ns=3)
# пол
gfl = group('Пол и балки пола', (0, 0, -0.5), g_fus)
fl = Acc()
for s in FR_S:
    if 4.4 < s < 17.3:
        hw = ywall(s, ZFL - 0.06, 0.03); fl.box((-s, 0, ZFL - 0.07), (0.05, 2 * hw, 0.12))
    if 1.2 < s < 4.4:
        hw = ywall(s, ZCK - 0.06, 0.03); fl.box((-s, 0, ZCK - 0.07), (0.05, 2 * hw, 0.12))
for yy in (-0.85, -0.3, 0.3, 0.85):
    fl.box((-10.85, yy, ZFL - 0.03), (12.8, 0.045, 0.06)); fl.box((-2.85, yy * 0.8, ZCK - 0.03), (3.2, 0.045, 0.06))
fl.emit('Балки пола', FR, gfl)
def floor_poly(s0, s1, z, inset):
    ss = np.linspace(s0, s1, 14)
    return [(-s, ywall(s, z, inset), z) for s in ss] + [(-s, -ywall(s, z, inset), z) for s in ss[::-1]]
fpts = floor_poly(4.45, 17.25, ZFL, 0.04)
V = fpts; n = len(V) // 2; F = [(i, i + 1, 2 * n - 2 - i, 2 * n - 1 - i) for i in range(n - 1)]
mesh('Настил пола салона', V, F, FLOOR, gfl, smooth=False)
V = floor_poly(1.15, 4.45, ZCK, 0.04); n = len(V) // 2; F = [(i, i + 1, 2 * n - 2 - i, 2 * n - 1 - i) for i in range(n - 1)]
mesh('Настил пола кабины экипажа', V, F, CAB, gfl, smooth=False)
# проводка управления под полом и в хвостовой части
ft = group('Проводка управления', (0, 0, -0.2), g_tail)
for sg in (1, -1):
    tube('Тросы руля направления', [(-2.2, sg * 0.20, 2.70), (-8.0, sg * 0.35, 2.55), (-15.0, sg * 0.30, 2.70), (-19.2, sg * 0.05, 3.70), (-20.4, sg * 0.02, 4.05)], 0.006, STL, seg=5, parent=ft)
    tube('Тросы рулей высоты', [(-2.2, sg * 0.10, 2.68), (-8.0, sg * 0.15, 2.52), (-15.0, sg * 0.12, 2.68), (-19.0, sg * 0.08, 3.40), (-19.6, sg * 0.10, 3.52)], 0.006, STL, seg=5, parent=ft)
cyls('Качалки и роликовые кронштейны', [((-x, -0.10, z), (-x, 0.10, z), 0.04) for x, z in ((14.0, 2.62), (17.5, 2.95), (19.3, 3.45))], STL, parent=ft)
cyls('Тяги триммеров', [((-13.0, 0.4, 2.62), (-19.4, 0.12, 3.55), 0.01)], DUR, parent=ft)
box('Аккумуляторы', (-16.7, -0.5, 2.90), (0.5, 0.35, 0.25), BLK, parent=ft)
# надстройки на фюзеляже
gan = group('Антенны и астролюк', (0, 0, 0.6), g_fus)
for s_m, hgt in ((2.75, 0.45), (4.05, 0.32)):
    p0 = np.array(B.pt(s_m, PI / 2)); cyl('Мачта антенны', tuple(p0 - np.array([0, 0, 0.02])), tuple(p0 + np.array([-0.12, 0, hgt])), 0.022, METAL[0], parent=gan, r2=0.01)
tube('Антенный провод', [(-2.87, 0, B.pt(2.75, PI / 2)[2] + 0.45), (-10.0, 0, 6.4), (-17.95, 0, 8.06)], 0.003, BLK, seg=4, parent=gan)
tube('Антенный провод', [(-4.17, 0, B.pt(4.05, PI / 2)[2] + 0.32), (-11.0, 0, 6.1), (-17.95, 0, 8.04)], 0.003, BLK, seg=4, parent=gan)
pa = np.array(B.pt(3.67, PI / 2))
revolve('Астролюк штурмана', [(3.47, 0.20), (3.55, 0.19), (3.67, 0.15), (3.80, 0.06), (3.84, 0.0)], lambda s: (0.0, pa[2] - 0.15 + 0.0), GL, seg=24, parent=gan)
pr = np.array(B.pt(4.6, PI / 2))
revolve('Обтекатель рамочной антенны радиокомпаса', [(4.32, 0.02), (4.40, 0.13), (4.60, 0.16), (4.85, 0.10), (5.00, 0.01)], lambda s: (0.0, pr[2] - 0.06), METAL[0], seg=20, parent=gan, cap1=True)
HS.append(('Шпангоуты и стрингеры', B.pt(12.5, math.radians(40)), 'Фюзеляж-полумонокок: шпангоуты, стрингеры и работающая обшивка.'))

# ================================================================ 03 кабина экипажа
g_cab = group('03 • Кабина экипажа', (1.0, 0, 1.0))
gk = group('Приборная доска и пульты', (0.3, 0, 0.2), g_cab)
SPN = 1.72
pz0, pz1 = ZCK + 0.55, ZCK + 1.08
plate('Приборная доска', [(-SPN, 0.86, pz0), (-SPN, 0.86, pz1 - 0.06), (-SPN, 0.30, pz1), (-SPN, -0.30, pz1), (-SPN, -0.86, pz1 - 0.06), (-SPN, -0.86, pz0)],
      0.035, BLK, normal=(1, 0, 0.12), parent=gk)
dials = []
for yc in (0.46, -0.46):
    for i, yy in enumerate((-0.24, -0.12, 0.0, 0.12, 0.24)):
        dials += [(yc + yy, 0.88, 0.048), (yc + yy, 0.74, 0.045)]
    dials += [(yc - 0.18, 0.62, 0.040), (yc, 0.62, 0.052), (yc + 0.18, 0.62, 0.040)]
dials += [(yy, zz, 0.036) for yy in (-0.10, 0.0, 0.10) for zz in (0.95, 0.85, 0.75, 0.65)]
cyls('Корпуса приборов', [((-SPN + 0.02, yy, ZCK + zz), (-SPN + 0.12, yy, ZCK + zz), r) for yy, zz, r in dials], BLK, seg=14, parent=gk)
cyls('Шкалы приборов', [((-SPN - 0.019, yy, ZCK + zz), (-SPN - 0.020, yy, ZCK + zz), r * 0.86) for yy, zz, r in dials], DIAL, seg=14, parent=gk)
cyls('Ободки приборов', [((-SPN - 0.018, yy, ZCK + zz), (-SPN - 0.026, yy, ZCK + zz), r) for yy, zz, r in dials], STL, seg=14, parent=gk)
box('Козырёк приборной доски', (-SPN + 0.10, 0, pz1 + 0.03), (0.24, 1.72, 0.03), BLK, parent=gk)
ped = Acc()
ped.box((-2.10, 0, ZCK + 0.36), (0.66, 0.30, 0.72))
ped.obox((-1.83, 0, ZCK + 0.68), (1, 0, 0.6), (0, 1, 0), (0.30, 0.30, 0.04))
ped.emit('Центральный пульт', BLK, gk)
lev = Acc()
for k, (yy, col) in enumerate(((-0.09, 0), (-0.05, 0), (0.05, 1), (0.09, 1))):
    lev.cyl((-2.0 + 0.06 * (k % 2), yy, ZCK + 0.72), (-1.95 + 0.06 * (k % 2), yy, ZCK + 0.92), 0.008, seg=6)
lev.emit('Рычаги газа и шага винтов', STL, gk)
cyls('Рукоятки рычагов', [((-1.95 + 0.06 * (k % 2), yy, ZCK + 0.92), (-1.95 + 0.06 * (k % 2), yy, ZCK + 0.95), 0.02) for k, yy in enumerate((-0.09, -0.05, 0.05, 0.09))], BLK, seg=8, parent=gk)
cyls('Штурвальчики триммеров', [((-2.25, sg * 0.16, ZCK + 0.40), (-2.25, sg * 0.175, ZCK + 0.40), 0.07) for sg in (1, -1)], BLK, seg=16, parent=gk)
gp = group('Места лётчиков и штурвалы', (0, 0, 0.4), g_cab)
seat_c = Acc(); seat_f = Acc(); col = Acc(); yoke = Acc()
for yy in (0.47, -0.47):
    SS = 2.62
    seat_c.box((-SS, yy, ZCK + 0.45), (0.48, 0.48, 0.10))
    seat_c.obox((-SS - 0.27, yy, ZCK + 0.86), (math.sin(0.25), 0, math.cos(0.25)), (0, 1, 0), (0.70, 0.48, 0.10))
    for sg in (1, -1):
        seat_f.box((-SS - 0.02, yy + sg * 0.26, ZCK + 0.62), (0.40, 0.04, 0.04))
        seat_f.cyl((-SS + 0.15, yy + sg * 0.26, ZCK + 0.62), (-SS + 0.15, yy + sg * 0.26, ZCK + 0.42), 0.015, seg=6)
    for dx in (0.18, -0.18):
        for sg in (1, -1): seat_f.cyl((-SS + dx, yy + sg * 0.18, ZCK), (-SS + dx, yy + sg * 0.18, ZCK + 0.40), 0.018, seg=6)
    seat_f.box((-SS, yy, ZCK + 0.02), (0.55, 0.45, 0.03))
    # штурвальная колонка и штурвал («рога»)
    col.cyl((-2.10, yy, ZCK + 0.04), (-2.04, yy, ZCK + 0.80), 0.032, seg=10)
    col.cyl((-2.10, yy - 0.07, ZCK + 0.06), (-2.10, yy + 0.07, ZCK + 0.06), 0.05, seg=10)
    pts = [(-2.0, yy + 0.20 * math.cos(a), ZCK + 0.92 + 0.12 * math.sin(a)) for a in np.linspace(math.radians(195), math.radians(-15), 14)]
    tube('Штурвал', pts, 0.018, BLK, seg=8, parent=gp)
    yoke.cyl((-2.03, yy, ZCK + 0.80), (-2.0, yy, ZCK + 0.90), 0.035, seg=10)
    yoke.cyl((-2.0, yy - 0.19, ZCK + 0.88), (-2.0, yy + 0.19, ZCK + 0.88), 0.013, seg=8)
    for sg in (1, -1):
        col.cyl((-1.78, yy + sg * 0.13, ZCK + 0.02), (-1.84, yy + sg * 0.13, ZCK + 0.28), 0.015, seg=6)
        col.box((-1.84, yy + sg * 0.13, ZCK + 0.24), (0.04, 0.12, 0.16))
seat_c.emit('Сиденья и спинки лётчиков', SEAT, gp, smooth=False); seat_f.emit('Каркасы кресел лётчиков', STL, gp)
col.emit('Штурвальные колонки и педали', CAB, gp); yoke.emit('Ступицы штурвалов', BLK, gp)
gn = group('Места штурмана и радиста', (-0.3, 0, 0.4), g_cab)
st = Acc(); tb = Acc(); rad = Acc(); knob = Acc()
for sd, s0 in ((1, 3.55), (-1, 3.55)):
    yw = ywall(s0, ZCK + 0.75, 0.06)
    tb.box((-s0, sd * (yw - 0.25), ZCK + 0.74), (1.0, 0.50, 0.035))
    tb.box((-s0 + 0.45, sd * (yw - 0.25), ZCK + 0.37), (0.04, 0.45, 0.72))
    st.box((-s0, sd * (yw - 0.80), ZCK + 0.45), (0.44, 0.44, 0.09))
    st.obox((-s0, sd * (yw - 1.05), ZCK + 0.78), (0, 0, 1), (1, 0, 0), (0.6, 0.44, 0.08))
    st.cyl((-s0, sd * (yw - 0.8), ZCK), (-s0, sd * (yw - 0.8), ZCK + 0.40), 0.03, seg=8)
plate('Карта на столе штурмана', [(-3.25, 1.05, ZCK + 0.76), (-3.85, 1.05, ZCK + 0.76), (-3.85, 0.70, ZCK + 0.76), (-3.25, 0.70, ZCK + 0.76)], 0.003, DIAL, parent=gn)
for k, (zz, h) in enumerate(((0.95, 0.22), (1.18, 0.22), (1.40, 0.20))):
    yw = ywall(3.55, ZCK + zz + h / 2, 0.08)
    rad.box((-3.55, -(yw - 0.16), ZCK + zz), (0.80, 0.28, h - 0.02))
    for j in range(5): knob.cyl((-3.25 - 0.14 * j, -(yw - 0.30), ZCK + zz), (-3.25 - 0.14 * j, -(yw - 0.33), ZCK + zz), 0.022, seg=8)
yw = ywall(3.55, ZCK + 1.32, 0.08)
rad.box((-3.55, yw - 0.10, ZCK + 1.12), (0.6, 0.16, 0.36))
for j in range(4): knob.cyl((-3.35 - 0.12 * j, yw - 0.18, ZCK + 1.18), (-3.35 - 0.12 * j, yw - 0.19, ZCK + 1.18), 0.035, seg=10)
tb.emit('Столы штурмана и радиста', WOOD, gn); st.emit('Кресла штурмана и радиста', SEAT, gn, smooth=False)
rad.emit('Радиостанции и приборы штурмана', BLK, gn); knob.emit('Ручки и шкалы', DIAL, gn)
HS.append(('Кабина экипажа', (-2.4, 0, ZCK + 1.5), 'Впереди два лётчика со штурвалами, за ними места штурмана и радиста.'))

# ================================================================ 04 пассажирский салон
g_sal = group('04 • Пассажирский салон', (0, 0, 1.8))
def partition(name, s, zlo, zhi, material, parent, door=None, inset=0.05, dz=0.10):
    w, h, zc = B.sec(s); zhi = min(zhi, zc + h / 2 - inset - 0.01); zlo = max(zlo, zc - h / 2 + inset + 0.01)
    zs = set(np.linspace(zlo, zhi, max(3, int((zhi - zlo) / dz) + 2)))
    if door: zs |= {door[3]} if zlo < door[3] < zhi else set()
    zs = sorted(zs); V = []; F = []
    for z0, z1 in zip(zs[:-1], zs[1:]):
        L0, L1 = ywall(s, z0, inset), ywall(s, z1, inset)
        if door and z1 <= door[3] + 1e-6:
            spans = [((L0, L1), (door[1], door[1])), ((door[0], door[0]), (-L0, -L1))]
        else:
            spans = [((L0, L1), (-L0, -L1))]
        for (a0, a1), (b0, b1) in spans:
            b = len(V); V += [(-s, a0, z0), (-s, b0, z0), (-s, b1, z1), (-s, a1, z1)]; F.append((b, b + 1, b + 2, b + 3))
    return mesh(name, V, F, material, parent, smooth=False)
gpp = group('Перегородки', (0, 0, 0.3), g_sal)
partition('Перегородка кабины экипажа', 4.45, ZCK, 5.0, PART, gpp, door=(-0.30, 0.30, 0, ZCK + 1.75))
partition('Передняя перегородка салона', 5.75, ZFL, 5.0, PART, gpp, door=(-0.32, 0.32, 0, ZFL + 1.80))
partition('Задняя перегородка салона', 13.05, ZFL, 5.0, PART, gpp, door=(-0.35, 0.35, 0, ZFL + 1.80))
partition('Перегородка багажника', 15.95, ZFL, 5.0, PART, gpp, door=(-0.30, 0.30, 0, ZFL + 1.60))
cyls('Дверные ручки', [((-s - 0.03 * sgn, 0.22, ZFL + 1.0), (-s - 0.06 * sgn, 0.22, ZFL + 1.0), 0.015) for s in (5.75, 13.05) for sgn in (1, -1)], STL, parent=gpp)
gse = group('Кресла салона', (0, 0, 0.5), g_sal)
cush = Acc(); frm = Acc(); cov = Acc(); arm = Acc()
ROWS = [w + 0.10 for w in WINS[:6]]
for s in ROWS:
    for yc in (0.76, -0.76):
        for k, yy in enumerate((yc - 0.24, yc + 0.24)):
            cush.box((-s, yy, ZFL + 0.44), (0.46, 0.44, 0.12))
            tilt = 0.22; ax = (math.sin(tilt), 0, math.cos(tilt))
            cush.obox((-s - 0.28, yy, ZFL + 0.82), ax, (0, 1, 0), (0.66, 0.44, 0.10))
            cov.obox((-s - 0.22, yy, ZFL + 1.06), ax, (0, 1, 0), (0.18, 0.34, 0.012))
        for yy in (yc - 0.48, yc, yc + 0.48):
            arm.box((-s - 0.02, yy, ZFL + 0.62), (0.44, 0.05, 0.05))
            frm.cyl((-s + 0.16, yy, ZFL + 0.60), (-s + 0.18, yy, ZFL + 0.40), 0.012, seg=6)
        for dx in (0.16, -0.20):
            for yy in (yc - 0.40, yc + 0.40):
                frm.cyl((-s + dx, yy, ZFL), (-s + dx, yy, ZFL + 0.38), 0.016, seg=6)
        frm.cyl((-s + 0.16, yc - 0.44, ZFL + 0.06), (-s + 0.16, yc + 0.44, ZFL + 0.06), 0.012, seg=6)
        frm.cyl((-s - 0.20, yc - 0.44, ZFL + 0.06), (-s - 0.20, yc + 0.44, ZFL + 0.06), 0.012, seg=6)
        frm.box((-s, yc, ZFL + 0.37), (0.44, 0.92, 0.03))
cush.emit('Сиденья и спинки', SEATM, gse); frm.emit('Каркасы кресел', STL, gse); cov.emit('Чехлы подголовников', COVER, gse); arm.emit('Подлокотники', WOOD, gse)
plate('Ковровая дорожка', [(-5.8, 0.27, ZFL + 0.006), (-15.9, 0.27, ZFL + 0.006), (-15.9, -0.27, ZFL + 0.006), (-5.8, -0.27, ZFL + 0.006)], 0.004, CARPET, parent=g_sal)
gr = group('Багажные полки и светильники', (0, 0, 0.6), g_sal)
rk = Acc(); rn = Acc()
for sd in (1, -1):
    zr = 4.30; yr = ywall(9, zr, 0.10)
    rk.cyl((-5.9, sd * yr, zr), (-12.9, sd * yr, zr), 0.015, seg=6)
    rk.cyl((-5.9, sd * (yr - 0.30), zr), (-12.9, sd * (yr - 0.30), zr), 0.015, seg=6)
    for s in np.arange(6.0, 13.0, 1.01):
        rk.cyl((-s, sd * (yr - 0.30), zr), (-s, sd * (yr + 0.06), zr + 0.18), 0.012, seg=6)
    rn.quad([(-5.9, sd * yr, zr - 0.005), (-12.9, sd * yr, zr - 0.005), (-12.9, sd * (yr - 0.30), zr - 0.005), (-5.9, sd * (yr - 0.30), zr - 0.005)])
rk.emit('Багажные полки (трубки)', DUR, gr); rn.emit('Сетки багажных полок', mat('Сетка полок', (0.36, 0.30, 0.22), 0.0, 0.8), gr)
cyls('Плафоны', [((-s, 0, 4.72), (-s, 0, 4.66), 0.10) for s in np.arange(6.4, 13.0, 1.01)], DIAL, seg=14, parent=gr)
# передний отсек: гардероб и багажник
gfa = group('Гардероб, туалет и багажники', (0, 0, 0.9), g_sal)
wd = Acc(); bg = [Acc(), Acc(), Acc()]
def zroof(s, y, inset=0.07):
    w, h, zc = B.sec(s); a = w / 2 - inset; q = min(abs(y) / a, 0.999)
    return zc + (h / 2 - inset) * (1 - q ** B.p) ** (1 / B.p)
def wall_x(acc, s, ya, yb, z0, z1, t=0.03, dz=0.1):
    """Поперечная стенка в плоскости s, обрезанная по контуру фюзеляжа."""
    zs = np.linspace(z0, z1, max(2, int((z1 - z0) / dz) + 1))
    for za, zb in zip(zs[:-1], zs[1:]):
        yw_ = ywall(s, max(za, zb) if max(za, zb) > B.sec(s)[2] else min(za, zb), 0.07)
        a, b = max(ya, -yw_), min(yb, yw_)
        if b - a > 0.02: acc.box((-s, (a + b) / 2, (za + zb) / 2), (t, b - a, zb - za))
def wall_y(acc, y, s0, s1, z0, z1, t=0.03, ds=0.15):
    """Продольная стенка на y, верх обрезан по потолку."""
    ss = np.linspace(s0, s1, max(2, int((s1 - s0) / ds) + 1))
    for sa, sb in zip(ss[:-1], ss[1:]):
        zt = min(z1, zroof((sa + sb) / 2, abs(y) + t))
        if zt - z0 > 0.02: acc.box((-(sa + sb) / 2, y, (z0 + zt) / 2), (sb - sa, t, zt - z0))
# передний отсек: слева гардероб, справа багажник на полках
yw5 = ywall(5.1, ZFL + 1.0, 0.06)
wall_y(wd, 0.66, 4.50, 5.70, ZFL, ZFL + 1.75); wall_y(wd, -0.66, 4.50, 5.70, ZFL, ZFL + 1.75)
wd.box((-5.10, (0.66 + yw5) / 2, ZFL + 1.55), (1.20, yw5 - 0.66, 0.03))
yy_c = (0.66 + yw5) / 2
cyl('Штанга для одежды', (-4.55, yy_c, ZFL + 1.45), (-5.65, yy_c, ZFL + 1.45), 0.012, STL, parent=gfa)
for k in range(6):
    s = 4.65 + 0.17 * k
    tube('Плечики', [(-s, yy_c - 0.17, ZFL + 1.36), (-s, yy_c, ZFL + 1.44), (-s, yy_c + 0.17, ZFL + 1.36)], 0.006, WOOD, seg=4, parent=gfa)
    obox('Пальто', (-s, yy_c, ZFL + 0.92), (0.05, 0, 1), (0, 1, 0), (0.86, 0.34, 0.10), BAG[k % 3], parent=gfa)
for k in range(3):
    zsh = ZFL + 0.35 + 0.45 * k; ywk = ywall(5.1, zsh + 0.3, 0.08)
    wd.box((-5.10, -(0.66 + ywk) / 2, zsh), (1.20, ywk - 0.66, 0.025))
    for j in range(3):
        bg[(k + j) % 3].box((-4.70 - 0.38 * j, -(0.70 + min(ywk, 1.2)) / 2, zsh + 0.13 + 0.015 * j), (0.30, 0.38 + 0.04 * (j % 2), 0.22 + 0.03 * j))
# задний отсек: туалет справа, гардероб у двери слева, багажник за перегородкой
wall_x(wd, 14.32, -2, -0.45, ZFL, ZFL + 1.95); wall_y(wd, -0.45, 13.08, 14.32, ZFL, ZFL + 1.95)
wall_x(wd, 13.75, 0.60, 2, ZFL, ZFL + 1.95); wall_y(wd, 0.60, 13.08, 13.75, ZFL, ZFL + 1.95)
box('Дверь туалета (контур)', (-13.70, -0.44, ZFL + 0.95), (0.62, 0.012, 1.70), PART, parent=gfa)
cyl('Ручка двери туалета', (-13.48, -0.43, ZFL + 1.0), (-13.48, -0.40, ZFL + 1.0), 0.015, STL, parent=gfa)
wd.emit('Гардероб, туалет, шкаф багажника', PART, gfa)
toi = Acc()
toi.cyl((-13.95, -0.95, ZFL), (-13.95, -0.95, ZFL + 0.42), 0.19, seg=14, r2=0.21)
toi.cyl((-13.95, -0.95, ZFL + 0.42), (-13.95, -0.95, ZFL + 0.45), 0.22, seg=14)
toi.box((-13.40, -1.05, ZFL + 0.82), (0.36, 0.30, 0.06)); toi.cyl((-13.40, -1.05, ZFL + 0.85), (-13.40, -1.05, ZFL + 0.82), 0.12, seg=12)
toi.emit('Унитаз и умывальник', DIAL, gfa)
cyl('Кран умывальника', (-13.40, -1.17, ZFL + 0.86), (-13.40, -1.11, ZFL + 0.95), 0.012, STL, parent=gfa)
box('Зеркало', (-13.40, -ywall(13.4, ZFL + 1.3, 0.09), ZFL + 1.30), (0.34, 0.01, 0.36), GL, parent=gfa)
for k in range(12):
    s = 16.15 + 0.36 * (k % 3); y0 = -0.78 + 0.52 * (k // 3) + 0.04 * (k % 2)
    if abs(y0) > ywall(s, ZFL + 0.5, 0.08) - 0.25: continue
    bg[k % 3].box((-s, y0, ZFL + 0.14 + 0.02 * (k % 2)), (0.32, 0.45, 0.26))
    if k % 2 == 0: bg[(k + 1) % 3].box((-s, y0, ZFL + 0.40), (0.28, 0.40, 0.22))
for i, a in enumerate(bg): a.emit('Чемоданы и мешки', BAG[i], gfa)
rn2 = Acc(); sN = 17.25
yN = ywall(sN, ZFL + 0.6, 0.08)
for yy in np.linspace(-yN, yN, 7): rn2.cyl((-sN, yy, ZFL + 0.05), (-sN, yy, ZFL + 1.10), 0.006, seg=4)
for zz in np.linspace(ZFL + 0.1, ZFL + 1.1, 5): rn2.cyl((-sN, -ywall(sN, zz, 0.08), zz), (-sN, ywall(sN, zz, 0.08), zz), 0.006, seg=4)
rn2.emit('Сетка багажника', BLK, gfa)
box('Откидное сиденье бортпроводника', (-14.40, 0.75, ZFL + 0.48), (0.40, 0.40, 0.06), SEATM, parent=gfa)
HS.append(('Пассажирский салон', (-9.5, 0, ZFL + 1.2), 'Салон: шесть рядов по два кресла с каждой стороны прохода.'))

# ================================================================ крыло: центроплан и консоли
YE = 3.85
def wz(y): return 2.20 + 0.083 * (y - 1.5)
def wst(y, le, te, t): return (y, le, te - le, wz(y), t)
WING = [wst(0.0, 6.85, 11.07, 0.18), wst(1.5, 6.85, 11.07, 0.18), wst(5.0, 6.88, 10.52, 0.16), wst(10.0, 6.93, 9.77, 0.13), wst(14.5, 6.96, 9.08, 0.11),
        wst(15.3, 7.05, 8.92, 0.105), wst(15.7, 7.30, 8.72, 0.10), wst(15.85, 7.62, 8.42, 0.09)]
XA = 0.715; XF = 0.70; UJ = 5.20
FLAPS = [(1.92, 3.0), (4.72, 5.17), (5.24, 7.2), (7.2, 9.26)]; AIL = (9.32, 15.0)
WS = {}
g_cw = group('09 • Центроплан', (0, 0, -1.0))
def wing_struct(W, g, u0, u1, ribs, side):
    gs = group('Лонжероны, нервюры и стрингеры', (0, 0, 0), g)
    W.spar('Передний лонжерон', 0.20, u0, u1, STL, flange=0.08, parent=gs)
    W.spar('Задний лонжерон', 0.60, u0, u1, STL, flange=0.07, parent=gs)
    W.spar('Задняя стенка', XA - 0.005, max(u0, 1.5), u1, FR, flange=0.03, web=0.005, parent=gs)
    for u in ribs:
        W.rib('Нервюра', u, 0.0, XA, FR, parent=gs, nx=14); rib_holes(W, u, (0.10, 0.33, 0.45), gs)
    for xc in (0.08, 0.30, 0.40, 0.50):
        for f in (1, -1): wing_stringer(W, 'Стрингер крыла', xc, f, max(u0, 1.5) + 0.02, u1 - 0.02, FR, gs)
    return gs
def split_flap(W, name, u0, u1, parent):
    """Щиток-закрылок: тонкая панель нижней поверхности от xc = XF до задней кромки."""
    nu = max(3, int((u1 - u0) / 0.3) + 2); xs = cos_space(XF + 0.005, 0.975, 9)
    outer = [[W.pt(u, x, -1, -0.002) for x in xs] for u in np.linspace(u0, u1, nu)]
    inner = [[W.pt(u, x, -1, 0.028 * (1 - (x - XF) / (1 - XF)) + 0.004) for x in xs] for u in np.linspace(u0, u1, nu)]
    V = [p for r in outer for p in r] + [p for r in inner for p in r]; m = len(xs); o = nu * m
    F = grid_faces(nu, m) + [tuple(o + i for i in f[::-1]) for f in grid_faces(nu, m)]
    for i in range(nu - 1):
        F.append((i * m, (i + 1) * m, o + (i + 1) * m, o + i * m))
    for i in range(nu - 1):
        F.append(((i + 1) * m + m - 1, i * m + m - 1, o + i * m + m - 1, o + (i + 1) * m + m - 1))
    for j in range(m - 1):
        F.append((j, o + j, o + j + 1, j + 1)); F.append(((nu - 1) * m + j + 1, o + (nu - 1) * m + j + 1, o + (nu - 1) * m + j, (nu - 1) * m + j))
    fo = mesh(name, V, F, METAL[2], parent, smooth=False)
    us = np.linspace(u0 + 0.2, u1 - 0.2, max(2, int((u1 - u0) / 0.9) + 1))
    cyls('Петли щитка', [(W.pt(u - 0.05, XF, -1, 0.01), W.pt(u + 0.05, XF, -1, 0.01), 0.016) for u in us], STL, parent=fo)
    return fo
for side, nm in ((1, 'левая'), (-1, 'правая')):
    W = Surf(WING, side=side); WS[side] = W
    # центроплан
    gcs = group(f'Центроплан, {nm} половина', (0, side * 0.2, 0), g_cw)
    wing_struct(W, gcs, 0.0, UJ, [float(u) for u in np.arange(1.95, 5.1, 0.48)], side)
    W.rib('Бортовая нервюра', 1.5, 0.0, 0.73, STL, thick=0.03, parent=gcs, nx=14)
    W.rib('Стыковая нервюра центроплана', UJ - 0.01, 0.0, 0.73, STL, thick=0.035, parent=gcs, nx=14)
    gk_ = group('Баки центроплана', (0, 0, -0.3), gcs)
    Wk = Surf([(u, le, c, z, t * 0.78) for (u, le, c, z, t) in WING], side=side)
    Wk.solid('Топливный бак центроплана', 1.65, 2.95, 0.23, 0.57, TANK, parent=gk_, nu=4)
    Wk.solid('Топливный бак центроплана', 4.75, 5.10, 0.23, 0.57, TANK, parent=gk_, nu=3)
    for u0, u1 in FLAPS[:2]: split_flap(W, 'Щиток-закрылок центроплана', u0, u1, gcs)
    # консоль
    g = group(f'0{5 if side > 0 else 6} • Консоль крыла {nm}', (0, side * 2.6, 0.3))
    wing_struct(W, g, UJ + 0.02, AIL[1], [float(u) for u in np.arange(5.6, 15.0, 0.5)], side)
    W.rib('Стыковая нервюра консоли', UJ + 0.03, 0.0, 0.73, STL, thick=0.035, parent=g, nx=14)
    W.rib('Концевая нервюра', 15.02, 0.0, 0.73, FR, thick=0.02, parent=g, nx=14)
    items = []
    for xc in (0.20, 0.60):
        for f in (1, -1):
            p = np.array(W.pt(UJ, xc, f, 0.03)); items.append((tuple(p + np.array([0, -0.07 * side, 0])), tuple(p + np.array([0, 0.07 * side, 0])), 0.032))
    cyls('Стыковые узлы консоли', items, STL, seg=10, parent=g)
    gk2 = group('Баки консоли', (0, 0, -0.35), g)
    Wk.solid('Топливный бак консоли', 5.55, 7.6, 0.23, 0.57, TANK, parent=gk2, nu=4)
    Wk.solid('Топливный бак консоли', 7.75, 9.0, 0.23, 0.55, TANK, parent=gk2, nu=3)
    cyls('Заливные горловины', [(W.pt(u, 0.4, 1, 0.0), W.pt(u, 0.4, 1, -0.02), 0.045) for u in (6.6, 8.4)], STL, seg=12, parent=gk2)
    gm = group('Щитки-закрылки и элерон', (-0.4, side * 0.4, -0.15), g)
    for u0, u1 in FLAPS[2:]: split_flap(W, 'Щиток-закрылок консоли', u0, u1, gm)
    ail = W.solid('Элерон', AIL[0], AIL[1] - 0.02, XA + 0.006, 0.995, METAL[2], parent=gm, nx=10)
    tbb = W.solid('Триммер элерона', AIL[0] + 0.25, AIL[0] + 1.45, 0.90, 0.997, METAL[0], parent=ail, nx=6)
    cyls('Тяга триммера', [(W.pt(AIL[0] + 0.85, 0.86, -1, -0.005), W.pt(AIL[0] + 0.85, 0.95, -1, -0.025), 0.007)], STL, parent=tbb)
    cyls('Кронштейны подвески элерона', [(W.pt(u, XA - 0.02, -1, 0.0), W.pt(u, XA + 0.03, -1, -0.05), 0.013) for u in np.linspace(AIL[0] + 0.3, AIL[1] - 0.3, 5)], STL, parent=gm)
    tube('Тяга управления элероном', [W.pt(u, 0.66, -1, 0.06) for u in (1.6, 5.0, 8.0, AIL[0] + 0.5)], 0.010, DUR, seg=6, parent=gm)
    tip = np.array(W.pt(15.80, 0.25, 1)); tip[2] -= 0.04
    cyl('Аэронавигационный огонь', tuple(tip + np.array([0.04, 0, 0])), tuple(tip + np.array([-0.12, side * 0.03, 0])), 0.03, NAVR if side > 0 else NAVG, seg=10, parent=g)
    lp = np.array(W.pt(12.0, 0.02, 1, 0.0)); lq = np.array(W.pt(12.0, 0.02, -1, 0.0))
    cyl('Посадочная фара', tuple((lp + lq) / 2 + np.array([-0.05, 0, 0])), tuple((lp + lq) / 2 + np.array([-0.20, 0, 0])), 0.08, DIAL, seg=16, parent=g)
# лонжероны центроплана проходят через фюзеляж — показаны в обеих половинах
cyl('Гидроцилиндр щитков', (-10.0, -0.5, 2.35), (-10.0, 0.5, 2.35), 0.04, STL, parent=g_cw)
HS.append(('Крыло', WS[1].pt(11.0, 0.4, 1), 'Прямое двухлонжеронное крыло: центроплан и две отъёмные консоли.'))

# ================================================================ 08 двигатели АШ-82Т и винты АВ-50
g_eng = group('08 • Двигатели АШ-82Т и винты', (1.6, 0, 0))
ZE = 3.03; S_F, S_R = 4.93, 5.17
for sg, nm in ((1, 'левый'), (-1, 'правый')):
    ge = group(f'Двигатель АШ-82Т {nm}', (0, sg * 0.45, 0.35), g_eng)
    yc = sg * YE; ax = (yc, ZE); C = lambda s, u, r: (-s, yc + u[0] * r, ZE + u[1] * r)
    revolve('Картер редуктора', [(4.36, 0.13), (4.40, 0.22), (4.50, 0.28), (4.62, 0.30), (4.72, 0.29)], ax, CASE, seg=36, parent=ge, cap0=True)
    revolve('Картер', [(4.72, 0.29), (4.78, 0.31), (5.00, 0.32), (5.25, 0.31), (5.30, 0.29)], ax, ALU, seg=36, parent=ge)
    revolve('Корпус нагнетателя', [(5.30, 0.34), (5.34, 0.42), (5.44, 0.44), (5.52, 0.40), (5.56, 0.31)], ax, ALU, seg=36, parent=ge)
    revolve('Корпус агрегатов', [(5.56, 0.31), (5.62, 0.28), (5.76, 0.25), (5.82, 0.16)], ax, CASE, seg=28, parent=ge, cap1=True)
    cyl('Вал винта', (-4.05, yc, ZE), (-4.38, yc, ZE), 0.07, STL, seg=20, parent=ge)
    cyl('Регулятор оборотов винта', (-4.55, yc, ZE + 0.27), (-4.55, yc, ZE + 0.38), 0.05, CASE, seg=14, parent=ge)
    fins = []; barrels = []; heads = []; rock = []; pr = []; ip = []; ep = []; plugs = []
    for row, s in ((0, S_F), (1, S_R)):
        for k in range(7):
            a = 2 * PI * k / 7 + PI / 2 + row * PI / 7
            u = (math.cos(a), math.sin(a)); un = np.array([0, u[0], u[1]]); tn = np.array([0, -u[1], u[0]])
            p0 = np.array(C(s, u, 0.30)); p1 = np.array(C(s, u, 0.48)); p2 = np.array(C(s, u, 0.61))
            barrels.append((tuple(p0), tuple(p1), 0.068))
            for f in np.linspace(0.33, 0.47, 7): fins.append((C(s, u, f), un, 0.068, 0.094, 0.006))
            heads.append((tuple(p1), tuple(p2), 0.080, 0.064))
            for f in np.linspace(0.50, 0.59, 5): fins.append((C(s, u, f), un, 0.066, 0.104 - (f - 0.495) * 0.25, 0.0052))
            for sgn in (1, -1):
                q = np.array(C(s, u, 0.585)) + tn * 0.046 * sgn
                rock.append((tuple(q + np.array([0.045, 0, 0])), tuple(q - np.array([0.045, 0, 0])), 0.026))
                plugs.append((tuple(np.array(C(s, u, 0.52)) + tn * 0.085 * sgn), tuple(np.array(C(s, u, 0.52)) + tn * 0.115 * sgn), 0.009))
                q2 = np.array(C(s - 0.05, u, 0.57)) + tn * 0.046 * sgn
                pr.append((C(4.74, (math.cos(a + 0.06 * sgn), math.sin(a + 0.06 * sgn)), 0.29), tuple(q2), 0.009))
            ip.append((tuple(np.array(C(s + 0.055, u, 0.46))), C(5.34, (math.cos(a + 0.12), math.sin(a + 0.12)), 0.41), 0.021))
            ep.append((tuple(np.array(C(s + 0.055, u, 0.56))), C(5.40, (math.cos(a - 0.10), math.sin(a - 0.10)), 0.58), 0.025))
    cyls('Гильзы цилиндров', barrels, ENG, seg=12, parent=ge, smooth=True)
    discs('Рёбра охлаждения цилиндров', fins, ENG, seg=10, parent=ge)
    cyls('Головки цилиндров', heads, ALU, seg=12, parent=ge, smooth=True)
    cyls('Коробки клапанов', rock, ALU, seg=10, parent=ge, smooth=True)
    cyls('Кожухи толкателей', pr, ALU, seg=6, parent=ge)
    cyls('Свечи зажигания', plugs, STL, seg=6, parent=ge)
    cyls('Впускные патрубки', ip, ALU, seg=8, parent=ge, smooth=True)
    cyls('Выхлопные патрубки', ep, EXH, seg=8, parent=ge, smooth=True)
    tube('Кольцевой выхлопной коллектор', [C(5.42, (math.cos(a), math.sin(a)), 0.58) for a in np.linspace(0, 2 * PI, 41)], 0.042, EXH, seg=10, parent=ge, closed=True)
    tube('Кольцо проводов зажигания', [C(4.74, (math.cos(a), math.sin(a)), 0.34) for a in np.linspace(0, 2 * PI, 41)], 0.017, WIRE, seg=8, parent=ge, closed=True)
    cyls('Провода к свечам', [(C(4.74, (math.cos(2 * PI * k / 14 + PI / 2), math.sin(2 * PI * k / 14 + PI / 2)), 0.35), p[0], 0.006) for k, p in enumerate(plugs[::2])], WIRE, seg=4, parent=ge)
    for k, a in enumerate((PI / 2 + 0.5, PI / 2 - 0.5)):
        cyl('Магнето', C(5.62, (math.cos(a), math.sin(a)), 0.21), C(5.80, (math.cos(a), math.sin(a)), 0.21), 0.058, BLK, seg=14, parent=ge)
    cyl('Генератор', C(5.62, (0.4, -0.55), 0.36), C(5.88, (0.4, -0.55), 0.36), 0.065, BLK, seg=14, parent=ge)
    cyl('Стартер', C(5.80, (0, 0), 0), C(5.96, (0, 0), 0), 0.085, BLK, seg=16, parent=ge)
    box('Топливный насос', C(5.68, (0, 1), 0.36), (0.22, 0.24, 0.18), ALU, parent=ge)
    tube('Воздухопровод нагнетателя', [C(5.50, (0, 1), 0.44), C(5.75, (0, 1), 0.60), C(6.30, (0, 1), 0.74), C(6.70, (0, 1), 0.86)], 0.075, ALU, seg=14, parent=ge)
    # выхлоп: три трубы от коллектора к срезу мотогондолы над крылом
    for dy in (-0.42, 0.0, 0.42):
        a = PI / 2 + dy * 2.2 * sg
        tube('Выхлопная труба', [C(5.42, (math.cos(a), math.sin(a)), 0.58), C(6.0, (math.cos(a), math.sin(a)), 0.62),
                                 (-7.6, yc + dy, 3.18), (-9.6, yc + dy, 2.82), (-10.98, yc + dy, 2.56)], 0.045, EXH, seg=10, parent=ge)
    gr_ = group('Моторама', (0, 0, -0.3), ge)
    tube('Кольцо моторамы', [C(5.62, (math.cos(a), math.sin(a)), 0.42) for a in np.linspace(0, 2 * PI, 41)], 0.024, STL, seg=8, parent=gr_, closed=True)
    mm = []
    for k in range(8):
        a = 2 * PI * k / 8 + PI / 8
        for da in (-0.25, 0.25): mm.append((C(5.62, (math.cos(a), math.sin(a)), 0.42), C(6.42, (math.cos(a + da), math.sin(a + da)), 0.58), 0.022))
    cyls('Трубы моторамы', mm, STL, seg=8, parent=gr_)
    cyls('Амортизаторы подвески мотора', [(C(5.58, (math.cos(2 * PI * k / 8 + PI / 8), math.sin(2 * PI * k / 8 + PI / 8)), 0.42),
                                            C(5.66, (math.cos(2 * PI * k / 8 + PI / 8), math.sin(2 * PI * k / 8 + PI / 8)), 0.42), 0.04) for k in range(8)], BLK, seg=10, parent=gr_)
    # винт АВ-50: втулка, стаканы лопастей, механизм шага; кок — в обшивке
    gp = group('Воздушный винт АВ-50', (1.0, 0, 0), ge)
    revolve('Цилиндр механизма шага', [(3.80, 0.04), (3.82, 0.09), (3.86, 0.11), (3.95, 0.11), (3.97, 0.09)], ax, STL, seg=24, parent=gp, cap0=True)
    revolve('Втулка винта', [(3.95, 0.15), (3.98, 0.19), (4.12, 0.19), (4.16, 0.14)], ax, STL, seg=28, parent=gp, cap0=True, cap1=True)
    revolve('Задняя плита кока', [(4.20, 0.30), (4.22, 0.30)], ax, ALU, seg=32, parent=gp, cap0=True, cap1=True)
    for k in range(4):
        a = math.radians(40 + k * 90)
        u = np.array([0, math.cos(a), math.sin(a)]); v = np.array([0, -math.sin(a), math.cos(a)]); axv = np.array([1.0, 0, 0])
        c0 = np.array([-4.05, yc, ZE])
        cyl('Стакан лопасти', tuple(c0 + u * 0.13), tuple(c0 + u * 0.30), 0.075, STL, seg=18, parent=gp)
        cyl('Противовес', tuple(c0 + u * 0.22 + axv * 0.02), tuple(c0 + u * 0.22 + axv * 0.12), 0.03, STL, seg=10, parent=gp)
        prof = [(0.28, 0.15, 0.40, 1.25), (0.40, 0.25, 0.20, 1.05), (0.62, 0.31, 0.12, 0.88), (0.95, 0.33, 0.095, 0.68), (1.30, 0.31, 0.085, 0.53),
                (1.60, 0.27, 0.078, 0.45), (1.80, 0.22, 0.072, 0.41)]
        loft_blade('Лопасть', c0, u, v, axv, prof, PROP, parent=gp)
        loft_blade('Жёлтая законцовка лопасти', c0, u, v, axv, [(1.798, 0.22, 0.072, 0.41), (1.87, 0.18, 0.072, 0.40), (1.905, 0.08, 0.08, 0.39)], TIPY, parent=gp)
HS.append(('Двигатели АШ-82Т', (-4.9, YE + 0.9, ZE), 'Звездообразный АШ-82Т: два ряда по семь цилиндров.'))

# ================================================================ 11 мотогондолы
g_nac = group('11 • Мотогондолы: каркас и маслобаки', (0, 0, -0.6))
NAC = [(6.0, 1.64, 1.64, 3.03), (6.6, 1.62, 1.66, 2.93), (7.5, 1.58, 1.58, 2.79), (8.5, 1.54, 1.40, 2.68), (9.5, 1.48, 1.08, 2.58), (10.3, 1.36, 0.66, 2.53),
       (10.75, 1.05, 0.30, 2.52), (10.98, 0.5, 0.08, 2.52)]
NB = {sd: OBody(NAC, sd * YE, p=2.4) for sd in (1, -1)}
BAYS = (8.10, 10.30); BAY_TH = (math.radians(-62), math.radians(242))
NFR = [6.05, 6.45, 7.0, 7.6, 8.1, 8.7, 9.3, 9.9, 10.3, 10.7]
for sd in (1, -1):
    gnf = group('Мотогондола ' + ('левая' if sd > 0 else 'правая'), (0, sd * 0.4, 0), g_nac)
    for s in NFR:
        if BAYS[0] < s < BAYS[1]:
            NB[sd].ring('Шпангоут мотогондолы', s, 0.045, 0.025, FR, th0=BAY_TH[0], th1=BAY_TH[1], seg=36, parent=gnf)
        else:
            NB[sd].ring('Шпангоут мотогондолы', s, 0.05 if s == 6.45 else 0.035, 0.03, STL if s == 6.45 else FR, seg=40, parent=gnf)
    for th in (math.radians(a) for a in (15, 50, 90, 130, 165, 200, 340)):
        s1 = 10.9 if (math.radians(-62) < th < math.radians(242)) else BAYS[0]
        NB[sd].stringer('Стрингер мотогондолы', th, 6.05, min(s1, 10.85), FR, h=0.025, b=0.018, ns=12, parent=gnf)
    plate('Противопожарная перегородка', [NB[sd].pt(6.45, a, 0.04) for a in np.linspace(0, 2 * PI, 40, endpoint=False)], 0.012, STL, normal=(1, 0, 0), parent=gnf)
    Bo = OBody([(6.55, 0.80, 0.34, 3.05), (6.80, 0.88, 0.40, 3.05), (7.05, 0.80, 0.34, 3.05)], sd * YE, p=2.6)
    Bo.patch('Маслобак', 6.55, 7.05, 0, 2 * PI, OILT, ns=6, nt=28, parent=gnf)
    cyl('Горловина маслобака', (-6.8, sd * YE + 0.15, 3.22), (-6.8, sd * YE + 0.15, 3.30), 0.035, STL, parent=gnf)
    Bc = OBody([(5.95, 0.50, 0.20, 2.35), (6.20, 0.56, 0.26, 2.33), (6.55, 0.50, 0.22, 2.35)], sd * YE, p=3.0)
    Bc.patch('Маслорадиатор', 5.95, 6.55, 0, 2 * PI, CU, ns=6, nt=24, parent=gnf)
    tube('Маслопровод', [(-6.6, sd * YE - 0.30, 2.95), (-6.3, sd * YE - 0.30, 2.60), (-6.1, sd * YE - 0.2, 2.40)], 0.02, CU, parent=gnf)
    tube('Маслопровод', [(-6.6, sd * YE + 0.30, 3.15), (-6.0, sd * YE + 0.30, 3.25), (-5.6, sd * YE + 0.25, ZE + 0.1)], 0.02, CU, parent=gnf)
    tube('Бензопровод', [(-7.2, sd * (YE - 0.5), 2.55), (-6.5, sd * (YE - 0.4), 2.65), (-5.75, sd * YE, ZE + 0.40)], 0.016, CU, parent=gnf)
    plate('Свод ниши шасси', [(-8.15, sd * YE + 0.55, 2.55), (-10.25, sd * YE + 0.45, 2.55), (-10.25, sd * YE - 0.45, 2.55), (-8.15, sd * YE - 0.55, 2.55)], 0.01, DARK, parent=gnf)

# ================================================================ 07 оперение
g_emp = group('07 • Оперение', (-2.4, 0, 1.4))
FIN = [(3.90, 14.58, 6.23, 0, 0.072), (4.55, 15.07, 5.73, 0, 0.075), (5.34, 15.66, 4.96, 0, 0.085), (6.5, 16.53, 3.94, 0, 0.09), (7.5, 17.28, 3.06, 0, 0.09),
       (7.92, 17.64, 2.64, 0, 0.09), (8.08, 17.95, 2.31, 0, 0.085), (8.15, 18.35, 1.85, 0, 0.08)]
XR = 0.60
F = HSurf(FIN, 18.85, XR, vertical=True)
gkl = group('Киль', (0, 0, 0.5), g_emp)
F.spar('Передний лонжерон киля', 0.22, 4.1, 7.95, STL, parent=gkl); F.spar('Задний лонжерон киля', XR - 0.01, 4.1, 7.95, STL, parent=gkl)
for u in np.arange(4.5, 7.95, 0.35):
    F.rib('Нервюра киля', float(u), 0.02, XR - 0.01, FR, parent=gkl); rib_holes(F, float(u), (0.25, 0.42), gkl)
grn = group('Руль направления', (-0.5, 0, 0.1), g_emp)
rud = F.solid('Руль направления', 4.20, 8.0, XR + 0.005, 0.995, WHITE[1], parent=grn, nx=12)
for u in np.arange(4.5, 7.9, 0.45): F.rib('Нервюра руля', float(u), XR + 0.03, 0.98, FR, parent=grn, nx=8, thick=0.008)
F.solid('Триммер руля направления', 4.35, 5.45, 0.91, 0.997, WHITE[0], parent=rud, nx=6)
cyls('Петли руля', [((F.pt(u, XR, 1)[0] + 0.05, 0, u), (F.pt(u, XR, 1)[0] - 0.06, 0, u), 0.016) for u in (4.6, 5.9, 7.2)], STL, parent=grn)
cyl('Хвостовой огонь', (-21.22, 0, 3.67), (-21.36, 0, 3.67), 0.035, NAVW, seg=10, parent=g_emp)
def sz(y): return 3.50 + y * 0.075
STAB = [(0.3, 17.60, 3.10, sz(0.3), 0.11), (1.5, 17.81, 2.84, sz(1.5), 0.11), (3.5, 18.31, 2.19, sz(3.5), 0.10), (4.3, 18.75, 1.45, sz(4.3), 0.09),
        (4.65, 19.25, 0.60, sz(4.65), 0.08)]
XE = 0.62
TS = {}
gst = group('Стабилизатор', (0, 0, 0.55), g_emp); gel = group('Рули высоты', (-0.5, 0, 0.55), g_emp)
for side in (1, -1):
    S = HSurf(STAB, 19.6, XE, side=side); TS[side] = S
    S.spar('Передний лонжерон стабилизатора', 0.22, 0.3, 4.3, STL, parent=gst); S.spar('Задний лонжерон стабилизатора', XE - 0.01, 0.3, 4.3, STL, flange=0.04, parent=gst)
    for u in np.arange(0.6, 4.35, 0.35):
        S.rib('Нервюра стабилизатора', float(u), 0.02, XE - 0.01, FR, parent=gst); rib_holes(S, float(u), (0.25, 0.42), gst)
    el = S.solid('Руль высоты', 0.62, 4.35, XE + 0.005, 0.995, METAL[2], parent=gel, nx=12)
    S.solid('Триммер руля высоты', 0.75, 2.0, 0.91, 0.997, METAL[0], parent=el, nx=6)
    cyls('Петли руля высоты', [(S.pt(u - 0.05, XE, -1, 0.01), S.pt(u + 0.05, XE, -1, 0.01), 0.015) for u in (1.0, 2.4, 3.8)], STL, parent=gel)
cyl('Узел крепления стабилизатора', (-18.2, 0.6, 3.52), (-18.2, -0.6, 3.52), 0.05, STL, parent=gst)
DORS = Surf([(4.70, 13.60, 2.40, 0, 0.085), (5.11, 13.75, 1.95, 0, 0.10), (5.34, 15.45, 0.45, 0, 0.30)], vertical=True)
HS.append(('Оперение', TS[1].pt(2.5, 0.5, 1), 'Киль с форкилем и рулём направления, стабилизатор с рулями высоты, на рулях триммеры.'))

# ================================================================ 10 шасси
g_gear = group('10 • Шасси', (0, 0, -1.6))
SN = 2.87; RN = 0.41; SNA = 3.30
gnw = group('Передняя опора', (0.6, 0, 0), g_gear)
zbn = B.sec(SN)[2] - B.sec(SN)[1] / 2
cyl('Стойка передней опоры', (-SN, 0, zbn + 0.15), (-SN, 0, 1.12), 0.07, GEAR, seg=16, parent=gnw)
cyl('Шарнир рычага', (-SN, -0.12, 1.12), (-SN, 0.12, 1.12), 0.05, STL, seg=12, parent=gnw)
for sg in (1, -1):
    cyls('Рычаг подвески колеса', [((-SN, sg * 0.10, 1.12), (-SNA, sg * 0.10, RN), 0.035)], GEAR, seg=10, parent=gnw)
cyl('Амортизатор', (-SN - 0.04, 0, 1.75), (-SN - 0.25, 0, 0.90), 0.05, GEAR, seg=14, parent=gnw)
cyl('Шток амортизатора', (-SN - 0.25, 0, 0.90), (-SN - 0.30, 0, 0.75), 0.03, CHROME, seg=12, parent=gnw)
cyl('Ось колеса', (-SNA, -0.14, RN), (-SNA, 0.14, RN), 0.03, STL, parent=gnw)
wheel('Колесо передней опоры', (-SNA, 0, RN), RN, 0.20, TYRE, HUB, parent=gnw)
cyl('Подкос передней опоры', (-SN, 0, 1.70), (-SN + 0.75, 0, zbn + 0.10), 0.03, GEAR, parent=gnw)
cyl('Цилиндр уборки', (-SN - 0.05, 0, 1.95), (-SN - 0.9, 0, zbn + 0.12), 0.032, STL, parent=gnw)
for sg in (1, -1):
    ss = np.linspace(2.62, 3.88, 8); zz = np.linspace(zbn + 0.02, zbn - 0.62, 4)
    V = [(-s, sg * 0.30, z) for s in ss for z in zz]
    mesh('Створка ниши передней опоры', V, grid_faces(len(ss), len(zz)), METAL[1], gnw)
plate('Ниша передней опоры', [(-2.62, 0.28, zbn + 0.45), (-3.88, 0.28, zbn + 0.45), (-3.88, -0.28, zbn + 0.45), (-2.62, -0.28, zbn + 0.45)], 0.01, DARK, parent=gnw)
SG = 8.51; SGH = 8.45; RW = 0.53; ZH = 2.25
for side in (1, -1):
    gm = group('Основная опора ' + ('левая' if side > 0 else 'правая'), (0, side * 0.6, 0), g_gear)
    y = side * YE
    cyl('Траверса крепления стойки', (-SGH, y - 0.55, ZH), (-SGH, y + 0.55, ZH), 0.05, STL, seg=14, parent=gm)
    cyl('Цилиндр амортизатора', (-SGH, y, ZH), (-SG + 0.02, y, 1.02), 0.095, GEAR, seg=18, parent=gm)
    cyl('Шток амортизатора', (-SG + 0.02, y, 1.05), (-SG, y, 0.72), 0.064, CHROME, seg=16, parent=gm)
    box('Траверса оси', (-SG, y, 0.66), (0.16, 0.22, 0.14), GEAR, parent=gm)
    cyl('Ось колёс', (-SG, y - 0.36, RW), (-SG, y + 0.36, RW), 0.045, STL, seg=14, parent=gm)
    cyl('Стойка оси', (-SG, y, 0.66), (-SG, y, RW), 0.06, GEAR, seg=12, parent=gm)
    cyls('Шлиц-шарнир', [((-SG + 0.03, y, 1.02), (-SG - 0.13, y, 0.90), 0.015), ((-SG - 0.13, y, 0.90), (-SG, y, 0.74), 0.015)], STL, parent=gm)
    for sgn in (1, -1):
        wheel('Колесо основной опоры', (-SG, y + sgn * 0.21, RW), RW, 0.28, TYRE, HUB, parent=gm)
        cyl('Тормозной барабан', (-SG, y + sgn * 0.08, RW), (-SG, y + sgn * 0.11, RW), 0.30, STL, seg=20, parent=gm)
    kn = (-8.98, y, 1.62)
    cyl('Складывающийся подкос, нижнее звено', (-SG + 0.03, y, 1.30), kn, 0.040, GEAR, seg=12, parent=gm)
    cyl('Складывающийся подкос, верхнее звено', kn, (-9.40, y, 2.30), 0.040, GEAR, seg=12, parent=gm)
    cyl('Шарнир подкоса', (kn[0], y - 0.07, kn[2]), (kn[0], y + 0.07, kn[2]), 0.05, STL, parent=gm)
    cyl('Цилиндр уборки', (-9.95, y + side * 0.12, 2.45), (-9.05, y + side * 0.12, 1.70), 0.045, STL, parent=gm)
    cyl('Шток цилиндра уборки', (-9.05, y + side * 0.12, 1.70), (-8.98, y + side * 0.07, 1.63), 0.022, CHROME, parent=gm)
    for sgn in (1, -1):
        cyl('Боковой подкос', (-SG + 0.01, y, 1.45), (-SGH, y + sgn * 0.52, ZH - 0.02), 0.028, GEAR, parent=gm)
    tube('Тормозной шланг', [(-SGH - 0.1, y, ZH), (-SG - 0.02, y + side * 0.10, 1.4), (-SG - 0.03, y + side * 0.12, 0.85), (-SG, y + side * 0.12, 0.62)], 0.009, BLK, seg=6, parent=gm)
    NBs = NB[side]
    for nmd, th_h, ang in (('левая', BAY_TH[0] + 2 * PI, math.radians(80)), ('правая', BAY_TH[1], math.radians(-80))):
        ss = np.linspace(BAYS[0] + 0.03, BAYS[1] - 0.03, 12); ts = np.linspace(th_h, math.radians(270), 5)
        def dp(s_, t_, th_h=th_h, ang=ang):
            p_ = np.array(NBs.pt(s_, t_)); h_ = np.array(NBs.pt(s_, th_h)); d_ = p_ - h_; ca, sa = math.cos(ang), math.sin(ang)
            return (p_[0], h_[1] + d_[1] * ca - d_[2] * sa, h_[2] + d_[1] * sa + d_[2] * ca)
        dd = mesh(f'Створка ниши шасси, {nmd}', [dp(s_, t_) for s_ in ss for t_ in ts], grid_faces(len(ss), len(ts)), METAL[1], gm)
        mesh('Внутренняя сторона створки', [tuple(np.array(dp(s_, t_)) + np.array([0, -0.012 if ang > 0 else 0.012, 0])) for s_ in ss for t_ in ts],
             grid_faces(len(ss), len(ts), flip=True), FR, dd)
        hp = np.array(NBs.pt(9.2, th_h)); fp = np.array(dp(9.2, math.radians(270)))
        cyls('Тяга створки', [(tuple(hp + (fp - hp) * 0.6), (-9.2, y, 2.3), 0.012)], STL, parent=dd)
HS.append(('Шасси', (-SG, YE + 0.6, 1.0), 'Трёхопорное шасси с носовым колесом. Основные опоры со спаренными колёсами убираются назад в мотогондолы.'))

# ================================================================ обшивка
g_skin = group('12 • Обшивка', (0, 0, 0)); g_cut = group('13 • Обшивка разреза', (0, 0, 0))
def fpanel(name, s0, s1, t0, t1, material, parent, explode=None, holes=(), inset=0.0, gap=0.006, ds=None, dth=0.075, body=None):
    Bd = body or B
    r = Bd.sec((s0 + s1) / 2)[0] / 2
    if gap:
        s0 += gap; s1 -= gap; d = gap / max(r, 0.2); t0 += d; t1 -= d
    ds = ds or (0.08 if (s0 < 3.0 or s1 > 17.0) else 0.30)
    S = set(np.linspace(s0, s1, max(3, int((s1 - s0) / ds) + 2))); T = set(np.linspace(t0, t1, max(3, int((t1 - t0) / dth) + 2)))
    for a, b, c, d in holes:
        S |= {x for x in (a, b) if s0 < x < s1}; T |= {x for x in (c, d) if t0 < x < t1}
    S = sorted(S); T = sorted(T); m = len(T)
    V = [Bd.pt(s, t, inset) for s in S for t in T]; F = []
    for i in range(len(S) - 1):
        for j in range(m - 1):
            sc = (S[i] + S[i + 1]) / 2; tc = (T[j] + T[j + 1]) / 2
            if any(a < sc < b and c < tc < d for a, b, c, d in holes): continue
            a_ = i * m + j; F.append((a_ + m, a_ + m + 1, a_ + 1, a_))
    return mesh(name, V, F, material, parent, explode=explode)
def rrect(s0, s1, t0, t1, rs, rt, n=4):
    """Скруглённый прямоугольник в координатах (s, th)."""
    P = []
    for cs, ct, a0 in ((s1 - rs, t1 - rt, 0), (s0 + rs, t1 - rt, PI / 2), (s0 + rs, t0 + rt, PI), (s1 - rs, t0 + rt, 1.5 * PI)):
        for a in np.linspace(a0, a0 + PI / 2, n): P.append((cs + rs * math.cos(a), ct + rt * math.sin(a)))
    return P
def window(parent, s0, s1, t0, t1, glass=GLW, frame=METAL[0], rad=0.05):
    r = B.sec((s0 + s1) / 2)[0] / 2
    fpanel('Стекло', s0 - 0.01, s1 + 0.01, t0 - 0.01, t1 + 0.01, glass, parent, inset=0.012, gap=0, ds=0.5, dth=0.2)
    P = rrect(s0 - 0.005, s1 + 0.005, t0 - 0.005 / r, t1 + 0.005 / r, rad, rad / r)
    tube('Рамка окна', [B.pt(s, t, -0.004) for s, t in P], 0.012, frame, seg=5, parent=parent, closed=True)
BANDS = [(0.0, 0.9), (0.9, 2.6), (2.6, 4.45), (4.45, 6.0), (6.0, 7.9), (7.9, 9.95), (9.95, 12.0), (12.0, SPLIT), (SPLIT, 16.4), (16.4, 18.6), (18.6, 20.5), (20.5, 21.25)]
PIECES = [('верх левая', TH_B1, PI / 2, 'W'), ('верх правая', PI / 2, PI - TH_B1, 'W'), ('полоса правая', PI - TH_B1, PI - TH_B0, 'B'),
          ('борт правый', PI - TH_B0, PI - TH_LO, 'M'), ('низ правая', PI - TH_LO, 1.5 * PI, 'M'), ('низ левая', 1.5 * PI, 2 * PI + TH_LO, 'M'),
          ('борт левый', TH_LO, TH_B0, 'M'), ('полоса левая', TH_B0, TH_B1, 'B')]
k = 0
for (s0, s1) in BANDS:
    for nm, a0, a1, cl in PIECES:
        k += 1
        left = 'лев' in nm
        holes = []
        if cl == 'B':
            wt = (TH_W0, TH_W1) if left else (PI - TH_W1, PI - TH_W0)
            holes = [(w0, w1, wt[0], wt[1]) for w0, w1 in WIN_HOLES if s0 < w0 and w1 < s1]
        if (s0, s1) == (0.9, 2.6) and cl == 'W':
            hs_ = [CK_WS, CK_UP, CK_LO] if left else [mirror_th(h) for h in (CK_WS, CK_UP, CK_LO)]
            holes = [h for h in hs_ if h[2] < a1 and h[3] > a0]
            holes = [(h[0], h[1], max(h[2], a0 + 0.012), min(h[3], a1 - 0.012)) for h in holes]
        mtl = WHITE[k % 2] if cl == 'W' else (BLUE if cl == 'B' else METAL[k % 3])
        tm = (a0 + a1) / 2; ex = np.array([0, math.cos(tm), math.sin(tm)]) * 0.55
        if s0 >= SPLIT - 1e-6: ex = ex + np.array([-1.0, 0, 0])
        if s1 <= 0.9 + 1e-6: ex = ex + np.array([0.6, 0, 0])
        name = f'Панель фюзеляжа {k}: {nm}, s {s0:.1f}–{s1:.1f} м'
        for root, cut in ((g_skin, False), (g_cut, True)):
            if cut and left and s0 >= 2.6 - 1e-6 and s1 <= 18.6 + 1e-6: continue
            pn = fpanel(name, s0, s1, a0, a1, mtl, root, explode=ex, holes=holes)
            for (h0, h1, c0, c1) in holes:
                window(pn, h0, h1, c0, c1, GLW if cl == 'B' else GL, METAL[0] if cl == 'B' else WHITE[0], 0.05 if cl == 'B' else 0.03)
# переплёты остекления кабины экипажа
for root, cut in ((g_skin, False), (g_cut, True)):
    gfr = group('Переплёты остекления кабины', (0.6, 0, 0.3), root)
    for sd in (1, -1):
        for a in (math.radians(69), math.radians(84)):
            aa = a if sd > 0 else PI - a
            tube('Стойка козырька', [B.pt(s, aa, -0.004) for s in np.linspace(CK_WS[0], CK_WS[1], 6)], 0.016, WHITE[0], seg=6, parent=gfr)
        for s in (2.02,):
            for h in (CK_UP, CK_LO):
                t0, t1 = (h[2], h[3]) if sd > 0 else (PI - h[3], PI - h[2])
                tube('Стойка бокового окна', [B.pt(s, t, -0.004) for t in np.linspace(t0, t1, 5)], 0.016, WHITE[0], seg=6, parent=gfr)
# входная дверь (левый борт) — накладная створка в окраске
def door_skin(root):
    gd = group('Входная дверь', (0, 0.5, 0), root)
    for a0, a1, m in ((TH_D0, TH_B0, METAL[0]), (TH_B0, TH_B1, BLUE), (TH_B1, TH_D1, WHITE[0])):
        fpanel('Входная дверь', DOOR[0], DOOR[1], a0, a1, m, gd, inset=-0.004, gap=0.004, ds=0.1, dth=0.05)
    P = rrect(DOOR[0], DOOR[1], TH_D0, TH_D1, 0.08, 0.08 / 1.4)
    tube('Контур двери', [B.pt(s, t, -0.006) for s, t in P], 0.010, METAL[1], seg=5, parent=gd, closed=True)
    sc = sum(DOOR) / 2; tw0, tw1 = TH_W0, TH_W1
    window(gd, sc - 0.13, sc + 0.13, tw0 + 0.02, tw1 - 0.02, GLW, METAL[0], 0.10)
    p = np.array(B.pt(DOOR[1] - 0.10, th_z(15.5, 3.35), -0.01))
    cyl('Ручка двери', tuple(p), tuple(p + np.array([0.0, 0.05, 0])), 0.018, STL, seg=8, parent=gd)
door_skin(g_skin)
# надписи «АЭРОФЛОТ» и бортовой номер, флаг на киле
def fus_map(sc, k0, sd, scale_k=None):
    hh_ref = B.sec(sc)[1] / 2
    def f(a, b, lift):
        s_ = sc + a * sd; w_, h_, zc_ = B.sec(s_); k_ = k0 + b / hh_ref
        return B.pt(s_, kth(k_) if sd > 0 else PI - kth(k_), -lift)
    return f
REG = 'СССР-61644'
for root, cut in ((g_skin, False), (g_cut, True)):
    gtx = group('Надписи', (0, 0, 0.4), root)
    for sd in (1, -1):
        if cut and sd > 0: continue
        f = fus_map(9.45, 0.416 + 0.27 / hh9, sd)
        decal('Надпись «АЭРОФЛОТ»', text_polys('АЭРОФЛОТ', 0.30, wfrac=0.15, gap=0.62), lambda a, b, f=f: f(a, b, 0.006), BLUE, gtx, sub=1)
        f2 = fus_map(17.15, 0.416 + 0.22 / (B.sec(17.15)[1] / 2), sd)
        decal('Бортовой номер', text_polys(REG, 0.26, wfrac=0.15, gap=0.6), lambda a, b, f=f2: f(a, b, 0.006), BLUE, gtx, sub=1)
# флаг СССР на киле (древком вперёд на обоих бортах)
def flag_polys():
    W_, H_ = 1.30, 0.65
    red = [rect2(-W_ / 2, W_ / 2, -H_ / 2, H_ / 2)]
    cx, cy = -W_ / 2 + 0.22, H_ / 2 - 0.20
    gold = []
    st_ = star2(0.045); gold.append([(cx + 0.02 + x, cy + 0.12 + y) for x, y in st_])
    for a0, a1 in zip(np.linspace(math.radians(-40), math.radians(200), 9)[:-1], np.linspace(math.radians(-40), math.radians(200), 9)[1:]):
        r0, r1 = 0.060, 0.078
        gold.append([(cx + r0 * math.cos(a0), cy + r0 * math.sin(a0)), (cx + r1 * math.cos(a0), cy + r1 * math.sin(a0)),
                     (cx + r1 * math.cos(a1), cy + r1 * math.sin(a1)), (cx + r0 * math.cos(a1), cy + r0 * math.sin(a1))])
    def orect(c, ang, L, Wd):
        d = np.array([math.cos(ang), math.sin(ang)]); n = np.array([-d[1], d[0]]); c = np.array(c)
        return [tuple(c - d * L / 2 - n * Wd / 2), tuple(c + d * L / 2 - n * Wd / 2), tuple(c + d * L / 2 + n * Wd / 2), tuple(c - d * L / 2 + n * Wd / 2)]
    gold.append(orect((cx - 0.055, cy - 0.075), math.radians(-45), 0.07, 0.022))
    gold.append(orect((cx + 0.005, cy - 0.005), math.radians(45), 0.17, 0.018))
    gold.append(orect((cx - 0.055, cy + 0.06), math.radians(-45), 0.09, 0.04))
    return red, gold
red_p, gold_p = flag_polys()
FIN_NUM = None
fin_panels = skin_surface(F, 'Обшивка киля', [(4.0, 5.6), (5.6, 8.0)], XR, WHITE, g_skin, g_cut, cut_faces=(1,), tip=8.15, nx=20)
for p, face, cut in fin_panels:
    if 'панель 2' not in p.name: continue
    def mfin(a, b, lift, face=face):
        s_ = 18.0 + a; z_ = 6.95 + b; le_, c_, o_, t_ = F.st(z_); x = (s_ - le_) / c_
        q = np.array(F.ptp(z_, min(max(x, 0.01), 0.99), face)); return tuple(q + np.array([0, face * lift, 0]))
    decal('Флаг СССР', red_p, lambda a, b, f=mfin: f(a, b, 0.004), RED, p, sub=2)
    decal('Серп, молот и звезда', gold_p, lambda a, b, f=mfin: f(a, b, 0.008), GOLD, p, sub=0)
skin_surface(DORS, 'Обшивка форкиля', [(4.75, 5.34)], 0.995, WHITE, g_skin, g_cut, cut_faces=(1,), nx=14)
for side in (1, -1):
    skin_surface(TS[side], f'Обшивка стабилизатора: {"левая" if side > 0 else "правая"} половина', [(0.3, 2.3), (2.3, 4.35)], XE, METAL, g_skin, g_cut,
                 cut_faces=((1,) if side > 0 else ()), tip=4.65, nx=16)
# обшивка крыла
WSP = [(0.0, 1.5, 'belly'), (1.5, 1.92, 'full'), (1.92, 3.0, 'flap'), (3.0, 4.72, 'full'), (4.72, UJ, 'flap'), (UJ, 7.2, 'flap'), (7.2, 9.26, 'flap'),
       (9.26, 12.2, 'ail'), (12.2, 15.0, 'ail'), (15.0, 15.85, 'tip')]
for side in (1, -1):
    W = WS[side]; nmS = 'левой' if side > 0 else 'правой'
    for i, (u0, u1, kind) in enumerate(WSP):
        for face in (1, -1):
            if kind == 'belly' and face > 0: continue
            x1 = {'full': 0.995, 'flap': 0.995 if face > 0 else XF, 'ail': XA, 'tip': 0.985, 'belly': 0.995}[kind]
            fn = 'верхняя' if face > 0 else 'нижняя'
            center = u1 <= UJ + 1e-6
            ex = W.normal((u0 + u1) / 2, 0.4, face) * 0.5 + (np.array([0, 0, -0.5]) if center else np.array([0, side * 1.8, 0]))
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and side > 0 and face > 0: continue
                nu = max(3, int((u1 - u0) / 0.6) + 2) if kind != 'tip' else 6
                p = W.patch(f'Обшивка крыла, {nmS} {"центроплан" if center else "консоль"}: {fn} панель {i + 1}', u0, u1 - (0.004 if kind == 'tip' else 0), 0.0, x1, face, METAL[(i + (face > 0)) % 3],
                            nx=22, nu=nu, parent=root, explode=ex, gap=0.004)
                if kind != 'tip' and kind != 'belly':
                    rv = [(u, xc, face) for xc in (0.20, 0.60) for u in np.linspace(u0 + 0.05, u1 - 0.05, max(2, int((u1 - u0) / 0.2)))]
                    rv += [(u, xc, face) for u in np.arange(0.0, 15.0, 0.5) if u0 + 0.05 < u < u1 - 0.05 for xc in np.linspace(0.06, 0.66, 6)]
                    rivets_surf(W, rv, p)
# зализы крыла
def ftrans(s, P):
    """Точка P на контуре фюзеляжа (проекция по суперэллипсу)."""
    w, h, zc = B.sec(s); y, z = P[1], P[2]
    a = math.copysign(abs(y / (w / 2)) ** (B.p / 2), y); b = math.copysign(abs((z - zc) / (h / 2)) ** (B.p / 2), z - zc)
    return np.array(B.pt(s, math.atan2(b, a)))
W0 = WS[1]
def fillet_rows():
    rows_a = []
    for s in np.linspace(6.92, 10.95, 22):
        r = float(np.interp(s, [6.9, 8.0, 10.0, 10.95], [0.06, 0.16, 0.34, 0.44]))
        uo = 1.5 + r; le, c, off, t = W0.st(uo); xc = min(max((s - le) / c, 0.0), 0.995)
        P2 = np.array(W0.pt(uo, xc, 1))
        le1, c1, o1, t1 = W0.st(1.25); zw = W0.pt(1.25, min(max((s - le1) / c1, 0.0), 0.995), 1)[2]
        P0 = np.array(B.pt(s, th_z(s, zw + r * 0.9 + 0.03, 1), -0.002))
        P1 = np.array([-s, P0[1], P2[2]])
        rows_a.append(bez(P0, P1, P2, 8))
    rows_b = []
    S_B = np.linspace(10.95, 12.9, 12)
    for s in S_B:
        yf = float(np.interp(s, [10.95, 11.5, 12.0, 12.5, 12.9], [2.80, 2.29, 1.96, 1.72, 1.45]))
        E = np.array([-s, yf, wz(yf) + 0.02])
        le1, c1, o1, t1 = W0.st(1.25); zte = W0.pt(1.25, 0.99, 1)[2]
        P0 = np.array(B.pt(s, th_z(s, zte + 0.48, 1), -0.002))
        up = bez(P0, np.array([-s, P0[1], E[2] + 0.04]), E, 8)
        zl = float(np.interp(s, [10.95, 12.9], [2.06, B.sec(12.9)[2] - B.sec(12.9)[1] / 2 - 0.005]))
        lo = bez(E, np.array([-s, yf * 0.55, zl]), np.array([-s, 0.0, zl]), 8)[1:]
        row = up + lo
        wt = float(np.clip((s - 12.3) / 0.6, 0, 1))
        if wt > 0: row = [tuple((1 - wt) * np.array(q) + wt * ftrans(s, q)) for q in row]
        rows_b.append(row)
    return rows_a, rows_b
RA, RB = fillet_rows()
for sd in (1, -1):
    mir = lambda rows: [[(p[0], sd * p[1], p[2]) for p in r] for r in rows]
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and sd > 0: continue
        ex = np.array([0, sd * 0.4, -0.4])
        loft('Зализ крыла с фюзеляжем', mir(RA), METAL[1], root, explode=ex)
        loft('Обтекатель корня крыла', mir(RB), METAL[1], root, explode=ex + np.array([-0.3, 0, 0]))
# мотогондолы: кок, кольцо капота, панели, створки, юбка, гондола
def nax(sd): return (sd * YE, ZE)
for sd in (1, -1):
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and sd > 0: continue
        ex_c = (1.0, sd * 0.6, 0.4); ex_n = (0, sd * 0.9, -0.6)
        revolve('Кок винта', [(3.68, 0.015), (3.72, 0.09), (3.82, 0.17), (3.95, 0.23), (4.08, 0.27), (4.20, 0.295)], nax(sd), METAL[0], seg=40, parent=root, explode=(1.6, 0, 0), cap0=True)
        lip = revolve('Кольцо капота', [(4.25, 0.63), (4.26, 0.70), (4.31, 0.76), (4.40, 0.80)], nax(sd), METAL[0], seg=56, parent=root, explode=ex_c)
        revolve('Внутренняя обечайка капота', [(4.25, 0.63), (4.36, 0.635), (4.55, 0.64)], nax(sd), DARK, seg=48, parent=lip)
        for qn, a0, a1 in (('верхняя', PI / 4, 3 * PI / 4), ('левая', -PI / 4, PI / 4), ('нижняя', 5 * PI / 4, 7 * PI / 4), ('правая', 3 * PI / 4, 5 * PI / 4)):
            As = np.linspace(a0 + 0.005, a1 - 0.005, 16); Ps = spline([(4.405, 0.80), (4.8, 0.815), (5.3, 0.815), (5.80, 0.81)], 10)
            V = [(-s, sd * YE + r * math.cos(a), ZE + r * math.sin(a)) for s, r in Ps for a in As]
            cp = mesh(f'Капот, {qn} панель', V, grid_faces(len(Ps), len(As)), METAL[(1 if qn in ('левая', 'правая') else 0)], root,
                      explode=(0.9, sd * 0.5 + 0.6 * math.cos((a0 + a1) / 2), 0.6 * math.sin((a0 + a1) / 2)))
            cyls('Замки капота', [((-s, sd * YE + 0.815 * math.cos(a), ZE + 0.815 * math.sin(a)), (-s, sd * YE + 0.83 * math.cos(a), ZE + 0.83 * math.sin(a)), 0.013)
                                  for s in (4.7, 5.3) for a in (a0 + 0.03, a1 - 0.03)], STL, parent=cp)
        fl = []; nfl = 20
        for j in range(nfl):
            a = 2 * PI * (j + 0.5) / nfl; da = PI / nfl * 0.93
            pts = [(-5.81, 0.805, a - da), (-5.81, 0.805, a + da), (-6.12, 0.88, a + da * 0.95), (-6.12, 0.88, a - da * 0.95)]
            fl.append([(x, sd * YE + r * math.cos(t), ZE + r * math.sin(t)) for x, r, t in pts])
        V = []; Fq = []
        for P_ in fl:
            b = len(V); V += P_; Fq += [(b, b + 1, b + 2, b + 3)]
        cf = mesh('Створки капота (приоткрыты)', V, Fq, METAL[2], root, smooth=False, explode=(0.5, sd * 0.8, 0.2))
        cyls('Тяги створок', [((-5.83, sd * YE + 0.76 * math.cos(2 * PI * (j + 0.5) / nfl), ZE + 0.76 * math.sin(2 * PI * (j + 0.5) / nfl)),
                               (-6.05, sd * YE + 0.85 * math.cos(2 * PI * (j + 0.5) / nfl), ZE + 0.85 * math.sin(2 * PI * (j + 0.5) / nfl)), 0.007) for j in range(0, nfl, 2)], STL, parent=cf)
        revolve('Юбка капота', [(5.82, 0.80), (5.95, 0.80), (6.10, 0.815)], nax(sd), DARK, seg=48, parent=cf)
        NBs = NB[sd]
        segs = [(6.0, BAYS[0], 0, 2 * PI), (BAYS[0], BAYS[1], BAY_TH[0], BAY_TH[1]), (BAYS[1], 10.98, 0, 2 * PI)]
        for i, (s0, s1, a0, a1) in enumerate(segs):
            nq = 4 if a1 - a0 > 6 else 3
            for j in range(nq):
                b0 = a0 + (a1 - a0) * j / nq; b1 = a0 + (a1 - a0) * (j + 1) / nq
                fpanel(f'Обшивка мотогондолы {i * 4 + j + 1}', s0, s1, b0, b1, METAL[(i + j) % 3], root, explode=ex_n, gap=0.004, ds=0.2, dth=0.08, body=NBs)
        sc_ = revolve('Воздухозаборник нагнетателя', [(6.62, 0.10), (6.72, 0.14), (7.10, 0.13), (7.50, 0.04)], (sd * YE, 3.83), METAL[0], seg=18, parent=root, explode=(0.3, 0, 0.6))
        revolve('Вход воздухозаборника', [(6.61, 0.085), (6.63, 0.095)], (sd * YE, 3.83), DARK, seg=18, parent=sc_, cap0=True)
        oc = revolve('Тоннель маслорадиатора', [(5.95, 0.17), (6.05, 0.22), (6.8, 0.22), (7.3, 0.10)], (sd * YE, 2.28), METAL[1], seg=18, parent=root, explode=(0.3, 0, -0.6))
        revolve('Вход маслорадиатора', [(5.94, 0.15), (5.96, 0.165)], (sd * YE, 2.28), DARK, seg=18, parent=oc, cap0=True)
HS.append(('Обшивка и окраска', B.pt(8.0, math.radians(35)), 'Окраска «Аэрофлота»: белый верх, синяя полоса по окнам, дюралевый низ.'))

# ---------------------------------------------------------------- аннотации для страницы самолёта (внешняя модель)
def onfus(s, th, lift=0.02): return B.pt(s, th, -lift)
EXT = [
    ('Кабина экипажа', onfus(1.9, math.radians(60)), 'Места двух лётчиков со штурвалами, за ними — рабочие места штурмана и радиста. Над кабиной — астролюк штурмана и мачта антенны.'),
    ('Двигатель АШ-82Т', (-4.9, YE + 0.84, ZE + 0.25), 'Звездообразный мотор воздушного охлаждения А. Д. Швецова: 14 цилиндров в два ряда по семь, взлётная мощность 1900 л. с. Спереди редуктор, сзади нагнетатель и агрегаты.'),
    ('Винт АВ-50', (-4.0, YE, ZE + 1.75), 'Четырёхлопастный винт изменяемого шага диаметром 3,8 м. Механизм во втулке меняет шаг и может поставить лопасти во флюгер, если мотор отказал.'),
    ('Капот и створки', (-6.0, -YE - 0.86, ZE + 0.1), 'Капот кольцевой формы. Створки на его задней кромке открываются и закрываются, ими регулируют охлаждение цилиндров.'),
    ('Крыло', WS[1].pt(11.0, 0.4, 1), 'Прямое крыло размахом 31,7 м и площадью около 100 м²: центроплан с мотогондолами и две отъёмные консоли.'),
    ('Щитки-закрылки и элероны', WS[-1].pt(12.0, 0.86, 1), 'На нижней поверхности задней кромки — щитки-закрылки, ближе к концам крыла — элероны с триммерами.'),
    ('Шасси', (-SG, -YE - 0.45, 1.0), 'Трёхопорное шасси с носовым колесом. Основные опоры со спаренными колёсами убираются назад в мотогондолы.'),
    ('Пассажирский салон', onfus(9.95, math.radians(12)), 'В салоне ряды кресел по два с каждой стороны прохода, за салоном — гардероб, туалет и багажник. Входная дверь — на левом борту в хвостовой части.'),
    ('Оперение', F.pt(6.6, 0.45, 1), 'Киль с форкилем и рулём направления, стабилизатор с рулями высоты. На рулях — триммеры.'),
    ('Окраска', onfus(17.15, math.radians(40)), 'Окраска «Аэрофлота»: белый верх, синяя полоса по окнам, неокрашенный дюраль снизу, флаг СССР на киле и бортовой номер.'),
]

tri_report()
finish(OUT, 'il-14', EXT, {'01 • Фюзеляж: носовая и средняя часть', '02 • Хвостовая часть фюзеляжа', '11 • Мотогондолы: каркас и маслобаки'}, 'il-14')
