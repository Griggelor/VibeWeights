# PT11BD · Wann schadet die zweite Sicht?

**Keinen Kandidaten übernehmen.** Die nach dem [Vorabplan](REPAIR11BD_PLAN.md) gewichteten Erfahrungen übertreffen reine Erfolge in einem von vier Läufen um einen Treffer. In zwei Läufen schneiden sie schlechter ab. Der begrenzte Kontrast bringt am Ende in keinem Lauf mehr Treffer als die Fokussierung ohne Verstärkung.

| Richtige Zuordnung und Rechnung je 96 Prüfaufgaben | 11901 | 11902 | 11903 | 11904 |
|---|---:|---:|---:|---:|
| BB unverändert, Pflichtwahl | 59 | 61 | 59 | 67 |
| BD1 gewichtet | 64 | 64 | 60 | 66 |
| Ungewichtet | 64 | 63 | 60 | 65 |
| Vertauschte Gewichte | 64 | 63 | 59 | 65 |
| Reine Erfolge | 64 | 63 | 61 | 68 |
| Ersten Versuch wiederholen, nach Erfolg signiert | 60 | 63 | 60 | 62 |
| BD2 begrenzter Kontrast | 59 | 61 | 58 | 64 |
| Fokussierung allein | 59 | 61 | 58 | 64 |
| Vertauschter Kontrast | 59 | 61 | 58 | 64 |
| Erstverteilung erneut beobachten | 59 | 61 | 59 | 67 |

**Zeitversetzte Wirkung.** Gegenüber BB gewinnt BD1 gewichtet 5/3/1/1 neue Fälle und verliert 0/0/0/2 bisherige Treffer. Nach dem zweiten Unterrichtsblock gehen gegenüber dem Zwischenstand im ersten Fachblock 5/0/0/2 Treffer verloren. Auch reine Erfolge verlieren zwischen den Blöcken 3/1/1/2 Treffer. Gegenüber BB bleibt bei reinen Erfolgen jeder frühere Treffer erhalten. Jede Lernaufgabe hatte mindestens eine erfolgreiche Handlung. Dadurch deckt die Erfolgsauswahl alle 96 Aufgaben ab. Sie wiederholt erfolgreiche Schritte bis zum gleichen Budget.

**Warum ein großer Kontrast kein Beleg ist.** Vor dem Training repariert die Fokussierung 22/30/18/26 Fehler und verursacht jeweils 24 neue. Das logarithmische Wahrscheinlichkeitsverhältnis der neuen Wahl ordnet Reparaturen fast immer unter Verschlechterungen ein (AUC 0,00947/0,00278/0,00463/0,01282). Die zweite Sicht entfernt bei einer bloßen Nachfrage auch den notwendigen Gegenstand. Als alternative Diagnose steigt die maximale Wahrscheinlichkeit bei 22/28/16/24 Reparaturen, aber auch bei je einer Verschlechterung und vielen unveränderten Entscheidungen. Diese Beobachtung begründet einen neuen Vergleich auf neuen Aufgaben. Die vorab festgelegte Auswertung bleibt unverändert.

**Reichweite.** Der Auftrag bestimmt Fragestellung und Schutzgrenzen. Aufgaben, Fokussierung, Verteilungsbildung und Lernregeln sind von ChatGPT vorgegeben. Gelernt werden ausschließlich 2.500 Matrixeinträge je Arm. Aufgabensprache und Rollen der Felder sind synthetisch und wiederholen sich über Starts. Keine Aussage über freie Reflexion, Tokenlernen, BC4 oder eine neue Lernstrategie. Der isolierte Prozess sieht alle zu vergleichenden Matrizen, wendet jede separat auf dieselbe aktuelle BB-Beobachtung an und erhält keine Lösungen. Ein frischer Prozess in umgekehrter Reihenfolge reproduziert alle Endausgaben einschließlich Nulladapter. Die vollständigen Rechnungen und Prognosen bleiben flüchtig. Die Auswertung liefert Zählwerte und Prüfsummen.

**Nachbau** auf CPU mit Python 3.12.16 und NumPy 2.3.5 ab 9826846190 plus diesen Dateien. Im Projektstamm ausführen.

```bash
PYTHONPATH=src:scripts python -B -m unittest discover -s tests -p test_repair11bd.py -v
PYTHONPATH=src:scripts python -B scripts/study11bd.py
```

Zehn Tests in 0,52 s bestanden. Vollständiger Lauf in 7,19 s einschließlich Prozessstarts. Der vorherige Durchlauf mit getrennter BB-Auswertung je Matrix dauerte 26,74 s und lieferte dieselben Ausgaben. Je Arm und Start 192 Updates, gemeinsame Erhebung von drei Beobachtungen je Lernfall. Keine Messung gleicher Wandzeit je Arm. Keine Fehler oder übersprungenen Tests im abschließenden Lauf.
