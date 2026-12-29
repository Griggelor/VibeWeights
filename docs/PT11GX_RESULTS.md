# PT11GX · Ausgaben bleiben gebucht, Lernrechte können enden

[Vorabplan](PT11GX_PLAN.md) im Stand `41a41391`. Alle vier lokalen Abbrüche wurden mit offenen Belegen ausgelöst. Die Wiederaufnahme stimmt nach jeder Veröffentlichung mit dem ununterbrochenen Empfänger überein. Das betrifft Beschlüsse, Rückmeldungen, Zähler, Berechtigungen und bezahlte Beträge. **116 bestätigte Übergänge, 32 abgewiesene Versuche und 170 abgerechnete Einheiten.**

| Start | Drittanfragen | Eigene Fragen | Ausfälle | Kosten | Abweichende Einzelentscheidungen durch Lernen |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1288 | 18 | 22 | 4 | 52 | 12 |
| 1289 | 14 | 17 | 4 | 34 | 1 |
| 1290 | 14 | 23 | 2 | 41 | 3 |
| 1291 | 15 | 20 | 5 | 43 | 3 |
| Gesamt | 61 | 82 | 15 | 170 | 19 |

Bei insgesamt 672 Fragen wurde 529-mal nichts gekauft. Je Abschnitt beanspruchte die gezielte Probe eine der 61 Drittanfragen. Ihr Preis zählt bereits in der Kostenspalte. Der Kontrollweg hatte denselben Ausgangsstand, dieselben aktuellen Angebote, Berechtigungen und vorgemerkten Proben. Ohne die laufende Lernerfahrung fielen 19 Einzelentscheidungen anders aus. Die Messung belegt den Einfluss des Lernens. Sein Zusatznutzen bleibt hier ungeprüft.

## Ablauf

Pro Start stammen zwei Fälle aus einem FG-Rat. Für diese Fälle verwaltet GI die Zuständigkeit. Die zwölf Angebote je Abschnitt und ihre Auskünfte werden simuliert. Der kombinierte Schreiber verwendet die Zuständigkeitsübergänge und den Lesepfad aus GI. Er veröffentlicht Fallwechsel, Bestellungen, Kontostand und Lernbelege über dieselbe SQLite-Datenbank. Jede Bestellung enthält die erwartete Revision und den Abschnitt. Der Schreiber prüft Berechtigung und eigene aktuelle Auswahl vor dem Verbuchen. Er rekonstruiert den bisherigen Verlauf dazu vollständig.

Mit Zählung ab null wechselt Fall eins vor Abschnitt vier den Inhaber. Vor Abschnitt acht wird dessen Zuständigkeit entzogen. Vor Abschnitt neun kehrt der ursprüngliche Inhaber mit neuer Berechtigung zurück. Bei Entzug entstehen nur Fragen des zweiten Bereichs. Der erste Bereich beginnt bei jedem Wechsel ohne die frühere lokale Erfahrung. Der zweite behält seinen Lernstand. Von 168 Fragen je Start lieferten 120 rechtzeitig verwertbare Rückmeldungen, bei 24 erlosch die Berechtigung, weitere 24 stehen am Ende aus. Fehlende Wahrheitsurteile erlauben weiterhin das Lernen von Nutzung und Beobachtbarkeit.

Nach dem Eintragen der sechsten Bestellung und dem Aktualisieren des Kontostands, aber vor dem SQL-Abschluss, endet ein Kindprozess über `os._exit(73)`. Ein zweiter Prozess bestätigt den alten Stand. Die Wiederaufnahme verwendet denselben bereits erhaltenen Antwortbeleg. Bei der erneuten Vorlage werden 5, 6, 2 und 4 Einheiten je Start einmal verbucht. Die vier Ablehnungsarten betreffen verfrühte Rückmeldung, erneute Abrechnung, unberechtigte verspätete Rückmeldung und alte Schreibrevision. Die Einzelheiten stehen je Start unter `denied`.

## Prüfung und Grenzen

[Archiv](evidence/pt11/selection11gp/ledger11gx.json) und [unabhängiger Prüfer](evidence/pt11/selection11gp/verify_gx.py) stimmen regulär und mit Optimierung überein. Die Nachrechnung verwendet die archivierten FG-Fallgrundlagen. Aus den Starts und der bestätigten GF-Kalibrierung rekonstruiert sie Zuständigkeiten, Angebote, Rückmeldungen, Bestellungen und Lernstände. Die echte Prozessunterbrechung wird vom Messprogramm und vom Integrationstest ausgeführt. Eine zweite Ausführung mit anderer Hash-Reihenfolge ergab dasselbe Archiv.

```sh
d=docs/evidence/pt11/selection11gp
PYTHONPATH=src:scripts python -B -W error scripts/ledger11gx.py | cmp - "$d/ledger11gx.json"
python -I -B -W error "$d/verify_gx.py"
python -I -B -O -W error "$d/verify_gx.py"
PYTHONPATH=src:scripts:tests python -B -W error -m unittest test_ledger11gx
```

Der lokale Betreiber kontrolliert die Datenbank, zugehörige Ausgangsdaten und Antwortbelege. Der kombinierte Schreiber ist für sämtliche Änderungen erforderlich. Direkte GI-Schreibzugriffe neben diesem Schreiber erzeugen einen erkannten Widerspruch. Der Test umfasst weder verteilte Dienste noch den Ausfall externer Zahlsysteme. Einmalabrechnung bezieht sich auf dieselbe Bestellung im lokalen Protokoll. Die vollständige Rekonstruktion hat mit der Historie steigende Kosten. Aussagen über Durchsatz bei Großbetrieb und allgemeine Vorteile einer Pflichtprobe folgen daraus nicht.
