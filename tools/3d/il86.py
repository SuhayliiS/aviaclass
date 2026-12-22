# Ил-86: первый советский широкофюзеляжный пассажирский самолёт ОКБ С. В. Ильюшина (1976), четыре ТРДД НК-86 на пилонах под крылом.
# Конструктивная модель со съёмной обшивкой. Обводы сняты с чертежа трёх видов «Форсажа» (18,33 px/м по размаху 48,06 м,
# длина приведена к 59,54 м), компоновка палуб — по схеме салонов и разрезу; положение дверей нижней палубы сверено
# с чертежом бокового вида (s ≈ 9,6; 32,7; 41,6 м). Расстановка шпангоутов и кресел учебная.
# Запуск: python3 il86.py -- <папка вывода>
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from jetlib import reset, mat, spline
from structlib import *

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/il86'
os.makedirs(OUT, exist_ok=True)
reset()

WHITE = [mat('Окраска: белый верх', (0.92, 0.92, 0.91), 0.05, 0.35), mat('Окраска: белый верх, лист 2', (0.89, 0.89, 0.88), 0.05, 0.38)]
METAL = [mat('Обшивка', (0.74, 0.75, 0.77), 0.82, 0.32), mat('Обшивка, лист 2', (0.68, 0.69, 0.71), 0.82, 0.36), mat('Обшивка, лист 3', (0.78, 0.78, 0.77), 0.8, 0.3)]
GREY = [mat('Окраска: серый низ', (0.62, 0.64, 0.66), 0.3, 0.45), mat('Окраска: серый низ, лист 2', (0.58, 0.60, 0.62), 0.3, 0.48)]
BLUE = mat('Окраска: синяя полоса', (0.08, 0.20, 0.52), 0.1, 0.4)
RED = mat('Окраска: флаг', (0.70, 0.08, 0.07), 0.05, 0.5)
WIN = mat('Иллюминатор', (0.08, 0.10, 0.13), 0.2, 0.15)
FR = mat('Силовой набор (грунт)', (0.46, 0.52, 0.40), 0.15, 0.6)
STL = mat('Сталь', (0.42, 0.43, 0.45), 0.9, 0.35)
CHROME = mat('Хромированный шток', (0.86, 0.87, 0.88), 1.0, 0.12)
ENG = mat('Двигатель', (0.36, 0.35, 0.33), 0.85, 0.42)
HOT = mat('Горячая часть', (0.47, 0.38, 0.30), 0.8, 0.45)
FAN = mat('Вентилятор', (0.20, 0.20, 0.22), 0.8, 0.4)
ALU = mat('Корпус компрессора', (0.60, 0.61, 0.62), 0.9, 0.3)
UNIT = mat('Агрегаты двигателя', (0.30, 0.34, 0.30), 0.4, 0.55)
PIPE = mat('Трубопроводы', (0.70, 0.55, 0.30), 0.9, 0.35)
CAB = mat('Кабина', (0.36, 0.43, 0.42), 0.1, 0.65)
DIAL = mat('Шкалы приборов', (0.86, 0.86, 0.80), 0.0, 0.5)
LAMP = mat('Табло и сигнальные лампы', (0.95, 0.65, 0.15), 0.0, 0.4)
FLOOR = mat('Пол салона', (0.35, 0.30, 0.26), 0.0, 0.8)
SEATM = mat('Обивка кресел', (0.20, 0.30, 0.50), 0.0, 0.8)
SEATF = mat('Каркасы кресел', (0.55, 0.56, 0.58), 0.6, 0.4)
COVER = mat('Чехлы подголовников', (0.93, 0.93, 0.90), 0.0, 0.8)
SEAT = mat('Кресла экипажа', (0.24, 0.22, 0.20), 0.2, 0.6)
BLK = mat('Приборная доска', (0.06, 0.06, 0.07), 0.1, 0.5)
TYRE = mat('Шина', (0.05, 0.05, 0.05), 0.0, 0.85)
HUB = mat('Колёсный диск', (0.55, 0.56, 0.58), 0.7, 0.4)
GEAR = mat('Стойки шасси', (0.62, 0.63, 0.65), 0.9, 0.28)
PART = mat('Перегородки', (0.80, 0.78, 0.72), 0.0, 0.7)
TANK = mat('Кессон-бак', (0.45, 0.33, 0.20), 0.0, 0.8)
DARK = mat('Канал воздухозаборника', (0.10, 0.10, 0.11), 0.2, 0.7)
WELL = mat('Ниши шасси', (0.30, 0.33, 0.30), 0.3, 0.7)
DOOR = mat('Контур двери', (0.80, 0.81, 0.82), 0.3, 0.4)
CARGO = mat('Багажные контейнеры', (0.55, 0.50, 0.40), 0.2, 0.7)
STAIR = mat('Лестницы', (0.50, 0.42, 0.33), 0.1, 0.7)
TXT = mat('Надписи', (0.03, 0.09, 0.30), 0.0, 0.5)
TREAD = mat('Ступени трапа', (0.25, 0.26, 0.27), 0.5, 0.6)
HS = []
BOXF = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]

class CSurf(Surf):
    """Поверхность с более редкой сеткой по размаху (самолёт большой, бережём треугольники)."""
    def patch(self, name, u0, u1, x0, x1, face, material, nu=None, **kw):
        return Surf.patch(self, name, u0, u1, x0, x1, face, material, nu=nu or max(2, int(abs(u1 - u0) / 0.45) + 2), **kw)
    def solid(self, name, u0, u1, x0, x1, material, nu=None, **kw):
        return Surf.solid(self, name, u0, u1, x0, x1, material, nu=nu or max(2, int(abs(u1 - u0) / 0.6) + 2), **kw)
SK = 59.54 / 58.86          # приведение продольных размеров чертежа к длине 59,54 м

# ---------------------------------------------------------------- вспомогательные построители
def boxes(name, items, material, parent=None, explode=None):
    """Много параллелепипедов одним объектом: items=[(центр, размер)] или [(центр, размер, поворот вокруг Y)]."""
    V = []; F = []
    for it in items:
        (cx, cy, cz), (sx, sy, sz) = it[0], it[1]; ry = it[2] if len(it) > 2 else 0.0
        b = len(V); sx, sy, sz = sx / 2, sy / 2, sz / 2; cr, sr = math.cos(ry), math.sin(ry)
        V += [(cx + x * cr + z * sr, cy + y, cz - x * sr + z * cr) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
        F += [tuple(b + i for i in f) for f in BOXF]
    return mesh(name, V, F, material, parent, smooth=False, explode=explode)

def quads(name, items, material, parent=None):
    """Набор шестигранников, заданных 8 вершинами (нижняя грань a0..a3, верхняя b0..b3)."""
    V = []; F = []
    for pts in items:
        b = len(V); V += [tuple(p) for p in pts]
        F += [(b, b + 3, b + 2, b + 1), (b + 4, b + 5, b + 6, b + 7)] + [(b + k, b + (k + 1) % 4, b + 4 + (k + 1) % 4, b + 4 + k) for k in range(4)]
    return mesh(name, V, F, material, parent, smooth=False)

def rods(name, items, material, parent=None, seg=8):
    """Много цилиндров одним объектом: items=[(p1, p2, r)]."""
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
    return mesh(name, V, F, material, parent, smooth=True)

def discs(name, items, material, parent=None, n=12):
    """Плоские диски: items=[(центр, нормаль, радиус)] — шкалы приборов, иллюминаторы."""
    V = []; F = []
    for c, nrm, r in items:
        c = np.array(c, float); nrm = np.array(nrm, float); nrm /= np.linalg.norm(nrm)
        a = np.array([0, 0, 1.0]) if abs(nrm[2]) < 0.9 else np.array([1.0, 0, 0]); u = np.cross(nrm, a); u /= np.linalg.norm(u); v = np.cross(nrm, u)
        b = len(V); V.append(tuple(c))
        V += [tuple(c + r * (math.cos(t) * u + math.sin(t) * v)) for t in np.linspace(0, 2 * PI, n, endpoint=False)]
        F += [(b, b + 1 + k, b + 1 + (k + 1) % n) for k in range(n)]
    return mesh(name, V, F, material, parent, smooth=False)

def tube(name, pts, r, material, seg=10, parent=None):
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
    return mesh(name, V, F, material, parent)

def blades(name, rows, material, parent=None, thick=0.012):
    """Венцы лопаток: rows=[(s, ось (y,z), r0, r1, n, хорда, угол установки)]. Все венцы — один объект."""
    V = []; F = []
    for s, (y0, z0), r0, r1, n, chord, stg in rows:
        c = np.array([-s, y0, z0])
        for k in range(n):
            a = 2 * PI * k / n
            er = np.array([0, math.cos(a), math.sin(a)]); et = np.array([0, -math.sin(a), math.cos(a)])
            b = len(V)
            for rr, st in ((r0, stg + 0.25), (r1, stg - 0.2)):      # закрутка лопатки
                cd = np.array([-math.cos(st), 0, 0]) + et * math.sin(st); nd = np.cross(cd, er)
                for cc in (-chord / 2, chord / 2): V.append(tuple(c + er * rr + cd * cc))
            F.append((b, b + 1, b + 3, b + 2))                      # тонкая пластина (материал двусторонний)
    return mesh(name, V, F, material, parent, smooth=False)

def rot(p, c, ax, ang):
    """Поворот точки p вокруг оси (точка c, направление ax) на угол ang (Родриг)."""
    p = np.array(p, float) - c; k = np.array(ax, float); k /= np.linalg.norm(k)
    return c + p * math.cos(ang) + np.cross(k, p) * math.sin(ang) + k * np.dot(k, p) * (1 - math.cos(ang))

def body_door(Bd, name, s0, s1, th0, th1, hinge, ang, material, parent, ns=5, nt=5, thick=0.035):
    """Створка по форме обшивки: участок поверхности тела Bd, повёрнутый вокруг шарнира hinge=(точка, ось).
    Из двух направлений поворота выбирается то, при котором створка опускается вниз."""
    G = [(s, th) for s in np.linspace(s0, s1, ns) for th in np.linspace(th0, th1, nt)]
    base = [np.array(Bd.pt(s, th, -0.012)) for s, th in G] + [np.array(Bd.pt(s, th, thick)) for s, th in G]
    c = np.array(hinge[0], float); best = None
    for a in (ang, -ang):
        P = [rot(p, c, hinge[1], a) for p in base]
        zc = np.mean([p[2] for p in P])
        if best is None or zc < best[0]: best = (zc, P)
    P = best[1]; m = ns * nt
    F = grid_faces(ns, nt, flip=True) + [tuple(m + i for i in f[::-1]) for f in grid_faces(ns, nt, flip=True)]
    ring = [i * nt for i in range(ns)] + [(ns - 1) * nt + j for j in range(1, nt)] + [i * nt + nt - 1 for i in range(ns - 2, -1, -1)] + [j for j in range(nt - 2, 0, -1)]
    for k in range(len(ring)):
        a, b = ring[k], ring[(k + 1) % len(ring)]; F.append((a, b, m + b, m + a))
    return mesh(name, [tuple(p) for p in P], F, material, parent, smooth=True)

def th_at(Bd, s, z, side=1):
    lo, hi = -PI / 2, PI / 2
    for _ in range(40):
        m = (lo + hi) / 2
        if Bd.pt(s, m)[2] < z: lo = m
        else: hi = m
    return m if side > 0 else PI - m

# ---------------------------------------------------------------- надписи (штриховой шрифт, плоская геометрия на обшивке)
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
    'И': lambda x, H: [([(x, H), (x, 0), (x + 0.62 * H, H), (x + 0.62 * H, 0)], False)],
    '-': lambda x, H: [([(x + 0.04 * H, 0.45 * H), (x + 0.38 * H, 0.45 * H)], False)],
    '4': lambda x, H: [([(x + 0.46 * H, 0), (x + 0.46 * H, H), (x, 0.3 * H), (x + 0.62 * H, 0.3 * H)], False)],
    '0': lambda x, H: [(_arc(x + 0.31 * H, 0.5 * H, 0.29 * H, 0.5 * H, 0, 360, 20)[:-1], True)],
    '8': lambda x, H: [(_arc(x + 0.31 * H, 0.76 * H, 0.24 * H, 0.24 * H, 0, 360, 16)[:-1], True), (_arc(x + 0.31 * H, 0.27 * H, 0.29 * H, 0.27 * H, 0, 360, 18)[:-1], True)],
    '6': lambda x, H: [(_arc(x + 0.31 * H, 0.3 * H, 0.29 * H, 0.3 * H, 0, 360, 18)[:-1], True), (_arc(x + 0.31 * H, 0.5 * H, 0.29 * H, 0.5 * H, 60, 190, 12), False)],
}

