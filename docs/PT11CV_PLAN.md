# PT11CV · Neue Wörter und themenübergreifende Schlüsse

**Vor der neuen Modellmessung festgelegt.** Ausgangspunkt ist PT11CS mit 18 von 24 Treffern für das Embedding, 16 für die erste MLP-Schicht und 17 für den Residualpfad. CV verwendet dieselben vier Themen. Keine Anpassung der Wortlisten, Schwellen, Schichten oder Leseköpfe an CV. Alle Wörter dienen ausschließlich der Prüfung. Die Auswahl ist handgeschrieben. Ein Wort kann außerhalb seines vorgegebenen Themas eine andere Bedeutung haben.

| Thema | Niedrig | Hoch |
|---|---|---|
| temperature | frosty arctic glacial subzero | searing scalding blistering sizzling |
| speed | dawdling creeping languid lumbering | breakneck hurried racing supersonic |
| size | microscopic diminutive puny undersized | gigantic colossal vast gargantuan |
| volume | noiseless inaudible soundless whispering | roaring clamorous resounding earsplitting |

## Prüfaufbau

[Der Versuch](../scripts/holdout11cv.py) fragt für jedes neue Wort einmal `predict(topic, word)` ab. Das Modell liefert niedrig (−1), keine Antwort (0) oder hoch (+1). Die Themenzuordnung wird mitgegeben. Die Antworten werden vor der Logikprüfung eingefroren. Das Wortmodell erhält weder Schlussrichtung noch Ziel, Negation, Gegenwort oder Sollwert.

Für jede geordnete Auswahl dreier verschiedener Themen seien A, B und C Aussagen darüber, ob der betreffende Wert hoch ist. Es gibt im Versuch genau zwei Zustände pro Thema. Die erste Wortentscheidung beschreibt A. Eine vorgegebene Negation kann ihren Wahrheitswert umkehren. Die zweite Wortentscheidung bestimmt das Vorzeichen von B in einer der beiden Regeln. L steht für B beim hohen Pol und für ¬B beim niedrigen. Z steht für C, wenn der Name des Startthemas alphabetisch vor dem Zielthema liegt, sonst für ¬C. Damit sind beide Zielpolaritäten gleich häufig und unabhängig von den Wörtern. Gefragt ist immer der Wahrheitswert von C.

| Rolle | Vorgegebene Regeln | Beispiel für zwingenden Schluss |
|---|---|---|
| Vorwärts | A → L und B → Z | A wahr und L gleich B erzwingen Z |
| Rückwärts | Z → L und B → A | A falsch und L gleich B erzwingen ¬Z |

Die Regeln definieren synthetische Welten. Beispielsweise bedeutet eine Verbindung zwischen Temperatur und Lautstärke keine Behauptung über reale Physik. Die wahrheitsfunktionale Negation steht im Aufgabenschema, eine natürliche Formulierung wie „nicht heiß“ wird nicht geparst. Keine Etiketten oder vollständigen Antworten werden in den Schlusskopf geschrieben.

24 Themenfolgen × 8 Startwörter × 8 Mittelwörter × 2 Rollen × 2 Negationslagen ergeben 6.144 Fälle. Je Rolle sind 768 Antworten erzwungen und 2.304 offen. Die Fälle verwenden dieselben 32 Wortentscheidungen mehrfach und bilden keine unabhängige Stichprobe. Ein eigener Prüfer wertet pro Fall alle acht möglichen Belegungen aus. Er nutzt die manuell festgelegten Wortpole und kennt weder die Ausgaben des Modells noch den [CH-Kopf](../src/vibeweights/implication11ch.py).

## Vergleiche und Entscheidung

- Für jede der drei Wortquellen Modell, korrekte Wortpole und abgeschaltete Deutung werden der ursprüngliche CH-Kopf aus dem [archivierten Beispielsatz](../scripts/bridge11ci.py) und eine explizite direkte Regel verglichen. Die Regel wendet Modus ponens und Kontraposition an. CH verfügt nur über eine manuell an den Beispielsatz gebundene Rückwärtsentscheidung. Er erhält keine nachträgliche Ergänzung. Der Sprachanteil des neuen Modells beschränkt sich auf die beiden Wortentscheidungen.
- Bei fehlender Wortentscheidung hält die Versuchsschicht die Antwort zurück. Getrennt zählen richtige und falsche zwingende Antworten, fehlende zwingende Antworten sowie unbegründete Aussagen und Zurückhaltung bei offenen Fragen. Schweigen allein gilt nicht als Lerngewinn. Zusätzlich werden gegensätzliche Fakten eingespeist. Widerspruch muss eine Ausgabe verhindern. Diese Zusatzkontrolle geht nicht in die 6.144 Fälle ein.
- Mit idealen Wortpolen muss die direkte Regel alle erzwungenen Fälle lösen. CH muss alle erzwungenen Rückwärtsfälle lösen und bei allen Vorwärtsfragen schweigen. Beide müssen dann bei allen offenen Fällen schweigen. Bei ausgeschalteten Wörtern darf kein Pfad eine Aussage erzeugen.
- Für einen Vorteil gegenüber dem reinen Embedding müssen mit denselben Aufgaben mehr erzwungene Antworten richtig sein, ohne mehr falsche oder unbegründete Aussagen zu erzeugen. Die isolierte Worttrefferzahl und beide Rollen getrennt berichten. Auch ein positives Ergebnis belegt weder freie Sprachverarbeitung noch aus den R2-Gewichten gelernte Logik.

Aus dem Repository mit `PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 python -m unittest test_holdout11cv` prüfen. Die Tests brauchen keine Modellgewichte.
