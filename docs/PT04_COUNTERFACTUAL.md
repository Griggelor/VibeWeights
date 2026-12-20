# PT04 · Zusätzliche Gegenprobe bei voller Belegung

Die ursprüngliche [Messung](PT04_TRIAL.md) bleibt bestehen. In den drei Durchgängen führen die beiden unterschiedlichen Teilregeln vor Korrektur bei 3/4, 3/4 und 0/4 Paketen zu verschiedenen Zielen. Die übrigen sechs Paare der zwölf Vergleiche testen korrekte Antworten, liefern aber keine Unterscheidung nach dem Endziel.

## Vor der Zusatzmessung festgelegt

16 neue Paketnamen, 16 neue Zeichen und 16 neue Zielorte in den Welten Hafen und Wald. In Hafen verbindet Paket i Zeichen i und dieses Ziel i. In Wald erhält dasselbe Paket Zeichen i+3 und dieses Ziel i+8. Alle Indizes gelten modulo 16. Damit unterscheidet sich jedes Zeichen und jedes Ziel zwischen den Welten. Die 64 aktiven Regeln belegen die gesamte Kapazität des unveränderten Experten. Unterrichtet werden nur Zeichen und zugehörige Ziele, jeweils mit eigenem Ja. Die Zielauswertung wird direkt aus dem Paketindex und der Welt berechnet. Vertauschte Unterrichtsreihenfolge als Wiederholung. Eine dritte Welt ohne Regeln muss für jedes Paket Unbekannt liefern.

Für beide Reihenfolgen sind bei normaler Belegung 16/16 Gegenpaare und 16/16 Enthaltungen nach isoliertem Neustart erforderlich. Bei der 65. neuen Zuordnung ist eine Ablehnung ohne Zustandsänderung erforderlich. Eine Korrektur des ersten Hafen-Ziels muss genau einen Weg verändern. Der anschließende Widerruf dieses Ziels muss genau diesen Weg ungültig machen. Ein anderes Ziel darf den freigewordenen Platz belegen. Alle anderen Wege und die leere Welt müssen über diese Änderungen erhalten bleiben. Jede Abweichung ist ein Fehlschlag. Keine Modelländerung anhand der Auswertung.

## Gemessenes Ergebnis

Der [ausführbare Versuch](../scripts/counterfactual04.py) wurde gegen die unveränderten Unterrichtsmodule aus [PR #914](https://github.com/Griggelor/VibeWeights/pull/914) ausgeführt. Die [Ergebnisse](evidence/pt04/counterfactual.json) lassen sich mit `python scripts/counterfactual04.py` reproduzieren. Der Prozess bricht bei einer einzigen Abweichung ab.

| Modellstand | Weltenpaare je Reihenfolge | Richtige Enthaltungen in Berg | Geänderte Wege gegenüber dem ersten Stand |
|---|---:|---:|---:|
| Vollständig gelernt | 16/16 | 16/16 | 0 |
| Korrektur von Aachen nach Rostock | 16/16 | 16/16 | 1 |
| Widerruf des Ziels | 16/16 | 16/16 | 1 |
| Freier Platz mit Weimar belegt | 16/16 | 16/16 | 1 |

Das gilt für beide Reihenfolgen nach jedem Neustart. Insgesamt stimmten 384/384 Vergleiche in acht neuen Prozessen. Sie gehen auf dieselben 16 Paketnamen und vier verschiedene Modellstände zurück. Die versuchte 65. Zuordnung wurde in beiden Reihenfolgen abgewiesen, ohne dass sich die gespeicherten Bytes änderten. Die anderen 31 bekannten Wege blieben bei jeder Änderung richtig. Nach Widerruf zählt die korrekte Enthaltung für Ada in Hafen als richtige Hälfte eines Paars.

Die stärkere Gegenprobe bestätigt die begrenzte Komposition bei voller Belegung. Ein Vergleich mit einer einfachen Zuordnungstabelle würde bei dieser exakt spezifizierten Aufgabe ebenfalls vollständige Treffer erlauben. Die Architektur soll hier Revidierbarkeit, reproduzierbare Zustände und das Lernen einzelner Beziehungen zeigen. Ein Vorteil in Sprachverständnis oder Effizienz gegenüber einer Tabelle ist offen.
