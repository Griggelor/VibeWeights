# Lab 02 · Warum die richtige Zahl trotz besserem Rang ausbleibt

[Ursprünglicher Versuch](https://github.com/Griggelor/VibeWeights/actions/runs/50506795599) · [Verlängerung](https://github.com/Griggelor/VibeWeights/actions/runs/50509917370)

Die vier ZIPs enthalten zusammen 66 Ausgaben plus Cold-Reproduktionen desselben eingefrorenen Phi-Parents. Für die folgenden Paare bleiben Aufgabenstamm und Ziel identisch. Nur die letzte Anweisung wechselt vom Original mit Enthaltungsmöglichkeit zur Ganzzahlaufforderung. Die erste Zahl ist der Rang des richtigen Tokens im gesamten Vokabular. Die Differenzen der Log-Wahrscheinlichkeiten beziehen sich auf die richtige Ziffer, das nachfolgende Ende und die Summe. Positive Werte begünstigen den Zielkandidaten.

| Datei / Level | Rang der Zielziffer: original → integer | Δ first | Δ EOS | Δ total | beobachtete Antwort original → integer |
|---|---:|---:|---:|---:|---|
| positiv / 1-copy | 2 → 1 | +1.210 | +0.036 | +1.246 | Unknown → 6 (korrekt) |
| positiv / 2-zero | 2 → 1 | +1.999 | +0.084 | +2.083 | Unknown → 6 (korrekt) |
| positiv / 3-rule | 3 → 1 | +1.509 | +0.080 | +1.589 | 5 → 6 (korrekt) |
| positiv / 4-worked | 15 → 1 | +5.551 | +0.130 | +5.681 | 5 → 7 (korrekt) |
| negativ / 1-copy | 2 → 1 | +1.232 | +0.046 | +1.277 | Unknown → 4 (korrekt) |
| negativ / 2-zero | 3 → 1 | +2.440 | +0.077 | +2.517 | Unknown → 4 (korrekt) |
| negativ / 3-rule | 7 → 2 | +3.015 | +0.132 | +3.147 | −1 → −1 (falsch; Ziel 4) |
| negativ / 4-worked | 11 → 4 | +3.158 | +0.126 | +3.284 | Unknown → −2 (falsch; Ziel 3) |

Bei den ersten vier Stufen verbessert sich der Rang in allen acht Paaren. Der größte Beitrag kommt jeweils vor der ersten Ausgabe. Die Wahrscheinlichkeit des anschließenden Stopps spielt hier eine kleinere Rolle. Der Zielwert erreicht sechsmal Platz eins. Bei beiden negativen Regelaufgaben gibt Phi stattdessen die Änderung aus. Dass die Zahl im Ergebnis der Änderung entspricht, erlaubt noch keinen Schluss auf die interne Rechnung.

## Prüfung aller bestimmbaren Fälle

Über alle 16 Paare verbessert sich der Rang 14-mal, einmal bleibt er gleich und einmal verschlechtert er sich. Der ursprüngliche Transferfall ist die Ausnahme in beiden Welten. Positiv bleibt er bei Rang 9, negativ fällt er von 12 auf 18. Bei der negativen Aufgabe sinkt die Log-Wahrscheinlichkeit der Zielziffer um 1,337, ein besserer Stoppwert von +0,432 gleicht das nicht aus. Bei fehlender Information produziert die Ganzzahlanweisung eine unbelegte −1 und einen abgebrochenen Text. Deshalb eignet sich der Arm nicht als genereller Ersatz.

## Was 96 Tokens zusätzlich zeigen

Alle zwölf kurzen Tokenfolgen sind exakte Präfixe der längeren Läufe. Für Stufe 5 stehen im Original 7 und Unknown, mit None 7 und 3, mit Ganzzahlvorgabe 9 und 1. Nur drei Texte schließen mit der inhaltlich richtigen Zahl. Keine Ausgabe erfüllt die strenge Einzelzahlvorgabe. Beide falschen Ganzzahlerklärungen verwenden die Änderung über zwei Takte erneut je Takt. Das motiviert die getrennten Demonstrationsdauern in #890. Auf Stufe 6 brechen fünf der sechs Texte ab, einer endet in Unknown. Eine Ausweitung des Limits allein ergibt noch keine belastbare Kompetenzmessung.

Für die Reproduktion die vier gleichnamigen ZIPs der oben verlinkten Läufe in ein Verzeichnis legen und aus dem Repository python scripts/audit_learning_labs.py VERZEICHNIS lab02 aufrufen. Das Skript prüft Berichtsprüfsummen, Zählwerte, Modellidentität, Aufgabenpaare und Tokenpräfixe. Die Bewertung frei formulierter Schlussaussagen bleibt eine nachträgliche Sichtung.