def text_on(Bd, txt, side, s0, zc, H, sw, parent, mt, lift=0.012, name='Надпись'):
    """Надпись штрихами на борту тела Bd: s0 — начало строки со стороны носа, zc — середина строки по высоте.
    На правом борту порядок знаков зеркалится, чтобы надпись читалась слева направо с обеих сторон самолёта."""
    x = 0.0; gl = []
    for ch in txt:
        gl.append(GLYPH[ch](x, H)); x += GW.get(ch, 0.62) * H + 0.22 * H
    tw = x - 0.22 * H
    V = []; Fc = []
    for g_ in gl:
        for P, cl in g_:
            Q = [(px, py - H / 2) for px, py in P]; Q2 = []
            for (ax_, ay_), (bx_, by_) in zip(Q[:-1] + ([Q[-1]] if cl else []), Q[1:] + ([Q[0]] if cl else [])):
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


# ---------------------------------------------------------------- фюзеляж (s, ширина, верх, низ) по чертежу; сечение приведено к 6,08 м
RAW = [(0.05, 0.50, 4.72, 4.40), (0.5, 2.00, 5.20, 3.85), (1.0, 3.00, 5.56, 3.33), (2.0, 4.31, 6.22, 2.67), (3.0, 5.18, 6.76, 2.24),
       (4.0, 5.84, 7.26, 1.96), (5.0, 6.16, 7.53, 1.80), (6.0, 6.27, 7.75, 1.64), (7.0, 6.27, 7.86, 1.56), (8.5, 6.27, 7.91, 1.53),
       (38.5, 6.27, 7.91, 1.53), (40.0, 6.16, 7.91, 1.64), (41.0, 6.06, 7.91, 1.69), (42.0, 5.84, 7.91, 1.80), (43.0, 5.62, 7.91, 1.91),
       (44.0, 5.29, 7.90, 2.02), (45.0, 5.00, 7.88, 2.18), (47.0, 4.31, 7.80, 2.56), (49.0, 3.60, 7.70, 3.11), (51.0, 2.85, 7.58, 3.60),
       (53.0, 2.10, 7.45, 4.26), (55.0, 1.45, 7.30, 5.02), (57.0, 0.95, 7.17, 5.89), (58.2, 0.70, 7.10, 6.45), (58.86, 0.50, 7.05, 6.65)]
ZM = 4.72; KZ = 0.965; KW = 0.97
B = Body([(s * SK, w * KW, (t - b) * KZ, ZM + ((t + b) / 2 - ZM) * KZ) for s, w, t, b in RAW], p=2.05)
LEN = 58.86 * SK
ZC = B.sec(20)[2]; ZFL = 4.60; ZLD = 2.05
SPLIT = 47.6                       # задняя гермостенка
STRONG_AT = (5.7, 8.1, 19.8, 25.8, 32.0, 33.4, 41.6, SPLIT, 50.6, 53.6)
# шаг шпангоутов в модели 1 м (на самолёте вдвое чаще) — чтобы в разрезе читались салоны
FR_S = sorted({round(float(x), 2) for x in np.arange(1.5, 58.6, 1.0) if min(abs(x - a) for a in STRONG_AT) > 0.45} | {1.5} | set(STRONG_AT))
STRONG = set(STRONG_AT)
g_fus = group('01 • Фюзеляж: носовая и средняя часть', (0, 0, 0))
g_tail = group('02 • Хвостовая часть фюзеляжа', (-2.0, 0, 0))
f1 = group('Шпангоуты носовой и средней части', (0, 0, 0), g_fus); f2 = group('Стрингеры фюзеляжа', (0, 0, 0), g_fus)
f3 = group('Шпангоуты хвостовой части', (0, 0, 0), g_tail); f4 = group('Стрингеры хвостовой части', (0, 0, 0), g_tail)
for i, s in enumerate(FR_S):
    par = f3 if s > SPLIT + 0.01 else f1
    strong = s in STRONG
    nm = 'Задняя гермостенка' if abs(s - SPLIT) < 0.01 else ('Передняя гермостенка' if abs(s - 1.5) < 0.01 else ('Усиленный шпангоут' if strong else 'Шпангоут'))
    B.ring(f'{nm} {i+1}', s, 0.17 if strong else 0.10, 0.045 if strong else 0.028, FR, seg=40, parent=par,
           solid_inner=abs(s - SPLIT) < 0.01 or abs(s - 1.5) < 0.01)
for k in range(30):
    th = 2 * PI * k / 30 + PI / 30
    B.stringer('Стрингер', th, 1.5, SPLIT - 0.03, FR, parent=f2, h=0.05, b=0.025, ns=24)
    B.stringer('Стрингер', th, SPLIT + 0.05, 58.6, FR, parent=f4, h=0.04, ns=14)
gfl = group('Полы палуб и балки', (0, 0, 0), g_fus)
fl_items = []
for s in FR_S:
    if 5.6 < s < SPLIT:
        w, h, zc = B.sec(s); a, b = w / 2, h / 2
        half = a * max(1 - ((zc - ZFL) / b) ** 2, 0.05) ** 0.5
        fl_items.append(((-s, 0, ZFL - 0.1), (0.07, 2 * half - 0.08, 0.18)))
boxes('Поперечные балки пола верхней палубы', fl_items, FR, parent=gfl)
boxes('Стойки пола (подкосы к шпангоутам)', [((-s, sg * 2.1, (ZFL + ZLD) / 2 + 0.9), (0.06, 0.06, 1.3)) for s in FR_S if 9 < s < 45 and not 19 < s < 33 for sg in (1, -1)], FR, parent=gfl)
for yy in (-2.0, -1.0, 0.0, 1.0, 2.0):
    box('Продольная балка пола', (-26.6, yy, ZFL - 0.03), (42.0, 0.05, 0.07), FR, parent=gfl)
for nm, s0, s1 in (('носовая', 8.7, 19.6), ('задняя', 32.1, 44.2)):
    pts = []
    for s in (s0, s1):
        w, h, zc = B.sec(s); half = w / 2 * max(1 - ((zc - ZLD) / (h / 2)) ** 2, 0.05) ** 0.5 - 0.06
        pts.append((s, half))
    plate(f'Пол нижней палубы ({nm} часть)', [(-pts[0][0], pts[0][1], ZLD), (-pts[1][0], pts[1][1], ZLD), (-pts[1][0], -pts[1][1], ZLD), (-pts[0][0], -pts[0][1], ZLD)], 0.04, FLOOR, parent=gfl)

# ---------------------------------------------------------------- кабина экипажа
g_cab = group('03 • Кабина экипажа', (1.8, 0, 0.5))
ZCF = 4.95
plate('Пол кабины экипажа', [(-1.95, 0.9, ZCF), (-5.6, 2.4, ZCF), (-5.6, -2.4, ZCF), (-1.95, -0.9, ZCF)], 0.04, CAB, parent=g_cab)
# приборная доска с козырьком, центральный пульт, верхний щиток
SP = 2.55
quads('Приборная доска', [[(-SP, -1.15, ZCF + 0.55), (-SP - 0.08, -1.15, ZCF + 0.55), (-SP - 0.08, 1.15, ZCF + 0.55), (-SP, 1.15, ZCF + 0.55),
                          (-SP + 0.08, -1.0, ZCF + 1.22), (-SP, -1.0, ZCF + 1.22), (-SP, 1.0, ZCF + 1.22), (-SP + 0.08, 1.0, ZCF + 1.22)]], CAB, parent=g_cab)
quads('Козырёк приборной доски', [[(-SP + 0.08, -1.05, ZCF + 1.2), (-SP - 0.32, -1.05, ZCF + 1.24), (-SP - 0.32, 1.05, ZCF + 1.24), (-SP + 0.08, 1.05, ZCF + 1.2),
                                  (-SP + 0.08, -1.05, ZCF + 1.27), (-SP - 0.32, -1.05, ZCF + 1.3), (-SP - 0.32, 1.05, ZCF + 1.3), (-SP + 0.08, 1.05, ZCF + 1.27)]], BLK, parent=g_cab)
