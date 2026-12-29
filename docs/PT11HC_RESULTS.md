# PT11HC bis HS · Wann zusätzliche Erfahrung ihre Kosten deckt

[Vorabplan](PT11HC_PLAN.md) im Stand `85d5ba68` · [Wahl](../src/vibeweights/continuity11hc.py) · [Lauf](../scripts/continuity11hc.py) · [Rohdaten](evidence/pt11/transfer11gz/continuity11hc.json) · [Unabhängige Nachrechnung](evidence/pt11/transfer11gz/verify_hc.py)

**Keine der drei Kaufregeln erreicht alle vorab festgelegten Ziele.** HG ist bei wechselndem Bedarf um 1.057 Nettopunkte besser als HC. Die seltene Gruppe verliert dabei 147 Punkte. Die einfache flexible Ausgabe ohne Aufschlag für zurückbehaltene Mittel erzielt in beiden Verläufen den höchsten Gesamtwert. Die zwei technischen Prüfungen zur Wiederaufnahme bestehen.

## Gemeinsame Messung

Jeder der 24 gepaarten Starts enthält 24 Abschnitte mit zwölf Fragen. Die Gruppen haben acht, drei und eine Frage. Die Quellenstarts 1292 bis 1315 bestimmen Fragen und Antworten. Die Budgetstarts 1000 bis 1023 bestimmen den Zeitpunkt und die Dauer des Bedarfswechsels relativ zu den Ausgabenfenstern. Die Grenze bleibt bei 96 Einheiten je Start. Beide Verläufe teilen Ziehungen. Die zusätzlichen Stimmen kosten auch bei Ausfall. Bei verzögerter eigener Auskunft gilt zunächst die ursprüngliche Entscheidung für die abgerundete Hälfte der Nutzungen. Zwei Abschnitte später sind Nutzungszahl und gegebenenfalls Urteil lernbar. Die letzten zwei Abschnitte zählen nur für das Ergebnis.

In der Wechselphase tauschen die beiden offenen Stimmen ihre Fehlerwahrscheinlichkeiten und häufige mit seltenen Nachfrageprofilen ihre Nutzungsverteilung. Die Wahrscheinlichkeit eines sichtbaren Urteils sinkt von 87,5 auf 15 Prozent. Die Drittstimme fällt mit zehn Prozent Wahrscheinlichkeit aus. Ihre sonstige Fehlerquote von vier Prozent steigt während des Wechsels nur in der kleinsten Gruppe auf 96 Prozent. Keine der Regeln sieht die Phasengrenzen. Die Gruppen unterscheiden sich auch im Angebot und in der Fehlerfolge. Die Wirkung von Seltenheit allein ist damit nicht identifiziert.

Der Nettowert zählt jede richtige Freigabe mit einem Punkt, jede falsche mit minus vier und zieht die ganze Rechnung ab. „Neu / verloren“ vergleicht dieselben richtigen Einzelnutzungen zwischen zwei Verfahren. HC wird mit HC ohne seltene Probe verglichen, HG mit HC und HK mit HG. Der letzte Wert gibt die Nettodifferenz nur in der seltenen Gruppe an.

| Verlauf | Weg | Richtig | Falsch | Offen | Bezahlt | Netto | Neu / verloren | Davon selten neu / verloren | Selten netto Δ |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Stabil | HC | 30.220 | 1.192 | 9.853 | 1.148 | 24.304 | 40 / 39 | 30 / 28 | −52 |
| Stabil | HG | 31.250 | 1.034 | 8.981 | 1.492 | 25.622 | 1.269 / 239 | 100 / 30 | +199 |
| Stabil | HK | 31.440 | 1.047 | 8.778 | 1.651 | 25.601 | 442 / 252 | 45 / 1 | +10 |
| Wechsel | HC | 28.081 | 1.624 | 12.088 | 1.215 | 20.370 | 5 / 9 | 0 / 9 | −60 |
| Wechsel | HG | 29.195 | 1.553 | 11.045 | 1.556 | 21.427 | 1.386 / 272 | 39 / 51 | −147 |
| Wechsel | HK | 29.293 | 1.534 | 10.966 | 1.691 | 21.466 | 457 / 359 | 37 / 4 | +140 |

