# Ту-154: среднемагистральный пассажирский самолёт ОКБ А. Н. Туполева (первый полёт 3 октября 1968 г.), три двухконтурных НК-8-2 в хвосте.
# Конструктивная модель со съёмной обшивкой. Обводы сняты с чертежа трёх видов (22,02 px/м): длина ≈47,6 м, размах 37,55 м,
# фюзеляж ≈3,9 × 3,8 м. Внутри: шпангоуты, стрингеры, пол, подпольные багажники, гермошпангоуты, центроплан и трёхлонжеронный
# кессон крыла с баками, предкрылки, трёхщелевые закрылки, интерцепторы, элероны с триммерами; три НК-8-2 (вентилятор, компрессоры,
# камера сгорания, турбины, смеситель; на боковых — реверс), S-образный канал среднего двигателя, ВСУ; кабина экипажа на
# четыре места, два салона 3+3, кухня, гардеробы, туалеты; Т-образное оперение; шасси с шестиколёсными тележками в гондолах на крыле.
# Расстановка шпангоутов, нервюр и агрегатов учебная.
# Запуск: python3 tu154.py -- <папка вывода>
#   tu-154-blender.glb — полная модель; tu-154.glb — внешний вид для страницы самолёта; tu-154-hs.json — аннотации.
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from jetlib import reset, mat, spline
from structlib import *

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/tu154'
os.makedirs(OUT, exist_ok=True)
reset()

# ---------------------------------------------------------------- материалы
WHITE = [mat('Окраска: белый верх', (0.93, 0.93, 0.92), 0.05, 0.30), mat('Окраска: белый верх, лист 2', (0.90, 0.90, 0.89), 0.05, 0.34)]
SKIN = [mat('Обшивка', (0.77, 0.78, 0.80), 0.85, 0.27), mat('Обшивка, лист 2', (0.71, 0.72, 0.74), 0.85, 0.31),
        mat('Обшивка, лист 3', (0.81, 0.81, 0.80), 0.82, 0.25)]
GREYP = [mat('Окраска: светло-серый низ', (0.70, 0.72, 0.74), 0.35, 0.42), mat('Окраска: светло-серый низ, лист 2', (0.66, 0.68, 0.70), 0.35, 0.45)]
BLUE = mat('Окраска: синяя полоса', (0.03, 0.10, 0.36), 0.1, 0.45)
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
FANM = mat('Лопатки вентилятора', (0.50, 0.52, 0.55), 0.95, 0.25)
HOT = mat('Жаровые трубы', (0.52, 0.42, 0.32), 0.8, 0.45)
HOT2 = mat('Выхлопная труба', (0.40, 0.34, 0.30), 0.85, 0.5)
PIPE = mat('Трубопроводы', (0.66, 0.46, 0.26), 0.85, 0.4)
WIRE = mat('Жгуты проводов', (0.20, 0.22, 0.18), 0.1, 0.7)
CAB = mat('Кабина', (0.30, 0.36, 0.34), 0.1, 0.65)
BLK = mat('Приборная доска', (0.06, 0.06, 0.07), 0.1, 0.5)
PANEL = mat('Пульты', (0.16, 0.18, 0.20), 0.2, 0.55)
DIAL = mat('Шкала прибора', (0.85, 0.85, 0.80), 0.0, 0.4)
LAMP = mat('Сигнальные табло', (0.95, 0.62, 0.15), 0.0, 0.3)
GL = mat('Остекление', (0.55, 0.68, 0.75), 0.0, 0.05, 0.30)
FRAMEG = mat('Переплёт остекления', (0.34, 0.35, 0.37), 0.7, 0.4)
TYRE = mat('Шина', (0.05, 0.05, 0.05), 0.0, 0.85)
HUB = mat('Колёсный диск', (0.58, 0.59, 0.61), 0.8, 0.35)
GEAR = mat('Стойки шасси', (0.62, 0.63, 0.65), 0.9, 0.28)
CHROME = mat('Шток амортизатора', (0.86, 0.87, 0.89), 1.0, 0.12)
TANK = mat('Кессон-бак', (0.45, 0.33, 0.20), 0.0, 0.8)
SEAL = mat('Герметик бака', (0.55, 0.42, 0.25), 0.0, 0.75)
EQ = mat('Оборудование', (0.25, 0.28, 0.27), 0.3, 0.55)
SEATC = mat('Обивка кресел', (0.12, 0.22, 0.45), 0.0, 0.85)
SEATW = mat('Чехлы подголовников', (0.92, 0.90, 0.84), 0.0, 0.8)
PLAST = mat('Пластик отделки', (0.80, 0.78, 0.72), 0.0, 0.6)
CARPET = mat('Ковровая дорожка', (0.42, 0.14, 0.12), 0.0, 0.9)
FLOOR = mat('Пол салона', (0.36, 0.31, 0.27), 0.0, 0.8)
WALL = mat('Обшивка салона и перегородки', (0.84, 0.81, 0.72), 0.0, 0.7)
GALLEY = mat('Кухонное оборудование', (0.70, 0.71, 0.72), 0.8, 0.3)
SEAT = mat('Кресла экипажа', (0.24, 0.22, 0.20), 0.3, 0.6)
CUSH = mat('Подушки кресел экипажа', (0.30, 0.22, 0.14), 0.0, 0.8)
BAG = [mat('Багаж', (0.40, 0.28, 0.16), 0.0, 0.8), mat('Багаж, 2', (0.22, 0.25, 0.30), 0.0, 0.8), mat('Багаж, 3', (0.50, 0.44, 0.34), 0.0, 0.8)]
NET = mat('Сетка багажника', (0.25, 0.24, 0.22), 0.2, 0.7)
WIN = mat('Иллюминатор', (0.10, 0.13, 0.17), 0.3, 0.12)
NAVR = mat('Аэронавигационный огонь, красный', (0.8, 0.05, 0.05), 0.0, 0.2, 0.8)
NAVG = mat('Аэронавигационный огонь, зелёный', (0.05, 0.7, 0.2), 0.0, 0.2, 0.8)
RED = REDF; WHT = WHITE[0]
BOXF = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]

# ---------------------------------------------------------------- вспомогательные построители (как в tu104.py)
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


for _ch, _g in {
    '8': lambda x, H: [(_arc(x + 0.31 * H, 0.75 * H, 0.24 * H, 0.25 * H, 0, 360, 16)[:-1], True), (_arc(x + 0.31 * H, 0.26 * H, 0.30 * H, 0.26 * H, 0, 360, 18)[:-1], True)],
    '2': lambda x, H: [(_arc(x + 0.31 * H, 0.70 * H, 0.29 * H, 0.30 * H, 160, -30, 12) + [(x + 0.02 * H, 0), (x + 0.62 * H, 0)], False)],
    '1': lambda x, H: [([(x + 0.12 * H, 0.78 * H), (x + 0.40 * H, H), (x + 0.40 * H, 0)], False)],
}.items(): GLYPH[_ch] = _g

def blade_sheets(name, s, axf, r0, r1, n, chord, stagger, material, parent=None, twist=0.35, phase=0.0, nr=3):
    """Лопатки одним листом (материал двусторонний): n лопаток, закрутка twist от корня к периферии."""
    y0, z0 = axf(s) if callable(axf) else axf; c = np.array([-s, y0, z0]); V = []; F = []
    for k in range(n):
        a = 2 * PI * k / n + phase
        er = np.array([0, math.cos(a), math.sin(a)]); et = np.array([0, -math.sin(a), math.cos(a)])
        b = len(V)
        for i, rr in enumerate(np.linspace(r0, r1, nr)):
            st = stagger + twist * (i / max(nr - 1, 1) - 0.5)
            cd = np.array([-math.cos(st), 0, 0]) + et * math.sin(st)
            V += [tuple(c + er * rr - cd * chord / 2), tuple(c + er * rr + cd * chord / 2)]
        F += [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for i in range(nr - 1)]
    return mesh(name, V, F, material, parent, smooth=False)

def lobed(name, s0, s1, axf, r_in, r_out, nl, material, parent, seg=72, nsx=6):
    """Лепестковый смеситель: радиус колеблется между r_in и r_out с nl лепестками, к срезу размах растёт."""
    y0, z0 = axf; V = []
    for i, s in enumerate(np.linspace(s0, s1, nsx)):
        t = i / (nsx - 1)
        for j in range(seg):
            a = 2 * PI * j / seg; rm = (r_in + r_out) / 2 + 0.5 * (r_out - r_in) * t * math.cos(nl * a)
            r = r_in + (rm - r_in) * 1.0 if t > 0 else (r_in + r_out) / 2
            V.append((-s, y0 + r * math.cos(a), z0 + r * math.sin(a)))
    return mesh(name, V, grid_faces(nsx, seg, closed_m=True), material, parent)

def bridge(name, A, Bp, material, parent=None, explode=None):
    """Полоса между двумя замкнутыми контурами одинаковой длины."""
    n = len(A); V = list(A) + list(Bp)
    F = [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)]
    return mesh(name, V, F, material, parent, explode=explode)

# ---------------------------------------------------------------- фюзеляж: (s, ширина, верх, низ) по чертежу
RAW = [(0.00, 0.10, 3.62, 3.42), (0.12, 0.55, 3.82, 3.20), (0.5, 1.10, 3.98, 2.98), (1.0, 1.59, 4.24, 2.72), (1.5, 2.04, 4.48, 2.55), (2.0, 2.41, 4.70, 2.40),
       (3.0, 3.04, 5.02, 2.16), (4.0, 3.41, 5.30, 2.02), (5.0, 3.68, 5.48, 1.92), (6.0, 3.86, 5.56, 1.84), (7.0, 3.90, 5.60, 1.79), (29.0, 3.90, 5.61, 1.79),
       (30.0, 3.90, 5.61, 1.90), (31.5, 3.88, 5.60, 2.05), (33.0, 3.75, 5.58, 2.27), (34.0, 3.55, 5.57, 2.43), (35.0, 3.30, 5.56, 2.58),
       (36.0, 3.00, 5.55, 2.76), (37.0, 2.65, 5.54, 2.95), (38.0, 2.30, 5.52, 3.14), (39.0, 1.95, 5.50, 3.36), (40.0, 1.62, 5.46, 3.59),
       (40.8, 1.38, 5.42, 3.80), (41.3, 1.24, 5.40, 3.92), (41.6, 1.10, 5.38, 4.02)]
# 23.12: хвостовая часть сверена с боковой проекцией «Tupolev Tu-154.png» из папки Форсажа: фюзеляж кончается срезом сопла
# среднего двигателя у s ≈ 41.3–41.6 м, нижний обвод поднимается к хвосту до z ≈ 3.9 м
B = Body([(s, w, t - b, (t + b) / 2) for s, w, t, b in RAW], p=2.05, n=500)
LEN = 41.6
ZC = B.sec(15)[2]; ZFL = 3.35; ZB = 2.12
SPLIT = 33.0; PBF = 5.55; PB = 34.6
def half_w(s, z):
    w, h, zc = B.sec(s); a, b = w / 2, h / 2; p = B.p
    v = 1 - abs((z - zc) / b) ** p
    return a * max(v, 0.0) ** (1 / p)
def ztop(s): w, h, zc = B.sec(s); return zc + h / 2
def zbot(s): w, h, zc = B.sec(s); return zc - h / 2

# ---------------------------------------------------------------- 01/02: силовой набор фюзеляжа
g_fus = group('01 • Фюзеляж: носовая и средняя часть', (2.5, 0, 2.8))
g_tail = group('02 • Хвостовая часть фюзеляжа', (-8.0, 0, 2.4))
f1 = group('Шпангоуты носовой и средней части', (0, 0, 1.2), g_fus); f2 = group('Стрингеры фюзеляжа', (0, 0, -1.0), g_fus)
f3 = group('Шпангоуты хвостовой части', (0, 0, 0.9), g_tail); f4 = group('Стрингеры хвостовой части', (0, 0, -0.7), g_tail)
STRONG_AT = {1.05: 'Шпангоут крепления обтекателя РЛС', 2.0: 'Шпангоут лобового остекления', 4.6: 'Шпангоут ниши передней опоры', PBF: 'Передний гермошпангоут кабины экипажа (дверь)',
             6.9: 'Шпангоут входной двери', 19.4: 'Силовой шпангоут переднего лонжерона центроплана', 21.8: 'Силовой шпангоут среднего лонжерона центроплана',
             24.1: 'Силовой шпангоут заднего лонжерона центроплана', 30.6: 'Шпангоут воздухозаборника среднего двигателя', SPLIT: 'Стыковой шпангоут хвостовой части',
             36.0: 'Силовой шпангоут переднего узла подвески двигателей', 37.6: 'Силовой шпангоут среднего лонжерона киля',
             39.0: 'Силовой шпангоут заднего лонжерона киля', 39.7: 'Силовой шпангоут заднего узла подвески среднего двигателя'}
FR_S = []
s = 0.55
while s < LEN - 0.35:
    if all(abs(s - a) > 0.26 for a in STRONG_AT) and abs(s - PB) > 0.26: FR_S.append(round(s, 3))
    s += 0.55
ALLFR = sorted(FR_S + list(STRONG_AT))
for i, s in enumerate(ALLFR):
    strong = s in STRONG_AT
    par = f3 if s > SPLIT + 0.01 else f1
    nm = STRONG_AT.get(s, f'Шпангоут {i + 1}')
    sg = (40 if strong else 28) if B.sec(s)[0] > 2.0 else (28 if strong else 20)
    B.ring(nm, s, 0.16 if strong else 0.075, 0.05 if strong else 0.022, STL if strong else FR, seg=sg, parent=par)
STR_TH = [2 * PI * k / 30 + PI / 60 for k in range(30)]
def stringer_pts(name, th, ss, parent, h, b):
    r = 1.9; dth = b / 2 / r; V = []
    for s in ss: V += [B.pt(s, th - dth, 0.004), B.pt(s, th + dth, 0.004), B.pt(s, th + dth, h), B.pt(s, th - dth, h)]
    n = len(ss)
    F = [(i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k) for i in range(n - 1) for k in range(4)]
    F += [(0, 1, 2, 3), tuple((n - 1) * 4 + k for k in (3, 2, 1, 0))]
    return mesh(name, V, F, FR, parent, smooth=False)
SS_F = list(np.linspace(0.6, 7.0, 9)) + [18.0, 29.0, 31.5, SPLIT - 0.03]
SS_T = list(np.linspace(SPLIT + 0.03, LEN - 0.5, 9))
for th in STR_TH:
    stringer_pts('Стрингер', th, SS_F, f2, 0.045, 0.022)
    stringer_pts('Стрингер хвостовой части', th, SS_T, f4, 0.035, 0.018)