dials = []; bez = []
def dial_grid(cx, cy, cz, nx, nz, dx, dz, r, nrm, axis='y'):
    for i in range(nx):
        for j in range(nz):
            o = (i - (nx - 1) / 2) * dx; q = (j - (nz - 1) / 2) * dz
            if axis == 'y': c = np.array([cx, cy + o, cz + q])
            else: c = np.array([cx + o, cy, cz + q])
            # доска наклонена назад: сдвиг по s вместе с высотой
            if axis == 'y': c[0] += q * 0.12
            bez.append((tuple(c), nrm, r * 1.22)); dials.append((tuple(c + np.array(nrm) * 0.006), nrm, r))
for yy in (0.62, -0.62):
    dial_grid(-SP - 0.095, yy, ZCF + 0.9, 3, 2, 0.17, 0.2, 0.065, (-1, 0, 0.12))
    dial_grid(-SP - 0.095, yy + (0.33 if yy > 0 else -0.33), ZCF + 0.92, 1, 3, 0.15, 0.13, 0.045, (-1, 0, 0.12))
dial_grid(-SP - 0.095, 0, ZCF + 0.95, 4, 3, 0.11, 0.13, 0.042, (-1, 0, 0.12))     # приборы контроля четырёх двигателей
# пульт бортинженера на правом борту: панель с приборами двигателей и систем
for k in range(3):
    dial_grid(-4.5 - 0.6 * k, -1.92, ZCF + 1.1, 4, 3, 0.13, 0.13, 0.045, (0, 1, 0), axis='x')
discs('Ободки приборов', bez, BLK, parent=g_cab)
discs('Шкалы приборов', dials, DIAL, parent=g_cab)
discs('Сигнальные табло', [((-SP - 0.32 + 0.01, y, ZCF + 1.27), (-1, 0, 0.3), 0.025) for y in np.linspace(-0.8, 0.8, 9)], LAMP, parent=g_cab, n=6)
quads('Центральный пульт', [[(-2.7, -0.2, ZCF), (-3.55, -0.2, ZCF), (-3.55, 0.2, ZCF), (-2.7, 0.2, ZCF),
                             (-2.62, -0.2, ZCF + 0.62), (-3.55, -0.2, ZCF + 0.66), (-3.55, 0.2, ZCF + 0.66), (-2.62, 0.2, ZCF + 0.62)]], CAB, parent=g_cab)
rods('Рычаги управления двигателями', [((-2.95 - 0.02 * k, -0.12 + 0.08 * k, ZCF + 0.64), (-2.85 - 0.02 * k, -0.12 + 0.08 * k, ZCF + 0.86), 0.012) for k in range(4)] +
     [((-3.25, -0.1 + 0.2 * k, ZCF + 0.66), (-3.22, -0.1 + 0.2 * k, ZCF + 0.8), 0.01) for k in range(2)], STL, parent=g_cab, seg=6)
boxes('Рукоятки РУД', [((-2.85 - 0.02 * k, -0.12 + 0.08 * k, ZCF + 0.87), (0.05, 0.06, 0.04)) for k in range(4)], BLK, parent=g_cab)
ov0 = np.array(B.pt(2.9, PI / 2, 0.18)); ov1 = np.array(B.pt(4.2, PI / 2, 0.16))
quads('Верхний щиток', [[(ov0[0], -0.55, ov0[2] - 0.06), (ov1[0], -0.55, ov1[2] - 0.06), (ov1[0], 0.55, ov1[2] - 0.06), (ov0[0], 0.55, ov0[2] - 0.06),
                         (ov0[0], -0.55, ov0[2]), (ov1[0], -0.55, ov1[2]), (ov1[0], 0.55, ov1[2]), (ov0[0], 0.55, ov0[2])]], CAB, parent=g_cab)
ovd = []
for k in range(6):
    for j in range(5):
        p = ov0 + (ov1 - ov0) * (k + 0.5) / 6
        ovd.append(((p[0], -0.4 + 0.2 * j, p[2] - 0.065), (0, 0, -1), 0.022))
discs('Переключатели верхнего щитка', ovd, LAMP, parent=g_cab, n=6)
def crew_seat(nm, s, y, yaw=0.0):
    """Кресло экипажа: основание, подушка, спинка, подголовник, подлокотники (yaw — поворот к борту)."""
    it = []
    def P(ds, dy):          # локальные координаты (вперёд ds, влево dy) -> мировые
        c, sn = math.cos(yaw), math.sin(yaw); return (-s + ds * c - dy * sn, y + ds * sn + dy * c)
    for (ds, dy, z, sx, sy, sz) in ((0, 0, 0.18, 0.3, 0.3, 0.36), (0.02, 0, 0.42, 0.52, 0.52, 0.12), (-0.28, 0, 0.86, 0.1, 0.5, 0.78), (-0.28, 0, 1.33, 0.1, 0.3, 0.18),
                                     (0.0, 0.27, 0.6, 0.42, 0.06, 0.06), (0.0, -0.27, 0.6, 0.42, 0.06, 0.06)):
        x_, y_ = P(ds, dy); it.append(((x_, y_, ZCF + z), (sx, sy, sz)))
    boxes(nm, it, SEAT, parent=g_cab)
for yy, nm in ((0.62, 'Кресло командира'), (-0.62, 'Кресло второго пилота')):
    crew_seat(nm, 3.55, yy)
    tube('Штурвал', [(-2.98, yy - 0.18, ZCF + 1.02), (-2.97, yy - 0.18, ZCF + 0.9), (-2.96, yy - 0.08, ZCF + 0.86), (-2.96, yy + 0.08, ZCF + 0.86),
                     (-2.97, yy + 0.18, ZCF + 0.9), (-2.98, yy + 0.18, ZCF + 1.02)], 0.022, BLK, seg=8, parent=g_cab)
    rods('Штурвальная колонка', [((-2.82, yy, ZCF + 0.02), (-2.95, yy, ZCF + 0.86), 0.04)], BLK, parent=g_cab, seg=10)
    boxes('Педали', [((-2.72, yy + d, ZCF + 0.18), (0.04, 0.12, 0.24), -0.4) for d in (-0.14, 0.14)], STL, parent=g_cab)
crew_seat('Кресло бортинженера', 4.85, -1.15, yaw=-PI / 2)
boxes('Пульт бортинженера', [((-5.1, -1.92, ZCF + 0.5), (2.0, 0.3, 1.0)), ((-5.1, -1.98, ZCF + 1.1), (2.0, 0.1, 0.45)), ((-5.1, -1.78, ZCF + 0.98), (1.9, 0.3, 0.04))], CAB, parent=g_cab)
crew_seat('Кресло штурмана', 4.75, 1.15, yaw=PI / 2)
boxes('Стол и пульт штурмана', [((-4.75, 1.75, ZCF + 0.75), (1.1, 0.5, 0.05)), ((-4.75, 1.95, ZCF + 1.15), (1.1, 0.12, 0.7)), ((-4.75, 1.85, ZCF + 0.35), (0.9, 0.3, 0.7))], CAB, parent=g_cab)
discs('Приборы штурмана', [((-4.45 - 0.2 * k, 1.885, ZCF + 1.25 - 0.22 * j), (0, -1, 0), 0.05) for k in range(4) for j in range(2)], DIAL, parent=g_cab)
crew_seat('Откидное кресло проверяющего', 5.2, 0.0)
cyl('Антенна радиолокатора', (-0.6, 0, 4.55), (-0.66, 0, 4.55), 0.62, BLK, seg=24, parent=g_cab)
cyl('Привод антенны', (-0.66, 0, 4.55), (-1.25, 0, 4.55), 0.1, STL, parent=g_cab)
for a, b in ((-0.46, -0.16), (-0.13, 0.13), (0.16, 0.46)):
    B.patch('Лобовое стекло', 1.95, 2.45, PI / 2 + a, PI / 2 + b, WIN, parent=g_cab, inset=-0.014, ns=4, nt=5)
for sg in (1, -1):
    for a, b in ((2.55, 3.15), (3.25, 3.85), (3.95, 4.45)):
        B.patch('Боковая форточка кабины', a, b, PI / 2 - sg * 0.78 - 0.12, PI / 2 - sg * 0.78 + 0.12, WIN, parent=g_cab, inset=-0.014, ns=4, nt=4)
HS.append(('Кабина экипажа', (-3.3, 0, ZCF + 1.4), 'Экипаж из трёх человек: два пилота и бортинженер, его пульт с приборами двигателей и систем — на правом борту. Предусмотрено место штурмана. В носовом обтекателе — антенна радиолокатора.'))

# ---------------------------------------------------------------- верхняя палуба: салоны 3-3-3 с двумя проходами
g_sal = group('04 • Пассажирские салоны', (0, 0, 1.8))
fpts = []
for s in (5.6, SPLIT - 0.1):
    w, h, zc = B.sec(s); half = w / 2 * max(1 - ((zc - ZFL) / (h / 2)) ** 2, 0.05) ** 0.5 - 0.05; fpts.append((s, half))
plate('Пол салонов', [(-fpts[0][0], fpts[0][1], ZFL), (-41.0, 2.95, ZFL), (-fpts[1][0], fpts[1][1], ZFL), (-fpts[1][0], -fpts[1][1], ZFL), (-41.0, -2.95, ZFL), (-fpts[0][0], -fpts[0][1], ZFL)], 0.04, FLOOR, parent=g_sal)
LEFT = (2.55, 2.07, 1.59); MID = (-0.48, 0.0, 0.48); RIGHT = (-1.59, -2.07, -2.55)
SEATS = {}
def rows(sal, s0, s1, blocks, pitch=0.81):
    n = 0
    for s in np.arange(s0, s1 + 1e-6, pitch):
        w = B.sec(s)[0]
        for bl in blocks:
            ys = [yy for yy in bl if abs(yy) < w / 2 - 0.45]
            if ys: SEATS.setdefault(sal, []).append((float(s), ys)); n += len(ys)
    return n
