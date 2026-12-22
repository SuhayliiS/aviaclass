# Як-25: всепогодный двухместный перехватчик ОКБ А. С. Яковлева (первый полёт 1952), два ТРД РД-5А в гондолах под крылом,
# РЛС «Сокол» в носу, две пушки Н-37, велосипедное шасси с подкрыльевыми опорами.
# Конструктивная модель со съёмной обшивкой. Обводы сняты с чертежа трёх видов сайта (контурный PNG 2500×1400, ≈56 px/м):
# длина фюзеляжа ≈15,3 м (с антенной ≈15,7 м), размах 11,0 м. Сечение фюзеляжа по виду спереди: ширина ≈1,53 м, высота ≈1,5 м в носу
# и ≈1,72 м с гаргротом за кабиной. Расстановка шпангоутов, нервюр и агрегатов учебная.
# Запуск: python3 yak25s.py -- <папка вывода>
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from jetlib import reset, mat, spline
from structlib import *

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/yak25s'
os.makedirs(OUT, exist_ok=True)
reset()

SKIN = [mat('Обшивка', (0.76, 0.77, 0.78), 0.8, 0.32), mat('Обшивка, лист 2', (0.70, 0.715, 0.73), 0.8, 0.36),
        mat('Обшивка, лист 3', (0.80, 0.80, 0.79), 0.78, 0.3)]
DOOR = mat('Лючки', (0.66, 0.67, 0.69), 0.75, 0.42)
RADOME = mat('Радиопрозрачный обтекатель', (0.80, 0.80, 0.74), 0.0, 0.55)
FR = mat('Силовой набор (грунт)', (0.46, 0.52, 0.40), 0.15, 0.6)
STL = mat('Сталь', (0.42, 0.43, 0.45), 0.9, 0.35)
DARK = mat('Канал воздухозаборника', (0.10, 0.10, 0.11), 0.2, 0.7)
ENG = mat('Двигатель', (0.36, 0.35, 0.33), 0.85, 0.42)
BLADE = mat('Лопатки компрессора', (0.66, 0.66, 0.68), 0.9, 0.3)
HOT = mat('Жаровые трубы', (0.47, 0.38, 0.30), 0.8, 0.45)
PIPE = mat('Трубопроводы', (0.62, 0.44, 0.26), 0.85, 0.4)
CAB = mat('Кабина', (0.30, 0.36, 0.34), 0.1, 0.65)
BLK = mat('Приборная доска', (0.06, 0.06, 0.07), 0.1, 0.5)
DIAL = mat('Шкала прибора', (0.85, 0.85, 0.80), 0.0, 0.4)
SCOPE = mat('Экран индикатора РЛС', (0.18, 0.42, 0.30), 0.0, 0.25)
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
EQ = mat('Оборудование', (0.25, 0.28, 0.27), 0.3, 0.55)
ANT = mat('Антенна РЛС', (0.72, 0.70, 0.62), 0.85, 0.3)
CABLE = mat('Жгуты проводки', (0.12, 0.12, 0.10), 0.0, 0.7)
RED = mat('Звезда', (0.70, 0.05, 0.04), 0.0, 0.5)
WHT = mat('Белая окантовка', (0.92, 0.92, 0.90), 0.0, 0.5)
YEL = mat('Жёлто-чёрная ручка', (0.85, 0.70, 0.10), 0.0, 0.5)
SEAT = mat('Кресло', (0.22, 0.24, 0.22), 0.3, 0.6)
CUSH = mat('Подушка кресла', (0.30, 0.22, 0.14), 0.0, 0.8)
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

def cyls(name, items, material, seg=8, parent=None, smooth=False):
    V = []; F = []
    for p1, p2, r in items:
        p1 = np.array(p1, float); p2 = np.array(p2, float); d = p2 - p1; d /= np.linalg.norm(d)
        a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0]); u = np.cross(d, a); u /= np.linalg.norm(u); v = np.cross(d, u)
        b = len(V)
        for p in (p1, p2):
            for j in range(seg):
                t = 2 * PI * j / seg; V.append(tuple(p + r * (math.cos(t) * u + math.sin(t) * v)))
        F += [(b + j, b + (j + 1) % seg, b + seg + (j + 1) % seg, b + seg + j) for j in range(seg)]
        F += [tuple(b + j for j in range(seg))[::-1], tuple(b + seg + j for j in range(seg))]
    return mesh(name, V, F, material, parent, smooth=smooth)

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

def shell(name, profile, axf, material, a0, a1, seg=32, parent=None, explode=None, n=None):
    """Часть поверхности вращения вокруг оси, параллельной X (угол a: 0 — +Y, 90° — вверх)."""
    P = spline(profile, n or max(len(profile) * 6, 12)) if len(profile) > 2 else np.array(profile, float)
    As = np.linspace(a0, a1, seg); V = []
    for s, r in P:
        y, z = axf(s) if callable(axf) else axf
        for a in As: V.append((-s, y + r * math.cos(a), z + r * math.sin(a)))
    return mesh(name, V, grid_faces(len(P), seg), material, parent, explode=explode)

def revolve_raw(name, prof, axf, material, seg=40, parent=None, explode=None, closed=False):
    """Тело вращения по готовому контуру [(s, r)] без сглаживания (губа воздухозаборника, кольца)."""
    V = []
    for s, r in prof:
        y, z = axf
        for j in range(seg):
            a = 2 * PI * j / seg; V.append((-s, y + r * math.cos(a), z + r * math.sin(a)))
    k = len(prof); F = grid_faces(k + (1 if closed else 0), seg, closed_m=True) if not closed else None
    if closed:
        F = []
        for i in range(k):
            i2 = (i + 1) % k
            for j in range(seg):
                j2 = (j + 1) % seg; F.append((i * seg + j, i * seg + j2, i2 * seg + j2, i2 * seg + j))
    return mesh(name, V, F, material, parent, explode=explode)

def torus_prof(s0, r0, a, b, n=16):
    """Замкнутый эллиптический контур в плоскости (s, r) с центром (s0, r0)."""
    return [(s0 + a * math.cos(t), r0 + b * math.sin(t)) for t in np.linspace(0, 2 * PI, n, endpoint=False)]

def blades(name, s, axf, r0, r1, n, chord, stagger, material, parent=None, thick=0.005, phase=0.0):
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

def disc(name, s, axf, r, material, parent=None, seg=40, facing=1):
    y, z = axf; V = [(-s, y, z)] + [(-s, y + r * math.cos(a), z + r * math.sin(a)) for a in np.linspace(0, 2 * PI, seg, endpoint=False)]
    F = [(0, 1 + j, 1 + (j + 1) % seg) if facing > 0 else (0, 1 + (j + 1) % seg, 1 + j) for j in range(seg)]
    return mesh(name, V, F, material, parent, smooth=False)

