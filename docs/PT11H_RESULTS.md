# PT11H · Wann soll ein Kopf frühere Erfahrungen nutzen und wann soll er wachsen?

21. Dezember 2026 · [PT11G](PT11G_RESULTS.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Journal](DEVELOPMENT_LOG.md)

**Die Grenze von vier zusätzlichen Neuronen kostet auf den nichtlinearen Aufgaben Lernleistung.** In H6 erreichen die Köpfe bei freier Wahl 5.410 gemeinsame Treffer, mit der Grenze 5.143 und ohne Erweiterung 4.831 von 8.192. Alle 32 Köpfe überschreiten in dieser Lage die Vierergrenze. Nach dem Wechsel von einer linearen auf die nichtlineare Aufgabe tun dies 27 der 32 Köpfe. Die neuronale Erweiterung bleibt privat.

**Eine größere Auswahl allein hilft nicht immer.** Ein neuer privater Start hilft nach einer dauerhaften Regelumkehr. Bei stabilen Bedingungen verlieren die Köpfe durch ein großes Archiv und eine sehr kurze Prüfung. Sie können gezielt falsche Lehrerantworten hinterfragen. Sie können bislang nicht zuverlässig unterscheiden, ob sich die wahre Regel geändert hat oder die Quelle zeitweise fehlerhaft ist.

## Was offen bleibt und was geschützt wird

Das Vergleichsbudget gehört zur Unterrichtsumgebung. Die Begrenzung auf 24 Runden und drei Kandidaten aus G6 bestimmt die neuen Lernbausteine nicht. [Gedächtnis](../src/vibeweights/retention11h.py) und [Rückfrage](../src/vibeweights/recheck11h.py) verarbeiten unterschiedlich lange Verläufe und Antworten. Der [private neuronale Zusatz](../src/vibeweights/sprout11h.py) kann weiterwachsen. Seine Eingabedimension folgt dem übergebenen Material. Der gemeinsame Stand erhält keinen Schreibzugriff aus diesem Zusatz. Die Anzahl und Art der angebotenen Kandidaten, die Finanzierung weiterer Übung und die Berechtigung zum Ändern der gemeinsamen Basis sind getrennte Entscheidungen.

Die aktuellen Versuche verwenden zwei Köpfe, drei Tankfüllstände, einen Bias und vom Versuchsleiter bereitgestellte Alternativen. Die Köpfe wählen selbst anhand ihrer Erfahrung. Sie erfinden weder neue Lernalgorithmen noch neue Berechtigungen. Die kleine Grundarchitektur aus PT11C bleibt uneingeschränkt als Vergleich verfügbar. Die Versuche ersetzen keine produktive Architektur. [Grundsätze für spätere Lernstufen](LEARNING_CAPACITY.md).

## Versuchsaufbau und Auswertung

Je Versuchsreihe 16 neue Starts aus PT11A spaced96. Die Verfahren erhalten je Start gekoppelte Beobachtungen, Ausfälle, Kontrollfälle und Prüfaufgaben. Innerhalb eines Starts sind die Ergebnisse verschiedener Lagen abhängig. Eine Lage umfasst 16 × 512 = 8.192 neue Prüfungen. Ein Treffer verlangt beide richtigen Entscheidungen an derselben Situation. Vorab festgelegter Vorteil je Lage bedeutet positiver Saldo und mindestens neun Startsiege aus 16. In den Vergleichsspalten stehen der Saldo des Hauptverfahrens gegenüber der Kontrolle und in Klammern seine Startsiege. Die Kriterien sind keine Signifikanztests.

Der Brier-Fehler ist die mittlere quadrierte Abweichung zwischen Prognosewahrscheinlichkeit und wahrer binärer Antwort beider Köpfe. Kleiner ist besser. Alle Verfahren entscheiden erst mit eigenen Kontrollfällen. Die getrennten Prüfungen werden nach dem Einfrieren aufgerufen und können die Gewichte oder die Auswahl nicht beeinflussen. Die Berichte enthalten zusätzlich Zwischenstände und beide Einzelköpfe.

## H1–4 · Muss ich meinem bisherigen Wissen noch vertrauen?

[Vorabplan](PT11H_PLAN.md) · [Daten 1101–1116](evidence/pt11/change11h.json) · [Unterricht](../scripts/lesson11h.py)

