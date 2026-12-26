# PT11BM · Wann widersprechen sich Bild und Ton?

[Vorabplan](PAIRGUARD11BM_PLAN.md) · [Einzelwerte](evidence/pt11/learning11bm/pairguard.json) · [Schutzregel](../src/vibeweights/pairguard11bm.py) · [Versuch](../scripts/pairguard11bm.py)

**Alle 270 vollständigen Vertauschungen blieben ohne Gewichtsänderung.** Bei sechs sauberen Folgen verhinderte der Filter keine der fünf zuvor angenommenen Änderungen. Die vorab festgelegten Ziele sind erfüllt. Bei nur teilweise falscher Paarung blieben jedoch schädliche Änderungen möglich. Keine automatische Übernahme.

## Vollständiger Austausch zweier Ziffern

Je Stimme wechselten die Bilder zweier Ziffern bei gleichem Aufnahmeindex die Plätze. Alle 45 Ziffernpaare pro Stimme, unveränderte Bilder und Töne, identische Aufteilung in 200 Lernpaare und 100 Auswahlpaare. Für die Zählung vor dem Lernen genügt die jeweils stärkste Antwort beider ursprünglicher Sensoren. Sobald die Summe der beiden Verwechslungen mindestens die Summe der beiden Übereinstimmungen erreicht, endet der Versuch vor dem Training. Tatsächliche Klassen kommen nur im Aufbau und in der externen Prüfung vor. Alle sechs Spender, sauberen Kontrollschritte und Kontrollen für 2 und 3 stimmten mit der Stimmenprüfung überein.

Die Tabelle zeigt vor dem Filter angenommene Schritte und deren Folgen. Gewinn und Verlust betreffen die gestörten Ziffern gegenüber dem unveränderten Hörer. Bei der neuen Stimme waren es jeweils 40 Prüfaufnahmen, bei den vertrauten Stimmen zusammen 100. Nach dem Filter lauten alle vier Spalten null.

| Stimme | Schritte von 45 | Davon mit Verlust bei neuer Stimme | Neue Stimme + / − | Vertraute + / − |
|---|---:|---:|---:|---:|
| 1 | 4 | 2 | 3 / 2 | 1 / 4 |
| 2 | 15 | 6 | 0 / 13 | 1 / 24 |
| 3 | 9 | 6 | 2 / 23 | 0 / 5 |
| 4 | 10 | 9 | 4 / 34 | 2 / 7 |
| 5 | 5 | 5 | 0 / 17 | 1 / 16 |
| 6 | 15 | 6 | 0 / 8 | 1 / 6 |
| **Summe** | **58** | **34** | **9 / 97** | **6 / 62** |

In allen 270 Fällen markierte der Filter das tatsächlich vertauschte Paar. Der strengere Nachweis, dass jede Verwechslungsrichtung ihre eigene Diagonale übertrifft, gelang nur 260-mal. Unter den zehn übrigen Fällen wären acht Änderungen mit zusammen 18 verlorenen neuen Treffern in der betroffenen Gruppe durchgekommen. Beim bekannten Austausch 2 und 3 hatte nur Stimme 4 einen Schritt angenommen. Dieser verlor in der Zweiergruppe zwei vertraute und keinen neuen Treffer.

**Preis des vollständigen Stopps.** Über alle zehn Ziffern verhinderten die Sperren bei neuen Stimmen 109 Verluste und zugleich 567 Gewinne. Auf vertrauten Stimmen waren es 104 Verluste und 75 Gewinne. Dieselben Aufnahmen werden unter vielen Störungen erneut gezählt. Der Schutz der betroffenen Gruppe kostet hier Gesamtleistung.

**Saubere Folgen.** Gewählte Viertelschritte je Stimme 2, 3, 2, 1, 0, 1. Neue Stimmen 1.020/1.200 statt 928, mit 94 Gewinnen und zwei Verlusten. Vertraute 2.933/3.000 statt 2.934, mit acht Gewinnen und neun Verlusten. Alle fünf übernommenen Modelle lieferten nach isoliertem Neustart auf den jeweiligen 700 Tonaufnahmen exakt dieselben Wahrscheinlichkeiten. Bei gestörten Folgen entfiel diese Neustartprüfung.

## Explorative Gegenprobe mit ungeraden Aufnahmeindizes

Nach der Hauptwertung wechselten nur die ungeraden Aufnahmeindizes der beiden Ziffern die Plätze. So blieben 270 der 300 Bildzuordnungen pro Versuch korrekt. Der Filter stoppte 179 von 270 Versuchen. Von den übrigen 91 erhielten 46 einen Lernschritt. Bei 14 verlor die neue Stimme mindestens einen Treffer in der betroffenen Zweiergruppe. Bei elf davon war mindestens ein solcher Treffer sowohl vor dem Lernen als auch nach sauberem Lernen richtig. Beispiel Stimme 1 bei 3 und 9. Ein halber Schritt gewann sieben und verlor drei Antworten in der betroffenen Gruppe. Alle drei verlorenen Treffer blieben bei sauberer Paarung richtig. Ein positiver Nettogewinn kann also konkrete Ausfälle verdecken.

## Nachbau

Mit denselben Daten, Pocket und dem Bericht aus der Stimmenprüfung. Zielpfade müssen neu sein. Die zweite Ausführung ist separat explorativ. Stimmen und Prüfaufnahmen sind wiederverwendet.

```bash
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m unittest discover -s tests -p test_pairguard11bm.py
python scripts/pairguard11bm.py --voices tmp/bm/voices.json --out tmp/bm/check-pairs.json
python scripts/pairguard11bm.py --voices tmp/bm/voices.json --partial --out tmp/bm/check-partial.json
```

Fünf Gegenproben bestanden einschließlich aller Ziffernpaare, Grenzfall Gleichstand und Nachweis des Abbruchs vor dem Fit. Die vier vorhandenen Tests der Schrittwahl bestanden ebenfalls. Plan vor Messung mit SHA-256 `a55a5c439fc09bb1364a6a506aa6c393de7191617224300c97f212ca89ec29f0`.
