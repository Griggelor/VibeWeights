# PT11AL · Welche Erfahrung fehlt dem Schüler?

23. Dezember 2026 · [Vorabplan](PT11AL_PLAN.md) · [Eigener Aufbau und Verhalten](SELF11AL.md) · [Kurs, Quellen und Reproduktion](COURSE11AL.md) · [Evidenz](evidence/pt11/self11al/) · [Roadmap](ACTIVE_ROADMAP.md)

**Wissen über den eigenen Aufbau verändert die Entscheidungen.** Die korrekte Angabe darüber, welche Fächer Gewichte teilen, ändert die Übungswahl in 13 von 36 Fällen gegenüber einer verdeckten Angabe. Der mittlere Prüfverlust steigt leicht. Ein einzelner eigener Versuch erkennt dagegen 70 von 72 Kopplungen und Trennungen zwischen Fächern richtig. Der Schüler kann damit einen Teil seines Aufbaus überprüfen, ohne den Nutzen einer Übung zuverlässig vorherzusagen.

**Das Ausprobieren der Folgen ist bisher aussichtsreicher.** In einem zusätzlichen Vergleich auf neuen Initialisierungen wählt ein früher gelernter Schätzer mit korrektem Selbstbild 19-mal die bessere von zwei Übungen. Auf Kopien ausprobiert gelingt das mit anderen Übungsbeispielen 27-mal und mit den geplanten Beispielen 30-mal. Der Vergleich kostet 20 zusätzliche Aktualisierungen pro Entscheidung. Die Prüfungen verwenden dasselbe Material. Die Revision der Angaben und das Auslösen der Probe sind programmiert. [Aufbau, Kontrollen und Aussagegrenzen](SELF11AL.md).

| Kriterium | Ausschlaggebender Befund | Erfüllt |
|---|---|---|
| Fehlende Verbindungen suchen | Bei 16 Antworten 1.863 gegenüber 1.746 und 1.749 Treffern. Bei gleicher Gewichtung der Antwortklassen ändert sich die Rangfolge. | Ja |
| Zustand des Gegenstands | Bildfolge 91,74 mm gegenüber 35,52 mm mit dem letzten Messwert | Nein |
| Wiederfinden | Vier zusätzliche Spuren bei gleicher Fremdwahl. Zweite Kamera schlägt nicht beide zeitversetzten Vergleiche. | Nein |
| Kosten der Rückfrage | Vorteil gegenüber der zweiten Kamera nur bei voller Abdeckung und mit Lehrerhilfe | Nein |
| Gemeinsamer Experte | Alle 91 geeigneten Ersetzungen widerlegt und zurückgesetzt | Nein |
| Dauerhafte Ersparnis | Kein gemeinsam über alle Phasen gehaltener Erfolg im primären Vergleich | Nein |
| Eigenes Funktionsmodell | Andere Übungswahl, aber kein kleinerer Prüfverlust | Nein |

Damit ist eines von sieben vorab festgehaltenen Kriterien erfüllt. Die zusätzlichen Analysen verändern diese Zählung nicht. Keine automatische Übernahme, Kernänderung oder Versetzung zu PT12.

## Wo ist der Würfel nach einem Handgriff?

Zwölf reale Aufnahmen von vier TriFinger-Robotern. Je Gerät zwei Aufnahmen zum Lernen und die dritte zur Prüfung. Anders als bei der reinen Greiferstellung in PT11AK gibt es eine Referenz für die Lage des Würfels selbst. Sie wird aus den Kameras geschätzt und ist von den Befehlen getrennt. Es handelt sich nicht um unabhängige externe Messtechnik oder einen gesicherten Ortswechsel. [Aufteilung und Messverfahren](COURSE11AL.md).

