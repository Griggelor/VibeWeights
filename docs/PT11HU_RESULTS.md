# PT11HU · Nur doppelte Teilbeiträge entfernen

[Vorabplan ab 1e6c32ae](PT11HU_PLAN.md) · [Gewichte und Herkunft](../src/vibeweights/lineage11hu.py) · [Versuch](../scripts/lineage11hu.py) · [Tests](../tests/test_lineage11hu.py) · [Messung](evidence/pt11/choice11ht/hu.json) · [Unabhängige Nachrechnung](evidence/pt11/choice11ht/verify_hu.py)

**Das getrennte Entfernen verbessert alle vier Vergleiche mit dem Verwerfen ganzer Zeilen. Das Ziel gegen alle Kontrollen bleibt offen.** Am Anfang gewinnt die ungefilterte Mischung. Nach dem Wechsel ist die unmittelbare Nutzung aller sechs Einzelbeiträge stärker. Für eine allgemeine Bevorzugung der Zwischenstufen reicht der Versuch nicht aus.

## Vollständige Dreieraufträge und Erhalt eigener Fähigkeiten

Je Periode 96 Starts von 29200 bis 29295 mit je 24 Einzelaufgaben und 24 Dreieraufträgen. Alle drei Teile müssen gelingen. Je Spalte höchstens 2.304 Treffer, auf den drei unveränderten Tätigkeiten höchstens 1.728. Die beiden Perioden haben getrennte Prüfaufgaben. Innerhalb einer Periode sind die Vergleiche gepaart.

| Weg | Dreier zuerst | Dreier nach Wechsel | Einzeln zuerst | Einzeln danach | Davon unverändert danach |
|---|---:|---:|---:|---:|---:|
| Nur eigene Lehre | 936 | 782 | 1.723 | 1.613 | 1.352 |
| Vier Ursprünge direkt | 1.439 | 1.137 | 1.946 | 1.839 | 1.489 |
| Sechs Einzelbeiträge direkt | 1.433 | **1.203** | 1.960 | 1.873 | 1.538 |
| Beide Zwischenstufen ungefiltert | **1.448** | 1.156 | 1.973 | 1.854 | 1.523 |
| Ganze Zeile verwerfen, X zuerst | 1.405 | 1.127 | 1.938 | 1.837 | 1.516 |
| Ganze Zeile verwerfen, Y zuerst | 1.354 | 1.099 | 1.942 | 1.809 | 1.481 |
| Nur doppelte Teile, X zuerst | 1.429 | 1.173 | 1.940 | 1.832 | 1.506 |
| Nur doppelte Teile, Y zuerst | 1.411 | 1.141 | 1.949 | 1.851 | 1.523 |

Gegen Verwerfen gewinnt die selektive Regel zuerst 24 und 57 Dreier, später 46 und 42. Jeweils 42 zu 28, 40 zu 31, 40 zu 23 und 41 zu 30 Startsiege und Niederlagen. Gegen Doppelzählung nach dem Wechsel gewinnt X zuerst 131 zuvor verfehlte Dreier, verliert 114 vorher richtige und erreicht 34 zu 28 Starts. Y zuerst verliert netto 15 bei 26 zu 36 Starts. Gegen sechs direkte Beiträge fehlen nach dem Wechsel 30 und 62 Dreier. Das vorab geforderte doppelte Kriterium aus mehr Treffern und mehr Startsiegen als Niederlagen gegen jede Kontrolle scheitert in allen vier Fällen. Keine nachträgliche Auswahl der besseren Reihenfolge.

## Was tatsächlich weitergegeben wird

Der Host kauft wie in [HQ](PT11HA_RESULTS.md) je Periode von vier Linien je vier Gewichtszeilen nach sechs Messfragen pro Linie. Jede Linie lernt zuvor aus 96 Beobachtungen. Ein Wechsel ändert die Achsen und Zuständigkeiten der Linien und kehrt eine der vier Zielregeln um. Die Linien behalten ein Viertel ihres bisherigen Beitrags. Das eigene Vorwissen des Empfängers umfasst insgesamt 14 Beobachtungen. Pro Periode kommen 16 eigene Lektionen und 16 zur Fortbildung hinzu. Die beiden Zwischenstufen erhalten zusätzlich je 24 separate Lektionen pro Periode. Die Kontrollen nutzen jeweils dieselben eigenen Beobachtungen des Empfängers. Eingesparte Käufe oder Zwischenlektionen werden nicht für weiteren Unterricht ausgegeben. Die sechs direkten Beiträge umfassen die vier Ursprünge und die beiden lokalen Zwischenzeilen ohne Importe.

X kann A, B, C verwenden und Y kann B, C, D verwenden. Je Tätigkeit gilt die Mehrheit auf den aktuellen eigenen Lektionen. Der Host berechnet aus akzeptierten Gewichten und der jeweiligen lokalen Zeile einen GP2-Kopf. Erst wenn der Empfänger die angebotene Zeile akzeptiert, werden die verwendeten Ursprünge für diese Tätigkeit als belegt markiert. Die zweite Zwischenstufe berechnet ihre Zeile aus den restlichen Beiträgen erneut. Das ist bei GP2 wesentlich, weil sich auch die gegenseitige Übereinstimmung der verbleibenden Zeilen ändert. Eine abgewiesene erste Zeile blockiert keine Quelle. Die ungefilterte Kontrolle durchläuft dieselben Mehrheitsprüfungen und ignoriert allein die gemeinsame Herkunft.

