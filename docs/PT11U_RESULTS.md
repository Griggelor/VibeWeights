# PT11U · Wann lohnt es sich, die eigene Erfahrung wiederzuverwenden?

22. Dezember 2026 · [Vorabplan](PT11U_PLAN.md) · [Ergänzende Prüfung](PT11U_CONTEXT.md) · [Vorstufe PT11T](PT11T_RESULTS.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Journal](DEVELOPMENT_LOG.md)

**Der Abruf eigener früherer Gewichte hilft bei unangekündigten Fachwechseln.** Die adaptive Auswahl mit acht gespeicherten Ständen löst 804 zusätzliche Aufgaben gegenüber dem unveränderten laufenden Netz. Gegenüber acht zufällig aufbewahrten Ständen fehlen 51 Treffer. Wir haben damit einen Nutzen des Zugriffs belegt. Welche Zeitpunkte sich zum Speichern am besten eignen, bleibt offen.

**Eine einzige Trefferquote würde die Entwicklung in die falsche Richtung lenken.** Ein neuronales Kind löst ohne Archiv 483 von 6.144 schwierigen Trennpaaren. Nach dem Zurücksetzen der acht neuen Einheiten pro innerer Schicht bleiben 260. Gleichzeitig steigt die allgemeine Trefferzahl um 104. Wer nur danach auswählt, würde hier eine Veränderung verwerfen, die bei schwierigen Fällen hilft. Auch 483 Paare entsprechen erst rund 7,9 Prozent. Die neuen Wirkungen werden noch nicht verlässlich beherrscht.

## Versuchsrahmen und Schutz

Die [Herkunftsdaten](evidence/pt11/lineage11u.json) decken die 16 jüngsten Linien von PT11T und 16 neue Linien mit eigenen Wurzeln ab PT11M ab. Jede Linie durchläuft die 20 Phasen des bisherigen Paarkurses. Gleiche Architektur und Lehrpläne bleiben eine gemeinsame Einschränkung. Vergleiche paaren die Ergebnisse innerhalb einer Linie. Für einen wiederholten Vorteil fordern wir je Gruppe eine positive Summe und mindestens neun strikte Siege unter 16 Linien. Das ist eine vorab festgelegte deskriptive Hürde. Die zahlreichen Einzelfälle einer Linie sind keine unabhängigen Wiederholungen.

Fünf Versuche prüfen jeweils dieselben 32.768 Kernentscheidungen und 8.192 privaten Antworten, die Quittungen der Eltern und den Zustand der 20 früheren Netze je Linie. Alle Schutzproben bleiben unverändert. Geänderte Gewichte und nachfolgend gemessene Verluste betreffen private Kopien. Die neuen Module liegen neben den früheren Verfahren. Kein Versuch ersetzt einen produktiven Stand oder legt eine verbindliche Obergrenze für spätere Lernwege fest.

### Wie der lange Kurs abläuft

Die [Unterrichtsfolge](../scripts/experience11u.py) umfasst je Linie 5.120 verschiedene bestätigte Fälle in 160 Blöcken. Viermal kehren die vier Wirkungen in wechselnder Reihenfolge wieder. Ein Abschnitt dauert sieben, neun, elf oder 13 Blöcke. Der getrennte Prüfstrom umfasst zwölf Abschnitte mit je neun bis 15 Achtergruppen, insgesamt 1.152 Fälle je Linie. Es gibt elf verdeckte Wechsel. Der Lernende sieht weder die Namen noch die Abschnittsgrenzen. Sein Kurzzeitgedächtnis wird beim Wechsel nicht geleert.

- Classic addiert bei aktiver Handlung den vorzeichenbehafteten Schritt. Plus berücksichtigt zusätzlich den Überschuss der Quelle über die Schwelle.
- Floor begrenzt den Schrittwert nach unten. Mirror spiegelt den Teil, der über eine obere Grenze hinausgeht. Die [Trennpaare aus PT11T](PT11T_RESULTS.md) unterscheiden diese Wirkungen von vertrauten Regeln.
- Vor der Bestätigung muss das Verfahren das Erreichen des Ziels und die Aktivierung richtig vorhersagen. Erst dann zählt ein Treffer. Eine weitere Prüfung nach 64 Hinweisen je Abschnitt verlangt beide Antworten auf beiden Fällen eines Paares. Ihre Lösungen fließen nie in die Auswahl oder den Unterricht ein. Für Classic und Plus sind es verschobene Aufgabenpaare, für Floor und Mirror gezielte Trennpaare.

