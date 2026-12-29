# PT11FR · Eine Bedarfsänderung erkennen und rechtzeitig fragen

[Vorabplan](PT11FR_PLAN.md) · [Schätzung](../src/vibeweights/demand11fr.py) · [Training](../scripts/fit11fr.py) · [Versuch](../scripts/demand11fr.py) · [Daten](evidence/pt11/demand11fr/demand11fr.json) · [Nachrechnung](evidence/pt11/demand11fr/verify_fr.py) · [Gegenproben](../tests/test_guard11fr.py)

**Das Netz bemerkt den Wechsel in der Regel schnell. Die feste Reserve kostet zu viele frühe Antworten.** Bei 2.997 bezahlten Einheiten pro Weg erzielt die gestufte Auswahl 79.759 Punkte gegenüber 82.107 mit dem bisherigen FK-Kopf. Dem einfachen Zählen zum selben Entscheidungszeitpunkt ist sie um 1.964 Punkte überlegen. Das vorab gesetzte Ziel gegen alle Kontrollen ist verfehlt. Keine Aktivierung.

## Was beobachtet der Lernende?

Der Projektinitiator verlangt eigenständiges Lernen bei geschütztem Weltbildkern. ChatGPT hat Lehrumgebung, Aufgaben, Modellfamilie, Zeitgrenzen, Gebühren und Kontrollen festgelegt. In diesem Versuch lernt der Kopf aus früheren Folgen lokaler Entscheidungen. Die Software berechnet aus dem Strom angefragter Themen eine Wahrscheinlichkeit für eine neue Bedarfsperiode. Sie sieht weder einen angekündigten Wechsel noch die künftigen Nutzungen oder richtigen Antworten. Das ist eine implementierte Lernregel. Die Population hat die Regel nicht selbst erfunden.

1. [FA](PT11FA_RESULTS.md) liefert 1.091 beobachtete Handlungen, [FE](PT11FE_RESULTS.md) 576 Eigenprüfungen. Auch die 768 tatsächlich gewählten FK-Vorgänge werden ohne neue Bewertungen rekonstruiert. Die drei alten Köpfe stimmen mit ihren Ausgangsständen überein. Historischer Unterricht 574, 576 und 4.455 Einheiten. Die [abgetrennten Gewichte](evidence/pt11/demand11fr/models.json) benötigen 2.439 Byte. Keine Lehrbeispiele darin.
2. Für gemeldete Zweifel schätzt FR je Handlung die Wahrscheinlichkeit einer später verfügbaren Antwort und ihre bedingte Richtigkeit. Eine fehlende Antwort wirkt nur auf die erste Schätzung. Erwarteter Wert pro Anwendung bei vier Punkten je Fehler ist Verfügbarkeit mal (fünfmal Richtigkeit minus vier). Bei selbst angestoßenen Prüfungen sind die beobachtbaren Größen Wegfall einer bisherigen Antwort und deren bedingte Richtigkeit. Der entgangene Nutzwert wird mit umgekehrtem Vorzeichen berücksichtigt. Die direkte Schätzung verwendet den bisherigen FA- und FE-Ertrag. Ihr konstanter Term wird mitregularisiert, bei FR ist er frei. Der Vergleich isoliert die Faktorisierung daher nicht vollständig.
3. Der Kopf bewertet gemeinsame Angebote für Kontrolle und Neuunterricht. Die unteilbaren Preise sind eins und zwei. Nichterreichbarkeit zählt als bezahlter Versuch. Eine Prüfung mit gemeinsamer Herkunft ist gesperrt. Die erste Stufe bezahlt die ertragreichsten Teile eines Gesamtplans je Preiseinheit, bis höchstens die Hälfte übrig ist. Der Rest wird beim ersten Alarm, spätestens nach elf Nutzungsabschnitten, neu vergeben. Bereits gekaufte Fragen und gelieferte Antworten bleiben verbindlich. Während des Wartens zählt jede Nutzung mit dem damaligen Zustand.
4. Eine Erweiterung der [ET-Periodenschätzung](../src/vibeweights/traffic11et.py) betrachtet gemeinsam Welt und Rolle. Vor jeder neuen Beobachtung kann mit Wahrscheinlichkeit 0,1 ein neuer Abschnitt anfangen. Für jede mögliche zeitliche Grenze wird ein geglättetes Häufigkeitsmodell weitergeführt. Sinkt die Wahrscheinlichkeit der ursprünglichen Periode unter die Hälfte, meldet der Beobachter einen Wechsel. Er zählt auch Fragen ohne Antwort. Die Modellklasse verarbeitet beliebig breite feste Histogramme. Anzahl der Zustände wächst linear mit der Sitzungsdauer, die gesamte Rechenarbeit quadratisch. Hier sind es 20 Blöcke.
5. Starts 496–527 mit 16 Fällen aus vier Lehrgeschichten und vier Antwortprofilen. Pro Start vier Fälle je Verlaufstyp in zufälliger Zuordnung. Je Fall 20 Abschnitte mit 32 Nutzungen aus dem gesamten bisher möglichen Bestand von 160 Zuordnungen. Anders als bei FQ ist jede alte Frage erneut möglich. Ein Wechsel kehrt die Welthäufigkeiten und die bevorzugte Rolle um. Bei allmählicher Änderung steigt der Anteil neuer Nachfrage über drei bis sechs Abschnitte, eine vorübergehende Änderung dauert ebenfalls drei bis sechs. Diese großen Verschiebungen sind konstruiert. Keine Aussage über beliebige kleine Änderungen oder offene Sprache.