# гермошпангоуты
gpb = group('Задний гермошпангоут', (-1.0, 0, 0), g_tail)
w, h, zc = B.sec(PB); V = []; F = []; nr, na = 6, 32
for i in range(nr + 1):
    r = i / nr
    for j in range(na):
        a = 2 * PI * j / na
        V.append((-(PB - 0.6 * (1 - r * r)), (w / 2 - 0.05) * r * math.cos(a), zc + (h / 2 - 0.05) * r * math.sin(a)))
for i in range(nr):
    for j in range(na):
        a = i * na + j; b = i * na + (j + 1) % na; F.append((a, b, b + na, a + na))
mesh('Сферическое днище гермошпангоута', V, F, WALL, parent=gpb)
B.ring('Опорное кольцо гермошпангоута', PB, 0.18, 0.06, STL, seg=40, parent=gpb)
rs = []
for k in range(12):
    a = 2 * PI * k / 12
    rs.append(((-(PB - 0.55), 0.12 * math.cos(a), zc + 0.12 * math.sin(a)), (-(PB - 0.02), (w / 2 - 0.15) * math.cos(a), zc + (h / 2 - 0.15) * math.sin(a)), 0.025))
cyls('Радиальные стойки днища', rs, STL, seg=6, parent=gpb)
# пол салона и кабины, балки
gfl = group('Пол и балки пола', (0, 0, -1.5), g_fus)
fl = []
for s in ALLFR:
    if 1.9 <= s <= PB - 0.2:
        hw = half_w(s, ZFL - 0.08) - 0.03
        fl.append(((-s, 0, ZFL - 0.09), (0.045, 2 * hw, 0.15)))
boxes('Поперечные балки пола', fl, FR, parent=gfl)
boxes('Продольные балки и рельсы кресел', [((-18.2, yy, ZFL - 0.03), (30.4, 0.05, 0.05)) for yy in (-1.3, -0.65, 0.65, 1.3)] +
      [((-19.9, yy, ZFL + 0.022), (26.0, 0.03, 0.02)) for yy in (-1.42, -0.55, 0.55, 1.42)], STL, parent=gfl)
st_ = []
for s in ALLFR:
    if 7.4 <= s <= 33.0 and not (17.5 < s < 24.5):
        for yy in (-0.9, 0.9):
            st_.append(((-s, yy, ZFL - 0.17), (-s, yy * 1.25, max(zbot(s) + 0.25, ZB + 0.05)), 0.02))
cyls('Стойки пола', st_, FR, seg=5, parent=gfl)
for sg in (1, -1):
    tube('Тяги управления рулями', [(-3.0, sg * 0.25, ZFL - 0.25), (-5.0, sg * 1.45, ZFL - 0.25), (-33.0, sg * 1.45, ZFL - 0.25), (-34.0, sg * 0.5, 4.6),
                                     (-36.5, sg * 0.25, 5.9)], 0.016, STL, seg=5, parent=gfl, n=24)
    cyls('Направляющие ролики тяг', [((-s, sg * 1.38, ZFL - 0.25), (-s, sg * 1.52, ZFL - 0.25), 0.035) for s in np.arange(6.0, 33.0, 2.2)], STL, seg=8, parent=gfl)
    tube('Жгуты проводов', [(-4.6, sg * 1.05, 4.95), (-6.5, sg * 1.30, 4.98), (-33.0, sg * 1.30, 4.98), (-34.4, sg * 1.1, 4.8)], 0.035, WIRE, seg=6, parent=gfl, n=12)
    tube('Трубопровод системы кондиционирования', [(-25.0, sg * 0.6, 2.55), (-24.6, sg * 1.2, 2.95), (-20.0, sg * 1.4, 3.0), (-8.0, sg * 1.4, 3.0)], 0.07, DUCT, seg=8, parent=gfl, n=12)

def bulkhead(name, s, yd, zd, mt, parent, z0=ZFL, inset=0.06):
    """Поперечная перегородка по сечению фюзеляжа от уровня пола z0 с дверным проёмом шириной 2·yd и высотой zd (yd=0 — глухая)."""
    zt = ztop(s) - inset
    zs = list(np.linspace(z0, zt - 0.01, 10))
    for sg in (1, -1):
        pts = [(-s, sg * yd, z0)] + [(-s, sg * max(half_w(s, z) - inset, yd + 0.02), z) for z in zs] + [(-s, 0, zt)]
        if yd > 0: pts += [(-s, 0, z0 + zd), (-s, sg * yd, z0 + zd)]
        else: pts += [(-s, 0, z0)]
        plate(name, pts, 0.04, mt, normal=(1, 0, 0), parent=parent)

def dials(name, items, parent, r=0.035, mt=None):
    cs = []
    for c, n in items:
        c = np.array(c, float); n = np.array(n, float); n /= np.linalg.norm(n)
        cs.append((tuple(c - n * 0.004), tuple(c + n * 0.012), r))
    return cyls(name, cs, mt or DIAL, seg=10, parent=parent)

def panel_dials(c, n, right, up, nx, ny, dx, dy):
    c = np.array(c, float); right = np.array(right, float); up = np.array(up, float)
    return [(tuple(c + right * (i - (nx - 1) / 2) * dx + up * (j - (ny - 1) / 2) * dy), n) for i in range(nx) for j in range(ny)]

def crew_seat(nm, s, y, z, parent, face=(1, 0), back=0.75):
    fx, fy = face; d = np.array([fx, fy, 0.0]); side = np.array([-fy, fx, 0.0]); c = np.array([-s, y, z])
    obox(nm + ': сиденье', c + np.array([0, 0, 0.42]), d, side, (0.50, 0.50, 0.10), SEAT, parent=parent)
    obox(nm + ': подушка', c + np.array([0, 0, 0.49]), d, side, (0.46, 0.46, 0.06), CUSH, parent=parent)
    obox(nm + ': спинка', c - d * 0.25 + np.array([0, 0, 0.47 + back / 2]), d + np.array([0, 0, 0.18]), side, (0.08, 0.48, back), SEAT, parent=parent)
    obox(nm + ': подушка спинки', c - d * 0.20 + np.array([0, 0, 0.50 + back / 2]), d + np.array([0, 0, 0.18]), side, (0.05, 0.42, back - 0.12), CUSH, parent=parent)
    for sg in (1, -1):
        obox(nm + ': подлокотник', c + side * sg * 0.27 + np.array([0, 0, 0.66]), d, side, (0.42, 0.05, 0.05), SEAT, parent=parent)
    cyl(nm + ': стойка', tuple(c + np.array([0, 0, 0.02])), tuple(c + np.array([0, 0, 0.40])), 0.05, STL, seg=10, parent=parent)
    obox(nm + ': салазки', c + np.array([0, 0, 0.02]), d, side, (0.55, 0.42, 0.04), STL, parent=parent)

# ---------------------------------------------------------------- 03: кабина экипажа
g_cab = group('03 • Кабина экипажа', (4.0, 0, 2.8))
ZCK = ZFL
pts = [(-1.9, half_w(1.9, ZCK) - 0.05, ZCK), (-PBF, half_w(PBF, ZCK) - 0.05, ZCK), (-PBF, -(half_w(PBF, ZCK) - 0.05), ZCK), (-1.9, -(half_w(1.9, ZCK) - 0.05), ZCK)]
plate('Пол кабины экипажа', pts, 0.03, CAB, parent=g_cab)
gp = group('Места лётчиков', (0.6, 0, 0.4), g_cab)
SP = 3.30
obox('Приборная доска лётчиков', (-2.42, 0, ZCK + 1.00), (1, 0, 0.18), (0, 1, 0), (0.07, 1.75, 0.55), BLK, parent=gp)
obox('Козырёк приборной доски', (-2.52, 0, ZCK + 1.30), (0, 0, 1), (0, 1, 0), (0.30, 1.65, 0.04), BLK, parent=gp)
dl = []
for yy in (0.52, -0.52): dl += panel_dials((-2.465, yy, ZCK + 1.00), (1, 0, 0.18), (0, 1, 0), (0, 0, 1), 4, 3, 0.115, 0.15)
dials('Пилотажно-навигационные приборы', dl, gp, r=0.042)
dials('Указатели работы двигателей', panel_dials((-2.465, 0, ZCK + 1.02), (1, 0, 0.18), (0, 1, 0), (0, 0, 1), 3, 4, 0.10, 0.11), gp, r=0.033)
boxes('Сигнальные табло', [((-2.47, yy, ZCK + 1.255), (0.02, 0.06, 0.03)) for yy in np.linspace(-0.75, 0.75, 14)], LAMP, parent=gp)
obox('Центральный пульт', (-2.95, 0, ZCK + 0.40), (1, 0, 0), (0, 1, 0), (1.00, 0.36, 0.75), PANEL, parent=gp)
obox('Верх центрального пульта', (-2.70, 0, ZCK + 0.80), (1, 0, -0.35), (0, 1, 0), (0.55, 0.34, 0.05), BLK, parent=gp)
for k, yy in enumerate((0.09, 0.0, -0.09)):
    cyl('Рычаг управления двигателем', (-2.78, yy, ZCK + 0.84), (-2.60, yy, ZCK + 1.02), 0.012, STL, seg=8, parent=gp)
    box('Рукоять РУД', (-2.60, yy, ZCK + 1.03), (0.05, 0.05, 0.05), BLK, parent=gp)
for yy in (0.13, -0.13):
    cyl('Рычаг реверса', (-2.92, yy, ZCK + 0.80), (-2.85, yy, ZCK + 0.95), 0.01, STL, seg=6, parent=gp)
    cyl('Рычаг закрылков и интерцепторов', (-3.18, yy, ZCK + 0.80), (-3.10, yy, ZCK + 0.92), 0.012, STL, seg=6, parent=gp)
obox('Верхний пульт', (-2.95, 0, ztop(2.95) - 0.12), (1, 0, -0.4), (0, 1, 0), (1.10, 0.70, 0.07), PANEL, parent=gp)
dials('Переключатели верхнего пульта', panel_dials((-2.95, 0, ztop(2.95) - 0.165), (0.4, 0, -1), (0, 1, 0), (1, 0, 0), 6, 4, 0.10, 0.22), gp, r=0.018, mt=LAMP)
for yy in (0.54, -0.54):
    crew_seat('Кресло командира' if yy > 0 else 'Кресло второго лётчика', SP, yy, ZCK, gp)
    cyl('Штурвальная колонка', (-2.62, yy, ZCK + 0.05), (-2.72, yy, ZCK + 0.80), 0.04, BLK, seg=10, parent=gp)
    tube('Штурвал', [(-2.74, yy - 0.19, ZCK + 0.95), (-2.75, yy - 0.18, ZCK + 0.82), (-2.76, yy, ZCK + 0.80), (-2.75, yy + 0.18, ZCK + 0.82), (-2.74, yy + 0.19, ZCK + 0.95)], 0.018, BLK, seg=8, parent=gp, n=14)
    obox('Кнопочная панель штурвала', (-2.76, yy, ZCK + 0.84), (1, 0, 0), (0, 1, 0), (0.04, 0.12, 0.06), PANEL, parent=gp)
    for dy in (-0.13, 0.13):
        obox('Педаль', (-2.48, yy + dy, ZCK + 0.16), (1, 0, 0.5), (0, 1, 0), (0.05, 0.10, 0.24), STL, parent=gp)
    sg = 1 if yy > 0 else -1; yb_ = sg * (half_w(3.2, ZCK + 0.6) - 0.16)
    obox('Боковой пульт лётчика', (-3.2, yb_, ZCK + 0.60), (1, 0, 0), (0, 1, 0), (1.0, 0.22, 0.10), PANEL, parent=gp)
    dials('Переключатели бокового пульта', [((-2.85 - 0.12 * i, yb_, ZCK + 0.66), (0, 0, 1)) for i in range(6)], gp, r=0.02)
    cyl('Рукоятка управления передним колесом', (-2.95, yb_ - sg * 0.04, ZCK + 0.66), (-2.95, yb_ - sg * 0.04, ZCK + 0.80), 0.02, BLK, seg=8, parent=gp)
    cyl('Кислородная маска', (-3.7, sg * (half_w(3.7, ZCK + 1.25) - 0.12), ZCK + 1.25), (-3.7, sg * (half_w(3.7, ZCK + 1.25) - 0.05), ZCK + 1.25), 0.06, EQ, seg=10, parent=gp)
# штурман слева за командиром, бортинженер справа за вторым лётчиком
ge_ = group('Места штурмана и бортинженера', (0, 0, 0.6), g_cab)
crew_seat('Кресло штурмана', 4.5, 0.85, ZCK, ge_, face=(0, 1))
yn = half_w(4.5, ZCK + 0.95) - 0.14
obox('Приборная доска штурмана', (-4.5, yn, ZCK + 1.00), (0, -1, 0.2), (1, 0, 0), (0.08, 1.0, 0.70), BLK, parent=ge_)
dials('Навигационные приборы', panel_dials((-4.5, yn - 0.045, ZCK + 1.0), (0, -1, 0.2), (1, 0, 0), (0, 0, 1), 5, 3, 0.17, 0.18), ge_, r=0.045)
obox('Индикатор радиолокатора', (-4.5, yn - 0.12, ZCK + 0.80), (0, -1, 0.5), (1, 0, 0), (0.25, 0.30, 0.25), EQ, parent=ge_)
box('Стол штурмана', (-4.5, yn - 0.28, ZCK + 0.72), (0.95, 0.38, 0.04), PANEL, parent=ge_)
crew_seat('Кресло бортинженера', 4.4, -0.85, ZCK, ge_, face=(0, -1))
yb = -(half_w(4.4, ZCK + 0.95) - 0.14)
obox('Пульт бортинженера', (-4.4, yb, ZCK + 1.05), (0, 1, 0.15), (1, 0, 0), (0.08, 1.15, 0.95), BLK, parent=ge_)
dials('Приборы контроля двигателей и систем', panel_dials((-4.4, yb + 0.045, ZCK + 1.08), (0, 1, 0.15), (1, 0, 0), (0, 0, 1), 6, 4, 0.16, 0.2), ge_)
obox('Стол бортинженера с РУД', (-4.4, yb + 0.25, ZCK + 0.72), (1, 0, 0), (0, 1, 0), (1.0, 0.40, 0.05), PANEL, parent=ge_)
for k in range(3): cyl('Рычаг управления двигателем бортинженера', (-4.2 + 0.12 * k, yb + 0.28, ZCK + 0.74), (-4.25 + 0.12 * k, yb + 0.28, ZCK + 0.90), 0.012, STL, seg=6, parent=ge_)
crew_seat('Откидное кресло проверяющего', 4.75, 0.0, ZCK, ge_, back=0.6)
boxes('Стеллажи радиооборудования', [((-5.15, 1.2, ZCK + 0.9), (0.45, 0.55, 1.6)), ((-5.15, -1.2, ZCK + 0.9), (0.45, 0.55, 1.6))], EQ, parent=g_cab)
bulkhead('Перегородка кабины экипажа', PBF, 0.35, 1.85, WALL, g_cab)
box('Дверь кабины экипажа', (-PBF + 0.05, 0.0, ZCK + 0.93), (0.04, 0.68, 1.84), PLAST, parent=g_cab)
EXT_CAB = (-3.0, 0, ZCK + 1.6)

