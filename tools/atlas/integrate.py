# Вставляет листы 07–12 (и 12-О) в atlas.html. Повторный запуск заменяет блок между маркерами.
import re, sys, pathlib
R = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
A = R / 'atlas.html'
h = A.read_text(encoding='utf-8')
S = 'https://suhayliis.github.io/aviaclass/'
FAA1 = 'https://www.faa.gov/sites/faa.gov/files/regulations_policies/handbooks_manuals/aviation/amt_airframe_hb_vol_1.pdf'
PHAK3 = 'https://www.faa.gov/sites/faa.gov/files/regulations_policies/handbooks_manuals/aviation/phak/05_phak_ch3.pdf'
REZ = 'https://repo.ssau.ru/jspui/bitstream/123456789/40434/1/%d0%a0%d0%b5%d0%b7%d0%bd%d0%b8%d1%87%d0%b5%d0%bd%d0%ba%d0%be%20%d0%93.%d0%90.%20%d0%9a%d0%be%d0%bd%d1%81%d1%82%d1%80%d1%83%d0%ba%d1%86%d0%b8%d0%b8%201994.pdf'
KOR = 'https://repo.ssau.ru/jspui/bitstream/123456789/57580/1/%d0%9a%d0%be%d1%80%d0%be%d0%bb%d1%8c%d0%ba%d0%be%d0%b2%20%d0%9e.%20%d0%9d.%20%d0%ad%d1%81%d0%ba%d0%b8%d0%b7%d0%bd%d0%be%d0%b5%201981.pdf'
def a(u, t, ext=True):
    x = ' target="_blank" rel="noopener noreferrer"' if ext else ''
    return f'<a href="{u}"{x}>{t}</a>'
def faa(p, t): return a(f'{FAA1}#page={p}', t)
def kurs(s, t): return a(S + '#kurs-' + s, t, False)
def pl(n, t): return a(S + f'#uzly-{n}', f'плакат {n}', False) + (f' ({t})' if t else '')
FAAN = 'FAA-H-8083-31A, Aviation Maintenance Technician Handbook — Airframe, т. 1, 2018, гл. 1'
# печатная страница 1-N = страница PDF N+26
def fp(n): return n + 26
SHEETS = [
 (7, 'Поперечные сечения фюзеляжа',
  [kurs('fyuzelyazh', 'Фюзеляж')], [pl(75, 'Ту-124, разъёмы передней части фюзеляжа')],
  [f'{FAAN}: ' + faa(fp(9), 'рис. 1-15, 1-16, 1-17, с. 1-9') + '; герметичный фюзеляж — ' + faa(fp(10), 'с. 1-10') + '.',
   'Корольков О. Н., Юдкевич Б. А. Эскизное проектирование самолёта. Куйбышев: КуАИ, 1981. ' + a(KOR + '#page=18', 'с. 18') + ' — выбор формы сечения.']),
 (8, 'Силовой набор фюзеляжа',
  [kurs('fyuzelyazh', 'Фюзеляж')], [pl(75, 'Ту-124')],
  [f'{FAAN}: ' + faa(fp(9), 'рис. 1-17, с. 1-9') + '; ' + faa(fp(10), 'рис. 1-18, с. 1-10') + '.']),
 (9, 'Крыло: лонжероны, нервюры, стрингеры, обшивка',
  [kurs('krylo', 'Крыло')], [pl(65, 'Ту-124'), pl(72, 'Ту-134'), pl(73, 'тип самолёта уточняется')],
  [f'{FAAN}: ' + faa(fp(13), 'рис. 1-23, 1-24, с. 1-13') + '; ' + faa(fp(14), 'рис. 1-26, с. 1-14') + '; ' + faa(fp(18), 'рис. 1-35, с. 1-18') + '.',
   'Pilot’s Handbook of Aeronautical Knowledge, FAA-H-8083-25, гл. 3: ' + a(PHAK3 + '#page=5', 'рис. 3-7, с. 3-5') + '.',
   'Резниченко Г. А. (сост.) Конструкции крыльев и оперения: метод. указания. Самара: СГАУ, 1994. ' + a(REZ + '#page=9', 'с. 9–10') + ' — экспонат Ил-28.']),
 (10, 'Механизация передней и задней кромок',
  [kurs('krylo', 'Крыло')], [pl(10, 'внутренний предкрылок Ту-154'), pl(80, 'навеска закрылков Ан-124')],
  [f'{FAAN}: ' + faa(fp(29), 'рис. 1-63, с. 1-29') + '; ' + faa(fp(30), 'рис. 1-65 и текст о закрылках, с. 1-30') + '; ' + faa(fp(31), 'рис. 1-66, 1-67, с. 1-31') + '.',
   'Резниченко Г. А., 1994, ' + a(REZ + '#page=14', 'с. 14') + ' — закрылок и предкрылок Ту-154.']),
 (11, 'Схемы шасси: носовая и хвостовая опоры',
  [kurs('shassi', 'Шасси')], [pl(25, 'Ту-154'), pl(26, 'МиГ-23'), pl(31, 'Ил-10, основная опора'), pl(83, 'Ил-10, хвостовая опора')],
  [f'{FAAN}: ' + faa(fp(37), 'рис. 1-86, с. 1-37') + '; ' + faa(fp(38), 'рис. 1-87, с. 1-38') + '.',
   'Корольков О. Н., Юдкевич Б. А., 1981, ' + a(KOR + '#page=19', 'с. 19') + ' — выбор схемы шасси.']),
 (12, 'Практикум: узнайте узел',
  [kurs('fyuzelyazh', 'Фюзеляж'), kurs('krylo', 'Крыло'), kurs('shassi', 'Шасси')], [],
  ['Фрагменты взяты с листов 07–11, источники указаны там.']),
]
def svg(name):
    t = (R / 'atlas/svg' / name).read_text(encoding='utf-8')
    t = re.sub(r'<\?xml[^>]*>\s*', '', t)
    return t.strip()
