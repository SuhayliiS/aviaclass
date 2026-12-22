# А-27М («Аэропракт»): лёгкий двухместный подкосный высокоплан. Композитная кабина-гондола переходит в хвостовую балку,
# четырёхцилиндровый оппозитный мотор семейства Rotax 912 с тянущим трёхлопастным винтом, трёхопорное неубираемое шасси.
# Конструктивная модель со съёмной обшивкой. Обводы сняты с чертежа трёх видов /tmp/src/a27m.png (99,7 px/м),
# габариты по сайту: длина 6,60 м, размах 10,12 м, высота 2,45 м, площадь крыла 13,66 м². Расстановка набора учебная.
# Запуск: python3 a27ms.py -- <папка вывода>
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix
from jetlib import reset, mat, spline
from structlib import *

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/a27ms'
os.makedirs(OUT, exist_ok=True)
reset()

WHITE = [mat('Окраска: белая', (0.93, 0.93, 0.92), 0.02, 0.3), mat('Окраска: белая, панель 2', (0.905, 0.905, 0.895), 0.02, 0.33)]
BLUE = mat('Окраска: синяя полоса', (0.06, 0.20, 0.55), 0.05, 0.35)
GL = mat('Остекление', (0.50, 0.64, 0.72), 0.0, 0.05, 0.30)
FR = mat('Композитный набор (шпангоуты, стрингеры)', (0.63, 0.66, 0.60), 0.1, 0.55)
FOAM = mat('Пенопластовые нервюры', (0.86, 0.80, 0.52), 0.0, 0.85)
GLASSF = mat('Стеклопластик (пояса лонжерона)', (0.72, 0.76, 0.66), 0.1, 0.45)
CMP = mat('Композит (пол, стенки)', (0.50, 0.53, 0.48), 0.1, 0.6)
STL = mat('Сталь 30ХГСА (узлы, моторама)', (0.24, 0.26, 0.29), 0.75, 0.38)
ALU = mat('Алюминий (тяги, кронштейны)', (0.72, 0.74, 0.76), 0.85, 0.3)
ENG = mat('Картер и цилиндры', (0.66, 0.66, 0.67), 0.85, 0.35)
FIN = mat('Рёбра цилиндров', (0.58, 0.58, 0.60), 0.85, 0.4)
HEAD = mat('Головки цилиндров', (0.30, 0.30, 0.32), 0.7, 0.4)
RED_E = mat('Крышки клапанов', (0.55, 0.10, 0.08), 0.4, 0.4)
EXH = mat('Выхлопная система', (0.55, 0.42, 0.30), 0.8, 0.4)
RAD = mat('Соты радиатора', (0.12, 0.12, 0.13), 0.6, 0.55)
HOSE = mat('Шланги', (0.06, 0.06, 0.06), 0.0, 0.7)
RUB = mat('Резина (амортизаторы, пыльники)', (0.04, 0.04, 0.04), 0.0, 0.8)
CAB = mat('Интерьер кабины', (0.28, 0.30, 0.33), 0.1, 0.7)
SEAT = mat('Сиденья', (0.10, 0.14, 0.30), 0.0, 0.85)
BELT = mat('Ремни', (0.55, 0.50, 0.40), 0.0, 0.8)
BUCK = mat('Замки ремней', (0.80, 0.80, 0.82), 1.0, 0.2)
BLK = mat('Приборная доска', (0.06, 0.06, 0.07), 0.1, 0.5)
FACE = mat('Шкалы приборов', (0.02, 0.02, 0.025), 0.0, 0.4)
MARK = mat('Разметка шкал', (0.95, 0.95, 0.92), 0.0, 0.4)
SKY = mat('Авиагоризонт: небо', (0.15, 0.45, 0.80), 0.0, 0.4)
GRD = mat('Авиагоризонт: земля', (0.45, 0.28, 0.12), 0.0, 0.5)
KNOB = mat('Рукоятки', (0.75, 0.10, 0.08), 0.0, 0.5)
TANK = mat('Топливный бак', (0.82, 0.80, 0.70), 0.0, 0.6)
TYRE = mat('Шина', (0.05, 0.05, 0.05), 0.0, 0.85)
HUB = mat('Колёсный диск', (0.62, 0.63, 0.65), 0.7, 0.4)
BRK = mat('Тормозной диск', (0.45, 0.45, 0.47), 0.9, 0.35)
GEAR = mat('Рессоры и стойки', (0.30, 0.32, 0.35), 0.8, 0.35)
CHROME = mat('Шток амортизатора', (0.86, 0.87, 0.89), 1.0, 0.12)
PROP = mat('Лопасти винта', (0.12, 0.12, 0.13), 0.2, 0.45)
DARK = mat('Проёмы и вырезы', (0.05, 0.05, 0.06), 0.2, 0.8)
NAVR = mat('Аэронавигационный огонь, красный', (0.85, 0.05, 0.05), 0.0, 0.2, 0.85)
NAVG = mat('Аэронавигационный огонь, зелёный', (0.05, 0.75, 0.2), 0.0, 0.2, 0.85)
NAVW = mat('Аэронавигационный огонь, белый', (0.95, 0.95, 0.95), 0.0, 0.2, 0.85)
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

