# PT11FJ · Mehrstufige Lernwege

[Vorabplan](PT11FJ_PLAN.md) · [Schätzung und Auswahl](../src/vibeweights/paths11fj.py) · [Versuch](../scripts/paths11fj.py) · [Tests](../tests/test_paths11fj.py) · [Lokaler Bericht](evidence/pt11/allocation11ff/paths11fj.json) · [Nativer Auftrag](../.github/workflows/pt11fj-ask.yml)

**Entscheidung.** R2 bleibt aus. Bei 144 Bit erreicht die selektive Auslese 44 von 144 Treffern gegenüber 46 mit rein lokalem Unterricht. Bei zwölf Kontakten bleibt sie bei 44 gegenüber 47. Die Hinweise ändern die erlernte Themenwahl auf drei Gruppen, ohne in einer Gruppe mehr Treffer als die Nullkontrolle zu erzielen.

**Lokaler Befund.** Wiederholte Hinweise können die erlernte Themenwahl ändern. Nach Entfernen der Unterrichtseingaben und Neustart erzielten fünf von 76 Wegen bei 144 Bit einen zusätzlichen Treffer, 19 gleich viele Treffer und 52 weniger. Die vorab geschätzte Abdeckung ordnete viele Paare richtig, führte als Auswahlregel aber in jeder Gruppe zu einem schlechteren Ergebnis. Damit war der vorab definierte Schwellenwert für einen getrennten Versuch mit R2 erreicht.

## Was eine andere Lernfolge bewirkt

Vier bezahlte EK-Fragen und die Kandidatenauswahl entsprechen [FD](PT11FD_RESULTS.md). Ein Hinweis wirkt jetzt auf jede weitere Frage. Der lokale Lerner aktualisiert seine Auswahl nach jeder Antwort. Alle Arme einschließlich der Nullkontrolle rechnen die Prioritäten und verwenden das gesamte verfügbare Unterrichtsbudget bis zur nächsten unbezahlbaren Frage. Nur die Lehrantworten können Bedeutungen bestätigen. Nach jeder Folge wird der gelernte EL-Rat neu geladen und ohne Spender auf 36 zurückgehaltenen Szenen, 15 offenen Kontrollen und neun alten Szenen geprüft.

| Gruppe | Senden + Empfangen in Bit | Kontakte | Ohne Bonus | Einmal lokal | Fortlaufend lokal | Umgekehrt | Konstant | Minimum / Median / Maximum der 19 Wege |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ek | 108 + 34 | 12 | 16 | 16 | 16 | 16 | 16 | 13 / 15 / 17 |
| next | 108 + 36 | 12 | 11 | 11 | 8 | 7 | 8 | 5 / 8 / 11 |
| probe | 110 + 31 | 11 | 6 | 6 | 7 | 5 | 6 | 3 / 6 / 7 |
| fresh | 108 + 34 | 12 | 13 | 13 | 12 | 11 | 12 | 6 / 11 / 13 |

Die 19 Wege umfassen die drei fortlaufenden festen Verfahren und 16 vorab festgelegte Aufteilungen der FD-Kandidaten. Gegenüber dem lokalen Zusatzunterricht ohne Bonus änderten alle 76 Wege die Reihenfolge oder den Inhalt der Anfragen, 72 auch die Menge der bezahlten Wörter. Bei 66 Wegen änderten sich mindestens zwei Positionen, die Wortmenge, die Modellbytes und die Prüfantworten. Eine unveränderte Trefferzahl kann Unterschiede verdecken. Der einmalige lokale Eingriff in fresh gewann zwei Szenen und verlor zwei andere. Die Fortsetzung mit lokalem Bonus auf probe gewann zwei und verlor eine.

Kein Themenfehler, keine Fehlzusage und kein Verlust alter Treffer unter beiden Grenzen. Bei zwölf Kontakten ändert sich nur probe mit 120 gesendeten und 34 empfangenen Bit. Ohne und mit einmaligem Bonus gelingen dort sieben Treffer, fortlaufend lokal acht, umgekehrt fünf und konstant sechs. Die Kostenprognose für den Unterricht stimmte auf allen 168 lokalen Verläufen genau. Der feste Worttarif macht diesen Teil einfach.

## Hilft die Schätzung bei der Auswahl?

Ein interner Probelauf setzt weitere Antworten auf unbekannt und schätzt mit den vier bereits bezahlten Rückmeldungen, wie viele offene Unterrichtskontexte mindestens ein bestätigtes Wort erhalten könnten. Dieser Wert wird vor dem Zugriff auf weitere Antworten gespeichert. Er schätzt weder die Zahl neuer Treffer direkt noch die spätere Häufigkeit der Wörter in der Prüfung.

