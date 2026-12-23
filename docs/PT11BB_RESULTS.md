# PT11BB · Was bleibt von einem Lehrer, einer Notiz und einem Film?

23. Dezember 2026 · [Vorhaben](PT11BB_PLAN.md) · [Messlabor und Nachbau](COURSE11BB.md) · [Ergebnisse als JSON](evidence/pt11/compiler11bb) · [Roadmap](ACTIVE_ROADMAP.md)

**Der Schüler hat vier bisher fehlende Funktionen übernommen.** Der geschützte PT11BA-Stand hat damit in einer getrennt ladbaren Erweiterung zwölf Messfunktionen. Bei vorgeschriebener Antwort findet und berechnet der Schüler jetzt 38 statt 25 von 48 alten Physikaufgaben. Dieser Gewinn kommt vollständig aus den neuen Rechenwegen. Die frühere Sprachzuordnung bleibt bei 378 von 378 Eingaben unverändert. Im vorsichtigeren Modus beantwortet er von den 48 Fällen nur 17 auf Anhieb. Alle 17 sind richtig.

Das Ergebnis betrifft vorbereitete Messgrößen, kurze strukturierte Texte und ein bekanntes Lernvideo. Freie fachliche Diskussion, beliebige Dokumente, neue Naturgesetze oder der vollständige Transfer eines Transformers wurden nicht gezeigt. Der geschützte Elternstand ist unverändert. Die vier Versuche variieren Netze, Eingaben und Verbindungen beim selben Schüler.

## BB1 und BB2 · Wie erkennt man eine fremde Fähigkeit?

Der [Versuchsaufbau](../scripts/networks11bb.py) erzeugt je Durchgang zwölf intakte und zwölf absichtlich beschädigte Spezialisten. Auf 2.600 Punkten pro Durchgang lernen ein Sinusnetz und ein Netz mit multiplikativ verknüpften Zweigen die zwölf Messfunktionen. Für jede Funktion kommt abwechselnd eine der beiden Bauarten ins Angebot. Vor der Diagnose werden die Neuronen umgeordnet und die Kandidaten durchmischt. In der negativen Kontrolle fehlen die dazu passenden Umordnungen der Ausgangskanten.

Der [Leser](../src/vibeweights/transfer11bb.py) kennt eine Liste möglicher Operationen. Er prüft anhand von Tensorformen und 19 Funktionsproben je Kandidat, welche Eingangs- und Ausgangsgewichte zueinander gehören. Er prüft transponierte Anordnung, Achsentausch, Vorzeichen, Skalierung um π und drei Aktivierungsfunktionen. Wenn mehrere Erklärungen passen oder keine, verzichtet er aufs direkte Lesen. Im Hauptpool variieren Reihenfolge, Breite, Transposition, Bauart und korrekte Verdrahtung. Die Einheiten- und Mehrdeutigkeitsfälle stehen in den [zusätzlichen Tests](../tests/test_compiler11bb.py).

- Bei 48 funktionsgleichen Umordnungen betrug die mittlere Kosinusähnlichkeit der unbereinigten Gewichte nur 0,0105. Der größte RMSE zwischen den Antworten lag bei 1,47 × 10⁻¹⁴ oder darunter. Bei zerstörten Verbindungen betrug bereits der kleinste RMSE 0,51.
- Der Leser erkannte die Sinusstruktur bei allen 24 intakten und allen 24 beschädigten Sinusnetzen. Für 48 Netze mit multiplikativem Zweig verzichtete er auf eine Strukturaussage. Das korrekte Erkennen einer Bauart belegt noch keine korrekte Fähigkeit.
- Die Zuordnung zu den Lücken erfolgt anhand der Antworten auf denselben 19 Punkten im Vergleich zu unabhängigen Matrixrechnungen. Der Schüler bearbeitet die vier offenen Funktionen in der Reihenfolge der besten Übereinstimmung. Kein beschädigter Kandidat wurde übernommen. Das Angebot und die Definition der Aufgaben stammen von der Versuchsleitung.

## BB3 und BB4 · Gewichte übersetzen oder Verhalten beobachten

