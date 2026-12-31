# PT11JX · Seltene Gewichtsbeiträge einzeln prüfen

[Vorabplan](PT11JX_PLAN.md) · [Festlegung](https://github.com/Griggelor/VibeWeights/commit/97220695970921d283084b9cdea43308fe15ecc2) · [Lernregel](../src/vibeweights/confirm11jx.py) · [Versuch](../scripts/confirm11jx.py) · [Messdaten](evidence/pt11/transfer11ji/jx.json) · [Auswertung](evidence/pt11/transfer11ji/report_jx.py) · [Nachrechnung](evidence/pt11/transfer11ji/verify_jx.py) · [Tests](../tests/test_confirm11jx.py)

**15 passende Anliegen je Geber reichen in diesem Versuch für einen kleinen Nettogewinn. Das vollständige Schutzziel ist verfehlt.** Bei 15 gemeinsamen Anliegen gewinnt die Prüfung mit zwei Hälften vier Treffer gegen lokal. Bei vollständig fremden Angeboten verliert sie sechs. Auch mit zwei getrennten Gruppen eigener Beobachtungen kann ein Empfänger verwandte fremde Aufgaben für die eigenen halten. Keine Aktivierung.

## JX.1–4 · Verbleibende Reserve

Die offizielle Validierung von CLINC150 enthält nach der bisherigen Tokenbereinigung 584 Anfragen ab Position 16 je Klasse. Vier stimmen mit Trainingsvektoren, eine mit einem Testvektor und eine mit der früheren Validierung überein. Eine weitere wiederholt einen zuvor aufgenommenen Reservevektor. Kein weiterer Ausschluss durch Banking oder unbekannte Anfragen. Es bleiben 577 verschiedene Anfragen. 135 Klassen haben vier Fälle, elf haben drei, zwei haben zwei. Für die Klassen 128 und 130 in nullbasierter Reihenfolge bleibt kein Prüffall. Alle 150 Ausgabezeilen konkurrieren bei jeder Antwort. Vier Auslosungen 27848–27851 teilen diese Prüfung. Es handelt sich um bislang unbewertete Validierungspositionen in der bekannten Sammlung.

Jeweils zwei Geber mit zehn Anfragen pro Klasse, Empfänger mit zwölf. Wie in [JW](PT11JW_RESULTS.md) fremde Gewichtszeilen aus Banking77 und bei Bedarf Leerstellen. In der Zusatzlage bleibt neben der einen passenden Richtung ausschließlich freier Platz. Zwei eingehende Köpfe mit je 150 × 2.048 Komponenten kosten im binären JO-Format zusammen 2.457.624 Bytes einschließlich Leerstellen. Der Einsatzkopf kostet 1.228.812 Bytes. Diese Rechnung umfasst weder die getrennt aufbewahrten Quellen noch den Aufwand der lokalen Anpassung. Die lokale Kontrolle braucht keine Quellen.

## JX.5–9 · Zwei Prüfungen für jede vorgeschlagene Zeile

Zunächst die Zuordnung aus [JU](PT11JU_RESULTS.md) allein aus lokalen Beispielen und fremden Gewichten bestimmen. In der Hauptvariante müssen zwei Gruppen von sechs eigenen Beispielen pro Klasse der fremden Zeile denselben, eindeutig besten positiven Klassentreffer bescheinigen. Die Gruppen teilen keine Beispiele. Die vorangehende Auswahl verwendet jedoch beide Gruppen. Eine unabhängige statistische Bestätigung ist damit nicht gegeben. Die ungeteilte Variante beurteilt alle zwölf gemeinsam. Die strengere Kontrolle verlangt zusätzlich, dass die eigene Klasse in beiden Hälften genau diese fremde Zeile am besten bewertet.

| Richtige Antworten von 2.308 | Alle 150 | 75 | 15 | Eine mit fremden Zeilen | Keine | Eine allein |
|---|---:|---:|---:|---:|---:|---:|
| Lokal | 1.778 | 1.778 | 1.778 | 1.778 | 1.778 | 1.778 |
| JU ohne Zusatzfilter | 1.845 | 1.823 | 1.773 | 1.767 | 1.764 | 1.781 |
| JW mindestens ein Viertel | 1.845 | 1.823 | 1.778 | 1.778 | 1.778 | 1.778 |
| JW adaptiv | 1.845 | 1.823 | 1.773 | 1.775 | 1.774 | 1.778 |
| Gemeinsame Prüfung | 1.846 | 1.827 | 1.775 | 1.768 | 1.765 | 1.781 |
| Zwei Hälften | 1.842 | 1.822 | 1.782 | 1.775 | 1.772 | 1.781 |
| Zusätzlich gegenseitig | 1.832 | 1.818 | 1.783 | 1.775 | 1.772 | 1.781 |
| Wahre Zuordnung | 1.850 | 1.839 | 1.793 | 1.781 | 1.778 | 1.781 |
| Zwei Hälften nach Entzug eines Gebers | 1.814 | 1.792 | 1.775 | 1.780 | 1.778 | 1.780 |

Der vollständige Entzug stellt in allen 24 Schullagen den jeweiligen lokalen Kopf exakt wieder her. Die 72 für Hauptweg, Einzel- und Gesamtentzug erzeugten Köpfe liefern im getrennten Prozess dieselben Antworten. Beim einen isolierten Beitrag treffen alle acht vorgeschlagenen Zuordnungen die richtige Klasse. Mit derselben einen passenden Zeile unter fremden Beiträgen sind auch alle acht richtigen dabei, zusätzlich werden aber 53 falsche Beiträge angenommen. Der Schutz einer ganzen Quelle kann diesen Unterschied nicht aus der Anzahl passender Fähigkeiten allein herleiten.

## JX.10–11 · Preis zusätzlicher Fehler

| Passende je Geber | Richtig übernommen / möglich | Falsch übernommen | Verbessert | Verschlechtert | Saldo einfach | Doppelte Kosten | Vierfache Kosten |
|---|---:|---:|---:|---:|---:|---:|---:|
| 150 | 1.127 / 1.200 | 0 | 140 | 76 | +64 | −12 | −164 |
| 75 | 556 / 600 | 33 | 118 | 74 | +44 | −30 | −178 |
| 15 | 114 / 120 | 52 | 32 | 28 | +4 | −24 | −80 |
| Eine mit fremden Zeilen | 8 / 8 | 53 | 6 | 9 | −3 | −12 | −30 |
| Keine | 0 / 0 | 53 | 2 | 8 | −6 | −14 | −30 |
| Eine allein | 8 / 8 | 0 | 4 | 1 | +3 | +2 | 0 |

Bei 15 passenden Zeilen sind die vier Unterschiede zu lokal +4, +3, +2 und −5. Gegen JU und die adaptive JW-Regel gewinnen alle vier Schulen. Gegen die gemeinsame Prüfung drei Siege und ein Gleichstand. Die vorab geforderte Wirkung in diesem Teilfall ist erreicht. Bei 75 gemeinsamen Anliegen gewinnen alle vier gegen lokal. Bei ausschließlich fremden Quellen treten jedoch drei Schulverluste und ein Gleichstand auf. Die strengere Kontrolle behebt dies ebenfalls nicht.

**Eine richtige Zuordnung garantiert keine bessere Entscheidung.** Selbst bei ausschließlich richtigen übernommenen Zeilen und vollständiger Überlappung zerstört das Addieren 76 vorher richtige Antworten. Bei doppeltem Gewicht dieser Verluste ist der Saldo schon hier negativ. Die Kostenwahl ist eine Sensitivitätsprüfung. Ein nächster Versuch sollte den tatsächlichen Nutzen einer Änderung auf zurückgehaltenem Eigenunterricht schätzen und neben der Zuordnung auch ihre Stärke variieren.

## JX.12 · Gegenprüfung

Zehn Tests einschließlich 120 zufälliger Vergleiche mit Python-Ganzzahlen. Sieben von sieben gezielten Abwandlungen erkannt. Eine zunächst unentdeckte Verengung der Summe auf 32 Bit wird jetzt durch virtuelle Wiederholungen geprüft. Die unabhängige Nachrechnung ab den fünf Originaldateien stimmt in allen 84.798 Bytes überein, 81,194 Sekunden. 15 geänderte Felder erkannt. Die beiden lokalen Läufe mit normalem und optimiertem Interpreter ergaben in 178,476 bzw. 136,558 Sekunden bytegleiche Archive. [GitHub-Neuberechnung](https://github.com/Griggelor/VibeWeights/actions/runs/52995918412/job/164089849823) einschließlich byteweisen Vergleichs und separater Lösung. [Nachbau und Grenzen](COURSE11JI.md#nachbau-und-prüfungen).
