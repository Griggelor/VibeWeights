# PT11KF · Geber mit mehr oder weniger Klassen

[Versuchsplan](PT11KF_PLAN.md) · [Lokaler Empfänger](../src/vibeweights/unequal11kf.py) · [Bedienung](../scripts/unequal11kf.py) · [Tests](../tests/test_unequal11kf.py) · [Messung](../scripts/banking11kf.py) · [Archiv](evidence/pt11/utility11jy/kf.json) · [Nachrechnung](evidence/pt11/utility11jy/verify_kf.py) · [Auswertung](evidence/pt11/utility11jy/report_kf.py)

**Die vorab festgelegte Regel verzichtet auch bei 16 passenden Geberzeilen vollständig.** Sie erreicht damit den örtlichen Stand von 281 Treffern bei 320 Anwendungen. Die einfache wechselseitige Paarung kommt mit teilweise passenden Angeboten auf 288, mit rein fremden auf 267. Die Hauptforderung eines Gewinns gegen lokal scheitert. Ein überzeugender Schutz vor inhaltlich nahen fremden Aufgaben bei gleichzeitigem Nutzen ist offen.

## KF.1–5 · Ein eigenes lokales Werkzeug

Ein KF-Empfänger lernt aus demselben UTF-8-JSONL wie [JV](PT11JV_RESULTS.md) und liest dessen reguläre Quellenpakete. Die Zahl der Klassen einer Quelle ist unabhängig von der Anzahl beim Empfänger. JV verlangt mindestens zwei Klassen pro Paket. Es gibt keine erzwungene vollständige Zuordnung. Für eine Anwendung genügt der fertige JO-Kopf mit JV-Klassentabelle. [KC](PT11KC_RESULTS.md) und dessen Testpaket bleiben unverändert.

Der Empfänger schätzt für jede eigene Klasse eine Regressionszeile aus allen Beobachtungen. Die getrennte Prüfung vergleicht jeden angebotenen Vektor mit allen eigenen Klassen, zunächst mit den Regressionszeilen und dann mit den normierten Klassensummen zweier disjunkter Unterrichtsgruppen. Nur eine in beiden Richtungen eindeutige Paarung in allen drei Vergleichen darf einfließen. Bei Gleichstand oder zu geringer Ähnlichkeit bleibt ein Platz offen. Die gelernte Schwelle stammt allein aus dem Eigenunterricht. Eine einzelne Beobachtung darf auf beiden Seiten als Konkurrenz dienen. Für diese Klasse wird nichts übernommen. Bei weniger als zwei Klassen mit jeweils mindestens zwei Beobachtungen wird überhaupt nichts übernommen.

**Kopien und Rücknahme.** Die anonyme Inhaltskennung von JV identifiziert ein vollständiges Paket unabhängig von der Reihenfolge. Eine Kopie des Eigenpakets oder einer vorhandenen Quelle wird abgewiesen. Überlappen unterschiedliche Pakete nur in einzelnen identischen Zeilen, wird jede gewählte Richtung höchstens einmal addiert. Eine bereits vorhandene eigene Richtung zählt kein zweites Mal. Die Reihenfolge der vollständigen Paketkennungen bestimmt bei mehreren identischen Beiträgen den angezeigten Geber. Bleibt nach dem Entzug eine andere Quelle derselben Zeile aktiv, kann sie die Zeile weiter beitragen. Erst der Entzug aller Träger entfernt dieselbe Richtung sicher. Ähnliche, aber unterschiedliche Inhalte können weiterhin verwandt sein.

## Lokaler Ablauf

Vorausgesetzt sind Python 3.12 mit NumPy 2.3.5 und ein lokales Dateisystem mit Hardlinks. Der Ordner enthält die lokalen Beispiele `own.jsonl`, zwei mit JV exportierte Quellen `small.jv` und `large.jv` sowie unbeschriftete `questions.jsonl`. Für den vollständig synthetischen Test ohne eigene Daten genügt der unten genannte Einzeltest.

```bash
set -eu
kf() { python -I -B -W error scripts/unequal11kf.py "$@"; }
kf train own.jsonl start
kf add start small.jv first --lab-partial
kf add first large.jv joint --lab-partial
kf status joint
kf compile joint deploy --lab-partial
python -I -B -W error scripts/transfer11jv.py predict deploy questions.jsonl
key=$(kf status first | python -I -c 'import json,sys; print(next(iter(json.load(sys.stdin)["links"])))')
kf drop joint "$key" remaining
kf compile remaining revised --lab-partial
```

