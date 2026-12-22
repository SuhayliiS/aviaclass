# Су-17: истребитель-бомбардировщик ОКБ П. О. Сухого (1966) с крылом изменяемой стреловидности и ТРДФ АЛ-21Ф-3.
# Конструктивная модель со съёмной обшивкой. Обводы сняты с чертежа трёх видов сайта img/su-17-3v.svg (55,63 px/м):
# длина без ПВД ≈17,3 м, размах при минимальной стреловидности 13,68 м. Консоли показаны в положении 30°.
# Компоновка: лобовой воздухозаборник с подвижным конусом, каналы обходят кабину и нишу передней опоры и сходятся
# в общий канал под баками; двигатель в хвостовой части; пушки НР-30 в корнях неподвижной части крыла.
# Расстановка шпангоутов, нервюр и агрегатов учебная.
# Запуск: python3 su17.py -- <папка вывода>
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from jetlib import reset, mat, spline
from structlib import *

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/su17'
os.makedirs(OUT, exist_ok=True)
reset()

SKIN = [mat('Обшивка', (0.77, 0.78, 0.79), 0.82, 0.30), mat('Обшивка, лист 2', (0.71, 0.72, 0.74), 0.82, 0.34),
        mat('Обшивка, лист 3', (0.81, 0.81, 0.80), 0.8, 0.28)]
DOOR = mat('Лючки', (0.64, 0.65, 0.67), 0.75, 0.42)
DIEL = mat('Радиопрозрачный обтекатель', (0.26, 0.29, 0.25), 0.05, 0.6)
CONE = mat('Центральный конус', (0.55, 0.57, 0.6), 0.7, 0.35)
FR = mat('Силовой набор (грунт)', (0.46, 0.52, 0.40), 0.15, 0.6)
STL = mat('Сталь', (0.42, 0.43, 0.45), 0.9, 0.35)
TI = mat('Титан', (0.52, 0.50, 0.47), 0.9, 0.3)
DARK = mat('Канал воздухозаборника', (0.10, 0.10, 0.11), 0.2, 0.7)
ENG = mat('Двигатель', (0.36, 0.35, 0.33), 0.85, 0.42)
BLADE = mat('Лопатки компрессора', (0.66, 0.66, 0.68), 0.9, 0.3)
HOT = mat('Жаровые трубы', (0.47, 0.38, 0.30), 0.8, 0.45)
BURN = mat('Форсажная камера', (0.30, 0.24, 0.20), 0.8, 0.5)
PIPE = mat('Трубопроводы', (0.62, 0.44, 0.26), 0.85, 0.4)
CAB = mat('Кабина', (0.30, 0.36, 0.34), 0.1, 0.65)
BLK = mat('Приборная доска', (0.06, 0.06, 0.07), 0.1, 0.5)
DIAL = mat('Шкала прибора', (0.85, 0.85, 0.80), 0.0, 0.4)
GL = mat('Остекление', (0.55, 0.68, 0.75), 0.0, 0.05, 0.28)
ARMG = mat('Бронестекло', (0.42, 0.56, 0.60), 0.0, 0.05, 0.45)
TYRE = mat('Шина', (0.05, 0.05, 0.05), 0.0, 0.85)
HUB = mat('Колёсный диск', (0.32, 0.40, 0.30), 0.4, 0.5)
GEAR = mat('Стойки шасси', (0.62, 0.63, 0.65), 0.9, 0.28)
CHROME = mat('Шток амортизатора', (0.85, 0.86, 0.88), 1.0, 0.12)
TANK = mat('Топливный бак', (0.45, 0.33, 0.20), 0.0, 0.8)
GUN = mat('Пушки', (0.13, 0.13, 0.14), 0.85, 0.45)
AMMO = mat('Патронные ящики', (0.34, 0.39, 0.29), 0.2, 0.6)
BRASS = mat('Снаряды', (0.72, 0.56, 0.26), 0.9, 0.35)
BOMB = mat('Авиабомба', (0.30, 0.34, 0.27), 0.2, 0.6)
POD = mat('Блок НАР', (0.55, 0.57, 0.55), 0.6, 0.4)
EQ = mat('Оборудование', (0.25, 0.28, 0.27), 0.3, 0.55)
RED = mat('Звезда', (0.70, 0.05, 0.04), 0.0, 0.5)
WHT = mat('Белая окантовка', (0.92, 0.92, 0.90), 0.0, 0.5)
YEL = mat('Ручки катапультирования', (0.85, 0.70, 0.10), 0.0, 0.5)
SEAT = mat('Кресло', (0.22, 0.24, 0.22), 0.3, 0.6)
CUSH = mat('Подушка, ремни', (0.30, 0.22, 0.14), 0.0, 0.8)
CHUTE = mat('Парашют', (0.62, 0.58, 0.44), 0.0, 0.85)
NAVR = mat('Аэронавигационный огонь, красный', (0.8, 0.05, 0.05), 0.0, 0.2, 0.8)
NAVG = mat('Аэронавигационный огонь, зелёный', (0.05, 0.7, 0.2), 0.0, 0.2, 0.8)
HS = []
BOXF = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]

# ---------------------------------------------------------------- вспомогательные построители
def boxes(name, items, material, parent=None, explode=None):
    """Много параллелепипедов одним объектом: items=[(центр, размер)]."""
    V = []; F = []
    for (cx, cy, cz), (sx, sy, sz) in items:
        b = len(V); sx, sy, sz = sx / 2, sy / 2, sz / 2
        V += [(cx + x, cy + y, cz + z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
        F += [tuple(b + i for i in f) for f in BOXF]
    return mesh(name, V, F, material, parent, smooth=False, explode=explode)

def obox(name, c, ax, ay, size, material, parent=None, explode=None):
    """Параллелепипед с произвольной ориентацией: оси ax, ay (az = ax × ay)."""
    ax = np.array(ax, float); ax /= np.linalg.norm(ax); ay = np.array(ay, float); ay -= ax * np.dot(ax, ay); ay /= np.linalg.norm(ay)
    az = np.cross(ax, ay); c = np.array(c, float); sx, sy, sz = [v / 2 for v in size]
    V = [tuple(c + ax * x + ay * y + az * z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    return mesh(name, V, BOXF, material, parent, smooth=False, explode=explode)

def cyls(name, items, material, seg=8, parent=None, explode=None, smooth=False):
    """Много цилиндров одним объектом: items=[(p1, p2, r)]."""
    V = []; F = []
    for p1, p2, r in items:
        p1 = np.array(p1, float); p2 = np.array(p2, float); d = p2 - p1; d /= np.linalg.norm(d)
        a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0]); u = np.cross(d, a); u /= np.linalg.norm(u); v = np.cross(d, u)
        b = len(V)
        for p in (p1, p2):
            for j in range(seg):
                t = 2 * PI * j / seg; V.append(tuple(p + r * (math.cos(t) * u + math.sin(t) * v)))
        F += [(b + j, b + (j + 1) % seg, b + seg + (j + 1) % seg, b + seg + j) for j in range(seg)]
        F.append(tuple(b + j for j in range(seg))[::-1]); F.append(tuple(b + seg + j for j in range(seg)))
    return mesh(name, V, F, material, parent, smooth=smooth, explode=explode)

def tube(name, pts, r, material, seg=10, parent=None, closed=False, explode=None, n=None):
    """Труба по ломаной/сплайну (перенос рамки вдоль кривой)."""
    P = np.array(pts, float)
    if n and len(P) > 2 and not closed:
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        P = spline([(t[i], *P[i]) for i in range(len(P))], n)[:, 1:]
    m = len(P); V = []; F = []; prev = None
    for i in range(m):
        if closed: d = P[(i + 1) % m] - P[i - 1]
        else: d = P[min(i + 1, m - 1)] - P[max(i - 1, 0)]
        d = d / np.linalg.norm(d)
        if prev is None:
            a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0]); u = np.cross(d, a)
        else: u = prev - d * np.dot(prev, d)
        u /= np.linalg.norm(u); v = np.cross(d, u); prev = u
        for j in range(seg):
            t = 2 * PI * j / seg; V.append(tuple(P[i] + r * (math.cos(t) * u + math.sin(t) * v)))
    for i in range(m if closed else m - 1):
        i2 = (i + 1) % m
        for j in range(seg):
            j2 = (j + 1) % seg; F.append((i * seg + j, i * seg + j2, i2 * seg + j2, i2 * seg + j))
    if not closed:
        F.append(tuple(range(seg))[::-1]); F.append(tuple((m - 1) * seg + j for j in range(seg)))
    return mesh(name, V, F, material, parent, explode=explode)

def shell(name, profile, axf, material, a0, a1, seg=32, parent=None, explode=None, n=None):
    """Часть поверхности вращения (угол a: 0 — +Y, 90° — вверх)."""
    P = spline(profile, n or max(len(profile) * 6, 12)) if len(profile) > 2 else np.array(profile, float)
    As = np.linspace(a0, a1, seg); V = []
    for s, r in P:
        y, z = axf(s) if callable(axf) else axf
        for a in As: V.append((-s, y + r * math.cos(a), z + r * math.sin(a)))
    return mesh(name, V, grid_faces(len(P), seg), material, parent, explode=explode)

def annsec(name, s0, s1, r0, r1, a0, a1, axf, material, parent=None, seg=24, explode=None):
    """Замкнутый кольцевой сектор (седловидный бак вокруг канала)."""
    As = np.linspace(a0, a1, seg); V = []
    for s in (s0, s1):
        y, z = axf
        for r in (r0, r1):
            for a in As: V.append((-s, y + r * math.cos(a), z + r * math.sin(a)))
    q = lambda k, j: k * seg + j
    F = []
    for j in range(seg - 1):
        F += [(q(0, j), q(0, j + 1), q(2, j + 1), q(2, j)), (q(1, j), q(3, j), q(3, j + 1), q(1, j + 1)),
              (q(0, j), q(1, j), q(1, j + 1), q(0, j + 1)), (q(2, j), q(2, j + 1), q(3, j + 1), q(3, j))]
    for j in (0, seg - 1):
        F.append((q(0, j), q(2, j), q(3, j), q(1, j)) if j == 0 else (q(0, j), q(1, j), q(3, j), q(2, j)))
    return mesh(name, V, F, material, parent, smooth=True, explode=explode)

def blades(name, s, axf, r0, r1, n, chord, stagger, material, parent=None, thick=0.006, phase=0.0):
    """Венец лопаток: n тонких пластин от r0 до r1, хорда chord под углом stagger к оси."""
    y0, z0 = axf(s) if callable(axf) else axf; c = np.array([-s, y0, z0]); V = []; F = []
    for k in range(n):
        a = 2 * PI * k / n + phase
        er = np.array([0, math.cos(a), math.sin(a)]); et = np.array([0, -math.sin(a), math.cos(a)])
        cd = np.array([-math.cos(stagger), 0, 0]) + et * math.sin(stagger); nd = np.cross(cd, er)
        b = len(V)
        for rr in (r0, r1):
            for cc in (-chord / 2, chord / 2):
                for tt in (-thick / 2, thick / 2): V.append(tuple(c + er * rr + cd * cc + nd * tt))
        F += [tuple(b + i for i in f) for f in BOXF]
    return mesh(name, V, F, material, parent, smooth=False)

def torus_ring(name, s, axf, R, r, material, parent=None, seg=48, ring=8):
    y0, z0 = axf; V = []; F = []
    for i in range(seg):
        a = 2 * PI * i / seg
        for j in range(ring):
            b = 2 * PI * j / ring; rr = R + r * math.cos(b)
            V.append((-s + r * math.sin(b), y0 + rr * math.cos(a), z0 + rr * math.sin(a)))
    for i in range(seg):
        for j in range(ring):
            a_ = i * ring + j; b_ = i * ring + (j + 1) % ring; c_ = ((i + 1) % seg) * ring + j; d_ = ((i + 1) % seg) * ring + (j + 1) % ring
            F.append((a_, c_, d_, b_))
    return mesh(name, V, F, material, parent)

