/* upodbor.js — подбор практикума в каталоге плакатов #uzly: поиск по номеру, узлу и самолёту, темы, признаки заданий, ссылка на подборку.
   Признаки (курс, расчёт, 3D-разборка) лежат в prakt/podbor.json; их собирает tools/prakt/build.py из самих заданий и моделей.
   Выбор хранится в адресе (?kurs=1,2&est=raschet,3d&tema=gear&q=…#uzly) и в sessionStorage вкладки, на сервер ничего не уходит.
   Отметка плакатов для листа занятия и сам лист — ulist.js. Карточку плаката (ucard) и порядок показа страниц даёт index.html. */
(() => {
  const EN = () => window.LANG === 'en', L = (r, e) => EN() ? e : r;
  const E = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
  const SYS = { gear: 'landing gear', control: 'control', wing: 'wing and tail', body: 'fuselage and layout', sys: 'systems' };
  const SYSH = { gear: 'Landing gear', control: 'Flight controls', wing: 'Wing and tail', body: 'Fuselage and layout', sys: 'Systems' };
  const FEAT = [['k1', '1 курс', '1st year'], ['k2', '2–4 курс', '2nd–4th year'], ['r', 'С расчётом', 'With calculation'], ['d', 'С 3D-разборкой', '3D disassembly']];
  const none = () => ({ q: '', sys: 'all', k1: 0, k2: 0, r: 0, d: 0 });
  const KEY = 'uz-podbor', get = k => { try { return JSON.parse(sessionStorage.getItem(k)); } catch (e) { return null; } }, put = (k, v) => { try { v == null ? sessionStorage.removeItem(k) : sessionStorage.setItem(k, JSON.stringify(v)); } catch (e) { } };
  let X = null, F = null, FP = null, bad = false, late = 0; // X — то, что дал index.html; F — признаки; late — адрес ещё не догнал набранный текст
  // выбор помнит вкладка, но прямой вход по адресу #uzly всегда показывает весь каталог
  let st = Object.assign(none(), location.hash === '#uzly' ? null : get(KEY));

  /* ---------- адрес подборки ---------- */
  const OWN = ['q', 'tema', 'kurs', 'est'];
  const query = s => [s.k1 || s.k2 ? 'kurs=' + [s.k1 && 1, s.k2 && 2].filter(Boolean).join(',') : '', s.r || s.d ? 'est=' + [s.r && 'raschet', s.d && '3d'].filter(Boolean).join(',') : '', s.sys !== 'all' ? 'tema=' + s.sys : '', s.q.trim() ? 'q=' + encodeURIComponent(s.q.trim()) : ''].filter(Boolean);
  const rest = () => location.search.slice(1).split('&').filter(x => x && !OWN.includes(x.split('=')[0]));
  const addr = (l, h) => location.pathname + (l.length ? '?' + l.join('&') : '') + h;
  const setAddr = (l, h) => { const a = addr(l, h); if (a !== location.pathname + location.search + location.hash) try { history.replaceState(history.state, '', a); } catch (e) { } };
  const link = () => location.origin + addr((EN() ? ['lang=en'] : []).concat(query(st)), '#uzly');
  function read() {
    const p = new URLSearchParams(location.search); if (!OWN.some(k => p.has(k))) return;
    const s = none(), k = (p.get('kurs') || '').split(','), e = (p.get('est') || '').split(','), t = p.get('tema');
    s.q = (p.get('q') || '').slice(0, 80); if (SYS[t]) s.sys = t;
    s.k1 = +k.includes('1'); s.k2 = +k.includes('2'); s.r = +e.includes('raschet'); s.d = +e.includes('3d'); st = s;
  }
  // на других страницах условия подборки в адресе не нужны: ссылка на плакат остаётся короткой
  const strip = () => { if (location.hash !== '#uzly' && OWN.some(k => new URLSearchParams(location.search).has(k)) && /^#uzly-/.test(location.hash)) setAddr(rest(), location.hash); };
  const save = () => { put(KEY, st); setAddr(rest().concat(query(st)), '#uzly'); late = 0; };

  /* ---------- поиск ---------- */
  const TR = { а: 'a', б: 'b', в: 'v', г: 'g', д: 'd', е: 'e', ж: 'zh', з: 'z', и: 'i', й: 'y', к: 'k', л: 'l', м: 'm', н: 'n', о: 'o', п: 'p', р: 'r', с: 's', т: 't', у: 'u', ф: 'f', х: 'kh', ц: 'ts', ч: 'ch', ш: 'sh', щ: 'shch', ъ: '', ы: 'y', ь: '', э: 'e', ю: 'yu', я: 'ya' };
  const LOOK = { а: 'a', в: 'b', е: 'e', к: 'k', м: 'm', н: 'h', о: 'o', р: 'p', с: 'c', т: 't', у: 'y', х: 'x' };
  const map = (s, m) => s.replace(/[а-я]/g, c => m[c] == null ? c : m[c]);
  // «Ту-154», «ту 154» и «Ту154» становятся одним словом «ту154»
  const words = s => String(s).toLowerCase().replace(/ё/g, 'е').replace(/[‐-―−]/g, '-').replace(/(^|[^a-zа-я0-9])([a-zа-я]{1,3})[\s-]*(\d)/g, '$1$2$3').split(/[^a-zа-я0-9]+/).filter(Boolean);
  const stem = w => /\d/.test(w) || w.length < 4 ? w : w.slice(0, w.length === 4 ? 3 : Math.max(4, w.length - 2)); // падеж не мешает: «стойки» и «стойка»
  const HAY = {};
  function hay(p) {
    const en = F && F[p[0]] && F[p[0]].en || '', k = p[0] + en; if (HAY[k]) return HAY[k];
    const air = words(p[3] || ''), w = [...air, ...words(p[1]), ...words(X.S.systems[p[2]]), ...words(en), ...words(SYS[p[2]])];
    return HAY[k] = { w: [...new Set(w.concat(w.map(x => map(x, TR)), w.filter(x => /\d/.test(x)).map(x => map(x, LOOK))))], dig: air.map(x => (x.match(/\d+/) || [''])[0]).filter(Boolean) };
  }
  function finder(q) {
    const P = X.S.posters, m = /^\s*(№|#|n[o°]?\.?(?=\s*\d)|плакат[а-я]*|posters?)?\s*(?:№|no\.?)?\s*(\d{1,3})\s*$/i.exec(q);
    if (m) {
      const n = m[2], num = p => String(p[0]) === n, sets = m[1] || /№/.test(q) ? [num] : [p => num(p) || hay(p).dig.includes(n), p => String(p[0]).startsWith(n) || hay(p).dig.some(d => d.startsWith(n))];
      const f = sets.find(f => P.some(f)); if (f) return f;
      if (m[1] || /№/.test(q)) return () => false;
    }
    const W = words(q.replace(/№/g, ' ')); if (!W.length) return q.trim() ? () => false : () => true;
    const V = W.map(w => /\d/.test(w) ? [w, map(w, TR), map(w, LOOK)] : [w]);
    return p => { const h = hay(p).w; return V.every((v, i) => h.some(x => v.some(w => x.startsWith(w)) || (!/\d/.test(W[i]) && (x.startsWith(stem(W[i])) || (W[i].length > 3 && x.includes(W[i])))) || (/^\d+$/.test(W[i]) && (x === W[i] || String(p[0]) === W[i])))); };
  }

  /* ---------- условия ---------- */
  function feat(p, s) {
    if (!(s.k1 || s.k2 || s.r || s.d)) return true;
    const f = F && F[p[0]]; if (!f) return false; const K = [s.k1 && 1, s.k2 && 2].filter(Boolean);
    // «1 курс» вместе с «С расчётом» — расчётная задача именно для первого курса, а не любая на странице
    return K.every(k => f.k.includes(k)) && (!s.r || (K.length ? K.every(k => f.r.includes(k)) : f.r.length > 0)) && (!s.d || !!f.d);
  }
  const pick = s => { const f = finder(s.q); return X.S.posters.filter(p => (s.sys === 'all' || p[2] === s.sys) && feat(p, s) && f(p)); };
  const active = s => s.q.trim() || s.sys !== 'all' || FEAT.some(([k]) => s[k]);
  const load = () => F || FP || (FP = fetch('prakt/podbor.json').then(r => { if (!r.ok) throw r.status; return r.json(); }).then(d => { F = d; bad = false; }).catch(() => { FP = null; bad = true; }).then(() => { if (location.hash === '#uzly') paint(); }));

  /* ---------- показ ---------- */
  const chip = (k, v, t) => `<button type="button" class="chip" data-uf="${k}" data-x="${v}" aria-pressed="false">${E(t)} <span class="mute small"></span></button>`;
  const sysName = k => EN() ? SYSH[k] : X.S.systems[k];
  function html(x) {
    X = x; if (!late) read(); load();
    setTimeout(() => { if (location.hash === '#uzly') save(); }, 0);
    return `<section class="band uhero"><div class="wrap"><span class="ueb">Технические плакаты самолётного класса</span><h1>Узлы и системы</h1>
  </div></section>
  <section class="band"><div class="wrap"><div class="upod" data-noi18n>
    <input class="search" id="uzq" type="search" autocomplete="off" enterkeyhint="search" placeholder="${L('№ 53, шасси, Ту-154', 'No. 53, landing gear, Tu-154')}" value="${E(st.q)}" aria-label="${L('Поиск по номеру, узлу или самолёту', 'Search by number, unit or aircraft')}">
    <div class="chips upsys" role="group" aria-label="${L('Тема', 'Topic')}">${chip('sys', 'all', L('Все', 'All'))}${Object.keys(X.S.systems).map(k => chip('sys', k, sysName(k))).join('')}</div>
    <div class="chips upfeat" role="group" aria-label="${L('Задания практикума', 'Practice tasks')}">${FEAT.map(([k, r, e]) => chip('f', k, L(r, e))).join('')}</div>
    <div class="uprow"><p role="status" id="uzn"></p><button type="button" class="btn small" data-ul="mode" aria-pressed="false">${L('Собрать лист занятия', 'Make a lesson sheet')}</button><span class="upact"><button type="button" class="btn small" data-uf="reset">${L('Сбросить', 'Reset')}</button><button type="button" class="btn small" data-uf="copy">${L('Ссылка на подборку', 'Link to this selection')}</button></span></div>
    <p class="upcopy" hidden><label for="uzlink"></label><input id="uzlink" class="search" type="text" readonly><a class="btn small" id="uzopen" target="_blank" rel="noopener" href="#uzly">${L('Открыть в новой вкладке', 'Open in a new tab')}</a></p></div>
  <div id="uzres">${results()}</div>${ULIST.bar()}</div></section>`;
  }
  const plural = (n, a, b, c) => { const m = n % 100, k = m % 10; return m > 10 && m < 20 ? c : k === 1 ? a : k > 1 && k < 5 ? b : c; };
  // строка на карточке: на каком курсе есть расчёт и разбирается ли узел
  function facts(p) {
    const f = F && F[p[0]]; if (!f) return '';
    const t = [f.r.length ? L('Расчёт: ', 'Calculation: ') + f.r.map(k => L(...FEAT[k - 1].slice(1))).join(', ') : '', f.d ? L('3D-разборка', '3D disassembly') : ''].filter(Boolean).join(' · ');
    return t ? `<span class="ut upf" data-noi18n>${t}</span>` : '';
  }
  const card = p => ULIST.card(p[0], X.ucard(p).replace('</div></a>', facts(p) + '</div></a>'));
  const need = s => FEAT.some(([k]) => s[k]);
  function results() {
    if (need(st) && !F) return `<p class="mute" data-noi18n>${bad ? L('Признаки заданий не загрузились. Проверьте связь и обновите страницу.', 'The task data did not load. Check the connection and refresh the page.') : L('Загружаем…', 'Loading…')}</p>`;
    const l = pick(st);
    if (!l.length) {
      const drop = [st.q.trim() && ['q', '', L(`поиск «${st.q.trim()}»`, `search “${st.q.trim()}”`)], st.sys !== 'all' && ['sys', 'all', sysName(st.sys)], ...FEAT.filter(([k]) => st[k]).map(([k, r, e]) => ['f', k, L(r, e)])].filter(Boolean)
        .map(([a, k, t]) => { const s = { ...st }; if (a === 'q') s.q = ''; else if (a === 'sys') s.sys = 'all'; else s[k] = 0; return [a, k, t, pick(s).length]; })
        .filter(x => x[3]), only = !need(st) && st.sys === 'all'; // задан один поиск: предлагать убрать его незачем, есть общий сброс
      return `<div class="upnone" data-noi18n><h2>${L('Таких плакатов нет', 'No posters match')}</h2>${drop.length && !only ? `<p>${L('Уберите одно из условий, и плакаты появятся:', 'Remove one of the conditions to see posters:')}</p><p class="chips">${drop.map(([a, k, t, n]) => `<button type="button" class="chip" data-uf="${a}" data-x="${k}">${L('Убрать: ', 'Remove: ')}${E(t)} <span class="mute small">${n}</span></button>`).join('')}</p>`
        : `<p>${L('Проверьте запрос: подойдёт номер плаката, название узла или самолёт. Или сбросьте все условия.', 'Check the search: use a poster number, a unit name or an aircraft. Or reset all conditions.')}</p>`}<p><button type="button" class="btn" data-uf="reset">${L('Показать все плакаты', 'Show all posters')} (${X.S.posters.length})</button></p></div>`;
    }
    const one = (st.sys === 'all' && l.length <= 12 && active(st)) ? [['', l]] : (st.sys === 'all' ? Object.keys(X.S.systems) : [st.sys]).map(k => [k, l.filter(p => p[2] === k)]).filter(g => g[1].length);
    return one.map(([k, g]) => { const c = k && X.chap(k), n = g.length; return `<div class="usys"><div class="ushead">${k ? `<h2>${E(X.S.systems[k])}</h2><span class="mute">${n} ${plural(n, 'плакат', 'плаката', 'плакатов')}</span>` : `<h2 data-noi18n>${L('Подходят', 'Matching posters')}</h2>`}${c ? `<a class="small" href="#kurs-${c.slug}">Теория: ${X.esc(c.title)}</a>` : ''}</div><div class="ugrid">${g.map(card).join('')}</div></div>`; }).join('');
  }
  function panel() {
    const box = document.querySelector('.upod'); if (!box) return;
    const wait = need(st) && !F, all = X.S.posters.length, on = !!active(st);
    box.querySelectorAll('[data-uf=sys],[data-uf=f]').forEach(b => {
      const k = b.dataset.x, sys = b.dataset.uf === 'sys', p = sys ? st.sys === k : !!st[k]; b.classList.toggle('on', p); b.setAttribute('aria-pressed', p);
      // число у кнопки: сколько плакатов останется, если включить её вместе с остальными условиями
      b.lastElementChild.textContent = (sys ? need(st) : true) && !F ? '' : pick({ ...st, ...(sys ? { sys: k } : { [k]: 1 }) }).length;
    });
    const g = box.querySelector('.upsys'), c = g.querySelector('.on'); if (c && g.scrollWidth > g.clientWidth && (c.offsetLeft < g.scrollLeft || c.offsetLeft + c.offsetWidth > g.scrollLeft + g.clientWidth)) g.scrollLeft = c.offsetLeft - 40;
    const n = wait ? 0 : pick(st).length;
    box.querySelector('#uzn').textContent = wait ? (bad ? '' : L('Загружаем…', 'Loading…')) : L(`Найдено: ${n} из ${all}`, `Found: ${n} of ${all}`);
    box.querySelector('.upact').hidden = !on; box.querySelector('#uzopen').href = link(); box.querySelector('.upcopy').hidden = true;
  }
  function paint() { const r = document.getElementById('uzres'); if (!r || !X) return; r.innerHTML = results(); panel(); ULIST.sync(); back(); }

  /* ---------- возврат из карточки ---------- */
  const POS = 'uz-pos'; let ret = null;
  function back() {
    if (!ret) return; const me = ret, a = document.querySelector(`#uzres a[href="#uzly-${me.n}"]`), go = () => { if (ret === me) scrollTo({ top: me.y, behavior: 'instant' }); };
    go(); if (a) a.focus({ preventScroll: true });
    // английский перевод и строки признаков меняют высоту карточек уже после показа: место поправляется ещё раз
    setTimeout(go, 0); setTimeout(() => { go(); if (ret === me && F && window.UZ) ret = null; }, 150);
  }
  const stop = () => { ret = null; };
  ['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach(n => addEventListener(n, stop, { passive: true, capture: true }));
  // вызывается из route() после показа любой страницы
  function after(h) {
    strip();
    if (h === 'uzly') { panel(); ULIST.sync(); const p = get(POS); if (p && p.card) ret = p; put(POS, null); back(); return; }
    const p = get(POS); if (!p) return;
    if (/^uzly-\d+$/.test(h)) { p.card = 1; put(POS, p); } else if (!/^raschet/.test(h)) put(POS, null); // расчёт открывается из практикума и возвращает на плакат
  }

  // «Назад» между адресом с условиями и адресом без них не везде вызывает hashchange, а страницы сайта рисует он
  let seen = location.hash; addEventListener('hashchange', () => { seen = location.hash; });
  addEventListener('popstate', () => setTimeout(() => { if (location.hash !== seen) dispatchEvent(new HashChangeEvent('hashchange')); }, 0));

  /* ---------- управление ---------- */
  let tm = 0;
  const act = () => { clearTimeout(tm); save(); paint(); };
  document.addEventListener('click', ev => {
    const c = ev.target.closest && ev.target.closest('#uzres a.ucard');
    if (c) { if (late) save(); put(POS, { y: Math.round(scrollY), n: +c.hash.slice(6) }); return; }
    const b = ev.target.closest && ev.target.closest('[data-uf]'); if (!b) return; const a = b.dataset.uf, k = b.dataset.x, inner = !!b.closest('#uzres');
    if (a === 'copy') { copy(); return; }
    if (a === 'reset') st = none(); else if (a === 'q') st.q = ''; else if (a === 'sys') st.sys = k; else st[k] = st[k] && !inner ? 0 : inner ? 0 : 1;
    const i = document.getElementById('uzq'); if (i.value !== st.q) i.value = st.q;
    act(); if (inner || a === 'reset') i.focus({ preventScroll: !inner });
  });
  document.addEventListener('input', ev => { if (ev.target.id !== 'uzq') return; st.q = ev.target.value; late = 1; put(KEY, st); paint(); clearTimeout(tm); tm = setTimeout(() => { if (location.hash === '#uzly' && late) save(); }, 300); });
  function copy() {
    const p = document.querySelector('.upcopy'), i = p.querySelector('input'), t = p.querySelector('label'); if (late) save(); i.value = link(); p.hidden = false;
    const say = ok => { t.textContent = ok ? L('Ссылка скопирована:', 'Link copied:') : L('Скопируйте ссылку:', 'Copy this link:'); if (!ok) { i.focus(); i.select(); } };
    t.setAttribute('role', 'status');
    if (navigator.clipboard && isSecureContext) navigator.clipboard.writeText(i.value).then(() => say(1), () => say(0)); else say(0);
  }

  const css = document.createElement('style'); css.textContent = `
.upod{display:grid;gap:10px}.upod .search{max-width:420px;width:100%;margin:0;box-sizing:border-box}.upod .chips{margin:0;gap:8px}.upod .chip span{white-space:nowrap}.upod button,.upod a.btn,.upnone button{min-height:44px}
.uprow{display:flex;flex-wrap:wrap;gap:8px 20px;align-items:center;min-height:44px}.uprow p{margin:0;font-weight:600}.upact{display:flex;flex-wrap:wrap;gap:8px}.upact[hidden],.upcopy[hidden]{display:none}.upact .btn,.upcopy .btn{display:inline-flex;align-items:center}
.upcopy{display:flex;flex-wrap:wrap;gap:6px 12px;align-items:center;margin:0}.upcopy .search{flex:1 1 280px;max-width:720px}
.upf{display:block;margin-top:4px}.upnone{margin-top:28px;text-align:left}.upnone h2{margin:0 0 8px}.upnone p{text-align:left}.upod+#uzres .usys:first-child{margin-top:22px}
.upod :focus-visible,#uzres :focus-visible{outline:3px solid var(--blue);outline-offset:2px}
@media(max-width:700px){.upod .chip{padding:0 11px;font-size:14px}.upod .chips{gap:6px}.upsys{position:relative;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin-inline:-16px!important;padding-inline:16px;-webkit-mask:linear-gradient(90deg,transparent,#000 16px,#000 calc(100% - 28px),transparent)}.upsys::-webkit-scrollbar{display:none}.upsys .chip{flex:none}.upfeat{display:grid;grid-template-columns:1fr 1fr}.uprow{gap:8px 12px}.upact .btn{padding-inline:12px;font-size:14px}}`;
  document.head.appendChild(css);
  window.UPODBOR = { html, paint, after, link, pick: s => pick({ ...none(), ...s }), get state() { return { ...st }; } };
})();