Der Schalter `--lab-partial` bezeichnet die ausdrückliche Auswahl des Laborverfahrens. Für die spätere Diagnose bei der Neuschulung `kf train own.jsonl start --regression` verwenden. Der normale Aufruf belässt die vorab festgelegte Regel. Für die Vollzuordnung bei bestätigter Gleichheit der Klassen stehen JV und KC wie bisher zur Verfügung.

Die Ausgabe von `status` und `compile` enthält unter `links` je Paketkennung eine Liste in sortierter lokaler Klassenreihenfolge. Der Wert −1 bedeutet ausgelassen, sonst steht dort der nullbasierte Platz im kanonisch sortierten Paket. `copies` zählt ausgelassene, ansonsten ausgewählte exakte Zeilenkopien. `products` zählt die Skalarprodukte der Paarung ohne lokale Kalibrierung, Vorhersage und Unterricht. `calibration` bezeichnet die verwendete Regel und `cutoff` die ganzzahlige Grenze oder bei zu wenig Belegen den JSON-Wert `null`. Eine Revision enthält lokale Klassenbezeichnungen, zusammengefasste Gewichte und sämtliche noch vorhandenen Geberpakete. Nur vertrauenswürdige Pakete verwenden. Der Widerruf ändert keine alten Dateien. Namenlose Gewichte beweisen weder die Herkunft noch die Bedeutung der Klassen.

## KF.6–8 · Vergleich auf bekannten Aufgaben

Banking77 von PolyAI, fünf Anliegen in der vorab festgelegten Reihenfolge. Je Schule 40 eigene Beispiele mit sechs bis zehn pro Klasse. Zwei Geber mit zwei und neun Klassen sowie je acht bis zehn Beispielen pro Klasse. Ihre Unterrichtsfälle und die des Empfängers sind innerhalb jeder Lage und Schule disjunkt. Die vier Auslosungen 82000 bis 82003 verwenden wiederholt dieselben 80 bekannten JS-Testanfragen. Keine frische Bestätigung. Bei teilweiser Überlappung bietet die kleine Quelle eine und die große drei formal richtige Klassen pro Schule an. Die wahre Herkunft dient nur der Auswertung. Bei rein fremden Angeboten gibt es inhaltlich nahe Anliegen, unter anderem verschiedene Karten- und Wechselkursfragen.

Bei beiden Quellen kostet die einfache Paarung 55 Skalarprodukte je Schule, die dreifache Prüfung 165. Hinzu kommen bei fünf ausreichend belegten Klassen 25 lokale Vergleiche zur Kalibrierung. Die Kopfgröße bleibt bei 41.257 Bytes einschließlich Tabelle. Die Angebote umfassen 22.035 und 98.491 Bytes. Jede Schule bezahlt für beide Pakete unabhängig davon, wie viele Zeilen tatsächlich übernommen werden.

Die Spalten für Gewinn und Verlust beziehen sich auf die örtliche Entscheidung. Die vier Salden ziehen je neuem Fehler einen, zwei, vier oder fünf Punkte ab. Ein Gewinn zählt stets einen Punkt. A steht für die kleine Quelle, B für die große. Die letzte Regel kam nach dem ersten Befund hinzu.

| Angebot | Verfahren | Richtige / falsche Paarungen | Treffer | Gewinn | Verlust | 1× | 2× | 4× | 5× |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Teilweise passend | Vorabregel | 0 / 0 | 281 | 0 | 0 | 0 | 0 | 0 | 0 |
| Teilweise passend | Gegenseitiges Maximum | 16 / 9 | 288 | 18 | 11 | +7 | −4 | −26 | −37 |
| Teilweise passend | KF.9 | 14 / 5 | 280 | 10 | 11 | −1 | −12 | −34 | −45 |
| Rein fremd | Vorabregel | 0 / 0 | 281 | 0 | 0 | 0 | 0 | 0 | 0 |
| Rein fremd | Gegenseitiges Maximum | 0 / 20 | 267 | 9 | 23 | −14 | −37 | −83 | −106 |
| Rein fremd | KF.9 | 0 / 10 | 272 | 6 | 15 | −9 | −24 | −54 | −69 |

## KF.9 · Nachträgliche Diagnose