def bez(p0, p1, p2, n=10):
    p0, p1, p2 = map(np.array, (p0, p1, p2))
    return [tuple((1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2) for t in np.linspace(0, 1, n)]

def red_star(name, c, n, up, R, parent):
    star(name + ' (красная кайма)', c, n, up, R * 1.24, RED, parent=parent, lift=0.004)
    star(name + ' (белая окантовка)', c, n, up, R * 1.14, WHT, parent=parent, lift=0.007)
    star(name, c, n, up, R, RED, parent=parent, lift=0.010)

def tri_report():
    rep = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        r = o
        while r.parent is not None: r = r.parent
        rep[r.name] = rep.get(r.name, 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
    for k in sorted(rep): print(f'  {k:45s} {rep[k]:7d}')

# ---------------------------------------------------------------- несущие поверхности: отсеки с переменной хордой руля
def solid_var(S, name, u0, u1, x0f, x1, material, nu=None, nx=12, parent=None):
    """Замкнутый отсек (руль), у которого линия навески x0f(u) идёт под своим углом."""
    nu = nu or max(2, int(abs(u1 - u0) / 0.15) + 2); V = []
    for u in np.linspace(u0, u1, nu):
        xs = cos_space(x0f(u), x1, nx)
        for x, f in [(x, 1) for x in xs[::-1]] + [(x, -1) for x in xs[1:-1]]: V.append(S.pt(u, x, f))
    m = 2 * nx - 2; flip = (S.side < 0 and not S.v)
    F = grid_faces(nu, m, closed_m=True, flip=flip)
    for row, rev in ((0, True), (nu - 1, False)):
        o = row * m; face = tuple(o + j for j in range(m))
        F.append(face[::-1] if rev != flip else face)
    return mesh(name, V, F, material, parent)

def spar_var(S, name, xcf, u0, u1, material, web=0.008, flange=0.05, inset=0.004, parent=None):
    nu = max(2, int(abs(u1 - u0) / 0.2) + 2); us = np.linspace(u0, u1, nu); V = []; F = []
    def box_(fn):
        base = len(V)
        for u in us: V.extend(fn(u))
        for i in range(nu - 1):
            for k in range(4):
                a = base + i * 4 + k; b = base + i * 4 + (k + 1) % 4; F.append((a, b, b + 4, a + 4))
        F.append((base, base + 1, base + 2, base + 3)); o = base + (nu - 1) * 4; F.append((o + 3, o + 2, o + 1, o))
    def d(u, w): return w / 2 / S.st(u)[1]
    box_(lambda u: [S.pt(u, xcf(u) - d(u, web), 1, inset + 0.012), S.pt(u, xcf(u) + d(u, web), 1, inset + 0.012),
                    S.pt(u, xcf(u) + d(u, web), -1, inset + 0.012), S.pt(u, xcf(u) - d(u, web), -1, inset + 0.012)])
    for f in (1, -1):
        box_(lambda u, f=f: [S.pt(u, xcf(u) - d(u, flange), f, inset), S.pt(u, xcf(u) + d(u, flange), f, inset),
                             S.pt(u, xcf(u) + d(u, flange), f, inset + 0.014), S.pt(u, xcf(u) - d(u, flange), f, inset + 0.014)])
    return mesh(name, V, F, material, parent, smooth=False)

def wing_box(W, name, u0, u1, x0, x1, inset, material, parent, nx=8, nu=4):
    xs = np.linspace(x0, x1, nx); loop = [(x, 1) for x in xs[::-1]] + [(x, -1) for x in xs]
    m = len(loop); V = []
    for u in np.linspace(u0, u1, nu):
        for x, f in loop: V.append(W.pt(u, x, f, inset))
    flip = (W.side < 0 and not W.v)
    F = grid_faces(nu, m, closed_m=True, flip=flip) + [tuple(range(m))[::-1] if not flip else tuple(range(m)),
                                                       tuple((nu - 1) * m + j for j in range(m)) if not flip else tuple((nu - 1) * m + j for j in range(m))[::-1]]
    return mesh(name, V, F, material, parent)

def wing_stringer(W, xc, face, u0, u1, parent, h=0.022, b=0.016):
    c = W.st((u0 + u1) / 2)[1]; dx = b / 2 / c; us = np.linspace(u0, u1, max(4, int(abs(u1 - u0) / 0.3) + 2)); V = []
    for u in us: V += [W.pt(u, xc - dx, face, 0.004), W.pt(u, xc + dx, face, 0.004), W.pt(u, xc + dx, face, h), W.pt(u, xc - dx, face, h)]
    F = [(i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k) for i in range(len(us) - 1) for k in range(4)]
    F += [(0, 1, 2, 3), tuple((len(us) - 1) * 4 + k for k in (3, 2, 1, 0))]
    return mesh('Стрингер', V, F, FR, parent, smooth=False)

def fence(W, name, u, x0, x1, h0, material, parent):
    """Аэродинамический гребень на верхней поверхности, огибает носок крыла."""
    xs = list(np.linspace(0.06, 0.0, 4)) ; pts = [(x, -1) for x in xs[:-1]] + [(x, 1) for x in cos_space(x0, x1, 16)]
    V = []; m = len(pts)
    for i, (x, f) in enumerate(pts):
        p = np.array(W.pt(u, x, f)); n = np.array(W.normal(u, max(x, 0.004), f))
        t = i / (m - 1); h = h0 * (0.45 + 0.55 * math.sin(min(t * 2.2, 1) * PI / 2)) * (1 - 0.65 * max(t - 0.7, 0) / 0.3)
        e = np.array([0, 0.004, 0])
        V += [tuple(p - n * 0.003 - e), tuple(p - n * 0.003 + e), tuple(p + n * h + e), tuple(p + n * h - e)]
    F = [(i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k) for i in range(m - 1) for k in range(4)]
    F += [(0, 1, 2, 3), tuple((m - 1) * 4 + k for k in (3, 2, 1, 0))]
    return mesh(name, V, F, material, parent, smooth=False)

# ---------------------------------------------------------------- фюзеляж
class Body2(Body):
    """Сечение: сверху суперэллипс с показателем p, снизу — с показателем pb(s)."""
    def __init__(self, table, p, pb, n=1500):
        super().__init__(table, p=p, n=n); self.pb = np.array(pb, float)
    def pt(self, s, th, inset=0.0):
        w, h, zc = self.sec(s); c, si = math.cos(th), math.sin(th)
        p = self.p if si >= 0 else float(np.interp(s, self.pb[:, 0], self.pb[:, 1]))
        a = max(w / 2 - inset, 0.001); b = max(h / 2 - inset, 0.001)
        y = a * math.copysign(abs(c) ** (2 / p), c); z = zc + b * math.copysign(abs(si) ** (2 / p), si)
        return (-s, y, z)
    def th_at(self, s, z, side=1):
        lo, hi = -PI / 2, PI / 2
        for _ in range(40):
            m = (lo + hi) / 2
            if self.pt(s, m)[2] < z: lo = m
            else: hi = m
        return m if side > 0 else PI - m
    def th_y(self, s, y):
        lo, hi = 0.0, PI / 2
        for _ in range(40):
            m = (lo + hi) / 2
            if self.pt(s, m)[1] > y: lo = m
            else: hi = m
        return m

# нос — радиопрозрачный обтекатель эллиптического очертания (вид сверху и сбоку чертежа)
RAD = 1.34; NA = 1.36
NOSE = []
for s in (0.004, 0.03, 0.08, 0.16, 0.3, 0.5, 0.75, 1.0, RAD):
    q = max(1 - ((NA - s) / NA) ** 2, 1e-4)
    w = 1.42 * q ** 0.5; h = 1.30 * q ** 0.6; zc = 1.665 + 0.0 * s
    NOSE.append((s, w, zc + h / 2, zc - h / 2))
RAW = NOSE + [(2.0, 1.47, 2.40, 0.98), (2.7, 1.51, 2.44, 0.95), (4.0, 1.53, 2.47, 0.93), (5.4, 1.54, 2.52, 0.91), (6.3, 1.55, 2.60, 0.90),
              (8.0, 1.55, 2.62, 0.88), (9.5, 1.50, 2.61, 0.92), (10.5, 1.42, 2.58, 0.97), (11.5, 1.27, 2.52, 1.02), (12.5, 1.05, 2.43, 1.08),
              (13.5, 0.83, 2.28, 1.19), (14.3, 0.62, 2.10, 1.36), (14.9, 0.40, 1.95, 1.55), (15.25, 0.17, 1.85, 1.69)]
B = Body2([(s, w, t - b, (t + b) / 2) for s, w, t, b in RAW], 2.0, [(0, 2.0), (1.4, 2.1), (2.5, 2.35), (10.5, 2.35), (13.5, 2.1), (15.3, 2.0)])
COCK = (2.72, 6.0); SPLIT = 10.6; SEND = 15.25
_t = B.th_y(4.3, 0.355); CAB_TH = (_t, PI - _t)
LE0 = 4.25; C0 = 3.59                         # корневая хорда крыла у борта
SPF, SPR = round(LE0 + 0.2 * C0, 2), round(LE0 + 0.62 * C0, 2)   # проход лонжеронов через фюзеляж
WELLN = (1.95, 3.0); WELLM = (7.2, 8.75)       # ниши передней и основной опор
FR_S = sorted(set([1.34, 1.62, 1.95, 2.3, 2.72, 3.1, 3.5, 3.9, 4.3, 4.68, SPF, 5.45, 5.98, SPR, 6.95, 7.35, 7.75, 8.15, 8.55, 8.95, 9.35, 9.75,
                   10.15, SPLIT, 10.95, 11.3, 11.65, 12.0, 12.35, 12.7, 13.05, 13.4, 13.75, 14.1, 14.45, 14.8, 15.1]))
STRONG = {1.34, 2.72, SPF, 5.98, SPR, SPLIT, 12.0, 13.4}
g_fus = group('01 • Фюзеляж: носовая и средняя часть', (0.6, 0, 0.35))
g_tail = group('02 • Хвостовая часть фюзеляжа', (-2.4, 0, 0.2))
f1 = group('Шпангоуты носовой и средней части', (0, 0, 0.3), g_fus); f2 = group('Стрингеры и лонжероны фюзеляжа', (0, 0, -0.25), g_fus)
f3 = group('Шпангоуты хвостовой части', (0, 0, 0.25), g_tail); f4 = group('Стрингеры хвостовой части', (0, 0, -0.25), g_tail)
for i, s in enumerate(FR_S):
    par = f3 if s > SPLIT else f1
    strong = s in STRONG
    d = 0.10 if strong else 0.05; th = 0.03 if strong else 0.02
    nm = f'Шпангоут {i+1}' + (' (усиленный)' if strong else '')
    m_ = STL if strong else FR
    if COCK[0] < s < COCK[1]:
        B.ring(nm, s, d, th, m_, th0=CAB_TH[1], th1=CAB_TH[0] + 2 * PI, seg=60, parent=par)
    else:
        B.ring(nm, s, d, th, m_, seg=72, parent=par, solid_inner=(s in (2.72, 5.98)))
# проход лонжеронов крыла: стенки усиленных шпангоутов (балки центроплана)
for s in (SPF, SPR):
    plate('Балка центроплана (проход лонжерона крыла)', [(-s, 0.72, 1.60), (-s, -0.72, 1.60), (-s, -0.72, 1.95), (-s, 0.72, 1.95)], 0.03, STL, normal=(1, 0, 0), parent=f1)
    for sg in (1, -1):
        box('Стыковой узел крыла', (-s, sg * 0.70, 1.78), (0.12, 0.08, 0.36), STL, parent=f1)
NSTR = 24
for k in range(NSTR):
    th = 2 * PI * k / NSTR + PI / NSTR
    segs = [(RAD, SPLIT - 0.02)]
    if CAB_TH[0] - 0.05 < th < CAB_TH[1] + 0.05: segs = [(RAD, COCK[0]), (COCK[1], SPLIT - 0.02)]
    for a, b in segs: B.stringer('Стрингер', th, a, b, FR, parent=f2)
    B.stringer('Стрингер', th, SPLIT + 0.06, 15.1, FR, parent=f4, h=0.028)
for th in (math.radians(25), math.radians(155), math.radians(205), math.radians(335)):
    B.stringer('Лонжерон фюзеляжа', th, RAD, SPLIT - 0.02, STL, h=0.06, b=0.045, parent=f2)
    B.stringer('Лонжерон хвостовой части', th, SPLIT + 0.06, 14.0, STL, h=0.05, b=0.04, parent=f4)
for th in CAB_TH:
    B.stringer('Бимс выреза кабины', th, 2.3, 6.4, STL, h=0.07, b=0.045, parent=f2)
# пол кабины и балки пола
for sg in (1, -1):
    tube('Балка пола кабины', [(-2.72, sg * 0.42, 1.52), (-5.98, sg * 0.42, 1.52)], 0.03, STL, seg=8, parent=f1)
# тяги управления к хвостовому оперению (по правому борту)
for k, (yy, zz) in enumerate(((-0.52, 1.95), (-0.52, 2.02), (-0.46, 2.09))):
    tube('Тяга управления', [(-3.6, yy + 0.05, 1.6), (-6.2, yy, zz), (-10.5, yy + 0.02, zz), (-13.6, yy * 0.5, zz + 0.05)], 0.012, STL, seg=6, parent=f2, n=24)
for s in (7.0, 9.0, 11.5, 13.0):
    box('Качалка тяг', (-s, -0.48 if s < 12 else -0.25, 2.03 if s < 12 else 2.0), (0.06, 0.08, 0.16), STL, parent=f2 if s < SPLIT else f4)
tube('Жгут проводки', [(-2.8, 0.55, 2.15), (-6.0, 0.62, 2.25), (-10.5, 0.55, 2.25), (-14.0, 0.25, 1.95)], 0.02, CABLE, seg=8, parent=f2, n=24)
HS.append(('Фюзеляж', B.pt(11.8, math.radians(35)), 'Фюзеляж-полумонокок: шпангоуты, стрингеры, четыре лонжерона и работающая обшивка. Двигатели вынесены под крыло, поэтому внутри размещены РЛС, кабина, пушки, баки и шасси.'))

# ---------------------------------------------------------------- РЛС «Сокол», баки
g_air = group('09 • РЛС «Сокол» и топливные баки', (1.0, 0, 0.9))
grl = group('РЛС «Сокол»', (1.2, 0, 0.4), g_air)
ZR = 1.67; axR = (0, ZR)
# параболическая антенна: зеркало вогнутостью вперёд
prof = [(0.78 + 0.32 * (r / 0.46) ** 2, r) for r in np.linspace(0.02, 0.46, 12)]
shell('Зеркало антенны', [(s, r) for s, r in prof], axR, ANT, 0, 2 * PI, seg=48, parent=grl, n=24)
shell('Зеркало антенны (тыльная сторона)', [(s + 0.012, r) for s, r in prof], axR, EQ, 2 * PI, 0, seg=48, parent=grl, n=24)
revolve_raw('Обод зеркала', torus_prof(1.10, 0.46, 0.012, 0.012, 8), axR, STL, seg=48, parent=grl, closed=True)
cyl('Облучатель: волновод', (-0.80, 0, ZR), (-0.42, 0, ZR), 0.025, ANT, seg=12, parent=grl)
revolve('Облучатель', [(0.34, 0.06), (0.38, 0.065), (0.43, 0.03)], axR, ANT, seg=16, parent=grl, cap0=True)
for k in range(3):
    a = PI / 2 + k * 2 * PI / 3
    cyl('Растяжка облучателя', (-0.43, 0.03 * math.cos(a), ZR + 0.03 * math.sin(a)), (-0.95, 0.38 * math.cos(a), ZR + 0.38 * math.sin(a)), 0.006, STL, seg=6, parent=grl)
revolve_raw('Карданное кольцо', torus_prof(1.17, 0.20, 0.02, 0.03, 8), axR, STL, seg=36, parent=grl, closed=True)
box('Привод сканирования антенны', (-1.22, 0, ZR), (0.14, 0.26, 0.26), EQ, parent=grl)
for sg in (1, -1):
    cyl('Цапфа подвеса', (-1.17, sg * 0.20, ZR), (-1.17, sg * 0.30, ZR), 0.03, STL, seg=12, parent=grl)
    box('Кронштейн подвеса антенны', (-1.27, sg * 0.30, ZR - 0.1), (0.12, 0.04, 0.42), STL, parent=grl)
# блоки станции на стеллажах между обтекателем и кабиной
RACK = [('Передатчик (магнетрон)', (-1.62, 0.30, 1.95), (0.42, 0.38, 0.36)), ('Модулятор', (-1.62, -0.30, 1.95), (0.42, 0.38, 0.36)),
        ('Приёмник', (-1.62, 0.30, 1.45), (0.42, 0.38, 0.36)), ('Синхронизатор', (-1.62, -0.30, 1.45), (0.42, 0.38, 0.36)),
        ('Блок питания РЛС', (-2.16, 0.36, 1.98), (0.48, 0.30, 0.34)), ('Блок автоматического сопровождения', (-2.16, -0.36, 1.98), (0.48, 0.30, 0.34)),
        ('Преобразователь', (-2.45, 0.0, 2.12), (0.32, 0.30, 0.20))]
for nm, c, sz in RACK:
    box(nm, c, sz, EQ, parent=grl)
    boxes('Ручки и разъёмы блока', [((c[0] + sz[0] / 2 + 0.01, c[1] + dy, c[2] + dz), (0.02, 0.05, 0.03)) for dy in (-sz[1] / 3, sz[1] / 3) for dz in (-sz[2] / 4, sz[2] / 4)], STL, parent=grl)
boxes('Стеллаж блоков', [((-1.62, 0, 1.24), (0.5, 1.0, 0.03)), ((-1.62, 0, 1.70), (0.5, 1.0, 0.03)), ((-2.16, 0, 1.79), (0.55, 1.05, 0.03)),
                         ((-1.62, 0, 1.70), (0.5, 0.03, 0.95))], FR, parent=grl)
tube('Волновод', [(-1.29, 0.05, ZR + 0.05), (-1.40, 0.18, 2.15), (-1.62, 0.30, 2.15)], 0.022, ANT, seg=8, parent=grl, n=12)
tube('Воздуховод охлаждения блоков', [(-1.35, -0.45, 2.10), (-1.9, -0.52, 2.20), (-2.6, -0.45, 2.25)], 0.04, EQ, seg=10, parent=grl, n=12)
for k in range(3):
    tube('Кабель РЛС', [(-1.84, 0.1 - 0.1 * k, 1.62 + 0.1 * k), (-2.3, 0.15 - 0.1 * k, 1.75), (-2.70, 0.1 - 0.08 * k, 1.85 + 0.05 * k)], 0.012, CABLE, seg=6, parent=grl, n=10)
HS.append(('РЛС «Сокол»', B.pt(0.55, math.radians(70)), 'Под радиопрозрачным носовым обтекателем — параболическая антенна РЛС перехвата «Сокол» на карданном подвесе. Блоки станции стоят на стеллажах между обтекателем и кабиной.'))

# топливные баки за кабиной
gtk = group('Фюзеляжные топливные баки', (0, 0, 0.6), g_air)
TK = [(6.08, SPR - 0.06, 1.0, 2.42), (SPR + 0.06, 7.15, 1.0, 2.45), (7.25, 8.85, 1.58, 2.46), (8.95, 10.35, 1.02, 2.44)]
for k, (s0, s1, zb_, zt_) in enumerate(TK):
    sm = (s0 + s1) / 2; w = B.sec(sm)[0] - 0.36; zt_ = min(zt_, B.sec(sm)[2] + B.sec(sm)[1] / 2 - 0.16); zb_ = max(zb_, B.sec(sm)[2] - B.sec(sm)[1] / 2 + 0.14)
    Bt = Body([(s0, w * 0.94, zt_ - zb_, (zt_ + zb_) / 2), (sm, w, zt_ - zb_ + 0.04, (zt_ + zb_) / 2), (s1, w * 0.94, zt_ - zb_, (zt_ + zb_) / 2)], p=2.4, n=60)
    Bt.patch(f'Фюзеляжный топливный бак {k+1}', s0, s1, 0, 2 * PI, TANK, ns=12, nt=48, parent=gtk)
    for s in (s0 + 0.01, s1 - 0.01):
        V = [Bt.pt(s, t) for t in np.linspace(0, 2 * PI, 48, endpoint=False)]
        mesh('Днище бака', V + [(-s, 0, (zt_ + zb_) / 2)], [(48, j, (j + 1) % 48) for j in range(48)], TANK, parent=gtk, smooth=False)
    for s in np.linspace(s0 + 0.1, s1 - 0.1, max(2, int((s1 - s0) / 0.4))):
        Bt.ring('Ложемент бака', float(s), -0.012, 0.03, FR, seg=48, parent=gtk)
    cyl('Заливная горловина', (-sm, 0.18, zt_ - 0.02), (-sm, 0.18, zt_ + 0.08), 0.05, STL, seg=14, parent=gtk)
tube('Топливная магистраль', [(-7.0, 0.62, 1.30), (-7.4, 0.70, 1.55), (-7.9, 0.74, 1.70)], 0.018, PIPE, seg=8, parent=gtk, n=10)
tube('Топливная магистраль', [(-7.0, -0.62, 1.30), (-7.4, -0.70, 1.55), (-7.9, -0.74, 1.70)], 0.018, PIPE, seg=8, parent=gtk, n=10)
tube('Перекачка между баками', [(-7.1, 0, 1.05), (-8.0, 0, 1.55), (-9.0, 0, 1.08)], 0.016, PIPE, seg=8, parent=gtk, n=12)
HS.append(('Топливные баки', B.pt(8.0, PI / 2), 'Мягкие топливные баки стоят в фюзеляже за кабиной, один над нишей основной опоры. Топливо идёт по магистралям через крыло к двигателям в гондолах.'))

# оборудование хвостовой части
gte = group('Оборудование хвостовой части', (0, 0, 0.5), g_tail)
box('Аккумулятор', (-11.0, 0.25, 1.45), (0.35, 0.28, 0.22), BLK, parent=gte)
box('Радиостанция', (-11.2, -0.25, 1.85), (0.4, 0.3, 0.3), EQ, parent=gte)
box('Радиовысотомер', (-11.7, 0.2, 1.95), (0.3, 0.28, 0.24), EQ, parent=gte)
for k in range(3):
    cyl('Кислородный баллон', (-10.8 - 0.22 * k, -0.25, 1.25), (-10.8 - 0.22 * k, -0.25, 1.55), 0.08, FR if k % 2 else STL, seg=14, parent=gte)
box('Агрегат управления стабилизатором', (-13.1, 0, 2.05), (0.3, 0.2, 0.18), EQ, parent=gte)

# ---------------------------------------------------------------- кабина экипажа
g_cab = group('03 • Кабина экипажа', (0.2, 0, 1.5))
zf = 1.55
plate('Пол кабины', [(-2.75, 0.42, zf), (-5.95, 0.50, zf), (-5.95, -0.50, zf), (-2.75, -0.42, zf)], 0.02, CAB, parent=g_cab)
plate('Передняя гермостенка кабины', [(-2.74, y, z) for y, z in ((0.5, zf), (-0.5, zf), (-0.62, 2.0), (-0.42, 2.36), (0.42, 2.36), (0.62, 2.0))], 0.02, CAB, normal=(1, 0, 0), parent=g_cab)
plate('Задняя гермостенка кабины', [(-5.96, y, z) for y, z in ((0.55, zf), (-0.55, zf), (-0.72, 2.0), (-0.38, 2.40), (0.38, 2.40), (0.72, 2.0))], 0.02, CAB, normal=(1, 0, 0), parent=g_cab)
for sg in (1, -1):
    V = []
    for s in np.linspace(2.76, 5.94, 12):
        yb = B.pt(s, PI if sg < 0 else 0, 0.03)[1]
        V += [(-s, sg * min(abs(yb), 0.50 + 0.08 * (s - 2.75) / 3.2), zf), (-s, B.pt(s, CAB_TH[0] if sg > 0 else CAB_TH[1], 0.03)[1], B.pt(s, CAB_TH[0], 0.03)[2])]
    F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) if sg > 0 else (2 * i + 1, 2 * i + 3, 2 * i + 2, 2 * i) for i in range(11)]
    mesh('Борт кабины', V, F, CAB, parent=g_cab, smooth=False)
    for s in (3.1, 3.5, 3.9, 4.3, 4.68, 5.45):
        tube('Стойка борта кабины', [(-s, sg * 0.52, zf), (-s, B.pt(s, CAB_TH[0] if sg > 0 else CAB_TH[1], 0.04)[1], B.pt(s, CAB_TH[0], 0.04)[2])], 0.014, FR, seg=6, parent=g_cab)
    # боковые пульты лётчика и оператора
    for s0, s1 in ((3.05, 3.95), (4.35, 5.25)):
        box('Боковой пульт', (-(s0 + s1) / 2, sg * 0.50, 1.98), (s1 - s0, 0.16, 0.05), EQ, parent=g_cab)
        box('Стенка бокового пульта', (-(s0 + s1) / 2, sg * 0.43, 1.78), (s1 - s0, 0.012, 0.40), EQ, parent=g_cab)
        boxes('Тумблеры и щитки пульта', [((-s0 - 0.1 - 0.12 * k, sg * 0.50, 2.015), (0.05, 0.05, 0.03)) for k in range(int((s1 - s0) / 0.12))], BLK, parent=g_cab)
        cyls('Головки тумблеров', [((-s0 - 0.1 - 0.12 * k, sg * 0.5, 2.03), (-s0 - 0.1 - 0.12 * k, sg * 0.5, 2.07), 0.006) for k in range(int((s1 - s0) / 0.12))], STL, seg=6, parent=g_cab)
    cyl('Педаль: тяга', (-2.95, sg * 0.16, zf + 0.12), (-3.15, sg * 0.16, zf + 0.06), 0.012, STL, seg=8, parent=g_cab)
    plate('Педаль', [(-2.92, sg * 0.11, zf + 0.06), (-2.92, sg * 0.21, zf + 0.06), (-2.97, sg * 0.21, zf + 0.26), (-2.97, sg * 0.11, zf + 0.26)], 0.02, BLK, normal=(1, 0, -0.3), parent=g_cab)
