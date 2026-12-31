# PT11JM · Wann lohnen sich zusätzliche Paaraufgaben?

[Vorabplan](PT11JM_PLAN.md) · [Lernregel](../src/vibeweights/specialists11jm.py) · [Ablauf](../scripts/specialists11jm.py) · [Tests](../tests/test_specialists11jm.py) · [Auswertung](evidence/pt11/transfer11ji/report_jm.py) · [Nachrechnung](evidence/pt11/transfer11ji/verify_jm.py) · [GitHub-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52989683084)

**Die gelernten Paare aus JG bestehen die Hauptprüfung auf Fashion-MNIST und scheitern auf KMNIST.** Mit zwei Gebern gewinnen sie gegen feste Paare 98 und 25 Treffer. Auf KMNIST liegen gelernte Dreier sieben Treffer und allgemeine Zeilen neun Treffer vorn. Die nach 60 eigenen Anwendungen gelernte Zurückhaltung bewahrt einige richtige Entscheidungen, verzichtet aber auf noch mehr mögliche Korrekturen. Keine Freigabe für die aktive Population.

## JM.1–6 · Was der Empfänger beobachten darf

[UCI](evidence/pt11/transfer11ji/jm.json) dient zur Entwicklung. Die Schulen 27700–27707 wiederholen 697 bekannte Bilder. [Fashion-MNIST](evidence/pt11/transfer11ji/jm_fashion.json) mit 27708–27715 und [KMNIST](evidence/pt11/transfer11ji/jm_kmnist.json) mit 27716–27723 verwenden je 1.500 Bilder aus den Positionen 400 bis vor 550 pro Klasse nach der [gemeinsamen Bereinigung](../scripts/panels11ji.py). Die 12.000 Antworten je Bestand und Lage beruhen auf acht verschiedenen Unterrichtsmengen mit wiederholtem Prüffeld. Sie sind abhängig.

Wie in [JG](PT11JG_RESULTS.md) zwei getrennte Geber mit 24 Bildern pro Klasse. Ein verwandter dritter teilt je 18 mit dem ersten und hat sechs eigene. Alle Verfahren einer Schule nutzen dieselben Beispiele. Nach drei eigenen Bildern pro Klasse macht der Empfänger auf 200 Anwendungen je Schule insgesamt 338 Fehler auf UCI, 680 auf Fashion und 775 auf KMNIST. Nur diese frühen Antworten und ihre Rückmeldung bestimmen die Aufträge. Der Empfänger sieht keine Geberbilder oder Störungskennungen. Klassen, erlaubte Aufgaben, Ziele, Regel zur Budgetierung und Schätzverfahren sind vorgegeben.

## JM.7–12 · Welche Bestellungen helfen?

Jeweils Treffer nach erneuter Schätzung des lokalen Kopfes. Links zwei Geber, rechts zusätzlich der verwandte dritte. UCI hat 5.576 Anwendungen je Spalte. Die übrigen Bestände haben je 12.000. Die feste und die gelernte Sparvariante bezahlen dieselbe Zahl von Zeilen in jeder Schule.

| Verfahren | UCI | Fashion | KMNIST |
|---|---:|---:|---:|
| Lokal | 4.926 / 4.926 | 8.887 / 8.887 | 5.888 / 5.888 |
| Gelernte Paare aus JG | 4.985 / 4.982 | 8.991 / 8.990 | 6.048 / 6.043 |
| Feste Paare | 4.992 / 4.992 | 8.893 / 8.899 | 6.023 / 6.020 |
| Gelernte Dreier | 4.962 / 4.958 | 8.944 / 8.938 | 6.055 / 6.059 |
| Feste Dreier | 4.994 / 4.997 | 8.596 / 8.575 | 5.892 / 5.888 |
| Allgemeine Zeilen | 4.965 / 4.965 | 8.918 / 8.936 | 6.057 / 6.051 |
| Zehn verschiedene Fehlerpaare | 4.997 / 4.993 | 9.000 / 8.987 | 6.113 / 6.121 |
| Variable Zahl nach Fehlern | 4.967 / 4.965 | 8.938 / 8.932 | 6.091 / 6.100 |
| Gleich viele feste Paare | 4.940 / 4.940 | 8.884 / 8.890 | 6.000 / 6.003 |
| Alle 45 Paare | 5.088 / 5.085 | 9.083 / 9.085 | 6.406 / 6.389 |

