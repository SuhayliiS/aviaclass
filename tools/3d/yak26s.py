# Як-26: сверхзвуковой фронтовой бомбардировщик ОКБ А. С. Яковлева (1956), развитие Як-25Р.
# Два ТРД РД-9АК в гондолах под крылом, остеклённая носовая кабина штурмана, кабина лётчика, бомбоотсек,
# велосипедное шасси с подкрыльевыми опорами. Конструктивная модель со съёмной обшивкой.
# Обводы сняты с чертежа трёх видов сайта img/yak-26-3v.svg (масштаб 50,7 px/м по размаху 11,72 м):
# длина по чертежу ≈17,9 м с ПВД (корпус ≈16,8 м). Чертёж контурный, точки сняты вручную по линиям.
# s отсчитывается от конца носовой штанги ПВД. Расстановка шпангоутов и агрегатов учебная.
# Запуск: python3 yak26s.py -- <папка вывода>
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from jetlib import reset, mat
from structlib import *

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/yak26s'
os.makedirs(OUT, exist_ok=True)
reset()

SKIN = [mat('Обшивка', (0.77, 0.78, 0.79), 0.82, 0.30), mat('Обшивка, лист 2', (0.71, 0.72, 0.74), 0.82, 0.34),
        mat('Обшивка, лист 3', (0.81, 0.81, 0.80), 0.8, 0.28)]
FR = mat('Силовой набор (грунт)', (0.46, 0.52, 0.40), 0.15, 0.6)
STL = mat('Сталь', (0.42, 0.43, 0.45), 0.9, 0.35)
DARK = mat('Канал воздухозаборника', (0.10, 0.10, 0.11), 0.2, 0.7)
ENG = mat('Двигатель', (0.36, 0.35, 0.33), 0.85, 0.42)
HOT = mat('Форсажная камера', (0.47, 0.38, 0.30), 0.8, 0.45)
CAB = mat('Кабина', (0.30, 0.36, 0.34), 0.1, 0.65)
BLK = mat('Приборная доска', (0.06, 0.06, 0.07), 0.1, 0.5)
GL = mat('Остекление', (0.55, 0.68, 0.75), 0.0, 0.05, 0.28)
TYRE = mat('Шина', (0.05, 0.05, 0.05), 0.0, 0.85)
HUB = mat('Колёсный диск', (0.32, 0.40, 0.30), 0.4, 0.5)
GEAR = mat('Стойки шасси', (0.62, 0.63, 0.65), 0.9, 0.28)
TANK = mat('Топливный бак', (0.45, 0.33, 0.20), 0.0, 0.8)
EQ = mat('Оборудование', (0.25, 0.28, 0.27), 0.3, 0.55)
BOMB = mat('Бомба', (0.22, 0.27, 0.17), 0.35, 0.5)
RED = mat('Звезда', (0.70, 0.05, 0.04), 0.0, 0.5)
SEAT = mat('Кресло', (0.22, 0.24, 0.22), 0.3, 0.6)
HS = []

# ---------------------------------------------------------------- фюзеляж (s, ширина, верх, низ)
RAW = [(0.22, 0.10, 2.07, 1.99), (0.5, 0.45, 2.25, 1.86), (1.0, 0.71, 2.39, 1.74), (1.5, 0.97, 2.53, 1.63), (2.0, 1.14, 2.62, 1.50),
       (2.5, 1.26, 2.69, 1.41), (3.0, 1.38, 2.75, 1.36), (3.5, 1.43, 2.79, 1.32), (4.5, 1.50, 2.85, 1.29), (6.0, 1.52, 2.92, 1.28),
       (11.0, 1.52, 2.94, 1.28), (12.0, 1.46, 2.94, 1.29), (13.0, 1.36, 2.91, 1.33), (14.0, 1.18, 2.85, 1.43), (15.0, 0.98, 2.74, 1.60),
       (16.0, 0.70, 2.55, 1.86), (16.75, 0.30, 2.28, 2.08)]