## Prüfungen gegen die vorab gewählten Alternativen

In jeder Zelle stehen Nettovorsprung, Vorsprung ohne die zwei besten Starts sowie gewonnene und verlorene Starts. Die Differenz zu 24 sind Gleichstände. Positive Abstände in beiden Rechnungen und mehr Siege als Niederlagen waren gegen jede Kontrolle erforderlich.

| Hauptweg | Vergleich | Stabil | Wechsel |
|---|---|---:|---:|
| HC | GV-Pflichtprobe | +667 / +477 / 19–5 | +575 / +400 / 20–4 |
| HC | Ohne seltene Probe | −67 / −76 / 2–17 | −51 / −58 / 1–20 |
| HC | GF-Vorwissen ohne Probe | −1.041 / −1.056 / 3–21 | −893 / −941 / 3–21 |
| HC | Nur eigene Auskunft | −206 / −266 / 6–18 | −278 / −291 / 6–18 |
| HC | Kein Kauf | +1.142 / +859 / 18–4 | +1.039 / +794 / 21–3 |
| HG | HC | +1.318 / +1.093 / 23–1 | +1.057 / +794 / 22–2 |
| HG | Feste vier Abschnitte | +634 / +428 / 17–7 | +421 / +259 / 17–7 |
| HG | Ohne Abschlag für fehlende Sicht | +7 / −77 / 8–8 | +143 / +40 / 12–8 |
| HG | Fehlendes Urteil als Fehler | +240 / +125 / 15–5 | +463 / +318 / 19–5 |
| HG | GF-Vorwissen ohne Probe | +277 / +137 / 14–10 | +164 / −29 / 13–10 |
| HK | HG mit vier Einheiten pro Abschnitt | −21 / −132 / 12–12 | +39 / −111 / 11–13 |
| HK | Flexible Sofortausgabe | −150 / −232 / 9–13 | −89 / −163 / 13–11 |
| HK | Rest gleichmäßig verteilen | −80 / −165 / 12–11 | −60 / −213 / 11–13 |

### HC · Eine freiwillige dritte Frage

Die dritte Stimme startet wie bei [GV](PT11GV_RESULTS.md) ohne gelernte Antwortzähler. Ihr Erkundungsbonus nimmt den doppelten vor Kosten geschätzten GF-Ertrag, gewichtet ihn mit der erwarteten Sichtbarkeit und teilt ihn durch eins plus die Zahl der bereits gebuchten Drittfragen dieser Gruppe. Der Faktor zwei ist eine feste Heuristik. [GF](PT11GF_RESULTS.md) maximiert die Summe der Gebote unter der gemeinsamen Grenze. So kann eine bessere eigene Lektion den Zuschlag erhalten. Eine Probe bezeichnet bei HC eine gebuchte Drittfrage mit nichtpositivem Einzelwert vor dem Bonus. Bei GV ist es die reservierte Pflichtfrage.

Im Wechsel entfallen 165 Proben für 219 Einheiten auf HC, davon 35 für 41 in der kleinsten Gruppe. GV verlangt 547 für 875, davon 187 für 433 in der kleinsten Gruppe. Das Sparen hilft gegenüber der Pflicht. Gegen das vollständige Weglassen des seltenen Bonus gewinnt HC in der kleinen Gruppe keine einzige richtige Anwendung und verliert neun. Ohne Bonus erhält die zunächst neutrale dritte Stimme dort keine erste Gelegenheit.

### HG · Fehlendes Urteil und falsche Auskunft

HG schätzt die Sicht aus den letzten vier geschlossenen Abschnitten. Für bezahlte Drittstimmen zählen die letzten acht beurteilbaren Antworten einschließlich beobachtbarer Ausfälle, mit drei günstigen Vorbeobachtungen und symmetrischer Fehlerannahme. Fehlende Wahrheitsurteile verändern die Korrektheitszählung einer gegebenen Antwort nicht. Für die offenen Stimmen und Nachfrage läuft die Auswahl aus [GR](PT11GR_RESULTS.md) weiter. Die kurze Kontrolle verwendet überall vier Abschnitte. Die Kontrolle ohne Sichtabschlag setzt allein den Multiplikator des Erkundungsbonus auf eins. HG ändert gegenüber HC mehrere Annahmen gleichzeitig.

