# Douglas A-20G Havoc: штурмовик-бомбардировщик (1941), два звездообразных мотора Wright R-2600, носовая батарея пулемётов.
# Конструктивная модель со съёмной обшивкой. Обводы сняты с чертежа трёх видов сайта img/a-20-3v.svg (53,99 px/м):
# длина с пулемётами ≈15,0 м, размах 18,69 м. Расстановка шпангоутов и агрегатов учебная.
# Запуск: python3 a20.py -- <папка вывода>
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from jetlib import reset, mat
from structlib import *

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/a20'
os.makedirs(OUT, exist_ok=True)
reset()

OD = [mat('Окраска: оливковый верх', (0.29, 0.30, 0.20), 0.05, 0.7), mat('Окраска: оливковый верх, лист 2', (0.31, 0.32, 0.22), 0.05, 0.72)]
GR = [mat('Окраска: серый низ', (0.52, 0.54, 0.55), 0.05, 0.65), mat('Окраска: серый низ, лист 2', (0.55, 0.57, 0.58), 0.05, 0.65)]
BLUEI = mat('Знак: синий круг', (0.08, 0.14, 0.38), 0.0, 0.6)
WHI = mat('Знак: белая звезда', (0.90, 0.90, 0.88), 0.0, 0.6)
FR = mat('Силовой набор (грунт)', (0.55, 0.60, 0.38), 0.15, 0.6)
STL = mat('Сталь', (0.42, 0.43, 0.45), 0.9, 0.35)
ENG = mat('Двигатель', (0.36, 0.35, 0.33), 0.85, 0.42)
ALU = mat('Картер', (0.60, 0.61, 0.62), 0.9, 0.3)
EXH = mat('Выхлопной коллектор', (0.35, 0.22, 0.14), 0.7, 0.6)
CAB = mat('Кабина', (0.30, 0.34, 0.26), 0.1, 0.65)
BLK = mat('Приборная доска', (0.06, 0.06, 0.07), 0.1, 0.5)
GL = mat('Остекление', (0.55, 0.68, 0.75), 0.0, 0.05, 0.28)
TYRE = mat('Шина', (0.05, 0.05, 0.05), 0.0, 0.85)
HUB = mat('Колёсный диск', (0.55, 0.56, 0.58), 0.7, 0.4)
GEAR = mat('Стойки шасси', (0.62, 0.63, 0.65), 0.9, 0.28)
TANK = mat('Протектированный бак', (0.20, 0.17, 0.14), 0.0, 0.85)
GUN = mat('Пулемёты', (0.13, 0.13, 0.14), 0.85, 0.45)
AMMO = mat('Патронные ящики', (0.35, 0.38, 0.25), 0.2, 0.7)
BOMB = mat('Авиабомба', (0.30, 0.34, 0.27), 0.2, 0.6)
SEAT = mat('Кресло', (0.22, 0.24, 0.22), 0.3, 0.6)
PROP = mat('Лопасти винта', (0.08, 0.08, 0.08), 0.3, 0.55)
TIPY = mat('Законцовки лопастей', (0.85, 0.72, 0.10), 0.0, 0.5)
HS = []

def insignia(name, c, n, up, R, parent):
    """Опознавательный знак: синий круг с белой звездой."""
    c = np.array(c, float); n = np.array(n, float); n /= np.linalg.norm(n)
    u = np.array(up, float); u -= n * np.dot(u, n); u /= np.linalg.norm(u); v = np.cross(n, u)
    V = [tuple(c + n * 0.004)] + [tuple(c + n * 0.004 + R * (math.cos(a) * v + math.sin(a) * u)) for a in np.linspace(0, 2 * PI, 24, endpoint=False)]
    d = mesh(name, V, [(0, 1 + k, 1 + (k + 1) % 24) for k in range(24)], BLUEI, parent, smooth=False)
    star('Белая звезда', c + n * 0.004, n, up, R * 0.95, WHI, parent=d)
    return d

