/* uzlytx.js — «Как это работает» на страницах техплакатов #uzly-N.
   Тексты сверены с источниками 22.12.2026; у каждой ссылки — страница PDF.
   Загружается из uzly26.js. Блок вставляется перед «Ещё по теме…». RU и EN хранятся здесь же (data-noi18n). */
(() => {
  const R = 'https://repo.ssau.ru/jspui/bitstream/123456789/';
  const B = {
    kor: [R + '57578/1/%d0%9a%d0%be%d1%80%d0%be%d0%bb%d1%8c%d0%ba%d0%be%d0%b2%20%d0%9e.%d0%9d.%20%d0%a3%d0%bf%d1%80%d0%b0%d0%b2%d0%bb%d0%b5%d0%bd%d0%b8%d0%b5%201973.pdf', 'Корольков О. Н. Управление самолётом: конспект лекций. Куйбышев: КуАИ, 1973', 0],
    mor: [R + '62648/1/62648_1984.pdf', 'Морозов Ю. М. Система управления самолёта Ту-154: учеб. пособие. Куйбышев: КуАИ, 1984', 0],
    kom: [R + '58320/1/%d0%9a%d0%be%d0%bc%d0%b0%d1%80%d0%be%d0%b2%20%d0%92.%d0%90.%20%d0%9a%d0%be%d0%bd%d1%81%d1%82%d1%80%d1%83%d0%ba%d1%86%d0%b8%d1%8f%20%d0%b8%20%d0%bf%d1%80%d0%be%d0%b5%d0%ba%d1%82%d0%b8%d1%80%d0%be%d0%b2%d0%b0%d0%bd%d0%b8%d0%b5.pdf', 'Комаров В. А. Конструкция и проектирование несущих поверхностей летательных аппаратов: учеб. пособие. Самара: СГАУ, 2002', 0],
    rez: [R + '38831/1/%d0%a0%d0%b5%d0%b7%d0%bd%d0%b8%d1%87%d0%b5%d0%bd%d0%ba%d0%be%20%d0%93.%d0%90.%20%d0%9a%d0%be%d0%bd%d1%81%d1%82%d1%80%d1%83%d0%b8%d1%80%d0%be%d0%b2%d0%b0%d0%bd%d0%b8%d0%b5.pdf', 'Конструирование самолётов: метод. указания / сост. Г. А. Резниченко. Самара: Самарский ун-т, 2017', 0],
    kyu: [R + '57580/1/%d0%9a%d0%be%d1%80%d0%be%d0%bb%d1%8c%d0%ba%d0%be%d0%b2%20%d0%9e.%20%d0%9d.%20%d0%ad%d1%81%d0%ba%d0%b8%d0%b7%d0%bd%d0%be%d0%b5%201981.pdf', 'Корольков О. Н., Юдкевич Б. А. Эскизное проектирование самолёта. Куйбышев: КуАИ, 1981', 0],
    dan: [R + '57330/1/%d0%94%d0%b0%d0%bd%d0%b8%d0%bb%d0%b8%d0%bd%20%d0%90.%d0%98.%20%d0%a2%d0%b5%d0%be%d1%80%d0%b8%d1%8f%20%d0%bf%d0%be%d0%bb%d0%b5%d1%82%d0%b0%201988.pdf', 'Данилин А. И. Теория полёта и конструкция самолёта: учеб. пособие. Куйбышев: КуАИ, 1988', 1],
    tuk: [R + '15505/1/%d0%a2%d1%83%d0%ba%d0%bc%d0%b0%d0%ba%d0%be%d0%b2%20%d0%92.%d0%9f.%20%d0%98%d1%81%d1%81%d0%bb%d0%b5%d0%b4%d0%be%d0%b2%d0%b0%d0%bd%d0%b8%d0%b5%20%d0%bc%d0%b5%d1%85%d0%b0%d0%bd%d0%b8%d0%b7%d0%bc%d0%b0%20%d1%88%d0%b0%d1%81%d1%81%d0%b8.pdf', 'Исследование механизма шасси: метод. указания / сост. В. П. Тукмаков, А. В. Суслин, Б. Б. Косенок. Самара: СГАУ, 2007', 0],
    faa: ['https://www.faa.gov/sites/faa.gov/files/regulations_policies/handbooks_manuals/aviation/amt_airframe_hb_vol_2.pdf', 'FAA. Aviation Maintenance Technician Handbook — Airframe, Vol. 2 (FAA-H-8083-31A), ch. 13', 242],
    fap: ['https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/amt_powerplant_handbook.pdf', 'FAA. Aviation Maintenance Technician Handbook — Powerplant (FAA-H-8083-32B)', 0],
  };
  // [книга, страница PDF (для FAA гл. 13 — номер N в «13-N», для Данилина — печатная), подпись страницы]
  const P = (b, p, lab) => [b, p, lab];

  /* Группы: общий текст для нескольких плакатов. ru/en — абзацы; s — источники; a — листы атласа. */
  const G = {
    gear: {
      ru: ['Опора шасси держит самолёт на земле и гасит удар при посадке. Главная её часть — амортизационная стойка: два цилиндра входят один в другой. Верхний закреплён на самолёте, нижний (шток) скользит в нём. Внизу жидкость, вверху сжатый воздух или азот. При ударе жидкость продавливается через отверстие между полостями, и энергия удара переходит в тепло.',
        'Шлиц-шарнир — два звена между цилиндрами — не даёт штоку провернуться и держит колёса по оси самолёта. Убираемая опора имеет ещё подкосы, цилиндр уборки и выпуска, замки убранного и выпущенного положения. Если основная система отказала, шасси выпускают аварийно: например, открывают замки, и нога выходит под собственным весом.'],
      en: ['A landing gear leg carries the aircraft on the ground and absorbs the landing impact. Its main part is the shock strut: two telescoping cylinders. The upper one is fixed to the aircraft, the lower one (the piston) slides inside it. The lower chamber holds hydraulic fluid, the upper one compressed air or nitrogen. On impact the fluid is forced through an orifice between the chambers and the impact energy is turned into heat.',
        'Torque links, two hinged arms between the cylinders, keep the piston from rotating and hold the wheels aligned with the aircraft. A retractable leg also has braces, a retraction actuator and up- and down-locks. If the main system fails, the gear is extended in an emergency way, for example by releasing the uplocks so that the leg falls into place under its own weight.'],
      s: [P('faa', 8, 'с. 13-8'), P('faa', 9, 'с. 13-9'), P('faa', 15, 'с. 13-15'), P('faa', 22, 'с. 13-22')], a: [11],
    },
    nose: {
      ru: ['Передняя опора на некоторых скоростях склонна к быстрым колебаниям колеса из стороны в сторону — шимми. Шлиц-шарнира для этого мало, поэтому ставят демпфер шимми: гидравлический гаситель между неподвижной и подвижной частями стойки.'],
      en: ['At certain speeds a nose gear tends to oscillate rapidly from side to side, which is called shimmy. Torque links are not enough to stop it, so a shimmy damper is fitted: a hydraulic damper between the fixed and moving parts of the strut.'],
      s: [P('faa', 32, 'с. 13-32')], a: [11],
    },
    shock: {
      ru: ['В амортизаторе жидкость при обжатии перетекает из нижней полости в верхнюю через отверстие. Во многих стойках в отверстие входит конусная игла: пока в отверстии тонкая часть иглы, жидкость идёт легко; дальше сечение уменьшается, и сопротивление растёт. Так скорость перетекания меняется по ходу штока, а энергия удара уходит в тепло. Вместо иглы бывает дозирующая трубка внутри стойки.'],
      en: ['When the strut is compressed, fluid flows from the lower chamber to the upper one through an orifice. Many struts have a tapered metering pin in the orifice: while its thin part is in the orifice the fluid passes easily, then the opening narrows and the resistance grows. The flow rate thus changes along the stroke and the impact energy is turned into heat. Some struts use an internal metering tube instead of a pin.'],
      s: [P('faa', 8, 'с. 13-8'), P('faa', 9, 'с. 13-9'), P('faa', 10, 'с. 13-10')], a: [11],
    },
    brake: {
      ru: ['Тяжёлому самолёту нужен многодисковый тормоз. В нём чередуются вращающиеся диски (роторы), связанные с колесом выступами по наружному краю, и неподвижные диски (статоры), посаженные на трубу тормоза. Гидравлика давит на поршни, пакет дисков сжимается, и трение останавливает колесо. Тепла выделяется много, поэтому роторы делают сегментными: так тепло быстрее отводится.',
        'Износ дисков проверяют по штифту — указателю износа: при нажатом тормозе измеряют, насколько он выступает из корпуса.'],
      en: ['A heavy aircraft needs a multiple-disc brake. Rotating discs (rotors), keyed to the wheel by tangs on their outer edge, alternate with stationary discs (stators) held by the torque tube. Hydraulic pressure pushes the pistons, the stack is squeezed and friction stops the wheel. Much heat is produced, so the rotors are segmented to get rid of it faster.',
        'Disc wear is checked by a wear indicator pin: with the brake applied, the length the pin protrudes from the housing is measured.'],
      s: [P('faa', 43, 'с. 13-43'), P('faa', 44, 'с. 13-44'), P('faa', 51, 'с. 13-51')], a: [],
    },
    bogie: {
      ru: ['Если на одной стойке больше двух колёс, их ставят на тележку. Несколько колёс распределяют вес самолёта по большей площади покрытия аэродрома.'],
      en: ['When a strut carries more than two wheels, they are mounted on a bogie. Several wheels spread the weight of the aircraft over a larger area of the runway surface.'],
      s: [P('faa', 5, 'с. 13-5'), P('faa', 6, 'с. 13-6')], a: [11],
    },
    retract: {
      ru: ['Ногу убирает и выпускает силовой цилиндр. Его шток через рычаг поворачивает стойку вокруг оси крепления, а складывающийся (ломающийся) подкос держит ногу в выпущенном положении. Механизм шасси считают как плоский механизм с одной степенью подвижности: одно движение штока однозначно задаёт положение всех звеньев. Ниши шасси закрывают створками; на многих самолётах у створок свои цилиндры, и клапаны очерёдности открывают их до выпуска ноги.'],
      en: ['The leg is retracted and extended by an actuator. Through a lever its rod turns the strut about the attachment axis, and a folding brace locks the leg in the extended position. A gear mechanism is analysed as a planar linkage with one degree of freedom: one stroke of the rod fixes the position of every link. Doors cover the wheel well; on many aircraft they have their own actuators, and sequence valves open them before the gear moves.'],
      s: [P('tuk', 5, 'с. 5–6'), P('faa', 21, 'с. 13-21'), P('faa', 15, 'с. 13-15')], a: [11],
    },
    springs: {
      ru: ['Если руль отклоняет гидроусилитель по необратимой схеме, лётчик не чувствует нагрузки на руле. Чтобы штурвал или педали «сопротивлялись», в проводку включают загрузочный механизм (загружатель). Самый простой — пружина: чем дальше отклонён рычаг, тем сильнее она сжата и тем больше усилие.',
        'Недостаток пружины — её усилие не зависит от скорости полёта: на малой скорости управление кажется тяжёлым, на большой — лёгким. Поэтому делают загружатели переменной жёсткости (три пружины, одна с предварительным натягом) с изломом характеристики и чёткой нейтралью. Механизм триммерного эффекта сдвигает точку крепления загружателя и снимает длительное усилие с рычага.'],
      en: ['When a rudder or elevator is driven by an irreversible hydraulic booster, the pilot feels no load from it. To make the control wheel or pedals resist, a feel unit (loading mechanism) is included in the linkage. The simplest one is a spring: the farther the lever moves, the more the spring is compressed and the greater the force.',
        'A spring has one drawback: its force does not depend on flight speed, so control feels heavy at low speed and light at high speed. Variable-rate units are therefore used (three springs, one of them preloaded) with a kink in the characteristic and a clear neutral. A trim-effect mechanism moves the attachment point of the feel unit and removes a steady force from the lever.'],
      s: [P('kor', 62, 'с. 62–65')], a: [24],
    },
    wiring: {
      ru: ['Система управления — это командные рычаги в кабине (штурвал, педали), органы управления (руль высоты, руль направления, элероны) и проводка между ними. Проводка бывает гибкой — стальные тросы диаметром 4–8 мм на роликах, с натяжением тендерами, — и жёсткой — тяги и качалки. На тяжёлых и скоростных самолётах обычно жёсткая проводка; бывает и смешанная.',
        'Рычаги связаны с рулями так, чтобы движение отвечало рефлексам лётчика: штурвал «на себя» — самолёт поднимает нос, вправо — правый крен, правая педаль вперёд — разворот вправо.'],
      en: ['A flight control system consists of the flight-deck controls (control wheel, pedals), the control surfaces (elevator, rudder, ailerons) and the linkage between them. The linkage can be flexible, steel cables 4–8 mm in diameter running over pulleys and tensioned by turnbuckles, or rigid, push-pull rods and bellcranks. Heavy and fast aircraft usually have rigid linkage; mixed linkage is also used.',
        'Controls are connected so that their movement matches the pilot’s reflexes: pulling the wheel raises the nose, turning it right gives a right bank, pushing the right pedal turns the aircraft right.'],
      s: [P('kor', 8, 'с. 8–10'), P('kor', 14, 'с. 14–16')], a: [20, 21],
    },
    spoil: {
      ru: ['Интерцепторы — щитки на верхней поверхности крыла. Отклоняясь вверх, они уменьшают подъёмную силу на своей половине крыла. Работая вместе с элероном, они помогают создавать крен: так можно уменьшить элероны и усилия управления, освободить размах под закрылки и меньше закручивать крыло.'],
      en: ['Spoilers are panels on the upper surface of the wing. When raised they reduce the lift on their half of the wing. Working together with an aileron they help to roll the aircraft: the ailerons and control forces can then be smaller, more span is left for flaps and the wing is twisted less.'],
      s: [P('kor', 9, 'с. 9'), P('kor', 27, 'с. 27')], a: [20, 25],
    },
    boost: {
      ru: ['Гидроусилитель (бустер) стоит между проводкой и рулём. Лётчик двигает только золотник, а руль отклоняет шток силового цилиндра, который следит за золотником.',
        'При обратимой схеме часть шарнирного момента руля передаётся на рычаг, и лётчик чувствует нагрузку; при отказе гидросистемы можно перейти на ручное управление: золотник запирают, а полости цилиндра соединяют через клапан кольцевания. При необратимой схеме все усилия от руля воспринимает гидроусилитель, на рычаг они не приходят. Поэтому нужен загрузочный механизм, зато управление возможно на любых скоростях, а руль можно не балансировать аэродинамически.'],
      en: ['A hydraulic booster sits between the control linkage and the control surface. The pilot moves only the control valve, and the surface is driven by the rod of the actuator, which follows the valve.',
        'In a reversible arrangement part of the hinge moment is passed back to the control lever, so the pilot feels the load; if hydraulics fail, manual control is possible: the valve is locked and the two chambers of the cylinder are connected through a bypass valve. In an irreversible arrangement the booster takes all the loads from the surface and none reach the lever. A feel unit is therefore needed, but the aircraft can be controlled at any speed and the surface needs no aerodynamic balance.'],
      s: [P('kor', 52, 'с. 52'), P('kor', 54, 'с. 54'), P('kor', 61, 'с. 61–62')], a: [23],
    },
    hyd: {
      ru: ['Чаще всего отказ управления связан с отказом питания гидроусилителей. Поэтому, если ручного аварийного управления нет, каждый гидроусилитель питают как минимум от двух независимых гидросистем, а их насосы ставят на разные двигатели. На случай остановки всех двигателей предусматривают аварийный насос с электроприводом от аккумуляторов или от выдвижной ветрянки.'],
      en: ['Flight control failures are most often caused by loss of power to the boosters. So, if there is no manual back-up, each booster is supplied by at least two independent hydraulic systems, and their pumps are mounted on different engines. In case all engines stop, an emergency pump is provided, driven electrically from batteries or by a deployable ram-air turbine.'],
      s: [P('kor', 117, 'с. 117')], a: [23],
    },
    fuel: {
      ru: ['Топливная система разобрана на листе 31 атласа: баки, насосы, трубопроводы и подача топлива к двигателям. Топливо — большая часть массы самолёта, поэтому порядок его выработки влияет на центровку (лист 32).'],
      en: ['The fuel system is covered on atlas sheet 31: tanks, pumps, lines and fuel feed to the engines. Fuel is a large part of the aircraft mass, so the order in which it is used affects the centre of gravity (sheet 32).'],
      s: [P('kyu', 34, 'с. 34–37')], a: [31, 32],
    },
    stab: {
      ru: ['Балансировать самолёт по тангажу можно не только триммером, но и переставным стабилизатором: дополнительный привод меняет угол его установки, и самолёт летит сбалансированным при нулевом усилии на штурвале.'],
      en: ['Pitch trim can be provided not only by a trim tab but also by an adjustable stabilizer: an extra actuator changes its incidence and the aircraft flies trimmed with zero force on the control wheel.'],
      s: [P('kor', 8, 'с. 8–9'), P('kor', 25, 'с. 25')], a: [18, 20],
    },
    stop: {
      ru: ['На стоянке ветер может бросать рули и повредить их, поэтому система управления должна иметь механизм стопорения рулей. Требования: управление стопором централизованное, из кабины экипажа, и блокировка, которая не даёт взлететь с застопоренным управлением.'],
      en: ['On the ground, wind can slam the control surfaces and damage them, so the control system must have a gust lock. The requirements: the lock is controlled centrally from the flight deck, and an interlock prevents take-off with the controls locked.'],
      s: [P('kor', 18, 'с. 18')], a: [20],
    },
    trim: {
      ru: ['Длительные балансировочные усилия утомляют лётчика, поэтому их снимают полностью. Для этого на рулях ставят триммеры: лётчик отклоняет триммер в сторону, противоположную рулю, пока его сила не уравновесит шарнирный момент. Если руль отклоняет гидроусилитель, усилие на рычаге создаёт загружатель, и тогда вместо триммера ставят механизм триммерного эффекта — электропривод, который сдвигает точку крепления загружателя.'],
      en: ['Steady trim forces tire the pilot, so they are removed completely. Trim tabs are used for this: the pilot deflects the tab opposite to the control surface until its force balances the hinge moment. When the surface is driven by a booster, the force on the lever comes from a feel unit, and a trim-effect mechanism is used instead of a tab: an electric actuator that moves the attachment point of the feel unit.'],
      s: [P('kor', 24, 'с. 24–25'), P('kor', 64, 'с. 64')], a: [24],
    },
    column: {
      ru: ['У Ан-124 колонка служит двум каналам сразу. Лётчик наклоняет её вперёд или назад, и движение уходит в проводку руля высоты. Он поворачивает штурвал (11), и движение уходит в проводку элеронов.',
        'Поворот штурвала спускается внутри колонки. Карданные валы (21, 23, 14) вращаются в изогнутой головке и трубе, поэтому наклон колонки не мешает повороту штурвала. Внизу вал поворачивает качалку (1) рычажного редуктора. Через качалку (2) и серьгу (3) движение приходит на качалку (4). При равных плечах L и R она отклоняется на угол вдвое меньше: α/2 вместо α.',
        'Тяга с датчиком усилий (6) измеряет, с какой силой лётчик действует на колонку. Вибратор (9) предупреждает о приближении к сваливанию: электродвигатель (31) через шестерни (32, 33) вращает груз (35), и штурвал дрожит.'],
      en: ['On the An-124 the column serves two channels at once. The pilot moves it fore and aft, and the motion goes to the elevator linkage. Turning the wheel (11) sends motion to the aileron linkage.',
        'Wheel rotation is carried down inside the column. Universal-joint shafts (21, 23, 14) turn inside the bent head and the tube, so tilting the column does not hinder turning the wheel. At the bottom the shaft turns crank (1) of the lever reducer. Through crank (2) and shackle (3) the motion reaches crank (4). With equal arms L and R it turns through half the angle: α/2 instead of α.',
        'The rod with a force sensor (6) measures how hard the pilot acts on the column. The stick shaker (9) warns of an approaching stall: an electric motor (31) spins a weight (35) through gears (32, 33), and the wheel shakes.'],
      s: [P('kor', 11, 'с. 11–13')], a: [22],
    },
    hilift: {
      ru: ['Предкрылок и щелевой закрылок образуют щель, через которую воздух перетекает с нижней поверхности крыла на верхнюю и сдувает пограничный слой. Предкрылок за счёт этого увеличивает критический угол атаки. Закрылок увеличивает кривизну профиля и подъёмную силу при тех же углах атаки, но критический угол атаки уменьшает.'],
      en: ['A slat or a slotted flap forms a slot through which air flows from the lower wing surface to the upper one and blows away the boundary layer. A slat thereby increases the stalling angle of attack. A flap increases the camber and the lift at the same angle of attack, but reduces the stalling angle.'],
      s: [P('dan', 32, 'с. 32–33')], a: [10],
    },
    wing: {
      ru: ['Воздушная нагрузка сначала действует на обшивку. Через заклёпки она переходит на стрингеры, стрингеры передают её на нервюры, а нервюры — на стенки лонжеронов. Стенка лонжерона работает на сдвиг и передаёт перерезывающую силу к борту фюзеляжа; пояса лонжеронов работают на растяжение и сжатие от изгиба.',
        'Изгибающие моменты левой и правой консолей обычно уравновешиваются на центроплане. У тяжёлых самолётов центроплан примерно в десять раз жёстче фюзеляжа в зоне стыка, поэтому стык крыла с фюзеляжем — одно из самых нагруженных мест планера.'],
      en: ['The air load first acts on the skin. Through the rivets it passes to the stringers, the stringers pass it to the ribs, and the ribs to the spar webs. A spar web works in shear and carries the shear force to the fuselage side; the spar caps carry tension and compression from bending.',
        'The bending moments of the left and right outer wings are usually balanced in the centre section. On heavy aircraft the centre section is about ten times stiffer than the fuselage at the joint, so the wing-to-fuselage joint is one of the most heavily loaded places of the airframe.'],
      s: [P('kom', 23, 'с. 23–25'), P('kom', 33, 'с. 33'), P('kom', 63, 'с. 63–65')], a: [14, 15, 16, 17],
    },
    console: {
      ru: ['Консоль — внешняя часть крыла. Воздушная нагрузка с облицовки (6) собирается на стрингеры (5), со стрингеров — на нервюры (3), с нервюр — на стенки лонжеронов (1, 2). Лонжероны несут её к корню, к стыку со следующей частью крыла. Изгибающий момент у законцовки мал и растёт к корню.',
        'Элерон (10–12) навешен на задний лонжерон (2). Каждый узел навески (14) передаёт на крыло сосредоточенную силу. В таких местах ставят усиленные нервюры: они распределяют силу по конструкции крыла. Качалка (15) поворачивает элерон. Триммер-флетнер (13) стоит на его корневой части.',
        'Носок (7) съёмный, он крепится винтами к полке переднего лонжерона: это видно на сечении Б-Б. Концевой обтекатель крепится к нервюре № 41, сечение А-А.'],
      en: ['This is the outer part of the wing. The air load is collected from the skin (6) by the stringers (5), passes to the ribs (3) and then to the webs of the spars (1, 2). The spars carry it to the root, to the joint with the next part of the wing. The bending moment is small near the tip and grows towards the root.',
        'The aileron (10–12) is hinged on the rear spar (2). Each hinge fitting (14) puts a concentrated force on the wing. Reinforced ribs are used at such places to spread the force through the wing structure. The bellcrank (15) turns the aileron. The servo trim tab (13) is on its root section.',
        'The leading edge (7) is detachable and is screwed to the flange of the front spar, as section Б-Б shows. The tip fairing is attached to rib 41, section А-А.'],
      s: [P('kom', 24, 'с. 24–26'), P('kom', 34, 'с. 34–35')], a: [14, 15, 16],
    },
    center: {
      ru: ['Центроплан — средняя часть крыла, к которой с двух сторон пристыкованы следующие части. Между передним (1) и задним (2) лонжеронами стоят нервюры (3), сверху и снизу лежат панели (4, 5). Подъёмная сила изгибает левую и правую половины крыла вверх. Эти изгибающие моменты встречаются в центроплане и уравновешивают друг друга. В фюзеляж уходит в основном перерезывающая сила.',
        'К этому центроплану крепятся двигатели (9) и главные опоры шасси (10). Их сосредоточенные силы принимают усиленные нервюры и лонжероны. С соседней частью крыла центроплан соединён профилями разъёма (8) и стыковочными болтами (11).',
        'Центроплан намного жёстче фюзеляжа. В пособии В. А. Комарова для тяжёлого самолёта названа разница примерно в десять раз: панели центроплана толщиной 20–25 мм, обшивка фюзеляжа 2–3 мм. Из-за этого шпангоуты, жёстко связанные с центропланом, вынуждены деформироваться вместе с ним, и напряжения в стыке растут.'],
      en: ['The centre section is the middle part of the wing, with the next parts joined to it on both sides. Ribs (3) stand between the front (1) and rear (2) spars, and panels (4, 5) cover the top and bottom. Lift bends the left and right halves of the wing upwards. These bending moments meet in the centre section and balance each other. It is mainly the shear force that passes to the fuselage.',
        'The engines (9) and the main landing gear (10) are attached to this centre section. Their concentrated forces are taken by reinforced ribs and by the spars. Joint profiles (8) and bolts (11) connect the centre section to the next part of the wing.',
        'A centre section is much stiffer than the fuselage. V. A. Komarov’s textbook gives a difference of about ten times for a heavy aircraft: centre section panels 20–25 mm thick, fuselage skin 2–3 mm. Frames rigidly joined to the centre section therefore have to deform together with it, and stresses at the joint rise.'],
      s: [P('kom', 35, 'с. 35'), P('kom', 63, 'с. 63–64')], a: [17],
    },
    detail: {
      ru: ['Плакат показывает, как конструктор проектирует отдельную деталь — кронштейн или качалку. Сначала деталь уравновешивают: из условия равновесия всех сил находят силы в точках крепления и в местах присоединения тяг. Способ уравновешивания определяет, как будут работать болты и подшипники. Потом сравнивают варианты конструктивно-силовой схемы детали: по расчётной схеме, технологичности, способу изготовления и материалу.'],
      en: ['The poster shows how a designer works out a single part, a bracket or a bellcrank. First the part is balanced: from the equilibrium of all forces the loads at the attachment points and at the rod connections are found. The way it is balanced decides how the bolts and bearings will work. Then structural variants of the part are compared: by design model, ease of manufacture, production method and material.'],
      s: [P('rez', 11, 'с. 11'), P('rez', 14, 'с. 14'), P('rez', 17, 'с. 17–19')], a: [15],
    },
    tail: {
      ru: ['Оперение проектируют теми же методами, что и крыло, но нагрузки у него свои. Их делят на три группы: уравновешивающие, манёвренные и нагрузки в неспокойном воздухе. При резком отклонении руля в начале манёвра больше всего нагружены узлы навески руля и задний лонжерон.'],
      en: ['The tail is designed by the same methods as the wing, but its loads are different. They fall into three groups: balancing loads, manoeuvring loads and gust loads. When a control surface is deflected sharply at the start of a manoeuvre, the surface hinges and the rear spar carry the most load.'],
      s: [P('kom', 60, 'с. 60–62')], a: [18],
    },
    layout: {
      ru: ['Компоновка пассажирского самолёта решает, где разместить экипаж, пассажиров, багаж, оборудование и топливо, и как силы от них передаются на планер. Число мест прямо задаёт массу коммерческой нагрузки: при проектировании берут 75 кг на пассажира и 20–30 кг багажа на магистральных самолётах (10 кг на местных линиях).'],
      en: ['The layout of a passenger aircraft decides where the crew, passengers, baggage, equipment and fuel go and how their loads reach the airframe. The number of seats directly sets the payload: design figures are 75 kg per passenger and 20–30 kg of baggage on mainline aircraft (10 kg on local routes).'],
      s: [P('kyu', 25, 'с. 25'), P('kyu', 34, 'с. 34')], a: [7, 32],
    },
    joints: {
      ru: ['Фюзеляж делают из нескольких частей, которые стыкуют по разъёмам. Технологические разъёмы делят планер на части, которые изготавливают и собирают отдельно. Эксплуатационные разъёмы фюзеляжа, крыла и оперения показывают на чертеже общего вида самолёта.'],
      en: ['A fuselage is made of several sections joined at splices. Production joints divide the airframe into sections that are made and assembled separately. The service joints of the fuselage, wing and tail are shown on the general arrangement drawing.'],
      s: [P('kyu', 38, 'с. 38')], a: [7, 8],
    },
    flight: {
      ru: ['Скорости горизонтального полёта находят по двум кривым: потребной тяги (сколько тяги нужно на каждой скорости) и располагаемой тяги двигателей. Там, где кривые пересекаются, — максимальная скорость; там, где потребная тяга наименьшая, — наивыгоднейшая скорость. Взлёт и посадку рассматривают отдельно.'],
      en: ['Level flight speeds are found from two curves: thrust required (how much thrust each speed needs) and thrust available from the engines. Where the curves cross is the maximum speed; where thrust required is lowest is the best (minimum-thrust) speed. Take-off and landing are treated separately.'],
      s: [P('dan', 42, 'с. 42–43'), P('dan', 51, 'с. 51–52')], a: [27],
    },
  };

  /* Плакаты: группа, уточнение к плакату (ru/en) и вопрос (ru/en + подсказка). */
  const X = {
    10: ['hilift', ['На плакате — внутренний предкрылок Ту-154 с подъёмниками и рельсами, по которым он выдвигается вперёд.', 'The poster shows the inner slat of the Tu-154 with the actuators and the tracks along which it extends.'], ['Почему предкрылок увеличивает критический угол атаки, а закрылок его уменьшает?', 'Why does a slat increase the stalling angle while a flap reduces it?']],
    18: ['tail', ['На плакате — оперение Ил-28: киль, стабилизатор и их характеристики.', 'The poster shows the Il-28 tail: fin, stabilizer and their data.'], ['Какие элементы оперения сильнее всего нагружены в начале манёвра?', 'Which parts of the tail are loaded most at the start of a manoeuvre?']],
    21: ['tail', ['На плакате — характеристики оперения Як-26.', 'The poster gives the tail data of the Yak-26.'], ['На какие три группы делят нагрузки на оперение?', 'Into which three groups are tail loads divided?']],
    23: ['flight', ['На плакате — лётные данные Ил-28. Подробно о самолёте — на его странице.', 'The poster gives the flight performance of the Il-28. More on the aircraft page.'], ['Как по кривым тяг найти максимальную скорость горизонтального полёта?', 'How is the maximum level speed found from the thrust curves?'], 'il-28'],
    24: ['gear', ['На плакате — основная опора Ту-154 с тележкой.', 'The poster shows the Tu-154 main gear leg with its bogie.'], ['Что удерживает шток амортизатора от проворота?', 'What keeps the shock strut piston from rotating?'], 'tu-154'],
    25: ['nose', ['На плакате — передняя стойка шасси Ту-154: вид спереди, разрезы и положение в нише.', 'The poster shows the Tu-154 nose gear: front view, sections and the leg in its well.'], ['Зачем на передней опоре демпфер шимми, если есть шлиц-шарнир?', 'Why does a nose gear need a shimmy damper if it already has torque links?'], 'tu-154'],
    26: ['gear', ['На плакате — основная опора МиГ-23. Выше на странице — схема с номерами и задание.', 'The poster shows the MiG-23 main gear leg. The numbered diagram and a task are above.'], ['Что из обозначенного на схеме двигает ногу, а что только фиксирует её положение?', 'Which of the numbered parts moves the leg and which only locks it?'], 'mig-23'],
    27: ['gear', ['На плакате — узлы основной опоры Су-9, ось колеса и тормоз.', 'The poster shows the Su-9 main gear units, wheel axle and brake.'], ['Куда уходит энергия удара при посадке?', 'Where does the landing impact energy go?']],
    28: ['gear', ['На плакате — основная опора P-63: колесо с тормозом в разрезе и червячный механизм уборки и выпуска, который вращает электромотор; для аварийного выпуска есть ручная лебёдка.', 'The poster shows the P-63 main gear: a section of the wheel and brake and the worm-gear retraction mechanism driven by an electric motor; a hand winch serves for emergency extension.'], ['Что заполняет верхнюю и нижнюю полости амортизатора?', 'What fills the upper and lower chambers of the shock strut?'], 'p-63'],
    29: ['gear', ['На плакате — основная опора МиГ-9.', 'The poster shows the MiG-9 main gear leg.'], ['Как выпустить шасси, если основная система уборки и выпуска отказала?', 'How can the gear be extended if the main retraction system has failed?']],
    31: ['retract', ['На плакате — основная опора Ил-10 и её кинематика: нога выпущена и убрана.', 'The poster shows the Il-10 main gear and its kinematics, extended and retracted.'], ['Сколько степеней подвижности у механизма уборки и что это значит?', 'How many degrees of freedom does the retraction linkage have, and what does that mean?']],
    32: ['springs', ['На плакате — пружинная тяга руля высоты и график её характеристики. На Ту-154 пружинные тяги включены и в проводку элеронов: они сохраняют поперечное управление, если один элерон заклинило или отказал его рулевой привод.', 'The poster shows the elevator spring rod and its characteristic. On the Tu-154 spring rods are also fitted in the aileron linkage: they keep roll control if one aileron jams or its actuator fails.'], ['Чем пружинная загрузка неудобна на большой скорости полёта?', 'What is wrong with plain spring feel at high speed?'], null, [P('mor', 31, 'с. 31')]],
    33: ['springs', ['На плакате — пружинная тяга элеронов: пружинный механизм, шток с наконечником и график. На Ту-154 такие тяги сохраняют управление креном, если один элерон заклинило или отказал его рулевой привод.', 'The poster shows the aileron spring rod: spring unit, rod end and characteristic. On the Tu-154 such rods keep roll control if one aileron jams or its actuator fails.'], ['Почему пружинная тяга помогает при заклинивании одного элерона?', 'Why does a spring rod help when one aileron jams?'], 'tu-154', [P('mor', 31, 'с. 31')]],
    34: ['springs', ['На плакате — взлётно-посадочный пружинный загружатель руля высоты и его характеристика.', 'The poster shows the take-off and landing spring feel unit of the elevator and its characteristic.'], ['Что даёт излом на характеристике загружателя?', 'What does the kink in the feel unit characteristic give?']],
    35: ['springs', ['На плакате — полётный загружатель руля направления. На Ту-154 он подключается автоматически при уборке закрылков, примерно за 13 секунд.', 'The poster shows the in-flight rudder feel unit. On the Tu-154 it is engaged automatically when the flaps are retracted, in about 13 seconds.'], ['Зачем после уборки закрылков подключают более жёсткий загружатель руля направления?', 'Why is a stiffer rudder feel unit engaged after the flaps are retracted?'], 'tu-154', [P('mor', 29, 'с. 29')]],
    36: ['springs', ['На плакате — взлётно-посадочный загружатель руля направления. На Ту-154 механизм триммерного эффекта снимает нагрузку с педалей при отклонении руля до ±5°30′.', 'The poster shows the take-off and landing rudder feel unit. On the Tu-154 the trim-effect mechanism removes pedal force for rudder deflections up to ±5°30′.'], ['Как снять длительное усилие с педалей, если триммера на руле нет?', 'How is a steady pedal force removed if the rudder has no trim tab?'], 'tu-154', [P('mor', 29, 'с. 29')]],
    37: ['nose', ['На плакате — передняя опора шасси Ту-4 с двумя колёсами 950×350 мм и демпфером шимми. Натурный образец опоры есть в классе.', 'The poster shows the Tu-4 nose gear with two 950×350 mm wheels and a shimmy damper. A real nose gear of this type is in the classroom.'], ['Что такое шимми и чем его гасят?', 'What is shimmy and how is it damped?']],
    38: ['shock', ['На плакате — схема работы амортизатора главной ноги Ту-134: прямой и обратный ход.', 'The poster shows how the Tu-134 main gear shock absorber works on compression and extension.'], ['Зачем игла в отверстии амортизатора сделана конусной?', 'Why is the metering pin in the orifice tapered?']],
    39: ['brake', ['На плакате — тормозное колесо КТ-85/2 Ту-114: общий вид, разрез и указатель износа дисков.', 'The poster shows the KT-85/2 brake wheel of the Tu-114: general view, section and disc wear indicator.'], ['Как по указателю понять, что диски тормоза износились?', 'How does the indicator show that the brake discs are worn?']],
    40: ['gear', ['На плакате — основная нога шасси Ту-114, узел А и нога в нише.', 'The poster shows the Tu-114 main gear leg, detail A and the leg in its well.'], ['Зачем убираемой ноге замки выпущенного и убранного положения?', 'Why does a retractable leg need down- and up-locks?']],
    41: ['bogie', ['На плакате — тележка главной ноги Ту-124.', 'The poster shows the main gear bogie of the Tu-124.'], ['Почему на тяжёлом самолёте на одной стойке несколько колёс?', 'Why does a heavy aircraft have several wheels on one strut?']],
    42: ['gear', ['На плакате — стойка основной опоры Ан-124.', 'The poster shows a main gear strut of the An-124.'], ['Какая часть стойки закреплена на самолёте, а какая движется?', 'Which part of the strut is fixed to the aircraft and which moves?']],
    43: ['nose', ['На плакате — механизм распора передней ноги Ту-124: он держит ногу в выпущенном положении.', 'The poster shows the brace mechanism of the Tu-124 nose leg, which holds the leg extended.'], ['Что произойдёт с ногой, если распор не встанет в замок?', 'What happens to the leg if the brace does not lock?']],
    44: ['retract', ['На плакате — цилиндр подъёма и выпуска основного шасси Ту-104.', 'The poster shows the retraction and extension actuator of the Tu-104 main gear.'], ['Почему одного хода штока цилиндра достаточно, чтобы задать положение всей ноги?', 'Why is one stroke of the actuator rod enough to fix the position of the whole leg?']],
    45: ['shock', ['На плакате — амортизатор основной опоры Ан-124.', 'The poster shows the main gear shock absorber of the An-124.'], ['Во что превращается энергия удара в амортизаторе?', 'What does the impact energy turn into in a shock strut?']],
    46: ['bogie', ['На плакате — стабилизирующий амортизатор Ту-114: гаситель, который работает между стойкой и тележкой.', 'The poster shows the stabilizing damper of the Tu-114, working between the strut and the bogie.'], ['Зачем тележку соединяют со стойкой не только шарниром, но и гасителем?', 'Why is the bogie connected to the strut by a damper as well as a hinge?']],
    47: ['wiring', ['На плакате — управление рулём направления Ту-114.', 'The poster shows the rudder control of the Tu-114.'], ['Куда нужно нажать педаль, чтобы самолёт развернулся вправо?', 'Which pedal is pushed to turn the aircraft right?']],
    48: ['wiring', ['На плакате — схема управления элеронами Ту-114.', 'The poster shows the aileron control of the Tu-114.'], ['Чем жёсткая проводка лучше тросовой на тяжёлом самолёте?', 'Why is rigid linkage better than cables on a heavy aircraft?']],
    49: ['wiring', ['На плакате — общая схема управления Ту-114.', 'The poster shows the overall control system of the Tu-114.'], ['Назовите три части системы управления.', 'Name the three parts of a flight control system.']],
    50: ['wiring', ['На плакате — управление рулём высоты Ту-114.', 'The poster shows the elevator control of the Tu-114.'], ['Как должен двигаться штурвал, чтобы самолёт поднял нос?', 'How must the control wheel move to raise the nose?']],
    51: ['stab', ['На плакате — управление стабилизатором Ту-114.', 'The poster shows the stabilizer control of the Tu-114.'], ['Чем балансировка переставным стабилизатором отличается от балансировки триммером?', 'How does trimming with an adjustable stabilizer differ from trimming with a tab?']],
    52: ['stop', ['На плакате — управление стопорением рулей и элеронов Ту-114.', 'The poster shows the gust lock control of the Tu-114 control surfaces.'], ['Что не даст экипажу взлететь с застопоренными рулями?', 'What stops the crew from taking off with the controls locked?']],
    53: ['detail', ['На плакате — конструкция узла.', 'The poster shows the design of a structural joint.'], ['С чего начинают проектирование детали: с формы или с уравновешивания сил?', 'Where does designing a part start: with its shape or with balancing the forces?']],
    54: ['detail', ['На плакате — силовая схема и уравновешивание узла.', 'The poster shows the load layout and the balancing of a joint.'], ['Как способ уравновешивания влияет на работу болтов?', 'How does the way a part is balanced affect its bolts?']],
    55: ['fuel', ['На плакате — топливная система Ил-86.', 'The poster shows the fuel system of the Il-86.'], ['Почему важен порядок выработки топлива из разных баков?', 'Why does the order in which tanks are emptied matter?']],
    56: ['detail', ['На плакате — схема передачи усилий при уравновешивании узла.', 'The poster shows how forces are transmitted when a joint is balanced.'], ['Какие силы действуют на кронштейн в местах его крепления?', 'Which forces act on the bracket at its attachment points?']],
    57: ['wiring', ['На плакате — схема управления рулём направления Ан-124.', 'The poster shows the rudder control of the An-124.'], ['Зачем в тросовой проводке тендеры?', 'What are turnbuckles for in a cable linkage?']],
    58: ['wiring', ['На плакате — управление рулём направления Ту-154. Нагрузку на педалях создают загружатели, их работа показана на плакатах 34–36.', 'The poster shows the rudder control of the Tu-154. Pedal feel comes from the feel units shown on posters 34–36.'], ['Почему на Ту-154 нужны загружатели руля направления?', 'Why does the Tu-154 need rudder feel units?'], 'tu-154'],
    59: ['hyd', ['На плакате — размещение гидроагрегатов на Ил-86.', 'The poster shows where the hydraulic units are placed on the Il-86.'], ['Почему насосы разных гидросистем ставят на разные двигатели?', 'Why are the pumps of different hydraulic systems mounted on different engines?']],
    60: ['spoil', ['На плакате — управление средними интерцепторами Ту-154: лётчик выпускает их рукояткой, а тросы и качалки передают движение к рулевым приводам РП-59 в крыле.', 'The poster shows the control of the Tu-154 middle spoilers: the pilot extends them with a lever, and cables and bellcranks carry the motion to the RP-59 actuators in the wing.'], ['Чем управление средними интерцепторами отличается от управления элерон-интерцепторами (плакат 77)?', 'How does the control of the middle spoilers differ from that of the aileron-spoilers (poster 77)?'], 'tu-154', [P('mor', 61, 'с. 61')]],
    61: ['layout', ['На плакате — компоновка пассажирских кабин и багажных помещений Ил-18В на 84 места.', 'The poster shows the cabin and baggage layout of the Il-18V with 84 seats.'], ['Сколько коммерческой нагрузки дают 84 пассажира с багажом по 25 кг?', 'What payload do 84 passengers with 25 kg of baggage each give?']],
    62: ['column', ['На плакате — штурвальная колонка Ан-124: общий вид, карданная передача, вибратор и рычажный редуктор. Номера в тексте те же, что на листе.', 'The poster shows the An-124 control column: general view, shaft drive, stick shaker and lever reducer. Numbers in the text match the sheet.'], ['Какое движение колонки отклоняет руль высоты, а какое — элероны?', 'Which movement of the column deflects the elevator and which the ailerons?']],
    63: ['wiring', ['На плакате — схема управления рулём высоты Ан-124.', 'The poster shows the elevator control of the An-124.'], ['Что такое смешанная проводка и где её применяют?', 'What is mixed linkage and where is it used?']],
    64: ['retract', ['На плакате — створки отсеков шасси Ил-86.', 'The poster shows the landing gear doors of the Il-86.'], ['Чем створки, закрывающиеся после выпуска, отличаются от створок на самой ноге?', 'How do doors that close after extension differ from doors attached to the leg?']],
    65: ['wing', ['На плакате — средняя часть крыла Ту-124.', 'The poster shows the middle part of the Tu-124 wing.'], ['По какому пути воздушная нагрузка доходит от обшивки до лонжерона?', 'By what path does the air load travel from the skin to the spar?']],
    66: ['wing', ['На плакате — стыковка центроплана со средней частью крыла Ту-124.', 'The poster shows the joint between the centre section and the middle part of the Tu-124 wing.'], ['Почему в местах стыка частей крыла ставят усиленные нервюры?', 'Why are reinforced ribs placed where wing parts are joined?']],
    68: ['boost', ['На плакате — необратимая схема включения гидроусилителя с дифференциальной качалкой.', 'The poster shows an irreversible booster arrangement with a differential bellcrank.'], ['Что нужно добавить в проводку при необратимой схеме и почему?', 'What must be added to the linkage with an irreversible booster, and why?']],
    69: ['boost', ['На плакате — обратимая схема включения гидроусилителя.', 'The poster shows a reversible booster arrangement.'], ['Как лётчик управляет рулём при обратимой схеме, если гидросистема отказала?', 'How does the pilot move the surface in a reversible arrangement if the hydraulics fail?']],
    70: ['layout', ['На плакате — компоновка Ту-124 на 56 пассажирских мест.', 'The poster shows the Tu-124 layout with 56 passenger seats.'], ['Чем компоновка определяет массу коммерческой нагрузки?', 'How does the layout set the payload?']],
    71: ['springs', ['На плакате — центрирующие пружинные тяги Ан-124: они возвращают проводку в нейтральное положение.', 'The poster shows the centring spring rods of the An-124, which return the linkage to neutral.'], ['Почему рычаги управления должны сами возвращаться в нейтраль?', 'Why must the controls return to neutral by themselves?']],
    72: ['wing', ['На плакате — центроплан Ту-134.', 'The poster shows the centre section of the Tu-134.'], ['Где уравновешиваются изгибающие моменты левой и правой консолей?', 'Where are the bending moments of the left and right outer wings balanced?']],
    73: ['console', ['На плакате — консольная часть крыла от нервюры № 25 до нервюры № 41: лонжероны, стрингеры, съёмный носок и элерон из трёх частей с триммером-флетнером.', 'The poster shows the outer wing panel from rib 25 to rib 41: spars, stringers, a detachable leading edge and a three-part aileron with a servo trim tab.'], ['Элерон отклонили. Через какие детали его сила приходит на крыло?', 'The aileron is deflected. Which parts pass its force to the wing?']],
    74: ['center', ['На плакате — центроплан размахом 9,4 м: лонжероны, нервюры, панели, узлы крепления двигателей и главных опор шасси.', 'The poster shows a wing centre section with a span of 9.4 m: spars, ribs, panels, engine mounts and main gear attachment fittings.'], ['Подъёмная сила изгибает обе половины крыла вверх. Где уравновешиваются их изгибающие моменты?', 'Lift bends both halves of the wing upwards. Where are their bending moments balanced?']],
    75: ['joints', ['На плакате — технологические разъёмы передней части фюзеляжа Ту-124.', 'The poster shows the production joints of the Tu-124 forward fuselage.'], ['Чем технологический разъём отличается от эксплуатационного?', 'How does a production joint differ from a service joint?']],
    76: ['spoil', ['На плакате — управление элеронами и спойлерами Ил-86.', 'The poster shows the aileron and spoiler control of the Il-86.'], ['Почему на большом крыле элероны дополняют интерцепторами?', 'Why are ailerons supplemented by spoilers on a large wing?']],
    77: ['spoil', ['На плакате — управление элеронами и элерон-интерцепторами Ту-154. По регулировочным данным плаката элерон-интерцепторы отклоняются только вверх, до 45° при подъёме элерона на 20°; пока элерон поднят меньше чем на 8°, они неподвижны.', 'The poster shows the Tu-154 aileron and aileron-spoiler control. According to the rigging data on the poster, the aileron-spoilers deflect only upwards, up to 45° when the aileron is raised 20°; while the aileron is raised less than 8° they stay still.'], ['На каком крыле отклоняется элерон-интерцептор при крене вправо?', 'On which wing does the aileron-spoiler rise in a right roll?'], 'tu-154'],
    78: ['layout', ['На плакате — компоновка Ту-134 на 64 пассажирских места.', 'The poster shows the Tu-134 layout with 64 passenger seats.'], ['Сколько весит коммерческая нагрузка 64 пассажиров с багажом по 20 кг?', 'What is the payload of 64 passengers with 20 kg of baggage each?']],
    79: ['spoil', ['На плакате — управление элеронами и интерцепторами-элеронами Ан-124.', 'The poster shows the aileron and roll-spoiler control of the An-124.'], ['Что делает интерцептор с подъёмной силой своей половины крыла?', 'What does a spoiler do to the lift on its half of the wing?']],
    80: ['hilift', ['На плакате — механизм навески закрылков Ан-124.', 'The poster shows the flap support mechanism of the An-124.'], ['Зачем закрылок выдвигают назад и образуют щель, а не просто отклоняют вниз?', 'Why is a flap moved aft to open a slot rather than just deflected down?']],
    81: ['trim', ['На плакате — механизм триммирования элеронов Ан-124.', 'The poster shows the aileron trim mechanism of the An-124.'], ['Зачем снимать балансировочное усилие полностью, а манёвренное — нет?', 'Why remove the steady trim force completely but not the manoeuvring force?']],
    83: ['gear', ['На плакате — хвостовая опора шасси Ил-10.', 'The poster shows the tail wheel of the Il-10.'], ['При какой схеме шасси основные опоры стоят впереди центра масс?', 'In which gear layout are the main legs ahead of the centre of gravity?']],
    84: ['detail', ['На плакате — уравновешивание приращения крутящего момента от силы P.', 'The poster shows how the added torque from force P is balanced.'], ['Какие силы нужно найти, прежде чем выбирать размеры детали?', 'Which forces must be found before choosing the size of a part?']],
  };
  const ANS = { // короткие ответы на вопросы (для самопроверки)
    60: ['Средние интерцепторы выпускают отдельной рукояткой, а элерон-интерцепторы отклоняются вместе с элероном при повороте штурвала.', 'The middle spoilers are extended with a separate lever, while the aileron-spoilers move together with the aileron when the control wheel is turned.'],
    39: ['По хвостовику указателя. При заторможенном тормозе он уходит внутрь по мере износа. Когда ход достиг 36 мм, изношенные диски меняют.', 'By the indicator pin. With the brake applied it moves inwards as the discs wear. When its travel reaches 36 mm, the worn discs are replaced.'],
    62: ['Наклон колонки вперёд и назад отклоняет руль высоты, поворот штурвала — элероны.', 'Moving the column fore and aft deflects the elevator, turning the wheel deflects the ailerons.'],
    10: ['Предкрылок образует щель и сдувает пограничный слой; закрылок увеличивает кривизну профиля.', 'The slat forms a slot and blows the boundary layer away; the flap increases camber.'],
    32: ['Усилие пружины не зависит от скорости: на большой скорости управление кажется лёгким, и манёвр легко «перетянуть».', 'Spring force does not depend on speed: at high speed control feels light and the pilot may overdo a manoeuvre.'],
    61: ['84 · (75 + 25) = 8400 кг.', '84 · (75 + 25) = 8,400 kg.'],
    68: ['Загрузочный механизм: усилия от руля на рычаг не приходят, и лётчик иначе не чувствовал бы управления.', 'A feel unit: no loads reach the lever from the surface, so otherwise the pilot would feel nothing.'],
    69: ['Золотник запирают, полости цилиндра соединяют через клапан кольцевания, шток работает как жёсткая тяга.', 'The valve is locked, the chambers are connected through the bypass valve and the rod acts as a rigid link.'],
    77: ['На правом: там элерон отклоняется вверх.', 'On the right wing, where the aileron goes up.'],
    78: ['64 · (75 + 20) = 6080 кг.', '64 · (75 + 20) = 6,080 kg.'],
  };

  // Задания с выбором ответа: [номер верного, варианты, объяснение]; вопрос берётся из X. Проверку делает общий обработчик .qo
  const TASK = {
    73: [0, [['Узлы навески (14), затем задний лонжерон (2)', 'Hinge fittings (14), then the rear spar (2)'], ['Съёмный носок (7), затем передний лонжерон (1)', 'Detachable leading edge (7), then the front spar (1)'], ['Концевой обтекатель, затем стрингеры (5)', 'Tip fairing, then the stringers (5)']],
      ['Элерон держится на узлах навески (14), а они стоят на заднем лонжероне (2). Носок находится у переднего лонжерона и с элероном не связан. Обтекатель закрывает торец крыла.', 'The aileron is held by the hinge fittings (14), which are mounted on the rear spar (2). The leading edge is at the front spar and is not connected to the aileron. The fairing closes the wing tip.']],
    74: [1, [['В обшивке фюзеляжа', 'In the fuselage skin'], ['В лонжеронах и панелях центроплана (1, 2, 4, 5)', 'In the spars and panels of the centre section (1, 2, 4, 5)'], ['В узлах крепления двигателей (9)', 'In the engine mounts (9)']],
      ['Моменты слева и справа направлены навстречу друг другу и замыкаются в центроплане: при изгибе вверх верхние панели сжаты, нижние растянуты. Обшивка фюзеляжа для этого слишком тонкая. Узлы (9) передают только силы от двигателей.', 'The left and right moments act against each other and close within the centre section: with upward bending the upper panels are compressed and the lower ones stretched. The fuselage skin is too thin for this. Fittings (9) pass only the engine loads.']],
  };

  const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
  function srcs(list) {
    const by = new Map();
    for (const [b, p, lab] of list) { if (!by.has(b)) by.set(b, []); by.get(b).push([p, lab]); }
    return [...by].map(([b, ps]) => {
      const [u, name, off] = B[b];
      const ls = ps.map(([p, lab]) => {
        const l = window.LANG === 'en' ? lab.replace(/^с\. /, 'p. ') : lab;
        return `<a href="${u}#page=${p + off}" target="_blank" rel="noopener noreferrer">${esc(l)}</a>`;
      }).join(', ');
      return `${esc(name)}: ${ls}`;
    }).join('; ');
  }
  function html(n) {
    const x = X[n]; if (!x) return '';
    const g = G[x[0]], en = window.LANG === 'en', i = en ? 1 : 0;
    const paras = (en ? g.en : g.ru).map(t => `<p>${esc(t)}</p>`).join('');
    const atl = (g.a || []).map(k => `<a href="atlas.html#s${k}">${String(k).padStart(2, '0')}</a>`).join(', ');
    const ac = x[3] ? ` · <a href="#${x[3]}">${en ? 'Aircraft page' : 'Страница самолёта'}</a>` : '';
    const ans = ANS[n] ? `<details style="margin-top:6px"><summary>${en ? 'Answer' : 'Ответ'}</summary><p>${esc(ANS[n][i])}</p></details>` : '';
    const tk = TASK[n], L = en ? 'ABC' : 'АБВ';
    const task = tk ? `<div class="qz"><div class="qq" data-a="${tk[0]}"><p class="qn">${esc(x[2][i])}</p><div class="qo">${tk[1].map((o, j) => `<button type="button" data-j="${j}"><span>${L[j]}</span>${esc(o[i])}</button>`).join('')}</div><p class="qe" hidden>${esc(tk[2][i])}</p></div><span class="qres" hidden style="display:none"></span><button type="button" class="qreset" hidden>${en ? 'Try again' : 'Ещё раз'}</button></div>` : `<p>${esc(x[2][i])}</p>${ans}`;
    return `<div class="uexpl" data-noi18n style="max-width:760px;margin:40px 0 8px;text-align:left;hyphens:manual">`
      + `<h2>${en ? 'How it works' : 'Как это работает'}</h2>${paras}<p>${esc(x[1][i])}</p>`
      + `<h3 style="margin-top:22px">${en ? 'Check yourself' : 'Вопрос для самопроверки'}</h3>${task}`
      + `<p class="small" style="margin-top:18px">${en ? 'Sources (in Russian unless FAA)' : 'Источники'}: ${srcs(g.s.concat(x[4] || []))}.</p>`
      + (atl ? `<p class="small">${en ? 'Atlas sheets (in Russian)' : 'Листы атласа'}: ${atl}${ac}</p>` : (ac ? `<p class="small">${ac.slice(3)}</p>` : ''))
      + `</div>`;
  }
  function apply() {
    const m = /^#uzly-(\d+)$/.exec(location.hash); if (!m) return;
    const app = document.getElementById('app'); if (!app || app.querySelector('.uexpl')) return;
    const hs = [...app.querySelectorAll('h2')], h = hs.find(e => /^(Ещё по теме|More on)/.test(e.textContent.trim())) || hs.find(e => /^(Задание к плакату|Task for poster)/.test(e.textContent.trim()));
    const out = html(+m[1]); if (!out || !h) return;
    h.insertAdjacentHTML('beforebegin', out);
  }
  const st = document.createElement('style');
  st.textContent = '.uexpl p{text-align:left;hyphens:manual}.uexpl summary{cursor:pointer}';
  document.head.appendChild(st);
  /* Новые листы плакатов (22.12.2026, «Было и стало» v9): img/uzly3/N.webp */
  const NEW = [10,18,21,23,24,25,26,27,28,29,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64,65,66,68,69,70,71,72,73,74,75,76,77,78,79,80,81,83,84];
  const idx = () => window.UZ || {}; // uzly-idx.json: s — число листов, h — плакаты с крупным листом img/uzly3/full/
  // index.html из кэша браузера может быть старее этого файла и не отдать window.UZ: тогда читаем список сами
  let idxP = null;
  const idxLoad = () => { idxP = idxP || fetch('uzly-idx.json').then(r => r.json()).then(d => { window.UZ = window.UZ || d; sheet(); }).catch(() => { idxP = null; }); };
  // отдельные исходные схемы, которые показываем рядом с листом
  const SRC = { 39: ['39-iznos', 1620, 1800, 'Схема действия указателя износа дисков с исходного плаката', 'Brake disc wear indicator, diagram from the original poster'] };
  // выбор другой схемы перерисовывает страницу: открытый список исходных схем оставляем открытым
  let keep = false;
  document.addEventListener('click', e => { if (e.target.closest('[data-uzi]')) { const d = document.querySelector('details.uold'); keep = !!(d && d.open); } }, true);
  function sheet() {
    const m = /^#uzly-(\d+)$/.exec(location.hash); if (!m) return;
    const n = +m[1], app = document.getElementById('app');
    if (!app || !NEW.includes(n) || app.querySelector('.unew')) return;
    const en = window.LANG === 'en';
    if (!idx().th) { idxLoad(); return; }
    const cnt = (idx().s || {})[n] || 1, hi = (idx().h || []).includes(n);
    const pic = (f, w, h, cap, btn, zg, full, lazy) => `<figure class="${zg === 'sheet' && !lazy ? 'unew' : 'unew2'}" data-noi18n style="margin:0 0 18px"><img src="img/uzly3/${f}.webp" width="${w}" height="${h}" alt="${cap}" data-zoom data-zg="${zg}" data-cap="${cap}"${full ? ` data-full="img/uzly3/full/${f}.webp"` : ''}${lazy ? ' loading="lazy"' : ''} style="width:100%;height:auto;border:1px solid var(--rule)"><figcaption class="small" style="margin-top:6px;display:flex;flex-wrap:wrap;gap:4px 14px;align-items:center"><button type="button" class="btn small" data-enl>${btn}</button>${zg === 'src' || cnt > 1 ? `<span>${zg === 'src' ? cap : (en ? `Sheet ${f.split('-')[1] || 1} of ${cnt}` : `Лист ${f.split('-')[1] || 1} из ${cnt}`)}</span>` : ''}</figcaption></figure>`;
    let fig = '';
    for (let k = 1; k <= cnt; k++) fig += pic(k > 1 ? `${n}-${k}` : `${n}`, 1600, 1131, (en ? `Poster ${n}` : `Плакат ${n}`) + (cnt > 1 ? (en ? `, sheet ${k} of ${cnt}` : `, лист ${k} из ${cnt}`) : ''), en ? 'Enlarge poster' : 'Увеличить плакат', 'sheet', hi, k > 1);
    if (SRC[n]) fig += pic(SRC[n][0], SRC[n][1], SRC[n][2], SRC[n][en ? 4 : 3], en ? 'Enlarge diagram' : 'Увеличить схему', 'src', false, true);
    const st = app.querySelector('.ustage');
    if (st) {
      const col = st.parentElement, d = document.createElement('details');
      d.className = 'uold'; d.open = keep; keep = false; d.innerHTML = `<summary data-noi18n>${en ? 'Diagrams from the original poster' : 'Схемы с исходного плаката'}</summary>`;
      [...col.children].forEach(c => d.appendChild(c));
      col.appendChild(d); col.insertAdjacentHTML('afterbegin', fig);
    } else {
      const h = app.querySelector('.uexpl'); if (h) h.insertAdjacentHTML('beforebegin', fig);
    }
  }
  document.addEventListener('click', e => { const b = e.target.closest('[data-enl]'); if (b) b.closest('figure').querySelector('img').click(); });
  window.UZTX = { G, X, html };
  { const t = document.createElement('script'); t.src = 'konstrx.js'; t.defer = true; document.head.appendChild(t); }
  const app = document.getElementById('app');
  const run = () => { apply(); sheet(); };
  if (app) new MutationObserver(run).observe(app, { childList: true });
  addEventListener('hashchange', () => setTimeout(run, 60));
  setTimeout(run, 60);
})();
