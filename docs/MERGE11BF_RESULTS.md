# PT11BF2 · Verändert die Wahl der Nullrichtungen das Ergebnis?

**Ja. Kein Kandidat wird übernommen.** Bei drei Änderungen mit jeweils Rang vier liefert die Dimensionsregel 16 Singulärrichtungen pro Spender. Davon sind je zwölf numerische Nullrichtungen. Ihre Wahl kann über die gemeinsame Orthogonalisierung auch die aktiven Richtungen ändern. Der auf vier Richtungen begrenzte Versuch bleibt bei der Achsenprobe stabil, übertrifft aber die Gleichverteilung in keinem der vier Starts.

| Richtige Zuordnung, Rechnung und Ausgabe je 96 | 12101 | 12102 | 12103 | 12104 |
|---|---:|---:|---:|---:|
| Unverändertes BB, erzwungene Wahl | 64 | 64 | 61 | 64 |
| Verschränkter direkter Unterricht | 67 | 63 | 65 | 66 |
| Sequenzieller Unterricht | 67 | 64 | 66 | 66 |
| Kooperation | 66 | 64 | 61 | 65 |
| Mittelung | 66 | 64 | 61 | 65 |
| TSV mit 16 Richtungen | 66 | 64 | 63 | 66 |
| Gleichverteilung mit 16 | 66 | 64 | 63 | 66 |
| DESA mit 16 | 66 | 64 | 62 | 66 |
| TSV mit vier Richtungen | 67 | 64 | 62 | 66 |
| Gleichverteilung mit vier | 67 | 64 | 63 | 66 |
| DESA mit vier | 67 | 64 | 63 | 66 |
| Mutation mit 24 zusätzlichen Entwicklungsfragen | 67 | 63 | 62 | 66 |

## Gegenproben und Grenzen

1. **Geänderte Reihenfolge.** In allen drei Residuen dieselben Zeilen und Spalten permutieren und nach dem Zusammenführen die Reihenfolge wiederherstellen. Der relative Frobeniusabstand bei DESA mit 16 Richtungen beträgt 1,068 bis 1,151. Bei den ersten beiden Starts wechselt je ein Fall seinen Trefferstatus. Mit vier Richtungen bleibt der Abstand unter 1e-12 und alle Treffer bleiben gleich. Die beiden Kontrollverteilungen reagieren bei 16 Richtungen ebenfalls empfindlich. Die Zuordnung von Energie allein erklärt diesen Effekt nicht.
2. **Identische Spender.** Der Test `test_only_null_directions_change` gibt für dieselben beiden Rang-eins-Matrizen zwei exakte Zerlegungen vor. Nur im ungenutzten Unterraum einer Matrix drehen sich die Richtungen. Der Unterschied der zusammengeführten Matrizen in Frobeniusnorm liegt über 0,1. Beschränkt man den Versuch auf die jeweils genutzte Richtung, verschwindet der Unterschied.
3. **Pfad und Erhalt.** Alle drei Matrixänderungen gingen in jeder spektralen Variante in die Rechnung ein. Kein Rückfall auf Mittelung. Für Start 12101 betrugen die Energieanteile des kompakten DESA-Versuchs rund 33,55 %, 33,17 % und 33,28 %. Die Ähnlichkeit zur Gleichverteilung ist hier messbar. Gegenüber BB verliert diese Variante je Start 0/0/1/0 Treffer. Nach acht weiteren Lernschritten im ersten Fach verliert sie gegenüber dem eigenen Zwischenstand 1/2/0/0 und gewinnt keinen neuen Treffer. Pro Prüfpunkt alle 96 direkten Fachrechnungen innerhalb der Toleranz.
4. **Neustart.** BF1-Prüfer und isolierter Prozess stimmen über erzwungene Routen und Rechenwerte überein. Zusammengeführte Kandidaten laufen ohne Fachkopien. Kooperation erhält in einem gesonderten Prozess die drei benötigten Kopien. Ausgabeformat und unabhängige Dichtematrix werden außerhalb geprüft. Je Endmodell 1.200 Float64-Faktorwerte und Gesamtrang höchstens zwölf. Pro Start 288 tatsächlich ausgeführte erste Updates durch gemeinsame Nutzung der Spender, danach elf trainierte Varianten mit je acht weiteren Updates. Der Nulladapter bekommt keine Updates.

Der [Vorabplan](MERGE11BF_PLAN.md) verlinkt Originalarbeit und Referenz. ChatGPT hat den Vergleich und eine eigenständige NumPy-Ausführung der mathematischen Methode erstellt. BF1 lernt Fachzuordnungen. Die Mutation variiert ausschließlich drei Anteile. Die Referenz verwendet gepolsterte Gram-Matrizen, hier werden dünne polare Faktoren direkt per SVD berechnet. Die Wahl der Untergrenze ist lokal festgelegt. Kein Test des Originalcodes, keine Aussage über große Sprachmodelle. Bei anderen numerischen Bibliotheken können besonders die Werte mit 16 Richtungen variieren. Metadaten erkennen deklarierte Achsenabweichungen, keine vorsätzlich falsch beschrifteten Matrizen. Die bekannten BD-Muster dienen weiterhin nur der Diagnose.

## Nachbau

```bash
PYTHONPATH=src:scripts python -B -m unittest discover -s tests -p test_merge11bf2.py -v
PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 python -B scripts/study11bf2.py
```

Linux-CPU, Python 3.12.16, NumPy 2.3.5. Acht Tests in 0,16 s bestanden. Vollständiger Lauf in 8,64 s, Wiederholung mit neun OpenBLAS-Threads in 10,59 s bei identischem JSON. Keine ausgelassenen Tests. Für weitere Versuche belegte Richtungen von ungenutzten trennen und mit neuen Fachfamilien prüfen.
