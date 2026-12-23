# Bell P-63A Kingcobra: истребитель (1943) с мотором Allison V-1710 за кабиной лётчика и длинным валом к редуктору в носу.
# Конструктивная модель со съёмной обшивкой. Обводы сняты с чертежа трёх видов (86,39 px/м): длина 9,97 м, размах 11,68 м.
# Хвост, оперение, крыло в плане и колея основных опор сверены с чертежом P-63A-1 и таблицей размеров в отчёте NACA CMR L4J19 (1944), рис. 2, 3, 4, 6.
# Высоты — по виду сбоку и спереди того же чертежа (земля выбрана так, чтобы высота по килю была ≈3,85 м).
# s отсчитывается от носка кока винта. Расстановка шпангоутов, нервюр и агрегатов учебная.
# Запуск: python3 p63.py -- <папка вывода>
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from jetlib import reset, mat, spline
from structlib import *

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/p63'
os.makedirs(OUT, exist_ok=True)
reset()

OD = [mat('Окраска: оливковый верх', (0.16, 0.17, 0.10), 0.05, 0.75), mat('Окраска: оливковый верх, лист 2', (0.18, 0.19, 0.115), 0.05, 0.78)]
GR = [mat('Окраска: серый низ', (0.36, 0.38, 0.39), 0.05, 0.65), mat('Окраска: серый низ, лист 2', (0.39, 0.41, 0.42), 0.05, 0.62)]
DOOR = mat('Лючки и двери', (0.13, 0.14, 0.085), 0.1, 0.7)
DOORG = mat('Лючки снизу', (0.31, 0.33, 0.34), 0.1, 0.65)
RED = mat('Звезда', (0.72, 0.05, 0.04), 0.0, 0.5)
WHT = mat('Белая окантовка, номер', (0.92, 0.92, 0.90), 0.0, 0.5)
FR = mat('Силовой набор (грунт)', (0.42, 0.50, 0.24), 0.15, 0.6)
STL = mat('Сталь', (0.42, 0.43, 0.45), 0.9, 0.35)
ARM = mat('Броня', (0.30, 0.31, 0.30), 0.7, 0.5)
ENG = mat('Двигатель', (0.34, 0.35, 0.36), 0.7, 0.42)
ALU = mat('Литой алюминий', (0.62, 0.63, 0.64), 0.9, 0.32)
EXH = mat('Выхлопные патрубки', (0.38, 0.24, 0.15), 0.7, 0.6)
SOOT = mat('Нагар у патрубков', (0.09, 0.085, 0.08), 0.4, 0.8)
PIPE = mat('Трубопроводы', (0.62, 0.44, 0.26), 0.85, 0.4)
WIRE = mat('Провода зажигания', (0.55, 0.45, 0.25), 0.3, 0.6)
COOL = mat('Соты радиатора', (0.30, 0.26, 0.20), 0.7, 0.55)
RADF = mat('Рамка радиатора', (0.45, 0.46, 0.47), 0.85, 0.35)
SHAFT = mat('Вал', (0.75, 0.75, 0.77), 0.95, 0.2)
CAB = mat('Кабина', (0.33, 0.37, 0.25), 0.1, 0.65)
BLK = mat('Приборная доска', (0.06, 0.06, 0.07), 0.1, 0.5)
DIAL = mat('Шкала прибора', (0.85, 0.85, 0.80), 0.0, 0.4)
EQ = mat('Оборудование', (0.22, 0.24, 0.22), 0.3, 0.55)
GL = mat('Остекление', (0.55, 0.68, 0.75), 0.0, 0.05, 0.26)
ARMG = mat('Бронестекло', (0.42, 0.56, 0.60), 0.0, 0.05, 0.45)
DARK = mat('Канал', (0.08, 0.08, 0.09), 0.2, 0.7)
TYRE = mat('Шина', (0.05, 0.05, 0.05), 0.0, 0.85)
HUB = mat('Колёсный диск', (0.55, 0.56, 0.58), 0.7, 0.4)
GEAR = mat('Стойки шасси', (0.62, 0.63, 0.65), 0.9, 0.28)
CHROME = mat('Шток амортизатора', (0.86, 0.87, 0.89), 1.0, 0.12)
TANK = mat('Протектированный бак', (0.20, 0.17, 0.14), 0.0, 0.85)
GUN = mat('Оружие', (0.13, 0.13, 0.14), 0.85, 0.45)
AMMO = mat('Патронные ящики', (0.35, 0.38, 0.25), 0.2, 0.7)
BRASS = mat('Снаряды', (0.72, 0.56, 0.26), 0.9, 0.35)
SEAT = mat('Кресло', (0.22, 0.24, 0.22), 0.3, 0.6)
CUSH = mat('Подушка, ремни', (0.42, 0.33, 0.20), 0.0, 0.8)
PROP = mat('Лопасти винта', (0.07, 0.07, 0.07), 0.3, 0.55)
TIPY = mat('Законцовки лопастей', (0.88, 0.74, 0.10), 0.0, 0.5)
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

def extrude(name, poly, s0, s1, material, parent=None, explode=None):
    m = len(poly); V = [(-s, y, z) for s in (s0, s1) for y, z in poly]
    F = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(j, m + j, m + (j + 1) % m, (j + 1) % m) for j in range(m)]
    return mesh(name, V, F, material, parent, smooth=False, explode=explode)

def beam(name, pts, w, h, material, parent=None):
    """Балка прямоугольного сечения (w по Y, h по Z) вдоль ломаной в плоскости XZ."""
    V = []; F = []
    for x, y, z in pts:
        V += [(x, y - w / 2, z - h / 2), (x, y + w / 2, z - h / 2), (x, y + w / 2, z + h / 2), (x, y - w / 2, z + h / 2)]
    n = len(pts)
    for i in range(n - 1):
        for k in range(4):
            a = i * 4 + k; b = i * 4 + (k + 1) % 4; F.append((a, b, b + 4, a + 4))
    F.append((3, 2, 1, 0)); o = (n - 1) * 4; F.append((o, o + 1, o + 2, o + 3))
    return mesh(name, V, F, material, parent, smooth=False)

def loft_blade(name, c0, u, v, ax, prof, material, parent=None, explode=None):
    xs = cos_space(0, 1, 9); loop = [(x, 1) for x in xs[::-1]] + [(x, -1) for x in xs[1:-1]]
    m = len(loop); V = []
    for r, ch, t, tw in prof:
        ca, sa = math.cos(tw), math.sin(tw)
        for x, f in loop:
            px = (x - 0.35) * ch; pz = f * half_t(x, t) * ch
            V.append(tuple(c0 + u * r + v * (px * ca) + ax * (px * sa) + ax * (pz * ca) - v * (pz * sa)))
    n = len(prof); F = grid_faces(n, m, closed_m=True)
    F.append(tuple(range(m))[::-1]); F.append(tuple(range((n - 1) * m, n * m)))
    return mesh(name, V, F, material, parent, explode=explode)

