# Ан-124 «Руслан»: тяжёлый военно-транспортный самолёт ОКБ О. К. Антонова (первый полёт 26 декабря 1982 г.),
# высокоплан с четырьмя двухконтурными двигателями Д-18Т на пилонах.
# Конструктивная модель со съёмной обшивкой. Обводы сняты с чертежа трёх видов из рабочих папок «Форсажа»
# («Ан-124 три вида.svg», 14,47 px/м при PNG 2500×1400): длина 69,1 м, размах 73,3 м, высота 20,8 м, фюзеляж ≈7,9 × 8,0 м.
# Компоновка: двухпалубный фюзеляж — наверху кабина экипажа, отсек сменного экипажа и салон сопровождающих за центропланом,
# внизу грузовая кабина с полом и двумя кран-балками; носовая створка поднимается вверх, за ней носовая рампа;
# в хвосте рампа, средняя и боковые створки грузового люка. Расстановка шпангоутов и агрегатов учебная.
# Окраска — «Аэрофлот» 1980-х: белый верх, серый низ, синяя полоса, флаг на киле.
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
HS = []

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
    f = tuple(range(n)); return mesh(name, V, [f[::-1] if flip else f], material, parent=parent, smooth=False)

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
        B.ring(f'Шпангоут створки {i+1}', s, 0.14, 0.035, FR, seg=48, parent=fv); continue
    par = f3 if s > SPLIT else f1
    if HATCH[0] + 0.1 < s < HATCH[1] - 0.1:
        B.ring(nm, s, d, t, FR, th0=B3 + HTH, th1=B3 - HTH + 2 * PI, seg=52, parent=par)
    elif WBOX[0] < s < WBOX[1]:
        # над шпангоутом проходит центроплан: верхняя дуга заменена узлами крепления
        B.ring(nm, s, d, t, FR, th0=PI / 2 + 0.62, th1=PI / 2 - 0.62 + 2 * PI, seg=56, parent=par)
    else:
        B.ring(nm, s, d, t, FR, seg=64, parent=par)
NSTR = 36
for k in range(NSTR):
    th = 2 * PI * k / NSTR
    dth = (th - B3 + PI) % (2 * PI) - PI
    dtop = (th - PI / 2 + PI) % (2 * PI) - PI
    segs = [(VIS + 0.05, WBOX[0] - 0.1), (WBOX[0] - 0.1, WBOX[1] + 0.1), (WBOX[1] + 0.1, SPLIT - 0.03)]
    for a, b in segs:
        if a > WBOX[0] - 0.2 and b < WBOX[1] + 0.2 and abs(dtop) < 0.62: continue
        B.stringer('Стрингер', th, a, b, FR, parent=f2, h=0.07, b=0.03, ns=max(4, int((b - a) / 1.2)))
    if abs(dth) >= HTH and not (abs(dtop) < 0.3):
        B.stringer('Стрингер', th, SPLIT + 0.05, 66.5, FR, parent=f4, h=0.06, b=0.03, ns=20)
    if k % 2 == 0:
        B.stringer('Стрингер створки', th, 1.3, VIS - 0.05, FR, parent=fv, h=0.05, b=0.03, ns=8)
for sg in (1, -1):
    th = B3 + sg * HTH
    B.stringer('Продольная балка люка', th, SPLIT - 1.0, HATCH[1] + 0.8, STL, h=0.25, b=0.10, parent=f3, ns=20)
    B.stringer('Продольная балка выреза центроплана', PI / 2 + sg * 0.62, WBOX[0] - 0.8, WBOX[1] + 0.8, STL, h=0.25, b=0.10, parent=f1, ns=16)
HS.append(('Шпангоуты и стрингеры', B.pt(40.0, math.radians(35)), 'Фюзеляж-полумонокок: шпангоуты, стрингеры и работающая обшивка. Над грузовой кабиной вырез под центроплан, внизу хвостовой части — вырез грузового люка; оба окантованы продольными балками.'))

# ---------------------------------------------------------------- носовая створка и рампа
plate('Носовая рампа (по-походному)', [(-VIS - 0.4, 2.35, ZFL + 0.05), (-4.2, 2.35, ZFL + 1.9), (-4.2, -2.35, ZFL + 1.9), (-VIS - 0.4, -2.35, ZFL + 0.05)],
      0.12, STL, normal=(0.48, 0, 0.88), parent=g_vis)
