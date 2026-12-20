# VibeWeights · Übergabe nach der Diagnose von PT01

> **Aktualisierung vom 20. Dezember 2026.** Die [aktive Roadmap](ACTIVE_ROADMAP.md) ersetzt die damalige Empfehlung zum parallelen Modellversuch. Der [Entscheidungsvermerk](LEARNING_DECISION_08.md) begründet den Vorrang für das Lernen. Der folgende Stand bleibt als historische Referenz erhalten.

**Fortsetzungspunkt ist dieser Dokumentationszweig auf Basis von [#906](https://github.com/Griggelor/VibeWeights/pull/906).** Ausgangspunkt war die [Übergabe nach PT01](HANDOFF_PT01.md). Beide Entwürfe bauen auf diesem Stand auf. Keine Änderung an main, keine neue Parameteroptimierung, keine produktive Aufnahme. Die bisherige Kalibrierung und die Abschlussfragen wurden keinem Modell vorgelegt.

## Entscheidungen

1. **[Erwerb und Ausgabe](PT01_DIAGNOSIS_RESULTS.md)**. Bereits die wörtlichen Übungsfragen ergeben je eine konstante Antwort pro Familie. Das gilt auch bei separater Änderung von Namen und Satzbau. Der Trainingsfehler sank, weil die Ausgabe auf die beiden Wörter pro Familie konzentriert wurde. Die richtige Auswahl innerhalb des Paares wurde gemessen an der bedingten Kreuzentropie schlechter. Technische Wiederherstellung und Verifikation sind gelungen, die fachliche Entscheidung STOP_DEVELOPMENT bleibt bestehen.
2. **[Modellwahl](DIALOGUE07_RESULTS.md)**. Phi bleibt Referenz. Qwen besteht beide PT01-Ausgangsprüfungen und zeigt einen konkreten Vorteil bei fremder Evidenz. Im deutschen Dialog ergeben sich 12/18 für Phi, 11/18 für Qwen und 5/18 für Granite. Beide Vergleichsmodelle verfehlen die Widerrufsfälle. Für Qwen folgt als Vorschlag ein begrenzter Test als zusätzlicher Experte mit neuer Gegenprobe.
3. **[Roadmap](ROADMAP_AFTER_PT01.md)**. Zuerst die Kette vom freien Gespräch zur richtigen aktuellen Evidenz über Sitzungswechsel prüfen. Den zusätzlichen sozialen Nutzen anderer Modelle paarweise testen. Bei einer neuen parametrischen Hypothese Gegenwelten, richtige Enthaltung und unveränderte Nebenfähigkeiten gesondert absichern. Der [Einstieg der aktiven Roadmap](ACTIVE_ROADMAP.md) verweist auf diesen Stand. Die historische Chronik bleibt erhalten.

## GitHub und Prüfstand

| Entwurf | Stand | CPU-Matrix | Native Läufe |
|---|---|---|---|
| [#905](https://github.com/Griggelor/VibeWeights/pull/905) | [92ddf77250](https://github.com/Griggelor/VibeWeights/commit/92ddf77250974d2169b942e031dd218da92b4f97) | [1.403 Tests je Job](https://github.com/Griggelor/VibeWeights/actions/runs/50547429125) | [Ausgangsmodell, Nachkomme, Granite](https://github.com/Griggelor/VibeWeights/actions/runs/50547429235) |
| [#906](https://github.com/Griggelor/VibeWeights/pull/906) | [21d0e519c6](https://github.com/Griggelor/VibeWeights/commit/21d0e519c6538839f958005e0b875281aabd1cb7) | [1.405 Tests je Job](https://github.com/Griggelor/VibeWeights/actions/runs/50547691086) | [Drei deutsche Dialogvergleiche und Qwen auf PT01](https://github.com/Griggelor/VibeWeights/actions/runs/50547691378) |

Alle acht CPU-Jobs mit Ubuntu und Windows, Python 3.12 und 3.13 erfolgreich, jeweils zwei Warnungen. Die sechs Modellarme umfassen jeweils einen frischen Modellaufbau und wird nach erneutem Laden separat wiederholt. Die Prüfungen auf dem anschließenden Dokumentationszweig erfolgten lokal. Beide Modellfamilien aus dem früheren Lader behalten ihre festen Revisionen. Für Qwen sind alle drei Gewichtsdateien und die Revision vor dem Lauf festgelegt. Parallel ausgewertet wurden die bisherige Roadmap und die vorhandenen Modellversuche. Die Entscheidung stützt sich auf die neuen direkten Messungen und die Kontrolle der Einzelergebnisse.

In den neuen Läufen wurden 246 Antworten erzeugt und 246-mal in einem zweiten Prozess wiederholt. Davon entfallen 80 Erstgenerierungen auf die Phi-Diagnose, 112 auf die PT01-Vergleiche mit Granite und Qwen und 54 auf die deutschen Dialoge. Die bereits vorliegenden PT01-Referenzantworten von Phi sind in diesen 246 nicht mitgezählt.

## Messdaten und Reproduktion

[Manifest](evidence/round07/manifest.json) mit Workflow- und Artefakt-IDs sowie ZIP- und Dateiprüfsummen. [Archiv](evidence/round07/) mit Rohantworten, Tokenfolgen, Modellidentitäten, numerischen Diagnosen, Wiederholungsnachweisen und semantischer Einzelwertung. Die Gewichtsdateien bleiben außerhalb des Git-Verlaufs. Das Delta für einen neuen nativen Versuch ist laut Actions bis zum 19. März 2027 im [ursprünglichen Trainingslauf](https://github.com/Griggelor/VibeWeights/actions/runs/50533512580) verfügbar. Das Archiv reicht für die Nachrechnung der Ergebnisse ohne erneute Modellausführung aus.

Mit Python 3.12 im Repository ausführen.

```sh
python scripts/check_round07.py
```

Der [Prüfer](../scripts/check_round07.py) prüft alle Archivdateien, bindet die Fragen an das vorab festgelegte Material und vergleicht die früheren Phi-Entwicklungsantworten einschließlich Tokens. Er berechnet die Einwortwertung, die Zerlegung des Verlusts und die paarweisen Gewinne und Verluste neu. Bei freien deutschen Texten überprüft er Bindung und Zählung der dokumentierten semantischen Urteile. Die Urteile selbst erfordern eine inhaltliche Prüfung. Die sechs Wiederholungen belegen technische Reproduzierbarkeit derselben Aufgaben. Sie vergrößern nicht die Zahl unabhängiger Situationen.
