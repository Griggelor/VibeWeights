# PT11J · Wie organisiert ein Kopf sein Lernen?

21. Dezember 2026 · [PT11I](PT11I_RESULTS.md) · [Leitlinie](LEARNING_CAPACITY.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Journal](DEVELOPMENT_LOG.md)

**Ein zuvor verworfener Lernweg kann wieder gewinnen.** In 1.334 erneuten Angeboten nach einer Pause setzt er sich 347-mal durch. Für 298 dieser Entscheidungen liegt eine Prüfung vier Runden später vor. 173-mal ist die wiederentdeckte Alternative dann besser als der damalige Zweitplatzierte.

**Die Köpfe teilen ihren Aufwand noch nicht zuverlässig ein.** Beim Wechsel zur nichtlinearen Regel erreicht die adaptive Auswahl 3.959 gemeinsame Treffer. Die Prüfung von nur zwei Wegen auf je zwölf Beispielen erreicht bei gleichem Vergleichsbudget 4.386. Beim eigentlichen Training hilft Zusatzarbeit in dieser Lage. In einem weiteren Versuch erzielt der Kopfverbund mit freiwilliger Zusatzarbeit 677 gemeinsame Treffer mehr als mit einem einzigen Durchgang. Kehrt die alte Regel zurück, verliert er 283.

**Der Weltbildkern blieb unverändert.** Alle 49.152 kontrollierten Altentscheidungen blieben gleich. Alle 624 Widerrufe einschließlich späterer Bewertungen führen nach Wiederherstellung zum exakt gleichen Archiv wie frisches Training. Keine automatische Übernahme oder Versetzung.

## Was hier erlernt wird

1. **Mehr Alternativen prüfen.** Ein Kopf merkt sich, welche Auswahlbreite in seinen bisherigen Runden erfolgreich war.
2. **Mehr unabhängige Belege einholen.** Bei gleichem Vergleichsbudget kann er weniger Kandidaten auswählen und jeden auf mehr neuen Fällen prüfen.
3. **Zwei Zeithorizonte unterscheiden.** Nach seiner Entscheidung erhält er ein erstes Urteil. Vier Runden später wird der damalige eingefrorene Stand noch einmal auf frischen Fällen geprüft. Es gilt die dann aktuelle Regel.
4. **Frühere Verlierer wieder zulassen.** Ein lange übergangener Weg kann einen Prüfplatz erhalten. Er muss sich auf den heutigen Fällen bewähren.
5. **Erkunden und Bewährtes nutzen.** Ein Bonus für schwach belegte Möglichkeiten konkurriert mit dem früheren Erfolg. Wir vergleichen die Auswahl mit und ohne diesen Anreiz.
6. **Rechenarbeit und zusätzliche Neuronen bewerten.** Ein Kopf kann nach dem ersten Durchgang noch einmal üben, ein privates Neuron trainieren oder den erreichten Stand behalten. Nur die ausgewählte Mehrarbeit wird in J6 und J7 ausgeführt.

Die ersten fünf Punkte betreffen die Wahl unter parallel trainierten privaten Modellen. Der sechste Punkt ändert den Lernverlauf selbst. In den letzten beiden Versuchen wird die Breitenwahl nicht vorgeschaltet. So können wir die Wirkung der Zusatzarbeit getrennt prüfen.

## Gemeinsame Messregeln

Jede Reihe hat 16 eigene neue PT11A-Starts mit spaced96 und je 32 Runden. Alle Verfahren einer Reihe erhalten je Start gekoppelte Aufgaben. Die Lagen innerhalb eines Starts sind daher abhängig. 512 gemeinsame Prüfeingänge pro Start bleiben bis zum Ende von Training und Wiederaufbau gesperrt. Auf ihnen werden die Stände nach 16, 24 und 32 Runden bewertet. Die Tabellen zeigen Abschlusswerte. Ein Treffer verlangt beide richtigen Entscheidungen am selben Eingang, je Lage sind 8.192 möglich. Zahlen in Klammern sind Startsiege. Vorteil bedeutet vorab positiver Saldo und mindestens neun von 16 Startsiegen je Lage. Dies ist ein Arbeitskriterium, kein Signifikanztest. Der Brier-Fehler misst die mittlere quadrierte Abweichung der Wahrscheinlichkeit vom binären Ergebnis. Kleinere Fehler sind besser.

