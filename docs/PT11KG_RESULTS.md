# PT11KG · Was zwei Geber zusammen bewirken

[Vorabplan fc306d99](https://github.com/Griggelor/VibeWeights/commit/fc306d99616fd2f49f43fb14a0d5cb8ec1cd6222) · [Kriterien](PT11KG_PLAN.md) · [Entscheidung](../src/vibeweights/pair11kg.py) · [Versuch](../scripts/pair11kg.py) · [Tests](../tests/test_pair11kg.py) · [Archiv](evidence/pt11/utility11jy/kg.json) · [Bericht](evidence/pt11/utility11jy/report_kg.py) · [Gegenrechnung](evidence/pt11/utility11jy/verify_kg.py)

**Schutzziel auf den beiden vollständig fremden Lagen erreicht, Hauptziel verfehlt.** Auf der letzten unbenutzten [JZ-Gruppe 9](PT11JZ_RESULTS.md) wählt der Empfänger bei zehn passenden Zeilen in neun von 16 Fällen mindestens einen Geber. Mit zwei passenden tut er das noch dreimal. Bei ausschließlich fremden Quellen lässt er in jeder Schule den Eigenkopf stehen. Auch die einzelne passende Zeile ohne fremde Konkurrenz wird komplett verworfen. Sicherheit durch Verzicht kostet hier Gelegenheiten zum Lernen.

## Gemeinsame Wirkung vor der neuen Lehre

Der frühe Kopf mit zwölf eigenen Beispielen je Klasse rechnet 25 Kombinationen zweier Quellen durch. Jede Quelle kann entfallen, mit fester Viertel- oder halber Stärke eingehen oder ihre Anteile durch KD bei doppeltem oder einfachem Schadenpreis bestimmen lassen. Alle 25 bekommen dieselben 120 nachgereichten Antworten zur Beurteilung vor dem Neulernen. Das sind 3.000 Anwendungen pro Fall. Die lokale Wahl zieht vom Saldo die aufgerundete Wurzel der veränderten Antworten ab. Dieser Abschlag ist eine Heuristik. Für den gewählten Weg werden Gewichte und Zuordnungen anschließend aus sämtlichen 18 Beispielen je Klasse neu berechnet.

| Passung je Quelle | Aktive Fälle von 16 | Davon beide | Treffer von 3.200 | Korrigiert | Verloren | Saldo |
|---|---:|---:|---:|---:|---:|---:|
| Alle 20 | 14 | 11 | 2.583 | 128 | 63 | +65 |
| Zehn | 9 | 7 | 2.530 | 49 | 37 | +12 |
| Zwei | 3 | 2 | 2.507 | 10 | 21 | −11 |
| Eine unter 20 | 1 | 1 | 2.511 | 1 | 8 | −7 |
| Eine allein | 0 | 0 | 2.518 | 0 | 0 | 0 |
| Fremde Heimanliegen | 0 | 0 | 2.518 | 0 | 0 | 0 |
| Fremde Bankanliegen | 0 | 0 | 2.518 | 0 | 0 | 0 |

## Hauptvergleich nach der Revision

Über die drei gleich gewichteten Lagen mit zehn, zwei und null passenden Beiträgen sind es 9.600 Anwendungen von 400 Fragen. Der Rest vergleicht KG mit der jeweiligen Zeile nach Weglassen der zwei besten Schuldifferenzen.

| Weg | Treffer | Repariert | Verloren | Siege / Niederlagen KG | Rest |
|---|---:|---:|---:|---:|---:|
| Eigener Kopf | 7.554 | 0 | 0 | 3 / 3 | −13 |
| Viertel | 7.590 | 179 | 143 | 2 / 6 | −46 |
| Hälfte | 7.523 | 247 | 278 | 5 / 3 | −6 |
| KD | 7.597 | 208 | 165 | 2 / 6 | −60 |
| KD, doppelter Preis | 7.579 | 90 | 65 | 3 / 5 | −37 |
| JX Hälfte | 7.586 | 214 | 182 | 1 / 6 | −39 |
| Geber einzeln beurteilt | 7.560 | 32 | 26 | 3 / 2 | −11 |
| Nur erste Hälfte der Rückmeldungen | 7.563 | 32 | 23 | 4 / 2 | −14 |
| Ohne Abzug | 7.558 | 144 | 140 | 4 / 4 | −20 |
| Identisches Verfahren für beide | 7.575 | 61 | 40 | 1 / 4 | −21 |
| KG | 7.555 | 59 | 58 | – | – |
| Wahre Zuordnung, Hälfte | 7.624 | 158 | 88 | 0 / 8 | −63 |

Von 96 Entscheidungen je Einzelquelle entfallen 75 auf Verzicht, zehn auf ein Viertel, acht auf die Hälfte, zwei auf KD mit doppeltem und eine auf KD mit einfachem Preis. Übernommen werden 234 Zeilen, davon 156 richtig bei 384 möglichen. Von zwölf aktiven Kombinationen bringen fünf zusätzliche Treffer, fünf verlieren und zwei ergeben Gleichstand. Die restlichen 36 verzichten. Bei doppeltem Preis erzielt die neu gewählte Regel 44 Korrekturen und 45 Schäden, Saldo −46. Beim Vierfachen sind es 24 und 33, Saldo −108. Nach Entzug von A sind 7.550 Antworten richtig, nach Entzug von B 7.564. Für die verbleibende Quelle wird vollständig neu entschieden. Die Wiederherstellung ohne beide ist exakt.

## Was die Tests zeigen

21 synthetische Tests prüfen unter anderem Fälle mit gemeinsamer Verbesserung trotz Verzicht bei separater Wahl, extreme ganzzahlige Abzüge, veränderte Belege, ungültige Verfahrensnummern, Reihenfolgen und den Aufbau ohne eine oder beide Quellen. Ein in einem gespeicherten Python-Objekt nachträglich veränderter Index −1 konnte zunächst die letzte Alternative wählen. Die Entscheidung prüft beim Abruf die gespeicherten Belege und Verfahrensnummern, die Tabellen der Gewichte sind schreibgeschützt. Das schützt vor versehentlichen Änderungen, belegt keine Herkunft einer fremden Datei.

Unabhängige Nachrechnung über 112 Fälle, 2.800 Kombinationen und 336.000 Anwendungen auf nachgereichten Lektionen. Bei allen 448 abgetrennt eingesetzten Köpfen wurde die Ausführung ohne Lernmodule geprüft. Regulär und optimiert mit anderem Hashstart stimmen 229.472 Archivbytes überein. Lokale Läufe 157,208 und 199,437 s bei wechselnder Last. Die unabhängige Archivprüfung dauerte 139,944 s. 18 Änderungen von Auswahl, Zählwerten, Reihenfolge und Entzug wurden erkannt. 1.000 Auswahlen in zusätzlichen Zufallstabellen stimmen. [Linux-Nachbau und Windows-Paket](https://github.com/Griggelor/VibeWeights/actions/runs/53008635310).

[KH](PT11KH_RESULTS.md) macht den Versuch lokal bedienbar. [KI](PT11KI_RESULTS.md) trennt den Einfluss eigener Fortschritte vom Effekt geänderter Geberbeiträge. [KJ](PT11KJ_PLAN.md) prüft eine der möglichen Erklärungen auf denselben Anfragen.
