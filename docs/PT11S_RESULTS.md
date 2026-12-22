# PT11S · Welche Erfahrung fehlt dem Netz?

22. Dezember 2026 · [Vorabplan](PT11S_PLAN.md) · [Rückkehrprobe](PT11S_RECALL.md) · [Trennprobe](PT11S_SEPARATION.md) · [Vorstufe PT11R](PT11R_RESULTS.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Journal](DEVELOPMENT_LOG.md)

**Der wichtigste Befund ist der Unterschied zwischen Wiedererkennen und neuem Können.** Das Netz kann ältere neuronale Stände für eine neue Aufgabe nutzen. Bei Floor löst die Auswahl mit Zugriff auf das Archiv 915 Paare mehr als die vergleichbare Auswahl ohne Rückkehr. Ein rein eingefrorenes Archiv kommt dabei bis auf 19 Treffer an den vollständigen Lernweg heran. Die frühere Wirkung Bounce beantwortet bereits jeden Fall richtig, in dem Floor von der Ausgangsregel Classic abweicht.

Erst eine neue Prüfung trennt alle drei Erklärungen. Dort gelingen mit gezieltem Zusatzunterricht 1.461 von 4.096 Paaren gegenüber 1.109 bei zufälliger Grenzänderung. Der Gewinn kostet alte Treffer. Die gezielten Aufgaben hat der Versuchsleiter konstruiert. Die Fähigkeit, genau solche Aufgaben eigenständig zu finden und den Erfolg über Fachwechsel zu erhalten, bleibt offen.

## Ausgangslage und Schutz

Alle 32 Linien aus PT11R, in den beiden Gruppen 3501–3516 und 3521–3536, wurden ab ihren unterschiedlichen Basen wiederhergestellt. Der [Versuchsleiter](../scripts/host11s.py) trainiert die 20 Phasen des PT11R-Paarwegs identisch nach und kontrolliert Unterrichtsquittungen, Schrittzahl und die früher dokumentierten Treffer auf fünf Kontrollsätzen je Phase. Die Endgewichte werden tatsächlich weiterverwendet. PT11R hat keine vollständigen Gewichtsdateien für den Vergleich hinterlegt. Die historischen Kontrollen belegen Übereinstimmung der dokumentierten Leistung. Die neuen Neustartprüfungen vergleichen zusätzlich Gewichte und Optimierer exakt.

Die Versuche beginnen auf privaten Kopien desselben letzten Classic-Stands. Die Quellenauswahl erhält alle 20 Stände in zufälliger Reihenfolge. Die zweite Gruppe ist getrennt in PT11R entstanden. PT11S verwendet neue Aufgaben bei bekannten Ausgangslinien. Die Gruppen teilen Architektur, Lehrplan und Auswertung. Ein beanspruchter Hauptvorteil erfordert je Gruppe einen positiven Saldo und mindestens neun von 16 Startsiegen. Ein Gleichstand zählt als solcher. Das ist eine praktische Prüfschwelle ohne Signifikanzanspruch. Prüfpaare einer Linie sind keine unabhängigen Wiederholungen.

Jeder der sechs Versuche kontrolliert 32.768 Kernentscheidungen, 8.192 ältere private Aufgaben in zwei Abrufarten, frühere Programme, Wörter und Quittungen. Alle stimmten vor und nach den Läufen überein. Das sind dieselben Schutzproben je Durchlauf. Die im Bericht genannten Altverluste betreffen veränderte Kopien. Die bestehende Population bleibt unverändert. Keine automatische Übernahme oder Versetzung.

## 1 · Wann liegt ein echter Konflikt vor?

Die [Aufgaben](../scripts/tasks11s.py) enthalten Quelle, Schwelle, bisherigen Wert, Vorzeichen, Schrittweite, Grenze und Ziel. Bei aktiver Bedingung erreicht oder übersteigt die Quelle die Schwelle. Classic addiert dann die vorzeichenbehaftete Schrittweite zum alten Wert. Im Folgenden bezeichnet *Schrittwert* das Ergebnis dieser Addition vor der neuen Wirkung.

