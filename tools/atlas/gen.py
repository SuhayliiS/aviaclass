# Генератор листов атласа «Введение в специальность», блок 07–12.
# Пишет SVG в atlas/svg/Aviaclass-NN.svg. Оформление повторяет листы 01–06.
import math, os, re, sys

W, H = 1200, 848.571
INK, MUTE, RED, FILL, RULE, PANEL, WHITE = '#1c1b19', '#54534e', '#ad361a', '#ede8dc', '#cbc5b7', '#f7f5ef', '#ffffff'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'atlas/svg'


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def rich(txt, size):
    """Нижний индекс: N_{ср}. Набирается тем же Golos Text, а не символами ₁ ᵢ, которых в шрифте нет."""
    out, dy = '', 0
    for i, part in enumerate(re.split(r'_\{(.+?)\}', str(txt))):
        if i % 2:
            out += f'<tspan font-size="{size * .7:g}" dy="{size * .22:g}">{esc(part)}</tspan>'; dy = size * .22
        elif part:
            out += f'<tspan dy="{-dy:g}">{esc(part)}</tspan>' if dy else esc(part); dy = 0
    return out


class S:
    def __init__(s, n, title, sub, label):
        s.n, s.title, s.sub, s.label = n, title, sub, label
        s.ns, s.fn = f'{n:02d}', f'Aviaclass-{n:02d}.svg'
        s.b = []

    def t(s, x, y, txt, size=16, fill=INK, anchor='start', w=400, style=''):
        s.b.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{w}"{style}>{rich(txt, size)}</text>')

    def p(s, d, fill='none', stroke=INK, sw=1.65, dash=None, extra=''):
        da = f' stroke-dasharray="{dash}"' if dash else ''
        s.b.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{da}{extra}/>')

    def line(s, x1, y1, x2, y2, stroke=INK, sw=1.65, dash=None):
        s.p(f'M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}', stroke=stroke, sw=sw, dash=dash)

    def circ(s, cx, cy, r, fill='none', stroke=INK, sw=1.65, dash=None):
        da = f' stroke-dasharray="{dash}"' if dash else ''
        s.b.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{da}/>')

    def rect(s, x, y, w, h, fill='none', stroke=INK, sw=1.65):
        s.p(f'M{x:.1f} {y:.1f}h{w:.1f}v{h:.1f}h{-w:.1f}Z', fill=fill, stroke=stroke, sw=sw)

    def poly(s, pts, fill='none', stroke=INK, sw=1.65, close=True, dash=None):
        d = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ('Z' if close else '')
        s.p(d, fill=fill, stroke=stroke, sw=sw, dash=dash)

    def callout(s, n, px, py, lx, ly, color=INK):
        # выноска: точка на детали, линия, кружок с номером
        s.circ(px, py, 3.2, fill=color, stroke='none')
        s.line(px, py, lx, ly, stroke=color, sw=1.2)
        s.circ(lx, ly, 13, fill=WHITE, stroke=color, sw=1.6)
        s.t(lx, ly + 5.5, n, 15, color, 'middle', 650)

    def wrap(s, x, y, txt, size=16, fill=INK, width=60, lh=None, w=400):
        lh = lh or size * 1.35
        txt = txt.replace('с. ', 'с.\u00a0').replace('т. ', 'т.\u00a0').replace('гл. ', 'гл.\u00a0')
        words, line, lines = [w for w in txt.split(' ') if w], '', []
        for wd in words:
            if len(line) + len(wd) + 1 > width and line:
                lines.append(line); line = wd
            else:
                line = (line + ' ' + wd).strip()
        if line:
            lines.append(line)
        for i, l in enumerate(lines):
            s.t(x, y + i * lh, l, size, fill, 'start', w)
        return y + len(lines) * lh

    def frame(s, question):
        top = [
            f'<text x="40" y="39" font-size="14" fill="{RED}" text-anchor="start" font-weight="650">САМАРСКИЙ УНИВЕРСИТЕТ     /     ВВЕДЕНИЕ В СПЕЦИАЛЬНОСТЬ                                         1 КУРС</text>',
            f'<text x="1160" y="39" font-size="14" fill="{INK}" text-anchor="end" font-weight="650">САМОЛЁТНЫЙ КЛАСС     /     ЛИСТ {s.ns}     /     БЛОК {getattr(s, 'block', '07–12')}</text>',
            f'<text x="40" y="91" font-size="42" fill="{INK}" text-anchor="start" font-weight="650">{esc(s.title)}</text>',
            f'<text x="40" y="126" font-size="18" fill="{MUTE}" text-anchor="start" font-weight="400">{esc(s.sub)}</text>',
            f'<path d="M40 145L1160 145" fill="none" stroke="{INK}" stroke-width="2"/>',
            f'<path d="M40 788L1160 788" fill="none" stroke="{INK}" stroke-width="1.4"/>',
            f'<text x="40" y="814" font-size="13" fill="{MUTE}" text-anchor="start" font-weight="400">Кафедра конструкции и проектирования летательных аппаратов</text>',
            f'<text x="1160" y="814" font-size="13" fill="{MUTE}" text-anchor="end" font-weight="400">Без масштаба     /     aviaclass</text>',
        ]
        if question:
            q, a = question
            top += [f'<path d="M40 685L1160 685L1160 767L40 767Z" fill="{PANEL}" stroke="none"/>',
                    f'<path d="M40 685L45 685L45 767L40 767Z" fill="{RED}" stroke="none"/>',
                    f'<text x="63" y="715" font-size="18" fill="{INK}" text-anchor="start" font-weight="650">{rich(q, 18)}</text>',
                    f'<text x="63" y="745" font-size="16" fill="{MUTE}" text-anchor="start" font-weight="400">{rich(a, 16)}</text>']
        return top

    def side(s, items):
        # правая колонка: заголовки и текст
        s.line(775, 171, 775, 655, stroke=RULE, sw=1)
        y = 194
        for head, body in items:
            s.t(801, y, head, 17, RED if head.startswith('0') else INK, 'start', 650)
            y += 26
            for para in body:
                y = s.wrap(801, y, para, 15, MUTE if not para.startswith('•') else INK, getattr(s, 'cols', 43), 20) + 6
            y += 14
        return y

    def save(s, question):
        body = s.frame(question) + s.b
        svg = (f'<svg role="img" aria-label="{esc(s.label)}" xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" '
               f'viewBox="0 0 1200 848.571" font-family="Golos Text,Arial,sans-serif" stroke-linecap="round" stroke-linejoin="round">'
               + ''.join(body) + '</svg>')
        os.makedirs(OUT, exist_ok=True)
        open(os.path.join(OUT, s.fn), 'w', encoding='utf-8').write(svg)
        return svg