32 Runden mit je fünf Übungsanfragen aus der eigenen Auswahl wie in G, zwei frischen Kontrollfragen und einer Rückfrage je Kopf. Von den fünf Übungsanfragen fällt jeweils eine aus. Damit kosten alle Verfahren 256 Anfragen pro Kopf. Jeder Kopf prüft unabhängig. Die gültigen Tankfüllstände haben die gemeinsame Obergrenze 1,65. A beurteilt 5x−7y+3z > 0 und B beurteilt x+y−z > 0 anhand der normierten Werte.

- Stabil verwendet diese Regeln durchgehend. Beobachtung tauscht ab Runde 17 die beiden Achsen, auf denen jeweils wenig Variation vorliegt.
- Umkehr vertauscht ab Runde 17 nur für A die richtigen Antworten. Rückkehr macht dies ab Runde 25 wieder rückgängig.
- Fehlantworten verfälscht in den Runden 13 bis 22 jeweils zwei von sechs empfangenen Erstantworten pro Kopf. Kombiniert verbindet Fehler, Umkehr und wechselnde Beobachtung.

all beurteilt die privaten Kandidaten mit sämtlichen früheren Kontrollpaaren. short nimmt die letzten drei Runden. adaptive achtet auf einen Anstieg der eigenen Fehler vor der Übung und verwendet ab einer erkannten Änderung nur noch den neueren Abschnitt. random überprüft eine zufällige Antwort, blind ignoriert die eingeholte Korrektur. Beide verwenden die adaptive Gedächtniswahl. once übt immer einmal. Die übrigen wählen wie in G6 zwischen Verwerfen, Übernehmen und Wiederholen.

| Lage | all | short | adaptive | random | blind | once |
|---|---:|---:|---:|---:|---:|---:|
| Stabil | 7.570 | 7.499 | 7.570 | 7.570 | 7.570 | 7.438 |
| Beobachtung | 7.572 | 7.430 | 7.572 | 7.572 | 7.572 | 7.549 |
| Umkehr | 1.747 | 3.799 | 3.757 | 3.757 | 3.757 | 3.699 |
| Fehlantworten | 7.457 | 7.470 | 7.457 | 7.292 | 7.297 | 7.403 |
| Kombiniert | 1.527 | 3.395 | 3.440 | 3.419 | 3.274 | 2.829 |
| Rückkehr | 7.344 | 7.191 | 5.833 | 5.833 | 5.833 | 7.280 |

### H2 · Gezielt nachfragen

Die gezielte Rückfrage bezieht sich auf die empfangene Antwort mit dem größten Abstand zur eigenen vorherigen Prognose. Ausschließlich die zweite autorisierte Lehrquelle kann die Antwort korrigieren. Sie ist hier fehlerfrei. Die eigene Überraschung liefert nur den Anlass zur Anfrage.

| Lage | Entdeckt | Davon Kontrollen | Falsch verblieben | Treffer | Brier |
|---|---:|---:|---:|---:|---:|
| Fehlantworten · adaptive | 293 | 156 | 347 | 7.457 | 0,0542 |
| Fehlantworten · random | 94 | 39 | 546 | 7.292 | 0,0626 |
| Fehlantworten · blind | 290 | 161 | 640 | 7.297 | 0,0625 |
| Kombiniert · adaptive | 202 | 120 | 438 | 3.440 | 0,2918 |
| Kombiniert · random | 94 | 39 | 546 | 3.419 | 0,2969 |
| Kombiniert · blind | 206 | 120 | 640 | 3.274 | 0,2953 |

Je fehlerhafter Lage gibt es 640 falsche Erstantworten. Die gezielte Prüfung findet 293 bzw. 202 davon. Die zufällige Auswahl findet jeweils 94. Der Vorsprung bei der Erkennung gilt jeweils in 16 von 16 Starts. In der kombinierten Lage bleiben dennoch 438 falsche Belege. Gegen random liefert adaptive dort nur 21 zusätzliche gemeinsame Treffer und sieben Startsiege. Das strenge Kriterium für bessere Lernergebnisse scheitert. Die Treffer der drei Verfahren beziehen sich auf teils unterschiedliche spätere Frageverläufe.

### H3 · Erkennen eines Wechsels

