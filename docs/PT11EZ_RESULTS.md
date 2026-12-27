# PT11EZ · Was bleibt von einem Fehler beim nächsten Einsatz?

[Versuchsplan](PT11EZ_PLAN.md) · [Wiederaufnahme](../src/vibeweights/revisit11ez.py) · [Versuch](../scripts/revisit11ez.py) · [Tests](../tests/test_revisit11ez.py) · [Ergebnisse](evidence/pt11/selection11ev/revisit11ez.json)

**Befund.** In diesem Versuch hilft vor allem, eine belegte Falschantwort bei späteren Anfragen zurückzuhalten. Die gezielte Zweitfrage erzielte bei sechs zusätzlichen Kosteneinheiten nur 0,109375 Punkte mehr als Zufall. Eine zu frühe oder dauerhaft fehlerhafte Beurteilung kann zuvor richtiges Wissen verdrängen. Keine allgemeine Freigabe.

## Aufbau und Eingriff

Aus [EV3](PT11EV_RESULTS.md) kommen 64 unveränderte Lernverläufe der Variante mit gemeinsam geschätztem Qualitätswechsel. Der Versuch liest aus dem vorab gebundenen Bericht nur Start, Modellkennung, Bewertungskennung und Kennung des Unterrichtsverlaufs in den Vergleich ein. Er rekonstruiert alle Käufe und Urteile vor der neuerlichen Prüfung. Beim Wiederöffnen wird der Übergang vom jeweiligen Vorgänger zum Nachfolger einschließlich der ursprünglichen Quelle geprüft. Die Versuchsleitung gibt einen einheitlichen Zweitpreis vor. Das Modell behält die vier alten lokalen Anker und die wirksamen, unbeanstandeten Zeilen. Die Originaldaten bleiben erhalten. Auf einer Arbeitskopie kann der Empfänger beanstandete Zeilen ausschließen und für den bisherigen Fall den anderen Lehrer fragen. Eine negative Beurteilung darf die Antwort nicht automatisch in ihr Gegenteil verkehren.

Die Versuchsanordnung hat genau zwei Lehrer und eine direkt zurechenbare Auskunft pro neu gelernter Zeile. Die Zuverlässigkeit der zweiten Quelle entspricht dem letzten Stand der jeweiligen Umgebung. Jede neue Auskunft entsteht erst nach Auswahl, mit einer neuen unabhängigen Ziehung. Eine Antwort kostet zwei zusätzliche Einheiten. Die gezielte Auswahl ordnet nach bisheriger Nutzung und der aus den Berichten geschätzten Güte der anderen Quelle. Sie kann von einem Kauf absehen. Die Kontrollauswahl zieht bis zu drei zufällige Fragen aus derselben Menge.

Nach Neustart werden je 32 weitere Nutzungen für jede der 20 früheren Unterrichtsrunden gezogen. Das ergibt 640 Anwendungen pro Zweig mit neuer Verwendungshäufigkeit derselben 160 möglichen Zuordnungen. An jedem ersten Start prüft der numerische Leser zusätzlich jeweils beide Ereignisrichtungen je Zeile, einschließlich offener Zeilen. Vier Umgebungen, 16 Starts, zwei Bewertungsbedingungen und zuletzt acht Varianten ergeben 1.024 Zweige. Die Zweige teilen sich dieselben 64 Vorgeschichten. Es gibt keine neuen unabhängigen menschlichen Aufgaben. Das Experiment misst Wiederverwendung einer bekannten Rolle im neuen Ereignis. Ein völlig neues Konzept muss der Leser hier nicht selbst entdecken.

## Vorab festgelegte fünf Varianten

Mittelwerte je 640 Nutzungen. Richtig gibt einen Punkt, falsch kostet vier und offen zählt null. Reguläre Rückmeldungen schließen vorübergehend falsche Urteile und fehlende Rückmeldungen ein. Im Belastungslauf werden am Ende 253 Beurteilungen zusätzlich und dauerhaft umgedreht.

| Variante | Richtig | Falsch | Offen | Netto | Zusatzkosten | Netto mit fehlerhaften Urteilen |
|---|---:|---:|---:|---:|---:|---:|
| Unverändert | 244,73 | 46,19 | 349,08 | 59,98 | 0 | 59,98 |
| Alle Beanstandungen zurückstellen | 239,38 | 14,78 | 385,84 | 180,25 | 0 | 145,20 |
| Nach drei Nutzungsrunden zurückstellen | 241,72 | 15,66 | 382,63 | 179,09 | 0 | 145,14 |
| Danach zufällig nachfragen | 259,98 | 19,47 | 360,55 | 182,11 | 5,91 | 146,84 |
| Danach gezielt nachfragen | 257,16 | 18,73 | 364,11 | 182,22 | 5,00 | 149,38 |

Beide vorab festgelegten Mittelwertbedingungen sind erfüllt. Die gezielte Frage gewinnt gegen Zufall in 23 der 64 Verläufe, liegt 16-mal gleichauf und verliert 25-mal. Der Median beträgt null und die Differenz reicht von −57 bis +76. Insgesamt wurden 160 statt 189 Zweitantworten gekauft. Dass die gezielte Frage eine allgemein bessere Auswahl trifft, folgt daraus nicht. Gegenüber bloßer später Zurückstellung entstehen wieder zusätzliche Fehler.