Die lokalen Klassensummen liefern Grenzen zwischen 0,588 und 0,640 nach Division durch 32.768². Zwei zusätzliche Regressionen aus getrennten Hälften des eigenen Unterrichts senken die Grenzen auf 0,239 bis 0,332. Dabei wird nur die Ähnlichkeit der Regressionszeilen an dieser Grenze gemessen. Die beiden Beleggruppen verlangen jeweils gegenseitig eindeutige positive Maxima. Zwei Bedingungen wurden gemeinsam geändert. Die Ergebnisse isolieren ihren jeweiligen Anteil nicht.

Bei teilweise passenden Quellen ändern sich die Trefferzahlen je Schule gegenüber lokal um +2, +2, −6 und +1. Mit A allein 276 Treffer, mit B allein 285. Bei vollständig fremden Angeboten bedeuten zehn falsche Paarungen neun Treffer weniger. Nach Entzug von A sind es 284 Treffer, nach Entzug von B 272. Auch ein zufälliger Gewinn durch eine falsche Paarung belegt keine richtige Zuordnung. Beide Hauptforderungen für die Diagnose sind verfehlt. Die einfache Regel ist ebenfalls für rein fremde Quellen ungeeignet. Eine nächste offene Frage ist, ob der geschätzte Nutzen auf zurückgehaltenem Eigenunterricht problematische Angebote besser trennt.

## Reproduktion und Prüfungen

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python -B -W error -m unittest test_unequal11kf test_partial11ju test_confirm11jx test_transfer11jv
python -B -O -W error -m unittest test_unequal11kf
d=$(mktemp -d)
e=docs/evidence/pt11/utility11jy
python -I -B -W error scripts/banking11kf.py "$BANKING" > "$d/kf.json"
cmp "$d/kf.json" "$e/kf.json"
python -I -B -W error "$e/verify_kf.py" "$BANKING" "$d/kf.json"
python -I -S -B "$e/report_kf.py" "$d/kf.json"
```

Der synthetische Test `python -B -W error -m unittest test_unequal11kf.Unequal.test_cli_five_classes_unequal_support_and_withdrawal` startet die CLI-Befehle in eigenen Prozessen und prüft echte Antworten, Wirkung auf den Kopf, eine unbelegte Klasse und die Rückkehr zum JV-Ergebnis. Ergänzende Tests prüfen Nahvarianten, in mehreren Paketen enthaltene identische Zeilen, vertauschte Paket- und Unterrichtsreihenfolgen sowie beide Einzelentzüge. Die durch das Entfernen eines Pakets nicht betroffenen Zeilen bleiben im Teilkopienbeispiel exakt erhalten.

Die Messung verwendet die echten Argumentparser und CLI-Funktionen für Unterricht, Export, Teilimport, Entzug und Bereitstellung im selben Python-Prozess. Die einfache Kontrollregel nutzt direkt die Programmierschnittstelle. Alle Vorhersagen liefen über den isolierten JV-Einstieg in frischen Prozessen. Die erste Messung in 34,042 s lieferte 52 archivierte Köpfe. Die unabhängige Rekonstruktion dauerte 15,079 s. Der ergänzte Messlauf dauerte 65,265 s. Nach Entfernen nur der Diagnosefelder stimmt das erste Archiv bytegenau mit dem zweiten überein. Das prüft der Messcode anhand der ursprünglichen SHA-256-Summe `d464370d728323fcfe2f44f70472f0431cdd6de66a5e2d9c3436b392ac4cb7fa`.

Python 3.12.16 mit NumPy 2.3.5 auf Linux. Die 19 JU/JX-Tests bestanden in 1,374 s. Sechs KF-Tests vor und nach der Diagnose in 14,333 und 10,801 s. Nach Ergänzung des Kalibrierungstests bestanden 37 kombinierte Tests in 22,412 s und sieben KF-Tests unter Optimierung in 11,154 s. Die Testmengen überschneiden sich. Keine Auslassung, Warnung oder Zeitüberschreitung.


Die Schlussprüfung rekonstruierte die Regressionen aus den Originaldateien im Merkmalsraum und bestimmte jede Paarung durch einzelne Vergleiche. Alle 76 archivierten Köpfe und 6.080 Entscheidungen stimmten überein. Acht gezielt geänderte Felder wurden erkannt. Prüfzeit 37,269 s. Das Archiv mit 36.077 Bytes enthält keine Rohtexte. SHA-256 `0d1677be3327c95ef11c595581c5d03251c0fabefa5919d73b737bad388dbda4`.