B = Body([(s, w, t - b, (t + b) / 2) for s, w, t, b in RAW], p=2.2, n=500)
NOSE = 1.95                      # конец остеклённого носа
COCK = (3.6, 6.3); CAB_TH = (math.radians(60), math.radians(120)); SPLIT = 12.6
BAY = (7.0, 10.6)                # бомбоотсек
FR_S = [round(x, 2) for x in np.arange(2.0, 16.5, 0.42)]
STRONG = {s for s in FR_S if any(abs(s - a) < 0.21 for a in (NOSE, COCK[0], COCK[1], 5.5, 7.0, 9.3, 10.6, SPLIT, 14.4))}
g_fus = group('01 • Фюзеляж: носовая и средняя часть', (0.6, 0, 0.3))
g_tail = group('02 • Хвостовая часть фюзеляжа', (-2.2, 0, 0.1))
f1 = group('Шпангоуты носовой и средней части', (0, 0, 0.3), g_fus); f2 = group('Стрингеры и лонжероны фюзеляжа', (0, 0, -0.25), g_fus)
f3 = group('Шпангоуты хвостовой части', (0, 0, 0.25), g_tail); f4 = group('Стрингеры хвостовой части', (0, 0, -0.25), g_tail)
BAY_TH = (math.radians(235), math.radians(305))
for i, s in enumerate(FR_S):
    par = f3 if s > SPLIT else f1
    d = 0.09 if s in STRONG else 0.045
    if COCK[0] < s < COCK[1]:
        B.ring(f'Шпангоут {i+1}', s, d, 0.025, FR, th0=CAB_TH[1], th1=CAB_TH[0] + 2 * PI, seg=48, parent=par)
    elif BAY[0] < s < BAY[1]:
        B.ring(f'Шпангоут {i+1}', s, d, 0.025, FR, th0=BAY_TH[1], th1=BAY_TH[0] + 2 * PI, seg=48, parent=par)
    else:
        B.ring(f'Шпангоут {i+1}', s, d, 0.03 if s in STRONG else 0.02, FR, seg=48, parent=par)
for k in range(20):
    th = 2 * PI * k / 20 + PI / 20
    segs = [(NOSE, SPLIT - 0.02)]
    if CAB_TH[0] - 0.05 < th < CAB_TH[1] + 0.05: segs = [(NOSE, COCK[0]), (COCK[1], SPLIT - 0.02)]
    if BAY_TH[0] - 0.05 < th < BAY_TH[1] + 0.05: segs = [(NOSE, BAY[0]), (BAY[1], SPLIT - 0.02)]
    for a, b in segs: B.stringer('Стрингер', th, a, b, FR, parent=f2)
    B.stringer('Стрингер', th, SPLIT + 0.08, 16.4, FR, parent=f4, h=0.03)
for th in (math.radians(25), math.radians(155), math.radians(215), math.radians(325)):
    B.stringer('Лонжерон фюзеляжа', th, 2.2, SPLIT - 0.05, STL, h=0.06, b=0.04, parent=f2)
HS.append(('Шпангоуты и стрингеры', B.pt(12.0, math.radians(60)), 'Фюзеляж-полумонокок: шпангоуты, стрингеры, лонжероны и работающая обшивка. Снизу в средней части вырез бомбоотсека, его края усилены лонжеронами.'))

# ---------------------------------------------------------------- бомбоотсек, баки
g_bay = group('09 • Бомбоотсек и топливные баки', (0, 0, -1.2))
YW = 0.455; zb0 = 1.43; zb1 = 2.05
for sg, nm in ((1, 'левая'), (-1, 'правая')):
    gw = group(f'Стенка бомбоотсека {nm}', (0, sg * 0.15, 0), g_bay)
    for zz in (zb0 + 0.03, zb1 - 0.03):
        box('Пояс стенки бомбоотсека', (-(BAY[0] + BAY[1]) / 2, sg * YW, zz), (BAY[1] - BAY[0], 0.03, 0.06), FR, parent=gw)
    for s in (BAY[0] + 0.03, (BAY[0] + BAY[1]) / 2, BAY[1] - 0.03):
        box('Стойка стенки бомбоотсека', (-s, sg * YW, (zb0 + zb1) / 2), (0.05, 0.03, zb1 - zb0), FR, parent=gw)
    box('Балка бомбодержателя', (-(BAY[0] + BAY[1]) / 2, sg * 0.24, 2.0), (3.2, 0.06, 0.08), STL, parent=g_bay)
    for s in (7.9, 9.0):
        box('Замок бомбодержателя', (-s, sg * 0.24, 1.94), (0.12, 0.08, 0.06), STL, parent=g_bay)
