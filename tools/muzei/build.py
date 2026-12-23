#!/usr/bin/env python3
"""Собирает muzei.js из tools/muzei/museums.txt.

Строка: название|город, страна|экспонаты|сайт|источник|широта,долгота|name EN|exhibits EN|примечание|виртуальный тур|материал об экспозиции
Источник: «ru:Статья» или «en:Article» (Википедия), «wd:Q…» (Викиданные) либо полный адрес.
Пустые поля EN: название берётся как есть, обозначения в экспонатах транслитерируются.
places.json: «название, город, страна» -> g: есть карта 2ГИС; pn: точка панорамы Яндекса и направление на музей; a: известен только район.
Запуск из корня репозитория: python3 tools/muzei/build.py
"""
import json, re, sys
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
PLACE = json.loads((HERE / 'places.json').read_text('utf-8'))
CITY = json.loads((HERE / 'cities-en.json').read_text('utf-8'))
NOTE = {'посещение по записи': 'visits by appointment', 'посещение по заявке': 'visits on request', 'откроется в 2028 году': 'opens in 2028'}
# рядом в энциклопедии другой музей: Зал славы астронавтов, Planes of Fame
NOT_ENC = {'Kennedy Space Center Visitor Complex', 'Yanks Air Museum'}
TL = dict(zip('АБВГДЕЗИЙКЛМНОПРСТУФЭЫабвгдезийклмнопрстуфэы', 'ABVGDEZIYKLMNOPRSTUFEYabvgdeziyklmnoprstufey'))
TL.update({'Ж': 'Zh', 'Х': 'Kh', 'Ц': 'Ts', 'Ч': 'Ch', 'Ш': 'Sh', 'Щ': 'Shch', 'Ю': 'Yu', 'Я': 'Ya', 'ж': 'zh', 'х': 'kh', 'ц': 'ts',
           'ч': 'ch', 'ш': 'sh', 'щ': 'shch', 'ю': 'yu', 'я': 'ya', 'ё': 'yo', 'ь': '', 'ъ': ''})
CYR = re.compile('[А-Яа-яЁё]')
WORD = re.compile('(?<![А-Яа-яЁё0-9-])[а-яё]{2,}')


def tr(s):
    return ''.join(TL.get(c, c) for c in s)


def src(s):
    if s[:3] in ('ru:', 'en:'):
        return f'https://{s[:2]}.wikipedia.org/wiki/' + quote(s[3:].replace(' ', '_'), safe="(),'!:")
    return 'https://www.wikidata.org/wiki/' + s[3:] if s.startswith('wd:') else s


enc = [(k, v['xy']) for k, v in json.loads((ROOT / 'enc.json').read_text('utf-8'))['e'].items() if v.get('t') == 'm' and v.get('xy')]
out, err, reg = [], [], ''
for line in (HERE / 'museums.txt').read_text('utf-8').splitlines():
    if not line:
        continue
    if line[0] == '#':
        reg = line[1:]
        continue
    f = (line.split('|') + [''] * 11)[:11]
    n, c, x, w, s, xy, ne, xe, note, tour, page = f
    lat, lon = map(float, xy.split(','))
    city, country = c.rsplit(', ', 1)
    if city not in CITY or country not in CITY:
        err.append('нет перевода: ' + c)
        continue
    if CYR.search(n) and not ne:
        err.append('нет названия EN: ' + n)
    if not xe:
        if WORD.search(x):
            err.append(f'нет экспонатов EN: {n}: {x}')
        xe = tr(x)
    if note and note not in NOTE:
        err.append('нет перевода примечания: ' + note)
    m = {'r': reg, 'n': n, 'c': city, 's': country, 'x': x, 'p': [lat, lon],
         'e': [ne or n, CITY[city], CITY[country], xe]}
    if country == 'Сингапур':
        m['c'], m['e'][1] = '', ''
    if w: m['w'] = w
    if s: m['i'] = src(s)
    if tour: m['t'] = tour
    if page: m['d'] = page
    if note: m['o'], m['oe'] = note, NOTE.get(note, '')
    m.update(PLACE.pop(f'{n}, {c}', {}))
    out.append(m)
err += ['places.json: нет такого музея: ' + k for k in PLACE]
# страница энциклопедии достаётся ближайшему музею, не дальше ~1 км
for i, q in enc:
    d, m = min(((abs(q[0] - m['p'][0]) + abs(q[1] - m['p'][1]), n) for n, m in enumerate(out) if m['n'] not in NOT_ENC))
    if d < .015:
        out[m]['k'] = i
if err:
    sys.exit('\n'.join(err))
names = [(m['n'], m['c']) for m in out]
dup = {a for a in names if names.count(a) > 1}
if dup:
    sys.exit(f'повторы: {dup}')
(ROOT / 'muzei.js').write_text('// Собрано tools/muzei/build.py из tools/muzei/museums.txt\nwindow.SITE=window.SITE||{};SITE.muzei=[\n'
    + ',\n'.join(json.dumps(m, ensure_ascii=False, separators=(',', ':')) for m in out) + '\n];\n', 'utf-8')
print(len(out), 'музеев;', len({m['s'] for m in out}), 'стран; связано с энциклопедией:', sum('k' in m for m in out))