out = []
for n, title, kk, pp, src in SHEETS:
    nn = f'{n:02d}'
    out.append(f'<section class="sheet" id="s{n}"><div class="bar"><h2>{nn}  {title}</h2>'
               f'<button onclick="zoom(this)">Увеличить</button><button onclick="save(this,{n})">SVG</button></div>'
               f'<div class="paper" tabindex="0">{svg(f"Aviaclass-{nn}.svg")}</div>'
               f'<div class="meta"><p><b>Связь с курсом:</b> {", ".join(kk)}'
               + (f'. <b>Плакаты:</b> {", ".join(pp)}' if pp else '') + '.</p>'
               + '<p><b>Источники:</b> ' + ' '.join(src) + '</p></div></section>')
out.append('<details class="answers" id="otvety-12"><summary>Ответы к листу 12 и разбор ошибок · лист 12-О</summary>'
           '<p class="note">Откройте после того, как решите практикум. При печати страницы лист ответов не выводится: он есть отдельной страницей в PDF и отдельным SVG.</p>'
           f'<section class="sheet" id="s12o"><div class="bar"><h2>12-О  Ответы и разбор ошибок</h2>'
           '<button onclick="zoom(this)">Увеличить</button><button onclick="save(this,\'12-O\')">SVG</button></div>'
           f'<div class="paper" tabindex="0">{svg("Aviaclass-12-O.svg")}</div></section></details>')
BLOCK = '<!--b0712-->' + ''.join(out) + '<!--/b0712-->'
if '<!--b0712-->' in h:
    h = re.sub(r'<!--b0712-->.*?<!--/b0712-->', lambda m: BLOCK, h, flags=re.S)
else:
    i = h.index('</section>', h.index('id="s6"')) + len('</section>')
    h = h[:i] + BLOCK + h[i:]
# навигация
NAV = ''.join(f'<a href="#s{n}">{n:02d}  {t}</a>' for n, t, *_ in SHEETS) + '<a href="#plan">Следующие блоки</a>'
if '<!--n0712-->' in h:
    h = re.sub(r'<!--n0712-->.*?<!--/n0712-->', lambda m: '<!--n0712-->' + NAV + '<!--/n0712-->', h, flags=re.S)
else:
    h = h.replace('<a href="#sources">Источники и видео</a></nav>', '<!--n0712-->' + NAV + '<!--/n0712--><a href="#sources">Источники и видео</a></nav>', 1)
# PDF и SVG блока 07–12 (после прежних встроенных PDF, их не трогаем)
P = ('<!--p0712--><p class="pdf pdf2"><b>Листы 07–12 и 12-О:</b> '
     '<a download href="atlas/Aviaclass_07-12_A3.pdf">PDF A3</a><a download href="atlas/Aviaclass_07-12_A4.pdf">PDF A4</a></p>'
     '<p class="note">Отдельные SVG: ' + ', '.join(f'<a href="atlas/svg/Aviaclass-{x}.svg" download>{x}</a>' for x in ['07','08','09','10','11','12','12-O'])
     + '. Листы 01–06 — в прежних PDF выше. Все схемы листов 07–12 условные, без масштаба.</p><!--/p0712-->')
if '<!--p0712-->' in h:
    h = re.sub(r'<!--p0712-->.*?<!--/p0712-->', lambda m: P, h, flags=re.S)
else:
    k = h.index('<p class="note">Для печати используйте PDF.')
    h = h[:k] + P + h[k:]
