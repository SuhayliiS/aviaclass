# Ту-104: первый советский реактивный пассажирский самолёт ОКБ А. Н. Туполева (первый полёт 17 июня 1955 г.), два ТРД АМ-3 в корне крыла.
# Конструктивная модель со съёмной обшивкой. Обводы сняты с чертежа трёх видов (27,76 px/м): длина ≈38,6 м, размах 34,54 м,
# диаметр фюзеляжа ≈3,5 м. Внутри: шпангоуты, стрингеры, гермошпангоут, пол и багажные отсеки, центроплан с рамами прохода
# двигателей, кабина экипажа (штурман в остеклённом носу, два лётчика, бортинженер, радист), три салона (первый — купе),
# гардероб, буфет и туалеты, два АМ-3 с каналами воздухозаборников, кессонное крыло с механизацией, оперение, шасси с тележками.
# Расстановка шпангоутов, нервюр и агрегатов учебная.
# Запуск: python3 tu104.py -- <папка вывода>
#   tu-104-blender.glb — полная модель; tu-104.glb — внешний вид для страницы самолёта; tu-104-hs.json — аннотации.
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from jetlib import reset, mat, spline
from structlib import *

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/tu104'
os.makedirs(OUT, exist_ok=True)
reset()

# ---------------------------------------------------------------- материалы
WHITE = [mat('Окраска: белый верх', (0.93, 0.93, 0.92), 0.05, 0.30), mat('Окраска: белый верх, лист 2', (0.90, 0.90, 0.89), 0.05, 0.34)]
SKIN = [mat('Обшивка', (0.77, 0.78, 0.80), 0.85, 0.27), mat('Обшивка, лист 2', (0.71, 0.72, 0.74), 0.85, 0.31),
        mat('Обшивка, лист 3', (0.81, 0.81, 0.80), 0.82, 0.25)]
BLUE = mat('Окраска: синяя полоса', (0.025, 0.075, 0.30), 0.1, 0.45)
REDF = mat('Окраска: флаг', (0.74, 0.06, 0.05), 0.05, 0.5)
GOLD = mat('Окраска: звезда, серп и молот', (0.92, 0.74, 0.22), 0.3, 0.4)
DOOR = mat('Лючки', (0.64, 0.65, 0.67), 0.78, 0.42)
SEAM = mat('Окантовка двери', (0.30, 0.31, 0.33), 0.6, 0.5)
FR = mat('Силовой набор (грунт)', (0.46, 0.52, 0.40), 0.15, 0.6)
STL = mat('Сталь', (0.42, 0.43, 0.45), 0.9, 0.35)
BOLT = mat('Болты', (0.55, 0.56, 0.58), 0.9, 0.3)
HOLE = mat('Отверстия облегчения', (0.05, 0.05, 0.05), 0.0, 0.9)
DARK = mat('Канал воздухозаборника', (0.12, 0.12, 0.13), 0.3, 0.7)
DUCT = mat('Воздушный канал', (0.40, 0.43, 0.46), 0.6, 0.45)
ENG = mat('Двигатель', (0.36, 0.35, 0.33), 0.85, 0.42)
ENG2 = mat('Корпус компрессора', (0.55, 0.56, 0.58), 0.9, 0.3)
BLADE = mat('Лопатки', (0.72, 0.72, 0.74), 0.95, 0.22)
HOT = mat('Жаровые трубы', (0.52, 0.42, 0.32), 0.8, 0.45)
HOT2 = mat('Выхлопная труба', (0.40, 0.34, 0.30), 0.85, 0.5)
PIPE = mat('Трубопроводы', (0.66, 0.46, 0.26), 0.85, 0.4)
CAB = mat('Кабина', (0.30, 0.36, 0.34), 0.1, 0.65)
BLK = mat('Приборная доска', (0.06, 0.06, 0.07), 0.1, 0.5)
DIAL = mat('Шкала прибора', (0.85, 0.85, 0.80), 0.0, 0.4)
GL = mat('Остекление', (0.55, 0.68, 0.75), 0.0, 0.05, 0.30)
FRAMEG = mat('Переплёт остекления', (0.34, 0.35, 0.37), 0.7, 0.4)
TYRE = mat('Шина', (0.05, 0.05, 0.05), 0.0, 0.85)
HUB = mat('Колёсный диск', (0.58, 0.59, 0.61), 0.8, 0.35)
GEAR = mat('Стойки шасси', (0.62, 0.63, 0.65), 0.9, 0.28)
CHROME = mat('Шток амортизатора', (0.86, 0.87, 0.89), 1.0, 0.12)
TANK = mat('Топливный бак', (0.45, 0.33, 0.20), 0.0, 0.8)
EQ = mat('Оборудование', (0.25, 0.28, 0.27), 0.3, 0.55)
SEATC = mat('Обивка кресел', (0.42, 0.20, 0.13), 0.0, 0.85)
SEATW = mat('Чехлы подголовников', (0.92, 0.90, 0.84), 0.0, 0.8)
WOOD = mat('Отделка под дерево', (0.45, 0.28, 0.15), 0.1, 0.5)
CARPET = mat('Ковровая дорожка', (0.45, 0.10, 0.10), 0.0, 0.9)
FLOOR = mat('Пол салона', (0.36, 0.31, 0.27), 0.0, 0.8)
WALL = mat('Обшивка салона и перегородки', (0.84, 0.81, 0.72), 0.0, 0.7)
SEAT = mat('Кресла экипажа', (0.24, 0.22, 0.20), 0.3, 0.6)
CUSH = mat('Подушки кресел экипажа', (0.30, 0.22, 0.14), 0.0, 0.8)
BAG = [mat('Багаж', (0.40, 0.28, 0.16), 0.0, 0.8), mat('Багаж, 2', (0.22, 0.25, 0.30), 0.0, 0.8), mat('Багаж, 3', (0.50, 0.44, 0.34), 0.0, 0.8)]
NET = mat('Сетка багажника', (0.25, 0.24, 0.22), 0.2, 0.7)
WIN = mat('Иллюминатор', (0.10, 0.13, 0.17), 0.3, 0.12)
NAVR = mat('Аэронавигационный огонь, красный', (0.8, 0.05, 0.05), 0.0, 0.2, 0.8)
NAVG = mat('Аэронавигационный огонь, зелёный', (0.05, 0.7, 0.2), 0.0, 0.2, 0.8)
RED = REDF; WHT = WHITE[0]
EXT = []
BOXF = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]

# ---------------------------------------------------------------- вспомогательные построители (как в mig15bis.py)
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

def text_on(Bd, txt, side, s0, zc, H, sw, parent, mt, lift=0.008, name='Надпись'):
    """Надпись штрихами на борту тела Bd: s0 — начало (по полёту), zc — середина строки по высоте."""
    x = 0.0; gl = []
    for ch in txt:
        gl.append(GLYPH[ch](x, H)); x += GW.get(ch, 0.62) * H + 0.22 * H
    tw = x - 0.22 * H
    V = []; Fc = []
    for g_ in gl:
        for P, cl in g_:
            Q = [(px, py - H / 2) for px, py in P]; Q2 = []
            for (ax_, ay_), (bx_, by_) in zip(Q[:-1] + ([Q[0]] if cl else []), Q[1:] + ([Q[0]] if cl else [])):
                m_ = max(1, int(math.hypot(bx_ - ax_, by_ - ay_) / 0.06))
                Q2 += [(ax_ + (bx_ - ax_) * t, ay_ + (by_ - ay_) * t) for t in np.linspace(0, 1, m_ + 1)[:-1]]
            if not cl: Q2.append(Q[-1])
            for q in stroke(Q2, sw, cl):
                base = len(V)
                for qx, qy in q:
                    sx = s0 + qx if side > 0 else s0 + tw - qx
                    V.append(Bd.pt(sx, th_at(Bd, sx, zc + qy, side), -lift))
                Fc.append((base, base + 1, base + 2, base + 3))
    return mesh(name, V, Fc, mt, parent=parent, smooth=False)

def stroke(P, w, closed=False):
    Q = [P[0]]
    for q in P[1:]:
        if math.hypot(q[0] - Q[-1][0], q[1] - Q[-1][1]) > 1e-4: Q.append(q)
    P = np.array(Q, float); n = len(P); L = []; R = []
    if closed and np.linalg.norm(P[0] - P[-1]) < 1e-6: P = P[:-1]; n -= 1
    if not closed:
        d0 = P[1] - P[0]; d1 = P[-1] - P[-2]
        P[0] -= d0 / np.linalg.norm(d0) * w * 0.45; P[-1] += d1 / np.linalg.norm(d1) * w * 0.45
    for i in range(n):
        if closed: a, b = P[i - 1], P[(i + 1) % n]
        else: a, b = P[max(i - 1, 0)], P[min(i + 1, n - 1)]
        d = b - a; d /= np.linalg.norm(d); nrm = np.array([-d[1], d[0]])
        if closed or 0 < i < n - 1:
            d1 = P[i] - P[i - 1]; d2 = P[(i + 1) % n] - P[i]; d1 /= np.linalg.norm(d1); d2 /= np.linalg.norm(d2)
            n1 = np.array([-d1[1], d1[0]]); m = n1 + np.array([-d2[1], d2[0]])
            if np.linalg.norm(m) < 1e-6: m = n1
            m /= np.linalg.norm(m); nrm = m / max(np.dot(m, n1), 0.5)
        L.append(P[i] + nrm * w / 2); R.append(P[i] - nrm * w / 2)
    return [(R[i], R[(i + 1) % n], L[(i + 1) % n], L[i]) for i in range(n if closed else n - 1)]

