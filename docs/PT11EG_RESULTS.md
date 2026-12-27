# PT11EG und EG2 · Ergebnis des Unterrichtsvergleichs

[Versuchsplan](PT11EG_PLAN.md) · [Messdaten](evidence/pt11/transfer11eg/budget.json) · [CI-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52153864615/job/161270875078) · [Code ca1b4380](https://github.com/Griggelor/VibeWeights/commit/ca1b4380a7435de672f624e95aa68208c0e65b81)

**Befund.** Das vorab definierte Vorteilsziel für die Kombination aus Eingängen und erstem Block wurde nicht erreicht. Bei 15 Antwortbits ergibt sie insgesamt 18 Zuordnungen. Die stärkste Kontrolle, Eingänge allein, erreicht 22. Bei acht Fragen erreicht direkter Unterricht 24 gegenüber 14 für die Kombination. EG2 mit expliziter Korrektur erreicht bei 15 Antwortbits 21 Zuordnungen, ebenfalls weniger als Eingänge allein ohne Korrektur. Die Messdaten melden weder einen Bit- noch einen Fragengewinn.

## Gleiches Antwortbudget · 15 Bit je Liste

Die Zellen zeigen bestätigte und direkt gelieferte richtige Zuordnungen. Je Liste sind 16 Paare vorhanden. Summen beziehen sich auf drei getrennte Budgets, also 45 Antwortbits.

| Verfahren | Personen | Gegenstände | Orte | Summe | Fragebits gesamt |
|---|---:|---:|---:|---:|---:|
| Kombination (EG) | 1 | 8 | 9 | 18 | 405 |
| Eingänge allein | 4 | 9 | 9 | 22 | 405 |
| Block allein | 1 | 6 | 6 | 13 | 405 |
| Schreibweise | 0 | 3 | 2 | 5 | 405 |
| Direkter Unterricht | 3 | 3 | 3 | 9 | 36 |
| Kombination mit Korrektur (EG2) | 3 | 9 | 9 | 21 | 241 |
| Eingänge mit Korrektur | 4 | 8 | 8 | 20 | 241 |
| Schreibweise mit Korrektur | 2 | 4 | 4 | 10 | 159 |

EG2 fragt nach einem Nein bei ausreichendem Restbudget die richtige Bezeichnung direkt ab. Die so gelieferten Antworten sind zusätzliche Lehre. In den EG2-Zahlen entfallen auf bestätigte Vorschläge beziehungsweise direkte Korrekturen 1+2, 8+1 und 8+1. Zufallsvektoren liefern 0, verschobene Blockspalten 1 Zuordnung insgesamt. Die Messdaten weisen für alle genannten Arme keine falschen Behauptungen aus.

## Gleiche Anzahl Fragen · acht je Liste

| Verfahren | Personen | Gegenstände | Orte | Summe | Antwortbits gesamt | Fragebits gesamt |
|---|---:|---:|---:|---:|---:|---:|
| Kombination (EG) | 1 | 6 | 7 | 14 | 24 | 216 |
| Eingänge allein | 2 | 5 | 7 | 14 | 24 | 216 |
| Direkter Unterricht | 8 | 8 | 8 | 24 | 120 | 96 |
| Kombination mit Korrektur (EG2) | 4 | 7 | 7 | 18 | 44 | 191 |
| Eingänge mit Korrektur | 5 | 6 | 7 | 18 | 44 | 191 |
| Schreibweise mit Korrektur | 4 | 5 | 5 | 14 | 64 | 166 |

Acht Fragen und 15 Antwortbits sind unterschiedliche Budgets. Eine Ja-Nein-Antwort zählt ein Bit, eine direkte Antwort fünf. Die Fragebits werden separat bilanziert. Die Formate setzen vereinbarte Wörterbücher und Reihenfolgen voraus. Die Zahlen sind keine Entropiemessung natürlicher Sprache.

## Aussagekraft und Grenzen

Zwei unabhängig verblindete KI-Urteile stimmen laut Versuchsplan mit allen 48 vorgegebenen Paaren und 24 Kontrollen überein. Das stützt die Plausibilität dieser konstruierten Listen, ersetzt aber weder menschliche Beurteilungen noch offene Wortschätze oder unabhängige Feldmessungen. Die Antworten wurden vor der Gewichtsmessung festgeschrieben. Die doppelte Prüfung wird anhand der Tabellen simuliert. Gemessen wird daher ein kodiertes Antwort- und Fragebudget, keine echte Lehrzeit oder nachgewiesene Zeitersparnis. Listenabhängigkeit bleibt deutlich. Insbesondere die Personenliste fällt für die Kombination schwach aus. Aus diesen drei Listen folgt kein allgemeiner Spareffekt.

Die Messdatei meldet einen entfernten Spender und null veröffentlichte Einheiten. Sie belegt für sich allein keine zusätzlichen, hier nicht ausgewiesenen menschlichen Tests. Die Auswertung zählt bestätigte und direkt gelieferte Zuordnungen getrennt von den nachgelagerten Wortvergleichen. Unbeantwortete Fälle sind keine richtigen Zuordnungen.

## PT11EG3 · Wie viel vom Spender war nötig?

[Schlanker Leser](../scripts/slim11eg3.py) · [Versuchsablauf](../scripts/inputs11eg3.py) · [Messdaten](evidence/pt11/transfer11eg/inputs.json) · [CI-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52154323182/job/161272351749) · [Zeitwerte](evidence/pt11/transfer11eg/index.json)

Nach dem Vergleich die Eingangsvariante isoliert und am selben Material überprüft. Beide Versuche verwendeten die festgeschriebene R2-Revision `5b39047f897f55256877fd3b2c8127516fe4d198`. EG3 benötigt nur den Tokenizer und die Datei mit den Eingangsgewichten. Keine Konvertierung des ersten Blocks, kein Aufruf seiner Experten. Der native NumPy-Leser überprüft die Quelldateien vollständig. Beim Auslesen der 120 Wörter unter gleichem Präfix sind 162 verschiedene Zeilen erforderlich. Die 352.512 Byte sind ausschließlich die dafür adressierten Tensorwerte. Der Download und die vollständige Integritätsprüfung sind erheblich größer.

| Messung auf getrennten Linux-CPU-Läufen | EG mit Block | EG3 allein |
|---|---:|---:|
| Übertragene Byte | 6.957.400.567 | 2.588.964.370 |
| Download in Sekunden | 35,906 | 9,612 |
| Export in Sekunden | 6,502 | entfällt |
| Native Auslese in Sekunden | 10,027 | 1,604 |
| Berechnung der Vorschläge in Sekunden | 0,026 | 0,006 |
| Maximaler protokollierter Prozesswert in KiB | 784.984 | 109.596 |

EG berechnet mehrere Verfahren, EG3 eines. Dauer und Speicherspitzen sind Einzelbeobachtungen der erfassten Prozesse. Die Downloadmenge sank reproduzierbar um 62,8 %. Cache, Last und Netzzeit blieben unkontrolliert. Der Wert für den residenten Speicher umfasst weder den ganzen Runner noch alle Kindprozesse.

Alle drei Eingabematrizen stimmen bytegenau mit EG überein. Nach Entfernen des Spenders und später der Antwortdateien stimmen auch Größen, Wortergebnisse und die Prüfsummen aller 10.944 numerischen Antworten überein. Die drei gelernten Einheiten benötigen 510, 484 und 477 Byte einschließlich ihrer lokalen Wörterverzeichnisse. Die 22 bestätigten Verbindungen ergeben auf dem Empfänger 1.320 richtige Einzelantworten ohne falsche Zusage. In EG waren es über die fünf Hauptvarianten 54.720 Anfragen. Unbekannte Zuordnungen bleiben leer. Die Einheiten brauchen den vorhandenen VibeWeights-Empfänger.

**Schlussfolgerung für die Architektur.** Bei explizit knappen Antwortbits ist der Eingang eine brauchbare Quelle für Vorschläge. Mit gleich vielen Lehreraufrufen bleibt die frei genannte Antwort besser. Schon die Summe aus den einzeln ausgewiesenen Frage- und Antwortbits beträgt beim binären Eingang 450 gegenüber 81 beim freien Unterricht im 15-Bit-Versuch. Die Nähe von Wortvektoren belegt keine Übertragung logischen Schließens. [EH3](PT11EH_RESULTS.md) untersucht gesondert, ob sich solche Eingänge als Kontextgewichte verwenden lassen.

**Fehler vor dem Hauptlauf.** Ein Lehrer konnte ein Wortpaar ablehnen und dieselbe Verbindung direkt danach als Korrektur angeben. Der Versuch mit übereinstimmenden widersprüchlichen Stimmen reproduzierte die Lücke. Die Grenze in [teach](../src/vibeweights/budget11eg.py) weist diese Antwort zurück. Die Tabellen selbst können trotz zweier Stimmen einen gemeinsamen Irrtum enthalten.
