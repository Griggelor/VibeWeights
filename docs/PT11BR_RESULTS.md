# PT11BR · Transfer über eine gelernte Verbindung

**Der Schüler nutzt die übertragene Fähigkeit ohne Spender. Die nichtlineare Verbindung verfehlt das Übernahmeziel bei beiden Budgets.** Einfache lineare Anpassung an die zehn Rohausgaben des Spenders erreicht praktisch dieselbe Zielqualität, verliert weniger alte Treffer und benötigt weniger Speicher. Für die nächste Stufe ist sie die stärkere Referenz.

[Vorabplan](PT11BR_PLAN.md) · [Daten und Einzelergebnisse](evidence/pt11/relay11br/relay.json) · [Versuchsablauf](../scripts/relay11br.py) · [Rechenweg und Leser](../src/vibeweights/relay11br.py) · [Tests](../tests/test_relay11br.py)

## Kompetenzlücke und Seitenwirkungen

Sechs bekannte AY-Stimmen, je dreimal als Ziel mit unterschiedlichen Trainingsstarts. Je Budget 3.600 Zielantworten und 9.000 alte Antworten. Aufnahmen werden über Linien und Budgets wiederverwendet. Der unveränderte lineare Empfänger erkennt 73,67 % der Zielziffern, der externe Spender mit 80 tanh-Neuronen 96,75 %. Auf allen sechs Stimmen liegt der Spender vorn. Ungefilterter Einsatz würde 3.157 zuvor richtige alte Antworten kosten.

| Verfahren | Ziel bei 50 Ankern | Alte Treffer verloren | Ziel bei 100 Ankern | Alte Treffer verloren |
|---|---:|---:|---:|---:|
| Unverändert | 2.652 | 0 | 2.652 | 0 |
| Lokale Ziffernlabels der Anker | 3.309 | 6 | 3.426 | 18 |
| Wahrscheinlichkeiten | 3.299 | 11 | 3.393 | 27 |
| Logits | 3.356 | 12 | 3.416 | 31 |
| Lineare Verbindung, gefaltet | 3.356 | 12 | 3.416 | 31 |
| Nichtlineare Verbindung, Rang 16 | 3.354 | 16 | 3.415 | 32 |
| Ankerzuordnung verschoben | 659 | 32 | 491 | 80 |
| Spender auf permutierten Labels | 710 | 26 | 608 | 75 |
| Lokal auf 200 Spenderbeispielen¹ | 3.405 | 15 | 3.435 | 33 |
| Externer Spender mit Zugangskontrolle | 3.392 | 13 | 3.426 | 25 |
| Externer Spender immer aktiv | 3.483 | 3.157 | 3.483 | 3.157 |

¹ Nach dem ersten Lauf ergänzter Vergleich mit Zugriff auf das vollständige beschriftete Spendertraining. Die Anker bestimmen weiterhin den Zugang. Alle zuvor geprüften Gewichte und Trefferzahlen blieben gleich. Das ist eine großzügigere Kontrolle als lokaler Unterricht auf 50 oder 100 Ankern.

Die Zugangskontrolle unterschied die Herkunft von Ziel- und Reservetönen mittels linearer Regression. Sie erhielt keine Ziffernlabels. Bei 50 bzw. 100 Ankern leitete sie 3.123 bzw. 3.306 Zielaufnahmen und 33 bzw. 87 alte Aufnahmen an die Erweiterung weiter. Auf allen anderen Aufnahmen galt die bisherige Ausgabe. Das nichtlineare Modell gewann auf dem Ziel 745 bzw. 801 Treffer und verlor dort 43 bzw. 38. Auf den alten Stimmen blieben die Schäden unter der vorab gesetzten Grenze von 45, aber über denen des Logit-Unterrichts. Ein Abstand von ein bis zwei Zieltreffern zu Logits ist kein belastbarer Qualitätsunterschied. Bei 100 Ankern lag der Abstand pro Linie zwischen −3 und +3.

## Was übertragen wurde

Die nichtlineare Variante approximiert die Voraktivierungen des Spenders aus den 480 akustischen Merkmalen. Die stärksten 16 Richtungen der zentrierten Ankerzustände werden per Singulärwertzerlegung bestimmt. Auf diese 16 Werte wird eine affine Abbildung gelernt. Nach Rückprojektion auf 80 Werte folgen tanh und der kopierte Spenderausgang. Die Eingangsmatrix des Spenders entfällt. Der Empfänger hat damit eine neu gelernte Erweiterung neben seiner alten linearen Basis. Die Gewichte sind nicht in einen einzigen gemeinsamen Kopf verschmolzen.

