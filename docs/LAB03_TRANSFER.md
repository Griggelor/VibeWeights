# Lab 03 · Vorabprotokoll vom 19.12.2026

Ausgangspunkt ist #889. Das Modell bleibt eingefroren. Kein Journal, keine Updates, keine Freigabe. Jede Frage startet mit eigenem Kontext. Zwei Welten mit +1 bzw. −1 pro Takt, sechs Fälle und zwei Anweisungen ergeben 24 Generierungen plus erneute Ausführung in separaten Prozessen. Greedy, 96 neue Tokens, identischer Parent und CPU-Umgebung wie #889. Vor und nach dem Durchlauf wird der Parent-Hash geprüft.

## Messung

- Primär pro Anweisung zählen die vier Induktionsfälle (eine oder zwei Takte Demonstration, beide Vorzeichen). Jeder benötigt eine abgeschlossene, formatgerechte und richtige Antwort. Das neue Objekt startet bei 6 und durchläuft drei Takte. Erwartet werden 9 oder 3. Zählt das Modell die Änderung über zwei Takte als Änderung je Takt, wären 12 bzw. 0 charakteristische Fehler. Einzelne Treffer belegen keinen Mechanismus.
- Kontrollen getrennt ausweisen. Explizite Regel mit denselben Zielen, null Takte mit Ziel 6, fremder Raum und fehlende Beobachtung mit Ziel Unknown. Null und fehlende Evidenz sind identische Wiederholungen in beiden Welten. Vollständiger lokaler Erfolg verlangt alle Induktionsfälle und alle Kontrollen im selben Arm. Keine Auswahl des besseren Arms nach Sichtung.
- Direktantwort als einzelne Ganzzahl oder Unknown. Im zweiten Arm kurze Erklärung mit eigener Schlusszeile „Final: Wert“. Nach Trimmen äußerer Leerzeichen gelten die exakten Schreibweisen in scripts/lab03_transfer.py. Inhalt getrennt zählen, wenn ein nackter Wert oder eine eindeutige Schlusszeile im jeweils anderen Format vorliegt. Keine Extraktion der letzten beliebigen Zahl. Abbrüche niemals als Treffer zählen. Unlesbare Formate, falsche Zahlen, falsche Enthaltungen und unbelegte Zahlen getrennt berichten. Die Qualität der Erklärung wird nicht automatisch bewertet.
- Das Format mit Erklärung verändert auch die Anweisung. Unterschiede lassen keinen isolierten Schluss über interne Denkprozesse zu. Die beiden Vorzeichen verändern auch die Zielzahl. Die Ergebnisse sind deskriptiv.

## Reproduktion

Workflow .github/workflows/lab03.yml. Lokal mit PYTHONPATH=src:scripts erst python -m unittest discover -s tests -p test_lab03_transfer.py, danach scripts/probe_lab03.py mit --phase download-model und für jede Welt --phase run bzw. --phase cold --world positive oder negative und --output je Welt in einem eigenen Verzeichnis. Run und Cold offline ausführen. Für beide Welten report.json mit cold.json abgleichen. Nur exakte Reproduktion gilt als technisch bestätigt.