def bez(p0, p1, p2, n=10):
    p0, p1, p2 = map(np.array, (p0, p1, p2))
    return [tuple((1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2) for t in np.linspace(0, 1, n)]

def red_star(name, c, n, up, R, parent):
    star(name + ' (окантовка)', c, n, up, R * 1.18, WHT, parent=parent, lift=0.005)
    star(name, c, n, up, R, RED, parent=parent, lift=0.009)

def tri_report():
    rep = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        r = o
        while r.parent is not None: r = r.parent
        rep[r.name] = rep.get(r.name, 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
    for k in sorted(rep): print(f'  {k:45s} {rep[k]:7d}')

# ---------------------------------------------------------------- фюзеляж: (s, ширина, верх, низ)
RAW = [(0.36, 0.62, 2.16, 1.54), (0.6, 0.74, 2.22, 1.42), (1.0, 0.84, 2.28, 1.25), (1.55, 0.89, 2.33, 1.11), (2.3, 0.91, 2.42, 1.02),
       (3.0, 0.94, 2.46, 0.96), (4.0, 0.95, 2.47, 0.94), (4.6, 0.95, 2.47, 0.97), (5.43, 0.93, 2.45, 1.10), (6.25, 0.86, 2.42, 1.23),
       (7.0, 0.77, 2.39, 1.36), (7.54, 0.67, 2.37, 1.45), (8.43, 0.48, 2.33, 1.59), (9.17, 0.31, 2.27, 1.71), (9.71, 0.17, 2.15, 1.80), (9.93, 0.06, 2.02, 1.88)]
B = Body([(s, w, t - b, (t + b) / 2) for s, w, t, b in RAW], p=2.4)
ZH = 1.85                       # ось винта и пушки
ZE = 1.48                       # ось коленчатого вала мотора
CANO = (2.33, 4.65)             # вырез под остекление кабины
DOORS = (2.72, 3.62)            # автомобильные двери
CAB_TH = (math.radians(50), math.radians(130)); DOOR_TH = 0.22
SPLIT = 6.2
FIREWALL = 3.47; ENG_END = 5.62
SP1, SP2 = 2.92 + 0.25 * 2.78, 2.92 + 0.66 * 2.78       # лонжероны крыла у борта

def th_at(s, z, side=1):
    lo, hi = -PI / 2, PI / 2
    for _ in range(40):
        m = (lo + hi) / 2
        if B.pt(s, m)[2] < z: lo = m
        else: hi = m
    return m if side > 0 else PI - m

def bottom_z(s, y):
    w, h, zc = B.sec(s)
    # точка нижней поверхности с данным y
    lo, hi = 1.5 * PI, 2 * PI
    for _ in range(40):
        m = (lo + hi) / 2
        if B.pt(s, m)[1] < abs(y): lo = m
        else: hi = m
    return B.pt(s, m)[2]

g_fus = group('01 • Фюзеляж: носовая и средняя часть', (0.4, 0, 0.3))
g_tail = group('02 • Хвостовая часть фюзеляжа', (-1.6, 0, 0.2))
f1 = group('Шпангоуты носовой и средней части', (0, 0, 0.25), g_fus); f2 = group('Стрингеры и продольные балки', (0, 0, -0.2), g_fus)
f3 = group('Шпангоуты хвостовой части', (0, 0, 0.2), g_tail); f4 = group('Стрингеры хвостовой части', (0, 0, -0.2), g_tail)
FR_S = [0.40, 0.62, 0.80, 0.97, 1.18, 1.38, 1.58, 1.78, 1.98, 2.15, 2.33, 2.52, 2.72, 2.95, 3.18, 3.40, FIREWALL, round(SP1, 2), 3.95, 4.25, 4.50,
        round(SP2, 2), 5.05, 5.35, ENG_END, 5.90, SPLIT, 6.45, 6.72, 7.00, 7.29, 7.59, 7.87, 8.14, 8.41, 8.68, 8.95, 9.22, 9.50, 9.73]
STRONG = {0.97, 2.33, FIREWALL, round(SP1, 2), round(SP2, 2), ENG_END, SPLIT, 7.87, 9.22}
for i, s in enumerate(FR_S):
    par = f3 if s >= SPLIT else f1
    strong = s in STRONG
    d = 0.10 if strong else 0.05; th = 0.03 if strong else 0.02
    nm = f'Шпангоут {i+1}' + (' (усиленный)' if strong else '')
    mt = STL if strong else FR
    if CANO[0] < s < CANO[1]:
        B.ring(nm, s, d, th, mt, th0=CAB_TH[1], th1=CAB_TH[0] + 2 * PI, seg=56, parent=par)
    else:
        B.ring(nm, s, d, th, mt, seg=64, parent=par)
# противопожарная перегородка между кабиной и мотором и задняя перегородка моторного отсека
w, h, zc = B.sec(FIREWALL)
V = [B.pt(FIREWALL, t, 0.02) for t in np.linspace(CAB_TH[1], CAB_TH[0] + 2 * PI, 40)]
mesh('Противопожарная перегородка', V + [(-FIREWALL, 0, zc)], [(40, j, j + 1) for j in range(39)] + [(40, j + 1, j) for j in range(39)], STL, parent=f1, smooth=False)
V = [B.pt(ENG_END, t, 0.02) for t in np.linspace(0, 2 * PI, 48, endpoint=False)]
mesh('Перегородка за мотором', V + [(-ENG_END, 0, B.sec(ENG_END)[2])], [(48, j, (j + 1) % 48) for j in range(48)] + [(48, (j + 1) % 48, j) for j in range(48)], FR, parent=f1, smooth=False)
NSTR = 14
for k in range(NSTR):
    th = 2 * PI * k / NSTR + PI / NSTR
    segs = [(0.40, SPLIT - 0.02)]
    if CAB_TH[0] - 0.05 < th < CAB_TH[1] + 0.05: segs = [(0.40, CANO[0]), (CANO[1], SPLIT - 0.02)]
    elif (th < DOOR_TH + 0.6 and th > DOOR_TH - 0.05) or (PI - DOOR_TH - 0.6 < th < PI - DOOR_TH + 0.05): segs = [(0.40, DOORS[0]), (DOORS[1], SPLIT - 0.02)]
    for a, b in segs: B.stringer('Стрингер', th, a, b, FR, parent=f2)
    B.stringer('Стрингер', th, SPLIT + 0.06, 9.71, FR, parent=f4, h=0.026)
for th in CAB_TH:
    B.stringer('Бимс выреза кабины', th, 2.0, 5.0, STL, h=0.07, b=0.04, parent=f2)
for th in (DOOR_TH, PI - DOOR_TH):
    B.stringer('Порог двери', th, 2.4, 3.95, STL, h=0.06, b=0.035, parent=f2)
# две продольные килевые балки внизу: на них стоят мотор, кабина, редуктор и узлы крыла
for sg in (1, -1):
    yb = sg * 0.26
    pts = [(-s, yb, bottom_z(s, 0.26) + 0.09) for s in np.linspace(0.55, 6.3, 24)]
    beam('Килевая балка', pts, 0.06, 0.16, STL, parent=f2)
    beam('Пояс килевой балки', [(x, y, z + 0.085) for x, y, z in pts], 0.12, 0.014, STL, parent=f2)
    for s in np.arange(0.8, 6.2, 0.45):
        z0 = bottom_z(s, 0.26) + 0.09
        cyl('Стойка ферменной стенки', (-s, yb, z0 + 0.07), (-s - 0.22, yb, z0 - 0.06), 0.012, STL, seg=6, parent=f2)
for s in (SP1, SP2):
    z0 = bottom_z(s, 0.26) + 0.09
    box('Поперечная балка центроплана', (-s, 0, z0), (0.08, 0.56, 0.16), STL, parent=f2)
HS.append(('Силовой набор фюзеляжа', B.pt(7.0, math.radians(40)), 'Полумонокок из шпангоутов, стрингеров и работающей обшивки. Внизу проходят две мощные килевые балки: на них стоят мотор, кабина, редуктор и узлы крепления крыла.'))

# ---------------------------------------------------------------- кабина лётчика
g_cab = group('03 • Кабина лётчика', (0.3, 0, 1.3))
zf = 1.62
plate('Пол кабины', [(-2.36, 0.34, zf), (-3.45, 0.38, zf), (-3.45, -0.38, zf), (-2.36, -0.34, zf)], 0.02, CAB, parent=g_cab)
box('Кожух вала (тоннель в полу)', (-2.9, 0, zf + 0.04), (1.1, 0.16, 0.08), CAB, parent=g_cab)
for sg in (1, -1):
    yw = sg * 0.41
    plate('Борт кабины', [(-2.36, yw, zf), (-3.45, yw, zf), (-3.45, yw, 1.92), (-2.36, yw, 1.92)], 0.012, CAB, normal=(0, 1, 0), parent=g_cab)
    box('Боковой пульт', (-3.0, sg * 0.36, 1.95), (0.70, 0.11, 0.04), EQ, parent=g_cab)
    boxes('Тумблеры и щитки пульта', [((-2.75 - 0.1 * k, sg * 0.36, 1.98), (0.05, 0.04, 0.03)) for k in range(5)], BLK, parent=g_cab)
    cyl('Педаль: тяга', (-2.50, sg * 0.14, zf + 0.12), (-2.70, sg * 0.14, zf + 0.06), 0.012, STL, seg=8, parent=g_cab)
    plate('Педаль', [(-2.46, sg * 0.10, zf + 0.06), (-2.46, sg * 0.18, zf + 0.06), (-2.52, sg * 0.18, zf + 0.25), (-2.52, sg * 0.10, zf + 0.25)], 0.02, BLK, normal=(1, 0, -0.3), parent=g_cab)
cyl('Ось педалей', (-2.62, 0.2, zf + 0.07), (-2.62, -0.2, zf + 0.07), 0.02, STL, seg=10, parent=g_cab)
box('Сектор газа', (-3.05, 0.35, 1.99), (0.3, 0.08, 0.03), EQ, parent=g_cab)
cyl('Рычаг газа', (-3.1, 0.35, 2.0), (-2.98, 0.35, 2.13), 0.01, STL, seg=8, parent=g_cab)
cyl('Рукоятка газа', (-2.98, 0.35, 2.13), (-2.96, 0.35, 2.17), 0.022, BLK, seg=10, parent=g_cab)
box('Чехол основания ручки', (-2.86, 0, zf + 0.12), (0.14, 0.14, 0.1), BLK, parent=g_cab)
cyl('Ручка управления', (-2.86, 0, zf + 0.15), (-2.82, 0, zf + 0.62), 0.017, STL, seg=10, parent=g_cab)
cyl('Рукоятка ручки', (-2.82, 0, zf + 0.60), (-2.81, 0, zf + 0.74), 0.028, BLK, seg=12, parent=g_cab)
box('Гашетка', (-2.79, 0, zf + 0.68), (0.02, 0.02, 0.03), RED, parent=g_cab)
gp = group('Приборная доска', (0.15, 0, 0), g_cab)
plate('Приборная доска', [(-2.42, 0.32, 1.98), (-2.42, 0.32, 2.22), (-2.42, 0.20, 2.30), (-2.42, -0.20, 2.30), (-2.42, -0.32, 2.22), (-2.42, -0.32, 1.98), (-2.42, -0.12, 1.92), (-2.42, 0.12, 1.92)],
      0.025, BLK, normal=(1, 0, 0.1), parent=gp)
for yy, zz, r in [(-0.21, 2.20, 0.042), (-0.10, 2.22, 0.042), (0.0, 2.23, 0.045), (0.10, 2.22, 0.042), (0.21, 2.20, 0.042),
                  (-0.22, 2.09, 0.036), (-0.12, 2.11, 0.042), (0.0, 2.11, 0.042), (0.12, 2.11, 0.042), (0.22, 2.09, 0.036),
                  (-0.07, 1.99, 0.03), (0.07, 1.99, 0.03), (-0.19, 2.00, 0.028), (0.19, 2.00, 0.028)]:
    cyl('Ободок прибора', (-2.405, yy, zz), (-2.395, yy, zz), r + 0.006, STL, seg=20, parent=gp)
    cyl('Прибор', (-2.394, yy, zz), (-2.392, yy, zz), r, DIAL, seg=20, parent=gp)
box('Козырёк приборной доски', (-2.39, 0, 2.31), (0.12, 0.62, 0.02), BLK, parent=gp)
box('Коллиматорный прицел', (-2.40, 0, 2.37), (0.20, 0.09, 0.11), BLK, parent=gp)
plate('Отражатель прицела', [(-2.36, 0.045, 2.43), (-2.36, -0.045, 2.43), (-2.32, -0.045, 2.51), (-2.32, 0.045, 2.51)], 0.004, ARMG, normal=(0.9, 0, -0.45), parent=gp)
box('Рукоятка перезарядки пушки', (-2.40, 0.18, 1.86), (0.08, 0.05, 0.05), RED, parent=gp)
plate('Лобовая бронеплита', [(-2.34, 0.38, 1.66), (-2.34, -0.38, 1.66), (-2.34, -0.40, 1.98), (-2.34, 0.40, 1.98)], 0.03, ARM, normal=(1, 0, 0), parent=g_cab)
seat = group('Кресло и бронеспинка', (0, 0, 0.7), g_cab)
sc = 3.12
box('Рама кресла', (-sc, 0, zf + 0.10), (0.36, 0.36, 0.14), STL, parent=seat)
boxes('Чашка сиденья', [((-sc, 0, zf + 0.185), (0.44, 0.46, 0.03)), ((-sc, 0.225, zf + 0.28), (0.44, 0.02, 0.2)), ((-sc, -0.225, zf + 0.28), (0.44, 0.02, 0.2)),
                         ((-sc + 0.22, 0, zf + 0.24), (0.02, 0.46, 0.1))], SEAT, parent=seat)
box('Чехол парашюта (сиденье)', (-sc, 0, zf + 0.26), (0.40, 0.40, 0.12), CUSH, parent=seat)
plate('Спинка', [(-sc - 0.21, 0.23, zf + 0.22), (-sc - 0.28, 0.23, zf + 0.85), (-sc - 0.28, -0.23, zf + 0.85), (-sc - 0.21, -0.23, zf + 0.22)], 0.04, SEAT, normal=(1, 0, 0.11), parent=seat)
plate('Подушка спинки', [(-sc - 0.18, 0.19, zf + 0.30), (-sc - 0.24, 0.19, zf + 0.80), (-sc - 0.24, -0.19, zf + 0.80), (-sc - 0.18, -0.19, zf + 0.30)], 0.04, CUSH, normal=(1, 0, 0.11), parent=seat)
for sg in (1, -1):
    plate('Плечевой ремень', [(-sc - 0.25, sg * 0.12, zf + 0.82), (-sc - 0.12, sg * 0.10, zf + 0.60), (-sc - 0.10, sg * 0.07, zf + 0.60), (-sc - 0.23, sg * 0.09, zf + 0.82)], 0.006, CUSH, normal=(0.6, 0, 0.8), parent=seat)
plate('Бронеспинка', [(-3.42, 0.30, 1.66), (-3.42, 0.30, 2.30), (-3.42, -0.30, 2.30), (-3.42, -0.30, 1.66)], 0.03, ARM, normal=(1, 0, 0), parent=seat)
plate('Бронезаголовник', [(-3.42, 0.17, 2.30), (-3.42, 0.17, 2.46), (-3.42, -0.17, 2.46), (-3.42, -0.17, 2.30)], 0.04, ARM, normal=(1, 0, 0), parent=seat)
box('Подголовник', (-3.38, 0, 2.38), (0.05, 0.22, 0.12), CUSH, parent=seat)
plate('Заднее бронестекло', [(-3.60, 0.26, 2.32), (-3.60, -0.26, 2.32), (-3.60, -0.24, 2.66), (-3.60, 0.24, 2.66)], 0.05, ARMG, normal=(1, 0, 0), parent=seat)
boxes('Рамка заднего бронестекла', [((-3.60, 0, 2.31), (0.06, 0.56, 0.03)), ((-3.60, 0.26, 2.49), (0.06, 0.03, 0.36)), ((-3.60, -0.26, 2.49), (0.06, 0.03, 0.36))], ARM, parent=seat)
HS.append(('Кабина и двери', (-3.0, 0.45, 2.55), 'Кабина впереди мотора. Вход через автомобильные двери с опускными стёклами по обоим бортам. Лётчика защищают лобовое бронестекло, бронеплита перед приборной доской, бронеспинка и заднее бронестекло.'))

# ---------------------------------------------------------------- остекление кабины
g_can = group('04 • Остекление кабины', (0.3, 0, 1.9))
zb = 2.28
CANT = [(2.33, 0.34, 2.40), (2.55, 0.64, 2.62), (2.9, 0.70, 2.74), (3.3, 0.70, 2.77), (3.7, 0.67, 2.72), (4.2, 0.52, 2.58), (4.65, 0.20, 2.45)]
Bc = Body([(s, w, 2 * (t - zb) + 0.02, zb) for s, w, t in CANT], p=2.6)
ROOF = 0.80
Bc.patch('Козырёк', CANO[0], DOORS[0], 0, PI, GL, ns=10, nt=36, parent=g_can)
plate('Лобовое бронестекло', [Bc.pt(2.43, PI / 2 + 0.6, 0.035), Bc.pt(2.43, PI / 2 - 0.6, 0.035), Bc.pt(2.64, PI / 2 - 0.45, 0.035), Bc.pt(2.64, PI / 2 + 0.45, 0.035)], 0.06, ARMG,
      normal=(0.7, 0, 0.7), parent=g_can)
Bc.patch('Верхняя панель остекления', DOORS[0], DOORS[1], ROOF, PI - ROOF, GL, ns=14, nt=16, parent=g_can)
Bc.patch('Заднее остекление', DOORS[1], CANO[1], 0, PI, GL, ns=16, nt=32, parent=g_can)
for s in (CANO[0] + 0.01, DOORS[0], DOORS[1], 4.12, CANO[1] - 0.02):
    Bc.ring('Переплёт фонаря', s, 0.035, 0.03, STL, th0=0.03, th1=PI - 0.03, seg=36, parent=g_can)
for t in (ROOF, PI - ROOF):
    Bc.stringer('Продольный переплёт', t, DOORS[0], DOORS[1], STL, h=0.03, b=0.03, parent=g_can)
for t in (0.04, PI - 0.04):
    Bc.stringer('Нижний пояс остекления', t, CANO[0], DOORS[0], STL, h=0.03, b=0.03, parent=g_can)
    Bc.stringer('Нижний пояс остекления', t, DOORS[1], CANO[1], STL, h=0.03, b=0.03, parent=g_can)
Bc.stringer('Средний переплёт заднего остекления', PI / 2, DOORS[1], CANO[1], STL, h=0.03, b=0.03, parent=g_can)
for t in (PI / 2 + 0.6, PI / 2 - 0.6):
    tube('Стойка козырька', [Bc.pt(s, t, -0.004) for s in np.linspace(CANO[0] + 0.01, DOORS[0], 8)], 0.014, STL, seg=8, parent=g_can)

# ---------------------------------------------------------------- вооружение и трансмиссия
g_arm = group('09 • Пушка, пулемёты и вал', (1.2, 0, 0.7))
gt = group('Редуктор и удлинительный вал', (0, 0, -0.5), g_arm)
# редуктор: выходной вал (полый, в нём ствол пушки) на оси винта, входной — ниже, на уровне удлинительного вала
GB0, GB1 = 0.50, 0.97; ZI = 1.47
extrude('Корпус редуктора', [(0.20, ZI - 0.14), (0.22, ZH + 0.05), (0.16, ZH + 0.20), (-0.16, ZH + 0.20), (-0.22, ZH + 0.05), (-0.20, ZI - 0.14), (0, ZI - 0.20)][::-1], GB0 + 0.04, GB1, ALU, parent=gt)
revolve('Носок редуктора', [(0.38, 0.10), (0.42, 0.15), (0.50, 0.20), (0.54, 0.20)], (0, ZH), ALU, seg=32, parent=gt, cap0=True)
cyl('Выходной вал винта (полый)', (-0.26, 0, ZH), (-0.40, 0, ZH), 0.085, STL, seg=24, parent=gt)
for s in (0.62, 0.78, 0.92):
    revolve('Ребро корпуса редуктора', [(s - 0.012, 0.23), (s + 0.012, 0.23)], (0, (ZH + ZI) / 2), ALU, seg=32, parent=gt)
cyl('Фланец входного вала', (-GB1, 0, ZI), (-GB1 - 0.04, 0, ZI), 0.09, STL, seg=20, parent=gt)
cyl('Удлинительный вал: передняя часть', (-GB1 - 0.04, 0, ZI), (-2.20, 0, ZI + 0.003), 0.042, SHAFT, seg=16, parent=gt)
cyl('Удлинительный вал: задняя часть', (-2.26, 0, ZI + 0.003), (-FIREWALL - 0.05, 0, ZE), 0.042, SHAFT, seg=16, parent=gt)
box('Промежуточная опора вала', (-2.23, 0, ZI - 0.08), (0.10, 0.22, 0.10), ALU, parent=gt)
cyl('Подшипник промежуточной опоры', (-2.19, 0, ZI), (-2.27, 0, ZI), 0.075, STL, seg=20, parent=gt)
for s in (GB1 + 0.10, 2.15, 2.31, FIREWALL - 0.08):
    cyl('Шлицевая муфта', (-s + 0.03, 0, ZI), (-s - 0.03, 0, ZI), 0.06, STL, seg=16, parent=gt)
for sg in (1, -1):
    obox('Опора редуктора', (-0.74, sg * 0.24, ZI - 0.12), (1, 0, 0), (0, 1, 0), (0.30, 0.06, 0.10), STL, parent=gt)
HS.append(('Редуктор и вал', (-1.8, 0.0, ZI - 0.1), 'Мотор связан с винтом длинным валом из двух частей с промежуточной опорой. Вал проходит под полом кабины к редуктору в носу; редуктор поднимает ось винта выше вала, чтобы через полый вал винта прошёл ствол пушки.'))
# пушка 37 мм М10 с ленточным транспортёром на 58 снарядов
gc = group('Пушка 37 мм', (0, 0, 0.35), g_arm)
cyl('Ствол пушки 37 мм', (0.0, 0, ZH), (-1.05, 0, ZH), 0.034, GUN, seg=16, parent=gc)
revolve('Дульный срез', [(0.0, 0.04), (0.01, 0.045), (0.05, 0.045)], (0, ZH), GUN, seg=16, parent=gc, cap0=True)
cyl('Кожух ствола', (-0.95, 0, ZH), (-1.15, 0, ZH), 0.06, GUN, seg=16, parent=gc)
box('Ствольная коробка', (-1.45, 0, ZH + 0.01), (0.65, 0.20, 0.24), GUN, parent=gc)
cyl('Возвратная пружина', (-1.15, 0, ZH + 0.10), (-1.50, 0, ZH + 0.10), 0.03, STL, seg=12, parent=gc)
boxes('Лафет пушки', [((-1.20, 0, ZH - 0.15), (0.06, 0.34, 0.04)), ((-1.70, 0, ZH - 0.15), (0.06, 0.34, 0.04))], STL, parent=gc)
for sg in (1, -1):
    loop = [(-1.0, sg * 0.21, ZH - 0.12), (-1.0, sg * 0.21, ZH + 0.18), (-1.25, sg * 0.21, ZH + 0.30), (-1.85, sg * 0.21, ZH + 0.30), (-2.05, sg * 0.21, ZH + 0.10),
            (-2.05, sg * 0.21, ZH - 0.12), (-1.85, sg * 0.21, ZH - 0.24), (-1.25, sg * 0.21, ZH - 0.24)]
    tube('Ленточный транспортёр снарядов', loop, 0.045, AMMO, seg=10, parent=gc, closed=True)
    P = np.array(loop + [loop[0]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    items = []
    for t in np.linspace(0, L[-1], 29, endpoint=False):
        q = np.array([np.interp(t, L, P[:, k]) for k in range(3)])
        items.append((tuple(q - np.array([0, sg * 0.07, 0])), tuple(q + np.array([0, sg * 0.07, 0])), 0.018))
    cyls('Снаряды 37 мм', items, BRASS, seg=8, parent=gc, smooth=True)
box('Приёмник ленты', (-1.45, 0, ZH + 0.17), (0.22, 0.44, 0.08), GUN, parent=gc)
tube('Отвод гильз', [(-1.55, 0, ZH - 0.12), (-1.62, 0, ZH - 0.30), (-1.66, 0, 1.28)], 0.035, AMMO, seg=10, parent=gc)
HS.append(('Пушка 37 мм', (-0.6, 0, ZH + 0.35), 'Пушка М10 калибра 37 мм стреляет через полый вал винта. Снаряды (58 штук) подаются бесконечной лентой по транспортёру вокруг пушки. Нос свободен для оружия потому, что мотор стоит за лётчиком.'))
# синхронные пулемёты 12,7 мм в носу
for sg in (1, -1):
    gm = group('Синхронный пулемёт 12,7 мм ' + ('левый' if sg > 0 else 'правый'), (0, sg * 0.25, 0.4), g_arm)
    yg = sg * 0.15; zg = 2.06
    cyl('Ствол пулемёта', (-0.42, yg, zg - 0.02), (-1.25, yg, zg), 0.016, GUN, seg=10, parent=gm)
    cyl('Кожух ствола', (-1.0, yg, zg), (-1.30, yg, zg), 0.03, GUN, seg=10, parent=gm)
    box('Ствольная коробка', (-1.58, yg, zg), (0.56, 0.11, 0.14), GUN, parent=gm)
    box('Патронный ящик (200 патронов)', (-2.05, sg * 0.22, 1.92), (0.30, 0.20, 0.26), AMMO, parent=gm)
    tube('Рукав подачи ленты', bez((-1.95, sg * 0.20, 2.06), (-1.75, sg * 0.24, 2.18), (-1.60, yg, zg + 0.08), 10), 0.03, AMMO, seg=8, parent=gm)
    cyl('Синхронизатор', (-1.35, yg, zg - 0.08), (-1.35, yg, ZH + 0.12), 0.012, STL, seg=6, parent=gm)
    cyl('Пламегасящая трубка', (-0.36, yg, zg - 0.025), (-0.52, yg, zg - 0.02), 0.026, STL, seg=10, parent=gm)

# ---------------------------------------------------------------- мотор Allison V-1710
g_eng = group('08 • Мотор Allison V-1710', (-0.3, 0, 1.3))
E0, E1 = 3.55, 4.82                   # блок цилиндров
BANK = math.radians(30)
def bank_dir(sg): return np.array([0, sg * math.sin(BANK), math.cos(BANK)])
gb = group('Картер и блоки цилиндров', (0, 0, 0), g_eng)
box('Картер', (-(E0 + E1) / 2, 0, ZE - 0.05), (E1 - E0 + 0.08, 0.44, 0.26), ALU, parent=gb)
box('Масляный поддон', (-(E0 + E1) / 2 - 0.05, 0, ZE - 0.23), (E1 - E0 - 0.2, 0.30, 0.12), ALU, parent=gb)
revolve('Носок картера', [(FIREWALL + 0.02, 0.06), (E0 - 0.08, 0.10), (E0 - 0.02, 0.17), (E0 + 0.02, 0.19)], (0, ZE), ALU, seg=28, parent=gb, cap0=True)
for k in range(7):
    s = E0 + 0.04 + k * (E1 - E0 - 0.08) / 6
    obox('Стяжка картера', (-s, 0, ZE - 0.15), (1, 0, 0), (0, 1, 0), (0.03, 0.46, 0.04), STL, parent=gb)
for sg, nm in ((1, 'левый'), (-1, 'правый')):
    d = bank_dir(sg); c0 = np.array([0, 0, ZE])
    ay = np.array([0, d[2], -d[1]]) * sg
    obox(f'Блок цилиндров ({nm})', c0 + d * 0.24 + np.array([-(E0 + E1) / 2, 0, 0]), (1, 0, 0), ay, (E1 - E0, 0.20, 0.26), ENG, parent=gb)
    obox(f'Головка блока ({nm})', c0 + d * 0.42 + np.array([-(E0 + E1) / 2, 0, 0]), (1, 0, 0), ay, (E1 - E0 + 0.04, 0.22, 0.10), ENG, parent=gb)
    p = c0 + d * 0.50
    cyl(f'Кожух распределительного вала ({nm})', (-E0 + 0.02, p[1], p[2]), (-E1 - 0.02, p[1], p[2]), 0.065, ALU, seg=16, parent=gb)
    for k in range(6):
        s = E0 + 0.11 + k * 0.21
        q = c0 + d * 0.30 + np.array([-s, 0, 0])
        obox('Рубашка цилиндра', q, (1, 0, 0), ay, (0.18, 0.215, 0.10), ENG, parent=gb)
        sp = c0 + d * 0.44 + ay * sg * 0.12 + np.array([-s, 0, 0])
        cyl('Свеча зажигания', tuple(sp), tuple(sp + ay * sg * 0.04), 0.012, BLK, seg=6, parent=gb)
        sp2 = c0 + d * 0.44 - ay * sg * 0.12 + np.array([-s, 0, 0])
        cyl('Свеча зажигания', tuple(sp2), tuple(sp2 - ay * sg * 0.04), 0.012, BLK, seg=6, parent=gb)
    tube(f'Жгут проводов зажигания ({nm})', [tuple(c0 + d * 0.46 - ay * sg * 0.17 + np.array([-s, 0, 0])) for s in np.linspace(E0 + 0.05, E1 + 0.35, 8)], 0.016, WIRE, seg=8, parent=gb)
    # выхлопные патрубки: по шесть на борт, выходят сквозь обшивку
    ge = group(f'Выхлопные патрубки ({nm})', (0, sg * 0.4, 0), g_eng)
    for k in range(6):
        s = E0 + 0.11 + k * 0.21
        a = c0 + d * 0.38 + ay * sg * 0.12 + np.array([-s, 0, 0])
        tip = np.array([-s - 0.07, sg * 0.53, ZE + 0.52])
        tube('Выхлопной патрубок', [tuple(a), tuple((a + tip) / 2 + np.array([0, 0, 0.02])), tuple(tip)], 0.032, EXH, seg=10, parent=ge)
        cyl('Срез патрубка', tuple(tip - np.array([0, sg * 0.03, 0])), tuple(tip + np.array([-0.06, sg * 0.01, 0])), 0.038, EXH, seg=10, parent=ge)
    for s in (E0 + 0.1, E1 - 0.1):
        p = c0 + d * 0.30 + ay * sg * 0.12 + np.array([-s, 0, 0])
        cyl('Патрубок охлаждающей жидкости', tuple(p), tuple(p + np.array([0, 0, -0.18])), 0.022, PIPE, seg=8, parent=gb)
# впускной коллектор в развале блоков
gi = group('Нагнетатель и впуск', (-0.3, 0, 0.3), g_eng)
cyl('Впускной коллектор', (-E0 - 0.05, 0, ZE + 0.24), (-E1 - 0.12, 0, ZE + 0.20), 0.05, ALU, seg=14, parent=gi)
for sg in (1, -1):
    for k in range(3):
        s = E0 + 0.21 + k * 0.42
        p = np.array([0, 0, ZE]) + bank_dir(sg) * 0.33 + np.array([-s, 0, 0])
        tube('Патрубок впуска', [(-s, 0, ZE + 0.25), (-s, sg * 0.06, ZE + 0.30), tuple(p - np.array([0, sg * 0.06, 0]))], 0.028, ALU, seg=8, parent=gi)
SC = 5.0
revolve('Корпус нагнетателя', [(E1 + 0.02, 0.18), (E1 + 0.06, 0.25), (SC + 0.06, 0.28), (SC + 0.20, 0.26), (SC + 0.26, 0.12)], (0, ZE + 0.02), ALU, seg=36, parent=gi, cap1=True)
revolve('Улитка нагнетателя', [(SC - 0.05, 0.28), (SC, 0.31), (SC + 0.08, 0.31), (SC + 0.12, 0.28)], (0, ZE + 0.02), ALU, seg=36, parent=gi)
box('Карбюратор', (-SC - 0.10, 0, ZE + 0.38), (0.22, 0.22, 0.16), ALU, parent=gi)
tube('Колено от карбюратора к нагнетателю', [(-SC - 0.10, 0, ZE + 0.30), (-SC - 0.12, 0, ZE + 0.24), (-SC - 0.08, 0, ZE + 0.18)], 0.07, ALU, seg=14, parent=gi)
tube('Воздуховод карбюратора', [(-SC - 0.10, 0, ZE + 0.46), (-SC - 0.08, 0, ZE + 0.65), (-SC + 0.15, 0, 2.30), (-4.82, 0, 2.45)], 0.085, DARK, seg=16, parent=gi, n=14)
ga = group('Агрегаты мотора', (-0.4, 0, 0), g_eng)
for sg in (1, -1):
    cyl('Магнето', (-5.30, sg * 0.15, ZE + 0.12), (-5.48, sg * 0.15, ZE + 0.12), 0.06, BLK, seg=14, parent=ga)
cyl('Генератор', (-5.28, 0.12, ZE - 0.16), (-5.55, 0.12, ZE - 0.16), 0.075, ENG, seg=16, parent=ga)
cyl('Стартер', (-5.28, -0.14, ZE - 0.10), (-5.50, -0.14, ZE - 0.10), 0.065, ENG, seg=16, parent=ga)
cyl('Насос охлаждающей жидкости', (-5.25, 0, ZE - 0.30), (-5.45, 0, ZE - 0.30), 0.07, ALU, seg=16, parent=ga)
cyl('Масляный насос', (-4.95, 0.12, ZE - 0.32), (-5.15, 0.12, ZE - 0.32), 0.045, ALU, seg=12, parent=ga)
revolve('Масляный бак', [(5.66, 0.02), (5.70, 0.18), (6.05, 0.19), (6.10, 0.02)], (0, ZE + 0.20), STL, seg=24, parent=ga, cap0=True, cap1=True)
cyl('Горловина маслобака', (-5.85, 0, ZE + 0.38), (-5.85, 0, ZE + 0.44), 0.04, STL, seg=12, parent=ga)
tube('Маслопровод', [(-5.70, 0, ZE + 0.05), (-5.40, 0.05, ZE - 0.25), (-5.10, 0.12, ZE - 0.32)], 0.016, PIPE, seg=8, parent=ga, n=12)
for sg in (1, -1):
    tube('Трубопровод охлаждающей жидкости к радиатору', [(-5.35, sg * 0.04, ZE - 0.34), (-5.0, sg * 0.20, 1.07), (-4.2, sg * 0.40, 1.04), (-3.75, sg * 0.62, 1.10)], 0.026, PIPE, seg=10, parent=ga, n=16)
    tube('Трубопровод от радиатора к мотору', [(-3.55, sg * 0.62, 1.12), (-3.55, sg * 0.40, 1.20), (-E0 - 0.1, sg * 0.24, ZE - 0.10)], 0.026, PIPE, seg=10, parent=ga, n=12)
# моторама на килевых балках
gmr = group('Моторама', (0, 0, -0.35), g_eng)
for sg in (1, -1):
    yb = sg * 0.26
    beam('Подмоторная балка', [(-s, sg * 0.25, ZE - 0.10) for s in np.linspace(3.42, 5.6, 6)], 0.05, 0.10, STL, parent=gmr)
    for s in (3.55, 4.2, 4.85, 5.5):
        z0 = bottom_z(s, 0.26) + 0.17
        cyl('Стойка моторамы', (-s, yb, z0), (-s, sg * 0.25, ZE - 0.15), 0.022, STL, seg=8, parent=gmr)
        cyls('Амортизатор крепления мотора', [((-s, sg * 0.25, ZE - 0.05), (-s, sg * 0.25, ZE - 0.02), 0.035)], BLK, seg=12, parent=gmr)
    for a, b in ((3.55, 4.2), (4.85, 5.5)):
        cyl('Раскос моторамы', (-a, yb, bottom_z(a, 0.26) + 0.17), (-b, sg * 0.25, ZE - 0.15), 0.018, STL, seg=8, parent=gmr)
HS.append(('Мотор Allison V-1710', (-4.2, 0.55, ZE + 0.55), 'Двенадцатицилиндровый V-образный мотор жидкостного охлаждения (на P-63A — около 1325 л. с.) стоит за кабиной, почти в центре масс. Сзади — приводной нагнетатель с карбюратором, воздух берётся из заборника за кабиной; по шесть выхлопных патрубков на борт.'))

# ---------------------------------------------------------------- крыло
ZW0 = 1.10; DIH = 0.085
def wz(y): return ZW0 + (y - 0.45) * DIH
def wst(y, le, te, t): return (y, le, te - le, wz(y), t)
WING = [wst(0.45, 2.92, 5.70, 0.16), wst(1.0, 2.95, 5.47, 0.16), wst(2.0, 3.02, 5.305, 0.16), wst(3.0, 3.085, 5.14, 0.16), wst(4.0, 3.155, 4.97, 0.16),
        wst(5.0, 3.24, 4.80, 0.155), wst(5.5, 3.40, 4.62, 0.145), wst(5.84, 3.75, 4.30, 0.12)]
XH = 0.74
FLAP = (0.50, 2.90); AIL = (2.95, 5.45)
RADU = (0.48, 0.93)                     # радиаторы в корне крыла
WELL = (0.98, 2.30, 0.30, 0.62)         # ниша основной опоры
GUNU = 2.65                             # пулемёт в гондоле под крылом
AMMOU = (2.38, 2.95); TANKU = (3.05, 4.45)
RIBS = [0.48, 0.93, 0.98, 1.25, 1.55, 1.85, 2.30, 2.65, 2.95, 3.05, 3.35, 3.65, 3.95, 4.25, 4.55, 4.85, 5.15, 5.45, 5.65]

def wing_box(W, name, u0, u1, x0, x1, inset, material, parent, nx=8, nu=4):
    xs = np.linspace(x0, x1, nx); loop = [(x, 1) for x in xs[::-1]] + [(x, -1) for x in xs]
    m = len(loop); V = []
    for u in np.linspace(u0, u1, nu):
        for x, f in loop: V.append(W.pt(u, x, f, inset))
    F = grid_faces(nu, m, closed_m=True) + [tuple(range(m))[::-1], tuple((nu - 1) * m + j for j in range(m))]
    if W.side < 0: F = [f[::-1] for f in F]
    return mesh(name, V, F, material, parent)

def wing_stringer(W, xc, face, u0, u1, parent, h=0.022, b=0.016):
    c = W.st((u0 + u1) / 2)[1]; dx = b / 2 / c; us = np.linspace(u0, u1, max(4, int((u1 - u0) / 0.25) + 2)); V = []
    for u in us: V += [W.pt(u, xc - dx, face, 0.004), W.pt(u, xc + dx, face, 0.004), W.pt(u, xc + dx, face, h), W.pt(u, xc - dx, face, h)]
    F = [(i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k) for i in range(len(us) - 1) for k in range(4)]
    F += [(0, 1, 2, 3), tuple((len(us) - 1) * 4 + k for k in (3, 2, 1, 0))]
    return mesh('Стрингер крыла', V, F, FR, parent, smooth=False)

def ctrl(W, name, u0, u1, x0, x1, top, bot, parent, nx=10):
    """Рулевая поверхность: верх и низ разного цвета (у вертикальной — обе стороны top), торцы — нервюры."""
    o = W.patch(name, u0, u1, x0, x1, 1, top, nx=nx, parent=parent)
    W.patch(name, u0, u1, x0, x1, -1, top if W.v else bot, nx=nx, parent=o)
    for u in (u0, u1): W.rib(name + ': торцевая нервюра', u, x0, x1, top if W.v else bot, inset=0.0, thick=0.006, parent=o, nx=6)
    lo = np.array(W.pt(u0, x0, 1)); hi = np.array(W.pt(u1, x0, 1)); lo2 = np.array(W.pt(u0, x0, -1)); hi2 = np.array(W.pt(u1, x0, -1))
    mesh(name + ': носок', [tuple(lo), tuple(hi), tuple(hi2), tuple(lo2)], [(0, 1, 2, 3), (3, 2, 1, 0)], FR, parent=o, smooth=False)
    return o

def split_surface(W, name, u0, u1, x0, tab, mat_main, parent, bot=None):
    bot = bot or GR[0]
    ctrl(W, name, u0, tab[0], x0, 0.995, mat_main, bot, parent)
    ctrl(W, name, tab[0], tab[1], x0, 0.90, mat_main, bot, parent, nx=8)
    ctrl(W, name, tab[1], u1, x0, 0.995, mat_main, bot, parent)
    ctrl(W, 'Триммер', tab[0] + 0.01, tab[1] - 0.01, 0.905, 0.995, DOOR, DOORG, parent, nx=4)

WS = {}
for side, nm in ((1, 'левое'), (-1, 'правое')):
    W = Surf(WING, side=side); WS[side] = W
    g = group(f'0{5 if side > 0 else 6} • Крыло {nm}', (0, side * 1.6, 0.05))
    gs = group('Лонжероны, нервюры и стрингеры', (0, 0, 0), g)
    W.spar('Передний лонжерон', 0.25, 0.45, 5.7, STL, flange=0.07, parent=gs)
    W.spar('Задний лонжерон', 0.66, 0.45, 5.6, STL, flange=0.06, parent=gs)
    W.spar('Вспомогательная стенка (навеска закрылка и элерона)', 0.73, 0.5, 5.5, FR, flange=0.03, web=0.005, parent=gs)
    W.spar('Носовая стенка', 0.06, 0.45, 5.6, FR, flange=0.03, web=0.005, parent=gs)
    for u in RIBS:
        strong = u in (0.48, 0.93, 2.30, 2.65, AMMOU[1], TANKU[1])
        if WELL[0] <= u <= WELL[1] and u not in (WELL[0], WELL[1]):
            W.rib('Нервюра', u, 0.02, WELL[2], FR, parent=gs, nx=8); W.rib('Нервюра', u, WELL[3], 0.73, FR, parent=gs, nx=6)
        else:
            W.rib('Нервюра' + (' усиленная' if strong else ''), u, 0.02, 0.73, FR, parent=gs, thick=0.02 if strong else 0.012)
    for xc in (0.14, 0.38, 0.50):
        for face in (1, -1):
            if face < 0 and WELL[2] < xc < WELL[3]:
                wing_stringer(W, xc, face, WELL[1], 5.4, gs); wing_stringer(W, xc, face, 0.5, WELL[0], gs)
            else:
                wing_stringer(W, xc, face, 0.5, 5.4, gs)
    tube('Носовой пояс', [W.pt(u, 0.004, 1, 0.0) for u in np.linspace(0.45, 5.7, 16)], 0.009, FR, seg=8, parent=gs)
    for xc in (0.25, 0.66):
        p = np.array(W.pt(0.48, xc, -1, 0.02)); cyl('Узел крепления крыла к фюзеляжу', tuple(p), tuple(p + np.array([0, -side * 0.08, 0])), 0.035, STL, seg=10, parent=gs)
    gt = group('Бак, патронный ящик и пулемёт', (0, 0, 0.45), g)
    wing_box(W, 'Протектированный бак в крыле', TANKU[0] + 0.02, TANKU[1] - 0.02, 0.28, 0.63, 0.016, TANK, gt)
    p = np.array(W.pt((TANKU[0] + TANKU[1]) / 2, 0.45, 1, 0.01)); cyl('Заливная горловина', tuple(p), tuple(p + np.array([0, 0, 0.05])), 0.04, STL, seg=12, parent=gt)
    wing_box(W, 'Патронный ящик крыльевого пулемёта (300 патронов)', AMMOU[0] + 0.02, AMMOU[1] - 0.02, 0.29, 0.62, 0.02, AMMO, gt)
    zg = wz(GUNU) - 0.20; yg = side * GUNU
    gg = group('Крыльевой пулемёт 12,7 мм', (0.3, 0, -0.35), g)
    cyl('Ствол пулемёта', (-2.62, yg, zg), (-3.45, yg, zg), 0.016, GUN, seg=10, parent=gg)
    cyl('Кожух ствола', (-3.20, yg, zg), (-3.50, yg, zg), 0.03, GUN, seg=10, parent=gg)
    box('Ствольная коробка', (-3.78, yg, zg), (0.56, 0.11, 0.14), GUN, parent=gg)
    tube('Рукав подачи ленты', bez((-3.65, side * (GUNU - 0.25), wz(GUNU) - 0.02), (-3.70, side * (GUNU - 0.12), zg + 0.14), (-3.72, yg, zg + 0.08), 10), 0.03, AMMO, seg=8, parent=gg)
    boxes('Лафет пулемёта', [((-3.55, yg, zg + 0.09), (0.05, 0.10, 0.06)), ((-4.0, yg, zg + 0.09), (0.05, 0.10, 0.06))], STL, parent=gg)
    gm = group('Закрылок и элерон', (-0.35, side * 0.35, 0), g)
    ctrl(W, 'Закрылок', FLAP[0] + 0.01, FLAP[1], XH, 0.995, OD[0], GR[0], gm)
    split_surface(W, 'Элерон', AIL[0] + 0.01, AIL[1], XH, (3.4, 3.95), OD[0], gm)
    for u in (FLAP[0] + 0.3, (FLAP[0] + FLAP[1]) / 2, FLAP[1] - 0.2, AIL[0] + 0.25, (AIL[0] + AIL[1]) / 2, AIL[1] - 0.2):
        p = np.array(W.pt(u, 0.73, -1)); cyl('Кронштейн навески', tuple(p), tuple(p + np.array([-0.06, 0, -0.04])), 0.015, STL, parent=gm)
    gb = group('Ниша шасси и огни', (0, 0, -0.25), g)
    wing_box(W, 'Ниша основной опоры', WELL[0], WELL[1], WELL[2], WELL[3], 0.012, CAB, gb, nx=6, nu=3)
    revolve('Аэронавигационный огонь', [(3.86, 0.0), (3.88, 0.03), (3.98, 0.03), (4.01, 0.0)], (side * 5.86, wz(5.84)), NAVR if side > 0 else NAVG, seg=12, parent=gb)
    if side > 0:
        p = np.array(W.pt(4.9, 0.18, -1)); cyl('Приёмник воздушного давления', tuple(p + np.array([0, 0, 0.02])), (p[0] + 0.45, p[1], p[2] - 0.12), 0.012, STL, seg=8, parent=gb)
HS.append(('Крыло', WS[1].pt(3.7, 0.45, 1), 'Крыло ламинарного профиля: два лонжерона, вспомогательная стенка, нервюры и стрингеры. Между лонжеронами — протектированные баки, патронные ящики и ниши шасси, под консолями — гондолы пулемётов 12,7 мм.'))

# ---------------------------------------------------------------- радиаторы в корне крыла
g_rad = group('14 • Радиаторы и маслорадиаторы', (0.2, 0, -0.7))
for side in (1, -1):
    W = WS[side]; nm = 'левый' if side > 0 else 'правый'
    gr = group(f'Радиаторы, {nm} корень крыла', (0, side * 0.4, 0), g_rad)
    um = (RADU[0] + RADU[1]) / 2
    def rp(xc, f, ins=0.02): return W.pt(um, xc, f, ins)
    wing_box(W, 'Канал воздухозаборника', RADU[0] + 0.02, RADU[1] - 0.02, 0.02, 0.24, 0.02, DARK, gr, nx=6, nu=3)
    wing_box(W, 'Радиатор охлаждающей жидкости', RADU[0] + 0.02, RADU[1] - 0.02, 0.30, 0.42, 0.025, COOL, gr, nx=4, nu=3)
    wing_box(W, 'Маслорадиатор', RADU[0] + 0.02, RADU[1] - 0.02, 0.46, 0.56, 0.03, COOL, gr, nx=4, nu=3)
    for u in np.linspace(RADU[0] + 0.05, RADU[1] - 0.05, 9):
        a = np.array(W.pt(u, 0.30, 1, 0.03)); b = np.array(W.pt(u, 0.30, -1, 0.03))
        cyl('Трубки радиатора', tuple(a + np.array([0.003, 0, 0])), tuple(b + np.array([0.003, 0, 0])), 0.006, RADF, seg=6, parent=gr)
    wing_box(W, 'Выходной канал', RADU[0] + 0.02, RADU[1] - 0.02, 0.56, 0.64, 0.03, DARK, gr, nx=4, nu=3)
    pa = np.array(W.pt(um, 0.36, -1, 0.0)); cyl('Коллектор радиатора', tuple(pa + np.array([0, -side * 0.15, 0.04])), tuple(pa + np.array([0, side * 0.18, 0.04])), 0.03, PIPE, seg=10, parent=gr)
HS.append(('Радиаторы', WS[-1].pt(0.70, 0.02, 1), 'Радиатор охлаждающей жидкости и маслорадиатор стоят в корне каждой консоли. Воздух входит через щель в передней кромке и выходит через регулируемую створку снизу крыла.'))

# ---------------------------------------------------------------- оперение
g_emp = group('07 • Оперение', (-1.6, 0, 0.9))
FIN = [(2.25, 8.10, 1.80, 0, 0.11), (2.8, 8.415, 1.405, 0, 0.10), (3.3, 8.705, 1.04, 0, 0.095), (3.5, 8.82, 0.89, 0, 0.09), (3.65, 8.99, 0.62, 0, 0.085), (3.76, 9.17, 0.28, 0, 0.08)]
F = Surf(FIN, vertical=True)
XF = 0.71
gk = group('Киль', (0, 0, 0.35), g_emp)
F.spar('Передний лонжерон киля', 0.25, 2.25, 3.58, STL, parent=gk)
F.spar('Задний лонжерон киля', XF - 0.02, 2.25, 3.63, STL, parent=gk)
tube('Носовой пояс киля', [F.pt(u, 0.004, 1, 0.0) for u in np.linspace(2.25, 3.68, 12)], 0.009, FR, seg=8, parent=gk)
for u in np.arange(2.35, 3.67, 0.17): F.rib('Нервюра киля', float(u), 0.03, XF - 0.02, FR, parent=gk)
gr = group('Руль направления', (-0.3, 0, 0), g_emp)
split_surface(F, 'Руль направления', 2.27, 3.70, XF, (2.40, 2.85), OD[0], gr)
for u in (2.5, 3.05, 3.5):
    p = np.array(F.pt(u, XF - 0.01, 1)); cyl('Узел навески руля', (p[0], 0.03, p[2]), (p[0] - 0.07, 0.03, p[2]), 0.012, STL, seg=8, parent=gr)
ZS = 2.17
gst = group('Стабилизатор и рули высоты', (0, 0, 0.5), g_emp)
STAB = [(0.25, 7.89, 1.32, ZS, 0.11), (1.0, 8.06, 1.11, ZS, 0.10), (1.5, 8.17, 0.95, ZS, 0.095), (1.75, 8.24, 0.81, ZS, 0.09), (1.92, 8.36, 0.58, ZS, 0.085), (2.02, 8.57, 0.22, ZS, 0.08)]
TS = {}
XS = 0.71
for side in (1, -1):
    S = Surf(STAB, side=side); TS[side] = S
    S.spar('Передний лонжерон стабилизатора', 0.25, 0.25, 1.85, STL, parent=gst)
    S.spar('Задний лонжерон стабилизатора', XS - 0.02, 0.25, 1.80, STL, parent=gst)
    tube('Носовой пояс стабилизатора', [S.pt(u, 0.004, 1, 0.0) for u in np.linspace(0.25, 1.9, 10)], 0.008, FR, seg=8, parent=gst)
    for u in np.arange(0.35, 1.85, 0.17): S.rib('Нервюра стабилизатора', float(u), 0.03, XS - 0.02, FR, parent=gst)
    split_surface(S, 'Руль высоты', 0.27, 1.82, XS, (0.45, 0.95), OD[0], gst)
    for u in (0.4, 1.0, 1.6):
        p = np.array(S.pt(u, XS - 0.01, 1)); cyl('Узел навески руля высоты', (p[0], p[1], ZS), (p[0] - 0.06, p[1], ZS), 0.012, STL, seg=8, parent=gst)
revolve('Хвостовой огонь', [(9.89, 0.03), (9.94, 0.028), (9.965, 0.0)], (0, B.sec(9.89)[2]), WHT, seg=12, parent=g_emp)
ga_ = group('Антенна', (0, 0, 0.6), g_emp)
plate('Мачта антенны', [(-5.62, 0.0, 2.44), (-5.88, 0.0, 2.44), (-5.80, 0.0, 3.03), (-5.74, 0.0, 3.03)], 0.018, OD[1], normal=(0, 1, 0), parent=ga_)
tube('Антенный провод', [(-5.77, 0, 3.02), (-8.78, 0, 3.40)], 0.003, BLK, seg=4, parent=ga_)
cyl('Изолятор', (-8.68, 0, 3.387), (-8.75, 0, 3.397), 0.008, WHT, seg=6, parent=ga_)
HS.append(('Оперение', F.pt(3.0, 0.4, 1), 'Киль с рулём направления и стабилизатор с рулями высоты, на рулях триммеры. Силовой набор — лонжероны и нервюры.'))

# ---------------------------------------------------------------- шасси
g_gear = group('10 • Шасси', (0, 0, -1.2))
gn = group('Передняя опора', (0.5, 0, 0), g_gear)
SN = 0.86; RN = 0.24
ztop = bottom_z(1.02, 0.0) + 0.25
cyl('Узел поворота стойки', (-1.02, 0.12, ztop), (-1.02, -0.12, ztop), 0.03, STL, seg=12, parent=gn)
cyl('Цилиндр амортизатора передней опоры', (-1.02, 0, ztop), (-0.94, 0, 0.72), 0.05, GEAR, seg=16, parent=gn)
cyl('Шток амортизатора', (-0.945, 0, 0.74), (-0.91, 0, 0.52), 0.034, CHROME, seg=14, parent=gn)
box('Траверса вилки', (-0.91, 0, 0.50), (0.08, 0.24, 0.05), GEAR, parent=gn)
for sg in (1, -1):
    cyl('Вилка', (-0.91, sg * 0.105, 0.50), (-SN, sg * 0.105, RN), 0.02, GEAR, seg=10, parent=gn)
cyl('Ось колеса', (-SN, 0.12, RN), (-SN, -0.12, RN), 0.022, STL, seg=10, parent=gn)
wheel('Колесо передней опоры', (-SN, 0, RN), RN, 0.13, TYRE, HUB, parent=gn)
cyl('Шлиц-шарнир', (-0.99, 0, 0.78), (-1.06, 0, 0.66), 0.012, STL, seg=6, parent=gn); cyl('Шлиц-шарнир', (-1.06, 0, 0.66), (-0.93, 0, 0.55), 0.012, STL, seg=6, parent=gn)
cyl('Подкос передней опоры', (-0.97, 0, 0.92), (-1.30, 0, 1.03), 0.022, GEAR, seg=10, parent=gn)
cyl('Подкос передней опоры', (-1.30, 0, 1.03), (-1.68, 0, bottom_z(1.68, 0) + 0.06), 0.022, GEAR, seg=10, parent=gn)
cyl('Цилиндр уборки', (-1.0, 0.06, 1.12), (-1.6, 0.06, bottom_z(1.6, 0) + 0.12), 0.018, STL, seg=10, parent=gn)
zb0 = bottom_z(1.4, 0.0)
boxes('Ниша передней опоры', [((-1.35, 0.14, zb0 + 0.13), (0.95, 0.01, 0.24)), ((-1.35, -0.14, zb0 + 0.13), (0.95, 0.01, 0.24)), ((-1.35, 0, zb0 + 0.25), (0.95, 0.28, 0.01))], CAB, parent=gn)
for sg in (1, -1):
    gd = group('Створка передней опоры', (0, sg * 0.15, 0), gn)
    plate('Створка передней опоры', [(-0.92, sg * 0.15, bottom_z(0.92, 0.15) + 0.01), (-1.82, sg * 0.15, bottom_z(1.82, 0.15) + 0.01), (-1.80, sg * 0.20, bottom_z(1.82, 0.15) - 0.22), (-0.94, sg * 0.20, bottom_z(0.92, 0.15) - 0.22)],
          0.01, GR[1], normal=(0, 1, -0.2 * sg), parent=gd)
SG = 4.18; RW = 0.33; YG = 2.28
for side in (1, -1):
    gm = group('Основная опора ' + ('левая' if side > 0 else 'правая'), (0, side * 0.5, 0), g_gear)
    W = WS[side]; top = np.array(W.pt(YG, 0.46, -1, 0.03)); yl = side * YG
    cyl('Узел навески стойки', (top[0] + 0.10, yl, top[2] + 0.04), (top[0] - 0.10, yl, top[2] + 0.04), 0.035, STL, seg=12, parent=gm)
    cyl('Цилиндр амортизатора', (top[0], yl, top[2] + 0.04), (-SG + 0.02, yl, 0.78), 0.058, GEAR, seg=18, parent=gm)
    cyl('Шток амортизатора', (-SG + 0.02, yl, 0.80), (-SG, yl, 0.42), 0.040, CHROME, seg=16, parent=gm)
    box('Букса оси', (-SG, yl, 0.38), (0.12, 0.10, 0.10), GEAR, parent=gm)
    cyl('Полуось', (-SG, yl, RW), (-SG, side * (YG - 0.17), RW), 0.03, STL, seg=12, parent=gm)
    wheel('Колесо основной опоры', (-SG, side * (YG - 0.11), RW), RW, 0.17, TYRE, HUB, parent=gm)
    cyl('Тормозной барабан', (-SG, side * (YG - 0.035), RW), (-SG, side * (YG - 0.05), RW), 0.17, STL, seg=20, parent=gm)
    cyl('Шлиц-шарнир', (-SG + 0.01, yl + side * 0.06, 0.74), (-SG - 0.10, yl + side * 0.06, 0.60), 0.013, STL, seg=6, parent=gm)
    cyl('Шлиц-шарнир', (-SG - 0.10, yl + side * 0.06, 0.60), (-SG, yl + side * 0.06, 0.45), 0.013, STL, seg=6, parent=gm)
    br = np.array(W.pt(YG - 0.05, 0.64, -1, 0.03))
    cyl('Подкос основной опоры', (-SG + 0.01, yl, 0.98), (-SG - 0.25, yl, 1.08), 0.024, GEAR, seg=10, parent=gm)
    cyl('Подкос основной опоры', (-SG - 0.25, yl, 1.08), tuple(br), 0.024, GEAR, seg=10, parent=gm)
    bw = np.array(W.pt(WELL[0] + 0.2, 0.45, -1, 0.04))
    cyl('Цилиндр уборки', (-SG + 0.01, yl - side * 0.02, 1.05), tuple(bw), 0.02, STL, seg=10, parent=gm)
    zt = top[2] - 0.04
    plate('Щиток стойки', [(top[0] + 0.14, yl + side * 0.075, zt), (top[0] - 0.22, yl + side * 0.075, zt), (-SG - 0.18, yl + side * 0.075, 0.55), (-SG + 0.16, yl + side * 0.075, 0.55)], 0.012, GR[1],
          normal=(0, 1, 0), parent=gm)
    gd = group('Створка ниши', (0, -side * 0.2, -0.2), gm)
    a = np.array(W.pt(WELL[0] + 0.02, WELL[2] + 0.02, -1)); b = np.array(W.pt(WELL[1] - 0.6, WELL[2] + 0.02, -1))
    c = np.array(W.pt(WELL[1] - 0.6, WELL[3] - 0.02, -1)); dd = np.array(W.pt(WELL[0] + 0.02, WELL[3] - 0.02, -1))
    hinge = (a + dd) / 2
    pts = [a, b, c, dd]; drop = lambda p: tuple(np.array([p[0], hinge[1] + (p[1] - hinge[1]) * 0.15, p[2] - abs(p[1] - hinge[1]) * 0.98]))
    plate('Створка ниши колеса', [drop(p) for p in pts], 0.008, GR[1], normal=(0, 1, 0), parent=gd)
HS.append(('Шасси', (-SG, YG + 0.3, 0.7), 'Трёхопорное шасси с носовым колесом. Основные опоры с масляно-воздушными амортизаторами убираются в крыло к фюзеляжу, передняя — назад в нишу под редуктором.'))

# ---------------------------------------------------------------- воздушный винт Aeroproducts
g_prop = group('11 • Воздушный винт', (1.3, 0, 0))
SP = 0.25
revolve('Втулка винта', [(0.12, 0.09), (0.16, 0.14), (0.30, 0.16), (0.40, 0.13)], (0, ZH), STL, seg=28, parent=g_prop, cap0=True, cap1=True)
for k in range(4):
    a = math.radians(45 + k * 90)
    u = np.array([0, math.cos(a), math.sin(a)]); v = np.array([0, -math.sin(a), math.cos(a)]); ax = np.array([1.0, 0, 0])
    c0 = np.array([-SP, 0, ZH])
    cyl('Стакан лопасти', tuple(c0 + u * 0.10), tuple(c0 + u * 0.30), 0.07, STL, seg=18, parent=g_prop)
    prof = [(0.27, 0.15, 0.30, 1.25), (0.36, 0.23, 0.18, 1.08), (0.55, 0.28, 0.12, 0.90), (0.85, 0.29, 0.09, 0.72), (1.15, 0.28, 0.08, 0.58),
            (1.40, 0.25, 0.07, 0.49), (1.56, 0.205, 0.07, 0.44)]
    loft_blade('Лопасть', c0, u, v, ax, prof, PROP, parent=g_prop)
    loft_blade('Окраска законцовки', c0, u, v, ax, [(1.555, 0.207, 0.072, 0.44), (1.64, 0.15, 0.072, 0.41), (1.68, 0.06, 0.08, 0.40)], TIPY, parent=g_prop)
HS.append(('Воздушный винт', (-0.3, 0, ZH + 1.8), 'Четырёхлопастный винт Aeroproducts диаметром около 3,4 м. Через его полый вал проходит ствол 37-мм пушки.'))

# ---------------------------------------------------------------- подвесной бак под фюзеляжем
g_drop = group('15 • Подвесной бак', (0, 0, -0.9))
revolve('Подвесной бак 75 галлонов', [(2.70, 0.02), (2.85, 0.17), (3.30, 0.25), (3.90, 0.24), (4.30, 0.12), (4.45, 0.02)], (0, 0.62), GR[0], seg=32, parent=g_drop, cap0=True, cap1=True)
for s in (3.25, 3.75):
    box('Узел подвески бака', (-s, 0, 0.88), (0.06, 0.05, 0.10), STL, parent=g_drop)
for sg in (1, -1):
    cyl('Упор бака', (-3.5, sg * 0.05, 0.85), (-3.5, sg * 0.20, 0.79), 0.012, STL, seg=6, parent=g_drop)

# ---------------------------------------------------------------- обшивка
g_skin = group('12 • Обшивка', (0, 0, 0)); g_cut = group('13 • Обшивка разреза', (0, 0, 0))
BANDS = [(0.36, 0.62), (0.62, 0.97), (0.97, 1.58), (1.58, CANO[0]), (CANO[0], DOORS[0]), DOORS, (DOORS[1], 4.12), (4.12, CANO[1]), (CANO[1], ENG_END),
         (ENG_END, SPLIT), (SPLIT, 7.0), (7.0, 7.87), (7.87, 8.68), (8.68, 9.5), (9.5, 9.93)]
def cut_rule(s0, s1, nm): return nm.endswith('левая') and s0 >= 0.96 and s1 <= 9.51
HATCH = []
for sg in (1, -1):
    for nm, s0, s1, z0, z1 in (('Люк доступа к пулемётам', 1.0, 1.55, 1.95, 2.22), ('Люк доступа к редуктору', 0.66, 0.95, 1.55, 1.95),
                               ('Люк обслуживания мотора', 3.70, 4.70, 1.25, 1.80), ('Люк обслуживания мотора', 4.74, 5.55, 1.25, 1.80),
                               ('Люк радиостанции', 6.3, 6.85, 1.70, 2.05)):
        sm = (s0 + s1) / 2; a, b = sorted((th_at(sm, z0, sg), th_at(sm, z1, sg)))
        HATCH.append((nm, s0, s1, a, b))
for nm, s0, s1, a0 in (('Люк оборудования снизу', 5.7, 6.15, 0.35),):
    HATCH.append((nm, s0, s1, 1.5 * PI - a0, 1.5 * PI + a0))
FP = []; k = 0
for (s0, s1) in BANDS:
    for nm, t0, t1 in QUAD:
        pieces = [(t0, t1, 'Панель')]
        top = nm.startswith('верх')
        if CANO[0] <= s0 + 1e-6 and s1 <= CANO[1] + 1e-6 and top:
            if (s0, s1) == DOORS:
                pieces = [(t0, DOOR_TH, 'Панель'), (DOOR_TH, CAB_TH[0], 'Автомобильная дверь')] if t0 == 0 else [(CAB_TH[1], PI - DOOR_TH, 'Автомобильная дверь'), (PI - DOOR_TH, t1, 'Панель')]
            else:
                pieces = [(t0, CAB_TH[0], 'Панель')] if t0 == 0 else [(CAB_TH[1], t1, 'Панель')]
        for a0, a1, kind in pieces:
            k += 1
            p = np.array(B.pt((s0 + s1) / 2, (a0 + a1) / 2)); w, h, zc = B.sec((s0 + s1) / 2)
            v = p - np.array([-(s0 + s1) / 2, 0, zc]); v[0] = 0; v = v / max(np.linalg.norm(v), 1e-6) * (0.45 if kind == 'Панель' else 0.8)
            if s0 >= SPLIT - 1e-6: v = v + np.array([-0.7, 0, 0])
            mats = (OD if top else GR)
            side = 1 if nm.endswith('левая') else -1
            name = f'Панель фюзеляжа {k}: {nm} сторона, s {s0:.2f}–{s1:.2f} м' if kind == 'Панель' else f'Автомобильная дверь {"левая" if side > 0 else "правая"}'
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and cut_rule(s0, s1, nm): continue
                o = B.patch(name, s0, s1, a0, a1, mats[k % 2] if kind == 'Панель' else OD[0], parent=root, explode=v, gap=0.006,
                            nt=max(6, int((a1 - a0) * 26) + 2), ns=max(4, int((s1 - s0) / 0.05) + 2))
                FP.append((o, s0, s1, a0, a1, nm, cut))
                if kind == 'Автомобильная дверь':
                    # опускное стекло двери, рамка, ручка и ручка стеклоподъёмника
                    wt0, wt1 = (0.03, ROOF) if side > 0 else (PI - ROOF, PI - 0.03)
                    Bc.patch('Опускное стекло двери', s0 + 0.03, s1 - 0.03, wt0, wt1, GL, ns=10, nt=10, parent=o)
                    for sx in (s0 + 0.02, s1 - 0.02):
                        Bc.ring('Рамка стекла двери', sx, 0.03, 0.03, STL, th0=wt0, th1=wt1, seg=10, parent=o)
                    Bc.stringer('Рамка стекла двери', wt1 if side > 0 else wt0, s0 + 0.02, s1 - 0.02, STL, h=0.03, b=0.03, parent=o)
                    for tt in np.linspace(a0 + 0.02, a1 - 0.02, 2):
                        B.stringer('Обвязка двери', tt, s0 + 0.01, s1 - 0.01, DOOR, h=-0.004, b=0.025, parent=o)
                    hp = np.array(B.pt(s1 - 0.12, (a0 + a1) / 2, -0.012))
                    box('Ручка двери', tuple(hp), (0.12, 0.03, 0.025), STL, parent=o)
                    for sx in (s0 + 0.15, s1 - 0.25):
                        hq = np.array(B.pt(sx, a0 if side > 0 else a1, -0.006)); cyl('Петля двери', tuple(hq + np.array([0.04, 0, 0])), tuple(hq - np.array([0.04, 0, 0])), 0.012, STL, seg=8, parent=o)
                    ip = np.array(B.pt((s0 + s1) / 2, (a0 + a1) / 2, 0.05))
                    cyl('Ручка стеклоподъёмника', tuple(ip), tuple(ip - np.array([0, side * 0.04, 0])), 0.03, BLK, seg=10, parent=o)
                for hn, h0, h1, ha, hb in HATCH:
                    for off in (0, -2 * PI, 2 * PI):
                        x0, x1 = max(s0 + 0.01, h0), min(s1 - 0.01, h1); y0, y1 = max(a0 + 0.01, ha + off), min(a1 - 0.01, hb + off)
                        if x1 - x0 > 0.04 and y1 - y0 > 0.03:
                            B.patch(hn, x0, x1, y0, y1, DOOR if top else DOORG, inset=-0.0035, ns=4, nt=max(4, int((y1 - y0) * 18) + 2), parent=o)
                # заклёпочные швы по шпангоутам
                items = []
                for fs in FR_S:
                    if s0 + 0.03 < fs < s1 - 0.03:
                        rr = B.sec(fs)[0] / 2
                        for th in np.linspace(a0 + 0.03, a1 - 0.03, max(3, int((a1 - a0) * rr / 0.055))):
                            q = np.array(B.pt(fs, th, -0.001)); n_ = q - np.array([-fs, 0, B.sec(fs)[2]]); n_[0] = 0; n_ /= max(np.linalg.norm(n_), 1e-6)
                            items.append((tuple(q - n_ * 0.002), tuple(q + n_ * 0.0025), 0.0055))
                if items: cyls('Заклёпки', items, mats[0] if kind == 'Панель' else OD[0], seg=4, parent=o, smooth=True)
# выхлопные патрубки проходят сквозь обшивку: вокруг них — экраны
for root, cut in ((g_skin, False), (g_cut, True)):
    for sg in (1, -1):
        if cut and sg > 0: continue
        a, b = sorted((th_at(4.2, 1.86, sg), th_at(4.2, 2.10, sg)))
        B.patch('Жаростойкий экран у патрубков', 3.55, 4.82, a, b, SOOT, inset=-0.004, ns=12, nt=6, parent=root, explode=(0, sg * 0.5, 0))
# бортовой номер «23»
def digits(txt, s_c, zc_, hgt, side, parent):
    G = {'0': [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 0)]], '1': [[(0.5, 0), (0.5, 2)], [(0.2, 1.7), (0.5, 2)]], '2': [[(0, 2), (1, 2), (1, 1), (0, 1), (0, 0), (1, 0)]],
         '3': [[(0, 2), (1, 2), (1, 0), (0, 0)], [(0.2, 1), (1, 1)]], '4': [[(0, 2), (0, 1), (1, 1)], [(0.8, 2), (0.8, 0)]], '5': [[(1, 2), (0, 2), (0, 1), (1, 1), (1, 0), (0, 0)]],
         '7': [[(0, 2), (1, 2), (0.4, 0)]], '6': [[(1, 2), (0, 2), (0, 0), (1, 0), (1, 1), (0, 1)]], '8': [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 0)], [(0, 1), (1, 1)]], '9': [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 1), (1, 1)]]}
    sc = hgt / 2; cw = 1.0 * sc; gapc = 0.55 * sc; wst_ = 0.14 * hgt
    n = len(txt); total = n * cw + (n - 1) * gapc
    V = []; Fc = []
    def surf(s, z): return B.pt(s, th_at(s, z, side), -0.007)
    for i, ch in enumerate(txt):
        x0 = -total / 2 + i * (cw + gapc)
        for strk in G[ch]:
            for (a, b), (c, d) in zip(strk[:-1], strk[1:]):
                P0 = np.array([x0 + a * cw, (b - 1) * sc]); P1 = np.array([x0 + c * cw, (d - 1) * sc])
                dv = P1 - P0; L = np.linalg.norm(dv); dv /= L; nv = np.array([-dv[1], dv[0]])
                P0 = P0 - dv * wst_ / 2; P1 = P1 + dv * wst_ / 2
                m = max(2, int(L / 0.05) + 2); base = len(V)
                for t in np.linspace(0, 1, m):
                    for o in (-1, 1):
                        q = P0 + (P1 - P0) * t + nv * o * wst_ / 2
                        sx = s_c + q[0] * (1 if side > 0 else -1)
                        V.append(surf(sx, zc_ + q[1]))
                for j in range(m - 1):
                    a_ = base + 2 * j; Fc.append((a_, a_ + 2, a_ + 3, a_ + 1))
                nb = len(V); V += V[base:nb]
                Fc += [tuple(x + nb - base for x in f[::-1]) for f in Fc[-(m - 1):]]
    return mesh('Бортовой номер', V, Fc, WHT, parent, smooth=False)
