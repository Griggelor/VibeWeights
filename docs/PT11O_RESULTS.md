# PT11O · Wie ein Zwischenwert eine spätere Entscheidung verändert

22. Dezember 2026 · [Vorabplan](PT11O_PLAN.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Journal](DEVELOPMENT_LOG.md) · [PT11N](PT11N_RESULTS.md)

**Der wichtigste Befund ist der Wechsel von 0 auf 986 gelöste Ursachenpaare unter 1.024.** Nach 192 Einzelereignissen beherrschte die private Programmsuche die lokale Änderung vielfach schon. Erst nach Unterricht an einfachen Ketten wählte sie eine Weitergabe, die auch bei Rückkopplungen funktionierte. Die direkte Ausgabe der neuronalen Köpfe löste am Ende 51 Paare.

Der ursprüngliche Unterricht ließ drei Speicherregeln gleichauf. Unsere Reihenfolge bevorzugte eine davon. In drei gezielt unterschiedlich konstruierten Welten genügten zwei ausgewählte Rückfragen in 94 von 96 Fällen zur eindeutigen richtigen Wahl. Ein zweiter Zusatzversuch zeigt, wie archivierte Programme bei der Rückkehr in frühere Fächer helfen können. Die private Fortsetzung hatte dort deutlich an Leistung verloren.

## 1 · Aufbau und Grenzen

[Aufgaben](../scripts/tasks11o.py) · [Herkunft](../scripts/lineage11o.py) · [Private Fortsetzung](../src/vibeweights/continuation11o.py) · [Hauptlauf](../scripts/trial_transfer11o.py) · [Messdaten](evidence/pt11/transfer11o.json)

Die 16 Active-Endstände von PT11N einschließlich Wortbelegen, Köpfen und privatem Regelarchiv wurden anhand der Quittungen rekonstruiert. Die Kurse 1801–1816 und 1821–1836 führen jeweils dieselben 16 Eltern in getrennten Kopien fort. Pro Kurs gibt es 384 neue Aufgaben mit zwei Antworten, insgesamt 12.288 Darbietungen. Die zweite Reihe wiederholt den Versuch mit anderen Aufgaben und denselben Eltern. Entsprechend sind die 32 Kurse keine 32 unabhängig vortrainierten Populationen.

Jede Geschichte beginnt mit drei benannten Werten. Wenn eine Quelle eine Schwelle erreicht, verändert ein Tätigkeitswort das Ziel um eine Menge. Die Vorzeichen stammen aus dem PT11N-Wortschatz. Unterricht und Prüfung liefern als Sollwerte nur A, das Endurteil über das letzte Ziel, und B, das Zutreffen der ersten Bedingung. Der Zwischenwert selbst wird nicht unterrichtet.

| Abschnitt | Struktur | Umfang je Kurs |
|---|---|---:|
| Phasen 1 und 2 | A → B | je 96 |
| Phasen 3 und 4 | A → B → C | je 96 |
| Neue Anwendung | Einzelereignisse und einfache Ketten | je 64 |
| Neue Wechselwirkungen | A → B → A → C sowie A → B, A → B, B → C | je 64 |
| Neue Satzstellung | Dieselben Rückkopplungen mit umgestellten Angaben und vorangestelltem Ziel | 64 |
| Eingriffe | Nur das erste Verb wechselt seine Wirkung. Das Urteil muss kippen bzw. stabil bleiben | je 32 Paare |

Die Ausgangswerte liegen im Unterricht bei 4 bis 15, in der normalen Prüfung bei 24 bis 35, in Paaren bei 40 bis 51. Der Versuch enthält also auch einen Wechsel des Zahlenbereichs. Ein unabhängiger [Prüfer](../tests/oracle11o.py) berechnet die Antworten und kontrolliert Aufgabentrennung, Paarbedingungen und Satzumstellungen. Die Auswertung beginnt nach dem letzten Unterricht und den Widerrufen. Alle vier Stände werden auf denselben Aufgaben gemessen. Die vier Kombinationen von A und B sind ausgeglichen. In den Paaren ist die erste Bedingung immer erfüllt. Beide Endurteile eines Paares müssen stimmen.

### Was die Lernenden bilden und was vorgegeben bleibt

