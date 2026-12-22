# Чертежи (и запасные обложки) страниц самолётов из рендеров 3D-моделей. Обложки теперь из «Форсажа»: tools/pages/forsazh.py.
#   python3 tools/pages/side.py py <slug>.glb R/<slug>-side.png   (SUNZ=210)  — вид сбоку, нос влево
#   python3 tools/pages/q34.py <slug>.glb R/<slug>-q.png                      — вид 3/4 для карточки сравнения
#   python3 tools/3d/proj.py py,px,pz <slug>.glb R/<slug>-proj               — проекции линиями
# затем: python3 tools/pages/images.py R . slug1 slug2 …
import sys, os, subprocess
from PIL import Image
R, root, slugs = sys.argv[1], sys.argv[2], sys.argv[3:]
NAMES = {'mig-9': 'МиГ-9', 'su-9': 'Су-9', 'il-10': 'Ил-10', 'il-14': 'Ил-14', 'tu-104': 'Ту-104', 'tu-114': 'Ту-114', 'tu-124': 'Ту-124', 'tu-134': 'Ту-134'}
for s in slugs:
    im = Image.open(f'{R}/{s}-side.png').convert('RGBA'); im = im.crop(im.getbbox())
    pad = 12; c = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); c.paste(im, (pad, pad))
    if c.width > 1912: c = c.resize((1912, round(c.height * 1912 / c.width)), Image.LANCZOS)
    c.save(f'{root}/img/{s}-cut.webp', quality=88, method=6)
    q = Image.open(f'{R}/{s}-q.png').convert('RGBA'); q = q.crop(q.getbbox())
    k = min(600 / q.width, 320 / q.height); q = q.resize((round(q.width * k), round(q.height * k)), Image.LANCZOS)
    bg = Image.new('RGBA', (640, 360), (255, 255, 255, 255)); bg.alpha_composite(q, ((640 - q.width) // 2, (360 - q.height) // 2))
    bg.convert('RGB').save(f'{root}/img/{s}-sm.jpg', quality=85)
    subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), '..', '3d', 'compose.py'), f'{R}/{s}-proj', 'py', 'px', 'pz',
                    f'{root}/img/{s}-3v.svg', f'{NAMES[s]} — сверху, сбоку, спереди (проекции 3D-модели)', 'noflip', 'rot'], check=True)
