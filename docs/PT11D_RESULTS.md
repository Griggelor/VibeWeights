# PT11D · Was dürfen zwei Köpfe voneinander lernen?

21. Dezember 2026 · [Ausgang PT11C](PT11C_RESULTS.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Entwicklungsjournal](DEVELOPMENT_LOG.md)

**Entscheidung für die Vorschule.** Beide Köpfe behalten ihre eigenen Gewichte und wählen ihre Übungen zunächst selbst. Sie dürfen für eine Geschichte gemeinsam antworten. Für eine automatische Übernahme von Gewichten oder Unterrichtsbelegen reicht die Evidenz nicht aus. Ein zurückgezogener Beleg kann auch den Lernweg des anderen Kopfs verändern. Dann müssen beide Wege ab dem letzten sauberen Stand neu berechnet werden.

| Versuchsreihe | Vorab festgelegt | Daten | Wichtigster Befund |
|---|---|---|---|
| D1–4 · Gewichte, Kern, Geschichten und Korrektur | [Plan](PT11D_PLAN.md) | [joint11d.json](evidence/pt11/joint11d.json) | Die geprüfte Mischung kostet gegenüber getrenntem Lernen 76 und 64 gemeinsame Treffer. |
| D5 · Vier Beispiele je Richtung | [Ergänzung](PT11D_PARTIAL.md) | [partial11d.json](evidence/pt11/partial11d.json) | Auf passendem Teilgebiet helfen fremde Beispiele gegenüber eigener Wiederholung. Freie Fragewahl bleibt der stärkere Prüfstein. |
| D6 · Zwei Beispiele je Richtung und Widerruf | [Ergänzung](PT11D_REVISION.md) | [revision11d.json](evidence/pt11/revision11d.json) | Alle 32 Verläufe sind wiederherstellbar. Bei einseitiger Bereinigung bleiben 368 abweichende Entscheidungen von B. |

## Was die Köpfe wissen

A übernimmt den Schalter aus PT11A nach 96 Blöcken verteilter Wiederholung. B beginnt mit neuen Zufallsgewichten. Beide sehen drei Zahlen und einen konstanten Eingang. A öffnet bei positivem Wert von 5x−7y+3z. Für B gilt in der nahen Welt 5x−7y−2z und in der fernen Welt −5x+7y+3z. Die Lehrfunktion kennt diese Regeln. Die Lernenden wählen ihre Fragen anhand eigener Vorhersagen. Die Fachkennung, die Auswahlverfahren und die erlaubten Wege zum Austausch sind vorgegeben.

Jede Reihe hat 16 eigene Starts. Beide Welten eines Starts verwenden dieselbe Vorgeschichte und gekoppelte Eingaben. Die Lernstände werden vor der Prüfung fixiert. Gezählt wird ein gemeinsamer Treffer nur, wenn beide Köpfe am selben Eingang richtig liegen. Das können gegensätzliche Antworten sein. Je Welt und Zeitpunkt gibt es 16 × 512 = 8.192 gemeinsame Prüfungen. Die Vergleichseinheit ist der Start. Die beiden Welten und die vielen Einzelentscheidungen sind keine unabhängigen Wiederholungen. Die Schwellen dienen der Auswahl von Forschungsvarianten. Sie sind kein statistischer Nachweis für andere Aufgabenfamilien.

## D1 · Ganze Gewichte übertragen

[Unterricht](../scripts/lesson11d.py) · [Austausch](../scripts/exchange11d.py) · [Kontrollen](../scripts/controls11d.py) · [Auswertung](../src/vibeweights/joint11d.py)

In jeder von 24 Runden wählen beide Köpfe zuerst unabhängig acht unsichere aus 32 neuen Signalen. Vor der Lehrantwort stehen die Vorhersagen des eigenen Stands und zweier Mischungen fest. Jede Mischung enthält 75 % eigene und 25 % fremde Gewichte, einmal gleichsinnig und einmal mit umgekehrtem Vorzeichen. Mindestens zwei vermiedene Fehler auf den acht Fragen sind für einen Wechsel nötig. Dieselben acht Antworten dienen anschließend dem Training. So ist die lokale Übernahmeprüfung günstiger als eine zweite Befragung, aber anfällig für Zufallstreffer. Ein neuer Fehler von A kann B frühestens in der folgenden Runde erreichen.