Im Wechsel erklärt die seltene Gruppe das Risiko. Gegenüber HC gehen zwölf richtige Nutzungen netto verloren, hinzu kommen 28 falsche Freigaben und 23 zusätzliche Ausgaben. Zusammen sind das 147 Punkte. Der Vergleich mit GF-Vorwissen fällt ohne die zwei größten Vorteile von +164 auf −29. Eine sichere Regel zum Erkennen eines Widerspruchs in kleinen Gruppen bleibt offen.

### HK · Welche Ausgabe kann warten?

Drei Abschnitte teilen zwölf Einheiten. HK schätzt aus bis zu sechs vergangenen Angebotslisten den Ertrag der vierten verfügbaren Kosteneinheit. Dafür wird je Frage die Option mit dem höchsten geschätzten Mehrwert pro Preis berücksichtigt. Der Mittelwert, mit dem Verhältnis von späterem Regelbudget zu aktuellem Rest gewichtet, mindert die heutigen Gebote je Kosteneinheit. Im letzten Abschnitt ist der Abschlag null. Die Sofortausgabe lässt diesen Abschlag immer weg.

Im Wechsel ist der Abschlag 338 von 576 Mal positiv. HK gibt in einzelnen Abschnitten insgesamt 254 Einheiten über den üblichen vier aus. Darin stecken Vorziehen und Übertragen. 613 von 2.304 Einheiten verfallen. Die Sofortausgabe lässt 496 verfallen und gewinnt 89 Nettopunkte. Gegen HG bei festem Budget gewinnt HK 140 Punkte in der seltenen Gruppe, über alle Gruppen nur 39. Das Vorabziel bleibt offen.

## HO und HS · Abbruch vor und nach der Bestätigung

Der [neue Empfänger](../src/vibeweights/lessons11ho.py) nutzt die SQLite-Transaktion, die unabhängige GI-Lesung und die Wiederherstellung aus [GX](PT11GX_RESULTS.md). Ein unveränderlicher Lehrplan bindet die Reihenfolge der Leistungen an Empfänger, Preis und Ergebnis. Ein Wechsel der Zuständigkeit entwertet ungenutzte Reservierungen für diesen Bereich. Eine spätere Rückmeldung darf nur unter der ursprünglichen Berechtigung gutgeschrieben werden. Die Wartefrist entspricht zwei weiteren Einzelentscheidungen. Die letzten beiden Rückmeldungen schließen am Ende ab.

Der [Messlauf](../scripts/school11ho.py) beendet je Verlauf einen frischen Kindprozess nach Aktualisierung der Quittung vor dem SQL-Abschluss. Der nächste Leser muss den alten Stand vorfinden. Derselbe Auftrag wird neu vorgelegt und der Schreiber beendet sich direkt nach der Bestätigung vor Ausgabe einer Antwort. Der nächste Leser muss den neuen Stand vorfinden und die erneute Vorlage ablehnen. Der Referenzlauf ohne Abbruch wird nach jeder Veröffentlichung verglichen.

| Prüfung | Veröffentlichungen | Abgewiesen | Verzicht / Kosten 1 / Kosten 2 | Bezahlt | Gültige / erloschene Ergebnisse | Gutgeschrieben |
|---|---:|---:|---:|---:|---:|---:|
| HO, Wechsel und Rückkehr | 30 | 10 | 2 / 3 / 3 | 9 | 6 / 2 | 44 |
| HS, erste Prüfgruppe | 72 | 6 | 12 / 4 / 8 | 20 | 24 / 0 | 431 |
| HS, erste Transfergruppe | 72 | 6 | 12 / 4 / 8 | 20 | 24 / 0 | 491 |

