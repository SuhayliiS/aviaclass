# Ил-18: пассажирский самолёт ОКБ С. В. Ильюшина (1957), низкоплан с четырьмя турбовинтовыми двигателями АИ-20.
# Конструктивная модель со съёмной обшивкой. План снят с чертежа трёх видов «Форсажа» (28,35 px/м):
# длина ≈35,9 м, размах 37,42 м, ширина фюзеляжа ≈3,56 м. Высоты (вид сбоку на этом чертеже растянут по вертикали)
# и компоновка салонов — по дополнительным чертежам. Расстановка шпангоутов, кресел и агрегатов учебная.
# Запуск: python3 il18.py -- <папка вывода>
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from jetlib import reset, mat, spline
from structlib import *

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/il18'
os.makedirs(OUT, exist_ok=True)
reset()

# ---------------------------------------------------------------- материалы
WHITE = [mat('Окраска: белый верх', (0.92, 0.92, 0.91), 0.05, 0.35), mat('Окраска: белый верх, лист 2', (0.895, 0.895, 0.885), 0.05, 0.38)]
METAL = [mat('Обшивка', (0.74, 0.75, 0.77), 0.82, 0.32), mat('Обшивка, лист 2', (0.68, 0.69, 0.71), 0.82, 0.36), mat('Обшивка, лист 3', (0.78, 0.78, 0.77), 0.8, 0.3)]
BLUE = mat('Окраска: синяя полоса', (0.07, 0.19, 0.50), 0.1, 0.4)
NAVY = mat('Окраска: надписи', (0.05, 0.12, 0.34), 0.1, 0.45)
INK = mat('Окраска: бортовой номер', (0.06, 0.06, 0.07), 0.05, 0.5)
RED = mat('Окраска: флаг', (0.70, 0.08, 0.07), 0.05, 0.5)
GOLD = mat('Окраска: серп и молот', (0.90, 0.72, 0.18), 0.3, 0.4)
WIN = mat('Иллюминатор', (0.08, 0.10, 0.13), 0.2, 0.15)
FRAME = mat('Рамки остекления', (0.55, 0.56, 0.58), 0.8, 0.35)
FR = mat('Силовой набор (грунт)', (0.46, 0.52, 0.40), 0.15, 0.6)
STL = mat('Сталь', (0.42, 0.43, 0.45), 0.9, 0.35)
CHROME = mat('Хромированный шток', (0.86, 0.87, 0.89), 1.0, 0.12)
BOLT = mat('Крепёж', (0.30, 0.31, 0.32), 0.7, 0.45)
ENG = mat('Корпус компрессора', (0.36, 0.35, 0.33), 0.85, 0.42)
HOT = mat('Горячая часть', (0.47, 0.38, 0.30), 0.8, 0.45)
SOOT = mat('Срез выхлопной трубы', (0.12, 0.10, 0.09), 0.5, 0.7)
FAN = mat('Лопатки компрессора', (0.62, 0.63, 0.66), 0.95, 0.25)
TURB = mat('Лопатки турбины', (0.40, 0.30, 0.24), 0.9, 0.4)
UNIT = mat('Агрегаты двигателя', (0.24, 0.26, 0.25), 0.5, 0.5)
CU = mat('Трубопроводы', (0.62, 0.40, 0.24), 0.9, 0.35)
CAB = mat('Кабина', (0.30, 0.36, 0.34), 0.1, 0.65)
FLOOR = mat('Пол салона', (0.35, 0.30, 0.26), 0.0, 0.8)
SEATM = mat('Кресла салона', (0.20, 0.30, 0.50), 0.0, 0.8)
COVER = mat('Чехлы подголовников', (0.90, 0.90, 0.86), 0.0, 0.8)
ARMR = mat('Подлокотники', (0.40, 0.40, 0.42), 0.4, 0.5)
SEAT = mat('Кресла экипажа', (0.22, 0.24, 0.22), 0.3, 0.6)
LEATH = mat('Обивка кресел экипажа', (0.30, 0.20, 0.14), 0.0, 0.75)
BLK = mat('Приборная доска', (0.06, 0.06, 0.07), 0.1, 0.5)
DIAL = mat('Шкалы приборов', (0.80, 0.80, 0.74), 0.0, 0.4)
KNOB = mat('Рукоятки', (0.75, 0.10, 0.08), 0.1, 0.5)
TYRE = mat('Шина', (0.05, 0.05, 0.05), 0.0, 0.85)
HUB = mat('Колёсный диск', (0.55, 0.56, 0.58), 0.7, 0.4)
GEAR = mat('Стойки шасси', (0.62, 0.63, 0.65), 0.9, 0.28)
PART = mat('Перегородки', (0.80, 0.78, 0.72), 0.0, 0.7)
TANK = mat('Мягкий бак', (0.45, 0.33, 0.20), 0.0, 0.8)
DARK = mat('Ниша, канал', (0.10, 0.10, 0.11), 0.2, 0.7)
DOOR = mat('Контур двери', (0.80, 0.81, 0.82), 0.3, 0.4)
PROP = mat('Лопасти винта', (0.10, 0.10, 0.10), 0.3, 0.5)
TIPY = mat('Законцовки лопастей', (0.85, 0.72, 0.10), 0.0, 0.5)
ALU = mat('Корпус редуктора', (0.60, 0.61, 0.62), 0.9, 0.3)
RAD = mat('Радиопрозрачный обтекатель', (0.30, 0.31, 0.32), 0.0, 0.6)
NAVR = mat('Аэронавигационный огонь, красный', (0.8, 0.05, 0.05), 0.0, 0.2)
NAVG = mat('Аэронавигационный огонь, зелёный', (0.05, 0.7, 0.2), 0.0, 0.2)
LAMP = mat('Фары и огни', (0.95, 0.95, 0.9), 0.0, 0.1)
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

def oboxes(name, items, material, parent=None, explode=None):
    """Повёрнутые параллелепипеды: items=[(центр, ось x, ось y, размер)]."""
    V = []; F = []
    for c, ax, ay, size in items:
        ax = np.array(ax, float); ax /= np.linalg.norm(ax); ay = np.array(ay, float); ay -= ax * np.dot(ax, ay); ay /= np.linalg.norm(ay)
        az = np.cross(ax, ay); c = np.array(c, float); sx, sy, sz = [v / 2 for v in size]; b = len(V)
        V += [tuple(c + ax * x + ay * y + az * z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
        F += [tuple(b + i for i in f) for f in BOXF]
    return mesh(name, V, F, material, parent, smooth=False, explode=explode)

def link(name, p, q, w, h, material, parent=None, up=(0, 0, 1)):
    """Тяга прямоугольного сечения от p до q."""
    p = np.array(p, float); q = np.array(q, float); d = q - p; L = np.linalg.norm(d)
    u = np.array(up, float)
    if abs(np.dot(u, d / L)) > 0.95: u = np.array([0, 1.0, 0])
    return oboxes(name, [((p + q) / 2, d, u, (L, h, w))], material, parent)

def cyls(name, items, material, seg=8, parent=None, explode=None, smooth=False):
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

def tube(name, pts, r, material, seg=10, parent=None, explode=None, smooth_n=5):
    """Труба по ломаной pts (сглаженной); r — число или функция параметра 0..1."""
    P = np.array(pts, float)
    if len(P) > 2:
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        T = np.linspace(0, t[-1], max(len(P) * smooth_n, 8))
        P = np.stack([np.interp(T, t, P[:, k]) for k in range(3)], 1)
        for _ in range(2): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    V = []; n = len(P); u = None
    for i in range(n):
        d = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d)
        if u is None:
            a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0]); u = np.cross(d, a)
        else: u = u - d * np.dot(u, d)
        u /= np.linalg.norm(u); v = np.cross(d, u)
        rr = r(i / max(n - 1, 1)) if callable(r) else r
        for j in range(seg):
            q = 2 * PI * j / seg; V.append(tuple(P[i] + rr * (math.cos(q) * u + math.sin(q) * v)))
    F = grid_faces(n, seg, closed_m=True)
    F.append(tuple(range(seg))[::-1]); F.append(tuple(range((n - 1) * seg, n * seg)))
    return mesh(name, V, F, material, parent, explode=explode)

def shell(name, profile, axf, material, a0, a1, seg=32, parent=None, explode=None, n=None):
    """Часть поверхности вращения вокруг оси, параллельной X (угол 0 — +Y, 90° — вверх)."""
    P = spline(profile, n or max(len(profile) * 5, 10)) if len(profile) > 2 else np.array(profile, float)
    As = np.linspace(a0, a1, seg); V = []
    for s, r in P:
        y, z = axf
        for a in As: V.append((-s, y + r * math.cos(a), z + r * math.sin(a)))
    return mesh(name, V, grid_faces(len(P), seg), material, parent, explode=explode)

def blades(name, s, axf, r0, r1, n, chord, stagger, material, parent=None, thick=0.006, phase=0.0):
    """Венец лопаток (компрессор, турбина): n плоских лопаток с углом установки stagger."""
    y0, z0 = axf; c = np.array([-s, y0, z0]); V = []; F = []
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

def annulus_x(name, s, axf, r0, r1, thick, material, parent=None, seg=40):
    """Плоское кольцо поперёк оси X (фланец)."""
    y0, z0 = axf; V = []; F = []
    for ds in (-thick / 2, thick / 2):
        for r in (r0, r1):
            for a in np.linspace(0, 2 * PI, seg, endpoint=False): V.append((-(s + ds), y0 + r * math.cos(a), z0 + r * math.sin(a)))
    q = lambda k, j: k * seg + j % seg
    for j in range(seg):
        F += [(q(0, j), q(1, j), q(1, j + 1), q(0, j + 1)), (q(2, j), q(2, j + 1), q(3, j + 1), q(3, j)),
              (q(1, j), q(3, j), q(3, j + 1), q(1, j + 1)), (q(0, j), q(0, j + 1), q(2, j + 1), q(2, j))]
    return mesh(name, V, F, material, parent, smooth=False)

def discs(name, items, material, parent=None, seg=10):
    """Плоские круги: items=[(центр, нормаль, радиус)] (шкалы приборов, иллюминаторы)."""
    V = []; F = []
    for c, nrm, r in items:
        c = np.array(c, float); n = np.array(nrm, float); n /= np.linalg.norm(n)
        a = np.array([0, 0, 1.0]) if abs(n[2]) < 0.9 else np.array([1.0, 0, 0]); u = np.cross(n, a); u /= np.linalg.norm(u); v = np.cross(n, u)
        b = len(V); V += [tuple(c + r * (math.cos(t) * u + math.sin(t) * v)) for t in np.linspace(0, 2 * PI, seg, endpoint=False)]
        F.append(tuple(range(b, b + seg)))
    return mesh(name, V, F, material, parent, smooth=False)

