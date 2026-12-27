# PT11ED2 · Welche Fragen fehlen nach einer Korrektur?

[Ausgangsversuch ED](PT11ED_RESULTS.md) · [Reparatur](../src/vibeweights/replay11ed2.py) · [Vergleichslauf](../scripts/recover11ed2.py) · [Tests](../tests/test_replay11ed2.py) · [Messprotokoll](evidence/pt11/selection11eb/recovery.json) · [Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/52142551369/job/161234646668)

**Alle 160 Fragefolgen und Modellstände ließen sich exakt wiederherstellen.** Bei den 96 antwortabhängigen Folgen waren dafür 596 zusätzliche Auskünfte nötig. Von den 1.056 Positionen nach der Korrektur konnten 460 aus dem vorhandenen Protokoll beantwortet werden. Feste Reihenfolge und Zufall brauchten keine zusätzliche Auskunft.

Acht neue Antworten je Start reichten bei der DV-Vorschau immer, bei Unsicherheit in 31 von 32 und bei der ED-Wertregel in 23 von 32 Fällen. Ohne neue Antworten blieb jede der 96 antwortabhängigen Reparaturen unvollständig. Die Reparatur hält dann bei der ersten fehlenden Antwort an.

## Was wird repariert?

Wie in ED beginnen 32 Starts je Verfahren mit sechs beantworteten Fragen aus 48 Angeboten. Bei der siebten Antwort sind Akteur und Adressat vertauscht. Erst nach elf weiteren Auskünften wird der Fehler berichtigt. Diese Berichtigung ist vorgegeben und zählt nicht als Zusatzfrage.

Die Reparatur übernimmt die ersten sieben Fragen samt berichtigter Antwort. Aus diesem Stand wählt sie die achte Frage. Erst nach der Wahl sucht sie deren Antwort im lokalen Protokoll der 18 tatsächlich erfragten Lektionen. Frühere Antworten, die in der neuen Folge noch nicht vorkamen, bleiben der Auswahl verborgen. Bei fester oder zufällig vorab bestimmter Reihenfolge bleibt der gesamte Plan gültig.

Fehlt eine Antwort, verbraucht eine neue Anfrage einen Budgetplatz. Ohne Budget liefert die Reparatur die offene Frage und keinen Kopf. Beim Fortsetzen bleibt der bisherige Fortschritt erhalten. Erst am Ende passt sie den DU-Kopf einmal an die rekonstruierten 18 Lektionen an. Die alte Folge bleibt unverändert. Ein vollständiger sauberer Lehrlauf dient ausschließlich im Messprogramm nach Abschluss der Reparatur als Gegenprobe. Geprüft werden Reihenfolge, jede Unterbrechung, sämtliche zusätzlichen Anfragen und die Modellbytes. Die ED-Prüfantworten kommen erst danach zur Auswertung.

## Wie viele Zusatzfragen reichen?

Jede Budgetspalte zählt vollständig reparierte Starts von 32. Die Budgets gelten kumulativ. Der Mittelwert gibt die Zahl neuer Anfragen je Start an.

| Verfahren | Gesamt | Mittel | Spanne | 0 | 1 | 2 | 4 | 8 | 11 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fest | 0 | 0 | 0 | 32 | 32 | 32 | 32 | 32 | 32 |
| Zufall | 0 | 0 | 0 | 32 | 32 | 32 | 32 | 32 | 32 |
| Unsicherheit | 183 | 5,72 | 1–9 | 0 | 1 | 1 | 5 | 31 | 32 |
| DV-Vorschau | 178 | 5,56 | 3–8 | 0 | 0 | 0 | 8 | 32 | 32 |
| ED-Wertregel | 235 | 7,34 | 4–10 | 0 | 0 | 0 | 1 | 23 | 32 |

Die folgende Verteilung zählt Starts mit genau der angegebenen Zahl zusätzlicher Anfragen. Die Liste `extra` im Messprotokoll enthält die Einzelwerte in der Reihenfolge der Startwerte 0 bis 31. Den höchsten Bedarf hatte die Wertregel bei Start 12 mit zehn neuen Antworten. Für Unsicherheit war Start 28 mit neun Antworten der einzige Fall über acht.

| Verfahren | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fest | 32 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Zufall | 32 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Unsicherheit | 0 | 1 | 0 | 1 | 3 | 7 | 13 | 3 | 3 | 1 | 0 | 0 |
| DV-Vorschau | 0 | 0 | 0 | 5 | 3 | 7 | 6 | 8 | 3 | 0 | 0 | 0 |
| ED-Wertregel | 0 | 0 | 0 | 0 | 1 | 2 | 8 | 5 | 7 | 8 | 1 | 0 |

## Wann schadet die bloße Berichtigung?

Die bloße Berichtigung tauscht nur die siebte Antwort aus und lässt alle elf späteren Fragen stehen. Vergleichsbasis ist der von Anfang an richtige Unterricht, den die vollständige Reparatur exakt erreicht. Auf den 24 ED-Formen kostet eine Enthaltung einen Punkt und ein Fehler fünf. Die letzten drei Spalten zählen die Starts, in denen die bloße Berichtigung teurer, gleich teuer oder günstiger als der saubere Verlauf ausfiel.