def ring(cx, cy, r, n=72):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


# ---------------- 07 Поперечные сечения фюзеляжа ----------------
def sheet07():
    s = S(7, 'Поперечные сечения фюзеляжа', 'Сечение поперёк фюзеляжа по трём конструктивно-силовым схемам. Условные схемы, без масштаба.', 'Поперечные сечения фюзеляжа')
    s.t(47, 194, '01    Три схемы в сечении', 21, INK, 'start', 650)
    cy = 395
    cols = [(160, 'Ферменная'), (405, 'Монокок'), (632, 'Полумонокок')]
    for cx, name in cols:
        s.t(cx, 262, name, 19, INK, 'middle', 650)
    # ферменная: четыре лонжерона в углах, стойки и раскосы, полотняная обшивка снаружи
    cx = 160; a = 82
    s.p(f'M{cx-a-12} {cy-a-12}h{2*a+24}v{2*a+24}h{-2*a-24}Z', stroke=MUTE, sw=1.2, dash='6 4')
    s.rect(cx - a, cy - a, 2 * a, 2 * a, stroke=INK, sw=2.4)
    s.line(cx - a, cy - a, cx + a, cy + a, sw=1.6); s.line(cx + a, cy - a, cx - a, cy + a, sw=1.6)
    for dx, dy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
        s.circ(cx + dx * a, cy + dy * a, 7.5, fill=INK, stroke='none')
    s.callout('4', cx - a, cy + a, cx - a - 10, cy + a + 48)
    s.callout('5', cx - 40, cy + 40, cx + 20, cy + a + 48)
    s.callout('1', cx + a + 12, cy + 30, cx + a + 34, cy + 70)
    # монокок: обшивка и шпангоут
    cx = 405; R = 95
    s.circ(cx, cy, R, fill=FILL, stroke=INK, sw=3.2)
    s.circ(cx, cy, R - 15, fill='#f6f3ec', stroke=INK, sw=1.4)
    s.callout('1', cx - R * .5, cy - R * .866, cx - 70, cy - 122)
    s.callout('2', cx, cy + R - 15, cx, cy + 126)
    # полумонокок: обшивка, шпангоут, стрингеры, лонжероны
    cx = 632
    s.circ(cx, cy, R, fill=FILL, stroke=INK, sw=2.4)
    s.circ(cx, cy, R - 16, fill='#f6f3ec', stroke=INK, sw=1.4)
    for i in range(20):
        ang = 2 * math.pi * i / 20 + math.pi / 20
        x, y = cx + (R - 6) * math.cos(ang), cy + (R - 6) * math.sin(ang)
        s.b.append(f'<rect x="{x-3.5:.1f}" y="{y-3.5:.1f}" width="7" height="7" fill="{INK}" transform="rotate({math.degrees(ang):.1f} {x:.1f} {y:.1f})"/>')
    for ang in (math.radians(-40), math.radians(-140), math.radians(40), math.radians(140)):
        x, y = cx + (R - 9) * math.cos(ang), cy + (R - 9) * math.sin(ang)
        s.b.append(f'<rect x="{x-7:.1f}" y="{y-6:.1f}" width="14" height="12" fill="{RED}" transform="rotate({math.degrees(ang):.1f} {x:.1f} {y:.1f})"/>')
    s.callout('3', cx + (R - 6) * math.cos(math.pi / 20), cy + (R - 6) * math.sin(math.pi / 20), cx + 122, cy + 10)
    x4, y4 = cx + (R - 9) * math.cos(math.radians(-40)), cy + (R - 9) * math.sin(math.radians(-40))
    s.callout('4', x4, y4, cx + 112, cy - 112, RED)
    s.callout('2', cx - (R - 16) * .5, cy + (R - 16) * .866, cx - 64, cy + 126)
    s.t(160, 562, 'Нагрузку несут', 15, MUTE, 'middle'); s.t(160, 582, 'стержни фермы', 15, MUTE, 'middle')
    s.t(405, 562, 'Форму держат шпангоуты,', 15, MUTE, 'middle'); s.t(405, 582, 'нагрузку несёт обшивка', 15, MUTE, 'middle')
    s.t(632, 562, 'Обшивку подкрепляют', 15, MUTE, 'middle'); s.t(632, 582, 'стрингеры и лонжероны', 15, MUTE, 'middle')
    s.t(58, 628, '1 обшивка   2 шпангоут   3 стрингер   4 лонжерон   5 раскос фермы', 16, INK, 'start', 650)
    s.t(58, 652, 'Пунктир у фермы — обшивка поверх каркаса. Красным — лонжероны полумонокока.', 15, MUTE)
    s.side([
        ('02    Что читать в сечении', ['Сечение показывает, какие элементы держат форму и несут нагрузку. Чем больше в схеме работает обшивка, тем меньше отдельных стержней.']),
        ('03    Связь с курсом', ['Глава «Фюзеляж». Плакат 75 — технологические разъёмы передней части фюзеляжа Ту-124.']),
        ('04    Источник', ['FAA-H-8083-31A, Airframe, т. 1, гл. 1: рис. 1-15, 1-16, 1-17 на с. 1-9; о герметичных фюзеляжах — с. 1-10.', 'Форма сечения выбирается по условиям компоновки: Корольков О. Н., Юдкевич Б. А. Эскизное проектирование самолёта. КуАИ, 1981, с. 18.'])])
    return s.save(('Почему почти все самолёты с герметичной кабиной полумонококовые?',
                   'Подсказка: давление и его циклы каждый полёт нагружают фюзеляж (FAA-H-8083-31A, с. 1-10).'))


