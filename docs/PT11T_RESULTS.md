# PT11T · Wie findet ein Netz sein eigenes Können wieder?

22. Dezember 2026 · [Vorabplan](PT11T_PLAN.md) · [Ergänzung nach dem Hauptversuch](PT11T_REENTRY.md) · [PT11S](PT11S_RESULTS.md) · [Entwicklungsjournal](DEVELOPMENT_LOG.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Der Fachwechsel verdeckt einen messbaren Lerngewinn.** Bei der neuen Wirkung Mirror löst ein privat weitertrainiertes Netz 777 von 2.048 Trennpaaren. Nach 64 Schritten in zwei früheren Fächern bleiben 36. Wird auch der selbst erarbeitete Stand für einen späteren Abruf aufbewahrt, findet ihn die Auswahl anhand neuer bestätigter Vorhersagen in 22 von 32 Fällen wieder. Auf einem neuen Prüfsatz steigt das Mirror-Ergebnis dadurch von 221 auf 627.

Die eigene Aufgabensuche entdeckt 466 Fälle, in denen sämtliche verfügbaren Erklärungen gemeinsam irren. Das führt bisher zu keinem verlässlichen Vorteil gegenüber zufälliger Auswahl. Auch für zusätzliches Wachstum fehlt ein solcher Vorteil. Deshalb bleiben die offenen Erweiterungswege erhalten. Es gibt keine automatische Übernahme, Freigabe des Weltbildkerns oder Versetzung zu PT12.

## Stichprobe, Schutz und Lesart

Die [32 Ausgangslinien](evidence/pt11/lineage11t.json) bestehen aus 16 rekonstruierten Linien aus PT11R/S und 16 neuen, ab PT11M getrennt erzeugten Linien. Die historischen Lernverläufe stimmen an den protokollierten Prüfstellen überein. Historische vollständige Gewichtsdateien liegen für diese Prüfung nicht vor. Jede Linie durchläuft 20 Phasen mit je 1.024 Beispielen und vier Durchgängen. Der [Versuchsleiter](../scripts/host11t.py) hält je Phase eine Kopie zurück. Verändert werden nur private Kinder.

Jeder der vier Versuche prüft vor und nach dem Lauf dieselben 32.768 Kernentscheidungen und 8.192 älteren privaten Antworten sowie die Elternquittungen und Archivzustände. Alles blieb unverändert. Verluste auf Classic betreffen die gerade untersuchte Kopie. Die Gruppen teilen Architektur, Lehrplan und Prüfverfahren. Als wiederholt zählt eine positive Summe mit mindestens neun strikten Siegen unter 16 Linien **in beiden Gruppen**. Das ist eine vorab gewählte deskriptive Hürde. Es gibt keine unabhängige Wiederholung pro Prüfungspaar.

Die [Prüfaufgaben](../scripts/tasks11t.py) fragen nach erreichter Zielhöhe und ausgelöster Handlung. Erst vier richtige Bits über zwei Fälle geben einen Treffer. Bei aktiver Handlung entsteht aus bisherigem Wert und vorzeichenbehaftetem Schritt ein Zwischenwert v. Die Grenze b wird in einem Trennpaar so verändert, dass die neue Wirkung das Ziel genau einmal erreicht.

- **Floor** verwendet max(v, b). Beim Ziel 12 und v = 8 liefern die Grenzen 10 und 12 die Werte 10 und 12. Classic verfehlt das Ziel beide Male, Bounce erreicht es beide Male.
- **Mirror** verwendet b − |v − b|. Beim Ziel 12 und v = 18 ergeben die Grenzen 13 und 16 die Werte 8 und 14. Classic und Cap erreichen das Ziel beide Male.

Für +31 und −31 werden Quelle, Schwelle, Ausgangswert, Grenze und Ziel bei beiden Fällen desselben Trennpaares verschoben. Die [Aufteilung](../scripts/tasks11r.py) hält zusammengehörige Transformationen einschließlich Grenzänderungen im selben Datenbereich. Gewöhnliche Aufgaben und deutsche Satzformen verwenden eigene Stichproben im Prüfbereich *probe*, Trennfälle den Bereich *boundary*, spätere Rückmeldungen und Abrufhinweise *stream*. Bei gewöhnlichen Mirror-Aufgaben ist die Stichprobe nach Classic ausgewogen. Die Satzformprüfung verwendet ein festes Leseschema und den privaten Wortschatz, unbekannte Verben werden abgewiesen. Das belegt keine freie Sprachkompetenz.

## 1 · Wie kommen unterschiedliche Erklärungen zu Wort?

Der [Lernende](../src/vibeweights/hypotheses11t.py) erhält 20 frühere Netzstände, das aktuelle Kind, das private Rechenverfahren aus PT11O und, wo vorhanden, eine Komposition aus PT11P (31 Linien). Sie geben ihre Prognosen vor der Bestätigung ab. Weder Fachname noch richtige Wirkung gehen in die Rangfolge ein. Die erste Stimme hat den kleinsten mittleren quadratischen Fehler im letzten bestätigten Block. Die vier weiteren berücksichtigen zu gleichen Teilen Genauigkeit und Abweichung von bereits vertretenen binären Prognosen. Alle Stände bleiben im Archiv verfügbar.

Bei einem bestätigten einstimmigen Fehler kommen ab dem nächsten Block zwei weitere Verfahren hinzu. Sie lernen neue Ausgaben durch regularisierte Regression auf den Eingaben und 16 bzw. 48 zufällig erzeugten nichtlinearen Merkmalen. Nur bisher bestätigte Daten fließen ein. Neue Stimmen müssen zunächst einen Block vorhersagen. Erst dann können sie einen der fünf Plätze bekommen. Ihre Vorhersagen beeinflussen schon vorher die Prüfung auf Einstimmigkeit. Im Versuchsarm mit Vielfalt geschieht die Erweiterung in allen 64 Verläufen. Von 3.840 Plätzen gehen 1.029 an diese Verfahren und 109 an private Programme. Die Größe des Suchraums und die Art der Ergänzung sind Versuchsparameter. Eine selbst erfundene neue Mathematik ist damit nicht belegt.

## 2 · Findet der Lernende die entscheidenden Aufgaben?

Nach 32 gemeinsamen Antworten folgen zwölf Runden. Der [Entwurf](../src/vibeweights/invent11t.py) verändert zwei bis vier Felder je Mutation, bevorzugt gelegentlich frühere Fehler und vermeidet Wiederholungen. Von 64 Vorschlägen bestätigt der [Versuchsleiter](../scripts/inquiry11t.py) 16 Paare. Die Auswahl bevorzugt verschiedene Verteilungen geteilter Stimmen. Bis zu vier Plätze sind Fällen vorbehalten, bei denen alle Verfahren übereinstimmen und ihre Sicherheit relativ gering ist. Die Kontrolle ohne reservierte Plätze kann ebenfalls einstimmige Beispiele wählen. Die externe Kontrolle kennt die Struktur der jeweiligen Zielwirkung und konstruiert Grenzänderungen nach dem Prinzip aus PT11S. Jede Variante erhält 416 Antworten pro Linie und Wirkung, 26 Adam-Schritte mit Lernrate 0,001 ab dem letzten Stand und keine Bestätigung verworfener Entwürfe. Der Zufallsarm wählt aus demselben Entwurfsverfahren mit eigener fortlaufender Fehlergeschichte.

Die ersten zwei Zahlen je Zeile zählen unter 26.624 bestätigten Einzelfällen. Die dritte zählt unter 13.312 Unterrichtspaaren die Fälle, in denen die Zielantwort wechselt und beide Vergleichsregeln jeweils stabil bleiben. Das ist ein weiter gefasstes Kriterium als die reine Grenzänderung im Examen. Die übrigen Spalten zählen jeweils bis 4.096 vollständige Prüfpaare. Classic wird für jedes Kind gesondert beurteilt.

| Auswahl | Einstimmig | Gemeinsam falsch | Trennend im Unterricht | Trennprüfung | +31 | −31 | Gewöhnlich | Satzform | Classic |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vielfalt | 8.624 | 466 | 407 | 235 | 249 | 240 | 3.635 | 3.601 | 3.647 |
| Ohne reservierte Plätze | 5.004 | 273 | 364 | 246 | 255 | 244 | 3.620 | 3.600 | 3.603 |
| Ohne zusätzliche Verfahren | 9.907 | 1.522 | 386 | 264 | 283 | 236 | 3.621 | 3.588 | 3.612 |
| Ohne O/P-Programme | 8.765 | 461 | 372 | 240 | 240 | 238 | 3.619 | 3.600 | 3.647 |
| Uneinigkeit | 1.135 | 90 | 212 | 235 | 251 | 231 | 3.641 | 3.620 | 3.637 |
| Zufall | 8.234 | 369 | 355 | 245 | 227 | 230 | 3.620 | 3.607 | 3.644 |
| Extern gezielt | 6.102 | 540 | 12.303 | 292 | 313 | 263 | 3.537 | 3.510 | 3.427 |

Die eigene Suche liefert 407 trennende Unterrichtspaare gegenüber 212 bei einfacher Uneinigkeit. Beide lösen 235 Prüfungspaare. Gegen Zufall beträgt der Saldo −14 in der ersten und +4 in der zweiten Gruppe. Die externen Beispiele gewinnen insgesamt 57 gegenüber Vielfalt, verlieren dabei 220 Classic-Paare. Die Zahl gemeinsamer Fehler hängt auch von der Zusammensetzung des Pools und von den ausgewählten Aufgaben ab. Weniger Einstimmigkeit nach einer Erweiterung beweist daher keinen Lernfortschritt. [Alle Fragenvergleiche und Kosten](evidence/pt11/questions11t.json)

## 3 · Neu gelernt, abgerufen oder nach dem Wechsel verloren?

Der [Folgeversuch](../scripts/trial_questions11t.py) spielt denselben Verlauf aus der Variante Vielfalt für alle Lernwege ab. Das Archiv wählt nach dem bisherigen mittleren Fehler den besten unveränderten Stand. Beim fixierten Abruf entscheiden nur die ersten 32 Antworten. Eine weitere Kopie dieses Abrufs, der letzte Stand und ein frisch initialisiertes Netz trainieren auf demselben Material. Kurz bedeutet 64 Antworten, Ende 416. Danach folgen 32 Schritte auf Plus und 32 auf Classic mit je 32 Beispielen. Unveränderte Archive nehmen an diesen Schritten nicht teil. Alle Spalten ab „Später“ gelten nach dieser Unterbrechung.

| Ausgangspunkt | Kurz | Ende | Später | +31 | −31 | Gewöhnlich | Satzform | Classic |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Archiv neu ausgewählt | 802 | 848 | 848 | 799 | 800 | 3.715 | 3.707 | 3.478 |
| Erster Abruf fixiert | 712 | 712 | 712 | 661 | 688 | 3.694 | 3.688 | 3.501 |
| Abgerufener Stand lernt | 760 | 1.331 | 170 | 217 | 175 | 3.636 | 3.627 | 3.727 |
| Letzter Stand lernt | 40 | 235 | 107 | 96 | 89 | 3.650 | 3.624 | 3.844 |
| Frischer Start | 187 | 809 | 50 | 100 | 59 | 3.151 | 3.192 | 2.512 |

Vor dem Wechsel erklärt Mirror fast den ganzen Vorsprung des weiterentwickelten Abrufs gegenüber der erneuten Archivwahl (777 gegenüber 239). Floor liegt dagegen bei 554 gegenüber 609. Nach dem Wechsel verliert das lernende Kind über beide Wirkungen 1.161 Paare gegenüber seinem eigenen Zwischenstand. Es gewinnt dann noch 63 gegenüber dem fortgesetzten letzten Stand und 120 gegenüber dem frischen Netz. Gegen das neu gewählte unveränderte Archiv verliert es in sämtlichen 32 Linien.

### Zusatzprüfung nach diesem Befund

Der [gesondert festgelegte Versuch](PT11T_REENTRY.md) wiederholt dieselben 416 Antworten, kontrolliert deren Quittung und verwendet neue Prüfpaare. Beide Auswahlen erhalten die 20 Kursstände und das Kind nach dem Wechsel. Eine erhält zusätzlich den privaten Zwischenstand von unmittelbar davor. Acht oder 64 neue bestätigte Beispiele steuern die Auswahl ohne Gewichtsanpassung. Für Classic wird einmal derselbe Stand geprüft und einmal anhand ebenso vieler eigener Classic-Hinweise neu gewählt. Die Spalte „Eigener Stand“ zählt Zugriffe unter 32 Linien. Die Leistungen beziehen sich auf je 2.048 Paare.

| Wirkung und Zugriff | Hinweise | Eigener Stand | Trennprüfung | +31 | −31 | Gewöhnlich | Classic ohne Wechsel | Classic nach Wechsel |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Floor ohne | 8 | 0 | 255 | 252 | 219 | 1.811 | 1.721 | 1.774 |
| Floor mit | 8 | 3 | 249 | 249 | 228 | 1.807 | 1.717 | 1.774 |
| Floor ohne | 64 | 0 | 480 | 433 | 428 | 1.875 | 1.753 | 1.897 |
| Floor mit | 64 | 12 | 513 | 428 | 485 | 1.867 | 1.723 | 1.897 |
| Mirror ohne | 8 | 0 | 162 | 141 | 170 | 1.794 | 1.792 | 1.756 |
| Mirror mit | 8 | 19 | 492 | 417 | 429 | 1.808 | 1.694 | 1.756 |
| Mirror ohne | 64 | 0 | 221 | 191 | 261 | 1.817 | 1.755 | 1.893 |
| Mirror mit | 64 | 22 | 627 | 497 | 568 | 1.835 | 1.679 | 1.893 |

Mit 64 Hinweisen steigt die Summe von 701 auf 1.140 von 4.096. Die Gruppen gewinnen 263 und 176 Paare bei 14 und zehn Siegen. Mit acht Hinweisen sind es zusammen +324 bei acht und neun Siegen. Bei Floor verschlechtert sich mit 64 Hinweisen die positive Verschiebung um fünf Paare. Ohne erneute Auswahl sinkt Classic über beide Wirkungen um 106, nach eigenen Hinweisen ergibt sich kein Unterschied. Der Zugriff auf alte Gewichte kann fehlende Beständigkeit im laufenden Netz ausgleichen. Er benötigt bestätigte Hinweise und Speicher.

### Welche Gewichtsänderungen tragen den Gewinn?

Die [Gewichtsprobe](../scripts/trial_reentry11t.py) ersetzt jeweils eine Parametergruppe durch ihren Zustand unmittelbar vor dem weiteren Unterricht. Alle anderen Parameter bleiben gleich. Die letzte Spalte misst das laufende Kind auf demselben neuen Prüfsatz.

| Wirkung | Privater Stand | Projektion zurück | Innere Schichten zurück | Ausgabepfade zurück | Alles zurück | Nach Fachwechsel |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Floor | 557 | 537 | 537 | 554 | 491 | 141 |
| Mirror | 757 | 715 | 432 | 611 | 209 | 36 |

Bei Mirror kostet das Zurücksetzen beider innerer Schichten 325 Paare, das der Ausgabepfade einschließlich Tor 146 und das der Eingangsprojektion 42. Werden alle Änderungen zurückgesetzt, geht der Gewinn von 548 Paaren vollständig verloren. Die Vorhersagen stimmen dann exakt mit dem früheren Stand überein. Die Beiträge überlagern sich. Die Probe belegt verändertes neuronales Verhalten bei diesen Aufgaben. Ob das Netz eine allgemeine Spiegelungsregel erworben hat, bleibt offen. [Rohdaten der Zusatzprüfung](evidence/pt11/reentry11t.json)

## 4 · Wann lohnen sich Übung, Wachstum und Rückkehr?

Nach dem gemeinsamen Start entstehen [zwölf Entscheidungen](../scripts/trial_path11t.py) auf Floor mit je 32 neuen Antworten. Die [Auswahl](../src/vibeweights/development11t.py) vergleicht Beibehalten, Weiterlernen, 25 oder 50 Prozent Classic-Wiederholung, Rückkehr und Erweiterung um vier Einheiten. Rückkehr nimmt den Archivstand mit kleinstem Fehler auf dem aktuellen Block, passt die Breite an und beginnt mit frischem Optimierer. Wachstum erhält die bisherige Funktion vor dem nächsten Update. Die Kontrollen ersetzen jeweils eine Alternative durch vorsichtigeres Lernen mit einem Viertel der Lernrate.

Je Entscheidung werden fünf Kinder zwei Schritte trainiert. Für alle sechs Optionen folgen auf Wegwerfkopien zwei weitere Schritte mit früherem Stoff. Die Auswahl minimiert anschließend die Summe der quadratischen Fehler auf 32 weiteren Antworten je Wirkung. Diese 768 Rückmeldungen pro Linie erreichen den Optimierer nicht. Gewählt wird das Kind vor dem simulierten Fachwechsel. Jede Variante verwendet je Linie 72 Kandidatenbewertungen, 264 Updates und 8.448 Trainingsplätze zuzüglich des identischen Starts. Die Parameterarbeit zählt pro Update sämtliche trainierten Parameter. Laufzeit, Breite und Suchkosten sind damit nicht identisch.

| Wahl | Trennprüfung | Classic | Summe | +31 | −31 | Gewöhnlich | Satzform | Parameteraktualisierungen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vollständig | 447 | 1.736 | 2.183 | 425 | 407 | 1.883 | 1.876 | 15.035.056 |
| Ohne Wachstum | 505 | 1.724 | 2.229 | 477 | 439 | 1.893 | 1.882 | 12.663.552 |
| Ohne Rückkehr | 60 | 1.887 | 1.947 | 70 | 62 | 1.864 | 1.876 | 15.806.744 |

Über 384 Entscheidungen wählt die vollständige Variante 126-mal Beibehalten, 16-mal Weiterlernen, 35-mal ein Viertel und 84-mal die Hälfte Wiederholung, 84-mal Rückkehr und 39-mal Wachstum. Die größte erreichte Breite ist 48. Gegenüber der Kontrolle ohne Rückkehr gewinnt sie 387 Trennpaare und verliert 151 Classic-Paare. In Summe gewinnt sie in 13 und zwölf Linien. Gegenüber der Kontrolle ohne Wachstum beträgt die Differenz −46 und null. Für eine allgemeine Bevorzugung breiterer Netze gibt es hier keine Grundlage. [Alle Entscheidungen](evidence/pt11/path11t.json)

Beim Wiederanlauf nach der ersten Entscheidung stimmen Gewichte, Optimierer, bisherige Vorhersagen, Fehlergeschichte und Entscheidungen exakt überein. Nach Entzug des ersten Paars der zweiten Entscheidung bleiben beide Aufgaben gesperrt. Alle 320 späteren Unterrichtsblöcke erhalten andere Quittungen. 182 von 384 Entscheidungen ändern sich, bei 26 Linien auch die Entscheidung für oder gegen Wachstum. Alle korrigierten Zustände entsprechen dem vollständigen Neuaufbau ohne den Beleg.

## 5 · Wann zahlt sich eine zweite Quelle aus?

Der [Quellenversuch](../scripts/trial_source11t.py) verwendet getrennte Ströme mit je 1.024 Ereignissen, 15 verdeckten Übergängen und wechselnder Zuverlässigkeit. Der Stand wird vor dem öffentlichen Bericht ausgewählt. Eine bezahlte Prüfung beeinflusst erst spätere Entscheidungen. Alle 32 Schritte beginnt ein Fenster aus 25 Ereignissen. Nach dessen Ende werden alle 25 Antworten gemeinsam bestätigt. Die [Schätzung](../src/vibeweights/advice11t.py) rekonstruiert aus dem damaligen Fehlerstand zwei Verläufe. Einmal gilt am Start die geprüfte Antwort, einmal der öffentliche Bericht. Alle Folgeberichte sind für diese Rechnung identisch und ungeprüft. Gelernt wird die Differenz späterer Treffer nach einem, acht oder 24 Schritten oder ihr Mittelwert. Das sind isolierte Folgen einer Prüfung. Die Tabelle zeigt die tatsächlich beobachteten Verläufe mit wiederholten Entscheidungen.

Eine Anfrage erfolgt bei geschätztem Ertrag über 0,04. Die Unsicherheitskontrolle verwendet die normierte mittlere Bernoulli-Varianz der beiden gemittelten Prognosen mit Schwelle 0,75. Die frühen Treffer zählen die ersten acht Entscheidungen nach jedem Übergang, insgesamt 3.840. Jeder Arm bezahlt 0,04 je Rückfrage und je verzögert bestätigter Antwort, auch bei Überschneidung. Die 25.600 Kontrollantworten kosten somit allein 1.024 Trefferwerte.

| Quellenwahl | Treffer | Davon früh | Rückfragen | Kontrollantworten | Falsch ungeprüft | Saldo | Differenz zu nie |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 Schritt | 29.201 | 3.271 | 3.968 | 25.600 | 4.216 | 28.018,28 | 54,28 |
| 8 Schritte | 29.409 | 3.275 | 9.403 | 25.600 | 3.210 | 28.008,88 | 44,88 |
| 24 Schritte | 29.483 | 3.283 | 11.682 | 25.600 | 2.845 | 27.991,72 | 27,72 |
| Horizonte gemittelt | 29.473 | 3.277 | 9.401 | 25.600 | 2.952 | 28.072,96 | 108,96 |
| Unsicherheit | 28.987 | 3.266 | 94 | 25.600 | 5.097 | 27.959,24 | -4,76 |
| Immer | 30.042 | 3.288 | 32.768 | 25.600 | 0 | 27.707,28 | -256,72 |
| Nie | 28.988 | 3.267 | 0 | 25.600 | 5.115 | 27.964,00 | 0,00 |

Das Mittel der Horizonte gewinnt gegenüber „Nie“ 485 Treffer und nach Kosten 108,96. Der Saldo steigt in neun historischen und acht neuen Linien. Keine der getesteten Strategien übertrifft die gemeinsame Kontrollbasis nach der festgelegten Hürde. Eine Strategie ganz ohne Kontrollkosten hätte bei gleicher Leistung wie „Nie“ 28.988 Punkte. Der Versuch begründet keinen wirtschaftlichen Vorteil gegenüber einem solchen Verzicht.

Der kombinierte Verlauf startet nach Ereignis 65 mit noch ausstehender Kontrolle exakt wieder. Ab Index 96 wird ein früher Fensteranfang entzogen, bevorzugt mit fehlerhaftem Bericht (28 Linien), sonst der Anfang bei 96. Die betreffende Kontrolle fällt weg. In 4.208 von 25.952 folgenden Entscheidungen ändert sich mindestens ein Bestandteil der protokollierten Auswahl, Anfrage oder Trefferwertung. Alle korrigierten Verläufe entsprechen dem frischen Neuaufbau. [Quelldaten](evidence/pt11/source11t.json)

## Reproduktion und Grenzen

[Workflow](../.github/workflows/pt11t.yml) · [Prüfprogramm](../tests/audit11t.py) · [Zeiten und Speicher](evidence/pt11/timing11t.json) · [Ausgangspunkt #946](https://github.com/Griggelor/VibeWeights/pull/946)

In einer Python-3.12-Umgebung mit NumPy 2.3.5 vom Wurzelverzeichnis aus ausführen.

```bash
set -eu
export PYTHONPATH=src PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m unittest discover -s tests -p 'test_*11*.py'
out=$(mktemp -d)
python scripts/lineage11t.py "$out/parents" --workers 4 > "$out/lineage.json"
cmp "$out/lineage.json" docs/evidence/pt11/lineage11t.json
for trial in questions path source reentry; do
  python "scripts/trial_${trial}11t.py" "$out/parents" --workers 4 > "$out/$trial.json"
done
python tests/audit11t.py "$out"
```

Der lokale Neuaufbau reproduzierte alle fünf JSON-Dateien einschließlich der Herkunftsdaten bytegenau. Über Hosts hinweg prüft der Abgleich diskrete Werte und Entscheidungen exakt, Fließkommazahlen mit absoluter Toleranz 0,00001. Zeiten sind separat gespeichert. Mit sechs Prozessen dauerten lokal die Rekonstruktion 47,08 Sekunden, Fragen und Lernvergleich 23,03, Entwicklung 22,32, Quellen 20,49 und Wiederaufnahme 15,68 Sekunden. Höchster gemeldeter Einzelprozesswert der vier Versuche 48.288 KiB. Laufzeiten sind Linux-Messungen dieser Umgebung. Der physische Windows-Rechner mit Strix Halo wurde nicht vermessen.

Die vorgegebenen Wirkungen, Felder, Lernverfahren und Kosten sind ein kontrollierter Versuchsrahmen. Die Gewichtsprobe und der erneute Abruf wurden nach den ersten Ergebnissen als ergänzende Prüfung auf denselben Linien geplant. Unabhängige neue Linien, unbekannte Übergänge beim Abruf und längere Kurse mit geringerem Bedarf an bestätigten Hinweisen sind die nächsten Fragen für [PT11U](ACTIVE_ROADMAP.md).
