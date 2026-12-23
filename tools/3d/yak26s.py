# Як-26: сверхзвуковой фронтовой бомбардировщик ОКБ А. С. Яковлева (1956), развитие Як-25.
# Два ТРД РД-9АК с форсажными камерами в гондолах под крылом, носовая кабина штурмана с бортовыми окнами
# и нижним окном оптического прицела, кабина лётчика, бомбоотсек, кормовая установка с пушкой АМ-23,
# велосипедное шасси с подкрыльевыми опорами. Конструктивная модель со съёмной обшивкой.
# Обводы сняты с чертежа трёх видов сайта img/yak-26-3v.svg (масштаб 50,7 px/м по размаху 11,72 м):
# длина по чертежу ≈17,8 м со стабилизатором и штангой ПВД (корпус ≈16,7 м). Чертёж контурный, точки сняты по линиям.
# 23.12: остеклённый нос штурмана удлинён на 0,65 м и передние части гондол на 0,55 м по чертежам Як-26 из «Форсажа»
# (СГАУ, «5.9. Внешние формы — Як-26» и «5.8. Крыло самолёта Як-26»); s < 0 — новая часть носа.
# s отсчитывается от конца носовой штанги ПВД исходной модели. Расстановка шпангоутов и агрегатов учебная.
# Запуск: python3 yak26s.py -- <папка вывода>
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from jetlib import reset, mat, spline
from structlib import *

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/yak26s'
os.makedirs(OUT, exist_ok=True)
reset()

SKIN = [mat('Обшивка', (0.77, 0.78, 0.79), 0.82, 0.30), mat('Обшивка, лист 2', (0.71, 0.72, 0.74), 0.82, 0.34),
        mat('Обшивка, лист 3', (0.81, 0.81, 0.80), 0.8, 0.28)]
DOOR = mat('Лючки', (0.66, 0.67, 0.69), 0.75, 0.42)
FR = mat('Силовой набор (грунт)', (0.46, 0.52, 0.40), 0.15, 0.6)
STL = mat('Сталь', (0.42, 0.43, 0.45), 0.9, 0.35)
DARK = mat('Канал воздухозаборника', (0.10, 0.10, 0.11), 0.2, 0.7)
ENG = mat('Двигатель', (0.36, 0.35, 0.33), 0.85, 0.42)
BLADE = mat('Лопатки компрессора', (0.66, 0.66, 0.68), 0.9, 0.3)
HOT = mat('Форсажная камера', (0.47, 0.38, 0.30), 0.8, 0.45)
PIPE = mat('Трубопроводы', (0.62, 0.44, 0.26), 0.85, 0.4)
CAB = mat('Кабина', (0.30, 0.36, 0.34), 0.1, 0.65)
BLK = mat('Приборная доска', (0.06, 0.06, 0.07), 0.1, 0.5)
DIAL = mat('Шкала прибора', (0.85, 0.85, 0.80), 0.0, 0.4)
GL = mat('Остекление', (0.55, 0.68, 0.75), 0.0, 0.05, 0.28)
TYRE = mat('Шина', (0.05, 0.05, 0.05), 0.0, 0.85)
HUB = mat('Колёсный диск', (0.32, 0.40, 0.30), 0.4, 0.5)
GEAR = mat('Стойки шасси', (0.62, 0.63, 0.65), 0.9, 0.28)
CHROME = mat('Шток амортизатора', (0.85, 0.86, 0.88), 1.0, 0.12)
TANK = mat('Топливный бак', (0.45, 0.33, 0.20), 0.0, 0.8)
EQ = mat('Оборудование', (0.25, 0.28, 0.27), 0.3, 0.55)
BOMB = mat('Бомба', (0.22, 0.27, 0.17), 0.35, 0.5)
GUN = mat('Пушки', (0.13, 0.13, 0.14), 0.85, 0.45)
AMMO = mat('Патронные ящики', (0.34, 0.39, 0.29), 0.2, 0.6)
RED = mat('Звезда', (0.70, 0.05, 0.04), 0.0, 0.5)
WHT = mat('Белая окантовка', (0.92, 0.92, 0.90), 0.0, 0.5)
YEL = mat('Ручки катапультирования', (0.85, 0.62, 0.08), 0.0, 0.5)
SEAT = mat('Кресло', (0.22, 0.24, 0.22), 0.3, 0.6)
CUSH = mat('Подушка кресла', (0.30, 0.22, 0.14), 0.0, 0.8)
NAVR = mat('Аэронавигационный огонь, красный', (0.8, 0.05, 0.05), 0.0, 0.2, 0.8)
NAVG = mat('Аэронавигационный огонь, зелёный', (0.05, 0.7, 0.2), 0.0, 0.2, 0.8)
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

def tube(name, pts, r, material, seg=10, parent=None, closed=False, explode=None, n=None):
    """Труба по ломаной/сплайну."""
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
    """Часть поверхности вращения (угол a: 0 — +Y, 90° — вверх): корпус с вырезом."""
    P = spline(profile, n or max(len(profile) * 6, 12)) if len(profile) > 2 else np.array(profile, float)
    As = np.linspace(a0, a1, seg); V = []
    for s, r in P:
        y, z = axf(s) if callable(axf) else axf
        for a in As: V.append((-s, y + r * math.cos(a), z + r * math.sin(a)))
    return mesh(name, V, grid_faces(len(P), seg), material, parent, explode=explode)

def blades(name, s, axf, r0, r1, n, chord, stagger, material, parent=None, thick=0.005, phase=0.0):
    """Венец лопаток: n тонких пластин от r0 до r1."""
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
    star(name + ' (окантовка)', c, n, up, R * 1.17, WHT, parent=parent, lift=0.005)
    star(name, c, n, up, R, RED, parent=parent, lift=0.009)

def ring_pts(c, ax_y, ax_z, r, s, n=24):
    return [(-s, ax_y + r * math.cos(a), ax_z + r * math.sin(a)) for a in np.linspace(0, 2 * PI, n, endpoint=False)]

# ---------------------------------------------------------------- фюзеляж (s, ширина, верх, низ)
RAW = [(-0.43, 0.10, 2.07, 1.99), (-0.04, 0.45, 2.25, 1.86), (0.64, 0.71, 2.39, 1.74), (1.33, 0.97, 2.53, 1.63), (2.0, 1.14, 2.62, 1.50),
       (2.5, 1.26, 2.69, 1.41), (3.0, 1.38, 2.75, 1.36), (3.5, 1.43, 2.79, 1.32), (4.5, 1.50, 2.85, 1.29), (6.0, 1.52, 2.92, 1.28),
       (11.0, 1.52, 2.94, 1.28), (12.0, 1.46, 2.94, 1.29), (13.0, 1.36, 2.91, 1.33), (14.0, 1.18, 2.85, 1.43), (15.0, 0.98, 2.74, 1.60),
       (15.6, 0.80, 2.63, 1.75), (16.0, 0.64, 2.52, 1.88), (16.3, 0.50, 2.44, 1.97)]
B = Body([(s, w, t - b, (t + b) / 2) for s, w, t, b in RAW], p=2.2, n=500)
TAIL_END = 16.3
NOSE = 1.95                      # конец носовой кабины штурмана
COCK = (3.6, 6.3); CAB_TH = (math.radians(60), math.radians(120)); SPLIT = 12.6
BAY = (7.0, 10.6)                # бомбоотсек
FR_S = [round(x, 2) for x in np.arange(2.0, 16.2, 0.42)]
STRONG = {s for s in FR_S if any(abs(s - a) < 0.21 for a in (NOSE, COCK[0], COCK[1], 5.5, 7.0, 9.3, 10.6, SPLIT, 14.4))}
g_fus = group('01 • Фюзеляж: носовая и средняя часть', (0.6, 0, 0.3))
g_tail = group('02 • Хвостовая часть фюзеляжа', (-2.2, 0, 0.1))
f1 = group('Шпангоуты носовой и средней части', (0, 0, 0.3), g_fus); f2 = group('Стрингеры и лонжероны фюзеляжа', (0, 0, -0.25), g_fus)
f3 = group('Шпангоуты хвостовой части', (0, 0, 0.25), g_tail); f4 = group('Стрингеры хвостовой части', (0, 0, -0.25), g_tail)
BAY_TH = (math.radians(235), math.radians(305))
NGW = (3.85, 5.1); MGW = (11.2, 12.7)        # ниши передней и основной опор
for i, s in enumerate(FR_S):
    par = f3 if s > SPLIT else f1
    d = 0.09 if s in STRONG else 0.045
    if COCK[0] < s < COCK[1]:
        B.ring(f'Шпангоут {i+1}', s, d, 0.025, FR, th0=CAB_TH[1], th1=CAB_TH[0] + 2 * PI, seg=48, parent=par)
    elif BAY[0] < s < BAY[1]:
        B.ring(f'Шпангоут {i+1}', s, d, 0.025, FR, th0=BAY_TH[1], th1=BAY_TH[0] + 2 * PI, seg=48, parent=par)
    else:
        B.ring(f'Шпангоут {i+1}' + (' усиленный' if s in STRONG else ''), s, d, 0.03 if s in STRONG else 0.02, FR, seg=48, parent=par)
for k, s in enumerate((0.64, 1.02, 1.40, 1.78)):
    B.ring('Шпангоут носовой части', s, 0.04, 0.03, FR, seg=40, parent=f1)
for k in range(20):
    th = 2 * PI * k / 20 + PI / 20
    segs = [(NOSE, SPLIT - 0.02)]
    if CAB_TH[0] - 0.05 < th < CAB_TH[1] + 0.05: segs = [(NOSE, COCK[0]), (COCK[1], SPLIT - 0.02)]
    if BAY_TH[0] - 0.05 < th < BAY_TH[1] + 0.05: segs = [(NOSE, BAY[0]), (BAY[1], SPLIT - 0.02)]
    for a, b in segs: B.stringer('Стрингер', th, a, b, FR, parent=f2)
    B.stringer('Стрингер', th, SPLIT + 0.08, TAIL_END - 0.08, FR, parent=f4, h=0.03)
for th in (math.radians(25), math.radians(155), math.radians(215), math.radians(325)):
    B.stringer('Лонжерон фюзеляжа', th, 2.2, SPLIT - 0.05, STL, h=0.06, b=0.04, parent=f2)
# продольные балки по краям ниш шасси
for s0, s1 in (NGW, MGW):
    for th in (math.radians(258), math.radians(282)):
        B.stringer('Балка ниши шасси', th, s0 - 0.3, s1 + 0.3, STL, h=0.07, b=0.035, parent=f2 if s1 < SPLIT else f4)
HS.append(('Фюзеляж', B.pt(9.6, math.radians(50)), 'Фюзеляж-полумонокок: шпангоуты, стрингеры, лонжероны и работающая обшивка. Снизу в средней части вырез бомбоотсека, его края усилены лонжеронами.'))