def lerp(a, b, t): return tuple(np.array(a) + (np.array(b) - np.array(a)) * t)
for yy in (-1.9, -0.95, 0.0, 0.95, 1.9):
    cyl('Ребро рампы', (-VIS - 0.3, yy, ZFL + 0.2), (-4.35, yy, ZFL + 1.95), 0.05, FR, seg=6, parent=g_vis)
for sg in (1, -1):
    cyl('Гидроцилиндр подъёма створки', (-VIS - 0.6, sg * 1.7, 8.6), (-5.2, sg * 1.9, 7.6), 0.09, STL, seg=10, parent=g_vis)
    cyl('Узел навески створки', (-VIS + 0.2, sg * 1.5, 8.85), (-VIS - 0.4, sg * 1.5, 8.85), 0.12, STL, seg=10, parent=g_vis)
B.ring('Окантовка проёма носовой створки', VIS + 0.15, 0.35, 0.12, STL, seg=64, parent=g_vis)
HS.append(('Носовая створка и рампа', (-2.5, 0, 5.5), 'Носовая часть поднимается вверх на гидроцилиндрах, за ней раскладывается носовая рампа. Технику можно загружать с двух концов: через нос и через задний люк.'))

# ---------------------------------------------------------------- кабина экипажа и верхняя палуба
g_cab = group('03 • Кабина экипажа и верхняя палуба', (1.5, 0, 3.5))
w_ck = half_at(8.0, ZCK) - 0.1
plate('Пол кабины экипажа', [(-5.6, half_at(5.6, ZCK) - 0.1, ZCK), (-11.0, w_ck + 0.3, ZCK), (-11.0, -w_ck - 0.3, ZCK), (-5.6, -half_at(5.6, ZCK) + 0.1, ZCK)], 0.04, CAB, parent=g_cab)
box('Приборная доска', (-6.35, 0, ZCK + 0.95), (0.1, 2.4, 0.5), BLK, parent=g_cab)
box('Центральный пульт', (-6.9, 0, ZCK + 0.5), (0.9, 0.45, 0.4), BLK, parent=g_cab)
box('Верхний пульт', (-7.0, 0, 9.35), (1.2, 0.8, 0.08), BLK, parent=g_cab)
for yy in (0.75, -0.75):
    box('Кресло пилота', (-7.7, yy, ZCK + 0.45), (0.55, 0.55, 0.14), SEAT, parent=g_cab)
    plate('Спинка кресла', [(-7.97, yy + 0.26, ZCK + 0.52), (-8.1, yy + 0.26, ZCK + 1.3), (-8.1, yy - 0.26, ZCK + 1.3), (-7.97, yy - 0.26, ZCK + 0.52)], 0.08, SEAT, normal=(1, 0, 0.15), parent=g_cab)
    cyl('Штурвальная колонка', (-7.05, yy, ZCK + 0.05), (-7.0, yy, ZCK + 0.8), 0.04, BLK, parent=g_cab)
    cyl('Штурвал', (-6.98, yy - 0.18, ZCK + 0.86), (-6.98, yy + 0.18, ZCK + 0.86), 0.03, BLK, parent=g_cab)
for sg, nm in ((1, 'бортинженеров'), (-1, 'штурмана и радиста')):
    box(f'Рабочее место {nm}', (-9.4, sg * (w_ck - 0.25), ZCK + 0.7), (1.6, 0.45, 1.0), BLK, parent=g_cab)
    boxes(f'Кресла {nm}', [((-9.0 - 0.8 * k, sg * (w_ck - 0.85), ZCK + 0.42), (0.5, 0.5, 0.12)) for k in range(2)], SEAT, parent=g_cab)
B.ring('Перегородка кабины экипажа', 11.0, 2.0, 0.05, PART, th0=0.05, th1=PI - 0.05, seg=40, parent=g_cab)
for (a, b, title) in ((11.0, WBOX[0] - 0.3, 'Пол отсека сменного экипажа'), (WBOX[1] + 0.3, 46.5, 'Пол салона сопровождающих')):
    plate(title, [(-a, half_at(a, ZUD) - 0.08, ZUD), (-b, half_at(b, ZUD) - 0.08, ZUD), (-b, -half_at(b, ZUD) + 0.08, ZUD), (-a, -half_at(a, ZUD) + 0.08, ZUD)], 0.05, CAB, parent=g_cab)