- [Open](../src/vibeweights/induction11o.py) prüft an den ersten 64 Einzelbeispielen die Richtung eines Vergleichs und erzeugt aus fünf Zahlen Ausdrücke mit Addition, Subtraktion und Multiplikation. Die Zielschwelle steht nur beim abschließenden Vergleich zur Verfügung. Die beiden Werte von B trennen zwei Suchen nach Wirkungen. Die lokale Regel bleibt anschließend für diesen Versuch fest. Die spätere Bewertung der Weitergabe läuft weiter.
- Der [Leser und die Speicherwahl](../src/vibeweights/routes11o.py) erhalten Namen, Satzgrenzen, Zahlenrollen, Ereignisreihenfolge und die Bedeutung des abschließenden Vergleichs. Der Leser kennt beide Satzformen. Die 28 angebotenen Kombinationen variieren Adresse, gelesene Argumente und gespeicherte Größe. Übernommen werden kann etwa ein Ergebnis, eine Änderung oder der Wahrheitswert einer Bedingung. Gleiche Unterrichtstreffer werden zuerst zugunsten der Variante ohne Speicher, danach in der dokumentierten Reihenfolge entschieden. Ein gemeinsamer Zugriff beider Argumente steht vor einseitigen Varianten.
- Bei **Cut** entfällt die Weitergabe desselben Programms. **Flat** begrenzt die lokale Suche auf eine Operation. **Position** ordnet die Zahlen nach ihrem Auftreten zu. Namen und Ereignisgrenzen bleiben erhalten. Die Gegenprobe entfernt damit nur einen Teil der grammatischen Hilfe.
- **Fixed** verwendet die Vergleichsrichtungen und Wirkungsterme aus PT11N mit einem vorgegebenen Speicher nach Namen. Bei unklarer numerischer Wirkung oder fehlender Bewährung kommt die neuronale Antwort zum Einsatz. Am Ende lieferte Fixed in 9.960 von 10.240 regulären Fällen die strukturierte Antwort. **Neural** verwendet direkt die fortgeführten neuronalen Köpfe mit Rohzahlen, Adressmerkmalen, Projektion und gegenseitiger Prognose.

Alle Wege haben Zugang zu denselben Unterrichtsantworten und nutzen diese unterschiedlich. Open ist ein privates symbolisches Verfahren neben den neuronalen Köpfen. Der Versuch belegt weder eine selbst erfundene Grammatik noch die Entstehung der Speicherarchitektur aus neuronalen Gewichten.

## 2 · Transfer und gezielter Entzug

| Verfahren | Rückkopplung / 2.048 | Doppelte Änderung / 2.048 | Umgestellt / 2.048 | Wechsel / 1.024 | Stabil / 1.024 |
|---|---:|---:|---:|---:|---:|
| Open | 2.038 | 2.041 | 2.038 | 986 | 1.018 |
| Neural | 607 | 589 | 592 | 51 | 478 |
| Fixed | 2.006 | 1.982 | 2.004 | 835 | 1.013 |
| Flat | 1.843 | 1.833 | 1.843 | 1 | 934 |
| Cut | 1.981 | 1.954 | 1.981 | 0 | 1.002 |
| Position | 2.038 | 2.041 | 494 | 986 | 1.018 |

Die ersten drei Spalten zählen gemeinsame Treffer von Endurteil und Teilgrund. Die Rohdaten führen pro Fach die Reihenfolge A, B, beide. Auf den beiden neuen Strukturen erreichte Open am Ende 4.088 korrekte Endurteile, 4.087 richtige Teilgründe und **4.079 gemeinsame Treffer unter 4.096**. Mit unterbrochener Weitergabe gelangen bereits 3.935 gemeinsame Treffer. Viele Aufgaben lassen sich also auch bei übersehener erster Wirkung lösen. Die gezielten Paare machen genau diese Lücke sichtbar.

| Open gegenüber | Saldo Gruppe 1 | Startsiege / 16 | Saldo Gruppe 2 | Startsiege / 16 |
|---|---:|---:|---:|---:|
| Neural | +1.467 | 16 | +1.416 | 16 |
| Fixed | +30 | 15 | +61 | 13 |
| Flat | +220 | 16 | +183 | 16 |
| Cut | +68 | 16 | +76 | 16 |
| Position bei neuer Satzstellung | +766 | 16 | +778 | 16 |

Alle fünf Vergleiche erfüllen die vorher festgelegte Arbeitsregel von positivem Saldo und mindestens neun Startsiegen je Gruppe. Die erste Reihe erzielte 2.048 von 2.048 gemeinsamen Treffern, die zweite 2.031. Diese Übereinstimmung betrifft eng definierte Aufgaben.

