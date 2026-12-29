# PT11FR bis GB · Selbstständige Lernwahl und abnehmbare Gewichte

[Ausgang 7fa474bb](https://github.com/Griggelor/VibeWeights/commit/7fa474bb454db70641df95e12184a213160308d3) · [Erste Vorabpläne](https://github.com/Griggelor/VibeWeights/commit/134b481ba1075b65b49bf7e97c2d5b169d6ff862) · [Getesteter Code](https://github.com/Griggelor/VibeWeights/commit/1cbc6d7bef89a0d804f95a8377e243fb0f2a1fae) · [GitHub-Prüfung](https://github.com/Griggelor/VibeWeights/actions/runs/52610594652) · [Ergebnisstand](https://github.com/Griggelor/VibeWeights/commit/5027e56ed53e95e2443520b3ae5e520e1a58c6b1) · [Archiv und Festlegungen](evidence/pt11/demand11fr/index.json)

**Der Lernende kann veränderten Bedarf feststellen und schon während der Nutzung anders einkaufen. Der gewählte Zeitpunkt entscheidet über den Ertrag.** Sind alle Mittel vorhanden, war ein früher guter Kauf meist mehr wert als die Möglichkeit, später besser informiert zu wählen. Bei neu eintreffenden Mitteln gewann eine bedingte Neuplanung in beiden GB-Summen gegen die unveränderte Liste. Einfache Periodenhäufigkeiten waren dabei mindestens so gut wie die gelernte Prognose. Auch beim Gewichtsimport bleibt das beste rein lokale Verfahren die entscheidende Vergleichsbasis.

Alle Vergleiche laufen auf Arbeitskopien. Die neuen Module ergänzen das Forschungslabor. Weder die aktive Population noch der Weltbildkern erhalten neue Gewichte, Ausgaben oder Schreibpfade. Cale bleibt optional und ausgeschaltet. Es gab keinen Abruf fremder Modellgewichte. Die Lernenden schätzen Erträge, Bedarf und Wortbeiträge aus Erfahrung. Lehrende, Preise, Auswahlmenge, verfügbare Merkmale und Prüfverteilungen wurden von ChatGPT und den beteiligten Entwicklungsagenten für das Ziel des Projektinitiators entworfen. Die Aufgaben sind synthetisch. Die Reihen enthalten auch negative Ergebnisse.

## Welche Annahmen halten?

| Reihe | Zentrale Beobachtung | Unabhängige Kontrolle |
|---|---|---|
| [FR](PT11FR_RESULTS.md) | 365 von 384 Wechseln bis zur letzten Wahl erkannt. 79.759 Punkte gegenüber 82.107 mit sofortigem FK. | 26 Eingriffe, Termin, Kosten, seltene Schlüssel |
| [FX](PT11FX_RESULTS.md) | 510 von 512 Käufen sofort. Beide Ausnahmen werden durch erzwungene Ausgaben erklärt. | 17 Eingriffe, zweite Rechnung mit exakten Brüchen |
| [FY](PT11FY_RESULTS.md) | Bei späteren Mitteln +376 gegenüber der alten Liste und +61 gegenüber Perioden. Ohne die zwei besten Vorteile +106 und −112. | 21 Eingriffe, Neuberechnung beider Gewichtsvektoren |
| [GB](PT11GB_RESULTS.md) | 260 und 265 veränderte Käufe. +635 und +185 gegen die Liste, −2 und −36 gegen ebenso bedingte einfache Planung. | 23 Eingriffe, gepaarte Verteilungen und Startdifferenzen |
| [FS](PT11FS_RESULTS.md) | Die dritte Stimme nach erwartetem Ertrag spart Kosten. Sie lässt mehr falsche Antworten zu. Abbruch vor Bestätigung bewahrt den letzten bestätigten Stand. | 12 Eingriffe, Ausgaben und Entscheidungen erneut hergeleitet |
| [FW](PT11FW_RESULTS.md) | Die strengere Freigabe verliert 41 und 28 Punkte. FS selbst fällt auf neuen Starts hinter den Verzicht auf Käufe. | 12 Eingriffe, gleiche gekaufte Urteile |
| [FT](PT11FT_RESULTS.md) | 458 richtige spätere Zusagen gegenüber 476 mit einer Tabelle. Eine richtige Frage garantiert keine richtige Auskunft. | 9 Eingriffe, Entscheidungen und Neustartausgaben |
| [FU](PT11FU_RESULTS.md) | Ankerprüfung kostet 16 bzw. 14 neue Treffer. Die Kombination mit Hinweisen schützt zu wenig vor verdrängten Fragen. | 20 Eingriffe, zwei Preisgrenzen |
| [FV](PT11FV_RESULTS.md) | 61 gewonnene und 47 verlorene Treffer. Bei gestörten Vektoren bleiben alle zwölf schädlichen Anker aktiv. | 18 Eingriffe, elf Kontakte nach Abbruch der ersten Preisprüfung |
| [FZ](PT11FZ_RESULTS.md) | Zwei gelernte Gewichte bringen bei passendem Bedarf 66 zusätzliche Treffer. Bei halbem und ganzem Konflikt gehen 10 und 12 verloren. | 4.608 Entscheidungen rekonstruiert, 48 Entnahmen im Versuch |
| [GA](PT11GA_RESULTS.md) | Lokales Feedback vermeidet bei vollem Konflikt 39 verlorene Treffer. Die lokale Tabelle liegt in den drei Vergleichen 73, 115 und 69 Punkte vorn. | 6.912 Entscheidungen rekonstruiert, 72 Entnahmen nach eigenem Weiterlernen |

Beim Nachfrageversuch zählt jede Nutzung zum damaligen Zustand. Vier Punkte je Fehler sind der Hauptpreis. Nicht beantwortete Fragen bringen null. Die Ausgaben sind hier je Fall angeglichen. In FS und FW mindern tatsächliche Kosten den Ertrag. FU und FV bewerten zusätzlich Themenfehler und verdrängte Auskünfte. Absolute Punktzahlen verschiedener Versuche lassen sich deshalb nicht zu einer Gesamtleistung verrechnen. Wiederholte Anwendungen einer Frage, die Kontrollwege und die zwei Varianten desselben Starts sind abhängig.

## Archiv mit Python prüfen

Aus dem Wurzelverzeichnis des Zweigs nach der Veröffentlichung der Berichte ausführen. Für die kurze Prüfung genügen die Python-Standardbibliothek und das vollständige [Archivverzeichnis](evidence/pt11/demand11fr/). Der [Prüfer](evidence/pt11/demand11fr/verify.py) prüft 14 JSON-Nutzdateien, Größen, SHA-256 und die Testauswahl, dann startet er die elf Nachrechnungen einzeln. Die abschließende Ausgabe lautet `14 artifacts, 11 studies OK`.

```bash
dir=docs/evidence/pt11/demand11fr
python -B -W error "$dir/verify.py"
python -B -O -W error "$dir/verify.py"
```

Beide Modi lieferten dieselben Ausgaben in 29,137 und 26,379 s. 158 fachliche Eingriffe in geladene Berichte wurden je Durchgang erkannt. Zusätzlich wurden in einer Wegwerfkopie alle 14 Nutzdateien nacheinander an einem einzelnen Byte verändert und entfernt sowie eine zusätzliche JSON-Datei eingeschleust. Alle 29 Fälle wurden in jedem Modus zurückgewiesen. Das schützt gegen Abweichungen vom Git-Stand. Bei gemeinsamer Änderung von Prüfer und Daten ist der vertrauenswürdige Commit erforderlich. Die Nachrechnung belegt je nach Reihe die arithmetischen Vergleiche oder die rekonstruierten Einzelwahlen. Erst der komplette Lauf prüft die tatsächlichen Käufe, Unterprozesse und Schreibvorgänge.

## Vollständig nachbauen

Aus dem vollständigen Repository mit Python 3.12 und NumPy 2.3.5. Lokal Linux x86-64, Python 3.12.16, OpenBLAS auf Haswell begrenzt. Die Variablen entsprechen dem GitHub-Lauf. Die Optionen gelten für diesen Nachbau. Die Modellarchitektur verlangt keine bestimmte CPU. Für die breite historische Testsuite die weiteren Abhängigkeiten des [Workflows](../.github/workflows/pt11bc-check.yml) verwenden.

```bash
dir=docs/evidence/pt11/demand11fr
export PYTHONPATH=src:scripts:tests PYTHONUTF8=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -B -W error -m unittest $(head -n 15 "$dir/regression.txt")
python -B -W error -m unittest $(cat "$dir/regression.txt")
PYTHONHASHSEED=198 python -B -W error "$dir/reproduce.py"
```

Die [Auswahl](evidence/pt11/demand11fr/regression.txt) nennt zuerst 15 neue und anschließend 235 bisherige Module. Der [Nachbau](evidence/pt11/demand11fr/reproduce.py) startet bis zu drei getrennte Interpreter gleichzeitig und vergleicht jede Ausgabe byteweise mit der jeweiligen Datei. Der Leser nutzt weiterhin die eingecheckten Gewichte. Deren Entstehung wird separat nachgerechnet. Kein Überschreiben des Archivs. Für einzelne Prüfungen die Namen ohne Endung anhängen, etwa `python -B -W error "$dir/reproduce.py" models forecast weights retarget11gb`.

Der vollständige Nachbau unter geändertem Hash-Start ergab in 206,148 s alle 14 Dateien bytegleich. Die drei Lernprodukte umfassen 2.439 Byte für die FR-Köpfe einschließlich ihrer Vorgänger, 253 Byte für die Häufigkeitsprognose und 485 Byte für die beiden FY-Gewichtsvektoren. Für FR, FX, FY und GB dauerten die Berichtsprozesse dabei 89,034, 112,371, 88,823 und 124,462 s. Für FZ und GA waren es 5,988 und 5,342 s. Die Prozesse liefen teilweise parallel. Das sind keine vergleichbaren Leistungsmessungen der Lernenden.

## Prüfprotokoll vom 29. Dezember 2026

| Stand und Prüfung | Ergebnis |
|---|---|
| [Voriger Stand](COURSE11FK.md) | 9 Berichte und 118 absichtliche Verfälschungen in 6,201 s kontrolliert. 60 gezielte Tests in 30,532 s und 1.308 lokale Tests in 200,688 s bestanden. |
| [Separates Actions-Update](https://github.com/Griggelor/VibeWeights/actions/runs/52608851520) | Beide Jobs erfolgreich. 2.282 Tests in 133,825 s. Studio mit Referenzartefakt. |
| [FR bis FY](https://github.com/Griggelor/VibeWeights/actions/runs/52609904545) | 2.340 Tests in 117,760 s und Studio erfolgreich. Lokal 58 neue Tests in 14,673 s. |
| [Abschließende Regression](https://github.com/Griggelor/VibeWeights/actions/runs/52610594652/job/162799504626) | 2.356 PT11-Tests in 202,164 s. BO-Vergleiche mit eingefrorener Auswahl erfolgreich. |
| [Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52610594652/job/162799503993) | Referenzartefakt geladen, sieben Tests in 8,850 s und drei in 5,031 s bestanden. Frühere negative Forschungsbefunde bleiben sichtbar. |
| Lokale Integration | 32 Tests zu FR, FX, FY und GB in 18,096 s. 1.382 Tests in 246,567 s. Die Gegenprobe für GB wurde danach auf Rückkehr im selben Zeitfenster verschärft. 16 Tests in 6,661 s und alle 74 neuen Tests in 13,551 s bestanden. |
| Wiederholung mit hinterlegter Testauswahl | 1.382 Tests aus 250 Modulen in 211,387 s, ohne Warnung, Abbruch oder Auslassung. |

Die genannten erfolgreichen Tests enthalten keine gemeldeten Auslassungen. Ihre Mengen überlappen sich. Die lokale Prüfauswahl ist eine Teilmenge. Auf GitHub lief die vollständige PT11-Auswahl per `python -m unittest discover -s tests -p 'test_*11*.py'` mit Pillow 13.0.0, imageio-ffmpeg 0.6.0 und ffmpeg. Studio verwendete Playwright und Chrome. Die aktualisierten Actions sind über ihre Commits festgelegt. Die frühere Node-20-Warnung entfällt. Beim erfolgreichen Artefaktdownload meldet Node weiterhin DEP0005 für Buffer(). Der Nachbau und die zusätzlichen Archivprüfer wurden lokal geprüft. Die nachfolgenden reinen Dokumentations- und Archivcommits lösen die pfadgefilterte Regression nicht erneut aus.

Die lokale Kopie wurde anhand von GitHub-Objekten in Teilen aufgebaut. Ein unvollständiges Aufgabenfeld führte zuerst zu vier Fehlern bei 60 Tests in 13,988 s. Fehlende ältere Module und Daten führten beim Aufbau zu 60 Fehlern bei 1.217 Tests in 175,318 s, dann zu 9 bei 161 in 17,854 s, 5 bei 35 in 9,307 s und einem bei 43 in 15,662 s. Nach Ergänzung der Originaldateien bestanden die acht unmittelbar betroffenen Tests in 1,959 s und anschließend die gesamte lokale Auswahl. Die Fehlversuche in den tatsächlich neuen Verfahren und ihre Korrekturen sind in den Einzelberichten aufgeführt.

## Nächster Nachweis

[PT11GC und Folgearbeiten](BACKLOG.md#nächste-arbeitspakete) trennen den Nutzen einer anderen Handlung vom bloßen Erkennen einer Änderung. Zur Assimilation bleiben der Erwerb neuer Kombinationen, unabhängige menschliche Aufgaben, selektive und vollständige native Auslese unter vergleichbaren Bedingungen sowie Tests unter Windows auf Strix Halo offen. Der frühere [native Versuch FN2](PT11FN2_RESULTS.md) bleibt separat. Für einen späteren Hardwarevergleich zuerst identische Modellkennung, gelesene Zeilen und Antworten belegen, dann bei kaltem und warmem Dateispeicher Laufzeit, Spitzenbedarf, Leistungsaufnahme und Parallelbetrieb messen.