| Periode und Reihenfolge | Zeilen mit Überlappung | Entfernte Teilbeiträge | Rest angenommen | Tätigkeiten mit mehreren Ursprüngen |
|---|---:|---:|---:|---:|
| Zuerst XY | 272 | 364 | 214 | 360 |
| Zuerst YX | 271 | 360 | 231 | 358 |
| Wechsel XY | 260 | 349 | 199 | 344 |
| Wechsel YX | 255 | 342 | 211 | 339 |

Je 384 Tätigkeiten. Nach dem Wechsel ändern sich die tatsächlichen Zuordnungen einschließlich Zwischenstufe bei 371 und 366 davon. Der Verwaltungsstand enthält je Ursprung nur einen Satz ausgerichteter Gewichte sowie eigene Gewichte, Zähler und aktuelle Lektionen der drei Lernenden. Seine kompakte JSON-Darstellung belegt 4.424 bis 4.616 Byte, der selektive Anwendungskopf höchstens 455 Byte. Gemessen wurden die Nutzdaten. Kosten von Interpreter, Prüfhistorie und Rechenzeit kommen hinzu. Die Zahl der gespeicherten Unterrichtsbeispiele bleibt bei gleich großer aktueller Lektionenzahl konstant. Nur der Host muss die Herkunft kennen. Ein allein exportierter Kopf erlaubt keinen späteren gezielten Entzug.

## Entzug und Gegenproben

Je Start, Periode, Reihenfolge und Quelle A bis D, X oder Y wurde ein Entzug einzeln überprüft. Alle 2.304 Köpfe stimmten mit einem Neuaufbau ohne den jeweiligen Kauf oder die jeweilige Zwischenstufe überein. 2.296 davon änderten ihre Gewichte gegenüber dem Stand vor Entzug. Die frühere Eigenlehre blieb erhalten. Ein separater Python-Prozess mit allein dem GM-Anwendungsmodul reproduzierte die Antworten vor und nach Entzug. Der unabhängige Prüfer baut alle Gewichte unmittelbar aus den Startwerten mit bekannten Zielrichtungen und gemeinsamer Achsenordnung auf. Er lässt entzogene Ursprünge bereits vor der Auswahl weg. Er vergleicht auch die Antwortprüfsummen beider Prozessläufe. Er prüft die Sollwerte der Anwendung, die tatsächlichen Sensormessungen prüft der Hauptlauf.

In der Entwicklung wurde die mehrdeutige Kennung `AB` als Teilzeichenfolge von `ABCD` irrtümlich zugelassen. Die Prüfung erwartet jetzt eine einzelne bekannte Identität. Der Gegenfall und weitere ungültige Zuordnungen sind in der Testsuite enthalten. Ein erster Test erwartete bei doppelter Herkunft die falsche Ausnahmeklasse. Die Nachrechnung wies einzeln manipulierte Angaben zu Überlappung, Zuordnung, Entzug und Prüftreffern zurück.

## Nachbau

Aus dem Repository mit Python 3.12.16 und NumPy 2.3.5. Das Skript schreibt die vollständigen Messdaten auf die Standardausgabe.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1
p=docs/evidence/pt11/choice11ht
python -B -W error -m unittest test_lineage11hu
python -B -O -W error -m unittest test_lineage11hu
python -B -W error scripts/lineage11hu.py | cmp - "$p/hu.json"
python -B -I -S -W error "$p/verify_hu.py"
python -B -I -S -O -W error "$p/verify_hu.py"
```

Sieben Tests regulär und mit Optimierung bestanden in 0,250 und 0,311 Sekunden. Messlauf 22,024 Sekunden. Optimierte Wiederholung nach Härtung mit geändertem Hash-Start in 22,614 Sekunden bytegleich. Unabhängige Nachrechnung in 5,429 und 5,230 Sekunden bestanden. Keine Auslassungen, Warnungen oder Abbrüche in diesen Läufen.

Der Projektinitiator gibt die selektive Übernahme und den Erhalt eigener Fähigkeiten als Ziel vor. ChatGPT hat den festen Graphen, die Vergleichswege und die Entzugsprüfung entworfen. Die Lernenden erwerben die Gewichte und bestimmen die unterstützten Zeilen anhand ihrer Beobachtungen. Die GP2-Koeffizienten waren eingefroren. Die Reihenfolge und die korrekte Kennzeichnung jedes Ursprungs sind vorgegeben. Verwandte Linien mit verschiedenen Namen bleiben unterscheidbare Quellen. Als Nächstes lohnt ein Vergleich mit einer aus eigenen Folgen gelernten Auswahl zwischen direkten und verdichteten Beiträgen bei gleichen Gesamtkosten. Keine Änderung an Weltbildkern oder aktiver Population.