| Umgebung | Original | Drei Runden | Zufall | Gezielt | Gezielt bei gestörtem Urteil |
|---|---:|---:|---:|---:|---:|
| Stabil | 109,25 | 212,00 | 223,44 | 230,75 | 196,94 |
| Tausch | 31,75 | 160,88 | 161,75 | 161,06 | 129,13 |
| Beide gut | 162,38 | 243,75 | 259,19 | 256,50 | 228,38 |
| Beide schlecht | −63,44 | 99,75 | 84,06 | 80,56 | 43,06 |

Bei zwei schlechten Lehrenden ist die einfache Zurückstellung im Vorteil. Der Wert nach drei Runden fällt mit gestörten Urteilen von 99,75 auf 61,75. Die gezielte Frage repariert dort bei regulärem Urteil 19 vorher falsche Zuordnungen, hält 71 falsche zurück, verliert eine richtige und macht zwei richtige falsch. Bei gestörtem Urteil sind es vier Reparaturen, 77 zurückgehaltene Fehler, 35 verlorene und vier neu falsche Zuordnungen. Die folgenden Summen beziehen sich auf alle 64 Verläufe. Gezählt wird hier jede geänderte Zuordnung einmal, unabhängig von der Anzahl ihrer Anwendungen.

| Auswertung | Richtig zu offen | Richtig zu falsch | Falsch zu offen | Falsch zu richtig |
|---|---:|---:|---:|---:|
| Drei Runden, regulär | 26 | 0 | 292 | 0 |
| Gezielte Frage, regulär | 11 | 4 | 147 | 124 |
| Drei Runden, gestört | 218 | 0 | 253 | 0 |
| Gezielte Frage, gestört | 151 | 8 | 186 | 55 |

## Nachträgliche Prüfung der Zeitgrenze

Bei der Kontrolle der 26 verlorenen korrekten Zuordnungen stammten alle aus Unterrichtsrunde 18. Die zunächst umgedrehte Bewertung lag vor, ihre Berichtigung wäre erst zu Beginn von Runde 21 eingegangen. Der Versuch endet nach Runde 20. Die sofortige Variante verlor zusätzlich 15 richtige Zuordnungen aus Runde 19. Die letzte Unterrichtsrunde hat noch keine Erstbewertung. Die planmäßige Verzögerung von drei Nutzungsrunden ließ also gerade den Grenzfall ungeschützt.

Deshalb auf genau denselben Verläufen zusätzlich ab vier abgeschlossenen Runden prüfen. Die fünf ursprünglichen Varianten bleiben bis auf das letzte Byte rekonstruierbar. Der [Archivprüfer](evidence/pt11/selection11ev/verify.py) vergleicht ihre kanonische Ausgabe mit der vorher gespeicherten Prüfsumme.

| Zusatzprobe | Regulär | Gestört | Richtig zu offen, regulär / gestört | Richtig zu falsch, regulär / gestört |
|---|---:|---:|---:|---:|
| Vier Runden | 172,73 | 140,06 | 0 / 186 | 0 / 0 |
| Danach Zufall | 173,80 | 140,09 | 0 / 107 | 0 / 16 |
| Danach gezielt | 177,44 | 144,55 | 0 / 132 | 0 / 7 |

Die längere Frist erhält im regulären Versuch alle richtigen Zuordnungen. Sie lässt auch mehr tatsächliche Fehler in Verwendung. Im Störversuch reicht reines Warten nicht. Vier Runden ergeben sich allein aus diesem Simulator. Für die nächste Stufe sollte der Lernende zwischen einer vorläufigen Bewertung, einer abschließend geprüften Beobachtung und einer widersprechenden Meldung unterscheiden und die Kosten einer echten Prüfung tragen.

## Grenzen und Wiederholung

Der vertrauenswürdige Host liefert die aktive Kennung, erstellt die unveränderte Arbeitsansicht und steuert den Lehrerzugriff. Er darf keine externe Eingabe als freigegebenen Plan behandeln. Jeder komplette Frageplan wird vor der ersten Auskunft gegen verfügbare Zeilen, Preise, Budget und Doppelkäufe geprüft. Scheitert der zweite Lehreraufruf, bleibt das Original erhalten. Bereits getätigte externe Aufrufe wären nicht rückholbar. Der Versuch verwendet nur lokale Simulationen. Es gibt keinen automatischen Eintrag in die aktive Population oder in den Weltbildkern.

Eine zweite Implementierungsprüfung erkannte acht absichtliche Verhaltensänderungen einschließlich falscher Zeitgrenze, gleicher Quelle, verkehrtem Urteil, ausgelassener Kettenprüfung und fehlender Budgetprüfung. Elf EZ-Tests einschließlich der Prüfung vor der neuen Nutzung und des zeitlichen Grenzfalls bestanden. [Vollständiger Nachbau](COURSE11EV.md).