def obox(name, c, ax, ay, size, material, parent=None, explode=None):
    ax = np.array(ax, float); ax /= np.linalg.norm(ax); ay = np.array(ay, float); ay -= ax * np.dot(ax, ay); ay /= np.linalg.norm(ay)
    az = np.cross(ax, ay); c = np.array(c, float); sx, sy, sz = [v / 2 for v in size]
    V = [tuple(c + ax * x + ay * y + az * z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    return mesh(name, V, BOXF, material, parent, smooth=False, explode=explode)

def cyls(name, items, material, seg=8, parent=None, explode=None, smooth=False):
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
    return mesh(name, V, F, material, parent, smooth=smooth, explode=explode)

def tube(name, pts, r, material, seg=10, parent=None, closed=False, explode=None, n=None):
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

def shell(name, profile, axf, material, a0, a1, seg=32, parent=None, explode=None, n=None, smooth=True):
    P = spline(profile, n or max(len(profile) * 6, 12)) if len(profile) > 2 else np.array(profile, float)
    As = np.linspace(a0, a1, seg); V = []
    for s, r in P:
        y, z = axf(s) if callable(axf) else axf
        for a in As: V.append((-s, y + r * math.cos(a), z + r * math.sin(a)))
    return mesh(name, V, grid_faces(len(P), seg), material, parent, explode=explode, smooth=smooth)

def extrude(name, poly, s0, s1, material, parent=None, explode=None, smooth=False):
    m = len(poly); V = [(-s, y, z) for s in (s0, s1) for y, z in poly]
    F = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(j, m + j, m + (j + 1) % m, (j + 1) % m) for j in range(m)]
    return mesh(name, V, F, material, parent, smooth=smooth, explode=explode)

def rrect(w, h, r, n=4, cy=0.0, cz=0.0):
    """Скруглённый прямоугольник в плоскости YZ."""
    P = []
    for (sy, sz, a0) in ((1, 1, 0), (-1, 1, PI / 2), (-1, -1, PI), (1, -1, 1.5 * PI)):
        oy, oz = cy + sy * (w / 2 - r), cz + sz * (h / 2 - r)
        for a in np.linspace(a0, a0 + PI / 2, n): P.append((oy + r * math.cos(a), oz + r * math.sin(a)))
    return P

def disc(name, c, nrm, r0, r1, depth, material, seg=32, parent=None, explode=None):
    """Кольцо (r0>0) или диск (r0=0) толщиной depth вдоль нормали nrm."""
    c = np.array(c, float); n = np.array(nrm, float); n /= np.linalg.norm(n)
    a = np.array([0, 0, 1.0]) if abs(n[2]) < 0.9 else np.array([1.0, 0, 0]); u = np.cross(n, a); u /= np.linalg.norm(u); v = np.cross(n, u)
    V = []; F = []
    rings = [(r1, 0), (r1, depth)] + ([(r0, depth), (r0, 0)] if r0 > 0 else [])
    for rr, dd in rings:
        for j in range(seg):
            t = 2 * PI * j / seg; V.append(tuple(c + n * dd + rr * (math.cos(t) * u + math.sin(t) * v)))
    k = len(rings)
    for i in range(k if r0 > 0 else k - 1):
        i2 = (i + 1) % k
        for j in range(seg):
            j2 = (j + 1) % seg; F.append((i * seg + j, i * seg + j2, i2 * seg + j2, i2 * seg + j))
    if r0 <= 0:
        F.append(tuple(range(seg))[::-1]); F.append(tuple(seg + j for j in range(seg)))
    return mesh(name, V, F, material, parent, smooth=False, explode=explode)

def loft_blade(name, c0, u, v, ax, prof, material, parent=None, explode=None):
    xs = cos_space(0, 1, 11); loop = [(x, 1) for x in xs[::-1]] + [(x, -1) for x in xs[1:-1]]
    m = len(loop); V = []
    for r, ch, t, tw in prof:
        ca, sa = math.cos(tw), math.sin(tw)
        for x, f in loop:
            px = (x - 0.35) * ch; pz = f * half_t(x, t) * ch
            V.append(tuple(c0 + u * r + v * (px * ca) + ax * (px * sa) + ax * (pz * ca) - v * (pz * sa)))
    n = len(prof); F = grid_faces(n, m, closed_m=True)
    F.append(tuple(range(m))[::-1]); F.append(tuple(range((n - 1) * m, n * m)))
    return mesh(name, V, F, material, parent, explode=explode)

def bez(p0, p1, p2, n=10):
    p0, p1, p2 = map(np.array, (p0, p1, p2))
    return [tuple((1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2) for t in np.linspace(0, 1, n)]

def helix(name, c, axis, r, r_wire, h, turns, material, parent=None):
    c = np.array(c, float); ax = np.array(axis, float); ax /= np.linalg.norm(ax)
    a = np.array([1.0, 0, 0]) if abs(ax[0]) < 0.9 else np.array([0, 1.0, 0]); u = np.cross(ax, a); u /= np.linalg.norm(u); v = np.cross(ax, u)
    n = int(turns * 16) + 1
    pts = [c + ax * h * t / (n - 1) + r * (math.cos(2 * PI * turns * t / (n - 1)) * u + math.sin(2 * PI * turns * t / (n - 1)) * v) for t in range(n)]
    return tube(name, pts, r_wire, material, seg=6, parent=parent)

def strut(name, p0, p1, a, b, material, parent=None, seg=16, explode=None):
    """Подкос обтекаемого (эллиптического) сечения: большая ось a — по полёту (X)."""
    p0 = np.array(p0, float); p1 = np.array(p1, float); d = p1 - p0; d /= np.linalg.norm(d)
    ex = np.array([1.0, 0, 0]); ex -= d * np.dot(ex, d); ex /= np.linalg.norm(ex); ey = np.cross(d, ex)
    V = []
    for p in (p0, p1):
        for j in range(seg):
            t = 2 * PI * j / seg
            # каплевидное сечение: передняя кромка круглее, задняя острее
            x = a * math.cos(t) * (1.0 if math.cos(t) > 0 else 1.0); y = b * math.sin(t) * (1.0 if math.cos(t) > 0 else (1 + math.cos(t)) ** 0.8)
            V.append(tuple(p + ex * x + ey * y))
    F = [(j, (j + 1) % seg, seg + (j + 1) % seg, seg + j) for j in range(seg)]
    F.append(tuple(range(seg))[::-1]); F.append(tuple(range(seg, 2 * seg)))
    return mesh(name, V, F, material, parent, smooth=True, explode=explode)

def rot_about(o, p, axis, ang):
    """Повернуть объект o вокруг оси через точку p (в координатах родителя)."""
    o.matrix_basis = Matrix.Translation(tuple(p)) @ Matrix.Rotation(ang, 4, tuple(axis)) @ Matrix.Translation(tuple(-np.array(p)))

def tri_report():
    rep = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        r = o
        while r.parent is not None: r = r.parent
        rep[r.name] = rep.get(r.name, 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
    for k in sorted(rep): print(f'  {k:45s} {rep[k]:7d}')

# ---------------------------------------------------------------- гондола и хвостовая балка (s, ширина, высота, z центра)
B = Body([(0.33, 0.46, 0.46, 1.00), (0.6, 0.74, 0.74, 1.00), (1.0, 0.96, 0.98, 1.07), (1.3, 1.06, 1.16, 1.13),
          (1.6, 1.12, 1.28, 1.17), (2.3, 1.14, 1.30, 1.17), (2.75, 1.08, 1.18, 1.23), (3.05, 0.92, 0.99, 1.31),
          (3.4, 0.62, 0.64, 1.43), (3.8, 0.36, 0.34, 1.50), (4.2, 0.28, 0.25, 1.51), (5.6, 0.27, 0.23, 1.51),
          (6.45, 0.20, 0.18, 1.51), (6.6, 0.08, 0.08, 1.51)], p=2.4)
FW = 1.0                      # противопожарная перегородка
BOOM = 3.8
WS0, WS1 = 1.05, 1.50; WTH = (math.radians(25), math.radians(155))           # ветровое остекление
DS0, DS1 = 1.50, 2.60; DTH_L = (math.radians(-16), math.radians(72))          # левая дверь
DTH_R = (PI - DTH_L[1], PI - DTH_L[0])                                         # правая дверь
ZF = 0.62                                                                      # пол кабины
LE_W = 1.32; CW = 1.34; ZW = 1.93; SEMI = 5.06
S_SPAR = LE_W + 0.30 * CW; S_REAR = LE_W + 0.70 * CW

def nth(th):
    while th < -PI / 2: th += 2 * PI
    while th >= 1.5 * PI: th -= 2 * PI
    return th
def open_at(s, th):
    th = nth(th)
    if WS0 <= s <= WS1 and WTH[0] < th < WTH[1]: return True
    if DS0 <= s <= DS1 and (DTH_L[0] < th < DTH_L[1] or DTH_R[0] < th < DTH_R[1]): return True
    return False
def th_at(s, z, side=1):
    w, h, zc = B.sec(s); b = h / 2; r = max(min((z - zc) / b, 0.999), -0.999)
    th = math.copysign(abs(r) ** (B.p / 2), r); th = math.asin(th)
    return th if side > 0 else PI - th

g_fus = group('01 • Гондола кабины', (0.3, 0, 0.4))
g_tail = group('02 • Хвостовая балка', (-1.4, 0, 0.3))
f1 = group('Шпангоуты гондолы', (0, 0, 0.25), g_fus); f2 = group('Стрингеры, пол и кили', (0, 0, -0.25), g_fus)
f5 = group('Узлы крыла, подкосов и шасси', (0, 0, 0.1), g_fus)
f3 = group('Шпангоуты балки', (0, 0, 0.2), g_tail); f4 = group('Стрингеры балки', (0, 0, -0.2), g_tail)
B.ring('Противопожарная перегородка (сталь)', FW, 0.05, 0.02, STL, seg=48, parent=f1, solid_inner=True)
STRONG = {1.50: 'передняя стойка дверного проёма', S_SPAR: 'узел лонжерона крыла', 2.05: 'узел подкоса', S_REAR: 'узел задней стенки крыла',
          2.36: 'узел рессор шасси', 2.60: 'задняя стойка дверного проёма'}
FRAMES = [1.25, 1.50, S_SPAR, 2.05, S_REAR, 2.36, 2.60, 2.90, 3.20, 3.50, BOOM]
for i, s in enumerate(FRAMES):
    nm = f'Шпангоут {i+1}' + (f' (усиленный, {STRONG[s]})' if s in STRONG else '')
    dep, th_ = (0.06, 0.03) if s in STRONG else (0.04, 0.02)
    if WS0 < s < WS1:
        B.ring(nm, s, dep, th_, FR, th0=WTH[1], th1=WTH[0] + 2 * PI, seg=48, parent=f1)
    elif DS0 < s < DS1:
        B.ring(nm + ', нижняя часть', s, dep, th_, FR, th0=DTH_R[1], th1=DTH_L[0] + 2 * PI, seg=36, parent=f1)
        B.ring(nm + ', верхняя часть', s, dep, th_, FR, th0=DTH_L[1], th1=DTH_R[0], seg=10, parent=f1)
    else:
        B.ring(nm, s, dep, th_, FR, seg=56, parent=f1)
for s in np.arange(4.1, 6.5, 0.3):
    B.ring('Шпангоут балки', float(s), 0.022, 0.014, FR, seg=28, parent=f3)
for s, t in ((5.62, 'передний узел оперения'), (6.18, 'задний узел оперения')):
    B.ring(f'Шпангоут балки (усиленный, {t})', s, 0.035, 0.025, FR, seg=28, parent=f3)
# стрингеры гондолы: обходят ветровое остекление и дверные проёмы
for k in range(16):
    th = -PI / 2 + PI / 16 + 2 * PI * k / 16
    ss = np.arange(FW, BOOM + 0.001, 0.02); run = []
    for s in list(ss) + [None]:
        if s is not None and not open_at(s, th): run.append(s); continue
        if len(run) > 3: B.stringer('Стрингер гондолы', th, run[0], run[-1], FR, h=0.022, b=0.02, parent=f2)
        run = []
for k in range(8):
    B.stringer('Стрингер балки', 2 * PI * k / 8 + PI / 8, BOOM, 6.5, FR, h=0.016, b=0.014, parent=f4)
# обрамление проёмов
for side, (a0, a1) in ((1, DTH_L), (-1, DTH_R)):
    for th in (a0, a1):
        B.stringer('Обрамление дверного проёма (продольная балка)', th, DS0 - 0.02, DS1 + 0.02, FR, h=0.045, b=0.04, parent=f2)
for th in WTH:
    B.stringer('Обрамление ветрового остекления', th, FW, WS1, FR, h=0.035, b=0.035, parent=f2)
# пол и продольные кили
def half_y(s, z, inset=0.0):
    return B.pt(s, th_at(s, z, 1), inset)[1]
FL = [(s, half_y(s, ZF, 0.025)) for s in np.linspace(1.1, 2.75, 12)]
plate('Пол кабины (трёхслойная панель)', [(-s, y, ZF) for s, y in FL] + [(-s, -y, ZF) for s, y in FL[::-1]], 0.02, CMP, parent=f2)
for yk in (-0.20, -0.07, 0.07, 0.20):
    box('Продольный киль пола', (-2.0, yk, ZF - 0.04), (1.3, 0.025, 0.06), FR, parent=f2)
for s in (1.3, 1.7, 2.1, 2.5):
    box('Поперечная балка пола', (-s, 0, ZF - 0.04), (0.03, 2 * half_y(s, ZF - 0.04, 0.02), 0.06), FR, parent=f2)
box('Багажная полка', (-2.78, 0, ZF + 0.32), (0.32, 2 * half_y(2.78, ZF + 0.32, 0.03), 0.02), CMP, parent=f2)
# узлы крепления крыла на верху кабины и усиленная балка под крылом
ZTOP = B.sec(2.0)[2] + B.sec(2.0)[1] / 2
for s, nm in ((S_SPAR, 'лонжерона'), (S_REAR, 'задней стенки')):
    box(f'Силовая балка под узлами {nm}', (-s, 0, ZTOP - 0.05), (0.06, 0.62, 0.07), FR, parent=f5)
    for sg in (1, -1):
        y = sg * 0.10
        boxes(f'Шарнирный узел {nm} (сталь 30ХГСА)', [((-s, y, ZTOP + 0.005), (0.08, 0.02, 0.07)), ((-s, y + sg * 0.03, ZTOP + 0.005), (0.08, 0.02, 0.07))], STL, parent=f5)
        cyl('Болт шарнирного узла', (-s - 0.0, y - 0.03, ZTOP + 0.02), (-s, y + 0.06 * sg + 0.03 * sg - 0.03 * sg, ZTOP + 0.02), 0.008, ALU, seg=8, parent=f5)
HS.append(('Фюзеляж', B.pt(3.15, math.radians(20)), 'Композитный монокок из трёхслойных оболочек с пенопластовым заполнителем ПС4-60 и ПХВ: наружные слои работают на растяжение и сжатие, заполнитель передаёт сдвиг. Большие вырезы под остекление и двери занимают значительную часть контура кабины.'))
HS.append(('Узлы крыла', (-S_SPAR, 0.0, ZW + 0.10), 'Консоли крепятся к фюзеляжу в районе верха кабины шарнирными узлами на корне лонжерона и задней стенки. Стыковочные детали крыла сделаны из стали 30ХГСА.'))

# ---------------------------------------------------------------- кабина
g_cab = group('03 • Кабина: сиденья и управление', (0.2, 0, 1.1))
gseat = group('Сиденья и ремни', (-0.1, 0, 0.2), g_cab)
gctl = group('Ручки, педали, сектор газа', (0.15, 0, 0.1), g_cab)
gpan = group('Приборная доска', (0.35, 0, 0.15), g_cab)
SY = 0.25
for sg in (1, -1):
    y = sg * SY; nmS = 'левое' if sg > 0 else 'правое'
    # каркас сиденья из труб
    P = [(-2.0, y + 0.18, ZF + 0.12), (-2.42, y + 0.18, ZF + 0.10), (-2.62, y + 0.18, ZF + 0.78)]
    for d in (0.18, -0.18):
        tube(f'Каркас сиденья ({nmS})', [(px, y + d, pz) for px, _, pz in P], 0.011, ALU, seg=8, parent=gseat)
        cyls('Опоры сиденья', [((-2.05, y + d, ZF), (-2.05, y + d, ZF + 0.12), 0.01), ((-2.40, y + d, ZF), (-2.40, y + d, ZF + 0.10), 0.01)], ALU, parent=gseat)
    cyls('Поперечины каркаса', [((-2.0, y - 0.18, ZF + 0.12), (-2.0, y + 0.18, ZF + 0.12), 0.01), ((-2.62, y - 0.18, ZF + 0.78), (-2.62, y + 0.18, ZF + 0.78), 0.01)], ALU, parent=gseat)
    boxes(f'Подушка сиденья ({nmS})', [((-2.21, y, ZF + 0.17), (0.42, 0.36, 0.08))], SEAT, parent=gseat)
    cyl('Передний валик подушки', (-2.0, y - 0.18, ZF + 0.18), (-2.0, y + 0.18, ZF + 0.18), 0.045, SEAT, seg=14, parent=gseat)
    bd = np.array([-0.2, 0, 0.68]); bd /= np.linalg.norm(bd); bn = np.array([0.68, 0, 0.2]); bn /= np.linalg.norm(bn)
    bc = np.array([-2.51, y, ZF + 0.48])
    obox(f'Спинка сиденья ({nmS})', bc, bd, (0, 1, 0), (0.62, 0.36, 0.08), SEAT, parent=gseat)
    obox('Подголовник', bc + bd * 0.40, bd, (0, 1, 0), (0.16, 0.24, 0.08), SEAT, parent=gseat)
    # ремни: поясные и плечевые, замок посередине
    buck = np.array([-2.12, y, ZF + 0.25])
    obox('Замок ремней', buck, (1, 0, 0), (0, 1, 0), (0.05, 0.06, 0.015), BUCK, parent=gseat)
    for d in (0.17, -0.17):
        a = np.array([-2.32, y + d, ZF + 0.22]); dv = buck - a
        obox('Поясной ремень', (a + buck) / 2, dv, (0, 0, 1), (np.linalg.norm(dv), 0.008, 0.045), BELT, parent=gseat)
        top = bc + bd * 0.30 + bn * 0.05 + np.array([0, d * 0.5, 0]); dv = buck + np.array([0, d * 0.25, 0.02]) - top
        obox('Плечевой ремень', top + dv / 2 + bn * 0.02, dv, bn, (np.linalg.norm(dv), 0.045, 0.008), BELT, parent=gseat)
    # ручка управления
    cyl('Ось ручки управления', (-1.80, y - 0.04, ZF + 0.03), (-1.80, y + 0.04, ZF + 0.03), 0.015, ALU, parent=gctl)
    cyl('Пыльник ручки', (-1.80, y, ZF + 0.02), (-1.80, y, ZF + 0.10), 0.04, RUB, r2=0.015, seg=12, parent=gctl)
    tube('Ручка управления', [(-1.80, y, ZF + 0.02), (-1.79, y, ZF + 0.30), (-1.74, y, ZF + 0.52)], 0.012, BLK, seg=10, parent=gctl, n=8)
    cyls('Рукоятка ручки', [((-1.74, y, ZF + 0.50), (-1.73, y, ZF + 0.62), 0.019, 0.017)], BLK, seg=12, parent=gctl, smooth=True)
    cyl('Кнопка радиосвязи', (-1.73, y, ZF + 0.62), (-1.73, y, ZF + 0.635), 0.008, KNOB, seg=8, parent=gctl)
    # педали с тормозными гашетками
    for d in (0.085, -0.085):
        yy = y + d
        cyl('Рычаг педали', (-1.30, yy, ZF + 0.04), (-1.24, yy, ZF + 0.20), 0.009, ALU, seg=8, parent=gctl)
        obox('Площадка педали', (-1.235, yy, ZF + 0.19), (0.38, 0, 1), (0, 1, 0), (0.13, 0.07, 0.012), BLK, parent=gctl)
        cyl('Тормозная гашетка', (-1.25, yy, ZF + 0.26), (-1.26, yy, ZF + 0.22), 0.014, ALU, seg=8, parent=gctl)
        cyl('Тяга педали к тросу', (-1.28, yy, ZF + 0.10), (-1.10, yy, ZF + 0.08), 0.005, ALU, seg=6, parent=gctl)
cyl('Ось педалей', (-1.30, -0.40, ZF + 0.04), (-1.30, 0.40, ZF + 0.04), 0.012, ALU, parent=gctl)
cyl('Торсион ручек (элероны)', (-1.80, -SY, ZF + 0.03), (-1.80, SY, ZF + 0.03), 0.016, ALU, parent=gctl)
cyl('Тяга руля высоты от ручек', (-1.80, 0, ZF + 0.0), (-2.70, 0, ZF - 0.02), 0.008, ALU, seg=8, parent=gctl)
# центральный пульт: сектор газа, тормоз, триммер, закрылки
cp = [(-1.36, 0, ZF + 0.38), (-1.55, 0, ZF + 0.28), (-2.0, 0, ZF + 0.22)]
boxes('Центральный пульт', [((-1.46, 0, ZF + 0.18), (0.24, 0.13, 0.36)), ((-1.80, 0, ZF + 0.11), (0.48, 0.13, 0.22))], CAB, parent=gctl)
box('Прорезь сектора газа', (-1.50, 0, ZF + 0.362), (0.14, 0.015, 0.006), DARK, parent=gctl)
cyl('Рычаг газа', (-1.52, 0, ZF + 0.36), (-1.47, 0, ZF + 0.48), 0.008, ALU, seg=8, parent=gctl)
cyl('Рукоятка газа', (-1.47, -0.03, ZF + 0.48), (-1.47, 0.03, ZF + 0.48), 0.016, BLK, seg=12, parent=gctl)
cyl('Рукоятка подсоса', (-1.36, 0.045, ZF + 0.30), (-1.33, 0.045, ZF + 0.30), 0.010, KNOB, seg=10, parent=gctl)
cyl('Рычаг стояночного тормоза', (-1.66, 0.0, ZF + 0.22), (-1.60, 0.0, ZF + 0.34), 0.008, ALU, seg=8, parent=gctl)
box('Ручка тормоза', (-1.60, 0, ZF + 0.35), (0.03, 0.05, 0.02), KNOB, parent=gctl)
cyl('Колесо триммера', (-1.86, -0.06, ZF + 0.22), (-1.86, -0.075, ZF + 0.22), 0.05, BLK, seg=20, parent=gctl)
box('Указатель положения триммера', (-1.95, 0, ZF + 0.225), (0.08, 0.04, 0.006), MARK, parent=gctl)
cyl('Рычаг закрылков', (-2.05, 0, ZF + 0.20), (-1.98, 0, ZF + 0.36), 0.009, ALU, seg=8, parent=gctl)
box('Рукоятка закрылков', (-1.98, 0, ZF + 0.37), (0.04, 0.05, 0.025), BLK, parent=gctl)
cyl('Топливный кран', (-1.70, 0.066, ZF + 0.12), (-1.70, 0.08, ZF + 0.12), 0.02, KNOB, seg=12, parent=gctl)
# приборная доска: наклонная панель с приборами
def ps(z): return 1.33 - 0.10 * (z - 1.0)
PN = np.array([-1.0, 0, 0.10]); PN /= np.linalg.norm(PN); PV = np.array([0.10, 0, 1.0]); PV /= np.linalg.norm(PV)
pan = [(-ps(z), y, z) for y, z in [(-0.46, 1.00), (0.46, 1.00), (0.47, 1.28), (0.30, 1.34), (0.0, 1.37), (-0.30, 1.34), (-0.47, 1.28)]]
plate('Приборная доска', pan, 0.025, BLK, normal=tuple(PN), parent=gpan)
obox('Козырёк приборной доски', (-ps(1.36) + 0.07, 0, 1.385), (1, 0, -0.15), (0, 1, 0), (0.16, 0.90, 0.018), BLK, parent=gpan)
def pp(y, z, off=0.0): return np.array([-ps(z), y, z]) + PN * (0.013 + off)
def instrument(name, y, z, r, kind='needle', ang=0.6):
    c = pp(y, z)
    disc(name + ': ободок', c, PN, r * 0.86, r, 0.012, BLK, seg=28, parent=gpan)
    if kind == 'horizon':
        hv = []
        for lo, mt in ((True, GRD), (False, SKY)):
            V = [tuple(c + PN * 0.003)]
            angs = np.linspace(PI + 0.1, 2 * PI + 0.1, 16) if lo else np.linspace(0.1, PI + 0.1, 16)
            V += [tuple(c + PN * 0.003 + r * 0.86 * (math.cos(a) * np.array([0, 1, 0]) + math.sin(a) * PV)) for a in angs]
            mesh(name + (': земля' if lo else ': небо'), V, [(0, j + 1, j + 2) for j in range(15)], mt, parent=gpan, smooth=False)
        obox(name + ': силуэт самолёта', c + PN * 0.006, (0, 1, 0), PV, (r * 0.9, 0.006, 0.004), KNOB, parent=gpan)
        return
    disc(name + ': шкала', c, PN, 0, r * 0.86, 0.004, FACE, seg=28, parent=gpan)
    T = []
    for k in range(12):
        a = 2 * PI * k / 12; d = math.cos(a) * np.array([0, 1, 0]) + math.sin(a) * PV
        T.append((tuple(c + PN * 0.005 + d * r * 0.72), d))
    for p, d in T:
        obox(name + ': риска', p, d, PN, (r * 0.18, 0.004, 0.002), MARK, parent=gpan)
    d = math.cos(ang) * np.array([0, 1, 0]) + math.sin(ang) * PV
    obox(name + ': стрелка', c + PN * 0.007 + d * r * 0.3, d, PN, (r * 0.65, 0.005, 0.002), MARK, parent=gpan)
for sg in (1, -1):
    yb = sg * 0.30
    instrument('Указатель скорости', yb + sg * 0.11, 1.26, 0.042, ang=1.1)
    instrument('Авиагоризонт', yb, 1.26, 0.042, kind='horizon')
    instrument('Высотомер', yb - sg * 0.11, 1.26, 0.042, ang=2.2)
    instrument('Вариометр', yb + sg * 0.11, 1.15, 0.038, ang=PI)
    instrument('Указатель поворота и скольжения', yb, 1.15, 0.038, ang=PI / 2)
    instrument('Указатель оборотов', yb - sg * 0.11, 1.15, 0.038, ang=0.4)
for k, y in enumerate((-0.07, 0.0, 0.07)):
    instrument(['Давление масла', 'Температура охлаждающей жидкости', 'Указатель топлива'][k], y, 1.29, 0.026, ang=1.4 - k * 0.5)
obox('Радиостанция', pp(0, 1.17, 0.01), PN, (0, 1, 0), (0.03, 0.16, 0.05), BLK, parent=gpan)
obox('Табло радиостанции', pp(0, 1.17, 0.026), PN, (0, 1, 0), (0.003, 0.08, 0.02), SKY, parent=gpan)
cyls('Тумблеры', [(tuple(pp(y, 1.05)), tuple(pp(y, 1.05, 0.025)), 0.005) for y in np.linspace(-0.12, 0.12, 7)], ALU, seg=6, parent=gpan)
obox('Замок зажигания', pp(0.20, 1.06, 0.005), PN, (0, 1, 0), (0.01, 0.035, 0.035), ALU, parent=gpan)
cmp_ = np.array([-ps(1.38) + 0.09, 0, 1.43])
boxes('Магнитный компас', [(tuple(cmp_), (0.06, 0.07, 0.05))], BLK, parent=gpan)
cyl('Картушка компаса', tuple(cmp_ + [0.031, 0, 0]), tuple(cmp_ + [0.034, 0, 0]), 0.02, MARK, seg=12, parent=gpan)
# гарнитуры на спинках и обивка бортов
for sg in (1, -1):
    y = sg * SY
    hc = np.array([-2.60, y, ZF + 0.80])
    tube('Оголовье гарнитуры', [tuple(hc + [0, 0.08, -0.05]), tuple(hc + [0, 0.06, 0.03]), tuple(hc + [0, 0, 0.05]), tuple(hc + [0, -0.06, 0.03]), tuple(hc + [0, -0.08, -0.05])], 0.008, BLK, seg=8, parent=gseat, n=12)
    for d in (0.085, -0.085):
        cyl('Чашка гарнитуры', tuple(hc + [0, d, -0.07]), tuple(hc + [0, d * 1.35, -0.07]), 0.04, BLK, seg=16, parent=gseat)
    for s0_, s1_ in ((1.05, DS0), (DS1, 2.75)):
        a = th_at((s0_ + s1_) / 2, ZF + 0.02, sg); b = th_at((s0_ + s1_) / 2, 1.05, sg)
        B.patch('Обивка борта', s0_ + 0.02, s1_ - 0.02, min(a, b), max(a, b), CAB, inset=0.06, ns=6, nt=8, parent=gseat)
    a = th_at(2.0, ZF + 0.02, sg); b = th_at(2.0, 0.92, sg)
    B.patch('Обивка борта под дверью', DS0 + 0.02, DS1 - 0.02, min(a, b), max(a, b), CAB, inset=0.06, ns=14, nt=6, parent=gseat)
cyl('Огнетушитель', (-2.70, -0.05, ZF + 0.02), (-2.70, -0.05, ZF + 0.30), 0.04, KNOB, seg=16, parent=gseat)
HS.append(('Кабина', (-1.95, 0, 1.45), 'Закрытая двухместная кабина под передней частью высокого крыла. Кресла стоят бок о бок с общим обзором вперёд; у каждого — ручка управления и педали, между креслами — пульт с рычагом газа.'))

# ---------------------------------------------------------------- мотор и моторама
g_eng = group('08 • Мотор и моторама', (1.0, 0, 0.2))
ge1 = group('Картер, цилиндры, редуктор', (0.25, 0, 0.15), g_eng)
ge2 = group('Карбюраторы и впуск', (0.0, 0, 0.35), g_eng)
ge3 = group('Выхлоп и глушитель', (0.0, 0, -0.35), g_eng)
ge4 = group('Охлаждение', (0.25, 0, -0.25), g_eng)
ge5 = group('Моторама', (-0.15, 0, 0), g_eng)
ZP = 0.99; ZC = 0.93
# редуктор и фланец винта (вал винта выше коленвала)
revolve('Корпус редуктора', [(0.36, 0.05), (0.38, 0.085), (0.46, 0.095), (0.50, 0.09), (0.52, 0.06)], (0, ZP), ENG, seg=32, parent=ge1, cap0=True, cap1=True)
revolve('Фланец винта', [(0.33, 0.07), (0.345, 0.07)], (0, ZP), ALU, seg=24, parent=ge1, cap0=True, cap1=True)
extrude('Нижняя часть редуктора', rrect(0.17, 0.10, 0.03, cz=ZC), 0.42, 0.52, ENG, parent=ge1, smooth=False)
# картер — две половины с фланцем разъёма
extrude('Картер', rrect(0.22, 0.20, 0.05, cz=ZC), 0.50, 0.88, ENG, parent=ge1)
extrude('Фланец разъёма картера', rrect(0.012, 0.215, 0.004, cz=ZC), 0.50, 0.88, FIN, parent=ge1)
CYL = [(1, 0.585), (1, 0.765), (-1, 0.635), (-1, 0.815)]   # (сторона, s оси цилиндра)
for i, (sg, s) in enumerate(CYL):
    nmC = f'Цилиндр {i+1}'
    cyl(nmC, (-s, sg * 0.10, ZC), (-s, sg * 0.23, ZC), 0.047, ENG, seg=20, parent=ge1)
    for k in range(9):
        yy = 0.115 + k * 0.0125
        disc(nmC + ': ребро охлаждения', (-s, sg * yy, ZC), (0, sg, 0), 0.046, 0.068, 0.004, FIN, seg=32, parent=ge1)
    # головка жидкостного охлаждения
    obox(nmC + ': головка (жидкостное охлаждение)', (-s, sg * 0.262, ZC), (1, 0, 0), (0, 1, 0), (0.115, 0.065, 0.13), HEAD, parent=ge1)
    obox(nmC + ': крышка клапанов', (-s, sg * 0.30, ZC + 0.02), (1, 0, 0), (0, 1, 0), (0.09, 0.02, 0.08), RED_E, parent=ge1)
    cyl(nmC + ': штуцер охлаждающей жидкости', (-s, sg * 0.28, ZC + 0.065), (-s, sg * 0.28, ZC + 0.10), 0.009, ALU, seg=8, parent=ge1)
    for dz in (0.05, -0.05):
        cyl(nmC + ': свеча зажигания', (-s - 0.045, sg * 0.255, ZC + dz), (-s - 0.075, sg * 0.255, ZC + dz), 0.008, BUCK, seg=8, parent=ge1)
        tube(nmC + ': провод свечи', [(-s - 0.075, sg * 0.255, ZC + dz), (-s - 0.10, sg * 0.20, ZC + dz * 1.6), (-0.95, sg * 0.10, ZC + 0.16)], 0.004, HOSE, seg=6, parent=ge1, n=10)
    # выпускной патрубок вниз к глушителю
    tube(nmC + ': выпускная труба', [(-s, sg * 0.25, ZC - 0.065), (-s, sg * 0.24, ZC - 0.13), (-s - 0.02, sg * 0.16, ZC - 0.19), (-0.74, sg * 0.07, 0.745)], 0.016, EXH, seg=10, parent=ge3, n=14)
    # впуск
    tube(nmC + ': впускной патрубок', [(-s, sg * 0.25, ZC + 0.065), (-s, sg * 0.23, ZC + 0.11), (-s - 0.01, sg * 0.20, ZC + 0.13)], 0.017, ALU, seg=10, parent=ge2, n=8)
for sg in (1, -1):
    s0, s1 = (0.585, 0.765) if sg > 0 else (0.635, 0.815)
    tube('Впускной коллектор', [(-s0, sg * 0.20, ZC + 0.13), (-s1, sg * 0.20, ZC + 0.13), (-0.90, sg * 0.21, ZC + 0.13)], 0.018, ALU, seg=10, parent=ge2)
    cyl('Резиновый фланец карбюратора', (-0.90, sg * 0.21, ZC + 0.13), (-0.92, sg * 0.21, ZC + 0.13), 0.022, RUB, seg=12, parent=ge2)
    cyl('Карбюратор', (-0.92, sg * 0.21, ZC + 0.13), (-0.97, sg * 0.21, ZC + 0.13), 0.026, ENG, seg=14, parent=ge2)
    box('Поплавковая камера', (-0.945, sg * 0.21, ZC + 0.085), (0.04, 0.05, 0.04), ENG, parent=ge2)
    cyl('Крышка камеры разрежения', (-0.945, sg * 0.21, ZC + 0.16), (-0.945, sg * 0.21, ZC + 0.19), 0.03, FIN, seg=14, parent=ge2)
    tube('Патрубок воздушного фильтра', [(-0.97, sg * 0.21, ZC + 0.13), (-0.975, sg * 0.25, ZC + 0.15), (-0.965, sg * 0.30, ZC + 0.16)], 0.02, HOSE, seg=10, parent=ge2, n=8)
    cyl('Воздушный фильтр', (-0.965, sg * 0.29, ZC + 0.16), (-0.965, sg * 0.37, ZC + 0.16), 0.04, RAD, seg=16, parent=ge2)
    tube('Трос газа', [(-0.95, sg * 0.18, ZC + 0.15), (-0.98, sg * 0.10, ZC + 0.22), (-FW + 0.01, sg * 0.05, ZC + 0.25)], 0.003, HOSE, seg=5, parent=ge2, n=8)
cyl('Балансировочная трубка карбюраторов', (-0.93, 0.21, ZC + 0.155), (-0.93, -0.21, ZC + 0.155), 0.006, HOSE, seg=6, parent=ge2)
# глушитель и выхлопная труба
revolve('Глушитель', [(0.66, 0.025), (0.69, 0.06), (0.86, 0.06), (0.89, 0.03)], (0.07, 0.745), EXH, seg=24, parent=ge3, cap0=True, cap1=True)
tube('Выхлопная труба глушителя', [(-0.88, 0.07, 0.74), (-0.95, 0.07, 0.68), (-1.03, 0.07, 0.57)], 0.022, EXH, seg=12, parent=ge3, n=8)
cyls('Пружины крепления глушителя', [((-0.70, 0.07, 0.80), (-0.66, 0.1, ZC - 0.1), 0.004), ((-0.84, 0.07, 0.80), (-0.86, 0.1, ZC - 0.1), 0.004)], ALU, seg=6, parent=ge3)
# охлаждение: радиатор жидкости, масляный радиатор, бачки
obox('Радиатор охлаждающей жидкости', (-0.46, 0, 0.745), (0.94, 0, -0.34), (0, 1, 0), (0.05, 0.30, 0.13), RAD, parent=ge4)
for y in np.linspace(-0.14, 0.14, 15):
    obox('Ламель радиатора', (-0.44, y, 0.752), (0.94, 0, -0.34), (0, 1, 0), (0.005, 0.003, 0.125), FIN, parent=ge4)
obox('Масляный радиатор', (-0.47, 0.25, 0.83), (0.9, 0.3, -0.3), (0, 0, 1), (0.04, 0.12, 0.09), RAD, parent=ge4)
for sg in (1, -1):
    s0, s1 = (0.585, 0.765) if sg > 0 else (0.635, 0.815)
    tube('Шланг охлаждающей жидкости', [(-s0, sg * 0.28, ZC + 0.10), (-s0 + 0.05, sg * 0.30, ZC + 0.02), (-0.50, sg * 0.18, 0.80), (-0.46, sg * 0.10, 0.77)], 0.011, HOSE, seg=8, parent=ge4, n=12)
    tube('Шланг охлаждающей жидкости', [(-s1, sg * 0.28, ZC + 0.10), (-s1, sg * 0.30, ZC + 0.14), (-0.55, sg * 0.10, ZC + 0.17), (-0.52, 0, ZC + 0.17)], 0.010, HOSE, seg=8, parent=ge4, n=12)
revolve('Расширительный бачок', [(0.50, 0.035), (0.51, 0.04), (0.58, 0.04), (0.59, 0.035)], (0, ZC + 0.17), ALU, seg=16, parent=ge4, cap0=True, cap1=True)
cyl('Крышка бачка', (-0.545, 0, ZC + 0.21), (-0.545, 0, ZC + 0.23), 0.02, BLK, seg=12, parent=ge4)
cyl('Маслобак', (-0.92, -0.26, 0.78), (-0.92, -0.26, 1.02), 0.06, ALU, seg=18, parent=ge4)
cyl('Крышка маслобака', (-0.92, -0.26, 1.02), (-0.92, -0.26, 1.04), 0.025, BLK, seg=12, parent=ge4)
tube('Маслопровод', [(-0.92, -0.26, 0.80), (-0.80, -0.18, 0.80), (-0.50, -0.05, ZC - 0.08)], 0.009, HOSE, seg=8, parent=ge4, n=10)
tube('Маслопровод к радиатору', [(-0.70, 0.10, ZC - 0.09), (-0.60, 0.22, 0.82), (-0.49, 0.25, 0.83)], 0.009, HOSE, seg=8, parent=ge4, n=10)
# навесные агрегаты
cyl('Стартер', (-0.80, 0.08, ZC + 0.13), (-0.94, 0.08, ZC + 0.13), 0.035, BLK, seg=16, parent=ge1)
revolve('Генератор (крышка)', [(0.88, 0.09), (0.90, 0.095), (0.94, 0.09)], (0, ZC), ENG, seg=24, parent=ge1, cap1=True)
boxes('Блоки электронного зажигания', [((-0.91, 0.12, ZC - 0.10), (0.05, 0.07, 0.10)), ((-0.91, -0.12, ZC - 0.10), (0.05, 0.07, 0.10))], BLK, parent=ge1)
box('Аккумулятор', (-0.96, 0.24, 1.22), (0.07, 0.15, 0.13), BLK, parent=ge1)
box('Регулятор напряжения', (-0.975, -0.22, 1.25), (0.03, 0.08, 0.06), FIN, parent=ge1)
# топливная аппаратура и проводка
cyl('Масляный фильтр', (-0.60, -0.12, ZC - 0.10), (-0.60, -0.12, ZC - 0.20), 0.038, RED_E, seg=16, parent=ge1)
cyl('Топливный насос', (-0.86, -0.06, ZC - 0.11), (-0.86, -0.06, ZC - 0.16), 0.03, ENG, seg=14, parent=ge2)
for sg in (1, -1):
    tube('Топливный шланг к карбюратору', [(-0.86, -0.06, ZC - 0.135), (-0.90, sg * 0.10, ZC + 0.02), (-0.945, sg * 0.20, ZC + 0.085)], 0.006, KNOB, seg=6, parent=ge2, n=10)
tube('Топливный шланг от перегородки', [(-FW, 0.05, 0.86), (-0.92, 0.0, 0.84), (-0.86, -0.06, ZC - 0.16)], 0.007, KNOB, seg=6, parent=ge2, n=8)
cyls('Катушки зажигания', [((-0.94, y, ZC + 0.19), (-0.94, y, ZC + 0.24), 0.02) for y in (0.06, 0.02, -0.02, -0.06)], BLK, seg=10, parent=ge1)
tube('Жгут проводов', [(-FW, -0.12, 1.12), (-0.96, -0.10, ZC + 0.20), (-0.93, 0.0, ZC + 0.24), (-0.96, 0.12, ZC - 0.05)], 0.008, HOSE, seg=6, parent=ge1, n=12)
for sg in (1, -1):
    for s_ in (0.55, 0.85):
        cyl('Болт картера', (-s_, sg * 0.112, ZC + 0.07), (-s_, sg * 0.12, ZC + 0.07), 0.006, ALU, seg=6, parent=ge1)
# моторама: кольцо на задней части мотора, трубы к четырём узлам перегородки
RS = 0.875
RING = [(-RS, 0.17, ZC + 0.12), (-RS, -0.17, ZC + 0.12), (-RS, -0.17, ZC - 0.12), (-RS, 0.17, ZC - 0.12)]
FWP = [(-FW, 0.32, ZC + 0.34), (-FW, -0.32, ZC + 0.34), (-FW, -0.30, 0.66), (-FW, 0.30, 0.66)]
for i in range(4):
    cyl('Кольцо моторамы', RING[i], RING[(i + 1) % 4], 0.011, STL, seg=10, parent=ge5)
    cyl('Резиновый амортизатор подвески мотора', RING[i], tuple(np.array(RING[i]) + [0.04, 0, 0]), 0.022, RUB, seg=12, parent=ge5)
    cyl('Труба моторамы', FWP[i], RING[i], 0.011, STL, seg=10, parent=ge5)
    cyl('Диагональ моторамы', FWP[i], RING[(i + 1) % 4] if i % 2 == 0 else RING[(i + 3) % 4], 0.010, STL, seg=10, parent=ge5)
    boxes('Узел моторамы на перегородке', [(FWP[i], (0.02, 0.06, 0.06))], STL, parent=ge5)
    disc('Сварной узел моторамы', RING[i], (1, 0, 0), 0, 0.02, 0.01, STL, seg=12, parent=ge5)
cyl('Распорка моторамы', FWP[2], FWP[3], 0.010, STL, seg=10, parent=ge5)
HS.append(('Мотор', (-0.70, 0.40, ZC + 0.10), 'Поршневой двигатель семейства Rotax 912/914 — четырёхцилиндровый оппозитный, с редуктором на винт. По каталогу Rotax: 912 UL — 81 л. с., 912 ULS/S — 100 л. с., 914 UL/F — 115 л. с. Цилиндры охлаждаются воздухом, головки — жидкостью.'))

# ---------------------------------------------------------------- винт
g_prop = group('11 • Воздушный винт', (0.9, 0, 0))
SPN = [(0.0, 0.004), (0.03, 0.06), (0.08, 0.11), (0.15, 0.145), (0.24, 0.165), (0.33, 0.17)]
spn = revolve('Кок винта', SPN, (0, ZP), WHITE[0], seg=64, parent=g_prop)
disc('Задняя тарелка кока', (-0.33, 0, ZP), (1, 0, 0), 0, 0.17, 0.008, ALU, seg=40, parent=g_prop)
BL = 0.26
for k in range(3):
    a = math.radians(90 + k * 120)
    u = np.array([0, math.cos(a), math.sin(a)]); v = np.array([0, -math.sin(a), math.cos(a)]); ax = np.array([1.0, 0, 0])
    c0 = np.array([-BL, 0, ZP])
    prof = [(0.10, 0.07, 0.30, math.radians(58)), (0.17, 0.095, 0.20, math.radians(44)), (0.28, 0.112, 0.13, math.radians(32)),
            (0.42, 0.108, 0.10, math.radians(24)), (0.56, 0.098, 0.09, math.radians(19)), (0.70, 0.080, 0.085, math.radians(15)),
            (0.79, 0.058, 0.08, math.radians(13)), (0.83, 0.025, 0.08, math.radians(12))]
    loft_blade('Лопасть (крутка по радиусу)', c0, u, v, ax, prof, PROP, parent=g_prop)
    cyl('Комель лопасти', tuple(c0 + u * 0.03), tuple(c0 + u * 0.11), 0.03, PROP, seg=14, parent=g_prop)
    # вырез: тёмная пластина по поверхности кока вокруг комля
    Vc = []
    for ss in np.linspace(BL - 0.05, BL + 0.05, 5):
        r = float(np.interp(ss, [p[0] for p in SPN], [p[1] for p in SPN])) + 0.0015
        for aa in np.linspace(a - 0.2, a + 0.2, 6): Vc.append((-ss, r * math.cos(aa), ZP + r * math.sin(aa)))
    mesh('Вырез кока под лопасть', Vc, grid_faces(5, 6), DARK, parent=spn, smooth=False)
for k in range(6):
    a = PI / 6 + k * PI / 3
    cyl('Болт крепления кока', (-0.325, 0.15 * math.cos(a), ZP + 0.15 * math.sin(a)), (-0.32, 0.153 * math.cos(a), ZP + 0.153 * math.sin(a)), 0.006, ALU, seg=6, parent=g_prop)
revolve('Ступица винта', [(0.20, 0.06), (0.22, 0.07), (0.32, 0.07), (0.33, 0.06)], (0, ZP), ALU, seg=20, parent=g_prop, cap0=True, cap1=True)
HS.append(('Воздушный винт', (-BL, 0, ZP + 0.75), 'Тянущий трёхлопастный винт в носу самолёта. В зависимости от комплектации — фиксированного шага или изменяемого в полёте.'))

# ---------------------------------------------------------------- крыло
DIH = 0.006
WING = [(0.0, LE_W, CW, ZW, 0.14), (4.99, LE_W, CW, ZW + 4.99 * DIH, 0.14)]
XH = 0.735; YS = 2.55
WS = {}
for side, nm in ((1, 'левое'), (-1, 'правое')):
    W = Surf(WING, side=side); WS[side] = W
    g = group(f'0{5 if side > 0 else 6} • Крыло {nm}', (0, side * 1.4, 0.4))
    gs = group('Лонжерон, задняя стенка и нервюры', (0, 0, 0), g)
    W.spar('Лонжерон (стеклопластиковые пояса, трёхслойная стенка)', 0.30, 0.02, 4.97, GLASSF, flange=0.07, web=0.012, parent=gs)
    W.spar('Задняя стенка (трёхслойная панель)', 0.70, 0.02, 4.97, GLASSF, flange=0.035, parent=gs)
    W.rib('Силовая корневая нервюра', 0.025, 0.0, 0.70, FR, thick=0.025, parent=gs, nx=16)
    for u in np.arange(0.27, 4.97, 0.27): W.rib('Пенопластовая нервюра', float(u), 0.01, 0.70, FOAM, thick=0.02, parent=gs, nx=14)
    W.rib('Концевая нервюра', 4.97, 0.0, 0.70, FR, thick=0.02, parent=gs, nx=14)
    # шарнирные узлы на корне и узел подкоса на лонжероне
    for xc, nm2 in ((0.30, 'лонжерона'), (0.70, 'задней стенки')):
        p = np.array(W.pt(0.04, xc, -1, 0.02))
        boxes(f'Корневой узел {nm2} (сталь 30ХГСА)', [(tuple(p + [0, side * 0.02, 0.03]), (0.07, 0.05, 0.06))], STL, parent=gs)
    pS = np.array(W.pt(YS, 0.30, -1, 0.0))
    boxes('Узел подкоса на лонжероне', [(tuple(pS + [0, 0, 0.03]), (0.09, 0.08, 0.05))], STL, parent=gs)
    # топливный бак в корневом отсеке между лонжероном и задней стенкой
    gk = group('Топливный бак', (0, 0, -0.35), g)
    Wk = Surf([(u, le, c, z, t * 0.82) for (u, le, c, z, t) in WING], side=side)
    Wk.solid('Топливный бак', 0.30, 1.30, 0.33, 0.67, TANK, parent=gk, nu=5, nx=12)
    pf = np.array(W.pt(0.85, 0.45, 1, 0.0))
    cyl('Заливная горловина', tuple(pf - [0, 0, 0.03]), tuple(pf + [0, 0, 0.004]), 0.025, ALU, seg=14, parent=gk)
    tw_ = WTH[0] - 0.07 if side > 0 else WTH[1] + 0.07
    tube('Топливопровод', [tuple(np.array(W.pt(0.35, 0.40, -1, 0.02))), (-1.70, side * 0.36, 1.79), B.pt(1.50, tw_, 0.035), B.pt(1.25, tw_, 0.035), B.pt(1.06, tw_ - side * 0.25, 0.035), (-1.01, side * 0.25, 1.12)], 0.007, HOSE, seg=6, parent=gk, n=24)
    # закрылок и элерон с узлами навески и тягами
    gm = group('Закрылок и элерон', (-0.3, side * 0.2, -0.1), g)
    fl = W.solid('Закрылок', 0.60, 2.72, XH + 0.005, 0.995, WHITE[0], parent=gm, nu=10, nx=12)
    ai = W.solid('Элерон', 2.80, 4.95, XH + 0.005, 0.995, WHITE[0], parent=gm, nu=10, nx=12)
    for u in (0.8, 1.65, 2.5):
        p = np.array(W.pt(u, XH, -1)); boxes('Кронштейн навески закрылка', [(tuple(p - [0, 0, 0.025]), (0.10, 0.012, 0.05))], ALU, parent=fl)
    for u in (3.0, 3.9, 4.75):
        p = np.array(W.pt(u, XH, -1)); boxes('Кронштейн навески элерона', [(tuple(p - [0, 0, 0.025]), (0.10, 0.012, 0.05))], ALU, parent=ai)
    ph = np.array(W.pt(3.10, 0.80, -1)); boxes('Кабанчик элерона', [(tuple(ph - [0, 0, 0.04]), (0.05, 0.01, 0.08))], ALU, parent=ai)
    pc = np.array(W.pt(3.10, 0.64, 0, 0.0)); pc[2] = W.st(3.1)[2] - 0.005
    tube('Тяга элерона', [tuple(pc), tuple(ph - [0, 0, 0.07])], 0.006, ALU, seg=8, parent=ai)
    pr = np.array(W.pt(0.10, 0.64, 0)); pr[2] = ZW
    tube('Тяга управления элероном (вдоль задней стенки)', [tuple(pr), tuple(pc)], 0.008, ALU, seg=8, parent=gs)
    boxes('Качалка элерона', [(tuple(pc), (0.07, 0.03, 0.02))], ALU, parent=gs)
    phf = np.array(W.pt(0.75, 0.80, -1)); boxes('Кабанчик закрылка', [(tuple(phf - [0, 0, 0.04]), (0.05, 0.01, 0.08))], ALU, parent=fl)
HS.append(('Крыло', WS[1].pt(3.7, 0.35, 1), 'Высокорасположенное подкосное крыло из двух съёмных консолей: размах 10,12 м, площадь 13,66 м². В консоли — основной лонжерон со стеклопластиковыми поясами и трёхслойной стенкой, задняя стенка из трёхслойной панели и пенопластовые нервюры; обшивка трёхслойная.'))
cyl('Торсион закрылков', (-(LE_W + 0.80 * CW), 0.60, ZW - 0.02), (-(LE_W + 0.80 * CW), -0.60, ZW - 0.02), 0.012, ALU, seg=10, parent=f5)

# ---------------------------------------------------------------- подкосы
g_str = group('04 • Подкосы крыла', (0, 0, -0.2))
SB = 2.05
for side in (1, -1):
    W = WS[side]
    gp = group('Подкос ' + ('левый' if side > 0 else 'правый'), (0, side * 0.4, 0), g_str)
    top = np.array(W.pt(YS, 0.30, -1)) - np.array([0, 0, 0.055])
    bot = np.array(B.pt(SB, th_at(SB, 0.70, side), -0.03))
    strut('Подкос (обтекаемый профиль)', bot + (top - bot) * 0.03, top - (top - bot) * 0.03, 0.045, 0.016, ALU, parent=gp)
    for p, d in ((top, top - bot), (bot, bot - top)):
        d = d / np.linalg.norm(d)
        cyl('Наконечник подкоса', tuple(p - d * 0.08), tuple(p), 0.014, STL, seg=10, parent=gp)
        boxes('Проушина узла подкоса', [(tuple(p), (0.06, 0.012, 0.05))], STL, parent=gp)
        cyl('Болт узла подкоса', tuple(p + [0.0, -0.025, 0]), tuple(p + [0.0, 0.025, 0]), 0.007, ALU, seg=8, parent=gp)
    boxes('Узел подкоса на фюзеляже (сталь 30ХГСА)', [(tuple(bot + [0, -side * 0.02, 0]), (0.10, 0.05, 0.06))], STL, parent=gp)
HS.append(('Подкос', tuple((np.array(WS[1].pt(YS, 0.30, -1)) + np.array(B.pt(SB, th_at(SB, 0.70, 1)))) / 2), 'Подкос идёт от низа фюзеляжа к нижней стороне консоли и крепится к лонжерону в средней части её размаха.'))

# ---------------------------------------------------------------- оперение
g_emp = group('07 • Оперение', (-0.8, 0, 0.6))
ZTB = 1.51 + 0.115
FINS = [(ZTB - 0.02, 5.47, 1.13, 0, 0.10), (2.42, 5.92, 0.68, 0, 0.08)]
FN = Surf(FINS, vertical=True)
gk = group('Киль', (0, 0, 0.3), g_emp)
FN.spar('Передний лонжерон киля', 0.18, ZTB - 0.02, 2.38, GLASSF, flange=0.03, parent=gk)
FN.spar('Задний лонжерон киля', 0.60, ZTB - 0.02, 2.38, GLASSF, flange=0.03, parent=gk)
for u in np.arange(1.75, 2.4, 0.13): FN.rib('Нервюра киля', float(u), 0.02, 0.60, FOAM, parent=gk)
gr = group('Руль направления', (-0.3, 0, 0), g_emp)
RUD = FN.solid('Руль направления', ZTB + 0.03, 2.40, 0.625, 0.995, WHITE[0], parent=gr, nu=8, nx=12)
for u in (1.80, 2.25):
    p = np.array(FN.pt(u, 0.61, 0)); boxes('Петля руля направления', [(tuple(p), (0.05, 0.04, 0.015))], ALU, parent=RUD)
ph = np.array(FN.pt(ZTB + 0.05, 0.75, 0))
for sg in (1, -1):
    boxes('Кабанчик руля направления', [(tuple(ph + [0, sg * 0.05, -0.01]), (0.06, 0.012, 0.05))], ALU, parent=RUD)
gst = group('Стабилизатор и руль высоты', (0, 0, 0.25), g_emp)
ZS = 1.53
STAB = [(0.0, 5.72, 0.70, ZS, 0.10), (1.30, 5.72, 0.70, ZS, 0.10)]
TS = {}
for side in (1, -1):
    S = Surf(STAB, side=side); TS[side] = S
    S.spar('Лонжерон стабилизатора', 0.28, 0.0, 1.26, GLASSF, flange=0.035, parent=gst)
    S.spar('Задняя стенка стабилизатора', 0.62, 0.13, 1.26, GLASSF, flange=0.02, parent=gst)
    for u in np.arange(0.16, 1.3, 0.18): S.rib('Нервюра стабилизатора', float(u), 0.02, 0.62, FOAM, parent=gst)
    el = S.solid('Руль высоты', 0.15, 1.28, 0.64, 0.995, WHITE[0], parent=gst, nu=8, nx=12)
    for u in (0.35, 0.8, 1.2):
        p = np.array(S.pt(u, 0.63, -1)); boxes('Петля руля высоты', [(tuple(p), (0.05, 0.012, 0.03))], ALU, parent=el)
    if side > 0:
        Wt = Surf([(u, le, c, z + 0.0, t) for (u, le, c, z, t) in STAB], side=side)
        tab = Wt.solid('Триммер руля высоты', 0.40, 0.80, 0.885, 0.998, WHITE[1], parent=el, nu=3, nx=6)
        pt_ = np.array(S.pt(0.6, 0.90, 1))
        boxes('Кабанчик триммера', [(tuple(pt_ + [0, 0, 0.02]), (0.03, 0.006, 0.03))], ALU, parent=tab)
        cyl('Тяга триммера', tuple(pt_ + [0, 0, 0.03]), tuple(np.array(S.pt(0.6, 0.72, 1)) + [0, 0, 0.012]), 0.003, ALU, seg=6, parent=tab)
cyl('Торсион руля высоты', (-(5.72 + 0.66 * 0.7), 0.16, ZS), (-(5.72 + 0.66 * 0.7), -0.16, ZS), 0.012, ALU, seg=10, parent=gst)
box('Кабанчик руля высоты', (-(5.72 + 0.66 * 0.7), 0, ZS - 0.06), (0.03, 0.02, 0.10), ALU, parent=gst)
# проводка управления в хвостовой балке
g_ctl = group('09 • Проводка управления', (0, 0, -0.6))
tube('Тяга руля высоты', [(-2.70, 0, ZF - 0.02), (-3.3, 0, 1.08), (-3.9, 0, 1.40), (-6.12, 0, 1.43)], 0.009, ALU, seg=8, parent=g_ctl, n=24)
for sg in (1, -1):
    tube('Трос руля направления', [(-1.10, sg * 0.33, ZF + 0.08), (-2.6, sg * 0.30, ZF - 0.03), (-3.3, sg * 0.14, 1.10), (-3.9, sg * 0.06, 1.44), (-6.20, sg * 0.05, 1.52)], 0.003, BUCK, seg=6, parent=g_ctl, n=30)
for s in (3.0, 3.6, 4.5, 5.4):
    z = float(np.interp(s, [2.7, 3.3, 3.9, 6.12], [ZF - 0.02, 1.08, 1.40, 1.43]))
    cyl('Направляющая тяги', (-s, -0.03, z), (-s, 0.03, z), 0.018, RUB, seg=10, parent=g_ctl)
HS.append(('Оперение', FN.pt(2.05, 0.35, 1), 'Обычная хвостовая схема. Стабилизатор цельный, композитный, однолонжеронный, прямоугольный в плане, с вырезом под хвостовую балку. На руле высоты — триммер.'))

# ---------------------------------------------------------------- шасси
g_gear = group('10 • Шасси', (0, 0, -0.9))
gn = group('Носовая опора', (0.4, 0, 0), g_gear)
SN = 0.67; RN = 0.165
cyl('Стакан носовой опоры', (-SN + 0.01, 0, 0.86), (-SN, 0, 0.47), 0.032, GEAR, seg=16, parent=gn)
cyl('Шток амортизатора', (-SN, 0, 0.50), (-SN, 0, 0.36), 0.021, CHROME, seg=16, parent=gn)
cyl('Пыльник амортизатора', (-SN, 0, 0.47), (-SN, 0, 0.40), 0.03, RUB, r2=0.024, seg=14, parent=gn)
helix('Пружина амортизатора', (-SN, 0, 0.52), (0, 0, 1), 0.045, 0.005, 0.26, 6, GEAR, parent=gn)
cyls('Тарелки пружины', [((-SN, 0, 0.515), (-SN, 0, 0.525), 0.055), ((-SN, 0, 0.78), (-SN, 0, 0.79), 0.055)], GEAR, seg=16, parent=gn)
box('Траверса вилки', (-SN, 0, 0.35), (0.06, 0.15, 0.035), GEAR, parent=gn)
for sg in (1, -1):
    cyl('Перо вилки', (-SN, sg * 0.065, 0.35), (-SN - 0.02, sg * 0.065, RN), 0.014, GEAR, seg=10, parent=gn)
cyl('Ось колеса', (-SN - 0.02, -0.08, RN), (-SN - 0.02, 0.08, RN), 0.01, CHROME, seg=8, parent=gn)
wheel('Колесо носовой опоры', (-SN - 0.02, 0, RN), RN, 0.085, TYRE, HUB, parent=gn, seg=48)
tube('Подкос носовой опоры', [(-SN, 0, 0.75), (-0.85, 0, 0.70), (-FW + 0.01, 0, 0.64)], 0.014, STL, seg=10, parent=gn)
box('Рычаг поворота носового колеса', (-SN - 0.06, 0, 0.82), (0.12, 0.05, 0.02), STL, parent=gn)
for sg in (1, -1):
    tube('Тяга управления носовым колесом', [(-SN - 0.10, sg * 0.03, 0.82), (-0.85, sg * 0.14, 0.78), (-FW, sg * 0.18, 0.74)], 0.006, ALU, seg=8, parent=gn, n=8)
SG = 2.62; RW = 0.19; YG = 1.0
class PantBody(Body):
    def __init__(self, table, y0, p=2.2):
        super().__init__(table, p=p, n=80); self.y0 = y0
    def pt(self, s, th, inset=0.0):
        x, y, z = super().pt(s, th, inset); return (x, y + self.y0, z)
for side in (1, -1):
    gm = group('Основная опора ' + ('левая' if side > 0 else 'правая'), (0, side * 0.4, 0), g_gear)
    y = side * YG
    root = np.array([-2.36, side * 0.24, 0.57]); knee = np.array([-2.44, side * 0.62, 0.40]); axle = np.array([-SG, side * (YG - 0.09), RW])
    path = bez(root, knee, axle, 14)
    V = []; Fm = []
    for i, p in enumerate(path):
        t = i / (len(path) - 1); w = 0.10 * (1 - t) + 0.055 * t; th_ = 0.024 * (1 - t) + 0.016 * t
        d = np.array(path[min(i + 1, len(path) - 1)]) - np.array(path[max(i - 1, 0)]); d /= np.linalg.norm(d)
        ex = np.array([1.0, 0, 0]); nn = np.cross(d, ex); nn /= np.linalg.norm(nn)
        p = np.array(p)
        V += [tuple(p + ex * w / 2 + nn * th_ / 2), tuple(p - ex * w / 2 + nn * th_ / 2), tuple(p - ex * w / 2 - nn * th_ / 2), tuple(p + ex * w / 2 - nn * th_ / 2)]
    for i in range(len(path) - 1):
        for k in range(4):
            a = i * 4 + k; b = i * 4 + (k + 1) % 4; Fm.append((a, b, b + 4, a + 4))
    Fm.append((3, 2, 1, 0)); o = (len(path) - 1) * 4; Fm.append((o, o + 1, o + 2, o + 3))
    mesh('Рессора основной опоры (пружинная полоса)', V, Fm, GEAR, parent=gm, smooth=False)
    boxes('Узел крепления рессоры', [(tuple(root + [0, side * 0.02, 0.01]), (0.14, 0.07, 0.05))], STL, parent=gm)
    cyl('Ось основного колеса', tuple(axle), (-SG, side * (YG + 0.07), RW), 0.012, CHROME, seg=10, parent=gm)
    wheel('Колесо основной опоры', (-SG, y, RW), RW, 0.105, TYRE, HUB, parent=gm, seg=48)
    for k_ in range(6):
        a_ = 2 * PI * k_ / 6
        cyl('Болт колёсного диска', (-SG + 0.045 * math.cos(a_), y + side * 0.045, RW + 0.045 * math.sin(a_)), (-SG + 0.045 * math.cos(a_), y + side * 0.055, RW + 0.045 * math.sin(a_)), 0.006, ALU, seg=6, parent=gm)
    disc('Тормозной диск', (-SG, y - side * 0.06, RW), (0, side, 0), 0.05, 0.10, 0.005, BRK, seg=28, parent=gm)
    boxes('Тормозной суппорт', [((-SG + 0.0, y - side * 0.06, RW + 0.085), (0.06, 0.03, 0.04))], GEAR, parent=gm)
    tube('Тормозной шланг', [tuple(root + [0, 0, -0.03]), tuple(knee + [0.03, 0, -0.02]), (-SG + 0.01, side * (YG - 0.08), RW + 0.11)], 0.004, HOSE, seg=6, parent=gm, n=12)
    PB = PantBody([(SG - 0.29, 0.03, 0.05, RW + 0.03), (SG - 0.22, 0.11, 0.22, RW + 0.03), (SG - 0.08, 0.15, 0.35, RW + 0.04),
                   (SG + 0.08, 0.15, 0.35, RW + 0.05), (SG + 0.24, 0.11, 0.24, RW + 0.07), (SG + 0.34, 0.025, 0.05, RW + 0.09)], y)
    if True:
        PB.patch('Обтекатель колеса', SG - 0.29, SG + 0.34, math.radians(-68), math.radians(248), WHITE[0], ns=18, nt=26, parent=gm, explode=(0, side * 0.25, 0.1))
HS.append(('Шасси', (-SG, YG + 0.2, 0.45), 'Три неубираемые опоры: две главные по бокам фюзеляжа и управляемая носовая. Самолёт летает с грунтовых и бетонных полос; для семейства упоминаются также лыжи и поплавки.'))


# ---------------------------------------------------------------- внешние детали
g_ext = group('14 • Антенна, ПВД, фара, подножки', (0, 0, 0.5))
pa = np.array(B.pt(4.55, PI / 2, -0.002))
boxes('Основание антенны УКВ', [(tuple(pa + [0, 0, 0.006]), (0.07, 0.03, 0.012))], BLK, parent=g_ext)
cyl('Антенна УКВ радиостанции', tuple(pa + [0, 0, 0.01]), tuple(pa + [-0.22, 0, 0.42]), 0.005, BLK, seg=8, r2=0.002, parent=g_ext)
pp_ = np.array(WS[1].pt(3.4, 0.25, -1))
cyls('Приёмник воздушного давления (ПВД)', [(tuple(pp_), tuple(pp_ - [0, 0, 0.12]), 0.008), (tuple(pp_ - [0, 0, 0.12]), tuple(pp_ + [0.20, 0, -0.12]), 0.006)], ALU, seg=8, parent=g_ext)
cyls('Мачта ПВД', [(tuple(pp_ + [0.0, 0, 0]), tuple(pp_ - [0, 0, 0.10]), 0.018, 0.010)], ALU, seg=10, parent=g_ext)
pl_ = np.array(WS[1].pt(1.25, 0.0, 0))
disc('Посадочная фара (стекло)', tuple(pl_ + [0.004, 0, 0]), (1, 0, 0), 0, 0.055, 0.004, GL, seg=24, parent=g_ext)
disc('Посадочная фара (рефлектор)', tuple(pl_ + [0.001, 0, 0]), (1, 0, 0), 0, 0.05, 0.003, CHROME, seg=24, parent=g_ext)
for sg in (1, -1):
    pst = np.array([-2.40, sg * 0.50, 0.44])
    obox('Подножка', pst + [0, sg * 0.04, 0.0], (1, 0, 0), (0, 1, 0), (0.12, 0.09, 0.012), ALU, parent=g_ext)
    cyl('Кронштейн подножки', tuple(pst), tuple(pst + [0, sg * 0.04, 0.0]), 0.008, ALU, seg=8, parent=g_ext)
    pt_ = np.array(WS[sg].pt(YS + 0.25, 0.45, -1))
    disc('Швартовочное кольцо', tuple(pt_ - [0, 0, 0.03]), (0, 1, 0), 0.012, 0.022, 0.006, STL, seg=14, parent=g_ext)

# ---------------------------------------------------------------- обшивка
g_skin = group('12 • Обшивка', (0, 0, 0)); g_cut = group('13 • Обшивка разреза', (0, 0, 0))
DEG = math.radians
def stripe_z(s): return float(np.interp(s, [0.33, 1.0, 2.55, 3.0, 3.4, 3.8, 6.6], [0.86, 0.84, 0.84, 0.97, 1.22, 1.42, 1.45]))
def stripe_w(s): return float(np.interp(s, [0.33, 3.2, 3.8, 6.6], [0.07, 0.07, 0.05, 0.04]))
def stripe_on(o, s0, s1, a0, a1):
    """Синяя полоса на панели (если проходит через неё)."""
    a0n, a1n = a0, a1
    ss = np.linspace(s0 + 0.004, s1 - 0.004, max(3, int((s1 - s0) / 0.05) + 2)); rows = []
    for s in ss:
        z = stripe_z(s); w = stripe_w(s)
        for side in (1, -1):
            lo, hi = th_at(s, z - w / 2, side), th_at(s, z + w / 2, side)
            lo, hi = min(lo, hi), max(lo, hi)
            for off in (0, 2 * PI, -2 * PI):
                l2, h2 = max(lo + off, a0n + 0.004), min(hi + off, a1n - 0.004)
                if h2 > l2: rows.append((s, l2, h2)); break
    if len(rows) < 2: return
    # строки могут относиться к двум бортам — панели не охватывают оба борта, поэтому достаточно одной ветки
    V = []
    for s, l, h in rows:
        for t in np.linspace(l, h, 3): V.append(B.pt(s, t, -0.0025))
    mesh('Синяя полоса', V, grid_faces(len(rows), 3, flip=True), BLUE, parent=o, smooth=True)
def piece(name, s0, s1, a0, a1, k, ex, cut_ok, mat_=None, nt=None):
    out = []
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and not cut_ok: continue
        o = B.patch(name, s0, s1, a0, a1, mat_ or WHITE[k % 2], parent=root, explode=ex, gap=0.005, nt=nt or int(abs(a1 - a0) * 26) + 3,
                    ns=max(4, int((s1 - s0) / 0.035) + 2))
        if mat_ is None: stripe_on(o, s0, s1, a0, a1)
        out.append((o, cut))
    return out
def exv(s0, s1, a0, a1, extra=(0, 0, 0)):
    s = (s0 + s1) / 2; th = (a0 + a1) / 2
    p = np.array(B.pt(s, th)); v = p - np.array([-s, 0, B.sec(s)[2]]); v[0] = 0; v = v / max(np.linalg.norm(v), 1e-6) * 0.35
    return tuple(v + np.array(extra))
QUADS = [('низ левая', -PI / 2, 0), ('верх левая', 0, PI / 2), ('верх правая', PI / 2, PI), ('низ правая', PI, 1.5 * PI)]
k = 0; FP = []
def left(a0, a1): return (a0 + a1) / 2 < PI / 2
# капот (4 панели на участок) — с замками по стыкам
for (s0, s1) in ((0.33, 0.64), (0.64, FW)):
    for nm, a0, a1 in QUADS:
        k += 1
        for o, cut in piece(f'Капот {k}: {nm} панель, s {s0:.2f}–{s1:.2f} м', s0, s1, a0, a1, k, exv(s0, s1, a0, a1, (0.5, 0, 0)), not left(a0, a1)):
            FP.append((o, s0, s1, a0, a1, nm, cut))
            for th in (a0 + 0.06, a1 - 0.06):
                for s in np.linspace(s0 + 0.05, s1 - 0.05, 3):
                    p = np.array(B.pt(s, th, -0.004)); c = np.array([-s, 0, B.sec(s)[2]]); n = p - c; n[0] = 0
                    disc('Замок капота', tuple(p), tuple(n), 0, 0.011, 0.003, ALU, seg=8, parent=o)
# участки гондолы с вырезами
SEG = [((FW, WS0), [(nm, a0, a1) for nm, a0, a1 in QUADS]),
       ((WS0, WS1), [('нижняя левая', -PI / 2, WTH[0]), ('нижняя правая', WTH[1], 1.5 * PI)]),
       ((DS0, DS1), [('под левой дверью', -PI / 2, DTH_L[0]), ('крыша', DTH_L[1], DTH_R[0]), ('под правой дверью', DTH_R[1], 1.5 * PI)]),
       ((DS1, BOOM), [(nm, a0, a1) for nm, a0, a1 in QUADS]),
       ((BOOM, 5.2), [(nm, a0, a1) for nm, a0, a1 in QUADS]), ((5.2, 6.6), [(nm, a0, a1) for nm, a0, a1 in QUADS])]
for (s0, s1), pcs in SEG:
    for nm, a0, a1 in pcs:
        k += 1; boom = s0 >= BOOM - 1e-6
        lab = 'балки' if boom else 'гондолы'
        cut_ok = boom or nm == 'крыша' or not left(a0, a1)
        for o, cut in piece(f'Панель {lab} {k}: {nm}, s {s0:.2f}–{s1:.2f} м', s0, s1, a0, a1, k, exv(s0, s1, a0, a1, (-0.5, 0, 0) if boom else (0, 0, 0)), cut_ok,
                            nt=(12 if boom else None)):
            FP.append((o, s0, s1, a0, a1, nm, cut))
# вырезы в капоте: воздухозаборники у кока, радиатор снизу, выход воздуха и выхлоп
for o, s0, s1, a0, a1, nm, cut in FP:
    if abs(s0 - 0.33) < 1e-3:
        for th0, th1 in ((DEG(-30), DEG(30)), (DEG(150), DEG(210))):
            l, h = max(th0, a0 + 0.02), min(th1, a1 - 0.02)
            if h > l: B.patch('Вход воздуха к цилиндрам', 0.335, 0.40, l, h, DARK, inset=-0.003, ns=3, nt=5, parent=o)
        l, h = max(DEG(245), a0 + 0.02), min(DEG(295), a1 - 0.02)
        if h > l: B.patch('Воздухозаборник радиатора', 0.36, 0.48, l, h, DARK, inset=-0.003, ns=4, nt=5, parent=o)
    if abs(s0 - 0.64) < 1e-3:
        l, h = max(DEG(240), a0 + 0.02), min(DEG(300), a1 - 0.02)
        if h > l: B.patch('Выход охлаждающего воздуха', 0.86, 0.98, l, h, DARK, inset=-0.003, ns=4, nt=6, parent=o)
for root, cut in ((g_skin, False), (g_cut, True)):
    disc('Лобовое кольцо капота (воздухозаборник)', (-0.332, 0, ZP), (1, 0, 0), 0.172, 0.215, 0.004, DARK, seg=40, parent=root)
# ветровое остекление (две половины для разреза) и рамка
for side, (a0, a1) in ((1, (WTH[0], PI / 2)), (-1, (PI / 2, WTH[1]))):
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and side > 0: continue
        gp = B.patch('Ветровое остекление ' + ('левое' if side > 0 else 'правое'), WS0 + 0.005, WS1 - 0.005, a0, a1, GL, parent=root,
                     explode=(0.25, side * 0.3, 0.45), ns=16, nt=14)
        th_e = a0 if side > 0 else a1
        B.patch('Рамка остекления', WS0, WS1, th_e - 0.03 if side < 0 else th_e, th_e + 0.03 if side > 0 else th_e, WHITE[0], inset=-0.004, ns=10, nt=3, parent=gp)
        B.patch('Рамка остекления (нижняя)', WS0, WS0 + 0.03, a0, a1, WHITE[0], inset=-0.004, ns=3, nt=8, parent=gp)
# зализы крыла на крыше кабины
for side in (1, -1):
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and side > 0: continue
        V = []; n1 = 24
        xs = cos_space(0.0, 0.98, n1)
        for yy in np.linspace(0.0, 0.42, 6):
            for xc in xs:
                sx = LE_W + xc * CW; zt = WS[side].pt(0.0, xc, -1)[2]
                w_, h_, zc_ = B.sec(sx); a_ = w_ / 2
                zr = zc_ + h_ / 2 * max(1 - (yy / a_) ** B.p, 0) ** (1 / B.p) if yy < a_ else zc_
                frac = (yy / 0.42) ** 1.5
                V.append((-sx, side * yy, zt * (1 - frac) + max(zr, zt - 0.25) * frac + 0.002 - 0.004 * (1 - frac)))
        F = grid_faces(6, n1, flip=(side > 0))
        mesh('Зализ крыла', V, F, WHITE[0], parent=root, explode=(0, side * 0.3, 0.5))
# двери с остеклением, петлями и замками; правая дверь откинута вверх
def door(side, root, opened):
    a0, a1 = DTH_L if side > 0 else DTH_R
    nmD = 'левая' if side > 0 else 'правая'
    g = group(f'Дверь {nmD}', (0, side * 0.5, 0.2), root)
    gap = 0.008; fw = 0.05
    B.patch('Остекление двери', DS0 + fw, DS1 - fw, a0 + 0.07, a1 - 0.07, GL, ns=16, nt=14, parent=g)
    fr = [(DS0 + gap, DS0 + fw + 0.01, a0 + 0.012, a1 - 0.012), (DS1 - fw - 0.01, DS1 - gap, a0 + 0.012, a1 - 0.012),
          (DS0 + gap, DS1 - gap, a0 + 0.012, a0 + 0.085), (DS0 + gap, DS1 - gap, a1 - 0.085, a1 - 0.012)]
    for k_, (s0, s1, t0, t1) in enumerate(fr):
        o = B.patch('Рама двери', s0, s1, t0, t1, WHITE[0], inset=-0.003, ns=max(3, int((s1 - s0) / 0.05) + 2), nt=max(3, int((t1 - t0) * 12) + 2), parent=g)
    th_h = a1 if side > 0 else a0; th_b = a0 if side > 0 else a1
    for s in (DS0 + 0.12, DS1 - 0.12):
        p = np.array(B.pt(s, th_h, -0.012)); boxes('Петля двери', [(tuple(p), (0.07, 0.02, 0.02))], ALU, parent=g)
        cyl('Ось петли', (-s + 0.045, p[1], p[2]), (-s - 0.045, p[1], p[2]), 0.006, STL, seg=8, parent=g)
    pl = np.array(B.pt(DS1 - 0.09, (th_b * 0.75 + th_h * 0.25), -0.012))
    boxes('Ручка двери', [(tuple(pl), (0.10, 0.02, 0.02))], BLK, parent=g)
    cyl('Замок двери', tuple(pl + [0.07, 0, 0]), tuple(pl + [0.07, side * 0.01, 0]), 0.012, ALU, seg=10, parent=g)
    if opened:
        hp = np.array(B.pt((DS0 + DS1) / 2, th_h, -0.012))
        rot_about(g, hp, (1, 0, 0), DEG(-52) if side < 0 else DEG(52))
    return g
door(1, g_skin, False)
door(-1, g_skin, True); door(-1, g_cut, True)
# законцовка балки и белый огонь
for root in (g_skin, g_cut):
    revolve('Хвостовой обтекатель балки', [(6.58, 0.045), (6.62, 0.035), (6.66, 0.0)], (0, 1.51), WHITE[0], seg=16, parent=root, explode=(-0.3, 0, 0))
# регистрационный номер на боках гондолы за дверью
GLY = {'0': [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 0)]], '1': [[(0.5, 0), (0.5, 2)], [(0.15, 1.6), (0.5, 2)]], '2': [[(0, 2), (1, 2), (1, 1), (0, 1), (0, 0), (1, 0)]],
       '7': [[(0, 2), (1, 2), (0.35, 0)]], 'R': [[(0, 0), (0, 2), (1, 2), (1, 1), (0, 1)], [(0.35, 1), (1, 0)]], 'A': [[(0, 0), (0.5, 2), (1, 0)], [(0.22, 0.85), (0.78, 0.85)]],
       '-': [[(0.15, 1), (0.85, 1)]]}
def registration(txt, s_c, zc_, hgt, side, parent):
    sc = hgt / 2; cw = 0.62 * hgt; gapc = 0.24 * hgt; wst_ = 0.13 * hgt
    n = len(txt); total = n * cw + (n - 1) * gapc
    V = []; Fc = []
    for i, ch in enumerate(txt):
        x0 = -total / 2 + i * (cw + gapc)
        for strk in GLY[ch]:
            for (a, b), (c, d) in zip(strk[:-1], strk[1:]):
                P0 = np.array([x0 + a * cw, (b - 1) * sc]); P1 = np.array([x0 + c * cw, (d - 1) * sc])
                dv = P1 - P0; L = np.linalg.norm(dv); dv /= L; nv = np.array([-dv[1], dv[0]])
                P0 = P0 - dv * wst_ / 2; P1 = P1 + dv * wst_ / 2
                m = max(2, int(L / 0.03) + 2); base = len(V)
                for t in np.linspace(0, 1, m):
                    for o in (-1, 1):
                        q = P0 + (P1 - P0) * t + nv * o * wst_ / 2
                        sx = s_c + q[0] * (1 if side > 0 else -1)
                        V.append(B.pt(sx, th_at(sx, zc_ + q[1], side), -0.003))
                for j in range(m - 1):
                    a_ = base + 2 * j; Fc.append((a_, a_ + 2, a_ + 3, a_ + 1))
                nb = len(V); V += V[base:nb]
                Fc += [tuple(x + nb - base for x in f[::-1]) for f in Fc[-(m - 1):]]
    return mesh('Регистрационный номер', V, Fc, BLUE, parent, smooth=False)
REG = 'RA-27012'
for o, s0, s1, a0, a1, nm, cut in FP:
    if abs(s0 - DS1) < 1e-3 and nm.startswith('верх'):
        registration(REG, 3.12, 1.50, 0.15, 1 if nm.endswith('левая') else -1, o)
# крыло
for side in (1, -1):
    W = WS[side]; nmS = 'левая' if side > 0 else 'правая'
    skin_surface(W, f'Обшивка крыла: {nmS} консоль', [(0.02, 1.7), (1.7, 3.4), (3.4, 4.97)], XH, WHITE, g_skin, g_cut,
                 cut_faces=((1,) if side > 0 else ()), ex_out=1.0, nx=34)
    TIP = Surf([(4.965, LE_W, CW, ZW + 4.99 * DIH, 0.14), (5.01, LE_W + 0.008, CW - 0.016, ZW + 4.99 * DIH, 0.13),
                (5.045, LE_W + 0.03, CW - 0.06, ZW + 4.99 * DIH, 0.10), (SEMI + 0.005, LE_W + 0.09, CW - 0.18, ZW + 4.99 * DIH, 0.04)], side=side)
    for root in (g_skin, g_cut):
        t_ = TIP.solid('Законцовка крыла', 4.965, SEMI + 0.005, 0.0, 0.995, WHITE[0], parent=root, nu=6, nx=18, explode=(0, side * 1.2, 0))
        mt = NAVR if side > 0 else NAVG
        revolve('Аэронавигационный огонь ' + ('(красный, левая консоль)' if side > 0 else '(зелёный, правая консоль)'),
                [(LE_W + 0.03, 0.0), (LE_W + 0.05, 0.022), (LE_W + 0.12, 0.026), (LE_W + 0.16, 0.0)], (side * 5.035, ZW + 4.99 * DIH), mt, seg=14, parent=t_)
for p, face, cut in skin_surface(FN, 'Обшивка киля', [(ZTB - 0.02, 2.38)], 0.62, WHITE, g_skin, g_cut, cut_faces=(1,), nx=16):
    FN.patch('Синяя полоса на киле', 1.95, 2.08, 0.02, 0.60, face, BLUE, parent=p, inset=-0.003, nu=2)
for side in (1, -1):
    skin_surface(TS[side], f'Обшивка стабилизатора: {"левая" if side > 0 else "правая"} половина', [(0.13, 1.25)], 0.62, WHITE, g_skin, g_cut,
                 cut_faces=((1,) if side > 0 else ()), nx=14)
    for root in (g_skin, g_cut):
        TS[side].solid('Законцовка стабилизатора', 1.245, 1.30, 0.0, 0.995, WHITE[0], parent=root, nu=2, nx=14, explode=(0, side * 0.6, 0))
for root in (g_skin, g_cut):
    t_ = FN.solid('Законцовка киля', 2.375, 2.43, 0.0, 0.995, WHITE[0], parent=root, nu=2, nx=14, explode=(0, 0, 0.5))
    revolve('Хвостовой аэронавигационный огонь (белый)', [(6.55, 0.0), (6.57, 0.016), (6.62, 0.0)], (0, 2.25), NAVW, seg=10, parent=t_)

tri_report()
finish(OUT, 'a-27m', HS, {'02 • Хвостовая балка', '09 • Проводка управления'}, 'a-27m')
