# PT11L · Welche eigenen Empfehlungen verdienen Vertrauen?

21. Dezember 2026 · [PT11K](PT11K_RESULTS.md) · [Lernfähigkeit](LEARNING_CAPACITY.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Der deutlichste Nutzen kommt vom Zugriff auf frühere eigene Bewertungsregeln.** Wenn ein Kopf zwischen allen bisherigen Fassungen und den drei Grundmethoden wählen darf, gewinnt er gegenüber denselben Grundmethoden mit ausschließlich der neuesten Fassung in allen vier Lagen. Nach dem Wechsel zur nichtlinearen Regel sind es 291 zusätzliche gemeinsame Treffer bei elf von 16 Startsiegen. Der Vergleich mit den drei Grundmethoden ohne neue Regeln fällt gemischt aus. Bei der Rückkehr zur vertrauten Regel fehlen 22 Treffer.

**Die erste Vertrauenskorrektur gibt dem Archiv zu oft den Vorzug.** Auf 917 abgeschlossenen Entscheidungen verdrängt ein Archivangebot die direkt gewählte aktuelle Lösung. In der späteren Prüfung ist es 303 Mal besser und 473 Mal schlechter. Der ergänzende Versuch mit selbst gelerntem Einfluss verringert diese Tendenz, ohne die direkte Auswahl durchgehend zu übertreffen.

## Versuch und Leseschlüssel

Vier getrennte Reihen mit je 16 neuen PT11A-Ausgangsmodellen aus spaced96. Die [Pläne für L1–6](https://github.com/Griggelor/VibeWeights/commit/66e0ec539bf0943c9b8c6e0cd02dfe1fb1d17a01) lagen vor der ersten Messung vor. [L7](PT11L_SCALE.md) entstand nach dem ersten Befund zu L1–4 und vor der Auswertung seiner eigenen Starts. Ergebnisse immer innerhalb derselben Reihe vergleichen.

Kopf A behält die lineare Regel, kehrt sie ab Runde 17 um oder wechselt zu einer nichtlinearen Regel. Bei Rückkehr endet die Umkehr nach Runde 24. Bei bleibender Umkehr gilt sie bis zum Ende. Die Köpfe erhalten keine Information zur Lage. Für die beiden Umkehrungen stimmen alle Stände und Wahlprotokolle bis einschließlich Runde 24 überein. Kopf B bearbeitet immer dieselbe zweite Aufgabe und bleibt beim Vergleich dieser Verläufe über alle Runden identisch.

Je Kopf und Runde gibt es vier Übungsantworten und vier Kontrollantworten, bei L5 teilweise zwei zusätzliche Kontrollen. Zwei weitere Antworten werden erst nach der Wahl geöffnet. Der Kopf hält alle angebotenen Modelle fest und misst jeweils drei aufeinanderfolgende Prüfpaare einschließlich des ersten. Daraus lernt er nach der dritten Messung. Die letzten zwei Entscheidungen bleiben am Ende ohne vollständiges Urteil. Instant verwendet nur ein Paar.

Der Host prüft nach Abschluss des Unterrichts die eingefrorenen Stände an je 512 gemeinsamen Aufgaben pro Start. Nur zwei richtige Antworten auf denselben Eingang ergeben einen gemeinsamen Treffer. In den Vergleichstabellen steht nach der Lage die Trefferzahl des Hauptverfahrens nach Runde 32 von maximal 8.192. Danach folgen sein Vorsprung gegenüber dem Spaltennamen und in Klammern die Zahl der Startsiege von 16. Ein Vorteil erfordert positiven Saldo und mindestens neun Siege. Brier bezeichnet den mittleren quadratischen Fehler der beiden Einzelprognosen, kleiner ist besser. Die Regeln sind deskriptiv. Wegen gemeinsamer Starts und identischer Teilverläufe sind die vier Lagen keine unabhängigen Wiederholungen.

## L1 und L2 · Vertrauen in Erinnerungen und den eigenen Bewerter

[Plan L1–4](PT11L_PLAN.md) · Starts 1501–1516. Raw empfiehlt den besten aktuellen Weg aus Beibehalten, Üben, Wachstum und Neustart. Memory sucht den besten früheren privaten Stand. Judge verwendet den wachsenden radialen Bewerter aus K6. Trust beobachtet für jeden Ratgeber, wie stark der spätere Fehler von der ursprünglichen Einschätzung abwich. Ähnliche Situationen und jüngere Erfahrungen zählen stärker.

| Lage | trust | flat | forget | off | only | Brier trust |
|---|---:|---:|---:|---:|---:|---:|
| Stabil | 7.457 | -87 (2) | -80 (2) | +12 (5) | +2 (6) | 0,0462 |
| Rückkehr | 7.390 | -74 (3) | +294 (13) | -11 (2) | -3 (7) | 0,0479 |
| Umkehr bleibt | 7.216 | -194 (1) | -196 (2) | -18 (1) | -30 (9) | 0,0663 |
| Nichtlinear | 4.877 | -101 (4) | -276 (4) | -5 (3) | +181 (10) | 0,1572 |

Flat verwendet bei Memory die Korrektur von Raw. Forget entfernt alle Archivangebote. Off lässt Judge aus der Auswahl weg. Only folgt immer Judge. Trust übertrifft Forget bei der Rückkehr um 294 Treffer bei 13 Siegen. Es verliert in derselben Lage gegen Flat und in allen übrigen Lagen gegen Forget. Das Archiv selbst und die zusätzlich gelernte Bevorzugung sind deshalb getrennt zu bewerten. Der lernende Bewerter zeigt ebenfalls keinen allgemeinen Vorteil.

| Lage | trust | accepted | instant | lock | direct | Brier trust |
|---|---:|---:|---:|---:|---:|---:|
| Stabil | 7.457 | -9 (8) | +17 (8) | -44 (2) | -101 (1) | 0,0462 |
| Rückkehr | 7.390 | +15 (8) | -6 (7) | +34 (5) | -113 (1) | 0,0479 |
| Umkehr bleibt | 7.216 | -53 (7) | -58 (7) | -165 (1) | -194 (2) | 0,0663 |
| Nichtlinear | 4.877 | -37 (6) | +114 (10) | -203 (4) | -115 (3) | 0,1572 |

Accepted korrigiert nur die Zuverlässigkeit des gewählten Ratgebers. Instant verkürzt die Nachbeobachtung. Lock sperrt nach drei aufeinanderfolgenden Verlusten gegen Raw. Direct wählt nach dem Kontrollfehler aller aktuellen und archivierten Angebote. Es liegt am Ende jeder Lage vor Trust.

| Lage | 16 | 24 | 25 | 28 | 32 |
|---|---:|---:|---:|---:|---:|
| Rückkehr · trust | 7.196 | 6.856 | 7.309 | 7.395 | 7.390 |
| Rückkehr · direct | 7.343 | 6.938 | 7.392 | 7.485 | 7.503 |
| Rückkehr · forget | 7.305 | 6.942 | 5.732 | 6.778 | 7.096 |
| Rückkehr · lock | 7.222 | 6.902 | 6.803 | 7.328 | 7.356 |
| Umkehr bleibt · trust | 7.196 | 6.856 | 6.956 | 7.153 | 7.216 |
| Umkehr bleibt · direct | 7.343 | 6.938 | 7.068 | 7.273 | 7.410 |
| Umkehr bleibt · forget | 7.305 | 6.942 | 7.051 | 7.261 | 7.412 |
| Umkehr bleibt · lock | 7.222 | 6.902 | 7.014 | 7.227 | 7.381 |

Direkt nach der Rückkehr gewinnt Trust gegenüber Forget 1.577 gemeinsame Treffer, gegenüber Lock 506. Direct mit Archiv liegt weitere 83 Treffer vor Trust. Bleibt die Umkehr bestehen, erzeugt der fortgesetzte Zugriff auf frühere Angebote keine vergleichbare Erholung.

| Empfehlung | Gewählt | Anderer Weg | Sofort besser | Sofort schlechter | Abgeschlossen | Besser | Schlechter |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stabil · memory | 313 | 313 | 108 | 158 | 290 | 95 | 152 |
| Stabil · judge | 162 | 59 | 30 | 23 | 147 | 28 | 18 |
| Rückkehr · memory | 274 | 274 | 109 | 134 | 254 | 101 | 125 |
| Rückkehr · judge | 206 | 61 | 28 | 29 | 191 | 30 | 21 |
| Umkehr bleibt · memory | 272 | 272 | 100 | 148 | 251 | 87 | 140 |
| Umkehr bleibt · judge | 184 | 32 | 15 | 16 | 171 | 15 | 12 |
| Nichtlinear · memory | 296 | 296 | 115 | 142 | 278 | 100 | 140 |
| Nichtlinear · judge | 164 | 44 | 20 | 22 | 154 | 17 | 20 |

Die Tabelle vergleicht die jeweilige Empfehlung mit Raw auf **demselben erreichten Stand**. Die ersten Vergleiche verwenden das erste unabhängige Prüfpaar, die letzten alle drei Paare. Eine andere Wegbezeichnung kann dasselbe Modell ergeben. Judge gewinnt bei abgeschlossenen Empfehlungen 90 Mal und verliert 71 Mal, Memory gewinnt 383 Mal und verliert 557 Mal. Ein gutes Einzelurteil garantiert keinen besseren Lernverlauf.

## L3 und L4 · Was hätten abgelehnte Empfehlungen gebracht?

| Abgelehnt | Ratschläge | Anderer Weg | Besser | Schlechter | Wahlen mit besserem Angebot |
|---|---:|---:|---:|---:|---:|
| Stabil | 1.888 | 1.421 | 566 | 747 | 424 |
| Rückkehr | 1.888 | 1.375 | 517 | 779 | 389 |
| Umkehr bleibt | 1.888 | 1.375 | 494 | 811 | 372 |
| Nichtlinear | 1.888 | 1.395 | 541 | 766 | 411 |

Unter 7.552 abgelehnten Empfehlungen sind 2.118 später besser als die gewählte. Mehrere Ratgeber können dieselbe Möglichkeit nennen. In 1.596 von 3.840 abgeschlossenen Entscheidungen gab es mindestens ein besseres abgelehntes Angebot. Diese Messung prüft die eingefrorenen Modelle auf späteren Fällen. Wie sich ein vollständiger Lernweg mit einer anderen Wahl entwickelt hätte, zeigen nur die getrennt trainierten Kontrollvarianten.

| Rückkehr | Nach Pause | Fällig | Besser | Schlechter | Nach drei Verlusten | Fällig | Besser | Schlechter |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Stabil | 88 | 76 | 25 | 25 | 229 | 201 | 52 | 81 |
| Rückkehr | 90 | 80 | 26 | 24 | 215 | 189 | 68 | 68 |
| Umkehr bleibt | 78 | 69 | 16 | 22 | 216 | 185 | 52 | 82 |
| Nichtlinear | 109 | 95 | 24 | 36 | 230 | 204 | 57 | 78 |

Ein Ratgeber außer Raw wird 365 Mal nach mindestens einer ausgesetzten Runde erneut gewählt. Unter 320 abgeschlossenen Wiederwahlen sind 91 besser und 107 schlechter als Raw. In den letzten vier Spalten stehen Empfehlungen, die nach drei Verlusten auf dem bisherigen Trust-Verlauf bereits gesperrt wären. Davon sind später 229 besser und 309 schlechter als Raw. Der tatsächlich mit Lock trainierte Verlauf kann sich schon früher unterscheiden. Dauerhafte Sperren vernichten damit einzelne nützliche Optionen. Freies Wiederaufgreifen bringt in dieser Form keinen allgemeinen Vorsprung.

| Gegen Direct | Anderer Weg | Besser | Schlechter | Zu Recall | Besser | Schlechter |
|---|---:|---:|---:|---:|---:|---:|
| Stabil | 310 | 107 | 156 | 262 | 84 | 131 |
| Rückkehr | 258 | 92 | 137 | 216 | 75 | 112 |
| Umkehr bleibt | 258 | 86 | 147 | 227 | 73 | 129 |
| Nichtlinear | 259 | 88 | 131 | 212 | 71 | 101 |

Hier wird nachträglich nur die aktuelle Auswahl mit Direct auf demselben Stand verglichen. 1.085 Mal wechselt die Wegbezeichnung. Bei den 917 Wechseln zu Recall sind 303 besser, 473 schlechter und 141 gleichwertig. In der ersten Notiz zu L7 wurden beim nichtlinearen Wechsel versehentlich alle 88 Verbesserungen statt der 71 Verbesserungen der Teilmenge addiert. Die [Berichtigung](PT11L_SCALE.md) hält die ursprüngliche Zahl und ihren Rechenweg fest.

## L5 · Welche Fragen bringen etwas?

[Fragewahl](PT11L_QUESTIONS.md) · Starts 1521–1536. Die vier aktuellen Lernangebote prognostizieren zwölf bisher unbeantwortete Fälle. Active wählt die zwei mit größter Uneinigkeit, Quiet die zwei mit geringster. Random erhält zwei zufällig gezogene Fälle und None keine zusätzlichen Antworten. Nur die ausgewählten Fragen werden beantwortet.

| Lage | active | random | quiet | none | Brier active |
|---|---:|---:|---:|---:|---:|
| Stabil | 7.565 | -8 (6) | -111 (2) | +18 (9) | 0,0434 |
| Rückkehr | 7.495 | -21 (8) | -155 (4) | +35 (10) | 0,0454 |
| Umkehr bleibt | 7.476 | +18 (10) | -61 (7) | +30 (7) | 0,0585 |
| Nichtlinear | 5.110 | -87 (9) | -76 (6) | +204 (8) | 0,1383 |

| Fragewahl | Zusatzantworten | Varianz Pool | Varianz Auswahl | Treffer | A 9–16 | A 17–24 | A 25–32 | B 9–32 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Stabil · active | 2.048 | 0,0190 | 0,0337 | 7.565 | 0 | 0 | 0 | 0 |
| Stabil · random | 2.048 | 0,0189 | 0,0185 | 7.573 | 0 | 0 | 0 | 0 |
| Stabil · quiet | 2.048 | 0,0188 | 0,0044 | 7.676 | 0 | 0 | 0 | 0 |
| Stabil · none | 0 | – | – | 7.547 | 0 | 0 | 0 | 5 |
| Rückkehr · active | 2.048 | 0,0168 | 0,0305 | 7.495 | 0 | 128 | 0 | 0 |
| Rückkehr · random | 2.048 | 0,0167 | 0,0164 | 7.516 | 0 | 128 | 1 | 0 |
| Rückkehr · quiet | 2.048 | 0,0167 | 0,0038 | 7.650 | 0 | 127 | 1 | 0 |
| Rückkehr · none | 0 | – | – | 7.460 | 0 | 128 | 0 | 5 |
| Umkehr bleibt · active | 2.048 | 0,0153 | 0,0284 | 7.476 | 0 | 128 | 128 | 0 |
| Umkehr bleibt · random | 2.048 | 0,0153 | 0,0149 | 7.458 | 0 | 128 | 128 | 0 |
| Umkehr bleibt · quiet | 2.048 | 0,0153 | 0,0033 | 7.537 | 0 | 127 | 128 | 0 |
| Umkehr bleibt · none | 0 | – | – | 7.446 | 0 | 128 | 128 | 5 |
| Nichtlinear · active | 2.048 | 0,0171 | 0,0309 | 5.110 | 0 | 31 | 58 | 0 |
| Nichtlinear · random | 2.048 | 0,0173 | 0,0171 | 5.197 | 0 | 26 | 27 | 0 |
| Nichtlinear · quiet | 2.048 | 0,0176 | 0,0042 | 5.186 | 0 | 34 | 41 | 0 |
| Nichtlinear · none | 0 | – | – | 4.906 | 0 | 57 | 65 | 5 |

Die letzten vier Spalten zählen Runden mit Widerspruch zur eigenen Referenz aus Runde acht, bei A je Abschnitt bis 128, bei B insgesamt bis 384. Active erreicht tatsächlich deutlich höhere Varianz als im Ausgangsangebot. Bei gleichem Antwortbudget erzielt Quiet dennoch in jeder Lage mehr gemeinsame Treffer. Selbst im stabilen Fall ohne Widerspruchsmeldungen der drei zahlenden Varianten beträgt der Abstand 111 Treffer. Eine bessere Erkennung des Regelwechsels allein erklärt die Unterschiede daher nicht. Ob sich eine Antwort für die spätere Auswahl lohnt, ist eine andere Frage als die nach der größten gegenwärtigen Uneinigkeit.

## L6 · Eigene Bewertungsregeln und ihr tatsächlicher Handlungsspielraum

[Neue Regeln](PT11L_INVENT.md) · Starts 1541–1556. Jeder Kopf lernt bei jedem vollständigen Urteil eine neue Gewichtung aus allen bisher beobachteten Fehlerdifferenzen der Kandidatenpaare. Erst in der nächsten Runde darf diese Fassung mitentscheiden. Ältere Fassungen bleiben unverändert verfügbar. Jeder Ratgeber sammelt eigene spätere Bewertungen.

| Lage | invent | latest | fixed | alone | Brier invent |
|---|---:|---:|---:|---:|---:|
| Stabil | 7.541 | +46 (10) | +30 (8) | +27 (10) | 0,0442 |
| Rückkehr | 7.486 | +6 (9) | -22 (8) | +25 (10) | 0,0459 |
| Umkehr bleibt | 7.359 | +23 (9) | +87 (8) | +20 (10) | 0,0621 |
| Nichtlinear | 4.896 | +291 (11) | +127 (11) | +349 (9) | 0,1513 |

Invent erreicht das Vergleichsziel gegen Latest und gegen Alone in allen vier Lagen. Latest behält als Ergänzung zu den drei Grundmethoden nur die jüngste Fassung, Alone folgt ihr allein. Gegen Fixed mit ausschließlich den Grundmethoden erreicht Invent das Ziel nur in der nichtlinearen Lage. Alle Varianten berechnen dieselben Arten von Gegenproben. Zugriff auf frühere Regeln und deren Erzeugung sind getrennte Entscheidungen.

| Regeln | Erzeugt | Verschieden | Vor Runde 25 | Folgen 25–32 | Gewählt | Eigener Weg |
|---|---:|---:|---:|---:|---:|---:|
| Stabil | 960 | 960 | 704 | 203 | 768 | 121 |
| Rückkehr | 960 | 960 | 704 | 250 | 773 | 127 |
| Umkehr bleibt | 960 | 960 | 704 | 248 | 772 | 129 |
| Nichtlinear | 960 | 960 | 704 | 211 | 750 | 107 |

Pro Kopf und Lage entstehen 30 Gewichtungen. Für 22 davon liegt vor der Wahl in Runde 25 bereits eine Fassung vor. Über die letzten acht Runden erzeugen diese 2.816 verfügbaren Fassungen insgesamt 912 verschiedene Folgen von Empfehlungen, jeweils innerhalb eines Kopfes gezählt. Gleiche Gewichte oder Handlungen in verschiedenen Köpfen und Lagen werden mehrfach gezählt. Die 3.840 erzeugten Fassungen sind folglich keine 3.840 unabhängigen Fähigkeiten.

| Andere Parameter | Gewählt | Abgeschlossen | Besser | Schlechter |
|---|---:|---:|---:|---:|
| Stabil | 98 | 86 | 39 | 47 |
| Rückkehr | 107 | 94 | 48 | 46 |
| Umkehr bleibt | 114 | 100 | 43 | 57 |
| Nichtlinear | 93 | 85 | 45 | 40 |

Bei 484 Wahlen empfiehlt die gewählte neue Regel einen anderen Weg als alle drei Grundmethoden. Bei 412 davon unterscheiden sich auch die Modellparameter von sämtlichen Grundempfehlungen. Bei den übrigen 72 verweisen unterschiedliche Wege auf denselben Stand. Von den 365 vollständig geprüften Änderungen sind 175 besser und 190 schlechter als Raw. Die Auswahl zwischen früheren Fassungen hilft insbesondere nach dem nichtlinearen Wechsel. Neuheit allein liefert kein Gütesignal.

## L7 · Wie stark darf die Vertrauenskorrektur eingreifen?

[Zusatzversuch](PT11L_SCALE.md) · Starts 1561–1576. Für jede abgeschlossene Empfehlung vergleicht der Kopf die ursprünglich erwartete Korrekturdifferenz zu Raw mit der eingetretenen. Scale lernt daraus einen Faktor ohne vorgeschriebene Ober- oder Untergrenze. Bounded schneidet ihn auf das Intervall von null bis eins zu. Trust belässt ihn bei eins, Direct vergleicht unveränderte Kontrollfehler.

| Lage | scale | bounded | trust | direct | Brier scale |
|---|---:|---:|---:|---:|---:|
| Stabil | 7.584 | +2 (2) | +61 (12) | +4 (3) | 0,0411 |
| Rückkehr | 7.490 | +2 (1) | +33 (11) | +5 (2) | 0,0448 |
| Umkehr bleibt | 7.431 | +8 (2) | +51 (11) | +11 (3) | 0,0559 |
| Nichtlinear | 5.184 | -13 (1) | +93 (8) | -59 (1) | 0,1508 |

| Einfluss | Unter 0 | Über 1 | Anders als begrenzt | Fällig | Besser | Schlechter | Anders als direkt¹ | Besser | Schlechter |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Stabil | 431 | 0 | 23 | 21 | 2 | 6 | 41 | 4 | 10 |
| Rückkehr | 405 | 0 | 31 | 29 | 2 | 7 | 44 | 4 | 9 |
| Umkehr bleibt | 412 | 0 | 25 | 23 | 3 | 8 | 36 | 4 | 10 |
| Nichtlinear | 395 | 1 | 36 | 30 | 2 | 7 | 52 | 5 | 9 |

¹ Die letzten drei Spalten betrachten ausschließlich abgeschlossene Vergleiche mit Direct auf demselben Stand. Der Vergleich mit Bounded zählt auch noch offene Wahlen. 1.643 Faktoren sind negativ und einer liegt über eins. Die Anwendung des freien Faktors verändert gegenüber der Begrenzung 115 Wegentscheidungen. Von 103 vollständig beobachteten Unterschieden sind neun besser, 28 schlechter und 66 gleichwertig. Scale liegt in allen vier Summen vor Trust, beim nichtlinearen Wechsel reichen acht Siege jedoch nicht. Gegen Direct bleibt bei diesem Wechsel ein Rückstand von 59 Treffern. Der Versuch zeigt, dass die Köpfe die Vorgabe tatsächlich verlassen können. Der Nutzen der zusätzlichen Freiheit bleibt offen.

## Einzelköpfe und verlorene Antworten

| Runde 32 | Δ A | Δ B | Δ beide | Gewonnen | Verloren |
|---|---:|---:|---:|---:|---:|
| trust − direct · Stabil | -16 | -88 | -101 | 47 | 148 |
| trust − direct · Rückkehr | -27 | -88 | -113 | 78 | 191 |
| trust − direct · Umkehr bleibt | -114 | -88 | -194 | 55 | 249 |
| trust − direct · Nichtlinear | -61 | -88 | -115 | 600 | 715 |
| active − quiet · Stabil | -73 | -36 | -111 | 108 | 219 |
| active − quiet · Rückkehr | -118 | -36 | -155 | 146 | 301 |
| active − quiet · Umkehr bleibt | -24 | -36 | -61 | 151 | 212 |
| active − quiet · Nichtlinear | -45 | -36 | -76 | 1.028 | 1.104 |
| invent − latest · Stabil | 46 | 5 | 46 | 160 | 114 |
| invent − latest · Rückkehr | 6 | 5 | 6 | 149 | 143 |
| invent − latest · Umkehr bleibt | 17 | 5 | 23 | 195 | 172 |
| invent − latest · Nichtlinear | 314 | 5 | 291 | 493 | 202 |
| scale − trust · Stabil | 32 | 31 | 61 | 135 | 74 |
| scale − trust · Rückkehr | 3 | 31 | 33 | 103 | 70 |
| scale − trust · Umkehr bleibt | 19 | 31 | 51 | 108 | 57 |
| scale − trust · Nichtlinear | 76 | 31 | 93 | 393 | 300 |

Der Vorsprung von Invent gegenüber Latest nach dem nichtlinearen Wechsel kommt vor allem von Kopf A. 493 gemeinsame Antworten werden gewonnen und 202 verloren. Kopf B hat dieselbe Aufgabe und dieselben Daten über die vier Lagen. Seine wiederkehrende Differenz darf daher nicht als vier voneinander unabhängige Befunde gelten. Einzelantworten lassen sich wegen der gemeinsamen Trefferbedingung nicht addieren.

## Weltbildkern und Widerruf

Der Host kontrolliert pro Start den vollständigen gemeinsamen Ausgangszustand und 256 frühere Antworten in jedem von vier Fächern. Alle 65.536 Antworten und die Ausgangsmodelle bleiben unverändert. Kein neuer Lernweg darf gemeinsame Gewichte schreiben. Bei Wiederaufnahme werden die Anfangswerte und alle 24 früheren Runden mit den versiegelten Antworten rekonstruiert. Offene Prüfungen, private Korrekturen und Regelversionen werden daraus neu berechnet. Frühere Antworten werden dabei nicht erneut beim Lehrer angefordert. Das Verfahren setzt einen vertrauenswürdigen Host mit intaktem, separat verwahrtem Beleg voraus.

| Entzug | Fälle | Exakt | Ratgeberwechsel | Wegwechsel | Andere Antworten A |
|---|---:|---:|---:|---:|---:|
| L1–4 · exercise | 64 | 64 | 34 | 37 | 552 |
| L1–4 · probe | 64 | 64 | 61 | 64 | 555 |
| L1–4 · check | 64 | 64 | 120 | 69 | 1.160 |
| L5 · exercise | 64 | 64 | 35 | 48 | 355 |
| L5 · probe | 64 | 64 | 36 | 37 | 582 |
| L5 · check | 64 | 64 | 74 | 60 | 242 |
| L5 · extra | 64 | 64 | 14 | 12 | 152 |
| L6 · exercise | 64 | 64 | 37 | 31 | 339 |
| L6 · probe | 64 | 64 | 59 | 53 | 612 |
| L6 · check | 64 | 64 | 367 | 106 | 1.110 |
| L7 · exercise | 64 | 64 | 28 | 18 | 149 |
| L7 · probe | 64 | 64 | 42 | 41 | 272 |
| L7 · check | 64 | 64 | 83 | 5 | 38 |

Jeder Entzug betrifft nur A in Runde 25. Exercise entfernt die erste Übungsantwort, Probe die erste Kontrolle, Check das nachgelagerte Prüfpaar und Extra die erste zusätzlich erfragte Antwort. Jede Zeile vergleicht 64 Wiederaufnahmen mit frischem Unterricht unter demselben Entzug. Alle 832 stimmen exakt überein. Die früheren Stände und Kopf B bleiben erhalten. Entzug eines nachträglichen Prüfpaares macht die drei überlappenden Urteile unbrauchbar. Die gerade getroffene Wahl bleibt unverändert. Der Entzug einer zusätzlichen Antwort ändert die bereits gestellte Frage nicht.

## Reproduktion und Grenzen

- [L1–4](evidence/pt11/trust11l.json) und [Diagnose](evidence/pt11/audit_trust11l.json)
- [L5](evidence/pt11/questions11l.json) und [Diagnose](evidence/pt11/audit_questions11l.json)
- [L6](evidence/pt11/invent11l.json) und [Diagnose](evidence/pt11/audit_invent11l.json)
- [L7](evidence/pt11/scale11l.json) und [Diagnose](evidence/pt11/audit_scale11l.json)
- [Vertrauen und Fragen](../src/vibeweights/trust11l.py), [Regelerzeugung](../src/vibeweights/invent11l.py), [Unterricht](../scripts/lesson11l.py) und [GitHub Actions](../.github/workflows/pt11l.yml)

Python 3.12 aus dem Projektverzeichnis. Die Eingangsmodelle und vollständigen Journale werden neu erzeugt. Die Berichte binden jedes Journal an seine Prüfsumme. Die getrennte Implementierung erzeugt ab den eingefrorenen Ausgangsmodellen die Aufgaben, Gewichte, Entscheidungen und Widerrufe erneut. Sie berechnet beispielsweise die Regelgewichte direkt aus allen Paaren mit Gauß-Jordan, während der Hauptlauf zentrierte Kreuzprodukte und eine Cholesky-Zerlegung nutzt. Fließkommazahlen werden mit Toleranz geprüft, diskrete Entscheidungen exakt. Die Berichte und Diagnosen müssen byteweise übereinstimmen.

```bash
set -eu
export PYTHONPATH=src
python -m unittest discover -s tests -p 'test_*11*.py'
python tests/check_tables11l.py
work=$(mktemp -d)
for trial in trust11l questions11l invent11l scale11l
do
    report="docs/evidence/pt11/$trial.json"
    python "scripts/trial_$trial.py" --journal-dir "$work/$trial" > "$work/$trial.json"
    cmp "$work/$trial.json" "$report"
    python tests/replay11l.py --journal-dir "$work/$trial" --report "$report"
    python tests/diagnose11l.py --journal-dir "$work/$trial" --report "$report" > "$work/audit_$trial.json"
    cmp "$work/audit_$trial.json" "docs/evidence/pt11/audit_$trial.json"
done
```

**Entscheidung.** Keines der sechs vollständigen Vergleichsziele ist in allen jeweils geforderten Kontrollen erreicht. Das Behalten früherer Bewertungsregeln gegenüber Latest und Alone ist der stärkste positive Teilbefund. Die Zahl der Fassungen kann mit dem Unterricht wachsen. Es bleiben eine vorgegebene Funktionsklasse, sieben Merkmale im Versuch, feste Messzeitpunkte und zwei Köpfe auf synthetischen Aufgaben. Das Speichern und Prüfen aller Fassungen kostet zunehmend Zeit und Speicher. Keine produktive Übernahme oder Versetzung.

Für PT11M sollte jeder Kopf untersuchen, wann eine Empfehlung oder eine zusätzliche Frage die spätere Entscheidung tatsächlich verbessert. Dazu lassen sich von demselben Stand aus zwei private Lernverläufe mit identischen Folgeaufgaben vergleichen. Eine abgelehnte Möglichkeit kann später erneut geprüft werden. Der gemeinsame Kern bleibt außerhalb beider Lernverläufe.