plate('Потолок бомбоотсека', [(-BAY[0], YW, zb1 + 0.01), (-BAY[1], YW, zb1 + 0.01), (-BAY[1], -YW, zb1 + 0.01), (-BAY[0], -YW, zb1 + 0.01)], 0.02, FR, parent=g_bay)
for s in (BAY[0] + 0.02, BAY[1] - 0.02):
    plate('Торцевая стенка бомбоотсека', [(-s, YW, zb0), (-s, -YW, zb0), (-s, -YW, zb1), (-s, YW, zb1)], 0.02, FR, normal=(1, 0, 0), parent=g_bay)
gb = group('Бомбы ФАБ-500', (0, 0, -0.6), g_bay)
for sg in (1, -1):
    sc = 8.45; zc = 1.74; yc = sg * 0.24; R = 0.2
    revolve('ФАБ-500', [(sc - 0.95, 0.01), (sc - 0.85, 0.12), (sc - 0.55, 0.2), (sc + 0.3, 0.2), (sc + 0.75, 0.1), (sc + 1.0, 0.06)], (yc, zc), BOMB, seg=20, parent=gb, cap1=True)
    for k in range(4):
        a = PI / 4 + k * PI / 2; dy, dz = math.cos(a), math.sin(a)
        plate('Стабилизатор бомбы', [(-(sc + 0.7), yc + 0.06 * dy, zc + 0.06 * dz), (-(sc + 1.15), yc + 0.07 * dy, zc + 0.07 * dz),
                                     (-(sc + 1.15), yc + 0.19 * dy, zc + 0.19 * dz), (-(sc + 0.85), yc + 0.19 * dy, zc + 0.19 * dz)], 0.01, BOMB,
              normal=(0, -dz, dy), parent=gb)
for k, (s0, s1, zc, h) in enumerate(((6.5, 9.2, 2.66, 0.36), (10.8, 12.4, 2.25, 1.1), (12.6, 13.9, 2.25, 0.95))):
    w = B.sec((s0 + s1) / 2)[0] - 0.4
    Bt = Body([(s0, w, h, zc), (s1, w, h, zc)], p=2.4)
    Bt.patch(f'Фюзеляжный топливный бак {k+1}', s0, s1, 0, 2 * PI, TANK, ns=6, nt=28, parent=g_bay)
box('Блоки оборудования', (-15.0, 0, 2.2), (1.0, 0.55, 0.5), EQ, parent=g_bay)
HS.append(('Бомбоотсек', (-8.8, 0.0, 1.1), 'Бомбоотсек в средней части фюзеляжа под крылом закрывается двумя створками, на модели они открыты. Нормальная бомбовая нагрузка 1200 кг, наибольшая — до 2000 кг; показаны две ФАБ-500 на балочных держателях.'))

# ---------------------------------------------------------------- кабины
g_cab = group('03 • Кабины штурмана и лётчика', (0.4, 0, 1.4))
zn = 1.70
plate('Пол кабины штурмана', [(-1.6, 0.24, zn), (-3.3, 0.45, zn), (-3.3, -0.45, zn), (-1.6, -0.24, zn)], 0.02, CAB, parent=g_cab)
box('Оптический прицел ОПБ', (-1.45, 0, zn + 0.3), (0.3, 0.2, 0.5), BLK, parent=g_cab)
box('Приборная доска штурмана', (-1.75, 0.28, zn + 0.6), (0.06, 0.35, 0.28), BLK, parent=g_cab)
box('Пульт штурмана', (-2.2, -0.42, zn + 0.45), (0.8, 0.14, 0.3), EQ, parent=g_cab)
B.ring('Перегородка кабины', 3.32, 0.03, 0.03, CAB, seg=48, parent=g_cab, solid_inner=True)
zf = 1.95
B.ring('Задняя перегородка кабины', 6.25, 0.03, 0.03, CAB, seg=48, parent=g_cab, solid_inner=True)
plate('Пол кабины лётчика', [(-3.6, 0.45, zf), (-6.2, 0.45, zf), (-6.2, -0.45, zf), (-3.6, -0.45, zf)], 0.02, CAB, parent=g_cab)
box('Приборная доска лётчика', (-4.0, 0, zf + 0.68), (0.05, 0.6, 0.3), BLK, parent=g_cab)
box('Козырёк приборной доски', (-4.05, 0, zf + 0.85), (0.2, 0.62, 0.03), BLK, parent=g_cab)
cyl('Ручка управления', (-4.45, 0, zf), (-4.4, 0, zf + 0.55), 0.02, BLK, parent=g_cab)
for sg in (1, -1):
    box('Боковой пульт', (-4.9, sg * 0.4, zf + 0.35), (0.9, 0.14, 0.12), EQ, parent=g_cab)
