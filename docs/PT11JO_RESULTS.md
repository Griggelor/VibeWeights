# PT11JO · Englische Anliegen wiedererkennen

[Plan und Datennachweis](PT11JO_PLAN.md) · [Lernverfahren](../src/vibeweights/intent11jo.py) · [Versuch](../scripts/intent11jo.py) · [Einsatz](../src/vibeweights/portable11jo.py) · [Archiv](evidence/pt11/transfer11ji/jo.json) · [Nachrechnung](evidence/pt11/transfer11ji/verify_jo.py) · [Änderungen](evidence/pt11/transfer11ji/report_jo.py)

**Alle vertauschten Gewichtszeilen nach weiterem Unterricht korrekt zugeordnet. Trotzdem liegt eine ausschließlich lokal gelernte Regression um 218 Treffer vorn.** Der einfache Schwerpunkt pro Klasse ist hier die wichtigere Grenze als die Fähigkeit, gemeldete Klassenplätze zu berichtigen. Das führte zu [JS](PT11JS_RESULTS.md).

## JO.1–6 · Klassen und Überlappungen

CLINC150 von Larson et al., 2019. 150 englische Einzelanliegen, gleichzeitig angeboten, ohne Themenkennung der zu prüfenden Anfrage. Gemeinsame Kodierung mit 2.048 Fächern für Wörter und Zeichentrigramme. Die Merkmale sind für die englische Aufgabe vorgegeben. Mehrere Wortfolgen können dieselben Vektoren liefern. Bei einer Gegenprüfung des JQ-Eingangs vor der ersten JO-Auswertung fiel diese Wiederholung auf. Die [Ergänzung](https://github.com/Griggelor/VibeWeights/commit/e3ecf20190645ba0b301ff6803137c067ef9fa71) legt den zusätzlichen Ausschluss vorab fest. Von 1.200 reservierten Prüfpositionen entfielen zehn mit Trainings-, vier mit Validierungs- und vier mit früherer Prüfentsprechung. Es bleiben 1.182 Anfragen und 14.859 verschiedene Trainingsvektoren. Alle ausgeschlossenen Positionen betrafen dieselbe Klasse wie ihr früheres Gegenstück. Die anderen Versuche auf dem Bestand haben getrennte Prüfpositionen und eigene Ausschlussdiagnosen. Die spätere [gemeinsame Kontrolle](COURSE11JI.md#eingaben-und-unabhängigkeit) findet eine Vektorübereinstimmung mit JP.

Vier Schulen 27800–27803 mit je zweimal 32 fremden Beispielen und zuerst acht, später 24 eigenen je Klasse. Je Quelle 150 normierte Gewichtssummen aus je 32 Antworten. In einer Störlage pro Thema sieben der 15 Klassen zyklisch verschoben, in der anderen alle 15. Nur die Auswertung hat die Störkarte. Die Reihenfolge der Klassen ist im ungestörten Fall identisch. Derselbe Unterricht und dieselben Prüfanfragen innerhalb der Vergleiche.

## JO.7–14 · Zuordnung und Wirkung

Gegenseitig eindeutige beste Entsprechungen zuerst übernehmen. Unbelegte Ziele dürfen anschließend ihren gemeldeten Platz beanspruchen, sofern dieser noch frei ist. Fehlende Beiträge bleiben leer. Der Empfänger führt die zugeordneten Richtungen und seine eigene Richtung in einer normierten neuen Zeile je Klasse zusammen. Vor der Revision korrekte Zuordnungen von je 1.200 möglichen über vier Schulen und zwei Geber in den drei Lagen 1.200, 1.195 und 1.189. Rest unbesetzt. Nach Revision je 1.200. Der Kopf umfasst 1.228.812 Bytes als JO-Paket. Die Kosten der separaten Quellen für eine spätere Revision bleiben bestehen.

| Treffer von 4.728 Anwendungen | Unverändert | Sieben vertauscht | Alle vertauscht |
|---|---:|---:|---:|
| Eigener Schwerpunkt vor Revision | 2.920 | 2.920 | 2.920 |
| Neue Zuordnung vor Revision | 3.408 | 3.402 | 3.394 |
| Lokale Regression vor Revision | 3.451 | 3.451 | 3.451 |
| Eigener Schwerpunkt nach Revision | 3.274 | 3.274 | 3.274 |
| Gemeldete Reihenfolge, gleiche Gewichte | 3.456 | 2.827 | 1.021 |
| Neue Zuordnung | 3.456 | 3.456 | 3.456 |
| Eingefrorene erste Zuordnung | 3.456 | 3.453 | 3.448 |
| Gierige eindeutige Paarung | 3.456 | 3.456 | 3.456 |
| Freie beste Zeile | 3.456 | 3.456 | 3.456 |
| Gemeinsamer Schwerpunkt mit allen Rohbeispielen | 3.466 | 3.466 | 3.466 |
| Lokale Regression | 3.674 | 3.674 | 3.674 |

Mit vollständiger Vertauschung ändern sich nach Revision gegenüber unkontrollierter gleicher Mischung 3.605 Antworten. 2.547 neu richtige und 112 zerstörte Treffer. Gegenüber dem eigenen Schwerpunkt sind es 302 gewonnene und 120 verlorene. Gegen die lokale Regression 356 und 574. Nach dem Entzug des ersten Beitrags bleiben 3.413, nach beiden 3.274. Die gleichen Antworten in den drei Lagen beruhen auf demselben rekonstruierten Modell.

## JO.15–16 · Grenzen und Prüfung

Die Hauptbedingung scheitert an mehreren Kontrollen. Keine freie Sprachgenerierung, unbekannte Klassen oder beliebigen fremden Repräsentationen. Die Aufgabe liefert dem Empfänger eigene beschriftete Beispiele jeder Klasse. 2.400 eigene Vorhersagen je Lage und Schule vor der zweiten Unterrichtsphase. Der getrennte Einsatzprozess arbeitet allein mit Klassifikator und unbeschrifteten Eingängen. Keine Übernahme der Quellenbeispiele in den Einsatzkopf. Das gewährleistet keine Vertraulichkeit.

[Tests](../tests/test_intent11jo.py) · [Unabhängige Proben](../tests/test_verify11jo.py). 37,067 und 42,724 s mit geänderter Laufzeitkonfiguration, bytegleich. Zweite Berechnung aus beiden Originaldateien in 33,774 s, zwölf Veränderungen am vollständigen Protokoll erkannt. GitHub-Prüfung und Quellen im [Gesamtnachweis](COURSE11JI.md).
