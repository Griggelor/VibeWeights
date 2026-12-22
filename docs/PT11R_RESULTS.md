# PT11R · Was lernt das Netz in einem langen Lehrblock?

22. Dezember 2026 · [Versuchsplan](PT11R_PLAN.md) · [Gegenprobe](PT11R_GROWTH.md) · [PT11Q](PT11Q_RESULTS.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Journal](DEVELOPMENT_LOG.md)

**Der Unterricht mit zusammengehörigen Aufgaben verbessert die Übertragung in allen 32 Linien.** Auf 65.536 Paarprüfungen mit verschobenen Zahlen erreicht das Netz 57.167 vollständig richtige Paare. Ohne das zusätzliche Lernziel bei gleicher trainierbarer Eingangsabbildung sind es 53.734. Bei echten Änderungen einer einzelnen Grenze bleibt die Leistung schwach. Wachstum hilft hier. Die bisherige Regel für den Zeitpunkt des Wachstums wird in der Gegenprobe von einer gleichmäßigen Verteilung übertroffen.

**Entscheidung.** Paarunterricht und private Erweiterungen weiter untersuchen. Absolute Größen und echte Unterschiede müssen auch bei geänderter Darstellung zugänglich bleiben. Wegen der Fehler bei Grenzwechseln, der Schwächen nach Fachwechsel und der Verluste beim kurzen Nachlernen gibt es keine Übernahme in die Population und keine Versetzung zu PT12.

## 1 · Aufbau und Bedeutung der Aufgaben

16 Linien rekonstruieren die in PT11Q 2521–2536 verwendeten Eltern bis zur Wahl des privaten PT11P-Programms. Weitere 16 beginnen bei eigenen Basissamen 3101–3116. Die Versuchssamen sind 3501–3516 und 3521–3536. Die 32 Basen und Elternquittungen sind verschieden. Bei allen 16 historischen Linien stimmen auch die Quittungen für Kernentscheidungen und private Altleistung mit PT11Q überein. Keine der 16 neuen Basen kommt unter den 32 früheren PT11Q-Basen vor. Die neuen Versuchsnetze beginnen je Linie mit eigenen Gewichten. Von den älteren Ständen stammen die belegten Wörter, privaten Rechenausdrücke und Schutzproben. PT11R untersucht noch keine Fortsetzung der Gewichte des neuen PT11Q-Versuchsnetzes. [Aufbau](../scripts/lineage11r.py) · [Quittungen](evidence/pt11/lineage11r.json).

Die Auswertungseinheit ist die Linie. Ein geplanter Vorteil benötigt einen positiven Saldo und mindestens neun Startsiege aus 16 in **beiden** Gruppen. Die Prüfschwelle ist eine Projektentscheidung. Sie ist kein statistischer Signifikanztest. Derselbe Prüfsatz wird im Verlauf je Fach wiederholt. Die Summen zählen Prüfgelegenheiten, keine unabhängigen neuen Starts. Die Prüfergebnisse gelangen weder an das Netz noch an den Wachstumsauslöser.

Jede [Aufgabe](../scripts/tasks11r.py) enthält Quelle, Schwelle, bisherigen Wert, Richtung, Schrittweite, Grenze und Ziel. Beide Urteile müssen stimmen. Hat die Quelle die Schwelle erreicht und erreicht der resultierende Wert sein Ziel? Nur bei aktiver Bedingung ändert sich der Wert.

| Familie | Wirkung |
|---|---|
| Classic | Vorzeichenbehaftete Schrittweite addieren |
| Plus | Zusätzlich die Differenz zwischen Quelle und Schwelle addieren |
| Bounce | Neuen Wert unterhalb der Grenze an dieser spiegeln |
| Cap | Neuen Wert höchstens bis zur Grenze zulassen |
| Anchor | Wie Classic, für das Endurteil gilt stets der absolute Zielwert 14 |
| Reverse | Richtung umkehren, im Hauptunterricht zurückgehalten |
| Floor | Neuen Wert mindestens auf die Grenze anheben, im Hauptunterricht zurückgehalten |

