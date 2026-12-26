# PT11BT · Fremde Stimmen erkennen

**Keine Variante erfüllt die Anforderungen in allen vier Vergleichen.** Die Zusatzentscheidung mit voller Kovarianz verhindert die gemessenen Seitenverluste. Sie erhält nur 59,1–63,7 % des Nettozuwachses bei der Zielstimme. Die kleinere Diagonalvariante erhält 93,3–93,8 %, verliert aber in drei Vergleichen mehr als 40 zuvor richtige Antworten auf den zwei unbekannten Stimmen. Auch eine bloß erhöhte Schwelle unterschreitet jedes Mal das Nutzungsziel von 80 %. Keine Freigabe und keine Änderung im Studio.

[Vorabplan](PT11BT_PLAN.md) · [Hauptmessung](evidence/pt11/routing11bt/routing.json) · [Zusatzdiagnose](evidence/pt11/routing11bt/blocks.json) · [Ausgangspunkt PT11BQ](PT11BQ_RESULTS.md)

## Gleicher Hörkopf, andere Entscheidung

Je Reihe 20 Aufteilungen, je 4.000 Zielprüfungen, 6.000 alte und 8.000 weitere Prüfungen. Die beiden weiteren Stimmen pro Linie waren dem Modell unbekannt. Die erste Reihe reproduziert die Empfänger- und Kopfdaten sowie alle Zähler von BQ bei 6 und 60 getrennten Lernschritten. Die zweite beginnt mit Seed 47780 statt 27780. Neue Auslosungen verwenden dieselben Personen und Aufnahmen. Alle aktiven Varianten eines Vergleichs teilen die identische eingefrorene Basis und denselben BQ-Ausgang. Die Ausgabe des unveränderten Empfängers übernimmt, wenn die Zusatzentscheidung den Kopf sperrt.

Jede Zelle zeigt **Nettozielgewinn gegenüber dem eingefrorenen Empfänger / Bruttoverluste auf den weiteren Stimmen**. Die Zahl der verlorenen alten Treffer blieb für jeden Arm bei null oder eins, zulässig waren 15. Nur die fett markierte Einzelzelle erreicht zugleich 80 % des BO-Gewinns und höchstens 40 weitere Verluste.

| Reihe und Schritte | BO-Grenze | Höhere Schwelle | Diagonale | Volle Kovarianz |
|---|---:|---:|---:|---:|
| 27780 · 6 | 657 / 101 | 469 / 51 | 616 / 66 | 393 / 0 |
| 27780 · 60 | 576 / 78 | 420 / 37 | 540 / 47 | 367 / 0 |
| 47780 · 6 | 624 / 87 | 460 / 39 | 585 / 50 | 369 / 0 |
| 47780 · 60 | 539 / 68 | 405 / 27 | **503 / 33** | 327 / 0 |

Die volle Kovarianz lässt pro Reihe nur vier der ursprünglich 1.079 bzw. 847 Aktivierungen auf fremden Stimmen zu. Dabei gehen auch alle 34–44 dort erzielten Bruttogewinne verloren. Die Diagonale lässt 598 bzw. 520 passieren, die höhere BO-Schwelle 407 bzw. 330. Auf der Zielstimme führt der primäre Arm noch zu 12 / 20 / 14 / 22 Bruttoverlusten in Tabellenreihenfolge. Die niedrigen Seitenverluste allein rechtfertigen daher keine Aktivierung.

## Was die Zusatzentscheidung lernt

Der lokale Filter benutzt die letzten 60 Werte von [AY](../src/vibeweights/ear11ay.py), also Mittelwerte und Streuungen in 30 Frequenzbändern. Er schätzt aus 160 der bereits für BO vorliegenden Zieltöne die typische Lage und Streuung. Die volle Variante berücksichtigt Korrelationen der Werte über eine regularisierte Mahalanobis-Distanz. Die kleinere Variante normiert jede Abweichung einzeln. Beide Schwellen wurden mit den bereits auf halbe Genauigkeit gerundeten Parametern auf den übrigen 40 Zieltönen ermittelt. Die einfache Kontrolle verwendet stattdessen den unteren Rand der bisherigen BO-Signale. Der Filter erhält weder Ziffernlabels noch Stimmenkennung. Die Gruppierung der Lernaufnahmen nach Zielstimme und alter Reserve ist weiterhin vorgegeben. Der Empfänger benötigt für die lokale Schätzung Zugriff auf die 200 Zielmerkmale (768.000 Byte in diesem Lauf). Das sind dieselben Beobachtungen wie für die frühere Grenzbildung. Ein Empfänger, der zuvor nur einen vorbereiteten Kopf erhielt, besitzt diese Merkmale nicht automatisch.