Der neue Leser lernt an 18 × 18 verschiedenen Eingangsfrequenzen und zwei Phasen, wie die Gewichte eines einzelnen Sinusneurons in eine zweidimensionale Chebyshev-Darstellung übersetzt werden. Für die spätere Anwendung werden die Beiträge aller Neuronen gewichtet addiert. Die Phasenzerlegung und die Wahl der Basis sind eingebaut. Die Übertragungsmatrix wird aus Beispielneuronen gewonnen. Die getesteten Spender haben neue Gewichte und Breiten. Bei unbekannter Bauart passt der Schüler die Darstellung direkt an beobachtete Antworten an. Er beginnt bei 36 Zusatzabfragen und vergrößert das Raster nur bei Bedarf. Der Versuch setzt die Messdomäne von PT11BA voraus.

| Weg | Übernahmen | Weitere Abfragen der gewählten Netze | Mittlerer RMSE |
|---|---:|---:|---:|
| Gelernte Übersetzung der Sinusgewichte | 8 | 0 | 0,000014 |
| Ausführung der unbekannten Netzbauart | 8 | 488 insgesamt | 0,006417 |
| Vergleich mit 36 Antworten, beide Bauarten | 16 | 36 je Netz | ca. 0,02765 |
| Vergleich mit 196 Antworten, beide Bauarten | 16 | 196 je Netz | ca. 0,000021 |
| Falscher Spender mit 196 Antworten | 16 | 196 je Netz | ca. 0,7822 |

Die Angaben zu den Abfragen sind zusätzlich zur Diagnose. Jede der vier Diagnosen kostet 456 Ausführungen einzelner Kandidaten. Dazu kommen 19 Sollwerte pro Ziel für die Zuordnung und 32 weitere Sollwerte für die Entscheidung zur Übernahme. Ein direkter lokaler Polynomfit mit diesen 51 Sollwerten erreicht je nach Zielgruppe 0,06550 beziehungsweise 0,03516 RMSE. Die Kontrolle mit derselben Interpolationsbasis und 36 direkt gegebenen Zielwerten erreicht rund 0,02765. Das Ergebnis hängt also von der Darstellung, dem Zugriff auf Sollwerte und dem Budget ab. Der direkte Weg ist in diesem Aufbau sparsamer nach erfolgreicher Strukturerkennung. Die Vorarbeit ist nicht kostenlos.

Alle 16 Übernahmen blieben unter der geforderten Grenze von 0,03 RMSE auf 1.122 weiteren Punkten. Die vier Läufe verwenden dieselben Testpunkte. Der erste Lauf 18100 liefert den [gespeicherten Zusatz](evidence/pt11/compiler11bb/extension.json). Die übrigen Läufe dienen der Kontrolle. Die folgende Tabelle bezieht sich auf die getrennte Neustartprüfung mit 1.024 Zufallspunkten und 81 Rasterpunkten.

| Neu verfügbar | Weg im gespeicherten Stand | RMSE |
|---|---|---:|
| Null in der Z-Basis | Gewichte | 0,000010 |
| Heller Ausgang im Interferometer | Verhalten | 0,006070 |
| Reinheit nach Dephasierung | Gewichte | 0,000028 |
| Besetzung nach Amplitudendämpfung | Gewichte | 0,000015 |

Größter absoluter Fehler über alle zwölf Funktionen nach Neustart auf den zusätzlichen 1.105 Punkten war 0,015975. Insbesondere am Rand kann eine Näherung einen unphysikalischen Wert ergeben. Das Messlabor kennzeichnet solche Fälle bei den neuen Köpfen. Es begrenzt sie nicht still auf das Intervall. [Einzelwerte und Kosten](evidence/pt11/compiler11bb/networks.json)

## BB5 und BB6 · Messnotizen als Gewichte

Ein Text nennt Messachse, gezählten Ausgang und symmetrische Verwechslung der beiden Anzeigen. Daraus entsteht ein eigener linearer Messkopf mit vier Zahlen. Erst danach erhält er einen Bloch-Vektor. Die Unterrichtsziele stammen aus Dichtematrizen und verrauschten Projektoren an 24 Zuständen pro Text. Die späteren Testzustände werden beim Erzeugen der Gewichte nicht verwendet.

