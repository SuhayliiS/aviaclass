# МиГ-15бис: конструктивная модель со съёмной обшивкой.
# Внутри: шпангоуты, стрингеры и лонжероны фюзеляжа, двигатель ВК-1 (центробежный компрессор с двусторонней крыльчаткой,
# девять трубчатых камер сгорания, турбина, удлинительная труба), раздвоенные воздушные каналы в обход кабины, бак,
# гермокабина с катапультным креслом, опускаемый пушечный лафет (Н-37Д и две НР-23), шасси, ПТБ 300 л.
# Обводы сняты с чертежа трёх видов (img/mig-15-3v, 105,2 px/м): длина 10,1 м, размах 10,08 м, высота 3,6 м.
# s — расстояние от губы воздухозаборника назад, z — от земли. Технологический разъём фюзеляжа — по шпангоуту 13 (s = 5,86).
# Расстановка шпангоутов, нервюр и агрегатов учебная.
# Запуск: python3 mig15bis.py -- <папка вывода>
#   mig-15bis-blender.glb — полная модель; mig-15.glb — внешний вид для страницы самолёта; mig-15-hs.json — аннотации.
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from jetlib import reset, mat, spline
from structlib import *

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/mig15'
os.makedirs(OUT, exist_ok=True)
reset()

# ---------------------------------------------------------------- материалы
SKIN = [mat('Обшивка', (0.77, 0.78, 0.79), 0.82, 0.30), mat('Обшивка, лист 2', (0.71, 0.72, 0.74), 0.82, 0.34),
        mat('Обшивка, лист 3', (0.81, 0.81, 0.80), 0.80, 0.28)]
DOOR = mat('Лючки', (0.64, 0.65, 0.67), 0.78, 0.42)
FR = mat('Силовой набор (грунт)', (0.46, 0.52, 0.40), 0.15, 0.6)
STL = mat('Сталь', (0.42, 0.43, 0.45), 0.9, 0.35)
BOLT = mat('Болты', (0.55, 0.56, 0.58), 0.9, 0.3)
HOLE = mat('Отверстия облегчения', (0.05, 0.05, 0.05), 0.0, 0.9)
DARK = mat('Канал воздухозаборника', (0.12, 0.12, 0.13), 0.3, 0.7)
DUCT = mat('Воздушный канал', (0.40, 0.43, 0.46), 0.6, 0.45)
ENG = mat('Двигатель', (0.36, 0.35, 0.33), 0.85, 0.42)
ENG2 = mat('Корпус компрессора', (0.52, 0.53, 0.55), 0.9, 0.3)
BLADE = mat('Лопатки', (0.70, 0.70, 0.72), 0.95, 0.25)
HOT = mat('Жаровые трубы', (0.50, 0.40, 0.31), 0.8, 0.45)
HOT2 = mat('Удлинительная труба', (0.40, 0.34, 0.30), 0.85, 0.5)
PIPE = mat('Трубопроводы', (0.62, 0.44, 0.26), 0.85, 0.4)
CAB = mat('Кабина', (0.30, 0.36, 0.34), 0.1, 0.65)
BLK = mat('Приборная доска', (0.06, 0.06, 0.07), 0.1, 0.5)
DIAL = mat('Шкала прибора', (0.85, 0.85, 0.80), 0.0, 0.4)
GL = mat('Остекление', (0.55, 0.68, 0.75), 0.0, 0.05, 0.28)
ARMG = mat('Бронестекло', (0.42, 0.56, 0.60), 0.0, 0.05, 0.45)
TYRE = mat('Шина', (0.05, 0.05, 0.05), 0.0, 0.85)
HUB = mat('Колёсный диск', (0.32, 0.40, 0.30), 0.4, 0.5)
GEAR = mat('Стойки шасси', (0.62, 0.63, 0.65), 0.9, 0.28)
CHROME = mat('Шток амортизатора', (0.86, 0.87, 0.89), 1.0, 0.12)
TANK = mat('Топливный бак', (0.45, 0.33, 0.20), 0.0, 0.8)
GUN = mat('Пушки', (0.13, 0.13, 0.14), 0.85, 0.45)
AMMO = mat('Патронные ящики', (0.34, 0.39, 0.29), 0.2, 0.6)
BRASS = mat('Снаряды', (0.72, 0.56, 0.26), 0.9, 0.35)
EQ = mat('Оборудование', (0.25, 0.28, 0.27), 0.3, 0.55)
RED = mat('Звезда', (0.72, 0.05, 0.04), 0.0, 0.5)
WHT = mat('Белая окантовка', (0.92, 0.92, 0.90), 0.0, 0.5)
SEAT = mat('Кресло', (0.22, 0.24, 0.22), 0.3, 0.6)
CUSH = mat('Подушка кресла', (0.30, 0.22, 0.14), 0.0, 0.8)
YEL = mat('Ручки катапультирования', (0.85, 0.65, 0.1), 0.0, 0.5)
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