Auf den zulässigen Tankständen aus PT11G gilt für A die lineare Regel 5x−7y+3z > 0 und für B die Regel x+y−z > 0. Bei Rückkehr ist A von Runde 17 bis 24 umgekehrt. Nichtlinear verwendet xy > 0 und yz > 0. Wechsel geht in Runde 17 von den linearen zu den nichtlinearen Regeln über. Fehlantworten verfälscht nur in der ersten Reihe von Runde 13 bis 22 jeweils eine von vier Übungsantworten. Die Köpfe erhalten keine Situationskennung.

## J1 bis J5 · Wofür verwendet ein Kopf 24 Vergleiche?

[Vorabplan](PT11J_PLAN.md) · [Verteiler](../src/vibeweights/strategy11j.py) · [Unterricht](../scripts/lesson11j.py) · [Auswertung](../scripts/trial_strategy11j.py) · [Daten 1301–1316](evidence/pt11/strategy11j.json) · [Nachanalyse](evidence/pt11/review_strategy11j.json)

Der Host trainiert für jede Rolle sechs Wege unabhängig von der Wahl. Er berechnet die Prognosen auf zwölf reservierten Kontrollfällen einmal für alle Strategien. Jeder Kopf legt die Breite fest, bevor die neuen Kontrollantworten vorliegen. Die Rangfolge bekommt nur die bestellten Vergleiche. In der Kostenrechnung sind 24 Vergleiche genau 24 quadrierte Fehler. Bei zwei Wegen sind zwölf verschiedene Antworten zugänglich, bei sechs Wegen vier. Die Versuche messen die Nutzung eines begrenzten Prüfbudgets. Alle Vorhersagen werden im Hintergrund vorbereitet. Eine Einsparung an realer Laufzeit durch weniger Vorhersagen ist damit nicht belegt.

- Adaptive lernt aus den eigenen Urteilen die Prüfbreite und die Rangfolge der Wege. Die Breite erhält die Rückmeldung des Siegers. Die Kandidatenrangfolge erhält die Rückmeldungen der besten zwei. Alle übrigen Urteile stehen nur der getrennten Auswertung und der Weiterentwicklung der Modellbank zur Verfügung.
- Short blendet den zweiten Zeitpunkt für beide Rangfolgen aus. Greedy verzichtet auf Erkundungsbonus und reservierten Wiederkehrplatz.
- Narrow prüft zwei Wege an je zwölf Fällen, Middle drei an acht und Broad sechs an vier. Random zieht die Breite gleichverteilt. Alle vier nutzen die normale Kandidatenrangfolge.
- Full darf alle sechs Wege an je zwölf Fällen prüfen. Es erhält dreimal so viele Fehlerterme wie die anderen Verfahren.

| Lage | adaptive | short | greedy | narrow | middle | broad | random | full |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Stabil | 7.489 | 7.489 | 7.448 | 7.506 | 7.469 | 7.404 | 7.423 | 7.478 |
| Rückkehr | 7.324 | 7.305 | 7.258 | 7.357 | 7.331 | 7.307 | 7.286 | 7.335 |
| Nichtlinear | 4.778 | 4.903 | 4.903 | 5.051 | 4.976 | 4.805 | 4.774 | 5.026 |
| Wechsel | 3.959 | 3.989 | 4.051 | 4.386 | 4.019 | 4.080 | 3.993 | 4.478 |
| Fehlantworten | 7.355 | 7.322 | 7.280 | 7.314 | 7.368 | 7.236 | 7.289 | 7.335 |

