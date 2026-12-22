# Английский перевод строк страниц из aircraft2.js (переведено вручную, 22.12.2026).
# Запуск: python3 tools/pages/en-aircraft2.py .  — добавляет недостающие ключи в i18n/en.json, существующие не трогает.
import json, os, sys

EN = {
 # общие подписи
 'Штурмовики': 'Attack aircraft', 'Штурмовик': 'Attack aircraft', 'Штурмовик · ОКБ С. В. Ильюшина': 'Attack aircraft · Ilyushin Design Bureau',
 'Ту-114 «Россия»': 'Tu-114 Rossiya', 'Ту-114 «Россия», вид сбоку': 'Tu-114 Rossiya, side view', '/ Ту-114 «Россия»': '/ Tu-114 Rossiya',
 '3D-модель Ту-114 «Россия»': 'Tu-114 Rossiya 3D model', 'Убрать Ту-114 «Россия»': 'Remove Tu-114 Rossiya',
 'Ту-114 «Россия»: виды сверху, сбоку и спереди': 'Tu-114 Rossiya: top, side and front views',
 'Ту-114 «Россия»: виды сверху, сбоку и спереди: открыть крупно': 'Tu-114 Rossiya: top, side and front views: open full size',
 'Техплакаты в классе': 'Technical posters in the classroom',
 'Масса пустого': 'Empty weight', 'Выпущено': 'Built', 'Нормальная взлётная масса': 'Normal take-off weight',
 'Дальность с подвесными баками': 'Range with drop tanks', 'Масса брони': 'Armour weight', 'Лётный экипаж': 'Flight crew',
 'Выпущено, всего': 'Built, total', 'Из них в СССР': 'Of these in the USSR', 'Выпущено, все версии': 'Built, all versions',
 'Выпущено Ил-10': 'Il-10 built', 'Выпущено Avia B-33': 'Avia B-33 built',
 'Дальность с нагрузкой 8,15 т': 'Range with 8.15 t payload', 'Дальность с макс. нагрузкой': 'Range with max. payload',
 'Перегоночная дальность': 'Ferry range', 'Макс. скорость у земли': 'Max. speed at sea level',
 'Серийный выпуск': 'Series production', 'Принят на вооружение': 'Entered service', 'Снятие с вооружения': 'Withdrawn from service',
 'Первый полёт (И-300)': 'First flight (I-300)', 'Первый полёт опытного Т-405': 'First flight of the T-405 prototype',
 'Показ в Тушино': 'Tushino air display', 'Начало службы в ПВО': 'Entered Air Defence Forces service',
 'Начало работ (Ил-1)': 'Work begins (Il-1)', 'Постановление ГКО о серии': 'State Defence Committee orders production',
 'Первый боевой вылет': 'First combat sortie', 'Ил-10М, первый полёт': 'Il-10M first flight',
 'Снятие с вооружения в СССР': 'Withdrawn from Soviet service', 'Первый полёт опытного': 'Prototype first flight',
 'Начало серии (Ташкент)': 'Production starts (Tashkent)', 'Первые регулярные рейсы Ил-14П': 'First scheduled Il-14P flights',
 'Конец выпуска в СССР': 'Soviet production ended', 'с 1979': 'from 1979', 'Замена на местных линиях': 'Replaced on local routes',
 'Постановление о создании': 'Government decree', 'Первый регулярный рейс': 'First scheduled flight', 'Окончание выпуска': 'Production ended',
 'Снят с пассажирских линий': 'Withdrawn from passenger service', 'Проектирование': 'Design work', 'Рекорды скорости': 'Speed records',
 'Начало регулярных рейсов': 'Scheduled service begins', 'с 10.07.1962': 'from 10.07.1962', 'Рейсы Москва — Гавана': 'Moscow – Havana flights',
 'Снят с линий «Аэрофлота»': 'Withdrawn by Aeroflot', 'Первый полёт (СССР-45000)': 'First flight (SSSR-45000)',
 'Проект Ту-124А': 'Tu-124A project', 'Название Ту-134': 'Named Tu-134', 'Первый коммерческий рейс': 'First commercial flight',
 'Конец выпуска': 'Production ended', 'Последний пассажирский рейс в России': 'Last passenger flight in Russia',
 # значения характеристик
 '910 км/ч (на 4 500 м)': '910 km/h (at 4,500 m)', '2 × РД-20, по 7,8 кН': '2 × RD-20, 7.8 kN each',
 '2 120 км/ч (на 13 000 м)': '2,120 km/h (at 13,000 m)', '551 км/ч (на 2 800 м)': '551 km/h (at 2,800 m)',
 '2 × АШ-82Т, по 1 900 л. с.': '2 × ASh-82T, 1,900 hp each', '2 120 км (нагрузка 12 т)': '2,120 km (12 t payload)',
 '2 × АМ-3М-500, по 9 700 кгс': '2 × AM-3M-500, 9,700 kgf each', '870 км/ч (на 8 000 м)': '870 km/h (at 8,000 m)',
 '8 950 км (нагрузка 15 т)': '8,950 km (15 t payload)', '4 × НК-12МВ, по 14 795 л. с.': '4 × NK-12MV, 14,795 hp each',
 '32 серийных + 1 опытный': '32 production + 1 prototype', '2 100 км (нагрузка 3 т)': '2,100 km (3 t payload)',
 '2 × Д-20П, по 53,1 кН': '2 × D-20P, 53.1 kN each', '2 100 км (макс. нагрузка)': '2,100 km (max. payload)',
 '2 × Д-30 II серии, по 66,7 кН': '2 × D-30 Series II, 66.7 kN each', 'АЛ-7Ф-1, 66,7 / 94,1 кН': 'AL-7F-1, 66.7 / 94.1 kN',
 'АМ-42, 2 000 л. с.': 'AM-42, 2,000 hp', 'около 1 100': 'about 1,100', 'более 200': 'over 200', 'до 220': 'up to 220',
 '400 / 600 кг': '400 / 600 kg', 'МиГ-9 (И-301)': 'MiG-9 (I-301)',
 # чертежи, модели, источники
 'Виды сверху, сбоку и спереди — проекции 3D-модели с вкладки «3D-модель», построенной по чертежу трёх видов. Без масштаба. Не для снятия размеров.':
   'Top, side and front views are projections of the 3D model on the “3D model” tab, which was built from a three-view drawing. Not to scale. Do not take measurements from it.',
 'Три проекции — линейные виды 3D-модели этой страницы (Blender, скрипт tools/3d в репозитории сайта). Без масштаба. Не для снятия размеров.':
   'The three views are line renderings of this page’s 3D model (Blender, script in tools/3d of the site repository). Not to scale. Do not take measurements from it.',
 'Модель построена в Blender по чертежу трёх видов: обводы фюзеляжа, крыло и оперение, кабина, двигатели, шасси. Каркас (шпангоуты, стрингеры, лонжероны, нервюры) и съёмная обшивка показаны в разделе «Реверс-инжиниринг». Расстановка силовых элементов учебная. Без масштаба. Не для снятия размеров.':
   'The model was built in Blender from a three-view drawing: fuselage lines, wing and tail, cockpit, engines and landing gear. The structure (frames, stringers, spars, ribs) and removable skin are shown in the “Reverse engineering” section. The layout of structural members is for teaching purposes. Not to scale. Do not take measurements from it.',
 'Нажмите на номер на модели или листайте аннотации стрелками внизу. Модель построена в Blender по чертежу трёх видов: обводы фюзеляжа, крыло и оперение, кабина, двигатели, шасси. Каркас (шпангоуты, стрингеры, лонжероны, нервюры) и съёмная обшивка показаны в разделе «Реверс-инжиниринг». Расстановка силовых элементов учебная. Без масштаба. Не для снятия размеров.':
   'Tap a number on the model or page through the notes with the arrows below. The model was built in Blender from a three-view drawing: fuselage lines, wing and tail, cockpit, engines and landing gear. The structure (frames, stringers, spars, ribs) and removable skin are shown in the “Reverse engineering” section. The layout of structural members is for teaching purposes. Not to scale. Do not take measurements from it.',
 'Вводные абзацы статей ру-Википедии в энциклопедии сайта (выгрузка 06.12.2026)': 'Lead paragraphs of Russian Wikipedia articles in the site encyclopedia (export of 06.12.2026)',
 'Страница сайта «Авиазаводы» (#zavody): история завода № 1 (РКЦ «Прогресс», niasam.ru), завода № 18 (aviacor.ru/company/history), завода № 135 (Харьков), НАЗ им. Чкалова (dz-nsk.ru)':
   'The site’s “Aircraft plants” page (#zavody): history of Plant No. 1 (Progress Rocket Space Centre, niasam.ru), Plant No. 18 (aviacor.ru/company/history), Plant No. 135 (Kharkiv) and the Chkalov plant in Novosibirsk (dz-nsk.ru)',
 'Ру-Википедия, «Ил-14», версия 156461839:': 'Russian Wikipedia, “Il-14”, revision 156461839:',
 'Ру-Википедия, «Ту-104», версия 156352421:': 'Russian Wikipedia, “Tu-104”, revision 156352421:',
 'Ру-Википедия, «Ту-134», версия 153673606:': 'Russian Wikipedia, “Tu-134”, revision 153673606:',
 'Компоновка самолёта на 56 мест': '56-seat cabin layout', 'Компоновка самолёта на 56 мест: открыть крупно': '56-seat cabin layout: open full size',
 'Компоновка самолёта на 64 места': '64-seat cabin layout', 'Компоновка самолёта на 64 места: открыть крупно': '64-seat cabin layout: open full size',
 # просмотрщик 3D
 'Освещение': 'Lighting', '3D-модель самолёта': 'aircraft 3D model', 'не для измерений': 'not for measurement',
 'ОКБ А. И. Микояна и М. И. Гуревича · 3D-модель самолёта · не для измерений': 'Mikoyan and Gurevich Design Bureau · aircraft 3D model · not for measurement',
 'ОКБ П. О. Сухого · 3D-модель самолёта · не для измерений': 'Sukhoi Design Bureau · aircraft 3D model · not for measurement',
 'ОКБ С. В. Ильюшина · 3D-модель самолёта · не для измерений': 'Ilyushin Design Bureau · aircraft 3D model · not for measurement',
 'ОКБ А. Н. Туполева · 3D-модель самолёта · не для измерений': 'Tupolev Design Bureau · aircraft 3D model · not for measurement', 'Студия': 'Studio', 'Солнце': 'Sun', 'Мягкое': 'Soft', 'Фон': 'Background', 'Тёмный': 'Dark', 'Светлый': 'Light',
 'Небо': 'Sky', 'Ракурс': 'View', 'Сбоку': 'Side', 'Сверху': 'Top', 'Спереди': 'Front',
 'Эта модель в натуральную величину стоит в': 'This model stands full-size in the', 'VR-ангаре': 'VR hangar',
 '(браузер компьютера или VR-очки).': '(computer browser or VR headset).', 'AR по плакату': 'AR from the poster',
 ': наведите телефон на плакат в аудитории 117. Кнопка AR в просмотрщике ставит модель на пол в любой комнате.':
   ': point your phone at the poster in room 117. The AR button in the viewer places the model on the floor of any room.',
 # подписи узлов (подсказки 3D и вкладка «Конструкция»)
 'Воздухозаборник.': 'Air intake.', 'Кабина лётчика.': 'Pilot’s cockpit.', 'Кабина лётчика': 'Pilot’s cockpit', 'Фонарь кабины.': 'Canopy.',
 'Фонарь.': 'Canopy.', 'Крыло.': 'Wing.', 'Элерон и щиток.': 'Aileron and flap.', 'Элерон и щиток': 'Aileron and flap', 'Киль.': 'Fin.',
 'Стабилизатор.': 'Tailplane.', 'Двигатели РД-20.': 'RD-20 engines.', 'Двигатели РД-20': 'RD-20 engines', 'Шасси.': 'Landing gear.',
 'Пушки.': 'Cannon.', 'Пушки': 'Cannon', 'Воздухозаборник и конус.': 'Air intake and cone.', 'Воздухозаборник и конус': 'Air intake and cone',
 'Треугольное крыло.': 'Delta wing.', 'Треугольное крыло': 'Delta wing', 'Двигатель АЛ-7Ф-1.': 'AL-7F-1 engine.', 'Двигатель АЛ-7Ф-1': 'AL-7F-1 engine',
 'Кабина стрелка.': 'Gunner’s cockpit.', 'Кабина стрелка': 'Gunner’s cockpit', 'Хвостовая часть фюзеляжа.': 'Rear fuselage.',
 'Хвостовая часть фюзеляжа': 'Rear fuselage', 'Киль и руль направления.': 'Fin and rudder.', 'Киль и руль направления': 'Fin and rudder',
 'Двигатель АМ-42.': 'AM-42 engine.', 'Двигатель АМ-42': 'AM-42 engine', 'Воздушный винт.': 'Propeller.', 'Воздушный винт': 'Propeller',
 'Пушки и пулемёты.': 'Cannon and machine guns.', 'Пушки и пулемёты': 'Cannon and machine guns', 'Бронекорпус': 'Armoured hull',
 'Бронеспинка': 'Armoured seat back', 'Радиаторы': 'Radiators', 'Бензобаки': 'Fuel tanks', 'Бомбоотсеки': 'Bomb bays',
 'Кабина экипажа.': 'Flight deck.', 'Кабина экипажа': 'Flight deck', 'Механизация крыла.': 'High-lift devices.',
 'Двигатели АШ-82Т.': 'ASh-82T engines.', 'Двигатели АШ-82Т': 'ASh-82T engines', 'Воздушные винты.': 'Propellers.', 'Воздушные винты': 'Propellers',
 'Обшивка и окраска': 'Skin and paint', 'Двигатели АМ-3.': 'AM-3 engines.', 'Двигатели АМ-3': 'AM-3 engines',
 'Двигатели НК-12МВ.': 'NK-12MV engines.', 'Двигатели НК-12МВ': 'NK-12MV engines', 'Соосные винты.': 'Contra-rotating propellers.',
 'Соосные винты': 'Contra-rotating propellers', 'Пассажирские салоны': 'Passenger cabins', 'Двигатели Д-20П.': 'D-20P engines.',
 'Двигатели Д-20П': 'D-20P engines', 'Кабина экипажа и штурмана.': 'Flight deck and navigator’s station.',
 'Кабина экипажа и штурмана': 'Flight deck and navigator’s station', 'Т-образное оперение.': 'T-tail.', 'Двигатели Д-30.': 'D-30 engines.',
 'Двигатели Д-30': 'D-30 engines', 'Шпангоуты и стрингеры': 'Frames and stringers', 'Ракеты К-5М': 'K-5M missiles',
 'Лобовой воздухозаборник с перегородкой: каждый канал ведёт к своему двигателю. В перегородке проходит ствол пушки Н-37.':
   'Nose intake with a splitter: each duct leads to its own engine. The barrel of the N-37 cannon runs through the splitter.',
 'Кабина лётчика стоит над входными каналами двигателей: приборная доска, прицел, ручка управления, педали и кресло с бронеспинкой.':
   'The cockpit sits above the engine intake ducts: instrument panel, gunsight, control stick, pedals and a seat with an armoured back.',
 'Каплевидный фонарь: неподвижный козырёк и сдвижная назад часть.': 'Bubble canopy: a fixed windscreen and a rearward-sliding section.',
 'Прямое трапециевидное крыло с двумя лонжеронами и нервюрами. На задней кромке стоят элероны и посадочные щитки.':
   'Straight tapered wing with two spars and ribs. Ailerons and landing flaps are on the trailing edge.',
 'На задней кромке: элерон снаружи, посадочный щиток у фюзеляжа.': 'On the trailing edge: the aileron outboard, the landing flap next to the fuselage.',
 'Высокий киль с плавным форкилем. Стабилизатор поднят на киль, подальше от горячей струи двигателей.':
   'Tall fin with a smooth dorsal fillet. The tailplane is raised onto the fin, away from the hot engine exhaust.',
 'Стабилизатор с рулями высоты закреплён на киле.': 'The tailplane with elevators is mounted on the fin.',
 'Два ТРД РД-20 (советская копия немецкого BMW 003) с осевым компрессором стоят рядом в нижней части фюзеляжа. Струя выходит под хвостовую балку, поэтому её низ закрыт жаростойким экраном.':
   'Two RD-20 turbojets (a Soviet copy of the German BMW 003) with axial compressors sit side by side in the lower fuselage. The exhaust exits under the tail boom, so its underside is covered with a heat-resistant shield.',
 'Трёхопорное шасси с носовым колесом. Основные опоры убираются в крыло к фюзеляжу.': 'Tricycle landing gear with a nose wheel. The main legs retract inwards into the wing.',
 'Пушка Н-37 калибра 37 мм в перегородке воздухозаборника и две НС-23 калибра 23 мм в нижней части носа.':
   'A 37 mm N-37 cannon in the intake splitter and two 23 mm NS-23 cannon in the lower nose.',
 'Лобовой кольцевой воздухозаборник с центральным конусом. В конусе стоит антенна радиодальномера, каналы обходят кабину и сходятся перед двигателем.':
   'Annular nose intake with a centre cone. The cone houses the radar rangefinder antenna; the ducts pass around the cockpit and join in front of the engine.',
 'Герметичная кабина за отсеком радиодальномера: приборная доска, ручка, педали и катапультное кресло.':
   'Pressurised cockpit behind the rangefinder bay: instrument panel, stick, pedals and ejection seat.',
 'Фонарь с козырьком и сдвижной назад частью.': 'Canopy with a windscreen and a rearward-sliding section.',
 'Треугольное крыло со стреловидностью 60° по передней кромке и тонким профилем. Внутри — лонжероны, нервюры и баки-отсеки, на задней кромке — элероны и закрылки.':
   'Thin delta wing with 60° leading-edge sweep. Inside are spars, ribs and integral tanks; ailerons and flaps are on the trailing edge.',
 'Стреловидный киль с рулём направления.': 'Swept fin with rudder.', 'Цельноповоротный стабилизатор.': 'All-moving tailplane.',
 'Стабилизатор поворачивается целиком, без отдельных рулей высоты: на сверхзвуке обычный руль высоты теряет эффективность.':
   'The whole tailplane pivots, with no separate elevators: at supersonic speed a conventional elevator loses effectiveness.',
 'ТРДФ А. М. Люльки с осевым компрессором и форсажной камерой. Двигатель занимает всю заднюю половину фюзеляжа; для его замены отстыковывают хвостовую часть.':
   'A. M. Lyulka afterburning turbojet with an axial compressor. The engine fills the whole rear half of the fuselage; the tail section is detached to change it.',
 'Трёхопорное шасси. Основные опоры с рычажной подвеской колёс убираются в крыло к фюзеляжу, передняя — вперёд под кабину.':
   'Tricycle landing gear. The main legs with trailing-arm wheel suspension retract inwards into the wing, the nose leg forwards under the cockpit.',
 'Лётчик сидит в бронированной кабине: пол, борта и спинка из броневой стали, лобовое стекло — бронестекло.':
   'The pilot sits in an armoured cockpit: floor, sides and seat back of armour steel, armoured-glass windscreen.',
 'Стрелок сидит спиной к лётчику и защищает заднюю полусферу из крупнокалиберного пулемёта УБТ на турели ВУ-8.':
   'The gunner sits back to back with the pilot and covers the rear hemisphere with a UBT heavy machine gun on a VU-8 mount.',
 'Общий фонарь двух кабин: бронированный козырёк, сдвижная часть над лётчиком и остекление стрелка.':
   'One canopy for both cockpits: armoured windscreen, sliding section over the pilot and the gunner’s glazing.',
 'За бронекорпусом фюзеляж — дюралевый полумонокок: шпангоуты, стрингеры и обшивка. Усиленные шпангоуты стоят под килем и стабилизатором.':
   'Behind the armoured hull the fuselage is a duralumin semi-monocoque of frames, stringers and skin. Reinforced frames sit under the fin and tailplane.',
 'Крыло двухлонжеронное: центроплан без поперечного V и отъёмные консоли с V около 6°. Стыковая нервюра отмечает границу центроплана.':
   'Two-spar wing: a centre section with no dihedral and detachable outer panels with about 6° dihedral. The joint rib marks the end of the centre section.',
 'Киль с рулём направления, рули обтянуты по металлическому каркасу.': 'Fin with rudder; the control surfaces are covered over a metal frame.',
 'Стабилизатор с рулями высоты стоит на хвостовой части фюзеляжа.': 'The tailplane with elevators is mounted on the rear fuselage.',
 'Двенадцатицилиндровый V-образный мотор жидкостного охлаждения АМ-42. Взлётная мощность около 2000 л. с. Выхлопные патрубки выходят по бортам капота.':
   'AM-42 liquid-cooled twelve-cylinder V engine, about 2,000 hp for take-off. The exhaust stubs exit along the sides of the cowling.',
 'Трёхлопастный винт изменяемого шага диаметром около 3,6 м.': 'Three-blade variable-pitch propeller about 3.6 m in diameter.',
 'Основные опоры убираются назад в крыло, колесо при уборке поворачивается и ложится плашмя. Хвостовое колесо тоже убирается.':
   'The main legs retract rearwards into the wing; the wheel turns to lie flat as it retracts. The tail wheel retracts too.',
 'В каждой консоли — пушка калибра 23 мм и пулемёт ШКАС. Под консолями — направляющие для реактивных снарядов.':
   'Each outer wing holds a 23 mm cannon and a ShKAS machine gun. Rocket rails are under the outer wings.',
 'Впереди два пилота, за ними места штурмана и радиста. Перегородка отделяет кабину экипажа от салона.':
   'Two pilots in front, the navigator and radio operator behind them. A bulkhead separates the flight deck from the cabin.',
 'Прямое трапециевидное крыло с поперечным V: центроплан с мотогондолами и отъёмные консоли. Два лонжерона и нервюры, баки между лонжеронами.':
   'Straight tapered wing with dihedral: a centre section carrying the engine nacelles and detachable outer panels. Two spars and ribs, with tanks between the spars.',
 'На задней кромке посадочные закрылки и элероны.': 'Landing flaps and ailerons on the trailing edge.',
 'Стабилизатор с поперечным V и рулями высоты стоит на хвостовой части фюзеляжа.': 'The tailplane with dihedral and elevators is mounted on the rear fuselage.',
 'Киль с форкилем и рулём направления, по два лонжерона в киле и стабилизаторе.': 'Fin with dorsal fillet and rudder; the fin and tailplane each have two spars.',
 'Два звездообразных четырнадцатицилиндровых мотора воздушного охлаждения АШ-82Т конструкции А. Д. Швецова: два ряда по семь цилиндров. За мотором — маслорадиатор и моторама.':
   'Two A. D. Shvetsov ASh-82T air-cooled fourteen-cylinder radial engines: two rows of seven cylinders. The oil cooler and engine mount are behind each engine.',
 'Четырёхлопастные винты изменяемого шага диаметром около 3,8 м с флюгированием.': 'Four-blade variable-pitch feathering propellers about 3.8 m in diameter.',
 'Трёхопорное шасси с носовым колесом. Основные опоры со спаренными колёсами убираются вперёд в мотогондолы.':
   'Tricycle landing gear with a nose wheel. The main legs with twin wheels retract forwards into the engine nacelles.',
 'Два пилота и бортмеханик сидят за остеклением фонаря, штурман — в остеклённом носу, как на бомбардировщике Ту-16, от которого Ту-104 унаследовал крыло и оперение.':
   'Two pilots and the flight engineer sit behind the canopy glazing, the navigator in the glazed nose, as on the Tu-16 bomber from which the Tu-104 inherited its wing and tail.',
 'Стреловидное крыло (около 35°) с отрицательным поперечным V, по схеме Ту-16. Кессон из двух лонжеронов и нервюр, центроплан проходит под полом салона.':
   'Swept wing (about 35°) with anhedral, as on the Tu-16. A torsion box of two spars and ribs; the centre section runs under the cabin floor.',
 'На задней кромке закрылки и элероны, гондолы шасси выходят за заднюю кромку.': 'Flaps and ailerons on the trailing edge; the landing gear nacelles extend beyond it.',
 'Стреловидный стабилизатор с рулями высоты стоит на хвостовой части фюзеляжа под килем.': 'The swept tailplane with elevators sits on the rear fuselage below the fin.',
 'Стреловидный киль с двумя лонжеронами и рулём направления. Форкиль плавно переходит в фюзеляж.': 'Swept two-spar fin with rudder. The dorsal fillet blends smoothly into the fuselage.',
 'Два турбореактивных двигателя АМ-3 конструкции А. А. Микулина стоят в корне крыла вплотную к фюзеляжу, как на Ту-16. Длинная выхлопная труба выводит струю за заднюю кромку крыла.':
   'Two A. A. Mikulin AM-3 turbojets sit in the wing roots right next to the fuselage, as on the Tu-16. A long jet pipe carries the exhaust past the wing trailing edge.',
 'Основные опоры с четырёхколёсными тележками убираются назад в гондолы на крыле. Передняя опора со спаренными колёсами убирается вперёд под кабину.':
   'The main legs with four-wheel bogies retract rearwards into wing nacelles. The nose leg with twin wheels retracts forwards under the cockpit.',
 'Два пилота, бортинженер, радист и штурман в носовой кабине с обзорным остеклением.': 'Two pilots, a flight engineer, a radio operator and a navigator in the nose cabin with wide glazing.',
 'Стреловидное крыло со стреловидностью около 35° по схеме бомбардировщика Ту-95: кессон из лонжеронов и нервюр с топливными баками.':
   'Wing swept at about 35°, as on the Tu-95 bomber: a torsion box of spars and ribs with fuel tanks.',
 'На задней кромке закрылки и элероны. Внутренние гондолы выходят за заднюю кромку: в них убираются основные опоры шасси.':
   'Flaps and ailerons on the trailing edge. The inner nacelles extend beyond the trailing edge; the main gear retracts into them.',
 'Стреловидный стабилизатор с рулями высоты стоит на хвостовой части фюзеляжа.': 'The swept tailplane with elevators is mounted on the rear fuselage.',
 'Высокий стреловидный киль с форкилем и рулём направления.': 'Tall swept fin with dorsal fillet and rudder.',
 'Четыре турбовинтовых двигателя НК-12МВ Н. Д. Кузнецова — те же, что на Ту-95. Мощность каждого около 15 000 л. с.':
   'Four N. D. Kuznetsov NK-12MV turboprops, the same as on the Tu-95, about 15,000 hp each.',
 'Каждый двигатель вращает два четырёхлопастных винта в разные стороны. Диаметр винтов около 5,6 м.':
   'Each engine drives two four-blade propellers turning in opposite directions. Propeller diameter is about 5.6 m.',
 'Основные опоры с четырёхколёсными тележками убираются назад во внутренние мотогондолы. Передняя опора со спаренными колёсами. Шасси высокое, чтобы большие винты не касались земли.':
   'The main legs with four-wheel bogies retract rearwards into the inner nacelles. The nose leg has twin wheels. The gear is tall so that the large propellers clear the ground.',
 'Два пилота и бортмеханик сидят за остеклением фонаря, штурман — в остеклённом носу, как на Ту-104 и Ту-16.':
   'Two pilots and the flight engineer sit behind the canopy glazing, the navigator in the glazed nose, as on the Tu-104 and Tu-16.',
 'Стреловидное крыло (около 35°) с отрицательным поперечным V. Кессон из двух лонжеронов и нервюр, центроплан проходит под полом салона.':
   'Swept wing (about 35°) with anhedral. A torsion box of two spars and ribs; the centre section runs under the cabin floor.',
 'Два двухконтурных двигателя Д-20П конструкции П. А. Соловьёва стоят в корне крыла вплотную к фюзеляжу. Длинная выхлопная труба выводит струю за заднюю кромку крыла.':
   'Two P. A. Solovyov D-20P turbofans sit in the wing roots right next to the fuselage. A long jet pipe carries the exhaust past the wing trailing edge.',
 'Экипаж из трёх-четырёх человек: два пилота, бортмеханик и штурман в остеклённой носовой кабине. Остеклённый нос с местом штурмана — черта ранних Ту-134; на части поздних машин вместо него ставили радиолокатор.':
   'A crew of three or four: two pilots, a flight engineer and a navigator in the glazed nose. The glazed navigator’s nose is a feature of early Tu-134s; some later aircraft had a radar there instead.',
 'Стреловидное крыло (35° по линии четвертей хорд) с отрицательным поперечным V. Кессон из трёх лонжеронов и нервюр служит и топливным баком.':
   'Wing swept at 35° at quarter chord, with anhedral. A torsion box of three spars and ribs also serves as the fuel tank.',
 'Двухщелевые закрылки, элероны и интерцепторы на задней кромке. Гондолы шасси выходят за заднюю кромку.':
   'Double-slotted flaps, ailerons and spoilers on the trailing edge. The landing gear nacelles extend beyond it.',
 'Стабилизатор стоит на вершине киля, выше струи двигателей и спутного следа крыла. Его угол установки меняется в полёте.':
   'The tailplane sits on top of the fin, above the engine exhaust and the wing wake. Its incidence can be changed in flight.',
 'Стреловидный киль с тремя лонжеронами и рулём направления.': 'Swept three-spar fin with rudder.',
 'Два двухконтурных двигателя Д-30 П. А. Соловьёва на пилонах по бокам хвостовой части. Двигатели у хвоста не мешают крылу и меньше шумят в салоне.':
   'Two P. A. Solovyov D-30 turbofans on pylons on either side of the rear fuselage. Rear-mounted engines leave the wing clean and are quieter in the cabin.',
 'Основные опоры с четырёхколёсными тележками убираются назад в гондолы на крыле, тележка при этом переворачивается. Передняя опора со спаренными колёсами.':
   'The main legs with four-wheel bogies retract rearwards into wing nacelles, the bogie turning over as it does. The nose leg has twin wheels.',
 # «Реверс-инжиниринг» (заголовки карточек)
 'МиГ-9: каркас, два двигателя РД-20 и съёмная обшивка': 'MiG-9: structure, two RD-20 engines and removable skin',
 'Су-9: каркас, двигатель АЛ-7Ф-1 и съёмная обшивка': 'Su-9: structure, AL-7F-1 engine and removable skin',
 'Ил-10: бронекорпус, мотор АМ-42, две кабины и съёмная обшивка': 'Il-10: armoured hull, AM-42 engine, two cockpits and removable skin',
 'Ил-14: каркас, салон, моторы АШ-82Т с винтами и съёмная обшивка': 'Il-14: structure, cabin, ASh-82T engines with propellers and removable skin',
 'Ту-104: каркас, три салона, двигатели АМ-3 в корне крыла и съёмная обшивка': 'Tu-104: structure, three cabins, AM-3 engines in the wing roots and removable skin',
 'Ту-114: каркас, три салона, четыре НК-12МВ с соосными винтами и съёмная обшивка': 'Tu-114: structure, three cabins, four NK-12MV with contra-rotating propellers and removable skin',
 'Ту-124: каркас, салон, двигатели Д-20П в корне крыла и съёмная обшивка': 'Tu-124: structure, cabin, D-20P engines in the wing roots and removable skin',
 'Ту-134: каркас, салоны, двигатели Д-30 и съёмная обшивка': 'Tu-134: structure, cabins, D-30 engines and removable skin',
}

