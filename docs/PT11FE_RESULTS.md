# PT11FE · Welche Antwort sollte ich von mir aus überprüfen?

[Vorabplan](PT11FE_PLAN.md) · [Lernender Kopf](../src/vibeweights/initiative11fe.py) · [Versuch](../scripts/initiative11fe.py) · [Tests](../tests/test_initiative11fe.py) · [Bericht](evidence/pt11/assessment11fa/initiative11fe.json) · [Nachbau](COURSE11FA.md)

**Ergebnis.** Aus 125 selbst gewählten Kontakten folgen 281 vermiedene falsche und 27 verlorene richtige Anwendungen. Die gelernte Wahl gewinnt knapp nach dem vorab vereinbarten Maß. Die einfachere Wahl nach früherem Fehlurteil verhindert 24 weitere falsche Anwendungen, verliert aber 121 zusätzliche richtige. Im nächsten Versuch sollten die beiden Verfahren selbst um einen Anteil des gemeinsamen Budgets konkurrieren. Die bisherigen Werte rechtfertigen keine allgemeine Aktivierung.

## Wie entstehen die Fragen?

Bei [FA](PT11FA_RESULTS.md) entfielen [1.978 von 3.002 falschen Anwendungen](evidence/pt11/assessment11fa/errors11fa.json) auf gelernte Antworten ohne Beanstandung. Der neue Durchlauf beginnt mit frischem Unterricht. Die Versuchsleitung stellt einen simulierten Prüfer, die Aufgabe und das Verfahren für die Nutzenmessung. Das Netz kennt die späteren Fehler nicht. Es bildet seine Auswahlliste selbst aus allen bereits gekauften Zuordnungen, zu denen keine aktuelle oder zurückgenommene Meldung vorliegt. Eine Zuordnung darf auch dann infrage kommen, wenn sie bisher noch niemand verwendet hat.

Die erste Stufe führt FA2 ohne Umverteilung aus. Bleibt ein Rest der sechs Einheiten, kann die zweite Stufe je Zuordnung eine Bestätigung kaufen. Sie nutzt dazu dieselbe Schnittstelle wie FA. Eine positive Antwort erhält die frühere Auskunft. Eine Ablehnung oder ausbleibende Antwort stellt sie vorläufig zurück. Auch ein leerer Kontakt kostet eine Einheit. Ein Prüfer kann eine falsche Antwort bestätigen oder eine richtige ablehnen. Ohne vorherige Beanstandung gibt es keine gemeinsame Beschwerdequelle. Auch im Profil mit gemeinsamer Herkunft gilt das für die zusätzliche Prüfung. Eine eigene Untersuchung der Abhängigkeit zwischen Lehrer und Prüfer steht aus.

## Kalibrierung und Übertragung

- Dieselben 96 früheren Lehrverläufe wie in FA, Starts 216 bis 239. Zusätzlich zu den 574 FA-Einheiten entstehen **576 neue Kalibrierkontakte** durch zufällige Prüfungen, davon 49 ohne Antwort. Auf später aufgelösten Rollen gewinnt eine gestoppte Falschantwort vier Punkte pro Verwendung, eine gestoppte richtige Antwort kostet einen und eine unveränderte zählt null. Beobachtet wurden 26 Gewinne, 65 Verluste und 485 unveränderte Ergebnisse. Die künstliche Umgebung liefert zur Kalibrierung die spätere Auflösung. Der Messlauf zahlt keine zusätzlichen Kontakte für dieses Sollwissen.
- Zehn lineare Gewichte, Ridge-Regularisierung eins. Eingaben sind vorheriges positives oder negatives Urteil, Revision, beide Quellenwerte, Alter, bisherige Nutzung und zwei Wechselwirkungen sowie ein konstanter Term. Der erwartete Unterschied zum Weiterverwenden wird mit eins plus bisheriger Nutzung gewichtet. Diese Schätzung erlaubt ein erstes Interesse an noch ungenutzten Antworten. Der Kopf kauft die positiv bewerteten Prüfungen in absteigender Reihenfolge, solange Geld übrig ist.
- Neue Starts 272 bis 287. Je Start vier Lehrerbedingungen und je Unterrichtsverlauf vier spätere Profile. Die 256 Fälle teilen sich 64 Unterrichtsverläufe. Vor der späteren Nutzung friert der Versuch je Verlauf alle vier Profile und fünf Auswahlen ein. Vergleich bei denselben 640 Anwendungen, gezogenen Prüferfehlern und Antwortausfällen je identischer Frage. Der Leser lädt jeden Rat aus den Modellbytes erneut und prüft auch nicht verwendete Rollen. Die numerische Ereignisausgabe wurde in FA und FA2 geprüft. FE bewertet die Rollen des Rats.
- Die erste Stufe benötigt 1.411 von maximal 1.536 Einheiten. Nur 59 der 256 Fälle haben Restbudget. Insgesamt stehen 9.481 Kandidaten über alle Kopien zur Wahl. Alle vier aktiven Verfahren verwenden die verbleibenden 125 Einheiten. Der erlernte Verzicht auf eine unergiebige Frage ist hierdurch nicht belegt.

## Vollständiger Vergleich

