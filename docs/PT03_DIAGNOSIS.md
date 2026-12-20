# PT03 · Vergleich von Lernziel und freier Antwort

20. Dezember 2026 · [Auswertung](PT03_RESULTS.md) · [Direkte Messung am gespeicherten Modell](PT03_NATIVE.md)

Beide Lernverfahren enden bei **STOP_PRACTICE**. Alle fünf Kontrollen jeder Familie bleiben richtig. Die CE-Variante erzeugt vier richtige Antworten bei den Drachen und keine bei den Truhen. Die Kontrastvariante löst keine der 16 Anwendungen. Keine Variante löst ein vollständiges Gegenpaar.

## Warum acht positive Paarsummen nicht genügen

Der [Prüfer](../scripts/diagnose_transfer03.py) rekonstruiert mit `python scripts/diagnose_transfer03.py` aus dem [Archiv](evidence/transfer03/) die im Training verwendete Reihenfolge. Er rechnet die Terme `within` und `flip` aus den aufgezeichneten Werten nach. Die Größen in dieser Tabelle stammen aus der lokalen Optimierung vor dem Einbau der Gewichte.

Für ein Beispiel ist o der natürliche Logarithmus der Wahrscheinlichkeit der richtigen Wortfolge minus der entsprechende Wert der Gegenklasse. Beide enthalten das Endtoken. Jede Folge wird Schritt für Schritt unter Vorgabe ihrer bisherigen Tokens bewertet. Die Größe o berücksichtigt nur diese beiden Folgen. Auch bei einer positiven Paarsumme o₁ + o₂ kann eine der beiden Antworten falsch liegen. Der Term `flip` bewertet die Summe, der Term `within` zusätzlich jede einzelne Entscheidung.

Für die festen Klassen A und B, red und blue bzw. gold und silver, bezeichnet d die Differenz log P(A) − log P(B). Somit gilt d = o bei Ziel A und d = −o bei Ziel B. Für die erste und zweite Welt setzen wir b = (d₁ + d₂)/2 und c = (d₁ − d₂)/2. Der gemeinsame Klassenversatz b und der Unterschied zwischen den Welten c ergeben zusammen d₁ = b + c und d₂ = b − c. Diese Größen beschreiben die gemessenen Antworten.

| Familie/Paar | Welt 1 → Welt 2 und Ziele | initiale Odds | CE finale Odds | Contrast finale Odds | b/c initial | b/c CE | b/c Contrast |
|---|---|---|---|---|---|---|---|
| Kite Lasu | nalo → vemi, blue/red | 2,253 / −2,126 | 2,750 / −0,750 | 2,858 / −1,242 | −2,189 / −0,063 | −1,750 / −1,000 | −2,050 / −0,808 |
| Kite Leru | nalo → vemi, blue/red | 2,753 / −2,627 | 3,251 / −1,500 | 3,370 / −1,876 | −2,690 / −0,063 | −2,375 / −0,875 | −2,623 / −0,747 |
| Kite Lidu | nalo → vemi, red/blue | −3,003 / 2,504 | −1,750 / 2,876 | −2,076 / 3,111 | −2,754 / −0,250 | −2,313 / 0,563 | −2,594 / 0,518 |
| Kite Nalu | nalo → vemi, red/blue | −3,128 / 2,502 | −2,000 / 2,875 | −2,219 / 3,113 | −2,815 / −0,313 | −2,438 / 0,437 | −2,666 / 0,447 |
| Chest Damu | firo → zema, silver/gold | −0,344 / 0,473 | 0,130 / 1,245 | 0,518 / 0,944 | 0,409 / −0,065 | 0,557 / −0,688 | 0,213 / −0,731 |
| Chest Dovu | firo → zema, gold/silver | 0,602 / −0,720 | 1,370 / −0,121 | 1,293 / −0,090 | 0,661 / −0,059 | 0,745 / 0,625 | 0,692 / 0,601 |
| Chest Modu | firo → zema, gold/silver | 0,727 / −0,852 | 1,495 / −0,245 | 1,264 / −0,229 | 0,790 / −0,063 | 0,870 / 0,625 | 0,746 / 0,517 |
| Chest Vogu | firo → zema, silver/gold | −0,592 / 0,470 | 0,006 / 1,119 | 0,575 / 0,993 | 0,531 / 0,061 | 0,557 / −0,563 | 0,209 / −0,784 |