# ---------------------------------------------------------------- 04: пассажирские салоны
g_sal = group('04 • Пассажирские салоны', (0, 0, 5.4))
pts = [(s, half_w(s, ZFL) - 0.04) for s in (PBF + 0.05, 33.2)]
plate('Пол салонов', [(-pts[0][0], pts[0][1], ZFL), (-pts[1][0], pts[1][1], ZFL), (-pts[1][0], -pts[1][1], ZFL), (-pts[0][0], -pts[0][1], ZFL)], 0.025, FLOOR, parent=g_sal)
plate('Ковровая дорожка', [(-5.7, 0.26, ZFL + 0.016), (-33.0, 0.26, ZFL + 0.016), (-33.0, -0.26, ZFL + 0.016), (-5.7, -0.26, ZFL + 0.016)], 0.006, CARPET, parent=g_sal)
CUS = []; BK = []; CV = []; LG = []; ARM = []; NSEAT = [0]
YS = (0.53, 1.01, 1.49)
def triple(s, sg):
    """Блок из трёх кресел: подушки, спинки, чехлы, подлокотники, ножки."""
    z = ZFL; yc = sg * YS[1]
    CUS.append(((-s, yc, z + 0.44), (0.48, 1.42, 0.14)))
    for yy in YS:
        BK.append(((-(s + 0.24), sg * yy, z + 0.80), (0.12, 0.44, 0.66)))
        CV.append(((-(s + 0.17), sg * yy, z + 1.03), (0.02, 0.34, 0.20)))
    for yy in (0.28, 0.77, 1.25, 1.73): ARM.append(((-(s + 0.02), sg * yy, z + 0.62), (0.48, 0.045, 0.06)))
    for yy in (0.64, 1.38): LG.append(((-s, sg * yy, z + 0.19), (0.40, 0.05, 0.36)))
    NSEAT[0] += 3
ROWS1 = [8.0 + 0.81 * k for k in range(9)]
ROWS2 = [18.35 + 0.81 * k for k in range(18)]
for s in ROWS1 + ROWS2:
    for sg in (1, -1): triple(s, sg)
boxes('Кресла: подушки', CUS, SEATC, parent=g_sal)
boxes('Кресла: спинки', BK, SEATC, parent=g_sal)
boxes('Кресла: чехлы подголовников', CV, SEATW, parent=g_sal)
boxes('Кресла: подлокотники', ARM, PLAST, parent=g_sal)
boxes('Кресла: каркасы и ножки', LG, STL, parent=g_sal)
RK = []
for a, b in ((7.6, 15.6), (18.0, 33.0)):
    for sg in (1, -1):
        RK.append(((-(a + b) / 2, sg * 1.42, ZFL + 1.72), (b - a, 0.46, 0.03)))
        RK.append(((-(a + b) / 2, sg * 1.20, ZFL + 1.66), (b - a, 0.03, 0.14)))
boxes('Багажные полки', RK, PLAST, parent=g_sal)
boxes('Плафоны освещения', [((-(a + b) / 2, sg * 0.75, ZFL + 2.02), (b - a, 0.12, 0.03)) for a, b in ((7.6, 15.6), (18.0, 33.0)) for sg in (1, -1)], SEATW, parent=g_sal)
gpw = group('Перегородки, кухня, гардеробы и туалеты', (0, 0, 0.6), g_sal)
bulkhead('Перегородка переднего салона', 7.55, 0.40, 1.95, WALL, gpw)
bulkhead('Перегородка между салонами', 15.85, 0.40, 1.95, WALL, gpw)
bulkhead('Перегородка заднего салона', 17.95, 0.40, 1.95, WALL, gpw)
bulkhead('Задняя перегородка салона', 33.15, 0.40, 1.95, WALL, gpw)
# передний вестибюль: справа кухня-буфет и туалет, слева гардероб у входной двери
boxes('Передний туалет', [((-6.15, -1.10, ZFL + 1.0), (1.1, 0.04, 2.0)), ((-5.62, -1.45, ZFL + 1.0), (0.04, 0.7, 2.0)), ((-6.68, -1.45, ZFL + 1.0), (0.04, 0.7, 2.0))], WALL, parent=gpw)
cyl('Унитаз', (-6.2, -1.45, ZFL), (-6.2, -1.45, ZFL + 0.42), 0.18, WALL, seg=12, parent=gpw)
box('Умывальник', (-5.85, -1.55, ZFL + 0.85), (0.35, 0.30, 0.12), GALLEY, parent=gpw)
boxes('Передний буфет', [((-7.15, -1.30, ZFL + 0.50), (0.7, 0.55, 1.0)), ((-7.15, -1.40, ZFL + 1.55), (0.7, 0.35, 0.6))], GALLEY, parent=gpw)
boxes('Гардероб у передней двери', [((-7.35, 1.05, ZFL + 1.0), (0.04, 0.9, 2.0)), ((-7.0, 1.48, ZFL + 1.0), (0.7, 0.04, 2.0))], WALL, parent=gpw)
# между салонами: средняя дверь, кухня справа, гардероб слева
gk_ = group('Кухня', (0, -0.6, 0), gpw)
boxes('Кухня: шкафы и плиты', [((-16.9, -1.28, ZFL + 0.50), (1.9, 0.60, 1.0)), ((-16.9, -1.42, ZFL + 1.60), (1.9, 0.36, 0.60))], GALLEY, parent=gk_)
box('Кухня: столешница', (-16.9, -1.22, ZFL + 1.015), (1.9, 0.70, 0.03), STL, parent=gk_)
boxes('Кухня: тележки и контейнеры', [((-(16.25 + 0.42 * k), -1.25, ZFL + 0.47), (0.34, 0.52, 0.84)) for k in range(4)], SEATW, parent=gk_)
cyl('Кипятильник', (-17.5, -1.3, ZFL + 1.03), (-17.5, -1.3, ZFL + 1.40), 0.12, STL, seg=12, parent=gk_)
gw_ = group('Гардероб', (0, 0.6, 0), gpw)
boxes('Гардероб: стенки', [((-16.35, 1.15, ZFL + 1.0), (0.04, 0.8, 2.0)), ((-16.9, 1.10, ZFL + 1.0), (1.1, 0.04, 2.0))], WALL, parent=gw_)
cyl('Штанга вешалок', (-16.4, 1.45, ZFL + 1.75), (-17.4, 1.45, ZFL + 1.75), 0.015, STL, seg=8, parent=gw_)
boxes('Одежда на вешалках', [((-(16.5 + 0.28 * k), 1.45, ZFL + 1.30), (0.12, 0.44, 0.85 + 0.1 * (k % 3))) for k in range(4)], BAG[1], parent=gw_)
# задние туалеты и кладовая
gwc = group('Задние туалеты', (0, 0, 0), gpw)
for sg in (1, -1):
    boxes('Стенки туалета', [((-34.0, sg * 0.42, ZFL + 0.95), (1.5, 0.04, 1.9)), ((-34.7, sg * 0.9, ZFL + 0.95), (0.04, 1.0, 1.9))], WALL, parent=gwc)
    cyl('Унитаз', (-34.2, sg * 0.95, ZFL), (-34.2, sg * 0.95, ZFL + 0.42), 0.18, WALL, seg=12, parent=gwc)
    box('Умывальник', (-33.55, sg * 1.15, ZFL + 0.85), (0.40, 0.36, 0.12), GALLEY, parent=gwc)
    box('Зеркало', (-33.55, sg * 1.25, ZFL + 1.25), (0.38, 0.02, 0.38), GL, parent=gwc)
for sg in (1, -1):
    tube('Воздуховод системы кондиционирования', [(-5.7, sg * 0.8, ZFL + 2.05), (-33.0, sg * 0.8, ZFL + 2.05)], 0.07, WALL, seg=8, parent=g_sal)
HS_SAL = (-24.0, 0.0, ZFL + 1.3)

# ---------------------------------------------------------------- 09: багажные отсеки и оборудование под полом
g_low = group('09 • Багажные отсеки и оборудование', (0, 0, -4.4))
for nm, a, b in (('передний', 7.7, 16.6), ('задний', 27.9, 32.6)):
    gb = group(f'Багажный отсек {nm}', (0, 0, 0), g_low)
    hw0, hw1 = half_w(a, ZB) - 0.04, half_w(b, ZB) - 0.04
    plate(f'Пол багажного отсека ({nm})', [(-a, hw0, ZB), (-b, hw1, ZB), (-b, -hw1, ZB), (-a, -hw0, ZB)], 0.03, FLOOR, parent=gb)
    for s in (a, b): plate('Стенка багажного отсека', [(-s, half_w(s, z) - 0.05, z) for z in np.linspace(ZB, ZFL - 0.17, 5)] + [(-s, -(half_w(s, z) - 0.05), z) for z in np.linspace(ZFL - 0.17, ZB, 5)], 0.03, WALL, normal=(1, 0, 0), parent=gb)
    items = []; k = 0
    for s in np.arange(a + 0.45, b - 0.35, 0.62):
        for yy in (-0.8, -0.27, 0.27, 0.8):
            k += 1
            if (k * 7) % 5 == 0: continue
            L = 0.52 + 0.08 * (k % 3); Wd = 0.36 + 0.06 * ((k * 5) % 3); Hh = 0.22 + 0.06 * (k % 4)
            items.append(((-s, yy, ZB + 0.015 + Hh / 2), (L, Wd, Hh)))
            if k % 3 == 0: items.append(((-s, yy, ZB + 0.015 + Hh + 0.12), (L * 0.85, Wd * 0.9, 0.24)))
    for m_ in range(3): boxes('Багаж', items[m_::3], BAG[m_], parent=gb)
    for zz in (ZB + 0.35, ZB + 0.70):
        boxes('Швартовочная сетка', [((-(a + b) / 2, sg * 1.12, zz), (b - a - 0.1, 0.015, 0.015)) for sg in (1, -1)], NET, parent=gb)
gq = group('Оборудование под полом', (0, 0, 0), g_low)
boxes('Блоки радиоэлектронного оборудования', [((-5.0 - 0.6 * k, sg * 0.55, 2.75), (0.5, 0.45, 0.5)) for k in range(4) for sg in (1, -1)], EQ, parent=gq)
boxes('Аккумуляторные батареи', [((-33.2 - 0.45 * k, 0.55, 2.55), (0.40, 0.32, 0.28)) for k in range(3)], EQ, parent=gq)
cyls('Баллоны кислородной системы', [((-33.0 - 0.5 * k, -0.25, 2.55), (-33.0 - 0.5 * k, -0.95, 2.55), 0.11) for k in range(3)], STL, seg=12, parent=gq)
boxes('Блоки системы кондиционирования', [((-25.6, 0.0, 2.75), (1.4, 1.6, 0.5))], EQ, parent=gq)
cyls('Гидроаккумуляторы', [((-17.0, 0.6, 2.4), (-17.0, 0.6, 3.0), 0.13), ((-17.0, -0.6, 2.4), (-17.0, -0.6, 3.0), 0.13)], STL, seg=14, parent=gq)
HS_LOW = (-12.0, 0.0, 2.5)

# ---------------------------------------------------------------- крыло: геометрия
class CSurf(Surf):
    """Поверхность с более редкой сеткой по размаху."""
    def patch(self, name, u0, u1, x0, x1, face, material, nu=None, **kw):
        return Surf.patch(self, name, u0, u1, x0, x1, face, material, nu=nu or max(2, int(abs(u1 - u0) / 0.6) + 2), **kw)
    def solid(self, name, u0, u1, x0, x1, material, nu=None, **kw):
        return Surf.solid(self, name, u0, u1, x0, x1, material, nu=nu or max(2, int(abs(u1 - u0) / 0.9) + 2), **kw)
    def spar(self, name, xc, u0, u1, material, inset=0.004, web=0.008, flange=0.05, parent=None, explode=None):
        us = sorted(set(list(np.linspace(u0, u1, max(2, int(abs(u1 - u0) / 1.2) + 2))) + [u for u in self.S[:, 0] if min(u0, u1) < u < max(u0, u1)]))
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
def wz(y): return 2.20 + max(abs(y) - 1.95, 0) * 0.0175
def LEw(y): return float(np.interp(y, [0.0, 1.95, 18.0, 18.77], [17.95, 17.95, 30.60, 31.30]))
def TEw(y): return float(np.interp(y, [0.0, 1.95, 7.0, 18.0, 18.77], [27.60, 27.60, 29.15, 33.42, 33.60]))
WY = [0.0, 1.95, 4.0, 7.0, 10.0, 14.0, 18.0, 18.77]
WT = {0.0: 0.12, 1.95: 0.12, 4.0: 0.117, 7.0: 0.113, 10.0: 0.108, 14.0: 0.103, 18.0: 0.10, 18.77: 0.09}
WING = [(y, LEw(y), TEw(y) - LEw(y), wz(y), WT[y]) for y in WY]
YR = 1.95; YTIP = 18.77; XS = (0.15, 0.40, 0.64); XH = 0.70; YG = 5.65
FLAPS = [(2.05, 5.02), (6.28, 12.62)]; AIL = (12.75, 18.05); AIL_TAB = (13.1, 14.7)
SLATS = [(4.2, 8.9), (9.0, 13.6), (13.7, 18.3)]
SPOIL = [(2.3, 4.9, 'Внутренний интерцептор'), (6.5, 9.4, 'Средний интерцептор'), (9.5, 12.4, 'Внешний интерцептор')]
WS = {s_: CSurf(WING, side=s_) for s_ in (1, -1)}

# ---------------------------------------------------------------- 11: центроплан
g_cw = group('11 • Центроплан', (0, 0, -3.0))
for side in (1, -1):
    W = WS[side]
    for xc, nm in zip(XS, ('Передний', 'Средний', 'Задний')): W.spar(f'{nm} лонжерон центроплана', xc, 0.0, YR, STL, flange=0.18, parent=g_cw)
    for u in ((0.03, 0.98) if side > 0 else (0.98,)): W.rib('Нервюра центроплана', u, 0.02, 0.70, FR, thick=0.018, parent=g_cw, nx=10)
    if side > 0: rib_holes(W, 0.98, (0.27, 0.52), 'Отверстия облегчения', g_cw, kr=0.28)
    W.rib('Бортовая нервюра', YR, 0.0, 0.70, STL, thick=0.05, parent=g_cw, nx=12)
    Wk = CSurf([(u, le, c, z, t * 0.82) for (u, le, c, z, t) in WING], side=side)
    Wk.solid('Бак центроплана', 0.05, YR - 0.05, XS[0] + 0.02, XS[2] - 0.02, TANK, parent=g_cw, nu=3, nx=8)
    for face in (1, -1): wing_stringer(W, 0.28, face, 0.05, YR, g_cw, h=0.03, b=0.02, name='Стрингер центроплана'); wing_stringer(W, 0.52, face, 0.05, YR, g_cw, h=0.03, b=0.02, name='Стрингер центроплана')