Der Kopf bewertet die zwei frischen Kontrollen vor jeder Übung. Er prüft alle Teilungen des aktiven Fehlerverlaufs mit mindestens zwei gültigen Werten je Seite. Steigt der Fehler genügend an, beginnt die Bewertung am Anfang des jüngeren Abschnitts. Der [Plan](PT11H_PLAN.md) legt Schwelle und Rechnung fest. Die ursprünglichen Belege bleiben für eine spätere Korrektur erhalten.

Die Spalten zu Schnitten zählen Starts von A mit mindestens einem solchen Ereignis im genannten Zeitraum. Mehrere Ereignisse pro Start sind möglich. Restlänge ist die mittlere Zahl noch berücksichtigter Runden von A am Ende. Sofortgewinn summiert über beide Köpfe und alle Runden den Vorteil gegenüber einem Übungsdurchgang auf jeweils 64 frischen, unabhängigen Diagnosefällen. Der letzte Wert misst den späteren Abschlussfehler beider Köpfe.

| Lage | Schnitt | Vor 17 | 17–18 | Ab 25 | Restlänge | Sofortgewinn | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stabil | 0 | 0 | 0 | 0 | 32,0000 | 0,9985 | 0,0511 |
| Beobachtung | 0 | 0 | 0 | 0 | 32,0000 | 0,5022 | 0,0521 |
| Umkehr | 16 | 0 | 16 | 7 | 10,5625 | 1,4588 | 0,2794 |
| Fehlantworten | 5 | 1 | 1 | 0 | 26,9375 | 0,6780 | 0,0542 |
| Kombiniert | 16 | 1 | 14 | 6 | 9,7500 | 1,4594 | 0,2918 |
| Rückkehr | 16 | 0 | 16 | 0 | 15,4375 | -2,8594 | 0,1305 |

Ohne falsche Antworten erkennt A die Umkehr in allen 16 Starts spätestens in Runde 18. Bei der reinen Änderung der Beobachtungen gibt es keinen Schnitt. Falsche Antworten allein lösen in fünf Starts von A einen Schnitt aus. Im kombinierten Fall gibt es auch einen Alarm vor Runde 17. B meldet in diesen sechs Lagen in keinem der 96 Verläufe einen Schnitt.

Bei dauerhafter Umkehr gewinnt adaptive gegenüber all 2.010 gemeinsame Treffer, liegt aber 42 hinter short. Nach der Rückkehr zur ersten Regel erkennt der auf **steigende** Fehler ausgelegte Mechanismus in keinem der 16 Starts ab Runde 25 einen erneuten Schnitt. Gegen all fehlen dann 1.511 Treffer. Das ist der Ausgangspunkt für H5.

## H5 · Frühere Stände wiederverwenden oder neu anfangen?

[Zusatzplan](PT11H_ARCHIVE.md) · [Daten 1121–1136](evidence/pt11/archive11h.json) · [Umsetzung](../scripts/trial_archive11h.py)

Drei weitere Verfahren nutzen dieselbe kurze Prüfung wie short. archive kann sämtliche früheren eigenen Lernstände einschließlich des Ausgangsstands reaktivieren. reset bietet einen frisch initialisierten privaten Kopf nach zweimaligem Üben des aktuellen Blocks an. expand darf beides. Die Zahl der verfügbaren Stände wächst während des Unterrichts. Die Größe des einzelnen Modells bleibt in H5 gleich.

| Lage | all | short | adaptive | archive | reset | expand |
|---|---:|---:|---:|---:|---:|---:|
| Stabil | 7.459 | 7.376 | 7.459 | 7.172 | 7.350 | 7.168 |
| Beobachtung | 7.500 | 7.312 | 7.500 | 7.233 | 7.322 | 7.264 |
| Umkehr | 1.643 | 3.809 | 3.914 | 3.311 | 7.020 | 6.965 |
| Fehlantworten | 7.364 | 7.323 | 7.380 | 7.027 | 7.337 | 7.153 |
| Kombiniert | 1.422 | 3.222 | 3.252 | 3.055 | 7.003 | 6.893 |
| Rückkehr | 7.364 | 7.150 | 6.408 | 7.125 | 6.943 | 7.178 |

Die nächste Tabelle zählt bei expand die tatsächlichen Entscheidungen von A über 512 Kopfrunden pro Lage. Frühe Stände ab 25 zählt die Wahl eines Stands aus den Runden null bis 16 im letzten Viertel. Die Vergleichsspalten und der Brier-Fehler beziehen sich wieder auf beide Köpfe.