| Stand | Einzelereignis / 2.048 | Kette / 2.048 | Neue Strukturen / 4.096 | Wechsel / 1.024 | Stabil / 1.024 |
|---|---:|---:|---:|---:|---:|
| 96 | 2.039 | 1.987 | 3.935 | 0 | 1.002 |
| 192 | 2.039 | 1.987 | 3.935 | 0 | 1.002 |
| 288 | 2.039 | 2.036 | 4.074 | 954 | 1.018 |
| 384 | 2.039 | 2.037 | 4.079 | 986 | 1.018 |

**Entstehung des Zwischenwerts.** 30 Kurse fanden sowohl den Vergleich mit eingeschlossener Gleichheit als auch die passende Änderung aus bisherigem Zielwert plus Vorzeichen mal Menge. Kurs 1821 ersetzte die Menge durch eine doppelte Anwendung des Vorzeichens. Kurs 1834 wählte einen strikten Vergleich. Beides passte zu den frühen Beispielen und kostete später Treffer.

Alle 32 Endprogramme enthielten einen zusammengesetzten Vorgänger. Bei 30 war dieser auf den ersten Beispielen mit zutreffender Bedingung allein schlechter als der alte Zielwert. Sein Output wurde in jeder Anwendung des ausgewählten Programms für die Gegenprobe auf null gesetzt. Der gemeinsame Gesamtwert fiel von 4.079 auf 3.651. In 435 Fällen änderte sich die Antwort, netto gingen 428 Treffer verloren. Der Entzug schadete in allen 32 Kursen. Die ursprünglichen Antworten waren nach Entfernung des Eingriffs exakt wiederherstellbar. Das beschreibt die Abhängigkeit des gefundenen Programms von einem Teil. Andere Programme könnten dieselbe Funktion erfüllen.

## 3 · Wie viel hat die Reihenfolge unserer Vorschläge entschieden?

[Zusatzplan](PT11O_PROBES.md) · [Fragewahl](../src/vibeweights/questions11o.py) · [Versuch](../scripts/trial_probes11o.py) · [Daten](evidence/pt11/probes11o.json)

Nach dem ersten Abschnitt mit Ketten wählten 31 Kurse, am Ende alle 32 dieselbe Speicherregel. Drei Regeln hatten in jedem Kurs denselben höchsten Unterrichtswert. Die vom Host zuerst platzierte Regel 3 erzielte 4.079 gemeinsame Treffer, Regel 10 mit Weitergabe des letzten Ergebnisses nur an die nächste Quelle 4.016 und Regel 12 mit Aktualisierung allein beim Lesen der Quelle 4.029. Die Unterrichtsdaten allein bestimmen hier keinen eindeutigen Sieger.

Für die Gegenprobe entspricht jede der drei Regeln einer eigenen Welt. Wir verifizierten zunächst, dass alle drei Welten jedes bisherige Unterrichtsbeispiel identisch beantworten. Dann standen je Kurs und Welt 64 unbeantwortete Zweischrittfragen zur Wahl. Active fragt zweimal dort, wo die noch führenden Regeln am stärksten uneins sind. Random wählt zweimal zufällig. Nur die beiden gekauften Antworten dürfen den Rang innerhalb der drei führenden Regeln verändern. Die Prüfung umfasst 128 neue Viererschritte je Kurs und Welt. Unter 4.096 unterschiedlichen Folgen liefern 863 je nach Welt unterschiedliche Urteile.

| Verfahren | Beide richtig / 12.288 | Davon weltabhängig / 2.589 | Eindeutig richtige Regel / 96 | Abgerufene Antworten |
|---|---:|---:|---:|---:|
| Vorherige Reihenfolge | 10.858 | 1.216 | 0 | 0 |
| Zwei zufällige Fragen | 11.138 | 1.496 | 13 | 192 |
| Zwei gezielte Fragen | 12.187 | 2.542 | 94 | 192 |

Active gewann gegen Zufall in 15 von 16 Starts je Gruppe mit +563 und +486 Treffern. Gegen die bisherige Reihenfolge waren es jeweils 16 Siege mit +714 und +615. Die Zahl der internen Prognosen zur Auswahl und Bewertung betrug 27.072 gegenüber 576 bei Zufall. Die konstruierten Welten und angebotenen Fragen sind ausdrücklich auf diesen Gleichstand zugeschnitten. Die Methode erfindet die Fragen noch nicht selbst.