boxes('Кресла сменного экипажа', [((-12.5 - 1.0 * k, sg * (0.6 + 0.6 * j), ZUD + 0.42), (0.5, 0.5, 0.12)) for k in range(6) for sg in (1, -1) for j in range(2)], SEAT, parent=g_cab)
boxes('Спинки кресел', [((-12.78 - 1.0 * k, sg * (0.6 + 0.6 * j), ZUD + 0.8), (0.08, 0.5, 0.7)) for k in range(6) for sg in (1, -1) for j in range(2)], SEAT, parent=g_cab)
box('Кухня и туалет', (-19.0, 1.8, ZUD + 1.0), (2.2, 1.0, 1.9), PART, parent=g_cab)
box('Отсек отдыха', (-19.0, -1.6, ZUD + 0.45), (2.2, 1.2, 0.6), PART, parent=g_cab)
SEATS = [((-35.5 - 0.9 * k, sg * (0.55 + 0.55 * j), ZUD + 0.42), (0.45, 0.48, 0.12)) for k in range(11) for sg in (1, -1) for j in range(4)]
boxes('Кресла салона сопровождающих', SEATS, SEAT, parent=g_cab)
boxes('Спинки кресел', [((x - 0.25, y, z + 0.38), (0.07, 0.48, 0.65)) for (x, y, z), _ in SEATS], SEAT, parent=g_cab)
for s in (WBOX[0] - 0.25, WBOX[1] + 0.25):
    B.ring('Перегородка верхней палубы', s, 2.3, 0.05, PART, th0=0.15, th1=PI - 0.15, seg=40, parent=g_cab)
cyl('Лестница на верхнюю палубу', (-12.0, -2.6, ZFL + 0.1), (-10.4, -2.6, ZUD), 0.25, STL, seg=8, parent=g_cab)
HS.append(('Кабина экипажа', (-7.6, 0, 9.4), 'Экипаж — шесть человек: два лётчика, два бортинженера, штурман и бортрадист. Самолёт управляется через электродистанционную систему.'))
HS.append(('Верхняя палуба', (-40.0, 0, 9.2), 'За кабиной экипажа — отсек сменного экипажа, за центропланом — салон для сопровождающих груз. Верхняя палуба отделена от грузовой кабины полом.'))

# ---------------------------------------------------------------- грузовая кабина
g_crg = group('04 • Грузовая кабина и кран-балки', (0, 0, -3.0))
fl = []
for s in np.arange(8.4, SPLIT + 0.1, 1.2):
    fl.append(((-s, 0, ZFL - 0.17), (0.08, 2 * half_at(s, ZFL - 0.2) - 0.15, 0.30)))
boxes('Поперечные балки пола', fl, FR, parent=g_crg)
for yy in (-2.6, -1.3, 0, 1.3, 2.6):
    box('Продольная балка пола', (-(8.0 + SPLIT) / 2, yy, ZFL - 0.06), (SPLIT - 8.0, 0.08, 0.12), FR, parent=g_crg)
HWF = half_at(20, ZFL) - 0.1
plate('Грузовой пол', [(-VIS - 0.4, half_at(8.0, ZFL) - 0.1, ZFL), (-SPLIT - 0.4, half_at(SPLIT, ZFL) - 0.1, ZFL), (-SPLIT - 0.4, -half_at(SPLIT, ZFL) + 0.1, ZFL),
                     (-VIS - 0.4, -half_at(8.0, ZFL) + 0.1, ZFL)], 0.05, FLOOR, parent=g_crg)
boxes('Швартовочные узлы', [((-9.0 - 1.5 * k, yy, ZFL + 0.03), (0.1, 0.1, 0.04)) for k in range(24) for yy in (-2.4, -0.8, 0.8, 2.4)], STL, parent=g_crg)
ZCR = 6.75
YR = half_at(25.0, ZCR) - 0.35
for yy in (YR, -YR):
    box('Подкрановый путь', (-(9.0 + 47.0) / 2, yy, ZCR + 0.12), (38.0, 0.16, 0.22), STL, parent=g_crg)
for sc_, nm in ((15.5, 'передняя'), (36.5, 'задняя')):
    gc = group(f'Кран-балка {nm}', (0, 0, -0.6), g_crg)
    box('Мост крана', (-sc_, 0, ZCR - 0.05), (0.45, 2 * YR, 0.3), CRANE, parent=gc)
    box('Мост крана', (-sc_ - 1.1, 0, ZCR - 0.05), (0.45, 2 * YR, 0.3), CRANE, parent=gc)
    for yy in (YR, -YR):
        box('Концевая балка', (-sc_ - 0.55, yy, ZCR + 0.0), (1.9, 0.3, 0.35), CRANE, parent=gc)
    for yy in (1.0, -1.0):
        box('Тележка с талью', (-sc_ - 0.55, yy, ZCR - 0.35), (0.9, 0.5, 0.4), STL, parent=gc)
        cyl('Трос', (-sc_ - 0.55, yy, ZCR - 0.5), (-sc_ - 0.55, yy, 4.2), 0.02, STL, seg=6, parent=gc)
        box('Крюковая подвеска', (-sc_ - 0.55, yy, 4.1), (0.25, 0.12, 0.3), STL, parent=gc)