| Saldo (Siege) | adaptive − short | adaptive − greedy | adaptive − narrow | adaptive − middle | adaptive − broad | adaptive − random | adaptive − full |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stabil | +0 (2) | +41 (4) | -17 (3) | +20 (2) | +85 (8) | +66 (8) | +11 (4) |
| Rückkehr | +19 (1) | +66 (4) | -33 (3) | -7 (5) | +17 (3) | +38 (5) | -11 (4) |
| Nichtlinear | -125 (5) | -125 (4) | -273 (6) | -198 (6) | -27 (3) | +4 (6) | -248 (5) |
| Wechsel | -30 (6) | -92 (3) | -427 (3) | -60 (6) | -121 (6) | -34 (5) | -519 (1) |
| Fehlantworten | +33 (4) | +75 (8) | +41 (8) | -13 (2) | +119 (9) | +66 (8) | +20 (5) |

Die adaptive Breitenwahl besteht den allgemeinen Vergleich mit den festen Breiten und Random nicht. Auch das spätere Urteil und die Erkundung erreichen ihr jeweiliges Kriterium nicht allgemein. Bei den Fehlantworten besteht Adaptive gegenüber Broad mit 119 zusätzlichen Treffern und neun Startsiegen. Beim Wechsel kostet Adaptive gegenüber Narrow 427 Treffer und gegenüber Full 519. Die direkte Wahl unter wenigen Wegen bewährt sich hier häufiger als die neu gelernte Verteilung des Prüfaufwands.

### Wie oft welche Breite gewählt wurde

Je Lage 1.024 Wahlen von Adaptive. Sofort bezeichnet den mittleren Brier-Fehler auf dem anschließend aufgedeckten Paar. Später misst die eingefrorenen Gewinner auf einem weiteren Paar vier Runden danach. Die letzten vier Runden haben kein solches Urteil. Der Abschlusswert stammt aus der getrennten Prüfung beider zuletzt aktiven Köpfe.

| Lage | 2 × 12 | 3 × 8 | 6 × 4 | Sofort | Später | Abschluss |
|---|---:|---:|---:|---:|---:|---:|
| Stabil | 138 | 621 | 265 | 0,0562 | 0,0595 | 0,0359 |
| Rückkehr | 164 | 459 | 401 | 0,1168 | 0,1755 | 0,0448 |
| Nichtlinear | 388 | 277 | 359 | 0,2095 | 0,2249 | 0,1746 |
| Wechsel | 229 | 537 | 258 | 0,1614 | 0,1976 | 0,2240 |
| Fehlantworten | 138 | 621 | 265 | 0,0704 | 0,0724 | 0,0470 |

Das spätere Urteil misst Haltbarkeit bei der dann geltenden Regel. Während einer Umkehr kann auch eine ursprünglich gute Entscheidung dadurch schlecht aussehen. Eine Gewichtung der beiden Zeitpunkte nach der vermuteten Stabilität der Aufgabe wurde noch nicht gelernt.

### Wiederentdeckung und ihr Preis

Eine Wiederentdeckung verlangt eine frühere Niederlage, mindestens eine Runde ohne Angebot und die spätere Rückkehr auf die Liste. Nach einem Sieg vergleichen wir auf den neuen Paaren mit dem damaligen Zweiten. Ein Gleichstand zählt nicht als Verbesserung.

| Erneute Prüfung | Angebote | Gewählt | Sofort besser | Später geprüft | Später besser |
|---|---:|---:|---:|---:|---:|
| Stabil · adaptive | 191 | 48 | 29 | 40 | 21 |
| Stabil · greedy | 9 | 0 | 0 | 0 | 0 |
| Rückkehr · adaptive | 231 | 52 | 31 | 48 | 30 |
| Rückkehr · greedy | 60 | 9 | 7 | 8 | 6 |
| Nichtlinear · adaptive | 431 | 106 | 56 | 95 | 59 |
| Nichtlinear · greedy | 147 | 23 | 14 | 21 | 8 |
| Wechsel · adaptive | 313 | 88 | 51 | 76 | 45 |
| Wechsel · greedy | 61 | 12 | 9 | 7 | 4 |
| Fehlantworten · adaptive | 168 | 53 | 27 | 39 | 18 |
| Fehlantworten · greedy | 9 | 0 | 0 | 0 | 0 |

