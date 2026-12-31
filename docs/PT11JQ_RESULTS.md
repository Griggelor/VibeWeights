# PT11JQ · Unbekannte Anfragen ablehnen

[Plan](PT11JQ_PLAN.md) · [Klassifikator](../src/vibeweights/reject11jq.py) · [Ablauf](../scripts/reject11jq.py) · [Tests](../tests/test_reject11jq.py) · [Messung](evidence/pt11/transfer11ji/jq.json) · [Nachrechnung](evidence/pt11/transfer11ji/verify_jq.py) · [Summen](evidence/pt11/transfer11ji/report_jq.py)

**Das Hauptkriterium ist verfehlt.** Bei 64 Beispielen je Anliegen und zentrierten Klassenrichtungen weist der gelernte Filter mit sechs Merkmalen 463 der 500 unbekannten Anfragen ab. Er nimmt 605 der 1.200 bekannten mit richtiger Klasse an. Die gelernte Regel mit nur zwei Merkmalen bewahrt neun zusätzliche richtige Antworten bei ebenso vielen abgewiesenen Fremdanfragen. Keine Aktivierung.

## JQ.1–5 · Daten und Grenzen der Trennung

Aus dem [JO-Eingang](../scripts/intent11jo.py) entstehen ganzzahlige Merkmale für englische CLINC150-Anfragen aus Wörtern und Zeichentrigrammen. 150 Anliegen in zehn Themen gleichzeitig. Der Kopf lernt mit den ersten acht oder 64 Anfragen pro Anliegen. Summe der Lernvektoren pro Klasse, im zentrierten Fall mit Abzug der mittleren Klassenrichtung vor der Normierung. Das größte Kosinusmaß auf Millionstel entscheidet. Gleiche Werte bevorzugen die frühere Klasse.

Die ersten acht Validierungsanfragen pro Klasse und 100 unbekannte Trainingsanfragen dienen der Schätzung des Filters. Weitere acht pro Klasse und 100 unbekannte Validierungsanfragen bestimmen die Schwelle. Geprüft werden ausschließlich die Testpositionen 16 bis vor 24 je Klasse und die ersten 500 unbekannten Testanfragen. Keine der verwendeten unbekannten Anfragen musste wegen Vektorgleichheit entfernt werden. Die Gewichte sehen keine späteren Antworten.

**Verschiedene Wortfolgen können dieselben Merkmale ergeben.** Die erste Prüfung stoppte bei einer solchen Wiederholung im Training. Auf den ersten 64 Anfragen je Klasse liegen 60 Wiederholungen unter 9.600 Zeilen vor, in der Schätzung und Schwellenwahl fünf bzw. zehn unter je 1.200. Im Prüfteil stimmen vier mit Training, zwei mit Validierung und drei mit früheren Prüfzeilen überein. Das Verfahren erhält die vorab festgelegten Klassenmengen. Zusätzlich wurde vor der ersten Ergebnisauswertung eine Diagnose ohne wiederholte Prüfvektoren ergänzt. Diese Filterung ändert keine Gewichte oder Schwellen. Wortreihenfolge und mögliche Kollisionen des Merkmalsraums bleiben Einschränkungen.

## JQ.6–10 · Entscheidung und Vergleich

Der Filter erhält größte Punktzahl, Abstand zur zweiten und dritten, Abstand zum stärksten fremden Thema, Mittel und mittlere absolute Abweichung. Das Thema folgt aus dem vorhergesagten Anliegen. Die richtige Gruppe wird nicht vorgegeben. Richtige bekannte Vorschläge erhalten Ziel +1, alle anderen −1. Bekannte und unbekannte Gruppen haben je halbes Gewicht. Standardisierte lineare Regression mit Strafe 0,01, unbestrafter Konstante und auf Millionstel gerundeten Faktoren. Die einfache gelernte Kontrolle nutzt nur Punktzahl und Abstand zum Zweiten. Drei feste Merkmale bzw. Kombinationen erhalten dieselbe Schwellenwahl auf dem zurückgehaltenen Kalibrierungsteil.

Die Güte mittelt den Anteil richtig angenommener bekannter Anfragen und den Anteil abgelehnter unbekannter Anfragen. Alle punktgleichen Fälle erhalten dieselbe Entscheidung. Bei gleicher Kalibrierungsgüte gewinnt der kürzere angenommene Präfix mit weniger oder gleich vielen unbekannten Anfragen. Die Gleichgewichtung ist eine Annahme für diesen Versuch. Ein Betrieb mit anderen Fehlerkosten braucht eine andere Entscheidung.