for sc, zs, nm in ((2.6, zn, 'Катапультное кресло штурмана'), (5.0, zf, 'Катапультное кресло лётчика')):
    seat = group(nm, (0, 0, 0.8), g_cab)
    box('Чашка сиденья', (-sc, 0, zs + 0.22), (0.45, 0.46, 0.14), SEAT, parent=seat)
    plate('Спинка', [(-sc - 0.22, 0.23, zs + 0.25), (-sc - 0.34, 0.23, zs + 0.92), (-sc - 0.34, -0.23, zs + 0.92), (-sc - 0.22, -0.23, zs + 0.25)], 0.05, SEAT, normal=(1, 0, 0.18), parent=seat)
    box('Заголовник', (-sc - 0.36, 0, zs + 1.0), (0.08, 0.3, 0.2), SEAT, parent=seat)
HS.append(('Кабина штурмана', (-0.9, 0.0, 2.45), 'В остеклённом носу работал штурман-бомбардир: оптический прицел для бомбометания, навигационное оборудование, катапультное кресло.'))
HS.append(('Кабина лётчика', (-5.0, 0, 3.35), 'Лётчик сидит за штурманом под отдельным каплевидным фонарём со сдвижной назад частью, на катапультном кресле.'))

g_can = group('04 • Фонарь кабины лётчика', (0.2, 0, 2.0))
zb = 2.84
CANT = [(3.55, 0.25, zb), (4.05, 0.78, 3.12), (4.8, 0.88, 3.23), (5.6, 0.84, 3.18), (6.35, 0.4, 2.96)]
Bc = Body([(s, w, 2 * (t - zb) + 0.02, zb) for s, w, t in CANT], p=2.4)
Bc.patch('Козырёк', 3.55, 4.1, 0, PI, GL, ns=10, nt=26, parent=g_can)
op = group('Сдвижная часть фонаря', (-0.4, 0, 0.3), g_can)
Bc.patch('Остекление сдвижной части', 4.13, 6.35, 0, PI, GL, ns=22, nt=26, parent=op)
for s, par in ((3.56, g_can), (4.1, g_can), (4.13, op), (5.2, op), (6.34, op)):
    Bc.ring('Переплёт фонаря', s, 0.035, 0.03, STL, th0=0.03, th1=PI - 0.03, seg=26, parent=par)

# ---------------------------------------------------------------- крыло
ZW0 = 2.3; DIH = -0.121; YR = 0.76
def wz(y): return ZW0 + (y - YR) * DIH
def wst(y, le, c, t): return (y, le, c, wz(y), t)
YB = 3.68; YB2 = 3.70             # излом («зуб») передней кромки: внешняя часть с выдвинутым вперёд носком
WING = [wst(0.0, 4.69, 4.40, 0.08), wst(YR, 5.47, 3.84, 0.08), wst(YB, 8.48, 2.78, 0.07), wst(YB2, 8.30, 2.97, 0.07),
        wst(5.45, 9.98, 2.88, 0.06), wst(5.6, 10.13, 2.78, 0.06)]
