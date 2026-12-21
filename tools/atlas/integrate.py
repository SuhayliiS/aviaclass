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
KOMU = 'https://repo.ssau.ru/jspui/bitstream/123456789/58320/1/%d0%9a%d0%be%d0%bc%d0%b0%d1%80%d0%be%d0%b2%20%d0%92.%d0%90.%20%d0%9a%d0%be%d0%bd%d1%81%d1%82%d1%80%d1%83%d0%ba%d1%86%d0%b8%d1%8f%20%d0%b8%20%d0%bf%d1%80%d0%be%d0%b5%d0%ba%d1%82%d0%b8%d1%80%d0%be%d0%b2%d0%b0%d0%bd%d0%b8%d0%b5.pdf'
KOMN = 'Комаров В. А. Конструкция и проектирование несущих поверхностей летательных аппаратов: учеб. пособие. Самара: СГАУ, 2002'
def kom(p, t): return a(f'{KOMU}#page={p}', t)
SHEETS2 = [
 (13, 'Нагрузки на крыло: перегрузка и расчётные случаи',
  [kurs('krylo', 'Крыло'), a(S + '#raschet-virazh', 'Расчёты: перегрузка в вираже', False)], [],
  [f'{KOMN}: ' + kom(13, 'гл. 2, с. 13–16') + ', рис. 2.1, 2.2.']),
 (14, 'Силовые схемы крыла',
  [kurs('krylo', 'Крыло')], [pl(65, 'Ту-124'), pl(72, 'Ту-134')],
  [f'{KOMN}: ' + kom(19, 'гл. 3, с. 19–22') + ', рис. 3.2–3.4; ' + kom(33, 'с. 33') + ' (лонжеронные конструкции); ' + kom(37, 'с. 37') + ' (кессонные).']),
 (15, 'Путь нагрузки в крыле',
  [kurs('krylo', 'Крыло')], [pl(54, 'силовая схема, уравновешивание узла'), pl(56, 'передача усилий')],
  [f'{KOMN}: ' + kom(23, 'гл. 4, с. 23–25') + ', рис. 4.1–4.5.']),
 (16, 'Лонжерон, нервюра, стрингер',
  [kurs('krylo', 'Крыло')], [pl(73, 'консольная часть крыла, тип самолёта уточняется'), pl(65, 'Ту-124')],
  [f'{KOMN}: ' + kom(31, 'гл. 6, с. 31–37') + ', рис. 6.2, 6.5, 6.7.']),
 (17, 'Стык крыла с фюзеляжем',
  [kurs('krylo', 'Крыло'), kurs('fyuzelyazh', 'Фюзеляж')], [pl(72, 'центроплан Ту-134'), pl(74, 'конструкция центроплана'), pl(66, 'стыковка центроплана со средней частью')],
  [f'{KOMN}: ' + kom(63, 'гл. 9, с. 63–65') + ', рис. 9.1–9.4.']),
 (18, 'Оперение: схемы и крепление',
  [kurs('operenie', 'Оперение')], [pl(18, 'Ил-28'), pl(21, 'Як-26'), pl(51, 'управление стабилизатором')],
  [f'{KOMN}: ' + kom(60, 'гл. 8, с. 60–61') + ', рис. 8.1, 8.2; ' + kom(65, 'гл. 9, с. 65–66') + ', рис. 9.6.',
   'Резниченко Г. А., 1994, ' + a(REZ + '#page=17', 'с. 17–19') + ' — вопросы по оперению экспонатов кабинета.']),
 (19, 'Практикум: путь нагрузки и силовая схема',
  [kurs('krylo', 'Крыло'), kurs('operenie', 'Оперение')], [],
  ['Фрагменты взяты с листов 13–18, источники указаны там.']),
]
def build(tag, sheets, ans, after):
    global h
    out = []
    for n, title, kk, pp, src in sheets:
        nn = f'{n:02d}'
        out.append(f'<section class="sheet" id="s{n}"><div class="bar"><h2>{nn}  {title}</h2>'
                   f'<button onclick="zoom(this)">Увеличить</button><button onclick="save(this,{n})">SVG</button></div>'
                   f'<div class="paper" tabindex="0">{svg(f"Aviaclass-{nn}.svg")}</div>'
                   f'<div class="meta"><p><b>Связь с курсом:</b> {", ".join(kk)}'
                   + (f'. <b>Плакаты:</b> {", ".join(pp)}' if pp else '') + '.</p>'
                   + '<p><b>Источники:</b> ' + ' '.join(src) + '</p></div></section>')
    out.append(f'<details class="answers" id="otvety-{ans}"><summary>Ответы к листу {ans} и разбор ошибок · лист {ans}-О</summary>'
               '<p class="note">Откройте после того, как решите практикум. При печати страницы лист ответов не выводится: он есть отдельной страницей в PDF и отдельным SVG.</p>'
               f'<section class="sheet" id="s{ans}o"><div class="bar"><h2>{ans}-О  Ответы и разбор ошибок</h2>'
               f'<button onclick="zoom(this)">Увеличить</button><button onclick="save(this,\'{ans}-O\')">SVG</button></div>'
               f'<div class="paper" tabindex="0">{svg(f"Aviaclass-{ans}-O.svg")}</div></section></details>')
    B = f'<!--b{tag}-->' + ''.join(out) + f'<!--/b{tag}-->'
    if f'<!--b{tag}-->' in h:
        h = re.sub(rf'<!--b{tag}-->.*?<!--/b{tag}-->', lambda m: B, h, flags=re.S)
    else:
        i = h.index(after) + len(after)
        h = h[:i] + B + h[i:]
    NAV = ''.join(f'<a href="#s{n}">{n:02d}  {t}</a>' for n, t, *_ in sheets)
    if f'<!--n{tag}-->' in h:
        h = re.sub(rf'<!--n{tag}-->.*?<!--/n{tag}-->', lambda m: f'<!--n{tag}-->' + NAV + f'<!--/n{tag}-->', h, flags=re.S)
    else:
        h = h.replace('<a href="#plan">Следующие блоки</a>', f'<!--n{tag}-->' + NAV + f'<!--/n{tag}-->' + '<a href="#plan">Следующие блоки</a>', 1)
    first, last = sheets[0][0], sheets[-1][0]
    ids = [f'{x[0]:02d}' for x in sheets] + [f'{ans}-O']
    P = (f'<!--p{tag}--><p class="pdf pdf2"><b>Листы {first:02d}–{last:02d} и {ans}-О:</b> '
         f'<a download href="atlas/Aviaclass_{first:02d}-{last:02d}_A3.pdf">PDF A3</a><a download href="atlas/Aviaclass_{first:02d}-{last:02d}_A4.pdf">PDF A4</a></p>'
         '<p class="note">Отдельные SVG: ' + ', '.join(f'<a href="atlas/svg/Aviaclass-{x}.svg" download>{x}</a>' for x in ids)
         + f'. Все схемы листов {first:02d}–{last:02d} условные, без масштаба.</p><!--/p{tag}-->')
    if f'<!--p{tag}-->' in h:
        h = re.sub(rf'<!--p{tag}-->.*?<!--/p{tag}-->', lambda m: P, h, flags=re.S)
    else:
        k = h.index('<p class="note">Для печати используйте PDF.')
        h = h[:k] + P + h[k:]
