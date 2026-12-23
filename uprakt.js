/* uprakt.js — «Практикум» на страницах техплакатов #uzly-N: найти деталь на схеме, проследить работу, разобрать узел, решить и проверить себя.
   Содержимое лежит отдельно: prakt/<N>.json (формат описан в tools/prakt/README.md), список готовых номеров — prakt/index.json,
   фрагменты листов — img/prakt/, модели узлов — models/uzly/. Загружается из uzlytx.js.
   Страница плаката рисуется повторно (догрузка uzly-idx.json, режимы № 26), поэтому блок — один DOM-элемент,
   который возвращается на место после каждой отрисовки: ответы не теряются, второго блока не бывает.
   Ответы никуда не отправляются. При переходе к другому плакату всё сбрасывается. */
(() => {
  const EN = () => window.LANG === 'en';
  const L = t => t == null ? '' : Array.isArray(t) ? (EN() ? t[1] || t[0] : t[0]) : String(t);
  const E = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
  const T = t => E(L(t));
  // «Сила P» внутри фразы: «сила P», «РП-59» не меняется
  const low = t => { const x = L(t); return E(/^[A-ZА-ЯЁ][a-zа-яё]/.test(x) ? x[0].toLowerCase() + x.slice(1) : x); };
  const U = {
    h: ['Практикум', 'Practice'], learn: ['Изучить', 'Study'], check: ['Проверить себя', 'Test yourself'],
    find: ['Найдите на схеме', 'Find it on the diagram'], how: ['Проследите работу', 'Follow how it works'], dis: ['Разберите узел', 'Take the unit apart'], solve: ['Решите', 'Solve'],
    pick: ['Нажмите номер на рисунке или название в списке.', 'Tap a number on the picture or a name in the list.'],
    pick2: ['Нажмите номер на рисунке или кнопку с номером.', 'Tap a number on the picture or a number button.'],
    hint: ['Подсказка', 'Hint'], sol: ['Разбор', 'Explanation'], chk: ['Проверить', 'Check'], again: ['Ответить ещё раз', 'Try again'], next: ['Следующее', 'Next'], restart: ['Начать заново', 'Start over'],
    ok: ['Верно.', 'Correct.'], bad: ['Неверно.', 'Not correct.'], chosen: ['Вы выбрали', 'You chose'],
    data: ['Учебные числа. К характеристикам самолёта не относятся.', 'Training figures. They are not data of a real aircraft.'],
    c1: ['1 курс', '1st year'], c2: ['2–4 курс', '2nd–4th year'], skip: ['Пропустить', 'Skip'],
    hidden: ['В режиме «Проверить себя» пояснения скрыты.', 'Explanations are hidden while you test yourself.'],
    empty: ['Введите число.', 'Enter a number.'], nan: ['Это не число. Введите одно число, например 1,5 или 1.5.', 'This is not a number. Enter one number, for example 1.5.'],
    sel: ['Сначала выберите ответ.', 'Choose an answer first.'], all: ['Заполните все строки.', 'Fill in every line.'], allo: ['Расставьте все шаги.', 'Put all the steps in order.'],
    zin: ['Увеличить рисунок', 'Zoom in'], zout: ['Уменьшить рисунок', 'Zoom out'], sheet: ['Лист', 'Sheet'],
    open3: ['Открыть 3D-модель узла', 'Open the 3D model of the unit'], mb: ['МБ', 'MB'], step: ['Снять следующую деталь', 'Remove the next part'], back: ['Собрать обратно', 'Put it back together'], iso: ['Показать отдельно', 'Show alone'], allp: ['Показать все детали', 'Show all parts'], spread: ['Разнести детали', 'Spread the parts'],
    nogl: ['Браузер не показывает 3D. Задания ниже решаются по чертежу.', 'This browser cannot show 3D. The tasks below can be solved from the drawing.'], fail: ['3D-модель не загрузилась. Проверьте связь и обновите страницу.', 'The 3D model did not load. Check the connection and refresh the page.'], load3: ['Загружаю модель…', 'Loading the model…'],
    note3: ['Детали раздвинуты, чтобы показать связи между ними. Это не порядок ремонта.', 'The parts are spread to show how they connect. This is not a repair procedure.'],
    print: ['Распечатать задание', 'Print the task'], printk: ['Распечатать с ответами', 'Print with answers'], teach: ['Для преподавателя', 'For the teacher'],
    fio: ['Фамилия, группа', 'Name, group'], date: ['Дата', 'Date'], key: ['Ключ', 'Answer key'], tol: ['допуск', 'tolerance'], ans: ['Ответ', 'Answer'], src: ['Источник', 'Source'], poster: ['Плакат', 'Poster'],
    calc: ['Открыть расчёт с этим числом', 'Open the calculator with this value'], ret: ['Вернуться к плакату №', 'Back to poster No.'], calcn: ['Передано из учебного задания:', 'Taken from the training task:'],
    undo: ['Убрать последний', 'Undo last'], choose: ['выберите', 'choose'], unit: ['Единица', 'Unit'], more: ['Дальше', 'Next'], order: ['Нажимайте шаги по порядку.', 'Tap the steps in order.'],
  };
  const u = k => T(U[k]);
  const app = document.getElementById('app'); if (!app) return;
  const N = () => { const m = /^#uzly-(\d+)$/.exec(location.hash); return m ? +m[1] : 0; };
  const J = {}; let IDX = null, cur = null, qrBox = null; // cur = {n, d, s, el, cmd}

  const get = f => fetch(f).then(r => { if (!r.ok) throw r.status; return r.json(); });
  const index = () => IDX || (IDX = get('prakt/index.json').catch(() => { IDX = null; return []; }));
  const data = n => J[n] || (J[n] = index().then(l => l.includes(n) ? get(`prakt/${n}.json`) : null).catch(() => { delete J[n]; return null; }));

  const fresh = d => ({ mode: 'learn', view: d.views[0].id, z: 1, sel: '', fi: 0, f: {}, step: 0, t: {}, m: null });
  const view = id => cur.d.views.find(v => v.id === id) || cur.d.views[0];
  const pt = id => (cur.d.pts || []).find(p => p.id === id);
  const numOf = p => p.no || p.id;

  /* ---------- рисунок с номерами ---------- */
  // номера листа уже соединены с деталями; у номеров, которые ставит сайт, линию рисуем сами
  const lines = (vid, hl) => { const l = []; (cur.d.pts || []).forEach(p => (p.at || []).forEach(a => { if (a.v === vid && (p.mark || a.mark) && a.tx != null) l.push(`<line x1="${a.x * 100}" y1="${a.y * 100}" x2="${a.tx * 100}" y2="${a.ty * 100}"${hl.includes(p.id) ? ' class="on"' : ''}/>`); })); return l.length ? `<svg class="prln" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">${l.join('')}</svg>` : ''; };
  function stage(vid, key, hl, zoom) {
    const v = view(vid), ps = (cur.d.pts || []).filter(p => (p.at || []).some(a => a.v === v.id));
    const marks = ps.map(p => p.at.filter(a => a.v === v.id).map(a => {
      const on = hl.includes(p.id), st = (x, y) => `left:${(x * 100).toFixed(2)}%;top:${(y * 100).toFixed(2)}%`;
      return (p.mark || a.mark ? `<i class="prn${on ? ' on' : ''}" style="${st(a.x, a.y)}">${E(numOf(p))}</i>` : on ? `<i class="prr" style="${st(a.x, a.y)}"></i>` : '')
        + (on && a.tx != null ? `<i class="prt" style="${st(a.tx, a.ty)}"></i>` : '');
    }).join('')).join('');
    const ln = lines(v.id, hl);
    return `<div class="prstage" data-stage="${key}" data-v="${v.id}"><div class="prpic" style="width:calc(${zoom} * min(100%, ${(v.w / v.h * 78).toFixed(1)}vh))${v.min ? `;min-width:${v.min * zoom}px` : ''}"><img src="${v.img}" width="${v.w}" height="${v.h}" alt="${T(v.cap)}" loading="lazy" draggable="false">${ln}${marks}</div></div>`;
  }
  // ближайший к нажатию номер (или деталь под ним): метки не перекрывают друг друга, зона касания около 44 px
  function hit(stg, ev) {
    const pic = stg.querySelector('.prpic').getBoundingClientRect(), x = ev.clientX - pic.left, y = ev.clientY - pic.top;
    let best = null, bd = 34;
    (cur.d.pts || []).forEach(p => (p.at || []).forEach(a => {
      if (a.v !== stg.dataset.v) return;
      [[a.x, a.y], [a.tx, a.ty]].forEach(([px, py], i) => { if (px == null) return; const d = Math.hypot(px * pic.width - x, py * pic.height - y) + (i ? 4 : 0); if (d < bd) { bd = d; best = p.id; } });
    }));
    return best;
  }
  const zoomBar = z => `<span class="prz"><button type="button" class="btn small" data-pr="z-" aria-label="${u('zout')}"${z <= 1 ? ' disabled' : ''}>−</button><button type="button" class="btn small" data-pr="z+" aria-label="${u('zin')}"${z >= 3 ? ' disabled' : ''}>+</button></span>`;
  const msg = (ok, html) => `<p class="prmsg ${ok ? 'ok' : 'bad'}" role="status"><b>${ok ? u('ok') : u('bad')}</b> ${html}</p>`;
  const warn = k => `<p class="prmsg" role="status">${u(k)}</p>`;

  /* ---------- 1. найти на схеме ---------- */
  function findHTML() {
    const { d, s } = cur, F = d.find || [], ps = (d.pts || []).filter(p => (p.at || []).some(a => a.v === s.view));
    const tabs = d.views.length > 1 ? `<div class="prtabs" role="group">${d.views.map(v => `<button type="button" class="chip${v.id === s.view ? ' on' : ''}" aria-pressed="${v.id === s.view}" data-pr="view" data-x="${v.id}">${T(v.cap)}${v.sheet && d.views.some(w => w.sheet !== d.views[0].sheet) ? ` · ${u('sheet').toLowerCase()} ${v.sheet}` : ''}</button>`).join('')}</div>` : '';
    let side = '', hl = [];
    if (s.mode === 'learn') {
      const p = s.sel && pt(s.sel); if (p) hl = [p.id];
      side = `<p class="small mute">${u('pick')}</p><ol class="prlist">${ps.map(q => `<li><button type="button" data-pr="pt" data-x="${q.id}" aria-pressed="${q.id === s.sel}" class="${q.id === s.sel ? 'on' : ''}"><b>${E(numOf(q))}</b><span>${T(q.t)}</span></button></li>`).join('')}</ol>`
        + (p && p.d ? `<p class="prnote" role="status"><b>${E(numOf(p))}. ${T(p.t)}.</b> ${T(p.d)}</p>` : '');
    } else if (F.length) {
      const i = s.fi, f = F[i], a = s.f[i] || {}, good = pt(f.p);
      if (a.pick) hl = [a.pick]; if (a.ok || a.sol) hl = [f.p];
      const ch = a.pick && pt(a.pick);
      const miss = a.pick && !a.ok ? `${u('chosen')} ${E(numOf(ch))}: ${T(ch.t)}. ${f.miss && f.miss[a.pick] ? T(f.miss[a.pick]) : ch.d ? T(ch.d) : ''}` : '';
      side = `<p class="small mute">${i + 1} / ${F.length}. ${u('pick2')}</p><p class="prq">${f.q ? T(f.q) : (EN() ? 'Find: ' : 'Найдите: ') + low(good.t)}</p>
        <div class="prnums">${ps.map(q => `<button type="button" data-pr="fpick" data-x="${q.id}" class="${hl.includes(q.id) ? 'on' : ''}"${a.ok ? ' disabled' : ''}>${E(numOf(q))}</button>`).join('')}</div>
        ${a.ok ? msg(1, `${E(numOf(good))}: ${T(good.t)}. ${T(f.why || good.d)}`) : a.pick ? msg(0, miss) : ''}
        ${a.hint && !a.ok ? `<p class="prnote">${T(f.hint)}</p>` : ''}${a.sol && !a.ok ? `<p class="prnote" role="status">${E(numOf(good))}: ${T(good.t)}. ${T(f.why || good.d)}</p>` : ''}
        <p class="prrow">${!a.ok && !a.hint && f.hint ? `<button type="button" class="btn small" data-pr="fhint">${u('hint')}</button>` : ''}${a.pick && !a.ok && !a.sol ? `<button type="button" class="btn small" data-pr="fsol">${u('sol')}</button>` : ''}${a.ok || a.sol ? (i < F.length - 1 ? `<button type="button" class="btn small" data-pr="fnext">${u('next')}</button>` : `<button type="button" class="btn small" data-pr="frest">${u('restart')}</button>`) : ''}</p>`;
    }
    return `<h3>${u('find')}</h3>${tabs}<div class="prcols"><div>${stage(s.view, 'find', hl, s.z)}${zoomBar(s.z)}</div><div>${side}</div></div>`;
  }

  /* ---------- 2. как работает: переключаемые состояния ---------- */
  function howHTML() {
    const { d, s } = cur, S = d.steps; if (!S || !S.list.length) return '';
    const st = S.list[s.step];
    if (s.mode === 'check') return `<h3>${S.h ? T(S.h) : u('how')}</h3><p class="mute">${u('hidden')}</p>`;
    return `<h3>${S.h ? T(S.h) : u('how')}</h3><div class="prtabs" role="group">${S.list.map((x, i) => `<button type="button" class="chip${i === s.step ? ' on' : ''}" aria-pressed="${i === s.step}" data-pr="step" data-x="${i}">${S.nonum ? '' : i + 1 + '. '}${T(x.t)}</button>`).join('')}</div>
      <div class="prcols"><div>${stage(st.v || d.views[0].id, 'how', st.hl || [], 1)}</div><div role="status"><p>${T(st.x)}</p></div></div>`;
  }

  /* ---------- 3. разборка: только модель самого узла с отдельными деталями ---------- */
  function disHTML() {
    const { d, s } = cur, m = d.m3d; if (!m) return '';
    if (!s.m) return `<h3>${u('dis')}</h3>${m.lead ? `<p>${T(m.lead)}</p>` : ''}<p><button type="button" class="btn" data-pr="open3">${u('open3')} (${L(m.mb)} ${u('mb')})</button></p>`;
    return `<h3>${u('dis')}</h3><div class="prcols"><div class="pr3w"></div><div class="pr3s"></div></div><p class="small mute">${m.note ? T(m.note) + ' ' : ''}${u('note3')}</p>`;
  }
  function side3() {
    const { d, s } = cur, m = d.m3d, M = s.m, el = cur.el.querySelector('.pr3s'); if (!el) return;
    const hide = s.mode === 'check', p = M.sel && m.parts.find(x => x.id === M.sel);
    el.innerHTML = `<ol class="prlist">${m.parts.map((x, i) => `<li><button type="button" data-pr="p3" data-x="${x.id}" aria-pressed="${x.id === M.sel}" class="${x.id === M.sel ? 'on' : ''}"><b>${E(x.no || i + 1)}</b><span>${hide ? '?' : T(x.t)}</span></button></li>`).join('')}</ol>
      ${p && !hide && p.d ? `<p class="prnote" role="status">${T(p.d)}</p>` : ''}
      <p class="prrow"><button type="button" class="btn small" data-pr="next3"${M.k >= m.order.length ? ' disabled' : ''}>${u('step')}</button><button type="button" class="btn small" data-pr="spread"${M.k >= m.order.length ? ' disabled' : ''}>${u('spread')}</button><button type="button" class="btn small" data-pr="asm"${M.k || M.iso ? '' : ' disabled'}>${u('back')}</button><button type="button" class="btn small" data-pr="iso"${M.sel || M.iso ? '' : ' disabled'} aria-pressed="${!!M.iso}">${M.iso ? u('allp') : u('iso')}</button></p>`;
  }
  const gl = () => { try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; } };
  function open3() {
    const { d, s } = cur, m = d.m3d, me = cur; s.m = { k: 0, sel: '', iso: false, nodes: null };
    paint('dis'); const w = cur.el.querySelector('.pr3w');
    if (!gl()) { w.innerHTML = `<p class="prmsg">${u('nogl')}</p>`; return; }
    w.innerHTML = `<p class="small mute pr3l" role="status">${u('load3')}</p><model-viewer class="pr3" loading="eager" src="${m.src}" alt="${T(m.t || cur.d.cmd)}" camera-controls touch-action="pan-y" interaction-prompt="none" camera-orbit="${w.clientWidth < 500 ? (m.orbit || '35deg 72deg 105%').replace(/[\d.]+%$/, '110%') : m.orbit || '35deg 72deg 105%'}" min-camera-orbit="auto auto 10%" max-camera-orbit="auto auto 400%" environment-image="neutral" tone-mapping="neutral" exposure="${m.exp || .85}" shadow-intensity="0"></model-viewer>`;
    cur.el.querySelector('[data-sec="dis"]').scrollIntoView({ block: 'start' }); // кнопка заменена моделью: показываем её начало, а не середину
    const mv = w.querySelector('model-viewer'), lab = w.querySelector('.pr3l');
    mv.addEventListener('error', () => { lab.textContent = L(U.fail); });
    mv.addEventListener('load', () => {
      const k = Object.getOwnPropertySymbols(mv).find(x => x.description === 'scene'), sc = k && mv[k]; if (!sc) return;
      const nodes = {}; sc.traverse(o => { const id = o.userData && o.userData.part; if (id && !nodes[id]) nodes[id] = { o, p: o.position.clone(), v: o.userData.explode || [0, 0, 0], mats: [] }; });
      Object.entries(nodes).forEach(([id, n]) => n.o.traverse(o => { if (o.isMesh) { o.material = Array.isArray(o.material) ? o.material.map(x => x.clone()) : o.material.clone(); [].concat(o.material).forEach(x => { const c = (m.parts.find(q => q.id === id) || {}).c; if (c) x.color.set(c); n.mats.push([x, x.emissive ? x.emissive.getHex() : 0, x.opacity, x.transparent]); }); } }));
      me.s.m.nodes = nodes; me.s.m.sc = sc; me.s.m.mv = mv; lab.remove(); if (cur === me) { apply3(); side3(); }
    }, { once: true });
  }
  function dolly(far) {
    const M = cur.s.m, mv = M.mv; if (!mv || !!M.far === far) return;
    const o = mv.getCameraOrbit(), k = cur.d.m3d.far || 1.7; M.far = far;
    mv.cameraOrbit = `${o.theta}rad ${o.phi}rad ${far ? o.radius * k : o.radius / k}m`;
  }
  function apply3() {
    const M = cur.s.m, m = cur.d.m3d; if (!M || !M.nodes) return;
    const out = new Set(m.order.slice(0, M.k));
    for (const [id, n] of Object.entries(M.nodes)) {
      const e = out.has(id) ? 1 : 0, [x, y, z] = n.v; n.o.position.set(n.p.x + x * e, n.p.y + z * e, n.p.z - y * e); // Blender Z вверх → glTF Y вверх
      n.o.visible = !M.iso || id === M.sel;
      n.mats.forEach(([mt, em, op, tr]) => { const on = id === M.sel && !M.iso; if (mt.emissive) mt.emissive.setHex(on ? 0x8a2a10 : em); const dim = M.sel && !on && !M.iso; mt.transparent = dim || tr; mt.opacity = dim ? .35 : op; mt.needsUpdate = true; });
    }
    dolly(M.k >= Math.min(3, m.order.length));
    if (M.sc.queueRender) M.sc.queueRender();
  }

  /* ---------- 4. задачи ---------- */
  const strict = v => { const t = String(v).trim().replace(/[−–]/g, '-').replace(/[\s\u00a0]/g, ''); return /^[+-]?(\d+([.,]\d*)?|[.,]\d+)$/.test(t) ? parseFloat(t.replace(',', '.')) : NaN; };
  const fill = (t, p) => T(t).replace(/\{(\w+)\}/g, (m, k) => p && p[k] != null ? T(p[k]) : m);
  const dec = x => { const t = String(+(+x).toFixed(4)); return EN() ? t : t.replace('.', ',').replace('-', '−'); };
  const units = q => (q.units || []).map(([t, k]) => [L(t), k]);
  const setOf = (q, a) => (q.sets || [{}])[a.set || 0];
  function taskHTML(q, i, pre) {
    const a = cur.s.t[q.id] || (cur.s.t[q.id] = {}), S = setOf(q, a), K = `data-t="${q.id}"`, done = a.ok;
    let body = '';
    if (q.k === 'choice') body = `<div class="pro" role="radiogroup" aria-label="${fill(q.q, S.p)}">${q.o.map((o, j) => `<button type="button" role="radio" aria-checked="${a.v === j}" class="${a.v === j ? (a.sent ? (a.ok ? 'ok' : 'bad') : 'on') : ''}" data-pr="ch" ${K} data-x="${j}"${done ? ' disabled' : ''}>${T(o)}</button>`).join('')}</div>`;
    if (q.k === 'num') {
      const us = units(q);
      body = `${(q.sets || []).length > 1 ? `<div class="prtabs" role="group">${q.sets.map((x, j) => `<button type="button" class="chip${j === (a.set || 0) ? ' on' : ''}" aria-pressed="${j === (a.set || 0)}" data-pr="set" ${K} data-x="${j}">${T(x.t)}</button>`).join('')}</div>` : ''}
        <p class="prrow"><label for="pr-${q.id}">${T(q.ans)}</label><input id="pr-${q.id}" type="text" inputmode="decimal" autocomplete="off" data-in="${q.id}" value="${E(a.raw || '')}">${us.length > 1 ? `<select data-un="${q.id}" aria-label="${u('unit')}">${us.map(([t], j) => `<option value="${j}"${j === (a.un || 0) ? ' selected' : ''}>${E(t)}</option>`).join('')}</select>` : us.length ? `<span>${E(us[0][0])}</span>` : ''}<button type="button" class="btn small" data-pr="num" ${K}>${u('chk')}</button></p>`;
    }
    if (q.k === 'order') {
      const v = a.v || [];
      body = `<p class="small mute">${u('order')}</p><ol class="pror">${v.map(j => `<li>${T(q.items[j])}</li>`).join('')}</ol><div class="pro">${q.mix.filter(j => !v.includes(j)).map(j => `<button type="button" data-pr="ord" ${K} data-x="${j}">${T(q.items[j])}</button>`).join('')}</div>
        ${done ? '' : `<p class="prrow"><button type="button" class="btn small" data-pr="ordu" ${K}${v.length ? '' : ' disabled'}>${u('undo')}</button><button type="button" class="btn small" data-pr="ordc" ${K}>${u('chk')}</button></p>`}`;
    }
    if (q.k === 'match') {
      const v = a.v || [];
      body = `<div class="prm">${q.l.map((x, j) => `<label class="${a.sent ? (v[j] === q.a[j] ? 'ok' : 'bad') : ''}"><span>${T(x)}</span><select data-m="${q.id}" data-x="${j}"${done ? ' disabled' : ''}><option value="">${u('choose')}</option>${q.r.map((r, k) => `<option value="${k}"${v[j] === k ? ' selected' : ''}>${T(r)}</option>`).join('')}</select></label>`).join('')}</div>${done ? '' : `<p class="prrow"><button type="button" class="btn small" data-pr="mat" ${K}>${u('chk')}</button></p>`}`;
    }
    const why = S.sol ? fill(S.sol, S.p) : fill(q.why, S.p);
    const c = q.calc && (a.ok || a.sol) ? `<button type="button" class="btn small" data-pr="calc" ${K}>${u('calc')}</button>` : '';
    return `<div class="prtask" data-task="${q.id}">${pre ? '' : `<p class="small mute">${i + 1}. ${q.lvl === 1 ? u('c1') : u('c2')}</p>`}
      <p class="prq">${fill(q.q, S.p)}</p>${q.data ? `<p class="small prdata">${u('data')}</p>` : ''}${q.v ? stage(q.v, 'q', q.hl || [], 1) : ''}${body}
      <div aria-live="polite">${a.msg || ''}</div>${a.hint && !a.ok ? `<p class="prnote">${fill(q.hint, S.p)}</p>` : ''}${a.ok || a.sol ? `<p class="prnote">${why}</p>` : ''}
      <p class="prrow">${!a.ok && !a.hint && q.hint ? `<button type="button" class="btn small" data-pr="hint" ${K}>${u('hint')}</button>` : ''}${a.sent && !a.ok && !a.sol ? `<button type="button" class="btn small" data-pr="sol" ${K}>${u('sol')}</button>` : ''}${a.sent ? `<button type="button" class="btn small" data-pr="re" ${K}>${u('again')}</button>` : ''}${c}</p></div>`;
  }
  const solveHTML = () => { const Q = cur.d.tasks || []; return Q.length ? `<h3>${u('solve')}</h3>${Q.map((q, i) => taskHTML(q, i)).join('')}` : ''; };
  const linksHTML = () => {
    const d = cur.d;
    return `${(d.links || []).length ? `<p class="prlinks">${d.links.map(l => `<a href="${E(l.h)}">${T(l.t)}</a>`).join('')}</p>` : ''}${d.src ? `<p class="small mute">${u('src')}: ${T(d.src)}</p>` : ''}
      <p class="prrow"><button type="button" class="btn small" data-pr="print">${u('print')}</button><button type="button" class="btn small" data-pr="printk">${u('printk')}</button></p>`;
  };
  const SEC = { find: () => cur.d.find || cur.d.pts && !cur.d.nofind ? findHTML() : '', how: howHTML, dis: disHTML, solve: solveHTML, links: linksHTML };
  function paint(k) {
    const el = cur.el.querySelector(`[data-sec="${k}"]`); if (!el) return;
    if (k === 'dis' && cur.s.m && el.querySelector('model-viewer')) { side3(); return; } // модель не пересоздаём: ракурс сохраняется
    const act = el.contains(document.activeElement) ? document.activeElement : null;
    const key = act && (act.dataset.pr ? `[data-pr="${act.dataset.pr}"]${act.dataset.x ? `[data-x="${act.dataset.x}"]` : ''}${act.dataset.t ? `[data-t="${act.dataset.t}"]` : ''}` : act.id ? '#' + act.id : '');
    const sg = el.querySelector('.prstage'), sx = sg ? [sg.scrollLeft, sg.scrollTop] : null;
    el.innerHTML = SEC[k](); el.hidden = !el.innerHTML;
    const s2 = el.querySelector('.prstage'); if (s2 && sx) { s2.scrollLeft = sx[0]; s2.scrollTop = sx[1]; }
    if (k === 'how') seek(el);
    if (key) { const f = el.querySelector(key + ':not(:disabled)') || el.querySelector(`[data-task="${act.dataset.t || ''}"] .prrow button:not(:disabled)`) || el.querySelector('.prrow button:not(:disabled)'); if (f) f.focus({ preventScroll: true }); }
    if (k === 'dis' && cur.s.m) side3();
  }
  // широкая схема на телефоне прокручивается к выделенной детали
  function seek(el) { const g = el.querySelector('.prstage'), i = g && g.querySelector('.on,.prr'); if (i && g.scrollWidth > g.clientWidth) g.scrollLeft = i.offsetLeft - g.clientWidth / 2; }
  function paintTask(id) {
    const all = cur.d.tasks || [], i = all.findIndex(q => q.id === id), q = i >= 0 ? all[i] : cur.d.qr, root = i >= 0 ? cur.el : qrBox;
    const old = root && root.querySelector(`[data-task="${id}"]`); if (!old) return;
    const act = old.contains(document.activeElement) ? document.activeElement : null, kx = act && `[data-pr="${act.dataset.pr}"]${act.dataset.x ? `[data-x="${act.dataset.x}"]` : ''}`, inp = act && act.id;
    old.outerHTML = taskHTML(q, i, i < 0);
    if (act) { const nw = root.querySelector(`[data-task="${id}"]`), f = (inp && nw.querySelector('#' + inp)) || nw.querySelector(kx + ':not(:disabled)') || nw.querySelector('.prrow button:not(:disabled)'); if (f) f.focus({ preventScroll: true }); }
  }

  /* ---------- вставка на страницу ---------- */
  function build() {
    const el = document.createElement('section'); el.className = 'band prakt'; el.id = 'praktikum-' + cur.n; el.setAttribute('data-noi18n', '');
    el.innerHTML = `<div class="wrap"><h2 tabindex="-1">${u('h')}</h2>${(cur.d.find || []).length || (cur.d.steps || {}).list ? `<div class="prtabs" role="group"><button type="button" class="chip on" aria-pressed="true" data-pr="mode" data-x="learn">${u('learn')}</button><button type="button" class="chip" aria-pressed="false" data-pr="mode" data-x="check">${u('check')}</button></div>` : ''}${Object.keys(SEC).map(k => `<div data-sec="${k}"></div>`).join('')}</div>`;
    cur.el = el; Object.keys(SEC).forEach(paint);
    const c = document.createElement('p'); c.className = 'prcmd'; c.setAttribute('data-noi18n', '');
    c.innerHTML = `<span>${T(cur.d.cmd)}</span> <button type="button" class="btn small" data-pr="go">${u('h')}</button>`; cur.cmd = c;
  }
  function place() {
    const n = N(); if (!n) { if (cur) drop(); back(); return; }
    if (cur && cur.n !== n) drop();
    if (!cur) { data(n).then(d => { if (d && N() === n && !cur) { cur = { n, d, s: fresh(d) }; restore(); build(); place(); } }); return; }
    const hero = app.querySelector('.uphero,.uph2 .wrap,.uhero .wrap'); if (!hero) return;
    if (!cur.cmd.isConnected) hero.appendChild(cur.cmd);
    if (!cur.el.isConnected) {
      const t26 = app.querySelector('#u26task'), first = [...app.querySelectorAll('section.band')].find(x => !x.matches('.uhero,.qrband,.prakt'));
      if (t26) t26.before(cur.el);
      else if (first) {
        // после листа плаката и до «Как это работает»: делим секцию, чтобы не вкладывать полосу в полосу
        const two = first.querySelector('.utwo'); if (!two) return;
        cur.el.classList.add('prin'); two.after(cur.el);
      }
    }
    const h = app.querySelector('.uexpl [data-selfq]'); if (h) h.remove(); // вопрос для самопроверки заменён заданиями практикума
    qr();
    if (cur.back) { const id = cur.back; cur.back = ''; const t = cur.el.querySelector(`[data-task="${id}"]`); if (t) requestAnimationFrame(() => t.scrollIntoView({ block: 'center' })); }
  }
  function drop() { if (cur.el) cur.el.remove(); if (cur.cmd) cur.cmd.remove(); if (qrBox) qrBox.remove(); qrBox = null; cur = null; }
  // задание при входе по QR: место для него даёт блок .qrband (index.html), у № 18 там свой вопрос
  function qr() {
    const b = app.querySelector('.qrband .qrp'); if (!b || b.querySelector('.prqr')) return;
    if (!qrBox) {
      qrBox = document.createElement('div'); qrBox.className = 'prqr'; qrBox.setAttribute('data-noi18n', '');
      const own = b.querySelector('.qz');
      qrBox.innerHTML = (own || !cur.d.qr ? '' : taskHTML(cur.d.qr, -1, true)) + `<p class="prrow"><button type="button" class="btn small" data-pr="skip">${u('skip')}</button></p>`;
    }
    b.appendChild(qrBox);
  }

  /* ---------- расчёт с возвратом ---------- */
  const KEY = 'prakt-back';
  const peek = () => { try { return JSON.parse(sessionStorage.getItem(KEY) || 'null'); } catch (e) { return null; } };
  function restore() { const b = peek(); if (!b || b.n !== cur.n) return; try { sessionStorage.removeItem(KEY); } catch (e) { } cur.s.t[b.t] = b.a; cur.back = b.t; }
  function back() {
    if (!/^#raschet/.test(location.hash)) return; const b = peek(), rc = document.getElementById('rc'); if (!b || !rc || app.querySelector('.prback') || rc.dataset.id !== b.go) return;
    rc.closest('section').insertAdjacentHTML('beforebegin', `<section class="band prback" data-noi18n><div class="wrap"><p>${u('calcn')} ${E(b.what)}. ${u('data')}</p><p>${E(b.note)}</p><p><a class="btn" href="#uzly-${b.n}">${u('ret')} ${b.n}</a></p></div></section>`);
  }
  function calc(q, btn) {
    const a = cur.s.t[q.id], S = setOf(q, a), c = q.calc, set = {};
    Object.entries(c.set).forEach(([k, v]) => { set[k] = v === '$a' ? S.a : S.p && S.p[v] != null ? strict(L(S.p[v])) : v; });
    try { sessionStorage.setItem(KEY, JSON.stringify({ n: cur.n, t: q.id, a, go: c.go, what: L(c.what).replace(/\{(\w+)\}/g, (m, k) => k === 'a' ? dec(S.a) : L(S.p[k])), note: L(c.note) })); } catch (e) { }
    // calc.js сам принимает значения кнопкой [data-rc-go]: передаём только то, что названо в задании
    const b = document.createElement('button'); b.dataset.rcGo = c.go; Object.entries(set).forEach(([k, v]) => { b.dataset[k] = v; }); b.hidden = true; app.appendChild(b); b.click(); b.remove();
  }

  /* ---------- проверка ответов ---------- */
  const taskBy = id => (cur.d.tasks || []).concat(cur.d.qr ? [cur.d.qr] : []).find(q => q.id === id);
  function judge(q, a) {
    const S = setOf(q, a); a.msg = '';
    if (q.k === 'choice') { a.sent = 1; a.ok = a.v === q.a; a.msg = msg(a.ok, a.ok ? '' : T((q.e || [])[a.v])); }
    if (q.k === 'num') {
      const raw = String(a.raw || ''); if (!raw.trim()) { a.sent = a.ok = 0; a.msg = warn('empty'); return; }
      const v = strict(raw); if (isNaN(v)) { a.sent = a.ok = 0; a.msg = warn('nan'); return; }
      const k = (q.units || [[0, 1]])[a.un || 0][1], x = v * k, tol = S.tol != null ? S.tol : q.tol, un = units(q)[0], near = y => Math.abs(x - y) <= tol + 1e-9;
      a.sent = 1; a.ok = near(S.a);
      const w = (S.wrong || q.wrong || []).find(w => near(w[0]));
      a.msg = msg(a.ok, a.ok ? '' : w ? fill(w[1], S.p) : near(-S.a) && S.a ? (EN() ? 'The value is right, but the sign is not. Check the directions given in the task.' : 'Величина верна, а знак нет. Проверьте направления, заданные в условии.') : x > S.a ? (EN() ? 'The result is too large. Substitute the values again and check the units.' : 'Получилось больше, чем нужно. Подставьте числа ещё раз и проверьте единицы.') : (EN() ? 'The result is too small. Substitute the values again and check the units.' : 'Получилось меньше, чем нужно. Подставьте числа ещё раз и проверьте единицы.'));
    }
    if (q.k === 'order') {
      const v = a.v || []; if (v.length < q.items.length) { a.msg = warn('allo'); return; }
      const i = v.findIndex((x, j) => x !== j); a.sent = 1; a.ok = i < 0;
      a.msg = msg(a.ok, a.ok ? '' : EN() ? `The order is right up to step ${i}. Check step ${i + 1}: “${E(L(q.items[v[i]]))}”.` : `${i ? `До шага ${i} порядок верный. ` : ''}Проверьте шаг ${i + 1}: «${E(L(q.items[v[i]]))}».`);
    }
    if (q.k === 'match') {
      const v = a.v || []; if (q.l.some((x, j) => v[j] == null)) { a.msg = warn('all'); return; }
      const bad = q.l.map((x, j) => j).filter(j => v[j] !== q.a[j]); a.sent = 1; a.ok = !bad.length;
      a.msg = msg(a.ok, bad.length ? `${EN() ? 'Correct' : 'Совпало'}: ${q.l.length - bad.length} / ${q.l.length}. ${EN() ? 'Check' : 'Проверьте'}: ${bad.map(j => T(q.l[j])).join('; ')}.` : '');
    }
  }
  function click(ev) {
    if (!cur) return; const b = ev.target.closest('[data-pr]');
    if (!b) {
      const sg = ev.target.closest('.prstage[data-stage="find"]'); if (!sg || !cur.el.contains(sg)) return;
      const id = hit(sg, ev); if (!id) return; if (cur.s.mode === 'learn') { cur.s.sel = cur.s.sel === id ? '' : id; paint('find'); } else fpick(id); return;
    }
    const { d, s } = cur, k = b.dataset.pr, x = b.dataset.x, q = b.dataset.t && taskBy(b.dataset.t), a = q && s.t[q.id];
    if (q) {
      if (k === 'calc') { calc(q, b); return; }
      if (k === 'ch') { a.v = +x; judge(q, a); }
      else if (k === 'num' || k === 'ordc' || k === 'mat') judge(q, a);
      else if (k === 'ord') { a.v = (a.v || []).concat(+x); a.sent = 0; a.msg = ''; }
      else if (k === 'ordu') { a.v = (a.v || []).slice(0, -1); a.sent = 0; a.msg = ''; }
      else if (k === 'set') s.t[q.id] = { set: +x };
      else if (k === 'hint') a.hint = 1; else if (k === 'sol') a.sol = 1; else if (k === 're') s.t[q.id] = { set: a.set };
      paintTask(q.id); return;
    }
    const f = s.f[s.fi] || (s.f[s.fi] = {});
    switch (k) {
      case 'go': cur.el.scrollIntoView({ block: 'start' }); cur.el.querySelector('h2').focus({ preventScroll: true }); break;
      case 'skip': { const t = app.querySelector('.qrband'); if (t) t.hidden = true; const h = app.querySelector('h1'); if (h) { h.tabIndex = -1; h.focus(); } break; }
      case 'mode': s.mode = x; s.sel = ''; s.fi = 0; s.f = {}; if (x === 'check' && d.find && d.find.length) s.view = home(d.find[0].p); b.parentNode.querySelectorAll('[data-pr]').forEach(y => { y.classList.toggle('on', y === b); y.setAttribute('aria-pressed', y === b); }); ['find', 'how', 'dis'].forEach(paint); break;
      case 'view': s.view = x; s.z = 1; paint('find'); break;
      case 'z+': case 'z-': s.z = Math.max(1, Math.min(3, s.z + (k === 'z+' ? .5 : -.5))); paint('find'); break;
      case 'pt': s.sel = s.sel === x ? '' : x; paint('find'); break;
      case 'fpick': fpick(x); break;
      case 'fhint': f.hint = 1; paint('find'); break;
      case 'fsol': f.sol = 1; s.view = home(d.find[s.fi].p); paint('find'); break;
      case 'fnext': s.fi++; s.view = home(d.find[s.fi].p); paint('find'); break;
      case 'frest': s.fi = 0; s.f = {}; s.view = home(d.find[0].p); paint('find'); break;
      case 'step': s.step = +x; paint('how'); break;
      case 'open3': open3(); break;
      case 'p3': s.m.sel = s.m.sel === x ? '' : x; if (!s.m.sel) s.m.iso = false; apply3(); side3f(k, x); break;
      case 'next3': s.m.k++; s.m.sel = d.m3d.order[s.m.k - 1]; s.m.iso = false; apply3(); side3f(k); break;
      case 'spread': s.m.k = d.m3d.order.length; s.m.sel = ''; s.m.iso = false; apply3(); side3f('asm'); break;
      case 'asm': s.m.k = 0; s.m.sel = ''; s.m.iso = false; apply3(); side3f('next3'); break;
      case 'iso': s.m.iso = !s.m.iso; apply3(); side3f(k); break;
      case 'print': case 'printk': print(k === 'printk'); break;
    }
  }
  function side3f(k, x) { side3(); const f = cur.el.querySelector(`.pr3s [data-pr="${k}"]${x ? `[data-x="${x}"]` : ''}:not(:disabled)`) || cur.el.querySelector('.pr3s .prrow button:not(:disabled)'); if (f) f.focus({ preventScroll: true }); }
  const home = id => { const p = pt(id), here = p.at.some(a => a.v === cur.s.view); return here ? cur.s.view : p.at[0].v; };
  function fpick(id) { const s = cur.s, f = s.f[s.fi] || (s.f[s.fi] = {}); if (f.ok) return; f.pick = id; f.ok = id === cur.d.find[s.fi].p; if (f.ok) f.sol = 0; paint('find'); }
  document.addEventListener('click', click);
  document.addEventListener('input', ev => { // новые данные сбрасывают прежний результат
    if (!cur) return; const id = ev.target.dataset && ev.target.dataset.in; if (!id) return; const a = cur.s.t[id]; a.raw = ev.target.value;
    if (a.sent || a.msg) { a.sent = a.ok = a.sol = 0; a.msg = ''; const p = ev.target.selectionStart; paintTask(id); const i = document.getElementById('pr-' + id); if (i) { i.focus({ preventScroll: true }); try { i.setSelectionRange(p, p); } catch (e) { } } }
  });
  document.addEventListener('change', ev => {
    if (!cur || !ev.target.dataset) return; const D = ev.target.dataset;
    if (D.un) { const a = cur.s.t[D.un]; a.un = +ev.target.value; a.sent = a.ok = a.sol = 0; a.msg = ''; paintTask(D.un); }
    if (D.m) { const a = cur.s.t[D.m]; a.v = a.v || []; a.v[+D.x] = ev.target.value === '' ? null : +ev.target.value; if (a.sent) { a.sent = a.ok = a.sol = 0; a.msg = ''; paintTask(D.m); } }
  });
  document.addEventListener('keydown', ev => {
    if (!cur) return;
    if (ev.key === 'Enter' && ev.target.dataset && ev.target.dataset.in) { const q = taskBy(ev.target.dataset.in); judge(q, cur.s.t[q.id]); paintTask(q.id); }
    if (ev.key === 'Escape' && !document.querySelector('.lb') && cur.el.contains(document.activeElement)) { if (cur.s.m && (cur.s.m.sel || cur.s.m.iso)) { cur.s.m.sel = ''; cur.s.m.iso = false; apply3(); side3(); } if (cur.s.z > 1 || cur.s.sel) { cur.s.z = 1; cur.s.sel = ''; paint('find'); } }
  });

  /* ---------- печать A4 ---------- */
  // рисунки и задания одного плаката для печати: из них собираются и отдельный лист, и лист занятия (ulist.js)
  // o.lvl — только задания этого курса, o.start — номер первого задания
  function sheet(n, d, s, key, o = {}) {
    const keep = cur; cur = { n, d, s };
    try {
      const out = [], F = d.find || [], Q = (d.tasks || []).filter(q => !o.lvl || q.lvl === o.lvl); let k = (o.start || 1) - 1;
      const line = n => '<p class="prl"></p>'.repeat(n);
      const used = [...new Set(F.map(f => pt(f.p).at[0].v).concat(Q.map(q => q.v).filter(Boolean)))]; if (!used.length && d.views[0]) used.push(d.views[0].id);
      // деталь, названная в задании номером, должна быть видна хотя бы на одном рисунке бланка
      Q.forEach(q => [q.q, ...(q.o || []), ...(q.items || []), ...(q.l || []), ...(q.r || [])].forEach(t => (L(t).match(/\([^()]*\)/g) || []).forEach(g => g.slice(1, -1).split(/[\s,–]+/).forEach(x => { const p = (d.pts || []).find(p => String(L(numOf(p))) === x); if (p && !p.at.some(a => used.includes(a.v))) used.push(p.at[0].v); }))));
      // высота рисунка, мм: не меньше lo, при которой кружок с номером листа на бумаге около 2,8 мм, и по возможности обычная hi
      const size = id => { const v = view(id), r = v.w / v.h, m = Math.min(176 / r, 150), h = Math.min(used.length > 2 ? 52 : used.length > 1 ? 66 : r < .7 ? 110 : r > 2.7 ? 34 : 84, m), lo = Math.min(v.ring ? Math.max(2.8 / v.ring, 42) : h * .8, m); return { id, r, lo, hi: Math.max(h, lo) }; };
      const wide = (l, k) => l.reduce((s, x) => s + x.r * x[k], 6 * (l.length - 1)), rows = [];
      used.map(size).forEach(x => { const l = rows[rows.length - 1]; if (l && wide([...l, x], 'lo') <= 176) l.push(x); else rows.push([x]); });
      rows.forEach(l => { const a = wide(l, 'lo'), b = wide(l, 'hi'), t = b > 176 ? Math.max(0, (176 - a) / (b - a)) : 1; l.forEach(x => { x.h = x.lo + t * (x.hi - x.lo); }); });
      const pic = (id, h) => { const v = view(id), ps = (d.pts || []).filter(p => p.at.some(a => a.v === id) && (p.mark || p.at.some(a => a.mark))); const W = (h * v.w / v.h).toFixed(1); return `<div class="prpf" style="width:${W}mm"><div class="prpp" style="height:${h.toFixed(1)}mm;width:${W}mm"><img src="${v.img}" alt="">${lines(id, [])}${ps.map(p => p.at.filter(a => a.v === id).map(a => `<i class="prn" style="left:${a.x * 100}%;top:${a.y * 100}%">${E(numOf(p))}</i>`).join('')).join('')}</div>${used.length > 1 ? `<p class="prs">${T(v.cap)}</p>` : ''}</div>`; };
      F.forEach(f => { k++; const p = pt(f.p); out.push(`<li><p>${f.q ? T(f.q) : (EN() ? 'Find the number of: ' : 'Найдите номер: ') + low(p.t)}${key ? '' : ' ______'}</p>${key ? `<p class="prk">${u('ans')}: ${E(numOf(p))}, ${low(p.t)}. ${T(f.why || p.d)}</p>` : ''}</li>`); });
      // в листе без ответов номер искомой детали не повторяется в других заданиях: «Кронштейн (3)» печатается как «Кронштейн»
      const asked = F.map(f => String(L(numOf(pt(f.p))))), mask = h => key ? h : h.replace(/\s*\(([^()]*)\)/g, (m, g) => { const t = g.split(/[\s,–]+|и|and/).filter(Boolean); return t.every(x => /^(\d+[а-яa-z]?|[IVX]+|[A-ZА-Я])$/.test(x)) && t.some(x => asked.includes(x)) ? '' : m; });
      Q.forEach(q => {
        k++; const a = cur.s.t[q.id] || {}, S = setOf(q, a), us = units(q); let b = '', an = '';
        if (q.k === 'choice') { b = q.o.map(o => `<div>□ ${T(o)}</div>`).join(''); an = T(q.o[q.a]); }
        if (q.k === 'num') { b = key ? '' : `<p>${T(q.ans)} ____________ ${us.length ? E(us[0][0]) : ''}</p>` + line(2); an = `${dec(S.a)}${us.length && us[0][0] ? (us[0][0] === '°' ? '' : ' ') + E(us[0][0]) : ''}, ${u('tol')} ±${dec(S.tol != null ? S.tol : q.tol)}`; }
        if (q.k === 'order') { b = q.mix.map(j => `<div>___ ${T(q.items[j])}</div>`).join(''); an = q.items.map((x, i) => `${i + 1}) ${T(x)}`).join('; '); }
        if (q.k === 'match') { b = q.l.map(x => `<div>${T(x)}: ____________________</div>`).join('') + `<p>${q.r.map(T).join(' · ')}</p>`; an = q.l.map((x, i) => `${T(x)}: ${T(q.r[q.a[i]])}`).join('; '); }
        out.push(`<li><p>${mask(fill(q.q, S.p))}</p>${q.data ? `<p class="prs">${u('data')}</p>` : ''}${mask(b)}${key ? `<p class="prk">${u('ans')}: ${an}. ${S.sol ? fill(S.sol, S.p) : fill(q.why, S.p)}</p>` : ''}</li>`);
      });
      return { pics: rows.map(l => `<div class="prps">${l.map(x => pic(x.id, x.h)).join('')}</div>`).join(''), list: `<ol start="${o.start || 1}">${out.join('')}</ol>`, n: out.length, src: d.src ? `<p class="prs">${u('src')}: ${T(d.src)}</p>` : '' };
    } finally { cur = keep; }
  }
  const FIO = () => `<p>${u('fio')}: ______________________________ ${u('date')}: ____________</p>`;
  const AIR = { Ту: 'Tu', Ил: 'Il', Ан: 'An', Су: 'Su', Як: 'Yak', МиГ: 'MiG', В: 'V' };
  const air = t => EN() ? String(t || '').replace(/[А-Яа-я]+/g, w => AIR[w] || w) : t || '';
  function out(html, title) {
    const o = document.createElement('div'), t = document.title; o.id = 'prprint'; o.setAttribute('data-noi18n', ''); o.innerHTML = html;
    document.body.appendChild(o); document.body.classList.add('prprinting'); if (title) document.title = title;
    const end = () => { document.body.classList.remove('prprinting'); o.remove(); if (title) document.title = t; removeEventListener('afterprint', end); }; addEventListener('afterprint', end);
    return Promise.all([...o.querySelectorAll('img')].map(i => i.decode ? i.decode().catch(() => { }) : 0)).then(() => window.print());
  }
  function print(key) {
    const d = cur.d, P = (window.SITE.posters || []).find(p => p[0] === cur.n) || [], S = sheet(cur.n, d, cur.s, key);
    const nm = EN() ? (document.querySelector('.uhero h1') || {}).textContent || P[1] : P[1];
    out(`<h1>${u('poster')} ${cur.n}. ${E(nm || '')}${P[3] && !d.notype ? ` · ${E(air(P[3]))}` : ''}${key ? ` · ${u('key')}` : ''}</h1>${key ? '' : FIO()}${S.pics}${S.list}${key ? S.src : ''}<p class="prs">suhayliis.github.io/aviaclass/p/${cur.n}/</p>`);
  }

  const st = document.createElement('style'); st.textContent = `
.prakt{text-align:left}.prakt.prin{padding:40px 0 0}.prakt.prin>.wrap{padding:0;max-width:none;width:auto;margin:0}.prakt p,.prback p,.prcmd,.prqr p{text-align:left;hyphens:manual}.prakt h2{margin:0 0 12px;outline:0}.prakt h3{margin:32px 0 10px}.prakt>.wrap>[data-sec][hidden]{display:none}
.prakt button,.prqr button,.prcmd button{min-height:44px;min-width:44px}.prakt :is(button,select,input):focus-visible,.prqr :focus-visible,.prcmd :focus-visible{outline:3px solid var(--blue);outline-offset:2px}
.prcmd{margin:14px 0 0;display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center}
.prtabs{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px}.prtabs .chip{white-space:normal;text-align:left}
.prcols{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:20px 28px;align-items:start}@media(max-width:860px){.prcols{grid-template-columns:minmax(0,1fr)}}
.prstage{overflow:auto;border:1px solid var(--rule);background:#fff;max-height:80vh}.prstage[data-stage=find]{cursor:pointer}.prstage[data-stage=q]{max-width:640px;margin:8px 0}.prpic{position:relative;margin:0 auto}.prpic img{display:block;width:100%;height:auto;user-select:none}
.prln{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}.prln line{stroke:#16181b;stroke-width:1.5;vector-effect:non-scaling-stroke}.prln .on{stroke:#b5401d;stroke-width:2.5}
.prpic i,.prpp i{position:absolute;transform:translate(-50%,-50%);font-style:normal;pointer-events:none;box-sizing:border-box}
.prr{width:34px;height:34px;border:4px solid #b5401d;border-radius:50%}.prt{width:16px;height:16px;border:4px solid #b5401d;border-radius:50%;background:#fff}
.prn{min-width:26px;height:26px;padding:0 5px;border-radius:13px;background:#16181b;color:#fff;font:600 14px/26px "Golos Text",sans-serif;text-align:center;border:0}.prn.on{background:#b5401d;outline:3px solid #fff}
.prz{display:inline-flex;gap:8px;margin-top:8px}
.prlist{list-style:none;margin:0;padding:0;border-top:1px solid var(--rule)}.prlist li{border-bottom:1px solid var(--rule)}.prlist button{display:flex;gap:12px;align-items:center;width:100%;padding:6px 8px;border:0;background:none;font:inherit;color:inherit;text-align:left;cursor:pointer}.prlist b{min-width:1.8em}.prlist button.on{background:var(--soft);text-decoration:underline;text-underline-offset:4px}
.prnums{display:flex;flex-wrap:wrap;gap:8px}.prnums button,.pro button{font:inherit;color:inherit;background:var(--bg);border:1px solid var(--mute);border-radius:3px;cursor:pointer}.prnums button.on,.pro button.on{border:2px solid var(--ink);font-weight:600}.prnums button:disabled,.pro button:disabled{cursor:default;opacity:1;color:inherit}
.pro{display:grid;gap:8px;max-width:760px}.pro button{padding:9px 12px;text-align:left}.pro button.ok{border:2px solid #1e8a4c}.pro button.bad{border:2px solid var(--red);text-decoration:line-through}
.prq{font-weight:600;margin:4px 0 10px}.prtask{border-top:1px solid var(--rule);padding:14px 0 10px;max-width:860px}.prqr .prtask{border:0}.prdata{margin:0 0 10px}
.prrow{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:10px 0}.prrow input{width:8em;min-height:44px;font:inherit;padding:6px 10px;border:1px solid var(--mute);border-radius:3px;background:var(--bg);color:var(--ink)}.prakt select,.prqr select{min-height:44px;font:inherit;max-width:100%;padding:6px 8px;border:1px solid var(--mute);border-radius:3px;background:var(--bg);color:var(--ink)}
.prmsg{margin:10px 0}.prmsg.ok b{color:light-dark(#1e7a44,#7fd0a0)}.prmsg.bad b{color:var(--red-t,var(--red))}.prnote{margin:10px 0;max-width:760px}
.prm{display:grid;gap:8px}.prm label{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.2fr);gap:12px;align-items:center;border-bottom:1px solid var(--rule);padding-bottom:8px}.prm label.ok span::after{content:" ✓"}.prm label.bad span::after{content:" ✕"}@media(max-width:560px){.prm label{grid-template-columns:minmax(0,1fr)}}
.pror{margin:0 0 10px;padding-left:1.6em}.prlinks{display:flex;flex-wrap:wrap;gap:8px 24px;margin:20px 0 8px}
.pr3w{position:relative}.pr3l{position:absolute;left:12px;top:8px;z-index:1;margin:0!important}[data-sec=dis]{scroll-margin-top:72px}@media(max-width:760px){[data-sec=dis]{scroll-margin-top:112px}}.pr3{width:100%;height:min(62vh,520px);background:var(--soft)}
#prprint{display:none}
@media print{body.prprinting>*:not(#prprint){display:none!important}body.prprinting #prprint{display:block!important;font:10.5pt/1.32 "Golos Text",sans-serif;color:#000;background:#fff}#prprint h1{font-size:15pt;margin:0 0 6pt}#prprint p{margin:3pt 0;text-align:left;hyphens:manual}#prprint li{margin:0 0 6pt;break-inside:avoid}#prprint .prps{display:flex;gap:6mm;margin:3mm 0;break-inside:avoid;align-items:flex-end}#prprint .prpf{flex:none}#prprint .prpf .prs{margin:1mm 0 0}#prprint .prpp{position:relative;flex:none}#prprint .prpp img{display:block;width:100%;height:100%;filter:grayscale(1) contrast(1.1)}#prprint .prn{background:#fff;color:#000;border:1.5pt solid #000;min-width:20px;height:20px;font-size:11px;line-height:17px;padding:0 3px}#prprint .prs{font-size:9pt}#prprint .prk{border-left:0;font-size:10pt;font-weight:500}#prprint .prl{border-bottom:.6pt solid #000;height:7mm;margin:0}@page{size:A4;margin:12mm 14mm}}
@media(prefers-reduced-motion:no-preference){.prlist button{transition:background .12s}}`;
  document.head.appendChild(st);
  const run = () => place();
  new MutationObserver(run).observe(app, { childList: true });
  addEventListener('hashchange', () => { run(); setTimeout(run, 80); });
  window.UPRAKT = { data, strict, judge, sheet: (n, d, key, o) => sheet(n, d, fresh(d), key, o), out, air, FIO, get cur() { return cur; } };
  run();
})();