XA = 0.74; YE = 2.36; YT = 5.72
def truss_rib(W, u, x0, x1, parent):
    """Ферменная нервюра корневой части: верхний и нижний пояса, стойки и раскосы (сквозь неё виден бомбоотсек)."""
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
WS = {}
for side, nm in ((1, 'левое'), (-1, 'правое')):
    W = Surf(WING, side=side); WS[side] = W
    g = group(f'0{5 if side > 0 else 6} • Крыло {nm}', (0, side * 2.0, 0.1))
    gs = group('Лонжероны и нервюры', (0, 0, 0), g)
    W.spar('Передний лонжерон', 0.18, 0.05, YB, STL, flange=0.06, parent=gs)
    W.spar('Передний лонжерон', 0.225, YB2, 5.45, STL, flange=0.06, parent=gs)
    W.spar('Задний лонжерон', 0.64, 0.05, YB, STL, flange=0.05, parent=gs)
    W.spar('Задний лонжерон', 0.66, YB2, 5.45, STL, flange=0.05, parent=gs)
    for u in np.arange(0.95, 5.5, 0.35):
        if u < YE - 0.5: truss_rib(W, float(u), 0.02, 0.72, gs)
        else: W.rib('Нервюра', float(u), 0.02, 0.72, FR, parent=gs)
    gm = group('Закрылки и элерон', (-0.4, side * 0.3, 0), g)
    W.solid('Закрылок', 0.82, YE - 0.55, XA, 0.995, SKIN[2], parent=gm)
    W.solid('Закрылок', YE + 0.55, 3.65, XA, 0.995, SKIN[2], parent=gm)
    W.solid('Элерон', 3.8, 5.4, XA, 0.995, SKIN[2], parent=gm)
    gt = group('Подкрыльевая опора', (0, side * 0.3, -0.4), g)
    yt = side * YT; zt = wz(YT)
    revolve('Обтекатель подкрыльевой опоры', [(9.9, 0.02), (10.2, 0.13), (12.6, 0.14), (13.1, 0.04)], (yt, zt), SKIN[1], seg=16, parent=gt)
    cyl('Противофлаттерная штанга', (-8.3, yt, zt), (-10.0, yt, zt), 0.025, STL, seg=8, parent=gt)
    cyl('Стойка подкрыльевой опоры', (-11.2, yt, zt - 0.1), (-11.35, yt, 0.36), 0.04, GEAR, parent=gt)
    wheel('Колесо подкрыльевой опоры', (-11.35, yt, 0.2), 0.2, 0.09, TYRE, HUB, parent=gt)
HS.append(('Стреловидное крыло', WS[1].pt(4.4, 0.4, 1), 'Стреловидное крыло с отрицательным поперечным V: два лонжерона и нервюры, закрылки и элероны, аэродинамические гребни. На концах — обтекатели подкрыльевых опор шасси.'))

# ---------------------------------------------------------------- двигатели РД-9АК
g_eng = group('08 • Двигатели РД-9АК', (0.4, 0, -1.2))
ZE = 1.48
for sg, nm in ((1, 'левый'), (-1, 'правый')):
    ge = group(f'Двигатель РД-9АК {nm}', (0, sg * 0.5, 0), g_eng)
    ax = (sg * YE, ZE)
    revolve('Обтекатель втулки', [(5.05, 0.02), (5.2, 0.1), (5.35, 0.13)], ax, ENG, seg=24, parent=ge, cap0=True)
    revolve('Корпус компрессора', [(5.3, 0.38), (6.2, 0.38), (7.0, 0.33)], ax, ENG, seg=32, parent=ge)
    for k, s in enumerate(np.linspace(5.4, 6.9, 9)):
        revolve('Ступень компрессора', [(s - 0.02, 0.12), (s, 0.36 - 0.05 * k / 8), (s + 0.02, 0.12)], ax, FR, seg=18, parent=ge)
    revolve('Камера сгорания', [(7.0, 0.33), (7.15, 0.37), (7.75, 0.37), (7.9, 0.33)], ax, HOT, seg=32, parent=ge)
    revolve('Турбина', [(7.9, 0.33), (8.25, 0.32)], ax, ENG, seg=32, parent=ge)
    revolve('Форсажная камера', [(8.25, 0.32), (8.5, 0.36), (10.6, 0.36)], ax, HOT, seg=32, parent=ge)
    revolve('Регулируемое сопло', [(10.6, 0.36), (11.32, 0.33)], ax, STL, seg=32, parent=ge)
    for k in range(2):
        cyl('Узел подвески', (-7.4 - k * 1.8, ax[0], ZE + 0.37), (-7.4 - k * 1.8, ax[0], wz(YE) - 0.05), 0.03, STL, parent=ge)
HS.append(('Двигатели РД-9АК', (-7.0, YE + 0.6, ZE + 0.2), 'Два турбореактивных РД-9АК с форсажными камерами в гондолах под крылом: осевой компрессор, камера сгорания, турбина, форсажная камера и регулируемое сопло.'))