HS_CW = (-22.0, 0.0, 2.2)

# ---------------------------------------------------------------- 05/06: консоли крыла
def track(W, u, nm, parent):
    a = np.array(W.pt(u, 0.62, -1, 0.02)); b = np.array(W.pt(u, 0.99, -1, 0.0)) + np.array([-0.15, 0, -0.18])
    obox(nm, (a + b) / 2, b - a, (0, 1, 0), (np.linalg.norm(b - a), 0.05, 0.10), STL, parent=parent)
for side, nm in ((1, 'левое'), (-1, 'правое')):
    W = WS[side]
    g = group(f'0{5 if side > 0 else 6} • Крыло {nm}', (0, side * 7.0, 0.8))
    gs = group('Кессон: три лонжерона, нервюры, стрингеры', (0, 0, 0), g)
    W.spar('Передний лонжерон', XS[0], YR, 18.3, STL, flange=0.14, parent=gs)
    W.spar('Средний лонжерон', XS[1], YR, 18.3, STL, flange=0.12, parent=gs)
    W.spar('Задний лонжерон', XS[2], YR, 18.3, STL, flange=0.12, parent=gs)
    us = list(np.arange(2.6, 18.2, 0.65))
    for i, u in enumerate(us):
        heavy = any(abs(u - a) < 0.33 for a in (YG - 0.55, YG + 0.55, 3.1, 12.7))
        W.rib('Усиленная нервюра' if heavy else 'Нервюра', float(u), 0.10, 0.70, STL if heavy else FR, thick=0.03 if heavy else 0.014, parent=gs, nx=10)
        if not heavy and side > 0 and i % 2 == 0: rib_holes(W, float(u), (0.27, 0.52), 'Отверстия облегчения', gs, kr=0.22)
    for u in np.arange(2.9, 18.2, 1.3): W.rib('Носовая нервюра', float(u), 0.0, XS[0], FR, parent=gs, nx=6)
    W.rib('Концевая нервюра', 18.3, 0.0, 0.96, STL, thick=0.03, parent=gs)
    for xc in (0.27, 0.52):
        for face in (1, -1): wing_stringer(W, xc, face, YR + 0.05, 18.2, gs, h=0.03, b=0.02)
    lp = []
    for u in np.linspace(YR + 0.3, 18.0, 8):
        a_ = np.array(W.pt(u, 0.06, 1)); b_ = np.array(W.pt(u, 0.06, -1)); lp.append(tuple((a_ + b_) / 2))
    tube('Воздуховод противообледенительной системы', lp, 0.045, PIPE, seg=8, parent=gs)
    gt_ = group('Кессон-баки', (0, 0, -1.0), g)
    Wk = CSurf([(u, le, c, z, t * 0.80) for (u, le, c, z, t) in WING], side=side)
    for a, b in ((2.1, 5.05), (6.25, 10.6), (10.75, 15.2)):
        Wk.solid('Кессон-бак', a, b, XS[0] + 0.02, XS[2] - 0.02, TANK, parent=gt_, nx=8, nu=3)
    fp = [tuple(np.array(W.pt(u, XS[2] - 0.05, -1, 0.06))) for u in (9.0, 5.0, 2.2)] + [(-29.0, side * 1.2, 2.6), (-31.0, side * 1.5, 3.9), (-32.3, side * 2.2, 4.15)]
    tube('Топливопровод к боковому двигателю', fp, 0.03, PIPE, seg=6, parent=gt_, n=12)
    gm = group('Механизация крыла', (-0.9, side * 0.7, -0.3), g)
    for a, b in FLAPS:
        W.solid('Дефлектор закрылка', a, b, XH + 0.005, 0.76, SKIN[1], parent=gm, nx=6)
        W.solid('Основное звено закрылка', a, b, 0.765, 0.925, SKIN[2], parent=gm, nx=10)
        W.solid('Хвостовое звено закрылка', a, b, 0.93, 0.995, SKIN[1], parent=gm, nx=6)
        for u in (a + 0.3, (a + b) / 2, b - 0.3) if b - a > 4 else (a + 0.3, b - 0.3): track(W, u, 'Рельс закрылка', gm)
        uc = (a + b) / 2; p = np.array(W.pt(uc, 0.62, -1, 0.06)); q = np.array(W.pt(uc, 0.78, 1, 0.08))
        cyl('Винтовой подъёмник закрылка', tuple(p), tuple(q), 0.035, STL, seg=10, parent=gm)
    tube('Трансмиссия закрылков', [tuple(np.array(W.pt(u, 0.66, -1, 0.10))) for u in (1.0, 5.0, 9.0, 12.5)], 0.025, STL, seg=6, parent=gm)
    split_surface(W, 'Элерон', AIL[0], AIL[1], XH + 0.005, AIL_TAB, SKIN[2], gm)
    for u in np.linspace(AIL[0] + 0.3, AIL[1] - 0.3, 5):
        p = np.array(W.pt(u, XH - 0.01, -1, 0.0)); cyl('Кронштейн навески элерона', tuple(p), tuple(p + np.array([0, 0, -0.08])), 0.02, STL, seg=6, parent=gm)
    cyl('Рулевой привод элерона', tuple(W.pt(AIL[0] + 1.0, XS[2] + 0.02, -1, 0.10)), tuple(W.pt(AIL[0] + 1.0, XH - 0.02, -1, 0.06)), 0.035, STL, seg=8, parent=gm)
    for a, b, nmS in SPOIL:
        W.solid(nmS, a, b, 0.585, 0.695, DOOR, parent=gm, nx=5, nu=3)
        for u in (a + 0.4, b - 0.4):
            p = np.array(W.pt(u, XS[2] + 0.01, 1, 0.08)); q = np.array(W.pt(u, 0.64, 1, 0.03))
            cyl('Гидроцилиндр интерцептора', tuple(p), tuple(q), 0.025, STL, seg=8, parent=gm)
    for k, (a, b) in enumerate(SLATS):
        W.solid('Предкрылок', a, b, 0.0, 0.095, SKIN[1], parent=gm, nx=10, explode=(0.5, 0, -0.1))
        for u in (a + 0.35, b - 0.35):
            p = np.array(W.pt(u, 0.06, -1, 0.03)); q = np.array(W.pt(u, XS[0] - 0.01, -1, 0.06))
            cyl('Рельс предкрылка', tuple(p), tuple(q), 0.025, STL, seg=6, parent=gm)
    tip = np.array(W.pt(YTIP - 0.03, 0.12, 1, 0.0)); tip[2] = W.st(YTIP)[2]
    cyl('Аэронавигационный огонь', tuple(tip + np.array([0, side * 0.03, 0])), tuple(tip + np.array([-0.20, side * 0.05, 0])), 0.05, NAVR if side > 0 else NAVG, seg=10, parent=g)
    cyls('Разрядники статического электричества', [(tuple(W.pt(u, 0.99, 1)), tuple(np.array(W.pt(u, 0.99, 1)) + np.array([-0.22, 0, 0])), 0.006) for u in (15.0, 16.5, 18.0)], STL, seg=4, parent=g)
HS_WING = WS[1].pt(10.0, 0.40, 1)

# ---------------------------------------------------------------- 08: двигатели НК-8-2
g_eng = group('08 • Двигатели НК-8-2', (-1.0, 0, 2.4))
YE, ZE = 3.10, 4.18
S_SIDE = 30.95; S_SIDE_END = 37.85
S_MID = 36.3
def axs(sg): return lambda s: (sg * YE, ZE)
def axm(s): return (0.0, float(np.interp(s, [36.0, 41.6], [4.35, 4.55])))
def nk8(ge, axf, s0, s_end, open_c, rev, label, jet=None):
    """НК-8-2: вентилятор (две ступени), подпорные ступени, компрессор высокого давления, камера сгорания, турбины, смеситель."""
    rp = lambda s, r, a: (-s, axf(s)[0] + r * math.cos(a), axf(s)[1] + r * math.sin(a))
    w0, w1 = open_c - 0.95, open_c + 0.95
    gf = group('Вентилятор', (0.8, 0, 0), ge)
    revolve('Кок вентилятора', [(s0 - 0.42, 0.0), (s0 - 0.36, 0.08), (s0 - 0.2, 0.20), (s0 - 0.02, 0.27)], axf, ENG2, seg=20, parent=gf, cap0=True)
    blade_sheets('Рабочие лопатки первой ступени вентилятора', s0 + 0.06, axf, 0.26, 0.70, 30, 0.20, 0.75, FANM, parent=gf, twist=0.6, nr=4)
    blade_sheets('Спрямляющий аппарат первой ступени', s0 + 0.23, axf, 0.29, 0.70, 44, 0.09, -0.35, ENG2, parent=gf, twist=0.1, nr=2)
    blade_sheets('Рабочие лопатки второй ступени вентилятора', s0 + 0.38, axf, 0.31, 0.69, 36, 0.15, 0.7, FANM, parent=gf, twist=0.5, nr=3)
    blade_sheets('Спрямляющий аппарат наружного контура', s0 + 0.62, axf, 0.52, 0.69, 48, 0.10, -0.3, ENG2, parent=gf, twist=0.1, nr=2)
    revolve('Втулка вентилятора', [(s0 - 0.02, 0.27), (s0 + 0.25, 0.30), (s0 + 0.55, 0.32)], axf, ENG, seg=20, parent=gf)
    shell('Корпус вентилятора', [(s0 - 0.18, 0.73), (s0 + 0.3, 0.725), (s0 + 0.72, 0.71)], axf, ENG2, w1, w0 + 2 * PI, seg=26, parent=gf)
    for s in (s0 - 0.18, s0 + 0.72): annulus_x('Фланец корпуса вентилятора', s, axf(s), 0.71, 0.77, 0.035, STL, parent=gf, seg=32)
    gc = group('Компрессоры', (0.3, 0, 0.5), ge)
    revolve('Разделитель потоков', [(s0 + 0.56, 0.47), (s0 + 0.62, 0.505), (s0 + 0.8, 0.50), (s0 + 1.1, 0.48)], axf, ENG2, seg=28, parent=gc)
    for k, s in enumerate((s0 + 0.78, s0 + 0.98)):
        blade_sheets('Подпорная ступень', s, axf, 0.30, 0.47, 40, 0.09, 0.7, BLADE, parent=gc, twist=0.2, nr=2)
    blade_sheets('Стойки промежуточного корпуса', s0 + 1.18, axf, 0.32, 0.69, 12, 0.16, 0.0, ENG, parent=gc, twist=0.0, nr=2)
    revolve('Барабан ротора КВД', [(s0 + 0.55, 0.32), (s0 + 1.2, 0.25), (s0 + 2.3, 0.30)], axf, ENG, seg=20, parent=gc)
    for k in range(6):
        s = s0 + 1.32 + 0.17 * k; rt = float(np.interp(k, [0, 5], [0.42, 0.34])); rh = float(np.interp(k, [0, 5], [0.255, 0.295]))
        blade_sheets('Ступень компрессора высокого давления', s, axf, rh, rt, 40 - 2 * k, 0.07, 0.75, BLADE, parent=gc, twist=0.15, nr=2)
        blade_sheets('Направляющий аппарат КВД', s + 0.085, axf, rh + 0.01, rt + 0.01, 44, 0.05, -0.5, ENG2, parent=gc, twist=0.0, nr=2)
    shell('Корпус компрессора высокого давления', [(s0 + 1.1, 0.46), (s0 + 1.7, 0.43), (s0 + 2.35, 0.39)], axf, ENG2, w1, w0 + 2 * PI, seg=24, parent=gc)
    shell('Наружный корпус второго контура', [(s0 + 0.72, 0.71), (s0 + 2.0, 0.70), (s0 + 3.4, 0.68), (s0 + 3.9, 0.66)], axf, ENG2, w1 + 0.25, w0 - 0.25 + 2 * PI, seg=26, parent=gc)
    gb = group('Камера сгорания', (0.0, 0, 0.9), ge)
    shell('Корпус камеры сгорания', [(s0 + 2.35, 0.43), (s0 + 2.75, 0.47), (s0 + 3.15, 0.45)], axf, HOT, w1, w0 + 2 * PI, seg=24, parent=gb)
    revolve('Внутренний корпус камеры', [(s0 + 2.35, 0.30), (s0 + 2.75, 0.22), (s0 + 3.15, 0.22)], axf, ENG, seg=18, parent=gb)
    cans = []; tips = []
    for k in range(12):
        a = 2 * PI * (k + 0.5) / 12
        cans.append((rp(s0 + 2.42, 0.34, a), rp(s0 + 3.12, 0.33, a), 0.068)); tips.append((rp(s0 + 2.30, 0.34, a), rp(s0 + 2.42, 0.34, a), 0.025))
    cyls('Жаровые трубы', cans, HOT, seg=10, parent=gb, smooth=True)
    cyls('Форсунки', tips, STL, seg=6, parent=gb)
    y0, z0 = axf(s0 + 2.45)
    tube('Топливный коллектор', [(-(s0 + 2.45), y0 + 0.49 * math.cos(a), z0 + 0.49 * math.sin(a)) for a in np.linspace(0, 2 * PI, 24, endpoint=False)], 0.016, PIPE, seg=6, parent=gb, closed=True)
    gt = group('Турбины и смеситель', (-1.0, 0, 0.4), ge)
    blade_sheets('Сопловой аппарат турбины высокого давления', s0 + 3.20, axf, 0.24, 0.43, 40, 0.07, -0.55, HOT, parent=gt, twist=0.1, nr=2)
    blade_sheets('Рабочие лопатки турбины высокого давления', s0 + 3.31, axf, 0.24, 0.44, 58, 0.06, 0.8, BLADE, parent=gt, twist=0.1, nr=2)
    for k, s in enumerate((s0 + 3.47, s0 + 3.65)):
        blade_sheets('Сопловой аппарат турбины низкого давления', s - 0.07, axf, 0.25, 0.46 + 0.02 * k, 44, 0.06, -0.55, HOT, parent=gt, twist=0.1, nr=2)
        blade_sheets('Рабочие лопатки турбины низкого давления', s, axf, 0.25, 0.47 + 0.02 * k, 64, 0.06, 0.8, BLADE, parent=gt, twist=0.15, nr=2)
    revolve('Диски турбин', [(s0 + 3.18, 0.05), (s0 + 3.2, 0.24), (s0 + 3.72, 0.25), (s0 + 3.74, 0.05)], axf, ENG, seg=18, parent=gt, cap0=True, cap1=True)
    shell('Корпус турбин', [(s0 + 3.15, 0.46), (s0 + 3.75, 0.50)], axf, HOT, w1, w0 + 2 * PI, seg=24, parent=gt)
    lobed('Лепестковый смеситель', s0 + 3.78, s0 + 4.45, axf(s0 + 4.0), 0.42, 0.60, 12, HOT2, gt)
    revolve('Конус реактивного сопла', [(s0 + 3.74, 0.25), (s0 + 4.2, 0.20), (s0 + 4.7, 0.09), (s0 + 4.95, 0.01)], axf, HOT2, seg=18, parent=gt, cap1=True)
    pr = jet or [(s0 + 3.9, 0.66), (s0 + 4.8, 0.64), (s_end - 0.6, 0.58), (s_end, 0.53)]
    shell('Реактивная труба', pr, axf, HOT2, w1, w0 + 2 * PI, seg=26, parent=gt)
    annulus_x('Срез сопла', s_end - 0.01, axf(s_end), pr[-1][1] - 0.01, pr[-1][1] + 0.03, 0.03, HOT2, parent=gt, seg=32)
    if rev:
        grv = group('Реверс тяги', (-0.5, 0, 0.9), ge)
        for a0, a1 in ((0.35, PI - 0.35), (PI + 0.35, 2 * PI - 0.35)):
            shell('Створка реверса', [(s0 + 5.0, 0.60), (s0 + 5.8, 0.565)], axf, STL, a0, a1, seg=12, parent=grv)
            for k in range(8):
                ss = s0 + 4.75 + 0.10 * k
                shell('Лопатки решётки реверса', [(ss, 0.73), (ss + 0.05, 0.79)], axf, ENG, a0 + 0.1, a1 - 0.1, seg=10, parent=grv)
            for a in (a0 + 0.1, a1 - 0.1):
                cyl('Гидроцилиндр реверса', rp(s0 + 4.8, 0.75, a), rp(s0 + 5.6, 0.72, a), 0.03, STL, seg=8, parent=grv)
    ga = group('Агрегаты двигателя', (0, 0, -0.7), ge)
    yb, zb = axf(s0 + 1.2); cb = np.array([-(s0 + 1.2), yb, zb - 0.80])
    box('Коробка приводов агрегатов', tuple(cb), (0.85, 0.42, 0.14), ENG, parent=ga)
    cyl('Вал привода коробки', (-(s0 + 1.1), yb, zb - 0.45), (-(s0 + 1.1), yb, zb - 0.74), 0.03, STL, seg=8, parent=ga)
    cyl('Генератор', tuple(cb + np.array([0.15, 0.26, -0.02])), tuple(cb + np.array([-0.45, 0.26, -0.02])), 0.10, ENG2, seg=14, parent=ga)
    cyl('Топливный насос-регулятор', tuple(cb + np.array([0.15, -0.26, -0.02])), tuple(cb + np.array([-0.35, -0.26, -0.02])), 0.08, ENG2, seg=12, parent=ga)
    cyl('Гидронасос', tuple(cb + np.array([-0.3, 0, -0.07])), tuple(cb + np.array([-0.3, 0, -0.20])), 0.06, ENG2, seg=12, parent=ga)
    cyl('Воздушный стартёр', tuple(cb + np.array([0.33, 0, -0.07])), tuple(cb + np.array([0.33, 0, -0.24])), 0.08, ENG2, seg=12, parent=ga)
    y1, z1 = axf(s0 + 2.0)
    obox('Маслобак', (-(s0 + 2.0), y1 + 0.45, z1 - 0.52), (1, 0, 0), (0, 0.7, 0.7), (0.7, 0.16, 0.30), ENG2, parent=ga)
    tube('Топливопровод к форсункам', [tuple(cb + np.array([0.0, -0.26, 0.08])), (-(s0 + 1.8), yb - 0.3, zb - 0.62), rp(s0 + 2.45, 0.49, -PI / 2 - 0.6)], 0.016, PIPE, seg=6, parent=ga, n=10)
    tube('Маслопровод', [tuple(cb + np.array([-0.2, 0, -0.1])), (-(s0 + 1.7), y1 + 0.3, z1 - 0.62), (-(s0 + 2.0), y1 + 0.45, z1 - 0.52)], 0.014, PIPE, seg=6, parent=ga, n=8)
    tube('Трубопровод отбора воздуха', [rp(s0 + 2.0, 0.42, PI / 2 + 0.7), rp(s0 + 2.3, 0.62, PI / 2 + 0.7), rp(s0 + 3.0, 0.62, PI / 2 + 0.5)], 0.03, DUCT, seg=6, parent=ga, n=8)
    gmn = group('Узлы подвески', (0, 0, 0.3), ge)
    annulus_x('Передний пояс подвески', s0 + 1.18, axf(s0 + 1.18), 0.69, 0.76, 0.08, STL, parent=gmn, seg=32)
    annulus_x('Задний пояс подвески', s0 + 3.4, axf(s0 + 3.4), 0.67, 0.74, 0.08, STL, parent=gmn, seg=32)
