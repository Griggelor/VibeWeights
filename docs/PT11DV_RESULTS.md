# PT11DV · Welche zwölf Fragen lohnen sich?

[Versuchsplan](PT11DU_PLAN.md) · [Auswahlregel](../src/vibeweights/inquiry11dv.py) · [Laborlauf](../scripts/choose11dv.py) · [Messprotokoll](evidence/pt11/roles11du/choice.json) · [Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/52130201827/job/161195011065)

**Die vorab festgelegte Vorschau verfehlt das Ziel.** Auf den ersten Berichten verursacht sie 166 Kostenpunkte und 17 Fehler. Die Auswahl nach Unsicherheit kommt auf 108 Punkte und drei Fehler. Bei der zweiten Formulierung ist die Vorschau mit 28 Punkten und einem Fehler im Mittel am günstigsten. Der Vorteil auf dieser Kontrollaufgabe ändert das negative Gesamturteil nicht. Aus dem Versuch folgt kein Wechsel der Auswahlregel.

## Vergleich bei gleichem Unterrichtsbudget

Für jede von 32 Startmengen bekommen alle fünf Verfahren dieselben sechs beantworteten Beispiele aus 48 [Lehrformen](../scripts/course11du.py). Danach dürfen sie zwölf weitere unterschiedliche Fragen stellen. Zur Auswahl stehen maskierte Wortfolgen. Namen und Verb sind durch Platzhalter ersetzt. Die Reihenfolge ergibt sich aus der Prüfsumme der maskierten Folge. Erst nach Wahl eines Index liefert die Lehrfunktion dessen richtige Rollenverteilung.

Die feste Auswahl nimmt den jeweils ersten freien Index. Die Zufallswahl folgt einer pro Startwert gemischten Reihenfolge. Die geschichtete Wahl wechselt zwischen Gruppen mit unterschiedlich vielen Namen vor dem Verb. Die Unsicherheitsregel wählt den kleinsten Abstand zwischen der besten und zweitbesten Zuordnung.

Die **Vorschau** spielt für jede Frage alle sechs möglichen Antworten durch. Sie gewichtet die Antworten anhand der gegenwärtigen Modellwerte und schätzt, wie sich der Abstand der beiden besten Zuordnungen auf den übrigen freien Angeboten verändert. Abstände über eins bringen keinen zusätzlichen Nutzen. Die Frage selbst zählt dabei nicht mit. Die Regel zieht die erwarteten Fehlerkosten auf den sechs Startbeispielen ab. Später erfragte Beispiele aktualisieren das Modell, erweitern aber diese Schutzmenge nicht. Die Gewichtung ist eine Modellannahme. Eine größere Trennschärfe kann auch eine falsche Antwort begünstigen.

**Erfolgskriterium.** Die unveränderte Vorschau muss im Mittel weniger kosten als jede der vier Vergleichsregeln und darf jeweils höchstens gleich viele Fehler machen. Primär zählen die ersten Berichte aus DU. Die zweite Formulierung aus DW ist eine zusätzliche Kontrolle. Der Laborlauf verlangt für ein positives Gesamturteil den Erfolg auf beiden Seiten. Die Vergleiche verwenden ausschließlich den Unterricht mit korrekten Auskünften.

## Ergebnisse auf den zurückgehaltenen Berichten

Jede Zeile umfasst 32 Startmengen × zwölf Formen. Die 384 Entscheidungen betreffen dieselben zwölf Formen in wiederholten Trainingsläufen. Pro Form prüft der Lauf die Rollenreferenz aller 72 konkreten Wort- und Namensvarianten und bewertet eine normalisierte Modellentscheidung. DV misst die Rollenwahl vor der Schlussregel. Es gibt hier keine 384 unabhängigen Satzmuster und keinen Nachweis über Veröffentlichungen im Host.

Eine Enthaltung kostet einen Punkt. Eine falsche Zuordnung kostet vier Punkte für den Fehlvorschlag und einen für die fehlende richtige Zuordnung. Die Tabelle zeigt Summen, der Mittelwert bezieht sich auf einen Start mit zwölf Formen. Die letzten drei Zahlen geben an, bei wie vielen gleichen Starts die Vorschau weniger, gleich viel oder mehr kostete als das jeweilige Vergleichsverfahren.

