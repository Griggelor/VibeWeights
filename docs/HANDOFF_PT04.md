# VibeWeights · Übergabe nach PT04

20. Dezember 2026 · [Unterricht starten](PT04_TRIAL.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Prüfung mit 64 Regeln](PT04_COUNTERFACTUAL.md) · [Phi-Diagnose](PT03_NATIVE.md)

**Fortsetzungspunkt ist dieser Dokumentationszweig auf Basis von [PR #914](https://github.com/Griggelor/VibeWeights/pull/914).** Alle vier Laufzeitmodule des Unterrichts sind unverändert gegenüber [492bfc65](https://github.com/Griggelor/VibeWeights/commit/492bfc65e251701a7d5615ac58e981fc35aceea4). Die Ergänzungen umfassen archivierte Messungen, ihre Auswertung, Paketbau und Prüfungen. Die Projektversion, der integrierte Zweig main und die produktive Population bleiben unverändert.

## Was wir wissen

1. **Auswahl und Anwendung.** Die [automatische Regelauswahl](PT03_SCOPE_RESULTS.md) über das Journal war in beiden Reihenfolgen erfolgreich. Sie verlangt eine explizit bestätigte Regel und eine bekannte Satzform.
2. **Gewichtslernen in Phi.** Auf [df90eeb0](https://github.com/Griggelor/VibeWeights/commit/df90eeb06f8ec82adafbbe46700fb6f12426a9e8) wurden vor dem Chatwechsel beide Modelle trainiert. 16 Schritte je Variante, 0/8 vollständige Übungspaare, alle Kontrollen erhalten. Die [Abschlussentscheidung](PT03_RESULTS.md) war im Ergebnisarchiv verfügbar und fehlte noch in der Roadmap. Beide Deltas und Projektionen wurden anhand der vier Dateiprüfsummen kontrolliert. Beim Rückwärtsrechnen der Modellwerte stimmten fünf Elemente nicht bitweise überein. Die [Prüfung der Vorwärtsrichtung](PT03_DIAGNOSIS.md) und die Rekonstruktion aus dem Originalcheckpoint klären die Identität. Die [neue Messung](PT03_NATIVE.md) lokalisiert alle 28 falschen Antworten am ersten Token. Der Kontrastterm verändert die Eingriffsrichtung, doch die freie Ausgabe bleibt bei Unknown.
3. **Kleiner Experte.** Im [deutschen Unterricht](PT04_TRIAL.md) führen Bestätigungen zu lokalen, analytisch bestimmten Gewichtsschritten. Eine neue Kombination kann durch zwei gelernte Zuordnungen beantwortet werden. Die Verkettung wird vom Programm vorgegeben. Der erste Test ergab 174/174 Antworten im Dialog und 72/72 nach Neustart. Weil nur sechs der zwölf ursprünglichen Endzielpaare gegensätzlich waren, wurde die Versuchsreihe getrennt ergänzt. In der [Gegenprobe](PT04_COUNTERFACTUAL.md) ergaben sich bei 16 durchgehend gegensätzlichen Paaren, vier Modellständen und zwei Reihenfolgen 384/384 Prüfungen im separaten Prozess. Diese Zahl enthält Wiederholungen.
4. **Praktische Grenze.** Die ZIP-Variante benötigt Python, aber keine weiteren Pakete. Sie verarbeitet getippte Beispielsätze. Die lokal installierte Anwendung kann zusätzlich das private SQLite-Journal verwenden. Der Nutzer bestätigt explizit. Ein Widerruf ändert die aktuelle Modellfassung, bereits ausgegebene Dateien bleiben unverändert. Kein automatischer Zugriff auf andere Gespräche, kein Mikrofoneingang und keine allgemeine Sprachkompetenz.

## GitHub und Prüfungen

| Arbeit | Stand und Nachweis |
|---|---|
| Ursprüngliche PT03-Vorprüfung und Gewichtslauf | [#911](https://github.com/Griggelor/VibeWeights/pull/911) und [#912](https://github.com/Griggelor/VibeWeights/pull/912) mit [Training](https://github.com/Griggelor/VibeWeights/actions/runs/50610663989) |
| Archiv, Auswerter, eingefrorene Messung | [#913](https://github.com/Griggelor/VibeWeights/pull/913) auf [90f8a693](https://github.com/Griggelor/VibeWeights/commit/90f8a69399a6a2b0b667c6e86e97f406891025b5) · [1.448 Tests je CPU-Job](https://github.com/Griggelor/VibeWeights/actions/runs/50620744533) · [Drei exakte Wiederholungen](https://github.com/Griggelor/VibeWeights/actions/runs/50620744575) |
| Prototyp und Journal | [#914](https://github.com/Griggelor/VibeWeights/pull/914) · [CPU-Matrix mit Journaltests](https://github.com/Griggelor/VibeWeights/actions/runs/50621456413) |
| Dokumentationsstand | 45 lokal ausgeführte Tests mit Python 3.12 einschließlich separater Archiv-, Gegenproben- und Pakettests. Die Journaltests benötigen die vollständige Projektinstallation. |

Die CPU-Matrix verwendet Ubuntu und Windows mit Python 3.12 und 3.13. Die unabhängigen CPU-Nachweise sind keine Abnahme der physischen Strix-Halo-Hardware. Eine Erweiterung des wiederverwendeten Messhelfers löste zusätzlich den [älteren PT01-Diagnoselauf](https://github.com/Griggelor/VibeWeights/actions/runs/50620744503) aus. Dort wurde kein Modell trainiert. Vier historische Workflow-Dateien melden weiterhin separate Push-Fehler ohne gestartete Jobs. Das betrifft granite-relation-qualification, granite-temporal-expert, contextual-local-activation und heterogeneous-social-experience. Diese Entwürfe bauen aufeinander auf und sind keine Freigabe zur Übernahme der gesamten Forschungsentwicklung in main.

## Wiederherstellung und Nachrechnung

Die beiden nicht eingecheckten Gewichtsarchive liegen als private Sicherung der Original-ZIPs vor. Die von GitHub gemeldete Frist für die ursprünglichen Artefakte ist der 20. März 2027. Die Sicherung enthält nur die beiden Projektionen und ihre Deltas, keinen vollständigen Phi-Checkpoint. Das [Manifest](evidence/transfer03/manifest.json) enthält alle Kennungen. Das ZIP zum Ausprobieren des Unterrichts enthält keine Phi-Dateien. Die zwei Archive sind unabhängig voneinander.

```sh
python scripts/check_transfer03.py
python scripts/review_native_trace03.py
python scripts/trial_lesson04.py
python scripts/counterfactual04.py
python scripts/build_classroom.py VibeWeights-PT04.zip
python VibeWeights-PT04.zip --save erste.json
```

Der lokal erstellte Unterrichtsdownload hat SHA-256 `714bce5680d22fe456416152fc822ef07934d0ba9a7605745c3fe2f8407ec028`. Der zweite lokale Bau lieferte dieselben Bytes. Die Prüfung umfasst das Speichern, Weiterlernen und erneute Öffnen zweier Versionen in einem von der Installation isolierten Python-Prozess.

**Nächster Versuch.** [PT05](ACTIVE_ROADMAP.md) soll prüfen, ob der Unterricht die Wahl der Verknüpfung selbst bestimmen kann. Den kleinen Experten als feste Kontrolle behalten. Nur die neuen Kompetenzen an frischen Fällen werten. Der Erwerb einer Regel durch Phi bleibt eine offene, separat zu prüfende Frage.