cyl('Ось педалей', (-3.05, 0.22, zf + 0.06), (-3.05, -0.22, zf + 0.06), 0.02, STL, seg=10, parent=g_cab)
# РУД двух двигателей
for k in range(2):
    cyl('Рычаг управления двигателем', (-3.55, 0.50 - k * 0.045, 2.0), (-3.42, 0.50 - k * 0.045, 2.15), 0.01, STL, seg=8, parent=g_cab)
    cyl('Рукоятка РУД', (-3.42, 0.50 - k * 0.045, 2.15), (-3.40, 0.50 - k * 0.045, 2.19), 0.022, BLK, seg=10, parent=g_cab)
box('Ручка управления: чехол', (-3.30, 0, zf + 0.06), (0.14, 0.14, 0.1), BLK, parent=g_cab)
cyl('Ручка управления', (-3.30, 0, zf + 0.1), (-3.24, 0, zf + 0.56), 0.017, STL, seg=10, parent=g_cab)
cyl('Рукоятка ручки', (-3.24, 0, zf + 0.54), (-3.23, 0, zf + 0.68), 0.028, BLK, seg=12, parent=g_cab)
box('Гашетка', (-3.21, 0, zf + 0.62), (0.02, 0.02, 0.03), RED, parent=g_cab)
# приборная доска лётчика с индикатором РЛС и прицелом
gp = group('Приборная доска лётчика', (0.15, 0, 0), g_cab)
SP = 2.96
plate('Приборная доска лётчика', [(-SP, 0.34, 1.98), (-SP, 0.34, 2.24), (-SP, 0.22, 2.32), (-SP, -0.22, 2.32), (-SP, -0.34, 2.24), (-SP, -0.34, 1.98), (-SP, -0.14, 1.90), (-SP, 0.14, 1.90)],
      0.025, BLK, normal=(1, 0, 0.15), parent=gp)
DI = [(-0.25, 2.20, 0.04), (-0.15, 2.23, 0.042), (0.15, 2.23, 0.042), (0.25, 2.20, 0.04), (-0.26, 2.09, 0.036), (-0.16, 2.11, 0.04), (0.16, 2.11, 0.04),
      (0.26, 2.09, 0.036), (-0.20, 1.99, 0.03), (0.20, 1.99, 0.03), (-0.08, 1.95, 0.026), (0.08, 1.95, 0.026)]
for yy, zz, r in DI:
    cyl('Ободок прибора', (-SP + 0.015, yy, zz), (-SP + 0.005, yy, zz), r + 0.006, STL, seg=20, parent=gp)
    cyl('Прибор', (-SP + 0.004, yy, zz), (-SP + 0.002, yy, zz), r, DIAL, seg=20, parent=gp)
cyl('Индикатор РЛС лётчика: тубус', (-SP + 0.01, 0, 2.12), (-SP - 0.12, 0, 2.12), 0.075, BLK, seg=24, parent=gp)
cyl('Индикатор РЛС лётчика: экран', (-SP - 0.121, 0, 2.12), (-SP - 0.123, 0, 2.12), 0.062, SCOPE, seg=24, parent=gp)
box('Козырёк приборной доски', (-SP + 0.04, 0, 2.335), (0.14, 0.70, 0.02), BLK, parent=gp)
box('Прицел АСП', (-SP + 0.05, 0, 2.40), (0.22, 0.1, 0.12), BLK, parent=gp)
plate('Отражатель прицела', [(-SP + 0.10, 0.045, 2.46), (-SP + 0.10, -0.045, 2.46), (-SP + 0.14, -0.045, 2.54), (-SP + 0.14, 0.045, 2.54)], 0.004, ARMG, normal=(0.9, 0, -0.45), parent=gp)

