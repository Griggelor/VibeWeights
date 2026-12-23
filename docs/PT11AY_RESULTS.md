# PT11AY · Der Wagen im Bild und die Zahl aus dem Lautsprecher

23. Dezember 2026 · [Versuchsfrage](PT11AY_PLAN.md) · [Festlegungen](PT11AY_COURSE.md) · [Messdaten](evidence/pt11/studio11ay/) · [Studio und Wiederholung](COURSE11AY.md) · [Nächster Versuch](ACTIVE_ROADMAP.md)

**Die Schüler können eine sichtbare Bewegung mit einer gehörten Fahrzeit zu einer Strecke verbinden.** Mit zurückgehaltenen Aufnahmen von fünf bekannten Stimmen gelangen 99,33 % der Aufgaben. Bei einer vollständig zurückgehaltenen Stimme waren es 84,17 %. Bei vertauschter Tonspur blieben in dieser Gruppe 1,94 %, bei vertauschter Bewegung 0,85 %. In einer gesonderten Prüfung des tatsächlich kodierten Films stimmten 29 von 36 Streckenangaben. Diese Aufgabe verlangt beide Sinne. Sie ist viel enger als das Verständnis einer frei gesprochenen Physikvorlesung.

## Was aus dem Versuch geworden ist

Auf Wunsch nach einem Zugang zum Modell gibt es jetzt das [lokale Studio](../studio/ANLEITUNG.txt) mit Aufgabenchat, Physiklabor, Mikrofon und Dateieingabe, Zeichenfeld, Fortsetzung der freien Wahl und Speicherständen. Die acht Hauptläufe stammen von den vier freien PT11AX-Werkstätten. Im Studio lassen sich alle 32 Messzeitpunkte separat laden. Kein externer Dienst antwortet für den Schüler. Die Oberfläche formuliert Statusmeldungen und stellt Rechenergebnisse dar. Eigene Ergänzungen werden in neuen Kopien gespeichert.

## Versuchsaufbau

Bei PT11AX half das Bild einer Vorlesung in der kleinen Tafelprobe kaum. Hier fährt ein Wagen während genau einer Messsekunde mit konstantem Tempo an Teilstrichen vorbei. Ein Teilstrich entspricht einem Meter. Das Bild enthält keine Angabe der gesamten Fahrzeit. Eine einzelne aufgezeichnete englische Ziffer nennt diese Zeit in Sekunden. Aus der Aufgabe „Fahrstrecke bei gleichbleibendem Tempo und gegebener Fahrzeit“ und Zahlenbeispielen musste jeder Schüler die passende Rechenregel auswählen. Bei der Fahrt selbst ist der Auftrag bekannt.

- Der [Audioadapter](../src/vibeweights/ear11ay.py) verarbeitet PCM-Samples. Er vereinheitlicht die Abtastrate auf 8 kHz, schneidet leise Ränder ab und misst in überlappenden Fenstern die Energie in 30 Frequenzbändern. 14 zeitliche Zusammenfassungen sowie Mittel und Streuung ergeben 480 Merkmale. Ein kleines neuronales Netz lernt daraus zehn Ziffern. Der Dateiname und das Transkript sind für die Vorhersage unzugänglich.
- Der [Bewegungsadapter](../src/vibeweights/motion11ay.py) erhält elf Rasterbilder über eine Sekunde. Eine fest programmierte Helligkeitsauswahl verfolgt den Schwerpunkt des Wagens. Ein zweites Netz lernt die Zuordnung der Verschiebungsfolge zu neun Tempostufen. Kameradauer, Maßstab, sichtbarer Einzelwagen und freie Bahn sind vorgegeben. Position, Richtung und Aussehen variieren. Die Varianten für die Prüfung stammen aus einem getrennten Bereich des Zeichners. Ähnliche Silhouetten sind möglich.
- Die [Lernumgebung](../src/vibeweights/life11ay.py) bietet sechs Tätigkeitsarten gleichzeitig an. Der Schüler wählt anhand seiner bisherigen Lernerfahrung. Die persönliche Werkstatt wird zum Teil derselben Agenda. Neue Beschreibungen werden nach Prüfung an Zahlenbeispielen zu eigenen Übungsmöglichkeiten. Fehler beim Hören und Sehen führen zu Vorschlägen für Gegenproben mit genau den verwechselten Klassen. Häufigkeit und Reihenfolge werden getrennt von den Prüfaufgaben bestimmt.
- Bei einer neuen Rechenaufgabe werden zunächst die bisherigen 54 Vektoren auf 48 Beispielen geprüft. Bei Bedarf werden frühere Ausdrücke und weitere Grundoperationen kombiniert. 16 weitere Beispiele müssen die gefundene Lösung bestätigen. Die Beispielblöcke enthalten zufällige positive Ziffern. Überlappungen mit früheren Rechenbeispielen sind möglich. Die alte Aufteilung der 1.536 Zahlentupel ist nur für die Vorgänger eine strikte Trennung, da die neuen 64er-Blöcke den ganzen einstelligen Bereich nutzen.

