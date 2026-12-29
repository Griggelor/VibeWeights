# PT11FU · Was verdrängt eine Ankerprüfung?

[Vorabplan](PT11FU_PLAN.md) · [Entscheidung](../src/vibeweights/transfer11fu.py) · [Lauf](../scripts/transfer11fu.py) · [Tests](../tests/test_transfer11fu.py) · [Zahlen](evidence/pt11/demand11fr/transfer11fu.json) · [Prüfer](evidence/pt11/demand11fr/verify_fu.py)

**Keine der beiden Vorabbedingungen ist erfüllt.** FO senkt die Kosten der Fehlentscheidungen erheblich, verliert aber netto 16 bzw. 14 richtige neue Antworten. Die Vorabwahl erhöht die Fehlerkosten gegenüber FO um 11 bzw. 15. Eine pauschale Prüfung ist zuverlässig, verbraucht jedoch sechs der sieben oder acht verbleibenden Fragen. Keine Empfehlung für einen nativen Lauf.

## Was der Versuch trennt

Der Projektinitiator verlangt erweiterbare, abnehmbare Kompetenzen. ChatGPT hat die künstlichen Wortwelten, die früheren Startbelege, den veränderlichen Unterricht und den Prüfmaßstab entworfen. Die simulierten Antworten bestimmen, was dem EL-Rat nach dem Unterricht als gelernte Zuordnung bleibt. Die Vektoren beeinflussen allein die bezahlten Fragen. Für jedes neue Thema bleibt ein starkes Wort in allen drei alten Beispielen. In zwölf von 24 Gruppen ist eines der drei weiteren, schwächer belegten Wörter mehrdeutig. Insgesamt erscheinen 132 gültige und zwölf schädliche Anker erneut. Die 216 alten Aufgaben haben damit stets eine Absicherung. Der Test betrifft die Themenwahl, keine freie Sprachproduktion.

- Auf 24 früheren Gruppen (113728–113751) entstehen vier Fehlerkosten je Grenze. Die fünf nächsten Gruppen nach Manhattan-Abstand liefern eine durchschnittliche Einsparung gegenüber lokal. Eingaben sind Anteil gescheiterter Präfixfragen, FD-Kandidatenanteil, betroffene Angebote sowie Anteile verdächtiger und konfliktbehafteter Anker. Fehlendes Thema kostet 1, falsches Thema 5 und unzulässige Zusage 4. Bei Gleichstand gilt die Reihenfolge lokal, FO, Teilwerte, beides. Ohne FD-Kandidaten entfällt die Teilwahl.
- Für 113752–113775 entscheidet ein eigener Prozess aus öffentlichen Angeboten, Startbelegen, vier bezahlten Antworten und der verdichteten Historie. Die Entscheidung wird im Unterricht nachgerechnet und zuerst ausgeführt. Danach müssen die entsprechenden Kontrollwege identische Fragen, Antworten, Kosten, Hinweise und Modellbytes liefern. Kein Prüfmaterial im Unterricht. Der getrennte FO-Prozess lädt allein Prüfmaterial und gespeicherte EL-Modelle mit Prüfsummen. Kein externer Dienst, kein nativer Zugriff.
- Wie bei FN repräsentieren 32 künstliche Zahlen pro Wort den Spender. Die Teilauslese umfasst FD-Kandidaten und Anker. Die Vollauslese liest alle Wörter und priorisiert die am Präfix zulässigen Wörter. Die Permutation mit Start 11051 betrifft allein die Teilprioritäten. Sie ändert in 16 Gruppen Werte, bei der Wahl in 13 von 17 abgerufenen Gruppen. Gleiche Werte und kleine Auswahlmengen begrenzen die Aussagekraft.

## 864 neue Themenaufgaben und 360 offene Aufgaben je Grenze

Alle Zahlenpaare bedeuten 144 Bit / zwölf Kontakte pro Gruppe. Die 216 alten Antworten bleiben überall richtig. Gewinne und Verluste zählen einzelne neue Aufgaben relativ zu lokal. Alle Arme verwenden zusammen je Vergleich 282 Kontakte mit 2.604 + 846 Bit bzw. 288 Kontakte mit 2.664 + 864 Bit. In 18 Gruppen sind die Grenzen identisch. Die Zeilen je Arm und Grenze kosten jeweils 64 Nutzbytes pro Zeile. Für die Kontrolle wurden alle Wege tatsächlich ausgeführt, die Zeilen der Wahl sind kein gemessener Zeitvorteil.