| Bericht | Auswahl | Richtig | Offen | Falsch | Kosten | Mittelwert | Vorschau günstiger / gleich / teurer |
|---|---|---:|---:|---:|---:|---:|---:|
| Erstbericht | Vorschau | 286 | 81 | 17 | 166 | 5,19 | – |
| Erstbericht | Fest | 281 | 101 | 2 | 111 | 3,47 | 6 / 5 / 21 |
| Erstbericht | Zufall | 268 | 105 | 11 | 160 | 5,00 | 16 / 0 / 16 |
| Erstbericht | Geschichtet | 253 | 112 | 19 | 207 | 6,47 | 20 / 3 / 9 |
| Erstbericht | Unsicherheit | 288 | 93 | 3 | 108 | 3,38 | 5 / 8 / 19 |
| Zweitbericht | Vorschau | 360 | 23 | 1 | 28 | 0,88 | – |
| Zweitbericht | Fest | 334 | 48 | 2 | 58 | 1,81 | 17 / 7 / 8 |
| Zweitbericht | Zufall | 341 | 38 | 5 | 63 | 1,97 | 15 / 13 / 4 |
| Zweitbericht | Geschichtet | 334 | 44 | 6 | 74 | 2,31 | 21 / 7 / 4 |
| Zweitbericht | Unsicherheit | 361 | 21 | 2 | 31 | 0,97 | 8 / 11 / 13 |

Im Erstbericht enthält sich die Vorschau zwölfmal seltener als die Unsicherheitsregel, macht aber 14 zusätzliche Fehler. Beim Zweitbericht spart sie durch einen vermiedenen Fehler fünf Punkte und verliert zwei durch zusätzliche Enthaltungen. Der Nettovorteil von drei Punkten geht mit nur acht günstigeren und 13 teureren Starts einher. Er belegt keinen stabilen Vorteil bei wechselnden Startbeispielen.

## Falschauskünfte, Rücknahme und Wiederherstellung

Nach abgeschlossener Auswahl vertauscht der Versuch in der letzten Auskunft Akteur und Adressat. In einem getrennten Versuch mit korrekten Antworten entfernt er die erste der zwölf zusätzlichen Auskünfte, während alle elf späteren Auskünfte erhalten bleiben. Die nachfolgenden Fragen werden nicht neu gewählt. Die Probe erfasst damit die Wirkung auf ein festes Unterrichtsprotokoll. Sie erfasst nicht, wie eine frühe Falschauskunft die weitere Fragenauswahl verändert hätte.

| Auswahl | Erstbericht korrekt / letzte falsch / frühe entfernt | Zweitbericht korrekt / letzte falsch / frühe entfernt |
|---|---:|---:|
| Vorschau | 166 / 183 / 182 | 28 / 68 / 43 |
| Fest | 111 / 143 / 96 | 58 / 81 / 68 |
| Zufall | 160 / 194 / 162 | 63 / 150 / 82 |
| Geschichtet | 207 / 205 / 202 | 74 / 101 / 91 |
| Unsicherheit | 108 / 131 / 116 | 31 / 63 / 45 |

Die Tabelle zeigt Kostenpunkte. In der Vorschau steigen die Fehlerzahlen auf dem Erstbericht von 17 auf 18 beziehungsweise 19 und auf dem Zweitbericht von einem auf sechs beziehungsweise zwei. Einzelne andere Regeln profitieren in der Summe von einer Entfernung oder sogar von der Vertauschung. Ein zusätzlicher richtiger Lehrfall verbessert folglich nicht zwingend die Übertragung auf die Reserve.

