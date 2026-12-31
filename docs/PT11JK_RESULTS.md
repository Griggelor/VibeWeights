# PT11JK · Geber bei wachsender Erfahrung neu bewerten

[Vorabplan](PT11JK_PLAN.md) · [Akteur](../src/vibeweights/refresh11jk.py) · [Versuch](../scripts/refresh11jk.py) · [Tests](../tests/test_refresh11jk.py) · [Rohdaten](evidence/pt11/transfer11ji/jk.json) · [Auswertung](evidence/pt11/transfer11ji/jk_summary.json)

**Die einfache Verdopplung bleibt der stärkere Ausgangspunkt für weitere Versuche.** Im Hauptvergleich trifft sie 10.603 von 14.336 sauberen Zielen. Die gelernte Regel trifft 10.594, bei laufender Bewertung sind es 10.606. Für dieselben Aufgaben braucht die Verdopplung 32.632 IF-Schritte, die gelernte Regel 33.000 und die laufende Bewertung 79.516. Die gelernte Regel verbessert in keiner der fünf Aufgabenlagen die Treffer gegenüber der Verdopplung in beiden Gruppen nach den vereinbarten Kriterien. Separat bestätigt sich eine exakte Einsparung bei der langen offenen Lücke.

## JK.01–07 · Welches Signal hat der Empfänger gelernt?

Die IS-Quellenbewertung bestimmt die Startzeile der sechs fortlaufend lernenden IF-Stimmen. Bei anderer Startzeile müssen alle bekannten Korrekturen erneut auf diese Zeile angewandt werden. Die beschränkte Variante darf die Bewertung erst ab dem ersten bekannten Ziel und dann frühestens bei doppelter Zahl bekannter Ziele ändern. Beim Wegfall eines Gebers beginnt die Auswahl sofort mit dem verbleibenden Angebot und der dann bekannten Erfahrung neu.

Auf 64 Lernstarts mit neun Eingängen handeln zwei Akteure je 3.584 Mal. Einer aktualisiert nach jedem neuen Ziel, der andere behält die erste Quellenbewertung. Die IF-Korrektur arbeitet in beiden weiter. Der Simulator kennt die Lösungen. Nur die Auskunft zur eigenen Antwort geht zurück. Bei zwei handlungsunabhängigen Möglichkeiten genügt das zur Rekonstruktion des gemeldeten Ziels. Gestörte Meldungen ergeben falsche Lernziele. Fehlende sind unbenutzt. Die sechs Merkmalsgruppen und das Mindestintervall sind vorgegeben. Die Entscheidungen darin stammen aus 3.248 vergleichbaren Rückmeldungen.

| Bekannte Ziele | Geber beim letzten bekannten Ziel | Nur laufend richtig | Nur eingefroren richtig | Gleiche Bilanz | Aktualisierung zulassen |
|---|---|---:|---:|---:|---|
| 1–4 | keiner richtig | 0 | 1 | 101 | nein |
| 1–4 | alle richtig | 4 | 2 | 554 | ja |
| 1–4 | teils richtig | 10 | 10 | 342 | nein |
| ab 5 | keiner richtig | 5 | 0 | 354 | ja |
| ab 5 | alle richtig | 15 | 6 | 1.075 | ja |
| ab 5 | teils richtig | 13 | 7 | 749 | ja |

Nur 73 abweichende Auskünfte tragen zur Entscheidung bei. Das Verfahren vergleicht zwei dauerhafte Strategien. Welchen Nutzen ein einzelner Wechsel genau jetzt mit einer bereits teilweise aktualisierten Zeile hätte, bleibt offen. Der Lernaufwand beträgt zusätzlich 22.737 und 3.248 IF-Schritte sowie 3.504 und 256 Bewertungen. Die gelernte Regel wird vor den übrigen Versuchen eingefroren.

## JK.08–14 · Übertragung auf neue Verläufe