NSEAT = 0
NSEAT += rows(1, 7.6, 17.2, (LEFT, RIGHT))
NSEAT += rows(1, 12.0, 17.2, (MID,))
NSEAT += rows(2, 20.2, 32.6, (LEFT, MID, RIGHT))
NSEAT += rows(3, 37.2, 43.6, (LEFT, RIGHT))
NSEAT += rows(3, 37.2, 39.6, (MID,))
for sal, R in SEATS.items():
    gs = group(f'Кресла салона № {sal}', (0, 0, 0), g_sal)
    soft = []; frame = []; cover = []
    for s, ys in R:
        for yy in ys:
            soft.append(((-s, yy, ZFL + 0.44), (0.47, 0.44, 0.13)))
            soft.append(((-s - 0.24, yy, ZFL + 0.84), (0.11, 0.44, 0.7), 0.17))      # спинка с наклоном
            cover.append(((-s - 0.3, yy, ZFL + 1.08), (0.125, 0.40, 0.2), 0.17))       # белый чехол подголовника
        lo, hi = min(ys), max(ys)
        for yy in [lo - 0.24] + [(ys[k] + ys[k + 1]) / 2 for k in range(len(ys) - 1)] + [hi + 0.24]:
            frame.append(((-s + 0.02, yy, ZFL + 0.62), (0.44, 0.05, 0.05)))          # подлокотники
        for yy in (lo, hi):
            frame.append(((-s, yy, ZFL + 0.19), (0.05, 0.05, 0.36)))                  # ножки
        frame.append(((-s, (lo + hi) / 2, ZFL + 0.36), (0.05, hi - lo + 0.2, 0.05)))  # поперечная труба
    boxes(f'Подушки и спинки, салон № {sal}', soft, SEATM, parent=gs)
    boxes(f'Чехлы подголовников, салон № {sal}', cover, COVER, parent=gs)
    boxes(f'Каркасы и подлокотники, салон № {sal}', frame, SEATF, parent=gs)
for s, nm in ((5.6, 'Перегородка кабины экипажа'), (19.7, 'Перегородка между салонами № 1 и № 2'), (36.8, 'Перегородка между салонами № 2 и № 3'), (SPLIT - 0.2, 'Задняя перегородка салона')):
    B.ring(nm, s, 3.0 if s > 6 else 3.2, 0.05, PART, th0=-0.05, th1=PI + 0.05, seg=40, parent=g_sal)
boxes('Багажные полки', [((-(a + b) / 2, sg * 2.12, ZFL + 2.0), (b - a, 0.5, 0.08)) for a, b in ((7.4, 17.4), (20.0, 33.0), (37.0, 42.6)) for sg in (1, -1)] +
      [((-(a + b) / 2, sg * 1.9, ZFL + 1.9), (b - a, 0.05, 0.28)) for a, b in ((7.4, 17.4), (20.0, 33.0), (37.0, 42.6)) for sg in (1, -1)] +
      [((-(a + b) / 2, yy, ZFL + 2.05), (b - a, 0.45, 0.07)) for a, b in ((12.0, 17.4), (20.0, 33.0)) for yy in (-0.5, 0.5)], PART, parent=g_sal)
boxes('Буфеты, гардеробы и туалеты', [((-6.3, 1.75, ZFL + 0.9), (1.0, 1.1, 1.8)), ((-6.3, -1.75, ZFL + 0.9), (1.0, 1.1, 1.8)),
                                     ((-18.7, 0, ZFL + 1.0), (1.4, 1.6, 2.0)),
                                     ((-36.1, 1.95, ZFL + 0.9), (1.2, 1.0, 1.8)), ((-36.1, -1.95, ZFL + 0.9), (1.2, 1.0, 1.8)),
                                     ((-45.0, 0, ZFL + 1.0), (2.4, 1.8, 2.0)), ((-46.5, 1.3, ZFL + 0.9), (1.4, 0.9, 1.8)),
                                     ((-46.5, -1.3, ZFL + 0.9), (1.4, 0.9, 1.8))], PART, parent=g_sal)
HS.append(('Салоны верхней палубы', (-26.0, 0, ZFL + 1.3), f'Три салона, в модели {NSEAT} кресел по девять в ряд (3-3-3) с двумя продольными проходами; в типовой компоновке — до 350 мест. Между салонами — буфеты и гардеробы, сзади — туалеты.'))

# ---------------------------------------------------------------- нижняя палуба: вестибюли, лестницы, багажные отсеки, встроенные трапы
g_low = group('09 • Нижняя палуба: вестибюли и лестницы', (0, 0, 0))
DOORS_LO = [9.6, 32.7, 41.6]            # по чертежу бокового вида: передняя, средняя (за обтекателем центроплана), задняя
STAIRS = [(11.6, 8.3), (37.6, 34.4), (43.6, 40.4)]     # (s низа, s верха): подъём вперёд к проёму в полу верхней палубы
for i, (sb, st) in enumerate(STAIRS):
    gs = group(f'Лестница {i+1} на верхнюю палубу', (0, 0, 0), g_low)
    n = 13; steps = []
    for k in range(n):
        s = sb + (st - sb) * (k + 0.5) / n; z = ZLD + (ZFL - ZLD) * (k + 1) / n
        steps.append(((-s, 0, z - 0.04), (abs(st - sb) / n + 0.02, 1.1, 0.06)))
    boxes('Ступени', steps, STAIR, parent=gs)
    rods('Косоуры и поручни', [((-sb, yy, ZLD), (-st, yy, ZFL), 0.05) for yy in (0.58, -0.58)] +
         [((-sb, yy, ZLD + 0.9), (-st, yy, ZFL + 0.9), 0.025) for yy in (0.58, -0.58)] +
         [((-(sb + (st - sb) * f), yy, ZLD + (ZFL - ZLD) * f), (-(sb + (st - sb) * f), yy, ZLD + (ZFL - ZLD) * f + 0.9), 0.018) for f in (0.15, 0.5, 0.85) for yy in (0.58, -0.58)], STL, parent=gs)
boxes('Гардеробы вестибюлей', [((-s, sg * (1.28 if s < 39 else 1.12), ZLD + 0.78), (1.5, 0.5, 1.5)) for s in (11.0, 12.7, 35.0, 36.7, 39.9) for sg in (1, -1)
                               if not (sg > 0 and any(abs(s - d) < 1.4 for d in DOORS_LO))], PART, parent=g_low)
boxes('Багажные стеллажи', [((-s, sg * 1.22, ZLD + 0.45 + 0.55 * j), (1.4, 0.5, 0.05)) for s in (13.4, 38.6) for sg in (1, -1) for j in range(3)] +
      [((-s - 0.7 * d, sg * 1.22, ZLD + 0.8), (0.04, 0.5, 1.6)) for s in (13.4, 38.6) for sg in (1, -1) for d in (-1, 1)], PART, parent=g_low)
boxes('Багажные контейнеры', [((-s, yy, ZLD + 0.82), (1.5, 1.38, 1.6)) for s in np.arange(15.0, 19.3, 1.6) for yy in (-0.76, 0.76)], CARGO, parent=g_low)
# двери нижней палубы (левый борт): створка поднята внутрь, трап выдвинут наружу
for i, d in enumerate(DOORS_LO):
    gt = group(f'Встроенный трап двери {i+1}', (0, 0.6, 0), g_low)
    zs = ZLD + 0.06; ths = th_at(B, d, zs); p0 = np.array(B.pt(d, ths)); y0 = p0[1] + 0.05
    n = 9; run = 2.3; W2 = 0.42
    steps = []; rails = []
    for k in range(n):
        f = (k + 0.5) / n; y = y0 + run * f; z = zs - zs * (k + 1) / (n + 0.4)
        steps.append(((-d, y, z), (2 * W2, run / n + 0.04, 0.05)))
    steps.append(((-d, y0 - 0.15, zs), (2 * W2 + 0.1, 0.4, 0.06)))      # площадка в проёме
    boxes('Ступени трапа', steps, TREAD, parent=gt)
    for sg in (1, -1):
        rails.append(((-d + sg * (W2 + 0.03), y0 - 0.1, zs + 0.03), (-d + sg * (W2 + 0.03), y0 + run + 0.1, 0.03), 0.04))
        rails.append(((-d + sg * (W2 + 0.03), y0, zs + 0.95), (-d + sg * (W2 + 0.03), y0 + run, 0.95), 0.02))
        for f in (0.0, 0.5, 1.0):
            yy = y0 + run * f; zz = zs - zs * f
            rails.append(((-d + sg * (W2 + 0.03), yy, zz), (-d + sg * (W2 + 0.03), yy, zz + 0.95), 0.016))
    rods('Тетивы и поручни трапа', rails, STL, parent=gt)
    rods('Подъёмник трапа', [((-d - 0.35, y0 - 0.6, zs + 0.2), (-d - 0.35, y0 + 0.4, zs - 0.3), 0.035), ((-d + 0.35, y0 - 0.6, zs + 0.2), (-d + 0.35, y0 + 0.4, zs - 0.3), 0.035)], CHROME, parent=gt)
    thd0 = th_at(B, d, ZLD + 0.05); thd1 = th_at(B, d, ZLD + 1.95)
    B.patch('Створка двери, поднятая внутрь', d - 0.48, d + 0.48, th_at(B, d, ZLD + 1.6), th_at(B, d, ZLD + 3.3), DOOR, parent=gt, inset=0.12, ns=3, nt=5)
    B.patch('Обрамление дверного проёма', d - 0.56, d + 0.56, thd0 - 0.02, thd1 + 0.02, FR, parent=gt, inset=0.06, ns=3, nt=4)
HS.append(('Нижняя палуба и встроенные трапы', (-DOORS_LO[0], 4.2, 1.2), 'Три двери нижней палубы на левом борту со встроенными трапами: пассажиры поднимаются на борт без аэродромного трапа, оставляют верхнюю одежду и ручную кладь в гардеробах и на стеллажах вестибюлей и по трём внутренним лестницам поднимаются в салоны. Между вестибюлями — багажные отсеки для контейнеров.'))