Die lineare Kontrolle lernt eine Abbildung auf die bereits aktivierten Zustände H und faltet diese mit dem Spenderausgang C und Bias d zusammen. Ridge-Regression mit unbestraftem Bias ist linear in den Zielwerten und reproduziert Konstanten. Daher ist die Vorhersage auf H, gefolgt von C und d, gleich der direkten Anpassung auf H·C + d. Über alle Prüfmerkmale, auch außerhalb der aktiven Fälle, betrug die maximale absolute Abweichung 1,25 × 10⁻¹⁴ oder weniger. Die Gleichheit folgt aus dem Rechenweg. Sie liefert keine unabhängige Bestätigung für den Wert versteckter Zustände.

Für jede Linie und jedes Budget wurde ein neuer Python-Prozess mit isoliertem Importpfad im temporären Verzeichnis gestartet. Er erhielt numerische Endgewichte der Schülerarme, gemischte Prüfmerkmale und den Leser. Die Elterngewichte des vollständigen Spenders, Anker, Vorhersagecache, Ziele und Trainingsdaten fehlten. Alle Scores und Zugangsmasken waren exakt gleich. Die beiden externen Referenzen stammen aus dem Elternprozess und zählen ausdrücklich als zusätzliche Hilfe.

## Aufwand

Dichte FP64-Nutzdaten ohne Dateikopf. Die folgenden Beträge beschreiben die nötige Information, im Labor erfolgte keine Netzwerkübertragung. Gleiche Anzahl angefragter Töne bedeutet unterschiedliche Informationsmengen.

| Umfang | 50 Anker | 100 Anker |
|---|---:|---:|
| Ankermerkmale, lokal verfügbar | 192.000 B | 384.000 B |
| Ziffernlabels als uint8 | 50 B | 100 B |
| Zehn Logits oder Wahrscheinlichkeiten pro Ton | 4.000 B | 8.000 B |
| 80 Zustände je Ton und Spenderausgang | 38.480 B | 70.480 B |
| Gemeinsame alte Reserve | 960.000 B | 960.000 B |

Der alte Schüler belegt 38.480 Byte, der Zugang 3.848 Byte. Der vollständige Schüler mit linearem Zusatz belegt 80.808 Byte, mit nichtlinearem Zusatz 121.256 Byte. Der vollständige Spender allein belegt 314.320 Byte. Training, Optimierer, temporäre Aktivierungen und Prozessspeicher sind hierin nicht enthalten. Die absoluten Speicherwerte für Labels sind eine kompakte Kodierung, der Test verarbeitet NumPy-Ganzzahlen.

Median der Prozess-CPU-Zeit aus 18 Linien, in Millisekunden. Die gemeinsame Abfrage berechnet alle Antwortformen. Nur die eigentliche Anpassung stellt einzelne Verfahren gegenüber. Die Inferenz umfasst 700 gemischte Fälle im Elternprozess. Dateizugriff und Neustart sind darin ausgeklammert.

| Schritt | 50 Anker | 100 Anker |
|---|---:|---:|
| Spendertraining auf 200 beschrifteten Tönen | 106,09 | 99,49 |
| Gemeinsame Spenderabfrage | 0,20 | 0,33 |
| Zugang lernen | 2,85 | 3,85 |
| Logit-Anpassung | 0,14 | 0,36 |
| Nichtlineare Anpassung | 0,77 | 1,31 |
| Lokale Anpassung auf 200 beschrifteten Tönen | 1,30 | 1,29 |
| Inferenz mit Logit-Anpassung | 0,59 | 0,61 |
| Inferenz mit nichtlinearer Anpassung | 0,78 | 0,79 |

Messreihenfolge fest, keine Energie- oder Spitzenverbrauchsmessung. Keine Aussage über andere Hardware, natürliche Beobachtungsströme oder Transfer zwischen Sprachmodellen. Als nächster unterscheidender Versuch bietet sich ein identisches Bytebudget mit einer vorab begrenzten Zahl zusätzlicher Logit-Anfragen an.

## Nachbau

Ab Repositorywurzel mit den unveränderten AY-Dateien `data/speech.npz` und `data/digits.npz`. Der bestehende Materialleser validiert beide Dateien. Die Bilddaten gehen in keine Anpassung ein. Frischen Ausgabepfad verwenden.

```sh
unset OPENBLAS_CORETYPE
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m unittest discover -s tests -p test_relay11br.py -v
python scripts/relay11br.py --data data --out relay.json
```

Linux x86_64, AMD EPYC 9V74, Python 3.12.16, NumPy 2.3.5. Sechs Tests bestanden in 0,38 s. Der Gesamtlauf dauerte 15,82 s, die Wiederholung mit PYTHONHASHSEED=97 dauerte 17,43 s. Nach Entfernung von `cpu_ns` und `median_cpu_ns` stimmten beide Berichte exakt überein. Keine übersprungenen Tests, Warnungen oder Abbrüche. Für andere BLAS-Versionen sind Gewichtshashes kein portables Abnahmekriterium. Das negative Nutzenurteil in `passed` ist ein Forschungsergebnis.
