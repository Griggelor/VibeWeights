# PT11BM · Was passt in 143 kB?

[Prüfplan](COMPACT11BM_PLAN.md) · [Konverter und Messung](../scripts/compact11bm.py) · [Eigenständige Laufzeit](../src/vibeweights/compact11bm.py) · [Unabhängige Fälle](../tests/routes11bm.json)

**Der direkte Umbau erhält alle 472 geprüften Entscheidungen, einschließlich Rückfragen, Abstand und Fehlern.** Das Kind benötigt für diese Übernahme keine Unterrichtstexte, neuen Lehrerantworten oder Optimierungsschritte. Es übernimmt die schon gelernten Wort- und Zeichenmerkmale, 50 Ausgangsbedeutungen, die BB-Schwelle und zwölf numerische Rechenwege. Die übrigen 38 Routen liefern nur eine Auswahl. Der Versuch zeigt einen verlustfreien Strukturwechsel eines bekannten Klassifikators. Er zeigt weder selbst erfundene Lernverfahren noch freie Sprachproduktion oder einen Erwerb des ursprünglichen Sprachwissens ohne Text.

## Platz und Ursache

Der Konverter liest ausschließlich die durch Prüfsummen gebundenen BA- und BB-Zustände. Identische vorzeichenbehaftete int8-Zeilen werden zu einem gemeinsamen Vektor zusammengelegt. Jedes Merkmal behält seine eigene Skala und verweist direkt auf diesen Vektor. Dadurch stehen zur Laufzeit 2.557 × 50 statt 6.744 × 50 Richtungsgewichte bereit. **62,1 % weniger Einträge** betreffen nur die Matrix. Index, Merkmalsnamen, Skalen, Python-Objekte und temporäre Dekodierung kosten weiteren Speicher. Der gesamte RAM-Verbrauch wurde nicht gemessen.

Die Skala hat in diesem Zustand höchstens neun signifikante Dezimalstellen in vier Größenordnungen. Eine 32-Bit-Zahl speichert Mantisse und Größenordnung. Die Rückwandlung muss für jede Zeile exakt denselben Python-Float liefern. Die Entscheidung zwischen Skalen pro Merkmal und Verweisen auf gemeinsam genutzte Skalen fällt anhand der unkomprimierten Bytezahl. Die direkte Variante gewinnt mit 26.976 gegenüber 29.492 Bytes. Nach XZ sind es für das gesamte Modell 142.969 gegenüber 146.081 Bytes.

| Darstellung | Bytes |
|---|---:|
| Ausgangsdateien BA und BB | 432.410 |
| BA plus relevante BB-Felder in kompaktem JSON | 430.754 |
| Dichte int8-Zeilen und float64-Skalen, XZ | 156.529 |
| Geteilte Zeilen und Dezimalskalen, XZ | 142.969 |
| Zusätzliche Kontrolle nach dem Einfrieren, dichte Zeilen mit denselben Dezimalskalen, XZ | **142.833** |

Das Kind spart 66,9 % gegenüber den beiden Dateien und 8,7 % gegenüber der vorab festgelegten Binärreferenz. Die stärkere nachträgliche Kontrolle gewinnt auf Platte um 136 Bytes. XZ verdichtet wiederkehrende Zeilen bereits wirksam. Die zusätzliche Struktur reduziert die Zahl aktiv gehaltener Gewichte. Alle Größen gelten ohne Laufzeitcode und ohne Base64-Transport.

## Was die Sprachwahl leistet

Ein unabhängiger Autor kannte die Namen und Indizes der Ausgänge. Die 58 Fälle wurden vor der Auswertung fixiert, Modell und Schwelle vor Einsicht eingefroren. Jede bekannte Route kommt im neuen Satz einmal vor. Die Spalte „Erzwungen“ zählt richtige Erstwahlen, „Vertauscht“ dasselbe nach zyklischer Verschiebung der 50 Ausgangsgewichte jeder Zeile bei unveränderten Namen. Die letzten drei Spalten werten die unveränderte BB-Schwelle von rund 0,503 samt Achsenregel aus.

