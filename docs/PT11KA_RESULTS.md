# PT11KA · Wann lohnt sich die Prüfung eines Beitrags?

[Vorabplan](PT11KA_PLAN.md) · [Festlegung 65173db8](https://github.com/Griggelor/VibeWeights/commit/65173db8) · [Regeln](../src/vibeweights/budget11ka.py) · [Messlauf](../scripts/price11ka.py) · [Tests](../tests/test_budget11ka.py) · [Messdaten](evidence/pt11/utility11jy/ka.json) · [Nachrechnung](evidence/pt11/utility11jy/verify_ka.py) · [Auswertung](evidence/pt11/utility11jy/report_ka.py)

**Das Prüfen nach jeder neuen Rückmeldung verfehlt das Ziel in allen vier Zeitlagen.** Ohne Verzögerung erzielt es zwei Treffer mehr als die Verdopplung der Abstände. Zusätzliche Prüfungen und Käufe kosten umgerechnet 27,75 Treffer. Bei vierfachen Preisen gewinnt Verzicht in allen zwölf Vergleichen. Die Preise sind vorab gesetzte Annahmen. Die Daten stammen aus bereits genutzten Aufgaben von Banking77. Dies ist ein Entwicklungsversuch.

## KA.1–5 · Rückmeldung und Unterricht unabhängig verzögern

Acht Schulen teilen dieselben 1.232 Prüfanfragen aus [JS](PT11JS_RESULTS.md). Pro Schule werden die 77 Anliegen auf elf getrennte Siebenergruppen verteilt. Das macht die Klassifikation einfacher als eine Aufgabe mit 77 gleichzeitigen Alternativen. Pro Gruppe gibt es sieben Runden und je eine angebotene Zeile pro Zielklasse in fester Reihenfolge. In der Hauptlage sind die Angebote abwechselnd passend und unpassend, beginnend passend. Die nächste Klasse liefert die fremde Zeile. Der Akteur sieht keine Herkunft und keine Testurteile.

Pro Verfahren und Bedingung verwenden die acht Schulen insgesamt 1.848 eigene Anfangsbeispiele und 4.928 Geberbeispiele. Aus 4.312 möglichen Lektionen sind 616 per kleinstem Abstand der ersten beiden eigenen Signale vorgewählt. Nur gekaufte Lektionen werden aufgelöst. Weitere 4.312 gemeinsame Kontrollfälle liefern Rückmeldungen. Alle Wege teilen diese Grundlast, alle Preise in der Tabelle betreffen die variablen Entscheidungen. Die 8.624 laufenden Anwendungen jeder Zeile beruhen auf denselben 1.078 Anfragen. 154 weitere Anfragen ergeben 1.232 Anwendungen nach der letzten Lieferung. Stunden, Energie oder monetäre Preise wurden nicht gemessen.

Pro Runde erzielt der Empfänger 14 laufende Urteile. Im Versuch bedeutet R die zusätzliche Wartezeit auf Kontrollantworten, die regulär zur nächsten Runde vorliegen. L ist die Wartezeit zwischen Kauf und Wirksamkeit einer Lektion. Bei der festen Unterrichtsregel verringert L = 3 die laufenden Treffer von 6.614 auf 6.439. Dieselben 616 Käufe führen nach Eintreffen auch der letzten 264 Lektionen zu 999 Schlusstreffern wie ohne Verzug. Eine Änderung von R allein hat auf diesen Weg keine Wirkung.

## KA.6–9 · Tatsächliche Entscheidungen und Preise

Die Prüfregel untersucht jede mögliche Zeile, sobald Kontrollfälle vorliegen. Für die zusätzliche Lektion wird jede bekannte Kontrollfrage einmal als Lektion simuliert und auf den anderen bekannten Kontrollfragen bewertet. Eine gute Schätzung hierfür bedeutet noch keine gute Schätzung der konkret vorgewählten Frage. Ohne bisherige Rückmeldung wird eine rechtzeitig wirksame Lektion gekauft. Die Verdopplung prüft die Zeile nur beim ersten, zweiten und vierten bekannten Block. Sie schätzt den Wert von Unterricht weiterhin in jeder Runde mit Rückmeldungen. Die Nähe-Regel prüft, ob die angebotene Zeile am besten zur eigenen Zielrichtung passt, sonst kauft sie Unterricht.

### Wechselnde Passung, niedriger Preis

Ein Kauf kostet 0,25 Trefferpunkte, die Beurteilung einer angebotenen Zeile zusätzlich 0,0625. Blind übernommene Zeilen benötigen keine Prüfung. Die Tabelle zeigt Treffer nach Abzug der Kosten. Der Verzicht erreicht immer 6.320. W/N und Rest vergleichen die häufige Prüfung mit der Verdopplung nach Schulen und nach Weglassen der zwei günstigsten Schuldifferenzen.

| R | L | Unterricht | Blind | Nähe | Verdopplung | Häufige Prüfung | W/N | Rest |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 6.460 | 6.035 | 6.427,50 | 6.438 | 6.412,25 | 1/7 | −24,875 |
| 0 | 3 | 6.285 | 6.035 | 6.361,50 | 6.390,50 | 6.354,25 | 1/7 | −34,375 |
| 3 | 0 | 6.460 | 6.035 | 6.427,50 | 6.463 | 6.461 | 4/4 | −4,875 |
| 3 | 3 | 6.285 | 6.035 | 6.361,50 | 6.336,25 | 6.334,25 | 4/4 | −4,875 |

Häufige Prüfung im Einzelnen. Gewinne und Verluste beziehen sich auf Verzicht. Fremde Zeilen sind in den gekauften Zeilen enthalten.

| R | L | Treffer | Gewinne | Verluste | Lektionen | Zeilen | Fremd | Prüfungen | Abgelehnt | Kosten |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 6.510 | 339 | 149 | 153 | 106 | 9 | 528 | 422 | 97,75 |
| 0 | 3 | 6.441 | 228 | 107 | 108 | 107 | 10 | 528 | 421 | 86,75 |
| 3 | 0 | 6.582 | 455 | 193 | 377 | 41 | 5 | 264 | 223 | 121 |
| 3 | 3 | 6.450 | 233 | 103 | 352 | 45 | 5 | 264 | 219 | 115,75 |

**Warum die häufigere Prüfung verliert.** Ohne Verzögerung ergeben sich gegenüber der Verdopplung 14 weitere Korrekturen und zwölf zusätzliche Verluste. Gleiche Anzahl gekaufter Lektionen, dazu 45 zusätzliche Zeilen für 11,25 Punkte und 264 zusätzliche Prüfungen für 16,50 Punkte. Selbst bei kostenfreier Prüfung läge der Kandidat mit denselben Entscheidungen um 9,25 Punkte zurück. Mit R = 3 und L = 0 bringt er zehn weitere Treffer für 26 zusätzliche Käufe und 88 zusätzliche Prüfungen. Bei unveränderten Entscheidungen läge die Kostengrenze der Prüfung dann bei 3,50 / 88, rund 0,040 Punkten. Dies sind nachträgliche Zerlegungen bei festen Entscheidungen.

Bei R = 0 berechnen beide lernenden Wege 379.456 geordnete Paare für die Unterrichtsschätzung. Die häufige Prüfung bewertet die angebotene Zeile auf 12.936 Kontrollfällen gegenüber 4.312 bei der Verdopplung. Bei R = 3 berechnet der Kandidat nur 56.672 Paare und 3.696 zusätzliche Zeilenurteile. Dass er bei R = 3 und L = 0 mehr trifft, geht mit vier statt einer Runde vor der ersten gemeinsamen Rückmeldung und erheblich mehr fest bestelltem Unterricht einher. Späteres Feedback ist daraus nicht allgemein vorzuziehen.

### Gegenlagen und höherer Preis

Bei durchgehend passenden Angeboten erzielt die blinde Übernahme 6.708 Punkte. Bei durchgehend unpassenden Angeboten bleiben 4.245. Ohne Verzögerung erreicht der Kandidat 6.471,25 bzw. 6.330,25 und akzeptiert dabei 164 passende bzw. 30 fremde Zeilen. Nur bei durchgehend passenden Angeboten und R = 0 gewinnt der Kandidat bei niedrigem Preis gegen die Verdopplung in der Summe, für beide Werte von L. Die einfache Nähe-Regel erreicht bei wechselnder Passung ohne Verzögerung 6.620 Treffer, akzeptiert vier unpassende unter 336 Zeilen und gibt einschließlich 280 Lektionen 192,50 Punkte aus.

Bei vierfachen Preisen wird neu entschieden. In der Hauptlage ohne Verzögerung sinken die Käufe des Kandidaten auf 100 Lektionen und 67 Zeilen. Mit 6.473 Treffern und 299 Punkten Aufwand bleiben 6.174 Punkte. Die Prüfungen bleiben mit 528 unverändert. Die vorgegebene Startregel kauft auch bei hohem Preis. Eine Entscheidung über den Wert der Prüfung **vor** ihrer Bezahlung bleibt offen. Der nächste Versuch sollte diese Frage getrennt von der Entscheidung nach Einsicht prüfen und den Verzicht auch beim Start zulassen.

## KA.10–11 · Entzug und Nachbau

Ohne Verzögerung und bei wechselnder Passung erzielt der Kandidat nach Abschluss 964 und nach Entzug 945 von 1.232 Treffern. Verzicht liefert 918. Die gekauften Lektionen bleiben erhalten. Alle 12.672 Entzüge liefern exakt den Neuaufbau aus eigener Lehre. Das prüft den Widerruf von Gewichtsanteilen. Frühere Kaufentscheidungen können weiterhin durch diese Anteile beeinflusst sein.

Im Projektstamm mit Python 3.12.16, NumPy 2.3.5 und den drei unveränderten [Banking77-Dateien aus JS](PT11JS_PLAN.md) im Verzeichnis `$BANK`.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=docs/evidence/pt11/utility11jy
python -B -W error -m unittest test_budget11ka test_batch11jt test_active11jp
python -B -O -W error -m unittest test_budget11ka
PYTHONHASHSEED=11 python -B -W error scripts/price11ka.py "$BANK" > ka-one.json
PYTHONHASHSEED=321 python -B -O -W error scripts/price11ka.py "$BANK" > ka-two.json
cmp ka-one.json ka-two.json
cmp ka-one.json "$d/ka.json"
python -I -B -W error "$d/verify_ka.py" "$d/ka.json" "$BANK"
python -I -S -B "$d/report_ka.py"
```

33 Tests in 9,613 s, davon die 15 neuen zusätzlich optimiert in 3,902 s. Keine Warnung, Auslassung oder Unterbrechung. Der erste kleine Zufallsfall für die Unterrichtswirkung lieferte eine Differenz null und verfehlte die Anforderung an eine aussagekräftige Gegenprobe. Der zweite Fall erzwingt eine Änderung und prüft alle 420 geordneten Paare gegen vollständiges Neulernen. Acht einzeln veränderte Belegfelder werden abgewiesen.

Die ersten beiden CLI-Läufe ergaben in 160,608 und 179,823 s dieselben 157.382 Bytes. Ein simulierter 32-Bit-Standard für np.arange löste anschließend bereits in der ersten Runde eine ungültige Kennung aus. Die Kontrollkennungen werden jetzt explizit mit 64 Bit erzeugt. Eine Gegenprobe mit simuliertem 32-Bit-Standard liefert identische Entscheidungen und Prüfsummen. Die vollständigen Wiederholungen mit expliziter Breite stimmen in 160,926 und 237,424 s bytegenau mit dem Archiv überein. Kein Nachweis auf älteren Windows-Installationen.

Die unabhängige Rekonstruktion ab CSV mit anderer Berechnung der Klassengewinner und rationaler Kaufentscheidung bestätigte in 129,660 s sämtliche 88.704 Entscheidungen und die Kopf- und Antwortprüfsummen. Geteilte Linux-Umgebung, kein Geschwindigkeitsvergleich.