# ---------------------------------------------------------------- оперение
g_emp = group('07 • Оперение', (-2.2, 0, 1.0))
FIN = [(2.85, 12.9, 2.1, 0, 0.07), (3.3, 13.2, 2.05, 0, 0.07), (5.05, 15.95, 1.25, 0, 0.06), (5.12, 16.15, 0.95, 0, 0.05)]
F = Surf(FIN, vertical=True)
FK = Surf([(2.86, 11.6, 1.7, 0, 0.04), (3.1, 12.6, 0.85, 0, 0.05), (3.3, 13.15, 0.3, 0, 0.06)], vertical=True)
gk = group('Киль', (0, 0, 0.4), g_emp)
F.spar('Лонжерон киля', 0.3, 2.9, 5.05, STL, parent=gk); F.spar('Задняя стенка киля', 0.68, 2.9, 5.0, FR, parent=gk)
for u in np.arange(3.1, 5.05, 0.3): F.rib('Нервюра киля', float(u), 0.04, 0.68, FR, parent=gk)
F.solid('Руль направления', 3.0, 5.0, 0.70, 0.995, SKIN[2], parent=group('Руль направления', (-0.35, 0, 0), g_emp))
ZS = 3.9
STAB = [(0.05, 14.55, 1.7, ZS, 0.06), (1.7, 16.75, 0.95, ZS, 0.05), (1.82, 16.95, 0.7, ZS, 0.05)]
TS = {}
gst = group('Стабилизатор и рули высоты', (0, 0, 0.6), g_emp)
for side in (1, -1):
    S = Surf(STAB, side=side); TS[side] = S
    S.spar('Лонжерон стабилизатора', 0.3, 0.06, 1.7, STL, parent=gst)
    for u in np.arange(0.25, 1.7, 0.3): S.rib('Нервюра стабилизатора', float(u), 0.03, 0.66, FR, parent=gst)
    S.solid('Руль высоты', 0.12, 1.7, 0.68, 0.995, SKIN[2], parent=gst)
HS.append(('Оперение', F.pt(4.3, 0.4, 1), 'Стреловидный киль с форкилем, стреловидный стабилизатор установлен на киле, выше струи двигателей.'))

# ---------------------------------------------------------------- шасси велосипедного типа
g_gear = group('10 • Шасси', (0, 0, -1.3))
gn = group('Передняя опора', (0.6, 0, 0), g_gear)
SN = 4.5; RN = 0.36
cyl('Стойка передней опоры', (-SN + 0.1, 0, 1.3), (-SN, 0, RN + 0.12), 0.06, GEAR, parent=gn)
for yy in (-0.16, 0.16): wheel('Колесо передней опоры', (-SN, yy, RN), RN, 0.15, TYRE, HUB, parent=gn)
cyl('Ось', (-SN, -0.25, RN), (-SN, 0.25, RN), 0.035, GEAR, parent=gn)
gm = group('Основная опора', (-0.6, 0, 0), g_gear)
SG = 11.94; RW = 0.4
cyl('Стойка основной опоры', (-SG + 0.15, 0, 1.3), (-SG, 0, RW + 0.12), 0.08, GEAR, parent=gm)
cyl('Подкос', (-SG, 0, 0.85), (-SG - 0.8, 0, 1.3), 0.035, GEAR, parent=gm)
for yy in (-0.2, 0.2): wheel('Колесо основной опоры', (-SG, yy, RW), RW, 0.18, TYRE, HUB, parent=gm)
cyl('Ось', (-SG, -0.3, RW), (-SG, 0.3, RW), 0.04, GEAR, parent=gm)
HS.append(('Велосипедное шасси', (-SG, 0.6, 0.9), 'Шасси велосипедного типа, как у Як-25: передняя опора под кабиной лётчика, основная за бомбоотсеком, на концах крыла — подкрыльевые опоры.'))

# ---------------------------------------------------------------- обшивка
g_skin = group('12 • Обшивка', (0, 0, 0)); g_cut = group('13 • Обшивка разреза', (0, 0, 0))
BANDS = [(NOSE, COCK[0]), (COCK[0], 4.9), (4.9, COCK[1]), (COCK[1], BAY[0]), (BAY[0], 8.8), (8.8, BAY[1]), (BAY[1], SPLIT), (SPLIT, 14.4), (14.4, 16.75)]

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
              cut_rule=lambda s0, s1, nm: nm.endswith('левая') and s0 >= NOSE - 0.01 and s1 <= 16.0)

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
        number('05', sd, 2.5, 2.33, 0.36, 0.07, o)