| Zentriert, 64 Beispiele pro Klasse | Bekannt richtig | Bekannt falsch angenommen | Richtige verloren | Unbekannt abgelehnt | Güte |
|---|---:|---:|---:|---:|---:|
| Alles annehmen | 859 | 341 | 0 | 0 | 35,79 % |
| Alles ablehnen | 0 | 0 | 859 | 500 | 50,00 % |
| Punktzahl | 658 | 117 | 201 | 419 | 69,32 % |
| Abstand | 494 | 19 | 365 | 471 | 67,68 % |
| Punktzahl plus Abstand | 702 | 106 | 157 | 423 | 71,55 % |
| Zwei gelernt | 614 | 55 | 245 | 463 | 71,88 % |
| Sechs gelernt | 605 | 54 | 254 | 463 | 71,51 % |

Nach Ausschluss der neun Wiederholungen liegt die gelernte Zweierregel mit 607 richtigen bekannten Anfragen bei 71,78 %, die Sechserregel mit 598 bei 71,41 %. Die Reihenfolge bleibt gleich.

## JQ.11–13 · Schäden, Kosten und Nachbau

Der Hauptkandidat verwechselt bei 22 der 54 angenommenen Fehlentscheidungen auch das Thema. Im schwächsten Thema bleiben 37 von 120 richtigen Antworten. Elf Anliegen haben keinen einzigen angenommenen Treffer, bei zwei Merkmalen sind es neun und ohne Verzicht eines. 37 unbekannte Anfragen werden fälschlich angenommen. Der Versuch klassifiziert Anliegen, er formuliert keine Antworten.

Unzentriert bei 64 Beispielen liegen sechs Merkmale mit 689 richtigen Annahmen und 446 abgewiesenen Fremdanfragen bei 73,31 %. Zwei Merkmale erreichen 714 und 435 bzw. 73,25 %. Bei acht Beispielen gewinnt unzentriert die Summe mit 62,08 % gegen 60,60 % des Sechserfilters. Zentriert liegen zwei Merkmale mit 62,21 % knapp vor sechs mit 62,16 %. Die Richtung des kleinen Unterschieds wechselt. Keine zweite Bestätigung und kein Beleg allgemeiner Sprachkompetenz.

Je Kopf 150 × 2.048 vorzeichenbehaftete 32-Bit-Zahlen. Sieben gemeinsame Regeln einschließlich Kontrollen mit je sieben 64-Bit-Werten und einer 64-Bit-Schwelle. Mit Kennung und Prüfsumme 1.229.284 Bytes. Die Archivdatei enthält Kennungen und Summen, keine Texte und keine einsatzfähigen Gewichtszeilen. Das Paket wird im Versuch ohne Lernbeispiele zurückgelesen. Für das Erzeugen von Eingaben bleiben Merkmalsextraktion und festgelegte Klassenreihenfolge erforderlich.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=docs/evidence/pt11/transfer11ji
python -B -W error -m unittest test_reject11jq
python -B -O -W error -m unittest test_reject11jq
python -B -W error scripts/reject11jq.py /tmp > /tmp/jq.json
cmp /tmp/jq.json "$p/jq.json"
python -B -I -W error "$p/verify_jq.py" /tmp/jq.json /tmp
python -B -I -S -W error "$p/report_jq.py"
```

Messung und Nachrechnung erwarten die gebundenen Dateien data_full.json und domains.json hier unter /tmp. Die Tests brauchen keinen Datenzugriff. Zehn Tests in 0,249 s und optimiert in 0,385 s ohne Auslassungen. Zwei Prozesse unter Linux, Python 3.12.16 und NumPy 2.3.5 in 4,815 und 4,569 s einschließlich Optimierung und geändertem Hashstart bytegleich, 15.071 Bytes. Die unabhängige JO-Leseroutine, erweiterte kleinste Quadrate statt Normalgleichung und vollständige Schwellenprüfung reproduzieren das Protokoll in 9,452 s. Künftige Prüfungen sollten das einfachere Verfahren auf neuen Themen, mit anderen unbekannten Anliegen und verschiedenen Fehlerkosten bestätigen.