## Wann ist die Meldung nutzbar?

| Verlauf | Fälle | Erster Alarm nach Beginn | Vorzeitige oder falsche Alarme | Mittlerer Verzug in Abschnitten |
|---|---:|---:|---:|---:|
| Stabil | 128 | entfällt | 4 | entfällt |
| Abrupt | 128 | 127 | 1 | 1,00 |
| Allmählich | 128 | 126 | 2 | 1,62 |
| Vorübergehend | 128 | 125 | 3 | 1,00 |

Nur der erste Alarm zählt. Von 378 nach Beginn gemeldeten Änderungen liegen 13 nach der letzten Zuteilung. Damit sind 365 der 384 Änderungen vor oder bei der letzten Wahl erkannt. Ein verfrühter Alarm verbraucht diese Gelegenheit. Der Beobachter bescheinigt keine spätere Rückkehr zum alten Bedarf. Der Anteil tatsächlich geänderter Restkäufe gegenüber derselben Wahl ohne neu beobachteten Bedarf beträgt 384 von 512. Diese Zahl umfasst auch Rauschen und Änderungen bei Fristablauf.

## Vergleich einschließlich Warteverlusten

| Weg | Richtig | Falsch | Offen | Netto | Differenz | Ohne zwei | S / G / N | σ je 640 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| FR gestuft | 97.999 | 4.560 | 225.121 | 79.759 | — | — | — | 31,12 |
| FK sofort | 98.807 | 4.175 | 224.698 | 82.107 | −2.348 | −2.742 | 10 / 0 / 22 | 29,55 |
| Fest geteilt | 98.689 | 4.163 | 224.828 | 82.037 | −2.278 | −2.704 | 12 / 1 / 19 | 29,55 |
| Gemeinsam | 99.940 | 4.775 | 222.965 | 80.840 | −1.081 | −1.484 | 9 / 0 / 23 | 30,08 |
| Direkt gestuft | 97.741 | 4.322 | 225.617 | 80.453 | −694 | −825 | 16 / 1 / 15 | 31,69 |
| FR sofort | 99.857 | 5.139 | 222.684 | 79.301 | 458 | 54 | 15 / 0 / 17 | 30,71 |
| Zählen mit Frist | 98.652 | 5.074 | 223.954 | 78.356 | 1.403 | 949 | 20 / 1 / 11 | 31,17 |
| Zählen mit Alarm | 98.811 | 5.254 | 223.615 | 77.795 | 1.964 | 1.474 | 21 / 0 / 11 | 31,31 |

Netto entspricht richtigen abzüglich viermal falscher Antworten. Die Differenzen sowie Siege, Gleichstände und Niederlagen beziehen sich auf die erste Zeile gegenüber dem jeweiligen Vergleichsweg. Je Vergleich entfallen bei „ohne zwei“ die beiden günstigsten Startdifferenzen. σ beschreibt die Streuung der 32 Startmittel über jeweils 16 Fälle.

