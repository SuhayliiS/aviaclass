# Ту-124: пассажирский самолёт ОКБ А. Н. Туполева (первый полёт 1960) для местных линий, два ТРДД Д-20П в корне крыла.
# Конструктивная модель со съёмной обшивкой. Обводы сняты с чертежа трёх видов «Форсажа» (34,25 px/м по размаху 25,55 м):
# длина ≈30,6 м с оперением, диаметр фюзеляжа ≈2,9 м, высота 8,1 м.
# Внутри: шпангоуты (с двумя гермошпангоутами), стрингеры, пол и багажники, центроплан под полом, кабина экипажа
# с остеклённым носом штурмана, салон на 56 кресел, гардероб, буфет, туалет, багажное помещение;
# два Д-20П полностью (вентилятор — КНД, КВД, трубчато-кольцевая камера, турбины, смеситель, удлинительная труба);
# стреловидное крыло с лонжеронами, нервюрами, баками, закрылками, элеронами, интерцепторами; тормозной щиток под фюзеляжем;
# шасси с четырёхколёсными тележками, убираемыми назад в гондолы. Расстановка шпангоутов, нервюр и агрегатов учебная.
# Запуск: python3 tu124.py -- <папка вывода>
#   tu-124-blender.glb — полная модель; tu-124.glb — внешний вид для страницы самолёта; tu-124-hs.json — аннотации.
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from jetlib import reset, mat, spline
from structlib import *

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/tu124'
os.makedirs(OUT, exist_ok=True)
reset()

# ---------------------------------------------------------------- материалы
WHITE = [mat('Окраска: белый верх', (0.92, 0.92, 0.91), 0.05, 0.35), mat('Окраска: белый верх, лист 2', (0.89, 0.89, 0.88), 0.05, 0.38)]
METAL = [mat('Обшивка', (0.74, 0.75, 0.77), 0.82, 0.32), mat('Обшивка, лист 2', (0.68, 0.69, 0.71), 0.82, 0.36), mat('Обшивка, лист 3', (0.78, 0.78, 0.77), 0.8, 0.3)]
BLUE = mat('Окраска: синяя полоса', (0.03, 0.11, 0.38), 0.1, 0.4)
RED = mat('Окраска: флаг', (0.72, 0.07, 0.06), 0.05, 0.5)
GOLD = mat('Окраска: золотистая эмблема', (0.85, 0.66, 0.20), 0.6, 0.35)
WIN = mat('Иллюминатор', (0.07, 0.09, 0.12), 0.0, 0.4)
FR = mat('Силовой набор (грунт)', (0.46, 0.52, 0.40), 0.15, 0.6)
STL = mat('Сталь', (0.42, 0.43, 0.45), 0.9, 0.35)
BOLT = mat('Болты', (0.55, 0.56, 0.58), 0.9, 0.3)
HOLE = mat('Отверстия облегчения', (0.16, 0.17, 0.16), 0.0, 0.9)
ENG = mat('Двигатель', (0.36, 0.35, 0.33), 0.85, 0.42)
ALU = mat('Корпус компрессора', (0.60, 0.61, 0.62), 0.9, 0.3)
BLADE = mat('Лопатки', (0.72, 0.72, 0.74), 0.95, 0.25)
HOT = mat('Горячая часть', (0.50, 0.40, 0.31), 0.8, 0.45)
HOT2 = mat('Удлинительная труба', (0.40, 0.34, 0.30), 0.85, 0.5)
PIPE = mat('Трубопроводы', (0.62, 0.44, 0.26), 0.85, 0.4)
EQ = mat('Оборудование', (0.25, 0.28, 0.27), 0.3, 0.55)
FAN = mat('Вентилятор', (0.20, 0.20, 0.22), 0.8, 0.4)
CAB = mat('Кабина', (0.30, 0.36, 0.34), 0.1, 0.65)
FLOOR = mat('Пол салона', (0.35, 0.30, 0.26), 0.0, 0.8)
CARPET = mat('Ковровая дорожка', (0.45, 0.12, 0.10), 0.0, 0.9)
SEATM = mat('Кресла салона', (0.20, 0.30, 0.50), 0.0, 0.8)
COVER = mat('Чехлы подголовников', (0.90, 0.90, 0.86), 0.0, 0.8)
SEAT = mat('Кресла экипажа', (0.22, 0.24, 0.22), 0.3, 0.6)
BLK = mat('Приборная доска', (0.06, 0.06, 0.07), 0.1, 0.5)
DIAL = mat('Шкала прибора', (0.85, 0.85, 0.80), 0.0, 0.4)
GL = mat('Остекление', (0.55, 0.68, 0.75), 0.0, 0.05, 0.3)
TYRE = mat('Шина', (0.05, 0.05, 0.05), 0.0, 0.85)
HUB = mat('Колёсный диск', (0.55, 0.56, 0.58), 0.7, 0.4)
GEAR = mat('Стойки шасси', (0.62, 0.63, 0.65), 0.9, 0.28)
CHROME = mat('Шток амортизатора', (0.86, 0.87, 0.89), 1.0, 0.12)
PART = mat('Перегородки', (0.80, 0.78, 0.72), 0.0, 0.7)
LINING = mat('Панели интерьера', (0.86, 0.84, 0.78), 0.0, 0.7)
WOOD = mat('Буфет', (0.55, 0.40, 0.26), 0.0, 0.6)
SAN = mat('Санузел', (0.78, 0.82, 0.84), 0.2, 0.3)
TANK = mat('Кессон-бак', (0.40, 0.42, 0.36), 0.2, 0.7)
DARK = mat('Канал воздухозаборника', (0.10, 0.10, 0.11), 0.2, 0.7)
DOOR = mat('Контур двери', (0.80, 0.81, 0.82), 0.3, 0.4)
SEAM = mat('Шов люка', (0.25, 0.26, 0.28), 0.4, 0.6)
CARGO = mat('Багаж', (0.45, 0.32, 0.20), 0.0, 0.8)
NET = mat('Сетка багажника', (0.30, 0.30, 0.28), 0.0, 0.8)
NAVR = mat('Аэронавигационный огонь, красный', (0.8, 0.05, 0.05), 0.0, 0.2, 0.8)
NAVG = mat('Аэронавигационный огонь, зелёный', (0.05, 0.7, 0.2), 0.0, 0.2, 0.8)
NAVW = mat('Хвостовой огонь', (0.9, 0.9, 0.85), 0.0, 0.2, 0.8)
EXT = []
BOXF = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]

