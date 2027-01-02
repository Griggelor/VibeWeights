# PT12N27–N34 · Wo braucht die alte Regel einen Spezialisten?

2. Januar 2027 · [Ausgangsstand N26](https://github.com/Griggelor/VibeWeights/commit/3b152518f960b6997d705a4d56454a6f05fa7ae9) · [Vorabplan](PT12N27_PLAN.md) · [Versuchsdateien](evidence/pt12/scope/) · [Anleitung](evidence/pt12/scope/Anleitung.txt)

**Entscheidung.** Im getrennten Offline-Labor verwenden wir die aktive Suche mit vorsichtiger Bereichsprüfung. In fünf weiteren synthetischen Testströmen senkte sie die Fehlerzahl im Einsatz von 1.920 auf 1.275 und die Zahl neu verursachter Fehler von 186 auf 81. Die vollständig gelösten Abschlusswelten gingen von 68 auf 63 zurück. Für die Wahl gaben die vorab festgelegten Ziele im laufenden Einsatz und die geringere Summe der Abschlussfehler den Ausschlag. Der Spezialist bleibt optional und getrennt vom ursprünglichen Multiplikationskopf. Keine Änderung der aktiven Population, des Weltbildkerns oder von Cale.

## N27 · Was der Schüler weiß

Der letzte Stand konnte Regeln mit späten Ausnahmen verwechseln. Hier wird der Multiplikationskopf aus der geprüften N26-Bank geladen. Der Prüfer legt unabhängige Aufgabenwelten und eine steigende Reichweite der Nutzung vor. In jeder Welt startet eine eigene Kopie desselben Lernzustands. Der Schüler sieht weder die Regelfamilie noch die Lage der Ausnahme. Die Zuordnung zum Aufgabenbereich und zum bestehenden Kopf ist vorgegeben. Die 150 Welten sind keine 150 gleichzeitig im Modell verfügbaren Fähigkeiten.

Je Strom sechs unveränderte Regeln, sechs einfache Schwellen, sechs Mengenregeln, sechs begrenzte Intervalle und sechs andere Bedingungen. Je Welt sechs aufeinanderfolgende Bereiche bis 32, 128, 512, 1.024, 2.048 und 4.096. Geschützt bleibt im Versuch das Quadrat mit beiden positiven Argumenten bis einschließlich 32. Die vier vollständigen Lernantworten und zwei binären Prüfurteile pro Stufe erhält der Schüler an neuen Paaren mit einem kleinen Argument zwischen 2 und 5. Alle Auswertungen haben zwei Argumente ab 6. Nach jeder Stufe werden 20 Aufgaben unter dem geltenden Stand gewertet. Im Abschluss gibt es je Welt weitere 100 Fälle mit erhöhter Dichte an Grenzen. Korrekte Ausgaben dieser beiden Tests gelangen nie zum Lernenden. Die Auswertung startet ein isoliertes Python mit den Modellen und Eingaben, ohne Unterricht oder Lösungsquelle.

Damit werden Lern- und Testfälle getrennt. Zugleich entsteht ein blinder Bereich. Eine Regel, die ausschließlich bei zwei großen Argumenten vom Grundwert abweicht, kann der Schüler mit diesen Lernfragen prinzipiell nicht entdecken. Es handelt sich um einen kontrollierten Versuch an synthetischen Funktionen. Es gab keine neue Wirtsaufnahme und keinen Transfer neuronaler Gewichte.

## N28–N30 · Lernen und Schutz der Grundfunktion

[Implementierung](../src/vibeweights/scope12.py) und [unabhängige Tests](../tests/test_scope12.py). Der Lernende vergleicht neue Antworten mit der Grundfunktion. Bei Widersprüchen sucht er eine lokale Korrektur. Er lernt die betroffene Achse, Unter- und Obergrenze, einen ganzzahligen Faktor und die Wahl zwischen konstanter, proportionaler oder periodischer Korrektur. Für periodische Korrekturen schneidet er mögliche ganzzahlige Perioden anhand der Quotienten ein. Die aktive Auswahl prüft die Ausdehnung des Nutzungsbereichs, sucht um beobachtete Abweichungen und teilt unklare Intervalle. Die Korrekturklasse ist vorgegeben. Pro Aufgabenbereich gibt es höchstens einen gleichzeitig wirksamen Spezialisten.

Eine Revision wird vor zwei zusätzlichen Ja/Nein-Fragen festgeschrieben. Ein fehlendes oder negatives Urteil verhindert die Freigabe. Alte, fremde und doppelte Rückmeldungen werden abgewiesen. Die Reihenfolge der beiden Antworten ist frei. Eine abgelehnte Revision lässt das bisherige Modell erhalten. Der Export enthält die Bindung an den Grundkopf, Grenzen und Parameter, keine Unterrichtsbeispiele. Außerhalb der Reichweite bleibt die Korrektur null. Das Labor bezeichnet den Grundwert dort ausdrücklich als ungeprüft.

Im [ersten Entwicklungsstand](https://github.com/Griggelor/VibeWeights/commit/fb91dbd43428d05f88d56227124263b1da79f7b8) entstanden auf Strom 2711 bei sauberen Rückmeldungen 425 Fehler unter 3.600 Anwendungen. Bei jeder siebten verfälschten Lernantwort waren es 893. Die überarbeitete Gruppenbildung brachte die zweite Zahl auf 567 und erhielt die erste. Details und verworfene Änderungen stehen in der [Festlegung vor der Bestätigung](evidence/pt12/scope/FREEZE.md). Die Datei 2711.json gehört zum früheren Commit. result-2711.json gehört zur überarbeiteten Auswahl.

Bei der unabhängigen Gegenprüfung waren ungültige Grundköpfe bis zur ersten Verwendung zulässig. Außerdem konnte die Suche nach einem frischen Prüfpunkt scheitern, obwohl im übrigen geschätzten Intervall noch Platz war. Beide Fehler wurden reproduziert, auf frühere Validierung und vollständige Bereichssuche korrigiert und mit Gegenbeispielen gesichert. Gegenproben mit ausgeschalteter Korrektur oder fehlender Reichweitengrenze wurden von den Tests erkannt.

## N31 · Zurückgehaltener Strom 2789

Die [erste Auswahl](https://github.com/Griggelor/VibeWeights/commit/bcc64b9e1ed9058a24ef827b9e421ab559bb411c) wurde vor diesem Lauf fixiert. Die fragenden Verfahren verwenden je 720 Lernantworten und 360 binäre Urteile. Die Vergleichsstrategie reference wurde separat entwickelt. spread deaktiviert die gezielte Verengung der Grenzen, behält aber die Erkundung des neuen Bereichs und nahe Gegenproben.

| Verfahren | Fehler im Einsatz von 3.600 | Abschlussfehler von 3.000 | Neue Einsatzfehler gegenüber dem Grundkopf |
|---|---:|---:|---:|
| Unveränderter Grundkopf | 911 | 1.588 | 0 |
| Feste Verteilung | 680 | 1.325 | 23 |
| Unabhängige aktive Referenz | 686 | 1.323 | 21 |
| Gestreute Suche | 614 | 1.116 | 34 |
| Bester von acht Zufallsstarts | 606 | 1.067 | 15 |
| Aktive Grenzsuche | 405 | 764 | 43 |

Das primäre Kriterium wurde erreicht. Vorher richtige Antworten außerhalb des geschützten Bereichs konnten sich dennoch verschlechtern. Von den 43 neuen Fehlern betrafen 36 eine einzige fremde Bedingung. Die früheren Ergebnisse sind in [result-2789.json](evidence/pt12/scope/result-2789.json) erhalten.

## N32 und N33 · Wieviel soll ein Spezialist beanspruchen?

Bloßes Abschneiden auf die beobachteten Grenzen reduzierte Schäden, erhöhte aber die Gesamtfehler. Allein die größte ungetestete Lücke zu überprüfen wirkte uneinheitlich. Die kombinierte Variante beginnt einfache Korrekturen erst am ersten beobachteten Treffer. Sie prüft bei weiterer Ausdehnung den neuen oberen Rand, sonst eine Lücke, und kontrolliert die normale Seite an einer als normal beobachteten Position mit einem frischen Argumentpaar. Die ersten beiden Ströme dienten hier als Entwicklungsdaten. [Variantenvergleich](evidence/pt12/scope/comparison-pilot.json) und [vorab festgelegte Replikation](evidence/pt12/scope/REPLICATION.md) im [Commit vor den fünf weiteren Strömen](https://github.com/Griggelor/VibeWeights/commit/897d1af3d023d8dfe678b06f74d576009ab937a8).

| Strom | Einsatzfehler bisher → vorsichtig | Neue Einsatzfehler bisher → vorsichtig | Abschlussfehler bisher → vorsichtig |
|---|---:|---:|---:|
| 2813 | 377 → 227 | 60 → 39 | 692 → 517 |
| 2843 | 394 → 261 | 18 → 8 | 712 → 554 |
| 2861 | 317 → 282 | 32 → 23 | 517 → 516 |
| 2903 | 413 → 273 | 39 → 1 | 773 → 685 |
| 3011 | 419 → 232 | 37 → 10 | 701 → 496 |

[Alle Einzeldaten](evidence/pt12/scope/comparison-new.json). Je fragendem Verfahren 3.600 vollständige Antworten und 1.800 binäre Urteile, insgesamt 18.000 Nutzungsfälle und 15.000 Abschlussfälle. Die Vergleiche sind gepaart. Die Fälle innerhalb einer Welt teilen sich den Lernzustand. Die fünf Ströme stammen aus derselben Aufgabenfamilie.

| Verfahren | Einsatzfehler | Neu verursacht | Abschlussfehler | Fehlerfreie Abschlusswelten von 150 |
|---|---:|---:|---:|---:|
| Grundkopf | 4.614 | 0 | 7.945 | 30 |
| Feste Fragen mit vorsichtiger Prüfung | 2.362 | 35 | 4.798 | 40 |
| Unabhängige Suche mit vorsichtiger Prüfung | 2.549 | 40 | 5.018 | 38 |
| Gestreute Suche mit vorsichtiger Prüfung | 3.104 | 28 | 5.799 | 41 |
| Erste aktive Grenzsuche | 1.920 | 186 | 3.395 | 68 |
| Aktive Grenzsuche mit vorsichtiger Prüfung | 1.275 | 81 | 2.768 | 63 |

Die gewählte Variante senkte die Zahl der Einsatzfehler um 33,6 % gegenüber der ersten aktiven Suche und um 46,0 % gegenüber den festen Fragen. Sie verursacht weiterhin mehr neue Fehler als die feste oder gestreute Referenz. Alle 30 unveränderten Welten blieben fehlerfrei. Für sie wurden trotzdem 720 vollständige und 360 binäre Rückmeldungen verbraucht. Im gesamten Lauf widersprachen 736 von 3.600 vollständigen Antworten der jeweils aktiven Vorhersage. Übereinstimmende Rückmeldungen können Grenzen absichern. Eine Ersparnis durch selbst gewähltes Auslassen von Unterricht wurde nicht nachgewiesen.

Der größte Nachteil liegt bei den sechs fremden Bedingungen pro Strom. Sie verursachten 985 der 1.275 Fehler und 80 der 81 neu verursachten Fehler. Keine dieser 30 Welten und auch keine der 30 Intervallwelten war im jeweiligen Abschlusstest völlig fehlerfrei. Bei einfachen Schwellen und periodischen Rabatten entstanden im Einsatz zusammen 184 statt 3.165 Fehlern des Grundkopfs. Unter verfälschten Lernantworten stieg die Gesamtzahl auf 2.250. Bei jedem fünften fehlenden oder umgekehrten Kontrollurteil waren es jeweils 2.631. Fehlende Urteile reduzieren die verwertbare Information auf 1.500 Bits. Die Verbesserung bleibt auf die untersuchte Verteilung begrenzt.

## N34 · Paket und Nachbau

Der [Build für Windows und Linux](https://github.com/Griggelor/VibeWeights/actions/runs/53293758865) erzeugte wie der lokale Lauf VibeWeights-PT12N34.zip mit 119.724 Bytes und SHA-256 `58bbfebfa8ffaf8a0a41314da4be2815097445cabd4e0946838bdafe9b243034`. [Anleitung](evidence/pt12/scope/Anleitung.txt). Bei `demo 50` erhält nur die Lehrfunktion den Parameter. Der Schüler schätzt zunächst 48 und anschließend 50. Bei `test 125 7` korrigiert er 875 auf 861. Der Gegenversuch `demo 2116` dokumentiert eine verfehlte späte Grenze.

Im entpackten Paket wurde nach explizitem Speichern das Lehrmodul entfernt. Ein neuer Prozess prüfte 8.192 Werte für den gelernten Rabatt. Es folgten eigener Unterricht auf der zweiten Achse, Abbruch, Schutz vor Überschreiben, Ablehnung einer beschädigten Datei und Aufrufe des bisherigen Labors. N26 bleibt über `labor` verfügbar. Der Export ist ein Inferenzstand. Es gibt keine automatische Fortsetzung einer unterbrochenen Unterrichtshistorie. Start.cmd wurde paketiert, unter Windows wurde der Python-Einstieg automatisiert ausgeführt. Kein manueller Doppelklick oder Strix-Halo-Leistungstest.

54 Tests lokal und jeweils unter Windows und Linux bestanden. Darin 30 bisherige Modulprüfungen, 13 Prüfungen zum neuen Kern sowie elf Prüfungen des Versuchsaufbaus und der Vergleichsverfahren. Replays werden bytegenau verglichen. Am letzten Kernstand bestanden auch [3.375 Regressionstests](https://github.com/Griggelor/VibeWeights/actions/runs/53293517664) in 204,775 Sekunden. [PT12L/M](https://github.com/Griggelor/VibeWeights/actions/runs/53293517696), [N bis N10](https://github.com/Griggelor/VibeWeights/actions/runs/53293517844), [N11–N18](https://github.com/Griggelor/VibeWeights/actions/runs/53293517687) und [N19–N26](https://github.com/Griggelor/VibeWeights/actions/runs/53293517642) bestanden.

Python 3.12 ab Projektstamm, Standardbibliothek und Bash.

```bash
set -e
export PYTHONPATH=.:src:tests
python -B -W error -m unittest test_explore12 test_splice12 test_intent12 test_clarify12 test_phrasing12 test_scope12
for name in test_stream test_reference test_study
do
    python -B -W error "docs/evidence/pt12/scope/$name.py"
done
for seed in 2711 2789
do
    python -B -W error docs/evidence/pt12/scope/study.py "$seed"
done
for group in pilot new
do
    python -B -W error docs/evidence/pt12/scope/compare.py "$group"
done
python -B -W error docs/evidence/pt12/scope/package34.py
```

## PT12N35 · Nächster entscheidender Versuch

Die bisherige Lehrschnittstelle begrenzt, welche Widersprüche überhaupt sichtbar sind. Aus freier Nutzung auch zwei große Werte gemeinsam prüfen. Neue Bereiche an tatsächlichen Anfragen erkennen und unterschiedliche Kombinationen mit getrennten lokalen Revisionen prüfen. Rückmeldungen zwischen bekannten und unklaren Fällen umverteilen. Vergleich unter gleichem Gesamtbudget mit der hier veröffentlichten Suche. Die Messung muss bisher richtige Antworten, übersehene Ausnahmen, verfügbare Verfahren und tatsächlich ausgewählte Wege weiterhin trennen.