for o, s0, s1, a0, a1, nm, cut in FP:
    if nm.startswith('верх') and o.name.startswith('Панель'):
        side = 1 if nm.endswith('левая') else -1
        if abs(s0 - 0.97) < 0.01: digits('23', 1.28, 1.86, 0.30, side, o)
        if abs(s0 - SPLIT) < 0.01:
            th = th_at(6.62, 1.80, side); c = np.array(B.pt(6.62, th)); nrm = c - np.array([-6.62, 0, B.sec(6.62)[2]]); nrm[0] = 0
            red_star('Звезда', c, nrm, (0, 0, 1), 0.30, o)
# воздухозаборник карбюратора за кабиной
for root, cut in ((g_skin, False), (g_cut, True)):
    Bs = Body([(4.72, 0.16, 0.05, 2.43), (4.85, 0.24, 0.30, 2.44), (5.25, 0.25, 0.27, 2.43), (5.70, 0.10, 0.04, 2.42)], p=2.4, n=60)
    o = Bs.patch('Воздухозаборник карбюратора', 4.74, 5.70, 0, PI, OD[0], ns=16, nt=16, parent=root, explode=(0, 0, 0.6))
    V = [Bs.pt(4.80, t, 0.012) for t in np.linspace(0.05, PI - 0.05, 14)]
    mesh('Вход воздухозаборника', V + [(-4.80, 0, 2.45)], [(14, j + 1, j) for j in range(13)], DARK, parent=o, smooth=False)
    Bs.ring('Губа воздухозаборника', 4.80, 0.012, 0.02, STL, th0=0.05, th1=PI - 0.05, seg=16, parent=o)
