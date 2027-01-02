# PT12N43 · Vorprüfung der echten Wirtsaufnahmen

2. Januar 2027 · [Herkunft der Messwerte](PT12N_RESULTS.md) · [Vorherige Entwicklung](PT12N35_RESULTS.md) · [Prüfprogramm](PT12N43_COVERAGE.py)

**Bereits prüfbar.** Die acht Messdateien zu Qwen3, Phi, Granite und Gemma stimmen mit den archivierten Prüfsummen und den rekonstruierten Fragenlisten überein. Je Wirt liegen für acht Schalteraufgaben 192 und für vier Baumaufgaben 96 Logitdifferenzen B minus A vor. Zusammen 1.152 Werte für 288 unterschiedliche Prompts. 864 zusätzliche Projektionsvektoren gehören zu Qwen3, Phi und Granite. Die Auswertung hat keine richtigen Lösungen gelesen. Positive Differenzen gelten als Stimme für B, negative als Stimme für A. Keine Differenz war null.

| Serie | Alle gleich | Drei zu eins | Zwei zu zwei | Summe |
|---|---:|---:|---:|---:|
| Schalter | 9 | 116 | 67 | 192 |
| Bäume | 24 | 33 | 39 | 96 |
| Zusammen | 33 | 149 | 106 | 288 |

| Wirt | Stimmen für B bei Schaltern | Aufgaben mit konstanter Stimme von 8 | Stimmen für B bei Bäumen | Aufgaben mit konstanter Stimme von 4 |
|---|---:|---:|---:|---:|
| Qwen3 | 80 | 5 | 17 | 3 |
| Phi | 192 | 8 | 72 | 4 |
| Granite | 145 | 6 | 48 | 4 |
| Gemma | 13 | 3 | 26 | 1 |

Bei 34 von 48 Kombinationen aus Wirt und Aufgabe wechselt das Vorzeichen über die 24 Eingaben kein einziges Mal. Die Stärke des Signals kann sich dennoch verändern. Die bereits dokumentierte einseitige Stimmabgabe von Phi wurde reproduziert. Das ist keine Rangliste. Widerspruch, gemeinsame Fehlannahmen und die tatsächliche Nützlichkeit des Unterrichts sind zu unterscheiden. Ein unabhängiger Prüfer bleibt erforderlich.

**Grenze des Archivs.** Je Aufgabe haben alle vier Wirte dieselben 24 Eingaben gesehen. Für die separaten acht Kontroll- und 32 Schlussmuster je Aufgabe fehlen Wirtsaufnahmen. Kontrollurteile können vom unabhängigen Prüfer kommen. Dieser darf keine Wirtsantworten ersetzen. Die Aufnahmen enthalten keine Antworten auf die frei gewählten Zahlenpaare aus N42. Selbst ein positives Ergebnis auf dem Archiv würde weiterhin eine neue, vorher festgelegte Serie mit bislang unbekannten Aufgaben benötigen.

**Folgerung für N43.** Die Auswahl und den Verzicht auf eine Übernahme zunächst auf die bestehende Sechs-Bit-Darstellung von PT12N übertragen. Den bisherigen Schüler als geschützte Alternative erhalten. Anonymisierte Wirte nur auf tatsächlich archivierten Fragen abrufen. Den Informationswert einer weiteren Wirtsantwort gegen eine eigenständige Gegenfrage messen. Abhängigkeit von der Reihenfolge, Enthaltungen, Erhalt alter Antworten und nach Neustart verfügbare neue Treffer ausweisen. Die Begrenzung auf 24 mögliche Wirtsfragen stammt aus dem Archiv. Die neuen Ansätze brauchen einen Vergleich mit den bisherigen Korrelations- und Verzweigungsvarianten, dem besten Einzelwirt und reinem Eigenunterricht. Der Wirtswechselversuch selbst bleibt offen.

Nachbau ab Projektstamm mit Python 3.12 und `python -I -S -B -W error docs/PT12N43_COVERAGE.py`.
