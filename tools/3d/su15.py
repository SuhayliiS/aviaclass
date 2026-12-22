# Су-15: перехватчик ОКБ П. О. Сухого (первый полёт 1962) с боковыми воздухозаборниками и двумя ТРДФ.
# Конструктивная модель со съёмной обшивкой. Обводы сняты с чертежа трёх видов сайта img/su-15-3v.svg (48,9 px/м):
# длина без ПВД ≈19,9 м, размах треугольного крыла 8,61 м. Вариант чертежа — с чистым треугольным крылом.
# Внутри: РЛС «Орёл-Д58» под обтекателем, кабина с креслом КС-4, каналы от боковых воздухозаборников с клиньями
# и створками подпитки к двум Р-13-300, фюзеляжные и крыльевые баки, шасси, ракеты Р-98 и подвесные баки.
# Расстановка шпангоутов и агрегатов учебная.
# Запуск: python3 su15.py -- <папка вывода>
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from jetlib import reset, mat, spline
from structlib import *

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/su15'
os.makedirs(OUT, exist_ok=True)
reset()

SKIN = [mat('Обшивка', (0.77, 0.78, 0.79), 0.82, 0.30), mat('Обшивка, лист 2', (0.71, 0.72, 0.74), 0.82, 0.34),
        mat('Обшивка, лист 3', (0.81, 0.81, 0.80), 0.8, 0.28)]
DOOR = mat('Лючки', (0.66, 0.67, 0.69), 0.75, 0.42)
RADOME = mat('Радиопрозрачный обтекатель', (0.33, 0.34, 0.34), 0.0, 0.55)
FR = mat('Силовой набор (грунт)', (0.46, 0.52, 0.40), 0.15, 0.6)
STL = mat('Сталь', (0.42, 0.43, 0.45), 0.9, 0.35)
TI = mat('Титан', (0.52, 0.50, 0.47), 0.9, 0.4)
DARK = mat('Канал воздухозаборника', (0.10, 0.10, 0.11), 0.2, 0.7)
DUCT = mat('Стенка канала', (0.40, 0.45, 0.52), 0.55, 0.5)
ENG = mat('Двигатель', (0.36, 0.35, 0.33), 0.85, 0.42)
BLADE = mat('Лопатки компрессора', (0.66, 0.66, 0.68), 0.9, 0.3)
HOT = mat('Форсажная камера', (0.47, 0.38, 0.30), 0.8, 0.45)
SOOT = mat('Сопло (нагар)', (0.16, 0.14, 0.13), 0.7, 0.6)
PIPE = mat('Трубопроводы', (0.62, 0.44, 0.26), 0.85, 0.4)
CABLE = mat('Жгуты проводки', (0.12, 0.12, 0.12), 0.0, 0.7)
CAB = mat('Кабина', (0.30, 0.36, 0.34), 0.1, 0.65)
BLK = mat('Приборная доска', (0.06, 0.06, 0.07), 0.1, 0.5)
DIAL = mat('Шкала прибора', (0.85, 0.85, 0.80), 0.0, 0.4)
SCOPE = mat('Экран индикатора', (0.10, 0.30, 0.18), 0.0, 0.2)
GL = mat('Остекление', (0.55, 0.68, 0.75), 0.0, 0.05, 0.28)
ARMG = mat('Бронестекло', (0.42, 0.56, 0.60), 0.0, 0.05, 0.45)
TYRE = mat('Шина', (0.05, 0.05, 0.05), 0.0, 0.85)
HUB = mat('Колёсный диск', (0.32, 0.40, 0.30), 0.4, 0.5)
GEAR = mat('Стойки шасси', (0.62, 0.63, 0.65), 0.9, 0.28)
CHROME = mat('Шток амортизатора', (0.85, 0.86, 0.88), 1.0, 0.12)
WELLM = mat('Ниши шасси', (0.52, 0.56, 0.48), 0.2, 0.6)
TANK = mat('Топливный бак', (0.45, 0.33, 0.20), 0.0, 0.8)
EQ = mat('Оборудование', (0.25, 0.28, 0.27), 0.3, 0.55)
EQ2 = mat('Блоки РЛС', (0.18, 0.20, 0.22), 0.4, 0.5)
ANT = mat('Антенна РЛС', (0.70, 0.66, 0.50), 0.6, 0.4)
MSL = mat('Ракета', (0.86, 0.86, 0.84), 0.2, 0.4)
SEEK = mat('Головка самонаведения', (0.30, 0.30, 0.28), 0.0, 0.4)
IRD = mat('Обтекатель тепловой ГСН', (0.35, 0.30, 0.45), 0.2, 0.08, 0.7)
RED = mat('Звезда', (0.70, 0.05, 0.04), 0.0, 0.5)
WHT = mat('Белая окантовка', (0.92, 0.92, 0.90), 0.0, 0.5)
SEAT = mat('Кресло', (0.22, 0.24, 0.22), 0.3, 0.6)
CUSH = mat('Подушка кресла', (0.30, 0.22, 0.14), 0.0, 0.8)
YEL = mat('Ручки катапультирования', (0.85, 0.65, 0.08), 0.0, 0.5)
CHUTE = mat('Тормозной парашют', (0.55, 0.50, 0.38), 0.0, 0.9)
NAVR = mat('Аэронавигационный огонь, красный', (0.8, 0.05, 0.05), 0.0, 0.2, 0.8)
NAVG = mat('Аэронавигационный огонь, зелёный', (0.05, 0.7, 0.2), 0.0, 0.2, 0.8)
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

def ring_tube(name, s, ax, R, r, material, seg=48, parent=None):
    y0, z0 = ax
    return tube(name, [(-s, y0 + R * math.cos(a), z0 + R * math.sin(a)) for a in np.linspace(0, 2 * PI, seg, endpoint=False)], r, material, seg=8, parent=parent, closed=True)

def shell(name, profile, axf, material, a0, a1, seg=32, parent=None, explode=None, n=None):
    P = spline(profile, n or max(len(profile) * 6, 12)) if len(profile) > 2 else np.array(profile, float)
    As = np.linspace(a0, a1, seg); V = []
    for s, r in P:
        y, z = axf(s) if callable(axf) else axf
        for a in As: V.append((-s, y + r * math.cos(a), z + r * math.sin(a)))
    return mesh(name, V, grid_faces(len(P), seg), material, parent, explode=explode)

def blades(name, s, axf, r0, r1, n, chord, stagger, material, parent=None, thick=0.005, phase=0.0, twist=0.0):
    y0, z0 = axf(s) if callable(axf) else axf; c = np.array([-s, y0, z0]); V = []; F = []
    for k in range(n):
        a = 2 * PI * k / n + phase
        er = np.array([0, math.cos(a), math.sin(a)]); et = np.array([0, -math.sin(a), math.cos(a)])
        b = len(V)
        for rr, st in ((r0, stagger + twist), (r1, stagger - twist)):
            cd = np.array([-math.cos(st), 0, 0]) + et * math.sin(st); nd = np.cross(cd, er)
            for cc in (-chord / 2, chord / 2):
                for tt in (-thick / 2, thick / 2): V.append(tuple(c + er * rr + cd * cc + nd * tt))
        F += [tuple(b + i for i in f) for f in BOXF]
    return mesh(name, V, F, material, parent, smooth=False)

