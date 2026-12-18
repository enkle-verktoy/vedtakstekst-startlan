# Bygger index.html (Vedtak), dialog.html (Dialog og sms) og Tekstbank_startlan.docx fra kilde/tekstbank.md.
# Kjør: python3 kilde/bygg.py
import json, os, re, sys
from datetime import datetime
from zoneinfo import ZoneInfo

HER = os.path.dirname(os.path.abspath(__file__))
UT = os.path.dirname(HER)
sys.path.insert(0, HER)
import tekstbank as tb

APP = 'https://enkle-verktoy.github.io/vedtakstekst-startlan/'
DIALOG = [
    ('Vurdering av en konkret bolig', ['8.3', '8.4', '8.5', '8.6', '8.7', '8.8', '8.9', '8.10', '8.11', '8.12', '8.13', '8.1', '8.2']),
    ('Boligkjøp og sms', ['11.6', '11.7', '11.8', '11.9', '11.10', '11.11', '11.13', '11.14', '11.12', '11.1', '11.2', '11.3', '11.4', '11.5']),
    ('Under saksbehandling', ['9.1', '9.2', '9.2b', '9.2c', '9.5', '9.6', '9.7']),
    ('Næringsdrivende', ['10.1']),
    ('Notat og klage', ['9.3', '9.4']),
]
FLERVALG = {'8.5', '8.6', '9.2'}  # her kan flere varianter krysses av
VEDTAK_IKKE = {'7.4'}  # moduler uten tekst brukes bare i Pass på

naa = datetime.now(ZoneInfo('Europe/Oslo'))
tittel, blokker = tb.les()
mod = tb.moduler(blokker)
nr2m = {m['nr']: m for m in mod}
ver, dato = tb.versjon(blokker)
for _, liste in DIALOG:
    for n in liste:
        assert n in nr2m, 'Mangler modul ' + n

def les(navn): return open(os.path.join(HER, navn), encoding='utf-8').read()

# ---------- HTML ----------
versjonstekst = f'{tittel}, versjon {ver}, {dato}. Appen sist oppdatert {naa.day}.{naa.month}.{naa.year} kl. {naa:%H.%M}.'
bank = {'tittel': tittel, 'blokker': blokker}
M = {m['nr']: {'nr': m['nr'], 'tittel': m['tittel'], 'pass': m['pass'], 'tekst': m['tekst']}
     for m in mod if re.fullmatch(r'\d+\.\d+', m['nr'])}
# Engelsk: kilde/engelsk.md. en_kilde.json husker hvilken norsk tekst hver oversettelse bygger på.
import hashlib
_, en_blokker = tb.les(os.path.join(HER, 'engelsk.md'))
EN = {m['nr']: m['tekst'] for m in tb.moduler(en_blokker)}
_hp = os.path.join(HER, 'en_kilde.json')
_h = json.load(open(_hp)) if os.path.exists(_hp) else {}
_ok = sys.argv[sys.argv.index('--en-ok') + 1:] if '--en-ok' in sys.argv else []
def engelsk(nr, tekst):
    e = EN.get(nr)
    if not e:
        print('MANGLER ENGELSK:', nr); return None
    if len(e) != len(tekst):
        print('ENGELSK HAR FEIL ANTALL AVSNITT:', nr); return None
    h = hashlib.md5(json.dumps(tekst, ensure_ascii=False).encode()).hexdigest()
    if nr not in _h or nr in _ok or 'alle' in _ok: _h[nr] = h
    ut = h != _h[nr]
    if ut: print('ENGELSK KAN VÆRE UTDATERT:', nr, '(kjør med --en-ok', nr, 'når den er rettet)')
    return {'tekst': e, 'utdatert': ut}

