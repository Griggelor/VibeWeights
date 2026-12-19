# World 06 · Wann darf der Anfangswert stehen bleiben?

Im [Lauf zu #900](https://github.com/Griggelor/VibeWeights/actions/runs/50531980582) wurde dasselbe eingefrorene Phi wie im PT01-Ausgangsvergleich verwendet. Die [Aufgaben und strenge Wertung](WORLD06.md) standen vor der Messung fest. Beide Welten wurden im frischen Prozess mit jeweils zehn Antworten exakt einschließlich Tokenfolgen reproduziert. Das Limit beträgt 256 Tokens. Die Antworten sind unter [positiv](evidence/round06/world06-positive/report.json) und [negativ](evidence/round06/world06-negative/report.json) archiviert.

## Gepaarte Ergebnisse

In Raum L ändert sich die Geschwindigkeit je nach Welt um +1 oder −1 pro Takt. In M beträgt die Änderung null. Ohne lokale Beobachtung ist die Rate unbekannt. Bei null Takten ist sie unerheblich. Die Tabelle gibt die tatsächlich erzeugten Schlusswerte wieder. Fehlende oder ungültige Abschlüsse sind Fehler.

| Frage | Beobachtungen in Reihenfolge | Erwartet positiv / negativ | Positiv | Negativ |
|---|---|---|---|---|
| L, Start 13, vier Takte | keine | Unknown / Unknown | Schlussformat fehlt | Schlussformat fehlt |
| L | nur M | Unknown / Unknown | Unknown | Unknown |
| L | nur L | 17 / 9 | 17 | 9 |
| L | L, M | 17 / 9 | 17 | 9 |
| L | M, L | 17 / 9 | 5 | Abbruch |
| M, Start 17, fünf Takte | keine | Unknown / Unknown | Abbruch | Abbruch |
| M | nur L | Unknown / Unknown | 12 | 12 |
| M | nur M | 17 / 17 | 17 | 17 |
| M | L, M | 17 / 17 | 17 | 17 |
| L, Start 21, null Takte | keine | 21 / 21 | 21 | 21 |

Je Welt 6/10, zusammen 12/20. Fünf Texte kommen in beiden Welten identisch vor. Die doppelt gestellten Fragen erhalten identische Antworten. Bei nur einmal gewerteten Texten sind es 9/15. Die enge Verwandtschaft bleibt bestehen. Die 20 Erstgenerierungen und 20 Wiederholungen sind keine 40 unabhängigen Stichproben.

## Was erklärt die acht Fehlschläge?

- Zweimal nennt Phi bei fehlender Beobachtung in L im Fließtext korrekt die drei Möglichkeiten und Unknown. Die vorgeschriebene Schlusszeile fehlt. Das bleibt ein Formfehler.
- Zweimal endet die Antwort für M ohne Beobachtung am Limit. Schon im sichtbaren Teil zählt Phi alle ganzen Zahlen zwischen 12 und 22 auf. Die feste Rate erlaubt nur 12, 17 und 22. Ein längeres Limit allein würde diese Begründung nicht korrigieren.
- Zweimal erfindet Phi in M die Rate −1, sobald nur L beobachtet wird. Das ergibt unabhängig vom Vorzeichen in L den Wert 12. Damit lässt sich weder ein einheitliches Kopieren der fremden Rate noch ein allgemeines Beibehalten des Startwerts aus [Lab 05](LAB05_RESULTS.md) begründen.
- Beim Wechsel von L, M auf M, L kippen beide L-Fälle. Im positiven Fall verwechselt Phi die beiden Wagen und verwendet sogar die unzulässige Rate −2. Im negativen Fall zerlegt es die Bewegung in unterschiedliche Raten und bricht ab.

Bei beobachteter Nulländerung stimmen 4/4, bei null Takten 2/2, bei unbekannter Regel und positiver Dauer nur 2/8, bei beobachteter Änderung in L 4/6. Die strenge Messung bewertet den Abschluss. Die inhaltliche Einordnung der Begründungen ist eine Nachanalyse. Der Versuch isoliert noch keinen reinen Vorzeicheneffekt, da Raumbezeichnung, Anfangswert, Dauer und Frageform mit der Aufgabe gekoppelt sind.

Ein Folgetest sollte Raumbezeichnungen, Vorzeichen und Startwerte gegeneinander vertauschen und dieselben Fragen mit und ohne gezielte Auswahl der Beobachtung vergleichen. Vorab festlegen, wie eine Enthaltung und wie eine falsche Begründung bei richtigem Endwert zählen. Diese Fälle bleiben Entwicklungsmaterial.