# ---------------- 08 Силовой набор фюзеляжа ----------------
def sheet08():
    s = S(8, 'Силовой набор фюзеляжа', 'Отсек полумонококового фюзеляжа, вид сбоку. Часть обшивки снята. Условная схема, без масштаба.', 'Силовой набор фюзеляжа')
    s.t(47, 194, '01    Отсек с выносками', 21, INK, 'start', 650)
    x0, x1, y0, y1 = 70, 740, 250, 560
    # обшивка на левой трети
    s.rect(x0, y0, 230, y1 - y0, fill=FILL, stroke='none')
    for i in range(6):
        for j in range(11):
            s.circ(x0 + 14 + i * 40, y0 + 14 + j * 28, 1.4, fill=MUTE, stroke='none')
    # стрингеры
    for k in range(1, 10):
        y = y0 + k * (y1 - y0) / 10
        s.line(x0, y, x1, y, stroke=INK if k not in (2, 8) else RED, sw=1.1 if k not in (2, 8) else 3.4)
    # шпангоуты
    frames = [x0 + i * 67 for i in range(11)]
    for i, x in enumerate(frames):
        heavy = (i == 6)
        s.line(x, y0, x, y1, sw=4.2 if heavy else 1.8)
        if heavy:
            s.line(x + 8, y0, x + 8, y1, sw=4.2)
    s.line(x0, y0, x1, y0, sw=2.4); s.line(x0, y1, x1, y1, sw=2.4)
    hx = frames[6] + 4
    # узел крепления крыла у силового шпангоута
    s.poly([(hx - 46, y1), (hx + 46, y1), (hx + 30, y1 + 46), (hx - 30, y1 + 46)], fill=WHITE, sw=1.8)
    s.circ(hx - 14, y1 + 24, 6, fill=WHITE); s.circ(hx + 14, y1 + 24, 6, fill=WHITE)
    s.p(f'M{hx-120} {y1+46}L{hx+160} {y1+46}', stroke=MUTE, sw=1.2, dash='6 4')
    s.t(hx + 166, y1 + 51, 'крыло', 15, MUTE)
    # косынка на пересечении
    gx, gy = frames[8], y0 + 2 * (y1 - y0) / 10
    s.poly([(gx, gy), (gx + 26, gy), (gx, gy + 26)], fill=INK, stroke=INK, sw=1)
    s.poly([(gx, gy), (gx - 26, gy), (gx, gy - 26)], fill=INK, stroke=INK, sw=1)
    s.callout('1', x0 + 120, y0 + 160, x0 + 60, y0 - 34)
    s.callout('2', frames[4], y0 + 70, frames[4] - 10, y0 - 40)
    s.callout('3', hx + 4, y0 + 120, hx + 30, y0 - 40)
    s.callout('4', frames[9] + 30, y0 + 5 * (y1 - y0) / 10, x1 + 18, y0 + 120)
    s.callout('5', frames[9] + 30, y0 + 8 * (y1 - y0) / 10, x1 + 18, y1 - 30, RED)
    s.callout('6', gx + 6, gy + 6, gx + 30, y0 - 40)
    s.callout('7', hx - 30, y1 + 30, hx - 100, y1 + 84)
    s.side([
        ('02    Обозначения', ['1 обшивка · 2 шпангоут · 3 силовой шпангоут · 4 стрингер · 5 лонжерон · 6 косынка · 7 узел крепления крыла']),
        ('03    Как работают', ['Стрингеры многочисленны и легки: они держат форму и крепят обшивку. Лонжероны вместе с обшивкой несут изгиб. Самые тяжёлые шпангоуты ставят там, где приходят сосредоточенные силы, например у крепления крыла.']),
        ('04    Связь с курсом', ['Глава «Фюзеляж». Плакат 75 (Ту-124): стыки отсеков передней части фюзеляжа.']),
        ('05    Источник', ['FAA-H-8083-31A, т. 1, гл. 1: рис. 1-17 (с. 1-9), рис. 1-18 (с. 1-10), текст на с. 1-9 — 1-10.'])])
    return s.save(('Чем стрингер отличается от лонжерона, если оба идут вдоль фюзеляжа?',
                   'Сравните их число, сечение и то, какую нагрузку каждый несёт (лист 08, блок 03).'))


