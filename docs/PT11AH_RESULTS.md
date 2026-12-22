# PT11AH · Was lernt ein Schüler aus echten Videos und längerem Unterricht?

22. Dezember 2026 · [Versuchsplan](PT11AH_PLAN.md) · [Kursfestlegung](PT11AH_COURSE.md) · [Daten](evidence/pt11/video11ah/) · [Lokaler Zugang und Quellen](VIDEO11AH.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Die vier Schüler verbessern sich über 40 Runden weiter.** Zwischen erster und letzter Messung steigt die Erkennung echter Filmhandlungen von 31,17 auf 69,35 Prozent, bei Fotos von 50,94 auf 84,38 Prozent. Eine neue Kombination aus Foto, Film und vorgegebenem Plan ergibt 1.261 richtige Wege bei 1.540 Anwendungen. Alle vier Schüler überschreiten die 75-Prozent-Hürde.

**Aus diesem Versuch folgt noch kein allgemeines Videoverständnis.** Für eine Handlung genügt oft das Bewegungsmuster. Für die nächste Position ist die zeitliche Richtung entscheidend. Und obwohl die Schüler passende Methoden auf neuen Wortfolgen auswählen können, gibt der Versuch die möglichen Methoden und die Verknüpfung der Gruppen vor. Ob eine früher gelernte Methode das Lernen einer anderen beschleunigt, muss ein eigener Vergleich zeigen.

**Die automatische Umschaltung auf später gelernte Experten bleibt aus.** Die vorab festgelegte Rückkehrregel unterschreitet die feste Vergleichsmenge in beiden Gruppen. Alle geprüften Eltern- und Kernzustände bleiben gleich. Keine automatische Verdichtung und keine Versetzung zu PT12.

## 1 · Aus kurzen realen Bildfolgen vorhersagen

[KTH-Messwerte](evidence/pt11/video11ah/video.json) · [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/51169632344) · [Bewegungsmerkmale](../src/vibeweights/action11ah.py) · [Versuchsprogramm](../scripts/video11ah.py)

**Die zeitliche Reihenfolge ist für die Positionsprognose entscheidend. Für die Benennung der Handlung bringt die richtige Richtung in diesem Versuch kaum etwas.** 650 von 861 normale Folgen sind richtig benannt, rückwärts 648. Der mittlere Positionsfehler wächst bei der Umkehr dagegen auf mehr als das Sechsfache. Die vorgegebenen Bewegungsmerkmale fassen einen großen Teil der sichtbaren Veränderung richtungsunabhängig zusammen. Viele wiederholte Tätigkeiten bleiben auch rückwärts erkennbar.

Die [KTH-Gruppe](https://www.csc.kth.se/cvap/actions/) wurde nach den veröffentlichten Personenlisten getrennt. 760 Fenster aus 191 Dateien und acht Personen zum Lernen. 766 aus 192 Dateien und acht anderen Personen blieben als Reserve unbenutzt. 861 aus 216 Dateien und neun weiteren Personen zur Prüfung. Es zählen alle eingelesenen annotierten Abschnitte mit mindestens 29 Bildern. Mehrere Abschnitte derselben Person sind statistisch abhängig. Auf den einzelnen Prüfpersonen reichen die Treffer von 63/96 bis 81/95.

Das normale Sichtfenster umfasst Bilder 5 bis 24 eines Abschnitts. Der Leser erhält 20 Graubilder mit 64 × 48 Pixeln. Er verarbeitet unter anderem die räumliche Verteilung der Bewegung, die Lage ihrer Schwerpunkte in vier Zeitabschnitten und das mittlere Einzelbild. Zwei privat gelernte Abbildungen schätzen Handlung und nächste horizontale Verschiebung. Die Position bezeichnet den Schwerpunkt der Helligkeitsänderung über die folgenden fünf Bilder 25 bis 29. Sie ist kein annotierter Körperpunkt. Dieser Messwert gelangt bei der Abschlussprüfung erst nach der Vorhersage zum Auswerter. Der Kontrollwert hält den letzten beobachteten Schwerpunkt fest.

| Sichtbare Folge | Richtige Handlung von 861 | Anteil | Positionsfehler in Bildbreiten |
|---|---:|---:|---:|
| Normal | 650 | 75,49 % | 0,02807 |
| Einzelbild aus der Mitte | 328 | 38,10 % | 0,14240 |
| Letztes Einzelbild | 263 | 30,55 % | 0,14240 |
| Umgekehrt | 648 | 75,26 % | 0,18325 |
| Gemischt | 574 | 66,67 % | 0,10470 |
| Vier Bilder früher | 658 | 76,42 % | 0,06142 |
| Teilweise verdeckt | 531 | 61,67 % | 0,04588 |
| Erste Hälfte durch anderes Fenster ersetzt | 214 | 24,85 % | 0,06543 |

Gegenüber dem mittleren Einzelbild beträgt der Abstand 37,40 Prozentpunkte. Der normale Positionsfehler ist um 60,46 Prozent kleiner als beim Festhalten der letzten Position (0,07099). Damit sind beide Hürden erreicht. Für die Einzelbildklassifikation wurde ein eigener Kopf auf mittleren Einzelbildern unterrichtet. Die Einzelbild-Positionswerte stammen dagegen aus einer konstant wiederholten Aufnahme ohne messbare Bewegung. Beim früheren Fenster bleibt das zukünftige Ziel unverändert, der zeitliche Abstand wird also größer. Der Szenenwechsel ist künstlich erzeugt. Am häufigsten verwechselt der Leser Gehen und Joggen sowie Joggen und Rennen. Keine der Aufgaben belegt, dass er eine menschliche Absicht oder Ursache erkannt hat.

### Übertragung auf eine andere Kamera

[Kameradaten](evidence/pt11/video11ah/views.json) · [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/51169045483)

Im EPFL-Versuch wurden für jede der sieben Personen alle ihre Aufnahmen aus dem jeweiligen Unterricht entfernt. Die vier ersten Kameras der anderen Personen lieferten die Lehrbeispiele für elf Handlungen, Kamera 5 war im gesamten Unterricht ausgeschlossen. Nach 20 beobachteten Bildern auf denselben 216 verfügbaren Paaren gelangen auf Kamera 1 insgesamt 149 Zuordnungen, auf Kamera 5 insgesamt 150 und mit der Summe beider Ausgaben 155. Der kleine Unterschied ist kein verlässlicher Vorteil. Die vorgegebenen Ausschnitte helfen erheblich. Die 216 Paare stammen aus 251 zusammengefassten Aufnahmeschlüsseln. Die folgenden Kurse nutzen dieselbe Sammlung in einer eigenen festen Aufteilung. Sie sind keine weitere unabhängige Bestätigung des Kameraergebnisses.

## 2 · Einzelne Gegenstände und veränderte Pläne

Bei der [Regionssuche](REGION11AH.md) verfehlten zwei Versuche die Ablehnung unbekannter Gegenstände mit jeweils 32/32 Fehlannahmen. Die erste Meldung von 63/96 erkannten bekannten Objekten ließ sich nur mit 70/96 wiederholen. Die ursprüngliche Ausführung ist in diesem Punkt nicht verlässlich rekonstruiert. Die dichtere Rotation allein ergab 96/96 bekannte Treffer und löste das Problem mit fremden Objekten nicht.

[Neue Festlegung](PT11AH_REGION_PLAN.md) und [neue Messung](evidence/pt11/video11ah/new.json). Die nur auf Entwicklungsfällen bestimmte Grenze 0,065 erreichte auf selbst vorgeschlagenen Rechtecken 192/192 korrekte Identifikationen und 4/64 Fehlannahmen. Bei vorgegebenen Rechtecken gelangen 192/192 und 0/64. Eine erste Auswertung mit verratenem Zielrechteck wurde verworfen. Die gültige Fassung sucht den besten Kandidaten vor dem Vergleich mit der Wahrheit. Die Figuren sind künstlich und räumlich getrennt.

Der [Planleser](DIAGRAM11AH.md) erfasst 48/48 Knoten- und Kantenmengen einschließlich Beschriftung, wählt 48/48 erste Schritte und vollständige Wege richtig und enthält sich bei 24/24 unlesbaren Plänen. Der alte Leser enthielt sich bei allen 72 Fällen. Eine neue Farbe und Schrift wurden gezielt implementiert. Die Erkennung beliebiger Schrift oder unbekannter Darstellungsstile ist weiterhin offen.

## 3 · Welche Methode passt zur Frage?

[Sprachwahl und Ausführung](../scripts/apply11ah.py) · [Direkter Videozugang](../scripts/commands11ah.py) · [Zusatzprüfung](evidence/pt11/video11ah/commands.json)

Zwei gelernte Ausgänge schätzen aus Wortvorkommen den gewünschten Kanal und die Operation. Neue Wortfolgen ergeben 27/27 passende Entscheidungen, der Vergleich über den exakten Frageschlüssel 0/27. Die Wortreihenfolge und einzelne Kombinationen sind neu. Die tragenden Wörter sind aus Demonstrationen bekannt. Keine der neun Kombinationen aus Paarbezeichnung und Wegauftrag kam als vollständige Anweisung vor. Der Abstand zur exakten Zeichenfolge ist bei geänderten Formulierungen zu erwarten. Das ist keine Prüfung freien Sprachverständnisses.

Ohne die notwendige Beobachtung blieb die Antwort 27/27 Mal aus. Bei ausdrücklich markiertem Widerspruch ebenfalls 27/27. Im Kameraversuch unterschieden sich die beiden vorhergesagten Klassen in 114 Vergleichen über vier Schüler. Die Sperre ließ in diesen Fällen keine Antwort durch. Der Vergleich der beiden Kategorien und die Sperre sind fest programmiert. Eine eigenständig erlernte Quellenkritik ist damit noch nicht gezeigt.

Ein [getrennter direkter Aufruf](https://github.com/Griggelor/VibeWeights/actions/runs/51170432516) wählt anhand der Formulierung, ob er eine Handlung benennen, eine Position prognostizieren oder einen Rasterplan ausführen soll. Ein eigener auf Bewegungsmerkmalen gelernter Kopf erreicht auf 385 EPFL-Aufnahmen 272 richtige Handlungsklassen, einen mittleren Positionsfehler von 0,06603 Bildbreiten und 346 richtige Gesamtwege. Die 385 Aufnahmen sind dieselben wie im folgenden Lehrblock. Die Ergebnisse dieses anderen Kopfes zählen nicht als weitere unabhängige Prüfung.

## 4 · Wann ist zusätzliche Evidenz ihren Preis wert?

[Belege und Gruppierung](../scripts/episodes11ah.py) · [Summen](evidence/pt11/video11ah/summary.json)

Die Kalibrierung verwendet 22 Kamerapaare einer eigenen Person, die Prüfung 77 Paare zweier weiterer Personen. Pro Paar werden Auflösung, Teilverdeckung und vollständige oder fehlende Anweisung unabhängig variiert. Zwei gegensätzliche Anweisungen ergeben 16 Varianten je Paar und Schüler. Die 4.928 Entscheidungen sind damit wiederholte Messungen an 77 gemeinsamen Situationen. Eine zweite Kamera und ein früheres Fenster sind weitere Ansichten derselben Handlung. Die Kalibrierung einer einzigen Person ist eine wesentliche Einschränkung.

Eine richtige Antwort zählt +1, eine falsche −1, eine Enthaltung 0. Jede Hilfe kostet 0,08. Eine empirische Tabelle erhält die Eindeutigkeit der Anweisung, einen Kontrastindikator im Bildzentrum und eine grobe Konfidenzklasse. Sie kennt die Antwort der Hilfe beim Entscheiden nicht. Das Versuchsprogramm berechnet die alternativen Ausgänge vorab für alle Vergleiche. Die Kosten sind abgerechnete Informationspreise. Der Lauf spart dadurch keine reale Rechenzeit. Bei unklarer Anweisung gilt ohne Erklärung zunächst die erste Lesart. Die Erklärung gibt die gemeinte Lesart frei, keine Filmklasse.

| Strategie | Richtig | Falsch | Gewonnen | Verloren | Mittlerer Nutzen |
|---|---:|---:|---:|---:|---:|
| Direkt | 3.182 | 1.746 | 0 | 0 | 0,2914 |
| Zweite Kamera | 3.336 | 1.592 | 719 | 565 | 0,2739 |
| Früheres Fenster | 3.352 | 1.576 | 599 | 429 | 0,2804 |
| Erklärung | 3.900 | 1.028 | 975 | 257 | 0,5028 |
| Enthaltung | 0 | 0 | 0 | 3.182 | 0,0000 |
| Zufall | 2.775 | 1.215 | 447 | 854 | 0,2678 |
| Nur Auflösung | 3.900 | 1.028 | 975 | 257 | 0,5028 |
| **Gelernte Wahl** | **4.055** | **873** | **1.170** | **297** | **0,5921** |

Der Schüler antwortete 1.626 Mal direkt, wählte 134 Mal die andere Kamera, 838 Mal das frühere Zeitfenster und 2.330 Mal eine Erklärung. Die Enthaltung war verfügbar, wurde hier aber nie gewählt. Die Wahl anhand der Auflösung allein ergab immer die Erklärung. Alle vier Schüler übertrafen diese Strategie im Nutzen. Die Möglichkeit einer zusätzlichen Beobachtung war nützlich, der ständige Kauf derselben Beobachtungsart zu teuer.

## 5 · Spätere Experten wiederfinden

[Verfahren und Einzelvergleiche](SWITCH11AH.md) · [Messwerte](evidence/pt11/video11ah/switches.json)

Die primäre Bestätigungsregel liefert bei stabilen Bedeutungen 6.702 gegenüber 6.705 richtigen Antworten mit fester Auswahl. Bei geänderten Bedeutungen sind es 3.729 gegenüber 3.820. Gegen die offene Suche gewinnt sie zunächst 27, verliert aber nach Revision 120. Die Hürde ist verfehlt. Wer die zweite Hälfte der Belege vollständig für die Wechselentscheidung reserviert, verzichtet auf eine erneute Schätzung innerhalb der alten Auswahl. Dieser Verzicht kann bereits bei der Rückkehr zur früheren Menge schaden. Kein Kandidat wird entfernt.

## 6 · Längerer Lehrblock mit Fachwechsel

[Lehrplan](PT11AH_COURSE.md) · [Trainingsschleife](../scripts/course11ah.py) · [Trainierbare Köpfe](../src/vibeweights/learning11ah.py) · [Mengen und Belegwert](evidence/pt11/video11ah/material.json) · [GitHub-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/51170021290)

Vier geschützte Vorgänger mit den Startwerten 16521, 16522, 17521 und 17522 wurden unabhängig rekonstruiert. Für jede Linie gibt es zwei neue private neuronale Köpfe mit je 96 inneren Einheiten, einer nichtlinearen Aktivierung und Adam-Updates. 40 Runden mit je einer Foto- und einer Filmlektion, zwölf Aktualisierungen pro Lektion, ergeben 960 Lernschritte je Schüler. Der Schüler sieht in jeder Lektion neue Beispiele und zieht Übungen aus dem bis dahin verfügbaren Material. Die erste Lehrcharge legt die Skalierung fest. Gelernt werden die beiden privaten Abbildungen. Der vortrainierte Fotoencoder und der bisherige Textleser bleiben unverändert.

320 Lehrfotos und 80 bisher in den Fotoprüfungen ungenutzte Bilder, je 16 pro Kategorie. Mehrere Aufnahmen können von Konten früherer Prüfungen stammen. Bei den Videos lieferten vier Personen 598 Lehransichten, eine weitere 154 Kalibrieransichten und zwei weitere 385 Prüfansichten. Für die Rückfrage zählen nur vollständige Kamerapaare. Alle Schüler erhalten dasselbe Material mit unterschiedlichen Initialisierungen und Lehrreihenfolgen. Die Bilder und Filme der Prüfung bleiben über die Messzeitpunkte identisch. Keine ihrer Antworten steuert die Updates.

| Runde | Fotos von 320 | Filme von 1.540 |
|---:|---:|---:|
| 1 | 163 | 480 |
| 5 | 204 | 700 |
| 10 | 237 | 856 |
| 20 | 250 | 980 |
| 30 | 260 | 1.019 |
| 40 | **270** | **1.068** |

Der Kurs erreicht am Ende in beiden Fächern den höchsten gemessenen Gesamtwert. Die Linie 16522 fällt bei Fotos von Runde 10 zu 20 von 63 auf 62 richtige Antworten zurück und beendet den Kurs mit 70. Lokale Rückgänge während weiterer Lehre sind also möglich. Die Antworten im jeweils ruhenden Fach bleiben in 72.860 direkten Vergleichen gleich. Der Versuch begünstigt das durch getrennte Köpfe. Ob wechselnder Unterricht besser als blockweiser ist, kann dieser Aufbau nicht entscheiden.

### Anwendungen ohne vorgeführten Gesamtweg

Aus den Kategorien lernt je ein Projektor zwei vorgegebene Gruppen. Für zwei Beobachtungen bestimmt die Gleichheit oder Verschiedenheit beider Gruppen die erste Abzweigung. Die Kombination selbst wird durch das Versuchsprogramm vorgegeben. Die 24 Pläne werden jeweils für beide Zweigwerte aus dem Raster gelesen. Die Testfälle kombinieren neue Beobachtungen mit diesen Plänen. Eine korrekte Gruppe reicht zum Lösen, auch wenn die genaue Kategorie falsch war.

| Eingaben | Vollständige Wege | Anteil |
|---|---:|---:|
| Foto und Plan | 297/320 | 92,81 % |
| Film und Plan | 1.361/1.540 | 88,38 % |
| Foto, Film und Plan | 1.261/1.540 | 81,88 % |

Die vier einzelnen Ergebnisse sind [317](evidence/pt11/video11ah/course16521.json), [320](evidence/pt11/video11ah/course16522.json), [326](evidence/pt11/video11ah/course17521.json) und [298](evidence/pt11/video11ah/course17522.json) von jeweils 385 kombinierten Anwendungen. Mit zutreffender Gruppenzugehörigkeit sind alle Wege ausführbar. Die 279 Fehler im kombinierten Feld entstanden an der Zweigwahl. Falsche Einzelentscheidungen können sich im Gruppenvergleich aufheben.

### Rücknahme und Schutz

Nach Runde 20 wurden Parameter, beide Adam-Zustände, Zufallsgenerator und Übungsspeicher serialisiert und wiedereingelesen. Alle vier Endzustände stimmen mit lückenloser Wiederholung überein. Je Kopf wurde zusätzlich ein Lehrbeispiel der 22. Runde entfernt. Der Neuaufbau stimmt mit einem von Anfang an entsprechend gefilterten Kurs überein und unterscheidet sich vom vollständigen Kurs. Der Test betrifft einzelne spätere Beispiele, keine vollständige Löschung aller von einer Quelle abgeleiteten Merkmale oder der ersten Kalibriercharge.

Über vier Linien blieben 34.816 frühere Textanwendungen je Auswahlverfahren unverändert. Seltene und abhängige Wege, frühere und revidierte Bedeutungen sowie die Elternstände wurden mit dem PT11AG-Archiv abgeglichen. Der [erneute Aufbau aller acht Linien](https://github.com/Griggelor/VibeWeights/actions/runs/51170635211) bestätigt die archivierten Wechsel- und Schutzwerte. Die geschützte Basis war keinem visuellen Optimierer zugänglich. Die trainierten Köpfe wurden nur für die Versuche verwendet. Das physische Windows-Zielgerät war nicht Teil dieser Messung.

[Fortlaufendes Journal](DEVELOPMENT_LOG.md) · [Wiederholung und Bedienung](VIDEO11AH.md) · [Folgeaufgaben](ACTIVE_ROADMAP.md)
