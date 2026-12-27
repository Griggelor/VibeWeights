# PT11CJ und CK · Eigene Annahmen überprüfen

**In einem kleinen Netz kann ein übernommener Rechenschritt beim Aufspüren eigener falscher Annahmen helfen.** Der Empfänger simuliert, welche Beobachtung jeweils zu erwarten wäre. Die Wahl der Frage und das Verwerfen widersprochener Hypothesen übernehmen programmierte Verfahren. Der Versuchsaufbau legt mögliche Ursachen und Eingriffe fest. Das zeigt eine begrenzte Selbstdiagnose. Es belegt weder ein allgemeines Selbstverständnis noch einen besonderen Vorteil von Cale gegenüber einem einfachen Vergleich.

[CJ-Plan](PT11CH_PLAN.md) · [CJ-Messung](evidence/pt11/diagnose11cj/diagnose.json) · [CK-Plan](PT11CK_PLAN.md) · [CK-Messung](evidence/pt11/challenge11ck/challenge.json) · [Direkter Transfer](PT11CG_RESULTS.md) · [Cale-Spur](PT11CH_RESULTS.md)

## CJ · Einzelfehler und falsche Sicherheit

20 neue Welten mit je 32 Fahrzeugen und 32 Schaltern. Der Empfänger besitzt eigene gelernte Fakten sowie den gespeicherten Übergangskern aus CG. Für die Diagnose berechnet er 33 mögliche Erklärungen für jede von 128 Fahrten mit je 13 verschiedenen Schaltern. Einmal sind die eigenen Annahmen korrekt, in den übrigen Fällen wechselt genau ein Schalter. Das sind 4.224 vorhergesagte Endpunkte pro Welt. Der Laboraufbau kontrolliert zusätzlich jeden Endpunkt durch eine echte Änderung auf einer Kopie.

Die [Auswahl](../src/vibeweights/diagnose11cj.py) minimiert die erwartete Anzahl verbleibender Erklärungen unter Gleichverteilung. Je Frage wird nur der Endwert beobachtet. Widerspricht er einer Vorhersage, kann der aus CH übernommene Rückwärtsschluss diese Erklärung ausschließen. Bei Eindeutigkeit folgt eine Wiederholung plus vier neue Fahrten mit je 17 Schaltern. Die nachfolgenden 128 Prüfstrecken mit je 23 Schaltern bleiben bis zur Auswertung verborgen.

| Verfahren bei einer Änderung | Richtige Diagnosen von 640 | Erstfragen | Weitere Prüfungen | Richtige Endwerte von 81.920 |
|---|---:|---:|---:|---:|
| Fragen nach erwarteter Trennung, CH | 640 | 1.987 | 3.200 | 81.920 |
| Zufällige Fragen, CH | 572 | 3.174 | 2.860 | 77.216 |
| Kein Ausschluss oder invertierte Polarität | 0 | 5.120 | 0 | 37.767 |
| Direkter Vergleich statt CH | 640 | 1.987 | 3.200 | 81.920 |

Über beide Reihen senkte die aktive Wahl den Mittelwert von 4,96 auf 3,10 Erstfragen. Zusammen mit den Kontrollmessungen waren es 8,10 gegenüber 9,43 Beobachtungen je Fall. Die Simulationskosten sind darin nicht enthalten. Die Wahlstrategie ist von uns konstruiert. Ein direkter Vergleich führte sogar zu denselben Fragefolgen. Alle 20 unveränderten Welten wurden erkannt. Ein absichtlich widersprüchlicher Wiederholungswert blockierte alle 20 entsprechenden Freigaben.

**Fehlschlag bei zwei Änderungen.** Pro Welt wurden 16 fest gepaarte Doppeländerungen untersucht. Von 320 Fällen führten 27 trotz Bestätigung zur Annahme einer unvollständigen Erklärung. Jedes Mal fand der Empfänger einen der zwei tatsächlich veränderten Schalter. Der zweite fehlte. Das brachte 874 zusätzliche richtige Endwerte und kostete 349 frühere Treffer. Die Zahl der Bruttoverluste macht hier den Schaden sichtbar. Bei elf Fehldiagnosen kam der übersehene Schalter in den vier Kontrollfahrten überhaupt nicht vor. In zwölf kam er einmal vor und in vier zweimal. Endpositionen können sich trotz verschiedener Zwischenzustände decken.