| Wirkung | Änderung gegenüber Classic | Rolle |
|---|---|---|
| Reverse | Richtung umkehren | Neu für die Ausgangsgewichte |
| Floor | Schrittwert mindestens auf die Grenze anheben | Neu für die Ausgangsgewichte |
| Cap | Schrittwert höchstens bis zur Grenze zulassen | Früher unterrichtet |
| Bounce | Schrittwert unter der Grenze nach oben spiegeln | Früher unterrichtet |
| Anchor | Absolutes Ziel 14 anstelle des angegebenen Ziels | Früher unterrichtete Ausnahme |
| Double | Doppelte Schrittweite | Ausschließlich Prüfung |
| Mirror | Schrittwert oberhalb der Grenze nach unten spiegeln | Ausschließlich Prüfung |

Ein Paar zählt nur bei vier richtigen Bits. In beiden Aufgaben müssen Ausführung und Zielerreichung stimmen. In der Konfliktprüfung widersprechen beide Lösungen Classic, bei Übereinstimmung keine. Hier ist die zweite Aufgabe jeweils um 31 verschoben. Weitere Prüfungen verschieben Positionen um +31 oder −31, verdoppeln den Maßstab oder verändern allein die Grenze um acht. In den Grenzprüfungen wechselt das Endurteil in der Hälfte der Fälle. Die [Aufteilung](../scripts/tasks11r.py) ist invariant gegenüber den verwendeten Transformationen. Der Lernweg erhält keine Lösungen aus den Prüfklassen. Die gemessenen Prüfsätze werden vor und nach dem Lernen wiederverwendet.

Die [Auswertung](../scripts/panels11s.py) verwendet drei neue, dem Unterricht vorenthaltene deutsche Satzstellungen. Der vorab erstellte Parser muss die Angaben mit belegten Verben wiederherstellen und unbekannte Verben zurückweisen. Das Netz verarbeitet anschließend numerische Angaben. Freies Sprachverständnis wird hier nicht geprüft.

### Was wusste der letzte Stand bereits?

| Wirkung | Konflikte / 2.048 | Übereinstimmungen / 2.048 |
|---|---:|---:|
| Reverse | 128 | 1.909 |
| Floor | 81 | 1.884 |
| Cap | 98 | 1.891 |
| Bounce | 68 | 1.876 |
| Double | 124 | 1.902 |
| Mirror | 55 | 1.864 |

Bei Reverse und Floor zusammen stehen 5,10 Prozent auf Konflikten 92,60 Prozent auf Übereinstimmungen gegenüber. Auch die früher unterrichteten Wirkungen sind am letzten Classic-Stand schwach abrufbar. Ein paarweiser Vergleich mit Classic genügt deshalb noch nicht für die Zuschreibung einer eigenständigen Fähigkeit.

**Absolute Größen.** Bei Anchor gelingen dem letzten Stand nur 20 von 1.024 echten absoluten Wechseln nach positiver Verschiebung und 15 nach negativer. Der vom Versuchsleiter gezielt geladene letzte Anchor-Stand erreicht 976 und 967. Das belegt die Verfügbarkeit einer früheren Fähigkeit im Archiv. Die richtige Auswahl war in dieser Kontrolle vorgegeben.

## 2 · Welche Beispiele wählt das Netz?

In jeder der vier Wirkungen entstehen acht Blöcke. Der [Generator](../src/vibeweights/invent11s.py) erzeugt neue Fälle oder verändert bereits beobachtete Fälle und eigene Fehler. Jeder Partner verändert genau eine der sieben Angaben. Beide müssen in die Trainingsklasse fallen. Der [Versuchsleiter](../scripts/trial_questions11s.py) prüft 64 Vorschläge je Block und beantwortet ausschließlich die 16 gewählten Paare. Bei der eigenen Auswahl erhält das Netz keine Kennung der Wirkung. Nur die externe Vergleichshilfe kennt deren Struktur und konstruiert gezielt Ziel- oder Grenzübergänge.

Die fünf letzten gespeicherten Stände und die aktuelle Kopie liefern Vorhersagen. Die Wahl nach Uneinigkeit verwendet deren Varianz. Die Fehlerwahl sucht Eingaben nahe früheren Fehlern. Die Nutzenwahl beginnt mit einer Gewichtung der Uneinigkeit und passt eine rekursive Regression an. Sie schätzt den späteren Gewinn einer ganzen Auswahl anhand gemittelter Merkmale. Nach zwei Schritten mit Lernrate 0,001 misst der Versuchsleiter die Verringerung des quadratischen Wahrscheinlichkeitsfehlers auf 32 getrennten Fällen. Erst dann erreicht die Rückmeldung die Auswahl. Es gibt keine nachträgliche Zuordnung des gesamten Gewinns zu einem einzelnen Beispiel. Für die neu erzeugten Änderungen einzelner Felder entfällt der frühere Verlust für ähnliche Darstellungen.

