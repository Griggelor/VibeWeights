# PT11FA und FA2 · Wann lohnt sich die Prüfung einer Beanstandung?

[Plan FA](PT11FA_PLAN.md) · [Plan FA2](PT11FA2_PLAN.md) · [Bewertung](../src/vibeweights/assess11fa.py) · [Unsicherheit](../src/vibeweights/confidence11fa2.py) · [Messung FA](../scripts/assess11fa.py) · [Messung FA2](../scripts/confidence11fa2.py) · [Archiv](evidence/pt11/assessment11fa/index.json)

**Ergebnis.** FA gewinnt mit 201,73 Punkten je 640 Nutzungen im Mittel gegen alle drei vorab festgelegten Kontrollen. In FA2 erreicht die Neuverteilung des Budgets 224,32 gegenüber 218,43 bei der einfachen unabhängigen Prüfung. Sie lässt dabei 463 zusätzliche falsche Nutzungen zu. Bei zwei schwachen Lehrern liegt sie zurück. Der Abschlag für Unsicherheit erfüllt sein Ziel nicht. Die nachträglich geprüfte Sparvariante vermeidet 133 Kontakte bei exakt denselben Modellständen wie FA. Sie dient als Ausgangspunkt für [FE](PT11FE_RESULTS.md). Keine allgemeine Freigabe und keine Änderung von Population oder Weltbildkern.

## Was der Lernende entscheiden konnte

Der Auftrag knüpft an [EZ](PT11EZ_RESULTS.md) an. Statt einer festen Frist soll der Lernende entscheiden, wann sich eine Rückfrage lohnt. Die KI-Versuchsleitung legte die folgenden simulierten Bedingungen, Merkmale, Preise und Kontrollen fest. Der Lernende schätzte aus früheren Ergebnissen den Wert jeder Handlung und verteilte sein Budget.

- **Fälle.** Je Start vier Unterrichtsverläufe aus [EV3](PT11EV_RESULTS.md) mit gemeinsamer Qualitätsschätzung. Die stärkere Quelle bleibt gleich, die Quellen tauschen ihre Qualität oder beide werden gut bzw. schlecht. Nur zuvor genutzte gelernte Zuordnungen können eine Meldung erhalten. Falsche Antworten werden mit 90 % Wahrscheinlichkeit beanstandet, richtige mit 19 %. Das Alter liegt zwischen null und sieben Runden, die Bearbeitungsdauer zwischen einer und sieben. Bei Fälligkeit fehlen 17 % der Urteile.
- **Vier spätere Profile.** Regulär sind 4 % der fälligen abgegebenen Urteile falsch, beim gestörten Urteil 35 %. Im Herkunftsversuch stammen Meldung und Prüfer immer aus derselben Quelle, sonst in 15 % der Fälle. Beim Bedeutungswechsel wechselt jede Sollrolle mit Wahrscheinlichkeit 1/6. Meldungen können noch offen, bestätigt, unbeantwortet oder bereits zurückgenommen sein. Nach einer Rücknahme bleibt die alte Antwort verbindlich.
- **Handlungen.** Weiterverwenden und Zurückstellen sind kostenlos. Eine Prüfung kostet eine Einheit und darf nur die alte Antwort bestätigen oder aussetzen. Die unabhängige Prüfung irrt mit 5,5 % Wahrscheinlichkeit. Bei gleicher Herkunft kann der Prüfer die negative Meldung nur wiederholen. Zweitunterricht kostet zwei Einheiten und liefert die tatsächliche Auskunft des anderen Lehrers. Dessen Fehlerwahrscheinlichkeit beträgt je nach Qualität 1/32 oder 3/8. Bei beiden Kontaktarten bleiben 12 % der Anfragen ohne Antwort. Auch dann fällt der Preis an und die Antwort bleibt offen. Höchstpreis aller Kontakte je Kopie zusammen ist sechs.
- **Kalibrierung.** Starts 216–239, vier Lehrverläufe je Start, je ein rotierendes späteres Profil. Zufällige Erkundung mit demselben Budget. Aus 96 Verläufen stammen 694 Fälle mit Weiternutzung, 220 Prüfungen und 177 Zweitunterrichte. Aufwand 574 Einheiten, 50 Kontakte ohne Antwort. Die drei getrennten linearen Schätzungen mit Ridge-Regularisierung verwenden jeweils nur den tatsächlich beobachteten Ertrag. Der Wert der Enthaltung ist null. FA2 verwendet dieselben Beobachtungen.
- **Auswahl.** Alter, bisherige Nutzung, gemeinsamer Ursprung, früheres Urteil, Bearbeitungsstand und beide geschätzten Quellenwerte gehen in die Schätzung ein. Der Kopf erhält weder Sollantwort noch spätere Nutzung oder Profilnamen. Die Planung maximiert die Summe aus bisheriger Nutzung mal geschätztem Wert je Fall unter dem gemeinsamen Budget. Bei gleichem Wert gewinnt der günstigere Plan. Die Originalkopie bleibt erhalten.