# ---------------- 09 Конструкция крыла ----------------
def airfoil(c, t=0.12, m=0.02, p=0.4, n=60):
    up, lo = [], []
    for i in range(n + 1):
        x = (1 - math.cos(math.pi * i / n)) / 2
        yt = 5 * t * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1015 * x ** 4)
        yc = m / p ** 2 * (2 * p * x - x * x) if x < p else m / (1 - p) ** 2 * ((1 - 2 * p) + 2 * p * x - x * x)
        up.append((x, yc + yt)); lo.append((x, yc - yt))
    return up, lo


def af_piece(up, lo, a, b):
    U = [q for q in up if a <= q[0] <= b]
    L = [q for q in lo if a <= q[0] <= b]
    return U + L[::-1]


def tf(pts, ox, oy, sc, rot=0, px=0, py=0, dx=0, dy=0):
    out = []
    r = math.radians(rot)
    for x, y in pts:
        x0, y0 = x - px, y - py
        xr = x0 * math.cos(r) + y0 * math.sin(r) + px + dx
        yr = -x0 * math.sin(r) + y0 * math.cos(r) + py + dy
        out.append((ox + xr * sc, oy - yr * sc))
    return out


def sheet09():
    s = S(9, 'Крыло: лонжероны, нервюры, стрингеры, обшивка', 'Консоль в плане (часть обшивки снята) и поперечное сечение. Условная схема, без масштаба.', 'Конструкция крыла')
    s.cols = 42
    s.t(47, 194, '01    Консоль в плане', 21, INK, 'start', 650)
    # консоль: корень слева, законцовка справа
    R0, R1 = (90, 230), (90, 430)
    T0, T1 = (720, 300), (720, 400)
    s.poly([R0, T0, T1, R1], fill=WHITE, sw=2.2)
    # обшивка на правой части
    s.poly([(470, 230 + (300 - 230) * (380 / 630)), T0, T1, (470, 430 - (430 - 400) * (380 / 630))], fill=FILL, stroke='none')
    s.poly([R0, T0, T1, R1], sw=2.2)

    def ed(f, x):  # линия на доле хорды f при координате x
        k = (x - 90) / 630
        yl = 230 + (300 - 230) * k; yt = 430 + (400 - 430) * k
        return yl + f * (yt - yl)
    # лонжероны
    for f, col in ((0.18, RED), (0.66, RED)):
        s.line(90, ed(f, 90), 720, ed(f, 720), stroke=col, sw=4)
    # стрингеры
    for f in (0.3, 0.42, 0.54):
        s.line(90, ed(f, 90), 470, ed(f, 470), sw=1.1)
    # нервюры
    for x in range(90, 721, 63):
        s.line(x, ed(0, x), x, ed(1, x), sw=1.8 if x not in (90, 342) else 3.4)
    s.callout('1', 560, ed(0.18, 560), 560, 210, RED)
    s.callout('2', 300, ed(0.66, 300), 300, 470, RED)
    s.callout('3', 405, ed(0.85, 405), 420, 470)
    s.callout('4', 200, ed(0.42, 200), 150, 470)
    s.callout('5', 600, ed(0.5, 600), 640, 470)
    s.callout('6', 342, ed(0.05, 342), 380, 210)
    s.t(84, 336, 'корень', 13, MUTE, 'end')
    # положение сечения А–А
    for y1, y2, yt in ((ed(0, 255) - 22, ed(0, 255) - 4, ed(0, 255) - 12), (ed(1, 255) + 4, ed(1, 255) + 22, ed(1, 255) + 20)):
        s.line(255, y1, 255, y2, stroke=RED, sw=2)
        s.t(248, yt, 'А', 15, RED, 'end', 650)
    # сечение
    s.t(47, 520, '02    Сечение А–А', 21, INK, 'start', 650)
    up, lo = airfoil(1)
    ox, oy, sc = 150, 600, 520
    s.poly(tf(up + lo[::-1], ox, oy, sc), fill=FILL, sw=2)
    for f in (0.18, 0.66):
        yu = [q for q in up if q[0] >= f][0][1]; yl = [q for q in lo if q[0] >= f][0][1]
        X = ox + f * sc
        s.line(X, oy - yu * sc + 4, X, oy - yl * sc - 4, stroke=RED, sw=3)
        s.line(X - 9, oy - yu * sc + 4, X + 9, oy - yu * sc + 4, stroke=RED, sw=4)
        s.line(X - 9, oy - yl * sc - 4, X + 9, oy - yl * sc - 4, stroke=RED, sw=4)
    for f in (0.3, 0.42, 0.54):
        for surf in (up, lo):
            y = [q for q in surf if q[0] >= f][0][1]
            s.circ(ox + f * sc, oy - y * sc + (4 if surf is up else -4), 3.6, fill=INK, stroke='none')
    xs = ox + .18 * sc
    s.callout('7', xs + 9, oy - [q for q in up if q[0] >= .18][0][1] * sc + 4, xs - 40, 548, RED)
    s.callout('8', xs, oy - 2, xs - 70, 650, RED)
    xa, xb = ox + .18 * sc, ox + .66 * sc
    s.p(f'M{xa:.1f} 643V655H{xb:.1f}V643', stroke=MUTE, sw=1.2)
    s.t(ox + 0.42 * sc, 674, 'кессон между лонжеронами', 15, MUTE, 'middle')
    s.side([
        ('03    Обозначения', ['1 передний лонжерон · 2 задний лонжерон · 3 нервюра · 4 стрингер · 5 обшивка · 6 силовая нервюра · 7 пояс лонжерона · 8 стенка лонжерона']),
        ('04    Как работают', ['Лонжероны — главные продольные элементы крыла, как лонжероны фюзеляжа. Нервюры дают профилю форму. В работающей обшивке нагрузку несут и обшивка со стрингерами.']),
        ('05    Связь с курсом', ['Глава «Крыло». Плакаты 65 (средняя часть крыла Ту-124), 72 (центроплан Ту-134), 73 (консольная часть крыла).']),
        ('06    Источник', ['FAA-H-8083-31A, т. 1, гл. 1: рис. 1-23, 1-24 (с. 1-13), рис. 1-26 (с. 1-14), рис. 1-35 (с. 1-18). PHAK, гл. 3, рис. 3-7 (с. 3-5).'])])
    return s.save(('Какой элемент даёт крылу форму профиля, а какой несёт основной изгиб?',
                   'У экспоната Ил-28 найдите рядовую нервюру и лонжерон (Резниченко Г. А., 1994, с. 9–10).'))


