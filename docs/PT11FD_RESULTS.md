# PT11FD · Eine andere Frage reicht selten

[Vorabplan](PT11FD_PLAN.md) · [Auswahl](../src/vibeweights/advice11fd.py) · [Versuch](../scripts/pivot11fd.py) · [Gegenprobe](../scripts/ceiling11fd.py) · [Tests](../tests/test_pivot11fd.py) · [Nativer Auftrag](../.github/workflows/pt11fd-ask.yml)

**Entscheidung.** R2 bleibt aus. Der native Teilabruf änderte die fünfte Frage in allen 128 Verläufen. Alle 128 endeten mit demselben EL-Modell wie der jeweilige Vergleich ohne Bonus. Beide erreichten unter der Bitgrenze 46 von 144 neuen Szenen und bei zwölf Kontakten 47 von 144. Bei 144 Bit konnte nur eine der 63 zulässigen Abweichungen die Trefferzahl verbessern. Sie lag in ek. Auf next, probe und fresh ließ sich selbst mit nachträglicher Kenntnis aller Ergebnisse kein zusätzlicher Treffer über die fünfte Frage erzielen. Der Versuch prüft eine eng begrenzte Entscheidung auf bekanntem Entwicklungsmaterial. Er erlaubt keine allgemeine Aussage über die Qualität von R2.

## Was vor dem Zugriff feststand

Vier bezahlte EK-Fragen liefern je Gruppe zwei bis vier erfolglose Klärungsversuche. Die Auswahl kennt nur den öffentlichen Vorrat und diese vier Antworten. Sie zählt offene Kontexte mit Konflikt oder gemeinsamem Auftreten mit einem erfolglos geklärten Wort. Für konkurrierende Fragen gleicher Art und gleichen Preises bestimmt sie per binärer Suche den kleinsten ganzzahligen Bonus, der die lokale Wahl verdrängt. Der Bonus kann den geschätzten Nutzen höchstens verdoppeln. Die eingeschlossene Grenze und jeweils der Punkt darunter wurden gegen die echte EK-Wahl getestet. Ohne geeigneten Kandidaten entfällt die Auslese. Die drei belegten Startanker jeder Gruppe kommen nur für die Zentrierung hinzu.

| Gruppe | Vorlauf in Bit | Erfolglos | Betroffene offene Kontexte | Andere mögliche Fragen | Unterricht in Bit | Kontakte |
|---|---:|---:|---:|---:|---:|---:|
| ek | 46 | 2 | 12/29 | 10 | 142 | 12 |
| next | 48 | 2 | 19/29 | 15 | 144 | 12 |
| probe | 50 | 4 | 27/36 | 13 | 141 | 11 |
| fresh | 46 | 3 | 18/33 | 25 | 142 | 12 |

Bei der getrennten Grenze von zwölf Kontakten verbraucht probe 154 Bit. Alle anderen Werte bleiben gleich. Die gepaarten Varianten senden und empfangen je Start gleich viele Bit und verwenden dieselbe Zahl von Antworten. Ab Frage sechs wählen sie unter allen offenen Wortfragen. Der freie bestätigende EK-Arm bleibt als eigene Referenz erhalten. Die zeitlichen und physischen Kosten der Auslese kommen zusätzlich hinzu.

## Native Auslese und Wirkung