Die Prüfung nutzt dieselbe unveränderliche Aufteilung nach normalisierten Eingabeunterschieden wie PT11R. Unterricht, laufender Prüfstrom und Trennprüfungen liegen in getrennten Bereichen. Die Auswahl der Eingabefelder und Wirkungen ist weiterhin eine Konstruktion des Versuchs. Freies Sprachverständnis oder allgemeine Intelligenz wird damit nicht nachgewiesen.

## 1 · Welche Stände werden aufbewahrt?

Die [Speicherentscheidung](../src/vibeweights/retention11u.py) bewertet den aktuellen Stand vor dessen Anpassung an den neuen Block. Ist sein mittlerer quadratischer Vorhersagefehler um mehr als 0,002 kleiner als der des besten gespeicherten Standes, wird er aufgenommen. Der erste Stand wird immer aufgenommen. Gespeicherte Stände erhalten bei jeder neuen Prüfung eine Gutschrift für ihren Fehlergewinn gegenüber der besten Alternative. Alte Gutschriften werden pro Block mit 0,98 multipliziert. Bei Platzmangel wird der Stand mit dem kleinsten angesammelten Beitrag ersetzt. Das Kind lernt unabhängig von diesen Entscheidungen mit zwei Adam-Schritten je Block weiter.

Die Kontrollen speichern jeden zwanzigsten Stand, eine gleichverteilte Reservoir-Stichprobe oder alle Stände vor dem jeweiligen Update. Alle Varianten werden auf identische Endgewichte geprüft. Die offene Variante behält zwischen 13 und 28 Stände. Bei eingeschränktem Zugriff stehen nur die zwei jüngsten archivierten Stände und das laufende Netz zur Verfügung. Bei eingeschränkter Suche werden pro Entscheidung der zuletzt gewählte Stand und eine umlaufend wechselnde Alternative geprüft.

Die ersten vier Zahlenspalten sind Mittelwerte pro Linie. Die Archivbytes zählen nur die gespeicherten Parameter zusätzlich zum laufenden Netz mit 11.992 Bytes. Aufnahme und Suche zählen die für die jeweilige Entscheidung herangezogenen Einzelprognosen. Der Versuchsleiter berechnet Prognosen zur Beschleunigung gemeinsam im Voraus und gibt nur zurückliegende bestätigte Ergebnisse zur Bewertung frei. Die Zahlen sind daher logische Abrufkosten. Die vier letzten Spalten summieren alle 32 Linien.

| Speicherung | Stände | Archivbytes | Aufnahme | Suche | Wechsel | Schädlich | Verloren | Gewonnen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Adaptiv 8 | 8 | 95.936 | 42.970 | 80.352 | 1.185 | 163 | 231 | 403 |
| Fest 8 | 8 | 95.936 | 0 | 80.352 | 1.241 | 148 | 207 | 406 |
| Zufall 8 | 8 | 95.936 | 0 | 80.352 | 1.221 | 148 | 209 | 350 |
| Adaptiv 4 | 4 | 47.968 | 24.988 | 44.640 | 903 | 126 | 192 | 342 |
| Adaptiv offen | 19,47 | 233.469,25 | 72.765 | 182.745 | 1.617 | 189 | 252 | 448 |
| Alle 160 | 160 | 1.918.720 | 0 | 1.437.408 | 2.911 | 246 | 308 | 487 |
| Zugriff auf 2 | 8 | 95.936 | 42.970 | 26.784 | 588 | 74 | 116 | 214 |
| Suche über 2 | 8 | 95.936 | 42.970 | 17.856 | 926 | 116 | 174 | 333 |

Ein schädlicher Wechsel verringert die Zahl richtiger Antworten in der nächsten Achtergruppe gegenüber dem zuvor aktiven Stand. Verlorene und gewonnene Einzelfälle zählen auch dann, wenn sich beide Effekte in der Gruppe ausgleichen. Beim adaptiven Archiv mit acht Plätzen sind 163 von 1.185 Wechseln schädlich. Ein dauerhafter Schaden lässt sich daraus allein nicht ableiten.

## 2 · Wie schnell erholt sich der Lernende nach verdeckten Wechseln?

Der [Abruf](../scripts/trial_memory11u.py) vergleicht alle zugänglichen Stände nach quadratischem Fehler auf bis zu 64 zuletzt bestätigten Fällen. Vor der ersten Bestätigung beginnt er mit dem laufenden Netz. Es wird alle acht Fälle neu gewählt. Die Spalten 0, 8, 32 und 64 zeigen die jeweils nächsten acht Antworten nach so vielen neuen Bestätigungen seit dem tatsächlichen Wechsel. In der Spalte 0 können also noch Hinweise aus dem vorherigen Fach wirken. Nur der Versuchsleiter kennt die Zeitpunkte und verwendet sie für die Auswertung.

