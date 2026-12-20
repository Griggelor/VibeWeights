# PT03: Diagnose der Practice-Aufzeichnung

Die Practice-Aufzeichnung endet mit `STOP_PRACTICE`, ohne Zulassung. Beide Updates erfüllen das Practice-Gate nicht: Die CE-Variante erzeugt bei Kite vier richtige Einzelantworten, aber kein vollständiges Gegenpaar, bei Chest keine richtige Einzelantwort; Contrast erreicht in beiden Familien null Einzelantworten und null vollständige Gegenpaare. Alle fünf Kontrollen je Familie bleiben richtig. Die Zahlen betreffen dieselben Practice-Beispiele, die auch als positive Lehrbeispiele dienten; sie sind kein Generalisierungsnachweis. Hier werden keine weiteren Stufen ausgewertet oder Modelle ausgeführt.

## Rechenweg und Begriffe

Vom Projektstamm mit Python 3.12 ausführen.

```sh
PYTHONPATH=src:scripts python scripts/diagnose_transfer03.py
PYTHONPATH=src:scripts python -m unittest discover -s tests -p test_diagnose_transfer03.py -v
```

Das erste Kommando liest standardmäßig `docs/evidence/transfer03/`; alternativ kann dieser Pfad als Argument angegeben werden. Es gibt alle Werte als JSON aus. Das Skript rekonstruiert die Reihenfolge aus den Practice-Zielen: erst Kite, dann Chest; pro Familie sortierte Paar-Namen, darin alphabetisch sortierte Welten. Dies entspricht `training_rows`/`payload` in `learn_pt02.py`. Es prüft die gespeicherten `within`- und `flip`-Verluste aus den Odds erneut. Die Daten sind Aufzeichnungen; die Diagnose errechnet weder logits noch Wahrscheinlichkeiten erneut.

Für ein Beispiel ist `o = log P(exakte Zielsequenz) − log P(exakte Gegenklassensequenz)`, jeweils einschließlich EOS und unter den jeweiligen teacher-forced Präfixen. Positive Werte bevorzugen nur diese eine Zielsequenz gegenüber dieser einen Gegensequenz; andere Antworten, insbesondere `Unknown`, sind nicht darin enthalten. Das Paar hat `o1+o2 > 0`, wenn die aufgezeichnete gemeinsame Zielsequenz-Kombination gegenüber der gemeinsam vertauschten Kombination bevorzugt ist. Das ist schwächer als `o1 > 0 und o2 > 0`, und beides ist schwächer als zwei tatsächlich korrekt erzeugte Antworten. Die Flip-Komponente `softplus(-(o1+o2))` belohnt die Paarsumme, nicht die getrennte Korrektheit; `within` berücksichtigt zusätzlich jedes Einzelvorzeichen.

Für eine Zerlegung in feste Klassen seien A/B = red/blue bei Kite und gold/silver bei Chest. Mit `d = log P(A) − log P(B)` wird `d=o` bei Ziel A und `d=-o` bei Ziel B. Für die tabellarisch erste bzw. zweite Welt gilt `b=(d1+d2)/2`, `c=(d1-d2)/2`; also `d1=b+c`, `d2=b-c`. `b` beschreibt den mittleren Klassenversatz innerhalb dieses Paars, `c` den Weltkontrast in der angegebenen Reihenfolge. Das sind deskriptive Größen für genau diese Schreibweisen, keine Zerlegung interner Modellursachen.

| Familie/Paar | Welt 1 → Welt 2; Ziele | initiale Odds | CE finale Odds | Contrast finale Odds | b/c initial | b/c CE | b/c Contrast |
|---|---|---|---|---|---|---|---|
| Kite Lasu | nalo → vemi; blue/red | 2,253 / −2,126 | 2,750 / −0,750 | 2,858 / −1,242 | −2,189 / −0,063 | −1,750 / −1,000 | −2,050 / −0,808 |
| Kite Leru | nalo → vemi; blue/red | 2,753 / −2,627 | 3,251 / −1,500 | 3,370 / −1,876 | −2,690 / −0,063 | −2,375 / −0,875 | −2,623 / −0,747 |
| Kite Lidu | nalo → vemi; red/blue | −3,003 / 2,504 | −1,750 / 2,876 | −2,076 / 3,111 | −2,754 / −0,250 | −2,313 / 0,563 | −2,594 / 0,518 |
| Kite Nalu | nalo → vemi; red/blue | −3,128 / 2,502 | −2,000 / 2,875 | −2,219 / 3,113 | −2,815 / −0,313 | −2,438 / 0,437 | −2,666 / 0,447 |
| Chest Damu | firo → zema; silver/gold | −0,344 / 0,473 | 0,130 / 1,245 | 0,518 / 0,944 | 0,409 / −0,065 | 0,557 / −0,688 | 0,213 / −0,731 |
| Chest Dovu | firo → zema; gold/silver | 0,602 / −0,720 | 1,370 / −0,121 | 1,293 / −0,090 | 0,661 / −0,059 | 0,745 / 0,625 | 0,692 / 0,601 |
| Chest Modu | firo → zema; gold/silver | 0,727 / −0,852 | 1,495 / −0,245 | 1,264 / −0,229 | 0,790 / −0,063 | 0,870 / 0,625 | 0,746 / 0,517 |
| Chest Vogu | firo → zema; silver/gold | −0,592 / 0,470 | 0,006 / 1,119 | 0,575 / 0,993 | 0,531 / 0,061 | 0,557 / −0,563 | 0,209 / −0,784 |

