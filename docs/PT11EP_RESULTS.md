# PT11EP und EP2 · Wie nützlich war eine Lernfrage?

[Plan EP](PT11EP_PLAN.md) · [Plan EP2](PT11EP2_PLAN.md) · [Auswahl](../src/vibeweights/credit11ep.py) · [Versuch](../scripts/utility11ep.py) · [EP-Daten](evidence/pt11/utility11ep/ep.json) · [EP2-Daten](evidence/pt11/utility11ep/ep2.json) · [Fortsetzung ET](PT11ET_RESULTS.md)

**EP erfüllt das Hauptkriterium.** Bei gleicher Zahl bezahlter Antworten lösen die gelernten Prioritäten bei stabiler und einmalig umgekehrter Nachfrage mehr spätere Aufgaben als jede der vier einfachen Auswahlen. **EP2 verfehlt das Anschlussziel.** Die Mischung aus kurzem und langem Gedächtnis kann die Prioritäten verändern, passt sich einem Themenwechsel aber zu langsam an.

## Was die Auswahl erfährt

[EO](PT11EO_RESULTS.md) bestimmt die offenen Bedeutungen. In vier vorab unterscheidbaren Welten treten in jeder Runde dieselben zwei neuen Kunstwörter auf. Jedes kann in jeder Welt eine von zwei zufällig zugewiesenen Rollen haben. Die Warteschlange enthält jede der acht Kombinationen ein- bis sechsmal. Drei Fragen kosten je eine simulierte Lehrerantwort. Die fehlenden Rollen bleiben leer. Das Modell sieht die Warteschlange und die Antworten auf seine Fragen. Die Ziele der späteren Prüfung bleiben ihm verborgen.

Die Versuchsumgebung erzeugt nach dem Unterricht 32 weitere Nutzungsanfragen. Vor jeder neuen Zuordnung war dort die Antwort offen. Die Bewertung vergleicht die tatsächliche Wahl des neu unterrichteten EL-Verbunds mit dem Ziel. Nur für bezahlte Zuordnungen gehen Rückmeldungen ein. Eine bestätigte richtige Anwendung zählt einfach, eine falsche kostet vier. Die Lehrer sind in diesem Hauptversuch korrekt. Die Fehler sind künstliche **vorläufige Bewertungen**. Ein eigener Test kehrt die Lehrerantwort tatsächlich um und prüft das negative Signal.

Pro möglicher Zuordnung fällt die Bewertung mit Wahrscheinlichkeit 1/8 ganz aus. Bei einem weiteren Viertel verschiebt die Simulation, sofern möglich, einen Treffer in die Fehlerzahl. Die erste Bewertung kommt in der Folgerunde an. Die Berichtigung drei Runden nach der ursprünglichen Wahl ersetzt sie. Null belegte Anwendungen sind eine Beobachtung. Fehlende Rückmeldung ergibt keinen Bescheid. Noch nicht eingetroffene Rückmeldungen am Ende beeinflussen keine Auswahl. Im Arm ohne Rückmeldungen unterdrückt der Empfänger darüber hinaus sämtliche Zustellungen. Dort zählt das Feld `missing` wie in allen Armen nur die vom Simulator ausgelassenen Bewertungen.

Die Auswahl schätzt je Kopf bestätigten Nutzen pro gelernter Zuordnung. Sie zieht jüngere Erfahrung stärker heran, verwendet einen gemeinsamen Erfahrungswert für dünn belegte Köpfe und gibt schlechter untersuchten Köpfen einen Erkundungsbonus. Drei Runden sind die vorab gewählte Halbwertszeit. Die Nachfrage in der Warteschlange löst Gleichstände. Späte Korrekturen verjüngen die ursprüngliche Entscheidung nicht. Die Schwellen, das Fehlgewicht, die Antwortformen und die möglichen Rollen sind Versuchsentscheidungen. Die Prioritäten und die resultierenden Fragen entwickelt der Selektor aus der eigenen Erfahrung.

## EP mit 16 Starts von 0 bis 15

Die vier Welten haben je Start eine zufällige Reihenfolge. Die Nutzungsgewichte sind 10, 5, 2 und 1. Beim Wechsel kehrt sich diese Folge ab Runde elf um. Die Kontrolle zieht gleichverteilt. Nach zehn Runden laden wir Kopfverbund und Bewertungsstand neu. Jede der folgenden zehn Runden ergibt einen eigenen Verbund für den Prüfprozess. Dort entstehen unabhängig von den Nutzungsanfragen jeweils 32 Aufgaben. Die Tabelle zeigt mittlere Treffer von 320 je Start. Unbeantwortete Fälle ergänzen die Werte zu 320.

| Auswahl | Stabil | Wechsel | Gleichverteilt |
|---|---:|---:|---:|
| EP mit Altersabschlag | 202,69 | 156,75 | 121,94 |
| Vollständige Historie | 216,31 | 95,75 | 117,00 |
| Höchster Bedarf | 125,88 | 112,00 | 121,63 |
| Erste offene Frage | 122,13 | 113,19 | 118,94 |
| Gleichmäßige Abdeckung | 124,00 | 118,63 | 122,94 |
| Zufall | 122,06 | 121,13 | 127,13 |
| EP ohne Rückmeldungen | 125,88 | 112,00 | 121,63 |

