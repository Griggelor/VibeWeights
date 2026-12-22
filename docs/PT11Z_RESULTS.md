# PT11Z · Frühere Fähigkeiten finden und neu kombinieren

22. Dezember 2026 · [PT11Y](PT11Y_RESULTS.md) · [Sechs Arbeitsaufträge](https://github.com/Griggelor/VibeWeights/blob/0d356cd7c7830551f88c12958420542a38998a42/docs/ACTIVE_ROADMAP.md) · [Vorabplan](PT11Z_PLAN.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Der Schüler kann für eine neue Aufgabe eine passende alte Teilfähigkeit auswählen.** Unter 102 anonym angebotenen Signalen wählt er für zwei neue Aufgaben in jeweils 29 von 32 Linien den passenden früheren Ausgang für Floor bzw. Mirror. Zusammen mit zwei neuen Eingaben löst er 7.781 und 7.814 von jeweils 8.192 Fällen. Das ist eine nachträgliche Prüfung auf neuen Beispielen mit einer von uns vorgeschlagenen Familie von Kombinationen. Die Reihenfolge wird gemischt. Der Schüler erhält keine Kennung für das gesuchte Verfahren.

**Im laufenden Unterricht bleibt die Wahl zwischen ganzen Experten schwieriger.** Über 80 Lektionen pro Linie erreicht der neuronale Bewerter 74.745 von 81.920 neuen Anwendungen. Die einfache Wahl nach kleinster quadratischer Abweichung erreicht bei identischen Hinweisen und Gewichten 74.993. Steuert sie selbst den gesamten Verlauf einschließlich der Fragen, erreicht sie 74.961. Weder der neuronale Bewerter noch eine nachträgliche Vertrauenskontrolle rechtfertigen seine automatische Übernahme.

**Die alte Fähigkeit ist häufig noch verfügbar.** Nach der langen Pause erzielt die frühere Wahl mit aktuellen Gewichten 1.969 von 2.048 Treffern. Bei erneuter Wahl sind es 1.920. Schon in den folgenden sechs Lektionen liegt die Neuwahl in Summe vor dem Festhalten an der jeweils letzten Wahl dieses Fachs. Ein starrer Vorrang der alten Wahl würde sinnvolle Wechsel verhindern.

## Was wir prüfen

[32 Herkunftslinien](evidence/pt11/lineage11z.json) · [Neuaufbau](../scripts/lineage11z.py) · [Prüfprogramm](../tests/audit11z.py)

Die 16 jüngsten Linien von PT11Y (9521–9536) und 16 neue Linien (10521–10536, Wurzeln 10101–10116) durchlaufen je dieselben Vergleiche innerhalb ihrer Linie. Ein wiederholter Vorteil verlangt in jeder Gruppe eine positive Summe der Differenzen und mindestens neun strikte Siege. Gleichstände separat. Gemeinsame Simulatoren, viele Varianten und nachträgliche Prüfungen begrenzen die Aussagekraft. Die einzelnen Fälle sind keine unabhängigen Wiederholungen.

Die simulierte Welt hat Quelle, Aktivierungsschwelle, Ausgangswert, Vorzeichen, Schrittweite, Grenze und Ziel. Bei aktiver Quelle verändert sich der Wert. Floor begrenzt das Ergebnis nach unten, Mirror spiegelt oberhalb der Grenze. Raised hebt die Untergrenze um fünf an. Reverse kehrt den Schritt um, Double verdoppelt ihn. Anchor vergleicht den veränderten Wert mit der festen Marke 14. Bounce spiegelt unterhalb der Grenze und Cap begrenzt nach oben. Der Host kennt die Wirkung. Er übergibt dem Lernenden nur Eingaben und bestätigte Antworten.

Die Hauptversuche zu Wahl, Übung und Dauer verwenden denselben privaten Schüler. Die Experimente zu seltenen Regeln, neuen Merkmalen und gemeinsam genutzten Gewichten sind getrennte Versuche. Insbesondere war die Suche unter 102 Signalen im 80-teiligen Kurs noch nicht eingebaut. Die Ergebnisse sind auf künstliche Lernwelten begrenzt.

## 1 · Was geht bei der Rückkehr verloren?

[Kurs](../scripts/trial_route11z.py) · [Messdaten mit Erfolgsmasken](evidence/pt11/route11z.json)

Acht Lektionen mit Floor und Mirror, 64 gemischte Lektionen mit sechs weiteren Wirkungen unterschiedlicher Häufigkeit und acht abschließende Lektionen mit den ersten beiden Wirkungen. Die ersten beiden Fächer wechseln sich vor und nach der Pause ab. Nach ihrer jeweils letzten Präsentation liegen 64 bzw. 66 andere Lektionen vor der ersten Rückkehr.

Für jede wiederholte Wirkung prüft der Auswerter dieselben 32 verdeckten Fälle in vier Zuständen. Früher bezeichnet das gespeicherte Ergebnis des zuletzt eingesetzten Wegs bei der letzten Begegnung. Alte Wahl prüft diesen Weg mit den inzwischen geänderten Gewichten. Neuwahl bewertet den jetzt gewählten Weg nach zwölf Hinweisen und vor zusätzlichem Unterricht. Bestmöglich nimmt nachträglich den besten einzelnen verfügbaren Weg für alle 32 Fälle zusammen. Weder die Erinnerung des Auswerters an die wahre Wirkung noch dieses obere Vergleichsergebnis erreichen den Lernenden.

| Rückkehr | Blöcke | Wechsel | Früher | Alte Wahl | Neuwahl | Bestmöglich | Verloren | Gewonnen |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| Alle | 2.304 | 578 | 67.325 | 67.328 | 67.237 | 68.645 | 1.564 | 1.476 |
| Lange Pause | 64 | 14 | 1.967 | 1.969 | 1.920 | 1.972 | 70 | 23 |
| Anschließend | 192 | 51 | 5.764 | 5.764 | 5.799 | 5.916 | 108 | 143 |

Alle umfasst 73.728 Einzelprüfungen, darunter 2.048 unmittelbar nach der langen Pause und 6.144 in den folgenden sechs Lektionen. Die letzten beiden Spalten vergleichen Früher direkt mit Neuwahl. Die Prüfungen wiederholen sich je Wirkung. Es handelt sich um Ereignisse, nicht um ebenso viele einzigartige Aufgaben.

Bei festgehaltener Wahl verschwinden insgesamt 66 frühere Erfolge und 69 kommen hinzu. Der Wechsel zur neu bestimmten Wahl verliert 1.510 und gewinnt 1.419 gegenüber derselben Gewichtsbelegung mit alter Wahl. Neun der 66 beim ersten Schritt verlorenen Erfolge kommen dadurch zurück. Beim direkten Vergleich mit dem ursprünglichen Stand ergeben sich 1.564 Verluste und 1.476 Gewinne. Die beiden Zwischenschritte können dieselbe Aufgabe mehrfach verändern. Nur die Nettodifferenzen addieren sich.

Direkt nach der langen Pause kosten die neuen Entscheidungen bei gleichen Gewichten 60 richtige Anwendungen und gewinnen elf hinzu. In den folgenden sechs Lektionen gehen 106 verloren und 141 kommen hinzu. Der nachträglich beste einzelne Weg liegt über alle Wiederkehren 1.408 Treffer vor der Neuwahl. Das beziffert die hier sichtbare Lücke bei der Wahl einzelner Wege. Eine andere Zusammensetzung oder neue Gewichte könnten darüber hinausgehen.

## 2 · Eine neuronale Bewertung für eine wachsende Zahl von Verfahren

[Bewerter und Übung](../src/vibeweights/routing11z.py) · [Kontrollplan für die Rückkopplung](PT11Z_ROUTE_CONTROL.md) · [Zusatzversuch](../scripts/trial_policy11z.py) · [Daten](evidence/pt11/policy11z.json)

Ausgangspunkt ist der rekonstruierte binäre PT11W-Schüler mit zwei Ausgängen. Der neue Bewerter benutzt für jeden vorhandenen Weg dieselben 144 Parameter. Zehn Kennzahlen beschreiben unter anderem Fehler, Unsicherheit und Abstand zu anderen Prognosen. Zwölf tanh-Einheiten lernen einen Korrekturwert zum mittleren quadratischen Prognosefehler. Vor der ersten Rückmeldung ist die Korrektur null. Es gibt keine Ausgabeklasse pro Experte. Ein neu angelegter Weg wird unmittelbar nach derselben Vorschrift bewertet.

Pro Lektion stehen 96 Angebote zur Verfügung. Vier Fragen trennen unterschiedliche Prognosen, vier prüfen möglichst unsichere Übereinstimmungen. Der Lernende wählt vorläufig einen Weg und nutzt vier weitere Fragen, um ihn gegen starke Alternativen zu prüfen. Bei mindestens drei Fehlern jedes Wegs kauft er 128 Lern- und 64 Auswahlfälle. Bei jedem Kauf probiert er einen kleinen Ausgang. Bei unzureichender Anpassung oder bestätigtem Widerspruch unter fast identischen inneren Merkmalen folgen die weiteren [PT11Y-Kandidaten](../src/vibeweights/features11y.py). Ein neuer Weg muss den bisherigen quadratischen Fehler auf den Auswahlfällen um mehr als 0,005 unterschreiten. Danach wird der gesamte Bestand mit den zwölf Hinweisen neu bewertet.

24 getrennte bestätigte Folgefälle pro Block liefern für jeden Weg seine Ziel-Fehlerrate. Der Bewerter lernt daraus die relativen Unterschiede. Die Anwendung auf den verdeckten Prüfungen umfasst dagegen sowohl Ziel als auch Aktivierung. Die Aktivierung stammt weiterhin vom ursprünglichen Schüler. Die Folgeantworten werden erst nach der Wahl und Prüfung verarbeitet.

### Gleiche Hinweise und Gewichte

| Wahl | Neue Fälle | Übertragung |
|:--|--:|--:|
| neural | 74.745 | 75.301 |
| brier | 74.993 | 75.576 |
| margin | 74.959 | 75.509 |
| previous | 64.881 | 61.502 |
| tentative | 72.282 | 71.924 |

Je Spalte 81.920 Anwendungen. Neural bezeichnet die gelernte Wahl und brier den kleinsten mittleren quadratischen Fehler auf den Hinweisen. Margin wechselt vom zuletzt gewählten Weg erst bei einem Vorsprung von mehr als 0,015. Previous behält den Weg des unmittelbar vorhergehenden Blocks unabhängig von der Wirkung. Das ist eine andere Kontrolle als die nachträglich bekannte frühere Wahl desselben Fachs in Abschnitt 1. Tentative nimmt den vorläufigen Weg nach acht Hinweisen. Die vier zusätzlichen Hinweise und eine mögliche Erweiterung sind zu diesem Zeitpunkt noch nicht verfügbar.

Die endgültige Wahl weicht in 843 von 2.560 Blöcken von der vorläufigen Wahl ab. Der Zugewinn von 2.463 normalen Anwendungen gegenüber tentative enthält den Effekt neuer Wege. Er lässt sich nicht allein den vier Rückfragen zuschreiben. Gegen brier verliert neural insgesamt 248 gewöhnliche und 275 verschobene Anwendungen. In den beiden Gruppen gewinnt neural bei gewöhnlichen Anwendungen sieben und vier Linien und liegt in null bzw. zwei gleichauf.

Die Hauptmessung bewertet alle Fälle auch bei Enthaltung. Die zusätzliche Enthaltungsregel markiert 145 Blöcke, in denen nach der möglichen Erweiterung immer noch jeder Weg mindestens drei Fehler auf den Hinweisen hat. Für die verbleibenden 2.415 Blöcke ergeben sich 70.548 von 77.280 richtigen gewöhnlichen und 71.024 von 77.280 verschobenen Anwendungen. Die Markierung lässt die interne Lernfolge bestehen.

### Eigene Entscheidungen über den ganzen Kurs

Auf denselben Linien folgt eine nachträgliche Kontrolle. Jeder Weg bestimmt jetzt seine Rückfragen, Käufe und späteren Übungen selbst. Guard erlaubt dem neuronalen Bewerter die Entscheidung erst, wenn er auf den bisher sichtbaren Folgefällen insgesamt weniger Fehler verursacht hätte als brier. Bei Gleichstand entscheidet brier. Beide Alternativen stehen vor der Rückmeldung fest.

| Verlauf | Neu | Transfer | Käufe | Neue Wege | Neuronal | Enthaltung | Bytes |
|:--|--:|--:|--:|--:|--:|--:|--:|
| neural | 74.745 | 75.301 | 252 | 154 | 2.560 | 145 | 495.384 |
| brier | 74.961 | 75.490 | 247 | 152 | 0 | 142 | 472.952 |
| guard | 74.945 | 75.475 | 246 | 153 | 356 | 142 | 473.736 |

Neuronal zählt die Blöcke mit Entscheidung durch den Bewerter. Bei guard darf er 356-mal entscheiden und wählt dabei 60-mal anders als brier auf den jeweils vorliegenden Hinweisen. Bei selbstständigem Verlauf liegt guard 16 gewöhnliche und 15 verschobene Anwendungen hinter brier. Die zusätzlichen Unterrichtskosten sind geringfügig verschieden. Einschließlich Hinweisen und Folgeantworten kosten die drei Verläufe 140.544, 139.584 und 139.392 bestätigte Fälle. Auch brier führt den Bewerter zur Gegenprüfung im Hintergrund mit. Der Speichervergleich enthält dessen Gewichte.

## 3 · Eine seltene Ausnahme erkennen und anwenden

[Frageauswahl und Lernen](../src/vibeweights/rare11z.py) · [Ausführung](../scripts/trial_rare11z.py) · [Daten](evidence/pt11/rare11z.json)

Normalerweise gilt Floor. Bei aktiver Quelle ab 45 wird stattdessen der Wert 50 mit dem Ziel verglichen. Von 136 Frageangeboten sind acht verschobene Varianten mit +31. Die anderen liegen im üblichen Bereich. Nicht jede Verschiebung verändert das Ziel. Jede Wahl erhält zu 128 gemeinsamen Fällen 32 Antworten. Die zusätzlichen Eingaben und Prognosen werden vor der Antwort festgelegt.

Random wählt zufällig, agreement unsichere Übereinstimmungen, discrimination möglichst verschiedene Prognosen. Collision sucht getrennte Rohdaten mit fast gleicher zweiter versteckter Schicht. Die Regel mean erweitert nur ab einem mittleren quadratischen Anpassungsfehler von 0,055. Conflict erlaubt dies zusätzlich bei verschiedenen bestätigten Zielen für fast dieselbe Darstellung. Für den Einsatz muss ein linearer Ausgang mit zusätzlichen Rohdaten den Fehler um mehr als 0,005 verbessern. Die Auswahl erfolgt hier auf den Lernfällen. Erst die unabhängigen Prüfungen zeigen, ob sie trägt.

| Fragen | Signal | Widerspruch | Training | Einsatz | Normal | Verschoben | Wechselpaare | Stabile Paare |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| random | mean | 0 | 0 | 0 | 3.909 | 3.437 | 0 | 3.389 |
| random | conflict | 0 | 0 | 0 | 3.909 | 3.437 | 0 | 3.389 |
| agreement | mean | 6 | 0 | 0 | 3.915 | 3.470 | 0 | 3.410 |
| agreement | conflict | 6 | 6 | 3 | 3.913 | 3.441 | 8 | 3.370 |
| discrimination | mean | 4 | 0 | 0 | 3.916 | 3.407 | 0 | 3.368 |
| discrimination | conflict | 4 | 4 | 1 | 3.916 | 3.407 | 3 | 3.362 |
| collision | mean | 15 | 0 | 0 | 3.905 | 3.436 | 0 | 3.387 |
| collision | conflict | 15 | 15 | 5 | 3.907 | 3.385 | 22 | 3.308 |

Widerspruch, Training und Einsatz zählen jeweils Linien von 32. Der höchste gemessene Anpassungsfehler des kleinen Ausgangs liegt bei rund 0,0301. Normal und Verschoben messen je 4.096 binäre Zielantworten. Die Verschiebung um +37 erzeugt gegenüber dem Ausgangsfall 569 Paare mit Zielwechsel und 3.527 mit stabilem Ziel. Bei Paaren müssen beide Antworten stimmen.

Bei collision lösen bestätigte Widersprüche in 15 Linien zusätzliches Training aus. Fünf Linien verwenden den neuen Weg. Er löst 22 Wechselpaare, zugleich sinkt die Summe richtiger stabiler Paare um 79. Der neue Weg reagiert auf die absolute Lage auch dort, wo die Ausnahme nicht gelten sollte. Die künftige Prüfung muss die Ausnahme und ihren Geltungsbereich getrennt bestätigen.

## 4 · Wann sind zusätzliche Merkmale nützlich?

[Modelle und Auswahl](../src/vibeweights/novel11z.py) · [Versuch](../scripts/trial_novel11z.py) · [Daten](evidence/pt11/novel11z.json)

Zwei unabhängig erzeugte normalverteilte Eingaben a und b ergänzen die sieben bisherigen Größen. Der frühere Schüler sieht sie nicht. Drei Experimente pro Linie prüfen das Vorzeichen von a, den Vergleich a > b und die Frage, ob das Vorzeichen von a mit der Aktivierungsentscheidung übereinstimmt. Jede Aufgabe hat 512 Lernfälle und 256 verdeckte Fälle je Linie. Jede Tabellenspalte zählt 8.192 binäre Zielentscheidungen. Die Modelle werden getrennt aus Beispielen gelernt. Sie müssen die drei Aufgaben nicht selbst aus einem gemischten Strom trennen.

| Merkmale | Vorzeichen | Vergleich | Kombination |
|:--|--:|--:|--:|
| old | 4.152 | 4.081 | 4.141 |
| raw | 8.113 | 8.098 | 4.097 |
| all_raw | 8.041 | 7.968 | 4.073 |
| raw_net | 8.073 | 8.045 | 4.108 |
| bridge | 7.914 | 7.912 | 4.200 |
| neurons | 7.949 | 7.949 | 4.478 |
| scoped | 7.922 | 7.912 | 4.165 |
| scoped_net | 7.959 | 7.949 | 4.565 |

Old nutzt nur die 48 früheren inneren Merkmale, raw nur die beiden neuen Eingaben und all_raw alle neun Rohwerte. Bridge erhält die 48 Merkmale und beide neuen Eingaben. Raw_net und neurons ergänzen zwölf lernbare tanh-Einheiten auf allen Rohwerten bzw. der erweiterten Darstellung. Alle verwenden 240 volle Trainingsschritte. Scoped und scoped_net erproben je vier Teilmengen der neuen Eingaben gemeinsam mit den bisherigen Merkmalen. 128 zusätzliche Validierungsfälle entscheiden anhand des logarithmischen Fehlers. Die Auswahl kennt die Fachkennung nicht.

Für den Vergleich beider neuer Eingaben wählen beide Suchwege in jeder Linie beide Koordinaten. Für das Vorzeichen genügt eine, doch das neuronale Verfahren wählt in elf Linien beide. Bei der Kombination wählt es dreimal keine zusätzliche Koordinate. Die Wirkung einer Teilmenge auf die Vorhersage ist ein Hinweis auf ihren Nutzen. Sie beweist keine kausale Abhängigkeit. Die beste Kombination im ersten Versuch löst nur 4.565 von 8.192 Fällen.

### Mehr Lernzeit oder eine andere Verbindung?

[Zusatzplan](PT11Z_CONTROLS.md) · [Produktversuch](../scripts/trial_product11z.py) · [Daten](evidence/pt11/product11z.json)

Neue Eingaben und Prüfungen derselben Aufgaben. Short und long trainieren dasselbe Netz auf den früheren Merkmalen und zwei neuen Koordinaten für 240 bzw. 1.440 Schritte. Linear lernt eine regularisierte logistische Regression aus diesen Merkmalen ohne Produkte. Die weiteren Verfahren nehmen zusätzlich die Produkte jeder alten Größe mit jeder neuen Koordinate auf. Raw verwendet dafür die ursprünglichen sieben Eingaben. Blank nimmt 48 Merkmale eines zufällig initialisierten Netzes, hidden die 48 erlernten Merkmale, activation nur die binäre Aktivierungsprognose und both die erlernten Merkmale samt Aktivierungsprognose. Der Ausgang wird in acht Newton-Schritten angepasst.

| Variante | Vorzeichen | Vergleich | Kombination |
|:--|--:|--:|--:|
| short | 7.950 | 7.990 | 4.447 |
| long | 7.970 | 7.976 | 7.619 |
| linear | 7.982 | 8.007 | 4.112 |
| raw | 8.046 | 8.017 | 7.793 |
| blank | 8.033 | 8.007 | 7.665 |
| hidden | 7.970 | 7.971 | 7.951 |
| both | 7.970 | 7.971 | 7.984 |
| activation | 8.118 | 8.105 | 8.097 |

Längeres Training allein gewinnt in allen Linien zusammen 3.172 Kombinationen. Die erlernten Merkmale mit Produkten gewinnen gegenüber dem untrainierten Netz mit Produkten weitere 286 korrekte Fälle. Die vorgegebene Aktivierungsprognose erreicht 8.097. Sie passt unmittelbar zur konstruierten Aufgabe. Ihre Verwendung wurde von uns vorgeschlagen. Das motiviert die nächste Prüfung.

### Findet der Schüler den brauchbaren früheren Bestandteil selbst?

[Plan der verblindeten Prüfung](PT11Z_DISCOVERY.md) · [Auswahl](../src/vibeweights/discovery11z.py) · [Versuch](../scripts/trial_discovery11z.py) · [Daten](evidence/pt11/discovery11z.json)

Auf neuen Fällen bieten wir 102 frühere Signale in je Linie zufälliger Reihenfolge an. Es sind zweimal 48 versteckte Einheiten, vier interne Prognosen und zwei vorhergesagte Ausgänge. Die Vorzeichen bzw. binären Entscheidungen bilden die Kandidaten. Der Lerner sieht weder die ursprünglichen Positionen noch die Namen des gesuchten Signals. In der ersten Aufgabe bleibt die Kombination mit der Aktivierung erhalten. In zwei weiteren muss der Vergleich a > b mit der tatsächlichen Floor- bzw. Mirror-Zielentscheidung übereinstimmen.

Für jeden Kandidaten lernt search auf 384 Beispielen einen Ausgang aus seinem binären Wert, den beiden neuen Eingaben und den zwei Produkten. Die übrigen 128 Fälle wählen nach kleinstem quadratischem Fehler. Der ausgewählte Kandidat wird auf allen 512 Lernfällen neu angepasst. Given stellt die vorher hervorgehobene Aktivierungsprognose bereit. Linear sucht ohne Produkte, random wählt zufällig und blank durchsucht ein gleich großes zufällig initialisiertes Netz. Je Suchlauf 102 Anpassungen und eine erneute Anpassung. Given und random benötigen nur die abschließende Anpassung. Die Anzahl der Antwortfälle ist gleich.

| Auswahl | Aktivierung | Floor | Mirror |
|:--|--:|--:|--:|
| search | 8.104 | 7.781 | 7.814 |
| given | 8.100 | 4.763 | 5.073 |
| linear | 4.255 | 4.753 | 4.749 |
| random | 5.585 | 5.510 | 5.332 |
| blank | 6.450 | 5.976 | 5.808 |

Bei Floor und Mirror findet search in jeweils 29 von 32 Linien genau den früheren Ausgang für diese Wirkung. Für die Aktivierung wählt es elfmal die explizite Prognose und 21-mal eine versteckte Einheit. Mit 8.104 gegenüber 8.100 korrekten Fällen ist die gezielte Vorgabe bei der Aktivierung praktisch gleichauf. Auf allen drei Aufgaben übertrifft search die Suche im untrainierten Netz und die Suche ohne Produkte in jeder Linie. Auch die zufällig initialisierten Signale tragen bereits Informationen über ihre Eingaben. Der Vergleich mit blank ist deshalb wichtiger als der Vergleich mit einer bloßen Münze.

Die Ergebnisse belegen, dass die Auswahl von Teilfähigkeiten aus Beispielen in dieser Familie funktioniert. Sie belegen weder ein freies Erfinden mathematischer Operationen noch eine unbegrenzte Kombination beliebiger Experten. Die Prüfung umfasst jeweils einen früheren Bestandteil und zwei neue Eingaben. Die gesuchten alten Entscheidungen sind in den Zielregeln absichtlich enthalten.

## 5 · Was soll der Schüler zusätzlich üben?

[Übungssteuerung](../src/vibeweights/routing11z.py) · [Kursdaten](evidence/pt11/route11z.json)

Alle sieben Verläufe lernen regulär aus den 24 Folgeantworten jeder Lektion und übernehmen dieselben 252 Kaufzeitpunkte des Hauptwegs. Jede Wiederholung ist ein zusätzlicher Schritt für die Wahl oder für die Anwendung. Bei der Wahl lernt der neuronale Bewerter nochmals aus den damals verfügbaren Kandidaten und Rückmeldungen. Bei der Anwendung passt der Schüler für den auf diesen 24 Fällen besten Weg einen privaten linearen Korrekturterm an. Der ursprüngliche Weg bleibt unverändert. Dieses Üben kostet keine neuen Lehrerantworten. Wahl- und Anwendungsschritte unterscheiden sich im Rechenaufwand.

Diagnose priorisiert hohe frühere Fehlerraten geteilt durch eins plus die Zahl der Wiederholungen. Ist die gewählte Route schlechter als die beste sichtbare Alternative, liegt ein Auswahlanteil vor. Die Fehler der besten Alternative zählen als Anwendungsanteil. Bei beiden Anteilen wird abwechselnd geübt. Ohne verbleibenden Auswahlanteil übt der Schüler die Anwendung, auch bei fehlerfreien Beständen. Das sind Diagnosen auf 24 Fällen, keine Gewissheit über die Ursache.

| Übung | Wahl | Anwendung | Bekannt | Neu | Transfer | Aufbau | Bytes |
|:--|--:|--:|--:|--:|--:|--:|--:|
| diagnose | 715 | 1.845 | 56.492 | 74.745 | 75.301 | 154 | 495.384 |
| none | 0 | 0 | 56.301 | 74.732 | 75.239 | 160 | 509.408 |
| route | 2.560 | 0 | 55.798 | 74.109 | 74.529 | 160 | 509.408 |
| apply | 0 | 2.560 | 56.508 | 74.836 | 75.328 | 157 | 507.400 |
| joint | 1.280 | 1.280 | 56.262 | 74.468 | 74.947 | 157 | 507.400 |
| cyclic | 1.280 | 1.280 | 56.220 | 74.438 | 74.924 | 158 | 508.184 |
| late | 1.280 | 1.280 | 56.320 | 74.608 | 75.124 | 160 | 509.408 |

Bekannt prüft nur die Zielentscheidung für 61.440 zuvor bestätigte Folgefälle mit der damals gewählten Route und dem Endstand. Die ursprüngliche Route kann zwischen Verläufen abweichen. Neu und Transfer zählen jeweils 81.920 Fälle. Aufbau zählt angenommene Ergänzungen. Bytes enthält deren Parameter, Normierung, gegebenenfalls Kombinationsindizes, private Korrekturgewichte und neuronale Wahlgewichte über alle Linien. Stammnetz, Verlauf, Übungsdaten und temporäre Rechenfelder sind ausgenommen.

None lässt Zusatzübungen aus. Route und apply üben jeweils nur eine der beiden Aufgaben. Joint wechselt je Block, cyclic übt viermal in jedem vierten Block, late viermal in den letzten 20 Blöcken. Die festen Regeln üben in diesem Versuch jeden der ersten 40 Blöcke zweimal. Diagnose erreicht insgesamt 1.485 verschiedene Unterrichtsblöcke und verwendet 1.146 seiner 2.560 Schritte in der zweiten Kurshälfte auf dort entstandenes Material. Damit ändern sich auch die geübten Inhalte.

Diagnose gewinnt gegenüber cyclic 307 neue und 377 verschobene Anwendungen mit wiederholtem Vorteil in beiden Gruppen. Gegenüber keiner Zusatzübung bleiben nur 13 und 62 Treffer mehr, ohne wiederholten Vorteil. Gegenüber reinem Üben der Anwendung fehlen 91 und 27 Treffer. Die folgenden Kontrollen prüfen eine wichtige Einschränkung dieses Vergleichs.

### Lokale Gegenprobe zur Abdeckung des Unterrichts

Nachträgliche Auswertung derselben 32 Linien. Die fünf festen Regeln wiederholen jetzt jeden der 80 Blöcke genau einmal in ihrer bisherigen Zeitverteilung. Bei den gemischten Wegen wechselt die Operation nach jedem Schritt. Gleicher Kaufplan, derselbe Diagnoseweg. Das Verfahren muss den ursprünglichen Hauptlauf vor jedem Vergleich exakt reproduzieren.

| Weg | Neue Fälle | Transfer | Strikte Siege von diagnose bei neuen Fällen, je Gruppe | Bei Transfer |
|---|---:|---:|---:|---:|
| apply | 74.889 | 75.422 | 5 und 4 | 7 und 4 |
| route | 74.409 | 74.853 | 14 und 13 | 13 und 10 |
| joint | 74.603 | 75.102 | 10 und 10 | 12 und 10 |
| cyclic | 74.632 | 75.142 | 8 und 9 | 10 und 9 |
| late | 74.673 | 75.184 | 10 und 9 | 9 und 10 |

Der Vorteil gegenüber cyclic auf gewöhnlichen Fällen erfüllt jetzt die Vergleichsregel nicht mehr. Die Verteilung der Inhalte hat also Einfluss auf die Schlussfolgerung. Reine Anwendung bleibt in der Summe stärker. Die Diagnose legt künftig eine gezieltere Prüfung des Lernsignals für die Wahl nahe.

### Trägt die gelernte Wahl beim Teilen von Gewichten?

[Gemeinsame Gewichte](../scripts/trial_share11z.py) · [Bewerter nach dem Teilen](../src/vibeweights/share11z.py) · [Daten](evidence/pt11/share11z.json) · [Zusatzprüfung](../scripts/trial_veto11z.py) · [Zusatzdaten](evidence/pt11/veto11z.json)

Separater PT11R-Aufbau mit acht Lektionen und neun vollständigen Ständen wie in PT11Y. Vor dem endgültigen Teilen bildet der Schüler je Lektion 64 schwierige Vergleichspaare mit geänderter Richtung oder Grenze. Er wählt die acht Paare mit der größten Empfindlichkeit gegenüber dem vorläufigen Teilen oder zieht acht zufällig. Beide Wege kosten 128 zusätzliche bestätigte Fälle je Linie. Die endgültige Belegung nutzt allein die ursprünglichen Kontrollen und bleibt für alle Wahlvarianten identisch.

Dieser separate Bewerter ist eine regularisierte lineare Regression. Sie lernt aus acht Unterrichtsbeobachtungen je Linie, aus Statistiken der Hinweise und den gemessenen Paarerfolgen eine Rangfolge für die neun Experten vorherzusagen. Das prüft eine spezielle Korrektur nach dem Teilen. Der allgemein verwendbare neuronale Bewerter des 80-teiligen Kurses wird hier nicht eingesetzt.

| Weg | Paare | Verlust zum Archiv | Gewinn zum Archiv | Verlust zur Standardwahl | Gewinn zur Standardwahl |
|:--|--:|--:|--:|--:|--:|
| full | 131 | 0 | 0 | 33 | 41 |
| shared | 123 | 41 | 33 | 0 | 0 |
| repair | 41 | 113 | 23 | 106 | 24 |
| random_guard | 36 | 114 | 19 | 108 | 21 |
| budget | 122 | 26 | 17 | 35 | 34 |
| veto | 101 | 58 | 28 | 38 | 16 |
| oracle | 165 | 50 | 84 | 22 | 64 |

Jedes Verfahren erhält insgesamt 2.048 verdeckte Trennpaare aus Floor und Mirror. Full verwendet alle ursprünglichen Stände. Shared verwendet gemeinsame Gewichte und wählt nach quadratischem Fehler auf 64 neuen Hinweisen. Repair wählt über die selbst gefundenen Gegenbeispiele und random_guard über gleich viele zufällige. Budget aktiviert eine zufällige Auswahl ganzer Experten innerhalb des verfügbaren Gewichtsbudgets. Gegenüber dem vollständigen Archiv sinkt die Summe aktiver Parameterbytes von 3.453.696 auf 2.442.480, um 29,28 Prozent. Hinzu kommen bei gelernter Korrektur 2.096 Bytes je Linie sowie die Indizes der geteilten Gewichte. Budget belegt 2.278.480 Bytes. Das vollständige Archiv bleibt zusätzlich erhalten.

Mit der ursprünglichen Wahl gehen durch die geteilten Gewichte 39 Erfolge verloren und 18 kommen hinzu. Bei anschließender Standardwahl sind es zusätzlich zwei Verluste und 15 Gewinne. Die erlernte Korrektur verliert beim gleichen zweiten Schritt 93 und gewinnt 24. Die gezielt gewählten Gegenbeispiele sichern der Korrektur keinen wiederholten Vorteil gegenüber Zufall.

In der [nachträglichen Kontrolle](PT11Z_CONTROLS.md) lässt veto die Korrektur nur unter Wegen zu, die beim quadratischen Fehler höchstens 0,005 vom besten entfernt liegen. Damit kommen 60 Treffer gegenüber repair hinzu. Gegenüber shared fehlen immer noch 22. Oracle nimmt den nachträglich besten einzelnen Weg je Prüfgruppe. Auch damit gelingen nur 165 Paare. Die verfügbare Fähigkeit selbst ist hier ein wesentlicher Engpass. Jede Linie konnte das ursprüngliche Archiv mit identischen Prüfantworten wiederherstellen.

## 6 · Kosten, Nachvollziehbarkeit und Grenzen des Langkurses

| Wirkung | Blöcke | Kauf | Aufbau | Enthaltung | Fälle je Test | Neu | Transfer |
|:--|--:|--:|--:|--:|--:|--:|--:|
| floor | 256 | 10 | 1 | 9 | 8.192 | 7.788 | 7.788 |
| mirror | 256 | 7 | 1 | 7 | 8.192 | 7.871 | 7.871 |
| raised | 512 | 30 | 17 | 21 | 16.384 | 15.114 | 15.114 |
| reverse | 448 | 61 | 38 | 35 | 14.336 | 12.912 | 12.903 |
| double | 384 | 53 | 33 | 29 | 12.288 | 10.818 | 10.722 |
| anchor | 320 | 69 | 53 | 29 | 10.240 | 9.058 | 9.719 |
| bounce | 256 | 15 | 7 | 10 | 8.192 | 7.499 | 7.499 |
| cap | 128 | 7 | 4 | 5 | 4.096 | 3.685 | 3.685 |

Jede Linie beginnt mit zwei Ausgängen. Insgesamt trainiert der Hauptweg 528 Vorschläge und übernimmt 154 Erweiterungen, drei bis sechs je Linie. Es entstehen 101 kleine Ausgänge, eine Kombination, 23 Anschlüsse mit zusätzlichen Rohdaten, sieben private neuronale Verbindungen und 22 eigene Experten. In 124 der 154 Lektionen mit Erweiterung wird der hinzugekommene Weg sofort ausgewählt. In 1.169 Lektionen ohne Erweiterung wird ein früher hinzugekommener Weg eingesetzt. Die Anzahl ist keine Zählung voneinander unabhängiger Kompetenzen.

Insgesamt 30.720 eingangs gestellte Fragen, 61.440 anschließende Rückmeldungen und 48.384 zusätzliche Unterrichts- und Auswahlfälle. Das ergibt 140.544 bestätigte Fälle, unabhängig von der Anzahl darin enthaltener Zielgrößen. Für den Transfer werden dieselben 32 gewöhnlichen Prüfungen jeder Lektion zusätzlich abwechselnd um +15 und −15 verschoben und die Zielwerte neu berechnet. Die beiden Ergebnisse sind deshalb verbunden. Fünf der acht Wirkungen haben identische Trefferzahlen in beiden Spalten. Die Verschiebung prüft nur eine Form von Transfer. Die acht Wirkungen kommen unterschiedlich oft vor. Der Gesamtscore gewichtet häufige Fächer stärker.

[Zeitmessungen](evidence/pt11/timing11z.json) · [Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/51067853718) · [Workflow](../.github/workflows/pt11z.yml) · [Journal](DEVELOPMENT_LOG.md)

Die lokalen Laufzeiten auf Linux-CPU mit Python 3.12 und NumPy 2.3.5 umfassen auch Vorbereitung und Kontrollen. Ein BLAS-Thread je Prozess, sechs Prozesse für den Neuaufbau und fünf je Hauptmessung. Die Arbeit an der zweiten Reproduktion lief teilweise parallel. Keine Messung am physischen Windows-Gerät mit Strix Halo.

| Teil | Sekunden |
|---|---:|
| Rekonstruktion | 52,91 |
| Seltene Ausnahme | 9,39 |
| Zusätzliche Merkmale | 17,87 |
| Gemeinsame Gewichte | 41,27 |
| Kurs mit sieben Übungsvarianten | 61,85 |
| Kombinationen und längeres Training | 22,71 |
| Begrenzte Korrektur nach dem Teilen | 37,49 |
| Eigenständige Wahlverläufe | 49,62 |
| Verblindete Merkmalswahl | 11,59 |

Höchster gemeldeter Einzelprozesswert 50.404 KiB. Über die einzelnen Kursprozesse aufsummiert beansprucht diagnose 19,52 Sekunden, none 16,30, route 16,72, apply 18,31, joint 17,94, cyclic 16,98 und late 17,22. Die aktiven Parameterbytes in den Tabellen schließen die aufbewahrten Originale, die Übungserfahrungen und den vorübergehenden Arbeitsspeicher nicht ein.

### Schutz und Quellenentzug

- Vor und nach jedem Versuch kontrolliert der Host je Linie die Herkunft, unveränderte Elternstände, 1.024 Entscheidungen des Weltbildkerns und 256 private Antworten. Dieselben geschützten Fälle werden mehrfach geprüft. Es gibt keine automatische Übernahme von Gewichten, Verfahrenswahl oder Regeln.
- Der Hauptkurs wird nach 40 Blöcken wiederaufgenommen. Der Entzug entfernt anschließend in einer eigenen Prüfung die erste übernommene Erweiterungslektion aus dem Verlauf. Fragen, Käufe, Bewerter, Übung und abhängige Gewichte werden ab dem davor liegenden Stand neu berechnet. Abgleich mit einem von Grund auf bereinigten Lauf. In jeder Linie ändern sich die Gewichte der Wahl und des Bestands. Die Auswahl der Folgefragen ändert sich in 2.202 späteren Blöcken, die Kaufentscheidung in 283. Die bedingte Wahl guard wird gesondert auf Wiederaufnahme und Entzug geprüft.
- Bei der seltenen Regel wird der private Zustand neu geladen und die Quelle der 32 Zusatzantworten entfernt. Der neuronale Versuch mit zusätzlichen Koordinaten und die längere Produktkontrolle bauen die Kombination nach Entzug der ersten 256 Lernfälle neu auf. Bei der Suche unter 102 Signalen werden nach Entzug von 128 Fällen auch Auswahl und Anpassung des früheren Merkmals neu berechnet.
- Beide Prüfungen zum Teilen nehmen den Stand nach drei Lektionen wieder auf und bauen den Verlauf ohne die fünfte einschließlich privater Korrektur neu auf. Kontrolliert werden die beschriebenen Eingriffe. Sie sind keine allgemeine Garantie für beliebige spätere Änderungen des Systems.

### Reproduktion ab Repository-Wurzel

Python 3.12 mit NumPy 2.3.5. Im Prüflauf werden alle Versuche neu berechnet. Der Verlauf mit eigener Wahl gleicht seinen Hauptweg zusätzlich mit der gespeicherten Referenz ab. Der Audit vergleicht alle diskreten Werte und Masken exakt sowie Fließkommazahlen bis auf 0,00001. Zwei lokale Aufbauten ergaben bytegleiche Abstammungs- und Ergebnisdateien. GitHub Actions bestand 592 Tests und reproduzierte alle acht Versuche nach diesen Prüfkriterien. Laufzeiten stehen separat.

~~~bash
set -eu
export PYTHONPATH="$PWD/src:$PWD/scripts" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m unittest discover -s tests -p 'test_*11*.py'
out=$(mktemp -d)
python scripts/lineage11z.py "$out/parents" --workers 4 > "$out/lineage.json"
cmp "$out/lineage.json" docs/evidence/pt11/lineage11z.json
for trial in rare novel share route product veto policy discovery; do
  python "scripts/trial_${trial}11z.py" "$out/parents" --workers 4 > "$out/$trial.json"
done
python tests/audit11z.py "$out"
~~~

In den Kursdaten beschreibt events je Lektion die endgültige Wahl, die Erweiterungsart, die Zahl der Versuche, die Enthaltungsmarkierung, neue und verschobene Treffer, einen Wechsel seit der vorläufigen Wahl und den Kauf. Die sechs Aktionsnummern beginnen bei null und stehen für Wiederverwendung, Ausgang, Kombination, zusätzlichen Rohdatenzugang, private Verbindungen und eigenen Experten. Returns enthält Blockindex, frühere Wahl, neue Wahl vor Zusatzunterricht, besten Einzelweg im Nachhinein und vier Erfolgsmasken in der Reihenfolge aus Abschnitt 1. Jobs nennt Übungszeitpunkt, Herkunftsblock und geübte Operation. Alle Indizes beginnen bei null. Masken beginnen mit dem höchstwertigen Bit. Die erste Vergleichsgruppe sind die rekonstruierten Linien.

<details>
<summary>Zusätzliche lokale Kontrolle mit genau einer Wiederholung je Unterrichtsblock</summary>

Diese Diagnose entstand nach Auswertung der Stundenpläne. Als coverage.py im Ausgabeverzeichnis mit den rekonstruierten Eltern speichern und dort mit denselben Umgebungsvariablen ausführen. Die Ausgabe nennt Treffer auf neuen und verschobenen Fällen und die jeweilige Zahl strikter Siege des Hauptwegs in den zwei Gruppen. Diese zusätzliche Auswertung läuft separat vom GitHub-Workflow.

~~~python
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch
import json
from lineage11z import SEEDS, DATA, protected, digest, compare
import trial_route11z as host

fixed = ('apply', 'route', 'joint', 'cyclic', 'late')
original = host.drill


def spread(mode, step, history, count):
    if mode not in fixed:
        return original(mode, step, history, count)
    n = 4*int(step % 4 == 3) if mode == 'cyclic' else 4*int(step >= 60) if mode == 'late' else 1
    jobs = []
    for i in range(count, count+n):
        assert history[i]['j'] == i <= step
        op = mode if mode in ('apply', 'route') else ('route' if i % 2 == 0 else 'apply')
        history[i]['visits'] += 1
        jobs.append((i, op))
    return jobs


def test(seed):
    ref = json.loads((DATA/'route11z.json').read_text())['rows'][SEEDS.index(seed)]
    with protected(seed, Path('parents')) as (live, _, _, _, proof):
        base = host.train(seed, host.prepare(seed, live.open.model), 'binary')[1]
        args = seed, base, host.materials(seed), digest([seed, base.state(), proof['parent'],
                                                       host.curriculum(seed)])
        assert host.course(*args, 'diagnose')[0] == ref['arms']['diagnose']
        plan = [e[-1] for e in ref['arms']['diagnose']['events']]
        result = dict(seed=seed, diagnose=ref['arms']['diagnose']['scores']['neural'])
        with patch.object(host, 'drill', spread):
            for m in fixed:
                r = host.course(*args, m, plan=plan)[0]
                assert r['steps'] == 80 and plan == [e[-1] for e in r['events']]
                result[m] = r['scores']['neural']
        return result


if __name__ == '__main__':
    with ProcessPoolExecutor(5) as pool:
        rows = list(pool.map(test, SEEDS))
    for m in fixed:
        print(m, [sum(r[m][i] for r in rows) for i in (0, 1)],
              [[g['wins'] for g in compare(rows, lambda r: r['diagnose'][i]-r[m][i])]
               for i in (0, 1)])
~~~

~~~text
apply [74889, 75422] [[5, 4], [7, 4]]
route [74409, 74853] [[14, 13], [13, 10]]
joint [74603, 75102] [[10, 10], [12, 10]]
cyclic [74632, 75142] [[8, 9], [10, 9]]
late [74673, 75184] [[10, 9], [9, 10]]
~~~

</details>
