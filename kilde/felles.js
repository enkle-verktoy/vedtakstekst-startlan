// Felles for Vedtak og Dialog og sms. Settes inn av bygg.py.
const $ = id => document.getElementById(id);
const escH = t => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

// [du/dere], [Du/Dere], [deg/dere], [din/deres], [ditt/deres], [dine/deres] og omvendt rekkefølge
const ENTALL = ['du', 'deg', 'din', 'ditt', 'dine'], FLERTALL = ['dere', 'deres'];
function tiltaleValgt() { const v = document.querySelector('input[name=tiltale]:checked'); return v ? v.value : ''; }
function tiltale(t) {
  const valg = tiltaleValgt();
  if (!valg) return t;
  return t.replace(/\[([A-Za-zæøåÆØÅ]+)\/([A-Za-zæøåÆØÅ]+)\]/g, (hel, a, b) => {
    const la = a.toLowerCase(), lb = b.toLowerCase();
    let en, fl;
    if (ENTALL.includes(la) && FLERTALL.includes(lb)) { en = a; fl = b; }
    else if (FLERTALL.includes(la) && ENTALL.includes(lb)) { en = b; fl = a; }
    else return hel;
    let ord = valg === 'du' ? en.toLowerCase() : fl.toLowerCase();
    if (a[0] === a[0].toUpperCase()) ord = ord[0].toUpperCase() + ord.slice(1);
    return ord;
  });
}

// Tekst med **fet**, *kursiv*, [lenke](url) og [gule felt] (også nestet) til HTML
function inline(t, merk = true) {
  let ut = '', i = 0, dybde = 0;
  const lenke = /^\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/;
  while (i < t.length) {
    const rest = t.slice(i);
    let m;
    if ((m = rest.match(lenke))) { ut += `<a href="${escH(m[2])}" target="_blank" rel="noopener">${escH(m[1])}</a>`; i += m[0].length; continue; }
    if ((m = rest.match(/^https?:\/\/[^\s<>\]]+/))) { const u = m[0].replace(/[.,;:)]+$/, ''); ut += `<a href="${escH(u)}" target="_blank" rel="noopener">${escH(u)}</a>`; i += u.length; continue; }
    if (rest.startsWith('**')) { const s = rest.indexOf('**', 2); if (s > 1) { ut += '<b>' + inline(rest.slice(2, s), merk) + '</b>'; i += s + 2; continue; } }
    if (rest[0] === '*' && rest[1] !== ' ') { const s = rest.indexOf('*', 1); if (s > 1) { ut += '<i>' + inline(rest.slice(1, s), merk) + '</i>'; i += s + 1; continue; } }
    const c = t[i];
    if (c === '[' && merk) { if (dybde === 0) ut += '<mark>'; dybde++; ut += '['; i++; continue; }
    if (c === ']' && merk && dybde > 0) { ut += ']'; dybde--; if (dybde === 0) ut += '</mark>'; i++; continue; }
    ut += escH(c); i++;
  }
  if (dybde > 0) ut += '</mark>';
  return ut;
}
// Ett avsnitt til HTML. Linjer som starter med "- " blir punktliste.
function avsnittHtml(a) {
  const l = a.split('\n');
  if (l.every(x => x.startsWith('- '))) return '<ul>' + l.map(x => '<li>' + inline(x.slice(2)) + '</li>').join('') + '</ul>';
  return '<p>' + inline(a) + '</p>';
}
// Ett avsnitt til ren tekst for kopiering. Lenker med tekst blir bare teksten; adresser som står skrevet ut, følger med.
function avsnittTekst(a) {
  return a.replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g, '$1').replace(/\*\*([^*]+)\*\*/g, '$1').replace(/(^|\s)\*([^*\s][^*]*)\*/g, '$1$2');
}
async function kopierTekst(knapp, tekst, html) {
  const navn = knapp.textContent;
  try {
    if (html && window.ClipboardItem) await navigator.clipboard.write([new ClipboardItem({ 'text/html': new Blob([html], { type: 'text/html' }), 'text/plain': new Blob([tekst], { type: 'text/plain' }) })]);
    else await navigator.clipboard.writeText(tekst);
  } catch (e) {
    try { await navigator.clipboard.writeText(tekst); }
    catch (e2) { const t = document.createElement('textarea'); t.value = tekst; document.body.appendChild(t); t.select(); document.execCommand('copy'); t.remove(); }
  }
  knapp.textContent = 'Kopiert'; knapp.classList.add('kopiert');
  setTimeout(() => { knapp.textContent = navn; knapp.classList.remove('kopiert'); }, 1500);
}

