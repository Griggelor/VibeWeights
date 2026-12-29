# PT11GG2 · Welche Folge verrät die bessere Frage?

[Vorabplan](PT11GG2_PLAN.md) · [Kopf](../src/vibeweights/partial11gg2.py) · [FT-Lauf](../scripts/partial11gg2.py) · [Tests](../tests/test_partial11gg2.py) · [Gegenproben](../tests/test_guard11gg2.py) · [Messwerte und Gewichte](evidence/pt11/social11gf/partial11gg2.json) · [Nachrechnung](evidence/pt11/social11gf/verify_gg2.py)

**Bei halber Sicht gelingt das Ziel nur mit geänderten Mengen.** Der gelernte Kopf gewinnt dabei 82 bzw. 136 richtige Anwendungen gegenüber der [GD-Stimme](PT11GD_RESULTS.md). Gegen die geglätteten Mittel verliert er bei alten Mengen 65 Treffer, gewinnt bei geänderten Mengen 63. Keine Aktivierung.

| Menge und Sicht | GD | Erweiterte Stimme | Summe | Mittel | Geglättet | Gelernt | Davon sichtbar |
|---|---:|---:|---:|---:|---:|---:|---:|
| Alt, vollständig | 2.079 | 2.079 | 1.849 | 1.937 | 1.953 | 2.077 | 2.077 |
| Alt, halb | 1.655 | 1.655 | 1.764 | 1.786 | 1.802 | 1.737 | 853 |
| Geändert, vollständig | 2.421 | 2.869 | 2.762 | 2.871 | 2.911 | 2.975 | 2.975 |
| Geändert, halb | 2.725 | 2.758 | 2.687 | 2.776 | 2.798 | 2.861 | 1.408 |

Je Zeile 128 gepaarte Starts, 24 eigene Fragen, acht Prüfentscheidungen pro Start und Arm. Die letzte Spalte zeigt den sichtbaren Anteil der gelernten Treffer als Anzahl. Keine falschen Zusagen. Bei geänderten Mengen kommen mehr Anwendungen vor. Die Treffer sind nur innerhalb einer Zeile vergleichbar. Gegen die Glättung bei halber Sicht gewinnt der Kopf 44 Starts und verliert 54 mit einer Spannweite von −11 bis +12 bei alten Mengen. Geändert sind es 39 Siege und 23 Niederlagen bei −13 bis +8. Bei vollständiger Sicht und alten Mengen liegen nur zwei Starts über und zwei unter der GD-Stimme.

## Was wird gelernt?

Eigenständiges Lernen ist das Ziel des Projektinitiators. ChatGPT hat den FT-Versuch, die Auswahl der Merkmale und die Kontrollen entworfen. Bei voller Sicht brachte die häufigere Aussage bisher genau drei Verwendungen, die andere eine. Nun sind es in zwei Bedingungen vier oder fünf bzw. eins bis drei, mit Wiederholung der vorgegebenen FT-Formulierungen. Die Verdeckung lässt einzelne erfolgreiche Anwendungen unabhängig mit Wahrscheinlichkeit ½ entfallen. So kann selbst ein sichtbarer Treffer zu einer häufigen Aussage gehören. Die unveränderte GD-Regel wertet nur eins und drei, die erweiterte Stimme zusätzlich vier und fünf wie drei. Die geglättete Kontrolle ergänzt je Aktion zwei Beobachtungen zum mittleren sichtbaren Ertrag aller Tätigkeiten.

Aus 192 getrennten Starts mit vier Bedingungen lernt eine Ridge-Regression zwölf Koeffizienten. Für jede sichtbare Anzahl von null bis fünf zählt sie die Differenz der Beobachtungszahlen beider Fragen, zusätzlich normiert durch eins plus Stichprobengröße. Die Merkmale sind auf Sechzigstel gerundet. Bei gleichverteilten Zufallsfragen schätzt die Zielgröße \(s(2r-2)\) die Differenz der sichtbaren Erträge. Dabei steht \(s\) für das Vorzeichen der Frage und \(r\) für den sichtbaren Ertrag. Strafgewicht acht. 49.152 Lehrkontakte. Dieselben bezahlten Zielentscheidungen werden mit den Zwischenständen nach acht, 16 und 24 eigenen Fragen kombiniert. Keine Labels der ungewählten Frage und keine Information über Verdeckung oder Mengen am Eingang des Kopfes.