**Explorative Diagnose nach der Hauptmessung.** Bei unveränderten Parametern und Schwellen wurde ausgewertet, wie viele durch BO zugelassene Zielaufnahmen auch der neue Filter zulässt. Reihenfolge jeweils Seed 27780 / 47780. Der Zwischenblock war zuvor unbenutzt.

| Aufnahmeblock | BO positiv | Davon volle Kovarianz | Davon Diagonale |
|---|---:|---:|---:|
| 16–19 Kalibrierung | 763 / 753 | 685 / 676 | 684 / 676 |
| 20–29 Zwischenblock | 1701 / 1688 | 1169 / 1105 | 1510 / 1504 |
| 30–39 Prüfung | 1616 / 1599 | 995 / 932 | 1403 / 1381 |
| 40–49 Prüfung | 1748 / 1728 | 1146 / 1037 | 1552 / 1528 |

Der nominelle Durchlass von 90 % auf der Kalibrierung überträgt sich bei voller Kovarianz schon auf den Zwischenblock schlecht. Die BO-Grenze selbst kennt die Kalibrieraufnahmen. Die Nummern belegen keine zeitliche Abfolge. Mögliche Erklärungen sind Unterschiede zwischen Aufnahmeblöcken und eine zu starke Gewichtung von Richtungen mit wenig Streuung. Offen bleibt eine robuste Kalibrierung auf nachweislich zeitlich getrennten Aufnahmeblöcken mit weiteren Personen. Keine Schwelle wurde am Test nachjustiert.

## Aufwand und Nachbau

Median in Millisekunden Prozess-CPU. Zusatzlernen einschließlich Prüfung der Eingaben einmal pro Aufteilung, Inferenz je 900 gemischte Fälle. Die 37 Byte Hülle binden den Filter an die konkrete VWP2-Fassung. Das schützt vor Verwechslungen, bescheinigt keine Herkunft. Die Bias-Kontrolle ist zur Vergleichbarkeit separat gespeichert. Sie könnte direkt in den alten Bias einfließen.

| Variante | Zusatzbytes inkl. Hülle | Lernen | Inferenz |
|---|---:|---:|---:|
| BO | 0 | – | 3,14 |
| Höhere Schwelle | 41 | 3,81 | 5,94 |
| Diagonale | 281 | 3,89 | 5,36 |
| Volle Kovarianz | 3821 | 4,02 | 7,05 |

Die BO-Population umfasst 28.316 Byte. Bei einem Veto berechnet der Laborpfad zusätzlich die Basis für die vollständige Charge, um die ursprüngliche Rundung zu erhalten. Er spart keine Rechenarbeit durch frühe Ablehnung. Die Daten messen den konkreten Laborpfad in fester Reihenfolge. Energie und maximaler Arbeitsspeicher wurden nicht erhoben.

80 neue isolierte Prozesse werteten jeweils alle fünf Arme einschließlich des eingefrorenen Empfängers aus. Nur Inferenzmodule, Empfängergewichte, Filter und gemischte Prüfmerkmale standen im temporären Verzeichnis bzw. auf der Standardeingabe bereit. Alle Wahrscheinlichkeiten und Entscheidungen stimmten exakt mit dem Elternprozess überein. Jede Zusatzentscheidung wurde unabhängig gegen eine Auswahl aus BO- und Basiswerten geprüft. Median 242 ms pro isoliertem Aufruf. Hauptlauf 49,00 s mit Python 3.12.16 und NumPy 2.3.5. 17 Tests bestanden in 1,334 s ohne Fehler, Auslassungen oder Warnungen.

Aus der Projektwurzel mit AY-Daten und abgelegtem BQ-Referenzbericht. Standardausgabe nach `tmp/bt/`, bestehende Dateien bleiben erhalten. Für die dokumentierten Läufe wurden die oben verlinkten Messpfade mit `--out` und bei der Zusatzdiagnose der Hauptbericht mit `--source` angegeben.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=src:scripts:tests
unset OPENBLAS_CORETYPE NPY_DISABLE_CPU_FEATURES
python scripts/routing11bt.py
python scripts/blocks11bt.py
python -m unittest test_routing11bt test_lineage11bq test_siblings11bo test_capsule11bo
```
