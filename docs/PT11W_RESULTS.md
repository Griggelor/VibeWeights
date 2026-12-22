# PT11W · Gemeinsam lernen und das passende Verfahren auswählen

22. Dezember 2026 · [Vorabplan](PT11W_PLAN.md) · [Zusatzprüfung](PT11W_SELECTION.md) · [Ausgangspunkt PT11V](PT11V_RESULTS.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Eine gute Frage kann die Wahl zwischen zwei bekannten Verfahren entscheiden.** Das gemeinsam trainierte Netz löst bei vorgegebenem Ausgang 3.104 von 4.096 schwierigen Paaren. In einer getrennten Prüfung wählt es nach einer gezielten Antwort in allen 512 Episoden den richtigen Ausgang. Das bedeutet noch keine perfekte Anwendung. Auf den zugehörigen Aufgaben gelingen 6.250 von 8.192 Paaren. Wenn beide Verfahren ungeeignet sind, kann es trotz scheinbar guter Hinweise deutlich scheitern.

**Die getrennten Spezialisten bleiben erhalten.** Nach 40 Unterrichtsphasen erlaubt die gemeinsame Nutzung von Gewichten einen privaten Kandidaten mit 29,94 Prozent weniger Parameterbytes im aktiven Speicher. Auf neuen Floor- und Mirror-Aufgaben gehen 42 bisherige Erfolge verloren und 32 kommen hinzu. Kein automatischer Ersatz. Die unveränderten Originale bleiben für Rückkehr und weitere Entwicklung verfügbar.

## Was die Ergebnisse bedeuten

Die [sechs Aufgaben der früheren Roadmap](https://github.com/Griggelor/VibeWeights/blob/e07684f50259d8669319ce379ffab64ab90acc27/docs/ACTIVE_ROADMAP.md) sind in fünf Hauptversuchen und einer separat geplanten Zusatzprüfung umgesetzt. Der [Hauptplan](https://github.com/Griggelor/VibeWeights/commit/50cf984f295b1f6847525bc812907fbf06bf5da8) legt die Vergleichsregel fest. In den rekonstruierten Linien 6521–6536 und den neuen Linien 7521–7536 müssen jeweils die Summe der Differenzen positiv und mindestens neun von 16 Einzelvergleichen strikt gewonnen sein. Gleichstände zählen separat. Die Gruppen teilen Konstruktion und Aufgabengeneratoren. Die Regel ist beschreibend, kein Signifikanztest.

Die simulierte Welt hat sieben numerische Eingaben. Ab einer Schwelle bewegt sich ein Wert um eine gerichtete Schrittweite. Floor begrenzt das Ergebnis nach unten, Mirror spiegelt oberhalb einer Grenze. Reverse kehrt die Schrittrichtung um. Ein Trennpaar besteht aus zwei Situationen mit einer entscheidenden Änderung. Ein Treffer verlangt zweimal die richtige Entscheidung über das Erreichen des Ziels und zweimal die richtige Aktivierung. Zahlenwerte, Auswahl eines Verfahrens und erfolgreiche Anwendung werden getrennt gemessen.

| Frage | Beobachtung | Grenze |
| --- | --- | --- |
| Bleibt früher Geübtes zugänglich? | Mit geteilten Gewichten 4.851 von 5.120 wieder vorgelegten Beispielen richtig | Misst Wiedererkennen und Anwendung auf bekannten Fällen, keine breite Faktenkenntnis |
| Welche Methode passt? | 512 von 512 richtigen Wahlen nach einer gezielten Bestätigung in der Zusatzprüfung | Zwei bekannte Möglichkeiten, zuverlässiger Simulator |
| Lässt sich etwas übertragen? | Auf einer neuen Wirkung 1.395 statt 861 von 2.048 Paaren mit vortrainierter Darstellung | Ein neuer Ausgabekopf sieht 128 beschriftete Beispiele |
| Lässt sich Vorwissen korrigieren? | In der neuen Linie 7531 wird eine fehlerhafte frühere Rechnung lokalisiert und privat ersetzt | Drei beobachtbare Rechenstufen und eine vorgegebene Auswahl von Ersatzoperationen |

## 1 · Fehler im eigenen Vorwissen lokalisieren

Jede Linie erhält zwölf anonymisierte Quellen. Neun enthalten je eine von drei Störungen an einer von drei Stellen, zwei sind intakt und eine verwendet die selbst erlernte PT11O-Rechnung. Geprüft werden Aktivierung, Zwischenwert und Begrenzung. Die Position der richtigen Ersatzoperation unter vier Möglichkeiten wird gemischt. Eine unbestätigte Beschuldigung ist kein Beleg. Die Diagnose ignoriert solche Hinweise grundsätzlich. Damit wird hier die Trennung von Hinweis und Messung geprüft. Das Vertrauen in Hinweisgeber lernt sie noch nicht.

Die Diagnose vergleicht jede Stufe auf 24 Eingaben mit den unabhängig gemessenen Zwischenständen einer korrekten Ausführung. Sie korrigiert die erste sichtbare Abweichung. Pro Quelle sind das 72 Messwerte. Die beiden Kontrollen erhalten stattdessen 72 Endwerte auf anderen Eingaben. „naive“ darf ausschließlich die letzte Operation ersetzen. „search“ probiert alle zwölf Einzeländerungen und übernimmt eine Änderung nur bei niedrigerem Endfehler. Für die spätere Prüfung bleiben 48 neue Eingaben je Quelle zurück.

| Verfahren | Erste Abweichung oder intakt | Endwerte | Änderungen | Unnötig¹ | Eingebaute Stelle |
| --- | --- | --- | --- | --- | --- |
| diagnosis | 374 | 18406 | 281 | 3 | 280 |
| search | 380 | 18430 | 287 | 3 | 286 |
| naive | 192 | 15263 | 287 | 3 | 96 |

384 Fälle, 18.432 Endwerte, 288 absichtlich gestörte Verfahren. „Erste Abweichung oder intakt“ bezieht sich auf den ersten in der späteren Prüfung beobachtbaren Unterschied. „Eingebaute Stelle“ verwendet die tatsächliche, dem Prüfer bekannte Fehlerposition. ¹ Die drei im Protokoll als unnötig markierten Änderungen betreffen echte Fehler, die auf den späteren 48 Beispielen zufällig nicht ausgelöst wurden. Bei den 64 intakten Kontrollen einschließlich der 32 falsch beschuldigten Quellen wurde nichts geändert.

Die Zwischenmessungen lokalisieren 280 von 288 eingebauten Fehlern. Alle acht Ausfälle betreffen die erste Stufe. Die umfassende Suche lokalisiert 286 und erzielt 24 richtige Endwerte mehr. Dafür bewertet sie 864 mögliche Ergebnisse pro Quelle gegenüber höchstens 96 Kandidatenwerten bei der Zwischenprüfung. Die Messkosten sind gleich, die Bedeutung eines Zwischenwerts hängt von der verfügbaren Messstelle ab. Die Zahlen sind keine direkte Zeitmessung der beiden Suchalgorithmen.

**Linie 7531.** Hier weicht das ältere, wirklich gelernte Verfahren in der zweiten Stufe ab. Der private Ersatz erreicht 48 von 48 Endwerten. Die ausschließliche Änderung der letzten Stufe schafft 36. Auch die Suche über alle Stellen schafft 48. Dies ist der einzige sichtbare Fehler des erlernten Vorverfahrens auf diesen 32 Prüfserien. Die Aussage über natürlich entstandene Fehler bleibt entsprechend eng.

## 2 · Nachfragen, um weiterzulernen

Nach dem rekonstruierten PT11R-Kurs mit 20 privaten Ständen übt eine weitere Kopie nacheinander Floor, Mirror und Reverse. Sie entwirft pro Runde 16 Paare mit einer einzelnen Änderung. Die Prognosen aller Stände und des Lernenden liegen vor der Antwort fest. Je Fach werden 16 Paare angefragt. Jede vierte Anfrage bleibt unbeantwortet. Es ergeben sich 24 bestätigte und acht unbeantwortete Endpunkte pro Fach und Linie. Nur bestätigte Paare führen zu Updates. Jedes der drei Fächer wird nach jedem Abschnitt geprüft. Die Ergebnisse gelangen nie zurück in die Auswahl.

| Strategie | Floor | Mirror | Reverse | Einhellig falsch | Aufgeschoben |
| --- | --- | --- | --- | --- | --- |
| split | 25 | 10 | 0 | 7 | 0 |
| disagree | 25 | 9 | 0 | 1 | 0 |
| random | 19 | 12 | 0 | 65 | 0 |
| fixed | 12 | 13 | 0 | 74 | 0 |
| timed | 25 | 7 | 0 | 2 | 490 |
| periodic | 27 | 7 | 0 | 18 | 0 |

Pro Fach 2.048 mögliche Abschlusspaare je Strategie. Die letzten beiden Spalten zählen einhellige Fehler auf bestätigten Einzelendpunkten und aufgeschobene Anfragen über alle Fächer. „split“ bewertet, wie viele Erklärungen ein gemeinsames Antwortpaar unterscheidet. „disagree“ betrachtet die Uneinigkeit je Endpunkt separat. „fixed“ wechselt zyklisch das Eingabefeld. „timed“ darf nach acht Angeboten bei geringer Trennung die zweite Hälfte abwarten. „periodic“ bleibt bei der ersten Hälfte. Die Prognosen werden gebündelt berechnet, die Entscheidung zum Aufschub verwendet nur die erste Hälfte.

Die gezielte Trennung gewinnt insgesamt vier Abschlusspaare gegenüber Zufall. Die Hürde für einen wiederholten Vorteil bleibt unerreicht. Die hier getestete kurze Nachschulung hat bei Reverse keinerlei Treffer. Sie eignet sich damit kaum, feine Unterschiede zwischen Fragen festzustellen. Die Summe der Auswirkungen einer frühen bestätigten Paarantwort über die drei Prüfungen beträgt nach den jeweiligen Unterrichtsabschnitten −3, −3 und +3 Treffer. Bei Entzug der drei Antwortpaare einer Quelle sind es −5, −2 und +3. Die Werte sind Differenzen zwischen regulärem Lauf und neu berechnetem Verlauf. Die Zeitpunkte dürfen nicht als unabhängige Versuche addiert werden.

## 3 · Welche Methode steckt in den Gewichten?

Der neuronale Versuch trainiert je Linie ein neues gemeinsames Netz für zwei Wirkungen mit zwei verborgenen Schichten à 48 Einheiten. Die sieben Eingaben speisen zwei Zielausgänge und vier Hilfsausgänge. Die Aktivierung wird gemeinsam gelernt. Zusätzliche Lernsignale sind die zwei beobachteten numerischen Endwerte und die eigene Zwischenprognose aus PT11O. Alle fünf Wege beginnen mit gleicher Initialisierung und 32 binären Updates. Es folgen weitere 480 Updates. Pro Aktualisierung 64 Beispiele. Die nicht angebotenen Hilfsziele haben keinen eigenen Fehlergradienten.

Für 2.048 Ausgangsfälle erzeugt der Versuchsleiter je eine bestätigte Verschiebung um +5 oder −5. Die beiden Zielentscheidungen bleiben gleich. Aus der beobachteten Eingabedifferenz bestimmt das Verfahren eine Richtung, die es bei der Projektion entfernt. Die numerischen Zusatzsignale beziehen sich auf die Mitte der verschobenen Koordinaten. Die Eingangsprojektion und Normierung werden algebraisch in Gewichte und Bias der ersten Schicht eingerechnet. Auf den Abschlussaufgaben sieht der exportierte Schüler ausschließlich die sieben Eingaben. Die Konstruktion der Paare und die Möglichkeit, eine Richtung auszublenden, sind Hilfen des Versuchs. Die Stabilität entlang genau dieser Richtung ist eine konstruktive Folge der Projektion.

| Signale | Floor | Mirror | Beide | −31 | +31 | Gewöhnlich | Bounce |
| --- | --- | --- | --- | --- | --- | --- | --- |
| binary | 1432 | 1672 | 3104 | 3104 | 3104 | 15798 | 1395 |
| own | 1333 | 1651 | 2984 | 2984 | 2984 | 15719 | 1319 |
| values | 1349 | 1666 | 3015 | 3015 | 3015 | 15704 | 1341 |
| both | 1274 | 1636 | 2910 | 2910 | 2910 | 15690 | 1389 |
| raw | 1272 | 1604 | 2876 | 1767 | 2086 | 15607 | 1347 |
| cut | 1268 | 1629 | 2897 | 2897 | 2897 | 15602 | – |
| random | 1279 | 1640 | 2919 | 2919 | 2919 | 15691 | – |

Die ersten beiden Spalten haben je 2.048 mögliche Treffer, die nächsten drei je 4.096. Die Verschiebungen sind Kontrollansichten derselben Fälle. Dazu kommen 16.384 gewöhnliche Einzelaufgaben. „binary“ nutzt nur die binären Ziel- und Aktivierungssignale, „own“ ergänzt eigene Zwischenprognosen, „values“ beobachtete Zahlenwerte und „both“ beide. „raw“ übt mit beiden Hilfen und denselben Paaren bei normalisierten Eingaben ohne Projektion.

- Die beiden Zusatzsignale zusammen kosten gegenüber binärem Lernen 107 bzw. 87 Trennpaare. Für diesen Vergleich hat das binäre Training in beiden Gruppen die höhere Summe. Die genaue Wirkung hängt auch von der Gewichtung der verschiedenen Fehler im Training ab.
- „cut“ entfernt nach der Ausbildung aus „both“ eine Verbindung der zweiten Schicht mit großer Aktivierung mal Gewichtsbetrag. „random“ entfernt eine andere zufällige Verbindung. Der gezielte Ausfall kostet 13 Paare, der zufällige bringt neun hinzu. Ein einzelner Eingriff beweist keine notwendige innere Rechenoperation.
- Für Bounce bleiben alle verborgenen Gewichte fest. Ein neuer linearer Ausgang lernt aus 128 bestätigten Beispielen. Das mit beiden Hilfen trainierte Netz erreicht 1.389 von 2.048 neuen Paaren, die untrainierte Darstellung mit derselben Projektion 861. Der Vorteil von 246 und 282 Treffern tritt in allen 32 Linien auf. Auch die binär gelernte Darstellung ist nutzbar. Es handelt sich um Übertragung mit Nachunterricht.

Im Hauptversuch bestimmt der Prüfer den Ausgang. Das unterscheidet die Aufgabe von der Wahl eines Experten nach einem verdeckten Fachwechsel. Die Ergebnisse aus PT11V und PT11W dürfen deshalb nicht als direkte Steigerung desselben Tests verglichen werden.

### Zusatzprüfung · Den passenden Ausgang selbst finden

Die [Zusatzprüfung](https://github.com/Griggelor/VibeWeights/commit/f0e4b5362abde1123eaa66efab8eca507c5943f3) folgt aus dem Hauptversuch. Der binäre Schüler ist vollständig eingefroren. Er sieht 32 gewöhnliche Eingaben je Episode und legt vier Rückfragen vor der ersten Antwort fest. Die Auswahl des Verfahrens wird nach jeder Bestätigung durch Vergleich des mittleren quadratischen Fehlers aktualisiert. Der Simulator liefert nur das angefragte Zielbit. Bei Gleichstand entscheidet vorher festgelegter Zufall. Acht Episoden je Wirkung und Linie mit je 16 neuen Trennpaaren.

| Auswahl | Kanal 1 | Kanal 2 | Kanal 4 | Paare 1 | Paare 2 | Paare 4 |
| --- | --- | --- | --- | --- | --- | --- |
| distance | 512 | 512 | 512 | 6250 | 6250 | 6250 |
| disagree | 483 | 507 | 512 | 5891 | 6187 | 6250 |
| random | 305 | 369 | 428 | 3721 | 4497 | 5240 |

„Kanal“ zählt die richtige Wahl unter 512 Episoden, „Paare“ die erfolgreiche Anwendung auf 8.192 Paaren. Die Ziffer gibt die Zahl der vorliegenden Antworten an. „distance“ wählt die größte Differenz der eigenen Wahrscheinlichkeiten, „disagree“ bevorzugt abweichende binäre Entscheidungen, „random“ wählt zufällig. Die Rechenwege bleiben unverändert. Damit lässt sich der Wert einer Antwort für die Auswahl vom Wert einer zusätzlichen Trainingsaufgabe trennen.

Nach vier Antworten liegt der Abstand gegenüber Zufall bei +469 und +541 Paaren mit 16 und 15 strikten Siegen. Die einfache Uneinigkeit erreicht dann denselben Stand. Eine Antwort genügt im gemessenen Ausschnitt nur bei der Wahl nach größtem Abstand durchgängig. Bei vorgegebenem Kanal erreicht der binäre Schüler auf denselben Aufgaben 6.250 Paare im Ursprung wie in beiden Verschiebungen. Ohne Eingangsprojektion erreicht er mit gleichem Unterricht 5.930 im Ursprung, 3.857 bei −31 und 4.285 bei +31.

**Was geschieht, wenn beide Erklärungen unpassend sind?** Für Reverse gibt es keinen geeigneten Kanal. Die Auswahl nach Abstand erreicht nur 75 von 4.096 Paaren. In 42 von 256 Episoden hat der gewählte Ausgang nach vier Antworten einen mittleren quadratischen Fehler unter 0,01. In allen 42 gelingen anschließend weniger als acht von 16 Paaren. Die Kombination aus geringem Hinweisfehler und weniger als acht Erfolgen tritt bei bekannten Wirkungen in 12 von 512 Episoden auf. Die Grenzen sind beschreibend. Geringer Fehler auf den selbst gewählten Fragen kann eine fehlende Alternative verdecken.

**Nachträgliche Gegenprobe zur Wahl mit einem Hinweis.** Die 512 fehlerfreien Entscheidungen motivierten die [Prüfung mit identischen Eingaben](#gegenprobe-mit-identischen-eingaben). Je Linie 128 neue Angebote mit jeweils 32 Eingaben, beide Wirkungen auf demselben Angebot, dieselben Zufallswerte und zusätzlich vertauschte Ausgänge. Die Wahl bleibt bei Umkehr der Kanalreihenfolge inhaltlich unverändert. Keine zusätzlichen unabhängigen Linien.

| Auswahl | Tatsächlich trennende erste Fragen von 4.096 | Richtige Wahl nach einer Antwort von 8.192 | Nach vier |
| --- | --- | --- | --- |
| Abstand | 4.079 | 8.175 | 8.181 |
| Uneinigkeit | 3.550 | 7.646 | 8.165 |
| Zufall | 1.001 | 5.097 | 6.762 |

In den 17 Angeboten ohne trennende erste Frage ist die beobachtete Antwort unter beiden Wirkungen gleich. Bei identischen Eingaben und gleicher Antwort muss die Entscheidung dann für eine der beiden Wirkungen falsch sein. Die 17 verbleibenden Fehler sind damit vollständig erklärt. Diese Zusatzanalyse wurde lokal auf beiden Neuaufbauten ausgeführt und ist vom automatisierten Sechserlauf getrennt.

## 4 und 6 · Teilweise gemeinsame Gewichte nach längerem Unterricht

Die 32 Linien durchlaufen jeweils 40 Wach- und Traumphasen. Die ersten 32 verteilen sich in wechselnder Reihenfolge mit 6, 7, 9 und 10 Einheiten auf Classic, Plus, Floor und Mirror. In den letzten acht fehlen Floor und Mirror. Bounce war früher gelernt und bleibt im gesamten Folgekurs ausgesetzt. Reverse ist hier unbekannt. Die früheren PT11R-Stände bleiben unverändert. Der Aufbau folgt dem [Traumverfahren aus PT11V](PT11V_RESULTS.md) mit 64 Hinweisen, 160 Unterrichtsfällen, 32 gewöhnlichen Kontrollen und 48 Endpunkten eigener Gegenfragen je Phase. Jede Linie benötigt 12.160 Bestätigungen vor der Abschlussprüfung, 960 Expertenupdates sowie 400 begleitende Schülerupdates. 662 der 1.280 neu erzeugten Zweige dürfen Ausgang späterer Zweige werden. Zum Prüfen stehen alle Zweige und der gemeinsame Ausgang zur Verfügung.

Für jeden neuen Zweig sucht der Lernende nach nahen Gewichten in fünf Gruppen. Er beginnt bei der zweiten verborgenen Schicht und prüft dann erste Schicht, Eingangsprojektion, Zielausgang und Hilfspfad. Jede Gruppe darf auf einen früheren Stand verweisen. Die vorgeschlagene Änderung wird verworfen, sobald sie einen zuvor richtigen Kontrollfall des Zweigs verliert. Erfolgreich geteilte Arrays werden einmal als schreibgeschützte Kopie außerhalb der ursprünglichen Modelle gespeichert.

**Einzelschutz reicht nicht aus.** Nach der Prüfung jedes Zweigs scheitern noch 833 früher richtige interne Vergleiche bei erneuter Expertenwahl. Auch kleine Änderungen können die Rangfolge verändern. Das Verfahren stellt betroffene Gewinner und verdrängte Originale schrittweise wieder her. Über alle Linien werden dabei 681 Stände zurückgesetzt. Am Ende fehlen intern keine früheren Treffer mehr, obwohl 158 Routen abweichen. Die 51.200 Prüfungen umfassen 32 Einzelaufgaben und acht Paare je Einheit. Das sind interne Kontrollen, die bei der Auswahl der Änderungen verwendet wurden.

| Zugriff | Floor | Mirror | Reverse | Classic | Plus | Bounce | Wiederholung | Wahl | Byte Ø | Abrufe |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full | 238 | 331 | 77 | 916 | 892 | 829 | 4846 | 123 | 491672 | 60352 |
| shared | 241 | 318 | 55 | 920 | 891 | 842 | 4851 | 125 | 344443 | 60352 |
| random | 225 | 321 | 74 | 934 | 882 | 843 | 4846 | 118 | 338774 | 41584 |
| last | 24 | 0 | 2 | 857 | 859 | 811 | 4529 | 32 | 11992 | 1472 |

Je Wirkung 1.024 Paare. „Wiederholung“ prüft 5.120 schon unterrichtete Einzelfälle, „Wahl“ die Übereinstimmung der ursprünglichen Unterrichtswirkung eines gewählten Experten mit dem aktuellen Fach bei 128 Entscheidungen. Ein Experte kann mehrere Wirkungen beherrschen. Die Herkunft ist daher nur ein Anhaltspunkt für die gewählte Methode. Die sechs Prüfungen erhalten jeweils 64 frische Hinweise. Die Wiederholungsprüfung verwendet die früheren Hinweise der jeweiligen Einheit.

„full“ enthält alle 41 Stände, „shared“ dieselben 41 Zugänge mit geteilten Parametern, „random“ so viele zufällig gezogene vollständige Stände, wie pro Linie in das Gewichtslimit von „shared“ passen. Der Restbetrag bleibt frei. „last“ nimmt nur den jüngsten Zweig. Abrufe zählen bewertete Modelle je Hinweisgruppe einschließlich der Wiederholungsprüfung, keine physischen Speicherzugriffe.

- Die beiden neuen Wirkungen erreichen 569 Paare im vollständigen Archiv, 559 bei gemeinsamer Nutzung, 546 bei Zufall und 24 mit dem letzten Stand. Der geteilte Kandidat gewinnt gegenüber Zufall 13 und 0 in den beiden Gruppen. Ein wiederholter Vorteil gegenüber Zufall ist offen.
- 42 verlorene Erfolge bei 32 Gewinnen bedeuten zehn Treffer weniger in der Summe. Zehn Linien verlieren mindestens ein ursprüngliches Floor- oder Mirror-Paar. Unter Einbezug aller neuen, alten und verschobenen Anwendungsprüfungen gibt es in 28 von 32 Linien mindestens einen Verlust. Die internen Kontrollen reichen für einen verlässlichen Ersatz noch nicht aus.
- Die Parameter aller Linien zusammen belegen 11.022.184 gegenüber 15.733.504 Byte. Die Zuordnung benötigt bei fünf 32-Bit-Indizes pro Stand rechnerisch weitere 820 Byte je Linie. Python-Objekte, Optimierer, Training, Sicherungen und das Rückkehrarchiv sind dabei nicht eingerechnet. Die Messung zeigt das Potenzial des aktiven Gewichtsspeichers. Die Originaldaten bleiben erhalten.
- Die mittlere Zahl unterschiedlicher Kopien sinkt je Gruppe von 41 auf 28,5 für die zweite Schicht, 30,0 für die erste, 30,7 für die Projektion, 27,1 für den Zielausgang und 27,3 für den Hilfspfad. Es bleibt möglich, private Verbindungen zu ergänzen oder einen weiteren Zweig zu bilden.

### Verluste und Gewinne gegenüber dem vollständigen Archiv

| Prüfung | Archiv | Geteilt | Verloren | Gewonnen | Geprüft |
| --- | --- | --- | --- | --- | --- |
| bounce/shift | 829 | 842 | 10 | 23 | 1024 |
| choice/classic | 30 | 31 | 0 | 1 | 32 |
| choice/floor | 29 | 30 | 0 | 1 | 32 |
| choice/mirror | 32 | 32 | 0 | 0 | 32 |
| choice/plus | 32 | 32 | 0 | 0 | 32 |
| classic/shift | 916 | 920 | 23 | 27 | 1024 |
| floor/negative | 190 | 187 | 22 | 19 | 1024 |
| floor/positive | 209 | 198 | 32 | 21 | 1024 |
| floor/separate | 238 | 241 | 18 | 21 | 1024 |
| mirror/negative | 298 | 287 | 28 | 17 | 1024 |
| mirror/positive | 240 | 246 | 15 | 21 | 1024 |
| mirror/separate | 331 | 318 | 24 | 11 | 1024 |
| plus/shift | 892 | 891 | 12 | 11 | 1024 |
| recall/classic | 1563 | 1569 | 0 | 6 | 1612 |
| recall/floor | 945 | 946 | 3 | 4 | 1012 |
| recall/mirror | 906 | 906 | 1 | 1 | 996 |
| recall/plus | 1432 | 1430 | 5 | 3 | 1500 |
| reverse/negative | 55 | 44 | 21 | 10 | 1024 |
| reverse/positive | 65 | 59 | 21 | 15 | 1024 |
| reverse/separate | 77 | 55 | 29 | 7 | 1024 |

Die Kontrollansichten desselben Paars sind abhängig. Für eine Gesamtaussage dürfen sie nicht einfach addiert werden.

## 5 · Lernen, wann und wie geübt wird

Acht frühere Einheiten liefern Erfahrung für die Gestaltung eines neuen Übungsplans. Vier Kandidaten kombinieren wechselnde oder späte Übung mit der jüngsten oder aktuell schwierigsten Erfahrung. Die Bewertung addiert gewöhnliche Treffer und doppelt gewichtete vollständig richtige Paare. Aus den mittleren Unterschieden gewinnt das Verfahren die Dauer des ersten Unterrichtsabschnitts, des abschließenden Übungsabschnitts und das Auswahlkriterium. Jede Variante behält fünf Unterrichts- und fünf Übungsupdates pro Block. Alle früheren Varianten bleiben aufrufbar.

Für den späteren Vergleich starten die Schüler erneut vom gleichen unveränderten Elternnetz. Nur die Übungsstrategie wird aus der Entwicklungsphase übertragen. Auf 32 weiteren, vorher verdeckten Einheiten mit Floor und Cap werden nach jeder Einheit 32 gewöhnliche Fälle und 16 schwierige Paare geprüft. Es gibt je Verfahren 32.768 Einzelprüfungen und 16.384 Paare. Die Entwicklung verwendet eine getrennte Prüfpartition.

| Übung | Gewöhnlich | Seltene Paare | Median in ms |
| --- | --- | --- | --- |
| evolved | 29173 | 596 | 153 |
| cyclic | 29450 | 500 | 142 |
| early | 28519 | 476 | 126 |
| late | 29154 | 539 | 124 |
| bursts | 29210 | 499 | 162 |

„evolved“ ist der aus Erfahrung abgeleitete Plan. „cyclic“ wechselt Unterricht und gespeicherte Übung und führt die zyklische Auswahl über die wachsende Geschichte fort. Wenn die neue Strategie zusätzlich die schwierigste Erfahrung ermittelt, rechnet die zyklische Kontrolle dieselbe Bewertung ohne Nutzung ihres Ergebnisses. Die vier Entwicklungsläufe stehen beiden Wegen zur Verfügung. „early“, „late“ und „bursts“ verwenden feste Kombinationen aus Zeitpunkt und Auswahl. Sie isolieren nicht jeweils einen einzigen Einfluss.

Der neue Plan liegt auf seltenen Paaren bei −4 und +100 gegenüber zyklischer Übung. Er gewinnt 96 in der Summe und verliert 277 gewöhnliche Treffer. Die vorgegebene Hürde erreicht er nur bei den seltenen Paaren der neuen Gruppe. 31 Linien beginnen mit zwei Unterrichtsschritten vor der ersten Übung, eine mit einem. 18 wählen schwierige und 14 jüngste Erfahrungen. Die Zeitwahl variiert damit wenig. 19 von 32 Linien wechseln nach dem Entzug eines frühen Unterrichtsblocks ihre Strategie. Die Lernregel für diese Anpassung und das Übungsbudget sind vorgegeben.

**Aufwand.** Die 320 späteren Aktualisierungen je Schüler und die bei Bedarf zusätzliche Auswahlrechnung sind abgeglichen. Der Median der gemessenen Laufzeiten beträgt 153 und 142 Millisekunden. Das ist keine identische Wandzeit. Die gemeinsame frühe Entwicklung kostet im Median weitere 137 Millisekunden. Die Messungen liefen unter geteilter CPU-Last. Sie stützen keine Aussage zur Geschwindigkeit auf dem physischen Zielsystem.

## Wiederherstellung, Kosten und Geltungsbereich

Jede Versuchsfamilie prüft auf allen 32 Linien die unveränderten Elternquittungen, 1.024 Kernentscheidungen und 256 private Antworten. Das sind wiederholte Prüfungen derselben Schutzfälle. Bei Abweichung bricht der Versuch ab. Kein automatischer Transfer in den Weltbildkern, keine Löschung und keine externen Nachrichten. Der Lehrer ist ein lokaler Simulator.

| Versuch | Neustart und Entzug |
| --- | --- |
| Diagnose | Aus gespeicherten Beobachtungen erneut entscheiden. Eine anonymisierte Quelle entfernen und die übrigen Entscheidungen gegen Neuaufbau prüfen. |
| Fragen | Nach vier Runden fortsetzen. Antwortpaare aus den Runden mit Index 5, 6 und 8 weglassen. Gewichte und Verlauf einschließlich späterer eigener Fragen mit einer neuen Berechnung vergleichen. |
| Gemeinsames Netz | Nach 32 binären Updates fortsetzen. Die private Zwischenprognose sperren. Der Schüler stimmt anschließend mit dem von Anfang an ohne dieses Zusatzsignal trainierten Weg überein. |
| Verfahrenswahl | Die erste Antwort wieder einlesen und entziehen. Die Wahl muss der Berechnung aus den verbleibenden drei Antworten entsprechen. Die Fragen selbst hängen nur von eingefrorenen Prognosen ab. |
| Traumplan | Nach drei Entwicklungsblöcken fortsetzen, den fünften entziehen. Strategie und späteres Netz gegen vollständigen Neuaufbau prüfen. |
| Teilen | Nach zwei Phasen fortsetzen. Drei Einheiten derselben Quelle mit Index 3, 12 und 25 aus dem festen Kurs entfernen. Experten, Schüler, Auswahlliste, Ereignisse und Zuordnung der Gewichte neu aufbauen. |

Im langen Kurs verändern sich nach dem Entzug 884 Quittungen zu Fragen, Prognosen und Antworten, 362 Vorgängerwahlen und 271 Aufnahmeentscheidungen. Die reservierten Eingabebereiche und die übrigen Kurspositionen bleiben fest. Die Quittung kann auch bei unveränderter Frage durch eine neue Prognose wechseln. Für die Rückkehr werden sämtliche gespeicherten Modelle einschließlich Optimierer neu geladen und einzeln abgeglichen.

Die lokalen Mediane des langen Versuchs betragen 655 ms für das Zusammenführen einschließlich Schutzprüfung, 136 ms für den vollständigen Zugriff, 141 ms mit geteilten Gewichten, 106 ms bei zufälliger Auswahl, 8 ms für einen Stand und 75 ms für die geprüfte Rückkehr einschließlich Zustandsabgleich. Die geteilten Gewichte verringern die Anzahl der aufzurufenden Modelle nicht. Zeiten, Prozessspeicher und Arbeiterzahl stehen im [Messprotokoll](evidence/pt11/timing11w.json). Für eine belastbare Messung auf Strix Halo fehlt weiterhin ein Lauf am physischen Gerät.

Die Versuche begrenzen Aufwand und Suchraum. Sie verändern keine dauerhaften Wachstumsgrenzen. Noch offen sind freie Erfindung weiterer Verfahren, zuverlässige Enthaltung bei unbekannten Wirkungen und echtes Sprachverständnis. PT12 bleibt von einer verlässlichen Übertragung und Erhaltung über Fachwechsel abhängig.

## Reproduktion

Python 3.12 und NumPy 2.3.5. Im Repository mit neuem Arbeitsordner. [GitHub Actions](https://github.com/Griggelor/VibeWeights/actions/runs/51038552382) bestätigt 557 Tests sowie alle sechs Versuche auf den 32 Linien. Der [Workflow](../.github/workflows/pt11w.yml) und der [Audit](../tests/audit11w.py) vergleichen diskrete Ergebnisse exakt und Gleitkommazahlen bis auf 0,00001. Zwei unabhängige lokale Neuaufbauten ergeben einschließlich Abstammung sieben bytegleiche Ergebnisdateien. Zeitmessungen sind davon ausgenommen.

```bash
set -eu
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
work=$(mktemp -d)
python -m unittest discover -s tests -p 'test_*11*.py'
python scripts/lineage11w.py "$work/parents" --workers 4 > "$work/lineage.json"
cmp "$work/lineage.json" docs/evidence/pt11/lineage11w.json
for trial in diagnosis query method policy selection sharing
do
  python "scripts/trial_${trial}11w.py" "$work/parents" --workers 4 > "$work/$trial.json"
done
python tests/audit11w.py "$work"
```

[Eltern](evidence/pt11/lineage11w.json) · [Diagnose](evidence/pt11/diagnosis11w.json) · [Fragen](evidence/pt11/query11w.json) · [Neuronale Methode](evidence/pt11/method11w.json) · [Wahl](evidence/pt11/selection11w.json) · [Gemeinsame Gewichte](evidence/pt11/sharing11w.json) · [Traumplan](evidence/pt11/policy11w.json)

### Gegenprobe mit identischen Eingaben

Die zusätzliche Sensitivitätsprüfung lässt sich nach obigem Aufbau separat ausführen. Folgenden Block als `$work/blind.py` speichern und mit `python "$work/blind.py" "$work/parents"` aufrufen. Der jeweilige Zufallsschlüssel enthält keine Wirkung. Die zyklische Reihenfolge der beiden Wirkungen dient nur zur Auswertung.

```python
"""Secondary sensitivity check. Same pools for both tasks, no subject in any seed."""
from pathlib import Path
import sys
import numpy as np
from random import Random
from collections import Counter
from lineage11w import SEEDS, protected, require
from trial_method11w import prepare, train, sample, WORLDS
from tasks11s import truth
from vibeweights.selection11w import select, order


def blind(seed):
    out = Counter()
    with protected(seed, Path(sys.argv[1])) as (live, *_):
        net = train(seed, prepare(seed, live.open.model), 'binary')[1]
        for j in range(128):
            key = f'w/paired/{seed}/{j}'
            x = sample(key, 'stream', 32)
            votes = net.predict(x)
            first = Random(key+'/tie').randrange(2)
            shuffled = Random(key+'/mix').sample(range(32), 32)
            for m in ('distance', 'disagree', 'random'):
                ids = order(votes, shuffled, m)[:4]
                ans = [[truth(x[i], w)[0] for i in ids] for w in WORLDS]
                out[m+'_separating'] += int(ans[0][0] != ans[1][0])
                for i, labels in enumerate(ans):
                    for k in (1, 4):
                        journal = list(zip(ids[:k], labels[:k]))
                        chosen = select(votes, journal, first)[0]
                        swapped = select(votes[:, ::-1], journal, 1-first)[0]
                        require(chosen == 1-swapped, 'position leak')
                        out[m+str(k)] += int(chosen == i)
    return dict(out)


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(5) as pool:
        total = Counter()
        for result in pool.map(blind, SEEDS):
            total.update(result)
    print(sorted(total.items()))
```