## Auswertung und Preise

FA verwendet die Starts 240–255, FA2 die Starts 256–271. Je Versuch entstehen aus 16 Starts und vier Lehrverläufen 64 Ausgangskopien. Jede wird unter vier späteren Profilen geprüft. Alle Varianten eines Falls erhalten bei gleicher Frage dieselbe Antwort. Die spätere Nutzung wird für 20 Unterrichtsrunden mit je 32 Abrufen separat gezogen. Die 256 Kopien je Variante teilen sich Vorgeschichten. Die Zahl der unabhängigen Startkennungen ist 16.

**Netto = (richtige Nutzungen − 4 × falsche Nutzungen) / 256.** Offene Antworten zählen null. Die Preise begrenzen die Auswahl und werden separat ausgewiesen. Alle anderen Spalten sind Summen über 256 Kopien mit insgesamt 163.840 Nutzungen je Variante. „Abhängig“ ist die Teilmenge der Prüfungen mit gemeinsamer Herkunft. „Leer“ zählt unbeantwortete bezahlte Kontakte.

### [FA · Erste Messung](evidence/pt11/assessment11fa/assess11fa.json)

| Wahl | Netto | Richtig | Falsch | Offen | Prüfungen | Abhängig | Zweitunterricht | Leer | Kosten |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Unverändert | 28,30 | 64.134 | 14.222 | 85.484 | 0 | 0 | 0 | 0 | 0 |
| Zurückstellen | 186,83 | 57.813 | 2.496 | 103.531 | 0 | 0 | 0 | 0 | 0 |
| Ab Alter drei zurückstellen | 129,74 | 61.558 | 7.086 | 95.196 | 0 | 0 | 0 | 0 | 0 |
| Gelernt, Budget null | 187,34 | 59.002 | 2.761 | 102.077 | 0 | 0 | 0 | 0 | 0 |
| Zufall | 190,61 | 60.485 | 2.922 | 100.433 | 533 | 158 | 494 | 125 | 1.521 |
| Häufigkeit | 193,81 | 60.504 | 2.722 | 100.614 | 1.510 | 497 | 0 | 224 | 1.510 |
| Gelernt, Budget sechs | 201,73 | 63.651 | 3.002 | 97.187 | 799 | 97 | 335 | 167 | 1.469 |

Zufall verteilt Prüfungen und Zweitunterricht in zufälliger Reihenfolge. Häufigkeit prüft die am häufigsten genutzten beanstandeten Zuordnungen zuerst. Beide stellen die übrigen noch beanstandeten Fälle zurück. Gegen Häufigkeit gewinnt FA 3.147 richtige Nutzungen hinzu, erzeugt aber 280 zusätzliche Fehler. Das ergibt (3.147 − 4 × 280) / 256 = 7,92 Punkte Vorsprung.