dg = math.radians(4)
for root in (g_skin, g_cut):
    door('Створка бомбоотсека правая', BAY_TH[0] + dg / 3, 1.5 * PI - dg / 3, BAY_TH[0], -math.radians(86), root, (0, -0.5, -0.6))
    if root is g_skin:   # в «Разрезе» левая створка снята вместе с левым бортом
        door('Створка бомбоотсека левая', 1.5 * PI + dg / 3, BAY_TH[1] - dg / 3, BAY_TH[1], math.radians(86), root, (0, 0.5, -0.6))
for root in (g_skin, g_cut):
    B.patch('Носовой обтекатель', 0.22, 0.42, 0, 2 * PI, SKIN[0], ns=6, parent=root, explode=(1.2, 0, 0))
    B.patch('Остекление кабины штурмана', 0.42, NOSE, 0, 2 * PI, GL, ns=24, nt=40, parent=root, explode=(1.0, 0, 0))
    for s in (0.43, 0.85, 1.3, NOSE - 0.02):
        B.ring('Переплёт остекления', s, 0.03, 0.03, STL, seg=40, parent=root)
    for th in np.linspace(0, 2 * PI, 8, endpoint=False):
        B.stringer('Переплёт остекления', th, 0.45, NOSE - 0.02, STL, h=0.02, b=0.03, parent=root)
    FK.solid('Форкиль', 2.86, 3.3, 0.0, 0.995, SKIN[0], parent=root, explode=(0, 0, 0.5))
    cyl('Штанга ПВД', (0.0, 0, 2.04), (-0.25, 0, 2.04), 0.02, STL, seg=8, parent=root, explode=(1.4, 0, 0))
for side in (1, -1):
    W = WS[side]; nmS = 'левая' if side > 0 else 'правая'
    parts = skin_surface(W, f'Обшивка крыла: {nmS} консоль', [(0.7, YE - 0.5), (YE - 0.5, YE + 0.5), (YE + 0.5, YB), (YB2, 5.45)], XA, SKIN, g_skin, g_cut,
                         cut_faces=((1,) if side > 0 else ()), tip=5.6)
    for p, face, cut in parts:
        if cut and side > 0 and face < 0 and ('панель 1' in p.name or 'панель 2' in p.name):
            bpy.data.objects.remove(p); continue   # «Разрез»: под левой корневой частью крыла виден бомбоотсек
        if 'панель 4' in p.name:
            star('Звезда', np.array(W.pt(4.6, 0.4, face)), W.normal(4.6, 0.4, face), (1, 0, 0), 0.42, RED, parent=p)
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
    star('Звезда', np.array(F.pt(3.75, 0.4, face)), (0, face, 0), (0, 0, 1), 0.38, RED, parent=p)
for side in (1, -1):
    skin_surface(TS[side], f'Обшивка стабилизатора: {"левая" if side > 0 else "правая"} половина', [(0.06, 1.7)], 0.68, SKIN, g_skin, g_cut,
                 cut_faces=((1,) if side > 0 else ()), tip=1.82, nx=14)
for side in (1, -1):
    for root, cut in ((g_skin, False), (g_cut, True)):
        if cut and side > 0: continue
        ax = (side * YE, ZE)
        revolve('Обечайка воздухозаборника', [(4.87, 0.37), (4.92, 0.43), (5.3, 0.46)], ax, SKIN[0], seg=36, parent=root, explode=(0.6, side * 0.8, 0))
        revolve('Канал воздухозаборника', [(4.9, 0.37), (5.3, 0.385)], ax, DARK, seg=36, parent=root)
        revolve('Капот гондолы', [(5.3, 0.46), (7.5, 0.465), (9.6, 0.46)], ax, SKIN[1], seg=36, parent=root, explode=(0, side * 0.9, -0.4))
        revolve('Хвостовой капот гондолы', [(9.6, 0.46), (10.6, 0.42), (11.38, 0.36)], ax, SKIN[2], seg=36, parent=root, explode=(-0.6, side * 0.8, 0))
        box('Пилон гондолы', (-8.65, side * YE, (ZE + 0.44 + wz(YE)) / 2), (2.5, 0.14, max(wz(YE) - ZE - 0.4, 0.06)), SKIN[1], parent=root, explode=(0, side * 0.6, -0.2))
HS.append(('Обшивка', B.pt(13.5, math.radians(25)), 'Дюралевая обшивка на заклёпках, нос кабины штурмана остеклён. В режиме «Разрез» снят левый борт, верх левой консоли и левая гондола двигателя.'))

finish(OUT, 'yak-26', HS, set(), 'yak-26')
