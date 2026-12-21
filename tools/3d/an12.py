# Ан-12: военно-транспортный самолёт ОКБ О. К. Антонова (1957), высокоплан с четырьмя турбовинтовыми двигателями АИ-20.
# Конструктивная модель со съёмной обшивкой. Обводы сняты с чертежа трёх видов из рабочих папок «Форсажа»
# («Ан-12 три вида.svg», 27,92 px/м при PNG 2500×1400): длина ≈33,1 м без стволов, размах 38,0 м, фюзеляж ≈4,26 × 3,9 м.
# Внутренняя компоновка — по разрезу (кабина штурмана в остеклённом носу, РЛС под носом, кабина экипажа, грузовая кабина
# с полом и тельфером, грузовой люк в хвосте, кормовая стрелковая установка). Расстановка шпангоутов и агрегатов учебная.
# Окраска — ВВС: светло-серая эмаль, красные звёзды с белой окантовкой на киле и крыле.
# Запуск: python3 an12.py -- <папка вывода>
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from jetlib import reset, mat
from structlib import *

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/an12'
os.makedirs(OUT, exist_ok=True)
reset()

PAINT = [mat('Окраска: светло-серая', (0.70, 0.72, 0.72), 0.25, 0.42), mat('Окраска: светло-серая, лист 2', (0.66, 0.68, 0.68), 0.25, 0.45),
         mat('Окраска: светло-серая, лист 3', (0.74, 0.75, 0.75), 0.25, 0.40)]
METAL = [mat('Обшивка', (0.74, 0.75, 0.77), 0.82, 0.32), mat('Обшивка, лист 2', (0.68, 0.69, 0.71), 0.82, 0.36), mat('Обшивка, лист 3', (0.78, 0.78, 0.77), 0.8, 0.3)]
RED = mat('Окраска: звезда', (0.72, 0.06, 0.05), 0.05, 0.5)
WHT = mat('Окраска: окантовка звезды', (0.93, 0.93, 0.92), 0.0, 0.5)
WIN = mat('Иллюминатор', (0.08, 0.10, 0.13), 0.2, 0.15)
GLASS = mat('Остекление', (0.20, 0.30, 0.36), 0.1, 0.05, alpha=0.45)
FR = mat('Силовой набор (грунт)', (0.46, 0.52, 0.40), 0.15, 0.6)
STL = mat('Сталь', (0.42, 0.43, 0.45), 0.9, 0.35)
ENG = mat('Двигатель', (0.36, 0.35, 0.33), 0.85, 0.42)
HOT = mat('Горячая часть', (0.47, 0.38, 0.30), 0.8, 0.45)
FAN = mat('Лопатки компрессора', (0.20, 0.20, 0.22), 0.8, 0.4)
CAB = mat('Кабина', (0.30, 0.36, 0.34), 0.1, 0.65)
FLOOR = mat('Грузовой пол', (0.30, 0.29, 0.27), 0.4, 0.7)
SEAT = mat('Кресла экипажа', (0.22, 0.24, 0.22), 0.3, 0.6)
BENCH = mat('Откидные сиденья', (0.35, 0.40, 0.30), 0.0, 0.8)
BLK = mat('Приборная доска', (0.06, 0.06, 0.07), 0.1, 0.5)
TYRE = mat('Шина', (0.05, 0.05, 0.05), 0.0, 0.85)
HUB = mat('Колёсный диск', (0.55, 0.56, 0.58), 0.7, 0.4)
GEAR = mat('Стойки шасси', (0.62, 0.63, 0.65), 0.9, 0.28)
PART = mat('Перегородки', (0.80, 0.78, 0.72), 0.0, 0.7)
TANK = mat('Топливный бак', (0.45, 0.33, 0.20), 0.0, 0.8)
DARK = mat('Канал воздухозаборника', (0.10, 0.10, 0.11), 0.2, 0.7)
DOOR = mat('Контур люка', (0.80, 0.81, 0.82), 0.3, 0.4)
PROP = mat('Лопасти винта', (0.08, 0.08, 0.08), 0.3, 0.55)
TIPY = mat('Законцовки лопастей', (0.85, 0.72, 0.10), 0.0, 0.5)
ALU = mat('Корпус редуктора', (0.60, 0.61, 0.62), 0.9, 0.3)
RADOME = mat('Обтекатель РЛС', (0.18, 0.19, 0.19), 0.1, 0.6)
CARGO = mat('Груз: ящики', (0.40, 0.42, 0.28), 0.0, 0.85)
GUN = mat('Пушки', (0.12, 0.12, 0.13), 0.8, 0.4)
HS = []

