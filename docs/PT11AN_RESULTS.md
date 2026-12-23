# PT11AN · Was lernt ein Schüler aus seiner eigenen Unterrichtsfolge?

23. Dezember 2026 · [Messplan](PT11AN_PLAN.md) · [Aufbau und Reproduktion](COURSE11AN.md) · [Auswertung](evidence/pt11/autonomy11an/summary.json) · [Roadmap](ACTIVE_ROADMAP.md)

**Der Schüler konnte über längere Zeit eigene Übungen entwickeln und aus ihren Folgen lernen. Er erkannte noch nicht zuverlässig, wann er seine Lernstrategie ändern sollte.** In einer Linie wählte er 140 von 144 Mal dasselbe Fach. Die Methode aus dieser Linie führte bei einem neuen Schüler zu 94 von 96 Entscheidungen für ein anderes einzelnes Fach. Die übertragene Methode senkte den Verlust im Mittel leicht, half aber nur vier von acht Empfängern. Keines der vier vorab festgelegten Leistungskriterien ist erfüllt. Die technischen Schutzprüfungen sind davon getrennt.

## 1 · Vom Grundwissen zum eigenen Unterricht

Vier private neuronale Schüler starten mit je 96 bestätigten Beobachtungen pro Fach. Sie treffen insgesamt 576 Entscheidungen. Die nächste Entscheidung baut auf den vorherigen Gewichten, den eigenen bisherigen Fragen und den früheren Lernfolgen auf. Zusammen erproben sie 180 neue Varianten in ihren vier getrennten Verläufen. 114 davon nutzen sie mehrmals. Ein Vorschlag wird in jedem dritten Durchgang erzwungen. Die Wiederverwendung ist frei. Es gibt acht vorgegebene Bausteine für Auswahl und Mischung von Eingaben. Die Zahlen messen unterschiedliche Varianten pro Linie und keine 180 voneinander unabhängigen Fähigkeiten.

Die Tabelle zeigt, wie gut jeder Schüler nach 24 weiteren Schritten in den beiden jeweils anderen Fächern in dem pausierten Fach abschneidet. Jedes Fach wird ausgehend vom selben Endzustand separat geprüft. Kleinere Kreuzentropie ist besser. Die letzte Spalte misst eine weitere Anwendung der gelernten Repräsentationen mit 18 beschrifteten Beispielen je Fach am Ende des Kurses.

| Lernverfahren | Späterer Verlust | Richtige von 2.304 | Neue Antworten | Gruppierung von 2.304 |
| --- | ---: | ---: | ---: | ---: |
| Eigene Entscheidungen und spätere Rückmeldung | 0,72814 | 1.789 | 852 | 2.005 |
| Zyklischer Wechsel mit zufälliger Wiederholung | 0,67246 | 1.816 | 1.152 | 2.026 |
| Schwächstes Fach mit PT11AM | **0,61840** | 1.842 | 1.152 | 1.976 |
| Identische eigene Fragen, Übung mit PT11AM | 0,71031 | 1.765 | 852 | 2.009 |
| Sofortige Rückmeldung | 0,64216 | 1.852 | 1.052 | 1.988 |
| Ohne Selbstbeobachtung in der Wahl | 0,63675 | 1.843 | 1.080 | 1.932 |
| Zusatzkontrolle mit zyklischer Wahl und PT11AM | 0,65912 | 1.842 | 1.152 | 1.982 |

Jede Zeile kostet nach der Grundausbildung 6.912 experimentelle Einheiten über alle vier Linien. Die vollständige Methode nutzt 6.060 davon für Aktualisierungen und 852 für Antworten. Gegen die exakt gleiche Folge von Fragen mit dem bisherigen Erzeuger erzielt sie 24 zusätzliche richtige Antworten, aber eine schlechtere Kreuzentropie. Die Wahrscheinlichkeiten zählen bei diesem Maß mit. Die gesonderte Gruppierungsprüfung zeigt ebenfalls keinen einheitlichen Vorteil. Die Aufgaben verwenden neu kombinierte, bereits gelernte Klassen. Ein offener Wissenstransfer im Alltag ist damit nicht belegt.

**Zeitlicher Verlauf vor der Pause.** Der Verlust sinkt von 0,80437 nach der Grundausbildung auf 0,52599 nach 72 Entscheidungen. Nach 144 Entscheidungen liegt er bei 0,67651. Die Treffer fallen vom Zwischenstand 1.885 auf 1.807. Die Methode sieht ihren Prüfstand nicht und kann keinen nachträglich optimalen Haltepunkt auswählen. In den Verlauf fallen zwei künstliche Umbauten. Der Zwischenstand ist kein Beleg für eine allgemein optimale Kurslänge.

