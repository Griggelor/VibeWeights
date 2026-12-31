# PT11JL · Was lohnt eine zweite Auskunft?

[Vorabplan](PT11JL_PLAN.md) · [Festlegung fe5d48c](https://github.com/Griggelor/VibeWeights/commit/fe5d48c) · [Entscheidungen](../src/vibeweights/choice11jl.py) · [Tests](../tests/test_choice11jl.py)

**IF und flexibles GS bleiben die Referenzen.** Der Filter schätzt die Zuverlässigkeit nach einem Wechsel genauer. Bei gleichem Etat löst die einfachere Wahl zweier verschiedener Lektionen mehr Dreier, verliert aber bei seltenen Aufgaben. Die gelernte Reserve ändert zwei von 72 Vergaben und gewinnt vier Teiltreffer. Einschließlich der Lernkosten fehlen 45 Teiltreffer. Kein Einsatz in der aktiven Population.

## JL.1–8 · Wie viele Fragen helfen?

[Lauf](../scripts/ask11jl.py) · [Messdaten](evidence/pt11/transfer11ji/jl_ask.json) · [Unabhängige Nachrechnung](evidence/pt11/transfer11ji/verify_jl_ask.py)

16 Blöcke mit je 32 Aufträgen, numerische Starts 72008–72135. Jeder Auftrag beginnt nach 40 Kontakten auf einem eigenen IF-Stand. Die sechs Bedingungen teilen Aufgaben und Zufallsziehungen. Jeder Weg mit Prüfung der Zuverlässigkeit zahlt zwei sofortige Auskünfte und die spätere Auflösung der ersten Frage. Diese Auflösung steht erst nach Festlegung des Kopfes bereit. Ein fehlender erster Bericht liefert beim Lernen keinen Beleg. Für das Fenster verstreicht trotzdem ein Auftrag. Der Zustandsfilter rechnet mit einem vorgegebenen Wechselrisiko von 1/16. Die Annahmen 4/5 und 1/2 sowie die Schwellen sind gesetzt. Nur das laufende Gewicht beider Zustände entsteht aus den Auflösungen. Der tatsächliche Wechselzeitpunkt bleibt unbekannt.

Die Tabelle umfasst die vier unabhängigen Bedingungen zusammen mit je 49.152 Dreiern und 49.152 Einzelaufträgen, darunter 12.288 seltene. Einzelne Bedingungen und Verfahren sind gepaart. W/N und Rest vergleichen den Filter mit der jeweiligen Zeile über 16 Blöcke, der Rest ohne die zwei besten Blockdifferenzen.

| Weg | Zusatzkontakte | Übernommen | Davon falsch | Dreier | Einzel | Selten | W/N | Rest |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Filter | 6.144 | 1.649 | 353 | 29.519 | 41.183 | 10.015 | – | – |
| Kumulativ | 6.144 | 2.262 | 530 | 29.572 | 41.237 | 10.016 | 6/10 | −85 |
| Fenster | 6.144 | 2.156 | 462 | 29.611 | 41.217 | 10.020 | 5/11 | −130 |
| Immer bestätigen | 6.144 | 1.350 | 280 | 29.536 | 41.180 | 10.026 | 5/7 | −40 |
| Zwei verschiedene Lektionen | 6.144 | 3.008 | 741 | 29.670 | 41.228 | 9.979 | 5/11 | −221 |
| JF nach Nachfrage | 6.144 | 913 | 109 | 29.463 | 41.146 | 9.924 | 9/7 | −17 |
| Drei Fehlerfragen | 6.144 | 6.144 | 1.944 | 29.462 | 41.040 | 9.918 | 6/10 | −69 |
| Drei Nachfragefragen | 6.144 | 6.144 | 1.944 | 29.250 | 40.950 | 9.924 | 10/6 | +148 |
| Eine Fehlerfrage | 2.048 | 2.048 | 632 | 29.384 | 41.112 | 9.978 | 13/3 | +79 |
| IF | 0 | 0 | 0 | 29.308 | 41.096 | 9.924 | 9/7 | +101 |

Nach den beiden unabhängigen Wechseln zusammen beträgt der Brier-Fehler der ersten Prognose auf 512 Berichten **0,212509** gegenüber 0,225430 im Fenster, 0,257097 kumulativ und 0,25 konstant. Bei einem Einbruch allein bleibt der Filter schlechter als die Konstante. Werte vor und nach Blockmitte im jeweiligen Kanal, unabhängig von einer späteren Annahme der Antwort.

| Fehleranteil | Filter | Fenster | Kumulativ | Dreier Filter | Dreier IF |
|---|---|---|---|---:|---:|
| 1/8 | 0,135 / 0,141 | 0,137 / 0,138 | 0,133 / 0,126 | 7.515 | 7.327 |
| 1/2 | 0,262 / 0,261 | 0,271 / 0,271 | 0,273 / 0,254 | 7.255 | 7.327 |
| 1/8 auf 1/2 | 0,135 / 0,274 | 0,137 / 0,294 | 0,133 / 0,318 | 7.344 | 7.327 |
| 1/2 auf 1/8 | 0,262 / 0,151 | 0,271 / 0,157 | 0,273 / 0,196 | 7.405 | 7.327 |
| Einbruch mit Kopien | 0,135 / 0,274 | 0,137 / 0,294 | 0,133 / 0,318 | 7.331 | 7.327 |
| Einbruch mit Ausfällen | 0,142 / 0,275 | 0,145 / 0,289 | 0,145 / 0,314 | 7.366 | 7.327 |

Der Filter fragt bei unabhängigen Berichten 1.817-mal von 2.048 zweimal dasselbe. Zwei unterschiedliche Lektionen mit derselben Güteschranke gewinnen 151 Dreier und verlieren 36 seltene Einzelaufträge gegen den Filter. Die ergänzende Zerlegung zeigt allein bei stabil guter Quelle 82 zusätzliche Dreier. Bei einem Einbruch verlieren die zwei Lektionen in der zweiten Hälfte 13 Dreier. Der Filter liegt gegen IF bei stabil schwacher Quelle um 72 Dreier zurück. Übereinstimmung allein reicht unter dieser Bedingung als Korrekturgrund offensichtlich nicht aus.

**Kopien und Ausfall.** Bei gleicher Frage und identischer Herkunft zählt der Bericht nur einmal. Bei unterschiedlichen Fragen sind die ersten beiden Fehler gekoppelt. Mit Kopien gewinnt der Filter gegen IF vier Dreier bei sieben gewonnenen und sieben verlorenen Blöcken. Ohne die zwei besten Blöcke fehlen 18 Dreier. Bei Ausfall gewinnt er 39, acht Blöcke gegen sieben, Rest +10. Die zwei verschiedenen Lektionen gewinnen trotzdem 55 beziehungsweise 20 Dreier gegenüber dem Filter. Sie kosten dabei drei beziehungsweise 18 seltene Einzelaufträge. Im Ausfallkanal fehlen beim Filter 238 von 1.024 sofortigen Antworten. 83-mal bewirkt die zweite Antwort allein eine Übernahme. Die spätere verbindliche Auflösung bleibt im Versuch verfügbar.

**Aufwand.** 30.720 Entscheidungen mit 76.800 Zusatzkontakten, darin 18.432 Auflösungen und 2.308 ausgefallene Sofortkontakte. Je Weg und Bedingung kommen 20.480 Anfangskontakte hinzu. Derselbe Ausgangszustand wird einmal erzeugt. Gleiche IF-Aktualisierungen innerhalb eines Auftrags teilen Rechenarbeit, jeder Weg erhält seine eigene Rechnung. Frühere Kalibrierung und Gebertraining liegen außerhalb des Zusatzetats.

## JL.9–15 · Preis vor dem Kauf

[Lauf](../scripts/reserve11jl.py) · [Messdaten](evidence/pt11/transfer11ji/jl_reserve.json) · [Unabhängige Nachrechnung](evidence/pt11/transfer11ji/verify_jl_reserve.py)

FT 75000–77111. 48 Lerngruppen mit je drei Paaren. Vor den Käufen entstehen zwölf Merkmale aus den öffentlichen GS-Geboten und deren möglicher Zuteilung. Vier lineare Schätzungen lernen die sichtbaren frühen und späten Teiltreffer mit und ohne Reserve. Der Mittelwert wird jeweils vor dem Lernen auf Millionstel gerundet und abgezogen. Nur die tatsächlich bezahlte Wahl des randomisierten Weges geht ein. Auf 16 getrennten Gruppen werden beide Wege ab gleichem Stand ausgeführt und bezahlt. Ein vorheriger Münzwurf legt die Fortsetzung fest.

Mittlere quadratische Fehler auf den 48 gepaarten Differenzen. Der Summenfehler berücksichtigt auch die gemeinsame Abweichung der beiden Prognosen.

| Schätzung | Früh | Spät | Summe | Summe Etat 2 | Summe Etat 3 |
|---|---:|---:|---:|---:|---:|
| Gebote | 13,465 | 20,071 | 38,028 | 32,887 | 42,758 |
| Einheitlich | 14,201 | 21,166 | 39,635 | 32,869 | 45,860 |
| JF je Etat | 14,292 | 23,728 | 38,143 | 40,835 | 35,666 |
| Null | 14,271 | 17,896 | 35,917 | 34,565 | 37,160 |

Die Gebote verbessern vor allem die frühe Schätzung. Beim späteren Ertrag ist die Nullprognose insgesamt genauer. Bei zwei Einheiten verliert die Reserve in 23 Paaren früh 25 und spät sechs sichtbare Teiltreffer. Bei drei Einheiten gewinnt sie in 25 Paaren früh zwölf und spät 31. Die Annahme eines stets frühen Schadens und späten Gewinns trägt auf diesen Gruppen nicht.

| Regel auf 24 Prüfgruppen | Früh / spät bezahlt | Geänderte Käufe | Richtige Teile | Sichtbar | Selten |
|---|---:|---:|---:|---:|---:|
| Gebote | 176 / 2 | 2 | 10.719 | 7.323 | 2.567 |
| GS | 178 / 0 | 0 | 10.715 | 7.323 | 2.563 |
| Ständige Reserve | 106 / 72 | 72 | 10.715 | 7.261 | 2.513 |
| JF je Etat | 144 / 34 | 34 | 10.668 | 7.267 | 2.534 |
| Einheitlich | 178 / 0 | 0 | 10.715 | 7.323 | 2.563 |
| Nur spät | 171 / 7 | 7 | 10.690 | 7.308 | 2.562 |

Die Regel reserviert nur im letzten Paar der Gruppen 66 und 73 bei Etat drei. Den Vorsprung von vier richtigen Teilen gegenüber GS liefert eine einzige Gruppe. Gegen die ständige Reserve stehen elf Siege elf Niederlagen gegenüber. Gegen JF je Etat und gegen die rein späte Prognose bleibt nach Abzug der zwei besten Gruppen jeweils ein Treffer übrig.

Die zusätzliche Auslassungsprobe entfernt jeweils eine Lerngruppe und schätzt erneut auf den unveränderten 72 öffentlichen GS-Angebotslagen. Nur zehn von 48 Wiederholungen wählen dieselben Reserven. 21 wählen gar keine, eine wählt 28. Die zwei ursprünglich ausgewählten Fälle werden 27- und 25-mal gewählt. Dies ist eine Prüfung der Entscheidungsstabilität ohne neue Käufe oder Aussagen über andere Unterrichtsverläufe.

**Gesamtkosten.** Je 367 Einheiten im Anlauf. 20.859 richtige Teile gegen 20.908 mit durchgehendem GS. Einschließlich Prüfung **31.578 gegen 31.623** bei je 545 Einheiten, 26 seltene Teile weniger, 18 Gruppen gewonnen, 19 verloren, Rest −73. Der Forschungsaufwand aller Wege beträgt 2 × 367 im Anlauf, 2 × 121 zur Preiskontrolle und 6 × 178 in der Prüfung, zusammen 2.044 Einheiten ohne Rest. Hinzu kommen rechnerisch 6.528 Anfangsfragen bei sechs je Schüler und Verlauf sowie 52.224 Anwendungen. Alle 6.528 exportierten Köpfe lieferten im isolierten Prozess identische Antworten. Gebertraining außerhalb des Etats.

## JL.16 · Nachbau und Grenzen

Im Projektstamm mit Python 3.12.16 und NumPy 2.3.5. Die beiden Nachrechner verwenden ältere unabhängige Leser und archivierte Gewichte ohne Projektimporte. Die [Gegenprobe](evidence/pt11/transfer11ji/verify_jl_sensitivity.py) prüft 19 Änderungen im Speicher und die Auslassungen. Für die veränderten Fragebelege wird der erste Block einmal unabhängig rekonstruiert, jede Änderung muss bereits an diesem Block scheitern. Die [Tabellen](evidence/pt11/transfer11ji/report_jl.py) erläutern die Messdaten.

```bash
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=docs/evidence/pt11/transfer11ji
python -B -W error -m unittest test_choice11jl test_budget11jf
python -B -O -W error -m unittest test_choice11jl
for task in ask reserve
do
  PYTHONHASHSEED=21 python -B -W error scripts/"${task}"11jl.py | cmp - "$d/jl_${task}.json"
  PYTHONHASHSEED=91 python -B -O -W error scripts/"${task}"11jl.py | cmp - "$d/jl_${task}.json"
  python -B -I -S -W error "$d/verify_jl_${task}.py"
done
python -B -I -S -W error "$d/verify_jl_sensitivity.py"
python -B -I -S -W error "$d/report_jl.py"
```

14 JF-Tests in 2,538 s. Die zusätzliche Gegenprobe zur falschen Gruppenzuordnung scheiterte zunächst an vier unnötigen Schülerstarts vor der Ablehnung. Die Gruppenzuordnung wird jetzt vor der Initialisierung geprüft. Danach bestanden alle 14 JL-Tests in 3,829 s und optimiert in 2,371 s. Keine Auslassung oder Warnung. Frageversuch 52,219 und 73,512 s mit 299.785 identischen Bytes. Reserve im ersten gültigen Durchlauf vor dem Vorziehen der Gruppenprüfung 145,413 s, erneut danach in 169,151 s und optimiert in 152,066 s, jeweils 59.908 identische Bytes. Unabhängige Rekonstruktionen in 70,657 und 14,043 s. 19 von 19 Mutationen erkannt, Zusatzprüfung 40,577 s. Teils gleichzeitige lokale Wandzeiten, kein Geschwindigkeitsvergleich.

**Weiter prüfen.** Bei Rückfragen auf neuen Fällen die zwei verschiedenen Lektionen mit erlernter Annahme gegen den Schutz seltener Aufgaben abwägen. Bei Reserven zuerst prüfen, welche vorab bekannten Merkmale die späte Wirkung überhaupt vorhersagen. Die beiden Lehrwelten bleiben getrennte Simulationen. Keine Aussage zu realen Sprachaufgaben, menschlichen Antwortzeiten oder Zielhardware.