Für jede der 160 Auswahlfolgen wurden drei Modellstände gespeichert. Bei der Erzeugung musste jede Korrektur und jede erneute Aufnahme den ursprünglichen Modellstand bytegenau wiederherstellen. Der veränderte Stand musste sich jeweils davon unterscheiden. Das ergibt 320 Wiederherstellungsprüfungen durch erneutes Anpassen aus den Antworten. Der Replay prüft die gespeicherten 480 Modelle und ihre Ergebnisse. Er führt diese Korrekturschritte nicht erneut aus.

## Lokale Gegenprüfungen

Die folgenden Prüfungen ergänzen das Messprotokoll. Sie ändern weder die Auswahlfolgen noch das Erfolgskriterium.

- **Zugriff auf Antworten.** Alle 160 Folgen enthielten je 18 eindeutige Indizes und je Start dieselben sechs Anfangsbeispiele. Für jede Folge wurden die 30 ungewählten Antworten zyklisch durch andere Rollenzuordnungen ersetzt und die Auswahl erneut ausgeführt. Alle 160 Folgen blieben identisch. Zusammen mit der Übergabe ausschließlich maskierter Angebote an `School` ergab sich kein Hinweis auf Zugriff auf ungewählte Antworten. Der lokale Lehrprozess selbst besitzt alle Antworten.
- **Vorschau gegen vollständige Neuanpassung.** Bei den Startwerten 0, 15 und 31 wurden nach sechs, elf und 17 Antworten die tatsächlich nächste, die erste freie und die letzte freie Frage mit allen sechs möglichen Antworten durchgerechnet. Jeweils fünf Auswertungspositionen ergaben 810 Vergleiche der sechs Zuordnungswerte. Die größte absolute Abweichung von `Head.fit` lag unter 5,1 × 10⁻¹⁰. Alle drei [DV-Tests](../tests/test_inquiry11dv.py) bestanden.
- **Wirksamkeit des Schutzterms.** Nur in vier der 384 Auswahlschritte hatte überhaupt eine simulierte Antwort positive Kosten auf den Startbeispielen. Bei unveränderter Historie wählte die Vorschau auch ohne diesen Abzug in allen 384 Schritten dieselbe Frage. Ein Beitrag dieses Schutzterms zur gemessenen Auswahl ist daher nicht belegt.
- **Eingangsfilter.** Der [Leser](../src/vibeweights/triad11du.py) sperrt 13 der 48 Lehrformen bei der Vorhersage. 27 der 32 Startmengen enthalten mindestens eine davon. Die Auswahl bewertet trotzdem die Abstände auf diesen Formen. In einer nachträglichen Rechnung wurden die Abstände nur über die übrigen ungesperrten Formen gemittelt und für gesperrte Startbeispiele konstante Enthaltungskosten angesetzt. Bei festgehaltener bisheriger Auswahl änderten sich 218 von 384 Einzelentscheidungen. Die Anpassung allein bei den Startbeispielen änderte keine. Gesperrte Formen können weiterhin Lerninformation für andere Texte liefern.

Die letzte Gegenprobe zeigt, dass die Bewertung der übrigen Angebote die Fragenauswahl stark beeinflusst. Sie misst keinen Lerngewinn einer geänderten Regel. Dafür müssten alle Folgefragen neu gewählt und die Regeln nach vorheriger Festlegung an neuen Formulierungen verglichen werden.

## Reproduktion

Der [Workflow](../.github/workflows/pt11dv-choice.yml) verwendet Python 3.12 und NumPy 2.3.5. Er trennt Unterricht, Messung und Wiederholung in eigene Prozesse. Für einen frischen Lauf muss das Zielverzeichnis frei von früheren Versuchsausgaben sein.

```bash
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python scripts/choose11dv.py --out local fit
python scripts/choose11dv.py --out local run
PYTHONHASHSEED=122 python scripts/choose11dv.py --out local replay
```

Der Auswahlindex einschließlich der Modellprüfsummen hat den SHA-256-Wert `ed0dbb8707fffc5f3c5923ca13bcad6c83bafcc8210f20289527dfba505a5aeb`. Der lokale Replay bestätigte für `choice.json` den Wert `94684cd43357f19ee422f1b9d7b3611e0edcf976ad64bf23edb23b96aaf3683f`.
