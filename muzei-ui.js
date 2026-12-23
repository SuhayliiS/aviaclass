/* Раздел «Авиамузеи»: карта, поиск, выбор региона и страны. Данные: muzei.js (собирает tools/muzei/build.py), контуры: muzei-map.json. */
(() => {
const M = SITE.muzei, EN = window.LANG === 'en', T = (ru, en) => EN ? en : ru;
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const REG = [['sam', T('Самара','Samara')], ['ru', T('Россия','Russia')], ['cis', T('Узбекистан и СНГ','Uzbekistan and the CIS')], ['eu', T('Европа','Europe')], ['us', T('США','USA')],
  ['am', T('Канада и Латинская Америка','Canada and Latin America')], ['as', T('Азия и Африка','Asia and Africa')], ['oc', T('Австралия и Новая Зеландия','Australia and New Zealand')]];
const FEW = 6;                       // столько музеев региона видно в общем списке
const MAXK = 60;                     // предел приближения, пикселей на единицу карты (мир = 1000 единиц): музеи одного города остаются группой

const slug = s => s.normalize('NFD').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
// Поиск не различает «ё» и «е», дефисы и похожие буквы кириллицы и латиницы: «Ту 144», «ту-144» и «Tu-144» дают одно и то же
const LK = {а:'a',в:'b',е:'e',к:'k',м:'m',н:'h',о:'o',р:'p',с:'c',т:'t',у:'y',х:'x'};
const norm = s => s.toLowerCase().replace(/ё/g, 'е').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[-–‑'’.]/g, '')
  .replace(/[^a-zа-я0-9]+/g, ' ').replace(/(^| )([a-zа-я]{1,3}) (?=\d)/g, '$1$2').replace(/[а-я]/g, c => LK[c] || c).trim();

const used = {};
M.forEach(m => {
  const e = m.e; m.reg = m.c === 'Самара' ? 'sam' : m.r;
  m.id = slug(e[0]); if (used[m.id]) m.id += '-' + slug(e[1]); used[m.id] = 1;
  [m.name, m.city, m.land, m.ex] = EN ? e : [m.n, m.c, m.s, m.x];
  m.ex = m.ex[0].toUpperCase() + m.ex.slice(1);
  m.place = [m.city, m.land].filter(Boolean).join(', ');
  m.note = EN ? m.oe : m.o;
  m.q = ' ' + norm([m.n, m.c, m.s, m.x].join(' ')) + ' ' + norm(e.join(' ')) + ' ';
  const [la, lo] = m.p;
  m.X = (lo + 180) / 360 * 1000; m.Y = 500 - 1000 / (2 * Math.PI) * Math.log(Math.tan(Math.PI / 4 + la * Math.PI / 360));
});

let reg = '', land = '', query = '', sel = null, geo = null;
let view = {x: 500, y: 400, k: 1}, box = {w: 1000, h: 500}, ro = null;

function found() {
  const w = norm(query).split(' ').filter(Boolean).map(t => new RegExp(' ' + t + (/\d$/.test(t) ? '(?!\\d)' : '')));
  return M.filter(m => (!reg || m.reg === reg) && (!land || m.land === land) && w.every(r => r.test(m.q)));
}

const ext = (u, t) => `<a href="${esc(u)}" target="_blank" rel="noopener">${t}</a>`;
// m.a: точное место неизвестно, карта открывается на районе без метки
function maps(m) {
  const [la, lo] = m.p;
  return [ext(`https://yandex.ru/maps/?ll=${lo}%2C${la}&z=${m.a ? 14 : `17&pt=${lo}%2C${la}`}`, T('Яндекс Карты','Yandex Maps')),
    ext(m.a ? `https://www.google.com/maps/@?api=1&map_action=map&center=${la}%2C${lo}&zoom=14` : `https://www.google.com/maps/search/?api=1&query=${la}%2C${lo}`, T('Google Карты','Google Maps')),
    m.g ? ext(m.a ? `https://2gis.ru/?m=${lo}%2C${la}%2F14` : `https://2gis.ru/geo/${lo}%2C${la}?m=${lo}%2C${la}%2F17`, T('2ГИС','2GIS')) : '',
    m.pn ? ext(`https://yandex.ru/maps/?ll=${m.pn[1]}%2C${m.pn[0]}&z=17&l=stv%2Csta&panorama%5Bpoint%5D=${m.pn[1]}%2C${m.pn[0]}&panorama%5Bdirection%5D=${m.pn[2]}%2C0&panorama%5Bspan%5D=120%2C70`, T('Панорама','Panorama')) : ''].filter(Boolean).join('');
}
function card(m) {
  const u = m.w || m.d || m.i;
  return `<article class="mcard"><span class="et">${esc(m.place)}</span><h3>${u ? ext(u, esc(m.name)) : esc(m.name)}</h3><p>${esc(m.ex)}</p>
  <p class="mzl">${[m.w && ext(m.w, T('Сайт музея','Museum website')), m.t && ext(m.t, T('Виртуальный тур','Virtual tour')), m.d && ext(m.d, T('Материал об экспозиции','About the exhibition')), m.i && ext(m.i, T('О музее','About the museum')),
    m.k && `<a href="#e-${m.k}">${T('Экспонаты в энциклопедии','Exhibits in the encyclopedia')}</a>`].filter(Boolean).join('')}</p>
  <p class="mzl"><span>${T('На карте:','On the map:')}</span>${maps(m)}</p>
  ${m.note ? `<p class="small mute">${esc(m.note[0].toUpperCase() + m.note.slice(1))}</p>` : ''}</article>`;
}

function plural(n) {
  if (EN) return n + (n === 1 ? ' museum' : ' museums');
  const a = n % 100, b = n % 10; return n + ' ' + (a > 10 && a < 20 ? 'музеев' : b === 1 ? 'музей' : b > 1 && b < 5 ? 'музея' : 'музеев');
}
function drawList(L) {
  const el = document.getElementById('mzlist'), whole = !reg && !land && !query.trim();
  el.innerHTML = L.length ? REG.map(([k, t]) => {
    const R = L.filter(m => m.reg === k); if (!R.length) return '';
    const cut = whole && R.length > FEW + 2;
    return `<h2 class="zc">${t}</h2><div class="zgrid">${(cut ? R.slice(0, FEW) : R).map(m => card(m)).join('')}</div>` +
      (cut ? `<p class="mzmore"><button type="button" class="btn" data-mzr="${k}">${T('Показать все: ','Show all: ')}${plural(R.length)}</button></p>` : '');
  }).join('') : `<p>${T('Ничего не найдено. Измените запрос или выберите другой регион.','Nothing found. Change the query or choose another region.')}</p>`;
  document.getElementById('mzn').textContent = plural(L.length);
}
function drawBar() {
  document.querySelectorAll('#mzreg [data-mzr]').forEach(b => { const on = b.dataset.mzr === reg; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
  const s = document.getElementById('mzland'), C = {};
  M.forEach(m => { if (!reg || m.reg === reg) C[m.land] = (C[m.land] || 0) + 1; });
  const K = Object.keys(C).sort((a, b) => a.localeCompare(b, EN ? 'en' : 'ru'));
  s.innerHTML = `<option value="">${T('Все страны','All countries')}</option>` + K.map(k => `<option value="${esc(k)}"${k === land ? ' selected' : ''}>${esc(k)} (${C[k]})</option>`).join('');
  s.disabled = K.length < 2;
}

// ---- карта
const clampK = k => Math.max(Math.min(box.w / 1000, box.h / 470), Math.min(MAXK, k));
function setView(x, y, k) {
  k = clampK(k); const hw = box.w / 2 / k, hh = box.h / 2 / k;
  view = {k, x: hw * 2 >= 1000 ? 500 : Math.max(hw, Math.min(1000 - hw, x)), y: hh * 2 >= 550 ? 410 : Math.max(140 + hh, Math.min(690 - hh, y))};
  drawMap();
}
function fit(L) {
  if (!L.length) return;
  if (L.length === M.length) return setView(500, 400, 0);
  const X = L.map(m => m.X), Y = L.map(m => m.Y), a = Math.min(...X), b = Math.max(...X), c = Math.min(...Y), d = Math.max(...Y);
  setView((a + b) / 2, (c + d) / 2, Math.min((box.w - 70) / Math.max(b - a, .5), (box.h - 70) / Math.max(d - c, .5), L.length === 1 ? 14 : MAXK));
}
let shown = [], groups = [];
function drawMap() {
  const svg = document.getElementById('mzsvg'); if (!svg) return;
  const {x, y, k} = view, px = m => [(m.X - x) * k + box.w / 2, (m.Y - y) * k + box.h / 2];
  if (geo) svg.querySelector('.mzg').setAttribute('transform', `translate(${box.w / 2 - x * k} ${box.h / 2 - y * k}) scale(${k / geo.q})`);
  groups = [];
  shown.forEach(m => {
    const [a, b] = px(m); if (a < -20 || b < -20 || a > box.w + 20 || b > box.h + 20) return;
    const g = groups.find(g => Math.hypot(g.a - a, g.b - b) < 22);
    if (g) { g.a = (g.a * g.L.length + a) / (g.L.length + 1); g.b = (g.b * g.L.length + b) / (g.L.length + 1); g.L.push(m); } else groups.push({a, b, L: [m]});
  });
  svg.querySelector('.mzp').innerHTML = groups.map((g, i) => {
    const n = g.L.length, t = n > 1 ? plural(n) + ': ' + g.L.slice(0, 4).map(m => m.name).join(', ') + (n > 4 ? '…' : '') : g.L[0].name + ', ' + g.L[0].place;
    return `<g class="mzpin${sel && g.L.includes(sel) ? ' on' : ''}" data-mzg="${i}" role="button" tabindex="0" aria-label="${esc(t)}" transform="translate(${g.a.toFixed(1)} ${g.b.toFixed(1)})"><title>${esc(t)}</title><circle class="hit" r="15"/><circle class="dot" r="${n > 1 ? Math.min(15, 8.5 + Math.sqrt(n)) : 6}"/>${n > 1 ? `<text dy=".35em">${n}</text>` : ''}</g>`;
  }).join('');
  const [zi, zo] = ['mzin', 'mzout'].map(i => document.getElementById(i));
  zi.disabled = k >= MAXK * .999; zo.disabled = k <= clampK(0) * 1.001;
}
function pick(L) {
  sel = L.length === 1 ? L[0] : null;
  const el = document.getElementById('mzsel');
  el.innerHTML = L.map(m => card(m)).join(''); el.hidden = !L.length;
}
function openGroup(i) {
  const g = groups[i]; if (!g) return;
  const X = g.L.map(m => m.X), Y = g.L.map(m => m.Y), span = Math.max(Math.max(...X) - Math.min(...X), Math.max(...Y) - Math.min(...Y));
  if (g.L.length > 1 && span * MAXK > 40 && view.k < MAXK * .99) { pick([]); fit(g.L); }
  else { pick(g.L); drawMap(); }
}
function focus(m) {
  if (!found().includes(m)) { reg = land = query = ''; document.getElementById('mzq').value = ''; update(false); }
  pick([m]); setView(m.X, m.Y, Math.max(view.k, 14));
}

function update(refit = true) {
  const L = found(); shown = L; drawBar(); drawList(L);
  if (refit) { pick([]); L.length ? fit(L) : drawMap(); }
}

function html() {
  return `<section class="band zhero"><div class="wrap"><h1 data-noi18n>${T('Авиамузеи','Aviation museums')}</h1></div></section>
  <section class="band"><div class="wrap" id="mz" data-noi18n>
  <div class="mzbar"><input class="search" id="mzq" type="search" autocomplete="off" value="${esc(query)}" placeholder="${T('Музей, город или самолёт: Ту-144','Museum, city or aircraft: Tu-144')}" aria-label="${T('Поиск по музеям','Search museums')}"><select id="mzland" aria-label="${T('Страна','Country')}"></select></div>
  <div class="chips" id="mzreg" role="group" aria-label="${T('Регион','Region')}">${[['', T('Все','All')], ...REG].map(([k, t]) => `<button type="button" class="chip" data-mzr="${k}">${t}</button>`).join('')}</div>
  <div id="mzmap"><svg id="mzsvg" role="group" aria-label="${T('Карта музеев','Map of museums')}"><g class="mzg"></g><g class="mzp"></g></svg>
  <div class="mzz"><button type="button" id="mzin" aria-label="${T('Приблизить','Zoom in')}">+</button><button type="button" id="mzout" aria-label="${T('Отдалить','Zoom out')}">−</button></div></div>
  <div id="mzsel" class="zgrid" aria-live="polite" hidden></div>
  <p id="mzn" class="mute" role="status"></p><div id="mzlist"></div>
  <h2 class="zc">${T('360-панорамы самолётов и кабин','360° panoramas of aircraft and cockpits')}</h2><ul class="mlist"><li>${ext('https://www.airpano.com/','AirPano')} — ${T('сферические панорамы, в том числе авиационные.','spherical panoramas, aviation ones included.')}</li><li>${ext('https://blog.360cities.net/2011/02/07/airplane-cockpits/', T('360Cities: кабины самолётов','360Cities: aircraft cockpits'))} — ${T('подборка панорам кабин разных машин.','a selection of cockpit panoramas of different aircraft.')}</li><li><a href="#katalog-muzei">${T('Самолёты из энциклопедии по музеям','Encyclopedia aircraft by museum')}</a></li></ul></div></section>`;
}

function init(id) {
  const map = document.getElementById('mzmap'), svg = document.getElementById('mzsvg'), q = document.getElementById('mzq');
  const size = () => { box = {w: map.clientWidth, h: map.clientHeight}; svg.setAttribute('viewBox', `0 0 ${box.w} ${box.h}`); };
  size(); update();
  const m = id && M.find(m => m.id === id); if (m) { focus(m); map.scrollIntoView({block: 'start'}); }
  const land0 = () => { if (geo) svg.querySelector('.mzg').innerHTML = `<path class="mzland" d="${geo.land}"/><path class="mzbord" d="${geo.b}"/>`; drawMap(); };
  if (geo) land0(); else fetch('muzei-map.json').then(r => r.json()).then(g => { geo = g; if (svg.isConnected) land0(); }).catch(() => {});
  if (ro) ro.disconnect();
  ro = new ResizeObserver(() => { if (!map.isConnected || !map.clientWidth || (map.clientWidth === box.w && map.clientHeight === box.h)) return; const w = box.w; size(); setView(view.x, view.y, view.k * box.w / w); }); ro.observe(map);
  let t; q.addEventListener('input', () => { clearTimeout(t); t = setTimeout(() => { query = q.value; update(); }, 150); });
  document.getElementById('mzland').addEventListener('change', e => { land = e.target.value; update(); });
  document.getElementById('mz').addEventListener('click', e => {
    const r = e.target.closest('[data-mzr]');
    if (r) { reg = r.dataset.mzr; land = ''; update(); if (r.classList.contains('btn')) document.getElementById('mzreg').scrollIntoView({block: 'start'}); }
    else if (e.target.id === 'mzin') setView(view.x, view.y, view.k * 2);
    else if (e.target.id === 'mzout') setView(view.x, view.y, view.k / 2);
  });
  // перетаскивание; короткое нажатие открывает музей или приближает группу
  let d = null;
  svg.addEventListener('pointerdown', e => { if (e.button) return; const g = e.target.closest('[data-mzg]'); d = {x: e.clientX, y: e.clientY, v: view, g: g && +g.dataset.mzg, id: e.pointerId}; });
  svg.addEventListener('pointermove', e => {
    if (!d || e.pointerId !== d.id) return; const dx = e.clientX - d.x, dy = e.clientY - d.y;
    if (!d.mv && Math.hypot(dx, dy) < 6) return;
    if (!d.mv) { d.mv = 1; svg.setPointerCapture(d.id); }
    setView(d.v.x - dx / d.v.k, d.v.y - dy / d.v.k, d.v.k);
  });
  svg.addEventListener('pointerup', () => { if (d && !d.mv && d.g != null) openGroup(d.g); d = null; });
  svg.addEventListener('pointercancel', () => { d = null; });
  svg.addEventListener('dblclick', e => { if (e.target.closest('[data-mzg]')) return; const b = svg.getBoundingClientRect(); setView(view.x + (e.clientX - b.left - box.w / 2) / view.k / 2, view.y + (e.clientY - b.top - box.h / 2) / view.k / 2, view.k * 2); });
  svg.addEventListener('keydown', e => { const g = e.target.closest('[data-mzg]'); if (g && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); openGroup(+g.dataset.mzg); const s = document.getElementById('mzsel'); if (!s.hidden) s.querySelector('a').focus(); else svg.querySelector('.mzpin')?.focus(); } });
}

window.MUZEI = {html, init, search: () => M.map(m => [T('Музей','Museum'), m.n + ' ' + m.e[0] + ' ' + m.c + ' ' + m.e[1], m.name + ' · ' + m.place, '#muzei-' + m.id])};
})();