# кок винта
def spinner(name, a0, a1, parent):
    prof = spline([(0.0, 0.045), (0.04, 0.11), (0.12, 0.20), (0.24, 0.27), (0.34, 0.305), (0.38, 0.31)], 18)
    full = a1 - a0 >= 2 * PI - 1e-6; seg = 40
    aa = np.linspace(a0, a1, seg, endpoint=not full); m = len(aa)
    V = [(-s, r * math.cos(a), ZH + r * math.sin(a)) for s, r in prof for a in aa]
    o = mesh(name, V, grid_faces(len(prof), m, closed_m=full), OD[0], parent, explode=(1.3, 0, 0))
    # прорези под лопасти
    for kk in range(4):
        a = math.radians(45 + kk * 90)
        if not full and not (a0 <= a <= a1): continue
        c = np.array([-SP, 0.30 * math.cos(a), ZH + 0.30 * math.sin(a)])
        cyl('Прорезь под лопасть', tuple(c), tuple(c + np.array([0, 0.012 * math.cos(a), 0.012 * math.sin(a)])), 0.075, DARK, seg=14, parent=o)
    return o
spinner('Кок винта', 0, 2 * PI, g_skin); spinner('Кок винта (правая половина)', PI / 2, 1.5 * PI, g_cut)
# крыло
for side in (1, -1):
    W = WS[side]; nmS = 'левая' if side > 0 else 'правая'
    SP_ = [(0.45, RADU[1]), (RADU[1], WELL[1]), (WELL[1], 3.0), (3.0, 4.5), (4.5, 5.6)]
    for i, (u0, u1) in enumerate(SP_):
        for face in (1, -1):
            fn = 'верхняя' if face > 0 else 'нижняя'
            mats = OD if face > 0 else GR
            ex = W.normal((u0 + u1) / 2, 0.4, face) * 0.5 + np.array([0, side * 0.9, 0])
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and side > 0 and face > 0: continue
                title = f'Обшивка крыла: {nmS} консоль, {fn} панель {i+1}'
                if i == 1 and face < 0:      # вырез под нишу основной опоры
                    p = W.patch(title, u0, u1, 0.0, WELL[2], face, mats[i % 2], nx=12, parent=root, explode=ex, gap=0.004)
                    W.patch(title, u0, u1, WELL[3], XH, face, mats[i % 2], nx=6, parent=p, gap=0.004)
                    W.patch(title, u0, WELL[0], WELL[2], WELL[3], face, mats[i % 2], nx=8, nu=2, parent=p)
                elif i == 0:                 # корень: щель воздухозаборника в носке и створка выхода снизу
                    p = W.patch(title, u0, u1, 0.07, XH if face > 0 else 0.56, face, mats[i % 2], nx=24, parent=root, explode=ex, gap=0.004)
                    W.patch('Губа воздухозаборника', RADU[0] + 0.02, RADU[1] - 0.02, 0.05, 0.075, face, STL, nx=3, nu=3, parent=p)
                    W.patch(title, u0, RADU[0] + 0.02, 0.0, 0.08, face, mats[i % 2], nx=6, nu=2, parent=p)
                    W.patch(title, RADU[1] - 0.02, u1, 0.0, 0.08, face, mats[i % 2], nx=6, nu=2, parent=p)
                    if face < 0:
                        W.patch(title, u0, u1, 0.64, XH, face, mats[i % 2], nx=4, parent=p)
                        # открытая створка выхода воздуха
                        a = np.array(W.pt(RADU[0] + 0.03, 0.56, -1)); b = np.array(W.pt(RADU[1] - 0.03, 0.56, -1))
                        c2 = b + np.array([-0.20, 0, -0.07]); d2 = a + np.array([-0.20, 0, -0.07])
                        plate('Створка выхода воздуха радиатора', [tuple(a), tuple(b), tuple(c2), tuple(d2)], 0.008, GR[0], normal=(0.3, 0, -1), parent=p)
                else:
                    p = W.patch(title, u0, u1, 0.0, XH, face, mats[(i + (face > 0)) % 2], nx=30, parent=root, explode=ex, gap=0.004)
                if i == 4: W.patch(f'Обшивка крыла: {nmS} консоль, законцовка', u1 - 0.004, 5.84, 0.0, 0.985, face, mats[0], nx=16, nu=4, parent=p)
                if face > 0 and i == 3:
                    um = (TANKU[0] + TANKU[1]) / 2
                    W.patch('Лючок горловины бака', um - 0.06, um + 0.06, 0.41, 0.49, face, DOOR, nx=3, nu=2, inset=-0.003, parent=p)
                if face < 0 and i == 2:
                    W.patch('Люк патронного ящика', AMMOU[0] + 0.05, AMMOU[1] - 0.05, 0.32, 0.58, face, DOORG, nx=6, nu=3, inset=-0.003, parent=p)
                if face < 0 and i == 3:
                    W.patch('Люк бака', TANKU[0] + 0.08, TANKU[1] - 0.08, 0.32, 0.58, face, DOORG, nx=6, nu=3, inset=-0.003, parent=p)
                    red_star('Звезда', np.array(W.pt(4.15, 0.36, face)), W.normal(4.15, 0.36, face), (1, 0, 0), 0.38, p)
                # заклёпки по нервюрам и лонжеронам
                items = []
                for u in RIBS:
                    if u0 + 0.03 < u < u1 - 0.03:
                        for xc in np.linspace(0.06, 0.70, 12):
                            q = np.array(W.pt(u, xc, face)); nn = np.array(W.normal(u, xc, face)); items.append((tuple(q - nn * 0.002), tuple(q + nn * 0.0025), 0.0055))
                for xc in (0.25, 0.66):
                    for u in np.linspace(u0 + 0.04, u1 - 0.04, max(2, int((u1 - u0) / 0.07))):
                        q = np.array(W.pt(u, xc, face)); nn = np.array(W.normal(u, xc, face)); items.append((tuple(q - nn * 0.002), tuple(q + nn * 0.0025), 0.0055))
                if items: cyls('Заклёпки', items, mats[0], seg=4, parent=p, smooth=True)
    # гондола пулемёта
    for root, cut in ((g_skin, False), (g_cut, True)):
        zg = wz(GUNU) - 0.20; yg = side * GUNU
        o = revolve('Гондола пулемёта', [(2.70, 0.035), (2.80, 0.07), (3.05, 0.095), (3.70, 0.10), (4.05, 0.07), (4.25, 0.02)], (yg, zg), GR[1], seg=20, parent=root, cap1=True, explode=(0, 0, -0.5))
        top = np.array(W.pt(GUNU, 0.3, -1))
        plate('Пилон гондолы', [(-2.95, yg, zg + 0.08), (-4.1, yg, zg + 0.06), (-4.1, yg, top[2] + 0.04), (-3.0, yg, top[2] + 0.04)], 0.03, GR[1], normal=(0, 1, 0), parent=o)
        cyl('Срез гондолы', (-2.70, yg, zg), (-2.72, yg, zg), 0.036, DARK, seg=14, parent=o)
