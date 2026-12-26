# BJ1 · Vier Wiederholungen bei unverändertem Budget

**Keine Übernahme.** Nach dem [Vorabplan](REPLAY11BJ_PLAN.md) erkannte die automatische Auswahl bei allen 16 Wiederholungen einen tatsächlich falsch zugeordneten Lernfall. Die feste Auswahl traf zwei solche Fälle. Trotzdem erhielten beide Verfahren genauso viele frühere Treffer wie ohne Wiederholung. Im letzten Fach gingen gegenüber der Kontrolle drei Treffer verloren. Der Vergleich ist wenig trennscharf, weil ohne Wiederholung nur ein früherer Treffer verloren ging.

Je Spalte 384 Prüfungen über die vier BF1-Starts. Die zweite Zahl in Klammern gibt an, wie viele beim jeweiligen Fachabschluss richtige frühere Fälle am Ende falsch waren. Jede Zeile verändert nur eine Einstellung gegenüber dem Ausgangspunkt.

| Einstellung | Ohne Wiederholung | Vier feste | Vier nach Fehlerwahl |
|---|---:|---:|---:|
| Rang 12, Lernrate 0,25, Float64 | 263 (1) | 260 (1) | 260 (1) |
| Rang 4 | 260 (1) | 257 (1) | 257 (1) |
| Lernrate 0,125 | 259 (1) | 258 (1) | 261 (1) |
| Lernrate 0,5 | 269 (6) | 266 (7) | 266 (6) |
| Float32 nur bei Speicherung | 263 (1) | 260 (1) | 260 (1) |
| Float32 nur bei Rechnung | 263 (1) | 260 (1) | 260 (1) |

**Ausgangseinstellung.** Ohne Wiederholung 67/64/66/66 Treffer, beide Alternativen 67/62/65/66. Die erste Gruppe war im Lernmaterial jedes Mal die schwächere der beiden frühen Gruppen. Alle Verfahren erreichten dort zusammen 106 von 128 Treffern. Der einzige verzögerte Verlust bei Start 12103 betraf einen nach BB richtig hinzugewonnenen Fall. Im letzten Fach stehen 81 von 128 Treffern ohne Wiederholung jeweils 78 mit Wiederholung gegenüber. Von den ursprünglich richtigen BB-Fällen ging ohne Wiederholung keiner verloren, mit Wiederholung jeweils zwei.

**Aufwand.** Pro Arm und Start 96 zugängliche Lernfälle, 192 Fallbewertungen für die Auswahl und 96 Updates. Ohne Wiederholung werden alle Fälle trainiert. Mit Wiederholung sind es 92 verschiedene Fälle und drei Wiederholungen aus dem ersten sowie eine aus dem zweiten Fach. Der Vergleich misst den Tausch von Übungsplätzen. Die Auswahl ist eine vorgegebene Abstandsregel auf den gelernten Gewichten. Die Lernenden wählen keine eigene Strategie. Die nach einem anderen Schema erneut berechneten BF1-Schritte ohne Wiederholung stimmen innerhalb der Toleranz mit BF1 überein. Alle 72 Endmodelle reproduzierten nach isoliertem Neustart sämtliche erzwungenen Routen und Rechenwerte.

**Grenzen.** 1.200 gespeicherte Faktorwerte benötigen 9.600 Byte in Float64 oder 4.800 Byte in Float32. Bei Rang vier sind es 400 Werte und 3.200 Byte in Float64. Das sind Rohdaten ohne Eltern, Hilfszustände und Laufzeitumgebung. Die gleiche Trefferzahl bei veränderter Präzision gilt für diese CPU-Probe. Lernrate 0,5 brachte mehr Gesamttreffer bei mehr früheren Verlusten. Keine neue Parameterwahl auf den Diagnosefällen. Vor längeren Läufen bleiben auf Strix Halo Laufzeit, Speichermaximum und Ertrag pro Update mit echten Blockgrößen zu messen.

## Nachbau

```bash
PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 python -B -m unittest discover -s tests -p test_replay11bj.py -v
PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 python -B scripts/study11bj.py
```

Linux-CPU, Python 3.12.16, NumPy 2.3.5. Fünf Tests in 0,10 s bestanden. Gesamtmessung um Import und Aufruf von `run()` mit `time.monotonic()` in 10,64 s, maximaler residenter Hauptprozessspeicher laut `resource.getrusage(resource.RUSAGE_SELF).ru_maxrss` 37.452 KiB. Kein Vergleich von Wandzeiten der Einzelarme. Keine ausgelassenen Tests.