Je Lage zwei Gruppen mit je 32 Starts, 56 Handlungen je Start und Arm. Die ersten vier Lagen wiederholen dieselben Starts. Jeweils zwei von vier Tätigkeiten erhalten einen unpassenden Geber. In der fünften Lage sind beide Geber durchgehend passend, die Starts neu. Neun Eingänge verwenden gleichverteilte Beträge, 23 häufiger kleine Beträge. Die Entzüge erfolgen nach drei Vierteln der regulären Kontakte und zwei weiteren Kontakten nach deren Ende. Die Verzögerung folgt JE. Identische Eingaben je Vergleich, jeder Akteur verwendet eigene Entscheidungen und Folgen.

| Lage | IF | Laufend | Eingefroren | Alle vier | Verdopplung | Mit Konflikt | Gelernt |
|---|---:|---:|---:|---:|---:|---:|---:|
| 9 sofort | 2.810 | 2.845 | 2.814 | 2.831 | 2.847 | 2.839 | 2.842 |
| 23 sofort | 2.605 | 2.659 | 2.650 | 2.657 | 2.654 | 2.652 | 2.655 |
| 23 Entzüge sofort | 2.534 | 2.551 | 2.547 | 2.543 | 2.546 | 2.547 | 2.546 |
| 23 Entzüge verzögert | 2.508 | 2.551 | 2.552 | 2.553 | 2.556 | 2.555 | 2.551 |
| 23 passend, sofort | 2.796 | 2.815 | 2.813 | 2.818 | 2.818 | 2.823 | 2.817 |

IF verwendet GP2. Alle anderen verwenden IS. Alle vier bezeichnet jeweils vier weitere bekannte Ziele. Mit Konflikt verlangt zusätzlich zur Verdopplung gegensätzliche Geberstimmen beim jüngsten bekannten Ziel. Je Lage und Arm 3.584 Gelegenheiten. Für Bestätigung waren jeweils mehr saubere Treffer und mehr gewonnene als verlorene Starts in beiden Gruppen erforderlich.

- Bei neun Eingängen bestätigt sich ein Vorteil gegen IF, die eingefrorene Bewertung und das Viererintervall. Bei 23 Eingängen ohne Entzug gegen IF und die Konfliktregel.
- Bei sofortigem Entzug gewinnt der Kandidat nach beiden Kriterien über beide Gruppen gegen keine Kontrolle. Bei verzögerten Meldungen mit Entzug und beim Folgetest mit passenden Gebern bestätigt sich jeweils nur der Vorteil gegen IF.
- Gegenüber der laufenden Auswahl wechseln im Hauptvergleich 164 Antworten. 76 werden richtig und 88 falsch. Bei abrupter Umkehr ergeben sich 1.218 zu 1.214, bei gestörten Auskünften 1.394 zu 1.403, jeweils von 1.792. Diese Gruppen enthalten auch unveränderte Tätigkeiten derselben Starts. Bei seltenen Tätigkeiten 1.541 zu 1.543 von 2.048. Bei fehlender Auskunft 222 zu 224 von 320. Als richtig gemeldet wurden insgesamt 10.158 zu 10.166 von 14.016.
- Nach dem zweiten Entzug geben alle IS-Varianten dieselben Antworten, davon 648 von 1.024 richtig. Die frühere Erfahrung in Form der gezahlten binären Auskünfte bleibt erhalten. Der Folgetest mit passenden Gebern ändert die Bilanz gegenüber laufender Auswahl um zehn gewonnene und acht verlorene Treffer. Der Unterschied zu den übrigen Versuchen ist wegen verschiedener Starts deskriptiv.

Die gelernte Variante benötigt in allen zehn Einzelgruppen weniger Bewertungen und weniger IF-Schritte als laufendes IS. Im Hauptvergleich 3.964 gegenüber 11.900 Bewertungen, darunter die Initialisierungen. Innerhalb unveränderter Geberlagen 2.151 gegenüber 9.662 tatsächlich geänderte Startzeilen. Geberentzug verwirft den vorherigen Zustand und zählt daher als neue Initialisierung. 92.185 bekannte Korrekturen bei vollständiger Wiederholung je Verfahren. 59.185 davon erspart der gelernte Akteur. Gegenüber der Verdopplung spart er 761 Bewertungen und führt 368 zusätzliche IF-Schritte aus. Die Zähler beziehen sich auf die Anwendung vor den Handlungen. Der abschließende Blick auf die Endzeile und das Lernen des Auslösers sind getrennt.

