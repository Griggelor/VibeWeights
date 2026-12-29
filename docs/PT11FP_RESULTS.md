# PT11FP · Wie viel bleibt bei bezahlter Prüfung früher Anker?

[Vorabplan](PT11FP_PLAN.md) · [FN2](PT11FN2_RESULTS.md) · [FO](PT11FO_RESULTS.md) · [Nachrechnung](evidence/pt11/feedback11fk/combine.py) · [Bericht](evidence/pt11/feedback11fk/combine.json)

**Der Treffervorsprung bleibt nur teilweise erhalten.** Bei 144 Bit je Gruppe erzielt die Kombination noch einen zusätzlichen Treffer gegenüber lokalem Unterricht. Bei zwölf Kontakten liegt sie gleichauf. Gegenüber der eingefrorenen FN2-Wahl sinkt die Trefferzahl jeweils um eins. Alle vier Themenfehler und vier falschen Zusagen entfallen. Alle 27 alten Treffer bleiben erhalten. Die Bedingung für den vollständigen Erhalt des Gewinns ist unter beiden Grenzen verfehlt.

## Nachrechnung auf denselben Aufgaben

Die drei Gruppen haben zusammen 108 neue und 45 offene Szenen. „Neu gewonnen“ und „verloren“ beziehen sich auf die neuen Szenen im Vergleich mit lokalem Unterricht ohne Bonus. Die EK-Fehlerkosten zählen ein fehlendes bekanntes Thema einfach, eine falsche Themenwahl fünffach und eine Zusage bei offenem Fall vierfach.

| Grenze und Verfahren | Richtig | Neu gewonnen / verloren | Thema falsch / fehlt | Fehlzusage / offen gelassen | EK-Fehlerkosten |
|---|---:|---:|---:|---:|---:|
| 144 Bit lokal | 36 | 0 / 0 | 4 / 68 | 4 / 41 | 104 |
| FN2 | 38 | 5 / 3 | 4 / 66 | 4 / 41 | 102 |
| FN2 mit gezielter Ankerprüfung im lokalen Zweig | 37 | 9 / 8 | 0 / 71 | 0 / 45 | 71 |
| 12 Kontakte lokal | 38 | 0 / 0 | 4 / 66 | 4 / 41 | 102 |
| FN2 | 39 | 3 / 2 | 4 / 65 | 4 / 41 | 101 |
| FN2 mit gezielter Ankerprüfung im lokalen Zweig | 38 | 7 / 7 | 0 / 70 | 0 / 45 | 70 |

Die Auswahlregel blieb unverändert. **markt** übernimmt den tatsächlich gemessenen selektiven R2-Arm aus FN2 mit 14 bzw. 15 Treffern. Dort wurde keine zusätzliche Ankerfrage untersucht. **atelier** übernimmt den gezielten FO-Arm mit elf Treffern. Er gewinnt zwei Szenen und verliert vier. **hafen** übernimmt denselben Arm mit zwölf Treffern. Dort sind zwei Szenen neu gelöst und eine geht verloren. Gegenüber FN2 summieren sich die beiden lokalen Änderungen auf vier Gewinne und fünf Verluste. Damit erklärt sich der Rückgang um einen Treffer trotz der geringeren Fehlerkosten.

Alle drei Verfahren zahlen unter der ersten Grenze 35 Kontakte mit 326 gesendeten und 101 empfangenen Bit, unter der zweiten 36 Kontakte mit 336 und 104 Bit. Die zwei gezielten Ankerfragen ersetzen reguläre Fragen. FN2 und Kombination enthalten für markt jeweils dieselben 52 geladenen Zeilen mit 113.152 Nutzbytes. Das ist die Zuordnung einer schon gemessenen Auslese. Die Nachrechnung benötigt keinen weiteren Download oder Modelllauf. Die übrigen Kontrollauslesen und vollständigen Dateiprüfungen des ursprünglichen Auftrags sind in FN2 dokumentiert.

## Wie die Verbindung geprüft wurde

Der Prüfer bindet die vollständigen Dateien [native11fn2.json](evidence/pt11/feedback11fk/native11fn2.json) und [anchor11fo.json](evidence/pt11/feedback11fk/anchor11fo.json) an ihre SHA-256-Werte. Für jede der sechs Kombinationen aus Gruppe und Grenze rekonstruiert er aus FO die FN2-Kennungen für das Prüfmaterial, die öffentlichen Aufgaben mit Startbeispielen und vier bezahlten Antworten, die anschließende lokale Fragefolge und die Prüfantworten. Lokale Modellbytes werden über ihre Kennung verglichen. Die lokalen Ausgangswerte stimmen vollständig überein. Das FO-Protokoll belegt die gleichen ersten vier Fragen und Antworten für den Vergleichsarm und den gezielten Ersatz. Die Preise werden getrennt nach gesendeten und empfangenen Bit neu summiert. FN2 protokolliert die lokale Folge nach dem Präfix über Wortkennungen, die Ergebnisse des nativen Arms über Kennungen und Zähler. Eine Rekonstruktion seiner einzelnen Prüfantworten aus diesen Kennungen ist nicht möglich.

Zwei Läufe nach [Sicherung des Plans](https://github.com/Griggelor/VibeWeights/commit/313c60f7) unter Python 3.12.16 mit Standardbibliothek und deaktivierten Assertions dauerten 0,472 und 0,502 Sekunden. Beide Berichte haben 8.889 Byte und SHA-256 `12a33c32edc898bfb2d7f88dbc2355c6e851263864c22f78f538bafdd37e569f`. Elf gezielte Eingriffe nach dem Laden der Quellen scheiterten jeweils an der erwarteten Regel. Dazu gehören eine fremde Gruppe, andere öffentliche Angebote, abweichende Preise, Präfixantworten, Fragefolge, Modell- und Antwortkennungen sowie eine geänderte Auswahl. Sechs weitere Eingriffe in die Ergebnisbilanz wurden erkannt.

```bash
cd docs/evidence/pt11/feedback11fk
for i in 1 2; do
  PYTHONHASHSEED=$i python -O -B -W error combine.py > "fp$i.json"
  cmp "fp$i.json" combine.json
done
python -O -B -W error -c 'import combine,json,pathlib; print(combine.faults(json.loads(pathlib.Path("combine.json").read_bytes())))'
```

Die Zuordnung ist eine nachträgliche Entwicklungsdiagnose auf bekannten Gruppen. Die FN2-Wahl war vor der nativen Auslese fixiert, die Kombination mit FO entstand nach Kenntnis der früheren Ergebnisse. Ein gemeinsamer Lauf, Wechselwirkungen beider Eingriffe innerhalb einer Gruppe, Übertragung auf neue Gruppen und ein Laufzeitvorteil bleiben ungeprüft. Keine Aktivierung.