# ---------------------------------------------------------------- крыло
def wz(y): return 3.80 + max(y - 3.04, 0.0) * 0.075
def LEd(y): return (19.56 + 0.765 * (y - 3.04)) * SK
def TEd(y): return (32.53 + 0.36 * (y - 3.04)) * SK
def wst(y, t, le=None, te=None): le = LEd(y) if le is None else le; te = TEd(y) if te is None else te; return (y, le, te - le, wz(y), t)
YR = 3.04; YT = 24.03
WING = [wst(0.0, 0.115, LEd(YR), TEd(YR)), wst(YR, 0.115), wst(10.0, 0.10), wst(17.0, 0.09), wst(23.2, 0.08), wst(YT, 0.075, 35.9 * SK, 39.55 * SK)]
XH = 0.68
FLAPS = [(3.3, 9.6), (10.4, 17.4)]; AIL = (17.9, 23.3)
SLATS = [(3.5, 9.4), (10.6, 16.6), (17.8, 20.6), (20.7, 23.5)]
SPOIL = [(3.6, 5.5), (5.7, 7.6), (7.8, 9.5), (10.5, 12.1), (12.3, 13.9), (14.1, 15.7), (15.9, 17.3)]
WS = {}; WEX = {}
for side, nm in ((1, 'левое'), (-1, 'правое')):
    W = CSurf(WING, side=side); WS[side] = W
    WEX[side] = np.array((0, side * 2.6, 0.25))
    g = group(f'0{5 if side > 0 else 6} • Крыло {nm}', WEX[side])
    gs = group('Кессон: лонжероны и нервюры', (0, 0, 0), g)
    W.spar('Передний лонжерон', 0.14, 0.05, 23.6, STL, flange=0.14, parent=gs)
    W.spar('Средний лонжерон', 0.40, 0.05, 12.0, STL, flange=0.12, parent=gs)
    W.spar('Задний лонжерон', 0.66, 0.05, 23.6, STL, flange=0.12, parent=gs)
    for u in np.arange(3.5, 23.6, 0.75): W.rib('Нервюра', float(u), 0.02, 0.67, FR, parent=gs, thick=0.016)
    W.rib('Бортовая нервюра', YR, 0.0, 0.68, STL, thick=0.05, parent=gs)
    for ye in (10.0, 17.2): W.rib('Усиленная нервюра пилона', ye, 0.0, 0.68, STL, thick=0.05, parent=gs)
    gm = group('Механизация крыла', (-0.3, side * 0.35, 0), g)
    for f0, f1_ in FLAPS:
        W.solid('Трёхщелевой закрылок: основное звено', f0, f1_, 0.74, 0.995, METAL[2], parent=gm)
        W.solid('Трёхщелевой закрылок: дефлектор', f0 + 0.05, f1_ - 0.05, 0.70, 0.745, METAL[1], parent=gm, nx=8)
    W.solid('Элерон', AIL[0], AIL[1], 0.71, 0.995, METAL[2], parent=gm)
    Wsl = CSurf([(u, le - 0.35, c, z, t) for (u, le, c, z, t) in WING], side=side)
    gsl = group('Предкрылки', (0.35, 0, 0), gm)
    for a, b in SLATS: Wsl.solid('Секция предкрылка', a, b, 0.0, 0.09, METAL[2], parent=gsl)
    gsp = group('Интерцепторы и тормозные щитки', (0, 0, 0.3), gm)
    for a, b in SPOIL: W.patch('Интерцептор', a, b, 0.57, 0.685, 1, METAL[1], nx=4, parent=gsp, inset=-0.025)
    for yf in (7.9, 12.4, 16.4):         # обтекатели механизмов закрылков
        le, c, z, t = W.st(yf); s0 = le + 0.55 * c; s1 = le + c + 1.4
        revolve('Обтекатель механизма закрылка', [(s0, 0.05), (s0 + 0.8, 0.26), (s1 - 1.6, 0.28), (s1, 0.05)], (side * yf, z - 0.28 * t * c - 0.12), METAL[1], seg=12, parent=gm)
    gk = group('Топливные баки-кессоны', (0, 0, -0.35), g)
    Wk = CSurf([(u, le, c, z, t * 0.8) for (u, le, c, z, t) in WING], side=side)
    Wk.solid('Бак центроплана', 0.3, 2.9, 0.16, 0.64, TANK, parent=gk, nu=3)
    for a, b in ((3.3, 9.8), (10.2, 16.9), (17.4, 22.0)): Wk.solid('Бак-отсек крыла', a, b, 0.16, 0.64, TANK, parent=gk, nu=6)
HS.append(('Крыло', WS[1].pt(14.0, 0.4, 1), 'Стреловидное кессонное крыло (около 35° по передней кромке) с центропланом под полом верхней палубы. Внутри кессона — топливные баки-отсеки. Механизация: четырёхсекционные предкрылки, трёхщелевые закрылки, элероны и интерцепторы, которые служат тормозными щитками и гасителями подъёмной силы.'))

# ---------------------------------------------------------------- двигатели НК-86
g_eng = group('08 • Двигатели НК-86', (0, 0, -0.6))
ENGS = [(10.0, 19.6 * SK, 2.40, 'внутренний'), (17.2, 25.9 * SK, 2.75, 'внешний')]
RC = 1.17
NACP = [(0.0, 1.05), (0.5, 1.16), (1.8, RC), (3.4, RC), (4.9, 1.15), (5.8, 1.08), (7.0, 0.92), (7.65, 0.80)]
def nac_r(ds): return float(np.interp(ds, [p[0] for p in NACP], [p[1] for p in NACP]))

def lobes(name, s0, s1, ax, r0, r1, amp, n, material, parent, seg=96, rows=6):
    """Лепестковый смеситель: радиус меняется по углу с n лепестками, амплитуда растёт к срезу."""
    V = []
    for i, f in enumerate(np.linspace(0, 1, rows)):
        s = s0 + (s1 - s0) * f; r = r0 + (r1 - r0) * f; A = amp * f ** 1.5
        for j in range(seg):
            a = 2 * PI * j / seg; rr = r + A * math.cos(n * a)
            V.append((-s, ax[0] + rr * math.cos(a), ax[1] + rr * math.sin(a)))
    return mesh(name, V, grid_faces(rows, seg, closed_m=True), material, parent)

def nk86(ge, s0, ax, sg):
    """НК-86: вентилятор, подпорные ступени, компрессоры, камера сгорания, турбины, смеситель, реверс, коробка агрегатов."""
    y, z = ax
    revolve('Обтекатель втулки вентилятора', [(s0 + 0.3, 0.02), (s0 + 0.5, 0.2), (s0 + 0.8, 0.33), (s0 + 0.95, 0.36)], ax, ALU, seg=24, parent=ge, cap0=True, n=8)
    gf = group('Вентилятор', (0.25, 0, 0), ge)
    revolve('Диск вентилятора', [(s0 + 0.95, 0.36), (s0 + 1.25, 0.38)], ax, FAN, seg=24, parent=gf)
    revolve('Подпорные ступени', [(s0 + 1.3, 0.55), (s0 + 1.75, 0.6), (s0 + 2.0, 0.56)], ax, FAN, seg=24, parent=gf, n=6)
    rows_ = [(s0 + 1.1, ax, 0.37, 1.0, 26, 0.3, 0.75)]                                # рабочие лопатки вентилятора
    rows_ += [(s0 + 1.55, ax, 0.4, 1.0, 40, 0.12, -0.2)]                              # спрямляющий аппарат наружного контура
    for k, s in enumerate(np.linspace(s0 + 2.2, s0 + 3.85, 7)):                       # компрессоры
        rows_.append((s, ax, 0.22, 0.5 - 0.1 * k / 6, 28, 0.08, 0.6))
    for s in (s0 + 5.3, s0 + 5.6, s0 + 5.9):                                          # турбины
        rows_.append((s, ax, 0.25, 0.5, 30, 0.1, -0.7))
    blades('Лопаточные венцы вентилятора, компрессоров и турбин', rows_, FAN, parent=ge)
    shell = group('Корпус газогенератора', (0, 0, 0), ge)
    revolve('Разделитель потоков', [(s0 + 1.4, 0.62), (s0 + 1.65, 0.66), (s0 + 2.1, 0.64)], ax, ALU, seg=32, parent=shell, n=6)
    revolve('Корпус компрессоров', [(s0 + 2.1, 0.6), (s0 + 2.9, 0.55), (s0 + 4.0, 0.5)], ax, ALU, seg=32, parent=shell, n=6)
    revolve('Камера сгорания', [(s0 + 4.0, 0.50), (s0 + 4.2, 0.57), (s0 + 5.0, 0.57), (s0 + 5.2, 0.52)], ax, HOT, seg=32, parent=shell, n=8)
    revolve('Корпус турбин', [(s0 + 5.2, 0.52), (s0 + 5.5, 0.56), (s0 + 6.0, 0.56), (s0 + 6.2, 0.52)], ax, HOT, seg=32, parent=shell, n=8)
    tube('Коллектор топлива', [(-(s0 + 4.15), y + 0.6 * math.cos(a), z + 0.6 * math.sin(a)) for a in np.linspace(0, 2 * PI, 25)], 0.025, PIPE, seg=6, parent=shell)
    rods('Форсунки', [((-(s0 + 4.15), y + 0.6 * math.cos(a), z + 0.6 * math.sin(a)), (-(s0 + 4.25), y + 0.52 * math.cos(a), z + 0.52 * math.sin(a)), 0.02) for a in np.linspace(0, 2 * PI, 12, endpoint=False)], PIPE, parent=shell, seg=6)
    lobes('Лепестковый смеситель потоков', s0 + 6.2, s0 + 7.1, ax, 0.56, 0.62, 0.12, 12, ENG, shell)
    revolve('Конус реактивного сопла', [(s0 + 6.2, 0.42), (s0 + 7.0, 0.36), (s0 + 7.9, 0.2), (s0 + 8.5, 0.05)], ax, HOT, seg=24, parent=shell, cap1=True, n=8)
    revolve('Наружный корпус второго контура', [(s0 + 1.35, 1.04), (s0 + 3.4, 1.06), (s0 + 5.6, 0.98), (s0 + 7.4, 0.76)], ax, ENG, seg=36, parent=ge, n=10)
    # реверс тяги наружного контура: решётки по окружности, створки-заслонки канала и гидроцилиндры перекладки
    gr = group('Реверс тяги', (0, sg * 0.25, 0), ge)
    cas = []
    for s in np.linspace(s0 + 3.55, s0 + 4.55, 6):
        cas.append((s, ax, 1.07, 1.12, 40, 0.1, 0.9))
    blades('Отклоняющие решётки реверса', cas, STL, parent=gr, thick=0.01)
    revolve('Обечайки решёток', [(s0 + 3.5, 1.125), (s0 + 4.6, 1.125)], ax, STL, seg=40, parent=gr)
    flaps = []
    for k in range(10):
        a = 2 * PI * (k + 0.5) / 10; er = np.array([0, math.cos(a), math.sin(a)]); et = np.array([0, -math.sin(a), math.cos(a)])
        c = np.array([-(s0 + 4.75), y, z]); P = []
        for rr, ds in ((1.06, 0.0), (1.06, -0.55)):
            for w in (-0.28, 0.28): P.append(c + er * rr + et * w * rr + np.array([ds, 0, 0]))
        flaps.append([P[0], P[1], P[3], P[2]] + [p - er * 0.03 for p in (P[0], P[1], P[3], P[2])])
    quads('Створки-заслонки канала', flaps, ENG, parent=gr)
    rods('Гидроцилиндры реверса', [((-(s0 + 3.3), y + 1.1 * math.cos(a), z + 1.1 * math.sin(a)), (-(s0 + 4.6), y + 1.1 * math.cos(a), z + 1.1 * math.sin(a)), 0.03) for a in np.linspace(0, 2 * PI, 6, endpoint=False)], CHROME, parent=gr)
    # коробка приводов и агрегаты под корпусом вентилятора
    ga = group('Коробка приводов и агрегаты', (0, 0, -0.3), ge)
    zb = z - 1.0
    boxes('Коробка приводов', [((-(s0 + 2.4), y, zb), (1.3, 0.42, 0.22)), ((-(s0 + 2.0), y, zb + 0.25), (0.12, 0.12, 0.35))], UNIT, parent=ga)
    rods('Агрегаты: генератор, стартёр, насосы', [((-(s0 + 1.8), y + 0.12, zb - 0.06), (-(s0 + 2.35), y + 0.12, zb - 0.06), 0.13),
                                                 ((-(s0 + 2.45), y - 0.1, zb - 0.08), (-(s0 + 2.95), y - 0.1, zb - 0.08), 0.11),
                                                 ((-(s0 + 2.9), y + 0.14, zb - 0.06), (-(s0 + 3.2), y + 0.14, zb - 0.06), 0.08),
                                                 ((-(s0 + 1.75), y - 0.16, zb - 0.04), (-(s0 + 2.05), y - 0.16, zb - 0.04), 0.08)], UNIT, parent=ga, seg=14)
    rods('Маслобак', [((-(s0 + 2.0), y + sg * 0.62, z - 0.82), (-(s0 + 2.7), y + sg * 0.62, z - 0.82), 0.14)], PIPE, parent=ga, seg=14)
    tube('Трубопровод', [(-(s0 + 2.5), y, zb + 0.1), (-(s0 + 3.0), y, z - 0.75), (-(s0 + 3.6), y, z - 0.55), (-(s0 + 4.2), y + 0.2, z - 0.55)], 0.03, PIPE, seg=6, parent=ga)
    tube('Трубопровод', [(-(s0 + 2.2), y + sg * 0.5, z - 0.85), (-(s0 + 3.2), y + sg * 0.45, z - 0.7), (-(s0 + 4.4), y + sg * 0.4, z - 0.42)], 0.025, PIPE, seg=6, parent=ga)
