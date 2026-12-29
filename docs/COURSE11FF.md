# PT11FF bis FJ · Nachbau und Grenzen

[Ausgang ac5375ba](https://github.com/Griggelor/VibeWeights/commit/ac5375ba5d9153da653a6e2f88874e4e27463555) · [Pläne](https://github.com/Griggelor/VibeWeights/commit/d3d8f7fb13192ead27b510386529b890e88c5a60) · [Folgeplan FF2](PT11FF2_PLAN.md) · [Geprüfter Code](https://github.com/Griggelor/VibeWeights/commit/75738a398fb0a44440cfc802f42df3e1350fa233) · [GitHub-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52569339595) · [Archiv](evidence/pt11/allocation11ff/index.json)

Vom aktuellen Stand des Zweigs `research/pt11bo-inquiry` ausführen. Die Messdaten, Archivprüfer und Dokumentation stehen im Anschlusscommit zum Code. Alle Experimente verwenden getrennte Arbeitskopien. Aktive Population und Weltbildkern bleiben unverändert.

## Kurzprüfung ohne Netzwerk

Der [Archivprüfer](evidence/pt11/allocation11ff/verify.py) benötigt nur Python. Er prüft Dateigrößen, SHA-256 und Zusammenhänge der sieben Berichte. Zwei unabhängige Module prüfen [Sprache und Zuständigkeit](evidence/pt11/allocation11ff/verify_scope.py) sowie [Lernwege und R2](evidence/pt11/allocation11ff/verify_paths.py). 14, zwölf und 16 absichtlich beschädigte Kopien testen die inhaltlichen Prüfungen direkt, ohne sich auf Dateiprüfsummen zu verlassen. Die [Nachrechnung](evidence/pt11/allocation11ff/compare.py) gibt die Kostenvergleiche, Gewinne, Verluste, Effekte ohne die zwei stärksten Starts und alle Kombinationen der beiden Zeugenaussagen aus.

```bash
dir=docs/evidence/pt11/allocation11ff
python -B -W error "$dir/verify.py"
python -B -O -W error "$dir/verify.py"
python -B -W error "$dir/compare.py"
```

Der geprüfte Git-Stand ist der Bezugspunkt des Archivs. Der Prüfer erkennt eine abweichende Datei oder widersprüchliche Angaben im abgedeckten Umfang. Er ersetzt weder die erneute Ausführung noch eine unabhängige Aufbewahrung des Code- und Datenstands.

## Lokale Reproduktion

Unter Linux x86-64 mit Python 3.12.16, NumPy 2.3.5 und SQLite 3.55.0 ausgeführt. In einer eigenen Umgebung aus dem Wurzelverzeichnis des Repositorys starten. Bei vorhandenen Abhängigkeiten entfällt die Installation. Die beiden CPU-Vorgaben für OpenBLAS und NumPy beziehen sich auf das hier getestete x86-System.

```bash
python -m pip install numpy==2.3.5
export PYTHONPATH=src:scripts:tests PYTHONUTF8=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
dir=docs/evidence/pt11/allocation11ff
python -B -W error -m unittest discover -s tests -p 'test_*11f*.py'
python -B -W error -m unittest test_durable11er test_registry11ex test_cached11ex2 test_resume11fc test_review11fc test_reopen11fg test_scope11fi
python -B -W error "$dir/reproduce.py" --repeat
```

[Wiedergabe](evidence/pt11/allocation11ff/reproduce.py) führt je zwei Versuche parallel in getrennten Prozessen aus und vergleicht stdout einschließlich des Zeilenumbruchs mit dem Archiv. Zeiten stehen separat. Ohne `--repeat` wird jeder Versuch einmal ausgeführt. Mit Wiederholung sind es zwölf Vergleiche bei Python-Hashstarts 10 und 122. FF2 liest den festgelegten FF-Bericht aus dem Archiv. FI benötigt den früheren [FA-Kopf](evidence/pt11/assessment11fa/head11fa.json). Die erneute Berechnung beider FC-Berichte auf dem neuen Stand ergab die ursprünglichen Bytes. Der [frühere Archivprüfer](evidence/pt11/assessment11fa/verify.py) bestätigt weiterhin elf Dateien und 19 abgefangene Fehler.

| Teil | Gegenstand | Daten |
|---|---|---|
| [FF](PT11FF_RESULTS.md) | 256 Fälle, sieben Pläne, zwei Nutzungsfolgen | [1.792 Arbeitskopien](evidence/pt11/allocation11ff/shared11ff.json) |
| [FF2](PT11FF2_RESULTS.md) | 768 neue Fälle, vier ausgeführte Pläne, drei Fehlerpreise | [3.072 Arbeitskopien und 2.304 vorab gewählte Alternativen](evidence/pt11/allocation11ff/strategy11ff2.json) |
| [FG](PT11FG_RESULTS.md) | 541 zurückgenommene Meldungen, fünf Zeitpunkte, fünf Prozessstarts für ein Beispiel | [Wirkung und Wiederaufnahme](evidence/pt11/allocation11ff/reopen11fg.json) |
| [FH](PT11FH_RESULTS.md) | Vier Auswahlen, zwei Herkunftsannahmen, acht Starts mit je acht Zweigen | [Wortpaare und Gegenproben](evidence/pt11/allocation11ff/context11fh.json) |
| [FI](PT11FI_RESULTS.md) | 32 Mischfragen mit zwei Sollannahmen und teilweise neu besetztem Gebiet | [Entzug und Bindung](evidence/pt11/allocation11ff/scope11fi.json) |
| [FJ](PT11FJ_RESULTS.md) | 168 lokale und 40 zusätzliche native Verläufe auf vier Entwicklungsgruppen | [Lokal](evidence/pt11/allocation11ff/paths11fj.json) · [Mit Cale](evidence/pt11/allocation11ff/native11fj.json) |

## Was die Tests absichern

Die vollständige [GitHub-Prüfung](../.github/workflows/pt11bc-check.yml) installiert für die Regression zusätzlich Pillow 13.0.0 und imageio-ffmpeg 0.6.0 und stellt dessen ffmpeg bereit. Der getrennte Studio-Auftrag verwendet Playwright, Chrome und das frühere Studio-Artefakt. Er prüft unter anderem Neustart, Verwechslungen, Export und erneuten Import eines Kopfes sowie die Browseroberflächen. Einzelne Forschungsvarianten im Studio-Protokoll enthalten seit früheren Versuchen negative Ergebnisse. Ein erfolgreicher Auftrag besagt, dass die festgelegten Kontrollen bestanden wurden. Eine allgemeine Verbesserung all dieser Varianten ist daraus nicht ableitbar.

| Prüfung des Stands 75738a39 | Ergebnis |
|---|---|
| [GitHub, 427 PT11-Testdateien](https://github.com/Griggelor/VibeWeights/actions/runs/52569339595/job/162656995066) | 2.238 Tests in 162,694 s bestanden, anschließend frühere Lernregel, Filter und Transferberichte bytegleich |
| [Studio und Browser](https://github.com/Griggelor/VibeWeights/actions/runs/52569339595/job/162656995684) | Erfolgreich, darunter 114 Neustarts, 270 erkannte Vertauschungen, sieben und drei gesonderte Tests sowie Browserprüfungen |
| Lokaler Teilbestand, Hashstart 107 | 1.196 Tests in 107,361 s bestanden |
| Lokale Testdateien mit 11f | 108 Tests in 32,443 s bestanden |
| Gezielt ER, EX, EX2, FC, FG und FI | 104 Tests in 13,153 s bestanden |
| Archiv und Neuaufbau | Sieben Berichte, 42 erkannte Fehler mit und ohne Python-Optimierung, zwölf von zwölf Reproduktionen bytegleich |

In den genannten Testläufen gab es keine ausgelassenen Tests. GitHub meldete für ältere Actions eine Warnung zum Wechsel von Node.js 20 auf 24. Die verwendeten Actions liefen unter Node.js 24 erfolgreich. Die Schritte zum Aktualisieren der Actions bleiben eine Wartungsaufgabe. Die Zeiten sind Einzelbeobachtungen unter wechselnder Last.

Die lokalen Läufe erfolgten mit einem Teilbestand aus 218 PT11-Testdateien. Frühere Versuche mit unvollständiger Kopie scheiterten an fehlenden älteren Modulen, Autorendateien und Belegen. Dazu gehörten 13 Fehler bei 719 Tests, 40 bei 328, 22 bei 1.105 und sieben bei 1.179. Jede fehlende Grundlage wurde für den geprüften Teilbestand am GitHub-Blob abgeglichen. Die lokale Auswahl und die gezielten Läufe überschneiden sich mit der vollständigen Regression. Die Zahlen werden nicht addiert.

## Fehler beim Speichern

Ein Datenbankbefehl konnte ohne Ausnahme beendet werden und trotzdem keine Zeile verändern. Sechs neue Tests erzwangen diesen Zustand mit SQLite `RAISE(IGNORE)`. Vor der Korrektur meldeten alle sechs fälschlich Erfolg. Betroffen waren Reservierung, Expertenentzug, zugehörige Bewertung, Beginn und Fortschreibung eines Falls sowie die Freigabe einer Gruppe. Ein zweiter Versuch zeigte, dass eine nachgelagerte Änderung den bereits geprüften Kurs zurücksetzen konnte. Zwei weitere Tests erzwangen dies über tabellenübergreifende Trigger.

Die [Kursverwaltung](../src/vibeweights/durable11er.py), [FC](../src/vibeweights/resume11fc.py), [FG](../src/vibeweights/reopen11fg.py) und [FI](../src/vibeweights/scope11fi.py) vergleichen jetzt die erwarteten Inhalte innerhalb der Transaktion. Bei FC und FI wird der Kurs nach dem letzten SQL-Schreibzugriff erneut geprüft. Alle acht zuvor fehlgeschlagenen Fälle bestehen. Ein älterer Test erwartete bei SQL-Abbruch eine nachträgliche Reparatur der Arbeitskopie. Seit der geänderten Reihenfolge bleibt sie in diesem Fall bereits bytegleich. Eine eigene Fehlereinspielung nach Veröffentlichung der Kopie belegt die weiterhin erforderliche Reparatur beim Neustart. Die Prüfer setzen eine vertrauenswürdige Host-Datenbank voraus. Ein unabhängiger Schutz gegen Wiederherstellen des ganzen Hosts ist nicht enthalten.

## Native Wiederholung und offene Nachweise

Der [FJ-Auftrag](../.github/workflows/pt11fj-ask.yml) kann auf dem Forschungszweig getrennt gestartet werden. Er prüft den [vorab gesicherten lokalen Bericht](https://github.com/Griggelor/VibeWeights/commit/4fbe2dc9c169a89bcdf53047fdbba51ccba29b93), trennt die Lehr- und Prüfdaten, liest die festgelegten Cale-R2-Gewichte selektiv und vollständig und vergleicht die Kontrollarme. [Durchgeführt auf 048c0cd2](https://github.com/Griggelor/VibeWeights/actions/runs/52565573647/job/162643792137). Das [Artefakt](https://github.com/Griggelor/VibeWeights/actions/runs/52565573647/artifacts/18164415249) hat begrenzte Aufbewahrung. Der native Bericht und die Prüfsummen verbleiben im Repository. Keine fremde Modelllaufzeit, kein zweiter nativer Download bei der lokalen Wiedergabe.

Die vier Gruppen sind wiederverwendete Entwicklungsdaten. Frische, unabhängig menschlich erstellte Gruppen werden separat benötigt. Für Windows und Strix Halo stehen reproduzierbare Warm- und Kaltläufe in wechselnder Reihenfolge aus. Download, Prüfung, gelesene Nutzbytes, Laufzeit, Spitzenbelegung und Antworten getrennt vergleichen. Dieselben Ergebnisse vor jedem Leistungsvergleich kontrollieren. Die frühere 1/24-Messung unbekannter Szenen bleibt eigenständig.