- **Fingerbewegung und Kontakt.** Die Gelenke ändern sich in allen zwölf Aufnahmen. Das zuerst gewählte Rohsignal über 0,05 liegt bei allen 1.398 Prüfzeitpunkten an und taugt deshalb nicht zur Unterscheidung. In einer [Zusatzprüfung mit individueller Ruheannahme](evidence/pt11/self11al/force.json) gibt es in allen zwölf Aufnahmen ein anhaltendes Signal von mindestens zwei Fingern.
- **Transport.** Verglichen werden die Würfelpositionen kurz vor und nach diesem Signal. In sechs von zwölf Aufnahmen beträgt die Verschiebung bei der mittleren Zusatzschwelle mindestens 20 mm. Die beiden anderen Schwellen liefern sieben bzw. sechs. Die Messpunkte beschreiben die zeitliche Nähe zu einer Kraftänderung. Ein sicherer Griff lässt sich daraus allein nicht ableiten.
- **Ergebnis.** In zwei der vier Prüfaufnahmen gelangt der Würfel an mindestens einem ausgewerteten Zeitpunkt näher als 20 mm an die Zielposition. Am jeweils letzten ausgewerteten Zeitpunkt beträgt der Abstand etwa 229, 35, 138 und 62 mm in der Reihenfolge der Geräte 1, 3, 4 und 5. Vorübergehende Zielnähe und dauerhafter Erfolg müssen getrennt werden.

| Vorhersage 0,5 Sekunden später | Bewegung ab 20 mm | Kleinere Bewegung | Gleiches Gewicht beider Gruppen |
|---|---:|---:|---:|
| Bildfolge | 109,03 | 74,44 | 91,74 |
| Einzelzeitpunkt | 107,74 | 73,69 | 90,71 |
| Bisherige Drehmomentbefehle | 102,80 | 58,50 | 80,65 |
| Letzte protokollierte Position | 67,32 | 3,73 | 35,52 |
| Lineare Fortschreibung | 69,99 | 7,03 | 38,51 |

Mittlerer räumlicher Fehler in Millimetern. Von 1.398 Fenstern erfüllen 41 die Bewegungsschwelle, die übrigen 1.357 enthalten wenig Bewegung. Die beiden einfachsten Verfahren erhalten direkten Zugriff auf die aktuelle Position. Der Vergleich mit dem Einzelzeitpunkt gibt beiden Bildverfahren denselben Kamerazugang. Auch dort gibt es keinen Vorteil für die zeitlichen Differenzen. [Daten](evidence/pt11/self11al/cube.json).

## Wiederfinden nach einer Unterbrechung

Die [lokale Suche](TRACK11AL.md) behält die frühere Entscheidung und sucht nur bei Enthaltung in weiteren Regionen. Die 72 paarweise vergleichbaren Unterbrechungen stammen aus denselben 135 MOT16-Ereignissen. Pro Zelle sind Treffer und Fremdentscheidungen genannt.

| Methode | Rückkehr | Nach fünf Bildern | Nach 15 Bildern |
|---|---:|---:|---:|
| Stärkste frühere Wahl | 45 / 13 | 49 / 10 | 51 / 10 |
| Acht Pfade | 38 / 31 | 37 / 30 | 44 / 27 |
| Frühere Wahl mit Regionssuche | **49 / 13** | 50 / 11 | 53 / 11 |

Die Suche benötigt zusätzlich 2.327 Regionsbeschreibungen über 33 Suchvorgänge. Bei Rückkehr sinken die Enthaltungen von elf auf fünf, sonstige Fehler steigen von drei auf fünf. Später gibt es jeweils eine zusätzliche Fremdentscheidung gegenüber der früheren Wahl. [Spurwerte](evidence/pt11/self11al/track.json).

Bei den getrennten Würfelspuren wird eine Sichtlücke von fünf Bildern gesetzt. An den **identischen Rückkehrpunkten** sinkt der mittlere Positionsfehler von 78,75 mm mit einer Kamera auf 77,94 mm mit beiden aktuellen Ansichten. Ersetzt man bei demselben Leser die zweite Ansicht durch ihr früheres Bild, steigt er auf 78,03 mm. Ein eigener Leser, der bereits mit der zeitversetzten Ansicht gelernt hat, erreicht aber 77,33 mm. Da der aktuelle Zweitblick nur eine der beiden Zeitkontrollen schlägt, werten wir den zweiten Teil vorsichtig als nicht erfüllt. Natürliche Mehrkameraverdeckung unter konkurrierenden Personen bleibt offen.

## Welche Frage bringt den Schüler weiter?

Das Experiment lässt den Schüler nach bisher schwach verbundenen Ausgabemustern suchen. Beim Kauf der nächsten Antwort sieht er die eigenen Aktivierungen. Die tatsächlichen Klassenpaare kennt nur die Auswertung. Im vorab ausgewählten Fehlerarm ergeben sich über vier Linien und drei Beziehungen jeweils 3.072 Prüfziehungen.