def eject_seat(sc, nm, parent):
    """Катапультное кресло: направляющие, ковш, спинка, заголовник, подножки, стреляющий механизм, ручки."""
    seat = group(nm, (0, 0, 0.9), parent)
    zb = zf
    for sg in (1, -1):
        tube('Направляющая катапульты', [(-sc - 0.30, sg * 0.17, zb), (-sc - 0.40, sg * 0.17, zb + 1.12)], 0.018, STL, seg=8, parent=seat)
        box('Подлокотник', (-sc + 0.02, sg * 0.25, zb + 0.46), (0.36, 0.05, 0.04), SEAT, parent=seat)
        cyl('Ручка катапультирования', (-sc + 0.16, sg * 0.25, zb + 0.48), (-sc + 0.18, sg * 0.25, zb + 0.56), 0.016, YEL, seg=8, parent=seat)
        plate('Подножка', [(-sc + 0.30, sg * 0.09, zb + 0.10), (-sc + 0.30, sg * 0.22, zb + 0.10), (-sc + 0.44, sg * 0.22, zb + 0.16), (-sc + 0.44, sg * 0.09, zb + 0.16)], 0.015, SEAT,
              normal=(-0.3, 0, 1), parent=seat)
        cyl('Кронштейн подножки', (-sc + 0.18, sg * 0.18, zb + 0.30), (-sc + 0.37, sg * 0.16, zb + 0.13), 0.012, STL, seg=6, parent=seat)
        plate('Плечевой ремень', [(-sc - 0.29, sg * 0.12, zb + 0.95), (-sc - 0.12, sg * 0.10, zb + 0.66), (-sc - 0.10, sg * 0.07, zb + 0.66), (-sc - 0.27, sg * 0.09, zb + 0.95)], 0.006, CUSH,
              normal=(0.6, 0, 0.8), parent=seat)
    cyl('Стреляющий механизм', (-sc - 0.42, 0, zb + 0.05), (-sc - 0.50, 0, zb + 1.05), 0.045, STL, seg=12, parent=seat)
    boxes('Ковш сиденья', [((-sc, 0, zb + 0.30), (0.46, 0.46, 0.03)), ((-sc, 0.225, zb + 0.38), (0.46, 0.02, 0.18)), ((-sc, -0.225, zb + 0.38), (0.46, 0.02, 0.18)),
                           ((-sc + 0.23, 0, zb + 0.34), (0.02, 0.46, 0.1))], SEAT, parent=seat)
    box('Рама кресла', (-sc, 0, zb + 0.15), (0.34, 0.34, 0.28), STL, parent=seat)
    box('Чехол парашюта (сиденье)', (-sc, 0, zb + 0.37), (0.40, 0.40, 0.11), CUSH, parent=seat)
    plate('Спинка', [(-sc - 0.22, 0.23, zb + 0.33), (-sc - 0.32, 0.23, zb + 0.98), (-sc - 0.32, -0.23, zb + 0.98), (-sc - 0.22, -0.23, zb + 0.33)], 0.04, SEAT, normal=(1, 0, 0.15), parent=seat)
    plate('Подушка спинки', [(-sc - 0.19, 0.19, zb + 0.42), (-sc - 0.27, 0.19, zb + 0.92), (-sc - 0.27, -0.19, zb + 0.92), (-sc - 0.19, -0.19, zb + 0.42)], 0.04, CUSH, normal=(1, 0, 0.15), parent=seat)
    box('Заголовник', (-sc - 0.34, 0, zb + 1.06), (0.10, 0.30, 0.18), SEAT, parent=seat)
    box('Подушка заголовника', (-sc - 0.28, 0, zb + 1.05), (0.04, 0.22, 0.12), CUSH, parent=seat)
    tube('Ручка шторки катапультирования', [(-sc - 0.36, 0.10, zb + 1.16), (-sc - 0.30, 0.06, zb + 1.21), (-sc - 0.30, -0.06, zb + 1.21), (-sc - 0.36, -0.10, zb + 1.16)], 0.014, YEL, seg=8, parent=seat)
    return seat
eject_seat(3.62, 'Катапультное кресло лётчика', g_cab)
eject_seat(4.95, 'Катапультное кресло оператора', g_cab)
# рабочее место оператора: индикатор РЛС с тубусом, пульт управления станцией
go = group('Рабочее место оператора РЛС', (0.1, 0, 0.2), g_cab)
SO = 4.40
plate('Приборная доска оператора', [(-SO, 0.30, 1.92), (-SO, 0.30, 2.30), (-SO, -0.30, 2.30), (-SO, -0.30, 1.92)], 0.025, BLK, normal=(1, 0, 0.1), parent=go)
box('Индикатор РЛС оператора', (-SO + 0.12, 0, 2.15), (0.24, 0.26, 0.24), EQ, parent=go)
cyl('Экран индикатора оператора', (-SO - 0.005, 0, 2.15), (-SO - 0.01, 0, 2.15), 0.085, SCOPE, seg=28, parent=go)
revolve('Резиновый тубус индикатора', [(SO + 0.0, 0.10), (SO + 0.10, 0.12), (SO + 0.20, 0.14)], (0, 2.15), BLK, seg=28, parent=go)
for yy, zz, r in ((-0.22, 2.22, 0.035), (0.22, 2.22, 0.035), (-0.22, 2.04, 0.03), (0.22, 2.04, 0.03)):
    cyl('Прибор оператора', (-SO - 0.004, yy, zz), (-SO - 0.008, yy, zz), r, DIAL, seg=18, parent=go)
box('Пульт управления РЛС', (-4.62, 0, 1.98), (0.22, 0.32, 0.08), EQ, parent=go)
for sg in (1, -1):
    cyl('Рукоятка управления антенной', (-4.62, sg * 0.10, 2.02), (-4.66, sg * 0.10, 2.14), 0.018, BLK, seg=8, parent=go)
box('Кронштейн доски оператора', (-SO + 0.1, 0, 1.75), (0.06, 0.1, 0.36), STL, parent=go)
for k in range(2):
    cyl('Кислородный баллон', (-5.85, 0.25 - 0.15 * k, 1.62), (-5.85, 0.25 - 0.15 * k, 1.95), 0.06, STL if k else FR, seg=14, parent=g_cab)
HS.append(('Кабина экипажа', (-3.75, 0.40, 2.47), 'Общая гермокабина: впереди лётчик с приборной доской, прицелом и индикатором РЛС, за ним оператор у экрана станции с резиновым тубусом. Оба сидят на катапультных креслах.'))

# ---------------------------------------------------------------- фонарь
g_can = group('04 • Фонарь кабины', (0.2, 0, 2.0))
zb = B.pt(4.3, CAB_TH[0])[2] - 0.03
CANT = [(2.70, 0.40, zb + 0.06), (2.95, 0.64, 2.62), (3.3, 0.76, 2.82), (4.3, 0.77, 2.88), (5.45, 0.76, 2.87), (5.75, 0.64, 2.77), (6.02, 0.38, 2.60)]
Bc = Body([(s, w, 2 * (t - zb) + 0.02, zb) for s, w, t in CANT], p=2.3)
SL = (3.32, 5.45)
Bc.patch('Козырёк', 2.72, 3.30, 0, PI, GL, ns=14, nt=36, parent=g_can)
plate('Бронестекло козырька', [Bc.pt(2.86, PI / 2 + 0.55, 0.03), Bc.pt(2.86, PI / 2 - 0.55, 0.03), Bc.pt(3.18, PI / 2 - 0.40, 0.03), Bc.pt(3.18, PI / 2 + 0.40, 0.03)], 0.05, ARMG,
      normal=(0.6, 0, 0.8), parent=g_can)
for t in (PI / 2 + 0.62, PI / 2 - 0.62):
    tube('Стойка козырька', [Bc.pt(s, t, -0.004) for s in np.linspace(2.73, 3.30, 8)], 0.014, STL, seg=8, parent=g_can)
slid = group('Сдвижная часть фонаря', (-0.55, 0, 0.3), g_can)
Bc.patch('Остекление сдвижной части', SL[0], SL[1], 0, PI, GL, ns=30, nt=40, parent=slid)
for s, par in ((2.73, g_can), (3.29, g_can), (SL[0] + 0.01, slid), (3.95, slid), (4.4, slid), (4.95, slid), (SL[1] - 0.01, slid)):
    Bc.ring('Переплёт фонаря', s, 0.035, 0.03, STL, th0=0.03, th1=PI - 0.03, seg=36, parent=par)
Bc.stringer('Продольный переплёт', PI / 2, SL[0], SL[1], STL, h=0.025, b=0.03, parent=slid)
for t in (0.04, PI - 0.04):
    Bc.stringer('Нижний пояс сдвижной части', t, SL[0], SL[1], STL, h=0.03, b=0.035, parent=slid)
    Bc.stringer('Нижний пояс козырька', t, 2.73, 3.29, STL, h=0.03, b=0.03, parent=g_can)
for sg in (1, -1):
    tube('Направляющая фонаря', [(-3.4, sg * 0.36, zb - 0.01), (-5.6, sg * 0.37, zb + 0.0), (-6.9, sg * 0.34, zb + 0.06)], 0.012, STL, seg=8, parent=g_can)
    box('Ручка аварийного сброса фонаря', (-4.2, sg * 0.36, zb + 0.06), (0.06, 0.02, 0.03), RED, parent=slid)
Bc.patch('Обтекатель фонаря', SL[1] + 0.02, 6.02, 0, PI, SKIN[0], ns=12, nt=36, parent=g_can)
cyl('Антенная мачта', (-5.75, 0, 2.70), (-6.05, 0, 2.95), 0.015, STL, seg=8, parent=g_can)
HS.append(('Фонарь кабины', Bc.pt(4.9, PI / 2), 'Фонарь общий для двух членов экипажа: неподвижный козырёк с бронестеклом, длинная сдвижная назад часть с переплётами и металлический обтекатель за ней.'))

