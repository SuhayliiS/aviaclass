# Ил-28: фронтовой бомбардировщик ОКБ С. В. Ильюшина (1948), два ТРД ВК-1 в мотогондолах под крылом, экипаж из трёх человек.
# Конструктивная модель со съёмной обшивкой. Обводы сняты с чертежа трёх видов со страницы самолёта (49,46 px/м):
# длина без пушек ≈16,8 м, размах 21,45 м. Продольные положения кабин, мотогондол и шасси — по виду сбоку.
# Расстановка шпангоутов, нервюр и агрегатов внутри — учебная.
# Запуск: python3 il28.py -- <папка вывода>
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from jetlib import reset, mat, spline
from structlib import *

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/il28'
os.makedirs(OUT, exist_ok=True)
reset()

# ---------------------------------------------------------------- материалы
SKIN = [mat('Обшивка', (0.77, 0.78, 0.79), 0.82, 0.30), mat('Обшивка, лист 2', (0.71, 0.72, 0.74), 0.82, 0.34),
        mat('Обшивка, лист 3', (0.81, 0.81, 0.80), 0.8, 0.28), mat('Обшивка, лист 4', (0.74, 0.745, 0.75), 0.84, 0.38)]
DOOR = mat('Лючки', (0.66, 0.67, 0.69), 0.75, 0.42)
FR = mat('Силовой набор (грунт)', (0.46, 0.52, 0.40), 0.15, 0.6)
STL = mat('Сталь', (0.42, 0.43, 0.45), 0.9, 0.35)
DARK = mat('Канал, ниша', (0.10, 0.10, 0.11), 0.2, 0.7)
BAYM = mat('Отсек (грунт)', (0.36, 0.42, 0.33), 0.1, 0.7)
ENG = mat('Двигатель', (0.36, 0.35, 0.33), 0.85, 0.42)
ALU = mat('Корпус компрессора', (0.60, 0.61, 0.62), 0.9, 0.3)
BLADE = mat('Крыльчатка и лопатки', (0.70, 0.70, 0.72), 0.95, 0.25)
HOT = mat('Горячая часть', (0.47, 0.38, 0.30), 0.8, 0.45)
PIPE = mat('Трубопроводы', (0.62, 0.44, 0.26), 0.85, 0.4)
CAB = mat('Кабина', (0.30, 0.36, 0.34), 0.1, 0.65)
BLK = mat('Приборная доска', (0.06, 0.06, 0.07), 0.1, 0.5)
DIAL = mat('Шкала прибора', (0.85, 0.85, 0.80), 0.0, 0.4)
GL = mat('Остекление', (0.55, 0.68, 0.75), 0.0, 0.05, 0.26)
ARMG = mat('Бронестекло', (0.42, 0.56, 0.60), 0.0, 0.05, 0.42)
OPT = mat('Оптика прицела', (0.15, 0.25, 0.35), 0.3, 0.1)
TYRE = mat('Шина', (0.05, 0.05, 0.05), 0.0, 0.85)
HUB = mat('Колёсный диск', (0.32, 0.40, 0.30), 0.4, 0.5)
GEAR = mat('Стойки шасси', (0.62, 0.63, 0.65), 0.9, 0.28)
CHROME = mat('Шток амортизатора', (0.85, 0.86, 0.88), 1.0, 0.12)
TANK = mat('Топливный бак', (0.45, 0.33, 0.20), 0.0, 0.8)
GUN = mat('Пушки', (0.13, 0.13, 0.14), 0.85, 0.45)
AMMO = mat('Патронные ящики', (0.34, 0.39, 0.29), 0.2, 0.6)
BRASS = mat('Снаряды', (0.72, 0.56, 0.26), 0.9, 0.35)
BOMB = mat('Бомбы', (0.30, 0.33, 0.26), 0.3, 0.6)
BOMBN = mat('Головная часть бомбы', (0.55, 0.50, 0.20), 0.4, 0.5)
EQ = mat('Оборудование', (0.25, 0.28, 0.27), 0.3, 0.55)
RED = mat('Звезда', (0.70, 0.05, 0.04), 0.0, 0.5)
WHT = mat('Белая окантовка', (0.92, 0.92, 0.90), 0.0, 0.5)
YEL = mat('Рукоятки катапульты', (0.85, 0.65, 0.10), 0.0, 0.5)
SEAT = mat('Кресло', (0.22, 0.24, 0.22), 0.3, 0.6)
CUSH = mat('Подушка, ремни', (0.30, 0.22, 0.14), 0.0, 0.8)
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

def shell(name, profile, axf, material, a0, a1, seg=32, parent=None, explode=None, n=None):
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

