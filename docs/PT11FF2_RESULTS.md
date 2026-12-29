# PT11FF2 · Welche Planung lohnt sich bei welchem Fehlerpreis?

[Vorabplan](PT11FF2_PLAN.md) · [Erster Vergleich](PT11FF_RESULTS.md) · [Lernverfahren](../src/vibeweights/strategy11ff2.py) · [Versuch](../scripts/strategy11ff2.py) · [Tests](../tests/test_strategy11ff2.py) · [768 Einzelvergleiche](evidence/pt11/allocation11ff/strategy11ff2.json)

**Die gelernte Auswahl verfehlt das Primärziel.** Sie erreicht den höchsten Mittelwert bei üblicher Nachfrage. Gegen die gemeinsame Wahl gewinnt sie nur 20 Starts, sechs bleiben gleich und 22 gehen verloren. Gegen das feste Teilbudget sind es 34, vier und zehn. Der gemeinsame Plan allein bestätigt seinen knappen Mittelwertvorsprung unter gleicher Obergrenze. Bei exakt gleichen Ausgaben fällt er hinter das Teilbudget zurück. Keine der neuen Methoden wird zum Standard.

## Was der neue Kopf aus der ersten Messung übernimmt

Die 256 FF-Vergleiche der Starts 288 bis 303 sind nun Entwicklungsdaten. Pro Fall liegen die späteren richtigen und falschen Anwendungen nach beiden Plänen auf getrennten Arbeitskopien vor. Zwei lineare Schätzungen mit Einheitsregularisierung lernen die beiden Differenzen. Der Kopf sieht 15 Merkmale der Angebote und Entscheidungen. Dazu zählen bisherige Urteile, mutmaßlicher Bedarf und die Unterschiede der Pläne bei den Käufen. Er erhält keine Kennung von Aufgabe, Start, Lehrer oder Profil. Für den angegebenen Fehlerpreis zieht er den geschätzten Fehlerschaden vom geschätzten Treffergewinn ab. Bei positivem Saldo empfiehlt er die gemeinsame Wahl, sonst das Teilbudget. Die beiden Grundpläne selbst bleiben unverändert.

Der Aufbau der beiden bisherigen Köpfe kostet 574 und 576 Einheiten. Die zwei FF-Arme kosteten zusätzlich 1.535 und 1.493 Einheiten. Zusammen 4.178 simulierte Einheiten, davon 3.028 bereits im ersten Vergleich ausgegeben. Wer nur den gewählten Weg ausführt, erhält diese gepaarten Zielwerte im Alltag nicht. Eine aktive Anpassung nach jedem Kauf steht noch aus.

Die Versuchsleitung friert die Schätzungen vor den Starts 320 bis 367 ein. Je Start gibt es vier Lehrverläufe und vier Rückmeldungsprofile mit je 640 späteren Anwendungen. Alle Kaufentscheidungen eines Falls fallen vor seiner ersten Lehrantwort. Vier getrennte Kopien liefern die Vergleichswerte. Für die gelernte Auswahl wird anschließend nur das Ergebnis des vorab bestimmten Wegs gezählt. Der Wechsel der Nachfrage wird der Auswahl nicht mitgeteilt. Es gibt keine nachträgliche Auswahl anhand der Prüfung.

## Ergebnisse auf 48 neuen Starts

Nettopunkte je 640 Anwendungen, richtig minus Fehlerpreis mal falsch. Der letzte Wert je Zeile ist eine unerreichbare Vergleichsgröße mit Kenntnis beider späterer Ergebnisse pro Fall. Gezählt wird dort nur der bessere von gemeinsamem Plan und Teilbudget.

| Nachfrage | Fehlerpreis | FE | Teilbudget | Gemeinsam | Gemeinsam mit Ausgabenlimit des Teilbudgets | Gelernt | Nachträglich bestmöglich |
|---|---:|---:|---:|---:|---:|---:|---:|
| Üblich | 2 | 231,535 | 230,318 | 232,454 | 232,418 | 232,461 | 234,857 |
| Üblich | 4 | 210,775 | 214,518 | 214,564 | 214,449 | 215,887 | 219,522 |
| Üblich | 8 | 169,254 | 182,919 | 178,783 | 178,512 | 183,667 | 189,142 |
| Wechsel | 2 | 159,160 | 159,882 | 160,389 | 160,082 | 160,266 | 163,664 |
| Wechsel | 4 | 139,230 | 144,730 | 142,944 | 142,270 | 144,044 | 149,559 |
| Wechsel | 8 | 99,371 | 114,428 | 108,053 | 106,645 | 114,238 | 121,552 |

Bei Preisen von zwei, vier und acht wählt der neue Kopf den gemeinsamen Plan in 561, 495 und 404 Fällen. In 351 von 768 Fällen wechselt er abhängig vom Preis mindestens einmal den Plan. Bei wechselnder Nachfrage erzielt er bei keinem der drei Preise den höchsten Wert.