# ---------------------------------------------------------------- фюзеляж (s, ширина, верх, низ); s от среза стволов
RAW = [(0.6, 0.55, 2.25, 1.75), (1.0, 0.94, 2.58, 1.41), (1.5, 1.17, 2.69, 1.28), (2.0, 1.32, 2.74, 1.18), (3.0, 1.32, 2.80, 1.08),
       (4.5, 1.38, 2.88, 1.03), (8.0, 1.43, 2.88, 1.00), (9.5, 1.39, 2.75, 1.02), (11.0, 1.35, 2.60, 1.14), (12.0, 1.25, 2.45, 1.32),
       (13.0, 1.00, 2.38, 1.45), (14.0, 0.62, 2.33, 1.68), (14.8, 0.20, 2.25, 2.00)]
B = Body([(s, w, t - b, (t + b) / 2) for s, w, t, b in RAW], p=2.3)
COCK = (2.9, 4.4); CAB_TH = (math.radians(62), math.radians(118)); SPLIT = 10.0
TUR = (8.5, 9.4)
FR_S = [round(x, 2) for x in np.arange(0.9, 14.7, 0.4)]
STRONG = {s for s in FR_S if any(abs(s - a) < 0.21 for a in (COCK[0], 4.9, 6.9, SPLIT, 12.7))}
g_fus = group('01 • Фюзеляж: носовая и средняя часть', (0.6, 0, 0.4))
g_tail = group('02 • Хвостовая часть фюзеляжа', (-2.2, 0, 0.3))
f1 = group('Шпангоуты носовой и средней части', (0, 0, 0.3), g_fus); f2 = group('Стрингеры и лонжероны фюзеляжа', (0, 0, -0.25), g_fus)
f3 = group('Шпангоуты хвостовой части', (0, 0, 0.25), g_tail); f4 = group('Стрингеры хвостовой части', (0, 0, -0.25), g_tail)
for i, s in enumerate(FR_S):
    par = f3 if s > SPLIT else f1
    d = 0.10 if s in STRONG else 0.05
    open_ = (COCK[0] < s < COCK[1]) or (TUR[0] < s < TUR[1])
    if open_:
        B.ring(f'Шпангоут {i+1}', s, d, 0.025, FR, th0=CAB_TH[1], th1=CAB_TH[0] + 2 * PI, seg=48, parent=par)
    else:
        B.ring(f'Шпангоут {i+1}', s, d, 0.03 if s in STRONG else 0.02, FR, seg=48, parent=par)
for k in range(20):
    th = 2 * PI * k / 20
    if CAB_TH[0] - 0.05 < th < CAB_TH[1] + 0.05:
        B.stringer('Стрингер', th, 1.0, COCK[0], FR, parent=f2); B.stringer('Стрингер', th, COCK[1], TUR[0], FR, parent=f2)
        B.stringer('Стрингер', th, TUR[1], SPLIT - 0.02, FR, parent=f2)
    else:
        B.stringer('Стрингер', th, 1.0, SPLIT - 0.02, FR, parent=f2)
    B.stringer('Стрингер', th, SPLIT + 0.08, 14.6, FR, parent=f4, h=0.03)
for th in (math.radians(30), math.radians(150), math.radians(210), math.radians(330)):
    B.stringer('Лонжерон фюзеляжа', th, 1.5, SPLIT - 0.05, STL, h=0.06, b=0.04, parent=f2)
HS.append(('Шпангоуты и стрингеры', B.pt(11.0, math.radians(50)), 'Узкий высокий фюзеляж-полумонокок: шпангоуты, стрингеры, четыре лонжерона и работающая обшивка. В середине — бомбоотсек под крылом.'))

# ---------------------------------------------------------------- носовая батарея, кабины, бомбоотсек
g_cab = group('03 • Кабина лётчика и носовая батарея', (1.0, 0, 1.0))
zf = 1.55
for yy, zz in ((-0.3, 1.75), (0.3, 1.75), (-0.22, 2.05), (0.22, 2.05), (-0.36, 1.45), (0.36, 1.45)):
    cyl('Пулемёт 12,7 мм', (-0.0, yy * 0.6, zz + 0.12), (-1.9, yy, zz), 0.035, GUN, seg=10, parent=g_cab)