def bez(p0, p1, p2, n=10):
    p0, p1, p2 = map(np.array, (p0, p1, p2))
    return [tuple((1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2) for t in np.linspace(0, 1, n)]

def red_star(name, c, n, up, R, parent):
    """Звезда образца 1955 г.: красная звезда, белая кайма и тонкая красная окантовка."""
    star(name + ' (красная окантовка)', c, n, up, R * 1.26, RED, parent=parent, lift=0.004)
    star(name + ' (белая кайма)', c, n, up, R * 1.17, WHT, parent=parent, lift=0.007)
    star(name, c, n, up, R, RED, parent=parent, lift=0.010)

def loft(name, stations, material, seg=32, parent=None, flip=False, explode=None, n=None):
    """Труба переменного сечения: stations=[(s, yc, zc, a, b, p)] — суперэллипс."""
    P = spline(stations, n or max(len(stations) * 6, 16)) if len(stations) > 2 else np.array(stations, float); V = []
    for s, yc, zc, a, b, p in P:
        for j in range(seg):
            t = 2 * PI * j / seg; c, si = math.cos(t), math.sin(t)
            V.append((-s, yc + a * math.copysign(abs(c) ** (2 / p), c), zc + b * math.copysign(abs(si) ** (2 / p), si)))
    return mesh(name, V, grid_faces(len(P), seg, closed_m=True, flip=flip), material, parent, explode=explode)

def body_th_at(Bd, s, z, side=1):
    lo, hi = -PI / 2, PI / 2
    for _ in range(40):
        m = (lo + hi) / 2
        if Bd.pt(s, m)[2] < z: lo = m
        else: hi = m
    return m if side > 0 else PI - m

# несущие поверхности с переменной по размаху границей (линия навески руля постоянна по s)
def wgrid(W, name, u0, u1, xf0, xf1, face, material, nu=None, nx=18, parent=None, explode=None, inset=0.0):
    nu = nu or max(2, int(abs(u1 - u0) / 0.15) + 2)
    V = []
    for u in np.linspace(u0, u1, nu):
        for t in np.linspace(0, 1, nx):
            a, b = xf0(u), xf1(u); x = a + (b - a) * 0.5 * (1 - math.cos(PI * t))
            V.append(W.pt(u, x, face, inset))
    flip = (face > 0) != (W.side < 0 and not W.v)
    return mesh(name, V, grid_faces(nu, nx, flip=flip), material, parent, explode=explode)

def wsolid(W, name, u0, u1, xf0, xf1, material, nu=None, nx=12, parent=None, inset=0.0, explode=None):
    nu = nu or max(2, int(abs(u1 - u0) / 0.15) + 2)
    V = []; m = 0
    for u in np.linspace(u0, u1, nu):
        a, b = xf0(u), xf1(u); xs = a + (b - a) * 0.5 * (1 - np.cos(np.linspace(0, PI, nx)))
        loop = [(x, 1) for x in xs[::-1]] + [(x, -1) for x in xs[1:-1]]; m = len(loop)
        for x, f in loop: V.append(W.pt(u, x, f, inset))
    fl = (W.side < 0 and not W.v)
    F = grid_faces(nu, m, closed_m=True, flip=fl)
    F.append(tuple(range(m)) if fl else tuple(range(m))[::-1]); o = (nu - 1) * m
    F.append(tuple(o + j for j in range(m))[::-1] if fl else tuple(o + j for j in range(m)))
    return mesh(name, V, F, material, parent, explode=explode)

def wspar(W, name, xf, u0, u1, material, web=0.008, flange=0.06, inset=0.009, parent=None):
    nu = max(2, int(abs(u1 - u0) / 0.2) + 2); us = np.linspace(u0, u1, nu); V = []; F = []
    def bx(fn):
        base = len(V)
        for u in us: V.extend(fn(u))
        for i in range(nu - 1):
            for k in range(4):
                a = base + i * 4 + k; b = base + i * 4 + (k + 1) % 4; F.append((a, b, b + 4, a + 4))
        F.append((base, base + 1, base + 2, base + 3)); o = base + (nu - 1) * 4; F.append((o + 3, o + 2, o + 1, o))
    def dx(u, w): return w / 2 / W.st(u)[1]
    bx(lambda u: [W.pt(u, xf(u) - dx(u, web), 1, inset + 0.012), W.pt(u, xf(u) + dx(u, web), 1, inset + 0.012),
                  W.pt(u, xf(u) + dx(u, web), -1, inset + 0.012), W.pt(u, xf(u) - dx(u, web), -1, inset + 0.012)])
    for f in (1, -1):
        bx(lambda u, f=f: [W.pt(u, xf(u) - dx(u, flange), f, inset), W.pt(u, xf(u) + dx(u, flange), f, inset),
                           W.pt(u, xf(u) + dx(u, flange), f, inset + 0.014), W.pt(u, xf(u) - dx(u, flange), f, inset + 0.014)])
    return mesh(name, V, F, material, parent, smooth=False)

def wstringer(W, xf, face, u0, u1, parent, h=0.024, b=0.016, name='Стрингер крыла'):
    us = np.linspace(u0, u1, max(4, int((u1 - u0) / 0.25) + 2)); V = []
    for u in us:
        c = W.st(u)[1]; d = b / 2 / c; x = xf(u)
        V += [W.pt(u, x - d, face, 0.008), W.pt(u, x + d, face, 0.008), W.pt(u, x + d, face, h), W.pt(u, x - d, face, h)]
    F = [(i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k) for i in range(len(us) - 1) for k in range(4)]
    F += [(0, 1, 2, 3), tuple((len(us) - 1) * 4 + k for k in (3, 2, 1, 0))]
    return mesh(name, V, F, FR, parent, smooth=False)

def K(v): return lambda u: v

# ---------------------------------------------------------------- фюзеляж (s, ширина, верх, низ)
RAW = [(0.05, 0.08, 2.48, 2.42), (0.57, 0.38, 2.59, 2.26), (1.07, 0.60, 2.71, 2.10), (1.57, 0.80, 2.83, 1.93), (2.07, 0.98, 2.96, 1.77),
       (2.57, 1.17, 3.07, 1.65), (3.07, 1.25, 3.14, 1.56), (4.07, 1.27, 3.18, 1.51), (5.5, 1.33, 3.19, 1.48), (6.3, 1.36, 3.18, 1.48),
       (8.0, 1.50, 3.18, 1.47), (9.5, 2.15, 3.17, 1.46), (10.2, 2.27, 3.16, 1.46), (14.0, 2.27, 3.12, 1.42), (16.5, 2.27, 3.08, 1.38),
       (18.2, 2.15, 3.05, 1.40), (18.9, 2.00, 3.00, 1.45)]
B = Body([(s, w, t - b, (t + b) / 2) for s, w, t, b in RAW], p=2.5)
COCK = (4.7, 7.4); CAB_TH = (math.radians(66), math.radians(114)); SPLIT = 15.0; RAD = 3.07
NW = (4.25, 5.75)                                  # ниша передней опоры
NW_TH = (1.5 * PI - 0.42, 1.5 * PI + 0.42)
LEw = lambda u: float(np.interp(u, [1.0, 4.1, 4.3], [8.76, 14.15, 14.48]))
SPF, SPM, SPR = 9.4, 11.47, 13.55                  # лонжероны крыла у борта
FR_S = sorted(set([round(x, 2) for x in np.arange(3.5, 18.8, 0.45)] + [RAD, COCK[0], COCK[1], SPF, SPM, SPR, SPLIT, 17.5, 18.8]))
FR_S = [s for i, s in enumerate(FR_S) if i == 0 or s - FR_S[i - 1] > 0.18 or s in (RAD, COCK[0], COCK[1], SPF, SPM, SPR, SPLIT, 17.5)]
STRONG = {RAD, COCK[0], COCK[1], SPF, SPM, SPR, SPLIT, 17.5}
g_fus = group('01 • Фюзеляж: носовая и средняя часть', (0.6, 0, 0.3))
g_tail = group('02 • Хвостовая часть фюзеляжа', (-2.4, 0, 0.1))
f1 = group('Шпангоуты носовой и средней части', (0, 0, 0.3), g_fus); f2 = group('Стрингеры и лонжероны фюзеляжа', (0, 0, -0.25), g_fus)
f3 = group('Шпангоуты хвостовой части', (0, 0, 0.25), g_tail); f4 = group('Стрингеры хвостовой части', (0, 0, -0.25), g_tail)
for i, s in enumerate(FR_S):
    par = f3 if s > SPLIT + 0.01 else f1
    strong = s in STRONG
    d = 0.11 if strong else 0.05; th = 0.035 if strong else 0.02
    nm = f'Шпангоут {i+1}' + (' (усиленный)' if strong else '')
    m_ = STL if strong and s > 8 else FR
    if COCK[0] - 0.01 < s < COCK[1] + 0.01 and NW[0] < s < NW[1]:
        B.ring(nm, s, d, th, m_, th0=CAB_TH[1], th1=NW_TH[0], seg=28, parent=par)
        B.ring(nm, s, d, th, m_, th0=NW_TH[1] - 2 * PI, th1=CAB_TH[0], seg=28, parent=par)
    elif COCK[0] - 0.01 < s < COCK[1] + 0.01:
        B.ring(nm, s, d, th, m_, th0=CAB_TH[1], th1=CAB_TH[0] + 2 * PI, seg=60, parent=par)
    elif NW[0] < s < NW[1]:
        B.ring(nm, s, d, th, m_, th0=NW_TH[1] - 2 * PI, th1=NW_TH[0], seg=60, parent=par)
    else:
        B.ring(nm, s, d, th, m_, seg=64, parent=par, solid_inner=abs(s - RAD) < 0.01)
for k in range(24):
    th = 2 * PI * k / 24 + PI / 24
    segs = [(RAD, SPLIT - 0.02)]
    if CAB_TH[0] - 0.05 < th < CAB_TH[1] + 0.05: segs = [(RAD, COCK[0]), (COCK[1], SPLIT - 0.02)]
    elif NW_TH[0] - 0.05 < th < NW_TH[1] + 0.05: segs = [(RAD, NW[0]), (NW[1], SPLIT - 0.02)]
    for a, b in segs: B.stringer('Стрингер', th, a, b, FR, parent=f2, ns=max(4, int((b - a) / 0.3)))
    B.stringer('Стрингер', th, SPLIT + 0.06, 18.85, FR, parent=f4, h=0.03, ns=12)
for th in (math.radians(22), math.radians(158), math.radians(205), math.radians(335)):
    B.stringer('Лонжерон фюзеляжа', th, RAD, SPLIT - 0.03, STL, h=0.07, b=0.045, parent=f2, ns=40)
    B.stringer('Лонжерон хвостовой части', th, SPLIT + 0.05, 18.8, STL, h=0.06, b=0.04, parent=f4)
for th in CAB_TH:
    B.stringer('Бимс выреза кабины', th, 4.3, 7.8, STL, h=0.08, b=0.045, parent=f2)
for th in NW_TH:
    B.stringer('Бимс ниши передней опоры', th, 4.0, 6.0, STL, h=0.07, b=0.04, parent=f2)
# узлы стыковки хвостовой части
for k in range(8):
    a = 2 * PI * k / 8 + PI / 8; p = np.array(B.pt(SPLIT, a, 0.06))
    cyl('Стыковочный болт хвостовой части', tuple(p + [0.06, 0, 0]), tuple(p - [0.06, 0, 0]), 0.018, STL, seg=8, parent=f3)
HS.append(('Шпангоуты и стрингеры', B.pt(12.6, math.radians(60)), 'Фюзеляж-полумонокок: шпангоуты, стрингеры, четыре продольных лонжерона и работающая обшивка. Усиленные шпангоуты стоят по лонжеронам крыла и в стыке хвостовой части, которая отстыковывается для замены двигателей.'))

# ---------------------------------------------------------------- РЛС «Орёл-Д58»
g_rad = group('14 • РЛС «Орёл-Д58»', (2.2, 0, 0.4))
zr0 = B.sec(2.4)[2]
ga = group('Антенна РЛС', (0.5, 0, 0), g_rad)
rr = np.linspace(0.0, 0.47, 12)
dish = [(2.30 + 0.20 * (1 - (r / 0.47) ** 2), r) for r in rr]
revolve('Зеркало антенны', dish[::-1], (0, zr0), ANT, seg=48, parent=ga, n=14)
revolve('Обод зеркала', [(2.29, 0.47), (2.33, 0.475), (2.36, 0.47)], (0, zr0), STL, seg=48, parent=ga)
revolve('Облучатель', [(2.05, 0.0), (2.06, 0.05), (2.12, 0.06), (2.16, 0.03)], (0, zr0), EQ2, seg=16, parent=ga, cap0=True, cap1=True)
for k in range(3):
    a = PI / 2 + k * 2 * PI / 3
    cyl('Растяжка облучателя', (-2.12, 0.04 * math.cos(a), zr0 + 0.04 * math.sin(a)), (-2.34, 0.40 * math.cos(a), zr0 + 0.40 * math.sin(a)), 0.008, STL, seg=6, parent=ga)
cyl('Волновод облучателя', (-2.14, 0, zr0), (-2.52, 0, zr0), 0.02, STL, seg=10, parent=ga)
gm_ = group('Привод антенны', (0.2, 0, 0), g_rad)
box('Карданный узел', (-2.62, 0, zr0), (0.14, 0.24, 0.24), EQ2, parent=gm_)
for sg in (1, -1):
    cyl('Ось качания', (-2.62, sg * 0.10, zr0), (-2.62, sg * 0.18, zr0), 0.035, STL, seg=12, parent=gm_)
    plate('Вилка привода', [(-2.55, sg * 0.18, zr0 + 0.12), (-2.85, sg * 0.18, zr0 + 0.05), (-2.85, sg * 0.18, zr0 - 0.25), (-2.55, sg * 0.18, zr0 - 0.12)], 0.025, STL, normal=(0, 1, 0), parent=gm_)
box('Привод сканирования', (-2.85, 0, zr0 - 0.15), (0.22, 0.30, 0.2), EQ2, parent=gm_)
cyl('Электродвигатель привода', (-2.75, 0.18, zr0 - 0.2), (-2.95, 0.18, zr0 - 0.2), 0.05, STL, seg=14, parent=gm_)
cyl('Опора антенны', (-2.85, 0, zr0 - 0.25), (-3.05, 0, zr0 - 0.45), 0.04, STL, seg=12, parent=gm_)
tube('Волноводный тракт', [(-2.62, 0, zr0 + 0.12), (-2.8, 0.05, zr0 + 0.3), (-3.0, 0.1, zr0 + 0.35), (-3.3, 0.12, zr0 + 0.35)], 0.025, STL, seg=8, parent=gm_, n=14)
gb = group('Блоки станции', (0, 0, 0.3), g_rad)
BL = [((-3.45, 0.30, 2.62), (0.62, 0.38, 0.50), 'Передатчик'), ((-3.45, -0.30, 2.62), (0.62, 0.38, 0.50), 'Приёмник'),
      ((-3.45, 0.0, 2.05), (0.62, 0.9, 0.34), 'Модулятор'), ((-4.05, 0.28, 2.62), (0.5, 0.4, 0.5), 'Синхронизатор'),
      ((-4.05, -0.28, 2.62), (0.5, 0.4, 0.5), 'Счётно-решающий прибор'), ((-4.05, 0.0, 2.10), (0.5, 0.8, 0.34), 'Блок питания РЛС'),
      ((-4.5, 0.25, 2.75), (0.3, 0.32, 0.36), 'Блок автоматики'), ((-4.5, -0.25, 2.75), (0.3, 0.32, 0.36), 'Блок опознавания')]
for c, sz, nm in BL:
    box(nm, c, sz, EQ2, parent=gb)
    boxes('Ручки и разъёмы блока', [((c[0] + sz[0] / 2 + 0.01, c[1] + dy, c[2] + sz[2] * 0.3), (0.02, 0.04, 0.02)) for dy in (-sz[1] * 0.3, sz[1] * 0.3)] +
          [((c[0] + sz[0] / 2 + 0.01, c[1], c[2] - sz[2] * 0.25), (0.02, sz[1] * 0.6, 0.06))], STL, parent=gb)
boxes('Стеллаж блоков', [((-3.75, 0, 2.355), (1.3, 1.02, 0.03)), ((-3.75, 0, 1.87), (1.3, 1.02, 0.03)), ((-3.75, 0, 2.89), (1.3, 1.0, 0.03))] +
      [((-s, y, 2.4), (0.03, 0.03, 1.06)) for s in (3.12, 4.38) for y in (0.5, -0.5)], FR, parent=gb)
for k, y in enumerate((0.35, 0.1, -0.15)):
    tube('Жгут РЛС', [(-3.2, y, 2.9), (-3.8, y, 3.0), (-4.4, y * 0.6, 2.98), (-4.7, y * 0.4, 2.6)], 0.016, CABLE, seg=6, parent=gb, n=14)
tube('Воздуховод охлаждения блоков', [(-4.7, -0.45, 2.3), (-4.2, -0.5, 2.3), (-3.6, -0.5, 2.3), (-3.2, -0.45, 2.3)], 0.04, PIPE, seg=10, parent=gb, n=12)
HS.append(('РЛС «Орёл-Д58»', (-2.4, 0.0, zr0 + 0.5), 'Под радиопрозрачным обтекателем — антенна радиолокационного прицела «Орёл-Д58» на карданном приводе сканирования. Блоки станции стоят на стеллажах за перегородкой: передатчик, приёмник, синхронизатор, счётно-решающий прибор. Нос свободен от воздухозаборника, поэтому антенна крупная.'))

# ---------------------------------------------------------------- кабина
g_cab = group('03 • Кабина лётчика', (0.2, 0, 1.4))
zf = 2.30
plate('Пол кабины', [(-4.75, 0.32, zf), (-7.3, 0.40, zf), (-7.3, -0.40, zf), (-4.75, -0.32, zf)], 0.02, CAB, parent=g_cab)
plate('Передняя стенка кабины', [(-4.72, 0.4, zf), (-4.72, -0.4, zf), (-4.72, -0.45, 2.95), (-4.72, 0.45, 2.95)], 0.02, CAB, normal=(1, 0, 0), parent=g_cab)
plate('Задняя гермостенка', [(-7.32, 0.45, zf), (-7.32, -0.45, zf), (-7.32, -0.55, 3.25), (-7.32, 0.55, 3.25)], 0.025, CAB, normal=(1, 0, 0), parent=g_cab)
for sg in (1, -1):
    yw = sg * 0.50
    plate('Борт кабины', [(-4.75, yw, zf), (-7.3, yw, zf), (-7.3, yw, 3.08), (-4.75, yw, 3.08)], 0.012, CAB, normal=(0, 1, 0), parent=g_cab)
    box('Боковой пульт', (-6.2, sg * 0.42, zf + 0.52), (1.4, 0.15, 0.05), EQ, parent=g_cab)
    box('Стенка пульта', (-6.2, sg * 0.35, zf + 0.27), (1.4, 0.012, 0.5), EQ, parent=g_cab)
    boxes('Тумблеры и щитки пульта', [((-5.65 - 0.12 * k, sg * 0.42, zf + 0.56), (0.06, 0.05, 0.03)) for k in range(9)], BLK, parent=g_cab)
    boxes('Щитки на бортах', [((-5.4 - 0.35 * k, sg * 0.49, zf + 0.7), (0.25, 0.02, 0.14)) for k in range(4)], BLK, parent=g_cab)
    cyl('Педаль: тяга', (-5.0, sg * 0.15, zf + 0.12), (-5.25, sg * 0.15, zf + 0.06), 0.012, STL, seg=8, parent=g_cab)
    plate('Педаль', [(-4.95, sg * 0.11, zf + 0.06), (-4.95, sg * 0.20, zf + 0.06), (-5.0, sg * 0.20, zf + 0.27), (-5.0, sg * 0.11, zf + 0.27)], 0.02, BLK, normal=(1, 0, -0.3), parent=g_cab)
cyl('Ось педалей', (-5.15, 0.22, zf + 0.06), (-5.15, -0.22, zf + 0.06), 0.02, STL, seg=10, parent=g_cab)
for k in range(2):
    cyl('Рычаг управления двигателем', (-6.05, 0.43 - k * 0.045, zf + 0.55), (-5.92, 0.43 - k * 0.045, zf + 0.72), 0.011, STL, seg=8, parent=g_cab)
    cyl('Рукоятка РУД', (-5.92, 0.43 - k * 0.045, zf + 0.72), (-5.90, 0.43 - k * 0.045, zf + 0.77), 0.022, BLK, seg=10, parent=g_cab)
box('Чехол основания ручки', (-5.75, 0, zf + 0.06), (0.16, 0.16, 0.1), BLK, parent=g_cab)
cyl('Ручка управления', (-5.75, 0, zf + 0.1), (-5.70, 0, zf + 0.58), 0.018, STL, seg=10, parent=g_cab)
cyl('Рукоятка ручки', (-5.70, 0, zf + 0.56), (-5.69, 0, zf + 0.70), 0.03, BLK, seg=12, parent=g_cab)
box('Боевая кнопка', (-5.66, 0, zf + 0.66), (0.02, 0.02, 0.03), RED, parent=g_cab)
cyl('Тяга управления', (-5.75, 0, zf + 0.02), (-7.3, 0, zf + 0.02), 0.012, STL, seg=8, parent=g_cab)
gp = group('Приборная доска', (0.15, 0, 0), g_cab)
pz = 2.93
plate('Приборная доска', [(-5.10, 0.38, pz - 0.30), (-5.10, 0.38, pz + 0.02), (-5.10, 0.2, pz + 0.1), (-5.10, -0.2, pz + 0.1), (-5.10, -0.38, pz + 0.02), (-5.10, -0.38, pz - 0.30)],
      0.03, BLK, normal=(1, 0, 0.15), parent=gp)
for yy, zz, r in [(-0.30, pz - 0.02, 0.040), (-0.20, pz - 0.0, 0.042), (0.20, pz - 0.0, 0.042), (0.30, pz - 0.02, 0.040),
                  (-0.30, pz - 0.13, 0.036), (-0.20, pz - 0.12, 0.040), (0.20, pz - 0.12, 0.040), (0.30, pz - 0.13, 0.036),
                  (-0.26, pz - 0.24, 0.034), (-0.14, pz - 0.24, 0.036), (0.14, pz - 0.24, 0.036), (0.26, pz - 0.24, 0.034), (0.0, pz - 0.25, 0.04)]:
    cyl('Ободок прибора', (-5.08, yy, zz), (-5.07, yy, zz), r + 0.006, STL, seg=20, parent=gp)
    cyl('Прибор', (-5.069, yy, zz), (-5.066, yy, zz), r, DIAL, seg=20, parent=gp)
box('Индикатор РЛС', (-5.0, 0, pz - 0.07), (0.22, 0.2, 0.2), BLK, parent=gp)
plate('Экран индикатора РЛС', [(-4.885, 0.07, pz - 0.14), (-4.885, -0.07, pz - 0.14), (-4.885, -0.07, pz), (-4.885, 0.07, pz)], 0.004, SCOPE, normal=(1, 0, 0), parent=gp)
revolve('Тубус индикатора', [(4.86, 0.11), (4.75, 0.13)], (0, pz - 0.07), BLK, seg=20, parent=gp)
box('Козырёк приборной доски', (-5.0, 0, pz + 0.12), (0.2, 0.78, 0.02), BLK, parent=gp)
box('Прицел ПКИ', (-4.95, 0, pz + 0.2), (0.2, 0.1, 0.12), BLK, parent=gp)
plate('Отражатель прицела', [(-4.9, 0.05, pz + 0.27), (-4.9, -0.05, pz + 0.27), (-4.86, -0.05, pz + 0.35), (-4.86, 0.05, pz + 0.35)], 0.004, ARMG, normal=(0.9, 0, -0.45), parent=gp)
# катапультное кресло КС-4
seat = group('Катапультное кресло КС-4', (0, 0, 0.9), g_cab)
sc = 6.45
boxes('Каркас кресла', [((-sc - 0.28, sg * 0.24, zf + 0.62), (0.08, 0.05, 1.12)) for sg in (1, -1)] + [((-sc - 0.28, 0, zf + 1.17), (0.08, 0.53, 0.05))], STL, parent=seat)
boxes('Чашка сиденья', [((-sc, 0, zf + 0.26), (0.48, 0.46, 0.03)), ((-sc, 0.23, zf + 0.33), (0.48, 0.02, 0.17)), ((-sc, -0.23, zf + 0.33), (0.48, 0.02, 0.17)),
                         ((-sc + 0.24, 0, zf + 0.30), (0.02, 0.46, 0.1))], SEAT, parent=seat)
box('Чехол парашюта (сиденье)', (-sc, 0, zf + 0.34), (0.42, 0.40, 0.12), CUSH, parent=seat)
plate('Спинка', [(-sc - 0.22, 0.22, zf + 0.30), (-sc - 0.30, 0.22, zf + 1.05), (-sc - 0.30, -0.22, zf + 1.05), (-sc - 0.22, -0.22, zf + 0.30)], 0.04, SEAT, normal=(1, 0, 0.12), parent=seat)
plate('Подушка спинки (парашют)', [(-sc - 0.18, 0.19, zf + 0.40), (-sc - 0.25, 0.19, zf + 0.98), (-sc - 0.25, -0.19, zf + 0.98), (-sc - 0.18, -0.19, zf + 0.40)], 0.06, CUSH, normal=(1, 0, 0.12), parent=seat)
box('Заголовник', (-sc - 0.26, 0, zf + 1.13), (0.14, 0.32, 0.2), SEAT, parent=seat)
box('Подголовник', (-sc - 0.19, 0, zf + 1.11), (0.04, 0.22, 0.14), CUSH, parent=seat)
cyl('Стреляющий механизм', (-sc - 0.36, 0, zf + 0.15), (-sc - 0.36, 0, zf + 1.25), 0.045, STL, seg=14, parent=seat)
for sg in (1, -1):
    cyl('Направляющая кресла', (-sc - 0.40, sg * 0.17, zf + 0.05), (-sc - 0.45, sg * 0.17, zf + 1.35), 0.022, STL, seg=8, parent=seat)
    box('Подлокотник', (-sc + 0.02, sg * 0.25, zf + 0.48), (0.36, 0.05, 0.05), SEAT, parent=seat)
    cyl('Рычаг сброса фонаря и катапультирования', (-sc + 0.18, sg * 0.25, zf + 0.5), (-sc + 0.26, sg * 0.25, zf + 0.58), 0.014, YEL, seg=8, parent=seat)
    box('Ограничитель разброса рук', (-sc + 0.10, sg * 0.25, zf + 0.62), (0.3, 0.012, 0.18), STL, parent=seat)
    cyl('Упор для ног', (-sc + 0.36, sg * 0.18, zf + 0.25), (-sc + 0.46, sg * 0.18, zf + 0.12), 0.018, STL, seg=8, parent=seat)
    plate('Плечевой ремень', [(-sc - 0.28, sg * 0.11, zf + 1.0), (-sc - 0.12, sg * 0.10, zf + 0.78), (-sc - 0.10, sg * 0.07, zf + 0.78), (-sc - 0.26, sg * 0.08, zf + 1.0)], 0.006, CUSH, normal=(0.6, 0, 0.8), parent=seat)
cyl('Ручка катапультирования', (-sc + 0.24, 0.08, zf + 0.30), (-sc + 0.24, -0.08, zf + 0.30), 0.016, YEL, seg=8, parent=seat)
box('Баллон кислородного прибора', (-sc + 0.05, 0.0, zf + 0.18), (0.3, 0.3, 0.1), STL, parent=seat)
box('Блок оборудования за креслом', (-7.0, 0.3, 2.8), (0.4, 0.25, 0.5), EQ, parent=g_cab)
for k in range(2): cyl('Кислородный баллон', (-7.05, -0.15 - k * 0.14, 2.42), (-7.05, -0.15 - k * 0.14, 2.82), 0.055, STL if k else FR, seg=14, parent=g_cab)
HS.append(('Кабина и кресло КС-4', (-6.0, 0, 3.4), 'Герметичная кабина за отсеком РЛС: приборная доска с индикатором радиолокационного прицела, ручка управления, педали, два РУД на левом пульте. Катапультное кресло КС-4 выстреливается по направляющим вместе с фонарём.'))

# ---------------------------------------------------------------- фонарь
g_can = group('04 • Фонарь кабины', (0.2, 0, 2.0))
zb = 3.12
CANT = [(4.62, 0.30, zb), (5.0, 0.66, 3.47), (5.45, 0.80, 3.70), (5.85, 0.82, 3.78), (6.6, 0.80, 3.72), (7.2, 0.62, 3.48), (7.5, 0.40, 3.24)]
Bc = Body([(s, w, 2 * (t - zb) + 0.02, zb) for s, w, t in CANT], p=2.4)
Bc.patch('Козырёк', 4.62, 5.30, 0, PI, GL, ns=12, nt=36, parent=g_can)
plate('Лобовое бронестекло', [Bc.pt(4.78, PI / 2 + 0.55, 0.03), Bc.pt(4.78, PI / 2 - 0.55, 0.03), Bc.pt(5.18, PI / 2 - 0.42, 0.03), Bc.pt(5.18, PI / 2 + 0.42, 0.03)], 0.06, ARMG,
      normal=(0.65, 0, 0.75), parent=g_can)
for t in (PI / 2 + 0.62, PI / 2 - 0.62):
    tube('Стойка козырька', [Bc.pt(s, t, -0.004) for s in np.linspace(4.64, 5.30, 8)], 0.016, STL, seg=8, parent=g_can)
for s in (4.63, 5.29): Bc.ring('Переплёт козырька', s, 0.04, 0.035, STL, th0=0.03, th1=PI - 0.03, seg=36, parent=g_can)
for t in (0.04, PI - 0.04): Bc.stringer('Нижний пояс козырька', t, 4.63, 5.29, STL, h=0.03, b=0.035, parent=g_can)
op = group('Откидная часть фонаря', (-0.25, 0, 0.45), g_can)
Bc.patch('Остекление откидной части', 5.33, 7.5, 0, PI, GL, ns=28, nt=36, parent=op)
for s in (5.34, 6.35, 7.48): Bc.ring('Переплёт откидной части', s, 0.04, 0.035, STL, th0=0.03, th1=PI - 0.03, seg=36, parent=op)
for t in (0.04, PI - 0.04): Bc.stringer('Нижний пояс откидной части', t, 5.34, 7.48, STL, h=0.035, b=0.04, parent=op)
Bc.patch('Металлическая хвостовая часть фонаря', 6.9, 7.5, PI / 2 - 0.55, PI / 2 + 0.55, SKIN[0], inset=-0.002, ns=8, nt=12, parent=op)
for sg in (1, -1):
    cyl('Петля фонаря', (-7.45, sg * 0.3, zb + 0.03), (-7.6, sg * 0.3, zb + 0.03), 0.025, STL, seg=10, parent=op)
    cyl('Цилиндр подъёма фонаря', (-7.0, sg * 0.34, zb - 0.25), (-7.5, sg * 0.32, zb + 0.02), 0.022, STL, seg=10, parent=op)
    box('Замок фонаря', (-5.6, sg * 0.40, zb + 0.02), (0.08, 0.04, 0.04), STL, parent=op)
    box('Ручка аварийного сброса фонаря', (-6.2, sg * 0.38, zb + 0.06), (0.06, 0.02, 0.03), RED, parent=op)
tube('Шланг герметизации', [Bc.pt(s, 0.06, 0.0) for s in np.linspace(5.4, 7.4, 8)], 0.012, BLK, seg=6, parent=op)
B.patch('Гаргрот', 7.4, 10.0, math.radians(80), math.radians(100), SKIN[0], inset=-0.05, parent=g_can, ns=20, nt=8)
HS.append(('Фонарь кабины', Bc.pt(6.0, PI / 2), 'Неподвижный козырёк с лобовым бронестеклом и откидная назад-вверх часть фонаря на двух петлях с цилиндрами подъёма. За фонарём — гаргрот с проводкой.'))

# ---------------------------------------------------------------- воздухозаборники, каналы, баки
g_air = group('09 • Воздухозаборники, каналы и баки', (0.9, 0, 1.0))
YI = 0.90; ZI = 2.38; S_IN = 6.45
def duct_st(sg):
    return [(S_IN, sg * 0.905, ZI, 0.215, 0.53, 6.0), (7.6, sg * 0.90, 2.37, 0.23, 0.51, 5.0), (9.0, sg * 0.86, 2.34, 0.27, 0.47, 3.6),
            (10.5, sg * 0.76, 2.32, 0.33, 0.43, 2.6), (12.0, sg * 0.62, 2.30, 0.37, 0.40, 2.1), (13.3, sg * 0.53, 2.30, 0.395, 0.395, 2.0), (14.15, sg * 0.52, 2.30, 0.405, 0.405, 2.0)]
for sg, nm in ((1, 'левый'), (-1, 'правый')):
    gi = group(f'Воздухозаборник {nm}', (0.2, sg * 0.5, 0), g_air)
    loft('Воздушный канал (внутренняя стенка)', duct_st(sg), DARK, seg=40, parent=gi, flip=True)
    loft('Воздушный канал', [(s, y, z, a + 0.012, b + 0.012, p) for s, y, z, a, b, p in duct_st(sg)], DUCT, seg=40, parent=gi)
    for s in (7.4, 8.6, 9.8, 11.0, 12.2, 13.4):
        P = spline(duct_st(sg), 120); i = int(np.argmin(abs(P[:, 0] - s))); _, y, z, a, b, p = P[i]
        loft('Обруч канала', [(s - 0.015, y, z, a + 0.022, b + 0.022, p), (s + 0.015, y, z, a + 0.022, b + 0.022, p)], FR, seg=40, parent=gi)
    # вертикальный клин и регулируемые панели
    yw = sg * 0.70
    plate('Отсекатель пограничного слоя', [(-5.90, yw, 2.95), (-5.90, yw, 1.80), (-6.6, yw, 1.80), (-6.6, yw, 2.95)], 0.02, STL, normal=(0, 1, 0), parent=gi)
    plate('Неподвижная панель клина', [(-6.0, sg * 0.715, 2.93), (-6.0, sg * 0.715, 1.83), (-6.55, sg * 0.75, 1.83), (-6.55, sg * 0.75, 2.93)], 0.02, TI, normal=(0, 1, 0), parent=gi)
    gr = group('Регулируемая панель клина', (0, sg * 0.25, 0), gi)
    plate('Регулируемая панель клина', [(-6.56, sg * 0.75, 2.92), (-6.56, sg * 0.75, 1.84), (-7.25, sg * 0.83, 1.84), (-7.25, sg * 0.83, 2.92)], 0.02, TI, normal=(0, 1, 0), parent=gr)
    plate('Перфорация слива пограничного слоя', [(-7.28, sg * 0.82, 2.9), (-7.28, sg * 0.82, 1.86), (-7.6, sg * 0.75, 1.86), (-7.6, sg * 0.75, 2.9)], 0.015, DOOR, normal=(0, 1, 0), parent=gr)
    for z in (2.1, 2.65):
        cyl('Цилиндр управления клином', (-7.9, sg * 0.70, z), (-7.15, sg * 0.79, z), 0.022, STL, seg=10, parent=gr)
        cyl('Шток цилиндра клина', (-7.15, sg * 0.79, z), (-6.95, sg * 0.81, z), 0.012, CHROME, seg=8, parent=gr)
    for z in (1.86, 2.37, 2.90):
        plate('Кронштейн отсекателя', [(-6.1, sg * 0.66, z), (-6.1, sg * 0.71, z), (-6.5, sg * 0.71, z), (-6.5, sg * 0.66, z)], 0.02, STL, parent=gi)
    # губа воздухозаборника — рамка
    yo = sg * (YI + 0.26); yi_ = sg * (YI - 0.20)
    lip = [(S_IN + 0.10, 0.0), (S_IN + 0.01, 0.0), (S_IN - 0.015, -0.012), (S_IN - 0.02, -0.025), (S_IN - 0.01, -0.038), (S_IN + 0.03, -0.045), (S_IN + 0.12, -0.045)]
    seg = 48; V = []
    for ls, dr in lip:
        for j in range(seg):
            t = 2 * PI * j / seg; c, si = math.cos(t), math.sin(t); a, b = 0.262 + dr, 0.592 + dr
            V.append((-ls, sg * YI + a * math.copysign(abs(c) ** 0.5, c), ZI + b * math.copysign(abs(si) ** 0.5, si)))
    mesh('Губа воздухозаборника', V, grid_faces(len(lip), seg, closed_m=True, flip=(sg < 0)), SKIN[0], parent=gi)
    # створки подпитки на боковой стенке
    for k, s0 in enumerate((7.05, 7.45)):
        gd = group('Створка подпитки', (0, sg * 0.15, 0), gi)
        plate('Створка подпитки', [(-s0, yo + sg * 0.005, 2.78), (-s0 - 0.34, yo + sg * 0.005, 2.78), (-s0 - 0.34, yo + sg * 0.06, 2.05), (-s0, yo + sg * 0.06, 2.05)], 0.012, DOOR,
              normal=(0, 1, 0), parent=gd)
        cyl('Пружинная петля створки', (-s0 - 0.05, yo, 2.78), (-s0 - 0.29, yo, 2.78), 0.012, STL, seg=8, parent=gd)
    boxes('Жалюзи перепуска', [((-8.85 - 0.045 * k, yo + sg * 0.004, 2.42), (0.015, 0.03, 0.55)) for k in range(9)], BLK, parent=gi)
# фюзеляжные баки
gtk = group('Фюзеляжные топливные баки', (0, 0, 0.8), g_air)
TK = [(7.75, 9.25, 1.18, 1.62, 3.00), (9.4, 10.75, 1.0, 1.62, 3.02), (10.9, 12.15, 0.70, 1.60, 3.02), (12.3, 13.35, 1.45, 2.78, 2.98), (13.45, 14.6, 1.40, 2.78, 2.96)]
for k, (s0, s1, w, zb_, zt_) in enumerate(TK):
    sm = (s0 + s1) / 2
    Bt = Body([(s0, w * 0.95, zt_ - zb_ - 0.04, (zt_ + zb_) / 2), (sm, w, zt_ - zb_, (zt_ + zb_) / 2), (s1, w * 0.95, zt_ - zb_ - 0.04, (zt_ + zb_) / 2)], p=3.2, n=40)
    Bt.patch(f'Фюзеляжный бак {k+1}', s0, s1, 0, 2 * PI, TANK, ns=12, nt=48, parent=gtk)
    for s in (s0 + 0.01, s1 - 0.01):
        V = [Bt.pt(s, t) for t in np.linspace(0, 2 * PI, 48, endpoint=False)]
        mesh('Днище бака', V + [(-s, 0, (zt_ + zb_) / 2)], [(48, j, (j + 1) % 48) for j in range(48)], TANK, parent=gtk, smooth=False)
    for s in np.linspace(s0 + 0.15, s1 - 0.15, 3): Bt.ring('Ложемент бака', float(s), -0.012, 0.03, FR, seg=48, parent=gtk)
    cyl('Заливная горловина', (-sm, 0.12, zt_ - 0.02), (-sm, 0.12, zt_ + 0.06), 0.045, STL, seg=14, parent=gtk)
    if k < 4: tube('Перекачивающий трубопровод', [(-s1 + 0.1, 0, zb_ + 0.08), (-(s1 + TK[k + 1][0]) / 2, 0, zb_ + 0.02), (-TK[k + 1][0] - 0.1, 0, TK[k + 1][3] + 0.08)], 0.018, PIPE, seg=8, parent=gtk)
box('Расходный отсек с насосами', (-12.9, 0, 1.9), (0.45, 0.28, 0.25), EQ, parent=gtk)
for sg in (1, -1):
    tube('Топливопровод к двигателю', [(-12.9, sg * 0.1, 1.80), (-13.4, sg * 0.25, 1.75), (-14.0, sg * 0.45, 1.80), (-14.4, sg * 0.52, 1.88)], 0.02, PIPE, seg=8, parent=gtk, n=16)
box('Отсек оборудования за кабиной', (-7.9, 0, 2.86), (0.75, 0.9, 0.48), EQ, parent=g_air)
box('Аккумулятор', (-7.9, 0.3, 2.5), (0.3, 0.25, 0.2), BLK, parent=g_air)
for y in (0.2, -0.2): tube('Жгут проводки в гаргроте', [(-7.5, y, 3.2), (-9.5, y * 0.7, 3.22), (-10.5, y * 0.5, 3.06), (-13.0, y * 0.5, 3.04), (-15.5, y * 0.5, 2.98)], 0.02, CABLE, seg=6, parent=g_air, n=20)
HS.append(('Боковые воздухозаборники', (-6.6, 1.25, 2.7), 'Плоские боковые воздухозаборники с вертикальным клином. Отсекатель отводит пограничный слой фюзеляжа, регулируемая панель клина меняет площадь горла, на взлёте открываются створки подпитки. Каналы длиной около 8 м скругляются к входу в двигатели, между ними и над ними стоят топливные баки.'))

# ---------------------------------------------------------------- двигатели Р-13-300
g_eng = group('08 • Двигатели Р-13-300', (-0.8, 0, -1.6))
YE = 0.52; ZE = 2.30; RC = 0.40
for sg, nm in ((1, 'левый'), (-1, 'правый')):
    ge = group(f'Двигатель Р-13-300 {nm}', (0, sg * 0.5, 0), g_eng)
    ax = (sg * YE, ZE)
    w0 = 0.0 if sg > 0 else PI
    WA, WB = (w0 - 0.95, w0 + 1.15) if sg > 0 else (w0 - 1.15, w0 + 0.95)
    gc = group('Компрессор', (0.35, 0, 0), ge)
    revolve('Кок входного устройства', [(14.16, 0.004), (14.2, 0.07), (14.3, 0.12), (14.42, 0.145), (14.5, 0.15)], ax, ENG, seg=32, parent=gc, cap0=True, n=10)
    revolve('Входной корпус', [(14.18, 0.415), (14.22, 0.405), (14.5, 0.40)], ax, ENG, seg=56, parent=gc, n=5)
    blades('Входной направляющий аппарат', 14.36, ax, 0.15, 0.40, 22, 0.10, 0.15, ENG, parent=gc, thick=0.008)
    shell('Корпус компрессора (с вырезом)', [(14.5, 0.405), (14.95, 0.40), (15.12, 0.36), (15.65, 0.335)], ax, ENG, WB, WA + 2 * PI, seg=44, parent=gc)
    for a in (WA, WB):
        tube('Окантовка выреза', [(-s, ax[0] + r * math.cos(a), ax[1] + r * math.sin(a)) for s, r in ((14.5, 0.405), (14.95, 0.40), (15.12, 0.36), (15.65, 0.335))], 0.008, STL, seg=6, parent=gc)
    for s, r in ((14.5, 0.41), (14.98, 0.405), (15.12, 0.37), (15.4, 0.345), (15.65, 0.34)):
        revolve('Фланец корпуса', [(s - 0.012, r + 0.012), (s + 0.012, r + 0.012)], ax, STL, seg=56, parent=gc)
    revolve('Ротор низкого давления', [(14.5, 0.15), (14.7, 0.16), (14.95, 0.18)], ax, STL, seg=36, parent=gc)
    for k in range(3):
        s = 14.58 + k * 0.15
        blades(f'Рабочие лопатки {k+1}-й ступени КНД', s, ax, 0.16 + 0.008 * k, 0.392 - 0.003 * k, 24 + 4 * k, 0.09 - 0.012 * k, 0.6, BLADE, parent=gc, twist=0.25)
        blades(f'Спрямляющий аппарат {k+1}-й ступени КНД', s + 0.075, ax, 0.165 + 0.008 * k, 0.398 - 0.003 * k, 34, 0.05, -0.45, ENG, parent=gc, phase=0.05)
    revolve('Разделительный корпус', [(14.98, 0.20), (15.08, 0.21), (15.12, 0.20)], ax, ENG, seg=36, parent=gc)
    revolve('Ротор высокого давления', [(15.12, 0.20), (15.4, 0.215), (15.65, 0.23)], ax, STL, seg=36, parent=gc)
    for k in range(5):
        s = 15.16 + k * 0.095
        rt = float(np.interp(s, [15.12, 15.65], [0.355, 0.33]))
        blades(f'Рабочие лопатки {k+1}-й ступени КВД', s, ax, 0.205 + 0.005 * k, rt - 0.006, 36 + 4 * k, 0.045, 0.62, BLADE, parent=gc, twist=0.15)
        blades(f'Спрямляющий аппарат {k+1}-й ступени КВД', s + 0.045, ax, 0.21 + 0.005 * k, rt - 0.002, 44, 0.03, -0.5, ENG, parent=gc, phase=0.04)
    gk = group('Камера сгорания', (0, 0, 0), ge)
    shell('Корпус камеры сгорания (с вырезом)', [(15.65, 0.34), (15.75, 0.37), (16.1, 0.375), (16.22, 0.36)], ax, ENG, WB, WA + 2 * PI, seg=44, parent=gk)
    revolve('Внутренний корпус камеры', [(15.65, 0.23), (15.9, 0.19), (16.22, 0.19)], ax, ENG, seg=32, parent=gk)
    for k in range(10):
        a = 2 * PI * k / 10 + PI / 10; R = 0.285
        p0 = np.array([-15.72, ax[0] + R * math.cos(a), ax[1] + R * math.sin(a)])
        revolve('Жаровая труба', [(15.72, 0.03), (15.78, 0.065), (16.12, 0.07), (16.2, 0.055)], (p0[1], p0[2]), HOT, seg=14, parent=gk, cap0=True, n=8)
        cyl('Форсунка', tuple(p0 + [0.05, 0, 0]), tuple(p0), 0.012, STL, seg=8, parent=gk)
        if k % 2 == 0: cyl('Пламяперебрасывающий патрубок', tuple(p0 + [-0.25, 0, 0]), (-15.97, ax[0] + R * math.cos(a + PI / 5), ax[1] + R * math.sin(a + PI / 5)), 0.012, HOT, seg=6, parent=gk)
    ring_tube('Топливный коллектор', 15.70, ax, 0.355, 0.012, PIPE, parent=gk)
    gt = group('Турбина', (-0.15, 0, 0), ge)
    revolve('Корпус турбины', [(16.22, 0.36), (16.3, 0.37), (16.55, 0.375)], ax, TI, seg=56, parent=gt, n=5)
    for k, s in enumerate((16.28, 16.44)):
        blades(f'Сопловой аппарат {k+1}-й ступени турбины', s, ax, 0.20, 0.36, 40, 0.04, -0.7, HOT, parent=gt)
        blades(f'Рабочие лопатки {k+1}-й ступени турбины', s + 0.06, ax, 0.20, 0.355 + 0.01 * k, 56, 0.035, 0.75, HOT, parent=gt)
        cyl(f'Диск турбины {k+1}-й ступени', (-s - 0.045, *ax), (-s - 0.075, *ax), 0.20, STL, seg=32, parent=gt)
    gab = group('Форсажная камера и сопло', (-0.9, 0, 0), ge)
    revolve('Задний конус (обтекатель)', [(16.55, 0.20), (16.85, 0.17), (17.15, 0.09), (17.3, 0.01)], ax, STL, seg=32, parent=gab, cap1=True)
    shell('Диффузор и корпус форсажной камеры (с вырезом)', [(16.55, 0.375), (16.9, 0.40), (17.6, 0.41), (18.4, 0.41), (18.75, 0.405)], ax, HOT, WB, WA + 2 * PI, seg=44, parent=gab)
    revolve('Экран форсажной камеры', [(17.0, 0.37), (18.7, 0.37)], ax, SOOT, seg=40, parent=gab)
    for a in (WA, WB):
        tube('Окантовка выреза', [(-s, ax[0] + 0.41 * math.cos(a), ax[1] + 0.41 * math.sin(a)) for s in (16.6, 17.6, 18.7)], 0.008, STL, seg=6, parent=gab)
    for s in np.arange(16.9, 18.7, 0.3):
        revolve('Кольцо жёсткости', [(s - 0.012, 0.418), (s + 0.012, 0.418)], ax, STL, seg=56, parent=gab)
    for R in (0.22, 0.31):
        ring_tube('Стабилизатор пламени', 17.32, ax, R, 0.022, STL, parent=gab)
    for k in range(6):
        a = 2 * PI * k / 6
        cyl('Стойка стабилизатора', (-17.32, ax[0] + 0.2 * math.cos(a), ax[1] + 0.2 * math.sin(a)), (-17.32, ax[0] + 0.38 * math.cos(a), ax[1] + 0.38 * math.sin(a)), 0.01, STL, seg=6, parent=gab)
    for R in (0.26, 0.34):
        ring_tube('Форсажный топливный коллектор', 17.15, ax, R, 0.01, PIPE, parent=gab)
    gn = group('Регулируемое сопло', (-0.4, 0, 0), gab)
    revolve('Неподвижный корпус сопла', [(18.75, 0.412), (19.0, 0.405)], ax, TI, seg=56, parent=gn)
    NF = 18
    for k in range(NF):
        a = 2 * PI * k / NF; da = PI / NF * 1.08
        er = lambda aa, r, s: (-s, ax[0] + r * math.cos(aa), ax[1] + r * math.sin(aa))
        plate('Створка сопла', [er(a - da, 0.395, 19.0), er(a + da, 0.395, 19.0), er(a + da * 0.92, 0.355, 19.45), er(a - da * 0.92, 0.355, 19.45)], 0.01, SOOT,
              normal=(0, math.cos(a), math.sin(a)), parent=gn)
        if k % 2 == 0:
            plate('Наружная створка', [er(a - da, 0.42, 18.95), er(a + da, 0.42, 18.95), er(a + da * 0.9, 0.375, 19.42), er(a - da * 0.9, 0.375, 19.42)], 0.008, TI,
                  normal=(0, math.cos(a), math.sin(a)), parent=gn)
    ring_tube('Кольцо управления створками', 18.92, ax, 0.44, 0.016, STL, parent=gn)
    for k in range(4):
        a = PI / 4 + k * PI / 2
        cyl('Гидроцилиндр сопла', (-18.3, ax[0] + 0.44 * math.cos(a), ax[1] + 0.44 * math.sin(a)), (-18.82, ax[0] + 0.445 * math.cos(a), ax[1] + 0.445 * math.sin(a)), 0.024, STL, seg=10, parent=gn)
        cyl('Шток цилиндра сопла', (-18.82, ax[0] + 0.445 * math.cos(a), ax[1] + 0.445 * math.sin(a)), (-18.92, ax[0] + 0.44 * math.cos(a), ax[1] + 0.44 * math.sin(a)), 0.012, CHROME, seg=8, parent=gn)
    # коробка агрегатов снизу
    gx = group('Коробка агрегатов', (0, 0, -0.35), ge)
    zg = ZE - RC - 0.11
    box('Коробка приводов агрегатов', (-14.85, ax[0], zg), (0.55, 0.26, 0.14), ENG, parent=gx)
    cyl('Вертикальный вал привода', (-14.85, ax[0], zg + 0.07), (-14.85, ax[0], ZE - 0.2), 0.03, STL, seg=10, parent=gx)
    cyl('Стартер-генератор', (-14.6, ax[0] + sg * 0.12, zg - 0.02), (-14.2, ax[0] + sg * 0.12, zg - 0.02), 0.07, ENG, seg=18, parent=gx)
    cyl('Топливный насос-регулятор', (-15.1, ax[0] - sg * 0.1, zg - 0.03), (-15.4, ax[0] - sg * 0.1, zg - 0.03), 0.06, STL, seg=16, parent=gx)
    cyl('Гидронасос', (-15.1, ax[0] + sg * 0.11, zg - 0.03), (-15.35, ax[0] + sg * 0.11, zg - 0.03), 0.05, STL, seg=14, parent=gx)
    cyl('Масляный насос', (-14.62, ax[0] - sg * 0.1, zg - 0.04), (-14.45, ax[0] - sg * 0.1, zg - 0.04), 0.04, STL, seg=12, parent=gx)
    revolve('Масляный бак', [(15.5, 0.02), (15.55, 0.07), (15.85, 0.075), (15.9, 0.02)], (ax[0] + sg * 0.26, ZE - 0.30), STL, seg=16, parent=gx, cap0=True, cap1=True)
    box('Агрегат управления форсажем', (-16.0, ax[0] - sg * 0.18, ZE - 0.34), (0.3, 0.12, 0.1), EQ, parent=gx)
    tube('Топливопровод к коллектору', [(-15.4, ax[0] - sg * 0.1, zg - 0.03), (-15.6, ax[0] - sg * 0.2, ZE - 0.33), (-15.7, ax[0] - sg * 0.30, ZE - 0.2)], 0.01, PIPE, seg=8, parent=gx, n=12)
    tube('Топливопровод форсажа', [(-16.0, ax[0] - sg * 0.18, ZE - 0.34), (-16.6, ax[0] - sg * 0.25, ZE - 0.35), (-17.15, ax[0] - sg * 0.3, ZE - 0.32)], 0.012, PIPE, seg=8, parent=gx, n=12)
    tube('Маслопровод', [(-15.5, ax[0] + sg * 0.26, ZE - 0.30), (-15.1, ax[0] + sg * 0.2, ZE - 0.38), (-14.9, ax[0] + sg * 0.1, zg + 0.05)], 0.008, PIPE, seg=6, parent=gx, n=10)
    for s in (14.6, 16.4):
        cyl('Цапфа подвески двигателя', (-s, ax[0], ZE + RC), (-s, ax[0], ZE + RC + 0.18), 0.025, STL, seg=10, parent=ge)
    cyl('Боковая цапфа подвески', (-16.4, ax[0] + sg * RC, ZE), (-16.4, ax[0] + sg * (RC + 0.2), ZE), 0.025, STL, seg=10, parent=ge)
HS.append(('Двигатели Р-13-300', (-15.8, 0.95, ZE + 0.5), 'Два двухвальных ТРДФ Р-13-300 конструкции С. К. Туманского (на первых сериях стояли Р-11Ф2С-300): трёхступенчатый компрессор низкого и пятиступенчатый высокого давления, трубчато-кольцевая камера сгорания, двухступенчатая турбина, форсажная камера и многостворчатое регулируемое сопло. Внизу — коробка агрегатов. В корпусах сделаны вырезы.'))

# ---------------------------------------------------------------- крыло
ZW = 2.20; DIH = -0.076
def wst(y, le, te, t): return (y, le, te - le, ZW + (y - 1.0) * DIH, t)
WING = [wst(1.0, 8.76, 14.78, 0.05), wst(4.1, 14.15, 14.78, 0.042), wst(4.3, 14.48, 14.78, 0.04)]
SH = 13.72                             # линия навески закрылка и элерона (по s)
FLAP = (1.18, 3.0); AIL = (3.04, 3.72)
WELL = (1.18, 2.36)
def LEu(W, u): return W.st(u)[0]
WS = {}
for side, nm in ((1, 'левое'), (-1, 'правое')):
    W = Surf(WING, side=side); WS[side] = W
    xs_ = lambda s, W=W: (lambda u: (s - W.st(u)[0]) / W.st(u)[1])
    xh = xs_(SH)
    xe = lambda u, xh=xh: (xh(u) - 0.004) if u <= AIL[1] + 1e-6 else 0.995
    xw0 = lambda u, W=W: max((10.95 - W.st(u)[0]) / W.st(u)[1], 0.12)
    xw1 = xs_(11.9)
    xr = xs_(SPR)
    W.xh = xh; W.xe = xe; W.xw0 = xw0; W.xw1 = xw1; W.xr = xr
    g = group(f'0{5 if side > 0 else 6} • Крыло {nm}', (0, side * 2.0, 0.1))
    gs = group('Лонжероны, стенки и нервюры', (0, 0, 0), g)
    wspar(W, 'Передний лонжерон', K(0.08), 1.0, 4.05, STL, flange=0.06, parent=gs)
    wspar(W, 'Главный лонжерон', K(0.45), 1.0, 3.12, STL, flange=0.09, parent=gs)
    wspar(W, 'Задний лонжерон', xr, 1.0, 3.55, FR, flange=0.06, parent=gs)
    wspar(W, 'Задняя стенка', lambda u, xh=xh: xh(u) - 0.02, 1.15, AIL[1], FR, flange=0.03, web=0.006, parent=gs)
    tube('Носовой пояс', [W.pt(u, 0.004, 1, 0.0) for u in np.linspace(1.0, 4.28, 16)], 0.008, FR, seg=8, parent=gs)
    for u in np.arange(1.2, 4.2, 0.24):
        u = float(u); x1 = min(xe(u) - 0.025, 0.97)
        strong = abs(u - 2.16) < 0.13 or abs(u - 1.2) < 0.01
        if WELL[0] <= u <= WELL[1]:
            W.rib('Нервюра', u, 0.02, xw0(u) - 0.01, FR, parent=gs, nx=8, inset=0.01)
            if x1 > xw1(u) + 0.04: W.rib('Нервюра', u, xw1(u) + 0.01, x1, FR, parent=gs, nx=8, inset=0.01)
        else:
            W.rib('Нервюра' + (' усиленная' if strong else ''), u, 0.02, x1, FR, parent=gs, thick=0.02 if strong else 0.012, inset=0.01)
    for xc in (0.2, 0.32, 0.6):
        for face in (1, -1):
            u1 = min(3.6, 1.0 + (0.97 - xc) * 3.0)
            if face < 0 and xc < 0.5: wstringer(W, K(xc), face, WELL[1] + 0.05, u1, gs)
            else: wstringer(W, K(xc), face, 1.05, u1, gs)
    for u in (1.15, 2.16):
        p = np.array(W.pt(u, 0.45, -1, 0.03)); cyl('Узел крепления к фюзеляжу', tuple(p), tuple(p + np.array([0, -side * 0.12, 0])), 0.035, STL, seg=10, parent=gs)
    gt = group('Крыльевые баки-отсеки', (0, 0, 0.45), g)
    wsolid(W, 'Крыльевой бак-отсек 1', WELL[0] + 0.03, WELL[1] - 0.03, lambda u, f=xw1: f(u) + 0.03, lambda u, f=xr: f(u) - 0.03, TANK, parent=gt, inset=0.016, nx=8)
    wsolid(W, 'Крыльевой бак-отсек 2', WELL[1] + 0.06, 3.25, K(0.1), lambda u, f=xr: f(u) - 0.03, TANK, parent=gt, inset=0.016, nx=8)
    gm = group('Закрылок и элерон', (-0.45, side * 0.3, 0), g)
    wsolid(W, 'Закрылок', FLAP[0], FLAP[1], xh, K(0.997), SKIN[2], parent=gm, nx=10)
    wsolid(W, 'Элерон', AIL[0], AIL[1], xh, K(0.997), SKIN[2], parent=gm, nx=10)
    for u in (FLAP[0] + 0.25, (FLAP[0] + FLAP[1]) / 2, FLAP[1] - 0.25, (AIL[0] + AIL[1]) / 2):
        p = np.array(W.pt(u, xh(u), -1)); cyl('Кронштейн навески', tuple(p + [0.12, 0, 0.0]), tuple(p + [-0.03, 0, -0.05]), 0.014, STL, seg=8, parent=gm)
    for u in (1.6, 3.35):
        p = np.array(W.pt(u, xh(u) - 0.03, -1, 0.02))
        cyl('Бустер управления' if u > 3 else 'Цилиндр выпуска закрылка', tuple(p + [0.45, 0, 0.0]), tuple(p + [0.02, 0, 0.0]), 0.022, STL, seg=10, parent=gm)
    gw = group('Ниша основной опоры', (0, 0, -0.25), g)
    wsolid(W, 'Ниша основной опоры', WELL[0], WELL[1], xw0, xw1, WELLM, parent=gw, inset=0.018, nx=6, nu=6)
    revolve('Аэронавигационный огонь', [(14.38, 0.0), (14.40, 0.025), (14.55, 0.025), (14.58, 0.0)], (side * 4.31, W.st(4.3)[2]), NAVR if side > 0 else NAVG, seg=12, parent=gw)
HS.append(('Треугольное крыло', WS[1].pt(2.6, 0.45, 1), 'Треугольное крыло со стреловидностью 60° по передней кромке и отрицательным поперечным V. Передний, главный и задний лонжероны, нервюры и стрингеры, между лонжеронами — баки-отсеки. На задней кромке закрылок и элерон с бустером.'))

# ---------------------------------------------------------------- оперение
g_emp = group('07 • Оперение', (-2.6, 0, 1.0))
FIN = [(3.0, 14.1, 4.3, 0, 0.05), (5.08, 19.35, 0.6, 0, 0.04), (5.2, 19.55, 0.36, 0, 0.035)]
F = Surf(FIN, vertical=True)
gk = group('Киль', (0, 0, 0.4), g_emp)
F.spar('Передний лонжерон киля', 0.18, 3.05, 5.05, STL, parent=gk)
F.spar('Главный лонжерон киля', 0.42, 3.05, 5.0, STL, parent=gk); F.spar('Задний лонжерон киля', 0.72, 3.05, 4.9, FR, parent=gk)
tube('Носовой пояс киля', [F.pt(u, 0.004, 1, 0.0) for u in np.linspace(3.02, 5.15, 12)], 0.008, FR, seg=8, parent=gk)
for u in np.arange(3.2, 5.05, 0.2): F.rib('Нервюра киля', float(u), 0.03, 0.72, FR, parent=gk, inset=0.008)
gr = group('Руль направления', (-0.35, 0, 0), g_emp)
F.solid('Руль направления', 3.52, 4.92, 0.74, 0.995, SKIN[2], parent=gr)
for u in (3.7, 4.2, 4.7):
    p = np.array(F.pt(u, 0.73, 1)); cyl('Узел навески руля', (p[0], 0.03, p[2]), (p[0] - 0.07, 0.03, p[2]), 0.012, STL, seg=8, parent=gr)
p = np.array(F.pt(3.6, 0.6, 1)); cyl('Бустер руля направления', (p[0] + 0.3, 0.0, 3.25), (p[0] - 0.1, 0.0, 3.55), 0.03, STL, seg=10, parent=gr)
revolve('Хвостовой огонь', [(19.52, 0.0), (19.54, 0.03), (19.62, 0.03), (19.65, 0.0)], (0, 5.12), WHT, seg=12, parent=g_emp)
# контейнер тормозного парашюта у основания руля
gch = group('Контейнер тормозного парашюта', (-0.6, 0, 0.3), g_emp)
revolve('Контейнер тормозного парашюта', [(17.3, 0.06), (17.45, 0.15), (17.8, 0.175), (19.2, 0.175)], (0, 3.27), SKIN[1], seg=28, parent=gch, cap0=True)
gcc = group('Крышка контейнера', (-0.5, 0, 0.15), gch)
revolve('Крышка контейнера', [(19.2, 0.177), (19.4, 0.16), (19.55, 0.10), (19.62, 0.0)], (0, 3.27), SKIN[0], seg=28, parent=gcc)
revolve('Тормозной парашют (уложен)', [(18.0, 0.0), (18.05, 0.15), (19.15, 0.15), (19.2, 0.0)], (0, 3.27), CHUTE, seg=20, parent=gch)
for s_ in (17.6, 18.3, 19.0): plate('Кронштейн контейнера', [(-s_ + 0.12, 0.0, 3.12), (-s_ - 0.12, 0.0, 3.12), (-s_ - 0.12, 0.0, B.sec(s_)[2] + B.sec(s_)[1] / 2 - 0.08), (-s_ + 0.12, 0.0, B.sec(s_)[2] + B.sec(s_)[1] / 2 - 0.08)], 0.03, STL, normal=(0, 1, 0), parent=gch)
cyl('Замок троса парашюта', (-17.9, 0, 3.27), (-17.75, 0, 3.27), 0.04, STL, seg=10, parent=gch)
ZS = 1.95
STAB = [(1.0, 16.4, 2.6, ZS, 0.045), (2.55, 19.2, 0.6, ZS, 0.04), (2.68, 19.35, 0.45, ZS, 0.035)]
TS = {}
for side in (1, -1):
    S = Surf(STAB, side=side); TS[side] = S
    gst = group('Цельноповоротный стабилизатор ' + ('левый' if side > 0 else 'правый'), (0, side * 0.6, 0.2), g_emp)
    S.spar('Лонжерон стабилизатора', 0.35, 1.0, 2.6, STL, parent=gst)
    S.spar('Задняя стенка стабилизатора', 0.8, 1.0, 2.5, FR, parent=gst)
    tube('Носовой пояс стабилизатора', [S.pt(u, 0.004, 1, 0.0) for u in np.linspace(1.0, 2.66, 10)], 0.008, FR, seg=8, parent=gst)
    for u in np.arange(1.15, 2.6, 0.18): S.rib('Нервюра стабилизатора', float(u), 0.02, 0.97, FR, parent=gst, inset=0.008)
    p = np.array(S.pt(1.15, 0.35, 1)); ys_ = p[1]
    cyl('Ось поворота', (p[0], ys_ - side * 0.3, ZS), (p[0], ys_ + side * 0.2, ZS), 0.045, STL, seg=14, parent=gst)
    cyl('Рычаг стабилизатора', (p[0], side * 0.82, ZS), (p[0] + 0.05, side * 0.82, ZS - 0.28), 0.03, STL, seg=10, parent=gst)
    cyl('Бустер стабилизатора', (p[0] + 0.05, side * 0.82, ZS - 0.28), (p[0] + 0.85, side * 0.85, ZS - 0.35), 0.035, STL, seg=12, parent=gst)
    cyl('Шток бустера', (p[0] + 0.05, side * 0.82, ZS - 0.28), (p[0] + 0.25, side * 0.83, ZS - 0.30), 0.016, CHROME, seg=8, parent=gst)
    S.solid('Противофлаттерный груз', 2.5, 2.68, 0.0, 0.25, STL, parent=gst, nx=8)
HS.append(('Оперение', F.pt(4.0, 0.4, 1), 'Стреловидный киль с рулём направления и цельноповоротный стабилизатор с бустерами. У основания руля — контейнер тормозного парашюта.'))

# ---------------------------------------------------------------- шасси
g_gear = group('10 • Шасси', (0, 0, -1.3))
gn = group('Передняя опора', (0.6, 0, 0), g_gear)
SN = 5.45; RN = 0.33; zp = 2.05
cyl('Узел навески передней опоры', (-5.62, 0.15, zp), (-5.62, -0.15, zp), 0.04, STL, seg=12, parent=gn)
cyl('Цилиндр амортизатора', (-5.62, 0, zp), (-5.56, 0, 0.98), 0.06, GEAR, seg=18, parent=gn)
cyl('Шток амортизатора', (-5.56, 0, 1.0), (-5.54, 0, 0.72), 0.042, CHROME, seg=14, parent=gn)
box('Траверса', (-5.53, 0, 0.70), (0.10, 0.30, 0.06), GEAR, parent=gn)
for sg in (1, -1):
    cyl('Рычаг полувилки', (-5.53, sg * 0.13, 0.70), (-SN, sg * 0.13, RN), 0.022, GEAR, seg=10, parent=gn)
cyl('Ось колеса', (-SN, 0.15, RN), (-SN, -0.15, RN), 0.024, STL, seg=10, parent=gn)
wheel('Колесо передней опоры', (-SN, 0, RN), RN, 0.19, TYRE, HUB, parent=gn)
plate('Грязезащитный щиток', [(-SN + 0.3, 0.16, RN + 0.38), (-SN - 0.35, 0.16, RN + 0.36), (-SN - 0.35, -0.16, RN + 0.36), (-SN + 0.3, -0.16, RN + 0.38)], 0.012, SKIN[1], parent=gn)
cyl('Кронштейн щитка', (-5.52, 0, 0.74), (-SN, 0, RN + 0.37), 0.015, GEAR, seg=8, parent=gn)
cyl('Шлиц-шарнир', (-5.6, 0, 1.0), (-5.70, 0, 0.86), 0.014, STL, seg=6, parent=gn); cyl('Шлиц-шарнир', (-5.70, 0, 0.86), (-5.56, 0, 0.74), 0.014, STL, seg=6, parent=gn)
cyl('Складывающийся подкос', (-5.6, 0, 1.25), (-5.2, 0, 1.5), 0.026, GEAR, seg=10, parent=gn)
cyl('Складывающийся подкос', (-5.2, 0, 1.5), (-4.6, 0, 1.92), 0.026, GEAR, seg=10, parent=gn)
cyl('Цилиндр уборки передней опоры', (-5.6, 0.07, 1.45), (-4.4, 0.07, 2.05), 0.026, STL, seg=10, parent=gn)
cyl('Шток цилиндра уборки', (-5.6, 0.07, 1.45), (-5.35, 0.07, 1.57), 0.013, CHROME, seg=8, parent=gn)
cyl('Фара', (-5.62, 0.0, 1.55), (-5.5, 0.0, 1.55), 0.05, WHT, seg=12, parent=gn)
wz = 1.52
for sg in (1, -1):
    yd = sg * 0.21
    plate('Стенка ниши передней опоры', [(-NW[0], yd, wz), (-NW[1], yd, wz), (-NW[1], yd, 2.2), (-NW[0], yd, 2.2)], 0.012, WELLM, normal=(0, 1, 0), parent=gn)
    gd = group('Створка ниши передней опоры', (0, sg * 0.2, 0), gn)
    plate('Створка ниши передней опоры', [(-NW[0] - 0.05, sg * 0.24, wz - 0.02), (-NW[1] + 0.25, sg * 0.24, wz - 0.02), (-NW[1] + 0.25, sg * 0.27, wz - 0.30), (-NW[0] - 0.05, sg * 0.27, wz - 0.30)], 0.012,
          SKIN[1], normal=(0, 1, 0), parent=gd)
    for s in (4.5, 5.2): cyl('Петля створки', (-s, sg * 0.24, wz - 0.01), (-s - 0.06, sg * 0.24, wz - 0.01), 0.012, STL, seg=8, parent=gd)
plate('Потолок ниши передней опоры', [(-NW[0], 0.21, 2.2), (-NW[1], 0.21, 2.2), (-NW[1], -0.21, 2.2), (-NW[0], -0.21, 2.2)], 0.012, WELLM, parent=gn)
plate('Щиток передней опоры', [(-5.35, 0.12, 1.45), (-5.35, -0.12, 1.45), (-5.40, -0.12, 0.95), (-5.40, 0.12, 0.95)], 0.012, SKIN[1], normal=(1, 0, 0), parent=gn)
SG = 11.38; RW = 0.44; YG = 2.17
for side in (1, -1):
    gm = group('Основная опора ' + ('левая' if side > 0 else 'правая'), (0, side * 0.6, 0), g_gear)
    W = WS[side]; y = side * YG
    zt = W.pt(YG, W.xw1(YG) - 0.1, -1, 0.04)[2]
    pv = np.array([-11.25, y, zt])
    cyl('Узел навески стойки', tuple(pv + [0.18, 0, 0]), tuple(pv - [0.18, 0, 0]), 0.045, STL, seg=12, parent=gm)
    cyl('Цилиндр амортизатора', tuple(pv), (-11.18, y + side * 0.02, 0.95), 0.07, GEAR, seg=18, parent=gm)
    cyl('Шток амортизатора', (-11.18, y + side * 0.02, 0.98), (-11.16, y + side * 0.02, 0.72), 0.05, CHROME, seg=16, parent=gm)
    cyl('Рычаг подвески колеса', (-11.12, y + side * 0.02, 0.72), (-SG, y + side * 0.06, RW), 0.05, GEAR, seg=12, parent=gm)
    cyl('Шарнир рычага', (-11.12, y - side * 0.05, 0.72), (-11.12, y + side * 0.10, 0.72), 0.04, STL, seg=10, parent=gm)
    cyl('Полуось', (-SG, y, RW), (-SG, y + side * 0.30, RW), 0.035, STL, seg=12, parent=gm)
    wheel('Колесо основной опоры', (-SG, y + side * 0.2, RW), RW, 0.23, TYRE, HUB, parent=gm)
    cyl('Тормоз колеса', (-SG, y + side * 0.07, RW), (-SG, y + side * 0.10, RW), 0.22, STL, seg=24, parent=gm)
    tube('Тормозной шланг', [(-11.2, y - side * 0.06, 1.6), (-11.2, y - side * 0.07, 1.0), (-11.25, y + side * 0.02, 0.6), (-SG, y + side * 0.06, RW + 0.12)], 0.01, BLK, seg=6, parent=gm, n=12)
    cyl('Шлиц-шарнир', (-11.2, y, 1.02), (-11.05, y, 0.88), 0.014, STL, seg=6, parent=gm); cyl('Шлиц-шарнир', (-11.05, y, 0.88), (-11.14, y, 0.74), 0.014, STL, seg=6, parent=gm)
    br = np.array(W.pt(1.35, W.xw1(1.35) - 0.05, -1, 0.04))
    mid = (pv + np.array([-11.18, y, 1.5])) / 2
    cyl('Боковой подкос', (-11.2, y, 1.45), (-11.25, side * 1.75, (1.45 + br[2]) / 2 + 0.08), 0.03, GEAR, seg=10, parent=gm)
    cyl('Боковой подкос', (-11.25, side * 1.75, (1.45 + br[2]) / 2 + 0.08), (br[0], br[1], br[2]), 0.03, GEAR, seg=10, parent=gm)
    cyl('Цилиндр уборки', (-11.22, y, 1.75), (-11.4, side * 1.5, br[2] - 0.02), 0.028, STL, seg=10, parent=gm)
    cyl('Шток цилиндра уборки', (-11.22, y, 1.75), (-11.27, y - side * 0.18, 1.83), 0.014, CHROME, seg=8, parent=gm)
    plate('Щиток стойки', [(-10.95, y + side * 0.1, zt - 0.06), (-11.55, y + side * 0.1, zt - 0.06), (-11.62, y + side * 0.1, 0.9), (-10.92, y + side * 0.1, 0.95)], 0.012, SKIN[1],
          normal=(0, 1, 0), parent=gm)
    gd = group('Внутренняя створка ниши', (0, -side * 0.3, -0.2), gm)
    ui = (WELL[0] + 0.04, YG - 0.45)
    a = np.array(W.pt(ui[0], W.xw0(ui[0]) + 0.02, -1)); b = np.array(W.pt(ui[1], W.xw0(ui[1]) + 0.02, -1))
    plate('Внутренняя створка ниши', [tuple(a), tuple(b), tuple(b + [0, 0, -0.62]), tuple(a + [0, 0, -0.62])], 0.012, SKIN[1], normal=(1, 0, 0), parent=gd)
    cyl('Цилиндр створки', tuple(a * 0.5 + b * 0.5 + [0, 0, 0.04]), tuple(a * 0.5 + b * 0.5 + [0, 0, -0.3]), 0.016, STL, seg=8, parent=gd)
HS.append(('Шасси', (-SG, YG + 0.3, 0.9), 'Трёхопорное шасси. Основные опоры с рычажной подвеской колёс, масляно-воздушными амортизаторами и складывающимися подкосами убираются в крыло к фюзеляжу, передняя с грязезащитным щитком — вперёд под кабину.'))

# ---------------------------------------------------------------- вооружение
g_arm = group('11 • Ракеты Р-98 и подвесные баки', (0, 0, -1.6))
def r98(gp, y, zr, s0, ir):
    L = 4.0 if ir else 4.27; R = 0.1375
    if ir:
        revolve('Обтекатель тепловой ГСН', [(s0, 0.0), (s0 + 0.02, 0.05), (s0 + 0.07, 0.085), (s0 + 0.11, 0.09)], (y, zr), IRD, seg=24, parent=gp, cap0=True)
        revolve('Головка самонаведения', [(s0 + 0.11, 0.095), (s0 + 0.35, 0.125), (s0 + 0.55, R)], (y, zr), SEEK, seg=24, parent=gp)
    else:
        revolve('Радиопрозрачный обтекатель ГСН', [(s0, 0.0), (s0 + 0.15, 0.06), (s0 + 0.4, 0.11), (s0 + 0.6, R)], (y, zr), SEEK, seg=24, parent=gp, cap0=True)
    revolve('Корпус ракеты', [(s0 + (0.55 if ir else 0.6), R), (s0 + L - 0.1, R), (s0 + L, R - 0.03)], (y, zr), MSL, seg=24, parent=gp, cap1=True)
    revolve('Сопло двигателя', [(s0 + L, 0.075), (s0 + L + 0.06, 0.07)], (y, zr), SOOT, seg=16, parent=gp)
    for s in (s0 + 0.95, s0 + 2.2):
        revolve('Шов отсеков', [(s - 0.006, R + 0.002), (s + 0.006, R + 0.002)], (y, zr), STL, seg=24, parent=gp)
    for k in range(4):
        a = PI / 4 + k * PI / 2; cs, sn = math.cos(a), math.sin(a); nrm = (0, -sn, cs)
        P = lambda s, r: (-s, y + r * cs, zr + r * sn)
        plate('Руль ракеты', [P(s0 + 0.75, R), P(s0 + 1.05, R), P(s0 + 1.05, R + 0.17), P(s0 + 0.93, R + 0.17)], 0.01, MSL, normal=nrm, parent=gp)
        plate('Крыло ракеты', [P(s0 + L - 1.15, R), P(s0 + L - 0.12, R), P(s0 + L - 0.12, 0.485), P(s0 + L - 0.42, 0.485)], 0.012, MSL, normal=nrm, parent=gp)
        plate('Элерон ракеты', [P(s0 + L - 0.12, 0.30), P(s0 + L - 0.02, 0.30), P(s0 + L - 0.02, 0.48), P(s0 + L - 0.12, 0.48)], 0.01, STL, normal=nrm, parent=gp)
for side in (1, -1):
    yy = 2.95; y = side * yy; zw = ZW + (yy - 1.0) * DIH - 0.06; s0 = 10.0
    gp = group('Пилон с ракетой Р-98' + ('Т' if side > 0 else 'Р'), (0.2, side * 0.4, 0), g_arm)
    plate('Пилон', [(-(s0 + 1.6), y, zw + 0.04), (-(s0 + 3.6), y, zw + 0.04), (-(s0 + 3.5), y, zw - 0.24), (-(s0 + 1.9), y, zw - 0.24)], 0.06, SKIN[1], normal=(0, 1, 0), parent=gp)
    box('Пусковое устройство', (-(s0 + 2.35), y, zw - 0.29), (2.0, 0.09, 0.1), STL, parent=gp)
    boxes('Направляющие пускового устройства', [((-(s0 + 2.35), y, zw - 0.35), (2.0, 0.05, 0.02))], STL, parent=gp)
    r98(gp, y, zw - 0.52, s0 + 0.15, side > 0)
    for s in (s0 + 1.7, s0 + 3.0): cyl('Бугель', (-s, y, zw - 0.36), (-s, y, zw - 0.39), 0.02, STL, seg=8, parent=gp)
    # подфюзеляжный пилон с подвесным баком ПТБ-600
    yt = side * 0.48; zt0 = 1.40
    gb = group('Подфюзеляжный пилон с подвесным баком', (0, side * 0.3, -0.3), g_arm)
    plate('Подфюзеляжный пилон', [(-9.4, yt, 1.50), (-11.6, yt, 1.48), (-11.4, yt, zt0 - 0.04), (-9.7, yt, zt0 - 0.04)], 0.05, SKIN[1], normal=(0, 1, 0), parent=gb)
    revolve('Подвесной бак ПТБ-600', [(8.2, 0.0), (8.8, 0.16), (9.6, 0.25), (12.0, 0.25), (12.8, 0.17), (13.2, 0.06)], (yt, zt0 - 0.26), SKIN[2], seg=28, parent=gb, cap1=True)
    for k in range(3):
        a = [PI, 0, -PI / 2][k]
        if (a == PI and side > 0) or (a == 0 and side < 0): continue
        cs, sn = math.cos(a), math.sin(a)
        plate('Стабилизатор бака', [(-12.4, yt + 0.2 * cs, zt0 - 0.26 + 0.2 * sn), (-13.05, yt + 0.1 * cs, zt0 - 0.26 + 0.1 * sn),
                                    (-13.15, yt + 0.36 * cs, zt0 - 0.26 + 0.36 * sn), (-12.85, yt + 0.36 * cs, zt0 - 0.26 + 0.36 * sn)], 0.01, SKIN[2], normal=(0, -sn, cs), parent=gb)
HS.append(('Ракеты Р-98', (-12.0, 2.95, ZW - 0.7), 'Две ракеты Р-98 на крыльевых пусковых устройствах: Р-98Р с радиолокационной и Р-98Т с тепловой головкой самонаведения. Рули стоят впереди, крылья с элеронами — в хвосте. Под фюзеляжем — два подвесных бака.'))

# ---------------------------------------------------------------- обшивка
g_skin = group('12 • Обшивка', (0, 0, 0)); g_cut = group('13 • Обшивка разреза', (0, 0, 0))
BANDS = [(RAD, 4.25), (4.25, COCK[0]), (COCK[0], 5.75), (5.75, COCK[1]), (COCK[1], 8.5), (8.5, 9.5), (9.5, 10.6), (10.6, 11.6), (11.6, 12.6), (12.6, 13.6),
         (13.6, SPLIT), (SPLIT, 16.2), (16.2, 17.5), (17.5, 18.9)]
def cut_rule(s0, s1, nm): return nm.endswith('левая') and s0 >= RAD - 0.01 and s1 <= 17.51
def th_y(s, y):
    lo, hi = 0.0, PI / 2
    for _ in range(40):
        m = (lo + hi) / 2
        if B.pt(s, m)[1] > y: lo = m
        else: hi = m
    return m
HATCH = []
for sg in (1, -1):
    for nm, s0, s1, z0, z1 in (('Люк отсека РЛС', 3.25, 4.15, 2.1, 2.85), ('Лючок оборудования', 9.7, 10.3, 2.75, 3.0), ('Лючок проводки', 12.8, 13.3, 2.7, 2.95),
                               ('Люк обслуживания двигателя', 15.25, 16.0, 1.75, 2.65), ('Люк форсажной камеры', 16.4, 17.3, 1.75, 2.65), ('Лючок агрегатов', 17.7, 18.3, 2.0, 2.6)):
        sm = (s0 + s1) / 2; a, b = sorted((body_th_at(B, sm, z0, sg), body_th_at(B, sm, z1, sg)))
        HATCH.append((nm, s0, s1, a, b))
    HATCH.append(('Люк коробки агрегатов', 14.6, 15.5, *sorted((1.5 * PI + sg * 0.25, 1.5 * PI + sg * 0.7))))
for nm, s0, s1, y in (('Люк топливного бака', 10.8, 11.5, 0.22), ('Люк топливного бака', 12.7, 13.4, 0.22), ('Люк доступа к тягам', 16.4, 17.0, 0.18)):
    t = th_y((s0 + s1) / 2, y); HATCH.append((nm, s0, s1, t, PI - t))
FP = []; k = 0
for (s0, s1) in BANDS:
    for nm, t0, t1 in QUAD:
        pieces = [(t0, t1)]
        if COCK[0] <= s0 + 1e-6 and s1 <= COCK[1] + 1e-6 and nm.startswith('верх'):
            pieces = [(t0, CAB_TH[0])] if t0 == 0 else [(CAB_TH[1], t1)]
        if NW[0] <= s0 + 1e-6 and s1 <= NW[1] + 1e-6 and nm.startswith('низ'):
            pieces = [(NW_TH[1], t1)] if t1 == 2 * PI else [(t0, NW_TH[0])]
        for a0, a1 in pieces:
            k += 1
            p = np.array(B.pt((s0 + s1) / 2, (a0 + a1) / 2)); w, h, zc = B.sec((s0 + s1) / 2)
            v = p - np.array([-(s0 + s1) / 2, 0, zc]); v[0] = 0; v = v / max(np.linalg.norm(v), 1e-6) * 0.45
            if s0 >= SPLIT - 1e-6: v = v + np.array([-1.2, 0, 0])
            name = f'Панель фюзеляжа {k}: {nm} сторона, s {s0:.2f}–{s1:.2f} м'
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and cut_rule(s0, s1, nm): continue
                o = B.patch(name, s0, s1, a0, a1, SKIN[k % 3], parent=root, explode=v, gap=0.006, nt=max(6, int((a1 - a0) * 20) + 2), ns=max(4, int((s1 - s0) / 0.085) + 2))
                FP.append((o, s0, s1, a0, a1, nm, cut))
                for hn, h0, h1, ha, hb in HATCH:
                    for off in (0, 2 * PI, -2 * PI):
                        x0, x1 = max(s0 + 0.01, h0), min(s1 - 0.01, h1); y0, y1 = max(a0 + 0.01, ha + off), min(a1 - 0.01, hb + off)
                        if x1 - x0 > 0.06 and y1 - y0 > 0.03:
                            B.patch(hn, x0, x1, y0, y1, DOOR, inset=-0.0035, ns=4, nt=max(4, int((y1 - y0) * 18) + 2), parent=o)
for root in (g_skin, g_cut):
    cut = root is g_cut
    th0, th1 = (PI / 2, 1.5 * PI) if cut else (0, 2 * PI)
    o = B.patch('Радиопрозрачный обтекатель', 0.0, RAD, th0, th1, RADOME, parent=root, explode=(1.4, 0, 0), ns=40, nt=26 if cut else 56)
    gpv = group('Приёмник воздушного давления', (1.0, 0, 0), root)
    cyl('Штанга ПВД', (0.0, 0, 2.45), (1.55, 0, 2.45), 0.035, STL, seg=12, parent=gpv)
    cyl('Приёмник воздушного давления', (1.55, 0, 2.45), (1.9, 0, 2.45), 0.022, STL, seg=12, parent=gpv)
    for a in (0, PI / 2):
        plate('Флюгарка датчика углов', [(1.2, 0.03 * math.cos(a), 2.45 + 0.03 * math.sin(a)), (1.32, 0.03 * math.cos(a), 2.45 + 0.03 * math.sin(a)),
                                          (1.28, 0.14 * math.cos(a), 2.45 + 0.14 * math.sin(a)), (1.22, 0.14 * math.cos(a), 2.45 + 0.14 * math.sin(a))], 0.006, STL,
              normal=(0, -math.sin(a), math.cos(a)), parent=gpv)
# бортовой номер «47» на боковинах воздухозаборников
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
    if ch == '4': return [([(x0 + 0.72 * W_, 0.0), (x0 + 0.72 * W_, H)], False), ([(x0 + 0.72 * W_, H), (x0, 0.32 * H), (x0 + W_, 0.32 * H)], False)]
    if ch == '7': return [([(x0, H), (x0 + W_, H), (x0 + 0.3 * W_, 0.0)], False)]
Bi = Body([(S_IN, 0.52, 1.18, ZI), (8.0, 0.52, 1.22, 2.37), (9.6, 0.32, 1.10, 2.33)], p=4.0)
def number(txt, sg, s0, zc, H, sw, parent):
    x = 0.0; gl = []
    for ch in txt: gl.append(glyph(ch, x, H)); x += 0.58 * H + 0.3 * H
    tw = x - 0.3 * H
    for w, mt, lift in ((sw + 0.04, WHT, 0.005), (sw, RED, 0.009)):
        V = []; Fc = []
        for g_ in gl:
            for P, cl in g_:
                for q in stroke([(px, py - H / 2) for px, py in P], w, cl):
                    base = len(V)
                    for qx, qy in q:
                        sx = s0 + qx if sg > 0 else s0 + tw - qx
                        V.append(Bi.pt(sx, body_th_at(Bi, sx, zc + qy, sg), -lift))
                    Fc.append((base, base + 1, base + 2, base + 3) if sg > 0 else (base + 3, base + 2, base + 1, base))
        mesh('Бортовой номер' if mt is RED else 'Окантовка бортового номера', V, Fc, mt, parent=parent, smooth=False)
for sg in (1, -1):
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and sg > 0: continue
        for nm, t0, t1 in (('верх', 0.0, PI / 2), ('бок', -PI / 2, 0.0)) if sg > 0 else (('верх', PI / 2, PI), ('бок', PI, 1.5 * PI)):
            p = Bi.patch(f'Обшивка воздухозаборника: {nm}', S_IN + 0.03, 9.6, t0, t1, SKIN[1], parent=root, ns=26, nt=14, explode=(0.3, sg * 0.9, 0))
            p.location.y += sg * YI
            if nm == 'верх':
                number('47', sg, 7.95, 2.42, 0.42, 0.07, p)
# обшивка крыла с вырезом под нишу и законцовкой
for side in (1, -1):
    W = WS[side]; nmS = 'левая' if side > 0 else 'правая'
    for i, (u0, u1) in enumerate([(1.0, 2.5), (2.5, AIL[1]), (AIL[1], 4.1), (4.1, 4.3)]):
        for face in (1, -1):
            fn = 'верхняя' if face > 0 else 'нижняя'
            ex = W.normal((u0 + u1) / 2, 0.3, face) * 0.5 + np.array([0, side * 0.9, 0])
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and side > 0 and face > 0: continue
                title = f'Обшивка крыла: {nmS} консоль, {fn} панель {i+1}'
                mt = SKIN[(i + (face > 0)) % 3]
                if i == 0 and face < 0:
                    p = wgrid(W, title, u0, u1, K(0.0), lambda u: min(W.xw0(u), W.xe(u)) if WELL[0] <= u <= WELL[1] else W.xe(u), face, mt, nx=16, parent=root, explode=ex)
                    wgrid(W, title, WELL[0], WELL[1], W.xw1, W.xe, face, mt, nx=10, parent=p)
                    wgrid(W, title, u0, WELL[0], W.xw0, W.xw1, face, mt, nx=6, nu=3, parent=p)
                    wgrid(W, title, WELL[1], u1, W.xw0, W.xw1, face, mt, nx=6, nu=3, parent=p)
                else:
                    p = wgrid(W, title, u0, u1, K(0.0), W.xe if i < 3 else K(0.99), face, mt, nx=28, parent=root, explode=ex)
                if i == 1:
                    red_star('Звезда', np.array(W.pt(3.05, 0.32, face)), W.normal(3.05, 0.32, face), (1, 0, 0), 0.38, p)
                if i == 0 and face > 0:
                    for u in (1.8, 2.3):
                        wgrid(W, 'Лючок бака-отсека', u - 0.14, u + 0.14, lambda uu, f=W.xw1: f(uu) + 0.06, lambda uu, f=W.xw1: f(uu) + 0.14, face, DOOR, nx=3, nu=2, inset=-0.003, parent=p)
                if i == 1 and face < 0:
                    wgrid(W, 'Люк бака-отсека', 2.6, 3.1, K(0.14), K(0.26), face, DOOR, nx=4, nu=3, inset=-0.003, parent=p)
for side in (1, -1):
    skin_surface(TS[side], f'Обшивка стабилизатора: {"левая" if side > 0 else "правая"} половина', [(1.0, 2.55)], 0.995, SKIN, g_skin, g_cut,
                 cut_faces=((1,) if side > 0 else ()), tip=2.68, nx=20)
for p, face, cut in skin_surface(F, 'Обшивка киля', [(3.0, 3.52), (3.52, 5.08)], 0.74, SKIN, g_skin, g_cut, cut_faces=(1,), tip=5.2, nx=22):
    if 'панель 2' in p.name:
        red_star('Звезда', np.array(F.pt(4.05, 0.38, face)), np.array((0, face, 0)), (0, 0, 1), 0.36, p)
HS.append(('Обшивка', B.pt(14.5, math.radians(25)), 'Дюралевая обшивка панелями с лючками.'))

KEEP = ('РЛС «Орёл-Д58»', 'Кабина и кресло КС-4', 'Боковые воздухозаборники', 'Двигатели Р-13-300', 'Треугольное крыло', 'Оперение', 'Шасси', 'Ракеты Р-98')
HS = [h for h in HS if h[0] in KEEP]
finish(OUT, 'su-15', HS, {'01 • Фюзеляж: носовая и средняя часть', '02 • Хвостовая часть фюзеляжа', '08 • Двигатели Р-13-300', '14 • РЛС «Орёл-Д58»'}, 'su-15')