| Verfahren | Nah nach 8 | Fern nach 8 | Nah nach 24 | Fern nach 24 | Nah später, neu | Fern später, neu |
|---|---:|---:|---:|---:|---:|---:|
| Getrennt | 7.405 | 7.462 | 7.707 | 7.730 | 7.723 | 7.748 |
| Geprüfte Mischung | 7.428 | 7.406 | 7.631 | 7.666 | 7.619 | 7.641 |
| Immer positiv mischen | 7.351 | 3.490 | 7.465 | 6.239 | 7.445 | 6.276 |
| Nur positive Verbesserung | 7.446 | 7.259 | 7.690 | 7.730 | 7.686 | 7.736 |
| Nur A empfängt | 7.392 | 7.451 | 7.681 | 7.692 | 7.689 | 7.700 |
| Nur B empfängt | 7.437 | 7.410 | 7.652 | 7.656 | 7.636 | 7.680 |

Die geprüfte Mischung gewinnt am Ende gegen getrenntes Lernen in 2 von 16 nahen und 4 von 16 fernen Starts. Gefordert waren jeweils mindestens neun Siege und ein positiver Saldo. A verliert 37 bzw. 59 Treffer, B verliert 40 bzw. 7. In der fernen Welt überschreitet A die zulässigen 0,5 Prozentpunkte Rückstand. Bei unterschiedlicher Wahrheit treffen beide zusammen 1.210 von 1.446 bzw. 6.123 von 6.425 Mal. Getrennt sind es 1.238 bzw. 6.184. Das kleine Plus nach acht Runden in der nahen Welt hält nicht.

## D2 · Was der Kernschutz leistet

[Lokale Projektion](../src/vibeweights/local11c.py) · [Bindung und Wiederaufnahme](../src/vibeweights/binding11d.py) · [Messung](../scripts/trial_joint11d.py)

Der gemeinsame Kern hat 16 Gewichte. Jeder Schalter hat fünf Ausgabegewichte. Vier weitere lokale Werte beschreiben seine private Änderung am Kern. Nach jedem Schritt wird diese Änderung wieder auf die aktuelle Richtung des Ausgabekopfs projiziert. Für die alten Fächer umgeht die Auswertung die lokalen Änderungen ganz. Die Trennung ist eine Konstruktionsentscheidung. Die Köpfe haben diese Grenze nicht selbst entdeckt.

| Vergleich | Zusätzliche lokale Kernwerte je Kopf | Auswahl und Prüfung je Paar | Nah direkt | Fern direkt | Nah später, neu | Fern später, neu |
|---|---:|---:|---:|---:|---:|---:|
| Geprüfte Mischung mit Projektion | 4 | 2.688 | 7.631 | 7.666 | 7.619 | 7.641 |
| Geprüfte Mischung mit linearem Zusatz | 4 | 2.688 | 7.468 | 7.494 | 7.444 | 7.490 |
| Vollständige Privatkopie | 16 | 1.536 | 7.736 | 7.760 | 7.749 | 7.756 |
| Beide schreiben in den Kern | 0 | 1.536 | 7.627 | 7.670 | 7.561 | 7.587 |
| Linearer Zusatz allein | 4 | 1.536 | 7.604 | 7.630 | 7.595 | 7.626 |
| Eingefrorener Kern | 0 | 1.536 | 7.498 | 7.542 | 7.487 | 7.536 |

Alle Verfahren erhalten 384 beschriftete Updates pro Paar. Bei gleichem Umfang und gleicher Zahl an Vorhersagen gewinnt die Projektion gegen den linearen Zusatz sofort in jeweils 13 Starts und später in 14 bzw. 12. Gegen die volle Kopie fehlen direkt 105 bzw. 94 gemeinsame Treffer. Speicher für Protokolle, Herkunft und temporär berechnete Matrizen ist in der Spalte der Kernwerte nicht enthalten.

