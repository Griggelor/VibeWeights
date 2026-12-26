# PT11BQ · Wie weit trägt ein zugeordneter Hörkopf?

**Stufe 2 bleibt offen.** Nach getrennter Weiterentwicklung hilft ein übertragener Hörkopf bei allen 20 Aufteilungen, gemessen an der Zielstimme gegenüber dem eingefrorenen Empfänger. Gleich ausgestattetes lokales Nachlernen erreicht in der Summe mehr. Zu viele zuvor richtige Antworten auf anderen Stimmen gehen verloren. Die vorab festgelegten Anforderungen sind verfehlt. Keine Studio-Aktivierung.

[Plan mit Rechenkorrektur und nachträglicher Ursachenfrage](PT11BQ_PLAN.md) · [Hauptmessung](evidence/pt11/lineage11bq/lineage.json) · [Ursachenprobe](evidence/pt11/lineage11bq/diagnosis.json)

## Befund am unveränderten Prüfblock

Je Spalte 4.000 Zielprüfungen. Die letzten beiden Spalten zählen verlorene Treffer bei 6 und 60 Schritten, jeweils alte Stimmen (6.000) / zwei weitere Stimmen (8.000). Diese beiden Stimmen haben in diesem Versuch keine eigenen Köpfe und wurden hier vor der Prüfung nicht gelernt. Alle Prüffälle sind innerhalb ihrer Linie zurückgehalten. Durch Wiederverwendung derselben sechs Stimmen und Aufnahmen in mehreren Linien ergeben sich keine unabhängigen Stichproben.

| Verfahren | 0 Schritte | 6 Schritte | 60 Schritte | Verluste bei 6 | Verluste bei 60 |
|---|---:|---:|---:|---:|---:|
| Unverändert | 2962 | 2970 | 2978 | 0 / 0 | 0 / 0 |
| Lokal 30 | 3539 | 3530 | 3496 | 2 / 94 | 3 / 90 |
| Lokal 200 | 3652 | 3635 | 3589 | 1 / 105 | 1 / 98 |
| Zuordnung | 3652 | 3627 | 3554 | 1 / 101 | 1 / 78 |
| Ridge | 3533 | 3511 | 3420 | 1 / 88 | 1 / 69 |
| Vertauscht | 2996 | 2987 | 3002 | 0 / 26 | 0 / 19 |

Am gemeinsamen Vorfahren genügen 48 unbeschriftete Anker aus der alten Reserve zur Rekonstruktion aller 1.600 signierten Positionen. Ohne weitere Entwicklung entspricht der Trefferstand von Zuordnung und lokalem Lernen in allen Linien einander. Nach 6 bzw. 60 Adam-Schritten auf getrennten Teilen der alten Lerndaten beträgt die relative Frobenius-Distanz zwischen den quantisierten Eingangsmatrizen, bezogen auf den Vorfahren, im Median 5,92 bzw. 29,63 %. Die zusätzliche künstliche Umordnung ist darin nicht enthalten. 1.595 bzw. 1.556 Zuordnungen stimmen mit der ursprünglichen Position und Orientierung überein. Das ist keine Garantie funktionaler Gleichheit.

Die Zuordnung gewinnt auf dem Ziel 685 bzw. 627 Treffer hinzu und verliert 28 bzw. 51. Gegen lokal 200 liegt sie bei 6 Schritten in zwei Linien vorn, 13-mal gleichauf und fünfmal zurück. Bei 60 Schritten sind es vier, vier und zwölf. Auf den beiden weiteren Stimmen stehen 34 bzw. 35 Gewinnen mehr als die zulässigen 40 Verluste gegenüber. Dieselbe Zuständigkeit wählt alle aktiven Varianten auf jeweils 3.364 Zielen, 17 alten und 1.079 weiteren Aufnahmen aus. Vertauschen der gekoppelten Zeilen lässt das Zugangssignal und die Bias-Änderung bestehen. Die verbleibenden kleinen Gewinne belegen keinen isolierten Nutzen des Signals.

## Budget und Grenzen

Die aktive Basis bleibt unverändert. Die Gewinnerwartung betrifft nur das Hinzufügen eines einzelnen Ausgangs mit akustischer Zugangsfunktion. Spender und lokale Vollkontrolle erhalten dieselben 200 beschrifteten AY-Töne und 40 Gradientenstufen im Ausgang. Lokal 30 erhält drei Beschriftungen pro Klasse, die gemeinsame Zugangsfunktion verwendet weiterhin 200 Zielmerkmale und 250 alte Reservetöne (960.000 Byte). Damit hat der Spender gegenüber lokal 30 mehr Informationen. Die Zuordnung benötigt die 200 Beschriftungen nur auf Spenderseite. Sie verarbeitet beim Empfänger 48 getrennte Anker (184.320 Byte) und eine komplette VWP2-Population mit Basis und Kopf (28.316 Byte). Der eigene Stand wächst um 5.164 auf 28.316 Byte. Bei allen 60 Versuchen wurde der unveränderte Direktimport der fremden 5.232-Byte-Kapsel abgewiesen. Die Laboranpassung erzeugt einen neuen Kopf. Sie ist kein Importdienst für fremde Dateien.

