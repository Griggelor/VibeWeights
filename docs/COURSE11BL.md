# PT11BL · Lernende Rückfragen ausprobieren

[Ergebnisse](PT11BL_RESULTS.md) · [Entwicklungszweig](https://github.com/Griggelor/VibeWeights/tree/research/pt11bl-continuity) · [Anleitung zur bisherigen Notiz](COURSE11BC.md)

## Ohne Medien, Internet oder Benutzerprofil

Im Quellverzeichnis mit Python 3.12 und NumPy 2.3.5. Unter PowerShell `$env:PYTHONPATH="src;scripts"` und `$env:PYTHONUTF8="1"` setzen. Unter Bash funktionieren diese Befehle.

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/studio11ay.py --practice --personal "$(mktemp -d)"
```

Jede Zeile ist eine JSON-Zeichenkette. Zuerst `"Fahrt zeit 3 s"` eingeben. Wenn nach dem Halt gefragt wird, mit `"Angabe halt 0 s"` antworten. Bei einer Frage nach dem Tempo stattdessen `"Angabe tempo 0 m/s"` verwenden. Beide Antworten ergeben hier null Meter. Der Zähler `updates` steigt um eins.

Für eine Folge mit tatsächlich hilfreicherer Frage die Aufgabe wiederholen. Auf die Tempofrage jeweils `"Angabe tempo 2 m/s"` antworten und auf die Haltfrage `"Angabe halt 0 s"`. Jetzt spart die zuerst gestellte Haltfrage eine Auskunft. Die Wahl bleibt zufallsbehaftet. `"Widerruf"` leert die Übung. Die Befehle `"Merken"` und `"Öffnen"` sind in diesem Modus gesperrt. Eine gültige Korrektur startet die Zählung neu. Für den gewöhnlichen Notizdialog weiter `--questions` verwenden. Dort löscht „Widerruf“ die Notiz. Die JSON-Eingabe endet mit dem Ende des Datenstroms.

## Im vollständigen Studio

Den bisherigen Datenordner gemäß [AY](COURSE11AY.md) und [BB](COURSE11BB.md) im aktuellen Quellstand bereitstellen. Der vollständige Modus benötigt unter anderem den Katalog, die Trainingsmaterialien und den Originalstand. Alte Windows-Pakete enthalten diese Entwicklung nicht. Für die Funktionsprüfung nutzt GitHub den zeitlich begrenzt aufbewahrten Datensatz `studio-smoke` aus [Lauf 51412756919](https://github.com/Griggelor/VibeWeights/actions/runs/51412756919). Nach Ablauf ist für den vollständigen Browserlauf ein erneuter Aufbau der Testdaten nötig. Die Befehle ohne Medien bleiben unabhängig davon.

1. `python scripts/studio11ay.py` starten. Den freien Schüler 16521 bei 8192 Schritten auswählen. Unter „Chat“ ist **Rückfragen lernen · Sitzung** verfügbar. Der normale Rückfragedialog hat eine eigene offene Frage.
2. Unter „Lernen“ 64 Schritte wählen und den Lauf starten. Die eigene Kopie bei 8256 ist zunächst vom Labor getrennt.
3. **Laborzugang prüfen** wählen. Nur bei identischem Nachspielen und acht bestandenen Kontrollen wird der Zugang aktiv. Unter „Messlabor · 16521“ ergibt `CHSH 45 Grad 1` ungefähr 2,82842. „Labor trennen“ entzieht den Zugang. Speichern, weiteres Lernen, Laden und ein Neustart beenden die Freigabe ebenfalls.
4. Eine Kopie mit eigener Erklärung oder persönlicher Hörkorrektur kann vom nachgespielten Pfad abweichen. Dann bleibt das Labor gesperrt. Die Kopie bleibt als eigener Stand verwendbar.

Übung und Freigabe gehören zum Prozess und aktiven Stand. Ein Seitenwechsel oder neuer Tab schafft keine zweite Sitzung. Für jeden Nutzer ein eigenes lokales Verzeichnis und einen eigenen Prozess verwenden. Keine parallelen Schreibzugriffe verschiedener Prozesse auf dasselbe Profil. Eine explizit gespeicherte BC-Notiz bleibt im Profil über Standwechsel hinweg verfügbar.

## Lokale HTTP-Schnittstelle

Beim POST an `/api` den bestehenden Header `X-Studio` verwenden. Zuerst `{"op":"state"}` abrufen. Dann die zuletzt empfangenen Felder `current` und `revision` mitsenden. Die Revision ist für `load`, `save`, `learn`, `alias`, `adapt`, `qualify`, `detach` und `chat` mit `reader="questions"` oder `reader="practice"` erforderlich. Die UI aktualisiert sie selbst. Bei veralteter Revision antwortet der Server mit HTTP 400. Den Stand neu anzeigen und die beabsichtigte Änderung erneut prüfen. Eine alte Löschanfrage niemals automatisch wiederholen. Der interne Python-Aufruf ist für die bisherigen Versuchsskripte weiterhin ohne Revision möglich.

## Reproduzieren

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m unittest discover -s tests -p 'test_*11bl.py'
python scripts/restart11bc.py
python scripts/study11bc.py
python scripts/reading11bl.py
python scripts/blind11bl.py
python scripts/outcomes11bl.py
python scripts/replay11bl.py
python scripts/mixed11bl.py
python scripts/assistant11bl.py
python scripts/assistant11bl.py --hybrid
```

Für den folgenden Block den vollständigen Datensatz verwenden. Der Browserlauf benötigt Playwright und Chrome oder Chromium. Die [GitHub-Konfiguration](../.github/workflows/pt11bc-check.yml) enthält außerdem die Abhängigkeiten für die früheren PT11-Tests und die Medienprüfungen.

```bash
python tests/reviewstudio11bl.py
python tests/lineage11bl.py
python scripts/study11bk.py
python scripts/continuity11bl.py
python tests/browser11bl.py
python tests/browser11bc.py
```

Die Prüfläufe verwenden temporäre Profile. Für Vergleiche die Sachwerte aus den [protokollierten Ergebnissen](evidence/pt11/continuity11bl/) heranziehen. Laufzeiten, Prozesskennungen und temporäre Pfade sind keine Vergleichskriterien. Für Strix Halo denselben CPU-Pfad und dieselben Daten bei identischen Threadzahlen verwenden, Gesamtlaufzeit und Spitzenspeicher pro korrekt beantworteter Folgeaufgabe messen. Die funktionalen Ergebnisse einschließlich der 378 alten Entscheidungen und der überprüften Fortsetzung müssen erhalten bleiben.