boxes = [((-2.3, 0, 1.55), (0.6, 0.9, 0.5)), ((-2.3, 0, 2.15), (0.6, 0.9, 0.35))]
for (c, sz) in boxes: box('Патронные ящики', c, sz, AMMO, parent=g_cab)
plate('Пол кабины', [(-2.9, 0.4, zf), (-4.5, 0.4, zf), (-4.5, -0.4, zf), (-2.9, -0.4, zf)], 0.02, CAB, parent=g_cab)
box('Приборная доска', (-3.05, 0, zf + 0.75), (0.05, 0.62, 0.32), BLK, parent=g_cab)
box('Кресло лётчика', (-3.85, 0, zf + 0.35), (0.48, 0.5, 0.12), SEAT, parent=g_cab)
plate('Бронеспинка', [(-4.08, 0.27, zf + 0.35), (-4.15, 0.27, zf + 1.15), (-4.15, -0.27, zf + 1.15), (-4.08, -0.27, zf + 0.35)], 0.04, STL, normal=(1, 0, 0.1), parent=g_cab)
cyl('Штурвальная колонка', (-3.35, 0, zf), (-3.3, 0, zf + 0.7), 0.03, BLK, parent=g_cab)
cyl('Штурвал', (-3.28, -0.17, zf + 0.75), (-3.28, 0.17, zf + 0.75), 0.025, BLK, parent=g_cab)
zb = 2.80
CANT = [(2.9, 0.2, zb), (3.3, 0.6, 3.0), (3.9, 0.64, 3.06), (4.4, 0.45, 2.95)]
Bc = Body([(s, w, 2 * (t - zb) + 0.02, zb) for s, w, t in CANT], p=2.4)
Bc.patch('Фонарь лётчика', 2.9, 4.4, 0, PI, GL, ns=16, nt=24, parent=g_cab)
for s in (2.91, 3.5, 4.39): Bc.ring('Переплёт фонаря', s, 0.03, 0.03, STL, th0=0.03, th1=PI - 0.03, seg=24, parent=g_cab)
HS.append(('Носовая батарея', (-1.4, 0.4, 2.0), 'Сплошной нос варианта A-20G: шесть крупнокалиберных пулемётов 12,7 мм с патронными ящиками. Из них стреляет лётчик.'))
HS.append(('Кабина лётчика', (-3.7, 0, 3.2), 'Одноместная кабина лётчика под фонарём, кресло с бронеспинкой. Штурмана в этом варианте нет.'))
g_gun = group('04 • Кабина стрелка и турель', (-0.4, 0, 1.4))
plate('Пол кабины стрелка', [(-8.0, 0.5, 1.25), (-10.0, 0.5, 1.25), (-10.0, -0.5, 1.25), (-8.0, -0.5, 1.25)], 0.02, CAB, parent=g_gun)
box('Сиденье стрелка', (-9.0, 0, 1.9), (0.4, 0.4, 0.1), SEAT, parent=g_gun)
revolve('Турель', [(8.55, 0.02), (8.6, 0.35), (8.95, 0.47), (9.35, 0.35), (9.4, 0.02)], lambda s: (0.0, 2.88), GL, seg=28, parent=g_gun)
for yy in (-0.12, 0.12): cyl('Спаренные пулемёты турели', (-9.0, yy, 3.0), (-10.2, yy, 3.08), 0.03, GUN, seg=8, parent=g_gun)
cyl('Нижний пулемёт', (-10.2, 0, 1.2), (-11.2, 0, 1.05), 0.03, GUN, seg=8, parent=g_gun)
HS.append(('Турель стрелка', (-9.0, 0, 3.6), 'Стрелок в средней кабине управляет электрифицированной турелью со спаренными пулемётами 12,7 мм и нижним пулемётом через люк в полу.'))
g_bb = group('09 • Бомбоотсек и баки', (0, 0, -1.2))
for s0 in (5.3, 6.1, 6.9):
    for yy in (-0.3, 0.3):
        revolve('Фугасная бомба', [(s0, 0.0), (s0 + 0.15, 0.13), (s0 + 0.35, 0.17), (s0 + 0.6, 0.17), (s0 + 0.75, 0.08)], (yy, 1.55), BOMB, seg=16, parent=g_bb, cap1=True)
