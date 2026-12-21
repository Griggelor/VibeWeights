# PT11A/B · Wie viele Kugeln sind noch unter dem Tuch?

21. Dezember 2026 · [Vorabplan A](PT11_PLAN.md) · [Zusatzplan B](PT11_B_PLAN.md) · [Ausgangspunkt PT10](PT10_FJ_RESULTS.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Entwurf #929](https://github.com/Griggelor/VibeWeights/pull/929)

**Die erste beaufsichtigte Vorschulstunde erfüllt die absoluten Kriterien.** Bei 2.940 von 3.072 neuen Geschichten stimmen ursprünglicher Name, Schalter, Menge und Vergleich. Das Verfahren mit dem ähnlichsten Übungsbeispiel schafft zwölf mehr. Gezielte Rückfragen verbessern den Schalter im getrennten Folgeversuch um 0,56 Prozentpunkte gegenüber zufälliger Übung, mit einem messbaren Verlust im ausgesparten Fach. Wir bleiben in der Vorschule.

## Eine Geschichte aus dem Lauf

Im ersten Versuch liegen sechs Kugeln in Rose, acht in Klee und sieben in Mohn. Klee liegt unter dem Tuch. Mohn „wuselt“ Klee. Klee heißt jetzt Lilie. Falls der Schalter öffnet, „daxelt“ Lilie Mohn. Rose „wuselt“ Lilie. Wie hieß Lilie früher, wie viele Kugeln enthält sie, hat sie mehr als Mohn?

In Welt 0 bedeutet „wuselt“ eine Übergabe und „daxelt“ einen Zuwachs. Der Anfangsname ist **Klee**. Nach der ersten Übergabe hat die verdeckte Dose neun Kugeln, Mohn noch sechs. Die letzte Übergabe von Rose erhöht den Bestand auf **zehn bei geschlossenem Schalter** oder **elf bei offenem Schalter**. Der Vergleich bleibt in beiden Fällen wahr. Das Netz entscheidet beide Signale richtig. Der [Originaldialog mit den Signalwerten](evidence/pt11/preschool11.json) steht unter `trace`.

Nach Entzug der zweiten Demonstration kann „wuselt“ auch eine Abnahme ohne Übergabe bedeuten. Die Zahl ist offen, die Dose enthält in beiden Deutungen mehr als Mohn. Ohne Quellenprüfung würde ein gemeinsam falscher Bericht bei geschlossenem Schalter acht und bei offenem neun Kugeln ergeben.

## A · Was in diesem Versuch gelernt wird

Die 18 PT10J-Bedingungen werden vor der Ausführung neu berechnet. Für die Starts 211–226 rekonstruiert der [Kurs](../scripts/preschool_course11.py) das PT10I-Netz nach gezielter Nachhilfe und verteilter Wiederholung. Die 32 lokalen Vorgängerjournale für diese beiden Abschnitte stimmen Zeile für Zeile mit dem Vorlauf überein. Ein neuer Ausgang mit fünf anfangs neutralen Parametern lernt aus dreidimensionalen Signalen, ob eine Handlung stattfindet. Der gemeinsame Kern mit 16 Parametern lernt mit einem Zehntel der lokalen Rate. Die anderen Köpfe teilen diesen Kern. Ein unveränderter Kopf garantiert deshalb keinen unveränderten Abruf.

Zwei geprüfte Demonstrationen je Welt legen die ersten beiden Verben fest. Aus der bekannten Eins-zu-eins-Zuordnung folgt das dritte. Der [deutsche Leser](../src/vibeweights/preschool11.py) löst Namen, Umbenennungen und Schildtausch in Ereignisreihenfolge auf. Der gelernte Schalter steuert einen Schritt der Rechnung. Nach einem Widerruf werden die Antworten einzeln über alle verbleibenden Wortbedeutungen geprüft. Grammatik, Objektverwaltung, Rechnen und die Familie der Wortbedeutungen sind programmiert. Die sechs Gegenwelten teilen ein Schalternetz pro Start. Die Wortbelege liegen getrennt vom Netz vor. Die Eingabe „unter dem Tuch“ benennt die verdeckte Dose, visuelle Wahrnehmung wird nicht geprüft.

[Auswertung A](../scripts/trial_preschool11.py) · [Rohdaten A](evidence/pt11/preschool11.json)

| Messpunkt | Vollständig von 3.072 | Anteil | Vergleich richtig | Ausgespartes Fach von 4.096 |
|---|---:|---:|---:|---:|
| Vor Unterricht | 0 | 0,00 % | 686 | 3.937 |
| Wortbelege allein, neutraler Schalter | 1.536 | 50,00 % | 2.682 | 3.937 |
| Nach 96 Runden | 2.904 | 94,53 % | 3.039 | 3.959 |
| Nach weiteren 24 Runden mit Wiederholung | 2.850 | 92,77 % | 3.023 | 3.955 |
| Nach weiteren 96 Runden mit Wiederholung | 2.874 | 93,55 % | 3.030 | 3.945 |
| Derselbe Stand mit unbekannten Namen, Schildtausch und längerer Folge | 2.940 | 95,70 % | 3.050 | unveränderter Prüfbestand |

Vor Unterricht bleibt die Anzahl in allen Fällen offen. Auch der neutrale Kopf entscheidet bei 0,5 bereits für „offen“. Je zwei Geschichten unterscheiden sich nur im Vorzeichen des Signals. Ein Trefferpaar verlangt somit zwei verschiedene Mengenantworten. Nach dem Wiederöffnen und der erneuten Lehre stimmen alle einzelnen Ausgaben mit dem unterrichteten Zustand überein. Gegenüber dem Stand direkt nach der Lektion gehen bei verteilter Wiederholung bis Runde 96 auf denselben Aufgaben 60 Treffer verloren und 30 kommen hinzu. Der Vergleichszweig ohne Wiederholung erreicht 2.904. Die vorab verlangte positive Differenz bleibt aus. Auf neuen Aufgaben liegen die Zweige bei 2.940 gegenüber 2.922.

### Woher kommen die Fehler?

| Verfahren bei neuen Aufgaben | Vollständig | Siege des gemeinsamen Verfahrens | Gleichstände |
|---|---:|---:|---:|
| Gemeinsamer Pfad | 2.940 | – | – |
| Nächstes beobachtetes Signal und symbolische Wörter | 2.952 | 6 | 5 |
| Netz und direkte lokale Wortwahl | 1.653 | 16 | 0 |
| Netz und globale Zuordnung der Wortausgänge | 2.940 | 0 | 16 |
| Exakter Schalter und symbolische Wörter | 3.072 | – | – |

Der Schalter ist an allen 132 Fehlern beteiligt. Davon lassen 110 den Vergleich unverändert richtig erscheinen. Die globale Wortwahl nutzt dieselbe bekannte Bijektion wie das symbolische Verfahren und erreicht bei allen Starts Gleichstand. Die direkte Wahl hat beim nie gezeigten Verb drei gleiche Gewichte und nimmt den ersten Ausgang. Der große Abstand zu dieser schwachen Kontrolle belegt keinen allgemeinen Vorteil. Im neuen Satz reicht die Leistung pro Start von 150 bis 192 von 192. Das 85-%-Kriterium gilt für das Gesamtpanel.

Je Kursabschnitt 96 Achterblöcke, also 768 Updates. Im ersten Abschnitt sind 256 Schalterbeispiele enthalten. Später kommen je nach Zweig 192 oder null hinzu. Die Nachbarsuche vergleicht pro neuem Signal 448 gespeicherte Beobachtungen, das Netz braucht einen Vorwärtslauf. Die parametrischen Wortkontrollen verwenden je Welt 64 Präsentationen der zwei Demonstrationen mit je drei Ausgängen. Der Vergleich misst Vollständigkeit bei verschiedenem Rechen- und Speicheraufwand.

### Widerruf und fehlerhafte Quellen

Bei Entzug eines Belegs enthalten sich 2.090 von 3.072 Geschichten in mindestens einer Sachfrage. 924 bleiben vollständig richtig. 75 enthalten mindestens eine falsche Antwort. Die Zählungen für Enthaltung und Fehler können sich überschneiden. Der Abgleich mit den beiden möglichen Welten bestätigt für jede Frage die korrekte Enthaltung **unter der jeweils angenommenen Schalterstellung**. Mit exaktem Schalter gibt es 990 vollständige Treffer, 2.082 teilweise oder ganz offene Fälle und keine falsche Antwort. Der Schalter selbst kann bisher keine Unsicherheit ausdrücken.

Zwei gleichlautende Falschmeldungen werden in allen sechs Welten durch Vergleich mit der vertrauenswürdigen Beobachtung abgewiesen. Die ungeprüfte Kopie liefert in 2.125 Geschichten mindestens eine falsche Sachantwort. Bei ebenfalls falscher Referenz kann der Fehler bestehen bleiben. Ein Test zeigt diese Grenze ausdrücklich.

## B · Welche Übung lohnt sich?

Nach der Fehlerlokalisierung wurde der [zweite Plan](https://github.com/Griggelor/VibeWeights/blob/0de60e1830c28d3b590b2d06c1dd7999585c9361/docs/PT11_B_PLAN.md) vor der Zusatzmessung festgelegt. Die [Fragewahl](../scripts/trial_questions11.py) erhält 24-mal 32 neue Signale. Sie erfragt die acht Beschriftungen mit dem kleinsten Abstand der Vorhersage zu 0,5. Die Zufallskontrolle erhält die ersten acht desselben Zufallsstroms. Beide Verfahren verbrauchen pro Start 768 Vorhersagen und 192 Lernschritte. Der Kontrollstand ohne Zusatzunterricht kostet keine Updates. Die Wortbelege bleiben identisch.

[Messdaten B](evidence/pt11/questions11.json) · Nach einem Schildtausch wird abwechselnd nach der verdeckten oder einer anderen Dose gefragt. Dieser neue Test hat nur eine Mengenhandlung. Die Prozentsätze sind innerhalb von B vergleichbar. Die 24.576 Geschichten entsprechen 16 Starts mit jeweils 128 Signalpaaren in sechs Welten. Dieselbe Schalterentscheidung zählt in allen sechs Welten, es sind keine 24.576 unabhängigen Messungen.

| Unterricht | Vollständig | Anteil | Falsch | Ausgespartes Fach |
|---|---:|---:|---:|---:|
| Unverändert | 23.256 | 94,63 % | 1.320 | 3.945 |
| Zufällige Übung | 23.496 | 95,61 % | 1.080 | 3.928 |
| Gezielte Rückfragen | 23.634 | 96,17 % | 942 | 3.903 |

Die gezielte Wahl gewinnt zwölf Starts gegen den unveränderten Stand und zehn gegen Zufall bei zwei Gleichständen. Die 138 zusätzlichen vollständigen Antworten gegenüber Zufall entsprechen 23 zusätzlichen richtigen Schalterentscheidungen über 4.096 Signale. Gegenüber dem Ausgang sinkt das ausgesparte Fach um 42 von 4.096 oder 1,03 Prozentpunkte. Gegen Zufall sind es 25 Treffer weniger. Die Zweipunktegrenze hält. Es bleibt ein Zielkonflikt. Ein langfristiger Vorteil oder eine allgemeine Überlegenheit der Fragewahl folgt daraus nicht.

## Reproduktion

Python 3.12 mit Standardbibliothek im Projektstamm. Beide Berichte wurden lokal auf frischen Ständen zweimal bytegleich erzeugt. Die [14 neuen Tests](../tests/test_preschool11.py) umfassen auch fremde Welten, nicht auflösbare Namen, ungültige Signale, fehlende Belege und beschädigte Journale. Ein [Workflow](../.github/workflows/preschool11.yml) wiederholt beide Messungen. Der [erste GitHub-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50797371619) bestätigt beide Berichte bytegleich.

```bash
export PYTHONPATH=src
python -m unittest discover -s tests -p 'test_*11.py'
out=$(mktemp -d)
for name in preschool11 questions11
do
  python "scripts/trial_$name.py" > "$out/$name.json" || exit 1
  cmp "$out/$name.json" "docs/evidence/pt11/$name.json" || exit 1
done
```

Optional hält `python scripts/trial_preschool11.py --journal-dir "$out/journals"` die Netzjournale in einem leeren Verzeichnis. Die Wortbelege stehen im Bericht. Die [Prüfung](../tests/test_preschool11.py) liest die gemessenen Übergänge, in A bei „taught“ relativ zum Eingang, sonst relativ zu „taught“, bei neuen Aufgaben relativ zu „fresh“ und beim ausgesparten Fach relativ zum Eingang.

**Nächster Versuch.** Mit denselben Kosten einen eingefrorenen oder langsamer lernenden Kern gegen die heutige Fragewahl prüfen. Bei unsicherem Schalter nur die von beiden möglichen Stellungen getragenen Antworten geben. Abdeckung und Fehlantworten getrennt bewerten. Neue Aufgaben mit mehreren bedingten Ereignissen und wechselnder Frageperson verwenden. Die heutigen Aufgaben werden zu Regressionstests.