| Lage | Archiv A | Neu A | Frühe Stände ab 25 | ggü. short | ggü. archive | ggü. reset | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stabil | 159 | 0 | 36 | -208 (4) | -4 (5) | -182 (6) | 0,0668 |
| Beobachtung | 150 | 0 | 32 | -48 (7) | +31 (6) | -58 (7) | 0,0644 |
| Umkehr | 84 | 23 | 0 | +3156 (16) | +3654 (16) | -55 (8) | 0,0965 |
| Fehlantworten | 156 | 0 | 34 | -170 (5) | +126 (8) | -184 (4) | 0,0704 |
| Kombiniert | 77 | 28 | 0 | +3671 (16) | +3838 (16) | -110 (5) | 0,0993 |
| Rückkehr | 130 | 28 | 42 | +28 (8) | +53 (7) | +235 (10) | 0,0666 |

Bei dauerhafter Umkehr schlägt expand die Varianten archive und short in allen 16 Starts, auch in der kombinierten Lage. Die einfachere Variante reset erzielt dort noch 55 bzw. 110 zusätzliche Treffer gegenüber expand. Der frische Start trägt den größten Teil der Verbesserung.

Bei Rückkehr greift A in 42 der 128 späten Runden auf frühe Stände zurück. Im stabilen Unterricht tut A das ebenfalls 36-mal. Der Archivzugriff allein beweist keine erkannte Rückkehr. Gegen short reichen +28 Treffer und acht Startsiege nicht aus. Im stabilen Unterricht verliert expand 208 Treffer gegen short. Jeder Kopf bewertet bei expand 624 Alternativen pro Verlauf, bei short lediglich 96. Eine wachsende Auswahl kann mit nur sechs Kontrollfällen zu Fehlentscheidungen führen. Die Ursache ist damit noch nicht isoliert.

## H6 · Wachstum innerhalb eines Kopfes

[Zusatzplan](PT11H_GROWTH.md) · [Daten 1141–1156](evidence/pt11/growth11h.json) · [Privates Netz](../src/vibeweights/sprout11h.py) · [Unterricht](../scripts/lesson_growth11h.py)

Um die Breite getrennt von der Fragewahl zu messen, erhalten alle Varianten identische, zufällig gezogene zulässige Situationen. 40 Runden mit je fünf Übungsplätzen einschließlich eines Ausfalls und zwei Kontrollen ergeben 280 Anfragen pro Kopf. Keine verfälschten Antworten oder Rückfragen. Linear behält die beiden Ausgangsregeln. In der nichtlinearen Aufgabe entscheidet das Vorzeichen von x × y für A und von y × z für B. Beim Wechsel beginnt die nichtlineare Aufgabe nach 16 linearen Runden.

Ein zusätzlicher privater Neuronentyp reagiert besonders auf Punkte in der Nähe seines Zentrums. Der Kopf kann ein Neuron am stärksten überraschenden noch ungenutzten **bestätigten** Übungspunkt aufbauen. Sein neues Gewicht beginnt bei null. Allein der Aufbau verändert die Funktion deshalb nicht. Erst ein eigener Lernschritt verändert den Beitrag. Der Kopf kann die vorhandenen Neuronen weiterlernen, einen der beiden angebotenen Radien wählen, den kleinen Kopf weiterüben oder seinen Stand bewahren. Die Bewertung nutzt eigene Kontrollpaare und denselben Mechanismus für Fehleranstiege wie H3.

- plain verwendet den bisherigen kleinen Kopf.
- limited erhält die Zusatzmöglichkeiten bis zu vier weiteren Neuronen. Bestehende Zusatzgewichte dürfen danach weiterlernen.
- open kann ohne festes Breitenlimit weiterwachsen. Der Versuch finanziert pro Runde maximal ein neues Neuron.
- forced muss jede Runde erweitern. Diese Variante trainiert dabei die radialen Beiträge und lässt die bisherigen Gewichte des kleinen Kopfes unverändert. Sie unterscheidet sich damit auch im Lernweg. Der sauberere Vergleich zur Breitenfrage ist open gegen limited.