boxes('Груз', [((-24.0, 0.0, ZFL + 1.1), (5.0, 3.0, 2.2)), ((-24.0, 0.0, ZFL + 2.6), (3.2, 2.6, 0.8)), ((-31.0, 1.3, ZFL + 0.8), (2.4, 2.0, 1.6)),
               ((-31.0, -1.4, ZFL + 0.7), (2.0, 1.8, 1.4)), ((-36.0, 0.0, ZFL + 1.5), (3.0, 2.4, 3.0))], CARGO, parent=g_crg)
HS.append(('Грузовая кабина', (-26.0, 0, 5.2), 'Грузовая кабина длиной около 36,5 м, шириной 6,4 м и высотой 4,4 м. Под потолком по подкрановым путям ходят две кран-балки по 10 т, в полу — узлы швартовки.'))

# ---------------------------------------------------------------- крыло
def wle(y): return 20.66 + 0.579 * (y - 4.0) if y > 4 else 20.66
def wte(y): return 34.14 + 0.28 * (y - 4.0) if y > 4 else 34.14
def wz(y): return 9.32 - 0.112 * max(y - 4.0, 0)
def wst(y, t): return (y, wle(y), wte(y) - wle(y), wz(y), t)
WING = [wst(0.0, 0.13), wst(4.0, 0.13), wst(10.0, 0.118), wst(18.0, 0.108), wst(27.0, 0.10), wst(35.6, 0.095), (36.65, 40.6, 2.4, wz(36.65) + 0.05, 0.08)]
XH = 0.72; XS = 0.11
YE = (10.0, 17.6); ZE = (5.35, 4.65); SE = (19.6, 24.0)   # двигатели: y, z оси, срез воздухозаборника
FLAPS = [(4.3, 10.0), (10.0, 17.6), (17.6, 25.6)]; AIL = [(25.8, 30.6), (30.6, 35.4)]
SLATS = [(4.6, 9.4), (10.6, 17.0), (18.2, 26.5), (26.5, 35.6)]
WS = {}
for side, nm in ((1, 'левое'), (-1, 'правое')):
    W = Surf(WING, side=side); WS[side] = W
    g = group(f'0{5 if side > 0 else 6} • Крыло {nm}', (0, side * 6.0, 3.0))
    gs = group('Лонжероны и нервюры', (0, 0, 0), g)
    W.spar('Передний лонжерон', 0.15, 0.05, 36.0, STL, flange=0.16, web=0.02, parent=gs)
    W.spar('Средний лонжерон', 0.40, 0.05, 30.0, STL, flange=0.14, web=0.02, parent=gs)
    W.spar('Задний лонжерон', 0.66, 0.05, 36.0, STL, flange=0.14, web=0.02, parent=gs)
    for u in np.arange(0.6, 36.0, 1.15): W.rib('Нервюра', float(u), 0.02, 0.70, FR, parent=gs, thick=0.03)
    for u in (4.0, YE[0], YE[1]): W.rib('Силовая нервюра', u, 0.0, 0.72, STL, thick=0.08, parent=gs)
    gm = group('Предкрылки, закрылки и элероны', (-1.5, side * 0.8, 0), g)
    for f0, f1_ in FLAPS: W.solid('Закрылок', f0, f1_, XH, 0.995, METAL[2], parent=gm, nu=8)
    for a0, a1 in AIL: W.solid('Элерон', a0, a1, XH, 0.995, METAL[1], parent=gm, nu=6)
    gsl = group('Предкрылки', (1.5, 0, 0), gm)
    for a0, a1 in SLATS: W.solid('Предкрылок', a0, a1, 0.0, XS, METAL[0], parent=gsl, nu=8, nx=8)
    gk = group('Топливные кессоны', (0, 0, -1.0), g)
    Wk = Surf([(u, le, c, z, t * 0.8) for (u, le, c, z, t) in WING], side=side)
    for a0, a1 in ((4.3, 9.7), (10.3, 17.3), (17.9, 26.0), (26.3, 33.0)):
        Wk.solid('Кессон-бак', a0, a1, 0.17, 0.64, TANK, parent=gk, nu=6, nx=10)
