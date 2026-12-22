// Библиография самолётов: записывает в aircraft-sources.html меню и прямые ссылки всех самолётов из acfix.js (SITE.acsrc).
// Запуск из корня репозитория: node tools/pages/sources.js
// Тексты записей (пояснение, книги, пометки) правятся в самом aircraft-sources.html, скрипт их не трогает.
const fs = require('fs'), vm = require('vm'), path = require('path');
const root = path.join(__dirname, '../..'), file = path.join(root, 'aircraft-sources.html');
const c = { document: { addEventListener() {} }, addEventListener() {} }; c.window = c; vm.createContext(c);
for (const f of ['data.js', 'revers.js', 'aircraft2.js', 'acfix.js']) vm.runInContext(fs.readFileSync(path.join(root, f), 'utf8'), c, { filename: f });
const esc = s => String(s).replace(/[&<>"]/g, x => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[x]));
const S = c.SITE; let h = fs.readFileSync(file, 'utf8');
const list = a => `<ul class="direct">${S.acsrc[a.slug].map(([o, t, u, w]) => `<li><a rel="noopener noreferrer" target="_blank" href="${esc(u)}">${esc(o)} · ${esc(t)}</a><br>${esc(w)}</li>`).join('')}</ul>`;
const name = a => a.mod && a.mod.startsWith(a.name) ? a.mod.replace(/ \(.*\)$/, '') : a.name;
h = h.replace(/<nav>.*?<\/nav>/s, `<nav>${S.aircraft.map(a => `<a href="#${a.slug}">${esc(a.name)}</a>`).join('')}</nav>`);
for (const a of S.aircraft) {
  const re = new RegExp(`(<article id="${a.slug}">)(.*?)(</article>)`, 's'), m = h.match(re);
  if (m) h = h.replace(re, (_, x, body, z) => {
    body = body.replace(/<ul class="direct">.*?<\/ul>/s, '');
    return x + body.replace(/<\/h2>/, () => '</h2>' + list(a)) + z;
  });
  else h = h.replace('<h2>Площадки для дальнейшего поиска</h2>', () => `<article id="${a.slug}"><h2><a href="./#${a.slug}">${esc(name(a))}</a></h2>${list(a)}</article><h2>Площадки для дальнейшего поиска</h2>`);
}
fs.writeFileSync(file, h);