def loft_blade(name, c0, u, v, ax, prof, material, parent=None):
    """Лопасть винта: сечения [(r, хорда, толщина, угол установки)] по радиусу u; v — по хорде в плоскости вращения, ax — ось винта."""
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

def bez(p0, p1, p2, n=8):
    p0, p1, p2 = map(np.array, (p0, p1, p2))
    return [(1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2 for t in np.linspace(0, 1, n)]

def strip_mesh(name, rows, material, parent=None, smooth=True, explode=None):
    """Поверхность по рядам точек одинаковой длины."""
    n = len(rows); m = len(rows[0]); V = [tuple(map(float, p)) for r in rows for p in r]
    return mesh(name, V, grid_faces(n, m), material, parent, smooth=smooth, explode=explode)

# ---------------------------------------------------------------- фюзеляж (s, ширина, верх, низ)
RAW = [(0.05, 0.30, 2.95, 2.55), (0.5, 1.45, 3.45, 2.12), (1.0, 2.08, 3.85, 1.87), (1.5, 2.50, 4.15, 1.78), (2.0, 2.86, 4.45, 1.73),
       (2.5, 3.14, 4.70, 1.71), (3.0, 3.35, 4.88, 1.70), (3.5, 3.45, 5.02, 1.70), (4.0, 3.51, 5.12, 1.70), (4.6, 3.56, 5.20, 1.70),
       (6.0, 3.56, 5.22, 1.70), (26.0, 3.56, 5.22, 1.70), (27.0, 3.49, 5.21, 1.76), (28.0, 3.35, 5.18, 1.87), (29.0, 3.14, 5.12, 2.00),
       (30.0, 2.86, 5.05, 2.16), (31.0, 2.43, 4.97, 2.35), (32.0, 2.05, 4.86, 2.55), (33.0, 1.62, 4.73, 2.82), (34.0, 1.18, 4.57, 3.13),
       (35.0, 0.70, 4.38, 3.45), (35.5, 0.42, 4.24, 3.66), (35.85, 0.12, 4.05, 3.90)]
B = Body([(s, w, t - b, (t + b) / 2) for s, w, t, b in RAW], p=2.04)
ZC = B.sec(15)[2]; ZFL = 2.9
SPLIT = 29.5

def th_at(s, z, side=1):
    """Угол точки обшивки фюзеляжа на высоте z (левый борт side=+1, правый −1)."""
    lo, hi = -PI / 2 + 1e-4, PI / 2 - 1e-4
    for _ in range(36):
        m = (lo + hi) / 2
        if B.pt(s, m)[2] < z: lo = m
        else: hi = m
    return m if side > 0 else PI - m

def outward(s, th):
    p = np.array(B.pt(s, th)); v = p - np.array([-s, 0, B.sec(s)[2]]); v[0] = 0
    return v / max(np.linalg.norm(v), 1e-6)

FR_S = [round(x, 2) for x in np.arange(0.6, 35.6, 0.5)]
STRONG_AT = (4.6, 8.6, 9.1, 13.6, 16.1, 19.6, 23.6, 24.1, SPLIT, 32.1, 34.1)
STRONG = {s for s in FR_S if any(abs(s - a) < 0.26 for a in STRONG_AT)}
g_fus = group('01 • Фюзеляж: носовая и средняя часть', (0.8, 0, 0.8))
g_tail = group('02 • Хвостовая часть фюзеляжа', (-3.0, 0, 0.8))
f1 = group('Шпангоуты носовой и средней части', (0, 0, 0.45), g_fus); f2 = group('Стрингеры фюзеляжа', (0, 0, -0.35), g_fus)
f3 = group('Шпангоуты хвостовой части', (0, 0, 0.35), g_tail); f4 = group('Стрингеры хвостовой части', (0, 0, -0.35), g_tail)
for i, s in enumerate(FR_S):
    par = f3 if s > SPLIT else f1
    strong = s in STRONG
    B.ring(f'Шпангоут {i+1}' + (' усиленный' if strong else ''), s, 0.13 if strong else 0.07, 0.04 if strong else 0.022, STL if strong else FR,
           seg=48 if strong else 40, parent=par, solid_inner=abs(s - SPLIT) < 0.26)
for k in range(28):
    th = 2 * PI * k / 28
    B.stringer('Стрингер', th, 0.6, SPLIT - 0.03, FR, parent=f2, h=0.04, ns=24)
    B.stringer('Стрингер', th, SPLIT + 0.05, 35.4, FR, parent=f4, h=0.035, ns=16)
# окантовки дверных и аварийных проёмов: усиленные рамы
WINS = [5.66, 6.66, 7.86, 11.83, 13.03, 14.19, 15.31, 16.33, 17.14, 18.49, 19.46, 20.42, 21.43, 25.0, 25.83, 26.8]
EXITS = (15.31, 16.33)
ZWIN = 3.90
DOORS = [(8.9, 0.42, 1, 'Передняя входная дверь'), (24.0, 0.42, 1, 'Задняя входная дверь'), (23.45, 0.36, -1, 'Служебная дверь')]
fr_items = []
for sd, sw, sg, nm in DOORS:
    tA, tB = th_at(sd, ZFL + 0.05, sg), th_at(sd, ZFL + 1.85, sg)
    for ss in (sd - sw - 0.05, sd + sw + 0.05):
        p = np.array(B.pt(ss, tA, 0.06)); q = np.array(B.pt(ss, tB, 0.06)); fr_items.append(((p + q) / 2, q - p, (1, 0, 0), (np.linalg.norm(q - p), 0.06, 0.1)))
    for tt in (tA, tB):
        p = np.array(B.pt(sd - sw - 0.05, tt, 0.06)); q = np.array(B.pt(sd + sw + 0.05, tt, 0.06)); fr_items.append(((p + q) / 2, q - p, outward(sd, tt), (np.linalg.norm(q - p), 0.06, 0.1)))
oboxes('Окантовки дверных проёмов', fr_items, STL, parent=f1)
gfl = group('Пол и балки пола', (0, 0, -0.6), g_fus)
fl_items = []
for s in FR_S:
    if 1.2 < s < SPLIT:
        w, h, zc = B.sec(s); a, b = w / 2, h / 2
        half = a * max(1 - ((zc - ZFL) / b) ** 2, 0.05) ** 0.5
        fl_items.append(((-s, 0, ZFL - 0.08), (0.05, 2 * half - 0.06, 0.14)))
        fl_items += [((-s, sg * half * 0.55, ZFL - 0.45), (0.04, 0.04, 0.62)) for sg in (1, -1)]
boxes('Поперечные балки пола и стойки', fl_items, FR, parent=gfl)
for yy in (-1.1, -0.35, 0.35, 1.1):
    box('Продольная балка пола', (-15.2, yy, ZFL - 0.02), (28.0, 0.04, 0.06), FR, parent=gfl)
HS.append(('Фюзеляж', B.pt(22.3, math.radians(40)), 'Фюзеляж — полумонокок круглого сечения диаметром около 3,5 м: шпангоуты, 28 стрингеров и работающая обшивка. Герметичен от кабины экипажа до задней гермостенки; проёмы дверей окантованы усиленными рамами.'))

# ---------------------------------------------------------------- кабина экипажа
g_cab = group('03 • Кабина экипажа', (1.4, 0, 1.4))
ZCF = ZFL - 0.15
plate('Пол кабины экипажа', [(-1.3, 0.85, ZCF), (-4.6, 1.6, ZCF), (-4.6, -1.6, ZCF), (-1.3, -0.85, ZCF)], 0.03, CAB, parent=g_cab)
gp_ = group('Приборная доска и пульты', (0.4, 0, 0.3), g_cab)
SPN = 2.28
pn = [((-SPN, 0, ZCF + 1.02), (0.06, 1.7, 0.5))]
boxes('Приборная доска', pn, BLK, parent=gp_)
oboxes('Козырёк приборной доски', [((-SPN + 0.07, 0, ZCF + 1.3), (1, 0, -0.25), (0, 1, 0), (0.22, 1.72, 0.03))], CAB, parent=gp_)
dials = []; rims = []
for yy in (0.5, -0.5):
    for r_ in range(2):
        for c_ in range(4):
            c = (-SPN - 0.035, yy + (c_ - 1.5) * 0.13, ZCF + 0.88 + r_ * 0.2)
            dials.append((c, (-1, 0, 0), 0.045)); rims.append(((c[0] + 0.012, c[1], c[2]), (c[0] - 0.006, c[1], c[2]), 0.052))
for r_ in range(3):
    for c_ in range(4):
        c = (-SPN - 0.035, (c_ - 1.5) * 0.085, ZCF + 0.82 + r_ * 0.14)
        dials.append((c, (-1, 0, 0), 0.032)); rims.append(((c[0] + 0.012, c[1], c[2]), (c[0] - 0.006, c[1], c[2]), 0.037))
discs('Шкалы пилотажно-навигационных приборов и приборов контроля двигателей', dials, DIAL, parent=gp_, seg=12)
cyls('Ободки приборов', rims, BLK, seg=10, parent=gp_)
# центральный пульт с рычагами управления двигателями
box('Центральный пульт', (-2.75, 0, ZCF + 0.42), (0.75, 0.36, 0.5), BLK, parent=gp_)
oboxes('Наклонная панель пульта', [((-2.62, 0, ZCF + 0.7), (1, 0, 0.45), (0, 1, 0), (0.5, 0.36, 0.04))], CAB, parent=gp_)
lev = []; knobs = []
for k in range(4):
    yy = (k - 1.5) * 0.06; p = (-2.62, yy, ZCF + 0.72); q = (-2.52, yy, ZCF + 0.95)
    lev.append((p, q, 0.009)); knobs.append((q, (q[0] - 0.02, q[1], q[2] + 0.03), 0.022))
cyls('Рычаги управления двигателями', lev, CHROME, seg=6, parent=gp_)
cyls('Рукоятки РУД', knobs, KNOB, seg=8, parent=gp_)
cyls('Рычаги останова и флюгирования', [((-2.88, yy, ZCF + 0.68), (-2.83, yy, ZCF + 0.82), 0.007) for yy in (-0.13, -0.09, 0.09, 0.13)], KNOB, seg=6, parent=gp_)
box('Верхний электрощиток', (-2.9, 0, ZCF + 1.86), (0.8, 0.55, 0.06), BLK, parent=gp_)
discs('Переключатели верхнего щитка', [((-2.65 - 0.12 * i, (j - 2) * 0.1, ZCF + 1.825), (0, 0, -1), 0.018) for i in range(5) for j in range(5)], DIAL, parent=gp_, seg=6)
boxes('Боковые пульты', [((-2.85, sg * 1.18, ZCF + 0.55), (0.9, 0.22, 0.14)) for sg in (1, -1)], BLK, parent=gp_)
gpl = group('Кресла и штурвалы лётчиков', (0, 0, 0.6), g_cab)
for yy in (0.5, -0.5):
    sgn = 1 if yy > 0 else -1
    boxes('Кресло лётчика', [((-3.12, yy, ZCF + 0.22), (0.3, 0.3, 0.36)), ((-3.1, yy, ZCF + 0.45), (0.5, 0.5, 0.1)),
                             ((-3.1, yy + 0.27, ZCF + 0.62), (0.4, 0.05, 0.05)), ((-3.1, yy - 0.27, ZCF + 0.62), (0.4, 0.05, 0.05))], SEAT, parent=gpl)
    oboxes('Спинка кресла лётчика', [((-3.38, yy, ZCF + 0.88), (0.15, 0, 1), (0, 1, 0), (0.75, 0.5, 0.09)), ((-3.36, yy, ZCF + 0.48), (1, 0, 0), (0, 1, 0), (0.42, 0.46, 0.06))], LEATH, parent=gpl)
    box('Подголовник', (-3.48, yy, ZCF + 1.35), (0.07, 0.3, 0.2), LEATH, parent=gpl)
    tube('Штурвальная колонка', [(-2.74, yy, ZCF + 0.02), (-2.7, yy, ZCF + 0.5), (-2.64, yy, ZCF + 0.82)], 0.03, BLK, seg=10, parent=gpl)
    yk = [(-2.6, yy + d * 0.19, ZCF + 0.86 + e) for d, e in ((-1, -0.06), (-0.95, 0.04), (-0.55, 0.08), (0, 0.06), (0.55, 0.08), (0.95, 0.04), (1, -0.06))]
    tube('Штурвал', yk, 0.016, BLK, seg=8, parent=gpl, smooth_n=3)
    cyl('Ступица штурвала', (-2.64, yy, ZCF + 0.86), (-2.58, yy, ZCF + 0.86), 0.05, CHROME, seg=12, parent=gpl)
    oboxes('Педали ножного управления', [((-2.42, yy + d * 0.14, ZCF + 0.18), (0.3, 0, 1), (0, 1, 0), (0.24, 0.08, 0.03)) for d in (-1, 1)], CHROME, parent=gpl)
    cyls('Тяги педалей', [((-2.5, yy + d * 0.14, ZCF + 0.06), (-2.42, yy + d * 0.14, ZCF + 0.2), 0.012) for d in (-1, 1)], STL, parent=gpl)
gnv = group('Рабочие места штурмана, бортинженера и радиста', (0, 0, 0.9), g_cab)
boxes('Кресла штурмана, бортинженера и радиста', [((-3.95, y_, ZCF + 0.42), (0.45, 0.45, 0.1)) for y_ in (1.05, 0, -1.05)] +
      [((-4.18, y_, ZCF + 0.72), (0.07, 0.45, 0.55)) for y_ in (1.05, 0, -1.05)] + [((-3.95, y_, ZCF + 0.2), (0.12, 0.12, 0.4)) for y_ in (1.05, 0, -1.05)], LEATH, parent=gnv)
boxes('Стол штурмана', [((-3.95, 1.42, ZCF + 0.78), (0.85, 0.36, 0.04))], CAB, parent=gnv)
boxes('Приборы штурмана', [((-3.95, 1.36, ZCF + 1.15), (0.85, 0.1, 0.6))], BLK, parent=gnv)
box('Пульт бортинженера', (-3.55, 0, ZCF + 0.75), (0.15, 0.75, 0.75), BLK, parent=gnv)
discs('Приборы бортинженера', [((-3.465, (j - 2) * 0.13, ZCF + 0.55 + i * 0.13), (1, 0, 0), 0.04) for i in range(4) for j in range(5)], DIAL, parent=gnv, seg=10)
boxes('Радиостанции', [((-3.95, -1.45, ZCF + 0.9), (0.8, 0.3, 0.8)), ((-4.35, -1.3, ZCF + 0.5), (0.3, 0.5, 1.0))], BLK, parent=gnv)
discs('Шкалы радиостанций', [((-3.95 + (j - 1) * 0.22, -1.295, ZCF + 0.75 + i * 0.25), (0, 1, 0), 0.035) for i in range(2) for j in range(3)], DIAL, parent=gnv, seg=10)
# антенна радиолокатора в носовом обтекателе
cyl('Антенна радиолокатора', (-0.55, 0, 2.72), (-0.6, 0, 2.72), 0.42, BLK, seg=24, parent=g_cab)
cyl('Привод антенны', (-0.6, 0, 2.72), (-1.0, 0, 2.72), 0.08, STL, parent=g_cab)
box('Блок радиолокатора', (-1.25, 0, 2.6), (0.45, 0.5, 0.35), UNIT, parent=g_cab)
# остекление: четыре лобовых стекла и боковые форточки с переплётами
WS_TH = [PI / 2 - 0.62, PI / 2 - 0.31, PI / 2, PI / 2 + 0.31, PI / 2 + 0.62]
for a0, a1 in zip(WS_TH[:-1], WS_TH[1:]):
    B.patch('Лобовое стекло', 1.74, 2.18, a0 + 0.02, a1 - 0.02, WIN, parent=g_cab, inset=-0.012, ns=4, nt=6)
for sg in (1, -1):
    for c0, c1 in ((2.22, 2.58), (2.64, 3.0)):
        B.patch('Боковая форточка кабины', c0, c1, PI / 2 - sg * 0.72 - 0.2, PI / 2 - sg * 0.72 + 0.2, WIN, parent=g_cab, inset=-0.012, ns=4, nt=6)
    B.patch('Нижнее окно штурмана', 1.55, 1.95, th_at(1.75, 3.35, sg) - 0.12, th_at(1.75, 3.35, sg) + 0.12, WIN, parent=g_cab, inset=-0.012, ns=3, nt=4)
fi = []
for tt in WS_TH:
    p = np.array(B.pt(1.72, tt, -0.018)); q = np.array(B.pt(2.2, tt, -0.018)); fi.append(((p + q) / 2, q - p, outward(1.95, tt), (np.linalg.norm(q - p), 0.05, 0.02)))
for sg in (1, -1):
    for ss in (2.2, 2.61, 3.02):
        t0_, t1_ = PI / 2 - sg * 0.72 - 0.22, PI / 2 - sg * 0.72 + 0.22
        p = np.array(B.pt(ss, t0_, -0.018)); q = np.array(B.pt(ss, t1_, -0.018)); fi.append(((p + q) / 2, q - p, (1, 0, 0), (np.linalg.norm(q - p), 0.05, 0.02)))
oboxes('Переплёты остекления кабины', fi, FRAME, parent=g_cab)
HS.append(('Кабина экипажа', (-2.9, 0, ZCF + 1.45), 'Экипаж пять человек: два лётчика со штурвалами на колонках, штурман у левого борта, бортинженер и радист. На центральном пульте — четыре рычага управления двигателями, в носовом обтекателе — антенна радиолокатора.'))

# ---------------------------------------------------------------- салоны
g_sal = group('04 • Пассажирские салоны', (0, 0, 2.4))
plate('Пол салонов', [(-4.6, 1.62, ZFL), (-SPLIT + 0.1, 1.62, ZFL), (-SPLIT + 0.1, -1.62, ZFL), (-4.6, -1.62, ZFL)], 0.03, FLOOR, parent=g_sal)
seats = []; backs = []; arms = []; covers = []
def seat(s, yy):
    seats.append(((-s, yy, ZFL + 0.42), (0.46, 0.44, 0.12)))
    seats.append(((-s + 0.05, yy, ZFL + 0.18), (0.3, 0.36, 0.06)))
    backs.append(((-s - 0.26, yy, ZFL + 0.78), (0.09, 0.44, 0.66)))
    covers.append(((-s - 0.245, yy, ZFL + 1.02), (0.1, 0.34, 0.16)))
    arms.append(((-s - 0.02, yy - 0.235, ZFL + 0.58), (0.42, 0.04, 0.04)))
Y6 = (-1.3, -0.83, -0.36, 0.36, 0.83, 1.3)
for k in range(4):                      # передний салон: 5 в ряд
    for yy in (-1.3, -0.83, 0.36, 0.83, 1.3): seat(5.2 + 0.85 * k, yy)
for k in range(11):                     # средний салон: 6 в ряд
    for yy in Y6: seat(11.4 + 0.88 * k, yy)
for k in range(3):                      # задний салон
    for yy in Y6: seat(24.9 + 0.85 * k, yy)
NSEAT = 4 * 5 + 11 * 6 + 3 * 6
boxes('Кресла пассажиров', seats, SEATM, parent=g_sal)
boxes('Спинки кресел', backs, SEATM, parent=g_sal)
boxes('Чехлы подголовников', covers, COVER, parent=g_sal)
boxes('Подлокотники', arms, ARMR, parent=g_sal)
for s, nm in ((4.6, 'Перегородка кабины экипажа'), (8.6, 'Перегородка переднего салона'), (10.9, 'Перегородка среднего салона'),
              (22.0, 'Задняя перегородка среднего салона'), (24.5, 'Перегородка заднего салона')):
    B.ring(nm, s, 1.8, 0.04, PART, seg=40, parent=g_sal)
boxes('Багажные полки', [((-16.5, sg * 1.2, ZC + 0.95), (23.0, 0.3, 0.05)) for sg in (1, -1)], PART, parent=g_sal)
boxes('Гардеробы, буфет и туалеты', [((-9.75, -0.85, ZFL + 0.85), (1.6, 0.9, 1.7)), ((-9.75, 0.95, ZFL + 0.85), (1.0, 0.7, 1.7)),
                                    ((-23.2, -0.9, ZFL + 0.85), (1.4, 0.8, 1.7)), ((-28.2, 0.85, ZFL + 0.8), (1.4, 0.9, 1.6)),
                                    ((-28.2, -0.85, ZFL + 0.8), (1.4, 0.9, 1.6))], PART, parent=g_sal)
boxes('Багажные отсеки под полом', [((-8.6, 0, ZFL - 0.6), (7.0, 2.2, 0.75)), ((-24.0, 0, ZFL - 0.55), (7.5, 2.2, 0.7))], PART, parent=g_sal)
HS.append(('Пассажирские салоны', (-16.0, 0, ZFL + 1.3), f'Три салона, всего {NSEAT} кресла: в переднем по пять в ряд, в среднем и заднем по шесть. Между салонами гардеробы, буфет и туалеты, под полом — два багажных отсека.'))

# ---------------------------------------------------------------- крыло
def wz(y): return 2.15 + max(y - 1.78, 0.0) * 0.035
def wst(y, le, te, t): return (y, le, te - le, wz(y), t)
WING = [wst(1.78, 13.75, 19.67, 0.17), wst(9.2, 14.55, 18.6, 0.15), wst(18.3, 15.5, 17.3, 0.12), wst(18.71, 15.75, 17.15, 0.10)]
XH = 0.72
ENGS = [(4.55, 10.1, 2.85, 'внутренний', 0.64), (9.2, 11.4, 3.0, 'внешний', 0.60)]   # y оси, плоскость винта s, z оси, имя, полуширина гондолы у крыла
NW = {nm: (ye, wn) for ye, sp, ze, nm, wn in ENGS}
FLAPS = [(1.95, 4.55 - 0.64 - 0.12), (4.55 + 0.64 + 0.12, 9.2 - 0.6 - 0.12), (9.2 + 0.6 + 0.12, 12.2)]; AIL = (12.4, 18.2)
WS = {}
for side, nm in ((1, 'левое'), (-1, 'правое')):
    W = Surf(WING, side=side); WS[side] = W
    g = group(f'0{5 if side > 0 else 6} • Крыло {nm}', (0, side * 3.2, 0.6))
    gs = group('Кессон: лонжероны, нервюры, стрингеры', (0, 0, 0), g)
    W.spar('Передний лонжерон', 0.15, 1.8, 18.4, STL, flange=0.1, parent=gs)
    W.spar('Задний лонжерон', 0.62, 1.8, 18.4, STL, flange=0.09, parent=gs)
    for u in np.arange(2.2, 18.4, 0.6): W.rib('Нервюра', float(u), 0.02, 0.70, FR, parent=gs, nx=10)
    for ye, *_r in ENGS:
        for d in (-0.62, 0.62): W.rib('Усиленная нервюра мотогондолы', ye + d, 0.0, 0.70, STL, thick=0.04, parent=gs, nx=10)
    for xc in (0.28, 0.4, 0.52):
        for face in (1, -1):
            V = []; Fq = []; us = np.linspace(1.9, 17.8, 12); c_ = W.st(9)[1]; dx = 0.008 / c_
            for u in us: V += [W.pt(u, xc - dx, face, 0.004), W.pt(u, xc + dx, face, 0.004), W.pt(u, xc + dx, face, 0.024), W.pt(u, xc - dx, face, 0.024)]
            for i in range(len(us) - 1):
                for k in range(4): a = i * 4 + k; b2 = i * 4 + (k + 1) % 4; Fq.append((a, b2, b2 + 4, a + 4))
            mesh('Стрингер крыла', V, Fq, FR, gs, smooth=False)
    gm = group('Закрылки и элерон', (-0.6, side * 0.5, 0), g)
    for a, b in FLAPS:
        W.solid('Щелевой закрылок', a, b, XH + 0.01, 0.995, METAL[2], parent=gm, nx=12)
        for u in np.linspace(a + 0.3, b - 0.3, max(2, int((b - a) / 1.6) + 1)):
            p = np.array(W.pt(u, 0.66, -1)); q = np.array(W.pt(u, 0.93, -1))
            oboxes('Рельс закрылка с обтекателем', [((p + q) / 2 + np.array([0, 0, -0.07]), q - p, (0, 1, 0), (np.linalg.norm(q - p) + 0.1, 0.07, 0.1))], METAL[1], parent=gm)
    W.solid('Элерон', AIL[0], AIL[1] - 1.4, XH + 0.01, 0.995, METAL[2], parent=gm, nx=12)
    W.solid('Элерон (часть у триммера)', AIL[1] - 1.4, AIL[1], XH + 0.01, 0.9, METAL[2], parent=gm, nx=10)
    W.solid('Триммер элерона', AIL[1] - 1.38, AIL[1] - 0.02, 0.905, 0.995, METAL[0], parent=gm, nx=5)
    gk = group('Мягкие топливные баки', (0, 0, -0.5), g)
    Wk = Surf([(u, le, c, z, t * 0.8) for (u, le, c, z, t) in WING], side=side)
    for a, b in ((2.0, 3.8), (5.3, 8.5), (9.9, 13.5), (13.7, 16.5)):
        Wk.solid('Мягкий бак', a, b, 0.18, 0.6, TANK, parent=gk, nu=4, nx=10)
    # законцовка с аэронавигационным огнём
    tp = np.array(W.pt(18.71, 0.25, 1)); tq = np.array(W.pt(18.71, 0.25, -1))
    cyl('Аэронавигационный огонь', tuple((tp + tq) / 2), tuple((tp + tq) / 2 + np.array([0.1, side * 0.05, 0])), 0.045, NAVR if side > 0 else NAVG, seg=10, parent=g)
gc = group('Центроплан в фюзеляже', (0, 0, -0.8), g_fus)
for sd in (1, -1):
    Wc = Surf([(0.0, 13.75, 5.92, 2.15, 0.17), (1.78, 13.75, 5.92, 2.15, 0.17)], side=sd)
    for xc in (0.15, 0.62): Wc.spar('Лонжерон центроплана', xc, 0.0, 1.78, STL, flange=0.1, parent=gc)
    for u in (0.4, 1.1): Wc.rib('Нервюра центроплана', u, 0.02, 0.70, FR, parent=gc, nx=10)
HS.append(('Крыло', WS[1].pt(15.0, 0.4, 1), 'Прямое крыло низкоплана с двухлонжеронным кессоном; центроплан проходит под полом салона. Топливо — в мягких баках между лонжеронами. На задней кромке щелевые закрылки в три секции на каждой половине (их разрезают мотогондолы) и элероны с триммерами. Стык с фюзеляжем закрыт зализом: сверху галтель, снизу обтекатель центроплана.'))

# ---------------------------------------------------------------- мотогондолы: форма по чертежу, крыло проходит под капотом, а не сквозь него
def smooth_tab(pts, n=60):
    T = spline(pts, n); return lambda s: float(np.interp(s, T[:, 0], T[:, 1]))

class Nacelle(Body):
    """Мотогондола: верхняя часть (двигатель, выхлопная труба над крылом) и нижняя (маслорадиатор, ниша шасси).
    Боковые кромки обеих частей лежат на обшивке крыла, поэтому крыло не проходит сквозь капоты."""
    def __init__(self, side, ye, sp, ze, wn, top, bot, afoot, atop, s_end, p=2.3):
        self.side = side; self.yc = side * ye; self.ye = ye; self.ze = ze; self.wn = wn; self.p = p
        self.top = smooth_tab(top); self.bot = smooth_tab(bot); self.af = smooth_tab(afoot); self.at = smooth_tab(atop)
        self.s0 = sp + 0.12; self.s1 = s_end; self.W = WS[side]
    def sec(self, s): return [2 * self.wn, 1.0, self.ze]
    def foot_z(self, s, ylocal, upper):
        u = abs(self.yc + ylocal); le, c, off, t = self.W.st(u)
        if s <= le:
            k = min(max((s - self.s0) / max(le - self.s0, 0.1), 0.0), 1.0); k = k * k * (3 - 2 * k)
            return self.ze + (off - self.ze) * k
        if s >= le + c:
            return off
        return self.W.pt(u, (s - le) / c, 1 if upper else -1)[2]
    def pt(self, s, th, inset=0.0):
        c, si = math.cos(th), math.sin(th); q = 2 / self.p
        upper = si >= 0
        ky = abs(si) ** 1.5
        a = self.af(s) + (self.at(s) - self.af(s)) * ky if upper else self.af(s)
        a = max(a - inset, 0.01)
        y = a * math.copysign(abs(c) ** q, c)
        zf = self.foot_z(s, self.wn if c >= 0 else -self.wn, upper)
        zr = self.foot_z(s, -self.wn if c >= 0 else self.wn, upper)
        w8 = (1 + abs(c)) / 2; zs = zf * w8 + zr * (1 - w8)
        if upper: z = zs + max(self.top(s) - zs - inset, 0.005) * abs(si) ** q
        else: z = zs - max(zs - self.bot(s) - inset, 0.005) * abs(si) ** q
        return (-s, self.yc + y, z)

NACS = {}
for side in (1, -1):
    for ye, sp, ze, nm2, wn in ENGS:
        W = WS[side]; le, c, off, t = W.st(ye); te = le + c; zte = off; se = te + 0.42
        if nm2 == 'внутренний':
            top = [(sp + 0.12, ze + 0.44), (sp + 0.5, ze + 0.56), (sp + 1.4, ze + 0.62), (15.6, ze + 0.62), (17.6, ze + 0.38), (se, zte + 0.74)]
            bot = [(sp + 0.12, ze - 0.44), (sp + 0.5, ze - 0.58), (sp + 1.4, ze - 0.7), (13.3, 1.62), (14.4, 1.36), (17.4, 1.34), (te - 0.2, 1.75), (se, zte - 0.04)]
            af = [(sp + 0.12, 0.44), (sp + 0.5, 0.56), (sp + 1.4, wn), (te, wn), (se, 0.40)]
            at = [(sp + 0.12, 0.44), (sp + 0.5, 0.56), (sp + 1.4, wn), (15.6, wn - 0.02), (se, 0.34)]
        else:
            top = [(sp + 0.12, ze + 0.42), (sp + 0.5, ze + 0.53), (sp + 1.4, ze + 0.58), (15.3, ze + 0.58), (17.0, ze + 0.38), (se, zte + 0.72)]
            bot = [(sp + 0.12, ze - 0.42), (sp + 0.5, ze - 0.55), (sp + 1.4, ze - 0.64), (14.6, 2.02), (16.8, 2.0), (se, zte - 0.04)]
            af = [(sp + 0.12, 0.42), (sp + 0.5, 0.53), (sp + 1.4, wn), (te, wn), (se, 0.38)]
            at = [(sp + 0.12, 0.42), (sp + 0.5, 0.53), (sp + 1.4, wn), (15.3, wn - 0.02), (se, 0.33)]
        NACS[(side, nm2)] = Nacelle(side, ye, sp, ze, wn, top, bot, af, at, se)
BAY = (14.25, 17.75); BAYA = 0.95

# ---------------------------------------------------------------- двигатели АИ-20 и винты АВ-68
g_eng = group('08 • Двигатели АИ-20 и винты', (2.0, 0, 0))
def ai20(ge, side, ye, sp, ze, nm2, Nc):
    ax = (side * ye, ze); y0 = side * ye
    s0 = sp + 0.12
    gr = group('Редуктор и входной корпус', (0.5, 0, 0), ge)
    revolve('Корпус редуктора', [(sp + 0.06, 0.13), (sp + 0.16, 0.27), (sp + 0.38, 0.35), (sp + 0.62, 0.36), (sp + 0.8, 0.31), (sp + 0.92, 0.25)], ax, ALU, seg=32, parent=gr)
    for s in (sp + 0.3, sp + 0.55):
        annulus_x('Ребро корпуса редуктора', s, ax, 0.33, 0.375, 0.025, ALU, parent=gr, seg=32)
    cyl('Вал винта', (-(sp - 0.2), y0, ze), (-(sp + 0.1), y0, ze), 0.1, STL, seg=16, parent=gr)
    shell('Наружная стенка канала воздухозаборника', [(s0, 0.47), (sp + 0.45, 0.47), (sp + 0.8, 0.43), (sp + 1.0, 0.37)], ax, DARK, 0, 2 * PI, seg=36, parent=gr)
    vane_items = []
    for k in range(8):
        a = 2 * PI * k / 8 + PI / 8
        vane_items.append(((-(sp + 0.82), y0 + 0.3 * math.cos(a), ze + 0.3 * math.sin(a)), (0, math.cos(a), math.sin(a)), (1, 0, 0), (0.13, 0.12, 0.03)))
    oboxes('Стойки входного корпуса', vane_items, ALU, parent=gr)
    # агрегаты на редукторе: генераторы, стартер-генератор, насос регулятора винта
    units = []
    for a, r_, L, rr in ((math.radians(215), 0.36, 0.42, 0.085), (math.radians(325), 0.36, 0.42, 0.085), (math.radians(270), 0.35, 0.36, 0.07), (math.radians(90), 0.36, 0.3, 0.06)):
        p = (-(sp + 0.62), y0 + r_ * math.cos(a), ze + r_ * math.sin(a)); units.append((p, (p[0] - L, p[1], p[2]), rr))
    cyls('Генераторы, стартер и насос регулятора винта', units, UNIT, seg=12, parent=gr, smooth=True)
    gc_ = group('Компрессор', (0, 0, 0.5), ge)
    open0, open1 = (PI / 2 - 0.1, PI + 0.5) if side < 0 else (-0.5, PI / 2 + 0.1)
    shell('Корпус компрессора (вырез показывает ступени)', [(sp + 0.95, 0.375), (sp + 1.05, 0.36), (sp + 1.6, 0.34), (sp + 2.05, 0.325)], ax, ENG, open1, open0 + 2 * PI, seg=28, parent=gc_)
    for s in (sp + 0.96, sp + 1.5, sp + 2.04):
        annulus_x('Фланец корпуса компрессора', s, ax, 0.32, 0.4, 0.03, ENG, parent=gc_, seg=32)
    revolve('Барабан ротора компрессора', [(sp + 0.95, 0.14), (sp + 1.1, 0.19), (sp + 2.05, 0.23)], ax, STL, seg=20, parent=gc_)
    for k, s in enumerate(np.linspace(sp + 1.02, sp + 1.98, 10)):
        rt = 0.355 - 0.025 * k / 9; rh = 0.19 + 0.04 * k / 9
        blades('Ступень компрессора', float(s), ax, rh, rt, 18 + k, 0.055 - 0.002 * k, 0.75, FAN, parent=gc_, thick=0.004, phase=0.1 * k)
        if k % 2 == 0: blades('Направляющий аппарат', float(s) + 0.05, ax, rh + 0.01, rt, 20 + k, 0.03, -0.5, ENG, parent=gc_, thick=0.004)
    # нижняя коробка приводов и топливная автоматика
    boxes('Коробка приводов агрегатов', [((-(sp + 1.3), y0, ze - 0.42), (0.5, 0.22, 0.12))], UNIT, parent=gc_)
    cyls('Топливный насос и регулятор', [((-(sp + 1.15), y0 + 0.08, ze - 0.48), (-(sp + 1.4), y0 + 0.08, ze - 0.48), 0.06), ((-(sp + 1.45), y0 - 0.08, ze - 0.48), (-(sp + 1.7), y0 - 0.08, ze - 0.48), 0.055)], UNIT, seg=10, parent=gc_, smooth=True)
    shell('Маслобак', [(sp + 1.1, 0.42), (sp + 1.25, 0.47), (sp + 1.7, 0.47), (sp + 1.85, 0.42)], ax, UNIT, math.radians(55), math.radians(125), seg=10, parent=gc_)
    gk_ = group('Камера сгорания и турбина', (0, 0, 0.8), ge)
    shell('Кожух камеры сгорания (вырез показывает жаровые трубы)', [(sp + 2.05, 0.33), (sp + 2.15, 0.40), (sp + 2.6, 0.40), (sp + 2.75, 0.36)], ax, HOT, open1, open0 + 2 * PI, seg=28, parent=gk_)
    ft = []
    for k in range(10):
        a = 2 * PI * k / 10; p = lambda s: (-(s), y0 + 0.27 * math.cos(a), ze + 0.27 * math.sin(a))
        ft.append((p(sp + 2.14), p(sp + 2.66), 0.068))
    cyls('Жаровые трубы (10 шт.)', ft, HOT, seg=10, parent=gk_, smooth=True)
    cyls('Форсунки', [((-(sp + 2.08), y0 + 0.27 * math.cos(2 * PI * k / 10), ze + 0.27 * math.sin(2 * PI * k / 10)), (-(sp + 2.15), y0 + 0.27 * math.cos(2 * PI * k / 10), ze + 0.27 * math.sin(2 * PI * k / 10)), 0.02) for k in range(10)], CU, seg=6, parent=gk_)
    tube('Топливный коллектор', [(-(sp + 2.07), y0 + 0.36 * math.cos(a), ze + 0.36 * math.sin(a)) for a in np.linspace(0, 2 * PI, 25)], 0.012, CU, seg=6, parent=gk_, smooth_n=1)
    shell('Корпус турбины', [(sp + 2.75, 0.36), (sp + 2.85, 0.37), (sp + 3.1, 0.35)], ax, HOT, open1, open0 + 2 * PI, seg=28, parent=gk_)
    for k, s in enumerate((sp + 2.82, sp + 2.92, sp + 3.02)):
        blades('Ступень турбины', s, ax, 0.2, 0.345, 30, 0.045, 0.9, TURB, parent=gk_, thick=0.006, phase=0.05 * k)
    revolve('Диски турбины', [(sp + 2.78, 0.12), (sp + 2.8, 0.2), (sp + 3.04, 0.2), (sp + 3.06, 0.12)], ax, STL, seg=20, parent=gk_)
    revolve('Конус реактивного сопла', [(sp + 3.08, 0.2), (sp + 3.4, 0.12), (sp + 3.6, 0.02)], ax, HOT, seg=20, parent=gk_)
    # выхлопная труба: поднимается над кессоном крыла и выходит у задней кромки
    se = Nc.s1; zte = WS[side].st(ye)[2]
    zn = zte + (0.38 if nm2 == 'внутренний' else 0.38)
    path = [(-(sp + 3.1), y0, ze), (-(sp + 4.3), y0, ze + 0.13), (-16.6, y0, ze + 0.13 if nm2 == 'внутренний' else ze + 0.03), (-(se - 0.03), y0, zn)]
    rfun = lambda f: 0.3 - 0.1 * f
    tube('Выхлопная труба', path, rfun, HOT, seg=20, parent=gk_, smooth_n=8)
    annulus_x('Срез выхлопной трубы', se - 0.03, (y0, zn), 0.17, 0.205, 0.03, SOOT, parent=gk_, seg=24)
    discs('Канал выхлопной трубы', [((-(se - 0.06), y0, zn), (1, 0, 0), 0.19)], SOOT, parent=gk_, seg=20)
    # подмоторная рама и противопожарная перегородка
    gmr = group('Подмоторная рама', (0, 0, -0.4), ge)
    le = WS[side].st(ye)[0]; sfw = max(le - 0.25, sp + 3.3)
    rods = []
    for k in range(6):
        a = 2 * PI * k / 6 + PI / 6
        p = (-(sp + 1.98), y0 + 0.4 * math.cos(a), ze + 0.4 * math.sin(a))
        q = Nc.pt(sfw, a % (2 * PI), 0.08); q2 = Nc.pt(sfw, (a + 0.5) % (2 * PI), 0.08)
        rods += [(p, q, 0.022), (p, q2, 0.022)]
    cyls('Подкосы подмоторной рамы', rods, STL, seg=8, parent=gmr, smooth=True)
    annulus_x('Кольцо крепления двигателя', sp + 1.98, ax, 0.36, 0.42, 0.05, STL, parent=gmr, seg=32)
    ring = [Nc.pt(sfw, th, 0.03) for th in np.linspace(0, 2 * PI, 33)[:-1]]
    cen = np.mean(np.array(ring), 0); V = [tuple(cen)] + ring
    mesh('Противопожарная перегородка', V, [(0, 1 + k, 1 + (k + 1) % 32) for k in range(32)], STL, parent=gmr, smooth=False)
    # маслорадиатор под редуктором
    boxes('Маслорадиатор', [((-(sp + 0.75), y0, ze - 0.56), (0.42, 0.42, 0.2))], CU, parent=ge)
    tube('Маслопроводы', [(-(sp + 0.95), y0 + 0.15, ze - 0.5), (-(sp + 1.2), y0 + 0.2, ze - 0.42), (-(sp + 1.45), y0 + 0.26, ze - 0.3)], 0.02, CU, seg=6, parent=ge)
    tube('Маслопроводы', [(-(sp + 0.95), y0 - 0.15, ze - 0.5), (-(sp + 1.2), y0 - 0.2, ze - 0.42), (-(sp + 1.45), y0 - 0.26, ze - 0.3)], 0.02, CU, seg=6, parent=ge)

def prop(gp, side, ye, sp, ze):
    """Винт АВ-68: втулка с механизмом изменения шага, четыре лопасти диаметром 4,5 м."""
    y0 = side * ye; ax = (y0, ze); c0 = np.array([-(sp - 0.15), y0, ze]); axv = np.array([1.0, 0, 0])
    revolve('Втулка винта', [(sp - 0.45, 0.1), (sp - 0.38, 0.2), (sp - 0.05, 0.23), (sp + 0.05, 0.18)], ax, STL, seg=24, parent=gp, cap0=True)
    revolve('Цилиндр механизма изменения шага', [(sp - 0.8, 0.04), (sp - 0.74, 0.12), (sp - 0.48, 0.13), (sp - 0.42, 0.1)], ax, ALU, seg=20, parent=gp, cap0=True)
    cyl('Шток поршня', (-(sp - 0.42), y0, ze), (-(sp - 0.3), y0, ze), 0.05, CHROME, seg=12, parent=gp)
    rot = 0 if side > 0 else 15
    socks = []; cw = []; links = []
    for k in range(4):
        a = math.radians(45 + k * 90 + rot)
        u = np.array([0, math.cos(a), math.sin(a)]); v = np.array([0, -math.sin(a), math.cos(a)])
        socks.append((tuple(c0 + u * 0.15), tuple(c0 + u * 0.36), 0.095))
        cw.append((tuple(c0 + u * 0.3 + v * 0.1 - axv * 0.06), tuple(c0 + u * 0.3 + v * 0.18 - axv * 0.06), 0.04))
        links.append((tuple(c0 + u * 0.12 + axv * 0.3), tuple(c0 + u * 0.27 + v * 0.06 + axv * 0.05), 0.016))
        prof = [(0.34, 0.20, 0.32, 1.05), (0.55, 0.30, 0.17, 0.85), (0.9, 0.34, 0.11, 0.62), (1.4, 0.32, 0.075, 0.45), (1.8, 0.27, 0.06, 0.36), (2.02, 0.21, 0.055, 0.31)]
        loft_blade('Лопасть', c0, u, v * side, axv, prof, PROP, parent=gp)
        loft_blade('Окраска законцовки лопасти', c0, u, v * side, axv, [(2.02, 0.21, 0.056, 0.31), (2.18, 0.15, 0.052, 0.29), (2.25, 0.05, 0.05, 0.28)], TIPY, parent=gp)
    cyls('Стаканы лопастей', socks, STL, seg=14, parent=gp, smooth=True)
    cyls('Противовесы лопастей', cw, STL, seg=8, parent=gp, smooth=True)
    cyls('Тяги поворота лопастей', links, CHROME, seg=6, parent=gp)

for sg, nm in ((1, 'левый'), (-1, 'правый')):
    for ye, sp, ze, nm2, wn in ENGS:
        ge = group(f'Двигатель АИ-20 {nm} {nm2}', (0, sg * 0.4, 0.5), g_eng)
        ai20(ge, sg, ye, sp, ze, nm2, NACS[(sg, nm2)])
        prop(group('Воздушный винт АВ-68', (1.2, 0, 0), ge), sg, ye, sp, ze)
HS.append(('Двигатель АИ-20', (-11.9, -(4.55 + 0.68), 2.9), 'АИ-20 (ОКБ А. Г. Ивченко): впереди планетарный редуктор, за кольцевым воздухозаборником — 10-ступенчатый осевой компрессор, камера сгорания с 10 жаровыми трубами и трёхступенчатая турбина. Взлётная мощность около 4000 л. с.'))
HS.append(('Винт АВ-68', (-(10.1 - 0.5), 4.55, 2.85 + 0.9), 'Четырёхлопастный винт АВ-68 диаметром 4,5 м. Шаг меняет гидравлический механизм во втулке под коком; при отказе двигателя лопасти ставятся во флюгер.'))
HS.append(('Мотогондола и выхлоп', (-18.0, 4.55, 3.2), 'Мотогондола сидит на крыле: выхлопная труба поднимается над кессоном и выходит в верхней части гондолы у задней кромки. Во внутренних гондолах снизу — ниши основных опор шасси, под редуктором — совок маслорадиатора.'))

# ---------------------------------------------------------------- оперение
g_emp = group('07 • Оперение', (-3.0, 0, 1.8))
FIN = [(4.2, 28.3, 7.0, 0, 0.11), (5.3, 30.4, 4.65, 0, 0.11), (6.2, 31.2, 3.85, 0, 0.10), (8.2, 32.25, 2.65, 0, 0.09), (10.0, 33.3, 1.45, 0, 0.08), (10.17, 33.5, 1.2, 0, 0.07)]
F = Surf(FIN, vertical=True)
FK = Surf([(4.9, 26.3, 5.0, 0, 0.035), (5.25, 28.6, 2.6, 0, 0.06), (5.55, 29.9, 1.4, 0, 0.09)], vertical=True)
gk = group('Киль', (0, 0, 0.6), g_emp)
for xc in (0.2, 0.66): F.spar('Лонжерон киля', xc, 4.6, 9.9, STL, parent=gk)
for u in np.arange(5.0, 9.9, 0.45): F.rib('Нервюра киля', float(u), 0.03, 0.68, FR, parent=gk, nx=10)
grn = group('Руль направления', (-0.6, 0, 0), g_emp)
F.solid('Руль направления', 6.6, 9.95, 0.70, 0.995, WHITE[1], parent=grn, nx=12)
F.solid('Руль направления (часть у триммера)', 4.75, 6.6, 0.70, 0.9, WHITE[1], parent=grn, nx=10)
F.solid('Триммер руля направления', 4.9, 6.5, 0.905, 0.995, WHITE[0], parent=grn, nx=5)
gst = group('Стабилизатор и рули высоты', (0, 0, 0.5), g_emp)
def sz(y): return 3.95 + y * 0.052
STAB = [(0.6, 31.65, 3.7, sz(0.6), 0.11), (3.0, 32.09, 3.0, sz(3.0), 0.10), (5.75, 32.8, 1.9, sz(5.75), 0.09), (6.05, 33.1, 1.3, sz(6.05), 0.08)]
TS = {}
for side in (1, -1):
    S = Surf(STAB, side=side); TS[side] = S
    S.spar('Лонжерон стабилизатора', 0.22, 0.6, 5.8, STL, parent=gst); S.spar('Задний лонжерон', 0.64, 0.6, 5.8, FR, parent=gst)
    for u in np.arange(0.9, 5.8, 0.45): S.rib('Нервюра стабилизатора', float(u), 0.03, 0.62, FR, parent=gst, nx=10)
    S.solid('Руль высоты', 2.8, 5.8, 0.66, 0.995, METAL[2], parent=gst, nx=12)
    S.solid('Руль высоты (часть у триммера)', 0.8, 2.8, 0.66, 0.9, METAL[2], parent=gst, nx=10)
    S.solid('Триммер руля высоты', 0.95, 2.7, 0.905, 0.995, METAL[0], parent=gst, nx=5)
for sd in (1, -1):
    Sc = Surf([(0.0, 31.65, 3.7, 3.95, 0.11), (0.6, 31.65, 3.7, sz(0.6), 0.11)], side=sd)
    Sc.spar('Лонжерон стабилизатора в фюзеляже', 0.22, 0.0, 0.6, STL, parent=gst)
cyl('Хвостовой огонь', (-35.8, 0, 3.98), (-35.98, 0, 3.98), 0.05, LAMP, seg=10, parent=g_emp)
HS.append(('Оперение', F.pt(7.5, 0.4, 1), 'Обычное оперение: киль с форкилем и рулём направления, стабилизатор с поперечным V и рулями высоты. Каждая поверхность — два лонжерона и нервюры, на рулях — триммеры.'))

# ---------------------------------------------------------------- шасси
g_gear = group('10 • Шасси', (0, 0, -2.2))
gn = group('Передняя опора', (0.8, 0, 0), g_gear)
RN = 0.36; SNW = 3.32
PT = (-3.78, 0, 1.98); PL = (-3.5, 0, 0.98); PA = (-SNW, 0, RN + 0.04)
cyl('Траверса передней опоры', (PT[0], -0.28, PT[2]), (PT[0], 0.28, PT[2]), 0.05, STL, seg=12, parent=gn)
cyl('Цилиндр амортизатора', PT, PL, 0.085, GEAR, seg=16, parent=gn)
cyl('Шток амортизатора', PL, PA, 0.058, CHROME, seg=14, parent=gn)
cyl('Ось колёс', (PA[0], -0.33, PA[2] - 0.04), (PA[0], 0.33, PA[2] - 0.04), 0.04, GEAR, seg=10, parent=gn)
for yy in (-0.21, 0.21): wheel('Колесо передней опоры', (-SNW, yy, RN), RN, 0.22, TYRE, HUB, seg=28, parent=gn)
pm = np.array(PL) + np.array([0.0, 0, -0.18])
link('Шлиц-шарнир (верхнее звено)', np.array(PL) + np.array([-0.08, 0, 0.05]), pm + np.array([-0.2, 0, -0.12]), 0.05, 0.04, STL, parent=gn)
link('Шлиц-шарнир (нижнее звено)', pm + np.array([-0.2, 0, -0.12]), np.array(PA) + np.array([-0.07, 0, 0.12]), 0.05, 0.04, STL, parent=gn)
K = (-4.22, 0, 1.38)
link('Складной подкос: верхнее звено', (-4.75, 0, 1.86), K, 0.07, 0.06, GEAR, parent=gn)
link('Складной подкос: нижнее звено', K, (-3.62, 0, 1.45), 0.07, 0.06, GEAR, parent=gn)
cyl('Цилиндр уборки передней опоры', (-2.75, 0.14, 1.92), (-3.3, 0.14, 1.72), 0.045, STL, seg=12, parent=gn)
cyl('Шток цилиндра уборки', (-3.3, 0.14, 1.72), (-3.66, 0.14, 1.6), 0.022, CHROME, seg=8, parent=gn)
cyls('Цилиндры поворота колёс', [((-3.62, sg * 0.1, 1.2), (-3.4, sg * 0.14, 1.1), 0.025) for sg in (1, -1)], STL, seg=8, parent=gn)
cyl('Фара на передней опоре', (-3.52, 0, 1.25), (-3.42, 0, 1.22), 0.07, LAMP, seg=12, parent=gn)
for yy in (0.33, -0.33):
    plate('Створка ниши передней опоры', [(-2.45, yy, 1.73), (-4.4, yy, 1.73), (-4.4, yy * 1.12, 1.05), (-2.45, yy * 1.12, 1.05)], 0.02, METAL[0], normal=(0, 1, 0), parent=gn)
SG = 16.05; RW = 0.465
for side in (1, -1):
    gm = group('Основная опора ' + ('левая' if side > 0 else 'правая'), (0, side * 0.8, 0), g_gear)
    y = side * 4.55; Nc = NACS[(side, 'внутренний')]
    P0 = np.array([-15.4, y, 1.8]); P1 = np.array([-15.8, y, 1.05]); P2 = np.array([-SG, y, 0.74])
    cyl('Траверса основной опоры', (P0[0], y - 0.42, P0[2]), (P0[0], y + 0.42, P0[2]), 0.07, STL, seg=14, parent=gm)
    cyls('Подкосы траверсы', [((P0[0], y + d * 0.4, P0[2]), tuple(P0 + (P1 - P0) * 0.35), 0.04) for d in (-1, 1)], GEAR, seg=10, parent=gm, smooth=True)
    cyl('Цилиндр амортизатора основной опоры', tuple(P0), tuple(P1), 0.115, GEAR, seg=18, parent=gm)
    cyl('Шток амортизатора', tuple(P1), tuple(P2 + np.array([0, 0, 0.05])), 0.08, CHROME, seg=16, parent=gm)
    mid = P1 + np.array([0.12, 0, -0.18])
    link('Шлиц-шарнир (верхнее звено)', P1 + np.array([0.1, 0, 0.06]), mid, 0.06, 0.05, STL, parent=gm)
    link('Шлиц-шарнир (нижнее звено)', mid, P2 + np.array([0.08, 0, 0.1]), 0.06, 0.05, STL, parent=gm)
    box('Балка тележки', (-SG, y, 0.56), (1.3, 0.16, 0.15), GEAR, parent=gm)
    box('Узел качания тележки', (-SG, y, 0.66), (0.24, 0.2, 0.18), GEAR, parent=gm)
    for ds in (-0.5, 0.5):
        for yy in (-0.33, 0.33):
            wheel('Колесо тележки', (-SG + ds, y + yy, RW), RW, 0.28, TYRE, HUB, seg=28, parent=gm)
        cyl('Ось тележки', (-SG + ds, y - 0.48, RW), (-SG + ds, y + 0.48, RW), 0.055, GEAR, seg=10, parent=gm)
        boxes('Тормоза колёс', [((-SG + ds, y + d * 0.21, RW), (0.36, 0.05, 0.36)) for d in (-1, 1)], STL, parent=gm)
    cyl('Стабилизирующий амортизатор тележки', (P1[0] + 0.05, y + 0.12, P1[2] - 0.1), (-SG + 0.55, y + 0.12, 0.62), 0.03, STL, seg=8, parent=gm)
    KN = np.array([-15.0, y, 1.33])
    link('Складной подкос: верхнее звено', (-14.3, y, 1.86), KN, 0.09, 0.08, GEAR, parent=gm)
    link('Складной подкос: нижнее звено', KN, P0 + (P1 - P0) * 0.62, 0.09, 0.08, GEAR, parent=gm)
    link('Замок выпущенного положения', KN + np.array([0, 0, 0.02]), np.array([-15.25, y, 1.68]), 0.04, 0.035, STL, parent=gm)
    cyl('Цилиндр уборки', (-14.25, y + side * 0.18, 2.0), (-14.95, y + side * 0.18, 1.72), 0.06, STL, seg=12, parent=gm)
    cyl('Шток цилиндра уборки', (-14.95, y + side * 0.18, 1.72), (-15.4, y + side * 0.18, 1.55), 0.03, CHROME, seg=8, parent=gm)
    tube('Тормозной трубопровод', [tuple(P0 + np.array([0, side * 0.13, 0])), tuple(P1 + np.array([0, side * 0.13, 0.05])), (-SG, y + side * 0.13, 0.66)], 0.012, CU, seg=6, parent=gm)
    # ниша шасси в нижней части гондолы и створки
    zb = Nc.bot(16.0); yb = Nc.pt(16.0, 1.5 * PI - BAYA)[1] - y
    V = []; Fq = []
    for s in (BAY[0] + 0.02, BAY[1] - 0.02):
        for yy in (-abs(yb), abs(yb)):
            for z in (zb + 0.1, 1.95): V.append((-s, y + yy, z))
    Fq = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3)]
    mesh('Ниша шасси в мотогондоле', V, Fq, DARK, parent=gm, smooth=False)
    for d in (1, -1):
        e = Nc.pt(16.0, 1.5 * PI - d * BAYA, -0.005); yy = e[1]
        pts = [(-BAY[0] - 0.04, yy, e[2] + 0.02), (-BAY[1] + 0.04, yy, e[2] + 0.02), (-BAY[1] + 0.25, yy + d * side * 0.0 + (yy - y) * 0.1, e[2] - 0.62), (-BAY[0] - 0.2, yy + (yy - y) * 0.1, e[2] - 0.62)]
        plate('Створка ниши основной опоры', pts, 0.025, METAL[0], normal=(0, 1, 0), parent=gm)
    plate('Щиток на стойке', [tuple(P0 + np.array([0.12, side * 0.17, -0.25])), tuple(P0 + np.array([-0.15, side * 0.17, -0.25])), tuple(P1 + np.array([-0.15, side * 0.17, 0])), tuple(P1 + np.array([0.12, side * 0.17, 0]))], 0.015, METAL[0], normal=(0, 1, 0), parent=gm)