# save(): имена с двумя цифрами
h = h.replace("a.download='Aviaclass-0'+i+'.svg'", "a.download='Aviaclass-'+String(i).padStart(2,'0')+'.svg'")
# CSS для подписей под листами
CSS = '.meta{font-size:15px;color:#54534e;margin-top:10px}.meta p{margin:6px 0}.meta b{color:#1c1b19}.answers{margin:-20px 0 48px}.answers .sheet{margin:14px 0 0}.pdf2 b{margin-right:10px}#plan ol{padding-left:22px}#plan li{margin:6px 0}#plan h3{margin-top:26px}@media print{.meta,.answers{display:none}#s12{break-after:auto}}'
if '.meta{' not in h:
    h = h.replace('@media(max-width:750px)', CSS + '@media(max-width:750px)', 1)
A.write_text(h, encoding='utf-8')
print('ok', len(h))
# Оглавление следующих блоков
def L(n): return a(S + f'#uzly-{n}', str(n), False)
PLAN = [
 ('Блок 13–19 · Силовые схемы', [
  ('13', 'Нагрузки на крыло: перерезывающая сила, изгибающий и крутящий моменты', ''),
  ('14', 'Лонжеронное, кессонное и моноблочное крыло в сечении', ''),
  ('15', 'Стыки крыла: центроплан, средняя часть, консоль', 'плакаты ' + ', '.join(L(x) for x in (66, 72, 74))),
  ('16', 'Передача нагрузки с крыла на фюзеляж, уравновешивание узла', 'плакаты ' + ', '.join(L(x) for x in (54, 56, 84))),
  ('17', 'Силовые шпангоуты, вырезы и технологические разъёмы фюзеляжа', 'плакат ' + L(75)),
  ('18', 'Силовая схема стабилизатора и киля', ''),
  ('19', 'Практикум: путь нагрузки, ответы отдельным листом', '')]),
 ('Блок 20–26 · Управление', [
  ('20', 'Оси самолёта и органы управления (продолжение листа 05)', ''),
  ('21', 'Проводка управления: тросовая и жёсткая', 'плакаты ' + ', '.join(L(x) for x in (47, 48, 50))),
  ('22', 'Штурвальная колонка и педали', 'плакат ' + L(62)),
  ('23', 'Гидроусилитель: обратимая и необратимая схемы', 'плакаты ' + ', '.join(L(x) for x in (68, 69))),
  ('24', 'Загружатели и пружинные тяги', 'плакаты ' + ', '.join(L(x) for x in (32, 33, 34, 35, 36, 71))),
  ('25', 'Триммеры, интерцепторы, элерон-интерцепторы', 'плакаты ' + ', '.join(L(x) for x in (60, 76, 77, 79, 81))),
  ('26', 'Практикум: проследите проводку от ручки до руля', '')]),
 ('Блок 27–33 · Двигатели и силовая установка', [
  ('27', 'Типы двигателей: поршневой, ТВД, ТРД, ТРДД', ''),
  ('28', 'Размещение двигателей на самолёте', ''),
  ('29', 'Мотогондола, пилон, крепление двигателя', ''),
  ('30', 'Воздухозаборники и сопла', ''),
  ('31', 'Топливная система', 'плакат ' + L(55)),
  ('32', 'Двигатель и центровка: компоновка силовой установки', ''),
  ('33', 'Практикум: узнайте тип и размещение двигателя', '')]),
 ('Блок 34–40 · Компоновка космических аппаратов', [
  ('34', 'Ракета-носитель: ступени, отсеки, обтекатель', ''),
  ('35', 'Космический аппарат: служебная платформа и полезная нагрузка', ''),
  ('36', 'Малые аппараты и формат CubeSat', ''),
  ('37', 'Орбиты и ориентация аппарата', ''),
  ('38', 'Солнечные батареи и терморегулирование', ''),
  ('39', 'Силовая конструкция аппарата: что общего с планером самолёта', ''),
  ('40', 'Практикум: компоновка аппарата, ответы отдельным листом', '')]),
]
PL = ['<!--plan--><section id="plan"><h2>Следующие блоки · план листов 13–40</h2>'
      '<p class="note">Это план, листы ещё не опубликованы. Каждый лист будет выпущен только после сверки с первоисточником, с номерами страниц и рисунков. Номера плакатов указаны там, где тема плаката совпадает с темой листа.</p>']
for head, rows in PLAN:
    PL.append(f'<h3>{head}</h3><ol start="{int(rows[0][0])}">' + ''.join(f'<li>{t}' + (f' · {x}' if x else '') + '</li>' for _, t, x in rows) + '</ol>')
PL.append('</section><!--/plan-->')
PLH = ''.join(PL)
if '<!--plan-->' in h:
    h = re.sub(r'<!--plan-->.*?<!--/plan-->', lambda m: PLH, h, flags=re.S)
else:
    h = h.replace('<div id="sources">', PLH + '<div id="sources">', 1)
# шапка: упоминание второго практикума
h = h.replace('На последнем листе — задание для самостоятельной работы.', 'Листы 07–12 продолжают атлас: фюзеляж, силовой набор крыла, механизация и шасси. Листы 06 и 12 — практикумы для самостоятельной работы.')
A.write_text(h, encoding='utf-8')
print('plan ok', len(h))