| Auswahl | Konflikte / 8.192 | Übereinstimmung / 8.192 | Classic / 8.192 | Echte Grenzwechsel / 3.072 | Entwurfsversuche | Verworfen vor Auswahl |
|---|---:|---:|---:|---:|---:|---:|
| Gelernter Nutzen | 1.397 | 7.514 | 7.340 | 121 | 121.808 | 56.272 |
| Uneinigkeit | 1.403 | 7.489 | 7.248 | 122 | 121.933 | 56.397 |
| Eigene Fehler | 1.404 | 7.224 | 7.077 | 130 | 122.260 | 56.724 |
| Zufall aus eigenen Vorschlägen | 1.294 | 7.440 | 7.283 | 124 | 122.429 | 56.893 |
| Externe Aufgabenhilfe | 1.227 | 7.355 | 7.184 | 101 | 96.851 | 31.315 |

Je Auswahlweg über alle Linien und Wirkungen wurden 65.536 geeignete Paare betrachtet. 49.152 wurden nach der Rangbildung verworfen. 786.432 Vorhersagen auf Kandidaten, 32.768 Lehrerantworten und 32.768 zusätzliche Rückmeldefälle fallen je Weg an. Die Classic-Spalte zählt denselben älteren Prüfsatz nach vier unterschiedlichen Lernverläufen. Die Ablehnungszahlen vor der Auswahl hängen auch von der Art des Generators ab.

Die Nutzenwahl gewinnt gegenüber Zufall 31 und 72 Konfliktpaare bei jeweils zehn Startsiegen, gegenüber den extern konstruierten Fällen 51 und 119 bei zehn und zwölf Startsiegen. Gegen Uneinigkeit und Fehlernähe fehlt ein verlässlicher Vorteil. Die Fehlerwahl findet im Unterricht mehr Fälle, die Classic widersprechen, verliert jedoch 263 ältere Treffer gegenüber der Nutzenwahl. Der externe Generator konzentriert sich auf wenige vorgegebene Konstellationen. Sein Ergebnis gilt für diese Konstruktion. [Einzeldaten](evidence/pt11/questions11s.json).

## 3 · Warum schadet kurzes Nachlernen?

Der [Kurzunterricht](../scripts/trial_short11s.py) reproduziert die frühere PT11R-Prüfung mit exakt denselben ersten 32 Beispielen und dem früheren Prüfsatz. Nach acht Wiederholungen sinkt Reverse von 3.237 auf 2.970 und Floor von 3.560 auf 3.201 gelöste Paare. Die folgende Tabelle verwendet die **neuen**, nach Konflikt und Übereinstimmung getrennten Sätze. Die jeweilige Gewichtung der Fälle beeinflusst das Gesamtergebnis.

| Unterricht bei Reverse und Floor | Antworten je Linie und Fach | Konflikte / 4.096 | Übereinstimmung / 4.096 | Summe / 8.192 | Classic / 4.096 | +31 / 4.096 | −31 / 4.096 | Maßstab / 4.096 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Vorher | 0 | 209 | 3.793 | 4.002 | 3.724 | 3.379 | 3.381 | 3.465 |
| Wiederholt | 32 | 833 | 3.364 | 4.197 | 3.216 | 3.085 | 3.046 | 3.358 |
| Wechselnd | 256 | 727 | 3.676 | 4.403 | 3.549 | 3.338 | 3.318 | 3.506 |
| Vorsichtig wiederholt | 32 | 250 | 3.790 | 4.040 | 3.730 | 3.394 | 3.374 | 3.468 |
| Vorsichtig wechselnd | 256 | 259 | 3.819 | 4.078 | 3.748 | 3.409 | 3.412 | 3.478 |
| Wechselnd mit bisherigem Adam | 256 | 485 | 3.803 | 4.288 | 3.670 | 3.429 | 3.400 | 3.529 |