HS.append(('Крыло', WS[1].pt(22.0, 0.4, 1), 'Стреловидное крыло со сверхкритическим профилем и отрицательным поперечным V. Центроплан проходит над грузовой кабиной; кессон между лонжеронами служит топливным баком.'))
HS.append(('Механизация крыла', WS[-1].pt(14.0, 0.86, 1), 'Предкрылки по всему размаху передней кромки, закрылки в три секции на каждой половине и двухсекционные элероны.'))

# ---------------------------------------------------------------- двигатели Д-18Т
g_eng = group('08 • Двигатели Д-18Т', (5.0, 0, 0))
NAC = []
def d18(ge, s0, ax):
    revolve('Кок вентилятора', [(s0 + 0.25, 0.02), (s0 + 0.5, 0.25), (s0 + 0.85, 0.42), (s0 + 1.05, 0.46)], ax, ALU, seg=24, parent=ge, cap0=True)
    revolve('Корпус вентилятора', [(s0 + 0.35, 1.22), (s0 + 1.0, 1.20), (s0 + 1.6, 1.22)], ax, DARK, seg=40, parent=ge)
    y, z = ax; V = []; F = []
    nb = 32
    for k in range(nb):
        a = 2 * PI * k / nb; ca, sa = math.cos(a), math.sin(a)
        b = len(V)
        for r, ds in ((0.46, -0.12), (1.17, -0.04), (1.17, 0.14), (0.46, 0.18)):
            tw = 0.35 if r < 1 else 0.6
            V.append((-(s0 + 1.0 + ds), y + r * ca - math.sin(a) * ds * tw * 0, z + r * sa))
        # закрутка лопатки: сдвиг передней/задней кромки по окружности
        for j, (r, ds) in enumerate(((0.46, -0.12), (1.17, -0.04), (1.17, 0.14), (0.46, 0.18))):
            off = (0.10 if r < 1 else 0.22) * (1 if ds < 0 else -1)
            vx, vy, vz = V[b + j]
            V[b + j] = (vx, vy - sa * off, vz + ca * off)
        F.append((b, b + 1, b + 2, b + 3)); F.append((b + 3, b + 2, b + 1, b))
    mesh('Лопатки вентилятора', V, F, FAN, parent=ge, smooth=False)
    revolve('Подпорные ступени', [(s0 + 1.25, 0.50), (s0 + 1.5, 0.62), (s0 + 1.75, 0.62)], ax, ENG, seg=28, parent=ge)
    revolve('Разделитель потоков и корпус газогенератора', [(s0 + 1.6, 0.70), (s0 + 1.9, 0.86), (s0 + 3.0, 0.90), (s0 + 4.6, 0.86), (s0 + 5.4, 0.78)], ax, ALU, seg=36, parent=ge)
    for k, s in enumerate(np.linspace(s0 + 2.0, s0 + 3.4, 7)):
        revolve('Ступень компрессора', [(s - 0.04, 0.12), (s, 0.62 - 0.035 * k), (s + 0.04, 0.12)], ax, FAN, seg=20, parent=ge)
    revolve('Камера сгорания', [(s0 + 3.5, 0.62), (s0 + 3.7, 0.70), (s0 + 4.3, 0.70), (s0 + 4.5, 0.62)], ax, HOT, seg=28, parent=ge)
    revolve('Турбины', [(s0 + 4.5, 0.62), (s0 + 4.7, 0.70), (s0 + 5.5, 0.72), (s0 + 5.8, 0.66)], ax, HOT, seg=28, parent=ge)
    revolve('Решётки реверса', [(s0 + 3.0, 1.38), (s0 + 3.9, 1.38)], ax, STL, seg=36, parent=ge)
    box('Коробка приводов', (-(s0 + 2.2), y, z - 1.08), (1.3, 0.6, 0.3), STL, parent=ge)
