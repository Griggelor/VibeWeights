# PT11BX · Bewerten, gemeinsam speichern und erst dann ausführen

[Vorabplan](PT11BX_PLAN.md) · [Journal](../src/vibeweights/journal11bx.py) · [Auswahl](../src/vibeweights/dispatch11bx.py) · [Messung](../scripts/receipt11bx.py) · [Ergebnisse](evidence/pt11/receipt11bx/receipt.json) · [Nachbau](COURSE11BX.md)

**Elf Übernahmen brachten 83 zusätzliche richtige Antworten auf 8.000 Zielfällen. Alle elf ließen sich nach weiterem Lernen und einem Neustart selektiv zurücknehmen.** Die Gewichte samt Prüfung entsprachen danach dem unabhängig gebauten A1+C+B. Alle 40 absichtlich falsch zugeordneten Ausgänge mit formal passender Prüfung wurden zurückgewiesen. Die Aufnahmeprüfung ist konservativ. Ein erzwungener Wechsel hätte auf A netto 215 richtige Antworten zusätzlich gebracht. Das entgangene Potenzial von 132 Treffern bleibt eine offene Aufgabe.

## Zwei verschiedene Messungen

Ein eingefrorener Gründer hat drei alte Stimmen. A1 lernt 40 Aufnahmen. C kommt hinzu. A2 entsteht beim Spender durch 160 weitere beschriftete Übungen. Gate und Distanzfilter nutzen dieselben Merkmale wie in [BW](PT11BW_RESULTS.md) einschließlich unbeschrifteter A-Aufnahmen vor dem Update. Beim Empfänger dienen 60 getrennte, lokal beschriftete Aufnahmen als Vergleich, 250 bisherige und 60 von C als Reserve. A1 muss mindestens zwei Treffer gegenüber Abschalten beitragen, A2 mindestens zwei weitere. Jede geänderte Ziffer auf der Reserve verhindert die Aufnahme. B tritt erst danach auf. Die sechs Stimmen wurden mehrfach aufgeteilt. Die Ergebnisse sind keine unabhängige Bestätigung mit fremden Personen.

| Messung mit echtem Journal | 27780–27799 | 77780–77799 |
|---|---:|---:|
| A1 erfüllt den Nutzenvergleich | 18/20 | 16/20 |
| A2 angenommen | 5/20 | 6/20 |
| A richtig bei Behalten / allen Wechseln / nach Prüfung | 3.464 / 3.597 / 3.503 | 3.496 / 3.578 / 3.540 |
| A gewonnen / verloren nach Prüfung | 47 / 8 | 58 / 14 |
| Andere Stimmen nach B, frühere Treffer verloren gegenüber A1+C+B | 0 | 0 |
| Auf noch unbekanntem B gegenüber Gründer verlorene Treffer | 7/4.000 | 3/4.000 |

Die letzte Zeile ist eine gesonderte Zwischenmessung vor dem Lernen von B. Eine dieser Zahlen unterscheidet sich vom erzwungenen Wechsel in BW. Im JSON enthält jede Gruppe in `outcome` der Reihe nach richtige Antworten bei A1, erzwungenem A2 und geprüfter Wahl sowie Gewinne und Verluste der geprüften Wahl gegenüber A1. Die Kontrollen bei absichtlich falschen Angeboten verwenden um eine Spalte versetzte Ausgänge mit entsprechend versetztem Bias. Eine Ablehnung kann auch am fehlenden Nutzen von A1 liegen.

## Dauerhafte Revision

Das lokale SQLite-Journal verbindet VWH1-Kopf und VWT1-Entscheidung mit Platz, Quelle, Vorgeschichte und einer eigenen Journalidentität. Vor dem Schreiben wird der vollständige Ausgangsstand nochmals unter Schreibsperre geprüft. Gewichte, Detektor und neuer Endverweis werden zusammen übernommen oder gemeinsam verworfen. Ein neuer Prozess liest das Journal, vergleicht Besitzer und Ausgabe und nimmt nur den freigegebenen Wechsel auf A zurück. Auch B und C werden bytegenau verglichen. Das Journal beanspruchte nach der Prüfung 61.440 oder 86.016 Byte. Die ausführbare Fassung mit drei geprüften Köpfen benötigt 50.159 Byte.

Die [Journaltests](../tests/test_journal11bx.py) prüfen konkurrierende Autoren, Prozessabbruch, manipulierte Prüfung, falsche Basis und Vorgänger, wiederholte oder überlappende Lieferungen und punktuelle Rücknahme. Bei einer Fehlerinjektion änderte sich die Herkunft nach der Prüfung. Die Endkontrolle vergleicht nun auch den erwarteten Revisionstoken. Das Journal setzt eine vertrauenswürdige lokale Datei voraus. Es erkennt keinen vollständigen Austausch gegen eine gültige frühere Kopie. Herkunft ist eine lokale Angabe. Kern und Profil waren synthetische Marker. Abhängige Gruppen und persönliche Studio-Daten gehören nicht zu diesem Versuch.

## Aufwand bei gleicher Entscheidung

Für den Zeitvergleich dieselben 40 **vorgegebenen** A2+C+B-Fassungen wie in BW, unabhängig von der Annahme im Journal. Beide Ausweichregeln ergaben jeweils 36.000 identische Besitzer und 360.000 bytegleiche Wahrscheinlichkeiten. Auch im Journalpfad vor und nach Aufnahme von B war die maximale Abweichung null. Modell und Wiederherstellung wurden mit den hinterlegten BW-Prüfsummen verglichen.

| Median der Prozess-CPU pro 900 Fälle | 27780 | 77780 |
|---|---:|---:|
| BO ohne Distanzprüfung | 3,14 ms | 3,19 ms |
| BW mit Prüfung | 19,91 ms | 19,92 ms |
| BX mit derselben Prüfung | 3,93 ms | 4,10 ms |
| Faktor BW geteilt durch BX | 5,06 | 4,85 |

Pro Modell ein Warmlauf, anschließend sechs Läufe mit wechselnder Reihenfolge, Median je Aufteilung und danach Median der 20 Werte. Linux, EPYC 9V74, ein BLAS-Thread. Laden, Prüfung der Revision, Datenbank und Training liegen außerhalb der Zeitmessung. BO bleibt schneller und verwendet eine andere Entscheidung. Keine Übertragung der Zeitwerte auf ein LLM oder die Ziel-APU.

**Warum Leerzeilen nötig sind.** BX berechnet die gemeinsame verborgene Schicht einmal, wählt erst den zuständigen Kopf und gibt nur ihm die Merkmale. Die BLAS-Bibliothek summiert an unvollständigen Blockrändern anders. In [der ersten GitHub-Prüfung](https://github.com/Griggelor/VibeWeights/actions/runs/52023239299) wichen 19 von 990 Werten um bis zu 2,98 × 10⁻⁸ ab. Unter Haswell lokal reproduziert. Das Einfügen einer einzelnen Leerzeile reichte nicht. Die Endfassung bewahrt auch die ursprüngliche Blockgröße und Zeilenposition. Ungenutzte Plätze werden als Nullen mitmultipliziert. Es erfolgen weder ein fremder Eingabedurchlauf noch eine Wahrscheinlichkeitsberechnung für diese Plätze. [Tests für Auswahl und Blockgrenzen](../tests/test_dispatch11bx.py) verlangen weiterhin exakte Gleichheit.