Ein konkretes Beispiel liefert Kopf A im Wechselversuch mit Start 1302. Die selbst gebildete Schrittfolge Chain verliert in Runde 19, fehlt in Runde 20 und gewinnt in Runde 21. Gegenüber Fresh sinkt der Fehler auf dem unmittelbaren Paar um 0,04823 und vier Runden später noch um 0,00027. Dieses einzelne Beispiel erklärt den Ablauf. Ob die gesamte Strategie nützt, entscheidet der Vergleich der vollständigen Verläufe.

Die folgenden Angaben zählen nachträglich gemeinsame Treffer, die jeweils ausschließlich Adaptive oder ausschließlich die Kontrolle im Abschlusstest erzielt.

| Adaptive gegen | Gewonnen | Verloren | Saldo |
|---|---:|---:|---:|
| Stabil · broad | 139 | 54 | 85 |
| Fehlantworten · greedy | 226 | 151 | 75 |
| Rückkehr · short | 57 | 38 | 19 |
| Wechsel · narrow | 422 | 849 | -427 |
| Wechsel · full | 358 | 877 | -519 |
| Nichtlinear · narrow | 544 | 817 | -273 |
| Nichtlinear · greedy | 290 | 415 | -125 |

### Was die Alternativen selbst leisten

Once übt einmal und Twice zweimal. Narrow und Wide als **private Modelle** trainieren radiale Neuronen mit Breite 0,35 bzw. 0,8. Der Modellname Narrow bezeichnet hier eine Neuronenbreite. Weiter oben bezeichnet die gleichnamige Auswahlstrategie zwei Prüfplätze. Fresh beginnt in jeder Runde beim Ausgangspaar und übt zweimal auf bis zu vier neuesten Blöcken. Chain bildet wie PT11I7 selbst Folgen aus Wiederholung und den beiden Wachstumsschritten. Es nutzt die später aufgedeckten unmittelbaren Vorteile vollständiger Wege als Schätzung für die Einzelschritte. Die daraus entstehende Folge arbeitet auf ihrem eigenen Zustand.

Die nächste Tabelle zeigt den nachträglichen Abschlusstest, wenn beide Köpfe durchgehend denselben Weg ausgeben würden. Die anderen Wege laufen zur Unterstützung der Bank weiter. Besonders Chain bezieht Hinweise von ihnen.

| Nur dieser Weg | once | twice | narrow | wide | fresh | chain |
|---|---:|---:|---:|---:|---:|---:|
| Stabil | 7.466 | 7.457 | 7.274 | 6.780 | 6.699 | 7.342 |
| Rückkehr | 7.100 | 7.076 | 7.086 | 6.592 | 6.699 | 6.590 |
| Nichtlinear | 4.236 | 4.518 | 5.025 | 3.898 | 2.816 | 4.867 |
| Wechsel | 3.129 | 3.789 | 3.925 | 2.943 | 2.816 | 4.185 |
| Fehlantworten | 7.304 | 7.254 | 7.095 | 6.635 | 6.699 | 7.002 |

Gerundete mittlere Arbeit pro Modellweg und Lauf über beide Rollen. Übungen zählen verarbeitete Trainingsbeispiele einschließlich Wiederholungen. Radialterme zählen die logischen Basisfunktionen im Training einschließlich Nullgewichten. Neu zählt angefügte Neuronen. Archiv zählt private Zahlen in den 32 gespeicherten Zuständen ohne Initialkopie und Metadaten. Die letzten beiden Spalten sind durchschnittliche Fehlerreduktionen gegenüber Once über alle Lagen und Zeitpunkte des jeweiligen Urteils.

| Weg | Übungen | Radialterme | Neu | Archiv | Δ jetzt | Δ später |
|---|---:|---:|---:|---:|---:|---:|
| once | 256 | 0 | 0 | 576 | 0,0000 | 0,0000 |
| twice | 512 | 0 | 0 | 576 | 0,0163 | 0,0112 |
| narrow | 256 | 8.192 | 64 | 6.912 | -0,0231 | -0,0203 |
| wide | 256 | 8.192 | 64 | 6.912 | -0,0253 | -0,0198 |
| fresh | 1.952 | 0 | 0 | 576 | -0,0154 | -0,0130 |
| chain | 1.290 | 21.741 | 97 | 9.693 | 0,0270 | 0,0130 |

