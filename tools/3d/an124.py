# Ан-124 «Руслан»: тяжёлый военно-транспортный самолёт ОКБ О. К. Антонова (первый полёт 26 декабря 1982 г.),
# высокоплан с четырьмя двухконтурными двигателями Д-18Т на пилонах.
# Конструктивная модель со съёмной обшивкой. Обводы сняты с чертежа трёх видов из рабочих папок «Форсажа»
# («Ан-124 три вида.svg», 14,47 px/м при PNG 2500×1400): длина 69,1 м, размах 73,3 м, высота 20,8 м, фюзеляж ≈7,9 × 8,0 м.
# Компоновка: двухпалубный фюзеляж — наверху кабина экипажа, отсек сменного экипажа и салон сопровождающих за центропланом,
# внизу грузовая кабина с полом и двумя кран-балками; носовая створка поднимается вверх, за ней носовая рампа;
# в хвосте рампа, средняя и боковые створки грузового люка. Расстановка шпангоутов и агрегатов учебная.
# Детали: кабина экипажа на шесть человек (приборные доски, штурвалы, пульты), отсек отдыха, салон на 88 мест, грузовой пол с рольгангами
# и швартовочными узлами, две кран-балки по 10 т, носовая рампа из трёх секций с цилиндрами подъёма створки, задний люк с цилиндрами,
# Д-18Т с венцами компрессоров и турбин, реверсом и агрегатами, крыло со сверхкритическим профилем и интерцепторами, 24-колёсное шасси.
# Окраска — «Аэрофлот» 1980-х: белый верх, серый низ, синяя полоса, флаг на киле, бортовой номер СССР-82007.
# Запуск: python3 an124.py -- <папка вывода>
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from jetlib import reset, mat
from structlib import *

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/an124'
os.makedirs(OUT, exist_ok=True)
reset()

WHITE = [mat('Окраска: белая', (0.86, 0.87, 0.87), 0.15, 0.38), mat('Окраска: белая, лист 2', (0.82, 0.83, 0.84), 0.15, 0.40),
         mat('Окраска: белая, лист 3', (0.88, 0.88, 0.87), 0.15, 0.36)]
GREY = [mat('Окраска: серая', (0.58, 0.60, 0.62), 0.3, 0.42), mat('Окраска: серая, лист 2', (0.54, 0.56, 0.58), 0.3, 0.45),
        mat('Окраска: серая, лист 3', (0.61, 0.62, 0.64), 0.3, 0.40)]
WINGP = [mat('Окраска крыла', (0.70, 0.72, 0.74), 0.55, 0.36), mat('Окраска крыла, лист 2', (0.66, 0.68, 0.70), 0.55, 0.38),
         mat('Окраска крыла, лист 3', (0.73, 0.74, 0.75), 0.55, 0.34)]
METAL = [mat('Обшивка', (0.74, 0.75, 0.77), 0.82, 0.32), mat('Обшивка, лист 2', (0.68, 0.69, 0.71), 0.82, 0.36), mat('Обшивка, лист 3', (0.78, 0.78, 0.77), 0.8, 0.3)]
BLUE = mat('Окраска: синяя полоса', (0.05, 0.20, 0.55), 0.1, 0.45)
RED = mat('Окраска: флаг', (0.75, 0.05, 0.04), 0.05, 0.5)
YEL = mat('Окраска: звезда флага', (0.95, 0.75, 0.10), 0.1, 0.45)
WIN = mat('Иллюминатор', (0.08, 0.10, 0.13), 0.2, 0.15)
GLASS = mat('Остекление', (0.20, 0.30, 0.36), 0.1, 0.05, alpha=0.45)
FR = mat('Силовой набор (грунт)', (0.46, 0.52, 0.40), 0.15, 0.6)
STL = mat('Сталь', (0.42, 0.43, 0.45), 0.9, 0.35)
ENG = mat('Двигатель', (0.36, 0.35, 0.33), 0.85, 0.42)
HOT = mat('Горячая часть', (0.47, 0.38, 0.30), 0.8, 0.45)
FAN = mat('Лопатки вентилятора', (0.25, 0.26, 0.28), 0.85, 0.35)
ALU = mat('Корпуса агрегатов', (0.60, 0.61, 0.62), 0.9, 0.3)
CAB = mat('Кабина', (0.30, 0.36, 0.34), 0.1, 0.65)
FLOOR = mat('Грузовой пол', (0.30, 0.29, 0.27), 0.4, 0.7)
SEAT = mat('Кресла', (0.22, 0.24, 0.30), 0.3, 0.6)
BLK = mat('Приборная доска', (0.06, 0.06, 0.07), 0.1, 0.5)
TYRE = mat('Шина', (0.05, 0.05, 0.05), 0.0, 0.85)
HUB = mat('Колёсный диск', (0.55, 0.56, 0.58), 0.7, 0.4)
GEAR = mat('Стойки шасси', (0.62, 0.63, 0.65), 0.9, 0.28)
PART = mat('Перегородки', (0.80, 0.78, 0.72), 0.0, 0.7)
TANK = mat('Топливный кессон', (0.45, 0.33, 0.20), 0.0, 0.8)
DARK = mat('Канал воздухозаборника', (0.10, 0.10, 0.11), 0.2, 0.7)
DOOR = mat('Створки люков', (0.80, 0.81, 0.82), 0.3, 0.4)
CRANE = mat('Кран-балки', (0.85, 0.62, 0.08), 0.3, 0.5)
CARGO = mat('Груз', (0.36, 0.40, 0.26), 0.0, 0.85)
DIAL = mat('Шкала прибора', (0.85, 0.85, 0.80), 0.0, 0.4)
SCREEN = mat('Индикатор', (0.10, 0.22, 0.16), 0.1, 0.3)
ROLL = mat('Рольганги', (0.70, 0.71, 0.72), 0.9, 0.3)
HYD = mat('Гидроцилиндры', (0.80, 0.82, 0.84), 1.0, 0.18)
GRN = mat('Аэронавигационный огонь: зелёный', (0.05, 0.6, 0.15), 0.1, 0.3)
WHT = mat('Окраска: белая окантовка', (0.95, 0.95, 0.94), 0.0, 0.4)
BLKP = mat('Окраска: чёрная', (0.04, 0.04, 0.05), 0.0, 0.5)
BOXF = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
HS = []

class LSurf(Surf):
    """Поверхность с облегчёнными лонжеронами и сеткой (самолёт большой, бережём треугольники)."""
    def solid(self, name, u0, u1, x0, x1, material, nu=None, **kw):
        return Surf.solid(self, name, u0, u1, x0, x1, material, nu=nu or max(2, int(abs(u1 - u0) / 0.7) + 2), **kw)
    def spar(self, name, xc, u0, u1, material, inset=0.004, web=0.008, flange=0.05, parent=None, explode=None, step=0.7):
        nu = max(2, int(abs(u1 - u0) / step) + 2); us = np.linspace(u0, u1, nu)
        c = self.st((u0 + u1) / 2)[1]; dx = web / 2 / c; fx = flange / 2 / c
        V = []; F = []
        def bx(fn):
            base = len(V)
            for u in us: V.extend(fn(u))
            for i in range(nu - 1):
                for k in range(4):
                    a = base + i * 4 + k; b = base + i * 4 + (k + 1) % 4
                    F.append((a, b, b + 4, a + 4))
            F.append((base, base + 1, base + 2, base + 3)); o = base + (nu - 1) * 4; F.append((o + 3, o + 2, o + 1, o))
        bx(lambda u: [self.pt(u, xc - dx, 1, inset + 0.012), self.pt(u, xc + dx, 1, inset + 0.012), self.pt(u, xc + dx, -1, inset + 0.012), self.pt(u, xc - dx, -1, inset + 0.012)])
        for f in (1, -1):
            bx(lambda u, f=f: [self.pt(u, xc - fx, f, inset), self.pt(u, xc + fx, f, inset), self.pt(u, xc + fx, f, inset + 0.03), self.pt(u, xc - fx, f, inset + 0.03)])
        return mesh(name, V, F, material, parent, smooth=False, explode=explode)

class SCSurf(LSurf):
    """Крыло со сверхкритическим профилем: плоская верхняя поверхность, «подрезка» нижней у задней кромки (кормовая нагрузка)."""
    def pt(self, u, xc, face, inset=0.0):
        le, c, off, t = self.st(u)
        x = min(max(xc, 0.0), 1.0); yt = half_t(x, t)
        cam = 0.75 * t * x ** 2.2 * (1 - x)
        if face > 0: hh = yt * (1 + 0.55 * x * (1 - x))
        else: hh = yt * (1 - 0.35 * x * (1 - x))
        hh = max(hh * c - inset, 0.0005)
        return (-(le + xc * c), self.side * u, off + cam * c + face * hh)

def blades(name, s, ax, r0, r1, n, chord, stagger, material, parent=None, thick=0.012, phase=0.0):
    """Венец лопаток: n пластин от r0 до r1 с хордой chord под углом stagger к оси."""
    y0, z0 = ax; c = np.array([-s, y0, z0]); V = []; F = []
    for k in range(n):
        a = 2 * PI * k / n + phase
        er = np.array([0, math.cos(a), math.sin(a)]); et = np.array([0, -math.sin(a), math.cos(a)])
        cd = np.array([-math.cos(stagger), 0, 0]) + et * math.sin(stagger); nd = np.cross(cd, er)
        b = len(V)
        for rr in (r0, r1):
            for cc in (-chord / 2, chord / 2):
                for tt in (-thick / 2, thick / 2): V.append(tuple(c + er * rr + cd * cc + nd * tt))
        F += [(b + 0, b + 2, b + 6, b + 4), (b + 5, b + 7, b + 3, b + 1)]
    return mesh(name, V, F, material, parent, smooth=False)

def discs(name, pts, nrm, material, parent, n=12, lift=0.0):
    """Набор плоских кругов (шкалы приборов, иллюминаторы) одним объектом: pts=[(центр, r)], nrm — нормаль."""
    nrm = np.array(nrm, float); nrm /= np.linalg.norm(nrm)
    a = np.array([0, 0, 1.0]) if abs(nrm[2]) < 0.9 else np.array([1.0, 0, 0]); u = np.cross(nrm, a); u /= np.linalg.norm(u); v = np.cross(nrm, u)
    V = []; F = []
    for c, r in pts:
        c = np.array(c, float) + nrm * lift; b = len(V)
        V += [tuple(c + r * (math.cos(t) * u + math.sin(t) * v)) for t in np.linspace(0, 2 * PI, n, endpoint=False)]
        F.append(tuple(range(b, b + n)))
    return mesh(name, V, F, material, parent, smooth=False)

def tube(name, pts, r, material, seg=8, parent=None, explode=None):
    """Труба по ломаной (трубопроводы, тяги)."""
    P = np.array(pts, float); m = len(P); V = []; F = []; prev = None
    for i in range(m):
        d = P[min(i + 1, m - 1)] - P[max(i - 1, 0)]; d = d / np.linalg.norm(d)
        if prev is None:
            a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0]); u = np.cross(d, a)
        else: u = prev - d * np.dot(prev, d)
        u /= np.linalg.norm(u); v = np.cross(d, u); prev = u
        for j in range(seg):
            t = 2 * PI * j / seg; V.append(tuple(P[i] + r * (math.cos(t) * u + math.sin(t) * v)))
    for i in range(m - 1):
        for j in range(seg):
            j2 = (j + 1) % seg; F.append((i * seg + j, i * seg + j2, (i + 1) * seg + j2, (i + 1) * seg + j))
    F.append(tuple(range(seg))[::-1]); F.append(tuple((m - 1) * seg + j for j in range(seg)))
    return mesh(name, V, F, material, parent, explode=explode)

def jack(name, p1, p2, r, parent, frac=0.55):
    """Гидроцилиндр: корпус и шток."""
    p1 = np.array(p1, float); p2 = np.array(p2, float); m = p1 + (p2 - p1) * frac
    o = cyl(name, tuple(p1), tuple(m + (p2 - p1) * 0.05), r, GEAR, seg=10, parent=parent)
    cyl(name + ' · шток', tuple(m), tuple(p2), r * 0.55, HYD, seg=8, parent=o)
    return o

