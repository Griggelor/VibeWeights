# PT05 · Welche zwei Schritte gehören zusammen?

20. Dezember 2026 · [Versuchsplan](PT05_DESIGN.md) · [Unabhängige Prüfung](PT05_PROTOCOL.md) · [Bedienung](PT05_START.txt) · [Entwicklung](ACTIVE_ROADMAP.md)

**Ergebnis.** Ein bestätigtes Beispiel kann die Auswahl von zwei Relationen für neue Objekte bestimmen. Auch zwei Beispiele mit je zwei möglichen Wegen reichen zusammen aus, wenn sie genau einen Weg gemeinsam haben. Vier Möglichkeiten, zwei Schritte, die Typen und die Art des Vergleichs sind fest programmiert. Die Auswahl innerhalb dieser Menge erfolgt aus den Daten. Im PT04-Versuch war sie fest. Der Versuch sagt nichts über die freie Generierung in Phi aus.

## Was geschieht beim Lernen?

Pro Welt kann es eine gemeinsame Paketregel und eine gemeinsame Tierregel geben. Zeichen oder Farbe trifft auf Standard- oder Expressversand. Futter oder Spielzeug trifft auf Morgen oder Abend. Ein Lehrbeispiel verrät das Ergebnis eines Lehrnamens. Für jeden anderen Namen sind nur die Teilfakten bekannt.

1. Der Dialog bildet Vorschläge und übernimmt sie erst nach Ja. Für acht Faktarten und zwei Arten von Beispielen werden getrennte lineare PT04-Speicher mit je 64 Adressen verwendet. Der bisherige innere Adresstyp ist konstant. Die äußere Bank trennt die Rollen.
2. Nach einer Änderung wertet der Experte alle vier Pfade der Lehrnamen erneut aus. Ein vollständiges Beispiel stimmt für alle Pfade, deren Ausgabe passt. Fehlende Alternativen dürfen keine Entscheidung durch Ausschluss erzwingen. Je Domäne bildet die Auswahlmatrix sechs Zeilen über Walsh-Codes für die Welten ab. Die ersten beiden zählen Beispiele und unvollständige Beispiele, die übrigen vier zählen Übereinstimmungen. Eine Zeile akkumuliert die Codes aller zutreffenden Beispiele. Skalarprodukt mit dem Weltcode geteilt durch 64 ergibt die Zahl im jeweiligen Kontext.
3. Nur bei vollständigem Unterricht und genau einem Pfad mit voller Zustimmung wird die Frage beantwortet. Unvollständige Beispiele, fehlende Teilfakten, Widerspruch und Mehrdeutigkeit führen zu einer Enthaltung. Die Erklärung nennt die Schritte oder den fehlenden Teil. Eine Programmprüfung zeichnet bei einer normalen abgeleiteten Antwort nur die beiden ausgewählten Faktenzugriffe auf. Lehrbeispiele werden zum erneuten Lernen und zur Konsistenzprüfung beim Laden behalten.
4. Eine Korrektur des Lehrnamens ersetzt sein Beispiel. Andere Lehrnamen wirken zusätzlich. Geänderte Teilfakten können dadurch die Wahl für eine ganze Welt ändern. Der Dialog zeigt die Folge vor der Bestätigung. Nach dem Laden werden die abgeleiteten Matrizen aus den Bankdaten neu berechnet und bytegenau mit dem gespeicherten Zustand verglichen. Eine Prüfsumme schützt vor versehentlicher Beschädigung. Sie beweist keine Urheberschaft.

Die Aktualisierung ist eine analytische Berechnung mit exakten Zählern und einer expliziten Schnittmenge. Keine Optimierung durch Gradienten, kein offener Suchraum, keine Einbindung in die Population.

## Messergebnisse