Chain verbessert im Mittel beide Fehler und benötigt die meiste radiale Arbeit. Bei Rückkehr liegt es im Abschlusstest 510 Treffer hinter Once. Ein positiver Mittelwert darf die unterschiedlichen Folgen eines Regelwechsels nicht verdecken.

## J6 · Zusatzarbeit tatsächlich zuteilen

[Vorabplan](PT11J_FUNDING.md) · [Bewerter](../src/vibeweights/funding11j.py) · [Unterricht](../scripts/lesson_funding11j.py) · [Auswertung](../scripts/trial_funding11j.py) · [Daten 1321–1336](evidence/pt11/funding11j.json)

Ein privater Kopf übt auf vier Beispielen einmal. Der Zusatz R wiederholt die Übung, G fügt ein radiales Neuron der Breite 0,8 hinzu und trainiert die radialen Gewichte einmal. Eine Pause lässt den ersten Durchgang bestehen. Der Kopf entscheidet vor der Kenntnis der Kontrollantworten. Er vergleicht den finanzierten Zusatz mit dem eingefrorenen Stand nach dem ersten Durchgang, sofort und vier Runden später. Für seine nächste Wahl zählen vor allem jüngere Erfahrungen mit ähnlichem Anfangsfehler. Eine nicht finanzierte Aktion liefert keine erfundene Rückmeldung.

Adaptive verteilt pro Kopf acht Wiederholungen, acht Wachstumsaktionen und 16 Pausen. Fixed wechselt in jeder geraden Runde zwischen Wiederholen und Wachsen, Random mischt dieselben Kontingente. Alle drei haben pro Start über beide Köpfe genau 384 verarbeitete Übungsbeispiele, 16 neue Neuronen und 512 radiale Basisberechnungen im Training. Prognosekosten und Speicherverlauf dürfen sich unterscheiden. Flex wählt in jeder geraden Runde frei zwischen R und G. Repeat nimmt dann immer R und Grow immer G. Base verzichtet vollständig auf Zusatzarbeit. Always wählt in jeder Runde zwischen R und G.

| Lage | adaptive | fixed | random | flex | repeat | grow | base | always |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Stabil | 7.351 | 7.371 | 7.340 | 7.398 | 7.448 | 7.350 | 7.480 | 7.400 |
| Rückkehr | 6.468 | 6.745 | 6.824 | 6.750 | 7.039 | 6.730 | 7.137 | 6.585 |
| Nichtlinear | 4.425 | 4.475 | 4.558 | 4.644 | 4.642 | 4.703 | 4.341 | 4.500 |
| Wechsel | 3.604 | 3.680 | 3.585 | 3.696 | 3.675 | 3.744 | 3.366 | 3.906 |

| Saldo (Siege) | adaptive − fixed | adaptive − random | flex − repeat | flex − grow | flex − base | always − flex |
|---|---:|---:|---:|---:|---:|---:|
| Stabil | -20 (7) | +11 (10) | -50 (4) | +48 (10) | -82 (4) | +2 (8) |
| Rückkehr | -277 (6) | -356 (4) | -289 (2) | +20 (10) | -387 (2) | -165 (6) |
| Nichtlinear | -50 (7) | -133 (8) | +2 (10) | -59 (8) | +303 (11) | -144 (7) |
| Wechsel | -76 (9) | +19 (10) | +21 (7) | -48 (8) | +330 (11) | +210 (10) |

Die gelernte Zeitplanung unterliegt Fixed in allen vier Lagen. Flex schafft gegenüber Base 303 zusätzliche Treffer auf der nichtlinearen Aufgabe und 330 nach dem Wechsel, jeweils mit elf Startsiegen. Bei der Rückkehr zur alten Regel verliert Flex 387. Always bringt gegenüber Flex beim Wechsel 210 zusätzliche Treffer und zehn Startsiege. Bei durchgehend nichtlinearer Aufgabe verliert derselbe Mehraufwand 144 Treffer.