**Beispiel.** Quelle 12 erreicht Schwelle 8. Der Wert 10 steigt um 2. Beim Ziel 13 verfehlt Classic das Ziel. Verschiebt man alle fünf Positionswerte um 31, bleibt dieses Urteil richtig. Bei Anchor ändert es sich von Misserfolg zu Erfolg, denn dort zählt 14. Bei Cap und Ziel 11 entscheidet allein eine Änderung der Grenze von 9 auf 17 über das Ergebnis. An solchen Fällen lässt sich prüfen, ob eine gelernte Vereinfachung wichtige Unterschiede verwischt.

Die Ausgangspositionen liegen zwischen 3 und 25, die Schrittweite zwischen 1 und 8. Je Unterrichtspaar verschieben sich die fünf Positionswerte gemeinsam um ±2 bis ±6. Bei der Prüfung steigt die Verschiebung auf 31. Gesonderte Aufgaben verdoppeln alle Zahlen außer dem Vorzeichen oder verschieben die Grenze allein um acht. Ein Schlüssel aus drei Differenzen und der Schrittweite, gekürzt mit ihrem größten gemeinsamen Teiler, trennt die Daten unabhängig von Verschiebung, Maßstab, Welt, Vorzeichen und Grenze in sechs Bereiche. Er wird ausschließlich für die Aufteilung verwendet. Jede Aufgabe wird auf ihre Zugehörigkeit geprüft.

Der [Unterricht](../scripts/materials11r.py) verwendet zwei kontrollierte deutsche Satzstellungen. Prüfaufgaben verwenden eine dritte, im Unterricht ausgesparte Form. Der Parser kennt alle drei Formen vorab, setzt die belegten Verben ein und weist unbekannte Wörter zurück. Die Lernenden verarbeiten die ausgelesenen Zahlen. Freies Sprachverständnis und selbstständiges Erlernen einer Satzgrammatik bleiben offen.

## 2 · Lernt das Netz selbst, welche Unterschiede zählen?

Die [neuronale Darstellung](../src/vibeweights/neural11r.py) beginnt mit sieben einzeln standardisierten Spalten. Mittelwert und Standardabweichung stammen aus der ersten Unterrichtsphase und bleiben danach unverändert. Nur die feste Zentrierung kennt die fünf gemeinsam verschiebbaren Felder. Sie subtrahiert deren Mittelwert je Aufgabe vor der Skalierung. Die freie Variante lernt alle 49 Einträge einer anfangs fast identischen linearen Abbildung. Darauf folgen zwei tanh-Schichten mit anfangs je 32 Einheiten, zwei interne Teilwerte und zwei binäre Ausgänge wie in PT11Q.

Alle Varianten sehen dieselben Aufgabenpaare. Die Paarvariante bestraft zusätzlich den mittleren quadratischen Abstand der abgebildeten Eingaben, wenn beide Urteile des Paars übereinstimmen. Bei verschiedenen Urteilen entfällt dieser Term. Das Netz erfährt aus der Anordnung der Aufgaben, was zusammengehört. Es erhält weder ein Weltkennzeichen noch eine Feldliste für die Verschiebung. Der Zusatzweg mit Teilwerten lernt außerdem die beiden Operanden des früher ausgewählten PT11P-Ausdrucks mit Gewicht 0,3. Sie werden bei der Prüfung nicht eingespeist. Adam, Lernrate 0,004, 2.560 Aktualisierungen je Variante. Die [Tests](../tests/test_neural11r.py) vergleichen alle Parametergradienten mit numerischen Differenzen und prüfen das Abschalten der Lernwege.

### Gemeinsame Treffer nach dem jeweiligen Unterricht

Bei den ersten drei Messspalten zählen vier relativ definierte Familien in 16 Phasen. Nah zählt die erste Aufgabe. Verschiebung und Maßstab erfordern zwei vollständig richtige Aufgaben, also vier richtige Bits. Die übrigen Spalten zählen gezielt Paare mit tatsächlich wechselndem Endurteil. Absolute Wechsel beziehen sich auf Anchor, Grenzwechsel auf Bounce und Cap.