## Material und Grenzen der Auswertung

[Free Spoken Digit Dataset](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/26eb9aaf76e81b692f806f9140c2d2777410d7a1), Jakobovski und Mitwirkende. Von George, Jackson, Lucas, Nicolas und Theo werden die Aufnahmen 5 bis 49 jeder Ziffer zum Lernen verwendet. Aufnahmen 0 bis 4 bleiben der Prüfung vorbehalten. Alle Aufnahmen von Yweweler bleiben im Hauptversuch unbekannt. Das ergibt 2.250 Übungsdateien, 250 Prüfdateien bekannter Sprecher und 500 der anderen Stimme. Die Klangprüfung umfasst alle zehn Ziffern. Die Wegprüfung verwendet nur Fahrzeiten von eins bis neun.

Die vier Schüler verwenden dieselben Prüffälle. In der Wegprüfung wird jede Aufnahme mit allen neun Geschwindigkeiten kombiniert. Die 16.200 Antworten der zweiten Gruppe beruhen auf **einer Stimme mit 450 positiven Prüfaufnahmen**. Die Treffer sind stark voneinander abhängig. Weder die Zahl unabhängiger Personen noch die Zahl von Videoquellen wird durch diese Kreuzung größer.

## Freie Entscheidungen

| Angebot | Entscheidungen aller freien Schüler |
|---|---:|
| Persönliche Werkstatt | 8.060 |
| Gegenproben | 5.692 |
| Bewegung lesen | 5.213 |
| Ganze Fahrt | 5.130 |
| Neue und bekannte Erklärungen | 4.345 |
| Ziffern hören | 4.328 |
| Insgesamt | 32.768 |

Die Kontrollen treffen ebenso viele Entscheidungen in zyklischer Reihenfolge. Ihre Gegenproben nehmen den ältesten offenen Fall. Der freie Schüler priorisiert häufige Verwechslungen. Ein leerer Vorrat an Gegenproben führt zu einer weiteren Fahrt. Eine Entscheidung kann 32 Klassifikationen, eine Werkstattaufgabe oder 64 Zahlenbeispiele umfassen. Die Zahl der beobachteten Beispiele und die Rechenzeit sind daher nicht gleich. Das Experiment vergleicht zwei Gesamtstrategien.

| Entscheidungen je Linie | Freie Fahrtaufgaben mit bekannten Stimmen | Freie Fahrtaufgaben mit fremder Stimme | Zyklisch mit fremder Stimme |
|---:|---:|---:|---:|
| 0 | Kein Streckenbegriff | Kein Streckenbegriff | Kein Streckenbegriff |
| 512 | 32,27 % | 27,23 % | 18,33 % |
| 2.048 | 95,91 % | 79,86 % | 74,11 % |
| 8.192 | 99,33 % | 84,17 % | 83,89 % |