Auf Fashion gewinnt der Hauptkandidat in beiden Geberlagen gegen jede vorab gesetzte Hauptkontrolle mindestens sechs der acht Schulen. Auf KMNIST steht es gegen gelernte Dreier bei zwei Gebern vier zu vier, mit verwandtem Geber zwei Siege bei vier Niederlagen. Die gemeinsame Bestätigung verfehlt damit das Ziel. Die 45er-Bank und die neuen Varianten waren getrennte Kontrollversuche.

**Gespiegelte Aufgaben belegen Plätze.** Bei zwei Gebern beschreiben die 80 Bestellungen des Hauptkandidaten über alle acht Schulen pro Geber auf Fashion nur 56 verschiedene ungerichtete Beziehungen, auf KMNIST 59. Die zehn häufigsten verschiedenen Paare erzielen bei gleichen Kosten auf Fashion neun Treffer mehr und gewinnen sechs Schulen. Auf KMNIST gewinnen sie 65 Antworten und sieben Schulen. Mit verwandtem Geber dreht sich der Fashion-Vorteil in drei Treffer Rückstand. Die Ersetzung gespiegelter Aufgaben und die Rangfolge ändern sich gemeinsam.

**Weniger Versand hat einen Preis.** Die variable Bestellung reicht bis zur halben früheren Fehlermenge, höchstens zehn Paare pro Schule. Auf Fashion reichen vier bis sechs, auf KMNIST sieben bis zehn. Sie decken 357 von 680 bzw. 404 von 775 frühen Fehlern ab. Über acht Schulen mit zwei Gebern kosten Auftrag und Antwort zusammen 66.388 bzw. 115.616 Bytes gegenüber 128.320 bei zehn und 572.960 bei 45 Aufgaben. Gegen gleich teure feste Paare gewinnt die variable Zahl 54 bzw. 91 Treffer, gegen zehn verschiedene fehlen 62 bzw. 22. Auch auf UCI kosten die 40 statt 80 Zeilen je Geber 30 Treffer gegen die zehn verschiedenen Paare.

Pro trainierter Zeile 48 Bildverwendungen je Geber. Die zehn externen Paarzeilen kosten pro Eingang 70 Bytes für die Anfrage und 7.950 für die Antwort. Eine weitere Kopie kostet denselben Versand und keinen neuen Unterricht. Die Einsatzgröße je externem Kopf ist 7.920 Bytes lokal, 15.830 mit zehn und 43.515 mit 45 Zeilen. Der Aufwand für spätere Revisionen und der Python-Prozess kommen hinzu.

## JM.13–18 · Woran der Schutz scheitert

Der Empfänger handelt zunächst mit 230 eigenen Bildern und den bestellten Paaren. Der Hauptkandidat erreicht vor neuer Anpassung mit zwei Gebern 8.951 bzw. 5.977 Treffer auf den externen Prüffeldern. Auf den je 480 späteren Unterrichtsbildern gelingen 364 bzw. 314 richtige Antworten vor Rückmeldung. Für jedes ungerichtete Paar zählt ein geretteter Treffer positiv und ein zerstörter negativ. Bei Nullsaldo entscheidet der Gesamtsaldo der Bank, bei erneutem Gleichstand bleibt die lokale Wahl. Der lokale Kopf lernt anschließend aus 290 Bildern. Die Schätzung des Nutzens stammt damit aus einem früheren Zustand.

| Nach Revision mit zwei Gebern | Fashion ohne Schutz | Fashion mit Schutz | KMNIST ohne Schutz | KMNIST mit Schutz |
|---|---:|---:|---:|---:|
| Aktive Zeilen von 80 | 80 | 42 | 80 | 40 |
| Fehler außerhalb der zwei Spitzenplätze | 1.466 | 1.466 | 4.295 | 4.295 |
| Erreichbar ohne Zuständigkeit | 682 | 1.193 | 1.323 | 1.546 |
| Eingriff möglich, Fehler bleibt | 558 | 267 | 170 | 93 |
| Korrigiert | 407 | 187 | 324 | 178 |
| Richtige Antwort zerstört | 303 | 143 | 164 | 84 |
| Treffer | 8.991 | 8.931 | 6.048 | 5.982 |

