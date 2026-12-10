# Leser kilde/tekstbank.md til blokker og moduler.
#
# Format i tekstbank.md:
#   % Tittel                tittel på dokumentet
#   # Overskrift            ny del (overskrift 1)
#   ## 1.2 Tittel           ny modul (overskrift 2)
#   @ tekst                 blå linje under modulen (Startskudd, hjemmel, brukes ved)
#   ! tekst                 Pass på (intern veiledning)
#   > tekst                 tekst som limes inn. Hver linje er ett avsnitt.
#   > - tekst               punktliste i teksten som limes inn
#   - tekst                 punktliste i vanlig tekst
#   | a | b |               tabell. Første rad er overskrift, raden |---| hoppes over.
#   annen tekst             vanlig avsnitt
#   **fet**, *kursiv*, [Gult felt], [lenketekst](https://...)
import re, os

HER = os.path.dirname(os.path.abspath(__file__))


def les(sti=os.path.join(HER, 'tekstbank.md')):
    blokker, tittel = [], ''
    for linje in open(sti, encoding='utf-8').read().split('\n'):
        l = linje.rstrip()
        if not l.strip():
            continue
        if l.startswith('% '):
            tittel = l[2:].strip()
        elif l.startswith('## '):
            blokker.append(['h2', l[3:].strip()])
        elif l.startswith('# '):
            blokker.append(['h1', l[2:].strip()])
        elif l.startswith('@ '):
            blokker.append(['meta', l[2:].strip()])
        elif l.startswith('! '):
            blokker.append(['pass', l[2:].strip()])
        elif l.startswith('> - '):
            if blokker and blokker[-1][0] == 'sitatliste':
                blokker[-1][1].append(l[4:].strip())
            else:
                blokker.append(['sitatliste', [l[4:].strip()]])
        elif l.startswith('> '):
            blokker.append(['sitat', l[2:].strip()])
        elif l.startswith('- '):
            blokker.append(['li', l[2:].strip()])
        elif l.startswith('|'):
            celler = [c.strip().replace('<br>', '\n') for c in l.strip().strip('|').split('|')]
            if all(re.fullmatch(r'-+', c) for c in celler):
                continue
            if blokker and blokker[-1][0] == 'tabell':
                blokker[-1][1].append(celler)
            else:
                blokker.append(['tabell', [celler]])
        else:
            blokker.append(['p', l.strip()])
    return tittel, blokker


def moduler(blokker):
    """Moduler i rekkefølge: nr, tittel, del, meta, pass, tekst (avsnitt), annet."""
    ut, del_, m = [], '', None
    for typ, x in blokker:
        if typ == 'h1':
            del_, m = x, None
        elif typ == 'h2':
            nr, _, tittel = x.partition(' ')
            m = {'nr': nr, 'tittel': tittel, 'del': del_, 'meta': '', 'pass': '', 'tekst': [], 'annet': []}
            ut.append(m)
        elif m is None:
            continue
        elif typ == 'meta':
            m['meta'] = x
        elif typ == 'pass':
            m['pass'] = x
        elif typ == 'sitat':
            m['tekst'].append(x)
        elif typ == 'sitatliste':
            m['tekst'].append('\n'.join('- ' + i for i in x))
        else:
            m['annet'].append(x)
    return ut


def versjon(blokker):
    """Versjon og dato fra øverste rad i endringsloggen."""
    i = next(i for i, b in enumerate(blokker) if b == ['h1', 'Endringslogg'])
    rad = blokker[i + 1][1][1]
    return rad[0], rad[1]