Der [Plan im Vorabcommit](https://github.com/Griggelor/VibeWeights/commit/669ba9a5c9bb626143dd4c182a3e90714c56d888) steht vor der [Erstimplementierung](https://github.com/Griggelor/VibeWeights/commit/da5bc83638be60b8c12e7ceef818dfc76c7e86e0). Die erste Prüfung verwendete für die vier Zustände derselben Domäne jeweils dieselbe Welt Nord in getrennten Dateien, um das Weltwort als Antwortsignal auszuschließen. Die zweite Prüfung belegt mehrere Welten gemeinsam.

| [Erster CLI-Lauf](evidence/pt05/first.json) | Beobachtung |
|---|---|
| Paket Lena, nur Miras Lehrantwort ändert sich | Kiel, Dresden, Bremen, Essen. 4 von 4 |
| Tier Lotta, nur Finas Lehrantwort ändert sich | Eva, Gerd, Hanna, Ida. 4 von 4 |
| PT04 mit jeweils erster Beziehung beider Stufen | 1 von 4 pro Aufgabe. Bei Tier wurde die Struktur explizit in Paketrollen umbenannt |
| Kein Beispiel, Mehrdeutigkeit, fehlende Teilregel, mehrdeutige Korrektur, Widerruf von Beispiel oder Teilregel | 12 von 12 erforderlichen Enthaltungen |
| Eindeutige Korrektur | Beide neuen Antworten korrekt |

48 erfolgreiche Prozesse umfassen 24 Lern- und 24 Abfragesitzungen einschließlich zweier PT04-Projektionen. Die acht Auswahlentscheidungen betreffen zwei neue Namen. Die Prüfungen zählen keine 48 unabhängigen neuen Aufgaben. Die jeweiligen Lehrdialoge sind mit Hash und Zugzahl dokumentiert. Alle Abfrageergebnisse sind direkt einsehbar.

**[Ergänzung mit zwei mehrdeutigen Beispielen](evidence/pt05/cross.json).** Ein Modell enthält 336 Basisfakten. Zwölf neue Namen werden für jede Kombination aus Nord und Süd sowie Paket und Tier wiederverwendet. Alphabetische Kunstwörter verhindern eine Abhängigkeit von Ortswissen. Die vier Kandidaten jedes Testnamens unterscheiden sich. Dasselbe Faktenmaterial gilt in beiden Welten. Die vier Kontexte verlangen vier verschiedene Ketten. Die Beispiele bestimmen je eine Achse der Auswahl.

| Stand nach Neustart | Korrekte Antworten mit Ziel | Korrekte Enthaltungen |
|---|---:|---:|
| Erstes mehrdeutiges Beispiel | 0 | 48 |
| Beide Beispiele zusammen | 48 | 0 |
| Ein Beispiel für Pakete in Nord widerrufen | 36 | 12 |
| Beispiel wiederhergestellt und zusätzliches widersprechendes Beispiel | 36 | 12 |
| Widerspruch widerrufen | 48 | 0 |
| Einzelne Teilregel eines Prüfobjekts widerrufen | 47 | 1 |

Je Reihenfolge wurden 288 Antworten einschließlich Enthaltungen geprüft. In umgekehrter Reihenfolge waren alle Antworten identisch. 576 von 576 Vergleichen sind wiederholte Prüfungen derselben 48 Kombinationen. Bei Eingangs- oder Formatfehlern bricht die Nachrechnung ab. Die Prüfung umfasst auch die Rückkehr zum vorherigen Verhalten nach einem Widerruf.

## Portable Auslieferung

Der [erste Windows-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50626030371) baute und entpackte das Paket in einen Pfad mit Umlaut und Leerzeichen. Der Prozess suchte ausschließlich im Windows-Systemordner. Die tatsächlich gestartete Laufzeit stammte aus dem ZIP. Lernen, Neustart, unveränderter privater Stand nach Demo, Selbsttest und separate PT04-Übung bestanden. [Laufbericht](evidence/pt05/windows.txt) und [offizielle CPython-Quelle](https://www.python.org/downloads/release/python-31411/). Die SHA-256 des inneren PT05-ZIPs ist `cd951fa198b863d9e3ffb58d765451a4e8eba60c6d06aaafeb7aae31bdf21989`. Das äußere Actions-Archiv enthält zusätzlich den Laufbericht. Der eingebettete Interpreter ist x64. Keine Aussage zur physischen Zielhardware.

Im persönlichen Modus wird jede Bestätigung vor ihrer Quittierung in eine neue temporäre Datei geschrieben und nach Prüfung per Dateiersetzung aktiv. Eine Betriebssystemsperre verhindert parallele schreibende Instanzen im selben lokalen Ordner. Simulierte fehlgeschlagene Ersetzung und beschädigte Datei sind getestet. Dies garantiert keine Stromausfallsicherheit für beliebige Dateisysteme. Das Modell enthält private Namen und ist unverschlüsselt. Frühere Kopien bleiben nach Widerruf erhalten. Keine automatische Übernahme von PT04-Dateien oder Journalen.

## Nachrechnen

```sh
python scripts/trial_links05.py
python scripts/cross_links05.py
python -m pytest -q tests/test_link_de.py tests/test_trial_links05.py tests/test_link_weights.py tests/test_portable05.py
```

Der ursprüngliche portable Bau liegt auf dem oben verlinkten Erstcommit. Die Messdaten sind ausschließlich synthetisch und bleiben unverändert. Der nächste Schritt ist die getrennte Prüfung des deutschen Dialogs und seiner Rückfragen.
