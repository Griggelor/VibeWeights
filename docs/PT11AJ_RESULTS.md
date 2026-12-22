# PT11AJ · Was lässt sich auf eine neue Situation übertragen?

22. Dezember 2026 · [Vorabplan](PT11AJ_PLAN.md) · [Daten](evidence/pt11/state11aj/) · [Lokaler Leser und Quellen](VIDEO11AJ.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Eine gelernte Umkehrung lässt sich auf drei ungeübte Regelgruppen anwenden.** Das gelingt dem Leser, der aus Beispielen einen passenden Operator auswählt. Er benötigt vorgegebene Bausteine. Die beiden frei trainierten neuronalen Vergleiche deuten keine der drei ausgelassenen Gruppen vollständig richtig. Bei echten Fotos und Filmen begrenzt die Wahrnehmung den Erfolg selbst der richtigen Regel auf 705 von 1.120 vollständig richtigen Anwendungen je Gruppe.

**Die bewegliche Aufteilung von Gewichten hilft bei der Benennung und teilweise beim Weiterlernen.** Der wachsende Kopf erreicht die vorgegebene Lernschwelle in fünf von zwölf Vergleichen, die feste Trennung in sechs. Bei Foto und Film zusammen bleibt jedes Verfahren darunter. Eine ergänzende Untersuchung zeigt zwei Ursachen, die sich überlagern können. Die Darstellung verwischt, welche Beobachtung von welchem Kanal stammt. Die Klassifikation der späteren Filmabschnitte gelingt zudem nur in rund 47 Prozent der Fälle.

| [Vorab festgelegtes Ziel](PT11AJ_PLAN.md) | Beobachtung | Erreicht |
|---|---|---|
| Wirkung und nächster Schritt aus Film | 98 und 31 Treffer gegenüber 121 und 33 beim Einzelbild | Nein |
| Wiederkehr nach starker Verdeckung | 68/135 gefunden, 75/135 Enthaltungen während der Verdeckung | Nein |
| Drei neue Regelgruppen | 3/3 richtig gedeutet, jeweils 62,95 % vollständig angewandt | Ja |
| Nutzen der Rückfragen | Alle 152 unsicheren Fälle ausgelassen, Gleichstand mit ständigem Verzicht | Nein |
| Wechsel mit unabhängiger Bestätigung | 10.381/12.288 gegenüber 10.545 bei offener Suche | Nein |
| Zahl benötigter neuer Belege | Wachsende Variante erreicht eine Schwelle weniger als feste Trennung | Nein |

Damit ist eines von sechs Kriterien erfüllt. [Nachrechnung](../tests/audit11aj.py) und [Zusammenfassung](evidence/pt11/state11aj/summary.json) trennen die vorab definierten Ziele von den ergänzenden Diagnosen. Keine Änderung des Weltbildkerns, automatische Zusammenführung oder Versetzung zu PT12.

## 1 · Handgriffe, Wirkung und nächste Tätigkeit

Bei [Breakfast](../scripts/breakfast11aj.py) stehen jeweils 96 Bilder zur Verfügung. 36 Lehr- und 13 Prüfpersonen nach dem Ausschluss dreier Lehrpersonen mit ähnlichen Küchenansichten. Die 501 ausgewählten Filme sind dateiseitig eindeutig. Die Lehrperson leitet aus den Tätigkeitsnamen grobe Wirkungen wie „gehalten“, „getrennt“, „erhitzt“ oder „vermischt“ ab. Das ist ein Ersatzmaß. Tatsächlicher Füllstand, Temperatur und Bearbeitungserfolg wurden im Datensatz nicht separat gemessen. Die Raumtrennung bleibt trotz Bildvergleich unbestätigt.

An Bild 150, 300, 450 und 600 wird ohne Angabe einer Schnittgrenze geprüft. Eine begonnene Tätigkeit zählt weder zur abgeschlossenen Vorgeschichte noch zum nächsten neu beginnenden Schritt. Die Lehrperson verwendet nur Zeitpunkte mit zwei folgenden Tätigkeiten. Der aktuelle Zustand bezeichnet die letzte abgeschlossene Wirkung oder „noch keine“. Die vier Ausgaben sind getrennte Vorhersagen. 871 Lehr- und 355 Prüfzeitpunkte. In den Prüfbelegen gibt es zwölf letzte Tätigkeiten mit mehreren folgenden Wirkungen und sechs Wirkungsgruppen mit mehreren vorherigen Tätigkeiten.

| Eingabe am festen Zeitpunkt | Aktueller Zustand | Nächste Wirkung | Nächste Tätigkeit | Geordnetes Paar |
|---|---:|---:|---:|---:|
| Letztes Bild | 135 | 121 | 33 | 7 |
| Film ohne Namen | 139 | 98 | 31 | 9 |
| Abgeschlossene Tätigkeitsnamen | 352 | 157 | 103 | 54 |
| Namen und Film | 345 | 138 | 80 | 58 |

Bei der nächsten Wirkung gewinnt der Film 39 Einzelentscheidungen gegen das Standbild und verliert 62. Bei der nächsten Tätigkeit sind es 22 Gewinne und 24 Verluste. Mit verratenen Endzeitpunkten gibt es 1.049 Lehr- und 391 Prüfstellen. Der Film erreicht dann 145/102/37/20 Treffer in derselben Spaltenfolge, das Einzelbild 137/114/33/13. Die bekannten Tätigkeiten verraten den aktuellen Zustand fast direkt.

In der separaten [physikalischen Kontrolle](evidence/pt11/state11aj/bench.json) teilen sich 144 Paare dasselbe letzte Bild. Die Bewegungsrichtungen sind entgegengesetzt. Der Film trifft die künftige Ruhezone 277/288-mal, die vorgegebene Griffgeschichte 179-mal und das Einzelbild 115-mal. Beide geordneten Folgeschritte stimmen bei 252, 147 bzw. 104 Fällen. Das zeigt, dass Bewegungsbelege in dieser vereinfachten Welt nutzbar sind. Für mehrstufige Küchenhandlungen fehlt dieser Vorteil.

## 2 · Identität nach einer Unterbrechung

Die [MOT16-Prüfung](../scripts/track11aj.py) erfasst 135 Ereignisse auf 88 Spuren in sieben Filmen. Die Lehrperson wählt Abschnitte mit mindestens zwei aufeinanderfolgenden Bildern bei höchstens 10 Prozent Sichtbarkeit. Als Start dienen zwei frühere Rahmen mit fünf Bildern Abstand und mindestens 65 Prozent Sichtbarkeit. Der nächste Prüfpunkt ist das erste erneute Erreichen von mindestens 65 Prozent. Weitere Prüfungen erfolgen fünf und fünfzehn Bilder später, sofern die Spur dann sichtbar genug ist. Jeder Punkt geht von den ursprünglichen Beobachtungen aus. Es gibt keine Aktualisierung anhand einer vermuteten Fundstelle.

| Zeitpunkt | Fälle | Bewegung richtig | Aussehen richtig | Zusammen richtig | Zusammen fremde Spur | Zusammen enthalten |
|---|---:|---:|---:|---:|---:|---:|
| Rückkehr | 135 | 64 | 65 | 68 | 27 | 35 |
| Fünf Bilder später | 101 | 55 | 60 | 65 | 13 | 21 |
| Fünfzehn Bilder später | 80 | 43 | 52 | 55 | 10 | 15 |

Das Verfahren vergleicht Bewegung und Größenänderung mit Farbhistogrammen aus drei Bereichen. Vorschläge kommen aus dem öffentlichen Detektor. Nur 80/135 Rückkehren haben einen Vorschlag mit mindestens 0,4 Schnittfläche relativ zur Vereinigungsfläche. Die kombinierte Wahl trifft 68, liegt 2,96 Prozentpunkte über der Bewegung und verwechselt 27 statt 40 fremde Spuren. Bei ähnlicher Konkurrenz 60/115 richtige Zuordnungen. Während starker Verdeckung enthält sie sich 75/135-mal und ordnet 51-mal einer anderen Spur zu. Eine geometrische Überlappung bei fast verdecktem Objekt ist kein sicherer Identitätsnachweis. Die wechselnden Nenner begrenzen Aussagen über eine Verbesserung mit der Zeit.

Beim separaten Wechsel von IXMAS-Kamera 1 auf Kamera 5 wird das gleiche Ereignis durch visuelle Ähnlichkeit in einer umsortierten Sammlung 43/77-mal gefunden. Mit vorgegebener Handlungsklasse 55/77. Das ist Ereigniszuordnung zwischen Sensoren. Die Aufgabe bleibt getrennt von der Spurverfolgung.

## 3 · Übertragung einer Bedingung

Die [Methodenprüfung](METHODS11AJ.md) umfasst 56 Lehrzeilen. „Umgekehrt“ kommt nur zusammen mit den einzelnen Bild- und Filmbegriffen vor. Negiertes UND, ODER und XOR einschließlich der Synonyme fehlen vollständig. Der Schüler bestimmt aus vier Kandidaten die am besten zu den Beispielen passende Abbildung. 40 Tabellenwerte und vier Fehlersummen benötigen 44 Skalarplätze. Die beiden frei trainierten Vergleiche haben je 44 stetige Gewichte. Gleich viele Plätze bedeuten unterschiedliche Vorannahmen und Rechenkosten.

| Zurückgehaltene Verbindung | Richtige Endwege der Komposition | Davon vollständig richtig | Vollständig richtig mit alter Tabelle, linearem oder nichtlinearem Kopf |
|---|---:|---:|---:|
| Negiertes UND | 1.037 | 705 | jeweils 0 |
| Negiertes ODER | 792 | 705 | jeweils 0 |
| Negiertes XOR | 717 | 705 | jeweils 0 |

Je 1.120 Foto-Film-Paare über vier Schüler. Die richtigen Gruppenzugehörigkeiten, die gesamte Bedingungstabelle und der Weg müssen zugleich stimmen. Die drei Vergleiche lösen das bekannte positive UND ebenfalls 705-mal vollständig. Die Komposition enthält sich bei einem unbekannten und einem widersprüchlichen Ausdruck. Die beiden neuronalen Köpfe antworten bei Widerspruch. Der Plan ist ein einfacher vorgegebener Verzweigungsgraph. Die Anzahl unterschiedlicher Sprachprüfungen bleibt klein. Es gibt keinen Beleg dafür, dass die Schüler diese Operationen selbst erfunden haben.

## 4 · Lohnt eine weitere Beobachtung?

[Gemessen](QUESTIONS11AJ.md) wurde die Wahl auf den 152 Fällen mit kleinem Abstand der beiden führenden Handlungsklassen. Bei allen 456 Zusatzbeobachtungen stimmt die vorab gespeicherte Bedingung für einen Antwortwechsel mit der tatsächlichen Neuberechnung überein. Das prüft die Entscheidungsrechnung. Welche Antwort richtig ist, folgt daraus noch nicht.

| Strategie | Richtig | Falsch | Gesamtwert nach Kosten |
|---|---:|---:|---:|
| Direkt | 48 | 104 | −56 |
| Späteres Zeitfenster | 55 | 97 | −45,04 |
| Zweite Kamera | 82 | 70 | −0,16 |
| Ähnlichste unabhängige Lehraufnahme | 27 | 125 | −120,80 |
| Ständige Enthaltung | 0 | 0 | 0 |
| Gelernte Auswahl | 0 | 0 | 0 |

Das spätere Fenster ändert 25 Antworten, die zweite Kamera 68 und die andere Aufnahme 87. Beim separat ausgeführten Lernverfahren fallen genau 152 erste Merkmalsberechnungen und keine Abrufe an. Auch bei den 47 unsicheren Fällen ohne künstliche Verdeckung oder Auflösungsreduktion wählt es stets Enthaltung. Die zweite Kamera trifft dort 25-mal. Acht Varianten zweier widersprüchlicher Kalibrierszenen werden gemeinsam zurückgenommen. Der neue Grenzwert, die Tabelle und das Ergebnis stimmen nach Neustart überein. Keine Wahl änderte sich. Der Erfolg in PT11AI galt einer anderen, binären Aufgabe mit möglicher Klärung der Anweisung.

## 5 · Expansion, Trennfragen und Rückkehr

[Acht neue Linien für diesen Vergleich](SWITCH11AJ.md), Startzahlen 16525 bis 16528 und 17525 bis 17528. Je Aufgabe 48 gemeinsame Antworten, pro lernender Strategie 96 Kontrollantworten, dann 128 frische Anwendungen. Die getrennte Bestätigung verwendet 48 gezielte Fälle zur Diagnose und 48 unabhängig gezogene Antworten zur Wahl. Das verringert die zur Wahl nutzbare Stichprobe.

| Verfahren | Stabil von 8.192 | Revidiert von 4.096 | Gesamt |
|---|---:|---:|---:|
| Frühere Wahl | 6.682 | 1.412 | 8.094 |
| Jüngster Weg | 6.694 | 3.295 | 9.989 |
| Feste Menge | 6.650 | 3.863 | 10.513 |
| Offene Suche | 6.677 | 3.868 | 10.545 |
| Gleichförmige Bestätigung | 6.650 | 3.838 | 10.488 |
| Gezielte Bestätigung | 6.630 | 3.808 | 10.438 |
| Getrennte Bestätigung | 6.655 | 3.726 | 10.381 |

Bei 31 revidierten Vorschlägen ergibt der Vergleich der Kandidaten mit dem bisherigen Weg auf gezielten Fällen +19,42 Prozentpunkte, auf unabhängigen +6,25 und auf frischen +7,33. Bei sieben stabilen Vorschlägen sind es −34,23, −8,04 und −10,71. Die Trennfälle überzeichnen hier beide Richtungen. Nur tatsächlich eingeholte Antworten zählen als Beobachtungen.

Zusätzlich wurden 96 neue private Experten aufgebaut. Einer bestand seine Bestätigung, die abgesicherte Erweiterung erreichte 10.457/12.288. Nach Entfernen der Zusatzspalte stimmten in allen 96 Fällen die früheren Ausgaben exakt überein. Das sichert die Rückkehr bei dieser Erweiterung. Eine Zusammenführung mehrerer Experten wurde nicht freigegeben.

## 6 · 192 Lektionen mit identischem Parameterbudget

[Vier geschützte Linien](../scripts/course11aj.py) erhalten je 320 Fotos und 598 Filmbeispiele, abwechselnd 96 Lektionen pro Fach. Jede Versuchskopie verwendet 50.304 verfügbare Gewichte, 1.536 Adam-Aktualisierungen und 92.376 Beispieldarbietungen einschließlich Wiederholungen. Die Modelle werden privat neu initialisiert. Die feste Trennung teilt die 96 inneren Einheiten gleichmäßig auf. Der gemeinsame Kopf nutzt alle Einheiten für beide Aufgaben. Die wachsende Variante beginnt mit je 24 aktiven Einheiten. Alle sieben Runden erhält das Fach mit dem höheren, auf die Klassenzahl normierten Vorhersageverlust vor der jeweiligen Übung vier weitere Einheiten aus der Reserve. Dieser Vorgang endet nach zwölf Zuteilungen. Der Rechenaufwand der aktiven Einheiten ist daher verschieden.

| Variante | Fotos nach 48 / 96 / 192 Lektionen, je 320 | Filme nach 48 / 96 / 192 Lektionen, je 1.120 |
|---|---|---|
| Feste Trennung | 256 / 265 / 275 | 403 / 467 / 511 |
| Gemeinsam | 242 / 259 / 275 | 411 / 466 / 523 |
| Bedarfsgesteuert | 253 / 268 / 278 | 397 / 460 / 528 |

Am Ende verwenden die wachsenden Schüler 44, 40, 40 und 40 Einheiten für Fotos. Die Filme stammen aus einem späteren Fenster derselben Prüfpersonen. Nur ausreichend lange Aufnahmen kommen infrage. Die geringere Trefferquote gegenüber den frühen Ausschnitten in PT11AI kann deshalb nicht als Lernverlust interpretiert werden.

### Wie viele Lehrpaare reichen aus?

Bei jeweils 256 balancierten Prüfentscheidungen gilt die erste Messung mit mindestens 192 Treffern als Erreichen der Schwelle. Lehrbudgets von 8, 16, 32, 64 und 128 Paaren sind ineinander enthalten. Einzelfälle und Ansichten können in verschiedenen Paaren wiederkehren. Die erste und zweite Aufgabe prüfen Klassengleichheit innerhalb eines Fachs. Die dritte verlangt Übereinstimmung zweier neuer binärer Gruppierungen über Fächer hinweg. Die lineare Probe sieht Differenzbeträge, Produkte und Summen der Merkmale.

| Darstellung | Foto–Foto, erste Schwelle je Schüler | Film–Film | Foto–Film | Erreicht |
|---|---|---|---|---:|
| Ursprüngliche Merkmale | – / – / – / – | – / – / – / – | – / – / – / – | 0/12 |
| Feste Trennung | 64 / 16 / 32 / 32 | 64 / 128 / – / – | – / – / – / – | 6/12 |
| Gemeinsamer Kopf | 16 / 16 / 128 / 64 | – / – / – / – | – / – / – / – | 4/12 |
| Bedarfsgesteuert | 16 / 16 / 16 / 32 | – / 128 / – / – | – / – / – / – | 5/12 |

Ein Strich bedeutet, dass auch bis 128 Lehrpaare keine Messung die Schwelle erreichte. Ein erstes Überschreiten garantiert keinen dauerhaften Erhalt. Bei den Fotos ist der Bedarf der wachsenden Variante in zwei Linien niedriger als bei fester Trennung, in zwei gleich. Beim Film erreicht sie die Schwelle einmal weniger.

### Ergänzende Diagnose nach der Hauptmessung

Die ursprüngliche Paarabbildung ist symmetrisch. Sie kann vertauschte Rollen in gleich großen Klassenvektoren zusammenfallen lassen. Die [Diagnose mit perfekten Klassen](../scripts/diagnose11aj.py) isoliert den Effekt der Darstellung. Bei der [Wiederholung mit den tatsächlichen Vorhersagen](../scripts/pair11aj.py) stimmen alle 20 ursprünglichen Trefferzahlen mit dem Hauptlauf überein. Die Zusatzverfahren wurden nach Kenntnis der Schwäche untersucht. Die Ergebnisse sind explorativ.

| Foto–Film, je 1.024 Entscheidungen | 8 | 16 | 32 | 64 | 128 |
|---|---:|---:|---:|---:|---:|
| Ideale Klassen, ursprüngliche Darstellung | 570 | 553 | 600 | 531 | 584 |
| Ideale Klassen, geordnete Paare | 580 | 663 | 748 | 846 | 970 |
| Erkannte Klassen, ursprüngliche Darstellung des Kurses | 492 | 511 | 532 | 521 | 467 |
| Erkannte Klassen, geordnete Paare | 528 | 568 | 566 | 573 | 537 |
| Alle geordneten Produkte der Klassenscores | 544 | 580 | 583 | 588 | 563 |
| Auswahl allein anhand der Lehrpaare | 507 | 562 | 580 | 588 | 549 |

Bei der Auswahl werden in vier Teilprüfungen alle Lehrpaare entfernt, die ein Foto oder einen Film mit den gerade bewerteten Paaren teilen. Die Inhalte anderer Ansichten können trotzdem verwandt sein. Bei 128 Lehrpaaren steigt die Leistung von 45,61 auf 53,61 Prozent. Die stets verwendete Produktdarstellung als fester Vergleich schafft 54,98 Prozent. Keines dieser Verfahren erreicht 75 Prozent.

Eine zusätzliche Obergrenze kennt neben den perfekten Kategorien auch die Struktur der Aufgabe als Übereinstimmung zweier Gruppierungen. Mit 64 Lehrpaaren verbindet sie die bekannten Gleichheiten und Gegensätze zu 1.024 richtigen Anwendungen. 305 davon betreffen noch nicht gezeigte Klassenpaare. Bei acht Lehrpaaren sind 286 herleitbar und 738 offen. Diese Zusatzannahmen stehen den Schülern im Hauptversuch nicht zur Verfügung.

### Schutz und Wiederaufnahme

Nach 96 Lektionen werden Gewichte, Zuteilungen, Verlustspeicher, Adam-Zustände und Wiederholungsindizes wieder eingelesen. Der Zufallsstrom ist je Lektion aus Startzahl, Fach und Runde reproduzierbar. Alle zwölf Endstände entsprechen ununterbrochenen Läufen. Nach gemeinsamem Entzug von sieben Filmansichten und Wiederholungen pro Lauf stimmt der Neuaufbau mit unabhängig gefilterten und neu indizierten Daten überein. Bei fester Trennung bleiben die Fotogewichte gleich. Bei wachsender Zuständigkeit darf der Entzug auch spätere Zuteilungen beeinflussen.

274.240 Prüfungen der ruhenden Ausgaben bei fester und wachsender Trennung ohne Änderung. 34.816 frühere Textanwendungen je Leser im Kurs bestätigt. Bei allen acht Wechsel- und vier Kurslinien stimmen die jeweiligen Referenzen für Kern, Eltern und geschützte Wege. Die [lokale Wiederholung](VIDEO11AJ.md) des wachsenden Schülers 16521 liefert nach Laden des privaten Stands dieselben 70/80 und 128/280 Treffer. Der Test ersetzt keine Auswertung an beliebigen eigenen Filmen.
