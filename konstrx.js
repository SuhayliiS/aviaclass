/* konstrx.js — дополнения к вкладкам самолёта «Конструкция» и «Чертежи» (22.12.2026).
   «Конструкция»: узлы этого самолёта на техплакатах класса и листы атласа по частям.
   «Чертежи»: как читать чертёж общего вида (Корольков, Юдкевич 1981, с. 38–39) и задание.
   Загружается из uzlytx.js. Свои тексты RU/EN выбираются по window.LANG (data-noi18n); названия плакатов переводит i18n. */
(() => {
  const NAME = { 'Ту-154': 'tu-154', 'Ил-28': 'il-28', 'Як-26': 'yak-26', 'МиГ-23': 'mig-23', 'Су-9': 'su-9', 'P-63': 'p-63', 'МиГ-9': 'mig-9', 'Ил-10': 'il-10', 'Ил-14': 'il-14', 'Ту-134': 'tu-134', 'Ту-114': 'tu-114', 'Ту-124': 'tu-124', 'Ту-104': 'tu-104', 'Ан-24': 'an-24' };
  const KYU = 'https://repo.ssau.ru/jspui/bitstream/123456789/57580/1/%d0%9a%d0%be%d1%80%d0%be%d0%bb%d1%8c%d0%ba%d0%be%d0%b2%20%d0%9e.%20%d0%9d.%20%d0%ad%d1%81%d0%ba%d0%b8%d0%b7%d0%bd%d0%be%d0%b5%201981.pdf';
  const ATL = [
    [['Фюзеляж', 'Fuselage'], [7, 8]],
    [['Крыло', 'Wing'], [1, 2, 4, 9]],
    [['Силовая схема крыла и стык с фюзеляжем', 'Wing structure and wing-to-fuselage joint'], [13, 14, 15, 16, 17]],
    [['Механизация крыла', 'High-lift devices'], [10]],
    [['Оперение', 'Tail unit'], [3, 18]],
    [['Шасси', 'Landing gear'], [11]],
    [['Управление', 'Flight controls'], [5, 20, 21, 22, 23, 24]],
    [['Силовая установка и топливо', 'Powerplant and fuel'], [27, 28, 29, 30, 31]],
    [['Центровка', 'Centre of gravity'], [32]],
    [['Практикумы', 'Practice sheets'], [6, 12, 19, 26, 33]],
  ];
  const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
  const two = n => String(n).padStart(2, '0');
  const T = (ru, en) => `<span data-noi18n>${esc(window.LANG === 'en' ? en : ru)}</span>`;

  function konstr(slug) {
    const en = window.LANG === 'en', i = en ? 1 : 0;
    const ps = ((window.SITE || {}).posters || []).filter(p => NAME[p[3]] === slug);
    let h = '';
    if (ps.length) {
      const X = (window.UZTX || {}).X || {};
      h += `<h2 style="margin-top:36px">${T('Узлы этого самолёта на плакатах класса', 'Parts of this aircraft on the classroom posters')}</h2>`
        + `<p>${T('На каждой странице плаката — схема, объяснение, как работает узел, и вопрос для самопроверки.', 'Each poster page has the diagram, an explanation of how the part works and a self-check question.')}</p><ul>`
        + ps.map(p => `<li><a href="#uzly-${p[0]}">${T('Плакат', 'Poster')} ${p[0]}. <span>${esc(p[1])}</span></a>`
          + (X[p[0]] ? ` <span data-noi18n>— ${esc(X[p[0]][2][i])}</span>` : '') + `</li>`).join('') + `</ul>`;
    }
    h += `<h2 style="margin-top:36px">${T('Где разобраны части самолёта', 'Where each part is explained')}</h2>`
      + `<p>${T('Листы атласа «Введение в специальность» по частям самолёта. Атлас на русском языке.', 'Sheets of the atlas “Introduction to the speciality” by aircraft part. The atlas is in Russian.')}</p><ul>`
      + ATL.map(([t, l]) => `<li>${T(t[0], t[1])}: ${l.map(n => `<a href="atlas.html#s${n}">${two(n)}</a>`).join(', ')}</li>`).join('') + `</ul>`;
    return h;
  }

  function draw() {
    const en = window.LANG === 'en';
    const P = en ? [
      'A general arrangement drawing gives a complete idea of the shape and main dimensions of the aircraft. The aircraft is shown in three views: side view, top view and front view; in the top and front views part of the right wing may be cut off. The landing gear is shown extended.',
      'The drawing shows every element of the exterior: the service joint lines of the fuselage, wing and tail, control surfaces, ailerons, spoilers, trim tabs, high-lift devices, canopies, windows, doors, hatches, gear doors, cowlings and antennas.',
      'The main dimensions are given in millimetres: wing span, overall length and height, sweep of the wing and tail at the quarter-chord line, wheelbase and track of the landing gear, wing dihedral, ground angle and tip-over angle. In the lower right corner, above the title block, is the table “Aircraft specifications”.',
      'The diagrams on this tab are simplified for teaching: they carry no dimensions, so do not take measurements from them.',
    ] : [
      'Чертёж общего вида даёт полное представление о форме и основных размерах самолёта. Самолёт показывают в трёх проекциях: вид слева, вид сверху и вид спереди; на виде сверху и спереди часть правого крыла разрешается «обрывать». Опоры шасси показывают выпущенными.',
      'На чертеже показывают все элементы внешнего вида: линии эксплуатационных разъёмов фюзеляжа, крыла и оперения, рули, элероны, интерцепторы, триммеры, механизацию крыла, фонари, окна, двери, люки, створки, капоты и антенны.',
      'Проставляют основные размеры в миллиметрах: размах крыла, длину и высоту самолёта, углы стреловидности крыла и оперения по линии четвертей хорд, базу и колею шасси, угол поперечного V крыла, стояночный угол и угол опрокидывания. В правом нижнем углу, над основной надписью, помещают таблицу «Технические характеристики самолёта».',
      'Схемы на этой вкладке упрощены для учебных целей: размеров на них нет, и снимать с них размеры нельзя.',
    ];
    return `<div data-noi18n><h2 style="margin-top:36px">${en ? 'How to read a general arrangement drawing' : 'Как читать чертёж общего вида'}</h2>`
      + P.map(t => `<p>${esc(t)}</p>`).join('')
      + `<h3 style="margin-top:22px">${en ? 'Task' : 'Задание'}</h3><p>${esc(en
        ? 'On the diagram above find and name the side, top and front views, the control surfaces and ailerons, and the landing gear legs. Which line is the wing sweep measured along? How does the wheelbase differ from the track?'
        : 'На схеме выше найдите и назовите вид слева, вид сверху и вид спереди, рули и элероны, опоры шасси. По какой линии измеряют стреловидность крыла? Чем база шасси отличается от колеи?')}</p>`
      + `<details><summary style="cursor:pointer">${en ? 'Answer' : 'Ответ'}</summary><p>${esc(en
        ? 'Sweep is measured along the quarter-chord line. The wheelbase is the distance between the nose (or tail) leg and the main legs along the aircraft; the track is the distance between the main legs across it.'
        : 'Стреловидность измеряют по линии четвертей хорд. База — расстояние между передней (или хвостовой) опорой и основными опорами вдоль самолёта, колея — расстояние между основными опорами поперёк.')}</p></details>`
      + `<p class="small" style="margin-top:14px">${en ? 'Source (in Russian)' : 'Источник'}: ${esc('Корольков О. Н., Юдкевич Б. А. Эскизное проектирование самолёта. Куйбышев: КуАИ, 1981')}, <a href="${KYU}#page=38" target="_blank" rel="noopener noreferrer">${en ? 'p. 38–39' : 'с. 38–39'}</a>.</p></div>`;
  }

  function apply() {
    const m = /^#([a-z0-9-]+?)-(konstr|chertezhi)$/.exec(location.hash); if (!m) return;
    const app = document.getElementById('app'); if (!app || app.querySelector('.kx')) return;
    const sec = [...app.querySelectorAll('section.band:not(.srcband)')].find(s => s.querySelector('h2'));
    if (!sec) return;
    const w = sec.querySelector('.wrap') || sec;
    const d = document.createElement('div'); d.className = 'kx'; d.style.maxWidth = '820px';
    d.innerHTML = m[2] === 'konstr' ? konstr(m[1]) : draw();
    w.appendChild(d);
  }
  const app = document.getElementById('app');
  if (app) new MutationObserver(() => apply()).observe(app, { childList: true });
  addEventListener('hashchange', () => setTimeout(apply, 80));
  setTimeout(apply, 80);
})();