def lwheel(name, c, r, w, parent, seg=22, ring=8):
    """Колесо с шиной, диском и ступицей (облегчённая сетка)."""
    x, y, z = c; V = []; F = []
    for i in range(seg):
        a = 2 * PI * i / seg
        for j in range(ring):
            b = 2 * PI * j / ring; rr = r - w * 0.5 + w * 0.5 * math.cos(b)
            V.append((x + rr * math.cos(a), y + w * 0.5 * math.sin(b), z + rr * math.sin(a)))
    for i in range(seg):
        for j in range(ring):
            a = i * ring + j; b = i * ring + (j + 1) % ring; c2 = ((i + 1) % seg) * ring + j; d = ((i + 1) % seg) * ring + (j + 1) % ring
            F.append((a, c2, d, b))
    t = mesh(name, V, F, TYRE, parent)
    cyl(name + ' · диск', (x, y - w * 0.42, z), (x, y + w * 0.42, z), r - w * 0.48, HUB, seg=18, parent=t)
    cyl(name + ' · ступица', (x, y - w * 0.56, z), (x, y + w * 0.56, z), r * 0.26, HUB, seg=12, parent=t)
    return t

def boxes(name, items, material, parent=None, explode=None):
    """Много параллелепипедов одним объектом: items=[(центр, размер)]."""
    V = []; F = []
    for (cx, cy, cz), (sx, sy, sz) in items:
        b = len(V); sx, sy, sz = sx / 2, sy / 2, sz / 2
        V += [(cx + x, cy + y, cz + z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
        F += [tuple(b + i for i in f) for f in [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]]
    return mesh(name, V, F, material, parent, smooth=False, explode=explode)

def disc_win(name, c, nrm, r, material, parent, flip, n=12):
    nrm = nrm / np.linalg.norm(nrm); ax = np.array([1.0, 0, 0]); up = np.cross(nrm, ax)
    V = [tuple(c + nrm * 0.014 + ax * r * math.cos(a) + up * r * math.sin(a)) for a in np.linspace(0, 2 * PI, n, endpoint=False)]
    f = tuple(range(n)); return mesh(name, V, [f[::-1] if flip else f, f if flip else f[::-1]], material, parent=parent, smooth=False)

# ---------------------------------------------------------------- фюзеляж (s, ширина, верх, низ)
RAW = [(0.0, 0.30, 5.45, 5.00), (0.5, 2.10, 6.10, 4.15), (1.0, 2.95, 6.50, 3.75), (2.0, 4.25, 7.00, 3.25), (3.0, 5.25, 7.50, 2.90),
       (4.0, 6.10, 7.95, 2.65), (5.0, 6.80, 8.40, 2.45), (6.0, 7.25, 8.85, 2.30), (7.0, 7.55, 9.25, 2.20), (8.0, 7.75, 9.58, 2.12),
       (9.0, 7.85, 9.76, 2.06), (10.5, 7.90, 9.82, 2.00), (20.0, 7.92, 9.85, 1.85), (28.0, 7.92, 9.85, 1.70), (37.0, 7.92, 9.85, 1.64),
       (40.0, 7.92, 9.86, 1.72), (44.0, 7.90, 9.88, 2.05), (48.0, 7.86, 9.90, 2.65), (52.0, 7.75, 9.92, 3.45), (54.0, 7.50, 9.92, 4.00),
       (56.0, 6.95, 9.92, 4.55), (58.0, 6.00, 9.92, 5.10), (60.0, 4.85, 9.90, 5.80), (62.0, 3.85, 9.86, 6.50), (64.0, 2.90, 9.80, 7.18),
       (66.0, 2.00, 9.68, 7.82), (67.5, 1.30, 9.48, 8.30), (68.6, 0.60, 9.25, 8.75), (69.1, 0.12, 9.05, 8.95)]
B = Body([(s, w, t - b, (t + b) / 2) for s, w, t, b in RAW], p=2.4)
SEND = 69.08
ZFL = 2.45          # пол грузовой кабины
ZUD = 7.25          # пол верхней палубы
ZCK = 7.55          # пол кабины экипажа
VIS = 7.6           # стык носовой створки
SPLIT = 44.0        # начало заднего грузового люка
HATCH = (44.0, 56.0); HTH = 0.85
WBOX = (20.6, 34.4)  # центроплан проходит над фюзеляжем
B3 = 1.5 * PI

def th_at(s, z, side=1):
    """Угол точки борта на высоте z (side=+1 — левый борт, -1 — правый)."""
    ths = np.linspace(-PI / 2 + 0.01, PI / 2 - 0.01, 90)
    zs = np.array([B.pt(s, t)[2] for t in ths])
    t = float(np.interp(z, zs, ths))
    return t if side > 0 else PI - t

def half_at(s, z):
    w, h, zc = B.sec(s); a, b = w / 2, h / 2; p = B.p
    q = max(1 - abs((z - zc) / b) ** p, 0.0)
    return a * q ** (1 / p)

FR_S = [round(x, 2) for x in np.arange(1.2, 68.0, 1.2)]
STRONG_AT = (VIS, 10.8, WBOX[0], 27.5, WBOX[1], 30.5, 36.0, HATCH[0], HATCH[1], 59.0, 63.0)
STRONG = {s for s in FR_S if any(abs(s - a) < 0.61 for a in STRONG_AT)}
g_fus = group('01 • Фюзеляж: носовая и средняя часть', (2.0, 0, 1.5))
g_tail = group('02 • Хвостовая часть фюзеляжа', (-7.0, 0, 1.5))
g_vis = group('09 • Носовая створка и рампа', (6.0, 0, 2.0))
f1 = group('Шпангоуты носовой и средней части', (0, 0, 1.0), g_fus); f2 = group('Стрингеры фюзеляжа', (0, 0, -0.8), g_fus)
f3 = group('Шпангоуты хвостовой части', (0, 0, 0.9), g_tail); f4 = group('Стрингеры хвостовой части', (0, 0, -0.8), g_tail)
fv = group('Каркас носовой створки', (0, 0, 0), g_vis)
for i, s in enumerate(FR_S):
    strong = s in STRONG
    nm = f'Шпангоут {i+1}' + (' (усиленный)' if strong else '')
    d, t = (0.30, 0.06) if strong else (0.16, 0.035)
    if s < VIS:
        if s > 2.0: B.ring(f'Шпангоут створки {i+1}', s, 0.14, 0.035, FR, seg=48, parent=fv)
        continue
    par = f3 if s > SPLIT else f1
    if HATCH[0] + 0.1 < s < HATCH[1] - 0.1:
        B.ring(nm, s, d, t, FR, th0=B3 + HTH, th1=B3 - HTH + 2 * PI, seg=52, parent=par)
    elif WBOX[0] < s < WBOX[1]:
        # над шпангоутом проходит центроплан: верхняя дуга заменена узлами крепления
        B.ring(nm, s, d, t, FR, th0=PI / 2 + 0.62, th1=PI / 2 - 0.62 + 2 * PI, seg=40, parent=par)
    else:
        B.ring(nm, s, d, t, FR, seg=44, parent=par)
NSTR = 36
for k in range(NSTR):
    th = 2 * PI * k / NSTR
    dth = (th - B3 + PI) % (2 * PI) - PI
    dtop = (th - PI / 2 + PI) % (2 * PI) - PI
    segs = [(VIS + 0.05, WBOX[0] - 0.1), (WBOX[0] - 0.1, WBOX[1] + 0.1), (WBOX[1] + 0.1, SPLIT - 0.03)]
    for a, b in segs:
        if a > WBOX[0] - 0.2 and b < WBOX[1] + 0.2 and abs(dtop) < 0.62: continue
        B.stringer('Стрингер', th, a, b, FR, parent=f2, h=0.07, b=0.03, ns=max(3, int((b - a) / 3.0) + 2) if a > 10 else max(4, int((b - a) / 1.0)))
    if abs(dth) >= HTH and not (abs(dtop) < 0.3):
        B.stringer('Стрингер', th, SPLIT + 0.05, 66.5, FR, parent=f4, h=0.06, b=0.03, ns=14)
    if k % 2 == 0:
        B.stringer('Стрингер створки', th, 2.3, VIS - 0.05, FR, parent=fv, h=0.05, b=0.03, ns=8)
for sg in (1, -1):
    th = B3 + sg * HTH
    B.stringer('Продольная балка люка', th, SPLIT - 1.0, HATCH[1] + 0.8, STL, h=0.25, b=0.10, parent=f3, ns=20)
    B.stringer('Продольная балка выреза центроплана', PI / 2 + sg * 0.62, WBOX[0] - 0.8, WBOX[1] + 0.8, STL, h=0.25, b=0.10, parent=f1, ns=16)
gex = group('Антенны, огни, приёмники воздушного давления', (0, 0, 1.5), g_fus)
for s_, top in ((14.0, True), (27.5, True), (45.0, True), (16.0, False), (40.5, False)):
    q = B.pt(s_, PI / 2 if top else 1.5 * PI)
    sgn = 1 if top else -1
    plate('Антенна', [(q[0] + 0.25, 0, q[2]), (q[0] - 0.35, 0, q[2]), (q[0] - 0.55, 0, q[2] + sgn * 0.55), (q[0] - 0.25, 0, q[2] + sgn * 0.55)], 0.05, DOOR, normal=(0, 1, 0), parent=gex)
for s_, top in ((19.5, True), (37.5, False)):
    q = B.pt(s_, PI / 2 if top else 1.5 * PI); sgn = 1 if top else -1
    cyl('Проблесковый маяк', q, (q[0], q[1], q[2] + sgn * 0.18), 0.13, RED, seg=12, parent=gex, r2=0.08)
for sg in (1, -1):
    q = B.pt(3.4, math.radians(25) if sg > 0 else PI - math.radians(25))
    cyl('Приёмник воздушного давления', (q[0] + 0.05, q[1] - sg * 0.02, q[2]), (q[0] + 0.55, q[1] + sg * 0.12, q[2]), 0.035, STL, seg=8, parent=gex)
    q = B.pt(4.2, math.radians(10) if sg > 0 else PI - math.radians(10))
    plate('Датчик угла атаки', [(q[0], q[1] + sg * 0.01, q[2] - 0.1), (q[0] - 0.12, q[1] + sg * 0.01, q[2] - 0.1), (q[0] - 0.22, q[1] + sg * 0.2, q[2] + 0.05), (q[0] - 0.1, q[1] + sg * 0.2, q[2] + 0.05)], 0.02, STL, normal=(0, 0, 1), parent=gex)
HS.append(('Шпангоуты и стрингеры', B.pt(40.0, math.radians(35)), 'Фюзеляж-полумонокок: шпангоуты, стрингеры и работающая обшивка. Над грузовой кабиной вырез под центроплан, внизу хвостовой части — вырез грузового люка; оба окантованы продольными балками.'))

# ---------------------------------------------------------------- носовая створка и рампа
def slab(name, a, b, W, thick, material, parent, y0=0.0):
    """Наклонная пластина шириной W между точками a=(s, z) и b=(s, z) в продольной плоскости."""
    d = np.array([-(b[0] - a[0]), 0.0, b[1] - a[1]]); n = np.array([d[2], 0.0, -d[0]]); n /= np.linalg.norm(n)
    return plate(name, [(-a[0], y0 + W / 2, a[1]), (-b[0], y0 + W / 2, b[1]), (-b[0], y0 - W / 2, b[1]), (-a[0], y0 - W / 2, a[1])], thick, material, normal=tuple(n), parent=parent)
gr_ = group('Носовая рампа (сложена)', (1.5, 0, 0), g_vis)
RMP = [(8.25, ZFL + 0.06), (6.85, 4.55), (7.55, 6.35), (6.95, 7.05)]
RW_ = (4.2, 4.6, 3.6)
for i in range(3):
    a, b = RMP[i], RMP[i + 1]
    o = slab(f'Секция носовой рампы {i+1}', a, b, RW_[i], 0.14, DOOR if i < 2 else STL, gr_)
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    for yy in np.linspace(-RW_[i] / 2 + 0.15, RW_[i] / 2 - 0.15, 5):
        cyl('Продольное ребро секции', (-a[0] + (a[0] - b[0]) * 0.03, yy, a[1] + (b[1] - a[1]) * 0.03), (-b[0] - (a[0] - b[0]) * 0.03, yy, b[1] - (b[1] - a[1]) * 0.03), 0.045, FR, seg=6, parent=o)
    cyl('Шарнир секции', (-b[0], -RW_[i] / 2 + 0.2, b[1]), (-b[0], RW_[i] / 2 - 0.2, b[1]), 0.08, STL, seg=10, parent=o)
for sg in (1, -1):
    jack('Гидроцилиндр рампы', (-9.6, sg * 2.05, ZFL + 0.25), (-7.6, sg * 1.95, 3.55), 0.09, gr_)
    plate('Аппарель', [(-6.95, sg * 1.75, 7.05), (-6.70, sg * 1.75, 7.35), (-6.70, sg * 0.75, 7.35), (-6.95, sg * 0.75, 7.05)], 0.06, STL, normal=(0.77, 0, -0.64), parent=gr_)
cyl('Шарнир рампы на полу', (-8.25, -1.9, ZFL + 0.1), (-8.25, 1.9, ZFL + 0.1), 0.1, STL, seg=12, parent=gr_)
gmv = group('Механизм подъёма носовой створки', (0.8, 0, 1.0), g_vis)
for sg in (1, -1):
    cyl('Узел навески створки', (-5.2, sg * 0.9, 7.95), (-5.2, sg * 1.3, 7.95), 0.12, STL, seg=12, parent=gmv)
    box('Кронштейн навески', (-5.5, sg * 1.1, 7.8), (0.6, 0.22, 0.3), STL, parent=gmv)
    jack('Гидроцилиндр подъёма створки', (-9.4, sg * 2.4, 6.75), (-5.6, sg * 2.3, 6.45), 0.12, gmv, frac=0.6)
    box('Опорный кронштейн цилиндра', (-9.55, sg * 2.4, 6.75), (0.35, 0.3, 0.4), STL, parent=gmv)
    for zz in (3.3, 4.6, 5.8):
        box('Замок носовой створки', (-VIS - 0.05, sg * (half_at(VIS, zz) - 0.25), zz), (0.25, 0.18, 0.22), STL, parent=gmv)
    box('Замок носовой створки', (-VIS - 0.05, sg * 1.2, 2.35), (0.25, 0.22, 0.18), STL, parent=gmv)
B.ring('Окантовка проёма носовой створки', VIS + 0.15, 0.35, 0.12, STL, th0=-PI / 2 - 1.25, th1=PI / 2 - 0.92, seg=40, parent=g_vis)
B.ring('Окантовка проёма носовой створки', VIS + 0.15, 0.35, 0.12, STL, th0=PI / 2 + 0.92, th1=1.5 * PI + 1.25, seg=40, parent=g_vis)
box('Порог проёма', (-VIS - 0.25, 0, ZFL - 0.05), (0.4, 3.8, 0.2), STL, parent=g_vis)
HS.append(('Носовая створка и рампа', (-3.0, 0, 5.2), 'Носовая часть под кабиной экипажа поднимается вверх двумя гидроцилиндрами. Носовая рампа сложена из трёх секций и в полёте стоит за створкой как передняя стенка грузовой кабины. Грузить технику можно и через нос, и через задний люк.'))

# ---------------------------------------------------------------- кабина экипажа и верхняя палуба
g_cab = group('03 • Кабина экипажа и верхняя палуба', (1.5, 0, 3.5))
gck = group('Кабина экипажа', (0, 0, 0), g_cab)
w_ck = half_at(8.0, ZCK) - 0.1
plate('Пол кабины экипажа', [(-5.6, half_at(5.6, ZCK) - 0.1, ZCK), (-11.0, w_ck + 0.3, ZCK), (-11.0, -w_ck - 0.3, ZCK), (-5.6, -half_at(5.6, ZCK) + 0.1, ZCK)], 0.04, CAB, parent=gck)
def seat(x, y, z, back=0.2, ang=0.0, w=0.52):
    """Кресло: подушка, спинка, подголовник, подлокотники, основание; x — середина подушки (s), спинка сзади."""
    it = [((-x, y, z + 0.42), (0.52, w, 0.12)), ((-x - 0.28, y, z + 0.85), (0.12, w, 0.75)), ((-x - 0.3, y, z + 1.32), (0.1, w * 0.6, 0.2)),
          ((-x + 0.02, y, z + 0.2), (0.3, 0.3, 0.4))]
    if back: it += [((-x - 0.02, y + w / 2 - 0.04, z + 0.62), (0.45, 0.06, 0.06)), ((-x - 0.02, y - w / 2 + 0.04, z + 0.62), (0.45, 0.06, 0.06))]
    return it
crew = seat(7.75, 0.78, ZCK) + seat(7.75, -0.78, ZCK)
boxes('Кресла лётчиков', crew, SEAT, parent=gck)
gpb = group('Приборная доска', (0.4, 0, 0), gck)
boxes('Приборная доска', [((-6.32, 0, 8.32), (0.1, 2.6, 0.78)), ((-6.45, 0, 8.76), (0.4, 2.7, 0.06)), ((-6.38, 0, 7.75), (0.08, 2.4, 0.4))], BLK, parent=gpb)
D = []
for yc in (0.78, -0.78):
    for j, zz in enumerate((8.56, 8.36, 8.16)):
        for k in range(5): D.append(((-6.375, yc - 0.36 + 0.18 * k, zz), 0.068 if j == 0 and k in (1, 2, 3) else 0.05))
for j, zz in enumerate((8.6, 8.45, 8.3, 8.15, 8.0)):
    for k in range(4): D.append(((-6.375, -0.21 + 0.14 * k, zz), 0.048))
discs('Шкалы приборов', D, (-1, 0, 0), DIAL, gpb, n=12)
discs('Ободки приборов', [(c, r + 0.012) for c, r in D], (-1, 0, 0), STL, gpb, n=12, lift=-0.004)
boxes('Центральный пульт', [((-6.95, 0, ZCK + 0.45), (1.15, 0.5, 0.9)), ((-7.1, 0, ZCK + 0.92), (0.8, 0.46, 0.06))], BLK, parent=gck)
boxes('Рычаги управления двигателями', [((-6.85, -0.12 + 0.08 * k, ZCK + 1.05), (0.04, 0.025, 0.22)) for k in range(4)] +
      [((-6.82, -0.12 + 0.08 * k, ZCK + 1.17), (0.07, 0.05, 0.05)) for k in range(4)], STL, parent=gck)
boxes('Верхний пульт', [((-7.55, 0, 9.08), (1.1, 0.8, 0.08))], BLK, parent=gck)
discs('Переключатели верхнего пульта', [((-7.1 - 0.12 * i, -0.36 + 0.12 * j, 9.035), 0.025) for i in range(8) for j in range(7)], (0, 0, -1), DIAL, gck, n=6)
for yy in (0.78, -0.78):
    cyl('Штурвальная колонка', (-6.95, yy, ZCK + 0.05), (-6.8, yy, ZCK + 0.78), 0.045, BLK, seg=8, parent=gck)
    tube('Штурвал', [(-6.78, yy - 0.19, ZCK + 0.95), (-6.78, yy - 0.19, ZCK + 0.82), (-6.78, yy - 0.06, ZCK + 0.78), (-6.78, yy + 0.06, ZCK + 0.78),
                     (-6.78, yy + 0.19, ZCK + 0.82), (-6.78, yy + 0.19, ZCK + 0.95)], 0.022, BLK, seg=6, parent=gck)
    boxes('Педали', [((-6.62, yy + d, ZCK + 0.18), (0.06, 0.12, 0.25)) for d in (-0.14, 0.14)], STL, parent=gck)
    boxes('Боковой пульт', [((-7.4, yy * 1.95, ZCK + 0.55), (1.3, 0.3, 0.12))], BLK, parent=gck)
# бортинженеры (справа) и штурман с радистом (слева): столы, вертикальные панели с приборами, вращающиеся кресла
for sg, nm, n_ in ((-1, 'бортинженеров', 2), (1, 'штурмана и бортрадиста', 2)):
    yw = sg * (half_at(9.3, ZCK + 1.7) - 0.25)
    boxes(f'Рабочее место {nm}', [((-9.3, yw - sg * 0.25, ZCK + 0.72), (1.9, 0.5, 0.06)), ((-9.3, yw - sg * 0.05, ZCK + 1.15), (1.9, 0.1, 0.85)),
                                  ((-9.3, yw - sg * 0.2, ZCK + 0.35), (1.9, 0.4, 0.7))], BLK, parent=gck)
    discs(f'Приборы {nm}', [((-8.55 - 0.17 * i, yw - sg * 0.105, ZCK + 0.92 + 0.16 * j), 0.055) for i in range(10) for j in range(3)], (0, -sg, 0), DIAL, gck, n=10)
    boxes(f'Кресла {nm}', [it for k in range(n_) for it in
          [((-8.85 - 0.85 * k, yw - sg * 1.0, ZCK + 0.42), (0.5, 0.5, 0.12)), ((-8.85 - 0.85 * k, yw - sg * 1.28, ZCK + 0.82), (0.5, 0.12, 0.7)),
           ((-8.85 - 0.85 * k, yw - sg * 1.0, ZCK + 0.2), (0.12, 0.12, 0.4))]], SEAT, parent=gck)
B.ring('Перегородка кабины экипажа', 11.0, 2.0, 0.05, PART, th0=0.05, th1=PI - 0.05, seg=40, parent=g_cab)
box('Дверь в кабину экипажа', (-10.98, 0, ZCK + 1.0), (0.06, 0.75, 1.9), DOOR, parent=g_cab)
# отсек сменного экипажа: койки, стол, кухня, туалет
gr2 = group('Отсек отдыха и сменного экипажа', (0, 0, 0.5), g_cab)
for (a, b, title) in ((11.0, WBOX[0] - 0.3, 'Пол отсека сменного экипажа'), (WBOX[1] + 0.3, 46.5, 'Пол салона сопровождающих')):
    plate(title, [(-a, half_at(a, ZUD) - 0.08, ZUD), (-b, half_at(b, ZUD) - 0.08, ZUD), (-b, -half_at(b, ZUD) + 0.08, ZUD), (-a, -half_at(a, ZUD) + 0.08, ZUD)], 0.05, CAB, parent=g_cab)
boxes('Балки пола верхней палубы', [((-s, 0, ZUD - 0.15), (0.08, 2 * half_at(s, ZUD - 0.15) - 0.2, 0.24)) for s in list(np.arange(11.6, WBOX[0] - 0.3, 1.2)) + list(np.arange(WBOX[1] + 0.9, 46.5, 1.2))], FR, parent=g_cab)
YB = half_at(12.4, ZUD + 1.75) - 0.55
bunk = []
for sg in (1, -1):
    for zz in (ZUD + 0.45, ZUD + 1.35):
        bunk += [((-12.4, sg * YB, zz), (2.0, 0.8, 0.18)), ((-12.4, sg * (YB + 0.42), zz + 0.25), (2.0, 0.05, 0.5))]
    bunk += [((-11.35, sg * YB, ZUD + 0.9), (0.06, 0.8, 1.8)), ((-13.45, sg * YB, ZUD + 0.9), (0.06, 0.8, 1.8))]
boxes('Койки отсека отдыха', bunk, SEAT, parent=gr2)
boxes('Матрацы', [((-12.4, sg * YB, zz + 0.13), (1.9, 0.72, 0.08)) for sg in (1, -1) for zz in (ZUD + 0.45, ZUD + 1.35)], PART, parent=gr2)
boxes('Стол', [((-15.0, 0, ZUD + 0.72), (1.2, 0.8, 0.05)), ((-15.0, 0, ZUD + 0.36), (0.1, 0.1, 0.7))], PART, parent=gr2)
sc_ = [it for x in (14.1, 15.9) for yy in (0.55, -0.55, 1.65, -1.65) for it in seat(x, yy, ZUD, back=0.2)]
boxes('Кресла сменного экипажа', sc_, SEAT, parent=gr2)
boxes('Кухня', [((-18.6, 2.0, ZUD + 0.5), (2.0, 0.9, 1.0)), ((-18.6, 2.25, ZUD + 1.6), (2.0, 0.4, 0.6))], PART, parent=gr2)
box('Туалет', (-18.6, -1.8, ZUD + 0.95), (1.6, 1.2, 1.9), PART, parent=gr2)
box('Шкаф для одежды', (-17.0, -2.3, ZUD + 0.95), (0.9, 0.6, 1.9), PART, parent=gr2)
# салон сопровождающих за центропланом
gsc = group('Салон сопровождающих', (0, 0, 0.5), g_cab)
SE_ = []
for k in range(11):
    for sg in (1, -1):
        for j in range(4):
            x = 35.6 + 0.92 * k; y = sg * (0.55 + 0.53 * j)
            SE_ += [((-x, y, ZUD + 0.42), (0.46, 0.48, 0.12)), ((-x - 0.25, y, ZUD + 0.82), (0.08, 0.48, 0.7)), ((-x, y, ZUD + 0.2), (0.2, 0.3, 0.4))]
boxes('Кресла салона сопровождающих', SE_, SEAT, parent=gsc)
boxes('Багажные полки', [((-(35.4 + 46.0) / 2, sg * (half_at(40, 9.0) - 0.35), 9.0), (10.6, 0.6, 0.06)) for sg in (1, -1)], PART, parent=gsc)
for s in (WBOX[0] - 0.25, WBOX[1] + 0.25):
    B.ring('Перегородка верхней палубы', s, 2.3, 0.05, PART, th0=0.15, th1=PI - 0.15, seg=40, parent=g_cab)
B.ring('Задняя перегородка салона', 46.4, 2.3, 0.05, PART, th0=0.15, th1=PI - 0.15, seg=40, parent=g_cab, solid_inner=False)
# трап между палубами
lad = [((-10.6 - 0.25 * k, -2.25, ZFL + 0.25 + 0.3 * k * (ZUD - ZFL) / 4.8), (0.22, 0.75, 0.05)) for k in range(16)]
boxes('Трап на верхнюю палубу', lad, STL, parent=g_cab)
for yy in (-1.85, -2.65):
    cyl('Поручень трапа', (-10.5, yy, ZFL + 1.0), (-14.5, yy, ZUD + 0.9), 0.03, STL, seg=6, parent=g_cab)
HS.append(('Кабина экипажа', (-7.6, 0, 9.4), 'Экипаж — шесть человек: два лётчика, два бортинженера, штурман и бортрадист. Перед лётчиками штурвалы и приборная доска, между ними пульт с рычагами двигателей; бортинженеры сидят справа, штурман и радист слева.'))
HS.append(('Верхняя палуба', (-40.0, 0, 9.2), 'За кабиной экипажа — отсек отдыха с койками, кухней и туалетом, за центропланом — салон на 88 мест для сопровождающих груз. Палуба отделена от грузовой кабины полом.'))

# ---------------------------------------------------------------- грузовая кабина
g_crg = group('04 • Грузовая кабина и кран-балки', (0, 0, -3.0))
gfl = group('Грузовой пол', (0, 0, -0.6), g_crg)
fl = []
for s in np.arange(8.4, SPLIT + 0.1, 1.2):
    fl.append(((-s, 0, ZFL - 0.17), (0.08, 2 * half_at(s, ZFL - 0.2) - 0.15, 0.30)))
boxes('Поперечные балки пола', fl, FR, parent=gfl)
boxes('Продольные балки пола', [((-(9.6 + 43.4) / 2, yy, ZFL - 0.06), (43.4 - 9.6, 0.08, 0.12)) for yy in (-2.3, -1.15, 0, 1.15, 2.3)], FR, parent=gfl)
plate('Грузовой пол', [(-VIS - 0.4, half_at(8.0, ZFL) - 0.1, ZFL), (-SPLIT - 0.4, half_at(SPLIT, ZFL) - 0.1, ZFL), (-SPLIT - 0.4, -half_at(SPLIT, ZFL) + 0.1, ZFL),
                     (-VIS - 0.4, -half_at(8.0, ZFL) + 0.1, ZFL)], 0.05, FLOOR, parent=gfl)
boxes('Стыки листов пола', [((-s, 0, ZFL + 0.027), (0.04, 2 * half_at(s, ZFL) - 0.3, 0.006)) for s in np.arange(9.0, SPLIT, 2.4)], STL, parent=gfl)
# роликовые дорожки (рольганги): швеллер + ролики
YT = (-2.05, -0.75, 0.75, 2.05)
rl = []
for yy in YT:
    rl += [((-(9.0 + 43.5) / 2, yy - 0.13, ZFL + 0.06), (34.5, 0.03, 0.1)), ((-(9.0 + 43.5) / 2, yy + 0.13, ZFL + 0.06), (34.5, 0.03, 0.1))]
boxes('Направляющие рольгангов', rl, STL, parent=gfl)
rr_ = [((-s, yy, ZFL + 0.07), (0.1, 0.22, 0.1)) for yy in YT for s in np.arange(9.2, 43.4, 0.6)]
boxes('Ролики', rr_, ROLL, parent=gfl)
mo = [((-s, yy, ZFL + 0.035), (0.16, 0.16, 0.03)) for s in np.arange(9.0, 43.6, 1.0) for yy in (-2.75, -1.4, 0.0, 1.4, 2.75) if abs(yy) < half_at(s, ZFL) - 0.35]
boxes('Швартовочные узлы', mo, STL, parent=gfl)
ZCR = 6.75
YR = half_at(25.0, ZCR) - 0.35
gcr = group('Кран-балки', (0, 0, -0.8), g_crg)
for yy in (YR, -YR):
    box('Подкрановый путь', (-(9.0 + 47.0) / 2, yy, ZCR + 0.12), (38.0, 0.16, 0.22), STL, parent=gcr)
    boxes('Кронштейны подкранового пути', [((-s, yy + math.copysign(0.02, yy), ZCR + 0.3), (0.1, 0.2, 0.3)) for s in np.arange(11.0, 46.6, 1.2)], STL, parent=gcr)
for sc_, nm in ((15.5, 'передняя'), (36.5, 'задняя')):
    gc = group(f'Кран-балка {nm} (10 т)', (0, 0, -0.6), gcr)
    boxes('Мост крана', [((-sc_, 0, ZCR - 0.05), (0.42, 2 * YR - 0.2, 0.34)), ((-sc_ - 1.1, 0, ZCR - 0.05), (0.42, 2 * YR - 0.2, 0.34))], CRANE, parent=gc)
    boxes('Концевые балки', [((-sc_ - 0.55, yy, ZCR + 0.02), (1.95, 0.32, 0.36)) for yy in (YR, -YR)], CRANE, parent=gc)
    for yy in (YR, -YR):
        for ds in (-0.15, 1.25):
            cyl('Колесо кран-балки', (-sc_ + ds, yy - 0.12, ZCR + 0.1), (-sc_ + ds, yy + 0.12, ZCR + 0.1), 0.13, STL, seg=10, parent=gc)
    box('Электропривод моста', (-sc_ - 0.55, YR - 0.45, ZCR - 0.05), (0.45, 0.35, 0.3), STL, parent=gc)
    for yy in (1.1, -1.1):
        gt = group('Тележка с талью', (0, 0, -0.3), gc)
        box('Рама тележки', (-sc_ - 0.55, yy, ZCR - 0.32), (1.4, 0.55, 0.18), STL, parent=gt)
        cyl('Барабан тали', (-sc_ - 0.55, yy - 0.3, ZCR - 0.52), (-sc_ - 0.55, yy + 0.3, ZCR - 0.52), 0.17, CRANE, seg=14, parent=gt)
        box('Двигатель тали', (-sc_ - 0.1, yy, ZCR - 0.52), (0.3, 0.3, 0.3), STL, parent=gt)
        zh = 4.6 if nm == 'передняя' else 5.2
        for dy in (-0.08, 0.08):
            cyl('Трос', (-sc_ - 0.55, yy + dy, ZCR - 0.6), (-sc_ - 0.55, yy + dy, zh + 0.2), 0.015, STL, seg=5, parent=gt)
        box('Крюковая обойма', (-sc_ - 0.55, yy, zh + 0.05), (0.25, 0.3, 0.35), CRANE, parent=gt)
        tube('Крюк', [(-sc_ - 0.55, yy, zh - 0.12), (-sc_ - 0.55, yy, zh - 0.32), (-sc_ - 0.45, yy, zh - 0.42), (-sc_ - 0.35, yy, zh - 0.32), (-sc_ - 0.35, yy, zh - 0.25)], 0.035, STL, seg=6, parent=gt)
gcg = group('Груз', (0, 0, -0.3), g_crg)
boxes('Груз', [((-24.0, 0.0, ZFL + 1.1), (5.0, 3.0, 2.2)), ((-24.0, 0.0, ZFL + 2.6), (3.2, 2.6, 0.8)), ((-31.0, 1.3, ZFL + 0.8), (2.4, 2.0, 1.6)),
               ((-31.0, -1.4, ZFL + 0.7), (2.0, 1.8, 1.4))], CARGO, parent=gcg)
for s in (21.4, 26.6):
    for yy in (1.6, -1.6):
        cyl('Швартовочная цепь', (-s, yy, ZFL + 0.05), (-s + (0.8 if s < 24 else -0.8), yy * 0.75, ZFL + 1.6), 0.025, STL, seg=5, parent=gcg)
HS.append(('Грузовая кабина', (-26.0, 0, 5.2), 'Грузовая кабина длиной 36,5 м, шириной 6,4 м и высотой 4,4 м. В полу — роликовые дорожки и швартовочные узлы, под потолком по подкрановым путям ходят две кран-балки грузоподъёмностью по 10 т, на каждой по две тележки с талями.'))

# ---------------------------------------------------------------- крыло
def wle(y): return 20.66 + 0.579 * (y - 4.0) if y > 4 else 20.66
def wte(y): return 34.14 + 0.28 * (y - 4.0) if y > 4 else 34.14
def wz(y): return 9.32 - 0.112 * max(y - 4.0, 0)
def wst(y, t): return (y, wle(y), wte(y) - wle(y), wz(y), t)
WING = [wst(0.0, 0.13), wst(4.0, 0.13), wst(10.0, 0.118), wst(18.0, 0.108), wst(27.0, 0.10), wst(35.6, 0.095), (36.65, 40.6, 2.4, wz(36.65) + 0.05, 0.08)]
XH = 0.72; XS = 0.11; XSP = 0.60
YE = (10.0, 17.6); ZE = (5.35, 4.65); SE = (19.6, 24.0)   # двигатели: y, z оси, срез воздухозаборника
FLAPS = [(4.3, 10.0), (10.0, 17.6), (17.6, 25.6)]; AIL = [(25.8, 30.6), (30.6, 35.4)]
SLATS = [(4.6, 9.4), (10.6, 17.0), (18.2, 26.5), (26.5, 35.6)]
SPOIL = [(4.6, 7.4), (7.4, 9.8), (10.2, 13.0), (13.0, 15.6), (15.6, 17.4), (17.8, 20.4), (20.4, 23.0), (23.0, 25.4)]
FTF = [6.6, 10.0, 13.8, 17.6, 21.6, 25.6]          # обтекатели механизмов закрылков
WS = {}
for side, nm in ((1, 'левое'), (-1, 'правое')):
    W = SCSurf(WING, side=side); WS[side] = W
    g = group(f'0{5 if side > 0 else 6} • Крыло {nm}', (0, side * 6.0, 3.0))
    gs = group('Лонжероны и нервюры', (0, 0, 0), g)
    W.spar('Передний лонжерон', 0.15, 0.05, 36.0, STL, flange=0.18, web=0.02, parent=gs)
    W.spar('Средний лонжерон', 0.40, 0.05, 30.0, STL, flange=0.16, web=0.02, parent=gs)
    W.spar('Задний лонжерон', 0.66, 0.05, 36.0, STL, flange=0.16, web=0.02, parent=gs)
    for u in np.arange(0.6, 36.0, 1.15):
        if any(abs(u - q) < 0.3 for q in (4.0, YE[0], YE[1])): continue
        W.rib('Нервюра', float(u), 0.02, 0.70, FR, parent=gs, thick=0.03, nx=10)
    for u in (4.0, YE[0], YE[1]): W.rib('Силовая нервюра', u, 0.0, 0.72, STL, thick=0.1, parent=gs)
    gm = group('Предкрылки, закрылки, интерцепторы и элероны', (-1.5, side * 0.8, 0), g)
    gf = group('Закрылки', (-1.0, 0, -0.4), gm)
    for f0, f1_ in FLAPS:
        W.solid('Закрылок, основное звено', f0, f1_, XH + 0.06, 0.995, METAL[2], parent=gf, nx=10)
        W.solid('Закрылок, дефлектор', f0 + 0.05, f1_ - 0.05, XH + 0.005, XH + 0.055, METAL[1], parent=gf, nx=6)
    for u in FTF:
        le, c, z, t = W.st(u); s1 = le + 0.62 * c; s2 = le + 1.12 * c
        revolve('Обтекатель механизма закрылка', [(s1, 0.02), (s1 + 0.6, 0.22), (s2 - 1.2, 0.26), (s2, 0.03)], (side * u, z - 0.12), WINGP[0], seg=10, parent=gf, n=8)
    ga = group('Элероны', (-0.6, 0, 0), gm)
    for i, (a0, a1) in enumerate(AIL):
        if i == 0:
            W.solid('Элерон', a0, a0 + 1.6, XH, 0.995, METAL[1], parent=ga)
            W.solid('Элерон', a0 + 1.6, a0 + 3.4, XH, 0.92, METAL[1], parent=ga)
            W.solid('Триммер элерона', a0 + 1.62, a0 + 3.38, 0.925, 0.995, DOOR, parent=ga, nx=6)
            W.solid('Элерон', a0 + 3.4, a1, XH, 0.995, METAL[1], parent=ga)
        else: W.solid('Элерон', a0, a1, XH, 0.995, METAL[1], parent=ga)
    gi = group('Интерцепторы', (0, 0, 0.6), gm)
    for a0, a1 in SPOIL:
        W.patch('Интерцептор', a0 + 0.02, a1 - 0.02, XSP + 0.004, XH - 0.004, 1, METAL[0], nu=3, nx=5, parent=gi)
        W.patch('Интерцептор, низ', a0 + 0.02, a1 - 0.02, XSP + 0.004, XH - 0.004, 1, STL, nu=3, nx=5, parent=gi, inset=0.05)
    gsl = group('Предкрылки', (1.5, 0, 0), gm)
    for a0, a1 in SLATS: W.solid('Предкрылок', a0, a1, 0.0, XS, METAL[0], parent=gsl, nx=8)
    gk = group('Топливные кессоны', (0, 0, -1.0), g)
    Wk = SCSurf([(u, le, c, z, t * 0.8) for (u, le, c, z, t) in WING], side=side)
    for a0, a1 in ((4.3, 9.7), (10.3, 17.3), (17.9, 26.0), (26.3, 33.0)):
        Wk.solid('Кессон-бак', a0, a1, 0.17, 0.64, TANK, parent=gk, nx=10)
    if side > 0:
        boxes('Узлы стыковки центроплана с фюзеляжем', [((-W.st(3.6)[0] - xc * W.st(3.6)[1], sg * 3.6, wz(3.6) - 0.75), (0.5, 0.4, 0.5)) for xc in (0.15, 0.40, 0.66) for sg in (1, -1)], STL, parent=gs)
def wing_str(W, xc, face, u0, u1, parent, h=0.05, b=0.035, step=1.3):
    c = W.st((u0 + u1) / 2)[1]; dx = b / 2 / c; us = np.linspace(u0, u1, max(3, int((u1 - u0) / step) + 2)); V = []
    for u in us: V += [W.pt(u, xc - dx, face, 0.004), W.pt(u, xc + dx, face, 0.004), W.pt(u, xc + dx, face, h), W.pt(u, xc - dx, face, h)]
    F = [(i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k) for i in range(len(us) - 1) for k in range(4)]
    return V, F
for side in (1, -1):
    W = WS[side]; V = []; F = []
    for face in (1, -1):
        for xc in (0.21, 0.27, 0.33, 0.46, 0.52, 0.58):
            v, f = wing_str(W, xc, face, 0.6, 33.5 if xc < 0.5 else 30.0, None)
            b = len(V); V += v; F += [tuple(b + i for i in q) for q in f]
    grp = [o for o in bpy.data.objects if o.name.startswith('Лонжероны и нервюры') and o.parent and o.parent.name.startswith('0' + ('5' if side > 0 else '6'))][0]
    mesh('Стрингеры крыла', V, F, FR, parent=grp, smooth=False)
    tip = W.pt(36.6, 0.3, 1)
    cyl('Аэронавигационный огонь', (tip[0] + 0.25, tip[1], tip[2] - 0.05), (tip[0] - 0.25, tip[1], tip[2] - 0.05), 0.09, RED if side > 0 else GRN, seg=10, parent=grp)
HS.append(('Крыло', WS[1].pt(22.0, 0.4, 1), 'Стреловидное крыло со сверхкритическим профилем: верх почти плоский, нижняя поверхность у задней кромки подрезана. Три лонжерона, кессон между ними служит топливным баком; центроплан проходит над грузовой кабиной.'))
HS.append(('Механизация крыла', WS[-1].pt(14.0, 0.86, 1), 'Предкрылки по всему размаху, двухщелевые закрылки в три секции на каждой половине, восемь интерцепторов перед закрылками и элероны с триммером. Механизмы закрылков закрыты обтекателями под крылом.'))

# ---------------------------------------------------------------- двигатели Д-18Т
g_eng = group('08 • Двигатели Д-18Т', (5.0, 0, 0))
NAC = []
def shell(name, profile, ax, material, a0, a1, seg=28, parent=None, n=None):
    """Часть поверхности вращения (угол a: 0 — +Y, 90° — вверх): корпус с вырезом."""
    P = spline(profile, n or max(len(profile) * 4, 8)) if len(profile) > 2 else np.array(profile, float)
    As = np.linspace(a0, a1, seg); V = []
    for s, r in P:
        for a in As: V.append((-s, ax[1 - 1] + r * math.cos(a), ax[1] + r * math.sin(a)))
    return mesh(name, V, grid_faces(len(P), seg), material, parent)
def d18(ge, s0, ax, side=1):
    """Д-18Т: вентилятор, подпорные ступени, компрессоры среднего и высокого давления, камера сгорания, три турбины, реверс, коробка приводов."""
    y, z = ax
    gr = group('Вентилятор', (1.2, 0, 0), ge)
    revolve('Кок вентилятора', [(s0 + 0.25, 0.02), (s0 + 0.5, 0.25), (s0 + 0.85, 0.42), (s0 + 1.05, 0.46)], ax, ALU, seg=24, parent=gr, cap0=True, n=8)
    revolve('Корпус вентилятора', [(s0 + 0.35, 1.22), (s0 + 1.0, 1.20), (s0 + 1.9, 1.22)], ax, DARK, seg=40, parent=gr)
    V = []; F = []; nb = 33
    for k in range(nb):
        a = 2 * PI * k / nb; ca, sa = math.cos(a), math.sin(a); b = len(V)
        for r, ds in ((0.46, -0.14), (0.82, -0.10), (1.17, -0.05), (1.17, 0.16), (0.82, 0.18), (0.46, 0.20)):
            off = (0.10 if r < 0.6 else 0.17 if r < 1 else 0.25) * (1 if ds < 0 else -1)
            V.append((-(s0 + 1.0 + ds), y + r * ca - sa * off, z + r * sa + ca * off))
        for j in range(6):
            vx, vy, vz = V[b + j]; V.append((vx - 0.025, vy, vz))
        F += [(b, b + 1, b + 4, b + 5), (b + 1, b + 2, b + 3, b + 4), (b + 11, b + 10, b + 7, b + 6), (b + 10, b + 9, b + 8, b + 7)]
    mesh('Лопатки вентилятора (33)', V, F, FAN, parent=gr, smooth=False)
    cyl('Бандажная полка', (-(s0 + 1.0), y, z), (-(s0 + 1.02), y, z), 0.83, FAN, seg=36, parent=gr)
    blades('Спрямляющий аппарат', s0 + 1.65, ax, 0.72, 1.2, 40, 0.16, 0.4, ALU, parent=gr, thick=0.02)
    gc = group('Газогенератор', (0, 0, -0.6), ge)
    revolve('Подпорные ступени', [(s0 + 1.2, 0.48), (s0 + 1.5, 0.60), (s0 + 1.8, 0.62)], ax, ENG, seg=28, parent=gc)
    A0, A1 = (math.radians(80), math.radians(340)) if side > 0 else (math.radians(-160), math.radians(100))
    for k_ in (0, 1):   # наружная и внутренняя стороны корпуса, вырез сверху снаружи открывает ступени
        o_ = shell('Разделитель потоков и корпус газогенератора', [(s0 + 1.6, 0.70), (s0 + 1.9, 0.86), (s0 + 3.0, 0.90), (s0 + 4.6, 0.86), (s0 + 5.4, 0.78)] if k_ == 0 else
                   [(s0 + 1.6, 0.68), (s0 + 1.9, 0.84), (s0 + 3.0, 0.88), (s0 + 4.6, 0.84), (s0 + 5.4, 0.76)], ax, ALU if k_ == 0 else DARK, (A0, A1)[k_], (A1, A0)[k_], seg=30, parent=gc, n=12)
    revolve('Барабан КСД', [(s0 + 1.85, 0.40), (s0 + 2.7, 0.36)], ax, ENG, seg=20, parent=gc)
    for k, s in enumerate(np.linspace(s0 + 1.9, s0 + 2.65, 7)):
        blades('Ступень компрессора среднего давления', s, ax, 0.40, 0.66 - 0.02 * k, 22, 0.09, 0.6, FAN, parent=gc, phase=k * 0.1)
    blades('Стойки разделительного корпуса', s0 + 2.82, ax, 0.36, 0.86, 8, 0.22, 0.0, ALU, parent=gc, thick=0.05)
    revolve('Барабан КВД', [(s0 + 2.95, 0.34), (s0 + 3.6, 0.32)], ax, ENG, seg=20, parent=gc)
    for k, s in enumerate(np.linspace(s0 + 2.98, s0 + 3.55, 7)):
        blades('Ступень компрессора высокого давления', s, ax, 0.34, 0.50 - 0.012 * k, 24, 0.07, 0.65, FAN, parent=gc, phase=k * 0.13)
    shell('Камера сгорания', [(s0 + 3.65, 0.40), (s0 + 3.8, 0.56), (s0 + 4.3, 0.58), (s0 + 4.45, 0.48)], ax, HOT, A0, A1, seg=24, parent=gc, n=10)
    fn = [((-(s0 + 3.72), y + 0.52 * math.cos(a), z + 0.52 * math.sin(a)), (0.12, 0.05, 0.05)) for a in np.linspace(0, 2 * PI, 18, endpoint=False)]
    boxes('Форсунки камеры сгорания', fn, STL, parent=gc)
    for nm_, s, r0, r1, n_ in (('Турбина высокого давления', 4.52, 0.36, 0.52, 30), ('Турбина среднего давления', 4.72, 0.38, 0.58, 30),
                               ('Турбина низкого давления, 1 ступень', 4.95, 0.40, 0.64, 32), ('Турбина низкого давления, 2 ступень', 5.12, 0.40, 0.68, 32),
                               ('Турбина низкого давления, 3 ступень', 5.29, 0.40, 0.71, 32), ('Турбина низкого давления, 4 ступень', 5.46, 0.40, 0.73, 32)):
        blades(nm_, s0 + s, ax, r0, r1, n_, 0.08, 0.7, HOT, parent=gc)
    shell('Корпус турбин', [(s0 + 4.45, 0.62), (s0 + 4.7, 0.70), (s0 + 5.5, 0.76), (s0 + 5.8, 0.74)], ax, HOT, A0, A1, seg=24, parent=gc)
    revolve('Вал', [(s0 + 1.05, 0.12), (s0 + 5.6, 0.12)], ax, STL, seg=10, parent=gc)
    grv = group('Реверсивное устройство', (0, 0, 0.8), ge)
    revolve('Обойма решёток реверса', [(s0 + 3.0, 1.30), (s0 + 3.9, 1.30)], ax, STL, seg=36, parent=grv)
    blades('Решётки реверса', s0 + 3.45, ax, 1.30, 1.44, 36, 0.86, 0.0, STL, parent=grv, thick=0.025)
    for a in np.linspace(0.3, 2 * PI + 0.3, 6, endpoint=False):
        cyl('Гидроцилиндр реверса', (-(s0 + 2.95), y + 1.36 * math.cos(a), z + 1.36 * math.sin(a)), (-(s0 + 4.2), y + 1.36 * math.cos(a), z + 1.36 * math.sin(a)), 0.035, HYD, seg=6, parent=grv)
    ga = group('Коробка приводов и агрегаты', (0, 0, -0.8), ge)
    box('Коробка приводов', (-(s0 + 2.3), y, z - 1.3), (1.2, 0.5, 0.18), ALU, parent=ga)
    cyl('Генератор', (-(s0 + 1.85), y + 0.15, z - 1.2), (-(s0 + 1.35), y + 0.15, z - 1.2), 0.13, ALU, seg=12, parent=ga)
    cyl('Воздушный стартер', (-(s0 + 2.75), y - 0.18, z - 1.2), (-(s0 + 2.3), y - 0.18, z - 1.2), 0.12, STL, seg=12, parent=ga)
    cyl('Топливный насос-регулятор', (-(s0 + 2.65), y + 0.22, z - 1.2), (-(s0 + 2.3), y + 0.22, z - 1.2), 0.1, ENG, seg=10, parent=ga)
    cyl('Маслобак', (-(s0 + 1.6), y - 0.62, z - 1.05), (-(s0 + 2.4), y - 0.62, z - 1.05), 0.14, ALU, seg=12, parent=ga)
    tube('Топливопровод', [(-(s0 + 2.5), y + 0.2, z - 1.15), (-(s0 + 3.0), y + 0.4, z - 1.0), (-(s0 + 3.6), y + 0.55, z - 0.7)], 0.025, STL, seg=5, parent=ga)
    gmn = group('Узлы подвески', (0, 0, 0.6), ge)
    box('Передний узел подвески', (-(s0 + 1.6), y, z + 1.3), (0.4, 0.3, 0.2), STL, parent=gmn)
    cyl('Задняя тяга подвески', (-(s0 + 4.6), y - 0.2, z + 0.78), (-(s0 + 4.4), y - 0.2, z + 1.4), 0.05, STL, seg=6, parent=gmn)
    cyl('Задняя тяга подвески', (-(s0 + 4.6), y + 0.2, z + 0.78), (-(s0 + 4.4), y + 0.2, z + 1.4), 0.05, STL, seg=6, parent=gmn)
for side in (1, -1):
    for i in range(2):
        nm = ('левый' if side > 0 else 'правый') + (' внутренний' if i == 0 else ' внешний')
        y = side * YE[i]; z = ZE[i]; s0 = SE[i]
        ge = group(f'Двигатель Д-18Т {nm}', (0, side * 1.2, -1.2), g_eng)
        d18(ge, s0, (y, z), side)
        # пилон: обтекатель, силовая балка, узлы крепления к крылу
        W = WS[side]; le, c, zw, t = W.st(YE[i])
        zlow = W.pt(YE[i], 0.3, -1)[2]
        Pl = LSurf([(z + 1.42, s0 + 1.0, 7.4, y, 0.075), (zlow + 0.02, le - 0.4, (le + 0.78 * c) - (le - 0.4), y, 0.06)], vertical=True)
        gp = group('Пилон', (0, 0, 0.6), ge)
        Pl.solid('Обтекатель пилона', z + 1.42, zlow + 0.02, 0.0, 0.99, WHITE[1], parent=gp, nu=3, nx=14)
        cyl('Силовая балка пилона', (-(s0 + 1.6), y, z + 1.45), (-(le + 0.3 * c), y, zlow + 0.15), 0.11, STL, seg=8, parent=gp)
        boxes('Узлы крепления пилона к крылу', [((-(le + xc * c), y, zlow + 0.05), (0.35, 0.3, 0.3)) for xc in (0.15, 0.66)], STL, parent=gp)
        NAC.append((side, i, y, z, s0))
HS.append(('Двигатели Д-18Т', (-(SE[0] + 2.0), YE[0], ZE[0] + 1.6), 'Четыре трёхвальных двухконтурных двигателя Д-18Т взлётной тягой 23,4 тс: вентилятор с 33 лопатками, компрессоры среднего и высокого давления по семь ступеней, кольцевая камера сгорания, турбины высокого, среднего и низкого давления. Реверс — решётки во втором контуре.'))

# ---------------------------------------------------------------- оперение
g_emp = group('07 • Оперение', (-6.0, 0, 4.0))
def fle(z): return 53.4 + 0.829 * (z - 9.9)
def fte(z): return 65.7 + 0.226 * (z - 9.85)
FIN = [(z, fle(z), fte(z) - fle(z), 0, t) for z, t in ((9.4, 0.11), (13.0, 0.105), (17.0, 0.10), (20.4, 0.095))] + [(20.78, fle(20.78) + 0.2, fte(20.78) - fle(20.78) - 0.3, 0, 0.09)]
F = LSurf(FIN, vertical=True)
gk = group('Киль', (0, 0, 1.5), g_emp)
for xc in (0.15, 0.42, 0.68): F.spar('Лонжерон киля', xc, 9.6, 20.6, STL, parent=gk, flange=0.14, web=0.02, step=0.6)
for u in np.arange(10.4, 20.5, 0.9): F.rib('Нервюра киля', float(u), 0.03, 0.70, FR, parent=gk, thick=0.03, nx=10)
gr = group('Руль направления', (-1.2, 0, 0), g_emp)
F.solid('Руль направления, нижняя секция', 10.2, 15.4, 0.72, 0.995, WHITE[2], parent=gr)
F.solid('Руль направления, верхняя секция', 15.5, 18.0, 0.72, 0.995, WHITE[2], parent=gr)
F.solid('Руль направления, верхняя секция', 18.0, 19.4, 0.72, 0.91, WHITE[2], parent=gr)
F.solid('Триммер руля направления', 18.02, 19.38, 0.915, 0.995, DOOR, parent=gr, nx=6)
F.solid('Руль направления, верхняя секция', 19.4, 20.4, 0.72, 0.995, WHITE[2], parent=gr)
boxes('Кронштейны навески руля', [((-(fle(z) + 0.71 * (fte(z) - fle(z))), 0, z), (0.3, 0.12, 0.1)) for z in np.arange(10.6, 20.4, 1.3)], STL, parent=gr)
gst = group('Стабилизатор и рули высоты', (0, 0, 1.0), g_emp)
ZS = 9.1
def sle(y): return 59.41 + 0.76 * (y - 4.0)
def ste(y): return 66.94 + 0.23 * (y - 4.0)
STAB = [(y, sle(y), ste(y) - sle(y), ZS + 0.01 * y, t) for y, t in ((0.8, 0.11), (4.0, 0.105), (9.0, 0.10), (12.6, 0.095))] + [(13.2, sle(13.2) + 0.3, ste(13.2) - sle(13.2) - 0.4, ZS + 0.13, 0.09)]
TS = {}
for side in (1, -1):
    S = LSurf(STAB, side=side); TS[side] = S
    for xc in (0.15, 0.68): S.spar('Лонжерон стабилизатора', xc, 0.8, 12.8, STL, parent=gst, flange=0.12, web=0.02, step=0.6)
    for u in np.arange(1.5, 12.8, 0.9): S.rib('Нервюра стабилизатора', float(u), 0.03, 0.68, FR, parent=gst, thick=0.03, nx=10)
    ge_ = group('Рули высоты ' + ('левые' if side > 0 else 'правые'), (-0.8, side * 0.4, 0), gst)
    S.solid('Руль высоты, внутренняя секция', 2.2, 4.2, 0.70, 0.995, METAL[2], parent=ge_)
    S.solid('Руль высоты, внутренняя секция', 4.2, 6.6, 0.70, 0.91, METAL[2], parent=ge_)
    S.solid('Триммер руля высоты', 4.22, 6.58, 0.915, 0.995, DOOR, parent=ge_, nx=6)
    S.solid('Руль высоты, внутренняя секция', 6.6, 7.4, 0.70, 0.995, METAL[2], parent=ge_)
    S.solid('Руль высоты, внешняя секция', 7.5, 12.6, 0.70, 0.995, METAL[2], parent=ge_)
HS.append(('Оперение', F.pt(16.0, 0.35, 1), 'Однокилевое оперение высотой около 21 м от земли: стреловидные киль и стабилизатор, руль направления и рули высоты из двух секций, на рулях — триммеры.'))

# ---------------------------------------------------------------- шасси
g_gear = group('10 • Шасси', (0, 0, -3.5))
gn = group('Носовые опоры', (2.0, 0, 0), g_gear)
SN = 10.7; RN = 0.56; ZNT = 2.35
for sg in (1, -1):
    y = sg * 0.85
    go = group('Носовая опора ' + ('левая' if sg > 0 else 'правая'), (0, sg * 0.5, 0), gn)
    cyl('Цилиндр амортизатора', (-SN + 0.12, y, ZNT), (-SN + 0.04, y, 1.25), 0.15, GEAR, seg=12, parent=go)
    cyl('Шток амортизатора', (-SN + 0.04, y, 1.3), (-SN, y, RN + 0.05), 0.09, HYD, seg=10, parent=go)
    tube('Шлиц-шарнир', [(-SN + 0.06, y - sg * 0.12, 1.25), (-SN - 0.22, y - sg * 0.12, 0.95), (-SN, y - sg * 0.12, 0.7)], 0.03, GEAR, seg=5, parent=go)
    cyl('Ось', (-SN, y - 0.47, RN), (-SN, y + 0.47, RN), 0.07, GEAR, seg=8, parent=go)
    for dy in (-0.31, 0.31): lwheel('Колесо носовой опоры', (-SN, y + dy, RN), RN, 0.36, go)
    cyl('Складывающийся подкос', (-SN + 0.06, y, 1.55), (-SN + 1.7, y, ZNT - 0.05), 0.07, GEAR, seg=8, parent=go)
    jack('Цилиндр «приседания» и уборки', (-SN - 1.4, y, ZNT + 0.05), (-SN + 0.1, y, 1.85), 0.08, go)
    cyl('Механизм поворота', (-SN + 0.15, y - 0.2, 2.1), (-SN + 0.15, y + 0.2, 2.1), 0.1, STL, seg=10, parent=go)
    box('Фара', (-SN + 0.25, y, 1.75), (0.14, 0.18, 0.12), DIAL, parent=go)
gdn = group('Створки ниши носовых опор', (0, 0, -0.4), gn)
for sg in (1, -1):
    plate('Створка ниши', [(-SN + 1.9, sg * 1.62, 2.15), (-SN - 1.9, sg * 1.62, 2.15), (-SN - 1.9, sg * 1.68, 1.35), (-SN + 1.9, sg * 1.68, 1.35)], 0.03, GREY[0], normal=(0, 1, 0), parent=gdn)
    cyl('Тяга створки', (-SN, sg * 1.25, 2.2), (-SN, sg * 1.6, 1.8), 0.02, STL, seg=5, parent=gdn)
SM = [30.4, 31.8, 33.2, 34.6, 36.0]; RW = 0.63; YG = 3.45
for side in (1, -1):
    gm = group('Основные опоры ' + ('левые' if side > 0 else 'правые'), (0, side * 1.5, 0), g_gear)
    y = side * YG
    for j, s in enumerate(SM):
        go = group(f'Основная опора {j+1}', (0, 0, 0), gm)
        sa = s - 0.25                                       # ось качания рычага
        cyl('Стойка', (-s, y, 3.5), (-s, y, 1.55), 0.13, GEAR, seg=12, parent=go)
        cyl('Траверса', (-s, y - 0.35, 3.45), (-s, y + 0.35, 3.45), 0.1, GEAR, seg=10, parent=go)
        cyl('Рычаг', (-s, y, 1.55), (-s - 0.5, y, RW), 0.09, GEAR, seg=8, parent=go)
        cyl('Амортизатор', (-s + 0.05, y + side * 0.18, 3.0), (-s - 0.25, y + side * 0.18, 1.55), 0.1, GEAR, seg=10, parent=go)
        cyl('Шток амортизатора', (-s - 0.25, y + side * 0.18, 1.6), (-s - 0.42, y + side * 0.18, 0.92), 0.06, HYD, seg=8, parent=go)
        jack('Цилиндр уборки', (-s + 0.55, y + side * 0.55, 3.5), (-s + 0.05, y + side * 0.2, 2.25), 0.07, go)
        cyl('Подкос', (-s, y - side * 0.1, 2.4), (-s + 0.4, side * 2.65, 3.4), 0.055, GEAR, seg=8, parent=go)
        for dy in (-0.33, 0.33):
            lwheel('Колесо основной опоры', (-s - 0.5, y + dy, RW), RW, 0.4, go)
        cyl('Ось', (-s - 0.5, y - 0.5, RW), (-s - 0.5, y + 0.5, RW), 0.07, GEAR, seg=8, parent=go)
        cyl('Тормоз', (-s - 0.5, y - 0.1, RW), (-s - 0.5, y + 0.1, RW), 0.36, STL, seg=14, parent=go)
FAIR = [(24.0, 0.3, 0.6, 3.3), (25.6, 1.3, 2.4, 3.05), (27.6, 1.85, 3.2, 2.95), (29.4, 2.0, 3.4, 2.95), (37.2, 2.0, 3.4, 2.95), (39.6, 1.75, 3.0, 3.0), (41.8, 1.1, 2.0, 3.2), (43.4, 0.3, 0.6, 3.4)]
BfF = Body(FAIR, p=2.4)
for side in (1, -1):
    gff = group('Каркас обтекателя шасси ' + ('левого' if side > 0 else 'правого'), (0, side * 2.2, 0), g_gear)
    t0, t1 = (-PI + 0.15, PI / 2) if side > 0 else (PI / 2, 2 * PI - 0.15)
    for s in np.arange(25.2, 43.0, 1.2):
        o = BfF.ring('Шпангоут обтекателя шасси', float(s), 0.1, 0.04, FR, th0=t0, th1=t1, seg=22, parent=gff); o.location.y += side * 3.42
    for th in np.linspace(t0 + 0.3, t1 - 0.1, 5):
        o = BfF.stringer('Стрингер обтекателя', float(th), 25.6, 42.0, FR, h=0.05, b=0.03, ns=8, parent=gff); o.location.y += side * 3.42
HS.append(('Шасси', (-33.2, 4.8, 1.2), 'Двадцать четыре колеса: две носовые опоры со спаренными колёсами и по пять основных опор на борт, у каждой по два колеса на рычажной подвеске. Основные опоры убираются в обтекатели по бортам; цилиндры носовых опор позволяют самолёту «приседать» для погрузки через нос.'))

# ---------------------------------------------------------------- задний грузовой люк
g_hat = group('11 • Задний грузовой люк', (0, 0, -3.0))
RAMP_E = 48.6; CTH = 0.38
gra = group('Грузовая рампа', (0, 0, -1.0), g_hat)
B.patch('Грузовая рампа', HATCH[0] + 0.05, RAMP_E, B3 - HTH + 0.01, B3 + HTH - 0.01, DOOR, parent=gra, ns=10, nt=18, inset=0.05)
for s in np.arange(44.6, RAMP_E, 0.8):
    B.ring('Подкрепление рампы', float(s), 0.12, 0.04, FR, th0=B3 - HTH + 0.04, th1=B3 + HTH - 0.04, seg=16, parent=gra)
zr = B.pt(RAMP_E, B3)[2]
for k, yy in enumerate((-1.3, 0.0, 1.3)):
    plate('Аппарель рампы', [(-RAMP_E + 0.1, yy + 0.55, zr + 0.3), (-RAMP_E - 0.1, yy + 0.55, zr + 1.3), (-RAMP_E - 0.1, yy - 0.55, zr + 1.3), (-RAMP_E + 0.1, yy - 0.55, zr + 0.3)], 0.06, STL, normal=(1, 0, 0.2), parent=gra)
for sg in (1, -1):
    jack('Гидроцилиндр рампы', (-HATCH[0] + 0.6, sg * 2.6, 3.9), (-46.6, sg * 1.9, B.pt(46.6, B3)[2] + 0.6), 0.11, gra)
    cyl('Шарнир рампы', (-HATCH[0] - 0.1, sg * 0.4, ZFL - 0.05), (-HATCH[0] - 0.1, sg * 1.7, ZFL - 0.02), 0.09, STL, seg=10, parent=gra)
gmd = group('Средняя створка', (0, 0, 1.2), g_hat)
B.patch('Средняя створка (поднимается внутрь)', RAMP_E + 0.05, HATCH[1] - 0.05, B3 - CTH, B3 + CTH, DOOR, parent=gmd, ns=12, nt=8, inset=0.05)
for s in np.arange(49.2, HATCH[1] - 0.2, 0.9):
    B.ring('Подкрепление створки', float(s), 0.12, 0.04, FR, th0=B3 - CTH + 0.02, th1=B3 + CTH - 0.02, seg=8, parent=gmd)
for sg in (1, -1):
    jack('Гидроцилиндр средней створки', (-HATCH[1] + 0.2, sg * 0.9, 6.2), (-52.2, sg * 0.7, B.pt(52.2, B3)[2] + 0.4), 0.08, gmd)
    tube('Рычаг навески средней створки', [(-HATCH[1] + 0.1, sg * 0.9, 6.0), (-HATCH[1] + 0.6, sg * 0.9, 5.4), (-HATCH[1] + 0.8, sg * 0.9, B.pt(HATCH[1] - 0.8, B3)[2] + 0.2)], 0.06, STL, seg=6, parent=gmd)
for sg, nm in ((1, 'левая'), (-1, 'правая')):
    gsd = group(f'Боковая створка, {nm}', (0, sg * 1.2, -0.6), g_hat)
    a0, a1 = sorted((B3 + sg * CTH, B3 + sg * HTH))
    B.patch(f'Боковая створка, {nm}', RAMP_E + 0.05, HATCH[1] - 0.05, a0 + 0.006, a1 - 0.006, DOOR, parent=gsd, ns=12, nt=8, inset=0.05)
    for s in np.arange(49.2, HATCH[1] - 0.2, 0.9):
        B.ring('Подкрепление створки', float(s), 0.12, 0.04, FR, th0=a0 + 0.02, th1=a1 - 0.02, seg=8, parent=gsd)
    pa = B.pt(52.0, B3 + sg * HTH, 0.3)
    jack('Гидроцилиндр боковой створки', (-51.0, pa[1] * 0.98, pa[2] + 1.1), (-52.0, pa[1] * 0.9, pa[2] + 0.1), 0.07, gsd)
    for s in (50.0, 53.0, 55.4):
        q = B.pt(s, B3 + sg * HTH, 0.15)
        box('Петля боковой створки', q, (0.2, 0.15, 0.15), STL, parent=gsd)
plate('Упоры рампы', [(-HATCH[0] - 0.1, 1.9, ZFL - 0.12), (-HATCH[0] - 0.1, -1.9, ZFL - 0.12), (-HATCH[0] + 0.4, -1.9, ZFL - 0.12), (-HATCH[0] + 0.4, 1.9, ZFL - 0.12)], 0.08, STL, parent=g_hat)
HS.append(('Задний грузовой люк', (-50.5, 0, 2.4), 'Люк в нижней части хвоста закрывают грузовая рампа с откидными аппарелями, средняя створка, которая поднимается внутрь фюзеляжа, и две боковые створки, раскрывающиеся в стороны. Всё приводится гидроцилиндрами.'))

# ---------------------------------------------------------------- обшивка с окраской
g_skin = group('12 • Обшивка', (0, 0, 0)); g_cut = group('13 • Обшивка разреза', (0, 0, 0))
BANDS = [(0.02, 1.5), (1.5, 3.2), (3.2, 5.0), (5.0, VIS), (VIS, 10.0)] + [(a, a + 2.6) for a in np.arange(10.0, 41.3, 2.6)] + [(41.2, SPLIT)] + \
        [(SPLIT, RAMP_E), (RAMP_E, 52.0), (52.0, HATCH[1]), (HATCH[1], 59.0), (59.0, 62.0), (62.0, 65.0), (65.0, 67.5), (67.5, SEND)]
BANDS = [(round(a, 2), round(b, 2)) for a, b in BANDS]
SECT = [('верх левая', 0.0, PI / 2), ('верх правая', PI / 2, PI), ('низ правая', PI, B3 - HTH), ('низ средняя', B3 - HTH, B3 + HTH), ('низ левая', B3 + HTH, 2 * PI)]
SECT_CK = [('борт левый', 0.0, 0.9), ('верх (кабина)', 0.9, PI - 0.9), ('борт правый', PI - 0.9, PI), ('низ правая', PI, 1.5 * PI), ('низ левая', 1.5 * PI, 2 * PI)]
WINS = [11.5, 13.2, 14.9, 16.6, 18.3, 35.8, 37.6, 39.4, 41.2, 43.0, 44.8]
ZWIN = 8.45; ZSTR = (7.55, 7.95)
def stripe(a, b, sg, parent):
    ns = max(3, int((b - a) / 0.4) + 2); V = []
    for sv in np.linspace(a, b, ns):
        for z in ZSTR: V.append(B.pt(sv, th_at(sv, z, sg), -0.014))
    F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(ns - 1)]
    if sg < 0: F = [f[::-1] for f in F]
    return mesh('Синяя полоса', V, F, BLUE, parent=parent, smooth=False)
k = 0
for (s0, s1) in BANDS:
    nose = s1 <= VIS + 1e-6
    for nm, a0, a1 in (SECT_CK if (s0, s1) == (5.0, VIS) else SECT):
        if nm == 'низ средняя' and s0 >= HATCH[0] - 1e-6 and s1 <= HATCH[1] + 1e-6: continue
        k += 1
        upper = a1 <= PI + 1e-6
        m = (WHITE if upper else GREY)[k % 3]
        visor = nose and nm != 'верх (кабина)'
        p = np.array(B.pt((s0 + s1) / 2, (a0 + a1) / 2)); v = p - np.array([-(s0 + s1) / 2, 0, B.sec((s0 + s1) / 2)[2]]); v[0] = 0; v = v / np.linalg.norm(v) * 1.6
        if s0 >= SPLIT - 1e-6: v = v + np.array([-3.0, 0, 0])
        if visor: v = np.array([3.5, 0, 2.5]) + v * 0.4
        ns = max(4, int((s1 - s0) / 0.45) + 2); nt = max(4, int(abs(a1 - a0) * 10) + 2)
        if nose: ns = max(ns, 8); nt = max(nt, 12)
        for root, cut in ((g_skin, False), (g_cut, True)):
            if cut and (('левая' in nm or 'левый' in nm) and 1.0 < s0 and s1 < 67.6 or nm == 'верх (кабина)'): continue
            pn = B.patch(f'Панель фюзеляжа {k}: {nm}, s {s0:.1f}–{s1:.1f} м' + (' (носовая створка)' if visor else ''), s0, s1, a0, a1, m, parent=root, explode=v, gap=0.01, ns=ns, nt=nt)
            if nm in ('верх левая', 'верх правая'):
                sg = 1 if nm == 'верх левая' else -1
                # синяя полоса
                ss0, ss1 = max(s0, 5.4), min(s1, 63.0)
                if ss1 > ss0 + 0.05: stripe(ss0, ss1, sg, pn)
                for s in WINS:
                    if s0 + 0.2 < s < s1 - 0.2:
                        th = th_at(s, ZWIN, sg)
                        c = np.array(B.pt(s, th)); nrm = c - np.array([-s, 0, B.sec(s)[2]]); nrm[0] = 0
                        disc_win('Иллюминатор верхней палубы', c, nrm, 0.17, WIN, pn, flip=sg < 0)
            if nm == 'верх (кабина)':
                for a0_, a1_ in ((-0.36, -0.2), (-0.18, -0.015), (0.015, 0.18), (0.2, 0.36)):
                    B.patch('Лобовое стекло', 5.2, 5.95, PI / 2 + a0_, PI / 2 + a1_, GLASS, parent=pn, inset=-0.02, ns=4, nt=4)
                for sg_ in (1, -1):
                    for b0_, b1_ in ((6.0, 6.6), (6.65, 7.3)):
                        B.patch('Боковое стекло кабины', b0_, b1_, *sorted((PI / 2 - sg_ * 0.41, PI / 2 - sg_ * 0.63)), GLASS, parent=pn, inset=-0.02, ns=4, nt=4)
            if nm == 'низ левая' and s0 < 12.0 < s1:
                ta = th_at(11.4, 3.1, 1); tb = th_at(11.4, 5.0, 1)
                B.patch('Входная дверь экипажа', 11.4, 12.4, 2 * PI + ta, 2 * PI + tb, DOOR, parent=pn, inset=-0.012, ns=4, nt=5)
for root in (g_skin, g_cut):
    for sg in (1, -1):
        if root is g_cut and sg > 0: continue
        B.patch('Сдвижная форточка кабины', 7.9, 8.6, *sorted((PI / 2 - sg * 0.45, PI / 2 - sg * 0.66)), GLASS, parent=root, inset=-0.02, ns=4, nt=4, explode=(0, sg * 1.0, 0.8))
# надписи «Аэрофлот»
def wrap_text(name, body, size, sc, zc, side, material, parent):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 3
    ob = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    V = []
    for vv in me.vertices:
        x, yy = vv.co.x, vv.co.y
        s = sc + x * side; z = zc + yy
        t = th_at(s, z, side); q = np.array(B.pt(s, t)); n = q - np.array([-s, 0, B.sec(s)[2]]); n[0] = 0; n /= np.linalg.norm(n)
        V.append(tuple(q + n * 0.02))
    Fc = [tuple(p.vertices) if side > 0 else tuple(p.vertices)[::-1] for p in me.polygons]
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me)
    return mesh(name, V, Fc, material, parent=parent, smooth=False)
