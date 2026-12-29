# PT11GF · Lohnt sich eine weitere Auskunft?

[Vorabplan](PT11GF_PLAN.md) · [Entscheider](../src/vibeweights/advice11gf.py) · [Versuch](../scripts/advice11gf.py) · [Ergebnisse](evidence/pt11/social11gf/advice11gf.json) · [Nachrechnung](evidence/pt11/social11gf/verify_gf.py)

**Die gelernte Auswahl gewinnt 313 Punkte gegen Nichtkauf. Die einfachere Reihenfolge nach Nutzen je Preis liegt 19 Punkte vor der gemeinsamen Auswahl.** Beide erreichen insgesamt dieselben Treffer- und Fehlerzahlen. Die einfache Regel gibt 279 Einheiten aus, die gemeinsame 298. Das Vorabziel ist verfehlt.

## Lernen und Anwendung

Der Projektinitiator verlangt selbstständige Auswahl bei geschützter Population. ChatGPT hat Ausfallverteilungen, sichtbare Hinweise, Preise, Handlungen und Schätzverfahren entworfen. Die Häufigkeiten entstehen aus 929 abgeschlossenen FG-Fällen der Starts 1000 bis 1031. Je Fall wurde zufällig eine noch bezahlbare Alternative gewählt. 477 Fälle blieben ohne Nachfrage. 242 Anfragen gingen an die dritte Quelle und 210 an die eigene. Darunter waren 28 bzw. 20 bezahlte Ausfälle. Der Kopf bekommt weder alternative Auskünfte noch Weltkennungen. Das spätere Urteil über die ursprüngliche Antwort ist auch bei eigener Enthaltung verfügbar.

- Für jedes Paar zugelassener Ersturteile und jede Risikoklasse zählt der Kopf gültige und ungültige Antworten. Je Nachfrageweg, Risikoklasse und tatsächlicher Gültigkeit lernt er die Verteilung von Zustimmung, Ablehnung und Ausfall. Je Zelle ein Vorabfall. Das Verfahren setzt voraus, dass die gekaufte Antwort bei gegebener Gültigkeit und Risikoklasse unabhängig von den Ersturteilen ist. Eine gemeinsame Fehlerursache kann diese Annahme verletzen.
- Der Simulator zieht einen sichtbaren Risikohinweis mit Wahrscheinlichkeit ⅓. Eine gemeinsame Störung trifft mit Hinweis in 21 Prozent, sonst in zwei Prozent der Fälle ein. Sie lässt beide Erststimmen irren und beeinflusst auch die dritte. Bei deklarierter Überschneidung der Herkunft lässt FG höchstens eine Erststimme zu. Die übrigen Quellenfehler, Verfügbarkeit und Nachfrage sind simuliert. Eigene Erkundung kostet eine Einheit sofort oder mit halber Verzögerung, vier sofort oder ist ausgeschlossen. Die dritte Quelle kostet eine, zwei oder vier Einheiten.
- Der Kopf schätzt die Nachfrage getrennt nach mindestens fünf oder weniger bisherigen Nutzungen. Ein Vorabfall mit sechs Nutzungen je Klasse. Die Freigabe erfordert Chancen von mindestens vier zu eins. Bei Ausfall bleibt die frühere Entscheidung gültig. Für eine verspätete Rückmeldung veranschlagt der Kopf die Hälfte des erwarteten Restwerts. Tatsächlich zählt bei ungerader Nutzung die größere Hälfte nach der Meldung. Die ganzzahlige Auswahl maximiert den geschätzten Zusatznutzen abzüglich Ausgaben bei einer Obergrenze von einer Einheit pro Fall im gesamten Start.

## Befund auf 32 neuen Starts

1.150 Prüffälle aus 1032 bis 1063 mit 7.258 Anwendungen, 190 abgewiesenen Überschneidungen und 101 gemeinsamen Störungen. Die Spalten rechts vergleichen den Hauptweg mit jeder Kontrolle. Der Nettowert ist richtig minus viermal falsch minus Ausgaben. „Ohne zwei“ lässt die zwei größten Startvorteile weg.