# ---------------- 10 Механизация крыла ----------------
def sheet10():
    s = S(10, 'Механизация передней и задней кромок', 'Серым — убрано, красным — выпущено. Профиль условный, углы отклонения не в масштабе.', 'Механизация крыла')
    up, lo = airfoil(1, t=0.12, m=0.02)
    sc = 220
    cells = [(60, 230, 'Предкрылок', 'le_slat'), (60, 380, 'Отклоняемый носок', 'le_nose'), (60, 530, 'Щиток Крюгера', 'le_kr'),
             (420, 230, 'Простой закрылок', 'te_plain'), (420, 380, 'Щиток', 'te_split'), (420, 530, 'Выдвижной (Фаулера)', 'te_fowler')]
    s.t(47, 186, '01    Передняя кромка', 19, INK, 'start', 650)
    s.t(407, 186, '02    Задняя кромка', 19, INK, 'start', 650)

    def yat(surf, x):
        return [q for q in surf if q[0] >= x][0][1]
    for x, y, name, kind in cells:
        ox, oy = x + 40, y + 62
        s.t(x, y + 6, name, 16, INK, 'start', 650)
        if kind.startswith('le'):
            cut = 0.16
            main = af_piece(up, lo, cut, 1)
            if kind == 'le_kr':
                main = af_piece(up, lo, 0, 1)
            s.poly(tf(main, ox, oy, sc), fill=FILL, sw=1.6)
            if kind == 'le_slat':
                piece = af_piece(up, lo, 0, cut)
                s.poly(tf(piece, ox, oy, sc), fill='none', stroke=MUTE, sw=1.4, dash='5 4')
                s.poly(tf(piece, ox, oy, sc, rot=-18, px=cut, py=0, dx=-0.07, dy=-0.035), fill=WHITE, stroke=RED, sw=2.2)
                s.t(x + 40, y + 112, 'между предкрылком и крылом — щель', 13, MUTE)
            elif kind == 'le_nose':
                piece = af_piece(up, lo, 0, cut)
                s.poly(tf(piece, ox, oy, sc), stroke=MUTE, sw=1.4, dash='5 4')
                s.poly(tf(piece, ox, oy, sc, rot=-25, px=cut, py=yat(up, cut) - 0.01), fill=WHITE, stroke=RED, sw=2.2)
                s.t(x + 40, y + 112, 'носок поворачивается вниз', 13, MUTE)
            else:
                hx, hy = 0.13, yat(lo, 0.13)
                panel = [(0.03, hy + 0.006), (0.16, hy + 0.006), (0.16, hy - 0.008), (0.03, hy - 0.008)]
                s.poly(tf(panel, ox, oy, sc), stroke=MUTE, sw=1.4, dash='5 4')
                s.poly(tf(panel, ox, oy, sc, rot=140, px=0.03, py=hy), fill=RED, stroke=RED, sw=1.5)
                s.t(x + 40, y + 112, 'панель выходит из нижней поверхности вперёд', 13, MUTE)
        else:
            cut = 0.74
            main = af_piece(up, lo, 0, cut)
            if kind == 'te_split':
                main = af_piece(up, lo, 0, 1)
                s.poly(tf(main, ox, oy, sc), fill=FILL, sw=1.6)
                ys = yat(lo, cut)
                plate = [(cut, ys), (1, 0.002)]
                s.poly(tf(plate, ox, oy, sc), stroke=MUTE, sw=1.4, close=False, dash='5 4')
                s.poly(tf(plate, ox, oy, sc, rot=40, px=cut, py=ys), stroke=RED, sw=3.2, close=False)
                s.t(x + 40, y + 112, 'опускается пластина, верх крыла на месте', 13, MUTE)
                continue
            s.poly(tf(main, ox, oy, sc), fill=FILL, sw=1.6)
            flap = af_piece(up, lo, cut, 1)
            s.poly(tf(flap, ox, oy, sc), stroke=MUTE, sw=1.4, dash='5 4')
            if kind == 'te_plain':
                s.poly(tf(flap, ox, oy, sc, rot=30, px=cut, py=0.0), fill=WHITE, stroke=RED, sw=2.2)
                s.t(x + 40, y + 112, 'хвостовая часть поворачивается на шарнире', 13, MUTE)
            else:
                s.poly(tf(flap, ox, oy, sc, rot=30, px=cut, py=0.0, dx=0.16, dy=-0.03), fill=WHITE, stroke=RED, sw=2.2)
                s.t(x + 40, y + 112, 'уходит назад и вниз: растёт и площадь', 13, MUTE)
    s.side([
        ('03    Что меняется', ['Закрылки увеличивают кривизну профиля. Выдвижной закрылок ещё и уходит назад, увеличивая площадь. Предкрылок открывает щель: воздух из-под крыла выходит на верхнюю поверхность на больших углах атаки.']),
        ('04    Связь с курсом', ['Глава «Крыло». Плакат 10 — внутренний предкрылок Ту-154. Плакат 80 — механизм навески закрылков Ан-124. Экспонат Ту-154: балка закрылка и предкрылок (Резниченко Г. А., 1994, с. 14).']),
        ('05    Источник', ['FAA-H-8083-31A, т. 1, гл. 1: рис. 1-63 (с. 1-29), рис. 1-65 (с. 1-30), рис. 1-66 и 1-67 (с. 1-31); описание закрылков — с. 1-30.'])])
    return s.save(('Какой из трёх закрылков меняет не только кривизну, но и площадь крыла?',
                   'Сравните красный и серый контуры в ячейках задней кромки.'))


