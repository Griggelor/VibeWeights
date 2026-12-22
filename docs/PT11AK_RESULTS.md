# PT11AK · Wann spart eine gelernte Beziehung neuen Unterricht?

23. Dezember 2026 · [Vorabplan](PT11AK_PLAN.md) · [Kurs und Quellen](COURSE11AK.md) · [Zahlen](evidence/pt11/roles11ak/) · [Nachrechnung](../tests/audit11ak.py) · [Roadmap](ACTIVE_ROADMAP.md)

**Bei der Gruppenzuordnung spart Vorwissen in drei von vier Linien neue Beispiele.** Bei „kleiner“ und „größer“ erreicht keine Linie die Lernschwelle. Die Gelegenheit zum Weiterlernen hat damit einen begrenzten Transfer sichtbar gemacht. Er bleibt abhängig von der Art der Beziehung und vom Messzeitpunkt. Zwei der sechs vorab definierten Kriterien sind erfüllt.

| Ziel | Ausschlaggebender Vergleich | Erfüllt |
|---|---|---|
| Rollen erkennen | +10,29 Prozentpunkte gegenüber symmetrisch, +4,65 gegenüber Rollentausch. Beide müssten mindestens +5 erreichen. | Nein |
| Greiferzustand vorhersagen | 6,76 Fehler aus Film gegenüber 5,95 aus Einzelbildern und 4,26 bei linearer Fortschreibung | Nein |
| Wiederfinden | 38 gegenüber 31 Treffern mit geeignetem Vorschlag und weniger Fremdwahlen. Zweite Kamera 22 gegenüber 19 und 14. Frühere Methode auf den Spuren stärker. | Ja |
| Rückfragen wählen | In allen drei Vergleichen hinter der festen zweiten Kamera | Nein |
| Wachstum und Traum | 1.652 gegenüber 1.674 richtigen Fachantworten. 21 Treffer weniger mit gezielter Traumsuche. | Nein |
| Unterricht einsparen | Erste Schwelle nach Pause und Entzug in 4/12 gegenüber 3/12 gehalten. Geringerer Bedarf in allen drei gemeinsam gehaltenen Fällen. | Ja |

Neue Lernwege blieben privat. Der Weltbildkern wurde nicht verändert. Keine automatische Verdichtung oder Versetzung zu PT12. Die vier Startwerte verwenden dasselbe Material. Die Paarziehungen und Fenster sind abhängig und keine unabhängigen Bestätigungen einer allgemeinen Fähigkeit.

## 1 · Wie viel geht bei der Wahrnehmung verloren?

Foto und Beschleunigung bilden das erste Fachpaar. Beim Wechsel zu Beschleunigung und Drehrate wechselt die gemeinsame Beobachtung von rechts nach links. Je Aufgabe bleiben zwölf von 36 Klassenpaaren vollständig außerhalb des Unterrichts. [Lehrer und Leser](../src/vibeweights/roles11ak.py) trennen Aufgabenerzeugung und Anpassung. Die Zuordnungen sind gesetzte Lehrinhalte. Das Experiment prüft keine spontanen Aussagen über natürliche Zusammenhänge zwischen Bildern und Bewegungen.

| Aufgabe bei 128 Zielbelegen | Gelernt mit Vorwissen | Ohne Startwerte | Symmetrisch | Rollen vertauscht | Ideale Kategorien in Unterricht und Prüfung |
|---|---:|---:|---:|---:|---:|
| Kleiner | 553 | 544 | 571 | 584 | 683 |
| Größer | 583 | 572 | 461 | 501 | 747 |
| Gleiche Gruppe | 807 | 809 | 595 | 715 | 790 |
| Summe aus 3.072 | 1.943 | 1.925 | 1.627 | 1.800 | 2.220 |