| Verfahren | Sauber, Kosten / Fehler | Nur berichtigt, Kosten / Fehler | Teurer | Gleich | Günstiger |
|---|---:|---:|---:|---:|---:|
| Fest | 502 / 30 | 502 / 30 | 0 | 32 | 0 |
| Zufall | 445 / 26 | 445 / 26 | 0 | 32 | 0 |
| Unsicherheit | 353 / 10 | 413 / 24 | 14 | 4 | 14 |
| DV-Vorschau | 500 / 44 | 509 / 43 | 11 | 12 | 9 |
| ED-Wertregel | 417 / 25 | 507 / 41 | 17 | 3 | 12 |

Bei Unsicherheit halten sich günstigere und teurere Starts die Waage. Trotzdem verursacht die bloße Berichtigung insgesamt 60 Mehrkostenpunkte. Bei der Wertregel sind es 90, bei der Vorschau neun. Die vollständige Reparatur sichert den beabsichtigten Unterricht. Einzelne verzerrte Folgen können auf dieser Textgruppe zufällig besser abschneiden. Die Kosten der Zusatzfragen sind getrennt ausgewiesen und gehen nicht in die Antwortkosten ein.

## Grenzen und Wiederholung

Vorausgesetzt sind ein vertrauenswürdiges geordnetes Protokoll, unveränderte Angebote und Auswahlregeln sowie eine einzige bekannte Fehlantwort. Die ED-Texte werden erneut verwendet. 32 Starts auf derselben Gruppe belegen keinen Transfer auf neue Autoren. Die Messung betrifft den lokalen DU-Kopf und prüft keine verteilte Speicherung oder Wiederaufnahme nach Prozessabbruch.

Vier Tests prüften unter anderem das Fortsetzen in Einzelschritten, unveränderte Eingabedaten, ungültige Antworten und einen simulierten Ausfall der Lehrfunktion. Lauf und vollständiger Replay ergaben dieselbe SHA-256-Prüfsumme `8eaedde1e03b544ff8102ca9f0ef8302db59ae9aba423c630c8c85d8a938f49e`.

```bash
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python scripts/recover11ed2.py --out local run
PYTHONHASHSEED=122 python scripts/recover11ed2.py --out local replay
```

## PT11ED3 · Fortsetzen nach Prozessende

[Implementierung](../src/vibeweights/resume11ed3.py) · [Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/52143535187/job/161237790640) · [Einzelwerte](evidence/pt11/selection11eb/restart.json)

Die erste Fassung konnte einen unterbrochenen Unterricht nur im selben Prozess fortsetzen. ED3 speichert nach höchstens zwei neuen Antworten den erreichten Stand. Ein zweiter Python-Prozess rekonstruiert den bisherigen Weg aus überprüften Antworten, bevor er den Lehrer wieder befragt. Ein dritter wiederholt die Wiederherstellung. Es wurden jeweils alle 160 Fragefolgen, Aufwände und neu gelernten Gewichte mit dem von Beginn an korrekten Lauf verglichen.

| Auswahl | Noch offen von 32 | Neue Antworten vor dem Speichern | Nach dem Laden |
|---|---:|---:|---:|
| Feste Reihenfolge | 0 | 0 | 0 |
| Zufall | 0 | 0 | 0 |
| Unsicherheit | 31 | 63 | 120 |
| DV-Vorschau | 32 | 64 | 114 |
| ED-Wertregel | 32 | 64 | 171 |
| Gesamt | 95 | 191 | 405 |

Kein erneutes Bezahlen einer bereits beantworteten Frage. Bei 65 Verläufen war keine weitere Antwort nötig. Für alle 160 stimmen Ergebnisbytes und Reihenfolge, die Summen vor und nach dem Laden ergeben wieder 596. Der Vergleich kostet Rechenzeit für das erneute Durchlaufen der bereits beantworteten Schritte. Die benötigte Lehrzeit wurde nicht gemessen.

Das 51.382 Byte große Versuchspaket umfasst alle 160 ursprünglichen Protokolle mit Korrekturen und Zwischenständen. Der Versuch prüft seine SHA-256-Summe gegen einen separat im Laborprogramm hinterlegten Wert. Der einzelne Zwischenstand bindet Plan, Reihenfolge, Angebot, Korrektur und Schwelle. Falsche Antwortnummern, geänderte Pläne, vertauschte Schritte und ungültige Zähler müssen scheitern. Die sechs [Tests](../tests/test_resume11ed3.py) schließen Fälle mit fehlgeschlagenem Lehreraufruf ein. Dann verweigert ED3 die Sicherung, da eine verbrauchte Anfrage ohne verwertbare Antwort vorliegt.

Der Aufrufer muss den aktuellen Prüfwert vertrauenswürdig verwalten. Eine alte, ehemals gültige Datei zusammen mit ihrem alten Prüfwert erkennt die Methode allein nicht. Der Versuch behandelt kontrollierte Prozesswechsel. Ein Stromausfall während des Schreibens, mehrere Lehrer mit widersprechenden Revisionen und die Wiederaufnahme einer noch laufenden Anfrage sind offen. Keine automatische Rücknahme oder Änderung der aktiven Population.

```sh
python scripts/resume11ed3.py --out local save
python scripts/resume11ed3.py --out local run
PYTHONHASHSEED=122 python scripts/resume11ed3.py --out local replay
```
