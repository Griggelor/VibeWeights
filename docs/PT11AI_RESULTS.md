# PT11AI · Hilft früherer Unterricht bei einer neuen Aufgabe?

22. Dezember 2026 · [Vorabplan](PT11AI_PLAN.md) · [Daten](evidence/pt11/transfer11ai/) · [Nachrechnung](../tests/audit11ai.py) · [Quellen und Aufrufe](VIDEO11AI.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Ja, bei einem eng begrenzten Gruppenentscheid.** Nach 128 Lektionen hilft das vorherige Benennen bei gleicher Zahl neuer Belege im Mittel um 8,44 Prozentpunkte bei Fotos und 3,21 bei Filmen. Die neuen Entscheidungen beruhen auf den bereits gelernten Klassen. Ob die Schüler eine eigene Methode entwickeln oder eine gelernte Beziehung auf eine andere Welt übertragen, bleibt offen.

**Die stärkste Lücke zeigt sich im nächsten Handlungsschritt.** Bei 138 mehrdeutigen Verläufen trifft die Filmprognose 56-mal, die bekannte Folge vergangener Tätigkeiten allein 67-mal. Bei der Objektverfolgung gelingt der Verzicht auf eine Antwort während vollständiger Unsichtbarkeit. Die Rückkehr wird in allen sechs natürlichen Fällen verpasst.

Fünf der sechs [vorab definierten Ziele](evidence/pt11/transfer11ai/summary.json) sind numerisch erreicht. Die Kriterien für die Objektverfolgung enthalten keine Mindestzahl für das Wiederfinden. Der Vorsprung beim Expertenwechsel beträgt nur sieben Anwendungen. Kein automatischer Wechsel, keine Verdichtung, kein Eingriff in den Weltbildkern und keine Versetzung zu PT12.

## Unterricht und Transfer

Vier [rekonstruierte Schüler](../scripts/course11ai.py) mit den Startzahlen 16521, 16522, 17521 und 17522 erhalten je 320 Fotos und 598 kurze Filme. Jeder durchläuft vier voneinander getrennte Versuchsbedingungen. Gleiches Material, gleiche Reihenfolge je Fach, gleiche Startgewichte, 64 Lektionen pro Fach und acht Adam-Schritte je Lektion. Bei jedem Schritt bis zu 64 Beispiele aus dem bisher gesehenen Material desselben Fachs. Im Wechsel folgt auf eine Foto- eine Filmlektion. Im Block folgen auf 32 Fotolektionen alle 64 Filmlektionen und die übrigen 32 Fotolektionen. Zwischenergebnisse gehen nicht an den Lernenden.

Die [neuronalen Köpfe](../src/vibeweights/course11ai.py) haben je 96 innere Einheiten und elf Ausgaben. Jedes Beispiel wird einzeln normiert und auf 512 Eingaben mit Nullen ergänzt. Für Fotos zählen die ersten fünf Ausgaben, für Filme alle elf. Das Fach ist vorgegeben. Der gemeinsame Kopf teilt Gewichte, Optimierer und Ausgabeplätze. Die privaten Köpfe verfügen insgesamt über doppelt so viele Parameter. Das Experiment trennt diesen Kapazitätsunterschied nicht von der Wirkung der Trennung. Alle Köpfe werden für den Versuch neu initialisiert, sie sind keine Fortsetzung gespeicherter visueller PT11AH-Gewichte.

| Unterricht | Fotos nach 32 / 96 / 128 Lektionen, je 320 | Filme nach 32 / 96 / 128 Lektionen, je 1.540 |
|---|---|---|
| Getrennt, Wechsel | 235 / 264 / 272 | 899 / 1.041 / 1.070 |
| Getrennt, Block | 252 / 252 / 272 | noch ungeübt / 1.070 / 1.070 |
| Gemeinsam, Wechsel | 222 / 261 / 270 | 863 / 1.028 / 1.063 |
| Gemeinsam, Block | 252 / 233 / 265 | noch ungeübt / 1.054 / 1.028 |

Mit getrennten Köpfen ist der Endstand in beiden Reihenfolgen gleich. In der Blockfolge verliert der gemeinsame Kopf während der Filmarbeit 19 richtige Fotoantworten. Beim anschließenden Fotounterricht verliert er 26 richtige Filmantworten. Im Wechsel liegt er am Ende um zwei Foto- und sieben Filmantworten hinter den getrennten Köpfen. Der Vergleich begründet keine dauerhafte Architekturvorgabe.

### Lernen mit wenigen neuen Belegen

Bei unveränderten Köpfen lernt eine neue lineare Zuordnung mit Regularisierung eine binäre Gruppierung aus 4, 8, 16 oder 32 Belegen der getrennten Kalibriergruppe. Die Teilmengen sind ineinander enthalten. Die Lehrperson legt eine bislang ungeübte Aufteilung der fünf Blumen- bzw. elf Handlungsklassen fest. Die Probe vergleicht die Ausgabevektoren der getrennten Wechselkurse mit den Eingangsmerkmalen und mit denselben Kursen nach zufälliger Vertauschung der Benennungen. Die Probe sieht keine richtigen Klassen der Prüfaufnahmen. Nur die Auswertung verwendet sie.

| Fach und Eingang der Probe | 4 | 8 | 16 | 32 | Mittel |
|---|---:|---:|---:|---:|---:|
| Foto, zuvor benannt | 197 | 251 | 283 | 286 | 79,45 % |
| Foto, ursprüngliche Merkmale | 190 | 216 | 242 | 261 | 71,02 % |
| Foto, vertauschte Ziele | 188 | 178 | 169 | 172 | 55,23 % |
| Film, zuvor benannt | 877 | 915 | 1.210 | 1.278 | 69,48 % |
| Film, ursprüngliche Merkmale | 851 | 985 | 1.113 | 1.133 | 66,27 % |
| Film, vertauschte Ziele | 768 | 787 | 866 | 817 | 52,56 % |

Pro Budget 320 Foto- und 1.540 Filmentscheidungen über die vier Schüler. Beim Film reichen acht neue Beispiele für 915 statt 985 Treffer. Bei 16 und 32 Belegen liegen in beiden Fächern alle vier Schüler über dem jeweiligen Vergleich mit Eingangsmerkmalen. Die höheren Mittelwerte zeigen einen Nutzen der passenden Vorkenntnisse für diese Gruppierung. Die Kosten der vorherigen Benennung sind darin nicht enthalten. Vier Startzahlen, wiederverwendete Prüfmedien, abhängige Kameraansichten und je eine gewählte Gruppierung erlauben keine allgemeine Aussage über die Lerngeschwindigkeit.

### Schutz und Widerruf

Nach 64 Lektionen werden Gewichte, Adam-Zustände, Zufallszustand und Wiederholungsspeicher neu geladen. Beide Wechselkurse stimmen nach dem Neustart mit unterbrechungsfreien Läufen überein. In allen vier privaten Wechselkursen werden die sieben Filmbelege der ersten Kombination aus Person und Tätigkeit gemeinsam zurückgenommen, über Ansichten und Wiederholungen hinweg. Der Neuaufbau stimmt mit einem unabhängig gefilterten und neu indizierten Bestand überein. Die Filmgewichte ändern sich, der Fotozustand bleibt exakt gleich.

In 187.260 Vergleichen im jeweils ruhenden privaten Fach bleiben die Ausgabevektoren gleich. Dazu kommen 8.704 alte Textanwendungen je Schüler und Leser, zusammen 34.816 je Leser. Die früheren seltenen und abhängigen Wege, Elternzustände, Siegel und Kernprüfungen stimmen mit den Referenzen überein. Die acht Linien der Wechselprüfung werden zusätzlich gegen PT11AG und die Schutzwerte aus PT11AH geprüft. Die neuen Köpfe haben keinen Schreibweg in den Kern. Die Versuche messen Unterricht auf privaten Kopien und keine dauerhafte Aktualisierung eines produktiven Modells.

## Vorhersage im Lehrvideo

[Breakfast Actions](VIDEO11AI.md) liefert 501 zugeordnete Filme, 1.121 Lehrstellen bei 38 Personen und 138 Prüfstellen bei 13 anderen Personen. Nach dem gleichen ersten Arbeitsschritt müssen im Lehrmaterial mindestens zwei verschiedene Fortsetzungen auftreten. Auch die gesamte bisherige Folge muss mehrdeutig sein. 90 Prüfstellen liegen unmittelbar nach der ersten Tätigkeit. Die Lehrperson liefert Segmentgrenzen und die bisherige Folge als Tätigkeitsnamen. Pausen werden ausgelassen. Nur Abschnitte mit mindestens 20 Bildern und zwei nachfolgenden Tätigkeiten kommen in die Prüfung. Das ist eine Auswahl anhand der Annotationen. Eine garantierte Raumtrennung ist mit den verfügbaren Kennungen nicht belegt.

Der [Lerner](../scripts/breakfast11ai.py) erhält die letzten 20 Graubilder bis zum Schnitt. Bewegungsenergie, Schwerpunkt, Differenzen und Erscheinungsmerkmale ergänzen die kodierte Vergangenheit. Es gibt keine Audioeingabe. Dateiname, Rezeptname und Kamera sind keine Eingaben. Das Gericht ist eine grobe Zielkategorie. Für die geordnete Folge müssen beide nächsten Tätigkeiten stimmen.

| Verfahren | Nächste Tätigkeit | Gericht | Geordnete Folge |
|---|---:|---:|---:|
| Bildfolge | 56 | 97 | 45 |
| Nur bisherige Tätigkeiten | 67 | 103 | 48 |
| Häufigste Fortsetzung je bisheriger Folge | 66 | 103 | 47 |
| Letztes Einzelbild | 60 | 95 | 41 |
| Umgekehrte Folge | 61 | 96 | 45 |
| Erste zehn Bilder durch fremden Lehrclip ersetzt | 44 | 90 | 31 |
| Aus den letzten zwei Bildern linear rekonstruierte Bewegung | 59 | 96 | 41 |

Je 138 Entscheidungen. Bei der nächsten Tätigkeit gewinnt die Filmvariante sieben Fälle gegenüber dem Einzelbild und verliert elf. Die geforderten fünf Prozentpunkte Vorsprung über beide Vergleiche fehlen. Das Bild kann in dieser Darstellung die bekannte Handlungsgeschichte sogar entwerten. Ein nächster Versuch sollte gezielt die Veränderung des Gegenstands vor und nach einem Handgriff prüfen.

## Objekte über Zeit

Die [Verfolgung](../scripts/track11ai.py) verwendet 1.999 vollständige Bilder aus 30 DAVIS-Filmen und 61 Identitäten. Nur das erste Bild liefert Objektmasken. Danach verfolgen vorwärts und rückwärts geprüfte Bildpunkte die Bewegung. Bei zu wenigen Punkten versucht der Tracker, lokale Merkmale des Anfangsbilds wiederzuerkennen. Spätere Masken dienen ausschließlich der Wertung. Alle Eingangsidentitäten sind im ersten Bild vorhanden.

| Vorhersage bei 3.868 sichtbaren Objektzeitpunkten | Richtig | Fremde Identität | Hintergrund oder außerhalb | Enthalten |
|---|---:|---:|---:|---:|
| Verfolgung | 2.407 | 96 | 221 | 1.144 |
| Fester Anfangspunkt | 1.799 | 592 | 1.477 | 0 |
| Letzte Lage und Bewegung des Trackers fortgeschrieben | 2.581 | 338 | 949 | 0 |

62,23 % gegenüber 46,51 % beim festen Punkt. Die Fortschreibung erreicht 66,73 % und verwechselt häufiger Objekte. Bei mehreren sichtbaren Identitäten gelingen der Verfolgung 1.849/2.940 Treffer. Wenn die sichtbare Fläche unter die Hälfte des Anfangswerts fällt, gelingen 99/354. Die Flächenänderung kann auch durch Abstand oder Perspektive entstehen. Vollständig unsichtbar sind Objekte an 55 Zeitpunkten. Der Tracker enthält sich 55-mal, beim ersten sichtbaren Bild danach aber ebenfalls 6/6-mal.

In der separaten [Zusatzprüfung](evidence/pt11/transfer11ai/stress.json) liegt für fünf Bilder eine künstliche Sichtblende über der Szene. Direkt danach 21/61 Treffer gegenüber 47/61 ohne Blende. Die feste perspektivische Verformung allein ergibt ebenfalls 47/61. Über die folgenden fünf Bilder 97/301 nach Blende, 209/301 unverändert und 205/301 bei geänderter Geometrie. Eigene Versuche mit anderen Ansichten desselben Gegenstands bleiben nötig.

## Aus Beispielen unterrichtete Bedingungen

[24 Demonstrationen](METHODS11AI.md) lehren einem symbolischen Leser drei vollständige Tabellen für zwei Gruppenwerte. Für die Ausführung kommen die echten Vorhersagen des Fotokopfs und des Filmkopfs zum Einsatz. Verglichen werden ein gespeicherter Satzschlüssel, die frühere Wortzerlegung mit festem XOR und die aus den Beispielen bestimmte Bedingung. Die alte Wortzerlegung erhält nur die für sie darstellbare Paar- und Wegaufgabe. Die binären Operationen sind im alten Verfahren nicht frei lernbar.

| Anweisung | Richtige Wege mit gelernter Regel, je 1.540 | Vollständig korrekt mit gelernter Regel | Mit festem XOR vollständig | Mit Schlüssel vollständig |
|---|---:|---:|---:|---:|
| Bekanntes XOR | 1.264 | 1.251 | 1.251 | 1.251 |
| Neu formuliertes XOR | 1.264 | 1.251 | 1.251 | 0 |
| Neu formuliertes UND | 1.395 | 1.251 | 0 | 0 |
| Neu formuliertes ODER | 1.399 | 1.251 | 0 | 0 |

Die Bedingung selbst stimmt bei vier von vier Formulierungen gegenüber zwei und einer. Bei korrekter Deutung, beiden richtigen Gruppen und richtigem Weg ergeben sich 81,23 % gegenüber 40,62 % und 20,31 %. Die 1.540 Anwendungen je Formulierung sind wiederholte Medienpaare über vier Schüler. Es bleiben nur vier verschiedene Sprachaufgaben. Unbekannte Zusatzwörter werden ignoriert. Der kleine Verzweigungsgraph ist vorgegeben. Die früheren Rasterleser laufen als Regression. Die Messung belegt weder selbst entdeckte Logik noch das Lesen beliebiger Ablaufpläne.

## Rückfragen

[Die gelernte Auswahl](QUESTIONS11AI.md) nutzt zunächst Kamera 1. Nur die angeforderte zusätzliche Ansicht wird ausgewertet. Das Zeitfenster derselben Kamera überlappt den ersten Blick um 16 von 20 Bildern. Kamera 5 zeigt dasselbe Ereignis aus einem anderen Blickwinkel. Die ideale Klärung liefert allein die Aufgabenrichtung. Im Hauptlauf 80 Lehr-, 57 Kalibrier- und 77 Prüfszenen mit 3/2/2 getrennten Personen, je 16 abhängige Varianten.

| Preis je Hilfe | Mittlerer Nutzen der Auswahl | Beste feste Handlung | Deren Nutzen | Merkmalsaufrufe der Auswahl bei 1.232 Fällen |
|---|---:|---|---:|---:|
| 0,02 | 0,4475 | Klären | 0,3761 | 1.624 |
| 0,08 | 0,4140 | Klären | 0,3161 | 1.624 |
| 0,25 | 0,3511 | Direkt antworten | 0,1981 | 1.506 |

Bei 0,08 werden 498-mal direkte Antwort, 60-mal Zeitfenster, 332-mal Kamerawechsel, 308-mal Klärung und 34-mal Verzicht gewählt. Nach dem Entzug aller 16 Varianten einer widersprüchlichen Kalibrierszene stimmt der Neuaufbau mit dem Neustart überein. Im Hauptlauf ändert sich keine Wahl. Die sechs weiteren Personenrotationen bestätigen die Richtung des Vorteils für jeden Preis. Zusammen 21/21 positive Vergleiche mit überlappenden Personen und Szenen. Das ist eine ergänzende Empfindlichkeitsprüfung.

## Wechsel und Traum

[Acht rekonstruierte Linien](SWITCH11AI.md), 96 Aufgaben und 12.288 anschließende Anwendungen. Je lernender Strategie 48 Belege für die Wahl und 48 für die unabhängige Bestätigung. Nach mindestens vier Nettoerfolgen dürfen die beiden geprüften Wege mit allen Antworten neu bewertet werden. Sonst Rückkehr zur festen Menge mit aktualisierter Schätzung.

| Verfahren | Stabil von 8.192 | Revidiert von 4.096 | Zusammen |
|---|---:|---:|---:|
| Frühere Wahl | 6.687 | 1.365 | 8.052 |
| Jüngste Aufnahme | 6.718 | 2.942 | 9.660 |
| Feste Menge | 6.719 | 3.825 | 10.544 |
| Offene Suche | 6.692 | 3.849 | 10.541 |
| Bisherige Absicherung | 6.713 | 3.802 | 10.515 |
| Bestätigung mit Neuschätzung | 6.719 | 3.829 | 10.548 |
| Trennfragen aus hypothetischen Antworten | 6.704 | 3.821 | 10.525 |

Von vier stabilen und 27 revidierten Vorschlägen bestätigt die neue Regel null und sieben. Gegen offene Suche gewinnt sie bei stabilen Aufgaben netto 27 und verliert bei revidierten 20. Gegen die feste Menge sind es null und plus vier. Der zusätzliche Traumversuch schneidet schlechter ab. Die entworfenen Antworten sind Hypothesen und gelangen nie als Tatsachen in den Unterricht. Auch die neue Regel bleibt ein Vergleich auf Kopien. Für eine allgemeine Übernahme fehlt ein belastbarer Vorteil.