box('Балочный держатель', (-6.3, 0, 2.05), (2.4, 0.1, 0.08), STL, parent=g_bb)
box('Фюзеляжный бак', (-7.9, 0, 2.2), (0.8, 1.05, 0.95), TANK, parent=g_bb)
HS.append(('Бомбоотсек', (-6.3, 0.8, 1.4), 'Бомбоотсек под центропланом на 900 кг бомб, створки открываются вниз. За ним — протектированный фюзеляжный бак.'))

# ---------------------------------------------------------------- крыло
ZW0 = 2.45; DIH = 0.06
def wz(y): return ZW0 + (y - 0.7) * DIH
def wst(y, le, te, t): return (y, le, te - le, wz(y), t)
WING = [wst(0.7, 4.95, 8.35, 0.16), wst(2.65, 4.97, 7.85, 0.155), wst(5.0, 4.98, 7.28, 0.14), wst(8.0, 5.02, 6.54, 0.11),
        wst(9.0, 5.1, 6.3, 0.10), wst(9.35, 5.45, 5.95, 0.09)]
XH = 0.74; YE = 2.65
WS = {}
for side, nm in ((1, 'левое'), (-1, 'правое')):
    W = Surf(WING, side=side); WS[side] = W
    g = group(f'0{5 if side > 0 else 6} • Крыло {nm}', (0, side * 2.4, 0.2))
    gs = group('Лонжероны и нервюры', (0, 0, 0), g)
    W.spar('Передний лонжерон', 0.22, 0.75, 8.8, STL, flange=0.07, parent=gs)
    W.spar('Задний лонжерон', 0.64, 0.75, 8.8, STL, flange=0.06, parent=gs)
    for u in np.arange(0.95, 8.9, 0.45): W.rib('Нервюра', float(u), 0.02, 0.72, FR, parent=gs)
    W.rib('Стыковая нервюра', 3.7, 0.0, 0.74, STL, thick=0.03, parent=gs)
    gm = group('Закрылки и элерон', (-0.5, side * 0.4, 0), g)
    W.solid('Закрылок', 0.8, 2.0, XH, 0.995, OD[0], parent=gm)
    W.solid('Закрылок', 3.4, 5.9, XH, 0.995, OD[0], parent=gm)
    W.solid('Элерон', 6.0, 8.6, XH, 0.995, OD[0], parent=gm)
    gk = group('Баки в крыле', (0, 0, -0.35), g)
    Wk = Surf([(u, le, c, z, t * 0.8) for (u, le, c, z, t) in WING], side=side)
    Wk.solid('Бак центроплана', 0.9, 1.9, 0.24, 0.6, TANK, parent=gk, nu=3)
    Wk.solid('Бак консоли', 3.8, 5.6, 0.24, 0.6, TANK, parent=gk, nu=4)
HS.append(('Крыло', WS[1].pt(6.0, 0.4, 1), 'Свободнонесущее крыло с прямой передней кромкой и поперечным V. Два лонжерона, нервюры, протектированные баки; на задней кромке закрылки и элероны.'))

