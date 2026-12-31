# PT11KB · Wann der dritte Platz hilft

[Vorabplan](PT11KB_PLAN.md) · [Kopf](../src/vibeweights/duels11kb.py) · [Versuch](../scripts/duels11kb.py) · [Tests](../tests/test_duels11kb.py) · [Gegenrechnung](evidence/pt11/utility11jy/verify_kb.py) · [Auswertung](evidence/pt11/utility11jy/report_kb.py) · [Bildlauf](https://github.com/Griggelor/VibeWeights/actions/runs/53004915615)

**Das gemeinsame Ziel ist verfehlt.** Bei gleicher Bestellung erreicht der dritte Kandidat auf KMNIST 44 zusätzliche Treffer und sieben Schulsiege. Auf Fashion-MNIST bleiben ein zusätzlicher Treffer und drei Schulsiege. Vorab waren pro Bestand ein positiver Saldo und mindestens fünf Schulsiege verlangt. Die Zweierwahl bleibt Vergleichsbasis.

## KB.1–6 · Zehn gleich bezahlte Paare

[UCI](evidence/pt11/utility11jy/kb.json) mit 697 bekannten Bildern dient der Entwicklung. [Fashion-MNIST](evidence/pt11/utility11jy/kb_fashion.json) und [KMNIST](evidence/pt11/utility11jy/kb_kmnist.json) verwenden die [gebundenen Originale](COURSE11JI.md#eingaben-und-unabhängigkeit), jeweils Positionen 800 bis vor 900 pro Klasse nach Bereinigung. Schulen 28000–28007, 28008–28015 und 28016–28023. Acht Unterrichte je Bestand auf denselben Prüfbildern ergeben abhängige Anwendungen.

Vorgegeben sind Klassen, Budget, Regression, Reihenfolge der Zweikämpfe und Auswertung. Der Empfänger beginnt mit 30 eigenen Bildern, ordnet anhand der nächsten 200 eigenen Antworten alle ungerichteten Paare nach Verwechslungen und bestellt die ersten zehn bei zwei getrennten Gebern. Jeder lernt die Zeilen mit 24 Bildern je beteiligter Klasse. Das Paar zwischen lokalem Sieger und Zweitplatziertem entscheidet wie [JR](PT11JR_RESULTS.md). Der dritte Kandidat tritt danach gegen den aktuellen Sieger an. Ohne passendes bezahltes Paar bleibt der Sieger. Die dritte Antwortoption ändert weder Bestellung noch Unterricht.

| Bestand | Lokal nach Revision | Zweier vorher / nachher | Dreier vorher / nachher | Vierer nachher | Neu / verloren gegen Zweier nachher | Dreier gewinnt / verliert / gleich |
|---|---:|---:|---:|---:|---:|---:|
| UCI | 4.926 | 4.971 / 5.009 | 4.992 / 5.024 | 5.030 | 27 / 12 | 5 / 3 / 0 |
| Fashion | 5.944 | 6.053 / 6.077 | 6.046 / 6.078 | 6.078 | 83 / 82 | 3 / 3 / 2 |
| KMNIST | 4.252 | 4.260 / 4.300 | 4.297 / 4.344 | 4.364 | 100 / 56 | 7 / 0 / 1 |

Bei den 83 bzw. 100 neu richtigen Antworten liegt die richtige Klasse jeweils auf Platz drei. Gegen den revidierten Eigenkopf korrigiert der Dreier 414 und 291 Fehler und zerstört 280 und 199 richtige Antworten. Der Zweier korrigiert 345 und 196 bei 212 und 148 Verlusten. Der Saldo allein verdeckt diese Eingriffe.

## KB.7–10 · Was die Wahl der Kaufmenge erklärt

Nach den ersten 30 Bildern werden dieselben weiteren 260 Bilder unterschiedlich zwischen früher Paarwahl und späterer Rückmeldung aufgeteilt. Die erste Zahl bestimmt auch den Zwischenkopf. Zum Schluss erhält jeder Eigenkopf alle 290 Bilder. JR kauft zunächst ein Paar und beantwortet die späteren Fragen vor Rückmeldung. Für die Stufen 3, 5, 10, 20 und 45 wird derselbe Block rückblickend geprüft. Ein Rückgang beendet den Kauf einschließlich der letzten bezahlten Stufe. Die Dreier nutzen den tatsächlichen Kauf des Zweiers. Sie treffen keine eigene Stoppentscheidung.

| Bestand | Früh / spät | Zehn Paare, zwei / drei | JR-Bytes | JR, zwei / drei | Mittel bei Umverteilung, zwei / drei | Mindestens gleich gut, zwei / drei von allen |
|---|---:|---:|---:|---:|---:|---:|
| Fashion | 140 / 120 | 6.057 / 6.060 | 112.772 | 6.029 / 6.037 | 6.022,5 / 6.031,875 | 1.048 / 1.188 von 3.360 |
| Fashion | 200 / 60 | 6.077 / 6.078 | 68.308 | 6.051 / 6.057 | 6.033 / 6.038,625 | 13 / 39 von 1.120 |
| Fashion | 230 / 30 | 6.095 / 6.099 | 326.216 | 6.072 / 6.081 | 6.068,75 / 6.079,75 | 180 / 205 von 420 |
| KMNIST | 140 / 120 | 4.301 / 4.358 | 309.068 | 4.348 / 4.419 | 4.383 / 4.469,5 | 3.343 / 3.351 von 3.360 |
| KMNIST | 200 / 60 | 4.300 / 4.344 | 281.592 | 4.397 / 4.466 | 4.376 / 4.451 | 78 / 274 von 1.120 |
| KMNIST | 230 / 30 | 4.298 / 4.350 | 360.364 | 4.386 / 4.488 | 4.402,375 / 4.496,25 | 769 / 583 von 840 |

Je Zeile werden die acht tatsächlich gekauften Stufen einschließlich aller Runden zwischen Schulen vertauscht. Jede Schule nutzt ihre eigene Reihenfolge. Die letzte Spalte gibt den ungünstigsten Rang bei Gleichstand an. In der Hauptaufteilung liegt die tatsächliche Zuteilung bei beiden Beständen über dem jeweiligen Mittel. Mit 120 späteren Antworten liegt der Dreier auf KMNIST 50,5 darunter. Mehr Rückmeldung allein bietet hier keine verlässliche Verbesserung. Die Umverteilung ist eine rückblickende Kontrolle, kein weiterer Kauf. Zwischen verschiedenen Aufteilungen variiert das Gesamtbudget von JR.

## KB.11–14 · Vollständige Bank, Einsatzkosten und Entzug

| Je acht Schulen | Versandbytes | Einsatzbytes | Skalarprodukte | Fashion vorher / nachher | KMNIST vorher / nachher |
|---|---:|---:|---:|---:|---:|
| Zehn Paare, drei Kandidaten | 128.320 | 126.640 | 160.000 | 6.046 / 6.078 | 4.297 / 4.344 |
| 45 Paare, zwei Kandidaten | 572.960 | 348.120 | 440.000 | 6.094 / 6.095 | 4.459 / 4.490 |
| 45 Paare, drei Kandidaten | 572.960 | 348.120 | 440.000 | 6.094 / 6.112 | 4.589 / 4.627 |
| 45 Paare, vier Kandidaten | 572.960 | 348.120 | 440.000 | 6.095 / 6.093 | 4.653 / 4.692 |
| JN01, alle Stimmen | 572.960 | 133.026 / 135.230 | 360.000 | 6.088 / 6.088 | 4.749 / 4.749 |

Hauptaufteilung, je Kopf und Durchgang. Die JN-Einsatzbytes stehen in der Reihenfolge Fashion und KMNIST. Zehn bzw. 45 Zeilen erfordern 7.680 bzw. 34.560 Bildverwendungen beider Geber. Der JR-Pfad berechnet alle bezahlten Zeilen und zehn lokale Werte in einem Durchgang. Der Messkopf liefert die drei Breiten zusammen. Nach Revision gehen bei zehn Paaren auf Fashion 4.633 bzw. 7.769 Stimmen in Zweier bzw. Dreier ein, auf KMNIST 2.548 bzw. 4.796. Weitere Vergleiche kosten Arbeit. Die Skalarprodukte enthalten weder Training und Kaufentscheidungen noch Nachrechnung oder Prozessstart. Keine Laufzeitaussage.

[JN01](PT11JN_RESULTS.md) enthält allein die 45 lexikografisch sortierten fusionierten JR-Zeilen. Die lokale Revision hat keine Wirkung auf diesen Kopf. Alle 360.000 Vorzeichen je externem Bestand in der Hauptaufteilung und alle 250.920 auf UCI stimmen mit den ursprünglichen Paarwerten überein. Das Teilen durch den größten gemeinsamen Teiler bringt auf diesen Gewichten **keinen** weiteren Platzgewinn. Die beiden JN-Pakete stimmen pro Schule bytegenau überein. Die frühere Ersparnis auf anders kombinierten JN-Gewichten ist damit nicht auf JR übertragbar.

Nach Entzug des ersten Gebers bleiben beim Dreier mit zehn Paaren 5.010, 6.012 bzw. 4.297 Treffer. In allen 72 Käufen je Bestand stimmen die nach Einzelentzug verbleibenden Gewichte mit dem getrennten Neuaufbau überein. Nach vollständigem Entzug bleibt bytegenau der revidierte Eigenkopf. Dazu sind die ursprünglichen Angebote weiter erforderlich. Ein isoliertes Abstimmungspaket selbst trägt keine Informationen für den Entzug.

## KB.15–18 · Nachweise und Grenzen

[Vorabfestlegung](https://github.com/Griggelor/VibeWeights/commit/65173db8) und [Bildcode](https://github.com/Griggelor/VibeWeights/commit/b0f21c5). Pro Schule prüft ein neuer Prozess die unterschiedlichen Pakete mit unbeschrifteten Eingaben. Die Gegenrechnung erzeugt aus den Rohdaten die Regression im Merkmalsraum, alle bezahlten Schritte, die Einzelentscheidungen, JN-Bitfolgen und Zuteilungen unabhängig vom Versuch. Gezielte Änderungen an Preisen, Stimmen, Entzug und Kostenkurven werden abgewiesen.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=docs/evidence/pt11/utility11jy
python -B -W error -m unittest test_duels11kb test_purchase11jr test_experts11jg test_compact11jn
python -B -O -W error -m unittest test_duels11kb test_purchase11jr test_experts11jg test_compact11jn
python -B -W error scripts/duels11kb.py > /tmp/kb.json
cmp /tmp/kb.json "$p/kb.json"
python -I -B -W error "$p/verify_kb.py" "$p/kb.json"
python -I -S -B -W error "$p/report_kb.py"
for source in fashion kmnist
do
  python -B -W error scripts/duels11kb.py "$source" > "/tmp/kb_$source.json"
  cmp "/tmp/kb_$source.json" "$p/kb_$source.json"
  python -I -B -W error "$p/verify_kb.py" "/tmp/kb_$source.json" "$source"
done
```

Die Schleife setzt beide Verzeichnisse mit den gebundenen Originalen voraus. Externe Originale und Gegenrechnung auf GitHub, lokal die archivierten Summen und eine künstliche Schule mit 196 Eingängen und 1.000 Prüfbildern. Lokal Linux, Python 3.12.16 und NumPy 2.3.5. UCI 288.663 Bytes in 11,770 s und mit Optimierung und Hashstart 97 in 6,895 s bytegleich, Gegenrechnung in 4,226 s. Die Zeiten betreffen vollständige Versuchsläufe unter wechselnder Last. In der anfänglich unvollständigen Arbeitskopie fehlten Abhängigkeiten älterer JN-Tests. Nach Ergänzung bestanden 13 neue und 28 benachbarte Tests ohne Warnung oder Auslassung in 3,257 s und mit Optimierung in 5,514 s.

Für die nächste Untersuchung ist entscheidend, ob sich die 82 neuen Verluste auf Fashion anhand eigener früherer Antworten von den 83 Gewinnen trennen lassen, ohne den Vorteil auf KMNIST aufzugeben. Keine Aktivierung.
