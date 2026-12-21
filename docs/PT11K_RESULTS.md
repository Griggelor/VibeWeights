# PT11K · Wann sollte ein Kopf seiner Erfahrung trauen?

21. Dezember 2026 · [Vorgänger PT11J](PT11J_RESULTS.md) · [Lernfähigkeit](LEARNING_CAPACITY.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Bei der Rückkehr zur alten Regel hilft das private Archiv sofort.** Mit Archiv lösen die beiden Köpfe in Runde 25 gemeinsam 7.125 von 8.192 Fällen, ohne Archiv 5.636. Der Unterschied von 1.489 Treffern verteilt sich auf alle 16 Starts. Am Ende bleiben 151 zusätzliche Treffer. Bleibt die Regel umgekehrt, kostet das Archiv am Ende 260 Treffer. Ein gespeicherter Stand verdient also eine neue Prüfung, bevor der Kopf ihn übernimmt.

**Von den sechs vorab formulierten Zielen erreicht nur K5 den festgelegten Leistungsvorteil.** Der eigene Bewerter verändert viele Entscheidungen, verschlechtert aber die gemeinsame Endleistung in allen vier Lagen. Ein ergänzender Versuch öffnet die Rückblickdauer mit jeder Runde weiter. Die Köpfe nutzen diese Freiheit. Ob sie davon profitieren, hängt von der Aufgabe ab.

## Aufbau und Maßstab

Drei getrennte Reihen mit je 16 neuen PT11A-Ausgangsmodellen aus spaced96. Die Pläne wurden vor den jeweiligen Messungen festgehalten. [K1–5](PT11K_PLAN.md) verwendet Starts 1401–1416, [K6](PT11K_CRITERION.md) 1421–1436, der nach den ersten Befunden ergänzte [K7](PT11K_OPEN.md) 1441–1456. Vergleiche gelten innerhalb einer Reihe. Die 32 Runden und die angebotenen Lernwege sind Versuchsbedingungen. Das Klassenexperiment erteilt keine Berechtigung, gemeinsame Gewichte zu verändern.

Je Runde und Kopf kommen vier Übungsantworten, vier Kontrollantworten zur Auswahl und zwei erst danach sichtbare Antworten zur Beurteilung hinzu. Für jede Wahl stehen der eigene aktuelle Stand, weiteres Üben, ein zusätzliches radiales Neuron, ein Neustart und ab Runde zwei das eigene Archiv bereit. Der Kopf entscheidet anhand seiner bisherigen Prüfungen und seiner Überraschung auf der neuen Übung, wie weit er zurückblickt und wie stark er selten gewählte Wege bevorzugt. Er erhält keine Kennung der Lage.

Die unabhängige Abschlussprüfung umfasst je Start 512 Fälle. Nur wenn A und B am selben Eingang richtig liegen, entsteht ein gemeinsamer Treffer. Dieselben abgetrennten Fälle werden nach Abschluss des Unterrichts auch an früheren Ständen gemessen. In den Vergleichstabellen steht nach der Lage die Trefferzahl des Hauptverfahrens nach Runde 32. Die folgenden Spalten zeigen dessen Vorsprung gegenüber dem genannten Verfahren und in Klammern die Zahl der Startsiege. Vorteil erfordert positiven Saldo und mindestens neun Siege aus 16. Brier ist der mittlere quadratische Fehler beider Einzelprognosen, kleiner ist besser. Die Regeln sind deskriptiv. Es gibt keine Signifikanzbehauptung. Dieselben Starts und teils identische Verläufe in verschiedenen Lagen sind keine unabhängigen Wiederholungen.

## K1 und K3 · Rückblick und Erkundung

| Lage | adaptive | one | four | eight | plain | bold | Brier adaptive |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stabil | 7.169 | -26 (6) | -40 (6) | -151 (4) | -49 (9) | +83 (9) | 0,0566 |
| Rückkehr | 7.138 | -34 (4) | -105 (4) | -167 (5) | -38 (7) | +55 (10) | 0,0572 |
| Umkehr bleibt | 6.970 | +215 (8) | -75 (8) | -239 (4) | +11 (6) | +102 (11) | 0,0765 |
| Nichtlinear | 4.799 | +25 (7) | +106 (8) | -103 (6) | -73 (5) | -9 (9) | 0,1581 |
| Fehlantworten | 7.096 | +153 (9) | -13 (8) | -241 (2) | +18 (9) | +87 (10) | 0,0641 |

Adaptive wählt aus 1, 2, 4 und 8 Kontrollrunden. One, Four und Eight legen jeweils eine Dauer fest. Plain setzt den Erkundungsbonus auf null, Bold auf 0,1. Die feste Acht liegt in allen fünf Lagen vor Adaptive. Auch der erlernte Bonus hat keinen allgemeinen Vorteil. Beim nichtlinearen Wechsel erzielt Plain 73 zusätzliche Treffer.

| Lage | adaptive | blind | forced | forget | Brier adaptive |
|---|---:|---:|---:|---:|---:|
| Stabil | 7.169 | +51 (2) | +12 (8) | -207 (4) | 0,0566 |
| Rückkehr | 7.138 | +29 (3) | +17 (7) | +151 (9) | 0,0572 |
| Umkehr bleibt | 6.970 | +54 (3) | +13 (9) | -260 (2) | 0,0765 |
| Nichtlinear | 4.799 | -287 (3) | -9 (5) | -203 (6) | 0,1581 |
| Fehlantworten | 7.096 | +55 (2) | +76 (10) | -125 (6) | 0,0641 |

Blind verwendet auch Kontrollen von vor dem letzten erkannten Wechsel. Forced entfernt die ausdrückliche Möglichkeit zum Beibehalten, Forget entfernt das Archiv. Dieselben Alternativen können mit dem aktuellen Modell zusammenfallen. Die Auswirkungen dieser Eingriffe umfassen den gesamten späteren Lernverlauf.

## K2 · Was lässt sich wann erkennen?

| Lage | 16 | 24 | 25 | 28 | 32 |
|---|---:|---:|---:|---:|---:|
| Rückkehr · adaptive | 6.984 | 6.821 | 7.125 | 7.208 | 7.138 |
| Rückkehr · blind | 6.970 | 6.766 | 5.125 | 7.144 | 7.109 |
| Rückkehr · forget | 7.187 | 6.859 | 5.636 | 6.759 | 6.987 |
| Rückkehr · eight | 7.131 | 7.052 | 7.209 | 7.263 | 7.305 |
| Umkehr bleibt · adaptive | 6.984 | 6.821 | 6.776 | 7.044 | 6.970 |
| Umkehr bleibt · blind | 6.970 | 6.766 | 6.710 | 7.023 | 6.916 |
| Umkehr bleibt · forget | 7.187 | 6.859 | 6.846 | 7.065 | 7.230 |
| Umkehr bleibt · eight | 7.131 | 7.052 | 6.999 | 7.164 | 7.209 |

Bei beiden Umkehrungen wechselt A ab Runde 17 das Vorzeichen seiner Entscheidung. Nur bei Rückkehr gilt ab Runde 25 wieder die ursprüngliche Regel. Über alle Varianten aller Reihen sind die Zustände und Wahlprotokolle bis einschließlich Runde 24 paarweise identisch. Kopf B bleibt über sämtliche Runden identisch. Im ersten unterscheidbaren Schritt gewinnt Adaptive bei Rückkehr gegenüber Blind 2.000 Treffer. Acht Siege und sieben Gleichstände verfehlen die Vorgabe. Bei bleibender Umkehr sind es 66 Treffer, vier Siege und elf Gleichstände.

| Widerspruch | A 9–16 | A 17–24 | A 25–32 | B 9–32 | Passend A in 25 |
|---|---:|---:|---:|---:|---:|
| Stabil | 0 | 0 | 0 | 2 | – |
| Rückkehr | 0 | 127 | 0 | 2 | 16 |
| Umkehr bleibt | 0 | 127 | 128 | 2 | 16 |
| Nichtlinear | 0 | 39 | 55 | 2 | – |
| Fehlantworten | 0 | 0 | 0 | 2 | – |

Die Tabelle zählt Runden mit gemeldetem Widerspruch zum eigenen Stand aus Runde acht. Je Abschnitt sind für A 128 und für B insgesamt 384 Meldungen möglich. Bei beiden Umkehrungen zeigt A in Runde 25 in sämtlichen Starts den zur aktuellen Regel passenden Zustand. Die Zukunft kann es daraus nicht ableiten. Schon zwei Meldungen bei B trotz stabiler Regel zeigen die Fehleranfälligkeit. Beim nichtlinearen Wechsel deckt ein Widerspruch zur alten Regel nur einen Teil der veränderten Fälle ab. Die Schwellen für das Umschalten sind vorgegeben.

| Wahl | 1 | 2 | 4 | 8 | 0 | 0,025 | 0,1 | Kontrollfälle |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Stabil | 636 | 245 | 133 | 10 | 574 | 304 | 146 | 6.880 |
| Rückkehr | 611 | 271 | 133 | 9 | 599 | 299 | 126 | 6.844 |
| Umkehr bleibt | 612 | 268 | 135 | 9 | 619 | 293 | 112 | 6.932 |
| Nichtlinear | 639 | 242 | 121 | 22 | 563 | 270 | 191 | 6.800 |
| Fehlantworten | 619 | 249 | 119 | 37 | 553 | 320 | 151 | 7.440 |

Die ersten vier Zählspalten beschreiben die angeforderte Dauer, die nächsten drei den Bonus. Kontrollfälle zählen die tatsächlich einbezogenen Antworten nach Kürzung am Abschnittsbeginn, einschließlich erneuter Verwendung. Es gibt 1.024 Wahlen je Lage. Der Preis von 0,001 je angeforderter Runde kann kurze Zeiträume begünstigen. K7 prüft diesen Einfluss gesondert.

## K4 und K5 · Schadet weiteres Üben? Wann lohnt sich das Archiv?

| Beibehalten | Keep | Verschlechterung vermieden | Learn | Davon schlechter | Wahl schlechter als Keep |
|---|---:|---:|---:|---:|---:|
| Stabil | 172 | 74 | 373 | 133 | 352 |
| Rückkehr | 169 | 71 | 408 | 137 | 321 |
| Umkehr bleibt | 157 | 63 | 458 | 148 | 317 |
| Nichtlinear | 148 | 62 | 365 | 122 | 358 |
| Fehlantworten | 184 | 106 | 316 | 111 | 351 |

Von 830 Entscheidungen für Keep verhindern 376 einen höheren Fehler gegenüber weiterem Üben mit Learn auf dem erst später gezeigten Paar. Die letzte Spalte zählt jede tatsächlich getroffene Wahl mit höherem Fehler als Keep, auch bei anderen Lernwegen. Bei verfälschten Übungsantworten gewinnt Adaptive gegenüber Forced 76 gemeinsame Endtreffer in zehn siegreichen Starts. In der stabilen Lage verfehlen acht Siege die Vorgabe. Jeder Vorschlag wird vorab berechnet. Keep spart die Übernahme, der Rechenaufwand bleibt.

| Archiv | Recall | Stand geändert | A alt ab 25 | Davon besser | Gewonnen | Verloren |
|---|---:|---:|---:|---:|---:|---:|
| Stabil | 310 | 303 | 24 | 14 | 279 | 486 |
| Rückkehr | 265 | 260 | 54 | 33 | 688 | 537 |
| Umkehr bleibt | 229 | 223 | 0 | 0 | 314 | 574 |
| Nichtlinear | 298 | 293 | 12 | 3 | 723 | 926 |
| Fehlantworten | 355 | 351 | 34 | 17 | 316 | 441 |

Recall zählt sämtliche Archivwahlen. Die dritte Zahl zählt bei A ab Runde 25 die Rückgriffe auf Stände bis einschließlich Runde 16. Davon besser bedeutet niedrigeren Fehler als Keep auf dem späteren Prüfpaar. Gewonnen und verloren vergleichen gemeinsame Endantworten mit Forget auf genau denselben Fällen. Bei Rückkehr gewinnt das Archiv 688 und verliert 537. Bei bleibender Umkehr greift A nach Runde 24 kein einziges Mal auf einen Stand von vor der Umkehr zurück. Der Endverlust lässt sich daher nicht allein mit der Rückkehr zu einer veralteten Regel erklären.

## K6 · Lässt sich eine eigene Bewertungsfunktion lernen?

| Lage | learned | raw | instant | lag4 | lag8 | scalar | Brier learned |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stabil | 7.196 | -29 (7) | -61 (7) | +26 (8) | -82 (4) | -49 (7) | 0,0625 |
| Rückkehr | 7.156 | -100 (5) | -86 (7) | -12 (7) | +348 (10) | -98 (6) | 0,0665 |
| Umkehr bleibt | 7.085 | -89 (7) | +146 (11) | +128 (9) | +75 (7) | -54 (7) | 0,0817 |
| Nichtlinear | 4.975 | -18 (8) | +280 (12) | +152 (5) | +147 (5) | -112 (8) | 0,1552 |

Learned korrigiert die Rangfolge mit einer privaten, wachsenden Summe radialer Terme. Raw übernimmt die ursprüngliche Fehlerbewertung. Instant, Lag4 und Lag8 erhalten dieselben Merkmale mit fester Nachbeobachtung. Scalar sieht als einziges Merkmal den ursprünglichen Fehler. Die reichere Bewertung bleibt in allen vier Lagen hinter Raw und Scalar. Für die selbst gewählte Wartezeit gibt es ebenfalls keinen allgemeinen Vorteil.

| Dauer | 1 Paar | 4 Paare | 8 Paare | Lernziele | Zentren min. | Zentren max. |
|---|---:|---:|---:|---:|---:|---:|
| Stabil | 458 | 228 | 338 | 4.273 | 124 | 159 |
| Rückkehr | 448 | 171 | 405 | 4.133 | 124 | 159 |
| Umkehr bleibt | 448 | 171 | 405 | 4.133 | 124 | 159 |
| Nichtlinear | 487 | 209 | 328 | 4.288 | 124 | 159 |

Die Dauer legt fest, wann der Kopf aus dem Fehler eines eingefrorenen Angebots lernt. Erst das neunte Prüfpaar liefert unabhängige Rückmeldung zur Wahl zwischen den drei Dauern. Ausstehende Urteile zum Ende der 32. Runde bleiben offen. Lernziele zählen abgeschlossene Kandidatenbewertungen. Die Spanne der Zentren bezieht sich auf jeweils 32 private Bewerter. Anzahl, Gewichte und Positionen der Zentren entwickeln sich im Unterricht. Merkmale, Basisfunktion, Lernregel, mögliche Wartezeiten und äußeres Gütemaß sind vorgegeben.

| Korrektur | Andere Wahl | Besser | Schlechter | Fehlergewinn | Gewonnen | Verloren |
|---|---:|---:|---:|---:|---:|---:|
| Stabil | 483 | 196 | 280 | -0,0034 | 339 | 368 |
| Rückkehr | 440 | 177 | 259 | -0,0067 | 314 | 414 |
| Umkehr bleibt | 398 | 145 | 245 | -0,0046 | 309 | 398 |
| Nichtlinear | 456 | 187 | 263 | 0,0032 | 1.187 | 1.205 |

Auf demselben erreichten Stand, bei gleichem Bonus und identischen bisherigen Wahlen verändert die Korrektur 1.777 Entscheidungen. Auf dem erst danach aufgedeckten Paar sind 705 besser, 1.047 schlechter und 25 gleich. Fehlergewinn ist der mittlere Brier-Fehler der ursprünglichen Wahl abzüglich des Fehlers der korrigierten Wahl unter diesen Änderungen. In der nichtlinearen Lage ist der mittlere Sofortgewinn positiv. Die vollständigen getrennten Verläufe ergeben am Ende dennoch 18 gemeinsame Treffer weniger. Die beiden letzten Spalten vergleichen diese Endverläufe mit Raw.

## K7 · Die wachsende Dauer praktisch prüfen

| Lage | open | capped | eight | all | priced | Brier open |
|---|---:|---:|---:|---:|---:|---:|
| Stabil | 7.459 | +121 (12) | -3 (6) | -85 (5) | +115 (13) | 0,0517 |
| Rückkehr | 7.339 | +19 (6) | -148 (2) | -171 (1) | +11 (8) | 0,0543 |
| Umkehr bleibt | 7.195 | +104 (8) | -83 (3) | -126 (4) | +233 (10) | 0,0718 |
| Nichtlinear | 5.226 | -66 (4) | +240 (8) | +17 (9) | +154 (8) | 0,1473 |

Open darf in Runde n jede Dauer von eins bis n wählen. Capped erlaubt höchstens acht, Eight fordert die letzten acht an, All die gesamte verfügbare Geschichte. Nur Priced belastet jede angeforderte Runde mit dem bisherigen Zeitpreis. Alle fünf Varianten beachten weiterhin erkannte Abschnittsgrenzen. Jede frühere Rückmeldung zu einer damals noch längeren Dauer entspricht dem zu diesem Zeitpunkt vollständigen Verlauf. Das gibt einer neuen Dauer einen Vergleichswert, ohne spätere Daten vorwegzunehmen.

| Rückblick | Über 8 gewählt | Über 8 genutzt | Kontrollfälle | Treffer | Brier |
|---|---:|---:|---:|---:|---:|
| Stabil · open | 221 | 206 | 21.104 | 7.459 | 0,0517 |
| Stabil · priced | 6 | 6 | 8.280 | 7.344 | 0,0551 |
| Stabil · capped | 0 | 0 | 14.156 | 7.338 | 0,0550 |
| Stabil · eight | 0 | 0 | 28.740 | 7.462 | 0,0480 |
| Stabil · all | 768 | 740 | 64.456 | 7.544 | 0,0442 |
| Rückkehr · open | 192 | 90 | 15.644 | 7.339 | 0,0543 |
| Rückkehr · priced | 4 | 4 | 7.644 | 7.328 | 0,0555 |
| Rückkehr · capped | 0 | 0 | 12.392 | 7.320 | 0,0554 |
| Rückkehr · eight | 0 | 0 | 25.240 | 7.487 | 0,0480 |
| Rückkehr · all | 768 | 494 | 45.000 | 7.510 | 0,0458 |
| Umkehr bleibt · open | 213 | 152 | 18.164 | 7.195 | 0,0718 |
| Umkehr bleibt · priced | 4 | 4 | 7.824 | 6.962 | 0,0783 |
| Umkehr bleibt · capped | 0 | 0 | 13.656 | 7.091 | 0,0742 |
| Umkehr bleibt · eight | 0 | 0 | 27.008 | 7.278 | 0,0655 |
| Umkehr bleibt · all | 768 | 618 | 48.968 | 7.321 | 0,0616 |
| Nichtlinear · open | 159 | 96 | 14.600 | 5.226 | 0,1473 |
| Nichtlinear · priced | 4 | 4 | 7.692 | 5.072 | 0,1479 |
| Nichtlinear · capped | 0 | 0 | 11.700 | 5.292 | 0,1469 |
| Nichtlinear · eight | 0 | 0 | 25.112 | 4.986 | 0,1442 |
| Nichtlinear · all | 768 | 576 | 48.912 | 5.209 | 0,1399 |

Open fordert 785 Mal mehr als acht Runden an. Nach dem Abschnittsschnitt bleiben 544 von 4.096 Entscheidungen mit tatsächlich längerem Rückblick. Bei Priced sind es nur 18. Open gewinnt gegenüber Capped in der stabilen Lage 121 Treffer bei zwölf Siegen und verliert beim nichtlinearen Wechsel 66. All liegt in drei Lagen vor Open. Der Wegfall des Zeitpreises bringt in allen vier Lagen positive Summen, in zweien nur acht Startsiege. Es gibt keinen durchgehend überlegenen Rückblick. Die vollständige Bewertung aller alternativen Zeiträume und früheren Köpfe benötigt wachsenden Speicher und Rechenaufwand. Die Zahl neuer Lehrantworten bleibt gleich.

## Wo entstehen die Unterschiede?

| Einzeltreffer | A 25 | B 25 | Beide 25 | A 32 | B 32 | Beide 32 |
|---|---:|---:|---:|---:|---:|---:|
| adaptive − forget · Stabil | -67 | -10 | -78 | -77 | -136 | -207 |
| adaptive − forget · Rückkehr | 1.635 | -10 | 1.489 | 291 | -136 | 151 |
| adaptive − forget · Umkehr bleibt | -75 | -10 | -70 | -128 | -136 | -260 |
| adaptive − forget · Nichtlinear | -61 | -10 | -77 | -135 | -136 | -203 |
| adaptive − forget · Fehlantworten | 112 | 4 | 84 | -81 | -41 | -125 |
| learned − raw · Stabil | 75 | -205 | -128 | 15 | -41 | -29 |
| learned − raw · Rückkehr | 43 | -205 | -122 | -62 | -41 | -100 |
| learned − raw · Umkehr bleibt | 74 | -205 | -107 | -50 | -41 | -89 |
| learned − raw · Nichtlinear | 160 | -205 | 32 | 58 | -41 | -18 |
| open − capped · Stabil | 44 | 30 | 72 | 95 | 34 | 121 |
| open − capped · Rückkehr | 1 | 30 | 28 | -10 | 34 | 19 |
| open − capped · Umkehr bleibt | -46 | 30 | -17 | 89 | 34 | 104 |
| open − capped · Nichtlinear | -81 | 30 | -75 | -92 | 34 | -66 |

Diese ergänzende Auswertung trennt Einzelantworten von gemeinsamen Treffern. Bei Rückkehr gewinnt A mit Archiv nach Runde 32 noch 291 richtige Antworten, während B 136 verliert. Bei bleibender Umkehr verlieren beide Köpfe. Die identischen Differenzen für B in mehreren Lagen folgen aus den identischen privaten Verläufen. Einzelgewinne lassen sich wegen der gemeinsamen Trefferbedingung nicht addieren.

## Weltbildkern, Widerruf und unabhängige Kontrolle

Der Unterricht erstellt nur private Kandidaten. Der Host prüft vor und nach jedem der 48 Starts den vollständigen Ausgangszustand und je 256 Antworten in vier früheren Fächern. Alle 49.152 Vergleiche bleiben unverändert. Die Archive enthalten sämtliche früheren aktiven Stände einschließlich später ersetzter Modelle. Bei Wiederaufnahme bindet der separat gehaltene Beleg den Ausgangszustand, das Protokoll, die Versuchsdaten, das Verfahren, die Revision und den bisherigen Verlauf. Die Kontrolle setzt einen vertrauenswürdigen Host mit intaktem Beleg voraus.

| Entzug | Fälle | Exakt | Dauer | Bonus | Weg | Andere Antworten A |
|---|---:|---:|---:|---:|---:|---:|
| K1–5 · exercise | 80 | 80 | 34 | 47 | 46 | 438 |
| K1–5 · probe | 80 | 80 | 69 | 77 | 95 | 785 |
| K1–5 · check | 80 | 80 | 47 | 46 | 29 | 268 |
| K6 · exercise | 64 | 64 | 30 | 30 | 33 | 505 |
| K6 · probe | 64 | 64 | 26 | 42 | 30 | 435 |
| K6 · check | 64 | 64 | 50 | 65 | 155 | 1.844 |
| K7 · exercise | 64 | 64 | 65 | 39 | 52 | 607 |
| K7 · probe | 64 | 64 | 87 | 62 | 87 | 689 |
| K7 · check | 64 | 64 | 63 | 52 | 36 | 246 |

In Runde 25 verliert A getrennt die erste Übungsantwort, die erste Kontrollantwort oder das nachträgliche Prüfpaar. Dauer, Bonus und Weg zählen abweichende Entscheidungen, die letzte Spalte veränderte Einzelantworten von A am Ende. Alle 624 Wiederaufnahmen ab Runde 24 stimmen exakt mit frischem Unterricht unter demselben Entzug überein. Das schließt die noch offenen Bewertungen und die Gewichte des Bewerters ein. Frühere Stände und B bleiben erhalten. Ein später entzogener Prüffall ändert seine eigene Wahl nicht. Die 1.844 veränderten Antworten nach Entzug eines Prüfpaares in K6 zeigen, wie stark sich dessen Einfluss fortsetzen kann.

## Reproduktion

- [K1–5](evidence/pt11/review11k.json) und [Diagnose](evidence/pt11/audit_review11k.json)
- [K6](evidence/pt11/criterion11k.json) und [Diagnose](evidence/pt11/audit_criterion11k.json)
- [K7](evidence/pt11/open11k.json) und [Diagnose](evidence/pt11/audit_open11k.json)
- [Prüfplanung](../src/vibeweights/policy11k.py), [Bewerter](../src/vibeweights/criterion11k.py), [Unterricht](../scripts/lesson11k.py), [Nachbeobachtung](../scripts/lesson_criterion11k.py) und [GitHub Actions](../.github/workflows/pt11k.yml)

Mit Python 3.12 aus dem Projektverzeichnis ausführen. Die Einzeljournale werden in einem frischen Verzeichnis erzeugt. Ihre Prüfsummen stehen in den Berichten. Die zweite Implementierung beginnt beim eingefrorenen PT11A-Stand, erzeugt die Aufgaben und rechnet die privaten Lernschritte erneut. Sie prüft auch die Entscheidungen nach Entzug. Die Hauptläufe und Diagnosen werden byteweise verglichen. Die Nachrechnung erlaubt kleine numerische Abweichungen bei Fließkommazahlen und verlangt dieselben diskreten Entscheidungen.

```bash
set -eu
export PYTHONPATH=src
python -m unittest discover -s tests -p 'test_*11*.py'
python tests/check_tables11k.py
work=$(mktemp -d)
for trial in review11k criterion11k open11k
do
    report="docs/evidence/pt11/$trial.json"
    python "scripts/trial_$trial.py" --journal-dir "$work/$trial" > "$work/$trial.json"
    cmp "$work/$trial.json" "$report"
    python tests/replay11k.py --journal-dir "$work/$trial" --report "$report"
    python tests/diagnose11k.py --journal-dir "$work/$trial" --report "$report" > "$work/audit_$trial.json"
    cmp "$work/audit_$trial.json" "docs/evidence/pt11/audit_$trial.json"
done
```

## Entscheidung

Der Versuch bleibt in der Vorschule. Keine produktive Übernahme, keine Versetzung und keine Änderung am gemeinsamen Kern. Die Aufgaben sind synthetisch und auf zwei private Köpfe beschränkt. Ein hilfreiches Archiv bei genau dieser Rückkehr belegt keine allgemeine Fähigkeit zum dauerhaften Lernen. Für PT11L ist die nächste Frage, ob jeder Kopf aus späteren Gegenproben lernen kann, wann er einem alten Stand oder dem eigenen Bewerter trauen sollte. Dazu müssen auch die Folgen einer abgelehnten Empfehlung separat beobachtbar bleiben.
