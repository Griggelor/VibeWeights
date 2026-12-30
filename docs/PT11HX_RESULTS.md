# PT11HX · Wie viel des Vorteils erklärt die Umkehr?

[Vorabplan nach HT](PT11HX_PLAN.md) · [Lernregel](../src/vibeweights/anticipate11hx.py) · [Versuch](../scripts/anticipate11hx.py) · [Tests](../tests/test_anticipate11hx.py) · [Belege](evidence/pt11/choice11ht/hx.json) · [Nachrechnung](evidence/pt11/choice11ht/verify_hx.py)

**Die Vorhersage der Zuverlässigkeit hilft bei exakter Umkehr. Bei einer unabhängig gezogenen neuen Regel geht der Vorsprung verloren.** Die Hypothese einer allgemein besseren Wahl ist damit nicht bestätigt. Bei stabilen ungleich gewichteten Aufgaben entscheidet die einfache fortlaufende Korrektur deutlich besser.

## Was gelernt wurde

Die Unterrichtsspuren der [HT-Runde](PT11HT_RESULTS.md) sind jetzt Entwicklungsdaten. Je Tätigkeit wird vor jeder tatsächlich ausgeführten Aktion aus der bisherigen Fehlergeschichte ein Merkmalsvektor berechnet. Merkmale sind Verlaufslänge, Widerspruch zum Startkopf sowie Fehlerhäufigkeiten pro Weg seit Beginn und auf den letzten vier Kontakten. Auch das Umkehrsignal ist eingebaut. Die Fehler der aktuellen Aktion werden erst als Ziel benutzt. Der Rechner passt neun lineare Schätzungen mit 24 Eingängen und quadratischer Regularisierung 24 an. Er nutzt 23.040 Beobachtungen, darunter gleiche Anfänge in mehreren Verläufen. Er erhält weder Ergebnisse der Abschlussprüfungen noch die Regelart. Der frühere GP2-Fit bleibt eingefroren.

Der geschätzte Vorsprung vor der Zufallsschwelle 0,5 erhält eine Untergrenze von 0,01 und wird kubiert. Beide Entscheidungen sind gesetzte Versuchsparameter. Die resultierenden Gewichte steuern den gleichen normierten Kopf wie HT. Der Export braucht 889–961 Byte einschließlich JSON. Die einfache Zusatzkontrolle kehrt die laufend korrigierte Zeile um, wenn der GP2-Startkopf bei mehr als der Hälfte der letzten bis zu vier Kontakte irrte.

## Nachprüfung auf 64 neuen Starts von 25152 bis 25215

Je Zeile 1.536 Dreieraufträge. In der letzten Lage jeder Familie wechseln zwei Tätigkeiten nach einem Drittel der Kontakte zu unabhängig gezogenen Richtungen. Exakte Gleichheit und exakte Umkehr sind dabei ausgeschlossen. Die Prüfungen sind gepaart. Die Vorhersage erhält keine Kennung der Lage.

| Familie und Verlauf | HX | HT | Projektion | Einfache Zusatzkontrolle | Stärkste Kontrolle | Siege / Niederlagen | Selten HX / HT |
|---|---:|---:|---:|---:|---|---:|---:|
| Ungleich, stabil | 1.017 | 1.036 | 1.106 | 1.079 | Projektion 1.106 | 14 / 41 | 331 / 331 |
| Ungleich, Umkehr | 890 | 768 | 329 | 532 | HT ohne Projektion 784 | 39 / 15 | 306 / 285 |
| Ungleich, schleichend | 627 | 633 | 604 | 531 | HT 633 | 20 / 27 | 284 / 288 |
| Ungleich, neue Regel | 648 | 673 | 626 | 553 | HT und HT ohne Projektion 673 | 21 / 27¹ | 288 / 292 |
| Drei Achsen, stabil | 1.480 | 1.463 | 1.480 | 1.464 | Projektion 1.480 | 22 / 14 | 360 / 348 |
| Drei Achsen, Umkehr | 1.326 | 1.156 | 360 | 747 | HT ohne Projektion 1.177 | 46 / 9 | 336 / 300 |
| Drei Achsen, schleichend | 750 | 752 | 691 | 626 | HL erweitert 789 | 19 / 31 | 294 / 283 |
| Drei Achsen, neue Regel | 769 | 790 | 715 | 644 | HL erweitert 821 | 17 / 34 | 303 / 293 |

¹ Gegen HT ohne Projektion. Gegen HT selbst 23 zu 28. Seltene Einzelaufgaben höchstens 384 je Lage. Bei Wechsel bleiben bei den unberührten Tätigkeiten jeweils 679 von 768 korrekten Antworten gegenüber 680 mit HT und bei drei Achsen 750 gegenüber 740. Für die zwei Umkehrlagen verbleiben nach Entfernen der zwei stärksten positiven Startdifferenzen gegenüber der stärksten Kontrolle noch +84 und +130. Dieser nachträgliche Robustheitsvergleich ersetzt keine weitere Stichprobe.

Nur beide Umkehrlagen erfüllen alle drei vorab festgelegten Anforderungen. Für den nächsten Versuch ist es wichtig, lokale Änderungen einzelner Merkmale, Rauschen und wiederkehrende Regeln von Anfang an einzubeziehen. Das Training enthielt keine abrupten frei gezogenen Ablösungen. Offen ist, ob der Nachteil aus dieser Lücke, der Darstellung oder dem kurzen Verlauf stammt.

## Rechenaufwand bei gleichem Unterricht

[Kostenmessung](evidence/pt11/choice11ht/cost.py) auf zwölf früheren stabilen Läufen 24928–24939, je 40 Kontakte über vier Tätigkeiten. CPU-Prozesszeit in Millisekunden. Reihenfolge pro Start gemischt und Caches der Richtungsräume vor jedem Verfahren geleert. Einschließlich Aufbau ab bezahltem Unterricht, Kontaktvorhersagen und Erzeugen der Schlusszeilen. Ohne frühere Käufe, Koeffiziententraining, Prozessstart oder Prüfung. HT und HX führen pro Handlung neun Kandidatenstimmen aus. Im Messpfad werden auch die HT-Vergleichsprognosen gebildet. Die Zeiten sind keine Hardwarezusage.

| Verfahren | Minimum | Median | Maximum |
|---|---:|---:|---:|
| GP2 | 5,259 | 9,421 | 28,304 |
| Nur Projektion | 0,832 | 1,367 | 1,642 |
| HL erweitert | 189,261 | 231,741 | 303,014 |
| HT | 332,734 | 374,093 | 494,329 |
| HX | 269,592 | 377,886 | 467,076 |

Die zusätzliche Rechnung entsteht während des Lernens. Im isolierten Einsatz benötigen alle Varianten nur vier Zeilen mit je neun Koeffizienten. Eine günstige Vorauswahl vor dem Berechnen aller Richtungsräume ist sinnvoll zu prüfen. Für HX bestätigt die unabhängige Rechnung alle 216 Koeffizienten mit rationaler Arithmetik sowie die 20.480 Entscheidungen und 14 Prüfwege.