# ---------------------------------------------------------------- двигатели R-2600 и винты
g_eng = group('08 • Двигатели R-2600 и винты', (1.4, 0, 0))
ZE = 2.15
for sg, nm in ((1, 'левый'), (-1, 'правый')):
    ge = group(f'Двигатель R-2600 {nm}', (0, sg * 0.4, 0.3), g_eng)
    ax = (sg * YE, ZE)
    revolve('Картер и редуктор', [(3.95, 0.10), (4.05, 0.25), (4.25, 0.30), (4.45, 0.32), (5.0, 0.34), (5.3, 0.30)], ax, ALU, seg=32, parent=ge, cap0=True)
    for row, s in ((0, 4.55), (1, 4.85)):
        for k in range(7):
            a = 2 * PI * k / 7 + row * PI / 7
            u = np.array([0, math.cos(a), math.sin(a)])
            p0 = np.array([-s, ax[0], ax[1]]) + u * 0.27
            cyl('Цилиндр', tuple(p0), tuple(p0 + u * 0.33), 0.08, ENG, seg=12, parent=ge)
            cyl('Головка цилиндра', tuple(p0 + u * 0.31), tuple(p0 + u * 0.4), 0.065, ALU, seg=10, parent=ge)
    revolve('Выхлопной коллектор', [(5.12, 0.62), (5.18, 0.66), (5.24, 0.62)], ax, EXH, seg=32, parent=ge)
    for k in range(4):
        a = 2 * PI * k / 4 + PI / 4
        p = np.array([-5.3, ax[0] + 0.28 * math.cos(a), ZE + 0.28 * math.sin(a)]); q = np.array([-6.2, ax[0] + 0.5 * math.cos(a), ZE + 0.5 * math.sin(a)])
        cyl('Моторама', tuple(p), tuple(q), 0.025, STL, parent=ge)
    gp = group('Воздушный винт', (0.8, 0, 0), ge)
    revolve('Кок винта', [(3.45, 0.02), (3.55, 0.14), (3.75, 0.22), (3.9, 0.24)], ax, ALU, seg=28, parent=gp, cap0=True, cap1=True)
    for k in range(3):
        a = math.radians(90 + k * 120)
        u = np.array([0, math.cos(a), math.sin(a)]); v = np.array([0, -math.sin(a), math.cos(a)])
        c0 = np.array([-3.75, ax[0], ax[1]])
        prof = [(0.22, 0.10), (0.4, 0.14), (0.9, 0.14), (1.35, 0.12), (1.65, 0.08), (1.72, 0.02)]
        pts = [c0 + u * r + v * hw for r, hw in prof] + [c0 + u * r - v * hw * 0.8 for r, hw in reversed(prof)]
        bl = plate('Лопасть', [tuple(p) for p in pts], 0.04, PROP, normal=(1, 0, 0), parent=gp)
        plate('Окраска законцовки', [tuple(c0 + u * 1.55 + v * 0.1), tuple(c0 + u * 1.72 + v * 0.02), tuple(c0 + u * 1.72 - v * 0.02), tuple(c0 + u * 1.55 - v * 0.08)], 0.045, TIPY, normal=(1, 0, 0), parent=bl)
HS.append(('Двигатели R-2600', (-4.7, YE + 0.9, ZE), 'Два звездообразных четырнадцатицилиндровых мотора воздушного охлаждения Wright R-2600 Twin Cyclone: два ряда по семь цилиндров, трёхлопастные винты изменяемого шага.'))