In Welt 173000, Fall 42, änderten sich Schalter 18 und 19. Die einzelne Korrektur von 19 steigerte die Treffer von 42 auf 54. Dahinter stehen 31 Gewinne und 19 Verluste. [Test und Nachzählung](../tests/test_diagnose11cj.py) prüfen das Gegenbeispiel. Die erste Hypothese scheitert an der angenommenen Zahl von Fehlern. Mehr zufällige Bestätigung lässt diese Annahme bestehen.

## CK · Welche Beobachtung unterscheidet die möglichen Zustände?

[CK](../src/vibeweights/challenge11ck.py) zerlegt die Untersuchung in Schalterpaare. Für alle vier Belegungen eines Paares simuliert der Empfänger Folgen auf seinem importierten Kern. Er sucht einen verfügbaren Startwert und die kürzeste Folge mit vier verschiedenen Endwerten. Im Beispiel fand er nach 13 Versuchen die Folge erster Schalter, zweiter Schalter, erster Schalter. Die Information über die Existenz einer Lösung war durch eine Voruntersuchung bekannt. Der Suchcode kennt weder diese Folge noch die passende Ausgangsposition. Ein anderer Kern liefert im [Gegentest](../tests/test_challenge11ck.py) eine andere Lösung. Ein konstanter Kern liefert keine.

16 Beobachtungen genügen zum Bestimmen von 32 beliebigen unabhängigen Bits bei vier möglichen Ausgängen. Ein falscher Endwert kann dann unbemerkt eine falsche Belegung erzeugen. Eine zweite, verschobene Paarung überprüft jeden Schalter erneut. Die lokale Änderung erfolgt erst bei Übereinstimmung. Sie kopiert die ursprünglichen gelernten Faktenzeilen aus einer unveränderlichen Basis. Dadurch bleibt eine Referenz gültig, auch wenn sie in derselben Revision selbst geändert wird.

**Zwei neue Reihen mit je zehn Welten.** In jeder Welt wurden 0, 1, 2, 4, 8, 16, 24 oder 32 Schalter unabhängig vom bisherigen Stand umgestellt. Je Stärke eine Auslosung. Die eigenen Ausgangspositionen und die Operationen blieben korrekt. Die [Auswertung](../scripts/challenge11ck.py) liest die korrigierten Gewichte in einem isolierten Prozess ein. Die 160 Fälle sind keine unabhängigen Modellstarts.

| Prüfung | Beobachtung |
|---|---|
| Vollständige Belegung | 160/160 richtig, auch mit einem einzelnen Durchgang, mit direktem Vergleich oder mit 32 Einzelproben. Ohne den Ausschluss gab es keine eindeutige Lösung. |
| Neue Endwerte nach Neustart | 7.630 → 20.480 von 20.480. Keine verlorenen Treffer und keine Änderungen anderer Parameter. |
| Widerruf | 160/160 vollständige Rücknahmen bytegleich. Bei 120 Mehrfachänderungen blieb der Rest nach selektiver Rücknahme einer Änderung korrekt. |
| Ein verfälschter Endwert, alle drei Alternativen je Position | Zwei Paarungen erkannten 15.360/15.360 Fehler. Einzelproben erkannten 10.240/15.360. Eine einzige Paarung erkannte 0/7.680. |
| Zwei auf denselben falschen Schalter abgestimmte Angaben | 160/160 falsche Belegungen blieben unentdeckt. Beide Durchgänge teilten dieselbe Informationsquelle. |
| Frühere 27 Fehldiagnosen, separat | 27/27 vollständig korrigiert, 1.045 → 3.456 von 3.456 neuen Endwerten. Die Fehlersituationen wurden wiederholt, die Fahrten neu gezogen. |

Zwei Durchgänge kosten 32 Antworten und 96 Schalteraufrufe. 32 einzeln geprüfte Schalter brauchen hier ebenfalls 32 Antworten, aber nur 32 Aufrufe. Die robustere Paarung lohnt sich im geprüften Fall durch bessere Erkennung eines einzelnen Lesefehlers. Sie löst keine Fehler der Übergangsfunktion, fehlerhafte Startwerte oder eine gemeinsame falsche Quelle. Genau dort braucht der Empfänger eine unabhängige Beobachtung. [CL und CM](PT11CL_RESULTS.md) untersuchen einen falschen oder unbekannt kodierten Rechenkern.