g_lbl = {}
for root in (g_skin, g_cut):
    for sg in (1, -1):
        if root is g_cut and sg > 0: continue
        gl = group('Надписи', (0, sg * 1.6, 0.8), root)
        wrap_text('Надпись «Аэрофлот»', 'АЭРОФЛОТ', 1.2, 15.6, 6.75, sg, BLUE, gl)
        wrap_text('Надпись «Ан-124»', 'АН-124', 0.6, 4.6, 6.3, sg, BLUE, gl)
        wrap_text('Бортовой номер СССР-82007', 'СССР-82007', 0.8, 52.6, 8.55, sg, BLKP, gl)
        wrap_text('Надпись «Руслан»', 'РУСЛАН', 0.5, 9.4, 6.95, sg, BLUE, gl)
# обтекатели основных опор по бортам
FAIR = [(24.0, 0.3, 0.6, 3.3), (25.6, 1.3, 2.4, 3.05), (27.6, 1.85, 3.2, 2.95), (29.4, 2.0, 3.4, 2.95), (37.2, 2.0, 3.4, 2.95), (39.6, 1.75, 3.0, 3.0), (41.8, 1.1, 2.0, 3.2), (43.4, 0.3, 0.6, 3.4)]
for side in (1, -1):
    Bf = Body(FAIR, p=2.4)
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and side > 0: continue
        for (a0, a1, tag) in ((-PI + 0.15, -PI / 2, 'низ внутр.'), (-PI / 2, 0.0, 'низ'), (0.0, PI / 2, 'верх')):
            th0, th1 = (a0, a1) if side > 0 else (PI - a1, PI - a0)
            pf = Bf.patch(f'Обтекатель шасси, {"левый" if side > 0 else "правый"}, {tag}', 24.0, 43.4, th0, th1, GREY[2], parent=root, ns=24, nt=10,
                          explode=(0, side * 2.2, 0.6 if tag == 'верх' else -0.8))
            pf.location.y += side * 3.42