Alle Kopien erhalten acht Aktualisierungen mit je 32 Beispielen. Die ersten vier Varianten beginnen mit leerem Adam-Zustand. Die Lernraten betragen 0,004 und vorsichtig 0,0005. Die letzte Variante übernimmt neben den Gewichten die bisherigen Momente und die Schrittzahl des Optimierers und arbeitet mit 0,004. Hier bleibt der Paarverlust aus PT11R aktiv.

- Wiederholung gewinnt 624 Konfliktpaare, kostet aber 429 Übereinstimmungen und 508 ältere Classic-Paare. Auf den regulären gemischten Sätzen überwiegen die Verluste. Damit wird ein Teil des früheren Befunds erklärbar.
- Wechselnde Beispiele bringen bei regulärer Lernrate 206 zusätzliche Summenpunkte gegenüber Wiederholung. Der Vorteil konzentriert sich auf die zweite Gruppe. Die erste gewinnt neun Punkte und nur acht Starts. In beiden Gruppen zusammen wurden achtmal so viele Antworten gebraucht.
- Vorsichtiges Lernen erhält mehr alte Antworten. Bei wechselnden Beispielen fehlen jedoch 325 Summenpunkte gegenüber der höheren Lernrate. Auch die Fortführung des Optimierers verschiebt den Schwerpunkt in Richtung Erhalt. Keiner der geplanten Vorteile einer geringeren Lernrate oder wechselnder Beispiele erfüllt die Schwelle in beiden Gruppen.

**Unterbrechung und Rückkehr.** Nach acht Schritten folgen vier Classic-Schritte mit 128 weiteren Beispielen bei 0,004 und zwei Schritte mit 64 weiteren Fällen aus dem jeweiligen Zielfach bei 0,0005. Bei wechselnden Beispielen liegt die Summe aus Konflikten und Übereinstimmungen nach einem, vier und acht Schritten bei 4.021, 4.168 und 4.403. Nach der Unterbrechung sind es 4.520, nach der Rückkehr 4.529. Auch die Unterbrechung aktualisiert Adam und die Gewichte. Ohne zusätzliche Kontrolle lässt sich der Zugewinn keinem einzelnen Mechanismus zuschreiben.

**Andere Wirkungen.** Bei Cap und Bounce steigen unter Wiederholung die Konflikttreffer zusammen von 166 auf 775, während Übereinstimmungen von 3.767 auf 3.340 fallen. Die beiden ausschließlich geprüften Wirkungen profitieren nicht allgemein. Nach wechselndem Unterricht zu Reverse sinkt Double von 124 auf 20 Konfliktpaare. Nach wechselndem Unterricht zu Floor sinkt Mirror von 55 auf 20. [Alle Zwischenstände](evidence/pt11/short11s.json).

## 4 · Wie entscheidet das Netz über seine Weiterentwicklung?

Im [Entwicklungsversuch](../scripts/trial_path11s.py) bearbeitet eine private Kopie Floor über zwölf Blöcke mit je 16 selbst gewählten Paaren. Die Auswahl der Fragen lernt aus der Veränderung des späteren Fehlers. Jeder übernommene Lernstand beeinflusst damit die nächste Frage. In jedem Block treten folgende [Möglichkeiten](../src/vibeweights/development11s.py) unter denselben bestätigten Antworten an.

- Zwei weitere Lernschritte auf den neuen Beispielen.
- Acht von 32 Plätzen durch schon bestätigte Classic-Fälle ersetzen.
- Den früheren neuronalen Stand mit dem kleinsten Fehler auf der aktuellen Auswahl erneut einladen, Adam dafür neu beginnen und zwei Schritte üben.
- Beide verborgenen Schichten um vier Einheiten erweitern, die gelernte Funktion beim Einfügen erhalten und anschließend üben.
- Den bisherigen Stand unverändert behalten.

Nach dem Üben entscheidet der kleinste quadratische Wahrscheinlichkeitsfehler auf 32 getrennten Rückmeldefällen. Kein Weg sieht die Abschlussprüfung. Der Versuch gibt die Alternativen und ihre Bewertung vor. Welcher Weg übernommen wird, ergibt sich aus dem Unterricht. Im ähnlich aufwendigen Vergleich ersetzt ein vorsichtiger Schrittweg die Erweiterung. Die übrigen Kontrollen folgen einem einzigen Weg. Zwei davon kennen die von der Auswahl erreichte Endbreite im Voraus. Sie beginnen bereits in dieser Breite oder verteilen die Erweiterungen regelmäßig über die zwölf Blöcke.

