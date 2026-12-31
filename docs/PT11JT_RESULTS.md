# PT11JT · Lohnt ein Wechsel der Frageregel?

[Vorabplan](PT11JT_PLAN.md) · [Festlegung 73a07b2](https://github.com/Griggelor/VibeWeights/commit/73a07b2) · [Entscheidungen](../src/vibeweights/batch11jt.py) · [Lauf](../scripts/batch11jt.py) · [Tests](../tests/test_batch11jt.py) · [Messdaten](evidence/pt11/transfer11ji/jt.json)

**Den Wechsel nach 30 Fragen verwerfen.** Auf Banking77 fehlen dabei 111 Treffer gegenüber durchgehender gewichteter Abdeckung. Die adaptive Wahl gewinnt zwölf Treffer gegen diese Referenz, verteilt auf vier gewonnene und vier verlorene Schulen. Bei den neuen Anliegen fehlt ihr ein Treffer. Der Nutzen der Anpassung ist damit nicht bestätigt.

**Reichweite des Ausschlusses aus JT.1.** Bereinigt werden Training und Prüfung von Banking77 gemeinsam. Drei Prüfvektoren finden sich auch im früheren CLINC-Training. Der JT-Klassifikator verwendet keine CLINC-Gewichte und keinen CLINC-Unterricht. Siehe [gemeinsame Kontrolle](COURSE11JI.md#eingaben-und-unabhängigkeit).

## JT.1–3 · Neue Anliegen ohne Themenvorgabe

Die [JS-Aufbereitung](PT11JS_PLAN.md) liefert 9.939 Lernanfragen und 3.016 Testanfragen. Das erste Vorkommen jedes exakt gleichen Vektors bleibt erhalten, Training zuerst. Der Versuch verwendet die bereinigten Testpositionen 16 bis vor 32 jeder Klasse, getrennt von JS. Alle 77 Anliegen stehen gemeinsam zur Auswahl. Die acht Schulen mit den Starts 78100–78107 variieren den Unterricht und die zunächst unbekannten Anliegen. Sie teilen dieselben 1.232 Prüfanfragen.

Je Schule werden 25 zufällige Anliegen anfangs ausgelassen. 52 Anliegen mit je drei gekauften Anfragen bilden die Ausgangsgewichte. Vier weitere Anfragen je Klasse liegen in einem gemischten Vorrat, ohne für den Empfänger sichtbare Zuordnung. Die Buchführung kostet pro Weg und Schule 156 Anfangsantworten und 90 Klärungen aus 308 Möglichkeiten. In 18 Runden werden jeweils fünf eigene Vorhersagen und die dazugehörigen Fragen vor der ersten Antwort festgelegt. Für die Abdeckung zählt eine schon geplante Anfrage innerhalb der Runde als vergeben. Die Klassenrichtung ändert sich erst nach Empfang der vollständigen Antworten.

## JT.4–6 · Vorgegebene Regeln und gelernte Gewichte

Wie in [JP](PT11JP_RESULTS.md) lernt der Empfänger je belehrtem Anliegen eine normierte Richtung. Ungelernte Anliegen können keine Entscheidung gewinnen. Bei der gewichteten Abdeckung zählen Ähnlichkeitsgewinne zu anderen Anfragen umso stärker, je kleiner deren Abstand zwischen den zwei höchsten Klassensignalen ist. Bei Wahl nach kleinstem Abstand zählt nur dieser Abstand der ausgewählten Anfrage. Beide Regeln und die Schaltschwellen sind vorgegeben.

Der Hauptkandidat wechselt in jeder Schule nach sechs Fünferrunden von gewichteter Abdeckung auf den kleinsten Abstand. Die adaptive Wahl beginnt mit zwei Runden Abdeckung. Danach zählen die erstmals erkannten Anliegen in den letzten zehn Auflösungen. Bei mindestens zwei solchen Entdeckungen gilt wieder die Abdeckung, sonst die Abstandswahl. Die Regel wählt in den acht Schulen die Abdeckung 14, 10, 12, 14, 10, 16, 14 und 11 von 18 Mal. Sie wechselt jeweils 3, 3, 3, 5, 3, 1, 2 und 3 Mal. In sieben Schulen kehrt sie also wenigstens einmal zur Abdeckung zurück.

## JT.7–8 · Vergleich bei gleichem Preis

Ausgangswert 3.050 richtige Antworten über 9.856 Anwendungen. 3.200 Anwendungen betreffen zunächst unbekannte Anliegen, 6.656 bereits unterrichtete. Die vier Zahlenspalten links zählen alle richtigen Antworten nach der jeweiligen Zahl weiterer Fragen. Rechts stehen die letzten Ergebnisse auf neuen und bekannten Anliegen, der Verlust anfangs richtiger Antworten und die Zahl mindestens einmal entdeckter neuer Anliegen von 200.

| Wahl | 15 | 30 | 60 | 90 | Neu | Bekannt | Verlust | Entdeckt |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Wechsel nach 30 | 3.315 | 3.531 | 3.793 | 3.962 | 669 | 3.293 | 427 | 167 |
| Wechsel nach 15 | 3.315 | 3.477 | 3.747 | 3.945 | 684 | 3.261 | 421 | 173 |
| Wechsel nach 60 | 3.315 | 3.531 | 3.820 | 4.016 | 722 | 3.294 | 410 | 174 |
| Gewichtet | 3.315 | 3.531 | 3.820 | 4.073 | 758 | 3.315 | 403 | 174 |
| Einfache Abdeckung | 3.326 | 3.524 | 3.771 | 4.038 | 722 | 3.316 | 403 | 171 |
| Kleinster Abstand | 3.265 | 3.442 | 3.729 | 4.003 | 694 | 3.309 | 414 | 172 |
| Geringste Beispielähnlichkeit | 3.239 | 3.402 | 3.732 | 3.960 | 635 | 3.325 | 345 | 164 |
| Zufall | 3.189 | 3.341 | 3.579 | 3.784 | 580 | 3.204 | 454 | 148 |
| Adaptiv | 3.315 | 3.546 | 3.842 | 4.085 | 757 | 3.328 | 408 | 175 |

Der Hauptkandidat gewinnt gegen Zufall insgesamt 178 Antworten bei sieben gewonnenen und einer verlorenen Schule. Nach Abzug seiner zwei besten Schulen bleiben 94 zusätzliche Treffer. Gegen durchgehende gewichtete Abdeckung gewinnt er zwei Schulen und verliert sechs. Ohne die zwei besten Schulen fehlen 123 Treffer. Gegen durchgehende Abstandswahl fehlen insgesamt 41. Der Wechsel selbst liefert keinen stabilen Vorteil.

Die adaptive Wahl gewinnt gegenüber Zufall 301 Antworten und alle acht Schulen. Gegen die einfache Abdeckung schrumpfen 47 zusätzliche Treffer nach Entfernen der zwei stärksten Unterschiede auf −4, gegen gewichtete Abdeckung zwölf auf −27. Nur je eine Schule entdeckt bei adaptiver Wahl, durchgehender Gewichtung oder Wechsel nach 60 alle 25 neuen Anliegen. Die übrigen Wege erreichen das in keiner Schule.

**Kosten.** Jeder Weg umfasst 1.248 anfängliche und 720 spätere Antworten. Alle neun Wege kosten zusammen rechnerisch 17.712 Antworten einschließlich der je Vergleich zugerechneten gleichen Anfangslehre. Auf den ausgewählten Folgefragen selbst sind vor der Klärung 128 eigene Treffer beim Hauptkandidaten, 156 bei adaptiver Wahl, 162 bei Gewichtung, 107 bei kleinstem Abstand und 244 bei Zufall protokolliert. Der vollständige Verlauf wird getrennt von der Prüfung bewertet. Je Weg fünf Stände mit zusammen 49.280 Prüfanwendungen. Vergleichbar ist die Zahl bezahlter Antworten. Unterschiedlicher Rechenaufwand bleibt gesondert zu prüfen.

## JT.9–10 · Nachbau und Folgerung

Python 3.12.16 und NumPy 2.3.5. Im Ordner `$BANK` liegen die in JS festgelegten `train.csv`, `test.csv` und `categories.json`. [Unabhängige Nachrechnung](evidence/pt11/transfer11ji/verify_jt.py) aus den Originaldateien und [Auswertung](evidence/pt11/transfer11ji/report_jt.py). Nur aggregierte Zahlen, Prüfsummen und Versuchskennungen liegen im Archiv.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=docs/evidence/pt11/transfer11ji
python -B -W error -m unittest test_batch11jt
python -B -O -W error -m unittest test_batch11jt
PYTHONHASHSEED=21 python -B -W error scripts/batch11jt.py "$BANK" | cmp - "$d/jt.json"
PYTHONHASHSEED=91 python -B -O -W error scripts/batch11jt.py "$BANK" | cmp - "$d/jt.json"
python -B -I -W error "$d/verify_jt.py" "$d/jt.json" "$BANK"
python -B -I -S -W error "$d/report_jt.py"
```

Acht Tests in 0,568 und optimiert in 0,941 Sekunden. Keine Warnung oder Auslassung. Unvollständige Antworten blieben ohne Teilwirkung. Andere unbezahlte Antworten änderten keine einzige Wahl und keinen Kopf. Sieben manipulierte Belege im synthetischen Test erkannt. Vollständige Läufe in 22,364 und 13,393 Sekunden mit 103.918 identischen Bytes. Die unabhängige Rekonstruktion bestätigte alle 6.480 Folgeantworten, Schaltentscheidungen und Kopfstände in 16,140 Sekunden. Lokale Wandzeiten, kein Geschwindigkeitsvergleich.

**Folgerung.** Die Rangfolge aus JP reicht für eine feste Zeitregel nicht aus. Themenzahl, Bestand und Verzögerung haben sich zugleich geändert. Ein nächster Versuch sollte auf demselben Bestand den Einfluss der Rückmeldeverzögerung von der Wahl des Verfahrens trennen. Die gezeigten Ergebnisse gelten für die Klassifikation englischer Banking77-Anliegen mit korrekten Auskünften. Sie belegen weder ein offenes Sprachverständnis noch die Fähigkeit zur Finanzberatung.