for sg, nm in ((1, 'левый'), (-1, 'правый')):
    for ye, s0, ze, nm2 in ENGS:
        ge = group(f'Двигатель НК-86 {nm} {nm2}', WEX[sg] * np.array([0, 1, 0]), g_eng)
        ax = (sg * ye, ze)
        nk86(ge, s0, ax, sg)
        # пилон: обтекаемая балка с закруглённой передней кромкой, сужается к хвостовику под закрылком
        W = WS[sg]; le, c, z, t = W.st(ye)
        sa = s0 + 0.7; sb = le + 0.62 * c; ne = 24
        zLE = W.pt(ye, 0.0, -1)[2]
        def zlow(s):
            if s <= s0 + 7.0: return ze + nac_r(s - s0) - 0.1
            f = (s - s0 - 7.0) / (sb - s0 - 7.0); return ze + nac_r(7.0) - 0.1 + (ztop(sb) - 0.25 - ze - nac_r(7.0) + 0.1) * f
        def ztop(s):
            if s < le:
                zb_ = ze + nac_r(s - s0) - 0.1; f = (s - sa) / (le - sa)
                return zb_ + 0.3 + (zLE + 0.12 - zb_ - 0.3) * (1 - (1 - f) ** 2)
            return W.pt(ye, min((s - le) / c, 0.99), -1)[2] + 0.12
        SS = np.linspace(sa, sb, ne); V = []; k = 16
        for s in SS:
            f = (s - sa) / (sb - sa); w = 0.24 * min(1.0, math.sqrt(max((s - sa) / 1.4, 0.02))) * (1 - 0.6 * f ** 3)
            zt = ztop(s); zb_ = zlow(s); zm = (zt + zb_) / 2; hh = max((zt - zb_) / 2, 0.04)
            for j in range(k):
                a = 2 * PI * j / k; cc, ss_ = math.cos(a), math.sin(a)
                V.append((-s, sg * ye + w * math.copysign(abs(cc) ** 0.5, cc), zm + hh * math.copysign(abs(ss_) ** 0.35, ss_)))
        Fp = grid_faces(ne, k, closed_m=True) + [tuple(range(k)), tuple((ne - 1) * k + j for j in range(k))[::-1]]
        mesh('Пилон', V, Fp, METAL[0], parent=ge)
        rods('Узлы подвески двигателя', [((-(s0 + 1.6), sg * ye, ze + 0.62), (-(s0 + 1.6), sg * ye, ze + RC + 0.05), 0.06), ((-(s0 + 5.8), sg * ye, ze + 0.55), (-(s0 + 5.4), sg * ye, ze + 1.05), 0.05),
                                         ((-(s0 + 5.8), sg * ye + 0.25, ze + 0.55), (-(s0 + 5.4), sg * ye + 0.2, ze + 1.05), 0.04)], STL, parent=ge)
HS.append(('Двигатели НК-86', (-(19.6 * SK + 3.0), 10.0 + 1.3, 2.4), 'Четыре двухконтурных двигателя НК-86 конструкции Н. Д. Кузнецова тягой по 13 000 кгс на пилонах под крылом: вентилятор, подпорные ступени, компрессоры, камера сгорания, турбины и лепестковый смеситель потоков. В мотогондоле — реверс тяги с отклоняющими решётками, снизу — коробка приводов с агрегатами.'))

# ---------------------------------------------------------------- оперение
EMP = np.array((-2.0, 0, 0.5))
g_emp = group('07 • Оперение', EMP)
def fle(z): return (47.0 + (z - 10.58) / 0.9) * SK
def fte(z): return (54.5 + (z - 7.2) * 0.437) * SK
FIN = [(z, fle(z), fte(z) - fle(z), 0, t) for z, t in ((7.0, 0.11), (11.0, 0.10), (15.5, 0.09))] + [(15.85, fle(15.85) + 0.15, fte(15.85) - fle(15.85) - 0.25, 0, 0.08)]
F = CSurf(FIN, vertical=True)
gk = group('Киль', (0, 0, 0.5), g_emp)
for xc in (0.18, 0.45, 0.68): F.spar('Лонжерон киля', xc, 7.3, 15.6, STL, parent=gk, flange=0.08)
for u in np.arange(8.0, 15.6, 0.6): F.rib('Нервюра киля', float(u), 0.03, 0.70, FR, parent=gk)
gr = group('Руль направления', (-0.5, 0, 0.5), g_emp)
F.solid('Нижняя секция руля направления', 7.8, 11.7, 0.72, 0.995, METAL[2], parent=gr)
F.solid('Верхняя секция руля направления', 11.75, 15.6, 0.72, 0.995, METAL[2], parent=gr)
gst = group('Стабилизатор и рули высоты', (0, 0, 0), g_emp)
def sz(y): return 6.30 + y * 0.064
STAB = [(0.0, 46.2 * SK, 7.8 * SK, sz(0), 0.10), (3.0, 48.44 * SK, 6.49 * SK, sz(3.0), 0.10), (9.0, 52.81 * SK, 3.98 * SK, sz(9.0), 0.09), (10.3, 53.8 * SK, 2.7 * SK, sz(10.3), 0.08)]
TS = {}
for side in (1, -1):
    S = CSurf(STAB, side=side); TS[side] = S
    S.spar('Лонжерон стабилизатора', 0.18, 0.0, 10.0, STL, parent=gst); S.spar('Задний лонжерон', 0.64, 0.0, 10.0, FR, parent=gst)
    for u in np.arange(1.0, 10.0, 0.6): S.rib('Нервюра стабилизатора', float(u), 0.03, 0.63, FR, parent=gst)
    S.solid('Руль высоты, корневая секция', 1.5, 5.6, 0.66, 0.995, METAL[2], parent=gst)
    S.solid('Руль высоты, концевая секция', 5.65, 9.9, 0.66, 0.995, METAL[2], parent=gst)
HS.append(('Оперение', F.pt(12.0, 0.4, 1), 'Стреловидный киль с трёхлонжеронным кессоном и двухсекционным рулём направления, переставной стабилизатор с четырёхсекционным рулём высоты. В хвостовом конусе — вспомогательная силовая установка.'))
ga = group('Вспомогательная силовая установка', (0, 0, 0), g_tail)
revolve('ВСУ', [(55.6, 0.25), (56.0, 0.32), (57.6, 0.30), (58.4, 0.2)], (0, 6.55), ENG, seg=20, parent=ga)
revolve('Выхлоп ВСУ', [(58.4, 0.2), (LEN + 0.05, 0.17)], (0, 6.85), DARK, seg=20, parent=ga, cap1=True)

# ---------------------------------------------------------------- шасси
g_gear = group('10 • Шасси', (0, 0, -0.7))
def wheel2(name, c, r, w, parent, brake=True):
    t = wheel(name, c, r, w, TYRE, HUB, seg=24, parent=parent)
    if brake:
        x, y, z = c
        cyl('Тормоз', (x, y - w * 0.3, z), (x, y + w * 0.3, z), r * 0.5, STL, seg=16, parent=t)
    return t