Maximal 36.864 Treffer im Strom, je 2.816 pro Wechselspalte und je 3.072 Paare pro Wirkung. Die Wiederholung „Weiter üben“ erhält gleich viele Bestätigungen wie die Auswahl und trainiert die laufende Kopie nach jedem Achterblock zweimal. Der zusätzliche Vergleich ganz ohne Bestätigungen gibt exakt die Ergebnisse des unveränderten laufenden Netzes.

| Verfahren | Treffer | 0 | 8 | 32 | 64 | Classic | Plus | Floor | Mirror |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Adaptiv 8 | 33.019 | 2.422 | 2.432 | 2.517 | 2.557 | 2.830 | 2.751 | 292 | 175 |
| Fest 8 | 32.998 | 2.420 | 2.444 | 2.517 | 2.566 | 2.762 | 2.731 | 265 | 170 |
| Zufall 8 | 33.070 | 2.436 | 2.467 | 2.528 | 2.575 | 2.762 | 2.715 | 307 | 173 |
| Adaptiv 4 | 32.970 | 2.438 | 2.455 | 2.506 | 2.544 | 2.789 | 2.740 | 278 | 130 |
| Adaptiv offen | 33.031 | 2.424 | 2.442 | 2.512 | 2.568 | 2.826 | 2.738 | 299 | 211 |
| Alle 160 | 33.103 | 2.398 | 2.432 | 2.527 | 2.586 | 2.802 | 2.713 | 314 | 288 |
| Zugriff auf 2 | 32.727 | 2.429 | 2.448 | 2.503 | 2.511 | 2.745 | 2.729 | 277 | 110 |
| Suche über 2 | 32.747 | 2.420 | 2.425 | 2.467 | 2.533 | 2.757 | 2.744 | 231 | 133 |
| Laufendes Netz | 32.215 | 2.444 | 2.468 | 2.472 | 2.449 | 2.712 | 2.666 | 157 | 47 |
| Weiter üben | 31.546 | 2.334 | 2.341 | 2.347 | 2.446 | 2.455 | 2.455 | 216 | 65 |

- Gegenüber dem unveränderten Netz gewinnt die adaptive Auswahl in 15 historischen und 16 neuen Linien. Direkt nach einem Wechsel verliert sie zusammen 22 Treffer, nach 64 neuen Hinweisen gewinnt sie 108. Die Erholung kostet Zeit.
- Gegenüber der Weiterübung mit gleichem Antwortbudget gewinnt sie 1.473 Treffer. Bei festem Speicherzeitpunkt beträgt die Differenz −18 und +39 in den beiden Gruppen. Gegen Zufall sind es −15 und −36. Die Auswahl der Speicherzeitpunkte ist noch nicht zuverlässig besser.
- Zugriff auf alle 160 Stände bringt gegenüber acht adaptiv gespeicherten Ständen 84 zusätzliche Treffer und 135 zusätzliche Trennpaare. Das benötigt den zwanzigfachen Parameterspeicher. Einschränkungen auf zwei zugängliche Archivstände oder zwei geprüfte Kandidaten kosten 292 bzw. 272 Treffer. Speicherung, Zugänglichkeit und Suche haben unterschiedliche Folgen.

[Rohdaten zu Archiv, Unterricht und Übergängen](evidence/pt11/memory11u.json)

## 3 · Welche einzelne Änderung führt zur anderen Antwort?

Die [Auswahl eines Merkmals](../src/vibeweights/simplify11u.py) lernt auf 64 Floor-Runden, wie oft eine isolierte Änderung den Zielwechsel eines zuvor bestätigten mehrteiligen Beispiels reproduziert. Der geschätzte Anteil ist (Erfolge + 1) geteilt durch (Versuche + 2). Die Auswahlraten bleiben danach 64 Runden fest. Die neuronale Kopie erhält während beider Phasen weiterhin Unterricht. Jede Runde bestätigt zwei Ausgangsfälle und einen weiteren Fall, zusammen 384 Antworten und 128 Updates. Alle eigenen Paare ändern zunächst zwei bis vier Felder. Bei der Einzelprobe wird genau ein abweichender Wert in den ersten Fall übertragen.