HS.append(('Шасси', (-SG, 4.55 + 0.9, 1.0), 'Основные опоры с четырёхколёсными тележками убираются вперёд в ниши внутренних мотогондол, передняя опора со спаренными колёсами — вперёд в нишу под кабиной. Амортизаторы масляно-воздушные, складные подкосы, уборка гидроцилиндрами.'))

# ---------------------------------------------------------------- обшивка с окраской
g_skin = group('12 • Обшивка', (0, 0, 0)); g_cut = group('13 • Обшивка разреза', (0, 0, 0))
BANDS = [(1.0, 2.0), (2.0, 3.0), (3.0, 4.6), (4.6, 6.6), (6.6, 8.6), (8.6, 10.6), (10.6, 12.6), (12.6, 14.6), (14.6, 16.6), (16.6, 18.6),
         (18.6, 20.6), (20.6, 22.6), (22.6, 24.6), (24.6, 26.6), (26.6, SPLIT), (SPLIT, 31.5), (31.5, 33.5), (33.5, 35.85)]
QUAD2 = [('верх левая', 0.42, PI / 2, WHITE), ('верх правая', PI / 2, PI - 0.42, WHITE), ('бок правая', PI - 0.42, PI + 0.42, None),
         ('низ правая', PI + 0.42, 1.5 * PI, METAL), ('низ левая', 1.5 * PI, 2 * PI - 0.42, METAL), ('бок левая', -0.42, 0.42, None)]