| Aufgaben | n | Erzwungen | Vertauscht | Richtig gewählt | Falsch gewählt | Rückfrage |
|---|---:|---:|---:|---:|---:|---:|
| BA Physik | 48 | 38 | 3 | 17 | 0 | 31 |
| BA Folgefragen | 42 | 27 | 0 | 15 | 0 | 27 |
| BB Physik | 24 | 22 | 0 | 18 | 0 | 6 |
| BB abzulehnen | 12 | – | – | 0 | 2 | 10 |
| Neu allgemein | 38 | 26 | 1 | 17 | 0 | 21 |
| Neu Physik | 12 | 10 | 1 | 5 | 0 | 7 |
| Neu abzulehnen | 8 | – | – | 0 | 1 | 7 |

Unter den 50 neuen lösbaren Fällen fängt die Schwelle alle 14 Fehlwahlen ab und hält auch 14 richtige zurück. **Das Kreuzprodukt akzeptiert sie irrtümlich als Skalarprodukt** mit Abstand 0,815. Bei längeren Fahrbeschreibungen zieht der Router viermal denselben falschen Weg mit Geschwindigkeit und Zeitsumme vor. Die Physikfehler betreffen die Singulettkorrelation und das Phi-Plus-Paar. Ein kleiner Satz mit einer Formulierung je Ausgang erlaubt keine verlässliche Schätzung der Fehlerquote im Alltag. Keine Freigabe zur automatischen Ausführung aus freiem Text. Als nächster Test eignen sich getrennt erstellte Paare mit gleichem Wortumfeld und wechselnder Operation sowie eine neue Ablehnungsprüfung.

## Trennung, Kontrolle und Nachbau

Der frische Interpreter startet mit `-I -S -B` in einem temporären Verzeichnis mit genau zwei Dateien. Nach den Standardimporten begrenzt ein Python-Audithook weitere Dateiöffnungen auf das Kind und sperrt unter anderem Importe, Netzwerk- und Prozessaufrufe. Das ist eine Kontrolle des getesteten Pfads und keine Betriebssystem-Sandbox. Nur unbeschriftete Texte und Punkte gehen hinein. Die Auswertung außerhalb vergleicht jeden der 6.744 Merkmalseinträge mit BA, alle 378 historischen Ausgänge mit gespeicherten Werten und alle 472 Entscheidungen mit dem BA/BB-Pfad. Für die ersten 288 alten Fälle ist hier nur der Erhalt ausgewertet.

Alle zwölf Köpfe lieferten für jeweils 1.024 neue Zufallspunkte und 81 Rasterpunkte genau dieselben Zahlen wie die ursprünglichen BA/BB-Funktionen. Gegen die unabhängige Matrixrechnung lag der größte RMSE bei 0,006201, die größte Einzelabweichung bei 0,015975, beide am hellen Interferometerausgang. Das sind separate Funktionsprüfungen. Der Sprachtest misst Zuordnungen ohne Zahlenextraktion.

```sh
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1
python scripts/compact11bm.py --evaluate
python -m unittest discover -s tests -p test_compact11bm.py
```

Ohne `--evaluate` werden keine Prüfdaten gebraucht. Ergebnisse stehen unter `tmp/bm/model.vwb` und bei Auswertung zusätzlich `tmp/bm/results.json`. Laden über `Compact.load(path)` oder `Compact.from_bytes(blob)`. `decision(text)` liefert Status, Index und Abstand. `calculate(index, a, b)` erwartet bereits normierte Größen in [−1, 1]. Die Laufzeit akzeptiert ausschließlich die festgelegte dekodierte Gewichtsversion. Ein geänderter Spender erfordert eine neue geprüfte Version.

Lokaler Lauf auf Basis 27ab5359 mit Python 3.12.16 und NumPy 2.3.5. Messung inklusive Neubau 2,78 s, fünf Tests in 0,87 s bestanden, ohne Überspringen, Warnungen oder Abbruch. Das sind einzelne Laufzeiten ohne Geschwindigkeitsvergleich. SHA-256 des Modellcontainers im Messlauf `df1e615f0eb565dfef5e8ee47a7804e7ec5e70a5a3aa3d22e3289989400fbcbb`, der unabhängigen Fälle mit LF `41084d5d9f3f662bd9f23e35e9b689098e6ecbe1419da8b7ecb1d562a30f5161`.
