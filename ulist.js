/* ulist.js — лист занятия из 2–5 плакатов. В каталоге #uzly плакаты отмечаются кнопкой «Собрать лист занятия»,
   сам лист открывается по адресу #list-53-73-84 (порядок номеров — порядок в листе, в конце может стоять курс: -k1 или -k2).
   Весь лист записан в адресе, поэтому ссылка и QR-код работают без сервера. Задания и рисунки берутся из практикума:
   prakt/<N>.json и UPRAKT.sheet() из uprakt.js. Отметки в каталоге помнит вкладка (sessionStorage). */
(() => {
  const EN = () => window.LANG === 'en', L = (r, e) => EN() ? e : r;
  const E = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
  const MIN = 2, MAX = 5, KEY = 'uz-list', SITE_URL = 'suhayliis.github.io/aviaclass/';
  const P = n => (window.SITE.posters || []).find(p => p[0] === n);
  const LV = { 0: ['все', 'all'], 1: ['1 курс', '1st year'], 2: ['2–4 курс', '2nd–4th year'] };
  let st = { on: 0, l: [], lv: 0 }; try { Object.assign(st, JSON.parse(sessionStorage.getItem(KEY))); } catch (e) { }
  const keep = () => { try { sessionStorage.setItem(KEY, JSON.stringify(st)); } catch (e) { } };
  const hash = (l, lv) => '#list-' + l.join('-') + (lv ? '-k' + lv : '');

  /* ---------- отметка в каталоге ---------- */
  const card = (n, html) => `<div class="ulc">${html}<button type="button" class="btn small" data-ul="pick" data-n="${n}" data-noi18n hidden></button></div>`;
  const bar = () => `<div class="ulbar" data-noi18n hidden><p role="status"></p><span><a class="btn small blue" data-ul="open" href="#uzly">${L('Открыть лист', 'Open the sheet')}</a><button type="button" class="btn small" data-ul="clear">${L('Очистить', 'Clear')}</button></span></div>`;
  function sync() {
    const b = document.querySelector('.ulbar'), m = document.querySelector('[data-ul=mode]'); if (!b || !m) return;
    const k = st.l.length, full = k >= MAX, open = b.querySelector('[data-ul=open]');
    m.setAttribute('aria-pressed', !!st.on); m.classList.toggle('on', !!st.on); b.hidden = !st.on;
    document.querySelectorAll('[data-ul=pick]').forEach(x => {
      const n = +x.dataset.n, i = st.l.indexOf(n), t = i < 0 ? L('Добавить в лист', 'Add to sheet') : L(`В листе: ${i + 1}-й`, `In sheet: No. ${i + 1}`);
      x.hidden = !st.on; x.textContent = t; x.classList.toggle('on', i >= 0); x.setAttribute('aria-pressed', i >= 0); x.disabled = full && i < 0;
      x.setAttribute('aria-label', t + L(`, плакат ${n}`, `, poster ${n}`));
    });
    b.firstElementChild.textContent = !k ? L(`Отметьте от ${MIN} до ${MAX} плакатов.`, `Choose ${MIN} to ${MAX} posters.`)
      : L('Лист занятия: № ', 'Lesson sheet: No. ') + st.l.join(', ') + (k < MIN ? L('. Нужен ещё хотя бы один.', '. Add at least one more.') : full ? L('. Больше пяти нельзя.', '. Five is the maximum.') : '');
    open.hidden = k < MIN; open.setAttribute('href', k < MIN ? '#uzly' : hash(st.l, st.lv)); b.querySelector('[data-ul=clear]').hidden = !k;
  }

  /* ---------- страница листа ---------- */
  let X = null, cur = null, edit = false, fromBar = false; // cur = {l, lv, extra, D: {номер: задания}, bad}
  const base = () => location.origin + location.pathname;
  const link = () => base() + (EN() ? '?lang=en' : '') + hash(cur.l, cur.lv);
  function parse(h) {
    const m = /^list-([\d-]+?)(?:-k([12]))?$/.exec(h), all = m ? m[1].split('-').filter(Boolean).map(Number) : [];
    const ok = [...new Set(all)].filter(P); return { l: ok.slice(0, MAX), lv: m && m[2] ? +m[2] : 0, lost: all.filter(n => !P(n)), over: ok.slice(MAX), D: {}, bad: 0 };
  }
  const wait = () => new Promise((ok, no) => { let k = 0; (function f() { window.UPRAKT ? ok(window.UPRAKT) : ++k > 150 ? no() : setTimeout(f, 100); })(); });
  let en = null; const names = () => en || (EN() ? fetch('prakt/podbor.json').then(r => r.json()).then(d => { en = d; }).catch(() => { }) : Promise.resolve());
  const name = n => EN() && en && en[n] && en[n].en || P(n)[1];
  const air = n => { const a = P(n)[3]; return a && !(cur.D[n] && cur.D[n].notype) && window.UPRAKT ? UPRAKT.air(a) : ''; };
  const count = n => { const d = cur.D[n]; return d ? (d.find || []).length + (d.tasks || []).filter(q => !cur.lv || q.lvl === cur.lv).length : 0; };
  const ready = () => cur && cur.l.length >= MIN && cur.l.every(n => cur.D[n]);
  function load() {
    const me = cur; me.bad = 0;
    Promise.all([wait().then(U => Promise.all(me.l.map(n => U.data(n).then(d => { if (d) me.D[n] = d; else me.bad = 1; })))).catch(() => { me.bad = 1; }), names(), qr()]).then(() => { if (cur === me) paint(); });
  }
  let QR = null; const qr = () => window.qrcode ? Promise.resolve() : QR || (QR = new Promise(ok => { const s = document.createElement('script'); s.src = 'vendor/qrcode.js'; s.onload = ok; s.onerror = () => { QR = null; ok(); }; document.head.appendChild(s); }));
  function code(t) {
    if (!window.qrcode) return ''; const q = qrcode(0, 'M'); q.addData(t); q.make(); const n = q.getModuleCount(); let d = '';
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (q.isDark(y, x)) { let w = 1; while (x + w < n && q.isDark(y, x + w)) w++; d += `M${x + 4} ${y + 4}h${w}v1h-${w}z`; x += w - 1; }
    return `<svg class="ulqr" viewBox="0 0 ${n + 8} ${n + 8}" shape-rendering="crispEdges" role="img" aria-label="${L('QR-код', 'QR code')}"><path fill="#fff" d="M0 0h${n + 8}v${n + 8}H0z"/><path d="${d}"/></svg>`;
  }
  const tag = (t, cap) => `<div class="ulq">${code(t)}<span>${cap}</span></div>`; // в печати под каждым кодом написано, что он открывает
  const plural = (n, a, b, c) => { const m = n % 100, k = m % 10; return m > 10 && m < 20 ? c : k === 1 ? a : k > 1 && k < 5 ? b : c; };

  function html(h, x) { X = x; cur = parse(h); edit = fromBar; fromBar = false; if (cur.l.length >= MIN) load(); return `<section class="band uhero" data-noi18n><div class="wrap"><div class="crumbs"><a href="#uzly">${L('Узлы и системы', 'Assemblies and systems')}</a> / ${L('Лист занятия', 'Lesson sheet')}</div><h1>${L('Лист занятия', 'Lesson sheet')}</h1></div></section>
  <section class="band"><div class="wrap ulist" data-noi18n>${body()}</div></section>`; }
  function body() {
    const { l, lv } = cur, few = l.length < MIN, ok = ready();
    const note = [cur.lost.length && L(`Плаката № ${cur.lost.join(', ')} в классе нет, в лист он не вошёл.`, `Poster No. ${cur.lost.join(', ')} does not exist, so it is not in the sheet.`), cur.over.length && L(`В листе может быть не больше пяти плакатов. Не вошли: № ${cur.over.join(', ')}.`, `A sheet holds up to five posters. Left out: No. ${cur.over.join(', ')}.`)].filter(Boolean).map(t => `<p>${t}</p>`).join('');
    if (few) return `${note}<p>${L('В листе должно быть от двух до пяти плакатов. Отметьте их в каталоге.', 'A sheet needs two to five posters. Choose them in the catalogue.')}</p><p><button type="button" class="btn blue" data-ul="back">${L('Выбрать плакаты', 'Choose posters')}</button></p>`;
    const row = (n, i) => `<li><a class="ulth" href="#uzly-${n}" tabindex="-1" aria-hidden="true">${X.uth(n)}</a><div><h2><a href="#uzly-${n}">${L('Плакат', 'Poster')} ${n}. ${E(name(n))}</a></h2><p class="mute">${[air(n), cur.D[n] ? count(n) + ' ' + L(plural(count(n), 'задание', 'задания', 'заданий'), count(n) === 1 ? 'task' : 'tasks') : ''].filter(Boolean).map(E).join(' · ')}</p>${edit ? `<p class="uled"><button type="button" class="btn small" data-ul="up" data-n="${n}"${i ? '' : ' disabled'} aria-label="${L(`Плакат ${n}: выше`, `Poster ${n}: move up`)}">${L('Выше', 'Up')}</button><button type="button" class="btn small" data-ul="down" data-n="${n}"${i < l.length - 1 ? '' : ' disabled'} aria-label="${L(`Плакат ${n}: ниже`, `Poster ${n}: move down`)}">${L('Ниже', 'Down')}</button><button type="button" class="btn small" data-ul="del" data-n="${n}"${l.length > MIN ? '' : ' disabled'} aria-label="${L(`Убрать плакат ${n}`, `Remove poster ${n}`)}">${L('Убрать', 'Remove')}</button></p>` : ''}</div></li>`;
    return `${note}<div class="ulcols"><div><ol class="ulrows">${l.map(row).join('')}</ol>
    ${edit ? `<div class="chips" role="group" aria-label="${L('Задания', 'Tasks')}">${[0, 1, 2].map(k => `<button type="button" class="chip${lv === k ? ' on' : ''}" data-ul="lv" data-n="${k}" aria-pressed="${lv === k}">${k ? L(...LV[k]) : L('Все задания', 'All tasks')}</button>`).join('')}</div>` : lv ? `<p>${L('Задания: ', 'Tasks: ')}${L(...LV[lv])}</p>` : ''}
    <p class="ulact"><button type="button" class="btn blue" data-ul="print"${ok ? '' : ' disabled'}>${L('Распечатать лист', 'Print the sheet')}</button><button type="button" class="btn" data-ul="copy">${L('Ссылка на лист', 'Link to this sheet')}</button><button type="button" class="btn" data-ul="edit" aria-pressed="${edit}">${edit ? L('Готово', 'Done') : L('Изменить лист', 'Edit the sheet')}</button>${edit ? `<button type="button" class="btn" data-ul="back">${L('Выбрать другие плакаты', 'Choose other posters')}</button>` : ''}</p>
    <p class="ulcopy" hidden><label for="ullink" role="status"></label><input id="ullink" class="search" type="text" readonly></p>
    ${cur.bad ? `<p role="status">${L('Задания не загрузились. Проверьте связь и обновите страницу.', 'The tasks did not load. Check the connection and refresh the page.')}</p>` : ''}
    <details class="ulkey"><summary>${L('Для преподавателя', 'For the teacher')}</summary><p><button type="button" class="btn" data-ul="key"${ok ? '' : ' disabled'}>${L('Распечатать ключ', 'Print the answer key')}</button></p></details></div>
    <figure class="ulside">${code(link())}<figcaption>${L('Этот лист на телефоне', 'This sheet on a phone')}</figcaption></figure></div>`;
  }
  function paint(focus) {
    const b = document.querySelector('.ulist'); if (!b || !cur || !/^#list(-|$)/.test(location.hash)) return;
    const open = (b.querySelector('details') || {}).open, copied = b.querySelector('.ulcopy:not([hidden])'), act = focus || (b.contains(document.activeElement) && document.activeElement.dataset.ul && document.activeElement.dataset);
    b.innerHTML = body(); if (open && b.querySelector('details')) b.querySelector('details').open = true; if (copied && !focus) copy(1);
    if (act) { const s = `[data-ul="${act.ul}"]${act.n != null ? `[data-n="${act.n}"]` : ''}`, x = b.querySelector(s + ':not(:disabled)') || b.querySelector(`.uled [data-n="${act.n}"]:not(:disabled)`) || b.querySelector('[data-ul=edit]'); if (x) x.focus({ preventScroll: true }); }
  }
  // правка листа меняет адрес той же страницы: «Назад» ведёт в каталог, а не по шагам правки
  function change(l, lv, focus) {
    cur.l = l; cur.lv = lv; cur.lost = []; cur.over = []; try { history.replaceState(history.state, '', location.pathname + location.search + hash(l, lv)); } catch (e) { }
    if (st.on) { st.l = l.slice(); st.lv = lv; keep(); } paint(focus);
  }
  function copy(quiet) {
    const p = document.querySelector('.ulcopy'), i = p.querySelector('input'), t = p.querySelector('label'); i.value = link(); p.hidden = false; if (quiet) { t.textContent = L('Ссылка на лист:', 'Link to this sheet:'); return; }
    const say = ok => { t.textContent = ok ? L('Ссылка скопирована:', 'Link copied:') : L('Скопируйте ссылку:', 'Copy this link:'); if (!ok) { i.focus(); i.select(); } };
    if (navigator.clipboard && isSecureContext) navigator.clipboard.writeText(i.value).then(() => say(1), () => say(0)); else say(0);
  }

  /* ---------- печать А4 ---------- */
  function print(key) {
    if (!ready()) return; const U = window.UPRAKT, { l, lv } = cur, title = L('Лист занятия', 'Lesson sheet'); let k = 1;
    const parts = l.map(n => {
      const s = U.sheet(n, cur.D[n], key, { lvl: lv, start: k }); k += s.n;
      const h = `<h2>${L('Плакат', 'Poster')} ${n}. ${E(name(n))}${air(n) ? ` · ${E(air(n))}` : ''}</h2>`;
      return `<div class="ulpart">${key ? h : `<div class="ulph"><div>${h}<p class="prs">${SITE_URL}p/${n}/</p></div>${tag('https://' + SITE_URL + 'p/' + n + '/', L('Плакат ', 'Poster ') + n)}</div>${s.pics}`}${s.list}${key ? s.src : ''}</div>`;
    }).join('');
    U.out(`<div class="ulph"><div><h1>${title}${key ? ' · ' + L('Ключ', 'Answer key') : ''}</h1><p>${L('Плакаты', 'Posters')}: ${l.join(', ')}. ${L('Заданий', 'Tasks')}: ${k - 1}${lv ? ' (' + L(...LV[lv]) + ')' : ''}.</p>${key ? '' : U.FIO()}<p class="prs">${E(link().replace(/^https?:\/\//, ''))}</p></div>${tag(link(), L('Весь лист', 'Whole sheet'))}</div>${parts}<p class="prs ulend">Разработка сайта: Ширинбегзода Сухайлии</p>`, `${title} ${l.join(', ')}${key ? ' ' + L('ключ', 'key') : ''}`);
  }

  document.addEventListener('click', ev => {
    const b = ev.target.closest && ev.target.closest('[data-ul]'); if (!b) return; const a = b.dataset.ul, n = +b.dataset.n;
    if (a === 'mode') { st.on = st.on ? 0 : 1; keep(); sync(); }
    if (a === 'pick') { const i = st.l.indexOf(n); if (i >= 0) st.l.splice(i, 1); else if (st.l.length < MAX) st.l.push(n); keep(); sync(); }
    if (a === 'clear') { st.l = []; st.lv = 0; keep(); sync(); const m = document.querySelector('[data-ul=pick]'); if (m) m.focus({ preventScroll: true }); }
    if (a === 'open') fromBar = true;
    if (!cur) return;
    if (a === 'back') { st = { on: 1, l: cur.l.slice(), lv: cur.lv }; keep(); location.hash = '#uzly'; }
    if (a === 'edit') { edit = !edit; paint(b.dataset); }
    if (a === 'up' || a === 'down') { const l = cur.l.slice(), i = l.indexOf(n), j = i + (a === 'up' ? -1 : 1); if (j < 0 || j >= l.length) return; [l[i], l[j]] = [l[j], l[i]]; change(l, cur.lv, b.dataset); }
    if (a === 'del' && cur.l.length > MIN) change(cur.l.filter(x => x !== n), cur.lv, { ul: 'edit' });
    if (a === 'lv') change(cur.l, n, b.dataset);
    if (a === 'copy') copy();
    if (a === 'print') print(false);
    if (a === 'key') print(true);
  });

  const css = document.createElement('style'); css.textContent = `
.ulc{display:flex;flex-direction:column;min-width:0}.ulc>.ucard{flex:1}.ulc>button{min-height:44px;margin-top:6px;white-space:normal}.ulc>button.on,[data-ul=mode].on{background:var(--ink);color:var(--bg);border-color:var(--ink)}.ulc>button:disabled,.ulist button:disabled{opacity:.45;cursor:default}
.ulc [hidden],.ulbar[hidden],.ulbar [hidden],.ulcopy[hidden]{display:none!important}
.ulbar{position:sticky;bottom:0;z-index:6;display:flex;flex-wrap:wrap;gap:8px 20px;align-items:center;justify-content:space-between;margin-top:24px;padding:10px 0;background:var(--bg);border-top:1px solid var(--ink)}.ulbar p{margin:0;font-weight:600;text-align:left}.ulbar span,.ulact{display:flex;flex-wrap:wrap;gap:8px}.ulbar .btn{min-height:44px;display:inline-flex;align-items:center}
.ulist p{text-align:left}.ulcols{display:grid;grid-template-columns:minmax(0,1fr) 200px;gap:24px 48px;align-items:start}.ulside{margin:0}.ulside .ulqr{display:block;width:100%}.ulside figcaption{font-size:14px;color:var(--mute);margin-top:6px}
.ulrows{list-style:none;margin:0 0 20px;padding:0}.ulrows li{display:grid;grid-template-columns:140px minmax(0,1fr);gap:16px;padding:14px 0;border-top:1px solid var(--rule)}.ulrows h2{font-size:19px;line-height:1.3;margin:0 0 4px}.ulrows h2 a{color:inherit}.ulrows p{margin:0}.ulrows .uth{border:0}.uled .btn{padding-inline:13px}.uled{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px!important}
.ulist .btn{min-height:44px}.ulist .chips{margin:0 0 16px}.ulact{margin:0 0 12px}.ulcopy{display:flex;flex-wrap:wrap;gap:6px 12px;align-items:center}.ulcopy .search{flex:1 1 260px;max-width:620px;margin:0;box-sizing:border-box}.ulkey summary{min-height:44px;display:list-item;line-height:44px;cursor:pointer}
.ulist :focus-visible,.ulc>button:focus-visible,.ulbar :focus-visible{outline:3px solid var(--blue);outline-offset:2px}
@media(max-width:760px){.ulcols{grid-template-columns:minmax(0,1fr)}.ulside{max-width:200px}.ulrows li{grid-template-columns:96px minmax(0,1fr);gap:12px}.ulrows h2{font-size:17px}}
@media print{#prprint .ulph{display:flex;justify-content:space-between;gap:8mm;align-items:flex-start;break-inside:avoid;break-after:avoid}#prprint .ulq{flex:none;width:24mm;text-align:center;font-size:8.5pt;line-height:1.1}#prprint .ulqr{display:block;width:24mm;height:24mm}#prprint h2{font-size:13pt;line-height:1.25;margin:0 0 2pt}#prprint .ulpart{border-top:.8pt solid #000;padding-top:3mm;margin-top:4mm}#prprint .ulpart .prps{break-inside:avoid;break-after:avoid}#prprint .ulend{margin-top:5mm}}`;
  document.head.appendChild(css);
  window.ULIST = { html, paint, card, bar, sync, link: (l, lv) => base() + (EN() ? '?lang=en' : '') + hash(l, lv) };
})();