[Getesteter Stand](https://github.com/Griggelor/VibeWeights/commit/0b32cee6919a2b00e8330fe9fdf7eee9e97e462b) · [GitHub-Lauf und Zeiten](https://github.com/Griggelor/VibeWeights/actions/runs/52482624494/job/162360749305) · [Entpackter Messbericht](evidence/pt11/assessment11fa/pivot11fd.json)

Von 63 vorab zugelassenen Konkurrenten erreichten 28 mit ihrem eigenen Teilwert die notwendige Schwelle. In jeder Gruppe änderte sich die Wahl. Angegeben sind Treffer von je 36 bei 144 Bit. Die 16 Angebotsreihenfolgen lieferten je Verfahren und Gruppe dieselbe Zahl.

| Gruppe | Schwelle erreicht | Ohne Bonus | Lokaler Bonus | R2-Teilwerte | Teilwerte permutiert | Einheitlich | R2 vollständig | Vollwerte permutiert |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ek | 7/10 | 16 | 16 | 16 | 16 | 16 | 16 | 16 |
| next | 9/15 | 11 | 11 | 11 | 11 | 11 | 11 | 9 |
| probe | 2/13 | 6 | 6 | 6 | 6 | 6 | 6 | 6 |
| fresh | 10/25 | 13 | 13 | 13 | 13 | 13 | 13 | 13 |

Bei zwölf Kontakten steigen alle Werte in probe von sechs auf sieben. Für die sieben gepaarten Varianten blieben in beiden Auswertungen alle offenen Kontrollen unbeantwortet und alle alten Treffer erhalten. Keine Themenfehler. Die EK-Kosten sind daher jeweils 36 minus Treffer. Der Verlust bei permutierter Vollauslese auf next belegt keinen Vorteil der nativen Werte gegenüber den lokalen Verfahren. Das Hauptkriterium wird auf keiner Gruppe erreicht.

### Aufwand je Ausleseprozess

R2-Revision `5b39047f897f55256877fd3b2c8127516fe4d198`. Der gemeinsame Download von 2.588.964.370 Byte dauerte 9,836928 s. Jeder der acht Prozesse prüfte nochmals den gesamten Gewichtsstand und Tokenizer. Die Zeiten umfassen diese Prüfung. Die Nutzbytes zählen ausschließlich die im Zeilenleser abgerufenen W8-Daten.

| Gruppe | Zeilen Teil / Voll | Nutzbytes Teil / Voll | Sekunden Teil / Voll |
|---|---:|---:|---:|
| ek | 31 / 210 | 67.456 / 456.960 | 1,47460 / 1,50928 |
| next | 35 / 234 | 76.160 / 509.184 | 1,48677 / 1,49462 |
| probe | 34 / 234 | 73.984 / 509.184 | 1,48442 / 1,47056 |
| fresh | 50 / 225 | 108.800 / 489.600 | 1,51083 / 1,51173 |

Über die vier getrennten Prozesse je Variante summieren sich die Zeilenlesevorgänge auf 150 statt 903 und die Nutzbytes auf 326.400 statt 1.964.928. Das sind 83,39 Prozent weniger Nutzbytes. Gruppenübergreifend können Zeilen mehrfach vorkommen. Eine Einsparung beim Download, Spitzenspeicher oder der Gesamtlaufzeit ist damit nicht belegt. Pro Kombination liegt nur eine Zeitmessung vor, die Teilmenge lief jeweils zuerst.

Der native Auftrag entfernte die Gewichtsdateien vor dem weiteren Unterricht und die Unterrichtseingaben vor der Prüfung. Die Auswertung nach erneutem Start war bytegleich. Im separaten lokalen Nachbau stimmten für alle vier Gruppen die Auswahl- und Prüfkennungen und für alle 88 lokalen Kombinationen aus Gruppe, Budget und Verfahren sämtliche Zusammenfassungen einschließlich der Prüfsummen über je 16 Verläufe überein. Das deckt 1.408 der 2.048 Verläufe ab. Die fünf gewichtsbasierten Varianten wurden lokal nicht mit echten Gewichten wiederholt.

## Lokale Gegenprobe

Ohne Bonus, mit dem lokalen Bonus aus dem Anteil betroffener Kontexte und mit frei wählbarem bestätigtem EK gelangen bei 144 Bit jeweils 16, 11, 6 und 13 Treffer von je 36. Bei zwölf Kontakten kam in probe ein Treffer hinzu. Keine falsche Themenwahl oder Fehlzusage auf den 15 offenen Kontrollen und kein Verlust auf den neun alten Szenen. Der lokale Bonus änderte in jeder Gruppe bei allen 16 Reihenfolgen die fünfte Frage. Nur bei fresh änderte er das Endmodell. Die 16 Wiederholungen verwenden dieselben Aufgaben.

**Nachträgliche Diagnose.** Je zugelassenem Wort einmal bei Start null exakt den kleinsten wirksamen Bonus setzen. Nur die fünfte Frage beeinflussen und den weiteren Unterricht neu durchführen. Alle resultierenden Modelle erst nach dem Entfernen der Unterrichtseingaben in einem anderen Prozess bewerten. Der Vorabplan und die native Auswahl bleiben unverändert.

| Gruppe bei 144 Bit | Besser | Gleich | Schlechter | Identisches Endmodell | Beste mögliche Trefferzahl einschließlich lokaler Wahl |
|---|---:|---:|---:|---:|---:|
| ek | 1 | 7 | 2 | 7 | 17 |
| next | 0 | 12 | 3 | 12 | 11 |
| probe | 0 | 8 | 5 | 6 | 6 |
| fresh | 0 | 15 | 10 | 13 | 13 |
| Summe | 1 | 42 | 20 | 38 | 47 |

Bei zwölf Kontakten gibt es in probe sieben gleiche und sechs schlechtere Ergebnisse. Kein zusätzlicher Themenfehler, keine Fehlzusage und kein verlorener alter Treffer bei den 126 Alternativen beider Budgets. Diese Verteilung zählt Möglichkeiten, keine Wahrscheinlichkeiten. Bei 38 von 63 Änderungen erreichen die späteren Fragen unter der Bitgrenze dasselbe Modell wie ohne Eingriff. Vor einem weiteren Abruf sollte ein lokaler Versuch die verbleibenden Fragen und die Chance auf einen **dauerhaften** Unterschied berücksichtigen. Neue menschliche Gruppen und Strix Halo bleiben offen.

## Nachbau

Linux, Python 3.12.16, NumPy 2.3.5. Im Repository ausführen.

```bash
export PYTHONPATH=src:scripts
python -W error -m unittest discover -s tests -p 'test_*11fd.py'
python -W error scripts/ceiling11fd.py local > local.json
python -W error scripts/ceiling11fd.py ceiling > ceiling.json
```

Der lokale Nachbau führt elf Arme über beide Budgets, vier Gruppen und 16 Reihenfolgen aus, zusammen 1.408 Verläufe. Der zweite Befehl für Messberichte prüft alle 63 Alternativen und vier lokale Ausgangsentscheidungen pro Budget. Beide Auswertungen liefen wiederholt in getrennten Prozessen mit unterschiedlichem Hashstart bytegleich. Die lokalen Treiber trennen die erzeugten Dateien in temporären Ordnern. Die ursprünglichen Autorendateien bleiben im lokalen Repository zugänglich. Der native Workflow verschiebt zusätzlich diese Rohgruppen vor der Entscheidung aus dem Arbeitsverzeichnis. Die Verfahren setzen vertrauenswürdige Prozesse voraus. Lokale Prüfsummen schützen vor versehentlich vertauschten Eingaben.

| Datei | SHA-256 |
|---|---|
| [pivot11fd.json](evidence/pt11/assessment11fa/pivot11fd.json) | `b1ae71a1a043935864e2be83217700155db01039ab8759fe68f831bc22e9cbb3` |
| [local11fd.json](evidence/pt11/assessment11fa/local11fd.json) | `8d413e4ddb169b26dd4fd7a146689f7995121c524328c71cfe6e75194d330cd1` |
| [ceiling11fd.json](evidence/pt11/assessment11fa/ceiling11fd.json) | `9ebc961333693bcd9e93404d0f12883a6fc71e0c028834a2a17be62747f02ca2` |

Am Ausgangsstand bestanden sieben EY-Tests in 11,919 Sekunden. Fünf neue FD-Tests bestanden in 3,563 Sekunden ohne Warnung oder Auslassung. Sie prüfen unter anderem eine vollständig ausbleibende Auslese, veränderte Auswahl trotz neu berechneter Prüfsumme, ungültige Prioritäten, ungleiche Abrechnung und echte EL-Neustarts mit synthetischen Eingangsvektoren auf probe und fresh. Die erste lokale Integration brach ab, weil EK seine zusätzlichen Referenzarme erwartet. Der vollständige Lauf enthält alle neun EK-Kontrollen. Die Diagnose wirkt ausschließlich an Arbeitskopien. Population und Weltbildkern bleiben unverändert.

Zusätzlich bestanden zehn EK- und vier EG3-Tests mit Warnungen als Fehler. In einer frischen lokalen Kopie liefen die Bash-Schritte für Trennung, beide Ausleseprozesse, Unterricht und doppelte Auswertung mit einem synthetischen Leser statt des Downloads und des W8-Lesers. Alle 1.408 lokalen Kontrollverläufe stimmten einschließlich ihrer Sammelprüfsummen mit dem reinen lokalen Nachbau überein. Das prüft die Prozessübergänge und die 16 Arme mit 2.048 Verläufen. Der synthetische Lauf liefert keinen Befund zu echten R2-Werten. Bewertet wird die Themenwahl des neu geladenen EL-Rats. Die nachgelagerten Rollenereignisse von EY werden hier nicht erneut ausgewertet.
