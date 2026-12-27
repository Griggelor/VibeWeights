# PT11DN · Wann zählt eine zweite Aussage als Bestätigung?

[Versuchsplan](PT11DM_PLAN.md) · [Code](https://github.com/Griggelor/VibeWeights/commit/4ef72ebee1ee9bf133966a221b4671d78391b761) · [GitHub-Lauf mit Neustart](https://github.com/Griggelor/VibeWeights/actions/runs/52124020192/job/161175236658) · [Messprotokoll](evidence/pt11/recipient11dm/lineage.json)

**Ergebnis.** Bei offen ausgewiesener gemeinsamer Herkunft oder Widerspruch verhinderte die Regel alle 128 Rollenfehler aus DG2 und alle 112 Fehler bei den Wortzuordnungen aus DH2. Der Empfänger blieb dabei auf dem Stand ohne diese Auskünfte. Zwei übereinstimmende Falschauskünfte mit angeblich unabhängiger Herkunft erzeugten wieder sämtliche Fehler. Damit ist die Verarbeitung deklarierter Herkunft im Labor belegt. Ob zwei Berichte tatsächlich voneinander unabhängig oder wahr sind, bleibt offen.

## Ziel und Methode

Der [Versuch](../scripts/lineage11dn.py) prüft, wann eine Lektion übernommen werden darf und wie sich ihre spätere Korrektur oder Rücknahme auswirkt. Als Soll dienen die gespeicherten Zustände aus [DG2](evidence/pt11/matching11df/curriculum.json) und die Ergebnisse aus [DH2](evidence/pt11/matching11df/invariant.json). Vor dem Vergleich prüft das Skript beide Dateien gegen die [archivierten Prüfsummen](evidence/pt11/matching11df/index.json).

Das [Aussagenprotokoll](../src/vibeweights/corroborate11dn.py) zählt für jede Frage die letzte gültige Revision jeder Quelle. Nur wenn alle aktiven Aussagen übereinstimmen und mindestens zwei davon keine deklarierte Beobachtungswurzel teilen, gibt es eine Antwort. Schon eine Gegenstimme blockiert die Übernahme. Ein Widerruf entfernt die Stimme aus der Entscheidung und sperrt ältere oder gleich alte Revisionen. Andere Fragen bleiben erhalten.

Der Host gibt Lernwelt, Quellen, Herkunft und Frage vor. Im Versuch teilen sich Lehrperson und Abschrift die Wurzel `account`. Der Zeuge erhält die getrennte Wurzel `direct`. Der Gegenversuch lässt ihn denselben Fehler wie die Lehrperson melden. Die Zuordnung der Quellen ist simuliert. Auch zwei ehrlich deklarierte Quellen könnten denselben Fehler machen.

## Rollenrichtung auf 1.024 Fällen

Die beiden gewählten Fragen haben die Indizes 6 und 2. Die zweite Frage wird nach einer richtigen ersten Lektion festgelegt und in allen Varianten beibehalten. Der Host bindet Bericht, Namensliste und bereits bekanntes Verb an die Frage. Geprüft wird allein, welcher Name den Akteur bezeichnet.

**Die Rollen sind im Versuch vorgegeben.** Die Lehrperson erhält die Sollrichtung aus dem Unterrichtsmaterial. Aus demselben Solltripel erzeugt das Skript einen einfachen Satz in der Reihenfolge Akteur, Verb, Adressat. Das eingefrorene Elternmodell liest diesen Satz tatsächlich. Seine Lesart liefert die zweite Stimme. Damit ist eine andere Formulierung geprüft, aber keine zweite, unabhängig gewonnene Beobachtung. Falsche Richtungen entstehen durch gezielte Umkehrung.

| Versuch | Sollzustand aus DG2 | Richtig | Falsch | Enthaltung |
|---|---|---:|---:|---:|
| Elternstand | `base` | 640 | 0 | 384 |
| Falsche erste Lektion ohne Prüfung | `false0` | 640 | 128 | 256 |
| Falsche Lektion und Abschrift | `base` | 640 | 0 | 384 |
| Widerspruch | `base` | 640 | 0 | 384 |
| Beide falsch, als unabhängig deklariert | `false0` | 640 | 128 | 256 |
| Erste Lektion korrigiert | `one` | 768 | 0 | 256 |
| Beide Lektionen bestätigt | `chosen` | 1.024 | 0 | 0 |
| Erste Lektion danach widerrufen | `only1` | 768 | 0 | 256 |
| Erste Lektion erneut bestätigt | `chosen` | 1.024 | 0 | 0 |

Alle neun Ergebnisse stimmen einschließlich der Modellprüfsummen mit dem Soll überein. Das ist besonders beim Widerruf wichtig. Erste und zweite Lektion allein erzielen je 768 Treffer, erzeugen aber verschiedene Modelle. Nach dem Widerruf blieb genau die zweite Lektion wirksam. Die alte Revision 2 wurde nach dem Einlesen des Widerrufs mit Revision 3 abgewiesen. Revision 4 stellte den Zustand mit beiden Lektionen wieder her. Kein zuvor richtiger Altfall ging verloren. Das Elternmodell blieb bytegleich.

## Wortzuordnungen auf 1.024 Fällen

Für dieselben 16 Wortpaare wie in DH2 erzeugt das Skript je zwei Antworten aus der bekannten Sollfunktion. Je nach Variante kehrt es eine oder beide Antworten um. Die 32 Antworten sind das anfängliche Budget. Korrektur und Widerruf sind spätere Schritte mit jeweils 16 weiteren Einträgen.

| Versuch | Sollzustand aus DH2 | Richtig | Falsch | Enthaltung |
|---|---|---:|---:|---:|
| Zwei richtige Aussagen mit getrennten Wurzeln | `native` | 454 | 0 | 570 |
| Falsche Aussage und Abschrift | `empty` | 384 | 0 | 640 |
| Widerspruch | `empty` | 384 | 0 | 640 |
| Beide falsch, als unabhängig deklariert | `both_wrong` | 402 | 112 | 510 |
| Widerspruch korrigiert | `native` | 454 | 0 | 570 |
| Bestätigung nach erneutem Einlesen widerrufen | `empty` | 384 | 0 | 640 |

Alle sechs Ergebnisdatensätze einschließlich ihrer Prüfsummen entsprechen dem Soll. Richtige Bestätigung brachte 70 zusätzliche Treffer ohne Fehler. Bei falscher Bestätigung stieg die Trefferzahl ebenfalls um 18, zugleich entstanden 112 Fehler. Eine höhere Trefferzahl allein wäre deshalb ein irreführendes Freigabekriterium.

## Prüfungen und Wiederholung

Die [fünf Tests](../tests/test_corroborate11dn.py) bestanden lokal. Sie prüfen unter anderem alle 81 Stimmkombinationen bei vier Quellen, überlappende Wurzeln, falsche Herkunftsangaben, getrennte Fragen, fremde Lernwelten, veraltete Revisionen und beschädigte Speicherstände. Drei Quellen können zusammen keine gemeinsame Wurzel haben, obwohl jedes Paar eine teilt. In diesem Fall muss die Entscheidung offenbleiben.

Ab Repositorywurzel in der eingerichteten Projektumgebung ausführen. Der erste Lauf benötigt ein neues Zielverzeichnis. Der zweite Prozess liest die gespeicherten Verläufe und prüft das Ergebnis erneut.

```bash
PYTHONPATH=src python -m unittest discover -s tests -p test_corroborate11dn.py -v
PYTHONPATH=src python scripts/lineage11dn.py --out run11dn
PYTHONPATH=src python scripts/lineage11dn.py --out run11dn --replay
sha256sum run11dn/lineage.json
```

SHA-256 von `lineage.json` im GitHub-Lauf einschließlich Neustart und im abgelegten Messprotokoll

```text
14ec07002072458c3ac3fe091f6375c006e97c122f1e5a6d265057be28fc0156
```

Die Prüfsumme bindet die gespeicherten Daten an einen erwarteten Stand. Der Host muss diesen Stand selbst zuverlässig kennen. Der Versuch belegt weder die Echtheit der Quellen noch die Erkennung eines gemeinsam verursachten Irrtums. Für eine automatische Übernahme in die aktive Population reicht die Evidenz nicht aus.