def stripe_z(s):
    """Синяя полоса по иллюминаторам: прямая от носа до хвостового конуса (по высоте, а не по углу — без излома)."""
    hc = float(np.interp(s, [0.9, 1.6, 4.6, 33.0, 35.4], [3.0, 3.18, ZWIN, ZWIN, ZWIN + 0.05]))
    hh = float(np.interp(s, [0.9, 1.6, 4.6, 34.0, 35.4], [0.04, 0.13, 0.24, 0.24, 0.09]))
    return hc - hh, hc + hh

def stripe(name, s0, s1, sg, parent):
    ss = np.linspace(s0, s1, max(4, int((s1 - s0) / 0.25) + 2)); rows = []
    for s in ss:
        lo, hi = stripe_z(s); rows.append([B.pt(s, th_at(s, z, sg), -0.006) for z in np.linspace(lo, hi, 4)])
    if sg < 0: rows = [r[::-1] for r in rows]
    return strip_mesh(name, rows, BLUE, parent)

k = 0
for (s0, s1) in BANDS:
    for nm, a0, a1, mats in QUAD2:
        k += 1
        side_band = mats is None
        m = (WHITE[k % 2] if side_band else mats[k % len(mats)])
        p = np.array(B.pt((s0 + s1) / 2, (a0 + a1) / 2)); v = p - np.array([-(s0 + s1) / 2, 0, B.sec((s0 + s1) / 2)[2]]); v[0] = 0; v = v / np.linalg.norm(v) * 0.8
        if s0 >= SPLIT - 1e-6: v = v + np.array([-1.4, 0, 0])
        ns = max(4, int((s1 - s0) / (0.5 if 4 < s0 < 27 else 0.2)) + 2)
        for root, cut in ((g_skin, False), (g_cut, True)):
            if cut and nm.endswith('левая') and 1.9 < s0 and s1 < 33.6: continue
            pn = B.patch(f'Панель фюзеляжа {k}: {nm} сторона, s {s0:.1f}–{s1:.1f} м', s0, s1, a0, a1, m, parent=root, explode=v, gap=0.008, ns=ns)
            if side_band:
                sg = 1 if nm.endswith('левая') else -1
                stripe('Синяя полоса', max(s0, 0.9) + 0.008, min(s1, 35.4) - 0.008, sg, pn)
                wi = []; we = []
                for s in WINS:
                    if s0 + 0.2 < s < s1 - 0.2:
                        th = th_at(s, ZWIN, sg); c = np.array(B.pt(s, th, -0.012)); n_ = outward(s, th)
                        if s in EXITS: we.append((c, n_, 0.23)); wi.append((c + n_ * 0.003, n_, 0.17))
                        else: wi.append((c, n_, 0.17))
                if wi: discs('Иллюминаторы салона', wi, WIN, parent=pn, seg=12)
                if we: discs('Крышки аварийных выходов', we, DOOR, parent=pn, seg=16)
                for sd, sw, dsg, dn in DOORS:
                    if dsg == sg and s0 < sd < s1:
                        tA, tB = th_at(sd, ZFL + 0.05, sg), th_at(sd, ZFL + 1.85, sg)
                        B.patch(dn, sd - sw, sd + sw, min(tA, tB), max(tA, tB), DOOR, parent=pn, inset=-0.003, ns=5, nt=10)
                        hp = np.array(B.pt(sd - sw + 0.12, th_at(sd, ZFL + 1.0, sg), -0.02))
                        cyl('Ручка двери', tuple(hp), tuple(hp + np.array([0.16, 0, 0])), 0.012, CHROME, seg=6, parent=pn)