Beim Altersabschlag sind die Spannen 186–214, 100–201 und 107–142. Die Standardabweichungen über alle 16 Starts betragen 10,00, 24,88 und 8,61. Die erste Runde nach dem Wechsel liefert nur 5,63 Treffer von 32. Die zweite liefert 9,75, die letzte 19,94. Die große Streuung begrenzt die Aussage für einzelne Verläufe. Bei Gleichverteilung hat die Themenwahl keinen verlässlichen Informationsvorsprung. Zufall erzielt hier den höchsten beobachteten Mittelwert.

Im Wechselarm EP trafen 778 Erstbewertungen und 186 Ersetzungen ein. 63 eingetroffene Bewertungen bescheinigten keine Verwendung. 142 der 960 bezahlten Zuordnungen hatten keine geplante Rückmeldung. Für den übrigen Unterschied sind nach dem Endzeitpunkt fällige Erstbewertungen verantwortlich. Die 60 Entscheidungen je Start sind mit 13.548 bis 14.258 Byte im EP-Bewertungsstand gespeichert, zusätzlich zum Rollenverbund. Bei fehlenden Rückmeldungen entstanden auf allen drei Verläufen genau die Modellfolgen der Bedarfsregel.

## EP2 mit neuen Starts von 40 bis 55

Die neue Variante hält zwei Selektoren auf **derselben eigenen Auswahlhistorie**. Beide schätzen den Ertrag der gewählten Frage vor Kenntnis der Antwort. Bei jeder Rückmeldung vergleicht die Mischung deren quadratische Vorhersagefehler, gewichtet diese mit drei Runden Halbwertszeit, addiert je einen Stabilisierungsterm von eins und normiert die Kehrwerte. Spätere Korrekturen ändern nur den Fehler, niemals die historische Prognose. Das Modell mischt die Prioritäten beider Schätzer einschließlich Erkundungsbonus. Bei der Rotation rücken die vier Häufigkeiten ab Runde sechs alle fünf Runden um eine Stelle weiter. Die Prüfhälfte enthält deshalb zwei unterschiedliche Fünferblöcke.

| Auswahl | Stabil | Wechsel | Rotation | Gleichverteilt | Mittel der ersten drei |
|---|---:|---:|---:|---:|---:|
| Mischung | 209,25 | 128,19 | 134,56 | 120,13 | 157,33 |
| EP kurz | 200,44 | 154,19 | 153,56 | 118,06 | 169,40 |
| EP vollständig | 216,38 | 78,44 | 113,63 | 123,00 | 136,15 |
| Bedarf | 120,75 | 120,44 | 121,75 | 121,56 | 120,98 |
| Zufall | 115,75 | 119,94 | 111,44 | 120,69 | 115,71 |

Nach dem einmaligen Wechsel steigt der mittlere Anteil der kurzen Prognose von 47,2 Prozent vor der ersten betroffenen Frage auf 61,0 Prozent in der letzten Runde. Ihre zeitweise bessere Schätzung reicht nicht zum schnellen Umsteuern. Die Mischung erreicht beim Wechsel 66–189 Treffer mit einer Standardabweichung von 38,36. Der Stand benötigt 13.314–15.196 Byte. Unabhängige Nachrechnung ohne Projektimporte bestätigte die Fragefolgen und Trefferverläufe der 192 Läufe beider Einzelvarianten und der Mischung sowie deren 1.280 Anteile.

## Nachweis und Grenzen

EP und EP2 umfassen 336 und 320 Läufe. In jeder Prüfrunde blieben die vier alten Antworten erhalten, ohne falsche Zusage in den neuen Fällen oder Antworten auf unbelegte und widersprüchliche Kontrollen. Bei jedem weiteren Stand wurden die früher gelehrten Zuordnungen erneut abgefragt. Für den ersten Start pro Arm und Szenario prüfte der numerische Empfänger zusätzlich 6.720 und 6.400 Rollenereignisse beider Satzrichtungen. Sie stimmten einschließlich Enthaltung mit der lexikalischen Wahl überein. Das prüft Ausführung und Übertragung auf die Rollenaufgabe. Die Kontextmarker und der Antwortbereich sind stark vereinfacht.

Die Gegenprüfung fand zunächst vertauschbare Modellfolgen und unvollständige Versuchsgruppen. Der Auswerter bindet die Trainingsangaben nun an Strategie, Start und Verlauf, prüft die exakte Gruppengröße, die erweiterten Historien, die Anzahl bezahlter Rollen und rekonstruiert aus den Zuordnungen den Fingerabdruck der Fragen. Ein einzelner Teststart kann das Hauptkriterium nicht bestehen. Der Hash schützt vor Verwechslung, der unabhängige Nachbau prüft die Berechnung. Die Reihenfolge der Rückmeldungen ist Teil des Zustands. Solange die Mischung eine Frage offen hält, muss der Aufrufer sie vor einer weiteren Zustellung abschließen oder abbrechen. Die gegenläufige Reihenfolge ist als Test enthalten. [Tests zum Selektor](../tests/test_credit11ep.py) und [zur Versuchsgrenze](../tests/test_utility11ep.py).

**Entscheidung.** Beide Gedächtnisvarianten als austauschbare Kontrollen behalten. Eine Mischung allein löst die fehlende Beobachtung bei nie erfragten Inhalten nicht. [ET](PT11ET_RESULTS.md) prüft deshalb unabhängig, was bereits die früheren Nutzeranfragen verraten.
