"""Фрагменты листов для практикума: PDF листов -> img/prakt/N-<вид>.webp и координаты номеров.

python3 tools/prakt/crop.py N [N ...]    PDF задаётся переменной PRAKT_PDF, страницы и рамки — tools/prakt/crops/N.json:
  {"вид": {"page": страница PDF с нуля, "box": [x0, y0, x1, y1] в долях листа, "w": ширина webp, "sheet": лист, "hide": [[x0, y0, x1, y1]…] закрыть белым,
  "pdf": путь от папки posters (новый лист, папка в PRAKT_BASE), "disc": радиус кружка в pt, если номера на листе остались текстом (без него номера ставит сайт, marks),
  "scan": 1 искать на новом листе напечатанные кружки по картинке,
  "raster": 1 взять только картинку, без выносок и подписей листа, "clean": 1 картинки и контуры листа без подписей и выносок (sheet.py), "hold": номера линий, которые оставить, "cuts": 1 убрать метки сечений}}
Печатает найденные кружки: номер (если текст не переведён в кривые, иначе «?»), центр кружка и конец выноски
в долях фрагмента; то же пишет в tools/prakt/coords/N.json. Для проверки пишет /tmp/prakt/N-<вид>.png с рамками и порядковыми метками #k.
"""
import json, os, sys
import cv2, numpy as np
import pymupdf
import sheet

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
C = lambda n: json.load(open(os.path.join(ROOT, f'tools/prakt/crops/{n}.json'), encoding='utf-8'))
DOC = pymupdf.open(os.environ.get('PRAKT_PDF', '/tmp/w/all.pdf')) if os.path.exists(os.environ.get('PRAKT_PDF', '/tmp/w/all.pdf')) else None
os.makedirs('/tmp/prakt', exist_ok=True); os.makedirs(os.path.join(ROOT, 'img/prakt'), exist_ok=True)


def discs(g, W):
    r = W * 13.0 / 1600
    b = (g < 70).astype('uint8')
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(r * .9), int(r * .9)))
    fill = cv2.morphologyEx(b, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(r * .8), int(r * .8))))
    o = cv2.morphologyEx(fill, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(r * 1.5), int(r * 1.5))))
    n, _, st, ce = cv2.connectedComponentsWithStats(o)
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if 1.3 * r < w < 2.9 * r and 1.3 * r < h < 2.9 * r and .8 < w / h < 1.25 and a > .68 * w * h:
            d = b[y:y + h, x:x + w]
            if .35 < d.mean() < .92:
                out.append((ce[i][0], ce[i][1], (w + h) / 4))
    return out


def only_images(p, box):
    """Только верхняя картинка листа в этом месте, без выносок и подписей: под ней на листе могут лежать закрытые старые."""
    R = p.rect; b = pymupdf.Rect(R.width * box[0], R.height * box[1], R.width * box[2], R.height * box[3])
    q = pymupdf.open().new_page(width=R.width, height=R.height)
    i = [i for i in p.get_image_info(xrefs=True) if (pymupdf.Rect(i['bbox']) & b).get_area() > .5 * b.get_area()][-1]
    m = next(m[1] for m in p.get_images(full=True) if m[0] == i['xref']); px = pymupdf.Pixmap(p.parent, i['xref'])
    if m: px = pymupdf.Pixmap(pymupdf.Pixmap(px, 0) if px.alpha else px, pymupdf.Pixmap(p.parent, m))
    q.insert_image(i['bbox'], pixmap=px)
    return q


