# PT11DI · Der vierte R2-Block in VibeWeights

[Festlegung](PT11DI_PLAN.md) · [Inventar](https://github.com/Griggelor/VibeWeights/actions/runs/52115618679) · [Rechnung](../src/vibeweights/full11di.py) · [FP64](../scripts/oracle11di.py) · [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52116230208) · [Rohdaten](evidence/pt11/matching11df/fourth.json) · [Nachbau](COURSE11DF.md)

**Die vier Blöcke sind nativ ausführbar. Der feste Einbau verfehlt das Leistungskriterium.** Auf 192 Fällen erreicht der vierte Block 50 richtige Antworten. Der erste erreicht bereits 52. Die vierte Schicht verringert einen Teil der unbegründeten Ja/Nein-Antworten gegenüber der dritten. Die zweite hat davon immer noch weniger.

## Was aus dem Spender übernommen wurde

[CY](PT11CY_RESULTS.md) berechnet die ersten drei linearen Blöcke, einschließlich der 5.040 vorbereiteten PLE-Zeilen. DI ergänzt im [abgelösten Paket](../src/vibeweights/front11cy.py) den ersten Block mit vollständiger kausaler Attention, dessen beide Mischer, das eigene Ausgabetor pro Kopf sowie die ursprünglichen geteilten und gerouteten MLP-Gewichte. Die vierte Schicht verwendet 16 Query-Köpfe mit 256 Kanälen und zwei Schlüssel-/Wertköpfe. Query und Tor sind pro Kopf verschachtelt. Query und Schlüssel werden mit zentrierter RMS-Norm skaliert. Bei reinem Text teilen sich die drei Positionsachsen denselben Index. Nur die ersten 64 Werte rotieren, paarweise in zwei Hälften. Die W5-Projektionen werden unabhängig gegengelesen.

Die Referenz nutzt erst bei mehr als 512 vollständigen Vierergruppen eine eingeschränkte Sicht. DI ist auf dichte Textfolgen ab Position null ohne Cache, Bildpositionen und Padding bis 128 Token beschränkt. Daher können die Indexer-Gewichte entfallen. Die diagnostischen Folgen enthalten maximal 34 Token. Fehlende PLE-Adressen werden abgewiesen. Die Fähigkeit der Attention, eine Folge zu verarbeiten, garantiert keine verfügbaren PLE-Zeilen für neue Texte.

Spezifikation aus Neywa-Labs, Revision 17b6dd1 · [Maskierung und Qwen4](https://github.com/Neywa-Labs/mlx-vlm/blob/17b6dd1de772062a1255798e1d6f811c54fae1bd/mlx_vlm/models/qwen4_exp/language.py#L1042-L1162) · [Projektionen](https://github.com/Neywa-Labs/mlx-vlm/blob/17b6dd1de772062a1255798e1d6f811c54fae1bd/mlx_vlm/models/qwen3_5/language.py#L943-L1080) · [Drehung](https://github.com/Neywa-Labs/mlx-vlm/blob/17b6dd1de772062a1255798e1d6f811c54fae1bd/mlx_vlm/models/rope_utils.py#L1339-L1356).

## Prüfungen und Grenzen

Die unabhängige Kontrollrechnung des vierten Blocks rotiert komplexe Zahlen und bildet für jeden Kopf die erlaubten Präfixe einzeln. Auf den Folgen 65, 66 und 65, 66, 67, 65, 66, 67 stimmen alle Top-8-Auswahlen der vierten Schicht überein. Größte relative Abweichung vor dem MLP 7,16 × 10⁻⁷, im MLP-Vergleich 1,10 × 10⁻⁶. Präfixabweichung 3,31 × 10⁻⁷. Abschalten der Drehung ändert den Attention-Zweig relativ um 0,178, diagonale Sicht um 0,980. Das belegt einen Einfluss auf den Zustand.

Beide Rechnungen des vierten Blocks beginnen mit demselben FP32-Eingang. Die ersten drei Blöcke werden auf der Zweierprobe einzeln in FP64 geprüft. Auf der Sechserprobe umfasst die frühere Kontrolle PLE und Präfix, keine vollständige FP64-Wiederholung aller Vorgänger. Eine unabhängige Ausgabe der ursprünglichen Laufzeit fehlt. Handrechnung und Fehlereingriffe ergänzen die numerischen Vergleiche. Eine nachträglich gehärtete Ergebnisprüfung weist fehlende Gruppen, negative Zahlen und falsche Summen ab. Die echte Messdatei ergibt damit dieselbe Entscheidung.

## Vergleich im unveränderten CZ-Versuch

128 Unterrichtstexte, jeweils 64 Prüftexte pro Gruppe. Derselbe lineare Kopf auf Mittelwert und Endposition, separat pro Zustand trainiert. Frühere Vorhersageprüfsummen und Textmenge unverändert.

| Eingabe | Themen | Formulierung | Umkehrung | Richtig | Unbegründet |
|---|---:|---:|---:|---:|---:|
| Zeichen- und Wortfolgen | 16 | 16 | 16 | 48 | 0 |
| Block 1 | 18 | 17 | 17 | 52 | 44 |
| Block 2 | 15 | 17 | 17 | 49 | 28 |
| Block 3 | 17 | 16 | 16 | 49 | 104 |
| Block 4 vor MLP | 16 | 16 | 15 | 47 | 142 |
| Block 4 vollständig | 18 | 14 | 18 | 50 | 47 |

Die Regelkontrolle kennt die Grammatik und erreicht 192 von 192. Das Ergebnis bewertet die Kombination aus frühem Abbruch, Mischer und Ausleseverfahren. Daraus lässt sich weder die Gesamtfähigkeit von Cale noch die Trennbarkeit von Wissen und Logik ableiten.

**Aufwand.** 10.160 Tokenpositionen. Die vier Blöcke führten 142, 128, 138 und 98 verschiedene geroutete Experten aus. Front 384.444.326 Byte, vier MLP-Dateien und Zeilentabelle zusammen mit der Front 1.145.460.246 Byte ohne Rezept. Nach Entfernen der Quelldateien dauerten Prüfung und Textversuch unter Linux auf CPU 135,138 und 134,701 Sekunden. Gemessene maximale Prozessgröße im RAM 2.156.656 und 2.167.916 KiB. Keine Messung des GPU-Durchsatzes oder des Energieverbrauchs auf Strix Halo. Die beiden Messberichte stimmen byteweise überein.
