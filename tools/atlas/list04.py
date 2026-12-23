# Лист 04 «Геометрия крыла»: подписи хорд b₀ и bк по обозначениям курса (глава «Крыло»: η = b₀/bк).
# Правит только этот лист в atlas.html и четвёртую страницу двух PDF листов 01–06, остальное не трогает.
# Запуск из корня:  python3 tools/atlas/list04.py svg   — правка листа, SVG для печати в /tmp/list04-A3.svg и -A4.svg
#                   python3 tools/atlas/list04.py pdf A3.pdf A4.pdf   — вставить готовые страницы
import sys, re, io, base64

P = 'atlas.html'
s = open(P, encoding='utf8').read()

def sheet():
    a = s.index('<svg', s.index('id="s4"')); return a, s.index('</svg>', a) + 6

def b(i, size, rest):                 # b с нижним индексом тем же шрифтом
    k = round(size * .68, 1); d = round(size * .22, 1)
    return f'b<tspan font-size="{k}" dy="{d}">{i}</tspan><tspan dy="-{d}">{rest}</tspan>'

if sys.argv[1] == 'svg':
    i, j = sheet(); v = s[i:j]
    def sub(old, new):
        global v
        assert v.count(old) == 1, (v.count(old), old); v = v.replace(old, new)
    sub('S = l (b₀ + bₖ) / 2', 'S = l (' + b("0", 26, " + ") + b("к", 26, ") / 2"))
    sub('η = b₀ / bₖ', 'η = ' + b("0", 26, " / ") + b("к", 26, ""))
    sub('M371 439L439 439L439 464L371 464Z', 'M354 437L456 437L456 467L354 467Z')
    sub('>3,15</text>', f'>{b("0", 17, " = 3,15")}</text>')
    sub('<text x="730" y="408" font-size="15" fill="#1c1b19" text-anchor="middle" font-weight="650">1,05</text>',
        f'<text x="727" y="507" font-size="17" fill="#1c1b19" text-anchor="middle" font-weight="650">{b("к", 17, " = 1,05")}</text>')
    sub('<text x="58" y="636" font-size="16" fill="#54534e" text-anchor="start" font-weight="400">Корневая хорда — в плоскости симметрии. Концевая — у законцовки.</text>',
        ''.join(f'<text x="58" y="{y}" font-size="16" fill="#1c1b19" text-anchor="start" font-weight="400">{t}</text>' for y, t in (
            (630, b('0', 16, ' — корневая (центральная) хорда, в плоскости симметрии')),
            (654, b('к', 16, ' — концевая хорда, у законцовки')))))
    open(P, 'w', encoding='utf8').write(s[:i] + v + s[j:])
    open('/tmp/list04-A3.svg', 'w', encoding='utf8').write(v)
    # у раздаточной копии A4 своя подпись о масштабе
    sub('При печати на А3 без подгонки размах на листе равен 210 мм. Для расчёта используйте подписанные размеры.',
        'Эта копия уменьшена для раздаточного материала. Выполняйте расчёт по числам, указанным на схеме.')
    sub('М 1:50 при печати А3 в 100 %', 'Уменьшенная копия • размеры в метрах')
    open('/tmp/list04-A4.svg', 'w', encoding='utf8').write(v)
else:
    from pypdf import PdfReader, PdfWriter
    for name, new in zip(('Aviaclass_A3.pdf', 'Aviaclass_A4.pdf'), sys.argv[2:4]):
        m = re.search(r'download="' + re.escape(name) + r'" href="data:application/pdf;base64,([^"]+)"', s)
        old = PdfReader(io.BytesIO(base64.b64decode(m[1]))); page = PdfReader(new).pages[0]; w = PdfWriter()
        assert len(old.pages) == 6 and len(PdfReader(new).pages) == 1
        for n, p in enumerate(old.pages): w.add_page(page if n == 3 else p)
        w.add_metadata({k: v for k, v in (old.metadata or {}).items() if k == '/Title'})
        o = io.BytesIO(); w.write(o)
        s = s[:m.start(1)] + base64.b64encode(o.getvalue()).decode() + s[m.end(1):]
    open(P, 'w', encoding='utf8').write(s)
