# PT06 · Deutsch mit Rückfragen

20. Dezember 2026 · [Bedienung](PT06_START.txt) · [Lernmechanismus](PT05_RESULTS.md) · [Übergabe](HANDOFF_PT06.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Entscheidung.** Die korrigierte Fassung eignet sich zum Erproben des gesteuerten Unterrichts. Die Verallgemeinerung auf unbekannte Formulierungen bleibt offen. Beide unabhängigen Erstläufe verfehlten mindestens eine vorab festgelegte Schwelle. Ihre Eingaben sind durch die Nachbesserung zu Entwicklungsfällen geworden. Ein nachträglicher Gesamtsieg wäre irreführend.

## Was ein Nutzer ausprobieren kann

```text
Das Paket Mira trägt das Zeichen Stern.
Nord
Ja
Welches Zeichen hat das Paket Mira in Nord?
```

Der erste Satz löst die Rückfrage nach der Welt aus. Erst danach wird der konkrete Vorschlag angezeigt. Ja lernt das Zeichen, Nein verwirft den Vorschlag. Die Frage ergibt Stern. Mit einer neuen Eingabe während der Bestätigung verwirft PT06 den Entwurf. Eine spätere Zustimmung darf keinen alten Entwurf aktivieren. Korrekturen und Widerrufe benutzen dieselbe Freigabe. Die Welt wird bei jeder fehlenden Angabe erneut erfragt. Eine Erklärung ist mit dem Präfix `Erkläre: ` möglich.

Die Schicht übersetzt deutsche Satzmuster in dieselben typisierten Lektionen wie PT05. Die Bestätigung verändert die kleinen Speicher und gegebenenfalls die Auswahlmatrix. Namen werden normalisiert, aber nie durch Ähnlichkeit zusammengelegt. Die Grammatik ist von Hand programmiert. Es gibt keinen freien Sprachdecoder, keine Spracherkennung und kein Training der deutschen Grammatik. Nur einteilige Namen. Die Erkennung von Verneinungen und Mehrdeutigkeit bleibt auf die geprüften Formen beschränkt.

## Verlauf mit eingefrorenen Ständen

| Messung | Aussagen | Lehrbeispiele | Fragen | Insgesamt | Entscheidung |
|---|---:|---:|---:|---:|---|
| [Erster Blindlauf](evidence/pt06/first.json) auf [999732e2](https://github.com/Griggelor/VibeWeights/commit/999732e21b8a7780049106f28ba9d1dd3887791d) | 2/4 | 3/4 | 3/4 | 8/12 | Ziel verfehlt |
| [Wiederholung](evidence/pt06/replay.json) auf [269160d4](https://github.com/Griggelor/VibeWeights/commit/269160d42f88ebdd44423d85faaa797b9782f362) | 4/4 | 4/4 | 4/4 | 12/12 | Bekannte Fälle |
| [Neue unabhängige Prüfung](evidence/pt06/holdout.json) mit derselben Grammatik | 8/8 | 5/8 | 5/8 | 18/24 | Ziel je Kategorie verfehlt |
| [Wiederholung](evidence/pt06/holdout_replay.json) auf [665513e9](https://github.com/Griggelor/VibeWeights/commit/665513e955692f1de019dd5371d1c6272affbfc3) | 8/8 | 8/8 | 8/8 | 24/24 | Bekannte Fälle |

- [Erstes Protokoll](PT06_PROTOCOL.md) und [Aufgaben](https://github.com/Griggelor/VibeWeights/commit/92c5e5409bd2516af3c196c43ad70b91a3ea4707) wurden vor der Implementierung festgehalten. Ein unabhängiger Agent erstellte die Sätze ohne Einsicht in die Lösung. Die Entwicklung sah die Sätze erst nach dem Erstlauf. Vier Pflichtfälle und drei Sicherheitsfälle bestanden. PT05 mit kanonischen Sätzen erreichte 12/12. PT05 mit denselben neuen Formulierungen erreichte 0/12. Das ist eine für neue Satzformen konstruierte Auswahl.
- Fehler lagen bei einer umgestellten Besitzangabe, einer weiteren Formulierung für Spielzeug, einer Einbettung des Beispielmarkers und einer Ortsfrage. Der erste Umbau verallgemeinerte die Stellung der Eigenschaften, die Besitzverben, die Kennzeichnung von Beispielen und Zielangaben. Der erste Lauf protokolliert bei fehlendem Vorschlag nur den Fehler. Die Originaleingaben sind in der unveränderten Reihenfolge in [trial_dialogue06.py](../scripts/trial_dialogue06.py) erhalten.
- [Zweite Prüfung](PT06_HOLDOUT.md) mit einem weiteren Agenten auf einer [neuen Fallmenge](https://github.com/Griggelor/VibeWeights/commit/75e0bd86a80c32a9c3a6e0d637fb431418bd48c7). Die bekannte Grammatik war vor Erstellung dieser Fälle eingefroren. 24/24 kanonische PT05-Kontrollen und der mehrstufige Sicherheitsdialog bestanden. Die sechs fehlenden Antworten betrafen vorangestellte Ziele, die ausdrückliche Aufforderung zum Lernen, indirekte Fragen mit Verb am Satzende und eine weitere Ortsfrage. Alle sechs Sätze wurden abgewiesen. Es wurde keine falsche Zuordnung bestätigt.
- Die zweite Änderung trennt Aufforderung, Beispiel und Frage. Bei indirekten Fragen sind ausschließlich Fragen zulässig. Keine Beispiele werden stillschweigend aus einfachen Zielbehauptungen übernommen. Die erste Wiederholung blieb beim erneuten Lauf unverändert.
- Pro Kategorie und insgesamt waren jeweils mindestens 75 Prozent gefordert, dazu sämtliche Pflicht-, Sicherheits- und kanonischen Kontrollen. Die beiden Erstläufe betreffen unterschiedliche Versionen. Sie werden weder addiert noch als statistische Schätzung für beliebiges Deutsch verwendet. Weitere unabhängige Daten müssen vor dem nächsten Versuch getrennt werden.

## Reproduktion

```sh
python scripts/trial_dialogue06.py
python scripts/holdout06.py
python -m pytest -q tests/test_dialogue06.py
```

Der erste historische Lauf ist auf 999732e2 reproduzierbar, der zweite auf 75e0bd86. Beide liefern Exitcode 1, während die korrigierten Wiederholungen Exitcode 0 liefern. Die Prüfungen benötigen bei der zweiten Fallmenge aktives Python-assert. Keine Option `-O` benutzen. Auswertungen und Fehlerstände werden im Repository aufbewahrt. Neue Tests prüfen zusätzlich das Abbrechen alter Bestätigungen, fehlende Weltangaben bei acht Faktarten, sehr ähnliche Namen, Widerruf, Verneinungen und kalten Neustart.