# ---------------- 11 Схемы шасси ----------------
def plane_side(s, ox, oy, tail_down):
    # условный силуэт: фюзеляж, крыло (пунктир), киль
    ang = 8 if tail_down else 0
    r = math.radians(ang)

    def T(x, y):
        return (ox + x * math.cos(r) - y * math.sin(r), oy + x * math.sin(r) + y * math.cos(r))
    body = [(-170, 0), (-150, -18), (-100, -26), (150, -22), (210, -14), (230, -40), (255, -40), (250, -6), (230, 4), (-150, 12)]
    s.poly([T(*p) for p in body], fill=FILL, sw=2)
    s.poly([T(-30, -2), T(40, -2)], stroke=INK, sw=4, close=False)
    return T


def sheet11():
    s = S(11, 'Схемы шасси: носовая и хвостовая опоры', 'Вид сбоку на стоянке. Показано положение центра масс относительно основных опор. Без масштаба.', 'Схемы шасси')
    for k, (title, tail) in enumerate((('01    С носовой опорой (трёхопорная)', False), ('02    С хвостовой опорой', True))):
        y = 194 + k * 258
        s.t(47, y, title, 21, INK, 'start', 650)
        ox, oy = 390, y + 100
        T = plane_side(s, ox, oy, tail)
        ground = oy + (95 if not tail else 70)
        s.line(80, ground, 720, ground, stroke=MUTE, sw=1.4)
        for gx in range(80, 721, 18):
            s.line(gx, ground, gx - 10, ground + 10, stroke=MUTE, sw=1)
        cg = T(-10, -6)
        if not tail:
            mains = T(20, 8); nose = T(-135, 10)
            for (a, b) in ((mains, 36), (nose, 26)):
                s.line(a[0], a[1], a[0], ground - b / 2 - 2, sw=3)
                s.circ(a[0], ground - b / 2, b / 2, fill=WHITE, sw=2)
            s.callout('1', mains[0], ground - 18, mains[0] + 60, ground + 30, RED)
            s.callout('2', nose[0], ground - 13, nose[0] + 50, ground + 30)
        else:
            mains = T(-90, 10); tw = T(215, 8)
            s.line(mains[0], mains[1], mains[0], ground - 22, sw=3)
            s.circ(mains[0], ground - 20, 20, fill=WHITE, sw=2)
            s.line(tw[0], tw[1], tw[0], ground - 8, sw=2.4)
            s.circ(tw[0], ground - 7, 7, fill=WHITE, sw=2)
            s.callout('1', mains[0], ground - 20, mains[0] - 50, ground + 30, RED)
            s.callout('3', tw[0], ground - 7, tw[0] + 40, ground + 30)
        # центр масс
        s.circ(cg[0], cg[1], 11, fill=WHITE, sw=2)
        s.p(f'M{cg[0]:.1f} {cg[1]-11:.1f}A11 11 0 0 1 {cg[0]+11:.1f} {cg[1]:.1f}L{cg[0]:.1f} {cg[1]:.1f}Z', fill=INK, stroke='none')
        s.p(f'M{cg[0]:.1f} {cg[1]+11:.1f}A11 11 0 0 1 {cg[0]-11:.1f} {cg[1]:.1f}L{cg[0]:.1f} {cg[1]:.1f}Z', fill=INK, stroke='none')
        s.line(cg[0], cg[1] + 12, cg[0], ground, stroke=RED, sw=1.4, dash='6 4')
        s.t(cg[0] - 8, (cg[1] + ground) / 2 + 12, 'ЦМ', 15, RED, 'end', 650)
        note = 'ЦМ впереди основных опор' if not tail else 'ЦМ позади основных опор'
        s.t(500, y + 34, note, 15, RED, 'start', 650)
    s.side([
        ('03    Обозначения', ['1 основные опоры · 2 носовая опора · 3 хвостовое колесо · ЦМ — центр масс']),
        ('04    Сравнение', ['• Носовая опора: хвост поднят, обзор вперёд открыт, ЦМ впереди основных колёс — разворот на пробеге почти исключён.', '• Хвостовая опора: фюзеляж наклонён, больше зазор для винта, но на рулении хуже обзор вперёд, а при рыскании хвост может занести.']),
        ('05    Связь с курсом', ['Глава «Шасси». С носовой опорой: плакаты 25 (Ту-154) и 26 (МиГ-23). С хвостовой: плакаты 31 и 83 (Ил-10).']),
        ('06    Источник', ['FAA-H-8083-31A, т. 1, гл. 1: рис. 1-86 (с. 1-37), рис. 1-87 (с. 1-38). Выбор схемы: Корольков, Юдкевич, 1981, с. 19.'])])
    return s.save(('Почему самолёт с хвостовой опорой может развернуть на пробеге?',
                   'Найдите, где центр масс относительно основных колёс (FAA-H-8083-31A, с. 1-37).'))