for root in (g_skin, g_cut):
    B.patch('Обтекатель радиолокатора', 0.0, 1.02, 0, 2 * PI, RAD, parent=root, explode=(0.8, 0, 0), ns=12, nt=40)
# темная ниша передней опоры
for root, cut in ((g_skin, False), (g_cut, True)):
    B.patch('Ниша передней опоры', 2.45, 4.4, 1.5 * PI - 0.17, 1.5 * PI + 0.17, DARK, parent=root, inset=-0.004, ns=4, nt=4, explode=(0, 0, -0.5))
# надписи: «АЭРОФЛОТ» над иллюминаторами и бортовой номер — плоская геометрия, наложенная на обшивку
def wrap_text(name, body, size, sc, zc, side, material, parent, lift=0.04):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.resolution_u = 3; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    try: cu.space_character = 1.06
    except Exception: pass
    ob = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    V = []
    for vv in me.vertices:
        s = sc + vv.co.x * side; z = zc + vv.co.y
        th = th_at(s, z, side); V.append(tuple(np.array(B.pt(s, th)) + outward(s, th) * lift))
    me.calc_loop_triangles()   # треугольники строим на плоском тексте: после изгиба по борту вогнутые многоугольники разбились бы неверно
    Fc = [tuple(t.vertices) if side > 0 else tuple(t.vertices)[::-1] for t in me.loop_triangles]
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me)
    return mesh(name, V, Fc, material, parent=parent, smooth=False)
