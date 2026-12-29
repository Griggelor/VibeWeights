# PT11GO · Aus eigener Erfahrung über fremde Gewichte entscheiden

[Vorabplan](PT11GO_PLAN.md) · [Plan für weitere Starts](PT11GG_GO_REPEAT_PLAN.md) · [Empfänger](../src/vibeweights/cross11go.py) · [Labor](../scripts/cross11go.py) · [Hauptlauf](evidence/pt11/social11gf/cross11go.json) · [Wiederholung](evidence/pt11/social11gf/repeat11go.json) · [Unabhängige Nachrechnung](evidence/pt11/social11gf/verify_go.py)

**Selektive Übernahme ist möglich. Der Nutzen hängt von der Verwandtschaft des Wissens ab.** Bei gleicher Grundtendenz mehr richtige Anwendungen als nach rein lokalem Unterricht in beiden Serien. Einfaches Mitteln mit den Spendern erzielt dann noch mehr. Bei einer systematisch falsch ausgerichteten Tätigkeit wechselt der Vorteil der gelernten Auswahl das Vorzeichen. Bei unabhängigen Tendenzen bleibt sie in beiden Serien unter dem lokalen Ergebnis. Das vorab definierte Gesamtziel ist verfehlt.

## Gemeinsamer Lernpfad

Der Projektinitiator will kleine, einzeln erlernte Fähigkeiten nach eigener Prüfung in einem Empfänger kombinieren und unabhängig entziehen können. Vier Laborbausteine greifen ineinander.

1. [GG2](PT11GG2_RESULTS.md) bewertet die sichtbaren Folgen selbst gestellter Fragen. [GK](PT11GK_RESULTS.md) wählt acht weitere Lehrgelegenheiten nach sechs ersten Fragen zu drei der vier Tätigkeiten. Vierzehn bezahlte Fragen kosten 28 Kontakte. Nach dem eigenen Unterricht bleiben in 11 von 128 bzw. 18 von 256 Starts Tätigkeiten ganz unbeobachtet.
2. Drei getrennte Werkstätten erlernen je vier Werte aus 24 Fragen. Ihre 144 Lehrkontakte je Fall werden separat gerechnet. Ein Spender tritt ein zweites Mal mit derselben Herkunft auf. Nur gelernte Werte und Herkunft erreichen den Empfänger. Alle drei Bedingungen teilen je Start dieselben eigenen Lehren und Zielanwendungen. Eine abweichende Grundtendenz verändert den Bedarf im Unterricht des Spenders. Seine Gewichte entstehen dabei erneut durch tatsächliche FT-Entscheidungen.
3. [GH](PT11GH_RESULTS.md) bewertet die Übereinstimmung pro Herkunft. Bei nur einem Skalar pro Tätigkeit erhält ein widersprechender Kopf wegen des auf positive Werte begrenzten Kosinus immer null Gewicht. Selbst die stärkste Quelle könnte die eigene Antwort so nie korrigieren. Daher verwendet der Empfänger alle vier Tätigkeitswerte als gemeinsamen Vektor. Im Gegensatz zur Einzelbetrachtung kann Zustimmung auf anderen Gebieten dadurch einen Widerspruch tragen. Dasselbe Verfahren kann bei punktuell falschen Quellen schaden.
4. Eine neue Regression schätzt den Vorteil eines Wechsels von der lokalen zur gemeinsamen Entscheidung. Sie lernt auf 192 eigenen Starts aus 4.608 zufällig bezahlten Zielentscheidungen, davon 405 Fälle mit unterschiedlichen Vorschlägen. Bei Zustimmung ist der Unterschied exakt null. Bei Abweichung erhält der Lernende die sichtbare Trefferzahl der tatsächlich gewählten Frage. Das Vorzeichen hängt davon ab, ob er der gemeinsamen Wahl gefolgt ist. Die unabhängige Zufallswahl erlaubt die Schätzung der Differenz durch Verdoppeln des um eins zentrierten Ertrags. Für jede Tätigkeit mit positivem geschätztem Wechselwert wird der gemeinsame Koeffizient in einen [GM-Kopf](PT11GM_RESULTS.md) geschrieben. Sonst bleibt der eigene Wert erhalten.

Der Anwendungskopf hat vier ganzzahlige Gewichte für die vorgegebenen Tätigkeiten. Abfrage in einem leeren Verzeichnis durch Python mit isolierter Standardbibliothek und nur der kopierten Anwendungsdatei. Der ausgewählte Kopf wird zusätzlich allein gestartet. Jede Entscheidung wird anschließend mit dem bezahlten FT-Vorgang im Host ausgeführt. Spender, Lehrverlauf und Quelldaten sind für diesen Neustart entbehrlich. Der Host benötigt die Ausgangsmaterialien weiterhin zur Revision. Ein vollständiger Entzug erzeugt wieder exakt die lokalen Koeffizienten. Eine schon ausgehändigte Kopie wird dadurch nicht aus der Ferne ungültig.

## Tatsächliche richtige Anwendungen

