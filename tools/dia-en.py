# Схемы img/dia: английские копии и встроенный шрифт.
# Запуск из корня: python3 tools/dia-en.py (нужны fonttools и brotli).
# 1) img/dia/*.svg: в стиль встраивается Golos Text, в котором оставлены только нужные буквы
#    (картинка в <img> не видит шрифт страницы);
# 2) img/dia/en/*.svg: те же схемы с подписями из словаря T. Если подписи нет в словаре, скрипт останавливается.
# После правки русской схемы запустить ещё раз. index.html сам берёт папку en при английском языке.
import re, glob, os, io, base64, html
from fontTools import subset
from fontTools.ttLib import TTFont

T = {}
def add(block):
    for line in block.strip().split('\n'):
        ru, en = line.split(' = ', 1)
        T[ru.strip()] = en.strip()

add('''
Обозначения = Labels
Силовой набор фюзеляжа (полумонокок) = Fuselage structure (semi-monocoque)
Аксонометрия цилиндрического отсека фюзеляжа: шпангоуты, стрингеры, лонжероны, пол и обшивка с иллюминаторами; элементы поочерёдно подсвечиваются. = Axonometric view of a cylindrical fuselage section: frames, stringers, longerons, floor and skin with windows; the parts are highlighted in turn.
Шпангоут (нормальный) = Frame (ordinary)
Силовой шпангоут = Main frame
Стрингер = Stringer
Лонжерон (бимс) = Longeron
Обшивка = Skin
Окантовка иллюминатора = Window surround
Полумонокок: нагрузку несут = Semi-monocoque: the load is
обшивка вместе с частым = carried by the skin together
набором стрингеров; = with closely spaced stringers;
шпангоуты держат форму = the frames hold the shape
сечения. = of the section.
Силовые схемы фюзеляжа: ферменная, монокок, полумонокок = Fuselage structural layouts: truss, monocoque, semi-monocoque
Три схемы фюзеляжа рядом: ферма, монокок и полумонокок, под каждой — поперечное сечение. = Three fuselage layouts side by side: truss, monocoque and semi-monocoque, each with its cross-section below.
Ферменная = Truss
Нагрузки несёт пространственная = Loads are carried by a space
ферма; обшивка только = truss; the skin only
образует контур = gives the outer shape
Монокок (обшивочная) = Monocoque
Нагрузки несёт толстая или = Loads are carried by a thick
трёхслойная обшивка, = or sandwich skin
подкреплённая шпангоутами = stiffened by frames
Полумонокок (стрингерная) = Semi-monocoque
Нагрузка распределена между = The load is shared by the skin
обшивкой и частым набором = and closely spaced stringers;
стрингеров; основная схема = the most common layout
Лонжерон фермы = Truss longeron
Стойка = Vertical strut
Раскос = Diagonal strut
Обшивка, образующая только контур = Skin that only gives the shape
Толстая (трёхслойная) обшивка = Thick (sandwich) skin
Шпангоут = Frame
Тонкая работающая обшивка = Thin stressed skin
основные несущие элементы = main load-carrying parts
сечение = section
Принципиальная схема гидросистемы = Hydraulic system schematic
Гидравлическая схема: бак, насос, клапаны, аккумулятор, распределитель и гидроцилиндр; потоки жидкости и шток цилиндра движутся. = Hydraulic schematic: reservoir, pump, valves, accumulator, selector valve and actuator; the fluid flows and the piston rod are animated.
наддув = pressurisation
привод от двигателя = engine drive
к потребителю: = to the user:
шасси, закрылки, = landing gear, flaps,
рули (бустеры) = controls (boosters)
Гидробак = Reservoir
Насос = Pump
Обратный клапан = Check valve
Фильтр = Filter
Гидроаккумулятор = Accumulator
Предохранительный клапан = Relief valve
Кран-распределитель = Selector valve
Гидроцилиндр = Actuator
Линия нагнетания = Pressure line
Линия слива = Return line
давление = pressure
слив = return
Механизация крыла: предкрылок и выдвижной закрылок = High-lift devices: slat and extending flap
Профиль крыла; предкрылок и закрылок циклически выпускаются и убираются. = Wing section; the slat and the flap extend and retract in a cycle.
хорда b — механизация убрана = chord b: slat and flap retracted
b + Δb — механизация выпущена: больше кривизна и площадь = b + Δb: slat and flap extended, more camber and area
Предкрылок = Slat
Профилированная щель предкрылка = Shaped slat slot
Основная часть крыла = Main part of the wing
Выдвижной закрылок (типа Фаулера) = Extending flap (Fowler type)
Щель закрылка = Flap slot
Рельс (направляющая) и каретка закрылка = Flap track and carriage
убранное положение = retracted position
Силовой набор кессона крыла = Wing box structure
Аксонометрия отсека крыла: лонжероны, нервюры, стрингеры, обшивка и сечение кессона; элементы поочерёдно подсвечиваются. = Axonometric view of a wing section: spars, ribs, stringers, skin and the box cross-section; the parts are highlighted in turn.
к законцовке = to the tip
передняя кромка = leading edge
Передний лонжерон = Front spar
Задний лонжерон = Rear spar
Нервюра = Rib
Кессон (сечение) = Wing box (section)
Пояс лонжерона = Spar cap
Стенка лонжерона = Spar web
Носок нервюры = Nose rib
Обшивка частично снята, = Part of the skin is removed
чтобы показать силовой = to show the structure.
набор. Спереди — сечение = In front: the section
по корневой нервюре. = at the root rib.
Крыло как балка: нагрузки и эпюры Q и M = The wing as a beam: loads and Q and M diagrams
Схема консольной балки с распределённой подъёмной силой и весом двигателя; ниже эпюры перерезывающей силы и изгибающего момента. = A cantilever beam with distributed lift and the engine weight; below are the shear force and bending moment diagrams.
а) Крыло как консольная балка = a) The wing as a cantilever beam
q(z) — распределённая подъёмная сила = q(z): distributed lift
дв = eng
— вес двигателя (разгружает корень крыла) = : engine weight (relieves the wing root)
корень (заделка) = root (fixed end)
законцовка = tip
б) Эпюра перерезывающей силы = b) Shear force diagram
в) Эпюра изгибающего момента = c) Bending moment diagram
скачок на G = step of G
излом под двигателем = kink at the engine
Заделка: стык крыла с фюзеляжем = Fixed end: wing-to-fuselage joint
Подъёмная сила q(z) = Lift q(z)
Двигатель на пилоне (сосредоточенный груз) = Engine on a pylon (point load)
Эпюра перерезывающей силы Q = Shear force diagram Q
Эпюра изгибающего момента M = Bending moment diagram M
и M = and M
— реакции заделки: сила и момент = : reactions at the fixed end (force and moment)
Силовые схемы крыла: лонжеронная, кессонная, моноблочная = Wing structural layouts: spar, box, stressed-skin box
Три поперечных сечения крыла рядом; акцентным цветом выделены элементы, несущие изгиб. = Three wing cross-sections side by side; the parts that carry bending are shown in the accent colour.
Лонжеронная = Spar layout
Изгиб — мощные пояса = Bending: strong spar caps;
лонжеронов; тонкая обшивка = the thin skin works
работает в основном на кручение = mainly in torsion
Кессонная = Box layout
Изгиб — в основном панели = Bending: mostly the panels
со стрингерами; пояса = with stringers; the spar
лонжеронов ослаблены = caps are lighter
Моноблочная = Stressed-skin box
Весь изгиб — панели; = Bending: panels only;
поясов нет, от лонжеронов = there are no spar caps,
остались только стенки = only the webs remain
Замкнутый контур: стенки и панели = Closed cell: webs and panels
Панель: обшивка + стрингеры = Panel: skin + stringers
несут основную долю изгибающего момента = carry most of the bending moment
замкнутый контур, работающий на кручение = closed cell working in torsion
Компоновки оперения: обычная, Т-образная, крестообразная, V-образная = Tail layouts: conventional, T-tail, cruciform, V-tail
Сравнение четырёх компоновок хвостового оперения: сверху виды сбоку, снизу виды сзади. = Four tail layouts compared: side views above, rear views below.
Вид сбоку = Side view
Вид сзади = Rear view
Обычное = Conventional
Ил-28, Ан-24 = Il-28, An-24
ГО на хвостовой части = Tailplane on the rear
фюзеляжа; просто и легко = fuselage; simple and light
Т-образное = T-tail
Ту-154 = Tu-154
ГО на вершине киля, вне = Tailplane on top of the fin,
спутной струи; киль нагружен = clear of the wake; fin loaded
Крестообразное = Cruciform
МиГ-15 = MiG-15
ГО на средней высоте киля; = Tailplane at mid-height
компромиссное решение = of the fin; a compromise
V-образное = V-tail
две наклонные поверхности = two inclined surfaces act as
совмещают функции ГО и ВО = both tailplane and fin
Киль (вертикальное оперение, ВО) = Fin (vertical tail)
Стабилизатор (горизонтальное оперение, ГО) = Stabiliser (horizontal tail, tailplane)
Руль направления = Rudder
Руль высоты = Elevator
Наклонная поверхность V-оперения с рулями = Inclined V-tail surface with controls
Оперение: стабилизатор, руль высоты, киль, руль направления, триммеры = Tail unit: stabiliser, elevator, fin, rudder, trim tabs
Вид сбоку и вид сверху на хвостовое оперение; руль высоты и руль направления плавно отклоняются. = Side and top views of the tail unit; the elevator and the rudder deflect smoothly.
Вид сверху = Top view
δв = δe
δн = δr
Стабилизатор = Stabiliser
Киль = Fin
Триммер = Trim tab
Ось вращения руля (узлы навески) = Hinge line (hinge brackets)
крайние положения руля = limit positions of the control surface
Схемы шасси: с передней опорой, с хвостовой опорой, велосипедная = Landing gear layouts: nose wheel, tail wheel, bicycle
Три силуэта самолёта сбоку с разными схемами шасси и отметкой центра масс. = Three aircraft side views with different landing gear layouts and the centre of mass marked.
С передней опорой (трёхопорная) = Nose wheel (tricycle)
Ту-154, Ил-28, Ан-124 = Tu-154, Il-28, An-124
Главные опоры позади центра = Main legs behind the centre
масс: устойчивость на разбеге, = of mass: stable take-off run,
хороший обзор, безопасное = good view, safe
интенсивное торможение = hard braking
С хвостовой опорой = Tail wheel
Ан-2 и другие лёгкие самолёты = An-2 and other light aircraft
Главные опоры впереди центра = Main legs ahead of the centre
масс: малая масса и простота; = of mass: light and simple;
плохой обзор вперёд, путевая = poor forward view, directional
неустойчивость на пробеге = instability on the landing run
Велосипедная = Bicycle
Як-25 = Yak-25
Основные опоры в фюзеляже одна = Main legs in the fuselage, one
за другой, от крена — лёгкие = behind the other; light outriggers
подкрыльные опоры; для тонкого = stop roll; for thin wings
крыла без места под ниши = with no room for wheel bays
Центр масс = Centre of mass
Главная (основная) опора = Main leg
Передняя опора = Nose leg
Хвостовая опора = Tail leg
Подкрыльная опора (на дальнем крыле) = Outrigger (on the far wing)
Вертикаль через центр масс = Vertical through the centre of mass
e — вынос главных опор относительно центра масс = e: offset of the main legs from the centre of mass
Передняя опора шасси: устройство и уборка = Nose landing gear leg: design and retraction
Вид сбоку на переднюю опору шасси; опора циклически убирается в нишу и выпускается, створки закрываются и открываются. = Side view of the nose landing gear leg; the leg retracts into the bay and extends in a cycle, the doors close and open.
носовая часть = nose section of
фюзеляжа = the fuselage
Амортизационная стойка = Shock strut
Шток амортизатора = Shock absorber rod
Шлиц-шарнир = Torque link
Складывающийся подкос = Folding brace
Гидроцилиндр уборки = Retraction actuator
Колесо с пневматиком = Wheel with tyre
Узел крепления (ось уборки) = Attachment (retraction axis)
Створки ниши = Bay doors
Ниша шасси = Landing gear bay
Опора убирается вперёд, = The leg retracts forward,
поворачиваясь вокруг оси = turning about its
крепления; подкос = attachment axis; the brace
складывается, створки = folds and the doors
закрывают нишу. = close the bay.
Схема двухконтурного турбореактивного двигателя (ТРДД) = Turbofan engine layout
Продольный разрез турбовентиляторного двигателя; бегущие штрихи показывают холодный поток наружного контура и горячий газ внутреннего. = Longitudinal section of a turbofan engine; moving dashes show the cold bypass flow and the hot core gas.
холодный поток = cold flow
горячие газы = hot gases
Воздухозаборник = Air intake
Вентилятор = Fan
Компрессор = Compressor
Камера сгорания = Combustion chamber
Турбина = Turbine
Сопло = Nozzle
Наружный контур = Bypass duct
Валы = Shafts
Принципиальная схема топливной системы = Fuel system schematic
План крыла с баками, насосами, кранами и магистралями; штрихи показывают поток топлива к двигателям. = Wing plan with tanks, pumps, valves and lines; dashes show the fuel flow to the engines.
централизованная заправка под давлением = single-point pressure refuelling
Вид сверху (схема) = Top view (schematic)
Бак-кессон крыла = Integral wing tank
Бак центроплана = Centre-section tank
Подкачивающий насос = Booster pump
Пожарный кран = Fire shut-off valve
Кран кольцевания = Crossfeed valve
Насос двигателя = Engine-driven pump
Двигатель = Engine
Штуцер заправки = Refuelling connection
Дренажный бак = Vent tank
подача к двигателям = feed to the engines
заправка = refuelling
дренаж = vent
кольцевание (кран закрыт) = crossfeed (valve closed)
Механическая проводка управления рулём высоты = Mechanical elevator control linkage
Схема проводки управления в фюзеляже: ручка, тяги, качалки и руль высоты двигаются согласованно. = Control linkage in the fuselage: the stick, rods, bellcranks and elevator move together.
РН = Rudder
на себя = pull
от себя = push
Ручка управления самолётом = Control stick
Тяга (жёсткая проводка) = Push-pull rod
Качалка = Bellcrank
Рычаг (кабанчик) руля высоты = Elevator horn
Педали = Pedals
Трос (к рулю направления) = Cable (to the rudder)
Направляющий ролик = Guide pulley
Сектор руля направления = Rudder quadrant
''')