| Lernweg | Konflikt / 2.048 | Übereinstimmung / 2.048 | Summe / 4.096 | Classic / 2.048 | Grenzwechsel / 1.024 | Bewertete Wege | Parameter je Update aufsummiert |
|---|---:|---:|---:|---:|---:|---:|---:|
| Auswahl mit Wachstum | 1.285 | 1.848 | 3.133 | 1.722 | 346 | 1.920 | 5.405.696 |
| Auswahl ohne Wachstum | 1.304 | 1.843 | 3.147 | 1.722 | 358 | 1.920 | 4.604.928 |
| Weiterüben bei Breite 32 | 478 | 1.864 | 2.342 | 1.814 | 50 | 384 | 1.151.232 |
| Volle Endbreite ab Beginn | 516 | 1.859 | 2.375 | 1.809 | 50 | 384 | 1.455.840 |
| Regelmäßige Erweiterung | 483 | 1.865 | 2.348 | 1.815 | 50 | 384 | 1.301.248 |

Jeder Weg verbraucht je Linie 384 neue Antworten und 384 Rückmeldefälle. Die Parameterzahl summiert alle trainierten Matrizen und Vektoren über die Aktualisierungen einschließlich verworfener Kopien. Sie erfasst weder die Auswertung der alten Stände noch die Suche nach Fragen. Die Auswahl prüft fünf Alternativen pro Block. Der Vergleich ohne Wachstum verbraucht dabei rund 15 Prozent weniger Parameteraktualisierungen. Es handelt sich um eine Annäherung an vergleichbaren Rechenaufwand.

Die Auswahl mit Wachstum gewinnt in 32 von 32 Linien gegen jede der drei einzelnen Fortsetzungen. Gegen die vergleichbar aufwendige Auswahl ohne Wachstum beträgt der Saldo +2 und −16, bei zwei und drei Startsiegen. Ein eigener Vorteil des Wachstums ist hier nicht belegt. Ausgehend von Breite 32 entstehen Endbreiten von 32 bis 48. Der Lernweg entscheidet sich 173-mal für Rückkehr, 87-mal für Beibehalten, 62-mal für Wiederholung, 37-mal für Wachstum und 25-mal für reguläre Fortsetzung. [Messwerte und Reihenfolgen](evidence/pt11/path11s.json).

### Gegenprobe mit identischen Fragen

Im Hauptversuch entstehen durch unterschiedliche Gewichte auch andere Fragen. Die [nachträglich vorab festgelegte Rückkehrprobe](PT11S_RECALL.md) trennt diese Einflüsse. Eine eigene Kopie erzeugt einen neuen gemeinsamen Unterricht für alle Varianten einer Linie und Wirkung. Die [Vergleichswege](../scripts/trial_recall11s.py) erhalten dieselben Aufgaben in gleicher Reihenfolge. Die Variante ohne Rückkehr erhält dafür eine zweite Lernrate. In der eingeschränkten Variante sind nur die vier unmittelbar nach Bounce gespeicherten Stände für die Rückkehr gesperrt. Alle anderen Stände bleiben verfügbar, einschließlich indirekter früherer Lernerfahrungen mit Bounce. Der eingefrorene Vergleich wählt nur einen früheren Stand nach dem jeweils gerade beantworteten Aufgabenblock aus und ändert kein Gewicht.

| Wirkung und Zugang | Konflikt / 2.048 | Übereinstimmung / 2.048 | Summe / 4.096 | Classic / 2.048 |
|---|---:|---:|---:|---:|
| Floor, alle Optionen | 1.264 | 1.845 | 3.109 | 1.749 |
| Floor, ohne Rückkehr | 332 | 1.862 | 2.194 | 1.826 |
| Floor, ohne direkte Bounce-Stände | 573 | 1.802 | 2.375 | 1.770 |
| Floor, nur eingefrorene Stände | 1.285 | 1.805 | 3.090 | 1.724 |
| Reverse, alle Optionen | 754 | 1.807 | 2.561 | 1.710 |
| Reverse, ohne Rückkehr | 377 | 1.919 | 2.296 | 1.845 |
| Reverse, ohne direkte Bounce-Stände | 669 | 1.833 | 2.502 | 1.710 |
| Reverse, nur eingefrorene Stände | 726 | 1.787 | 2.513 | 1.679 |