### [FA2 · Stärkere Kontrolle und Unsicherheit](evidence/pt11/assessment11fa/confidence11fa2.json)

Die stärkere Kontrolle prüft nach Häufigkeit ausschließlich bei unabhängiger Herkunft. Die gelernte Neuverteilung setzt den Wert einer abhängigen Prüfung vor der Planung auf null. Der frei werdende Betrag darf andere Kontakte finanzieren. Für den Unsicherheitsabschlag entfällt bei 24 erneuten Schätzungen jeweils ein kompletter Kalibrierstart mit allen vier Lehrverläufen. Vom geschätzten Wert jeder erlernten Handlung wird ein Jackknife-Standardfehler abgezogen. Dafür entstehen keine neuen Lehrkontakte.

| Wahl | Netto | Richtig | Falsch | Offen | Prüfungen | Abhängig | Zweitunterricht | Leer | Kosten |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Häufigkeit | 217,93 | 65.685 | 2.474 | 95.681 | 1.521 | 506 | 0 | 233 | 1.521 |
| Nur unabhängig | 218,43 | 65.815 | 2.474 | 95.551 | 1.125 | 0 | 0 | 168 | 1.125 |
| FA unverändert | 225,25 | 69.001 | 2.834 | 92.005 | 856 | 133 | 310 | 173 | 1.476 |
| Neuverteilung | 224,32 | 69.173 | 2.937 | 91.730 | 727 | 0 | 343 | 164 | 1.413 |
| Mit Abschlag | 221,63 | 67.400 | 2.666 | 93.774 | 849 | 0 | 145 | 148 | 1.139 |
| Sparen, nachträglich | 225,25 | 69.001 | 2.834 | 92.005 | 723 | 0 | 310 | 155 | 1.343 |

Die Neuverteilung übertrifft die stärkere Kontrolle um 5,88 Punkte. Gegenüber FA selbst verändert sie 25 von 256 Modellständen und verliert im Mittel 0,94 Punkte. Der Abschlag senkt die Fehlerzahl gegenüber Neuverteilung um 271, verliert aber 1.773 richtige Nutzungen und damit 2,69 Punkte. Vorab verlangt waren höherer Nettowert und höchstens gleich viele Fehler.

**Nachträgliche Kontrolle.** Erst nach der Messung mit fünf Varianten wurde `conserve` ergänzt. Es ersetzt im bereits gewählten FA-Plan nur abhängige Prüfungen durch kostenlose Zurückstellung. Sowohl Widerspruch als auch fehlende Antwort hätten ohnehin zur Enthaltung geführt. Alle 256 Modellkennungen blieben identisch, 133 von 1.476 Einheiten entfielen. Entfernt man `conserve` aus den Einzelzeilen und dem Gesamtmittel, ergibt die kanonische JSON-Datei mit Zeilenumbruch wieder die ursprüngliche SHA-256 `1dc7895954833252f97cbc9c5f6e65d3df525e075c0575a4ebc94d8a910fd32c`. Der Vorteil setzt den simulierten Prüfvertrag voraus.

## Gepaarte Vergleiche und Teilgruppen

Je Start wird über die 16 Kombinationen aus Unterricht und späterem Profil gemittelt. Die Differenz gilt jeweils für die zuerst genannte Wahl gegenüber der zweiten. Die Versuche haben unterschiedliche Starts. Ein Vergleich der Gesamtmittel zwischen FA und FA2 misst daher keinen Lernfortschritt.

