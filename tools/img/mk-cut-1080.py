#!/usr/bin/env python3
"""Уменьшенные рендеры для карточек и телефона: img/<слаг>-cut.webp -> img/<слаг>-cut-1080.webp (ширина 1080 px).
Запуск из корня репозитория: python3 tools/img/mk-cut-1080.py  (нужен Pillow). Повторный запуск пересоздаёт только отсутствующие и устаревшие."""
import glob, os
from PIL import Image
for src in sorted(glob.glob('img/*-cut.webp')):
    dst = src[:-5] + '-1080.webp'
    if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
        continue
    im = Image.open(src)
    if im.width > 1080:
        im = im.resize((1080, round(im.height * 1080 / im.width)), Image.LANCZOS)
    im.save(dst, 'WEBP', quality=82, method=6)
    print(dst, os.path.getsize(src) // 1024, '->', os.path.getsize(dst) // 1024, 'KB')