## 2 · Kann ein anderer Schüler die Methode anwenden?

Je zwei neue Schüler pro Linie bekommen neue Bilder und sechs weitere Tätigkeiten. Der Erwerbsprozess gibt nur die Regressionsstatistiken und die Übungsvarianten mit ihrer bisherigen Nutzung und Bewertung weiter. Die Kontrollgruppe startet mit den gleichen PT11AM-Parametern und ohne PT11AN-Erfahrung. Alle acht Paare verwenden identische Starts innerhalb eines Paars, aber eigene tatsächliche Lernverläufe.

| Verfahren | Späterer Verlust | Richtige von 4.608 | Neue Antworten |
| --- | ---: | ---: | ---: |
| Mit übertragener Erfahrung | 0,78400 | 3.579 | 1.132 |
| Ohne PT11AN-Erfahrung | 0,80996 | 3.517 | 1.156 |
| Zyklische Wiederholung | **0,68821** | 3.709 | 1.536 |
| Schwächstes Fach mit PT11AM | 0,80118 | 3.566 | 1.536 |
| Zyklische Wahl mit PT11AM | 0,71900 | 3.667 | 1.536 |

**Vier von acht Vergleichen gewonnen, mindestens fünf waren gefordert.** Mit 62 zusätzlichen Treffern gegenüber dem neuen Start ist eine Weitergabe im Einzelfall plausibel. Das Ergebnis ist ungleich verteilt. Der Vorteil beim Verlust beträgt im Mittel 0,02596. Ohne den größten Einzelvorteil verbleiben rechnerisch 0,00416. Alle acht Vergleiche bleiben in der Hauptwertung. Beim rechten Bein verbessert sich der Verlust von 0,48053 auf 0,40230. Bei Rumpf und Bildern ändert er sich jeweils um weniger als 0,001. Die acht Schüler teilen vier Methoden und dieselben Prüfdaten.

## 3 · Wie gut versteht der Schüler seine eigenen Nebenwirkungen?

Nach den Umbauten gibt es 768 Prognosen für das jeweils nicht geübte Fachpaar über vier Linien. Die Tabelle zeigt mittlere quadratische Fehler der vorab geschätzten Verluständerung. Der Schüler sieht die Prognosefehler des Fortschrittsbestands. Die Prüfdaten werden erst in einer getrennten, exakt reproduzierten Wiedergabe verwendet.

| Auswertung | Eigene geglättete Prognose | Letzte Beobachtung | Keine Änderung erwartet |
| --- | ---: | ---: | ---: |
| Rückmeldebestand | 0,001044 | 0,001376 | **0,000695** |
| Fortschrittsbestand | 0,000942 | 0,001247 | **0,000597** |
| Unabhängige Prüfung | 0,001298 | 0,001686 | **0,000923** |

Das Glätten hilft gegenüber dem letzten Einzelwert. Die Nullprognose ist in beiden Umbauphasen stärker. In den ersten sechs Durchgängen nach dem jeweiligen Umbau beträgt der Fehler auf der unabhängigen Prüfung 0,007313 und anschließend 0,000438. Auch später ist die Nullprognose mit 0,000353 besser. Dem Schüler die eigenen Prognosen für die Wahl zu geben verschlechtert hier das Behalten. Der Vergleich ohne diese zwei Eingaben erreicht 0,63675 gegenüber 0,72814. Das ist eine Aussage über diese Schätzung, keine Grenze für Selbstbeobachtung im Allgemeinen.

## 4 · Weshalb bleibt der Schüler bei einer Gewohnheit?

| Linie | Eigene Wahl Bild / Arm / Bein | Neue Antworten Bild / Arm / Bein | Späterer Verlust |
| --- | --- | --- | ---: |
| 16521 | 57 / 50 / 37 | 128 / 136 / 116 | 0,61515 |
| 16522 | 65 / 67 / 12 | 96 / 116 / 28 | 0,66094 |
| 17521 | 63 / 50 / 31 | 72 / 48 / 76 | 0,73689 |
| 17522 | 140 / 1 / 3 | 32 / 0 / 4 | 0,89958 |

Die Linien 16521 und 17522 nutzen dasselbe Gesamtbudget. Die erste fragt 380 Antworten nach, die letzte nur 36. Jeweils vier fest eingeplante Folgeschritte betreffen die beiden übrigen Fächer. Die Linie 17522 übt den Arm deshalb weiterhin, erschließt aber keine neuen Armbelege. Der unmittelbare Lerngewinn, die Wirkung der anderen Fächer und die längerfristige Veränderung des bekannten Bestands sind in der Rückmeldung nur teilweise zu trennen.