for n in sys.argv[1:]:
    f0 = os.path.join(ROOT, f'tools/prakt/coords/{n}.json'); was = json.load(open(f0)) if os.path.exists(f0) else {}
    co = {}
    for vid, c in C(n).items():
        if not c.get('pdf') and DOC is None: co[vid] = was.get(vid, []); continue  # прежнего PDF нет: рисунок и координаты остаются
        p = pymupdf.open(os.path.join(os.environ.get('PRAKT_BASE', '/mnt/project-files/posters'), c['pdf']))[c['page']] if c.get('pdf') else DOC[c['page']]
        if c.get('raster'): p = only_images(p, c['box'])
        if c.get('clean'): p = sheet.page(p, None, hold=c.get('hold', ()), cuts=c.get('cuts'))[0]
        R = p.rect; x0, y0, x1, y1 = c['box']
        clip = pymupdf.Rect(R.width * x0, R.height * y0, R.width * x1, R.height * y1)
        z = 3508 / R.width
        if c.get('raster'): z = max(z, c.get('w', 1200) / clip.width)  # картинка в листе крупнее, чем её место
        px = p.get_pixmap(matrix=pymupdf.Matrix(z, z), clip=clip, alpha=False)
        im = np.frombuffer(px.samples, 'uint8').reshape(px.h, px.w, px.n)[:, :, ::-1].copy()
        for ex in c.get('hide', []):  # закрыть белым чужие подписи: доли фрагмента
            a, b_, c_, d = [int(v * s) for v, s in zip(ex, (px.w, px.h, px.w, px.h))]
            im[b_:d, a:c_] = 255
        w = min(c.get('w', 1200), px.w); h = round(px.h * w / px.w)
        small = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
        f = os.path.join(ROOT, 'img/prakt', f'{n}-{vid}.webp')
        cv2.imwrite(f, small, [cv2.IMWRITE_WEBP_QUALITY, 84])
        words = [((a + c2) / 2, (b + d) / 2, t) for a, b, c2, d, t, *_ in p.get_text('words') if len(t) <= 3]
        ds = [((a - clip.x0) * z, (b - clip.y0) * z, c['disc'] * z) for a, b, t in dict.fromkeys(words) if t.isdigit()] if c.get('disc') else [] if c.get('pdf') and not c.get('scan') else discs(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), 3508)  # новый лист без disc: номера рисует сайт (marks)
        ds = [d for d in ds if 0 < d[0] < px.w and 0 < d[1] < px.h and not any(a * px.w < d[0] < c_ * px.w and b_ * px.h < d[1] < e_ * px.h for a, b_, c_, e_ in c.get('hide', []))]
        L = []
        for d in p.get_drawings():
            for it in d['items']:
                if it[0] == 'l':
                    L.append(((it[1].x - clip.x0) * z, (it[1].y - clip.y0) * z, (it[2].x - clip.x0) * z, (it[2].y - clip.y0) * z))
        dbg = im.copy(); rows = []
        for k, (cx, cy, r) in enumerate(sorted(ds, key=lambda d: (round(d[1] / 60), d[0]))):
            t = [w_[2] for w_ in words if np.hypot((w_[0] - clip.x0) * z - cx, (w_[1] - clip.y0) * z - cy) < r]
            e = None; best = 0
            for a, b, c2, d in L:
                for s, q in (((a, b), (c2, d)), ((c2, d), (a, b))):
                    ln = np.hypot(q[0] - s[0], q[1] - s[1])
                    if np.hypot(s[0] - cx, s[1] - cy) < r * 1.35 and ln > max(r * 1.3, best) and 0 <= q[0] <= px.w and 0 <= q[1] <= px.h:
                        best = ln; e = q
            rows.append(dict(k=k, no=t[-1] if t else '?', x=round(cx / px.w, 4), y=round(cy / px.h, 4), **(dict(tx=round(e[0] / px.w, 4), ty=round(e[1] / px.h, 4)) if e else {})))
            cv2.circle(dbg, (int(cx), int(cy)), int(r + 6), (0, 0, 255), 3); cv2.putText(dbg, f'#{k}', (int(cx + r), int(cy - r)), 0, 1.1, (0, 0, 255), 3)
            if e:
                cv2.circle(dbg, (int(e[0]), int(e[1])), 14, (255, 0, 255), 4)
        s = min(1, 1500 / px.w)
        cv2.imwrite(f'/tmp/prakt/{n}-{vid}.png', cv2.resize(dbg, None, fx=s, fy=s, interpolation=cv2.INTER_AREA))
        print(f'№ {n} {vid}: {w}x{h}, {os.path.getsize(f) // 1024} КБ, кружков {len(rows)}')
        co[vid] = rows
        for r_ in rows:
            print('  ', json.dumps(r_, ensure_ascii=False))
    json.dump(co, open(os.path.join(ROOT, f'tools/prakt/coords/{n}.json'), 'w'), ensure_ascii=False, indent=0)
