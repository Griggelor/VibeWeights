# PT12M5 und PT12N · Was wächst mit vier Wirten?

2. Januar 2027 · [Ausgangspunkt](https://github.com/Griggelor/VibeWeights/commit/f6ac71d015cd320a7cca8361ed5c772aac9b08da) · [Plan](PT12N_PLAN.md) · [Methoden](evidence/pt12/growth/METHODS.md) · [Code und Messdaten](evidence/pt12/growth/)

**Entscheidung.** Den fortsetzbaren privaten Schüler, die getrennten Beiträge und die Verzweigung im Forschungslabor behalten. Keine pauschale Übernahme weiterer Wirte. In keinem der beiden festgelegten Vergleiche mit acht Rückmeldungen übertraf die Vierergruppe den stärksten Einzelwirt. Mehr eigene Gewichte und mehr Treffer im Verlauf sind hier real. Gleichzeitig wächst die Menge an zuverlässigen Antworten, die der Schüler extern erhält. Der direkte Beitrag jedes zusätzlichen Wirts ist damit noch offen.

## Herkunft und Versuch

- [Erste Aufnahme](https://github.com/Griggelor/VibeWeights/actions/runs/53214396039) mit drei erfolgreichen Transformers-Läufen. Für Gemma fehlte in der eingeschränkten Pfadsuche das Buildwerkzeug CMake. [Separater Nachlauf](https://github.com/Griggelor/VibeWeights/actions/runs/53214582985) mit geprüftem llama.cpp-CPU-Paket und kleinem kompiliertem Leser. [Zweite Aufnahme aller vier](https://github.com/Griggelor/VibeWeights/actions/runs/53216050676) mit identischen Gewichtsprüfsummen. Kein Wiederholen der Modellaufrufe für die Varianten.
- 192 Fragen pro Wirt über Schalter und zusätzlich 96 über Bäume. Insgesamt 1.152 reale Messungen des Logitunterschieds B minus A. Zwei neutrale Formatbeispiele und die Regel im englischen Prompt. Keine Chatvorlage, keine freie Erzeugung. Unterschiedliche Tokenisierung und Quantisierung erlauben hier keine Modellrangliste.
- [Aufnahmen](evidence/pt12/growth/captures.json) und [zweite Serie](evidence/pt12/growth/challenge/captures.json) mit SHA-256 gegen die Aufzeichnungsprotokolle geprüft. Revisionen und Gewichtsprüfsummen in den jeweiligen JSON-Dateien. Die Zeitwerte in den Dateien messen verschiedene Teilstrecken. Sie eignen sich nicht für einen direkten Geschwindigkeitsvergleich.

| Eingefrorener Wirt | Eingabetokens Schalter / Bäume | Zusätzlicher Kanal |
| --- | ---: | --- |
| [Qwen/Qwen3-0.6B](evidence/pt12/growth/qwen.json) | 15.336 / 7.872 | projizierte Aktivierungen |
| [microsoft/phi-1_5](evidence/pt12/growth/phi.json) | 16.680 / 9.000 | projizierte Aktivierungen |
| [ibm-granite/granite-4.0-350m](evidence/pt12/growth/granite.json) | 15.336 / 7.872 | projizierte Aktivierungen |
| [google/gemma-4-E2B-it-qat-q4_0-gguf](evidence/pt12/growth/gemma.json) | 16.872 / 8.400 | nur Logitdifferenz |

Pro Aufgabe sind die 64 Sechsermuster in 24 Wirtsfragen, acht weitere mögliche Unterrichtsfragen und 32 Schlussfälle aufgeteilt. Komplementäre Paare bleiben zusammen. Der Schüler sieht sechs geordnete Bits, eine externe Aufgabenkennung und Messwerte. Die richtigen Antworten kommen nur auf Anfrage von einem separaten Prüfer. Die Regeltexte fehlen ihm. Ein separater Python-Prozess erhält zur Abschlussprüfung ausschließlich anonyme Gewichte und neue Eingaben. Er läuft ohne Wirtsmodell, NumPy, Übungsdaten oder Prüfer. Der Prüfer wertet erst danach aus.

Vorgegeben sind Merkmale, Kandidatenfamilie, Bewertungsverfahren, Rückfragebudget und die Zuordnung zu Aufgaben. Der Schüler wählt Eingaben, Gewichte und gegebenenfalls einen Verzweigungsweg. Es handelt sich um funktionale Übertragung und Auswahl in einem engen Suchraum. Weder ein Sprachmodell noch ganze Wirtsblöcke werden hier rekonstruiert. PT12M3 lieferte auf der alten Aufgabe keinen Grund für einen neuen Blockimport. Weltbildkern, aktive Population und Cale bleiben unverändert.

## M5 und N1 · Kontrollierte Übernahme

[Vorab festgelegt](https://github.com/Griggelor/VibeWeights/commit/37c493f1cdb68c4f0d9790e7dd9a522f4ebee9d6) vor dem Auslesen der Trefferquoten. [Alle Varianten](evidence/pt12/growth/results.json) und [Gewichtsangebote](evidence/pt12/growth/ledger.json). Einfache und paarweise Ridge-Modelle, harte Stimmen und Korrelation mit den Messwerten konkurrieren. Aufnahme ab sechs von acht Kontrollen. Gleichstand zwischen Wirten erhält den älteren Stand. Dieselben 64 Kontrollbits werden mehrfach zur Auswahl eingesetzt. Sie liefern keine unabhängige Bestätigung pro Kandidat.

| Auswahl | Richtig | Falsch | Offen | Wirtsfragen | Gruppen von Anpassungen |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen → Phi → Granite → Gemma | 172 | 52 | 32 | 768 | 32 |
| Nur Gemma mit gleicher Schwelle | 148 | 44 | 64 | 192 | 8 |
| Ersten behalten ohne Schwelle | 133 | 123 | 0 | 768 | 32 |
| Letzten nehmen ohne Schwelle | 187 | 69 | 0 | 768 | 32 |
| Besten Kontrollwert ohne Schwelle | 187 | 69 | 0 | 768 | 32 |
| Vorzeitiger Stopp | 160 | 64 | 32 | 728 | 91 |
| Verschobene Antworten | 138 | 54 | 64 | 768 | 32 |
| Mehrheitsentscheid aus Kontrollen | 144 | 112 | 0 | 0 | 8 |
| Eigene Schwellwerte aus Kontrollen | 210 | 46 | 0 | 0 | 8 |

Die vier kontrollierten Stände hatten 40, 56, 56 und 172 Treffer. Bei Entzug von Phi stieg der Endwert auf 181 richtige und 43 falsche. Entzug und Wiederherstellung wurden durch Neuberechnung geprüft. Die Stoppregel spart in der Simulation 40 Fragen, braucht jedoch wesentlich mehr Anpassungen. Real wurden für die gemeinsame Aufnahme alle 768 Antworten erfasst. Der Vergleich zählt Gruppen, keine identischen Rechenkosten. Eine dynamische Entscheidung zwischen eigenem Lösungsweg, Zusatzfrage und Blockimport zu gleichem Gesamtaufwand bleibt offen.

Phi bevorzugte bei 192 von 192 Schalterfragen B. Die Unterschiede der Logits enthielten trotzdem Variation. Die zusätzliche Glättung mit 32 projizierten Aktivierungswerten bei den drei dafür verfügbaren Wirten erreichte 100 richtig, 28 falsch und 128 offen gegenüber 34, 30 und 192 bei rein gerichteter Korrelation dieser drei. Die Abdeckung änderte sich. Daraus folgt kein allgemeiner Nutzen der inneren Darstellung.

## N2 und N3 · Eigene Rückfragen und fortgesetztes Lernen

[Explorative Fortsetzung](evidence/pt12/growth/FOLLOWUP.md) nach Kenntnis der ersten Ergebnisse. Der Betrag der Korrelation liefert Hinweise auf 1.602 mögliche Gewichtsvektoren. Zuordnung und Richtung überprüft der Schüler mit bis zu acht richtigen Urteilen je Aufgabe aus den 32 zugelassenen Eingaben. Er bevorzugt Fragen, bei denen plausible Kandidaten möglichst gleichmäßig geteilt werden. Der feste Vergleich hatte nur acht vorgegebene Eingaben. Unterschiedliche Fragen und verfügbare Eingabemengen wirken mit.

In N2 sind die Hinweise gleichzeitig verfügbar. In N3 gelangen bei jedem Wirtswechsel höchstens zwei externe Bits pro Aufgabe hinzu. Der gespeicherte Schüler wird vor jeder Stufe neu eingelesen. Frühere Logits werden nicht erneut benötigt. [Lernstände](evidence/pt12/growth/continuity.json) und [Kontrollen mit gleichem Stufenbudget](evidence/pt12/growth/compact.json).

| Nach Kontakt mit | Urteile gesamt | Aktive Koeffizienten | Richtig / 256 | Neu richtig | Wieder falsch | Ohne Wirt richtig |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen | 16 | 8 | 172 | 172 | 0 | 152 |
| Phi | 32 | 12 | 184 | 40 | 28 | 182 |
| Granite | 48 | 15 | 191 | 23 | 16 | 209 |
| Gemma | 64 | 20 | 229 | 53 | 15 | 235 |

Die Zahl der acht Aufgaben bleibt konstant. Aktive Koeffizienten zählen auch von null verschiedene Biaswerte. Frühere Lehrurteile bleiben erfüllt. Die Rückfälle betreffen zuvor richtig beantwortete Schlussfälle. Keine offenen Antworten in dieser Tabelle. Unter allen 24 Reihenfolgen lag die gewünschte Folge hier am unteren Ende. Umgekehrt 248, nachträglich bestes Ergebnis 249 mit Gemma → Granite → Qwen → Phi. Diese Auswahl ist kein unabhängiger Erfolg.

### Zweite Messung und Einzelkontrollen

[Vorab fixierte zweite Messung](https://github.com/Griggelor/VibeWeights/commit/1fb84820b4075885358f3b513a2c0dec8d57acb3) mit neuen Texten, Positionen, Beispielen und neuer Aufteilung. Verwandte logische Familien bleiben bestehen. [Erste Auswertung](evidence/pt12/growth/followup.json) und [zweite Auswertung](evidence/pt12/growth/challenge/result.json). Jeweils Treffer und tatsächlich erfragte externe Bits bei höchstens acht je Aufgabe, keine Enthaltungen.

| Verfahren | Schalter von 256 | Bits | Bäume von 128 | Bits |
| --- | ---: | ---: | ---: | ---: |
| Ohne Wirte | 235 | 63 | 112 | 32 |
| Qwen | 235 | 64 | 124 | 31 |
| Phi | 223 | 64 | 107 | 32 |
| Granite | 232 | 64 | 108 | 32 |
| Gemma | 241 | 63 | 124 | 31 |
| Alle gleichzeitig | 241 | 64 | 110 | 32 |
| Alle nacheinander | 229 | 64 | 118 | 32 |
| Verschoben gleichzeitig | 224 | 64 | 101 | 31 |
| Verschoben nacheinander | 209 | 63 | 108 | 32 |

Mit nur zwei Antworten pro Aufgabe kam die gleichzeitige Variante auf 188 gegenüber 152 ohne Wirte und auf 80 gegenüber 56 im neuen Satz. Auf den Bäumen war Gemma allein mit 86 schon besser. Die vier Quellen kosten viermal so viele Modellantworten wie eine. Allein mit Wirtsinformationen vor der ersten Rückfrage waren es auf den Schaltern nur 82 von 256.

Die 32 weiteren Aufteilungen ergaben für den gleichzeitigen Schüler 7.805 von 8.192, nacheinander 7.780, Gemma 7.770 und lokal 7.490. Gleichzeitig gegen lokal 27 Siege, ein Gleichstand und vier Niederlagen. Dieselben 40 lehrerfreien Eingaben wurden neu aufgeteilt. Frühere Schlussfälle können dort Unterricht werden. Die Zahlen sind eine Empfindlichkeitsanalyse mit überlappenden Fällen.

## N4 · Speicher und Rücknahme

[Verdichtung](evidence/pt12/growth/compact.py) entfernt unter den als zuverlässig vorausgesetzten Urteilen widerlegte Kandidaten und trennt die Hinweise der verbleibenden nach Quelle. In der ersten Serie bleiben je Stufe über alle Aufgaben 2.959, 838, 211 und 52 Kandidaten übrig. Die fortsetzbaren Daten schrumpfen von 58.836 auf 5.773 JSON-Bytes. Der letzte unverdichtete Zustand mit Maximalwerten benötigt 247.999 Bytes, die reinen ausführbaren Köpfe 484. Das sind serialisierte Daten verschiedener Funktion, keine RAM-Messungen. Code und gemeinsamer Kandidatenvorrat sind nicht enthalten.

Alle vier Stände und aufgezeichneten Urteile stimmen überein. Für alle 16 Teilmengen der Quellen entsprechen die Schlussgewichte einer vollen Neuberechnung mit denselben behaltenen Urteilen. Ohne direkte Wirtsbeiträge bleiben dann 228 Treffer, gegenüber 235 bei von Beginn an selbst gewählten Fragen ohne Wirte. Früherer Einfluss auf die Fragen bleibt erhalten. Bei falschen Urteilen muss man vor die Aussonderung zurückgehen. Kein vollständiges historisches Verlernen.

## N5 · Bei Widerspruch verzweigen und wieder verdichten

[Explorative Erweiterung](evidence/pt12/growth/specialize.py) und [alle Ergebnisse](evidence/pt12/growth/specialize.json). Die ursprünglichen Kandidaten können eine der Schalterregeln selbst im günstigsten Fall nur auf 56 der 64 möglichen Muster erfüllen. N5 übernimmt die tatsächlich erfragten Urteile aus N3, verwirft die Priorisierung und sucht mit zusätzlichen Rückfragen weiter. Erst wenn kein ursprünglicher Kandidat alle Urteile erfüllt, prüft es 540 Verzweigungen mit zwei einfachen, vorzeichenbehafteten Eingängen. Auswahlbit und beide Eingänge sind frei innerhalb dieser vorgegebenen Klasse. Das ist eine funktionale Verzweigung im Suchraum. Die Teilung trainierter Neuronen nach Aktivität aus PT12M1 bleibt offen.

Auf den Schaltern trat der Konflikt bei Urteil 11 auf. Gelb wählt zwischen Schwarz und Blau. Auf den Bäumen trat er bei Urteil 15 auf. Eiche wählt zwischen Kiefer und Ulme. Beide Zweige werden in eine einzige gewichtete Funktion mit Produktmerkmalen zusammengeführt. Alle 540 Umformungen wurden über sämtliche 64 Eingaben geprüft. Eine absichtlich unpassende Viererparität wird bei vollständiger Gegenbelegung zurückgewiesen.

| Nachlernen | Schalter 12 | Schalter 16 | Bäume 12 | Bäume 16 |
| --- | ---: | ---: | ---: | ---: |
| Ohne Erweiterung | 224 + 32 offen | 224 + 32 offen | 124 | 96 + 32 offen |
| Bei Widerspruch | 256 | 256 | 124 | 128 |
| Alle Verzweigungen von Beginn des Nachlernens | 256 | 256 | 128 | 128 |
| Ohne Wirt, bei Widerspruch | 256 | 256 | 124 | 128 |
| Ridge mit Produktmerkmalen auf Fragen der stets erweiterten Variante | 220 | 231 | 99 | 109 |

Die Spalten geben richtige Schlussantworten bei maximal 12 oder 16 externen Urteilen **insgesamt pro Aufgabe** an. Beim Erschöpfen der Klasse kann der Elternweg vorher enden. Bei zwölf Urteilen auf den Schaltern benötigt der Konfliktweg 30.103 gegenüber 39.035 gezählten Kandidatenvergleichen ab Nachlernen. Bei 16 Urteilen auf den Bäumen 14.645 gegenüber 18.305. Die Zählung umfasst Filtern und Frageauswahl, keine reale Zeit oder Erzeugung der Vorräte. Die stets breitere Suche löst den zweiten Satz früher. Es gibt keinen Beleg dafür, dass Wirte für diesen Erfolg nötig sind.

## Nachbau und Tests

Python 3.12 mit NumPy 2.3.5. Im Repository unter Linux oder mit entsprechender Umgebungsvariable unter Windows die [automatisierte Folge](../.github/workflows/pt12-growth.yml) ausführen. Für einen lokalen POSIX-Lauf genügen nach Installation von NumPy diese Befehle.

```sh
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONUTF8=1
for step in examiner test_state study active_study continuity compact challenge_test specialize_test package
do
    python -B -W error "docs/evidence/pt12/growth/$step.py" || exit 1
done
```

Der Abgleich läuft ohne Netz oder Modellgewichte. Nur die beiden separaten Aufnahme-Workflows greifen auf die Wirte zu. Die Dateien unter growth sind Forschungscode mit vorab definierten Quellen. Keine unkontrollierten Änderungen an Nutzerdaten. Agentenbeiträge umfassten Gemma-Zugriff, Ridge-Köpfe und unabhängige Prüfregeln mit Gegenprüfung. Integration und Versuchsentscheidungen lagen bei der Hauptentwicklung.

- [3.375 PT11-Regressionen](https://github.com/Griggelor/VibeWeights/actions/runs/53215039329) und [PT12 unter Windows und Linux](https://github.com/Griggelor/VibeWeights/actions/runs/53215039259) beim neuen Kerncode. Lokal 67 PT12-Tests und sechs zusätzliche Zustandsprüfungen. Nachfolgende Änderungen betreffen das getrennte Labor, die Automatisierung und Dokumentation.
- [Erster Plattformvergleich](https://github.com/Griggelor/VibeWeights/actions/runs/53216636329) bei identischem ZIP grün. Zusätzlicher Test mit anderem OpenBLAS-Rechenweg fand 5.779 gegenüber 5.772 Bytes im kompakten Endzustand. Ursache war die Summationsreihenfolge des Skalarprodukts. Feste Spaltenreihenfolge eingeführt. [Plattformvergleich nach der Korrektur](https://github.com/Griggelor/VibeWeights/actions/runs/53216854057). Der zusätzliche Sandybridge-Rechenweg zeigte noch eine Abweichung von 0,000000000001 in einem Ridge-Koeffizienten der 32er-Kontrolle. Für dieses Vergleichsverfahren werden alle 64 Entscheidungen je Aufgabe als Prüfsumme erfasst. Haswell und Sandybridge ergaben identische Funktionen, Häufigkeiten, Lernstandsgrößen und ZIP-Dateien. Die Bezeichnungen stehen für erzwungene OpenBLAS-Rechenwege auf demselben Rechner. [Letzter Lauf unter Linux und Windows](https://github.com/Griggelor/VibeWeights/actions/runs/53217181575).
- [Anleitung zum Paket](evidence/pt12/growth/Anleitung.txt). VibeWeights-PT12N.zip enthält sieben geprüfte Ansichten und eine neue private Unterrichtsfunktion. Befehle lernen, speichern und laden. Nur explizites Speichern schreibt eigene Gewichte. Ein zusätzlicher ungesehener Auswahlfall wurde nach elf Antworten gespeichert, in einem neuen Prozess geladen und auf allen 53 übrigen Eingaben richtig beantwortet. Hier darf die Konsole aus allen 64 Mustern wählen. Dieser Test ist von den beiden Studien getrennt. SHA-256 des ZIP ist `9f0d93bbfb3ed4764a58800649dc78300b0ad18fb2f175bd7b180f2a7adca6d9`.

## Nächster Schritt PT12N6

Wirtswahl unter knappem Budget. Vorab festgelegte neue Aufgaben mit komplementären Stärken und verdeckten Wechseln. Einen zweiten Wirt nur anfragen, wenn die nächste Antwort voraussichtlich mehr bringt als eine lokale Gegenfrage. Unabhängige verzögerte Urteile und gelegentliche Fehlurteile einbauen. Falsche Aussonderung durch Rückkehr zum letzten gesicherten Stand prüfen. Gegen beste Einzelquelle, konstante Fachauswahl, reine Eigenfragen und stets breite Suche bei gleich ausgewiesenem Aufwand vergleichen. Unabhängig prüfen, ob der Schüler die Verzweigung auch bei unbekannter Merkmalsdarstellung entdeckt. Keine Beförderung in die aktive Population.