# ---------------------------------------------------------------- бомбоотсек, баки
g_bay = group('09 • Бомбоотсек и топливные баки', (0, 0, -1.2))
YW = 0.455; zb0 = 1.43; zb1 = 2.05
for sg, nm in ((1, 'левая'), (-1, 'правая')):
    gw = group(f'Стенка бомбоотсека {nm}', (0, sg * 0.15, 0), g_bay)
    for zz in (zb0 + 0.03, zb1 - 0.03):
        box('Пояс стенки бомбоотсека', (-(BAY[0] + BAY[1]) / 2, sg * YW, zz), (BAY[1] - BAY[0], 0.03, 0.06), FR, parent=gw)
    boxes('Стойки стенки бомбоотсека', [((-s, sg * YW, (zb0 + zb1) / 2), (0.05, 0.03, zb1 - zb0)) for s in np.linspace(BAY[0] + 0.03, BAY[1] - 0.03, 7)], FR, parent=gw)
    plate('Лист стенки бомбоотсека', [(-BAY[0], sg * (YW + 0.018), zb0 + 0.06), (-BAY[1], sg * (YW + 0.018), zb0 + 0.06), (-BAY[1], sg * (YW + 0.018), zb1 - 0.06),
                                      (-BAY[0], sg * (YW + 0.018), zb1 - 0.06)], 0.006, CAB, normal=(0, 1, 0), parent=gw)
    # балочный держатель: балка, замок, упоры
    gh = group(f'Балочный держатель {nm}', (0, sg * 0.1, 0.15), g_bay)
    box('Балка держателя', (-(BAY[0] + BAY[1]) / 2, sg * 0.24, 2.0), (3.2, 0.07, 0.09), STL, parent=gh)
    boxes('Кронштейны держателя', [((-s, sg * 0.24, 2.04), (0.08, 0.12, 0.05)) for s in (7.2, 8.0, 8.85, 9.7, 10.4)], STL, parent=gh)
    for s in (8.05, 9.05):
        box('Замок держателя', (-s, sg * 0.24, 1.935), (0.16, 0.09, 0.05), STL, parent=gh)
    for s in (7.75, 9.35):
        for dy in (-0.11, 0.11):
            cyl('Упор бомбы', (-s, sg * 0.24 + dy * 0.6, 1.955), (-s, sg * 0.24 + dy, 1.86), 0.012, STL, seg=8, parent=gh)
            box('Пята упора', (-s, sg * 0.24 + dy, 1.855), (0.05, 0.03, 0.015), STL, parent=gh)
    # цилиндр привода створки
    for s in (7.6, 10.0):
        cyl('Цилиндр привода створки', (-s, sg * 0.40, 1.98), (-s, sg * 0.48, 1.5), 0.022, STL, seg=10, parent=g_bay)
plate('Потолок бомбоотсека', [(-BAY[0], YW, zb1 + 0.01), (-BAY[1], YW, zb1 + 0.01), (-BAY[1], -YW, zb1 + 0.01), (-BAY[0], -YW, zb1 + 0.01)], 0.02, FR, parent=g_bay)
for s in (BAY[0] + 0.02, BAY[1] - 0.02):
    plate('Торцевая стенка бомбоотсека', [(-s, YW, zb0), (-s, -YW, zb0), (-s, -YW, zb1), (-s, YW, zb1)], 0.02, FR, normal=(1, 0, 0), parent=g_bay)
gb = group('Бомбы ФАБ-500', (0, 0, -0.6), g_bay)
for sg in (1, -1):
    sc = 8.45; zc = 1.74; yc = sg * 0.24
    revolve('ФАБ-500', [(sc - 0.95, 0.01), (sc - 0.85, 0.12), (sc - 0.55, 0.2), (sc + 0.3, 0.2), (sc + 0.75, 0.1), (sc + 1.0, 0.06)], (yc, zc), BOMB, seg=24, parent=gb, cap1=True)
    revolve('Взрыватель', [(sc - 1.02, 0.0), (sc - 1.0, 0.025), (sc - 0.94, 0.03)], (yc, zc), STL, seg=12, parent=gb, cap0=True)
    revolve('Поясок бомбы', [(sc - 0.42, 0.203), (sc - 0.36, 0.203)], (yc, zc), STL, seg=24, parent=gb)
    for s in (sc - 0.4, sc + 0.6):
        box('Ушко подвески', (-s, yc, zc + 0.21), (0.05, 0.02, 0.05), STL, parent=gb)
    for k in range(4):
        a = PI / 4 + k * PI / 2; dy, dz = math.cos(a), math.sin(a)
        plate('Стабилизатор бомбы', [(-(sc + 0.7), yc + 0.06 * dy, zc + 0.06 * dz), (-(sc + 1.15), yc + 0.07 * dy, zc + 0.07 * dz),
                                     (-(sc + 1.15), yc + 0.19 * dy, zc + 0.19 * dz), (-(sc + 0.85), yc + 0.19 * dy, zc + 0.19 * dz)], 0.01, BOMB,
              normal=(0, -dz, dy), parent=gb)
    tube('Кольцо стабилизатора', [(-(sc + 1.0), yc + 0.17 * math.cos(a), zc + 0.17 * math.sin(a)) for a in np.linspace(0, 2 * PI, 24, endpoint=False)], 0.012, BOMB, seg=6, parent=gb, closed=True)
TANKS = ((6.5, 9.2, 2.66, 0.36), (10.8, 12.4, 2.25, 1.1), (12.6, 13.9, 2.25, 0.95))
for k, (s0, s1, zc, h) in enumerate(TANKS):
    w = B.sec((s0 + s1) / 2)[0] - 0.4
    Bt = Body([(s0, w, h, zc), (s1, w, h, zc)], p=2.4)
    gtk = group(f'Фюзеляжный топливный бак {k+1}', (0, 0, 0.3 if k == 0 else 0.0), g_bay)
    Bt.patch(f'Фюзеляжный топливный бак {k+1}', s0, s1, 0, 2 * PI, TANK, ns=6, nt=28, parent=gtk)
    for s in np.linspace(s0 + 0.2, s1 - 0.2, 3 if s1 - s0 > 2 else 2):
        Bt.ring('Лента крепления бака', float(s), -0.012, 0.04, STL, seg=28, parent=gtk)
    cyl('Горловина бака', (-(s0 + 0.4), 0.15, zc + h / 2 - 0.02), (-(s0 + 0.4), 0.15, zc + h / 2 + 0.06), 0.05, STL, seg=12, parent=gtk)
    tube('Топливопровод', [(-(s0 + s1) / 2, 0, zc - h / 2 + 0.01), (-(s0 + s1) / 2 + 0.2, 0.25, zc - h / 2 - 0.05), (-(s0 + s1) / 2 + 0.3, 0.55, 2.25)],
         0.018, PIPE, seg=8, parent=gtk, n=12)
box('Блоки оборудования', (-14.25, 0, 2.25), (0.7, 0.5, 0.45), EQ, parent=g_bay)
boxes('Блоки радиостанций', [((-13.95, 0.28, 2.0), (0.25, 0.2, 0.3)), ((-14.55, -0.26, 2.05), (0.3, 0.22, 0.32))], BLK, parent=g_bay)
HS.append(('Бомбоотсек', (-8.8, 0.0, 1.1), 'Внутренний бомбоотсек под крылом закрывается двумя створками, на модели они открыты. Нормальная бомбовая нагрузка 1200 кг, в перегрузочном варианте — 2000 кг; показаны две ФАБ-500 на балочных держателях.'))
HS.append(('Топливные баки', B.pt(11.6, PI / 2), 'Фюзеляжные топливные баки стоят над бомбоотсеком и за ним, освобождённый от двигателей объём фюзеляжа отдан под топливо и бомбы.'))

# ---------------------------------------------------------------- кабины
def half_w(s, z, inset=0.03):
    """Полуширина внутреннего контура сечения на высоте z (нижняя половина)."""
    lo, hi = 1.5 * PI, 2 * PI
    for _ in range(40):
        m = (lo + hi) / 2
        if B.pt(s, m, inset)[2] < z: lo = m
        else: hi = m
    return B.pt(s, lo, inset)[1]

def ej_seat(name, sc, zs, parent):
    """Катапультное кресло: направляющие, стреляющий механизм, чашка, спинка, заголовник, подлокотники с ручками."""
    g = group(name, (0, 0, 0.8), parent)
    for sg in (1, -1):
        cyl('Направляющая катапульты', (-sc - 0.30, sg * 0.13, zs + 0.02), (-sc - 0.42, sg * 0.13, zs + 1.08), 0.018, STL, seg=8, parent=g)
        box('Ролик каретки', (-sc - 0.36, sg * 0.13, zs + 0.55), (0.05, 0.05, 0.08), STL, parent=g)
        box('Подлокотник', (-sc + 0.0, sg * 0.235, zs + 0.43), (0.36, 0.05, 0.035), SEAT, parent=g)
        cyl('Стойка подлокотника', (-sc + 0.12, sg * 0.235, zs + 0.27), (-sc + 0.12, sg * 0.235, zs + 0.42), 0.012, STL, seg=6, parent=g)
        cyl('Рукоятка катапультирования', (-sc + 0.14, sg * 0.235, zs + 0.45), (-sc + 0.20, sg * 0.235, zs + 0.50), 0.016, YEL, seg=8, parent=g)
        plate('Подножка', [(-sc + 0.28, sg * 0.08, zs + 0.06), (-sc + 0.28, sg * 0.2, zs + 0.06), (-sc + 0.40, sg * 0.2, zs + 0.10), (-sc + 0.40, sg * 0.08, zs + 0.10)], 0.012, STL,
              normal=(-0.3, 0, 1), parent=g)
        cyl('Ограничитель ног', (-sc + 0.25, sg * 0.2, zs + 0.06), (-sc + 0.33, sg * 0.2, zs + 0.32), 0.012, STL, seg=6, parent=g)
        plate('Плечевой ремень', [(-sc - 0.30, sg * 0.12, zs + 0.84), (-sc - 0.14, sg * 0.10, zs + 0.60), (-sc - 0.12, sg * 0.07, zs + 0.60), (-sc - 0.28, sg * 0.09, zs + 0.84)],
              0.006, CUSH, normal=(0.6, 0, 0.8), parent=g)
    cyl('Стреляющий механизм', (-sc - 0.36, 0, zs + 0.05), (-sc - 0.47, 0, zs + 1.0), 0.045, STL, seg=12, parent=g)
    box('Рама кресла', (-sc, 0, zs + 0.11), (0.40, 0.40, 0.12), STL, parent=g)
    boxes('Чашка сиденья', [((-sc, 0, zs + 0.18), (0.44, 0.46, 0.025)), ((-sc, 0.225, zs + 0.28), (0.44, 0.02, 0.2)), ((-sc, -0.225, zs + 0.28), (0.44, 0.02, 0.2)),
                            ((-sc + 0.22, 0, zs + 0.24), (0.02, 0.46, 0.1))], SEAT, parent=g)
    box('Парашют (сиденье)', (-sc, 0, zs + 0.255), (0.40, 0.40, 0.11), CUSH, parent=g)
    plate('Спинка', [(-sc - 0.22, 0.23, zs + 0.22), (-sc - 0.33, 0.23, zs + 0.90), (-sc - 0.33, -0.23, zs + 0.90), (-sc - 0.22, -0.23, zs + 0.22)], 0.04, SEAT, normal=(1, 0, 0.16), parent=g)
    plate('Подушка спинки', [(-sc - 0.19, 0.19, zs + 0.30), (-sc - 0.28, 0.19, zs + 0.84), (-sc - 0.28, -0.19, zs + 0.84), (-sc - 0.19, -0.19, zs + 0.30)], 0.04, CUSH, normal=(1, 0, 0.16), parent=g)
    box('Заголовник', (-sc - 0.35, 0, zs + 0.98), (0.10, 0.30, 0.17), SEAT, parent=g)
    box('Подголовник', (-sc - 0.29, 0, zs + 0.97), (0.04, 0.2, 0.11), CUSH, parent=g)
    tube('Шторка-рукоятка катапультирования', [(-sc - 0.36, 0.11, zs + 1.06), (-sc - 0.28, 0.11, zs + 1.10), (-sc - 0.28, -0.11, zs + 1.10), (-sc - 0.36, -0.11, zs + 1.06)],
         0.012, YEL, seg=6, parent=g)
    return g

