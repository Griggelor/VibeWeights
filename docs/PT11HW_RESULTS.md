# PT11HW · FT-Unterricht nach dem Prozessende

[Ausgang](https://github.com/Griggelor/VibeWeights/commit/038710cbf0969deeba2b902f1a286f5a4bc9be00) · [Vorabstand](https://github.com/Griggelor/VibeWeights/commit/1e6c32ae0df12ec3d0f81624019ac6d603a5f926) · [Plan](PT11HW_PLAN.md) · [Unterricht](../scripts/resume11hw.py) · [Buchung](../src/vibeweights/resume11hw.py) · [Tests](../tests/test_resume11hw.py) · [Belege](evidence/pt11/choice11ht/hw.json) · [Nachrechnung](evidence/pt11/choice11ht/verify_hw.py)

**Alle vier Gruppen setzen den flexiblen [HB-Unterricht](PT11HB_RESULTS.md) nach je zwei Prozessabbrüchen korrekt fort.** Alle 24 Perioden mit 96 Entscheidungen stimmen einschließlich Lektionen, Gewichten, Rückmeldungen, Antworten und Rechnung bytegenau mit dem ununterbrochenen Unterricht überein. Nach den vier Abbrüchen unmittelbar nach der Bestätigung weist jeweils ein neuer Prozess die erneute Buchung derselben Periode ab. Diese vier Prozesse berechnen zusammen zehn weitere Perioden mit 40 Entscheidungen selbst.

| FT-Starts | Unterbrochene Periode ab 1 | Bezahlt | Eigene Zusatzfragen | Übernahmen | Sichtbare Anwendungen von 192 | Richtige Teilantworten |
|---|---:|---:|---:|---:|---:|---:|
| 48000–48023 | 2 | 20 | 14 | 6 | 127 | 468 |
| 48024–48047 | 3 | 20 | 10 | 8 | 124 | 434 |
| 48048–48071 | 4 | 20 | 13 | 6 | 133 | 506 |
| 48072–48095 | 5 | 16 | 12 | 3 | 116 | 436 |
| Gesamt | | 76 | 49 | 23 | 500 | 1.844 |

Vier Empfänger pro Gruppe, je sechs Perioden und acht Anwendungen pro Periode. Zusätzlich erhält jeder Empfänger sechs Anfangsfragen. Quellenfolgen 1800–1803, Budgetfolgen 1508–1511. In der ersten Gruppe müssen beim Wiederanlauf zwei übernommene Beiträge und eine verbleibende Einheit verfügbar sein. In der dritten Gruppe sind drei Übernahmen aktiv, aber keine weitere Einheit ist verfügbar. Der Versuch enthält also auch Perioden, in denen ausschließlich frühere Käufe weiterwirken können.

## Wo die Fortsetzung beginnt

Die [HB-Werkstatt](../scripts/classroom11hb.py) bindet nun auch bei ausdrücklich vorgegebenem FT-Start jede Person an ihre Quellenfolge. Der Unterricht verwendet weiter die bisherige Vorauswahl und die gemeinsame GY-Verteilung. Die zusätzlichen Optionen für [HV](PT11HV_RESULTS.md) bleiben hier aus. Anders als bei [HS](PT11HC_RESULTS.md) kennt der neue Prozess keine zukünftigen Beschlüsse. Die durchgehende Referenz bleibt beim prüfenden Elternprozess.

Eine SQLite-Transaktion umfasst die vier lokalen Entscheidungen einer Periode. Der erste Schreiber beendet sich mit Code 71 nach dem Eintragen und vor der Bestätigung. Der nächste Leser findet nur den alten Stand. Er berechnet die unbestätigte Periode erneut und endet direkt nach der Bestätigung mit Code 72. Der dritte Prozess weist dieselbe Periodennummer ab und lernt weiter. Der Elternprozess prüft den Datenbestand nach jedem Ende. Die ursprünglich festgelegten Startwerte und Richtlinien müssen in jedem Prozess identisch sein.

Der Leser prüft die verketteten Belege gegen Anfangszustand, Empfänger, Modell, Quellenfolge und Mittel. Er rekonstruiert Gebote, eigene Gewichte und befristete Übernahmen aus aufgezeichneten Beobachtungen. Er ruft bestätigte FT-Fragen und Geberausbildungen dabei kein zweites Mal auf. Die tatsächliche neue Lehre läuft über dieselben FT-Werkstätten wie die Referenz. Die unabhängige Nachrechnung leitet zusätzlich sämtliche Angebote, Beobachtungen und Treffer aus den Starts und den eingefrorenen GG2- und GS-Modellen ab und prüft das eindeutige Optimum durch vollständige Aufzählung. Nur der Messlauf führt die Abbrüche wirklich aus.

## Gegenproben und Grenzen

Beim Gegenlesen fiel eine zu großzügige Treffergrenze auf. Nun darf jede unsichtbare Anwendung höchstens fünf weitere Treffer erklären. Unbekannte Belegfelder, vertauschte Empfänger, falsche Startwerte, andere Richtlinien oder Beträge und abgeschnittene Folgen scheitern ebenfalls. Bei unterdrückter Aktualisierung des letzten Belegs bleibt die ganze Periode offen. Bei zwei gleichzeitigen Schreibern erhält genau einer den Zuschlag. Zehn einzelne Änderungen der archivierten Belege wurden in einer gesonderten Nachprüfung verworfen.

Der Versuch schützt eine lokale Buchung. Die Arbeit an einer unbestätigten Periode kann zweimal stattfinden. Externe Zahlungen, Stromausfall, Austausch einer vollständigen Datenbank gegen eine ältere Kopie und die Wiederaufnahme einer anderen Kaufregel bleiben ungeprüft. Die Prüfsummen liegen in derselben Datenbank. Die kurzen Verläufe erlauben eine vollständige Prüfung bei jeder Buchung. Das Ergebnis belegt weder einen Lernvorteil noch eine Wirkung auf freie menschliche Sprache. Weltbildkern und aktive Population bleiben unverändert.

## Nachbau

Unter Linux mit Python 3.12.16, NumPy 2.3.5 und SQLite 3.55.0 bestanden 25 Tests einschließlich HB in 5,129 s und die sieben HW-Tests zusätzlich optimiert in 3,799 s. Keine Auslassungen, Warnungen oder unerwarteten Abbrüche. Der erste Messlauf dauerte 10,879 s. Die optimierte Wiederholung nach der verschärften Eingangsprüfung mit anderem Hash-Start ergab in 15,649 s dieselben 39.177 Bytes. Beide unabhängigen Nachrechnungen bestanden.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1
d=docs/evidence/pt11/choice11ht
python -B -W error -m unittest test_resume11hw test_classroom11hb test_guard11hb
python -B -O -W error -m unittest test_resume11hw
python -B -W error scripts/resume11hw.py > /tmp/hw.json
cmp /tmp/hw.json "$d/hw.json"
PYTHONHASHSEED=123 python -B -O -W error scripts/resume11hw.py | cmp - "$d/hw.json"
python -B -I -S -W error "$d/verify_hw.py"
python -B -O -I -S -W error "$d/verify_hw.py"
```