# ---------------------------------------------------------------- крыло
ZW0 = 1.78; DIH = -0.075
def wz(y): return ZW0 + (y - 0.70) * DIH
def wst(y, le, c, t): return (y, le, c, wz(y), t)
WING = [wst(0.70, LE0, C0, 0.11), wst(1.30, 4.85, 2.99, 0.10), wst(5.25, 8.80, 2.86, 0.08), wst(5.45, 9.0, 2.70, 0.075)]
YE = 2.22; ZE = 1.20; RNAC = 0.465
XA = 0.72
FLAPS = [(0.80, 1.70), (2.74, 3.60)]; AIL = (3.66, 5.22); FENCE = 3.63
RIBS = [round(x, 2) for x in np.arange(0.75, 5.3, 0.3)] + [1.76, 2.68, 5.3]
WS = {}
for side, nm in ((1, 'левое'), (-1, 'правое')):
    W = Surf(WING, side=side); WS[side] = W
    g = group(f'0{5 if side > 0 else 6} • Крыло {nm}', (0, side * 2.2, 0.15))
    gs = group('Лонжероны и нервюры', (0, 0, 0), g)
    W.spar('Передний лонжерон', 0.2, 0.70, 5.3, STL, flange=0.07, parent=gs)
    W.spar('Задний лонжерон', 0.62, 0.70, 5.3, STL, flange=0.06, parent=gs)
    W.spar('Носовая стенка', 0.05, 0.70, 5.3, FR, flange=0.03, web=0.005, parent=gs)
    W.spar('Стенка навески закрылков и элерона', 0.705, 0.70, 5.25, FR, flange=0.03, web=0.005, parent=gs)
    for u in sorted(set(RIBS)):
        strong = u in (0.75, 1.76, 2.68, 5.3)
        W.rib('Нервюра' + (' усиленная' if strong else ''), u, 0.02, 0.70, FR, parent=gs, thick=0.022 if strong else 0.012)
    for xc in (0.10, 0.31, 0.41, 0.51):
        for face in (1, -1): wing_stringer(W, xc, face, 0.72, 5.2, gs)
    tube('Носовой пояс', [W.pt(u, 0.004, 1, 0.0) for u in np.linspace(0.72, 5.3, 16)], 0.009, FR, seg=8, parent=gs)
    gt = group('Крыльевые баки', (0, 0, 0.45), g)
    for k, (u0, u1) in enumerate(((0.80, 1.70), (2.75, 3.55))):
        wing_box(W, f'Крыльевой топливный бак {k+1}', u0, u1, 0.23, 0.60, 0.016, TANK, gt)
    gm = group('Закрылки и элерон', (-0.4, side * 0.35, 0), g)
    for k, (u0, u1) in enumerate(FLAPS):
        W.solid('Закрылок', u0, u1, XA, 0.995, SKIN[2], parent=gm)
        for u in (u0 + 0.15, u1 - 0.15):
            p = np.array(W.pt(u, XA, -1)); cyl('Кронштейн навески закрылка', tuple(p), tuple(p + np.array([-0.12, 0, -0.06])), 0.014, STL, seg=8, parent=gm)
        p = np.array(W.pt((u0 + u1) / 2, 0.66, -1, 0.04))
        cyl('Цилиндр выпуска закрылка', tuple(p), tuple(p + np.array([-0.30, 0, 0.0])), 0.022, STL, seg=8, parent=gm)
    W.solid('Элерон', AIL[0], 4.25, XA, 0.995, SKIN[2], parent=gm)
    W.solid('Элерон', 4.25, 4.75, XA, 0.90, SKIN[2], parent=gm)
    W.solid('Триммер элерона', 4.26, 4.74, 0.905, 0.995, DOOR, parent=gm, nx=6)
    W.solid('Элерон', 4.75, AIL[1], XA, 0.995, SKIN[2], parent=gm)
    for u in (3.8, 4.4, 5.05):
        p = np.array(W.pt(u, XA, -1)); cyl('Кронштейн навески элерона', tuple(p), tuple(p + np.array([-0.08, 0, -0.04])), 0.012, STL, seg=8, parent=gm)
    gf = group('Гребень', (0, 0, 0.3), g)
    fence(W, 'Аэродинамический гребень', FENCE, 0.0, 0.92, 0.10, SKIN[0], gf)
    # гондола подкрыльевой опоры на конце крыла
    gt2 = group('Подкрыльевая опора', (0, side * 0.4, -0.5), g)
    yt = side * 5.48; zt = wz(5.48) - 0.02; ST = 9.9
    revolve('Обтекатель подкрыльевой опоры', [(8.30, 0.004), (8.45, 0.07), (8.8, 0.105), (11.3, 0.105), (11.75, 0.06), (11.95, 0.004)], (yt, zt), SKIN[1], seg=20, parent=gt2)
    cyl('Цилиндр амортизатора', (-ST + 0.05, yt, zt - 0.02), (-ST, yt, 0.55), 0.035, GEAR, seg=12, parent=gt2)
    cyl('Шток амортизатора', (-ST, yt, 0.57), (-ST, yt, 0.30), 0.024, CHROME, seg=10, parent=gt2)
    for sg2 in (1, -1):
        cyl('Вилка', (-ST, yt + sg2 * 0.06, 0.32), (-ST - 0.02, yt + sg2 * 0.06, 0.16), 0.012, GEAR, seg=8, parent=gt2)
    cyl('Ось колеса', (-ST - 0.02, yt - 0.07, 0.16), (-ST - 0.02, yt + 0.07, 0.16), 0.012, STL, seg=8, parent=gt2)
    wheel('Колесо подкрыльевой опоры', (-ST - 0.02, yt, 0.16), 0.15, 0.07, TYRE, HUB, parent=gt2)
    cyl('Подкос опоры', (-ST - 0.45, yt, zt - 0.06), (-ST, yt, 0.82), 0.016, GEAR, seg=8, parent=gt2)
    cyl('Цилиндр уборки', (-ST + 0.55, yt, zt - 0.04), (-ST, yt, 0.95), 0.014, STL, seg=8, parent=gt2)
    for sg2 in (1, -1):
        plate('Створка подкрыльевой опоры', [(-ST + 0.45, yt + sg2 * 0.07, zt - 0.08), (-ST - 0.35, yt + sg2 * 0.07, zt - 0.08), (-ST - 0.35, yt + sg2 * 0.10, zt - 0.30),
                                             (-ST + 0.45, yt + sg2 * 0.10, zt - 0.30)], 0.008, SKIN[1], normal=(0, 1, 0.15 * sg2), parent=gt2)
    revolve('Аэронавигационный огонь', [(8.24, 0.0), (8.27, 0.03), (8.34, 0.03)], (yt, zt + 0.12), NAVR if side > 0 else NAVG, seg=12, parent=gt2)
HS.append(('Стреловидное крыло', WS[1].pt(3.0, 0.35, 1), 'Крыло со стреловидностью 45° и небольшим отрицательным поперечным V. Внутри — два лонжерона, нервюры и стрингеры; на задней кромке закрылки и элероны с триммером, сверху аэродинамический гребень.'))
HS.append(('Подкрыльевые опоры', (-9.9, 5.48, 0.6), 'На концах крыла — обтекатели с подкрыльевыми опорами. Они не дают самолёту на велосипедном шасси завалиться на крыло и убираются в эти обтекатели.'))

# ---------------------------------------------------------------- двигатели РД-5А
g_eng = group('08 • Двигатели РД-5А', (0, 0, -1.5))
RC = 0.33
for sg, nm in ((1, 'левый'), (-1, 'правый')):
    ge = group(f'Двигатель РД-5А {nm}', (0, sg * 0.6, 0), g_eng)
    ax = (sg * YE, ZE); axf = lambda s, ax=ax: ax
    w0 = 0.0 if sg > 0 else PI                    # окно в корпусе — с наружной стороны
    WA, WB = w0 - 0.95, w0 + 0.95
    gc = group('Компрессор', (0.35, 0, 0), ge)
    revolve('Кок с турбостартёром', [(4.98, 0.004), (5.02, 0.07), (5.10, 0.12), (5.20, 0.145), (5.26, 0.15)], ax, ENG, seg=32, parent=gc, cap0=True)
    revolve('Входной корпус', [(5.04, RC), (5.26, RC)], ax, ENG, seg=48, parent=gc)
    blades('Входной направляющий аппарат', 5.16, ax, 0.145, RC - 0.004, 24, 0.07, 0.15, ENG, parent=gc)
    shell('Корпус компрессора (с вырезом)', [(5.26, RC), (5.9, RC - 0.01), (6.5, RC - 0.025)], ax, ENG, WB, WA + 2 * PI, seg=44, parent=gc)
    for s in (5.26, 5.6, 5.95, 6.25, 6.5):
        revolve('Фланец корпуса', [(s - 0.012, RC + 0.012), (s + 0.012, RC + 0.012)], ax, STL, seg=48, parent=gc)
    for a in (WA, WB):
        tube('Окантовка выреза', [(-5.26, ax[0] + RC * math.cos(a), ZE + RC * math.sin(a)), (-6.5, ax[0] + (RC - 0.025) * math.cos(a), ZE + (RC - 0.025) * math.sin(a))], 0.008, STL, seg=6, parent=gc)
    revolve('Барабан ротора', [(5.26, 0.15), (5.6, 0.16), (6.1, 0.18), (6.52, 0.20)], ax, STL, seg=36, parent=gc)
    for k in range(8):
        s = 5.32 + k * 0.145
        rt = RC - 0.008 - 0.003 * k
        blades(f'Рабочие лопатки {k+1}-й ступени', s, ax, 0.152 + 0.006 * k, rt, 28, 0.055, 0.65, BLADE, parent=gc)
        blades(f'Направляющий аппарат {k+1}-й ступени', s + 0.07, ax, 0.156 + 0.006 * k, rt + 0.004, 34, 0.045, -0.45, ENG, parent=gc, phase=0.05)
    gk = group('Камера сгорания', (0, 0, 0), ge)
    revolve('Диффузор', [(6.5, RC - 0.025), (6.58, 0.33), (6.66, 0.37)], ax, ENG, seg=48, parent=gk)
    shell('Корпус камеры сгорания (с вырезом)', [(6.66, 0.37), (7.05, 0.38), (7.48, 0.37)], ax, ENG, WB, WA + 2 * PI, seg=44, parent=gk)
    revolve('Внутренний кожух вала', [(6.6, 0.15), (7.5, 0.15)], ax, STL, seg=28, parent=gk)
    for k in range(10):
        a = 2 * PI * k / 10 + PI / 10; cy, cz = ax[0] + 0.265 * math.cos(a), ZE + 0.265 * math.sin(a)
        revolve('Жаровая труба', [(6.68, 0.03), (6.74, 0.07), (6.85, 0.085), (7.35, 0.085), (7.47, 0.06)], (cy, cz), HOT, seg=14, parent=gk, cap0=True, n=12)
        cyl('Форсунка', (-6.62, cy, cz), (-6.70, cy, cz), 0.012, STL, seg=8, parent=gk)
        b2 = 2 * PI * (k + 0.5) / 10 + PI / 10
        cyl('Патрубок переброса пламени', (-6.95, ax[0] + 0.265 * math.cos(a + 0.2), ZE + 0.265 * math.sin(a + 0.2)), (-6.95, ax[0] + 0.265 * math.cos(a + 0.43), ZE + 0.265 * math.sin(a + 0.43)), 0.012, HOT, seg=6, parent=gk)
    tube('Топливный коллектор', [(-6.62, ax[0] + 0.39 * math.cos(a), ZE + 0.39 * math.sin(a)) for a in np.linspace(0, 2 * PI, 40, endpoint=False)], 0.011, PIPE, seg=8, parent=gk, closed=True)
    for k in range(10):
        a = 2 * PI * k / 10 + PI / 10
        cyl('Подвод топлива к форсунке', (-6.62, ax[0] + 0.39 * math.cos(a), ZE + 0.39 * math.sin(a)), (-6.62, ax[0] + 0.28 * math.cos(a), ZE + 0.28 * math.sin(a)), 0.006, PIPE, seg=6, parent=gk)
    gt = group('Турбина и сопло', (-0.45, 0, 0), ge)
    revolve('Корпус турбины', [(7.48, 0.37), (7.55, 0.36), (7.80, 0.345)], ax, STL, seg=48, parent=gt)
    for k, s in enumerate((7.58, 7.70)):
        blades(f'Сопловой аппарат {k+1}-й ступени турбины', s - 0.03, ax, 0.18, 0.335, 36, 0.035, -0.7, HOT, parent=gt)
        cyl(f'Диск {k+1}-й ступени турбины', (-s, *ax), (-s - 0.03, *ax), 0.19, STL, seg=32, parent=gt)
        blades(f'Рабочие лопатки {k+1}-й ступени турбины', s + 0.015, ax, 0.19, 0.33, 54, 0.03, 0.75, HOT, parent=gt)
    revolve('Реактивное сопло', [(7.80, 0.335), (8.3, 0.32), (8.9, 0.285), (9.32, 0.252)], ax, HOT, seg=48, parent=gt)
    revolve('Срез сопла', [(9.30, 0.258), (9.34, 0.258)], ax, STL, seg=48, parent=gt)
    revolve('Конус затурбинный', [(7.80, 0.19), (8.1, 0.18), (8.5, 0.13), (8.85, 0.05), (8.95, 0.01)], ax, ENG, seg=32, parent=gt, cap1=True)
    for k in range(4):
        a = PI / 4 + k * PI / 2
        plate('Стойка затурбинного конуса', [(-7.85, ax[0] + 0.18 * math.cos(a), ZE + 0.18 * math.sin(a)), (-7.85, ax[0] + 0.33 * math.cos(a), ZE + 0.33 * math.sin(a)),
                                              (-8.05, ax[0] + 0.325 * math.cos(a), ZE + 0.325 * math.sin(a)), (-8.05, ax[0] + 0.175 * math.cos(a), ZE + 0.175 * math.sin(a))], 0.012, STL,
              normal=(0, -math.sin(a), math.cos(a)), parent=gt)
    # агрегаты: коробка приводов снизу, насосы, генератор, маслобак
    ga = group('Агрегаты двигателя', (0, 0, -0.35), ge)
    zb_ = ZE - RC
    box('Коробка приводов', (-5.55, ax[0], zb_ - 0.06), (0.42, 0.22, 0.11), ENG, parent=ga)
    cyl('Топливный насос', (-5.40, ax[0] + 0.14, zb_ - 0.03), (-5.65, ax[0] + 0.14, zb_ - 0.03), 0.05, STL, seg=14, parent=ga)
    cyl('Генератор', (-5.45, ax[0] - 0.15, zb_ - 0.02), (-5.85, ax[0] - 0.15, zb_ - 0.02), 0.065, ENG, seg=16, parent=ga)
    cyl('Масляный насос', (-5.75, ax[0] + 0.05, zb_ - 0.10), (-5.9, ax[0] + 0.05, zb_ - 0.10), 0.035, STL, seg=12, parent=ga)
    revolve('Масляный бак', [(5.85, 0.02), (5.9, 0.07), (6.25, 0.075), (6.32, 0.02)], (ax[0] - sg * 0.18, zb_ + 0.02), STL, seg=16, parent=ga, cap0=True, cap1=True)
    box('Регулятор подачи топлива', (-6.1, ax[0] + 0.16, zb_ + 0.03), (0.2, 0.09, 0.09), EQ, parent=ga)
    tube('Топливопровод к коллектору', [(-5.65, ax[0] + 0.14, zb_ - 0.03), (-6.1, ax[0] + 0.2, zb_ + 0.0), (-6.5, ax[0] + 0.26, ZE - 0.32), (-6.62, ax[0] + 0.30, ZE - 0.26)], 0.01, PIPE, seg=8, parent=ga, n=16)
    tube('Маслопровод', [(-6.1, ax[0] - sg * 0.18, zb_ + 0.0), (-5.8, ax[0] - sg * 0.1, zb_ - 0.06), (-5.6, ax[0] - 0.05, zb_ - 0.08)], 0.008, PIPE, seg=6, parent=ga, n=10)
    for s in (5.4, 7.5):
        cyl('Узел подвески двигателя', (-s, ax[0], ZE + 0.36), (-s, ax[0], wz(YE) - 0.10), 0.025, STL, seg=10, parent=ge)
        cyl('Подкос подвески', (-s, ax[0], ZE + 0.36), (-s - 0.35, ax[0] + 0.15, wz(YE) - 0.10), 0.018, STL, seg=8, parent=ge)