**Altverhalten.** 256 Aufgaben pro Fach und Start ergeben je Welt 16.384 Entscheidungen. In allen geschützten Varianten stimmen die Entscheidungen direkt mit dem Eingangskern überein. Wenn beide Köpfe mit Faktor 0,1 in den Kern schreiben, ergibt sich folgendes Bild. Ein Gewinn an anderer Stelle macht eine zuvor gelöste Aufgabe nicht wieder richtig.

| Altes Fach | Nah verloren | Nah gewonnen | Fern verloren | Fern gewonnen |
|---|---:|---:|---:|---:|
| old_a | 7 | 3 | 6 | 2 |
| old_b | 49 | 5 | 55 | 4 |
| omitted | 65 | 13 | 64 | 14 |
| new | 31 | 40 | 29 | 44 |
| Gesamt | 152 | 61 | 154 | 64 |

**Späterer Fachunterricht.** 96 Achterblöcke in old_a und old_b dürfen den Kern verändern. Alle geschützten Modelle folgen bei alten Fragen exakt der autorisierten Folgeversion. Gegenüber dem Eingang verliert diese Version auf denselben Aufgaben 73 richtige Antworten und gewinnt 83. Auf dem frischen Bestand sind es 93 Verluste und 97 Gewinne (39 + 47 + 1 + 10). Die Prüfungen vergleichen jeweils beide Versionen auf denselben Eingaben. Die lokale Trennung verhindert damit eine bestimmte Ursache des Vergessens. Eine allgemeine Bestandsgarantie gibt es nicht.

**Vertrauensgrenze.** Für D1–4 bindet der Host beide Köpfe an die genaue Basis, Welt, Revision, Rolle und beide Unterrichtsverläufe einschließlich verworfener Angebote. Er verwahrt den Vergleichsbeleg separat und bestätigt die Umbindung an die Folgeversion. 320 von 320 absichtlichen Fehlzuordnungen und Beschädigungen wurden abgewiesen. Ein gültiger Kopf auf der falschen Aufgabe fällt nur auf, wenn die Sollrolle unabhängig bekannt ist. Wer beide Seiten der Prüfung ersetzen kann, kann auch passende Belege erzeugen. D5 und D6 prüfen die Basis und den Lernverlauf im Versuch. Sie führen keinen externen Freigabedienst ein.

## D3 · Gemeinsam über drei Ereignisse entscheiden

[Geschichten](../scripts/stories11d.py) · [Rollenzuordnung](../src/vibeweights/dual_story11d.py)

64 unbekannte Geschichten je Start, sechs Wortbelegungen und zwei Sachfragen ergeben pro Welt 6.144 Fälle mit 12.288 Teilantworten. Die ursprüngliche Identität wird zusätzlich kontrolliert. Für jeden der drei Schalter ist die Rolle ausdrücklich im Text genannt. Bei einer Vorhersage im offenen Intervall von 0,30 bis 0,70 werden beide Möglichkeiten verfolgt. Eine Teilantwort wird nur ausgegeben, wenn alle verbleibenden Folgen darin übereinstimmen.

| Geprüfte Mischung | Fehler nah | Enthalten nah | Fehler fern | Enthalten fern |
|---|---:|---:|---:|---:|
| Immer entscheiden | 360 | 0 | 406 | 0 |
| Unsicherheit verfolgen | 7 | 1.786 | 11 | 1.990 |
| Zusätzlich zweiten Wortbeleg entziehen | 6 | 7.290 | 5 | 7.488 |
| Unsicherheit nach späterem Unterricht, neue Geschichten | 39 | 1.790 | 22 | 1.978 |
| Absichtlich vertauschte Rollen, immer entscheiden | 1.960 | 0 | 5.334 | 0 |