def bez(p0, p1, p2, n=10):
    p0, p1, p2 = map(np.array, (p0, p1, p2))
    return [tuple((1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2) for t in np.linspace(0, 1, n)]

def red_star(name, c, n, up, R, parent):
    star(name + ' (окантовка)', c, n, up, R * 1.17, WHT, parent=parent, lift=0.005)
    star(name, c, n, up, R, RED, parent=parent, lift=0.009)

def surf_plate(S, name, u0, u1, x0, x1, face, t, material, parent=None, lift=0.002, nu=4, nx=6, explode=None):
    """Тонкая панель по поверхности профиля (интерцептор, гребень, люк)."""
    us = np.linspace(u0, u1, nu); xs = np.linspace(x0, x1, nx); V = []
    for ins in (-lift, t):
        for u in us:
            for x in xs: V.append(S.pt(u, x, face, ins))
    o = nu * nx; F = grid_faces(nu, nx) + [tuple(o + i for i in f[::-1]) for f in grid_faces(nu, nx)]
    for j in range(nx - 1):
        F.append((j, o + j, o + j + 1, j + 1)); a = (nu - 1) * nx; F.append((a + j + 1, o + a + j + 1, o + a + j, a + j))
    for i in range(nu - 1):
        a = i * nx; b = (i + 1) * nx; F.append((b, o + b, o + a, a)); F.append((a + nx - 1, o + a + nx - 1, o + b + nx - 1, b + nx - 1))
    return mesh(name, V, F, material, parent, smooth=False, explode=explode)

def rot_about(P, p0, axis, ang):
    """Поворот точек P вокруг оси (p0, axis) на угол ang (формула Родрига)."""
    k = np.array(axis, float); k /= np.linalg.norm(k); p0 = np.array(p0, float); out = []
    c, s = math.cos(ang), math.sin(ang)
    for p in P:
        v = np.array(p, float) - p0
        out.append(tuple(p0 + v * c + np.cross(k, v) * s + k * np.dot(k, v) * (1 - c)))
    return out

def th_at(Bd, s, z, side=1):
    lo, hi = -PI / 2, PI / 2
    for _ in range(40):
        m = (lo + hi) / 2
        if Bd.pt(s, m)[2] < z: lo = m
        else: hi = m
    return m if side > 0 else PI - m

def tri_report():
    rep = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        r = o
        while r.parent is not None: r = r.parent
        rep[r.name] = rep.get(r.name, 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
    for k in sorted(rep): print(f'  {k:45s} {rep[k]:7d}')

# ---------------------------------------------------------------- фюзеляж (s, ширина, верх, низ)
RAW = [(0.5, 1.00, 2.26, 1.50), (0.9, 1.28, 2.44, 1.38), (1.4, 1.49, 2.54, 1.30), (1.9, 1.60, 2.62, 1.27), (2.4, 1.64, 2.72, 1.25),
       (3.4, 1.64, 2.76, 1.22), (4.4, 1.64, 2.88, 1.20), (5.0, 1.64, 2.97, 1.18), (9.5, 1.64, 2.98, 1.16), (12.0, 1.64, 2.98, 1.13),
       (13.5, 1.62, 2.96, 1.15), (14.6, 1.54, 2.88, 1.26), (15.6, 1.36, 2.74, 1.42)]
B = Body([(s, w, t - b, (t + b) / 2) for s, w, t, b in RAW], p=2.2)
COCK = (2.3, 4.5); CAB_TH = (math.radians(66), math.radians(114)); SPLIT = 12.4
ZC = 2.08                               # ось двигателя
ZI = 1.88                               # ось воздухозаборника
NBAY = (2.3, 3.95)                     # ниша передней опоры: снизу шпангоуты разомкнуты
NB_TH = (1.5 * PI - 0.22, 1.5 * PI + 0.22)
GSP = [7.72, 9.44, 10.96]               # лонжероны неподвижной части крыла у борта
FR_S = sorted(set([round(x, 2) for x in np.arange(0.55, 15.55, 0.45)] + GSP))
FR_S = [s for i, s in enumerate(FR_S) if i == 0 or s - FR_S[i - 1] > 0.12 or s in GSP]
FR_S = [s for s in FR_S if not any(0 < abs(s - g) < 0.2 for g in GSP)]
STRONG = {s for s in FR_S if any(abs(s - a) < 0.23 for a in (COCK[0], COCK[1], 5.3, 7.72, 9.44, 10.96, SPLIT, 13.9, 15.3))}
g_fus = group('01 • Фюзеляж: носовая и средняя часть', (0.6, 0, 0.3))
g_tail = group('02 • Хвостовая часть фюзеляжа', (-2.4, 0, 0.1))
f1 = group('Шпангоуты носовой и средней части', (0, 0, 0.3), g_fus); f2 = group('Стрингеры и лонжероны фюзеляжа', (0, 0, -0.25), g_fus)
f3 = group('Шпангоуты хвостовой части', (0, 0, 0.25), g_tail); f4 = group('Стрингеры хвостовой части', (0, 0, -0.25), g_tail)
for i, s in enumerate(FR_S):
    par = f3 if s > SPLIT else f1
    strong = s in STRONG
    d = 0.11 if strong else 0.05; th = 0.035 if strong else 0.02
    nm = f'Шпангоут {i+1}' + (' (усиленный)' if strong else '')
    m_ = STL if strong else FR
    if COCK[0] < s < COCK[1] and NBAY[0] < s < NBAY[1]:
        B.ring(nm, s, d, th, m_, th0=CAB_TH[1], th1=NB_TH[0], seg=28, parent=par)
        B.ring(nm, s, d, th, m_, th0=NB_TH[1] - 2 * PI, th1=CAB_TH[0], seg=28, parent=par)
    elif COCK[0] < s < COCK[1]:
        B.ring(nm, s, d, th, m_, th0=CAB_TH[1], th1=CAB_TH[0] + 2 * PI, seg=56, parent=par)
    else:
        B.ring(nm, s, d, th, m_, seg=60, parent=par)
NSTR = 22
for k in range(NSTR):
    th = 2 * PI * k / NSTR + PI / NSTR
    segs = [(0.6, SPLIT - 0.02)]
    if CAB_TH[0] - 0.05 < th < CAB_TH[1] + 0.05: segs = [(0.6, COCK[0]), (COCK[1], SPLIT - 0.02)]
    elif NB_TH[0] - 0.1 < th < NB_TH[1] + 0.1: segs = [(0.6, NBAY[0]), (NBAY[1], SPLIT - 0.02)]
    for a, b in segs: B.stringer('Стрингер', th, a, b, FR, parent=f2)
    B.stringer('Стрингер', th, SPLIT + 0.06, 15.5, FR, parent=f4, h=0.03)
for th in (math.radians(25), math.radians(155), math.radians(205), math.radians(335)):
    B.stringer('Лонжерон фюзеляжа', th, 2.0, SPLIT - 0.04, STL, h=0.07, b=0.045, parent=f2)
    B.stringer('Лонжерон хвостовой части', th, SPLIT + 0.06, 15.3, STL, h=0.06, b=0.04, parent=f4)
for th in CAB_TH:
    B.stringer('Бимс выреза кабины', th, 1.9, 4.9, STL, h=0.07, b=0.04, parent=f2)
# стыковые узлы отъёмной хвостовой части (снимается для замены двигателя)
for k in range(8):
    a = 2 * PI * k / 8 + PI / 8
    p = np.array(B.pt(SPLIT, a, 0.06))
    cyl('Стыковой болт хвостовой части', tuple(p + np.array([0.08, 0, 0])), tuple(p + np.array([-0.08, 0, 0])), 0.022, STL, seg=8, parent=f3)
HS.append(('Шпангоуты и стрингеры', B.pt(8.0, math.radians(50)), 'Фюзеляж-полумонокок: шпангоуты, стрингеры, четыре лонжерона и работающая обшивка. Усиленные шпангоуты стоят по кабине, по лонжеронам неподвижной части крыла и в стыке хвостовой части, которая отстыковывается для замены двигателя.'))

# гаргрот: надстройка над фюзеляжем от фонаря до киля, внутри — тяги управления, трубопроводы и жгуты
Bg = Body([(4.45, 0.60, 0.60, 2.79), (6.0, 0.56, 0.58, 2.79), (10.5, 0.52, 0.56, 2.79), (11.6, 0.44, 0.50, 2.79), (12.5, 0.18, 0.34, 2.80)], p=2.4)
gg = group('Гаргрот', (0, 0, 0.35), g_fus)
for s in np.arange(4.7, 12.4, 0.45):
    Bg.ring('Шпангоут гаргрота', float(s), 0.03, 0.015, FR, th0=0.05, th1=PI - 0.05, seg=20, parent=gg)
for t in (0.25, PI / 2, PI - 0.25):
    Bg.stringer('Стрингер гаргрота', t, 4.5, 12.3, FR, h=0.022, b=0.016, parent=gg)
for k, (y, z, r, m_) in enumerate(((0.08, 2.90, 0.012, STL), (-0.08, 2.90, 0.012, STL), (0.14, 2.86, 0.016, PIPE), (-0.14, 2.86, 0.016, PIPE), (0.0, 2.84, 0.024, CUSH))):
    nm = ('Тяга управления стабилизатором', 'Тяга управления рулём направления', 'Трубопровод гидросистемы', 'Трубопровод гидросистемы', 'Жгут электропроводки')[k]
    tube(nm, [(-4.6, y, z - 0.08), (-5.2, y, z), (-11.8, y, z), (-12.6, y * 0.6, z - 0.12), (-13.9, y * 0.6, z - 0.32)], r, m_, seg=8, parent=gg, n=40)

# ---------------------------------------------------------------- воздухозаборник, каналы, баки
g_air = group('09 • Воздухозаборник, каналы и баки', (1.0, 0, 0.9))
revolve('Губа воздухозаборника', [(0.46, 0.43), (0.48, 0.405), (0.53, 0.395), (0.62, 0.39)], (0, ZI), SKIN[0], seg=64, parent=g_air)
revolve('Входной канал', [(0.50, 0.40), (1.0, 0.43), (1.6, 0.46), (2.0, 0.46)], (0, ZI), DARK, seg=56, parent=g_air)
gcone = group('Подвижный центральный конус', (0.9, 0, 0), g_air)
revolve('Центральный конус', [(0.0, 0.0), (0.3, 0.12), (0.7, 0.24), (1.0, 0.27), (1.15, 0.272)], (0, ZI), CONE, seg=40, parent=gcone, cap1=True)
revolve('Радиопрозрачный носок конуса', [(-0.02, 0.0), (0.0, 0.012), (0.16, 0.065), (0.2, 0.072)], (0, ZI), DIEL, seg=24, parent=gcone, cap0=True)
revolve('Отсек дальномера СРД-5М', [(1.17, 0.27), (1.7, 0.255), (2.05, 0.17)], (0, ZI), EQ, seg=32, parent=gcone, cap1=True)
box('Блок дальномера', (-1.6, 0, ZI + 0.02), (0.35, 0.3, 0.22), BLK, parent=gcone)
cyl('Шток выдвижения конуса', (-1.95, 0, ZI), (-2.6, 0, ZI), 0.045, CHROME, seg=12, parent=gcone)
cyl('Гидроцилиндр конуса', (-2.55, 0, ZI), (-3.25, 0, ZI - 0.02), 0.07, STL, seg=14, parent=g_air)
for k in range(3):
    a = PI / 2 + k * 2 * PI / 3
    plate('Стойка крепления конуса', [(-1.45, 0.26 * math.cos(a), ZI + 0.26 * math.sin(a)), (-1.45, 0.45 * math.cos(a), ZI + 0.45 * math.sin(a)),
                                     (-1.85, 0.46 * math.cos(a), ZI + 0.46 * math.sin(a)), (-1.85, 0.24 * math.cos(a), ZI + 0.24 * math.sin(a))], 0.025, FR,
          normal=(0, -math.sin(a), math.cos(a)), parent=g_air)
def duct_ax(sg):
    return lambda s: (sg * float(np.interp(s, [1.95, 2.7, 4.5, 5.9], [0.22, 0.44, 0.44, 0.16])),
                      float(np.interp(s, [1.95, 2.7, 4.5, 5.9], [ZI - 0.04, 1.69, 1.71, ZC])))
RD = lambda s: float(np.interp(s, [1.95, 2.7, 4.5, 5.9], [0.28, 0.245, 0.25, 0.36]))
for sg, nm in ((1, 'левый'), (-1, 'правый')):
    gd = group(f'Воздушный канал {nm}', (0, sg * 0.3, 0), g_air)
    revolve('Канал в обход кабины', [(s, RD(s)) for s in np.linspace(1.95, 5.9, 9)], duct_ax(sg), SKIN[1], seg=32, parent=gd, n=40)
    for s in (2.5, 3.1, 3.7, 4.3, 4.9, 5.5):
        y, z = duct_ax(sg)(s); revolve('Обруч канала', [(s - 0.012, RD(s) + 0.004), (s + 0.012, RD(s) + 0.004)], (y, z), FR, seg=32, parent=gd)
    # створки подпитки (на взлёте открываются внутрь)
    for zz in (1.62, 2.12):
        sm = 2.0; y = B.pt(sm, th_at(B, sm, zz, sg))[1]
        obox('Створка подпитки воздухозаборника', (-sm, y - sg * 0.07, zz), (1, 0, 0), (0, sg * 0.35, 1), (0.24, 0.16, 0.015), DOOR, parent=gd)
revolve('Общий канал перед двигателем', [(5.6, 0.40), (7.0, 0.44), (9.0, 0.48), (10.32, 0.50)], (0, ZC), SKIN[1], seg=48, parent=g_air)
for s in np.arange(6.0, 10.3, 0.6):
    r = float(np.interp(s, [5.6, 7.0, 9.0, 10.32], [0.40, 0.44, 0.48, 0.50]))
    revolve('Обруч канала', [(s - 0.012, r + 0.004), (s + 0.012, r + 0.004)], (0, ZC), FR, seg=40, parent=g_air)
gtk = group('Фюзеляжные топливные баки', (0, 0, 0.6), g_air)
for k, (s0, s1) in enumerate(((5.7, 7.05), (7.15, 8.5), (8.6, 10.05))):
    r0 = float(np.interp(s0, [5.6, 10.32], [0.42, 0.51])) + 0.04
    annsec(f'Фюзеляжный бак {k+1} (верхний, седловидный)', s0, s1, r0, 0.74, -0.45, PI + 0.45, (0, ZC), TANK, parent=gtk, seg=30)
    annsec(f'Фюзеляжный бак {k+1} (нижний)', s0, s1, r0, 0.70, 1.5 * PI - 0.62, 1.5 * PI + 0.62, (0, ZC), TANK, parent=gtk, seg=14)
    for s in np.linspace(s0 + 0.15, s1 - 0.15, 3):
        shell('Ложемент бака', [(s - 0.015, 0.755), (s + 0.015, 0.755)], (0, ZC), FR, -0.45, PI + 0.45, seg=24, parent=gtk)
    cyl('Заливная горловина', (-(s0 + s1) / 2, 0.2, ZC + 0.66), (-(s0 + s1) / 2, 0.2, ZC + 0.86), 0.05, STL, seg=12, parent=gtk)
for sg in (1, -1):
    tube('Топливопровод к двигателю', [(-9.9, sg * 0.55, ZC - 0.45), (-10.5, sg * 0.58, ZC - 0.5), (-10.9, sg * 0.45, ZC - 0.6), (-11.0, sg * 0.25, ZC - 0.66)], 0.02, PIPE, parent=g_air, n=20)
box('Расходный отсек', (-9.6, 0, ZC - 0.62), (0.7, 0.5, 0.14), TANK, parent=gtk)
HS.append(('Воздухозаборник и конус', (-0.4, 0.35, ZI + 0.35), 'Лобовой воздухозаборник с подвижным центральным конусом: конус выдвигается гидроцилиндром и держит скачки уплотнения у губы на сверхзвуке. В конусе стоит радиодальномер. Каналы обходят кабину с двух сторон и сходятся в общий канал под баками.'))

# ---------------------------------------------------------------- кабина
g_cab = group('03 • Кабина лётчика', (0.2, 0, 1.4))
zf = 2.0
plate('Пол кабины', [(-2.35, 0.3, zf), (-4.45, 0.36, zf), (-4.45, -0.36, zf), (-2.35, -0.3, zf)], 0.02, CAB, parent=g_cab)
plate('Задняя стенка кабины', [(-4.48, 0.42, zf), (-4.48, -0.42, zf), (-4.48, -0.40, 2.78), (-4.48, 0.40, 2.78)], 0.02, CAB, normal=(1, 0, 0), parent=g_cab)
for sg in (1, -1):
    yw = sg * 0.45
    plate('Борт кабины', [(-2.35, yw, zf), (-4.45, yw, zf), (-4.45, sg * 0.43, zf + 0.74), (-2.35, sg * 0.43, zf + 0.72)], 0.015, CAB, normal=(0, 1, 0), parent=g_cab)
    box('Боковой пульт', (-3.45, sg * 0.36, zf + 0.42), (1.05, 0.15, 0.05), EQ, parent=g_cab)
    box('Стенка пульта', (-3.45, sg * 0.29, zf + 0.21), (1.05, 0.012, 0.42), EQ, parent=g_cab)
    boxes('Щитки и тумблеры', [((-3.0 - 0.13 * k, sg * 0.37, zf + 0.455), (0.07, 0.09, 0.025)) for k in range(7)], BLK, parent=g_cab)
    cyls('Тумблеры', [((-3.0 - 0.13 * k + dx, sg * 0.37, zf + 0.465), (-3.0 - 0.13 * k + dx, sg * 0.37, zf + 0.5), 0.004) for k in range(7) for dx in (-0.02, 0.02)], STL, seg=5, parent=g_cab)
    cyl('Педаль: тяга', (-2.62, sg * 0.14, zf + 0.12), (-2.85, sg * 0.14, zf + 0.06), 0.012, STL, seg=8, parent=g_cab)
    plate('Педаль', [(-2.56, sg * 0.10, zf + 0.06), (-2.56, sg * 0.19, zf + 0.06), (-2.62, sg * 0.19, zf + 0.27), (-2.62, sg * 0.10, zf + 0.27)], 0.02, BLK, normal=(1, 0, -0.3), parent=g_cab)
cyl('Ось педалей', (-2.75, 0.22, zf + 0.06), (-2.75, -0.22, zf + 0.06), 0.02, STL, seg=10, parent=g_cab)
# РУД и рычаг стреловидности на левом пульте
cyl('Рычаг управления двигателем', (-3.35, 0.37, zf + 0.44), (-3.18, 0.37, zf + 0.62), 0.012, STL, seg=8, parent=g_cab)
box('Рукоятка РУД', (-3.17, 0.37, zf + 0.64), (0.07, 0.05, 0.08), BLK, parent=g_cab)
cyl('Рычаг управления стреловидностью крыла', (-3.75, 0.37, zf + 0.44), (-3.68, 0.37, zf + 0.58), 0.009, STL, seg=8, parent=g_cab)
box('Рукоятка рычага стреловидности', (-3.67, 0.37, zf + 0.595), (0.04, 0.04, 0.03), RED, parent=g_cab)
# ручка управления
box('Чехол основания ручки', (-3.3, 0, zf + 0.05), (0.15, 0.15, 0.09), BLK, parent=g_cab)
cyl('Ручка управления', (-3.3, 0, zf + 0.08), (-3.24, 0, zf + 0.5), 0.017, STL, seg=10, parent=g_cab)
cyl('Рукоятка ручки', (-3.24, 0, zf + 0.48), (-3.22, 0, zf + 0.62), 0.03, BLK, seg=12, parent=g_cab)
box('Гашетка', (-3.2, 0, zf + 0.57), (0.02, 0.02, 0.03), RED, parent=g_cab)
# приборная доска и прицел АСП-17
gp = group('Приборная доска и прицел', (0.2, 0, 0.1), g_cab)
zp = zf + 0.5
plate('Приборная доска', [(-2.850, 0.36, zp - 0.16), (-2.850, 0.36, zp + 0.10), (-2.850, 0.2, zp + 0.18), (-2.850, -0.2, zp + 0.18), (-2.850, -0.36, zp + 0.10), (-2.850, -0.36, zp - 0.16),
                          (-2.850, -0.14, zp - 0.24), (-2.850, 0.14, zp - 0.24)], 0.025, BLK, normal=(1, 0, 0.12), parent=gp)
DIALS = [(-0.26, 0.07, 0.04), (-0.16, 0.09, 0.042), (0.16, 0.09, 0.042), (0.26, 0.07, 0.04), (-0.27, -0.05, 0.036), (-0.17, -0.04, 0.04),
         (0.17, -0.04, 0.04), (0.27, -0.05, 0.036), (-0.09, -0.15, 0.032), (0.09, -0.15, 0.032), (-0.22, -0.14, 0.028), (0.22, -0.14, 0.028), (0.0, 0.11, 0.045)]
cyls('Ободки приборов', [((-2.860, y, zp + z), (-2.872, y, zp + z), r + 0.006) for y, z, r in DIALS], STL, seg=20, parent=gp, smooth=True)
cyls('Шкалы приборов', [((-2.872, y, zp + z), (-2.875, y, zp + z), r) for y, z, r in DIALS], DIAL, seg=20, parent=gp, smooth=True)
box('Индикатор навигационного комплекса', (-2.875, 0, zp - 0.04), (0.03, 0.16, 0.13), EQ, parent=gp)
box('Экран индикатора', (-2.892, 0, zp - 0.04), (0.005, 0.12, 0.09), ARMG, parent=gp)
box('Козырёк приборной доски', (-2.800, 0, zp + 0.2), (0.14, 0.46, 0.02), BLK, parent=gp)
box('Прицел АСП-17: блок', (-2.770, 0, zp + 0.27), (0.24, 0.15, 0.12), BLK, parent=gp)
plate('Прицел АСП-17: отражатель', [(-2.700, 0.07, zp + 0.34), (-2.700, -0.07, zp + 0.34), (-2.650, -0.07, zp + 0.46), (-2.650, 0.07, zp + 0.46)], 0.005, ARMG, normal=(0.9, 0, -0.4), parent=gp)
plate('Прицел АСП-17: защитное стекло', [(-2.750, 0.07, zp + 0.34), (-2.750, -0.07, zp + 0.34), (-2.720, -0.07, zp + 0.44), (-2.720, 0.07, zp + 0.44)], 0.004, GL, normal=(0.95, 0, -0.3), parent=gp)
# катапультное кресло К-36
seat = group('Катапультное кресло К-36', (0, 0, 0.9), g_cab)
sc = 3.55; tilt = math.radians(17)
def sp(dx, y, dz):     # точка кресла: dx назад от передней кромки чашки, dz вверх по спинке; спинка наклонена назад
    return (-(sc + dx + dz * math.sin(tilt)), y, zf + 0.24 + dz * math.cos(tilt))
box('Ракетный двигатель кресла', (-sc - 0.12, 0, zf + 0.12), (0.30, 0.48, 0.16), STL, parent=seat)
boxes('Чашка сиденья', [((-sc - 0.18, 0, zf + 0.26), (0.46, 0.50, 0.04)), ((-sc - 0.18, 0.255, zf + 0.34), (0.46, 0.03, 0.2)), ((-sc - 0.18, -0.255, zf + 0.34), (0.46, 0.03, 0.2))], SEAT, parent=seat)
box('Носимый аварийный запас (сиденье)', (-sc - 0.18, 0, zf + 0.33), (0.42, 0.44, 0.10), CUSH, parent=seat)
V = [sp(0.40, 0.25, 0.0), sp(0.40, -0.25, 0.0), sp(0.40, -0.25, 0.7), sp(0.40, 0.25, 0.7)]
plate('Спинка', V, 0.05, SEAT, normal=(math.cos(tilt), 0, math.sin(tilt)), parent=seat)
V = [sp(0.36, 0.2, 0.05), sp(0.36, -0.2, 0.05), sp(0.36, -0.2, 0.62), sp(0.36, 0.2, 0.62)]
plate('Подушка спинки', V, 0.04, CUSH, normal=(math.cos(tilt), 0, math.sin(tilt)), parent=seat)
obox('Контейнер спасательного парашюта', sp(0.50, 0, 0.5), (math.cos(tilt), 0, math.sin(tilt)), (0, 1, 0), (0.16, 0.44, 0.34), SEAT, parent=seat)
obox('Заголовник с контейнером стабилизирующих парашютов', sp(0.45, 0, 0.8), (math.cos(tilt), 0, math.sin(tilt)), (0, 1, 0), (0.24, 0.36, 0.2), SEAT, parent=seat)
obox('Подголовник', sp(0.34, 0, 0.76), (math.cos(tilt), 0, math.sin(tilt)), (0, 1, 0), (0.05, 0.22, 0.14), CUSH, parent=seat)
for sg in (1, -1):
    cyl('Телескопическая штанга стабилизации', sp(0.47, sg * 0.2, 0.6), sp(0.47, sg * 0.2, 0.82), 0.022, STL, seg=10, parent=seat)
    cyl('Направляющая кресла', sp(0.62, sg * 0.16, -0.2), sp(0.62, sg * 0.16, 0.7), 0.025, STL, seg=10, parent=seat)
    plate('Ограничитель разброса рук', [sp(0.05, sg * 0.27, 0.15), sp(0.36, sg * 0.27, 0.12), sp(0.38, sg * 0.27, 0.42), sp(0.18, sg * 0.27, 0.38)], 0.012, SEAT, normal=(0, 1, 0), parent=seat)
    plate('Плечевой ремень', [sp(0.33, sg * 0.12, 0.66), sp(0.2, sg * 0.10, 0.42), sp(0.18, sg * 0.07, 0.42), sp(0.31, sg * 0.09, 0.66)], 0.006, CUSH, normal=(0.6, 0, 0.8), parent=seat)
    tube('Ручка катапультирования', [(-sc + 0.02, sg * 0.06, zf + 0.30), (-sc + 0.05, sg * 0.07, zf + 0.40), (-sc + 0.03, sg * 0.16, zf + 0.42), (-sc - 0.02, sg * 0.18, zf + 0.33)], 0.012, YEL, seg=8, parent=seat, n=12)
    box('Захват ног', (-sc + 0.03, sg * 0.18, zf + 0.15), (0.06, 0.08, 0.12), SEAT, parent=seat)
cyl('Стреляющий механизм', sp(0.58, 0, -0.1), sp(0.58, 0, 0.75), 0.04, STL, seg=12, parent=seat)
HS.append(('Кабина и кресло К-36', (-3.4, 0, zf + 1.1), 'Кабина над каналами воздухозаборника: приборная доска с прицелом АСП-17, ручка, педали, РУД и рычаг стреловидности крыла на левом пульте. Катапультное кресло К-36 позволяет покинуть самолёт на любой скорости и высоте, в том числе на стоянке.'))

# ---------------------------------------------------------------- фонарь
g_can = group('04 • Фонарь кабины', (0.2, 0, 2.0))
zb = 2.74
CANT = [(2.3, 0.2, zb), (2.8, 0.55, 3.08), (3.4, 0.66, 3.22), (3.9, 0.66, 3.29), (4.5, 0.50, 3.10)]
Bc = Body([(s, w, 2 * (t - zb) + 0.02, zb) for s, w, t in CANT], p=2.4)
Bc.patch('Козырёк', 2.3, 2.85, 0, PI, GL, ns=12, nt=36, parent=g_can)
plate('Бронестекло козырька', [Bc.pt(2.5, PI / 2 + 0.5, 0.03), Bc.pt(2.5, PI / 2 - 0.5, 0.03), Bc.pt(2.78, PI / 2 - 0.4, 0.03), Bc.pt(2.78, PI / 2 + 0.4, 0.03)], 0.05, ARMG,
      normal=(0.65, 0, 0.75), parent=g_can)
for t in (PI / 2 + 0.55, PI / 2 - 0.55):
    tube('Стойка козырька', [Bc.pt(s, t, -0.004) for s in np.linspace(2.31, 2.85, 8)], 0.016, STL, seg=8, parent=g_can)
op = group('Откидная часть фонаря', (-0.2, 0, 0.45), g_can)
Bc.patch('Остекление откидной части', 2.88, 4.5, 0, PI, GL, ns=26, nt=36, parent=op)
for s, par in ((2.31, g_can), (2.85, g_can), (2.88, op), (3.75, op), (4.48, op)):
    Bc.ring('Переплёт фонаря', s, 0.04, 0.035, STL, th0=0.03, th1=PI - 0.03, seg=36, parent=par)
for t in (0.04, PI - 0.04):
    Bc.stringer('Нижний пояс откидной части', t, 2.88, 4.48, STL, h=0.035, b=0.035, parent=op)
revolve('Перископ обзора задней полусферы', [(3.0, 0.0), (3.04, 0.03), (3.2, 0.035), (3.26, 0.0)], (0, 3.21), STL, seg=12, parent=op)
cyl('Шарнир фонаря', (-4.55, 0.3, 2.86), (-4.55, -0.3, 2.86), 0.025, STL, seg=10, parent=g_can)
cyl('Гидроцилиндр открытия фонаря', (-4.3, -0.32, 2.12), (-4.42, -0.32, 2.78), 0.022, STL, seg=10, parent=g_can)
HS.append(('Фонарь кабины', Bc.pt(3.6, PI / 2), 'Фонарь с козырьком и бронестеклом, откидная часть поднимается вверх-назад на шарнире. Сверху — перископ обзора задней полусферы, за фонарём начинается гаргрот.'))

# ---------------------------------------------------------------- двигатель АЛ-21Ф-3
g_eng = group('08 • Двигатель АЛ-21Ф-3', (-0.8, 0, -1.5))
ax = (0, ZC)
WA, WB = -0.95, 1.05            # вырез в корпусах с левой стороны (+Y)
gc = group('Компрессор', (0.4, 0, 0), g_eng)
revolve('Обтекатель входного устройства', [(10.28, 0.0), (10.32, 0.08), (10.45, 0.15), (10.6, 0.19), (10.72, 0.2)], ax, ENG, seg=32, parent=gc, cap0=True)
revolve('Входной корпус', [(10.30, 0.52), (10.35, 0.51), (10.72, 0.50)], ax, ENG, seg=56, parent=gc)
blades('Стойки входного корпуса', 10.5, ax, 0.19, 0.50, 12, 0.22, 0.0, ENG, parent=gc, thick=0.03)
blades('Поворотные лопатки входного направляющего аппарата', 10.66, ax, 0.2, 0.495, 28, 0.08, -0.35, BLADE, parent=gc)
shell('Корпус компрессора (с вырезом)', [(10.72, 0.50), (11.3, 0.485), (12.0, 0.45), (12.35, 0.445)], ax, ENG, WB, WA + 2 * PI, seg=44, parent=gc)
for s in (10.72, 11.1, 11.5, 11.9, 12.35):
    r = float(np.interp(s, [10.72, 11.3, 12.0, 12.35], [0.50, 0.485, 0.45, 0.445]))
    revolve('Фланец корпуса', [(s - 0.015, r + 0.018), (s + 0.015, r + 0.018)], ax, STL, seg=56, parent=gc)
for a in (WA, WB):
    tube('Окантовка выреза', [(-10.72, 0.5 * math.cos(a), ZC + 0.5 * math.sin(a)), (-12.0, 0.45 * math.cos(a), ZC + 0.45 * math.sin(a)), (-12.35, 0.445 * math.cos(a), ZC + 0.445 * math.sin(a))], 0.01, STL, seg=6, parent=gc)
revolve('Барабан ротора компрессора', [(10.72, 0.20), (11.2, 0.25), (11.8, 0.30), (12.35, 0.32)], ax, TI, seg=40, parent=gc)
for k in range(14):
    s = 10.78 + k * 0.112
    rc = float(np.interp(s, [10.72, 11.3, 12.0, 12.35], [0.50, 0.485, 0.45, 0.445])) - 0.008
    rh = float(np.interp(s, [10.72, 11.2, 11.8, 12.35], [0.20, 0.25, 0.30, 0.32]))
    blades(f'Рабочие лопатки {k+1}-й ступени', s, ax, rh, rc, 40 + 2 * k, 0.05 - 0.002 * k, 0.7, BLADE, parent=gc)
    blades(f'Направляющий аппарат {k+1}-й ступени', s + 0.055, ax, rh + 0.004, rc + 0.004, 46 + 2 * k, 0.04 - 0.0015 * k, -0.5, ENG if k > 2 else BLADE, parent=gc, phase=0.05)
for s in (11.25, 11.7):
    torus_ring('Коллектор перепуска воздуха', s, ax, 0.53, 0.035, STL, parent=gc, seg=48, ring=8)
for k in range(10):
    a = 2 * PI * k / 10 + 0.3
    if WA < a < WB or WA < a - 2 * PI < WB: continue
    cyl('Гидроцилиндр поворота направляющих аппаратов', (-10.85, 0.53 * math.cos(a), ZC + 0.53 * math.sin(a)), (-11.45, 0.52 * math.cos(a), ZC + 0.52 * math.sin(a)), 0.02, STL, seg=8, parent=gc)
gk = group('Камера сгорания', (0, 0, 0), g_eng)
shell('Корпус камеры сгорания (с вырезом)', [(12.35, 0.445), (12.5, 0.50), (12.8, 0.51), (12.98, 0.49)], ax, ENG, WB, WA + 2 * PI, seg=44, parent=gk)
revolve('Наружная жаровая труба', [(12.42, 0.36), (12.5, 0.43), (12.9, 0.43), (12.97, 0.41)], ax, HOT, seg=48, parent=gk)
revolve('Внутренняя жаровая труба', [(12.42, 0.32), (12.5, 0.27), (12.9, 0.27), (12.97, 0.29)], ax, HOT, seg=40, parent=gk)
tube('Топливный коллектор', [(-12.44, 0.53 * math.cos(a), ZC + 0.53 * math.sin(a)) for a in np.linspace(0, 2 * PI, 48, endpoint=False)], 0.013, PIPE, seg=8, parent=gk, closed=True)
cyls('Форсунки', [((-12.42, 0.35 * math.cos(a), ZC + 0.35 * math.sin(a)), (-12.52, 0.35 * math.cos(a), ZC + 0.35 * math.sin(a)), 0.014) for a in np.linspace(0, 2 * PI, 24, endpoint=False)], STL, seg=8, parent=gk)
cyls('Подводы к форсункам', [((-12.44, 0.53 * math.cos(a), ZC + 0.53 * math.sin(a)), (-12.44, 0.36 * math.cos(a), ZC + 0.36 * math.sin(a)), 0.007) for a in np.linspace(0, 2 * PI, 12, endpoint=False)], PIPE, seg=6, parent=gk)
for a in (0.3, PI - 0.3):
    cyl('Запальное устройство', (-12.6, 0.56 * math.cos(a), ZC + 0.56 * math.sin(a)), (-12.6, 0.44 * math.cos(a), ZC + 0.44 * math.sin(a)), 0.025, STL, seg=10, parent=gk)
gt = group('Турбина', (-0.3, 0, 0), g_eng)
shell('Корпус турбины (с вырезом)', [(12.98, 0.49), (13.2, 0.50), (13.4, 0.50)], ax, STL, WB, WA + 2 * PI, seg=44, parent=gt)
cyl('Диски турбины', (-13.0, 0, ZC), (-13.38, 0, ZC), 0.26, STL, seg=32, parent=gt)
for k in range(3):
    s = 13.02 + k * 0.13
    blades(f'Сопловой аппарат {k+1}-й ступени турбины', s, ax, 0.27, 0.48, 40, 0.045, -0.75, HOT, parent=gt)
    blades(f'Рабочие лопатки {k+1}-й ступени турбины', s + 0.06, ax, 0.27, 0.475 + 0.006 * k, 60, 0.04, 0.8, HOT, parent=gt)
ga = group('Коробка агрегатов', (0, 0, -0.45), g_eng)
box('Коробка приводов агрегатов', (-11.2, 0, ZC - 0.62), (0.9, 0.36, 0.16), ENG, parent=ga)
obox('Вертикальная рессора привода', (-10.95, 0, ZC - 0.55), (0, 0, 1), (1, 0, 0), (0.12, 0.05, 0.05), STL, parent=ga)
cyl('Стартер ТС-21', (-10.75, 0, ZC - 0.62), (-10.4, 0, ZC - 0.62), 0.09, STL, seg=16, parent=ga)
cyl('Генератор', (-11.35, 0.22, ZC - 0.64), (-11.75, 0.22, ZC - 0.64), 0.08, ENG, seg=16, parent=ga)
cyl('Топливный насос-регулятор', (-11.3, -0.22, ZC - 0.62), (-11.7, -0.22, ZC - 0.62), 0.07, STL, seg=14, parent=ga)
cyl('Гидронасос', (-11.0, -0.24, ZC - 0.66), (-10.8, -0.24, ZC - 0.66), 0.06, STL, seg=14, parent=ga)
revolve('Маслобак', [(11.8, 0.02), (11.85, 0.08), (12.15, 0.085), (12.2, 0.02)], (0.28, ZC - 0.5), STL, seg=16, parent=ga, cap0=True, cap1=True)
tube('Топливопровод к коллектору', [(-11.7, -0.22, ZC - 0.6), (-12.1, -0.3, ZC - 0.5), (-12.44, -0.3, ZC - 0.43)], 0.012, PIPE, seg=8, parent=ga, n=12)
tube('Маслопровод', [(-12.0, 0.28, ZC - 0.42), (-11.5, 0.12, ZC - 0.52), (-11.2, 0.05, ZC - 0.54)], 0.009, PIPE, seg=6, parent=ga, n=12)
ab = group('Форсажная камера и сопло', (-1.0, 0, 0), g_eng)
revolve('Диффузор форсажной камеры', [(13.4, 0.50), (13.6, 0.52), (13.8, 0.53)], ax, BURN, seg=56, parent=ab)
revolve('Центральное тело', [(13.38, 0.25), (13.6, 0.22), (13.85, 0.14), (14.05, 0.0)], ax, STL, seg=32, parent=ab, cap1=True)
shell('Корпус форсажной камеры (с вырезом)', [(13.8, 0.53), (14.8, 0.535), (15.62, 0.535)], ax, BURN, WB, WA + 2 * PI, seg=48, parent=ab)
shell('Теплозащитный экран (с вырезом)', [(13.85, 0.50), (15.55, 0.50)], ax, HOT, WB + 0.05, WA + 2 * PI - 0.05, seg=48, parent=ab)
for s in np.arange(14.0, 15.6, 0.3):
    revolve('Пояс жёсткости', [(s - 0.015, 0.55), (s + 0.015, 0.55)], ax, STL, seg=56, parent=ab)
for s, R in ((13.9, 0.28), (14.0, 0.40)):
    torus_ring('Стабилизатор пламени', s, ax, R, 0.025, STL, parent=ab, seg=56, ring=6)
blades('Радиальные стабилизаторы пламени', 13.95, ax, 0.24, 0.47, 12, 0.08, 0.0, STL, parent=ab, thick=0.02)
for s, R in ((13.82, 0.34), (13.86, 0.45)):
    torus_ring('Форсажный топливный коллектор', s, ax, R, 0.012, PIPE, parent=ab, seg=48, ring=6)
# регулируемое сопло: створки и гидроцилиндры
NP = 16
for k in range(NP):
    a = 2 * PI * k / NP; ca, sa = math.cos(a), math.sin(a); da = PI / NP * 0.98
    pts = []
    for s, r in ((15.62, 0.535), (16.0, 0.47)):
        for dd in (-da, da): pts.append((-s, r * math.cos(a + dd), ZC + r * math.sin(a + dd)))
    plate('Створка сопла', [pts[0], pts[1], pts[3], pts[2]], 0.012, ENG, normal=(0.17, ca, sa), parent=ab)
    pts = []
    for s, r in ((15.5, 0.585), (16.02, 0.505)):
        for dd in (-da * 1.05, da * 1.05): pts.append((-s, r * math.cos(a + dd + da), ZC + r * math.sin(a + dd + da)))
    plate('Внешняя створка сопла', [pts[0], pts[1], pts[3], pts[2]], 0.008, TI, normal=(0.15, math.cos(a + da), math.sin(a + da)), parent=ab)
revolve('Кольцо управления створками', [(15.55, 0.59), (15.62, 0.59)], ax, STL, seg=56, parent=ab)
for k in range(8):
    a = 2 * PI * k / 8 + PI / 8
    cyl('Гидроцилиндр сопла', (-14.95, 0.6 * math.cos(a), ZC + 0.6 * math.sin(a)), (-15.55, 0.6 * math.cos(a), ZC + 0.6 * math.sin(a)), 0.03, STL, seg=10, parent=ab)
    cyl('Шток гидроцилиндра сопла', (-15.4, 0.6 * math.cos(a), ZC + 0.6 * math.sin(a)), (-15.62, 0.6 * math.cos(a), ZC + 0.6 * math.sin(a)), 0.016, CHROME, seg=8, parent=ab)
for s in (11.0, 13.2):
    for sg in (1, -1):
        cyl('Узел подвески двигателя', (-s, sg * 0.36, ZC + 0.36), (-s, sg * 0.56, ZC + 0.58), 0.025, STL, seg=10, parent=g_eng)
HS.append(('Двигатель АЛ-21Ф-3', (-11.6, 0.5, ZC + 0.3), 'ТРДФ конструкции А. М. Люльки: 14-ступенчатый осевой компрессор с поворотными направляющими аппаратами, кольцевая камера сгорания, трёхступенчатая турбина, форсажная камера и регулируемое сопло со створками. Коробка агрегатов — под двигателем. В корпусах показан вырез.'))

# ---------------------------------------------------------------- крыло: неподвижная часть и поворотные консоли
ZW = 1.92; DIH = -0.04; YP = 2.75
def zw(y): return ZW + max(y - YP, 0) * DIH
GLOVE = [(0.82, 5.3, 6.9, ZW, 0.07), (YP, 9.15, 3.05, ZW, 0.065)]
OUTER = [(YP, 9.15, 2.30, zw(YP), 0.065), (6.6, 11.2, 1.0, zw(6.6), 0.055), (6.84, 11.4, 0.85, zw(6.84), 0.05)]
XA = 0.76; GXF = 0.85
PIV = (10.18, YP - 0.2)                 # ось поворота консоли (s, |y|)
def gxc(Sf, u, s):
    le, c, off, t = Sf.st(u); return (s - le) / c
def wing_stringer(W, xc, face, u0, u1, parent, h=0.022, b=0.016):
    c = W.st((u0 + u1) / 2)[1]; dx = b / 2 / c; us = np.linspace(u0, u1, max(4, int((u1 - u0) / 0.3) + 2)); V = []
    for u in us: V += [W.pt(u, xc - dx, face, 0.004), W.pt(u, xc + dx, face, 0.004), W.pt(u, xc + dx, face, h), W.pt(u, xc - dx, face, h)]
    F = [(i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k) for i in range(len(us) - 1) for k in range(4)]
    F += [(0, 1, 2, 3), tuple((len(us) - 1) * 4 + k for k in (3, 2, 1, 0))]
    return mesh('Стрингер крыла', V, F, FR, parent, smooth=False)
def wing_box(W, name, u0, u1, x0, x1, inset, material, parent, nx=8, nu=4):
    xs = np.linspace(x0, x1, nx); loop = [(x, 1) for x in xs[::-1]] + [(x, -1) for x in xs]
    m = len(loop); V = []
    for u in np.linspace(u0, u1, nu):
        for x, f in loop: V.append(W.pt(u, x, f, inset))
    F = grid_faces(nu, m, closed_m=True) + [tuple(range(m))[::-1], tuple((nu - 1) * m + j for j in range(m))]
    return mesh(name, V, F, material, parent)
WS = {}; GS = {}; GP = {}
for side, nm in ((1, 'левое'), (-1, 'правое')):
    G = Surf(GLOVE, side=side); W = Surf(OUTER, side=side); GS[side] = G; WS[side] = W
    g = group(f'0{5 if side > 0 else 6} • Крыло {nm}', (0, side * 1.8, 0.1))
    gf = group('Неподвижная часть крыла', (0, 0, 0), g)
    for xc, nmS, m in ((0.06, 'Носовая стенка', FR), (0.35, 'Передний лонжерон', STL), (0.6, 'Главный лонжерон', STL), (0.82, 'Задний лонжерон', FR)):
        G.spar(nmS, xc, 0.85, YP, m, flange=0.08 if m is STL else 0.05, parent=gf)
    for u in np.arange(1.0, YP - 0.1, 0.3): G.rib('Нервюра', float(u), 0.02, GXF, FR, parent=gf, nx=14)
    G.rib('Бортовая нервюра', 0.86, 0.02, GXF, STL, thick=0.03, parent=gf, nx=14)
    for xc in (0.2, 0.47, 0.72):
        for face in (1, -1): wing_stringer(G, xc, face, 0.9, YP - 0.05, gf)
    gt_ = group('Кессон-бак неподвижной части', (0, 0, 0.4), g)
    wing_box(G, 'Кессон-бак', 1.3, 2.3, 0.37, 0.58, 0.02, TANK, gt_)
    G.solid('Закрылок неподвижной части', 1.0, 2.55, GXF + 0.005, 0.995, SKIN[2], parent=group('Закрылок неподвижной части', (-0.35, 0, -0.1), g))
    # узел поворота: вилка на конце неподвижной части, серьга консоли, вертикальная ось
    gpv = group('Узел поворота консоли', (0, side * 0.5, 0.35), g)
    py = side * PIV[1]; pz = ZW
    G.rib('Концевая нервюра (силовая)', YP - 0.03, 0.02, 0.9, STL, thick=0.05, parent=gpv, nx=16)
    for dz in (0.11, -0.11):
        obox('Проушина вилки неподвижной части', (-PIV[0], py - side * 0.12, pz + dz), (0, 1, 0), (1, 0, 0), (0.5, 0.42, 0.05), STL, parent=gpv)
    cyl('Ось поворота консоли', (-PIV[0], py, pz - 0.2), (-PIV[0], py, pz + 0.2), 0.07, CHROME, seg=20, parent=gpv)
    cyl('Втулка оси', (-PIV[0], py, pz - 0.08), (-PIV[0], py, pz + 0.08), 0.12, TI, seg=24, parent=gpv)
    for dz in (0.2, -0.2): cyl('Гайка оси', (-PIV[0], py, pz + dz), (-PIV[0], py, pz + dz * 1.2), 0.09, STL, seg=6, parent=gpv)
    # механизм поворота: гидроцилиндр от борта фюзеляжа к кронштейну консоли за осью
    horn = np.array([-(PIV[0] + 0.55), py, pz]); base = np.array([-(PIV[0] + 0.62), side * 0.95, pz])
    d = horn - base; L = np.linalg.norm(d); dn = d / L
    gm_ = group('Механизм поворота консоли', (0, side * 0.35, 0.25), g)
    cyl('Силовой цилиндр поворота консоли', tuple(base), tuple(base + dn * L * 0.62), 0.07, STL, seg=16, parent=gm_)
    cyl('Шток силового цилиндра', tuple(base + dn * L * 0.55), tuple(horn), 0.035, CHROME, seg=12, parent=gm_)
    cyl('Узел крепления цилиндра к борту', tuple(base + np.array([0, 0, -0.09])), tuple(base + np.array([0, 0, 0.09])), 0.045, STL, seg=12, parent=gm_)
    box('Кронштейн на силовом шпангоуте', tuple(base - np.array([0, side * 0.08, 0])), (0.3, 0.12, 0.2), STL, parent=gm_)
    tube('Трубопровод гидросистемы', [tuple(base + np.array([0.15, 0, 0.06])), tuple(base + np.array([0.2, side * 0.4, 0.07])), tuple(base + dn * L * 0.5 + np.array([0.0, 0, 0.08]))], 0.012, PIPE, seg=8, parent=gm_, n=10)
    # поворотная консоль
    gm = group('Поворотная консоль', (0, side * 1.3, 0), g)
    obox('Серьга консоли', (-PIV[0] - 0.1, py + side * 0.1, pz), (1, 0, 0), (0, 1, 0), (0.6, 0.55, 0.15), TI, parent=gm)
    obox('Кронштейн цилиндра (рычаг консоли)', tuple(horn + np.array([0.18, side * 0.05, 0])), (1, 0, 0), (0, 1, 0), (0.48, 0.14, 0.1), TI, parent=gm)
    cyl('Палец рычага', tuple(horn + np.array([0, 0, -0.08])), tuple(horn + np.array([0, 0, 0.08])), 0.03, STL, seg=10, parent=gm)
    for xc, nmS, m in ((0.18, 'Передний лонжерон', FR), (0.45, 'Главный лонжерон', STL), (0.68, 'Задний лонжерон', FR)):
        W.spar(nmS, xc, YP + 0.02, 6.55, m, flange=0.07 if m is STL else 0.05, parent=gm)
    for u in np.arange(YP + 0.2, 6.6, 0.3): W.rib('Нервюра', float(u), 0.13, XA - 0.02, FR, parent=gm, nx=12)
    W.rib('Корневая нервюра консоли', YP + 0.03, 0.12, XA - 0.02, STL, thick=0.035, parent=gm, nx=12)
    for xc in (0.3, 0.57):
        for face in (1, -1): wing_stringer(W, xc, face, YP + 0.05, 6.4, gm, h=0.018, b=0.014)
    wing_box(W, 'Кессон-бак консоли', YP + 0.3, 4.6, 0.2, 0.43, 0.015, TANK, gm)
    revolve('Аэронавигационный огонь', [(11.6, 0.0), (11.62, 0.03), (11.72, 0.03), (11.75, 0.0)], (side * 6.84, zw(6.84)), NAVR if side > 0 else NAVG, seg=12, parent=gm)
    # механизация консоли
    gsl = group('Предкрылки', (0.45, side * 0.15, 0.05), gm)
    Wsl = Surf([(u, le - 0.02, c, z, t) for (u, le, c, z, t) in OUTER], side=side)
    for u0, u1 in ((YP + 0.12, 4.75), (4.8, 6.5)):
        Wsl.solid('Предкрылок', u0, u1, 0.0, 0.12, SKIN[2], parent=gsl, nx=10)
        for u in np.linspace(u0 + 0.2, u1 - 0.2, 3):
            p = np.array(W.pt(u, 0.06, -1, 0.02)); cyl('Рельс предкрылка', tuple(p), tuple(p + np.array([-0.3, 0, 0.03])), 0.014, STL, seg=8, parent=gsl)
    gfl = group('Закрылки и элерон', (-0.4, side * 0.3, -0.05), gm)
    for u0, u1 in ((YP + 0.12, 4.0), (4.05, 5.1)):
        W.solid('Закрылок', u0, u1, XA + 0.005, 0.995, SKIN[2], parent=gfl)
    W.solid('Элерон', 5.15, 6.5, XA + 0.005, 0.995, SKIN[2], parent=gfl)
    for u in (YP + 0.4, 3.6, 4.4, 4.95, 5.4, 6.2):
        p = np.array(W.pt(u, XA, -1)); boxes('Кронштейн навески', [((p[0] - 0.12, p[1], p[2] - 0.06), (0.32, 0.025, 0.1))], STL, parent=gfl)
    for u in (3.4, 4.55):
        p = np.array(W.pt(u, 0.66, -1, 0.03)); q = np.array(W.pt(u, XA + 0.06, -1, -0.03))
        cyl('Привод закрылка', tuple(p), tuple(q), 0.022, STL, seg=8, parent=gfl)
    gsp = group('Интерцепторы', (0, 0, 0.35), gm)
    for u0, u1 in ((3.9, 4.75), (4.8, 5.6)):
        surf_plate(W, 'Интерцептор', u0, u1, 0.6, 0.74, 1, 0.012, DOOR, parent=gsp)
HS.append(('Крыло изменяемой стреловидности', WS[1].pt(4.8, 0.4, 1), 'Неподвижная часть крыла крепится к фюзеляжу, внешние консоли поворачиваются на шарнирах от 30° на взлёте и посадке до 63° на большой скорости. На консолях — предкрылки, двухсекционные закрылки, элероны и интерцепторы.'))
HS.append(('Узел поворота консоли', (-PIV[0], PIV[1], ZW + 0.2), 'На конце неподвижной части крыла стоит вилка с вертикальной осью, на ней — серьга консоли. Консоль поворачивает гидравлический силовой цилиндр, закреплённый на усиленном шпангоуте фюзеляжа.'))

# ---------------------------------------------------------------- оперение
g_emp = group('07 • Оперение', (-2.4, 0, 1.0))
FIN = [(2.7, 11.19, 5.09, 0, 0.05), (2.9, 11.6, 4.75, 0, 0.05), (5.05, 16.0, 1.05, 0, 0.04), (5.12, 16.15, 0.9, 0, 0.035)]
F = Surf(FIN, vertical=True)
gk = group('Киль', (0, 0, 0.4), g_emp)
F.spar('Передний лонжерон киля', 0.15, 2.75, 5.0, FR, parent=gk)
F.spar('Главный лонжерон киля', 0.42, 2.75, 5.0, STL, parent=gk); F.spar('Задняя стенка киля', 0.72, 2.75, 4.95, FR, parent=gk)
for u in np.arange(3.0, 5.0, 0.25): F.rib('Нервюра киля', float(u), 0.03, 0.72, FR, parent=gk)
for xc in (0.28, 0.56):
    for face in (1, -1):
        V = []; us = np.linspace(2.8, 4.9, 8)
        for u in us: V += [F.pt(u, xc - 0.004, face, 0.004), F.pt(u, xc + 0.004, face, 0.004), F.pt(u, xc + 0.004, face, 0.02), F.pt(u, xc - 0.004, face, 0.02)]
        mesh('Стрингер киля', V, [(i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k) for i in range(7) for k in range(4)], FR, parent=gk, smooth=False)
for u in (2.75, 3.3):
    for xc in (0.42, 0.72):
        p = np.array(F.pt(u, xc, 1)); cyl('Узел крепления киля', (p[0], 0.14, 2.72), (p[0], -0.14, 2.72), 0.03, STL, seg=10, parent=gk)
F.solid('Радиопрозрачная законцовка киля', 5.0, 5.12, 0.0, 0.7, DIEL, parent=gk, nx=10)
grn = group('Руль направления', (-0.35, 0, 0), g_emp)
F.solid('Руль направления', 3.2, 4.95, 0.74, 0.995, SKIN[2], parent=grn)
for u in (3.4, 4.1, 4.75):
    p = np.array(F.pt(u, 0.73, 1)); cyl('Узел навески руля', (p[0], 0.03, p[2]), (p[0] - 0.08, 0.03, p[2]), 0.014, STL, seg=8, parent=grn)
cyl('Рулевой привод', (-14.6, 0, 2.95), (-15.05, 0, 3.22), 0.03, STL, seg=10, parent=grn)
# контейнер тормозного парашюта в основании киля
gch = group('Контейнер тормозного парашюта', (-0.6, 0, 0.3), g_emp)
revolve('Контейнер тормозного парашюта', [(13.6, 0.0), (13.9, 0.11), (14.4, 0.16), (15.9, 0.16), (16.1, 0.15)], (0, 2.93), SKIN[0], seg=28, parent=gch, cap0=True)
revolve('Крышка контейнера', [(16.1, 0.15), (16.3, 0.12), (16.45, 0.0)], (0, 2.93), SKIN[1], seg=28, parent=gch)
revolve('Тормозной парашют (уложен)', [(14.6, 0.0), (14.7, 0.12), (15.8, 0.12), (15.9, 0.0)], (0, 2.93), CHUTE, seg=16, parent=gch)
ZS = 1.87
STAB = [(0.82, 13.5, 2.7, ZS, 0.045), (2.25, 15.66, 1.49, ZS, 0.04), (2.53, 16.4, 0.8, ZS, 0.035)]
TS = {}
for side in (1, -1):
    S = Surf(STAB, side=side); TS[side] = S
    gst = group('Цельноповоротный стабилизатор ' + ('левый' if side > 0 else 'правый'), (0, side * 0.6, 0.2), g_emp)
    S.spar('Лонжерон стабилизатора', 0.36, 0.85, 2.45, STL, parent=gst)
    S.spar('Передняя стенка', 0.1, 0.85, 2.45, FR, parent=gst, flange=0.03)
    S.spar('Задняя стенка', 0.75, 0.85, 2.3, FR, parent=gst, flange=0.03)
    for u in np.arange(0.95, 2.45, 0.2): S.rib('Нервюра стабилизатора', float(u), 0.02, 0.95, FR, parent=gst)
    S.solid('Носок стабилизатора', 0.85, 2.53, 0.0, 0.1, SKIN[1], parent=gst, nx=8)
    S.solid('Хвостовая часть стабилизатора', 0.85, 2.45, 0.75, 0.995, SKIN[1], parent=gst, nx=8)
    p = np.array(S.pt(0.82, 0.36, 1)); p[2] = ZS
    cyl('Ось поворота стабилизатора', tuple(p + np.array([0, -side * 0.3, 0])), tuple(p + np.array([0, side * 0.35, 0])), 0.045, CHROME, seg=12, parent=gst)
    cyl('Опорный подшипник оси', tuple(p + np.array([0, -side * 0.12, 0])), tuple(p + np.array([0, -side * 0.02, 0])), 0.08, STL, seg=16, parent=gst)
    obox('Рычаг стабилизатора', tuple(p + np.array([0, -side * 0.2, 0.16])), (0, 0, 1), (1, 0, 0), (0.32, 0.06, 0.05), STL, parent=gst)
    cyl('Бустер стабилизатора', (p[0] + 0.6, side * 0.38, ZS + 0.55), (p[0] + 0.05, side * 0.38, ZS + 0.3), 0.045, STL, seg=12, parent=gst)
HS.append(('Оперение', F.pt(4.0, 0.4, 1), 'Стреловидный киль с рулём направления и радиопрозрачной законцовкой, в основании — контейнер тормозного парашюта. Стабилизатор цельноповоротный, каждую половину поворачивает бустер через рычаг на оси.'))

# ---------------------------------------------------------------- тормозные щитки
gbr = group('Тормозные щитки', (-0.3, 0, 0.0), g_tail)
for sg in (1, -1):
    for tc in (math.radians(38), -math.radians(38)):
        th0 = tc if sg > 0 else PI - tc
        ths = np.linspace(th0 - 0.3, th0 + 0.3, 10); ss = np.linspace(12.55, 13.35, 6)
        hinge = np.array(B.pt(12.55, th0)); axis = np.array(B.pt(12.55, th0 + 0.3)) - np.array(B.pt(12.55, th0 - 0.3))
        ang = -0.45 * (1 if (sg > 0) == (tc > 0) else -1) * (1 if tc > 0 else 1)
        Vo = [B.pt(s, t, -0.004) for s in ss for t in ths]; Vi = [B.pt(s, t, 0.02) for s in ss for t in ths]
        # знак поворота выбирается так, чтобы задняя кромка отходила от борта наружу
        test = rot_about([B.pt(13.35, th0)], hinge, axis, 0.4)[0]
        cen = np.array([-13.35, 0, B.sec(13.35)[2]]); out = np.linalg.norm(np.array(test) - cen) > np.linalg.norm(np.array(B.pt(13.35, th0)) - cen)
        a_ = 0.42 if out else -0.42
        Vo = rot_about(Vo, hinge, axis, a_); Vi = rot_about(Vi, hinge, axis, a_)
        n = len(ss) * len(ths); Fq = grid_faces(len(ss), len(ths), flip=True) + [tuple(n + i for i in f[::-1]) for f in grid_faces(len(ss), len(ths), flip=True)]
        m_ = len(ths)
        for j in range(m_ - 1):
            Fq.append((j, j + 1, n + j + 1, n + j)); a = (len(ss) - 1) * m_; Fq.append((a + j + 1, a + j, n + a + j, n + a + j + 1))
        for i in range(len(ss) - 1):
            a = i * m_; b = (i + 1) * m_; Fq.append((b, a, n + a, n + b)); Fq.append((a + m_ - 1, b + m_ - 1, n + b + m_ - 1, n + a + m_ - 1))
        mesh('Тормозной щиток', Vo + Vi, Fq, DOOR, parent=gbr, smooth=True)
        pa = np.array(B.pt(12.75, th0, 0.08)); pb = np.array(rot_about([B.pt(13.05, th0, 0.02)], hinge, axis, a_)[0])
        cyl('Гидроцилиндр тормозного щитка', tuple(pa), tuple(pa + (pb - pa) * 0.6), 0.03, STL, seg=10, parent=gbr)
        cyl('Шток', tuple(pa + (pb - pa) * 0.5), tuple(pb), 0.016, CHROME, seg=8, parent=gbr)
HS.append(('Тормозные щитки', B.pt(13.0, math.radians(38)), 'Четыре тормозных щитка на хвостовой части фюзеляжа выпускаются гидроцилиндрами, для посадки в хвосте есть ещё тормозной парашют.'))

# ---------------------------------------------------------------- шасси
g_gear = group('10 • Шасси', (0, 0, -1.3))
gn = group('Передняя опора', (0.6, 0, 0), g_gear)
SN = 3.83; RN = 0.31
cyl('Траверса передней опоры', (-3.66, 0.15, 1.52), (-3.66, -0.15, 1.52), 0.035, STL, seg=12, parent=gn)
cyl('Цилиндр амортизатора', (-3.66, 0, 1.52), (-3.74, 0, 0.82), 0.06, GEAR, seg=16, parent=gn)
cyl('Шток амортизатора', (-3.74, 0, 0.84), (-3.77, 0, 0.60), 0.04, CHROME, seg=14, parent=gn)
box('Траверса вилки', (-3.78, 0, 0.6), (0.1, 0.3, 0.06), GEAR, parent=gn)
for sg in (1, -1): cyl('Вилка', (-3.78, sg * 0.13, 0.6), (-SN, sg * 0.13, RN), 0.022, GEAR, seg=10, parent=gn)
cyl('Ось колеса', (-SN, 0.14, RN), (-SN, -0.14, RN), 0.022, STL, seg=10, parent=gn)
wheel('Колесо передней опоры 660×200', (-SN, 0, RN), RN, 0.2, TYRE, HUB, parent=gn)
Vm = [(-SN + 0.41 * math.cos(a), yy, RN + 0.41 * math.sin(a)) for a in np.linspace(0.35, PI - 0.35, 12) for yy in (-0.13, 0.13)]
mesh('Грязевой щиток', Vm, grid_faces(12, 2), GEAR, parent=gn, smooth=True)
mesh('Грязевой щиток', Vm, [f[::-1] for f in grid_faces(12, 2)], GEAR, parent=gn, smooth=True)
cyl('Шлиц-шарнир', (-3.70, 0, 0.92), (-3.62, 0, 0.78), 0.012, STL, seg=6, parent=gn); cyl('Шлиц-шарнир', (-3.62, 0, 0.78), (-3.76, 0, 0.64), 0.012, STL, seg=6, parent=gn)
cyl('Складывающийся подкос', (-3.70, 0, 1.06), (-3.35, 0, 1.18), 0.024, GEAR, seg=10, parent=gn)
cyl('Складывающийся подкос', (-3.35, 0, 1.18), (-2.95, 0, 1.52), 0.024, GEAR, seg=10, parent=gn)
cyl('Цилиндр уборки', (-3.68, 0.07, 1.2), (-3.0, 0.07, 1.55), 0.025, STL, seg=10, parent=gn)
cyl('Шток цилиндра уборки', (-3.45, 0.07, 1.32), (-3.68, 0.07, 1.2), 0.012, CHROME, seg=8, parent=gn)
boxes('Ниша передней опоры', [((-3.12, 0.16, 1.45), (1.65, 0.01, 0.34)), ((-3.12, -0.16, 1.45), (1.65, 0.01, 0.34)), ((-3.12, 0, 1.62), (1.65, 0.32, 0.01)), ((-3.95, 0, 1.45), (0.01, 0.32, 0.34))], CAB, parent=gn)
for sg in (1, -1):
    gd = group('Створка передней опоры', (0, sg * 0.15, 0), gn)
    plate('Створка передней опоры', [(-2.5, sg * 0.17, 1.27), (-3.92, sg * 0.17, 1.25), (-3.92, sg * 0.21, 0.98), (-2.5, sg * 0.21, 1.0)], 0.012, SKIN[1], normal=(0, 1, -0.12 * sg), parent=gd)
    for s in (2.7, 3.7): cyl('Петля створки', (-s, sg * 0.17, 1.27), (-s - 0.06, sg * 0.17, 1.27), 0.014, STL, seg=8, parent=gd)
SG = 9.03; RW = 0.40
for side in (1, -1):
    G = GS[side]
    gm = group('Основная опора ' + ('левая' if side > 0 else 'правая'), (0, side * 0.6, 0), g_gear)
    ys = side * 2.15; yw = side * 1.97
    top = np.array(G.pt(2.15, gxc(G, 2.15, 8.92), -1, 0.03))
    cyl('Узел навески стойки', (-8.75, ys, top[2] + 0.04), (-9.1, ys, top[2] + 0.04), 0.045, STL, seg=12, parent=gm)
    cyl('Цилиндр амортизатора', (-8.92, ys, top[2] + 0.04), (-8.88, ys, 0.95), 0.075, GEAR, seg=18, parent=gm)
    cyl('Шток амортизатора', (-8.88, ys, 0.97), (-8.86, ys, 0.70), 0.05, CHROME, seg=16, parent=gm)
    obox('Рычаг подвески колеса', (-8.95, ys, 0.6), (-0.7, 0, -0.7), (0, 1, 0), (0.42, 0.12, 0.1), GEAR, parent=gm)
    cyl('Ось колеса', (-SG, ys, RW), (-SG, side * 1.84, RW), 0.035, STL, seg=12, parent=gm)
    wheel('Колесо основной опоры 880×230', (-SG, yw, RW), RW, 0.23, TYRE, HUB, parent=gm)
    cyl('Тормоз колеса', (-SG, side * 2.06, RW), (-SG, side * 2.1, RW), 0.2, STL, seg=20, parent=gm)
    cyl('Шлиц-шарнир', (-8.84, ys, 1.06), (-8.74, ys, 0.92), 0.014, STL, seg=6, parent=gm); cyl('Шлиц-шарнир', (-8.74, ys, 0.92), (-8.84, ys, 0.74), 0.014, STL, seg=6, parent=gm)
    br = np.array(G.pt(1.3, gxc(G, 1.3, 8.95), -1, 0.03))
    mid = np.array([-8.92, side * 1.62, 1.45])
    cyl('Боковой подкос (складывающийся)', (-8.9, ys, 1.15), tuple(mid), 0.03, GEAR, seg=10, parent=gm)
    cyl('Боковой подкос (складывающийся)', tuple(mid), (br[0], br[1], br[2]), 0.03, GEAR, seg=10, parent=gm)
    cyl('Замок подкоса', tuple(mid + np.array([0, 0, -0.04])), tuple(mid + np.array([0, 0, 0.04])), 0.045, STL, seg=10, parent=gm)
    cyl('Цилиндр уборки', (-9.05, ys, 1.45), (-9.1, side * 1.35, top[2] - 0.02), 0.035, STL, seg=12, parent=gm)
    cyl('Шток цилиндра уборки', (-9.07, side * 1.85, 1.55), (-9.05, ys, 1.45), 0.018, CHROME, seg=8, parent=gm)
    gdo = group('Створка основной опоры', (0, side * 0.25, 0), gm)
    yd = side * 2.29
    plate('Створка стойки', [(-8.55, yd, top[2] - 0.05), (-9.35, yd, top[2] - 0.05), (-9.42, yd, 0.85), (-9.2, yd, 0.62), (-8.62, yd, 0.66), (-8.5, yd, 0.9)], 0.014, SKIN[1], normal=(0, 1, 0), parent=gdo)
    boxes('Тяги створки', [((-8.9, side * 2.22, 1.2), (0.04, 0.14, 0.04)), ((-8.9, side * 2.22, 0.85), (0.04, 0.14, 0.04))], STL, parent=gdo)
    # ниша колеса в корне крыла и створки ниши
    wing_box(G, 'Ниша основной опоры', 0.85, 2.0, gxc(G, 1.4, 8.45), gxc(G, 1.4, 9.5), 0.012, CAB, gm, nx=6, nu=3)
    plate('Створка ниши', [(-8.45, side * 0.86, 1.62), (-9.5, side * 0.86, 1.62), (-9.5, side * 0.9, 1.05), (-8.45, side * 0.9, 1.05)], 0.012, SKIN[1], normal=(0, 1, 0), parent=gm)
HS.append(('Шасси', (-SG, 2.15, 1.1), 'Трёхопорное шасси. Основные опоры с рычажной подвеской колёс навешены на неподвижную часть крыла и убираются в её корень, передняя опора уходит вперёд в нишу под кабиной. Видны амортизаторы, подкосы, цилиндры уборки и створки.'))

# ---------------------------------------------------------------- пушки НР-30
g_gun = group('14 • Пушки НР-30', (0.8, 0, -0.5))
for side in (1, -1):
    G = GS[side]
    gg_ = group('Пушка НР-30 ' + ('левая' if side > 0 else 'правая'), (0, side * 0.5, 0), g_gun)
    yg = side * 1.02; zg = ZW - 0.02
    le = 5.3 + (1.02 - 0.82) / (YP - 0.82) * (9.15 - 5.3)
    cyl('Ствол НР-30', (-(le - 0.12), yg, zg), (-(le + 1.35), yg, zg), 0.032, GUN, seg=14, parent=gg_)
    revolve('Дульный тормоз', [(le - 0.22, 0.04), (le - 0.2, 0.048), (le - 0.08, 0.048), (le - 0.06, 0.04)], (yg, zg), GUN, seg=14, parent=gg_, cap0=True)
    cyl('Кожух ствола', (-(le + 0.1), yg, zg), (-(le + 0.75), yg, zg), 0.05, GUN, seg=14, parent=gg_)
    box('Ствольная коробка', (-(le + 1.75), yg, zg), (0.85, 0.16, 0.16), GUN, parent=gg_)
    box('Газовая камера и затворная рама', (-(le + 1.4), yg, zg + 0.09), (0.4, 0.08, 0.06), GUN, parent=gg_)
    boxes('Лафет', [((-(le + 1.45), yg, zg - 0.11), (0.08, 0.26, 0.04)), ((-(le + 2.1), yg, zg - 0.11), (0.08, 0.26, 0.04))], STL, parent=gg_)
    ya = side * 1.42
    box('Патронный ящик (80 снарядов)', (-(le + 1.75), ya, zg), (0.75, 0.3, 0.22), AMMO, parent=gg_)
    tube('Рукав подачи ленты', bez((-(le + 1.55), side * 1.28, zg + 0.08), (-(le + 1.45), side * 1.18, zg + 0.16), (-(le + 1.6), yg + side * 0.06, zg + 0.1), 10), 0.04, AMMO, seg=10, parent=gg_)
    tube('Рукав отвода звеньев', [(-(le + 1.85), yg, zg - 0.08), (-(le + 1.9), yg, zg - 0.18), (-(le + 1.92), yg, zg - 0.26)], 0.035, AMMO, seg=10, parent=gg_)
    cyls('Снаряды 30 мм', [((-(le + 1.45) - k * 0.05, side * 1.3, zg + 0.13), (-(le + 1.45) - k * 0.05, side * 1.3, zg + 0.24), 0.016) for k in range(6)], BRASS, seg=8, parent=gg_)
HS.append(('Пушки НР-30', (-6.0, 1.02, ZW), 'Две 30-мм пушки НР-30 стоят в корнях неподвижной части крыла, по 80 снарядов на ствол. Ленты подаются из патронных ящиков рядом с пушками, звенья отводятся вниз.'))

# ---------------------------------------------------------------- подвески: пилоны, бомбы, блоки НАР
g_arm = group('11 • Пилоны и подвески', (0, 0, -1.6))
def pylon(name, s0, s1, y0, ztop, h, par):
    plate(name, [(-s0, y0, ztop), (-s1, y0, ztop), (-(s1 - 0.12), y0, ztop - h), (-(s0 + 0.15), y0, ztop - h)], 0.06, SKIN[1], normal=(0, 1, 0), parent=par)
    box('Балочный держатель', (-(s0 + s1) / 2, y0, ztop - h - 0.03), (s1 - s0 - 0.4, 0.08, 0.06), STL, parent=par)
    for ds in (-0.3, 0.3):
        for sg in (1, -1):
            cyl('Упор', (-(s0 + s1) / 2 - ds, y0, ztop - h - 0.02), (-(s0 + s1) / 2 - ds, y0 + sg * 0.13, ztop - h - 0.12), 0.012, STL, seg=6, parent=par)
def fab(name, s0, L, R, y0, zr, par):
    revolve(name, [(s0, 0.0), (s0 + 0.12 * L, 0.7 * R), (s0 + 0.28 * L, R), (s0 + 0.65 * L, R), (s0 + 0.88 * L, 0.55 * R), (s0 + L, 0.45 * R)], (y0, zr), BOMB, seg=24, parent=par, cap1=True)
    for s in (s0 + 0.3 * L, s0 + 0.6 * L): revolve('Ушко подвески', [(s - 0.02, R + 0.01), (s + 0.02, R + 0.01)], (y0, zr), STL, seg=24, parent=par)
    revolve('Красная полоса', [(s0 + 0.2 * L, 0.94 * R + 0.001), (s0 + 0.24 * L, R + 0.001)], (y0, zr), RED, seg=24, parent=par)
    for k in range(4):
        a = PI / 4 + k * PI / 2; cs, sn = math.cos(a), math.sin(a)
        plate('Стабилизатор бомбы', [(-(s0 + 0.85 * L), y0 + 0.5 * R * cs, zr + 0.5 * R * sn), (-(s0 + 1.05 * L), y0 + 0.45 * R * cs, zr + 0.45 * R * sn),
                                     (-(s0 + 1.05 * L), y0 + 1.25 * R * cs, zr + 1.25 * R * sn), (-(s0 + 0.9 * L), y0 + 1.25 * R * cs, zr + 1.25 * R * sn)], 0.01, BOMB, normal=(0, -sn, cs), parent=par)
    revolve('Кольцевой стабилизатор', [(s0 + 0.97 * L, 1.22 * R), (s0 + 1.05 * L, 1.22 * R)], (y0, zr), BOMB, seg=24, parent=par)
def ub32(name, s0, L, y0, zr, par):
    R = 0.2
    revolve(name, [(s0, 0.15), (s0 + 0.05, 0.19), (s0 + 0.15, R), (s0 + L - 0.3, R), (s0 + L - 0.05, 0.12), (s0 + L, 0.06)], (y0, zr), POD, seg=32, parent=par, cap1=True)
    holes = []
    for rr, n in ((0.04, 6), (0.09, 12), (0.145, 14)):
        for k in range(n):
            a = 2 * PI * k / n; holes.append(((-(s0 - 0.005), y0 + rr * math.cos(a), zr + rr * math.sin(a)), (-(s0 + 0.08), y0 + rr * math.cos(a), zr + rr * math.sin(a)), 0.024))
    cyls('Трубы блока (57 мм)', holes, DARK, seg=8, parent=par)
    cyl('Торец блока', (-(s0 + 0.04), y0, zr), (-(s0 + 0.05), y0, zr), 0.165, POD, seg=32, parent=par)
zb_f = B.sec(7.0)[2] - B.sec(7.0)[1] / 2 + 0.03
for sg in (1, -1):
    gp_ = group('Подфюзеляжный пилон с ФАБ-250', (0.2, sg * 0.3, 0), g_arm)
    y0 = sg * 0.42; pylon('Подфюзеляжный пилон', 6.2, 7.9, y0, zb_f, 0.16, gp_)
    fab('Фугасная авиабомба ФАБ-250', 6.0, 1.95, 0.165, y0, zb_f - 0.16 - 0.06 - 0.165, gp_)
for side in (1, -1):
    G = GS[side]
    for y, s0, s1, kind in ((1.5, 7.0, 8.6, 'ub'), (2.6, 9.2, 10.4, 'fab')):
        gp_ = group('Пилон под неподвижной частью крыла' + (' с блоком УБ-32' if kind == 'ub' else ' с ФАБ-250'), (0.2, side * 0.6, 0), g_arm)
        zt = G.pt(y, gxc(G, y, (s0 + s1) / 2), -1)[2] + 0.02
        pylon('Пилон', s0, s1, side * y, zt, 0.2, gp_)
        zr = zt - 0.2 - 0.06 - (0.2 if kind == 'ub' else 0.165)
        if kind == 'ub': ub32('Блок НАР УБ-32', s0 - 0.35, 2.2, side * y, zr, gp_)
        else: fab('Фугасная авиабомба ФАБ-250', s0 - 0.25, 1.95, 0.165, side * y, zr, gp_)
HS.append(('Подвески', (-7.8, 1.5, 1.2), 'Бомбы, блоки неуправляемых ракет и подвесные баки висят на пилонах под фюзеляжем и под неподвижной частью крыла. Здесь — ФАБ-250 и блоки УБ-32 с 57-мм ракетами С-5.'))

# ---------------------------------------------------------------- обшивка
g_skin = group('12 • Обшивка', (0, 0, 0)); g_cut = group('13 • Обшивка разреза', (0, 0, 0))
BANDS = [(0.5, 0.95), (0.95, 1.4), (1.4, 1.9), (1.9, COCK[0]), (COCK[0], 2.9), (2.9, 3.95), (3.95, COCK[1]), (COCK[1], 5.3), (5.3, 6.2), (6.2, 7.1),
         (7.1, 8.0), (8.0, 8.9), (8.9, 9.8), (9.8, 10.6), (10.6, 11.5), (11.5, SPLIT), (SPLIT, 13.3), (13.3, 14.2), (14.2, 14.9), (14.9, 15.6)]
def cut_rule(s0, s1, nm): return nm.endswith('левая') and s0 >= 1.39 and s1 <= 15.61
HATCH = []
for sg in (1, -1):
    for s0, s1 in ((5.55, 5.95), (6.45, 6.85), (7.4, 7.8), (8.3, 8.7), (9.25, 9.65), (10.15, 10.55), (11.0, 11.4), (11.9, 12.3), (13.55, 13.95)):
        sm = (s0 + s1) / 2; a, b = sorted((th_at(B, sm, 2.62, sg), th_at(B, sm, 2.78, sg)))
        HATCH.append(('Лючок обслуживания', s0, s1, a, b))
    for s0, s1, z0, z1 in ((1.0, 1.7, 2.2, 2.45), (1.0, 1.7, 1.55, 1.75)):
        sm = (s0 + s1) / 2; a, b = sorted((th_at(B, sm, z0, sg), th_at(B, sm, z1, sg)))
        HATCH.append(('Люк отсека оборудования', s0, s1, a, b))
    for s0, s1 in ((10.7, 11.6), (11.7, 12.35)):
        HATCH.append(('Люк обслуживания двигателя', s0, s1, *(sorted((1.5 * PI + sg * 0.12, 1.5 * PI + sg * 0.7)))))
FP = []; k = 0
for (s0, s1) in BANDS:
    for nm, t0, t1 in QUAD:
        pieces = [(t0, t1)]
        if COCK[0] <= s0 + 1e-6 and s1 <= COCK[1] + 1e-6 and nm.startswith('верх'):
            pieces = [(t0, CAB_TH[0])] if t0 == 0 else [(CAB_TH[1], t1)]
        if NBAY[0] <= s0 + 1e-6 and s1 <= NBAY[1] + 1e-6 and nm.startswith('низ'):
            pieces = [(t0, NB_TH[0])] if t0 == PI else [(NB_TH[1], t1)]
        for a0, a1 in pieces:
            k += 1
            p = np.array(B.pt((s0 + s1) / 2, (a0 + a1) / 2)); w, h, zc = B.sec((s0 + s1) / 2)
            v = p - np.array([-(s0 + s1) / 2, 0, zc]); v[0] = 0; v = v / max(np.linalg.norm(v), 1e-6) * 0.45
            if s0 >= SPLIT - 1e-6: v = v + np.array([-1.2, 0, 0])
            name = f'Панель фюзеляжа {k}: {nm} сторона, s {s0:.2f}–{s1:.2f} м'
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and cut_rule(s0, s1, nm): continue
                o = B.patch(name, s0, s1, a0, a1, SKIN[k % 3], parent=root, explode=v, gap=0.006, nt=max(6, int((a1 - a0) * 17) + 2), ns=max(4, int((s1 - s0) / 0.09) + 2))
                FP.append((o, s0, s1, a0, a1, nm, cut))
                for hn, h0, h1, ha, hb in HATCH:
                    for off in (0, -2 * PI, 2 * PI):
                        x0, x1 = max(s0 + 0.01, h0), min(s1 - 0.01, h1); y0, y1 = max(a0 + 0.01, ha + off), min(a1 - 0.01, hb + off)
                        if x1 - x0 > 0.04 and y1 - y0 > 0.03:
                            B.patch(hn, x0, x1, y0, y1, DOOR, inset=-0.0035, ns=4, nt=max(4, int((y1 - y0) * 18) + 2), parent=o)
# гаргрот (обшивка)
for s0, s1 in ((4.45, 6.2), (6.2, 8.0), (8.0, 9.8), (9.8, 11.5), (11.5, 12.5)):
    for nm, t0, t1 in (('левая', 0.0, PI / 2), ('правая', PI / 2, PI)):
        for root, cut in ((g_skin, False), (g_cut, True)):
            if cut and nm == 'левая': continue
            Bg.patch(f'Панель гаргрота: {nm} сторона, s {s0:.2f}–{s1:.2f} м', s0, s1, t0, t1, SKIN[2], parent=root, explode=(0, 0.2 if nm == 'левая' else -0.2, 0.55),
                     gap=0.005, ns=max(4, int((s1 - s0) / 0.12) + 2), nt=12)
# бортовой номер «27» на носу: красные цифры с белой окантовкой
def stroke(P, w, closed=False):
    P = np.array(P, float); n = len(P); L = []; R = []
    for i in range(n):
        if closed: a, b = P[i - 1], P[(i + 1) % n]
        else: a, b = P[max(i - 1, 0)], P[min(i + 1, n - 1)]
        d = b - a; d /= np.linalg.norm(d); nrm = np.array([-d[1], d[0]])
        if closed or 0 < i < n - 1:
            d1 = P[i] - P[i - 1]; d2 = P[(i + 1) % n] - P[i]; d1 /= np.linalg.norm(d1); d2 /= np.linalg.norm(d2)
            n1 = np.array([-d1[1], d1[0]]); m = n1 + np.array([-d2[1], d2[0]]); m /= np.linalg.norm(m); nrm = m / max(np.dot(m, n1), 0.5)
        L.append(P[i] + nrm * w / 2); R.append(P[i] - nrm * w / 2)
    return [(R[i], R[(i + 1) % n], L[(i + 1) % n], L[i]) for i in range(n if closed else n - 1)]
def glyph(ch, x0, H):
    W_ = 0.58 * H
    if ch == '2':
        arc = [(x0 + W_ / 2 - (W_ / 2) * math.cos(a), 0.72 * H + 0.26 * H * math.sin(a)) for a in np.linspace(0.15, PI, 10)][::-1]
        arc = [(x0 + W_ / 2 + (W_ / 2) * math.cos(a), 0.72 * H + 0.26 * H * math.sin(a)) for a in np.linspace(PI - 0.2, -0.5, 12)]
        return [(arc + [(x0, 0.0), (x0 + W_, 0.0)], False)]
    if ch == '7':
        return [([(x0, H), (x0 + W_, H), (x0 + 0.3 * W_, 0.0)], False)]
    if ch == '1':
        return [([(x0 + 0.15 * W_, 0.72 * H), (x0 + 0.62 * W_, H), (x0 + 0.62 * W_, 0.0)], False)]
def number(txt, side, s0, zc, H, sw, parent):
    x = 0.0; gl = []
    for ch in txt: gl.append(glyph(ch, x, H)); x += 0.58 * H + 0.3 * H
    tw = x - 0.3 * H
    for w, mt, lift in ((sw + 0.045, WHT, 0.005), (sw, RED, 0.009)):
        V = []; Fc = []
        for g_ in gl:
            for P, cl in g_:
                for q in stroke([(px, py - H / 2) for px, py in P], w, cl):
                    base = len(V)
                    for qx, qy in q:
                        sx = s0 + qx if side > 0 else s0 + tw - qx
                        V.append(B.pt(sx, th_at(B, sx, zc + qy, side), -lift))
                    Fc.append((base, base + 1, base + 2, base + 3) if side > 0 else (base + 3, base + 2, base + 1, base))
        mesh('Бортовой номер' if mt is RED else 'Окантовка бортового номера', V, Fc, mt, parent=parent, smooth=False)
for o, s0, s1, a0, a1, nm, cut in FP:
    if abs(s0 - 1.4) < 0.01 and nm.startswith('верх'):
        number('27', 1 if nm.endswith('левая') else -1, 1.44, 2.0, 0.30, 0.05, o)
# крыло
for side in (1, -1):
    G = GS[side]; W = WS[side]; nmS = 'левая' if side > 0 else 'правая'
    for p, face, cut in skin_surface(G, f'Обшивка неподвижной части крыла: {nmS}', [(0.82, 1.8), (1.8, YP)], GXF, SKIN, g_skin, g_cut, cut_faces=((1,) if side > 0 else ()), ex_out=0.6, nx=28):
        if face < 0 and 'панель 1' in p.name:
            G.patch('Лючок доступа к пушке', 0.95, 1.45, 0.06, 0.24, face, DOOR, nu=3, nx=6, inset=-0.003, parent=p)
            G.patch('Лючок патронного ящика', 1.28, 1.58, 0.3, 0.42, face, DOOR, nu=3, nx=6, inset=-0.003, parent=p)
        if face > 0 and 'панель 2' in p.name:
            surf_plate(G, 'Аэродинамический гребень', YP - 0.12, YP - 0.08, 0.0, 0.78, 1, -0.13, SKIN[0], parent=p, nu=2, nx=14)
    parts = skin_surface(W, f'Обшивка поворотной консоли: {nmS}', [(YP + 0.02, 4.7), (4.7, 6.5)], XA, SKIN, g_skin, g_cut,
                         cut_faces=((1,) if side > 0 else ()), tip=6.84, ex_out=1.4, nx=26)
    for p, face, cut in parts:
        if 'панель 1' in p.name:
            red_star('Звезда', np.array(W.pt(4.0, 0.42, face)), W.normal(4.0, 0.42, face), (1, 0, 0), 0.42, p)
for side in (1, -1):
    skin_surface(TS[side], f'Обшивка стабилизатора: {"левая" if side > 0 else "правая"} половина', [(0.85, 2.45)], 0.75, SKIN, g_skin, g_cut,
                 cut_faces=((1,) if side > 0 else ()), tip=2.53, nx=18)
for p, face, cut in skin_surface(F, 'Обшивка киля', [(2.7, 5.0)], 0.74, SKIN, g_skin, g_cut, cut_faces=(1,), nx=24):
    red_star('Звезда', np.array(F.pt(3.75, 0.42, face)), np.array((0, face, 0)), (0, 0, 1), 0.42, p)
cyl('Приёмник воздушного давления ПВД-7', (0.0, 0, 2.3), (-0.7, 0, 2.3), 0.03, STL, seg=10, parent=g_skin)
cyl('Штанга ПВД', (-0.6, 0, 2.3), (-0.75, 0, 2.27), 0.045, STL, seg=10, parent=g_skin)
HS.append(('Обшивка', B.pt(12.8, math.radians(25)), 'Дюралевая обшивка на заклёпках с лючками обслуживания. В режиме «Разрез» снят левый борт и верх левой половины крыла, в режиме «Каркас» — вся обшивка.'))

tri_report()
KEEP = ('Воздухозаборник и конус', 'Кабина и кресло К-36', 'Двигатель АЛ-21Ф-3', 'Крыло изменяемой стреловидности', 'Узел поворота консоли', 'Шасси', 'Пушки НР-30', 'Подвески')
HS = [h for h in HS if h[0] in KEEP]
finish(OUT, 'su-17', HS, set(), 'su-17')
