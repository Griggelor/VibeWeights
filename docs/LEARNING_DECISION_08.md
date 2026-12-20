# Prioritätsentscheidung und Prüfplan für PT02

20. Dezember 2026 · [Aktive Roadmap](ACTIVE_ROADMAP.md) · [Ausgewerteter Stand](https://github.com/Griggelor/VibeWeights/commit/62672b11b7472e6a6e46cca22d313931029c704c)

## Welches Problem würde jeder Weg lösen?

| Weg | Stärkster Befund dafür | Was noch fehlt | Entscheidung |
|---|---|---|---|
| Vortrainierte Gewichte direkt übernehmen | Drei originale Qwen3-Partitionierungen reproduzieren 15/15 Referenzausgaben auf Logit-Ebene. Ein späterer Versuch mit gelerntem Ausgabekopf erreicht 16/16, die Zufalls- und Embedding-Kontrollen jeweils 11/16. | Die erste Messung reproduziert die Originalkette. Die zweite betrifft eine enge Klassifikation mit zusätzlichem Training. Beide lassen offen, ob ein Fragment die fehlende Sprachfähigkeit eigenständig beisteuert. | Technisch plausibler Reserveweg bei nachgewiesener Kompetenzlücke. |
| Aus bestätigten Beispielen lernen | Mit der richtigen Regel löst das unveränderte Phi beide Aufgabenfamilien. Genau hier ist der Verlust der Unterscheidung nach dem Gewichtsupdate messbar. | Erwerb, Übertragung und Erhalt anderer Antworten sind einzeln nachzuweisen. | Vorrang, weil wir die fehlerhafte Stufe mit vorhandenen Mitteln isolieren können. |
| Antworten mehrerer Modelle nutzen | Qwen erkennt bei zwei fremden Welten in beiden Reihenfolgen die fehlende Regel, wo Phi eine Klasse nennt. | Im deutschen Versuch liefert kein zweites Modell einen zusätzlichen richtigen Fall mit Gesprächsinhalt. Ob Austausch zwischen Experten neue Antworten erzeugt, wurde dabei nicht untersucht. | Den früheren Vorschlag eines parallelen Kooperationsversuchs zurückstellen. |

Belege für den ersten Weg sind [Fragmentimport A0](FRAGMENT_ASSIMILATION.md) und [A1 mit lokalem Kopf](FRAGMENT_CONDITIONING_A1.md). Die älteren Qwen3-Fragmente und der aktuelle Qwen3-4B-Instruct-Vergleich sind verschiedene Versuche. Ein Import vortrainierter Gewichte, ein auf Beispielen trainiertes Modul und die [direkte analytische Konstruktion von Gewichten](VISION_ARCHITEKTUR_v05.md) sind getrennte Herkunftsformen. PT02 gehört zum Training auf Beispielen.

## Brächte ein weiterer Experte gerade jetzt einen zusätzlichen Treffer?

Nachanalyse der [54 bereits bewerteten Antworten](evidence/round07/review.json) aus [zwei deutschen Gesprächen](DIALOGUE07_RESULTS.md). Ein Fall gilt in der letzten Spalte als lösbar, wenn mindestens eine der drei vorhandenen Antworten richtig ist. Das ist die Obergrenze für die nachträgliche Auswahl aus diesen Antworten. Sie misst keinen Lerngewinn einer Gruppe.

| Art der Frage | Phi | Qwen | Granite | Beste vorhandene Antwort je Fall |
|---|---:|---:|---:|---:|
| Mit Verlauf und bestimmbarer Antwort | 10/12 | 10/12 | 3/12 | 10/12 |
| Mit Verlauf, aber anderer Name oder Widerruf | 2/4 | 0/4 | 0/4 | 2/4 |
| Ohne vorherige Angaben | 0/2 | 1/2 | 2/2 | 2/2 |
| Gesamt | 12/18 | 11/18 | 5/18 | 14/18 |

**Die beiden zusätzlichen Treffer betreffen nur fehlende Ausgangsinformation.** Alle drei Modelle scheitern in der Hauptwertung bei der Werkstatt-Gegenwelt, dem ähnlichen Namen im Radiodialog, dem Widerruf des Sendetags und dem Archivtag. Beim Archivtag nennt Phi den richtigen Sonntag, die Antwort wird jedoch abgeschnitten. Auch die beiden getrennten verdeckten Bewertungen ergeben bei den 16 Fragen mit Verlauf keinen Zusatztreffer gegenüber Phi. Beide strittigen Urteile betreffen den leeren Kontext. Die Aufteilung wurde nach der ursprünglichen Messung gewählt. Sie ist eine Entscheidungshilfe mit kleiner Stichprobe.

Dagegen spricht für Qwen das Ergebnis bei gleichzeitig vorgelegten Regeln. Es gewinnt gegenüber Phi drei Anwendungen und verliert zwei. Bei exakt ausgewählter Regel lösen beide 8/8. Nur die bereits ausgewählte Regel liefert diese sichere Basis. Dass die Anwendung die richtige Regel aus einem beliebigen Gespräch selbst findet, bleibt offen.

## Was genau muss das Lernen verbessern?

Die [Diagnose am gespeicherten PT01-Nachkommen](PT01_DIAGNOSIS_RESULTS.md) zerlegt die Kreuzentropie in zwei Bestandteile. Der Verlustanteil für die Ausgabe eines der beiden passenden Wörter sank von 3,810 auf 0,002 je Zieltoken. Der Verlust bei der Wahl des richtigen Wortes innerhalb dieses Paares stieg von 0,680 auf 0,784. Auch bei entgegengesetzten Zielklassen wirkt die geänderte letzte Projektion in fast dieselbe Richtung. Dies ist ein Hinweis auf eine gemeinsame Antworttendenz. Die Messung identifiziert keine eindeutige Ursache.

Die frühere [Variation der Eingriffsstärke](DEVELOPMENT_CONTINUATION_DEV536_ACTUAL.md) brachte keinen stabilen Kompromiss. Daher lautet die neue Hypothese, dass ein Lernsignal, das den Unterschied zwischen Gegenwelten ausdrücklich bewertet, gegenüber einem gleich teuren herkömmlichen Update mehr vollständige Paare löst und die Enthaltung erhält. Ob das gelingt, ist offen.

## PT02 als ein begrenzter Lernversuch

**Die folgenden Zahlen sind Planungsentscheidungen.** Vor dem ersten Modelllauf werden Material, Auswertung und Grenzen festgeschrieben. Es werden ausschließlich neue synthetische Daten verwendet. Die früheren PT01-Fragen bleiben bei ihrer ursprünglichen Verwendung. Weder frühere Sperren wie [dev337](DEVELOPMENT_CONTINUATION_DEV337.md) noch die [Anforderungen an Dialoglernen](DIALOGIC_LEARNING.md) werden verändert.

1. **Daten und Zugang.** Zwei neue Regelfamilien mit je zwei fiktiven Welten. Pro Familie und Stufe vier Objektpaare, also acht Anwendungsfragen. Zwei Merkmale, je zwei Objekte pro Merkmal, umgekehrte Zuordnung in der zweiten Welt. Objekt und Wortlaut bleiben innerhalb jedes Paars gleich. Übung, Entwicklung, Kalibrierung und Abschluss verwenden getrennte Objekte und Vorlagen. Überprüfen, dass weder Namen noch Reihenfolge die Lösung verraten. Fünf weitere Fälle je Familie und Stufe prüfen fremde Welt, verborgenes Merkmal, ungeregeltes Merkmal sowie zwei bestehende Nebenfähigkeiten. Nur der Prüfer erhält die Sollwerte der Prüfgruppen. Die Lernarme erhalten ausschließlich die zugehörigen Übungsziele.
2. **Kontext vor Gewichten.** Auf gesondertem Vorprüfungsmaterial werden Originaldialog, von Hand überprüfte aktuelle Regel, aktueller Journaleintrag nach Neustart und fehlende Regel verglichen. Separat Korrektur und ersatzlosen Widerruf je Familie prüfen. Bei fehlender Information wird explizites Nichtwissen erwartet. Der Schlüssel für den kontrollierten Journalabruf ist vorgegeben. Ein Fehler im Originaldialog bei erfolgreichem Regelauszug zeigt eine Grenze der Dialogverarbeitung. Ein Fehler erst beim Journalzugriff betrifft Auswahl oder Revision. Wenn schon die geprüfte Regel scheitert, fehlt die positive Kontrolle für das Training. Vor dem Fit müssen die aktuelle Regel und der Journalarm die Vorprüfung der Roadmap bestehen. Bei falschem Geltungsbereich, falscher Revision oder unbelegter Behauptung in den Negativkontrollen zuerst die Ursache beheben.
3. **Ein Vergleich mit festem Budget.** Aus demselben unveränderten Phi-Stand entstehen eine Kontrollkopie und zwei isolierte Lernkandidaten. Beide Lernarme sehen dieselben Übungspaare und eigene, von der Prüfung getrennte Beispiele für Enthaltung. Gleicher veränderbarer Gewichtsbereich, gleiche Initialisierung, Tokenexposition und Rechenobergrenze. Der Referenzarm lernt die vollständige richtige Antwort. Der zweite Arm bewertet zusätzlich, ob die richtige Folge gegenüber der Gegenklasse bevorzugt wird und sich die Präferenz beim Weltwechsel umkehrt. Beide führen dieselben Vergleichsrechnungen aus. Vorab die Gewichtung, Schrittzahl, Kosten und genau einen Endzustand pro Arm festlegen. Kein Nachtrainieren an Prüffehlern.
4. **Entscheidung nach freier Ausgabe.** Ein einzelner Klassentipp kann 4/8 Einzelfragen treffen, aber kein Gegenpaar. Je Stufe zählen deshalb vollständige Paare, einzelne Gewinne und Verluste, Enthaltungen, Nebenfähigkeiten und Abbrüche getrennt. Beim Test der Gewichte fehlen Journal, Regeltext, Antwortliste und Lehrer. Die getrennte Auswertung der beiden möglichen Wortfolgen bleibt Diagnose. Vor dem Fit muss die unveränderte Referenz ohne Evidenz die Kontrollen bestehen und darf die verdeckte Regel nicht bereits beherrschen. Ein Gewinn des neuen Verfahrens wird nur bei mehr vollständigen Paaren ohne zusätzliche Verluste unter vergleichbarem Budget behauptet. Nur Übungserfolge mit vollständig erhaltenen Kontrollen erlauben eine Prüfung an Entwicklungsfällen. Bei Gleichstand erhält das einfachere Verfahren Vorrang. Erfüllt kein Arm die Übungsziele, endet dieser Versuch.
5. **Unabhängige Prüfung.** Nur einen vor der Kalibrierung fixierten Kandidaten weiterführen. Die Abschlussgruppe erst nach bestandener Kalibrierung einmalig auswerten. Gespeicherten Zustand, Prüfsummen, Rohantworten und exakte Wiederholung im frischen Prozess dokumentieren. Ein positives Resultat auf neuem Material wiederholen. Korrektur und Widerruf in einem weiteren kontrollierten Durchgang testen.

**Auswertung von Korrektur und Widerruf in Schritt 4.** Nur die erste Welt erhält eine Korrektur, die zweite bleibt als Kontrolle unverändert. Später wird die korrigierte Regel ohne Ersatz widerrufen. Zu jedem Zeitpunkt eine eigene gespeicherte Version prüfen. Alle vier Fälle der geänderten Welt müssen nach der Korrektur den neuen Wert und nach dem Widerruf Nichtwissen zeigen. Alle vier Fälle der anderen Welt sowie die fünf Kontrollen müssen richtig bleiben. Eine reine Journaländerung bei unverändertem Modell ist die Gegenprobe. Der Nachweis betrifft die beobachteten Antworten, keine sichere Entfernung von Informationen aus Gewichten oder älteren Kopien.

## Wann die Priorität wechselt

- **Der Ausgangsexperte scheitert schon mit eindeutiger Regel.** Auf neuen Fällen denselben Test mit einem belegbar geeigneten Quellmodell durchführen. Nur wenn das Quellmodell die Lücke reproduzierbar schließt, lohnt ein gezielter Fragmentimport. Dann vollständiges Quellmodell abschalten, Fragment entfernen oder durch zufällige Gewichte ersetzen und einen gleich großen Ausgabekopf allein prüfen. Zusätzliche korrekte Antworten müssen mit Entfernung des echten Fragments verschwinden. Kosten und verlorene Antworten mitwerten.
- **Die Regel wird verstanden, nach dem Fit aber verwechselt.** Den Eingriff an der Stelle der ersten Fehlentscheidung untersuchen. Ohne neue überprüfbare Hypothese keine weitere Trainingsserie. Ein besserer Ausgangsexperte ist dafür bisher keine belegte Lösung.
- **Das gelernte Verhalten bleibt stabil, aber einer zweiten Fähigkeit fehlt der Zugang.** Erst bei wiederholbaren exklusiven Beiträgen auf neuen inhaltlichen Fragen ist der nächste Versuch in der bestehenden Population begründet. [Frühere soziale Messungen](DEVELOPMENT_CONTINUATION_DEV604.md) zeigen, wie ein ungenutzter Spezialist einen Fortschritt vortäuschen kann.

## Nachrechnung ohne Inferenz

Vom Repository-Stamm mit Python 3.12 zuerst `python scripts/check_round07.py` ausführen. Der Prüfer kontrolliert Messdateien, Rohantworten und Einzelurteile. Die zusätzliche Aufteilung lässt sich anschließend mit diesem Ausschnitt nachrechnen.

```python
import json
from pathlib import Path

scores = json.loads(Path("docs/evidence/round07/review.json").read_bytes())
models = ("phi", "qwen", "granite")
groups = {"answerable": [], "near_or_withdrawn": [], "empty": []}
for key in scores["phi"]:
    kind = key.split("/")[1]
    group = "empty" if kind == "empty" else (
        "near_or_withdrawn" if kind in ("near", "withdrawal") else "answerable")
    groups[group].append(key)

for vote in ("correct", "first_correct", "second_correct"):
    for group, keys in groups.items():
        count = [sum(scores[m][k][vote] for k in keys) for m in models]
        added = [k for k in keys if not scores["phi"][k][vote]
                 and any(scores[m][k][vote] for m in models)]
        print(vote, group, len(keys), count, count[0] + len(added), added)
```