gn = group('Передняя опора', (0.4, 0, 0), g_gear)
SN = 8.0 * SK; RN = 0.56; ZNT = 2.55
rods('Траверса передней опоры', [((-SN + 0.25, -0.45, ZNT), (-SN + 0.25, 0.45, ZNT), 0.07)], STL, parent=gn, seg=12)
cyl('Цилиндр амортизатора', (-SN + 0.22, 0, ZNT + 0.05), (-SN + 0.06, 0, 1.25), 0.13, GEAR, seg=18, parent=gn)
cyl('Шток амортизатора', (-SN + 0.06, 0, 1.3), (-SN, 0, RN + 0.12), 0.085, CHROME, seg=16, parent=gn)
cyl('Механизм разворота колёс', (-SN + 0.08, 0, 1.5), (-SN + 0.08, 0, 1.3), 0.19, STL, seg=18, parent=gn)
rods('Шлиц-шарнир', [((-SN + 0.2, 0, 1.28), (-SN + 0.36, 0, 0.98), 0.03), ((-SN + 0.36, 0, 0.98), (-SN + 0.12, 0, RN + 0.15), 0.03)], STL, parent=gn)
rods('Складывающийся подкос', [((-SN + 0.12, 0, 1.55), (-SN + 1.05, 0, 1.95), 0.06), ((-SN + 1.05, 0, 1.95), (-SN + 2.0, 0, 2.6), 0.06)], GEAR, parent=gn, seg=10)
rods('Механизм замка подкоса', [((-SN + 1.05, 0, 1.95), (-SN + 0.9, 0, 2.45), 0.03), ((-SN + 0.9, 0, 2.45), (-SN + 0.2, 0, 2.45), 0.03)], STL, parent=gn)
cyl('Цилиндр уборки', (-SN + 0.2, 0.18, 1.8), (-SN + 1.7, 0.18, 2.55), 0.05, GEAR, seg=12, parent=gn)
cyl('Шток цилиндра уборки', (-SN + 0.2, 0.18, 1.8), (-SN + 0.75, 0.18, 2.07), 0.03, CHROME, seg=10, parent=gn)
cyl('Фара', (-SN + 0.05, 0.25, 1.65), (-SN - 0.1, 0.25, 1.62), 0.09, LAMP, seg=12, parent=gn)
for yy in (-0.3, 0.3): wheel2('Колесо передней опоры', (-SN, yy, RN), RN, 0.3, gn, brake=False)
cyl('Ось', (-SN, -0.45, RN), (-SN, 0.45, RN), 0.05, GEAR, parent=gn)
NW0, NW1 = 6.4, 9.0
boxes('Ниша передней опоры', [((-(NW0 + NW1) / 2, sg * 0.55, 2.35), (NW1 - NW0, 0.03, 0.9)) for sg in (1, -1)] + [((-(NW0 + NW1) / 2, 0, 2.8), (NW1 - NW0, 1.1, 0.03)), ((-NW0, 0, 2.35), (0.03, 1.1, 0.9))], WELL, parent=gn)
for sg in (1, -1):
    t_in, t_out = (1.5 * PI, 1.5 * PI + 0.2) if sg > 0 else (1.5 * PI - 0.2, 1.5 * PI)
    t_h = t_out if sg > 0 else t_in
    hp = np.array(B.pt((NW0 + NW1) / 2, t_h))
    body_door(B, 'Створка ниши передней опоры', NW0 + 0.05, NW1 - 0.05, t_in, t_out, ((hp[0], hp[1], hp[2]), (1, 0, 0)), math.radians(88), GREY[1], gn, ns=6, nt=4)
RW = 0.65; YG = 4.9
A1, A2 = 27.96 * SK, 29.5 * SK; C1, C2 = 29.5 * SK, 31.0 * SK
def bogie(gm, y, sa, sb, ztop):
    sc = (sa + sb) / 2; zp = RW + 0.22
    cyl('Цилиндр амортизатора', (-sc - 0.05, y, ztop), (-sc, y, 1.75), 0.18, GEAR, seg=20, parent=gm)
    cyl('Шток амортизатора', (-sc, y, 1.8), (-sc, y, zp), 0.12, CHROME, seg=16, parent=gm)
    rods('Шлиц-шарнир', [((-sc + 0.18, y, 1.75), (-sc + 0.42, y, 1.4), 0.035), ((-sc + 0.42, y, 1.4), (-sc + 0.15, y, zp + 0.15), 0.035)], STL, parent=gm)
    box('Балка тележки', (-sc, y, zp - 0.12), (sb - sa + 0.45, 0.2, 0.22), GEAR, parent=gm)
    cyl('Шарнир тележки', (-sc, y - 0.2, zp - 0.05), (-sc, y + 0.2, zp - 0.05), 0.11, STL, seg=14, parent=gm)
    cyl('Стабилизирующий амортизатор тележки', (-sc - 0.15, y + 0.16, 1.55), (-sa + 0.25, y + 0.16, zp - 0.05), 0.045, GEAR, seg=10, parent=gm)
    rods('Тормозные тяги', [((-sa - 0.05, y + sg_ * 0.14, RW - 0.25), (-sb + 0.05, y + sg_ * 0.14, RW - 0.25), 0.025) for sg_ in (1, -1)], STL, parent=gm)
    for sx in (sa, sb):
        cyl('Ось', (-sx, y - 0.62, RW), (-sx, y + 0.62, RW), 0.07, GEAR, parent=gm)
        for yy in (-0.42, 0.42): wheel2('Колесо тележки', (-sx, y + yy, RW), RW, 0.4, gm)
for side in (1, -1):
    gm = group('Основная опора ' + ('левая' if side > 0 else 'правая'), (0, side * 0.6, 0), g_gear)
    W = WS[side]; y = side * YG; sc = (A1 + A2) / 2
    ztop = W.pt(YG, (sc - W.st(YG)[0]) / W.st(YG)[1], -1, 0.1)[2]
    rods('Траверса стойки (узлы навески к заднему лонжерону)', [((-sc + 0.6, y, ztop - 0.05), (-sc - 0.7, y, ztop - 0.05), 0.09)], STL, parent=gm, seg=12)
    bogie(gm, y, A1, A2, ztop)
    yb = side * 3.35; zb = 3.05
    rods('Складывающийся боковой подкос', [((-sc, y - side * 0.15, 2.15), (-sc - 0.15, side * 4.1, 2.75), 0.07), ((-sc - 0.15, side * 4.1, 2.75), (-sc - 0.3, yb, zb), 0.07)], GEAR, parent=gm, seg=10)
    rods('Замок и распорное звено', [((-sc - 0.15, side * 4.1, 2.75), (-sc - 0.15, side * 4.3, 3.2), 0.035), ((-sc - 0.15, side * 4.3, 3.2), (-sc + 0.2, y - side * 0.2, ztop - 0.15), 0.035)], STL, parent=gm)
    cyl('Цилиндр уборки', (-sc + 0.35, y - side * 0.12, 2.6), (-sc + 0.9, side * 3.6, ztop - 0.05), 0.075, GEAR, seg=12, parent=gm)
    cyl('Шток цилиндра уборки', (-sc + 0.35, y - side * 0.12, 2.6), (-sc + 0.55, y - side * 0.6, 2.85), 0.045, CHROME, seg=10, parent=gm)
    # щиток на стойке: изогнутая створка по форме обтекателя
    P = []
    for zz in np.linspace(1.85, ztop - 0.05, 4):
        for a in np.linspace(-0.9, 0.9, 5):
            P.append((-sc + 0.32 * math.sin(a), y + side * (0.26 * math.cos(a) + 0.05), zz))
    mesh('Щиток стойки', P + [(p[0], p[1] - side * 0.03, p[2]) for p in P], grid_faces(4, 5) + [tuple(20 + i for i in f[::-1]) for f in grid_faces(4, 5)], GREY[0], parent=gm)
HS.append(('Шасси', (-(A1 + A2) / 2, YG + 1.0, 1.4), 'Носовая опора со спаренными колёсами и три основные опоры с четырёхколёсными тележками: две под крылом и одна по оси фюзеляжа. Каждая опора — с масляно-газовым амортизатором, складывающимся подкосом и гидроцилиндром уборки; тележки с тормозами на всех колёсах.'))
gc = group('Средняя опора', (0, 0, 0), g_gear)
scc = (C1 + C2) / 2
bogie(gc, 0.0, C1, C2, 2.55)
rods('Траверса средней опоры', [((-scc, -0.6, 2.5), (-scc, 0.6, 2.5), 0.08)], STL, parent=gc, seg=12)
rods('Складывающийся подкос', [((-scc - 0.05, 0, 1.9), (-scc - 1.0, 0, 2.15), 0.065), ((-scc - 1.0, 0, 2.15), (-scc - 1.9, 0, 2.55), 0.065)], GEAR, parent=gc, seg=10)
cyl('Цилиндр уборки', (-scc + 0.1, 0.25, 2.1), (-scc + 1.5, 0.25, 2.6), 0.06, GEAR, seg=12, parent=gc)
# обтекатель центроплана и ниши шасси
FAIR = [(17.8, 6.08, 3.56, 3.42), (19.8, 6.6, 3.75, 3.40), (22.5, 7.1, 3.9, 3.40), (29.8, 7.2, 3.9, 3.40), (31.3, 6.7, 3.75, 3.40), (32.05, 6.08, 3.56, 3.42)]
Bf = Body(FAIR, p=2.1)
MW0, MW1 = 27.6, 31.6
for side in (1, -1):
    gd = group('Створки ниши основной опоры ' + ('левой' if side > 0 else 'правой'), (0, side * 0.3, 0), g_gear)
    t_in = th_at(Bf, 29.0, 1.62, side); t_out = th_at(Bf, 29.0, 2.35, side)
    t0, t1 = sorted((t_in, t_out))
    hp = np.array(Bf.pt(29.0, t_out))
    body_door(Bf, 'Створка ниши основной опоры', MW0 + 0.1, MW1 - 0.6, t0, t1, ((hp[0], hp[1], hp[2]), (1, 0, 0)), math.radians(95), GREY[0], gd, ns=7, nt=5)
for sg in (1, -1):
    t_out = 1.5 * PI + sg * 0.32; t0, t1 = sorted((1.5 * PI + sg * 0.02, t_out))
    hp = np.array(Bf.pt(30.5, t_out))
    body_door(Bf, 'Створка ниши средней опоры', 29.0, 32.0, t0, t1, ((hp[0], hp[1], hp[2]), (1, 0, 0)), math.radians(85), GREY[1], gc, ns=6, nt=4)

# ---------------------------------------------------------------- обшивка с окраской
g_skin = group('12 • Обшивка', (0, 0, 0)); g_cut = group('13 • Обшивка разреза', (0, 0, 0))
BANDS = [(1.0, 2.45), (2.45, 4.4), (4.4, 6.6), (6.6, 9.0), (9.0, 12.0), (12.0, 15.0), (15.0, 18.0), (18.0, 21.0), (21.0, 24.0), (24.0, 27.0),
         (27.0, 30.0), (30.0, 33.0), (33.0, 36.0), (36.0, 39.0), (39.0, 42.0), (42.0, 45.0), (45.0, SPLIT), (SPLIT, 50.5), (50.5, 53.5),
         (53.5, 56.5), (56.5, LEN)]
QUAD2 = [('верх левая', 0.62, PI / 2, WHITE), ('верх правая', PI / 2, PI - 0.62, WHITE), ('бок правая', PI - 0.62, PI + 0.30, None),
         ('низ правая', PI + 0.30, 1.5 * PI, GREY), ('низ левая', 1.5 * PI, 2 * PI - 0.30, GREY), ('бок левая', -0.30, 0.62, None)]