def _arc(cx, cy, rx, ry, a0, a1, n=12):
    return [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
GW = {'-': 0.42, 'Т': 0.62, 'Ф': 0.72}
GLYPH = {
    'А': lambda x, H: [([(x, 0), (x + 0.31 * H, H), (x + 0.62 * H, 0)], False), ([(x + 0.13 * H, 0.36 * H), (x + 0.49 * H, 0.36 * H)], False)],
    'Э': lambda x, H: [(_arc(x + 0.31 * H, 0.5 * H, 0.31 * H, 0.5 * H, 145, -145, 16), False), ([(x + 0.14 * H, 0.5 * H), (x + 0.6 * H, 0.5 * H)], False)],
    'Р': lambda x, H: [([(x, 0), (x, H), (x + 0.36 * H, H)] + _arc(x + 0.36 * H, 0.74 * H, 0.26 * H, 0.26 * H, 90, -90, 10) + [(x, 0.48 * H)], False)],
    'О': lambda x, H: [(_arc(x + 0.31 * H, 0.5 * H, 0.31 * H, 0.5 * H, 0, 360, 22)[:-1], True)],
    'Ф': lambda x, H: [(_arc(x + 0.36 * H, 0.56 * H, 0.36 * H, 0.27 * H, 0, 360, 18)[:-1], True), ([(x + 0.36 * H, 0), (x + 0.36 * H, H)], False)],
    'Л': lambda x, H: [([(x, 0), (x + 0.16 * H, 0.55 * H), (x + 0.2 * H, H), (x + 0.62 * H, H), (x + 0.62 * H, 0)], False)],
    'Т': lambda x, H: [([(x, H), (x + 0.62 * H, H)], False), ([(x + 0.31 * H, H), (x + 0.31 * H, 0)], False)],
    'С': lambda x, H: [(_arc(x + 0.31 * H, 0.5 * H, 0.31 * H, 0.5 * H, 40, 320, 16), False)],
    '-': lambda x, H: [([(x + 0.04 * H, 0.45 * H), (x + 0.38 * H, 0.45 * H)], False)],
    '5': lambda x, H: [([(x + 0.58 * H, H), (x + 0.06 * H, H), (x + 0.03 * H, 0.56 * H)] + _arc(x + 0.30 * H, 0.31 * H, 0.30 * H, 0.31 * H, 115, -140, 12), False)],
    '4': lambda x, H: [([(x + 0.46 * H, 0), (x + 0.46 * H, H), (x, 0.3 * H), (x + 0.62 * H, 0.3 * H)], False)],
    '0': lambda x, H: [(_arc(x + 0.31 * H, 0.5 * H, 0.29 * H, 0.5 * H, 0, 360, 20)[:-1], True)],
}

# ---------------------------------------------------------------- фюзеляж: (s, ширина, верх, низ) по чертежу
RAW = [(0.00, 0.10, 4.00, 3.88), (0.15, 0.55, 4.22, 3.62), (0.40, 0.94, 4.40, 3.40), (0.70, 1.30, 4.56, 3.22), (1.00, 1.66, 4.72, 3.06),
       (1.50, 2.15, 4.92, 2.86), (2.00, 2.53, 5.07, 2.68), (2.50, 2.88, 5.28, 2.55), (3.00, 3.13, 5.47, 2.44), (3.50, 3.33, 5.60, 2.34),
       (4.00, 3.45, 5.66, 2.26), (4.60, 3.50, 5.67, 2.20), (5.20, 3.50, 5.67, 2.18), (15.0, 3.50, 5.67, 2.18), (26.0, 3.50, 5.67, 2.19),
       (26.6, 3.47, 5.67, 2.24), (27.5, 3.39, 5.65, 2.32), (28.5, 3.25, 5.58, 2.41), (29.5, 3.02, 5.48, 2.49), (30.5, 2.78, 5.35, 2.57),
       (31.5, 2.52, 5.15, 2.71), (32.6, 2.22, 4.84, 2.93), (33.8, 1.85, 4.56, 3.12), (35.0, 1.42, 4.34, 3.30), (36.0, 1.10, 4.22, 3.45),
       (37.0, 0.77, 4.12, 3.58), (37.8, 0.49, 4.05, 3.72), (38.3, 0.27, 4.00, 3.84), (38.62, 0.06, 3.96, 3.92)]
B = Body([(s, w, t - b, (t + b) / 2) for s, w, t, b in RAW], p=2.03, n=500)
LEN = 38.62
ZC = B.sec(15)[2]; ZFL = 3.55; ZCK = 3.86          # центр сечения, пол салона, пол кабины лётчиков
SPLIT = 32.2; PB = 31.85                         # технологический разъём хвостовой части; задний гермошпангоут
def half_w(s, z):
    w, h, zc = B.sec(s); a, b = w / 2, h / 2; p = B.p
    v = 1 - abs((z - zc) / b) ** p
    return a * max(v, 0.0) ** (1 / p)

# ---------------------------------------------------------------- 01/02: силовой набор фюзеляжа
g_fus = group('01 • Фюзеляж: носовая и средняя часть', (2.5, 0, 2.6))
g_tail = group('02 • Хвостовая часть фюзеляжа', (-7.0, 0, 2.2))
f1 = group('Шпангоуты носовой и средней части', (0, 0, 1.2), g_fus); f2 = group('Стрингеры фюзеляжа', (0, 0, -1.0), g_fus)
f3 = group('Шпангоуты хвостовой части', (0, 0, 0.8), g_tail); f4 = group('Стрингеры хвостовой части', (0, 0, -0.7), g_tail)
STRONG_AT = {1.15: 'Шпангоут остекления штурмана', 2.12: 'Шпангоут козырька фонаря', 2.75: 'Шпангоут ниши передней опоры', 4.25: 'Шпангоут кабины экипажа',
             5.30: 'Шпангоут входной двери', 12.55: 'Силовой шпангоут переднего лонжерона центроплана', 16.05: 'Силовой шпангоут заднего лонжерона центроплана',
             19.0: 'Силовой шпангоут', SPLIT: 'Стыковой шпангоут хвостовой части', 33.3: 'Силовой шпангоут киля и стабилизатора',
             35.4: 'Силовой шпангоут заднего лонжерона стабилизатора'}
FR_S = []
s = 0.55
while s < 38.1:
    if all(abs(s - a) > 0.24 for a in STRONG_AT) and abs(s - PB) > 0.24: FR_S.append(round(s, 3))
    s += 0.5
for i, s in enumerate(sorted(FR_S + list(STRONG_AT))):
    strong = s in STRONG_AT
    par = f3 if s > SPLIT + 0.01 else f1
    nm = STRONG_AT.get(s, f'Шпангоут {i + 1}')
    sg = 44 if B.sec(s)[0] > 2.0 else 32
    B.ring(nm, s, 0.15 if strong else 0.085, 0.05 if strong else 0.025, FR if not strong else STL, seg=sg, parent=par)
STR_TH = [2 * PI * k / 30 + PI / 60 for k in range(30)]
for th in STR_TH:
    B.stringer('Стрингер', th, 0.6, SPLIT - 0.03, FR, parent=f2, h=0.045, b=0.022, ns=26)
    B.stringer('Стрингер', th, SPLIT + 0.03, 37.9, FR, parent=f4, h=0.035, b=0.018, ns=8)
# задний гермошпангоут — сферическое днище
gpb = group('Задний гермошпангоут', (-0.8, 0, 0), g_fus)
w, h, zc = B.sec(PB); V = []; F = []; nr, na = 7, 36
for i in range(nr + 1):
    r = i / nr
    for j in range(na):
        a = 2 * PI * j / na
        V.append((-(PB - 0.55 * (1 - r * r)), (w / 2 - 0.05) * r * math.cos(a), zc + (h / 2 - 0.05) * r * math.sin(a)))
for i in range(nr):
    for j in range(na):
        a = i * na + j; b = i * na + (j + 1) % na; F.append((a, b, b + na, a + na))
mesh('Сферическое днище гермошпангоута', V, F, WALL, parent=gpb)
B.ring('Опорное кольцо гермошпангоута', PB, 0.16, 0.06, STL, seg=48, parent=gpb)
for k in range(12):
    a = 2 * PI * k / 12
    tube('Радиальная стойка днища', [(-PB, 0.15 * math.cos(a), zc + 0.15 * math.sin(a)), (-(PB - 0.32), (w / 2 - 0.25) * 0.55 * math.cos(a), zc + (h / 2 - 0.25) * 0.55 * math.sin(a)),
                                     (-PB, (w / 2 - 0.12) * math.cos(a), zc + (h / 2 - 0.12) * math.sin(a))], 0.025, STL, seg=6, parent=gpb)
# пол салона и балки
gfl = group('Пол и балки пола', (0, 0, -1.4), g_fus)
fl = []
for s in sorted(FR_S + list(STRONG_AT)):
    if 4.25 <= s <= PB:
        hw = half_w(s, ZFL - 0.08) - 0.03
        fl.append(((-s, 0, ZFL - 0.09), (0.045, 2 * hw, 0.15)))
boxes('Поперечные балки пола', fl, FR, parent=gfl)
for sg in (1, -1):
    tube('Тяги управления рулями', [(-2.9, sg * 0.22, 3.30), (-4.4, sg * 1.05, 3.30), (-28.4, sg * 1.05, 3.30), (-29.0, sg * 0.12, 3.05)], 0.016, STL, seg=5, parent=gfl)
    cyls('Направляющие ролики тяг', [((-s, sg * 0.97, 3.30), (-s, sg * 1.13, 3.30), 0.04) for s in np.arange(6.0, 28.0, 2.5)], STL, seg=8, parent=gfl)
boxes('Продольные балки и рельсы кресел', [((-18.05, yy, ZFL - 0.03), (27.6, 0.05, 0.05)) for yy in (-1.25, -0.6, 0.6, 1.25)] +
      [((-18.05, yy, ZFL + 0.025), (27.6, 0.03, 0.02)) for yy in (-1.05, -0.3, 0.3, 1.05)], STL, parent=gfl)

def bulkhead(name, s, yd, zd, mt, parent, z0=ZFL, inset=0.06):
    """Поперечная перегородка по сечению фюзеляжа от уровня пола z0 с дверным проёмом шириной 2·yd и высотой zd (yd=0 — глухая)."""
    zt = B.sec(s)[2] + B.sec(s)[1] / 2 - inset
    zs = list(np.linspace(z0, zt - 0.01, 14))
    for sg in (1, -1):
        pts = [(-s, sg * yd, z0)] + [(-s, sg * max(half_w(s, z) - inset, yd + 0.02), z) for z in zs] + [(-s, 0, zt)]
        if yd > 0: pts += [(-s, 0, z0 + zd), (-s, sg * yd, z0 + zd)]
        else: pts += [(-s, 0, z0)]
        plate(name, pts, 0.04, mt, normal=(1, 0, 0), parent=parent)

def dials(name, items, parent, r=0.035):
    """Циферблаты приборов: items=[(центр, нормаль)]."""
    cs = []
    for c, n in items:
        c = np.array(c, float); n = np.array(n, float); n /= np.linalg.norm(n)
        cs.append((tuple(c - n * 0.004), tuple(c + n * 0.012), r))
    return cyls(name, cs, DIAL, seg=10, parent=parent)

def panel_dials(c, n, right, up, nx, ny, dx, dy):
    c = np.array(c, float); right = np.array(right, float); up = np.array(up, float)
    return [(tuple(c + right * (i - (nx - 1) / 2) * dx + up * (j - (ny - 1) / 2) * dy), n) for i in range(nx) for j in range(ny)]

def crew_seat(nm, s, y, z, parent, face=(1, 0), back=0.75):
    """Кресло экипажа: face — направление взгляда в плоскости (по -s: (1,0) вперёд, (0,1) влево, (0,-1) вправо)."""
    fx, fy = face; d = np.array([fx, fy, 0.0]); side = np.array([-fy, fx, 0.0]); c = np.array([-s, y, z])
    obox(nm + ': сиденье', c + np.array([0, 0, 0.42]), d, side, (0.50, 0.50, 0.10), SEAT, parent=parent)
    obox(nm + ': подушка', c + np.array([0, 0, 0.49]), d, side, (0.46, 0.46, 0.06), CUSH, parent=parent)
    obox(nm + ': спинка', c - d * 0.25 + np.array([0, 0, 0.47 + back / 2]), d + np.array([0, 0, 0.18]), side, (0.08, 0.48, back), SEAT, parent=parent)
    obox(nm + ': подушка спинки', c - d * 0.20 + np.array([0, 0, 0.50 + back / 2]), d + np.array([0, 0, 0.18]), side, (0.05, 0.42, back - 0.12), CUSH, parent=parent)
    for sg in (1, -1):
        obox(nm + ': подлокотник', c + side * sg * 0.27 + np.array([0, 0, 0.66]), d, side, (0.42, 0.05, 0.05), SEAT, parent=parent)
    cyl(nm + ': стойка', tuple(c + np.array([0, 0, 0.02])), tuple(c + np.array([0, 0, 0.40])), 0.05, STL, seg=10, parent=parent)
    obox(nm + ': основание', c + np.array([0, 0, 0.02]), d, side, (0.42, 0.42, 0.04), STL, parent=parent)

# ---------------------------------------------------------------- 03: кабина экипажа
g_cab = group('03 • Кабина экипажа', (3.6, 0, 2.6))
# штурман в остеклённом носу
gn_ = group('Место штурмана', (0.8, 0, 0), g_cab)
ZN = 3.30
pts = [(-0.62, half_w(0.62, ZN) - 0.03, ZN), (-2.30, half_w(2.30, ZN) - 0.05, ZN), (-2.30, -(half_w(2.30, ZN) - 0.05), ZN), (-0.62, -(half_w(0.62, ZN) - 0.03), ZN)]
plate('Пол кабины штурмана', pts, 0.03, CAB, parent=gn_)
crew_seat('Кресло штурмана', 1.62, 0.0, ZN, gn_)
box('Откидной столик штурмана', (-1.05, 0.0, ZN + 0.78), (0.42, 0.70, 0.03), WOOD, parent=gn_)
cyl('Навигационный визир', (-0.78, 0.0, ZN + 0.02), (-0.82, 0.0, ZN + 0.62), 0.07, BLK, seg=14, parent=gn_)
cyl('Окуляр визира', (-0.82, 0.0, ZN + 0.62), (-0.98, 0.0, ZN + 0.70), 0.035, BLK, seg=10, parent=gn_)
cyl('Тубус визира', (-0.78, 0.0, ZN + 0.02), (-0.70, 0.0, ZN - 0.10), 0.09, STL, seg=14, parent=gn_)
for sg in (1, -1):
    y0 = sg * (half_w(1.45, ZN + 0.75) - 0.18)
    obox('Приборная доска штурмана' if sg > 0 else 'Щиток радиокомпаса', (-1.30, y0, ZN + 0.78), (0, -sg, 0.25), (1, 0, 0), (0.06, 0.55, 0.40), BLK, parent=gn_)
    dials('Приборы штурмана', panel_dials((-1.30, y0 - sg * 0.035, ZN + 0.78), (0, -sg, 0.25), (1, 0, 0), (0, 0, 1), 3, 2, 0.15, 0.15), gn_)
box('Ступени лаза в кабину лётчиков', (-2.45, 0.35, ZN + 0.25), (0.30, 0.45, 0.05), STL, parent=gn_)
box('Ступени лаза в кабину лётчиков', (-2.62, 0.35, ZN + 0.48), (0.30, 0.45, 0.05), STL, parent=gn_)
# лётчики
gp = group('Кабина лётчиков', (0, 0, 0.4), g_cab)
pts = [(-2.32, half_w(2.32, ZCK) - 0.05, ZCK), (-4.25, half_w(4.25, ZCK) - 0.05, ZCK), (-4.25, -(half_w(4.25, ZCK) - 0.05), ZCK), (-2.32, -(half_w(2.32, ZCK) - 0.05), ZCK)]
plate('Пол кабины лётчиков', pts, 0.03, CAB, parent=gp)
box('Проём лаза к штурману', (-2.48, 0.35, ZCK + 0.01), (0.32, 0.50, 0.035), BLK, parent=gp)
SP = 3.08
obox('Приборная доска лётчиков', (-2.45, 0, ZCK + 0.84), (1, 0, 0.12), (0, 1, 0), (0.07, 1.60, 0.50), BLK, parent=gp)
box('Козырёк приборной доски', (-2.55, 0, ZCK + 1.11), (0.26, 1.45, 0.04), BLK, parent=gp)
dl = []
for yy in (0.50, -0.50): dl += panel_dials((-2.49, yy, ZCK + 0.84), (1, 0, 0.12), (0, 1, 0), (0, 0, 1), 3, 3, 0.14, 0.14)
dl += panel_dials((-2.49, 0, ZCK + 0.84), (1, 0, 0.12), (0, 1, 0), (0, 0, 1), 2, 3, 0.12, 0.13)
dials('Пилотажные и двигательные приборы', dl, gp, r=0.045)
box('Центральный пульт', (-2.85, 0, ZCK + 0.32), (0.80, 0.34, 0.60), BLK, parent=gp)
for yy in (0.06, -0.06):
    cyl('Рычаг управления двигателем', (-2.75, yy, ZCK + 0.62), (-2.62, yy, ZCK + 0.86), 0.015, STL, seg=8, parent=gp)
    cyl('Рукоять РУД', (-2.62, yy - 0.04, ZCK + 0.86), (-2.62, yy + 0.04, ZCK + 0.86), 0.03, BLK, seg=8, parent=gp)
box('Верхний щиток', (-3.10, 0, ZCK + 1.66), (0.9, 0.62, 0.06), BLK, parent=gp)
for yy in (0.52, -0.52):
    crew_seat('Кресло лётчика' if yy > 0 else 'Кресло второго лётчика', SP, yy, ZCK, gp)
    cyl('Штурвальная колонка', (-2.60, yy, ZCK + 0.05), (-2.66, yy, ZCK + 0.78), 0.035, BLK, seg=10, parent=gp)
    tube('Штурвал', [(-2.66, yy - 0.19, ZCK + 0.92), (-2.68, yy - 0.18, ZCK + 0.78), (-2.68, yy, ZCK + 0.75), (-2.68, yy + 0.18, ZCK + 0.78), (-2.66, yy + 0.19, ZCK + 0.92)], 0.018, BLK, seg=8, parent=gp, n=14)
    for dy in (-0.12, 0.12):
        box('Педаль руля направления', (-2.50, yy + dy, ZCK + 0.12), (0.06, 0.09, 0.22), STL, parent=gp)
# бортинженер справа сзади, радист слева сзади
crew_seat('Кресло бортинженера', 3.85, -0.92, ZCK, gp, face=(0, -1))
yb = -(half_w(3.85, ZCK + 0.9) - 0.12)
obox('Пульт бортинженера', (-3.85, yb, ZCK + 0.90), (0, 1, 0.15), (1, 0, 0), (0.08, 0.95, 0.75), BLK, parent=gp)
box('Стол бортинженера', (-3.85, yb + 0.22, ZCK + 0.70), (0.85, 0.32, 0.04), WOOD, parent=gp)
dials('Приборы бортинженера', panel_dials((-3.85, yb + 0.045, ZCK + 0.92), (0, 1, 0.15), (1, 0, 0), (0, 0, 1), 5, 3, 0.15, 0.17), gp)
crew_seat('Кресло радиста', 3.85, 0.92, ZCK, gp, face=(0, 1))
yr = half_w(3.85, ZCK + 0.9) - 0.20
boxes('Радиостанция', [((-3.85, yr, ZCK + 0.95), (0.80, 0.30, 0.60)), ((-3.85, yr, ZCK + 1.40), (0.80, 0.25, 0.28))], EQ, parent=gp)
box('Стол радиста', (-3.85, yr - 0.24, ZCK + 0.70), (0.85, 0.30, 0.04), WOOD, parent=gp)
dials('Шкалы радиостанции', panel_dials((-3.85, yr - 0.155, ZCK + 0.98), (0, -1, 0), (1, 0, 0), (0, 0, 1), 4, 2, 0.16, 0.18), gp, r=0.03)
box('Телеграфный ключ', (-3.85, yr - 0.30, ZCK + 0.74), (0.10, 0.06, 0.04), BLK, parent=gp)
bulkhead('Перегородка кабины экипажа', 4.25, 0.32, 1.62, WALL, g_cab, z0=ZCK)
for sg in (1, -1):
    yb_ = sg * (half_w(3.0, ZCK + 0.55) - 0.14)
    obox('Боковой пульт лётчика', (-3.0, yb_, ZCK + 0.55), (1, 0, 0), (0, 1, 0), (1.0, 0.20, 0.10), BLK, parent=gp)
    dials('Переключатели бокового пульта', [((-2.7 - 0.12 * i, yb_ + sg * 0.0, ZCK + 0.61), (0, 0, 1)) for i in range(5)], gp, r=0.02)
    cyl('Кислородная маска', (-3.45, sg * (half_w(3.45, ZCK + 1.2) - 0.12), ZCK + 1.20), (-3.45, sg * (half_w(3.45, ZCK + 1.2) - 0.06), ZCK + 1.20), 0.06, EQ, seg=10, parent=gp)
EXT_CAB = (-2.9, 0, ZCK + 1.6)

# ---------------------------------------------------------------- 04: пассажирские салоны
g_sal = group('04 • Пассажирские салоны', (0, 0, 5.0))
PART = [(6.60, 'Перегородка вестибюля и первого салона'), (12.30, 'Перегородка первого салона и буфета'), (16.30, 'Перегородка буфета и второго салона'),
        (20.00, 'Перегородка второго и третьего салонов'), (26.70, 'Перегородка третьего салона')]
gpw = group('Перегородки', (0, 0, 0.5), g_sal)
for s, nm in PART: bulkhead(nm, s, 0.38, 1.95, WALL, gpw)
pts = []
for s in (4.25, PB - 0.05):
    pts.append((s, half_w(s, ZFL) - 0.04))
plate('Пол салонов', [(-pts[0][0], pts[0][1], ZFL), (-pts[1][0], pts[1][1], ZFL), (-pts[1][0], -pts[1][1], ZFL), (-pts[0][0], -pts[0][1], ZFL)], 0.025, FLOOR, parent=g_sal)
plate('Ковровая дорожка', [(-4.3, 0.42, ZFL + 0.016), (-26.6, 0.42, ZFL + 0.016), (-26.6, -0.42, ZFL + 0.016), (-4.3, -0.42, ZFL + 0.016)], 0.006, CARPET, parent=g_sal)
CUS = []; BK = []; CV = []; LG = []; ARM = []; NSEAT = [0]
def pseat(s, y, face=1, w=0.50):
    """Пассажирское кресло (w=1.0 — диван на двоих); face=1 — лицом по полёту."""
    z = ZFL
    CUS.append(((-s, y, z + 0.44), (0.50, w - 0.04, 0.15)))
    CUS.append(((-(s + face * 0.25), y, z + 0.82), (0.13, w - 0.04, 0.68)))
    CV.append(((-(s + face * 0.18), y, z + 1.04), (0.02, w - 0.14, 0.22)))
    for sg in (1, -1): ARM.append(((-(s + face * 0.02), y + sg * (w / 2 - 0.01), z + 0.63), (0.50, 0.05, 0.08)))
    LG.append(((-s, y, z + 0.18), (0.38, w - 0.16, 0.34)))
    NSEAT[0] += 1 if w < 0.8 else 2
gs1 = group('Первый салон: купе', (0, 0, 0.6), g_sal)
TB = []; PW = []
for k, (a, b) in enumerate(((6.62, 8.52), (8.52, 10.42), (10.42, 12.28))):
    for sg in (1, -1):
        pseat(a + 0.40, sg * 1.02, face=-1, w=0.98); pseat(b - 0.40, sg * 1.02, face=1, w=0.98)
        hw = half_w((a + b) / 2, ZFL + 0.75) - 0.02
        TB.append(((-(a + b) / 2, sg * (hw - 0.22), ZFL + 0.74), (0.50, 0.44, 0.035)))
        LG.append(((-(a + b) / 2, sg * (hw - 0.30), ZFL + 0.37), (0.05, 0.05, 0.72)))
        if k > 0: PW.append(((-a, sg * (0.53 + (hw - 0.53) / 2), ZFL + 0.80), (0.04, hw - 0.53, 1.60)))
boxes('Столики купе', TB, WOOD, parent=gs1)
cyls('Ножки настольных ламп', [((c[0], c[1], ZFL + 0.76), (c[0], c[1], ZFL + 1.02), 0.012) for c, sz in TB], STL, seg=6, parent=gs1)
cyls('Абажуры настольных ламп', [((c[0], c[1], ZFL + 0.98), (c[0], c[1], ZFL + 1.12), 0.07) for c, sz in TB], SEATW, seg=12, parent=gs1)
boxes('Перегородки купе', PW, WOOD, parent=gs1)
# буфет и гардероб над центропланом
gbf = group('Буфет и гардероб', (0, 0, 0.6), g_sal)
boxes('Буфет: шкафы и стойка', [((-14.3, 1.15, ZFL + 0.50), (3.4, 0.62, 1.00)), ((-14.3, 1.25, ZFL + 1.60), (3.4, 0.42, 0.60)),
                                ((-12.75, 0.9, ZFL + 1.0), (0.05, 1.1, 2.0)), ((-15.85, 0.9, ZFL + 1.0), (0.05, 1.1, 2.0))], WOOD, parent=gbf)
box('Столешница буфета', (-14.3, 1.08, ZFL + 1.015), (3.4, 0.72, 0.03), STL, parent=gbf)
cyl('Кипятильник', (-13.4, 1.2, ZFL + 1.03), (-13.4, 1.2, ZFL + 1.45), 0.13, STL, seg=14, parent=gbf)
cyl('Мойка', (-14.9, 1.1, ZFL + 1.0), (-14.9, 1.1, ZFL + 1.04), 0.16, BLK, seg=14, parent=gbf)
boxes('Гардероб', [((-14.3, -1.10, ZFL + 1.0), (3.2, 0.05, 2.0)), ((-12.75, -1.35, ZFL + 1.0), (0.05, 0.55, 2.0)), ((-15.85, -1.35, ZFL + 1.0), (0.05, 0.55, 2.0))], WALL, parent=gbf)
cyl('Штанга вешалок', (-12.8, -1.35, ZFL + 1.75), (-15.8, -1.35, ZFL + 1.75), 0.015, STL, seg=8, parent=gbf)
boxes('Одежда на вешалках', [((-(12.95 + 0.32 * k), -1.35, ZFL + 1.30), (0.12, 0.46, 0.85 + 0.1 * (k % 3))) for k in range(9)], BAG[1], parent=gbf)
gs2 = group('Второй салон', (0, 0, 0.6), g_sal)
for s in (16.95, 17.90, 18.85, 19.62):
    for yy in (0.78, 1.28, -0.78, -1.28): pseat(s, yy)
gs3 = group('Третий салон', (0, 0, 0.6), g_sal)
for k in range(7):
    s = 20.62 + 0.94 * k
    for yy in (0.78, 1.28, -0.78, -1.28): pseat(s, yy)
boxes('Кресла: подушки и спинки', CUS, SEATC, parent=g_sal)
boxes('Кресла: подлокотники', ARM, WOOD, parent=g_sal)
boxes('Кресла: чехлы подголовников', CV, SEATW, parent=g_sal)
boxes('Кресла: каркасы и ножки', LG, STL, parent=g_sal)
RK = []
for a, b in ((6.7, 12.2), (16.4, 19.9), (20.1, 26.6)):
    for sg in (1, -1):
        RK.append(((-(a + b) / 2, sg * 1.02, ZFL + 1.62), (b - a, 0.40, 0.02)))
        RK.append(((-(a + b) / 2, sg * 0.83, ZFL + 1.68), (b - a, 0.025, 0.10)))
boxes('Багажные полки', RK, NET, parent=g_sal)
for sg in (1, -1):
    tube('Воздуховод системы кондиционирования', [(-4.4, sg * 0.62, ZFL + 1.86), (-26.6, sg * 0.62, ZFL + 1.86)], 0.07, WALL, seg=10, parent=g_sal)
boxes('Плафоны освещения', [((-s, 0, ZFL + 1.98), (0.45, 0.30, 0.05)) for s in list(np.arange(7.5, 12.2, 0.95)) + list(np.arange(16.9, 26.5, 0.95))], SEATW, parent=g_sal)
# туалеты, гардероб и багажная комната за салонами
gwc = group('Туалеты и задний гардероб', (0, 0, 0.6), g_sal)
for sg in (1, -1):
    boxes('Стенки туалета', [((-27.45, sg * 0.42, ZFL + 1.0), (1.5, 0.04, 2.0)), ((-28.2, sg * 0.9, ZFL + 1.0), (0.04, 1.0, 2.0))], WALL, parent=gwc)
    cyl('Унитаз', (-27.85, sg * 0.95, ZFL), (-27.85, sg * 0.95, ZFL + 0.42), 0.19, WALL, seg=14, parent=gwc)
    box('Умывальник', (-27.10, sg * 1.20, ZFL + 0.85), (0.45, 0.40, 0.12), STL, parent=gwc)
    box('Зеркало', (-27.10, sg * 1.30, ZFL + 1.25), (0.40, 0.02, 0.40), GL, parent=gwc)
boxes('Задний гардероб и кладовая', [((-29.0, 0.95, ZFL + 0.95), (1.4, 0.70, 1.9)), ((-29.0, -0.95, ZFL + 0.95), (1.4, 0.70, 1.9))], WOOD, parent=gwc)
bg = []
for k in range(14):
    s = 29.95 + 0.27 * (k % 7); yy = 0.55 if k < 7 else -0.55
    hb = 0.35 + 0.1 * ((k * 3) % 4)
    bg.append(((-s, yy, ZFL + hb / 2), (0.24, 0.62, hb)))
boxes('Ручная кладь в багажной комнате', bg, BAG[0], parent=gwc)
# вестибюль у входной двери
boxes('Гардероб вестибюля', [((-5.45, -1.15, ZFL + 1.0), (1.9, 0.05, 2.0)), ((-4.55, -1.35, ZFL + 1.0), (0.05, 0.5, 2.0)), ((-6.35, -1.35, ZFL + 1.0), (0.05, 0.5, 2.0))], WALL, parent=g_sal)
boxes('Одежда экипажа', [((-(4.75 + 0.3 * k), -1.38, ZFL + 1.30), (0.12, 0.42, 0.9)) for k in range(6)], BAG[1], parent=g_sal)
HS_SAL = (-9.4, 0.0, ZFL + 1.4)

# ---------------------------------------------------------------- 09: багажные отсеки и оборудование под полом
g_low = group('09 • Багажные отсеки и оборудование', (0, 0, -4.0))
ZB = 2.44
for nm, a, b in (('передний', 5.6, 10.9), ('задний', 19.2, 26.4)):
    gb = group(f'Багажный отсек {nm}', (0, 0, 0), g_low)
    hw0, hw1 = half_w(a, ZB) - 0.04, half_w(b, ZB) - 0.04
    plate(f'Пол багажного отсека ({nm})', [(-a, hw0, ZB), (-b, hw1, ZB), (-b, -hw1, ZB), (-a, -hw0, ZB)], 0.03, FLOOR, parent=gb)
    for s in (a, b): plate('Стенка багажного отсека', [(-s, half_w(s, z) - 0.05, z) for z in np.linspace(ZB, ZFL - 0.17, 6)] + [(-s, -(half_w(s, z) - 0.05), z) for z in np.linspace(ZFL - 0.17, ZB, 6)], 0.03, WALL, normal=(1, 0, 0), parent=gb)
    items = []; k = 0
    for s in np.arange(a + 0.45, b - 0.35, 0.62):
        for yy in (-0.48, 0.0, 0.48):
            k += 1
            if (k * 7) % 5 == 0: continue
            L = 0.52 + 0.08 * (k % 3); Wd = 0.36 + 0.06 * ((k * 5) % 3); Hh = 0.22 + 0.06 * (k % 4)
            items.append(((-s, yy, ZB + 0.015 + Hh / 2), (L, Wd, Hh)))
            if k % 3 == 0: items.append(((-s, yy, ZB + 0.015 + Hh + 0.12), (L * 0.85, Wd * 0.9, 0.24)))
    for m_ in range(3): boxes('Багаж', items[m_::3], BAG[m_], parent=gb)
    for zz in (ZB + 0.35, ZB + 0.70):
        boxes('Швартовочная сетка', [((-(a + b) / 2, sg * 0.82, zz), (b - a - 0.1, 0.015, 0.015)) for sg in (1, -1)], NET, parent=gb)
gq = group('Оборудование под полом', (0, 0, 0), g_low)
boxes('Аккумуляторные батареи', [((-27.2 - 0.45 * k, 0.45, 2.75), (0.40, 0.32, 0.28)) for k in range(4)], EQ, parent=gq)
cyls('Баллоны кислородной системы', [((-27.0 - 0.5 * k, -0.35, 2.68), (-27.0 - 0.5 * k, -0.95, 2.68), 0.11) for k in range(5)], STL, seg=12, parent=gq)
boxes('Блоки радиооборудования', [((-4.95, 0.42, 2.80), (0.55, 0.45, 0.50)), ((-4.95, -0.42, 2.80), (0.55, 0.45, 0.50))], EQ, parent=gq)
cyls('Гидроаккумуляторы', [((-27.3, 0.0, 2.5), (-28.7, 0.0, 2.5), 0.12)], STL, seg=14, parent=gq)
boxes('Блоки системы кондиционирования', [((-29.9, 0.0, 3.0), (1.2, 1.0, 0.7))], EQ, parent=gq)
HS_LOW = (-8.0, 0.0, 2.8)

# ---------------------------------------------------------------- крыло: геометрия
class CSurf(Surf):
    """Поверхность с более редкой сеткой по размаху (самолёт большой, бережём треугольники)."""
    def patch(self, name, u0, u1, x0, x1, face, material, nu=None, **kw):
        return Surf.patch(self, name, u0, u1, x0, x1, face, material, nu=nu or max(2, int(abs(u1 - u0) / 0.5) + 2), **kw)
    def solid(self, name, u0, u1, x0, x1, material, nu=None, **kw):
        return Surf.solid(self, name, u0, u1, x0, x1, material, nu=nu or max(2, int(abs(u1 - u0) / 0.7) + 2), **kw)
    def spar(self, name, xc, u0, u1, material, inset=0.004, web=0.008, flange=0.05, parent=None, explode=None):
        """Лонжерон: стенка и пояса; узлы через ~0,7 м (поверхность линейна между сечениями)."""
        nu = max(2, int(abs(u1 - u0) / 0.7) + 2); us = sorted(set(list(np.linspace(u0, u1, nu)) + [u for u in self.S[:, 0] if min(u0, u1) < u < max(u0, u1)]))
        c = self.st((u0 + u1) / 2)[1]; dx = web / 2 / c; fx = flange / 2 / c; V = []; F = []
        def bx(fn):
            base = len(V)
            for u in us: V.extend(fn(u))
            for i in range(len(us) - 1):
                for k in range(4):
                    a_ = base + i * 4 + k; b_ = base + i * 4 + (k + 1) % 4; F.append((a_, b_, b_ + 4, a_ + 4))
            F.append((base, base + 1, base + 2, base + 3)); o_ = base + (len(us) - 1) * 4; F.append((o_ + 3, o_ + 2, o_ + 1, o_))
        bx(lambda u: [self.pt(u, xc - dx, 1, inset + 0.012), self.pt(u, xc + dx, 1, inset + 0.012), self.pt(u, xc + dx, -1, inset + 0.012), self.pt(u, xc - dx, -1, inset + 0.012)])
        for f in (1, -1):
            bx(lambda u, f=f: [self.pt(u, xc - fx, f, inset), self.pt(u, xc + fx, f, inset), self.pt(u, xc + fx, f, inset + 0.016), self.pt(u, xc - fx, f, inset + 0.016)])
        return mesh(name, V, F, material, parent, smooth=False, explode=explode)
def wz(y): return float(np.interp(abs(y), [0.0, 1.45, 3.5, 5.0, 17.27], [2.88, 2.88, 3.28, 3.35, 3.04]))
def LEw(y): return float(np.interp(y, [0.0, 1.45, 3.5, 7.0, 17.0, 17.27], [11.0, 11.0, 12.6, 15.42, 23.59, 23.88]))
def TEw(y): return float(np.interp(y, [0.0, 1.45, 3.5, 7.0, 17.0, 17.27], [18.48, 18.48, 19.56, 21.39, 26.65, 26.50]))
WY = [0.0, 1.45, 2.5, 3.5, 5.0, 7.0, 12.0, 17.0, 17.27]
WT = {0.0: 0.14, 1.45: 0.14, 2.5: 0.137, 3.5: 0.135, 5.0: 0.13, 7.0: 0.125, 12.0: 0.112, 17.0: 0.10, 17.27: 0.085}
WING = [(y, LEw(y), TEw(y) - LEw(y), wz(y), WT[y]) for y in WY]
YN = 3.5; YTIP = 17.27; XS1, XS2 = 0.20, 0.62; XH = 0.70
FLAPS = [(3.56, 4.92), (6.28, 10.40)]; AIL = (10.50, 16.80); AIL_TAB = (11.0, 12.7)
FENCES = (7.75, 12.15); YG = 5.50
WS = {}
for side in (1, -1): WS[side] = CSurf(WING, side=side)

# ---------------------------------------------------------------- 11: центроплан и рамы прохода двигателей
g_cw = group('11 • Центроплан и рамы двигателей', (0, 0, -2.6))
for side in (1, -1):
    W = WS[side]
    W.spar('Передний лонжерон центроплана', XS1, 0.0, 1.45, STL, flange=0.16, parent=g_cw)
    W.spar('Задний лонжерон центроплана', XS2, 0.0, 1.45, STL, flange=0.16, parent=g_cw)
    for u in ((0.02, 0.72) if side > 0 else (0.72,)): W.rib('Нервюра центроплана', u, 0.02, 0.70, STL if u < 0.5 else FR, thick=0.03 if u < 0.5 else 0.016, parent=g_cw)
    if side > 0: rib_holes(W, 0.7, (0.30, 0.42, 0.53), 'Отверстия облегчения', g_cw)
    Wk = CSurf([(u, le, c, z, t * 0.82) for (u, le, c, z, t) in WING], side=side)
    Wk.solid('Бак-отсек центроплана', 0.05, 1.40, XS1 + 0.03, XS2 - 0.03, TANK, parent=g_cw, nu=3, nx=8)
    # проход двигателя через корневую часть крыла: пояса лонжеронов над двигателем и кольцевые рамы вокруг него
    for xs, nm in ((XS1, 'переднего'), (XS2, 'заднего')):
        V = []; F = []
        us = np.linspace(1.45, YN, 6); c = W.st(2.5)[1]; dx = 0.09 / c
        for u in us:
            V += [W.pt(u, xs - dx, 1, 0.004), W.pt(u, xs + dx, 1, 0.004), W.pt(u, xs + dx, 1, 0.20), W.pt(u, xs - dx, 1, 0.20)]
        F = [(i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k) for i in range(len(us) - 1) for k in range(4)]
        F += [(0, 1, 2, 3), tuple((len(us) - 1) * 4 + k for k in (3, 2, 1, 0))]
        mesh(f'Верхний пояс {nm} лонжерона над двигателем', V, F, STL, parent=g_cw, smooth=False)
    W.rib('Бортовая нервюра у мотогондолы', YN, 0.0, 0.70, STL, thick=0.05, parent=g_cw)
    W.rib('Корневая нервюра', 1.47, 0.0, 0.70, STL, thick=0.05, parent=g_cw)
HS_CW = (-13.5, 0.0, 2.9)

# ---------------------------------------------------------------- 05/06: консоли крыла
def track(W, u, nm, parent):
    """Рельс закрылка и кронштейн навески."""
    le, c, z, t = W.st(u)
    a = np.array(W.pt(u, 0.60, -1, 0.02)); b = np.array(W.pt(u, 0.98, -1, 0.0)) + np.array([0, 0, -0.12])
    obox(nm, (a + b) / 2, b - a, (0, 1, 0), (np.linalg.norm(b - a), 0.05, 0.10), STL, parent=parent)
for side, nm in ((1, 'левое'), (-1, 'правое')):
    W = WS[side]
    g = group(f'0{5 if side > 0 else 6} • Крыло {nm}', (0, side * 6.5, 0.6))
    gs = group('Кессон: лонжероны, нервюры, стрингеры', (0, 0, 0), g)
    W.spar('Передний лонжерон', XS1, YN, 17.05, STL, flange=0.14, parent=gs)
    W.spar('Задний лонжерон', XS2, YN, 17.05, STL, flange=0.12, parent=gs)
    us = list(np.arange(4.15, 17.0, 0.68))
    for i, u in enumerate(us):
        heavy = any(abs(u - a) < 0.35 for a in (YG - 0.62, YG + 0.62, FENCES[0], 10.45))
        W.rib('Усиленная нервюра' if heavy else 'Нервюра', float(u), 0.02, 0.70, STL if heavy else FR, thick=0.03 if heavy else 0.014, parent=gs, nx=10)
        if not heavy: rib_holes(W, float(u), (0.30, 0.41, 0.52), 'Отверстия облегчения', gs, kr=0.22)
    W.rib('Носовая нервюра', 9.0, 0.0, XS1, FR, parent=gs, nx=8)
    W.rib('Концевая нервюра', 17.05, 0.0, 0.96, STL, thick=0.03, parent=gs)
    for xc in (0.30, 0.42, 0.54):
        for face in (1, -1): wing_stringer(W, xc, face, YN + 0.05, 16.9, gs, h=0.03, b=0.02)
    lp = []
    for u in np.linspace(YN - 1.0, 16.8, 9):
        a_ = np.array(W.pt(u, 0.07, 1)); b_ = np.array(W.pt(u, 0.07, -1)); lp.append(tuple((a_ + b_) / 2))
    tube('Воздуховод противообледенительной системы', lp, 0.045, PIPE, seg=8, parent=gs)
    fp = [tuple(np.array(W.pt(u, XS2 - 0.04, -1, 0.05))) for u in (9.0, 6.0, 3.6)] + [(-14.9, side * 2.0, 2.05)]
    tube('Топливопровод к двигателю', fp, 0.03, PIPE, seg=6, parent=gs)
    gm = group('Закрылки и элерон', (-0.9, side * 0.6, -0.2), g)
    for a, b in FLAPS:
        W.solid('Закрылок', a, b, XH + 0.005, 0.995, SKIN[2], parent=gm, nx=12)
        for u in (a + 0.25, b - 0.25): track(W, u, 'Рельс закрылка', gm)
        uc = (a + b) / 2; p = np.array(W.pt(uc, 0.64, -1, 0.06)); q = np.array(W.pt(uc, 0.76, 1, 0.08))
        cyl('Винтовой подъёмник закрылка', tuple(p), tuple(q), 0.035, STL, seg=10, parent=gm)
    split_surface(W, 'Элерон', AIL[0], AIL[1], XH + 0.005, AIL_TAB, SKIN[2], gm)
    for u in np.linspace(AIL[0] + 0.3, AIL[1] - 0.3, 5):
        p = np.array(W.pt(u, XH - 0.01, -1, 0.0)); cyl('Кронштейн навески элерона', tuple(p), tuple(p + np.array([0, 0, -0.07])), 0.02, STL, seg=6, parent=gm)
    p = np.array(W.pt(AIL_TAB[0] + 0.8, 0.66, 1, 0.08)); q = np.array(W.pt(AIL_TAB[0] + 0.8, 0.86, 1, 0.03))
    cyl('Тяга триммера', tuple(p), tuple(q), 0.012, STL, seg=6, parent=gm)
    gk = group('Мягкие топливные баки', (0, 0, -0.9), g)
    Wk = CSurf([(u, le, c, z, t * 0.80) for (u, le, c, z, t) in WING], side=side)
    for a, b in ((3.7, 7.0), (7.15, 10.4), (10.55, 13.6)):
        Wk.solid('Топливный бак', a, b, XS1 + 0.025, XS2 - 0.025, TANK, parent=gk, nx=8, nu=4)
    tip = np.array(W.pt(YTIP - 0.02, 0.10, 1, 0.0)); tip[2] = W.st(YTIP)[2]
    cyl('Аэронавигационный огонь', tuple(tip + np.array([0, side * 0.04, 0])), tuple(tip + np.array([-0.18, side * 0.06, 0])), 0.05, NAVR if side > 0 else NAVG, seg=10, parent=g)
HS_WING = WS[1].pt(9.5, 0.45, 1)

# ---------------------------------------------------------------- 08: двигатели АМ-3
g_eng = group('08 • Двигатели АМ-3', (0, 0, -3.2))
YE = 2.52
S_IN, S_NOZ = 10.30, 25.35
def eaxis(s): return (float(np.interp(s, [S_IN, 17.0, S_NOZ], [YE, YE, 2.47])), float(np.interp(s, [S_IN, 17.0, S_NOZ], [2.65, 2.36, 1.88])))
NAC = [(10.30, 0.80), (10.55, 0.88), (11.5, 0.91), (13.5, 0.90), (15.5, 0.86), (17.5, 0.79), (19.5, 0.70), (21.5, 0.60), (23.5, 0.49), (25.10, 0.41)]
def nac_r(s): return float(np.interp(s, [a for a, b in NAC], [b for a, b in NAC]))
def ring_pts(s, r, n, a0=0.0, sg=1):
    y, z = eaxis(s); y *= sg; return [(-s, y + r * math.cos(a0 + 2 * PI * k / n), z + r * math.sin(a0 + 2 * PI * k / n)) for k in range(n)]
def am3(ge, sg):
    ax = lambda s: (sg * eaxis(s)[0], eaxis(s)[1])
    rp = lambda s, r, n, a=0.0: ring_pts(s, r, n, a, sg)
    out = 0.0 if sg > 0 else PI                    # наружная сторона (от фюзеляжа)
    wc = out + sg * 0.5; w0, w1 = wc - 0.85, wc + 0.85   # вырез в корпусах, чтобы были видны лопатки и камеры
    ga = group('Канал воздухозаборника', (0.6, 0, 0), ge)
    revolve('Канал воздухозаборника', [(10.33, 0.77), (10.9, 0.745), (11.5, 0.72), (11.98, 0.70)], ax, DARK, seg=36, parent=ga)
    cyls('Стойки обтекателя', [(rp(11.80, 0.16, 1, PI / 4 + k * PI / 2)[0], rp(11.80, 0.70, 1, PI / 4 + k * PI / 2)[0], 0.02) for k in range(4)], ENG, seg=6, parent=ga)
    gc = group('Компрессор', (0.0, sg * 0.6, 0.4), ge)
    revolve('Кок с турбостартером', [(11.45, 0.0), (11.55, 0.12), (11.75, 0.24), (12.0, 0.31), (12.05, 0.315)], ax, ENG2, seg=24, parent=gc, cap0=True)
    vanes('Входной направляющий аппарат', ax(12.05), [(12.02, 0.31), (12.02, 0.70), (12.14, 0.70), (12.14, 0.31)], 23, 0.012, BLADE, parent=gc, twist=0.15)
    revolve('Барабан ротора компрессора', [(12.05, 0.31), (13.2, 0.37), (14.55, 0.43)], ax, ENG, seg=24, parent=gc)
    for k in range(8):
        s = 12.28 + 0.29 * k; rt = float(np.interp(s, [12.0, 14.6], [0.685, 0.615])); rh = float(np.interp(s, [12.05, 14.55], [0.31, 0.43]))
        blades('Рабочие лопатки ступени компрессора', s, ax, rh, rt - 0.01, 30 - 2 * k, 0.105 - 0.006 * k, 0.65, BLADE, parent=gc, thick=0.008)
        if k < 7: blades('Лопатки направляющего аппарата', s + 0.145, ax, rh + 0.01, rt, 36, 0.08, -0.45, ENG2, parent=gc, thick=0.008)
    shell('Корпус компрессора', [(12.0, 0.70), (13.3, 0.67), (14.6, 0.63)], ax, ENG2, w1, w0 + 2 * PI, seg=30, parent=gc)
    for s in (12.0, 13.3, 14.6): annulus_x('Фланец корпуса', s, ax(s), float(np.interp(s, [12.0, 14.6], [0.69, 0.62])), float(np.interp(s, [12.0, 14.6], [0.75, 0.68])), 0.03, STL, parent=gc, seg=36)
    gb = group('Камеры сгорания', (0.0, sg * 1.1, 0.6), ge)
    revolve('Корпус диффузора', [(14.55, 0.63), (14.9, 0.70)], ax, STL, seg=36, parent=gb)
    revolve('Внутренний корпус', [(14.55, 0.43), (15.4, 0.36), (16.3, 0.33)], ax, ENG, seg=24, parent=gb)
    shell('Наружный кожух камер сгорания', [(14.9, 0.72), (15.6, 0.74), (16.3, 0.68)], ax, HOT, w1, w0 + 2 * PI, seg=30, parent=gb)
    cans = []; tips = []; xover = []
    for k in range(14):
        a = 2 * PI * (k + 0.5) / 14
        p0 = np.array(rp(14.92, 0.53, 1, a)[0]); p1 = np.array(rp(16.18, 0.50, 1, a)[0])
        cans.append((tuple(p0), tuple(p1), 0.105)); tips.append((tuple(p0 + np.array([0.12, 0, 0])), tuple(p0), 0.04))
        a2 = 2 * PI * (k + 1.0) / 14
        xover.append((rp(15.35, 0.53, 1, a - 0.18)[0], rp(15.35, 0.53, 1, a + 0.18)[0], 0.022))
    cyls('Жаровые трубы (14 шт.)', cans, HOT, seg=12, parent=gb, smooth=True)
    cyls('Форсунки', tips, STL, seg=6, parent=gb)
    cyls('Патрубки переброса пламени', xover, HOT, seg=6, parent=gb)
    y0, z0 = ax(14.88)
    tube('Топливный коллектор', [(-14.88, y0 + 0.63 * math.cos(a), z0 + 0.63 * math.sin(a)) for a in np.linspace(0, 2 * PI, 28, endpoint=False)], 0.018, PIPE, seg=6, parent=gb, closed=True)
    gt = group('Турбина и выхлопная труба', (-1.2, sg * 0.6, 0.3), ge)
    vanes('Сопловой аппарат турбины', ax(16.35), [(16.30, 0.34), (16.30, 0.62), (16.40, 0.62), (16.40, 0.34)], 41, 0.012, HOT, parent=gt, twist=-0.25)
    for k, s in enumerate((16.50, 16.78)):
        blades('Рабочие лопатки турбины', s, ax, 0.34, 0.62, 58 - 6 * k, 0.07, 0.75, BLADE, parent=gt, thick=0.007)
    vanes('Сопловой аппарат второй ступени', ax(16.64), [(16.60, 0.34), (16.60, 0.63), (16.68, 0.63), (16.68, 0.34)], 37, 0.012, HOT, parent=gt, twist=-0.25)
    revolve('Диски турбины', [(16.42, 0.05), (16.45, 0.33), (16.86, 0.33), (16.90, 0.05)], ax, ENG, seg=24, parent=gt, cap0=True, cap1=True)
    shell('Корпус турбины', [(16.28, 0.67), (16.92, 0.66)], ax, HOT, w1, w0 + 2 * PI, seg=30, parent=gt)
    revolve('Конус реактивного сопла', [(16.92, 0.33), (17.4, 0.28), (18.0, 0.14), (18.35, 0.02)], ax, HOT2, seg=24, parent=gt, cap1=True)
    revolve('Выхлопная труба', [(16.92, 0.66), (17.3, 0.60), (19.0, 0.55), (21.0, 0.50), (23.0, 0.45), (S_NOZ, 0.385)], ax, HOT2, seg=32, parent=gt)
    for s in (16.92, 19.0, 21.0, 23.0):
        r = float(np.interp(s, [16.92, 17.3, 19.0, 21.0, 23.0], [0.66, 0.60, 0.55, 0.50, 0.45]))
        annulus_x('Хомут выхлопной трубы' if s > 17 else 'Фланец выхлопной трубы', s, ax(s), r, r + 0.035, 0.05, STL, parent=gt, seg=32)
    annulus_x('Срез сопла', S_NOZ, ax(S_NOZ), 0.36, 0.40, 0.04, HOT2, parent=gt, seg=32)
    gg = group('Агрегаты двигателя', (0.0, 0, -0.6), ge)
    y0, z0 = ax(12.5); cb = np.array([-12.55, y0, z0 - 0.80])
    box('Коробка приводов агрегатов', tuple(cb), (0.75, 0.42, 0.16), ENG, parent=gg)
    cyl('Вал привода агрегатов', (-12.3, y0, z0 - 0.35), (-12.3, y0, z0 - 0.74), 0.035, STL, seg=10, parent=gg)
    cyl('Генератор', tuple(cb + np.array([0.0, sg * 0.30, -0.02])), tuple(cb + np.array([-0.55, sg * 0.30, -0.02])), 0.11, ENG2, seg=16, parent=gg)
    cyl('Топливный насос-регулятор', tuple(cb + np.array([0.12, -sg * 0.28, -0.02])), tuple(cb + np.array([-0.34, -sg * 0.28, -0.02])), 0.085, ENG2, seg=14, parent=gg)
    cyl('Масляный насос', tuple(cb + np.array([0.25, 0, -0.10])), tuple(cb + np.array([0.25, 0, -0.26])), 0.06, ENG2, seg=12, parent=gg)
    cyl('Гидронасос', tuple(cb + np.array([-0.25, 0, -0.10])), tuple(cb + np.array([-0.25, 0, -0.24])), 0.055, ENG2, seg=12, parent=gg)
    y1, z1 = ax(13.7)
    obox('Маслобак', (-13.7, y1 - sg * 0.55, z1 - 0.48), (1, 0, 0), (0, math.cos(0.8), -sg * math.sin(0.8)), (0.9, 0.18, 0.40), ENG2, parent=gg)
    tube('Маслопровод', [tuple(cb + np.array([0.25, 0, -0.18])), (-13.0, y0 - sg * 0.3, z0 - 0.75), (-13.7, y1 - sg * 0.5, z1 - 0.62)], 0.016, PIPE, seg=6, parent=gg, n=10)
    tube('Топливопровод', [tuple(cb + np.array([0.12, -sg * 0.28, 0.06])), (-14.0, y0 - sg * 0.45, z0 - 0.55), (-14.86, y0 - sg * 0.45, z0 - 0.40), rp(14.88, 0.63, 1, -PI / 2 - sg * 0.6)[0]], 0.018, PIPE, seg=6, parent=gg, n=12)
    gmn = group('Узлы подвески двигателя', (0, 0, 0.3), ge)
    for s, r0, r1, nm in ((13.25, 0.72, 0.86, 'передний'), (16.30, 0.70, 0.78, 'задний')):
        annulus_x(f'Кольцевая рама {nm} лонжерона', s, ax(s), r0, r1, 0.12, STL, parent=gmn, seg=40)
        cs = []
        for a in (PI / 2 - 0.5, PI / 2 + 0.5, -PI / 2 + 0.6, -PI / 2 - 0.6):
            cs.append((rp(s, r0 - 0.005, 1, a)[0], rp(s + 0.15, 0.66 if s < 15 else 0.64, 1, a)[0], 0.025))
        cyls('Тяги подвески', cs, STL, seg=8, parent=gmn)
for sg, nm in ((1, 'левый'), (-1, 'правый')):
    ge = group(f'Двигатель АМ-3 {nm}', (0, sg * 2.2, 0), g_eng)
    am3(ge, sg)

# ---------------------------------------------------------------- 07: оперение
g_emp = group('07 • Оперение', (-6.0, 0, 4.0))
FIN = [(4.30, 27.4, 36.0 - 27.4, 0, 0.045), (5.67, 28.0, 37.2 - 28.0, 0, 0.05), (6.3, 30.6, 37.0 - 30.6, 0, 0.075), (7.23, 32.1, 36.95 - 32.1, 0, 0.10),
       (11.0, 34.45, 38.15 - 34.45, 0, 0.095), (11.75, 34.90, 38.30 - 34.90, 0, 0.09), (11.90, 35.15, 38.22 - 35.15, 0, 0.08)]
F = CSurf(FIN, vertical=True)
FX1, FX2, FXR = 0.20, 0.62, 0.70
RUD = (5.25, 11.60); RUD_TAB = (5.6, 7.3)
gk = group('Киль', (0, 0, 1.2), g_emp)
for xc in (FX1, FX2): F.spar('Лонжерон киля', xc, 4.5 if xc < 0.5 else 5.0, 11.75, STL, parent=gk, flange=0.10)
for u in np.arange(5.9, 11.7, 0.48):
    F.rib('Нервюра киля', float(u), 0.02, 0.70, FR, parent=gk, nx=10)
for u in (4.6, 5.15): F.rib('Усиленная нервюра киля', u, 0.30, 0.70, STL, thick=0.03, parent=gk, nx=10)
for xc in (0.33, 0.45):
    for face in (1, -1): wing_stringer(F, xc, face, 5.3, 11.6, gk, h=0.025, b=0.018)
gr = group('Руль направления', (-1.2, 0, 0), g_emp)
split_surface(F, 'Руль направления', RUD[0], RUD[1], FXR + 0.005, RUD_TAB, WHITE[0], gr)
for u in np.linspace(RUD[0] + 0.3, RUD[1] - 0.4, 4):
    p = np.array(F.pt(u, FXR - 0.005, 1, 0.0)); q = np.array(F.pt(u, FXR - 0.005, -1, 0.0))
    cyl('Узел навески руля', tuple(p + (q - p) * 0.5 + np.array([0.08, 0, 0])), tuple(p + (q - p) * 0.5 + np.array([-0.08, 0, 0])), 0.03, STL, seg=8, parent=gr)
# стабилизатор
def zst(y): return 4.25 + 0.03 * y
STAB = [(0.0, 30.15, 34.48 - 30.15, zst(0), 0.11), (1.26, 31.40, 35.25 - 31.40, zst(1.26), 0.11), (6.48, 36.60, 38.44 - 36.60, zst(6.48), 0.09), (6.80, 37.05, 38.40 - 37.05, zst(6.8), 0.08)]
SX1, SX2, SXR = 0.20, 0.62, 0.69
ELV = (1.35, 6.45); ELV_TAB = (1.6, 3.0)
gst = group('Стабилизатор и рули высоты', (0, 0, 0.8), g_emp)
TS = {}
for side in (1, -1):
    S = CSurf(STAB, side=side); TS[side] = S
    S.spar('Передний лонжерон стабилизатора', SX1, 0.0, 6.55, STL, parent=gst, flange=0.09)
    S.spar('Задний лонжерон стабилизатора', SX2, 0.0, 6.55, STL, parent=gst, flange=0.08)
    for u in np.arange(1.5, 6.5, 0.5): S.rib('Нервюра стабилизатора', float(u), 0.02, SXR - 0.01, FR, parent=gst, nx=10)
    S.rib('Бортовая нервюра стабилизатора', 1.22, 0.0, SXR, STL, thick=0.03, parent=gst, nx=10)
    ge_ = group('Руль высоты ' + ('левый' if side > 0 else 'правый'), (-0.8, side * 0.3, 0), gst)
    split_surface(S, 'Руль высоты', ELV[0], ELV[1], SXR + 0.005, ELV_TAB, SKIN[2], ge_)
    for u in np.linspace(ELV[0] + 0.3, ELV[1] - 0.3, 4):
        p = np.array(S.pt(u, SXR - 0.005, 1)); q = np.array(S.pt(u, SXR - 0.005, -1)); m = (p + q) / 2
        cyl('Узел навески руля высоты', tuple(m + np.array([0.08, 0, 0])), tuple(m + np.array([-0.08, 0, 0])), 0.025, STL, seg=8, parent=ge_)
cyls('Тяги управления рулями', [((-29.0, 0.12, 3.05), (-33.0, 0.12, 4.0), 0.018), ((-33.0, 0.12, 4.0), (-35.6, 0.12, 4.15), 0.018),
                               ((-29.0, -0.12, 3.05), (-33.2, -0.12, 5.6), 0.018), ((-33.2, -0.12, 5.6), (-35.8, -0.12, 6.3), 0.018)], STL, seg=6, parent=g_emp)
HS_EMP = F.pt(9.0, 0.45, 1)

# ---------------------------------------------------------------- 10: шасси
g_gear = group('10 • Шасси', (0, 0, -3.5))
# передняя опора
gn = group('Передняя опора', (1.6, 0, 0), g_gear)
SN, RN, ZBAY = 3.48, 0.43, 3.30
boxes('Ниша передней опоры', [((-3.55, 0.47, 2.97), (1.58, 0.02, 0.70)), ((-3.55, -0.47, 2.97), (1.58, 0.02, 0.70)), ((-3.55, 0, ZBAY + 0.02), (1.58, 0.96, 0.02)),
                              ((-2.76, 0, 2.97), (0.02, 0.96, 0.70)), ((-4.34, 0, 2.97), (0.02, 0.96, 0.70))], CAB, parent=g_fus)
cyl('Узел поворота стойки', (-3.40, 0.28, ZBAY - 0.10), (-3.40, -0.28, ZBAY - 0.10), 0.05, STL, seg=12, parent=gn)
cyl('Цилиндр амортизатора', (-3.40, 0, ZBAY - 0.08), (-3.46, 0, 1.25), 0.085, GEAR, seg=18, parent=gn)
cyl('Шток амортизатора', (-3.46, 0, 1.30), (-3.48, 0, 0.62), 0.058, CHROME, seg=16, parent=gn)
box('Траверса оси', (-3.48, 0, 0.58), (0.14, 0.30, 0.10), GEAR, parent=gn)
cyl('Ось колёс', (-SN, 0.34, RN), (-SN, -0.34, RN), 0.035, STL, seg=10, parent=gn)
for sg in (1, -1):
    cyl('Вилка оси', (-3.48, sg * 0.10, 0.62), (-SN, sg * 0.10, RN), 0.03, GEAR, seg=8, parent=gn)
    wheel('Колесо передней опоры', (-SN, sg * 0.21, RN), RN, 0.22, TYRE, HUB, parent=gn, seg=28)
cyl('Шлиц-шарнир', (-3.36, 0.0, 1.32), (-3.25, 0.0, 1.0), 0.016, STL, seg=6, parent=gn); cyl('Шлиц-шарнир', (-3.25, 0.0, 1.0), (-3.42, 0.0, 0.70), 0.016, STL, seg=6, parent=gn)
cyl('Складывающийся подкос', (-3.43, 0, 2.10), (-3.95, 0, 2.55), 0.035, GEAR, seg=10, parent=gn)
cyl('Складывающийся подкос', (-3.95, 0, 2.55), (-4.30, 0, ZBAY - 0.05), 0.035, GEAR, seg=10, parent=gn)
cyl('Цилиндр уборки передней опоры', (-3.42, 0.12, 2.6), (-2.85, 0.12, ZBAY - 0.06), 0.035, STL, seg=10, parent=gn)
cyl('Цилиндр поворота колёс', (-3.36, -0.14, 1.75), (-3.50, -0.14, 1.75), 0.04, STL, seg=10, parent=gn)
cyl('Рулёжная фара', (-3.30, 0, 1.55), (-3.20, 0, 1.55), 0.08, DIAL, seg=12, parent=gn)
for sg in (1, -1):
    gd = group('Створка ниши передней опоры', (0, sg * 0.3, 0), gn)
    y0 = sg * 0.50; zt = B.sec(3.5)[2] - B.sec(3.5)[1] / 2 + 0.06
    plate('Створка ниши передней опоры', [(-2.85, y0, zt), (-4.25, y0, zt), (-4.25, sg * 0.55, zt - 0.48), (-2.85, sg * 0.55, zt - 0.40)], 0.015, SKIN[1], normal=(0, 1, 0), parent=gd)
    for s in (3.0, 4.1): cyl('Петля створки', (-s, y0, zt + 0.02), (-s - 0.08, y0, zt + 0.02), 0.018, STL, seg=8, parent=gd)
# основные опоры: четырёхколёсные тележки, уборка назад в гондолы на крыле
RW, WW = 0.56, 0.31; SA, SB = 20.89, 22.15; SC = (SA + SB) / 2; ZPIV = 2.95
def pod_tbl(side):
    y = side * YG
    return [(15.20, 0.06, 0.06, 3.02, y), (15.6, 0.62, 0.55, 3.00, y), (16.3, 1.00, 0.90, 3.00, y), (17.2, 1.16, 1.04, 3.02, y), (20.0, 1.20, 1.06, 3.04, y),
            (21.6, 1.10, 0.96, 3.07, y), (22.4, 0.78, 0.66, 3.12, y), (22.85, 0.38, 0.32, 3.17, y), (23.05, 0.05, 0.05, 3.20, y)]
for side in (1, -1):
    gm = group('Основная опора ' + ('левая' if side > 0 else 'правая'), (0, side * 1.6, 0), g_gear)
    y = side * YG
    cyl('Траверса навески стойки', (-21.05, y - 0.42, ZPIV), (-21.05, y + 0.42, ZPIV), 0.07, STL, seg=14, parent=gm)
    cyl('Цилиндр амортизатора', (-21.05, y, ZPIV), (-21.40, y, 1.30), 0.13, GEAR, seg=20, parent=gm)
    cyl('Шток амортизатора', (-21.38, y, 1.36), (-SC, y, 0.80), 0.09, CHROME, seg=18, parent=gm)
    box('Вилка шарнира тележки', (-SC, y, 0.78), (0.20, 0.30, 0.12), GEAR, parent=gm)
    cyl('Шарнир тележки', (-SC, y - 0.17, 0.72), (-SC, y + 0.17, 0.72), 0.05, STL, seg=12, parent=gm)
    box('Балка тележки', (-SC, y, 0.64), (SB - SA + 0.36, 0.16, 0.15), GEAR, parent=gm)
    cyl('Шлиц-шарнир', (-21.12, y + side * 0.14, 1.45), (-20.88, y + side * 0.14, 1.12), 0.022, STL, seg=6, parent=gm)
    cyl('Шлиц-шарнир', (-20.88, y + side * 0.14, 1.12), (-21.38, y + side * 0.14, 0.86), 0.022, STL, seg=6, parent=gm)
    cyl('Демпфер стабилизации тележки', (-21.20, y - side * 0.15, 1.55), (-SA - 0.08, y - side * 0.15, 0.70), 0.03, STL, seg=8, parent=gm)
    for sx in (SA, SB):
        cyl('Ось тележки', (-sx, y - 0.50, RW), (-sx, y + 0.50, RW), 0.05, STL, seg=12, parent=gm)
        cyl('Опора оси', (-sx, y, RW), (-sx, y, 0.64), 0.06, GEAR, seg=10, parent=gm)
        for yy in (-0.32, 0.32):
            wheel('Колесо тележки 1100×330', (-sx, y + yy, RW), RW, WW, TYRE, HUB, parent=gm, seg=30)
            cyl('Тормоз колеса', (-sx, y + yy * 0.62, RW), (-sx, y + yy * 0.48, RW), 0.30, STL, seg=20, parent=gm)
    # складывающийся подкос впереди стойки и цилиндр уборки
    knee = np.array([-20.25, y, 2.20])
    cyl('Подкос, верхнее звено', (-19.55, y, ZPIV + 0.05), tuple(knee), 0.055, GEAR, seg=12, parent=gm)
    cyl('Подкос, нижнее звено', tuple(knee), (-21.24, y, 1.80), 0.055, GEAR, seg=12, parent=gm)
    cyl('Замок подкоса', tuple(knee + np.array([0, -0.12, 0])), tuple(knee + np.array([0, 0.12, 0])), 0.06, STL, seg=10, parent=gm)
    cyl('Узел крепления подкоса', (-19.55, y - 0.18, ZPIV + 0.05), (-19.55, y + 0.18, ZPIV + 0.05), 0.05, STL, seg=10, parent=gm)
    cyl('Цилиндр уборки', (-22.60, y + side * 0.20, ZPIV + 0.12), (-21.55, y + side * 0.20, 2.28), 0.07, STL, seg=12, parent=gm)
    cyl('Шток цилиндра уборки', (-21.75, y + side * 0.20, 2.40), (-21.18, y + side * 0.20, 2.15), 0.035, CHROME, seg=10, parent=gm)
    cyl('Узел крепления цилиндра', (-22.60, y, ZPIV + 0.12), (-22.60, y + side * 0.32, ZPIV + 0.12), 0.05, STL, seg=10, parent=gm)
    tube('Тормозной трубопровод', [(-21.05, y - side * 0.12, ZPIV - 0.1), (-21.30, y - side * 0.16, 1.6), (-SC, y - side * 0.12, 0.85), (-SA, y - side * 0.24, RW + 0.12)], 0.012, PIPE, seg=5, parent=gm, n=10)
    gdm = group('Створки гондолы шасси', (0, side * 0.5, -0.2), gm)
    P = BodyY(pod_tbl(side), p=2.1, n=60)
    for s in (16.2, 17.6, 18.8, 20.0, 21.2, 22.4):
        P.ring('Шпангоут гондолы шасси', s, 0.07, 0.03, FR if s not in (17.6, 22.4) else STL, seg=28, parent=gm)
    for sg in (1, -1):
        tube('Балка ниши шасси', [P.pt(s, 1.5 * PI + sg * 0.42, 0.05) for s in (17.6, 20.0, 22.4)], 0.03, STL, seg=6, parent=gm)
    for sg, th in ((1, 1.5 * PI - 0.42), (-1, 1.5 * PI + 0.42)):
        a0 = np.array(P.pt(17.6, th)); a1 = np.array(P.pt(22.4, th)); hang = np.array([0, -sg * 0.10, -0.62])
        nrm = np.cross(a1 - a0, hang)
        plate('Створка ниши основной опоры', [tuple(a0), tuple(a1), tuple(a1 + hang * 0.8), tuple(a0 + hang)], 0.02, SKIN[1], normal=tuple(nrm), parent=gdm)
        cyls('Тяга створки', [((-(18.5 + 2.4 * k), y - sg * 0.30, 2.62), (-(18.5 + 2.4 * k), y - sg * 0.52, 2.10), 0.015) for k in range(2)], STL, seg=6, parent=gdm)
HS_GEAR = (-SC, YG + 0.6, 1.0)

# ---------------------------------------------------------------- 12/13: обшивка с окраской «Аэрофлота»
g_skin = group('12 • Обшивка', (0, 0, 0)); g_cut = group('13 • Обшивка разреза', (0, 0, 0))
TW, TB = 0.672, 0.45                     # граница белого верха и металлического низа (угол сечения)
TH_WIN = 0.3915                          # ось иллюминаторов (z ≈ 4,6 м)
STRIPE = (0.247, 0.546); PIN = (0.165, 0.200)
BANDS = [(1.15, 2.12), (2.12, 3.95), (3.95, 5.60), (5.60, 8.40), (8.40, 11.20), (11.20, 14.00), (14.00, 16.80), (16.80, 19.60), (19.60, 22.40),
         (22.40, 25.20), (25.20, 28.00), (28.00, 30.10), (30.10, SPLIT), (SPLIT, 35.20), (35.20, LEN)]
QUADS = [('верх левая', TW, PI / 2, WHITE), ('верх правая', PI / 2, PI - TW, WHITE), ('бок правая', PI - TW, PI + TB, SKIN),
         ('низ правая', PI + TB, 1.5 * PI, SKIN), ('низ левая', 1.5 * PI, 2 * PI - TB, SKIN), ('бок левая', 2 * PI - TB, 2 * PI + TW, SKIN)]
CANOPY = (2.12, 3.95, TW, PI - TW)
NBAY = (2.78, 4.32, 1.5 * PI - 0.33, 1.5 * PI + 0.33)
HOLES = [CANOPY, NBAY]
WINS = [7.98, 9.13, 10.60, 11.70, 16.80, 17.70, 19.50, 20.60, 21.60, 22.60, 23.60, 24.60, 25.70]
EXITS = [11.70, 19.50, 22.60]
DOOR_S = (4.30, 5.27)
def cut_rule(s0, s1, nm): return nm.endswith('левая') and s0 >= 1.15 - 1e-6 and s1 <= 35.2 + 1e-6
def ang(th, side): return th if side > 0 else PI - th
def wdisc(name, s, th, r, mt, parent, lift, n=14):
    c = np.array(B.pt(s, th, -lift)); nrm = outward(B, s, th, 1.0); ax = np.array([1.0, 0, 0]); up = np.cross(nrm, ax)
    V = [tuple(c)] + [tuple(c + ax * r * math.cos(a) + up * r * math.sin(a)) for a in np.linspace(0, 2 * PI, n, endpoint=False)]
    F = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    if np.dot(np.cross(np.array(V[1]) - c, np.array(V[2]) - c), nrm) < 0: F = [f[::-1] for f in F]
    return mesh(name, V, F, mt, parent=parent, smooth=False)
def outline(name, s0, s1, t0, t1, w, mt, parent, lift=0.006):
    dt = w / (B.sec((s0 + s1) / 2)[0] / 2)
    for a in ((s0, s1, t0, t0 + dt), (s0, s1, t1 - dt, t1), (s0, s0 + w, t0, t1), (s1 - w, s1, t0, t1)):
        B.patch(name, a[0], a[1], min(a[2], a[3]), max(a[2], a[3]), mt, ns=3 if a[1] - a[0] < 0.1 else 6, nt=3 if abs(a[3] - a[2]) < 0.1 else 8, inset=-lift, parent=parent)
k = 0
for (s0, s1) in BANDS:
    cyl_part = 5.2 <= s0 and s1 <= 26.0
    for nm, t0, t1, mats in QUADS:
        R = [(s0, s1, t0, t1)]
        for H in HOLES: R = rect_sub(R, H)
        for (a_s0, a_s1, a0, a1) in R:
            k += 1
            v = outward(B, (a_s0 + a_s1) / 2, (a0 + a1) / 2, 0.9)
            if s0 >= SPLIT - 1e-6: v = v + np.array([-3.0, 0, 0.3])
            name = f'Панель фюзеляжа {k}: {nm} сторона, s {a_s0:.2f}–{a_s1:.2f} м'
            ns = 4 if cyl_part else max(4, int((a_s1 - a_s0) / 0.22) + 2)
            nt = max(4, int((a1 - a0) * 15) + 2)
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and cut_rule(a_s0, a_s1, nm): continue
                o = B.patch(name, a_s0, a_s1, a0, a1, mats[k % len(mats)], parent=root, explode=v, gap=0.006, ns=ns, nt=nt)
                if nm.startswith('бок'):
                    side = 1 if nm.endswith('левая') else -1
                    base = 2 * PI if side > 0 else 0.0
                    for (b0, b1), wn in ((STRIPE, 'Синяя полоса'), (PIN, 'Синяя полоса (нижняя линия)')):
                        x0 = max(a_s0, 1.25) + 0.004; x1 = min(a_s1, 36.4) - 0.004
                        if x1 - x0 > 0.05:
                            th0, th1 = (base + b0, base + b1) if side > 0 else (PI - b1, PI - b0)
                            B.patch(wn, x0, x1, th0, th1, BLUE, parent=o, inset=-0.004, ns=ns, nt=4)
                    for s in WINS:
                        if a_s0 + 0.25 < s < a_s1 - 0.25:
                            th = base + TH_WIN if side > 0 else PI - TH_WIN
                            wdisc('Окантовка иллюминатора', s, th, 0.245, SEAM, o, 0.007)
                            wdisc('Иллюминатор', s, th, 0.20, WIN, o, 0.010)
                            if s in EXITS:
                                tt = 0.33 if side > 0 else 0.0
                                lo, hi = (base + 0.20, base + 0.62) if side > 0 else (PI - 0.62, PI - 0.20)
                                outline('Аварийный люк', s - 0.33, s + 0.33, lo, hi, 0.03, SEAM, o)
                    if side > 0 and a_s0 < DOOR_S[0] and DOOR_S[1] < a_s1:
                        lo = 2 * PI + th_at(B, 4.8, ZFL + 0.02); hi = 2 * PI + th_at(B, 4.8, 5.32)
                        if hi < 2 * PI: hi += 2 * PI
                        outline('Входная дверь', DOOR_S[0], DOOR_S[1], lo, hi, 0.035, SEAM, o)
                        wdisc('Иллюминатор двери', 4.78, 2 * PI + TH_WIN, 0.18, WIN, o, 0.010)
                        p = np.array(B.pt(4.42, 2 * PI + th_at(B, 4.42, 4.25), -0.012))
                        box('Ручка двери', tuple(p), (0.06, 0.03, 0.18), STL, parent=o)
                if nm == 'низ левая':
                    for (h0, h1) in ((8.6, 9.4), (25.35, 25.95)):
                        if a_s0 < h0 and h1 < a_s1:
                            lo = 2 * PI + th_at(B, (h0 + h1) / 2, 2.45); hi = 2 * PI + th_at(B, (h0 + h1) / 2, 2.92)
                            outline('Люк багажного отсека', h0, h1, lo, hi, 0.025, SEAM, o)
# носовая часть: остекление штурмана
for root, cut in ((g_skin, False), (g_cut, True)):
    gnz = group('Остекление кабины штурмана', (2.0, 0, 0.3), root)
    B.patch('Стёкла кабины штурмана', 0.015, 1.15, -0.62, PI + 0.62, GL, parent=gnz, ns=16, nt=26)
    B.patch('Нижняя обшивка носа', 0.015, 1.15, PI + 0.62, 2 * PI - 0.62, SKIN[0], parent=gnz, ns=12, nt=8)
    B.patch('Стекло визира', 0.40, 0.80, 1.5 * PI - 0.13, 1.5 * PI + 0.13, GL, parent=gnz, ns=4, nt=4, inset=-0.004)
    for s in (0.30, 0.62, 0.92, 1.14):
        tube('Переплёт остекления', [B.pt(s, t, -0.012) for t in np.linspace(-0.62, PI + 0.62, 22)], 0.022, FRAMEG, seg=6, parent=gnz)
    for t in (-0.55, 0.15, 0.85, PI / 2, PI - 0.85, PI - 0.15, PI + 0.55):
        tube('Переплёт остекления', [B.pt(s, t, -0.012) for s in np.linspace(0.06, 1.15, 8)], 0.022, FRAMEG, seg=6, parent=gnz)
    cyl('Носовой огонь', (-0.02, 0, 3.94), (0.08, 0, 3.94), 0.035, DIAL, seg=10, parent=gnz)
    # фонарь кабины лётчиков
    gcn = group('Фонарь кабины лётчиков', (0, 0, 1.6), root)
    B.patch('Переплёт фонаря', CANOPY[0] + 0.004, CANOPY[1] - 0.004, CANOPY[2] + 0.004, CANOPY[3] - 0.004, FRAMEG, parent=gcn, ns=12, nt=18, inset=-0.002)
    PANES = [(2.16, 2.74, 0.78, 1.22), (2.16, 2.74, 1.30, 1.84), (2.16, 2.74, 1.92, 2.36), (2.80, 3.36, 0.70, 1.12), (2.80, 3.36, PI - 1.12, PI - 0.70),
             (3.42, 3.92, 0.70, 1.06), (3.42, 3.92, PI - 1.06, PI - 0.70), (2.80, 3.36, 1.26, 1.88)]
    for (a, b, c, d) in PANES:
        B.patch('Стекло фонаря', a, b, c, d, GL, parent=gcn, ns=5, nt=6, inset=-0.010)
# хвостовой огонь, антенны, приёмники давления
for root, cut in ((g_skin, False), (g_cut, True)):
    ga = group('Антенны и приёмники давления', (0, 0, 1.0), root)
    cyl('Хвостовой огонь', (-(LEN - 0.03), 0, 3.95), (-(LEN + 0.10), 0, 3.95), 0.04, DIAL, seg=10, parent=ga)
    for s, h in ((5.70, 0.55), (7.40, 0.60)):
        z0 = B.sec(s)[2] + B.sec(s)[1] / 2 - 0.01
        plate('Мачта антенны', [(-s, 0, z0), (-(s + 0.45), 0, z0), (-(s + 0.30), 0, z0 + h), (-(s + 0.18), 0, z0 + h)], 0.03, BLK, normal=(0, 1, 0), parent=ga)
    tube('Провод антенны', [(-5.94, 0, 5.66 + 0.55), (-7.6, 0, 5.66 + 0.60)], 0.006, BLK, seg=4, parent=ga)
    for s, h in ((6.40, 0.45), (34.85, 0.25)):
        z0 = B.sec(s)[2] - B.sec(s)[1] / 2 + 0.01
        plate('Подфюзеляжная антенна', [(-s, 0, z0), (-(s + 0.35), 0, z0), (-(s + 0.30), 0, z0 - h), (-(s + 0.20), 0, z0 - h)], 0.03, BLK, normal=(0, 1, 0), parent=ga)
    for sg in (1, -1):
        p = np.array(B.pt(1.65, ang(0.55, sg), -0.005))
        tube('Приёмник воздушного давления', [tuple(p), tuple(p + np.array([0.0, sg * 0.14, 0])), tuple(p + np.array([0.55, sg * 0.14, 0]))], 0.016, STL, seg=8, parent=ga)
# надписи: «АЭРОФЛОТ» над иллюминаторами и бортовой номер на хвостовой части
for root, cut in ((g_skin, False), (g_cut, True)):
    gt_ = group('Надписи', (0, 0, 0.9), root)
    for side in (1, -1):
        if cut and side > 0: continue
        text_on(B, 'АЭРОФЛОТ', side, 7.55, 5.10, 0.40, 0.075, gt_, BLUE, name='Надпись «АЭРОФЛОТ»')
        text_on(B, 'СССР-Л5400', side, 26.70, 4.98, 0.46, 0.08, gt_, BLUE, name='Бортовой номер')
EXT_SKIN = B.pt(9.0, 0.9)

# ---------------------------------------------------------------- обшивка крыла, гребни, лючки
def wpanel(W, title, u0, u1, x0, x1, face, mt, root, ex, nx=22, nu=None):
    return W.patch(title, u0, u1, x0, x1, face, mt, nx=nx, nu=nu, parent=root, explode=ex, gap=0.004)
WSPANS = [(1.45, YN), (YN, 6.90), (6.90, 10.45), (10.45, 13.80), (13.80, 17.0)]
for side in (1, -1):
    W = WS[side]; nmS = 'левая' if side > 0 else 'правая'
    for i, (u0, u1) in enumerate(WSPANS):
        for face in (1, -1):
            fn = 'верхняя' if face > 0 else 'нижняя'
            ex = W.normal((u0 + u1) / 2, 0.4, face) * 0.8 + np.array([0, side * 1.6, 0])
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and side > 0 and (face > 0 or i == 0): continue
                title = f'Обшивка крыла: {nmS} консоль, {fn} панель {i + 1}'
                x1 = 0.995 if i == 0 else XH
                p = wpanel(W, title, (0.72 if face < 0 else 1.35) if i == 0 else u0, u1, 0.0, x1, face, SKIN[(i + (face > 0)) % 3], root, ex)
                for a, b in ((4.92, 6.28), (10.40, 10.50), (16.80, 17.0)):
                    a_, b_ = max(a, u0), min(b, u1)
                    if b_ - a_ > 0.02: W.patch(title + ' (у задней кромки)', a_ - 0.004, b_ + 0.004, XH, 0.995, face, SKIN[0], nx=8, nu=2, parent=p)
                if face < 0 and i > 0:
                    for uc in np.linspace(u0 + 0.6, u1 - 0.6, 2):
                        W.patch('Лючок крыла', uc - 0.22, uc + 0.22, 0.30, 0.48, face, DOOR, nx=5, nu=3, inset=-0.004, parent=p)
                if face > 0 and i in (1, 2, 3):
                    uc = (u0 + u1) / 2; c = np.array(W.pt(uc, 0.40, 1)); n_ = W.normal(uc, 0.40, 1)
                    cyls('Горловина заправки топливом', [(tuple(c - n_ * 0.005), tuple(c + n_ * 0.012), 0.08)], DOOR, seg=12, parent=p)
                if i == 4:
                    W.solid(f'Законцовка крыла: {nmS} консоль', 16.99, YTIP, 0.0, 0.99, SKIN[0], parent=p, nx=14, nu=3)
    for u in FENCES:
        for root, cut in ((g_skin, False), (g_cut, True)):
            if cut and side > 0: continue
            xs = cos_space(0.0, 0.96, 18)
            bot = [W.pt(u, 0.05, -1), W.pt(u, 0.015, -1)] + [W.pt(u, x, 1) for x in xs]
            top = [tuple(np.array(W.pt(u, x, 1)) + np.array([0, 0, 0.20 - 0.12 * x])) for x in xs[::-1]] + [tuple(np.array(W.pt(u, 0.0, 1)) + np.array([0.05, 0, 0.07]))]
            plate('Аэродинамический гребень', [tuple(p) for p in bot] + top, 0.008, SKIN[0], normal=(0, 1, 0), parent=root, explode=(0, side * 1.5, 0.8))
# мотогондолы: губа воздухозаборника, передний капот, средняя и хвостовая части
for side in (1, -1):
    nmS = 'левая' if side > 0 else 'правая'
    ax = lambda s, side=side: (side * eaxis(s)[0], eaxis(s)[1])
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and side > 0: continue
        gn2 = group(f'Мотогондола {nmS}', (0, side * 1.2, -0.6), root)
        y0, z0 = ax(10.30)
        tube('Губа воздухозаборника', [(-10.29, y0 + 0.785 * math.cos(a), z0 + 0.785 * math.sin(a)) for a in np.linspace(0, 2 * PI, 40, endpoint=False)], 0.032, SKIN[2], seg=10, parent=gn2, closed=True)
        for nm, a, b, mt in (('Передний капот', 10.30, 12.60, SKIN[0]), ('Средняя часть мотогондолы', 12.62, 19.0, SKIN[1]), ('Хвостовая часть мотогондолы', 19.02, 25.10, SKIN[0])):
            pr = [(s, nac_r(s)) for s in np.linspace(a, b, max(3, int((b - a) / 0.6) + 2))]
            revolve(nm, pr, ax, mt, seg=40, parent=gn2, n=len(pr))
        for s0, s1 in ((13.0, 14.3), (15.0, 16.4)):
            sh = [(s, nac_r(s) + 0.006) for s in (s0, s1)]
            shell('Люк доступа к двигателю', sh, ax, DOOR, -PI / 2 - side * 0.95, -PI / 2 - side * 0.35, seg=6, parent=gn2)
        annulus_x('Срез мотогондолы', 25.10, ax(25.10), 0.385, 0.41, 0.02, SKIN[2], parent=gn2, seg=36)
# гондолы шасси
for side in (1, -1):
    P = BodyY(pod_tbl(side), p=2.1, n=60); nmS = 'левая' if side > 0 else 'правая'
    for root, cut in ((g_skin, False), (g_cut, True)):
        gp2 = group(f'Гондола шасси {nmS}', (0, side * 0.9, -0.9), root)
        P.patch('Носок гондолы', 15.2, 17.6, 0, 2 * PI, SKIN[1], parent=gp2, ns=12, nt=28)
        P.patch('Гондола шасси', 17.6, 22.4, -PI / 2 + 0.42, 1.5 * PI - 0.42, SKIN[0], parent=gp2, ns=8, nt=24)
        P.patch('Хвостовой обтекатель гондолы', 22.4, 23.05, 0, 2 * PI, SKIN[1], parent=gp2, ns=6, nt=28)
# оперение: обшивка, законцовки, флаг
FSPANS = [(4.30, 7.23), (7.23, 11.75)]
for i, (u0, u1) in enumerate(FSPANS):
    for face in (1, -1):
        for root, cut in ((g_skin, False), (g_cut, True)):
            if cut and face > 0: continue
            p = F.patch(f'Обшивка киля, {"левая" if face > 0 else "правая"} панель {i + 1}', u0, u1, 0.0, FXR, face, WHITE[(i + (face > 0)) % 2], nx=22, parent=root, explode=(0, face * 0.9, 0.5), gap=0.004)
            if i == 0: F.patch('Обшивка киля под рулём', u0, RUD[0] + 0.004, FXR, 0.995, face, WHITE[0], nx=8, nu=2, parent=p)
            if i == 1:
                F.patch('Обшивка киля над рулём', RUD[1] - 0.004, u1, FXR, 0.99, face, WHITE[0], nx=8, nu=2, parent=p)
                F.solid('Законцовка киля', u1 - 0.005, 11.90, 0.0, 0.99, WHITE[1], parent=p, nx=14, nu=2)
for side in (1, -1):
    S = TS[side]
    for i, (u0, u1) in enumerate(((0.95, 3.80), (3.80, 6.48))):
        for face in (1, -1):
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and side > 0 and face > 0: continue
                ex = S.normal((u0 + u1) / 2, 0.4, face) * 0.6 + np.array([0, side * 1.0, 0])
                p = S.patch(f'Обшивка стабилизатора: {"левая" if side > 0 else "правая"} половина, {"верхняя" if face > 0 else "нижняя"} панель {i + 1}', u0, u1, 0.0, SXR, face, SKIN[(i + (face > 0)) % 3], nx=20, parent=root, explode=ex, gap=0.004)
                if i == 0: S.patch('Обшивка у корня руля высоты', u0, ELV[0] + 0.004, SXR, 0.995, face, SKIN[0], nx=8, nu=2, parent=p)
                if i == 1:
                    S.patch('Обшивка у законцовки руля высоты', ELV[1] - 0.004, u1, SXR, 0.99, face, SKIN[0], nx=8, nu=2, parent=p)
                    if face > 0: S.solid('Законцовка стабилизатора', u1 - 0.005, 6.80, 0.0, 0.99, SKIN[0], parent=p, nx=12, nu=2)
def fin_decal(name, s0, s1, z0, z1, face, mt, parent, lift=0.006, n=4):
    V = []
    for z in np.linspace(z0, z1, n):
        le, c, off, t = F.st(z)
        for s in np.linspace(s0, s1, n): V.append(F.pt(z, (s - le) / c, face, -lift))
    Fq = grid_faces(n, n, flip=face < 0)
    return mesh(name, V, Fq, mt, parent=parent, smooth=False)
def fin_strokes(name, polys, w, face, mt, parent, lift=0.009):
    V = []; Fc = []
    for P_, cl in polys:
        for q in stroke(P_, w, cl):
            b = len(V)
            for qs, qz in q:
                le, c, off, t = F.st(qz); V.append(F.pt(qz, (qs - le) / c, face, -lift))
            Fc.append((b, b + 1, b + 2, b + 3) if face > 0 else (b + 3, b + 2, b + 1, b))
    return mesh(name, V, Fc, mt, parent=parent, smooth=False)
FL = (34.70, 36.25, 8.85, 9.85)
for face in (1, -1):
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and face > 0: continue
        gfl_ = group('Флаг СССР на киле', (0, face * 0.9, 0.5), root)
        fin_decal('Флаг', *FL, face, REDF, gfl_)
        # у древка (ближе к передней кромке) — звезда, серп и молот
        sx = FL[0] + 0.30; zt = FL[3] - 0.17
        c = np.array(F.pt(zt, (sx - F.st(zt)[0]) / F.st(zt)[1], face, -0.010))
        star('Звезда', c, (0, face, 0), (0, 0, 1), 0.075, GOLD, parent=gfl_, lift=0.0)
        zm = FL[3] - 0.45
        arc = [(sx + 0.15 * math.cos(math.radians(a)), zm + 0.15 * math.sin(math.radians(a))) for a in np.linspace(200, 400, 9)]
        fin_strokes('Серп и молот', [(arc, False), ([(sx - 0.13, zm - 0.14), (sx + 0.10, zm + 0.10)], False), ([(sx + 0.03, zm + 0.17), (sx + 0.17, zm + 0.03)], False)], 0.035, face, GOLD, gfl_)

# ---------------------------------------------------------------- аннотации для страницы самолёта (внешняя модель)
EXT = [
    ('Кабина штурмана', B.pt(0.55, PI / 2 - 0.5, -0.01), 'Остеклённый нос, как у бомбардировщика Ту-16. Штурман сидит в носу, ведёт счисление пути, работает с навигационным визиром и радиокомпасом.'),
    ('Кабина лётчиков', B.pt(2.9, PI / 2, -0.01), 'Экипаж пять человек: два лётчика, штурман, бортинженер и радист. Лётчики сидят рядом под фонарём, бортинженер и радист — за ними у своих пультов.'),
    ('Входная дверь', B.pt(4.8, 2 * PI + 0.2, -0.01), 'Входная дверь — на левом борту за кабиной экипажа. Пол салона высоко над землёй, поэтому к самолёту подают высокий трап.'),
    ('Салоны', B.pt(17.6, 2 * PI + TH_WIN, -0.02), 'Три салона. Первый устроен как купе: диваны стоят друг против друга, между ними столики. Над центропланом — буфет и гардероб. В первой серии было 50 мест.'),
    ('Воздухозаборник', (-10.25, YE + 0.2, 2.65 + 0.80), 'Круглые воздухозаборники стоят перед крылом у самого фюзеляжа. Короткий канал подводит воздух к компрессору двигателя АМ-3.'),
    ('Двигатели АМ-3', (-13.0, YE + 0.90, eaxis(13.0)[1]), 'Два турбореактивных АМ-3 конструкции А. А. Микулина тягой по 8700 кгс стоят в корне крыла: восьмиступенчатый осевой компрессор, 14 камер сгорания, двухступенчатая турбина. Длинные выхлопные трубы выводят струю за заднюю кромку крыла.'),
    ('Крыло', WS[-1].pt(11.0, 0.40, 1), 'Стреловидное крыло с отрицательным поперечным V взято с Ту-16. Кессон из двух лонжеронов с мягкими топливными баками, на каждой консоли два аэродинамических гребня.'),
    ('Закрылки и элероны', WS[1].pt(13.0, 0.85, 1), 'У фюзеляжа — двухсекционные закрылки, снаружи — элероны с триммерами.'),
    ('Шасси', (-SC, -(YG + 0.4), 1.15), 'Основные опоры с четырёхколёсными тележками убираются назад в гондолы на крыле. Передняя опора со спаренными колёсами убирается в нишу под кабиной.'),
    ('Оперение', F.pt(9.5, 0.40, 1), 'Стреловидный киль с рулём направления и стабилизатор с рулями высоты; на рулях — триммеры. На киле — флаг СССР.'),
]

# внутреннее оборудование не выходит за обвод фюзеляжа: вершины снаружи прижимаются к обшивке
def clamp_inside(margin):
    def f(o):
        me = o.data; ch = False
        for v in me.vertices:
            x, y, z = v.co; ss = -x
            if ss < 0.05 or ss > LEN - 0.05: continue
            w, h, zc = B.sec(ss); zt, zb = zc + h / 2 - margin, zc - h / 2 + margin
            zz = min(max(z, zb), zt); lim = max(half_w(ss, zz) - margin, 0.0)
            if abs(y) > lim or zz != z:
                v.co = (x, math.copysign(min(abs(y), lim), y), zz); ch = True
        if ch: me.update()
    return f
bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    r = o
    while r.parent is not None: r = r.parent
    if r.name[:2] in ('03', '04', '09'): clamp_inside(0.035)(o)
    elif r.name[:2] in ('01',) and ('балк' in o.name.lower() or 'Ниша' in o.name or 'днище' in o.name): clamp_inside(0.012)(o)

if os.environ.get('CHK'):
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        r = o
        while r.parent is not None: r = r.parent
        if r.name[:2] not in ('01', '02', '03', '04', '09', '11'): continue
        worst = 0; wp = None
        for v in o.data.vertices:
            q = o.matrix_world @ v.co; ss = -q.x
            if ss < 0.15 or ss > 38.4: continue
            w, h, zc = B.sec(ss); val = (abs(q.y) / (w / 2)) ** 2.03 + (abs(q.z - zc) / (h / 2)) ** 2.03
            if val > worst: worst, wp = val, (round(ss, 2), round(q.y, 2), round(q.z, 2))
        if worst > 1.0: print('OUT', round(worst, 2), r.name[:2], o.name, wp)
    tri = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
    by = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        r = o
        while r.parent is not None: r = r.parent
        by[r.name] = by.get(r.name, 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
    for kk, vv in sorted(by.items()): print(kk, vv)
    print('tris', tri)
    sys.exit(0)
finish(OUT, 'tu-104', EXT, {'01 • Фюзеляж: носовая и средняя часть', '02 • Хвостовая часть фюзеляжа', '04 • Пассажирские салоны',
                            '09 • Багажные отсеки и оборудование', '11 • Центроплан и рамы двигателей'}, 'tu-104')