Bei der Gruppenzuordnung wählen alle vier Linien im Wachstumsarm nach Lerngewinn ein Produkt gelernter Merkmale. Bei jeder Richtung wählen drei Linien getrennte Gewichte und eine Linie die symmetrische Form. Der Vorteil gegenüber der vertauschten Eingabe beträgt 143 Treffer. Nötig waren mindestens 154. Die beiden Richtungen liegen einzeln sogar hinter einer durchgehenden Nein-Antwort mit 597 bzw. 681 Treffern, weil die Prüfpaare ungleich verteilte Antworten erzeugen. Das begrenzt die Aussage über erlernte Ordnung besonders stark. [Alle Kurven und festen Vergleiche](evidence/pt11/roles11ak/roles.json).

**Nachträgliche Aufteilungskontrolle.** In jedem ursprünglichen Validierungsteil zerfallen die verfügbaren Lehrpaare in zwei unverbundene Gruppen. Die relative Orientierung zweier getrennter Gruppen bleibt bei einem Produkt zweier gelernter Merkmale unbestimmt. Das erklärt, warum selbst ideale Kategorien eine schlechtere Methodenwahl auslösen können. Acht zusätzliche, ausschließlich anhand der angebotenen Paare erzeugte Aufteilungen erhalten den Zusammenhang. Die Gruppenzuordnung mit idealen Eingaben steigt in allen acht auf 1.024/1.024. Mit den realen Modellausgaben bleibt sie in allen acht bei 807. Bei der Rangfolge sind die Ergebnisse uneinheitlich. Die zusätzlichen Aufteilungen ersetzen keine Hauptmessung. [Nachprüfung](evidence/pt11/roles11ak/connect.json).

**Nachträgliche Lehrerkontrolle.** Je Spalte 1.024 Paarziehungen mit derselben Prüfung. Im ersten Vergleich bleiben Methode und Leser eingefroren, nur die Prüfeingaben werden korrigiert. Der zweite ersetzt ausschließlich die Eingaben beim Beziehungsunterricht, einschließlich Methodenwahl. Der dritte wendet die bekannte Lehrerregel auf die beiden wahrscheinlichsten erkannten Klassen an. Er ist keine mathematische Obergrenze für einen Leser, der alle Klassenwahrscheinlichkeiten nutzen darf.

| Aufgabe | Real | Prüfung korrigiert | Unterricht korrigiert | Lehrerregel auf erkannten Klassen |
|---|---:|---:|---:|---:|
| Kleiner | 553 | 556 | 559 | 713 |
| Größer | 583 | 747 | 578 | 705 |
| Gleiche Gruppe | 807 | 897 | 744 | 857 |

Bei genau 462/1.024 Paaren stimmen beide wahrscheinlichsten Klassen. Die Lehrerregel trifft bei der Gruppenzuordnung weitere 395-mal trotz mindestens einer falschen Klasse zu. Bei „kleiner“ helfen ideale Prüfeingaben kaum. Dort lohnt es sich besonders, die gelernte Beziehung selbst zu prüfen. Bei „größer“ kosten die realen Prüfeingaben dagegen 164 Treffer. Die Effekte überlagern sich und lassen sich nicht addieren. [Lehrerkontrolle](evidence/pt11/roles11ak/oracle.json).

## 2 · Was sich am Greifer tatsächlich ändert

Der [Versuch](../scripts/grip11ak.py) schätzt, welche Stellung derselbe Greifer 0,4 Sekunden später einnimmt. Jeweils die ersten 60 % der ersten 35 Aufnahmen liefern 346 Lehrfenster. Zwischen frühen und späten Fenstern bleibt so viel Abstand, dass kein Eingabe- oder Zielbild die Grenze überschreitet. Die übrigen 15 Aufnahmen bleiben vollständig außerhalb des Unterrichts. Die beiden Kameras sind über die Bildnummer mit der Messtabelle verbunden. Gemessen wird der mittlere absolute Fehler in Einheiten des Positionssensors. Kleinere Werte sind besser.

| Abschnitt | Fenster | Film | Einzelzeitpunkt | Bisherige Befehle | Lineare Bewegung | Letzter Messwert |
|---|---:|---:|---:|---:|---:|---:|
| Später in bekannten Aufnahmen | 190 | 8,83 | 7,20 | 8,84 | 3,59 | 1,52 |
| Früh in neuen Aufnahmen | 176 | 6,15 | 5,94 | 4,64 | 5,08 | 3,25 |
| Spät in neuen Aufnahmen | 103 | 7,82 | 5,97 | 7,73 | 2,87 | 1,49 |
| Neue Aufnahmen zusammen | 279 | 6,76 | 5,95 | 5,78 | 4,26 | 2,60 |