# зализ центроплана над фюзеляжем
FAIRW = [(17.0, 5.6, 1.6, 9.0), (19.5, 7.3, 2.5, 8.8), (22.0, 7.95, 2.9, 8.62), (31.0, 7.95, 2.85, 8.62), (35.0, 7.6, 2.5, 8.7), (39.0, 6.2, 1.9, 8.9), (41.5, 4.4, 1.5, 9.05)]
Bw = Body(FAIRW, p=2.6)
for root, cut in ((g_skin, False), (g_cut, True)):
    for nm, a0, a1 in (('левая', 0.0, PI / 2), ('правая', PI / 2, PI)):
        if cut and nm == 'левая': continue
        Bw.patch(f'Зализ центроплана, {nm} половина', 17.0, 41.5, a0 - (0.55 if nm == 'левая' else 0), a1 + (0.55 if nm == 'правая' else 0), WHITE[0], parent=root, ns=34, nt=14,
                 explode=(0, 0.8 if nm == 'левая' else -0.8, 2.2))

def wing_skin(S, title, spans, x1s, mats, ex_out, cut_faces, tip=None, x1u=None):
    out = []
    for i, (u0, u1, x0) in enumerate(spans):
        for face in (1, -1):
            fn = ('левая' if face > 0 else 'правая') if S.v else ('верхняя' if face > 0 else 'нижняя')
            if S.v: ex = np.array([0, face * 1.2, 0.5])
            else: ex = S.normal((u0 + u1) / 2, 0.4, face) * 1.2 + np.array([0, S.side * ex_out, 0])
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and face in cut_faces: continue
                nu = max(3, int((u1 - u0) / 0.55) + 2)
                p = S.patch(f'{title}, {fn} панель {i+1}', u0, u1, x0, (x1u or x1s)[i] if face > 0 else x1s[i], face, mats[(i + (face > 0)) % len(mats)], nu=nu, nx=20, parent=root, explode=ex, gap=0.006)
                if tip is not None and i == len(spans) - 1 and tip > u1:
                    S.patch(f'{title}, законцовка', u1 - 0.006, tip, 0.0, 0.985, face, mats[0], nx=16, nu=4, parent=p)
                out.append((p, face, cut))
    return out