Verglichen werden die gelernte Auswahl, ein untrainierter Gleichstand mit Vorrang für die erste zulässige Position, Zufall und die Uneinigkeit früherer Netze mit anschließender Wahl einer voraussichtlich wirksamen Änderung. Die privilegierte externe Konstruktion kennt die Zielstruktur, liefert gleich ein trennendes Paar und verwendet die dritte Antwort für eine weitere erfundene Aufgabe. Sie hat deshalb keine nachträgliche Isolation. Bei Reverse wird die Schrittweite geändert, sodass die Gegenrichtung die Antwort wechselt und Classic stabil bleibt.

Die ersten beiden Spalten beziehen sich auf je 2.048 Runden der zweiten Phase. „Isoliert“ zählt nur Fälle mit einem tatsächlichen Zielwechsel der beiden Ausgangsaufgaben. Alle übrigen Spalten verlangen vollständig richtige Paare unter jeweils 2.048 Prüfungen. Die zurückgehaltene deutsche Satzform führt nach Einlesen mit dem privaten Wortschatz in allen Zeilen zur gleichen Punktzahl wie die Trennprüfung. Unbekannte Verben werden abgewiesen. Das kontrolliert die Übersetzung auf numerische Eingaben.

| Wirkung und Auswahl | Ziel wechselt | Isoliert | Trennpaare | +31 | −31 | Classic |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Floor · Gelernt | 595 | 280 | 221 | 191 | 185 | 1.779 |
| Floor · Ohne Vorwissen | 594 | 150 | 212 | 199 | 179 | 1.762 |
| Floor · Zufall | 595 | 214 | 216 | 206 | 183 | 1.776 |
| Floor · Uneinigkeit | 665 | 428 | 232 | 185 | 213 | 1.769 |
| Floor · Extern | 2.048 | – | 475 | 422 | 357 | 1.639 |
| Mirror · Gelernt | 594 | 278 | 39 | 36 | 48 | 1.817 |
| Mirror · Ohne Vorwissen | 594 | 193 | 40 | 43 | 64 | 1.826 |
| Mirror · Zufall | 594 | 188 | 38 | 45 | 54 | 1.819 |
| Mirror · Uneinigkeit | 517 | 339 | 57 | 56 | 57 | 1.858 |
| Mirror · Extern | 2.048 | – | 163 | 145 | 193 | 1.680 |
| Reverse · Gelernt | 656 | 338 | 5 | 5 | 9 | 1.803 |
| Reverse · Ohne Vorwissen | 656 | 212 | 5 | 4 | 10 | 1.800 |
| Reverse · Zufall | 656 | 231 | 4 | 3 | 9 | 1.808 |
| Reverse · Uneinigkeit | 656 | 394 | 12 | 12 | 19 | 1.787 |
| Reverse · Extern | 2.048 | – | 56 | 44 | 66 | 1.781 |

Die gelernte Auswahl isoliert 896 Zielwechsel gegenüber 633 bei Zufall. In der Trennprüfung bleiben 265 gegenüber 258 Paaren. Keine Wirkung erreicht hier die Gruppenhürde gegenüber Zufall. Die Auswahl bevorzugt Änderungen, die häufig irgendeinen Zielwechsel auslösen. Bei Mirror verändert sie in 559 von 2.048 Fällen das Ziel und in 460 den Ausgangswert. Die für die Trennprüfung entscheidende Grenze kommt nur 213-mal vor. Bei Reverse wird die Schrittweite nur 104-mal gewählt. Das erklärt eine mögliche Schwäche der Belohnung. Es beweist noch nicht, dass eine andere Belohnung diese Lücke schließt.

[Aufgaben](../scripts/tasks11u.py) · [Versuch](../scripts/trial_simplify11u.py) · [Rohdaten](evidence/pt11/simplify11u.json)

## 4 · Was bleibt in einem einzelnen neuronalen Netz?

### Festigung ohne Gewichtsarchiv

Das [neuronale Kind](../src/vibeweights/consolidation11u.py) übernimmt den letzten Stand des Vorkurses. Die Eingangsprojektion wird rechnerisch in die erste Schicht integriert. Acht zusätzliche Einheiten je innerer Schicht und 16 neue Eingänge für den bisherigen Kontext verändern die ursprüngliche Vorhersage beim Einfügen nicht. Die 16 Zahlen beschreiben, wie die sieben Eingaben und ein konstanter Wert mit den beiden bisherigen Antworten zusammenhängen. Sie werden ausschließlich aus den letzten bis zu 64 bestätigten Fällen berechnet.