FONTS = ['vendor/fonts/golos-1.woff2', 'vendor/fonts/golos-3.woff2']   # кириллица, латиница

def font_css(svg):
    """Два начертания Golos Text (400–700) только с буквами, которые есть в подписях."""
    body = re.sub(r'<(style|metadata|title|desc)\b.*?</\1>', '', svg, flags=re.S)
    text = set(html.unescape(''.join(re.findall(r'>([^<]+)<', body)))) - set('\n\t')
    out = []
    for f in FONTS:
        font = TTFont(f)
        use = sorted(ord(c) for c in text if ord(c) in font.getBestCmap())
        if f == FONTS[0]:                                    # общие знаки берём из латиницы
            use = [u for u in use if 0x400 <= u < 0x530 or u == 0x2116]
        if not use: continue
        o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['kern', 'mark', 'ccmp']
        o.notdef_outline = True; o.name_IDs = [1, 2]
        s = subset.Subsetter(o); s.populate(unicodes=use); s.subset(font)
        font.flavor = 'woff2'; b = io.BytesIO(); font.save(b)
        rng = ','.join(f'U+{u:X}' for u in use)
        out.append('@font-face{font-family:"Golos Text";font-weight:400 700;src:url(data:font/woff2;base64,'
                   + base64.b64encode(b.getvalue()).decode() + f') format("woff2");unicode-range:{rng}}}')
    return '/*golos*/' + ''.join(out) + '/*golos-end*/\n'