| Lernweg | Nah / 65.536 | Verschiebung / 65.536 | Maßstab / 65.536 | Absolute Wechsel / 8.192 | Grenzwechsel / 16.384 |
|---|---:|---:|---:|---:|---:|
| Rohwerte | 60.161 | 53.236 | 57.693 | 7.454 | 4.941 |
| Feste Zentrierung | 60.571 | 60.571 | 58.838 | 0 | 5.722 |
| Freie Abbildung | 60.094 | 53.734 | 57.918 | 7.461 | 3.853 |
| Paarlernen | 60.329 | 57.167 | 58.524 | 7.541 | 4.391 |
| Paarlernen mit Teilwerten | 60.417 | 57.015 | 58.594 | 7.564 | 4.126 |
| Paarlernen mit Wiederholung | 60.022 | 56.375 | 58.432 | 7.144 | 2.915 |
| Paarlernen mit Wachstum | 60.673 | 57.672 | 58.792 | 7.552 | 5.592 |

- Gegen freie Abbildung gewinnt Paarlernen 1.669 und 1.764 verschobene Paare. Gegen Rohwerte sind es 1.845 und 2.086. Jeweils 16 von 16 Startsiegen in beiden Gruppen. Dieser Befund betrifft das Lernen mit vorgegebenen Paaren.
- Feste Zentrierung erreicht bei relativen Aufgaben besonders hohe Werte. Sie entfernt jedoch die Information, die bei den 8.192 absoluten Wechseln erforderlich ist. Die lernbare Variante mit Paarverlust löst hier 92,05 Prozent. Positiv verschobene Anchor-Aufgaben liegen sämtlich oberhalb von 14. Die spätere Gegenprobe prüft auch die entgegengesetzte Richtung.
- Bei echter Grenzänderung löst Paarlernen nur 26,80 Prozent und damit 550 Paare weniger als Rohwerte. Bei stabilen Grenzen sind es 14.470 von 16.384. Die hohe Gesamtquote auf gewöhnlichen Aufgaben verdeckt diese Schwäche.
- Teilwerte verlieren in der Hauptwertung 131 und 21 Treffer gegenüber Paarlernen, bei fünf und elf Startsiegen. Ein belastbarer Vorteil fehlt.

### Was steckt in der Darstellung?

In den letzten fünf Phasen werden lineare Ausleser an Unterrichtsaktivierungen für die früheren Teilwerte angepasst und an getrennten Kontrollaufgaben geprüft. Sie verändern kein Gewicht des Lernenden. Die Ablationen betreffen dieselben Stände. Das erneute Einschalten muss die ursprünglichen Wahrscheinlichkeiten exakt wiederherstellen. Hier gehen alle fünf Familien einschließlich Anchor ein, insgesamt 20.480 Paare.

| Lernweg | Fehler Schicht 1 | Fehler Schicht 2 | Mittlerer quadratischer Abstand nach Verschiebung | Normal | Ohne Eingangsabbildung | Ohne internen Teilwertpfad |
|---|---:|---:|---:|---:|---:|---:|
| Freie Abbildung | 0,02796 | 0,06260 | 6,29209 | 17.766 | 11.453 | 17.288 |
| Paarlernen | 0,03056 | 0,05909 | 0,34687 | 18.449 | 10.656 | 17.918 |
| Paarlernen mit Teilwerten | 0,01044 | 0,00885 | 0,34233 | 18.469 | 10.318 | 18.400 |
| Paarlernen mit Wachstum | 0,02520 | 0,05570 | 0,34032 | 18.640 | 10.939 | 18.196 |

Die beobachtete Verschiebung wirkt nach Paarunterricht erheblich schwächer auf die Darstellung. Beim Umgehen der Abbildung gehen 7.793 gelöste Paare verloren. Das zeigt, wie stark die Folgeschichten auf diese Darstellung angewiesen sind. Der Eingriff verändert zugleich die Eingabeverteilung. Er identifiziert daher keinen einzelnen notwendigen Begriff. Die lineare Abbildung ließe sich bei der Inferenz mit der ersten Gewichtsmatrix zusammenfassen. Der Unterschied liegt im Lernweg und seiner zusätzlichen Zielfunktion.

## 3 · Wie viel bringt längerer Unterricht?

Der [Lehrblock](../scripts/trial_course11r.py) umfasst je Linie 20 Phasen mit 512 Paaren. Damit werden 20.480 Fälle vorgelegt und vier Durchgänge pro Phase mit je 32 Beispielen pro Schritt trainiert. Das ergibt 81.920 Übungsplätze. Gewichte und Optimierer laufen durch. Die Fachfolge ist im [Plan](PT11R_PLAN.md) festgehalten. Ein Durchlauf durch fünf Fächer heißt hier Runde.