Die Kosten sind hier Summen über 16 Starts der jeweiligen Lage. Übungen enthalten den ersten Durchgang. Die Fehlergewinne vergleichen den tatsächlich bezahlten Zusatz mit dem ersten Durchgang am selben Punkt im Verlauf. Pausen tragen null zum Mittel über alle Runden bei. Für spätere Urteile zählen nur die ersten 28 Entscheidungen pro Kopf.

| Zusatztraining | R | G | Übungen | Radialterme | Δ jetzt | Δ später |
|---|---:|---:|---:|---:|---:|---:|
| Stabil · adaptive | 256 | 256 | 6.144 | 8.192 | -0,0004 | 0,0002 |
| Stabil · flex | 291 | 221 | 6.144 | 6.868 | 0,0003 | 0,0005 |
| Stabil · always | 541 | 483 | 8.192 | 31.316 | 0,0000 | 0,0006 |
| Rückkehr · adaptive | 256 | 256 | 6.144 | 8.192 | 0,0021 | 0,0018 |
| Rückkehr · flex | 314 | 198 | 6.144 | 5.768 | 0,0025 | 0,0006 |
| Rückkehr · always | 565 | 459 | 8.192 | 30.036 | 0,0040 | 0,0020 |
| Nichtlinear · adaptive | 256 | 256 | 6.144 | 8.192 | -0,0005 | 0,0016 |
| Nichtlinear · flex | 266 | 246 | 6.144 | 8.680 | -0,0002 | 0,0012 |
| Nichtlinear · always | 554 | 470 | 8.192 | 32.656 | -0,0004 | 0,0023 |
| Wechsel · adaptive | 256 | 256 | 6.144 | 8.192 | 0,0007 | 0,0022 |
| Wechsel · flex | 270 | 242 | 6.144 | 8.288 | 0,0007 | 0,0019 |
| Wechsel · always | 581 | 443 | 8.192 | 28.612 | 0,0004 | 0,0029 |

Ein aufschlussreicher Fehler zeigt sich bei der Rückkehr. Always senkt durch die Zusatzschritte den unmittelbaren Fehler im Mittel um 0,0040 und vier Runden später um 0,0020. Dennoch erreicht es zum Schluss 552 gemeinsame Treffer weniger als Base. Die kurzen Gegenproben erfassen die langfristigen Folgen der veränderten Lernbahn unvollständig.

## J7 · Freiwillig auf Zusatzarbeit verzichten

[Zusatzplan](PT11J_OPTIONAL.md) · [Auswertung](../scripts/trial_optional11j.py) · [Daten 1341–1356](evidence/pt11/optional11j.json)

Open darf ohne Mindestverbrauch in jeder Runde wählen. Es setzt aus, wenn der beste geschätzte Nutzen einschließlich Erkundungsbonus nicht positiv ist. Cautious vergibt den Bonus nur bei bislang unbelegten Möglichkeiten. Always ist die direkte Kontrolle mit verpflichtendem Zusatz. Flex, Base und Adaptive wie in J6 ändern daneben auch andere Bedingungen. Innerhalb dieser Reihe sind dieselben Starts gekoppelt. Die absoluten Werte der drei Reihen sind wegen der verschiedenen Starts nicht direkt vergleichbar.

| Lage | open | cautious | always | flex | base | adaptive |
|---|---:|---:|---:|---:|---:|---:|
| Stabil | 7.381 | 7.404 | 7.381 | 7.330 | 7.368 | 7.329 |
| Rückkehr | 6.728 | 7.007 | 6.727 | 6.766 | 7.011 | 6.047 |
| Nichtlinear | 4.760 | 4.777 | 4.850 | 4.353 | 4.464 | 4.539 |
| Wechsel | 3.910 | 3.386 | 3.938 | 3.513 | 3.233 | 3.578 |

| Saldo (Siege) | open − always | open − cautious | open − base | open − flex | open − adaptive |
|---|---:|---:|---:|---:|---:|
| Stabil | +0 (0) | -23 (5) | +13 (11) | +51 (11) | +52 (11) |
| Rückkehr | +1 (1) | -279 (6) | -283 (4) | -38 (6) | +681 (13) |
| Nichtlinear | -90 (0) | -17 (5) | +296 (12) | +407 (10) | +221 (10) |
| Wechsel | -28 (0) | +524 (14) | +677 (15) | +397 (12) | +332 (10) |