def panel(name, s, y0, y1, z0, z1, dials, parent, tilt=0.12):
    gp = group(name, (0.15, 0, 0), parent)
    plate(name, [(-s, y0, z0), (-s, y1, z0), (-s, y1, z1), (-s, y0, z1)], 0.025, BLK, normal=(1, 0, tilt), parent=gp)
    for yy, zz, r in dials:
        cyl('Ободок прибора', (-s - 0.016, yy, zz), (-s - 0.026, yy, zz), r + 0.006, STL, seg=18, parent=gp)
        cyl('Прибор', (-s - 0.027, yy, zz), (-s - 0.029, yy, zz), r, DIAL, seg=18, parent=gp)
    return gp

g_cab = group('03 • Кабины штурмана и лётчика', (0.4, 0, 1.4))
# --- штурман
gn_ = group('Кабина штурмана', (0.5, 0, 0), g_cab)
zn = 1.62
fl = [(1.9, half_w(1.9, zn)), (2.6, half_w(2.6, zn)), (3.3, half_w(3.3, zn))]
plate('Пол кабины штурмана', [(-s, y, zn) for s, y in fl] + [(-s, -y, zn) for s, y in fl[::-1]], 0.02, CAB, parent=gn_)
gs_ = group('Оптический прицел ОПБ-11П', (0.3, 0, 0.2), gn_)
cyl('Объектив прицела', (-1.46, 0, 1.70), (-1.46, 0, 1.78), 0.08, BLK, seg=20, parent=gs_)
cyl('Корпус прицела', (-1.46, 0, 1.78), (-1.48, 0, 2.06), 0.065, EQ, seg=18, parent=gs_)
box('Счётно-решающий блок прицела', (-1.6, 0, 2.08), (0.24, 0.2, 0.16), EQ, parent=gs_)
cyl('Окуляр прицела', (-1.70, 0, 2.11), (-1.86, 0, 2.13), 0.028, BLK, seg=12, parent=gs_)
cyl('Наглазник', (-1.86, 0, 2.13), (-1.9, 0, 2.135), 0.036, CUSH, seg=12, parent=gs_)
for sg in (1, -1):
    cyl('Рукоятка прицела', (-1.6, sg * 0.10, 2.06), (-1.66, sg * 0.18, 2.02), 0.014, BLK, seg=8, parent=gs_)
    cyl('Кронштейн прицела', (-1.5, sg * 0.05, 1.86), (-1.62, sg * half_w(1.62, 1.86), 1.86), 0.015, STL, seg=8, parent=gs_)
yl = half_w(2.3, 2.05, 0.08)
panel('Приборная доска штурмана', 2.0, 0.12, yl, 1.95, 2.24, [(0.22, 2.16, 0.035), (0.32, 2.16, 0.035), (0.22, 2.04, 0.03), (0.32, 2.04, 0.03)], gn_, tilt=0.0)
plate('Навигационный щиток', [(-2.15, yl, 1.75), (-2.85, yl, 1.75), (-2.85, yl - 0.02, 2.1), (-2.15, yl - 0.02, 2.1)], 0.02, BLK, normal=(0, 1, 0), parent=gn_)
for k, (s, z) in enumerate(((2.3, 1.98), (2.5, 1.98), (2.7, 1.98), (2.4, 1.86), (2.6, 1.86))):
    cyl('Прибор', (-s, yl - 0.03, z), (-s, yl - 0.035, z), 0.035, DIAL, seg=16, parent=gn_)
yr = half_w(2.5, 1.85, 0.08)
box('Пульт штурмана', (-2.5, -yr + 0.08, 1.82), (0.9, 0.16, 0.06), EQ, parent=gn_)
boxes('Щитки пульта штурмана', [((-2.15 - 0.14 * k, -yr + 0.08, 1.86), (0.06, 0.06, 0.03)) for k in range(6)], BLK, parent=gn_)
box('Радиокомпас АРК-5', (-3.0, -yr + 0.12, 2.0), (0.3, 0.2, 0.2), EQ, parent=gn_)
ej_seat('Катапультное кресло штурмана', 2.6, zn, gn_)
B.ring('Перегородка кабины штурмана', 3.32, 0.03, 0.03, CAB, seg=48, parent=gn_, solid_inner=True)
# --- лётчик
gp_ = group('Кабина лётчика', (0.2, 0, 0.3), g_cab)
zf = 1.95
fl = [(3.6, half_w(3.6, zf)), (4.8, half_w(4.8, zf)), (6.2, half_w(6.2, zf))]
plate('Пол кабины лётчика', [(-s, y, zf) for s, y in fl] + [(-s, -y, zf) for s, y in fl[::-1]], 0.02, CAB, parent=gp_)
B.ring('Задняя перегородка кабины', 6.25, 0.03, 0.03, CAB, seg=48, parent=gp_, solid_inner=True)
DP = [(yy, zz, r) for yy, zz, r in [(-0.20, 2.68, 0.04), (-0.10, 2.70, 0.042), (0.0, 2.71, 0.045), (0.10, 2.70, 0.042), (0.20, 2.68, 0.04),
                                     (-0.22, 2.57, 0.035), (-0.11, 2.58, 0.04), (0.0, 2.58, 0.04), (0.11, 2.58, 0.04), (0.22, 2.57, 0.035),
                                     (-0.08, 2.47, 0.03), (0.08, 2.47, 0.03), (-0.2, 2.47, 0.028), (0.2, 2.47, 0.028)]]
panel('Приборная доска лётчика', 4.02, -0.30, 0.30, 2.42, 2.76, DP, gp_)
box('Козырёк приборной доски', (-4.08, 0, 2.79), (0.16, 0.64, 0.025), BLK, parent=gp_)
box('Стойка приборной доски', (-4.03, 0, 2.2), (0.03, 0.14, 0.42), BLK, parent=gp_)
box('Основание ручки', (-4.55, 0, zf + 0.06), (0.14, 0.14, 0.1), BLK, parent=gp_)
cyl('Ручка управления', (-4.55, 0, zf + 0.1), (-4.48, 0, zf + 0.58), 0.018, STL, seg=10, parent=gp_)
cyl('Рукоятка ручки', (-4.48, 0, zf + 0.56), (-4.47, 0, zf + 0.70), 0.028, BLK, seg=12, parent=gp_)
box('Боевая кнопка', (-4.45, 0, zf + 0.66), (0.02, 0.02, 0.03), RED, parent=gp_)
cyl('Тяга управления', (-4.55, 0, zf + 0.02), (-6.2, 0, zf + 0.02), 0.012, STL, seg=8, parent=gp_)
cyl('Ось педалей', (-4.2, 0.22, zf + 0.06), (-4.2, -0.22, zf + 0.06), 0.02, STL, seg=10, parent=gp_)
for sg in (1, -1):
    yw = half_w(5.0, zf + 0.35, 0.06)
    box('Боковой пульт', (-5.0, sg * (yw - 0.07), zf + 0.38), (1.0, 0.14, 0.05), EQ, parent=gp_)
    box('Стенка бокового пульта', (-5.0, sg * (yw - 0.14), zf + 0.2), (1.0, 0.012, 0.36), EQ, parent=gp_)
    boxes('Тумблеры и щитки пульта', [((-4.65 - 0.12 * k, sg * (yw - 0.07), zf + 0.415), (0.05, 0.04, 0.025)) for k in range(6)], BLK, parent=gp_)
    cyl('Педаль: тяга', (-4.08, sg * 0.15, zf + 0.12), (-4.2, sg * 0.15, zf + 0.06), 0.012, STL, seg=8, parent=gp_)
    plate('Педаль', [(-4.05, sg * 0.11, zf + 0.05), (-4.05, sg * 0.19, zf + 0.05), (-4.1, sg * 0.19, zf + 0.25), (-4.1, sg * 0.11, zf + 0.25)], 0.02, BLK, normal=(1, 0, -0.3), parent=gp_)
yw = half_w(5.0, zf + 0.35, 0.06)
for k in range(2):
    cyl('Рычаг управления двигателем', (-4.95, yw - 0.06 - k * 0.04, zf + 0.42), (-4.82, yw - 0.06 - k * 0.04, zf + 0.58), 0.01, STL, seg=8, parent=gp_)
    cyl('Рукоятка РУД', (-4.82, yw - 0.06 - k * 0.04, zf + 0.58), (-4.80, yw - 0.06 - k * 0.04, zf + 0.62), 0.02, BLK, seg=10, parent=gp_)
ej_seat('Катапультное кресло лётчика', 5.25, zf, gp_)
for k in range(2):
    cyl('Кислородный баллон', (-5.95, -0.25 - k * 0.12, zf + 0.05), (-5.95, -0.25 - k * 0.12, zf + 0.38), 0.05, STL, seg=14, parent=gp_)
box('Радиостанция', (-6.0, 0.25, zf + 0.25), (0.18, 0.24, 0.3), EQ, parent=gp_)
HS.append(('Кабина штурмана', B.pt(1.2, math.radians(20)), 'В носу рабочее место штурмана: бортовые окна, нижнее окно для оптического прицела ОПБ-11П, навигационные приборы и катапультное кресло.'))
HS.append(('Кабина лётчика', (-5.0, 0, 3.24), 'Лётчик сидит выше и позади штурмана под отдельным фонарём со сдвижной назад частью: приборная доска, ручка управления, два РУД на левом пульте, катапультное кресло.'))