def boxes(name, items, material, parent=None, explode=None):
    """Много параллелепипедов одним объектом: items=[(центр, размер)]."""
    V = []; F = []
    for (cx, cy, cz), (sx, sy, sz) in items:
        b = len(V); sx, sy, sz = sx / 2, sy / 2, sz / 2
        V += [(cx + x, cy + y, cz + z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
        F += [tuple(b + i for i in f) for f in [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]]
    return mesh(name, V, F, material, parent, smooth=False, explode=explode)

def disc_win(name, c, nrm, r, material, parent, flip, n=14):
    nrm = nrm / np.linalg.norm(nrm); ax = np.array([1.0, 0, 0]); up = np.cross(nrm, ax)
    V = [tuple(c + nrm * 0.012 + ax * r * math.cos(a) + up * r * math.sin(a)) for a in np.linspace(0, 2 * PI, n, endpoint=False)]
    f = tuple(range(n)); return mesh(name, V, [f[::-1] if flip else f], material, parent=parent, smooth=False)

def red_star(name, c, n, up, R, parent):
    star(name + ' (окантовка)', c, n, up, R * 1.18, WHT, parent=parent, lift=0.006)
    star(name, c, n, up, R, RED, parent=parent, lift=0.011)

# ---------------------------------------------------------------- фюзеляж (s, ширина, верх, низ)
RAW = [(0.02, 0.30, 2.72, 2.42), (0.3, 0.95, 3.02, 2.10), (0.6, 1.40, 3.25, 1.92), (1.0, 1.90, 3.50, 1.78), (1.5, 2.47, 3.62, 1.62),
       (2.0, 2.90, 3.76, 1.48), (2.5, 3.26, 4.10, 1.36), (3.0, 3.47, 4.38, 1.27), (3.5, 3.69, 4.56, 1.20), (4.0, 3.87, 4.70, 1.14),
       (4.5, 3.98, 4.79, 1.10), (5.0, 4.12, 4.86, 1.07), (5.5, 4.19, 4.91, 1.05), (6.5, 4.26, 4.95, 1.03), (19.5, 4.26, 4.95, 1.04),
       (20.5, 4.26, 4.96, 1.10), (21.5, 4.25, 5.02, 1.33), (22.5, 4.21, 5.12, 1.72), (23.5, 4.12, 5.30, 2.13), (24.5, 3.98, 5.55, 2.50),
       (25.5, 3.82, 5.85, 2.86), (26.5, 3.58, 6.15, 3.22), (27.5, 3.25, 6.45, 3.60), (28.5, 2.85, 6.66, 3.93), (29.5, 2.45, 6.76, 4.20),
       (30.5, 2.08, 6.76, 4.40), (31.3, 1.75, 6.62, 4.53), (31.9, 1.42, 6.40, 4.62), (32.4, 1.10, 6.08, 4.75)]
B = Body([(s, w, t - b, (t + b) / 2) for s, w, t, b in RAW], p=2.2)
SEND = 32.4
ZFL = 1.45          # грузовой пол
ZCK = 2.85          # пол кабины экипажа
SPLIT = 21.8        # стык с хвостовой частью, начало грузового люка
HATCH = (21.8, 28.8); HTH = 0.62   # люк: по s и полуширина по углу от низа
FR_S = [round(x, 2) for x in np.arange(0.6, 32.2, 0.6)]
STRONG_AT = (2.1, 6.6, 12.0, 14.3, 16.5, SPLIT, HATCH[1], 30.6)
STRONG = {s for s in FR_S if any(abs(s - a) < 0.31 for a in STRONG_AT)}
g_fus = group('01 • Фюзеляж: носовая и средняя часть', (0.6, 0, 0.3))
g_tail = group('02 • Хвостовая часть фюзеляжа', (-2.0, 0, 0.3))
f1 = group('Шпангоуты носовой и средней части', (0, 0, 0.4), g_fus); f2 = group('Стрингеры фюзеляжа', (0, 0, -0.3), g_fus)
f3 = group('Шпангоуты хвостовой части', (0, 0, 0.35), g_tail); f4 = group('Стрингеры хвостовой части', (0, 0, -0.3), g_tail)
B3 = 1.5 * PI
for i, s in enumerate(FR_S):
    par = f3 if s > SPLIT else f1
    strong = s in STRONG
    nm = f'Шпангоут {i+1}' + (' (усиленный)' if strong else '')
    if HATCH[0] + 0.1 < s < HATCH[1] - 0.1:
        # над вырезом люка шпангоут разомкнут снизу
        B.ring(nm, s, 0.13 if strong else 0.07, 0.03 if strong else 0.02, FR, th0=B3 + HTH, th1=B3 - HTH + 2 * PI, seg=48, parent=par)
    else:
        B.ring(nm, s, 0.13 if strong else 0.07, 0.03 if strong else 0.02, FR, seg=56, parent=par, solid_inner=abs(s - 6.6) < 0.31)
NSTR = 28
for k in range(NSTR):
    th = 2 * PI * k / NSTR
    dth = (th - B3 + PI) % (2 * PI) - PI
    B.stringer('Стрингер', th, 0.6, SPLIT - 0.03, FR, parent=f2, h=0.04, ns=40)
    if abs(dth) < HTH: continue
    B.stringer('Стрингер', th, SPLIT + 0.05, 31.8, FR, parent=f4, h=0.035, ns=24)
HS.append(('Шпангоуты и стрингеры', B.pt(17.5, math.radians(38)), 'Фюзеляж-полумонокок: шпангоуты, стрингеры и работающая обшивка. Усиленные шпангоуты стоят по узлам крыла, шасси и по краям грузового люка, люк окантован продольными балками.'))

# ---------------------------------------------------------------- кабина штурмана и экипажа
g_cab = group('03 • Кабина штурмана и экипажа', (1.4, 0, 0.6))
ZNV = 2.08
plate('Пол кабины штурмана', [(-0.45, 0.45, ZNV), (-2.1, 1.05, ZNV), (-2.1, -1.05, ZNV), (-0.45, -0.45, ZNV)], 0.03, CAB, parent=g_cab)
box('Кресло штурмана', (-1.25, 0, ZNV + 0.4), (0.45, 0.45, 0.1), SEAT, parent=g_cab)
plate('Спинка', [(-1.47, 0.22, ZNV + 0.45), (-1.55, 0.22, ZNV + 1.05), (-1.55, -0.22, ZNV + 1.05), (-1.47, -0.22, ZNV + 0.45)], 0.06, SEAT, normal=(1, 0, 0.15), parent=g_cab)
box('Прицел и столик штурмана', (-0.75, 0, ZNV + 0.65), (0.4, 0.55, 0.12), BLK, parent=g_cab)
box('Ступени в кабину лётчиков', (-2.25, 0.5, ZNV + 0.45), (0.35, 0.6, 0.9), CAB, parent=g_cab)
plate('Пол кабины лётчиков', [(-2.1, 1.25, ZCK), (-6.55, 1.75, ZCK), (-6.55, -1.75, ZCK), (-2.1, -1.25, ZCK)], 0.03, CAB, parent=g_cab)
box('Приборная доска', (-2.4, 0, ZCK + 0.8), (0.08, 1.45, 0.36), BLK, parent=g_cab)
box('Центральный пульт', (-2.75, 0, ZCK + 0.45), (0.55, 0.32, 0.35), BLK, parent=g_cab)
box('Верхний щиток', (-3.0, 0, ZCK + 1.22), (0.5, 0.45, 0.05), BLK, parent=g_cab)
for yy in (0.5, -0.5):
    box('Кресло пилота', (-3.1, yy, ZCK + 0.42), (0.5, 0.5, 0.12), SEAT, parent=g_cab)
    plate('Спинка', [(-3.33, yy + 0.24, ZCK + 0.47), (-3.43, yy + 0.24, ZCK + 1.15), (-3.43, yy - 0.24, ZCK + 1.15), (-3.33, yy - 0.24, ZCK + 0.47)], 0.06, SEAT, normal=(1, 0, 0.15), parent=g_cab)
    cyl('Штурвальная колонка', (-2.72, yy, ZCK + 0.05), (-2.67, yy, ZCK + 0.75), 0.03, BLK, parent=g_cab)
    cyl('Штурвал', (-2.65, yy - 0.15, ZCK + 0.8), (-2.65, yy + 0.15, ZCK + 0.8), 0.025, BLK, parent=g_cab)
box('Место бортмеханика', (-3.95, 0, ZCK + 0.4), (0.42, 0.42, 0.12), SEAT, parent=g_cab)
box('Пульт бортмеханика', (-4.1, 1.35, ZCK + 0.6), (0.9, 0.35, 0.8), BLK, parent=g_cab)
box('Рабочее место радиста', (-4.4, -1.35, ZCK + 0.6), (0.9, 0.35, 0.8), BLK, parent=g_cab)
box('Кресло радиста', (-4.4, -0.9, ZCK + 0.4), (0.42, 0.42, 0.1), SEAT, parent=g_cab)
boxes('Сиденья сопровождающих', [((-5.3 - 0.55 * k, sg * 1.45, ZCK + 0.4), (0.45, 0.45, 0.1)) for k in range(2) for sg in (1, -1)], SEAT, parent=g_cab)
box('Ниша передней опоры', (-4.7, 0, 2.05), (2.2, 0.9, 1.4), PART, parent=g_cab)
B.ring('Гермоперегородка кабины', 6.6, 2.2, 0.04, PART, seg=48, parent=g_cab)
# остекление носа штурмана с переплётом
gn_gl = group('Остекление кабины штурмана', (0.8, 0, 0), g_cab)
B.patch('Остекление носа', 0.02, 1.05, 0, 2 * PI, GLASS, parent=gn_gl, inset=-0.004, ns=14, nt=40)
for s in (0.25, 0.55, 0.85):
    B.ring('Переплёт остекления', s, 0.03, 0.025, STL, seg=40, parent=gn_gl)
for k in range(8):
    B.stringer('Переплёт остекления', PI / 4 * k + PI / 8, 0.05, 1.05, STL, h=0.03, b=0.03, parent=gn_gl, ns=10)
revolve('Обтекатель РЛС', [(0.55, 0.05), (0.75, 0.30), (1.1, 0.42), (1.5, 0.42), (1.85, 0.30), (2.05, 0.05)], (0, 1.86), RADOME, seg=28, parent=g_cab, cap0=True, cap1=True)
box('Антенна РЛС', (-1.3, 0, 1.75), (0.08, 0.6, 0.35), STL, parent=g_cab)
HS.append(('Кабина штурмана', (-0.6, 0, 2.6), 'Штурман сидит в остеклённом носу, под ним — обтекатель панорамной РЛС. Кабина штурмана, лётчиков, бортмеханика и радиста герметична.'))
HS.append(('Кабина экипажа', (-3.1, 0, ZCK + 1.3), 'Два лётчика рядом, за ними бортмеханик и радист, сзади сиденья сопровождающих. Пол кабины поднят над нишей передней опоры.'))

# ---------------------------------------------------------------- грузовая кабина
g_crg = group('04 • Грузовая кабина', (0, 0, 0.35))
def half_at(s, z):
    w, h, zc = B.sec(s); a, b = w / 2, h / 2
    return a * max(1 - ((zc - z) / b) ** 2, 0.02) ** 0.5
fl = []
for s in FR_S:
    if 6.6 < s < SPLIT + 0.1:
        fl.append(((-s, 0, ZFL - 0.09), (0.05, 2 * half_at(s, ZFL - 0.1) - 0.1, 0.16)))
boxes('Поперечные балки пола', fl, FR, parent=g_crg)
for yy in (-1.1, -0.4, 0.4, 1.1):
    box('Продольная балка пола', (-(6.6 + SPLIT) / 2, yy, ZFL - 0.03), (SPLIT - 6.6, 0.05, 0.07), FR, parent=g_crg)
HW = half_at(12, ZFL) - 0.06
plate('Грузовой пол', [(-6.62, HW, ZFL), (-SPLIT, HW - 0.2, ZFL), (-SPLIT, -HW + 0.2, ZFL), (-6.62, -HW, ZFL)], 0.03, FLOOR, parent=g_crg)
boxes('Швартовочные узлы', [((-7.2 - 1.1 * k, sg * 1.2, ZFL + 0.02), (0.08, 0.08, 0.03)) for k in range(14) for sg in (1, -1)], STL, parent=g_crg)
ZT = 4.45
g_tf = group('Тельфер', (0, 0, 0.2), g_crg)
for yy in (0.55, -0.55):
    box('Балка тельфера', (-(7.0 + 24.6) / 2, yy, ZT), (17.6, 0.1, 0.14), STL, parent=g_tf)
boxes('Подвески балок тельфера', [((-s_, yy, ZT + 0.2), (0.06, 0.06, 0.3)) for s_ in np.arange(7.8, 24.5, 1.8) for yy in (0.55, -0.55)], STL, parent=g_tf)
box('Тележка тельфера', (-19.5, 0, ZT - 0.12), (0.5, 1.3, 0.18), STL, parent=g_tf)
cyl('Трос тельфера', (-19.5, 0, ZT - 0.2), (-19.5, 0, 2.9), 0.012, STL, parent=g_tf)
box('Крюк', (-19.5, 0, 2.85), (0.12, 0.06, 0.15), STL, parent=g_tf)
# откидные сиденья вдоль бортов
for sg in (1, -1):
    y = sg * (half_at(14, ZFL + 0.5) - 0.3)
    box('Откидные сиденья', (-14.5, y, ZFL + 0.45), (13.0, 0.4, 0.05), BENCH, parent=g_crg)
    box('Спинка сидений', (-14.5, sg * (abs(y) + 0.18), ZFL + 0.8), (13.0, 0.04, 0.55), BENCH, parent=g_crg)
boxes('Груз: ящики', [((-8.0, 0.0, ZFL + 0.5), (1.6, 1.5, 1.0)), ((-9.8, 0.3, ZFL + 0.4), (1.3, 1.2, 0.8)), ((-9.8, -0.6, ZFL + 0.3), (1.0, 0.7, 0.6)),
                      ((-11.4, 0.0, ZFL + 0.6), (1.4, 1.6, 1.2)), ((-11.4, 0.0, ZFL + 1.4), (0.9, 1.0, 0.4))], CARGO, parent=g_crg)
HS.append(('Грузовая кабина', (-14.5, 0, 3.4), 'Негерметичная грузовая кабина длиной около 13,5 м: пол с узлами швартовки, откидные сиденья вдоль бортов и тельфер на балках под потолком для подъёма грузов.'))

# ---------------------------------------------------------------- крыло
def wz(y): return 4.95 - 0.10 * min(y, 9.5) / 9.5 - (max(y - 9.5, 0) * 0.016)
def wle(y): return 11.4 + 0.175 * y
def wst(y, te, t): return (y, wle(y), te - wle(y), wz(y), t)
WING = [wst(0.0, 16.55, 0.17), wst(2.13, 16.55, 0.17), wst(9.5, 16.55, 0.15), wst(15.0, 16.55, 0.13), wst(18.3, 16.55, 0.12), (19.0, 15.0, 1.3, wz(19.0), 0.11)]
XH = 0.71
YE = (4.74, 9.49); ZE = (4.55, 4.47); SP = (9.4, 10.2)   # двигатели: y, z оси, плоскость винта
FLAPS = [(2.3, 4.0), (5.5, 8.75), (10.3, 12.9)]; AIL = (13.1, 18.3)
WS = {}
for side, nm in ((1, 'левое'), (-1, 'правое')):
    W = Surf(WING, side=side); WS[side] = W
    g = group(f'0{5 if side > 0 else 6} • Крыло {nm}', (0, side * 2.3, 0.8))
    gs = group('Лонжероны и нервюры', (0, 0, 0), g)
    W.spar('Передний лонжерон', 0.18, 0.05, 18.6, STL, flange=0.09, parent=gs)
    W.spar('Задний лонжерон', 0.64, 0.05, 18.6, STL, flange=0.08, parent=gs)
    for u in np.arange(0.5, 18.6, 0.55): W.rib('Нервюра', float(u), 0.02, 0.70, FR, parent=gs)
    for u in (4.0, 9.5): W.rib('Стыковая нервюра', u, 0.0, 0.70, STL, thick=0.04, parent=gs)
    gm = group('Закрылки и элерон', (-0.6, side * 0.4, 0), g)
    for f0, f1_ in FLAPS: W.solid('Двухщелевой закрылок', f0, f1_, XH, 0.995, METAL[2], parent=gm)
    W.solid('Элерон', AIL[0], AIL[1], XH, 0.995, METAL[2], parent=gm)
    gk = group('Мягкие топливные баки', (0, 0, -0.5), g)
    Wk = Surf([(u, le, c, z, t * 0.78) for (u, le, c, z, t) in WING], side=side)
    for a0, a1 in ((0.3, 4.0), (5.5, 9.3), (10.3, 14.2), (14.4, 17.0)):
        Wk.solid('Группа мягких баков', a0, a1, 0.21, 0.61, TANK, parent=gk, nu=6)
HS.append(('Крыло', WS[1].pt(15.5, 0.4, 1), 'Высокорасположенное двухлонжеронное крыло из центроплана и отъёмных консолей с небольшим отрицательным поперечным V. Между лонжеронами — группы мягких топливных баков.'))
HS.append(('Механизация крыла', WS[-1].pt(7.0, 0.86, 1), 'Двухщелевые закрылки в три секции на каждой половине и элероны на концевых частях крыла.'))

# ---------------------------------------------------------------- двигатели АИ-20 и винты АВ-68
g_eng = group('08 • Двигатели АИ-20 и винты', (1.2, 0, 0))
NAC = []
for side in (1, -1):
    for i in range(2):
        nm = ('левый' if side > 0 else 'правый') + (' внутренний' if i == 0 else ' внешний')
        y = side * YE[i]; z = ZE[i]; d = SP[i] - 9.4
        ge = group(f'Двигатель АИ-20 {nm}', (0, side * 2.3, 0.8), g_eng)
        ax = (y, z)
        revolve('Редуктор', [(9.65 + d, 0.10), (9.75 + d, 0.30), (10.0 + d, 0.36), (10.3 + d, 0.34), (10.45 + d, 0.27)], ax, ALU, seg=28, parent=ge, cap0=True)
        revolve('Канал воздухозаборника', [(9.72 + d, 0.44), (10.2 + d, 0.43), (10.6 + d, 0.34)], ax, DARK, seg=28, parent=ge)
        revolve('Корпус компрессора', [(10.45 + d, 0.30), (10.6 + d, 0.33), (11.4 + d, 0.31), (12.1 + d, 0.28)], ax, ENG, seg=28, parent=ge)
        for k, s in enumerate(np.linspace(10.6, 12.0, 10)):
            r = 0.31 - 0.07 * k / 9
            revolve('Ступень компрессора', [(s + d - 0.025, 0.05), (s + d, r - 0.01), (s + d + 0.025, 0.05)], ax, FAN, seg=20, parent=ge)
        revolve('Кольцевая камера сгорания', [(12.1 + d, 0.28), (12.25 + d, 0.35), (12.8 + d, 0.35), (12.95 + d, 0.29)], ax, HOT, seg=28, parent=ge)
        revolve('Трёхступенчатая турбина', [(12.95 + d, 0.29), (13.1 + d, 0.31), (13.35 + d, 0.28)], ax, HOT, seg=28, parent=ge)
        revolve('Выхлопная труба', [(13.35 + d, 0.27), (14.5 + d, 0.27), (16.0 + d, 0.25), (16.95 + d, 0.23)], (y, z - 0.03), HOT, seg=24, parent=ge)
        box('Маслорадиатор', (-(11.4 + d), y, z - 0.5), (0.6, 0.4, 0.16), HOT, parent=ge)
        for k in range(4):
            a = 2 * PI * k / 4 + PI / 4
            p = np.array([-(11.3 + d), y + 0.34 * math.cos(a), z + 0.34 * math.sin(a)]); q = np.array([-(12.4 + d), y + 0.58 * math.cos(a), z + 0.58 * math.sin(a)])
            cyl('Подкос подмоторной рамы', tuple(p), tuple(q), 0.025, STL, parent=ge)
        gp = group('Воздушный винт АВ-68', (0.7, 0, 0), ge)
        s0 = 8.76 + d
        revolve('Кок винта', [(s0, 0.02), (s0 + 0.12, 0.17), (s0 + 0.35, 0.32), (s0 + 0.62, 0.41), (s0 + 0.92, 0.43)], ax, ALU, seg=28, parent=gp, cap0=True, cap1=True)
        c0 = np.array([-SP[i], y, z])
        for k in range(4):
            a = math.radians(45 + k * 90 + (20 if i else 0))
            u = np.array([0, math.cos(a), math.sin(a)]); v = np.array([0, -math.sin(a), math.cos(a)]); xx = np.array([1.0, 0, 0])
            prof = [(0.36, 0.13), (0.6, 0.18), (1.1, 0.19), (1.6, 0.16), (2.05, 0.11), (2.25, 0.03)]
            pts = [c0 + u * r + v * hw + xx * hw * 0.5 for r, hw in prof] + [c0 + u * r - v * hw * 0.8 - xx * hw * 0.4 for r, hw in reversed(prof)]
            bl = plate('Лопасть', [tuple(p) for p in pts], 0.05, PROP, normal=(1, 0, 0), parent=gp)
            plate('Окраска законцовки', [tuple(c0 + u * 2.07 + v * 0.105 + xx * 0.05), tuple(c0 + u * 2.25 + v * 0.03), tuple(c0 + u * 2.25 - v * 0.03), tuple(c0 + u * 2.07 - v * 0.09 - xx * 0.04)], 0.055, TIPY, normal=(1, 0, 0), parent=bl)
        NAC.append((side, i, y, z, d))
HS.append(('Двигатели АИ-20', (-11.5, YE[0] + 0.9, ZE[0]), 'Четыре одновальных турбовинтовых АИ-20 конструкции А. Г. Ивченко: редуктор впереди, кольцевой воздухозаборник, десятиступенчатый осевой компрессор, кольцевая камера сгорания и трёхступенчатая турбина. Выхлопная труба проходит под крылом к концу мотогондолы.'))
HS.append(('Воздушные винты АВ-68', (-SP[1], YE[1], ZE[1] + 2.4), 'Четырёхлопастные флюгируемые винты АВ-68 диаметром 4,5 м с изменяемым шагом.'))

# ---------------------------------------------------------------- оперение
g_emp = group('07 • Оперение', (-2.6, 0, 1.0))
def fle(z): return 27.4 + (z - 7.6) * 0.56
def fte(z): return 31.75 - (z - 6.4) * 0.155
FIN = [(6.2, fle(6.2), fte(6.2) - fle(6.2), 0, 0.12), (7.6, fle(7.6), fte(7.6) - fle(7.6), 0, 0.12), (10.0, fle(10.0), fte(10.0) - fle(10.0), 0, 0.11),
       (10.95, fle(10.95), fte(10.95) - fle(10.95), 0, 0.10), (11.25, 29.75, 1.1, 0, 0.09)]
F = Surf(FIN, vertical=True)
FK = Surf([(4.9, 22.6, 6.0, 0, 0.05), (5.6, 23.9, 4.6, 0, 0.06), (6.4, 25.4, 3.0, 0, 0.08), (7.0, 26.5, 1.8, 0, 0.10), (7.62, 27.38, 0.7, 0, 0.12)], vertical=True)
gk = group('Киль и форкиль', (0, 0, 0.6), g_emp)
for xc in (0.2, 0.64): F.spar('Лонжерон киля', xc, 6.4, 11.0, STL, parent=gk)
for u in np.arange(6.8, 11.0, 0.42): F.rib('Нервюра киля', float(u), 0.03, 0.68, FR, parent=gk)
F.solid('Руль направления', 6.7, 11.05, 0.70, 0.995, METAL[2], parent=group('Руль направления', (-0.6, 0, 0), g_emp))
gst = group('Стабилизатор и рули высоты', (0, 0, 0.5), g_emp)
ZS = 5.12
def sle(y): return 28.85 + (y - 1.0) * 0.30
def ste(y): return 32.25 - (y - 1.0) * 0.055
STAB = [(0.5, 28.6, 3.7, ZS, 0.12), (1.0, sle(1.0), ste(1.0) - sle(1.0), ZS, 0.12), (3.5, sle(3.5), ste(3.5) - sle(3.5), ZS + 0.04, 0.11),
        (5.6, sle(5.6), ste(5.6) - sle(5.6), ZS + 0.08, 0.10), (6.0, 30.55, 1.25, ZS + 0.09, 0.09)]
TS = {}
for side in (1, -1):
    S = Surf(STAB, side=side); TS[side] = S
    S.spar('Лонжерон стабилизатора', 0.22, 0.6, 5.7, STL, parent=gst); S.spar('Задний лонжерон', 0.64, 0.6, 5.7, FR, parent=gst)
    for u in np.arange(1.0, 5.7, 0.42): S.rib('Нервюра стабилизатора', float(u), 0.03, 0.64, FR, parent=gst)
    S.solid('Руль высоты', 1.0, 5.75, 0.66, 0.995, METAL[2], parent=gst)
HS.append(('Оперение', F.pt(9.5, 0.4, 1), 'Киль с большим форкилем и рулём направления, стабилизатор с рулями высоты на хвостовой части фюзеляжа. В киле и стабилизаторе по два лонжерона.'))

# ---------------------------------------------------------------- кормовая стрелковая установка
g_gun = group('09 • Кормовая стрелковая установка', (-3.0, 0, 0.3))
ZG = 5.36
revolve('Турель', [(32.2, 0.50), (32.45, 0.53), (32.75, 0.45), (32.95, 0.28), (33.02, 0.05)], (0, ZG), METAL[0], seg=32, parent=g_gun, cap1=True)
for sg in (1, -1):
    cyl('Ствол пушки АМ-23', (-32.6, sg * 0.17, ZG - 0.05), (-33.75, sg * 0.17, ZG - 0.05), 0.035, GUN, parent=g_gun)
    cyl('Дульный тормоз', (-33.62, sg * 0.17, ZG - 0.05), (-33.8, sg * 0.17, ZG - 0.05), 0.05, GUN, parent=g_gun)
    cyl('Ствольная коробка', (-32.0, sg * 0.17, ZG - 0.05), (-32.65, sg * 0.17, ZG - 0.05), 0.08, GUN, parent=g_gun)
boxes('Патронные ящики', [((-30.2, 0.35, 4.85), (0.7, 0.3, 0.4)), ((-30.2, -0.35, 4.85), (0.7, 0.3, 0.4))], CARGO, parent=g_gun)
box('Сиденье стрелка', (-31.3, 0, 4.95), (0.4, 0.4, 0.08), SEAT, parent=g_gun)
plate('Спинка', [(-31.08, 0.2, 5.0), (-31.0, 0.2, 5.6), (-31.0, -0.2, 5.6), (-31.08, -0.2, 5.0)], 0.06, SEAT, normal=(1, 0, -0.1), parent=g_gun)
box('Прицельная станция', (-31.9, 0, 5.75), (0.3, 0.35, 0.25), BLK, parent=g_gun)
B.ring('Гермоперегородка кабины стрелка', 30.6, 1.2, 0.04, PART, seg=40, parent=g_gun)
HS.append(('Кормовая установка', (-32.7, 0, ZG + 0.4), 'Кормовая установка с двумя 23-мм пушками АМ-23. Стрелок сидит в отдельной герметичной кабине в хвосте фюзеляжа.'))

# ---------------------------------------------------------------- шасси
g_gear = group('10 • Шасси', (0, 0, -1.2))
gn = group('Передняя опора', (0.8, 0, 0), g_gear)
SN = 4.7; RN = 0.45
cyl('Стойка передней опоры', (-SN + 0.08, 0, 1.75), (-SN, 0, RN + 0.05), 0.07, GEAR, parent=gn)
cyl('Подкос передней опоры', (-SN + 0.02, 0, 0.95), (-SN + 0.75, 0, 1.5), 0.035, GEAR, parent=gn)
for yy in (-0.2, 0.2): wheel('Колесо передней опоры', (-SN, yy, RN), RN, 0.24, TYRE, HUB, parent=gn)
cyl('Ось', (-SN, -0.33, RN), (-SN, 0.33, RN), 0.04, GEAR, parent=gn)
for sg in (1, -1):
    plate('Створка ниши', [(-3.7, sg * 0.46, 1.1), (-5.6, sg * 0.46, 1.04), (-5.6, sg * 0.5, 0.55), (-3.7, sg * 0.5, 0.6)], 0.015, METAL[0], normal=(0, 1, 0), parent=gn)
SG = 14.25; RW = 0.53; YG = 2.46; WB = 0.55
for side in (1, -1):
    gm = group('Основная опора ' + ('левая' if side > 0 else 'правая'), (0, side * 0.8, 0), g_gear)
    y = side * YG
    cyl('Стойка с амортизатором', (-SG + 0.1, y, 2.2), (-SG, y, RW + 0.1), 0.095, GEAR, parent=gm)
    cyl('Подкос', (-SG, y, 1.2), (-SG - 0.9, side * 2.2, 2.1), 0.045, GEAR, parent=gm)
    cyl('Подкос', (-SG, y, 1.2), (-SG + 0.9, side * 2.2, 2.1), 0.045, GEAR, parent=gm)
    cyl('Балка тележки', (-SG - WB - 0.1, y, RW), (-SG + WB + 0.1, y, RW), 0.06, GEAR, parent=gm)
    for ds in (-WB, WB):
        for yy in (-0.18, 0.18):
            wheel('Колесо основной опоры', (-SG + ds, y + yy, RW), RW, 0.28, TYRE, HUB, parent=gm)
        cyl('Ось', (-SG + ds, y - 0.36, RW), (-SG + ds, y + 0.36, RW), 0.05, GEAR, parent=gm)
    for ds in (-0.55, 0.55):
        plate('Створка ниши', [(-SG + ds - 0.5, side * 2.84, 1.76), (-SG + ds + 0.5, side * 2.84, 1.76), (-SG + ds + 0.47, side * 2.9, 1.3), (-SG + ds - 0.47, side * 2.9, 1.3)], 0.02, PAINT[1], normal=(0, 1, 0), parent=gm)
HS.append(('Шасси', (-SG, YG + 0.7, 1.2), 'Носовая опора со спаренными колёсами и две основные опоры с четырёхколёсными тележками. Основные опоры убираются в обтекатели по бортам фюзеляжа, грузовая кабина остаётся свободной.'))

# ---------------------------------------------------------------- грузовой люк и аппарели
g_hat = group('11 • Окантовка грузового люка и аппарели', (0, 0, -0.7))
for sg in (1, -1):
    th = B3 + sg * HTH
    B.stringer('Продольная балка люка', th, SPLIT - 0.4, HATCH[1] + 0.3, STL, h=0.14, b=0.06, parent=g_hat, ns=24)
for s_ in HATCH:
    B.ring('Поперечная балка люка', s_, 0.16, 0.08, STL, th0=B3 - HTH - 0.08, th1=B3 + HTH + 0.08, seg=16, parent=g_hat)
gap_ = group('Съёмные погрузочные аппарели', (0, 0, 0.6), g_hat)
for sg in (1, -1):
    yy = sg * 0.75
    plate('Аппарель (по-походному)', [(-17.2, yy - 0.28, ZFL + 0.05), (-21.4, yy - 0.28, ZFL + 0.05), (-21.4, yy + 0.28, ZFL + 0.05), (-17.2, yy + 0.28, ZFL + 0.05)], 0.06, STL, parent=gap_)
    boxes('Рёбра аппарели', [((-19.3, yy + d, ZFL + 0.11), (4.2, 0.04, 0.06)) for d in (-0.26, 0, 0.26)], STL, parent=gap_)
HS.append(('Грузовой люк', (-25.6, 0, 2.2), 'Люк в нижней части хвоста: передняя створка опускается, две боковые уходят внутрь. Технику закатывают по съёмным аппарелям, лёгкие грузы поднимает тельфер.'))

# ---------------------------------------------------------------- обшивка с окраской
g_skin = group('12 • Обшивка', (0, 0, 0)); g_cut = group('13 • Обшивка разреза', (0, 0, 0))
BANDS = [(1.05, 2.05), (2.05, 2.45), (2.45, 2.9), (2.9, 3.75), (3.75, 5.4), (5.4, 7.4), (7.4, 9.4), (9.4, 11.4), (11.4, 13.4), (13.4, 15.4), (15.4, 17.4), (17.4, 19.4),
         (19.4, 21.0), (21.0, SPLIT), (SPLIT, 24.4), (24.4, 26.6), (26.6, HATCH[1]), (HATCH[1], 30.6), (30.6, SEND)]
SECT = [('верх левая', 0.0, PI / 2), ('верх правая', PI / 2, PI), ('низ правая', PI, B3 - HTH), ('низ средняя', B3 - HTH, B3 + HTH), ('низ левая', B3 + HTH, 2 * PI)]
WINS = [5.24, 6.13, 7.37, 8.27, 15.1, 16.0, 17.1, 18.0, 19.0]
DOOR_R = (10.9, 12.1)
# вырезы под фонарь кабины лётчиков (по углу th, градусы)
HOLES = {(2.05, 2.45): [(40, 140)], (2.45, 2.9): [(26, 154)], (2.9, 3.75): [(18, 48), (132, 162)]}
def sect_for(s0, s1):
    hl = HOLES.get((s0, s1))
    if not hl: return SECT
    out = []; a = 0.0
    for h0, h1 in hl + [(180, 180)]:
        b_ = math.radians(h0)
        if b_ - a > 1e-4:
            mid = (a + b_) / 2
            out.append(('верх ' + ('левая' if b_ <= PI / 2 + 1e-6 else 'правая' if a >= PI / 2 - 1e-6 else 'средняя'), a, b_))
        a = math.radians(h1)
    return out + [x for x in SECT if x[0].startswith('низ')]
k = 0
for (s0, s1) in BANDS:
    for nm, a0, a1 in sect_for(s0, s1):
        if nm == 'низ средняя' and s0 >= HATCH[0] - 1e-6 and s1 <= HATCH[1] + 1e-6: continue
        k += 1
        m = PAINT[k % 3]
        p = np.array(B.pt((s0 + s1) / 2, (a0 + a1) / 2)); v = p - np.array([-(s0 + s1) / 2, 0, B.sec((s0 + s1) / 2)[2]]); v[0] = 0; v = v / np.linalg.norm(v) * 0.7
        if s0 >= SPLIT - 1e-6: v = v + np.array([-1.6, 0, 0])
        ns = max(4, int((s1 - s0) / 0.14) + 2); nt = max(4, int(abs(a1 - a0) * 9) + 2)
        for root, cut in ((g_skin, False), (g_cut, True)):
            if cut and nm.endswith('левая') and 1.0 < s0 and s1 < 31.0: continue
            pn = B.patch(f'Панель фюзеляжа {k}: {nm} сторона, s {s0:.1f}–{s1:.1f} м', s0, s1, a0, a1, m, parent=root, explode=v, gap=0.007, ns=ns, nt=nt)
            if nm in ('верх левая', 'низ левая', 'верх правая', 'низ правая'):
                sg = 1 if nm.endswith('левая') else -1
                th_mid = 0.0 if sg > 0 else PI
                for s in WINS:
                    if s0 + 0.2 < s < s1 - 0.2:
                        th = th_mid + sg * 0.03
                        if not (a0 <= th <= a1): continue
                        c = np.array(B.pt(s, th)); nrm = c - np.array([-s, 0, B.sec(s)[2]]); nrm[0] = 0
                        disc_win('Иллюминатор грузовой кабины', c, nrm, 0.19, WIN, pn, flip=sg < 0)
                if sg < 0 and nm.startswith('низ') and s0 < DOOR_R[0] and DOOR_R[1] < s1:
                    B.patch('Входная дверь', DOOR_R[0], DOOR_R[1], PI + 0.02, PI + 0.55, DOOR, parent=pn, inset=-0.004, ns=6, nt=6)
                if nm.startswith('верх') and s0 < 31.3 < s1:
                    tc = 0.5 if sg > 0 else PI - 0.5
                    B.patch('Остекление кабины стрелка', 30.9, 31.9, tc - 0.28, tc + 0.28, GLASS, parent=pn, inset=-0.01, ns=6, nt=6)
# створки грузового люка — часть обшивки, с подкрепляющими профилями изнутри
for root in (g_skin, g_cut):
    gd = group('Створки грузового люка', (0, 0, -0.6), root)
    rp = B.patch('Передняя створка люка (рампа)', HATCH[0] + 0.02, 24.4, B3 - HTH, B3 + HTH, PAINT[1], parent=gd, ns=12, nt=14, gap=0.006)
    for s_ in np.arange(22.4, 24.3, 0.6):
        B.ring('Подкрепление створки', float(s_), 0.07, 0.02, FR, th0=B3 - HTH + 0.03, th1=B3 + HTH - 0.03, seg=14, parent=rp)
    for sg, nm in ((1, 'левая'), (-1, 'правая')):
        a0, a1 = sorted((B3, B3 + sg * HTH))
        dp = B.patch(f'Боковая створка люка, {nm}', 24.42, HATCH[1] - 0.02, a0 + 0.004, a1 - 0.004, PAINT[2], parent=gd, ns=16, nt=8, gap=0.006, explode=(0, sg * 0.25, 0))
        for s_ in np.arange(25.0, 28.6, 0.6):
            B.ring('Подкрепление створки', float(s_), 0.07, 0.02, FR, th0=a0 + 0.03, th1=a1 - 0.03, seg=8, parent=dp)
for root in (g_skin, g_cut):
    B.patch('Носовое кольцо обшивки', 1.02, 1.08, 0, 2 * PI, PAINT[0], parent=root, explode=(0.6, 0, 0), ns=3, nt=48)
# обтекатели основных опор: «щёки» в нижней части бортов, переходящие в обводы фюзеляжа
CH_S = (10.4, 18.3); CH_C = (1.4, 2.05); CH_AY, CH_BT, CH_BB, CH_Q = 1.62, 0.6, 0.6, 2.6
def fus_r(s, y0, z0, cy, cz):
    w, h, zc = B.sec(s); a, b = w / 2, h / 2; lo, hi = 0.0, 6.0
    for _ in range(40):
        m_ = (lo + hi) / 2; y = y0 + m_ * cy; z = z0 + m_ * cz
        if abs(y / a) ** B.p + abs((z - zc) / b) ** B.p < 1: lo = m_
        else: hi = m_
    return lo
def cheek_pt(s, phi):
    x = (2 * s - CH_S[0] - CH_S[1]) / (CH_S[1] - CH_S[0])
    D = max(1 - abs(x) ** 2.0, 0) ** 0.7
    cy, cz = math.cos(phi), math.sin(phi)
    rf = fus_r(s, CH_C[0], CH_C[1], cy, cz)
    bz = CH_BT if cz > 0 else CH_BB
    q = CH_Q if cz < 0 else 1.7
    rb = D * (abs(cy / CH_AY) ** q + abs(cz / bz) ** q) ** (-1 / q)
    r = (rf ** 5 + rb ** 5) ** 0.2
    return CH_C[0] + r * cy, CH_C[1] + r * cz
SS_CH = CH_S[0] + (CH_S[1] - CH_S[0]) * 0.5 * (1 - np.cos(np.linspace(0, PI, 44)))
for side in (1, -1):
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and side > 0: continue
        for tag, p0, p1, ez in (('нижняя', -150, 0, -0.35), ('верхняя', 0, 100, 0.3)):
            phis = np.radians(np.linspace(p0, p1, 22 if p0 < 0 else 16))
            V = []
            for s_ in SS_CH:
                for ph in phis:
                    y, z = cheek_pt(s_, ph); V.append((-s_, side * y, z))
            mesh(f'Обтекатель основной опоры, {"левый" if side > 0 else "правый"}: {tag} панель', V, grid_faces(len(SS_CH), len(phis), flip=side > 0),
                 PAINT[2], parent=root, explode=(0, side * 0.9, ez))
for side in (1, -1):
    W = WS[side]; nmS = 'левая' if side > 0 else 'правая'
    outs = skin_surface(W, f'Обшивка крыла: {nmS} сторона', [(0.0, 4.0), (4.0, 9.5), (9.5, 14.4), (14.4, 18.3)], XH, PAINT, g_skin, g_cut,
                        cut_faces=((1,) if side > 0 else ()), tip=19.0, ex_out=2.3)
    for root in (g_skin, g_cut):
        for u0, u1 in ((0.0, 2.3), (12.9, 13.1)):
            W.solid('Хвостовая часть крыла у корня' if u0 == 0 else 'Перемычка между закрылком и элероном', u0, u1, XH - 0.01, 0.99, PAINT[1], parent=root,
                    explode=(0, side * 2.3, 0.3), nx=8)
    for p, face, cut in outs:
        if p.name.endswith('панель 4'):
            c = np.array(W.pt(16.0, 0.38, face)); n = W.normal(16.0, 0.38, face)
            red_star('Звезда', c, n, (1, 0, 0), 0.8, p)
# фонарь кабины лётчиков: плоские стёкла в переплёте (лобовые, угловые, боковые форточки); входит в обшивку
def build_canopy(root, right_only):
    g_cnp = group('Фонарь кабины лётчиков', (0, 0, 0.5), root)
    D2R = math.radians
    def keep(*ths): return (not right_only) or min(ths) >= PI / 2 - 1e-6
    D2R = math.radians
    def pane(nm, corners, ins=0.022):
        P = [np.array(B.pt(s_, th_, ins)) for s_, th_ in corners]
        c = sum(P) / len(P); nrm = np.cross(P[1] - P[0], P[3] - P[0]); nrm /= np.linalg.norm(nrm)
        o = c - np.array([c[0], 0, B.sec(-c[0])[2]]); o[0] = 0
        if np.dot(nrm, o) < 0: nrm = -nrm
        plate(nm, [tuple(p_) for p_ in P], 0.01, GLASS, normal=tuple(nrm), parent=g_cnp)
    BARS = []
    def bar(a, b):
        if keep(a[1], b[1]): BARS.append((a, b))
    CW = [D2R(40 + 100 / 6 * k) for k in range(7)]          # лобовые стёкла: 6 плоских панелей
    for k in range(6):
        if keep(CW[k]): pane('Лобовое стекло', [(2.05, CW[k]), (2.05, CW[k + 1]), (2.9, CW[k + 1]), (2.9, CW[k])])
    for th_ in CW: bar((2.05, th_), (2.9, th_))
    for k in range(6): bar((2.05, CW[k]), (2.05, CW[k + 1])); bar((2.9, CW[k]), (2.9, CW[k + 1]))
    for sg in ((-1,) if right_only else (1, -1)):
        def T(d): return D2R(d) if sg > 0 else PI - D2R(d)
        pane('Угловое стекло', [(2.45, T(26)), (2.45, T(40)), (2.9, T(40)), (2.9, T(26))])
        bar((2.45, T(26)), (2.45, T(40))); bar((2.45, T(26)), (2.9, T(26)))
        for a_, b_ in ((2.9, 3.32), (3.32, 3.75)):
            pane('Боковое стекло (форточка)', [(a_, T(18)), (a_, T(48)), (b_, T(48)), (b_, T(18))])
        for s_ in (2.9, 3.32, 3.75): bar((s_, T(18)), (s_, T(48)))
        bar((2.9, T(18)), (3.75, T(18))); bar((2.9, T(48)), (3.75, T(48))); bar((2.9, T(26)), (2.9, T(18)))
    V_ = []; F_ = []
    for (sa, ta), (sb, tb) in BARS:
        n_ = max(2, int(abs(sb - sa) / 0.12 + abs(tb - ta) / 0.08) + 2)
        for k in range(n_ - 1):
            q0 = np.array(B.pt(sa + (sb - sa) * k / (n_ - 1), ta + (tb - ta) * k / (n_ - 1), -0.012))
            q1 = np.array(B.pt(sa + (sb - sa) * (k + 1) / (n_ - 1), ta + (tb - ta) * (k + 1) / (n_ - 1), -0.012))
            d = q1 - q0; L = np.linalg.norm(d); d /= L
            o = (q0 + q1) / 2; o = o - np.array([o[0], 0, B.sec(-o[0])[2]]); o[0] = 0; o /= np.linalg.norm(o)
            w = np.cross(d, o); w /= np.linalg.norm(w)
            b0 = len(V_)
            for q in (q0, q1):
                for dw, dh in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    V_.append(tuple(q + w * dw * 0.035 + o * (dh * 0.025 - 0.005)))
            for j in range(4):
                j2 = (j + 1) % 4; F_.append((b0 + j, b0 + j2, b0 + 4 + j2, b0 + 4 + j))
            F_ += [(b0 + 3, b0 + 2, b0 + 1, b0), (b0 + 4, b0 + 5, b0 + 6, b0 + 7)]
    mesh('Переплёт фонаря', V_, F_, PAINT[1], parent=g_cnp, smooth=False)
for root in (g_skin, g_cut): build_canopy(root, root is g_cut)
# зализы крыла: вогнутый переход от нижней поверхности центроплана к бортам фюзеляжа
def fus_y(s_, z):
    w, h, zc = B.sec(s_); a, b = w / 2, h / 2
    return a * max(1 - abs((z - zc) / b) ** B.p, 0) ** (1 / B.p)
XS_F = 0.5 * (1 - np.cos(np.linspace(0, PI, 30)))
for side in (1, -1):
    W = WS[side]
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and side > 0: continue
        V = []
        for xc in XS_F:
            T = math.sin(PI * min(max(xc, 0.0), 1.0)) ** 0.55
            x_, _, zl = W.pt(1.6, xc, -1); s_ = -x_
            zl += 0.01
            yc = fus_y(s_, zl); z0 = zl - 0.42 * T; y0 = fus_y(s_, z0)
            P0 = np.array([y0, z0]); P1 = np.array([yc, zl]); P2 = np.array([yc + 0.55 * T, zl])
            for t in np.linspace(0, 1, 9):
                q = (1 - t) ** 2 * P0 + 2 * t * (1 - t) * P1 + t * t * P2
                V.append((-s_, side * q[0], q[1]))
        mesh(f'Зализ крыла, {"левый" if side > 0 else "правый"}', V, grid_faces(len(XS_F), 9, flip=side < 0), PAINT[0], parent=root, explode=(0, side * 0.6, 0.4))
ES = {r: group('Обшивка оперения', (-2.6, 0, 1.0), r) for r in (g_skin, g_cut)}
for p, face, cut in skin_surface(F, 'Обшивка киля', [(6.2, 8.6), (8.6, 11.0)], 0.70, PAINT, ES[g_skin], ES[g_cut], cut_faces=(1,), tip=11.25):
    if p.name.endswith('панель 1'):
        c = np.array(F.pt(8.0, 0.36, face)); red_star('Звезда', c, (0, face, 0), (0, 0, 1), 0.72, p)
for root in (g_skin, g_cut):
    FK.solid('Форкиль', 4.9, 7.62, 0.0, 0.995, PAINT[0], parent=ES[root], explode=(0, 0, 0.3), nu=10, nx=20)
for side in (1, -1):
    skin_surface(TS[side], f'Обшивка стабилизатора: {"левая" if side > 0 else "правая"} половина', [(0.5, 5.75)], 0.66, PAINT, ES[g_skin], ES[g_cut],
                 cut_faces=((1,) if side > 0 else ()), tip=6.0, nx=16)
# мотогондолы
for side, i, y, z, d in NAC:
    sc = 1.0 if i == 0 else 0.93
    Bn = Body([(9.62 + d, 0.88, 0.88, z), (10.2 + d, 1.18 * sc, 1.32 * sc, z - 0.03), (11.2 + d, 1.3 * sc, 1.52 * sc, z - 0.05), (13.5 + d, 1.3 * sc, 1.55 * sc, z - 0.05),
               (15.0 + d, 1.1 * sc, 1.2 * sc, z - 0.08), (16.3 + d, 0.74, 0.7, z - 0.06), (16.95 + d, 0.56, 0.52, z - 0.04)], p=2.4)
    NS = {r: group('Обшивка мотогондолы', (1.2, side * 2.3, 0.8), r) for r in (g_skin, g_cut)}
    for (s0, s1) in ((9.62 + d, 11.3 + d), (11.3 + d, 13.6 + d), (13.6 + d, 16.95 + d)):
        for nm, t0, t1 in QUAD:
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and side > 0: continue
                pt = Bn.patch(f'Капот мотогондолы: {nm}, s {s0:.1f}–{s1:.1f} м', s0, s1, t0, t1, PAINT[(int(s0) + int(t0)) % 3], parent=NS[root], gap=0.006, ns=10, nt=10,
                              explode=(0, 0.3 if nm.endswith('левая') else -0.3, 0.4 if nm.startswith('верх') else -0.4))
                pt.location.y += y
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and side > 0: continue
        revolve('Губа воздухозаборника', [(9.60 + d, 0.40), (9.66 + d, 0.45)], (y, z), METAL[0], seg=32, parent=NS[root], explode=(0.4, 0, 0))
        revolve('Срез выхлопного насадка', [(16.9 + d, 0.27), (17.0 + d, 0.26)], (y, z - 0.04), HOT, seg=24, parent=NS[root], explode=(-0.3, 0, 0))
HS.append(('Окраска ВВС', B.pt(20.0, math.radians(30)), 'Светло-серая окраска ВВС с красными звёздами в белой окантовке на киле и на концах крыла. В режиме «Разрез» снят левый борт фюзеляжа, верх левой половины крыла и левые мотогондолы.'))

finish(OUT, 'an-12', HS, set(), 'an-12')
