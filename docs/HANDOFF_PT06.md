# VibeWeights · Übergabe PT05 und PT06

20. Dezember 2026 · [Entwurf #916](https://github.com/Griggelor/VibeWeights/pull/916) · [Anleitung](PT06_START.txt) · [Roadmap](ACTIVE_ROADMAP.md) · [Vorherige Übergabe](HANDOFF_PT04.md)

## Wiederaufnahme

Ausgangsstand ist [#915](https://github.com/Griggelor/VibeWeights/pull/915) auf [9066a71e](https://github.com/Griggelor/VibeWeights/commit/9066a71e4b47eb60196d73722f4160eace744dbf). Der Zweig `research/pt05-learn-links` enthält den vollständigen Entwurf. Der PR dokumentiert den Auslieferungscommit, die endgültigen CI-Läufe und die ZIP-Prüfsumme. Die stabile Versionsnummer, main, die produktive Population und das bestehende SQLite-Journal bleiben unverändert.

- [PT05](PT05_RESULTS.md) hat die Auswahl einer zweistufigen Kette aus vier festgelegten Möglichkeiten in beiden Aufgaben gelernt. Mehrdeutige Einzelbeispiele können gemeinsam entscheidend sein. Der Gegenversuch, die widerrufenen Fälle und der PT04-Vergleich bleiben erhalten.
- [PT06](PT06_RESULTS.md) hat einen getrennten deutschen Dialog. Die Grammatik wird von Hand erweitert. Zwei unabhängige Prüfungen verfehlten die vorab gesetzten Schwellen. Alle 36 inzwischen bekannten Formulierungen sind reproduzierbar korrigiert. Diese Korrekturen liefern keinen neuen Blindnachweis. Das nächste Sprachziel bleibt offen.
- Der vorherige [Phi-Versuch](PT03_NATIVE.md) bleibt bei STOP_PRACTICE. Kein neuer Trainingslauf, kein Wechsel des Basismodells. Die aktuellen Lernergebnisse betreffen einen kleinen Experten mit eigener Zuordnung und Auswahl.

## Das portable Paket ist der Standard für Nutzertests

Testpakete für den Nutzer als in sich geschlossene Windows-x64-Umgebung liefern. Python, benötigte Module und Lizenzen liegen im ZIP. Keine separate Python-Installation, keine Abhängigkeit von pip, keine Einrichtung beim Start. Mitgeliefert werden die deutsche Anleitung, eine temporäre Übung, der persönliche Lernmodus, ein Selbsttest und beide früheren Vergleichsmodi. Alle lernen lokal. Nur START.cmd speichert im Paketordner. Die ZIP-Datei vor dem Start vollständig entpacken.

Der [Builder](../scripts/build_portable05.py) und der [Einstieg](../scripts/portable05.py) behalten ihre ursprünglichen Dateinamen. Das aktuelle Paket heißt VibeWeights-PT06-Windows-x64.zip. Für den Bau lädt der Builder ausschließlich die auf [Python.org](https://www.python.org/downloads/release/python-31411/) veröffentlichte Windows-x64-Distribution 3.14.11 und prüft SHA-256 `52b9775fe08eb7344068fb2ea161482cd78fdccbbe921603271cd60aaaec5964`. Ein vorhandenes Archiv kann mit `--python-zip` übergeben werden. Die [Windows-Prüfung](../.github/workflows/portable05.yml) arbeitet nach dem Entpacken mit einem auf System32 beschränkten Suchpfad. Sie prüft Interpreter und Architektur, echte Startdateien, getrennte Welten, Neustart, unveränderte Daten nach Übung und Selbsttest sowie beide Vergleichsmodi. Dies ist keine physische Prüfung auf dem Zielrechner.

```sh
python scripts/build_portable05.py
python scripts/trial_links05.py
python scripts/cross_links05.py
python scripts/trial_dialogue06.py
python scripts/holdout06.py
```

## Offene Arbeit

Vor der nächsten Sprachprüfung einen tatsächlich neuen Testbestand von Formulierungen aufbauen. Ablehnungen, unsichere Vorschläge und fachlich falsche Übernahmen separat zählen. Für reale Tests nur ausdrücklich bereitgestellte, anonymisierte Dialoge verwenden. Die portablen Lernstände werden nicht übertragen. Engpässe im Unterricht zuerst im Dialog und dann in der Verknüpfung lokalisieren. Langzeittests und Einbindung in die Population bleiben getrennte nächste Schritte.