for root in (g_skin, g_cut):
    for sg in (1, -1):
        if root is g_cut and sg > 0: continue
        gl = group('Надписи ' + ('левого' if sg > 0 else 'правого') + ' борта', (0, sg * 1.2, 0.5), root)
        wrap_text('Надпись «АЭРОФЛОТ»', 'АЭРОФЛОТ', 0.78, 12.3, 4.6, sg, NAVY, gl)
        wrap_text('Бортовой номер СССР-75531', 'СССР-75531', 0.5, 28.6, 4.5, sg, INK, gl)
        wrap_text('Надпись «ИЛ-18»', 'ИЛ-18', 0.34, 4.0, 3.2, sg, NAVY, gl)
# зализ крыла с фюзеляжем: галтель сверху и подфюзеляжный обтекатель центроплана снизу
LE0, C0 = 13.75, 5.92
def fus_y(s, z): return B.pt(s, th_at(s, z))[1]
for side in (1, -1):
    W = WS[side]
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and side > 0: continue
        gz = group('Зализ крыла ' + ('левый' if side > 0 else 'правый'), (0, side * 1.0, 0.3), root)
        rows = []
        for s in np.linspace(LE0 + 0.03, LE0 + C0 - 0.05, 30):
            xc = (s - LE0) / C0; zw = W.pt(1.6, xc, 1)[2]
            r = 0.05 + 0.33 * math.sin(PI * min(max(xc * 1.08, 0), 1)) ** 0.7
            yf = fus_y(s, zw)
            A = np.array(B.pt(s, th_at(s, zw + r, side), -0.004)); Cc = np.array([-s, side * yf, zw]); D = np.array(W.pt(yf + r * 1.3, xc, 1)) + np.array([0, 0, 0.004])
            rows.append(bez(A, Cc, D, 7))
        strip_mesh('Галтель зализа над крылом', rows if side > 0 else [r[::-1] for r in rows], METAL[0], gz)
        # подфюзеляжный обтекатель: нижняя половина, кромка лежит на нижней поверхности крыла
        YB = 2.05; S0 = LE0 - 1.6; S1 = LE0 + C0 + 2.4
        rows = []
        for s in np.linspace(S0, S1, 34):
            if s < LE0:
                f = (s - S0) / (LE0 - S0); f = f * f * (3 - 2 * f)
                a = 1.1 + (YB - 1.1) * f; zs = 2.2 - 0.05 * f; zb = 1.74 - 0.18 * f
            elif s > LE0 + C0:
                f = (S1 - s) / (S1 - LE0 - C0); f = f * f * (3 - 2 * f)
                a = 0.95 + (YB - 0.95) * f; zs = 2.4 - (2.4 - 2.15) * f; zb = 1.78 - 0.22 * f
            else:
                xc = (s - LE0) / C0; a = YB; zs = W.pt(YB, xc, -1)[2] - 0.004; zb = 1.56 + 0.04 * (2 * xc - 1) ** 2
            row = []
            for th in np.linspace(0, PI / 2, 9):
                y = a * math.cos(th) ** 0.85; z = zs - (zs - zb) * math.sin(th) ** 0.85
                row.append((-s, side * y, z))
            rows.append(row)
        strip_mesh('Подфюзеляжный обтекатель центроплана', rows if side < 0 else [r[::-1] for r in rows], METAL[1], gz)