for side in (1, -1):
    W = WS[side]; nmS = 'левая' if side > 0 else 'правая'
    sp = [(0.0, 4.6, 0.0), (4.6, 10.0, XS), (10.0, 17.6, XS), (17.6, 25.4, XS), (25.4, 35.6, XS)]
    outs = wing_skin(W, f'Обшивка крыла: {nmS} сторона', sp, [0.995, XH, XH, XH, XH], WINGP, 4.5, cut_faces=((1,) if side > 0 else ()), tip=36.65,
                     x1u=[0.995, XSP, XSP, XSP, XH])
    # передняя кромка у корня и между предкрылками закрыта обшивкой
    for root, cut in ((g_skin, False), (g_cut, True)):
        for a0, a1 in ((4.6, SLATS[0][0]), (SLATS[0][1], SLATS[1][0]), (SLATS[1][1], SLATS[2][0])):
            for face in (1, -1):
                if cut and side > 0 and face > 0: continue
                W.patch('Носок крыла', a0, a1, 0.0, XS + 0.002, face, WINGP[0], nu=3, nx=8, parent=root, explode=(2.0, side * 4.5, 0))
wing_skin(F, 'Обшивка киля', [(9.4, 13.0, 0.0), (13.0, 17.0, 0.0), (17.0, 20.4, 0.0)], [0.72, 0.72, 0.72], WHITE, 0, cut_faces=(1,), tip=20.78)
# флаг на киле
for root in (g_skin, g_cut):
    for face in (1, -1):
        if root is g_cut and face > 0: continue
        fl_ = F.patch('Флаг СССР', 16.2, 19.0, 0.18, 0.62, face, RED, nu=3, nx=6, parent=root, inset=-0.03, explode=(0, face * 1.4, 0.6))
        c = np.array(F.pt(18.35, 0.24, face)); c[1] += face * 0.04
        star('Звезда флага', c, (0, face, 0), (0, 0, 1), 0.28, YEL, parent=fl_, lift=0.0)
