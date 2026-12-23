# PT11AZ · Können wir aus Modellgewichten lernen?

23. Dezember 2026 · [Vorhaben](PT11AZ_PLAN.md) · [Studio und Reproduktion](COURSE11AZ.md) · [Messdaten](evidence/pt11/weights11az) · [Roadmap](ACTIVE_ROADMAP.md)

**Ein eng begrenzter Fähigkeitstransfer ist gelungen.** Der kleine Schüler findet mit einem Auszug aus einem größeren Sprachmodell 184 von 228 gesuchten Rechenwegen. Seine bisherige Wortsuche findet 169, der volle Encoder mit trainierter Zuordnung 199. Die Rechnung bleibt beim bisherigen Schüler. Für freie Unterhaltung, neu erworbenes mathematisches Wissen oder ein eigenes Modell mit fünf Milliarden Parametern gibt es damit keinen Nachweis.

## Was enthält das Studio?

Das vorherige PT11AY-Archiv umfasst 102.542.080 Byte oder 97,79 MiB. Komprimiert entfallen 60.259.948 Byte auf 32 Lernstände, 25.349.925 auf die Windows-Laufzeit, 11.033.662 auf Sprachmaterial und 4.857.012 auf Ziffern. Hinzu kommen Film, Beispiele, Programm, Berichte und Archivverwaltung. Die Lernstände enthalten auch Optimiererdaten und alternative Gewichte.

| Bestandteil eines PT11AY-Schülers | Werte einschließlich Bias |
|---|---:|
| Sprachziffern, 480 → 80 → 10 | 39.290 |
| Bewegung, 11 → 48 → 9 | 1.017 |
| Handschrift, 196 → 96 → 10 | 19.882 |
| Summe der drei neuronalen Pfade | 60.189 |
| Koeffizienten der 54 Rechenwege | 2.538 |

Die alternative Handschriftkopie hat nochmals 19.882 Werte. Die 300 Einträge in 16521-free-8192, Ausdrucksbäume und persönliche Erinnerungen zählen separat. Die drei Netze lösen verschiedene Teilaufgaben. Keines ist ein generatives Sprachmodell.

Der frühere dev115-Versuch im [Projektverlauf](../README.md) hielt zwei überlappende Qwen-Ausschnitte, Olmicro und LoopedWSP mit insgesamt 1.362.480.100 Byte vor. Der spätere Q8-Versuch reduzierte den Speicherbedarf. Die gemeinsame Antwortqualität blieb unbestätigt. Die PT11AY-Checkpoints laden diese Fragmente nicht. PT11AZ verwendet einen anderen Spender. Weder frühere Versuche noch mehrere Kopien desselben Schülers lassen sich zu einer aktiven Parameterzahl addieren.

## Vergleich am eingefrorenen Schüler

