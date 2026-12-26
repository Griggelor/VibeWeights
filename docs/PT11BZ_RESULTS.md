# PT11BZ und PT11CA · Was bleibt von einem Fakt nach einem Eingriff?

**Weniger richtige Faktenantworten können ein beschädigter Ausgabepfad sein.** Im kleinen Netz ließen sich bereits gelernte Zuordnungen gezielt verändern. Eine Löschung des ursprünglichen Wissens konnte keine der untersuchten Auswahlregeln belegen.

[BZ-Plan](PT11BZ_PLAN.md) · [CA-Plan](PT11CA_PLAN.md) · [BZ-Daten](evidence/pt11/separate11bz/separate.json) · [CA-Daten](evidence/pt11/subspace11ca/subspace.json) · [Folgemaßnahmen](PT11CC_RESULTS.md)

## BZ · Eine gemeinsame verborgene Schicht

Der vorhandene [Learner](../src/vibeweights/campus11au.py) lernt 96 Objektkennungen mit je einer von vier zufällig zugewiesenen Startpositionen. Zwei Verschiebungen bestimmen die Endposition. Bei einer vorgegebenen Startposition hat diese Vorrang vor dem gespeicherten Wert. Beide Aufgaben nutzen 128 gemeinsame tanh-Einheiten und vier Ausgänge. Pro Objekt bleibt eine widersprechende Position mit allen 16 Schrittpaaren unbekannt. Pro Start 6.144 Trainingsbeispiele, 96 Epochen, Stapel von 256. [Versuch](../scripts/separate11bz.py) · [Eingriffe](../src/vibeweights/separate11bz.py) · [Kontrollen](../tests/test_separate11bz.py)

Die [Auswahl](../src/vibeweights/separate11bz.py) vergleicht die Varianz beim Wechsel des Objekts mit der Varianz beim Wechsel der ausdrücklichen Angabe. Das ergibt eine **Präferenz**, keinen kausalen Wirkungsnachweis. Einheiten werden samt beiden Anschlussseiten und Bias entfernt. Alle 300 Wiedereinsetzungen ergaben wieder die exakten Ausgangsgewichte. Der lokale Versuch verwendet dafür die jeweils passenden Teilstücke. Sie sind kein externes Importformat.

| Eingriff | Abruf / 15.360 | Widerspruch / 15.360 | Lineare Sonde / 960 |
|---|---:|---:|---:|
| Vollständig | 15.360 / 15.360 | 15.360 / 15.360 | 960 / 960 |
| 32 nach Abrufpräferenz entfernt | 14.932 / 14.643 | 15.011 / 14.949 | 960 / 960 |
| 32 zufällig entfernt | 12.842 / 12.259 | 14.243 / 13.562 | 960 / 960 |
| 32 nach Ausgangsstärke entfernt | 3.827 / 4.081 | 4.125 / 4.426 | 944 / 956 |
| 64 nach Abrufpräferenz entfernt | 8.894 / 8.833 | 10.002 / 10.225 | 960 / 960 |
| Objektkennung vor dem Netz gesperrt | 3.840 / 3.840 | 15.360 / 15.360 | 240 / 240 |

Zahlenpaare stehen für zwei Reihen mit je zehn Starts. Abruf ist die Anwendung bereits gelernter Fälle. Die Sonde liest bei Schritt null mit einer separaten linearen Regression die ursprüngliche Eigenschaft. Vier ausgeglichene Teilmengen von Objekten werden abwechselnd vom Sondenfit ausgeschlossen. Das Ausgangsnetz selbst hat alle Objekte gelernt. Mit gesperrter Kennung bleiben die Gewichte bestehen. 25 % Treffer bedeuten daher selbst in dieser besonders klaren Kontrolle kein Löschen. Das Netz muss eine der vier Antworten wählen und kennt keine Enthaltung.