# обшивка крыла: в пределах мотогондол обшивки нет — там крыло закрыто капотами
def wing_spans():
    out = []; a = 1.3
    for ye, wn in ((4.55, 0.64), (9.2, 0.60)):
        out.append((a, ye - wn + 0.01)); a = ye + wn - 0.01
    out += [(a, 13.9), (13.9, 18.3)]
    return out
for side in (1, -1):
    W = WS[side]; nmS = 'левая' if side > 0 else 'правая'
    skin_surface(W, f'Обшивка крыла: {nmS} сторона', wing_spans(), XH, METAL, g_skin, g_cut,
                 cut_faces=((1,) if side > 0 else ()), tip=18.71, ex_out=2.4, nx=18)
    for root, cut in ((g_skin, False), (g_cut, True)):
        for ye, sp, ze, nm2, wn in ENGS:
            for d in (-1, 1):
                u0 = ye + d * wn; u1 = ye + d * (wn + 0.12)
                W.solid('Хвостовик крыла у мотогондолы', min(u0, u1) - 0.01, max(u0, u1), XH, 0.995, METAL[0], parent=root, nu=2, nx=8,
                        explode=(0, side * 2.4, 0))
for p, face, cut in skin_surface(F, 'Обшивка киля', [(4.2, 7.0), (7.0, 10.0)], 0.70, WHITE, g_skin, g_cut, cut_faces=(1,), tip=10.17, nx=18):
    if p.name.endswith('панель 2'):
        fl = F.patch('Флаг', 7.3, 8.5, 0.08, 0.50, face, RED, nx=6, nu=3, parent=p, inset=-0.006)
        star('Звезда на флаге', F.pt(8.25, 0.13, face), (0, face, 0), (0, 0, 1), 0.06, GOLD, parent=p, lift=0.012)