| Wahl | 8 Antworten | 16 | 32 | 64 | 128 |
|---|---:|---:|---:|---:|---:|
| Fehlende Verbindungen | 1.513 | **1.863** | 1.993 | 1.997 | 1.990 |
| Unsicherheit | 1.743 | 1.746 | 1.974 | 2.125 | 1.798 |
| Zufall | 1.586 | 1.749 | 1.712 | 1.775 | 2.055 |

Der Vorteil bei 16 Antworten beträgt 117 Treffer gegenüber Unsicherheit und 114 gegenüber Zufall. Unter den insgesamt 192 gekauften Lehrantworten liegen bei der Brückensuche 171 verschiedene Kombinationen innerhalb der jeweiligen Aufgabe und Linie vor, bei den anderen Verfahren je 146. Allein diese Vielfalt garantiert keinen späteren Erfolg. Mit idealen Eingaben erreicht die Brückensuche bei 16 Antworten 2.363 Treffer.

**Einschränkung.** Die vollständig zurückgehaltenen Paarungen erzeugen ungleiche Anteile der Antworten Ja und Nein. In einer Gruppierungsprüfung sind nur 42 von 256 Antworten positiv. Eine pauschale Verneinung würde dort die 75-Prozent-Schwelle überschreiten. Bei einer [nachträglichen Neugewichtung](evidence/pt11/self11al/balance.json) zählen beide Klassen gleich. Dann erreicht bei 16 Antworten Unsicherheit 62,27 %, Brückensuche 60,28 % und Zufall 56,62 %. Die vorab festgelegte Trefferschwelle ist damit erfüllt, ein allgemeiner Vorteil der Brückensuche bleibt offen.

## Rückfragen und andere Ausführungen

[IXMAS](QUESTIONS11AL.md) enthält mehrere Ausführungen derselben Handlung. Die zweite Kamera beobachtet dasselbe Ereignis. Eine andere Person zeigt die Handlung erneut. Ihre Zuordnung benötigt die beim Lehrer bekannte Handlungsklasse. Das ist eine Form von Hilfestellung und kein selbstständiges Wiederfinden. Der Leser lernt Fehlerwahrscheinlichkeit, mögliche Korrektur und möglichen Schaden je Kontext und zieht die vereinbarten Kosten ab.

| Abdeckung | Antworten | Wahl mit Vermittlung | Zweite Kamera | Immer vermittelte Aufnahme | Wahl ohne Vermittlung |
|---|---:|---:|---:|---:|---:|
| 50 % | 76 | −0,07 | +7,92 | +6,60 | −12,96 |
| 75 % | 114 | +6,58 | +8,88 | +16,90 | −22,40 |
| 100 % | 152 | +7,58 | −0,16 | +13,20 | −34,16 |

Bei voller Abdeckung fragt die Auswahl 118-mal nach einem vermittelten Beispiel und 34-mal nach der zweiten Kamera. 90 von 152 Antworten stimmen. Die Wahl korrigiert gegenüber der direkten Antwort 48 Fehlurteile und erzeugt sechs neue. Der Nutzen bleibt hinter der ständigen Vermittlung. Die feste zweite Kamera wird nur bei voller Abdeckung übertroffen.

Beim Entzug einer widersprüchlichen Szene verschwinden vier zugehörige Varianten und acht abhängige Bestätigungsdatensätze. Ohne Vermittlung fallen nur vier Varianten weg. Die neu gelernte Auswahl mit Vermittlung nutzt bei voller Abdeckung danach in allen 152 Fällen die zusätzliche Ausführung. In beiden Bedingungen bleiben null Referenzen auf die entzogene Szene. Das Wiedereinlesen reproduziert Auswahl und Messungen. [Einzelwerte](evidence/pt11/self11al/ask.json).

## Kann ein gemeinsamer Weg zwei Experten vertreten?

Von 96 Aufgaben liefern 63 stabile und 28 revidierte Aufgaben je zwei geeignete bestehende Wege. Fünf Aufgaben gehen mangels geeigneter Paarung nicht in den Vergleich ein. In einer Kopie lernt ein neuer gemeinsamer verborgener Teil mit 48 Einheiten und zwei Ausgängen aus 512 Antworten beider Lehrer. Die frühere Spezialisierung bleibt aktiv. [Versuchsaufbau](SWITCH11AL.md).