# ---------------------------------------------------------------- фонарь
g_can = group('04 • Фонарь кабины лётчика', (0.2, 0, 2.0))
zb = 2.84
CANT = [(3.55, 0.25, zb), (4.05, 0.78, 3.12), (4.8, 0.88, 3.23), (5.6, 0.84, 3.18), (6.35, 0.4, 2.96)]
Bc = Body([(s, w, 2 * (t - zb) + 0.02, zb) for s, w, t in CANT], p=2.4)
Bc.patch('Козырёк', 3.55, 4.1, 0, PI, GL, ns=12, nt=30, parent=g_can)
plate('Лобовое бронестекло', [Bc.pt(3.72, PI / 2 + 0.55, 0.03), Bc.pt(3.72, PI / 2 - 0.55, 0.03), Bc.pt(4.0, PI / 2 - 0.45, 0.03), Bc.pt(4.0, PI / 2 + 0.45, 0.03)], 0.04, GL,
      normal=(0.7, 0, 0.7), parent=g_can)
for t in (PI / 2 + 0.6, PI / 2 - 0.6):
    tube('Стойка козырька', [Bc.pt(s, t, -0.004) for s in np.linspace(3.56, 4.1, 8)], 0.016, STL, seg=8, parent=g_can)
op = group('Сдвижная часть фонаря', (-0.4, 0, 0.3), g_can)
Bc.patch('Остекление сдвижной части', 4.13, 6.35, 0, PI, GL, ns=24, nt=30, parent=op)
for s, par in ((3.56, g_can), (4.1, g_can), (4.13, op), (5.2, op), (6.34, op)):
    Bc.ring('Переплёт фонаря', s, 0.035, 0.03, STL, th0=0.03, th1=PI - 0.03, seg=30, parent=par)
for t in (0.04, PI - 0.04):
    Bc.stringer('Нижний пояс сдвижной части', t, 4.14, 6.33, STL, h=0.03, b=0.03, parent=op)
    Bc.stringer('Нижний пояс козырька', t, 3.57, 4.09, STL, h=0.03, b=0.03, parent=g_can)
for sg in (1, -1):
    tube('Направляющая фонаря', [(-4.3, sg * 0.40, zb - 0.01), (-6.3, sg * 0.36, zb + 0.01), (-7.2, sg * 0.28, 2.93)], 0.012, STL, seg=8, parent=g_can, n=10)
    box('Ручка аварийного сброса фонаря', (-5.6, sg * 0.40, zb + 0.06), (0.06, 0.02, 0.03), RED, parent=op)
box('Зеркало заднего обзора', (-4.12, 0, 3.17), (0.03, 0.12, 0.05), STL, parent=g_can)
mt = np.array(B.pt(3.58, PI / 2)); top = np.array((-3.98, 0, 3.52))
cyl('Мачта антенны', tuple(mt), tuple(top), 0.018, STL, seg=8, parent=g_can, r2=0.008)
le_f = float(np.interp(3.55, [3.3, 5.05], [13.2, 15.95]))
cyl('Антенный провод', tuple(top), (-le_f, 0, 3.55), 0.004, BLK, seg=5, parent=g_can)

# ---------------------------------------------------------------- крыло
ZW0 = 2.3; DIH = -0.121; YR = 0.76
def wz(y): return ZW0 + (y - YR) * DIH
def wst(y, le, c, t): return (y, le, c, wz(y), t)
YB = 3.68; YB2 = 3.70             # излом передней кромки: на внешней части выдвинутый вперёд носок
WING = [wst(0.0, 4.69, 4.40, 0.08), wst(YR, 5.47, 3.84, 0.08), wst(YB, 8.48, 2.78, 0.07), wst(YB2, 8.30, 2.97, 0.07),
        wst(5.45, 9.98, 2.88, 0.06), wst(5.6, 10.13, 2.78, 0.06)]
XA = 0.74; YE = 2.36; YT = 5.72
AIL = (3.8, 5.4); TAB = (4.35, 4.95)
def truss_rib(W, u, x0, x1, parent):
    """Ферменная нервюра корневой части: пояса, стойки и раскосы (сквозь неё виден бомбоотсек)."""
    g = group('Ферменная нервюра', (0, 0, 0), parent)
    xs = np.linspace(x0, x1, 16)
    for f in (1, -1):
        V = []
        for x in xs:
            V += [W.pt(u - 0.012, x, f, 0.004), W.pt(u + 0.012, x, f, 0.004), W.pt(u + 0.012, x, f, 0.03), W.pt(u - 0.012, x, f, 0.03)]
        F = [(i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k) for i in range(len(xs) - 1) for k in range(4)]
        mesh('Пояс нервюры', V, F, FR, parent=g, smooth=False)
    xp = np.linspace(x0 + 0.03, x1, 6)
    for i, x in enumerate(xp):
        cyl('Стойка нервюры', W.pt(u, x, 1, 0.025), W.pt(u, x, -1, 0.025), 0.011, FR, seg=6, parent=g)
        if i: cyl('Раскос нервюры', W.pt(u, xp[i - 1], 1 if i % 2 else -1, 0.025), W.pt(u, x, -1 if i % 2 else 1, 0.025), 0.009, FR, seg=6, parent=g)

def wing_stringer(W, xc, face, u0, u1, parent, h=0.02, b=0.016):
    c = W.st((u0 + u1) / 2)[1]; dx = b / 2 / c; us = np.linspace(u0, u1, max(4, int((u1 - u0) / 0.25) + 2)); V = []
    for u in us: V += [W.pt(u, xc - dx, face, 0.004), W.pt(u, xc + dx, face, 0.004), W.pt(u, xc + dx, face, h), W.pt(u, xc - dx, face, h)]
    F = [(i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k) for i in range(len(us) - 1) for k in range(4)]
    F += [(0, 1, 2, 3), tuple((len(us) - 1) * 4 + k for k in (3, 2, 1, 0))]
    return mesh('Стрингер крыла', V, F, FR, parent, smooth=False)

def split_surface(W, name, u0, u1, x0, tab, mat_main, parent, tab_name='Триммер'):
    """Руль/элерон с триммером у задней кромки."""
    W.solid(name, u0, tab[0], x0, 0.995, mat_main, parent=parent)
    W.solid(name, tab[0], tab[1], x0, 0.90, mat_main, parent=parent)
    W.solid(name, tab[1], u1, x0, 0.995, mat_main, parent=parent)
    W.solid(tab_name, tab[0] + 0.01, tab[1] - 0.01, 0.905, 0.995, DOOR, parent=parent, nx=6)

WS = {}
for side, nm in ((1, 'левое'), (-1, 'правое')):
    W = Surf(WING, side=side); WS[side] = W
    g = group(f'0{5 if side > 0 else 6} • Крыло {nm}', (0, side * 2.0, 0.1))
    gs = group('Лонжероны и нервюры', (0, 0, 0), g)
    W.spar('Передний лонжерон', 0.18, 0.05, YB, STL, flange=0.06, parent=gs)
    W.spar('Передний лонжерон', 0.225, YB2, 5.45, STL, flange=0.06, parent=gs)
    W.spar('Задний лонжерон', 0.64, 0.05, YB, STL, flange=0.05, parent=gs)
    W.spar('Задний лонжерон', 0.66, YB2, 5.45, STL, flange=0.05, parent=gs)
    W.spar('Стенка у закрылка', 0.72, 0.8, 5.45, FR, flange=0.03, web=0.005, parent=gs)
    for u in np.arange(0.95, 5.5, 0.35):
        if u < YE - 0.5: truss_rib(W, float(u), 0.02, 0.72, gs)
        else: W.rib('Нервюра', float(u), 0.02, 0.72, FR, parent=gs)
    W.rib('Усиленная нервюра излома', YB2 + 0.01, 0.0, 0.72, STL, thick=0.024, parent=gs)
    for xc in (0.32, 0.44, 0.54):
        for face in (1, -1):
            wing_stringer(W, xc, face, 0.85, YB - 0.03, gs); wing_stringer(W, xc, face, YB2 + 0.03, 5.4, gs)
    tube('Носовой пояс', [W.pt(u, 0.006, 1, 0.0) for u in np.linspace(0.8, YB - 0.02, 10)], 0.009, FR, seg=8, parent=gs)
    tube('Носовой пояс', [W.pt(u, 0.006, 1, 0.0) for u in np.linspace(YB2 + 0.02, 5.5, 8)], 0.009, FR, seg=8, parent=gs)
    gm = group('Закрылки и элерон', (-0.4, side * 0.3, 0), g)
    W.solid('Закрылок', 0.82, YE - 0.55, XA, 0.995, SKIN[2], parent=gm)
    W.solid('Закрылок', YE + 0.55, 3.65, XA, 0.995, SKIN[2], parent=gm)
    if side > 0: split_surface(W, 'Элерон', AIL[0], AIL[1], XA, TAB, SKIN[2], gm)
    else: split_surface(W, 'Элерон', AIL[0], AIL[1], XA, TAB, SKIN[2], gm, tab_name='Отгибная пластина')
    gb = group('Кронштейны навески', (0, 0, -0.2), g)
    for u in (1.0, 1.6, YE + 0.65, 3.2, 3.95, 4.6, 5.25):
        p = np.array(W.pt(u, XA - 0.01, -1)); cyl('Кронштейн навески', tuple(p), tuple(p + np.array([-0.12, 0, -0.05])), 0.016, STL, seg=8, parent=gb)
    for u in (1.4, 3.1):
        p = np.array(W.pt(u, XA - 0.04, -1, 0.02)); q = np.array(W.pt(u, 0.9, -1, 0.0))
        cyl('Цилиндр закрылка', tuple(p), tuple(q + np.array([0, 0, 0.01])), 0.018, STL, seg=8, parent=gb)
    gt = group('Подкрыльевая опора', (0, side * 0.3, -0.4), g)
    yt = side * YT; zt = wz(YT)
    revolve('Обтекатель подкрыльевой опоры', [(9.9, 0.02), (10.2, 0.13), (12.6, 0.14), (13.1, 0.04)], (yt, zt), SKIN[1], seg=20, parent=gt)
    revolve('Аэронавигационный огонь', [(10.33, 0.0), (10.35, 0.028), (10.47, 0.028), (10.5, 0.0)], (yt + side * 0.1, zt + 0.03), NAVR if side > 0 else NAVG, seg=10, parent=gt)
    cyl('Противофлаттерная штанга', (-8.3, yt, zt), (-10.0, yt, zt), 0.025, STL, seg=8, parent=gt)
    revolve('Противофлаттерный груз', [(8.3, 0.0), (8.35, 0.035), (8.9, 0.04), (9.0, 0.025)], (yt, zt), STL, seg=12, parent=gt, cap0=True)
    SO = 11.0
    cyl('Цилиндр амортизатора', (-SO, yt, zt - 0.05), (-SO, yt, 0.78), 0.045, GEAR, seg=14, parent=gt)
    cyl('Шток амортизатора', (-SO, yt, 0.80), (-SO, yt, 0.46), 0.03, CHROME, seg=12, parent=gt)
    box('Траверса вилки', (-SO, yt, 0.44), (0.08, 0.18, 0.05), GEAR, parent=gt)
    for dy in (-0.07, 0.07):
        cyl('Вилка', (-SO, yt + dy, 0.44), (-SO - 0.02, yt + dy, 0.22), 0.016, GEAR, seg=8, parent=gt)
    cyl('Ось колеса', (-SO - 0.02, yt - 0.08, 0.22), (-SO - 0.02, yt + 0.08, 0.22), 0.016, STL, seg=8, parent=gt)
    wheel('Колесо подкрыльевой опоры', (-SO - 0.02, yt, 0.22), 0.2, 0.09, TYRE, HUB, parent=gt)
    cyl('Шлиц-шарнир', (-SO + 0.03, yt, 0.74), (-SO + 0.1, yt, 0.62), 0.01, STL, seg=6, parent=gt); cyl('Шлиц-шарнир', (-SO + 0.1, yt, 0.62), (-SO + 0.03, yt, 0.48), 0.01, STL, seg=6, parent=gt)
    cyl('Подкос', (-SO, yt, 0.95), (-SO - 0.6, yt, zt - 0.1), 0.022, GEAR, seg=8, parent=gt)
    cyl('Цилиндр уборки', (-SO - 0.02, yt + 0.04, 1.15), (-SO - 0.75, yt + 0.04, zt - 0.06), 0.018, STL, seg=8, parent=gt)
    for dy in (-1, 1):
        plate('Створка подкрыльевой опоры', [(-10.55, yt + dy * 0.10, zt - 0.10), (-11.75, yt + dy * 0.10, zt - 0.10), (-11.75, yt + dy * 0.12, zt - 0.5), (-10.55, yt + dy * 0.12, zt - 0.5)],
              0.008, SKIN[1], normal=(0, 1, 0), parent=gt)
