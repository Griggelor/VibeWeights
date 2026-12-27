# PT11CG · Zwei gelernte Operationen in einem neuen Empfänger

**Der Empfänger übernimmt den Rechenschritt ohne Regelunterricht.** 20 Empfänger bewahrten zusammen 1.280 von 1.280 eigenen Fakten und lösten nach Neustart alle 61.440 neuen Routen Schritt für Schritt. Eine Tabelle mit acht Einträgen löste dieselben Aufgaben bei deutlich geringerem Speicher- und Rechenaufwand.

[Vorabplan ab 345bdb5](PT11CG_PLAN.md) · [Daten und Beispielkern](evidence/pt11/core11cg/core.json) · [Inferenz](../src/vibeweights/core11cg.py) · [Versuch und Export](../scripts/core11cg.py) · [Tests](../tests/test_core11cg.py) · [Quelle PT11CB](PT11CB_RESULTS.md)

## Was der Empfänger lernt und was er übernimmt

1. Aus 64 eigenen Kennungen lernt ein neues Netz mit 24 verborgenen Einheiten in 160 Adam-Schritten die Startsektoren von 32 Fahrzeugen und die Stellungen von 32 Schaltern. Der zweite Bereich nutzt die ersten beiden Ausgänge. Diese Fakten enthalten keine Übergänge.
2. Die ursprünglichen CB-Gewichte lagen als Prüfsummen vor. Der Versuch wiederholt Gründertraining und beide Zweige mit dem [ursprünglichen Code](../scripts/chain11cb.py). Alle 20 kombinierten Modelle stimmten bytegenau mit den [hinterlegten SHA-256-Werten](evidence/pt11/chain11cb/chain.json) überein. Der einmalige Nachbau kostet je Quelle 1.680 Adam-Schritte. Der gespeicherte Beispielkern überspringt ihn.
3. Der Export verwirft alle 48 Objektzeilen. Aus dem Eingangsgewicht bleiben sechs Zeilen für Zustand und Operation. Die verborgenen 64 Einheiten, Ausgabegewichte und Bias bleiben erhalten. Die Empfängerzustände 0 bis 3 entsprechen den CB-Positionen 2, 0, 3, 1. Die Befehle entsprechen 1, 0. Die vorgegebene Zuordnung ist durch Umordnen der Eingangszeilen, Ausgabespalten und des Ausgabebias in die Gewichte eingearbeitet.
4. Eine neue Datei enthält beide Parameterblöcke. Der isolierte Python-Prozess erhält in einem frischen Verzeichnis nur diese Datei und den Inferenzcode, dazu Quellprüfsumme, Fahrzeug- und Schalterkennungen. Er liest die Fakten aus seinen Gewichten und reicht jede vorhergesagte Position an den nächsten Schritt weiter. Der Elternprozess prüft den vollständigen Verlauf gegen eine getrennte Sollrechnung. Vor dem Neustart wurde der Faktenblock aus der kombinierten Datei herausgelöst und bytegenau mit dem Ausgangsstand verglichen. Das Feld `rollback` enthält dessen SHA-256. Der Neustart prüft die Faktenantworten der kombinierten Datei. Ein aktivierter Rückbau nach Neustart oder späteren Revisionen wurde nicht erprobt.
5. Die beiden Operationen drehen die Position um eins oder tauschen 0 und 1. Alle acht möglichen Übergänge waren CB bekannt. Die beiden Folgeänderungen in CB beschränken sich auf später verworfene Objektzeilen. Der übernommene Rechenschritt stammt damit aus dem Gründertraining. Die Wahl der Schalter, Aufrufreihenfolge, Zustandsrückführung und Zahl der Schritte gibt die Aufgabe vor. Das Zusammenspiel der zwei Faktenbereiche ist synthetisch. Der Versuchsaufbau trennt die Parameterblöcke konstruktiv. Er belegt weder Wissensfreiheit der gemeinsamen inneren Gewichte noch freie Planung, allgemeine Logik oder einen Transfer aus Qwen.

## Befunde

Je Reihe zehn unabhängige Starts mit je 32 neuen gemischten Befehlsfolgen pro Länge (34, 55 und 89) für jedes Fahrzeug. Pro Reihe 30.720 Aufgaben. Alle 32 Fahrzeuge fahren innerhalb einer Welt dieselben 32 Strecken je Länge. Wegen der vier Startzustände sind das je Welt und Länge nur 4 × 32 verschiedene Kombinationen aus Zustand und Befehlsfolge. Die Abfragen teilen sich Fakten und Übergänge. Jede Tabellenzelle zeigt Treffer für die Reihen ab 32800 und 82800.

| Verfahren | Vollständiger Verlauf | Endposition |
|---|---:|---:|
| Übernahme nach Neustart | 30.720 / 30.720 | 30.720 / 30.720 |
| Ohne Kern, Position bleibt stehen | 0 / 0 | 7.896 / 7.544 |
| Vertauschte Befehlsgewichte | 0 / 0 | 7.720 / 7.560 |
| Unbeschnittene Quelle mit expliziter Position | 30.720 / 30.720 | 30.720 / 30.720 |
| Tabelle aus acht Quellantworten | 30.720 / 30.720 | 30.720 / 30.720 |
| Lokal aus acht Quellantworten neu gelernt | 30.720 / 30.720 | 30.720 / 30.720 |
| Fahrzeugausgabe auf 0 gesetzt | 7.680 / 7.680 | 7.680 / 7.680 |
| Schalterausgabe auf 0 gesetzt | 0 / 0 | 7.808 / 7.616 |