Alle 16 zielorientierten Odds steigen gegenüber dem gemeinsamen Start in beiden Armen. Die acht Paarsummen sind am Ende positiv; getrennt sind nur zwei der acht Paare in beiden Welten positiv. Bei Kite bleibt die Blue-Tendenz in `b` stark; der beobachtete Weltkontrast wächst zugleich in die jeweils zielgerechte Richtung. Auch bei Chest verändert sich der Weltkontrast entsprechend den Zielklassen, aber insbesondere Dovu und Modu behalten eine zu starke Gold-Tendenz für ein positives zweites Einzel-Odd. Die Zuordnung der Klassen zu den Welten ist bei verschiedenen Paaren verschieden; die Vorzeichen von `c` müssen deshalb paarweise gelesen werden.

Eine bloße gemeinsame positive Skalierung der Start-Odds erklärt die Verschiebung nicht: Damu und Vogu wechseln in beiden Armen bei ihrem zunächst negativen ersten Odd das Vorzeichen, und positive Skalierung erhält Vorzeichen. Auch steigen Beträge und Komponenten nicht proportional. Dies belegt eine Änderung dieser relativen Sequenzbewertungen; es belegt weder, dass ein reiner Weltmechanismus gelernt wurde, noch dass diese Verschiebung die generierten Antworten verursacht. Ein einheitlicher zusätzlicher Faktor auf alle Sequenzwahrscheinlichkeiten würde deren log-Odds ohnehin unverändert lassen. Veränderungen anderer Schreibweisen oder der Konkurrenz zu `Unknown` bleiben aus diesen Odds offen.

## Zielfunktion, Merge und Norm

Die CE ist die negative Summe der Log-Wahrscheinlichkeiten aller 22 korrekten Zielsequenzen dividiert durch ihre Zieltokenzahl; sie umfasst auch sechs negative Lehrbeispiele und EOS. Sie ist nicht aus den 16 Odds allein bestimmbar. Der Contrast-Loss addiert zur CE die halbe Summe von `within` und `flip`; CE allein optimiert diese beiden Hilfswerte nicht direkt. Beide Arme starten bei lokaler CE 3,268340. Am Ende beträgt sie lokal 2,396449 (CE) bzw. 2,887201 (Contrast); die aufgezeichnete native CE nach Merge beträgt 2,436247 bzw. 2,885528. Der native minus lokale Abstand ist somit +0,039798 bzw. −0,001672 CE-Einheiten pro Zieltoken. Dies vergleicht zwei aufgezeichnete Auswertungen und erlaubt allein keine eindeutige Ursachenzuordnung. Die lokalen Odds und die nach Merge erzeugten Antworten sind verschiedene Messungen.

Beide Updates haben eine relative Frobenius-Normgrenze von 0,03 für die ausgewählte `down_proj`-Gewichtsmatrix; die gespeicherten relativen Änderungen sind 0,02994423 und 0,02993889. Bei CE wurden 15 von 16 Schritten skaliert, bei Contrast alle 16; die kleinsten Schritt-Skalierungen sind 0,664955 bzw. 0,489584. Die abschließende Rundung erforderte laut Aufzeichnung keine zusätzliche Kontraktion. Die Bindung der Norm ist sichtbar, beweist aber weder, dass eine größere Norm reichen würde, noch warum das Gate scheiterte.

## Schreibweisen und tatsächliche Antworten

Im lokalen Ziel werden die klein geschriebenen Klassennamen (`red`, `blue`, `gold`, `silver`) tokenisiert und mit EOS bewertet; die Gegensequenz wird ebenso konstruiert. Die gespeicherten Sequenz-Odds summieren keine Varianten wie `Blue`, führende Leerzeichen oder andere Tokenisierungen. Die native Bewertung akzeptiert laut `pt02_score.py` normalisierte Schreibweisen; etwa `Blue` wird als `blue` gezählt. In CE entstehen für vier Kite-Fälle korrekte großgeschriebene Antworten, während die Gegenwelt dreimal `Unknown` und einmal ebenfalls `Blue` liefert. Bei Chest werden unter anderem `Steel` und `Unknown` erzeugt. Contrast erzeugt für alle Anwendungen `Unknown`. Daher kann ein positives Odd zwischen zwei klein geschriebenen Klassen mit einer anderen tatsächlich erzeugten Antwort zusammenfallen. Ohne die vollständige Verteilung und passende Sequenzscores weiterer Varianten bleibt deren Einfluss unbestimmt.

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