| Vergleich | Mittel | Median | Minimum bis Maximum | Siege / Gleichstand / Niederlagen |
|---|---:|---:|---:|---:|
| FA gegen Budget null | +14,39 | +13,72 | −0,56 bis +34,81 | 15 / 0 / 1 |
| FA gegen Zufall | +11,12 | +11,22 | −26,50 bis +47,13 | 12 / 0 / 4 |
| FA gegen Häufigkeit | +7,92 | +10,41 | −37,06 bis +25,13 | 14 / 0 / 2 |
| FA2 Neuverteilung gegen nur unabhängig | +5,88 | +8,19 | −22,38 bis +21,31 | 13 / 0 / 3 |
| FA2 Neuverteilung gegen FA | −0,94 | 0,00 | −10,88 bis +3,94 | 4 / 6 / 6 |
| FA2 Neuverteilung gegen Abschlag | +2,69 | +3,56 | −8,75 bis +13,75 | 11 / 0 / 5 |

Mittlerer Nettowert je Teilgruppe mit 64 Kopien. Die ersten vier Zeilen zerlegen nach späterem Profil, die letzten vier dieselben Daten nach Unterricht. Die Sparvariante entspricht in jeder Zeile FA auf den FA2-Starts.

| Bedingung | FA Häufigkeit | FA gelernt | FA2 nur unabhängig | FA2 mit FA | FA2 Neuverteilung | FA2 mit Abschlag |
|---|---:|---:|---:|---:|---:|---:|
| Regulär | 216,56 | 223,69 | 240,27 | 246,31 | 245,03 | 242,63 |
| Gestörtes Urteil | 196,47 | 201,75 | 214,72 | 220,30 | 219,02 | 214,97 |
| Gemeinsame Herkunft | 206,41 | 222,11 | 223,97 | 243,03 | 241,84 | 238,08 |
| Bedeutungswechsel | 155,81 | 159,38 | 194,78 | 191,38 | 191,38 | 190,83 |
| Stabil | 212,58 | 221,78 | 221,05 | 234,45 | 232,97 | 228,17 |
| Tausch | 184,83 | 203,25 | 220,83 | 228,97 | 229,27 | 220,05 |
| Beide gut | 254,13 | 262,31 | 283,73 | 292,89 | 293,94 | 287,69 |
| Beide schlecht | 123,72 | 119,58 | 148,13 | 144,70 | 141,09 | 150,59 |

Der größte Vorteil der Neuverteilung gegenüber der unabhängigen Kontrolle liegt bei gemeinsamer Herkunft. Hier kann die einfache Kontrolle keine Prüfung kaufen. FA2 kann weiterhin den anderen Lehrer fragen. Bei Bedeutungswechsel und bei zwei schlechten Lehrern gewinnt die einfache Kontrolle. Die Mittelwerte begründen keine allgemeine Überlegenheit.

## Rücknahme und verbliebene Fehler

Die folgenden Zahlen zählen geänderte Zuordnungen einmal je Kopie, unabhängig von späterer Nutzung. Erst nach der Auswertung benennt die Simulation idealerweise alle noch beanstandeten, ursprünglich richtigen Zuordnungen. Die Rücknahme rekonstruiert aus Original und gebundenen Antworten eine weitere Kopie, ohne Neukauf oder Rückerstattung. Alle anderen Eingriffe bleiben erhalten.

| Versuch und Wahl | Richtig zu offen | Richtig zu falsch | Falsch zu offen | Falsch zu richtig | Richtige zurückgewonnen | Reparaturen erhalten |
|---|---:|---:|---:|---:|---:|---:|
| FA gelernt | 496 | 7 | 1.495 | 194 | 503 | 194 |
| FA2 nur unabhängig | 686 | 0 | 1.673 | 0 | 686 | 0 |
| FA2 Neuverteilung | 458 | 9 | 1.451 | 173 | 467 | 173 |
| FA2 mit Abschlag | 476 | 5 | 1.592 | 63 | 481 | 63 |
| FA2 mit FA oder Sparen | 468 | 6 | 1.468 | 163 | 474 | 163 |

Die vollständige Wiederherstellung setzt hier fehlerfreie spätere Freigaben voraus. Sie belegt die selektive Rücknahme. Ob der Lernende die zurückzunehmenden Meldungen selbst erkennen kann, bleibt offen. Je Variante bestanden alle 1.024 Kontrollen der vier alten lokalen Rollen. Am ersten Start jedes Versuchs stimmten zudem 5.120 Ereignisabrufe je Variante in beiden Richtungen mit den Rollenentscheidungen überein.