| Lernweg auf verschobenen Paaren | Runde 1 | Runde 2 | Runde 3 | Runde 4 |
|---|---:|---:|---:|---:|
| Rohwerte | 12.213 | 13.433 | 13.647 | 13.943 |
| Freie Abbildung | 12.435 | 13.539 | 13.787 | 13.973 |
| Paarlernen | 13.675 | 14.373 | 14.537 | 14.582 |
| Paarlernen mit Wiederholung | 13.526 | 14.069 | 14.315 | 14.465 |
| Paarlernen mit Wachstum | 13.790 | 14.465 | 14.638 | 14.779 |

Je Runde sind 16.384 Paarprüfungen möglich. Alle 32 Linien des Paarwegs schließen besser ab als nach der ersten Runde. Der Zuwachs sinkt von 698 auf 164 und schließlich 45. Bei echten Grenzwechseln lautet die Folge 939, 1.155, 1.067 und 1.230 von 4.096. Fachreihenfolge und vorherige Erfahrungen unterscheiden sich. Der Verlauf begründet keine allgemeine optimale Unterrichtslänge.

**Erhalt.** Ab Phase sechs werden die vier gerade nicht unterrichteten Familien an festen Kontrollaufgaben geprüft. Wiederholung ersetzt ein Viertel der Plätze ab Phase zwei durch frühere Unterrichtspaare. Sie verbessert den alten Abruf von 199.852 auf 204.664 von 245.760 Urteilen. Zugewinn 2.463 und 2.349 bei jeweils 16 Startsiegen. In der Hauptwertung kostet sie 792 verschobene Paare und bei echten Grenzwechseln 1.476 Treffer. Der Nutzen hängt davon ab, welche Fähigkeit erhalten werden soll.

**Wiederlernen.** Bei den 15 Rückkehren ab Phase sechs steigt die aktuelle Fachleistung im Paarweg von 49.000 unmittelbar davor auf 57.541 danach, jeweils von 61.440 Fällen. Mit Wiederholung sind es 50.440 und 56.904. Die frühere Verfügbarkeit und das Ergebnis nach weiterem Unterricht sind unterschiedliche Größen.

**Unbekannte Familien.** Erst nach dem Hauptlauf sehen getrennte Kopien 32 Fälle von Reverse oder Floor. Beide Vergleichsseiten beginnen mit leerem Optimierer. Acht Aktualisierungen wiederholen dieselbe kleine Stichprobe. Prüfkriterium sind 4.096 verschobene Paare pro Familie.

| Familie | Frisch davor | Frisch danach | Paarweg davor | Paarweg danach |
|---|---:|---:|---:|---:|
| Reverse | 311 | 1.157 | 3.237 | 2.970 |
| Floor | 324 | 1.023 | 3.560 | 3.201 |

Der frühere Unterricht liefert einen deutlichen Startvorteil. Der kurze Zusatzunterricht verschlechtert die vortrainierten Kopien um 267 und 359 Paare. Viele Fälle teilen die Ausführungsbedingung und unveränderte Ergebnisse mit bekannten Familien. Ein hohes Ausgangsniveau belegt deshalb noch keine Beherrschung der neuen Wirkung. Die nächste Prüfung sollte Fälle isolieren, auf denen die alte und neue Wirkung tatsächlich verschiedene Entscheidungen erfordern.

### Wachstum und unabhängige Gegenprobe

Im [privaten Lernweg](../src/vibeweights/course11r.py) kann das Netz nach jeder Phase beide verborgenen Schichten um vier Einheiten erweitern. Der Auslöser verwendet ausschließlich die Vorhersagen des vierten Unterrichtsdurchgangs vor dem jeweiligen Update. Unter 90 Prozent gemeinsamer Treffer wird erweitert. Bestehende Gewichte, Optimierermomente und Schrittzahl bleiben erhalten. Die Ausgänge neuer Pfade beginnen bei null, danach können die neuen Pfade lernen. Die bisherigen Vorhersagen werden an der Erweiterungsstelle auf Erhalt geprüft. Die Regel ist eine vorgegebene, austauschbare Hypothese über Lernbedarf. Die jeweilige Endbreite ergibt sich aus der Erfahrung im Unterricht.

