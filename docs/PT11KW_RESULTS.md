# PT11KW · Zwölf Reparaturen betreffen neun unterschiedliche Fragen

**Bei vierfachem Preis eines neuen Fehlers korrigiert die gelernte Wahl neun unterschiedliche Fragen und beschädigt eine.** Drei der neun Korrekturen gelingen mit zwei verschiedenen Angeboten. Keine gelingt in allen drei Lagen. Die frühere Summe von zwölf Reparaturen auf 9.216 Anwendungen in [KS](PT11KS_RESULTS.md) stimmt. Es sind 3.072 verschiedene Fragen.

[Plan](PT11KW_PLAN.md) · [Festlegung nach KS](https://github.com/Griggelor/VibeWeights/commit/69f8ae95467c188e71262fb03c67ce8760935ada) · [Originaldatenlauf](https://github.com/Griggelor/VibeWeights/actions/runs/53026541913) · [Zählung](evidence/pt11/lease11kk/unique_kw.py) · [Nachrechnung](evidence/pt11/lease11kk/verify_kw.py) · [Archiv](evidence/pt11/lease11kk/kw.json) · [Bericht](evidence/pt11/lease11kk/overlap.py)

## KW.1 bis KW.4 · Was die Wiederholung verdeckt

Die ungestützte Antwort bleibt bei allen drei Angeboten gleich. Von 3.072 Fragen sind lokal 1.179 richtig und 1.893 falsch. Jede anfangs falsch beantwortete Frage kann bei null, einem, zwei oder drei Angeboten richtig werden. Bei anfangs richtigen Antworten gilt dasselbe für Schäden. Innerhalb der jeweiligen Regel bleibt der Bezug immer dieselbe Frage, Schule und Lektion.

| Fehlerpreis und Regel | Reparaturereignisse | Verschiedene Fragen repariert | Davon bei 1 / 2 / 3 Angeboten | Schadensereignisse | Verschiedene Fragen beschädigt | Davon bei 1 / 2 / 3 Angeboten |
|---|---:|---:|---|---:|---:|---|
| 1 · Gelernte Wahl | 250 | 197 | 150 / 41 / 6 | 188 | 138 | 96 / 34 / 8 |
| 1 · Unterrichtsmenge | 238 | 157 | 82 / 69 / 6 | 169 | 112 | 65 / 37 / 10 |
| 1 · Ohne Merkmale | 226 | 150 | 80 / 64 / 6 | 171 | 112 | 63 / 39 / 10 |
| 4 · Gelernte Wahl | 12 | 9 | 6 / 3 / 0 | 1 | 1 | 1 / 0 / 0 |
| 4 · Unterrichtsmenge | 8 | 6 | 4 / 2 / 0 | 1 | 1 | 1 / 0 / 0 |
| 4 · Ohne Merkmale | 0 | 0 | 0 / 0 / 0 | 0 | 0 | 0 / 0 / 0 |

Bei Preis 4 gelingen der gelernten Wahl drei Korrekturen nur mit vollständig passenden Gewichten, drei nur mit teilweise passenden Gewichten und drei mit beiden. Der Schaden entsteht bei einem vollständig passenden Angebot. Bei fremden Quellen bleibt die Richtigkeit unverändert. Im gleichen Versuch repariert die Regel nach Unterrichtsmenge sechs verschiedene Fragen bei einer beschädigten. Diese Zählung allein sagt nicht, welche der neun Fragen sich mit denen der einfacheren Regel überschneiden.

## KW.5 bis KW.7 · Was geprüft wurde

Der [Neubau](evidence/pt11/lease11kk/unique_kw.py) beobachtet den ausgeführten Pfad sowie die acht Vergleichsprognosen. Der unabhängige Prüfer bildet Mengen richtiger Antworten über die separat rekonstruierten Gewichte. Beide beginnen bei den neun gebundenen Originalen und müssen das vollständige KS-Ergebnis vor dem Zählen bytegenau reproduzieren. Gespeichert sind pro Schule und Wahl nur 16 Häufigkeiten. Sie erhalten die Überschneidungen innerhalb einer Wahl ohne Einzelpositionen oder Texte.

In allen 96 Kombinationen aus Schule und Wahl ergeben die Histogramme jeweils 192 Fragen. Jede der drei Randzählungen stimmt bei Reparaturen und Schäden mit KS überein. Im künstlichen Gegenfall wurden zwei verschiedene Zweiermengen durch gleich große deckungsgleiche Mengen ersetzt. Die Randzahlen blieben gleich. Die Nachrechnung der vollständigen Häufigkeiten wies die Änderung zurück. Weitere Gegenfälle prüften alle 16 Zustände, eine fehlende Aufgabe und eine geänderte lokale Antwort.

Die Vereinigungsmenge hilft, die Reichweite der Eingriffe zu bewerten. Der Empfänger weiß vor der Antwort nicht, welche Quelle eine konkrete Aufgabe repariert. Eine solche Vereinigung ist daher kein erreichter Einsatzwert. Auch neun reparierte Fragen bei nur einem neu verursachten Fehler begründen keine allgemeine Freigabe. Die wenigen Preis-4-Effekte liegen sämtlich in den ersten beiden Lektionen.