## JK.15–19 · Die erste Lücke offen lassen

[Lastversuch](../scripts/clock11jk.py) · [Messungen](evidence/pt11/transfer11ji/jk_clock.json) · [Nachrechnung](evidence/pt11/transfer11ji/verify_jk_clock.py)

Der Akteur behält genau einen IF-Zustand und die Ausgabepositionen seiner bereits eingerechneten bekannten Ziele. Bleibt diese Liste ein unveränderter Anfang der aktuell bekannten Ziele und die Basis gleich, darf er nach der Lücke weiterrechnen. Schließt sich die Lücke mit einem neuen Ziel vor schon verrechneten Zielen, beginnt er erneut. Bei endgültigem Ausfall ist keine Einfügung erforderlich. Die Anzahl der IF-Schritte kann dadurch stark sinken. Das Durchsehen der Meldungen und der Aufbau ihrer Listen kosten weiterhin im schlechtesten Fall quadratische Gesamtarbeit. Auch viele frühe Nachlieferungen oder Entzüge können wiederholte Neuaufbauten erzwingen.

Für den Neustart enthält die Sicherung neben dem JE-Protokoll die Regel und die Positionen der zuletzt bewerteten Ziele. Ein lesender Abruf verändert keinen Termin. Wiederherstellung rekonstruiert die Startzeile und baut die IF-Korrektur neu auf. Die gespeicherten bezahlten Handlungen bleiben unverändert. Wie JE setzt dies einen schreibenden Prozess und einen getrennt vertrauenswürdig gehaltenen Prüfwert voraus.

Langer JE-Verlauf, 23 Eingänge, zwei dauerhafte Geber, Umkehr ab Index 80, falsche und ausgefallene Meldungen, erste Meldung sofort oder bis nach der letzten Handlung offen. Jeweils Median in Millisekunden bei 32, 64 und 128 Kontakten sowie Spannweite bei 128. Drei Messungen nach zwölf Aufwärmkontakten, rotierende Reihenfolge, ein Prozess auf geteilter Linux-Umgebung. Einschließlich Entscheidungen, Meldungen, Arbeitszählung und Zeilenprotokoll, ohne Aufbereitung, abschließendes Nachreichen, Sicherung und Speicherinspektion.

| Start und Meldung | Verfahren | Schritte bei 128 | 32 | 64 | 128 | Spanne bei 128 |
|---|---|---:|---:|---:|---:|---:|
| 26912 sofort | Gelernt | 300 | 10,2 | 20,5 | 42,5 | 42,4–85,9 |
| 26912 sofort | Voller Neuaufbau | 7.513 | 54,0 | 354,4 | 1.037,0 | 1.009,1–1.305,7 |
| 26912 Lücke | Gelernt | 236 | 19,9 | 50,9 | 99,1 | 68,5–119,9 |
| 26912 Lücke | Voller Neuaufbau | 7.386 | 80,3 | 336,4 | 1.228,8 | 916,7–1.830,1 |
| 26913 sofort | Gelernt | 267 | 9,2 | 18,3 | 38,5 | 38,0–136,0 |
| 26913 sofort | Voller Neuaufbau | 7.513 | 135,3 | 474,0 | 1.555,6 | 886,8–1.824,1 |
| 26913 Lücke | Gelernt | 266 | 9,0 | 18,2 | 38,7 | 37,9–39,5 |
| 26913 Lücke | Voller Neuaufbau | 7.386 | 43,0 | 161,5 | 609,4 | 603,1–745,4 |

Beim Neuaufbau bleibt die fachliche Wahl des Bewertungstermins identisch. Nur die Wiederverwendung ist abgeschaltet. Die Zähler der Bewertungstermine im Kontrollweg zählen keine technischen Wiederholungen derselben Bewertung. Die Gewichtszeilen, Handlungen und Endgewichte stimmen paarweise überein.