Bei halber Sicht entwickeln sich die Treffer bei alten Mengen von 1.605 über 1.644 auf 1.737, bei neuen Mengen von 2.662 über 2.765 auf 2.861. Im letzten Schritt gewinnt der Kopf 277 bzw. 465 Anwendungen und verliert 184 bzw. 369. Vom ersten bis zum letzten Stand wechseln 282 bzw. 284 der je 1.024 Fragen. [GK](PT11GK_PLAN.md) verteilt den eigenen Unterricht bei unverändertem Kopf, [GN](PT11GN_PLAN.md) lernt zeitlich begrenzte Korrekturen.

## Prüfpfad

Der Host stellt eine FT-Frage an zwei simulierte Stimmen. Er wendet die Antwort auf alle späteren Aussagen an und verdeckt erst danach Treffer für den Lernenden. Nur die verdichteten Gewichte und sichtbaren Hinweise gehen an die isolierte Anwendung, einmal gemeinsam und einmal für den Kandidaten allein. Danach wird bei identischen Entscheidungen zu demselben Vorgang nur eine FT-Auswertung ausgeführt und allen betreffenden Armen zugerechnet. Acht Prüfentscheidungen kosten je Arm und Zwischenstand 16 Kontakte. Für insgesamt 73.728 Entscheidungen entsprechen 147.456 verrechneten Kontakten 14.304 tatsächlich ausgeführten Prüfstimmen. Je Vorgang und unterschiedlicher gewählter Aktion zählen zwei Stimmen. Der erste Lauf mit getrennter Ausführung aller Entscheidungen lieferte denselben Bericht.

Die erste Zusammenfassung gleicher Auswertungen brach ab, weil dieselbe Variable danach die Treffermenge statt der gespeicherten Ergebnisse enthielt. Ein Test vergleicht nun gegensätzliche und wiederholte Wahlen mit getrennter Ausführung. Unabhängige Gegenproben fanden negative oder boolesche Häufigkeiten und nicht boolesche Sichtmasken. Beide Grenzen werden vor der Berechnung geprüft. Die FH-Kontrollen in beiden Rollenbelegungen blieben erhalten. Keine Änderung von Population oder Kern.

| Nachweis | Ergebnis |
|---|---|
| Vollständige Einzelausführung | 100,816 s |
| Gemeinsame FT-Auswertung gleicher Wahlen | 26,027 s, identische Bytes |
| Standardbibliothek auch mit Optimierung | Exakte Koeffizienten, Entscheidungen, Anwendungen und Neustartprüfsummen bestätigt |

Neun Tests bestanden in 1,188 s ohne Warnungen, Auslassungen oder Abbruch.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F PYTHONHASHSEED=122
d=docs/evidence/pt11/social11gf
python -B -W error -m unittest test_partial11gg2 test_guard11gg2
python -B -W error scripts/partial11gg2.py | cmp "$d/partial11gg2.json" -
python -I -B -W error "$d/verify_gg2.py"
python -I -B -O -W error "$d/verify_gg2.py"
```

Jede Zeile enthält Start, Bedingung und drei Matrizen gemäß `steps`. Die Reihenfolge der Arme und Felder steht in `arms` und `fields`. Die vier Bits von `choices` kennzeichnen Freigabe statt Prüfung in der Reihenfolge Wartung, Betrieb, Diagnose und Einsatz, beginnend beim niedrigsten Bit. Gewinn und Verlust beziehen sich auf den vorherigen Zwischenstand.