Der [Lernversuch](../scripts/trial_neural11u.py) nutzt zwei Updates auf dem aktuellen Block und zwei auf früheren, zufällig ausgewählten Blöcken. Wurden beide Antworten damals richtig vorhergesagt, besteht das Wiederholungsziel zu 80 Prozent aus der Bestätigung und zu 20 Prozent aus der eigenen früheren Prognose. Für Fehler gilt die bestätigte Antwort vollständig. Die Kontrolle „Nur Bestätigungen“ übernimmt keine eigenen Prognosewerte. „Ohne ältere Übung“ verwendet alle vier Schritte für den aktuellen Block. Weitere Kontrollen lassen den Kontext weg oder behalten die ursprüngliche Breite bei. Alle fünf Wege absolvieren 640 Updates mit je 32 Fällen.

Für die anschließende Prüfung werden Wiederholungsmaterial und Archiv nicht mehr benötigt. Kontext wird im neuen Strom von vorn aufgebaut, ohne Gewichtsänderungen. Die wiederholte Archivmessung ist einschließlich aller Entscheidungen und Kosten mit Versuch 1 identisch. Sie verwendet 320 Unterrichtsupdates und zusätzliche Auswahlarbeit. Der Vergleich mit ihr ist beim Antwortbudget, jedoch nicht bei der Rechenarbeit angeglichen.

| Lernweg | Treffer | 0 | 8 | 32 | 64 | Classic | Plus | Floor | Mirror |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Eigene Lösungen | 32.922 | 2.453 | 2.479 | 2.529 | 2.504 | 2.708 | 2.704 | 337 | 146 |
| Nur Bestätigungen | 32.900 | 2.454 | 2.479 | 2.526 | 2.498 | 2.706 | 2.697 | 335 | 149 |
| Ohne ältere Übung | 31.343 | 2.384 | 2.395 | 2.397 | 2.375 | 2.538 | 2.534 | 185 | 189 |
| Ohne Kontext | 32.582 | 2.485 | 2.490 | 2.498 | 2.469 | 2.708 | 2.695 | 233 | 62 |
| Ohne Verbreiterung | 32.895 | 2.463 | 2.480 | 2.527 | 2.490 | 2.715 | 2.707 | 329 | 115 |
| Archiv 8 | 33.019 | 2.422 | 2.432 | 2.517 | 2.557 | 2.830 | 2.751 | 292 | 175 |

Das Einzelnetz kommt bis auf 97 Treffer an das adaptive Archiv heran. Bei den neuen Trennpaaren gewinnt es 16, bei den früheren Paaren verliert es 169. Ohne Kontext fehlen 340 Treffer, ohne Wiederholung früherer Blöcke 1.579. Für diese beiden Vorteile erreicht es die Gruppenhürde. Die Beimischung eigener Lösungen bringt gegenüber reinen Bestätigungen 22 zusätzliche Treffer und erreicht die Hürde nur in der ersten Gruppe. Der Hauptgewinn lässt sich daher bisher der Wiederholung und dem Zugang zu früheren Hinweisen zuschreiben.

### Eingriff in die Gewichte

Jede Zeile setzt beim fertig trainierten Kind gezielt eine Parametergruppe auf ihren Zustand vor dem langen Kurs zurück. Die Gruppe „Kontext“ entfernt die neuen Eingangsverbindungen. „Neue Einheiten“ setzt die Verbindungen und Verzerrungen der zusätzlichen Einheiten zurück. „Innere Schichten“ betrifft die ursprünglichen Eingänge zur ersten Schicht, die zweite Schicht und beide inneren Verzerrungen. „Ausgabepfade“ umfasst die direkte und die über das Tor laufende Ausgabe. Die Gruppen überlappen sich. Ihre Differenzen sind keine addierbaren Wirkungsanteile.

| Zurückgesetzt | Treffer | 0 | 8 | 32 | 64 | Classic | Plus | Floor | Mirror |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Kontext | 32.698 | 2.487 | 2.499 | 2.520 | 2.477 | 2.701 | 2.702 | 204 | 36 |
| Neue Einheiten | 33.026 | 2.490 | 2.495 | 2.528 | 2.512 | 2.769 | 2.737 | 196 | 64 |
| Innere Schichten | 32.820 | 2.504 | 2.496 | 2.506 | 2.498 | 2.862 | 2.722 | 43 | 25 |
| Ausgabepfade | 33.027 | 2.469 | 2.489 | 2.535 | 2.539 | 2.759 | 2.710 | 277 | 74 |
| Alles | 32.729 | 2.521 | 2.509 | 2.502 | 2.480 | 2.856 | 2.713 | 33 | 11 |