| Freiwilliger Aufwand | R | G | Pause | Übungen | Radialterme | Brier |
|---|---:|---:|---:|---:|---:|---:|
| Stabil · open | 553 | 471 | 0 | 8.192 | 31.340 | 0,0423 |
| Stabil · cautious | 398 | 180 | 446 | 6.408 | 10.368 | 0,0427 |
| Stabil · always | 553 | 471 | 0 | 8.192 | 31.340 | 0,0423 |
| Rückkehr · open | 613 | 410 | 1 | 8.188 | 24.944 | 0,0790 |
| Rückkehr · cautious | 422 | 193 | 409 | 6.556 | 12.484 | 0,0686 |
| Rückkehr · always | 613 | 411 | 0 | 8.192 | 25.052 | 0,0791 |
| Nichtlinear · open | 587 | 423 | 14 | 8.136 | 26.684 | 0,1848 |
| Nichtlinear · cautious | 212 | 275 | 537 | 6.044 | 19.460 | 0,1873 |
| Nichtlinear · always | 553 | 471 | 0 | 8.192 | 33.052 | 0,1823 |
| Wechsel · open | 588 | 431 | 5 | 8.172 | 28.492 | 0,2238 |
| Wechsel · cautious | 388 | 196 | 440 | 6.432 | 11.984 | 0,2471 |
| Wechsel · always | 587 | 437 | 0 | 8.192 | 29.556 | 0,2222 |

Open nutzt 4.076 der 4.096 möglichen Zusatzschritte. Cautious lässt 1.832 Schritte aus. Gegenüber Cautious bringt fortgesetztes Erkunden nach dem Wechsel 524 Treffer und 14 Startsiege. Bei Rückkehr kostet es 279 Treffer. Gegenüber Always spart Open insgesamt nur 80 Beispielverarbeitungen. Im stabilen Fall spart es keine. Damit scheitern die allgemeinen Kriterien für freiwillige Ausgaben und fortgesetztes Erkunden. Dass Open die frühere Kontingentstrategie in allen vier Lagen schlägt, ist ein ergänzender Befund. Es bezahlt dabei fast doppelt so viele Zusatzschritte.

## Schutz, Wiederaufbau und Grenzen

Die gemeinsame Matrix und alle fünf ursprünglichen Köpfe bleiben beim Unterricht unverändert. Vier Altfächer mit je 256 Fällen in 48 Starts ergeben 49.152 unveränderte Altentscheidungen. Die Prüfung vergleicht zusätzlich den vollständigen gemeinsamen Stand. Der Host hält Belege und erwartete Revision separat. Ein Angreifer, der auch diese ersetzen kann, liegt außerhalb der Prüfung. Die privaten Lernbausteine haben keinen Übernahmepfad in den Weltbildkern. Die lokale Simulation stellt keine Prozessisolation bereit.

J1–5 sichert alle aktiven und inaktiven Modelle sowie die adaptive Wahl. J6 und J7 sichern zusätzlich die Stände vor der bezahlten Zusatzarbeit. Bei A wird getrennt eine Übungsantwort, ein unmittelbares oder ein späteres Urteil widerrufen. Der Wiederaufbau ab Stand 16 bzw. 12 muss mit vollständigem Neutraining exakt übereinstimmen. Frühere Zustände und B bleiben gleich. Eine erst nach der Wahl erhaltene Bewertung darf diese Wahl nicht mehr ändern. Alle 128 für J6 und J7 ausgewählten Quellrunden enthielten einen tatsächlich finanzierten Schritt.