| Aufgaben | Prüfart | Fälle je Ausgang | Abweichungen früherer / neuerer Weg |
|---|---|---:|---:|
| Stabil | Gezielt widerlegen | 4.032 | 1.993 / 2.590 |
| Stabil | Repräsentativ | 8.064 | 1.507 / 1.899 |
| Stabil | Lehrer uneinig | 4.025 | 971 / 1.217 |
| Revidiert | Gezielt widerlegen | 1.792 | 1.505 / 1.201 |
| Revidiert | Repräsentativ | 3.584 | 1.118 / 943 |
| Revidiert | Lehrer uneinig | 1.508 | 507 / 397 |

Alle 91 Kandidaten verfehlen die exakte Übereinstimmung. Alle 91 Kopien werden wiederhergestellt. Das widerlegt diesen Versuch einer gemeinsamen Darstellung. Anders spezialisierte Teilfunktionen oder ein gemeinsamer Weg mit verbleibenden privaten Ergänzungen bleiben möglich.

## Was nach drei längeren Pausen übrig bleibt

Je Linie und Variante 480 Fachblöcke mit 2.400 Aktualisierungen. Die 112.680 Beispieldarbietungen enthalten Wiederholungen. Die vier ersten Varianten verfügen über 50.304 Bankparameter, die offene Variante über 75.456. Gezählt sind richtige Benennungen von jeweils 2.304 über vier Startwerte. Die Pausen betreffen nacheinander Brustbewegung, Bild und Knöchelbewegung. Die übrigen Fächer lernen weiter.

| Bank | Beginn der Pausen | Pause 1 | Pause 2 | Pause 3 | Nach Entzug | Aktive Zeilenbesuche je Kurs |
|---|---:|---:|---:|---:|---:|---:|
| Getrennt | 2.119 | 2.124 | 2.110 | 2.109 | 2.051 | 3.605.760 |
| Gemeinsam | 1.983 | 2.130 | 2.096 | 2.089 | 2.109 | 10.817.280 |
| Nach Fehler | 2.089 | 2.059 | 2.053 | 2.057 | 2.024 | 3.253.860 |
| Nach Gewinn | 2.081 | 2.065 | 2.003 | 1.996 | 1.963 | 3.253.860 |
| Offen | 2.045 | 2.046 | 2.016 | 2.028 | 1.965 | 4.704.840 |

Bei den Beziehungen zählt für eine dauerhafte Schwelle jeder spätere Messpunkt einschließlich größerer Budgets und des Neuaufbaus ohne 22 verknüpfte Fenster. Zahlen in der nächsten Tabelle bedeuten je zwölf Aufgaben und Linien zuerst einmal erreicht, danach durchgehend gehalten.

| Bank | Direkter Unterricht | Mit 16 zusätzlichen Quellantworten |
|---|---:|---:|
| Getrennt | 5 / 1 | 3 / 0 |
| Gemeinsam | 8 / 4 | 7 / 0 |
| Nach Fehler | 4 / 0 | 4 / 0 |
| Nach Gewinn | 4 / 0 | 7 / 0 |
| Offen | 4 / 1 | 4 / 1 |

Im primären Vergleich bleibt kein gemeinsam dauerhaft gelöster Fall, für den sich eine Ersparnis berechnen ließe. Nur in der offenen Variante gibt es einen solchen Fall. Dort werden direkt 32 Antworten und mit Vorunterricht insgesamt 48 benötigt. Die neue Aufgabe und die strengere Prüfung unterscheiden sich von PT11AK. Der Befund ersetzt frühere Ergebnisse nicht. [Lernkurven](evidence/pt11/self11al/roles.json) · [Nachrechnung](evidence/pt11/self11al/summary.json).

## Schutz und Reichweite

Vier Kurslinien und acht weitere Traumlinien wurden an den bisherigen Siegeln geprüft. Je Linie 1.024 Kernprüfungen, 256 private Prüfungen und 8.704 Textwerte. Die alten seltenen und abhängigen Wege blieben bei den Prüfungen unverändert. Alle 20 Kurse reproduzieren ihre Bank einschließlich Optimierer nach dem Wiedereinlesen und nach dem bereinigten Neuaufbau. Die zusätzlichen Versuche zur eigenen Lernweise hatten keinen Zugriff auf den Weltbildkern. Die vier Initialisierungen je Versuchsgruppe verwenden gleiches Material. Es gibt pro Bewegungsfach nur eine Prüfperson. Die nächste Runde muss insbesondere die Wahl des Prüfaufwands und die Verallgemeinerung auf andere Personen untersuchen.