Direkt bleiben 85,5 % bzw. 83,8 % der Teilfragen beantwortet. Die vorab geforderte Halbierung der Fehler bei mindestens 75 % Abdeckung gelingt. Das hat einen Preis. Bei festen Entscheidungen sind in der nahen Welt 5.823 Endergebnisse vollständig richtig, davon 5.592 mit drei richtigen Schaltern. 231 Endergebnisse verdecken also eine falsche Zwischenentscheidung. Mit Enthaltung sind 4.582 vollständig richtig, davon 4.385 auch bei den drei ungefilterten Schalterentscheidungen. Getrenntes Lernen liefert bei derselben Enthaltungsregel 4.950 vollständige Ergebnisse, 23 falsche Teilantworten und 1.337 Enthaltungen. Eine reine Fehlerzahl bevorzugt vorsichtige Verfahren.

**Ein konkreter Fall aus Start 701.** Mira wird in Nora umbenannt. Später tauschen Nora und Kuno die Schilder. Der heutige Kuno hieß anfangs Mira. Auf die Mengenfrage ergeben sich zunächst neun Kugeln. Nach Entzug eines Wortbelegs bleibt in der nahen Welt offen, wie viele es sind. Alle zulässigen Abläufe stimmen aber noch darin überein, dass Kuno nicht mehr Kugeln hat als Nora. Der Schlüssel `worlds.near.trace` in den [Daten](evidence/pt11/joint11d.json) enthält Wortlaut, Signale, Einzelentscheidungen und Antworten. Der kontrollierte Leser und die möglichen Wortbelegungen sind vorgegeben.

## D4 · Wann ein Irrtum den Partner erreicht

Gezielt wird nur die erste ausgewählte Lehrantwort von A in einer Runde umgekehrt. Bei der Störung in Runde 9 ändert B seine Parameter anschließend in 13 von 16 nahen und 11 von 16 fernen Starts. B verliert 30 bzw. 22 zuvor richtige Antworten und gewinnt 13 bzw. 16. Bei einer Störung gleich zu Beginn ändern sich die Parameter von B in 14 bzw. 16 Starts. In der getrennten Kontrolle bleibt B in allen Fällen unverändert.

Der Stand nach Runde 8 enthält beide Verläufe. Bei Korrektur oder Entzug werden auch alle späteren Fragen und Angebote neu bestimmt. Die letzten 16 Runden liefern in 32 von 32 Fällen pro Eingriff denselben gespeicherten Endstand wie ein vollständiger Lauf mit der richtigen bzw. der fehlenden Antwort. Die Information, welche Antwort ungültig ist, kommt von außen.

## D5 · Nur Belege für eine gemeinsame Teilaufgabe weitergeben

[Versuch D5](../scripts/trial_partial11d.py) · Starts 721–736

Auf jeder der drei Koordinatenebenen erhalten beide Köpfe acht gemeinsame Beispiele. Genau eine Ebene muss zwei Klassen pro Kopf und durchgehend gleiche oder entgegengesetzte Antworten zeigen. Die Köpfe erkennen so bei 15 von 16 Starts je Welt die Ebene z = 0 und die richtige Richtung. In Start 729 fehlt die zweite Klasse. Alle Verfahren fallen dort mit identischer Auswahl und identischen Ergebnissen auf freie Übung zurück. Dieser Start zählt mit.

Danach wählt jeder Kopf vier unsichere Ebenenpunkte und vier weitere Aufgaben pro Runde. Er lernt zusätzlich an vier Antworten des Partners oder wiederholt seine vier eigenen. Die freie Kontrolle kann alle acht Aufgaben frei auswählen. Pro Kopf sind das 192 direkte Antworten, 672 Auswahlvorhersagen und 276 Updates. Die Kontrolle der übertragenen Antworten gegen die Empfängerregel erfolgt erst nach dem Lernen.

| Gemeinsame Treffer | Nah sofort | Fern sofort | Nah später, neu | Fern später, neu |
|---|---:|---:|---:|---:|
| Austausch | 7.694 | 7.718 | 7.686 | 7.715 |
| Eigene Wiederholung | 7.631 | 7.638 | 7.618 | 7.655 |
| Freie Auswahl | 7.725 | 7.683 | 7.723 | 7.638 |
| Nur A empfängt | 7.654 | 7.654 | 7.638 | 7.671 |
| Nur B empfängt | 7.671 | 7.685 | 7.664 | 7.687 |

