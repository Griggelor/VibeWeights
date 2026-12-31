# PT11KL · Der frühe Vorsprung von KD stammt aus einer einzigen Schule

**Über die zwölf Lektionen verfehlt KD das Nutzenziel.** Bei vollständig passenden Quellen beantwortete KD 1.031 von 3.072 neuen Fragen richtig. Der Eigenkopf kam auf 1.035, die feste halbe Beimischung auf 1.081. KD reparierte 127 Antworten und beschädigte 131 zuvor richtige. Gegen die halbe Stärke gewann KD in einer von acht Schulen.

Auf denselben 1.280 Kontrollfragen fiel der Vorsprung gegenüber dem Eigenkopf von +2 auf −23. Das erfüllt das gesonderte Kriterium für einen abnehmenden Vorteil. Für eine allgemeine Empfehlung zur frühen Übernahme reicht der Befund nicht aus. Beide zusätzlichen Treffer am Anfang stammen aus Schule 28102. Die übrigen sieben Schulen starteten mit Gleichstand.

[Vorabplan](PT11KL_PLAN.md) · [Festlegung 3cf8728b](https://github.com/Griggelor/VibeWeights/commit/3cf8728b) · [Aufteilung KK](PT11KK_PLAN.md) · [Messlauf](https://github.com/Griggelor/VibeWeights/actions/runs/53022722969) · [Antworten und Gewichtskennungen](evidence/pt11/lease11kk/kl.json) · [Auswertung](evidence/pt11/lease11kk/report_kl.py)

## KL.1 bis KL.4 · Was dem Empfänger bekannt war

Die [KK-Auswahl](evidence/pt11/lease11kk/kk.json) aus [GoEmotions](https://github.com/google-research/google-research/tree/master/goemotions) umfasst 5.888 englische Beiträge mit jeweils eigener Verfasser- und Gesprächskennung. Ziel ist eine von acht vorgegebenen Kategorien aus Urteilen annotierender Personen. Die Anordnung ist experimentell. Es geht weder um reale zeitliche Abläufe noch um den persönlichen Zustand eines Verfassers.

Jede der acht Schulen hat zwei Empfänger mit getrennten Klassenlisten. Beide Seiten zählen zusammen als eine Schule. Je Klasse erhält der Geber zehn Beispiele und der Empfänger anfangs zwei. Zwölf Lektionen bringen je zwei weitere Beispiele pro Klasse. Die Antwort fällt jeweils vor deren Auflösung. Weitere zehn Fragen je Klasse bleiben während aller 13 Lernstände ausschließlich zur Kontrolle zurück.

Alle drei Übertragungswege erhalten dieselbe anonyme Bank und dieselben Zuordnungsvorschläge. Die festen Regeln nehmen jede vorgeschlagene Zeile mit Viertel- oder halber Stärke auf. Der [eingefrorene KD-Schätzer](PT11KD_RESULTS.md) bewertet mögliche Reparaturen und Schäden bei gleichem Preis. Er kann jede vorgeschlagene Zeile ablehnen oder mit einem Viertel, der Hälfte, einfacher oder doppelter Stärke aufnehmen. Nur die Auswertung kennt die Passung. Das gemeinsame Training erhält unabhängig vom Angebot die zehn tatsächlich passenden **Beispiele** samt Zielklassen und damit zusätzliche Information.

## KL.5 und KL.6 · Vorhersagen vor dem eigenen Unterricht

Je Zeile 3.072 Anwendungen auf denselben Aufgaben. Reparaturen und neue Fehler beziehen sich auf den jeweiligen Eigenkopf. Die letzte Spalte bewertet einen neuen Fehler vierfach. Die Auswahl bleibt dabei unverändert.

| Angebot | Verfahren | Richtig | Repariert | Neu falsch | Saldo | Saldo bei vierfachem Schaden |
|---|---|---:|---:|---:|---:|---:|
| Ohne Geber | Eigenkopf | 1.035 | 0 | 0 | 0 | 0 |
| Alle Beispiele mit Ziel | Gemeinsam trainiert | 1.210 | 371 | 196 | +175 | −413 |
| 8 von 8 passend | Viertel | 1.066 | 75 | 44 | +31 | −101 |
| 8 von 8 passend | Hälfte | 1.081 | 128 | 82 | +46 | −200 |
| 8 von 8 passend | KD | 1.031 | 127 | 131 | −4 | −397 |
| 4 von 8 passend | Viertel | 1.037 | 37 | 35 | +2 | −103 |
| 4 von 8 passend | Hälfte | 1.042 | 72 | 65 | +7 | −188 |
| 4 von 8 passend | KD | 1.010 | 61 | 86 | −25 | −283 |
| Keine passend | Viertel | 1.030 | 20 | 25 | −5 | −80 |
| Keine passend | Hälfte | 1.027 | 36 | 44 | −8 | −140 |
| Keine passend | KD | 1.020 | 31 | 46 | −15 | −153 |

**Der Rückstand gegenüber halber Stärke entsteht fast vollständig durch neue Fehler.** KD repariert bei passenden Gebern eine Antwort weniger und verursacht 49 zusätzliche Fehler. Bei vierfachem Schadenpreis liegt sogar gemeinsames Training unter dem Eigenkopf. Dieser Preis ist eine Empfindlichkeitsprüfung und keine festgelegte Nutzerpräferenz.

Die Hauptprüfung verlangt mehr Treffer, mehr gewonnene als verlorene Schulen und einen positiven Rest nach Weglassen der zwei für KD günstigsten Schuldifferenzen. Die folgende Tabelle gilt bei vollständiger Passung. Auch negative Differenzen können zu den beiden größten Werten gehören.

| KD gegenüber | Differenz | Gewonnen | Gleich | Verloren | Rest aus sechs Schulen |
|---|---:|---:|---:|---:|---:|
| Eigenkopf | −4 | 2 | 3 | 3 | −17 |
| Viertel | −35 | 2 | 0 | 6 | −43 |
| Hälfte | −50 | 1 | 0 | 7 | −48 |
| Gemeinsamem Training mit mehr Information | −179 | 0 | 0 | 8 | −153 |

## KL.7 · Was sich auf identischen Kontrollfragen ändert

Bei vollständig passendem Geber erreichte der Eigenkopf zuerst 258 und zuletzt 523 Treffer von 1.280. KD verbesserte sich ebenfalls, von 260 auf 500. Auf denselben Fragen gewann der Eigenkopf über die zwölf Lektionen 265 Treffer hinzu, KD 240. Bei KD nahm der relative Vorteil in sieben Schulen ab und in einer zu. Die Abnahme beträgt zusammen 25 Treffer, nach Weglassen der zwei stärksten Abnahmen noch sieben.

| Verfahren | Treffer anfangs | Treffer zuletzt | Repariert / neu falsch anfangs | Repariert / neu falsch zuletzt |
|---|---:|---:|---:|---:|
| Gemeinsam trainiert | 430 | 549 | 257 / 85 | 90 / 64 |
| Viertel, vollständig passend | 268 | 542 | 11 / 1 | 48 / 29 |
| Hälfte, vollständig passend | 275 | 531 | 19 / 2 | 63 / 55 |
| KD, vollständig passend | 260 | 500 | 2 / 0 | 94 / 117 |
| KD, zur Hälfte passend | 258 | 511 | 0 / 0 | 48 / 60 |
| KD, vollständig fremd | 258 | 517 | 0 / 0 | 12 / 18 |

Die nächste Tabelle stellt die **wechselnden** 256 Aufgaben pro Lektion der **festen** Kontrolle gegenüber. Ein Stand zählt die bereits aufgelösten Lektionen. Bei der Kontrolle sind es in jeder Zeile dieselben 1.280 Fragen. Unter „aktiv“ stehen die vom KD-Schätzer angenommenen Zeilen von 128 möglichen, bei vollständig passendem Geber.

| Stand | Repariert in nächster Lektion | Neu falsch in nächster Lektion | KD minus lokal, Kontrolle | Aktiv | Davon doppelte Stärke |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | +2 | 1 | 0 |
| 1 | 0 | 0 | +1 | 1 | 0 |
| 2 | 1 | 3 | +9 | 7 | 4 |
| 3 | 0 | 0 | 0 | 1 | 0 |
| 4 | 6 | 1 | −2 | 16 | 8 |
| 5 | 3 | 5 | +7 | 28 | 21 |
| 6 | 7 | 8 | +3 | 34 | 29 |
| 7 | 16 | 14 | 0 | 52 | 41 |
| 8 | 18 | 26 | −12 | 72 | 56 |
| 9 | 28 | 27 | −18 | 82 | 70 |
| 10 | 27 | 32 | −15 | 83 | 71 |
| 11 | 21 | 15 | −9 | 88 | 74 |
| 12 | – | – | −23 | 82 | 71 |

Den ersten gemeinsamen Gleichstand auf der Kontrolle gab es nach drei Lektionen. Der Eigenkopf lag nach vier Lektionen vorne und fiel nach fünf und sechs wieder zurück. Ab sieben blieb er mindestens gleichauf. Ein einmaliger Gleichstand rechtfertigt daher noch keinen dauerhaften Entzug. In sechs Schulen lag KD nach einem früheren Gleichstand oder Rückstand mindestens einmal wieder vorn. Die Verläufe je Schule zeigt das [Auswertungsskript](evidence/pt11/lease11kk/report_kl.py).

**Die Beimischung ändert sich während des Lernens.** Über alle zwölf Vorhersagestände waren bei vollständiger Passung 437 der 465 von KD angenommenen Zuordnungen sachlich richtig. Am Schluss stieg die Zahl doppelt gewichteter Zeilen auf 71 von 82 aktiven. Die Befunde trennen den Einfluss wachsender eigener Erfahrung vom Einfluss dieser wechselnden Stärke nur über die festen Kontrollen. Sie erklären die Ursache des späteren Rückstands nicht abschließend.

## KL.8 und KL.9 · Entzug und Nachrechnung

Der [Versuch](../scripts/window11kl.py) vergleicht an allen 208 Ständen den Aufbau ohne Fremdbeitrag direkt mit der reinen Eigenregression. Die identischen ganzzahligen Gewichte liefern dieselbe portable Darstellung und dieselben Antworten. Pro Stand wurden elf Köpfe auf den Kontrollfragen im [isolierten JO-Prozess](../scripts/intent11jo.py) nachgerechnet. Das sind 2.288 Kopfprüfungen. Nach vollständigem Entzug bleibt die Eigenlehre erhalten. Die Versuchsanordnung sieht keine Übernahme fremder Gewichte in den lokalen Unterricht vor.

[Originaldatenlauf bei abc0faa3](https://github.com/Griggelor/VibeWeights/actions/runs/53022722969) · [Archivstand 49b4e5a3](https://github.com/Griggelor/VibeWeights/commit/49b4e5a3) · [Nachrechnung aus den KK-Matrizen](evidence/pt11/lease11kk/verify_kl.py). Die lokale Gegenprüfung ab den archivierten Klassenantworten bestätigte alle 90 Ausgabezeilen des Berichts. Die Prüfung ab den Originaldaten fand im verlinkten GitHub-Lauf statt.

Aus dem Projektstamm genügt für die Tabellen der erste Befehl. Die zweite Prüfung benötigt die separat erstellten KK-Dateien `kk.json` und `pools.npz` im Verzeichnis `POOLS` sowie NumPy.

```bash
D=docs/evidence/pt11/lease11kk
python -I -S -B "$D/report_kl.py"
python -I -B -W error "$D/verify_kl.py" "$D/kl.json" "$POOLS"
```

[KM](PT11KM_RESULTS.md) nutzt zusätzliche, vorab gespeicherte Vorhersagen für eine um zwei Runden verzögerte Auflösung. Diese Varianten und erneute Messungen derselben Kontrollfragen erhöhen die Zahl unabhängiger Fälle nicht. [KQ](PT11KQ_PLAN.md) untersucht anschließend, ob eine Zeile mehrere Klassen unterstützen kann. Die Aufgaben sind dafür Entwicklungsdaten. Keine Aktivierung im laufenden System.
