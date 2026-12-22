# PT11AA · Was ein wachsender Schüler aus früheren Fähigkeiten machen kann

22. Dezember 2026 · [Ausgangspunkt #953](https://github.com/Griggelor/VibeWeights/pull/953) · [Sechs Arbeitsaufträge](https://github.com/Griggelor/VibeWeights/blob/c23ae82c8201c0be596394498d23846294440aa2/docs/ACTIVE_ROADMAP.md) · [Plan](PT11AA_PLAN.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Journal](DEVELOPMENT_LOG.md)

**Neu erworbene Fähigkeiten als Bausteine freizugeben hilft in allen 32 Lernlinien.** Der Schüler löst in 112 Lektionen je Linie 102.412 von 114.688 neuen Aufgaben. Darf er neue Wege weiterhin auswählen, aber für spätere Verbindungen nur die anfänglichen Signale nutzen, sind es 100.579. Beim Transfer wächst der Abstand auf 3.157 Treffer. Fast der gesamte Vorteil entsteht bei absichtlich zusammengesetzten Aufgaben. Bei den sechs einfacheren Wirkungen fehlen dem offenen Verfahren zusammen 16 gewöhnliche Treffer.

**Ein guter Gesamtschnitt schützt die Rückkehr nach langer Pause noch nicht.** Der neue Kontextspeicher gewinnt über den Kurs 499 Treffer gegenüber der Wahl nach Prognosefehler. Bei der jeweils ersten Rückkehr nach der Pause verliert er 21. Beim Verdichten verringert eine strenge Rückkehrregel die Verluste auf verdeckten Trennpaaren von 46 auf sieben. Zugleich sinkt die Ersparnis der aktiven Gewichte von 33,12 auf 2,12 Prozent.

**Wissen über einzelne Paare und eine übertragbare Beziehung lassen sich hier unterscheiden.** Im Sprachversuch erkennen zwei Leser alle 384 gelernten Wort-Kontext-Paare. Bei den 128 zurückgehaltenen Paaren löst einer kein einziges, der andere alle. Bei zufälligen Bedeutungen liegen beide nahe am Zufallsniveau. Die strukturierte Aufgabe ist für die zweite Darstellung besonders gut geeignet. Die Grammatik ist vorgegeben.

## Versuchsrahmen

[Herkunft](evidence/pt11/lineage11aa.json) · [Neuaufbau](../scripts/lineage11aa.py) · [Prüfprogramm](../tests/audit11aa.py)

16 wiederaufgebaute PT11Z-Linien 10521–10536 und 16 neue Linien 11521–11536 mit Wurzeln 11101–11116. Die zweite Gruppe hat andere Ausgangsgewichte und Fälle. Beide Gruppen verwenden dieselben Generatoren. Ein wiederholter Vorteil verlangt in jeder Gruppe positive Gesamtdifferenz und mindestens neun strikte Siege. Gleichstände stehen in den Daten. Die Linien sind die Vergleichseinheiten. Wiederholte Anwendungen desselben Schülers zählen nicht als unabhängige Replikationen. Die zahlreichen Vergleiche sind deskriptiv.

Der Hauptkurs verbindet Wachstum, Kontextwahl und Übung in einem Schüler. Ausnahmen, gemeinsames Nutzen von Gewichten und Sprache sind eigene kontrollierte Versuche. Alle beginnen mit derselben geschützten Herkunft je Linie. Die Sprachaufgaben erreichen noch keinen fortlaufenden, frei formulierten Unterricht im wachsenden Schüler. Die Experimente verwenden simulierte Lehrpersonen und kleine private Modelle.

## 1 · Wie findet der Schüler eine Methode wieder?

[Kurs und Auswerter](../scripts/trial_course11aa.py) · [Kontext und Übung](../src/vibeweights/context11aa.py) · [Bisherige Linien](evidence/pt11/course_prior11aa.json) · [Neue Linien](evidence/pt11/course_new11aa.json)

Die ersten und letzten acht Lektionen wechseln zwischen Floor und Mirror. Dazwischen liegen 96 Lektionen mit acht anderen Wirkungen in unterschiedlicher Häufigkeit. Zunächst werden die acht einmal in fester Reihenfolge eingeführt. Dann folgen 88 gemischte Lektionen. Der Schüler sieht weder die Namen noch die Wechsel. Die letzten acht Lektionen beginnen mit Mirror, sodass die Pausen vor der ersten Rückkehr 96 und 98 andere Lektionen betragen.

Wie in [PT11Z](PT11Z_RESULTS.md) entsteht ein binäres Netz mit zwei ursprünglichen Ausgängen. Eine Quelle wird ab ihrer Schwelle aktiv. Dann ändert sich ein Wert um einen vorzeichenbehafteten Schritt. Floor begrenzt das Ergebnis nach unten, Mirror spiegelt oberhalb der Grenze. Reverse kehrt die Schrittrichtung um, Double verdoppelt den Schritt, Raised erhöht die Untergrenze um fünf, Anchor verwendet die absolute Zielmarke 14. Geprüft wird in PT11AA die binäre Zielentscheidung. PT11Z verlangte zugleich die korrekte Aktivierung. Die Trefferquoten beider Kurse sind daher nicht direkt vergleichbar.

Zu den sieben Weltgrößen treten zwei unabhängig normalverteilte Zahlen a und b. Match prüft, ob die Reverse-Antwort mit a > b übereinstimmt. Switch verlangt bei positivem a die Anchor-Antwort und sonst Raised. Agree fragt, ob Reverse und Anchor übereinstimmen. Window prüft die Übereinstimmung von Mirror mit der Aussage, dass der Betrag von a unter 0,7 liegt. Diese letzte Beziehung hat zwei Grenzen und ist mit einer einzelnen linearen Trennfläche unzureichend beschrieben.

### Erinnern und Nachfragen

Acht für die Linie feste Eingaben bilden einen gemeinsamen Bezug. Der Schüler erhält in jeder Lektion neue Antworten darauf. Er schätzt die Fehlerrate jedes Weges aus früheren Lektionen mit ähnlichen acht Antworten. Eine weitere abweichende Antwort multipliziert das Gewicht einer Erinnerung mit exp(−2). Jeder Weg sammelt erst ab seiner Entstehung Erfahrung. Bei Gesamtgewicht M erhält die erinnerte Fehlerrate den Anteil 0,7 M / (1 + M). Der restliche Anteil kommt aus der aktuellen Wahlregel.

Aus 64 frischen Angeboten wählt der Schüler vier Fragen, bei denen sich der vorläufig beste Weg und aussichtsreiche Alternativen stark unterscheiden. Danach entscheidet er anhand aller zwölf Antworten. Auf 24 getrennten Folgefällen erhält er erst nach der Entscheidung die tatsächlichen Antworten. Er kann die Fehler aller damals verfügbaren Wege vergleichen. Kein Prüfergebnis trainiert den Schüler. Der Ausbau des Bestands in Abschnitt 2 ist in allen Wahlvarianten identisch. Bei Unterrichtsterminen stehen die neuen Wege für die zwölf Fragen bereits zur Verfügung.

| Wahl | Bekannt | Neu | Transfer | Erste Rückkehr | Schlussblock | Speicher |
|:--|--:|--:|--:|--:|--:|--:|
| memory | 76.937 | 102.412 | 101.002 | 1.931 | 7.806 | 9.255.949 |
| brier | 76.442 | 101.913 | 100.425 | 1.952 | 7.829 | 9.258.178 |
| neural | 76.444 | 101.879 | 100.380 | 1.951 | 7.816 | 9.258.780 |
| hybrid | 76.707 | 102.229 | 100.746 | 1.903 | 7.721 | 9.255.966 |
| random | 76.013 | 101.376 | 99.612 | 1.872 | 7.554 | 9.274.281 |
| fresh | 76.247 | 101.569 | 99.717 | 1.971 | 7.827 | 9.257.843 |

Bekannt zählt 86.016 bestätigte Folgefälle mit der damaligen Wahl und dem abschließenden privaten Korrekturwert. Die ursprünglichen Vorhersagen der einmal aufgenommenen Wege bleiben fest. Dieser Wert prüft die Anwendung bei bekannter Wahl. Die erneute Auswahl nach einer Pause ist eine eigene Prüfung. Neu und Transfer umfassen je 114.688 Fälle, die erste Rückkehr beider Fächer zusammen 2.048 und der gesamte Schlussblock 8.192. Der Schlussblock enthält die erste Rückkehr. Speicher zählt die Länge des serialisierten Kontextzustands in Bytes über alle Linien einschließlich früherer Bewertungen, Wahlgewichte und Übungshinweise. Die mitlaufende neuronale Kontrollrechnung bleibt auch in den Vergleichswegen vorhanden.

- **memory** verbindet die früheren Fehler mit der mittleren quadratischen Abweichung auf den aktuellen Hinweisen. **brier** verwendet nur diese Abweichung. **neural** korrigiert sie mittels des [PT11Z-Netzes](../src/vibeweights/routing11z.py). **hybrid** verbindet diese neuronale Bewertung mit den Erinnerungen.
- **random** verwendet dieselben acht wiederkehrenden Eingaben und denselben Kontext wie memory, fragt viermal zufällig nach. **fresh** entspricht brier mit acht frischen statt wiederkehrenden Eingaben. Die Verwendung gleicher Bezugspunkte trägt selbst zum Ergebnis bei.
- Gegen brier gewinnt memory bei neuen Fällen in zehn und elf Linien der beiden Gruppen. Beim Transfer sind es acht und elf. Nur für neue Fälle erfüllt der Unterschied die Vergleichsregel. Gegenüber zufälligen Rückfragen gewinnt memory 1.036 neue und 1.390 veränderte Anwendungen. Gegenüber den frischen Hinweisen ist der Vorteil im Gesamtverlauf positiv, bei der ersten Rückkehr erreichen frische Hinweise aber 40 Treffer mehr.
- Der Auswerter könnte im Nachhinein je Lektion einen einzigen besten Weg bestimmen. Das ergäbe 104.740 neue Treffer und 1.995 bei der ersten Rückkehr. Die Differenz von 64 Treffern zur Kontextwahl bei der Rückkehr liegt daher innerhalb der vorhandenen Fähigkeiten. Der Schüler kennt diese nachträgliche Wahl nicht.

## 2 · Können neue Experten selbst Bestandteile weiterer Fähigkeiten werden?

[Suche, neuronale Anpassung und Aufbau](../src/vibeweights/composition11aa.py)

An 19 festen Terminen je Linie erhält der Schüler 192 Trainings- und 64 getrennte Auswahlfälle. Es sind die Lektionen 9 bis 16 und danach jede achte ab Lektion 21 bis einschließlich 101. Die Reihenfolge und der Umfang des Zusatzunterrichts sind vorgegeben. Der Schüler entscheidet selbst, welches Angebot er annimmt oder ob er alle verwirft. Der quadratische Fehler auf den Auswahlfällen muss den besten verfügbaren Weg um mehr als 0,005 unterschreiten. Eine Aufnahme erzwingt keinen Einsatz. Spätere Änderungen greifen ausschließlich auf frühere Bausteine zu, wodurch keine zyklischen Abhängigkeiten entstehen.

Zu Beginn stehen zweimal 48 innere Einheiten, vier Hilfsprognosen und zwei frühere Ausgänge zur Verfügung. Jeder neue Weg ergänzt ein weiteres Signal. Vor der Suche wird die Reihenfolge gemischt. Der Schüler erhält keine Kennung für den gesuchten Bestandteil.

1. **single und pair** untersuchen die Vorzeichen eines oder zweier Signale. Aus ihren Zusammenhängen mit dem zentrierten Ziel und dessen Produkten mit a und b werden je zwölf Kandidaten ausgewählt. Anschließend lernt ein logistischer Ausgang mit den ausgewählten Signalen, deren Wechselwirkungen und beiden Koordinaten. Im offenen Lauf werden insgesamt 3.686.458 Einzel- und Paarmöglichkeiten vorgeprüft. Davon werden pro Termin 24 tatsächlich angepasst.
2. **short und long** lernen Verbindungen von allen verfügbaren kontinuierlichen Signalen und neun Rohwerten zu zwölf tanh-Einheiten. Nach 60 Schritten wird derselbe Zustand bis Schritt 360 weitertrainiert. Beide Stände treten an.
3. **expert** lernt mit derselben Zahl innerer Einheiten 360 Schritte ausschließlich aus den neun Rohwerten. Auch ohne geeignete alte Signale kann ein neuer Weg entstehen. Die hier gewählten Budgets und Vorschlagsarten sind Versuchsparameter.

### Gleicher Unterricht, andere Möglichkeiten zur Wiederverwendung

| Ausbau | Bekannt | Neu | Transfer | Kandidaten | Aufnahmen | Bytes |
|:--|--:|--:|--:|--:|--:|--:|
| open | 76.937 | 102.412 | 101.002 | 16.416 | 448 | 3.372.728 |
| frozen | 75.422 | 100.579 | 97.845 | 16.416 | 424 | 3.435.416 |
| one | 71.209 | 95.068 | 88.549 | 7.296 | 400 | 22.400 |
| nets | 72.280 | 96.477 | 93.671 | 1.824 | 393 | 5.103.024 |

Bei **open** darf auch jede private Ergänzung künftig als Eingang dienen. **frozen** hält alle Ergänzungen zur Anwendung verfügbar, beschränkt spätere Bausteine auf die ursprünglichen 102 Signale. Beide bilden dieselbe Zahl von Kandidaten aus. Breite und Rechenzeit der Suche unterscheiden sich. **one** verwendet nur die zwölf Einzelvorschläge einschließlich späterer Signale. **nets** lässt die beiden neuronalen Laufzeiten und den eigenen Experten zu. Alle vier benutzen memory. Die Bytes zählen aktive Ergänzungen mit Normierung, Gewichten und Verweisen als 64-Bit-Werte. Stammnetz, Kontext, temporäre Suchfelder und Archiv kommen dazu.

Im offenen Verlauf entstehen zwölf bis 17 Ergänzungen je Linie. 321 der 448 Ergänzungen werden sofort gewählt. 2.610-mal setzt der Schüler einen früheren Zuwachs ein. Unter den 200 aufgenommenen einfachen Einzel- und Paarverbindungen nutzen 171 mindestens einen inzwischen entstandenen Weg. 40 der 159 Paare bestehen sogar aus zwei neuen Wegen. Die 171 Verbindungen werden in 718 späteren Lektionen verwendet. Diese Zählung belegt benutzte Verweise. Eine einzelne Verbindung kann mathematisch redundant sein. Der Vergleich mit frozen prüft den Nutzen der gesamten Freigabe.

| Wirkung | Fälle je Prüfung | Offen | Ohne neue Bausteine | Transfer offen | Transfer ohne |
|:--|--:|--:|--:|--:|--:|
| floor | 8.192 | 7.881 | 7.885 | 7.863 | 7.871 |
| mirror | 8.192 | 7.848 | 7.885 | 7.848 | 7.885 |
| reverse | 19.456 | 18.357 | 18.336 | 18.010 | 17.975 |
| anchor | 15.360 | 13.996 | 14.041 | 14.672 | 14.663 |
| raised | 13.312 | 12.603 | 12.566 | 12.477 | 12.354 |
| double | 9.216 | 8.496 | 8.484 | 8.247 | 8.290 |
| match | 15.360 | 13.833 | 12.892 | 13.699 | 13.041 |
| switch | 11.264 | 9.133 | 9.079 | 8.322 | 8.263 |
| agree | 8.192 | 6.889 | 6.250 | 6.560 | 4.513 |
| window | 6.144 | 3.376 | 3.161 | 3.304 | 2.990 |

**Der Vorteil hängt von der Aufgabe ab.** Match und Agree erklären zusammen 1.580 der 1.833 zusätzlichen gewöhnlichen Treffer. Auf den vier zusammengesetzten Aufgaben gewinnt open 1.849, auf den übrigen fehlen 16. Bei Window gelingen nur 3.376 von 6.144 neuen Fällen. Ein breiter Bestand löst die Suche nach einer geeigneten Darstellung für zwei Grenzen noch nicht. Beim Transfer werden dieselben 32 frischen Eingaben je Lektion abwechselnd um 15 in beide Richtungen verschoben, beide neuen Größen mit 1,8 multipliziert und alle Ziele neu berechnet. Bei Anchor und Window kann sich gerade dadurch die richtige Antwort ändern. Die beiden Prüfungen sind miteinander verbunden.

### Gleicher Bestand und direkter Vergleich der Kandidaten

| Kandidat | Neu | Transfer | Gewählt | Aufgenommen |
|:--|--:|--:|--:|--:|
| single | 16.522 | 15.715 | 68 | 41 |
| pair | 16.692 | 16.043 | 201 | 159 |
| short | 16.284 | 15.559 | 79 | 51 |
| long | 16.653 | 16.045 | 244 | 185 |
| expert | 14.752 | 14.239 | 16 | 12 |

Je Spalte 608 Termine mit je 32 Aufgaben, also 19.456 Anwendungen. Pro Familie tritt der anhand der Auswahlfälle beste Kandidat an. Gewählt bedeutet niedrigster Auswahlfehler unter den Vorschlägen. Aufgenommen setzt zusätzlich einen Vorsprung auf die vorhandenen Wege voraus. Das längere neuronale Lernen gewinnt 369 neue und 486 veränderte Fälle gegenüber dem Zwischenstand. Bei veränderten Fällen unterscheiden sich der lange Lauf und der Paarvorschlag zusammen um zwei Treffer. Ein pauschaler Vorrang einer Familie lässt sich daraus nicht ableiten.

## 3 · Wie lässt sich eine Ausnahme eingrenzen?

[Erster Versuch](../scripts/trial_exceptions11aa.py) · [Schwelle und Rückfragen](../src/vibeweights/exceptions11aa.py) · [Daten](evidence/pt11/exceptions11aa.json) · [Zusatzplan](PT11AA_COUNTER.md) · [Zwei Bedingungen](../src/vibeweights/counter11aa.py) · [Gegenprobe](../scripts/trial_counter11aa.py) · [Zusatzdaten](evidence/pt11/counter11aa.json)

Eine neue simulierte Ausnahme kehrt bei aktiver Quelle ab 45 die Floor-Antwort um. Sie unterscheidet sich von der Ausnahme mit konstanter Zielmarke in PT11Z. Ein zusätzliches Bit meldet zunächst exakt, ob die Quelle mindestens 45 beträgt. Es enthält keine Information darüber, ob die Quelle aktiv ist. Die spätere Prüfung kehrt nur dieses Bit um. Der Schüler erhält weder die Grenze noch die Regel. Die unveränderte Floor-Prognose löst 39 von 1.432 Ausnahmefällen und 14.447 von 14.952 stabilen Fällen.

Nach 48 gemeinsamen Fällen sucht der Schüler eine Teilmenge, in der das Umkehren der bisherigen Prognose die Trefferzahl erhöht. Die Kandidaten sind Schwellen zwischen beobachteten Werten. Danach fordert er 32 von 512 Angeboten zufällig oder möglichst nah an beiden Seiten der vermuteten Grenze an. Fehlt eine Vermutung, wählt er zufällig. Nach erneuter Anpassung folgen 32 getrennte Bestätigungen aus 192 Angeboten. Erst zwei zusätzliche Treffer auf diesen Fällen erlauben die private Ausnahme. Jede Variante kostet 112 Antworten je Linie.

| Frage | Bedingungen | Freigaben | Selten | Stabil | Selten umgekehrt | Stabil umgekehrt |
|:--|--:|--:|--:|--:|--:|--:|
| random | initial | 19 | 676 | 14.106 | 566 | 12.960 |
| random | single_natural | 18 | 648 | 14.117 | 538 | 12.971 |
| random | single_intervention | 15 | 538 | 14.194 | 538 | 14.194 |
| random | pair_natural | 24 | 975 | 14.325 | 858 | 13.661 |
| random | pair_intervention | 22 | 908 | 14.330 | 858 | 14.125 |
| boundary | initial | 20 | 664 | 14.117 | 585 | 13.372 |
| boundary | single_natural | 18 | 599 | 14.164 | 520 | 13.419 |
| boundary | single_intervention | 16 | 520 | 14.224 | 520 | 14.224 |
| boundary | pair_natural | 28 | 1.175 | 14.370 | 1.000 | 13.563 |
| boundary | pair_intervention | 25 | 1.036 | 14.373 | 1.000 | 14.192 |

**initial** ist der erste Versuch. Die beiden rechten Spalten messen dieselben Fälle mit umgekehrtem Hinweis. Bei gezielten Fragen steigen die seltenen Erfolge zunächst um 625. Auf stabilen Fällen fehlen 330. Nach Umkehr fehlen sogar 1.075. In diesem Versuch gewinnen gezielte Fragen gegenüber Zufall bei seltenen Fällen nicht verlässlich.

Die **Zusatzprüfung** verwendet die gleichen Fragen. Zu den Rohmerkmalen kommen die beiden früheren Prognosen und der kontinuierliche Hilfsausgang zur Aktivierung. Diese Auswahl ist ein Entwurf des Versuchsleiters. Single prüft eine Bedingung, pair lässt auch zwei gemeinsam erforderliche Bedingungen auf verschiedenen Größen zu. Für die Kombination werden bis zu 16 Schwellen je Größe vorgeprüft. Der einzelne beste Schnitt steht weiterhin zur Verfügung. Die erste Bedingung bestimmt die Auswahl der Bestätigungsfälle. Die Fälle können daher zwischen single und pair abweichen.

Natural und intervention nutzen je Kandidat dieselben 32 Bestätigungsfälle. Im zweiten Fall setzt der Lehrer das zusätzliche Bit in zufälliger Reihenfolge je 16-mal auf null und eins. Die richtigen Antworten bleiben gleich. Der Schüler kann eine Regel zurückweisen, die von diesem Hinweis abhängt. Er entdeckt die manipulierbare Größe noch nicht selbst.

Bei gezielten Fragen löst pair mit Eingriff nach Umkehr 1.000 seltene und 14.192 stabile Fälle. Gegenüber dem unveränderten Stand gewinnt es bei seltenen Fällen 986 und verliert 25. Bei stabilen gewinnt es zwölf und verliert 267. Gegenüber pair ohne Eingriff gewinnt es 629 stabile Treffer bei unverändert 1.000 seltenen Treffern. Der Eingriff kostet im ursprünglichen Umfeld 139 seltene Erfolge. Die 629 zusätzlichen Treffer stammen aus nur drei Linien. Der Schutz ist unvollständig.

## 4 · Was leisten Üben und Verdichten im Traum?

[Übungsverläufe](../scripts/trial_practice11aa.py) · [Daten](evidence/pt11/practice11aa.json)

Wir bauen den offenen Kurs erneut auf und gleichen alle Wege sowie die Referenz ohne Übung mit hybrid ab. Der neuronale Teil dieser Wahl kann aus den späteren 24 Antworten nachlernen. Alle Verläufe lernen regulär nach jeder Lektion. Zusätzliche Übung benötigt keine neuen Antworten. Die Bestände und Unterrichtstermine bleiben fest. Die Fragen und die gewählten Wege dürfen sich ändern.

| Übung | Bekannt | Neu | Transfer | Verschiedene Lektionen |
|:--|--:|--:|--:|--:|
| none | 76.707 | 102.229 | 100.746 | 0 |
| choice | 76.479 | 101.927 | 100.327 | 3.584 |
| batch | 76.474 | 101.927 | 100.319 | 3.584 |
| hard | 76.382 | 101.815 | 100.133 | 1.861 |
| apply | 76.771 | 102.207 | 100.773 | 3.584 |

- **choice** wiederholt das Lernen der relativen Fehler aller damals verfügbaren Wege einmal nach jeder Lektion. **batch** wiederholt exakt dieselben Einträge in derselben Reihenfolge, gesammelt zu viert nach jeder vierten Lektion. Auf neuen Fällen ist die Summe gleich. Beim Transfer unterscheiden sie sich um acht Treffer.
- **hard** zieht beim gleichen Lernziel nach jeder Lektion den größten bestätigten Fehler der damaligen Wahl geteilt durch eins plus die Zahl früherer Übungen vor. Die 3.584 Schritte erreichen nur 1.861 verschiedene Lektionen. Choice gewinnt im Transfer 194 Treffer gegenüber hard. Gegenüber dem Verzicht auf zusätzliches Üben verliert choice 302 neue und 419 veränderte Anwendungen.
- **apply** ändert nach jeder Lektion einen privaten additiven Korrekturwert für den auf den Folgefällen besten Weg. Der Schritt verwendet den mittleren Vorhersagefehler, begrenzt den Wert auf ±0,2 und lässt die Ursprungsgewichte unberührt. Gegen none fehlen 22 neue Treffer und 27 veränderte kommen hinzu. Gleiche Zahl an Übungsschritten bedeutet hier unterschiedliche Rechenarbeit. Die Ergebnisse begründen keine automatische Wiederholung.

### Vor dem Teilen besonders gefährdete Fälle prüfen

[Versuch](../scripts/trial_compact11aa.py) · [Rückkehr je Experte](../src/vibeweights/compact11aa.py) · [Daten](evidence/pt11/compact11aa.json)

Ein separater Kurs wie in PT11Z liefert in acht Lektionen neun vollständige Stände je Linie. Pro Lektion entstehen 64 Paare mit veränderter Richtung oder Grenze. Active wählt acht besonders empfindliche Paare, random_guard acht zufällige. Beide kosten 128 zusätzliche Antworten pro Linie. Nach dem vorläufigen Teilen prüfen wir **jeden** Experten gegen sämtliche sichtbaren Lektionen und Gegenbeispiele. Wenn er eigene Erfolge verliert, holen wir zunächst einzelne Gewichtsgruppen zurück. Falls nötig, wird der ganze Experte wiederhergestellt.

| Variante | Gewichte | Indizes | Paare | Verlust | Gewinn |
|:--|--:|--:|--:|--:|--:|
| full | 3.453.696 | 0 | 124 | 0 | 0 |
| neutral | 2.309.984 | 5.760 | 106 | 46 | 28 |
| active | 3.380.536 | 5.760 | 123 | 7 | 6 |
| random_guard | 3.189.536 | 5.760 | 117 | 16 | 9 |
| budget | 3.153.896 | 0 | 119 | 14 | 9 |

Full ist der vollständige Bestand. Neutral nutzt die üblichen Kontrollen ohne diese zusätzlichen Gegenbeispiele und Rücknahmen. Budget zieht ganze Experten zufällig innerhalb des Gewichtsbudgets von active. Gewichte und Verwaltungsindizes stehen in Bytes. Das vollständig erhaltene Archiv belegt zusätzlich 3.453.696 Parameterbytes. Die Auswertung umfasst insgesamt 2.048 verdeckte Trennpaare von Floor und Mirror. Beide Entscheidungen eines Paares müssen stimmen. Die Wahl erfolgt nach Prognosefehler auf 64 Hinweisen. Dieser Test prüft schwierige Unterscheidungen, die bereits der vollständige Bestand oft verfehlt.

Active holt bei 86 Experten Gewichte zurück. Die sieben verlorenen und sechs neu gelösten Paare zeigen, wie viel eine nahezu gleiche Endsumme verdeckt. Für die sechs zusätzlichen Erfolge gegenüber random_guard sind zugleich mehr Gewichte aktiv. Der Vorteil erfüllt die Vergleichsregel nicht. Eine kalte Rückkehr erzielt auf allen Prüfungen wieder exakt die Antworten des vollständigen Bestands.

## 5 · Einzelwissen, Methodenwahl und Anwendung in sprachlichem Unterricht

[Sprachspeicher](../src/vibeweights/language11aa.py) · [Versuch](../scripts/trial_language11aa.py) · [Daten](evidence/pt11/language11aa.json)

### Ausdrückliche Bestätigung einer Bedeutung

Über 80 Lektionen je Linie lernt ein privater Zählspeicher für vier Kontexte die Verknüpfungen einzelner Wörter mit Floor oder Mirror. Dasselbe mehrdeutige Wort kann je nach Kontext die andere Methode bedeuten. 160 Bestätigungen je Linie. Zwei Wörter werden getrennt gelernt und für die Entscheidung zusammen abgefragt. Es gibt acht verschiedene wiederkehrende Wortpaare je Linie. Die 2.560 Prüfungen entsprechen somit wiederholten Abfragen. Eine unbekannte Zuordnung führt zur Enthaltung.

| Prüfung | Fälle | Richtig | Falsch | Offen |
|:--|--:|--:|--:|--:|
| fact | 2.560 | 2.560 | 0 | 0 |
| method | 2.560 | 2.560 | 0 | 0 |
| missing | 2.560 | 0 | 0 | 2.560 |
| new_combination | 81.920 | 79.254 | 2.666 | 0 |
| question | 2.534 | 2.368 | 166 | 0 |
| question_random | 2.534 | 2.490 | 44 | 0 |
| single_missing | 2.560 | 0 | 0 | 2.560 |
| single_swapped | 2.560 | 0 | 2.560 | 0 |
| swapped | 2.560 | 0 | 0 | 2.560 |
| unknown | 2.560 | 0 | 0 | 2.560 |

Fact fragt einen einzelnen bestätigten Begriff ab, method beide zusammen. New_combination prüft mit dieser Wahl 32 neue Weltfälle pro Lektion. Bei fehlendem oder vertauschtem Kontext fehlt mindestens ein Eintrag für das Wortpaar. Beim isolierten mehrdeutigen Wort führt der vertauschte Kontext dagegen zur falschen Wahl. Diese Kennzahlen sind stark durch die Abstimmungsregel bestimmt.

Wo sich die beiden Prognosen unter 16 Angeboten unterscheiden, erhält der Schüler eine Zusatzantwort. Die gezielte Frage wählt den ersten Unterschied. Bei Zufall bleibt bei einem nicht trennenden Ergebnis die frühere Wahl erhalten. Hier war diese bereits richtig. Blindes Umschalten aufgrund einer einzelnen Antwort kostet beim gezielten Fragen 166 richtige Zuordnungen. Fehler des zutreffenden Experten können einen scheinbar eindeutigen Hinweis zugunsten des anderen liefern.

### Lernen aus den Folgen einer Wahl

Jetzt entfallen die Methodenbestätigungen. In 64 Lektionen erhält der Leser je 16 Zielantworten und die beiden weichen Vorhersagen des ursprünglichen Schülers. Eine logistische Gewichtung lernt, welcher der zwei Ausgänge das beobachtete Ergebnis wahrscheinlicher macht. Die Merkmale sind ein Grundwert, Wort, Kontext und die gemeinsam beobachtete Kombination. Der Unterricht umfasst zwölf der sechzehn Paare von vier Ortsbezeichnungen und vier Verben. Die vier Diagonalpaare bleiben vollständig verborgen.

| Prüfung | Fälle | Richtig | Falsch | Offen |
|:--|--:|--:|--:|--:|
| application | 16.384 | 7.616 | 864 | 7.904 |
| known_form | 384 | 177 | 16 | 191 |
| missing_context | 512 | 0 | 0 | 512 |
| new_context_combination | 128 | 0 | 72 | 56 |
| new_form | 384 | 177 | 16 | 191 |
| question_random | 512 | 113 | 7 | 392 |
| question_targeted | 512 | 484 | 28 | 0 |
| swapped_context | 512 | 114 | 151 | 247 |
| unseen_word | 512 | 0 | 0 | 512 |

Der Auswerter bestimmt die Wirkung durch die Kombination zweier binärer Eigenschaften von Ort und Verb. Diese Eigenschaften kennt der Leser nicht. Ein vorgegebener Parser extrahiert die Inhaltswörter. Die unbekannte Satzform ordnet die bekannten Wörter neu an. Nach Normalisierung ist ihre Darstellung identisch. Die identischen Ergebnisse für known_form und new_form zeigen daher keine gelernte Syntax. Der Leser enthält sich bei geringer Sicherheit, fehlendem Kontext oder unbekanntem Wort. Die Anwendung umfasst alle sechzehn Kombinationen und je 32 frische Fälle.

Wenn der Kontext fehlt, ermöglicht eine gezielt trennende Frage in 484 von 512 Fällen die richtige Wahl. Bei einer zufälligen Frage gelingen 113, in 392 Fällen bleibt die Wahl offen. Beide kosten je eine Antwort. Die gezielte Frage entscheidet 28-mal falsch. Das illustriert den Unterschied zur bereits sicheren Faktenabfrage. In beiden Prüfungen wirkt die Frage nur auf die aktuelle Entscheidung.

### Was verändert sich durch gemeinsame trainierbare Gewichte?

[Zusatzplan](PT11AA_LANGUAGE.md) · [Gewichte und Lernverfahren](../src/vibeweights/factors11aa.py) · [Kontrollversuch](../scripts/trial_factors11aa.py) · [Daten](evidence/pt11/factors11aa.json)

Derselbe Unterricht mit 1.024 Rückmeldungen je Linie. Für diesen Vergleich verwenden alle Leser volle Trainingsdurchläufe, eine gemeinsame Lernvorschrift und eine erzwungene Entscheidung. Das unterscheidet sie vom ersten, schrittweise lernenden Leser mit Enthaltung. Die Vergleichsgruppe table lernt je einen Wert pro Wort, Kontext und Paar. Shared lernt je einen Wert pro Kontext und Wort und multipliziert beide. Wide lernt je einen Vektor mit vier Komponenten und bildet ihr Skalarprodukt. Bias verwendet nur die allgemeine Häufigkeit. Early bezeichnet den Zwischenstand nach 24 Schritten, die übrigen Ergebnisse stammen aus Schritt 384. Die Anzahl der Lehrerantworten bleibt gleich.

| Leser | Gelernt | Unbekannt | Anwendung gelernt | Anwendung unbekannt | Unbekannt bei Zufall | Anwendung bei Zufall |
|:--|--:|--:|--:|--:|--:|--:|
| bias | 214 | 42 | 21.407 | 6.752 | 62 | 6.991 |
| table_early | 344 | 0 | 23.193 | 6.179 | 66 | 7.033 |
| table | 384 | 0 | 23.720 | 6.179 | 67 | 7.050 |
| shared_early | 283 | 81 | 22.329 | 7.271 | 65 | 7.031 |
| shared | 384 | 128 | 23.720 | 7.886 | 65 | 7.063 |
| wide_early | 321 | 68 | 22.795 | 7.092 | 62 | 6.985 |
| wide | 384 | 128 | 23.720 | 7.886 | 58 | 6.961 |

Die ersten beiden Prüfungen umfassen 384 bekannte und 128 unbekannte Kombinationen. Die Anwendung prüft je 64 frische Fälle, insgesamt 24.576 bekannte und 8.192 unbekannte. Die letzten beiden Spalten wiederholen die Prüfung der unbekannten Kombinationen mit unabhängig zugelosten Bedeutungen. In der strukturierten Welt lösen table und shared nach längerem Lernen die bekannten Paare vollständig. Auf unbekannten Paaren gewinnt shared in jeder Linie vier Zuordnungen und über alle Linien 1.707 Anwendungen. Auch wide erreicht diese Ergebnisse.

Die Struktur dieser Welt lässt sich durch das Produkt zweier Vorzeichen exakt ausdrücken. Die acht Parameter der einfachen gemeinsamen Darstellung passen also besonders gut. Die zurückgehaltene Diagonale erschwert der additiven Darstellung die Aufgabe systematisch. Der Vergleich mit zufälligen Bedeutungen zeigt, wie wenig die 128 richtigen Zuordnungen allein über freie Sprache aussagen. Bei willkürlichen Bedeutungen gelingen shared 65 und table 67 von 128. Für ein sich entwickelndes System sind damit beide Lernwege sinnvoll. Kontextabhängige Einzelfälle müssen neben verallgemeinernden Verbindungen erhalten bleiben.

### Was passiert bei zwei getrennten Unterrichtsgruppen?

[Lokaler Zusatzversuch mit Code](PT11AA_BRIDGE.md) · [Ergebnisse je Linie](evidence/pt11/bridge11aa-local.json)

In einer nachträglichen Prüfung verbinden die bekannten Beispiele jeweils nur zwei Kontexte mit zwei Wörtern. Zwischen diesen beiden Gruppen fehlt jede gemeinsame Beobachtung. Der Schüler ermittelt aus den bekannten Paaren, welche Wörter er über bereits beobachtete Verbindungen erreichen kann. Er schlägt eine neue Verbindung in die andere Gruppe vor. Der Lehrer gibt 128 Anwendungen dieses Paares oder ebenso viele eines bereits bekannten Paares. Vorher standen 1.024 Antworten zur Verfügung. Alle Varianten werden auf denselben sieben übrigen unbekannten Paaren beurteilt. Die erfragte Verbindung zählt nie zur Prüfung.

Die erste Initialisierung erzielt in der strukturierten Welt vor der Frage 133, nach einer Wiederholung 154 und nach der Verbindung 190 von 224. Gegenüber der Wiederholung gewinnen nur zwei und vier Linien je Gruppe. Daraufhin haben wir die Startgewichte für alle Wörter und Kontexte **einer** Gruppe gleichzeitig im Vorzeichen umgekehrt. Sämtliche bekannten Produkte bleiben gleich, alle fehlenden wechseln das Vorzeichen. Vor der Verbindung und bei reiner Wiederholung addieren sich die beiden Läufe in jeder Linie zu genau sieben richtigen Entscheidungen.

| Welt und Start | Vorher | Wiederholung | Neue Verbindung |
|:--|--:|--:|--:|
| Strukturiert | 133 | 154 | 190 |
| Strukturiert, gespiegelt | 91 | 70 | 147 |
| Zufällig | 112 | 105 | 119 |
| Zufällig, gespiegelt | 112 | 119 | 116 |

Zusammen gewinnen die Fragen in der strukturierten Welt 113 Entscheidungen, bei zufälligen Bedeutungen elf. Die beiden Initialisierungen sind gezielt gekoppelt. Die Zahl der unabhängigen Linien verdoppelt sich dadurch nicht. In der strukturierten Welt gewinnen acht und neun Linien, die übrigen liegen gleichauf. Das verfehlt die Regel für einen wiederholten Vorteil. Der nächste Kurs soll prüfen, ob der Lernende die verbliebene Mehrdeutigkeit aus konkurrierenden eigenen Prognosen erkennt und bei Bedarf weiterfragt.

## 6 · Kosten, Schutz und Reproduktion

[Zeitmessungen](evidence/pt11/timing11aa.json) · [Workflow](../.github/workflows/pt11aa.yml) · [GitHub Actions](https://github.com/Griggelor/VibeWeights/actions/runs/51072790156)

Der gemeinsame Kurs verlangt je Linie 112 × (12 + 24) bestätigte Antworten und 19 × (192 + 64) Unterrichts- und Auswahlfälle. Das ergibt 8.896 Antworten je Linie und 284.672 je Variante über alle Linien. Die vorbereitende Rekonstruktion des Ausgangsschülers und die verdeckten Prüfungen zählen nicht zum Unterrichtsbudget. Die nachträgliche Auswertung prüft auch nicht gewählte Vorschläge. Der Schüler erhält diese Antworten nicht.

| Lokale Messung | Prozesse | Sekunden |
|:--|--:|--:|
| Rekonstruktion | 6 | 48,92 |
| Hauptkurs einschließlich Kontrollen | 6 | 132,27 |
| Übung | 4 | 97,94 |
| Verdichtung | 5 | 37,56 |
| Einfache Ausnahme | 5 | 8,63 |
| Gemeinsame Bedingungen und Eingriff | 5 | 24,80 |
| Sprache | 5 | 15,24 |
| Geteilte Wort- und Kontextgewichte | 3 | 27,32 |
| Lokale Anschlussprüfung mit beiden Starts | 6 | 11,94 |

Einige Versuche liefen gleichzeitig. Aufsummiert über die Linien kostet der Aufbau einschließlich Suche und Vorhersagen für open 87,00, frozen 83,31, one 9,40 und nets 74,46 Prozesslaufsekunden. Gemessen wurde die verstrichene Zeit je Auftrag. Die Summen sind keine reine CPU-Zeit. Der höchste gemeldete Einzelprozesswert der sieben Versuche liegt bei 65.372 KiB. Linux-CPU, Python 3.12 und NumPy 2.3.5. Keine Leistungsmessung auf dem physischen Windows-Gerät mit Strix Halo.

### Was bei einer Korrektur neu entsteht

- Je Versuch und Linie kontrolliert der Host den Elternstand, die Herkunft, 1.024 Entscheidungen des Weltbildkerns und 256 private Antworten. Dieselben geschützten Fälle kommen mehrfach vor. Es gibt keine automatische Übernahme neuer Verfahren in den Kern.
- Hauptkurs mit Wiederaufnahme nach 56 Lektionen. Anschließend wird die erste Lektion mit angenommener Erweiterung entfernt. Ab dem vorherigen Stand entstehen sämtliche späteren Wege, Eingangsverweise, Gewichte, Rückfragen und Kontexte erneut. Der Abgleich mit einem vollständig bereinigten Aufbau umfasst den gesamten Endzustand und die Ereignisse. In 3.077 späteren Lektionen ändern sich die Rückfragen. An 371 späteren Suchterminen ändern sich Siegerfamilie, ausgewiesene Einzel- oder Paarverweise oder Aufnahmeentscheidung. Die Zählung meldet auch geänderte Indizes nach dem Entzug. Sie ist kein Maß für die Anzahl grundlegend anderer Kompetenzen.
- Übung gleicht den Bestand und den gesamten Verlauf ohne Übung mit hybrid ab. Der gesonderte Entzug betrifft die letzten vier Lektionen ohne Aufbau. Die Korrektur früherer Abhängigkeiten wurde im Hauptkurs mit der Wahl memory geprüft. Ein einzelner Entzug deckt nicht alle denkbaren Eingriffe ab.
- Die Ausnahmeversuche laden den freigegebenen Zustand neu und berechnen nach Entzug der 32 zusätzlichen Antworten die Vermutung und Bestätigung aus den verbliebenen Quellen neu. Die Prüfung zur Verdichtung setzt nach drei Lektionen fort und baut die Auswahl ohne die fünfte neu auf. Das unveränderte vollständige Archiv bleibt zusätzlich verfügbar.
- Im Sprachversuch werden die erste Wortlektion bzw. die ersten 16 Rückmeldungen entfernt. Im Vektorvergleich prüfen wir Neustart für alle Modelle und Entzug für shared. Der lokale Anschlussversuch entfernt die 128 zusätzlichen Beispiele und vergleicht wieder mit dem vorherigen Stand. Diese Versuche verwenden einen simulierten Lehrer, der für eine korrigierte Frage erneut eine Antwort liefern kann.

### Zusätzliche lokale Kontrolle der Prüfgrenze

Nach der Auswertung haben wir in Linie 10521 alle verdeckten Zielantworten im offenen Kurs umgekehrt. Der gespeicherte Bestand, der Kontextzustand, die vier Rückfragen und die Wahl in allen 112 Lektionen bleiben gleich. Die gewöhnlichen und veränderten Treffer wechseln wie erwartet von 3.222 und 3.185 auf 362 und 399. Dieser Eingriff prüft den Datenfluss im gemessenen Verlauf.

<details>
<summary>Code für diese Einzelkontrolle im Ausgabeverzeichnis mit rekonstruierten Eltern</summary>

~~~python
from pathlib import Path
from trial_course11aa import (protected, prepare, train, materials, build, route, digest,
                               require, score)
seed = 10521
with protected(seed, Path('parents')) as (live, _, _, _, proof):
    base = train(seed, prepare(seed, live.open.model), 'binary')[1]
    data = dict(materials(seed, base))
    def measure():
        stream, events, saved, _ = build(seed, data, 'open')
        r, _ = route(seed, stream, 'memory')
        return saved[1], r['state'], [[e[1], e[-1]] for e in r['events']], score(r)
    old = measure()
    for signals, inputs, y in data.values():
        y[104:168] = 1-y[104:168]
    new = measure()
    require(new[:3] == old[:3] and all(x+y == 112*32 for x,y in zip(old[-1], new[-1])),
            'exam influenced learning')
    print(old[-1], new[-1])
~~~

</details>

### Reproduktion ab Repository-Wurzel

Zwei vollständige lokale Aufbauten ergaben bytegleiche Abstammungs- und Ergebnisdateien. Zeitmessungen sind separat abgelegt. Das Prüfprogramm vergleicht auf einer anderen Maschine alle diskreten Werte einschließlich Masken und Zustandskennungen exakt, Fließkommazahlen bis auf 0,00001. Die Referenz des Kurses ist in zwei Dateien geteilt. Die Vergleiche in beiden Dateien beziehen sich auf alle 32 Linien.

~~~bash
set -eu
export PYTHONPATH="$PWD/src:$PWD/scripts" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m unittest discover -s tests -p 'test_*11*.py'
out=$(mktemp -d)
python scripts/lineage11aa.py "$out/parents" --workers 4 > "$out/lineage.json"
cmp "$out/lineage.json" docs/evidence/pt11/lineage11aa.json
for trial in course practice compact language factors exceptions counter; do
  python "scripts/trial_${trial}11aa.py" "$out/parents" --workers 4 > "$out/$trial.json"
done
python tests/audit11aa.py "$out"
~~~

Der Zusatzversuch zur Verbindung zweier Gruppen lässt sich [getrennt nachrechnen](PT11AA_BRIDGE.md). In den Kursdaten enthält events den nullbasierten Block, den gewählten Weg, neue und veränderte Treffer, die nachträglich beste Zahl neuer Treffer eines einzelnen Wegs und die vier Rückfrageindizes. Search nennt je Termin die Anzahl der angepassten Kandidaten, die Breite des Angebots, den Sieger, seine Aufnahme und bei einfachen Verbindungen die verwendeten Indizes. Indizes ab 102 bezeichnen neue private Wege. Das Datenfeld candidate misst je Familie die beiden Trefferzahlen nach der Entscheidung. In den Übungsdaten nennt jobs für jede Übung den Index der wiederholten Lektion. Bei den gemeinsamen Sprachgewichten enthält scores in dieser Reihenfolge die bekannten und unbekannten Methodenentscheidungen und die bekannten und unbekannten Anwendungen.