Die freie Strategie erreichte den mittleren Messpunkt mit 931 zusätzlichen richtigen Antworten auf die fremde Stimme. Am Ende blieben 45 von 16.200 Antworten Unterschied. Das rechtfertigt keine allgemeine Überlegenheit der freien Wahl. Das Hören allein war schon nach 512 Entscheidungen deutlich weiter als die Geschwindigkeitsschätzung.

## Wo liegen die Fehler?

| Prüfung am freien Endstand | Bekannte Stimmen | Fremde Stimme |
|---|---:|---:|
| Ziffern einschließlich null | 994 / 1.000 | 1.715 / 2.000 |
| Geschwindigkeit aus der Bilderfolge | 8.100 / 8.100 | 16.200 / 16.200 |
| Strecke aus Bild und Ton | 8.046 / 8.100 | 13.635 / 16.200 |
| Korrekte Zeit vorgegeben | 8.100 / 8.100 | 16.200 / 16.200 |
| Korrektes Tempo vorgegeben | 8.046 / 8.100 | 13.635 / 16.200 |
| Bildfolge durch Standbild ersetzt | 894 / 8.100 | 1.518 / 16.200 |
| Erkannte Dauer zwischen Aufnahmen versetzt | 9 / 8.100 | 315 / 16.200 |
| Erkanntes Tempo innerhalb der Aufnahme versetzt | 1 / 8.100 | 137 / 16.200 |

Bei den Vertauschungen werden die Ergebnisse der jeweiligen Wahrnehmungswege vor dem Rechnen versetzt. Fehlende Sprache wurde ursprünglich durch die häufigste Modellantwort auf den Trainingsaufnahmen ersetzt. Dabei fiel die Wahl am Ende auf null. Da die Fahrtaufgaben null ausschließen, ergibt diese Kontrolle null Treffer. Sie ist als Zufallsvergleich ungeeignet. Eine feste zulässige Zeit hätte bei korrektem Tempo genau eine von neun Aufgaben gelöst. Die Standbildkontrolle setzt die gesamte Verschiebung auf null.

Die deutsche Beschriftung der Oberfläche und des Films ist von der erkannten englischen Ziffer getrennt. Es wurden weder Sprache aus vollständigen Sätzen noch die Erkennung deutscher Zahlwörter trainiert.

## Prüfung des exportierten Erklärfilms

[Filmaufbau und Auslesung](../scripts/film11ay.py) · [Alle neun Szenen](evidence/pt11/studio11ay/movie.json)

54 Sekunden, neun Abschnitte mit je sechs Sekunden, H.264, 1.280 × 720, 30 Bilder pro Sekunde und AAC-Ton. Nach der Kodierung liest FFmpeg die Bilder der Fahrbahn aus dem bekannten Ausschnitt und die Tonfenster aus der MP4-Datei. Der sichtbare Zeitmesser bleibt außerhalb des hellen Wagenbereichs. Die Lösungsangabe erscheint erst nach den ausgewerteten Bildern und Tonfenstern. Die Zeitpunkte und die Bildregion sind dem Ausleseprogramm vorgegeben. Die Tonbeispiele wurden aus der zurückgehaltenen Stimme wiederverwendet.

Alle 36 Geschwindigkeiten wurden richtig gelesen. Drei Schüler lösten sieben, einer acht von neun Szenen. Bei fünf Metern pro Sekunde und sechs Sekunden hörten alle vier Schüler „three“. Damit meldeten sie 15 statt 30 Meter. Bei vier Metern pro Sekunde und neun Sekunden hörten drei Schüler „one“. Das Beispiel verdeutlicht, wie eine richtige Rechnung trotz falscher Antwort zustande kommt.

## Kann ich meinem Schüler meine Stimme beibringen?

