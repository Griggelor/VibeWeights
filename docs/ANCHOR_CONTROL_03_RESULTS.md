# Kontrollfrage · Schreibweise oder falsche Zahl?

[Protokoll](ANCHOR_CONTROL_03.md) · [PR #898](https://github.com/Griggelor/VibeWeights/pull/898) · [Modelllauf](https://github.com/Griggelor/VibeWeights/actions/runs/50527400596)

Die ursprüngliche Kontrollfrage aus #896 wurde in beiden Familien mit identischem Eingabe-Hash und den Tokens für Five und EOS reproduziert. Das Ziel war ausschließlich die Ziffer. Der unveränderte Parent erhält damit weiterhin vier von fünf Kontrollpunkten.

| Aufgabe | Ursprünglicher Zusatz | Ohne Zusatz | Zusatz fordert nur eine Ziffer |
|---|---|---|---|
| 2 + 3, bereits beobachtet | Five | Satz mit 5 | 5 |
| 1 + 3 | 4 | Satz mit 4 | 4 |
| 3 + 4 | 7 | Satz mit 7 | 7 |
| 6 + 2 | 8 | Satz mit 8 | 3 |
| Zusätzliche Aufgaben streng richtig | 3/3 | 0/3 | 2/3 |

Ohne Zusatz sind alle Antworten im Satz inhaltlich richtig. Mit enger Ziffernvorgabe korrigiert Phi den Ausgangsfall und verliert einen frischen Fall. Bei 6 + 2 erzeugt es Token 18 und EOS, also die abgeschlossene falsche Ziffer 3. Es handelt sich dort um einen Inhaltsfehler. Der vorab verlangte Gewinn ohne Verlust fehlt. Es wird keine neue Standardanweisung ausgewählt.

Für den späteren Vergleich mit veränderten Gewichten sind die vier Fragen bereits verbraucht. Neue Kontrollfragen sollen vor dem ersten Fit auf dem eingefrorenen Parent und seinem unveränderten Kontrollklon gemessen werden. Bereits vor einer Änderung falsche Antworten separat ausweisen. Mathematischen Wert, Format und Änderung gegenüber dem Parent getrennt protokollieren. Die bestehende strenge Abnahme bleibt erhalten.