Je Zeile 163.840 spätere Anwendungen einschließlich der Fälle ohne Restbudget. Die Nettopunkte sind der Mittelwert je 640 Anwendungen aus richtigen abzüglich viermal falschen Antworten. Kontaktkosten stehen separat. Die beiden letzten Spalten zählen Anwendungen gegenüber dem Stopp nach FA2. Mehrere Anwendungen können dieselbe Frage betreffen.

| Zusätzliche Wahl | Netto | Richtig | Falsch | Offen | Kontakte | Davon leer | Falsch vermieden | Richtig verloren |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Stopp | 198,55 | 62.374 | 2.886 | 98.580 | 0 | 0 | 0 | 0 |
| Zufall | 199,16 | 62.244 | 2.815 | 98.781 | 125 | 16 | 71 | 130 |
| Nachfrage | 198,91 | 62.196 | 2.819 | 98.825 | 125 | 12 | 67 | 178 |
| Früheres Urteil, dann Nachfrage | 202,74 | 62.226 | 2.581 | 99.033 | 125 | 10 | 305 | 148 |
| Gelernt | 202,84 | 62.347 | 2.605 | 98.888 | 125 | 11 | 281 | 27 |

Der gelernte Kopf vermeidet 281 der 1.848 bis dahin nicht beanstandeten Falschanwendungen. 1.567 bleiben bestehen. Die 281 enthalten auch durch Leerantwort ausgelöste Enthaltungen. Es entstehen keine neuen Rollen. Die 1.024 alten Anker je Arm, der gemeinsame Kostenrahmen und alle Antworten außerhalb tatsächlich gewählter Fragen bleiben erhalten.

Die Differenz zur besten einfachen Wahl beträgt insgesamt 25 Nettopunkte oder 0,0977 je 640 Anwendungen. Auf den 16 gepaarten Starts ergibt das sieben Siege, sechs Gleichstände und drei Niederlagen, mit Abständen von −10 bis +5,375. Gegenüber Stopp sind es acht Siege, fünf Gleichstände und drei Niederlagen. Die wenigen Fälle mit Restbudget und die 16 Starts erlauben keinen belastbaren allgemeinen Überlegenheitsnachweis. Schon bei einem Fehlergewicht über 121/24 statt vier läge das frühere Urteil bei unveränderten Entscheidungen vorn.

| Mittlere Veränderung gegenüber Stopp | Früheres Urteil | Gelernt |
|---|---:|---:|
| Regulär | +4,75 | +4,56 |
| Dauerhafte Fehlurteile häufiger | +4,38 | +4,00 |
| Gemeinsame Beschwerdequelle in FA2 | +5,02 | +6,88 |
| Bedeutungswechsel | +2,61 | +1,70 |
| Stabile Lehrer | 0,00 | 0,00 |
| Lehrertausch | +3,39 | +3,94 |
| Beide erholen sich | +1,13 | +1,19 |
| Beide werden schwach | +12,23 | +12,02 |

Die ersten vier und die letzten vier Zeilen gruppieren dieselben Anwendungen unterschiedlich. Besonders das Profil mit gemeinsamer Quelle profitiert vom in FA2 eingesparten Kontakt. Der Mehrwert gegenüber der einfachen Regel verschwindet in drei der vier Beschwerdeprofile. Der Vergleich mit Stopp mischt eine andere Auswahl und höhere Ausgaben.

## Gegenproben und Grenzen

Die unabhängige Stichprobe rekonstruierte für Start 272 in sechs Fällen 187 zulässige Antworten aus dem früheren Nutzungsstrom, darunter 33 ohne bisherige Nutzung. Bei erzwungen positiver Gewichtung waren es 28 Einheiten für FA2 und 32 weitere Kontakte über die einzelnen Vergleichsarme. Der spätere Nutzungsstrom blieb während der Auswahl gesperrt. Über 19.200 Anwendungen entsprach die Differenz genau viermal den verhinderten falschen abzüglich der verlorenen richtigen Anwendungen.

Eine nachträglich eingesetzte positive Bestätigung und das unveränderte Modell passten zunächst zusammen, obwohl der Kontakt so nie stattgefunden hatte. Reproduziert auf einer Kopie auf Start 216. [Die Korrektur](https://github.com/Griggelor/VibeWeights/commit/913a3bcd1cacc284510aaff7f8f617dc8e91af73) bindet vor der Bewertung Start, Lehrbedingung, Profil, Restbudget, Kandidaten, Modellkennungen, Fragen und Antworten an einen vom Aufrufer gehaltenen Prüfwert. Das Modell wird zusätzlich gegen seine Kennung geladen. Der Prüfer erkennt die Ersetzung jetzt auch dann, wenn die bloßen Antworten zum Modell passen. Wer Eingabe und Prüfwert zugleich ersetzen kann, bleibt außerhalb des Vertrags. Kein externer Dienst, keine automatische Übernahme in die Population.

Die ersten vollständigen Prozesse mit Hash-Starts 10 und 122 dauerten 47,164 und 47,069 Sekunden. Beide lieferten denselben Bericht. Der Nachbau prüft nach der Korrektur dieselben Bytes. [Messindex](evidence/pt11/assessment11fa/index.json) und [Wiederholung](evidence/pt11/assessment11fa/followup.py) trennen reale Ausführungen von den nachträglichen Fehlerzählungen.
