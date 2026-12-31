# PT11LC · Dieselbe Zustimmung mit weniger Bildrechnungen

Vor der Auswertung festgelegt. Bildteil von [LB](BACKLOG.md). [KE](PT11KE_RESULTS.md) und [KP](PT11KP_RESULTS.md) verwendeten dieselben Prüfpositionen. Die ursprünglichen Testbilder sind vollständig vergeben. Dieser Versuch reserviert eigene Prüfungen aus dem bislang nicht für Unterricht oder Prüfung gezogenen Teil der ursprünglichen Trainingsdateien. Er ist kein Ergebnis auf dem offiziellen Testsplit.

1. **Material.** [Originale, Prüfsummen, 14×14-Kodierung und Lizenzhinweise wie JI](COURSE11JI.md#eingaben-und-unabhängigkeit). Fashion-MNIST von Zalando, Xiao, Rasul und Vollgraf, MIT. [KMNIST](https://doi.org/10.20676/00000341) von CODH auf Basis des Kuzushiji Dataset von NIJL und anderen, CC BY-SA 4.0. Nur Zahlen und Prüfsummen archivieren. Keine Bilder ausliefern.
2. **Sperren.** Je Klasse 6.000 bereinigte Trainingsplätze in Originalreihenfolge verlangen. Die ersten 1.000 vorsorglich sperren. Alle in der Tabelle genannten Ziehungen auf ihren ursprünglichen Grundmengen wiederholen, einschließlich ungenutzter Plätze. Pro Klasse k und Start s mit Python `Random(f'{Präfix}-{s}-{k}').sample(..., Anzahl)`. Je acht fortlaufende Starts ab dem angegebenen Fashion-Wert, KMNIST jeweils acht höher. KP hat nur eine gemeinsame Ziehung pro Bestand und Klasse.

| Versuch | Präfix | Fashion ab | Grundmenge ab | Anzahl je Ziehung |
|---|---|---:|---:|---:|
| JI | jd | 27624 | 1000 | 93 |
| JJ | jd | 27648 | 1000 | 93 |
| JM | jg | 27708 | 0 | 83 |
| JN | jh | 27732 | 1000 | 93 |
| JR | jr | 27824 | 0 | 83 |
| KB | kb | 28008 | 0 | 83 |
| KE | ke | 28032 | 0 | 83 |
| KP | kp | 28208 | 0 | 760 |

3. **Neue Schulen.** Aus den verbleibenden Plätzen je Klasse mit `Random(f'lc-{name}-{k}').sample(...,1560)` acht Blöcke zu 195 ziehen. Je Block die ersten 95 für KP-Unterricht, dann 100 für die Prüfung. 8.000 unterschiedliche Prüfungen je Bestand. Auch Geber- und Schülerbilder sind über die acht Schulen getrennt. Bei gleicher kodierter Eingabe, unvollständiger Sperre oder fehlender Klasse abbrechen. Die Sperre bezieht sich auf diese dokumentierten Versuche und erkennt keine bloß ähnlichen Abbildungen.
4. **Identische Lehre.** [KP](PT11KP_PLAN.md) mit Gebern auf je 24 eigenen Bildern pro Klasse, drei lokalen Startbildern und 20 weiteren zur Auswahl der zehn häufigsten Verwechslungen. Beide Geber erhalten dieselbe Paarliste. Sechs weitere Chargen zu je vier lokalen Bildern pro Klasse, vor Rückmeldung beide Alternativen festschreiben. Alle Regeln werden am revidierten Eigenkopf mit 47 Bildern je Klasse beurteilt. Die Lernregel bleibt unverändert. Kein Lernen aus der Prüfung.
5. **Hauptversuch.** Das erste Duell nur bei bestelltem Paar mit beiden Zeilen auswerten. Im zweiten Duell um Platz drei die erste Einzelstimme nur bei vorhandenem Paar auswerten, die zweite nur bei Zustimmung der ersten. Gleichstand bevorzugt die kleinere Klasse. Für Erfolg muss jede Antwort der dichten Zustimmung entsprechen und der Weg in jeder Schule weniger Skalarprodukte als die kompakte Zweierwahl und die dichte Zustimmung ausführen. Die Einzelbanken bleiben gespeichert. Keine Aussage über Laufzeit.
6. **Vergleiche.** Gegen lokal und die kompakte Zweierwahl Treffer, Reparaturen und Schäden erfassen. Nutzen der Zustimmung nur bei mehr Treffern als beide und mindestens fünf Schulsiegen gegen beide je Bestand. Die feste KP-Lernregel separat gegen Zustimmung, Zweier- und Dreierwahl nach den Erfolgskriterien von KP prüfen. Keine Neuwahl nach Sichtung.
7. **Kosten und Prüfung.** Bestellung, Bildverwendungen, Speicher je einsatzfähigem Kopf und tatsächlich ausgeführte Zeilen getrennt erfassen. Die isolierte KP-Gegenrechnung und die dichten Kontrollen sind zusätzliche Laborarbeit. Die bedarfsweise Zustimmung braucht keine KP-Rückmeldung. Entzug beider Quellen muss den Eigenkopf bytegenau herstellen. [Nachrechnung](evidence/pt11/peer11kx/check_lc.py) ab den vier Originaldateien je Bestand mit unabhängiger Regression, Antwortvergleich und Kostenprüfung. Keine Aktivierung im Kern.

```bash
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -W error -m unittest discover -s tests -p test_images11lc.py
python -B -W error scripts/images11lc.py "$IMAGES" > "$RESULT"
python -I -B -W error docs/evidence/pt11/peer11kx/check_lc.py "$RESULT" "$IMAGES"
```
