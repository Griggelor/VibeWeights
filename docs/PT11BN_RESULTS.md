# PT11BN · Was bleibt nach dem Lernen?

26. Dezember 2026 · [Vorabplan](PT11BN_PLAN.md) · [Lokal ausführen](COURSE11BN.md) · [Messdaten](evidence/pt11/feedback11bn/) · [Code](https://github.com/Griggelor/VibeWeights/commit/680b62ba0d7143a5615ac39ac45049c9c7e88a44) · [Regression und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52009465683)

**Entscheidung.** Der gezielte Widerruf steht im optionalen Studio-Modus zur Verfügung. Sprachübernahme und akustische Spezialisten bleiben im Labor. Ein kleiner Schüler kann nach Entfernung des Spenders Wissen ergänzen, anwenden und zurücknehmen. Eine falsche Auskunft kann dabei mehrere Entscheidungen verschlechtern. Bei den Hörmodellen hat die Prüfung der tatsächlichen Zuständigkeit den größten Fortschritt gebracht. Der Preis des zusätzlichen Schutzes alter Antworten ist messbar.

## Eine Frage, zwei Folgerungen

Der [Encoderlauf](https://github.com/Griggelor/VibeWeights/actions/runs/52007799788) mit Qwen3-Embedding-4B verarbeitete 340 Wortformen mit 7.159 Eingabetokens in 232,354 Sekunden für die Kodierung. 80 neue Begriffe in vier Sprachen und 20 weitere englische Bezeichnungen. Getrennte Wortlisten, keine gemeinsame Aufmerksamkeit zwischen Wörtern. Die Zuordnungen aus der Prüfdatei dienen der Simulation und Bewertung. Vor jeder Projektion entfielen die nicht verfügbaren deutschen Wörter. Die drei Zwischenstände umfassten 36.114, 38.475 und 40.886 Byte.

Die [Entscheidungstabelle](evidence/pt11/feedback11bn/decisions.json) enthält alle drei Versuche mit Nachbarn, Vergleichswerten und Abständen in zusammen 117.467 Byte. Nach der Umwandlung braucht der [Schüler](../src/vibeweights/bridge11bn.py) weder Modellgewichte noch NumPy. Die neun eingefrorenen BM-Koeffizienten liefern eine Vergleichsentscheidung. Die Priorität der Rückfragen ist programmiert. Der Schüler lernt die bestätigten Verbindungen und deren Herkunft. Er trainiert dabei keine neuen Encodergewichte. Die zu bewertenden Formen waren beim Aufbau des Graphen bekannt. Ein frei formulierender oder bislang unbekannte Wörter verstehender Sprachschüler bleibt offen.

Beispiel aus dem echten Lauf mit 60 deutschen Ankern. Die erste Rückfrage betrifft das englische *sieve*. Die Antwort *Sieb* erreicht über gegenseitige Nachbarschaften *tamis* und *setaccio*. Die italienische Zuordnung fällt nach Widerruf wieder auf eine Lücke zurück. Die zwölf Lektionen brauchen hier 438 zusätzliche Byte. Bei allen drei Varianten blieben sämtliche 160 Entscheidungen nach isoliertem Neustart erhalten. Eine absichtlich falsche erste Auskunft änderte genau die beiden abhängigen Entscheidungen. Korrektur und Widerruf reproduzierten jeweils den passenden Kontrollstand.

### Kosten bei 160 französischen und italienischen Entscheidungen

Je falschem Vorschlag fünf Punkte, je vermeidbarer Lücke und Auskunft einer. Eine richtige Ablehnung bei fehlendem Anker zählt als richtig. Kleinere Werte sind besser. Die erste Wahl erzwingt immer einen Vorschlag. Die gegenseitige Wahl enthält sich bei fehlender Rückverbindung. Alle drei Varianten mit Fragen bezahlen zwölf simulierte englische Auskünfte.

| Anker | Erste Wahl | BM-Regel | Gegenseitig | Zufall, Mittel aus 64 | Kleinster Abstand | Gezielt | Richtig vorher → nachher | Neu richtig / verloren |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 40 | 485 | 103 | 83 | 87,45 | 75 | **60** | 129 → 140 | 12 / 1 |
| **60** | 355 | 114 | 85 | 93,52 | 92 | **76** | 119 → 128 | 11 / 2 |
| 80 | 215 | 90 | **71** | 83,59 | 85 | 80 | 113 → 120 | 9 / 2 |

Der Hauptvergleich mit 60 Ankern besteht. Falsche Vorschläge sinken von elf auf acht, unnötige Lücken von 30 auf 24. Bei doppeltem Fehlerpreis gegenüber einer Frage herrscht Gleichstand bei 52, bei zehnfachem Preis sinkt der Aufwand von 140 auf 116. Keine der 64 zufälligen Auswahlen war beim Hauptpreis so gut wie die gezielte. Mit vollständiger deutscher Liste steigt die Fehlerzahl von sechs auf sieben. Siebzehn Zufallsreihen waren dann mindestens so gut wie die gezielte Auswahl. [Alle Vorschläge und Kontrollen](evidence/pt11/feedback11bn/bridge.json)

**Nachträglicher Belastungstest.** Bei 60 Ankern betrugen die Kosten nach neun Antworten 68, nach zehn schon 79. Bei vollständiger Liste stieg der Wert mit der sechsten Antwort von 70 auf 81. Die Fragezahl wurde im Hauptversuch vorher festgelegt. Diese Zwischenstände taugen deshalb nur zur Diagnose. Zusätzlich jede der zwölf Antworten einzeln durch den alphabetisch ersten falschen deutschen Anker ersetzt. Bei 60 Ankern stiegen die Kosten in elf Fällen von 76 auf 86, einmal blieben sie gleich. Nach Berichtigung kehrte in allen 36 Einzelversuchen der richtige Kostenwert zurück. Der Schüler braucht eine Prüfung der Quelle und eine gelernte Entscheidung, ob er überhaupt fragt. [Einzelwerte](evidence/pt11/feedback11bn/verification.json)

## Vom gemeinsamen Gewichtsschritt zum abtrennbaren Spezialisten

Gesprochene Ziffern aus sechs Stimmen, Bildbeispiele künstlich anhand bekannter Ziffern zugeordnet. Die Auswahl der Bilder, die Herkunft der Gruppen und die bis zu zwölf erfragten wahren Ziffern pro neu gelernter Stimme sind Aufsicht. Das Verfahren belegt keine freie Zuordnung von Bild und Ton. Bei Störungen betreffen die Prozentwerte jeweils ein Ziffernpaar. Pro Stufe 45 Paare auf sechs Stimmen mit mehrfach verwendeten Prüfaufnahmen. Zwischen den Experimenten wechseln die Auslosungen. Nur Werte innerhalb desselben Versuchs direkt vergleichen.

1. [Gezielte Auskünfte](INQUIRY11BN_RESULTS.md) senkten die Zahl geschädigter neuer Einzelklassen gegenüber Zufall bei 20 % Tausch von 17 auf 3, bei 40 % von 30 auf 17. Auf alten Stimmen stiegen die Bruttoverluste gegenüber dem bisherigen Wächter ohne Fragen von 315 auf 370 bzw. 265 auf 342. Ziel verfehlt.
2. [Schutz der gemeinsam belegten Gewichte](RETAIN11BN_RESULTS.md) senkte die alten Bruttoverluste von 8, 376 und 312 auf 0, 0 und 1. Bei sauberen Paaren blieben nur 29 von 92 neuen Nettotreffern erhalten. Ziel verfehlt.
3. [Eigener Ausgang](EXPERT11BN_PLAN.md) mit einem linearen Neuron zur Wahl zwischen alter und neuer Erfahrung. Weitere 810 Ausgangsparameter und 481 Parameter für die Zuständigkeit kosten 5.164 Byte je Kopf. Alle Eingangsgewichte bleiben gemeinsam. Die sechs sauberen Einzelstände ließen sich in isolierten Prozessen laden und auf das Verhalten vor dem Lernen zurücksetzen.

| Tausch | Auskünfte | Neuer Nettogewinn gemeinsam | Mit Spezialist | Neu verloren mit Spezialist | Alt verloren gemeinsam → Spezialist | Geschädigte neue Einzelklassen mit Spezialist |
|---|---:|---:|---:|---:|---:|---:|
| keiner | 72 | 86 | 82 | 3 | 7 → 0 | – |
| 20 % | 3.216 | 3.714 | 3.540 | 126 | 315 → 0 | 10 |
| 40 % | 3.036 | 3.126 | 3.005 | 124 | 284 → 0 | 15 |

Sauber 928 → 1.010 von 1.200, also 85 Verbesserungen und drei Verluste. Halber Schritt +40, Schutzprojektion +22, zufällig vertauschte Herkunft beim Lernen der Zuständigkeit +33. Vier der sechs Anpassungen wurden aktiv. Auf den 3.000 alten Fällen ging kein richtiger Treffer verloren. Das [Einzelziel](evidence/pt11/feedback11bn/expert.json) ist unter diesen Bedingungen erreicht.

## Drei neue Stimmen nacheinander

[Versuchsplan](POPULATION11BN_PLAN.md) · [Population](../src/vibeweights/population11bn.py) · [erste Messung](evidence/pt11/feedback11bn/population.json)

Alle 20 Aufteilungen in drei bekannte und drei neue Stimmen. Je Linie entsteht aus 900 beschrifteten Tönen in 20 Epochen ein kleiner Spender. Nach der Übernahme in die kompakte Darstellung wird er entfernt. Aus den alten Stimmen stammen 250 Reservetöne. Pro neuer Stimme folgen 300 Bild-Ton-Paare, davon 200 für das Lernen und 100 für die Schrittwahl. Die fortlaufende Anpassung erhält dieselben korrigierten Bildziele. Zur Prüfung werden pro Linie 300 alte und 600 neue Aufnahmen gemischt. Keine Sprecherkennung im normalen Betrieb. Die privilegierte Kontrolle kennt die richtige Stimme und wählt deren aufgenommenen Kopf, sonst die Basis. Sie dient als Vergleich und ist keine theoretische Obergrenze.

**Erste Hürde.** 13 von 60 Versuchen scheiterten schon an der Eingangskontrolle, weitere 28 an der Auswahl. Nur 19 Spezialisten wurden aufgenommen. Vier von 20 Linien setzten mindestens zwei davon ein. Die Population erreichte 9.266 statt 9.054 Treffer, die fortlaufende Anpassung 9.337. Die alte Prüfung behandelte jeden Kandidaten so, als müsste er alle Fälle allein lösen.

**[Aufnahmeprüfung](ADMISSION11BN_PLAN.md).** Das Zuständigkeitsneuron nutzt jetzt je 200 neue und alte Töne. Bei 50 weiteren alten Tönen darf sich keine Antwort ändern, auf den zulässigen neuen Kontrollfällen müssen mindestens zwei zusätzliche Übereinstimmungen hinzukommen. Allein weniger Training für das Neuron brachte 9.270 Treffer. Mit dem später tatsächlich gewählten Ausgang gab es 10.127 Treffer und 14 Linien mit mehreren aktiven Spezialisten. Die Prüfung jedes Spezialisten mit der Basis und die Prüfung in der ganzen Gruppe erzielten in beiden Reihen dieselben Summen. Ein eigener Vorteil der Gruppenprüfung ist damit offen. Neun verlorene alte Treffer in der ersten Reihe waren zu viel. [Alle vier Varianten](evidence/pt11/feedback11bn/admission.json)

**[Schwelle im Betrieb](RESERVE11BN_PLAN.md).** Erst nach dieser Beobachtung wurde für die Ausführung ein Wert größer als 0,5 statt größer als null festgelegt. Das ist keine Wahrscheinlichkeit. Aufnahme, Auskünfte und Gewichte der Ausgänge bleiben gleich. Die beiden ersten Reihen sind wiederverwendet, die dritte verwendet neue Startwerte bei denselben sechs Menschen. [Rohdaten](evidence/pt11/feedback11bn/reserve.json)

| Startversatz | Fragen | Basis | Letzter Kopf | Fortlaufend | Mit Stimmkennung | Gruppe | Mit Schwelle | Alt verloren fortlaufend / Gruppe / Schwelle | Mehrere aktiv mit Schwelle |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 558 | 9.054 | 9.588 | 9.337 | 10.230 | 10.127 | 10.002 | 6 / 9 / 1 | 14/20 |
| 100 | 521 | 9.091 | 9.682 | 9.419 | 10.280 | 10.188 | 10.087 | 15 / 6 / 1 | 16/20 |
| 200 | 596 | 9.087 | 9.615 | 9.466 | 10.386 | 10.253 | 10.108 | 9 / 6 / 1 | 16/20 |

Je Reihe 12.000 neue und 6.000 alte Entscheidungen, keine 18.000 unabhängigen Aufnahmen. Mit Schwelle 42, 42 und 46 aufgenommene Köpfe. Die Zahl der alten Töne, die an Spezialisten gingen, fiel von 213, 187 und 218 auf 5, 6 und 19. Auf früher in derselben Linie neu gelernten Stimmen gingen nach späteren Schritten noch 54, 40 und 37 zuvor richtige Treffer verloren. Das ist ein anderes Maß als der Vergleich mit der Ausgangsbasis.

**Der dritte Lauf scheitert an der vorab gesetzten Grenze.** 1.125 neue Treffer abzüglich 104 Verluste ergeben +1.021. Das sind 642 Treffer mehr als bei fortlaufender Anpassung und 78,6 % des privilegierten Zugewinns von 1.299. Zur 80-Prozent-Grenze fehlen 19 Treffer. Die ersten beiden Reihen erfüllen alle Kriterien. Alte Treffer in Reihe drei mit Schwelle 5.861 → 5.860. Die fortlaufende Variante gewinnt auf alten Stimmen trotz neun Einzelverlusten netto zwölf hinzu. Wer nur den Gesamtsaldo liest, übersieht diese Verluste.

### Lohnt sich der Schutz?

Fiktiver Preis je Reihe = Fehler auf allen 18.000 Fällen plus jede Auskunft, einschließlich verworfener Kandidaten. Zweite Zahl mit vier weiteren Punkten je ursprünglich richtiger und jetzt falscher alter Antwort. Die Basis zahlt keine Fragen. Der privilegierte Vergleich ist wegen seiner kostenlosen Stimmkennung ausgelassen.

| Versatz | Basis | Letzter | Fortlaufend | Gruppe | Mit Schwelle |
|---:|---:|---:|---:|---:|---:|
| 0 | 3.086 / 3.086 | 3.156 / 3.464 | 3.349 / 3.373 | 2.577 / 2.613 | 2.697 / 2.701 |
| 100 | 3.037 / 3.037 | 2.999 / 3.251 | 3.227 / 3.287 | 2.465 / 2.489 | 2.563 / 2.567 |
| 200 | 3.052 / 3.052 | 3.143 / 3.423 | 3.257 / 3.293 | 2.486 / 2.510 | 2.628 / 2.632 |

Die Gruppe ohne zusätzliche Schwelle hat bei beiden Preisen die geringsten Kosten. Sie verfehlt den gesonderten Schutz früherer Fähigkeiten. Die Preise enthalten weder Rechenzeit noch Beschaffung und Paarung der Lernbeispiele. Daraus folgt keine Schätzung eingesparter LLM-Trainingskosten.

## Studio und Gegenprüfung

[Gezielter Widerruf](SCOPED11BN_RESULTS.md) · [Prüfprotokoll](evidence/pt11/feedback11bn/verification.json)

Vier Trainingsstarts mit je 72 Aufgaben benötigten insgesamt 401 Auskünfte. Nach zwölf Prozessstarts entsprachen 240 von 240 Erstfragen widerrufener Bereiche der leeren Referenz. 120 von 120 noch gültigen blieben erhalten. Direkt beim Löschen änderten sich 56 von 120 Zielentscheidungen. Weitere 64 entsprachen bereits der leeren Referenz. Die Probe gilt für drei strukturierte Aufgabenfamilien und kontrollierten Zufallsstart. Sie belegt keine forensische Datenlöschung.

Zwei Fehler im Zusammenspiel mit Studio wurden behoben. Nach einem Widerruf in einem anderen Prozess blieb der veraltete Leser auch beim Neuladen blockiert. Jetzt wird die veraltete Anfrage abgelehnt und die nächste Sitzung liest neu. Doppelte HTTP-JSON-Felder konnten aus einem Bereichswiderruf einen vollständigen Reset machen. Der Negativtest erhielt zuvor Status 200 mit null verbliebenen Lernschritten, jetzt 400 mit einem unveränderten Schritt. Doppelte Leser- und Revisionsangaben werden ebenfalls abgelehnt.

Die lokalen 30 neuen und 226 insgesamt verfügbaren PT11-Tests sind Teilmengen der 1.202 bestandenen Tests im vollständigen GitHub-Checkout. Der zweite Job prüfte unter anderem Studio, Profilwechsel, Laborfreigabe, echten Chrome, die Worttabelle, eine Hörpopulation und den WAV-Aufruf. Die lokale Wiederholung mit anderem Python-Hashstart lieferte bytegleiche Sprach- und Einzelexpertenberichte. Alle 2.730 Einzelzeilen und 300 Populationslinien wurden neu summiert. Beim erneuten Einfügen derselben Spezialisten in umgekehrter Reihenfolge und dem schrittweisen Entfernen stimmten die Modellbytes mit dem jeweiligen Vergleich überein. Das prüft keine beliebige Reihenfolge beim Lernen.

**Grenze des Ergebnisses.** Kein Einsatz auf Windows oder Strix Halo, keine aktive Sprach- oder Hörübernahme im Studio, keine selbst entwickelte Lernregel über Generationen und kein Nachweis generativen Sprachlernens. Die [nächsten Prüfungen](BACKLOG.md) verlangen unabhängige Quellen, neue Stimmen und eine vorher festgelegte Entscheidung zum Verzicht auf Unterricht.

**Reproduzierbarkeit auf zwei Rechenpfaden.** Die lokal und auf GitHub neu trainierten Demodateien hatten verschiedene Prüfsummen. Mit den GitHub-Einstellungen `OPENBLAS_CORETYPE=Haswell` und `NPY_DISABLE_CPU_FEATURES=AVX512F` entstand lokal die bytegleiche GitHub-Datei. Beim erneuten Training aller 120 Linien der Schwellenprüfung unterschieden sich gegenüber dem lokalen Standard 114 Modellprüfsummen. Sämtliche anderen Felder im Versuchsbericht waren identisch. Das belegt gleiche erfasste Messwerte, keine plattformübergreifende Bitgleichheit der Gewichte oder aller Einzelausgaben. Zum Entfernen immer die Kennung aus der tatsächlich geladenen Datei verwenden.