Film und Einzelzeitpunkt verwenden beide Ansichten in 32 × 24 Grauwerten. Der Film ergänzt vier zeitliche Differenzen. Die beiden einfachen Fortschreibungen haben direkten Zugang zum aktuellen Sensorwert. Die 279 Zielfenster umfassen nur 35 Öffnungen und 34 Schließungen oberhalb von 8 % der Trainingsspannweite. In den übrigen 210 Fällen bleibt die Änderung klein. Allein bei den 69 deutlichen Änderungen liegt der Film bei 6,75 Fehler, das Einzelbild bei 5,77 und der unveränderte Messwert bei 10,19. Die Richtungsbewertung verwendet den tatsächlichen Ausgangswert als Bezug. Die Vorhersage selbst erhält ihn bei den Bildverfahren nicht.

[Messdaten](evidence/pt11/roles11ak/grip.json). Gleiche Maschine und gleiche Umgebung. Es gibt keine unabhängige Messung, ob der Stein im Greifer blieb oder am Ziel ankam. Für eine Aussage über den manipulierten Gegenstand und den Ortswechsel fehlen diese Belege.

## 3 · Welche Spur gehört noch zum gesuchten Objekt?

Von 135 Unterbrechungen bleiben 72 mit ausreichender Sichtbarkeit an allen drei Zeitpunkten. In 24 dieser 72 Fälle fehlt bereits bei Rückkehr ein geeigneter Vorschlag. Nach fünf bzw. fünfzehn Bildern fehlen 18 bzw. 16. Die ersten beiden Entscheidungen des neuen Verfahrens werden erst nach dem Blick auf Bild +5 festgelegt. Die frühere Methode kann sofort entscheiden.

| Methode | Treffer bei vorhandenem Vorschlag | Fremdwahl dabei | Treffer über alle 72 bei Rückkehr / +5 / +15 | Fremdwahl bei Rückkehr über alle 72 |
|---|---:|---:|---:|---:|
| PT11AJ | 45/48 | 1 | 45 / 49 / 51 | 13 |
| Ein Pfad | 31/48 | 16 | 31 / 33 / 44 | 37 |
| Bis zu acht Pfade | 38/48 | 9 | 38 / 37 / 44 | 31 |

Der Zuwachs gegenüber einem Pfad kostet 15.031 statt 2.750 Verbindungsbewertungen. Die PT11AJ-Auswahl bleibt stärker und enthält sich elfmal bei Rückkehr. [Methodik](TRACK11AK.md) · [Spuren](evidence/pt11/roles11ak/track.json).

Bei einer getrennten [Suche nach zusammengehörenden Episoden](evidence/pt11/roles11ak/view.json) liegt die richtige Fortsetzung in 42 von 77 Fällen unter den vier Kandidaten. In 42 Fällen wird ein zweiter Kamerablick angefordert. Das sind zwei verschiedene Zählungen. Die Treffer steigen von 19 auf 22 durch fünf Korrekturen und zwei Verschlechterungen. Verschiebt man die Zusatzansichten, bleiben 14 Treffer. Damit ist der vorab festgelegte Zweiteiler erfüllt. Ein zweiter Blick auf genau die verdeckten MOT16-Spuren ist damit weiterhin offen.

## 4 · Bezahlt sich eine Rückfrage?

152 von 308 Varianten sind unsicher. Bei jeder Abdeckung beantworten alle Verfahren dieselben Fälle. Der Nutzen ist richtig minus falsch minus Kosten. Eine feste zweite Kamera ist bei jeder Abdeckung am stärksten.

| Antworten | Wahl richtig / falsch | Kosten | Nutzen der Wahl | Nutzen der Kamera | Nutzen der Wahl nach Entzug |
|---|---:|---:|---:|---:|---:|
| 76 | 35 / 41 | 3,36 | −9,36 | +7,92 | −11,74 |
| 114 | 51 / 63 | 5,04 | −17,04 | +8,88 | −26,38 |
| 152 | 65 / 87 | 6,94 | −28,94 | −0,16 | −45,26 |