Im Hauptlauf entsteht Breite 36 bis 56, im Mittel 43,375. Gegenüber dem gleich unterrichteten Paarweg mit Breite 32 gelingen 505 zusätzliche Verschiebungspaare und 1.201 zusätzliche echte Grenzwechsel. Dieser Vergleich vermischt Kapazität und Zeitpunkt. Deshalb wurde nach Kenntnis dieses Befunds ein [weiterer Versuch vorab festgelegt](PT11R_GROWTH.md).

Die [Gegenprobe](../scripts/trial_growth11r.py) verwendet neue Aufgabenziehungen auf denselben 32 Linien. Keine der 640 Unterrichtsphasen hat dieselbe Quittung wie eine Phase des Hauptlaufs. Einzelne Aufgaben können sich wiederholen. Erst wird die Endbreite aus den Unterrichtsdaten ermittelt. Die Vergleichsnetze dürfen diese Breite bereits am Anfang kennen. Prüfantworten stehen erst nach Training aller vier Varianten zur Verfügung. Die Endbreiten der drei größeren Varianten stimmen je Linie überein und reichen von 36 bis 52, im Mittel 43. Gleiche Anzahl Aktualisierungen bedeutet hier unterschiedlichen Rechenaufwand.

| Aufbau | Grenzwechsel / 16.384 | Stabile Grenze / 16.384 | +31 / 65.536 | −31 / 65.536 | Absolute Wechsel +31 / 8.192 | Absolute Wechsel −31 / 8.192 |
|---|---:|---:|---:|---:|---:|---:|
| Durchgehend 32 | 4.274 | 14.513 | 57.061 | 57.178 | 7.569 | 7.516 |
| Wachstum nach Unterrichtsfehlern | 5.447 | 14.611 | 57.276 | 57.357 | 7.587 | 7.571 |
| Volle Endbreite von Beginn an | 4.686 | 14.565 | 57.163 | 57.199 | 7.565 | 7.540 |
| Gleichmäßig verteiltes Wachstum | 5.683 | 14.627 | 57.201 | 57.219 | 7.599 | 7.541 |

Gegen Breite 32 gewinnt das selbst ausgelöste Wachstum 561 und 612 Grenzpaare bei jeweils 16 Startsiegen. Gegen volle Endbreite gewinnt es 429 und 332 bei jeweils zwölf Startsiegen. Gegen gleichmäßige Verteilung verliert es 74 und 162 bei jeweils sechs eigenen Startsiegen. 78 von 88 Erweiterungen erfolgen in den ersten fünf Phasen. Der Auslöser reagiert offenbar besonders auf anfängliche Schwierigkeiten. Auch die beste Variante löst nur 34,69 Prozent der echten Grenzwechsel.

Über alle Schritte aufsummierte Parameterzahlen betragen 122,80 Millionen bei Breite 32, 187,40 Millionen bei fehlerabhängiger Erweiterung, 203,00 Millionen bei voller Breite und 158,39 Millionen bei gleichmäßigem Wachstum. Das ist ein Näherungsmaß für den Aufwand. Die zusätzlichen Kontrollvorhersagen des fehlerabhängigen Wegs sind darin nicht enthalten. Die zugehörigen summierten Prozesslaufzeiten im Training betragen 24,92, 28,80, 28,86 und 26,39 Sekunden. Die volle Breite beginnt mit anders dimensionierten Zufallsgewichten. Die gleichmäßige Variante kennt ihren späteren Bedarf im Voraus. Beide Kontrollen sind für die Einordnung nützlich, ohne damit schon die optimale Wachstumsentscheidung zu liefern.

## 4 · Kann das Netz frühere Fähigkeiten selbst zurückholen?

Je Linie stehen die 20 im Paarunterricht gespeicherten neuronalen Stände in zufälliger, anonymer Reihenfolge zur Verfügung. Der [Versuchsleiter](../scripts/trial_source11r.py) erzeugt 1.024 neue Fälle in 16 Abschnitten unterschiedlicher Länge. Die Familie wechselt jeweils, ihre Identität und der Wechselzeitpunkt bleiben dem [Auswahlverfahren](../src/vibeweights/advice11r.py) verborgen. Die erste Quelle kehrt das Endurteil je nach Abschnitt mit Wahrscheinlichkeit 0,02 oder 0,30 um. Insgesamt gibt sie 5.304 falsche Antworten. Die zweite Quelle ist hier immer zuverlässig.