Gegen eigene Wiederholung gewinnt der Austausch in 9 bzw. 12 Starts. Gegen freie Wahl sind es 6 bzw. 9. Der beidseitige Austausch übertrifft hier beide einseitigen Varianten im Saldo. Keine der 5.040 tatsächlich im beidseitigen Versuch übertragenen Antworten war falsch.

**Präzisierung nach der ersten Auswertung.** Die ursprüngliche Auswertung verlangte zusätzlich in jedem Start volle Beteiligung. Das scheitert an der vorgesehenen Enthaltung bei 729. Die strengere Prüfung bleibt als `complete=false` und `strict_repeat_pass=false` sichtbar. Die ergänzende Prüfung trennt Fehler unter den erfolgten Übertragungen von der Abdeckung. Nur so gilt `repeat_pass=true`. Der Vergleich mit freier Wahl bleibt negativ. Kein Messwert und kein Start wurde entfernt.

**Gegenbeispiel.** In allen 30 aktiven Fällen lässt sich zwischen zwei Beobachtungen ein schmaler Bereich konstruieren, in dem B anders antwortet. Sämtliche Kalibrierungsantworten bleiben identisch. Eine passende Beobachtungsreihe garantiert also keine sichere Übertragung. Schon die Suche auf Koordinatenebenen nutzt auf die Aufgaben zugeschnittenes Vorwissen.

## D6 · Weniger teilen und die Grundlage des Austauschs widerrufen

[Versuch D6](../scripts/trial_revision11d.py) · Starts 741–756

Jeder zweite Kalibrierungspunkt wird auf die Gegenseite gespiegelt. In 32 von 32 Fällen wird die richtige Ebene erkannt. Zwei statt vier gemeinsame Aufgaben pro Richtung ergeben 234 Updates pro Kopf und im beidseitigen Versuch 2.688 korrekte Übertragungen. Dieselben 192 Antworten und 672 Auswahlvorhersagen wie in D5 stehen zur Verfügung. Freie Wahl von Beginn an verbraucht 768 Auswahlvorhersagen. Die neuen Starts und die geänderte Kalibrierung erlauben keinen isolierten Schluss über die Zahl der geteilten Aufgaben.

| Austausch gegenüber Kontrolle | Nah sofort | Siege | Fern sofort | Siege | Nah später, neu | Fern später, neu |
|---|---:|---:|---:|---:|---:|---:|
| Eigene Wiederholung | −2 | 9 | +5 | 9 | +41 | +50 |
| Frei nach Kalibrierung | +10 | 7 | −9 | 7 | +17 | −6 |
| Frei von Beginn an | +18 | 8 | −9 | 7 | +31 | −1 |
| Nur A empfängt | −13 | 7 | 0 | 6 | −12 | −5 |
| Nur B empfängt | +10 | 10 | −7 | 9 | +54 | +54 |

Der Austausch erreicht direkt 7.662 bzw. 7.654 gemeinsame Treffer. Kein Vergleich mit den drei Hauptkontrollen erfüllt alle Kriterien. Auch der Mehrwert beider Richtungen bleibt aus. Bei den Geschichten lässt der Austausch 40 bzw. 44 falsche Teilantworten bei 1.462 bzw. 1.268 Enthaltungen zu. Freie Wahl nach Kalibrierung ergibt 75 bzw. 81 Fehler bei 1.279 bzw. 1.087 Enthaltungen. Die Geschichten dienen hier der Diagnose.

**Widerruf der ersten Antwort von A in Runde 3.** Die Lücke sperrt die Übertragung und ändert die anschließende Auswahl auf freie Übung. A erhält ein Update weniger. Nach vollständiger Rücknahme ändert A gegenüber dem ursprünglichen Stand 207 bzw. 201 Entscheidungen. B ändert 187 bzw. 181, obwohl seine eigenen Kalibrierungsantworten gültig bleiben. B stimmt danach exakt mit der freien Kontrolle überein. Wer nur A bereinigt, behält bei B gegenüber dem korrekten Stand 92 bzw. 97 zusätzliche Fehler und zugleich 95 bzw. 84 zufällige Verbesserungen. Eine ähnliche Trefferzahl würde die falsche Herkunft verdecken.