HS.append(('Двигатели РД-5А', (-6.9, YE + 0.48, ZE + 0.1), 'Два турбореактивных двигателя РД-5А конструкции А. А. Микулина в гондолах под крылом. У каждого многоступенчатый осевой компрессор, камера сгорания с жаровыми трубами, турбина и реактивное сопло; снизу — коробка приводов с агрегатами.'))

# ---------------------------------------------------------------- оперение
g_emp = group('07 • Оперение', (-2.4, 0, 1.1))
def fin_le(z): return 8.75 + (z - 2.62) / 0.324
def fin_te(z): return 14.5 + 0.652 * (z - 2.2)
FIN = [(z, fin_le(z), fin_te(z) - fin_le(z), 0, t) for z, t in ((2.0, 0.030), (3.34, 0.042), (4.45, 0.06))] + [(4.55, 14.62, 16.03 - 14.62, 0, 0.06)]
F = Surf(FIN, vertical=True)
def rud_x(u):
    le, c, _, _ = F.st(u); return (13.75 + (u - 2.3) * 0.72 - le) / c
gk = group('Каркас киля', (0, 0, 0.45), g_emp)
spar_var(F, 'Передний лонжерон киля', lambda u: 0.35 if u > 3.0 else 0.35 + (3.0 - u) * 0.18, 2.1, 4.45, STL, parent=gk)
spar_var(F, 'Задний лонжерон киля', lambda u: rud_x(u) - 0.03, 2.1, 4.45, STL, parent=gk)
tube('Носовой пояс киля', [F.pt(u, 0.004, 1, 0.0) for u in np.linspace(2.62, 4.5, 14)], 0.009, FR, seg=8, parent=gk)
for u in np.arange(2.35, 4.5, 0.2):
    F.rib('Нервюра киля', float(u), 0.02 if u > 2.7 else 0.12, rud_x(u) - 0.035, FR, parent=gk)
gr = group('Руль направления', (-0.35, 0, 0), g_emp)
solid_var(F, 'Руль направления', 2.32, 3.0, rud_x, 0.995, SKIN[2], parent=gr)
solid_var(F, 'Руль направления', 3.0, 3.6, rud_x, 0.92, SKIN[2], parent=gr)
solid_var(F, 'Триммер руля направления', 3.01, 3.59, lambda u: 0.925, 0.995, DOOR, parent=gr, nx=6)
solid_var(F, 'Руль направления', 3.6, 4.45, rud_x, 0.995, SKIN[2], parent=gr)
for u in (2.5, 3.2, 4.0):
    p = np.array(F.pt(u, rud_x(u), 1)); cyl('Узел навески руля', (p[0], 0.03, p[2]), (p[0] - 0.08, 0.03, p[2]), 0.012, STL, seg=8, parent=gr)
ZS = 3.34
gst = group('Стабилизатор и рули высоты', (0, 0, 0.7), g_emp)
STAB = [(0.05, 12.65, 1.90, ZS, 0.07), (2.20, 14.88, 0.68, ZS, 0.06), (2.25, 14.95, 0.55, ZS, 0.055)]
TS = {}
for side in (1, -1):
    S = Surf(STAB, side=side); TS[side] = S
    gsk = group('Каркас стабилизатора', (0, 0, 0), gst)
    S.spar('Передний лонжерон стабилизатора', 0.22, 0.05, 2.2, STL, parent=gsk)
    S.spar('Задний лонжерон стабилизатора', 0.66, 0.05, 2.15, FR, parent=gsk)
    tube('Носовой пояс стабилизатора', [S.pt(u, 0.004, 1, 0.0) for u in np.linspace(0.05, 2.2, 12)], 0.008, FR, seg=8, parent=gsk)
    for u in np.arange(0.2, 2.2, 0.22): S.rib('Нервюра стабилизатора', float(u), 0.03, 0.67, FR, parent=gsk)
    S.solid('Руль высоты', 0.12, 0.5, 0.69, 0.995, SKIN[2], parent=gst)
    S.solid('Руль высоты', 0.5, 1.1, 0.69, 0.90, SKIN[2], parent=gst)
    S.solid('Триммер руля высоты', 0.51, 1.09, 0.905, 0.995, DOOR, parent=gst, nx=6)
    S.solid('Руль высоты', 1.1, 2.17, 0.69, 0.995, SKIN[2], parent=gst)
    for u in (0.3, 1.0, 1.8):
        p = np.array(S.pt(u, 0.68, 1)); cyl('Узел навески руля высоты', (p[0], p[1], ZS), (p[0] - 0.07, p[1], ZS), 0.012, STL, seg=8, parent=gst)
revolve('Обтекатель стыка стабилизатора', [(12.55, 0.005), (12.9, 0.10), (13.5, 0.14), (14.9, 0.13), (15.5, 0.06), (15.75, 0.01)], (0, ZS), SKIN[0], seg=24, parent=g_emp)
cyl('Штыревая антенна', (-15.72, 0, ZS), (-16.2, 0, ZS), 0.008, STL, seg=6, parent=g_emp)
revolve('Хвостовой огонь', [(15.18, 0.07), (15.26, 0.06), (15.32, 0.0)], (0, B.sec(15.2)[2]), WHT, seg=16, parent=g_emp)
HS.append(('Оперение', F.pt(3.9, 0.45, 1), 'Стреловидный киль с длинным форкилем. Стабилизатор стоит на середине высоты киля, вдали от крыла. На руле направления и рулях высоты — триммеры.'))

# ---------------------------------------------------------------- шасси велосипедного типа
g_gear = group('10 • Шасси', (0, 0, -1.4))
gn = group('Передняя опора', (0.7, 0, 0), g_gear)
SN = 2.32; RN = 0.31
cyl('Цилиндр амортизатора передней опоры', (-2.12, 0, 1.45), (-2.20, 0, 0.80), 0.055, GEAR, seg=16, parent=gn)
cyl('Шток амортизатора', (-2.20, 0, 0.82), (-2.23, 0, 0.56), 0.036, CHROME, seg=14, parent=gn)
box('Траверса вилки', (-2.24, 0, 0.55), (0.09, 0.30, 0.05), GEAR, parent=gn)
for sg in (1, -1):
    cyl('Вилка', (-2.24, sg * 0.125, 0.55), (-SN, sg * 0.125, RN), 0.022, GEAR, seg=10, parent=gn)
cyl('Ось колеса', (-SN, 0.14, RN), (-SN, -0.14, RN), 0.024, STL, seg=10, parent=gn)
wheel('Колесо передней опоры', (-SN, 0, RN), RN, 0.17, TYRE, HUB, parent=gn)
cyl('Шлиц-шарнир', (-2.17, 0, 0.78), (-2.06, 0, 0.68), 0.012, STL, seg=6, parent=gn); cyl('Шлиц-шарнир', (-2.06, 0, 0.68), (-2.21, 0, 0.58), 0.012, STL, seg=6, parent=gn)
cyl('Складывающийся подкос', (-2.17, 0, 1.05), (-2.55, 0, 1.18), 0.024, GEAR, seg=10, parent=gn)
cyl('Складывающийся подкос', (-2.55, 0, 1.18), (-2.92, 0, 1.40), 0.024, GEAR, seg=10, parent=gn)
cyl('Цилиндр уборки', (-2.15, 0.06, 1.25), (-2.85, 0.06, 1.48), 0.02, STL, seg=10, parent=gn)
boxes('Ниша передней опоры', [((-2.47, 0.20, 1.25), (1.05, 0.01, 0.40)), ((-2.47, -0.20, 1.25), (1.05, 0.01, 0.40)), ((-2.47, 0, 1.45), (1.05, 0.40, 0.01))], CAB, parent=gn)
for sg in (1, -1):
    gd = group('Створка передней опоры', (0, sg * 0.15, 0), gn)
    plate('Створка передней опоры', [(-1.98, sg * 0.20, 1.0), (-2.95, sg * 0.20, 0.99), (-2.93, sg * 0.26, 0.70), (-2.0, sg * 0.26, 0.71)], 0.012, SKIN[1], normal=(0, 1, -0.2 * sg), parent=gd)
    for s in (2.15, 2.75): cyl('Петля створки', (-s, sg * 0.20, 1.0), (-s - 0.06, sg * 0.20, 1.0), 0.012, STL, seg=8, parent=gd)
HS_N = (-2.3, 0.35, 0.6)
gm = group('Основная опора', (-0.7, 0, 0), g_gear)
SG = 7.92; RW = 0.47
cyl('Узел навески стойки', (-7.62, 0.22, 1.58), (-7.62, -0.22, 1.58), 0.045, STL, seg=12, parent=gm)
cyl('Цилиндр амортизатора', (-7.66, 0, 1.58), (-7.84, 0, 0.92), 0.075, GEAR, seg=20, parent=gm)
cyl('Шток амортизатора', (-7.84, 0, 0.95), (-7.90, 0, 0.62), 0.05, CHROME, seg=16, parent=gm)
box('Букса оси', (-SG, 0, 0.56), (0.16, 0.16, 0.14), GEAR, parent=gm)
cyl('Ось колёс', (-SG, 0.44, RW), (-SG, -0.44, RW), 0.04, STL, seg=12, parent=gm)
cyl('Подвеска оси', (-7.90, 0, 0.60), (-SG, 0, RW), 0.05, GEAR, seg=12, parent=gm)
for yy in (0.29, -0.29):
    wheel('Колесо основной опоры', (-SG, yy, RW), RW, 0.20, TYRE, HUB, parent=gm)
    cyl('Тормозной барабан', (-SG, yy - math.copysign(0.10, yy), RW), (-SG, yy - math.copysign(0.13, yy), RW), 0.25, STL, seg=24, parent=gm)
