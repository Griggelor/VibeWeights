# PT11AB · Wie der Schüler fehlende Erfahrungen erfragt

22. Dezember 2026 · [Ausgang PT11AA](PT11AA_RESULTS.md) · [Plan vor den Hauptmessungen](PT11AB_PLAN.md) · [Journal](DEVELOPMENT_LOG.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Der Schüler kann gelernte Änderungen auf andere Fähigkeiten übertragen.** Im gemeinsamen Kurs wählt er aus eigenen Prognosen vier Beispiele, lässt sie bestätigen und löst damit 5.357 zusätzliche Fälle gegenüber vier Zufallsfragen. Danach kann er in einem gesonderten Versuch frühere Änderungen probeweise mit anderen Ausgängen verbinden. Bei vier nie unterrichteten Kombinationen steigt die Trefferquote nach zwölf Antworten von 72,69 auf 93,65 Prozent. Bei einer ganz neuen Bereichsregel bleibt sie nahe 50 Prozent.

Diese Unterscheidung ist für den nächsten Unterricht entscheidend. Wo eine brauchbare Erklärung vorhanden ist, können Fragen sie erkennbar machen. Wo die Darstellung fehlt, braucht es weitere Lernmöglichkeiten. Und zu viele plausible Erklärungen können den Abruf einer vertrauten Lösung stören. **Alle Versuche bleiben privat.** Weder Verdichtung noch Übernahme in den Weltbildkern oder Versetzung zu PT12 sind freigegeben.

## Aufbau und Aussagekraft

[Herkunft](evidence/pt11/lineage11ab.json) · [Aufbau](../scripts/lineage11ab.py) · [Sechs Arbeitsaufträge](https://github.com/Griggelor/VibeWeights/blob/de7f53dba45bda3b70fc51cbde4dea93bb5cfa31/docs/ACTIVE_ROADMAP.md)

16 rekonstruierte Linien aus PT11AA (11521–11536) und 16 neue Linien (12521–12536 mit Wurzeln 12101–12116). Eine Linie bezeichnet einen eigenen Aufbau mit eigener Vorgeschichte. Vergleiche innerhalb derselben Linie sind gepaart. Für einen wiederholten Vorteil fordern wir je Gruppe eine positive Summe und mindestens neun strikte Siege unter 16 Linien. Die JSON-Dateien enthalten je Vergleich Differenz, Siege, Gleichstände und Ergebnis dieser Regel. Die vielen Fälle derselben Linie sind voneinander abhängig. Beide Gruppen nutzen dieselben Aufgabengeneratoren.

Der gemeinsame Kurs, seine Verdichtung und die spätere Kombinationsprüfung verwenden nachweislich denselben privaten Bestand. Die Prüfungen zu konkurrierenden Wortbedeutungen, lokalen Ausnahmen und irreführenden Antworten isolieren einzelne Mechanismen. Ihre Werte lassen sich dem Schüler im Kurs noch nicht als Gesamtfähigkeit zuschreiben. Die beiden Zusatzpläne entstanden nach ersten Beobachtungen und gelten als explorativ.

## 1 · Sprache, Fragen und Anwendung im selben Kurs

[Kurs](../scripts/trial_joint11ab.py) · [Sprachgewichte und Fragen](../src/vibeweights/lesson11ab.py) · [Daten](evidence/pt11/joint11ab.json)

Jede Linie durchläuft 144 Lektionen. Zuerst wechseln sich zwei alte Aufgaben achtmal ab. Es folgen zehn neue Wirkungen je einmal und 118 weitere Lektionen mit ungleicher Häufigkeit in zufälliger Reihenfolge. Zum Schluss kehren die alten Aufgaben achtmal in umgekehrter Reihenfolge zurück. Zwischen den letzten und nächsten Vorkommen liegen 128 bzw. 130 andere Lektionen.

Vier Orte und sechs Verben ergeben 24 Paare. Je zwei zufällig zugewiesene Paare beschreiben dieselbe Wirkung. „Garten. Bitte wende.“ und „Bitte wende. Ort: Garten.“ wechseln sich ab. Bei der Rückkehr erscheint eine dritte Form wie „Für Garten gilt: wende.“ Die Vorverarbeitung entfernt feste Füllwörter und sortiert die zwei Inhaltswörter. Das prüft Kontext und Mehrdeutigkeit in einer kleinen kontrollierten Sprache. Die Wortstellung ist damit schon normalisiert.

Für jeden verfügbaren Weg schätzt ein logistisches Modell den Fehler aus Gewichten für die zwei Wörter und das Paar. Die Zahl der Ausgänge wächst mit dem Bestand. Aus einer Antwort kann der Schüler alle Prognosen mit der beobachteten Wirkung abgleichen. Er erhält keinen Namen der richtigen Methode. Nach der Wahl aktualisieren 24 bestätigte Fälle die Fehlerschätzung, danach erneut die vier beantworteten Fragen. Lernraten für Einzelwörter und Paar sind 0,4 und 2,4.

Der Schüler sucht zweimal zwei unbenutzte Fälle unter 64 frischen Angeboten. Er bevorzugt die größte Varianz der Prognosen und gewichtet Wege mit dem Exponentialwert der negativen zehnfachen Kosten. Die Sprachprognose zählt wie zwei Beobachtungen. Hinzu kommen die quadratischen Fehler auf allen bisherigen Antworten dieser Lektion. Das Ergebnis bestimmt die nächste Frage und am Ende den gewählten Weg. Die privaten Prognosen erzeugen keine eigenen Wahrheitsbelege.

| Kurs | Vorher | Neu | Transfer | Bestwahl | Rückkehr | Bestätigt | Später | Bytes |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| dream | 128.508 | 134.640 | 134.103 | 4.076 | 1.976 | 101.002 | 101.820 | 477.356 |
| random | 125.564 | 129.283 | 128.120 | 3.447 | 1.944 | 96.890 | 100.206 | 480.490 |
| repeat | 123.997 | 125.819 | 123.610 | 3.120 | 1.948 | 94.388 | 97.619 | 463.425 |
| awake | 129.506 | 134.112 | 133.589 | 4.008 | 1.976 | 100.439 | 102.466 | 350.961 |
| silent | 101.208 | 126.466 | 124.534 | 3.141 | 1.869 | 94.928 | 75.251 | 478.748 |
| swapped | 93.272 | 119.695 | 115.951 | 2.556 | 1.822 | 89.595 | 69.539 | 479.660 |
| single_cut | 120.593 | 125.580 | 122.837 | 3.611 | 1.976 | 94.252 | 95.120 | 502.378 |

- **Vorher, Neu, Transfer** zählen je 147.456 Zielentscheidungen. Vorher bedeutet vor den vier Fragen, nach einem eventuell vorgesehenen Wachstumsschritt. Neu misst 32 frische Fälle pro Lektion. Transfer verwendet dieselben Fälle mit Verschiebung ausgewählter Koordinaten um ±15 und Skalierung der drei zusätzlichen Messgrößen um 1,8. Der Lehrer berechnet die Ziele erneut.
- **Bestwahl** zählt unter 4.608 Lektionen auch Gleichstände mit der nachträglich besten Treffermenge. Dieses unerreichbare Vorwissen ergäbe 137.043 Treffer. **Rückkehr** umfasst die ersten beiden Lektionen nach der Pause mit 2.048 Fällen.
- **Bestätigt und Später** zählen je 110.592 Wirkungen auf denselben 24 Fällen pro Lektion. Zuerst gilt die aktuelle Wahl vor dem Lernen dieser Fälle. Am Ende entscheidet der letzte Sprachstand ohne Fragen unter den damals verfügbaren Wegen. Das ist ein Abruf bekannter Anwendungen, kein separater Speicher für wortgetreue Fakten. **Bytes** summieren serialisierte Sprachgewichte und Übungsprotokolle der 32 Linien.
- `dream` verwendet gezielte Fragen, `random` vier zufällige, `repeat` dieselben vier vertrauten Eingaben mit aktuellen Antworten. `awake` lässt nur den zweiten Lernschritt auf den vier Antworten aus. `silent` und `swapped` blenden zur Wahl die Beschreibung aus bzw. vertauschen sie. Rückmeldungen zum Lernen bleiben korrekt beschriftet. `single_cut` beschränkt die Bereichssuche auf eine Grenze.

Mit gezielten Fragen gelingen 91,31 Prozent der neuen und 90,94 Prozent der veränderten Fälle. Gegen Zufall gewinnen 16 und 15 Linien bei neuen Fällen (+2.848 und +2.509) und jeweils 16 beim Transfer (+3.232 und +2.751). Gegen die vertrauten Fragen kommen 8.821 neue Treffer hinzu. Ohne Sprachhinweis fehlen 8.174. Da Sprache auch die Fragen verändert, gibt es eine weitere Kontrolle mit exakt denselben vier Antworten. Die bloße Wahl nach quadratischem Fehler erreicht 132.500 Treffer. Der zusätzliche Sprachhinweis gewinnt 2.140 in 16 und 15 Linien.

**Wiederholung hat gemischte Folgen.** Das erneute Lernen auf ausgewählten Antworten gewinnt gegenüber `awake` 528 neue Fälle und 514 Transfers, verliert aber 998 Treffer vor dem Fragen und 646 beim späteren Abruf. Bei der ersten Rückkehr sind beide gleichauf. Aus der besseren Leistung mit Fragen folgt keine durchgehend bessere Erinnerung.

## 2 · Wachstum und mehrstufige Beziehungen

[Erweiterungen](../src/vibeweights/development11ab.py) · [Bisherige Verbindungen](../src/vibeweights/composition11aa.py) · [Lernverfahren](../src/vibeweights/novel11z.py)

Die zwei eingefrorenen Ausgänge des binären PT11W-Netzes liefern den Anfang. Die sieben Grundwerte beschreiben Quelle, Schwelle, Ausgangswert, Richtung, Schrittweite, Grenze und Ziel. Bei aktiver Quelle wird ein Schritt ausgeführt. Gemessen wird das Erreichen des Ziels. Die Grundvarianten begrenzen nach unten (`floor`), spiegeln oberhalb der Grenze (`mirror`), kehren die Richtung um (`reverse`), setzen das Ziel auf 14 (`anchor`), erhöhen die untere Grenze um fünf (`raised`) oder verdoppeln den Schritt (`double`).

Drei unabhängige normalverteilte Messwerte c, a und b ergänzen die Eingabe. Bei `match` muss das Ergebnis von `reverse` mit a > b übereinstimmen, bei `agree` mit dem von `anchor`. Bei `window` zählt die Übereinstimmung von `mirror` mit |a| < 0,7, bei `sensor` die von `reverse` mit −0,9 < c < 0,45. `chain` kehrt das Ergebnis von `window` für c > 0,2 um. `local` kehrt `double` für 0,35 < c < 1,15 um. Nur der Lehrer kennt diese Zuordnungen.

17 Zeitpunkte pro Linie stehen fest, ab null die Lektionen 8–17 und 30–126 im Abstand 16. Wachstum hängt in diesem Versuch von eigenen Unterrichtsbeispielen ab. Der Schüler entscheidet über die Aufnahme, der Versuchsplan bestimmt Zeitpunkt und Angebot. Die Fragen steuern hier die Wahl und das Sprachlernen. So können mehrere Fragestrategien denselben wachsenden Bestand nutzen.

- Je 192 Lernfälle und 64 getrennte Kontrollfälle. Je Zeitpunkt 29 Angebote. Zwölf Einzel- und zwölf Paarverbindungen aus den anfänglich 102 Signalen und späteren Ergänzungen werden über Zusammenhänge mit den Lernzielen vorausgewählt und logistisch trainiert.
- Ein Netz mit zwölf versteckten Einheiten erhält Rohdaten und verfügbare Signale in zufälliger Reihenfolge. Zur Wahl stehen der Stand bei 48 und die Fortsetzung bis 192 Schritte sowie ein eigener Experte mit 192 Schritten allein auf Rohdaten.
- Für jeden bisherigen Ausgang und jede neue Messgröße durchsucht der Schüler sortierte Werte mit kumulierten Fehlersummen. Mindestens vier Beispiele müssen innerhalb und vier außerhalb liegen. Er sucht Grenzen und Richtung einer örtlichen Umkehr. Daraus entstehen eine direkte Änderung (`patch`) und ein logistisches Modell aus Prognose, Bereich, Produkt und Konstante (`feature`). In der Kontrolle muss ein Ende offen sein.
- Aufnahme nur bei einer Verbesserung des mittleren quadratischen Fehlers um mehr als 0,005 gegenüber dem besten bisherigen Weg auf den Kontrollfällen. Alle früheren Wege bleiben auswählbar. Unterrichtskosten je Variante und Linie einschließlich Fragen und Bestätigungen sind 17 × 256 + 144 × 28 = 8.384 Antworten. Gleiche Zahl bewerteter Angebote, aber die Suche über zwei Grenzen kostet zusätzliche Rechenzeit.

| Suche | Angebot | Neu | Transfer | Beste Anpassung | Aufnahmen |
|:--|--:|--:|--:|--:|--:|
| open | short | 13.624 | 13.159 | 22 | 15 |
| open | long | 13.912 | 13.527 | 177 | 154 |
| open | expert | 12.035 | 11.683 | 8 | 6 |
| open | single | 13.941 | 13.437 | 20 | 15 |
| open | pair | 14.075 | 13.698 | 112 | 93 |
| open | patch | 14.888 | 14.591 | 182 | 139 |
| open | feature | 15.163 | 14.721 | 23 | 5 |
| single_cut | short | 13.209 | 12.727 | 24 | 18 |
| single_cut | long | 13.534 | 13.092 | 164 | 146 |
| single_cut | expert | 12.035 | 11.683 | 9 | 6 |
| single_cut | single | 13.657 | 13.103 | 22 | 19 |
| single_cut | pair | 13.805 | 13.322 | 136 | 120 |
| single_cut | patch | 14.038 | 12.727 | 74 | 62 |
| single_cut | feature | 14.128 | 13.208 | 115 | 93 |

Die ersten beiden Messspalten zeigen je 17.408 Fälle für den auf Kontrolldaten besten Vertreter der jeweiligen Familie, auch wenn dieser keinen Platz erhält. „Beste Anpassung“ zählt die Gesamtsiege unter allen neuen Angeboten. Von 15.776 Angeboten je Variante werden 427 bzw. 464 aufgenommen. Im offenen Verfahren besitzen 115 Aufnahmen zwei endliche Grenzen. Unter der gezielten Wahl kommen private Ergänzungen 266-mal unmittelbar und 3.664-mal in späteren Lektionen zum Einsatz.

| Wirkung | Fälle je Prüfung | Offen | Transfer | Eine Grenze | Transfer |
|:--|--:|--:|--:|--:|--:|
| floor | 8.192 | 7.927 | 7.923 | 7.926 | 7.928 |
| mirror | 8.192 | 7.936 | 7.936 | 7.936 | 7.936 |
| reverse | 19.456 | 18.229 | 17.951 | 18.196 | 17.937 |
| anchor | 17.408 | 15.726 | 16.587 | 15.719 | 16.476 |
| raised | 15.360 | 14.476 | 14.319 | 14.501 | 14.346 |
| double | 9.216 | 8.428 | 8.243 | 8.448 | 8.256 |
| match | 14.336 | 12.332 | 12.300 | 12.217 | 12.192 |
| agree | 12.288 | 9.736 | 9.279 | 9.666 | 9.257 |
| window | 11.264 | 10.700 | 10.719 | 8.051 | 7.315 |
| sensor | 11.264 | 10.272 | 10.115 | 8.379 | 7.583 |
| chain | 11.264 | 10.546 | 10.494 | 7.636 | 6.992 |
| local | 9.216 | 8.332 | 8.237 | 6.905 | 6.619 |

Gegenüber einer Grenze gewinnt die offene Suche in allen 32 Linien insgesamt 9.060 neue und 11.266 veränderte Fälle. Davon entfallen 8.879 und 11.056 auf die letzten vier Wirkungen. Bei einzelnen einfachen Aufgaben gibt es kleine Rückgänge. **Bei der ersten Kettenaufgabe in Lektion 16 verwenden alle 32 Linien direkt den in Lektion 14 aufgenommenen Weg.** Der [Zusatzplan](PT11AB_TRANSFER.md) erwähnt zunächst 27 Verweise auf Index 8. Die übrigen fünf verweisen auf Index 7. Die Zuordnung über die tatsächliche Aufnahmereihenfolge ergibt jedes Mal `window`. Der Kurs enthielt Unterricht für beide Stufen. Das motiviert die nächste Prüfung.

## 3 · Übertragung auf ungeübte Kombinationen

[Zusatzplan](PT11AB_TRANSFER.md) · [Vorschläge](../src/vibeweights/temporary11ab.py) · [Versuch](../scripts/trial_transfer11ab.py) · [Daten](evidence/pt11/transfer11ab.json)

Nach Kursende erhält jede gelernte Bereichsänderung probeweise jeden anderen bereits vorhandenen Ausgang als Eingang. Ein einziger Durchgang, höchstens 106 Möglichkeiten einschließlich Bestand in diesen Linien. Der Versuchsleiter gibt die Operation vor. Der Schüler wählt ohne Sprachhinweis oder Gewichtsänderung aus Prognosen und bestätigten Antworten. Zwei bzw. sechs Fragerunden mit je zwei Beispielen aus 96 Angeboten. Dieselben 64 getrennten Anwendungen nach vier und zwölf Antworten, je Tabellenzeile also 2.048 je Spalte. Kein Rückfluss der Zwischenprüfung.

| Ziel | Neu 4 | Alt | Versetzt | Zufall | Neu 12 | Alt | Versetzt | Zufall |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| floor/window | 1.832 | 1.260 | 1.268 | 1.538 | 1.963 | 1.432 | 1.240 | 1.906 |
| reverse/window | 1.542 | 1.369 | 1.261 | 1.525 | 1.900 | 1.491 | 1.448 | 1.792 |
| mirror/sensor | 1.573 | 1.287 | 1.203 | 1.500 | 1.955 | 1.539 | 1.401 | 1.915 |
| double/sensor | 1.621 | 1.331 | 1.152 | 1.450 | 1.854 | 1.493 | 1.490 | 1.774 |
| floor/other | 1.021 | 1.024 | 987 | 1.018 | 1.015 | 1.028 | 1.019 | 1.030 |
| floor/plain | 1.818 | 1.956 | 1.730 | 1.726 | 1.970 | 1.977 | 1.971 | 1.881 |
| mirror/plain | 1.849 | 1.916 | 1.887 | 1.753 | 1.984 | 1.984 | 1.973 | 1.937 |

„Neu“ erlaubt vorübergehende Verbindungen, „Alt“ nur den Bestand. „Versetzt“ bietet gleich viele Möglichkeiten mit zufällig um 0,7 bis 1,4 in beide Richtungen verschobenen Grenzen. „Zufall“ behält die gelernten Grenzen und fragt zufällig.

- Bei den vier ungeübten Paarungen erreicht der Schüler nach vier Antworten 6.568 von 8.192 gegenüber 5.247, 4.884 und 6.013. Nach zwölf Antworten sind es 7.672 gegenüber 5.955, 5.579 und 7.387. Der Vorteil gegenüber dem Bestand beträgt dann +843 und +874 in jeweils 16 Linien. Auch gegenüber Zufallsfragen ist er wiederholt, mit elf und zwölf Siegen sowie vier und drei Gleichständen.
- In 108 von 128 Fällen nach vier Antworten und 127 nach zwölf wählt der Schüler einen temporären Vorschlag. Das zeigt Übertragung einer geübten Änderung auf eine neue Quelle mit Hilfe von Beispielen. Das eigenständige Erfinden einer neuen Operation wurde nicht geprüft.
- Bei einer fremden Bedingung −0,35 < b < 1,2 für `floor` bleiben 1.015 von 2.048 nach zwölf Antworten. Bei unveränderten Aufgaben sinkt die Summe nach vier Antworten von 3.872 auf 3.667 und nach zwölf von 3.961 auf 3.954. Das sind Nettodifferenzen. Die unveränderten Gewichte allein sichern den Abruf nicht.

## 4 · Können widersprüchliche Erklärungen eine Lücke aufdecken?

[Versuch](../scripts/trial_compete11ab.py) · [Auswahl](../src/vibeweights/compete11ab.py) · [Daten](evidence/pt11/compete11ab.json)

Zwei getrennte Gruppen enthalten zusammen acht beobachtete Wort-Ort-Paare mit je 128 Wirkungen. Unter den übrigen acht stehen vier zum Fragen zur Verfügung, vier bleiben in allen Varianten verdeckt. Vier getrennt trainierte Modelle mit gemeinsamen Wortgewichten haben jeweils ein Gegenstück mit gespiegelten Vorzeichen in einer Gruppe. Alle acht liegen innerhalb von 0,02 mittlerem negativem Logarithmus der Wahrscheinlichkeit zum besten Modell. Diese Alternativen wurden gezielt konstruiert.

Pro Frage kommen 128 Wirkungen hinzu. Die bisherige Erklärung und die erneute Auswahl unter allen acht werden mit einem neuen Training über 384 Schritte verglichen. Zwei gespiegelte Starts je Linie ergeben 64 Entscheidungen und 256 verdeckte Paare pro Zeile. „Wechsel“ zählt den Wechsel der Erklärung.

| Bedeutung | Frage | Bisher | Neu gewählt | Wechsel | Neu trainiert |
|:--|--:|--:|--:|--:|--:|
| structured | dream | 128 | 256 | 32 | 196 |
| structured | soft | 128 | 256 | 32 | 200 |
| structured | bridge | 128 | 256 | 32 | 201 |
| structured | random | 128 | 256 | 32 | 198 |
| structured | repeat | 128 | 128 | 2 | 128 |
| random | dream | 128 | 122 | 38 | 132 |
| random | soft | 128 | 152 | 35 | 130 |
| random | bridge | 128 | 146 | 40 | 126 |
| random | random | 128 | 150 | 37 | 124 |
| random | repeat | 128 | 128 | 14 | 128 |

Bei der binären Uneinigkeit (`dream`) teilen sich jedes Mal alle vier Vorschläge den ersten Platz. Die Varianz der Wahrscheinlichkeiten (`soft`) findet jeweils ein eindeutiges Maximum. Auch die frühere Verbindung zweier Gruppen (`bridge`) und eine zufällige neue Frage liefern bei strukturierter Bedeutung mit erneuter Auswahl alle 256 richtigen Zuordnungen. Alle vier Frageangebote verbinden die beiden Gruppen. **Hier ist kein Vorteil gezielter Auswahl belegt.** Eine Wiederholung lässt die Mehrdeutigkeit bestehen. Bei willkürlicher Zuordnung schwanken die Resultate um die Hälfte. Die Zahl der Antworten ist gleich, der Aufwand für vorgehaltene Erklärungen und erneutes Training verschieden.

## 5 · Einzelwissen, geteilte Bedeutung und spätere Korrektur

[Versuch](../scripts/trial_scope11ab.py) · [Lernverfahren](../src/vibeweights/scope11ab.py) · [Daten](evidence/pt11/scope11ab.json)

Ein gesonderter Schüler erhält zwei simulierte Vorhersagen, die sich mit Wahrscheinlichkeit 0,75 unterscheiden, und die wahre Wirkung. Sechs Orte und sechs Verben, drei Phasen zu 720 Antworten. Pro Phase werden sechs Paare ausgelassen. In den ersten drei Zeilen gilt XOR bzw. ODER mit einer Ausnahme pro Zeile, die letzten drei Zeilen sind willkürlich. Die Kontrolle ist vollständig willkürlich. Nach Phase eins ändern sich sechs Zuordnungen. Die Prüfungen verwenden eine weitere Satzform.

Die gemeinsame Darstellung lernt das Produkt zweier Wortgewichte, die örtliche einen Wert pro Paar. Die Mischung gewichtet beide nach ihren bisherigen Verlusten mit Faktor 0,94 für frühere Erfahrung und einem anfänglichen Vorteil für Übertragung. Bei weniger als 0,1 Abstand zu 0,5 bleibt die Antwort offen. Jede Dreiergruppe zählt richtige, falsche und offene Entscheidungen. „Neu“ erfasst noch nie beobachtete Paare, „Geändert“ die sechs geänderten Paare in Phase zwei und drei.

| Welt | Wahl | Richtig | Falsch | Offen | Neu richtig | Falsch | Offen | Geändert richtig | Falsch | Offen |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| xor_mixed | shared | 2.287 | 610 | 559 | 107 | 78 | 48 | 223 | 101 | 60 |
| xor_mixed | local | 3.204 | 19 | 233 | 0 | 0 | 233 | 361 | 19 | 4 |
| xor_mixed | adaptive | 3.280 | 104 | 72 | 101 | 76 | 56 | 358 | 22 | 4 |
| or_mixed | shared | 2.249 | 602 | 605 | 110 | 81 | 41 | 241 | 75 | 68 |
| or_mixed | local | 3.184 | 40 | 232 | 0 | 0 | 232 | 339 | 40 | 5 |
| or_mixed | adaptive | 3.239 | 129 | 88 | 98 | 77 | 57 | 337 | 37 | 10 |
| random | shared | 2.238 | 606 | 612 | 92 | 95 | 40 | 224 | 89 | 71 |
| random | local | 3.210 | 19 | 227 | 0 | 0 | 227 | 359 | 19 | 6 |
| random | adaptive | 3.269 | 111 | 76 | 87 | 85 | 55 | 361 | 17 | 6 |

Im XOR-Gemisch bringt die Mischung gegenüber Einzelwissen 76 zusätzliche richtige und 85 zusätzliche falsche Entscheidungen. Für die drei Ausnahmen erreicht sie 271 richtige und zehn falsche gegenüber 271 richtigen und einer falschen bei rein örtlicher Wahl. Auch in der Zufallskontrolle beantwortet sie mehr, darunter bei neuen Paaren 87 richtig und 85 falsch. Die Entscheidung über die Gültigkeit einer Regel braucht eine eigene Prüfung. Weniger Enthaltungen können sonst einen unzuverlässigen Transfer verdecken.

## 6 · Rückkehr nach langer Pause

[Zwei Fragen](../scripts/trial_switch11ab.py) · [Erste Messung](evidence/pt11/switch11ab.json) · [Zusatzplan](PT11AB_RESOLVE.md) · [Dritte Frage](../scripts/trial_resolve11ab.py) · [Zweite Messung](evidence/pt11/resolve11ab.json)

16 Situationen je Linie mit zwei eingefrorenen Ausgängen. 32 frühere Fälle bestimmen die vertraute Wahl. Während der Pause aktualisieren 128 einzelne Lehrerantworten vier andere Kontexte. Der alte Kontext bleibt separat erhalten. Erst eine frische Frage mit maximaler Prognosedifferenz, bei Widerspruch danach ein anderer, vertrauter Fall, sonst ein zweiter frischer. Die erste Ziffer steht für eine echte Änderung, die zweite für eine umgekehrte erste Antwort. Je 512 Wahlen und 32.768 Anwendungen pro Zeile. „Fehler“ bezeichnet die Wahl mit dem geringsten quadratischen Prognosefehler.

| Änderung und Störung | Kontext | Fehler | Bestätigt | Anwendung Kontext | Nach Fehler | Bestätigt |
|:--|--:|--:|--:|--:|--:|--:|
| 00 | 512 | 511 | 512 | 31.724 | 31.713 | 31.724 |
| 01 | 512 | 257 | 511 | 31.724 | 28.178 | 31.707 |
| 10 | 0 | 512 | 512 | 24.512 | 31.683 | 31.683 |
| 11 | 0 | 167 | 0 | 24.512 | 26.777 | 24.512 |

Zwei übereinstimmende Belege vor einem Wechsel schützen bei stabiler Aufgabe mit Störung 511 von 512 Entscheidungen. Bei echter Änderung mit Störung verpasst der Schüler so sämtliche Wechsel. Deshalb wurde nach der ersten Messung eine Zusatzprüfung geplant.

Bei Uneinigkeit oder unklarer Stimme wählt der Schüler einen weiteren frischen Fall mit größter Prognosedifferenz. Die Mehrheit entscheidet, bei Gleichstand gilt die vertraute Wahl. Die Störung betrifft vorab die erste, zweite, dritte oder keine Antwort. „Störungen“ zählt nur tatsächlich gestellte betroffene Fragen. Die Zufallskontrolle wählt die dritte Frage zufällig bei identischem Bedarf. Der Fehlervergleich erhält genau dieselben Antworten wie die gezielte Wahl.

| Situation | Gezielt | Zufällig | Immer drei | Fehler | Drittfragen | Störungen | Anwendung | Nach Fehler |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| stable/none | 512 | 510 | 512 | 512 | 6 | 0 | 31.724 | 31.724 |
| stable/first | 506 | 377 | 506 | 506 | 510 | 512 | 31.634 | 31.634 |
| stable/second | 507 | 375 | 507 | 508 | 506 | 512 | 31.662 | 31.675 |
| stable/third | 506 | 509 | 506 | 506 | 6 | 6 | 31.643 | 31.643 |
| changed/none | 512 | 512 | 512 | 512 | 0 | 0 | 31.683 | 31.683 |
| changed/first | 505 | 229 | 505 | 504 | 511 | 512 | 31.594 | 31.579 |
| changed/second | 511 | 247 | 511 | 511 | 512 | 512 | 31.669 | 31.669 |
| changed/third | 512 | 512 | 512 | 512 | 0 | 0 | 31.683 | 31.683 |

Über die acht konstruierten Situationen entscheidet die gezielte Variante 4.071 von 4.096 Mal richtig, mit 17 unnötigen und acht verpassten Wechseln. Sie benötigt 10.243 statt 12.288 Antworten für dasselbe Gesamtergebnis wie drei feste Fragen. Die zufällige dritte Frage erreicht 3.271 richtige Wahlen. Nach Prognosefehler sind es ebenfalls 4.071 mit 16 unnötigen und neun verpassten Wechseln. Die Anwendungen liegen bei 253.292 gegenüber 253.290. Entscheidend ist hier der Informationsgehalt der Fragen. Die Verteilung der Störungen ist ein Belastungstest, keine angenommene Häufigkeit im Unterricht.

## 7 · Verdichtung mit Rückkehr zum vollständigen Bestand

[Versuch](../scripts/trial_pack11ab.py) · [Speicherverfahren](../src/vibeweights/pack11ab.py) · [Daten](evidence/pt11/pack11ab.json)

Nach dem Kurs werden nur die Eingangsmatrizen privater neuronaler Ergänzungen mit vier oder acht Bit und einem Skalenwert je Spalte gespeichert. Der letzte Sprachstand wählt zu jeder der 24 Beschreibungen einen Weg. Pro Beschreibung acht Fälle aus 64 Angeboten mit besonders stark geänderten Prognosen oder acht zufällige Fälle. Dazu acht getrennte Bestätigungen, insgesamt 384 Antworten pro Linie und Verfahren. Der Schüler wählt für die Linie die kleinste Variante, die bei beiden Prüfungen keinen bisherigen Erfolg verliert. Danach folgen 49.152 verdeckte Anwendungen. Verluste und Gewinne werden fallweise gegenüber dem Original gezählt.

| Freigabe | 4 Bit | 8 Bit | Original | Bytes | Treffer | Verlust | Gewinn |
|:--|--:|--:|--:|--:|--:|--:|--:|
| full | 0 | 0 | 32 | 2.411.536 | 45.551 | 0 | 0 |
| 4bit | 32 | 0 | 0 | 651.116 | 45.568 | 120 | 137 |
| 8bit | 0 | 32 | 0 | 769.784 | 45.551 | 6 | 6 |
| random | 13 | 18 | 1 | 770.010 | 45.553 | 51 | 53 |
| sensitive | 0 | 31 | 1 | 817.608 | 45.550 | 6 | 5 |

Empfindliche Gegenproben reduzieren die Verluste gegenüber Zufallsproben von 51 auf sechs. Die 8-Bit-Variante allein verliert ebenfalls sechs. Gewinne an anderen Stellen gleichen diese für den Schutz früherer Fähigkeiten nicht aus. **Keine dauerhafte Ersetzung.** Das vollständige Archiv bleibt erhalten und lässt sich mit identischen Prognosen wiederherstellen.

Die 66,10 Prozent Ersparnis betreffen die kalkulierten binären Parameter und Verweise der privaten Ergänzungen einschließlich Skalen und Verwaltungsfeldern. Dazu kommen unveränderte 477.356 Bytes für den serialisierten Sprachstand mit Übung sowie das Originalarchiv, die Eltern und weitere Zustände. Die Hexdarstellung im Versuchsformat ist größer. Zur Auswertung werden die Matrizen entpackt. Weder eine entsprechende RAM-Ersparnis noch eine schnellere Ausführung oder eine Verschmelzung der Experten ist damit gezeigt.

## Nachvollziehbarkeit und Kosten

[Prüfprogramm](../tests/audit11ab.py) · [Messprotokoll](evidence/pt11/timing11ab.json) · [GitHub Actions](https://github.com/Griggelor/VibeWeights/actions/runs/51080137366)

- Alle sieben Versuche prüfen pro Linie die Herkunft, 1.024 Kernentscheidungen und 256 private Antworten. Der gemeinsame Kurs wird nach 72 Lektionen fortgesetzt. Nach Entzug der ersten Lektion mit Aufnahme stimmen neu berechneter Bestand, Sprachgewichte, Übung und Fragen mit dem bereinigten Neuaufbau überein. Dabei ändern sich 4.285 spätere Frageblöcke gegenüber dem ursprünglichen Verlauf.
- Negative Kontrolle in allen Linien des gemeinsamen Kurses. Umkehr der verdeckten Zielbits bei der Wahl nach aufgebautem Bestand kehrt die Treffer um und lässt Sprachlernen, Übung, Fragen und Wegwahl unverändert. Die Kontrolle bezieht sich auf die Wahlphase. Die Wachstumssuche verwendet getrennte Lern- und Kontrolldaten.
- Die Kombinationsprüfung setzt nach vier Antworten fort und plant nach Entfernung der ersten Frage gegen ein verkleinertes Angebot neu. Bei der Verdichtung wird eine Beschreibungsquelle aus der Freigabe entfernt. Die getrennten Rückkehrprüfungen unterscheiden den Entzug aus einem Protokoll und die vollständige Neuplanung der Fragen.
- Zwei lokale Aufbauten liefern bytegleiche Herkunft und sieben bytegleiche Ergebnisdateien. Laufzeiten sind separat erfasst. Der verfügbare lokale Ausschnitt bestand 278 Tests, ohne optionale Pakete 135 mit 143 übersprungenen Tests. GitHub bestand alle 633 Tests der PT11-Auswahl und reproduzierte in vier parallelen Gruppen je acht vollständige Linien.

| Aufbau oder Versuch | Prozesse | Dauer in s | Größter gemeldeter Prozesswert in KiB |
|:--|--:|--:|--:|
| Herkunft | 6 | 53,54 | nicht erhoben |
| Kurs | 7 | 52,04 | 79.416 |
| Kombination | 6 | 24,87 | 73.608 |
| Erklärungen | 6 | 18,66 | 36.296 |
| Einzelwissen | 6 | 8,87 | 33.836 |
| Rückkehr | 6 | 8,78 | 35.772 |
| Drittfrage | 6 | 8,52 | 35.936 |
| Verdichtung | 5 | 40,46 | 86.304 |

Die Zeiten enthalten je nach Versuch wiederholte Aufbauten und Kontrollen. Die über Linien summierten Zeiten für den Bestandsaufbau im Kurs betragen 45,76 Sekunden bei offener Suche und 40,84 mit einer Grenze. Die Speicherwerte sind Spitzen einzelner Prozesse, kein Gesamtverbrauch. Keine Messung am physischen Windows-Gerät mit Strix Halo.

### Reproduktion im vollständigen Checkout

Linux, Python 3.12 und NumPy 2.3.5. Im Projektverzeichnis ausführen. Die Zeitwerte erscheinen auf dem Fehlerkanal.

```bash
set -eu
export PYTHONPATH="$PWD/src:$PWD/scripts"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m unittest discover -s tests -p 'test_*11*.py'
out=$(mktemp -d)
python scripts/lineage11ab.py "$out/parents" --workers 4 > "$out/lineage.json"
for trial in joint pack compete scope switch resolve transfer
do
    python "scripts/trial_${trial}11ab.py" "$out/parents" --workers 4 > "$out/$trial.json"
done
python tests/audit11ab.py "$out"
```

[PT11AC](ACTIVE_ROADMAP.md) soll den Zeitpunkt für Übertragung, Rückfrage und neues Lernen im laufenden Unterricht prüfen. Die zeitweilige Vermutung bleibt widerrufbar. Ein neuer Themenbereich mit anderen Beziehungen muss zeigen, ob die bisherige Suchform genügt.