for sg, nm in ((1, 'левый'), (-1, 'правый')):
    ge = group(f'Двигатель НК-8-2 {nm}', (0, sg * 2.0, 0), g_eng)
    nk8(ge, axs(sg), S_SIDE, S_SIDE_END, 0.0 if sg > 0 else PI, True, nm)
    gpy = group('Пилон', (0, -sg * 0.3, 0), ge)
    for s_ in (31.9, 34.0, 36.0):
        cyl('Балка пилона', (-s_, sg * (half_w(s_, ZE) - 0.05), ZE), (-s_, sg * (YE - 0.75), ZE), 0.06, STL, seg=8, parent=gpy)
    for zz in (ZE + 0.07, ZE - 0.07):
        cyl('Пояс пилона', (-31.9, sg * 2.0, zz), (-36.0, sg * 2.0, zz), 0.04, STL, seg=6, parent=gpy)
    for s_, a in ((32.13, 0.75), (34.35, 0.73)):
        cyls('Тяги подвески', [((-s_, sg * (YE - 0.75), ZE + dz), (-s_ + 0.3, sg * 2.05, ZE + dz * 0.5), 0.025) for dz in (-0.12, 0.12)], STL, seg=6, parent=gpy)
ge = group('Средний двигатель НК-8-2', (-1.6, 0, 1.0), g_eng)
nk8(ge, axm, S_MID, 41.35, 0.0, False, 'средний', jet=[(40.2, 0.64), (40.75, 0.60), (41.35, 0.55)])
DUCT_PTS = [(30.45, 6.85), (31.6, 6.84), (32.6, 6.66), (33.6, 6.18), (34.5, 5.52), (35.3, 4.90), (35.85, 4.52), (36.15, 4.39), (36.35, 4.36)]
gd = group('S-образный канал воздухозаборника', (0, 0, 1.4), ge)
P = spline(DUCT_PTS, 30)
def duct_r(s): return float(np.interp(s, [30.45, 32.0, 36.35], [0.78, 0.76, 0.73]))
# канал открыт с левой стороны, чтобы в разрезе был виден изгиб
V = []; As = np.linspace(0.75, 2 * PI - 0.75, 26)
for s, z in P:
    r = duct_r(s)
    for a in As: V.append((-s, r * math.cos(a), z + r * math.sin(a)))
mesh('Стенка S-образного канала', V, grid_faces(len(P), len(As)), DUCT, parent=gd)
for s in (31.0, 32.4, 33.6, 34.7, 35.7):
    z = float(np.interp(s, P[:, 0], P[:, 1])); r = duct_r(s) + 0.03
    tube('Кольцо жёсткости канала', [(-s, r * math.cos(a), z + r * math.sin(a)) for a in np.linspace(0.75, 2 * PI - 0.75, 18)], 0.022, STL, seg=5, parent=gd)
# ВСУ
g_apu = group('Вспомогательная силовая установка', (0, 0, -1.4), g_eng)
AY, AZ = 0.0, 3.05
revolve('Корпус компрессора ВСУ', [(33.35, 0.20), (33.60, 0.27), (34.10, 0.27), (34.30, 0.22)], (AY, AZ), ENG2, seg=20, parent=g_apu, cap0=True)
revolve('Камера сгорания и турбина ВСУ', [(34.30, 0.22), (34.45, 0.25), (34.85, 0.24), (35.00, 0.18)], (AY, AZ), HOT, seg=20, parent=g_apu)
revolve('Выхлопной патрубок ВСУ', [(35.00, 0.18), (35.25, 0.16)], (AY, AZ), HOT2, seg=16, parent=g_apu)
box('Редуктор ВСУ', (-33.25, 0, AZ), (0.25, 0.5, 0.45), ENG, parent=g_apu)
cyl('Генератор ВСУ', (-33.10, -0.12, AZ - 0.05), (-32.75, -0.12, AZ - 0.05), 0.11, ENG2, seg=12, parent=g_apu)
tube('Воздухозаборник ВСУ', [(-33.75, 0.0, AZ + 0.25), (-33.80, 0.45, AZ + 0.55), (-33.90, half_w(33.90, AZ + 0.75) - 0.05, AZ + 0.75)], 0.11, DUCT, seg=10, parent=g_apu, n=8)
tube('Выхлопная труба ВСУ', [(-35.20, 0.0, AZ), (-35.60, -0.4, AZ - 0.05), (-35.90, -(half_w(35.90, AZ - 0.1) - 0.04), AZ - 0.1)], 0.13, HOT2, seg=12, parent=g_apu, n=8)
tube('Трубопровод отбора воздуха ВСУ', [(-33.70, 0.15, AZ + 0.2), (-32.0, 0.9, 3.15), (-29.5, 1.0, 2.7)], 0.05, DUCT, seg=6, parent=g_apu, n=10)
cyls('Подкосы крепления ВСУ', [((-33.60, sg * 0.25, AZ - 0.1), (-33.60, sg * (half_w(33.60, AZ - 0.4) - 0.05), AZ - 0.4), 0.02) for sg in (1, -1)] +
     [((-34.80, sg * 0.2, AZ), (-34.80, sg * (half_w(34.80, AZ + 0.1) - 0.05), AZ + 0.1), 0.02) for sg in (1, -1)], STL, seg=6, parent=g_apu)

# ---------------------------------------------------------------- 07: оперение
g_emp = group('07 • Оперение', (-6.0, 0, 4.0))
def fle(z): return 36.8 + (z - 7.08) / 1.07
def fte(z): return 40.9 + (z - 5.6) * 0.598
FIN = [(z, fle(z), fte(z) - fle(z), 0, t) for z, t in ((5.0, 0.12), (7.0, 0.115), (9.0, 0.105), (10.9, 0.10))] + [(11.15, fle(11.15) + 0.1, fte(11.15) - fle(11.15) - 0.15, 0, 0.09)]
F = CSurf(FIN, vertical=True)
FXR = 0.72; RUD = (5.7, 10.85); RUD_TAB = (6.0, 7.4)
gk = group('Киль', (0, 0, 1.2), g_emp)
for xc in (0.18, 0.42, 0.68): F.spar('Лонжерон киля', xc, 5.2, 10.95, STL, parent=gk, flange=0.10)
for u in np.arange(5.9, 10.9, 0.5): F.rib('Нервюра киля', float(u), 0.02, FXR, FR, parent=gk, nx=10)
for u in (5.3, 10.95): F.rib('Усиленная нервюра киля', u, 0.0, FXR, STL, thick=0.03, parent=gk, nx=10)
for xc in (0.30, 0.55):
    for face in (1, -1): wing_stringer(F, xc, face, 5.3, 10.9, gk, h=0.025, b=0.018)
cyl('Механизм перестановки стабилизатора', (-42.2, 0, 9.6), (-42.25, 0, 11.1), 0.07, STL, seg=12, parent=gk)
cyl('Электромотор механизма', (-42.0, 0, 9.4), (-42.4, 0, 9.4), 0.10, ENG2, seg=12, parent=gk)
gr = group('Руль направления', (-1.2, 0, 0), g_emp)
split_surface(F, 'Руль направления', RUD[0], RUD[1], FXR + 0.005, RUD_TAB, WHITE[0], gr)
for u in np.linspace(RUD[0] + 0.3, RUD[1] - 0.4, 4):
    p = np.array(F.pt(u, FXR - 0.005, 1, 0.0)); q = np.array(F.pt(u, FXR - 0.005, -1, 0.0)); m_ = (p + q) / 2
    cyl('Узел навески руля', tuple(m_ + np.array([0.08, 0, 0])), tuple(m_ + np.array([-0.08, 0, 0])), 0.03, STL, seg=8, parent=gr)
for u in (6.6, 8.6):
    cyl('Рулевой привод руля направления', F.pt(u, 0.62, 1, 0.05), F.pt(u, FXR - 0.01, 1, 0.03), 0.03, STL, seg=8, parent=gr)
ZS = 11.25
STAB = [(0.0, 40.30, 3.55, ZS, 0.10), (0.5, 40.60, 3.45, ZS, 0.10), (3.0, 42.27, 3.0, ZS - 0.03, 0.10), (6.5, 45.41, 2.22, ZS - 0.08, 0.09), (6.79, 45.85, 1.55, ZS - 0.09, 0.08)]
SXR = 0.68; ELV = (0.55, 6.45); ELV_TAB = (0.9, 2.4)
gst = group('Стабилизатор и рули высоты', (0, 0, 1.2), g_emp)
TS = {}
for side in (1, -1):
    S = CSurf(STAB, side=side); TS[side] = S
    S.spar('Передний лонжерон стабилизатора', 0.20, 0.0, 6.55, STL, parent=gst, flange=0.09)
    S.spar('Задний лонжерон стабилизатора', 0.62, 0.0, 6.55, STL, parent=gst, flange=0.08)
    for u in np.arange(0.6, 6.5, 0.5): S.rib('Нервюра стабилизатора', float(u), 0.02, SXR - 0.01, FR, parent=gst, nx=10)
    ge_ = group('Руль высоты ' + ('левый' if side > 0 else 'правый'), (-0.8, side * 0.3, 0), gst)
    split_surface(S, 'Руль высоты', ELV[0], ELV[1], SXR + 0.005, ELV_TAB, SKIN[2], ge_)
    for u in np.linspace(ELV[0] + 0.3, ELV[1] - 0.3, 4):
        p = np.array(S.pt(u, SXR - 0.005, 1)); q = np.array(S.pt(u, SXR - 0.005, -1)); m_ = (p + q) / 2
        cyl('Узел навески руля высоты', tuple(m_ + np.array([0.08, 0, 0])), tuple(m_ + np.array([-0.08, 0, 0])), 0.025, STL, seg=8, parent=ge_)
    cyl('Рулевой привод руля высоты', tuple(S.pt(1.2, 0.60, 1, 0.05)), tuple(S.pt(1.2, SXR - 0.01, 1, 0.03)), 0.03, STL, seg=8, parent=ge_)
