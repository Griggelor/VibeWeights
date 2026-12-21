# PT11G · Wie gut beurteilt ein Kopf sein eigenes Lernen?

21. Dezember 2026 · [PT11F](PT11F_RESULTS.md) · [Entwicklungsjournal](DEVELOPMENT_LOG.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Die Köpfe erkennen häufiger, ob eine konkrete Übung geholfen hat, als sie vorhersagen können, welche Quelle als Nächstes hilft.** In G5 trifft die gedämpfte Selbstbeurteilung mit eigenen früheren Kontrollfragen in 4.942 von 6.912 Fällen die Richtung der Änderung auf neuen Aufgaben. Die Schätzung nach Übungsquelle bleibt in jedem der neun Felder ungenauer als die gemeinsame Schätzung ohne Quellentrennung.

In G6 probiert jeder Kopf lokal drei Stände aus. Er kann die Änderung verwerfen, einmal übernehmen oder mit denselben Antworten erneut üben. Bei reihum wechselnden Quellen gewinnt die Selbstprüfung in allen neun Feldern gegen eine nachträglich gemischte Reihenfolge derselben Übungsmengen. Im Vergleich mit festem einmaligem und zweimaligem Üben erfüllt sie die strenge Hürde nicht durchgehend. **Vorschule fortsetzen.** Der eigene Lernerfolg ist messbar, eine allgemein überlegene selbstständige Unterrichtsplanung bleibt offen.

## Ein Beispiel und die Grenzen der Selbstständigkeit

Ein Kopf sieht den dritten Tank fast immer halb voll. Wie verändert sich seine Entscheidung, wenn dieser Tank leer ist? Er kann die neue Situation selbst bilden, beim anderen Kopf eine passende Beobachtung anfordern oder dessen dritten Füllstand in seinen eigenen Zusammenhang einsetzen. Ein Beispiel mit Füllständen 0,8, 0,6 und 0,7 verbraucht eine Anfrage, erhält aber wegen Überfüllung keine Bestätigung. Bei 0,8, 0,6 und 0,1 ist eine Antwort möglich. Der Kopf entscheidet anschließend auf eigenen Kontrollfällen, welcher Lernstand am besten abschneidet.

Drei numerische Eingänge stehen für Füllstände mit gemeinsamer Grenze 1,65. Die Umrechnung lautet (x+1)/2. Die Zustandsgrenze ist eine neue Bedingung für mögliche Fragen. Die drei binären Aufgaben bleiben die synthetischen Regeln aus [PT11F](PT11F_PLAN.md). Die Köpfe kennen die Regeln nicht. Ein vertrauenswürdiger Versuchsleiter gibt Aufgabenformat, Zuständigkeit, Lehrfunktion, zulässige Aktionen und Bewertungsmaß vor. Die automatische Auswahl läuft innerhalb dieses Rahmens. Kein freier Sprachunterricht und keine Selbstbestätigung erfundener Antworten.

## Wie gemessen wird

- Drei getrennte Gruppen mit je 16 Starts aus PT11A spaced96. Die Verfahren sehen pro Start und Situation gekoppelte Menüs, Ausfälle, Kontrollfälle und Prüfaufgaben. Gleich bedeutet wenig Variation in z für beide. Verschieden bedeutet eine Lücke in z für A und y für B. Beim Wechsel tauschen sie nach Runde zwölf die Einschränkungen. Die Prüfung deckt den gesamten zulässigen Bereich ab.
- Je Kopf 24 Runden mit je sechs Übungsanfragen und zwei reservierten Kontrollen. Das ergibt **192 bezahlte Versuche**. Je Runde fällt einer der sechs Übungsplätze aus. Unzulässige Konstruktionen werden vor dem Ausfall gezählt. Keine Ersatzanfrage. Beide Auswahlen liegen vor der ersten Antwort fest. Die Gewichte lernen ausschließlich aus eigenen bestätigten Übungsantworten.
- Der Brier-Fehler ist das Mittel der quadrierten Differenzen zwischen Wahrscheinlichkeit und binärem Ergebnis. Eine Abnahme ist ein Gewinn. Die zwei Kontrollantworten prüfen denselben Kopf vor und nach seiner Übung. Für die spätere Diagnose beurteilen wir die eingefrorenen Stände zusätzlich auf je 64 frischen Situationen pro Kopf und Runde. Diese Antworten bleiben außerhalb von Auswahl und Lernen.
- Hauptmaß sind beide richtigen Entscheidungen am selben neuen Eingang nach 24 Runden. Pro Tabellenfeld 16 × 512 = 8.192 gemeinsame Prüfungen. Die Rohdaten berichten auch Runde acht und zwölf und beide Einzelköpfe. Für einen Leistungsvorteil verlangen wir pro Feld jeweils mehr gemeinsame Treffer und mindestens neun Siege aus 16 Starts. Gekoppelte Beobachtungen und mehrere Auswertungen desselben Starts sind keine unabhängigen Wiederholungen. Die Hürden sind vorab gesetzte Entscheidungskriterien.

## G1–4 · Können zwei frische Kontrollfragen den Unterricht steuern?

[Vorabplan](PT11G_PLAN.md) · [Daten 1001–1016](evidence/pt11/progress11g.json)

Vier Quellen stehen zur Wahl. own verwendet sechs eigene unsichere Eingänge. Alle weiteren wählen drei eigene und drei weitere. peer nimmt fremde Eingänge unverändert, mix übernimmt eine angefragte Komponente und make erzeugt abwechselnd einen leeren Tank oder eine Füllung bis zur zulässigen Grenze. Der Empfänger bewertet sämtliche Vorschläge selbst. Ein fremdes Label wird nie übertragen.

cycle besucht die vier Quellen reihum. progress schätzt nach einer Erkundungsphase den Gewinn jeder Quelle aus den letzten bis zu acht eigenen Beobachtungen dieser Quelle mit einem zusätzlichen neutralen Wert. Der höchste Wert gewinnt. reverse bevorzugt als Gegenprobe den niedrigsten. Die Erkundung bleibt gleich.

| Lücke und Welt | own | peer | mix | make | cycle | reverse | progress |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gleich · Nah | 7.158 | 7.176 | 7.095 | 7.578 | 7.504 | 7.323 | 7.512 |
| Gleich · Fern | 6.747 | 6.741 | 6.701 | 7.673 | 7.470 | 7.093 | 7.458 |
| Gleich · Andere Regel | 7.049 | 7.129 | 7.014 | 7.488 | 7.352 | 7.308 | 7.264 |
| Verschieden · Nah | 5.369 | 7.357 | 7.439 | 7.581 | 7.491 | 7.272 | 7.482 |
| Verschieden · Fern | 5.660 | 7.370 | 7.522 | 7.609 | 7.557 | 7.432 | 7.551 |
| Verschieden · Andere Regel | 6.486 | 7.050 | 7.467 | 7.488 | 7.482 | 7.347 | 7.437 |
| Wechsel · Nah | 7.297 | 7.380 | 7.563 | 7.602 | 7.575 | 7.500 | 7.541 |
| Wechsel · Fern | 7.346 | 7.562 | 7.646 | 7.675 | 7.653 | 7.577 | 7.591 |
| Wechsel · Andere Regel | 7.262 | 7.095 | 7.515 | 7.529 | 7.487 | 7.329 | 7.506 |

progress schlägt own in allen neun Feldern. In Summe liegen die gemeinsamen Treffer bei 67.342 gegenüber 67.571 für cycle und 68.223 für make. Die Hauptentscheidung für die Steuerung scheitert. In progress werden 317 unzulässige Anfragen abgewiesen. Die Wahl der Quelle verändert damit auch die Zahl der nutzbaren Antworten.

### Messung und Vorhersage auseinanderhalten

Die Richtung zählt Übereinstimmungen mit der 64er-Diagnose unter 768 Kopfentscheidungen je Zeile. Die übrigen Spalten zeigen den quadratischen Schätzfehler geteilt durch den Fehler der Annahme „kein Gewinn“. **Werte unter 1 sind besser als diese Annahme.** Messung verwendet die bereits abgeschlossene Übung. Vorhersage verwendet nur die Vergangenheit der gewählten Quelle. Gepoolt verwendet die letzten acht Gewinne aus allen Quellen desselben Kopfes. Beide Vorhersagen werden erst ab Runde sechs beurteilt.

| Lücke und Welt | Richtung richtig | Messung | Vorhersage | Gepoolt |
|---|---:|---:|---:|---:|
| Gleich · Nah | 476 | 5,472 | 3,402 | 2,188 |
| Gleich · Fern | 454 | 6,033 | 2,720 | 1,883 |
| Gleich · Andere Regel | 459 | 8,045 | 2,948 | 2,086 |
| Verschieden · Nah | 461 | 6,963 | 3,759 | 2,247 |
| Verschieden · Fern | 454 | 7,884 | 4,153 | 2,162 |
| Verschieden · Andere Regel | 457 | 10,544 | 5,003 | 2,631 |
| Wechsel · Nah | 466 | 6,101 | 3,539 | 1,954 |
| Wechsel · Fern | 459 | 7,097 | 4,121 | 1,917 |
| Wechsel · Andere Regel | 441 | 9,127 | 4,962 | 2,429 |

Die Richtung stimmt in 4.127 von 6.912 Fällen. Die Größe des Gewinns wird sehr ungenau gemessen. In keinem Feld erreicht die Messung oder die Vorhersage die vorab gesetzte Hürde.

## G5 · Frühere Kontrollfragen wiederverwenden

[Zusatzplan](PT11G_MEMORY.md) · [Daten 1021–1036](evidence/pt11/memory11g.json)

memory vergleicht den Stand vor und nach der Übung auf allen bisher bezahlten eigenen Kontrollpaaren. Die Summe der Fehlerabnahmen wird durch die Zahl der Kontrollen plus 16 geteilt. Das dämpft frühe Ausschläge. Ältere Kontrollen können die Fragenwahl bereits beeinflusst haben. Die spätere Diagnose bleibt getrennt.

opposite bevorzugt kleine gemessene Gewinne. shuffled vertauscht für die Bewertung die beiden Antworten jedes Kontrollpaars. local beschränkt die Auswahl auf own und make und erkundet deshalb nur zwei Quellen. progress wiederholt die Zweierprobe auf den neuen Starts.

| Lücke und Welt | make | local | cycle | progress | opposite | shuffled | memory |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gleich · Nah | 7.615 | 7.491 | 7.483 | 7.315 | 7.316 | 7.437 | 7.340 |
| Gleich · Fern | 7.602 | 7.482 | 7.461 | 7.357 | 7.362 | 7.313 | 7.234 |
| Gleich · Andere Regel | 7.454 | 7.341 | 7.250 | 7.170 | 7.085 | 7.146 | 7.220 |
| Verschieden · Nah | 7.572 | 7.511 | 7.574 | 7.512 | 6.859 | 7.448 | 7.489 |
| Verschieden · Fern | 7.530 | 7.454 | 7.558 | 7.492 | 7.185 | 7.461 | 7.519 |
| Verschieden · Andere Regel | 7.513 | 7.395 | 7.443 | 7.406 | 7.289 | 7.422 | 7.445 |
| Wechsel · Nah | 7.601 | 7.576 | 7.510 | 7.570 | 7.432 | 7.513 | 7.543 |
| Wechsel · Fern | 7.629 | 7.559 | 7.617 | 7.573 | 7.501 | 7.576 | 7.588 |
| Wechsel · Andere Regel | 7.563 | 7.392 | 7.440 | 7.422 | 7.219 | 7.506 | 7.503 |

Die nächste Tabelle vergleicht auf **demselben Verlauf von memory** die gedämpfte Messung mit alleiniger Zweierprobe und ungedämpftem Gedächtnis. Die Verhältnisse haben dieselbe Bedeutung wie in G2.

| Lücke und Welt | Richtung richtig | Messung | Zweierprobe | Ungedämpft | Vorhersage | Gepoolt |
|---|---:|---:|---:|---:|---:|---:|
| Gleich · Nah | 571 | 0,617 | 5,256 | 0,895 | 0,989 | 0,952 |
| Gleich · Fern | 564 | 0,685 | 5,867 | 1,000 | 0,981 | 0,949 |
| Gleich · Andere Regel | 543 | 0,751 | 6,769 | 1,211 | 0,973 | 0,952 |
| Verschieden · Nah | 556 | 0,651 | 6,216 | 1,047 | 0,910 | 0,903 |
| Verschieden · Fern | 554 | 0,732 | 7,254 | 1,340 | 0,935 | 0,923 |
| Verschieden · Andere Regel | 537 | 0,755 | 6,931 | 1,282 | 0,986 | 0,952 |
| Wechsel · Nah | 553 | 0,649 | 6,094 | 1,053 | 0,906 | 0,888 |
| Wechsel · Fern | 538 | 0,770 | 7,256 | 1,446 | 0,915 | 0,895 |
| Wechsel · Andere Regel | 526 | 0,782 | 7,003 | 1,366 | 0,965 | 0,932 |

Die gedämpfte Messung hat gegenüber der Nullannahme je Feld rund 22 bis 38 Prozent weniger quadratischen Fehler. Das Gedächtnis ohne Dämpfung ist in mehreren Feldern schlechter als die Nullannahme. Die Selbstbeurteilung erfüllt die Kriterien in allen neun Feldern. Die quellenbezogene Vorhersage schlägt zwar überall die Nullannahme, bleibt aber überall hinter der gepoolten Schätzung zurück. Mit 66.881 gemeinsamen Treffern liegt memory knapp über progress (66.817) und hinter cycle (67.336), local (67.201) sowie make (68.079).

## G6 · Eine lokale Änderung behalten, verwerfen oder noch einmal üben

[Zusatzplan](PT11G_REVISION.md) · [Daten 1041–1056](evidence/pt11/revision11g.json)

Jetzt wird die Quelle vorgegeben. So lässt sich die Qualität der Lernentscheidung getrennt prüfen. Alle Verfahren berechnen aus denselben bestätigten Antworten drei private Kandidaten mit null, einem oder zwei Durchgängen. Nur einer wird zum Ausgangspunkt der nächsten Runde. review vergleicht deren mittleren Fehler auf allen bis dahin bezahlten eigenen Kontrollen. Bei Gleichstand hat einmaliges Üben Vorrang, danach der unveränderte Stand. recent verwendet nur die zwei aktuellen Fälle. shuffled vertauscht die Antworten innerhalb jedes Paars. once und twice übernehmen fest einen bzw. zwei Durchgänge.

matched mischt erst nach Abschluss die von review gewählten Durchgangszahlen je Kopf und trainiert von vorn mit diesem Plan. Damit prüfen wir, was das Timing bei gleicher Zahl der Durchgänge bewirkt. Dieser Mengenvergleich ist im Voraus nicht verfügbar. Bei geänderten Folgefragen können Ablehnungen die Zahl der übernommenen Einzelupdates ändern.

Die Spalte review zählt die gemeinsamen Abschlusstreffer. Bei den Kontrollen zeigen wir die Differenz review minus Kontrolle und in Klammern die Zahl der Startsiege von review aus 16.

### Eigene Erzeugung als feste Quelle

| Lücke und Welt | review | once | twice | matched | recent | shuffled |
|---|---:|---:|---:|---:|---:|---:|
| Gleich · Nah | 7.550 | +34 (8) | +0 (6) | +105 (8) | +119 (12) | +1010 (16) |
| Gleich · Fern | 7.615 | +46 (10) | +78 (9) | +53 (11) | +77 (8) | +981 (16) |
| Gleich · Andere Regel | 7.597 | +123 (11) | +79 (10) | +210 (12) | +243 (13) | +1436 (16) |
| Verschieden · Nah | 7.577 | +114 (11) | +77 (12) | +154 (13) | +167 (14) | +909 (16) |
| Verschieden · Fern | 7.578 | +116 (12) | +122 (12) | +258 (15) | +101 (10) | +1095 (15) |
| Verschieden · Andere Regel | 7.575 | +148 (11) | +158 (10) | +211 (14) | +207 (15) | +1295 (16) |
| Wechsel · Nah | 7.566 | -78 (7) | -52 (7) | +56 (8) | +40 (9) | +839 (15) |
| Wechsel · Fern | 7.628 | -49 (5) | -13 (7) | +87 (8) | +122 (13) | +813 (15) |
| Wechsel · Andere Regel | 7.586 | +18 (7) | -6 (7) | +135 (11) | +110 (8) | +1337 (16) |

### Quellen reihum

| Lücke und Welt | review | once | twice | matched | recent | shuffled |
|---|---:|---:|---:|---:|---:|---:|
| Gleich · Nah | 7.502 | +117 (10) | +73 (12) | +182 (13) | +216 (14) | +858 (15) |
| Gleich · Fern | 7.548 | +86 (11) | +85 (11) | +220 (11) | +182 (11) | +943 (15) |
| Gleich · Andere Regel | 7.486 | +218 (14) | +191 (12) | +326 (14) | +236 (12) | +1269 (16) |
| Verschieden · Nah | 7.539 | +149 (12) | +71 (11) | +244 (14) | +227 (15) | +1043 (16) |
| Verschieden · Fern | 7.571 | +66 (12) | +68 (11) | +166 (11) | +167 (11) | +982 (16) |
| Verschieden · Andere Regel | 7.545 | +46 (9) | +35 (9) | +190 (13) | +240 (15) | +1264 (16) |
| Wechsel · Nah | 7.560 | +86 (9) | +13 (7) | +136 (10) | +127 (9) | +928 (16) |
| Wechsel · Fern | 7.581 | -10 (8) | +25 (8) | +82 (9) | +75 (11) | +936 (16) |
| Wechsel · Andere Regel | 7.564 | +68 (11) | -17 (5) | +168 (13) | +89 (9) | +1241 (16) |

Bei wechselnden Quellen gewinnt review gegenüber matched in allen neun Feldern nach beiden Kriterien. Auch recent und shuffled werden hier durchgehend geschlagen. Gegen einmaliges Üben fehlen beim Wechsel in der fernen Welt zehn gemeinsame Treffer. Gegen zweimaliges Üben verfehlen alle drei Wechselfelder mindestens eine Hürde. Bei ausschließlich selbst erzeugten Ergänzungen verliert review nach dem Wechsel in zwei Welten gegen once. Die strenge langfristige Entscheidung fällt für beide Unterrichtsformen negativ aus.

### Wie gut war der einzelne Entschluss?

Für jeden tatsächlich besuchten Vorzustand prüfen wir die drei möglichen Folgestände auf denselben 64 zusätzlichen Fällen. Beste Wahl zählt die Übereinstimmung mit deren bestem Kandidaten. Schlechter als einmal zählt die schädlichen Abweichungen. Die letzten Spalten summieren über 768 Kopfentscheidungen je Feld die Fehlerabnahme gegenüber einem Durchgang und den verbleibenden Abstand zum besten Kandidaten. Der beste Kandidat dieser endlichen Stichprobe ist eine nachträgliche Referenz.

| Unterricht | Beste Wahl | Schlechter als einmal | Gewinn | Abstand zum Besten |
|---|---:|---:|---:|---:|
| Erzeugt · Gleich · Nah | 434 | 241 | 1,132 | 2,031 |
| Erzeugt · Gleich · Fern | 436 | 236 | 1,336 | 2,036 |
| Erzeugt · Gleich · Andere Regel | 426 | 242 | 1,000 | 2,303 |
| Erzeugt · Verschieden · Nah | 429 | 239 | 1,120 | 1,882 |
| Erzeugt · Verschieden · Fern | 443 | 241 | 1,395 | 1,767 |
| Erzeugt · Verschieden · Andere Regel | 418 | 254 | 1,049 | 2,167 |
| Erzeugt · Wechsel · Nah | 401 | 260 | 0,827 | 1,992 |
| Erzeugt · Wechsel · Fern | 420 | 257 | 1,100 | 1,886 |
| Erzeugt · Wechsel · Andere Regel | 384 | 276 | 0,720 | 2,292 |
| Reihum · Gleich · Nah | 452 | 254 | 1,238 | 1,943 |
| Reihum · Gleich · Fern | 459 | 245 | 1,332 | 1,944 |
| Reihum · Gleich · Andere Regel | 419 | 267 | 0,953 | 2,503 |
| Reihum · Verschieden · Nah | 422 | 271 | 1,148 | 1,994 |
| Reihum · Verschieden · Fern | 420 | 276 | 1,067 | 2,298 |
| Reihum · Verschieden · Andere Regel | 399 | 282 | 0,846 | 2,417 |
| Reihum · Wechsel · Nah | 412 | 270 | 0,814 | 2,139 |
| Reihum · Wechsel · Fern | 406 | 276 | 0,811 | 2,349 |
| Reihum · Wechsel · Andere Regel | 398 | 272 | 0,659 | 2,417 |

Der unmittelbare Saldo ist in allen 18 Feldern positiv. Trotzdem steigt in 4.659 von 13.824 Einzelentscheidungen der Fehler gegenüber einem Durchgang. Die Wahl stimmt 7.578-mal mit dem besten Kandidaten der Diagnose überein. Das erklärt die Grenze einer pauschalen Freigabe. Die Diagnose eines Schrittes sagt auch nichts Sicheres über die Folgefragen auf einem anderen Lernweg aus.

### Wer hat wie viel geübt?

Über neun Felder je Unterrichtsform gibt es 73.728 gemeinsame Prüfungen und 6.912 Kopfentscheidungen. Die Spalten Null, Einmal und Zweimal zählen ausgewählte Durchgänge je Runde. Bestätigt zählt verwendbare Lehrerantworten, Übernommen zählt die daran ausgeführten Schritte im fortgeführten Zustand. Auch die verworfenen Kandidaten kosten Rechenzeit.

| Unterricht | Treffer | Null | Einmal | Zweimal | Unmöglich | Bestätigt | Übernommen |
|---|---:|---:|---:|---:|---:|---:|---:|
| Erzeugt · once | 67.800 | 0 | 6.912 | 0 | 0 | 34.560 | 34.560 |
| Erzeugt · twice | 67.829 | 0 | 0 | 6.912 | 0 | 34.560 | 69.120 |
| Erzeugt · matched | 67.003 | 3.305 | 1.135 | 2.472 | 0 | 34.560 | 30.395 |
| Erzeugt · recent | 67.086 | 2.659 | 299 | 3.954 | 0 | 34.560 | 41.035 |
| Erzeugt · shuffled | 58.557 | 5.697 | 334 | 881 | 0 | 34.560 | 10.480 |
| Erzeugt · review | 68.272 | 3.305 | 1.135 | 2.472 | 0 | 34.560 | 30.395 |
| Reihum · once | 67.070 | 0 | 6.912 | 0 | 312 | 34.298 | 34.298 |
| Reihum · twice | 67.352 | 0 | 0 | 6.912 | 305 | 34.304 | 68.608 |
| Reihum · matched | 66.182 | 3.421 | 996 | 2.495 | 307 | 34.310 | 29.720 |
| Reihum · recent | 66.337 | 2.857 | 307 | 3.748 | 309 | 34.297 | 38.727 |
| Reihum · shuffled | 58.432 | 5.536 | 429 | 947 | 354 | 34.259 | 11.528 |
| Reihum · review | 67.896 | 3.421 | 996 | 2.495 | 308 | 34.310 | 29.685 |

Bei Quellenwechsel reihum ergeben 29.685 übernommene Schritte 67.896 Treffer. matched erreicht mit 29.720 Schritten 66.182. Bei eigener Erzeugung sind es für beide genau 30.395 Schritte und 68.272 gegenüber 67.003 Treffern. Diese Gesamtsummen ersetzen die Vergleiche je Feld nicht.

### Nachträgliche Analyse der Abschlusswahrscheinlichkeiten

[Getrennte Auswertung](evidence/pt11/final_loss11g.json) · [Prüfprogramm](../tests/final_loss11g.py)

Diese Frage entstand nach der Hauptauswertung. Auf den unveränderten 512 Abschlussaufgaben je Start berechnen wir zusätzlich den mittleren Brier-Fehler beider Köpfe. Positive Differenzen bedeuten weniger Fehler für review. Pro Unterrichtsform neun Felder und 144 gekoppelte Vergleiche. Keine Rückwirkung auf die Entscheidungen oder das vorab festgelegte Hauptmaß.

| Unterricht | Brier-Fehler | Vorsprung review | Felder gewonnen | Starts gewonnen |
|---|---:|---:|---:|---:|
| Erzeugt · once | 0,054470 | 0,007586 | 9 | 128 |
| Erzeugt · twice | 0,036333 | -0,010551 | 0 | 11 |
| Erzeugt · matched | 0,050310 | 0,003425 | 9 | 113 |
| Erzeugt · recent | 0,046632 | -0,000252 | 4 | 67 |
| Erzeugt · shuffled | 0,102337 | 0,055453 | 9 | 144 |
| Erzeugt · review | 0,046884 | – | – | – |
| Reihum · once | 0,057548 | 0,008038 | 9 | 134 |
| Reihum · twice | 0,039194 | -0,010317 | 0 | 9 |
| Reihum · matched | 0,054308 | 0,004797 | 9 | 119 |
| Reihum · recent | 0,051372 | 0,001861 | 7 | 75 |
| Reihum · shuffled | 0,101544 | 0,052033 | 9 | 144 |
| Reihum · review | 0,049511 | – | – | – |

Am Ende liegt review mit den Wahrscheinlichkeiten in allen 18 Feldern vor once und matched, zugleich in allen 18 hinter twice. Die Schwellenentscheidung verlangt beide richtigen Antworten zugleich. Ein Kopf kann im Mittel näher an den richtigen Werten liegen und dennoch an einzelnen Grenzfällen scheitern. Die Daten belegen keine allgemeine Überlegenheit der Selbstprüfung.

## Schutz des Weltbildkerns und Widerruf

Die volle Basis und je 256 alte Entscheidungen aus vier Fächern werden pro Start vor und nach dem gesamten Unterricht verglichen. **Alle 49.152 Altentscheidungen und die jeweiligen Ausgangsmodelle bleiben unverändert.** Jeder Kopf darf nur fünf eigene Ausgabegewichte und vier private Werte verändern. Angebote enthalten Eingänge. Die aktuelle Runde, der Beobachtungsvorrat und die Vorgeschichte sind an die Herkunft gebunden. Der Host hält die gültigen Nachweise getrennt. 1.440 negative Prüfungen in G1–4 weisen beschädigte oder veraltete Zustände ab. Das Verfahren setzt einen vertrauenswürdigen Host voraus. Auswahl und Richtungsanfrage können selbst Informationen über die Beobachtungen verraten.

Wir entziehen A nach dem gesicherten Stand von Runde acht entweder eine bestätigte zusammengesetzte Übungsfrage oder die erste Kontrollantwort der neunten Runde. Die betroffene Kontrolle entfällt paarweise, auch bei künftigem Rückgriff auf das Gedächtnis. Die frühere Bewertung wird nicht fortgeschrieben. G4 und G5 zählen geänderte Quellen, G6 geänderte Durchgangszahlen. Letztere können sich bereits in der betroffenen Runde ändern. Betroffene Läufe haben mindestens eine andere Abschlussentscheidung von A.

| Entzug | Fälle | Exakt | Andere Wahl | Betroffene Läufe | Abweichende Antworten |
|---|---:|---:|---:|---:|---:|
| G4 · Übung | 123 | 123 | 135 | 69 | 564 |
| G4 · Kontrolle | 144 | 144 | 216 | 45 | 450 |
| G5 · Kontrolle | 144 | 144 | 867 | 111 | 1.356 |
| G6 · Erzeugt | 144 | 144 | 240 | 45 | 324 |
| G6 · Reihum | 144 | 144 | 171 | 33 | 420 |

In 21 der 144 Verläufe von G4 gab es ab Runde neun keine passende gelernte Mischfrage. Alle 699 tatsächlich ausgeführten Rekonstruktionen stimmen mit dem jeweiligen vollständigen Neutraining überein. B bleibt hier unverändert, weil seine Angebote nur von Beobachtungen und Achsenanfragen abhängen. Die Rückwirkungen aus [F3](PT11F_RESULTS.md) bei vorhersageabhängigen Angeboten bleiben relevant. Alte Berechtigungen gelten für die bereinigten Protokolle nicht mehr.

## Kosten, Reproduktion und nächste Frage

Bei 3.744 regulären Verläufen mit zwei Köpfen werden 893.973 Übungsantworten bestätigt, 178.844 Ausfälle und 5.455 unzulässige Anfragen gezählt. Dazu 359.424 Kontrollantworten. 909.386 Einzelupdates gehen in fortgeführte Stände ein. Nicht enthalten sind Gegenproben, Wiederanläufe, vorübergehende Kandidaten und Abschlussprüfungen. Pro Kopf in G5 benötigt die wiederholte Auswertung von zwei Ständen über 24 wachsende Kontrollpaare 1.200 zusätzliche Vorhersagen zur gewöhnlichen Zweierprobe. In G6 prüft review drei Stände mit 1.800 Vorhersagen zusätzlich zur weiter mitberechneten Zweierprobe. Das gleiche Lehrbudget bedeutet keinen gleichen Rechenaufwand.

Die [GitHub-Prüfung](../.github/workflows/pt11g.yml) rekonstruiert drei Berichte und die nachträgliche Auswertung bytegenau. Die unabhängigen Nachrechnungen starten an den gespeicherten PT11A-Basen und prüfen bis zu den 3.833.856 binären Abschlussentscheidungen. Die kompakten JSON-Berichte enthalten Einzelwerte je Start und Prüfsummen. Ausführliche Ereignisprotokolle entstehen beim Lauf. Die Prüfung der Tabellen verwendet die Dateien unter evidence/pt11. Gleitkommawerte sind in den Tabellen gerundet.

```bash
set -eu
export PYTHONPATH=src
work=$(mktemp -d)
python -m unittest discover -s tests -p 'test_*11*.py'
for t in progress11g memory11g revision11g
do
  python "scripts/trial_$t.py" --journal-dir "$work/$t" > "$work/$t.json"
  cmp "$work/$t.json" "docs/evidence/pt11/$t.json"
done
python tests/replay11g.py --journal-dir "$work/progress11g" --report "$work/progress11g.json"
python tests/replay_memory11g.py --journal-dir "$work/memory11g" --report "$work/memory11g.json"
python tests/replay_revision11g.py --journal-dir "$work/revision11g" --report "$work/revision11g.json"
python tests/final_loss11g.py --journal-dir "$work/revision11g" --report "$work/revision11g.json" > "$work/final_loss11g.json"
cmp "$work/final_loss11g.json" docs/evidence/pt11/final_loss11g.json
python tests/check_tables11g.py
```

**PT11H als nächster Versuch.** Bei einem Wechsel der Beobachtungsbedingungen prüfen, ob ältere Kontrollen noch helfen. Auf neuen Starts ein volles, ein kurzes und ein nach Fehleranstieg angepasstes Gedächtnis vergleichen. Vorab festlegen, wie kurzfristige Verbesserung, spätere gemeinsame Treffer und Wahrscheinlichkeitsfehler getrennt bewertet werden. Auch bei unzuverlässiger Lehrquelle müssen Rücknahme und Schutz der Basis erhalten bleiben. Kein Klassenwechsel und keine produktive Freigabe.
