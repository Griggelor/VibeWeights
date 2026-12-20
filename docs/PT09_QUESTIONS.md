# PT09 · Fragewahl in isolierten Gegenwelten

Die Versuchsvorbereitung ist unter `1b464e70` registriert. Sie prüft die Auswahl einer einzigen Beobachtung, nicht dauerhaftes Lernen. Jede Strategie startet pro Welt neu. ein abgetrennter Oracle hält Regel und Transferfälle zurück. Die Auswahl sieht nur explizite Hypothesen und ihre Vorhersagen. Die Implementierung liest und verändert weder reale Wissensbestände noch andere Sitzungen. `world_belief` wird bewusst nicht angeschlossen: diese Vorstudie erzeugt keine autorisierten Revisionen und keine echten Quellen.

## Vorab festgelegt

128 Welten: je 32 mit trennender, ohne trennende, mit außerhalb des Paars liegender Regel sowie mit zurückgehaltener oder widersprüchlicher Antwort. Seed 90209, Bootstrap-Seed 90210, 2000 Bootstrap-Stichproben, 30 Sekunden Zeitgrenze. Regeln, Namenszuordnung und Reihenfolgen sind variiert. Jede Strategie erhält dieselben Fälle und maximal eine Beobachtung. die direkte Kontrolle bekommt genau das Resultat der Informationsstrategie als Unterricht. Dessen Vorbereitungskosten werden separat ausgewiesen. Die feste Heuristik wählt die erste Frage mit unterschiedlichen Vorhersageverteilungen, Zufall wählt gleichverteilt. die Prüfstrategie maximiert erwartete Entropiereduktion. Gleichstände folgen der vorgegebenen Reihenfolge.

Primär ist der Anteil trennender Fragen über alle begonnenen Welten mit möglicher Trennung, einschließlich eventueller Abbrüche. Gepaarte Unterschiede und Perzentilintervalle beziehen sich auf Welten. Die Welten teilen Erzeugungsschablonen. die Intervalle sind rein deskriptiv und keine unabhängigen Generalisierungsbelege. Der Vergleich mit der festen Heuristik ist wesentlich. ein Vorteil gegenüber Zufall allein belegt keine bessere Strategie. Sekundär zählen vollständig richtige Transferfälle, richtige und falsche einzelne Vorhersagen, Enthaltungen, Konflikte, fehlende Antworten, Beobachtungen, Hilfe und Auswahlaufwand. Es gibt keine nachträgliche Erfolgsschwelle. Ein Gleichstand mit der festen Heuristik ist ein möglicher Funktionstest.

Zwei zurückgehaltene Interventionen bilden die Transferprobe. eine Antwort erfordert mindestens 0,95 Vorhersagewahrscheinlichkeit. Fehlende oder widersprüchliche angeforderte Beobachtungen erzwingen Enthaltung. Ohne Beobachtung wird die ursprüngliche Unsicherheit verwendet. Außerhalb des Modellpaars kann ein Modellirrtum unsichtbar bleiben: falsche Sicherheit wird deshalb separat gezählt. Enthaltung ist nicht pauschal als richtig zu werten. Die Ergebnisse enthalten die Hypothesenvorhersagen, Auswahl, Antwortquelle, Konfliktstatus, Kosten und Transferurteile, aber keine tatsächliche Regel als Eingabe für den Selektor. Prüfung und Übung teilen keine Interventionskennungen.

Ausführen: `PYTHONPATH=src python -m unittest discover -s tests -p test_questions09.py` und `python scripts/trial_questions09.py`. Das Skript schreibt deterministisches kompaktes JSON auf stdout, einschließlich SHA-256 der vollständigen Falldaten. `--cases` gibt diese Falldaten zusätzlich aus. Auf Plattformen ohne `signal.alarm` muss die Zeitgrenze extern überwacht werden. Die Auswahl erhält eine vor der Beobachtung protokollierte Kopie ausschließlich mit Kandidatenprognosen. Der Zusatztest für eine nicht erkennbare Außenregel zeigt, dass trotz passender Beobachtung eine selbstsichere falsche Transfervorhersage möglich ist. Unnötige Beobachtungen und Auswahlkosten in Welten ohne trennende Frage werden getrennt gezählt. Die Bootstrap-Intervalle erfassen nicht die Unsicherheit über neue Aufgabenfamilien, und die simulierten einfachen Modelle sind kein Beleg für autonome Weltbildung oder Fähigkeitserwerb.

## Ergebnis der ersten registrierten Serie

[Auswertung](evidence/pt09/questions09.json) · [Fragewahl](../src/vibeweights/questions09.py) · [Versuchsprogramm](../scripts/trial_questions09.py)

| Strategie | Trennende Fragen von 96 möglichen | Beide Folgeproben richtig von 128 | Eigene Kandidatenbewertungen |
|---|---:|---:|---:|
| Ohne Beobachtung | 0 | 0 | 0 |
| Zufall | 67 | 25 | 0 |
| Erste trennende Frage | 96 | 32 | 223 |
| Erwarteter Informationsgewinn | 96 | 32 | 384 |
| Direkter Hinweis auf dieselbe Frage | 96 | 32 | 0 plus 384 zur Vorbereitung |

Die Informationsstrategie gewinnt gegenüber Zufall 30,21 Prozentpunkte bei der Fragewahl. Das deskriptive Intervall reicht von 21,88 bis 39,58 Punkten. Gegenüber der festen Auswahl beträgt die Differenz null. In 32 Welten ohne unterscheidbare Prognosen verbrauchen alle fragenden Verfahren eine vermeidbare Beobachtung. Bei der Informationsstrategie sind 64 Einzelantworten richtig, 192 bleiben offen. In 48 Fällen widerspricht die Beobachtung beiden Hypothesen und in 16 bleibt eine angeforderte Beobachtung aus. Die dritte Regel war hier bei einer trennenden Frage sichtbar. Der negative Zusatztest zeigt, wie eine unerkannte dritte Regel zu 100 Prozent Modellvertrauen bei falscher Folgeantwort führen kann.

Für das einfache Paar ist die feste Auswahl günstiger. Die nächste unabhängige Serie sollte mehrere plausible Modelle, verdeckte Gegenbeispiele und eine ausdrückliche Stoppentscheidung für Fragen ohne Informationsgewinn enthalten. Den Aufgabengenerator erst an nachweisbarem Transfer nach identisch teuren Probeupdates messen.
