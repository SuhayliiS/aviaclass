"""Рисунок листа без подписей и выносок: картинки листа, оси и контуры остаются, номера ставит сайт (marks).

page(p, box, keep, extra) -> (страница pymupdf без подписей, выноски [(подпись, x0, y0, x1, y1)] в пунктах листа).
keep — подписи, которые остаются на рисунке (обозначения сечений, осей, размеры); «*» оставляет все.
python3 tools/prakt/sheet.py лист.pdf   печатает все выноски листа.
"""
import math, sys
import pymupdf


def phrases(p):
    out = []
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            t = ''.join(s['text'] for s in l['spans']).strip()
            if t: out.append((t, pymupdf.Rect(l['bbox'])))
    return out


def near(r, q, d):
    return max(r.x0 - q.x, q.x - r.x1, r.y0 - q.y, q.y - r.y1, 0) <= d


def leaders(p, limit=9):
    """Выноска: сплошная тонкая тёмная ломаная без штриха, один конец которой стоит у подписи."""
    T = [t for t in phrases(p) if t[1].y0 > p.rect.height * .1 and len(t[0]) < 60]; L, skip = [], set()
    D = p.get_drawings()
    for i, d in enumerate(D):
        its = d['items']; c = d.get('color') or d.get('fill') or (0, 0, 0); b = d['rect']
        k = d.get('fill') or c  # у точки может быть белая обводка
        if max(k) < .35 and len(its) >= 3 and all(x[0] == 'c' for x in its) and max(b.width, b.height) < 4.2: skip.add(i); continue  # точка на конце выноски
        if d.get('fill') and max(d['fill']) < .3 and 7 < b.width < 17 and abs(b.width - b.height) < 1.5 and any(t.isdigit() and near(r, b.tl + (b.br - b.tl) * .5, 1) for t, r in T): skip.add(i); continue  # кружок номера
        if d['type'] != 's' or not its or len(its) > 3 or any(x[0] != 'l' for x in its) or d.get('dashes', '[] 0') not in ('[] 0', '') or (d.get('width') or 1) > 1.3 or max(c) > .35: continue
        ends = [its[0][1], its[-1][2]]; best = None
        if len(its) > 1:
            pts = [its[0][1]] + [x[2] for x in its]
        for e, o in (ends, ends[::-1]):
            for t, r in T:
                if near(r, e, limit) and not near(r, o, 1):
                    k = max(r.x0 - e.x, e.x - r.x1, r.y0 - e.y, e.y - r.y1, 0)
                    if best is None or k < best[0]: best = (k, t, e, o)
        if best and math.dist(best[2], best[3]) > 8: L.append((i, best[1], best[2], best[3])); skip.add(i)
    return D, L, skip


def cut_mark(d):
    """Метка сечения: короткий толстый штрих, линия стрелки и её наконечник."""
    b = d['rect']; its = d['items']; c = d.get('color') or d.get('fill') or (1,)
    return max(c) < .1 and max(b.width, b.height) < 9 and all(x[0] == 'l' for x in its) and (len(its) == 1 and (d.get('width') or 0) > .55 or len(its) in (2, 3) and d['type'] == 'f')


def page(p, box=None, keep=(), hold=(), cuts=False):
    """hold — номера линий, похожих на выноски, которые нужно оставить; cuts — убрать метки сечений."""
    R = p.rect; o = pymupdf.open(); q = o.new_page(width=R.width, height=R.height); q.doc = o  # документ держим, пока жива страница
    ims = {m[0]: m[1] for m in p.get_images(full=True)}
    for i in p.get_image_info(xrefs=True):
        if i['xref'] not in ims: continue
        px = pymupdf.Pixmap(p.parent, i['xref']); m = ims[i['xref']]
        if m: px = pymupdf.Pixmap(pymupdf.Pixmap(px, 0) if px.alpha else px, pymupdf.Pixmap(p.parent, m))
        q.insert_image(i['bbox'], pixmap=px)
    D, L, skip = leaders(p)
    for i, d in enumerate(D):
        if (i in skip or cuts and cut_mark(d)) and i not in hold: continue
        if d['rect'].get_area() > .8 * R.get_area(): continue  # белый фон листа закрыл бы картинки
        s = q.new_shape()
        for x in d['items']:
            if x[0] == 'l': s.draw_line(x[1], x[2])
            elif x[0] == 'c': s.draw_bezier(*x[1:5])
            elif x[0] == 're': s.draw_rect(x[1])
            elif x[0] == 'qu': s.draw_quad(x[1])
        s.finish(color=d.get('color'), fill=d.get('fill'), width=d.get('width') or (0 if not d.get('color') else 1), dashes=d.get('dashes') if d.get('dashes') not in ('[] 0', '') else None, closePath=bool(d.get('closePath')), even_odd=bool(d.get('even_odd')),
                 stroke_opacity=d.get('stroke_opacity') or 1, fill_opacity=d.get('fill_opacity') or 1)
        s.commit()
    return q, [(t, a.x, a.y, b.x, b.y) for _, t, a, b in L], [r for t, r in phrases(p) if '*' in keep or t in keep]


if __name__ == '__main__':
    p = pymupdf.open(sys.argv[1])[0]; W, H = p.rect.width, p.rect.height
    for i, t, a, b in leaders(p)[1]: print(i, t, [round(v, 4) for v in (a.x / W, a.y / H, b.x / W, b.y / H)])
