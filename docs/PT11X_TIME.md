# PT11X · Zusatzkontrolle der Übungszeit

22. Dezember 2026 · [Vorabplan](PT11X_PLAN.md)

Der erste adaptive Lauf verlegt 1.675 von 2.048 Übungen in das letzte Kursviertel. In den letzten acht Schritten aller Linien gilt die maximale Zuteilung. Die Pflicht, das gesamte Budget auszugeben, kann eine Wirkung der Rückmeldung vortäuschen. Die fünf ursprünglichen Wege bleiben unverändert.

- Eine späte feste Kontrolle verteilt ohne Kenntnis der Antworten 64 Übungen auf die letzten 16 Blöcke.
- Eine zweite adaptive Regel vergleicht den letzten beobachteten Fehler mit dem Mittel der vorherigen Fehler und der verbleibenden Übungsrate. Sie korrigiert die Rate pro Block um höchstens ein Update und bleibt in den bisherigen Budgetgrenzen.
- Beide Wege nutzen dieselben Unterrichts- und Kontrollfälle sowie denselben zyklischen Zugriff. Die späte feste Kontrolle ist der zusätzliche Vergleich für die bisherige adaptive Regel. Die zweite adaptive Regel wird mit der gleichmäßigen Verteilung verglichen. Getrennt richtige Antworten auf neue gewöhnliche Fälle und Verschiebungen, Wiederkehr sowie Anteil der Übungen im letzten Viertel auswerten. Kein Modell wird anhand von Abschlussergebnissen übernommen.
