# PT09B–E und PT10 · Wofür lohnt sich die nächste Übungsrunde?

21. Dezember 2026 · [Vorabplan](PT09_10_PLAN.md) · [GitHub-Messlauf](https://github.com/Griggelor/VibeWeights/actions/runs/50758414070) · [Schuldaten](evidence/pt10/school10.json) · [Übergabe](evidence/pt10/bridge10.json)

**Entscheidung.** Direktes Üben bleibt die Referenz bei gleicher Modellarbeit. Probeupdates gewinnen gegenüber dem Fachwechsel 37 von 4.096 möglichen zusätzlichen Treffern im gepaarten Saldo. Gegenüber direktem Üben fehlen 17. Der vorab festgelegte Aufstiegstest scheitert am zweiten Vergleich. Einen breiteren Einsatz der teuren Auswahl verschieben wir.

## Welches Wissen lässt sich für Unterricht verwenden?

- [PT09B und E](PT09_CORE.md) bestimmen vor dem Entzug eines Belegs, welche Antworten davon abhängen. Alle drei Eingriffe treffen die Vorhersage. Das Archiv verkleinert den aktiven Ausschnitt von 2.704 auf 417 Bytes. Nach Widerruf und Ablauf bleiben vier von acht Datensätzen gültig.
- [PT09C](PT09_HYPOTHESES.md) spart in allen 90 Fällen ohne trennende Frage die Beobachtung ein. Bei der unbekannten Paritätsregel liegt das Verfahren mit höchstem Informationsgewinn in fünf von fünf Anordnungen sicher falsch. Deshalb bleiben die Prognosen getrennt von bestätigten Unterrichtsbelegen.
- [PT10-Integration](../scripts/trial_bridge10.py) übernimmt 24 Übungs- und 24 Kontrollwerte aus den Gewichtsseiten einer synthetischen Quelle. Eine Kopie schließt die erste Runde für das neue Fach ab. Bei der zweiten fällt während der Probe ein Kontrollbeleg weg. Der Host verwirft die ganze Runde. Die gespeicherten Kosten bleiben bei null, die bereits ausgeführte Rechenarbeit ist trotzdem angefallen. Der erste Abschluss bleibt unverändert. Rückwirkendes Verlernen bereits abgeschlossener Lektionen ist offen.

## PT09D · Wie viel bringt die Auswahl?

Alle Angaben zur Genauigkeit in Prozent. „Schwächstes“ mittelt das jeweils schlechteste Fach pro Start. Die letzte Prüfung bewertet eine weitere Kopie nach acht fest geplanten Einheiten. Einheiten zählen die Modellarbeit **pro Start** während der 24 Runden. Sekunden summieren die beobachteten Laufzeiten **aller acht Starts** je Verfahren im [Linux-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50758414070/job/156631506911), einschließlich Datenaufbereitung, SQLite, Nachunterricht und Prüfung, ohne gemeinsames Vortraining. Das ist eine einzelne Laufzeitbeobachtung mit fester Reihenfolge.

| Auswahl | Abschluss | Neu | Ausgespart | Schwächstes | Nach 8 weiteren Einheiten | Einheiten | Sekunden |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fachwechsel | 95,24 | 89,26 | 96,00 | 89,26 | 95,87 | 384 | 1,73 |
| Derselbe Block | 93,29 | 84,08 | 95,61 | 84,08 | 94,16 | 384 | 1,72 |
| Zufall | 94,78 | 87,01 | 96,00 | 86,62 | 95,31 | 384 | 1,24 |
| Unsicherheit | 95,75 | 92,58 | 95,90 | 92,29 | 96,26 | 960 | 1,53 |
| Probeupdates | 96,14 | 93,07 | 96,00 | 92,19 | 96,07 | 2880 | 1,48 |
| Direktes Üben | 96,56 | 92,97 | 96,00 | 92,77 | 96,78 | 2880 | 1,40 |
| Stets neues Fach | 95,68 | 92,68 | 95,90 | 92,09 | 96,19 | 384 | 1,19 |

Je Startwert 101 bis 108 erhalten alle Verfahren denselben [PT07-Lerner](../scripts/trial_rates07.py) nach dem Vortraining. Anfangsleistung 84,62 % im Mittel, 48,83 % im neuen Fach. Die vier Fächer simulieren verschiedene lineare Entscheidungsgrenzen. Drei davon werden im Vortraining unterrichtet. Ein altes Fach bleibt danach auch für die Entwicklung ausgespart. Die gemeinsame Schicht kann dessen Leistung weiterhin verändern. Der lokale Kopf bleibt unverändert. Lernratenfaktoren 0,1 gemeinsam und 1 lokal.

Pro Runde bietet der Lehrer für zwei alte Fächer und ein neues je acht ausgeglichene Beispiele an. Der Wiederholungsarm nutzt im neuen Fach immer den ersten Block. Als zusätzliche Diagnose verwendet „Stets neues Fach“ dafür immer frische Aufgaben. Die Unsicherheitsregel wählt den Block mit der kleinsten mittleren Distanz der Vorhersagen zu 0,5. Probeupdates bewerten drei getrennt trainierte Kopien auf denselben 24 frischen Kontrollbeispielen. Die Kopie mit dem kleinsten mittleren logarithmischen Verlust bleibt erhalten. Der Verlust vor dem Eingriff ist bei allen Kopien gleich. Die Wahl fällt in 136 von 192 Runden auf das neue Fach, bei Unsicherheit in 189.

- Bei gleicher Unterrichtsmenge bleiben 192 Lernschritte je Start erhalten. Probeupdates gewinnen 6 von 8 Paaren gegenüber dem Fachwechsel, im Mittel 0,90 Prozentpunkte. Unsicherheit liegt nur 0,39 Punkte hinter den Probeupdates und kostet ein Drittel ihrer Modellarbeit.
- Bei gleicher Modellarbeit kosten 576 Lernschritte und 1.728 zusätzliche Vorhersagen so viel wie 1.440 direkte Lernschritte. Pro Runde durchläuft die direkte Kontrolle die 24 Kandidaten abwechselnd über alle drei Fächer zweieinhalbmal. Die ersten vier Beispiele je Fach werden dabei häufiger wiederholt. Probeupdates gewinnen 3 Paare, verlieren 4 und erreichen einmal Gleichstand. Die mittlere Differenz beträgt −0,42 Punkte. In Start 105 allein beträgt sie −2,93 Punkte. Acht Starts reichen für eine allgemeine Rangfolge nicht aus.
- Das ausgelassene Fach erfüllt die Grenze von höchstens zwei Punkten Rückstand gegenüber beiden Kontrollen. Alle drei erreichen 983/1.024. Direktes Üben verliert zwei zuvor richtige Antworten und gewinnt zwei hinzu. Beim Fachwechsel und bei Probeupdates ändern sich keine Treffer in diesem Fach. Ein identischer Mittelwert kann also einzelne Rückfälle verdecken.

Die Modellrechnung gewichtet einen SGD-Schritt mit zwei und eine weitere Vorhersage mit einer Einheit. Probeupdates erzeugen 72 Modellkopien pro Start, alle anderen Verfahren 24. Der Host stellt für alle Verfahren 576 Übungsplätze und 576 Kontrollplätze bereit und prüft beide Mengen. Nur die Probeupdates nutzen die Kontrollplätze zur Wahl. Beschaffung, Regelprüfung, Kopien, Journal und Vortraining haben keinen Preis im Modellbudget. Es gibt keine Gleichsetzung mit Energie oder Hardwarekosten.

## PT10 · Wiederaufnahme und Prüfgrenzen

[Schule](../src/vibeweights/school10.py) · [Versuchsleitung](../scripts/trial_school10.py) · [Schultests](../tests/test_school10.py) · [Integrationstests](../tests/test_bridge10.py)

Der vertrauenswürdige lokale Lehrer legt das Material vor der Auswahl fest. Eine zweite algebraische Implementierung prüft die Etiketten. Beide teilen dieselben Grundannahmen. Die Integration simuliert zwei Zeugnisse je Fakt aus derselben Versuchskonstruktion. Ihre reale Unabhängigkeit ist damit ungeprüft. Der große Vergleich verwendet direkt den synthetischen Lehrer. Die Anbindung des Revisionsbuchs ist ein separater Funktionstest.

Jede abgeschlossene Runde speichert Zustand, Vorgänger, Materialprüfsumme, Quellen, Wahl, Bewertungswerte und Arbeit in einer SQLite-Transaktion. Das Journal prüft beim Öffnen die Kette, Ausgaben, Kursbindung und letzte gespeicherte Position. Proben laufen auf Wegwerfkopien. Veraltete Vorschläge, fehlende Freigabe, ungültige Etiketten oder ein Wechsel der Quelle verhindern die Übernahme. Abgebrochene Vorschläge erscheinen nur im jeweiligen Testnachweis. Ein einzelner Host kontrolliert beide Datenbanken. Es gibt weder eine verteilte Transaktion noch Schutz vor einem Angreifer, der das Journal vollständig ersetzen kann.

Der Versuch öffnet jeden Kurs nach zwölf und nach 24 Runden erneut. Die 128 Abschlussfälle je Fach werden erst erzeugt, wenn die drei zu bewertenden Zustände des jeweiligen Arms feststehen. Der Prüfer übergibt keine Ergebnisse an die Auswahl. Alle Starts sind auf exakte Überschneidungen der Prüfbeispiele mit Unterricht, Entwicklung, Vortraining und Nachunterricht getestet. Der Code läuft im selben vertrauenswürdigen Prozess. Neue Beispiele aus denselben Regeln prüfen Generalisierung innerhalb der Aufgabenfamilie. Transfer über neue Welten, unbekannte Mechanismen und lange Pausen bleibt offen.

## Reproduktion

Im eingerichteten CPU-Projekt führt der [Workflow](../.github/workflows/school10.yml) diese vier Versuche aus. Der Pull Request vergleicht die JSON-Ausgaben byteweise mit den hinterlegten Messungen. Zeitmessungen gehen separat an stderr.

```bash
python -m pytest -q tests/test_core09.py tests/test_hypotheses09.py tests/test_school10.py tests/test_bridge10.py
python scripts/trial_core09.py
python scripts/trial_hypotheses09.py
python scripts/trial_bridge10.py
python scripts/trial_school10.py
```

Optional hält `python scripts/trial_school10.py --detail --journal-dir /tmp/vw-pt10` die SQLite-Kurse lokal und liefert die Fallzahlen pro Start mit Abschlussprüfsummen. Eine Wiederholung setzt begonnene Kurse fort und prüft abgeschlossene erneut. Für einen unabhängigen Lauf ein frisches Verzeichnis verwenden. Die drei Phasen in den Schuldaten enthalten je Fach den Anteil richtiger, gegenüber dem Start verlorener und hinzugewonnener Antworten. Die gepaarten Differenzen stehen in der Reihenfolge der Startwerte.

**Nächster Versuch.** Zuerst eine günstige Regel für gezielte Gegenfragen testen. Dazu vorab zurückgehaltene Mechanismen, unentscheidbare Fälle und eine feste Obergrenze für falsche Sicherheit vorsehen. Danach getrennt prüfen, ob eine Korrektur im Buch bereits trainierte Zustände durch Wiederholung ab dem letzten gültigen Stand reparieren kann. Keine Übernahme in die Population und kein Aufstieg zu PT11.
