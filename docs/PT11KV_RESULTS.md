# PT11KV · Die Quelle zu unterscheiden hilft mehr als die Schule zu unterscheiden

[Plan](PT11KV_PLAN.md) · [Festlegung nach KS](https://github.com/Griggelor/VibeWeights/commit/69f8ae95467c188e71262fb03c67ce8760935ada) · [Auswertung](evidence/pt11/lease11kk/report_kv.py) · [KS-Eingaben](evidence/pt11/lease11kk/ks.json)

## KV.1 bis KV.4 · Was bleibt bei gleichen Häufigkeiten?

Die ursprüngliche Wahl von [KS](PT11KS_RESULTS.md) bringt bei einfachem Fehlerpreis 62 zusätzliche Treffer gegenüber dem Eigenkopf. Behalten wir pro Schule die Übungen und die gewählten Methoden bei und vertauschen nur die Zuordnung der Methoden zu den drei Quellen, bleiben durchschnittlich 36,67. Alle fünf anderen Zuordnungen sind schlechter. Das stützt die Vermutung, dass der Empfänger die Unterschiede der angebotenen Gewichte für seine Wahl nutzen kann.

Das Bild kehrt sich bei einer anderen Gegenprobe um. Eine Empfehlung aus einer anderen Schule bei gleicher Angebotsart und gleichem Unterrichtsstand erzielt im Vergleich über alle 16 Verschiebungen einschließlich der eigenen Schule durchschnittlich 70,94 zusätzliche Treffer. Zehn Verschiebungen liegen über der tatsächlichen Wahl, drei gleichauf, drei darunter. Auf dieser Aufgabe fehlt ein Vorteil durch die genaue Bindung an die jeweilige Schule. Für eine solche Verschiebung müsste ein realer Empfänger die Angebotsart anderer Schulen kennen. Die Vergleichsrechnung dient ausschließlich der Einordnung.

| Preis | Vertauscht | Originalsaldo | Mittlerer Saldo | Differenz | Schulen besser / schlechter | Rest ohne zwei beste |
|---|---|---:|---:|---:|---:|---:|
| 1 | Schule | 62 | 70,94 | −8,94 | 8 / 8 | −15,69 |
| 1 | Quelle | 62 | 36,67 | +25,33 | 11 / 5 | +13,33 |
| 1 | Beides | 62 | 42,27 | +19,73 | 11 / 5 | +8,46 |
| 4 | Schule | 8 | 7,00 | +1,00 | 6 / 10 | −1,94 |
| 4 | Quelle | 8 | 9,33 | −1,33 | 2 / 9 | −5,33 |
| 4 | Beides | 8 | 7,23 | +0,77 | 7 / 9 | −3,96 |

Die Differenz ist der tatsächliche gewichtete Saldo abzüglich des jeweiligen Mittels. Alle kombinierten Vertauschungen erhalten die Anzahl der Verwendungen jeder Methode je Lektion. Bei der Übertragung erhält die Zielschule die Methodenwahl, wendet sie aber auf ihren eigenen Lernstand und die eigene Quelle an. Verwendet werden ausschließlich die unveränderten Alternativen aus KS.

## KV.5 und KV.6 · Gegenproben und Folgerung

Die Rechnung aus 16 Schulverschiebungen und sechs Angebotsanordnungen stimmt je Schule exakt mit der zweiten Rechnung aus den Methodenhäufigkeiten überein. Alle Zwischenwerte werden als rationale Zahlen verglichen. Die Regel nach Unterrichtsmenge bleibt unter jeder Vertauschung bei +69 bzw. +4, die Wahl ohne Merkmale bei +55 bzw. 0. Die 96 Zuordnungen sind abhängig. Aus ihrer Rangfolge folgt kein Signifikanznachweis.

Der Saldo von +8 bei vierfachem Preis in KS ist vor allem mit Zurückhaltung vereinbar. Der Beitrag der genauen Quellenwahl ist dafür nicht bestätigt. Als nächste Gegenprobe eine **vorab und unabhängig gelernte gemeinsame Einschätzung der Quelle** gegen dieselbe Regel mit zusätzlichen schulspezifischen Merkmalen testen. Keine Entscheidung anhand der echten Klasse des Gebers. Die hier vorhandenen Stände sind dafür Entwicklungsdaten.

```bash
python -I -S -B -W error docs/evidence/pt11/lease11kk/report_kv.py
```
