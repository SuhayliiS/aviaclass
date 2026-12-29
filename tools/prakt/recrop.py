"""Рисунки практикума с новых листов (альбом 28.12) без смены координат номеров.

  python3 tools/prakt/recrop.py «папка posters» N [N …]      взять рамку "new" из crops/N.json и переписать img/prakt/N-<вид>.webp
  python3 tools/prakt/recrop.py «папка posters» find N       найти прежний рисунок на новом листе и записать рамку (после смены листа)
"new": {"pdf": путь от папки posters, "page": страница с единицы, "box": [x0, y0, x1, y1] в долях листа}.
Новая вырезка совпадает с прежней по месту рисунка, поэтому точки в prakt/N.json и маски "hide" остаются.
"hand": 1 значит, что рамка задана заново и точки в src/N.py («drawn») пересчитаны под неё; размер и место прежнего рисунка тогда не соблюдаются.
Чужое с листа, чего на прежнем рисунке не было (соседние подписи, куски соседних видов), закрывается белым само.
Прежний рисунок для сверки берётся из git (REF, по умолчанию 9860aa7). Виды без "new" не трогаются.
Проверка: /tmp/prakt/N-<вид>.png, слева прежний рисунок, справа новый, с точками ответов.
"""
import json, os, subprocess, sys
import cv2, numpy as np, pymupdf

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REF = os.environ.get('REF', '9860aa7')
os.makedirs('/tmp/prakt', exist_ok=True)


def crops(n):
    f = f'{ROOT}/tools/prakt/crops/{n}.json'
    return f, json.load(open(f, encoding='utf-8'))


def old(n, v):
    b = subprocess.run(['git', '-C', ROOT, 'show', f'{REF}:img/prakt/{n}-{v}.webp'], capture_output=True, check=True).stdout
    return cv2.imdecode(np.frombuffer(b, 'uint8'), 1)


def page(base, c, W):
    p = pymupdf.open(os.path.join(base, c['pdf']))[c['page'] - 1]
    z = W / p.rect.width
    x = p.get_pixmap(matrix=pymupdf.Matrix(z, z), alpha=False)
    return np.frombuffer(x.samples, 'uint8').reshape(x.h, x.w, x.n)[:, :, 2::-1].copy()


def edges(i):
    return cv2.GaussianBlur(cv2.Canny(i, 60, 160), (0, 0), 1.5)


def find(S, o, ref):
    """Масштаб и место прежнего рисунка на листе: перебор ширины 0.35–1.7 от прежней."""
    k0 = 1120 / S.shape[1]; g = cv2.resize(cv2.cvtColor(S, 6), None, fx=k0, fy=k0, interpolation=3); E = edges(g); o = cv2.cvtColor(o, 6)
    best = (0,)
    for step, rng in ((.02, (.35, 1.7)), (.003, None)):
        a, b = rng or (best[1] - .03, best[1] + .03)
        for r in np.arange(a, b, step):
            k = ref * r * 1120 / o.shape[1]; t = cv2.resize(o, None, fx=k, fy=k, interpolation=3)
            if t.shape[0] >= g.shape[0] or t.shape[1] >= g.shape[1]: continue
            _, s, _, q = cv2.minMaxLoc(cv2.matchTemplate(E, edges(t), cv2.TM_CCOEFF_NORMED))
            if s > best[0]: best = (s, r, q[0] / g.shape[1], q[1] / g.shape[0], (q[0] + ref * r * 1120) / g.shape[1], (q[1] + o.shape[0] * k) / g.shape[0])
    return best


def clean(im, o):
    """Белым всё, что целиком стоит там, где у прежнего рисунка пусто."""
    k = max(im.shape[1] / 1000, 1); ink = lambda i, t: (cv2.cvtColor(i, 6) < t).astype('uint8')
    was = cv2.dilate(ink(cv2.resize(o, im.shape[1::-1], interpolation=cv2.INTER_CUBIC), 235), np.ones((int(9 * k) | 1,) * 2, 'uint8'))
    now = cv2.dilate(ink(im, 252), np.ones((3, 3), 'uint8'))
    n, lab, st, _ = cv2.connectedComponentsWithStats(now)
    hit = np.bincount(lab.ravel(), (was.ravel() > 0).astype(float), n)
    bad = [i for i in range(1, n) if hit[i] < .06 * st[i][4]]
    im[np.isin(lab, bad)] = 255
    return sum(st[i][4] for i in bad if st[i][4] > 60 * k * k)


def main(base, *ns):
    fnd = ns[0] == 'find'
    for n in ns[fnd:]:
        f, C = crops(n); D = json.load(open(f'{ROOT}/prakt/{n}.json', encoding='utf-8'))
        for v, c in C.items():
            if 'new' not in c: continue
            o = old(n, v); N = c['new']
            if fnd:
                r = find(page(base, N, 2800), o, c['box'][2] - c['box'][0]); N['box'] = [round(float(x), 5) for x in r[2:]]
                print(n, v, 'сходство %.2f, масштаб %.3f' % r[:2])
            x0, y0, x1, y1 = N['box']; W = max(3508, int(o.shape[1] / (x1 - x0)) + 1)
            S = page(base, N, W); H = S.shape[0]; S = cv2.copyMakeBorder(S, 60, 60, 60, 60, cv2.BORDER_CONSTANT, value=(255,) * 3)
            a, b, c1, d = [round(q * s) + 60 for q, s in zip(N['box'], (W, H, W, H))]
            im = S[b:d, a:c1].copy(); h, w = im.shape[:2]
            for e in c.get('hide', []) + N.get('hide', []):
                p, q, r, s = [int(max(0, x) * y) for x, y in zip(e, (w, h, w, h))]; im[q:s, p:r] = 255
            hand = N.get('hand'); cut = 0 if hand else clean(im, o)
            wh = (o.shape[1], round(o.shape[1] * h / w)) if hand else o.shape[1::-1]
            im = cv2.resize(im, wh, interpolation=cv2.INTER_AREA)
            cv2.imwrite(f'{ROOT}/img/prakt/{n}-{v}.webp', im, [cv2.IMWRITE_WEBP_QUALITY, 84])
            two = []
            for i in (o, im):
                i = i.copy()
                for pt in D['pts']:
                    for t in pt['at']:
                        if t['v'] == v:
                            if t.get('tx') is not None: cv2.circle(i, (int(t['tx'] * i.shape[1]), int(t['ty'] * i.shape[0])), 9, (255, 0, 255), 3)
                            cv2.circle(i, (int(t['x'] * i.shape[1]), int(t['y'] * i.shape[0])), 22, (0, 160, 0), 3)
                two.append(i)
            cv2.imwrite(f'/tmp/prakt/{n}-{v}.png', np.hstack([cv2.copyMakeBorder(i, 0, max(o.shape[0], im.shape[0]) - i.shape[0], 0, 0, cv2.BORDER_CONSTANT) for i in two])); print(n, v, o.shape[1::-1], 'закрыто чужого', cut)
        if fnd: json.dump(C, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main(*sys.argv[1:]) if len(sys.argv) > 2 else sys.exit(__doc__)