| Entzug | Fälle | Exakt | Breitenwechsel | Andere Wahl | Betroffene Läufe | Andere Antworten A |
|---|---:|---:|---:|---:|---:|---:|
| J1–5 · exercise | 80 | 80 | 81 | 165 | 36 | 1.771 |
| J1–5 · immediate | 80 | 80 | 216 | 318 | 37 | 2.317 |
| J1–5 · delayed | 80 | 80 | 129 | 163 | 17 | 1.433 |
| J6 · exercise | 64 | 64 | – | 78 | 43 | 784 |
| J6 · immediate | 64 | 64 | – | 154 | 33 | 1.186 |
| J6 · delayed | 64 | 64 | – | 32 | 10 | 150 |
| J7 · exercise | 64 | 64 | – | 169 | 57 | 827 |
| J7 · immediate | 64 | 64 | – | 306 | 43 | 1.635 |
| J7 · delayed | 64 | 64 | – | 115 | 29 | 696 |

Alle 624 Wiederaufbauten stimmen exakt. In J1–5 verändert allein der Entzug eines späteren Prüfpaares 129 Breitenentscheidungen und 1.433 abschließende Einzelantworten von A. Die Lernhistorie des Entscheiders gehört damit zur wiederherzustellenden Information.

Die allgemeinen Auswahlfunktionen erlauben weitere Kandidaten, Kontingente und längere Zeiträume. Die Versuche finanzieren zwei Rollen, festgelegte Operationen und 32 Runden. Der Erkundungsbonus, die Gewichtung der zwei Zeithorizonte und die Ähnlichkeit über den ursprünglichen Fehler sind von uns vorgegeben. Die Köpfe lernen ihre Bewertungen innerhalb dieser Regeln. Das selbstständige Erfinden einer neuen Grundoperation ist offen.

## Reproduktion

Die [erste unabhängige Berechnung](../tests/replay11j.py) und die [Berechnung der bezahlten Verläufe](../tests/replay_funding11j.py) starten mit den eingefrorenen PT11A-Modellen und erzeugen die Eingaben, Entscheidungen, privaten Gewichte und Widerrufsfolgen von Neuem. Über die drei Reihen stimmen 1.536 Strategie- und Trainingsverläufe, 98.304 Wahlen, 149.952 private Zustände einschließlich Anfangs- und Vergleichszuständen sowie 1.572.864 einzelne Abschlussentscheidungen überein. Reelle Werte werden mit numerischer Toleranz verglichen. Die größte beobachtete absolute Abweichung der privaten Gewichte blieb unter 2 × 10⁻¹⁴. Der Hauptlauf erzeugt die PT11A-Basen separat erneut. Die vollständigen 208 Journale entstehen beim Ausführen. Ihre Prüfsummen stehen in den Einzeldaten.

[GitHub-Prüfung](../.github/workflows/pt11j.yml) · [Kostenzählung](../scripts/work11j.py) · [Nachanalyse](../tests/diagnose11j.py) · [Tabellenprüfung](../tests/check_tables11j.py)

Python 3.12 im Repository mit je einem leeren Journalverzeichnis.

```bash
set -e
export PYTHONPATH=src
python -m unittest discover -s tests -p 'test_*11*.py'
python tests/check_tables11j.py
out=$(mktemp -d)
for trial in strategy11j funding11j optional11j
do
  dir="$out/$trial"
  ref="docs/evidence/pt11/$trial.json"
  python "scripts/trial_$trial.py" --journal-dir "$dir" > "$out/$trial.json"
  cmp "$out/$trial.json" "$ref"
  replay=tests/replay_funding11j.py
  if [ "$trial" = strategy11j ]; then replay=tests/replay11j.py; fi
  python "$replay" --journal-dir "$dir" --report "$ref"
done
python tests/diagnose11j.py --journal-dir "$out/strategy11j" --report docs/evidence/pt11/strategy11j.json > "$out/review.json"
cmp "$out/review.json" docs/evidence/pt11/review_strategy11j.json
```

**Offen für PT11K.** Zwei Köpfe mit demselben aktuellen Fehler können sehr unterschiedliche Lernbedürfnisse haben. Prüfen, ob ein Kopf aus dem Verlauf seiner Prognosen, Widersprüchen und der Rückkehr bekannter Muster die nötige Dauer einer Gegenprobe und den Wert weiterer Erkundung lernen kann. Zeitweilige Umkehr und dauerhaften Wechsel bis zum ersten unterscheidenden Hinweis identisch halten. Erst danach die Reaktion auf neue Belege bewerten.