HS.append(('Крыло', WS[1].pt(4.4, 0.4, 1), 'Стреловидное крыло с отрицательным поперечным V: два лонжерона, нервюры, стрингеры, закрылки, элероны и гребни. Выступающий вперёд носок наружной части образует вихрь и улучшает работу элеронов. На левом элероне триммер, на правом отгибная пластина.'))

# ---------------------------------------------------------------- двигатели РД-9АК
g_eng = group('08 • Двигатели РД-9АК', (0.4, 0, -1.2))
ZE = 1.48
def rcomp(s): return float(np.interp(s, [5.35, 6.2, 6.95], [0.37, 0.36, 0.33]))
def rdrum(s): return float(np.interp(s, [5.32, 6.95], [0.14, 0.2]))
for sg, nm in ((1, 'левый'), (-1, 'правый')):
    ge = group(f'Двигатель РД-9АК {nm}', (0, sg * 0.5, 0), g_eng)
    ax = (sg * YE, ZE); Y0, Z0 = ax
    w0 = 0.0 if sg > 0 else PI              # вырез корпусов — с наружной стороны
    WA, WB = (w0 - 0.7, w0 + 1.0) if sg > 0 else (w0 - 1.0, w0 + 0.7)
    gc = group('Компрессор', (0.3, 0, 0), ge)
    revolve('Кок', [(5.05, 0.004), (5.1, 0.06), (5.2, 0.11), (5.32, 0.14)], ax, ENG, seg=28, parent=gc, cap0=True)
    revolve('Входной корпус', [(5.15, 0.375), (5.35, 0.372)], ax, ENG, seg=48, parent=gc)
    for k in range(6):
        a = PI / 6 + k * PI / 3
        plate('Стойка входного корпуса', [(-5.2, Y0 + 0.13 * math.cos(a), Z0 + 0.13 * math.sin(a)), (-5.2, Y0 + 0.37 * math.cos(a), Z0 + 0.37 * math.sin(a)),
                                         (-5.32, Y0 + 0.37 * math.cos(a), Z0 + 0.37 * math.sin(a)), (-5.32, Y0 + 0.13 * math.cos(a), Z0 + 0.13 * math.sin(a))], 0.02, ENG,
              normal=(0, -math.sin(a), math.cos(a)), parent=gc)
    blades('Входной направляющий аппарат', 5.36, ax, 0.14, 0.365, 28, 0.05, -0.3, ENG, parent=gc)
    shell('Корпус компрессора (с вырезом)', [(5.35, 0.37), (6.2, 0.36), (6.95, 0.33)], ax, ENG, WB, WA + 2 * PI, seg=40, parent=gc)
    for s in (5.35, 5.9, 6.45, 6.95):
        revolve('Фланец корпуса', [(s - 0.012, rcomp(s) + 0.012), (s + 0.012, rcomp(s) + 0.012)], ax, STL, seg=48, parent=gc)
    for a in (WA, WB):
        tube('Окантовка выреза', [(-s, Y0 + rcomp(s) * math.cos(a), Z0 + rcomp(s) * math.sin(a)) for s in (5.35, 6.2, 6.95)], 0.008, STL, seg=6, parent=gc)
    revolve('Барабан ротора', [(5.32, 0.14), (6.0, 0.17), (6.95, 0.2)], ax, STL, seg=32, parent=gc)
    for k in range(9):
        s = 5.44 + k * 0.165
        blades(f'Рабочие лопатки {k+1}-й ступени', s, ax, rdrum(s), rcomp(s) - 0.008, 26 - k, 0.06 - 0.003 * k, 0.6, BLADE, parent=gc)
        blades(f'Направляющий аппарат {k+1}-й ступени', s + 0.08, ax, rdrum(s) + 0.005, rcomp(s) - 0.003, 30, 0.045, -0.45, ENG, parent=gc, phase=0.05)
    gk = group('Камера сгорания', (0, 0, 0), ge)
    shell('Корпус камеры сгорания (с вырезом)', [(6.95, 0.33), (7.1, 0.37), (7.75, 0.37), (7.9, 0.33)], ax, ENG, WB, WA + 2 * PI, seg=40, parent=gk)
    revolve('Внутренний корпус', [(6.95, 0.2), (7.4, 0.17), (7.9, 0.17)], ax, STL, seg=28, parent=gk)
    for k in range(10):
        a = 2 * PI * k / 10 + PI / 10
        c = (Y0 + 0.265 * math.cos(a), Z0 + 0.265 * math.sin(a))
        revolve('Жаровая труба', [(6.98, 0.03), (7.08, 0.065), (7.72, 0.07), (7.88, 0.05)], c, HOT, seg=14, parent=gk, cap0=True)
        cyl('Форсунка', (-6.93, *c), (-7.0, *c), 0.014, STL, seg=8, parent=gk)
        b2 = a + PI / 10
        cyl('Патрубок перекрёстного зажигания', (-7.3, Y0 + 0.265 * math.cos(a + 0.24), Z0 + 0.265 * math.sin(a + 0.24)),
            (-7.3, Y0 + 0.265 * math.cos(a + 0.39), Z0 + 0.265 * math.sin(a + 0.39)), 0.012, HOT, seg=6, parent=gk)
    tube('Топливный коллектор', ring_pts(0, Y0, Z0, 0.35, 6.98, 40), 0.011, PIPE, seg=8, parent=gk, closed=True)
    gt = group('Турбина', (-0.2, 0, 0), ge)
    revolve('Корпус турбины', [(7.9, 0.33), (8.0, 0.345), (8.25, 0.335)], ax, STL, seg=48, parent=gt)
    for k, s in enumerate((7.98, 8.14)):
        blades(f'Сопловой аппарат {k+1}-й ступени', s - 0.04, ax, 0.17, 0.33, 34, 0.035, -0.7, HOT, parent=gt)
        cyl(f'Диск турбины {k+1}-й ступени', (-s + 0.015, Y0, Z0), (-s - 0.015, Y0, Z0), 0.18, STL, seg=28, parent=gt)
        blades(f'Рабочие лопатки турбины {k+1}-й ступени', s, ax, 0.18, 0.325, 44, 0.03, 0.75, HOT, parent=gt)
    revolve('Конус за турбиной', [(8.2, 0.17), (8.45, 0.12), (8.7, 0.03), (8.74, 0.0)], ax, ENG, seg=24, parent=gt)
    gf = group('Форсажная камера', (-0.5, 0, 0), ge)
    shell('Корпус форсажной камеры (с вырезом)', [(8.25, 0.335), (8.5, 0.36), (10.55, 0.36)], ax, HOT, WB, WA + 2 * PI, seg=40, parent=gf)
    shell('Экран форсажной камеры', [(8.6, 0.335), (10.5, 0.335)], ax, ENG, WB, WA + 2 * PI, seg=36, parent=gf)
    for s in (8.25, 9.3, 10.55):
        revolve('Фланец', [(s - 0.012, 0.372), (s + 0.012, 0.372)], ax, STL, seg=48, parent=gf)
    for a in (WA, WB):
        tube('Окантовка выреза', [(-8.3, Y0 + 0.36 * math.cos(a), Z0 + 0.36 * math.sin(a)), (-10.55, Y0 + 0.36 * math.cos(a), Z0 + 0.36 * math.sin(a))], 0.008, STL, seg=6, parent=gf)
    for r in (0.12, 0.23):
        tube('Стабилизатор пламени', ring_pts(0, Y0, Z0, r, 8.85, 32), 0.022, STL, seg=6, parent=gf, closed=True)
    for r in (0.17, 0.28):
        tube('Форсажный топливный коллектор', ring_pts(0, Y0, Z0, r, 8.68, 32), 0.008, PIPE, seg=6, parent=gf, closed=True)
    for k in range(6):
        a = 2 * PI * k / 6
        cyl('Стойка стабилизаторов', (-8.85, Y0 + 0.1 * math.cos(a), Z0 + 0.1 * math.sin(a)), (-8.85, Y0 + 0.335 * math.cos(a), Z0 + 0.335 * math.sin(a)), 0.01, STL, seg=6, parent=gf)
    tube('Подвод топлива к форсажной камере', [(-8.68, Y0, Z0 - 0.28), (-8.6, Y0, Z0 - 0.37), (-7.0, Y0 + sg * 0.12, Z0 - 0.37), (-6.1, Y0 + sg * 0.1, Z0 - 0.4)], 0.011, PIPE, seg=8, parent=gf, n=16)
    gn = group('Регулируемое сопло', (-0.9, 0, 0), ge)
    revolve('Корпус сопла', [(10.55, 0.36), (10.78, 0.355)], ax, STL, seg=48, parent=gn)
    NF = 16
    for k in range(NF):
        a = 2 * PI * k / NF; da = PI / NF * 1.08
        P = []
        for s, r in ((10.76, 0.352), (11.32, 0.305)):
            for aa in (a - da, a + da): P.append((-s, Y0 + r * math.cos(aa), Z0 + r * math.sin(aa)))
        plate('Створка сопла', [P[0], P[1], P[3], P[2]], 0.008, STL, normal=(0, math.cos(a), math.sin(a)), parent=gn)
    tube('Кольцо управления створками', ring_pts(0, Y0, Z0, 0.338, 11.05, 36), 0.01, STL, seg=6, parent=gn, closed=True)
    for k in range(4):
        a = PI / 4 + k * PI / 2; ca, sa = math.cos(a), math.sin(a)
        cyl('Гидроцилиндр сопла', (-10.05, Y0 + 0.385 * ca, Z0 + 0.385 * sa), (-10.62, Y0 + 0.385 * ca, Z0 + 0.385 * sa), 0.024, STL, seg=10, parent=gn)
        cyl('Шток гидроцилиндра', (-10.62, Y0 + 0.385 * ca, Z0 + 0.385 * sa), (-11.05, Y0 + 0.345 * ca, Z0 + 0.345 * sa), 0.012, CHROME, seg=8, parent=gn)
    ga = group('Коробка агрегатов', (0, 0, -0.35), ge)
    zb_ = Z0 - 0.395
    box('Коробка приводов агрегатов', (-5.85, Y0, zb_), (0.55, 0.22, 0.06), ENG, parent=ga)
    cyl('Вертикальный валик привода', (-5.6, Y0, Z0 - 0.36), (-5.6, Y0, zb_), 0.02, STL, seg=8, parent=ga)
    for dy, ln, r, mt_, nm_ in ((0.14, 0.32, 0.04, STL, 'Топливный насос'), (-0.14, 0.38, 0.045, ENG, 'Генератор'), (0.0, 0.22, 0.03, STL, 'Масляный насос')):
        yy = Y0 + dy; zz = zb_ + (0.0 if dy else -0.045)
        cyl(nm_, (-5.65, yy, zz), (-5.65 - ln, yy, zz), r, mt_, seg=14, parent=ga)
    box('Регулятор подачи топлива', (-6.35, Y0 + 0.16, Z0 - 0.36), (0.18, 0.08, 0.06), EQ, parent=ga)
    revolve('Масляный бак', [(6.5, 0.02), (6.55, 0.06), (6.85, 0.065), (6.92, 0.02)], (Y0 - 0.17, Z0 - 0.34), STL, seg=14, parent=ga, cap0=True, cap1=True)
    tube('Топливопровод к коллектору', [(-5.97, Y0 + 0.14, zb_), (-6.4, Y0 + 0.2, Z0 - 0.33), (-6.95, Y0 + 0.2, Z0 - 0.3)], 0.009, PIPE, seg=8, parent=ga, n=12)
    tube('Маслопровод', [(-6.6, Y0 - 0.17, Z0 - 0.37), (-6.1, Y0 - 0.1, zb_ + 0.02), (-5.9, Y0 - 0.05, zb_ + 0.02)], 0.007, PIPE, seg=6, parent=ga, n=10)
    for k in range(2):
        cyl('Узел подвески', (-7.4 - k * 1.8, Y0, ZE + 0.37), (-7.4 - k * 1.8, Y0, wz(YE) - 0.05), 0.03, STL, parent=ge)