Der [Encoderlauf](https://github.com/Griggelor/VibeWeights/actions/runs/51445667047) verarbeitete 132 Beschreibungen mit insgesamt 4.320 Tokens durch das eingefrorene Qwen3-Embedding-4B. Die einzelnen Dokumente sind kausal voneinander getrennt. Eingabe, letzter und gemittelter Zustand nach Schicht 12, 24 und 36 sowie normierter Ausgang werden separat getestet. Die zugehörigen Köpfe lernen aus Ähnlichkeiten zu den 72 Trainingsdokumenten mit derselben kubischen Kernel-Ridge-Regression. Zwölf neue Formulierungen wählen den Leser, 48 weitere Texte mit anderen Fehlerquoten und zwei weiteren Vorlagen dienen der Prüfung. Die Ergebnisse sind kein vollständiger Nachbau von IMPACT.

| Leser | RMSE Kalibrierung | RMSE auf 48 Texten und je 256 Zuständen |
|---|---:|---:|
| Qwen Eingabe | 0,2550 | 0,2707 |
| Qwen Mittel nach Schicht 12 | **0,2025** | **0,2114** |
| Qwen Mittel nach Schicht 24 | 0,3406 | 0,3624 |
| Qwen Mittel nach Schicht 36 | 0,2653 | 0,2826 |
| Qwen normierter Ausgang | 0,2427 | 0,2365 |
| Falsch zugeordnete Unterrichtsziele am Ausgang | 0,2879 | 0,2720 |
| Lokaler Wort- und Zahlvergleich | 0,1928 | 0,2028 |
| Lokale Trennung von Achse, Vorzeichen und Fehlerrate | unter 10⁻¹² | unter 10⁻¹² nach Einheitenerweiterung |

Die gewählte Qwen-Schicht reagierte auf Umformulierungen mit einem mittleren Abstand der erzeugten Gewichte von 0,114. Beim Wechsel des Vorzeichens waren es nur 0,084 und bei zehn Prozentpunkten anderer Fehlerrate 0,007. Das erklärt einen Teil der Schwäche als präziser Messcompiler. Die lokalen Vergleichsgewichte ohne Faktorisierung erlaubten bei 36 von 48 Texten mindestens einen unphysikalischen Zustand. Acht Varianten und die [vollständigen Messungen](evidence/pt11/compiler11bb/notes.json) bleiben verfügbar.

Der lokale Leser profitiert stark von der bekannten Aufgabenstruktur. Er trennt aus den gemessenen Gewichten die Achse, das Vorzeichen und den Betrag. Wiederkehrende Wörter werden den Gruppen zugeordnet, die Stärke wird aus der einzigen Zahl linear geschätzt. Die erste Fassung fragte bei 24 Texten mit „von hundert“ nach. Diese Einheit wurde manuell ergänzt. Anschließend bestanden 48 zusätzliche Texte mit weiteren Quoten und Prozentzeichen sowie sieben vordefinierte Ablehnungsfälle. Die gleichen Schlüsselwörter bleiben erkennbar. Allgemeines Textverständnis folgt daraus nicht. Die Qwen-Vektoren und die ursprünglichen Notizen sind für die spätere Berechnung entbehrlich.

## BB7 · Film, gesprochene Zeit und Text

Im [Fahrversuch](../scripts/motion11bb.py) liefert der Film die Geschwindigkeit, der Ton eine gesprochene englische Sekundenzahl und ein zusätzlicher Satz den Startort und die Richtung. Der Compiler lernt aus 413 synthetischen Beispielen und je drei Ortsbeobachtungen eine Projektion auf zwei Zahlen für die Gerade. Eingaben sind Polynommerkmale bis Grad drei, also auch die dafür nötigen Produkte. Die Sprachmerkmale für die Richtung werden aus zwei Vorlagen gelernt. Im Versuch kommt eine dritte zum Einsatz. Erst nach der Übersetzung werden vier weitere Zeitpunkte abgefragt. Für die neun Abschnitte des bekannten Films gelten die festen PT11AY-Zeitfenster und der frühere Bildausschnitt.

| Darstellung | Bytes für die zwei Zahlen und ggf. Rest | Treffer innerhalb 1 mm von 36 |
|---|---:|---:|
| Direkte Rechnung mit den erkannten Werten | – | 28 |
| Zwei FP32-Werte | 8 | 28 |
| Zwei FP16-Werte | 4 | 12 |
| Zwei ganzzahlige 8-Bit-Werte | 2 | 4 |
| Zwei 8-Bit-Werte und Startrest in Millimetern | 4 | 28 |
| Dieselbe Variante mit richtigen Sensoreingaben | 4 | 36 |

Die vier Byte sind ein getestetes Packformat für den eng begrenzten Wertebereich mit ganzzahliger Geschwindigkeit. Die JSON-Datei, Sensoren, Warnungen und Decoder kosten zusätzlichen Speicher. Der Rest ist ausdrücklich in Millimetern kodiert. Das ist eine domänenspezifische Darstellung, kein trainiertes Videosprachmodell. In der Reihenfolge vertauschte Film-, Ton- und Textsignale ergaben 1, 0 und 0 Treffer. Die fehlenden drei Modalitäten wurden jeweils abgewiesen. Aus 450 vorhandenen Sprachaufnahmen eines zurückgehaltenen Sprechers und jeweils drei neuen Geschwindigkeiten gelangen 1.149 von 1.350 kombinierten Vorhersagen. Die Fälle teilen Aufnahmen.

**Die zwei Hörfehler bleiben erhalten.** Alle neun Geschwindigkeiten und sieben der neun Zeiten wurden erkannt. Für eine Zusatzprüfung nach der Sichtung der Ergebnisse verwendet die Rückfrage das untere Fünf-Prozent-Quantil der Hörsicherheit auf 225 bekannten Sprecherbeispielen. Sie markiert Szenen 6, 7 und 8. Nur 6 und 7 waren falsch. Mit richtigen simulierten Bestätigungen ergeben sich 36 Treffer. Das ist eine Obergrenze mit Hilfe. Beim zurückgehaltenen Sprecher wurden 56 der 67 Fehler markiert, bei 135 Rückfragen von 450. [Filmwerte und Kontrollen](evidence/pt11/compiler11bb/trip.json)

## BB8 und BB9 · Rückfragen, Erhalt und Neustart

Die Sprachauswahl bleibt beim geschützten PT11BA-Kopf. Aus zwölf passenden und zwölf fachfremden Kalibriertexten bestimmt der Schüler eine Grenze für den normierten Abstand der beiden höchsten Bewertungen. Ein falscher Vorschlag kostet doppelt so viel wie ein richtiger einbringt. Ein Auslassen zählt null. Diese Vorgabe ist eine Versuchsentscheidung. Bei Unklarheit darf der Nutzer die vorgeschlagene Zuordnung im Studio bestätigen oder anders formulieren.

| Stichprobe | Antwort erzwungen | Mit Rückfrage |
|---|---|---|
| 48 alte Physikaufgaben | 38 richtig, 10 falsch | 17 richtig, 31 Rückfragen |
| 24 weitere Physikaufgaben | 22 richtig, 2 falsch | 18 richtig, 6 Rückfragen |
| 12 fachfremde Anfragen | 12 falsche Annahmen | 2 falsche Annahmen, 10 ausgelassen |

Bei den alten Aufgaben wären 21 der 31 ausgelassenen Vorschläge richtig gewesen. Die beiden verbleibenden Fehlannahmen der neuen Prüfung betrafen Börsenkorrelation und Spiegelung der Y-Achse. Selbstsicherheit allein genügt nicht für die Erkennung fachfremder Aufgaben. Die Tabelle prüft den Entscheidungskopf ohne manuelle Bestätigung. Sie ersetzt keinen offenen Dialogtest. [Aufgaben](evidence/pt11/compiler11bb/language.json) · [Neustart](evidence/pt11/compiler11bb/restart.json)

Die zusätzliche Datei hat 20.314 Byte. Der frühere 412.096-Byte-Stand bleibt als Elternstand erforderlich. Ein frischer Python-Prozess erhält nur den Elternstand, die Erweiterung und drei Inferenzdateien. Er kennt keine Sollwerte und darf während der Abfrage keine weiteren Dateien, Modelle oder Netzwerkverbindungen öffnen. Der Test umfasst alle 378 früheren Zuordnungen, alte und neue Physikfunktionen, die kompilierten 48 Messungen und neun Filmszenen. Die ursprüngliche Studio-Laufzeit mit ihren Sensoren wird nur für die vorausgehende Kompilierung und den vollständigen interaktiven Betrieb gebraucht. Der Weltbildkern wurde nicht verändert.