| Aufgabe | plain | limited | open | forced | ggü. plain | ggü. limited | ggü. forced |
|---|---:|---:|---:|---:|---:|---:|---:|
| Linear | 7.489 | 7.520 | 7.535 | 7.236 | +46 (12) | +15 (12) | +299 (13) |
| Nichtlinear | 4.831 | 5.143 | 5.410 | 4.849 | +579 (15) | +267 (12) | +561 (14) |
| Wechsel | 4.143 | 4.223 | 4.488 | 3.876 | +345 (13) | +265 (12) | +612 (13) |

Gegen limited bestehen beide vorab geforderten nichtlinearen Vergleiche mit jeweils zwölf Startsiegen. Auch gegenüber plain und forced liegt open in beiden Lagen über der Hürde. In der linearen Aufgabe beträgt der Gewinn gegenüber limited lediglich 15 gemeinsame Treffer. Es gibt keinen Beleg dafür, dass beliebig viel Wachstum hilft.

### Was hat der zusätzliche Teil tatsächlich beigetragen?

Min., Max. und Mittel beziehen sich pro Lage auf 32 private Köpfe in open. Danach blenden wir nach Ende des Lernens ausschließlich die zusätzlichen Beiträge dieser Köpfe aus. Die vorletzte Spalte zählt die verbliebenen gemeinsamen Treffer, die letzte alle dadurch veränderten Einzelentscheidungen.

| Aufgabe | Min. | Max. | Mittel | Über vier | Treffer ohne Zusatz | Andere Einzelantworten |
|---|---:|---:|---:|---:|---:|---:|
| Linear | 2 | 11 | 6,5938 | 26 | 7.365 | 426 |
| Nichtlinear | 6 | 21 | 12,5625 | 32 | 4.227 | 2.823 |
| Wechsel | 3 | 13 | 6,9062 | 27 | 3.825 | 2.148 |

Auf der nichtlinearen Aufgabe sinkt die gemeinsame Trefferzahl ohne die Zusatzbeiträge von 5.410 auf 4.227. Die zusätzlichen Neuronen beeinflussen also die Antworten. Der verbleibende kleine Kopf hat während des Unterrichts einen anderen Weg als plain genommen. Die Differenz von 1.183 Treffern beschreibt den Eingriff im fertigen Modell. Für den Vergleich mit einer Ausbildung ohne Erweiterung ist die Differenz von 579 gegenüber plain maßgeblich.

### Verlauf und Kosten

| Aufgabe | Runde 16 | Runde 24 | Runde 40 | Brier | Neuronen gesamt |
|---|---:|---:|---:|---:|---:|
| Linear · plain | 7.332 | 7.483 | 7.489 | 0,0404 | 0 |
| Linear · limited | 7.357 | 7.516 | 7.520 | 0,0400 | 125 |
| Linear · open | 7.357 | 7.516 | 7.535 | 0,0394 | 211 |
| Linear · forced | 6.615 | 7.085 | 7.236 | 0,0628 | 1.280 |
| Nichtlinear · plain | 3.919 | 4.372 | 4.831 | 0,1920 | 0 |
| Nichtlinear · limited | 4.115 | 4.597 | 5.143 | 0,1770 | 128 |
| Nichtlinear · open | 4.134 | 4.628 | 5.410 | 0,1637 | 402 |
| Nichtlinear · forced | 3.349 | 3.861 | 4.849 | 0,1790 | 1.280 |
| Wechsel · plain | 7.332 | 2.672 | 4.143 | 0,2242 | 0 |
| Wechsel · limited | 7.357 | 2.701 | 4.223 | 0,2180 | 127 |
| Wechsel · open | 7.357 | 2.697 | 4.488 | 0,2083 | 221 |
| Wechsel · forced | 6.615 | 2.659 | 3.876 | 0,2311 | 1.280 |

Die letzte Spalte summiert zusätzliche Neuronen über alle 32 Köpfe. Jede Erweiterung speichert Zentrum, Radius und trainierbaren Koeffizienten. Für Fortschrittsmessung, Kandidatenvergleich und Widerruf fallen weitere Prognosen und Speicher an. Gleich viele Lehrantworten bedeuten keine gleiche Rechenzeit. Bei open sind die beiden Radien und die verfügbaren Lernregeln im Versuch fest vorgegeben. Die Wahl der Breite wächst über die bisherige Grenze hinaus, die Art des Neurons wird noch vom Versuchsleiter angeboten.