- Bei Floor gewinnt die vollständige Auswahl gegenüber fehlender Rückkehr um 519 und 396 Treffer bei 16 und 15 Startsiegen. Bei Reverse sind es 123 und 142 Treffer bei elf und 15 Startsiegen. Die Rückkehr ist in beiden Familien nützlich.
- Bei Floor stammen 146 von 168 gewählten Rückkehrständen unmittelbar aus Bounce. Ohne diese Stände gehen 734 Treffer verloren. Bei Reverse stammen 86 von 164 Rückkehren aus Bounce, doch der Saldo von 59 Treffern erreicht die Schwelle nicht.
- Gegenüber der Auswahl aus unveränderten Ständen beträgt der Vorteil bei Floor nur 19 Treffer mit wechselnder Richtung zwischen den Gruppen. Bei Reverse sind es 48 mit elf und zehn Startsiegen. Bei Floor kann ein erheblicher Anteil der Leistung aus dem Abruf schon gelernter Fähigkeiten stammen. [Einzeldaten](evidence/pt11/recall11s.json).

### Erkennt das Netz den Unterschied zu Bounce?

Bei einer aktiven Aufgabe mit Schrittwert v, Grenze b und Ziel z unterscheiden sich Floor und Classic beim Endurteil genau dann, wenn v < z ≤ b. In diesem Fall erfüllt auch Bounce das Ziel, weil b + |v − b| ≥ b. Die bisherige Konfliktprüfung gegen Classic kann diese beiden Erklärungen daher nicht trennen.

**Beispiel.** Schrittwert 8, Ziel 12. Die erste Grenze ist 10, die zweite 13. Classic liefert zweimal 8 und scheitert zweimal. Bounce liefert 12 und 18 und erreicht das Ziel zweimal. Floor liefert 10 und 13 und erreicht das Ziel nur im zweiten Fall. Ein vollständiger Paartreffer verlangt genau diese Unterscheidung.

Der [Zusatzplan](PT11S_SEPARATION.md) entstand nach dem Befund zur Rückkehr. Der [Versuch](../scripts/trial_separation11s.py) stellt die vier Endstände erneut her, kontrolliert ihre Entscheidungen und misst je Linie 128 neue Unterscheidungspaare. Danach erhalten zwei getrennte Kopien des vollständigen Lernwegs je 256 neue Antworten in acht Schritten. Die eine übt die gezielte Unterscheidung, die andere zufällige Grenzänderungen. Die Prüfung bleibt für beide unzugänglich.

| Lernstand | Beide richtig / 4.096 | Niedrige Grenze / 4.096 | Hohe Grenze / 4.096 | Frühere Floor-Konflikte / 2.048 | Classic / 2.048 |
|---|---:|---:|---:|---:|---:|
| Vollständige Auswahl | 1.102 | 3.173 | 2.016 | 1.264 | 1.749 |
| Ohne Rückkehr | 160 | 3.795 | 453 | 332 | 1.826 |
| Ohne direkte Bounce-Stände | 123 | 3.358 | 829 | 573 | 1.770 |
| Nur eingefrorene Stände | 1.105 | 3.127 | 2.057 | 1.285 | 1.724 |
| Danach zufällige Grenzbeispiele | 1.109 | 3.069 | 2.135 | 1.335 | 1.753 |
| Danach gezielte Unterscheidung | 1.461 | 3.033 | 2.521 | 1.496 | 1.671 |

Der gezielte Unterricht gewinnt gegen zufällige Grenzbeispiele 172 und 180 Paare, bei 16 und 14 Startsiegen. Das entspricht 8,59 Prozentpunkten. Auch die reguläre Grenzprüfung verbessert sich von 354 auf 439 echte Wechsel. Gleichzeitig verliert die gezielte Kopie 82 ältere Classic-Paare und 32 Übereinstimmungen. Mit 35,67 Prozent vollständig gelöster Unterscheidungspaare bleibt viel Spielraum. Die externe Hilfe konzentriert den Unterricht auf aktive, schwierige Fälle. Der Einfluss dieser Fallverteilung ist Teil des Eingriffs. Ein eigener Erwerb der mathematischen Regel oder eine eigenständige Erfindung dieser Gegenbeispiele ist damit nicht bewiesen. [Einzeldaten](evidence/pt11/separation11s.json).