Alle 16 relativen Zielbewertungen steigen bei beiden Verfahren. In allen acht Paaren wird die Summe positiv, doch nur bei Damu und Vogu liegen beide Einzelwerte über null. In beiden Fällen wechselt das Vorzeichen des ersten Wertes. Eine reine positive Skalierung der ursprünglichen Werte scheidet deshalb aus. Bei den Drachen bleibt die Tendenz zu Blue in beiden Welten stark.

## Fehlermaß und Normgrenze

Die Kreuzentropie umfasst die 22 Zielsequenzen einschließlich sechs Enthaltungsbeispielen und Endtoken. Sie ist aus den 16 paarweisen Vergleichen allein nicht bestimmbar. Die Kontrastvariante addiert die halbe Summe von `within` und `flip`. Die gemeinsame lokale Kreuzentropie startet bei 3,268340. Am Ende beträgt sie lokal 2,396449 für CE und 2,887201 für Kontrast. Nach dem Einsetzen der Matrix werden 2,436247 und 2,885528 gemessen. Der Unterschied beträgt +0,039798 bzw. −0,001672 je Zieltoken.

Bei CE wurden 15 von 16 Schritten auf die Normgrenze von drei Prozent der letzten MLP-Ausgangsprojektion zurückgesetzt, bei Kontrast alle 16. Die kleinsten Faktoren betragen 0,664955 bzw. 0,489584. Die abschließende Rundung erforderte keine weitere Kontraktion. Die tatsächlichen Änderungen betragen 2,9944 % und 2,9939 %. Die Grenze war häufig wirksam. Ob ein größeres Budget den Erwerb verbessert, wurde nicht getestet.

Die Lernziele verwenden kleingeschriebene Wörter. Die freie Bewertung akzeptiert auch die Großschreibung. Die [native Messung](PT03_NATIVE.md) untersucht beide Schreibweisen und die Enthaltung gesondert.

## Gemessene Geometrie der tatsächlich gespeicherten Änderungen

Die [Nachrechnung](../scripts/verify_weights03.py) prüft beide ursprünglichen ZIP-Hashes, alle vier inneren Dateien und beide BF16-Tensoren gegen die ursprünglichen Belege. Mit NumPy und den unveränderten Archiven `weights-ce.zip` und `weights-contrast.zip` im selben Verzeichnis lässt sie sich über `python scripts/verify_weights03.py VERZEICHNIS` wiederholen.

| Messwert | CE | Kontrast |
|---|---:|---:|
| Geänderte Elemente von 25.165.824 | 15.562.045 | 20.325.493 |
| Anteil | 61,84 % | 80,77 % |
| Frobeniusnorm des Deltas | 3,65079 | 3,65237 |
| Effektive Zahl energetischer Richtungen | 2,193 | 3,229 |

Die [Zahlen](evidence/transfer03/geometry.json) stammen aus den gerundeten Änderungen. Für G = ΔΔᵀ ist das Beteiligungsverhältnis tr(G)²/tr(G²). Wenige Richtungen tragen einen großen Teil der Energie. Das ist keine Aussage über den exakten Rang. Der Kosinus beider flach betrachteten Änderungen beträgt 0,483. Die Lernziele erzeugen merklich unterschiedliche Gewichtsänderungen bei ähnlich großer Norm.

Bei Rückrechnung der jeweiligen Eingabe als Gewicht minus Delta weichen fünf von 25.165.824 FP32-Werten voneinander ab, maximal um 4,66 × 10⁻¹⁰. Der Grund für die Vorsicht bei dieser Rechnung ist der mögliche Genauigkeitsverlust beim Subtrahieren fast gleich großer Zahlen. Ein gemeinsamer BF16-Kandidat reproduziert beide Dateien in beiden Rechenrichtungen exakt. Seine Kennung belegt Kompatibilität und ersetzt keinen Abgleich mit dem Originalcheckpoint. Für die native Rekonstruktion ist die Richtung vom fixierten Original plus Delta maßgeblich.