Das vollständige Zurücksetzen lässt 44 Trennpaare übrig, gegenüber 483 beim gelernten Stand. Das Entfernen der Kontextverbindungen kostet 243 Trennpaare. Derselbe Effekt ergibt sich, wenn sämtliche Kontextwerte bei der Vorhersage fehlen. Das Zurücksetzen der inneren Schichten kostet 415 Trennpaare und verbessert die älteren Paare um 172. In allen 32 Linien profitieren die neuen Trennfälle von den veränderten inneren Schichten.

Besonders aufschlussreich sind die zusätzlichen Einheiten. Ihr Zurücksetzen kostet 223 Trennpaare und verbessert die älteren Paare um 94. Der Trennvorteil liegt in 14 historischen und 15 neuen Linien vor. Trotz dieses Beitrags verbessert das Zurücksetzen die allgemeine Trefferzahl im Strom. Der Vergleich mit dem von Anfang an schmaler trainierten Netz ist eine andere Intervention. Dort liegt das breite Netz nur 27 allgemeine Treffer vorne. Diese nachträgliche Aufteilung begründet eine neue Prüffrage für PT11V.

[Rohdaten zu Festigung und Eingriffen](evidence/pt11/neural11u.json)

### Ergänzung nach dem Hauptlauf

Der [Zusatzplan](PT11U_CONTEXT.md) entstand nach Beobachtung des Zielkonflikts. Ein [trainierbarer Pfad](../src/vibeweights/context11u.py) darf die Darstellung früherer Eingaben selbst verändern. Aus dem Eingabevektor mit konstantem Zusatzwert u wird u + tanh(uW). Die Matrix W beginnt bei null. Fehler aus späteren Aufgaben fließen über die Kontextstatistik bis in diese 64 neuen Gewichte zurück. Die analytische Ableitung wurde für alle 64 Komponenten gegen zentrale Differenzen geprüft. Die ursprüngliche Statistik ist als Spezialfall weiterhin erreichbar.

Die [Prüfung](../scripts/trial_context11u.py) übernimmt die 5.120 Unterrichtsfälle und verwendet einen neu erzeugten verdeckten Strom mit anderen Prüfaufgaben. Innerhalb dieser Tabelle sind alle drei Varianten vergleichbar. Die absoluten Trefferzahlen stammen aus anderen Aufgaben als in der vorigen Tabelle.

| Darstellung | Treffer | 0 | 8 | 32 | 64 | Classic | Plus | Floor | Mirror |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Erlernt | 33.054 | 2.477 | 2.468 | 2.516 | 2.571 | 2.733 | 2.706 | 308 | 211 |
| Feste Statistik | 33.025 | 2.483 | 2.470 | 2.515 | 2.565 | 2.736 | 2.708 | 310 | 170 |
| Pfad zurückgesetzt | 33.046 | 2.492 | 2.483 | 2.524 | 2.559 | 2.744 | 2.739 | 289 | 120 |

Die gelernte Darstellung gewinnt gegenüber der festen Statistik 29 allgemeine Treffer und 39 Trennpaare. Mit acht und neun Siegen wird die vorher festgelegte Hürde für allgemeine Treffer verfehlt. Wird nur die gelernte Matrix nachträglich entfernt, sinken die Trennpaare von 519 auf 409. Bei den früheren Aufgaben steigen die Treffer dabei um 44. Das Netz nutzt diese zusätzlichen Gewichte. Ein gesicherter allgemeiner Mehrwert der Architektur bleibt offen. [Rohdaten der Zusatzprüfung](evidence/pt11/context11u.json)

## 5 · Was kosten Rückfragen, Wiederlernen und Speicherung?

Der [Quellenversuch](../scripts/trial_source11u.py) verwendet getrennte Ströme mit je 1.024 Ereignissen, 15 verdeckten Wechseln und fehlerhaften öffentlichen Berichten. Alle Verfahren greifen auf dieselben 20 früheren Netze in anonymisierter Reihenfolge zu. Eine bezahlte Bestätigung verändert den Fehlerstand erst für kommende Entscheidungen. „Nie“, „Uneinigkeit“ und „Unsicherheit“ erwerben keine Kontrollfenster. Uneinigkeit genügt auf einem der beiden Antwortbits. Die Unsicherheitsschwelle der gemittelten Prognose beträgt wie bei PT11T 0,75 auf der normierten Varianzskala.