[Qwen3-Embedding-4B](https://huggingface.co/Qwen/Qwen3-Embedding-4B/tree/5cf2132abc99cad020ac570b19d031efec650f2b) liefert Sprachvektoren. Der [eigene NumPy-Leser](../src/vibeweights/qwen11az.py) zählte 398 Tensoren mit 4.021.774.336 Parametern. Die beiden BF16-Dateien umfassen 8.043.592.088 Byte. Bei einem eigenen dichten Modell mit fünf Milliarden Gewichten wären allein die BF16-Werte zehn Milliarden Byte. Gradienten, Zwischenzustände, Optimierer und Lernmaterial kämen hinzu. Aus der Größe allein folgt keine bestimmte Fähigkeit.

Der Versuch verwendet einen Schüler und [300 Formulierungen](evidence/pt11/weights11az/questions.json) mit [38 unterschiedlichen Rechenfunktionen](evidence/pt11/weights11az/lessons.json). Die Funktionsgleichheit wurde über 256 positive, zufällige Vierertupel geprüft. Das ist eine numerische Probe. Die Sollfunktionen stammen aus dem [älteren Aufgabenplan](evidence/pt11/transfer11ax/families.txt), den acht Fahrversuchen und zwei zusätzlichen Ausdrücken. Getestet wurde die erste Auswahl ohne Zahlen, persönliche Hinweise oder Enthaltung. 180 Texte stammen von zwei früheren Autoren, 16 aus dem Fahrversuch und 32 aus dieser Runde. Die früheren Texte waren dem Projekt bekannt. Die neuen sind keine unabhängige Blindprüfung. Vortrainingsüberschneidungen sind unbekannt.

| Verfahren | A / 90 | B / 90 | Fahrt / 16 | Neu / 32 | Gesamt / 228 |
|---|---:|---:|---:|---:|---:|
| Bisherige Wortsuche | 81 | 74 | 3 | 11 | **169** |
| Wortteile des Schülers mit neuem linearem Lerner | 86 | 77 | 5 | 13 | **181** |
| Derselbe Lerner aus Spenderwertungen | 86 | 78 | 3 | 15 | **182** |
| Projizierte Eingangsgewichte, auch mit 8 Bit | 85 | 79 | 2 | 18 | **184** |
| Eingangsgewichte und Spenderwertungen | 86 | 79 | 2 | 19 | **186** |
| Voller Encoder, ähnlichster Eintrag | 83 | 82 | 3 | 24 | **192** |
| Voller Encoder, normierter Endzustand und Lerner | 86 | 85 | 5 | 23 | **199** |

**Was stammt aus dem Spender?** Ein stärkerer lokaler Lerner gewinnt allein zwölf Treffer. Der kompakte Auszug liegt drei Treffer darüber. 32 Neuordnungen der Tokenzeilen mit jeweils neu trainierter Zuordnung ergeben im Mittel 173,41 Treffer, Bereich 170 bis 177. Identische Wortteile bleiben dabei identisch, ihre vortrainierten Beziehungen werden zerstört. In der englischen Teilgruppe der 32 neuen Fälle erreichen die Varianten lokal, Auszug und vollständig 0, 5 und 7 von 8. Die Neuordnungen erreichen im Mittel 0,44. Permutierte Unterrichtsziele ergeben mit vollem Encoder einen Treffer von 228. Die Kontrollen belegen einen begrenzten Beitrag der vortrainierten Zuordnung. Sie belegen keine allgemeine Sprachbeherrschung.

**Was geht beim Entfernen verloren?** Die volle Variante korrigiert 36 bisher falsche Antworten und verliert sechs richtige. Beim Gewichtsauszug sind es 27 und zwölf. Eine vollständig spenderfreie Variante verwendet nur die Wortmerkmale des Schülers. Sie lernt die kontinuierlichen Bewertungen des großen Modells auf denselben 300 Unterrichtstexten. Ihr Gewinn gegenüber direktem Unterricht liegt bei einem Treffer. Das ist kein belastbarer Vorsprung. Ein Beispiel für eine Verwechslung im vollen Modell ist die einfache Fahrt mit konstantem Tempo, bei der ein Weg mit Anfangsvorsprung und zwei Intervallen vorgeschlagen wird. Die acht Fahrtregeln sind sprachlich viel seltener vertreten. Im kompakten Modus verschlechtert sich gerade diese Teilgruppe.

## Wie der Auszug entsteht

Der Leser mittelt die Tokenzeilen eines Unterrichtstextes ohne Abschlusszeichen, zentriert mit dem Trainingsmittel und normiert auf Länge eins. Eine Ridge-Regression mit Faktor 0,12 lernt die 38 Ausgaben. Für den Export wird die zentrierte Projektion auf alle 151.665 Token angewandt. Die gemeinsame positive Norm beeinflusst die Rangfolge nicht. Pro Zeile genügen 38 vorzeichenbehaftete Byte und ein Skalierungswert. Die Tabelle enthält 5.763.270 abgeleitete Werte. Die Projektionsdatei mit separatem vollem Ausgabekopf hat 6.291.777 Byte. Der mitgelieferte Tokenizer hat 11.422.947 Byte vor ZIP-Kompression. Die 228 Entscheidungen bleiben nach der Quantisierung identisch. Der Umfang des Unterrichts begrenzt nur dieses Zusatzmodul. Das eigene Weiterlernen bleibt verfügbar.

Im vollständigen Modus werden 36 Schichten mit kausaler Aufmerksamkeit und Abschlusszeichen verarbeitet. Die Ausgabe für das letzte Token nach RMS-Norm geht an einen eigenen linearen Kopf. Die 528 unabhängigen Texte umfassen 11.384 Token. Der Durchlauf dauerte 470,26 Sekunden auf dem GitHub-Runner. Drei separat berechnete Referenztexte weichen relativ in L2 um höchstens 0,00000332 von Transformers ab. Zwei explorative Varianten vor der Endnorm erreichen jeweils 201 Treffer. Die Auslieferung behält den regulären Ausgang bei. Ein Vergleich auf denselben Prüffragen eignet sich nicht zur Auswahl und anschließenden unabhängigen Bestätigung.

[Alle Varianten und Schichten](evidence/pt11/weights11az/summary.json) · [Einzelentscheidungen](evidence/pt11/weights11az/predictions.json) · [Export und Zufallskontrollen](evidence/pt11/weights11az/export.json) · [Referenz](evidence/pt11/weights11az/reference.json). Die sechs Spalten der Rohdaten stehen für A, B, Fahrt, neue Texte, englische Teilmenge und Gesamtzahl. Nur die ersten 300 Zeilen dienen zum Fit. Rohzeilen weiterer Token werden für die Auswertung und die vollständige Vokabularprojektion gelesen. Keine Prüfantworten und keine gespeicherten Prüftextvektoren im Studio.

## Ein Leser für zuvor unbekannte Netze

Der zweite Versuch fragt, ob ein lernendes System aus Parametern direkt eine neue Funktion ableiten kann. Die [Literatur zu Symmetrien neuronaler Gewichte](https://arxiv.org/abs/2302.14040) motiviert die Behandlung austauschbarer Neuronen. Hier verwendet der [Leser](../src/vibeweights/reader11az.py) ein eigenes einfaches Verfahren.

Pro Durchgang werden 768 ReLU-Netze mit zwei Eingängen, einer versteckten Schicht von 16, 32 oder 48 Neuronen und einem Ausgang erzeugt. Jedes approximiert eine andere zufällige Funktion aus derselben Polynomfamilie. Die Eingangsgewichte sind zufällig, die Ausgangskanten angepasst. Für jedes Neuron werden Eingangsgewichte und Bias normiert und die Länge in die Ausgangskante übertragen. Eine gewichtete Summe von 128 radialen Merkmalen ist unabhängig von der Reihenfolge. Der trainierte Leser erzeugt daraus 15 Koeffizienten eines zweidimensionalen Chebyshev-Polynoms bis Gesamtgrad vier. Die Anpassung des Lesers verwendet vorher Ausgaben der Trainingsspender auf einem 17-mal-17-Gitter.

Je Durchgang folgen 128 neue Netze mit 24, 64 oder 96 Neuronen. Zum Übersetzen liest der Schüler nur deren Gewichte. Anschließend wird an 1.024 neuen Punkten pro Netz im Quadrat von −1 bis +1 gemessen. Das R² verwendet pro Netz zentrierte Zielwerte und summiert die Fehlerquadrate über die Netze. Gemittelte Ergebnisse der [drei Läufe](evidence/pt11/weights11az/meta.json) mit insgesamt 384 neuen Netzen.

| Zugriff auf neuen Spender | R² |
|---|---:|
| Gewichte, ohne Funktionsabfragen | 0,96895 |
| 8 Funktionsabfragen | 0,32644 |
| 32 Funktionsabfragen | 0,91970 |
| 128 Funktionsabfragen | 0,96846 |
| Projektion aus 289 Gitterwerten | 0,97023 |
| Falsche Zuordnung beim Training des Lesers | −3,14217 |

Bei zufälliger Umsortierung und positiver Umskalierung jedes Neurons änderte sich kein Koeffizient um mehr als 1,3 × 10⁻¹³. Getrennt vertauschte Ausgangskanten zerstörten das Ergebnis. Der Leser profitiert von der gemeinsamen Funktionsfamilie und der bekannten Schichtstruktur. Er erzielt in etwa den Wert von 128 Abfragen bei vorab bezahltem Meta-Training. Ein fremder Transformer ist kein Netz dieser Familie. Im Studio wird der separate Qwen-Auszug eingesetzt. Der kleine ReLU-Leser ist ein Forschungsversuch.

## Weitere englische Aufgaben nach dem Export

Nach Festlegung der Gewichte und Auswertung der ersten Stichprobe wurde [je ein englischer Satz zu allen 30 alten Familien](evidence/pt11/weights11az/english.json) geschrieben. Dieselbe Versuchsleitung, bekannte Aufgabenklassen, keine weitere Anpassung. Die Antworten wurden vor dem Abgleich mit den [Sollwerten](evidence/pt11/weights11az/english-results.json) berechnet.

| Zugang | Treffer von 30 |
|---|---:|
| Bisherige lokale Wortsuche | 10 |
| Eingangsgewichte, 32 zufällige Zuordnungen | 2 im Mittel, 0 bis 5 |
| Gewichtsauszug vor Quantisierung | 13 |
| Ausgelieferter Gewichtsauszug | 12 |
| Voller Encoder | 29 |

Die Quantisierung ändert zwei Entscheidungen. Eine bleibt falsch und eine zuvor korrekte Antwort zu einem Preis wird falsch. Beim vollständigen Spender scheitert die Frage nach der Zaunlänge eines Gartens. Der Schüler wählt den Gesamtumfang zweier Rechtecke. Die 29 Treffer belegen Transfer in einem bekannten Aufgabenkatalog mit neuen englischen Fragen. Die Auswahl ist klein und von der Versuchsleitung entworfen. Eine offene Fähigkeit zur Übersetzung oder freien Konversation folgt daraus nicht.

## Technische Nachweise

- [Spenderlauf](https://github.com/Griggelor/VibeWeights/actions/runs/51423609263) und [unabhängige Referenz](https://github.com/Griggelor/VibeWeights/actions/runs/51424297536)
- [Export und drei Live-Anfragen](https://github.com/Griggelor/VibeWeights/actions/runs/51425445609) mit dem echten 4B-Modell unter Linux
- [Zusatzprüfung und Windows-Lauf mit dem kompakten Modul](https://github.com/Griggelor/VibeWeights/actions/runs/51425885998)
- [974 Tests, Browser, Windows und frühere Zustände](https://github.com/Griggelor/VibeWeights/actions/runs/51425260240) und [Wiederholung](https://github.com/Griggelor/VibeWeights/actions/runs/51425885921)
- Im frisch entpackten Studio alle 1.043 Manifesteinträge, 32 Lernstände und jeweils 32 weitere Lernentscheidungen unter Linux geprüft. Die Studio-Ausgabe hat 111.023.072 Byte und SHA-256 `d9e350fc28106957a87c7c932b446ea034c6d28592b252234e27dc567493a044`. Der komplette Spender ist separat. Seine Leistung auf Windows und physischem Strix Halo wurde nicht gemessen.

## Nächster Versuch

Vor einer eigenen Milliardenarchitektur die Vorzüge des vollen Encoders gezielt in kleinere Einheiten übertragen. Den Schüler aus neuen unbekannten Beschreibungen selbst Fragen auswählen lassen und an unabhängigen Autoren, ganzen zurückgehaltenen Aufgabenfamilien und neuen Stimmen prüfen. Pro Schritt Übertrag, verlorene richtige Antworten, Laufzeit und tatsächlich aktive Speicherbytes dokumentieren. Eine zweite, strukturell andere Netzfamilie sollte zeigen, ob der Gewichtsleser über das vorbereitete Polynomproblem hinauskommt. Ein eigener 5B-Lauf erfordert ein gesondertes Trainingsbudget, Korpus und Hardwareplanung. In dieser Runde gab es keinen solchen Lauf und keine Änderung am Weltbildkern.