### Nachträgliche Diagnose der vergangenen Zeit

Die letzte Armwahl liegt bei Linie 17522 am Ende 139 Durchgänge zurück. Der gelernte Koeffizient für die seit der Wahl vergangene Zeit beträgt −0,27105 je zwölf Durchgänge. Am Endstand entspricht das allein einem Beitrag von etwa −3,14 zur Ertragsschätzung. Die tatsächlich beobachteten Erträge sind auf −1 bis +1 begrenzt. Eine lineare Schätzung kann somit weit über die beobachtete Skala hinausgehen. Der Wert am Ende erklärt für sich genommen keine frühere Handlung.

Im [Zusatzversuch](../scripts/age11an.py) flacht nur dieses Zeitmerkmal ab. In Linie 17522 verändern sich die Entscheidungen auf 107 / 29 / 8. Die längste Phase ohne eigene Armwahl verkürzt sich von 139 auf 44 Durchgänge. Der spätere Verlust sinkt auf 0,78817. Von den vier ursprünglichen Schülern profitieren zwei, von vier weiteren einer. Bei diesen vier weiteren steigt der mittlere Verlust von 0,66290 auf 0,67849. Kein allgemeiner Ersatz der ursprünglichen Methode und keine feste Mindestquote für ein Fach.

### Nachträgliche Diagnose der Umbauten

Wir haben die vollständige Folge von Übungsvektoren und Antworten auf einer zweiten Bank ohne Umbau wiederholt. Ein weiterer Vergleich lässt den Schüler bei unveränderten Wegen selbst neu wählen. Die Ausgangszustände einschließlich der ersten 48 bzw. 32 Entscheidungen stimmen überein.

| Späterer Verlust | Ausgangslinien | Empfänger |
| --- | ---: | ---: |
| Hauptlauf mit Umbauten | 0,72814 | 0,78400 |
| Stabile Wege, exakt dieselben Übungseingaben | 0,83570 | 0,73396 |
| Stabile Wege, eigene neue Wahl | 0,82615 | 0,74473 |
| Stabile Wege, zyklische Wiederholung | 0,79077 | 0,64612 |

Bei den Ausgangslinien ist der Verlust mit stabilen Wegen größer, obwohl bei gleichen Eingaben 1.829 statt 1.789 Bezeichnungen stimmen. Bei den Empfängern helfen stabile Wege auch beim Verlust. Die Umbauten allein erklären die späteren Schwierigkeiten nicht. Bei den Empfängern ist die zyklische Wiederholung auch ohne Umbau klar stärker.

## 5 · Expansion, Träumen und Schutz

Drei von vier privaten Erweiterungen bestehen die Vorprüfung. Sie lösen auf den späteren Prüffällen zusammen elf zuvor falsch beantwortete Fälle und verlieren fünf zuvor richtige. Bei der Verdichtung bleibt kein einziger der elf neuen Treffer erhalten, ein alter geht verloren. Keine Kopie wird übernommen. Die vierte Erweiterung scheitert bereits an der Vorprüfung. Eine Entscheidung anhand des Endtests wäre keine unabhängige Prüfung mehr.

Alle vier aktiven Quelllinien wurden mit jeweils drei Neustarts identisch reproduziert. Beim Entzug der ersten neu gekauften Beobachtung änderte sich der Verlauf jeweils. Eine zusätzliche Manipulation der entzogenen Eingabe und Antwort beeinflusste den neu aufgebauten Stand nicht. Die 8.704 Textprüfpositionen je geschützter Linie, die Herkunft, seltene und abhängige Wege und der Weltbildkern blieben erhalten.

**Korrektur.** Eine unabhängige Gegenrechnung deckte verkettete Pausen in der ersten Auswertung auf. Der vollständige Hauptlauf und die betroffene Zusatzkontrolle wurden mit drei unabhängigen Kopien wiederholt. Sämtliche Lernentscheidungen, Methoden und Ergebnisse außerhalb der Pausen blieben identisch. Nur die korrigierten Werte werden hier verwendet. [Journal und Läufe](DEVELOPMENT_LOG.md).

## Konsequenz

Wir sollten dem Schüler die Möglichkeit geben, selbst zu erkennen, wann sein Urteil über eine lange nicht besuchte Fähigkeit unzuverlässig wird. Dazu muss er vermutete eigene Fortschritte gegen spätere Folgen prüfen und herausfinden können, welcher Anteil seines Unterrichts tatsächlich geholfen hat. Die [Roadmap](ACTIVE_ROADMAP.md) lässt die Art der Gegenprobe offen. Keine automatische Übernahme, keine Löschung und kein Übergang zu PT12.
