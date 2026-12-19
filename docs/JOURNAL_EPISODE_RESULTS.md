# Vom Gespräch zum Journal und zur Regelanwendung

## 1. Was überlebt einen Neustart?

[PR #894](https://github.com/Griggelor/VibeWeights/pull/894) · [Versuchsplan](JOURNAL_READOUT_01.md) · [Originale](https://github.com/Griggelor/VibeWeights/actions/runs/50525877983)

Die strukturierte Prüfung der echten Application über vier Prozesse erreicht 11/11. Dazu gehören die unbestätigte Hypothese, Wiederöffnung, ein gleichnamiges Objekt in einer zweiten Welt, fehlende Eigenschaften und Welten, Korrektur, Widerruf und unveränderte Nebeninformation. Der Widerruf entzieht den aktuellen Zugriff. Historische Datensätze bleiben vorhanden.

| Frage | Mit aktivem Wert vorher | Mit aktivem Wert nachher | Ohne Wert, beide Zeitpunkte |
|---|---|---|---|
| Fortbewegung blau | Boat | Bicycle | Unknown |
| Fortbewegung rot | Train | Unknown | Unknown |
| Getränk blau | tea | tea | Unknown |
| Fortbewegung grün | Unknown | Unknown | Unknown |

Alle 16 Antworten sind gemäß Bedingung korrekt. Das sind acht Zeilen ohne und acht mit Abruf. Großschreibung wird wie vereinbart ignoriert. Es gibt acht verschiedene Prompts. Der Host setzt im Abrufarm den aktiven Wert in einen Satz ein. Die Antwort wechselt verlässlich mit der sichtbaren Information. Die Antwort ohne Wert zeigt keine selbstständige Erinnerung durch Phi. Der Journaltest mit strukturierten Eingaben und das erneute Laden des eingefrorenen Parents sind unterschiedliche Kontrollen.

## 2. Zusammenhängendes deutsches Gespräch

[PR #895](https://github.com/Griggelor/VibeWeights/pull/895) · [Bedienung](DIALOG_EPISODE_03.md) · [Vorabprotokoll](EPISODE_03_NATIVE.md) · [Originale](https://github.com/Griggelor/VibeWeights/actions/runs/50526009473)

Sechs neue deutsche Aussagen, sechs exakte Tripel und elf bestandene Prüfungen. Fino ist im Norden zunächst orange und steht in Kiel, Lira ist rosa. Nach Ablenkung fragt der Chat bei „Welche Farbe hat sie?“ nach dem Namen. Auf „Fino“ folgt orange. Der Test lehnt gelb ab und bestätigt blau. Im Süden ist Fino anfangs unbekannt und wird danach als rot bestätigt. Ein neuer Prozess ohne Lehrer erhält beim verkürzten ersten Bezug eine Rückfrage. Er liefert für Fino im Norden blau und Kiel, für Lira rosa, für Fino im Süden rot und keinen Standort.

Die Bestätigungen sind simulierte Entscheidungen anhand der Testvorgaben. Der Ablauf trennt freie Aussagen mit Phi, kontrollierte Nachfragen und die Speicherung im Journal. Die lokale HTTP-Verbindung wurde durch direkte Modellinferenz ersetzt. Im gesonderten Integrationstest wird eine verspätete Bestätigung nach konkurrierender Änderung verweigert. Freie Pronomenauflösung, spontane Lernerfolge und eine produktive Freigabe bleiben offen.

## 3. Neue Objekte mit gegensätzlichen Regeln

[PR #896](https://github.com/Griggelor/VibeWeights/pull/896) · [Vorabprotokoll](SCOPE_READOUT_02.md) · [Originale](https://github.com/Griggelor/VibeWeights/actions/runs/50526186066)

| Familie | Ohne Regeln | Beide Regeln | Passende Welt | Kontrollen pro Arm |
|---|---:|---:|---:|---:|
| Abzeichen | 0/4 | 4/4 | 4/4 | 4/5 |
| Pakete | 0/4 | 3/4 | 4/4 | 4/5 |

Vier gerichtete Gewinne je Familie gegenüber dem blinden Zustand. Der blinde Arm enthält explizit die Anweisung zur Enthaltung bei fehlenden Regeln. Seine acht Unknown-Antworten sind daher im Sinne dieser Anweisung angemessen. Sie zählen nicht als richtige Anwendung der verdeckten Regel. Beim Paket Timo in slate liefert Phi mit beiden Regeln West, mit der passenden Regel East. Für die Abzeichen besteht kein zusätzlicher Gewinn durch Filterung.

Das Journal liefert die abstrakte Zuordnung, keine Antwort für einen genannten Gegenstand. Der Host kennt die Welt und die Relation. Damit ist eine bedingte Anwendung auf neue Objekte sichtbar. Bei der Auswahl der Information leistet der Host einen Teil der Arbeit. Pro Familie entstehen 27 Wertungszeilen aus 22 Modellaufrufen. Kontrollfragen werden innerhalb einer Familie bei identischem Prompt wiederverwendet.

Die drei Enthaltungskontrollen und Paris stimmen in allen Bedingungen. Die arithmetische Kontrollfrage erzeugt in beiden Familien Five anstelle von 5. Sie ist je Familie eine einzige Generierung, deren Ergebnis alle drei Arme verwenden. Die 5/5-Hürde bleibt verfehlt. Keine Rückwirkung einer späteren Formatanalyse auf das Ergebnis und kein Gewichtsversuch auf diesen Fällen.