| Gruppe bei 144 Bit | Richtige / falsche Paarurteile | Gleichstand | Vorab gewählt | Erwartete Kontexte | Treffer | Sichere Gewinne unter 19 Wegen |
|---|---:|---:|---|---:|---:|---:|
| ek | 79 / 52 | 40 | split08 | 12,07 | 15 | 2 |
| next | 63 / 76 | 32 | split07 | 12,04 | 7 | 0 |
| probe | 70 / 59 | 42 | reverse | 7,33 | 5 | 3 |
| fresh | 90 / 29 | 52 | reverse | 10,86 | 11 | 0 |

302 richtige gegenüber 216 falschen Richtungen und 166 Gleichständen. In drei Gruppen überwiegen richtige Richtungen, in zwei Gruppen gibt es sichere Gewinne. Damit sind beide Bedingungen des [Vorabplans](PT11FJ_PLAN.md) erfüllt. Die 684 Paare teilen sich Aufgaben und Lernwege. Sie sind keine unabhängigen Versuche. Der jeweils höchste Schätzwert erzielt nur 38 von 144 Treffern gegenüber 46 ohne Bonus. Die nachträgliche Wahl des besten Wegs einschließlich der Nullkontrolle hätte 48 erreicht. Bei zwölf Kontakten sinkt die Zahl richtiger Paarurteile in probe auf 46 bei 77 falschen und 48 Gleichständen. Vor einer praktischen Anwendung muss die Vorhersage den Mehrwert gegenüber der Nullkontrolle zuverlässiger erkennen.

## Native Auslese und Vergleich mit Zusatzunterricht