Bei voller Abdeckung wählt der Schüler 36 direkte Antworten, 39 spätere Fenster, 77 zweite Kameras und keinen Abruf einer anderen Aufnahme. Direkt wären 48 richtig, mit späterem Fenster 55, mit Kamera 82 und mit fremder Aufnahme 27. Die Auswahl wechselt 50 Antworten. Davon werden 26 richtig, neun falsch und 15 bleiben trotz Wechsel falsch. Der Abstand der beiden höchsten Scores steigt 62-mal, darunter 16 Verbesserungen und drei Verschlechterungen. Der Abstand allein belegt keine verlässliche Sicherheit.

Zwei widersprüchliche Kalibrierereignisse samt acht abhängigen Varianten werden gemeinsam entfernt. Die neu berechnete Auswahl ändert eine von vier Kontextentscheidungen und erreicht bei voller Abdeckung noch 55 Treffer. [Auswahl und Kosten](QUESTIONS11AK.md) · [Messdaten](evidence/pt11/roles11ak/ask.json).

## 5 · Was der Traum zur Übernahme vorschlägt

Je Aufgabe und Verfahren sind 48 Anfangsantworten, 48 für die Suche und 48 für die unabhängige Bestätigung verfügbar. Über 96 Aufgaben sind das je Stufe 4.608 Antworten pro Vergleichsarm. Die gezielte Suche ordnet 26.112 hypothetische Trennfälle. Die vorgestellte Antwort darf die Reihenfolge der Rückfragen steuern. Nur gekaufte Antworten dürfen den Wechsel begründen.

| Fälle | Traum | Repräsentativ | Frühere Wege | Offen | Gewinne / Verluste gegenüber repräsentativ |
|---|---:|---:|---:|---:|---:|
| Stabil | 6.506/8.192 | 6.525 | 6.525 | 6.521 | 71 / 90 |
| Revidiert | 3.852/4.096 | 3.854 | 3.854 | 3.856 | 14 / 16 |

Von 23 Traumvorschlägen besteht einer die Bestätigung. Bei repräsentativer Entdeckung besteht keiner von 25. Auch die Auswahl unter alten Wegen kann durch die unterschiedliche Suche abweichen. Eine Rückkehr zum alten Bestand garantiert deshalb keine identischen Treffer. Der [Verdichtungsversuch](SWITCH11AK.md) ersetzt in der Kopie jeweils den letzten zusätzlichen Weg durch einen bereits vorhandenen. Alle 96 Versuche scheitern an der exakten Ausgabegleichheit, alle 96 Kopien werden wiederhergestellt. Das widerlegt diesen Ersatz auf den geprüften Fällen. Eine neu trainierte gemeinsame Darstellung bleibt erforschbar.

## 6 · Fachwechsel, Pause und Entzug

Jede der vier geschützten Linien durchläuft fünf Varianten mit je 256 Fachblöcken, 2.048 Aktualisierungen und 123.632 Beispieldarbietungen einschließlich Wiederholungen. Die ersten vier Varianten besitzen je 50.304 lernbare Parameter in der Wahrnehmungsbank. Die offene Variante besitzt 75.456. Die Testzahlen zählen richtige Benennungen aus je 2.304 über vier Linien. Die letzte Spalte zählt pro Kurs im Mittel die über alle Übungsbeispiele aktivierten Zeilen, keine Laufzeit.

| Aufteilung | Vor Pause | Nach Pause | Nach Entzug | Aktive Zeilenbesuche |
|---|---:|---:|---:|---:|
| Feste Trennung | 1.661 | 1.668 | 1.667 | 3.956.224 |
| Gemeinsam | 1.638 | 1.664 | 1.667 | 11.868.672 |
| Wachstum nach Fehler | 1.660 | 1.674 | 1.674 | 3.498.752 |
| Wachstum nach Gewinn | 1.647 | 1.652 | 1.652 | 3.179.264 |
| Offene Reserve | 1.635 | 1.647 | 1.656 | 4.404.992 |