## 5 · Wann zahlt sich eine unabhängige Quelle aus?

Der [Quellenversuch](../scripts/trial_source11s.py) enthält je Linie 1.024 neue Fälle in 16 Abschnitten unterschiedlicher Länge. Aus den 20 anonymisierten Ständen wird vor dem aktuellen Lehrerbericht anhand der bisherigen Fehler einer ausgewählt. Die erste Quelle meldet je Abschnitt mit Wahrscheinlichkeit 0,02 oder 0,30 das falsche Endurteil. Die zweite Quelle ist hier zuverlässig. Die Auswahl kennt keine Abschnittsgrenzen.

Bei jedem 16. Fall entstehen [zwei private Verläufe](../src/vibeweights/advice11s.py). Ein Verlauf verwendet die verifizierte Antwort des Startfalls, der andere den ersten Bericht. In beiden folgen acht identische öffentliche Berichte ohne weitere Rückfragen. Nach Ende des Fensters wird die Differenz der richtigen Entscheidungen ausgewertet. Sie trainiert die Anfrageentscheidung für spätere Situationen. Der frühere Vergleich aus PT11R schätzt nur den möglichen unmittelbaren Schaden anhand des Startfalls. Beide Verfahren erhalten ihre Rückmeldung zeitversetzt.

Je Variante fallen über 32 Linien 32.768 Erstberichte und 18.432 unabhängige Kontrollantworten in 2.048 Fenstern an. Die aktiven Fragen kommen hinzu. Der Saldo zieht 0,04 je aktiver Frage von der Trefferzahl ab. Die gleich teuren Kontrollantworten sind separat ausgewiesen. Diese Gewichtung ist eine Annahme. Der feste letzte Stand nutzt keine Quellen und wird nur zur Einordnung der Treffer genannt.

| Verfahren | Treffer / 32.768 | Aktive Fragen | Verpasste Fehler | Treffer nach Wechsel / 3.840 | Schädliche Standwechsel | Saldo |
|---|---:|---:|---:|---:|---:|---:|
| Acht spätere Entscheidungen | 29.361 | 7.909 | 3.062 | 3.238 | 322 | 29.044,64 |
| Unmittelbare Schätzung | 28.926 | 1.430 | 5.289 | 3.223 | 461 | 28.868,80 |
| Bei Uneinigkeit | 29.803 | 17.151 | 2.607 | 3.263 | 262 | 29.116,96 |
| Immer prüfen | 30.001 | 32.768 | 0 | 3.284 | 192 | 28.690,28 |
| Keine aktive Prüfung | 28.842 | 0 | 5.537 | 3.217 | 472 | 28.842,00 |

Schädlich heißt hier, dass bei unveränderter Wirkung der vorige Stand den aktuellen Fall gelöst hätte und der neue ihn verfehlt. Nach Wechseln zählen jeweils die ersten acht Fälle. Im kontrollierten Fenster hilft eine verifizierte erste Antwort in 80 Fällen, schadet in 40 und lässt die Trefferzahl in 1.928 unverändert. Die Summe beträgt +50 Treffer. Das sind isolierte Folgen einer einzelnen Prüfung unter festen späteren Berichten.

Die spätere Bewertung gewinnt beim Saldo gegen die unmittelbare mit neun und zehn Startsiegen, gegen Verzicht mit neun und elf sowie gegen ständige Prüfung mit 16 und zwölf. Gegen Uneinigkeit fehlen insgesamt 72,32 Punkte. Das neue Verfahren braucht dabei 9.242 aktive Fragen weniger. Die gelernte Auswahl gewinnt insgesamt 514 Treffer gegen den festen letzten Stand mit 28.847 Treffern. In den ersten acht Fällen nach Übergängen bleibt sie hinter dessen 3.387 Treffern zurück. [Einzeldaten](evidence/pt11/source11s.json).

## Widerruf, Reproduktion und Ressourcen