def dtekst(n): return [t for t in nr2m[n]['tekst'] if not t.startswith('*Vedtak:*')]
grupper = [{'navn': navn, 'moduler': [{'nr': n, 'tittel': re.sub(r' \((sms|dialogfelt)[^)]*\)$', '', nr2m[n]['tittel']), 'pass': nr2m[n]['pass'],
            'tekst': dtekst(n), 'fler': n in FLERVALG, 'en': None if n == '9.3' else engelsk(n, dtekst(n))} for n in liste]} for navn, liste in DIALOG]
TITLER = {m['nr']: {'t': re.sub(r' \((sms|dialogfelt)[^)]*\)$', '', m['tittel']), 'x': m['tekst']} for m in mod}
stempel = naa.strftime('%Y%m%d%H%M%S')
oppdater = les('oppdater.html').replace('__STEMPEL__', stempel)
felles = les('felles.js')
stil = les('stil.css')
J = lambda x: json.dumps(x, ensure_ascii=False).replace('</', '<\\/')

def side(mal, **ekstra):
    h = les(mal)
    for k, v in {'__STIL__': stil, '__FELLES__': felles, '__TITLER__': J(TITLER), '__BANK__': J(bank), '__VERSJON__': versjonstekst,
                 '__STEMPEL_ISO__': naa.isoformat(timespec='seconds'), **ekstra}.items():
        h = h.replace(k, v)
    assert '__' not in re.sub(r'<script>[\s\S]*?</script>', '', h).replace('__proto__', ''), 'Plassholder igjen i ' + mal
    return h.replace('</body>', oppdater + '</body>')

open(os.path.join(UT, 'index.html'), 'w', encoding='utf-8').write(side('vedtak_mal.html', __M__=J(M)))
json.dump(_h, open(_hp, 'w'), indent=0, sort_keys=True)
open(os.path.join(UT, 'dialog.html'), 'w', encoding='utf-8').write(side('dialog_mal.html', __GRUPPER__=J(grupper)))

# ---------- Word ----------
import docx
from docx.shared import Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_COLOR_INDEX

BLA, GRA = RGBColor(0x1F, 0x4E, 0x79), RGBColor(0x59, 0x59, 0x59)
d = docx.Document(os.path.join(HER, 'mal.docx'))

def ppr(p, etter=None, keep=False):
    pf = p.paragraph_format
    if etter is not None: pf.space_after = Pt(etter / 20)
    if keep: pf.keep_with_next = True

def run(p, tekst, stor=11, fet=False, kursiv=False, farge=None, gul=False):
    r = p.add_run(tekst)
    r.font.name = 'Calibri'; r.font.size = Pt(stor); r.bold = fet or None; r.italic = kursiv or None
    if farge is not None: r.font.color.rgb = farge
    if gul: r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return r