| Weg | Richtig | Gewinn / Verlust bei 144 Bit | Gewinn / Verlust bei 12 Kontakten | Falsches Thema | Fehlzusage | EK-Kosten | Zeilen |
|---|---:|---:|---:|---:|---:|---:|---:|
| Lokal | 276 / 278 | 0 / 0 | 0 / 0 | 13 / 13 | 24 / 24 | 736 / 734 | 0 |
| Pauschal | 146 / 146 | 0 / 130 | 0 / 132 | 0 / 0 | 0 / 0 | 718 / 718 | 0 |
| FO | 260 / 264 | 13 / 29 | 15 / 29 | 3 / 3 | 6 / 4 | 640 / 628 | 0 |
| FO ohne positiven Beitrag nach Ablehnung | 261 / 265 | 13 / 28 | 15 / 28 | 3 / 3 | 6 / 4 | 639 / 627 | 0 |
| Teil | 298 / 309 | 44 / 22 | 53 / 22 | 15 / 15 | 24 / 24 | 722 / 711 | 346 |
| Teil vertauscht | 294 / 300 | 45 / 27 | 49 / 30 | 15 / 15 | 24 / 24 | 726 / 720 | 346 |
| FO und Teil | 275 / 285 | 33 / 34 | 41 / 34 | 6 / 6 | 6 / 6 | 637 / 627 | 346 |
| FO und Teil vertauscht | 268 / 274 | 41 / 49 | 45 / 49 | 8 / 8 | 8 / 8 | 660 / 654 | 346 |
| Voll | 298 / 306 | 37 / 15 | 43 / 15 | 13 / 13 | 24 / 24 | 714 / 706 | 2.387 |
| FO und Voll | 277 / 286 | 38 / 37 | 45 / 37 | 3 / 3 | 6 / 4 | 623 / 606 | 2.387 |
| **Vorabwahl** | **261 / 269** | 21 / 36 | 27 / 36 | 6 / 6 | 6 / 6 | **651 / 643** | 264 |
| Wahl mit Vertauschung | 258 / 264 | 28 / 46 | 32 / 46 | 8 / 8 | 8 / 8 | 670 / 664 | 264 |

**Preis der Prüfung.** Pauschal entfallen 146 / 146 reguläre Wortfragen, darunter 102 / 105 mit gültigen Klassenauskünften. FO prüft 25 / 26 Anker und erhält 9 / 10 Ablehnungen. Durch die anschließende Neuordnung entfallen 36 / 37 Fragen, darunter 27 / 28 mit gültigen Klassenauskünften. Eine gültige Auskunft ist noch kein zusätzlicher Prüftreffer. In den zwölf Gruppen ohne schädlichen Anker kostet FO bei beiden Grenzen zehn Prüfungen und zwölf Treffer, ohne einen einzigen zu gewinnen.

**Was nach Ablehnung bleibt.** Entfernt man allein den positiven Längenbeitrag des abgelehnten Ankers bei unveränderter negativer Auskunft, ändert sich auf dem so erreichten Verlauf bei beiden Grenzen in 27 von 47 weiteren Schritten die Rangfolge, achtmal auch die erste Wahl bei identischem Zwischenstand. Über die ganzen Abläufe wechseln 16 Fragepositionen gegenüber FO. Nur 113754 gewinnt einen Treffer. Der Effekt ist real, für eine Änderung des Standards zu klein.

**Gemeinsame Wahl.** Je einmal lokal, sechsmal FO, zweimal Teil und 15-mal beides. Tatsächlich werden bei elf der 15 kombinierten Wahlen Anker geprüft. Bei 113766 prognostiziert die Wahl 3,8 / 3,6 Punkte Einsparung. Die tatsächlichen Kosten gegenüber lokal steigen um 10 / 19. Mit Hinweisen bleibt die Prüfung ganz aus. [FV](PT11FV_PLAN.md) prüft, wie stark die Entscheidung von der Qualität der Ankervektoren abhängt.

## Nachbau

Mit den [Umgebungsvariablen der Vorgängerrunde](COURSE11FK.md) unter Linux. Der erste Gesamtlauf dauerte 15,437 s. Nach dem zusätzlichen direkten Durchlauf der vorab gewählten Handlung dauerte die Wiederholung mit PYTHONHASHSEED 801 und 702 jeweils 15,639 und 14,723 s. Alle drei Ausgaben sind bytegleich, 45.058 Byte, SHA-256 `7acc5237afc3bb14d69cdc584ff1dc0d8ad470fa15a199a3c265fa7c542b66e1`. Die Tests liefen ohne Fehler, Warnungen oder Auslassungen (15 in 3,944 s). Der Prüfer berechnet aus den aufgezeichneten Einzelzahlen Auswahl, Preise und Bilanzen erneut und erkennt 20 Eingriffe nach dem Einlesen. Vektoren, Antworten und Fragefolgen prüft der Hauptlauf.

```bash
python -B -W error scripts/transfer11fu.py > fu.json
cmp fu.json docs/evidence/pt11/demand11fr/transfer11fu.json
python -O -B -W error docs/evidence/pt11/demand11fr/verify_fu.py
python -B -W error -m unittest test_transfer11fu test_anchor11fo test_value11fn
```
