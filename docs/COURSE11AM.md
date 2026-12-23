# PT11AM · Daten, Unterricht und Wiederholung

23. Dezember 2026 · [Messplan](PT11AM_PLAN.md) · [Lernverfahren](SELF11AM.md) · [Ergebnisse](PT11AM_RESULTS.md) · [Evidenz](evidence/pt11/experience11am/)

## Material

- B. Barshan und K. Altun, [Daily and Sports Activities](https://doi.org/10.24432/C5C59F), UCI, 2010, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Aus den [Originalmessungen](https://archive.ics.uci.edu/dataset/256/daily+and+sports+activities) werden je fünf Sekunden mit 125 Messpunkten auf drei Beschleunigungs- und drei Drehachsen genutzt. Aus Mittelwert, Streuung, Differenzen, Extrema, Spektrum und zeitlichen Teilmitteln entstehen normalisierte Merkmale. Keine Aussage über die Gesundheit der Personen.
- Han Xiao, Kashif Rasul und Roland Vollgraf, [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist), Zalando Research. Neue eindeutige Bilder aus den Klassen 0, 2, 3, 4, 6 und 8. Alle in PT11AL verwendeten Bildinhalte sind per SHA-256 ausgeschlossen. Mittelung auf 14 × 14 Werte. Derselbe Datensatz ist keine unabhängige Bilddomäne.
- [TriFinger](https://people.tuebingen.mpg.de/mpi-is-software/data/rrc2020/), Real Robot Challenge 2020, Bauer, Widmaier und Kollegen, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). [Auswahl der zwölf Jobs](COURSE11AL.md) unverändert. [MOT16 und EPFL IXMAS](VIDEO11AJ.md) wie in den vorigen Versuchen. Wiederverwendete Aufnahmen prüfen Verfahrensänderungen. Die Rohmedien liegen außerhalb des Repositories.

[Aufbereitung](../scripts/material11am.py) mit Archivprüfsummen und einem Manifest der tatsächlich benutzten Belege. Für den Methodenerwerb ausschließlich Rumpf und Aktivitäten 2, 4, 6, 10, 15, 17. Im Ziel Aktivitäten 1, 3, 5, 9, 12, 19. Zeitfenster beginnen je Aktivität bei Segment 1, 21 und 41 für Rumpf, rechten Arm und rechtes Bein. Pro Person und Aktivität werden höchstens 16 aufeinanderfolgende Segmente genutzt. Die Kanäle sind zeitlich getrennt, stammen aber von denselben Personen. Personen 1–4 liefern Übungsmaterial, 5–6 die Kalibrierung, 7–8 ausschließlich die Prüfung. Für den Methodenerwerb gibt es keinen Zugriff auf die Prüfpersonen.

Je Zielfach 384 Lehrbeispiele, 48 für den Fortschritt, 96 für Beziehungen oder die getrennte Entscheidungserhebung und 192 für die Prüfung. Bei Bildern liegen die ersten drei Teile in der Lehrdatei, die Prüfungen in der Testdatei. Pro Quelle 384 Lehrbeispiele und 144 zur Messung von Übungsfolgen. Alle Eingaben werden einzeln normalisiert und auf 512 Werte aufgefüllt.

## Langer Lehrgang und Beziehungen

[Vier Linien](../scripts/course11am.py) mit den Startwerten 16521, 16522, 17521 und 17522. [Fünf Varianten](COURSE11AL.md) verwenden getrennte, gemeinsame, nach Fehler oder Lerngewinn zugeteilte Gewichte und eine erweiterte Reserve. Vier Varianten haben je 50.304 Bankparameter, die Reserve 75.456. Je 64 Runden mit drei Fächern, danach dreimal 48 Runden mit je einem pausierenden Fach. Die Reihenfolge der Pausen ist Arm, Bild, Bein. Das ergibt je 480 Fachblöcke, 2.400 Aktualisierungen und 112.680 Beispielkontakte. Der Nachweis vergleicht auch die Zustände des Optimierers nach Neustarts. Beim Widerruf entfallen alle 16 Armfenster der ersten Person und Tätigkeit. Ein vollständiger Neuaufbau mit bereinigtem Index muss denselben Zustand wie die gefilterte Wiederholung liefern. Die 20 Hauptkurse, ihre Kontrollwiederholungen und die kürzeren Versuche zum Selbstlernen sind getrennte Versuche.

Die [Beziehungsfragen](../src/vibeweights/bridges11am.py) verwenden die künstlichen Ordnungen und Gruppen aus [PT11AL](../src/vibeweights/bridges11al.py). Hinzu kommt eine bedingte Umkehrung der Reihenfolge je nach Gruppenzugehörigkeit. Quelle ist Bild–Arm, Ziel Arm–Bein. Lehr- und Prüfpaare haben disjunkte Klassenkombinationen im Ziel. Je Frageart 128 positive und 128 negative Fälle durch klassenweises Durchmischen und nötigenfalls Wiederholung. Die Zahl verschiedener Indizes steht pro Zeile in der Evidenz. Es gibt keine 4.096 unabhängigen Versuchspersonen.

Vier identische Startfragen, danach Vergleich von Unsicherheit, Vernetzung und Kombination. Die Kombination teilt den regularisierten Vernetzungswert durch 0,15 plus den Betrag des Entscheidungsscores. Sie wird auch mit einem Vorwissen aus 16 zusätzlich bezahlten Quellantworten ausgeführt. Die Leser für die Aufgabentypen sind vorgegeben. Korrekte Benennung der Eingaben ist eine zusätzliche Referenz ohne Wahrnehmungsfehler. Sie wird nur beim ersten Prüfzeitpunkt gemessen.

Die Kurven enthalten für 8, 16, 32, 64 und 128 Antworten den ersten Stand, die drei Pausenenden und den Neuaufbau nach Entzug einschließlich neu erlernter Beziehungen. Für die dauerhafte Schwelle müssen ab dem betreffenden Budget alle verbleibenden Werte mindestens 192 von 256 erreichen. Die Ersparnis gilt nur bei gemeinsamer dauerhafter Überschreitung und mindestens ebenso vielen dauerhaften Erfolgen. Die Summen für gemeinsam bestandene Fälle sind bei leerer Schnittmenge keine Kostenmessung.

## Wiederholung und Prüfung

Die [Workflows](../.github/workflows/) mit Präfix `pt11am-` dokumentieren Datenadressen, Versionsstände und die konkreten Befehle auf Ubuntu mit Python 3.12. Datenzugriffe benötigen Netzwerk. Die vier Teilaufträge verwenden die Nummern 0 bis 3. Für einen Durchlauf des Methodentransfers nach Bereitstellung der Archive im Arbeitsverzeichnis gelten beispielsweise folgende Befehle.

```bash
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python scripts/lesson11am.py acquire 0 weights.json
python scripts/lesson11am.py evaluate 0 weights.json
python scripts/repeat11am.py 0
python scripts/pause11am.py 0
python scripts/self11am.py 0
```

Die übrigen Versuche sind in [Objektlage](OBJECT11AM.md), [Beobachtung](OBSERVATION11AM.md) und [Verdichtung](SWITCH11AM.md) beschrieben. Die standardisierten Zeilen beginnen mit `PT11AM`, einer Kennung und einem JSON-Objekt. Pro Startwert werden ACQUIRE als recipe, EVALUATE als lesson, SELF als self, COURSE als course und SWITCH als switch abgelegt. STEP wird je Startwert in zeitlicher Reihenfolge als steps gesammelt. ROLE, REPEAT, OMIT, TRACK, ASK und OBJECT bilden jeweils Listen in roles, repeat, omit, track, ask und object. Die Zusammenfassung entsteht aus diesen Dateien. Neu erzeugte Daten zuerst in einer getrennten Arbeitskopie vergleichen.

```bash
python -m unittest discover -s tests -p 'test_*11am.py'
python tests/audit11am.py
```

Die [unabhängige Nachrechnung](../tests/audit11am.py) benötigt nur die Standardbibliothek und die archivierten Daten. Sie vergleicht auch die Schutzwerte mit PT11AL und PT11AF. Mit `--write` wird die Zusammenfassung neu geschrieben. Der [Gesamttest](../.github/workflows/pt11am-check.yml) führt zusätzlich alle PT11-Tests aus. Der Audit prüft die archivierten Messungen. Für eine neue Erhebung müssen die jeweiligen Datenläufe ausgeführt werden.