# ---------------------------------------------------------------- вспомогательные построители
def boxes(name, items, material, parent=None, explode=None):
    V = []; F = []
    for (cx, cy, cz), (sx, sy, sz) in items:
        b = len(V); sx, sy, sz = sx / 2, sy / 2, sz / 2
        V += [(cx + x, cy + y, cz + z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
        F += [tuple(b + i for i in f) for f in BOXF]
    return mesh(name, V, F, material, parent, smooth=False, explode=explode)

def oboxes(name, items, material, parent=None, explode=None):
    """Повёрнутые параллелепипеды одним объектом: items=[(центр, ось x, ось y, размер)]."""
    V = []; F = []
    for c, ax, ay, size in items:
        ax = np.array(ax, float); ax /= np.linalg.norm(ax); ay = np.array(ay, float); ay -= ax * np.dot(ax, ay); ay /= np.linalg.norm(ay)
        az = np.cross(ax, ay); c = np.array(c, float); sx, sy, sz = [v / 2 for v in size]; b = len(V)
        V += [tuple(c + ax * x + ay * y + az * z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
        F += [tuple(b + i for i in f) for f in BOXF]
    return mesh(name, V, F, material, parent, smooth=False, explode=explode)

def obox(name, c, ax, ay, size, material, parent=None, explode=None):
    return oboxes(name, [(c, ax, ay, size)], material, parent, explode)

def cyls(name, items, material, seg=8, parent=None, explode=None, smooth=True):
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
        rr = r(i / max(m - 1, 1)) if callable(r) else r
        for j in range(seg):
            t = 2 * PI * j / seg; V.append(tuple(P[i] + rr * (math.cos(t) * u + math.sin(t) * v)))
    for i in range(m if closed else m - 1):
        i2 = (i + 1) % m
        for j in range(seg):
            j2 = (j + 1) % seg; F.append((i * seg + j, i * seg + j2, i2 * seg + j2, i2 * seg + j))
    if not closed:
        F.append(tuple(range(seg))[::-1]); F.append(tuple((m - 1) * seg + j for j in range(seg)))
    return mesh(name, V, F, material, parent, explode=explode)

def shell(name, profile, axf, material, a0, a1, seg=32, parent=None, explode=None, n=None):
    """Часть поверхности вращения (угол a: 0 — +Y, 90° — вверх)."""
    P = spline(profile, n or max(len(profile) * 2 + 1, 6)) if len(profile) > 2 else np.array(profile, float)
    As = np.linspace(a0, a1, seg); V = []
    for s, r in P:
        y, z = axf(s) if callable(axf) else axf
        for a in As: V.append((-s, y + r * math.cos(a), z + r * math.sin(a)))
    return mesh(name, V, grid_faces(len(P), seg), material, parent, explode=explode)

def blades(name, s, axf, r0, r1, n, chord, stagger, material, parent=None, thick=0.006, phase=0.0):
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
    return mesh(name, V, F, material, parent, smooth=True)

def fan_blades(name, s, axf, r0, r1, n, chord, material, parent=None, twist=0.9, thick=0.008):
    """Широкие лопатки вентилятора с круткой: угол установки меняется от втулки к концу."""
    y0, z0 = axf; V = []; F = []; NR = 4
    for k in range(n):
        a = 2 * PI * k / n; er = np.array([0, math.cos(a), math.sin(a)]); et = np.array([0, -math.sin(a), math.cos(a)])
        b = len(V)
        for i in range(NR):
            t = i / (NR - 1); rr = r0 + (r1 - r0) * t; st = 0.35 + twist * t; ch = chord * (1.0 - 0.15 * t)
            cd = np.array([-math.cos(st), 0, 0]) + et * math.sin(st); nd = np.cross(cd, er)
            c = np.array([-s, y0, z0]) + er * rr
            for cc, tt in ((-ch / 2, 0), (0, thick), (ch / 2, 0), (0, -thick)): V.append(tuple(c + cd * cc + nd * tt))
        for i in range(NR - 1):
            for j in range(4):
                F.append((b + i * 4 + j, b + i * 4 + (j + 1) % 4, b + (i + 1) * 4 + (j + 1) % 4, b + (i + 1) * 4 + j))
        F.append(tuple(b + j for j in range(4))[::-1]); F.append(tuple(b + (NR - 1) * 4 + j for j in range(4)))
    return mesh(name, V, F, material, parent, smooth=True)

def annulus_x(name, s, axf, r0, r1, thick, material, parent=None, seg=48):
    y0, z0 = axf; V = []; F = []
    for ds in (-thick / 2, thick / 2):
        for r in (r0, r1):
            for a in np.linspace(0, 2 * PI, seg, endpoint=False): V.append((-(s + ds), y0 + r * math.cos(a), z0 + r * math.sin(a)))
    q = lambda k, j: k * seg + j % seg
    for j in range(seg):
        F += [(q(0, j), q(1, j), q(1, j + 1), q(0, j + 1)), (q(2, j), q(2, j + 1), q(3, j + 1), q(3, j)),
              (q(1, j), q(3, j), q(3, j + 1), q(1, j + 1)), (q(0, j), q(0, j + 1), q(2, j + 1), q(2, j))]
    return mesh(name, V, F, material, parent, smooth=False)

import structlib as _sl
def revolve(name, profile, axis_pt, material, seg=40, parent=None, explode=None, cap0=False, cap1=False, n=None):
    """Как structlib.revolve, но с более редкой сеткой по образующей (бережём треугольники)."""
    return _sl.revolve(name, profile, axis_pt, material, seg=seg, parent=parent, explode=explode, cap0=cap0, cap1=cap1, n=n or max(len(profile) * 2 + 1, 6))

def bez(p0, p1, p2, n=10):
    p0, p1, p2 = map(np.array, (p0, p1, p2))
    return [tuple((1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2) for t in np.linspace(0, 1, n)]

def rib_holes(S, u, xcs, name, parent, kr=0.26):
    D = []; R = []
    for xc in xcs:
        le, c, off, t = S.st(u); r = half_t(xc, t) * c * kr * 2
        if r < 0.02: continue
        p = np.array(S.pt(u, xc, 1)); q = np.array(S.pt(u, xc, -1)); cen = (p + q) / 2
        ax = np.array([0, 0, 1.0]) if S.v else np.array([0, S.side * 1.0, 0])
        e1 = np.array([1.0, 0, 0]); e2 = np.cross(ax, e1)
        for sg in (1, -1):
            cc = cen + ax * sg * 0.0075
            ring = [cc + r * (math.cos(a) * e1 + math.sin(a) * e2) for a in np.linspace(0, 2 * PI, 12, endpoint=False)]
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

def wing_stringers(W, items, parent, h=0.022, b=0.018, name='Стрингеры'):
    V = []; F = []
    for xc, face, u0, u1 in items:
        c = W.st((u0 + u1) / 2)[1]; dx = b / 2 / c; us = np.linspace(u0, u1, max(3, int(abs(u1 - u0) / 1.2) + 2)); o = len(V)
        for u in us: V += [W.pt(u, xc - dx, face, 0.004), W.pt(u, xc + dx, face, 0.004), W.pt(u, xc + dx, face, h), W.pt(u, xc - dx, face, h)]
        F += [(o + i * 4 + k, o + i * 4 + (k + 1) % 4, o + (i + 1) * 4 + (k + 1) % 4, o + (i + 1) * 4 + k) for i in range(len(us) - 1) for k in range(4)]
        F += [(o, o + 1, o + 2, o + 3), tuple(o + (len(us) - 1) * 4 + k for k in (3, 2, 1, 0))]
    return mesh(name, V, F, FR, parent, smooth=False)

def split_surface(W, name, u0, u1, x0, tab, mat_main, parent, x1=0.995, tabmat=None):
    """Руль/элерон с триммером: tab=(u0,u1)."""
    lo, hi = sorted((u0, u1))
    W.solid(name, lo, tab[0], x0, x1, mat_main, parent=parent)
    W.solid(name, tab[0], tab[1], x0, x0 + (x1 - x0) * 0.62, mat_main, parent=parent)
    W.solid(name, tab[1], hi, x0, x1, mat_main, parent=parent)
    W.solid('Триммер', tab[0] + 0.01, tab[1] - 0.01, x0 + (x1 - x0) * 0.625, x1, tabmat or DOOR, parent=parent, nx=6)

def th_at(Bd, s, z, side=1):
    lo, hi = -PI / 2, PI / 2
    for _ in range(40):
        m = (lo + hi) / 2
        if Bd.pt(s, m)[2] < z: lo = m
        else: hi = m
    return m if side > 0 else PI - m

def outward(Bd, s, th, d=0.45):
    p = np.array(Bd.pt(s, th)); w, h, zc = Bd.sec(s); v = p - np.array([-s, 0, zc]); v[0] = 0
    return v / max(np.linalg.norm(v), 1e-6) * d

# ---------------------------------------------------------------- фюзеляж: (s, ширина, верх, низ) по чертежу
RAW = [(0.03, 0.12, 2.80, 2.68), (0.3, 0.75, 2.98, 2.46), (0.6, 1.20, 3.12, 2.28), (1.1, 1.70, 3.33, 2.08), (1.6, 2.10, 3.48, 1.88),
       (2.1, 2.42, 3.62, 1.72), (2.6, 2.66, 3.76, 1.62), (3.0, 2.80, 3.88, 1.56), (3.5, 2.90, 4.02, 1.50), (4.0, 2.94, 4.16, 1.47),
       (4.6, 2.94, 4.26, 1.45), (5.4, 2.94, 4.30, 1.45), (12.0, 2.94, 4.30, 1.45), (21.6, 2.94, 4.30, 1.45), (22.5, 2.90, 4.28, 1.49),
       (23.5, 2.77, 4.23, 1.60), (24.5, 2.58, 4.15, 1.72), (25.5, 2.34, 4.05, 1.86), (26.5, 2.03, 3.94, 2.02), (27.5, 1.62, 3.82, 2.20),
       (28.5, 1.10, 3.68, 2.43), (29.2, 0.72, 3.60, 2.62), (29.8, 0.42, 3.48, 2.90), (30.3, 0.12, 3.34, 3.14)]
B = Body([(s, w, t - b, (t + b) / 2) for s, w, t, b in RAW], p=2.02)
ZC = B.sec(12)[2]; R0 = B.sec(12)[0] / 2
ZFL = 2.36                                  # пол кабины и салона
ZNAV = 2.20                                 # пол кабины штурмана
SPLIT = 21.6                                # стык средней и хвостовой части
WB = (10.4, 16.9)                           # центроплан под полом
BULK_F, BULK_R = 0.42, 24.1                 # передний и задний гермошпангоуты
NOSEBAY = (3.15, 4.75)                      # ниша передней опоры
AIRBRAKE = (12.7, 14.3)                     # тормозной щиток
def svals(s0, s1, fine=0.22, coarse=2.4):
    """Узлы по длине: часто — на носу и хвосте, редко — на цилиндрической части."""
    out = [s0]; s = s0
    while s < s1 - 1e-6:
        step = fine if (s < 5.2 or s > 21.5) else coarse
        s = min(s + step, s1); out.append(s)
    if len(out) > 2 and out[-1] - out[-2] < step * 0.3: out.pop(-2)
    return out
def bpatch(name, s0, s1, th0, th1, material, nt=None, inset=0.0, parent=None, explode=None, gap=0.0, fine=0.22):
    r = B.sec((s0 + s1) / 2)[0] / 2
    if gap:
        s0 += gap; s1 -= gap; d = gap / max(r, 0.2); th0 += d; th1 -= d
    ss = svals(s0, s1, fine); nt = nt or max(3, int(abs(th1 - th0) * 12) + 2)
    V = [B.pt(s, th, inset) for s in ss for th in np.linspace(th0, th1, nt)]
    return mesh(name, V, grid_faces(len(ss), nt, flip=True), material, parent, explode=explode)
def bring(name, s, depth, thick, material, th0=0.0, th1=2 * PI, seg=56, parent=None):
    return B.ring(name, s, depth, thick, material, th0=th0, th1=th1, seg=seg, parent=parent)

g_fus = group('01 • Фюзеляж: носовая и средняя часть', (1.6, 0, 0.7))
g_tail = group('02 • Хвостовая часть фюзеляжа', (-4.0, 0, 0.7))
f1 = group('Шпангоуты носовой и средней части', (0, 0, 0.5), g_fus); f2 = group('Стрингеры и бимсы', (0, 0, -0.35), g_fus)
f3 = group('Шпангоуты хвостовой части', (0, 0, 0.4), g_tail); f4 = group('Стрингеры хвостовой части', (0, 0, -0.35), g_tail)
FR_S = [round(x, 2) for x in np.arange(0.9, 30.0, 0.5)]
STRONG = {3.9: 'по передней опоре', 4.9: 'по передней опоре', 6.4: 'по входной двери', 10.4: 'по переднему лонжерону центроплана',
          13.4: 'по среднему узлу центроплана', 16.9: 'по заднему лонжерону центроплана', 20.9: 'по служебной двери', 21.4: 'стыковой', 25.9: 'по лонжерону киля',
          27.9: 'по лонжерону стабилизатора', 28.9: 'по заднему лонжерону киля'}
WINS = [7.93, 9.69, 10.81, 12.2, 13.22, 14.69, 15.74, 16.76, 17.79, 18.81, 19.83]
ZWIN = 3.18; RWIN = 0.18
TH_WIN = th_at(B, 12.0, ZWIN)
DOORS = [(6.10, 6.95, 'Входная дверь', 1), (20.45, 21.10, 'Служебная дверь', 1), (6.15, 6.85, 'Аварийный выход', -1), (20.45, 21.05, 'Дверь буфета', -1)]
ZDOOR = (2.40, 3.98)
def frame_ring(nm, s, d, th, mt, par, seg=56):
    if NOSEBAY[0] < s < NOSEBAY[1]:
        a, b = 1.5 * PI - 0.26, 1.5 * PI + 0.26
        return B.ring(nm, s, d, th, mt, th0=b - 2 * PI, th1=a, seg=seg, parent=par)
    return B.ring(nm, s, d, th, mt, seg=seg, parent=par)
for i, s in enumerate(FR_S):
    par = f3 if s > SPLIT else f1
    kind = STRONG.get(s)
    if kind:
        frame_ring(f'Шпангоут {i + 1} (усиленный, {kind})', s, 0.13, 0.04, STL, par, seg=64)
    else:
        frame_ring(f'Шпангоут {i + 1}', s, 0.075, 0.022, FR, par, seg=48).data.shade_smooth()
# гермошпангоуты: передний плоский со смотровым стеклом штурмана, задний сферический
gb = group('Гермошпангоуты', (0, 0, 0.3), g_fus)
w0, h0, z0 = B.sec(BULK_F)
plate('Передний гермошпангоут (стенка с оптическим стеклом)', [B.pt(BULK_F, th, 0.01) for th in np.linspace(0, 2 * PI, 24, endpoint=False)], 0.02, PART, normal=(1, 0, 0), parent=gb)
B.ring('Передний гермошпангоут: пояс', BULK_F, 0.08, 0.05, STL, seg=32, parent=gb)
gr = group('Задний гермошпангоут', (-0.6, 0, 0.3), g_tail)
wr, hr, zr = B.sec(BULK_R)
DOME = []
for i, phi in enumerate(np.linspace(0, 1.05, 7)):
    rr = math.sin(phi) / math.sin(1.05); ds = (math.cos(phi) - math.cos(1.05)) / math.sin(1.05) * 0.9
    DOME.append((BULK_R + ds, rr))
V = []; Fd = []; SEGD = 48
for ds_, rr in DOME:
    for j in range(SEGD):
        t = 2 * PI * j / SEGD; V.append((-ds_, (wr / 2 - 0.03) * rr * math.cos(t), zr + (hr / 2 - 0.03) * rr * math.sin(t)))
Fd = grid_faces(len(DOME), SEGD, closed_m=True)
mesh('Задний гермошпангоут (сферическая стенка)', V, Fd, PART, parent=gr)
for k in range(12):
    t = 2 * PI * k / 12
    tube('Радиальная стойка гермошпангоута', [(-(ds_ + 0.02), (wr / 2 - 0.05) * rr * math.cos(t), zr + (hr / 2 - 0.05) * rr * math.sin(t)) for ds_, rr in DOME[1:]], 0.018, FR, seg=5, parent=gr)
B.ring('Задний гермошпангоут: пояс', BULK_R, 0.16, 0.06, STL, seg=64, parent=gr)
# стрингеры
NSTR = 28
def strseg(th, s0, s1):
    """Стрингер с разрывами у дверей и ниши передней опоры."""
    segs = [(s0, s1)]
    holes = [(NOSEBAY[0], NOSEBAY[1], 1.5 * PI - 0.28, 1.5 * PI + 0.28), (AIRBRAKE[0] - 0.05, AIRBRAKE[1] + 0.05, 1.5 * PI - 0.22, 1.5 * PI + 0.22)]
    for a, b, nm, sd in DOORS:
        t0, t1 = th_at(B, 12, ZDOOR[0]), th_at(B, 12, ZDOOR[1])
        holes.append((a - 0.03, b + 0.03, *((t0, t1) if sd > 0 else (PI - t1, PI - t0))))
    for h0, h1, t0, t1 in holes:
        thn = th % (2 * PI)
        if t0 - 0.03 < thn < t1 + 0.03 or t0 - 0.03 < thn + 2 * PI < t1 + 0.03 or t0 - 0.03 < thn - 2 * PI < t1 + 0.03:
            nseg = []
            for a, b in segs:
                if b <= h0 or a >= h1: nseg.append((a, b)); continue
                if a < h0: nseg.append((a, h0))
                if b > h1: nseg.append((h1, b))
            segs = nseg
    return [(a, b) for a, b in segs if b - a > 0.15]
def stringers(name, items, h, b, material, parent):
    V = []; F = []
    for th, s0, s1 in items:
        ss = svals(s0, s1, 0.45, 3.0); r = B.sec((s0 + s1) / 2)[0] / 2; dth = b / 2 / max(r, 0.2); o = len(V)
        for s in ss: V += [B.pt(s, th - dth, 0.004), B.pt(s, th + dth, 0.004), B.pt(s, th + dth, h), B.pt(s, th - dth, h)]
        n = len(ss)
        F += [(o + i * 4 + k, o + i * 4 + (k + 1) % 4, o + (i + 1) * 4 + (k + 1) % 4, o + (i + 1) * 4 + k) for i in range(n - 1) for k in range(4)]
        F += [(o, o + 1, o + 2, o + 3), tuple(o + (n - 1) * 4 + k for k in (3, 2, 1, 0))]
    return mesh(name, V, F, material, parent, smooth=True)
it1 = []; it2 = []
for k in range(NSTR):
    th = 2 * PI * k / NSTR + PI / NSTR
    it1 += [(th, a, b) for a, b in strseg(th, 0.9, SPLIT - 0.04)]
    it2 += [(th, a, b) for a, b in strseg(th, SPLIT + 0.06, 29.6)]
stringers('Стрингеры носовой и средней части', it1, 0.038, 0.02, FR, f2)
stringers('Стрингеры хвостовой части', it2, 0.032, 0.018, FR, f4)
# окантовки дверных проёмов и бимсы
for a, b, nm, sd in DOORS:
    t0, t1 = th_at(B, 12, ZDOOR[0]), th_at(B, 12, ZDOOR[1])
    if sd < 0: t0, t1 = PI - t1, PI - t0
    par = f2
    stringers(f'Окантовка проёма: {nm.lower()}', [(t0 - 0.02, a - 0.25, b + 0.25), (t1 + 0.02, a - 0.25, b + 0.25)], 0.07, 0.05, STL, par)
    B.ring(f'Стойка проёма: {nm.lower()}', a - 0.02, 0.07, 0.05, STL, th0=t0 - 0.03, th1=t1 + 0.03, seg=12, parent=par)
    B.ring(f'Стойка проёма: {nm.lower()}', b + 0.02, 0.07, 0.05, STL, th0=t0 - 0.03, th1=t1 + 0.03, seg=12, parent=par)
for th in (math.radians(210), math.radians(330)):
    stringers('Нижний бимс', [(th, 0.9, NOSEBAY[0]), (th, NOSEBAY[1], SPLIT - 0.04)], 0.06, 0.045, STL, f2)
# окантовки иллюминаторов изнутри (рамки)
WRV = []; WRF = []
for s in WINS:
    for sd in (1, -1):
        th = TH_WIN if sd > 0 else PI - TH_WIN
        c = np.array(B.pt(s, th, 0.0)); n = outward(B, s, th, 1.0); ex_ = np.array([1.0, 0, 0]); up = np.cross(n, ex_)
        o = len(WRV); NS = 16
        for dn, rr in ((0.0, RWIN + 0.05), (-0.06, RWIN + 0.05), (-0.06, RWIN + 0.005), (0.0, RWIN + 0.005)):
            WRV += [tuple(c + n * dn + rr * (math.cos(a) * ex_ + math.sin(a) * up)) for a in np.linspace(0, 2 * PI, NS, endpoint=False)]
        for k in range(4):
            for j in range(NS):
                a0 = o + k * NS; b0 = o + ((k + 1) % 4) * NS
                WRF.append((a0 + j, a0 + (j + 1) % NS, b0 + (j + 1) % NS, b0 + j))
mesh('Рамки иллюминаторов', WRV, WRF, STL, parent=f2, smooth=False)
# пол, балки пола, багажники под полом
gfl = group('Пол, балки пола и подпольные багажники', (0, 0, -0.6), g_fus)
def half_at(s, z):
    w, h, zc = B.sec(s); a = w / 2; b = h / 2; v = abs(z - zc) / b
    return a * max(1 - v ** 2.02, 0.0) ** (1 / 2.02)
def zmax(y, s=12.0, m=0.06):
    """Высота, на которой полуширина фюзеляжа равна |y| (с зазором m)."""
    w, h, zc = B.sec(s); a = w / 2 - m; bb = h / 2 - m; q = min(abs(y) / a, 0.999)
    return zc + bb * (1 - q ** 2.02) ** (1 / 2.02)
def cwall_x(name, s, y0, y1, ztop, mt, par, th=0.03):
    """Поперечная стенка, верх срезан по контуру фюзеляжа."""
    ys = np.linspace(y0, y1, 8)
    pts = [(-s, y0, ZFL), (-s, y1, ZFL)] + [(-s, y, min(ztop, zmax(y, s))) for y in ys[::-1]]
    return plate(name, pts, th, mt, normal=(1, 0, 0), parent=par)
def cwall_y(name, y, s0, s1, ztop, mt, par, th=0.03):
    z = min(ztop, zmax(y, s0), zmax(y, s1))
    return plate(name, [(-s0, y, ZFL), (-s1, y, ZFL), (-s1, y, z), (-s0, y, z)], th, mt, normal=(0, 1, 0), parent=par)
fl = []
for s in FR_S:
    if 0.9 < s < BULK_R - 0.1:
        zf = ZFL if s > 2.9 else ZNAV
        hw = half_at(s, zf - 0.13) - 0.02
        if hw > 0.3: fl.append(((-s, 0, zf - 0.07), (0.045, 2 * hw, 0.12)))
boxes('Поперечные балки пола', fl, FR, parent=gfl)
boxes('Продольные балки и рельсы кресел', [((-(ZB0 + ZB1) / 2, yy, ZFL - 0.01), (ZB1 - ZB0, 0.035, 0.05)) for yy in (-1.03, -0.53, 0.53, 1.03) for ZB0, ZB1 in ((4.7, 9.8), (10.2, 19.5))], STL, parent=gfl)
FLPTS = []
for s in svals(2.9, BULK_R - 0.05, 0.3, 2.0):
    FLPTS.append(s)
Vf = []
for s in FLPTS:
    hw = half_at(s, ZFL) - 0.03; Vf += [(-s, hw, ZFL), (-s, -hw, ZFL)]
mesh('Настил пола', Vf, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(FLPTS) - 1)], FLOOR, parent=gfl, smooth=False)
plate('Ковровая дорожка', [(-4.6, 0.30, ZFL + 0.006), (-23.0, 0.30, ZFL + 0.006), (-23.0, -0.30, ZFL + 0.006), (-4.6, -0.30, ZFL + 0.006)], 0.006, CARPET, parent=gfl)
# подпольные багажники: передний (перед центропланом) и задний (за центропланом)
for s0, s1, nm in ((5.0, 9.9, 'Передний подпольный багажник'), (17.3, 21.3, 'Задний подпольный багажник')):
    gbg = group(nm, (0, 0, -0.2), gfl)
    zb = 1.65; hw = half_at((s0 + s1) / 2, zb + 0.02) - 0.06
    plate('Пол багажника', [(-s0, hw, zb), (-s1, hw, zb), (-s1, -hw, zb), (-s0, -hw, zb)], 0.02, FLOOR, parent=gbg)
    for s in (s0, s1): plate('Стенка багажника', [(-s, hw, zb), (-s, -hw, zb), (-s, -hw * 0.9, ZFL - 0.14), (-s, hw * 0.9, ZFL - 0.14)], 0.015, LINING, normal=(1, 0, 0), parent=gbg)
    rng = np.random.RandomState(int(s0 * 10)); items = []
    for k in range(int((s1 - s0) / 0.55)):
        ss_ = s0 + 0.35 + k * 0.55
        for yy in (-0.36, 0.0, 0.36):
            if rng.rand() < 0.75:
                sx, sy, sz = 0.5 + rng.rand() * 0.2, 0.26 + rng.rand() * 0.08, 0.30 + rng.rand() * 0.15
                items.append(((-ss_, yy + rng.randn() * 0.02, zb + sz / 2 + 0.01), (sx, sy, sz)))
    boxes('Багаж', items, CARGO, parent=gbg)
    cyls('Швартовочная сетка', [((-s0 - 0.1, -hw, zb + 0.45), (-s1 + 0.1, -hw, zb + 0.45), 0.008), ((-s0 - 0.1, hw, zb + 0.45), (-s1 + 0.1, hw, zb + 0.45), 0.008)] +
         [((-s, -hw, zb + 0.45), (-s, hw, zb + 0.45), 0.006) for s in np.arange(s0 + 0.4, s1, 0.6)], NET, seg=5, parent=gbg)
# ниша передней опоры (негерметичный короб под полом кабины)
gnb = group('Ниша передней опоры', (0, 0, -0.2), g_fus)
for sg in (1, -1):
    plate('Боковая стенка ниши', [(-NOSEBAY[0], sg * 0.36, 1.64), (-NOSEBAY[1], sg * 0.36, 1.53), (-NOSEBAY[1], sg * 0.36, ZFL - 0.14), (-NOSEBAY[0], sg * 0.36, ZFL - 0.14)], 0.02, CAB, normal=(0, 1, 0), parent=gnb)
plate('Потолок ниши', [(-NOSEBAY[0], 0.36, ZFL - 0.14), (-NOSEBAY[1], 0.36, ZFL - 0.14), (-NOSEBAY[1], -0.36, ZFL - 0.14), (-NOSEBAY[0], -0.36, ZFL - 0.14)], 0.02, CAB, parent=gnb)
for s, zz in zip(NOSEBAY, (1.64, 1.53)): plate('Торцевая стенка ниши', [(-s, 0.36, zz), (-s, -0.36, zz), (-s, -0.36, ZFL - 0.14), (-s, 0.36, ZFL - 0.14)], 0.02, CAB, normal=(1, 0, 0), parent=gnb)
# проводка управления (тросы и тяги от кабины к оперению) и трубопроводы кондиционирования
gcr = group('Проводка управления и трубопроводы', (0, 0, -0.9), g_fus)
CR = []
for yy in (-0.16, -0.10, 0.10, 0.16):
    CR.append([(-3.6, yy, ZFL - 0.05), (-4.9, yy, ZFL - 0.20), (-10.0, yy, ZFL - 0.20), (-17.2, yy, ZFL - 0.20), (-24.0, yy, ZFL - 0.20), (-25.8, yy * 0.6, 3.2), (-27.6, yy * 0.3, 3.55)])
for P in CR: tube('Трос управления', P, 0.006, STL, seg=4, parent=gcr)
cyls('Ролики тросовой проводки', [((-s, -0.22, ZFL - 0.20), (-s, 0.22, ZFL - 0.20), 0.025) for s in (4.9, 10.0, 17.2, 24.0)], BOLT, seg=10, parent=gcr)
tube('Тяга управления рулём высоты', [(-24.0, 0.0, ZFL - 0.12), (-26.5, 0.0, 3.0), (-27.95, 0.0, 3.35)], 0.018, STL, seg=6, parent=gcr)
tube('Тяга управления рулём направления', [(-24.0, 0.05, ZFL - 0.12), (-27.0, 0.05, 3.4), (-28.85, 0.0, 3.85)], 0.018, STL, seg=6, parent=gcr)
for sd in (1, -1):
    tube('Трубопровод кондиционирования', [(-10.6, sd * 1.02, 2.0), (-10.4, sd * 1.26, ZFL + 0.10), (-7.0, sd * 1.32, ZFL + 0.10), (-5.2, sd * 1.30, ZFL + 0.10)], 0.055, PIPE, seg=10, parent=gcr, n=14)
    tube('Трубопровод кондиционирования', [(-10.6, sd * 1.30, ZFL + 0.10), (-19.0, sd * 1.30, ZFL + 0.10)], 0.055, PIPE, seg=10, parent=gcr)
    cyls('Хомуты трубопровода', [((-s, sd * 1.30, ZFL + 0.04), (-s, sd * 1.30, ZFL + 0.16), 0.008) for s in np.arange(5.5, 19.0, 1.0)], STL, seg=5, parent=gcr)

# ---------------------------------------------------------------- кабина экипажа: штурман в остеклённом носу, два пилота, откидное кресло
g_cab = group('03 • Кабина экипажа', (2.8, 0, 1.6))
def crew_seat(name, s, y, z, par, back=0.62, face=1):
    """Кресло экипажа: чашка, спинка с подголовником, подлокотники, колонка с регулировкой."""
    gsx = group(name, (0, 0, 0), par)
    fw = np.array([face * 1.0, 0, 0]); up = np.array([0, 0, 1.0])
    bk = np.array([face * 0.22, 0, 1.0])
    oboxes('Чашка и спинка', [((-s, y, z), fw, (0, 1, 0), (0.48, 0.48, 0.09)),
                             (tuple(np.array([-s, y, z]) - fw * 0.26 + bk * back * 0.5 / np.linalg.norm(bk)), bk, (0, 1, 0), (back, 0.48, 0.09))], SEAT, parent=gsx)
    oboxes('Подушки кресла', [(tuple(np.array([-s, y, z + 0.06])), fw, (0, 1, 0), (0.44, 0.42, 0.05)),
                             (tuple(np.array([-s, y, z]) - fw * 0.21 + bk * back * 0.5 / np.linalg.norm(bk)), bk, (0, 1, 0), (back * 0.85, 0.42, 0.05))], CAB, parent=gsx)
    hr = np.array([-s, y, z]) - fw * 0.26 + bk * (back + 0.12) / np.linalg.norm(bk)
    obox('Подголовник', tuple(hr), bk, (0, 1, 0), (0.18, 0.28, 0.1), SEAT, parent=gsx)
    boxes('Подлокотники', [((-s + face * 0.02, y + d, z + 0.22), (0.38, 0.05, 0.05)) for d in (0.26, -0.26)], SEAT, parent=gsx)
    cyls('Колонка кресла', [((-s, y, z - 0.05), (-s, y, z - 0.38), 0.05), ((-s, y - 0.2, z - 0.38), (-s, y + 0.2, z - 0.38), 0.025)], STL, seg=10, parent=gsx)
    return gsx
# пол кабины штурмана и пилотов
plate('Пол кабины штурмана', [(-1.05, 0.40, ZNAV), (-1.8, 0.72, ZNAV), (-2.9, 0.95, ZNAV), (-2.9, -0.95, ZNAV), (-1.8, -0.72, ZNAV), (-1.05, -0.40, ZNAV)], 0.03, CAB, parent=g_cab)
plate('Пол кабины пилотов', [(-2.9, 1.15, ZFL), (-5.05, 1.32, ZFL), (-5.05, -1.32, ZFL), (-2.9, -1.15, ZFL)], 0.03, CAB, parent=g_cab)
plate('Ступенька', [(-2.75, 0.3, ZFL - 0.08), (-3.0, 0.3, ZFL - 0.08), (-3.0, -0.3, ZFL - 0.08), (-2.75, -0.3, ZFL - 0.08)], 0.03, STL, parent=g_cab)
# рабочее место штурмана
gn_ = group('Рабочее место штурмана', (0.6, 0, 0.3), g_cab)
crew_seat('Кресло штурмана', 1.65, 0.0, ZNAV + 0.45, gn_)
plate('Штурманский столик', [(-1.0, 0.30, ZNAV + 0.72), (-1.38, 0.42, ZNAV + 0.72), (-1.38, -0.42, ZNAV + 0.72), (-1.0, -0.30, ZNAV + 0.72)], 0.025, LINING, parent=gn_)
boxes('Приборные щитки штурмана', [((-1.55, 0.50, ZNAV + 0.85), (0.45, 0.05, 0.34)), ((-1.55, -0.50, ZNAV + 0.85), (0.45, 0.05, 0.34))], BLK, parent=gn_)
cyls('Приборы штурмана', [((-1.55 + dx, sg * 0.475, ZNAV + 0.85 + dz), (-1.55 + dx, sg * 0.465, ZNAV + 0.85 + dz), 0.045) for sg in (1, -1) for dx in (-0.12, 0.0, 0.12) for dz in (-0.09, 0.09)], DIAL, seg=10, parent=gn_)
cyl('Индикатор радиолокатора', (-1.30, 0, ZNAV + 0.76), (-1.18, 0, ZNAV + 0.98), 0.11, BLK, seg=18, parent=gn_)
cyl('Экран радиолокатора', (-1.17, 0, ZNAV + 0.995), (-1.165, 0, ZNAV + 1.0), 0.09, mat('Экран', (0.15, 0.35, 0.18), 0.0, 0.3), seg=18, parent=gn_)
cyl('Навигационный визир', (-1.12, 0, ZNAV - 0.02), (-1.12, 0, ZNAV + 0.40), 0.06, STL, seg=12, parent=gn_)
# приборная доска пилотов с прорезью прохода к штурману
gp = group('Приборная доска и пульты пилотов', (0.4, 0, 0.3), g_cab)
SPNL = 3.12
for sg in (1, -1):
    plate('Приборная доска пилота', [(-SPNL, sg * 0.18, ZFL + 0.62), (-SPNL, sg * 0.95, ZFL + 0.62), (-SPNL + 0.05, sg * 0.95, ZFL + 1.12), (-SPNL + 0.05, sg * 0.18, ZFL + 1.12)], 0.04, BLK, normal=(1, 0, 0.1), parent=gp)
    D = []
    for yy in np.linspace(0.27, 0.86, 5):
        for zz in (0.72, 0.88, 1.03):
            D.append(((-SPNL - 0.02, sg * yy, ZFL + zz), (-SPNL - 0.03, sg * yy, ZFL + zz), 0.052))
    cyls('Приборы', D, DIAL, seg=10, parent=gp)
    cyls('Ободки приборов', [((a[0] + 0.012, a[1], a[2]), (a[0] - 0.006, a[1], a[2]), 0.06) for a, b_, r in D], BLK, seg=10, parent=gp)
    boxes('Боковой пульт', [((-3.75, sg * 1.02, ZFL + 0.62), (0.9, 0.22, 0.12))], BLK, parent=gp)
    # штурвальная колонка с рогами штурвала и педали
    yy = sg * 0.52
    cyl('Штурвальная колонка', (-3.42, yy, ZFL + 0.02), (-3.30, yy, ZFL + 0.80), 0.035, BLK, seg=10, parent=gp)
    tube('Штурвал', [(-3.28, yy + 0.17, ZFL + 0.95), (-3.28, yy + 0.16, ZFL + 0.86), (-3.29, yy + 0.08, ZFL + 0.81), (-3.29, yy, ZFL + 0.80),
                     (-3.29, yy - 0.08, ZFL + 0.81), (-3.28, yy - 0.16, ZFL + 0.86), (-3.28, yy - 0.17, ZFL + 0.95)], 0.017, BLK, seg=8, parent=gp, n=16)
    cyls('Педали', [((-3.15, yy + d, ZFL + 0.06), (-3.10, yy + d, ZFL + 0.28), 0.02) for d in (0.13, -0.13)], STL, seg=8, parent=gp)
    boxes('Площадки педалей', [((-3.10, yy + d, ZFL + 0.22), (0.04, 0.09, 0.2)) for d in (0.13, -0.13)], BLK, parent=gp)
    crew_seat('Кресло ' + ('командира' if sg > 0 else 'второго пилота'), 3.85, sg * 0.52, ZFL + 0.45, gp)
plate('Козырёк приборной доски', [(-SPNL + 0.05, 0.95, ZFL + 1.14), (-SPNL + 0.25, 0.82, ZFL + 1.16), (-SPNL + 0.25, -0.82, ZFL + 1.16), (-SPNL + 0.05, -0.95, ZFL + 1.14)], 0.03, BLK, parent=gp)
boxes('Центральный пульт', [((-3.55, 0, ZFL + 0.50), (0.62, 0.26, 0.22)), ((-3.30, 0, ZFL + 0.72), (0.2, 0.30, 0.30))], BLK, parent=gp)
cyls('Рычаги управления двигателями', [((-3.50, d, ZFL + 0.61), (-3.42, d, ZFL + 0.78), 0.012) for d in (0.05, -0.05)], STL, seg=6, parent=gp)
boxes('Рукоятки РУД', [((-3.42, d, ZFL + 0.79), (0.05, 0.05, 0.04)) for d in (0.05, -0.05)], mat('Рукоятки', (0.75, 0.65, 0.20), 0.0, 0.5), parent=gp)
boxes('Верхний пульт', [((-3.60, 0, 3.90), (0.75, 0.40, 0.06))], BLK, parent=gp)
cyls('Тумблеры верхнего пульта', [((-3.60 + dx, dy, 3.87), (-3.60 + dx, dy, 3.84), 0.007) for dx in np.linspace(-0.28, 0.28, 6) for dy in np.linspace(-0.14, 0.14, 4)], STL, seg=5, parent=gp)
crew_seat('Откидное кресло', 4.55, -0.35, ZFL + 0.45, gp)
# стеллажи радиооборудования и перегородка кабины с дверью
gr_ = group('Стеллажи оборудования и перегородка кабины', (-0.3, 0, 0.3), g_cab)
EQB = []
for sg in (1, -1):
    for k, zz in enumerate((0.20, 0.55, 0.90)):
        EQB.append(((-4.68, sg * 0.93, ZFL + zz), (0.52, 0.30, 0.30)))
boxes('Блоки радиооборудования', EQB, EQ, parent=gr_)
boxes('Стеллаж', [((-4.68, sg * 0.93, ZFL + 1.07), (0.56, 0.34, 0.02)) for sg in (1, -1)], STL, parent=gr_)
hw5 = half_at(5.05, ZFL + 1.0)
cwall_x('Перегородка кабины экипажа', 5.05, 0.33, half_at(5.05, ZFL) - 0.05, ZFL + 1.95, PART, gr_)
cwall_x('Перегородка кабины экипажа', 5.05, -0.33, -(half_at(5.05, ZFL) - 0.05), ZFL + 1.95, PART, gr_)
plate('Дверь в кабину экипажа (открыта)', [(-5.05, 0.33, ZFL), (-5.6, 0.60, ZFL), (-5.6, 0.60, ZFL + 1.8), (-5.05, 0.33, ZFL + 1.8)], 0.03, LINING, normal=(0.44, -0.9, 0), parent=gr_)

# ---------------------------------------------------------------- пассажирский салон: 56 кресел (12 в переднем, 44 в заднем)
g_sal = group('04 • Пассажирский салон', (0, 0, 3.0))
PITCH = 0.80
ROWS_F = [7.45 + PITCH * k for k in range(3)]
ROWS_R = [10.35 + PITCH * k for k in range(11)]
ROWS = ROWS_F + ROWS_R
SEATY = (1.03, 0.55)          # центры кресел от оси
CUSH = []; BACK = []; HEAD = []; ARMS = []; LEGS = []; TRAY = []
bkv = np.array([-0.20, 0, 1.0])
for s in ROWS:
    for sd in (1, -1):
        for yy in SEATY:
            y = sd * yy; z = ZFL + 0.44
            CUSH.append(((-s, y, z), (1, 0, 0), (0, 1, 0), (0.46, 0.45, 0.11)))
            c = np.array([-s - 0.25, y, z + 0.36]); BACK.append((tuple(c), bkv, (0, 1, 0), (0.70, 0.45, 0.10)))
            HEAD.append((tuple(c + bkv / np.linalg.norm(bkv) * 0.27 + np.array([0.055, 0, 0])), bkv, (0, 1, 0), (0.18, 0.40, 0.012)))
            TRAY.append((tuple(c + bkv / np.linalg.norm(bkv) * 0.05 - np.array([0.06, 0, 0])), bkv, (0, 1, 0), (0.26, 0.36, 0.015)))
        for yy in (1.28, 0.79, 0.31):
            ARMS.append(((-s + 0.0, sd * yy, ZFL + 0.64), (0.50, 0.05, 0.05)))
        for ds in (0.14, -0.16):
            LEGS.append(((-s + ds, sd * 0.79, ZFL + 0.19), (0.04, 0.96, 0.04)))
            for yy in (1.20, 0.38):
                LEGS.append(((-s + ds, sd * yy, ZFL + 0.19), (0.04, 0.04, 0.38)))
oboxes('Подушки пассажирских кресел', CUSH, SEATM, parent=g_sal)
oboxes('Спинки пассажирских кресел', BACK, SEATM, parent=g_sal)
oboxes('Чехлы подголовников', HEAD, COVER, parent=g_sal)
oboxes('Откидные столики', TRAY, LINING, parent=g_sal)
boxes('Подлокотники', ARMS, STL, parent=g_sal)
boxes('Рамы и ножки кресел', LEGS, STL, parent=g_sal)
def bulkhead(name, s, gap=0.33, par=g_sal, zt=ZFL + 1.80, mt=PART):
    hw = half_at(s, ZFL + 0.9) - 0.03; ht = half_at(s, zt) - 0.02
    for sg in (1, -1):
        plate(name, [(-s, sg * gap, ZFL), (-s, sg * (half_at(s, ZFL) - 0.04), ZFL), (-s, sg * hw, ZFL + 0.5), (-s, sg * half_at(s, ZFL + 1.3), ZFL + 1.3), (-s, sg * ht, zt), (-s, sg * gap, zt)],
              0.04, mt, normal=(1, 0, 0), parent=par)
bulkhead('Перегородка между вестибюлем и передним салоном', 7.08)
bulkhead('Перегородка между передним и задним салонами', 9.90)
bulkhead('Перегородка за задним салоном', 19.15)
# багажные полки над креслами
ZR = 3.55
RACK = []; BR = []
for sd in (1, -1):
    RACK.append(((-13.2, sd * 1.00, ZR), (12.0, 0.26, 0.025)))
    RACK.append(((-13.2, sd * 0.88, ZR + 0.04), (12.0, 0.025, 0.08)))
    for s_ in np.arange(7.3, 19.2, 0.8):
        BR.append(((-s_, sd * 1.10, ZR - 0.04), (0.03, 0.06, 0.14)))
boxes('Багажные полки', RACK, LINING, parent=g_sal)
boxes('Кронштейны полок', BR, STL, parent=g_sal)
cyls('Поручни полок', [((-7.2, sd * 0.88, ZR + 0.09), (-19.1, sd * 0.88, ZR + 0.09), 0.012) for sd in (1, -1)], STL, seg=6, parent=g_sal)
boxes('Плафоны освещения', [((-13.2, sd * 0.45, zmax(0.5) - 0.02), (12.0, 0.12, 0.03)) for sd in (1, -1)], mat('Плафоны', (0.95, 0.94, 0.85), 0.0, 0.3), parent=g_sal)
# передний вестибюль: гардероб напротив входной двери
gw_ = group('Гардероб', (0, -0.4, 0), g_sal)
ZW_ = ZFL + 1.20
cwall_x('Стенка гардероба', 5.15, -0.45, -1.30, ZW_, WOOD, gw_); cwall_x('Стенка гардероба', 6.05, -0.45, -1.30, ZW_, WOOD, gw_)
boxes('Шкаф гардероба', [((-5.6, -0.80, ZW_ - 0.02), (0.9, 0.70, 0.04)), ((-5.6, -0.85, ZFL + 0.02), (0.9, 0.80, 0.04))], WOOD, parent=gw_)
cyl('Штанга для плечиков', (-5.17, -0.85, ZFL + 1.10), (-6.03, -0.85, ZFL + 1.10), 0.012, STL, seg=6, parent=gw_)
COATS = [((-5.25 - 0.09 * k, -0.85, ZFL + 0.68 - 0.05 * (k % 3)), (0.05, 0.46, 0.80 + 0.1 * (k % 3))) for k in range(9)]
boxes('Верхняя одежда', COATS, mat('Одежда', (0.25, 0.22, 0.20), 0.0, 0.9), parent=gw_)
# задний вестибюль: буфет напротив служебной двери, туалет и багажное помещение
gbf = group('Буфет', (0, -0.4, 0), g_sal)
boxes('Шкафы буфета', [((-20.30, -0.95, ZFL + 0.48), (1.6, 0.62, 0.95)), ((-20.30, -0.88, ZFL + 1.20), (1.6, 0.30, 0.34))], WOOD, parent=gbf)
plate('Столешница буфета', [(-19.48, -0.62, ZFL + 0.97), (-21.12, -0.62, ZFL + 0.97), (-21.12, -1.30, ZFL + 0.97), (-19.48, -1.30, ZFL + 0.97)], 0.03, STL, parent=gbf)
cyls('Термосы для кипятка', [((-19.75 - 0.35 * k, -1.02, ZFL + 0.99), (-19.75 - 0.35 * k, -1.02, ZFL + 1.18), 0.08) for k in range(2)], STL, seg=14, parent=gbf)
boxes('Ячейки для подносов', [((-20.95, -0.95, ZFL + 0.10 + 0.08 * k), (0.32, 0.55, 0.012)) for k in range(10)], STL, parent=gbf)
boxes('Дверцы шкафов', [((-19.7 - 0.4 * k, -0.635, ZFL + 0.48), (0.36, 0.01, 0.85)) for k in range(4)], mat('Дверцы буфета', (0.62, 0.47, 0.30), 0.0, 0.5), parent=gbf)
bulkhead('Перегородка вестибюля', 21.30)
gt = group('Туалет', (0, 0.4, 0), g_sal)
TL = (21.38, 22.55)
cwall_y('Стенка туалета', 0.05, TL[0], TL[1], ZFL + 1.9, PART, gt)
cwall_x('Стенка туалета', TL[1], 0.05, 1.30, ZFL + 1.9, PART, gt)
plate('Дверь туалета', [(-TL[0] - 0.05, 0.08, ZFL), (-TL[0] - 0.65, 0.08, ZFL), (-TL[0] - 0.65, 0.08, ZFL + 1.75), (-TL[0] - 0.05, 0.08, ZFL + 1.75)], 0.02, LINING, normal=(0, 1, 0), parent=gt)
cyl('Унитаз', (-22.20, 0.85, ZFL), (-22.20, 0.85, ZFL + 0.42), 0.19, SAN, seg=16, parent=gt)
cyl('Крышка унитаза', (-22.20, 0.85, ZFL + 0.42), (-22.20, 0.85, ZFL + 0.45), 0.21, SAN, seg=16, parent=gt)
boxes('Умывальник', [((-21.70, 1.0, ZFL + 0.85), (0.45, 0.38, 0.12)), ((-21.70, 1.08, ZFL + 0.42), (0.40, 0.25, 0.8))], SAN, parent=gt)
box('Зеркало', (-21.70, 1.12, ZFL + 1.15), (0.40, 0.01, 0.4), mat('Зеркало', (0.8, 0.85, 0.9), 1.0, 0.05), parent=gt)
gbr = group('Багажное помещение', (-0.5, -0.4, 0), g_sal)
cwall_y('Стенка багажного помещения', -0.05, 21.38, 23.9, ZFL + 1.8, PART, gbr)
rng = np.random.RandomState(7); items = []
for k in range(8):
    for j in range(2 if k % 3 == 2 else 3):
        if rng.rand() < 0.8:
            sx, sy, sz = 0.45 + rng.rand() * 0.2, 0.25 + rng.rand() * 0.1, 0.35 + rng.rand() * 0.2
            items.append(((-21.7 - k * 0.3, -0.35 - (k % 3) * 0.33, ZFL + 0.2 + j * 0.42), (sx, sy, sz)))
boxes('Багаж пассажиров', items, CARGO, parent=gbr)
boxes('Стеллажи багажного помещения', [((-22.6, -0.65, ZFL + 0.03 + 0.42 * j), (2.4, 1.0, 0.025)) for j in range(3)], STL, parent=gbr)

# ---------------------------------------------------------------- крыло: геометрия
def wz(y): return 1.90 + (min(y, 3.4) - 1.45) * 0.03 - max(y - 3.4, 0.0) * 0.036
def wst(y, le, te, t): return (y, le, te - le, wz(y), t)
WING = [wst(1.45, 9.20, 16.90, 0.105), wst(3.4, 10.80, 17.30, 0.105), wst(6.0, 12.87, 18.05, 0.10), wst(12.5, 18.02, 20.44, 0.09), wst(12.78, 18.30, 20.40, 0.08)]
class WSurf(Surf):
    def patch(self, name, u0, u1, x0, x1, face, material, nu=None, **kw):
        return Surf.patch(self, name, u0, u1, x0, x1, face, material, nu=nu or max(2, int(abs(u1 - u0) / 0.5) + 2), **kw)
    def solid(self, name, u0, u1, x0, x1, material, nu=None, **kw):
        return Surf.solid(self, name, u0, u1, x0, x1, material, nu=nu or max(2, int(abs(u1 - u0) / 0.7) + 2), **kw)
XF, XR = 0.15, 0.62           # передний и задний лонжероны
XH = 0.74                     # ось закрылков и элеронов
YE = 2.08; ZE = 1.82          # ось двигателя
YG = 4.45                     # ось гондолы шасси
FLAP_I = (2.75, 4.0); FLAP_O = (4.9, 8.3); AIL = (8.4, 12.35); AIL_TAB = (9.1, 10.3)
SPOIL = [(5.0, 6.6), (6.7, 8.2)]
FENCES = (6.2, 8.8)
WS = {}

# ---------------------------------------------------------------- центроплан под полом и тормозной щиток
g_cs = group('11 • Центроплан и тормозной щиток', (0, 0, -1.2))
for side in (1, -1):
    Wc = WSurf([(0.0, 9.20, 7.70, 1.90, 0.092), (1.45, 9.20, 7.70, 1.90, 0.092)], side=side)
    Wc.spar('Передний лонжерон центроплана', XF, 0.0, 1.47, STL, flange=0.12, parent=g_cs)
    Wc.spar('Задний лонжерон центроплана', XR, 0.0, 1.47, STL, flange=0.12, parent=g_cs)
    Wc.spar('Средняя стенка центроплана', 0.40, 0.0, 1.47, FR, flange=0.08, parent=g_cs)
    for u in (0.02, 0.75, 1.42):
        Wc.rib('Нервюра центроплана', u, XF, XR, FR, parent=g_cs, nx=8)
        if u < 0.1 and side < 0: continue
        rib_holes(Wc, u, (0.28, 0.50), 'Отверстия нервюры', g_cs, kr=0.22)
    wing_stringers(Wc, [(xc, f, 0.0, 1.45) for xc in (0.25, 0.33, 0.47, 0.55) for f in (1, -1)], g_cs, name='Стрингеры центроплана')
    # стыковые гребёнки центроплана с консолью
    for xc in (XF, XR):
        p = np.array(Wc.pt(1.46, xc, 1)); q = np.array(Wc.pt(1.46, xc, -1))
        boxes('Стыковой узел', [(tuple(p - np.array([0, 0, 0.04])), (0.16, 0.05, 0.08)), (tuple(q + np.array([0, 0, 0.04])), (0.16, 0.05, 0.08))], STL, parent=g_cs)
WCS = WSurf([(0.0, 9.20, 7.70, 1.90, 0.092), (1.45, 9.20, 7.70, 1.90, 0.092)], side=1)
# крепление центроплана к усиленным шпангоутам
for s in (10.4, 16.9):
    boxes('Узел крепления центроплана к шпангоуту', [((-s, sd * 1.38, 1.95), (0.12, 0.10, 0.45)) for sd in (1, -1)], STL, parent=g_cs)
# тормозной щиток под фюзеляжем: отклонён на 30°
gab = group('Тормозной щиток', (0, 0, -0.5), g_cs)
ABA = math.radians(30)
s_h = AIRBRAKE[0]; z_h = 1.46
L = AIRBRAKE[1] - AIRBRAKE[0]
P0 = [(-s_h, 0.52, z_h), (-s_h, -0.52, z_h)]
P1 = [(-s_h - L * math.cos(ABA), -0.48, z_h - L * math.sin(ABA)), (-s_h - L * math.cos(ABA), 0.48, z_h - L * math.sin(ABA))]
plate('Тормозной щиток', P0 + P1, 0.03, METAL[1], normal=(-math.sin(ABA), 0, -math.cos(ABA)), parent=gab)
for d in (-0.35, 0.0, 0.35):
    obox('Ребро щитка', (-s_h - L / 2 * math.cos(ABA), d, z_h - L / 2 * math.sin(ABA) + 0.04), (math.cos(ABA), 0, math.sin(ABA)), (0, 1, 0), (L * 0.95, 0.02, 0.06), STL, parent=gab)
cyls('Петли щитка', [((-s_h, d - 0.06, z_h + 0.02), (-s_h, d + 0.06, z_h + 0.02), 0.025) for d in (-0.4, 0.0, 0.4)], STL, seg=10, parent=gab)
pa = np.array([-s_h - L * 0.62 * math.cos(ABA), 0, z_h - L * 0.62 * math.sin(ABA) + 0.04]); pb = np.array([-(AIRBRAKE[1] + 0.35), 0, 1.62])
cyl('Цилиндр тормозного щитка', tuple(pb), tuple(pb + (pa - pb) * 0.55), 0.045, STL, seg=12, parent=gab)
cyl('Шток цилиндра', tuple(pb + (pa - pb) * 0.5), tuple(pa), 0.022, CHROME, seg=10, parent=gab)
boxes('Ниша тормозного щитка', [((-(AIRBRAKE[0] + AIRBRAKE[1]) / 2, 0, 1.58), (L, 1.0, 0.02))], CAB, parent=gab)

# ---------------------------------------------------------------- крыло: силовой набор консолей
g_mech = group('09 • Механизация крыла', (0, 0, 0.2))
YN = YE + 0.66                 # борт мотогондолы
for side, nm in ((1, 'левое'), (-1, 'правое')):
    W = WSurf(WING, side=side); WS[side] = W
    g = group(f'0{5 if side > 0 else 6} • Крыло {nm}', (0, side * 4.2, 0.4))
    gs = group('Кессон: лонжероны, нервюры, стрингеры', (0, 0, 0), g)
    W.spar('Передний лонжерон', XF, YN, 12.5, STL, flange=0.12, parent=gs)
    W.spar('Задний лонжерон', XR, YN, 12.5, STL, flange=0.12, parent=gs)
    W.spar('Вспомогательный лонжерон (задняя стенка)', 0.72, 2.75, 12.3, FR, flange=0.05, parent=gs)
    W.rib('Бортовая нервюра', 1.47, 0.0, 0.995, STL, thick=0.03, parent=gs, nx=16)
    W.rib('Нервюра по борту мотогондолы', YN, 0.0, 0.74, STL, thick=0.03, parent=gs, nx=14)
    us = [float(u) for u in np.arange(YN + 0.55, 12.45, 0.55)]
    for u in us:
        W.rib('Нервюра', u, 0.015, 0.72, FR, parent=gs, nx=12)
    for u in us[::2]:
        rib_holes(W, u, (0.30, 0.46), 'Отверстия облегчения', gs, kr=0.24)
    wing_stringers(W, [(xc, f, YN, 12.3 - (xc - 0.2) * 3) for xc in (0.24, 0.32, 0.40, 0.48, 0.56) for f in (1, -1)], gs)
    # силовые рамы лонжеронов вокруг двигателя (двигатель проходит сквозь кессон у корня)
    for xc, nmr in ((XF, 'передняя'), (XR, 'задняя')):
        sp = W.st(YE)[0] + xc * W.st(YE)[1]
        annulus_x(f'Силовая рама лонжерона вокруг двигателя ({nmr})', sp, (side * YE, ZE), 0.56, 0.70, 0.08, STL, parent=gs, seg=40)
        p_in = np.array(W.pt(1.47, xc, 1)); p_out = np.array(W.pt(YN, xc, 1))
        for f in (1, -1):
            a = np.array(W.pt(1.47, xc, f, 0.02)); b_ = np.array(W.pt(YN, xc, f, 0.02))
            cyl(f'Пояс лонжерона над рамой', tuple(a), tuple(b_), 0.03, STL, seg=8, parent=gs)
    # кессон-баки между лонжеронами
    gk = group('Топливные баки-кессоны', (0, side * 0.3, -0.45), g)
    Wk = WSurf([(u, le, c, z, t * 0.82) for (u, le, c, z, t) in WING], side=side)
    for u0, u1, k in ((YN + 0.15, 5.6, 1), (5.7, 8.3, 2), (8.4, 10.4, 3)):
        Wk.solid(f'Бак-кессон № {k}', u0, u1, XF + 0.02, XR - 0.02, TANK, parent=gk, nx=10)
        p = np.array(W.pt((u0 + u1) / 2, 0.40, 1, -0.002))
        cyl('Заливная горловина', tuple(p - np.array([0, 0, 0.05])), tuple(p + np.array([0, 0, 0.02])), 0.06, STL, seg=12, parent=gk)
    # рельсы закрылков и кронштейны навески
    gr = group('Рельсы закрылков и кронштейны элеронов', (0, 0, -0.3), g)
    RL = []
    for u in (3.1, 3.7, 5.3, 6.5, 7.8):
        a = np.array(W.pt(u, 0.70, -1, 0.02)); b_ = np.array(W.pt(u, 0.96, -1, 0.0)) - np.array([0, 0, 0.14])
        RL.append((tuple(a), tuple(b_), 0.03))
    cyls('Рельсы закрылков', RL, STL, seg=8, parent=gr)
    boxes('Обтекатели рельсов', [((r[1][0] + 0.1, r[1][1], r[1][2] + 0.03), (0.6, 0.10, 0.10)) for r in RL], METAL[1], parent=gr)
    for u in (8.8, 10.4, 11.9):
        p = np.array(W.pt(u, XH, -1, 0.0))
        box('Кронштейн навески элерона', tuple(p + np.array([0.02, 0, -0.03])), (0.18, 0.04, 0.10), STL, parent=gr)
    # набор гондолы шасси
    gg = group('Набор гондолы шасси', (0, side * 0.2, -0.6), g)
    zg = wz(YG) - 0.50
    for s in (14.4, 15.2, 16.4, 17.4, 18.3):
        r = float(np.interp(s, [13.9, 14.5, 16.0, 17.6, 18.6], [0.08, 0.40, 0.48, 0.42, 0.10]))
        annulus_x('Шпангоут гондолы', s, (side * YG, zg), r - 0.06, r - 0.01, 0.03, FR, parent=gg, seg=24)
    for a in (0.7, PI - 0.7):
        tube('Стрингер гондолы', [(-s, side * YG + (float(np.interp(s, [13.9, 14.5, 16.0, 17.6, 18.6], [0.08, 0.40, 0.48, 0.42, 0.10])) - 0.04) * math.cos(a),
                                   zg + (float(np.interp(s, [13.9, 14.5, 16.0, 17.6, 18.6], [0.08, 0.40, 0.48, 0.42, 0.10])) - 0.04) * math.sin(a)) for s in np.linspace(14.2, 18.4, 8)], 0.02, FR, seg=6, parent=gg)
    boxes('Узлы навески основной опоры', [((-15.45, side * YG + d, zg + 0.38), (0.20, 0.06, 0.14)) for d in (-0.22, 0.22)], STL, parent=gg)
    # механизация
    gm = group('Механизация ' + ('левого' if side > 0 else 'правого') + ' крыла', (-0.5, side * 0.7, 0.1), g_mech)
    for (u0, u1), nmf in ((FLAP_I, 'Внутренний закрылок'), (FLAP_O, 'Внешний закрылок')):
        W.solid(nmf + ': дефлектор', u0 + 0.02, u1 - 0.02, XH + 0.005, 0.80, METAL[2], parent=gm, nx=10)
        W.solid(nmf + ': основное звено', u0 + 0.02, u1 - 0.02, 0.805, 0.995, METAL[2], parent=gm, nx=10)
    split_surface(W, 'Элерон', AIL[0], AIL[1], XH + 0.005, AIL_TAB, METAL[0], gm)
    for u0, u1 in SPOIL:
        sp_ = W.patch('Интерцептор', u0, u1, 0.60, 0.735, 1, METAL[1], parent=gm, inset=-0.008, nx=6, nu=3)
        W.patch('Интерцептор (нижняя сторона)', u0, u1, 0.60, 0.735, 1, STL, parent=sp_, inset=0.004, nx=6, nu=3)
        p = np.array(W.pt((u0 + u1) / 2, 0.64, 1, 0.05)); q = np.array(W.pt((u0 + u1) / 2, 0.60, -1, 0.06))
        cyl('Цилиндр интерцептора', tuple(q), tuple(p), 0.025, STL, seg=8, parent=sp_)
for side in (1, -1):
    W = WS[side]; g = [o for o in bpy.data.objects if o.name.startswith(f'0{5 if side > 0 else 6} • ')][0]
    gp = group('Топливопроводы и проводка управления', (0, side * 0.2, -0.3), g)
    a = np.array(W.pt(4.0, XR - 0.04, -1, 0.06)); b_ = np.array([-12.9, side * (YE + 0.30), ZE - 0.35])
    tube('Топливопровод к двигателю', [tuple(a), tuple((a + b_) / 2 + np.array([0, 0, -0.05])), tuple(b_)], 0.022, PIPE, seg=8, parent=gp, n=10)
    tube('Трубопровод кольцевания баков', [W.pt(u, XR - 0.04, -1, 0.06) for u in np.linspace(YN, 10.3, 6)], 0.018, PIPE, seg=6, parent=gp)
    tube('Тяга управления элероном', [W.pt(u, XR + 0.03, -1, 0.10) for u in np.linspace(1.6, 9.6, 6)], 0.014, STL, seg=6, parent=gp)
    cyls('Качалки тяги', [(W.pt(u, XR + 0.03, -1, 0.04), W.pt(u, XR + 0.03, 1, 0.04), 0.012) for u in np.linspace(3.2, 9.6, 5)], STL, seg=6, parent=gp)
    for (u0, u1) in (FLAP_I, FLAP_O):
        for u in (u0 + 0.3, u1 - 0.3):
            cyl('Винтовой подъёмник закрылка', W.pt(u, XR + 0.02, 1, 0.08), W.pt(u, XH - 0.01, -1, 0.06), 0.025, STL, seg=8, parent=gp)
    tube('Трансмиссия закрылков', [W.pt(u, XR + 0.02, 1, 0.08) for u in np.linspace(1.6, FLAP_O[1] - 0.3, 6)], 0.016, STL, seg=6, parent=gp)
EXT.append(('Крыло', WS[1].pt(7.4, 0.30, 1), 'Стреловидное крыло (около 35° по четверти хорд) с небольшим отрицательным поперечным V. Кессон из двух лонжеронов с баками-кессонами, на верхней поверхности два аэродинамических гребня.'))
EXT.append(('Механизация крыла', WS[-1].pt(6.0, 0.70, 1), 'Двухщелевые закрылки по обе стороны гондолы шасси, снаружи — элероны с триммерами. Перед закрылками на верхней поверхности стоят интерцепторы.'))

# ---------------------------------------------------------------- оперение
g_emp = group('07 • Оперение', (-4.5, 0, 2.2))
FIN = [(3.6, 25.34, 3.61, 0, 0.11), (4.0, 25.66, 3.44, 0, 0.11), (5.0, 26.45, 3.07, 0, 0.105), (6.5, 27.63, 2.50, 0, 0.10), (8.0, 28.82, 1.90, 0, 0.09), (8.12, 28.96, 1.76, 0, 0.08)]
F = WSurf(FIN, vertical=True)
FILLET = WSurf([(4.05, 21.9, 7.1, 0, 0.022), (4.30, 23.2, 5.95, 0, 0.035), (4.55, 24.9, 4.33, 0, 0.07), (4.80, 26.0, 3.33, 0, 0.10)], vertical=True)
XRUD = 0.70; RUD = (3.95, 7.92); RUD_TAB = (4.35, 5.6)
gk = group('Киль', (0, 0, 0.9), g_emp)
for xc in (0.16, 0.65): F.spar('Лонжерон киля', xc, 3.7, 8.0, STL, parent=gk, flange=0.08)
for u in np.arange(4.2, 8.0, 0.42):
    F.rib('Нервюра киля', float(u), 0.02, XRUD - 0.01, FR, parent=gk, nx=10)
for u in np.arange(4.2, 8.0, 0.84): rib_holes(F, float(u), (0.36,), 'Отверстия облегчения', gk, kr=0.25)
F.rib('Законцовочная нервюра киля', 8.0, 0.0, 0.99, STL, thick=0.03, parent=gk, nx=12)
wing_stringers(F, [(xc, f, 3.8, 7.9) for xc in (0.3, 0.45) for f in (1, -1)], gk, name='Стрингеры киля')
grd = group('Руль направления', (-0.7, 0, 0.3), g_emp)
split_surface(F, 'Руль направления', RUD[0], RUD[1], XRUD + 0.006, RUD_TAB, METAL[2], grd)
for u in (4.3, 5.6, 6.9):
    p = np.array(F.pt(u, XRUD, 1, 0.0)); box('Кронштейн навески руля', (p[0] + 0.03, 0.0, u), (0.16, 0.10, 0.04), STL, parent=gk)
cyl('Качалка руля направления', (-28.9, 0.0, 3.75), (-28.9, 0.0, 4.05), 0.03, STL, seg=8, parent=grd)
ZS = 3.40
def ssz(y): return ZS + y * 0.025
STAB = [(0.3, 24.05, 3.74, ssz(0.3), 0.10), (1.5, 25.17, 3.21, ssz(1.5), 0.10), (4.75, 28.24, 1.75, ssz(4.75), 0.09), (5.05, 28.52, 1.30, ssz(5.05), 0.08)]
XELV = 0.68; ELV = (1.30, 4.85); ELV_TAB = (2.1, 3.3)
gst = group('Стабилизатор', (0, 0, 0.6), g_emp)
gel = group('Рули высоты', (-0.7, 0, 0.3), g_emp)
TS = {}
for side in (1, -1):
    S = WSurf(STAB, side=side); TS[side] = S
    S.spar('Передний лонжерон стабилизатора', 0.18, 0.0, 4.95, STL, parent=gst, flange=0.08)
    S.spar('Задний лонжерон стабилизатора', 0.64, 0.0, 4.95, STL, parent=gst, flange=0.08)
    for u in np.arange(0.6, 4.9, 0.42): S.rib('Нервюра стабилизатора', float(u), 0.02, XELV - 0.01, FR, parent=gst, nx=10)
    S.rib('Законцовочная нервюра', 4.95, 0.0, 0.99, STL, thick=0.03, parent=gst, nx=12)
    for u in np.arange(0.6, 4.6, 0.84): rib_holes(S, float(u), (0.36,), 'Отверстия облегчения', gst, kr=0.25)
    split_surface(S, 'Руль высоты', ELV[0], ELV[1], XELV + 0.006, ELV_TAB, METAL[2], gel)
cyls('Узлы крепления стабилизатора', [((-s, 0.55, ZS), (-s, -0.55, ZS), 0.05) for s in (25.9, 28.0)], STL, seg=12, parent=gst)

# ---------------------------------------------------------------- двигатели Д-20П
g_eng = group('08 • Двигатели Д-20П', (0, 0, -1.3))
g_in = group('14 • Воздухозаборники и вентиляторы', (1.6, 0, -1.3))
S_LIP, S_FAN = 8.90, 11.0
NAC = [(8.86, 0.53), (8.95, 0.585), (9.4, 0.615), (11.0, 0.625), (13.0, 0.615), (15.5, 0.58), (17.5, 0.52), (19.0, 0.46), (19.62, 0.43)]
for sg, nm in ((1, 'левый'), (-1, 'правый')):
    AX = (sg * YE, ZE)
    ac = 0.35 if sg > 0 else PI - 0.35                       # вырез в корпусах — наружу и вверх
    A0, A1 = ac + 1.05, ac - 1.05 + 2 * PI
    ge = group(f'Двигатель Д-20П {nm}', (0, sg * 1.0, 0), g_eng)
    gi = group(f'Входное устройство {"левого" if sg > 0 else "правого"} двигателя', (0, sg * 0.4, 0), g_in)
    shell('Канал воздухозаборника (с вырезом)', [(8.92, 0.50), (9.6, 0.49), (10.4, 0.48), (10.95, 0.475)], AX, DARK, A0, A1, seg=36, parent=gi)
    revolve('Кок вентилятора', [(10.72, 0.0), (10.78, 0.07), (10.90, 0.13), (11.05, 0.165)], AX, ALU, seg=28, parent=gi)
    blades('Входной направляющий аппарат', 10.96, AX, 0.16, 0.475, 20, 0.07, 0.15, ALU, parent=gi, thick=0.012)
    annulus_x('Передний фланец корпуса', 10.93, AX, 0.475, 0.51, 0.025, STL, parent=gi, seg=48)
    fan_blades('Лопатки 1-й ступени вентилятора', 11.09, AX, 0.165, 0.468, 26, 0.12, BLADE, parent=gi)
    revolve('Диск 1-й ступени', [(11.04, 0.165), (11.14, 0.175)], AX, STL, seg=28, parent=gi)
    # вентилятор (КНД): ещё две ступени
    gf = group('Вентилятор (компрессор низкого давления, 3 ступени)', (0.15, 0, 0), ge)
    for k, (s, r0, r1, n) in enumerate(((11.31, 0.185, 0.452, 30), (11.51, 0.205, 0.437, 34))):
        fan_blades(f'Лопатки {k + 2}-й ступени вентилятора', s, AX, r0, r1, n, 0.10, BLADE, parent=gf, twist=0.7)
    for s, r0, r1 in ((11.20, 0.178, 0.462), (11.41, 0.196, 0.445), (11.60, 0.215, 0.43)):
        blades('Спрямляющий аппарат', s, AX, r0, r1, 40, 0.06, -0.5, ALU, parent=gf)
    revolve('Барабан ротора КНД', [(11.05, 0.17), (11.3, 0.185), (11.6, 0.215), (11.66, 0.22)], AX, STL, seg=28, parent=gf)
    shell('Корпус вентилятора (с вырезом)', [(10.95, 0.485), (11.3, 0.47), (11.66, 0.455)], AX, ALU, A0, A1, seg=40, parent=gf)
    annulus_x('Фланец корпуса вентилятора', 11.66, AX, 0.45, 0.49, 0.02, STL, parent=gf, seg=48)
    # разделитель потоков, наружный контур, газогенератор
    gc = group('Компрессор высокого давления (8 ступеней)', (0.0, 0, 0), ge)
    revolve('Разделитель потоков', [(11.66, 0.30), (11.70, 0.33), (11.80, 0.335)], AX, ALU, seg=36, parent=gc)
    S_K = np.linspace(11.80, 12.62, 8)
    for k, s in enumerate(S_K):
        r0 = 0.165 + 0.04 * k / 7; r1 = 0.315 - 0.045 * k / 7
        blades(f'Рабочие лопатки КВД, ступень {k + 1}', s, AX, r0, r1, 40, 0.045, 0.75, BLADE, parent=gc, thick=0.005)
        blades('Направляющие лопатки КВД', s + 0.05, AX, r0 + 0.01, r1, 44, 0.035, -0.6, ALU, parent=gc, thick=0.005)
    revolve('Барабан ротора КВД', [(11.75, 0.16), (12.2, 0.18), (12.66, 0.205)], AX, STL, seg=28, parent=gc)
    shell('Корпус КВД (с вырезом)', [(11.80, 0.335), (12.2, 0.31), (12.66, 0.285)], AX, ENG, A0, A1, seg=36, parent=gc)
    for s in (11.95, 12.25, 12.55):
        tube('Кольцевой коллектор перепуска', [(-s, AX[0] + 0.345 * math.cos(a), ZE + 0.345 * math.sin(a)) for a in np.linspace(A0, A1, 30)], 0.012, PIPE, seg=6, parent=gc)
    gb_ = group('Камера сгорания (12 жаровых труб)', (-0.1, 0, 0), ge)
    shell('Корпус камеры сгорания (с вырезом)', [(12.66, 0.30), (12.75, 0.335), (13.15, 0.335), (13.30, 0.31)], AX, ENG, A0, A1, seg=36, parent=gb_)
    revolve('Внутренний кожух камеры', [(12.66, 0.17), (13.3, 0.15)], AX, HOT, seg=24, parent=gb_)
    for k in range(12):
        a = 2 * PI * (k + 0.5) / 12; ca, sa = math.cos(a), math.sin(a)
        p0 = np.array([-12.72, AX[0] + 0.245 * ca, ZE + 0.245 * sa]); p1 = np.array([-13.25, AX[0] + 0.235 * ca, ZE + 0.235 * sa])
        tube(f'Жаровая труба {k + 1}', [tuple(p0 + (p1 - p0) * t) for t in np.linspace(0, 1, 6)],
             lambda t: 0.042 * (0.55 + t * 4.5) if t < 0.1 else (0.042 if t < 0.8 else 0.042 - (t - 0.8) * 0.06), HOT, seg=10, parent=gb_)
        cyl('Форсунка', tuple(p0 + np.array([0.06, 0, 0])), tuple(p0), 0.012, STL, seg=6, parent=gb_)
    tube('Топливный коллектор', [(-12.70, AX[0] + 0.36 * math.cos(a), ZE + 0.36 * math.sin(a)) for a in np.linspace(0, 2 * PI, 40, endpoint=False)], 0.011, PIPE, seg=6, parent=gb_, closed=True)
    for k in (2, 8):
        a = 2 * PI * (k + 0.5) / 12; q = np.array([-12.85, AX[0], ZE]); out = np.array([0, math.cos(a), math.sin(a)])
        cyl('Свеча зажигания', tuple(q + out * 0.31), tuple(q + out * 0.40), 0.014, STL, seg=8, parent=gb_)
    gt_ = group('Турбины: ТВД 1 ступень, ТНД 2 ступени', (-0.25, 0, 0), ge)
    blades('Сопловой аппарат ТВД', 13.33, AX, 0.16, 0.29, 36, 0.04, -0.7, HOT, parent=gt_)
    blades('Рабочие лопатки ТВД', 13.40, AX, 0.165, 0.29, 56, 0.035, 0.8, BLADE, parent=gt_)
    blades('Сопловой аппарат ТНД 1', 13.48, AX, 0.17, 0.31, 36, 0.04, -0.7, HOT, parent=gt_)
    blades('Рабочие лопатки ТНД 1', 13.55, AX, 0.175, 0.315, 50, 0.04, 0.8, BLADE, parent=gt_)
    blades('Сопловой аппарат ТНД 2', 13.62, AX, 0.18, 0.325, 36, 0.04, -0.7, HOT, parent=gt_)
    blades('Рабочие лопатки ТНД 2', 13.69, AX, 0.18, 0.33, 46, 0.045, 0.8, BLADE, parent=gt_)
    for s, r in ((13.40, 0.165), (13.55, 0.175), (13.69, 0.18)):
        revolve('Диск турбины', [(s - 0.02, r), (s + 0.02, r)], AX, STL, seg=28, parent=gt_, cap0=True, cap1=True)
    shell('Корпус турбин (с вырезом)', [(13.30, 0.31), (13.5, 0.325), (13.75, 0.34)], AX, HOT, A0, A1, seg=36, parent=gt_)
    # наружный контур и смеситель
    gm_ = group('Наружный контур и смеситель', (0, sg * 0.2, 0), ge)
    shell('Корпус наружного контура (с вырезом)', [(11.66, 0.47), (12.5, 0.465), (13.4, 0.455), (14.05, 0.445)], AX, ALU, A0, A1, seg=40, parent=gm_)
    for s in (12.3, 13.3):
        annulus_x('Силовое кольцо наружного контура', s, AX, 0.455, 0.49, 0.03, STL, parent=gm_, seg=48)
    revolve('Выходной конус', [(13.75, 0.20), (13.95, 0.17), (14.25, 0.08), (14.38, 0.0)], AX, HOT, seg=28, parent=gm_)
    for k in range(12):
        a = 2 * PI * k / 12
        q = [(13.78, 0.33), (14.08, 0.40), (14.08, 0.24), (13.78, 0.27)]
        plate('Лепесток смесителя', [(-s, AX[0] + r * math.cos(a), ZE + r * math.sin(a)) for s, r in q], 0.012, HOT, normal=(0, -math.sin(a), math.cos(a)), parent=gm_)
    # коробка приводов и агрегаты под двигателем
    ga = group('Коробка приводов и агрегаты', (0, 0, -0.35), ge)
    zg = ZE - 0.53
    obox('Коробка приводов', (-12.15, AX[0], zg), (1, 0, 0), (0, 1, 0), (0.75, 0.34, 0.11), ENG, parent=ga)
    cyl('Вертикальная рессора привода', (-11.80, AX[0], zg + 0.05), (-11.80, AX[0], ZE - 0.20), 0.025, STL, seg=8, parent=ga)
    cyl('Воздушный стартёр', (-11.72, AX[0] + 0.10, zg - 0.02), (-11.42, AX[0] + 0.10, zg - 0.02), 0.07, STL, seg=14, parent=ga)
    cyl('Генератор', (-12.30, AX[0] - 0.12, zg + 0.0), (-12.62, AX[0] - 0.12, zg + 0.0), 0.065, ENG, seg=14, parent=ga)
    cyl('Топливный насос-регулятор', (-12.40, AX[0] + 0.12, zg - 0.02), (-12.62, AX[0] + 0.12, zg - 0.02), 0.055, STL, seg=12, parent=ga)
    cyl('Гидронасос', (-12.0, AX[0] - 0.12, zg - 0.03), (-11.85, AX[0] - 0.12, zg - 0.03), 0.05, EQ, seg=12, parent=ga)
    revolve('Маслобак', [(12.8, 0.02), (12.84, 0.08), (13.25, 0.085), (13.30, 0.02)], (AX[0] + sg * 0.32, ZE - 0.40), STL, seg=14, parent=ga, cap0=True, cap1=True)
    tube('Маслопровод', [(-12.85, AX[0] + sg * 0.30, ZE - 0.44), (-12.6, AX[0] + sg * 0.2, zg + 0.02), (-12.45, AX[0] + 0.05, zg + 0.05)], 0.01, PIPE, seg=6, parent=ga, n=10)
    tube('Топливопровод к коллектору', [(-12.62, AX[0] + 0.12, zg - 0.02), (-12.70, AX[0] + 0.25, ZE - 0.45), (-12.70, AX[0] + 0.30, ZE - 0.30)], 0.011, PIPE, seg=6, parent=ga, n=10)
    tube('Трубопровод отбора воздуха', [(-12.55, AX[0] - sg * 0.25, ZE + 0.40), (-12.3, AX[0] - sg * 0.42, ZE + 0.36), (-11.6, AX[0] - sg * 0.55, ZE + 0.30)], 0.03, PIPE, seg=8, parent=ga, n=12)
    # узлы подвески к силовым рамам лонжеронов
    cyls('Передние цапфы подвески', [((-11.85, AX[0] + d * 0.48, ZE), (-11.85, AX[0] + d * 0.60, ZE), 0.035) for d in (1, -1)], STL, seg=10, parent=ge)
    cyls('Задние тяги подвески', [((-13.4, AX[0], ZE + 0.46), (-14.0, AX[0] + d * 0.2, ZE + 0.56), 0.02) for d in (1, -1)], STL, seg=8, parent=ge)
    # удлинительная труба и сопло
    gp_ = group('Удлинительная труба и сопло', (-1.2, 0, 0), ge)
    PIPE_P = [(14.05, 0.445), (14.4, 0.44), (16.0, 0.425), (18.0, 0.40), (19.45, 0.38)]
    revolve('Удлинительная труба', PIPE_P, AX, HOT2, seg=40, parent=gp_)
    revolve('Реактивное сопло', [(19.45, 0.38), (19.55, 0.372), (19.66, 0.365)], AX, ENG, seg=40, parent=gp_)
    annulus_x('Фланец трубы', 14.06, AX, 0.44, 0.48, 0.025, STL, parent=gp_, seg=48)
    for s in (15.4, 16.8, 18.2):
        r = float(np.interp(s, [p[0] for p in PIPE_P], [p[1] for p in PIPE_P])) + 0.02
        revolve('Хомут подвески трубы', [(s - 0.02, r), (s + 0.02, r)], AX, STL, seg=36, parent=gp_)
        cyl('Подвеска трубы', (-s, AX[0], ZE + r), (-s, AX[0], ZE + r + 0.06), 0.018, STL, seg=6, parent=gp_)
EXT.append(('Двигатели Д-20П', (-13.0, YE + 0.66, ZE + 0.05), 'Два двухконтурных Д-20П конструкции П. А. Соловьёва, по 5400 кгс. Трёхступенчатый вентилятор, восьмиступенчатый компрессор высокого давления, камера с двенадцатью жаровыми трубами, турбины 1+2 ступени. Двигатели стоят в корне крыла вплотную к фюзеляжу, реверса тяги нет.'))
EXT.append(('Воздухозаборник', (-S_LIP, YE + 0.30, ZE + 0.42), 'Лобовой воздухозаборник в передней кромке у корня крыла. Канал ведёт прямо к вентилятору, без поворотов.'))

# ---------------------------------------------------------------- шасси
g_gear = group('10 • Шасси', (0, 0, -2.2))
gn = group('Передняя опора', (1.2, 0, 0), g_gear)
SN, RN, ZTOP_N = 3.92, 0.33, ZFL - 0.16
cyls('Траверса крепления стойки', [((-3.80, -0.33, ZTOP_N - 0.05), (-3.80, 0.33, ZTOP_N - 0.05), 0.04)], STL, seg=12, parent=gn)
cyl('Цилиндр амортизатора передней опоры', (-3.80, 0, ZTOP_N - 0.05), (-3.88, 0, 0.78), 0.075, GEAR, seg=18, parent=gn)
cyl('Шток амортизатора', (-3.875, 0, 0.82), (-3.92, 0, 0.42), 0.05, CHROME, seg=16, parent=gn)
cyl('Механизм разворота колёс', (-3.84, 0, 1.25), (-3.84, 0, 1.40), 0.11, STL, seg=18, parent=gn)
box('Траверса оси', (-SN, 0, RN + 0.06), (0.14, 0.22, 0.12), GEAR, parent=gn)
cyl('Ось колёс', (-SN, -0.30, RN), (-SN, 0.30, RN), 0.03, STL, seg=10, parent=gn)
for yy in (0.20, -0.20): wheel('Колесо передней опоры', (-SN, yy, RN), RN, 0.17, TYRE, HUB, seg=26, parent=gn)
cyls('Шлиц-шарнир', [((-3.83, 0.0, 1.0), (-3.70, 0.0, 0.85), 0.015), ((-3.70, 0.0, 0.85), (-3.90, 0.0, 0.62), 0.015)], STL, seg=6, parent=gn)
cyls('Складывающийся подкос', [((-3.83, 0, 1.30), (-4.25, 0, 1.75), 0.03), ((-4.25, 0, 1.75), (-4.62, 0, ZTOP_N - 0.06), 0.03)], GEAR, seg=10, parent=gn)
cyl('Цилиндр уборки передней опоры', (-3.82, 0.12, 1.55), (-3.25, 0.12, ZTOP_N - 0.06), 0.03, STL, seg=10, parent=gn)
cyl('Фара', (-3.70, 0.0, 1.62), (-3.62, 0.0, 1.62), 0.07, mat('Стекло фары', (0.9, 0.9, 0.8), 0.5, 0.1), seg=14, parent=gn)
for sg in (1, -1):
    gd = group('Створка ниши передней опоры', (0, sg * 0.25, 0), gn)
    y0 = sg * 0.37
    plate('Створка ниши передней опоры', [(-NOSEBAY[0] - 0.05, y0, 1.53), (-NOSEBAY[1] + 0.05, y0, 1.46), (-NOSEBAY[1] + 0.05, sg * 0.41, 1.02), (-NOSEBAY[0] - 0.05, sg * 0.41, 1.05)], 0.012, METAL[1], normal=(0, 1, 0), parent=gd)
    cyls('Петли створки', [((-s, y0, 1.53), (-s - 0.08, y0, 1.53), 0.014) for s in (3.4, 4.3)], STL, seg=8, parent=gd)
EXT.append(('Шасси', (-16.0, YG + 0.55, 0.65), 'Основные опоры с четырёхколёсными тележками убираются назад в гондолы на крыле, тележка при уборке переворачивается. Передняя опора — со спаренными управляемыми колёсами.'))
# основные опоры: стойка с амортизатором, тележка 2×2, подкосы, цилиндр уборки, створки
SP_, ZP_ = 15.45, wz(YG) - 0.12          # ось поворота стойки
SB_, ZB_ = 15.95, 0.60                    # узел тележки
RW = 0.43; DB = 0.48
for side in (1, -1):
    gm = group('Основная опора ' + ('левая' if side > 0 else 'правая'), (0, side * 0.9, 0), g_gear)
    y = side * YG
    cyl('Ось поворота стойки', (-SP_, y - 0.26, ZP_), (-SP_, y + 0.26, ZP_), 0.05, STL, seg=14, parent=gm)
    cyl('Траверса стойки', (-SP_, y - 0.22, ZP_ - 0.03), (-SP_ - 0.05, y, ZP_ - 0.25), 0.05, GEAR, seg=12, parent=gm)
    cyl('Траверса стойки', (-SP_, y + 0.22, ZP_ - 0.03), (-SP_ - 0.05, y, ZP_ - 0.25), 0.05, GEAR, seg=12, parent=gm)
    cyl('Цилиндр амортизатора', (-SP_ - 0.05, y, ZP_ - 0.15), (-15.82, y, 1.02), 0.105, GEAR, seg=20, parent=gm)
    cyl('Шток амортизатора', (-15.80, y, 1.08), (-SB_, y, ZB_ + 0.04), 0.075, CHROME, seg=18, parent=gm)
    cyls('Шлиц-шарнир', [((-15.78, y + side * 0.11, 1.15), (-15.62, y + side * 0.11, 0.95), 0.018), ((-15.62, y + side * 0.11, 0.95), (-15.90, y + side * 0.11, 0.70), 0.018)], STL, seg=6, parent=gm)
    box('Балка тележки', (-SB_, y, ZB_ - 0.08), (2 * DB + 0.2, 0.14, 0.14), GEAR, parent=gm)
    cyl('Шарнир тележки', (-SB_, y - 0.14, ZB_ - 0.04), (-SB_, y + 0.14, ZB_ - 0.04), 0.06, STL, seg=12, parent=gm)
    for ds in (-DB, DB):
        cyl('Ось колёс тележки', (-SB_ + ds, y - 0.42, RW), (-SB_ + ds, y + 0.42, RW), 0.04, STL, seg=10, parent=gm)
        box('Узел оси', (-SB_ + ds, y, RW + 0.06), (0.18, 0.18, 0.16), GEAR, parent=gm)
        for yy in (-0.30, 0.30):
            wheel('Колесо тележки с тормозом', (-SB_ + ds, y + yy, RW), RW, 0.24, TYRE, HUB, seg=28, parent=gm)
            cyl('Тормозной пакет', (-SB_ + ds, y + yy * 0.55, RW), (-SB_ + ds, y + yy * 0.62, RW), 0.24, STL, seg=18, parent=gm)
        cyl('Тормозная тяга', (-SB_ + ds * 0.5, y + side * 0.09, ZB_ - 0.02), (-SB_ + ds, y + side * 0.09, RW + 0.12), 0.015, STL, seg=6, parent=gm)
    cyl('Стабилизирующий амортизатор тележки', (-15.85, y - side * 0.10, 1.25), (-SB_ - 0.40, y - side * 0.10, ZB_ - 0.02), 0.03, STL, seg=8, parent=gm)
    # складывающийся подкос: от средней части стойки вперёд-вверх к гондоле
    pk = np.array([-15.20, y, 1.32]); top = np.array([-14.55, y, ZP_ - 0.05]); mid = np.array([-15.66, y, 1.30])
    cyls('Складывающийся подкос', [(tuple(mid), tuple(pk), 0.04), (tuple(pk), tuple(top), 0.04)], GEAR, seg=12, parent=gm)
    cyl('Замок подкоса', tuple(pk + np.array([0, -0.08, 0])), tuple(pk + np.array([0, 0.08, 0])), 0.05, STL, seg=10, parent=gm)
    cyl('Цилиндр уборки', (-16.6, y + side * 0.14, ZP_ - 0.02), (-15.95, y + side * 0.14, ZP_ - 0.30), 0.045, STL, seg=12, parent=gm)
    cyl('Шток цилиндра уборки', (-15.95, y + side * 0.14, ZP_ - 0.30), (-15.62, y + side * 0.14, ZP_ - 0.45), 0.022, CHROME, seg=8, parent=gm)
    # щитки на стойке и створки щели в гондоле
    zg = wz(YG) - 0.50
    for d in (1, -1):
        gd = group('Створка щели гондолы', (0, d * 0.2, -0.1), gm)
        yh = y + d * 0.17
        zt_ = zg - math.sqrt(max(0.47 ** 2 - 0.17 ** 2, 0.01))
        plate('Створка щели гондолы', [(-15.08, yh, zt_), (-16.22, yh, zt_), (-16.20, yh + d * 0.04, zt_ - 0.36), (-15.10, yh + d * 0.04, zt_ - 0.36)], 0.012, METAL[1], normal=(0, 1, 0), parent=gd)
        cyls('Петли створки', [((-s_, yh, zt_ + 0.01), (-s_ - 0.08, yh, zt_ + 0.01), 0.014) for s_ in (15.2, 16.0)], STL, seg=8, parent=gd)


# ---------------------------------------------------------------- обшивка с окраской «Аэрофлота»
g_skin = group('12 • Обшивка', (0, 0, 0)); g_cut = group('13 • Обшивка разреза', (0, 0, 0))
BANDS = [(0.0, 0.45), (0.45, 0.95), (0.95, 1.6), (1.6, 2.3), (2.3, 2.85), (2.85, 3.4), (3.4, 4.0), (4.0, 4.75), (4.75, 6.1), (6.1, 7.6), (7.6, 10.4),
         (10.4, 13.4), (13.4, 16.9), (16.9, 19.4), (19.4, SPLIT), (SPLIT, 23.3), (23.3, 25.0), (25.0, 26.7), (26.7, 28.3), (28.3, 29.4), (29.4, 30.3)]
TOPA, SIDEB = 0.42, 0.12
PIECES = [('верх левая', TOPA, PI / 2, 'w'), ('верх правая', PI / 2, PI - TOPA, 'w'), ('борт правый', PI - TOPA, PI + SIDEB, 's'),
          ('низ правая', PI + SIDEB, 1.5 * PI, 'm'), ('низ левая', 1.5 * PI, 2 * PI - SIDEB, 'm'), ('борт левый', -SIDEB, TOPA, 's')]
NAVGL = 0.95                                 # остеклённый нос штурмана до s = 0,95
NAV_TOP = (PI / 2 - 0.62, PI / 2 + 0.62)
WSCR = [(2.88, 3.38, PI / 2 + 0.05, PI / 2 + 0.62), (2.88, 3.38, PI / 2 - 0.62, PI / 2 - 0.05), (3.44, 3.95, PI / 2 + 0.70, PI / 2 + 1.05), (3.44, 3.95, PI / 2 - 1.05, PI / 2 - 0.70)]
HOLES = list(WSCR) + [(NOSEBAY[0], NOSEBAY[1], 1.5 * PI - 0.26, 1.5 * PI + 0.26), (AIRBRAKE[0], AIRBRAKE[1], 1.5 * PI - 0.36, 1.5 * PI + 0.36)]
def rect_sub(R, H):
    out = []
    for (a0, a1, b0, b1) in R:
        h0, h1, g0, g1 = H
        if h1 <= a0 or h0 >= a1 or g1 <= b0 or g0 >= b1: out.append((a0, a1, b0, b1)); continue
        if h0 > a0: out.append((a0, h0, b0, b1))
        if h1 < a1: out.append((h1, a1, b0, b1))
        m0, m1 = max(a0, h0), min(a1, h1)
        if g0 > b0: out.append((m0, m1, b0, g0))
        if g1 < b1: out.append((m0, m1, g1, b1))
    return [r for r in out if r[1] - r[0] > 0.02 and r[3] - r[2] > 0.02]
def cut_rule(nm, s0, s1): return (nm.endswith('левая') or nm.endswith('левый')) and s0 >= 2.85 - 1e-6 and s1 <= 28.3 + 1e-6
FP = {}
k = 0
for (s0, s1) in BANDS:
    for nm, t0, t1, kind in PIECES:
        if s1 <= NAVGL + 1e-6 and not (t0 < PI / 2 < t1): continue
        R = [(s0, s1, t0, t1)]
        if s1 <= NAVGL + 1e-6: R = [(s0, s1, max(t0, NAV_TOP[0]), min(t1, NAV_TOP[1]))]
        for H in HOLES:
            for sh in (-2 * PI, 0, 2 * PI): R = rect_sub(R, (H[0], H[1], H[2] + sh, H[3] + sh))
        for (a_s0, a_s1, a0, a1) in R:
            k += 1
            v = outward(B, (a_s0 + a_s1) / 2, (a0 + a1) / 2, 0.8)
            if s0 >= SPLIT - 1e-6: v = v + np.array([-4.0, 0, 0.7])
            elif s1 <= 4.75 + 1e-6: v = v + np.array([1.6, 0, 0.7])
            mt = WHITE[k % 2] if kind in 'ws' else METAL[k % 3]
            name = f'Панель фюзеляжа {k}: {nm}, s {a_s0:.2f}–{a_s1:.2f} м'
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and cut_rule(nm, a_s0, a_s1): continue
                o = bpatch(name, a_s0, a_s1, a0, a1, mt, parent=root, explode=v, gap=0.006)
                FP[(s0, nm, cut)] = o
                rr_ = B.sec(a_s0 + 0.02)[0] / 2
                rp = [(a_s0 + 0.03, th) for th in np.linspace(a0 + 0.03, a1 - 0.03, max(3, int((a1 - a0) * rr_ / 0.16)))]
                rp += [(sx, a0 + 0.025) for sx in np.linspace(a_s0 + 0.15, a_s1 - 0.08, max(2, int((a_s1 - a_s0) / 0.3)))]
                cyls('Заклёпки', [(tuple(np.array(B.pt(sx, th)) - outward(B, sx, th, 0.002)), tuple(np.array(B.pt(sx, th)) + outward(B, sx, th, 0.0035)), 0.007) for sx, th in rp], DOOR, seg=4, parent=o)
                if kind == 's':
                    sd = 1 if nm.endswith('левый') else -1
                    th_m = lambda t: t if sd > 0 else PI - t
                    lo, hi = sorted((th_m(0.03), th_m(0.39)))
                    if a_s1 > 0.6:
                        bpatch('Синяя полоса', max(a_s0, 0.6) + 0.006, a_s1 - 0.006, max(lo, a0), min(hi, a1), BLUE, parent=o, inset=-0.004)
                        lo2, hi2 = sorted((th_m(-0.075), th_m(-0.035)))
                        if a_s1 > 1.2: bpatch('Тонкая синяя полоса', max(a_s0, 1.2) + 0.006, a_s1 - 0.006, max(lo2, a0), min(hi2, a1), BLUE, parent=o, inset=-0.004)
                    WV = []; WF = []; RV = []; RF = []
                    for s in WINS:
                        if s0 <= s < s1:
                            th = th_m(TH_WIN); c = np.array(B.pt(s, th)); n = outward(B, s, th, 1.0)
                            ex_ = np.array([1.0, 0, 0]); up = np.cross(n, ex_) * sd
                            b0 = len(WV); WV.append(tuple(c + n * 0.014))
                            WV += [tuple(c + n * 0.014 + RWIN * (math.cos(a) * ex_ + math.sin(a) * up)) for a in np.linspace(0, 2 * PI, 16, endpoint=False)]
                            WF += [(b0, b0 + 1 + (j + 1) % 16, b0 + 1 + j) for j in range(16)]
                            b1 = len(RV)
                            for rr, lift in ((RWIN, 0.012), (RWIN + 0.035, 0.008)):
                                RV += [tuple(c + n * lift + rr * (math.cos(a) * ex_ + math.sin(a) * up)) for a in np.linspace(0, 2 * PI, 16, endpoint=False)]
                            RF += [(b1 + j, b1 + 16 + j, b1 + 16 + (j + 1) % 16, b1 + (j + 1) % 16) for j in range(16)]
                    if WV:
                        mesh('Иллюминаторы', WV, WF, WIN, parent=o, smooth=False)
                        mesh('Окантовка иллюминаторов', RV, RF, DOOR, parent=o, smooth=False)
                    for d0, d1, dn, dsd in DOORS:
                        if dsd != sd or not (a_s0 - 0.01 <= d0 and d1 <= a_s1 + 0.01): continue
                        t0_, t1_ = th_at(B, (d0 + d1) / 2, ZDOOR[0]), th_at(B, (d0 + d1) / 2, ZDOOR[1])
                        if sd < 0: t0_, t1_ = PI - t1_, PI - t0_
                        dd = bpatch(dn + ' (шов)', d0 - 0.025, d1 + 0.025, t0_ - 0.02, t1_ + 0.02, SEAM, parent=o, inset=-0.0035, nt=14)
                        bpatch(dn, d0, d1, t0_, t1_, WHITE[0], parent=dd, inset=-0.009, nt=14)
                        lo, hi = sorted((th_m(0.03), th_m(0.39)))
                        bpatch('Синяя полоса на двери', d0 + 0.004, d1 - 0.004, lo, hi, BLUE, parent=dd, inset=-0.014, nt=6)
                        hc = np.array(B.pt((d0 + d1) / 2 + 0.2 * sd * 0 - 0.22, th_m(th_at(B, 12, 2.95)), -0.01))
                        box('Ручка двери', tuple(hc), (0.12, 0.03, 0.03), STL, parent=dd)
                        if dn == 'Входная дверь':
                            th = th_m(TH_WIN); c = np.array(B.pt((d0 + d1) / 2, th)); n = outward(B, (d0 + d1) / 2, th, 1.0); ex_ = np.array([1.0, 0, 0]); up = np.cross(n, ex_) * sd
                            V = [tuple(c + n * 0.020)] + [tuple(c + n * 0.020 + 0.12 * (math.cos(a) * ex_ + math.sin(a) * up)) for a in np.linspace(0, 2 * PI, 14, endpoint=False)]
                            mesh('Окно двери', V, [(0, 1 + (j + 1) % 14, 1 + j) for j in range(14)], WIN, parent=dd, smooth=False)
# зализ центроплана: нижняя поверхность фюзеляжа огибает центроплан, проходящий под полом
def fus_bot(s, y):
    w, h, zc = B.sec(s); q = min(abs(y) / (w / 2), 0.9999)
    return zc - h / 2 * (1 - q ** 2.02) ** (1 / 2.02)
def wing_bot(s):
    xc = (s - 9.20) / 7.70
    if xc <= 0 or xc >= 1: return 9.0
    return 1.90 - half_t(xc, 0.105) * 7.70 - 0.012
FS_ = list(np.linspace(8.6, 9.2, 3)) + list(9.2 + 7.7 * (0.5 * (1 - np.cos(np.linspace(0, PI, 16))))[1:]) + [17.4, 17.9]
FY_ = np.linspace(-1.47, 1.47, 23)
for root, cut in ((g_skin, False), (g_cut, True)):
    V = []
    for s_ in FS_:
        for y_ in FY_:
            V.append((-s_, y_, min(fus_bot(s_, y_) - 0.004, wing_bot(s_))))
    mesh('Зализ центроплана', V, grid_faces(len(FS_), len(FY_), flip=False), METAL[1], parent=root, explode=(0, 0, -1.2))
# остекление носа штурмана и кабины пилотов (в обеих версиях обшивки)
for root in (g_skin, g_cut):
    gg = group('Остекление', (1.8, 0, 0.9), root)
    bpatch('Остекление кабины штурмана', 0.0, NAVGL, NAV_TOP[1], NAV_TOP[0] + 2 * PI, GL, parent=gg, inset=-0.002, nt=40, fine=0.08)
    FRM = []
    for th in np.linspace(NAV_TOP[1], NAV_TOP[0] + 2 * PI, 9):
        FRM.append([B.pt(s, th, -0.004) for s in np.linspace(0.02, NAVGL, 8)])
    for s in (0.22, 0.52, NAVGL - 0.01):
        FRM.append([B.pt(s, th, -0.004) for th in np.linspace(NAV_TOP[1], NAV_TOP[0] + 2 * PI, 30)])
    for P in FRM: tube('Переплёт остекления штурмана', P, 0.018, STL, seg=6, parent=gg)
    for s0, s1, t0, t1 in WSCR:
        bpatch('Стекло фонаря пилотов', s0, s1, t0, t1, GL, parent=gg, inset=-0.002, nt=8, fine=0.1)
        for P in ([B.pt(s0, t, -0.004) for t in np.linspace(t0, t1, 8)], [B.pt(s1, t, -0.004) for t in np.linspace(t0, t1, 8)],
                  [B.pt(s, t0, -0.004) for s in np.linspace(s0, s1, 5)], [B.pt(s, t1, -0.004) for s in np.linspace(s0, s1, 5)]):
            tube('Переплёт фонаря', P, 0.022, STL, seg=6, parent=gg)
    tube('Средний переплёт лобовых стёкол', [B.pt(s, PI / 2, -0.006) for s in np.linspace(2.85, 3.42, 5)], 0.03, STL, seg=6, parent=gg)
    # обтекатель радиолокатора под носом, ПВД, антенны, огни
    ga = group('Антенны, ПВД и огни', (0, 0, 0.6), root)
    zb = B.sec(2.3)[2] - B.sec(2.3)[1] / 2
    revolve('Обтекатель антенны радиолокатора', [(1.55, 0.0), (1.70, 0.12), (2.1, 0.22), (2.7, 0.22), (3.05, 0.10), (3.2, 0.0)], (0, zb + 0.08), WHITE[0], seg=24, parent=ga)
    for sd in (1, -1):
        p = np.array(B.pt(1.5, PI / 2 - sd * 1.35 + (0 if sd > 0 else 0), -0.005)) if sd > 0 else np.array(B.pt(1.5, PI / 2 + 1.35, -0.005))
        cyl('Приёмник воздушного давления', tuple(p), tuple(p + np.array([0.45, 0, 0])), 0.016, STL, seg=8, parent=ga)
    mast = np.array(B.pt(3.45, PI / 2, -0.004))
    cyl('Мачта антенны', tuple(mast), tuple(mast + np.array([0.08, 0, 0.36])), 0.018, STL, seg=8, parent=ga)
    tube('Антенный провод', [tuple(mast + np.array([0.08, 0, 0.36])), (-28.95, 0, 8.06)], 0.005, BLK, seg=4, parent=ga)
    pp = np.array(B.pt(4.40, PI / 2, -0.004)); obox('Штыревая антенна', tuple(pp + np.array([-0.05, 0, 0.08])), (1, 0, 0.6), (0, 1, 0), (0.22, 0.02, 0.05), STL, parent=ga)
    bpatch('Обтекатель антенны', 11.3, 13.8, PI / 2 - 0.10, PI / 2 + 0.10, METAL[2], parent=ga, inset=-0.05, nt=5)
    for s, th in ((14.5, PI / 2), (16.0, 1.5 * PI)):
        p = np.array(B.pt(s, th, -0.003)); n = outward(B, s, th, 1.0)
        cyl('Проблесковый маяк', tuple(p), tuple(p + n * 0.09), 0.06, NAVR, seg=12, parent=ga)
    revolve('Хвостовой огонь', [(30.22, 0.06), (30.42, 0.03), (30.45, 0.0)], (0, B.sec(30.2)[2]), NAVW, seg=12, parent=ga)
# крыло
WSP = [(1.47, YN), (YN, 4.9), (4.9, 8.3), (8.3, 12.5)]
for side in (1, -1):
    W = WS[side]; nmS = 'левая' if side > 0 else 'правая'
    for i, (u0, u1) in enumerate(WSP):
        for face in (1, -1):
            fn = 'верхняя' if face > 0 else 'нижняя'
            ex = W.normal((u0 + u1) / 2, 0.4, face) * 0.6 + np.array([0, side * 4.2, 0.4])
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and side > 0 and face > 0: continue
                p = W.patch(f'Обшивка крыла: {nmS} консоль, {fn} панель {i + 1}', u0, u1, 0.0, XH, face, METAL[(i + (face > 0)) % 3], nx=20, parent=root, explode=ex, gap=0.004)
                # неподвижные участки задней кромки
                for a, b_ in ((1.47, FLAP_I[0]), (FLAP_I[1], FLAP_O[0]), (FLAP_O[1], AIL[0]), (AIL[1], 12.5)):
                    a2, b2 = max(a, u0), min(b_, u1)
                    if b2 - a2 > 0.03: W.patch('Обшивка задней кромки', a2, b2, XH - 0.004, 0.995, face, METAL[0], nx=6, nu=2, parent=p)
                rpts = [(u, xc) for xc in (XF, XR) for u in np.linspace(u0 + 0.05, u1 - 0.05, max(2, int((u1 - u0) / 0.18)))]
                rpts += [(u0 + 0.03, xc) for xc in np.linspace(0.04, 0.70, 9)]
                items = []
                for uu, xc in rpts:
                    pp = np.array(W.pt(uu, xc, face)); nn = W.normal(uu, xc, face)
                    items.append((tuple(pp - nn * 0.002), tuple(pp + nn * 0.0035), 0.007))
                cyls('Заклёпки', items, DOOR, seg=4, parent=p)
                if face < 0:
                    for uu in (6.5, 9.5):
                        if u0 < uu < u1: W.patch('Лючок крыла', uu - 0.25, uu + 0.25, 0.30, 0.50, face, DOOR, nx=6, nu=3, inset=-0.003, parent=p)
                if i == 3 and face > 0:
                    W.solid(f'Законцовка крыла: {nmS} консоль', 12.495, 12.78, 0.0, 0.99, METAL[0], parent=p, nx=16, nu=4)
                    q = np.array(W.pt(12.74, 0.05, 1, 0.0))
                    cyl('Аэронавигационный огонь', tuple(q + np.array([0.02, 0, -0.04])), tuple(q + np.array([-0.12, side * 0.06, -0.04])), 0.04, NAVR if side > 0 else NAVG, seg=10, parent=p)
    # аэродинамические гребни
    for u in FENCES:
        for root, cut in ((g_skin, False), (g_cut, True)):
            if cut and side > 0: continue
            xs = cos_space(0.0, 0.97, 18)
            bot = [W.pt(u, 0.05, -1), W.pt(u, 0.015, -1)] + [W.pt(u, x, 1) for x in xs]
            top = [tuple(np.array(W.pt(u, x, 1)) + np.array([0, 0, 0.16 - 0.10 * x])) for x in xs[::-1]] + [tuple(np.array(W.pt(u, 0.0, 1)) + np.array([0.04, 0, 0.06]))]
            plate('Аэродинамический гребень', [tuple(p) for p in bot] + top, 0.008, METAL[0], normal=(0, 1, 0), parent=root, explode=(0, side * 4.6, 1.0))
    # гондола шасси со щелью под створки
    zg = wz(YG) - 0.50
    GP = [(13.9, 0.05), (14.2, 0.30), (14.6, 0.40), (15.5, 0.47), (16.5, 0.47), (17.6, 0.42), (17.9, 0.38), (18.3, 0.24), (18.65, 0.04)]
    gpr = lambda s: float(np.interp(s, [p[0] for p in GP], [p[1] for p in GP]))
    for root, cut in ((g_skin, False), (g_cut, True)):
        gg = group('Гондола шасси ' + ('левая' if side > 0 else 'правая'), (0, side * 4.6, -0.9), root)
        revolve('Носок гондолы', [(s, gpr(s)) for s in np.linspace(13.9, 15.05, 7)], (side * YG, zg), METAL[1], seg=28, parent=gg)
        shell('Обшивка гондолы у стойки', [(s, gpr(s)) for s in np.linspace(15.05, 16.25, 3)], (side * YG, zg), METAL[2], 1.5 * PI + 0.36, 1.5 * PI - 0.36 + 2 * PI, seg=26, parent=gg)
        revolve('Хвостовая часть гондолы (створки закрыты)', [(s, gpr(s)) for s in np.linspace(16.25, 18.65, 9)], (side * YG, zg), METAL[1], seg=28, parent=gg)
        for s_ in (16.25, 17.6):
            shell('Шов створок', [(s_, gpr(s_) + 0.004), (s_ + 0.02, gpr(s_ + 0.02) + 0.004)], (side * YG, zg), SEAM, 1.5 * PI - 0.9, 1.5 * PI + 0.9, seg=10, parent=gg)
        for d in (1, -1):
            a_ = 1.5 * PI + d * 0.36
            tube('Шов створки', [(-s_, side * YG + (gpr(s_) + 0.004) * math.cos(a_), zg + (gpr(s_) + 0.004) * math.sin(a_)) for s_ in np.linspace(15.05, 17.9, 8)], 0.006, SEAM, seg=4, parent=gg)
# мотогондолы
for side in (1, -1):
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and side > 0: continue
        gnc = group('Мотогондола ' + ('левая' if side > 0 else 'правая'), (0, side * 1.6, -0.8), root)
        revolve('Обшивка мотогондолы', NAC, (side * YE, ZE), METAL[0], seg=44, parent=gnc, n=26)
        revolve('Губа воздухозаборника', [(8.86, 0.50), (8.90, 0.535)], (side * YE, ZE), METAL[2], seg=44, parent=gnc)
        for s in (11.0, 14.3):
            r = float(np.interp(s, [p[0] for p in NAC], [p[1] for p in NAC]))
            shell('Шов капота', [(s - 0.012, r + 0.003), (s + 0.012, r + 0.003)], (side * YE, ZE), SEAM, -0.6 if side > 0 else PI - 1.6, 1.6 if side > 0 else PI + 0.6, seg=20, parent=gnc)
        shell('Капот двигателя (откидная панель)', [(11.1, 0.628), (12.6, 0.626), (14.2, 0.618)], (side * YE, ZE), DOOR, (-0.75 if side > 0 else PI - 0.15), (0.15 if side > 0 else PI + 0.75), seg=10, parent=gnc)
# оперение
for p, face, cut in skin_surface(F, 'Обшивка киля', [(3.6, 5.6), (5.6, 8.0)], XRUD, WHITE, g_skin, g_cut, cut_faces=(1,), tip=8.12, nx=20):
    if 'панель 2' in p.name:
        F.patch('Флаг СССР', 6.25, 7.35, 0.10, 0.62, face, RED, parent=p, inset=-0.004, nx=8, nu=3)
        c = np.array(F.pt(7.12, 0.18, face, -0.006))
        star('Звёздочка флага', c, (0, face, 0), (0, 0, 1), 0.06, GOLD, parent=p)
for root, cut in ((g_skin, False), (g_cut, True)):
    for face in (1, -1):
        if cut and face > 0: continue
        FILLET.patch('Форкиль', 4.05, 4.80, 0.0, 0.995, face, WHITE[1], parent=root, nx=16, nu=6, explode=(-4.5, face * 0.4, 2.4))
        F.patch('Обшивка киля над рулём и под ним', RUD[1] - 0.004, 8.0, XRUD - 0.004, 0.99, face, WHITE[0], nx=6, nu=2, parent=root, explode=(-4.5, 0, 2.4))
        F.patch('Обшивка киля над рулём и под ним', 3.6, RUD[0] + 0.004, XRUD - 0.004, 0.99, face, WHITE[0], nx=6, nu=2, parent=root, explode=(-4.5, 0, 2.4))
for side in (1, -1):
    skin_surface(TS[side], f'Обшивка стабилизатора: {"левая" if side > 0 else "правая"} половина', [(0.3, 2.6), (2.6, 4.95)], XELV, METAL, g_skin, g_cut, cut_faces=((1,) if side > 0 else ()), tip=5.05, nx=18)
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and side > 0: continue
        TS[side].patch('Обшивка стабилизатора у корня', 0.3, ELV[0] + 0.004, XELV - 0.004, 0.99, 1, METAL[0], nx=6, nu=2, parent=root)
        TS[side].patch('Обшивка стабилизатора у корня', 0.3, ELV[0] + 0.004, XELV - 0.004, 0.99, -1, METAL[0], nx=6, nu=2, parent=root)
# надписи: «АЭРОФЛОТ» над иллюминаторами, бортовой номер СССР-45025 на хвостовой части
def stroke(P, w, closed=False):
    P = np.array(P, float); n = len(P); L = []; R = []
    if not closed:
        d0 = P[1] - P[0]; d1 = P[-1] - P[-2]
        P[0] -= d0 / np.linalg.norm(d0) * w * 0.45; P[-1] += d1 / np.linalg.norm(d1) * w * 0.45
    for i in range(n):
        if closed: a, b = P[i - 1], P[(i + 1) % n]
        else: a, b = P[max(i - 1, 0)], P[min(i + 1, n - 1)]
        d = b - a; d /= np.linalg.norm(d); nrm = np.array([-d[1], d[0]])
        if closed or 0 < i < n - 1:
            d1 = P[i] - P[i - 1]; d2 = P[(i + 1) % n] - P[i]; d1 /= np.linalg.norm(d1); d2 /= np.linalg.norm(d2)
            n1 = np.array([-d1[1], d1[0]]); m = n1 + np.array([-d2[1], d2[0]]); m /= max(np.linalg.norm(m), 1e-6); nrm = m / max(np.dot(m, n1), 0.5)
        L.append(P[i] + nrm * w / 2); R.append(P[i] - nrm * w / 2)
    return [(R[i], R[(i + 1) % n], L[(i + 1) % n], L[i]) for i in range(n if closed else n - 1)]
def arc(cx, cy, rx, ry, a0, a1, n=14):
    return [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
def glyph(ch, H):
    """Штриховой шрифт: список (ломаная, замкнута?) и ширина знака."""
    W_ = 0.6 * H
    if ch == 'С': return [(arc(W_ / 2, H / 2, W_ / 2, H / 2, 45, 315, 16), False)], W_
    if ch == 'О' or ch == '0': return [(arc(W_ / 2, H / 2, W_ / 2, H / 2, 0, 360, 24)[:-1], True)], W_
    if ch == 'Р': return [([(0, 0), (0, H), (W_ * 0.55, H)] + arc(W_ * 0.55, 0.74 * H, W_ * 0.45, 0.26 * H, 90, -90, 10)[1:-1] + [(W_ * 0.55, 0.48 * H), (0, 0.48 * H)], False)], W_
    if ch == 'А': return [([(0, 0), (W_ / 2, H), (W_, 0)], False), ([(0.2 * W_, 0.36 * H), (0.8 * W_, 0.36 * H)], False)], W_
    if ch == 'Э': return [(arc(W_ / 2, H / 2, W_ / 2, H / 2, 135, -135, 16), False), ([(0.3 * W_, H / 2), (W_, H / 2)], False)], W_
    if ch == 'Ф':
        W2 = 0.8 * H
        return [([(W2 / 2, 0), (W2 / 2, H)], False), (arc(W2 / 2, 0.58 * H, W2 / 2, 0.24 * H, 0, 360, 22)[:-1], True)], W2
    if ch == 'Л': return [([(0, 0), (0.28 * W_, H), (W_, H), (W_, 0)], False)], W_
    if ch == 'Т': return [([(0, H), (W_, H)], False), ([(W_ / 2, H), (W_ / 2, 0)], False)], W_
    if ch == '-': return [([(0.1 * W_, 0.5 * H), (0.9 * W_, 0.5 * H)], False)], W_
    if ch == '2': return [(arc(W_ / 2, 0.72 * H, W_ / 2, 0.28 * H, 165, -25, 12) + [(0, 0.0), (W_, 0.0)], False)], W_
    if ch == '4': return [([(0.75 * W_, 0), (0.75 * W_, H), (0, 0.32 * H), (W_, 0.32 * H)], False)], W_
    if ch == '5': return [([(W_ * 0.95, H), (0.12 * W_, H), (0.06 * W_, 0.57 * H)] + arc(W_ * 0.48, 0.33 * H, W_ * 0.52, 0.33 * H, 120, -150, 14), False)], W_
    return [], W_
def label(txt, side, s0, zc, H, sw, parent, mt=BLUE, gap=0.22):
    x = 0.0; gl = []
    for ch in txt:
        g_, w_ = glyph(ch, H); gl.append((x, g_)); x += w_ + gap * H
    tw = x - gap * H; V = []; Fc = []
    for x0, g_ in gl:
        for P, cl in g_:
            Q = [(x0 + px, py - H / 2) for px, py in P]; Q2 = []
            seq = Q + ([Q[0]] if cl else [])
            for (ax_, ay_), (bx_, by_) in zip(seq[:-1], seq[1:]):
                m_ = max(1, int(math.hypot(bx_ - ax_, by_ - ay_) / 0.05))
                Q2 += [(ax_ + (bx_ - ax_) * t, ay_ + (by_ - ay_) * t) for t in np.linspace(0, 1, m_ + 1)[:-1]]
            if not cl: Q2.append(Q[-1])
            for q in stroke(Q2, sw, cl):
                base = len(V)
                for qx, qy in q:
                    sx = s0 + qx if side > 0 else s0 + tw - qx
                    V.append(B.pt(sx, th_at(B, sx, zc + qy, side), -0.0075))
                Fc.append((base, base + 1, base + 2, base + 3) if side > 0 else (base + 3, base + 2, base + 1, base))
    return mesh('Надпись «' + txt + '»', V, Fc, mt, parent=parent, smooth=False)
for cut in (False, True):
    for side in (1, -1):
        nmv = 'верх левая' if side > 0 else 'верх правая'
        o = FP.get((7.6, nmv, cut))
        if o is not None: label('АЭРОФЛОТ', side, 8.05, 3.66, 0.30, 0.045, o)
        o = FP.get((SPLIT, nmv, cut))
        if o is not None: label('СССР-45025', side, 21.75, 3.62, 0.34, 0.05, o, mt=BLK)
EXT.append(('Остеклённый нос штурмана', B.pt(0.55, PI / 2 - 0.9), 'Штурман сидит в остеклённом носу, как на Ту-104 и Ту-16. Под носом — обтекатель антенны радиолокатора.'))
EXT.append(('Кабина экипажа', B.pt(3.1, PI / 2 - 0.3), 'Два пилота за штурвалами, позади — стеллажи радиооборудования и откидное кресло. Ниже пола кабины — ниша передней опоры.'))
EXT.append(('Входная дверь', B.pt(6.5, 0.15), 'Входная дверь по левому борту ведёт в передний вестибюль с гардеробом. Дальше два салона: в варианте Ту-124В на 56 кресел — по два кресла с каждой стороны прохода.'))
EXT.append(('Тормозной щиток', (-13.6, 0.0, 1.0), 'Тормозной щиток под центропланом. Гидроцилиндр отклоняет его вниз, и щиток помогает гасить скорость.'))
EXT.append(('Оперение', F.pt(6.2, 0.35, 1), 'Стреловидный киль с форкилем и рулём направления, стабилизатор стоит на хвостовой части фюзеляжа. Рули высоты и руль направления с триммерами.'))

if os.environ.get('CHK'):
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        r = o
        while r.parent is not None: r = r.parent
        if r.name[:2] == '08':
            worst = 0
            for v in o.data.vertices:
                q = o.matrix_world @ v.co; ss = -q.x; yE = YE if q.y > 0 else -YE
                rn = float(np.interp(ss, [p[0] for p in NAC], [p[1] for p in NAC]))
                d = math.hypot(q.y - yE, q.z - ZE) / rn
                if 8.9 < ss < 19.6 and d > worst: worst, wp = d, (round(ss, 2), round(q.y, 2), round(q.z, 2))
            if worst > 0.99: print('OUTN', round(worst, 2), o.name, wp)
            continue
        if r.name[:2] not in ('01', '02', '03', '04', '11'): continue
        worst = 0; wp = None
        for v in o.data.vertices:
            q = o.matrix_world @ v.co; ss = -q.x
            if ss < 0.3 or ss > 29.8: continue
            w, h, zc = B.sec(ss); val = (abs(q.y) / (w / 2)) ** 2.02 + (abs(q.z - zc) / (h / 2)) ** 2.02
            if val > worst: worst, wp = val, (round(ss, 2), round(q.y, 2), round(q.z, 2))
        if worst > 1.0: print('OUT', round(worst, 2), r.name[:2], o.name, wp)
    sys.exit(0)
finish(OUT, 'tu-124', EXT, {'01 • Фюзеляж: носовая и средняя часть', '02 • Хвостовая часть фюзеляжа', '03 • Кабина экипажа', '04 • Пассажирский салон',
                            '05 • Крыло левое', '06 • Крыло правое', '08 • Двигатели Д-20П', '11 • Центроплан и тормозной щиток'}, 'tu-124')