| Weg | Alte Treffer verloren | Selten R / F / O | Ohne Auskunft | Eigenprüfung | Neuunterricht | Späte Einheiten | Geändert | Netto bei 2 / 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| FR gestuft | 5.669 | 8.987 / 477 / 31.500 | 308 | 1.318 | 506 | 1.320 | 384 | 88.879 / 61.519 |
| FK sofort | 4.737 | 9.082 / 421 / 31.461 | 332 | 1.063 | 481 | 0 | 0 | 90.457 / 65.407 |
| Fest geteilt | 4.631 | 9.096 / 415 / 31.453 | 322 | 1.024 | 469 | 0 | 0 | 90.363 / 65.385 |
| Gemeinsam | 4.203 | 9.173 / 472 / 31.319 | 315 | 668 | 608 | 0 | 0 | 90.390 / 61.740 |
| Direkt gestuft | 5.653 | 8.984 / 476 / 31.504 | 326 | 1.404 | 421 | 1.367 | 382 | 89.097 / 63.165 |
| FR sofort | 4.609 | 9.099 / 453 / 31.412 | 307 | 818 | 671 | 0 | 0 | 89.579 / 58.745 |
| Zählen mit Frist | 5.117 | 9.026 / 487 / 31.451 | 290 | 969 | 616 | 1.320 | 206 | 88.504 / 58.060 |
| Zählen mit Alarm | 5.014 | 9.034 / 482 / 31.448 | 297 | 843 | 659 | 1.320 | 94 | 88.303 / 56.779 |

Selten sind Schlüssel mit höchstens zwei Nutzungen im Fall. R, F und O stehen für richtig, falsch und offen. Alte Treffer beziehen sich auf den unveränderten Anfangsstand. „Geändert“ zählt Fälle mit anderem Kauf als bei unverändert angesetztem Bedarf am zweiten Entscheidungspunkt.

Die frühere Aufteilung zahlt den FK-Preis, insgesamt 2.997 Einheiten. Der gemeinsame Plan hatte in dieser Serie nie geringere Kosten. Die durchgehende Zählung mit Frist elf erhält kein Alarmsignal. Die Zählung mit Alarm kennt den zweiten Zeitpunkt und verwendet die kumulierten statt der geschätzten Häufigkeiten. Auch ohne gestörte Eingaben ändert das die Käufe. Der Nettoabstand der gestuften Wahl zu FK beträgt bei abruptem Wechsel +109, bei allmählichem −584, bei stabilem Bedarf −1.025 und bei vorübergehendem −848. Die Verläufe teilen Lehrgeschichten. Die 32 Starts sind die Vergleichseinheiten.

## Prüfung und Entscheidung

Die [unabhängige Kontrolle](../tests/test_guard11fr.py) zählt bei Start 496 Antworten und Kontakte aus den Einzelhandlungen neu, prüft das Optimum für die zweite Stufe vollständig und tauscht künftige Nutzungen aus. Vor der Korrektur ließ sich ein gespeichertes Urteil ändern oder ohne Kontakt einfügen. Auch signierte Häufigkeiten, die sich erst nach der Gruppierung aufhoben, und ein nachgestelltes leeres Element wurden akzeptiert. Nun sind Buchungen bis zum Ende der Stufe privat, ihr Vorgängerstand wird vor und nach dem Kauf geprüft. Der Leser akzeptiert nur vollständige Folgen einzelner gültiger Ereignisse. Eine unterbrochene Kopie darf keine weitere Buchung ausführen. Die bestätigte Kopie bleibt erhalten. Der Host verantwortet die Herkunft der Belege. Ein externer Dienst müsste eine bereits ausgeführte, abgebrochene Buchung selbst idempotent behandeln.

Die wenigen Referenzfehler sind korrigiert, der gesamte Bericht blieb bytegleich. Die Personalisierung der Reservemenge folgt in [FX](PT11FX_RESULTS.md), die Umplanung bei neu eingehenden Mitteln in [FY](PT11FY_RESULTS.md). Alle Eingriffe arbeiten mit abgeleiteten EL-Räten, prüfen alte Anker und laden die Modelle nach jeder Buchung erneut aus Bytes. Die aktive Population und der Weltbildkern wurden nicht beschrieben.
