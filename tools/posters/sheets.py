"""Листы плакатов на страницах #uzly-N.

Новые листы лежат в img/uzly4/ (N.webp, N-2.webp… 1600 px и full/ 2800 px по длинной стороне), прежние в img/uzly3/.
Какие номера показывать новыми, задаёт uzly-idx.json: "a": {"57": {"n": 1, "p": 1}} (n листов, p=1 книжный).
Номера без записи в "a" показываются прежними листами (счёт листов в "s").

  python3 tools/posters/sheets.py album «папка posters» album.json   все листы альбома
  python3 tools/posters/sheets.py new 57 лист.pdf[#страница] [ещё.pdf…]  заменить листы одного номера
  python3 tools/posters/sheets.py back 57 [58 …]                      вернуть прежние листы
  python3 tools/posters/sheets.py thumbs                              пересобрать миниатюры каталога
После каждой команды миниатюры img/uzly-th.webp пересобираются сами. Нужны pdftoppm и Pillow.
"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IDX = os.path.join(ROOT, 'uzly-idx.json')
NEW, OLD = os.path.join(ROOT, 'img/uzly4'), os.path.join(ROOT, 'img/uzly3')
W, H, COLS = 300, 225, 8


def sheet(job):
    pdf, page, name = job
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(['pdftoppm', '-f', str(page), '-l', str(page), '-scale-to', '2800', '-singlefile', '-png', pdf, t + '/s'], check=True)
        im = Image.open(t + '/s.png').convert('RGB')
    im.save(f'{NEW}/full/{name}.webp', quality=80, method=6)
    k = 1600 / max(im.size)
    im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).save(f'{NEW}/{name}.webp', quality=82, method=6)
    return im.height > im.width


def put(idx, sheets):
    """sheets: {номер: [(pdf, страница), …]}"""
    jobs = [(n, (p, g, n if k == 1 else f'{n}-{k}')) for n, L in sheets.items() for k, (p, g) in enumerate(L, 1)]
    os.makedirs(NEW + '/full', exist_ok=True)
    with ThreadPoolExecutor(os.cpu_count()) as ex:
        tall = list(ex.map(sheet, [j for _, j in jobs]))
    for n, L in sheets.items():
        idx.setdefault('a', {})[n] = {'n': len(L), **({'p': 1} if any(t for (m, _), t in zip(jobs, tall) if m == n) else {})}


def thumbs(idx):
    th = idx['th']; rows = -(-len(th) // COLS)
    out = Image.new('RGB', (COLS * W, rows * H), 'white')
    for n, i in th.items():
        im = Image.open(f"{NEW if n in idx.get('a', {}) else OLD}/{n}.webp").convert('RGB')
        im.thumbnail((W, H), Image.LANCZOS)
        out.paste(im, (i % COLS * W + (W - im.width) // 2, i // COLS * H + (H - im.height) // 2))
    out.save(os.path.join(ROOT, 'img/uzly-th.webp'), quality=82, method=6)


def main(cmd, *a):
    idx = json.load(open(IDX, encoding='utf-8'))
    if cmd == 'album':
        S = {}
        for x in json.load(open(a[1], encoding='utf-8')):
            S.setdefault(str(x['n']), []).append((os.path.join(a[0], x['src']), x['src_page']))
        put(idx, S)
    elif cmd == 'new':
        put(idx, {a[0]: [((f.rsplit('#', 1) + ['1'])[0], int((f.rsplit('#', 1) + ['1'])[1])) for f in a[1:]]})
    elif cmd == 'back':
        for n in a:
            idx.get('a', {}).pop(n, None)
    elif cmd != 'thumbs':
        sys.exit(__doc__)
    if 'a' in idx:
        idx['a'] = dict(sorted(idx['a'].items(), key=lambda x: int(x[0])))
    thumbs(idx)
    with open(IDX, 'w', encoding='utf-8') as f:
        json.dump(idx, f, ensure_ascii=False)
    print('новые листы:', len(idx.get('a', {})), 'номеров,', sum(v['n'] for v in idx.get('a', {}).values()), 'листов')


if __name__ == '__main__':
    main(*sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)
