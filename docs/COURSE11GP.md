# PT11GP bis GY · Zehn Entwicklungsstufen im Überblick

[Ausgang](https://github.com/Griggelor/VibeWeights/commit/37556d24da9bc2858c8bc7046377187dab582acd) · [Geprüfter Code](https://github.com/Griggelor/VibeWeights/commit/253382cf0f0d6f7710f579ad65622278ced4b4b1) · [Messarchiv](https://github.com/Griggelor/VibeWeights/commit/d3fd2c294a09107e1d7d13236bb986ea77c6ac6f) · [Pläne und Prüfsummen](evidence/pt11/selection11gp/index.json) · [Gegenproben](PT11GP_REVIEW.md) · [Nächste Schritte](BACKLOG.md#nächste-arbeitspakete)

**Der Empfänger lernt aus den Folgen seiner eigenen Entscheidungen, wie stark er fremde Gewichtszeilen verwenden soll.** Bei einer gemeinsam falschen Regel zweier Geber löst der gelernte lineare Kopf nach weiterer eigener Lehre 3.672 von 6.144 Dreieraufträgen. Die feste Gewichtung schafft 3.441, einfaches Mitteln 1.947. Das Ergebnis gilt für den numerischen Versuch. In einer Zusatzprüfung mit völlig unabhängigem Wissen löst der gelernte Kopf 917 von 3.072, gezielter lokaler Unterricht 1.244. Ein Empfänger muss zusätzlich lernen, wann er fremdes Wissen überhaupt kaufen sollte.

**Der Aufwand vor dem Kauf entscheidet mit.** Über acht fremde Zeilen kann die gelernte Mischung erst nach dem Kauf verfügen. Vorabkontrollen kosten Lerngelegenheiten. In der kleinen FT-Sprachumgebung schneidet die selbst gewählte Vorprüfung schlechter ab als die Wahl ohne diese Option. Eine gemeinsame Zuteilung von Lehrmitteln zwischen vier Werkstätten löst zwar ihr mathematisches Optimierungsproblem, ihre Schätzungen reichen für einen verlässlichen Vorteil gegenüber einer einfachen Aufteilung noch nicht.

## Was entwickelt wurde

| Stufe | Fähigkeit der Arbeitskopie | Messergebnis und Grenze |
|---|---|---|
| [GP](PT11GP_RESULTS.md) mit [Nachprüfung GP2](PT11GP2_RESULTS.md) | Zwischen Probe, Lehre, Import und Verzicht wählen. Nach dem Kauf Beiträge anhand vorheriger Anwendungen gewichten | Vorprüfung bei passenden Gebern 689 vollständige Aufträge hinter Mitteln. Die erlernte Mischung schlägt alle sechs Kontrollen in vier unterrichteten Lagen, bei neuen Fehlerarten nur in einer von drei |
| [GQ](PT11GQ_RESULTS.md) | Den Mehrwert einer späten Frage gegenüber der verfügbaren Antwort lernen und Mittel optional neu verteilen | +76 und +399 Nettopunkte gegenüber Festhalten. Gegen flexible Auswahl ohne Korrektur erst +217, dann −135 |
| [GR](PT11GR_RESULTS.md) | Nach verspäteten Urteilen für Nachfrage, Sicht und Verlässlichkeit getrennt entscheiden, wie lange Erfahrung zählt | Kombinierter Wechsel +102 Nettopunkte gegen den festen Stand, ohne die zwei besten Starts −87 |
| [GS](PT11GS_RESULTS.md) | In der FT-Umgebung den Wert einer Prüfung und die spätere Übernahme getrennt lernen | +359 Treffer zum lokalen Eingang. Die Wahl ohne Prüfoption liegt 26 Treffer höher und kostet 122 Einheiten weniger |
| [GT](PT11GT_RESULTS.md) | Unbekannte Reihenfolge und Vorzeichen gemeinsamer Merkmale aus sechs bezahlten Antworten bestimmen | 1.813 von 3.072 Aufträgen gegenüber 1.221 mit zufälligen Messungen. Voraussetzung ist eine gemeinsame signierte Permutation mit zugänglicher Messschnittstelle |
| [GU](PT11GU_RESULTS.md) | Bei gleichem beobachtetem Ertrag fehlende Urteile von Qualitätsverlust unterscheiden | Die Eingangsangabe bringt 733 zusätzliche Treffer. Eine feste kurze Rückschau erreicht 235 weitere |
| [GV](PT11GV_RESULTS.md) | Seltene Quellen getrennt verfolgen und unbekannte Angebote gezielt erproben | Eine verpflichtende seltene Probe kostet 778 Nettopunkte. Die Gruppen getrennt zu bewerten hilft bei gegensätzlichen Quellen |
| [GW](PT11GW_RESULTS.md) | Zuständigkeiten von vier fortlernenden Linien nach bezahlter Erprobung neu vergeben und abgelaufene Beiträge entfernen | Bei Rollenwechsel 2.400 von 6.144 vollständigen Aufträgen. Reine lokale Lehre löst 3.606. Eine starre Einzelrolle schadet mehrfach begabten Linien |
| [GX](PT11GX_RESULTS.md) | Zahlungsbeleg, Zuständigkeit und spätere Lernrechte über einen lokalen Prozessabbruch erhalten | 116 Übergänge, vier Prozessabbrüche, 32 korrekte Ablehnungen, 170 bezahlte Einheiten. Keine verteilte Abrechnung |
| [GY](PT11GY_RESULTS.md) | Lerngelegenheiten vor Zahlung zwischen privaten Empfängern neu zuweisen und einmalig einlösen | Gegen gleiche Aufteilung −44 und +5 Treffer. Eigene Lehre mit derselben Einzelzahlung liegt 60 bzw. 32 Treffer zurück |

Der Projektinitiator hat den Auftrag zur eigenständigen Entwicklung und selektiven Gewichtsassimilation gegeben. ChatGPT hat die Versuche, Ausgangsmerkmale, Kosten und Vergleichswege entworfen. Die Arbeitskopien haben je nach Versuch Gewichte, Ertragskorrekturen und die Beurteilung eigener Optionen aus den zugelassenen Rückmeldungen gelernt. Die Rechenregeln für Ausrichtung, Reservierung und Buchung sind programmiert. Die aktive Population, der Weltbildkern und die optionale Cale-Anbindung blieben unverändert.

GP2 und der Belastungstest gehören zur ersten Stufe. Die Nachprüfung von GQ gehört zur zweiten. Das Archiv enthält je Versuch den Planstand vor seiner Messung. Die Nachprüfungen entstanden nach Kenntnis der jeweiligen Erstbefunde. Starts innerhalb einer Lage sind die Vergleichseinheiten. Wiederholungen mit identischen Eingaben prüfen Reproduzierbarkeit. Sie vergrößern die Stichprobe nicht.

## Nachbau

Aus einem vollständigen Checkout des Forschungszweigs in Bash starten. Die getrennten Prüfer verwenden nur die Python-Standardbibliothek und beziehen frühere archivierte Versuche ein. Der dritte Befehl zählt in GP2 auch die vorher gelösten und anschließend verlorenen Aufträge.

```bash
d=docs/evidence/pt11/selection11gp
python -B -I -S -W error "$d/verify.py"
python -B -I -S -O -W error "$d/verify.py"
python -B -I -S -W error "$d/compare_gp2.py"
```

Der vollständige Nachbau startet bis zu vier Versuche parallel und vergleicht die Ausgabe mit den abgelegten Bytes. Getestet mit Python 3.12.16 und NumPy 2.3.5. Für die gesamte PT11-Regression zusätzlich die Bild- und Videoabhängigkeiten des [Workflows](../.github/workflows/pt11bc-check.yml) installieren. Studio benötigt das dort benannte frühere Artefakt.

```bash
export PYTHONPATH=src:scripts:tests PYTHONUTF8=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
d=docs/evidence/pt11/selection11gp
python -B -W error "$d/reproduce.py"
python -B -W error -m unittest $(cat "$d/regression.txt")
python -B -m unittest discover -s tests -p 'test_*11*.py'
```

Zur Eingrenzung sind einzelne Versuche wählbar, etwa `python -B -W error docs/evidence/pt11/selection11gp/reproduce.py fusion11gp2 stress11gp2`. Der Zusatzversuch bindet die archivierten Gewichte über die Prüfsumme des ersten Laufs. GY bindet ebenso das GS-Lernprodukt.

## Prüfstand

| Prüfung | Beobachtung |
|---|---|
| [GitHub-Zwischenstand](https://github.com/Griggelor/VibeWeights/actions/runs/52628070427) | 2.518 PT11-Tests in 150,885 s. Studio erfolgreich |
| [Integrierter Stand](https://github.com/Griggelor/VibeWeights/actions/runs/52629438942) | 2.549 PT11-Tests in 241,311 s. Zusätzlich sieben Studio- und drei Browsertests sowie der Abgleich der früheren Lernwege erfolgreich |
| Neue lokale Testmodule | 69 Tests regulär in 10,687 s und mit Optimierung in 22,673 s. Warnungen als Fehler |
| [Lokaler Bestand](evidence/pt11/selection11gp/regression.txt) | 289 Module mit 1.575 Tests in zwei Läufen. 1.571 in 263,445 s und die vier GW-Tests in 1,488 s. Die neuen Tests sind enthalten. Überschneidung mit GitHub |
| Nachbau | Alle 13 Messdateien bytegleich. Die nach den Gegenproben betroffenen Wege wurden nochmals erzeugt. Laufzeiten hängen von paralleler Last ab |
| Getrennte Nachrechnungen | Regulär 174,920 s, mit Optimierung 150,710 s. Alle 13 Messdateien geprüft |

Der Download des Studio-Artefakts meldet weiterhin den veralteten Node-Aufruf `Buffer()`. Die Studio- und Browserprüfungen liefen vollständig. Keine Messung auf Strix Halo, keine neuen externen Modellgewichte. [Übergabe für den nächsten Chat](MODULAR_COMPETENCE_TRANSFER.md#einstieg-für-den-nächsten-chat).