N = {'mig-9': ('МиГ-9', 'MiG-9'), 'su-9': ('Су-9', 'Su-9'), 'il-10': ('Ил-10', 'Il-10'), 'il-14': ('Ил-14', 'Il-14'), 'tu-104': ('Ту-104', 'Tu-104'),
     'tu-114': ('Ту-114 «Россия»', 'Tu-114 Rossiya'), 'tu-124': ('Ту-124', 'Tu-124'), 'tu-134': ('Ту-134', 'Tu-134')}
for s, (ru, en) in N.items():
    short = ru.split(' ')[0]; esh = en.split(' ')[0]
    EN[f'{short} — сверху, сбоку, спереди (проекции 3D-модели)'] = f'{esh}: top, side and front views (projections of the 3D model)'
    EN[f'{ru} в энциклопедии'] = f'{en} in the encyclopedia'
    EN[f'Фотографии {ru} для этой страницы ещё подбираются. Снимок со свободной лицензией, его автор и лицензия — в'] = \
        f'Photos of the {en} for this page are still being selected. A freely licensed photo, with its author and licence, is in the'
    EN[f'карточке {ru} в энциклопедии'] = f'{en} encyclopedia entry'

# Тексты страниц: lead, абзацы описания и источники характеристик
EN.update({
 # МиГ-9
 'МиГ-9 — первый советский турбореактивный истребитель, поднявшийся в воздух. Создан в ОКБ А. И. Микояна и М. И. Гуревича, первый полёт выполнил 24 апреля 1946 года.':
   'The MiG-9 was the first Soviet turbojet fighter to fly. It was designed by the A. I. Mikoyan and M. I. Gurevich Design Bureau and made its first flight on 24 April 1946.',
 'Работу над истребителем с двумя турбореактивными двигателями ОКБ Микояна и Гуревича вело под обозначением И-300. Построили три опытные машины. Первый полёт состоялся 24 апреля 1946 года, в тот же день, что и первый полёт Як-15. Ру-Википедия (вводный абзац) · англ. Википедия':
   'The Mikoyan and Gurevich bureau developed the twin-turbojet fighter as the I-300. Three prototypes were built. The first flight took place on 24 April 1946, the same day as the first flight of the Yak-15. Russian Wikipedia (lead) · English Wikipedia',
 'Двигатели РД-20 стоят бок о бок в нижней части фюзеляжа под кабиной, сопла выходят под хвостовую часть. От такой схемы размещения двигателя отказались уже на МиГ-15, где двигатель перенесли в хвост фюзеляжа. Англ. Википедия · ру-Википедия, «МиГ-15» (энциклопедия сайта)':
   'The RD-20 engines sit side by side in the lower fuselage under the cockpit, with the nozzles exiting under the rear fuselage. This layout was abandoned on the MiG-15, where the engine moved to the rear of the fuselage. English Wikipedia · Russian Wikipedia, “MiG-15” (site encyclopedia)',
 'Серийный МиГ-9 (И-301) выпускали в 1946–1948 годах, всего построено 602 самолёта (англ. Википедия приводит 610 с опытными). Опытные варианты: И-302 с пушкой Н-37, перенесённой на борт фюзеляжа, И-307 с форсированными РД-20Ф, МиГ-9М с двигателями РД-21 и герметичной кабиной, две учебные «спарки» МиГ-9УТИ. Англ. Википедия, раздел Variants':
   'The production MiG-9 (I-301) was built in 1946–1948, 602 in all (English Wikipedia gives 610 including prototypes). Prototypes included the I-302 with the N-37 cannon moved to the fuselage side, the I-307 with afterburning RD-20F engines, the MiG-9M with RD-21 engines and a pressurised cockpit, and two MiG-9UTI two-seat trainers. English Wikipedia, Variants section',
 'В ВВС самолёт поступил в 1948 году и быстро уступил место МиГ-15. В 1950 году не менее 372 МиГ-9 получили ВВС Китая. Для Самары МиГ-9 важен тем, что его серию строил завод № 1 в Куйбышеве — тот же завод выпускал потом МиГ-15 и МиГ-17. Англ. Википедия · страница «Авиазаводы»':
   'The aircraft entered Air Force service in 1948 and was soon replaced by the MiG-15. In 1950 at least 372 MiG-9s went to the Chinese Air Force. For Samara the MiG-9 matters because it was series-built by Plant No. 1 in Kuibyshev, the same plant that later built the MiG-15 and MiG-17. English Wikipedia · “Aircraft plants” page',
 'Источник: характеристики — англ. Википедия, «Mikoyan-Gurevich MiG-9», раздел Specifications (по книге Gordon Y. Early Soviet Jet Fighters, 2002). Число выпущенных — вводный абзац ру-Википедии (602 в 1946–1948 годах); англ. Википедия даёт 610 вместе с опытными машинами. Завод: англ. Википедия называет завод № 1 казанским, страница сайта «Авиазаводы» и история РКЦ «Прогресс» — куйбышевским; здесь принято второе.':
   'Source: specifications from English Wikipedia, “Mikoyan-Gurevich MiG-9”, Specifications section (after Gordon Y., Early Soviet Jet Fighters, 2002). Number built from the Russian Wikipedia lead (602 in 1946–1948); English Wikipedia gives 610 including prototypes. Plant: English Wikipedia places Plant No. 1 in Kazan, while the site’s “Aircraft plants” page and the Progress centre history place it in Kuibyshev; the latter is used here.',
 # Су-9
 'Су-9 — советский однодвигательный всепогодный истребитель-перехватчик ОКБ П. О. Сухого. Один из первых советских самолётов с треугольным крылом и первый перехватчик, созданный как часть единого комплекса перехвата.':
   'The Su-9 is a Soviet single-engine all-weather interceptor from the P. O. Sukhoi Design Bureau. It was one of the first Soviet aircraft with a delta wing and the first interceptor designed as part of an integrated interception system.',
 'После восстановления ОКБ П. О. Сухого в 1953 году коллектив построил опытные самолёты с треугольным крылом: сначала Т-3, затем Т-405, который поднялся в 1956 году, а 24 июня 1956 года машины ОКБ показали на авиационном празднике в Тушино. Заводское обозначение серийного перехватчика — Т-43. Англ. Википедия · страница сайта «Конструкторы и фирмы»':
   'After the P. O. Sukhoi bureau was re-established in 1953, it built delta-wing prototypes: first the T-3, then the T-405, which flew in 1956; on 24 June 1956 the bureau’s aircraft were shown at the Tushino air display. The factory designation of the production interceptor was T-43. English Wikipedia · site page “Designers and companies”',
 'Су-9 создавался не как отдельный самолёт, а как часть комплекса перехвата: наземные радиолокаторы выводили самолёт к цели, лётчик захватывал её бортовым прицелом и пускал ракеты К-5, летящие по лучу. Пушек на самолёте не было. Ру-Википедия (вводный абзац) · англ. Википедия':
   'The Su-9 was designed not as a stand-alone aircraft but as part of an interception system: ground radars guided it to the target, the pilot locked on with the onboard sight and fired beam-riding K-5 missiles. It carried no cannon. Russian Wikipedia (lead) · English Wikipedia',
 'На доработанном Су-9 с обозначением Т-431 лётчик-испытатель В. С. Ильюшин в 1959 году установил абсолютный рекорд высоты полёта 28 852 м. Даты рекордных полётов в англ. статье противоречат друг другу, поэтому здесь приведён только год. Англ. Википедия':
   'In 1959 test pilot V. S. Ilyushin set an absolute altitude record of 28,852 m in a modified Su-9 designated T-431. The dates of the record flights in the English article contradict each other, so only the year is given here. English Wikipedia',
 'Первым полком Су-9 стал в июне 1959 года полк ПВО на аэродроме Толмачёво под Новосибирском. Всего построено около 1 100 самолётов, включая около 50 учебных Су-9У. Из строя перехватчики выводили в 1970-е годы, их сменили Су-15 — тоже машина этого ОКБ, представленная в классе. Англ. Википедия · страница «Авиазаводы» (завод № 153)':
   'The first Su-9 regiment, in June 1959, was an Air Defence regiment at Tolmachevo airfield near Novosibirsk. About 1,100 were built, including about 50 Su-9U trainers. The interceptors were retired in the 1970s and replaced by the Su-15, another aircraft of this bureau represented in the classroom. English Wikipedia · “Aircraft plants” page (Plant No. 153)',
 'Источник: англ. Википедия, «Sukhoi Su-9», раздел Specifications (по книге Gordon Y. Sukhoi Interceptors, 2004). Число выпущенных в тексте статьи — «около 1 100», в карточке и в Викиданных — 1 150. Практический потолок 20 000 м дан по англ. статье и не сверен с отечественными источниками.':
   'Source: English Wikipedia, “Sukhoi Su-9”, Specifications section (after Gordon Y., Sukhoi Interceptors, 2004). The article text gives “about 1,100” built, its infobox and Wikidata give 1,150. The 20,000 m service ceiling is from the English article and has not been checked against Russian sources.',
 # Ил-10
 'Ил-10 — советский бронированный штурмовик ОКБ С. В. Ильюшина заключительного периода Великой Отечественной войны, развитие Ил-2.':
   'The Il-10 is a Soviet armoured attack aircraft from the S. V. Ilyushin Design Bureau, built in the final period of the Great Patriotic War as a development of the Il-2.',
 'Ил-10 вырос из работ ОКБ С. В. Ильюшина над одноместным бронированным самолётом Ил-1 (1943). Двухместный вариант с кабиной стрелка получил обозначение Ил-10 и впервые поднялся 18 апреля 1944 года. В начале июня 1944 года он прошёл государственные испытания, а 23 августа ГКО решил запустить его в серию. Англ. Википедия':
   'The Il-10 grew out of the Ilyushin bureau’s work on the single-seat armoured Il-1 (1943). The two-seat version with a gunner’s cockpit was designated Il-10 and first flew on 18 April 1944. It passed state trials in early June 1944, and on 23 August the State Defence Committee ordered it into production. English Wikipedia',
 'Серию начали в Куйбышеве на заводах № 1 и № 18; первый серийный Ил-10 взлетел 27 сентября 1944 года, к концу года построили 99 машин. Позже штурмовик выпускали и на других заводах. Модернизированный Ил-10М (1951) строили в Ростове-на-Дону, а Чехословакия по лицензии выпустила 1 200 самолётов Avia B-33. Англ. Википедия · страница «Авиазаводы»':
   'Production began in Kuibyshev at plants No. 1 and No. 18; the first production Il-10 flew on 27 September 1944, and 99 were built by the end of the year. Other plants built it later. The upgraded Il-10M (1951) was built in Rostov-on-Don, and Czechoslovakia built 1,200 Avia B-33s under licence. English Wikipedia · “Aircraft plants” page',
 'Боевые вылеты полки на Ил-10 начали в середине апреля 1945 года, в последние недели войны в Европе. В августе 1945 года Ил-10 воевали против Японии, а в 1950 году — в Корее в составе ВВС КНДР. Англ. Википедия, раздел Operational history':
   'Il-10 regiments began combat sorties in mid-April 1945, in the last weeks of the war in Europe. In August 1945 Il-10s fought against Japan, and in 1950 in Korea with the North Korean Air Force. English Wikipedia, Operational history section',
 'Бронекорпус собран из стальных листов толщиной 4–8 мм, лобовое стекло кабины — бронестекло 64 мм, общая масса брони 994 кг. Из строевых частей ВВС СССР Ил-10 вывели в 1956 году. Англ. Википедия':
   'The armoured hull is made of steel plates 4–8 mm thick, the windscreen is 64 mm armoured glass, and the armour weighs 994 kg in total. The Il-10 was withdrawn from Soviet Air Force front-line units in 1956. English Wikipedia',
 'Источник: англ. Википедия, «Ilyushin Il-10», раздел Specifications (по книге Gordon Y., Komissarov S. Ilyushin Il-2 and Il-10 Shturmovik, 2004). Боевая нагрузка: 400 кг — нормальная, 600 кг — в перегрузку. В той же статье выпуск в СССР указан и как 4 966, и как 4 600 до 1949 года; расхождение в статье не объяснено.':
   'Source: English Wikipedia, “Ilyushin Il-10”, Specifications section (after Gordon Y., Komissarov S., Ilyushin Il-2 and Il-10 Shturmovik, 2004). Bomb load: 400 kg normal, 600 kg overload. The same article gives Soviet production both as 4,966 and as 4,600 up to 1949; the discrepancy is not explained there.',
 # Ил-14
 'Ил-14 — советский ближнемагистральный пассажирский самолёт ОКБ С. В. Ильюшина, созданный на смену Ли-2 как развитие Ил-12. Последний советский пассажирский лайнер с поршневыми двигателями.':
   'The Il-14 is a Soviet short-haul airliner from the S. V. Ilyushin Design Bureau, developed from the Il-12 to replace the Li-2. It was the last Soviet airliner with piston engines.',
 'В конце 1946 года ОКБ С. В. Ильюшина начало работу над самолётом, который мог бы безопасно продолжить взлёт после отказа двигателя. Простое увеличение мощности задачу не решало, поэтому спроектировали новое крыло с закрылками, ускорили уборку шасси и сдвинули центровку вперёд. Ру-Википедия, «Ил-14», раздел «История создания»':
   'At the end of 1946 the Ilyushin bureau began work on an aircraft that could safely continue a take-off after an engine failure. More power alone did not solve the problem, so a new wing with flaps was designed, gear retraction was made faster and the centre of gravity was moved forward. Russian Wikipedia, “Il-14”, History section',
 'Первый опытный Ил-14 поднял 13 июля 1950 года В. К. Коккинаки; полёт длился 15 минут из-за перегрева теплообменников противообледенительной системы. Англ. Википедия называет другую дату первого полёта — 1 октября 1950 года; здесь принята дата ру-Википедии, где назван лётчик. Ру-Википедия · англ. Википедия':
   'V. K. Kokkinaki flew the first Il-14 prototype on 13 July 1950; the flight lasted 15 minutes because the de-icing heat exchangers overheated. English Wikipedia gives a different first-flight date, 1 October 1950; the Russian Wikipedia date, which names the pilot, is used here. Russian Wikipedia · English Wikipedia',
 'Серию начал Ташкентский завод № 84 в 1954 году, затем к нему подключился московский завод № 30; в СССР построили 1 065 самолётов до 1958 года. Ещё 203 выпустила чехословацкая Avia и 80 — Дрезденский завод в ГДР. Регулярные рейсы Ил-14П начались 30 ноября 1954 года. Ру-Википедия, раздел «Производство», «Эксплуатация»':
   'Tashkent Plant No. 84 started production in 1954, later joined by Moscow Plant No. 30; 1,065 were built in the USSR up to 1958. Avia in Czechoslovakia built another 203, and the Dresden plant in East Germany 80. Scheduled Il-14P flights began on 30 November 1954. Russian Wikipedia, Production and Operation sections',
 'До начала 1960-х Ил-14П и Ил-14М были основными самолётами магистральных линий «Аэрофлота». С середины 1960-х их сменял Ан-24, а Ил-14 перешли на местные линии, в Арктику и Антарктиду: с дополнительными баками они связывали антарктические станции, удалённые до 4 000 км, и вели ледовую разведку. Ру-Википедия, раздел «Эксплуатация»':
   'Until the early 1960s the Il-14P and Il-14M were Aeroflot’s main trunk-route aircraft. From the mid-1960s the An-24 replaced them, and the Il-14s moved to local routes, the Arctic and Antarctica: with extra tanks they linked Antarctic stations up to 4,000 km apart and flew ice reconnaissance. Russian Wikipedia, Operation section',
 'Источник: лётные данные — англ. Википедия, «Ilyushin Il-14», раздел Specifications (по Gunston B. The Osprey Encyclopedia of Russian Aircraft, 1995). Выпуск — ру-Википедия, «Ил-14», раздел «Производство» (версия 156461839): 1 348, из них СССР 1 065, Чехословакия 203, ГДР 80.':
   'Source: performance from English Wikipedia, “Ilyushin Il-14”, Specifications section (after Gunston B., The Osprey Encyclopedia of Russian Aircraft, 1995). Production from Russian Wikipedia, “Il-14”, Production section (revision 156461839): 1,348, of which USSR 1,065, Czechoslovakia 203, East Germany 80.',
 # Ту-104
 'Ту-104 — первый советский пассажирский самолёт с реактивными двигателями и второй в мире серийный реактивный лайнер после британского Comet. Создан в ОКБ А. Н. Туполева на основе бомбардировщика Ту-16.':
   'The Tu-104 was the first Soviet jet airliner and the world’s second production jet airliner after the British Comet. It was developed by the A. N. Tupolev Design Bureau from the Tu-16 bomber.',
 'Постановление о проектировании реактивного пассажирского самолёта в ОКБ Туполева вышло 11 июня 1954 года, но наброски появились ещё при работе над бомбардировщиком Ту-16. От Ту-16 взяли крыло, оперение, гондолы двигателей и шасси, двигатель АМ-3 тоже остался прежним, поэтому разработка заняла мало времени. Ру-Википедия, «Ту-104», раздел «Разработка»':
   'The decree ordering the Tupolev bureau to design a jet airliner was issued on 11 June 1954, but sketches had appeared during work on the Tu-16 bomber. The wing, tail, engine nacelles and landing gear came from the Tu-16, and so did the AM-3 engine, so development was quick. Russian Wikipedia, “Tu-104”, Development section',
 'Первый полёт Ту-104 выполнил 17 июня 1955 года лётчик-испытатель Ю. Т. Алашеев. В 1956 году три Ту-104 прилетели в Лондон во время визита Н. С. Хрущёва, а 15 сентября 1956 года самолёт СССР-Л5415 выполнил первый регулярный рейс Москва — Омск — Иркутск. Ру-Википедия':
   'Test pilot Yu. T. Alasheyev made the Tu-104’s first flight on 17 June 1955. In 1956 three Tu-104s flew to London during N. S. Khrushchev’s visit, and on 15 September 1956 aircraft SSSR-L5415 flew the first scheduled service Moscow – Omsk – Irkutsk. Russian Wikipedia',
 'Крыло двухлонжеронное кессонной конструкции, стреловидность 35° по линии четвертей хорд, центроплан из сплава В95. Топливо — в мягких резиновых баках внутри крыла. Экипаж из пяти человек сидел в кабине, сходной с кабиной Ту-16, под полом салона были багажные отсеки. Ру-Википедия, раздел «Конструкция»':
   'The wing is a two-spar torsion box swept 35° at quarter chord, with a centre section of V95 alloy. Fuel is carried in flexible rubber tanks inside the wing. The five-person crew sat in a cockpit similar to the Tu-16’s, and there were baggage holds under the cabin floor. Russian Wikipedia, Design section',
 'Строили самолёт с 1955 по 1960 год: две машины — опытный завод № 156 в Москве, 48 — завод № 135 в Харькове, 59 — завод № 166 в Омске, 96 — завод № 22 в Казани. Ради Ту-104 в аэропортах удлиняли полосы и вводили спецмашины, самоходные трапы, регистрацию багажа. С пассажирских линий его сняли в марте 1979 года. Ру-Википедия, разделы «Производство» и «Эксплуатация» · англ. Википедия':
   'The aircraft was built from 1955 to 1960: two by experimental Plant No. 156 in Moscow, 48 by Plant No. 135 in Kharkiv, 59 by Plant No. 166 in Omsk and 96 by Plant No. 22 in Kazan. For the Tu-104 airports lengthened runways and introduced ground vehicles, self-propelled stairs and baggage check-in. It was withdrawn from passenger service in March 1979. Russian Wikipedia, Production and Operation sections · English Wikipedia',
 'Источник: лётные данные — англ. Википедия, «Tupolev Tu-104», раздел Specifications (там двигатели АМ-3М-500, то есть Ту-104Б; масса названа gross weight). Экипаж и выпуск — ру-Википедия, «Ту-104» (версия 156352421): командир, второй пилот, штурман, бортрадист, бортмеханик; заводы построили 2 + 48 + 59 + 96 самолётов. Викиданные дают 201, англ. статья — 201 и 204 в разных местах.':
   'Source: performance from English Wikipedia, “Tupolev Tu-104”, Specifications section (it lists AM-3M-500 engines, i.e. the Tu-104B; the weight is given as gross weight). Crew and production from Russian Wikipedia, “Tu-104” (revision 156352421): captain, co-pilot, navigator, radio operator, flight engineer; the plants built 2 + 48 + 59 + 96 aircraft. Wikidata gives 201, the English article 201 and 204 in different places.',
 # Ту-114
 'Ту-114 «Россия» — советский турбовинтовой дальнемагистральный пассажирский самолёт, спроектированный в 1955 году на основе бомбардировщика Ту-95. Серийные машины строил завод № 18 в Куйбышеве.':
   'The Tu-114 Rossiya is a Soviet long-haul turboprop airliner designed in 1955 on the basis of the Tu-95 bomber. Production aircraft were built by Plant No. 18 in Kuibyshev.',
 'Ту-114 проектировали с 1955 года на основе дальнего бомбардировщика Ту-95. Первый полёт состоялся 15 ноября 1957 года. Ру-Википедия (вводный абзац) · англ. Википедия':
   'The Tu-114 was designed from 1955 on the basis of the Tu-95 long-range bomber. Its first flight took place on 15 November 1957. Russian Wikipedia (lead) · English Wikipedia',
 'В 1960–1962 годах на Ту-114 установили серию мировых рекордов для турбовинтовых самолётов, в том числе 871,38 км/ч на замкнутом маршруте 1 000 км с нагрузкой (лётчик И. М. Сухомлин, 24 марта 1960 года). С тех пор Ту-114 называют самым быстрым самолётом с воздушными винтами. Англ. Википедия, раздел Records':
   'In 1960–1962 the Tu-114 set a series of world records for turboprop aircraft, including 871.38 km/h over a 1,000 km closed circuit with payload (pilot I. M. Sukhomlin, 24 March 1960). Since then the Tu-114 has been called the fastest propeller-driven aircraft. English Wikipedia, Records section',
 'Регулярные рейсы начались 24 апреля 1961 года на линии Внуково — Хабаровск. С 10 июля 1962 года Ту-114 летал в Гавану через Конакри, позже маршрут меняли; для этой линии три машины переделали в Ту-114Д с дополнительными баками. В 1967–1969 годах Ту-114 вместе с JAL обслуживал рейс Москва — Токио. Англ. Википедия, раздел Operational history':
   'Scheduled flights began on 24 April 1961 on the Vnukovo – Khabarovsk route. From 10 July 1962 the Tu-114 flew to Havana via Conakry, later by other routings; three aircraft were converted to the Tu-114D with extra tanks for this route. In 1967–1969 the Tu-114 flew Moscow – Tokyo jointly with JAL. English Wikipedia, Operational history section',
 'Серийные машины строил завод № 18 в Куйбышеве (ныне АО «Авиакор»), всего 32 серийных и один опытный. На базе Ту-114 создан самолёт дальнего радиолокационного обнаружения Ту-126. В 1977 году «Аэрофлот» вывел Ту-114 из эксплуатации, несколько машин летали в ВВС до 1991 года. Ру-Википедия (вводный абзац) · англ. Википедия · страница «Авиазаводы»':
   'Production aircraft were built by Plant No. 18 in Kuibyshev (now Aviakor), 32 production aircraft and one prototype. The Tu-126 airborne early warning aircraft was developed from the Tu-114. Aeroflot retired the Tu-114 in 1977; a few flew with the Air Force until 1991. Russian Wikipedia (lead) · English Wikipedia · “Aircraft plants” page',
 'Источник: лётные данные — англ. Википедия, «Tupolev Tu-114», раздел Specifications (по Gordon Y., Rigmant V. Tupolev Tu-114, 2007). Выпуск — вводный абзац ру-Википедии (32 серийных и один опытный). Годы серии в источниках расходятся: 1961–1965 (ру-Википедия), 1958–1963 (англ. Википедия), 1958–1964 (страница «Авиазаводы» по истории «Авиакора»).':
   'Source: performance from English Wikipedia, “Tupolev Tu-114”, Specifications section (after Gordon Y., Rigmant V., Tupolev Tu-114, 2007). Production from the Russian Wikipedia lead (32 production aircraft and one prototype). Sources disagree on the production years: 1961–1965 (Russian Wikipedia), 1958–1963 (English Wikipedia), 1958–1964 (“Aircraft plants” page, after the Aviakor history).',
 # Ту-124
 'Ту-124 — советский пассажирский самолёт для линий малой протяжённости на 44–56 пассажиров. Первый в мире крупносерийный пассажирский самолёт с двухконтурными турбореактивными двигателями.':
   'The Tu-124 is a Soviet short-haul airliner for 44–56 passengers. It was the world’s first large-series airliner with turbofan engines.',
 'Ту-124 разрабатывали как уменьшенный Ту-104 для линий, связывающих Москву с крупными городами при полёте до часа, вместо устаревших Ил-14 и Ли-2. В отличие от Ту-104, которому нужна полоса не короче 2 500 м, новый самолёт должен был работать на небольших аэродромах. Ру-Википедия (вводный абзац)':
   'The Tu-124 was designed as a scaled-down Tu-104 for routes linking Moscow with large cities within an hour’s flight, replacing the obsolete Il-14 and Li-2. Unlike the Tu-104, which needed a runway of at least 2,500 m, the new aircraft had to operate from small airfields. Russian Wikipedia (lead)',
 'Опытный самолёт СССР-45000 поднялся в марте 1960 года в Жуковском (в англ. статье указаны и 29, и 24 марта), второй опытный — в июне. Поставки «Аэрофлоту» начались в августе 1962 года, а 2 октября 1962 года прошёл первый регулярный рейс Москва — Таллин. Англ. Википедия':
   'The prototype SSSR-45000 flew in March 1960 at Zhukovsky (the English article gives both 29 and 24 March), the second prototype in June. Deliveries to Aeroflot began in August 1962, and the first scheduled flight, Moscow – Tallinn, took place on 2 October 1962. English Wikipedia',
 'Главная новинка — экономичные двухконтурные двигатели Д-20П, созданные в ОКБ-19 П. А. Соловьёва. Ру-Википедия называет Ту-124 одним из первых пассажирских самолётов с такими двигателями после американских DC-8-40 и Boeing 707-120B и первым крупносерийным. Ру-Википедия (вводный абзац) · англ. Википедия':
   'The main innovation was the economical D-20P turbofans from P. A. Solovyov’s OKB-19. Russian Wikipedia calls the Tu-124 one of the first airliners with such engines, after the American DC-8-40 and Boeing 707-120B, and the first built in large numbers. Russian Wikipedia (lead) · English Wikipedia',
 'Самолёт выпускал Харьковский завод № 135 до 1965 года, когда на смену пришёл Ту-124А, получивший название Ту-134. Последние двенадцать Ту-124 «Аэрофлот» списал 21 января 1980 года. Англ. Википедия · ру-Википедия, «Ту-134» · страница «Авиазаводы»':
   'Kharkiv Plant No. 135 built the aircraft until 1965, when it was succeeded by the Tu-124A, renamed Tu-134. Aeroflot retired its last twelve Tu-124s on 21 January 1980. English Wikipedia · Russian Wikipedia, “Tu-134” · “Aircraft plants” page',
 'Источник: англ. Википедия, «Tupolev Tu-124», раздел Specifications (по Gordon Y., Komissarov D. Tupolev Tu-124, 2002), характеристики даны для 56-местного варианта. Выпуск: 164 по англ. статье, 165 по Викиданным. Дата первого полёта в англ. статье указана и как 29, и как 24 марта 1960 года.':
   'Source: English Wikipedia, “Tupolev Tu-124”, Specifications section (after Gordon Y., Komissarov D., Tupolev Tu-124, 2002), figures for the 56-seat version. Number built: 164 per the English article, 165 per Wikidata. The English article gives the first flight as both 29 and 24 March 1960.',
 # Ту-134
 'Ту-134 — советский пассажирский самолёт для линий малой и средней протяжённости, глубокая модификация Ту-124 с двигателями в хвостовой части фюзеляжа. Один из самых массовых советских пассажирских самолётов: построено 854 машины.':
   'The Tu-134 is a Soviet short- and medium-haul airliner, a deep redesign of the Tu-124 with engines on the rear fuselage. It was one of the most numerous Soviet airliners: 854 were built.',
 'В начале 1960-х на местных линиях летали поршневые Ил-14, а нужен был реактивный самолёт на 40 с лишним мест с дальностью до 2 000 км для коротких полос. 1 августа 1960 года вышло постановление о самолёте Ту-124А. Проект 1961 года стал глубокой переделкой Ту-124: фюзеляж удлинили, двигатели перенесли в хвост, оперение сделали Т-образным. Главным конструктором стал Л. Л. Селяков. Ру-Википедия, «Ту-134», раздел «История»':
   'In the early 1960s local routes were flown by piston Il-14s, but a jet for 40-plus passengers with a range of up to 2,000 km for short runways was needed. A decree on the Tu-124A was issued on 1 August 1960. The 1961 design was a deep redesign of the Tu-124: the fuselage was lengthened, the engines moved to the tail and a T-tail fitted. L. L. Selyakov became chief designer. Russian Wikipedia, “Tu-134”, History section',
 'Два опытных самолёта (СССР-45075 и 45076) построили в 1963 году, первый полёт состоялся 29 июля 1963 года. Обозначение Ту-134 дали в 1965 году, серийный выпуск в Харькове начался в 1966-м. В сентябре 1967 года прошёл первый коммерческий рейс Москва — Адлер, а в 1968 году первые машины получила восточногерманская «Interflug». Ру-Википедия':
   'Two prototypes (SSSR-45075 and 45076) were built in 1963, and the first flight took place on 29 July 1963. The designation Tu-134 was given in 1965, and series production in Kharkiv began in 1966. The first commercial flight, Moscow – Adler, took place in September 1967, and in 1968 the East German airline Interflug received the first aircraft. Russian Wikipedia',
 'Ту-134 стал первым советским реактивным самолётом, где тросовую проводку к рулю направления заменили жёсткими тягами с гидроусилителем. На первых сериях не было реверса тяги, и для торможения служил подфюзеляжный щиток, доставшийся от Ту-124, а также тормозные парашюты. Реверс появился на двигателях Д-30 II серии у Ту-134А. Ру-Википедия, разделы «Испытания» и «Конструкция»':
   'The Tu-134 was the first Soviet jet in which the cable run to the rudder was replaced by rigid push-rods with a hydraulic booster. Early batches had no thrust reversers; an underbelly airbrake inherited from the Tu-124 and brake parachutes were used for braking. Reversers arrived with the Series II D-30 engines on the Tu-134A. Russian Wikipedia, Testing and Design sections',
 'Всего с опытными и предсерийными машинами построено 854 самолёта, выпуск полностью прекратили в 1989 году. Последний пассажирский рейс Ту-134 в России выполнила 21 мая 2019 года авиакомпания «Алроса» по маршруту Иркутск — Мирный (англ. Википедия называет 22 мая). Ру-Википедия · англ. Википедия':
   'Including prototypes and pre-production aircraft, 854 were built, and production ended completely in 1989. The last Tu-134 passenger flight in Russia was operated by Alrosa on 21 May 2019 from Irkutsk to Mirny (English Wikipedia gives 22 May). Russian Wikipedia · English Wikipedia',
 'Источник: Ту-134А: длина, масса, места и дальность — ру-Википедия, «Ту-134», раздел «Начало эксплуатации и дальнейшая модернизация» (версия 153673606). Скорости, потолок, размах и тяга — англ. Википедия, «Tupolev Tu-134», раздел Specifications (общий для типа, версия не указана). Выпуск — вводный абзац ру-Википедии.':
   'Source: Tu-134A length, weight, seats and range from Russian Wikipedia, “Tu-134”, section on entry into service and later upgrades (revision 153673606). Speeds, ceiling, span and thrust from English Wikipedia, “Tupolev Tu-134”, Specifications section (for the type as a whole, version not stated). Production from the Russian Wikipedia lead.',
})
EN.update({
 'Англ. Википедия, «Mikoyan-Gurevich MiG-9» (прочитано 21.12.2026):': 'English Wikipedia, “Mikoyan-Gurevich MiG-9” (read 21.12.2026):',
 'Англ. Википедия, «Sukhoi Su-9» (прочитано 21.12.2026):': 'English Wikipedia, “Sukhoi Su-9” (read 21.12.2026):',
 'Англ. Википедия, «Ilyushin Il-10» (прочитано 21.12.2026):': 'English Wikipedia, “Ilyushin Il-10” (read 21.12.2026):',
 'Англ. Википедия, «Ilyushin Il-14» (прочитано 21.12.2026):': 'English Wikipedia, “Ilyushin Il-14” (read 21.12.2026):',
 'Англ. Википедия, «Tupolev Tu-104» (прочитано 21.12.2026):': 'English Wikipedia, “Tupolev Tu-104” (read 21.12.2026):',
 'Англ. Википедия, «Tupolev Tu-114» (прочитано 21.12.2026):': 'English Wikipedia, “Tupolev Tu-114” (read 21.12.2026):',
 'Англ. Википедия, «Tupolev Tu-124» (прочитано 21.12.2026):': 'English Wikipedia, “Tupolev Tu-124” (read 21.12.2026):',
 'Англ. Википедия, «Tupolev Tu-134» (прочитано 21.12.2026):': 'English Wikipedia, “Tupolev Tu-134” (read 21.12.2026):',
})

if __name__ == '__main__':
    p = os.path.join(sys.argv[1], 'i18n', 'en.json')
    d = json.load(open(p))
    n = 0
    for k, v in EN.items():
        if k not in d:
            d[k] = v; n += 1
    raw = open(p).read()
    one_line = '\n' not in raw.strip()
    open(p, 'w').write(json.dumps(d, ensure_ascii=False, separators=(',', ':')) if one_line else json.dumps(d, ensure_ascii=False, indent=1))
    print('added', n, 'of', len(EN))