Die erneute Bestätigung und die Rücknahme ab dem Stand nach Runde 2 stimmen jeweils in allen 32 Verläufen mit vollständigem Neutraining überein, einschließlich Auswahl, lokaler Gewichte und Übertragungen. Der Eingriff verändert den Zugang zum Austausch und die Übungsauswahl zugleich. Die 368 Entscheidungsänderungen sind daher keine isolierte Wirkung des Inhalts eines einzelnen Belegs.

## Prüfweg

Mit Python 3.12 aus dem Repository in einer Bash-Shell. Für PT11D genügt die Standardbibliothek. Die zusätzliche PT10-Auswahl enthält einen optionalen PyTorch-Fall.

```bash
export PYTHONPATH=src
work=$(mktemp -d)
python -m unittest discover -s tests -p 'test_*11*.py'
python scripts/trial_joint11d.py --journal-dir "$work/journal" > "$work/joint11d.json"
python tests/replay11d.py --journal-dir "$work/journal"
python scripts/trial_partial11d.py > "$work/partial11d.json"
python scripts/trial_revision11d.py > "$work/revision11d.json"
for trial in joint11d partial11d revision11d
do
  cmp "$work/$trial.json" "docs/evidence/pt11/$trial.json" || exit 1
done
python tests/replay_transfer11d.py
python tests/check_tables11d.py
PYTHONPATH=src:tests python -m unittest test_{budget,curriculum,gate,guard,mechanism,readiness,remedy,repair,school,sensor}10
```

- 86 Vorschultests bestanden, darunter 36 neue. In der lokalen PT10-Auswahl 66 bestanden und ein PyTorch-Fall übersprungen.
- [Unabhängige Nachrechnung D1](../tests/replay11d.py) prüft 192 Verläufe, 9.216 Fragenauswahlen, 73.728 Updates, 384 paarweise Speicherstände und 393.216 Entscheidungen. Größte absolute Gewichtsabweichung 5,33 × 10⁻¹⁵. Alle Entscheidungen stimmen.
- [Unabhängige Nachrechnung D5/D6](../tests/replay_transfer11d.py) beginnt bei neu erstellten PT11A-Ständen. 160 und 192 Auswahlprotokolle, 320 und 448 Ergebnisgruppen sowie 327.680 und 458.752 Einzelentscheidungen stimmen. Eine zweite Simulation der Zustandsänderungen bestätigt die Teilantworten aller 30 D6-Geschichtenprüfungen. Sie verwendet keinen zweiten deutschen Textparser.
- Die [Tabellenprüfung](../tests/check_tables11d.py) gleicht alle 32 Zahlenzeilen mit den Rohdaten ab. Die Durchsicht ergab zwei Übertragungsfehler in der nahen Welt. Die ungeprüfte positive Mischung erreicht nach acht Runden 7.351 Treffer, der eingefrorene Kern nach 24 Runden 7.498. Messdaten und Entscheidungen blieben unverändert.
- Der [GitHub-Prüflauf](../.github/workflows/pt11d.yml) erzeugt alle drei Berichte erneut, vergleicht sie bytegenau und führt zusätzlich die D1-Nachrechnung aus. Die Rohdaten enthalten auch die erfolglosen Vergleiche.

## Nächster Versuch

Für PT11E in der Vorschule sollten zwei Fragen getrennt werden. Kann ein Kopf vor einer Übernahme selbst eine Gegenprobe wählen, die eine nur scheinbare Übereinstimmung aufdeckt? Und lässt sich die zuständige Rolle aus Belegen ermitteln, wenn der Text sie nicht verrät? Dafür auch Welten ohne passendes Teilgebiet und mit Ausnahmen zwischen den Proben einplanen, alle Lehranfragen mitzählen und freie Auswahl beibehalten. Beim Widerruf zusätzlich einen Kontrollarm mit unveränderter Aufgabenauswahl vorsehen. Keine Produktivaktivierung, kein Klassenwechsel.