# ---------------------------------------------------------------- оперение
g_emp = group('07 • Оперение', (-2.2, 0, 1.2))
FIN = [(2.3, 11.6, 3.0, 0, 0.11), (4.6, 12.5, 1.95, 0, 0.10), (5.15, 13.0, 1.2, 0, 0.09), (5.3, 13.4, 0.5, 0, 0.08)]
F = Surf(FIN, vertical=True)
gk = group('Киль', (0, 0, 0.4), g_emp)
for xc in (0.25, 0.62): F.spar('Лонжерон киля', xc, 2.5, 5.0, STL, parent=gk)
for u in np.arange(2.8, 5.1, 0.35): F.rib('Нервюра киля', float(u), 0.03, 0.66, FR, parent=gk)
F.solid('Руль направления', 2.5, 5.1, 0.68, 0.995, OD[0], parent=group('Руль направления', (-0.4, 0, 0), g_emp))
gst = group('Стабилизатор и рули высоты', (0, 0, 0.4), g_emp)
def sz(y): return 2.55 + y * 0.105
STAB = [(0.6, 12.8, 1.95, sz(0.6), 0.11), (2.0, 12.95, 1.7, sz(2.0), 0.10), (2.8, 13.25, 1.3, sz(2.8), 0.09), (3.23, 13.75, 0.5, sz(3.23), 0.08)]
TS = {}
for side in (1, -1):
    S = Surf(STAB, side=side); TS[side] = S
    S.spar('Лонжерон стабилизатора', 0.25, 0.6, 3.0, STL, parent=gst); S.spar('Задний лонжерон', 0.62, 0.6, 3.0, FR, parent=gst)
    for u in np.arange(0.9, 3.1, 0.35): S.rib('Нервюра стабилизатора', float(u), 0.03, 0.62, FR, parent=gst)
    S.solid('Руль высоты', 0.7, 3.1, 0.64, 0.995, OD[0], parent=gst)
HS.append(('Оперение', TS[1].pt(1.8, 0.5, 1), 'Однокилевое оперение: стабилизатор с заметным поперечным V и рулями высоты, высокий киль с рулём направления.'))

# ---------------------------------------------------------------- шасси
g_gear = group('10 • Шасси', (0, 0, -1.4))
gn = group('Передняя опора', (0.6, 0, 0), g_gear)
SN = 2.1; RN = 0.33
cyl('Стойка передней опоры', (-SN - 0.1, 0, 1.2), (-SN, 0, RN + 0.12), 0.055, GEAR, parent=gn)
for sg in (1, -1): cyl('Вилка', (-SN, sg * 0.1, RN + 0.2), (-SN, sg * 0.1, RN), 0.024, GEAR, parent=gn)
wheel('Колесо передней опоры', (-SN, 0, RN), RN, 0.17, TYRE, HUB, parent=gn)
SG = 6.25; RW = 0.47
for side in (1, -1):
    gm = group('Основная опора ' + ('левая' if side > 0 else 'правая'), (0, side * 0.6, 0), g_gear)
    y = side * YE
    cyl('Стойка с амортизатором', (-SG + 0.1, y, 1.75), (-SG, y, RW + 0.1), 0.075, GEAR, parent=gm)
    cyl('Подкос', (-SG, y, 1.1), (-SG - 0.9, y, 1.7), 0.035, GEAR, parent=gm)
    cyl('Ось', (-SG, y - 0.18, RW), (-SG, y + 0.18, RW), 0.04, GEAR, parent=gm)
    wheel('Колесо основной опоры', (-SG, y, RW), RW, 0.28, TYRE, HUB, parent=gm)
HS.append(('Шасси', (-SG, YE + 0.5, 0.9), 'Трёхопорное шасси с носовым колесом. Основные опоры убираются назад в мотогондолы, передняя — назад в фюзеляж.'))