**Eigene Aufgaben und Wachstum.** Nach dem ersten Block der Entwicklungsauswahl werden Gewichte, Optimierer, Verlauf, bisherige Fehler und der gelernte Fragenschätzer mit einer an die Herkunft gebundenen Quittung gespeichert. Das erste gewählte Paar des zweiten Blocks wird vor der Bestätigung zurückgezogen. Seine beiden Antworten und Merkmale gehen weder in das Lernen noch in die spätere Auswahl ein. Dieselben Eingaben werden anschließend nicht erneut zugelassen. Alle späteren Blöcke werden neu erzeugt. Die 320 nachfolgenden Auswahlen haben sämtlich veränderte Belege. Insgesamt ändern sich 199 Handlungen, darunter in 26 von 32 Linien zusammen 57 Entscheidungen für oder gegen Wachstum. Alle 32 korrigierten Zustände entsprechen exakt einem vollständigen Neuunterricht ohne diese Bestätigung. Auch der unveränderte Neustart stimmt mit dem durchgehenden Lauf überein.

**Quellenverlauf.** Nach 65 Entscheidungen enthält der gespeicherte Zustand ein offenes Kontrollfenster. Je Linie wird ein früher falscher Bericht am Anfang eines späteren Prüffensters entzogen. Auch die abhängige Rückmeldung entfällt. Von 27.312 neu berechneten Folgeentscheidungen ändern sich 3.173 Auswahlen oder Rückfragen. Alle 32 Verläufe und Endzustände stimmen mit dem vollständigen Neuaufbau überein. Beide Widerrufe betreffen die beschriebenen privaten Lernwege. Das Ergebnis ist keine Garantie für beliebige Eingriffe in andere Modelle.

### Rechenaufwand

Linux x86-64, Python 3.12.16, NumPy 2.3.5, sechs parallele Arbeitsprozesse. Verstrichene Zeit je Versuch einschließlich Rekonstruktion des neuronalen PT11R-Verlaufs und Schutzprüfungen, ohne den gemeinsamen Aufbau der historischen Eltern.

| Versuch | Sekunden | Größter gemeldeter Einzelprozess in KiB |
|---|---:|---:|
| Kurzunterricht | 20,36 | 45.092 |
| Eigene Fragen | 23,77 | 47.320 |
| Entwicklungswahl mit Widerruf | 21,56 | 47.412 |
| Gleiche Fragen bei verändertem Archiv | 16,39 | 47.588 |
| Unterscheidung Floor und Bounce | 23,59 | 47.752 |
| Verzögerte Quellenwahl | 21,41 | 47.104 |

Einzelne Läufe überschnitten sich zeitlich. Bei der Entwicklungsauswahl summieren sich die gemessenen Laufzeiten der einzelnen Linien auf 5,43 Sekunden mit Wachstum und 5,39 Sekunden bei gleich großer Auswahl ohne Wachstum. Die einfache Fortsetzung benötigt 3,50 Sekunden. Die Zeiten sind keine Prognose für das Windows-Gerät mit Strix Halo. [Zeitdaten](evidence/pt11/timing11s.json) · [Eltern](evidence/pt11/lineage11r.json) · [GitHub-Prüfung](../.github/workflows/pt11s.yml).

### Reproduktion ab Repository-Wurzel

```bash
set -eu
python -m pip install numpy==2.3.5
export PYTHONPATH=src PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m unittest discover -s tests -p 'test_*11*.py'
out=$(mktemp -d)
python scripts/lineage11r.py "$out/parents" --workers 4 > "$out/lineage.json"
cmp "$out/lineage.json" docs/evidence/pt11/lineage11r.json
for trial in short questions path recall separation source
do
  python "scripts/trial_${trial}11s.py" "$out/parents" --workers 4 > "$out/$trial.json"
done
python tests/audit11s.py "$out"
```

Der [Abgleich](../tests/audit11s.py) verlangt exakte Zählwerte und Quittungen sowie maximal 0,00001 absolute Abweichung bei Fließkommazahlen zwischen Rechnern. Neustart und Widerruf werden lokal exakt verglichen. Laufzeiten sind ausgenommen.

**Entscheidung für PT11T.** Der Lernende soll selbst Aufgaben finden, an denen sich mehrere plausible Erklärungen trennen. Als Maßstab dienen die Wirkung auf neue Fälle, der Erhalt älterer Antworten und der Aufwand für bestätigte Beispiele. Feste Deutungen der aktuellen Fachnamen, eine unveränderliche Zahl von Spezialisten oder eine dauerhafte Pflicht zur Rückkehr lassen sich aus PT11S nicht ableiten.
