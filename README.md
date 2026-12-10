# Vedtakstekst startlån

Verktøy for å sette sammen vedtakstekst og meldinger i startlånsaker, Boligkontoret, Lørenskog kommune.

- `kilde/tekstbank.md` er tekstbanken. Alt annet lages fra den.
- `index.html` (fanen Vedtak), `dialog.html` (fanen Dialog og sms) og `Tekstbank_startlan.docx` (Word-versjonen) bygges med `python3 kilde/bygg.py`.
- Endres noe i `kilde/` på github.com, bygges sidene og Word-fila på nytt av seg selv etter et par minutter.
- Formatet i tekstbanken står øverst i `kilde/tekstbank.py`. Kort: `## 1.2 Tittel` er en modul, `! ` er Pass på, `> ` er tekst som limes inn, `@ ` er linjen om Startskudd og hjemmel.
- Ny versjon: legg en ny rad øverst i endringsloggen nederst i `tekstbank.md`. Versjon og dato hentes derfra.
- Ingen personopplysninger.

## Nytt siden sist

`nytt.txt` styrer meldingen i den gule stripen og listen «Nytt siden sist» nederst på sidene.
Én endring per linje, nyeste øverst, med dato først: `10.12.2026 Kort beskrivelse`. Linjer som begynner med `#`, vises ikke.