# ---------------------------------------------------------------- обшивка
g_skin = group('12 • Обшивка', (0, 0, 0)); g_cut = group('13 • Обшивка разреза', (0, 0, 0))
BANDS = [(0.6, 1.5), (1.5, COCK[0]), (COCK[0], COCK[1]), (COCK[1], 5.8), (5.8, 7.2), (7.2, TUR[0]), (TUR[0], TUR[1]), (TUR[1], SPLIT), (SPLIT, 11.6), (11.6, 13.2), (13.2, 14.8)]
QD = [('верх левая', 0, PI / 2), ('верх правая', PI / 2, PI), ('низ правая', PI, 1.5 * PI), ('низ левая', 1.5 * PI, 2 * PI)]
k = 0
for (s0, s1) in BANDS:
    opn = (s0, s1) in ((COCK[0], COCK[1]), (TUR[0], TUR[1]))
    for nm, t0, t1 in QD:
        pieces = [(t0, t1)]
        if opn and nm.startswith('верх'): pieces = [(t0, CAB_TH[0])] if t0 == 0 else [(CAB_TH[1], t1)]
        for a0, a1 in pieces:
            k += 1
            mats = OD if nm.startswith('верх') else GR
            mid = (a0 + a1) / 2
            p = np.array(B.pt((s0 + s1) / 2, mid)); v = p - np.array([-(s0 + s1) / 2, 0, B.sec((s0 + s1) / 2)[2]]); v[0] = 0; v = v / np.linalg.norm(v) * 0.45
            if s0 >= SPLIT - 1e-6: v = v + np.array([-0.9, 0, 0])
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and nm.endswith('левая') and s0 >= 1.49 and s1 <= 13.21: continue
                pn = B.patch(f'Панель фюзеляжа {k}: {nm} сторона, s {s0:.1f}–{s1:.1f} м', s0, s1, a0, a1, mats[k % 2], parent=root, explode=v, gap=0.006)
                if (s0, s1) == (SPLIT, 11.6) and nm == 'верх левая':
                    insignia('Опознавательный знак', B.pt(10.9, 0.25, -0.0), (0, 1, 0.25), (0, 0, 1), 0.38, pn)
                if (s0, s1) == (SPLIT, 11.6) and nm == 'верх правая':
                    insignia('Опознавательный знак', B.pt(10.9, PI - 0.25, -0.0), (0, -1, 0.25), (0, 0, 1), 0.38, pn)
for side in (1, -1):
    W = WS[side]; nmS = 'левая' if side > 0 else 'правая'
    for p, face, cut in skin_surface(W, f'Обшивка крыла: {nmS} половина', [(0.7, YE - 0.75), (YE - 0.75, YE + 0.75), (YE + 0.75, 6.0), (6.0, 9.0)], XH,
                                     OD, g_skin, g_cut, cut_faces=((1,) if side > 0 else ()), tip=9.35, ex_out=1.6):
        if face < 0:
            p.data.materials[0] = GR[0]
            for ch in p.children:
                if ch.type == 'MESH' and ch.data.materials[0] is OD[0]: ch.data.materials[0] = GR[0]
        if side > 0 and face > 0 and 'панель 3' in p.name:
            insignia('Опознавательный знак', W.pt(6.5, 0.4, 1), W.normal(6.5, 0.4, 1), (1, 0, 0), 0.6, p)
for p, face, cut in skin_surface(F, 'Обшивка киля', [(2.3, 5.15)], 0.68, OD, g_skin, g_cut, cut_faces=(1,), tip=5.3, nx=20): pass
for side in (1, -1):
    for p, face, cut in skin_surface(TS[side], f'Обшивка стабилизатора: {"левая" if side > 0 else "правая"} половина', [(0.6, 3.1)], 0.64, OD, g_skin, g_cut,
                 cut_faces=((1,) if side > 0 else ()), tip=3.23, nx=16):
        if face < 0:
            p.data.materials[0] = GR[0]
            for ch in p.children: ch.data.materials[0] = GR[0]
# мотогондолы
def nax(s): return float(np.interp(s, [3.9, 6.0, 9.4], [ZE, ZE + 0.05, wz(YE) - 0.05]))
for side in (1, -1):
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and side > 0: continue
        ax = lambda s, side=side: (side * YE, nax(s))
        revolve('Капот мотора', [(3.9, 0.55), (4.0, 0.68), (4.5, 0.74), (5.4, 0.74)], ax, OD[0], seg=40, parent=root, explode=(0.8, side * 0.8, 0.3))
        revolve('Мотогондола', [(5.4, 0.74), (6.8, 0.72), (8.4, 0.52), (9.4, 0.08)], ax, OD[1], seg=40, parent=root, explode=(0, side * 0.8, -0.5), cap1=True)
HS.append(('Обшивка и окраска', B.pt(7.0, math.radians(40)), 'Окраска ВВС США времён войны: оливковый верх, серый низ, опознавательные знаки. В режиме «Разрез» снят левый борт, верх левой половины крыла и левая мотогондола.'))

finish(OUT, 'a-20', HS, set(), 'a-20')