// Hele tekstbanken
function visAlle() {
  const el = $('alle'), skjul = el.classList.toggle('skjult');
  $('visalle').textContent = skjul ? 'Vis hele tekstbanken' : 'Skjul hele tekstbanken';
  if (skjul) return;
  let h = '<h2 style="font-size:18px">' + escH(BANK.tittel) + '</h2>', liste = [];
  const tom = () => { if (liste.length) { h += '<ul>' + liste.map(x => '<li>' + inline(x) + '</li>').join('') + '</ul>'; liste = []; } };
  BANK.blokker.forEach(([typ, x]) => {
    if (typ !== 'li') tom();
    if (typ === 'h1') h += '<h2 class="alle-h1">' + escH(x) + '</h2>';
    else if (typ === 'h2') h += '<h3 class="alle-h2">' + escH(x) + '</h3>';
    else if (typ === 'meta') h += '<div class="alle-meta">' + inline(x, false) + '</div>';
    else if (typ === 'pass') h += '<div class="alle-meta"><b>Pass på:</b> ' + inline(x, false) + '</div>';
    else if (typ === 'sitat') h += '<div class="alle-sitat">' + avsnittHtml(x) + '</div>';
    else if (typ === 'sitatliste') h += '<div class="alle-sitat">' + avsnittHtml(x.map(i => '- ' + i).join('\n')) + '</div>';
    else if (typ === 'li') liste.push(x);
    else if (typ === 'tabell') h += '<table class="alle-tabell">' + x.map((r, i) => '<tr>' + r.map(c => (i ? '<td>' : '<th>') + inline(c, false).replace(/\n/g, '<br>') + (i ? '</td>' : '</th>')).join('') + '</tr>').join('') + '</table>';
    else h += '<p>' + inline(x, false) + '</p>';
  });
  tom();
  el.innerHTML = h;
  el.scrollIntoView({ behavior: 'smooth' });
}

// Modulnumre i Pass på får tittel bak seg, så man ser hva de viser til uten å åpne hele tekstbanken.
// Står modulen i lista på siden, krysser et klikk den av. Ellers viser klikket teksten i modulen.
const TITLER = __TITLER__;
const MODREF = /(?<![\w.§\/-]|kap\. |pkt\. |punkt |kr |fvl\. )(\d{1,2}\.\d{1,2}[bc]?)(?![\d%]|\.\d)/g;
function modRef(html, egen, klikkbar = () => false) {
  const sett = new Set([egen]);
  return html.split(/(<a\b[\s\S]*?<\/a>|<[^>]+>)/).map((del, i) => i % 2 ? del : del.replace(MODREF, (hel, nr) => {
    if (!TITLER[nr]) return hel;
    const vis = sett.has(nr) ? '' : ' <span class="modnavn">(' + escH(TITLER[nr].t) + ')</span>';
    sett.add(nr);
    return klikkbar(nr) ? `<button type="button" class="modref" data-velg="${nr}" title="Kryss av for ${nr}">${nr}${vis}</button>`
      : `<button type="button" class="modref" data-vis="${nr}" title="Vis teksten i ${nr}">${nr}${vis}</button>`;
  })).join('');
}
// Vis eller skjul teksten i en modul det vises til
document.addEventListener('click', e => {
  const b = e.target.closest('button[data-vis]'); if (!b) return;
  const nr = b.dataset.vis, rad = b.closest('div'), finnes = rad.querySelector(`.modvis[data-nr="${nr}"]`);
  if (finnes) { finnes.remove(); return; }
  const tekst = TITLER[nr].x.map(x => tiltale(x));
  const boks = document.createElement('div');
  boks.className = 'modvis'; boks.dataset.nr = nr;
  boks.innerHTML = '<b>' + escH(nr + ' ' + TITLER[nr].t) + '</b> <button type="button" class="lys">Kopier</button> <button type="button" class="lys lukk">Lukk</button>'
    + tekst.map(avsnittHtml).join('');
  boks.querySelector('.lukk').addEventListener('click', () => boks.remove());
  boks.querySelector('button:not(.lukk)').addEventListener('click', ev => kopierTekst(ev.target, tekst.map(avsnittTekst).join('\n\n')));
  rad.appendChild(boks);
});
