# PT03 · Die Regelauswahl funktioniert, der Erwerb in Phi scheitert

20. Dezember 2026 · [Vorprüfung](PT03_SCOPE_RESULTS.md) · [Prüfplan](PT03_TRANSFER.md) · [PR #912](https://github.com/Griggelor/VibeWeights/pull/912) · [Originalversuch](https://github.com/Griggelor/VibeWeights/actions/runs/50610663989) · [Rohdaten](evidence/transfer03/) · [Analyse der Lernschritte](PT03_DIAGNOSIS.md)

**STOP_PRACTICE.** Beide Varianten scheitern an den bereits geübten Fragen. Keine Entwicklungs-, Kalibrierungs- oder Abschlussfrage wurde dem Modell vorgelegt. Es gibt keine Übernahme in die Population.

Die vorangegangene [Regelauswahl](PT03_SCOPE_RESULTS.md) löst in jeder Reihenfolge 16/16 Anwendungen. Hier sollen die Gewichte allein die Zuordnung liefern. Ein Paar zählt erst, wenn derselbe Gegenstand in zwei Welten die beiden entgegengesetzten Antworten erhält. Die neue Vorprüfung hebt den alten PT02-Abbruch nicht auf.

| Zustand ohne Regeltext | Drachen | Truhen | Vollständige Paare | Kontrollen je Familie |
|---|---:|---:|---:|---:|
| Unverändertes Phi | 0/8 | 0/8 | 0/8 | 5/5 |
| Kreuzentropie (CE) | 4/8 | 0/8 | 0/8 | 5/5 |
| CE mit Kontrast | 0/8 | 0/8 | 0/8 | 5/5 |

Vor dem Training war Enthaltung bei allen 16 ungeklärten Anwendungen ausdrücklich richtig. Beide Läufe dieser Referenz und die getrennten Kontrollfälle stimmen. Nach 16 Schritten je Variante sagt der CE-Nachkomme bei Drachen fünfmal Blue und dreimal Unknown, bei Truhen dreimal Steel und fünfmal Unknown. Der andere Nachkomme gibt bei allen Anwendungen Unknown aus. Pro Familie waren vier richtige Paare ohne Verlust und alle fünf Kontrollen erforderlich. Die beiden Ankerfragen sind familienübergreifend gleich. Deshalb sind es 24 verschiedene Anfragen je Modellzustand.

## Nachrechnung

Der [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50610663989) gehört zu `df90eeb06f8ec82adafbbe46700fb6f12426a9e8`. Der [Folgecommit](https://github.com/Griggelor/VibeWeights/commit/635ac380c4ac239054a75465a6a3b2affc51062b) korrigierte die Prüfsummenpfade unter Windows und begrenzte den Modelllauf auf neu eröffnete Entwürfe. Er änderte kein Lernziel. Alle vier [CPU-Jobs](https://github.com/Griggelor/VibeWeights/actions/runs/50611629517) bestanden jeweils 1.440 Tests.

Der [Offline-Prüfer](../scripts/check_transfer03.py) prüft den Datenbestand der Vorprüfung, die Trainingsbeispiele, Fragen, Modellkennungen und Antwortgrenzen und berechnet die Bewertungen und die Abbruchentscheidung neu. Vom Projektstamm mit Python 3.12 ausführen.

```sh
python scripts/check_transfer03.py
python scripts/diagnose_transfer03.py
python -m unittest discover -s tests -p 'test_*transfer03.py'
```

Das [Manifest](evidence/transfer03/manifest.json) enthält die SHA-256-Werte der elf unveränderten Ergebnisdateien und die GitHub-Metadaten aller zehn ZIPs. Die ZIP-Prüfsummen gelten für die Originalarchive. Bei der Übernahme wurden die sechs einzeln heruntergeladenen Repliken byteweise verglichen und die gemeinsamen Dateien des Trainings mit dem Endergebnis abgeglichen. Der Prüfer unterstützt dazu zusätzlich `--incoming PFAD` mit entpackten Unterordnern parent-a, parent-b, ce-a, ce-b, contrast-a, contrast-b und transfer03-fit. Wiederholungen derselben Fragen liefern keine zusätzlichen unabhängigen Fälle.

Die ursprünglichen GitHub-Artefakte laufen am **20. März 2027 um 10:00 UTC** ab. Die Modellgewichte bleiben getrennt von Git. Die archivierten JSON-Dateien genügen zur Prüfung der Bewertungen, für neue Modellaufrufe werden zusätzlich der fixierte Phi-Checkpoint und die jeweiligen Gewichtsänderungen benötigt.

## Festgelegte Anschlussdiagnose

Der [Messprozess](../scripts/native_trace03.py) lädt die drei Zustände ohne Training. Nur die 16 bereits geübten Anwendungen sind zulässig. Jede freie Antwort muss einschließlich Token und Eingabehash mit dem Original übereinstimmen. Für beide Zielwörter in kleiner und großer Schreibweise und Unknown werden der Rang des ersten Tokens und die Log-Wahrscheinlichkeit der vollständigen Folge einschließlich Ende gemessen. Die fünf besten ersten Tokens zeigen weitere Konkurrenz. Zusätzlich wird für beide Nachkommen die Wirkung des Deltas auf die Projektion am letzten Eingabetoken pro Fall verglichen. Ein zweiter Prozess muss den ganzen Bericht wiederholen. Keine neue Modellwahl, Optimierung oder nachträgliche Änderung der freien Wertung.