Jeweils zwei Schulen verzichten ganz auf Spezialisten. Auf Fashion bewahrt der Schutz 160 richtige Antworten und gibt 220 Korrekturen auf. Auf KMNIST sind es 80 bewahrte Antworten bei 146 aufgegebenen Korrekturen. In beiden Prüfungen gewinnt keine Schule gegen den ungeschützten Hauptkandidaten, fünf verlieren und drei bleiben gleich. Mit drittem verwandtem Geber fehlen 34 bzw. 52 Treffer. Bei der variablen Bestellung liefert der Schutz auf Fashion mit zwei Gebern dieselben 8.912 Treffer wie die reine Gesamtsaldoregel, auf KMNIST 6.014 gegenüber 6.020. Kein stabiler Nutzen des zusätzlichen Filters.

Beim Einzelentzug des ersten von zwei Gebern erreicht der Hauptkandidat 8.919 bzw. 5.985, mit erneut gelerntem Schutz 8.901 bzw. 5.950. Bei zusätzlicher exakter Kopie stimmt der Zustand vor und nach Einzelentzug mit den beiden ursprünglichen Gebern überein. Gemeinsamer Kopienentzug entspricht dem Bestand mit dem zweiten Geber allein. Die Gleichheit der eingefrorenen Pakete und Rückmeldungsrouten wird vor der deterministischen Revision geprüft. Bei vollständigem Entzug bleibt der revidierte lokale Kopf. Für den Neuaufbau stehen die erhaltenen Angebote und eigenen Rückmeldungen weiterhin zur Verfügung.

## JM.19–22 · Nachbau und Grenzen

Die unabhängige Rechnung verwendet die separate JG-Referenz im Merkmalsraum. Sie baut Aufgabenwahl, Pakete, Kosten, Filter, Abstimmung und Berichte aus den Bildern neu auf. Pro Schule startet ein isolierter Prozess mit Einsatzmodul und unbeschrifteten Eingaben. Identische Pakete innerhalb derselben Schule teilen einen Aufruf. Insgesamt 461 unterschiedliche Einsätze auf UCI, 474 auf Fashion, 455 auf KMNIST. Die Gegenproben verändern Bestellung, Versandkosten, Routen, Kennung eines entzogenen Kopfs, Verlusttyp und vollständigen Rückfall.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=docs/evidence/pt11/transfer11ji
python -B -W error -m unittest test_specialists11jm test_experts11jg
python -B -O -W error -m unittest test_specialists11jm test_experts11jg
python -B -W error scripts/specialists11jm.py > /tmp/jm.json
cmp /tmp/jm.json "$p/jm.json"
python -B -I -W error "$p/verify_jm.py"
python -B -I -S -W error "$p/report_jm.py"
for source in fashion kmnist
do
  python -B -W error scripts/specialists11jm.py "$source" > "/tmp/jm_$source.json"
  cmp "/tmp/jm_$source.json" "$p/jm_$source.json"
  python -B -I -W error "$p/verify_jm.py" "/tmp/jm_$source.json" "$source"
done
```

Die letzten drei Befehle in der Schleife erfordern die jeweiligen vier gebundenen Originaldateien im Verzeichnis des Bestands. Linux, Python 3.12.16 und NumPy 2.3.5 lokal. 13 neue Tests und elf benachbarte in 1,220 s, optimiert ebenfalls in 1,220 s ohne Auslassungen oder Warnungen. UCI nach der Korrektur in 6,040 s, mit Optimierung und Hashstart 7 in 4,463 s identische 243.679 Bytes wie im ersten Lauf. Nachrechnung 4,258 s. Externe Eingänge und Gegenrechnung auf GitHub, lokale Summen einschließlich Optimierung identisch.

**Gegenprobe und Korrektur.** Eine unabhängige Prüfung konnte dem internen Konstruktor von Trial eine erfundene Stimme für 2 gegen 3 übergeben, obwohl nur 0 gegen 1 bestellt war. Die Messung selbst berechnete den Verlauf bereits aus dem Paket. Der Regressionstest schlug vor der Korrektur fehl. Jetzt erzeugt auch der Konstruktor die Route zwingend aus Gewichten und unbeschrifteten Eingaben. Die zuvor mögliche Übergabe einer beliebigen Route scheitert.

**Nächster Versuch.** Unter derselben Zeilengrenze zuerst die Rangwahl über verschiedene Paare unabhängig bestätigen. Getrennt prüfen, ob der entscheidende Nutzen aus dem Vermeiden gespiegelter Aufgaben oder der globalen Fehlerreihenfolge stammt. Für eine Schutzentscheidung mehr Rückmeldungen aus zeitlich getrennten Abschnitten einplanen und den Verlust durch die Begrenzung auf zwei lokale Spitzenplätze prüfen. Keine Aussagen zu offener Sprache oder unbeobachteten Klassen.