def bez(p0, p1, p2, n=10):
    p0, p1, p2 = map(np.array, (p0, p1, p2))
    return [tuple((1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2) for t in np.linspace(0, 1, n)]

def red_star(name, c, n, up, R, parent):
    """Звезда ВВС 1950-х: красная с белой полосой и тонкой красной каймой."""
    star(name + ' (кайма)', c, n, up, R * 1.30, RED, parent=parent, lift=0.004)
    star(name + ' (белая окантовка)', c, n, up, R * 1.19, WHT, parent=parent, lift=0.007)
    star(name, c, n, up, R, RED, parent=parent, lift=0.010)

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

def dials(name, pts, normal, parent, rim=STL):
    """Приборы: ободки и шкалы на панели. pts=[(центр, радиус)], normal — нормаль панели."""
    n = np.array(normal, float); n /= np.linalg.norm(n)
    cyls('Ободки приборов', [(tuple(np.array(c) - n * 0.004), tuple(np.array(c) + n * 0.012), r + 0.006) for c, r in pts], rim, seg=16, parent=parent)
    cyls(name, [(tuple(np.array(c) + n * 0.012), tuple(np.array(c) + n * 0.014), r) for c, r in pts], DIAL, seg=16, parent=parent)

class YBody(Body):
    """Тело со смещённой по Y осью (мотогондола)."""
    def __init__(self, table, p, y0, n=300):
        super().__init__(table, p=p, n=n); self.y0 = y0
    def pt(self, s, th, inset=0.0):
        x, y, z = Body.pt(self, s, th, inset); return (x, y + self.y0, z)

def th_at(Bd, s, z, side=1):
    lo, hi = -PI / 2, PI / 2
    for _ in range(40):
        m = (lo + hi) / 2
        if Bd.pt(s, m)[2] < z: lo = m
        else: hi = m
    return m if side > 0 else PI - m

def wing_box(W, name, u0, u1, x0, x1, inset, material, parent, nx=8, nu=4):
    xs = np.linspace(x0, x1, nx); loop = [(x, 1) for x in xs[::-1]] + [(x, -1) for x in xs]
    m = len(loop); V = []
    for u in np.linspace(u0, u1, nu):
        for x, f in loop: V.append(W.pt(u, x, f, inset))
    F = grid_faces(nu, m, closed_m=True) + [tuple(range(m))[::-1], tuple((nu - 1) * m + j for j in range(m))]
    return mesh(name, V, F, material, parent)

def wing_stringer(W, xc, face, u0, u1, parent, h=0.024, b=0.018):
    c = W.st((u0 + u1) / 2)[1]; dx = b / 2 / c; us = np.linspace(u0, u1, max(4, int((u1 - u0) / 0.5) + 2)); V = []
    for u in us: V += [W.pt(u, xc - dx, face, 0.004), W.pt(u, xc + dx, face, 0.004), W.pt(u, xc + dx, face, h), W.pt(u, xc - dx, face, h)]
    F = [(i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k) for i in range(len(us) - 1) for k in range(4)]
    F += [(0, 1, 2, 3), tuple((len(us) - 1) * 4 + k for k in (3, 2, 1, 0))]
    return mesh('Стрингер', V, F, FR, parent, smooth=False)

def split_surface(W, name, u0, u1, x0, tab, mat_main, parent, nx=14):
    """Руль/элерон с триммером: tab=(u0,u1) — триммер у задней кромки."""
    W.solid(name, u0, tab[0], x0, 0.995, mat_main, parent=parent, nx=nx)
    W.solid(name, tab[0], tab[1], x0, 0.90, mat_main, parent=parent, nx=nx)
    W.solid(name, tab[1], u1, x0, 0.995, mat_main, parent=parent, nx=nx)
    W.solid('Триммер', tab[0] + 0.01, tab[1] - 0.01, 0.905, 0.995, DOOR, parent=parent, nx=6)

def tri_report():
    rep = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        r = o
        while r.parent is not None: r = r.parent
        rep[r.name] = rep.get(r.name, 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
    for k in sorted(rep): print(f'  {k:45s} {rep[k]:7d}')

# ---------------------------------------------------------------- фюзеляж: (s, ширина, верх, низ)
RAW = [(0.03, 0.14, 2.46, 2.36), (0.5, 1.02, 2.86, 2.16), (1.0, 1.39, 3.02, 2.04), (1.5, 1.62, 3.17, 1.93), (2.05, 1.71, 3.31, 1.84),
       (2.5, 1.75, 3.41, 1.77), (3.0, 1.78, 3.44, 1.72), (4.0, 1.80, 3.45, 1.68), (10.5, 1.80, 3.44, 1.68), (11.0, 1.68, 3.44, 1.69),
       (12.0, 1.56, 3.44, 1.72), (13.0, 1.44, 3.43, 1.76), (14.0, 1.27, 3.40, 1.81), (15.0, 1.10, 3.35, 1.88), (15.8, 0.96, 3.28, 1.96),
       (16.3, 0.82, 3.12, 2.05), (16.6, 0.66, 2.88, 2.16), (16.78, 0.52, 2.72, 2.24)]
B = Body([(s, w, t - b, (t + b) / 2) for s, w, t, b in RAW], p=2.15)
GLZ = 2.08                               # граница остекления носа
COCK = (2.25, 4.15); CAB_TH = (math.radians(62), math.radians(118))
SPLIT = 11.0                             # стык хвостовой части
BAY = (5.90, 10.30); BAY_TH = (math.radians(240), math.radians(300))
GUNC = (14.30, 16.60)                    # кормовая герметичная кабина
WIN = (15.30, 16.22, math.radians(22), math.radians(56))   # боковые окна стрелка
RGL = (16.24, 16.62, math.radians(14), math.radians(166))  # кормовое остекление
TEND = 16.78

# крыло (нужно для расстановки шпангоутов)
def wz(y): return 2.33 + (y - 0.9) * 0.032
def wst(y, le, te, t): return (y, le, te - le, wz(y), t)
WING = [wst(0.9, 6.48, 10.52, 0.12), wst(3.21, 6.49, 9.88, 0.12), wst(5.0, 6.50, 9.39, 0.115), wst(10.0, 6.54, 8.01, 0.105), wst(10.72, 6.70, 7.75, 0.09)]
SPF, SPR = 0.20, 0.62
S_SPF = WING[0][1] + SPF * WING[0][2]; S_SPR = WING[0][1] + SPR * WING[0][2]
YE = 3.21; ZE = 2.08; NW = 0.55          # ось двигателя, полуширина зоны мотогондолы в крыле

FR_S = sorted(set([round(x, 2) for x in np.arange(2.30, 16.6, 0.40)] + [GLZ + 0.02, 4.15, round(S_SPF, 2), round(S_SPR, 2), BAY[0], BAY[1], SPLIT, GUNC[0]]))
FR_S = [s for i, s in enumerate(FR_S) if i == 0 or s - FR_S[i - 1] > 0.12]
STRONG = {GLZ + 0.02, 4.15, round(S_SPF, 2), round(S_SPR, 2), BAY[0], BAY[1], SPLIT, GUNC[0]}
g_fus = group('01 • Фюзеляж: носовая и средняя часть', (0.4, 0, 0.3))
g_tail = group('02 • Хвостовая часть фюзеляжа', (-1.6, 0, 0.3))
f1 = group('Шпангоуты носовой и средней части', (0, 0, 0.3), g_fus); f2 = group('Стрингеры и бимсы', (0, 0, -0.2), g_fus)
f3 = group('Шпангоуты хвостовой части', (0, 0, 0.25), g_tail); f4 = group('Стрингеры хвостовой части', (0, 0, -0.2), g_tail)
for i, s in enumerate(FR_S):
    par = f3 if s > SPLIT + 0.01 else f1
    strong = s in STRONG
    d = 0.10 if strong else 0.05; th = 0.035 if strong else 0.02
    nm = f'Шпангоут {i+1}' + (' (усиленный)' if strong else '')
    mt = STL if strong else FR
    if COCK[0] < s < COCK[1]:
        B.ring(nm, s, d, th, mt, th0=CAB_TH[1], th1=CAB_TH[0] + 2 * PI, seg=56, parent=par)
    elif BAY[0] + 0.01 < s < BAY[1] - 0.01:
        B.ring(nm, s, d, th, mt, th0=BAY_TH[1] - 2 * PI, th1=BAY_TH[0], seg=56, parent=par)
    elif WIN[0] < s < RGL[1]:
        B.ring(nm, s, d, th, mt, th0=-PI / 2 - 0.2, th1=WIN[2], seg=24, parent=par)
        B.ring(nm, s, d, th, mt, th0=PI - WIN[2], th1=1.5 * PI + 0.2, seg=24, parent=par)
        if s < RGL[0]: B.ring(nm, s, d, th, mt, th0=WIN[3], th1=PI - WIN[3], seg=20, parent=par)
    else:
        B.ring(nm, s, d, th, mt, seg=64, parent=par)
# гермоперегородки: за кабиной лётчика и перед кабиной стрелка
for s, par, nm in ((4.15, f1, 'Задняя гермоперегородка передней кабины'), (GUNC[0], f3, 'Передняя гермоперегородка кабины стрелка')):
    V = [B.pt(s, t, 0.02) for t in np.linspace(0, 2 * PI, 48, endpoint=False)]; zc = B.sec(s)[2]
    mesh(nm, V + [(-s, 0, zc)], [(48, j, (j + 1) % 48) for j in range(48)], BAYM, parent=par, smooth=False)
    for t in np.linspace(0, 2 * PI, 8, endpoint=False):
        q = B.pt(s, t, 0.04)
        tube('Ребро гермоперегородки', [(-s + 0.03, 0, zc), (-s + 0.03, q[1], q[2])], 0.014, FR, seg=6, parent=par)
NSTR = 22
for k in range(NSTR):
    th = 2 * PI * k / NSTR + PI / NSTR
    segs = [(GLZ + 0.02, SPLIT - 0.02)]
    if CAB_TH[0] - 0.05 < th < CAB_TH[1] + 0.05: segs = [(GLZ + 0.02, COCK[0]), (COCK[1], SPLIT - 0.02)]
    elif BAY_TH[0] - 0.05 < th < BAY_TH[1] + 0.05: segs = [(GLZ + 0.02, BAY[0]), (BAY[1], SPLIT - 0.02)]
    for a, b in segs: B.stringer('Стрингер', th, a, b, FR, parent=f2)
    tsegs = [(SPLIT + 0.05, TEND - 0.15)]
    thm = th % (2 * PI)
    if WIN[2] - 0.04 < thm < WIN[3] + 0.04 or PI - WIN[3] - 0.04 < thm < PI - WIN[2] + 0.04: tsegs = [(SPLIT + 0.05, WIN[0])]
    elif RGL[2] < thm < RGL[3]: tsegs = [(SPLIT + 0.05, RGL[0])]
    for a, b in tsegs: B.stringer('Стрингер', th, a, b, FR, parent=f4, h=0.03)
for th in BAY_TH:
    B.stringer('Бимс бомбоотсека', th, BAY[0] - 0.4, BAY[1] + 0.4, STL, h=0.10, b=0.06, parent=f2)
for th in CAB_TH:
    B.stringer('Бимс выреза кабины', th, COCK[0] - 0.15, COCK[1] + 0.3, STL, h=0.07, b=0.04, parent=f2)
# центроплан: лонжероны проходят через фюзеляж над бомбоотсеком
gcp = group('Центроплан', (0, 0, 0.5), g_fus)
Wc = Surf([(-0.9, 6.48, 4.04, wz(0.9), 0.12), (0.9, 6.48, 4.04, wz(0.9), 0.12)], side=1)
Wc.spar('Передний лонжерон центроплана', SPF, -0.9, 0.9, STL, flange=0.09, parent=gcp)
Wc.spar('Задний лонжерон центроплана', SPR, -0.9, 0.9, STL, flange=0.08, parent=gcp)
for u in (-0.45, 0.0, 0.45): Wc.rib('Нервюра центроплана', u, 0.12, 0.70, FR, parent=gcp)
HS.append(('Фюзеляж', B.pt(12.4, math.radians(40)), 'Фюзеляж-полумонокок: шпангоуты, стрингеры и работающая обшивка. Вырез бомбоотсека окантован балками-бимсами, лонжероны центроплана проходят над ним.'))

# ---------------------------------------------------------------- кабина штурмана (остеклённый нос)
g_nav = group('03 • Кабина штурмана', (1.6, 0, 0.2))
gng = group('Остекление носа', (0.5, 0, 0.3), g_nav)
B.patch('Остекление кабины штурмана', 0.04, GLZ, 0, 2 * PI, GL, ns=26, nt=56, parent=gng, inset=-0.003)
for s in (0.10, 0.55, 1.15, 1.62, GLZ - 0.01):
    B.ring('Переплёт остекления', s, 0.035, 0.035, STL, seg=48, parent=gng)
for th in (0.0, 0.55, 1.1, PI / 2, PI - 1.1, PI - 0.55, PI, 1.25 * PI, 1.75 * PI):
    B.stringer('Переплёт остекления', th, 0.12, GLZ, STL, h=0.03, b=0.035, parent=gng, ns=24)
zfN = 2.08
plate('Оптически плоское стекло прицела', [B.pt(0.55, 1.5 * PI - 0.5, 0.02), B.pt(0.55, 1.5 * PI + 0.5, 0.02), B.pt(1.12, 1.5 * PI + 0.45, 0.02), B.pt(1.12, 1.5 * PI - 0.45, 0.02)],
      0.012, OPT, normal=(0.2, 0, 1), parent=gng)
plate('Пол кабины штурмана', [(-0.5, 0.42, zfN), (-2.2, 0.72, zfN), (-2.2, -0.72, zfN), (-0.5, -0.42, zfN)], 0.02, CAB, parent=g_nav)
gs = group('Прицел ОПБ-5', (0.3, 0, 0.5), g_nav)
box('Основание прицела', (-0.95, 0, zfN + 0.06), (0.36, 0.32, 0.10), EQ, parent=gs)
cyl('Визирная головка (объектив вниз)', (-0.90, 0, zfN - 0.02), (-0.90, 0, zfN + 0.42), 0.085, BLK, seg=20, parent=gs)
cyl('Объектив', (-0.90, 0, zfN - 0.03), (-0.90, 0, zfN - 0.01), 0.07, OPT, seg=20, parent=gs)
box('Гироскопический стабилизатор', (-0.90, 0, zfN + 0.50), (0.24, 0.22, 0.20), EQ, parent=gs)
box('Счётно-решающий блок', (-1.05, -0.22, zfN + 0.36), (0.26, 0.16, 0.34), EQ, parent=gs)
cyl('Тубус окуляра', (-0.92, 0, zfN + 0.58), (-1.22, 0, zfN + 0.72), 0.04, BLK, seg=16, parent=gs)
cyl('Наглазник', (-1.22, 0, zfN + 0.72), (-1.27, 0, zfN + 0.74), 0.05, CUSH, seg=16, parent=gs)
cyls('Рукоятки и маховички прицела', [((-0.95, 0.12, zfN + 0.48), (-0.95, 0.20, zfN + 0.48), 0.035), ((-1.0, -0.31, zfN + 0.42), (-1.0, -0.35, zfN + 0.42), 0.05),
                                     ((-1.12, -0.31, zfN + 0.30), (-1.12, -0.35, zfN + 0.30), 0.04)], STL, seg=14, parent=gs)
box('Шкала прицела', (-1.02, -0.30, zfN + 0.48), (0.10, 0.02, 0.06), DIAL, parent=gs)
# кресло штурмана
gsn = group('Кресло штурмана', (0, 0, 0.6), g_nav)
sn = 1.62
cyl('Колонка кресла', (-sn, 0, zfN), (-sn, 0, zfN + 0.28), 0.05, STL, seg=14, parent=gsn)
boxes('Чашка сиденья', [((-sn, 0, zfN + 0.32), (0.42, 0.44, 0.04)), ((-sn, 0.21, zfN + 0.40), (0.42, 0.02, 0.14)), ((-sn, -0.21, zfN + 0.40), (0.42, 0.02, 0.14))], SEAT, parent=gsn)
box('Подушка', (-sn, 0, zfN + 0.37), (0.38, 0.40, 0.07), CUSH, parent=gsn)
plate('Спинка кресла штурмана', [(-sn - 0.2, 0.2, zfN + 0.36), (-sn - 0.27, 0.2, zfN + 0.90), (-sn - 0.27, -0.2, zfN + 0.90), (-sn - 0.2, -0.2, zfN + 0.36)], 0.04, SEAT, normal=(1, 0, 0.13), parent=gsn)
plate('Подушка спинки', [(-sn - 0.17, 0.17, zfN + 0.42), (-sn - 0.23, 0.17, zfN + 0.84), (-sn - 0.23, -0.17, zfN + 0.84), (-sn - 0.17, -0.17, zfN + 0.42)], 0.03, CUSH, normal=(1, 0, 0.13), parent=gsn)
# приборная доска и столик штурмана
gpn = group('Оборудование штурмана', (0, 0.4, 0), g_nav)
plate('Приборная доска штурмана', [(-1.15, 0.58, zfN + 0.55), (-1.75, 0.62, zfN + 0.55), (-1.75, 0.62, zfN + 0.85), (-1.15, 0.58, zfN + 0.85)], 0.025, BLK, normal=(0, 1, 0), parent=gpn)
dials('Приборы штурмана', [((-1.25 - 0.13 * k, 0.595 - 0.003 * k, zfN + 0.62 + 0.14 * j), 0.045) for k in range(4) for j in range(2)], (0, -1, 0), gpn)
box('Штурманский столик', (-1.45, -0.50, zfN + 0.55), (0.50, 0.30, 0.03), CAB, parent=gpn)
box('Опора столика', (-1.45, -0.62, zfN + 0.28), (0.04, 0.04, 0.52), STL, parent=gpn)
box('Радиокомпас', (-2.0, -0.55, zfN + 0.25), (0.25, 0.22, 0.30), EQ, parent=gpn)
box('Кислородный прибор', (-2.0, 0.58, zfN + 0.4), (0.18, 0.08, 0.22), EQ, parent=gpn)
box('Аварийный люк штурмана (рама)', (-1.25, 0, zfN - 0.02), (0.55, 0.55, 0.02), STL, parent=g_nav)
HS.append(('Кабина штурмана', (-1.0, 0, 2.95), 'Штурман сидит в остеклённом носу. Перед ним оптический прицел ОПБ-5: через плоское стекло в днище носа он ведёт прицеливание при бомбометании.'))

# ---------------------------------------------------------------- кабина лётчика
g_cab = group('04 • Кабина лётчика', (0.3, 0, 1.2))
zf = 2.62
plate('Пол кабины лётчика', [(-2.2, 0.50, zf), (-4.15, 0.62, zf), (-4.15, -0.62, zf), (-2.2, -0.50, zf)], 0.02, CAB, parent=g_cab)
for sg in (1, -1):
    yw = sg * 0.64
    for s in (2.6, 3.0, 3.4, 3.8):
        box('Стойка борта кабины', (-s, sg * 0.66, (zf + 3.2) / 2), (0.03, 0.03, 3.2 - zf), FR, parent=g_cab)
    box('Боковой пульт', (-3.35, sg * 0.53, 3.08), (1.1, 0.16, 0.05), EQ, parent=g_cab)
    box('Стенка бокового пульта', (-3.35, sg * 0.45, 2.85), (1.1, 0.012, 0.46), EQ, parent=g_cab)
    boxes('Тумблеры и щитки пульта', [((-2.95 - 0.12 * k, sg * 0.53, 3.115), (0.05, 0.04, 0.03)) for k in range(8)], BLK, parent=g_cab)
    cyl('Педаль: тяга', (-2.45, sg * 0.16, zf + 0.12), (-2.65, sg * 0.16, zf + 0.06), 0.012, STL, seg=8, parent=g_cab)
    plate('Педаль', [(-2.40, sg * 0.11, zf + 0.06), (-2.40, sg * 0.21, zf + 0.06), (-2.46, sg * 0.21, zf + 0.28), (-2.46, sg * 0.11, zf + 0.28)], 0.02, BLK, normal=(1, 0, -0.3), parent=g_cab)
cyl('Ось педалей', (-2.58, 0.22, zf + 0.06), (-2.58, -0.22, zf + 0.06), 0.02, STL, seg=10, parent=g_cab)
for k in range(2):
    cyl('Рычаг управления двигателем', (-3.3, 0.55 - k * 0.05, 3.10), (-3.16, 0.55 - k * 0.05, 3.27), 0.011, STL, seg=8, parent=g_cab)
    cyl('Рукоятка РУД', (-3.16, 0.55 - k * 0.05, 3.27), (-3.14, 0.55 - k * 0.05, 3.32), 0.022, BLK, seg=10, parent=g_cab)
box('Сектор газа', (-3.25, 0.53, 3.12), (0.36, 0.12, 0.04), EQ, parent=g_cab)
# штурвальная колонка
box('Основание колонки', (-2.95, 0, zf + 0.05), (0.18, 0.22, 0.08), STL, parent=g_cab)
cyl('Штурвальная колонка', (-2.95, 0, zf + 0.05), (-2.82, 0, zf + 0.62), 0.03, STL, seg=12, parent=g_cab)
tube('Штурвал', [(-2.80, -0.18, zf + 0.72), (-2.81, -0.17, zf + 0.64), (-2.82, -0.06, zf + 0.62), (-2.82, 0.06, zf + 0.62), (-2.81, 0.17, zf + 0.64), (-2.80, 0.18, zf + 0.72)], 0.016, BLK, seg=10, parent=g_cab, n=18)
for sg in (1, -1): cyl('Рукоятка штурвала', (-2.80, sg * 0.18, zf + 0.70), (-2.79, sg * 0.18, zf + 0.80), 0.024, BLK, seg=10, parent=g_cab)
box('Гашетка пушек', (-2.78, 0.18, zf + 0.79), (0.02, 0.02, 0.03), RED, parent=g_cab)
cyl('Тяга управления', (-2.95, 0, zf + 0.02), (-4.1, 0, zf + 0.02), 0.012, STL, seg=8, parent=g_cab)
# приборная доска
gp = group('Приборная доска лётчика', (0.2, 0, 0), g_cab)
PN = (1, 0, 0.18)
plate('Приборная доска', [(-2.44, 0.42, 3.02), (-2.42, 0.42, 3.30), (-2.42, 0.25, 3.38), (-2.42, -0.25, 3.38), (-2.42, -0.42, 3.30), (-2.44, -0.42, 3.02), (-2.45, -0.15, 2.92), (-2.45, 0.15, 2.92)],
      0.03, BLK, normal=PN, parent=gp)
P = []
for j, (zz, ys) in enumerate(((3.30, (-0.30, -0.18, -0.06, 0.06, 0.18, 0.30)), (3.17, (-0.33, -0.20, -0.07, 0.07, 0.20, 0.33)), (3.04, (-0.24, -0.12, 0.0, 0.12, 0.24)))):
    for yy in ys: P.append(((-2.42 + (zz - 3.2) * 0.18 - 0.015, yy, zz), 0.045 if j < 2 else 0.038))
dials('Приборы лётчика', P, (1, 0, 0.18), gp)
box('Козырёк приборной доски', (-2.39, 0, 3.40), (0.14, 0.86, 0.02), BLK, parent=gp)
box('Коллиматорный прицел ПКИ', (-2.38, 0, 3.47), (0.18, 0.10, 0.12), BLK, parent=gp)
plate('Отражатель прицела', [(-2.32, 0.05, 3.53), (-2.32, -0.05, 3.53), (-2.28, -0.05, 3.62), (-2.28, 0.05, 3.62)], 0.004, ARMG, normal=(0.9, 0, -0.45), parent=gp)
plate('Лобовая бронеплита', [(-2.30, 0.48, 2.70), (-2.30, -0.48, 2.70), (-2.30, -0.50, 3.00), (-2.30, 0.50, 3.00)], 0.03, STL, normal=(1, 0, 0), parent=g_cab)
# катапультное кресло
seat = group('Катапультное кресло лётчика', (0, 0, 0.9), g_cab)
sc = 3.40
for sg in (1, -1):
    tube('Направляющая катапульты', [(-3.78, sg * 0.16, zf + 0.02), (-3.80, sg * 0.16, 3.88)], 0.022, STL, seg=10, parent=seat)
    box('Ползун кресла', (-3.74, sg * 0.16, zf + 0.75), (0.06, 0.06, 0.18), STL, parent=seat)
    box('Подлокотник', (-sc + 0.02, sg * 0.25, zf + 0.58), (0.34, 0.05, 0.04), SEAT, parent=seat)
    box('Рукоятка катапультирования', (-sc + 0.15, sg * 0.25, zf + 0.62), (0.05, 0.04, 0.06), YEL, parent=seat)
    box('Боковина чашки', (-sc, sg * 0.245, zf + 0.40), (0.48, 0.02, 0.22), SEAT, parent=seat)
    cyl('Подножка', (-sc + 0.30, sg * 0.14, zf + 0.20), (-sc + 0.36, sg * 0.14, zf + 0.06), 0.015, STL, seg=8, parent=seat)
cyl('Стреляющий механизм', (-3.80, 0, zf + 0.10), (-3.82, 0, 3.55), 0.05, STL, seg=14, parent=seat)
box('Рама кресла', (-sc, 0, zf + 0.18), (0.40, 0.40, 0.20), STL, parent=seat)
box('Чашка сиденья', (-sc, 0, zf + 0.30), (0.48, 0.50, 0.03), SEAT, parent=seat)
box('Чехол парашюта (сиденье)', (-sc, 0, zf + 0.37), (0.44, 0.44, 0.12), CUSH, parent=seat)
plate('Спинка', [(-sc - 0.24, 0.24, zf + 0.33), (-sc - 0.32, 0.24, zf + 1.02), (-sc - 0.32, -0.24, zf + 1.02), (-sc - 0.24, -0.24, zf + 0.33)], 0.05, SEAT, normal=(1, 0, 0.12), parent=seat)
plate('Подушка спинки', [(-sc - 0.20, 0.20, zf + 0.40), (-sc - 0.27, 0.20, zf + 0.96), (-sc - 0.27, -0.20, zf + 0.96), (-sc - 0.20, -0.20, zf + 0.40)], 0.04, CUSH, normal=(1, 0, 0.12), parent=seat)
box('Заголовник', (-3.70, 0, zf + 1.13), (0.07, 0.26, 0.18), SEAT, parent=seat)
box('Подушка заголовника', (-3.66, 0, zf + 1.13), (0.03, 0.18, 0.12), CUSH, parent=seat)
for sg in (1, -1):
    plate('Плечевой ремень', [(-sc - 0.29, sg * 0.12, zf + 0.98), (-sc - 0.12, sg * 0.10, zf + 0.72), (-sc - 0.10, sg * 0.07, zf + 0.72), (-sc - 0.27, sg * 0.09, zf + 0.98)], 0.006, CUSH, normal=(0.6, 0, 0.8), parent=seat)
plate('Бронеспинка', [(-3.88, 0.32, zf + 0.30), (-3.92, 0.32, 3.70), (-3.92, -0.32, 3.70), (-3.88, -0.32, zf + 0.30)], 0.014, STL, normal=(1, 0, 0.02), parent=g_cab)
plate('Бронезаголовник', [(-3.92, 0.20, 3.70), (-3.92, 0.20, 3.86), (-3.92, -0.20, 3.86), (-3.92, -0.20, 3.70)], 0.05, STL, normal=(1, 0, 0), parent=g_cab)
box('Радиостанция РСИУ', (-4.05, 0.40, 2.95), (0.16, 0.24, 0.28), EQ, parent=g_cab)
for k in range(2):
    cyl('Кислородный баллон', (-4.02, -0.32 - k * 0.12, 2.70), (-4.02, -0.32 - k * 0.12, 3.05), 0.055, (FR if k else STL), seg=14, parent=g_cab)
HS.append(('Кабина лётчика', (-3.2, 0, 3.75), 'Лётчик сидит выше штурмана на катапультном кресле: перед ним приборная доска и штурвал, сзади бронеспинка. Под носом две неподвижные пушки НР-23, из них стреляет лётчик.'))

# ---------------------------------------------------------------- фонарь лётчика
g_can = group('05 • Фонарь лётчика', (0.2, 0, 1.7))
zb = 3.36
CANT = [(2.24, 0.88, 3.43), (2.42, 0.86, 3.72), (2.75, 0.87, 3.92), (3.3, 0.87, 3.96), (3.75, 0.85, 3.87), (4.02, 0.86, 3.62), (4.16, 0.88, 3.44)]
Bc = Body([(s, w, 2 * (t - zb) + 0.02, zb) for s, w, t in CANT], p=2.5)
CW = 2.78                                 # стык козырька и откидной части
Bc.patch('Козырёк', 2.24, CW - 0.01, 0, PI, GL, ns=14, nt=40, parent=g_can)
plate('Лобовое бронестекло', [Bc.pt(2.40, PI / 2 + 0.55, 0.03), Bc.pt(2.40, PI / 2 - 0.55, 0.03), Bc.pt(2.66, PI / 2 - 0.42, 0.03), Bc.pt(2.66, PI / 2 + 0.42, 0.03)], 0.06, ARMG,
      normal=(0.8, 0, 0.6), parent=g_can)
for t in (PI / 2 + 0.62, PI / 2 - 0.62):
    tube('Стойка козырька', [Bc.pt(s, t, -0.004) for s in np.linspace(2.25, CW, 8)], 0.016, STL, seg=8, parent=g_can)
op = group('Откидная часть фонаря', (0, -0.5, 0.35), g_can)
Bc.patch('Остекление откидной части', CW + 0.01, 4.15, 0, PI, GL, ns=28, nt=40, parent=op)
for s, par in ((2.25, g_can), (CW - 0.01, g_can), (CW + 0.015, op), (3.45, op), (4.14, op)):
    Bc.ring('Переплёт фонаря', s, 0.035, 0.035, STL, th0=0.03, th1=PI - 0.03, seg=40, parent=par)
for t in (0.04, PI - 0.04):
    Bc.stringer('Нижний пояс откидной части', t, CW + 0.02, 4.14, STL, h=0.035, b=0.035, parent=op)
    Bc.stringer('Нижний пояс козырька', t, 2.25, CW - 0.02, STL, h=0.035, b=0.035, parent=g_can)
Bc.stringer('Продольный переплёт', PI / 2, 3.45, 4.14, STL, h=0.03, b=0.03, parent=op)
for s in (3.0, 3.9): cyl('Петля фонаря', (-s, -0.43, zb + 0.01), (-s - 0.08, -0.43, zb + 0.01), 0.015, STL, seg=8, parent=g_can)
box('Замок фонаря', (-3.4, 0.43, zb + 0.04), (0.08, 0.03, 0.04), RED, parent=op)
box('Мачта антенны', (-4.35, 0, 3.6), (0.20, 0.03, 0.30), STL, parent=g_can)
HS.append(('Фонарь лётчика', Bc.pt(3.3, PI / 2), 'Фонарь лётчика: неподвижный козырёк с плоским лобовым бронестеклом и откидная вбок часть. Перед посадкой в кабину её откидывают на петлях.'))

# ---------------------------------------------------------------- топливные баки и бомбоотсек
g_sys = group('09 • Топливные баки и бомбоотсек', (0, 0, -0.9))
gtk = group('Фюзеляжные топливные баки', (0, 0, 1.4), g_sys)
def tank(name, s0, s1, zb_, zt_, inset=0.10):
    sm = (s0 + s1) / 2; w = B.sec(sm)[0] - 2 * inset
    Bt = Body([(s0, w * 0.95, zt_ - zb_, (zt_ + zb_) / 2), (sm, w, zt_ - zb_ + 0.04, (zt_ + zb_) / 2), (s1, w * 0.95, zt_ - zb_, (zt_ + zb_) / 2)], p=2.3, n=60)
    Bt.patch(name, s0, s1, 0, 2 * PI, TANK, ns=14, nt=48, parent=gtk)
    for s in (s0 + 0.01, s1 - 0.01):
        V = [Bt.pt(s, t) for t in np.linspace(0, 2 * PI, 48, endpoint=False)]
        mesh('Днище бака', V + [(-s, 0, (zt_ + zb_) / 2)], [(48, j, (j + 1) % 48) for j in range(48)], TANK, parent=gtk, smooth=False)
    for s in np.linspace(s0 + 0.15, s1 - 0.15, max(2, int((s1 - s0) / 0.6))):
        Bt.ring('Ложемент бака', float(s), -0.012, 0.035, FR, seg=48, parent=gtk)
    cyl('Заливная горловина', (-sm, 0.2, zt_ - 0.03), (-sm, 0.2, zt_ + 0.08), 0.05, STL, seg=14, parent=gtk)
    return Bt
tank('Передний фюзеляжный бак', 4.30, 5.80, 1.82, 3.28, inset=0.12)
tank('Бак над центропланом', 6.05, 10.15, 2.66, 3.30, inset=0.22)
tank('Задний фюзеляжный бак', 10.45, 12.90, 1.86, 3.28, inset=0.12)
tube('Топливная магистраль', [(-5.5, 0.55, 1.95), (-7.0, 0.65, 2.15), (-8.2, 0.85, 2.18), (-8.2, 2.4, 2.20), (-8.2, YE - 0.45, ZE + 0.25)], 0.018, PIPE, parent=g_sys, n=24)
tube('Топливная магистраль', [(-5.5, -0.55, 1.95), (-7.0, -0.65, 2.15), (-8.2, -0.85, 2.18), (-8.2, -2.4, 2.20), (-8.2, -YE + 0.45, ZE + 0.25)], 0.018, PIPE, parent=g_sys, n=24)
tube('Перекачка из заднего бака', [(-10.6, 0.3, 1.95), (-10.35, 0.62, 2.05), (-9.0, 0.68, 2.62), (-8.4, 0.6, 2.65)], 0.016, PIPE, parent=g_sys, n=16)
# бомбоотсек
gb = group('Бомбоотсек', (0, 0, 0), g_sys)
ZR = 2.07                                 # потолок отсека
for sg in (1, -1):
    plate('Стенка бомбоотсека', [(-BAY[0], sg * 0.66, 1.74), (-BAY[1], sg * 0.66, 1.74), (-BAY[1], sg * 0.66, ZR), (-BAY[0], sg * 0.66, ZR)], 0.015, BAYM, normal=(0, 1, 0), parent=gb)
plate('Потолок бомбоотсека', [(-BAY[0], 0.66, ZR), (-BAY[1], 0.66, ZR), (-BAY[1], -0.66, ZR), (-BAY[0], -0.66, ZR)], 0.015, BAYM, parent=gb)
for s in (BAY[0], BAY[1]):
    plate('Торцевая стенка бомбоотсека', [(-s, 0.66, 1.70), (-s, -0.66, 1.70), (-s, -0.66, ZR), (-s, 0.66, ZR)], 0.015, BAYM, normal=(1, 0, 0), parent=gb)
for s in np.arange(6.3, 10.0, 0.45): boxes('Рёбра потолка', [((-s, 0, ZR - 0.02), (0.03, 1.30, 0.04))], FR, parent=gb)
gbm = group('Бомбы ФАБ-250', (0, 0, -0.6), gb)
def fab(c, parent):
    x, y, z = c; L = 1.18; r = 0.155        # x — s головной части
    prof = [(0.0, 0.0), (0.04, 0.08), (0.14, 0.14), (0.30, r), (0.78, r), (1.02, 0.13), (L, 0.085)]
    revolve('ФАБ-250: корпус', [(x + p, rr) for p, rr in prof], (y, z), BOMB, seg=24, parent=parent, cap1=True)
    revolve('ФАБ-250: головная часть', [(x - 0.004, 0.0), (x + 0.03, 0.082), (x + 0.12, 0.137), (x + 0.16, 0.146)], (y, z), BOMBN, seg=24, parent=parent)
    cyl('Взрыватель', (-x, y, z), (-x + 0.06, y, z), 0.025, STL, seg=10, parent=parent)
    st = x + L
    for k in range(4):
        a = PI / 4 + k * PI / 2; ca, sa = math.cos(a), math.sin(a)
        plate('Стабилизатор бомбы', [(-(st - 0.02), y + 0.06 * ca, z + 0.06 * sa), (-(st + 0.38), y + 0.06 * ca, z + 0.06 * sa), (-(st + 0.38), y + 0.17 * ca, z + 0.17 * sa), (-(st - 0.02), y + 0.10 * ca, z + 0.10 * sa)],
              0.006, BOMB, normal=(0, -sa, ca), parent=parent)
    revolve('Кольцо стабилизатора', [(st + 0.22, 0.172), (st + 0.38, 0.172)], (y, z), BOMB, seg=24, parent=parent)
    for dx in (0.42, 0.78):
        cyl('Подвесное ушко', (-(x + dx), y, z + r - 0.01), (-(x + dx), y, z + r + 0.06), 0.015, STL, seg=8, parent=parent)
for xs in (6.25, 8.35):
    for yy in (0.31, -0.31):
        fab((xs, yy, 1.89), gbm)
        box('Балочный держатель', (-(xs + 0.6), yy, ZR - 0.035), (0.95, 0.07, 0.05), STL, parent=gbm)
        for dx in (0.42, 0.78):
            box('Замок держателя', (-(xs + dx), yy, ZR - 0.06), (0.06, 0.05, 0.03), STL, parent=gbm)
HS.append(('Бомбоотсек', (-8.0, 0, 1.55), 'Бомбоотсек под центропланом закрывается двумя створками. Показаны четыре ФАБ-250 — обычная нагрузка 1000 кг, наибольшая — 3000 кг.'))

# ---------------------------------------------------------------- двигатели ВК-1 и мотогондолы
g_eng = group('08 • Двигатели ВК-1 и мотогондолы', (0, 0, -1.2))
NAC = [(4.45, 1.20, 1.15, 2.17), (4.80, 1.42, 1.44, 2.15), (5.30, 1.52, 1.62, 2.12), (6.5, 1.55, 1.66, 2.12), (7.5, 1.50, 1.62, 2.10), (8.5, 1.40, 1.46, 2.08),
       (9.5, 1.18, 1.12, 2.08), (10.4, 0.92, 0.86, 2.10), (11.0, 0.78, 0.74, 2.10)]
NB = {sg: YBody(NAC, 2.6, sg * YE) for sg in (1, -1)}
GBAY = (7.45, 9.25, math.radians(250), math.radians(290))    # ниша основной опоры в днище гондолы
S_AF = 6.49 + SPF * 3.39; S_AR = 6.49 + SPR * 3.39          # лонжероны над гондолой
for sg, nm in ((1, 'левый'), (-1, 'правый')):
    ge = group(f'Двигатель ВК-1 {nm}', (0, sg * 1.6, 0), g_eng)
    ax = (sg * YE, ZE)
    wa = 0.0 if sg > 0 else PI; WA, WB = wa - 0.8, wa + 0.8
    # входной канал и передний корпус
    gi = group('Входная часть', (0.3, 0, 0), ge)
    revolve('Входной канал', [(4.47, 0.53), (4.8, 0.52), (5.05, 0.55), (5.18, 0.58)], ax, DARK, seg=40, parent=gi)
    revolve('Обтекатель стартёра', [(4.86, 0.0), (4.92, 0.10), (5.02, 0.17), (5.15, 0.22), (5.25, 0.24)], ax, ENG, seg=32, parent=gi, cap0=True)
    revolve('Передний корпус', [(5.18, 0.58), (5.28, 0.62), (5.40, 0.655)], ax, ENG, seg=48, parent=gi)
    blades('Стойки переднего корпуса', 5.24, ax, 0.24, 0.58, 8, 0.10, 0.0, ENG, parent=gi, thick=0.02)
    # компрессор
    gc = group('Центробежный компрессор', (0.0, sg * 0.3, 0.3), ge)
    shell('Корпус компрессора (с вырезом)', [(5.40, 0.655), (5.52, 0.665), (5.66, 0.67), (5.80, 0.665), (5.90, 0.64)], ax, ALU, WB, WA + 2 * PI, seg=48, parent=gc)
    for s in (5.40, 5.90): revolve('Фланец корпуса', [(s - 0.012, 0.67), (s + 0.012, 0.67)], ax, STL, seg=56, parent=gc)
    for a in (WA, WB):
        tube('Окантовка выреза', [(-5.40, ax[0] + 0.66 * math.cos(a), ZE + 0.66 * math.sin(a)), (-5.90, ax[0] + 0.645 * math.cos(a), ZE + 0.645 * math.sin(a))], 0.01, STL, seg=6, parent=gc)
    revolve('Крыльчатка: диск', [(5.38, 0.10), (5.48, 0.20), (5.60, 0.44), (5.66, 0.47), (5.72, 0.44), (5.84, 0.20), (5.94, 0.10)], ax, BLADE, seg=48, parent=gc, cap0=True, cap1=True)
    blades('Лопатки крыльчатки (передний вход)', 5.50, ax, 0.13, 0.46, 29, 0.17, 0.0, BLADE, parent=gc, thick=0.008)
    blades('Лопатки крыльчатки (задний вход)', 5.82, ax, 0.13, 0.46, 29, 0.17, 0.0, BLADE, parent=gc, thick=0.008, phase=0.05)
    blades('Лопатки диффузора', 5.66, ax, 0.49, 0.64, 18, 0.10, 0.0, ENG, parent=gc, thick=0.012)
    # камеры сгорания
    gk = group('Камеры сгорания', (-0.2, sg * 0.4, 0), ge)
    tube('Топливный коллектор', [(-5.97, ax[0] + 0.60 * math.cos(a), ZE + 0.60 * math.sin(a)) for a in np.linspace(0, 2 * PI, 48, endpoint=False)], 0.014, PIPE, seg=8, parent=gk, closed=True)
    revolve('Задний корпус компрессора', [(5.90, 0.64), (5.96, 0.58), (6.0, 0.40), (6.02, 0.22)], ax, ENG, seg=48, parent=gk)
    revolve('Вал', [(5.9, 0.09), (7.3, 0.09)], ax, STL, seg=16, parent=gk)
    revolve('Кожух вала', [(6.0, 0.16), (6.6, 0.14), (7.15, 0.18)], ax, ENG, seg=24, parent=gk)
    for k in range(9):
        a = 2 * PI * k / 9 + PI / 9
        ca, sa = math.cos(a), math.sin(a)
        P0 = np.array([-5.98, ax[0] + 0.47 * ca, ZE + 0.47 * sa]); P1 = np.array([-7.12, ax[0] + 0.30 * ca, ZE + 0.30 * sa])
        cyl('Патрубок камеры', tuple(P0 + np.array([0.03, 0, 0])), tuple(P0 + (P1 - P0) * 0.08), 0.08, ENG, seg=14, parent=gk, r2=0.105)
        cyl('Камера сгорания', tuple(P0 + (P1 - P0) * 0.08), tuple(P0 + (P1 - P0) * 0.86), 0.108, HOT, seg=16, parent=gk, r2=0.095)
        cyl('Переходник к сопловому аппарату', tuple(P0 + (P1 - P0) * 0.86), tuple(P1), 0.095, ENG, seg=14, parent=gk, r2=0.075)
        cyl('Форсунка', tuple(P0 + np.array([0.0, 0.12 * ca, 0.12 * sa])), tuple(P0 + np.array([-0.03, 0.02 * ca, 0.02 * sa])), 0.012, STL, seg=8, parent=gk)
        a2 = a + PI / 9; q0 = P0 + (P1 - P0) * 0.35; r_ = math.hypot(q0[1] - ax[0], q0[2] - ZE)
        cyl('Пламяперебрасывающий патрубок', tuple(q0), (q0[0], ax[0] + r_ * math.cos(a2 + PI / 9) * 0.98, ZE + r_ * math.sin(a2 + PI / 9) * 0.98), 0.022, ENG, seg=8, parent=gk)
    # турбина и выхлопная труба
    gt = group('Турбина и выхлопная труба', (-0.6, sg * 0.2, 0), ge)
    revolve('Корпус соплового аппарата', [(7.08, 0.36), (7.18, 0.405), (7.42, 0.41), (7.52, 0.385)], ax, STL, seg=48, parent=gt)
    blades('Сопловой аппарат турбины', 7.22, ax, 0.21, 0.39, 32, 0.05, -0.7, HOT, parent=gt)
    blades('Рабочие лопатки турбины', 7.34, ax, 0.21, 0.385, 54, 0.04, 0.8, HOT, parent=gt)
    cyl('Диск турбины', (-7.31, ax[0], ZE), (-7.38, ax[0], ZE), 0.21, STL, seg=32, parent=gt)
    revolve('Выхлопной конус', [(7.42, 0.20), (7.8, 0.17), (8.2, 0.09), (8.4, 0.0)], ax, HOT, seg=32, parent=gt, cap1=True)
    for k in range(4):
        a = PI / 4 + k * PI / 2
        plate('Стойка конуса', [(-7.55, ax[0] + 0.19 * math.cos(a), ZE + 0.19 * math.sin(a)), (-7.55, ax[0] + 0.37 * math.cos(a), ZE + 0.37 * math.sin(a)),
                                (-7.75, ax[0] + 0.37 * math.cos(a), ZE + 0.37 * math.sin(a)), (-7.75, ax[0] + 0.17 * math.cos(a), ZE + 0.17 * math.sin(a))], 0.012, HOT,
              normal=(0, -math.sin(a), math.cos(a)), parent=gt)
    shell('Выхлопная труба (с вырезом)', [(7.52, 0.385), (8.0, 0.38), (9.5, 0.355), (10.98, 0.315)], ax, HOT, WB, WA + 2 * PI, seg=40, parent=gt)
    shell('Выхлопная труба: внутренняя сторона', [(7.52, 0.375), (8.0, 0.37), (9.5, 0.345), (10.98, 0.305)], ax, DARK, WA + 2 * PI, WB, seg=40, parent=gt)
    for s, r in ((7.52, 0.395), (8.6, 0.38), (9.8, 0.355), (10.97, 0.32)):
        revolve('Фланец выхлопной трубы', [(s - 0.015, r), (s + 0.015, r)], ax, STL, seg=48, parent=gt)
    # агрегаты
    ga = group('Агрегаты двигателя', (0.2, 0, 0.45), ge)
    box('Коробка приводов', (-5.05, ax[0], ZE + 0.60), (0.36, 0.30, 0.12), ENG, parent=ga)
    cyl('Генератор ГСР', (-4.9, ax[0] + 0.22, ZE + 0.56), (-5.25, ax[0] + 0.22, ZE + 0.56), 0.075, ENG, seg=18, parent=ga)
    cyl('Топливный насос', (-4.95, ax[0] - 0.22, ZE + 0.55), (-5.2, ax[0] - 0.22, ZE + 0.55), 0.055, STL, seg=14, parent=ga)
    box('Регулятор подачи топлива', (-5.15, ax[0] - sg * 0.50, ZE + 0.30), (0.20, 0.10, 0.14), EQ, parent=ga)
    revolve('Масляный бак', [(4.85, 0.02), (4.9, 0.08), (5.25, 0.085), (5.3, 0.02)], (ax[0] + sg * 0.48, ZE + 0.40), STL, seg=16, parent=ga, cap0=True, cap1=True)
    tube('Топливопровод к коллектору', [(-5.15, ax[0] - 0.22, ZE + 0.52), (-5.5, ax[0] - 0.30, ZE + 0.66), (-5.85, ax[0] - 0.36, ZE + 0.58), (-5.97, ax[0] - 0.36, ZE + 0.46)], 0.011, PIPE, seg=8, parent=ga, n=14)
    tube('Маслопровод', [(-5.25, ax[0] + sg * 0.48, ZE + 0.32), (-5.5, ax[0] + sg * 0.50, ZE + 0.20), (-6.1, ax[0] + sg * 0.42, ZE + 0.05), (-7.2, ax[0] + sg * 0.25, ZE - 0.05)], 0.009, PIPE, seg=8, parent=ga, n=16)
    tube('Электрожгут', [(-4.9, ax[0] + 0.3, ZE + 0.5), (-5.5, ax[0] + 0.52, ZE + 0.40), (-6.6, ax[0] + 0.48, ZE + 0.30), (-7.3, ax[0] + 0.42, ZE + 0.2)], 0.012, EQ, seg=6, parent=ga, n=16)
    # подвеска двигателя к лонжеронам крыла
    gm = group('Подвеска двигателя', (0, 0, 0.6), ge)
    for s0, r0, s1 in ((5.55, 0.67, S_AF), (7.40, 0.41, S_AR)):
        for dy in (-0.32, 0.32):
            tube('Подкос подвески', [(-s0, ax[0] + dy * 0.9, ZE + r0 * 0.75), (-(s0 + s1) / 2 + 0.0, ax[0] + dy, 2.55), (-s1, ax[0] + dy * 1.1, 2.62)], 0.022, STL, seg=8, parent=gm)
        revolve('Пояс подвески', [(s0 - 0.03, r0 + 0.012), (s0 + 0.03, r0 + 0.012)], ax, STL, seg=48, parent=gm)
    # силовой набор гондолы
    gn = group('Силовой набор мотогондолы', (0, sg * 0.5, 0.2), ge)
    Bn = NB[sg]
    for s in (4.55, 5.0, 5.45, 6.0, S_AF, 7.9, S_AR, 9.25, 9.9, 10.5, 10.95):
        strong = s in (S_AF, S_AR, 5.45)
        if GBAY[0] < s < GBAY[1]:
            Bn.ring('Шпангоут гондолы', s, 0.06 if not strong else 0.10, 0.025, STL if strong else FR, th0=GBAY[3] - 2 * PI, th1=GBAY[2], seg=40, parent=gn)
        else:
            Bn.ring('Шпангоут гондолы', s, 0.06 if not strong else 0.10, 0.025, STL if strong else FR, seg=48, parent=gn)
    for s in (S_AF, S_AR):
        Bn.ring('Силовая арка (по лонжерону крыла)', s, 0.22, 0.06, STL, th0=0.25, th1=PI - 0.25, seg=24, parent=gn)
    for k in range(12):
        th = 2 * PI * k / 12 + PI / 12
        if GBAY[2] - 0.1 < th < GBAY[3] + 0.1:
            Bn.stringer('Стрингер гондолы', th, 4.5, GBAY[0], FR, parent=gn); Bn.stringer('Стрингер гондолы', th, GBAY[1], 10.95, FR, parent=gn)
        else:
            Bn.stringer('Стрингер гондолы', th, 4.5, 10.95, FR, parent=gn)
HS.append(('Двигатели ВК-1', (-5.7, YE + 0.75, ZE + 0.2), 'Два ВК-1 В. Я. Климова тягой по 2700 кгс: центробежный компрессор с двусторонней крыльчаткой, девять трубчатых камер сгорания, одноступенчатая турбина и длинная выхлопная труба. В корпусе компрессора показан вырез.'))

# ---------------------------------------------------------------- крыло
FLAPI = (0.95, YE - NW - 0.02); FLAPO = (YE + NW + 0.02, 6.95); AIL = (7.05, 10.42); XH = 0.72
RIBS = [round(u, 2) for u in np.arange(1.25, YE - NW, 0.42)] + [round(u, 2) for u in np.arange(YE + NW + 0.4, 10.45, 0.42)] + [YE - NW, YE + NW, 10.45]
WS = {}
for side, nm in ((1, 'левое'), (-1, 'правое')):
    W = Surf(WING, side=side); WS[side] = W
    g = group(f'0{6 if side > 0 else 7} • Крыло {nm}', (0, side * 1.6, 0.2))
    gs = group('Лонжероны, нервюры и стрингеры', (0, 0, 0), g)
    for a, b in ((0.9, YE - NW), (YE + NW, 10.45)):
        W.spar('Передний лонжерон', SPF, a, b, STL, flange=0.08, parent=gs)
        W.spar('Задний лонжерон', SPR, a, b, STL, flange=0.07, parent=gs)
        W.spar('Носовая стенка', 0.05, a, b, FR, flange=0.03, web=0.005, parent=gs)
        for xc in (0.10, 0.32, 0.42, 0.52):
            for face in (1, -1): wing_stringer(W, xc, face, a, b, gs)
        tube('Носовой пояс', [W.pt(u, 0.004, 1, 0.0) for u in np.linspace(a, b, 12)], 0.011, FR, seg=8, parent=gs)
    # над мотогондолой остаются только верхние пояса лонжеронов
    for xc in (SPF, SPR):
        c = W.st(YE)[1]; fx = 0.04 / c
        V = []; us = np.linspace(YE - NW, YE + NW, 6)
        for u in us: V += [W.pt(u, xc - fx, 1, 0.004), W.pt(u, xc + fx, 1, 0.004), W.pt(u, xc + fx, 1, 0.06), W.pt(u, xc - fx, 1, 0.06)]
        F = [(i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k) for i in range(5) for k in range(4)] + [(0, 1, 2, 3), (23, 22, 21, 20)]
        mesh('Верхний пояс лонжерона над гондолой', V, F, STL, parent=gs, smooth=False)
    for u in RIBS:
        strong = u in (YE - NW, YE + NW, 0.9)
        W.rib('Нервюра' + (' усиленная' if strong else ''), u, 0.02, XH - 0.01, STL if strong else FR, parent=gs, thick=0.03 if strong else 0.014)
    W.rib('Корневая нервюра', 0.92, 0.02, 0.99, STL, parent=gs, thick=0.03)
    for u in (0.92, 2.0):
        p = np.array(W.pt(u, SPF, -1, 0.02)); cyl('Узел стыковки с центропланом', tuple(p), tuple(p + np.array([0, -side * 0.08, 0])), 0.035, STL, seg=10, parent=gs)
    gm = group('Закрылки и элерон', (-0.4, side * 0.3, 0), g)
    W.solid('Закрылок', FLAPI[0], FLAPI[1], XH, 0.995, SKIN[2], parent=gm, nx=14)
    W.solid('Закрылок', FLAPO[0], FLAPO[1], XH, 0.995, SKIN[2], parent=gm, nx=14)
    split_surface(W, 'Элерон', AIL[0], AIL[1], XH, (7.9, 8.9), SKIN[2], gm)
    for u in list(np.linspace(FLAPI[0] + 0.2, FLAPI[1] - 0.2, 3)) + list(np.linspace(FLAPO[0] + 0.2, FLAPO[1] - 0.2, 4)) + list(np.linspace(AIL[0] + 0.25, AIL[1] - 0.25, 4)):
        p = np.array(W.pt(float(u), XH - 0.01, -1)); cyl('Кронштейн навески', tuple(p), tuple(p + np.array([-0.10, 0, -0.06])), 0.016, STL, seg=8, parent=gm)
    gl = group('Огни и приёмники', (0, side * 0.4, 0), g)
    revolve('Аэронавигационный огонь', [(6.98, 0.0), (7.0, 0.035), (7.12, 0.035), (7.15, 0.0)], (side * 10.73, wz(10.72)), NAVR if side > 0 else NAVG, seg=12, parent=gl)
    if side < 0:
        cyl('Приёмник воздушного давления', (-6.9, side * 9.3, wz(9.3) - 0.03), (-5.9, side * 9.3, wz(9.3) - 0.03), 0.018, STL, seg=10, parent=gl)
        cyl('Штанга ПВД', (-7.1, side * 9.3, wz(9.3) - 0.03), (-6.9, side * 9.3, wz(9.3) - 0.03), 0.03, STL, seg=10, parent=gl, r2=0.018)
HS.append(('Крыло', WS[1].pt(7.6, 0.42, 1), 'Прямое двухлонжеронное крыло с нервюрами и стрингерами. Мотогондолы подвешены к лонжеронам. На задней кромке закрылки по обе стороны гондолы и элероны с триммерами.'))

# ---------------------------------------------------------------- оперение
g_emp = group('10 • Оперение', (-1.4, 0, 0.8))
FIN = [(3.38, 11.45, 3.45, 0, 0.09), (3.62, 12.15, 2.80, 0, 0.09), (3.90, 12.60, 2.42, 0, 0.09), (4.25, 13.07, 2.15, 0, 0.09), (5.0, 13.80, 1.85, 0, 0.09),
       (6.0, 14.72, 1.48, 0, 0.085), (6.25, 14.98, 1.33, 0, 0.08), (6.36, 15.22, 1.08, 0, 0.07)]
F = Surf(FIN, vertical=True)
XR = 0.70
gk = group('Киль', (0, 0, 0.35), g_emp)
F.spar('Передний лонжерон киля', 0.25, 3.45, 6.25, STL, parent=gk)
F.spar('Задний лонжерон киля', XR - 0.02, 3.42, 6.25, STL, parent=gk)
tube('Носовой пояс киля', [F.pt(u, 0.004, 1, 0.0) for u in np.linspace(3.40, 6.32, 16)], 0.01, FR, seg=8, parent=gk, n=24)
for u in np.arange(3.62, 6.3, 0.22): F.rib('Нервюра киля', float(u), 0.02, XR - 0.02, FR, parent=gk)
for xc in (0.12, 0.45):
    for face in (1, -1):
        V = []; us = np.linspace(3.55, 6.2, 8)
        for u in us: V += [F.pt(u, xc - 0.005, face, 0.004), F.pt(u, xc + 0.005, face, 0.004), F.pt(u, xc + 0.005, face, 0.022), F.pt(u, xc - 0.005, face, 0.022)]
        mesh('Стрингер киля', V, [(i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k) for i in range(7) for k in range(4)], FR, parent=gk, smooth=False)
gr = group('Руль направления', (-0.35, 0, 0), g_emp)
split_surface(F, 'Руль направления', 3.78, 6.25, XR, (3.95, 4.75), SKIN[2], gr)
for u in (4.1, 4.9, 5.7):
    p = np.array(F.pt(u, XR - 0.01, 1)); cyl('Узел навески руля', (p[0], 0.03, p[2]), (p[0] - 0.08, 0.03, p[2]), 0.014, STL, seg=8, parent=gr)
def sz(y): return 3.30 + y * 0.135
STAB = [(0.30, 14.20, 2.05, sz(0.30), 0.10), (0.8, 14.41, 1.62, sz(0.8), 0.10), (3.2, 15.28, 1.04, sz(3.2), 0.09), (3.55, 15.50, 0.76, sz(3.55), 0.08)]
XE = 0.64
gst = group('Стабилизатор и рули высоты', (0, 0, 0.6), g_emp)
TS = {}
for side in (1, -1):
    S = Surf(STAB, side=side); TS[side] = S
    S.spar('Передний лонжерон стабилизатора', 0.22, 0.30, 3.45, STL, parent=gst)
    S.spar('Задний лонжерон стабилизатора', XE - 0.02, 0.30, 3.40, STL, parent=gst)
    tube('Носовой пояс стабилизатора', [S.pt(u, 0.004, 1, 0.0) for u in np.linspace(0.3, 3.52, 10)], 0.009, FR, seg=8, parent=gst)
    for u in np.arange(0.5, 3.45, 0.32): S.rib('Нервюра стабилизатора', float(u), 0.02, XE - 0.02, FR, parent=gst)
    split_surface(S, 'Руль высоты', 0.45, 3.42, XE, (0.75, 1.65), SKIN[2], gst)
    for u in (0.8, 1.9, 3.0):
        p = np.array(S.pt(u, XE - 0.01, 1)); cyl('Узел навески руля высоты', (p[0], p[1], sz(u)), (p[0] - 0.07, p[1], sz(u)), 0.013, STL, seg=8, parent=gst)
revolve('Хвостовой огонь', [(16.0, 0.0), (16.02, 0.03), (16.1, 0.03), (16.13, 0.0)], (0, 6.30), WHT, seg=12, parent=g_emp)
HS.append(('Оперение', F.pt(4.9, 0.45, 1), 'Киль и стабилизатор стреловидные, в отличие от прямого крыла: так оперение дольше сохраняет эффективность на больших скоростях. На рулях стоят триммеры.'))

# ---------------------------------------------------------------- носовые пушки НР-23
g_gun = group('11 • Носовые пушки НР-23', (0.6, 0, -0.9))
ZG = 1.66
for sg in (1, -1):
    gg = group('Пушка НР-23 ' + ('левая' if sg > 0 else 'правая'), (0, sg * 0.3, 0), g_gun)
    yg = sg * 0.30
    box('Ствольная коробка НР-23', (-2.95, yg, ZG), (0.95, 0.11, 0.13), GUN, parent=gg)
    cyl('Ствол НР-23', (-2.48, yg, ZG + 0.02), (-1.30, yg, ZG + 0.02), 0.022, GUN, seg=12, parent=gg)
    revolve('Пламегаситель', [(1.24, 0.03), (1.28, 0.034), (1.38, 0.034)], (yg, ZG + 0.02), GUN, seg=12, parent=gg, cap0=True)
    cyl('Возвратная пружина', (-2.48, yg, ZG + 0.06), (-2.75, yg, ZG + 0.06), 0.026, STL, seg=10, parent=gg)
    boxes('Лафет', [((-2.62, yg, ZG - 0.09), (0.06, 0.18, 0.04)), ((-3.30, yg, ZG - 0.09), (0.06, 0.18, 0.04))], STL, parent=gg)
    box('Патронный ящик (100 снарядов)', (-3.45, sg * 0.40, 1.98), (0.55, 0.22, 0.24), AMMO, parent=gg)
    tube('Рукав подачи ленты', bez((-3.25, sg * 0.40, 1.86), (-3.05, sg * 0.42, 1.80), (-2.95, yg, ZG + 0.08), 10), 0.035, AMMO, seg=10, parent=gg)
    for k in range(5):
        cyl('Снаряд 23 мм', (-3.30 - k * 0.05, sg * 0.40 - 0.08, 2.12), (-3.30 - k * 0.05, sg * 0.40 + 0.08, 2.12), 0.012, BRASS, seg=8, parent=gg)
    tube('Отвод гильз и звеньев', [(-3.1, yg, ZG - 0.06), (-3.15, yg, 1.55), (-3.18, yg, 1.50)], 0.025, AMMO, seg=8, parent=gg)

# ---------------------------------------------------------------- кормовая кабина и установка Ил-К6
g_tg = group('15 • Кабина стрелка-радиста и установка Ил-К6', (-1.6, 0, 0.5))
zt = 2.18
gtc = group('Кабина стрелка-радиста', (0, 0, 0.3), g_tg)
plate('Пол кабины стрелка', [(-14.35, 0.45, zt), (-16.35, 0.30, zt), (-16.35, -0.30, zt), (-14.35, -0.45, zt)], 0.02, CAB, parent=gtc)
sgun = 15.15
box('Рама сиденья', (-sgun, 0, zt + 0.18), (0.34, 0.36, 0.22), STL, parent=gtc)
box('Сиденье стрелка', (-sgun, 0, zt + 0.32), (0.40, 0.40, 0.06), CUSH, parent=gtc)
plate('Спинка сиденья стрелка', [(-sgun + 0.20, 0.19, zt + 0.35), (-sgun + 0.26, 0.19, zt + 0.85), (-sgun + 0.26, -0.19, zt + 0.85), (-sgun + 0.20, -0.19, zt + 0.35)], 0.04, CUSH, normal=(-1, 0, 0.12), parent=gtc)
plate('Бронеспинка стрелка', [(-sgun + 0.30, 0.26, zt + 0.30), (-sgun + 0.33, 0.26, zt + 0.98), (-sgun + 0.33, -0.26, zt + 0.98), (-sgun + 0.30, -0.26, zt + 0.30)], 0.014, STL, normal=(1, 0, 0), parent=gtc)
box('Радиостанция РСБ', (-14.55, 0.32, zt + 0.32), (0.26, 0.20, 0.36), EQ, parent=gtc)
box('Приёмник', (-14.55, -0.30, zt + 0.25), (0.26, 0.18, 0.26), EQ, parent=gtc)
dials('Приборы стрелка', [((-14.43, 0.32 + 0.06 * k, zt + 0.42), 0.022) for k in (-1, 1)], (1, 0, 0), gtc)
box('Аварийный люк стрелка (рама)', (-14.85, 0, B.sec(14.85)[2] - B.sec(14.85)[1] / 2 + 0.06), (0.65, 0.55, 0.03), STL, parent=gtc)
for k in range(2):
    cyl('Кислородный баллон', (-14.45, -0.05 + 0.11 * k, zt + 0.02), (-14.45, -0.05 + 0.11 * k, zt + 0.35), 0.05, STL, seg=12, parent=gtc)
# остекление кабины стрелка (окна и кормовой фонарь)
gtw = group('Кормовой фонарь и окна', (-0.3, 0, 0.6), g_tg)
for a0, a1 in ((WIN[2], WIN[3]), (PI - WIN[3], PI - WIN[2])):
    B.patch('Боковое окно стрелка', WIN[0], WIN[1], a0, a1, GL, ns=10, nt=10, parent=gtw, inset=-0.002)
    for s in (WIN[0], (WIN[0] + WIN[1]) / 2, WIN[1]):
        B.ring('Рама окна', s, 0.04, 0.04, STL, th0=a0 - 0.02, th1=a1 + 0.02, seg=8, parent=gtw)
    for t in (a0, a1): B.stringer('Рама окна', t, WIN[0], WIN[1], STL, h=0.04, b=0.04, parent=gtw, ns=6)
B.patch('Кормовое остекление', RGL[0], RGL[1], RGL[2], RGL[3], GL, ns=8, nt=30, parent=gtw, inset=-0.002)
for s in (RGL[0], (RGL[0] + RGL[1]) / 2, RGL[1] - 0.01): B.ring('Переплёт кормового остекления', s, 0.035, 0.035, STL, th0=RGL[2] - 0.02, th1=RGL[3] + 0.02, seg=24, parent=gtw)
for t in (RGL[2], 0.7, PI / 2, PI - 0.7, RGL[3]): B.stringer('Переплёт кормового остекления', t, RGL[0], RGL[1], STL, h=0.035, b=0.035, parent=gtw, ns=6)
# установка Ил-К6
gk6 = group('Установка Ил-К6', (-0.7, 0, 0), g_tg)
ZT6 = 2.48; ST6 = 16.72
revolve('Опорное кольцо установки', [(16.56, 0.34), (16.62, 0.36), (16.66, 0.34)], (0, ZT6), STL, seg=48, parent=gk6)
revolve('Зубчатый венец поворота', [(16.60, 0.30), (16.64, 0.30)], (0, ZT6), STL, seg=60, parent=gk6)
blades('Зубья венца', 16.62, (0, ZT6), 0.285, 0.30, 60, 0.035, 0.0, STL, parent=gk6, thick=0.012)
revolve('Подвижная часть установки', [(16.64, 0.33), (16.78, 0.33), (16.92, 0.30), (17.02, 0.22), (17.08, 0.12), (17.10, 0.0)], (0, ZT6), SKIN[0], seg=48, parent=gk6, cap1=False)
box('Амбразура пушек', (-17.03, 0, ZT6), (0.12, 0.40, 0.12), DARK, parent=gk6)
cyl('Ось качания пушек', (-16.85, 0.24, ZT6), (-16.85, -0.24, ZT6), 0.035, STL, seg=12, parent=gk6)
for sg in (1, -1):
    yg = sg * 0.10
    box('Ствольная коробка НР-23 (кормовая)', (-16.45, yg, ZT6), (0.90, 0.10, 0.12), GUN, parent=gk6)
    cyl('Ствол НР-23 (кормовой)', (-16.9, yg, ZT6 + 0.01), (-17.70, yg, ZT6 + 0.01), 0.022, GUN, seg=12, parent=gk6)
    revolve('Дульный тормоз', [(17.66, 0.03), (17.70, 0.034), (17.78, 0.034)], (yg, ZT6 + 0.01), GUN, seg=12, parent=gk6, cap1=True)
    cyl('Кожух ствола', (-16.9, yg, ZT6 + 0.01), (-17.12, yg, ZT6 + 0.01), 0.04, GUN, seg=14, parent=gk6)
    plate('Сектор вертикальной наводки', [(-16.55, sg * 0.22, ZT6 - 0.18), (-16.95, sg * 0.22, ZT6 - 0.10), (-16.95, sg * 0.22, ZT6 + 0.10), (-16.55, sg * 0.22, ZT6 + 0.18)], 0.015, STL, normal=(0, 1, 0), parent=gk6)
    cyl('Гидроцилиндр вертикальной наводки', (-16.3, sg * 0.27, ZT6 - 0.22), (-16.78, sg * 0.25, ZT6 - 0.08), 0.03, STL, seg=12, parent=gk6)
    cyl('Шток гидроцилиндра', (-16.78, sg * 0.25, ZT6 - 0.08), (-16.86, sg * 0.24, ZT6 - 0.04), 0.016, CHROME, seg=10, parent=gk6)
    box('Патронный ящик (225 снарядов)', (-15.6, sg * 0.30, zt + 0.25), (0.55, 0.20, 0.32), AMMO, parent=gk6)
    tube('Рукав подачи ленты', [(-15.85, sg * 0.30, zt + 0.42), (-16.05, sg * 0.24, zt + 0.40), (-16.25, sg * 0.16, ZT6 + 0.02), (-16.38, yg, ZT6 + 0.08)], 0.04, AMMO, seg=10, parent=gk6, n=14)
box('Гидропривод горизонтальной наводки', (-16.38, 0, ZT6 - 0.27), (0.30, 0.26, 0.14), EQ, parent=gk6)
cyl('Электродвигатель насосной станции', (-16.1, 0.0, ZT6 - 0.27), (-16.25, 0.0, ZT6 - 0.27), 0.07, ENG, seg=14, parent=gk6)
tube('Гидропровод', [(-16.38, 0.12, ZT6 - 0.20), (-16.5, 0.22, ZT6 - 0.20), (-16.35, 0.27, ZT6 - 0.22)], 0.009, PIPE, seg=6, parent=gk6)
tube('Гидропровод', [(-16.38, -0.12, ZT6 - 0.20), (-16.5, -0.22, ZT6 - 0.20), (-16.35, -0.27, ZT6 - 0.22)], 0.009, PIPE, seg=6, parent=gk6)
# прицел и пульт стрелка (стрелок сидит лицом назад)
cyl('Колонка прицела', (-15.65, 0, zt + 0.40), (-15.70, 0, zt + 0.72), 0.03, STL, seg=10, parent=gk6)
box('Прицел стрелка', (-15.72, 0, zt + 0.80), (0.16, 0.10, 0.14), BLK, parent=gk6)
plate('Отражатель прицела стрелка', [(-15.80, 0.04, zt + 0.86), (-15.80, -0.04, zt + 0.86), (-15.84, -0.04, zt + 0.94), (-15.84, 0.04, zt + 0.94)], 0.004, ARMG, normal=(-0.9, 0, -0.45), parent=gk6)
for sg in (1, -1):
    cyl('Рукоятка управления установкой', (-15.58, sg * 0.14, zt + 0.55), (-15.62, sg * 0.14, zt + 0.70), 0.022, BLK, seg=10, parent=gk6)
box('Пульт управления огнём', (-15.58, 0, zt + 0.55), (0.10, 0.34, 0.06), EQ, parent=gk6)
HS.append(('Кормовая установка Ил-К6', (-16.9, 0, 3.05), 'В герметичной кабине в хвосте сидит стрелок-радист лицом назад. Он управляет установкой Ил-К6 с двумя пушками НР-23 и следит за целью через боковые окна и кормовое остекление.'))

# ---------------------------------------------------------------- шасси
g_gear = group('14 • Шасси', (0, 0, -1.2))
gn = group('Передняя опора', (0.5, 0, 0), g_gear)
RN = 0.30; SN = 2.02
cyl('Узел навески передней опоры', (-1.95, 0.16, 1.70), (-1.95, -0.16, 1.70), 0.04, STL, seg=12, parent=gn)
cyl('Цилиндр амортизатора', (-1.95, 0, 1.70), (-1.86, 0, 1.02), 0.055, GEAR, seg=16, parent=gn)
cyl('Шток амортизатора', (-1.86, 0, 1.04), (-1.83, 0, 0.80), 0.038, CHROME, seg=14, parent=gn)
box('Траверса рычага', (-1.83, 0, 0.78), (0.10, 0.12, 0.08), GEAR, parent=gn)
plate('Рычаг подвески колёс', [(-1.80, 0.03, 0.82), (-1.86, 0.03, 0.75), (-SN - 0.03, 0.03, RN - 0.03), (-SN + 0.04, 0.03, RN + 0.04)], 0.05, GEAR, normal=(0, 1, 0), parent=gn)
cyl('Ось колёс', (-SN, 0.24, RN), (-SN, -0.24, RN), 0.025, STL, seg=10, parent=gn)
for yy in (0.15, -0.15): wheel('Колесо передней опоры', (-SN, yy, RN), RN, 0.14, TYRE, HUB, parent=gn)
cyl('Шлиц-шарнир', (-1.90, 0, 1.06), (-1.98, 0, 0.94), 0.012, STL, seg=6, parent=gn); cyl('Шлиц-шарнир', (-1.98, 0, 0.94), (-1.85, 0, 0.84), 0.012, STL, seg=6, parent=gn)
cyl('Складывающийся подкос', (-1.89, 0, 1.25), (-2.18, 0, 1.43), 0.026, GEAR, seg=10, parent=gn)
cyl('Складывающийся подкос', (-2.18, 0, 1.43), (-2.48, 0, 1.68), 0.026, GEAR, seg=10, parent=gn)
cyl('Цилиндр уборки', (-1.93, 0.07, 1.48), (-2.60, 0.07, 1.74), 0.022, STL, seg=10, parent=gn)
cyl('Фара', (-1.90, -0.10, 1.30), (-1.80, -0.10, 1.33), 0.06, WHT, seg=14, parent=gn)
boxes('Ниша передней опоры', [((-2.42, 0.17, 1.70), (0.95, 0.01, 0.30)), ((-2.42, -0.17, 1.70), (0.95, 0.01, 0.30)), ((-2.42, 0, 1.84), (0.95, 0.34, 0.01))], BAYM, parent=gn)
for sg in (1, -1):
    gd = group('Створка передней опоры', (0, sg * 0.2, 0), gn)
    plate('Створка передней опоры', [(-1.97, sg * 0.18, 1.52), (-2.88, sg * 0.18, 1.52), (-2.86, sg * 0.24, 1.12), (-1.99, sg * 0.24, 1.12)], 0.012, SKIN[1], normal=(0, 1, -0.15 * sg), parent=gd)
    for s in (2.1, 2.7): cyl('Петля створки', (-s, sg * 0.18, 1.52), (-s - 0.06, sg * 0.18, 1.52), 0.013, STL, seg=8, parent=gd)
RW = 0.575; SG = 8.72
for side in (1, -1):
    gm = group('Основная опора ' + ('левая' if side > 0 else 'правая'), (0, side * 0.5, 0), g_gear)
    yS = side * (YE - 0.06); yW = side * (YE + 0.17)
    cyl('Траверса навески стойки', (-8.62, yS + 0.22, 1.56), (-8.62, yS - 0.22, 1.56), 0.045, STL, seg=14, parent=gm)
    cyl('Цилиндр амортизатора', (-8.62, yS, 1.56), (-8.70, yS, 0.98), 0.075, GEAR, seg=18, parent=gm)
    cyl('Шток амортизатора', (-8.70, yS, 1.0), (-8.72, yS, 0.68), 0.05, CHROME, seg=16, parent=gm)
    box('Букса оси', (-SG, yS, RW + 0.06), (0.16, 0.14, 0.14), GEAR, parent=gm)
    cyl('Полуось', (-SG, yS, RW), (-SG, yW + side * 0.2, RW), 0.04, STL, seg=12, parent=gm)
    wheel('Колесо основной опоры 1150×355', (-SG, yW, RW), RW, 0.34, TYRE, HUB, seg=40, parent=gm)
    cyl('Тормозной барабан', (-SG, yW - side * 0.10, RW), (-SG, yW - side * 0.14, RW), 0.30, STL, seg=24, parent=gm)
    cyl('Шлиц-шарнир', (-8.64, yS - side * 0.08, 0.98), (-8.56, yS - side * 0.08, 0.84), 0.014, STL, seg=6, parent=gm); cyl('Шлиц-шарнир', (-8.56, yS - side * 0.08, 0.84), (-8.70, yS - side * 0.08, 0.70), 0.014, STL, seg=6, parent=gm)
    cyl('Складывающийся подкос', (-8.68, yS, 1.18), (-9.04, yS, 1.34), 0.032, GEAR, seg=12, parent=gm)
    cyl('Складывающийся подкос', (-9.04, yS, 1.34), (-9.36, yS, 1.62), 0.032, GEAR, seg=12, parent=gm)
    cyl('Шарнир подкоса', (-9.04, yS + 0.06, 1.34), (-9.04, yS - 0.06, 1.34), 0.035, STL, seg=12, parent=gm)
    cyl('Цилиндр уборки', (-8.64, yS + side * 0.10, 1.42), (-7.75, yS + side * 0.10, 1.66), 0.032, STL, seg=12, parent=gm)
    cyl('Шток цилиндра уборки', (-8.64, yS + side * 0.10, 1.42), (-8.30, yS + side * 0.10, 1.51), 0.018, CHROME, seg=10, parent=gm)
    tube('Тяга поворота колеса', [(-8.60, yS + side * 0.12, 1.50), (-8.66, yS + side * 0.13, 1.20), (-8.70, yS + side * 0.13, 0.90), (-SG + 0.02, yS + side * 0.10, RW + 0.16)], 0.014, STL, seg=8, parent=gm, n=10)
    box('Качалка поворота колеса', (-SG + 0.02, yS + side * 0.09, RW + 0.16), (0.10, 0.04, 0.05), GEAR, parent=gm)
    tube('Тормозной шланг', [(-8.62, yS + side * 0.07, 1.45), (-8.68, yS + side * 0.09, 1.0), (-8.72, yS + side * 0.10, 0.75), (-SG + 0.05, yW - side * 0.14, RW + 0.12)], 0.008, BLK, seg=6, parent=gm, n=12)
    Bn = NB[side]
    boxes('Ниша основной опоры', [((-8.35, side * YE + 0.21, 1.62), (1.80, 0.01, 0.28)), ((-8.35, side * YE - 0.21, 1.62), (1.80, 0.01, 0.28)), ((-8.35, side * YE, 1.76), (1.80, 0.42, 0.01))], BAYM, parent=gm)
    for sg in (1, -1):
        gd = group('Створка ниши', (0, sg * 0.25, 0), gm)
        y0 = side * YE + sg * 0.20
        dy, zb2 = (0.36, 1.06) if sg == side else (0.05, 0.98)
        plate('Створка ниши основной опоры', [(-GBAY[0], y0, 1.40), (-GBAY[1], y0, 1.40), (-GBAY[1] + 0.05, y0 + sg * dy, zb2), (-GBAY[0] - 0.05, y0 + sg * dy, zb2)], 0.012, SKIN[1],
              normal=(0, 1.0, sg * dy / 0.4), parent=gd)
        for s in (7.7, 8.4, 9.0): cyl('Петля створки', (-s, y0, 1.40), (-s - 0.07, y0, 1.40), 0.014, STL, seg=8, parent=gd)
HS.append(('Шасси', (-SG, YE + 0.55, RW + 0.4), 'Носовая опора со спаренными колёсами убирается назад в фюзеляж. Основные опоры убираются вперёд в мотогондолы, колесо при этом поворачивается и ложится плашмя под двигатель.'))

# ---------------------------------------------------------------- обшивка
g_skin = group('12 • Обшивка', (0, 0, 0)); g_cut = group('13 • Обшивка разреза', (0, 0, 0))
BANDS = [(GLZ, COCK[0]), (COCK[0], 3.20), (3.20, COCK[1]), (COCK[1], 5.0), (5.0, BAY[0]), (BAY[0], S_SPF), (S_SPF, S_SPR), (S_SPR, BAY[1]), (BAY[1], SPLIT),
         (SPLIT, 12.2), (12.2, 13.3), (13.3, GUNC[0]), (GUNC[0], WIN[0]), (WIN[0], WIN[1]), (WIN[1], RGL[0]), (RGL[0], TEND)]
def cut_rule(s0, s1, nm): return nm.endswith('левая') and s0 >= GLZ - 0.01 and s1 <= RGL[0] + 0.01
HATCH = [('Люк заправки переднего бака', 4.8, 5.3, 1.25, 1.85), ('Люк заправки заднего бака', 11.4, 11.9, 1.25, 1.85), ('Лючок проводки', 13.6, 13.95, 0.5, 0.8),
         ('Люк доступа к оборудованию', 4.3, 4.85, 0.35, 0.75), ('Аварийный люк стрелка', 14.55, 15.15, 4.4, 5.0)]
for sg in (1, -1):
    HATCH.append(('Лючок обслуживания', 12.4, 12.85, *(sorted((PI / 2 - sg * 1.15, PI / 2 - sg * 0.85)))))
FP = []; k = 0
for (s0, s1) in BANDS:
    for nm, t0, t1 in QUAD:
        pieces = [(t0, t1, None)]
        if COCK[0] <= s0 + 1e-6 and s1 <= COCK[1] + 1e-6 and nm.startswith('верх'):
            pieces = [(t0, CAB_TH[0], None)] if t0 == 0 else [(CAB_TH[1], t1, None)]
        if BAY[0] <= s0 + 1e-6 and s1 <= BAY[1] + 1e-6 and nm.startswith('низ'):
            if nm == 'низ правая': pieces = [(t0, BAY_TH[0], None), (BAY_TH[0], 1.5 * PI, 'Створка бомбоотсека правая')]
            else: pieces = [(1.5 * PI, BAY_TH[1], 'Створка бомбоотсека левая'), (BAY_TH[1], t1, None)]
        if abs(s0 - WIN[0]) < 1e-6 and nm.startswith('верх'):
            pieces = [(t0, WIN[2], None), (WIN[3], t1, None)] if t0 == 0 else [(t0, PI - WIN[3], None), (PI - WIN[2], t1, None)]
        if abs(s0 - RGL[0]) < 1e-6 and nm.startswith('верх'):
            pieces = [(t0, RGL[2], None)] if t0 == 0 else [(RGL[3], t1, None)]
        for a0, a1, door in pieces:
            k += 1
            p = np.array(B.pt((s0 + s1) / 2, (a0 + a1) / 2)); w, h, zc = B.sec((s0 + s1) / 2)
            v = p - np.array([-(s0 + s1) / 2, 0, zc]); v[0] = 0; v = v / max(np.linalg.norm(v), 1e-6) * 0.45
            if s0 >= SPLIT - 1e-6: v = v + np.array([-0.6, 0, 0])
            name = door or f'Панель фюзеляжа {k}: {nm} сторона, s {s0:.2f}–{s1:.2f} м'
            if door: v = np.array([0, 0.25 if 'левая' in door else -0.25, -0.7])
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and cut_rule(s0, s1, nm): continue
                o = B.patch(name, s0, s1, a0, a1, DOOR if door else SKIN[k % 4], parent=root, explode=v, gap=0.006,
                            nt=max(5, int((a1 - a0) * 11) + 2), ns=max(3, int((s1 - s0) / 0.12) + 2))
                FP.append((o, s0, s1, a0, a1, nm, cut))
                if door:
                    for s in np.linspace(s0 + 0.3, s1 - 0.3, 4):
                        cyl('Замок створки', B.pt(float(s), (a0 + a1) / 2, -0.003), B.pt(float(s), (a0 + a1) / 2, -0.012), 0.02, STL, seg=8, parent=o)
                for hn, h0, h1, ha, hb in HATCH:
                    x0, x1 = max(s0 + 0.01, h0), min(s1 - 0.01, h1); y0, y1 = max(a0 + 0.01, ha), min(a1 - 0.01, hb)
                    if x1 - x0 > 0.04 and y1 - y0 > 0.03:
                        B.patch(hn, x0, x1, y0, y1, DOOR, inset=-0.0035, ns=4, nt=max(4, int((y1 - y0) * 18) + 2), parent=o)
# обтекатель носовых пушек и ниши передней опоры
GF = Body([(1.55, 0.30, 0.14, 1.80), (1.85, 0.72, 0.34, 1.73), (2.30, 0.94, 0.46, 1.73), (3.20, 0.94, 0.46, 1.73), (3.62, 0.40, 0.20, 1.80)], p=2.6, n=80)
NGB = (1.97, 2.88, math.radians(250), math.radians(290))
for root, cut in ((g_skin, False), (g_cut, True)):
    for a0, a1, s0, s1 in ((0, PI, 1.55, 3.62), (PI, NGB[2], 1.55, 3.62), (NGB[3], 2 * PI, 1.55, 3.62), (NGB[2], NGB[3], 1.55, NGB[0]), (NGB[2], NGB[3], NGB[1], 3.62)):
        if cut and (a1 <= PI / 2 + 0.01 or a0 >= 1.5 * PI - 0.01) and not (a0 == 0 and a1 == PI): continue
        aa0, aa1 = (a0, a1)
        if cut and a0 == 0 and a1 == PI: aa0, aa1 = PI / 2, PI
        GF.patch('Обтекатель носовых пушек', s0, s1, aa0, aa1, SKIN[1], parent=root, explode=(0.3, 0, -0.6), gap=0.004, nt=max(4, int((aa1 - aa0) * 10)), ns=max(3, int((s1 - s0) / 0.08)))
    for sg in (1, -1):
        if cut and sg > 0: continue
        cyl('Дульный срез в обтекателе', (-1.58, sg * 0.30, ZG + 0.02), (-1.52, sg * 0.30, ZG + 0.02), 0.045, DARK, seg=12, parent=root)
# мотогондолы
for side in (1, -1):
    Bn = NB[side]
    for (s0, s1) in ((4.45, 5.45), (5.45, GBAY[0]), (GBAY[0], GBAY[1]), (GBAY[1], 11.0)):
        for nm, t0, t1 in QUAD:
            pieces = [(t0, t1)]
            if abs(s0 - GBAY[0]) < 1e-6 and nm.startswith('низ'):
                pieces = [(t0, GBAY[2])] if nm == 'низ правая' else [(GBAY[3], t1)]
            for a0, a1 in pieces:
                for root, cut in ((g_skin, False), (g_cut, True)):
                    if cut and side > 0: continue
                    ex = (0, side * 0.9 + (0.5 if nm.endswith('левая') else -0.5), 0.6 if nm.startswith('верх') else -0.6)
                    o = Bn.patch(f'Капот мотогондолы: {nm}, s {s0:.1f}–{s1:.1f} м', s0, s1, a0, a1, SKIN[(int(s0 * 3) + int(t0)) % 4], parent=root, gap=0.006, explode=ex,
                                 nt=max(5, int((a1 - a0) * 12) + 2), ns=max(3, int((s1 - s0) / 0.12) + 2))
                    if nm.startswith('верх') and s0 < 5.0 and side * (1 if nm.endswith('левая') else -1) > 0:
                        Bn.patch('Лючок обслуживания агрегатов', 4.62, 5.28, (a0 + a1) / 2 - 0.25, (a0 + a1) / 2 + 0.25, DOOR, inset=-0.0035, ns=4, nt=6, parent=o)
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and side > 0: continue
        lp = revolve('Губа воздухозаборника', [(4.42, 0.53), (4.43, 0.565), (4.47, 0.585), (4.52, 0.60)], (side * YE, 2.17), SKIN[0], seg=48, parent=root, explode=(0.6, side * 0.9, 0))
        revolve('Срез гондолы', [(10.97, 0.32), (11.0, 0.37), (11.02, 0.385)], (side * YE, ZE + 0.01), STL, seg=48, parent=root, explode=(-0.6, side * 0.9, 0))
# крыло
for side in (1, -1):
    W = WS[side]; nmS = 'левая' if side > 0 else 'правая'
    for i, (u0, u1) in enumerate([(0.9, YE - NW + 0.05), (YE + NW - 0.05, 7.05), (7.05, 10.45)]):
        for face in (1, -1):
            fn = 'верхняя' if face > 0 else 'нижняя'
            ex = W.normal((u0 + u1) / 2, 0.4, face) * 0.5 + np.array([0, side * 0.9, 0])
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and side > 0 and face > 0: continue
                p = W.patch(f'Обшивка крыла: {nmS} консоль, {fn} панель {i+1}', u0, u1, 0.0, XH, face, SKIN[(i + (face > 0)) % 4], nx=22, parent=root, explode=ex, gap=0.004)
                if i == 2: W.patch(f'Обшивка крыла: {nmS} консоль, законцовка', u1 - 0.004, 10.72, 0.0, 0.985, face, SKIN[0], nx=18, nu=4, parent=p)
                if i == 2: red_star('Звезда', np.array(W.pt(8.7, 0.34, face)), W.normal(8.7, 0.34, face), (1, 0, 0), 0.52, p)
                if face < 0 and i == 1:
                    W.patch('Лючок тяг элерона', 5.6, 6.0, 0.55, 0.68, face, DOOR, nx=4, nu=3, inset=-0.003, parent=p)
                if face > 0 and i == 0:
                    W.patch('Лючок узла стыковки', 1.05, 1.45, 0.15, 0.27, face, DOOR, nx=4, nu=3, inset=-0.003, parent=p)
for side in (1, -1):
    skin_surface(TS[side], f'Обшивка стабилизатора: {"левая" if side > 0 else "правая"} половина', [(0.30, 3.45)], XE, SKIN, g_skin, g_cut,
                 cut_faces=((1,) if side > 0 else ()), tip=3.55, nx=18)
for p, face, cut in skin_surface(F, 'Обшивка киля', [(3.38, 6.28)], XR, SKIN, g_skin, g_cut, cut_faces=(1,), tip=6.36, nx=24):
    red_star('Звезда', np.array(F.pt(4.65, 0.38, face)), np.array((0, face, 0)), (0, 0, 1), 0.36, p)
# бортовой номер «52»: красные цифры с белой окантовкой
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
GLY = {'5': [(0.92, 1.0), (0.14, 1.0), (0.08, 0.56), (0.45, 0.62), (0.78, 0.55), (0.95, 0.33), (0.86, 0.09), (0.52, 0.0), (0.18, 0.04), (0.03, 0.16)],
       '2': [(0.05, 0.78), (0.20, 0.95), (0.50, 1.0), (0.80, 0.95), (0.95, 0.76), (0.88, 0.55), (0.05, 0.02), (1.0, 0.02)]}
def number(txt, side, s0, zc_, H, sw, parent):
    Wd = 0.62 * H; x = 0.0; gl = []
    for ch in txt: gl.append([(x + px * Wd, py * H) for px, py in GLY[ch]]); x += Wd + 0.28 * H
    tw = x - 0.28 * H
    for w, mt, lift in ((sw + 0.05, WHT, 0.005), (sw, RED, 0.009)):
        V = []; Fc = []
        for Pg in gl:
            for q in stroke([(px, py - H / 2) for px, py in Pg], w, False):
                base = len(V)
                for qx, qy in q:
                    sx = s0 + qx if side > 0 else s0 + tw - qx
                    V.append(B.pt(sx, th_at(B, sx, zc_ + qy, side), -lift))
                Fc.append((base, base + 1, base + 2, base + 3) if side > 0 else (base + 3, base + 2, base + 1, base))
        mesh('Бортовой номер' if mt is RED else 'Окантовка бортового номера', V, Fc, mt, parent=parent, smooth=False)
for o, s0, s1, a0, a1, nm, cut in FP:
    if abs(s0 - COCK[0]) < 0.01 and nm.startswith('верх') and a0 < 1.0 or abs(s0 - COCK[0]) < 0.01 and nm.startswith('верх') and a1 > 2.0:
        number('52', 1 if nm.endswith('левая') else -1, 2.42, 2.78, 0.40, 0.065, o)
# антенны: два провода от мачты за фонарём к килю
for dy, zt_ in ((0.0, 6.0), (0.0, 5.55)):
    p0 = np.array([-4.35, 0.0, 3.74 if zt_ > 5.8 else 3.66]); p1 = np.array(F.pt(zt_, 0.15, 1)); p1[1] = 0
    tube('Антенна радиостанции', [tuple(p0), tuple(p1)], 0.006, BLK, seg=5, parent=g_skin)
HS.append(('Обшивка', B.pt(12.0, math.radians(25)), 'Дюралевая обшивка панелями с лючками. В режиме «Разрез» сняты левый борт, верх левой консоли и левая мотогондола, в режиме «Каркас» — вся обшивка.'))

KEEP = ('Кабина штурмана', 'Кабина лётчика', 'Двигатели ВК-1', 'Бомбоотсек', 'Кормовая установка Ил-К6', 'Крыло', 'Шасси', 'Оперение')
HS = [h for h in HS if h[0] in KEEP]
tri_report()
finish(OUT, 'il-28', HS, {'01 • Фюзеляж: носовая и средняя часть', '02 • Хвостовая часть фюзеляжа', '08 • Двигатели ВК-1 и мотогондолы'}, 'il-28')
