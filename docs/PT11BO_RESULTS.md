# PT11BO · Welchen Unterricht lohnt es sich zu übernehmen?

26. Dezember 2026 · [Nachbau](COURSE11BO.md) · [Ausgang PT11BN](PT11BN_RESULTS.md) · [getesteter Stand](https://github.com/Griggelor/VibeWeights/commit/8f67c11c296db1e88f2e13267d33997d179be891) · [Prüfung](https://github.com/Griggelor/VibeWeights/actions/runs/52013454318) · [Protokoll](evidence/pt11/inquiry11bo/verification.json)

**Entscheidung.** Die zweite Generation kann aus früheren Entscheidungen lernen, bei welchen Zuordnungen sie sich enthalten sollte. Im Hauptvergleich auf einer neuen Wortliste sinken die Kosten von 71 auf 50. Dieselbe Regel mit situativem Unterricht kostet 50,71. Die erste Runde mit einer anderen Liste hatte das Ziel verfehlt. Beim Hören können zwei getrennt weiterlernende Nachfolger einer gemeinsamen Basis einen Spezialisten direkt austauschen. Die Übernahme verursacht trotz besserer Gesamtleistung einzelne Verluste. Die neuen Verfahren bleiben als ausführbare Laborpfade neben dem bisherigen Studio verfügbar.

## Was entwickelt wurde

- Die [Fragewahl](../src/vibeweights/strategy11bo.py) lernt aus 389 früheren Verbindungen von englischen zu französischen und italienischen Wörtern. Für jede Verbindung wird der Unterschied im Fehlerpreis vor und nach einer richtigen englischen Auskunft ermittelt. Eine regularisierte Regression mit 21 Gewichten verwendet Übereinstimmungen, Abstände und weitere Nachbarn. Die [Regel](evidence/pt11/inquiry11bo/rule.json) benötigt im binären Format 305 Byte.
- Die Zuverlässigkeit zweier Quellen wird aus 24 früher überprüften Antwortpaaren geschätzt. Pro englischem Schlüssel gelten als Alternativen keine Frage, die erste Quelle allein oder beide Quellen. Geschätzter Nutzen abzüglich möglicher Schäden und Antwortpreis entscheidet unter dem gemeinsamen Budget von zwölf Auskünften. Bei zwei Quellen zählt ein gemeinsamer Fehler gesondert. Ein Widerspruch lässt die bisherige lokale Entscheidung bestehen. Die Wahl der Fragen ist eine Optimierung über das gesamte Budget. Die Einschätzung innerhalb einer Sitzung bleibt fest.
- Das [Quellenbuch](../src/vibeweights/sources11bo.py) erlaubt eine aktuelle Meldung je Quelle und Schlüssel. Dieselbe Quelle kann ihre Aussage korrigieren, sich aber nicht selbst bestätigen. Bei Widerspruch entfällt die Übernahme auch dann, wenn die vorherige Aussage schon aktiv war. Nach einem Widerruf werden die verbliebenen Stimmen neu bewertet. Eine fehlende Entsprechung kann selbst eine bestätigte Aussage sein. Der Sitzungsstand bindet Graph, Lernregel, Filter, Quellenerfahrung, Plan und bezahlte Antworten.
- Der [zweite Schüler](../src/vibeweights/context11bo.py) schätzt aus 18 Merkmalen drei Fälle. Der direkte Vorschlag stimmt, die deutsche Entsprechung fehlt oder ein anderer deutscher Begriff stimmt. Er vergleicht den erwarteten Fehlerpreis mit dem Preis einer Lücke. Die 54 gelernten Gewichte benötigen zusammen mit der Versionsangabe 596 Byte. Die zusätzliche Prüfung einer fremdsprachigen Verbindung und das Kostenmodell sind von uns vorgegeben. Die Parameter der beiden Schätzungen stammen aus früheren Aufgaben. Noch keine freie Evolution der Lernalgorithmen.

### Vergleichsbasis

Zwei getrennte [Encoderläufe A](https://github.com/Griggelor/VibeWeights/actions/runs/52011736937) und [B](https://github.com/Griggelor/VibeWeights/actions/runs/52012494898) verwendeten den festgelegten öffentlichen Qwen3-Embedding-4B. Je 100 Begriffe in vier Sprachen und 25 zusätzliche englische Bezeichnungen. 425 getrennt kodierte Formen pro Liste. Kein innerhalb derselben Sprache wiederverwendetes Wort gegenüber den früheren Listen. Ähnliche Bedeutungen sind weiterhin möglich. Einzelne Aliasse sind regional oder vom Kontext abhängig.

| Wortliste | Eingabetokens | Sekunden der Kodierung | Zwischenstand mit 75 Ankern | Tabelle aller drei Belegungen |
|---|---:|---:|---:|---:|
| [A](../tests/hidden11bo.json) | 8.940 | 199,048 | 46.938 Byte | [145.803 Byte](evidence/pt11/inquiry11bo/decisions.json) |
| [B](../tests/transfer11bo.json) | 8.887 | 366,898 | 47.377 Byte | [148.630 Byte](evidence/pt11/inquiry11bo/transfer.json) |

Die kleinen Lernregeln benötigen die neue Entscheidungstabelle. Der Encoder sah beim Aufbau alle später abgefragten Wortformen, einzeln und ohne vorgegebene Paarungen. Die korrekten Zuordnungen werden für die Überprüfung und den simulierten Unterricht verwendet. Der Schüler erhält keine Zuordnungsliste. Das ist Transfer auf einen neuen, vorab kodierten Wortschatz. Es gibt keinen Beleg für offenes Sprachverstehen oder einen Ersatz für generatives Vortraining.

Pro Belegung 200 Entscheidungen. Falsche Zuordnung fünf Punkte, vermeidbare Lücke einer, Auskunft einer, richtige Antwort und begründete Lücke null. Kleinere Werte sind besser. Die erste Belegung hat 50 deutsche Anker, die Hauptprüfung 75, die dritte 100. Wortlisten innerhalb einer Reihe überlappen. Die 64 Zufallsstarts verändern Unterricht und Quellenerfahrung, die Wörter bleiben gleich. Falsche Antworten sind im Hauptvergleich zufällige falsche deutsche Anker. Dieselbe simulierte Quelle antwortet in allen Strategien desselben Durchlaufs gleich.

## Erster Transfer auf Liste A

[Vorabplan](PT11BO_PLAN.md) · [eingefrorene erste Regel](https://github.com/Griggelor/VibeWeights/commit/46edab5a9a6aacb14061a6a9429be0cc7c176f7a) · [4.608 Ergebniszeilen](evidence/pt11/inquiry11bo/study.json)

Nur PT11BN lieferte den Unterricht für diese Regel. Hauptvergleich bei 75 Ankern. „Blindes Vertrauen“ benutzt den neuen Plan unter der Annahme zuverlässiger Quellen. „Doppelt“ lässt sechs BN-Fragen von beiden beantworten.

| Quellen | Keine Frage | Zwölf zufällige | BN | Doppelt | Blindes Vertrauen | Gelernt |
|---|---:|---:|---:|---:|---:|---:|
| Fehlerfrei | 76 | 85,39 | 69 | 77 | 68 | 68 |
| Unabhängig je 20 % Fehler | 76 | 102,66 | 87,36 | 80,81 | 84,95 | 84,83 |
| Gemeinsam 20 % Fehler | 76 | 101,41 | 87,98 | 83,88 | 85,73 | 82,50 |
| **Mittel der drei** | **76** | 96,48 | 81,45 | 80,56 | 79,56 | **78,44** |
| Wechsel von sauber zu gemeinsam falsch | 76 | 101,41 | 87,98 | 83,88 | 85,73 | 85,73 |

**Ziel verfehlt.** Bei unabhängigen Fehlern gab es in 64 Läufen 560 bezahlte Antworten einschließlich 219 Zweitmeinungen und 68 Widersprüche. Bei gemeinsam irrenden Quellen waren es insgesamt 225 Antworten, keine Zweitmeinung. Die tatsächliche Auswahl reagiert auf die Vorgeschichte. Nach dem Wechsel ist diese irreführend. Die Spanne der Kosten bei unabhängigen Fehlern reicht von 71 bis 113, bei gemeinsamem Fehler von 75 bis 113. Auch bei 50 Ankern (80,45 im Mittel gegen 91 ohne Fragen) und 100 (101,32 gegen 100) wurde mindestens eine Bedingung verfehlt. Der kontrollierte Test bei 50 Ankern zeigt zudem, dass bedingungsloses Vertrauen mit 71,66 günstiger sein kann.

**Ursache der Folgearbeit.** Zwei richtige englische Aussagen zu *sheep* belegen nicht, dass die zugeordnete italienische Form *agnello* dieselbe Bedeutung hat. Eine Korrektur des Quellvertrauens allein löst diesen Fall nicht. Auch eine wechselseitige Nachbarschaft in drei Sprachen kann falsch sein, etwa *cop*, *cou*, *collo*. Die Liste A wird ab jetzt zum Entwicklungsmaterial. Die ursprüngliche Auswertung bleibt erhalten.

## Zweiter Transfer auf Liste B

[Vorabplan](TRANSFER11BO_PLAN.md) · [eingefrorener Filter](https://github.com/Griggelor/VibeWeights/commit/539bf8d36130d75b737381f7d3157434f56904ac) · [5.760 Ergebniszeilen](evidence/pt11/inquiry11bo/followup.json)

Die 21 Gewichte bleiben unverändert. Der zusätzliche Filter lernt aus 1.080 Entscheidungen über die sechs früheren Graphen von BN und Liste A. Die zweite Wortliste blieb von diesem Lernen ausgeschlossen. Die Zahl der eigenen Wörter oder Verbindungen ist kein Schlüssel des Modells. Die Prüfung umfasst auch eine Variante mit bisherigen Fragen und anschließendem lokalem Veto. So kann man den Wert der neuen Entscheidung von der Änderung der Fragezahl trennen.

| Anker | Ursprünglich ohne Fragen | BN | Erste Regel | Neuer Filter ohne Fragen | Filter mit bisherigem Plan | Filter mit neuem Plan |
|---:|---:|---:|---:|---:|---:|---:|
| 50 | 58 | 64,36 | 52,25 | **42** | 48,35 | 42,34 |
| 75 | 71 | 76,57 | 60,83 | **50** | 54,52 | 50,71 |
| 100 | 78 | 90,18 | 70,96 | **55** | 55,98 | 55,02 |

Bei 75 Ankern vermindert der lokale Filter falsche Vorschläge von acht auf drei. Die Zahl unnötiger Lücken steigt von 31 auf 35. Vier zuvor fehlerhafte Entscheidungen werden richtig und drei bisher richtige gehen verloren. Damit steigen die richtigen Entscheidungen von 161 auf 162. Der deutliche Kostenvorteil beruht vor allem auf selteneren Falschzuordnungen. Bei zwei statt fünf Punkten je Fehler sinken die Kosten von 47 auf 41, bei zehn von 111 auf 65. Bei 100 Ankern verzeichnet der lokale Weg sogar einen richtigen Treffer weniger als der Ausgang. Eine allgemeine Verbesserung der Trefferzahl ist damit nicht belegt.

Bei fehlerfreien Quellen erreicht die erste Regel auf Liste B bei 75 Ankern 173 richtige Entscheidungen mit elf Auskünften, der Filter mit neuem Plan 165 mit fünf, der lokale Filter 162 ohne Auskünfte. Ihre Preise liegen bei 50, 52 und 50. Der zweite Plan ist sehr vorsichtig. Allein eine Enthaltung kostet je Nachbar höchstens einen Punkt. Bei zwei möglichen Nachbarn kann eine doppelte Anfrage bei einmaliger Nutzung rechnerisch keinen positiven Gewinn mehr erreichen. Das ist eine Folge des Preisansatzes. Bei mehrfacher Nutzung kann sich die Wahl ändern.

Bei unabhängigem Fehler kostet die zweite Regel mit Rückfragen 50,05, bei gemeinsamem Fehler 50,09, bei plötzlichem Wechsel 52,70. Für einen zusätzlichen Belastungstest nennen gemeinsam irrende Quellen bevorzugt einen plausiblen falschen Vorschlag aus dem eigenen Graphen. Dann sind es 50,50 mit Einzelwerten bis 69. Keine der drei Belegungen belegt einen Vorteil der gekauften Auskünfte über den lokalen Filter bei einmaliger Nutzung.

### Wann ist eine Lektion ihren Preis wert?

Nachträgliche Rechnung aus denselben Ergebnissen. Eine Lektion wird einmal bezahlt. Anschließend wiederholen sich genau dieselben 200 Entscheidungen mit dem gleichen Lernergebnis. Kein Zuwachs an unabhängiger Evidenz. Bei Liste B und 75 Ankern kosten die Auskünfte im Mittel 1,766 Punkte und sparen bei jeder Verwendung 1,052 Punkte an Fehlentscheidungen.

| Wiederholungen einschließlich Erstnutzung | Lokal | Mit Rückfragen bei vorhandener Quellenerfahrung | Mit Rückfragen und 48 früheren Einzelauskünften |
|---:|---:|---:|---:|
| 1 | 50 | 50,71 | 98,71 |
| 2 | 100 | 99,66 | 147,66 |
| 10 | 500 | 491,24 | 539,24 |
| 50 | 2.500 | 2.449,16 | 2.497,16 |

Ohne vorhandene Quellenerfahrung wird die Rechnung bei **48 identischen Nutzungen** erstmals günstiger, sofern 24 geprüfte Paare für 48 Punkte beschaffbar sind. Bei 50 Ankern gibt es keinen solchen Punkt, bei 100 liegt er bei 30. Bei Liste A und 75 Ankern wäre der entsprechende Vergleich zur ursprünglichen Wahl ab zehn Nutzungen günstig. Kosten für die vorausgegangenen mehrsprachigen Zuordnungen, deren Prüfung, den Encoder und Rechenzeit sind darin nicht enthalten. Die Ergebnisse begründen keine Aussage über eingesparte Trainingstokens. Die nächste Prüfung muss echte spätere Verwendung statt identischer Wiederholung messen.

## Vom Einzelkopf zu unabhängig lernenden Geschwistern

Alle akustischen Versuche verwenden die sechs vorhandenen Stimmen mit mehrfach verwendeten Aufnahmen, künstlich anhand bekannter Ziffern zugeordneten Bildern und simulierten Auskünften. Pro Versatz alle 20 Aufteilungen, vollständig getrennte Lern- und Prüfaufnahmen innerhalb jeder Linie. Das ist keine neue Personenstichprobe.

1. [Individuelle Kalibrierung](HEARING11BO_RESULTS.md) erhält bei Startversatz 300 und 400 jeweils 86,9 % und 84,4 % des neuen Nettozuwachses einer Vergleichswahl mit bekannter Stimme. Beide Reihen bestehen die frühere BN-Regel. Je zwei alte Einzelverluste verhindern den strengeren Nachweis.
2. [Kompakter Austausch](CAPSULE11BO_RESULTS.md) bei Versatz 500. 29 Köpfe von je 5.232 Byte statt 28.316 Byte für Kopf und eigene Basis zusammen. Bei einer exakt identischen Basis lassen sich getrennte Teile einer Lerngeschichte verlustlos vereinigen. Gegen den bisherigen Empfänger +678 Treffer auf neuen Stimmen und kein weiterer Verlust alter Treffer. Die gemeinsame Vorarbeit kostete 552 Auskünfte. Der Import benötigt keine weiteren.
3. [Getrenntes Lernen](SIBLINGS11BO_RESULTS.md) bei 600. Der Empfänger lernt zwei neue Stimmen, der Sender die dritte. Erst beim Import erhält der Empfänger den neuen Kopf. Die 20 Linien erreichen bytegenau denselben Stand wie die fortlaufende Aufnahme in der gemeinsamen Gruppe. 14 Senderköpfe treten in 2.568 Fällen in Aktion. Auf der dritten Stimme +401 Nettotreffer. Auf den ersten beiden Stimmen gehen 52 bisher richtige Antworten verloren, acht kommen hinzu. Ein alter Treffer geht verloren.
4. [Schutz durch den Empfänger](PROTECT11BO_RESULTS.md) ohne weitere Lehrerantworten. Eine zusätzliche Schwelle auf 450 eigenen Aufnahmen senkt bei 600 die 52 Verluste auf zwölf, bei 700 die 29 auf elf. Netto +359 bzw. +247 auf der dritten Stimme gegenüber dem Empfänger. Beide Reihen verlieren je einen alten Treffer. Die zweite Reihe liegt vier Verluste über dem relativen Ziel. Die lokale Prüfmatrix benötigt rund 1,73 MB und ist deutlich größer als der übertragene Kopf.

Die gekoppelten Nachfolger teilen weiterhin Eingangsgewichte, ursprünglichen Ausgang, Bildleser und alte Reserve. Ein Austausch zwischen nicht kompatiblen Modellen wird abgelehnt. Die Tests zeigen weder einen Vorteil getrennten Lernens gegenüber derselben gemeinsamen Aufnahme noch eine automatische Auswahl beliebiger fremder Modellteile.

## Gegenprüfungen und Grenzen

- Die unabhängige Prüfung spielte alle 389 früheren Wirkungen einzeln nach und reproduzierte die 21 Gewichte mit einer anderen Lösung der Ausgleichsrechnung. Ein künstlicher Wortschatz mit geschlossener Verlustrechnung prüfte 1.536 Durchläufe. Vertauschte Quellen, ein falscher Trainingsverlust und deaktivierte Widerspruchsbehandlung wurden gezielt erkannt.
- Beim Review verweigerte der erste Lernlauf Windows-Zeilenenden und die Auswertung akzeptierte eine ausgetauschte Lehrertabelle mit passenden Ankern. Jetzt werden die Zeilenenden vereinheitlicht und Revision, Wortliste, Graph und gelernte Parameter geprüft. Für die spätere Auswertung wurden sämtliche 10.368 Sprachzeilen einschließlich Gewinne, Verluste und Kosten nachgerechnet.
- Die CLI lief ohne NumPy mit den übertragenen Gewichten und der neuen Tabelle in einem frischen Verzeichnis. Nach dem Neustart stimmten je Belegung alle 200 Entscheidungen. In der [Bedienprobe](COURSE11BO.md) erreichte *sorrow* die beiden Formen *chagrin* und *dolore*. Nach dem Widerruf fielen beide wieder auf eine Lücke zurück. Auch ein zweiter Test mit widersprüchlichen Voten, Korrektur und anschließendem Entzug der ersten Bestätigung bestand.
- Lokal 35 neue und 261 insgesamt vorhandene Tests. Im vollständigen GitHub-Checkout 1.237 bestandene PT11-Tests und ein separater Studio-Lauf mit Chrome, Profilen, Zustandsprüfung und echtem Kapselexport samt Import. Die beiden Regeldateien und beide Sprachberichte wurden in CI bytegleich erzeugt. Die großen akustischen Reihen wurden lokal wiederholt. [Befehle](COURSE11BO.md) · [Zeiten und Prüfsummen](evidence/pt11/inquiry11bo/verification.json)

Keine Änderung der aktiven Studio-Modi, keine externen persönlichen Anfragen, kein Windows- oder Strix-Halo-Test. Der Weltbildkern blieb unberührt. Es fehlen eine offene generative Sprachprüfung, neue Stimmen und Messungen über echte Aufgabenwechsel. [Prioritäten](BACKLOG.md)