HS.append(('Двигатели РД-9АК', (-6.4, YE + 0.47, ZE + 0.05), 'Два РД-9АК в гондолах под крылом — вариант РД-9 с перенесённой коробкой приводов для гондольной установки. Девятиступенчатый компрессор, трубчато-кольцевая камера сгорания, двухступенчатая турбина, форсажная камера и регулируемое сопло со створками.'))

# ---------------------------------------------------------------- оперение
g_emp = group('07 • Оперение', (-2.2, 0, 1.0))
FIN = [(2.85, 12.9, 2.1, 0, 0.07), (3.3, 13.2, 2.05, 0, 0.07), (5.05, 15.95, 1.25, 0, 0.06), (5.12, 16.15, 0.95, 0, 0.05)]
F = Surf(FIN, vertical=True)
FK = Surf([(2.86, 11.6, 1.7, 0, 0.04), (3.1, 12.6, 0.85, 0, 0.05), (3.3, 13.15, 0.3, 0, 0.06)], vertical=True)
gk = group('Киль', (0, 0, 0.4), g_emp)
F.spar('Лонжерон киля', 0.3, 2.9, 5.05, STL, parent=gk); F.spar('Задняя стенка киля', 0.68, 2.9, 5.0, FR, parent=gk)
F.spar('Носовая стенка киля', 0.07, 2.95, 5.0, FR, flange=0.02, web=0.005, parent=gk)
for u in np.arange(3.1, 5.05, 0.25): F.rib('Нервюра киля', float(u), 0.04, 0.68, FR, parent=gk)
gr = group('Руль направления', (-0.35, 0, 0), g_emp)
split_surface(F, 'Руль направления', 3.0, 5.0, 0.70, (3.15, 3.75), SKIN[2], gr)
for u in (3.2, 4.0, 4.8):
    p = np.array(F.pt(u, 0.69, 1)); cyl('Узел навески руля', tuple(p + np.array([0, -0.04, 0])), tuple(p + np.array([-0.08, -0.04, 0])), 0.018, STL, seg=8, parent=gk)
ZS = 3.9
STAB = [(0.05, 14.55, 1.7, ZS, 0.06), (1.7, 16.75, 0.95, ZS, 0.05), (1.82, 16.95, 0.7, ZS, 0.05)]
TS = {}
gst = group('Стабилизатор и рули высоты', (0, 0, 0.6), g_emp)
for side in (1, -1):
    S = Surf(STAB, side=side); TS[side] = S
    S.spar('Лонжерон стабилизатора', 0.3, 0.06, 1.7, STL, parent=gst)
    S.spar('Задняя стенка стабилизатора', 0.66, 0.06, 1.7, FR, flange=0.03, parent=gst)
    for u in np.arange(0.25, 1.7, 0.22): S.rib('Нервюра стабилизатора', float(u), 0.03, 0.66, FR, parent=gst)
    split_surface(S, 'Руль высоты', 0.12, 1.7, 0.68, (0.35, 0.85), SKIN[2], gst)
cyl('Узел крепления стабилизатора', (-14.9, 0.2, ZS), (-14.9, -0.2, ZS), 0.03, STL, seg=10, parent=gst)
HS.append(('Оперение', F.pt(4.3, 0.4, 1), 'Стреловидный киль с рулём направления, горизонтальное оперение поднято на киль. На руле направления и рулях высоты стоят триммеры.'))

# ---------------------------------------------------------------- шасси велосипедного типа
g_gear = group('10 • Шасси', (0, 0, -1.3))
def bike_leg(name, S, R, Wd, wy, top_z, rc, well, ex, fwd):
    """Опора по оси фюзеляжа: амортизатор, шток, спаренные колёса, шлиц-шарнир, подкос, цилиндр уборки, ниша, створки."""
    g = group(name, ex, g_gear)
    cyl('Цилиндр амортизатора', (-S + 0.1, 0, top_z), (-S + 0.02, 0, 0.98), rc, GEAR, seg=18, parent=g)
    cyl('Траверса', (-S + 0.1, 0.18, top_z), (-S + 0.1, -0.18, top_z), 0.045, STL, seg=12, parent=g)
    cyl('Шток амортизатора', (-S + 0.02, 0, 1.0), (-S, 0, R + 0.16), rc * 0.7, CHROME, seg=16, parent=g)
    box('Букса оси', (-S, 0, R + 0.08), (0.14, 0.16, 0.2), GEAR, parent=g)
    cyl('Ось колёс', (-S, -wy - Wd / 2, R), (-S, wy + Wd / 2, R), 0.035, STL, seg=12, parent=g)
    for yy in (-wy, wy):
        wheel('Колесо: ' + name.lower(), (-S, yy, R), R, Wd, TYRE, HUB, parent=g)
        cyl('Тормозной барабан', (-S, yy - math.copysign(Wd * 0.3, yy), R), (-S, yy - math.copysign(Wd * 0.45, yy), R), R * 0.5, STL, seg=18, parent=g)
    cyl('Шлиц-шарнир', (-S + 0.06 * fwd, 0.0, 0.95), (-S + 0.18 * fwd, 0, 0.78), 0.013, STL, seg=6, parent=g)
    cyl('Шлиц-шарнир', (-S + 0.18 * fwd, 0, 0.78), (-S + 0.05 * fwd, 0, R + 0.2), 0.013, STL, seg=6, parent=g)
    knee = (-S + 0.35 * fwd, 0, 1.35)
    cyl('Складывающийся подкос', (-S + 0.06 * fwd, 0, 1.15), knee, 0.026, GEAR, seg=10, parent=g)
    cyl('Складывающийся подкос', knee, (-S + 0.75 * fwd, 0, 1.78), 0.026, GEAR, seg=10, parent=g)
    cyl('Цилиндр уборки', (-S + 0.08, 0.07, 1.42), (-S - 0.55 * fwd, 0.07, 1.82), 0.022, STL, seg=10, parent=g)
    cyl('Шток цилиндра уборки', (-S + 0.08, 0.07, 1.42), (-S - 0.05 * fwd, 0.07, 1.55), 0.012, CHROME, seg=8, parent=g)
    s0, s1 = well
    zt = 1.88
    boxes('Ниша опоры', [((-(s0 + s1) / 2, 0.24, (1.32 + zt) / 2), (s1 - s0, 0.012, zt - 1.32)), ((-(s0 + s1) / 2, -0.24, (1.32 + zt) / 2), (s1 - s0, 0.012, zt - 1.32)),
                          ((-(s0 + s1) / 2, 0, zt), (s1 - s0, 0.48, 0.012)), ((-s0, 0, (1.32 + zt) / 2), (0.012, 0.48, zt - 1.32)), ((-s1, 0, (1.32 + zt) / 2), (0.012, 0.48, zt - 1.32))],
          CAB, parent=g)
    for sg in (1, -1):
        gd = group('Створка ниши', (0, sg * 0.2, 0), g)
        zh = B.pt((s0 + s1) / 2, 1.5 * PI + sg * 0.25)[2]
        yh = B.pt((s0 + s1) / 2, 1.5 * PI + sg * 0.25)[1]
        plate('Створка ниши', [(-s0 - 0.03, yh, zh), (-s1 + 0.03, yh, zh), (-s1 + 0.03, yh + sg * 0.05, zh - 0.45), (-s0 - 0.03, yh + sg * 0.05, zh - 0.45)], 0.012, SKIN[1],
              normal=(0, 1, -0.1 * sg), parent=gd)
        for s in (s0 + 0.25, s1 - 0.25):
            cyl('Петля створки', (-s, yh, zh), (-s - 0.06, yh, zh), 0.014, STL, seg=8, parent=gd)
        cyl('Тяга створки', (-(s0 + s1) / 2, yh + sg * 0.02, zh - 0.2), (-(s0 + s1) / 2, sg * 0.06, 1.5), 0.01, STL, seg=6, parent=gd)
    return g
