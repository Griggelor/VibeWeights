# PT11DH bis DH3 · Nachfragen, begründete Enthaltung und Widerruf

[Festlegung DH](PT11DF_PLAN.md) · [Festlegung DH2](PT11DH2_PLAN.md) · [Nachbau](COURSE11DF.md) · [Daten und Prüfsummen](evidence/pt11/matching11df/index.json)

## DH · Kann ein korrektes Urteil der Quelle schaden?

[Auswahl](../src/vibeweights/questions11dh.py) · [Gespeicherte Auskünfte](../src/vibeweights/feedback11dh.py) · [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52114763253) · [Daten](evidence/pt11/matching11df/questions.json)

Ja. Aus 128 ungeklärten Wortpaaren wählt jedes aktive Verfahren 16 aus. Erst danach erhält es pro Paar zwei simulierte Stimmen. Das DF-Modell verteilt seine Gewichte nach der Auskunft neu auf die verbliebenen Bedeutungen. Damit kann eine falsche Alternative über die Schwelle 0,8 steigen, obwohl eine andere Alternative korrekt entfällt. Kosten sind vier je falschem Ja/Nein und eins je ausgelassenem zwingenden Schluss. Die entgegengesetzte Antwort kann beide Kosten auslösen.

| Auswahl auf 1.024 Präsentationen | Richtig | Unbegründet | Verpasst | Kosten |
|---|---:|---:|---:|---:|
| DF ohne Rückfrage | 520 | 40 | 356 | 516 |
| Erwartete Wirkung auf Schlüsse | 626 | 62 | 272 | 520 |
| Lokaler Fehlerpreis | 626 | 62 | 272 | 520 |
| Kleine Entscheidungsdistanz | 624 | 82 | 280 | 608 |
| Zufall, Mittel aus 64 Läufen | 568,44 | 45,97 | 315,97 | 499,84 |
| Immer enthalten | 0 | 0 | 480 | 480 |
| Zwei übereinstimmende Falschauskünfte je gewähltem Paar | 520 | 132 | 352 | 880 |

Die Auswahl nach Folgewirkung verfehlt das Kriterium. Gleiche aggregierte Kosten wie bei lokaler Auswahl bedeuten keine identischen Antworten. Die Zufallskosten reichen von 326 bis 586. Der Mittelwert liefert keine Aussage über eine unbekannte Aufgabenverteilung.

## DH2 · Bedeutung für die Auswahl, Gewissheit für die Ausgabe

[Planer](../src/vibeweights/plan11dh.py) · [Entscheider](../src/vibeweights/certain11dh.py) · [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52115471604) · [Daten](evidence/pt11/matching11df/invariant.json)

Für jede Beobachtung kann eine der beiden Regeln oder keine zutreffen. Gleichlautende Wörter sind innerhalb eines Falls gleich belegt. Pro Belegung werden die aktivierten Regeln über die bisherige Klassentabelle ausgewertet. Nur bei genau einer Klasse über sämtliche verbleibenden Deutungen entsteht eine Hypothese. Fehlende und widersprüchliche Lehrzeilen, unmögliche Belegungen und mehrere mögliche Ergebnisse führen zur Enthaltung. Eine fachlich gelernte Antwort „Widerspruch“ ist davon verschieden. Der Zustand lässt sich über vier mögliche Aktivierungsmuster führen.

Im Planer zählt zuerst die erwartete Zahl bestimmter Ja/Nein-Antworten, dann die aller bestimmten Antworten. Für jede getrennte Regelgruppe untersucht er Kombinationen von höchstens acht Paaren, verbindet die Gruppen per dynamischer Programmierung und rundet nur beim Vergleichen auf zehn Dezimalstellen. Keine neuen Auskünfte während der Wahl. Die folgenden Werte verwenden denselben Entscheider, dasselbe Budget und identische simulierte Wahrheiten.