cyl('Шлиц-шарнир', (-7.78, 0.09, 0.92), (-7.66, 0.09, 0.78), 0.014, STL, seg=6, parent=gm); cyl('Шлиц-шарнир', (-7.66, 0.09, 0.78), (-7.88, 0.09, 0.64), 0.014, STL, seg=6, parent=gm)
cyl('Подкос', (-7.80, 0, 1.15), (-8.30, 0, 1.30), 0.032, GEAR, seg=12, parent=gm)
cyl('Подкос', (-8.30, 0, 1.30), (-8.72, 0, 1.52), 0.032, GEAR, seg=12, parent=gm)
cyl('Цилиндр уборки', (-7.75, 0.08, 1.35), (-8.6, 0.08, 1.62), 0.028, STL, seg=12, parent=gm)
boxes('Ниша основной опоры', [((-(WELLM[0] + WELLM[1]) / 2, 0.46, 1.25), (WELLM[1] - WELLM[0], 0.01, 0.62)), ((-(WELLM[0] + WELLM[1]) / 2, -0.46, 1.25), (WELLM[1] - WELLM[0], 0.01, 0.62)),
                              ((-(WELLM[0] + WELLM[1]) / 2, 0, 1.56), (WELLM[1] - WELLM[0], 0.92, 0.01)), ((-WELLM[0], 0, 1.25), (0.01, 0.92, 0.62)), ((-WELLM[1], 0, 1.25), (0.01, 0.92, 0.62))], CAB, parent=gm)
for sg in (1, -1):
    gd = group('Створка основной опоры', (0, sg * 0.2, 0), gm)
    plate('Створка основной опоры', [(-WELLM[0] + 0.05, sg * 0.46, 0.94), (-WELLM[1] + 0.05, sg * 0.46, 0.93), (-WELLM[1] + 0.07, sg * 0.52, 0.60), (-WELLM[0] + 0.03, sg * 0.52, 0.62)], 0.012, DOOR,
          normal=(0, 1, -0.2 * sg), parent=gd)
    for s in (7.4, 8.0, 8.55): cyl('Петля створки', (-s, sg * 0.46, 0.94), (-s - 0.06, sg * 0.46, 0.94), 0.012, STL, seg=8, parent=gd)
    cyl('Тяга створки', (-7.95, sg * 0.47, 0.80), (-7.95, sg * 0.30, 1.30), 0.01, STL, seg=6, parent=gd)
HS.append(('Велосипедное шасси', (-SG, 0.40, RW), 'Велосипедное шасси: передняя опора и основная опора со спаренными колёсами стоят по оси фюзеляжа и убираются в ниши со створками. На стойках — масляно-воздушные амортизаторы, подкосы и цилиндры уборки.'))

# ---------------------------------------------------------------- пушки Н-37
g_gun = group('11 • Пушки Н-37', (0.9, 0, -1.0))
for sg in (1, -1):
    gN = group('Пушка Н-37 ' + ('левая' if sg > 0 else 'правая'), (0, sg * 0.35, 0), g_gun)
    yg = sg * 0.44; zg = 1.02
    cyl('Ствол Н-37', (-3.45, yg, zg), (-2.42, yg, zg), 0.04, GUN, seg=16, parent=gN)
    cyl('Кожух ствола', (-3.45, yg, zg), (-3.05, yg, zg), 0.055, GUN, seg=16, parent=gN)
    revolve('Дульный тормоз', [(2.30, 0.05), (2.33, 0.062), (2.44, 0.062), (2.46, 0.05)], (yg, zg), GUN, seg=16, parent=gN, cap0=True)
    box('Ствольная коробка Н-37', (-3.95, yg, zg + 0.01), (1.0, 0.17, 0.20), GUN, parent=gN)
    cyl('Возвратная пружина', (-3.45, yg, zg + 0.09), (-3.80, yg, zg + 0.09), 0.035, STL, seg=12, parent=gN)
    box('Приёмник ленты', (-3.95, yg - sg * 0.02, zg + 0.14), (0.24, 0.22, 0.08), GUN, parent=gN)
    boxes('Лафет Н-37', [((-3.6, yg, zg - 0.13), (0.08, 0.26, 0.04)), ((-4.35, yg, zg - 0.13), (0.08, 0.26, 0.04))], STL, parent=gN)
    box('Патронный ящик Н-37', (-4.95, sg * 0.30, 1.30), (0.80, 0.36, 0.40), AMMO, parent=gN)
    tube('Звеньепровод Н-37', bez((-4.6, sg * 0.30, 1.50), (-4.15, sg * 0.36, 1.45), (-4.0, yg - sg * 0.03, zg + 0.18), 12), 0.045, AMMO, seg=10, parent=gN)
    for k in range(7):
        cyl('Снаряд 37 мм', (-4.68 - k * 0.06, sg * 0.30 - 0.15, 1.52), (-4.68 - k * 0.06, sg * 0.30 + 0.15, 1.52), 0.022, BRASS, seg=10, parent=gN)
    tube('Отвод звеньев и гильз', [(-4.1, yg, zg - 0.10), (-4.2, yg, zg - 0.18), (-4.25, yg, 1.10)], 0.04, AMMO, seg=10, parent=gN)
HS.append(('Пушки Н-37', (-3.2, 0.47, 0.865), 'Две пушки Н-37 калибра 37 мм стоят в нижней части фюзеляжа под кабиной, стволы выходят вперёд в обтекателях. Снаряды подаются лентами из патронных ящиков по звеньепроводам.'))

# ---------------------------------------------------------------- обшивка
g_skin = group('12 • Обшивка', (0, 0, 0)); g_cut = group('13 • Обшивка разреза', (0, 0, 0))
BANDS = [(RAD, 2.0), (2.0, COCK[0]), (COCK[0], 3.6), (3.6, 4.6), (4.6, COCK[1]), (COCK[1], 6.95), (6.95, 7.95), (7.95, 9.0), (9.0, SPLIT),
         (SPLIT, 11.6), (11.6, 12.6), (12.6, 13.6), (13.6, 14.5), (14.5, SEND)]
def cut_rule(s0, s1, nm): return nm.endswith('левая') and s0 >= RAD - 0.01 and s1 <= 14.51
HATCH = []
for sg in (1, -1):
    for nm, s0, s1, z0, z1 in (('Люк блоков РЛС', 1.45, 2.45, 1.45, 2.15), ('Люк доступа к пушке', 2.85, 3.9, 1.12, 1.40), ('Люк патронного ящика', 4.4, 5.4, 1.12, 1.45),
                               ('Лючок оборудования', 6.1, 6.8, 1.6, 2.1), ('Люк хвостового отсека', 10.9, 11.6, 1.45, 2.05), ('Лючок проводки', 12.8, 13.3, 1.6, 1.9)):
        sm = (s0 + s1) / 2; a, b = sorted((B.th_at(sm, z0, sg), B.th_at(sm, z1, sg)))
        HATCH.append((nm, s0, s1, a, b))
for nm, s0, s1, y in (('Люк топливного бака', 6.2, 7.0, 0.32), ('Люк топливного бака', 7.4, 8.7, 0.32), ('Люк топливного бака', 9.1, 10.2, 0.32)):
    t = B.th_y((s0 + s1) / 2, y); HATCH.append((nm, s0, s1, t, PI - t))
FP = []; k = 0
for (s0, s1) in BANDS:
    for nm, t0, t1 in QUAD:
        pieces = [(t0, t1)]
        if COCK[0] <= s0 + 1e-6 and s1 <= COCK[1] + 1e-6 and nm.startswith('верх'):
            pieces = [(t0, CAB_TH[0])] if t0 == 0 else [(CAB_TH[1], t1)]
        for a0, a1 in pieces:
            k += 1
            p = np.array(B.pt((s0 + s1) / 2, (a0 + a1) / 2)); w, h, zc = B.sec((s0 + s1) / 2)
            v = p - np.array([-(s0 + s1) / 2, 0, zc]); v[0] = 0; v = v / max(np.linalg.norm(v), 1e-6) * 0.45
            if s0 >= SPLIT - 1e-6: v = v + np.array([-1.0, 0, 0])
            name = f'Панель фюзеляжа {k}: {nm} сторона, s {s0:.2f}–{s1:.2f} м'
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and cut_rule(s0, s1, nm): continue
                o = B.patch(name, s0, s1, a0, a1, SKIN[k % 3], parent=root, explode=v, gap=0.006, nt=max(6, int((a1 - a0) * 20) + 2), ns=max(4, int((s1 - s0) / 0.07) + 2))
                FP.append((o, s0, s1, a0, a1, nm, cut))
                for hn, h0, h1, ha, hb in HATCH:
                    for off in (0, -2 * PI, 2 * PI):
                        x0, x1 = max(s0 + 0.01, h0), min(s1 - 0.01, h1); y0, y1 = max(a0 + 0.01, ha + off), min(a1 - 0.01, hb + off)
                        if x1 - x0 > 0.04 and y1 - y0 > 0.03:
                            B.patch(hn, x0, x1, y0, y1, DOOR, inset=-0.0035, ns=4, nt=max(4, int((y1 - y0) * 18) + 2), parent=o)
    # радиопрозрачный обтекатель
for root in (g_skin, g_cut):
    o = B.patch('Радиопрозрачный обтекатель РЛС', 0.004, RAD, 0, 2 * PI, RADOME, parent=root, explode=(1.2, 0, 0), ns=60, nt=72)
    B.ring('Стыковой пояс обтекателя', RAD - 0.01, -0.012, 0.03, STL, seg=72, parent=o)
    revolve('Наконечник обтекателя', [(0.0, 0.0), (0.006, 0.03), (0.02, 0.05)], (0, 1.665), STL, seg=24, parent=o)
# бортовой номер «52» красными цифрами с белой окантовкой
def stroke(P, w, closed=False):
    P = np.array(P, float); n = len(P); L = []; R = []
    for i in range(n):
        a, b = P[max(i - 1, 0)], P[min(i + 1, n - 1)]
        d = b - a; d /= np.linalg.norm(d); nrm = np.array([-d[1], d[0]])
        if 0 < i < n - 1:
            d1 = P[i] - P[i - 1]; d2 = P[i + 1] - P[i]; d1 /= np.linalg.norm(d1); d2 /= np.linalg.norm(d2)
            n1 = np.array([-d1[1], d1[0]]); m = n1 + np.array([-d2[1], d2[0]]); m /= np.linalg.norm(m); nrm = m / max(np.dot(m, n1), 0.5)
        L.append(P[i] + nrm * w / 2); R.append(P[i] - nrm * w / 2)
    return [(R[i], R[i + 1], L[i + 1], L[i]) for i in range(n - 1)]
GLY = {'5': [(0.92, 1.0), (0.14, 1.0), (0.08, 0.56), (0.45, 0.63), (0.80, 0.55), (0.95, 0.32), (0.86, 0.09), (0.52, 0.0), (0.18, 0.04), (0.04, 0.17)],
       '2': [(0.04, 0.78), (0.18, 0.95), (0.50, 1.0), (0.80, 0.94), (0.93, 0.76), (0.86, 0.56), (0.05, 0.0), (0.98, 0.0)]}
def number(txt, side, s0, zc, H, sw, parent):
    W_ = 0.6 * H; x = 0.0; strokes = []
    for ch in txt: strokes.append([(x + fx * W_, fy * H - H / 2) for fx, fy in GLY[ch]]); x += W_ + 0.3 * H
    tw = x - 0.3 * H
    for w, mt, lift in ((sw + 0.05, WHT, 0.005), (sw, RED, 0.010)):
        V = []; Fc = []
        for P in strokes:
            Pd = np.array(P); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pd, axis=0), axis=1))]
            Pd = np.array([np.interp(np.linspace(0, t[-1], 30), t, Pd[:, 0]), np.interp(np.linspace(0, t[-1], 30), t, Pd[:, 1])]).T
            for q in stroke(Pd, w):
                base = len(V)
                for qx, qy in q:
                    sx = s0 + qx if side > 0 else s0 + tw - qx
                    V.append(B.pt(sx, B.th_at(sx, zc + qy, side), -lift))
                Fc.append((base, base + 1, base + 2, base + 3) if side > 0 else (base + 3, base + 2, base + 1, base))
        mesh('Бортовой номер' if mt is RED else 'Окантовка бортового номера', V, Fc, mt, parent=parent, smooth=False)