Median der Prozess-CPU-Zeit in Millisekunden bei 6 / 60 Schritten. Lokales Nachlernen 3,25 / 3,58, Zuordnung einschließlich Dekodieren 2,94 / 3,58, Ridge 2,85 / 3,21, Spendertraining zusätzlich 3,44 / 3,58. Die gemeinsame Zugangsfunktion benötigt einmal je Aufteilung im Median 49,30 ms. Die Zuordnung verfehlt beim größeren Abstand die Zeitbedingung um weniger als eine Mikrosekunde. Die Messung in fester Reihenfolge erlaubt keine belastbare Aussage über so kleine Zeitunterschiede. Keine Messung von Netztransfer, Energie oder maximalem Arbeitsspeicher. Ein Aufruf über 900 Fälle mit dem angepassten Kopf kostet im Median 2,94 / 2,63 ms CPU. Einschließlich isoliertem Prozessstart und Dateiaufbau vergehen 142 / 158 ms. Alle 360 isolierten Neustarts über sechs Arme reproduzieren die vollständigen Wahrscheinlichkeiten exakt. Der Kindprozess erhält nur vier Inferenzmodule, den jeweiligen Empfängerstand und die Prüfmerkmale.

## Welche Fehlerquelle lohnt weitere Arbeit?

Explorative Zusatzprobe nach Auswertung der Hauptmessung. Für die 40 Linien mit echter Drift wurden Spender, Empfänger, lokal 200 und Zuordnung anhand ihrer Modellprüfsummen reproduziert. Weitere 160 isolierte Neustarts prüfen die unveränderte Basis und die drei immer eingeschalteten Köpfe. Erst bei der Auswertung werden Basis und jeweiliger Kopf anhand der ursprünglichen Aktivierung oder der bekannten Stimmenidentität ausgewählt.

| Richtige Ziele bei 6 / 60 Schritten | Gelernte Zuständigkeit | Nur fremde Stimmen sperren | Alle und nur die Zielstimmen aktivieren |
|---|---:|---:|---:|
| Geschätzte Zuordnung | 3627 / 3554 | 3627 / 3554 | 3693 / 3601 |
| Bekannte Vorzeichen und Positionen | 3627 / 3555 | 3627 / 3555 | 3693 / 3602 |
| Lokal 200 | 3635 / 3589 | 3635 / 3589 | 3702 / 3646 |

**Zuordnung.** Die korrekte historische Position behebt höchstens einen fehlenden Zieltreffer in der Summe. Auch die Zahl der Seitenverluste bleibt gleich. Nach dem Weiterlernen kann eine vormals korrespondierende Einheit eine andere Funktion haben. Die bekannte Umordnung ist daher keine Garantie für die bestmögliche Übersetzung.

**Zuständigkeit.** Das Sperren fremder Stimmen verhindert konstruktiv sämtliche Seitenverluste und nimmt auch die Seitengewinne zurück. Unter den 636 zunächst nicht erreichten Zielen führt das erzwungene Einschalten bei geschätzter Zuordnung zu 73 / 55 zusätzlichen Treffern bei 7 / 8 neuen Fehlern. Selbst diese ideale Stimmenkenntnis lässt einen Rückstand gegenüber lokal 200. Die beiden künstlichen Eingriffe benötigen Wissen über die Prüfung und kommen für den Betrieb nicht infrage. Als Nächstes lohnt ein lernbarer Schutz für Stimmen außerhalb der alten Reserve und ein Vergleich der tatsächlich erzeugten Ausgaben statt allein der Positionen. Die ursprüngliche Entscheidung bleibt unverändert.

## Nachbau

Projektwurzel mit AY-Daten einschließlich der von der gemeinsamen Ladefunktion verlangten digits.npz. Bildmerkmale und BM-Modell werden im Versuch nicht verwendet. Frische Ausgabepfade wählen. Die Skripte überschreiben keine Dateien.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=src:scripts:tests
unset OPENBLAS_CORETYPE NPY_DISABLE_CPU_FEATURES
python scripts/lineage11bq.py
python scripts/diagnose11bq.py
python -m unittest test_siblings11bo test_capsule11bo test_lineage11bq
```

Der dokumentierte Lauf verwendete mit `--out` jeweils die oben verlinkten Dateien, die zweite Messung mit `--source` die erste. Python 3.12.16, NumPy 2.3.5. Hauptmessung in 71,58 Sekunden. 12 Tests in 0,905 Sekunden bestanden, keine Fehler, Auslassungen oder Warnungen. Der erste kleine Entwicklungsdurchlauf brach vor der Auswertung ab, da die Trainingsfunktion Modell und Statistik gemeinsam zurückgibt. Nach getrennter Übernahme beider Werte bestand der kleine Lauf einschließlich 18 Neustarts, danach die vollständigen Messungen. Zeiten sind umgebungsabhängig.