# ---------------- 12 Практикум ----------------
def sheet12():
    s = S(12, 'Практикум: узнайте узел', 'Сначала решите сами. Ответы и разбор ошибок — на отдельном листе 12-О. Без масштаба.', 'Практикум: узнайте узел')
    # A — сечение фюзеляжа
    s.t(47, 194, 'А', 26, RED, 'start', 650)
    cx, cy, R = 190, 330, 90
    s.circ(cx, cy, R, fill=FILL, sw=2.4); s.circ(cx, cy, R - 15, fill='#f6f3ec', sw=1.4)
    for i in range(16):
        ang = 2 * math.pi * i / 16 + 0.2
        x, y = cx + (R - 6) * math.cos(ang), cy + (R - 6) * math.sin(ang)
        s.circ(x, y, 3.4, fill=INK, stroke='none')
    s.callout('1', cx + (R - 6) * math.cos(0.2), cy + (R - 6) * math.sin(0.2), cx + 128, cy + 30)
    s.callout('2', cx - (R - 15) * .7071, cy - (R - 15) * .7071, cx - 120, cy - 110)
    # Б — сечение крыла
    s.t(407, 194, 'Б', 26, RED, 'start', 650)
    up, lo = airfoil(1)
    ox, oy, sc = 420, 330, 320
    s.poly(tf(up + lo[::-1], ox, oy, sc), fill=FILL, sw=2)
    for f in (0.2, 0.65):
        yu = [q for q in up if q[0] >= f][0][1]; yl = [q for q in lo if q[0] >= f][0][1]
        X = ox + f * sc
        s.line(X, oy - yu * sc + 3, X, oy - yl * sc - 3, sw=2.6)
    X = ox + 0.2 * sc
    s.callout('3', X, oy, X - 20, oy + 70)
    s.callout('4', ox + 0.45 * sc, oy - [q for q in up if q[0] >= .45][0][1] * sc, ox + 0.45 * sc, oy - 80)
    # В — задняя кромка
    s.t(47, 470, 'В', 26, RED, 'start', 650)
    up2, lo2 = airfoil(1)
    ox, oy, sc = 80, 560, 220
    s.poly(tf(af_piece(up2, lo2, 0, 0.74), ox, oy, sc), fill=FILL, sw=1.6)
    flap = af_piece(up2, lo2, 0.74, 1)
    s.poly(tf(flap, ox, oy, sc, rot=28, px=0.74, py=0, dx=0.15, dy=-0.03), fill=WHITE, sw=2.2)
    te = tf([(1, 0)], ox, oy, sc, rot=28, px=0.74, py=0, dx=0.15, dy=-0.03)[0]
    s.callout('5', te[0], te[1], te[0] + 40, te[1] + 40)
    # Г — шасси
    s.t(407, 470, 'Г', 26, RED, 'start', 650)
    gy = 640
    s.line(420, gy, 750, gy, stroke=MUTE, sw=1.4)
    s.poly([(440, 560), (470, 545), (700, 548), (735, 530), (748, 532), (742, 560), (450, 572)], fill=FILL, sw=2)
    s.line(470, 566, 470, gy - 10, sw=2.6); s.circ(470, gy - 9, 9, fill=WHITE, sw=2)
    s.line(600, 568, 600, gy - 18, sw=3); s.circ(600, gy - 17, 17, fill=WHITE, sw=2)
    s.callout('6', 470, gy - 9, 436, gy + 26)
    s.side([
        ('Задания', ['1. Назовите элементы 1 и 2 в сечении А. По какой схеме выполнен фюзеляж?',
                     '2. Что обозначено цифрами 3 и 4 в сечении Б?',
                     '3. Какой закрылок показан на рисунке В? Докажите по движению.',
                     '4. Опора 6 на рисунке Г — носовая или хвостовая? Где находится центр масс относительно основных колёс?',
                     '5. Чем стрингер отличается от лонжерона? Ответьте в одном предложении.']),
        ('Оценка', ['По 1 баллу за каждый верно названный элемент 1–6 и за схему фюзеляжа, ещё по 1 баллу за объяснение в заданиях 3–5. Всего 10 баллов.'])])
    return s.save(('Время — 10 минут. Пользуйтесь только листами 07–11.',
                   'Ответы и типичные ошибки — на листе 12-О и под листом на сайте.'))


