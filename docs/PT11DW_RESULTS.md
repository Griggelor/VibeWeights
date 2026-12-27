# PT11DW · Was leisten zwei Beschreibungen desselben Vorgangs?

[Versuchsplan](PT11DU_PLAN.md) · [Code auf GitHub](https://github.com/Griggelor/VibeWeights/commit/c7c6f81d3eeb74b7304e158029b7fbca5dc8ca78) · [GitHub-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52129717715/job/161193441312) · [Messprotokoll](evidence/pt11/roles11du/paired.json)

**Mit dem Kontextleser auf beiden Seiten gelangen zehn von zwölf Vorlagenpaaren vollständig.** Die beiden gemischten Kombinationen lösten je fünf, zwei Positionsleser nur zwei. Keine Kombination gab im Hauptlauf eine falsche Hypothese ab. Eine zusätzliche Absicherung gegenüber dem Kontextleser allein ist damit nicht belegt. Er las schon den ersten Bericht ohne Fehlzuordnung und den zweiten in allen Fällen richtig.

**Wenn beide Meldungen dieselbe falsche Person nannten, bestätigten die beiden Kontextleser die falsche Zuordnung in zehn von zwölf Fällen.** Die Übereinstimmung der Meldungen kann eine externe Wahrheitsprüfung nicht ersetzen. Der Versuch bleibt auf den Laborbetrieb ohne Veröffentlichung beschränkt.

## Was wurde geprüft?

Der [erste Bericht](../scripts/holdout11du.py) und die [zweite Formulierung](../scripts/second11dw.py) benennen jeweils drei Personen. Eine davon handelt, eine ist Adressat und die dritte wird nur erwähnt. Der Host gibt das Personenverzeichnis vor. Die zweite Formulierung entstand in Kenntnis des Ereignisses und unabhängig vom Modell. Die beiden Texte sind keine unabhängig erhobenen Zeugenaussagen.

Zwölf Vorlagenpaare mit je zwölf Verben und sechs Namensfolgen ergeben 864 Fälle mit 1.728 verschiedenen Texten. **Die 72 Varianten einer Vorlage sind voneinander abhängig.** Die getrennte Prüfung mit [`reserve()` und `reserve(second=True)`](../scripts/study11du.py) behielt auf beiden Seiten alle 864 Fälle. Nach Maskierung der drei Namen und des Verbs gab es je zwölf Wortfolgen, keine Überschneidung zwischen den Seiten und keine mit den 48 Lehrformen.

Der [Versuch](../scripts/paired11dw.py) lädt die gespeicherten Leser und die Inferenztabelle. Der Kontextleser nutzt zusätzlich zu Positionen und Abständen die Wortumgebung. Die Positionsvariante wurde ohne diese Kontextmerkmale gelernt. [Duet](../src/vibeweights/triad11du.py) bindet jeden Leser an seine Textposition. [PairGate](../src/vibeweights/concord11ds.py) prüft den Vorgang, die geordneten Texte, die beiden bestätigenden Quellen und ihre angegebenen Wurzeln. Der [Ereignisexperte](../src/vibeweights/event11dh.py) verlangt anschließend dieselbe gerichtete Handlung in beiden Lesarten.

Pro Fall gehen drei direkte Fragen durch die echte Environment, eine je ungeordnetem Namenspaar. Beim richtigen Paar steht die Handlung in der korrekten Richtung in der ersten Regel. Nur die Antwortklasse 0 zählt dort als Treffer. Bei beiden anderen Paaren zählt jede Hypothese als Fehler, auch Klasse 2. Vollständig ist ausschließlich das Ergebnis `(0, None, None)`. Gegenrichtung und negatives Fragevorzeichen gehören zur getrennten DU-Prüfung. Der Host prüft für jeden Aufruf, dass die Eingabefakten unverändert bleiben und weder Veröffentlichungen noch Ausführungsfehler auftreten.

## Hauptlauf

| Erster Leser | Zweiter Leser | Vollständige Formen | Vollständige Fälle | Mindestens eine Lesart fehlt | Lesarten widersprechen sich | Fehlhypothesen |
|---|---|---:|---:|---:|---:|---:|
| Kontext | Kontext | 10 | 720 | 144 | 0 | 0 |
| Kontext | Position | 5 | 360 | 504 | 0 | 0 |
| Position | Kontext | 5 | 360 | 288 | 216 | 0 |
| Position | Position | 2 | 144 | 648 | 72 | 0 |

Jede vollständig gelöste Form gelang in allen 72 Varianten. Bei den übrigen Formen fehlte durchgehend der richtige Vorschlag. Die beiden gemischten Kombinationen erzielten dieselbe Gesamtzahl auf unterschiedlichen Vorlagen. Nur zwei Formen gelangen beiden Kombinationen.

Die getrennte Diagnose ruft `discover` pro Text und Namenspaar ohne Herkunftsprüfung oder Schlussregel auf. Sie bewertet die erkannte Handlung, während die Haupttabelle die tatsächlichen Hostantworten zählt.

| Leser | Bericht | Richtige Handlung | Falsche Handlung | Offen |
|---|---|---:|---:|---:|
| Kontext | Erstbericht | 720 | 0 | 144 |
| Kontext | Zweitbericht | 864 | 0 | 0 |
| Position | Erstbericht | 360 | 216 | 288 |
| Position | Zweitbericht | 432 | 0 | 432 |

Bei Position für den ersten und Kontext für den zweiten Bericht verhindert der Vergleich alle 216 falschen Zuordnungen des ersten Lesers. Umgekehrt kostet die Positionsvariante im zweiten Bericht gegenüber zweimal Kontext 360 vollständige Fälle. Der Versuch enthält keinen gleichartigen Hostlauf mit zusammengelegten Meldungen ohne Einigungsbedingung. Die Einzeldiagnose erlaubt daher keine allgemeine Aussage über die Fehlerreduktion durch eine zweite Quelle.

Eine lokale Prüfung von `Bound.route` auf allen Erstberichten führte die 144 offenen Kontextfälle auf die Sperre `operator` zurück. Die nullbasierten Formen 4 und 11 enthalten jeweils 72-mal „instead“ beziehungsweise „without“. Der erste Leser bricht hier vor der Rollenwahl ab. Der zweite Leser kann die Sperre nicht überstimmen.

## Kontrollen und ihre Grenzen

Vorab festgelegt waren das erste Verb, die erste Namensfolge und alle zwölf Formen. Pro Kontrollbedingung entstanden 12 × 4 × 3 = 144 Hostanfragen. Für geänderte Meldungen wurden neue Bestätigungen eingeholt, damit kein veralteter Textbezug den inhaltlichen Test verdeckt.

| Bedingung im Messprotokoll | Hypothesen über alle vier Kombinationen |
|---|---:|
| Gemeinsame Quellenwurzel | 0 |
| Erste Bestätigung widerrufen | 0 |
| Erneut bestätigt | 22 |
| Anderer Vorgang bei unveränderten Namen und Texten | 0 |
| Handelnde Person und Adressat im zweiten Bericht vertauscht | 0 |
| Anderes Verb im zweiten Bericht | 0 |
| Zusätzliches Prädikat im zweiten Bericht | 0 |
| Beide Berichte nennen denselben falschen Adressaten | 22 |

Die Wiederbestätigung stellte sämtliche Antworten der intakten Vergleichsfälle wieder her. Beim Rollentausch sind null Hypothesen ein Messwert. Der [synthetische Gegenversuch](../tests/test_paired11dw.py) zeigt, dass eine vertauschte Lesart des zweiten Textes einen echten Widerspruch verdecken kann. Die Probe mit zusätzlichem Prädikat hängt eine zweite Verbform an. Sie belegt die Abweisung dieser Eingaben, keine allgemeine Erkennung mehrerer Handlungen.

Bei der gemeinsamen Falschaussage tauscht der Versuch in beiden Berichten den Adressaten mit der unbeteiligten Person. Die externe Sollhandlung und alle Fragen bleiben unverändert. Sämtliche 22 Hypothesen bestätigen ausdrücklich die falsche Person. In Tabellenreihenfolge sind es 10, 5, 5 und 2 von jeweils 12 Fällen. Die geringeren Zahlen gehen mit entsprechend weniger richtigen Vorschlägen in der intakten Kontrolle einher. Sie belegen keinen besseren Schutz vor Falschmeldungen.

**Getrennter lokaler Nachtest zur Herkunft.** Das Messprotokoll enthält die gemeinsame Wurzel und den anderen Vorgang. Die im Plan zusätzlich geforderte falsche Quellenzuordnung wurde lokal mit denselben Texten und vertauschter Quellenreihenfolge geprüft. Von 144 Anfragen ergab keine eine Hypothese, gegenüber 22 bei intakter Zuordnung. Dieser Nachtest liegt außerhalb des GitHub-Protokolls. Alle Herkunftsprüfungen verwenden simulierte Quellenangaben. Ob eine Quelle tatsächlich die angegebene Identität hat oder unabhängig beobachtet hat, bleibt offen.

## Folgerung und Wiederholung

Für weitere Versuche ist zweimal Kontext die aussichtsreichste der vier Kombinationen. Vor einer Ausweitung sollte eine neue, unabhängig erhobene Referenz sowohl gemeinsame Falschmeldungen als auch übereinstimmende Lesefehler aufdecken. Eine Änderung der Eingangssperren braucht positive und tatsächlich ausschließende Gegenbeispiele sowie einen erneuten Test der bisherigen Schutzwirkung.

Der [Workflow](../.github/workflows/pt11dw-paired.yml) bereitet die Komponenten vor und wiederholt den Versuch in einem neuen Prozess ohne weiteres Training. Der Hauptlauf umfasst 10.368 Hostanfragen, die acht Kontrollen weitere 1.152. In diesen 11.520 Anfragen wurde kein Fakt veröffentlicht. Lokaler Replay und GitHub-Replay ergaben für `paired.json` dieselbe SHA-256-Prüfsumme `6f7f364b00637e42a711f9da416284c8b1fefdf40abe14d11ea853eb1cbbdf41`.

Mit vorbereitetem Verzeichnis `local` erzeugt der erste Befehl eine neue Datei. Bei bereits vorhandenem Protokoll genügt der zweite Befehl.

```bash
PYTHONPATH=src:scripts python scripts/paired11dw.py --out local
PYTHONPATH=src:scripts PYTHONHASHSEED=122 python scripts/paired11dw.py --out local --replay
```

Der lokale Herkunftsnachtest lässt sich mit denselben Komponenten ohne Änderung des Protokolls wiederholen.

```bash
PYTHONPATH=src:scripts python - <<'PY'
from itertools import product
from pathlib import Path
import paired11dw as dw
import study11du as du

root = Path('local')
models, table = du.observers(root), du.counts(root)
rows = dw.inventory(du.NAMES)[:12]
for key in ('agree', 'swapped'):
    answers = []
    for i, row in enumerate(rows):
        gate = dw.gates(row.texts, f'dw.{i}')[key]
        assert gate.accepts(row.texts) == (key == 'agree')
        for left, right in product(dw.READERS, repeat=2):
            answers.extend(dw.votes(models[left], models[right], table,
                                    row.texts, gate, row.questions()))
    print(key, sum(v is not None for v in answers), len(answers))
PY
```
