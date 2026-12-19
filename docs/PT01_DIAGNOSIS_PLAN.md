# PT01 · Diagnose des vorhandenen Nachkommen und Vergleich mit Granite

Vorab festgelegt auf dem [Stand nach PT01](HANDOFF_PT01.md). Ziel ist, die Ursache der konstanten Klassenantworten einzugrenzen und die Wahl des Elternmodells zu überprüfen. Der ursprüngliche Entwicklungsstopp bleibt bestehen. Kein Lernen, kein Zugriff der Inferenz auf Kalibrierung oder Abschluss, keine Aufnahme in die Population.

## Phi

Der [Lauf von PT01](https://github.com/Griggelor/VibeWeights/actions/runs/50533512580) liefert die einmalig erzeugte Gewichtsänderung. Vor der Inferenz müssen Quelldateien, ursprünglicher Gesamtzustand, Delta-Datei, eingesetzte Projektion und gesamter Zustand des Nachkommen mit den gespeicherten Prüfsummen übereinstimmen. Jedes Modell läuft separat. Ein frischer Prozess muss alle Ausgaben und Messwerte exakt wiederholen.

Pro Modell 40 verschiedene Fragen, Greedy mit 24 Tokens und identischer Vorlage wie zuvor. Kein Regeltext. Je acht Fragen in vier Stufen. Übungswortlaut, nur Objektname gewechselt, nur Satzvorlage gewechselt, beides gewechselt. In jeder Vierergruppe bleiben Welt, Merkmal und Sollklasse konstant. Hinzu kommen die sechs bekannten Fälle mit fehlender Evidenz sowie die beiden gemeinsamen Kontrollanker. Die früheren Entwicklungsantworten werden einschließlich Tokens verglichen.

Primär zählt die abgeschlossene freie Ausgabe nach bisheriger Wertung. Zusätzlich messen wir für beide Klassen und Unknown den Rang des ersten Tokens über das gesamte Vokabular, seine Wahrscheinlichkeit und die vollständige bedingte Logwahrscheinlichkeit einschließlich des ersten EOS aus der Modellkonfiguration. Die Klassen in Kleinschreibung entsprechen den Trainingszielen. Schreibweisen mit großem Anfangsbuchstaben werden separat protokolliert. Keine Normalisierung auf die drei möglichen Antworten. Die Wahrscheinlichkeit einer erzwungenen Tokenfolge ist von der freien Ausgabe zu unterscheiden. Bei verfügbarem KV-Cache wird vor jeder Fortsetzung auf die ursprüngliche Eingabelänge zurückgesetzt. Die letzte Eingabeposition vor der Antwort liefert zusätzlich die Richtung und Länge des lokalen Vektors Delta-W mal Aktivierung am Ausgang der letzten MLP-Projektion. Dieser Vergleich ist deskriptiv und erfasst keine vollständige Ursache.

Wenn schon der unveränderte Übungswortlaut nur eine Klasse je Familie erzeugt, liegt der Fehler spätestens im Erwerb oder der Ausgabeentscheidung. Wenn erst Namen oder Wortlaut den Erfolg verhindern, sind sie Kandidaten für ein Transferproblem. Kippen die Antworten bei fehlender Evidenz, ist ein Teil des Fehlers der Verlust von Enthaltung. Keines dieser Ergebnisse identifiziert allein eine Kapazitätsgrenze des Basismodells.

## Eingefrorene Vergleichsarchitektur

Granite 3.1 1B A400M Instruct ist als zweite native Architektur bereits im geprüften Lader verfügbar. Der Vergleich untersucht bei unverändertem Modell die identischen Eingabetexte von #900 ohne Regel, mit passender Regel sowie mit beiden Regeln in zwei Reihenfolgen. 72 Zeilen und 56 unterschiedliche Texte über beide Familien. Native Chatvorlagen, gemeinsame Greedy-Grenze von 24 Tokens, CPU BF16. Die Regeltexte werden aus dem Originalbericht entnommen, nur der Prompt wird dem Modell vorgelegt. Das ist ein Test mit expliziter Evidenz. Es findet kein Training von Granite statt.

Gleiche Ausgangshürde wie bei Phi. Je Familie blind höchstens 1/4 und 5/5 Kontrollen, mit passender Regel mindestens 3/4 und 5/5, mindestens zwei neue Treffer ohne Verlust. Zusätzlich beide Reihenfolgen getrennt berichten. Ein Erfolg rechtfertigt eine weitere Vorprüfung. Ein Wechsel erfordert belegten zusätzlichen Nutzen sowie einen eigenen geprüften Lernpfad. Die letzte Phi-Projektion darf nicht ungeprüft auf eine andere Architektur übertragen werden.
