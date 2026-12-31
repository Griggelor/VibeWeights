# PT11JY bis KJ · Wie lange helfen fremde Gewichte?

**31. Dezember 2026** · [Ausgangspunkt nach JX](https://github.com/Griggelor/VibeWeights/commit/b96d75caec85d3d84b04fe60d1870dab4a657329) · [Getesteter Code](https://github.com/Griggelor/VibeWeights/commit/049b552b723f3127862ea6cb1ead46cea68a2e4a) · [Messarchiv](evidence/pt11/utility11jy/index.json) · [Nächste Schritte](BACKLOG.md#nächste-arbeitspakete)

**Der wichtigste Befund ist der abnehmende Zusatznutzen.** In den zwölf tatsächlich aktivierten Fällen des Hauptversuchs beantwortet der eigene Kopf vor der neuen Lehre 1.766 von 2.400 Anfragen richtig. Die von ihm ausgewählten Beiträge bringen ihn auf 1.805. Nach weiterer Lehre steigt die Eigenleistung auf 1.875. Mit denselben Beiträgen sind es 1.881, nach Neuzuordnung und neuer Stärke 1.876. Das gemeinsame Modell lernt weiter. Der stärkere eigene Kopf holt fast den gesamten Vorsprung auf. [KI](PT11KI_RESULTS.md) hält dafür die Prüfantworten und gewählten Verfahren konstant. Die zwölf Fälle sind eine durch das Verfahren ausgewählte Teilmenge.

## Entwicklung und Entscheidungen

Die 128 nummerierten Punkte in zwölf Stufen umfassen Implementierung, Vergleiche, Gegenproben und Auswertung. Die Einzelpunkte sind nachstehend den jeweiligen Versuchen zugeordnet. Auch ein Versuch mit verfehltem Hauptziel ist als abgeschlossen dokumentiert.

| Stufe | Punkte | Nachweis und Konsequenz |
|---|---:|---|
| [JY](PT11JY_PLAN.md) | 15 | [Wirkung einzelner Gewichte](PT11JY_RESULTS.md). Bei halb passenden Quellen nach Revision +42 gegen lokal, feste Hälfte +63. Die drei lokalen Faltungen reichen zur Wahl der Stärke nicht aus. |
| [JZ](PT11JZ_PLAN.md) | 9 | [Verfasser trennen](PT11JZ_RESULTS.md). 40 Anliegen, fünf getrennte Verwendungen. Ein Platzhalter erreichte anfangs den Unterricht. Filter, Regression und vollständige Wiederholung. |
| [KA](PT11KA_PLAN.md) | 11 | [Unterricht oder Gewichte kaufen](PT11KA_RESULTS.md). 88.704 Entscheidungen. Prüfung nach jeder Rückmeldung verliert in vier Zeitlagen gegen die Verdopplung der Abstände. Teure Aktionen lohnen selten. |
| [KB](PT11KB_PLAN.md) | 18 | [Dritter Kandidat](PT11KB_RESULTS.md). Ein zusätzlicher Treffer auf Fashion-MNIST und 44 auf KMNIST. Nur auf einem Bestand genügend Schulsiege. |
| [KC](PT11KC_PLAN.md) | 8 | [Wiederholte Revision](PT11KC_RESULTS.md). Alle 52 Stände und 64.064 Antworten entsprechen einem Neuaufbau. Mit passenden Quellen nach der Lehre 3.710 statt 3.424 von 4.928. 526 Korrekturen und 240 neue Fehler. Bei vierfachem Schadenpreis −434. |
| [KD](PT11KD_PLAN.md) | 13 | [Folgen aus früheren Eingriffen lernen](PT11KD_RESULTS.md). 2.663 Eingriffe. Auf einer neuen Verfassergruppe bei gemischten Angeboten 7.886 richtige Anwendungen, lokal 7.884 und feste Viertelstärke 7.894. |
| [KE](PT11KE_PLAN.md) | 18 | [Veto beider Geber](PT11KE_RESULTS.md). Die gelernte Grenze mit Zustimmung erreicht 5.937 und 4.283 von je 8.000. Sie übertrifft die vorab gesetzten Zwei- und Dreierkontrollen. Die reine Zustimmung ist mit 5.938 und 4.290 noch stärker. |
| [KF](PT11KF_PLAN.md) | 9 | [Verschiedene Klassenzahlen](PT11KF_RESULTS.md). Unterschiedlich große Quellen werden verarbeitet und einzeln entzogen. Die erste Regel enthält sich vollständig. Die anschließende Diagnose gewinnt keinen Vorteil. |
| [KG](PT11KG_PLAN.md) | 10 | [Geber gemeinsam beurteilen](PT11KG_RESULTS.md). 2.800 Kombinationen. Keine Verluste bei vollständig fremden Quellen, aber kompletter Verzicht auch bei einer einzeln angebotenen passenden Zeile. Hauptvergleich 7.555, lokal 7.554 und KD 7.597. |
| [KH](PT11KH_PLAN.md) | 5 | [Bedienbare Offline-Demo](PT11KH_RESULTS.md). Gemeinsame Wahl, Einzelentzug, abgetrennter Einsatz und vollständige Rückkehr. Synthetisch vier Treffer mit beiden Gebern, einer ohne beide. |
| [KI](PT11KI_PLAN.md) | 6 | [Wirkung vor und nach Eigenlehre](PT11KI_RESULTS.md). Der relative Vorteil in den aktiven Fällen sinkt von +39 auf +6 beim Wechsel der Eigengewichte und auf +1 nach erneuter Anpassung. |
| [KJ](PT11KJ_PLAN.md) | 6 | [Kreuzprüfung nach weiterer Lehre](PT11KJ_RESULTS.md). 144 Faltungen und 3.600 Kombinationen. 7.551 Treffer. Die Kontrolle ohne Abschlag erzielt 7.592. Beide bleiben hinter KD auf diesen bereits bekannten Aufgaben. |

Die Eigenleistungen der JZ-Prüfgruppen sind verschieden. Vergleiche zwischen Verfahren sind nur innerhalb desselben Versuchs mit identischen Fragen und Lernständen sinnvoll. Je Schule und Phase werden häufig dieselben Testeingaben erneut verwendet. Die Zahl der Anwendungen ist keine Zahl unabhängiger Personen, Bilder oder Fragen. Die Schulvergleiche und der Rest ohne die zwei besten Schuldifferenzen sind Robustheitsprüfungen, keine statistischen Signifikanznachweise.

## Was die Architektur jetzt kann

Die Vorgabe des Projektinitiators ist eine erweiterbare, selbst lernende Population mit einzeln austauschbaren Kompetenzen und geschütztem Weltbildkern. Die Entwicklung wählte Kodierung, Aufteilung, Kosten, Interventionsstärken, Kontrollen und Erfolgskriterien. Spezialisierte Agenten bearbeiteten parallel Unterrichtskosten, Bildvergleiche, Quellenrevision und voneinander getrennte Nachrechnungen. Im gemeinsamen Code und in der Gegenprüfung entstanden unter anderem die Platzhalterkorrektur, die stabile Behandlung gleichwertiger Zuordnungen und der Schutz vor ungültigen oder nachträglich veränderten Auswahlzuständen.

Der Empfänger lernt die Gewichtsrichtungen aus seinen Lektionen und ordnet anonyme Beiträge anhand dieser Gewichte zu. Er schätzt die Folgen, wählt bei KG selbst Quellen und Verfahren und bildet einen einsatzfähigen Kopf. Die Wahl der angebotenen Quellen und der fachlichen Fehlerkosten bleibt beim Betreiber. Die experimentellen Gitter und Klassenzahlen sind keine Grenzen der aktiven Population. KG verarbeitet im Versuch zwei Quellen gleicher Größe. KF ist der getrennte Versuch mit unterschiedlich großen Quellen. Eine einzelne anonyme Gewichtszeile beweist keine gemeinsame Bedeutung.

Der JO-Kopf lässt sich ohne Geber, ursprüngliche Lektionen und Lerncode anwenden. Für einen zuverlässigen späteren Entzug braucht es den getrennten lokalen Lernstand und die verbliebenen Quellen. Alte Exporte bleiben bestehen. Die Kontrolle exakter Kopien erkennt weder eine gemeinsame Herkunft verschiedener Pakete noch eine Identität des Senders. Es gab keinen Import eines fremden Großmodells, keine Änderung von Cale, Weltbildkern oder aktiver Population und keine automatische Freigabe. KC ist für bekannte gleichbedeutende Klassen gedacht. Das kleine KH-Beispiel belegt einen realen Programmweg, keine allgemeine Leistungsüberlegenheit.

## Nachbau und Prüfungen

[Windows-Paket mit Anleitung](PT11KH_RESULTS.md#gemeinsames-testpaket) · [GitHub-Regression und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/53009810460) · [JY bis KF, Sprachversuche](https://github.com/Griggelor/VibeWeights/actions/runs/53007736168) · [KB und KE, vier Bildläufe](https://github.com/Griggelor/VibeWeights/actions/runs/53007272444) · [KG und KH](https://github.com/Griggelor/VibeWeights/actions/runs/53008635310) · [KI und KJ](https://github.com/Griggelor/VibeWeights/actions/runs/53009810511).

Im Projektstamm mit Python 3.12 und NumPy 2.3.5. Die erste Prüfung braucht nur Python. Die nächsten Zeilen prüfen die mitgelieferten UCI-Ergebnisse, die Regression und die temporäre Demo. Ohne eigene Daten sind weder externe Dienste noch persönliche Beispiele nötig.

```bash
d=docs/evidence/pt11/utility11jy
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -S -B "$d/verify.py"
python -I -S -B "$d/verify.py" --local
python -B -W error -m unittest $(cat "$d/regression.txt")
python -I -B -W error "$d/demo_kh.py"
```

Die Dateien und eingefrorenen Downloadpfade stehen im [Sprachworkflow](../.github/workflows/pt11jy-check.yml), im [KG-Lauf](../.github/workflows/pt11kg-check.yml), in der [Revisionsdiagnose](../.github/workflows/pt11kj-check.yml) und im [Bildworkflow](../.github/workflows/pt11kb-check.yml). Für die Textprüfungen gehören data_full.json, domains.json, train.csv, test.csv, categories.json und home.csv in denselben Eingabeordner. Die Herkunft und Nutzungsbedingungen sind in [JZ](PT11JZ_PLAN.md), [JO](PT11JO_PLAN.md), [JS](PT11JS_PLAN.md) und [JI](COURSE11JI.md#eingaben-und-unabhängigkeit) verlinkt. Die externen Eingaben werden im neuen Archiv nicht weitergegeben. Mit den passenden Verzeichnissen sind die folgenden Prüfungen getrennt oder gemeinsam ausführbar.

```bash
python -I -S -B "$d/verify.py" --text /pfad/zu/requests
python -I -S -B "$d/verify.py" --fashion /pfad/zu/fashion --kmnist /pfad/zu/kmnist
python -I -S -B "$d/report_kd.py"
python -I -S -B "$d/report_kg.py"
python -I -S -B "$d/report_kj.py"
```

Die Prüfer rekonstruieren die Berechnungen aus den Eingabedateien getrennt vom Produktcode. Einige importieren Nachrechner früherer Stufen. Die isolierte Anwendung der Einsatzköpfe ist davon unabhängig. Die Inventarprüfung bindet 42 Dateien einschließlich Messungen, Modell, Werkzeuge, Nachrechner und Testliste. 45 Veränderungen, darunter ein fehlendes Ergebnis und eine überzählige Datei, wurden abgewiesen. Das Inventar ist eine Konsistenzprüfung gegen den Git-Stand, keine Bestätigung der Identität eines Gebers.

## Prüfstand am 31. Dezember

- GitHub hat auf dem oben genannten Code 3.153 PT11-Tests in 174,693 s bestanden. Studio hat die vorherigen Prüfdaten wiederhergestellt, sieben und drei zusätzliche Tests sowie die Browserläufe BL, BM und BN einschließlich Entzug und Wiederaufnahme bestanden. Eine erste lokale Verbindungsprobe beim Neustart traf den Server vor seiner Bereitschaft. Der anschließende Lauf war erfolgreich. Der Browserbericht weist für drei Sitzungen bei 390 Pixeln Breite keine Fehler aus.
- Lokal wurden die 105 älteren Module nach Ergänzung fehlender Dateien zunächst mit 732 Tests bestätigt. Danach 820 bis KF und 847 bis KH. Auf dem Stand bis KH liefen diese 847 Tests zusammen in 381,022 s. Die zehn zusätzlichen KJ-Tests liefen getrennt in 2,229 s. Die aktuelle Testliste umfasst somit 857 Tests in 116 Modulen. Alle 125 neuen Tests bestanden außerdem gemeinsam mit Optimierung in 50,830 s. Die Mengen überschneiden sich mit GitHub und den 104 Pakettests. Sie werden nicht zu einer Gesamtzahl addiert.
- Die neun Sprach- und Diagnoseläufe wurden aus den gebundenen Originalen neu gerechnet. Vier Bildläufe auf GitHub reproduzieren die externen Ergebnisse, die beiden UCI-Rechnungen liefen auch lokal. Geprüft wurden außerdem die lokale Konsistenz des Inventars, alle neun Auswertungsprogramme und beide entpackten Demos. Einzelzeiten stammen von verschiedenen Rechnern und unter unterschiedlicher Last.
- Die erste lokale KH-Probe enthielt noch einen weniger strengen Test zur Bereinigung der Demo. Das endgültige Paket wurde einschließlich der verschärften Prüfung neu gebaut. Seine 45 Dateien und das vollständige ZIP stimmen mit dem von GitHub heruntergeladenen Windows-Bau überein. Das KC-Paket ist im gemeinsamen Paket funktional enthalten.

## Grenzen und Konsequenz

Gruppe 7 ist nach der Korrektur Entwicklung. Die Gewichte für KD wurden vor der ersten Anwendung auf Gruppe 8 im Repository gebunden. Gruppe 9 wurde für KG verwendet. KI und KJ erklären und prüfen dieselben Fälle nachträglich. Auch die geplanten Fashion- und KMNIST-Reserven sind verwendet. Keine Optimierung der Schwellen auf diesen Gruppen als neue Bestätigung ausgeben.

Die nächste Frage ist, ob der Zeitgewinn einer früh verwendeten externen Kompetenz die Kosten und Fehler bis zum selbständigen Beherrschen der Aufgabe rechtfertigt. Dafür [KK und Folgeaufgaben](BACKLOG.md#nächste-arbeitspakete) auf neuen Aufgaben prüfen. Eine operative Freigabe setzt eine Entscheidung zu akzeptablen Fehlkosten, vertrauenswürdigen Quellen und dem Umgang mit Altständen voraus.