1. Vor dem aktuellen Bericht wählt das Verfahren einen Stand nach früheren, mit Faktor 0,85 fortgeschriebenen quadratischen Fehlern. Die aktuelle Antwort zählt sofort. Eine spätere Korrektur kann nur nachfolgende Entscheidungen verbessern.
2. Nach dem Bericht darf das Verfahren die zweite Quelle prüfen. Die gelernte Variante verwendet acht Merkmale aus Uneinigkeit, Streuung, Unsicherheit und Überraschung. Die Fehler aller Stände werden mit der verfügbaren Antwort aktualisiert. Der Lernende sieht weder die Welt noch die richtige Zuordnung der Stände.
3. Jede vierte Antwort wird nach neun Schritten unabhängig geprüft. Ausstehende Prüfungen werden am Ende abgeschlossen. Eine rekursive Regression schätzt bei falschem Erstbericht den Mehrfehler des damaligen gegenüber dem auf diesem Beispiel besten Stand, sonst null. Das ist eine Schätzung des Risikos. Der tatsächliche spätere Nutzen einer Frage kann davon abweichen. Die verzögerte Prüfung trainiert die Anfrageentscheidung und verändert die vergangenen Urteile nicht.

Jede Variante erhält 32.768 Erstberichte und 8.192 zeitversetzte Kontrollen zusätzlich zu den aktiven Rückfragen. Der vorab festgelegte Saldo zieht von der Trefferzahl 0,04 pro aktiver Rückfrage ab. Der gemeinsame Feedbackaufwand ist separat ausgewiesen. Diese Gewichtung ist eine Annahme des Versuchs. Die Spalte Übergang umfasst jeweils die ersten acht Aufgaben nach einem Wechsel.

| Quellenwahl | Treffer / 32.768 | Rückfragen | Ungeprüfte Fehler | Standwechsel | Übergang / 3.840 | Saldo |
|---|---:|---:|---:|---:|---:|---:|
| Gelernt | 28.954 | 1.263 | 4.951 | 7.151 | 3.259 | 28.903,48 |
| Immer prüfen | 29.907 | 32.768 | 0 | 4.986 | 3.303 | 28.596,28 |
| Bei Uneinigkeit | 29.744 | 17.254 | 2.553 | 5.923 | 3.280 | 29.053,84 |
| Keine aktive Prüfung | 28.853 | 0 | 5.304 | 7.290 | 3.249 | 28.853,00 |
| Fester letzter Stand | 28.913 | 0 | – | 0 | 3.417 | 28.913,00 |

- Die gelernte Wahl prüft 3,85 Prozent der Berichte. 910 der 1.263 Antworten bestätigen den ersten Bericht, 353 korrigieren ihn. Sie spart Kosten, lässt aber sehr viele falsche Antworten passieren. Gegen ständige Prüfung gewinnt sie beim Saldo mit jeweils 13 Startsiegen. Gegen Verzicht sind es vier und acht Startsiege, gegen Uneinigkeit neun und drei. Damit fehlt ein verlässlicher Gesamtvorteil.
- Uneinigkeit liefert bei diesem Preis den höchsten addierten Saldo. Die Rangfolge hängt vom Preis ab. Den höchsten unbereinigten Trefferstand erreicht ständige Prüfung.
- Die gelernte Einladung erreicht 41 Treffer mehr als der feste letzte Stand. In beiden Gruppen gewinnt sie nur sechs von 16 Linien. Nach Übergängen fehlen ihr 158 Treffer. Der letzte Stand kennt zuletzt Classic, die anderen Stände wurden an verschiedenen Punkten des Lehrplans gespeichert. Diese Kontrolle nutzt keinerlei Rückmeldung. Für die beobachteten Unterschiede kommen neben der Quellenwahl auch verzögerte Anpassung und die Eignung der gespeicherten Stände infrage.

## 5 · Schutz, Wiederanlauf und Widerruf

Der [Host](../scripts/lineage11q.py) rekonstruiert die älteren Zustände und vergleicht Quittungen, Wörter, Basis, 1.024 Kernentscheidungen und 256 private ältere Aufgaben je Linie in zwei Abrufarten. In Hauptunterricht, Quellenstrom und Gegenprobe blieben jeweils alle 32.768 Kernentscheidungen und je 8.192 private Aufgaben in beiden Abrufarten gleich. Es sind dieselben Schutzproben. Änderungen betreffen nur private Versuchsstände. Eine erfolgreiche Stichprobe garantiert nicht den Erhalt jeder denkbaren Fähigkeit.

