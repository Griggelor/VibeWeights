# PT11DC · Bedeutung und logischen Schluss getrennt prüfen

[Versuchsplan](PT11DC_PLAN.md) · [Gruppen](../scripts/paraphrases11dc.py) · [Empfänger](../src/vibeweights/binding11dc.py) · [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52112038311) · [Rohdaten](evidence/pt11/context11cy/binding.json)

**Die R2-Einbettungen lieferten in diesem Versuch einen messbaren Beitrag zur Zuordnung von Verben.** Die Grammatik, die beiden Rollen und die Existenz einer eindeutigen Paarung wurden vorgegeben. Die Entwickler legten auch die fünf Eingangsmerkmale fest. Die Zuordnung von deren Kombinationen zu vier Schlussklassen lernte der Empfänger aus 128 Beispielen mit übereinstimmenden Verben. 16 von 32 Kombinationen waren belegt. Bei fehlenden oder widersprüchlichen Klassen bleibt die Antwort aus. Auf den strukturierten CZ-Fällen gelangen 192/192. Wegen der zusätzlichen Angaben ist das kein direkter Vergleich mit dem ursprünglichen Textleser.

In jeder neuen Gruppe erhält der Empfänger zwei Regelverben und zwei umformulierte Beobachtungen. Er kennt die Themenbezeichnung nicht. Zum Beispiel muss er entscheiden, ob „assists“ zu „aids“ oder „obstructs“ passt, wenn das zweite Regelverb „hinders“ lautet. Gerade dieses Beispiel verfehlte die vollständige Einbettung.

| Zuordnung | Gruppen richtig von 24 | Richtige Schlussvarianten von 1.536 | Unbegründet | Enthalten |
|---|---:|---:|---:|---:|
| Völlig gleiche Schreibweise | 0 | 0 | 0 | 1.536 |
| Zeichenfolgen | 12 | 1.120 | 352 | 64 |
| Vektoren um einen Platz verschoben | 12 | 1.152 | 384 | 0 |
| R2-Einbettung, 2.048 Dimensionen | **20** | **1.408** | **128** | 0 |
| Erster Kontextblock auf einzelnen Verben | 17 | 1.312 | 224 | 0 |
| Eigene Projektion auf 256 Dimensionen | 17 | 1.312 | 224 | 0 |
| Korrekte Paarung vorgegeben | 24 | 1.536 | 0 | 0 |
| Jede Paarung umgekehrt | 0 | 768 | 768 | 0 |

Die vollständigen Einbettungen verwechselten die vier Bereiche teamwork, affection, reputation und medicine. Der Kontextversuch und die Projektion machen bei gleicher Trefferzahl verschiedene Fehler. Die 96 Einzelverben beanspruchten 210 Tokenpositionen. Die Reihenfolge der beiden Beobachtungen änderte kein Ergebnis. Bei gleicher Rollenübereinstimmung beider Ereignisse kann selbst eine falsche Paarung das richtige Ergebnis liefern. Maßgeblich sind deshalb 24 Wortgruppen, keine 1.536 unabhängigen Sprachaufgaben. Die handgewählten Synonyme können sich in anderen Lesarten unterscheiden.

**Verdichtung verfehlt das Kriterium.** Die Projektion auf 256 Koordinaten und 8 Bit benötigt 28.092.895 Byte einschließlich 104.165 Rangpositionen und der Klassengewichte. Nach Entfernen der Quelldaten, des Kontextblocks und der ungekürzten Einbettungen blieben die Entscheidungen reproduzierbar. Drei verlorene Zuordnungen und 96 zusätzliche unbegründete Aussagen überschreiten die Grenze. [DD](PT11DD_RESULTS.md) untersucht eine andere Verteilung des Speicherbudgets. Der nachgewiesene Übertrag betrifft Wortähnlichkeit. Der logische Anteil stammt aus unserem Unterricht.