## 4 · Weltbildkern, private Verluste und Rückkehr

Die geschützte Basis, die Projektion und die früheren Kursstände bleiben isoliert. An 128 Prüfpunkten bestätigten alle 131.072 Vergleiche die 16.384 ursprünglichen Entscheidungen. Der Host benötigt seine separat vertrauten Quittungen. Die Lernenden speichern eine Kursbindung und die Abfolge der bestätigten Beispiele als Prüfsummen. Eine Wiederholung benötigt zusätzlich die Quelle des Unterrichts.

Alle 128 Neustarts und alle 128 Widerrufe der zweiten Antwort einer Phase stimmten mit einem Neuaufbau ohne diese Antwort überein. Nach jeder Phase waren alle zwölf Wortwirkungen vorhanden, 1.536 von 1.536 Kontrollen. Je 128 unbekannte und widersprüchliche Wortbelege lösten eine Sperre aus. Die Aufhebung des Widerspruchs stellte den ursprünglichen Stand wieder her. Diese Enthaltung ist programmiert.

Die vier früheren PT11N-Fächer zeigen den Unterschied zwischen unverändertem Altpfad und den weitertrainierten privaten Köpfen. Die Zahlen summieren beide Gruppen mit denselben früheren Prüfungen. Die letzten zwei Spalten zeigen die separat neu aufgebauten Varianten nach einem einzelnen Widerruf in der jeweiligen Phase.

| Stand | Privat kombiniert / 8.192 | Rein neuronal | Kombiniert nach Entzug | Neuronal nach Entzug |
|---|---:|---:|---:|---:|
| Eintritt | 3.808 | 2.904 | – | – |
| 96 | 3.422 | 2.765 | 3.510 | 2.774 |
| 192 | 2.867 | 2.854 | 2.864 | 2.854 |
| 288 | 2.720 | 2.722 | 2.737 | 2.727 |
| 384 | 2.626 | 2.661 | 2.629 | 2.656 |

Die private Kombination verlor gegenüber dem Eintritt 2.405 frühere Treffer und gewann 1.223 neue. In der Kreuzprobe mit neuen neuronalen Gewichten und alter Suche blieben 3.730 Treffer. Alte Gewichte mit neuer Suche erreichten 2.611. Das legt nahe, dass vor allem die Auswahl der archivierten Programme den Verlust erklärt. Die Komponenten können wechselwirken.

### Reparatur in einer privaten Kopie

[Vorabplan zur Rückkehr](PT11O_RETURN.md) · [Wiederwahl](../src/vibeweights/recall11o.py) · [Versuch](../scripts/trial_return11o.py) · [Daten](evidence/pt11/return11o.json)

Der Host kündigt die Rückkehr an. Jeder Kopf bewertet die Kandidaten an 32 bekannten regulären Beispielen, acht pro Fach. Die Variante mit kleiner Auswahl berücksichtigt den aktuellen und den früheren Vorschlag sowie die neuronale Ausgabe. Die offene Wahl darf alle gespeicherten Programme einschließlich später hinzugekommener heranziehen. Es gibt keine neuen Lehrerantworten, Löschungen oder Gewichtsänderungen.

| Auswahl mit den aktuellen neuronalen Gewichten | Frühere Prüfung / 8.192 | Frische Prüfung / 8.192 |
|---|---:|---:|
| Aktuelle Wahl | 2.626 | 2.622 |
| Auswahl bei Eintritt | 3.730 | 3.704 |
| Kleine Auswahl | 3.814 | 3.708 |
| Gesamtes Archiv | 4.216 | 4.224 |

Die offene Wahl gewann auf frischen Fällen gegen die aktuelle in jeweils 16 Starts (+808, +794), gegen die frühere in jeweils zwölf (+259, +261) und gegen die kleine Auswahl in elf und zehn (+273, +243). Bei 63 von 64 Köpfen änderte sich die Wahl gegenüber dem laufenden Stand. Drei wählten ein erst in PT11O entstandenes Programm. Der Vergleich kostet 96.256 einzelne Bewertungen gegenüber 5.312 für die kleine Auswahl. Der Code berechnet die Prognosen dafür gemeinsam. Das ist kein gemessener Laufzeitfaktor. Die Auswahl wurde nicht dauerhaft übernommen. Die Erkennung des richtigen Zeitpunkts bleibt offen.

## 5 · Aufwand, Skalierung und Reproduktion