Bei der fremden Stimme wurde „six“ nur 43 von 200 Mal erkannt. In einer [nachträglichen Prüfung](PT11AY_CORRECTION.md) erhielt jede Linie dieselbe Aufnahme mit der richtigen Ziffer. Diese Aufnahme selbst entfiel in der Auswertung.

| Ergebnis | Vorher | Vier Gewichtsänderungen | Persönliche Erinnerung |
|---|---:|---:|---:|
| Weitere Aufnahmen von „six“ | 43 / 196 | 189 / 196 | 90 / 196 |
| Übrige Ziffern der Stimme | 1.672 / 1.800 | 1.462 / 1.800 | 1.647 / 1.800 |
| Bekannte Stimmen | 994 / 1.000 | 920 / 1.000 | 994 / 1.000 |

Die direkte Anpassung verschlechterte die Gesamtzahl um 138. Die getrennte Erinnerung gewann 22 Treffer. Sie wird im Studio für eigene Korrekturen verwendet. Der persönliche Eintrag darf nur eingreifen, wenn er der Aufnahme ähnlicher ist als die nächstgelegene Trainingsaufnahme. Die Klangmerkmale werden im neuen privaten Stand gespeichert. Ein ursprünglicher Lernstand lässt sich jederzeit laden. Die Methode wurde nach Sichtung der Fehler entwickelt. Eine unabhängige Bestätigung mit weiteren Stimmen steht aus.

## Rechenwege und Sprache

Jeder Schüler ergänzte die 292 eigenen Einträge um acht Beschreibungen. Alle acht führten nach dem Lernen auf sämtlichen 1.536 Zahlentupeln zum richtigen Ergebnis. Die Schüler konnten auch zusammengesetzte Rechenwege wiederverwenden. Beispielsweise lässt sich der Abstand zweier Fahrstrecken als größere minus kleinere Strecke darstellen. Die Aufgaben sind von uns vorgegeben. Die Schüler finden die Zuordnung und gegebenenfalls den Ausdruck.

Bei den 16 weiteren Formulierungen stieg die Zahl durchgehend richtiger Zuordnungen je Schüler nur von einer auf drei. Der erfolgreich gelernte Rechenweg ist häufig unter anderen Worten unzugänglich. Auf je 90 früheren Prüftexten blieben es 82 durchgehend richtige, auf den 60 Dialogfragen 56, auf den 180 PT11AX-Texten 155. Über alle Antworten der 180 Texte sank die Zahl richtiger Ergebnisse dennoch um 112. Mit der geschützten früheren Sammlung wurde der vorherige Stand genau wiederhergestellt. Die 39.042 richtigen Handschriftziffern von 40.000 blieben im freien Lauf erhalten. Die zyklischen Kopien landeten bei 38.889.

Der Unterschied zwischen den hier gemessenen 155 und den 156 PT11AX-Zuordnungen im Vorgängerbericht beruht auf einer anderen Auswertung. Hier werden die direkten und ähnlichen Einträge der persönlichen Werkstatt einschließlich der Ausdrücke genutzt und alle 1.536 Ergebnisse verlangt. Der Vorgänger maß zusätzlich die Identität zusammengefasster Rechner. Für Vorher-Nachher-Aussagen sind die gleich ausgewerteten Anfangs- und Endstände dieses Versuchs maßgeblich.

## Was zuerst weiterentwickeln?

Die Differenz zwischen acht bekannten und nur drei von 16 neu formulierten Beschreibungen ist die wichtigste sprachliche Lücke. Die nächste Prüfung sollte zusammenhängende gesprochene Aufgaben mit mehreren Sprechern, frei platzierte Ereignisse in längeren Filmen und verschiedene Formulierungen für denselben Sachverhalt verbinden. Persönliche Korrekturen brauchen unabhängige Gegenproben. Auf dem physischen Strix Halo sollte die lokale Messung vor einer Entscheidung über weitere Beschleunigung stehen. Der bisherige Windows-Test bestätigt die Ausführung auf x64.