for o, s0, s1, a0, a1, nm, cut in FP:
    if abs(s0 - RAD) < 0.01 and nm.startswith('верх'):
        number('52', 1 if nm.endswith('левая') else -1, 1.45, 1.92, 0.30, 0.05, o)
# обтекатели пушек (по бокам нижней части фюзеляжа)
for root, cut in ((g_skin, False), (g_cut, True)):
    for sg in (1, -1):
        if cut and sg > 0: continue
        o = revolve('Обтекатель пушки Н-37', [(2.36, 0.07), (2.5, 0.10), (2.9, 0.12), (3.8, 0.12), (4.3, 0.06), (4.5, 0.01)], (sg * 0.47, 1.00), SKIN[1], seg=24, parent=root, explode=(0.3, sg * 0.35, -0.3))
        revolve_raw('Срез обтекателя пушки', torus_prof(2.37, 0.065, 0.012, 0.012, 8), (sg * 0.47, 1.00), STL, seg=24, parent=o, closed=True)
        disc('Амбразура ствола', 2.40, (sg * 0.47, 1.00), 0.062, DARK, parent=o, seg=24, facing=1)
# гондолы двигателей: обечайка, капоты, хвостовая часть; канал воздухозаборника и затемнение сопла
NAC = [(4.30, 0.448), (4.5, 0.458), (5.0, 0.465), (7.6, 0.465), (8.25, 0.43), (8.8, 0.36), (9.32, 0.272)]
def nac_r(s): return float(np.interp(s, [p[0] for p in NAC], [p[1] for p in NAC]))
for root, cut in ((g_skin, False), (g_cut, True)):
    for sg in (1, -1):
        ax = (sg * YE, ZE); left_cut = cut and sg > 0
        a0, a1 = (0.0, 2 * PI) if not left_cut else (PI / 2 + 0.35, 1.5 * PI - 0.35)
        gn_ = group(f'Гондола двигателя {"левая" if sg > 0 else "правая"}', (0, sg * 0.9, -0.5), root)
        lip = [(4.30, 0.352)] + [(4.30 - 0.06 * math.cos(t), 0.40 + 0.048 * math.sin(t)) for t in np.linspace(-PI / 2, PI / 2, 11)] + [(4.30, 0.448)]
        if not left_cut:
            revolve_raw('Обечайка воздухозаборника', lip, ax, SKIN[0], seg=48, parent=gn_)
            revolve('Канал воздухозаборника', [(4.30, 0.352), (4.6, 0.345), (5.02, RC + 0.005)], ax, DARK, seg=40, parent=gn_)
            for s in (4.98,):
                V = [(-s, ax[0] + RC * math.cos(a), ZE + RC * math.sin(a)) for a in np.linspace(0, 2 * PI, 40, endpoint=False)] + [(-s - 0.01, ax[0], ZE)]
                mesh('Входное устройство двигателя (затемнение)', V, [(40, (j + 1) % 40, j) for j in range(40)], DARK, parent=gn_, smooth=False)
        else:
            shell('Обечайка воздухозаборника (половина)', [(4.26, 0.40), (4.30, 0.448)], ax, SKIN[0], a0, a1, seg=24, parent=gn_)
        for nmp, s0, s1, mt in (('Передний капот гондолы', 4.30, 5.7, SKIN[1]), ('Средний капот гондолы', 5.7, 7.6, SKIN[2]), ('Хвостовой капот гондолы', 7.6, 9.32, SKIN[1])):
            prof = [(s, nac_r(s)) for s in np.linspace(s0 + 0.004, s1 - 0.004, max(4, int((s1 - s0) / 0.12) + 2))]
            if not left_cut:
                # верхняя часть под крылом и съёмные половины капота
                shell(nmp + ': верхняя часть', prof, ax, mt, PI / 2 - 0.7, PI / 2 + 0.7, seg=14, parent=gn_, n=len(prof))
                shell(nmp + ': левая створка', prof, ax, mt, PI / 2 + 0.7, 1.5 * PI, seg=26, parent=gn_, n=len(prof))
                shell(nmp + ': правая створка', prof, ax, mt, -PI / 2, PI / 2 - 0.7, seg=26, parent=gn_, n=len(prof))
            else:
                shell(nmp + ' (внутренняя половина)', prof, ax, mt, a0, a1, seg=26, parent=gn_, n=len(prof))
            if s0 > 5.0:
                shell('Шов капота', [(s0 - 0.006, nac_r(s0) + 0.003), (s0 + 0.006, nac_r(s0) + 0.003)], ax, DOOR, a0, a1, seg=48, parent=gn_)
        if not left_cut:
            for a in (PI / 2 + 0.7, PI / 2 - 0.7, 1.5 * PI):
                tube('Замок капота', [(-5.0, ax[0] + 0.468 * math.cos(a), ZE + 0.468 * math.sin(a)), (-7.5, ax[0] + 0.468 * math.cos(a), ZE + 0.468 * math.sin(a))], 0.006, DOOR, seg=6, parent=gn_)
            revolve('Срез сопла гондолы', [(9.28, 0.272), (9.34, 0.262)], ax, STL, seg=48, parent=gn_)
            V = [(-8.95, ax[0] + 0.26 * math.cos(a), ZE + 0.26 * math.sin(a)) for a in np.linspace(0, 2 * PI, 40, endpoint=False)] + [(-8.95, ax[0], ZE)]
            mesh('Затемнение сопла', V, [(40, j, (j + 1) % 40) for j in range(40)], DARK, parent=gn_, smooth=False)
            revolve('Стекатель гондолы к крылу', [(4.9, 0.02), (5.3, 0.07), (7.8, 0.07), (8.3, 0.02)], (ax[0], ZE + 0.44), mt, seg=16, parent=gn_)
for side in (1, -1):
    W = WS[side]; nmS = 'левая' if side > 0 else 'правая'
    for i, (u0, u1) in enumerate([(0.70, 1.76), (1.76, 2.68), (2.68, 3.63), (3.63, 4.5), (4.5, 5.35)]):
        for face in (1, -1):
            fn = 'верхняя' if face > 0 else 'нижняя'
            ex = W.normal((u0 + u1) / 2, 0.4, face) * 0.5 + np.array([0, side * 0.9, 0])
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and side > 0 and face > 0: continue
                title = f'Обшивка крыла: {nmS} консоль, {fn} панель {i+1}'
                p = W.patch(title, u0, u1, 0.0, XA, face, SKIN[(i + (face > 0)) % 3], nx=30, nu=max(3, int((u1 - u0) / 0.12) + 2), parent=root, explode=ex, gap=0.004)
                if i == 4: W.patch(f'Обшивка крыла: {nmS} консоль, законцовка', u1 - 0.004, 5.45, 0.0, 0.985, face, SKIN[0], nx=16, nu=4, parent=p)
                for k2, (t0, t1) in enumerate(((0.80, 1.70), (2.75, 3.55))):
                    if u0 < (t0 + t1) / 2 < u1:
                        if face < 0: W.patch('Люк крыльевого бака', t0 + 0.1, t1 - 0.1, 0.28, 0.55, face, DOOR, nx=6, nu=3, inset=-0.003, parent=p)
                        else: W.patch('Горловина крыльевого бака', (t0 + t1) / 2 - 0.05, (t0 + t1) / 2 + 0.05, 0.40, 0.45, face, DOOR, nx=3, nu=2, inset=-0.003, parent=p)
                if i == 3:
                    red_star('Звезда', np.array(W.pt(4.45, 0.36, face)), W.normal(4.45, 0.36, face), (1, 0, 0), 0.40, p)
for side in (1, -1):
    skin_surface(TS[side], f'Обшивка стабилизатора: {"левая" if side > 0 else "правая"} половина', [(0.05, 1.1), (1.1, 2.2)], 0.69, SKIN, g_skin, g_cut,
                 cut_faces=((1,) if side > 0 else ()), tip=2.25, nx=18)
FINSP = [(2.0, 2.9), (2.9, 3.7), (3.7, 4.45)]
for i, (u0, u1) in enumerate(FINSP):
    for face in (1, -1):
        fn = 'левая' if face > 0 else 'правая'
        for root, cut in ((g_skin, False), (g_cut, True)):
            if cut and face > 0: continue
            V = []; nu = max(3, int((u1 - u0) / 0.1) + 2); nx = 28
            for u in np.linspace(u0 + 0.004, u1 - 0.004, nu):
                for x in cos_space(0.0, rud_x(u) - 0.004, nx): V.append(F.pt(u, x, face))
            p = mesh(f'Обшивка киля, {fn} панель {i+1}', V, grid_faces(nu, nx, flip=(face > 0)), SKIN[(i + (face > 0)) % 3], parent=root, explode=(0, face * 0.5, 0.25))
            if i == 2:
                V = []
                for u in np.linspace(u1 - 0.004, 4.55, 4):
                    for x in cos_space(0.0, 0.985, 16): V.append(F.pt(u, x, face))
                mesh('Обшивка киля, законцовка', V, grid_faces(4, 16, flip=(face > 0)), SKIN[0], parent=p)
            if i == 1:
                red_star('Звезда', np.array(F.pt(3.25, 0.62, face)), np.array((0, face, 0)), (0, 0, 1), 0.36, p)
HS.append(('Обшивка', B.pt(13.0, math.radians(20)), 'Дюралевая обшивка панелями с люками доступа к РЛС, пушкам и бакам. В режиме «Разрез» снят левый борт, верх левой консоли и наружная половина левой гондолы.'))

# ---------------------------------------------------------------- сохранение
def finish2(OUT, base, HS, drop_root, drop_sub, slug):
    mn, mx = bounds(list(bpy.data.objects)); c = (mn + mx) / 2
    print('dims', (mx - mn).round(3))
    for o in bpy.data.objects:
        if o.parent is None:
            o.location.x -= c[0]; o.location.y -= c[1]; o.location.z -= c[2]
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, base + '.blend'))
    export(os.path.join(OUT, base + '-blender.glb'))
    tri = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
    groups = [(o.name, sum(1 for ch in o.children_recursive if ch.type == 'MESH')) for o in sorted(bpy.data.objects, key=lambda o: o.name) if o.parent is None]
    for o in bpy.data.objects:
        if 'explode' in o.keys(): del o['explode']
    def dropped(o):
        r = o
        while True:
            if r.name.split('.')[0] in drop_sub: return True
            if r.parent is None: return r.name in drop_root or r.name.startswith('13 ')
            r = r.parent
    bpy.ops.object.select_all(action='DESELECT')
    ext_tri = 0
    for o in bpy.data.objects:
        if not dropped(o):
            o.select_set(True)
            if o.type == 'MESH': ext_tri += sum(len(p.vertices) - 2 for p in o.data.polygons)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, slug + '.glb'), export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_extras=True)
    hs = []
    for n, p, d in HS:
        q = np.array(p, float) - c
        hs.append([n, f'{q[0]:.2f} {q[2]:.2f} {-q[1]:.2f}', d])
    json.dump({'center': list(map(float, c)), 'size': list(map(float, mx - mn)), 'tris': tri, 'ext_tris': ext_tri, 'groups': groups, 'hotspots': hs},
              open(os.path.join(OUT, slug + '-hs.json'), 'w'), ensure_ascii=False, indent=1)
    print('tris', tri, 'external', ext_tri)

tri_report()
KEEP = ('РЛС «Сокол»', 'Кабина экипажа', 'Фонарь кабины', 'Пушки Н-37', 'Двигатели РД-5А', 'Топливные баки', 'Стреловидное крыло', 'Подкрыльевые опоры',
        'Велосипедное шасси', 'Оперение')
HS = [h for h in HS if h[0] in KEEP]
finish2(OUT, 'yak-25', HS, {'01 • Фюзеляж: носовая и средняя часть', '02 • Хвостовая часть фюзеляжа', '08 • Двигатели РД-5А', '09 • РЛС «Сокол» и топливные баки'},
        {'Лонжероны и нервюры', 'Крыльевые баки', 'Каркас киля', 'Каркас стабилизатора'}, 'yak-25')