for side in (1, -1):
    for i in range(2):
        nm = ('левый' if side > 0 else 'правый') + (' внутренний' if i == 0 else ' внешний')
        y = side * YE[i]; z = ZE[i]; s0 = SE[i]
        ge = group(f'Двигатель Д-18Т {nm}', (0, side * 1.2, -1.2), g_eng)
        d18(ge, s0, (y, z))
        # пилон: силовая балка и обтекатель
        zw = wz(YE[i]) - 0.45
        Pl = Surf([(z + 1.35, s0 + 1.3, 6.4, y, 0.09), (zw - 0.2, s0 + 2.6, wte(YE[i]) - s0 - 3.6, y, 0.07)], vertical=True)
        Pl.solid('Пилон', z + 1.35, zw + 0.25, 0.0, 0.99, WHITE[1], parent=ge, nu=3, nx=12)
        cyl('Силовая балка пилона', (-(s0 + 1.8), y, z + 1.2), (-(wle(YE[i]) + 1.5), y, zw + 0.2), 0.12, STL, seg=8, parent=ge)
        NAC.append((side, i, y, z, s0))
HS.append(('Двигатели Д-18Т', (-(SE[0] + 2.0), YE[0], ZE[0] + 1.6), 'Четыре трёхвальных двухконтурных двигателя Д-18Т взлётной тягой около 23 тс: одноступенчатый вентилятор, подпорные ступени, компрессоры, кольцевая камера сгорания, турбины. Реверс тяги — решётки во внешнем контуре.'))

# ---------------------------------------------------------------- оперение
g_emp = group('07 • Оперение', (-6.0, 0, 4.0))
def fle(z): return 53.4 + 0.829 * (z - 9.9)
def fte(z): return 65.7 + 0.226 * (z - 9.85)
FIN = [(z, fle(z), fte(z) - fle(z), 0, t) for z, t in ((9.4, 0.11), (13.0, 0.105), (17.0, 0.10), (20.4, 0.095))] + [(20.78, fle(20.78) + 0.2, fte(20.78) - fle(20.78) - 0.3, 0, 0.09)]
F = Surf(FIN, vertical=True)
gk = group('Киль', (0, 0, 1.5), g_emp)
for xc in (0.15, 0.42, 0.68): F.spar('Лонжерон киля', xc, 9.6, 20.6, STL, parent=gk, flange=0.12, web=0.02)
for u in np.arange(10.4, 20.5, 0.9): F.rib('Нервюра киля', float(u), 0.03, 0.70, FR, parent=gk, thick=0.03)
gr = group('Руль направления', (-1.2, 0, 0), g_emp)
F.solid('Руль направления, нижняя секция', 10.2, 15.4, 0.72, 0.995, WHITE[2], parent=gr, nu=6)
F.solid('Руль направления, верхняя секция', 15.5, 20.4, 0.72, 0.995, WHITE[2], parent=gr, nu=6)
gst = group('Стабилизатор и рули высоты', (0, 0, 1.0), g_emp)
ZS = 9.1
def sle(y): return 59.41 + 0.76 * (y - 4.0)
def ste(y): return 66.94 + 0.23 * (y - 4.0)
STAB = [(y, sle(y), ste(y) - sle(y), ZS + 0.01 * y, t) for y, t in ((0.8, 0.11), (4.0, 0.105), (9.0, 0.10), (12.6, 0.095))] + [(13.2, sle(13.2) + 0.3, ste(13.2) - sle(13.2) - 0.4, ZS + 0.13, 0.09)]
TS = {}
for side in (1, -1):
    S = Surf(STAB, side=side); TS[side] = S
    for xc in (0.15, 0.68): S.spar('Лонжерон стабилизатора', xc, 0.8, 12.8, STL, parent=gst, flange=0.1, web=0.02)
    for u in np.arange(1.5, 12.8, 0.9): S.rib('Нервюра стабилизатора', float(u), 0.03, 0.68, FR, parent=gst, thick=0.03)
    S.solid('Руль высоты, внутренняя секция', 2.2, 7.4, 0.70, 0.995, METAL[2], parent=gst, nu=6)
    S.solid('Руль высоты, внешняя секция', 7.5, 12.6, 0.70, 0.995, METAL[2], parent=gst, nu=6)
HS.append(('Оперение', F.pt(16.0, 0.35, 1), 'Однокилевое оперение высотой около 21 м от земли: стреловидные киль и стабилизатор, руль направления и рули высоты разделены на секции.'))