| Auswahl | Richtig insgesamt | Davon Ja/Nein | Enthalten |
|---|---:|---:|---:|
| Ohne Auskünfte | 384 | 96 | 640 |
| R2, gemeinsame Planung | 454 | 160 | 570 |
| Verschobene R2-Vektoren | 436 | 142 | 588 |
| Gleichverteilung | 416 | 128 | 608 |
| Zeichenfolgen | 508 | 196 | 516 |
| Fragen aus DH, Folgewirkung | 458 | 170 | 566 |
| Fragen aus DH, lokaler Fehlerpreis | 456 | 168 | 568 |
| Fragen aus DH, Distanz | 444 | 156 | 580 |

Alle acht Zeilen bleiben bei korrekten Auskünften fehlerfrei und enthalten sich bei allen 16 Doppeldeutigkeitsproben. Die R2-Wahl übertrifft den Verzicht, die Zeichenfolgen erreichen mehr. R2 hat hier keinen belegten Vorrang. Mit absichtlich übereinstimmenden falschen Angaben der beiden Gruppen entstehen 112 Fehler, davon 94 falsche Ja/Nein-Antworten. Die Schutzwirkung setzt zutreffende Auskünfte und vollständige Modellierung der möglichen Lesarten voraus. Die Quellen sind im Experiment vorgegeben. Ein Gruppenname belegt keine tatsächliche Unabhängigkeit.

## DH3 · Der gesamte Weg durch VibeWeights

[EventExpert](../src/vibeweights/event11dh.py) · [Testlauf](https://github.com/Griggelor/VibeWeights/actions/runs/52116086988) · [Daten](evidence/pt11/matching11df/event.json)

1. Der Host installiert den eingefrorenen [DG2-Leser](PT11DG_RESULTS.md), die aus 128 CZ-Beispielen gelernte Klassentabelle und einen an die Lernwelt gebundenen Auskunftsstand. R2 hat hier die **Auswahl der Fragen** beeinflusst. Das Ausführen der gespeicherten Hypothesen benötigt keine weiteren R2-Berechnungen.
2. Der Host liefert zwei strukturierte Regeln, das Fragevorzeichen und ein bis drei positive, kontrolliert formulierte Beobachtungen. Die beiden Namen kommen aus den Regeln. Der Leser ermittelt Verb und Rollen, der Entscheider prüft die möglichen Belegungen. Eine unlesbare Beobachtung blockiert den ganzen Auftrag.
3. Ohne Validator bleiben die Eingaben die einzigen Fakten. Die echte Environment beendet sich mit STAGNATION ohne Ergebniswert. Jede der acht DG2-Formulierungen ergibt dieselbe geordnete Folge von 454 richtigen Hypothesen und 570 Enthaltungen, darunter 160 Ja/Nein-Hypothesen. Keine der 128 mehrdeutigen Präsentationen führt zu einem Vorschlag. Aktivierungsprobe aus einer fremden Welt und sechs unzulässige Sprachbeispiele bleiben ohne Vorschlag. Die Wortliste zum Erkennen von Verneinung und Bedingungen ist unvollständig. Sie schützt keine freie Texteingabe.
4. Je eine Auskunft von Quelle a zu einem der 16 Paare entfernen und alle 1.024 Fälle der ersten Form neu ausführen. Zwölf Einzelentzüge verringern die Abdeckung. Bei *quotes/cites* entfallen 22 Antworten, darunter 16 Ja/Nein. Keine neue oder umgedrehte Antwort. Jede Wiedereinfügung stellt Paket und Entscheidungen exakt wieder her. Fehlt bei jedem Paar die zweite nötige Bestätigung, bleiben die ursprünglichen 384 Vorschläge, darunter 96 Ja/Nein. Die wirksamen Änderungen sind nicht additiv.

Die Tests vergleichen 2.916 Konstellationen partieller Antworten mit expliziter Aufzählung aller 27 Wortbelegungen sowie die Budgetwahl kleiner Beispiele mit vollständiger Teilmengenprüfung. Derselbe Ursprung, Dissens und Auskunftsentzug führen in den vorgesehenen Kontrollen zu den ursprünglichen Entscheidungen. Die Auskunftsstände sind unveränderliche Kopien mit externer Prüfsumme. Quellenbeglaubigung, automatische Unabhängigkeitsprüfung und dauerhafte Konfliktzusammenführung bleiben offen. Die Laborläufe verändern keinen persönlichen Weltbildkern.