Alle acht Einzelübergänge entsprachen bei jeder Übernahme der Quelle und den Sollwerten. Jede Länge erreichte beide vorab festgelegten Leistungsgrenzen. Die beiden Kanalabschaltungen zeigen, dass der Ablauf beide Arten lokaler Information braucht. Die Tabelle und das lokale Netz bekommen dieselben acht Antworten der unbeschnittenen Quelle. Beide brauchen dazu Zugriff auf deren Verhalten. Die Übernahme benötigt stattdessen kompatible Gewichte und eine bekannte Schnittstelle. Für diese kleine vollständige Übergangsmenge empfiehlt sich bei rein praktischer Nutzung die Tabelle.

## Aufwand

Das CB-Modell enthält 30.240 Byte Gewichte. Der Export enthält 5.664 Byte FP64-Werte und 68 Byte für Kennung mit Formatversion, Quellhash und Prüfsumme. Der Empfänger enthält 13.280 Byte eigene Gewichte und misst insgesamt 19.012 Byte. Die acht INT8-Werte der Tabelle benötigen 8 Byte zuzüglich derselben privaten Fakten und ohne Dateihülle. Beim Nachbau ist die Quellprüfsumme historisch vorgegeben. Der Kernhash wird unmittelbar nach Extraktion berechnet und für die Übernahme verwendet. Beim gespeicherten Beispiel ist auch der Kernhash vorgegeben. Die Prüfsummen erkennen Beschädigungen, eine Signatur oder Vertrauensprüfung bieten sie nicht.

Median der Prozess-CPU über 20 Starts in Millisekunden. Für die Inferenz zählen die drei Längen zusammen, jeweils 182.272 Schritte pro Start. Prozessstart, Faktendekodierung und JSON-Übertragung liegen außerhalb der Inferenzzeit. Die acht zur Aufsicht für Tabelle und lokales Netz benötigten Quellantworten wurden vor deren Zeitmessung erzeugt.

| Vorgang | Median | Minimum–Maximum |
|---|---:|---:|
| CB rekonstruieren | 265,13 | 219,86–400,48 |
| Eigene Fakten lernen | 20,59 | 14,23–43,63 |
| Kern extrahieren und Quelle prüfen | 0,101 | 0,097–0,248 |
| Gewichte zusammenführen | 0,077 | 0,070–0,471 |
| Lokal neu lernen, 160 Adam-Schritte | 17,53 | 11,17–30,18 |
| Tabelle anlegen | 0,007 | 0,006–0,009 |
| Inferenz mit Übernahme | 68,06 | 53,30–109,41 |
| Inferenz mit vollständiger Quelle | 126,61 | 100,83–199,01 |
| Inferenz mit lokalem Netz | 62,63 | 46,01–90,77 |
| Inferenz mit Tabelle | 1,92 | 1,47–9,13 |

## Gespeicherten Kern nutzen

Aus der Projektwurzel mit Python und NumPy. Ausgabeziele müssen neu sein. Die Beispieloption lädt den gespeicherten Kern aus der Evidenz, prüft dessen fest hinterlegte Prüfsumme, lernt nur die eigenen Fakten und prüft 1.024 Verläufe vor dem Export. Die anschließende Inferenz benötigt allein die Empfängerdatei, den Inferenzcode und NumPy. Die letzte Eingabe enthält zwei Fahrzeuge mit je drei Schalterkennungen. Unter `outputs` stehen CPU-Nanosekunden und die beiden Verläufe `[0,0,0]` und `[1,3,1]` in Empfängerkodierung. Die Labor-CLI gibt auch die 64 synthetischen Fakten aus.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=src:scripts
python -B scripts/core11cg.py --example --out tmp/cg
echo '[[[0,22],[[1,2,3],[3,2,1]]]]' | python -I src/vibeweights/core11cg.py tmp/cg/recipient.cg f49761d8b58f1cd21400c574d3e8eb65656fa2036d926879b0b4097f9f7b2fb4
```

## Historischen Stand nachbauen

```bash
unset OPENBLAS_CORETYPE NPY_DISABLE_CPU_FEATURES
python -B scripts/core11cg.py --export 32800 --out tmp/cg-rebuilt
python -B scripts/core11cg.py --out tmp/cg-report.json
python -B -m unittest discover -s tests -p test_core11cg.py -v
OPENBLAS_CORETYPE=Haswell python -B -m unittest discover -s tests -p test_core11cg.py -v
```

Hauptlauf unter Python 3.12.16, NumPy 2.3.5, OpenBLAS 0.3.30 mit SkylakeX, 21,66 s. Die acht Tests bestanden nativ und mit erzwungenem Haswell-Pfad in 0,972 und 0,778 s ohne Auslassungen. Der historische Nachbau des Seeds 32800 unter Haswell erzeugte abweichende Bytes. Der Export aus einem solchen Nachbau scheitert absichtlich an der Quellenprüfung. Der gespeicherte Kern blieb beim Beispielaufruf bytegleich. Die lokal trainierten Faktengewichte unterschieden sich dabei auf Byteebene, die geprüften Antworten stimmten überein.

Die unabhängige Gegenprüfung deckte eine Lücke in der Auswertung auf. Unmögliche Trefferzahlen und ein leerer Faktenhash wurden akzeptiert. Nach Ergänzung der Bereichs-, Vollständigkeits- und Formatprüfungen ergab die erneute Auswertung der unveränderten Messdaten identische Ergebnisse. Eine Wiederholung von 82809 stimmte in allen Feldern außer Laufzeiten überein.