[Getesteter Stand](https://github.com/Griggelor/VibeWeights/commit/048c0cd2f7fb05493b705e2b6784b30455b65784) · [Lauf und Zeiten](https://github.com/Griggelor/VibeWeights/actions/runs/52565573647/job/162643792137) · [Nativer Bericht](evidence/pt11/allocation11ff/native11fj.json) · [Artefakt 18164415249](https://github.com/Griggelor/VibeWeights/actions/runs/52565573647/artifacts/18164415249)

Die Auswahl stand vor dem Download fest. Die Teilwerte, ihre Permutation und ihr Mittel verwenden dieselbe W8-Auslese und dieselbe Berechnung der Abstände zu den Startankern. Die Vollauslese bewertet zusätzlich den übrigen Wortschatz. Nach dem Entfernen der Gewichte schließt jeder Arm den Unterricht ab. Die Prüfung nach dem nächsten Prozesswechsel erfolgt ohne die Unterrichtseingaben.

| Gruppe bei 144 Bit | Ohne Bonus | Teilwerte | Teilwerte permutiert | Mittelwert | Vollwerte | Vollwerte permutiert |
|---|---:|---:|---:|---:|---:|---:|
| ek | 16 | 16 | 16 | 16 | 15 | 16 |
| next | 11 | 9 | 7 | 8 | 11 | 8 |
| probe | 6 | 6 | 6 | 7 | 6 | 6 |
| fresh | 13 | 13 | 13 | 12 | 13 | 11 |
| **Summe bei 144 Bit** | **46** | **44** | **42** | **43** | **45** | **41** |
| **Summe bei zwölf Kontakten** | **47** | **44** | **42** | **43** | **45** | **42** |

Die Teilwerte änderten bei 144 Bit auf ek sieben Fragepositionen, am Ende aber weder die Wortmenge noch das Modell. Auf next gingen zwei Treffer verloren. Auf probe wechselte eine gelöste Szene gegen eine andere, auf fresh wechselten zwei. Insgesamt standen drei neu gelösten Szenen fünf verlorene gegenüber. Bei zwölf Kontakten ging auf probe ein weiterer Treffer verloren. Der Vorsprung der Teilwerte gegenüber ihrer Permutation stammt vollständig aus next. Gerade dort blieb der lokale Unterricht stärker. Das Hauptkriterium scheiterte auf allen vier Gruppen. Keine Themenfehler, Fehlzusagen oder alten Verluste in allen 208 Verläufen.

**Unabhängiger Abgleich der Berichte.** Alle 168 lokalen Kontrollen stimmen in sämtlichen veröffentlichten Feldern mit dem lokalen Vorablauf überein, einschließlich der Prüfsummen von Fragefolge, Modell und Prüfantworten. Auch die vier Plan- und Prüfkennungen, alle acht Kostenvergleiche und die acht Paarstatistiken sind gleich. Das betrifft 21 lokale Arme in vier Gruppen unter beiden Grenzen. Die übrigen 40 Verläufe beruhen auf den nativen Werten. Der entpackte native Bericht hat SHA-256 `6838e889d7f06d4b7063be965378b4e52f514914ff70a03faeeb9b077d77871c`.

### Aufwand der Auslese

R2-Revision `5b39047f897f55256877fd3b2c8127516fe4d198`. Der gemeinsame Download von 2.588.964.370 Byte dauerte 15,46126 Sekunden. Beide Auslesemodi prüften je Gruppe erneut das vollständige Gewichtspaket und den Tokenizer. Die Zeiten umfassen diese Prüfungen. Die Nutzbytes zählen nur die vom Zeilenleser abgerufenen W8-Daten.

| Gruppe | Zeilen Teil / Voll | Nutzbytes Teil / Voll | Sekunden Teil / Voll |
|---|---:|---:|---:|
| ek | 31 / 210 | 67.456 / 456.960 | 2,11879 / 2,13060 |
| next | 35 / 234 | 76.160 / 509.184 | 2,09363 / 2,12148 |
| probe | 34 / 234 | 73.984 / 509.184 | 2,10528 / 2,12957 |
| fresh | 50 / 225 | 108.800 / 489.600 | 2,10172 / 2,12799 |

Über die vier Gruppen ergeben sich 150 gegenüber 903 Zeilenlesevorgängen und 326.400 gegenüber 1.964.928 Nutzbytes. Das spart 83,39 Prozent der Nutzbytes. Jede Kombination wurde einmal gemessen, die Teilmenge stets zuerst. Ein belastbarer Zeitvorteil oder geringerer Spitzenbedarf ist daraus nicht ableitbar.

## Nachbau und Grenzen

Linux, Python 3.12.16 und NumPy 2.3.5. Im Repository ausführen.

```bash
export PYTHONPATH=src:scripts:tests
python -B -W error -m unittest test_paths11fj test_pivot11fd
python -B -W error scripts/paths11fj.py local > local.json
python -B -W error scripts/paths11fj.py verify --evidence local.json
cmp local.json docs/evidence/pt11/allocation11ff/paths11fj.json
```

Der [Vorabplan](https://github.com/Griggelor/VibeWeights/commit/d3d8f7fb) lag vor der Hauptmessung vor. Nach Bereitstellung der zunächst fehlenden zwölf Autorendateien bestanden alle fünf FD-Ausgangstests in 2,751 Sekunden. Der erste lokale Lauf dauerte 8,500 Sekunden, der erneute Lauf mit der erweiterten Steuerung 6,962 Sekunden. Beide Berichte sind bytegleich mit SHA-256 `641789283a641b7277879805d18482ca3443262d74a246aff97541b5a9094d64`. Die Zeiten sind Einzelbeobachtungen.

Vier neue FJ- und fünf FD-Tests bestanden in 25,466 Sekunden ohne Warnung oder Auslassung. Der Integrationstest ersetzt die acht W8-Lesevorgänge durch synthetische Vektoren und prüft alle 208 Lernverläufe mit echten EK- und EL-Komponenten, getrennten Prozessen und wiederholter Auswertung. Gegenproben betreffen geänderte Prognosen, falsche Freigaben, vorhandene Prüfdaten, vertauschte Preise, fehlende Arme und die konkrete FD-Referenz. Der native Pfad bindet die vier Pläne an den lokalen Bericht und prüft dessen vollständige Rekonstruktion aus den lokalen Kontrollen nach dem Neustart.

Die lokalen Prozesse trennen die erzeugten Dateien. Die ursprünglichen Autorendateien bleiben lokal verfügbar. Der native Auftrag verschiebt sie vor der Planbildung aus dem Arbeitsverzeichnis. Die Verfahren setzen vertrauenswürdige Prozesse voraus. Die Kostenkontrolle betrifft Kontakte und Bit, gleicher Rechenaufwand bei permutierter Zuordnung betrifft die gemeinsame Vektorauslese und Prioritätsrechnung. Die Hardwarekosten eines Downloads oder die Laufzeit des lokalen Unterrichts sind damit nicht gleichgesetzt. Neue menschliche Gruppen, unabhängige Prüfung und Strix Halo bleiben offen. Alle Versuche laufen auf Kopien. Population und Weltbildkern bleiben unverändert.