Der Fehler verteilt in allen Linien sämtliche zusätzlichen Zeilen an die Drehrate. Die Zuteilung nach Gewinn variiert zwischen den Linien. Sie spart aktive Rechenwege, erreicht aber weniger richtige Antworten. In der Pause lernt der Schüler nur Foto und Drehrate weiter. In den getrennten Varianten kann sich der Beschleunigungszweig in dieser Zeit konstruktionsbedingt nicht ändern. Der Beziehungsleser ist eingefroren und der Drehratenzweig bleibt in Bewegung.

**Erste Lernschwelle.** Bei 8, 16, 32, 64 oder 128 neuen Paarbelegen werden erstmals mindestens 192 von 256 Prüfziehungen richtig beantwortet. Erst danach wird rückblickend geprüft, ob derselbe Leser nach der Pause sowie ein neu aufgebauter Leser nach dem Entzug von 13 zusammengehörenden Fenstern beim gleichen Budget die Schwelle halten. Für die beiden Rangaufgaben erreicht kein Leser im primären Vergleich die Schwelle. Es bleiben die folgenden Gruppenzuordnungen. Die drei Trefferzahlen beziehen sich jeweils auf die erste Schwelle, nach Pause und nach Entzug.

| Linie | Belege mit Vorwissen | Treffer | Belege ohne Startwerte | Treffer |
|---|---:|---|---:|---|
| 16521 | 8 | 202 / 198 / 201 | 16 | 198 / 202 / 217 |
| 16522 | 16 | 224 / 221 / 221 | 32 | 222 / 221 / 221 |
| 17521 | 8 | 201 / 199 / 201 | 8 | 200 / 197 / 174 |
| 17522 | 8 | 194 / 202 / 203 | 64 | 207 / 209 / 207 |

Beide Vergleiche nutzen die Methodenwahl aus 128 Quellbelegen je Aufgabe. Die übertragene Variante nutzt zusätzlich Startwerte daraus. In den drei gemeinsam gehaltenen Fällen genügen 32 statt 112 Zielbelege. Der Vorunterricht ist also eine Investition. Eine Ersparnis des gesamten Unterrichts gegenüber einem Schüler ohne jeden Vorunterricht ist damit nicht bewiesen.

**Strengere Nachprüfung.** Die Linie 17521 sinkt trotz gutem Start mit Vorwissen bei 32 Belegen auf 175 und endet bei 178 Treffern. Die Linie 17522 fällt bei 16 Belegen auf 168, erholt sich aber bei 64. Fordert man nachträglich ab einem Budget mindestens 192 Treffer in allen drei Phasen auch bei jedem größeren Budget, bleiben in beiden Varianten drei von zwölf Erfolgen. Die benötigten Zahlen liegen dann bei 8 gegenüber 16, 16 gegenüber 32 und 64 gegenüber 64. Dieses strengere Kriterium ist ein Vorschlag für die nächste Runde.

**Sicherung.** Alle 20 Kursvergleiche reproduzieren ihre Bank einschließlich Optimierer und Zuordnung nach Speichern und Wiedereinlesen. Nach dem Entzug stimmen sie vor und nach der Pause exakt mit einer getrennt bereinigten Wiederholung überein. Vier Kurslinien und acht weitere Traumlinien wurden gegen archivierte Vorläufer geprüft. Je Linie 1.024 Kernprüfungen, 256 private Prüfungen und 8.704 Textwerte. Die Prüfungen der seltenen und abhängigen Wege blieben unverändert. Diese Gleichheit gilt für den geprüften Bestand. [Zusammenfassung](evidence/pt11/roles11ak/summary.json).

**Konsequenz für PT11AL.** Neue Beispiele gezielt dort suchen, wo sich mehrere Erklärungen noch nicht unterscheiden lassen. Dann prüfen, ob der Vorteil bei weiterer Übung, im nächsten Fach und nach einem Widerspruch bestehen bleibt. Den früheren Tracker und die feste zweite Kamera als starke Vergleiche beibehalten.
