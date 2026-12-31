# PT11KJ · Näher am endgültigen Lernstand entscheiden

[Plan](PT11KJ_PLAN.md) · [Kreuzprüfung](../src/vibeweights/refit11kj.py) · [Messung](../scripts/refit11kj.py) · [Tests](../tests/test_refit11kj.py) · [Archiv](evidence/pt11/utility11jy/kj.json) · [Auswertung](evidence/pt11/utility11jy/report_kj.py) · [Nachrechnung](evidence/pt11/utility11jy/verify_kj.py)

**Das geänderte Auswahlverfahren verbessert den Gesamtnutzen auf den bekannten Aufgaben nicht.** Aus 7.555 Treffern mit KG werden 7.551. Der eigene Kopf liefert 7.554. Bei 15 geänderten Entscheidungen helfen fünf, acht schaden und zwei ändern die Trefferzahl nicht. Dieser Versuch ist eine Entwicklungsdiagnose nach [KI](PT11KI_RESULTS.md). Eine neue Bestätigung erfordert getrennte Aufgaben.

## Welche Annahme der Versuch prüft

In KG wird der Nutzen am Kopf mit zwölf eigenen Beispielen je Klasse geschätzt. Nach dem eigenen Lernen mit insgesamt 18 Beispielen ist ein Teil dieses Vorteils schon durch Eigenleistung erreicht. KJ trainiert zum Vergleich drei Empfänger mit jeweils 16 Beispielen. Jedes der sechs neuen Beispiele geht zweimal in den Unterricht und einmal in die Bewertung eines Kopfes ein, der dieses Beispiel nie gesehen hat. Alle 25 Paare werden pro Teil neu bestimmt. Nach der Wahl erhalten sämtliche Verfahren denselben vollen Unterricht.

Die Prüfung rechnet 48 Fälle mit je drei Faltungen und 25 Kombinationen, insgesamt 3.600 Kombinationen mit je 40 Fällen. Die Zahl der bewerteten Antworten beträgt wie bei KG für dieselben drei Lagen 144.000. Für die Verfahrenswahl müssen jetzt drei verschiedene lokale Köpfe, Schwellen und Zuordnungen anstelle eines Stands bestimmt werden. Der Einsatzkopf bleibt gleich groß. Der frühere Teil im Kontrollversuch umfasst die ursprünglichen ersten drei Lektionen unabhängig von der Position im jeweiligen Zweierblock. Die Kreuzprüfung ist erst nach Ankunft aller sechs Lektionen möglich.

| Passung | Aktive Fälle | KJ | KG | Eigen | Korrekturen / Schäden KJ |
|---|---:|---:|---:|---:|---:|
| Zehn | 3 / 16 | 2.516 | 2.530 | 2.518 | 9 / 11 |
| Zwei | 2 / 16 | 2.516 | 2.507 | 2.518 | 8 / 10 |
| Keine | 1 / 16 | 2.519 | 2.518 | 2.518 | 2 / 1 |

Bei vollständig fremden Quellen verschlechtert sich keine Schule im Saldo. Trotzdem gehen sechs falsch zugeordnete Gewichtszeilen ein und eine vorher richtige Antwort wird falsch. Die Stärke des Schutzkriteriums reicht daher für eine automatische Aufnahme unbekannter Pakete nicht aus. Die Banklage und die einzelne Zeile waren keine KJ-Bedingungen.

## Hauptvergleich und Kontrollen

8 Schulen mit den gleichen 400 Anfragen in drei Lagen, 9.600 Anwendungen. Die letzten beiden Spalten beziehen sich auf KJ minus jeweilige Vergleichszeile. Rest entfernt die zwei besten Schuldifferenzen.

| Verfahren | Treffer | Siege / Niederlagen KJ | Rest |
|---|---:|---:|---:|
| Eigen | 7.554 | 1 / 2 | −4 |
| KG | 7.555 | 2 / 5 | −17 |
| JU Viertel | 7.590 | 2 / 6 | −57 |
| JU Hälfte | 7.523 | 5 / 3 | −6 |
| KD | 7.597 | 2 / 6 | −58 |
| KD, doppelter Preis | 7.579 | 2 / 6 | −31 |
| JX Hälfte | 7.586 | 1 / 7 | −37 |
| KJ ohne Abzug | 7.592 | 2 / 6 | −48 |
| KJ mit gleicher Verfahrensnummer | 7.557 | 0 / 2 | −6 |
| KJ mit halber Beobachtung | 7.557 | 3 / 2 | −13 |
| KJ mit getrennter Beurteilung | 7.554 | 1 / 1 | −4 |
| KJ | 7.551 | – | – |

Bei KJ mit Abzug gehen 80 Zeilen ein, 45 davon stimmen mit der ursprünglichen Klasse überein. 19 Antworten werden richtig und 22 falsch. Die beiden höheren Preise ändern die Gesamttrefferzahlen hier nicht. Bei doppeltem Preis beträgt der Saldo −25, beim vierfachen −69. Ohne Abzug gibt es 119 Korrekturen und 81 Schäden. Die Variante verbessert den einfachen Saldo, erreicht aber weder KD noch die gleiche Stabilität bei fremden Quellen. Der Verzicht auf den Abzug bleibt eine untersuchte Kontrolle. Eine nachträgliche Wahl würde die Prüfgruppe für die Auswahl benutzen.

## Überprüfung

Lokal dauerten der vollständige Lauf 103,840 s und die Wiederholung unter Optimierung 103,276 s. Die unabhängige Prüfung dauerte 47,441 s. [GitHub hat beide Diagnosen reproduziert](https://github.com/Griggelor/VibeWeights/actions/runs/53009810511). Die 89.841 Archivbytes stimmen bei unabhängiger Rechnung, im regulären und im optimierten Lauf überein. Die getrennte Prüfung bestätigt die ursprünglichen KG-Vergleiche, jeden Faltungsstand, beide Einzelentzüge und 30 absichtliche Änderungen als Fehler. Die 192 Einsatzköpfe wurden in getrennten Prozessen geprüft. In den sieben Auswahlspalten des KJ-Archivs bezeichnet der Schlüssel kg die unveränderte Auswahlregel mit den neuen Belegen. Der Vergleichswert KG stammt ausschließlich aus der gebundenen Datei kg.json.

Zehn zusätzliche Tests prüfen insbesondere die drei vollständigen Faltungen und eine Rekonstruktion jeder einzelnen Stimme auf synthetischen Beispielen. Änderungen einer zurückgehaltenen Lektion beeinflussen ihren eigenen Schulkopf und dessen Schwelle nicht. Einzeln können Beiträge nach Entzug gemeinsam nützlicher Partner wirkungslos werden. In einem zweiten Fall entscheidet der verbleibende Empfänger zugunsten einer zuvor ungenutzten Quelle. Die Einstellung kann sich also durch den Entzug selbst ändern.

**Konsequenz.** Eine bessere Annäherung an die spätere Zahl der Beispiele genügt nicht. Die nächste unabhängige Untersuchung sollte vorübergehende Hilfe während des Lernens und den bleibenden Zusatznutzen nach dem eigenen Lernen getrennt beurteilen. Keine weitere Abstimmung der Grenzwerte auf diesen Verfassern.