# ---------------------------------------------------------------- шасси
g_gear = group('10 • Шасси', (0, 0, -3.5))
gn = group('Носовые опоры', (2.0, 0, 0), g_gear)
SN = 10.7; RN = 0.56
for sg in (1, -1):
    y = sg * 0.8
    cyl('Стойка носовой опоры', (-SN + 0.15, y, 2.3), (-SN, y, RN + 0.1), 0.12, GEAR, seg=12, parent=gn)
    cyl('Подкос', (-SN + 0.05, y, 1.2), (-SN + 1.4, y, 2.2), 0.06, GEAR, seg=8, parent=gn)
    for dy in (-0.3, 0.3): wheel('Колесо носовой опоры', (-SN, y + dy, RN), RN, 0.4, TYRE, HUB, seg=24, parent=gn)
    cyl('Ось', (-SN, y - 0.45, RN), (-SN, y + 0.45, RN), 0.06, GEAR, seg=8, parent=gn)
    plate('Створка ниши', [(-SN + 1.4, sg * 1.55, 2.0), (-SN - 1.6, sg * 1.55, 2.0), (-SN - 1.6, sg * 1.6, 1.2), (-SN + 1.4, sg * 1.6, 1.2)], 0.03, GREY[0], normal=(0, 1, 0), parent=gn)
SM = [30.4, 31.8, 33.2, 34.6, 36.0]; RW = 0.63; YG = 3.45
for side in (1, -1):
    gm = group('Основные опоры ' + ('левые' if side > 0 else 'правые'), (0, side * 1.5, 0), g_gear)
    y = side * YG
    for s in SM:
        cyl('Стойка с амортизатором', (-s, y, 3.4), (-s, y, RW + 0.15), 0.13, GEAR, seg=12, parent=gm)
        cyl('Рычаг', (-s, y, RW + 0.4), (-s - 0.45, y, RW), 0.08, GEAR, seg=8, parent=gm)
        cyl('Подкос', (-s, y, 2.0), (-s + 0.6, side * 2.7, 3.4), 0.05, GEAR, seg=8, parent=gm)
        for dy in (-0.33, 0.33):
            wheel('Колесо основной опоры', (-s - 0.45, y + dy, RW), RW, 0.45, TYRE, HUB, seg=24, parent=gm)
        cyl('Ось', (-s - 0.45, y - 0.5, RW), (-s - 0.45, y + 0.5, RW), 0.07, GEAR, seg=8, parent=gm)
HS.append(('Шасси', (-33.2, 4.8, 1.2), 'Двадцать четыре колеса: две носовые опоры со спаренными колёсами и по пять основных опор на борт, у каждой по два колеса. Основные опоры убираются в обтекатели по бортам; самолёт может «приседать» на носовые опоры для погрузки через нос.'))

# ---------------------------------------------------------------- задний грузовой люк
g_hat = group('11 • Задний грузовой люк', (0, 0, -3.0))
RAMP_E = 48.6; CTH = 0.38
B.patch('Грузовая рампа', HATCH[0] + 0.05, RAMP_E, B3 - HTH + 0.01, B3 + HTH - 0.01, DOOR, parent=g_hat, ns=10, nt=18, inset=0.05, explode=(0, 0, -1.0))
for s in np.arange(44.6, RAMP_E, 0.8):
    B.ring('Подкрепление рампы', float(s), 0.12, 0.04, FR, th0=B3 - HTH + 0.04, th1=B3 + HTH - 0.04, seg=16, parent=g_hat)
B.patch('Средняя створка (поднимается внутрь)', RAMP_E + 0.05, HATCH[1] - 0.05, B3 - CTH, B3 + CTH, DOOR, parent=g_hat, ns=12, nt=8, inset=0.05, explode=(0, 0, 1.2))
for sg, nm in ((1, 'левая'), (-1, 'правая')):
    a0, a1 = sorted((B3 + sg * CTH, B3 + sg * HTH))
    B.patch(f'Боковая створка, {nm}', RAMP_E + 0.05, HATCH[1] - 0.05, a0 + 0.006, a1 - 0.006, DOOR, parent=g_hat, ns=12, nt=8, inset=0.05, explode=(0, sg * 1.2, -0.6))
for s in np.arange(49.2, HATCH[1] - 0.2, 0.9):
    B.ring('Подкрепление створок', float(s), 0.12, 0.04, FR, th0=B3 - HTH + 0.04, th1=B3 + HTH - 0.04, seg=16, parent=g_hat)