for side in (1, -1):
    wing_skin(TS[side], f'Обшивка стабилизатора: {"левая" if side > 0 else "правая"} половина', [(0.8, 7.45, 0.0), (7.45, 12.6, 0.0)], [0.70, 0.70], WINGP, 2.0,
              cut_faces=((1,) if side > 0 else ()), tip=13.2)
# мотогондолы
for side, i, y, z, s0 in NAC:
    ax = (y, z)
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and side > 0: continue
        ex = lambda dx, dz=0.0: (dx, side * 2.0, dz)
        o = revolve('Обечайка воздухозаборника', [(s0 + 0.35, 1.22), (s0 + 0.05, 1.27), (s0, 1.34), (s0 + 0.12, 1.43), (s0 + 0.6, 1.50)], ax, METAL[0], seg=40, parent=root, explode=ex(2.0), n=11)
        o = revolve('Капот вентилятора', [(s0 + 0.6, 1.50), (s0 + 1.8, 1.53), (s0 + 2.95, 1.50)], ax, WHITE[0], seg=40, parent=root, explode=ex(0.5, 1.5), n=7)
        revolve('Створки капота, замки', [(s0 + 1.78, 1.535), (s0 + 1.82, 1.535)], ax, STL, seg=40, parent=o)
        revolve('Подвижный капот реверса', [(s0 + 2.95, 1.50), (s0 + 3.5, 1.48), (s0 + 4.0, 1.42), (s0 + 4.6, 1.32)], ax, WHITE[1], seg=40, parent=root, explode=ex(-1.2, 0.6), n=8)
        q = revolve('Срез сопла наружного контура', [(s0 + 4.2, 1.27), (s0 + 4.6, 1.27)], ax, STL, seg=40, parent=root, explode=ex(-1.2, 0.6))
        revolve('Капот газогенератора', [(s0 + 4.5, 0.93), (s0 + 5.4, 0.86), (s0 + 6.4, 0.66)], ax, METAL[1], seg=32, parent=root, explode=ex(-1.0, -1.0), n=8)
        revolve('Сопло и конус', [(s0 + 6.4, 0.62), (s0 + 6.8, 0.40), (s0 + 7.2, 0.05)], ax, HOT, seg=28, parent=root, explode=ex(-2.0), cap1=True, n=8)

HS.append(('Окраска «Аэрофлота»', B.pt(27.0, math.radians(18)), 'Окраска «Аэрофлота» 1980-х: белый верх, серый низ, синяя полоса, надписи «Аэрофлот», «Ан-124» и «Руслан», бортовой номер СССР-82007 и флаг на киле. В режиме «Разрез» сняты левый борт фюзеляжа, верх левой половины крыла и левые мотогондолы.'))

finish(OUT, 'an-124', HS, set(), 'an-124')