**Frühes Unterrichtspaar.** Nach der ersten Phase wird das Wiederholungsnetz mit Gewichten, Adam-Momenten und Schrittzahl gesichert. Eine ununterbrochene Fortsetzung und der Neustart stimmen exakt überein. Pro Linie wird ein Paar aus Phase zwei entfernt, das in Phase drei erneut vorkommt. Sämtliche späteren Verwendungen werden über die feste Paar-ID ausgelassen. Es entfallen 192 erste und 228 spätere Einzelpräsentationen. In allen 32 Linien stimmen die korrigierten Zustände nach 19 neu verarbeiteten Phasen exakt mit vollständigem Neuunterricht ab Start überein und unterscheiden sich vom unbereinigten Zustand.

Im ersten technischen Durchlauf verlangte die Kontrolle pauschal mehr als acht entfernte Plätze. Die Wiederholung ersetzt jedoch bereits in Phase zwei einige Plätze. In den Linien 3513 und 3523 wurden genau acht verwendet, aufgeteilt in sechs und zwei bzw. vier und vier. Der korrigierte Vergleich zählt die tatsächlich verwendeten Stellen vor und nach Entzug und verlangt sowohl Erstverwendung als auch Wiederholung. [Regressionstest](../tests/test_course11r.py). Alle Linien wurden erneut gerechnet.

**Früher fehlerhafter Bericht.** Der Neustart nach 64 Aufgaben enthält auch offene Prüfungen. Nach Widerruf eines frühen fehlerhaften Erstberichts fallen dessen Aktualisierung und spätere Prüfung weg. 28.848 nachgelagerte Entscheidungen werden erneut berechnet. In 24 Linien ändern sich zusammen 502 Auswahlen oder Rückfrageentscheidungen. Die neu erzeugten Verläufe stimmen in allen 32 Linien mit vollständigem Neuaufbau überein. Das prüft gezielten Widerruf in den benannten Varianten, keine nachträgliche Löschung aus beliebigen fremden Modellen.

### Messdaten und Reproduktion

[Herkunft](evidence/pt11/lineage11r.json) · [Lehrblock](evidence/pt11/course11r.json) · [Quellen](evidence/pt11/source11r.json) · [Wachstum](evidence/pt11/growth11r.json) · [Zeit und Speicher](evidence/pt11/timing11r.json) · [Automatischer Abgleich](../tests/audit11r.py) · [GitHub Actions](../.github/workflows/pt11r.yml).

Lokales Linux x86-64, Python 3.12.16, NumPy 2.3.5, sechs Arbeitsprozesse. Verstrichene Zeit für den Aufbau 45,80 s, Lehrblock einschließlich Schutzprüfungen und Neuunterricht 61,29 s, Quellenversuch 17,83 s und Wachstumskontrolle 28,35 s. Höchster gemeldeter Spitzenbedarf eines einzelnen Arbeitsprozesses 62.568 KiB. Beim Quellenversuch lief ein Teil der Messung gleichzeitig mit einem anderen Prozesslauf. Die Zeiten sind keine Hardwareprognose. Der physische Windows-Rechner mit Strix Halo wurde nicht vermessen.

```bash
set -eu
python -m pip install numpy==2.3.5
export PYTHONPATH=src PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m unittest discover -s tests -p 'test_*11*.py'
out=$(mktemp -d)
python scripts/lineage11r.py "$out/parents" --workers 2 > "$out/lineage.json"
cmp "$out/lineage.json" docs/evidence/pt11/lineage11r.json
for trial in course source growth
do
  python "scripts/trial_${trial}11r.py" "$out/parents" --workers 2 > "$out/$trial.json"
done
python tests/audit11r.py "$out"
```

Der Vergleich zwischen Rechnern verlangt identische Zählwerte und Quittungen sowie maximal 0,00001 absolute Abweichung bei Fließkommazahlen. Auf demselben Rechner werden Wiederanlauf und korrigierter Neuunterricht exakt abgeglichen. Zeiten sind vom Gleichheitsvergleich ausgenommen.
