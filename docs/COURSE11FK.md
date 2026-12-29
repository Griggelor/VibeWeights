# PT11FK bis FQ · Nachbau und Grenzen

[Ausgang cb32204d](https://github.com/Griggelor/VibeWeights/commit/cb32204d7876f3382df1e8b429bb0a602573612c) · [Erste Pläne](https://github.com/Griggelor/VibeWeights/commit/c0faf7a377f7d02b8073d04c4e7deb87530f42de) · [Geprüfter Code](https://github.com/Griggelor/VibeWeights/commit/0dc6d27d1888b814e568fd9e3e2dd4a5dbca517f) · [Regression und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52593992562) · [Archiv mit allen Festlegungen und SHA-256](evidence/pt11/feedback11fk/index.json)

Vom aktuellen Stand von `research/pt11bo-inquiry` ausführen. Die Belege und Archivprüfer wurden nach dem getesteten Programmstand ergänzt. Im Repository liegen Versuchsprogramme und Berichte. Kein Aktivierungsschritt, kein fremder Modellserver und keine Änderung an der aktiven Population oder am Weltbildkern. Die simulierten Lehrpersonen liefern Antworten nach Vorgaben der Versuchsleitung. Preise in Bit, Kontakten oder Nutzeneinheiten sind nur innerhalb der jeweiligen Versuchsreihe vergleichbar.

## Archiv ohne Installation, Netzwerk oder Spender prüfen

Die ersten beiden Befehle nach der Pfadangabe kontrollieren alle neun Berichte mit der Python-Standardbibliothek. Die letzten zwei drucken die getrennten Vergleiche zur Rückmeldung. Für FK wird auch der frühere FF2-Bericht benötigt. Die Prüfer lesen die Dateien relativ zum eigenen Standort.

```bash
dir=docs/evidence/pt11/feedback11fk
python -B -W error "$dir/verify.py"
python -B -O -W error "$dir/verify.py"
python -B -W error "$dir/verify_outcome.py"
python -B -W error "$dir/verify_credit.py"
```

[Prüfer](evidence/pt11/feedback11fk/verify.py) und [Index](evidence/pt11/feedback11fk/index.json) binden Dateigrößen, Berichtsdaten, Code, Vorabpläne und die Kennung des nativen Auftrags. Fehler werden auch mit abgeschalteten Assertions erkannt. Die nachfolgenden Eingriffe prüfen den Inhalt direkt nach dem Laden. Diese Gegenproben können weder gemeinsam veränderte Prüfer und Daten erkennen noch alle Ausführungen aus den Kennungen rekonstruieren. Dafür ist der Git-Stand der Ausgangspunkt.

| Untersuchung | Was wird geprüft? | Abgewiesene Eingriffe |
|---|---|---:|
| [FK](PT11FK_RESULTS.md) | Auswahl, verzögerte Auskünfte, Verluste, Preisgleichheit und Kontrollwege | 20 |
| [FL](PT11FL_RESULTS.md) | Stimmen, gemeinsame Herkunft, Kosten und Wiederherstellung | 12 |
| [FM](PT11FM_RESULTS.md) | Bedeutung, Rücknahme und Kosten zweier Frageformen | 14 |
| [FN](PT11FN_RESULTS.md) | Voraussage und lokaler Vergleich in synthetischen Gruppen | 12 |
| [FN2](PT11FN2_RESULTS.md) | Lokale Vorentscheidung und getrennt gemessene native Auslese | 1 + 12 |
| [FO](PT11FO_RESULTS.md) | Bezahlte Prüfung von Anfangsannahmen, Preise und Modellinhalt | 14 |
| [FP](PT11FP_RESULTS.md) | Nachträgliche Kombination, Übereinstimmung der Vergleichsfälle | 17 |
| [FQ](PT11FQ_RESULTS.md) | Vertauschung und Nutzwert bei drei Fehlerpreisen und zwei Nachfragefolgen | 16 |

## Neue lokale Ausführung

Gemessen unter Linux x86-64 mit Python 3.12.16, NumPy 2.3.5 und SQLite 3.55.0. In einer eigenen Umgebung aus dem Repository-Stamm ausführen. Die CPU-Angaben betreffen die geprüfte x86-Umgebung. Sie sind keine Vorgabe für spätere Hardwareoptimierungen.

```bash
python -m pip install numpy==2.3.5
export PYTHONPATH=src:scripts:tests PYTHONUTF8=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
dir=docs/evidence/pt11/feedback11fk
python -B -W error -m unittest test_outcome11fk test_reopen11fg test_adapt11fl test_clarify11fm test_value11fn test_native11fn2 test_anchor11fo test_credit11fq
python -B -W error "$dir/reproduce.py" --repeat
python -B -W error "$dir/sensitivity.py"
```

[Wiedergabe](evidence/pt11/feedback11fk/reproduce.py) startet bis zu drei Prozesse gleichzeitig und vergleicht stdout einschließlich des Zeilenumbruchs mit dem Archiv. Ohne `--repeat` wird jeder der acht lokal ausführbaren Berichte einmal erzeugt, andernfalls mit Hashstarts 10 und 122. FP rechnet aus den vorhandenen Berichten FO und FN2. FQ benötigt den früheren FA-Kopf und die festgeschriebenen FK-Beobachtungen. Die [ergänzende Vertauschungsprobe](evidence/pt11/feedback11fk/sensitivity.py) prüft die Empfindlichkeit gegenüber dem Zufallsstart auf denselben Aufgaben. Sie ist eine nachträgliche Diagnose.

## Reale R2-Auslese

Der gesonderte [Workflow](../.github/workflows/pt11fn2-ask.yml) kann über GitHub Actions auf dem Forschungszweig bewusst gestartet werden. Er lädt nach Prüfung der lokalen Wahl die festgelegte Revision mit Tokenizer und Gewichtsdatei. Pro Lauf fallen rund 2,59 GB Download an. Er führt auch die ungewählten Kontrollwege aus. Keine Laufzeitersparnis aus der kleineren Zahl ausgewählter Zeilen ableiten. Die Berechnung verwendet native VibeWeights-Operationen mit NumPy. Nach dem Entfernen des Spenders werden die gespeicherten Zuordnungen nochmals geprüft.

[Auftrag 52591647986](https://github.com/Griggelor/VibeWeights/actions/runs/52591647986/job/162734447807) erfolgreich. Das [ZIP](https://github.com/Griggelor/VibeWeights/actions/runs/52591647986/artifacts/18174392420) wurde lokal heruntergeladen und gegen die Kennung von GitHub geprüft. Der entpackte [Bericht](evidence/pt11/feedback11fk/native11fn2.json) bleibt nach Ablauf der Artefaktfrist im Repository verfügbar. Keine Gewichtsdatei im Archiv. Die genaue Auswahl, alle Kosten und die Trennung von Modelllauf und Nachrechnung stehen unter [FN2](PT11FN2_RESULTS.md) und [FP](PT11FP_RESULTS.md).

## Qualitätssicherung

| Prüfung | Beobachtung |
|---|---|
| Referenz vor den Änderungen | 46 Tests in 36,384 s, sieben Berichte und 42 Fehlerproben der vorherigen Runde |
| [Zwischenstand](https://github.com/Griggelor/VibeWeights/actions/runs/52593203227) bis FP | 2.277 PT11-Tests in 147,315 s und Studio erfolgreich |
| [Regression](https://github.com/Griggelor/VibeWeights/actions/runs/52593992562/job/162742483220) nach FQ | 2.282 PT11-Tests in 181,792 s, unveränderte BO-Belege |
| [Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52593992562/job/162742483497) | Erfolg einschließlich 114 Neustarts, 270 erkannten Vertauschungen, sieben und drei zusätzlichen Tests sowie Browserprüfungen |
| Gezielte lokale Prüfung | 60 Tests in 27,017 s. Keine Auslassung. |
| Lokale Regression | 1.308 Tests aus 235 PT11-Testdateien in 209,223 s, ohne Auslassungen. |
| Archiv | Neun Berichte und 118 erkannte Eingriffe in 2,965 s bzw. 2,796 s unter `-O` |
| Wiederholungen | Alle acht lokalen Berichte bei Hashstarts 10 und 122 bytegleich. In der integrierten Kopie alle acht nochmals in 153,953 s bestätigt. |

Die vollständige [GitHub-Prüfung](../.github/workflows/pt11bc-check.yml) installiert für die Regression zusätzlich Pillow 13.0.0 und imageio-ffmpeg 0.6.0 mit ffmpeg. In entsprechend ausgestatteter Umgebung startet `python -m unittest discover -s tests -p 'test_*11*.py'` die Tests. Studio benötigt auch das frühere Referenzartefakt, Playwright und Chrome. Die bekannten negativen Messungen einzelner Forschungswege in Studio bleiben bestehen. Die GitHub-Warnung zu älteren Actions für Node.js 20 unter Node.js 24 bleibt als Wartung offen. Die erfolgreichen Laufzahlen überschneiden sich und werden nicht addiert. Die Zeiten unter paralleler Last sind keine Leistungsmessung.

Die lokale Arbeitskopie wurde in Teilen anhand der GitHub-Dateikennungen rekonstruiert. Erste Versuche hatten fünf Importfehler, dann zwei Fehler unter 46 Tests durch fehlendes Unterrichtsmaterial. Die breitere Auswahl ergab 43 Fehler unter 1.087 und einen unter 1.267 Tests. Für die ältere BA-Prüfung wurden nacheinander die AZ-Lektionen und die zugehörigen Fragen benötigt. Nach Ergänzung bestanden die acht gezielten BA-Tests. Die beiden abgebrochenen FK-Läufe und die [Korrektur des Kostenvergleichs](PT11FK_COSTS.md) sind getrennt festgehalten. Ein zu früh gestarteter Archivabgleich traf bei der Erweiterung von acht auf neun Berichte auf den unvollständigen Index und brach ab. Die Prüfung wurde aus der vollständig aufgebauten Kopie wiederholt.

## Noch fehlende Nachweise

Die sieben deutschen Aufgabengruppen sind inzwischen Entwicklungsdaten. Ein unabhängiger Transfernachweis braucht neue, von Menschen erstellte Gruppen, darunter gültige frühe Anker und mehrdeutige Wörter mit abweichenden Satzstellungen. Für Windows und Strix Halo lokale Auswahl, selektive und vollständige Auslese jeweils mit kaltem und warmem Dateispeicher prüfen. Zuerst Zeilen, Modellkennungen und spätere Antworten mit dem Referenzlauf abgleichen. Erst dann Zeit, Spitzenbedarf, Leistungsaufnahme und parallele Belastung vergleichen. Für die nächste Forschung gilt die [Reihenfolge ab FR](BACKLOG.md#nächste-arbeitspakete).