HS_EMP = F.pt(8.5, 0.40, 1)

# ---------------------------------------------------------------- 10: шасси
g_gear = group('10 • Шасси', (0, 0, -3.6))
gn = group('Передняя опора', (1.6, 0, 0), g_gear)
SN, RN, WN = 6.10, 0.40, 0.24
NB = (4.55, 7.45); ZBAY = 3.05
boxes('Ниша передней опоры', [((-(NB[0] + NB[1]) / 2, 0.45, 2.45), (NB[1] - NB[0], 0.02, 1.2)), ((-(NB[0] + NB[1]) / 2, -0.45, 2.45), (NB[1] - NB[0], 0.02, 1.2)),
                              ((-(NB[0] + NB[1]) / 2, 0, ZBAY + 0.02), (NB[1] - NB[0], 0.92, 0.02)), ((-NB[0], 0, 2.45), (0.02, 0.92, 1.2)), ((-NB[1], 0, 2.45), (0.02, 0.92, 1.2))], CAB, parent=g_fus)
cyl('Траверса навески стойки', (-6.35, 0.36, ZBAY - 0.12), (-6.35, -0.36, ZBAY - 0.12), 0.05, STL, seg=12, parent=gn)
cyl('Цилиндр амортизатора', (-6.35, 0, ZBAY - 0.10), (-SN - 0.06, 0, 1.25), 0.09, GEAR, seg=16, parent=gn)
cyl('Шток амортизатора', (-SN - 0.06, 0, 1.30), (-SN, 0, 0.62), 0.06, CHROME, seg=14, parent=gn)
box('Траверса оси', (-SN, 0, 0.56), (0.16, 0.34, 0.10), GEAR, parent=gn)
cyl('Ось колёс', (-SN, 0.36, RN), (-SN, -0.36, RN), 0.035, STL, seg=10, parent=gn)
for sg in (1, -1):
    cyl('Вилка оси', (-SN, sg * 0.12, 0.60), (-SN, sg * 0.12, RN), 0.03, GEAR, seg=8, parent=gn)
    wheel('Колесо передней опоры 800×225', (-SN, sg * 0.21, RN), RN, WN, TYRE, HUB, parent=gn, seg=26)
cyl('Шлиц-шарнир', (-6.0, 0.0, 1.32), (-5.85, 0.0, 1.0), 0.016, STL, seg=6, parent=gn); cyl('Шлиц-шарнир', (-5.85, 0.0, 1.0), (-SN + 0.02, 0.0, 0.72), 0.016, STL, seg=6, parent=gn)
knee = (-5.15, 0, 2.15)
cyl('Складывающийся подкос, верхнее звено', (-4.75, 0, ZBAY - 0.08), knee, 0.035, GEAR, seg=10, parent=gn)
cyl('Складывающийся подкос, нижнее звено', knee, (-6.22, 0, 1.75), 0.035, GEAR, seg=10, parent=gn)
cyl('Замок подкоса', (-5.15, -0.1, 2.15), (-5.15, 0.1, 2.15), 0.045, STL, seg=8, parent=gn)
cyl('Цилиндр уборки передней опоры', (-7.3, 0.18, ZBAY - 0.10), (-6.45, 0.18, 2.35), 0.04, STL, seg=10, parent=gn)
cyl('Шток цилиндра уборки', (-6.6, 0.18, 2.45), (-6.30, 0.18, 2.20), 0.02, CHROME, seg=8, parent=gn)
cyls('Цилиндры поворота колёс', [((-6.05, sg * 0.10, 1.70), (-6.30, sg * 0.20, 1.70), 0.035) for sg in (1, -1)], STL, seg=10, parent=gn)
cyl('Рулёжная фара', (-6.0, 0, 1.52), (-5.88, 0, 1.52), 0.07, DIAL, seg=12, parent=gn)
for sg in (1, -1):
    gd = group('Створка ниши передней опоры', (0, sg * 0.3, 0), gn)
    y0 = sg * 0.47
    def zlow(s_):
        w_, h_, zc_ = B.sec(s_); a_, b_ = w_ / 2, h_ / 2
        return zc_ - b_ * max(1 - (0.47 / a_) ** B.p, 0) ** (1 / B.p) + 0.01
    za, zb_ = zlow(NB[0] + 0.1), zlow(NB[1] - 0.1)
    plate('Створка ниши передней опоры', [(-NB[0] - 0.1, y0, za), (-NB[1] + 0.1, y0, zb_), (-NB[1] + 0.1, sg * 0.56, zb_ - 0.60), (-NB[0] - 0.1, sg * 0.56, za - 0.52)], 0.015, SKIN[1], normal=(0, 1, 0), parent=gd)
    zt = (za + zb_) / 2
    cyls('Петли створки', [((-s, y0, zt + 0.02), (-s - 0.08, y0, zt + 0.02), 0.018) for s in (5.0, 6.2, 7.0)], STL, seg=8, parent=gd)
# основные опоры: шестиколёсные тележки, уборка назад в гондолы на крыле с поворотом тележки
RW, WWm = 0.465, 0.30; SXS = (23.70, 24.90, 26.10); SC = 24.90; ZPIV = 2.30; ZBG = 0.66
def pod_tbl(side):
    y = side * YG
    return [(22.85, 0.06, 0.06, 2.02, y), (23.3, 0.70, 0.75, 2.04, y), (24.2, 1.12, 1.32, 2.08, y), (25.5, 1.24, 1.48, 2.12, y), (28.0, 1.24, 1.45, 2.18, y),
            (29.6, 1.05, 1.15, 2.28, y), (30.6, 0.62, 0.64, 2.40, y), (31.4, 0.06, 0.06, 2.52, y)]
for side in (1, -1):
    gm = group('Основная опора ' + ('левая' if side > 0 else 'правая'), (0, side * 1.8, 0), g_gear)
    y = side * YG
    cyl('Траверса навески стойки', (-SC, y - 0.45, ZPIV), (-SC, y + 0.45, ZPIV), 0.08, STL, seg=14, parent=gm)
    cyl('Цилиндр амортизатора', (-SC, y, ZPIV), (-SC, y, 1.28), 0.14, GEAR, seg=20, parent=gm)
    cyl('Шток амортизатора', (-SC, y, 1.34), (-SC, y, ZBG + 0.10), 0.10, CHROME, seg=18, parent=gm)
    box('Вилка шарнира тележки', (-SC, y, ZBG + 0.06), (0.22, 0.32, 0.14), GEAR, parent=gm)
    cyl('Шарнир тележки', (-SC, y - 0.18, ZBG), (-SC, y + 0.18, ZBG), 0.055, STL, seg=12, parent=gm)
    box('Балка тележки', (-SC, y, ZBG - 0.02), (SXS[2] - SXS[0] + 0.36, 0.17, 0.16), GEAR, parent=gm)
    cyl('Шлиц-шарнир', (-SC + 0.12, y, 1.45), (-SC + 0.36, y, 1.10), 0.022, STL, seg=6, parent=gm)
    cyl('Шлиц-шарнир', (-SC + 0.36, y, 1.10), (-SC + 0.12, y, ZBG + 0.24), 0.022, STL, seg=6, parent=gm)
    cyl('Демпфер-стабилизатор тележки', (-SC - 0.15, y + side * 0.16, 1.50), (-SXS[2] + 0.15, y + side * 0.16, ZBG + 0.05), 0.035, STL, seg=8, parent=gm)
    cyl('Шток демпфера', (-SC - 0.55, y + side * 0.16, 1.06), (-SXS[2] + 0.15, y + side * 0.16, ZBG + 0.05), 0.02, CHROME, seg=6, parent=gm)
    for sx in SXS:
        cyl('Ось тележки', (-sx, y - 0.48, RW), (-sx, y + 0.48, RW), 0.05, STL, seg=10, parent=gm)
        box('Опора оси', (-sx, y, (RW + ZBG) / 2), (0.14, 0.14, ZBG - RW + 0.05), GEAR, parent=gm)
        for yy in (-0.32, 0.32):
            wheel('Колесо тележки 930×305', (-sx, y + yy, RW), RW, WWm, TYRE, HUB, parent=gm, seg=24)
            cyl('Тормоз колеса', (-sx, y + yy * 0.60, RW), (-sx, y + yy * 0.45, RW), 0.28, STL, seg=16, parent=gm)
    cyls('Тяги тормозов', [((-SC - 0.1, y + yy, ZBG + 0.02), (-sx, y + yy * 1.0, RW + 0.2), 0.015) for sx in (SXS[0], SXS[2]) for yy in (-0.12, 0.12)], STL, seg=5, parent=gm)
    # складывающийся подкос впереди стойки (опора убирается назад) и цилиндр уборки
    kn = np.array([-23.55, y, 1.78])
    cyl('Подкос, верхнее звено', (-22.95, y, ZPIV - 0.05), tuple(kn), 0.055, GEAR, seg=12, parent=gm)
    cyl('Подкос, нижнее звено', tuple(kn), (-SC + 0.1, y, 1.55), 0.055, GEAR, seg=12, parent=gm)
    cyl('Замок подкоса', tuple(kn + np.array([0, -0.12, 0])), tuple(kn + np.array([0, 0.12, 0])), 0.06, STL, seg=10, parent=gm)
    cyl('Пружинный механизм замка', tuple(kn + np.array([0, side * 0.1, 0.05])), (-SC + 0.25, y + side * 0.1, 1.9), 0.02, STL, seg=6, parent=gm)
    cyl('Узел крепления подкоса', (-22.95, y - 0.2, ZPIV - 0.05), (-22.95, y + 0.2, ZPIV - 0.05), 0.05, STL, seg=10, parent=gm)
    cyl('Цилиндр уборки', (-27.0, y - side * 0.22, ZPIV + 0.08), (-25.55, y - side * 0.22, 2.10), 0.075, STL, seg=12, parent=gm)
    cyl('Шток цилиндра уборки', (-25.75, y - side * 0.22, 2.12), (-SC - 0.08, y - side * 0.22, 2.02), 0.038, CHROME, seg=10, parent=gm)
    cyl('Рычаг стойки', (-SC - 0.1, y - side * 0.22, 2.02), (-SC, y - side * 0.08, 2.10), 0.05, GEAR, seg=8, parent=gm)
    tube('Тормозной трубопровод', [(-SC, y + side * 0.15, ZPIV - 0.1), (-SC - 0.02, y + side * 0.17, 1.6), (-SC + 0.05, y + side * 0.14, ZBG + 0.2)], 0.012, PIPE, seg=5, parent=gm, n=8)
    gdm = group('Гондола шасси: каркас и створки', (0, side * 0.6, -0.2), gm)
    Pd = BodyY(pod_tbl(side), p=2.1, n=60)
    for s in (23.4, 24.3, 25.5, 26.8, 28.0, 29.2, 30.2):
        Pd.ring('Шпангоут гондолы шасси', s, 0.06, 0.03, FR if s not in (24.3, 28.0) else STL, seg=20, parent=gdm)
    for sg in (1, -1):
        tube('Балка ниши шасси', [Pd.pt(s, 1.5 * PI + sg * 0.45, 0.05) for s in (23.4, 26.0, 29.2)], 0.03, STL, seg=6, parent=gdm)
    for sg in (1, -1):
        a0 = np.array(Pd.pt(24.42, 1.5 * PI + sg * 0.30)); a1 = np.array(Pd.pt(25.48, 1.5 * PI + sg * 0.30)); hang = np.array([0, sg * 0.04, -0.62])
        plate('Створка стойки', [tuple(a0), tuple(a1), tuple(a1 + hang), tuple(a0 + hang)], 0.015, SKIN[1], normal=(0, 1, 0), parent=gdm)
        cyl('Тяга створки стойки', (-24.95, y + sg * 0.12, 1.20), (-24.95, y + sg * 0.20, 1.30), 0.012, STL, seg=5, parent=gdm)
HS_GEAR = (-SC, -(YG + 0.6), 1.1)

# ---------------------------------------------------------------- 12/13: обшивка с окраской «Аэрофлота»
g_skin = group('12 • Обшивка', (0, 0, 0)); g_cut = group('13 • Обшивка разреза', (0, 0, 0))
TW = th_at(B, 15.0, 5.02)                  # граница белого верха и борта
TB_ = th_at(B, 15.0, 3.50)                 # граница борта и светло-серого низа
TH_WIN = th_at(B, 15.0, ZFL + 0.92)        # ось иллюминаторов
STRIPE = (th_at(B, 15.0, 4.03), th_at(B, 15.0, 4.53)); PIN = (th_at(B, 15.0, 3.86), th_at(B, 15.0, 3.93))
BANDS = [(1.05, 1.95), (1.95, 3.70), (3.70, 5.55), (5.55, 8.0), (8.0, 10.5), (10.5, 13.0), (13.0, 15.5), (15.5, 18.0), (18.0, 20.5), (20.5, 23.0),
         (23.0, 25.5), (25.5, 28.0), (28.0, 30.5), (30.5, SPLIT), (SPLIT, 35.0), (35.0, 37.0), (37.0, 39.0), (39.0, LEN)]
QUADS = [('верх левая', TW, PI / 2, WHITE), ('верх правая', PI / 2, PI - TW, WHITE), ('бок правая', PI - TW, PI - TB_, WHITE),
         ('низ правая', PI - TB_, 1.5 * PI, GREYP), ('низ левая', 1.5 * PI, 2 * PI + TB_, GREYP), ('бок левая', 2 * PI + TB_, 2 * PI + TW, WHITE)]
CANOPY = (1.95, 3.70, 0.40, PI - 0.40)
NBAY = (NB[0] + 0.05, NB[1] - 0.05, 1.5 * PI - 0.27, 1.5 * PI + 0.27)
HOLES = [CANOPY, NBAY]
DOORS_L = [(6.10, 6.95, 'Передняя входная дверь'), (16.75, 17.60, 'Средняя входная дверь')]
DOORS_R = [(6.20, 6.90, 'Служебная дверь'), (16.85, 17.55, 'Служебная дверь')]
EXITS = [21.65, 23.20]
WINS = [s for s in np.arange(7.75, 29.3, 0.51) if all(abs(s - a) > 0.62 for a in (6.53, 17.18)) and all(abs(s - e) > 0.3 for e in EXITS)]
HATCH = [(9.9, 11.0), (28.4, 29.4)]
def th_side(s, z, side): return (2 * PI + th_at(B, s, z)) if side > 0 else PI - th_at(B, s, z)
SZ = [1.12, 2.0, 3.8, 7.0, 33.0, 40.6]
def _zf(v): return lambda s: float(np.interp(s, SZ, v))
ZL_MAIN = _zf([3.40, 3.60, 3.86, 4.03, 4.03, 4.05]); ZH_MAIN = _zf([3.62, 3.88, 4.16, 4.53, 4.53, 4.45])
ZL_PIN = _zf([3.26, 3.42, 3.66, 3.86, 3.86, 3.92]); ZH_PIN = _zf([3.31, 3.48, 3.72, 3.93, 3.93, 3.98])
def zband(name, s0, s1, zl, zh, side, mt, parent, ns, nt=5):
    V = []
    for s in np.linspace(s0, s1, ns):
        for t in np.linspace(0, 1, nt):
            z = zl(s) + (zh(s) - zl(s)) * t; V.append(B.pt(s, th_side(s, z, side), -0.006))
    return mesh(name, V, grid_faces(ns, nt, flip=side < 0), mt, parent, smooth=False)
