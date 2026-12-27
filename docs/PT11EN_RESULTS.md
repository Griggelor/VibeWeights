# PT11EN · Dauerhafter Unterricht mit zwei Lehrern

[PT11EJ](PT11EJ_RESULTS.md) · [Speicher](../src/vibeweights/durable11en.py) · [Versuch](../scripts/durable11en.py) · [Tests](../tests/test_durable11en.py)

**Alle neun Revisionsstände reproduzierten den jeweiligen Kontrolllauf** einschließlich der Reihenfolge von 18 Lektionen und der gepackten Modellbytes. Zwei lokal simulierte Lehrer teilten sich 69 bestätigte Buchungen. Der Versuch prüft die Speicherung und die Herkunft der Antworten. Er trifft keine Aussage darüber, welcher Lehrer fachlich recht hat.

## Versuch und Kosten

Aus 48 maskierten DU-Angeboten wählte die ED-Wertregel je Start 18 aus. In der siebten Antwort waren zwei Rollen vertauscht. Revision 1 korrigierte die Antwort, Revision 2 führte den Fehler absichtlich wieder ein und Revision 3 korrigierte ihn erneut. Für jede Revision galt als Kontrolle der von Beginn an passende vollständige ED-Lauf. Die Reparatur erhielt nur das bisherige Protokoll und einzeln abgefragte Antworten. Die Kontrollpfade dienten der nachträglichen Prüfung.

| Start | Neue Antworten je Revision | Wiederverwendet je Revision | Korrekturen gesamt | Anna | Ben | Buchungen gesamt |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 8 | 9 | 3 | 14 | 13 | 27 |
| 1 | 6 | 11 | 3 | 11 | 10 | 21 |
| 2 | 6 | 11 | 3 | 11 | 10 | 21 |

Von 162 Antwortpositionen bei dreimaligem Neuunterricht je Start wurden 93 aus der jeweils letzten abgeschlossenen Auswahl übernommen. 60 neue Antworten und neun Korrekturen kosteten je eine Buchung. Das Ausgangsprotokoll mit 18 Antworten pro Start ist bei beiden Varianten vorausgesetzt. Die Zählung beschreibt lokale Annahmen einer Antwort. Sie misst weder die Zeit eines Lehrers noch den Aufwand externer Abrechnung. Die Kontrollen wurden je Start einmal sauber und einmal fehlerhaft berechnet und als Referenz wiederverwendet.

Je Start endete ein eigener Prozess mit Code 47 unmittelbar nach dem Einfügen einer Quittung innerhalb der Transaktion. Danach standen weiterhin genau eine Buchung und dieselbe offene Frage im Speicher. Ein zweiter Prozess beantwortete sie erneut und endete direkt nach Commit mit Code 48. Die Wiederholung lieferte eine Bestätigung ohne dritte Buchung. Eine alte, ursprünglich gültige Korrektur aus Revision 1 wurde in Revision 3 abgewiesen. Zu den 69 erfolgreichen Einreichungen kamen dadurch drei abgebrochene Transaktionen, drei identische Wiederholungen und drei abgewiesene alte Nachrichten.

## Vertrag und Grenzen

`RevisionJob` ist ein zusätzlicher lokaler Einstieg auf [Restartable](../src/vibeweights/resume11ed3.py). Bestehende EJ-Dateien und die EJ-Schnittstelle bleiben unverändert. Der Aufrufer verwendet pro Auftrag eine neue Sitzungskennung, eine geordnete Liste von Lehrern mit getrennten Schlüsseln und ein festes Gesamtbudget. Die Lehrer wechseln nach jeder angenommenen Antwort. Die HMAC-Prüfung bindet Lehrer, bisherigen Stand, Vorgang, Revisionsnummer, Index und Antwort. Die im Versuch veröffentlichten Testschlüssel eignen sich ausschließlich zur Simulation. Die prüfende Instanz besitzt ebenfalls die Schlüssel. Das Verfahren setzt Vertrauen in diese Instanz voraus.

Eine Korrektur darf erst nach Abschluss an einer aktiven Position erfolgen. Die nächste Auswahl verwendet ausschließlich die zuletzt aktive Historie. Ausgeschiedene Antworten werden bei späterer Rückkehr neu erfragt. Eine Schreibtransaktion serialisiert Quittung und ED3-Zustand. Nach jeder Einreichung wird der Auftrag neu geöffnet. Nur die exakte Wiederholung der letzten Quittung gilt als schon bestätigt. Konkurrierende andere Antworten auf einen überholten Stand werden abgewiesen. Bei erschöpftem Budget bleibt eine offene Reparatur unvollständig. Ein dauerhaft erhöhtes Budget erfordert eine neue Planung.

Das Verfahren deckt lokale SQLite-Buchungen ab. Externe Dienste müssen ihre eigenen Wirkungen absichern. Eine vollständige Rücksetzung der vertrauenswürdigen Datei auf eine ältere gültige Kopie erfordert zur Erkennung eine unabhängige Versionsquelle. Stromverlust, beschädigte Dateisysteme, Schlüsselwechsel, Ausfall eines Lehrers und die Auswahl zwischen widersprechenden fachlichen Urteilen bleiben offen. Drei Starts mit demselben Korrekturzyklus belegen keine allgemeine Kostenersparnis.

## Wiederholung

```sh
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m unittest discover -s tests -p 'test_durable11e[jn].py'
python scripts/durable11en.py
PYTHONHASHSEED=122 python scripts/durable11en.py | sha256sum
```

Lokal unter Python 3.12.16 und NumPy 2.3.5 bestanden 13 Tests in 4,434 Sekunden, davon sieben neue und sechs EJ-Regressionen. Vier gleichzeitige identische Einreichungen über eigene Verbindungen erzeugten eine Buchung. Zwei konkurrierende unterschiedliche Korrekturen ergaben eine Buchung und eine Ablehnung. Weitere Gegenproben betrafen falsche Identität, falsche Revision, beschädigte Quittung, Budgetgrenze und Rückkehr zum gleichen Modell nach Korrektur der letzten Lektion. Der zweite Versuchslauf dauerte 5,975 Sekunden einschließlich Kontrollrechnungen und Prozessstarts. Beide JSON-Ausgaben einschließlich abschließendem Zeilenumbruch hatten den SHA-256-Wert `efa03b58ee676fd601eb5525c53b6c406209c392421f11a029b90f11aeca0552`.