Die [nachträgliche Fehlerzerlegung](evidence/pt11/assessment11fa/errors11fa.json) zählt wieder einzelne **Nutzungen**. Von den 3.002 falschen Nutzungen der gelernten FA-Wahl hatten 1.978 keine Beanstandung und 518 eine bereits zurückgenommene. Damit lagen 83,1 % außerhalb der aktiven Fallauswahl. Weitere 135 entfielen auf Weiternutzung trotz Meldung, 39 auf Prüfung und 332 auf Zweitunterricht. [FE](PT11FE_RESULTS.md) untersucht zunächst nur die erste Gruppe ohne Meldung.

## Nachweise und Grenzen

[FA-Plan da3238f9](https://github.com/Griggelor/VibeWeights/commit/da3238f94eb634d8b1039d0fcbe3632bf7abc4aa) · [FA2-Plan 9cb3099a](https://github.com/Griggelor/VibeWeights/commit/9cb3099a4d5c06cfcac8f72aeac1ffa706d8c24e) · [Code 8ef4a95a](https://github.com/Griggelor/VibeWeights/commit/8ef4a95a389c7c217fc30ed96ec97950e6dffdec) · [FA-Tests](../tests/test_assess11fa.py) · [FA2-Tests](../tests/test_confidence11fa2.py)

Der erste FA-Lauf scheiterte beim Laden des Kopfs. `Head.pack` hatte eine Liste geschrieben, der gemeinsame JSON-Leser erwartet ein Objekt. Der Kopf speichert nun Schema, Gewichte und Fallzahlen als Objekt. Der erste FA2-Lauf übergab dem FA-Auswerter fertige `Case`-Instanzen statt der erwarteten Feldfolgen. Die Übergabe verwendet jetzt dieselben Zeilen wie FA. Beide abgebrochenen Läufe sind von der Messung ausgeschlossen.

Bei FA2 gab es eine kleine Vorprüfung auf Start 256 mit nur vier Kalibrierstarts. Danach wurden keine Parameter angepasst. Start 256 zählt zum Bericht und war damit vorab eingesehen. Eine nachträgliche Rechnung ohne ihn ergibt für Neuverteilung 219,57 gegenüber 213,61 für die unabhängige Kontrolle. Auch diese Einschränkung ändert die Richtung des Hauptvergleichs nicht. Sämtliche Aufgaben stammen aus demselben Simulator. Es fehlen unabhängige menschliche Urteile, reale Kontaktkosten und ein Nachweis für neue Domänen.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -W error -m unittest test_assess11fa test_confidence11fa2
python -B docs/evidence/pt11/assessment11fa/verify.py
python -B docs/evidence/pt11/assessment11fa/reproduce.py
```

Linux, Python 3.12.16. Die 16 gezielten Tests bestanden in 0,387 s ohne Auslassungen oder Warnungen. Vor der FE-Erweiterung kontrollierte der Archivprüfer 3.328 FA- und FA2-Zweige und erkannte 16 Mutationen. Der erweiterte Prüfer erfasst auch FE. FA schreibt die Arbeitskopien im Training und prüft sie nach Prozesswechsel gegen die rekonstruierte Vorgeschichte. FA2 schließt alle Entscheidungen vor den späteren Abrufen ab, lädt die Modellbytes im selben Prozess neu und wiederholt den gesamten Lauf in einem weiteren Prozess. Die beiden vollständigen FA2-Läufe mit sechs Varianten dauerten 65,056 und 64,557 s und lieferten bytegleiche Berichte. Die [Fehleranalyse](evidence/pt11/assessment11fa/audit.py) benötigt zusätzlich das Arbeitsverzeichnis des FA-Trainings.