def cut_rule(s0, s1, nm): return nm.endswith('левая') and s0 >= 1.95 - 1e-6
def ang(th, side): return th if side > 0 else PI - th
def wdisc(name, s, th, r, mt, parent, lift, n=12):
    c = np.array(B.pt(s, th, -lift)); nrm = outward(B, s, th, 1.0); ax = np.array([1.0, 0, 0]); up = np.cross(nrm, ax)
    V = [tuple(c)] + [tuple(c + ax * r * 0.82 * math.cos(a) + up * r * math.sin(a)) for a in np.linspace(0, 2 * PI, n, endpoint=False)]
    F = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    if np.dot(np.cross(np.array(V[1]) - c, np.array(V[2]) - c), nrm) < 0: F = [f[::-1] for f in F]
    return mesh(name, V, F, mt, parent=parent, smooth=False)
def outline(name, s0, s1, t0, t1, w, mt, parent, lift=0.006):
    t0, t1 = min(t0, t1), max(t0, t1)
    dt = w / (B.sec((s0 + s1) / 2)[0] / 2)
    for a in ((s0, s1, t0, t0 + dt), (s0, s1, t1 - dt, t1), (s0, s0 + w, t0, t1), (s1 - w, s1, t0, t1)):
        B.patch(name, a[0], a[1], a[2], a[3], mt, ns=3 if a[1] - a[0] < 0.1 else 5, nt=3 if abs(a[3] - a[2]) < 0.1 else 6, inset=-lift, parent=parent)
k = 0
for (s0, s1) in BANDS:
    cyl_part = 7.0 <= s0 and s1 <= 29.0
    for nm, t0, t1, mats in QUADS:
        R = [(s0, s1, t0, t1)]
        for H in HOLES: R = rect_sub(R, H)
        for (a_s0, a_s1, a0, a1) in R:
            k += 1
            v = outward(B, (a_s0 + a_s1) / 2, (a0 + a1) / 2, 0.9)
            if s0 >= SPLIT - 1e-6: v = v + np.array([-3.0, 0, 0.3])
            name = f'Панель фюзеляжа {k}: {nm} сторона, s {a_s0:.2f}–{a_s1:.2f} м'
            ns = 3 if cyl_part else max(4, int((a_s1 - a_s0) / 0.3) + 2)
            nt = max(4, int((a1 - a0) * 13) + 2)
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and cut_rule(a_s0, a_s1, nm): continue
                o = B.patch(name, a_s0, a_s1, a0, a1, mats[k % len(mats)], parent=root, explode=v, gap=0.006, ns=ns, nt=nt)
                if nm.startswith('бок'):
                    side = 1 if nm.endswith('левая') else -1
                    for (zl, zh), wn in (((ZL_MAIN, ZH_MAIN), 'Синяя полоса'), ((ZL_PIN, ZH_PIN), 'Синяя полоса (нижняя линия)')):
                        x0 = max(a_s0, 1.12) + 0.004; x1 = min(a_s1, 40.6) - 0.004
                        if x1 - x0 > 0.05: zband(wn, x0, x1, zl, zh, side, BLUE, o, max(ns, int((x1 - x0) / 0.4) + 2) if x0 < 7 or x1 > 33 else ns)
                    thw = ang(TH_WIN, side) + (2 * PI if side > 0 else 0)
                    for s in WINS:
                        if a_s0 + 0.2 < s < a_s1 - 0.2:
                            wdisc('Окантовка иллюминатора', s, thw, 0.215, SEAM, o, 0.007)
                            wdisc('Иллюминатор', s, thw, 0.18, WIN, o, 0.010)
                    for e in EXITS:
                        if a_s0 + 0.35 < e < a_s1 - 0.35:
                            outline('Аварийный выход', e - 0.30, e + 0.30, th_side(e, ZFL + 0.35, side), th_side(e, ZFL + 1.30, side), 0.028, SEAM, o)
                            wdisc('Иллюминатор аварийного выхода', e, thw, 0.18, WIN, o, 0.010)
                    for d0, d1, dn in (DOORS_L if side > 0 else DOORS_R):
                        if a_s0 < d0 and d1 < a_s1:
                            outline(dn, d0, d1, th_side((d0 + d1) / 2, ZFL + 0.02, side), th_side((d0 + d1) / 2, ZFL + 1.85, side), 0.032, SEAM, o)
                            wdisc('Иллюминатор двери', (d0 + d1) / 2, thw, 0.14, WIN, o, 0.010)
                            p_ = np.array(B.pt(d0 + 0.12, th_side(d0 + 0.12, ZFL + 1.0, side), -0.012))
                            box('Ручка двери', tuple(p_), (0.05, 0.03, 0.16), STL, parent=o)
                    if side > 0 and a_s0 < 29.6 and 30.2 < a_s1:
                        outline('Задний аварийный люк', 29.62, 30.18, th_side(29.9, ZFL + 0.3, 1), th_side(29.9, ZFL + 1.25, 1), 0.026, SEAM, o)
                if nm == 'низ левая' or nm == 'низ правая':
                    side = 1 if nm.endswith('левая') else -1
                    for (h0, h1) in HATCH:
                        if a_s0 < h0 and h1 < a_s1:
                            lo = th_side((h0 + h1) / 2, 2.10, side); hi = th_side((h0 + h1) / 2, 2.95, side)
                            if side > 0: lo, hi = lo, hi
                            outline('Люк багажного отсека', h0, h1, lo, hi, 0.026, SEAM, o)
                    if side > 0 and a_s0 < 33.7 and 34.1 < a_s1:
                        B.patch('Решётка воздухозаборника ВСУ', 33.72, 34.08, th_side(33.9, 3.65, 1), th_side(33.9, 3.95, 1), DARK, inset=-0.006, parent=o, ns=3, nt=3)
                    if side < 0 and a_s0 < 35.7 and 36.1 < a_s1:
                        B.patch('Выхлоп ВСУ', 35.72, 36.08, min(th_side(35.9, 2.85, -1), th_side(35.9, 3.15, -1)), max(th_side(35.9, 2.85, -1), th_side(35.9, 3.15, -1)), HOT2, inset=-0.006, parent=o, ns=3, nt=3)
# нос: обтекатель РЛС и остекление кабины экипажа
for root, cut in ((g_skin, False), (g_cut, True)):
    B.patch('Обтекатель антенны РЛС', 0.0, 1.05, 0, 2 * PI, GREYP[0], parent=root, explode=(1.2, 0, 0), ns=10, nt=28)
    gcn = group('Остекление кабины экипажа', (0, 0, 1.6), root)
    B.patch('Переплёт остекления', CANOPY[0] + 0.004, CANOPY[1] - 0.004, (PI / 2 if cut else CANOPY[2]) + 0.004, CANOPY[3] - 0.004, WHITE[0], parent=gcn, ns=10, nt=18 if not cut else 10, inset=-0.001)
    for sg in ((1, -1) if not cut else (-1,)):
        for (a, b, c, d) in ((2.00, 2.62, PI / 2 - 0.60, PI / 2 - 0.04), (2.70, 3.16, 0.47, 0.98), (3.22, 3.64, 0.47, 0.90)):
            t0, t1 = (c, d) if sg > 0 else (PI - d, PI - c)
            B.patch('Стекло кабины', a, b, t0, t1, GL, parent=gcn, ns=5, nt=6, inset=-0.010)
            B.patch('Окантовка стекла', a - 0.03, b + 0.03, t0 - 0.025, t1 + 0.025, FRAMEG, parent=gcn, ns=5, nt=6, inset=-0.006)
# антенны, огни, приёмники давления
for root, cut in ((g_skin, False), (g_cut, True)):
    ga = group('Антенны, огни, приёмники давления', (0, 0, 1.0), root)
    for s, h in ((9.5, 0.40), (21.0, 0.35)):
        z0 = ztop(s) - 0.01
        plate('Антенна связной радиостанции', [(-s, 0, z0), (-(s + 0.55), 0, z0), (-(s + 0.40), 0, z0 + h), (-(s + 0.25), 0, z0 + h)], 0.03, BLK, normal=(0, 1, 0), parent=ga)
    for s, h in ((12.0, 0.30), (32.0, 0.25)):
        z0 = zbot(s) + 0.01
        plate('Подфюзеляжная антенна', [(-s, 0, z0), (-(s + 0.40), 0, z0), (-(s + 0.32), 0, z0 - h), (-(s + 0.20), 0, z0 - h)], 0.03, BLK, normal=(0, 1, 0), parent=ga)
    for s, z, up in ((14.0, ztop(14.0), 1), (27.0, zbot(27.0) - 0.0, -1)):
        cyl('Проблесковый маяк', (-s, 0, z - up * 0.02), (-s, 0, z + up * 0.12), 0.07, NAVR, seg=12, parent=ga)
    for sg in (1, -1):
        p = np.array(B.pt(2.75, ang(-0.25, sg), -0.005))
        tube('Приёмник воздушного давления', [tuple(p), tuple(p + np.array([0.0, sg * 0.12, 0])), tuple(p + np.array([0.45, sg * 0.12, 0]))], 0.016, STL, seg=8, parent=ga)
        p = np.array(B.pt(4.2, ang(0.05, sg), -0.005))
        plate('Датчик угла атаки', [tuple(p), tuple(p + np.array([-0.12, 0, 0])), tuple(p + np.array([-0.16, sg * 0.12, 0.0])), tuple(p + np.array([-0.08, sg * 0.12, 0]))], 0.01, STL, normal=(0, 0, 1), parent=ga)
    cyl('Хвостовой огонь', (-(LEN - 0.4), 0, ztop(LEN - 0.4) - 0.02), (-(LEN - 0.1), 0, ztop(LEN - 0.4) + 0.02), 0.04, DIAL, seg=10, parent=ga)
# надписи: «АЭРОФЛОТ» над иллюминаторами и бортовой номер
for root, cut in ((g_skin, False), (g_cut, True)):
    gt_ = group('Надписи', (0, 0, 0.9), root)
    for side in (1, -1):
        if cut and side > 0: continue
        text_on(B, 'АЭРОФЛОТ', side, 8.6, 4.86, 0.42, 0.075, gt_, BLUE, name='Надпись «АЭРОФЛОТ»')
        text_on(B, 'СССР-85040', side, 25.6, 4.86, 0.42, 0.075, gt_, BLUE, name='Бортовой номер')
# обтекатель центроплана
BF = Body([(16.2, 3.0, 0.8, 2.30), (17.6, 4.0, 1.4, 2.35), (19.5, 4.30, 1.66, 2.38), (25.5, 4.30, 1.66, 2.38), (28.5, 4.10, 1.50, 2.40), (30.5, 3.40, 1.10, 2.42), (31.6, 2.6, 0.7, 2.45)], p=2.6, n=80)
for root, cut in ((g_skin, False), (g_cut, True)):
    for nm, a0, a1 in (('правая', PI - 0.35, 1.5 * PI), ('левая', 1.5 * PI, 2 * PI + 0.35)):
        if cut and nm == 'левая': continue
        BF.patch(f'Обтекатель центроплана: {nm} половина', 16.25, 31.55, a0, a1, GREYP[1], parent=root, explode=(0, 0, -1.6), ns=16, nt=12)
# мотогондолы боковых двигателей
NACR = [(30.25, 0.86), (30.5, 0.915), (31.0, 0.93), (34.5, 0.93), (35.6, 0.905), (36.8, 0.80), (37.85, 0.565)]
def nac_r(s): return float(np.interp(s, [a for a, b in NACR], [b for a, b in NACR]))
for side in (1, -1):
    nmS = 'левая' if side > 0 else 'правая'; ax = (side * YE, ZE)
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and side > 0: continue
        gn2 = group(f'Мотогондола {nmS}', (0, side * 1.6, 0.3), root)
        tube('Обечайка воздухозаборника', [(-30.27, ax[0] + 0.81 * math.cos(a), ax[1] + 0.81 * math.sin(a)) for a in np.linspace(0, 2 * PI, 40, endpoint=False)], 0.055, SKIN[2], seg=10, parent=gn2, closed=True)
        revolve('Канал воздухозаборника', [(30.27, 0.765), (30.6, 0.745), (30.85, 0.735)], ax, DARK, seg=36, parent=gn2)
        for nm, a, b, mt in (('Передний капот', 30.30, 32.3, SKIN[0]), ('Створки капота', 32.32, 35.6, SKIN[1]), ('Обтекатель реверса', 35.62, 37.85, SKIN[0])):
            pr = [(s, nac_r(s)) for s in np.linspace(a, b, max(3, int((b - a) / 0.5) + 2))]
            revolve(nm, pr, ax, mt, seg=40, parent=gn2, n=len(pr))
        for a0, a1 in ((0.45, PI - 0.45), (PI + 0.45, 2 * PI - 0.45)):
            shell('Решётка реверса', [(s, nac_r(s) + 0.006) for s in (35.8, 36.7)], ax, DARK, a0, a1, seg=10, parent=gn2)
            for kk in range(6):
                ss = 35.85 + 0.15 * kk
                shell('Ребро решётки реверса', [(ss, nac_r(ss) + 0.012), (ss + 0.03, nac_r(ss + 0.03) + 0.012)], ax, SKIN[2], a0, a1, seg=10, parent=gn2)
        for s0_, s1_ in ((32.5, 33.6), (33.8, 35.2)):
            shell('Люк доступа к агрегатам', [(s, nac_r(s) + 0.006) for s in (s0_, s1_)], ax, DOOR, -PI / 2 - 0.5, -PI / 2 + 0.5, seg=6, parent=gn2)
        annulus_x('Срез сопла', 37.85, (ax[0], ax[1]), 0.53, 0.575, 0.02, HOT2, parent=gn2, seg=36)
        # пилон: обтекатель
        Spy = Surf([(1.80, 31.55, 4.9, ZE, 0.065), (YE - 0.7, 31.8, 4.4, ZE, 0.065)], side=side)
        for face in (1, -1):
            Spy.patch('Обтекатель пилона', 1.80, YE - 0.72, 0.0, 0.99, face, SKIN[1], nu=3, nx=14, parent=gn2)