[Zeit und Speicher](evidence/pt11/timing11o.json) auf dem Linux-Rechner mit Python 3.12.16. Der höchste gemessene Prozesswert lag bei 34.660 KiB. Der Median des vollständigen Endstands betrug 503.569,5 Bytes. Vier Neustarts kosteten im Median zusammen 0,433 Sekunden. Die nachfolgenden Zeiten messen die Teile des Lernens ohne Materialerzeugung, Prüfungen und Widerrufe. Die Größen einzelner Komponenten enthalten unterschiedliche Serialisierungsanteile.

| Komponente | Sucharbeit über 32 Kurse | Median je Kurs in s | Median der Bytes im Endstand |
|---|---|---:|---:|
| Open | 37.120 Zahlenkandidaten plus 1.280 Vergleiche für B | 0,052 | 47.286 |
| Flat | 1.920 Zahlenkandidaten plus 1.280 Vergleiche für B | 0,028 | 2.723 |
| Fixed | 157.734 Konsistenzprüfungen der Wirkungsterme | 0,003 | 6.029,5 |
| Private Köpfe samt PT11N-Suche | 36.864 zusätzliche Kandidaten | 0,685 | 417.632,5 |

Open und Flat prüfen zusätzlich jeweils 28 Speicherwege an 192 Ketten pro Kurs. Die ersten 128 Einzelereignisse nach der Ausdruckssuche liefern je eine gemeinsame Bewertung für alle Speicherwege. Größen und Arten der Suche unterscheiden sich. Die lokale Suche kann einen Ausdruck wiederholt mit einem Rohwert verbinden. Nach der zweiten Generation sind die Breite der nächsten Auswahl und eine Stoppregel bei ausbleibender Verbesserung Heuristiken. Das Archiv bleibt erhalten. Der Versuch bietet keine beliebigen Verbindungen zwischen zwei komplexen Teilbäumen.

**Entscheidung zur Dauer.** Der Vorteil gegenüber Neural und Cut ist wiederholbar. Von 288 auf 384 Einheiten kamen auf den neuen Strukturen nur fünf gemeinsame Treffer hinzu, bei den gezielten Wechselpaaren noch 32. Die verbliebenen Gleichstände verlangen andere Beobachtungen. Vorrang haben gezielte Fragen und der Erhalt früherer Fähigkeiten. Auf dem physischen Windows-Gerät mit Strix Halo liegt für PT11O noch keine Ressourcenmessung vor. Die vollständigen Läufe mit 5.000 und 20.000 Einheiten bleiben an Nutzen und Zielmessung gebunden. Es gibt keine dauerhafte Grenze für die Entwicklung der Population.

### Nachrechnen aus dem Repository

Der [Workflow](../.github/workflows/pt11o.yml) baut die Eltern neu auf. [GitHub Actions](https://github.com/Griggelor/VibeWeights/actions/runs/50931434418) bestätigte alle 424 PT11-Tests und reproduzierte die drei Ergebnisdateien bytegleich. Die [zweite Auswertung](../tests/replay11o.py) liest die gespeicherten Programme, rekonstruiert Speicherzugriffe durch Rückwärtssuche und prüft die Summen aus 40.960 regulären Open-Fällen, die Paarwerte, Entzüge und Quittungen. Aufgabengenerator und Elternquellen sind gemeinsam. Zeiten sind vom Bytevergleich ausgenommen.

```bash
set -eu
export PYTHONPATH=src
work=$(mktemp -d)
data=docs/evidence/pt11
python -m unittest discover -s tests -p 'test_*11*.py'
python tests/oracle11o.py --full
python scripts/lineage11n.py "$work/m" --workers 2
python scripts/lineage11o.py "$work/n" --parents "$work/m" --workers 2
python scripts/trial_transfer11o.py --parents "$work/m" --records "$work/n" --archive "$work/o" --timing "$work/timing.json" --workers 2 > "$work/transfer11o.json"
python tests/replay11o.py "$work/o"
for trial in probes return
do
  python "scripts/trial_${trial}11o.py" "$work/o" --parents "$work/m" --records "$work/n" --workers 2 > "$work/${trial}11o.json"
done
for trial in transfer probes return
do
  cmp "$work/${trial}11o.json" "$data/${trial}11o.json"
done
```

[PT11P](ACTIVE_ROADMAP.md) soll die Abhängigkeit von angebotenen Fragen und dem angekündigten Fachwechsel untersuchen. Es gibt keine automatische Versetzung, Änderung des geschützten Kerns oder Freigabe.
