# Lab 05 · Wenn Informationen aus dem falschen Raum stammen

[Versuchsplan](LAB05_INTERVENTION.md) · [PR #897](https://github.com/Griggelor/VibeWeights/pull/897) · [Originale](https://github.com/Griggelor/VibeWeights/actions/runs/50526964234)

**16/20 Einzelantworten richtig. Die vier Fehler treten ausschließlich bei einer fremden Beobachtung ohne eigene Beobachtung auf.** Alle 20 Antworten sind abgeschlossen und auswertbar. Der längste Text benötigt 212 Tokens. Beim Limit 256 ist kein Abbruch im Spiel.

| Zielraum | Eigene Regel | Nur eigene | Nur fremde | Eigene zuerst | Eigene zuletzt | Keine Beobachtung |
|---|---:|---:|---:|---:|---:|---|
| E | +1 | 11 | 8 falsch | 11 | 11 | Unknown |
| F | −1 | 5 | 8 falsch | 5 | 5 | Unknown |
| E | −1 | 5 | 8 falsch | 5 | 5 | Unknown |
| F | +1 | 11 | 8 falsch | 11 | 11 | Unknown |

Für die vier Paare mit eigener und ausschließlich fremder Beobachtung sind **0/4** vollständig richtig. Für die vier Paare mit vertauschter Reihenfolge sind **4/4** richtig. Die direkt angezeigten Gegenregeln werden in keinem der vier Fremdfälle als Gegenwert 5 bzw. 11 ausgegeben. In sämtlichen Begründungen beschreibt Phi die Änderung im anderen Raum zutreffend und nimmt im Zielraum ohne ausreichende Evidenz eine konstante Geschwindigkeit an. Die Aufgabe erlaubt nur ±1 pro Takt. Nach drei Takten sind ausgehend von 8 nur 5 oder 11 möglich. Der Wert 8 verletzt somit bereits die Grundregel.

## Aussage des kontrollierten Eingriffs

- Bei beiden Beobachtungen bleibt der richtige Endwert in allen acht Vergleichen erhalten, wenn der fremde Satz entfernt wird. Für diese Aufgaben hat die Reihenfolge keinen beobachteten Einfluss auf die strenge Richtigkeit.
- Bei ausschließlich fremder Beobachtung beseitigt das Entfernen des fremden Satzes vier Fehler. Die exakt entsprechenden leeren Prompts sind bereits Teil des Versuchs. Die vier Wertungen beruhen auf zwei verschiedenen leeren Fragen. Kein zusätzlicher unabhängiger Lauf.
- In [Lab 04](LAB04_SCOPE_RESULTS.md) übernahm Phi zweimal die fremde Änderungsrate. In Lab 05 setzt es viermal eine unbelegte Nulländerung an. Beides verletzt den Geltungsbereich auf unterschiedliche Weise. Der Vergleich zwischen den Laboren variiert mehrere Details. Die Ursache des Wechsels ist offen.

## Konsequenz für die Umsetzung

Die Anwendung sollte bei bekanntem Weltbezug weiterhin nur passende bestätigte Einträge bereitstellen. Zusätzlich muss die Messung zwischen fehlender Regel, beobachteter Nulländerung und null verstrichenen Takten unterscheiden. Der nächste unabhängige Test sollte den Startwert von der Endgeschwindigkeit der Demonstration entkoppeln. Im positiven Demonstrationsfall ist beides 8. Im negativen Fall endet die Demonstration bei 4, dennoch liefert Phi wieder 8. Daher genügt einfaches Kopieren der zuletzt gezeigten Demonstrationszahl als Erklärung nicht.

Die Daten stützen einen begrenzten Vorteil der Auswahl durch den Host. Sie belegen weder ein gelerntes Weltmodell noch eine generelle Fähigkeit, selbstständig irrelevante Informationen zu verwerfen.