for root in (g_skin, g_cut):
    FK.solid('Форкиль', 4.6, 5.55, 0.0, 0.995, WHITE[0], parent=root, explode=(0, 0, 0.5))
for side in (1, -1):
    skin_surface(TS[side], f'Обшивка стабилизатора: {"левая" if side > 0 else "правая"} половина', [(0.6, 5.8)], 0.66, METAL, g_skin, g_cut,
                 cut_faces=((1,) if side > 0 else ()), tip=6.05, nx=16)
# антенны и огни на фюзеляже
for root in (g_skin, g_cut):
    oboxes('Антенна', [((-3.9, 0, B.sec(3.9)[2] + B.sec(3.9)[1] / 2 + 0.18), (-1, 0, 0.6), (0, 1, 0), (0.42, 0.02, 0.1)),
                       ((-20.5, 0, B.sec(20.5)[2] + B.sec(20.5)[1] / 2 + 0.16), (-1, 0, 0.5), (0, 1, 0), (0.36, 0.02, 0.09))], STL, parent=root, explode=(0, 0, 0.8))
    cyls('Проблесковые маяки', [((-15.0, 0, 5.21), (-15.0, 0, 5.33), 0.07), ((-15.5, 0, 1.69), (-15.5, 0, 1.57), 0.07)], NAVR, seg=12, parent=root, smooth=True)
# мотогондолы
def nac_skin(Nc, side, nm2, root, ex_y):
    sf = Nc.s0; le = WS[side].st(Nc.ye)[0]; te = le + WS[side].st(Nc.ye)[1]
    cuts = [sf, sf + 1.3, le - 0.25, BAY[0], BAY[1], te, Nc.s1] if nm2 == 'внутренний' else [sf, sf + 1.3, le - 0.25, 16.5, te, Nc.s1]
    out = []
    for s0, s1 in zip(cuts[:-1], cuts[1:]):
        ns = max(4, int((s1 - s0) / 0.22) + 2)
        pieces = [('верх левая', 0, PI / 2), ('верх правая', PI / 2, PI)]
        if nm2 == 'внутренний' and abs(s0 - BAY[0]) < 1e-6:
            pieces += [('низ правая', PI, 1.5 * PI - BAYA), ('низ левая', 1.5 * PI + BAYA, 2 * PI)]
        else:
            pieces += [('низ правая', PI, 1.5 * PI), ('низ левая', 1.5 * PI, 2 * PI)]
        for nm, t0, t1 in pieces:
            ex = (0, ex_y + (0.5 if nm.endswith('левая') else -0.5), 0.7 if nm.startswith('верх') else -0.7)
            if s0 < sf + 0.1: ex = (0.8, ex_y, ex[2] * 0.5)
            o = Nc.patch(f'Капот мотогондолы ({nm2}): {nm}, s {s0:.1f}–{s1:.1f} м', s0, s1, t0, t1, METAL[(int(s0 * 3) + int(t0)) % 3], parent=root,
                         gap=0.006, ns=ns, nt=9, explode=ex)
            out.append(o)
    return out
for side in (1, -1):
    for ye, sp, ze, nm2, wn in ENGS:
        Nc = NACS[(side, nm2)]
        for root, cut in ((g_skin, False), (g_cut, True)):
            if cut and side > 0: continue
            gnc = group(f'Мотогондола {"левая" if side > 0 else "правая"} {nm2}', (0, side * 1.0, 0), root)
            nac_skin(Nc, side, nm2, gnc, side * 0.6)
            revolve('Губа воздухозаборника', [(sp + 0.07, 0.43), (sp + 0.1, 0.47), (sp + 0.16, 0.48)], (side * ye, ze), METAL[0], seg=36, parent=gnc, explode=(0.6, 0, 0))
            # совок маслорадиатора под капотом
            zb0 = Nc.bot(sp + 0.6)
            V = [(-(sp + 0.35), side * ye + d * 0.2, zb0 - 0.02) for d in (-1, 1)] + [(-(sp + 0.35), side * ye + d * 0.2, zb0 - 0.2) for d in (-1, 1)] + \
                [(-(sp + 1.3), side * ye + d * 0.22, Nc.bot(sp + 1.3) + 0.02) for d in (-1, 1)]
            mesh('Совок маслорадиатора', V, [(0, 1, 3, 2), (2, 3, 5, 4), (0, 2, 4), (1, 5, 3)], METAL[1], parent=gnc, smooth=False, explode=(0, 0, -0.6))
            discs('Вход маслорадиатора', [((-(sp + 0.345), side * ye, zb0 - 0.11), (1, 0, 0), 0.08)], DARK, parent=gnc, seg=10)
            # торец верхней части гондолы с выхлопной трубой
            ring = [Nc.pt(Nc.s1 - 0.006, th) for th in np.linspace(0, PI, 17)] + [Nc.pt(Nc.s1 - 0.006, th) for th in np.linspace(PI, 2 * PI, 9)[1:-1]]
            cen = np.mean(np.array(ring), 0)
            mesh('Торец мотогондолы', [tuple(cen)] + ring, [(0, 1 + i, 1 + (i + 1) % len(ring)) for i in range(len(ring))], METAL[1], parent=gnc, smooth=False)
            zn = WS[side].st(ye)[2] + 0.38
            revolve('Насадок выхлопной трубы', [(Nc.s1 - 0.1, 0.215), (Nc.s1 + 0.03, 0.205)], (side * ye, zn), HOT, seg=24, parent=gnc)
            discs('Срез выхлопной трубы', [((-(Nc.s1 + 0.02), side * ye, zn), (1, 0, 0), 0.2)], SOOT, parent=gnc, seg=20)
        # кок винта: на левых двигателях в режиме «Разрез» снят, видна втулка с механизмом
        for root, cut in ((g_skin, False), (g_cut, True)):
            if cut and side > 0: continue
            revolve('Кок винта', [(sp - 0.85, 0.02), (sp - 0.74, 0.16), (sp - 0.45, 0.31), (sp - 0.1, 0.41), (sp + 0.1, 0.43)], (side * ye, ze), ALU, seg=32,
                    parent=root, cap0=True, explode=(1.6, 0, 0))
HS.append(('Окраска', B.pt(12.3, th_at(12.3, 4.6)), 'Окраска «Аэрофлота» 1960–70-х годов: белый верх, синяя полоса по иллюминаторам, надпись «Аэрофлот», бортовой номер серии СССР-75ххх, флаг СССР на киле. Низ и крыло — неокрашенный дюраль.'))

finish(OUT, 'il-18', HS, set(), 'il-18')
