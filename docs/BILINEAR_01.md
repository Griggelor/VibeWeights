# Isolierter parametrischer Experte · vorab festgelegter Versuch

Eigenständige technische Prüfung mit ausschließlich synthetischen ganzzahligen Eingaben. Kein Zugriff auf die vorbereiteten PT01-Aufgaben. Phi bleibt unberührt. Es gibt sechs Welten und sechs Symbole, je Kombination eine binäre Kategorie. Der Lernende erhält nur zwei Indizes und beim Training ein Vorzeichen. Er hat zwölf FP64-Parameter, je einen Faktor pro Welt und Symbol. Das Produkt ist der Logit. Bei Betrag unter eins oder unbekannter Identität enthält er sich. Der strukturelle Rang eins ist eine starke Annahme. Der Versuch ist keine Messung freien Sprachverständnisses.

Zwei Aufgaben sind mit dem Modell exakt darstellbar. Eine dritte enthält einen absichtlich nicht separierbaren Teilblock. Fünf feste Initialisierungen je Aufgabe. Kein Seed wird verworfen. 24 von 36 Paaren dienen der Übung. Die Hauptmessung umfasst zwölf nie trainierte Kombinationen beider bereits bekannter Identitäten. Jede Zeile und Spalte behält zwei Kombinationen zurück. Ein reiner Speicher einzelner Paare hätte dort keine Einträge.

1. Untrainierter Zustand und unveränderte Kopie. 240 gemeinsame Schritte der logistischen Verlustfunktion mit voller Charge und Lernrate 0,5. Kein Abbruch oder Auswählen eines Zwischenstands anhand der Prüfantworten.
2. Danach wird die Regel der Welt 0 umgekehrt. Je 40 gleich teure Schritte mit deren vier bereits gezeigten Paaren. Ein Arm aktualisiert auch die Symbolparameter, der andere ausschließlich den Parameter von Welt 0. Zwei weitere Kombinationen der Welt 0 bleiben ungesehen. Alle 30 Paare anderer Welten dienen der Retentionsmessung.
3. Der lokale Widerruf setzt den Faktor der Welt 0 auf null. Das ist eine explizite technische Operation. Andere Faktoren müssen unverändert bleiben. Neue Vorhersage in einem getrennten Prozess aus den gespeicherten Gewichten. Das Eingabegitter enthält keine Zielwerte. Die Auswertung liest die Sollwerte separat.

Die Auswertung berichtet alle Starts einschließlich Fehlschlägen und vergleicht Anzahl korrekter Antworten mit der Zahl tatsächlich geänderter Antworten. Zahlen über mehrere Seeds sind keine unabhängigen neuen Aufgaben.

## Nachanalyse zur Kapazität

Ein zweiter Faktor verdoppelt die Parameter von 12 auf 24. Gleiche Übungspaare, Initialisierung der ersten Komponente, Schrittzahl, Schwelle und Lernrate. Vergleich je Seed mit der ursprünglichen Implementierung. Nur eine nachträgliche Diagnose an denselben Aufgaben. Keine Änderung der Erstwertung.

## Gemessen am 19.12.2026

Beide darstellbaren Aufgaben lösen in fünf Starts jeweils alle 24 Übungs- und 12 neuen Paare. Nach Korrektur lösen beide Arme jeweils die zwei neuen Kombinationen der geänderten Welt und alle 30 übrigen Fälle. Es gibt hier keinen Retentionsvorteil des lokalen Arms. Beim Widerruf geben die sechs Anfragen der betroffenen Welt keine Klasse mehr zurück. Die 30 anderen Antworten bleiben unverändert.

| Seed | Ausnahme Rang 1 Übung | Rang 1 neu | Rang 2 Übung | Rang 2 neu | Geänderte Fremdantworten gemeinsam / lokal |
|---|---:|---:|---:|---:|---:|
| 11 | 14 | 6 | 24 | 11 | 5 / 0 |
| 23 | 12 | 3 | 24 | 8 | 9 / 0 |
| 37 | 14 | 7 | 24 | 12 | 4 / 0 |
| 53 | 16 | 6 | 24 | 9 | 1 / 0 |
| 71 | 14 | 6 | 24 | 10 | 3 / 0 |

Im Ausnahmefall erreicht Rang 1 auf den zwölf neuen Kombinationen im Mittel 5,6 Treffer, Rang 2 erreicht 10,0. Die restlichen Rang-2-Antworten sind Enthaltungen. Der Korrekturvergleich betrifft nur Rang 1. Dort ändern gemeinsame Updates auch andere Vorhersagen. Nicht jede Änderung ist ein Verlust. Die lokale Variante verhindert diese Änderungen durch eingefrorene Symbolfaktoren, kann aber vorhandene Fehler in anderen Welten nicht verbessern. Beide Darstellungsgrenzen und die gemeinsame Aufgabenkonstruktion begrenzen die Aussagekraft.

Reproduktion mit python scripts/bilinear_trial.py --output NEUER_ORDNER und python scripts/factor_capacity.py. Die Tests prüfen eine numerische Ableitung, unabhängigen Neustart, unveränderte Parameter und exakte Vorhersagegleichheit der Rang-1-Referenz.