def obox(name, c, ax, ay, size, material, parent=None, explode=None):
    ax = np.array(ax, float); ax /= np.linalg.norm(ax); ay = np.array(ay, float); ay -= ax * np.dot(ax, ay); ay /= np.linalg.norm(ay)
    az = np.cross(ax, ay); c = np.array(c, float); sx, sy, sz = [v / 2 for v in size]
    V = [tuple(c + ax * x + ay * y + az * z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    return mesh(name, V, BOXF, material, parent, smooth=False, explode=explode)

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
    P = spline(profile, n or max(len(profile) * 6, 12)) if len(profile) > 2 else np.array(profile, float)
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
    return mesh(name, V, F, material, parent, smooth=False)

def vanes(name, axf, quad_sr, n, thick, material, parent=None, phase=0.0, twist=0.0):
    """Радиальные лопатки в меридиональной плоскости: quad_sr=[(s, r)×4] — контур лопатки, n — число лопаток."""
    y0, z0 = axf; V = []; F = []
    for k in range(n):
        a = 2 * PI * k / n + phase; b = len(V)
        for dt in (-thick / 2, thick / 2):
            for s, r in quad_sr:
                aa = a + dt / max(r, 0.05) + twist * (r - quad_sr[0][1])
                V.append((-s, y0 + r * math.cos(aa), z0 + r * math.sin(aa)))
        m = len(quad_sr)
        F.append(tuple(b + j for j in range(m))[::-1]); F.append(tuple(b + m + j for j in range(m)))
        F += [(b + j, b + (j + 1) % m, b + m + (j + 1) % m, b + m + j) for j in range(m)]
    return mesh(name, V, F, material, parent, smooth=False)

def annulus_x(name, s, axf, r0, r1, thick, material, parent=None, seg=48):
    """Плоское кольцо поперёк оси (фланец, диск)."""
    y0, z0 = axf; V = []; F = []
    for ds in (-thick / 2, thick / 2):
        for r in (r0, r1):
            for a in np.linspace(0, 2 * PI, seg, endpoint=False): V.append((-(s + ds), y0 + r * math.cos(a), z0 + r * math.sin(a)))
    q = lambda k, j: k * seg + j % seg
    for j in range(seg):
        F += [(q(0, j), q(1, j), q(1, j + 1), q(0, j + 1)), (q(2, j), q(2, j + 1), q(3, j + 1), q(3, j)),
              (q(1, j), q(3, j), q(3, j + 1), q(1, j + 1)), (q(0, j), q(0, j + 1), q(2, j + 1), q(2, j))]
    return mesh(name, V, F, material, parent, smooth=False)

def bez(p0, p1, p2, n=10):
    p0, p1, p2 = map(np.array, (p0, p1, p2))
    return [tuple((1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2) for t in np.linspace(0, 1, n)]

def red_star(name, c, n, up, R, parent):
    """Звезда ВВС: красная звезда, белая и тонкая красная окантовка."""
    star(name + ' (красная кайма)', c, n, up, R * 1.30, RED, parent=parent, lift=0.004)
    star(name + ' (белая окантовка)', c, n, up, R * 1.18, WHT, parent=parent, lift=0.007)
    star(name, c, n, up, R, RED, parent=parent, lift=0.010)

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

def bolts_on(Bd, pts, name, parent, r=0.011, lift=0.004, h=0.008, seg=6, material=None):
    items = []
    for s, th in pts:
        p = np.array(Bd.pt(s, th, -lift)); n = outward(Bd, s, th, 1.0)
        items.append((tuple(p - n * 0.004), tuple(p + n * h), r))
    return cyls(name, items, material or BOLT, seg=seg, parent=parent, smooth=True)

def rib_holes(S, u, xcs, name, parent, kr=0.26):
    """Отверстия облегчения в нервюре: тёмные диски с отбортовкой."""
    D = []; R = []
    for xc in xcs:
        le, c, off, t = S.st(u); r = half_t(xc, t) * c * kr * 2
        if r < 0.02: continue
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

def wing_stringer(W, xc, face, u0, u1, parent, h=0.02, b=0.016, name='Стрингер'):
    c = W.st((u0 + u1) / 2)[1]; dx = b / 2 / c; us = np.linspace(u0, u1, max(4, int(abs(u1 - u0) / 0.25) + 2)); V = []
    for u in us: V += [W.pt(u, xc - dx, face, 0.004), W.pt(u, xc + dx, face, 0.004), W.pt(u, xc + dx, face, h), W.pt(u, xc - dx, face, h)]
    F = [(i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k) for i in range(len(us) - 1) for k in range(4)]
    F += [(0, 1, 2, 3), tuple((len(us) - 1) * 4 + k for k in (3, 2, 1, 0))]
    return mesh(name, V, F, FR, parent, smooth=False)

def wing_box(W, name, u0, u1, x0, x1, inset, material, parent, nx=8, nu=4):
    xs = np.linspace(x0, x1, nx); loop = [(x, 1) for x in xs[::-1]] + [(x, -1) for x in xs]
    m = len(loop); V = []
    for u in np.linspace(u0, u1, nu):
        for x, f in loop: V.append(W.pt(u, x, f, inset))
    F = grid_faces(nu, m, closed_m=True) + [tuple(range(m))[::-1], tuple((nu - 1) * m + j for j in range(m))]
    return mesh(name, V, F, material, parent)

def split_surface(W, name, u0, u1, x0, tab, mat_main, parent, x1=0.995):
    """Руль/элерон с триммером: tab=(u0,u1)."""
    lo, hi = sorted((u0, u1))
    W.solid(name, lo, tab[0], x0, x1, mat_main, parent=parent)
    W.solid(name, tab[0], tab[1], x0, 0.88, mat_main, parent=parent)
    W.solid(name, tab[1], hi, x0, x1, mat_main, parent=parent)
    W.solid('Триммер', tab[0] + 0.01, tab[1] - 0.01, 0.885, x1, DOOR, parent=parent, nx=6)

def rect_sub(R, H):
    """Вычитание прямоугольника H=(s0,s1,t0,t1) из списка прямоугольников R в координатах (s, θ)."""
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

class BodyY(Body):
    """Тело со смещённой по Y осью: таблица (s, ширина, высота, z центра, y центра)."""
    def sec5(self, s):
        return [float(np.interp(s, self.T[:, 0], self.T[:, k])) for k in (1, 2, 3, 4)]
    def pt(self, s, th, inset=0.0):
        w, h, zc, yc = self.sec5(s); p = self.p; c, si = math.cos(th), math.sin(th)
        a = max(w / 2 - inset, 0.001); b = max(h / 2 - inset, 0.001)
        return (-s, yc + a * math.copysign(abs(c) ** (2 / p), c), zc + b * math.copysign(abs(si) ** (2 / p), si))

# ---------------------------------------------------------------- фюзеляж: (s, ширина, верх, низ) по чертежу
RAW = [(0.00, 0.86, 1.88, 1.02), (0.12, 1.00, 1.92, 0.90), (0.25, 1.11, 1.95, 0.81), (0.50, 1.25, 2.00, 0.71), (0.75, 1.34, 2.04, 0.65),
       (1.00, 1.42, 2.07, 0.62), (1.50, 1.53, 2.10, 0.59), (2.00, 1.57, 2.12, 0.58), (2.50, 1.58, 2.12, 0.57), (3.00, 1.56, 2.12, 0.57),
       (3.50, 1.53, 2.11, 0.57), (4.00, 1.50, 2.09, 0.57), (4.50, 1.45, 2.07, 0.58), (5.00, 1.41, 2.04, 0.59), (5.50, 1.36, 2.00, 0.62),
       (6.00, 1.26, 1.94, 0.65), (6.50, 1.13, 1.86, 0.69), (7.00, 0.98, 1.78, 0.75), (7.50, 0.79, 1.69, 0.84), (7.80, 0.67, 1.64, 0.92),
       (8.05, 0.60, 1.60, 0.99)]
B = Body([(s, w, t - b, (t + b) / 2) for s, w, t, b in RAW], p=2.05)
SEND = 8.05
SPLIT = 5.86                                 # шпангоут 13 — технологический разъём
COCK = (1.18, 3.67); CAB_TH = (math.radians(62.5), math.radians(117.5))
TRAY = (1.40, 2.75); TRAY_TH = (math.radians(238), math.radians(302))   # проём пушечного лафета в днище
NOSEBAY = (0.42, 1.38); NB_TH = (math.radians(256), math.radians(284))
ZE = 1.31                                    # ось двигателя
AXE = (0.0, ZE)
FRAMES = [(0.05, 1, 'lip'), (0.42, 2, ''), (0.80, 3, ''), (1.18, 4, 'bulk'), (1.62, 5, ''), (2.06, 6, ''), (2.50, 7, ''), (3.06, 8, 'strong'),
          (3.62, 9, 'bulk'), (4.18, 10, 'strong'), (4.75, 11, 'strong'), (5.30, 12, ''), (5.84, 13, 'joint'),
          (5.90, '13а', 'joint'), (6.30, 14, ''), (6.70, 15, ''), (7.08, 16, 'strong'), (7.45, 17, ''), (7.88, 18, 'strong'), (8.02, 19, '')]
MID = [0.24, 0.61, 0.99, 1.40, 1.84, 2.28, 2.78, 3.34, 3.90, 4.46, 5.02, 5.58, 6.10, 6.50, 6.89, 7.27, 7.66]

g_fus = group('01 • Фюзеляж: носовая и средняя часть', (0.3, 0, 0.25))
g_tail = group('02 • Хвостовая часть фюзеляжа', (-2.4, 0, 0.15))
f1 = group('Шпангоуты носовой и средней части', (0, 0, 0.25), g_fus); f2 = group('Стрингеры и лонжероны фюзеляжа', (0, 0, -0.2), g_fus)
f3 = group('Шпангоуты хвостовой части', (0, 0, 0.2), g_tail); f4 = group('Стрингеры хвостовой части', (0, 0, -0.2), g_tail)

def frame_ring(nm, s, d, th, mt, par):
    holes = []
    if COCK[0] < s < COCK[1]: holes.append(CAB_TH)
    if TRAY[0] < s < TRAY[1]: holes.append(TRAY_TH)
    if NOSEBAY[0] < s < NOSEBAY[1]: holes.append(NB_TH)
    if not holes: return B.ring(nm, s, d, th, mt, seg=72, parent=par)
    holes.sort(); a = holes[-1][1] - 2 * PI
    for h in holes:
        B.ring(nm, s, d, th, mt, th0=a, th1=h[0], seg=max(12, int((h[0] - a) * 11)), parent=par); a = h[1]

for s, n, kind in FRAMES:
    par = f3 if s > SPLIT + 0.01 else f1
    strong = kind in ('strong', 'joint', 'bulk')
    d = 0.11 if strong else 0.06
    if 4.0 < s < 5.9: d = min(d, 0.075)          # около двигателя — тонкие шпангоуты
    nm = f'Шпангоут {n}' + {'strong': ' (усиленный)', 'joint': ' (стыковой)', 'bulk': ' (гермошпангоут кабины)', 'lip': ' (обечайка воздухозаборника)', '': ''}[kind]
    frame_ring(nm, s, d, 0.035 if strong else 0.022, STL if kind in ('strong', 'joint') else FR, par)
    if kind == 'bulk':      # глухие стенки гермокабины между каналами
        w, h, zc = B.sec(s); zf = 1.18
        plate(f'Стенка шпангоута {n} (гермокабина)', [(-s, 0.36, zf), (-s, -0.36, zf), (-s, -0.36, 1.99), (-s, 0.36, 1.99)], 0.02, FR, normal=(1, 0, 0), parent=par)
for s in MID:
    par = f3 if s > SPLIT else f1
    frame_ring('Промежуточный шпангоут', s, 0.045 if not 4.0 < s < 5.9 else 0.04, 0.016, FR, par)
# стыковые болты по шпангоутам 13 и 13а
bolts_on(B, [(5.84, t) for t in np.linspace(0, 2 * PI, 28, endpoint=False)], 'Стыковые болты шпангоута 13', f1, r=0.014, lift=-0.035, h=0.025, seg=6)
bolts_on(B, [(5.90, t) for t in np.linspace(0, 2 * PI, 28, endpoint=False)], 'Стыковые болты шпангоута 13а', f3, r=0.014, lift=-0.035, h=0.025, seg=6)
NSTR = 22
for k in range(NSTR):
    th = 2 * PI * k / NSTR + PI / NSTR
    segs = [(0.06, SPLIT - 0.03)]
    for (h0, h1), (t0, t1) in ((COCK, CAB_TH), (TRAY, TRAY_TH), (NOSEBAY, NB_TH)):
        if t0 - 0.04 < th < t1 + 0.04:
            nseg = []
            for a, b in segs:
                if b <= h0 or a >= h1: nseg.append((a, b)); continue
                if a < h0: nseg.append((a, h0))
                if b > h1: nseg.append((h1, b))
            segs = nseg
    for a, b in segs:
        if b - a > 0.1: B.stringer('Стрингер', th, a, b, FR, parent=f2)
    B.stringer('Стрингер', th, SPLIT + 0.07, 8.0, FR, parent=f4, h=0.026)
for th in CAB_TH:
    B.stringer('Бимс выреза кабины', th, 0.80, 4.20, STL, h=0.07, b=0.045, parent=f2)
for th in (math.radians(200), math.radians(340)):
    B.stringer('Нижний лонжерон фюзеляжа', th, 0.42, SPLIT - 0.03, STL, h=0.06, b=0.045, parent=f2)
    B.stringer('Лонжерон хвостовой части', th, SPLIT + 0.07, 7.95, STL, h=0.045, b=0.035, parent=f4)
for th in TRAY_TH:
    B.stringer('Окантовка проёма лафета', th, TRAY[0] - 0.2, TRAY[1] + 0.15, STL, h=0.05, b=0.04, parent=f2)
# лебёдки опускания лафета
gw = group('Лебёдки лафета', (0, 0, 0), g_fus)
for s in (TRAY[0] + 0.08, TRAY[1] - 0.08):
    for sg in (1, -1):
        cyl('Барабан лебёдки', (-s, sg * 0.24, 1.08), (-s, sg * 0.34, 1.08), 0.04, STL, seg=14, parent=gw)
        tube('Трос лебёдки', [(-s, sg * 0.29, 1.04), (-s, sg * 0.29, 0.86)], 0.006, BOLT, seg=6, parent=gw)
cyl('Вал лебёдок', (-TRAY[0] - 0.08, 0.0, 1.08), (-TRAY[1] + 0.08, 0.0, 1.08), 0.015, STL, seg=8, parent=gw)
HS.append(('Шпангоуты и стрингеры', B.pt(5.0, math.radians(35)), 'Полумонокок: шпангоуты, стрингеры, лонжероны и работающая обшивка. Усиленные шпангоуты стоят по лонжеронам крыла, у двигателя и у киля, глухие — спереди и сзади гермокабины.'))

# ---------------------------------------------------------------- воздухозаборник, каналы, бак
g_air = group('09 • Воздушные каналы и топливный бак', (0.9, 0, 0.75))
zc0 = B.sec(0.0)[2]
revolve('Губа воздухозаборника', [(-0.005, 0.405), (0.0, 0.425), (0.02, 0.435), (0.06, 0.428), (0.10, 0.40), (0.14, 0.385)], lambda s: (0, zc0), SKIN[0], seg=72, parent=g_air)
revolve('Обечайка воздухозаборника', [(0.0, 0.43), (0.04, 0.435), (0.12, 0.47)], lambda s: (0, zc0), SKIN[0], seg=72, parent=g_air)
DUCT_T = [(0.14, 0.37, 0.77, zc0, 0.19), (0.50, 0.37, 0.76, 1.38, 0.25), (1.00, 0.32, 0.70, 1.27, 0.39), (1.50, 0.29, 0.64, 1.22, 0.48),
          (2.20, 0.28, 0.62, 1.20, 0.50), (2.90, 0.28, 0.62, 1.20, 0.50), (3.40, 0.30, 0.64, 1.22, 0.47), (3.86, 0.38, 0.74, 1.28, 0.34)]
for sg, nm in ((1, 'левый'), (-1, 'правый')):
    gd = group(f'Воздушный канал {nm}', (0, sg * 0.35, 0), g_air)
    Dd = BodyY([(s, w, h, z, sg * y) for s, w, h, z, y in DUCT_T], p=2.3, n=160)
    Dd.patch('Воздушный канал', 0.14, 3.86, 0, 2 * PI, DUCT, ns=60, nt=40, parent=gd)
    for s in (0.6, 1.2, 1.8, 2.4, 3.0, 3.6):
        Dd.ring('Обруч канала', s, -0.012, 0.025, FR, seg=40, parent=gd)
    Dd.patch('Внутренняя поверхность канала', 0.14, 3.86, 2 * PI, 0, DARK, ns=40, nt=32, inset=0.008, parent=gd)
plate('Разделительная перегородка', [(-0.10, 0, zc0 + 0.37), (-1.10, 0, 1.25 + 0.38), (-1.10, 0, 1.25 - 0.37), (-0.10, 0, zc0 - 0.37)], 0.03, DARK, normal=(0, 1, 0), parent=g_air)
cyl('Кромка перегородки', (-0.09, 0, zc0 + 0.37), (-0.09, 0, zc0 - 0.37), 0.016, SKIN[0], seg=10, parent=g_air)
# фара в перегородке воздухозаборника
revolve('Посадочная фара', [(0.30, 0.0), (0.31, 0.06), (0.42, 0.065)], (0, zc0 + 0.30), GL, seg=20, parent=g_air)
# основной бак: подковообразный, над каналами за кабиной
gtk = group('Основной топливный бак', (0, 0, 0.55), g_air)
Bt = Body([(3.70, 1.02, 0.48, 1.78), (3.90, 1.06, 0.52, 1.77), (4.10, 1.02, 0.48, 1.78)], p=2.6, n=40)
Bt.patch('Основной топливный бак (верхняя часть)', 3.70, 4.10, 0, PI, TANK, ns=10, nt=40, parent=gtk)
for sg in (1, -1):
    Bs = BodyY([(3.70, 0.17, 0.54, 1.32, sg * 0.60), (3.90, 0.18, 0.56, 1.30, sg * 0.59), (4.10, 0.17, 0.54, 1.30, sg * 0.57)], p=2.6, n=30)
    Bs.patch('Основной топливный бак (боковой отсек)', 3.70, 4.10, 0, 2 * PI, TANK, ns=8, nt=28, parent=gtk)
for s in (3.71, 4.09):
    V = [Bt.pt(s, t) for t in np.linspace(0, PI, 30)]
    mesh('Стенка бака', V, [tuple(range(30))], TANK, parent=gtk, smooth=False)
cyl('Заливная горловина', (-3.9, 0.12, 2.01), (-3.9, 0.12, 2.065), 0.045, STL, seg=14, parent=gtk)
tube('Топливопровод к двигателю', [(-4.05, -0.62, 1.00), (-4.10, -0.50, 0.92), (-4.12, -0.25, 0.92)], 0.016, PIPE, parent=g_air, n=14)
HS.append(('Воздушные каналы', (-1.5, 0.52, 1.5), 'Воздух из лобового воздухозаборника делится перегородкой на два канала. Они обходят кабину по бортам и снова сходятся перед двигателем.'))

# ---------------------------------------------------------------- кабина лётчика (гермокабина между шпангоутами 4 и 9)
g_cab = group('03 • Кабина лётчика', (0.15, 0, 1.3))
zf = 1.18
plate('Пол кабины', [(-1.20, 0.30, zf), (-3.60, 0.34, zf), (-3.60, -0.34, zf), (-1.20, -0.30, zf)], 0.02, CAB, parent=g_cab)
for sg in (1, -1):
    yw = sg * 0.37
    plate('Борт кабины', [(-1.20, yw, zf), (-3.60, yw, zf), (-3.60, yw, 1.68), (-1.20, yw, 1.68)], 0.012, CAB, normal=(0, 1, 0), parent=g_cab)
    for s in (1.62, 2.06, 2.50, 3.06):
        box('Стойка борта кабины', (-s, yw - sg * 0.02, (zf + 2.0) / 2), (0.025, 0.03, 2.0 - zf), FR, parent=g_cab)
    tube('Трубопроводы и жгуты по борту', [(-1.25, yw - sg * 0.03, 1.95), (-3.55, yw - sg * 0.03, 1.95)], 0.012, PIPE, seg=6, parent=g_cab)
    box('Боковой пульт', (-2.85, sg * 0.31, 1.70), (1.0, 0.12, 0.05), EQ, parent=g_cab)
    box('Стенка бокового пульта', (-2.85, sg * 0.25, 1.46), (1.0, 0.012, 0.48), EQ, parent=g_cab)
    boxes('Тумблеры и щитки пульта', [((-2.45 - 0.11 * k, sg * 0.31, 1.735), (0.05, 0.04, 0.03)) for k in range(7)], BLK, parent=g_cab)
    cyl('Педаль: тяга', (-1.62, sg * 0.14, zf + 0.14), (-1.85, sg * 0.14, zf + 0.08), 0.012, STL, seg=8, parent=g_cab)
    plate('Педаль', [(-1.56, sg * 0.10, zf + 0.06), (-1.56, sg * 0.19, zf + 0.06), (-1.62, sg * 0.19, zf + 0.27), (-1.62, sg * 0.10, zf + 0.27)], 0.02, BLK, normal=(1, 0, -0.3), parent=g_cab)
cyl('Ось педалей', (-1.75, 0.2, zf + 0.07), (-1.75, -0.2, zf + 0.07), 0.02, STL, seg=10, parent=g_cab)
cyl('Рычаг управления двигателем', (-2.75, 0.31, 1.72), (-2.62, 0.31, 1.88), 0.011, STL, seg=8, parent=g_cab)
cyl('Рукоятка РУД', (-2.62, 0.31, 1.88), (-2.60, 0.31, 1.93), 0.024, BLK, seg=10, parent=g_cab)
box('Сектор газа', (-2.70, 0.31, 1.735), (0.30, 0.09, 0.03), EQ, parent=g_cab)
box('Чехол основания ручки', (-2.30, 0, zf + 0.06), (0.14, 0.14, 0.1), BLK, parent=g_cab)
cyl('Ручка управления', (-2.30, 0, zf + 0.1), (-2.24, 0, zf + 0.58), 0.017, STL, seg=10, parent=g_cab)
cyl('Рукоятка ручки', (-2.24, 0, zf + 0.56), (-2.23, 0, zf + 0.70), 0.028, BLK, seg=12, parent=g_cab)
box('Гашетка', (-2.21, 0, zf + 0.64), (0.02, 0.02, 0.03), RED, parent=g_cab)
cyl('Тяга управления', (-2.30, 0, zf + 0.02), (-3.6, 0, zf + 0.02), 0.012, STL, seg=8, parent=g_cab)
gp = group('Приборная доска и прицел АСП-3Н', (0.15, 0, 0.1), g_cab)
plate('Приборная доска', [(-1.60, 0.30, 1.72), (-1.60, 0.30, 1.96), (-1.60, 0.18, 2.04), (-1.60, -0.18, 2.04), (-1.60, -0.30, 1.96), (-1.60, -0.30, 1.72), (-1.60, -0.12, 1.64), (-1.60, 0.12, 1.64)],
      0.025, BLK, normal=(1, 0, 0.12), parent=gp)
for yy, zz, r in [(-0.20, 1.93, 0.042), (-0.10, 1.95, 0.042), (0.0, 1.96, 0.045), (0.10, 1.95, 0.042), (0.20, 1.93, 0.042),
                  (-0.22, 1.82, 0.036), (-0.12, 1.84, 0.042), (0.0, 1.84, 0.042), (0.12, 1.84, 0.042), (0.22, 1.82, 0.036),
                  (-0.07, 1.72, 0.03), (0.07, 1.72, 0.03), (-0.18, 1.73, 0.028), (0.18, 1.73, 0.028)]:
    cyl('Ободок прибора', (-1.585, yy, zz), (-1.575, yy, zz), r + 0.006, STL, seg=20, parent=gp)
    cyl('Прибор', (-1.574, yy, zz), (-1.572, yy, zz), r, DIAL, seg=20, parent=gp)
box('Козырёк приборной доски', (-1.56, 0, 2.05), (0.12, 0.62, 0.02), BLK, parent=gp)
# прицел АСП-3Н: корпус с гироблоком, головка, отражатель
box('Прицел АСП-3Н: корпус', (-1.70, 0.0, 2.12), (0.26, 0.13, 0.12), BLK, parent=gp)
cyl('Прицел АСП-3Н: гироблок', (-1.60, 0.0, 2.11), (-1.84, 0.0, 2.11), 0.055, EQ, seg=16, parent=gp)
box('Прицел АСП-3Н: головка', (-1.66, 0.0, 2.21), (0.10, 0.10, 0.07), BLK, parent=gp)
plate('Прицел АСП-3Н: отражатель', [(-1.74, 0.05, 2.24), (-1.74, -0.05, 2.24), (-1.70, -0.05, 2.33), (-1.70, 0.05, 2.33)], 0.004, ARMG, normal=(0.9, 0, -0.45), parent=gp)
box('Прицел АСП-3Н: налобник', (-1.86, 0.0, 2.15), (0.04, 0.10, 0.05), CUSH, parent=gp)
# катапультное кресло
seat = group('Катапультное кресло', (0, 0, 0.75), g_cab)
sc = 2.92
box('Рама кресла', (-sc, 0, 1.38), (0.34, 0.36, 0.30), STL, parent=seat)
boxes('Чашка сиденья', [((-sc, 0, 1.54), (0.44, 0.46, 0.03)), ((-sc, 0.225, 1.63), (0.44, 0.02, 0.2)), ((-sc, -0.225, 1.63), (0.44, 0.02, 0.2)),
                         ((-sc + 0.22, 0, 1.59), (0.02, 0.46, 0.1))], SEAT, parent=seat)
box('Чехол парашюта (сиденье)', (-sc, 0, 1.61), (0.40, 0.40, 0.12), CUSH, parent=seat)
plate('Спинка', [(-sc - 0.21, 0.23, 1.56), (-sc - 0.32, 0.23, 2.22), (-sc - 0.32, -0.23, 2.22), (-sc - 0.21, -0.23, 1.56)], 0.04, SEAT, normal=(1, 0, 0.15), parent=seat)
plate('Подушка спинки', [(-sc - 0.18, 0.19, 1.66), (-sc - 0.27, 0.19, 2.16), (-sc - 0.27, -0.19, 2.16), (-sc - 0.18, -0.19, 1.66)], 0.04, CUSH, normal=(1, 0, 0.15), parent=seat)
plate('Бронезаголовник', [(-sc - 0.34, 0.14, 2.20), (-sc - 0.36, 0.14, 2.33), (-sc - 0.36, -0.14, 2.33), (-sc - 0.34, -0.14, 2.20)], 0.04, STL, normal=(1, 0, 0.15), parent=seat)
box('Подголовник', (-sc - 0.31, 0, 2.25), (0.05, 0.2, 0.10), CUSH, parent=seat)
for sg in (1, -1):
    box('Подлокотник', (-sc + 0.02, sg * 0.24, 1.78), (0.34, 0.05, 0.05), SEAT, parent=seat)
    cyl('Ручка катапультирования', (-sc + 0.16, sg * 0.24, 1.80), (-sc + 0.20, sg * 0.24, 1.86), 0.014, YEL, seg=8, parent=seat)
    plate('Плечевой ремень', [(-sc - 0.29, sg * 0.12, 2.18), (-sc - 0.12, sg * 0.10, 1.98), (-sc - 0.10, sg * 0.07, 1.98), (-sc - 0.27, sg * 0.09, 2.18)], 0.006, CUSH, normal=(0.6, 0, 0.8), parent=seat)
    box('Каретка кресла', (-sc - 0.40, sg * 0.17, 1.80), (0.06, 0.05, 0.40), STL, parent=seat)
    plate('Подножка', [(-sc + 0.24, sg * 0.12, 1.30), (-sc + 0.40, sg * 0.12, 1.26), (-sc + 0.40, sg * 0.22, 1.26), (-sc + 0.24, sg * 0.22, 1.30)], 0.012, STL, parent=seat)
cyl('Стреляющий механизм', (-sc - 0.42, 0, 1.45), (-sc - 0.42, 0, 2.10), 0.035, STL, seg=14, parent=seat)
# направляющие кресла и бронеспинка на гермошпангоуте 9
for sg in (1, -1):
    box('Направляющая кресла', (-3.38, sg * 0.17, 1.76), (0.05, 0.04, 0.88), STL, parent=g_cab)
plate('Бронеспинка', [(-3.42, 0.27, 1.40), (-3.43, 0.27, 2.12), (-3.43, -0.27, 2.12), (-3.42, -0.27, 1.40)], 0.016, STL, normal=(1, 0, 0), parent=g_cab)
box('Блок оборудования', (-0.62, 0.0, 1.88), (0.26, 0.30, 0.14), EQ, parent=g_cab)
box('Аккумулятор', (-0.98, 0.0, 1.88), (0.22, 0.20, 0.15), BLK, parent=g_cab)
for sg in (1, -1):
    cyl('Кислородный баллон', (-0.45, sg * 0.26, 1.86), (-1.05, sg * 0.26, 1.86), 0.05, STL, seg=14, parent=g_cab)
HS.append(('Кабина лётчика', (-2.4, 0, 2.5), 'Герметичная кабина между глухими шпангоутами 4 и 9: приборная доска, прицел АСП-3Н, ручка управления, педали, РУД. Катапультное кресло ходит по направляющим на заднем гермошпангоуте, за спиной лётчика — бронеспинка.'))

# ---------------------------------------------------------------- фонарь
g_can = group('04 • Фонарь кабины', (0.2, 0, 1.9))
zb = 2.02
CANT = [(1.18, 0.66, 2.05), (1.35, 0.68, 2.20), (1.66, 0.71, 2.40), (2.00, 0.73, 2.46), (2.40, 0.74, 2.48), (2.80, 0.73, 2.47),
        (3.00, 0.72, 2.44), (3.30, 0.70, 2.38), (3.50, 0.66, 2.25), (3.67, 0.60, 2.07)]
Bc = Body([(s, w, 2 * (t - zb), zb) for s, w, t in CANT], p=2.5)
Bc.patch('Козырёк', 1.19, 1.66, 0.02, PI - 0.02, GL, ns=14, nt=40, parent=g_can)
plate('Лобовое бронестекло', [Bc.pt(1.22, PI / 2 + 0.55, 0.030), Bc.pt(1.22, PI / 2 - 0.55, 0.030), Bc.pt(1.62, PI / 2 - 0.40, 0.030), Bc.pt(1.62, PI / 2 + 0.40, 0.030)], 0.055, ARMG,
      normal=(0.45, 0, 0.9), parent=g_can)
for t in (PI / 2 + 0.58, PI / 2 - 0.58):
    tube('Стойка козырька', [Bc.pt(s, t, -0.004) for s in np.linspace(1.19, 1.66, 8)], 0.013, STL, seg=8, parent=g_can)
slid = group('Сдвижная часть фонаря', (-0.55, 0, 0.25), g_can)
Bc.patch('Остекление сдвижной части', 1.68, 2.99, 0.02, PI - 0.02, GL, ns=30, nt=40, inset=-0.008, parent=slid)
Bc.patch('Неподвижная задняя часть фонаря', 3.00, 3.67, 0.02, PI - 0.02, GL, ns=16, nt=40, parent=g_can)
for s, par, ins in ((1.19, g_can, 0), (1.66, g_can, 0), (1.69, slid, -0.008), (2.14, slid, -0.008), (2.98, slid, -0.008), (3.01, g_can, 0), (3.66, g_can, 0)):
    Bc.ring('Переплёт фонаря', s, 0.035 + ins, 0.03, STL, th0=0.03, th1=PI - 0.03, seg=36, parent=par)
for t in (0.04, PI - 0.04):
    Bc.stringer('Нижний пояс сдвижной части', t, 1.69, 2.98, STL, h=0.03, b=0.03, parent=slid)
    Bc.stringer('Нижний пояс козырька', t, 1.19, 1.66, STL, h=0.03, b=0.03, parent=g_can)
    Bc.stringer('Нижний пояс задней части', t, 3.01, 3.66, STL, h=0.03, b=0.03, parent=g_can)
for sg in (1, -1):
    tube('Рельс фонаря', [(-1.75, sg * 0.375, zb + 0.005), (-3.0, sg * 0.375, zb + 0.005), (-3.9, sg * 0.36, 2.05)], 0.011, STL, seg=8, parent=g_can)
    box('Ручка аварийного сброса фонаря', (-2.6, sg * 0.34, zb + 0.06), (0.06, 0.02, 0.03), RED, parent=slid)
    box('Замок фонаря', (-1.72, sg * 0.36, zb + 0.03), (0.05, 0.03, 0.04), STL, parent=slid)
# мачта антенны на задней части фонаря и антенный провод к килю
plate('Мачта антенны', [(-3.22, 0.012, 2.38), (-3.38, 0.012, 2.40), (-3.40, 0.012, 2.47), (-3.33, 0.012, 2.47)], 0.02, STL, normal=(0, 1, 0), parent=g_can)
HS.append(('Фонарь кабины', Bc.pt(2.4, PI / 2), 'Фонарь: неподвижный козырёк с лобовым бронестеклом, сдвижная назад часть на рельсах и неподвижная задняя часть с мачтой антенны.'))

# ---------------------------------------------------------------- двигатель ВК-1
g_eng = group('08 • Двигатель ВК-1', (-1.15, 0, -0.05))
WA, WB = -1.1, 1.1          # вырез в корпусах с левого борта (θ около 0)
gi = group('Входное устройство и агрегаты', (0.25, 0, 0), g_eng)
revolve('Носовой кожух стартера', [(3.78, 0.0), (3.82, 0.07), (3.92, 0.13), (4.06, 0.165), (4.20, 0.175)], AXE, ENG2, seg=40, parent=gi)
revolve('Коробка приводов', [(3.95, 0.185), (3.98, 0.235), (4.10, 0.24), (4.13, 0.19)], AXE, ENG, seg=40, parent=gi)
revolve('Передний входной патрубок', [(4.10, 0.45), (4.14, 0.425), (4.22, 0.415), (4.30, 0.43)], AXE, ENG2, seg=56, parent=gi)
for k in range(8):
    a = PI / 8 + k * PI / 4
    plate('Стойка входного патрубка', [(-4.16, 0.18 * math.cos(a), ZE + 0.18 * math.sin(a)), (-4.16, 0.415 * math.cos(a), ZE + 0.415 * math.sin(a)),
                                      (-4.30, 0.42 * math.cos(a), ZE + 0.42 * math.sin(a)), (-4.30, 0.18 * math.cos(a), ZE + 0.18 * math.sin(a))], 0.016, ENG,
          normal=(0, -math.sin(a), math.cos(a)), parent=gi)
for r in (0.23, 0.29, 0.35, 0.41):
    tube('Защитная сетка', [(-4.11, r * math.cos(a), ZE + r * math.sin(a)) for a in np.linspace(0, 2 * PI, 48, endpoint=False)], 0.004, STL, seg=5, parent=gi, closed=True)
cyls('Защитная сетка', [((-4.11, 0.18 * math.cos(a), ZE + 0.18 * math.sin(a)), (-4.11, 0.43 * math.cos(a), ZE + 0.43 * math.sin(a)), 0.004) for a in np.linspace(0, 2 * PI, 24, endpoint=False)], STL, seg=5, parent=gi)
# агрегаты на коробке приводов (сверху и снизу)
cyl('Генератор', (-3.95, 0.0, ZE + 0.33), (-4.25, 0.0, ZE + 0.33), 0.075, ENG, seg=18, parent=gi)
box('Привод генератора', (-4.05, 0, ZE + 0.25), (0.10, 0.08, 0.10), ENG, parent=gi)
cyl('Топливный насос', (-3.98, 0.17, ZE - 0.30), (-4.18, 0.17, ZE - 0.30), 0.055, STL, seg=14, parent=gi)
box('Регулятор подачи топлива', (-4.02, -0.16, ZE - 0.30), (0.16, 0.10, 0.10), EQ, parent=gi)
revolve('Масляный бак', [(3.92, 0.02), (3.96, 0.07), (4.20, 0.075), (4.24, 0.02)], (0.18, ZE + 0.27), STL, seg=16, parent=gi, cap0=True, cap1=True)
cyl('Масляный насос', (-4.0, -0.15, ZE + 0.24), (-4.12, -0.15, ZE + 0.24), 0.04, ENG, seg=12, parent=gi)
tube('Маслопровод', [(-4.0, 0.18, ZE + 0.20), (-4.05, 0.12, ZE + 0.20), (-4.08, 0.05, ZE + 0.21)], 0.008, PIPE, seg=6, parent=gi)
tube('Топливопровод от насоса', [(-4.18, 0.17, ZE - 0.30), (-4.4, 0.4, ZE - 0.55), (-4.70, 0.48, ZE - 0.52), (-4.78, 0.50, ZE - 0.45)], 0.01, PIPE, seg=8, parent=gi, n=18)
gc = group('Центробежный компрессор', (0.0, 0.0, 0), g_eng)
CMP = [(4.30, 0.43), (4.33, 0.52), (4.38, 0.60), (4.45, 0.645), (4.55, 0.645), (4.62, 0.60), (4.67, 0.52), (4.70, 0.43)]
shell('Корпус компрессора (с вырезом)', CMP, AXE, ENG2, WB, WA + 2 * PI, seg=48, parent=gc)
for a in (WA, WB):
    tube('Окантовка выреза', [(-s, r * math.cos(a), ZE + r * math.sin(a)) for s, r in spline(CMP, 20)[:, :2]], 0.008, STL, seg=6, parent=gc)
annulus_x('Фланец корпуса компрессора', 4.50, AXE, 0.63, 0.67, 0.02, STL, parent=gc, seg=64)
revolve('Ступица крыльчатки', [(4.30, 0.06), (4.34, 0.13), (4.50, 0.16), (4.66, 0.13), (4.70, 0.06)], AXE, STL, seg=32, parent=gc)
cyl('Диск крыльчатки', (-4.485, 0, ZE), (-4.515, 0, ZE), 0.43, BLADE, seg=56, parent=gc)
# двусторонняя крыльчатка: лопатки на обеих сторонах диска (по 29)
vanes('Лопатки крыльчатки (передняя сторона)', AXE, [(4.33, 0.14), (4.33, 0.30), (4.46, 0.43), (4.485, 0.43), (4.485, 0.14)], 29, 0.008, BLADE, parent=gc)
vanes('Лопатки крыльчатки (задняя сторона)', AXE, [(4.515, 0.14), (4.515, 0.43), (4.54, 0.43), (4.67, 0.30), (4.67, 0.14)], 29, 0.008, BLADE, parent=gc)
blades('Лопаточный диффузор', 4.50, AXE, 0.455, 0.61, 24, 0.06, 1.2, ENG, parent=gc)
revolve('Задний входной патрубок', [(4.68, 0.42), (4.72, 0.40), (4.76, 0.36)], AXE, ENG2, seg=48, parent=gc)
# девять отводящих патрубков к камерам сгорания
ROUT = []
for k in range(9):
    a = 2 * PI * (k + 0.5) / 9
    e = lambda r, a=a: (r * math.cos(a), ZE + r * math.sin(a))
    P = bez((-4.50, *e(0.60)), (-4.62, *e(0.64)), (-4.80, *e(0.52)), 12)
    tube('Отводящий патрубок', P, 0.068, ENG2, seg=16, parent=gc)
    ROUT.append(a)
gk = group('Камеры сгорания', (0, 0, 0.0), g_eng)
for k, a in enumerate(ROUT):
    ca, sa = math.cos(a), math.sin(a)
    p0 = np.array([-4.80, 0.52 * ca, ZE + 0.52 * sa]); p1 = np.array([-5.47, 0.40 * ca, ZE + 0.40 * sa])
    tube(f'Камера сгорания {k + 1}', [tuple(p0 + (p1 - p0) * t) for t in np.linspace(0, 1, 12)],
         lambda t: 0.105 * min(1.0, 0.75 + t * 4) if t < 0.1 else (0.105 if t < 0.85 else 0.105 - (t - 0.85) * 0.25), HOT, seg=20, parent=gk)
    for t in (0.12, 0.5, 0.86):
        q = p0 + (p1 - p0) * t; d = (p1 - p0) / np.linalg.norm(p1 - p0)
        cyl('Хомут камеры', tuple(q - d * 0.012), tuple(q + d * 0.012), 0.112, STL, seg=20, parent=gk)
    cyl('Форсунка', tuple(p0 + np.array([0.06, 0, 0])), tuple(p0), 0.018, STL, seg=8, parent=gk)
    # патрубок пламепереброса к соседней камере
    a2 = ROUT[(k + 1) % 9]; q1 = p0 + (p1 - p0) * 0.32; q2 = np.array([q1[0], 0.48 * math.cos(a2), ZE + 0.48 * math.sin(a2)])
    m = (q1 + q2) / 2; dv = q2 - q1; dv /= np.linalg.norm(dv)
    cyl('Патрубок пламепереброса', tuple(q1 + dv * 0.09), tuple(q2 - dv * 0.09), 0.022, HOT, seg=10, parent=gk)
    if k in (2, 6):
        q = p0 + (p1 - p0) * 0.2; out = np.array([0, ca, sa])
        cyl('Свеча зажигания', tuple(q + out * 0.09), tuple(q + out * 0.17), 0.016, STL, seg=8, parent=gk)
tube('Топливный коллектор', [(-4.70, 0.58 * math.cos(a), ZE + 0.58 * math.sin(a)) for a in np.linspace(0, 2 * PI, 54, endpoint=False)], 0.012, PIPE, seg=8, parent=gk, closed=True)
for a in ROUT:
    tube('Подвод топлива к форсунке', [(-4.70, 0.58 * math.cos(a), ZE + 0.58 * math.sin(a)), (-4.71, 0.55 * math.cos(a), ZE + 0.55 * math.sin(a)),
                                       (-4.74, 0.53 * math.cos(a), ZE + 0.53 * math.sin(a))], 0.006, PIPE, seg=6, parent=gk)
revolve('Корпус вала', [(4.70, 0.16), (4.9, 0.15), (5.3, 0.15), (5.48, 0.19)], AXE, ENG, seg=32, parent=gk)
gtb = group('Турбина', (-0.3, 0, 0), g_eng)
revolve('Сопловой короб', [(5.44, 0.47), (5.50, 0.45), (5.58, 0.43)], AXE, HOT, seg=56, parent=gtb)
revolve('Внутренний кожух соплового аппарата', [(5.44, 0.20), (5.58, 0.22)], AXE, HOT, seg=40, parent=gtb)
blades('Сопловой аппарат турбины', 5.585, AXE, 0.22, 0.42, 30, 0.04, -0.7, HOT, parent=gtb)
cyl('Диск турбины', (-5.63, 0, ZE), (-5.67, 0, ZE), 0.225, STL, seg=40, parent=gtb)
blades('Рабочие лопатки турбины', 5.65, AXE, 0.225, 0.41, 54, 0.035, 0.75, BLADE, parent=gtb)
shell('Корпус турбины (с вырезом)', [(5.58, 0.43), (5.65, 0.435), (5.72, 0.43)], AXE, STL, WB, WA + 2 * PI, seg=48, parent=gtb)
revolve('Выходной корпус', [(5.72, 0.43), (5.79, 0.415), (5.86, 0.405)], AXE, HOT, seg=56, parent=gtb)
revolve('Выходной конус', [(5.68, 0.22), (5.76, 0.19), (5.86, 0.12), (5.93, 0.03), (5.95, 0.0)], AXE, HOT, seg=40, parent=gtb)
for k in range(4):
    a = PI / 4 + k * PI / 2
    plate('Стойка выходного корпуса', [(-5.75, 0.19 * math.cos(a), ZE + 0.19 * math.sin(a)), (-5.75, 0.42 * math.cos(a), ZE + 0.42 * math.sin(a)),
                                       (-5.82, 0.41 * math.cos(a), ZE + 0.41 * math.sin(a)), (-5.82, 0.16 * math.cos(a), ZE + 0.16 * math.sin(a))], 0.012, STL,
          normal=(0, -math.sin(a), math.cos(a)), parent=gtb)
annulus_x('Фланец выходного корпуса', 5.855, AXE, 0.40, 0.44, 0.02, STL, parent=gtb, seg=64)
for sg in (1, -1):
    cyl('Цапфа подвески двигателя', (-4.50, sg * 0.645, ZE), (-4.50, sg * 0.71, ZE), 0.035, STL, seg=12, parent=g_eng)
    cyl('Задняя подвеска двигателя', (-5.60, sg * 0.30, ZE + 0.33), (-5.30, sg * 0.42, ZE + 0.55), 0.016, STL, seg=8, parent=g_eng)
HS.append(('Двигатель ВК-1', (-4.5, 0.64, ZE + 0.1), 'Турбореактивный ВК-1 тягой 2700 кгс. Центробежный компрессор с двусторонней крыльчаткой: воздух входит и спереди, и сзади. Дальше девять трубчатых камер сгорания и одноступенчатая турбина. В корпусах сделаны вырезы.'))

# удлинительная труба и сопло — уходят вместе с хвостовой частью
gpipe = group('15 • Удлинительная труба и сопло', (-2.4, 0, 0.15))
PIPE_P = [(5.90, 0.40), (6.10, 0.385), (6.80, 0.355), (7.50, 0.32), (8.00, 0.295)]
revolve('Удлинительная труба', PIPE_P, AXE, HOT2, seg=48, parent=gpipe)
shell('Теплоизоляционный кожух (с вырезом)', [(s, r + 0.03) for s, r in PIPE_P[:-1]] + [(7.85, 0.31)], AXE, STL, 0.9, 2 * PI - 0.9, seg=40, parent=gpipe)
revolve('Реактивное сопло', [(7.98, 0.30), (8.03, 0.295), (8.075, 0.29)], AXE, ENG, seg=48, parent=gpipe)
annulus_x('Фланец удлинительной трубы', 5.92, AXE, 0.40, 0.44, 0.02, STL, parent=gpipe, seg=64)
for s in (6.45, 7.05, 7.65):
    r = float(np.interp(s, [p[0] for p in PIPE_P], [p[1] for p in PIPE_P])) + 0.035
    revolve('Хомут кожуха', [(s - 0.015, r), (s + 0.015, r)], AXE, STL, seg=40, parent=gpipe)
    for sg in (1, -1):
        cyl('Ролик опоры трубы', (-s, sg * r, ZE), (-s, sg * (B.sec(s)[0] / 2 - 0.03), ZE), 0.018, STL, seg=8, parent=gpipe)

# ---------------------------------------------------------------- крыло
ZW = 1.33; DIH = math.tan(math.radians(-2.0))
def wst(y, le, te, t): return (y, le, te - le, ZW + (y - 0.75) * DIH, t)
WING = [wst(0.60, 2.10, 5.00, 0.10), wst(1.00, 2.42, 5.04, 0.10), wst(1.25, 2.63, 5.09, 0.10), wst(4.50, 5.25, 6.98, 0.09),
        wst(4.80, 5.48, 6.92, 0.088), wst(4.98, 5.64, 6.70, 0.085), wst(5.04, 5.74, 6.52, 0.08)]
FLAP = (0.80, 3.00); AIL = (3.05, 4.84); XH = 0.72; TAB = (3.25, 3.80)
FENCES = (1.82, 2.58)
WELL = (0.80, 1.74, 0.36, 0.66)
RIBS = [0.78, 1.00, 1.25, 1.50, 1.82, 2.04, 2.28, 2.58, 2.82, 3.05, 3.30, 3.55, 3.80, 4.05, 4.30, 4.55, 4.84]
WS = {}
for side, nm in ((1, 'левое'), (-1, 'правое')):
    W = Surf(WING, side=side); WS[side] = W
    g = group(f'0{5 if side > 0 else 6} • Крыло {nm}', (0, side * 1.6, 0.1))
    gs = group('Лонжероны, нервюры и стрингеры', (0, 0, 0), g)
    W.spar('Передняя стенка', 0.07, 0.76, 4.84, FR, flange=0.03, web=0.005, parent=gs)
    W.spar('Главный лонжерон', 0.30, 0.76, 4.84, STL, flange=0.09, web=0.01, parent=gs)
    W.spar('Задний лонжерон', 0.68, 0.76, 4.84, FR, flange=0.06, parent=gs)
    for u in RIBS:
        strong = u in (0.78, 1.82, 3.05, 4.84)
        if WELL[0] < u < WELL[1]:
            W.rib('Нервюра', u, 0.02, WELL[2], FR, parent=gs, nx=10); W.rib('Нервюра', u, WELL[3], 0.70, FR, parent=gs, nx=6)
            rib_holes(W, u, (0.18,), 'Отверстие облегчения', gs)
        else:
            W.rib('Нервюра' + (' усиленная' if strong else ''), u, 0.02, 0.70, FR, parent=gs, thick=0.02 if strong else 0.012)
            rib_holes(W, u, (0.18, 0.48, 0.58), 'Отверстие облегчения', gs)
    for xc in (0.15, 0.22, 0.40, 0.50, 0.60):
        for face in (1, -1):
            u0 = 0.78 if not (face < 0 and WELL[2] < xc < WELL[3]) else WELL[1]
            wing_stringer(W, xc, face, u0, 4.6, gs)
    tube('Носовой пояс', [W.pt(u, 0.004, 1, 0.0) for u in np.linspace(0.76, 4.84, 16)], 0.009, FR, seg=8, parent=gs)
    for xc in (0.30, 0.68):
        p = np.array(W.pt(0.76, xc, -1, 0.02)); cyl('Узел стыковки с фюзеляжем', tuple(p), tuple(p + np.array([0, -side * 0.08, 0])), 0.032, STL, seg=10, parent=gs)
    gm = group('Элерон и закрылок', (-0.35, side * 0.35, 0), g)
    split_surface(W, 'Элерон', AIL[0] + 0.01, AIL[1], XH, TAB, SKIN[2], gm)
    W.solid('Закрылок', FLAP[0] + 0.01, FLAP[1], XH, 0.995, SKIN[2], parent=gm)
    for u in np.arange(FLAP[0] + 0.25, FLAP[1], 0.45):
        W.rib('Нервюра закрылка', float(u), XH + 0.01, 0.95, FR, parent=gm, nx=6, thick=0.008)
    gb = group('Узлы навески и ниша шасси', (0, 0, -0.25), g)
    for u in (AIL[0] + 0.2, (AIL[0] + AIL[1]) / 2, AIL[1] - 0.2, FLAP[0] + 0.3, (FLAP[0] + FLAP[1]) / 2, FLAP[1] - 0.2):
        p = np.array(W.pt(u, 0.70, -1)); cyl('Кронштейн навески', tuple(p), tuple(p + np.array([-0.07, 0, -0.05])), 0.015, STL, seg=8, parent=gb)
    for u in (1.2, 2.2):
        p = np.array(W.pt(u, 0.66, -1, 0.03)); q = np.array(W.pt(u, 0.80, -1, 0.0))
        cyl('Цилиндр выпуска закрылка', tuple(p), tuple(q), 0.018, STL, seg=8, parent=gb)
    tube('Тяга элерона', [W.pt(u, 0.66, -1, 0.04) for u in np.linspace(0.8, 3.6, 8)], 0.01, STL, seg=6, parent=gb)
    wing_box(W, 'Ниша основной опоры', WELL[0], WELL[1], WELL[2], WELL[3], 0.012, CAB, gb, nx=6, nu=3)
    revolve('Аэронавигационный огонь', [(5.84, 0.0), (5.86, 0.028), (5.96, 0.028), (5.99, 0.0)], (side * 5.04, W.st(5.04)[2]), NAVR if side > 0 else NAVG, seg=12, parent=g)
HS.append(('Крыло', WS[1].pt(3.4, 0.45, 1), 'Стреловидное крыло: 35° по линии четвертей хорд, поперечное V −2°. Силовая схема: главный лонжерон, задний лонжерон, передняя стенка, нервюры по потоку и стрингеры. На каждой консоли два аэродинамических гребня.'))
HS.append(('Элерон и закрылок', WS[-1].pt(3.6, 0.86, 1), 'На задней кромке: закрылок у фюзеляжа, элерон снаружи. На элероне — триммер.'))

# ---------------------------------------------------------------- оперение
g_emp = group('07 • Оперение', (-2.6, 0, 0.55))
FIN = [(1.50, 5.49, 2.97, 0, 0.085), (2.00, 6.11, 2.79, 0, 0.085), (2.50, 7.02, 2.32, 0, 0.08), (3.00, 7.89, 1.89, 0, 0.08),
       (3.30, 8.42, 1.57, 0, 0.075), (3.45, 8.68, 1.22, 0, 0.075), (3.57, 8.93, 0.75, 0, 0.07), (3.64, 9.15, 0.30, 0, 0.07)]
F = Surf(FIN, vertical=True)
FTOP = 3.64; RUD = (1.58, 3.36); XR = 0.69
gk = group('Киль', (0, 0, 0.35), g_emp)
F.spar('Передний лонжерон киля', 0.12, 1.55, 3.55, FR, flange=0.03, parent=gk)
F.spar('Главный лонжерон киля', 0.38, 1.55, 3.50, STL, parent=gk)
F.spar('Задний лонжерон киля', 0.68, 1.55, 3.40, FR, parent=gk)
tube('Носовой пояс киля', [F.pt(u, 0.004, 1, 0.0) for u in np.linspace(1.55, 3.60, 14)], 0.009, FR, seg=8, parent=gk)
for u in np.arange(1.85, 3.5, 0.16):
    F.rib('Нервюра киля', float(u), 0.03, 0.68, FR, parent=gk)
    rib_holes(F, float(u), (0.25, 0.52), 'Отверстие облегчения', gk)
for xc in (0.25, 0.52):
    for face in (1, -1):
        wing_stringer(F, xc, face, 1.6, 3.45, gk, name='Стрингер киля')
gr = group('Руль направления', (-0.35, 0, 0), g_emp)
split_surface(F, 'Руль направления', RUD[0], RUD[1], XR, (1.75, 2.15), SKIN[2], gr)
for u in (1.9, 2.6, 3.2):
    p = np.array(F.pt(u, XR - 0.01, 1)); cyl('Узел навески руля', (p[0], 0.0, p[2]), (p[0] - 0.08, 0.0, p[2]), 0.014, STL, seg=8, parent=gr)
ZS = 2.76
gst = group('Стабилизатор и рули высоты', (0, 0, 0.6), g_emp)
STAB = [(0.04, 7.97, 1.48, ZS, 0.085), (0.80, 8.81, 0.99, ZS, 0.08), (1.40, 9.43, 0.66, ZS, 0.075), (1.52, 9.60, 0.42, ZS, 0.07), (1.58, 9.76, 0.20, ZS, 0.065)]
XE = 0.64
TS = {}
for side in (1, -1):
    S = Surf(STAB, side=side); TS[side] = S
    S.spar('Передний лонжерон стабилизатора', 0.18, 0.04, 1.50, FR, parent=gst)
    S.spar('Главный лонжерон стабилизатора', 0.42, 0.04, 1.48, STL, parent=gst)
    tube('Носовой пояс стабилизатора', [S.pt(u, 0.004, 1, 0.0) for u in np.linspace(0.04, 1.55, 10)], 0.008, FR, seg=8, parent=gst)
    for u in np.arange(0.18, 1.5, 0.18):
        S.rib('Нервюра стабилизатора', float(u), 0.03, XE - 0.02, FR, parent=gst)
    split_surface(S, 'Руль высоты', 0.08, 1.505, XE, (0.25, 0.70), SKIN[2], gst)
    for u in (0.3, 0.9, 1.35):
        p = np.array(S.pt(u, XE - 0.01, 1)); cyl('Узел навески руля высоты', (p[0], p[1], ZS), (p[0] - 0.07, p[1], ZS), 0.012, STL, seg=8, parent=gst)
revolve('Обтекатель узла стабилизатора', [(7.93, 0.0), (8.00, 0.05), (8.25, 0.085), (9.0, 0.085), (9.6, 0.06), (10.05, 0.0)], (0, ZS), SKIN[0], seg=24, parent=g_emp)
revolve('Хвостовой огонь', [(9.98, 0.02), (10.03, 0.018), (10.08, 0.0)], (0, ZS), WHT, seg=10, parent=g_emp)
HS.append(('Оперение', F.pt(2.9, 0.45, 1), 'Крестообразное оперение: стабилизатор стоит на киле примерно на середине его высоты, узел закрыт обтекателем. Руль направления и рули высоты с триммерами.'))

# ---------------------------------------------------------------- шасси
g_gear = group('10 • Шасси', (0, 0, -1.1))
gn = group('Передняя опора', (1.1, 0, 0), g_gear)
SN, RN = 1.12, 0.24
cyl('Узел поворота стойки', (-1.33, 0.12, 0.76), (-1.33, -0.12, 0.76), 0.035, STL, seg=12, parent=gn)
cyl('Цилиндр амортизатора передней опоры', (-1.33, 0, 0.78), (-1.22, 0, 0.47), 0.05, GEAR, seg=16, parent=gn)
cyl('Шток амортизатора', (-1.23, 0, 0.50), (-1.18, 0, 0.36), 0.034, CHROME, seg=14, parent=gn)
box('Траверса вилки', (-1.17, 0, 0.36), (0.08, 0.27, 0.05), GEAR, parent=gn)
for sg in (1, -1):
    cyl('Вилка', (-1.17, sg * 0.12, 0.36), (-SN, sg * 0.12, RN), 0.02, GEAR, seg=10, parent=gn)
cyl('Ось колеса', (-SN, 0.135, RN), (-SN, -0.135, RN), 0.022, STL, seg=10, parent=gn)
wheel('Колесо передней опоры 480×200', (-SN, 0, RN), RN, 0.19, TYRE, HUB, parent=gn)
cyl('Шлиц-шарнир', (-1.29, 0.04, 0.66), (-1.36, 0.04, 0.55), 0.012, STL, seg=6, parent=gn); cyl('Шлиц-шарнир', (-1.36, 0.04, 0.55), (-1.22, 0.04, 0.42), 0.012, STL, seg=6, parent=gn)
cyl('Складывающийся подкос', (-1.30, 0, 0.66), (-1.55, 0, 0.70), 0.022, GEAR, seg=10, parent=gn)
cyl('Складывающийся подкос', (-1.55, 0, 0.70), (-1.78, 0, 0.74), 0.022, GEAR, seg=10, parent=gn)
cyl('Цилиндр уборки передней опоры', (-1.31, 0.06, 0.72), (-0.70, 0.06, 0.86), 0.022, STL, seg=10, parent=gn)
cyl('Шток цилиндра уборки', (-0.95, 0.06, 0.80), (-0.70, 0.06, 0.86), 0.012, CHROME, seg=8, parent=gn)
boxes('Ниша передней опоры', [((-0.90, 0.15, 0.86), (0.96, 0.01, 0.26)), ((-0.90, -0.15, 0.86), (0.96, 0.01, 0.26)), ((-0.90, 0, 0.99), (0.96, 0.30, 0.01))], CAB, parent=g_fus)
for sg in (1, -1):
    gd = group('Створка передней опоры', (0, sg * 0.15, 0), gn)
    y0 = sg * 0.155; zt = 0.66
    plate('Створка передней опоры', [(-0.80, y0, zt), (-1.36, y0, zt - 0.01), (-1.34, sg * 0.23, zt - 0.20), (-0.86, sg * 0.23, zt - 0.17)], 0.01, SKIN[1], normal=(0, 1, -0.37 * sg), parent=gd)
    for s in (0.90, 1.22): cyl('Петля створки', (-s, y0, zt + 0.01), (-s - 0.05, y0, zt + 0.01), 0.012, STL, seg=8, parent=gd)
    cyl('Тяга створки', (-1.1, sg * 0.20, zt - 0.10), (-1.28, sg * 0.05, 0.62), 0.008, STL, seg=6, parent=gd)
for side in (1, -1):
    gm = group('Основная опора ' + ('левая' if side > 0 else 'правая'), (0, side * 0.55, 0), g_gear)
    W = WS[side]; yl = side * 1.80
    top = np.array(W.pt(1.80, 0.38, -1, 0.02))
    cyl('Узел навески стойки', (-3.90, yl, top[2] + 0.02), (-4.12, yl, top[2] + 0.02), 0.04, STL, seg=12, parent=gm)
    cyl('Цилиндр стойки', (-4.01, yl, top[2] + 0.02), (-4.03, yl, 0.62), 0.058, GEAR, seg=18, parent=gm)
    cyl('Рычаг подвески колеса', (-4.03, yl, 0.60), (-4.25, yl, 0.33), 0.04, GEAR, seg=12, parent=gm)
    cyl('Ось рычага', (-4.03, yl - side * 0.05, 0.60), (-4.03, yl + side * 0.05, 0.60), 0.03, STL, seg=10, parent=gm)
    cyl('Амортизатор', (-4.06, yl - side * 0.07, 0.98), (-4.14, yl - side * 0.07, 0.64), 0.04, GEAR, seg=14, parent=gm)
    cyl('Шток амортизатора', (-4.14, yl - side * 0.07, 0.66), (-4.19, yl - side * 0.07, 0.44), 0.026, CHROME, seg=12, parent=gm)
    cyl('Серьга амортизатора', (-4.19, yl - side * 0.07, 0.44), (-4.19, yl, 0.42), 0.018, STL, seg=8, parent=gm)
    cyl('Полуось', (-4.25, yl, 0.33), (-4.25, side * 1.99, 0.33), 0.03, STL, seg=12, parent=gm)
    wheel('Колесо основной опоры 660×160', (-4.25, side * 1.925, 0.33), 0.33, 0.16, TYRE, HUB, parent=gm)
    cyl('Тормозной барабан', (-4.25, side * 1.85, 0.33), (-4.25, side * 1.875, 0.33), 0.18, STL, seg=24, parent=gm)
    brace = np.array(W.pt(1.25, 0.40, -1, 0.02))
    cyl('Боковой подкос', (-4.02, yl - side * 0.04, 0.92), (-4.0, side * 1.50, 1.02), 0.024, GEAR, seg=10, parent=gm)
    cyl('Боковой подкос', (-4.0, side * 1.50, 1.02), tuple(brace), 0.024, GEAR, seg=10, parent=gm)
    cyl('Замок выпущенного положения', (-4.0, side * 1.50, 1.02), (-3.96, side * 1.50, 1.02), 0.035, STL, seg=10, parent=gm)
    cyl('Цилиндр уборки', (-3.93, yl - side * 0.05, 1.10), (-3.93, side * 1.05, top[2] - 0.02), 0.024, STL, seg=10, parent=gm)
    cyl('Шток цилиндра уборки', (-3.93, yl - side * 0.05, 1.10), (-3.93, side * 1.50, top[2] - 0.0), 0.013, CHROME, seg=8, parent=gm)
    gd = group('Щиток стойки', (0, side * 0.12, 0), gm)
    yd = yl + side * 0.075
    plate('Щиток стойки', [(-3.86, yd, top[2] - 0.03), (-4.36, yd, top[2] - 0.05), (-4.42, yd, 0.82), (-4.30, yd, 0.70), (-3.92, yd, 0.70)], 0.012, SKIN[1], normal=(0, 1, 0), parent=gd)
    for z in (0.85, 1.05): cyl('Кронштейн щитка', (-4.04, yl + side * 0.05, z), (-4.04, yd, z), 0.01, STL, seg=6, parent=gd)
    gdi = group('Створка ниши колеса', (0, side * 0.1, -0.1), gm)
    yi = side * 0.78
    plate('Створка ниши колеса', [(-3.80, yi, 1.08), (-4.50, yi, 1.06), (-4.48, side * 0.90, 0.80), (-3.86, side * 0.90, 0.82)], 0.01, SKIN[0], normal=(0, 1, -0.42 * side), parent=gdi)
    for s in (3.95, 4.35): cyl('Петля створки', (-s, yi, 1.12), (-s - 0.05, yi, 1.12), 0.012, STL, seg=8, parent=gdi)
HS.append(('Шасси', (-4.25, 1.97, 0.62), 'Трёхопорное шасси с носовым колесом 480×200. Основные колёса 660×160 на рычажной подвеске с отдельным амортизатором, стойки убираются в крыло к фюзеляжу. Передняя опора убирается вперёд.'))

# ---------------------------------------------------------------- пушечная установка на опускаемом лафете
g_gun = group('11 • Пушечная установка (опускаемый лафет)', (0, 0, -1.35))
zb_ = lambda s: B.sec(s)[2] - B.sec(s)[1] / 2
# днище лафета — часть обшивки фюзеляжа
B.patch('Днище лафета (обшивка)', TRAY[0] + 0.006, TRAY[1] - 0.006, TRAY_TH[0] + 0.01, TRAY_TH[1] - 0.01, SKIN[1], ns=26, nt=24, parent=g_gun)
for s in np.linspace(TRAY[0] + 0.05, TRAY[1] - 0.05, 5):
    B.ring('Поперечная балка лафета', float(s), 0.07, 0.025, STL, th0=TRAY_TH[0] + 0.02, th1=TRAY_TH[1] - 0.02, seg=14, parent=g_gun)
for sg in (1, -1):
    boxes('Продольная балка лафета', [((-(TRAY[0] + TRAY[1]) / 2, sg * 0.30, 0.74), (TRAY[1] - TRAY[0] - 0.04, 0.04, 0.10))], STL, parent=g_gun)
    for s in (TRAY[0] + 0.08, TRAY[1] - 0.08):
        box('Узел троса лебёдки', (-s, sg * 0.29, 0.83), (0.05, 0.05, 0.06), STL, parent=g_gun)
# Н-37Д (правый борт)
gN = group('Пушка Н-37Д', (0, 0, 0), g_gun)
yN = -0.30; zN = 0.86
box('Ствольная коробка Н-37Д', (-2.00, yN, zN), (0.90, 0.17, 0.19), GUN, parent=gN)
box('Приёмник ленты Н-37Д', (-1.92, yN, zN + 0.13), (0.24, 0.22, 0.07), GUN, parent=gN)
cyl('Возвратная пружина', (-1.55, yN, zN + 0.08), (-1.20, yN, zN + 0.08), 0.03, STL, seg=12, parent=gN)
cyl('Кожух ствола Н-37Д', (-1.55, yN, zN), (-1.10, yN - 0.03, zN + 0.02), 0.05, GUN, seg=16, parent=gN)
cyl('Ствол Н-37Д', (-1.10, yN - 0.03, zN + 0.02), (-0.02, -0.39, 0.95), 0.036, GUN, seg=16, parent=gN)
revolve('Дульный тормоз Н-37Д', [(-0.07, 0.045), (-0.05, 0.058), (0.05, 0.058), (0.07, 0.045)], (-0.39, 0.95), GUN, seg=16, parent=gN, cap0=True)
box('Патронный ящик Н-37Д (40 снарядов)', (-2.45, -0.20, 0.90), (0.42, 0.30, 0.22), AMMO, parent=gN)
for k in range(6):
    cyl('Снаряд 37 мм', (-2.33 + k * 0.05, -0.33, 1.03), (-2.33 + k * 0.05, -0.07, 1.03), 0.019, BRASS, seg=10, parent=gN)
tube('Звеньепровод Н-37Д', bez((-2.25, -0.25, 1.01), (-2.05, -0.30, 1.08), (-1.95, yN, zN + 0.16), 10), 0.035, AMMO, seg=10, parent=gN)
tube('Отвод гильз Н-37Д', [(-2.10, yN, zN - 0.09), (-2.16, yN, zN - 0.18), (-2.18, yN, 0.62)], 0.03, AMMO, seg=10, parent=gN)
boxes('Опоры Н-37Д', [((-1.70, yN, zN - 0.12), (0.06, 0.20, 0.05)), ((-2.35, yN, zN - 0.12), (0.06, 0.20, 0.05))], STL, parent=gN)
# две НР-23 (левый борт)
for k, (yg, zg, ytip, ztip) in enumerate(((0.21, 0.90, 0.32, 0.99), (0.35, 0.79, 0.40, 0.94))):
    gS = group(f'Пушка НР-23 №{k + 1}', (0, 0, 0), g_gun)
    box('Ствольная коробка НР-23', (-1.85, yg, zg), (0.72, 0.11, 0.13), GUN, parent=gS)
    cyl('Ствол НР-23', (-1.49, yg, zg + 0.02), (-0.30, ytip, ztip), 0.022, GUN, seg=12, parent=gS)
    revolve('Пламегаситель НР-23', [(0.12, 0.026), (0.15, 0.032), (0.30, 0.032)], (ytip, ztip + 0.0), GUN, seg=12, parent=gS, cap0=True)
    cyl('Буфер НР-23', (-1.49, yg, zg + 0.055), (-1.70, yg, zg + 0.055), 0.02, STL, seg=10, parent=gS)
    boxes('Опоры НР-23', [((-1.60, yg, zg - 0.08), (0.05, 0.14, 0.03)), ((-2.10, yg, zg - 0.08), (0.05, 0.14, 0.03))], STL, parent=gS)
    box('Патронный ящик НР-23 (80 снарядов)', (-2.42, 0.10 + k * 0.20, 0.92), (0.50, 0.18, 0.24), AMMO, parent=gS)
    tube('Звеньепровод НР-23', bez((-2.20, 0.10 + k * 0.20, 1.03), (-2.05, yg, 1.05), (-1.88, yg, zg + 0.07), 10), 0.025, AMMO, seg=8, parent=gS)
    tube('Отвод гильз НР-23', [(-1.95, yg, zg - 0.06), (-1.98, yg, zg - 0.12), (-2.0, yg, 0.64)], 0.02, AMMO, seg=8, parent=gS)
HS.append(('Пушечная установка', (-1.0, -0.39, 0.95), 'Одна Н-37Д калибра 37 мм (40 снарядов) и две НР-23 калибра 23 мм (по 80 снарядов) стоят на общем лафете вместе с патронными ящиками. Для зарядки лафет опускают на тросах лебёдок.'))

# ---------------------------------------------------------------- подвесные топливные баки
g_ptb = group('14 • Подвесные топливные баки 300 л', (0, 0, -0.9)); PTB_C = {}
for side in (1, -1):
    W = WS[side]; yt = side * 2.45
    lo = np.array(W.pt(2.45, 0.30, -1)); zt = lo[2] - 0.10 - 0.245
    PTB_C[side] = (-4.30, yt + side * 0.25, zt + 0.02)
    gt = group('ПТБ ' + ('левый' if side > 0 else 'правый'), (0, side * 0.3, -0.2), g_ptb)
    revolve('Подвесной бак 300 л', [(3.10, 0.0), (3.18, 0.09), (3.40, 0.18), (3.80, 0.235), (4.20, 0.245), (4.70, 0.23), (5.20, 0.16), (5.55, 0.05), (5.62, 0.0)],
            (yt, zt), SKIN[0], seg=36, parent=gt)
    for s in (3.70, 4.70):
        r = 0.24 if s < 4.5 else 0.232
        revolve('Шов бака', [(s - 0.006, r + 0.002), (s + 0.006, r + 0.002)], (yt, zt), DOOR, seg=36, parent=gt)
    cyl('Заливная горловина бака', (-4.25, yt, zt + 0.24), (-4.25, yt, zt + 0.27), 0.03, STL, seg=10, parent=gt)
    p0 = W.pt(2.45, 0.24, -1); p1 = W.pt(2.45, 0.46, -1)
    plate('Пилон бака', [(p0[0], yt, p0[2] + 0.02), (p1[0], yt, p1[2] + 0.02), (p1[0] + 0.05, yt, zt + 0.23), (p0[0] - 0.05, yt, zt + 0.23)], 0.03, SKIN[1], normal=(0, 1, 0), parent=gt)
    for s in (3.85, 4.60):
        for sg in (1, -1):
            cyl('Упор бака', (-s, yt + sg * 0.03, zt + 0.29), (-s, yt + sg * 0.15, zt + 0.19), 0.01, STL, seg=6, parent=gt)
HS.append(('Подвесные баки', (-4.3, 2.45, 0.85), 'Под крылом подвешиваются два сбрасываемых бака по 300 л. Они увеличивают дальность и перегоночный радиус.'))

# ---------------------------------------------------------------- обшивка
g_skin = group('12 • Обшивка', (0, 0, 0)); g_cut = group('13 • Обшивка разреза', (0, 0, 0))
BANDS = [(0.0, 0.42), (0.42, 0.80), (0.80, 1.18), (1.18, 1.62), (1.62, 2.06), (2.06, 2.50), (2.50, 3.06), (3.06, 3.67), (3.67, 4.18), (4.18, 4.75),
         (4.75, 5.30), (5.30, SPLIT), (SPLIT, 6.30), (6.30, 6.70), (6.70, 7.08), (7.08, 7.45), (7.45, 7.88), (7.88, SEND)]
BRK = (7.10, 7.68)                            # тормозные щитки
BRK_TH = (math.radians(-33), math.radians(4))
HOLES = [(COCK[0], COCK[1], *CAB_TH), (TRAY[0], TRAY[1], *TRAY_TH), (NOSEBAY[0], NOSEBAY[1], *NB_TH),
         (BRK[0], BRK[1], BRK_TH[0] + 2 * PI, 2 * PI + 0.01), (BRK[0], BRK[1], -0.01, BRK_TH[1]), (BRK[0], BRK[1], PI - BRK_TH[1], PI - BRK_TH[0])]
def cut_rule(s0, s1, a0, a1): return (a1 <= PI / 2 + 1e-6 or a0 >= 1.5 * PI - 1e-6) and s0 >= 0.42 - 1e-6 and s1 <= 7.88 + 1e-6
HATCH = []
for sg in (1, -1):
    for nm, s0, s1, t0, t1 in (('Люк доступа к агрегатам двигателя', 4.22, 4.72, 30, 54), ('Лючок обслуживания пушек', 1.70, 2.02, -24, -4),
                               ('Лючок проводки', 3.15, 3.55, -28, -6), ('Лючок', 5.55, 5.80, -40, -25)):
        a, b = math.radians(t0), math.radians(t1)
        if sg < 0: a, b = PI - b, PI - a
        if a < 0: HATCH.append((nm, s0, s1, a + 2 * PI, b + 2 * PI))
        else: HATCH.append((nm, s0, s1, a, b))
HATCH += [('Люк заправки', 4.90, 5.25, math.radians(84), math.radians(96)), ('Лючок доступа в хвостовую часть', 6.40, 6.80, math.radians(125), math.radians(145)),
          ('Лючок доступа в хвостовую часть', 6.40, 6.80, math.radians(35), math.radians(55))]
FP = []; k = 0
for (s0, s1) in BANDS:
    for nm, t0, t1 in QUAD:
        R = [(s0, s1, t0, t1)]
        for H in HOLES: R = rect_sub(R, H)
        for (a_s0, a_s1, a0, a1) in R:
            k += 1
            v = outward(B, (a_s0 + a_s1) / 2, (a0 + a1) / 2)
            if s0 >= SPLIT - 1e-6: v = v + np.array([-2.4, 0, 0.15])
            name = f'Панель фюзеляжа {k}: {nm} сторона, s {a_s0:.2f}–{a_s1:.2f} м'
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and cut_rule(a_s0, a_s1, a0, a1): continue
                o = B.patch(name, a_s0, a_s1, a0, a1, SKIN[k % 3], parent=root, explode=v, gap=0.005,
                            nt=max(5, int((a1 - a0) * 28) + 2), ns=max(4, int((a_s1 - a_s0) / 0.05) + 2))
                FP.append((o, a_s0, a_s1, a0, a1, nm, cut))
                rr = B.sec(a_s0)[0] / 2
                rp = [(a_s0 + 0.018, th) for th in np.linspace(a0 + 0.03, a1 - 0.03, max(3, int((a1 - a0) * rr / 0.075)))]
                rp += [(sx, a0 + 0.025) for sx in np.linspace(a_s0 + 0.09, a_s1 - 0.05, max(2, int((a_s1 - a_s0) / 0.09)))]
                bolts_on(B, rp, 'Заклёпки', o, r=0.0055, lift=0.0, h=0.0025, seg=4, material=DOOR)
                for hn, h0, h1, ha, hb in HATCH:
                    x0, x1 = max(a_s0 + 0.01, h0), min(a_s1 - 0.01, h1); y0, y1 = max(a0 + 0.01, ha), min(a1 - 0.01, hb)
                    if x1 - x0 > 0.04 and y1 - y0 > 0.03:
                        B.patch(hn, x0, x1, y0, y1, DOOR, inset=-0.0035, ns=4, nt=max(4, int((y1 - y0) * 18) + 2), parent=o)
# тормозные щитки
for side in (1, -1):
    a0, a1 = (BRK_TH[0], BRK_TH[1]) if side > 0 else (PI - BRK_TH[1], PI - BRK_TH[0])
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and side > 0: continue
        o = B.patch('Тормозной щиток ' + ('левый' if side > 0 else 'правый'), BRK[0] + 0.005, BRK[1] - 0.005, a0 + 0.008, a1 - 0.008, DOOR, inset=-0.004, ns=12, nt=12,
                    parent=root, explode=(-2.4, side * 0.7, 0.15))
        B.patch('Окантовка тормозного щитка', BRK[0] + 0.03, BRK[1] - 0.03, a0 + 0.06, a1 - 0.06, SKIN[2], inset=-0.0065, ns=8, nt=8, parent=o)
    gbk = group('Привод тормозного щитка ' + ('левого' if side > 0 else 'правого'), (0, side * 0.2, 0), g_tail)
    tm = (a0 + a1) / 2; p = np.array(B.pt(7.55, tm, 0.03)); q = np.array(B.pt(7.12, tm, 0.18))
    cyl('Цилиндр тормозного щитка', tuple(q), tuple(q + (p - q) * 0.62), 0.028, STL, seg=12, parent=gbk)
    cyl('Шток цилиндра', tuple(q + (p - q) * 0.6), tuple(p), 0.014, CHROME, seg=8, parent=gbk)
    cyls('Петли тормозного щитка', [(B.pt(BRK[0] + 0.01, t, 0.01), B.pt(BRK[0] + 0.06, t, 0.01), 0.012) for t in np.linspace(a0 + 0.08, a1 - 0.08, 3)], STL, seg=8, parent=gbk)
HS.append(('Тормозные щитки', B.pt(7.4, -0.25), 'По бокам хвостовой части — два тормозных щитка. Они отклоняются наружу гидроцилиндрами и гасят скорость в полёте и на посадке.'))
# бортовой номер «27»: красные цифры с белой окантовкой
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
            n1 = np.array([-d1[1], d1[0]]); m = n1 + np.array([-d2[1], d2[0]]); m /= np.linalg.norm(m); nrm = m / max(np.dot(m, n1), 0.5)
        L.append(P[i] + nrm * w / 2); R.append(P[i] - nrm * w / 2)
    return [(R[i], R[(i + 1) % n], L[(i + 1) % n], L[i]) for i in range(n if closed else n - 1)]
def glyph(ch, x0, H):
    W_ = 0.6 * H
    if ch == '2':
        arc = [(x0 + W_ / 2 + W_ / 2 * math.cos(a), 0.72 * H + 0.28 * H * math.sin(a)) for a in np.linspace(math.radians(165), math.radians(-25), 12)]
        return [(arc + [(x0, 0.0)], False), ([(x0, 0.0), (x0 + W_, 0.0)], False)]
    if ch == '7':
        return [([(x0, H), (x0 + W_, H)], False), ([(x0 + W_, H), (x0 + 0.25 * W_, 0.0)], False)]
def number(txt, side, s0, zc, H, sw, parent):
    x = 0.0; gl = []
    for ch in txt: gl.append(glyph(ch, x, H)); x += 0.6 * H + 0.28 * H
    tw = x - 0.28 * H
    for w, mt, lift in ((sw + 0.04, WHT, 0.005), (sw, RED, 0.009)):
        V = []; Fc = []
        for g_ in gl:
            for P, cl in g_:
                Q = [(px, py - H / 2) for px, py in P]; Q2 = []
                for (ax_, ay_), (bx_, by_) in zip(Q[:-1], Q[1:]):
                    m_ = max(1, int(math.hypot(bx_ - ax_, by_ - ay_) / 0.025))
                    Q2 += [(ax_ + (bx_ - ax_) * t, ay_ + (by_ - ay_) * t) for t in np.linspace(0, 1, m_ + 1)[:-1]]
                Q2.append(Q[-1])
                for q in stroke(Q2, w, cl):
                    base = len(V)
                    for qx, qy in q:
                        sx = s0 + qx if side > 0 else s0 + tw - qx
                        V.append(B.pt(sx, th_at(B, sx, zc + qy, side), -lift))
                    Fc.append((base, base + 1, base + 2, base + 3))
        mesh('Бортовой номер' if mt is RED else 'Окантовка бортового номера', V, Fc, mt, parent=parent, smooth=False)
for o, s0, s1, a0, a1, nm, cut in FP:
    if abs(s0 - 0.42) < 0.01 and nm.startswith('верх') and a0 < 0.1 + (PI / 2 if nm.endswith('правая') else 0):
        number('27', 1 if nm.endswith('левая') else -1, 0.47, 1.56, 0.30, 0.05, o)
# крыло
WP = [(0.60, 1.25), (1.25, 2.20), (2.20, 3.05), (3.05, 4.00), (4.00, 4.96)]
for side in (1, -1):
    W = WS[side]; nmS = 'левая' if side > 0 else 'правая'
    for i, (u0, u1) in enumerate(WP):
        for face in (1, -1):
            fn = 'верхняя' if face > 0 else 'нижняя'
            ex = W.normal((u0 + u1) / 2, 0.4, face) * 0.5 + np.array([0, side * 0.9, 0])
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and side > 0 and face > 0: continue
                title = f'Обшивка крыла: {nmS} консоль, {fn} панель {i + 1}'
                if i == 0 and face < 0:
                    p = W.patch(title, u0, u1, 0.0, WELL[2], face, SKIN[(i + 1) % 3], nx=12, parent=root, explode=ex, gap=0.004)
                    W.patch(title, u0, u1, WELL[3], XH, face, SKIN[(i + 1) % 3], nx=6, parent=p, gap=0.004)
                    W.patch(title, u0, WELL[0], WELL[2], WELL[3], face, SKIN[(i + 1) % 3], nx=8, nu=2, parent=p)
                    W.patch(title, WELL[1], u1, WELL[2], WELL[3], face, SKIN[(i + 1) % 3], nx=8, nu=2, parent=p)
                else:
                    p = W.patch(title, u0, u1, 0.0, XH, face, SKIN[(i + (face > 0)) % 3], nx=30, parent=root, explode=ex, gap=0.004)
                rpts = [(u, xc, face) for xc in (0.30, 0.68) for u in np.linspace(u0 + 0.05, u1 - 0.05, max(2, int((u1 - u0) / 0.09)))]
                rpts += [(u0 + 0.025, xc, face) for xc in np.linspace(0.06, 0.66, 8)]
                items = []
                for (uu, xc, ff) in rpts:
                    pp = np.array(W.pt(uu, xc, ff)); nn = W.normal(uu, xc, ff)
                    items.append((tuple(pp - nn * 0.002), tuple(pp + nn * 0.0025), 0.0055))
                cyls('Заклёпки', items, DOOR, seg=4, parent=p, smooth=True)
                if i == 0:
                    W.patch(title + ' (у корня)', u0, FLAP[0] + 0.004, XH, 0.995, face, SKIN[0], nx=8, nu=2, parent=p)
                if i == 4:
                    W.patch(title + ' (у законцовки)', AIL[1] - 0.004, u1, XH, 0.99, face, SKIN[0], nx=8, nu=2, parent=p)
                    red_star('Звезда', np.array(W.pt(4.42, 0.40, face)), W.normal(4.42, 0.40, face), (1, 0, 0), 0.33, p)
                if face < 0 and i in (2, 3):
                    W.patch('Лючок крыла', (u0 + u1) / 2 - 0.15, (u0 + u1) / 2 + 0.15, 0.40, 0.56, face, DOOR, nx=6, nu=3, inset=-0.003, parent=p)
            if i == 4:
                for root, cut in ((g_skin, False), (g_cut, True)):
                    if cut and side > 0 and face > 0: continue
                    if face > 0: W.solid(f'Законцовка крыла: {nmS} консоль', 4.955, 5.04, 0.0, 0.99, SKIN[0], parent=root, nx=16)
    # аэродинамические гребни: по верхней поверхности с заходом на носок
    for u in FENCES:
        for root, cut in ((g_skin, False), (g_cut, True)):
            if cut and side > 0: continue
            xs = cos_space(0.0, 0.97, 22)
            bot = [W.pt(u, 0.06, -1), W.pt(u, 0.02, -1)] + [W.pt(u, x, 1) for x in xs]
            top = [tuple(np.array(W.pt(u, x, 1)) + np.array([0, 0, 0.125 - 0.075 * x])) for x in xs[::-1]] + [tuple(np.array(W.pt(u, 0.0, 1)) + np.array([0.035, 0, 0.05]))]
            plate('Аэродинамический гребень', [tuple(p) for p in bot] + top, 0.007, SKIN[0], normal=(0, 1, 0), parent=root, explode=(0, side * 0.8, 0.55))
    if side < 0:
        p = np.array(W.pt(4.0, 0.0, 1))
        for root in (g_skin, g_cut):
            go = group('Приёмник воздушного давления', (0.4, 0, 0), root)
            cyl('Штанга ПВД', tuple(p + np.array([-0.1, 0, -0.02])), tuple(p + np.array([0.95, 0, -0.02])), 0.017, STL, seg=10, parent=go)
            cyl('Наконечник ПВД', tuple(p + np.array([0.95, 0, -0.02])), tuple(p + np.array([1.05, 0, -0.02])), 0.011, STL, seg=10, parent=go)
for side in (1, -1):
    skin_surface(TS[side], f'Обшивка стабилизатора: {"левая" if side > 0 else "правая"} половина', [(0.04, 0.80), (0.80, 1.52)], XE, SKIN, g_skin, g_cut,
                 cut_faces=((1,) if side > 0 else ()), nx=18)
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and side > 0: continue
        TS[side].solid('Законцовка стабилизатора', 1.515, 1.58, 0.0, 0.99, SKIN[0], parent=root, nx=12)
for p, face, cut in skin_surface(F, 'Обшивка киля', [(1.50, 2.50), (2.50, 3.40)], XR, SKIN, g_skin, g_cut, cut_faces=(1,), nx=24):
    if p.name.startswith('Обшивка киля, ') and ('панель 1' in p.name):
        red_star('Звезда', np.array(F.pt(2.30, 0.42, face)), np.array((0, face, 0)), (0, 0, 1), 0.30, p)
for root, cut in ((g_skin, False), (g_cut, True)):
    F.solid('Верхушка киля', 3.395, FTOP, 0.0, 0.99, SKIN[0], parent=root, nx=16)
    F.patch('Обшивка киля над рулём', RUD[1] - 0.004, 3.40, XR, 0.99, 1, SKIN[0], nx=6, nu=2, parent=root)
    F.patch('Обшивка киля над рулём', RUD[1] - 0.004, 3.40, XR, 0.99, -1, SKIN[0], nx=6, nu=2, parent=root)
# антенный провод
for root in (g_skin, g_cut):
    tube('Антенный провод', [(-3.38, 0, 2.47), (-8.78, 0, 3.47)], 0.004, BLK, seg=5, parent=root)
HS.append(('Обшивка', B.pt(6.9, math.radians(30)), 'Работающая дюралевая обшивка панелями с лючками. В режиме «Разрез» сняты левый борт, верх левой консоли, левая сторона киля и верх левого стабилизатора.'))
HS.append(('Разъём фюзеляжа', B.pt(SPLIT, math.radians(150)), 'Технологический разъём по шпангоуту 13: хвостовую часть отстыковывают вместе с удлинительной трубой, и двигатель открывается для осмотра и замены.'))

# ---------------------------------------------------------------- аннотации для страницы самолёта (внешняя модель)
EXT = [
    ('Воздухозаборник', (0.0, 0.30, zc0 + 0.30), 'Лобовой воздухозаборник. Перегородка делит воздух на два канала, они обходят кабину по бортам и сходятся перед компрессором двигателя.'),
    ('Фонарь кабины', Bc.pt(2.3, PI / 2), 'Неподвижный козырёк с лобовым бронестеклом и сдвижная назад часть. Под фонарём — герметичная кабина с катапультным креслом и прицелом АСП-3Н.'),
    ('Пушки', (-0.05, -0.39, 0.95), 'Н-37Д калибра 37 мм (40 снарядов) и две НР-23 калибра 23 мм (по 80 снарядов). Пушки с патронными ящиками стоят на общем лафете, который для зарядки опускают вниз на тросах.'),
    ('Крыло', WS[1].pt(3.0, 0.40, 1), 'Стреловидность 35° по линии четвертей хорд, поперечное V −2°. На каждой консоли два аэродинамических гребня: они не дают воздуху стекать к законцовке и затягивают срыв на концах крыла.'),
    ('Элерон и закрылок', WS[-1].pt(3.6, 0.86, 1), 'У фюзеляжа — закрылок, снаружи — элерон с триммером. На МиГ-15бис элероны отклоняются через гидроусилитель БУ-1.'),
    ('Подвесные баки', PTB_C[1], 'Два сбрасываемых бака по 300 л под крылом.'),
    ('Шасси', (-4.25, 2.01, 0.55), 'Трёхопорное шасси. Основные колёса 660×160 на рычажной подвеске убираются в крыло к фюзеляжу, переднее колесо 480×200 — вперёд в нишу под воздушным каналом.'),
    ('Двигатель ВК-1', B.pt(5.2, math.radians(25), -0.01), 'Турбореактивный ВК-1 тягой 2700 кгс: центробежный компрессор с двусторонним входом, девять камер сгорания, одноступенчатая турбина. Хвостовую часть фюзеляжа отстыковывают по шпангоуту 13, чтобы открыть двигатель.'),
    ('Тормозные щитки', B.pt(7.4, -0.25, -0.01), 'Два тормозных щитка по бокам хвостовой части. Гидроцилиндры отклоняют их наружу.'),
    ('Оперение', F.pt(2.9, 0.45, 1), 'Крестообразное оперение: стабилизатор вынесен на киль, примерно на середину высоты. Руль направления и рули высоты с триммерами.'),
]

if os.environ.get('CHK'):
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        r = o
        while r.parent is not None: r = r.parent
        if r.name[:2] not in ('01', '02', '03', '08', '09', '11'): continue
        worst = 0; wp = None
        for v in o.data.vertices:
            q = o.matrix_world @ v.co; ss = -q.x
            if ss < 0.15 or ss > 8.0: continue
            w, h, zc = B.sec(ss); val = (abs(q.y) / (w / 2)) ** 2.05 + (abs(q.z - zc) / (h / 2)) ** 2.05
            if val > worst: worst, wp = val, (round(ss, 2), round(q.y, 2), round(q.z, 2))
        if worst > 1.0: print('OUT', round(worst, 2), r.name[:2], o.name, wp)
    sys.exit(0)
finish(OUT, 'mig-15bis', EXT, {'01 • Фюзеляж: носовая и средняя часть', '02 • Хвостовая часть фюзеляжа', '08 • Двигатель ВК-1'}, 'mig-15')
