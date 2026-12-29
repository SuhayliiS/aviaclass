"""Содержимое практикума: tools/prakt/src/N.py -> prakt/N.json и prakt/index.json, с проверкой.

python3 tools/prakt/build.py [N ...]     без номеров собирает всё; при любой ошибке файл номера не пишется, код выхода 1
Файл N.py задаёт словарь D (образцы — 18, 62, 73; все поля описаны в tools/prakt/README.md):
  views  [(вид, (ru, en))]            рисунки img/prakt/N-<вид>.webp, порядок показа; лист берётся из crops/N.json
  min    {'b': 760}                   наименьшая ширина широкой схемы в px, на телефоне она прокручивается
  names  {'a': {0: '2', ...}}         какой номер у кружка #k, если crop.py напечатал «?» ('' — ложный кружок)
  tg     {'a': {'8': (tx, ty)}}       конец выноски, если он не найден
  marks  {'b': [(номер, x, y[, tx, ty])]}   точки, которых нет среди кружков: сайт сам рисует номер
  drawn  {'a': {номер: (x, y, tx, ty)}}     номера, которые уже есть на листе, но crop.py их не нашёл
  pts    {'3': ((ru, en), (пояснение ru, en))}, find, nofind, steps, m3d, tasks, qr, links, src — как в JSON
"""
import json, math, os, re, runpy, struct, sys
import cv2
import statistics

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = lambda *p: os.path.join(ROOT, *p)
J = lambda p: json.load(open(p, encoding='utf-8'))
POSTERS = [int(x) for x in re.findall(r'\d+', re.search(r'const NEW = \[([^\]]+)\]', open(R('uzlytx.js'), encoding='utf-8').read())[1])]
IDX = J(R('uzly-idx.json')); SHEETS = {**IDX.get('s', {}), **{n: x['n'] for n, x in IDX.get('a', {}).items()}}
CALC = open(R('calc.js'), encoding='utf-8').read()
BAD = re.compile(r'реконструк|(?<![а-яё])наш(а|и|е|его|ей|у)?(?![а-яё])|уточня|не подтвержд|→|—|данные отсутств|нет данных', re.I)


def two(e, t, where):
    if not (isinstance(t, (list, tuple)) and len(t) == 2 and all(isinstance(x, str) and x.strip() for x in t)):
        e.append(f'{where}: нужен текст на двух языках, есть {t!r}')
        return
    if BAD.search(t[0]) or '—' in t[1]:
        e.append(f'{where}: запрещённое слово или знак: {t!r}')
    if re.search('[а-яё]', re.sub(r'(?<![а-яё])в(?![а-яё])', '', t[1]), re.I) and not re.search(r'[А-ЯЁ]{1,3}[-‑]?\d|[А-ЯЁ][-–][А-ЯЁ]|«', t[1]):
        e.append(f'{where}: русские буквы в английском тексте: {t[1]!r}')
    if re.search(r'\d\.\d', t[0]):
        e.append(f'{where}: в русском тексте десятичная точка: {t[0]!r}')


def glb_parts(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]
    return {x['extras']['part'] for x in json.loads(b[20:20 + n])['nodes'] if x.get('extras', {}).get('part')}


def apart(f, order):
    """Разбирается ли модель на самом деле: каждая деталь из порядка снятия есть в файле и отходит в сторону."""
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]
    v = {x['extras']['part']: x['extras'].get('explode') or [0] for x in json.loads(b[20:20 + n])['nodes'] if x.get('extras', {}).get('part')}
    return bool(order) and all(any(abs(c) > 1e-4 for c in v.get(i, [0])) for i in order)


