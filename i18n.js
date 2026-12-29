// Переключатель языка (выпадающий список).
// Русский текст остаётся исходным; английский подставляется из i18n/en.json по точному совпадению
// строки (текстовые узлы и атрибуты title, aria-label, placeholder, alt) и по нескольким правилам
// для чисел и обозначений самолётов. Выбор языка хранится только в localStorage этого браузера.
(function () {
  var KEY = 'lang';
  var q = /[?&]lang=(en|ru)\b/.exec(location.search);
  if (q) { try { localStorage.setItem(KEY, q[1]); } catch (e) {} }
  var lang = 'ru';
  try { lang = localStorage.getItem(KEY) === 'en' ? 'en' : 'ru'; } catch (e) {}
  window.LANG = lang;
  // словарь ищется рядом с этим файлом: так i18n.js работает и со страниц во вложенных папках (ar/)
  var BASE = (document.currentScript && document.currentScript.src || location.href).replace(/[^\/]*([?#].*)?$/, '');
  var readyR; window.__i18nReady = new Promise(function (r) { readyR = r; });

  // Выпадающий список языков. Готовы русский и английский, остальные помечены «в разработке».
  var LANGS = [['ru', 'RU', 'Русский', 1], ['en', 'EN', 'English', 1], ['tg', 'TG', 'Тоҷикӣ'], ['uz', 'UZ', 'Oʻzbekcha'],
    ['kk', 'KK', 'Қазақша'], ['de', 'DE', 'Deutsch'], ['fr', 'FR', 'Français'], ['es', 'ES', 'Español'], ['zh', 'ZH', '中文']];
  function btns() {
    var bar = document.querySelector('header .bar');
    if (!bar || document.getElementById('lng')) return;
    var w = document.createElement('div');
    w.id = 'lng'; w.className = 'lng';
    w.setAttribute('data-noi18n', '');
    var cur = LANGS.filter(function (x) { return x[0] === lang; })[0];
    var t = document.createElement('button');
    t.type = 'button'; t.className = 'lng-t';
    t.setAttribute('aria-haspopup', 'listbox'); t.setAttribute('aria-expanded', 'false');
    t.setAttribute('aria-label', lang === 'en' ? 'Language: English' : 'Язык: русский');
    t.textContent = cur[1];
    var ul = document.createElement('ul');
    ul.className = 'lng-l'; ul.setAttribute('role', 'listbox'); ul.hidden = true;
    var soon = lang === 'en' ? 'in progress' : 'в разработке';
    LANGS.forEach(function (x) {
      var li = document.createElement('li');
      li.setAttribute('role', 'option'); li.lang = x[0];
      li.setAttribute('aria-selected', String(lang === x[0]));
      if (x[3]) {
        var b = document.createElement('button');
        b.type = 'button'; b.textContent = x[2];
        b.onclick = function () {
          ul.hidden = true; t.setAttribute('aria-expanded', 'false');
          if (lang === x[0]) return;
          try { localStorage.setItem(KEY, x[0]); } catch (e) {}
          var u = location.href.replace(/([?&])lang=(en|ru)&?/, '$1').replace(/[?&]$/, '').replace(/[?&](#|$)/, '$1');
          if (u === location.href) location.reload(); else location.replace(u);
        };
        li.appendChild(b);
      } else {
        li.className = 'off'; li.setAttribute('aria-disabled', 'true');
        li.innerHTML = '<span></span><small></small>';
        li.firstChild.textContent = x[2]; li.lastChild.textContent = soon;
      }
      ul.appendChild(li);
    });
    function close() { ul.hidden = true; t.setAttribute('aria-expanded', 'false'); }
    t.onclick = function (e) { e.stopPropagation(); var o = ul.hidden; ul.hidden = !o; t.setAttribute('aria-expanded', String(o)); };
    document.addEventListener('click', function (e) { if (!w.contains(e.target)) close(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !ul.hidden) { close(); t.focus(); } });
    w.appendChild(t); w.appendChild(ul);
    var s = document.getElementById('sbtn');
    bar.insertBefore(w, s ? s.nextSibling : null);
  }

  if (lang !== 'en') { readyR(); document.addEventListener('DOMContentLoaded', btns); return; }

  document.documentElement.lang = 'en';
  var D = null, CY = /[А-Яа-яЁё]/;
  var ATTR = ['title', 'aria-label', 'placeholder', 'alt'];
  // обозначения самолётов и двигателей: Ил-28 → Il-28, МиГ-15бис → MiG-15bis
  var TL = {'А':'A','Б':'B','В':'V','Г':'G','Д':'D','Е':'E','Ж':'Zh','З':'Z','И':'I','К':'K','Л':'L','М':'M','Н':'N','О':'O','П':'P','Р':'R','С':'S','Т':'T','У':'U','Ф':'F','Х':'Kh','Ц':'Ts','Ч':'Ch','Ш':'Sh','Щ':'Shch','Э':'E','Ю':'Yu','Я':'Ya','а':'a','б':'b','в':'v','г':'g','д':'d','е':'e','ё':'yo','ж':'zh','з':'z','и':'i','й':'y','к':'k','л':'l','м':'m','н':'n','о':'o','п':'p','р':'r','с':'s','т':'t','у':'u','ф':'f','х':'kh','ц':'ts','ч':'ch','ш':'sh','щ':'shch','ъ':'','ы':'y','ь':'','э':'e','ю':'yu','я':'ya','Ё':'Yo','Й':'Y','Ъ':'','Ы':'Y','Ь':''};
  function tr(s) { return s.replace(/[А-Яа-яЁё]/g, function (c) { return TL[c] != null ? TL[c] : c; }); }
  var DES = /(^|[^А-Яа-яЁёA-Za-z])([А-ЯЁ][А-ЯЁа-яё]{0,4}\d*-\d+[А-Яа-яЁё0-9]*(?:[\/-][А-Яа-яЁё0-9]+)*)/g;
  function des(s) { return s.replace(DES, function (m, p, d) { return p + tr(d); }); }
  var UNIT = {'км/ч': 'km/h', 'км': 'km', 'м': 'm', 'мм': 'mm', 'кг': 'kg', 'кгс': 'kgf', 'т': 't', 'л. с.': 'hp', 'э. л. с.': 'ehp', 'м/с': 'm/s', 'м²': 'm²', 'л': 'l', 'ч': 'h', 'мин': 'min', 'шт.': 'pcs', 'кН': 'kN', 'кН·м': 'kN·m', 'см²': 'cm²', 'МПа': 'MPa', 'кВт': 'kW', 'Н': 'N', 'кг/см²': 'kg/cm²', 'см³': 'cm³', 'кгм': 'kg·m', 'кг/м²': 'kg/m²', 'кгс/см²': 'kgf/cm²', 'кгс·см': 'kgf·cm', '°C': '°C', 'м³': 'm³'};
  var MON = {'января': 'January', 'февраля': 'February', 'марта': 'March', 'апреля': 'April', 'мая': 'May', 'июня': 'June', 'июля': 'July', 'августа': 'August', 'сентября': 'September', 'октября': 'October', 'ноября': 'November', 'декабря': 'December'};
  var MON2 = {'январь': 'January', 'февраль': 'February', 'март': 'March', 'апрель': 'April', 'май': 'May', 'июнь': 'June', 'июль': 'July', 'август': 'August', 'сентябрь': 'September', 'октябрь': 'October', 'ноябрь': 'November', 'декабрь': 'December'};
  function num(s) { return s.replace(/(\d)[\u00a0\u202f ](?=\d{3}\b)/g, '$1,'); }
  var RULES = [
    [/^Википедия, «(.+)»( ↗)?$/, 'Wikipedia (in Russian), «$1»$2'],
    [/^([~≈]?[\d\u00a0\u202f ,.–±×()-]+)\s*(км\/ч|км|мм|м\/с|кгс\/см²|кгс·см|°C|м³|кг\/см²|кг\/м²|м²|см²|см³|м|кгм|кгс|кг|кН·м|кН|кВт|МПа|Н|т|э\. л\. с\.|л\. с\.|л|ч|мин|шт\.)$/, function (m, n, u) { return num(n.trim().replace(/(\d),(\d)/g, '$1.$2')) + ' ' + UNIT[u]; }],
    [/^([\d–-]+) чел\.$/, function (m, n) { return n; }],
    [/^(\d{4}) \(РФ\)$/, '$1 (Russia)'], [/^(\d{4}) \(СССР\)$/, '$1 (USSR)'], [/^(\d{4}) \(США\)$/, '$1 (USA)'],
    [/^Показано: (\d+) из (\d+)\.$/, 'Shown: $1 of $2.'],
    [/^ПЛАКАТ (\d+)$/, 'POSTER $1'], [/^Плакат (\d+)$/, 'Poster $1'], [/^плакат (\d+)$/, 'poster $1'],
    [/^(\d+) плакат(?:а|ов)? по теме в классе\.$/, function (m, n) { return n + (n === '1' ? ' poster' : ' posters') + ' on this topic in the classroom.'; }],
    [/^Термины главы \((\d+)\)$/, 'Chapter terms ($1)'],
    [/^(\d+) фото с Викисклада; автор и лицензия каждого указаны под снимком на вкладке$/, '$1 photos from Wikimedia Commons; the author and licence of each are given under the photo on the tab'],
    [/^(\d+) вопрос(?:а|ов)?\. Выберите ответ, и сразу увидите, верно ли\.$/, '$1 questions. Choose an answer to see at once whether it is right.'],
    [/^Вопрос (\d+) из (\d+)$/, 'Question $1 of $2'],
    [/^построено: ([\d\u00a0\u202f ]+)$/, function (m, n) { return 'built: ' + num(n.trim()); }],
    [/^погибли: (\d+)$/, 'killed: $1'], [/^без жертв$/, 'no fatalities'],
    [/^полёт (\d{4})$/, 'first flight $1'],
    [/^(←|→) (.+)$/, function (m, a, b) { return a + ' ' + (T(b) || b); }], [/^(.+) (←|→)$/, function (m, b, a) { return (T(b) || b) + ' ' + a; }],
    [/^Также впервые поднялись в воздух в (\d{4}) году$/, 'Also first flew in $1'],
    [/^источник \[(\d+)\]$/, 'source [$1]'],
    [/^фото экспоната \((\d+)\)$/, 'exhibit photos ($1)'],
    [/^, автор — (.+), лицензия (.+)\. Подробности — на странице файла\.$/, function (m, a, l) { return ', author: ' + tr(a) + ', licence ' + tr(l) + '. Details on the file page.'; }],
    [/^, лицензия (.+)\. Подробности — на странице файла\.$/, function (m, l) { return ', licence ' + tr(l) + '. Details on the file page.'; }],
    [/^(\d{1,2}) (января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря) (\d{4})(?: г\.| года)?$/, function (m, d, mo, y) { return d + ' ' + MON[mo] + ' ' + y; }],
    [/^(января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря) (\d{4})$/, function (m, mo, y) { return MON[mo] + ' ' + y; }],
    [/^(\d{4})-е \((\d+)\)$/, '$1s ($2)'], [/^(\d{4})-е$/, '$1s'],
    [/^(\d{4}): (\d+) первых полётов$/, '$1: $2 first flights'],
    [/^Фото плаката (\d+)$/, 'Poster $1 photo'],
    [/^основан (\d{4})$/, 'founded $1'],
    [/^(Самолёты|Вертолёты|Планёры|Двигатели|Аэростаты|Дирижабли): (\d+)$/, function (m, a, n) { return {'Самолёты': 'Aircraft', 'Вертолёты': 'Helicopters', 'Планёры': 'Gliders', 'Двигатели': 'Engines', 'Аэростаты': 'Balloons', 'Дирижабли': 'Airships'}[a] + ': ' + n; }],
    [/^(\d+) плакат(?:а|ов)?$/, function (m, n) { return n + (n === '1' ? ' poster' : ' posters'); }],
    [/^(\d+) страниц[аы]? ·$/, function (m, n) { return n + (n === '1' ? ' page ·' : ' pages ·'); }],
    [/^Схема (\d+-\d+)$/, 'Diagram $1'], [/^Деталь (\d+)$/, 'Part $1'], [/^3D, вид (\d+)$/, '3D, view $1'],
    [/^Поз\. (\d+): ([^А-Яа-яЁё]+)$/, 'Item $1: $2'], [/^([\d,.]+)% САХ$/, function (m, n) { return n.replace(',', '.') + '% MAC'; }],
    [/^вперёд на ([\d,.]+)%$/, function (m, n) { return 'forward by ' + n.replace(',', '.') + '%'; }], [/^назад на ([\d,.]+)%$/, function (m, n) { return 'aft by ' + n.replace(',', '.') + '%'; }],
    [/^РАЗДЕЛ (\d+)$/, 'SECTION $1'], [/^Ответ: ([А-Д])\.$/, function (m, l) { return 'Answer: ' + ({'А':'A','Б':'B','В':'C','Г':'D','Д':'E'})[l] + '.'; }],
    [/^Отвечено (\d+) из (\d+)$/, 'Answered $1 of $2'],
    [/^(\d+) лист(?:а|ов)?$/, function (m, n) { return n + (n === '1' ? ' sheet' : ' sheets'); }],
    [/^(\d+) схем[аы]?$/, function (m, n) { return n + (n === '1' ? ' diagram' : ' diagrams'); }],
    [/^([\d.,]+) МБ$/, function (m, n) { return n.replace(',', '.') + ' MB'; }],
    [/^(\d+) част(?:ь|и|ей), анимация$/, '$1 parts, animation'],
    [/^([\d\u00a0\u202f ]+) экз\.$/, function (m, n) { return num(n.trim()) + ' built'; }],
    [/^(январь|февраль|март|апрель|май|июнь|июль|август|сентябрь|октябрь|ноябрь|декабрь) (\d{4})$/, function (m, mo, y) { return MON2[mo] + ' ' + y; }],
    [/^(\d{4}): (\d+) \((.+)\)$/, function (m, y, n, x) { var o = x.split(', ').map(function (p) { var q = /^(.+): (\d+)$/.exec(p); var c = q && T(q[1]); return c ? c + ': ' + q[2] : null; }); return o.indexOf(null) < 0 ? y + ': ' + n + ' (' + o.join(', ') + ')' : null; }],
    [/^Найдено: ([\d\u00a0\u202f ]+), показано ([\d\u00a0\u202f ]+)\.$/, function (m, a, b) { return 'Found: ' + num(a) + ', shown: ' + num(b) + '.'; }], [/^Найдено: ([\d\u00a0\u202f ]+)\.$/, function (m, a) { return 'Found: ' + num(a) + '.'; }],
    [/^продукция в каталоге: (\d+)$/, 'products in the catalogue: $1'],
    [/^Ещё в (\d{4}) году$/, 'Also in $1'], [/^Первые полёты (\d{4}) года$/, 'First flights of $1'],
    [/^машин в каталоге: (\d+)$/, 'aircraft in the catalogue: $1'],
    [/^Википедия \(англ\.\), «(.+)»$/, 'Wikipedia (English), "$1"'],
    [/^Все (\d+) в каталоге$/, 'All $1 in the catalogue'],
    [/^Результат: (\d+) из (\d+)\. (.+)$/, function (m, a, b, x) { var y = T(x); return 'Result: ' + a + ' of ' + b + '. ' + (y == null ? x : y); }],
    [/^Самолёт набирает высоту или может выполнять манёвр с перегрузкой ([\d.]+)\.$/, 'The aircraft climbs or can manoeuvre at a load factor of $1.'],
    [/^\(ρ = ([\d.]+) кг\/м³\)\. (.+)$/, function (m, r, x) { var y = T(x); return '(ρ = ' + r + ' kg/m³). ' + (y == null ? x : y); }]
  ];
  // составные строки: перевод частей по словарю
  function TT(x) { var v = T(x); return v == null ? (CY.test(x) ? null : x) : v; }
  function cat() { var a = [].slice.call(arguments); for (var i = 0; i < a.length; i++) if (a[i] == null) return null; return a.join(''); }
  var COMP = [
    [/^Первый полёт (.+)$/, function (m, x) { return cat('First flight of ', TT(x)); }],
    [/^(.+) начал регулярные рейсы$/, function (m, x) { return cat(TT(x), ' entered regular service'); }],
    [/^([^()]+) \((\d+)\)$/, function (m, x, n) { return cat(TT(x), ' (' + n + ')'); }],
    [/^Википедия, «(.+)»$/, function (m, x) { return cat('Wikipedia (Russian), "', TT(x), '"'); }],
    [/^› (.+)$/, function (m, x) { return cat('› ', TT(x)); }],
    [/^(.+) \((БПЛА|БЛА|самолёт|планёр|двигатель|ракетный двигатель|вертолёт|истребитель|бомбардировщик|автожир)\)$/, function (m, x, k) { var y = TT(x); return (y == null ? tr(x) : y) + ' (' + {'БПЛА': 'UAV', 'БЛА': 'UAV', 'самолёт': 'aircraft', 'планёр': 'glider', 'двигатель': 'engine', 'ракетный двигатель': 'rocket engine', 'вертолёт': 'helicopter', 'истребитель': 'fighter', 'бомбардировщик': 'bomber', 'автожир': 'autogyro'}[k] + ')'; }],
    [/^(не выше|до|не более|около|свыше|более) ([\d~≈±].*)$/, function (m, p, x) { return cat({'не выше': 'no higher than ', 'до': 'up to ', 'не более': 'no more than ', 'около': 'about ', 'свыше': 'over ', 'более': 'more than '}[p], TT(x)); }],
    [/^Ещё по теме «(.+)»$/, function (m, x) { return cat('More on "', TT(x), '"'); }],
    [/^□ (.+)$/, function (m, x) { return cat('□ ', TT(x)); }],
    [/^\/ (.+)$/, function (m, x) { return cat('/ ', TT(x)); }],
    [/^(.+) \/ (.+)$/, function (m, a, b) { var x = TT(a), y = TT(b); return x != null && y != null ? x + ' / ' + y : null; }],
    [/^Фото: (.+)$/, function (m, x) { return cat('Photo: ', TT(x)); }],
    [/^(.+): открыть крупно$/, function (m, x) { return cat(TT(x), ': open large'); }],
    [/^Убрать (.+)$/, function (m, x) { return cat('Remove ', TT(x)); }],
    [/^На 3D: (.+)$/, function (m, x) { return cat('In 3D: ', TT(x)); }],
    [/^(\d+)\. (.+)$/, function (m, n, x) { return cat(n + '. ', TT(x)); }],
    [/^(.+): виды сверху, сбоку и спереди$/, function (m, x) { return cat(TT(x), ': top, side and front views'); }],
    [/^3D-модель (.+)$/, function (m, x) { return cat('3D model: ', TT(x)); }],
    [/^(\d+) аннотаци(?:я|и|й)$/, function (m, n) { return n + (n === '1' ? ' annotation' : ' annotations'); }],
    [/^(\d+) из (\d+) · наибольшее значение в строке выделено цветом; это не оценка «лучше или хуже»$/, function (m, a, b) { return a + ' of ' + b + ' · the largest value in each row is highlighted; this is not a "better or worse" rating'; }],
    [/^([^:]+): (.+)$/, function (m, a, b) { var x = TT(a), y = TT(b); return x != null && y != null ? x + ': ' + y : null; }],
    [/^([^,;]+), ([^;]+)$/, function (m, a, b) { var x = TT(a), y = TT(b); return x != null && y != null ? x + ', ' + y : null; }],
    [/^([^;]+); (.+)$/, function (m, a, b) { var x = TT(a), y = TT(b); return x != null && y != null ? x + '; ' + y : null; }],
    [/^(.+) — (.+)$/, function (m, a, b) { var x = TT(a), y = TT(b); return x != null && y != null ? x + ' — ' + y : null; }],
    [/^(.+) · (.+)$/, function (m, a, b) { var x = TT(a), y = TT(b); return x != null && y != null ? x + ' · ' + y : null; }]
  ];
  // подписи к фото: фразы и транслитерация имён
  var CRED = [['общественное достояние', 'public domain'], ['автор не указан', 'author unknown'], ['фотограф не указан', 'photographer unknown'], ['музей', 'museum'], ['и др.', 'et al.']];
  function cred(k) {
    if (!/Wikimedia Commons|russianplanes\.net|airwar\.ru|modelist-konstruktor|aviamuseum|^·/.test(k)) return null;
    var k0 = k.replace(/\s*·$/, ''); if (k0 !== k && D[k0] != null) return D[k0] + ' ·'; // подпись перед ссылкой «источник»
    for (var i = 0; i < CRED.length; i++) k = k.split(CRED[i][0]).join(CRED[i][1]);
    return tr(k).replace(/«|»/g, '"');
  }
  // строки с вычисленными числами (калькуляторы): числа заменяются на {0}, {1}…, шаблон ищется в словаре с префиксом «#»
  var NUMRE = /[−-]?\d+(?:[\u00a0\u202f ]\d{3})*(?:,\d+)?/g;
  function tpl(k) {
    var nums = [], i = 0;
    var key = '#' + k.replace(NUMRE, function (m) { nums.push(m); return '{' + (i++) + '}'; });
    if (!nums.length) return null;
    var v = D[key];
    if (v == null) return null;
    return v.replace(/\{(\d+)\}/g, function (m, j) { var x = nums[+j]; return x == null ? m : x.replace(',', '.').replace(/[\u00a0\u202f ]/g, ',').replace('−', '−');  });
  }
  var depth = 0;
  window.__i18nT = function (x) { return T(x); };
  function T(s) {
    var k = s.replace(/\s+/g, ' ').trim();
    if (/^[±+−-]?\d{1,3}(?:[\u00a0\u202f ]\d{3})*,\d+$/.test(k)) return k.replace(',', '.').replace(/[\u00a0\u202f ]/g, ',');
    if (!k || !CY.test(k)) return null;
    var v = D[k];
    if (v != null) return v;
    for (var i = 0; i < RULES.length; i++) {
      var r = RULES[i];
      if (r[1] != null && r[0].test(k)) return k.replace(r[0], r[1]);
    }
    var d = des(k);
    if (d !== k) { if (!CY.test(d)) return d; var v2 = D[d]; if (v2 != null) return v2; }
    if (depth < 3) {
      depth++;
      try {
        for (var j = 0; j < COMP.length; j++) {
          var c = COMP[j], mm = c[0].exec(k);
          if (mm) { var out = c[1].apply(null, mm); if (out != null && !CY.test(out)) return out; }
        }
      } finally { depth--; }
    }
    var tp = tpl(k);
    if (tp != null) return tp;
    var c2 = cred(k);
    if (c2 != null) return c2;
    return null;
  }
  var DONE = new WeakMap(); // что уже поставлено: не переводить свой же результат ещё раз (иначе бесконечный цикл наблюдателя)
  function node(n) {
    if (DONE.get(n) === n.nodeValue) return;
    var v = T(n.nodeValue);
    if (v != null) {
      var m = /^(\s*)[\s\S]*?(\s*)$/.exec(n.nodeValue), nv = m[1] + v + m[2];
      if (nv !== n.nodeValue) n.nodeValue = nv;
    }
    DONE.set(n, n.nodeValue);
  }
  function el(e) {
    for (var i = 0; i < ATTR.length; i++) {
      var a = e.getAttribute && e.getAttribute(ATTR[i]);
      if (a && CY.test(a)) { var v = T(a); if (v != null && v !== a) e.setAttribute(ATTR[i], v); }
    }
  }
  function skip(p) { return !p || p.closest('script,style,metadata,[data-noi18n],textarea'); }
  function walk(root) {
    if (root.nodeType === 3) { if (!skip(root.parentElement)) node(root); return; }
    if (root.nodeType !== 1 || skip(root)) return;
    el(root);
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT), n;
    while ((n = w.nextNode())) {
      if (n.nodeType === 1) { if (n.hasAttribute('data-noi18n')) continue; el(n); }
      else if (!skip(n.parentElement)) node(n);
    }
  }
  // заметка на страницах, где перевода ещё нет
  var NOTE = 'This page has not been translated yet. The text below is in Russian; the menu and captions are in English.';
  function note() {
    var app = document.getElementById('app'); if (!app) return;
    var old = document.getElementById('i18n-note');
    var txt = (app.innerText || '').replace(/\s+/g, '');
    var cy = (txt.match(/[А-Яа-яЁё]/g) || []).length;
    var need = txt.length > 200 && cy / txt.length > 0.25;
    if (need && !old) {
      var p = document.createElement('p'); p.id = 'i18n-note'; p.className = 'i18n-note'; p.textContent = NOTE;
      p.setAttribute('data-noi18n', '');
      app.insertBefore(p, app.firstChild);
    } else if (!need && old) old.remove();
  }
  var pend = [], tm = 0, nt = 0;
  function flush() {
    tm = 0; var a = pend; pend = [];
    for (var i = 0; i < a.length; i++) { if (a[i].isConnected !== false) walk(a[i]); }
    if (document.title && CY.test(document.title)) { var t = T(document.title); if (t) document.title = t; }
    clearTimeout(nt); nt = setTimeout(note, 400);
  }
  function start() {
    btns();
    walk(document.body);
    note();
    // название вкладки браузера: patches.js ставит его после каждой отрисовки, иногда до загрузки словаря
    var fixTitle = function () {
      var t0 = document.title; if (!t0 || !CY.test(t0)) return;
      var t = T(t0) || t0.split(' — ').map(function (a) { var pm = /^(Poster \d+\. )(.+)$/.exec(a); if (pm) return pm[1] + (T(pm[2]) || pm[2]); return a.split(' · ').map(function (b) { return T(b) || b; }).join(' · '); }).join(' — ');
      if (t && t !== t0) document.title = t;
    };
    fixTitle();
    var tEl = document.querySelector('title');
    if (tEl) new MutationObserver(fixTitle).observe(tEl, {childList: true, characterData: true, subtree: true});
    new MutationObserver(function (ms) {
      for (var i = 0; i < ms.length; i++) {
        var m = ms[i];
        if (m.type === 'characterData') pend.push(m.target);
        else if (m.type === 'attributes') pend.push(m.target);
        else for (var j = 0; j < m.addedNodes.length; j++) pend.push(m.addedNodes[j]);
      }
      flush(); // сразу, до отрисовки: requestAnimationFrame не срабатывает во вкладке в фоне
    }).observe(document.body, {subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ATTR});
  }
  var ready = new Promise(function (r) { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', r); else r(); });
  // пока словарь грузится, прячем страницу, чтобы не мигал русский текст (не дольше 1,5 с)
  var hide = document.createElement('style'); hide.textContent = 'main,header nav{visibility:hidden}';
  document.head.appendChild(hide);
  var unhide = function () { if (hide.parentNode) hide.parentNode.removeChild(hide); };
  setTimeout(unhide, 1500);
  fetch(BASE + 'i18n/en.json').then(function (r) { return r.json(); }).catch(function () { return {}; }).then(function (d) {
    // страница может добавить свои строки: window.I18N_EXTRA = {'русский текст': 'English text'}
    var x = window.I18N_EXTRA || {}; for (var k in x) if (d[k] == null) d[k] = x[k];
    D = d; readyR(); return ready;
  }).then(function () { start(); unhide(); });
})();