def embed(svg):
    svg = re.sub(r'/\*golos\*/.*?/\*golos-end\*/\n?', '', svg, flags=re.S)
    return re.sub(r'<style>\n?', lambda m: '<style>\n' + font_css(svg), svg, count=1)

def translate(svg, name):
    meta = []                                               # метаданные файла не трогаем
    svg = re.sub(r'<(metadata|style)\b.*?</\1>', lambda m: (meta.append(m[0]), f'\0{len(meta)-1}\0')[1], svg, flags=re.S)
    def one(m):
        t = m[1]
        if not re.search('[А-Яа-яЁё]', t): return m[0]
        k = t.strip()
        if k not in T: raise SystemExit(f'{name}: нет перевода «{k}»')
        en = T[k]
        lead = '' if en.startswith(':') else t[:len(t) - len(t.lstrip())]
        return '>' + lead + en + t[len(t.rstrip()):] + '<'
    svg = re.sub(r'>([^<\0]+)<', one, svg).replace('lang="ru"', 'lang="en"', 1)
    return re.sub('\0(\\d+)\0', lambda m: meta[int(m[1])], svg)

if __name__ == '__main__':
    os.makedirs('img/dia/en', exist_ok=True)
    for f in sorted(glob.glob('img/dia/*.svg')):
        n = os.path.basename(f)
        ru = embed(open(f, encoding='utf8').read())
        open(f, 'w', encoding='utf8').write(ru)
        en = embed(translate(ru, n))
        open('img/dia/en/' + n, 'w', encoding='utf8').write(en)
        print(n, len(ru) // 1024, 'КБ,', len(en) // 1024, 'КБ')