DOORS_UP = [5.95, 18.85, 34.95, 45.6]
WIN_RUNS = [(7.0, 17.9), (19.9, 32.9), (36.0, 44.6)]
WINS = [s for a, b in WIN_RUNS for s in np.arange(a, b, 0.74)]
TH_W = 0.33
FP = {}
k = 0
for (s0, s1) in BANDS:
    for nm, a0, a1, mats in QUAD2:
        k += 1
        side_band = mats is None
        m = (WHITE[k % 2] if side_band else mats[k % len(mats)])
        p = np.array(B.pt((s0 + s1) / 2, (a0 + a1) / 2)); v = p - np.array([-(s0 + s1) / 2, 0, B.sec((s0 + s1) / 2)[2]]); v[0] = 0; v = v / np.linalg.norm(v) * 1.1
        if s0 >= SPLIT - 1e-6: v = v + np.array([-2.0, 0, 0])
        if s1 <= 4.41: v = v + np.array([1.2, 0, 0])
        straight = 9.0 <= s0 and s1 <= 38.0
        ns = 2 if straight else max(4, int((s1 - s0) / (0.5 if 6 < s0 < 46 else 0.2)) + 2)
        for root, cut in ((g_skin, False), (g_cut, True)):
            if cut and nm.endswith('левая') and 0.9 < s0 and s1 < 56.6: continue
            pn = B.patch(f'Панель фюзеляжа {k}: {nm} сторона, s {s0:.1f}–{s1:.1f} м', s0, s1, a0, a1, m, parent=root, explode=v, gap=0.01, ns=ns)
            FP[(s0, nm, cut)] = pn
            if side_band:
                sg = 1 if nm.endswith('левая') else -1
                th_mid = 0.0 if sg > 0 else PI
                ta, tb = sorted((th_mid + sg * 0.21, th_mid + sg * 0.46))
                B.patch('Синяя полоса', max(s0, 1.2) + 0.01, min(s1, 58.0) - 0.01, ta, tb, BLUE, parent=pn, inset=-0.008, ns=ns, nt=4)
                wl = []
                for s in WINS:
                    if s0 + 0.2 < s < s1 - 0.2:
                        c = np.array(B.pt(s, th_mid + sg * TH_W)); nrm = c - np.array([-s, 0, B.sec(s)[2]]); nrm[0] = 0; nrm /= np.linalg.norm(nrm)
                        wl.append((tuple(c + nrm * 0.014), tuple(nrm), 0.2))
                if wl: discs('Иллюминаторы', wl, WIN, parent=pn, n=10)
                for d in DOORS_UP:
                    if s0 < d < s1:
                        ta, tb = sorted((th_mid - sg * 0.02, th_mid + sg * 0.62))
                        B.patch('Дверь верхней палубы', d - 0.55, d + 0.55, ta, tb, DOOR, parent=pn, inset=-0.006, ns=4, nt=14)
                        B.patch('Окно двери', d - 0.12, d + 0.12, *sorted((th_mid + sg * 0.3, th_mid + sg * 0.38)), WIN, parent=pn, inset=-0.01, ns=2, nt=3)
                if sg > 0:
                    for d in DOORS_LO:
                        if s0 < d < s1:
                            ta = th_at(B, d, ZLD + 0.03); tb = th_at(B, d, ZLD + 1.97)
                            B.patch('Проём двери нижней палубы (трап выпущен)', d - 0.48, d + 0.48, ta, tb, DARK, parent=pn, inset=-0.008, ns=3, nt=14)
                            for a_, b_ in ((d - 0.56, d - 0.48), (d + 0.48, d + 0.56)):
                                B.patch('Окантовка проёма', a_, b_, ta - 0.02, tb + 0.02, DOOR, parent=pn, inset=-0.01, ns=2, nt=14)
for root in (g_skin, g_cut):
    B.patch('Обтекатель антенны РЛС', 0.0, 1.0, 0, 2 * PI, GREY[1], parent=root, explode=(2.2, 0, 0), ns=10, nt=40)
# проёмы ниш шасси на обшивке (створки открыты)
for root in (g_skin, g_cut):
    B.patch('Проём ниши передней опоры', NW0, NW1, 1.5 * PI - 0.2, 1.5 * PI + 0.2, WELL, parent=FP[(6.6, 'низ правая', root is g_cut)], inset=-0.006, ns=4, nt=6)
# надписи: «АЭРОФЛОТ» над полосой на передней части, бортовой номер на хвостовой части под стабилизатором
for cut in (False, True):
    for side in (1, -1):
        nmb = 'бок левая' if side > 0 else 'бок правая'
        o = FP.get((6.6, nmb, cut))
        if o is not None: text_on(B, 'АЭРОФЛОТ', side, 6.9, 6.52, 0.6, 0.1, o, TXT, name='Надпись «АЭРОФЛОТ»')
        o = FP.get((SPLIT, nmb, cut))
        if o is not None: text_on(B, 'СССР-86004', side, 47.8, 5.05, 0.5, 0.085, o, TXT, name='Бортовой номер СССР-86004')
        o = FP.get((2.45, nmb, cut))
        if o is not None: text_on(B, 'ИЛ-86', side, 2.6, 5.0, 0.32, 0.06, o, TXT, name='Надпись «ИЛ-86»')
# зализ крыла с фюзеляжем (обтекатель центроплана и ниш шасси)
for root in (g_skin, g_cut):
    for nm, t0, t1 in (('правая', PI - 0.08, 1.5 * PI), ('левая', 1.5 * PI, 2 * PI + 0.08)):
        if root is g_cut and nm == 'левая': continue
        pf = Bf.patch(f'Обтекатель центроплана: {nm} половина', 17.8, 32.05, t0, t1, GREY[0], parent=root, gap=0.01, explode=(0, 0, -1.2), ns=30, nt=14)
        sd = 1 if nm == 'левая' else -1
        ta, tb = sorted((th_at(Bf, 29.0, 1.62, sd), th_at(Bf, 29.0, 2.35, sd)))
        Bf.patch('Проём ниши основной опоры', MW0 + 0.1, MW1 - 0.6, ta, tb, WELL, parent=pf, inset=-0.006, ns=6, nt=4)
        ta, tb = sorted((1.5 * PI + sd * 0.02, 1.5 * PI + sd * 0.32))
        Bf.patch('Проём ниши средней опоры', 29.0, 32.0, ta, tb, WELL, parent=pf, inset=-0.006, ns=5, nt=3)
for side in (1, -1):
    W = WS[side]; nmS = 'левая' if side > 0 else 'правая'
    for p, face, cut in skin_surface(W, f'Обшивка крыла: {nmS} половина', [(YR, 6.5), (6.5, 10.0), (10.0, 13.6), (13.6, 17.2), (17.2, 20.6), (20.6, 23.6)], XH, METAL, g_skin, g_cut,
                                     cut_faces=((1,) if side > 0 else ()), tip=YT, ex_out=0.0):
        p['explode'] = [float(x) for x in WEX[side] + W.normal(12.0, 0.4, face) * 0.5]
for p, face, cut in skin_surface(F, 'Обшивка киля', [(7.0, 11.0), (11.0, 15.5)], 0.72, WHITE, g_skin, g_cut, cut_faces=(1,), tip=15.85):
    p['explode'] = [float(x) for x in EMP + np.array((0, face * 0.5, 0.5))]
    if p.name.endswith('панель 2'):
        F.patch('Флаг', 12.0, 14.0, 0.18, 0.55, face, RED, nx=6, parent=p, inset=-0.008)
for side in (1, -1):
    for p, face, cut in skin_surface(TS[side], f'Обшивка стабилизатора: {"левая" if side > 0 else "правая"} половина', [(0.6, 5.0), (5.0, 10.0)], 0.66, METAL, g_skin, g_cut,
                                     cut_faces=((1,) if side > 0 else ()), tip=10.3, nx=16):
        p['explode'] = [float(x) for x in EMP + np.array((0, side * 0.4, face * 0.5))]
# мотогондолы НК-86
for side in (1, -1):
    for ye, s0, ze, nm2 in ENGS:
        ax = (side * ye, ze); base = np.array((0, WEX[side][1], g_eng['explode'][2]))
        for root, cut in ((g_skin, False), (g_cut, True)):
            if cut and side > 0: continue
            ex = lambda dx: tuple(base + np.array((dx, side * 0.3, -0.3)))
            revolve('Обечайка воздухозаборника', [(s0 + 0.15, 1.00), (s0, 1.05), (s0 + 0.12, 1.13), (s0 + 0.5, 1.16)], ax, METAL[0], seg=40, parent=root, explode=ex(0.8), n=8)
            revolve('Капот вентилятора', [(s0 + 0.5, 1.16), (s0 + 1.8, RC), (s0 + 3.4, RC)], ax, METAL[1], seg=40, parent=root, explode=ex(0.3), n=7)
            revolve('Подвижный обтекатель реверса', [(s0 + 3.4, RC), (s0 + 4.9, 1.15), (s0 + 5.8, 1.08)], ax, METAL[2], seg=40, parent=root, explode=ex(-0.3), n=7)
            revolve('Реактивное сопло', [(s0 + 5.8, 1.08), (s0 + 7.0, 0.92), (s0 + 7.65, 0.80)], ax, METAL[0], seg=40, parent=root, explode=ex(-0.8), n=7)
            revolve('Внутренняя стенка канала', [(s0 + 0.15, 1.00), (s0 + 0.8, 1.02)], ax, DARK, seg=40, parent=root, explode=ex(0.8))
HS.append(('Обшивка и окраска', B.pt(12.0, math.radians(35)), 'Фюзеляж-полумонокок диаметром 6,08 м: шпангоуты, стрингеры и работающая обшивка. Окраска «Аэрофлота»: белый верх, синяя полоса по иллюминаторам, надпись «АЭРОФЛОТ», бортовой номер СССР-86004, серый низ, флаг на киле. В режиме «Разрез» снят левый борт фюзеляжа, верх левой половины крыла и левые мотогондолы.'))

if os.environ.get('CHK'):
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        r = o
        while r.parent is not None: r = r.parent
        if r.name[:2] not in ('03', '04', '09'): continue
        if 'трап' in o.name.lower() or 'Подъёмник' in o.name or 'Обрамление' in o.name or 'Створка двери' in o.name or 'Антенна' in o.name or 'Привод антенны' in o.name: continue
        worst = 0; wp = None
        for v in o.data.vertices:
            q = o.matrix_world @ v.co; ss = -q.x
            if ss < 0.05 or ss > LEN - 0.05: continue
            w, h, zc = B.sec(ss); dy = abs(q.y) / (w / 2); dz = abs(q.z - zc) / (h / 2)
            d = (dy ** 2.05 + dz ** 2.05) ** (1 / 2.05)
            if d > worst: worst, wp = d, (round(ss, 2), round(q.y, 2), round(q.z, 2))
        if worst > 0.985: print('OUT', round(worst, 3), o.name, wp)
    sys.exit(0)

finish(OUT, 'il-86', HS, set(), 'il-86')
