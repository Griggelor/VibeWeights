# PT11DB · Zwei eigene Köpfe nutzen denselben Kontextblock

[Plan](PT11DB_PLAN.md) · [Implementierung](../src/vibeweights/reader11db.py) · [Messlauf](https://github.com/Griggelor/VibeWeights/actions/runs/52111521932) · [Messdaten](evidence/pt11/context11cy/shared.json)

**Der bedarfsgesteuerte Einbau funktioniert.** Ein Trunk hält den geprüften CY-Block. Ein ContextExpert wählt für die aktuelle Welt nur angefragte Leser ohne bereits vorhandene Ausgabe. Der Block berechnet Mittelwert und letzte Position einmal je aktivem Aufruf. Jeder Kopf verwendet seine eigene normierte affine Abbildung. Für die Schlussfrage genügen 131.231 Byte, für die Verneinung 65.681 Byte zusätzlich zum gemeinsamen Block. Ein anderer Ursprung oder eine veränderte Datei führt zum Abbruch. Die beiden Leser werden unabhängig geladen und können einzeln weggelassen werden.

Die Environment erhielt pro Aufruf nur den Text und die Anforderungen im Laborbereich. Ausgaben blieben Vorschläge. Der Versuch erteilte keine Freigabe und änderte keine dauerhaft gespeicherten Fakten. Ohne Anforderung oder in einer fremden Welt wurden null Blöcke berechnet. Es gibt keinen weltübergreifenden Cache. Die Bereichszuordnung ist eine logische Trennung im vertrauenswürdigen Host.

| Lauf auf denselben 16 Texten | Blockaufrufe | Positionen | Sekunden | Wiederholung |
|---|---:|---:|---:|---:|
| Beide Köpfe gemeinsam | 16 | 507 | 3,2164 | 3,3116 |
| Zwei getrennte Aufrufe derselben Gewichte | 32 | 1.014 | 6,4476 | 6,6446 |
| Erster Kopf entfernt | 16 | 507 | 3,2057 | 3,3000 |

Alle gemeinsamen und getrennten Vorschläge stimmten überein. Nach Entfernen des ersten Kopfes blieb jede Ausgabe des zweiten auf dieser Probe erhalten. Reihenfolge fest, kleine Stichprobe, CPU-Zeiten ohne Ladekosten. Es wurden weder Energie noch ein ständig eingeschalteter Produktionspfad gemessen.

**Dauerhaftigkeit.** Das Training lief einmal auf 128 Texten. Zwei neue Prozesse luden die Gewichte ohne die Ausgangsdateien und ohne Neuunterricht. Die 192 Einzelaufrufe mit 6.064 Tokenpositionen dauerten 38,626 und 38,668 s. Maximaler RSS jeweils 773.360 KiB. Beide Wiederholungen und die gebündelte Auswertung lieferten dieselben Entscheidungen. Der erste Kopf wiederholte exakt die 52 Treffer von CZ. Der zweite erkannte eine explizite Verneinung der Anfrage in 144 von 192 Fällen korrekt. Die vorgegebene Frageform erlaubt auch direktes Nachlesen. Dieser Befund rechtfertigt keine feste Standardschicht.