| Weg | Richtig | Falsch | Offen | Preis | Netto | Differenz | Ohne zwei | Siege / Niederlagen |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Gemeinsame Wahl | 5.233 | 138 | 1.887 | 298 | 4.383 | – | – | – |
| Nutzen je Preis | 5.233 | 138 | 1.887 | 279 | 4.402 | −19 | −19 | 0 / 7 |
| Ohne Risikohinweis | 5.257 | 167 | 1.834 | 235 | 4.354 | +29 | −42 | 12 / 17 |
| Nur eigene Erkundung | 5.101 | 141 | 2.016 | 231 | 4.306 | +77 | +11 | 13 / 12 |
| Beste Einzelstimme | 4.584 | 123 | 2.551 | 0 | 4.092 | +291 | +184 | 17 / 14 |
| Nichtkauf | 4.774 | 176 | 2.308 | 0 | 4.070 | +313 | +175 | 17 / 11 |
| Günstigere Nachfrage bei Konflikt | 4.815 | 164 | 2.279 | 409 | 3.750 | +633 | +461 | 27 / 5 |
| Dritte Stimme bei Konflikt | 4.789 | 159 | 2.310 | 537 | 3.616 | +767 | +581 | 28 / 2 |

71 dritte und 150 eigene Nachfragen, darunter 23 Ausfälle und 42 verspätete eigene Antworten. Gegen Nichtkauf 479 neue und 20 verlorene Treffer. Allein bei übereinstimmenden Ersturteilen mit erhöhtem Risiko sind es 173 neue und sechs verlorene Treffer. Ohne erhöhtes Risiko und bei übereinstimmenden Urteilen kauft der Hauptweg nie. Bei Fehlerpreis zwei erzielt er 4.659, bei acht 3.831 Punkte. Die einfache Reihenfolge bleibt jeweils 19 Punkte vorn.

**Nachträgliche Diagnose.** Die ursprüngliche Grenze wurde vom Hauptweg in keinem Start ausgeschöpft. Deshalb nochmals dieselben Aufgaben mit abgerundet einem Viertel der Einheiten je Start. Die ursprüngliche Messung blieb beim erneuten Lauf bytegleich. Die engere Grenze ändert 38 Handlungen in 18 Starts und wird 15-mal erreicht. Jetzt 4.363 Punkte gegen 4.376 nach Nutzen je Preis, 4.374 ohne Risikohinweis und 4.070 ohne Kauf. Der Befund ist abhängig von den ursprünglichen Fällen. Keine neue Bestätigung an unabhängigen Daten.

## Gegenprüfung und Nachbau

Die [unabhängige Prüfung](../tests/test_guard11gf.py) fand drei Lücken bei ungültigen oder besonderen Eingaben. Der Nutzen der Nullhandlung führte zu einem Indexfehler, die irrtümlich als Kauf angebotene Nullhandlung zur Division durch null, und negative Nutzungen konnten in die Wertung gelangen. Der Verzicht hat jetzt Wert null. Nur zulässige bezahlte Alternativen erreichen die Auswahl. Lernen und Auswertung prüfen dieselben Eingabegrenzen. Die [eigenen Tests](../tests/test_advice11gf.py) prüfen auch Verdrängung, fehlende Stimmen und vorzeitige Lehrerkontakte. Ein zunächst falsch angesetzter Testumfang von 16 statt 17 Fällen bei Start 1032 wurde anhand der FG-Eingaben berichtigt.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -B -W error -m unittest test_advice11gf test_guard11gf
python -B -W error scripts/advice11gf.py | cmp docs/evidence/pt11/social11gf/advice11gf.json -
python -I -B -W error docs/evidence/pt11/social11gf/verify_gf.py
```

Der Standardbibliotheksprüfer rekonstruiert aus den archivierten FG-Grunddaten Ersturteile, Unterricht, Käufe und Bewertungen. Die spätere Gültigkeit, Verwendung und frühere Häufigkeitsklasse liefert der Hauptlauf. Die Räte bleiben unverändert. [GI](PT11GI_RESULTS.md) untersucht bestätigte Zuständigkeiten und [GL](PT11GL_RESULTS.md) wechselnde Zuverlässigkeit. Keine Aktivierung.

Nach den Korrekturen lieferte der Hauptlauf mit Hashstart 77 in 41,226 s alle 78.451 Byte der archivierten Messung erneut. Die Prüfer für GF, GI und GL liefen regulär und mit `-O` übereinstimmend. Der gemeinsame Lauf `python -B -W error -m unittest test_guard11gf test_advice11gf test_journal11gi test_adapt11gl` bestand unter Python 3.12.16 mit 17 von 17 Tests in 4,800 s ohne Warnung, Auslassung oder Abbruch. Die absichtlich beendeten Schreibprozesse sind Bestandteil des GI-Tests.
