# PT11KR · Die gelernte Wahl gewinnt 16 Treffer, die feste Hälfte gewinnt 45

**Das Hauptziel ist verfehlt.** Die gelernte Wahl erreichte 3.121 richtige Antworten in 9.216 Anwendungen. Der Eigenkopf kam auf 3.105, die Wahl allein nach bisherigen Gesamtergebnissen auf 3.142 und die feste halbe Beimischung auf 3.150. Gegenüber der festen Hälfte reparierte die gelernte Wahl 36 zusätzliche Fehler, zerstörte aber 65 weitere richtige Antworten. Bei rein fremden Gebern fehlten ihr 22 Treffer zum geforderten Gleichstand mit lokal.

Auch der Zeitpunkt des Wechsels bleibt ein Problem. Bei 217 Wechseln löste die neu gewählte Methode 100 Aufgaben, die die vorherige Methode auf derselben Lektion verfehlt hätte. Umgekehrt gingen 117 richtige Antworten verloren. Wir behalten die einfacheren Verfahren als Kontrollen bei. Eine automatische Übernahme ist nicht begründet.

[Vorabplan](PT11KR_PLAN.md) · [Festlegung 0545be66](https://github.com/Griggelor/VibeWeights/commit/0545be66) · [Messstand ce7b36cb](https://github.com/Griggelor/VibeWeights/commit/ce7b36cb) · [Originaldatenlauf 53024856642](https://github.com/Griggelor/VibeWeights/actions/runs/53024856642) · [Archiv](evidence/pt11/lease11kk/kr.json) · [Auswertung](evidence/pt11/lease11kk/report_kr.py)

## KR.1 bis KR.4 · Was die Wahl lernen darf

Die acht Schulen aus [KL](PT11KL_RESULTS.md) und [KQ](PT11KQ_RESULTS.md) sind **Entwicklungsdaten**. Jede Schule enthält zwei Empfänger mit jeweils acht Klassen. Die drei gleich gewichteten Angebote haben acht, vier oder keine passenden Geberzeilen. Pro Empfänger und Angebot folgen zwölf Lektionen mit je 16 Fragen. Insgesamt sind es 576 Entscheidungen über das Mischverfahren für 9.216 Anwendungen auf **3.072 unterschiedlichen Fragen**. Die 1.280 separaten Kontrollfragen bleiben außen vor.

Der [Regler](../src/vibeweights/strategy11kr.py) lernt aus den abgeschlossenen Vergleichsläufen früherer Schulen. Vor Schule 28100 fehlt jegliche Erfahrung, deshalb bleibt er dort beim Eigenkopf. Vor Beginn der nächsten Schule steht die Schätzung fest. Beide Seiten der laufenden Schule und sämtliche ihrer Angebote bleiben bis zum Abschluss vom Training des Reglers ausgeschlossen. Der Eigenkopf erhält dagegen nach jeder Lektion neue eigene Beispiele.

Vor jeder Lektion kennt der Regler die Zahl eigener Beispiele und sechs Merkmale der Ähnlichkeit und Zuordnung zwischen Eigenkopf und anonymen Geberzeilen. Weder die tatsächliche Passung noch die Lösungen gehen in diese Entscheidung ein. Für jeden Weg schätzt die Regression Reparaturen und Schäden gegenüber lokal getrennt. Sie wählt die höchste positive Differenz aus erwarteten Reparaturen und dem angesetzten Preis der Schäden. Bei Gleichstand hat der Eigenkopf Vorrang. Die Preisvarianten verwenden dieselben Folgenschätzungen und treffen jeweils eine eigene Wahl.

## KR.5 und KR.6 · Gegen wen reicht der Vorsprung?

Der Hauptvergleich nutzt nur frühere Schulen und einfachen Schadenpreis. Reparaturen und neue Fehler beziehen sich auf den Eigenkopf. Die **Differenz** vergleicht die gelernte Wahl mit der jeweiligen Tabellenzeile. Siege und Niederlagen zählen die acht Schulen, beide Empfänger jeweils zusammen. Der Rest ist die Differenz nach Entfernen der zwei für die gelernte Wahl günstigsten Schulen. Gefordert waren gegen jede reguläre Kontrolle eine positive Differenz, mehr Siege als Niederlagen und ein positiver Rest.

| Verfahren | Richtig | Repariert | Neu falsch | Differenz | Siege ∶ Niederlagen | Rest |
|---|---:|---:|---:|---:|---:|---:|
| Gelernte Wahl | 3.121 | 272 | 256 | – | – | – |
| Nur Unterrichtsmenge | 3.116 | 293 | 282 | +5 | 4∶3 | −13 |
| Ohne Merkmale | 3.142 | 291 | 254 | −21 | 2∶4 | −34 |
| Eigenkopf | 3.105 | 0 | 0 | +16 | 5∶1 | −10 |
| Festes Viertel | 3.133 | 132 | 104 | −12 | 4∶4 | −31 |
| Feste Hälfte | 3.150 | 236 | 191 | −29 | 3∶5 | −42 |
| KD | 3.061 | 219 | 263 | +60 | 6∶1 | +26 |
| Gegenseitige Zuordnung | 3.119 | 439 | 425 | +2 | 3∶4 | −22 |
| Vollständige Zuordnung | 3.084 | 508 | 529 | +37 | 5∶3 | −11 |
| Einzelziel | 3.122 | 315 | 298 | −1 | 5∶3 | −19 |
| Projektion | 2.962 | 371 | 514 | +159 | 7∶1 | +98 |
| Beste feste Wahl im Rückblick | 3.260 | 374 | 219 | −139 | 0∶8 | −132 |

Alle drei Kriterien sind nur gegenüber KD und der Projektion erfüllt. Gegenüber lokal lauten die acht Schuldifferenzen ab 28100 in Reihenfolge **0, +1, +7, 0, −25, +13, +13, +7**. Ohne die beiden Gewinne von jeweils 13 Treffern bleibt ein Verlust von zehn.

Die Wahl ohne Merkmale verwendet das insgesamt beste bisherige Verfahren. Die Alterskontrolle kennt nur die Menge eigener Lehre. Viertel und Hälfte nutzen die teilweise JU-Zuordnung aus KL. Gegenseitige und vollständige Zuordnung übernehmen jeweils mit halber Stärke. Das Einzelziel beschränkt die korrigierte KQ-Projektion auf die stärkste eindeutige positive Zielklasse je Richtung. Der Rückblick kennt alle zwölf späteren Resultate und wählt pro Schule, Seite und Angebot ein einziges festes Verfahren. Diese Information ist beim Einsatz unerreichbar. Das gemeinsame Training aus KL hat Zugriff auf die ursprünglichen Geberbeispiele und bleibt außerhalb der Konkurrenz.

### Unterschiedliche Angebote und tatsächliche Nutzung

Pro Lage sind es 3.072 Anwendungen und 192 Verfahrenswahlen. Der Eigenkopf erreicht jeweils 1.035 Treffer. Die Zahl veränderter Köpfe beruht auf dem Vergleich der Gewichtskennungen mit dem gleich weit unterrichteten Eigenkopf. Ein gewählter Fremdweg kann ohne wirksame Zusatzzeile bleiben.

| Passung | Richtig | Repariert | Neu falsch | Saldo | Fremdweg gewählt | Kopf verändert |
|---|---:|---:|---:|---:|---:|---:|
| 8 von 8 | 1.080 | 149 | 104 | +45 | 165 | 162 |
| 4 von 8 | 1.028 | 90 | 97 | −7 | 141 | 135 |
| 0 von 8 | 1.013 | 33 | 55 | −22 | 101 | 73 |
| Zusammen | 3.121 | 272 | 256 | +16 | 407 | 370 |

Die folgende Tabelle zählt die Wahl vor einer Lektion. Bei einfachem Preis fällt die Wahl bei fremder Quelle 91-mal auf den Eigenkopf, bei passender Quelle 27-mal. Die beobachteten Unterschiede reichen für einen Schutz vor fremden Beiträgen noch nicht aus.

| Preis | Passung | Lokal | Viertel | Hälfte | KD | Gegenseitig | Vollständig | Einzelziel | Projektion |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 von 8 | 27 | 9 | 35 | 0 | 40 | 66 | 15 | 0 |
| 1 | 4 von 8 | 51 | 19 | 23 | 4 | 27 | 49 | 16 | 3 |
| 1 | 0 von 8 | 91 | 26 | 10 | 12 | 5 | 25 | 19 | 4 |
| 4 | 8 von 8 | 167 | 17 | 2 | 4 | 2 | 0 | 0 | 0 |
| 4 | 4 von 8 | 158 | 21 | 6 | 5 | 2 | 0 | 0 | 0 |
| 4 | 0 von 8 | 161 | 24 | 0 | 6 | 1 | 0 | 0 | 0 |

### Was ein Methodenwechsel auf der nächsten Lektion bewirkt

Diese zusätzliche Gegenrechnung betrachtet nur Übergänge, an denen der Regler seine Methode wechselt. Sie bildet die vorherige Methode mit dem **aktuellen** Eigenunterricht und derselben Quelle neu. Beide Methoden beantworten dieselben 16 Fragen. Die erste Lektion je Angebot hat keinen Vorgänger. Insgesamt gibt es 528 mögliche Übergänge. Der Vergleich beschreibt den einzelnen Wechsel und keine langfristige Strategie des Festhaltens.

| Preis | Passung | Wechsel | Besser | Gleich | Schlechter | Gewonnene Antworten | Verlorene Antworten | Änderung des Saldos |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 von 8 | 67 | 14 | 32 | 21 | 35 | 37 | −2 |
| 1 | 4 von 8 | 74 | 20 | 31 | 23 | 34 | 39 | −5 |
| 1 | 0 von 8 | 76 | 14 | 41 | 21 | 31 | 41 | −10 |
| 4 | 8 von 8 | 21 | 6 | 10 | 5 | 6 | 13 | +8 |
| 4 | 4 von 8 | 32 | 4 | 27 | 1 | 6 | 2 | +22 |
| 4 | 0 von 8 | 26 | 2 | 19 | 5 | 2 | 6 | +2 |

Bei einfachem Preis waren 48 Wechsel günstiger, 65 ungünstiger und 104 ausgeglichen. Der Saldo sank um 17. Bei vierfachem Preis zählt der Unterschied zwischen den beiden jeweils gegenüber **lokal** berechneten Salden. Der Regler verlor bei den 79 Wechseln zwar sieben Treffer, vermied aber gegenüber der vorherigen Methode 13 zusätzliche Schäden an lokal richtigen Antworten. Damit verbesserte sich der gewichtete Saldo um 32. Die beiden Preislagen bewerten unterschiedliche Entscheidungen.

### Vierfacher Schadenpreis

Bei diesem Preis wählte der Regler in 486 von 576 Fällen lokal. Von den übrigen 90 Wahlen änderten 31 tatsächlich den Kopf. Fünf Reparaturen und vier neue Fehler ergaben 3.106 Treffer und einen Saldo von −11. Nach Passung verteilt sich der Saldo auf −3, −8 und 0. Bei fremdem Angebot gab es keine Reparatur und keinen Schaden. Die Alterskontrolle erreichte sieben Reparaturen ohne neuen Fehler.

| Verfahren | Richtig | Repariert | Neu falsch | Saldo mit Preis 4 | Differenz der Wahl | Siege ∶ Niederlagen | Rest |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gelernte Wahl | 3.106 | 5 | 4 | −11 | – | – | – |
| Nur Unterrichtsmenge | 3.112 | 7 | 0 | +7 | −18 | 0∶3 | −18 |
| Ohne Merkmale | 3.105 | 0 | 0 | 0 | −11 | 1∶2 | −14 |
| Eigenkopf | 3.105 | 0 | 0 | 0 | −11 | 1∶2 | −14 |
| Festes Viertel | 3.133 | 132 | 104 | −284 | +273 | 8∶0 | +159 |
| Feste Hälfte | 3.150 | 236 | 191 | −528 | +517 | 8∶0 | +288 |
| KD | 3.061 | 219 | 263 | −833 | +822 | 8∶0 | +472 |
| Gegenseitige Zuordnung | 3.119 | 439 | 425 | −1.261 | +1.250 | 8∶0 | +797 |
| Vollständige Zuordnung | 3.084 | 508 | 529 | −1.608 | +1.597 | 8∶0 | +1.071 |
| Einzelziel | 3.122 | 315 | 298 | −877 | +866 | 8∶0 | +616 |
| Projektion | 2.962 | 371 | 514 | −1.685 | +1.674 | 8∶0 | +1.163 |
| Beste feste Wahl im Rückblick | 3.122 | 18 | 1 | +14 | −25 | 0∶6 | −25 |

### Diagnose mit jeweils sieben anderen Schulen

Wenn auch spätere Schulen als Lernmaterial dienen, steigen die Treffer bei einfachem Preis auf 3.162. Es gibt 258 Reparaturen und 201 neue Fehler. Gegen die feste Hälfte beträgt der Vorsprung zwölf Treffer. Vier Schulen gewinnen, vier verlieren, der Rest nach Entfernen der zwei besten Differenzen beträgt −5. Auch bei fremden Gebern fehlen zwei Treffer zum Gleichstand mit lokal. Bei vierfachem Preis ergeben sieben Reparaturen und ein Schaden einen Saldo von +3 gegenüber +6 für die Alterskontrolle. Diese Diagnose lässt die jeweilige Zielschule aus, ist aber für die ersten Schulen zeitlich nicht verfügbar.

## KR.7 · Aufwand, Anwendung und Entzug

Vor den acht Schulen liegen 0, 72, 144, 216, 288, 360, 432 und 504 bereits abgeschlossene Vergleichszeilen vor. Ein Eintrag beschreibt die 16 Antworten einer Lektion für einen Empfänger und ein Angebot. Die sieben früheren Schulen, die mindestens einmal zur Auswahl beitragen, liefern zusammen 8.064 lokale und 56.448 weitere Vergleichsantworten. Frühere Zeilen werden für spätere Schulen erneut verwendet. Bei der Diagnose mit je sieben anderen Schulen tragen alle 576 Zeilen mindestens einmal zum Training bei.

Der [Versuch](../scripts/strategy11kr.py) berechnet für die gelernte Wahl 576 Merkmalsgruppen mit jeweils acht mal acht Ähnlichkeiten und bestimmt vor der nächsten Lektion genau einen Einsatzkopf. Die Hauptauswahl benötigt 9.216 Antworten ohne parallele Prüfvorhersage für die aktuelle Anfrage. Die separate Laborprüfung umfasst alle acht Köpfe je Stand, also 4.608 Kopfberechnungen und 73.728 Antworten. Diese Vergleichsrechnung enthält die oben bezifferten früheren Ergebnisse. Übertragung, Zuordnung und Regression verursachen zusätzlichen Aufwand. Es gibt keine Messung eines Geschwindigkeitsvorteils.

Der Originaldatenlauf verglich die direkt gewählten Gewichte und Antworten im Hauptweg mit der vollständigen Kontrollrechnung. Alle acht Wege wurden zusätzlich an die Kennungen und Klassenantworten von KL und KQ gebunden. Bei Entzug bleibt der jeweilige Eigenkopf ohne Fremdbeitrag. Das Verfahren ändert keine aktive Population und belegt keinen dauerhaften Wissenserwerb durch den Empfänger.

## KR.8 · Zielklassen und Vorzeichen der Projektion

Diese Prüfung betrifft die volle KQ-Projektion an **allen** zwölf Ständen vor den Lektionen, unabhängig von der Wahl des Reglers. Der dreizehnte Stand aus KQ bleibt außen vor. Je Angebot gibt es 16 Empfänger mal acht kanonisch sortierte Geberzeilen mal elf Übergänge. Ein Ziel zählt bei jedem von null verschiedenen Koeffizienten. Eine Zieländerung bei weiterhin aktiver Zeile wird getrennt von vollständiger Aktivierung und Stilllegung gezählt.

| Passung | Übergänge | Neu aktiv | Inaktiv geworden | Andere Ziele bei fortbestehender Aktivität | Fortbestehende Koeffizienten | Vorzeichenwechsel |
|---|---:|---:|---:|---:|---:|---:|
| 8 von 8 | 1.408 | 102 | 59 | 1 | 8.679 | 731 |
| 4 von 8 | 1.408 | 113 | 80 | 2 | 7.102 | 650 |
| 0 von 8 | 1.408 | 143 | 114 | 1 | 5.719 | 547 |
| Zusammen | 4.224 | 358 | 253 | 4 | 21.500 | 1.928 |

Von 615 Wechseln der Zielmenge entfielen 611 auf vollständiges Ein- oder Ausschalten. Bei keiner fortbestehenden Zeile wurden Ziele gegen andere bei gleicher Anzahl ausgetauscht. Alle 1.928 Vorzeichenwechsel fanden bei unveränderter Zielmenge statt. In 983 Fällen wechselte der Koeffizient von positiv auf negativ, in 945 Fällen umgekehrt. Betroffen waren 1.391 Zeilenübergänge. Die Zielmenge allein sagt deshalb wenig darüber aus, ob der Einfluss auf eine Klasse stabil bleibt. Aus dem Vorzeichen folgt keine Wirkung auf die Richtigkeit einer Antwort.

## Nachrechnung und nächster Schritt

[Tests](../tests/test_strategy11kr.py) · [Regler](../src/vibeweights/strategy11kr.py) · [Nachrechnung ohne Lerncode](evidence/pt11/lease11kk/verify_kr.py) · [Klassenantworten KL](evidence/pt11/lease11kk/kl.json) · [Klassenantworten KQ](evidence/pt11/lease11kk/kq.json)

Der lokale synthetische Lauf und die getrennte Rekonstruktion stimmten vor der Originalmessung bytegenau überein. Sechs Tests bestanden regulär und erneut mit Python-Optimierung. Die lokale Nachprüfung des Originalarchivs ab den gespeicherten Merkmalen und Folgen bestätigte alle 6.912 Auswahlentscheidungen mit zwei Rechenwegen. Eine weitere Gegenrechnung aus den KL- und KQ-Klassenantworten bestätigte die Salden, Schulvergleiche und Wechsel für beide Preise und beide Aufteilungen. SHA-256 des KR-Archivs `6ef9d460c61a514f7cd8a9d854d0bd83af233660ebe9459355047820726c423c`.

Die Tabellen einschließlich der übrigen Einzelvergleiche lassen sich ab Projektstamm mit Python allein erzeugen. Die Tests erfordern NumPy. Für den letzten Aufruf muss `POOLS` die separat erstellten Dateien `kk.json`, `pools.npz`, `kl.json` und `kq.json` enthalten.

```bash
D=docs/evidence/pt11/lease11kk
python -I -S -B -W error "$D/report_kr.py"
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -W error -m unittest -q test_strategy11kr
python -O -B -W error -m unittest -q test_strategy11kr
python -I -B -W error "$D/verify_kr.py" "$D/kr.json" "$POOLS"
```

[KS](PT11KS_PLAN.md) prüft den unveränderten Regler auf 16 neuen Schulen mit getrennten Beiträgen und neu kombinierten Klassen. Die [Festlegung cea74444](https://github.com/Griggelor/VibeWeights/commit/cea74444) sieht alle 576 KR-Zeilen als frühere Erfahrung vor. Die neue Messung untersucht den Transfer innerhalb derselben Aufgabe und Datenquelle.