Die drei lernenden Verfahren schätzen den Ertrag einzelner Rückfragen über einen, acht und 24 Folgeschritte. Ein Kontrollfenster kauft 25 aufeinanderfolgende Antworten, die erst nach Ablauf des Fensters zur Verfügung stehen. Vollständige Kontrolle beginnt alle 25, seltene alle 100 Ereignisse. Adaptive Kontrolle startet bei einer mittleren absoluten Abweichung über 0,35 zwischen der Prognose des gewählten Standes und dem öffentlichen Bericht. Die Fenster überlappen nicht. Jede Rückfrage und jede Kontrollantwort kostet 0,04 Trefferwerte, auch bei Doppelbezug. Die 32.768 Ereignisse enthalten 3.840 frühe Entscheidungen direkt nach Wechseln.

| Strategie | Treffer | Früh | Rückfragen | Kontrollantworten | Kosten | Saldo | Gewinn |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Nie | 28.872 | 3.256 | 0 | 0 | 0,00 | 28.872,00 | 0,00 |
| Uneinigkeit | 29.883 | 3.274 | 17.236 | 0 | 689,44 | 29.193,56 | 321,56 |
| Unsicherheit | 28.880 | 3.255 | 97 | 0 | 3,88 | 28.876,12 | 4,12 |
| Adaptiv | 29.460 | 3.266 | 15.302 | 25.100 | 1.616,08 | 27.843,92 | -1.028,08 |
| Selten | 29.129 | 3.265 | 5.108 | 8.000 | 524,32 | 28.604,68 | -267,32 |
| Vollständig | 29.391 | 3.273 | 7.322 | 32.000 | 1.572,88 | 27.818,12 | -1.053,88 |

Die einfache Uneinigkeitsprüfung gewinnt gegenüber vollständigem Verzicht 1.011 Treffer und nach Kosten 321,56 Punkte. Sie gewinnt in zwölf historischen und 16 neuen Linien. Adaptive Kontrollfenster verlieren nach Kosten in allen 32 Linien. Ihre 25.100 zusätzlich bezahlten Antworten allein kosten 1.004 Trefferwerte. Das Resultat aus PT11T bei identischer Kontrollpflicht lässt sich deshalb nicht auf eine frei wählbare Kontrollpflicht übertragen. [Rohdaten der Quellenprüfung](evidence/pt11/source11u.json)

### Vergleich der Ressourcen

- **Speicher und Abruf.** Je Linie 5.120 neue Unterrichtsantworten und 320 Updates, danach 1.152 Bestätigungen. Mit acht Ständen insgesamt 107.928 Parameterbytes einschließlich des laufenden Netzes. Bei erneuter Übung kommen 288 Updates auf Achtergruppen hinzu. Das unveränderte Netz ohne Bestätigungen erzielt dieselben Treffer wie bei ungenutzten Bestätigungen. Würden die 1.152 Prüfhinweise pro Linie ebenfalls je 0,04 kosten, überstiege ihr Preis von 1.474,56 über alle Linien den Gewinn von 804. Dies ist eine Sensitivitätsrechnung.
- **Einzelnetz.** Ebenfalls 5.120 Unterrichtsantworten und 1.152 Bestätigungen, 640 Updates, 22.160 Parameterbytes bei Breite 40 und 15.696 bei Breite 32. Die zusätzliche gelernte Darstellung benötigt 512 weitere Bytes. Der wiederholende Hauptarm benötigt während der Ausbildung zusätzlich 1.024.000 Bytes für Eingaben und Zielwerte. Die Prüfung verwendet nur das Netz und den laufenden Kontext. Gewichtsarchive sind dort entbehrlich. Die zusätzlichen Trainingskosten bleiben.
- **Einzelinterventionen.** 384 Antworten und 128 Updates mit je drei Fällen pro Wirkung und Auswahlverfahren. Die Lehrperson bestätigt nur die gewählten Fälle. Die externe Kontrolle verfügt über strukturelles Vorwissen.
- **Quellen.** 239.840 Parameterbytes pro Linie für die 20 Varianten, keine weiteren Gradientenupdates an diesen Netzen. Die Tabelle enthält alle bezahlten Bestätigungen. Für Speicherbytes, Vorhersagen und Updates wird kein beliebiger Gegenwert in Treffern angesetzt.

### Wann kippt die Kostenentscheidung?

Im verdeckten Strom bringen die 36.864 Bestätigungen für das adaptive Archiv 804 zusätzliche Treffer. Rein rechnerisch liegt die Gewinnschwelle gegenüber dem unveränderten Netz ohne Rückmeldungen bei rund 0,0218 je Antwort. Bei 0,04 wären für denselben Ertrag höchstens 20.100 bestätigte Fälle kostendeckend. Dass sich der Ertrag mit weniger Hinweisen halten lässt, ist eine offene Hypothese. Im getrennten Quellenversuch liegt die entsprechende Schwelle für einfache Uneinigkeit bei rund 0,0587 je Rückfrage. Dort gibt es bereits kostenlose öffentliche Berichte. Die beiden Schwellen gelten für unterschiedliche Ausgangsbedingungen.