Je Start acht Zielentscheidungen zu neuen Gegenständen und vertauschten Zeitangaben für 16 Kontakte pro Weg. Die Zahl der Anwendungen je Ziel schwankt. Die Tabelle gibt richtige Anwendungen an, keine Quote und keine Zahl vollständig gelöster Aufträge. In jeder Zelle Hauptlauf mit 128 und Wiederholung mit 256 neuen Starts. Die Größen beider Stichproben unterscheiden sich.

| Weg | Gemeinsamer Bedarf | Eine gemeinsame Störung | Unabhängiger Bedarf |
|---|---:|---:|---:|
| Eigener GG2-Kopf | 2.793 / 5.826 | 2.793 / 5.826 | 2.793 / 5.826 |
| Lokaler geglätteter Mittelwert | 2.749 / 5.771 | 2.749 / 5.771 | 2.749 / 5.771 |
| Vollständige GH-Wahl | 2.888 / 6.023 | 2.820 / 5.789 | 2.754 / 5.746 |
| Gleiches Gewicht je Herkunft einschließlich eigener | 2.948 / 6.249 | 2.753 / 5.644 | 2.587 / 5.347 |
| Nur fremde Gewichte | 2.912 / 6.150 | 2.671 / 5.465 | 2.392 / 4.947 |
| Nur bei fehlender eigener Erfahrung | 2.799 / 5.842 | 2.796 / 5.845 | 2.793 / 5.838 |
| **Gelernte Auswahl** | **2.890 / 5.945** | **2.830 / 5.783** | **2.776 / 5.816** |

| Gegenüber eigener Wahl | Übernommene Werte | Geänderte Fragen | Neue / verlorene Treffer | Differenz | Starts gewonnen / verloren |
|---|---:|---:|---|---:|---|
| Passend, Hauptlauf | 32 | 60 | 200 / 103 | +97 | 25 / 5 |
| Passend, Wiederholung | 64 | 97 | 303 / 184 | +119 | 39 / 15 |
| Störung, Hauptlauf | 32 | 60 | 169 / 132 | +37 | 20 / 11 |
| Störung, Wiederholung | 49 | 84 | 174 / 217 | −43 | 18 / 25 |
| Unabhängig, Hauptlauf | 20 | 40 | 77 / 94 | −17 | 6 / 10 |
| Unabhängig, Wiederholung | 32 | 44 | 97 / 107 | −10 | 12 / 15 |

Gegenüber dem vollständigen GH-Import ergeben sich +2, +10 und +22 im Hauptlauf sowie −78, −6 und +70 in der Wiederholung. Gegen gleiches Gewicht je Herkunft −58, +77 und +189 bzw. −304, +139 und +469. Bei verlässlichen Spendern ist die Auswahl zu zurückhaltend. Bei unabhängigen Quellen begrenzt sie den Schaden gegenüber beiden breiten Importwegen. Die einfache Regel für eine echte Lücke steht in der zweiten Serie in allen drei Bedingungen leicht über dem lokalen Ergebnis. Sie greift nur bei zwölf, neun bzw. sechs geänderten Fragen. Das rechtfertigt keine allgemeine Freigabe.

## Kontrollen

Gleiche vorab festgelegte Fragen am selben Ziel werden beim Host einmal ausgeführt und allen betreffenden Wegen zugeordnet. Damit fallen in der ersten Prüfung physisch 2.882, 3.032 und 3.316 Kontakte für die drei Bedingungen an, in der Wiederholung 5.628, 6.042 und 6.490. Eine Kopie eines Spenders ist keine zusätzliche Lehre. Identische Lehrauskünfte der gepaarten Spenderwelten werden bei gleicher Tendenz, gleichem Objekt und gleicher Aktion geteilt. Diese Wiederverwendung ändert keinen einzeln verrechneten Preis. Die [Gegenprüfung](../tests/test_guard11go.py) vergleicht den Einzelpfad damit.

Zwei reproduzierte Eingabefehler wurden vor dem Abschluss behoben. Doppelte Tätigkeiten konnten beim Bilden einer Tabelle lautlos den ersten Wert ersetzen. Außerdem ließen die Python-Vergleiche Wahrheitswerte als binäre Zahlen durch. Die Anwendung verlangt jetzt vor dem Kauf acht ganzzahlige Entscheidungen pro Weg, konsistent für jede Tätigkeit, einschließlich des getrennten Neustarts. [Tests](../tests/test_cross11go.py) prüfen auch ein so kleines Gewicht, dass eine Normalisierung dessen Vorzeichen verlieren könnte. Bei entzogenem Verbund wird die lokale Entscheidung direkt beibehalten.

Die unabhängige Nachrechnung rekonstruiert aus den Startnummern die Lektionen, alle Beiträge, die zehn Auswahlgewichte mittels rationaler Rechnung, die Entscheidungen, Erträge und Vergleiche. Der zweite Lauf reproduziert zusätzlich exakt den Lehrverlauf und die Gewichte des ersten. Getestet ist ein begrenztes FT-Problem mit gemeinsamer Bedeutung der vier Koordinaten. Übertragung zwischen fremden Modellarchitekturen, freie Sprache und ein Vorteil nach Verrechnung des gesamten Spenderunterrichts bleiben offen. Weltbildkern, aktive Population und Cale bleiben unverändert.