for p, face, cut in skin_surface(F, 'Обшивка киля', [(2.25, 3.70)], XF, OD, g_skin, g_cut, cut_faces=(1,), tip=3.76, nx=24):
    red_star('Звезда', np.array(F.pt(2.95, 0.38, face)), np.array((0, face, 0)), (0, 0, 1), 0.27, p)
for side in (1, -1):
    for p, face, cut in skin_surface(TS[side], f'Обшивка стабилизатора: {"левая" if side > 0 else "правая"} половина', [(0.25, 1.85)], XS, OD, g_skin, g_cut,
                                     cut_faces=((1,) if side > 0 else ()), tip=2.02, nx=18):
        if face < 0:
            p.data.materials[0] = GR[0]
            for ch in p.children: ch.data.materials[0] = GR[0]
HS.append(('Обшивка и окраска', B.pt(7.4, math.radians(25)), 'Оливковый верх и серый низ, как у самолётов, полученных по ленд-лизу; красные звёзды с белой окантовкой и белый бортовой номер. В режиме «Разрез» снят левый борт и верх левой консоли.'))

KEEP = ('Силовой набор фюзеляжа', 'Кабина и двери', 'Редуктор и вал', 'Пушка 37 мм', 'Мотор Allison V-1710', 'Радиаторы', 'Крыло', 'Шасси')
HS = [h for h in HS if h[0] in KEEP]
tri_report()
finish(OUT, 'p-63', HS, {'15 • Подвесной бак'}, 'p-63')