plate('Упоры рампы', [(-HATCH[0] - 0.2, 2.3, ZFL - 0.25), (-HATCH[0] - 0.2, -2.3, ZFL - 0.25), (-HATCH[0] + 0.4, -2.3, ZFL - 0.25), (-HATCH[0] + 0.4, 2.3, ZFL - 0.25)], 0.08, STL, parent=g_hat)
HS.append(('Задний грузовой люк', (-50.5, 0, 2.4), 'Люк в нижней части хвоста закрывают грузовая рампа, средняя створка, которая поднимается внутрь фюзеляжа, и две боковые створки.'))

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
            if cut and ('левая' in nm or 'левый' in nm) and 1.0 < s0 and s1 < 67.6: continue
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
                B.patch('Лобовое остекление', 5.75, VIS - 0.05, PI / 2 - 0.55, PI / 2 + 0.55, GLASS, parent=pn, inset=-0.02, ns=5, nt=10)
            if nm == 'низ левая' and s0 < 12.0 < s1:
                ta = th_at(11.4, 3.1, 1); tb = th_at(11.4, 5.0, 1)
                B.patch('Входная дверь экипажа', 11.4, 12.4, 2 * PI + ta, 2 * PI + tb, DOOR, parent=pn, inset=-0.012, ns=4, nt=5)
for root in (g_skin, g_cut):
    for sg in (1, -1):
        if root is g_cut and sg > 0: continue
        B.patch('Боковое остекление кабины', VIS + 0.05, 8.9, PI / 2 - sg * 0.95, PI / 2 - sg * 0.6, GLASS, parent=root, inset=-0.02, ns=5, nt=5, explode=(0, sg * 1.0, 0.8))
# надписи «Аэрофлот»
def wrap_text(name, body, size, sc, zc, side, material, parent):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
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

def wing_skin(S, title, spans, x1s, mats, ex_out, cut_faces, tip=None):
    out = []
    for i, (u0, u1, x0) in enumerate(spans):
        for face in (1, -1):
            fn = ('левая' if face > 0 else 'правая') if S.v else ('верхняя' if face > 0 else 'нижняя')
            if S.v: ex = np.array([0, face * 1.2, 0.5])
            else: ex = S.normal((u0 + u1) / 2, 0.4, face) * 1.2 + np.array([0, S.side * ex_out, 0])
            for root, cut in ((g_skin, False), (g_cut, True)):
                if cut and face in cut_faces: continue
                nu = max(3, int((u1 - u0) / 0.55) + 2)
                p = S.patch(f'{title}, {fn} панель {i+1}', u0, u1, x0, x1s[i], face, mats[(i + (face > 0)) % len(mats)], nu=nu, nx=20, parent=root, explode=ex, gap=0.006)
                if tip is not None and i == len(spans) - 1 and tip > u1:
                    S.patch(f'{title}, законцовка', u1 - 0.006, tip, 0.0, 0.985, face, mats[0], nx=16, nu=4, parent=p)
                out.append((p, face, cut))
    return out
for side in (1, -1):
    W = WS[side]; nmS = 'левая' if side > 0 else 'правая'
    sp = [(0.0, 4.6, 0.0), (4.6, 10.0, XS), (10.0, 17.6, XS), (17.6, 26.5, XS), (26.5, 35.6, XS)]
    outs = wing_skin(W, f'Обшивка крыла: {nmS} сторона', sp, [0.995, XH, XH, XH, XH], WINGP, 4.5, cut_faces=((1,) if side > 0 else ()), tip=36.65)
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
        revolve('Обечайка воздухозаборника', [(s0 + 0.35, 1.22), (s0 + 0.05, 1.27), (s0, 1.34), (s0 + 0.12, 1.43), (s0 + 0.6, 1.50)], ax, METAL[0], seg=40, parent=root, explode=ex(2.0))
        revolve('Капот вентилятора', [(s0 + 0.6, 1.50), (s0 + 1.8, 1.53), (s0 + 3.0, 1.50), (s0 + 4.0, 1.42), (s0 + 4.6, 1.32)], ax, WHITE[0], seg=40, parent=root, explode=ex(0.5, 1.5))
        revolve('Капот газогенератора', [(s0 + 4.5, 0.93), (s0 + 5.4, 0.86), (s0 + 6.4, 0.66)], ax, METAL[1], seg=32, parent=root, explode=ex(-1.0, -1.0))
        revolve('Сопло и конус', [(s0 + 6.4, 0.62), (s0 + 6.8, 0.40), (s0 + 7.2, 0.05)], ax, HOT, seg=28, parent=root, explode=ex(-2.0), cap1=True)
HS.append(('Окраска «Аэрофлота»', B.pt(27.0, math.radians(18)), 'Белый верх, серый низ и синяя полоса, надпись «Аэрофлот» и флаг на киле. В режиме «Разрез» сняты левый борт фюзеляжа, верх левой половины крыла и левые мотогондолы.'))

finish(OUT, 'an-124', HS, set(), 'an-124')