gn = bike_leg('Передняя опора', 4.5, 0.36, 0.15, 0.16, 1.62, 0.065, NGW, (0.6, 0, 0), 1)
revolve('Фара', [(4.12, 0.0), (4.14, 0.05), (4.22, 0.055)], (0, 1.12), STL, seg=14, parent=gn, cap0=True)
cyl('Механизм разворота колёс', (-4.42, 0, 1.18), (-4.42, 0, 1.06), 0.085, STL, seg=14, parent=gn)
gm = bike_leg('Основная опора', 11.94, 0.40, 0.18, 0.21, 1.62, 0.08, MGW, (-0.6, 0, 0), -1)
HS.append(('Шасси', (-4.5, 0.3, 0.6), 'Велосипедное шасси: передняя и задняя опоры по оси фюзеляжа со спаренными колёсами, у концов крыла — поддерживающие стойки с одиночными колёсами. Переднее колесо управляется от гидросистемы.'))

# ---------------------------------------------------------------- кормовая пушечная установка
g_gun = group('11 • Кормовая установка АМ-23', (-1.2, 0, 0))
ZT = B.sec(TAIL_END)[2]
box('Пушка АМ-23', (-15.85, 0, ZT), (0.9, 0.13, 0.15), GUN, parent=g_gun)
box('Приёмник ленты', (-15.75, 0, ZT + 0.1), (0.2, 0.2, 0.06), GUN, parent=g_gun)
cyl('Ствол АМ-23', (-16.3, 0, ZT), (-17.0, 0, ZT), 0.022, GUN, seg=12, parent=g_gun)
cyl('Кожух ствола', (-16.3, 0, ZT), (-16.55, 0, ZT), 0.04, GUN, seg=14, parent=g_gun)
revolve('Дульный тормоз', [(16.94, 0.03), (16.96, 0.036), (17.04, 0.036), (17.06, 0.028)], (0, ZT), GUN, seg=12, parent=g_gun, cap1=True)
revolve('Шаровая опора установки', [(16.42, 0.0), (16.44, 0.06), (16.5, 0.1), (16.6, 0.1), (16.66, 0.06), (16.68, 0.0)], (0, ZT), STL, seg=20, parent=g_gun)
box('Привод установки', (-15.4, 0, ZT - 0.13), (0.35, 0.3, 0.14), EQ, parent=g_gun)
for sg in (1, -1):
    cyl('Тяга привода', (-15.5, sg * 0.1, ZT - 0.08), (-16.2, sg * 0.05, ZT - 0.04), 0.012, STL, seg=6, parent=g_gun)
box('Патронный ящик АМ-23', (-14.95, 0, ZT + 0.05), (0.55, 0.38, 0.3), AMMO, parent=g_gun)
tube('Рукав подачи ленты', bez((-15.15, 0.0, ZT + 0.2), (-15.5, 0.05, ZT + 0.32), (-15.72, 0, ZT + 0.13), 12), 0.04, AMMO, seg=10, parent=g_gun)
tube('Гильзоотвод', [(-15.95, 0, ZT - 0.08), (-16.0, 0, ZT - 0.18), (-16.05, 0, B.sec(16.05)[2] - B.sec(16.05)[1] / 2 + 0.03)], 0.025, AMMO, seg=8, parent=g_gun)
HS.append(('Кормовая установка', (-16.75, 0, ZT), 'Проект предусматривал дистанционную кормовую установку с 23-мм пушкой АМ-23. Её ставили на Як-26-3 и на одном из этапов переделки Як-26-1; позднее на её месте разместили тормозной парашют.'))

# ---------------------------------------------------------------- носовая часть: окна штурмана
NS = [0.12, 0.18, 0.64, 0.7, 0.78, 1.17, 1.22, 1.67, 1.74, 1.95]
NT = [math.radians(d) for d in (0, 2, 40, 90, 140, 178, 182, 228, 252, 288, 312, 358, 360)]
WCOLS = [(0.18, 0.64), (0.7, 1.17), (1.22, 1.74)]
WROWS = [(2, 40), (312, 358), (140, 178), (182, 228)]
def nose_win(s0, s1, t0, t1):
    sm = (s0 + s1) / 2; tm = math.degrees((t0 + t1) / 2)
    side = any(a < sm < b for a, b in WCOLS) and any(a < tm < b for a, b in WROWS)
    return side or (0.78 < sm < 1.67 and 252 < tm < 288)
def cells(name, S, T, pick, material, parent, inset=0.0):
    V = []; F = []
    for i in range(len(S) - 1):
        for j in range(len(T) - 1):
            if not pick(S[i], S[i + 1], T[j], T[j + 1]): continue
            ns = max(2, int((S[i + 1] - S[i]) / 0.06) + 2); nt = max(2, int((T[j + 1] - T[j]) * 16) + 2)
            b = len(V)
            V += [B.pt(s, t, inset) for s in np.linspace(S[i], S[i + 1], ns) for t in np.linspace(T[j], T[j + 1], nt)]
            F += [tuple(b + x for x in f) for f in grid_faces(ns, nt, flip=True)]
    return mesh(name, V, F, material, parent)
def win_frame(s0, s1, t0, t1, parent):
    P = [B.pt(s, t0, -0.003) for s in np.linspace(s0, s1, 5)] + [B.pt(s1, t, -0.003) for t in np.linspace(t0, t1, 6)[1:]] + \
        [B.pt(s, t1, -0.003) for s in np.linspace(s1, s0, 5)[1:]] + [B.pt(s0, t, -0.003) for t in np.linspace(t1, t0, 6)[1:-1]]
    tube('Переплёт окна', P, 0.009, STL, seg=6, parent=parent, closed=True)
GLD = mat('Остекление окна', (0.16, 0.22, 0.26), 0.2, 0.1)

# ---------------------------------------------------------------- обшивка
g_skin = group('12 • Обшивка', (0, 0, 0)); g_cut = group('13 • Обшивка разреза', (0, 0, 0))
BANDS = [(NOSE, COCK[0]), (COCK[0], 4.9), (4.9, COCK[1]), (COCK[1], BAY[0]), (BAY[0], 8.8), (8.8, BAY[1]), (BAY[1], SPLIT), (SPLIT, 14.4), (14.4, TAIL_END)]

def skin_fus(B, bands, mats, open_top, open_bot, cut_rule, tail_from, tail_shift):
    """Как skin_fuselage из structlib, плюс вырез снизу (бомбоотсек). Возвращает [(объект, s0, s1, четверть, разрез)]."""
    k = 0; out = []
    for (s0, s1) in bands:
        for nm, t0, t1 in QUAD:
            pieces = [(t0, t1)]
            if open_top[0] <= s0 + 1e-6 and s1 <= open_top[1] + 1e-6 and nm.startswith('верх'):
                pieces = [(t0, open_top[2])] if t0 == 0 else [(open_top[3], t1)]
            if open_bot[0] <= s0 + 1e-6 and s1 <= open_bot[1] + 1e-6 and nm.startswith('низ'):
                pieces = [(t0, open_bot[2])] if nm.endswith('правая') else [(open_bot[3], t1)]
            for a0, a1 in pieces:
                k += 1
                p = np.array(B.pt((s0 + s1) / 2, (a0 + a1) / 2)); w, h, zc = B.sec((s0 + s1) / 2)
                v = p - np.array([-(s0 + s1) / 2, 0, zc]); v[0] = 0; v = v / max(np.linalg.norm(v), 1e-6) * 0.45
                if s0 >= tail_from - 1e-6: v = v + np.array(tail_shift)
                name = f'Панель фюзеляжа {k}: {nm} сторона, s {s0:.2f}–{s1:.2f} м'
                for root, cut in ((g_skin, False), (g_cut, True)):
                    if cut and cut_rule(s0, s1, nm): continue
                    out.append((B.patch(name, s0, s1, a0, a1, mats[k % len(mats)], parent=root, explode=v, gap=0.006), s0, s1, nm, cut))
    return out
FP = skin_fus(B, BANDS, SKIN, (COCK[0], COCK[1], *CAB_TH), (BAY[0], BAY[1], *BAY_TH), tail_from=SPLIT, tail_shift=(-1.0, 0, 0),
              cut_rule=lambda s0, s1, nm: nm.endswith('левая') and s0 >= NOSE - 0.01 and s1 <= TAIL_END + 0.01)

# створки бомбоотсека (открыты): навеска по кромкам выреза, поворот вниз-наружу
def door(name, th0, th1, hinge_th, ang, root, ex):
    hy, hz = B.pt(9.0, hinge_th)[1:]
    ca, sa = math.cos(ang), math.sin(ang)
    def rot(P):
        x, y, z = P; y -= hy; z -= hz
        return (x, hy + y * ca - z * sa, hz + y * sa + z * ca)
    ns, nt = 16, 8
    ss = np.linspace(BAY[0] + 0.03, BAY[1] - 0.03, ns); ts = np.linspace(th0, th1, nt)
    g = group(name, ex, root)
    for ins, mt in ((0.0, SKIN[1]), (0.025, FR)):
        V = [rot(B.pt(s, t, ins)) for s in ss for t in ts]
        mesh('Обшивка створки' if ins == 0 else 'Внутренний лист створки', V, grid_faces(ns, nt, flip=(ins > 0)), mt, parent=g)
    for s in np.linspace(BAY[0] + 0.05, BAY[1] - 0.05, 6):
        V = [rot(B.pt(s + ds, t, ins)) for ds in (-0.015, 0.015) for t in ts for ins in (0.0, 0.025)]
        F = []
        for i in range(nt - 1):
            a = i * 2; b = (i + 1) * 2; A = 2 * nt
            F += [(a, b, b + 1, a + 1), (A + a, A + a + 1, A + b + 1, A + b), (a, a + A, b + A, b), (a + 1, b + 1, b + A + 1, a + A + 1)]
        mesh('Поперечный набор створки', V, F, FR, parent=g, smooth=False)
    for s in (BAY[0] + 0.5, (BAY[0] + BAY[1]) / 2, BAY[1] - 0.5):
        cyl('Шарнир створки', (-s + 0.08, hy, hz), (-s - 0.08, hy, hz), 0.025, STL, seg=10, parent=g)
    return g