## H4 und Folgeprüfungen · Schutz und Wiederherstellung

Die gemeinsame Basis bleibt vollständig eingefroren. Pro Start wurden 256 frühere Entscheidungen in jedem von vier Fächern vor und nach dem gesamten Unterricht verglichen. **Alle 49.152 Altentscheidungen und alle 48 Ausgangsmodelle bleiben unverändert.** Die Köpfe verarbeiten ihre eigenen Belege. Die Nachweise setzen einen vertrauenswürdigen Host für Herkunft und aktuelle Freigaben voraus.

In H4 und H5 entziehen wir A die Zweitantwort aus Runde 18. Die angezweifelte Erstantwort bleibt gesperrt. Bei einer Kontrollfrage entfällt das gesamte Paar im Fehlerverlauf und Gedächtnis. In H6 entfällt die erste erhaltene Übungsantwort derselben Runde. Nach Neustart am versiegelten Stand 16 werden alle Folgeentscheidungen neu getroffen. Die Tabelle vergleicht den rekonstruierten Verlauf mit vollständigem Neutraining und zählt gegenüber der ursprünglichen Geschichte geänderte Kandidatenwahlen und Abschlussentscheidungen.

| Entzug | Fälle | Exakt | Andere Wahl | Betroffene Läufe | Andere Antworten A |
|---|---:|---:|---:|---:|---:|
| H4 | 96 | 96 | 227 | 57 | 3.623 |
| H5 | 96 | 96 | 231 | 27 | 736 |
| H6 | 48 | 48 | 99 | 17 | 213 |

In allen 240 Fällen stimmen Wiederanlauf und Neutraining exakt überein. B bleibt in dieser getrennten Versuchsanordnung unverändert. In 36 der 48 Wachstumsversuche verändern sich durch den Entzug die zusätzlichen Neuronen oder ihre Gewichte. Alle 144 Prüfungen mit veraltetem Verlauf, zusätzlichem unautorisiertem Neuron oder vertauschten Erweiterungen greifen. Ein Test über 43 Runden mit vier angebotenen Radien deckte einen Unterschied zwischen Liste und Tupel bei der Wiederherstellung auf. Der Lader stellt das ursprüngliche Paarformat wieder her. Nach der Korrektur bleibt der gesamte Bericht bytegleich.

## Reproduktion mit Python 3.12

Die [GitHub-Prüfung](../.github/workflows/pt11h.yml) erzeugt alle drei Berichte neu und vergleicht sie bytegenau. Die unabhängigen Nachrechnungen starten bei den gespeicherten PT11A-Modellen und prüfen 1.344 Lernverläufe, 1.376.256 binäre Abschlussentscheidungen und die Folgen aller 240 Entzüge. Die detaillierten Protokolle entstehen beim Lauf. Die JSON-Berichte enthalten Einzelwerte pro Start und die Prüfsummen der Verläufe. Die neun Tabellen werden direkt aus den Einzelwerten berechnet.

```bash
set -eu
export PYTHONPATH=src
work=$(mktemp -d)
python -m unittest discover -s tests -p 'test_*11*.py'
for t in change11h archive11h growth11h
do
  python "scripts/trial_$t.py" --journal-dir "$work/$t" > "$work/$t.json"
  cmp "$work/$t.json" "docs/evidence/pt11/$t.json"
done
python tests/replay11h.py --journal-dir "$work/change11h" --report "$work/change11h.json"
python tests/replay_archive11h.py --journal-dir "$work/archive11h" --report "$work/archive11h.json"
python tests/replay_growth11h.py --journal-dir "$work/growth11h" --report "$work/growth11h.json"
python tests/check_tables11h.py
```

**Entscheidung.** Die private Erweiterung besteht den festgelegten Breitenvergleich. Der Nutzen der Archivwahl und die Unterscheidung zwischen fehlerhaften Belegen und echten Änderungen bleiben offen. Die Vorschule bleibt aktiv. Für PT11I eine faire Auswahl zwischen Weiterlernen, Reaktivieren, Neustart und Wachstum auf neuen Starts prüfen. Einen festen Teil frischer Kontrollen erst nach der Wahl verwenden und die Kosten für Speicher, Prognosen und Fehlentscheidungen getrennt messen. Kein automatischer Schreibzugriff auf den Weltbildkern.