def lenke(p, tekst, url, stor=11):
    rid = d.part.relate_to(url, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink', is_external=True)
    h = OxmlElement('w:hyperlink'); h.set(qn('r:id'), rid)
    r = OxmlElement('w:r'); rp = OxmlElement('w:rPr')
    st = OxmlElement('w:rStyle'); st.set(qn('w:val'), 'Hyperlink'); rp.append(st)
    for tag, val in (('w:color', '0563C1'), ('w:u', 'single')):
        e = OxmlElement(tag); e.set(qn('w:val'), val); rp.append(e)
    sz = OxmlElement('w:sz'); sz.set(qn('w:val'), str(stor * 2)); rp.append(sz)
    r.append(rp); t = OxmlElement('w:t'); t.text = tekst; t.set(qn('xml:space'), 'preserve'); r.append(t)
    h.append(r); p._p.append(h)

TOKEN = re.compile(r'\[([^\]]+)\]\((https?://[^)\s]+)\)|(?P<url>https?://[^\s\]]+?)(?=[.,;:)]?(?:\s|$|\]))|\*\*(.+?)\*\*|(?<![\w*])\*([^*\s][^*]*?)\*(?![\w*])')
def rik(p, tekst, stor=11, farge=None, merk=True, fet=False, kursiv=False):
    """Skriv tekst med **fet**, *kursiv*, lenker og [gule felt]."""
    pos = 0
    for m in TOKEN.finditer(tekst):
        enkel(p, tekst[pos:m.start()], stor, farge, merk, fet, kursiv)
        if m.group('url'): lenke(p, m.group('url'), m.group('url'), stor)
        elif m.group(2): lenke(p, m.group(1), m.group(2), stor)
        elif m.group(4) is not None: rik(p, m.group(4), stor, BLA if farge == GRA else farge, merk, True, kursiv)
        else: rik(p, m.group(5), stor, farge, merk, fet, True)
        pos = m.end()
    enkel(p, tekst[pos:], stor, farge, merk, fet, kursiv)

def enkel(p, tekst, stor, farge, merk, fet, kursiv):
    if not tekst: return
    if not merk:
        run(p, tekst, stor, fet, kursiv, farge); return
    dybde, buf = 0, ''
    for c in tekst:
        if c == '[':
            if dybde == 0 and buf: run(p, buf, stor, fet, kursiv, farge); buf = ''
            dybde += 1; buf += c
        elif c == ']' and dybde:
            buf += c; dybde -= 1
            if dybde == 0: run(p, buf, stor, fet, kursiv, farge, gul=True); buf = ''
        else: buf += c
    if buf: run(p, buf, stor, fet, kursiv, farge, gul=dybde > 0)

def sitat(tekst):
    p = d.add_paragraph(); ppr(p, 100)
    pPr = p._p.get_or_add_pPr()
    bdr = OxmlElement('w:pBdr'); v = OxmlElement('w:left')
    for k, val in (('w:val', 'single'), ('w:color', '1F4E79'), ('w:sz', '18'), ('w:space', '8')): v.set(qn(k), val)
    bdr.append(v); pPr.append(bdr)
    ind = OxmlElement('w:ind'); ind.set(qn('w:left'), '200'); pPr.append(ind)
    rik(p, tekst)

def merknad(etikett, tekst):
    p = d.add_paragraph(); ppr(p, 60, keep=True)
    if etikett: run(p, etikett + ' ', 9, True, farge=BLA)
    rik(p, tekst, 9, GRA, merk=False)

def li(tekst):
    p = d.add_paragraph(style='List Paragraph'); ppr(p, 60)
    numPr = OxmlElement('w:numPr')
    for tag, val in (('w:ilvl', '0'), ('w:numId', '2')):
        e = OxmlElement(tag); e.set(qn('w:val'), val); numPr.append(e)
    p._p.get_or_add_pPr().append(numPr)
    rik(p, tekst, merk=False)

def tabell(rader):
    n = len(rader[0]); bredde = 9638 // n
    t = d.add_table(rows=0, cols=n)
    tblPr = t._tbl.tblPr
    w = OxmlElement('w:tblW'); w.set(qn('w:w'), '9638'); w.set(qn('w:type'), 'dxa'); tblPr.append(w)
    for i, rad in enumerate(rader):
        celler = t.add_row().cells
        if i == 0:
            trPr = t.rows[0]._tr.get_or_add_trPr()
            for tag in ('w:cantSplit', 'w:tblHeader'): trPr.append(OxmlElement(tag))
        for c, tekst in zip(celler, rad):
            tcPr = c._tc.get_or_add_tcPr()
            cw = OxmlElement('w:tcW'); cw.set(qn('w:w'), str(bredde)); cw.set(qn('w:type'), 'dxa'); tcPr.append(cw)
            b = OxmlElement('w:tcBorders')
            for side in ('top', 'left', 'bottom', 'right'):
                e = OxmlElement('w:' + side)
                for k, val in (('w:val', 'single'), ('w:color', 'BFBFBF'), ('w:sz', '4')): e.set(qn(k), val)
                b.append(e)
            tcPr.append(b)
            if i == 0:
                shd = OxmlElement('w:shd')
                for k, val in (('w:val', 'clear'), ('w:color', 'auto'), ('w:fill', 'EEF3F8')): shd.set(qn(k), val)
                tcPr.append(shd)
            mar = OxmlElement('w:tcMar')
            for side, val in (('top', 60), ('left', 100), ('bottom', 60), ('right', 100)):
                e = OxmlElement('w:' + side); e.set(qn('w:w'), str(val)); e.set(qn('w:type'), 'dxa'); mar.append(e)
            tcPr.append(mar)
            for j, linje in enumerate(tekst.split('\n')):
                p = c.paragraphs[0] if j == 0 else c.add_paragraph()
                ppr(p, 0)
                rik(p, linje, 9.5, merk=False, fet=(i == 0))
    d.add_paragraph()

for sek in d.sections:
    for hf in (sek.header, sek.footer, sek.first_page_header, sek.first_page_footer):
        for hp in hf.paragraphs:
            for r in hp.runs:
                r.text = re.sub(r'Versjon \d+', f'Versjon {ver}', r.text)
d.add_paragraph(tittel, style='Title')
p = d.add_paragraph(); ppr(p, 120)
run(p, f'Boligkontoret, Lørenskog kommune · Versjon {ver}, {dato} · Denne fila lages fra kilden til appen. Endringer gjøres i kilden, ikke her. Appen: ')
lenke(p, 'Vedtakstekst startlån', APP)
for typ, x in blokker:
    if typ == 'h1': d.add_paragraph(x, style='Heading 1')
    elif typ == 'h2': d.add_paragraph(x, style='Heading 2')
    elif typ == 'meta': merknad('', x)
    elif typ == 'pass': merknad('Pass på:', x)
    elif typ == 'sitat': sitat(x)
    elif typ == 'sitatliste':
        for i in x: sitat('• ' + i)
    elif typ == 'li': li(x)
    elif typ == 'tabell': tabell(x)
    else:
        p = d.add_paragraph(); ppr(p, 120); rik(p, x, merk=False)
d.core_properties.title = tittel
d.core_properties.revision = int(ver)
# Norsk som språk i hele dokumentet, så Word ikke stavekontrollerer mot engelsk
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
def _sett_lang(rpr):
    lang = rpr.find(qn('w:lang'))
    if lang is None:
        lang = OxmlElement('w:lang'); rpr.append(lang)
    lang.set(qn('w:val'), 'nb-NO'); lang.set(qn('w:eastAsia'), 'nb-NO'); lang.set(qn('w:bidi'), 'ar-SA')
st = d.styles.element
dd = st.find(qn('w:docDefaults'))
if dd is None:
    dd = OxmlElement('w:docDefaults'); st.insert(0, dd)
rprd = dd.find(qn('w:rPrDefault'))
if rprd is None:
    rprd = OxmlElement('w:rPrDefault'); dd.insert(0, rprd)
rpr = rprd.find(qn('w:rPr'))
if rpr is None:
    rpr = OxmlElement('w:rPr'); rprd.append(rpr)
_sett_lang(rpr)
for s in st.findall(qn('w:style')):
    r = s.find(qn('w:rPr'))
    if r is not None and r.find(qn('w:lang')) is not None:
        _sett_lang(r)
for r in d.element.body.iter(qn('w:rPr')):
    if r.find(qn('w:lang')) is not None:
        _sett_lang(r)
sett = d.settings.element
tfl = sett.find(qn('w:themeFontLang'))
if tfl is None:
    tfl = OxmlElement('w:themeFontLang'); sett.append(tfl)
tfl.set(qn('w:val'), 'nb-NO')
# Spor endringer er slått på i malen; slå det av, så egne endringer ikke blir røde
for e in sett.findall(qn('w:trackRevisions')):
    sett.remove(e)
d.save(os.path.join(UT, 'Tekstbank_startlan.docx'))
print('ok', versjonstekst, len(M), 'vedtaksmoduler,', sum(len(l) for _, l in DIALOG), 'i dialog')