# бортовой номер «05» на носу: плоские цифры-полосы, красные с белой окантовкой
WHT = mat('Белая окантовка', (0.92, 0.92, 0.90), 0.0, 0.5)
def stroke(P, w, closed=False):
    """Полоса ширины w вдоль ломаной P (2D) — список четырёхугольников."""
    P = np.array(P, float); n = len(P); L = []; R = []
    for i in range(n):
        if closed: a, b = P[i - 1], P[(i + 1) % n]
        else: a, b = P[max(i - 1, 0)], P[min(i + 1, n - 1)]
        d = b - a; d /= np.linalg.norm(d); nrm = np.array([-d[1], d[0]])
        if closed or 0 < i < n - 1:
            d1 = P[i] - (P[i - 1]); d2 = (P[(i + 1) % n]) - P[i]
            d1 /= np.linalg.norm(d1); d2 /= np.linalg.norm(d2)
            n1 = np.array([-d1[1], d1[0]]); m = n1 + np.array([-d2[1], d2[0]]); m /= np.linalg.norm(m)
            nrm = m / max(np.dot(m, n1), 0.5)
        L.append(P[i] + nrm * w / 2); R.append(P[i] - nrm * w / 2)
    Q = [(R[i], R[(i + 1) % n], L[(i + 1) % n], L[i]) for i in range(n if closed else n - 1)]
    return Q
def glyph(ch, x0, H):
    W = 0.58 * H
    if ch == '0':
        return [([(x0 + W / 2 + (W / 2) * np.sign(math.cos(a)) * abs(math.cos(a)) ** 0.75, H / 2 + (H / 2) * np.sign(math.sin(a)) * abs(math.sin(a)) ** 0.75)
                  for a in np.linspace(0, 2 * PI, 40, endpoint=False)], True)]
    if ch == '5':
        arc = [(x0 + 0.45 * W + 0.55 * W * np.sign(math.cos(a)) * abs(math.cos(a)) ** 0.8, 0.34 * H + 0.34 * H * np.sign(math.sin(a)) * abs(math.sin(a)) ** 0.8)
               for a in np.linspace(math.radians(125), math.radians(-150), 26)]
        return [([(x0 + W, H), (x0 + 0.1 * W, H), (x0 + 0.08 * W, 0.56 * H)], False), (arc, False)]
def number(txt, side, s0, zc, H, sw, parent):
    x = 0.0; quads = []
    for ch in txt:
        quads.append(glyph(ch, x, H)); x += 0.58 * H + 0.3 * H
    tw = x - 0.3 * H
    for w, mt, lift in ((sw + 0.05, WHT, 0.006), (sw, RED, 0.011)):
        V = []; F = []
        for gl in quads:
            for P, cl in gl:
                P2 = [(px - (P[0][0] if False else 0), py) for px, py in P]
                for q in stroke([(px, py - H / 2) for px, py in P2], w, cl):
                    base = len(V)
                    for qx, qy in q:
                        sx = s0 + qx if side > 0 else s0 + tw - qx
                        ww, hh, zz = B.sec(sx); b = hh / 2
                        v = min(abs(zc + qy - zz) / b, 0.98) ** (B.p / 2)
                        th = math.asin(v) * (1 if zc + qy >= zz else -1)
                        if side < 0: th = PI - th
                        V.append(B.pt(sx, th, -lift))
                    F.append((base, base + 1, base + 2, base + 3))
        mesh('Бортовой номер' if mt is RED else 'Окантовка бортового номера', V, F, mt, parent=parent, smooth=False)
for o, s0, s1, nm, cut in FP:
    if abs(s0 - NOSE) < 0.01 and nm.startswith('верх'):
        sd = 1 if nm.endswith('левая') else -1
        number('05', sd, 2.72, 2.33, 0.36, 0.07, o)
dg = math.radians(4)
for root in (g_skin, g_cut):
    door('Створка бомбоотсека правая', BAY_TH[0] + dg / 3, 1.5 * PI - dg / 3, BAY_TH[0], -math.radians(86), root, (0, -0.5, -0.6))
    if root is g_skin:   # в «Разрезе» левая створка снята вместе с левым бортом
        door('Створка бомбоотсека левая', 1.5 * PI + dg / 3, BAY_TH[1] - dg / 3, BAY_TH[1], math.radians(86), root, (0, 0.5, -0.6))
for root in (g_skin, g_cut):
    B.patch('Носовой конус', -0.43, 0.12, 0, 2 * PI, SKIN[0], ns=8, nt=40, parent=root, explode=(1.2, 0, 0))
    gno = group('Носовая часть кабины штурмана', (1.0, 0, 0), root)
    cells('Обшивка носовой части', NS, NT, lambda a, b, c, d: not nose_win(a, b, c, d), SKIN[1], gno)
    cells('Окна кабины штурмана', NS, NT, nose_win, GL, gno)
    for s in (0.12, 1.95):
        B.ring('Стыковой пояс', s, 0.02, 0.02, STL, seg=40, parent=gno)
    FK.solid('Форкиль', 2.86, 3.3, 0.0, 0.995, SKIN[0], parent=root, explode=(0, 0, 0.5))
    cyl('Штанга ПВД', (0.68, 0, 2.04), (0.43, 0, 2.04), 0.02, STL, seg=8, parent=root, explode=(1.4, 0, 0))
for side in (1, -1):
    W = WS[side]; nmS = 'левая' if side > 0 else 'правая'
    parts = skin_surface(W, f'Обшивка крыла: {nmS} консоль', [(0.7, YE - 0.5), (YE - 0.5, YE + 0.5), (YE + 0.5, YB), (YB2, 5.45)], XA, SKIN, g_skin, g_cut,
                         cut_faces=((1,) if side > 0 else ()), tip=5.6)
    for p, face, cut in parts:
        if cut and side > 0 and face < 0 and ('панель 1' in p.name or 'панель 2' in p.name):
            bpy.data.objects.remove(p); continue   # «Разрез»: под левой корневой частью крыла виден бомбоотсек
        if 'панель 4' in p.name:
            red_star('Звезда', np.array(W.pt(4.6, 0.4, face)), W.normal(4.6, 0.4, face), (1, 0, 0), 0.40, p)
        if face < 0 and 'панель 4' in p.name:   # торец выдвинутого носка у излома передней кромки
            xs = np.linspace(0.0, 0.075, 8)
            pts = [W.pt(YB2, x, 1) for x in xs] + [W.pt(YB2, x, -1) for x in xs[::-1][:-1]]
            plate('Торец носка крыла', pts, 0.006, p.data.materials[0], normal=(0, 1, 0), parent=p)
        if face > 0 and ('панель 4' in p.name):   # аэродинамический гребень по излому
            pts = [W.pt(YB2 + 0.02, x, 1) for x in (0.0, 0.3, 0.7, 0.98)]
            top = [(x, y, z + 0.16) for x, y, z in pts[::-1]]
            plate('Аэродинамический гребень', pts + top, 0.012, SKIN[1], normal=(0, 1, 0), parent=p)
        if face > 0 and ('панель 1' in p.name):
            pts = [W.pt(1.5, x, 1) for x in (0.05, 0.4, 0.75)]
            plate('Аэродинамический гребень', pts + [(x, y, z + 0.12) for x, y, z in pts[::-1]], 0.012, SKIN[1], normal=(0, 1, 0), parent=p)
for p, face, cut in skin_surface(F, 'Обшивка киля', [(2.86, 5.05)], 0.70, SKIN, g_skin, g_cut, cut_faces=(1,), tip=5.12, nx=20):
    red_star('Звезда', np.array(F.pt(3.75, 0.4, face)), np.array((0, face, 0)), (0, 0, 1), 0.36, p)
for side in (1, -1):
    skin_surface(TS[side], f'Обшивка стабилизатора: {"левая" if side > 0 else "правая"} половина', [(0.06, 1.7)], 0.68, SKIN, g_skin, g_cut,
                 cut_faces=((1,) if side > 0 else ()), tip=1.82, nx=14)
for side in (1, -1):
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and side > 0: continue
        ax = (side * YE, ZE)
        revolve('Обечайка воздухозаборника', [(4.32, 0.37), (4.37, 0.43), (4.75, 0.46)], ax, SKIN[0], seg=36, parent=root, explode=(0.6, side * 0.8, 0))
        revolve('Канал воздухозаборника', [(4.35, 0.37), (5.15, 0.385)], ax, DARK, seg=36, parent=root)
        revolve('Капот гондолы', [(4.75, 0.46), (7.5, 0.465), (9.6, 0.46)], ax, SKIN[1], seg=36, parent=root, explode=(0, side * 0.9, -0.4))
        revolve('Хвостовой капот гондолы', [(9.6, 0.46), (10.6, 0.42), (11.38, 0.36)], ax, SKIN[2], seg=36, parent=root, explode=(-0.6, side * 0.8, 0))
        box('Пилон гондолы', (-8.65, side * YE, (ZE + 0.44 + wz(YE)) / 2), (2.5, 0.14, max(wz(YE) - ZE - 0.4, 0.06)), SKIN[1], parent=root, explode=(0, side * 0.6, -0.2))
for root in (g_skin, g_cut):
    gno = [c for c in root.children if c.name.startswith('Носовая часть кабины штурмана')][0]
    for a, b in WCOLS:
        for r0, r1 in WROWS:
            win_frame(a, b, math.radians(r0), math.radians(r1), gno)
    win_frame(1.1, 1.75, math.radians(252), math.radians(288), gno)
    revolve('Обтекатель кормовой установки', [(TAIL_END - 0.03, 0.245), (16.4, 0.238), (16.52, 0.195), (16.62, 0.125), (16.645, 0.106)], (0, ZT), SKIN[0], seg=36,
            parent=root, explode=(-1.0, 0, 0))
    FV = Body([(12.9, 0.16, 0.04, 0), (13.4, 0.36, 0.24, 0), (14.5, 0.42, 0.30, 0), (15.3, 0.34, 0.22, 0), (15.65, 0.12, 0.03, 0)], p=2.0, n=120)
    FV.T[:, 3] = [B.sec(s)[2] - B.sec(s)[1] / 2 + 0.03 for s in FV.T[:, 0]]
    FV.patch('Подфюзеляжный обтекатель', 12.92, 15.63, PI, 2 * PI, SKIN[2], ns=30, nt=20, parent=root, explode=(-1.0, 0, -0.5))
for o, s0, s1, nm, cut in FP:
    if abs(s0 - NOSE) < 0.01 and nm.startswith('верх'):
        a, b = (0.04, 0.40) if nm.endswith('левая') else (PI - 0.40, PI - 0.04)
        B.patch('Окно кабины штурмана', 2.25, 2.55, a, b, GLD, inset=-0.004, ns=4, nt=6, parent=o)
        win_frame(2.25, 2.55, a, b, o)

finish(OUT, 'yak-26', HS, {'01 • Фюзеляж: носовая и средняя часть', '02 • Хвостовая часть фюзеляжа'}, 'yak-26')