# воздухозаборник и обтекатель среднего двигателя
Bi = Body([(30.5, 1.80, 7.74 - 5.45, (7.74 + 5.45) / 2), (31.2, 1.86, 7.68 - 5.1, (7.68 + 5.1) / 2), (34.5, 1.84, 7.63 - 4.95, (7.63 + 4.95) / 2),
           (35.5, 1.62, 7.48 - 4.85, (7.48 + 4.85) / 2), (36.5, 1.20, 7.30 - 4.85, (7.30 + 4.85) / 2), (37.6, 0.62, 7.36 - 5.0, (7.36 + 5.0) / 2), (38.6, 0.12, 7.45 - 5.2, (7.45 + 5.2) / 2)], p=2.4, n=80)
for root, cut in ((g_skin, False), (g_cut, True)):
    gi = group('Воздухозаборник среднего двигателя', (0, 0, 1.6), root)
    for nm, t0, t1 in QUAD:
        if cut and nm.endswith('левая'): continue
        Bi.patch(f'Обтекатель воздухозаборника: {nm}', 30.5, 38.6, t0, t1, WHITE[0], parent=gi, ns=14, nt=10)
    PP = [p_ for p_ in spline(DUCT_PTS, 30) if p_[0] < 35.2]
    if not cut: tube('Канал воздухозаборника (вход)', [(-a_, 0.0, b_) for a_, b_ in PP], lambda t: 0.795 - 0.04 * t, DARK, seg=28, parent=gi)
    tube('Обечайка воздухозаборника среднего двигателя', [(-30.47, 0.80 * math.cos(a), 6.85 + 0.80 * math.sin(a)) for a in np.linspace(0, 2 * PI, 40, endpoint=False)], 0.055, SKIN[2], seg=10, parent=gi, closed=True)
    th_ = np.linspace(0, 2 * PI, 40, endpoint=False)
    bridge('Лобовая панель воздухозаборника', [(-30.48, 0.85 * math.cos(a), 6.85 + 0.85 * math.sin(a)) for a in th_], [Bi.pt(30.5, a) for a in th_], WHITE[1], parent=gi)
# гондолы шасси
for side in (1, -1):
    Pd = BodyY(pod_tbl(side), p=2.1, n=60); nmS = 'левая' if side > 0 else 'правая'
    for root, cut in ((g_skin, False), (g_cut, True)):
        gp2 = group(f'Гондола шасси {nmS}', (0, side * 0.9, -0.9), root)
        Pd.patch('Носок гондолы', 22.85, 24.42, 0, 2 * PI, SKIN[1], parent=gp2, ns=8, nt=24)
        Pd.patch('Гондола шасси у стойки', 24.42, 25.48, -PI / 2 + 0.30, 1.5 * PI - 0.30, SKIN[0], parent=gp2, ns=4, nt=22)
        Pd.patch('Гондола шасси', 25.48, 29.6, 0, 2 * PI, SKIN[0], parent=gp2, ns=6, nt=24)
        for th in (1.5 * PI - 0.36, 1.5 * PI + 0.36):
            Pd.patch('Стык створок гондолы', 25.5, 29.8, th - 0.02, th + 0.02, SEAM, parent=gp2, ns=4, nt=2, inset=-0.006)
        Pd.patch('Стык створок гондолы', 25.5, 29.8, 1.5 * PI - 0.012, 1.5 * PI + 0.012, SEAM, parent=gp2, ns=4, nt=2, inset=-0.006)
        Pd.patch('Хвостовой обтекатель гондолы', 29.6, 31.4, 0, 2 * PI, SKIN[1], parent=gp2, ns=6, nt=24)

# ---------------------------------------------------------------- обшивка крыла
def wpanel(W, title, u0, u1, x0, x1, face, mt, root, ex, nx=20, nu=None):
    return W.patch(title, u0, u1, x0, x1, face, mt, nx=nx, nu=nu, parent=root, explode=ex, gap=0.004)
WSPANS = [(YR, 4.2), (4.2, 7.0), (7.0, 10.0), (10.0, 14.0), (14.0, 18.3)]
TE_FILL = [(YR, FLAPS[0][0]), (FLAPS[0][1], FLAPS[1][0]), (FLAPS[1][1], AIL[0]), (AIL[1], 18.3)]
SP_GAPS = [(YR, 2.3), (4.9, 6.5), (9.4, 9.5), (12.4, 18.3)]
for side in (1, -1):
    W = WS[side]; nmS = 'левая' if side > 0 else 'правая'
    for i, (u0, u1) in enumerate(WSPANS):
        for face in (1, -1):
            fn = 'верхняя' if face > 0 else 'нижняя'
            ex = W.normal((u0 + u1) / 2, 0.4, face) * 0.8 + np.array([0, side * 1.6, 0])
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and side > 0 and face > 0: continue
                title = f'Обшивка крыла: {nmS} консоль, {fn} панель {i + 1}'
                x0 = 0.0 if i == 0 else 0.095
                x1 = 0.585 if face > 0 else XH
                p = wpanel(W, title, u0, u1, x0, x1, face, SKIN[(i + (face > 0)) % 3], root, ex)
                if face > 0:
                    for a, b in SP_GAPS:
                        a_, b_ = max(a, u0), min(b, u1)
                        if b_ - a_ > 0.02: W.patch(title + ' (перед закрылком)', a_ - 0.004, b_ + 0.004, 0.585, XH, face, SKIN[0], nx=4, nu=2, parent=p)
                for a, b in TE_FILL:
                    a_, b_ = max(a, u0), min(b, u1)
                    if b_ - a_ > 0.02: W.patch(title + ' (у задней кромки)', a_ - 0.004, b_ + 0.004, XH, 0.995, face, SKIN[0], nx=8, nu=2, parent=p)
                if face < 0 and i > 0:
                    for uc in np.linspace(u0 + 0.7, u1 - 0.7, 2):
                        W.patch('Лючок крыла', uc - 0.22, uc + 0.22, 0.30, 0.45, face, DOOR, nx=4, nu=3, inset=-0.004, parent=p)
                if face > 0 and i in (1, 2, 3):
                    uc = (u0 + u1) / 2; c = np.array(W.pt(uc, 0.40, 1)); n_ = W.normal(uc, 0.40, 1)
                    cyls('Горловина заправки топливом', [(tuple(c - n_ * 0.005), tuple(c + n_ * 0.012), 0.08)], DOOR, seg=12, parent=p)
                if i == 4:
                    W.solid(f'Законцовка крыла: {nmS} консоль', 18.29, YTIP, 0.0, 0.99, SKIN[0], parent=p, nx=14, nu=3)
    # обтекатели рельсов закрылков
    for u in (3.6, 8.2, 10.9):
        for root, cut in ((g_skin, False), (g_cut, True)):
            le, c, z, t = W.st(u); s0_ = le + 0.62 * c; s1_ = le + c + 0.9
            zz = z - half_t(0.7, t) * c
            revolve('Обтекатель рельса закрылка', [(s0_, 0.03), (s0_ + 0.5, 0.16), (s0_ + 1.6, 0.19), (s1_ - 0.4, 0.13), (s1_, 0.02)], (side * u, zz - 0.04), SKIN[1], seg=12, parent=root, explode=(0, side * 1.6, -0.6), cap1=True)
# оперение: обшивка, законцовки, обтекатель на вершине киля, флаг
FSPANS = [(5.0, 8.0), (8.0, 10.95)]
for i, (u0, u1) in enumerate(FSPANS):
    for face in (1, -1):
        for root, cut in ((g_skin, False), (g_cut, True)):
            if cut and face > 0: continue
            p = F.patch(f'Обшивка киля, {"левая" if face > 0 else "правая"} панель {i + 1}', u0, u1, 0.0, FXR, face, WHITE[(i + (face > 0)) % 2], nx=20, parent=root, explode=(0, face * 0.9, 0.5), gap=0.004)
            if i == 0: F.patch('Обшивка киля под рулём', u0, RUD[0] + 0.004, FXR, 0.995, face, WHITE[0], nx=8, nu=2, parent=p)
            if i == 1:
                F.patch('Обшивка киля над рулём', RUD[1] - 0.004, u1, FXR, 0.99, face, WHITE[0], nx=8, nu=2, parent=p)
                F.solid('Законцовка киля', u1 - 0.005, 11.15, 0.0, 0.99, WHITE[1], parent=p, nx=14, nu=2)
for root, cut in ((g_skin, False), (g_cut, True)):
    revolve('Обтекатель узла стабилизатора', [(40.6, 0.02), (41.0, 0.14), (41.8, 0.24), (43.6, 0.26), (45.2, 0.18), (46.2, 0.02)], (0.0, ZS - 0.02), WHITE[0], seg=20, parent=root, explode=(0, 0, 1.4), cap0=True, cap1=True)
for side in (1, -1):
    S = TS[side]
    for i, (u0, u1) in enumerate(((0.2, 3.3), (3.3, 6.45))):
        for face in (1, -1):
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and side > 0 and face > 0: continue
                ex = S.normal((u0 + u1) / 2, 0.4, face) * 0.6 + np.array([0, side * 1.0, 0.6])
                p = S.patch(f'Обшивка стабилизатора: {"левая" if side > 0 else "правая"} половина, {"верхняя" if face > 0 else "нижняя"} панель {i + 1}', u0, u1, 0.0, SXR, face, SKIN[(i + (face > 0)) % 3], nx=18, parent=root, explode=ex, gap=0.004)
                if i == 0: S.patch('Обшивка у корня руля высоты', u0, ELV[0] + 0.004, SXR, 0.995, face, SKIN[0], nx=8, nu=2, parent=p)
                if i == 1 and face > 0: S.solid('Законцовка стабилизатора', u1 - 0.005, 6.79, 0.0, 0.99, SKIN[0], parent=p, nx=12, nu=2)
def fin_decal(name, s0, s1, z0, z1, face, mt, parent, lift=0.006, n=4):
    V = []
    for z in np.linspace(z0, z1, n):
        le, c, off, t = F.st(z)
        for s in np.linspace(s0, s1, n): V.append(F.pt(z, (s - le) / c, face, -lift))
    return mesh(name, V, grid_faces(n, n, flip=face < 0), mt, parent=parent, smooth=False)
def fin_strokes(name, polys, w, face, mt, parent, lift=0.009):
    V = []; Fc = []
    for P_, cl in polys:
        for q in stroke(P_, w, cl):
            b = len(V)
            for qs, qz in q:
                le, c, off, t = F.st(qz); V.append(F.pt(qz, (qs - le) / c, face, -lift))
            Fc.append((b, b + 1, b + 2, b + 3) if face > 0 else (b + 3, b + 2, b + 1, b))
    return mesh(name, V, Fc, mt, parent=parent, smooth=False)
FL = (39.45, 41.05, 8.45, 9.50)
for face in (1, -1):
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and face > 0: continue
        gfl_ = group('Флаг СССР на киле', (0, face * 0.9, 0.5), root)
        fin_decal('Флаг', *FL, face, REDF, gfl_)
        sx = FL[0] + 0.30; zt = FL[3] - 0.17
        c = np.array(F.pt(zt, (sx - F.st(zt)[0]) / F.st(zt)[1], face, -0.010))
        star('Звезда', c, (0, face, 0), (0, 0, 1), 0.075, GOLD, parent=gfl_, lift=0.0)
        zm = FL[3] - 0.45
        arc = [(sx + 0.15 * math.cos(math.radians(a)), zm + 0.15 * math.sin(math.radians(a))) for a in np.linspace(200, 400, 9)]
        fin_strokes('Серп и молот', [(arc, False), ([(sx - 0.13, zm - 0.14), (sx + 0.10, zm + 0.10)], False), ([(sx + 0.03, zm + 0.17), (sx + 0.17, zm + 0.03)], False)], 0.035, face, GOLD, gfl_)

# ---------------------------------------------------------------- аннотации
EXT = [
    ('Кабина экипажа', B.pt(2.8, PI / 2, -0.01), 'Экипаж три-четыре человека: два лётчика, бортинженер справа за вторым лётчиком и штурман слева за командиром. Над головой — верхний пульт, между лётчиками — пульт с тремя РУД.'),
    ('Пассажирские салоны', B.pt(24.0, 2 * PI + TH_WIN, -0.02), 'Два салона с креслами по три по обе стороны прохода, в модели 162 места. Между салонами — средняя дверь, кухня и гардероб, туалеты в начале и в конце.'),
    ('Крыло', WS[-1].pt(11.0, 0.40, 1), 'Стреловидное крыло с трёхлонжеронным кессоном; отсеки кессона служат топливными баками. Центроплан проходит под полом салона.'),
    ('Механизация крыла', WS[1].pt(9.0, 0.80, 1), 'Предкрылки на передней кромке, трёхщелевые закрылки, интерцепторы перед закрылками и элероны с триммерами.'),
    ('Двигатели НК-8-2', (-33.5, YE + 0.95, ZE), 'Три двухконтурных НК-8-2 конструкции Н. Д. Кузнецова тягой по 9500 кгс. Боковые висят на пилонах и имеют реверс тяги.'),
    ('Средний двигатель и ВСУ', (-31.0, 0, 7.4), 'Средний двигатель стоит в хвостовой части и получает воздух через воздухозаборник у основания киля и S-образный канал. Под каналом — вспомогательная силовая установка.'),
    ('Шасси', HS_GEAR, 'Носовая опора со спаренными колёсами убирается вперёд. Основные опоры с шестиколёсными тележками убираются назад в гондолы на крыле, тележка при этом переворачивается.'),
    ('Оперение', HS_EMP, 'Т-образное оперение: стабилизатор на вершине киля переставляется в полёте, на рулях высоты и руле направления есть триммеры.'),
]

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
    elif r.name[:2] in ('01', '02'): clamp_inside(0.008)(o)

def est_size():
    tot = 0; by = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        me = o.data; flat = not any(p.use_smooth for p in me.polygons)
        nv = sum(len(p.vertices) for p in me.polygons) if flat else len(me.vertices)
        nt = sum(len(p.vertices) - 2 for p in me.polygons)
        b = nv * 24 + nt * 6 + 300
        r = o
        while r.parent is not None: r = r.parent
        by[r.name] = by.get(r.name, 0) + b; tot += b
    for kk, vv in sorted(by.items()): print(f'{vv / 1e6:6.2f} MB  {kk}')
    print('est total', round(tot / 1e6, 2), 'MB', 'objects', sum(1 for o in bpy.data.objects))
if os.environ.get('CHK'):
    est_size()
    tri = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
    print('tris', tri, 'seats', NSEAT[0])
    sys.exit(0)
est_size()
finish(OUT, 'tu-154', EXT, {'01 • Фюзеляж: носовая и средняя часть', '02 • Хвостовая часть фюзеляжа', '04 • Пассажирские салоны',
                            '09 • Багажные отсеки и оборудование', '11 • Центроплан'}, 'tu-154')