**IF allein trennt den Nutzen des Lückenspeichers vom Lernverfahren.** Bei 128 Kontakten und offener erster Meldung 116 statt 7.386 IF-Schritte mit identischen Gewichten. Die Mediane sinken von 744,3 auf 32,9 ms und von 509,0 auf 24,9 ms. Ohne Lücke liegen beide bei 117 Schritten, die neue Prüfung ist langsamer mit 55,1 gegen 26,0 und 77,3 gegen 49,2 ms. Ein genereller Ersatz von JE ist damit nicht begründet. Der gelernte Akteur hält bei 128 Kontakten etwa 90 kB erreichbare Python-Objekte und benötigt 15.848 bis 15.941 Byte Sicherung. Kein Spitzenwert des Prozesses. Die vollständigen Messreihen einschließlich CPU-Zeit, laufendem IS und Verdopplung stehen im Archiv.

## JK.20–21 · Prüfung und Folgerung

[Unabhängige Nachrechnung](evidence/pt11/transfer11ji/verify_jk.py) · [Gruppenauswertung](evidence/pt11/transfer11ji/report_jk.py)

Im Projektstamm mit Python 3.12.16 und NumPy. Die zusätzlichen Bildtests gehören zur Gegenprüfung von JI und JJ.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=docs/evidence/pt11/transfer11ji
python -B -W error -m unittest test_refresh11jk test_online11je test_live11ix test_source11is test_verify11ji
python -B -O -W error -m unittest test_refresh11jk
PYTHONHASHSEED=46 python -B -W error scripts/refresh11jk.py > jk-first.json
PYTHONHASHSEED=183 python -B -O -W error scripts/refresh11jk.py > jk-second.json
cmp jk-first.json jk-second.json
cmp jk-first.json "$d/jk.json"
python -B -I -S -W error "$d/verify_jk.py"
python -B -I -S -W error "$d/report_jk.py" | cmp - "$d/jk_summary.json"
python -B -W error scripts/clock11jk.py > jk-local-clock.json
python -B -I -S -W error "$d/verify_jk_clock.py"
```

54 Tests in 12,718 s, davon elf neue JK-Tests zusätzlich optimiert in 3,150 s. Alle bestanden, keine übersprungenen Tests. Der getrennte Prozess lädt eine veraltete, noch wirksame Startzeile und eine offene Meldung. Ungültige Zustellungen, manipulierte Belege, ungültige Terminhistorien und wiederholte Eingaben wurden abgewiesen. 24 gezielte Änderungen an Lernbilanz, Entscheidungen, Kosten und Prüfwerten erkannt. Beide Läufe in 68,719 und 76,222 s liefern bytegleich 180.293 Byte mit SHA-256 `b2960581738f4a8fb06afa01f1cbccf81ca008f8d8e849390ec6326ede4de18e`. Die unabhängige Rekonstruktion aus den Starts benötigt 50,963 s für 7.168 Lernhandlungen und 125.440 Prüfhandlungen. Eine weitere Expansion aller Einzelantworten bestätigt Gesamttreffer und Startvergleiche. Lastmessung 40,160 s. Deren Nachrechnung prüft in 7,116 s 72 Verläufe, 216 Zwischenstände und 28 Mutationen. Uhr- und Speicherbeobachtungen werden nur strukturell geprüft. Beide Nachrechner lesen die archivierten Werte.

**Nächster Versuch.** Zwischen der aktuellen, bereits gewählten Zeile und einer sofortigen Neubewertung direkt den Gewinn auf späteren Meldungen lernen. Die einfache Verdopplung und die laufende Auswahl als Kontrollen beibehalten. Für die Technik eine gesonderte schnelle Fortschreibung bei durchgängig pünktlichen Meldungen mit der hier bestätigten Wiederverwendung hinter Lücken kombinieren. Die Starts 26914–26943 bleiben frei. Keine Aktivierung, kein Nachweis auf Windows, Strix Halo, für freie Sprache oder handlungsabhängige Aufgaben.
