# PT09C · Wann lohnt sich eine Rückfrage?

[Vorabplan](PT09_10_PLAN.md) · [Alle Zähler](evidence/pt09/hypotheses09.json) · [Versuchsübersicht](PT09_10_RESULTS.md)

Mit den Beobachtungen `000 → 0` und `111 → 1` sind fünf vorgegebene Regeln verträglich. Das sind die drei Einzelmerkmale, die Konjunktion und die Disjunktion der ersten beiden. Jede Regel erhält dasselbe Gewicht. Die verborgene Antwortinstanz verwendet eine davon oder als sechste Regel die Parität aller drei Merkmale. Die Parität ist dem Lernenden unbekannt.

Die Sitzung kann einmal nachfragen. Alle Verfahren prüfen zunächst, welche Fragen die Regeln auseinanderhalten. Die feste Auswahl nimmt die erste geeignete Frage, die zufällige zieht gleichverteilt, die adaptive maximiert den erwarteten Entropiegewinn. Bei Gleichstand entscheidet die Reihenfolge. Die fünf zyklischen Anordnungen von `001, 100, 010, 101, 011` verändern die Auswahl. Die Übertragungsprobe `110` bleibt außerhalb des Menüs. Die Prognose braucht mindestens 95 % Zustimmung nach Aktualisierung der Gewichte.

| Wahl | Richtige Prognosen unter 25 Fällen im Regelraum | Enthaltungen | Falsch sicher bei Parität, von 5 | Vergleiche zur Auswahl über alle 120 Fälle |
| --- | ---: | ---: | ---: | ---: |
| Erste geeignete | 13 | 12 | 4 | 90 |
| Zufall | 11 | 14 | 3 | 90 |
| Informationsgewinn | 10 | 15 | 5 | 450 |

Die ersten drei Messspalten beziehen sich auf normale Rückmeldungen. Innerhalb des Regelraums gab es dabei keine falsch sicheren Antworten. Jedes Verfahren prüfte insgesamt 510 Kandidaten auf Eignung und forderte 90 Beobachtungen an. In je 30 Fällen mit fehlender und in je 30 mit widersprüchlicher Rückmeldung enthielt es sich vollständig. Für das Menü aus `000, 111` blieben je 30 Fälle ohne Beobachtung und ohne Prognose. Das vermeidet die nutzlosen Fragen aus der [Vorstudie](PT09_QUESTIONS.md) in dieser neuen Konstruktion.

Das stärkste Warnsignal liefert die Parität. Bei `110` sagen die ersten beiden Merkmale sowie ihre Konjunktion und Disjunktion jeweils 1 voraus. Die Parität liefert 0. Eine Frage kann die verbleibenden Regeln stark einschränken und zugleich die richtige Erklärung überhaupt nicht zulassen. Höheres Vertrauen innerhalb des vorgegebenen Raums behebt diesen Fehler nicht. Eine solche Prognose darf allein keinen bestätigten Eintrag im Wissensbuch auslösen.

## Wiederholung

Sechs verborgene Regeln × fünf Anordnungen × vier Bedingungen ergeben 120 Fälle je Strategie. Die Startwerte sind `91021 + 5 * Regelindex + Rotation`, beginnend bei Index null in der oben genannten Reihenfolge. Bei Systemen mit Prozessalarm beträgt die Zeitgrenze 30 Sekunden. Die Anordnungen teilen dieselben Regeln und Situationen. Das Ergebnis belegt keinen allgemeinen Rang der Strategien.

`run_session` trennt das aufrufbare Beobachtungsmodell von Auswahl und Vorhersage. Es bekommt die gewählte Frage höchstens einmal. Die Bewertung gegen die verborgene Regel erfolgt im Versuch außerhalb der Sitzung. Die Ergebnisse dienen nur der Diagnose.

[Implementierung](../src/vibeweights/hypotheses09.py) · [Versuch](../scripts/trial_hypotheses09.py) · [Tests](../tests/test_hypotheses09.py)