def podbor(ready):
    """prakt/podbor.json: признаки для подбора практикума в #uzly. Берутся только из заданий и модели, вручную не правятся.
    k: для каких курсов есть задания (1 и 2 = 2–4 курс); r: на каких из них есть расчётная задача; d: узел разбирается в 3D; en: заголовок по-английски."""
    names = {int(a): b for a, b in re.findall(r'\[(\d+), ?"((?:[^"\\]|\\.)*)", ?"(?:gear|control|wing|body|sys)"', open(R('data.js'), encoding='utf-8').read())}
    en, out = J(R('i18n/en.json')), {}
    for n in ready:
        d = J(R(f'prakt/{n}.json')); m = d.get('m3d')
        out[n] = {'k': sorted({q['lvl'] for q in d['tasks']}), 'r': sorted({q['lvl'] for q in d['tasks'] if q['k'] == 'num' and not q.get('count')}),
                  'd': int(bool(m) and apart(R(m['src']), m['order'])), 'en': en.get(json.loads(f'"{names[n]}"'), '')}
        if not out[n]['en']: print(f'№ {n}: в i18n/en.json нет перевода заголовка')
    json.dump(out, open(R('prakt/podbor.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))


def link(e, h, where):
    m = re.fullmatch(r'#uzly-(\d+)', h)
    if m:
        ok = int(m[1]) in POSTERS
    elif h.startswith('#raschet-'):
        ok = f"{h[9:]}" in CALC
    elif h.startswith('atlas.html#s'):
        ok = f'id="{h[11:]}"' in open(R('atlas.html'), encoding='utf-8').read()
    else:
        ok = h.startswith('#') and f"{h[1:]}" in open(R('index.html'), encoding='utf-8').read() + open(R('data.js'), encoding='utf-8').read()
    if not ok:
        e.append(f'{where}: маршрута {h} нет')


def task(e, q, D, views, pid, where):
    w = f"{where} «{q.get('id')}»"
    two(e, q['q'], w + ' вопрос'); two(e, q['hint'], w + ' подсказка')
    if 'why' in q: two(e, q['why'], w + ' разбор')
    elif not all('sol' in s for s in q.get('sets', [{}])): e.append(w + ': нет разбора')
    if q.get('v') and q['v'] not in views: e.append(f"{w}: нет рисунка {q['v']}")
    for h in q.get('hl', []):
        if h not in pid: e.append(f'{w}: нет номера {h}')
    k = q['k']
    if k == 'choice':
        for o in q['o']: two(e, o, w + ' вариант')
        if not 0 <= q['a'] < len(q['o']) or len(q['o']) < 2: e.append(w + ': нет верного варианта')
        if len(q.get('e', [])) != len(q['o']): e.append(w + ': пояснение ошибки нужно к каждому варианту')
        else:
            for i, x in enumerate(q['e']):
                if i != q['a']: two(e, x, w + f' ошибка {i + 1}')
    elif k == 'num':
        two(e, q['ans'], w + ' подпись ответа')
        if not q.get('units') and not q.get('nounit'): e.append(w + ': нет единицы')
        if q.get('units') and q['units'][0][1] != 1: e.append(w + ': первая единица должна быть основной (множитель 1)')
        if not (q.get('data') or q.get('sheet')): e.append(w + ': пометьте data (учебные числа) или sheet (числа с листа)')
        for s in q['sets']:
            tol = s.get('tol', q.get('tol'))
            if not tol or tol <= 0: e.append(w + ': нет допуска')
            if not math.isfinite(s['a']): e.append(w + ': ответ не число')
            for x in s.get('wrong', q.get('wrong', [])):
                two(e, x[1], w + ' ошибка')
                if abs(x[0] - s['a']) <= tol: e.append(w + ': ошибочное значение попадает в допуск верного')
            if s.get('sol'): two(e, s['sol'], w + ' разбор набора')
            for t in [q['q'], q.get('why'), q['hint'], s.get('sol')] + [x[1] for x in s.get('wrong', q.get('wrong', []))]:
                for key in re.findall(r'\{(\w+)\}', ' '.join(t or [])):
                    if key not in s.get('p', {}): e.append(f'{w}: в наборе нет значения {{{key}}}')
        if len(q['sets']) > 1:
            for s in q['sets']: two(e, s['t'], w + ' название набора')
        c = q.get('calc')
        if c:
            if f"{c['go']}" not in CALC: e.append(w + ': нет расчёта ' + c['go'])
            two(e, c['what'], w + ' расчёт'); two(e, c['note'], w + ' расчёт')
    elif k == 'order':
        for x in q['items']: two(e, x, w + ' шаг')
        if sorted(q['mix']) != list(range(len(q['items']))) or q['mix'] == sorted(q['mix']): e.append(w + ': mix должен быть перемешанной перестановкой')
    elif k == 'match':
        for x in q['l'] + q['r']: two(e, x, w + ' пара')
        if len(q['a']) != len(q['l']) or any(not 0 <= a < len(q['r']) for a in q['a']): e.append(w + ': ответы не совпадают со строками')
    else: e.append(w + ': неизвестный вид задания')


def ring(img, pts):
    """Диаметр кружков с номерами на рисунке листа в долях его высоты: по нему печать выбирает размер рисунка."""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY); h, w = g.shape; out = []
    for x, y in pts:
        ls = []
        for i in range(21):
            t = i * .3; last = 0
            for k in range(2, 70):
                X, Y = int(x * w + k * math.cos(t)), int(y * h + k * math.sin(t))
                if not (0 <= X < w and 0 <= Y < h): break
                if g[Y, X] < 90: last = k
                elif k - last > 9 and last > 3: break
            ls.append(last)
        out.append(2 * statistics.median(ls))
    return round(statistics.median(out) / h, 4) if out else 0


def build(n):
    e = []; D = runpy.run_path(R(f'tools/prakt/src/{n}.py'))['D']
    crops, co = J(R(f'tools/prakt/crops/{n}.json')), J(R(f'tools/prakt/coords/{n}.json'))
    views, at = [], {}
    for vid, cap in D['views']:
        f = f'img/prakt/{n}-{vid}.webp'
        if not os.path.exists(R(f)): e.append('нет файла ' + f); continue
        h, w = cv2.imread(R(f)).shape[:2]; sh = crops[vid].get('sheet', 1)
        if sh > SHEETS.get(str(n), 1): e.append(f'вид {vid}: лист {sh}, а всего листов {SHEETS.get(str(n), 1)}')
        two(e, cap, 'подпись вида ' + vid); views.append(dict(id=vid, img=f, w=w, h=h, sheet=sh, cap=cap, **({'min': D['min'][vid]} if vid in D.get('min', {}) else {})))
        nm, tg = D.get('names', {}).get(vid, {}), D.get('tg', {}).get(vid, {})
        for c in co.get(vid, []):
            no = nm.get(c['k'], c['no'])
            if no == '?': e.append(f"вид {vid}: кружок #{c['k']} без номера (задайте names)"); continue
            if not no: continue
            a = dict(v=vid, x=c['x'], y=c['y'])
            t = tg.get(no) or ((c['tx'], c['ty']) if 'tx' in c else None)
            if t: a.update(tx=t[0], ty=t[1])
            at.setdefault(no, []).append(a)
        for no, (x, y, tx, ty) in D.get('drawn', {}).get(vid, {}).items():
            at.setdefault(no, []).append(dict(v=vid, x=x, y=y, tx=tx, ty=ty))
        c = ring(cv2.imread(R(f)), [(p['x'], p['y']) for l in at.values() for p in l if p['v'] == vid])
        if c: views[-1]['ring'] = c
        for m in D.get('marks', {}).get(vid, []):
            a = dict(v=vid, x=m[1], y=m[2], mark=1)
            if len(m) > 3: a.update(tx=m[3], ty=m[4])
            at.setdefault(m[0], []).append(a)
    vids = [v['id'] for v in views]; pts = []
    for no, (t, d) in D.get('pts', {}).items():
        two(e, t, f'номер {no}'); two(e, d, f'номер {no} пояснение')
        if no not in at: e.append(f'номер {no}: нет точки на рисунке'); continue
        for a in at[no]:
            if not all(0 <= a[k] <= 1 for k in ('x', 'y', 'tx', 'ty') if k in a): e.append(f'номер {no}: точка вне рисунка')
        pts.append(dict(id=no, t=t, d=d, at=at[no]))
    for no in at:
        if no not in D.get('pts', {}) and not D.get('nofind'): e.append(f'на рисунке есть номер {no}, а в pts его нет')
    pid = {p['id'] for p in pts}; out = dict(n=n, cmd=D['cmd'], views=views, pts=pts)
    two(e, D['cmd'], 'команда')
    if D.get('nofind'): out['nofind'] = 1
    if D.get('find'):
        if not 2 <= len(D['find']) <= 4: e.append('find: нужно 2–4 детали')
        for f in D['find']:
            if f['p'] not in pid: e.append(f"find: нет номера {f['p']}")
            two(e, f['hint'], f"find {f['p']} подсказка")
            if re.search(rf"(?<!\w){re.escape(f['p'])}(?!\w)", f['hint'][0]): e.append(f"find {f['p']}: подсказка выдаёт номер")
            for k in ('q', 'why'):
                if k in f: two(e, f[k], f"find {f['p']} {k}")
            for k, t in f.get('miss', {}).items():
                if k not in pid: e.append(f'find: нет номера {k}')
                two(e, t, 'find miss')
        out['find'] = D['find']
    elif not D.get('nofind'): e.append('нет find (или поставьте nofind)')
    if D.get('steps'):
        S = D['steps']
        if not 2 <= len(S['list']) <= 6: e.append('steps: нужно 2–6 состояний')
        for s in S['list']:
            two(e, s['t'], 'шаг'); two(e, s['x'], 'шаг'); v = s.get('v', vids[0] if vids else '')
            if v not in vids: e.append(f'шаг: нет рисунка {v}')
            for h in s.get('hl', []):
                if not any(a['v'] == v for a in at.get(h, [])) or h not in pid: e.append(f'шаг «{s["t"][0]}»: номера {h} нет на рисунке {v}')
        out['steps'] = S
    if D.get('m3d'):
        m = dict(D['m3d']); f = m.setdefault('src', f'models/uzly/{n}.glb')
        if not os.path.exists(R(f)): e.append('нет модели ' + f)
        else:
            have, ids = glb_parts(R(f)), [p['id'] for p in m['parts']]
            if set(ids) - have or have - set(ids): e.append(f'модель: в файле {sorted(have)}, в списке {ids}')
            if set(m['order']) - set(ids) or not m['order']: e.append('модель: порядок содержит лишнее')
            elif not apart(R(f), m['order']): e.append('модель: в порядке снятия есть деталь, которая не отходит')
            b = os.path.getsize(R(f)) / 1e6; t = f'{b:.1f}' if b >= .095 else f'{max(b, .01):.2f}'; m['mb'] = [t.replace('.', ','), t]
            if b > 6: e.append(f'модель тяжёлая: {b:.1f} МБ')
        for p in m['parts']:
            two(e, p['t'], 'деталь ' + p['id'])
            if p.get('d'): two(e, p['d'], 'деталь ' + p['id'])
        out['m3d'] = m
    if not D.get('tasks'): e.append('нет заданий')
    ids = [q['id'] for q in D.get('tasks', [])] + ([D['qr']['id']] if D.get('qr') else [])
    if len(set(ids)) != len(ids): e.append('повторяются id заданий')
    for q in D.get('tasks', []): task(e, q, D, vids, pid, 'задание')
    if D.get('qr'):
        task(e, D['qr'], D, vids, pid, 'QR')
        if any(q['q'][0] == D['qr']['q'][0] for q in D['tasks']): e.append('вопрос QR повторяет задание')
    elif n != 18: e.append('нет задания для входа по QR')
    out['tasks'] = D.get('tasks', []); out['qr'] = D.get('qr'); out['links'] = D['links']; out['src'] = D['src']
    if D.get('notype'): out['notype'] = 1  # самолёт под вопросом: в заголовке печати тип не пишется
    if not 1 <= len(D['links']) <= 3: e.append('links: нужна глава и связанный узел')
    for l in D['links']: two(e, l['t'], 'ссылка'); link(e, l['h'], 'ссылка')
    two(e, D['src'], 'источник')
    if not e:
        json.dump({k: v for k, v in out.items() if v is not None}, open(R(f'prakt/{n}.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    return e


if __name__ == '__main__':
    ns = [int(a) for a in sys.argv[1:]] or sorted(int(f[:-3]) for f in os.listdir(R('tools/prakt/src')) if re.fullmatch(r'\d+\.py', f))
    bad = 0
    for n in ns:
        er = build(n); bad += bool(er)
        print(f'№ {n}: ' + ('готово' if not er else f'{len(er)} ошибок'))
        for x in er: print('   ', x)
    ready = sorted(int(f[:-5]) for f in os.listdir(R('prakt')) if re.fullmatch(r'\d+\.json', f))
    json.dump(ready, open(R('prakt/index.json'), 'w')); podbor(ready)
    print(f'Готовых номеров: {len(ready)} из {len(POSTERS)}. Осталось: {", ".join(str(p) for p in POSTERS if p not in ready) or "нет"}')
    sys.exit(1 if bad else 0)