def sheet12a():
    s = S(12, 'Практикум: ответы и разбор ошибок', 'Лист 12-О. Выдаётся после выполнения практикума.', 'Практикум: ответы')
    s.ns, s.fn = '12-О', 'Aviaclass-12-O.svg'
    rows = [
        ('1, 2', 'стрингер, шпангоут; полумонокок: обшивку подкрепляют стрингеры', 'Путают шпангоут с нервюрой. Шпангоут — поперечный элемент фюзеляжа, нервюра — крыла.'),
        ('3', 'стенка переднего лонжерона', 'Называют нервюрой. Нервюра лежит в плоскости профиля, а стенка лонжерона пересекает его поперёк.'),
        ('4', 'обшивка (верхняя панель)', 'Называют стрингером. Стрингер — подкрепление под обшивкой, на листе 09 это точки на контуре.'),
        ('5', 'выдвижной закрылок (Фаулера)', 'Называют простым. Простой только поворачивается, выдвижной уходит назад и открывает щель.'),
        ('6', 'носовая опора; ЦМ впереди основных колёс', 'Ищут ЦМ над хвостом. У трёхопорной схемы ЦМ между носовой и основными опорами.'),
        ('5 (текст)', 'лонжерон несёт изгиб вместе с обшивкой, стрингеров много и они легче', 'Отвечают «это одно и то же». Сравните сечение и число элементов (лист 08).'),
    ]
    s.t(47, 194, 'Ответы', 21, INK, 'start', 650)
    y = 226
    s.t(58, y, 'Задание', 15, MUTE, 'start', 650); s.t(250, y, 'Верный ответ', 15, MUTE, 'start', 650); s.t(640, y, 'Типичная ошибка и почему она неверна', 15, MUTE, 'start', 650)
    y += 14
    for a, b, c in rows:
        s.line(58, y, 1150, y, stroke=RULE, sw=1)
        s.t(58, y + 24, a, 17, RED, 'start', 650)
        y1 = s.wrap(250, y + 24, b, 16, INK, 40, 20, 650)
        y2 = s.wrap(640, y + 24, c, 15, MUTE, 62, 19)
        y = max(y1, y2) - 4
    return s.save(('Как пользоваться разбором', 'Если ошибка совпала с типичной, вернитесь к листу, указанному в объяснении, и найдите элемент на схеме.'))


if __name__ == '__main__':
    for f in (sheet07, sheet08, sheet09, sheet10, sheet11):
        f()
    sheet12()
    sheet12a()
