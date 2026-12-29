# PT11GF bis GO · Zehn Entwicklungsstufen im Überblick

[Ausgang](https://github.com/Griggelor/VibeWeights/commit/bf238f93fbdd8e9576a1f7e5ae466bb12690264f) · [Geprüfter Code](https://github.com/Griggelor/VibeWeights/commit/38a009d23e25de31ebb3851f8b5ec3bfbf8b9d95) · [Archiv](evidence/pt11/social11gf/index.json) · [Fehlersuche](PT11GF_REVIEW.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Nächster Versuch](BACKLOG.md#nächste-arbeitspakete)

**Das Netz kann in diesem Labor mehrere getrennt gelernte Fähigkeiten zu einem eigenständig anwendbaren Kopf zusammenführen.** Das stärkste Ergebnis stammt aus [GM](PT11GM_RESULTS.md). In der Nachprüfung mit einer abweichenden Kompetenz je Geber löst der integrierte Kopf 3.550 von 6.144 neuen Aufträgen mit jeweils drei notwendigen Entscheidungen. Der lokale Kopf löst 2.623, einfaches Mitteln 2.243. Bei passenden Gebern bleibt der kleine Vorsprung gegenüber Mitteln unsicher. Ein eigener lokaler Lernstand ist für die Gewichtung wesentlich.

**Wie weit trägt das in der Sprache?** Der [Verbundversuch GO](PT11GO_RESULTS.md) nutzt Arbeitskopien des FT-Systems mit vier Tätigkeiten, eigenen bezahlten Fragen, teilweise beobachteten Folgen und neuen Prüfgegenständen. Die Übernahme einzelner Koeffizienten bringt in der zweiten Prüfung bei passendem Bedarf 119 Treffer mehr als lokales Lernen. Bei teilweise gestörten und unabhängigen Spendern gehen 43 bzw. zehn verloren. Gezielte eigene Prüfung vor der Übernahme ist der nächste Versuch. Keine produktive Änderung, kein Nachweis allgemeiner Sprachkompetenz oder einer Überlegenheit gegenüber einem gemeinsam trainierten Großmodell.

## Was entwickelt wurde

Die Messgrößen unterscheiden sich je Versuch. Ein Punktevorteil bei Ausgaben, einzelne Treffer und vollständig gelöste Aufträge dürfen nicht zusammengezählt werden. Die Einzelberichte enthalten Methoden, Vergleiche, Verweise auf Code und vollständige Startreihen.

| Stufe | Fähigkeit der Arbeitskopie | Stärkste Einschränkung |
|---|---|---|
| [GF](PT11GF_RESULTS.md) | Zwischen eigener Auskunft, dritter Stimme und Verzicht wählen | Die einfachere Auswahl nach Nutzen je Preis gewinnt 19 Punkte |
| [GG](PT11GG_RESULTS.md) und [Sprachversuch GG2](PT11GG2_RESULTS.md) | Frühe und späte Käufe über Aufgaben planen und verdeckte Folgen auswerten | Neuplanung verliert gegen den festen gemeinsamen Plan. Die beste Deutung hängt von der Verteilung ab |
| [GH](PT11GH_RESULTS.md) | Mehrere Fachköpfe nach eigener Erfahrung beteiligen | Bei verwandten Quellen nur sieben zusätzliche Lösungen durch die Gruppierung nach Herkunft |
| [GI](PT11GI_RESULTS.md) | Zuständigkeiten und Lernstände über Prozessabbrüche hinweg verwalten | Ein aktueller, vertrauenswürdiger Hoststand bleibt nötig |
| [GJ](PT11GJ_RESULTS.md) | Pro Linie aus dem Aufgabenerfolg zwischen Teilen und Zusammenführen wählen | Eine einfache Einzelwertung bleibt in der Wechselwelt 13 Aufträge vorn |
| [GK](PT11GK_RESULTS.md) | Eigenen Unterricht gezielt verteilen | Bei ungleichem Bedarf −3 und +63 gegenüber bedarfsgewichteter Unsicherheit |
| [GL](PT11GL_RESULTS.md) | Quellen aus verspäteten eigenen Ergebnissen neu bewerten | Bei Wechsel 310 Punkte weniger als kumuliertes Lernen |
| [GM](PT11GM_RESULTS.md) | Beiträge in einem gemeinsamen Kopf ohne laufende Spender anwenden und nach Entzug neu aufbauen | Gemeinsame numerische Merkmale und getrennte Revisionsdaten nötig |
| [GN](PT11GN_RESULTS.md) | Beobachtete Erträge über mehrere Werkstätten neu deuten | Kurzes Gedächtnis verliert nach dem Wechsel 152 Treffer gegen unverändertes GG2 |
| [GO](PT11GO_RESULTS.md) | GG2, GK, GH und GM zu einer selektiven Entscheidung je Tätigkeit verbinden | Die Richtung des Vorteils ist bei gemeinsam gestörten Quellen instabil |

Die ursprünglichen drei Arbeitspakete werden in zehn Stufen untersucht. GG2 bezeichnet die zweite Teilfrage von GG. Die zusätzlichen Nachprüfungen in [GG und GO](PT11GG_GO_REPEAT_PLAN.md) sowie [GM](PT11GM_REPEAT_PLAN.md) nutzen neue Starts und unveränderte Lernverfahren. Zu jedem Hauptversuch gab es einen Vorabplan. Alle zugehörigen Commits stehen im [Verzeichnis](evidence/pt11/social11gf/index.json). Die ergänzende knappe Budgetgrenze in GF ist eine nachträgliche Diagnose.

## Reproduzieren

Aus einem vollständigen Checkout dieses Zweigs im Repository-Verzeichnis ausführen. Für die archivierten Messungen genügt zunächst die Python-Standardbibliothek. Getestet mit Python 3.12.16. Der erste Befehl überprüft Längen, Prüfsummen, Modulbestand und zwölf getrennte Auswertungen. Der zweite kontrolliert, dass die Prüfungen auch ohne Python-Assertions greifen.

```bash
d=docs/evidence/pt11/social11gf
python -B -I -S -W error "$d/verify.py"
python -B -I -S -O -W error "$d/verify.py"
```

Für den Nachbau mit echten Lern- und Anwendungswegen Python 3.12 und NumPy 2.3.5 verwenden. Für die umfassende PT11-Regression zusätzlich die [CI-Umgebung](../.github/workflows/pt11bc-check.yml) einschließlich Bild- und Videoabhängigkeiten einrichten. Die folgenden Befehle gelten für Bash. Die Skripte ersetzen keine Messdateien. Ein abweichendes Ergebnis beendet den Vergleich mit Fehler.

```bash
export PYTHONPATH=src:scripts:tests PYTHONUTF8=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
d=docs/evidence/pt11/social11gf
python -B -W error "$d/reproduce.py"
python -B -W error -m unittest $(cat "$d/regression.txt")
python -B -m unittest discover -s tests -p 'test_*11*.py'
```

Für einen einzelnen Pfad beispielsweise `python -B -W error docs/evidence/pt11/social11gf/reproduce.py fused11gm repeat11gm`. Der Nachbau startet bis zu vier getrennte Prozesse parallel. Es gibt keine Downloads und keine schreibende Verbindung zur aktiven Population. Die vollständige Studio- und Browserprüfung benötigt den im Workflow bezeichneten früheren Studio-Stand. Kein neuer Lauf auf Strix Halo.

## Prüfstand

| Prüfung | Beobachtung |
|---|---|
| [GitHub-Zwischenstand](https://github.com/Griggelor/VibeWeights/actions/runs/52623240512) | 2.431 PT11-Tests in 225,769 s, Studio erfolgreich |
| [GitHub-Endstand](https://github.com/Griggelor/VibeWeights/actions/runs/52623793471) | 2.480 PT11-Tests in 240,333 s. Dazu Studio und Browser mit sieben und drei Tests sowie erneuter Abgleich früherer Verfahren |
| Neue Module lokal | 76 Tests in 20,626 s. Die sechs im Zwischenlauf fehlgeschlagenen Typprüfungen sind enthalten |
| [Lokaler Bestand](evidence/pt11/social11gf/regression.txt) | 274 Module mit 1.506 Tests in 337,630 s, Warnungen als Fehler. Überschneidet sich mit GitHub |
| Nachbau | 13 Dateien in 268,454 s und zusätzliche GM-Nachprüfung in 34,864 s. Alle 14 bytegleich. Unterschiedliche Parallellast |
| Unabhängige Auswertungen | Regulär 100,458 s und mit Optimierung 101,117 s. Alle 14 Berichte geprüft. Je eine Veränderung in jeder Messdatei und in der Testliste wurde abgewiesen |

Der einzige bekannte Warnhinweis im Studio-Abruf betrifft die veraltete Verwendung von Node `Buffer()` im Download-Schritt. Alle Prüfungen des Artefakts wurden ausgeführt. Die Prüfer können keine gemeinsame falsche fachliche Annahme der Simulation ausschließen. [Grenzen und Fehlerursachen](PT11GF_REVIEW.md) sowie [Übergabe](MODULAR_COMPETENCE_TRANSFER.md#einstieg-für-den-nächsten-chat) für die nächste Runde lesen.