**HO** verwendet acht vorgegebene lokale Entscheidungen. Die beiden erloschenen Rückmeldungen betreffen bezahlte Leistungen. Der zwischenzeitliche Entzug mit Rückkehr zum ursprünglichen Inhaber stellt das frühere Recht nicht wieder her. Eine erneute Vergabe bleibt möglich.

**HS** bindet über die [Schnittstelle](../src/vibeweights/classroom11hs.py) alle 1.152 Entscheidungen des gemeinsamen HB-Hauptwegs an das [HB-Archiv](evidence/pt11/transfer11gz/classroom11hb.json). Davon 529 Käufe, 861 Einheiten und 21.058 richtige Teilantworten. Eine zusätzliche Bindung an Start, Leistung, Tätigkeit, Preis, Übernahme und Aktionsbits schützt auch bei gleichem Preis. Für den lokalen Versuch werden die vier Plätze abwechselnd auf zwei GI-Zuständigkeiten abgebildet. 48 Entscheidungen liefen vollständig über die Datenbank. Die tatsächliche HB-Auswahl und ihre Ergebnisse sind bei dieser Wiederholung bereits abgeschlossen. Die Brücke misst die korrekte lokale Verbuchung. Ein vollständiger Neustart des FT-Unterrichts, ein externes Zahlungssystem und ein Lerneffekt durch die nachgespielte Gutschrift sind damit nicht belegt.

## Nachbau und Grenzen

Die Nachrechnung verwendet nur die Standardbibliothek und frühere eigenständige Prüfer für GF, GR, GV und GI. Sie rekonstruiert 179.712 Entscheidungen aus den Starts, die 174 Buchungsschritte aus den archivierten GI-Grundlagen und den Preis und Ertrag der HB-Hauptentscheidungen aus dem HB-Archiv. Nur das Messprogramm und der Integrationstest lösen echte Prozessabbrüche aus. Die SQLite-Historie wird bei jedem Schreiben vollständig eingelesen. Skalierung auf lange Läufe bleibt offen. Keine Aktivierung im Weltbildkern oder in der Population.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
d=docs/evidence/pt11/transfer11gz
PYTHONHASHSEED=123 python -B -W error scripts/continuity11hc.py | cmp - "$d/continuity11hc.json"
python -B -I -S -W error "$d/verify_hc.py"
python -B -O -I -S -W error "$d/verify_hc.py"
python -B -W error -m unittest test_continuity11hc test_guard11hc test_guard11hb
```

Die letzte Wiederholung mit anderer Hash-Reihenfolge war bytegleich. Auf Linux x86_64 mit Python 3.12.16 bestanden 56 Tests in 29,184 Sekunden und dieselben 56 mit `-O` in 31,167 Sekunden. Der Testaufruf oben enthält die 19 unmittelbar betroffenen Fälle. Der größere Lauf enthielt zusätzlich `test_classroom11hb test_signals11gr test_groups11gv test_ledger11gx test_grants11gy test_guard11gy`. Keine Warnung, Überspringung oder unerwarteten Abbrüche in diesen beiden Läufen. Die isolierte Nachrechnung stimmte regulär und mit Optimierung.

Die [Gegenprüfung des Kontos](../tests/test_guard11hc.py) stellte vor der Korrektur fest, dass nach einem Wechsel zur festen Aufteilung vier Einheiten auch bei nur einer übrigen Einheit abrufbar waren. Der verfügbare Rest begrenzt jetzt jeden Modus. Ein unvollständiges HB-Fenster und die nachträgliche Kennzeichnung als Entwicklungslauf wurden an der direkten Schnittstelle akzeptiert. Produktionsdaten verlangen jetzt das vollständige festgelegte Archiv. Der Entwicklungspfad erfordert eine ausdrückliche Angabe durch den Aufrufer. Die [unabhängige HB-Prüfung](../tests/test_guard11hb.py) fand zusätzlich einen fremden Schüler und eine ausgelassene Unterrichtsperiode, für die der Empfänger zuvor eine Abbuchung zuließ. Beide Fälle werden jetzt vor Ausgabe des Angebots abgewiesen. Die regulären Messläufe wechseln den Modus nicht und halten die Reihenfolge der Schüler ein.