| Plan, Fehlerpreis 4 | Bezahlt | Eigene Prüfungen | Kontakte ohne Antwort | Üblich richtig | Üblich falsch | Wechsel richtig | Wechsel falsch |
|---|---:|---:|---:|---:|---:|---:|---:|
| FE | 4.608 | 558 | 455 | 193.763 | 7.972 | 137.541 | 7.653 |
| Teilbudget | 4.434 | 1.536 | 573 | 189.018 | 6.067 | 134.425 | 5.818 |
| Gemeinsam | 4.608 | 1.054 | 515 | 192.265 | 6.870 | 136.577 | 6.699 |
| Gemeinsam mit Ausgabenlimit | 4.434 | 885 | 499 | 192.297 | 6.900 | 136.623 | 6.840 |
| Gelernt | 4.478 | 1.144 | 535 | 190.821 | 6.255 | 135.842 | 6.304 |

Die restlichen Anwendungen von jeweils 491.520 bleiben offen. Die gelernte Wahl spart gegenüber gemeinsamer Wahl 130 Einheiten und kostet 44 mehr als das Teilbudget. Die vier tatsächlich ausgeführten Kontrollarme kosteten zusammen 18.084 Einheiten. Die letzte Tabellenzeile ist eine Auswertung dieser Käufe.

**Gegenprobe mit identischen Ausgaben.** In den 700 Fällen mit ohnehin gleicher Rechnung verliert die gemeinsame Wahl gegenüber dem Teilbudget 113 Nettopunkte. Die übrigen 68 Fälle bringen 148 Punkte zusätzlich bei 408 statt 234 Einheiten. Der Gesamtgewinn von 35 Punkten schrumpft bei identischer Rechnung in jedem Fall auf einen Verlust von 53. Die gemeinsame Wahl mit Kostenlimit gewinnt trotzdem 30 der 48 Starts und verliert 18. Anzahl und Größe der Effekte müssen getrennt betrachtet werden.

## Wie stark tragen einzelne Starts zum Ergebnis bei?

Je Vergleich fallen rechnerisch die beiden Starts mit der größten positiven Differenz weg. Die letzte Spalte mittelt über die verbleibenden 736 Fälle bei regulärer Nachfrage und Preis vier. Das ist eine Empfindlichkeitsprüfung. Die vollständige Stichprobe entscheidet über das Primärziel.

| Gegenüberstellung | Gewonnen / gleich / verloren | Netto gesamt | Entfernte Starts | Mittlere Differenz danach |
|---|---:|---:|---|---:|
| Gemeinsam gegen FE | 24 / 3 / 21 | +2.910 | 346, 354 | +2,489 |
| Gemeinsam gegen Teilbudget | 32 / 0 / 16 | +35 | 329, 360 | −0,590 |
| Mit Ausgabenlimit gegen Teilbudget | 30 / 0 / 18 | −53 | 353, 360 | −0,683 |
| Gelernt gegen gemeinsam | 20 / 6 / 22 | +1.016 | 340, 357 | +0,064 |
| Gelernt gegen Teilbudget | 34 / 4 / 10 | +1.051 | 351, 366 | +1,022 |

## Gegenprüfung und Nachbau

Der erste Abgleich prüfte den festen FF-Bericht, die Historie und den Preis. Bei einer späteren Änderung des Planers könnten andere Fragen gleich teuer sein. Die unabhängige Gegenrechnung reproduzierte alle 512 damaligen Modell- und Entscheidungsbelege, beide Gewichtsvektoren und alle 2.304 neuen Entscheidungen. Seit [fb10db82](https://github.com/Griggelor/VibeWeights/commit/fb10db82) prüft der Versuch zusätzlich die konkreten Eingaben, beide Pläne und die Merkmale der 256 Entwicklungsfälle. Ein Test vertauscht gleich teure Fragen.

Zwei Vollmessungen dauerten 71,886 und 70,383 Sekunden. Mit der zusätzlichen Bindung dauerte eine weitere 69,648 Sekunden. Alle drei Ausgaben einschließlich Zeilenumbruch ergaben SHA-256 `c8688173ba5f975666f1ab452158f54a5d85b4fe4248dc90793573788c397d81`. Die erweiterte Schnittstelle zur gemeinsamen Prüfung reproduziert weiterhin die ursprüngliche FF-Datei. [Umgebung und Wiederholung](COURSE11FF.md).

Nächster Versuch ist Lernen allein aus den Folgen des ausgeführten Plans. Die Referenzen sind das feste Teilbudget und eine exakt kostengleiche gemeinsame Wahl. Zukünftige Nachfrage, ungekaufte Alternativen und echte Lösungen bleiben für die Entscheidung unsichtbar.
