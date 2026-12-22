# Обложки страниц самолётов из 4K-рендеров «Форсажа» (вид сбоку на белом фоне).
#   python3 tools/pages/forsazh.py <папка с FA-*.png> . 
# Фон убирается заливкой от краёв, мягкая тень у земли сохраняется полупрозрачной.
# Пишет img/<slug>-cut.webp (≤1912), img/<slug>-cut-1080.webp и img/<slug>-sm.jpg (640×360).
import sys, glob, os, numpy as np
from PIL import Image
from scipy import ndimage as nd
FA = {'FA-087': ('mig-9', 0), 'FA-099': ('su-9', 0), 'FA-044': ('il-10', 1), 'FA-046': ('il-14', 0),
      'FA-031': ('tu-104', 0), 'FA-032': ('tu-114', 0), 'FA-033': ('tu-124', 0), 'FA-036': ('tu-134', 0)}

def bgof(mask):
    lab, n = nd.label(mask)
    b = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    return np.isin(lab, list(b))

def cutout(src, wire):
    """wire=1: самолёт с антенной (замкнутые участки фона) и высоким шасси."""
    im = np.asarray(Image.open(src).convert('RGB')); I = im.astype(np.int16)
    d = 255 - I.min(2); s = I.max(2) - I.min(2); H, W = d.shape
    y0 = np.where((d > 170).sum(1) > 5)[0].max()          # нижняя точка колёс
    top = max(0, y0 - int((0.09 if wire else 0.035) * H))
    band = np.zeros(d.shape, bool); band[top:, :] = True
    bgA = bgof((d < 18) | ((d < 120) & (s < 12) & band))
    if wire:
        pw = (d <= 2) & ~bgA; lab, n = nd.label(pw); sz = nd.sum(pw, lab, range(1, n + 1))
        bgA |= np.isin(lab, [i + 1 for i, v in enumerate(sz) if v > 5000])
    plane = nd.binary_opening(~bgA, iterations=2)
    holes = nd.binary_fill_holes(plane) & ~plane
    lab, n = nd.label(holes); sz = nd.sum(holes, lab, range(1, n + 1))
    plane |= np.isin(lab, [i + 1 for i, v in enumerate(sz) if v < 3000])
    lab, n = nd.label(plane); sz = nd.sum(plane, lab, range(1, n + 1))
    plane = np.isin(lab, [i + 1 for i, v in enumerate(sz) if v > 1500])
    a = nd.gaussian_filter(plane.astype(np.float32), 0.7)
    sha = np.clip(d / 255 * 1.15, 0, 1) * bgA * (np.arange(H)[:, None] >= top)
    alpha = np.maximum(a, sha * (1 - a))
    o = Image.fromarray(np.dstack([(im * a[..., None]).astype(np.uint8), (alpha * 255).astype(np.uint8)]), 'RGBA')
    return o.crop(o.getbbox()), Image.fromarray(im)

src, root = sys.argv[1], sys.argv[2]
for f in sorted(glob.glob(os.path.join(src, '**', 'FA-*.png'), recursive=True)):
    k = os.path.basename(f)[:6]
    if k not in FA: continue
    slug, wire = FA[k]
    c, full = cutout(f, wire)
    pad = 12; cc = Image.new('RGBA', (c.width + 2 * pad, c.height + 2 * pad), (0, 0, 0, 0)); cc.paste(c, (pad, pad))
    big = cc.resize((1912, round(cc.height * 1912 / cc.width)), Image.LANCZOS)
    big.save(f'{root}/img/{slug}-cut.webp', quality=88, method=6)
    big.resize((1080, round(big.height * 1080 / 1912)), Image.LANCZOS).save(f'{root}/img/{slug}-cut-1080.webp', quality=86, method=6)
    sm = Image.new('RGBA', (640, 360), (255, 255, 255, 255)); k2 = min(600 / c.width, 320 / c.height)
    t = c.resize((round(c.width * k2), round(c.height * k2)), Image.LANCZOS)
    sm.alpha_composite(t, ((640 - t.width) // 2, (360 - t.height) // 2)); sm.convert('RGB').save(f'{root}/img/{slug}-sm.jpg', quality=86)
    print(slug, big.size)