# навигация: ссылка на план одна, в конце
h = re.sub(r'(<!--/n0712-->)<a href="#plan">Следующие блоки</a>', r'\1', h)
h = re.sub(r'<a href="#plan">Следующие блоки</a>(<!--/n0712-->)', r'\1', h)
if '<a href="#plan">Следующие блоки</a>' not in h:
    h = h.replace('<a href="#sources">Источники и видео</a></nav>', '<a href="#plan">Следующие блоки</a><a href="#sources">Источники и видео</a></nav>', 1)
i6 = h.index('</section>', h.index('id="s6"')) + len('</section>')
build('0712', SHEETS, 12, h[i6 - 400:i6])
build('1319', SHEETS2, 19, '<!--/b0712-->')
# save(): имена с двумя цифрами
h = h.replace("a.download='Aviaclass-0'+i+'.svg'", "a.download='Aviaclass-'+String(i).padStart(2,'0')+'.svg'")
# CSS для подписей под листами
CSS = '.meta{font-size:15px;color:#54534e;margin-top:10px}.meta p{margin:6px 0}.meta b{color:#1c1b19}.answers{margin:-20px 0 48px}.answers .sheet{margin:14px 0 0}.pdf2 b{margin-right:10px}#plan ol{padding-left:22px}#plan li{margin:6px 0}#plan h3{margin-top:26px}@media print{.meta,.answers{display:none}#s19{break-after:auto}}'
h = h.replace('#s12{break-after:auto}', '#s19{break-after:auto}')
if '.meta{' not in h:
    h = h.replace('@media(max-width:750px)', CSS + '@media(max-width:750px)', 1)
A.write_text(h, encoding='utf-8')
print('ok', len(h))
# Оглавление следующих блоков
def L(n): return a(S + f'#uzly-{n}', str(n), False)
PLAN = [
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
PL = ['<!--plan--><section id="plan"><h2>Следующие блоки · план листов 20–40</h2>'
      '<p class="note">Блоки 07–12 и 13–19 опубликованы выше. Дальше — план, эти листы ещё не опубликованы. Каждый лист будет выпущен только после сверки с первоисточником, с номерами страниц и рисунков. Номера плакатов указаны там, где тема плаката совпадает с темой листа.</p>']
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
h = h.replace('Листы 07–12 продолжают атлас: фюзеляж, силовой набор крыла, механизация и шасси. Листы 06 и 12 — практикумы для самостоятельной работы.',
              'Листы 07–12 продолжают атлас: фюзеляж, силовой набор крыла, механизация и шасси. Листы 13–19 — силовые схемы: нагрузки, путь нагрузки, стыки и оперение. Листы 06, 12 и 19 — практикумы для самостоятельной работы.')
A.write_text(h, encoding='utf-8')
