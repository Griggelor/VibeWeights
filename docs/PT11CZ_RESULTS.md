# PT11CZ · Kontext allein löst die Schlussaufgaben nicht

[Versuchsplan](PT11CZ_PLAN.md) · [Erweiterung](PT11CY_DEPTH_PLAN.md) · [Eingaben](../scripts/relations11cz.py) · [Erster Lauf](evidence/pt11/context11cy/first.json) · [Vertiefung](evidence/pt11/context11cy/depth.json)

128 Lehrtexte und 192 Prüftexte. Die linearen Leser sehen jeweils die gleichen Beispiele. Beide Versuche verfehlen die festgelegten Qualitätskriterien. Ein Ja oder Nein gilt als unbegründet, wenn es dem Sollwert widerspricht, einschließlich offener und widersprüchlicher Situationen. Die vier Klassen sind gleich häufig. Ohne Kenntnis der Klasse ergäbe gleichverteiltes Raten im Erwartungswert 48 Treffer.

| Variante | Richtig | Unbegründet | Enthalten | Neue Themen / Wortlaut / Rollenwechsel |
|---|---:|---:|---:|---|
| Wort- und Zeichenfolgen | 48 | 0 | 0 | 16 / 16 / 16 |
| Einbettung | 0 | 0 | 192 | 0 / 0 / 0 |
| Nur Attention-Ausgabe | 48 | 0 | 0 | 16 / 16 / 16 |
| Zustand vor MLP | 48 | 0 | 0 | 16 / 16 / 16 |
| Nur Experte 253 nach Attention | 48 | 0 | 0 | 16 / 16 / 16 |
| Voller Block 1 | 52 | 44 | 0 | 18 / 17 / 17 |
| Bis Block 2 mit PLE | 49 | 28 | 0 | 15 / 17 / 17 |
| Bis Block 3 mit PLE | 49 | 104 | 0 | 17 / 16 / 16 |
| Vorgegebene Grammatik und Schlussregel | 192 | 0 | 0 | 64 / 64 / 64 |

Der erste Block erkennt keine der 48 Bestätigungen. Mit drei Blöcken erkennt der Kopf keine der 48 offenen Fragen. Unterschiedliche interne Zustände reichen offenbar für diesen linearen Zugriff auf Mittelwert und Endposition nicht aus. Rollenwechsel ändern die Wortanzahlen in den Vierergruppen nicht. Die direkte Textregel kennt die Grammatik und ist eine Machbarkeitskontrolle. Die Vorlagen stammen aus einem Entwurf. Die Ergebnisse begrenzen die untersuchte Kombination aus Blocktiefe, Merkmalen, kleinen Köpfen und Unterricht. Daraus folgt keine Bewertung des vollständigen Modells.

Beide Läufe verwenden denselben Datensatz und liefern für Block 1 identische Merkmals- und Entscheidungsprüfsummen. Die 320 Texte umfassen 10.160 Positionen in 28 Chargen. Je Schicht wurden 142, 128 bzw. 138 verschiedene Experten aufgerufen. Die protokollierten 92.044.001.280, 97.974.091.776 und 131.216.179.200 Multiplikationen mit Akkumulation betreffen den gerouteten Teil. Die Rechenkosten aller Wege sind verschieden. Das Experiment gleicht das Unterrichtsbudget ab. [DB](PT11DB_RESULTS.md) trennt Ausführung und Lernen. [DC](PT11DC_RESULTS.md) gibt die Struktur vor, um die Verbzuordnung gesondert messen zu können.