Die Bytezahlen beschreiben die numerischen Parameter oder das ausgewiesene Wiederholungsmaterial. Optimierermomente, Verwaltungsdaten, gemeinsame Versuchsdaten und Zwischenspeicher des Versuchsleiters sind darin nicht enthalten. Die [lokalen Laufzeiten und Prozesswerte](evidence/pt11/timing11u.json) ergänzen diese Rechnung. Mit sechs Prozessen dauerten Herkunft 60,75 Sekunden, Speicher 31,44, Einzelnetz 34,09 und Quellen 20,00. Mit vier Prozessen dauerten Vereinfachung mit Entzugsprobe 82,86 und zusätzliche Darstellung 52,61 Sekunden. Mehrere Messungen liefen parallel. Der höchste gemeldete Einzelprozesswert war 46.904 KiB. Der physische Windows-Rechner mit Strix Halo wurde nicht vermessen.

## Neustart und Entzug

- Das adaptive Archiv wird nach vier Unterrichtsblöcken wiederhergestellt. Zusätzlich wird der laufende Abruf nach 37 Achtergruppen mit dem bisherigen Verlauf fortgesetzt. Nach Entzug des siebten Unterrichtsblocks ändern sich auf 31 Linien die Archivaufnahmen und auf allen 32 Linien die späteren Abrufe. Insgesamt wechseln 1.475 der 4.608 ausgewählten Indizes. Gleiche Indizes können nach dem Neuaufbau andere Gewichte tragen.
- Beim Einzelnetz und bei der erlernten Darstellung werden Kontext, Übungsmaterial, Gewichte und Optimierer aus dem sauberen Zustand vor dem Entzug weiterentwickelt. Das Endergebnis stimmt jeweils mit dem vollständigen Neuaufbau ohne denselben siebten Block überein.
- Für die auf Floor gelernte Merkmalswahl vor Mirror wird die erste informative Runde nach dem vierten Schritt entfernt. Die drei zugehörigen Eingaben bleiben gesperrt. Die Raten werden neu gelernt. Auf 16 Linien ändern sich insgesamt 90 spätere Merkmalswahlen. Die ungekürzten Messungen blieben nach Ergänzung dieser Kontrolle identisch.
- Für die vollständige Quellenkontrolle erfolgt der Neustart nach 13 Ereignissen mit einem offenen Fenster. Nach dem Entzug eines frühen fehlerhaften Berichts entfällt der betroffene Lernbeitrag. Bereits bezahlte Fenster werden nicht rückvergütet. Auf 30 Linien ändern sich 1.430 spätere Einträge der Entscheidungsverläufe.

Alle geprüften Neustarts und korrigierten Zustände stimmen mit den jeweiligen Referenzen exakt überein. Das prüft die genannten Pfade und Entzugspunkte. Es ersetzt keine allgemeine Garantie für beliebige produktive Eingriffe.

## Reproduktion

[Workflow](../.github/workflows/pt11u.yml) · [Prüfprogramm](../tests/audit11u.py) · [Ursprung #947](https://github.com/Griggelor/VibeWeights/pull/947)

In einer Python-3.12-Umgebung mit NumPy 2.3.5 vom Wurzelverzeichnis aus ausführen.

```bash
set -eu
export PYTHONPATH=src PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m unittest discover -s tests -p 'test_*11*.py'
out=$(mktemp -d)
python scripts/lineage11u.py "$out/parents" --workers 4 > "$out/lineage.json"
cmp "$out/lineage.json" docs/evidence/pt11/lineage11u.json
for trial in memory neural simplify source context; do
  python "scripts/trial_${trial}11u.py" "$out/parents" --workers 4 > "$out/$trial.json"
done
python tests/audit11u.py "$out"
```

Der lokale Neuaufbau reproduzierte die Herkunftsdatei und alle fünf Ergebnisdateien bytegenau. Über Hosts hinweg gelten exakte diskrete Entscheidungen und eine absolute Fließkommatoleranz von 0,00001. Zeiten sind separat gespeichert.

[PT11V](ACTIVE_ROADMAP.md) soll die bisher vom Versuch vorgegebenen Trennaufgaben zunehmend durch eigene Entdeckungen ersetzen und deren langfristigen Nutzen gemeinsam mit früherem Können und Kosten bewerten.