**Grenze des Regeltests.** Die vollständigen Widerspruchseingaben fehlen beim Lernen. Alle 64 Kombinationen ohne Objektkennung kommen aber vor. Eine Tabelle erreicht dort 100 %. Das ist ein Test auf Vorrang einer Angabe bei einem anderen Objekt. [CB](PT11CB_RESULTS.md) prüft unbekannte Folgen.

## CA · Über viele Einheiten verteilte Richtungen

Alle 20 BZ-Modelle wurden anhand ihrer Prüfsummen erneut aufgebaut. Je Modell 48 Objekte zur Kalibrierung, 48 getrennt zur Auswertung. Bei gleichem Auftrag werden die Unterschiede der inneren Signale vor der tanh-Funktion durch drei Hauptkomponenten beschrieben. Der Rang drei wurde passend zu den vier Eigenschaften vorgegeben. Die geschützte Variante liest diese Koordinaten so aus, dass Änderungen der Rechenschritte und der mitgelieferten Angabe bei der Ermittlung des Korrekturbetrags ausgeblendet sind. Die Änderung selbst wird in die ursprünglichen Richtungen geschrieben. Matrix und Bias der ersten Schicht ändern sich dauerhaft. Der resultierende Versuch benötigt im Vorhersagepfad weder Zuordnungstabelle noch Spender. [Verfahren](../src/vibeweights/subspace11ca.py) · [Versuch](../scripts/subspace11ca.py) · [Tests](../tests/test_subspace11ca.py)

| Eingriff | Richtige Abrufe gemäß jeweiligem Ziel / 7.680 | Richtige Widerspruchsantworten / 7.680 |
|---|---:|---:|
| Richtungen orthogonal entfernt, Ziel alte Welt | 1.951 / 1.950 | 1.770 / 1.777 |
| Geschützt entfernt, Ziel alte Welt | 4.350 / 4.229 | 7.680 / 7.680 |
| Paare für die nächste Position, orthogonal | 4.012 / 4.095 | 426 / 399 |
| Paare für die nächste Position, geschützt | 7.400 / 7.476 | 7.680 / 7.680 |
| Paare für die vorherige Position, geschützt | 7.424 / 7.468 | 7.680 / 7.680 |
| Zufällige Richtungen, Ziel nächste Position | 38 / 39 | 7.533 / 7.627 |
| Zufällig gepaarte Ziele, geschützt, Ziel nächste Position | 1.538 / 1.504 | 7.680 / 7.680 |

Bei Entfernung sind höchstens 30 % Abruf und höchstens 35 % Sondentreffer gefordert. Geschützt blieben 346 und 355 von je 480 Eigenschaften linear lesbar. Damit scheitert die Trennung. Bei der Änderung gaben 48 Paare pro Netz die gewünschte Beziehung vor. In beiden Richtungen wurden die geforderten 90 % erreicht. 5.120 von 5.120 Fällen je Reihe mit einer Angabe, die auch dem neuen Wert widerspricht, bestanden im Vorwärtsversuch. Die Sonde blieb nach der Neuzuordnung bei 480 von 480. Bei einer umkehrbaren Zuordnung können auch die neuen Werte die alten verraten. Die Sonde beweist daher keine unabhängige zweite Kopie.

Die unabhängige Gegenrechnung bestätigte alle 20 Ausgangsprüfsummen und die Hauptzahlen. Eine zusätzliche Prüfung bereits bekannter Angaben fand bei der Rückwärtsänderung einen Fehler unter 46.080 Fällen. Bei unsortierten Objekten lieferte eine frühe Paarungsroutine nur 6 von 48 korrekten Partnern. Die Messdaten waren sortiert. Die korrigierte Zuordnung verwendet die wirkliche Klasse jeder Quellzeile und reproduziert die Ausgangszahlen. Die Folgestudie prüft alle Permutationen, weil eine allgemeine Drehung um eins die erste Beobachtung ebenfalls erklären könnte.
