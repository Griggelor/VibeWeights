# PT11DG und DG2 · Wer handelt und welchen Unterricht wählt der Leser?

[Festlegung DG](PT11DF_PLAN.md) · [DG2](PT11DG2_PLAN.md) · [Rollenleser](../src/vibeweights/roles11dg.py) · [Unterrichtswahl](../src/vibeweights/curriculum11dg.py) · [Nachbau](COURSE11DF.md)

## Rollen und Verb getrennt messen

[DG-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52114477869) · [Rohdaten](evidence/pt11/matching11df/roles.json)

Der 106 Byte große Elternkopf speichert, welcher der zwei erwähnten Namen das Subjekt ist, abhängig davon, wie viele Namen vor dem Verb stehen. Dazu kommen beobachtete Endungen und Begleitwörter. 96 beschriftete Sätze aus sechs Formen und acht Verben sind der Unterricht. Auf sechs weiteren Formen mit 64 anderen Verben und beiden Richtungen gibt es 768 Lesarten. Die beiden Namen sind vorgegeben.

| Verfahren | Richtig | Falsch | Enthalten |
|---|---:|---:|---:|
| Erster Name handelt | 384 | 384 | 0 |
| Nächster Name vor bekanntem Verb | 640 | 0 | 128 |
| Gelernt, Verb bekannt | 640 | 0 | 128 |
| Gelernt, Verb selbst gefunden | 256 | 0 | 512 |

Die Reihenfolge der angebotenen Namen ändert die Antworten nicht. Die Schwelle für Rollen ist erfüllt, mit Gleichstand zur einfachen Regel. Die fehlende Schablone hat das Verb vor beiden Namen. Ohne Verbvorgabe stören zusätzlich Wörter auf s. Ein fehlendes Ereignis führt zur Enthaltung des ganzen Auftrags. Auf 6.144 Varianten von DF entstehen bei perfekten Rollen 3.120 richtige Antworten mit 240 falschen Ja/Nein-Aussagen, bei gelerntem Subjekt 2.600 mit 200 und mit eigener Verbsuche 1.040 mit 80. Die niedrigeren Fehlerzahlen gehen mit vielen ausgelassenen Antworten einher.

## Zwei Nachfragen aus acht Angeboten

[DG2-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52115148740) · [Satzmaterial](../scripts/transfer11dg.py) · [Rohdaten](evidence/pt11/matching11df/curriculum.json)

VibeWeights simuliert je Angebot die noch möglichen Beschriftungen. Der erwartete Zuwachs an lesbaren Angeboten bestimmt die Wahl. Ein Kind, das geschützte Lehrfälle oder bisherige Lesarten beschädigt, kommt dafür nicht infrage. Nur die beiden gewählten Antworten der simulierten Quelle gehen in den Unterricht ein. Der Kopf wählte in dieser Reihenfolge die nullbasierten Indizes 6 und 2, auch bei umgekehrter Präsentation. Damit lernte er die fehlende Position und das Begleitwort *as*.

| Unterricht | Vollständig richtige Ereignisse von 1.024 | Fehler | Richtige alte Lesarten von 768 |
|---|---:|---:|---:|
| Elternstand | 640 | 0 | 256 |
| Nur erste Auswahl | 768 | 0 | 384 |
| Nur zweite Auswahl | 896 | 0 | 256 |
| Beide Auswahlen | 1.024 | 0 | 384 |
| Alle acht Angebote | 1.024 | 0 | 384 |
| Falsche erste Antwort allein | 640 | 128 | 384 |

Acht getrennt formulierte Prüfvorlagen mit 64 Verben und zwei Richtungen. Der exakte Mittelwert über alle 28 Zweierauswahlen beträgt 777,14. Vier Paare erreichen den gewählten Stand. Alle zuvor richtigen Lesarten bleiben erhalten. Die erste falsche Antwort füllt eine ungeschützte Lücke. Die zweite falsche Antwort scheitert am Erhaltungstest. Einzelne Lehreinträge entfallen durch Neubau vom unveränderten Elternstand. Ein dauerhaftes verteiltes Änderungsprotokoll gibt es nicht.

**Grenze der Wirkung.** Über acht Varianten der 1.024 DF-Aufgaben steigen die richtigen Schlussergebnisse von 2.600 auf 4.160. Der neue Leser erzeugt 2.464 falsche Antworten und 1.568 Enthaltungen. Die unbegründeten Ja/Nein-Aussagen steigen von 200 auf 320. Vollständig erkannte Rollen beheben den Fehler der Bedeutungszuordnung nicht. [DH3](PT11DH_RESULTS.md) behandelt die Ausgabe als Hypothese. [DJ bis DL](PT11DJ_RESULTS.md) prüfen konkurrierende Verben und Nomen.
