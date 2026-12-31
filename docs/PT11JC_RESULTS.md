# PT11JC · Welche Rolle spielt die eigene Gewichtszeile?

[Plan](PT11JC_PLAN.md) · [Lernregel](../src/vibeweights/judge11jc.py) · [Ablauf](../scripts/judge11jc.py) · [Tests](../tests/test_judge11jc.py) · [UCI](evidence/pt11/judge11jc/jc.json) · [MNIST](evidence/pt11/judge11jc/jc_mnist.json) · [Nachrechnung](evidence/pt11/judge11jc/verify_jc.py)

**Das Weglassen des lokalen Summanden erklärt fast den ganzen Vorsprung bei passenden Quellen.** Bei 8.000 Anwendungen pro MNIST-Teil gewinnt die gelernte Auswahl gegenüber dem einfachen Gebermittel ohne eigenen Summanden lediglich zwei und fünf Treffer. Bei teilweise aufgabenfremden Gewichten bleiben gegenüber der stärksten einfachen Alternative 42 und 28 Treffer Vorsprung. Die vorab verlangte Überlegenheit gegen alle Hauptkontrollen bestätigt sich in beiden Teilen nur bei fremden und gemischten Aufgaben.

## JC.1–8 · Vergleich unter gleichen Bedingungen

Die Unterrichtsauswahl folgt [JA und JB](PT11JA_RESULTS.md). Je Schule zwei getrennt gelernte Ridge-Zeilen aus jeweils 32 Bildern je Klasse und ein lokaler Empfänger mit neun Bildern je Klasse. Die ersten drei eigenen Bilder jeder Ziffer setzen für jedes Paar den gemeinsamen Ursprung. Es gibt 45 Aufgaben und jeweils 18 eigene Beispiele, darunter zwölf spätere Anwendungen. Die Begründung der Richtungswahl beruht auf den bekannten eigenen Auskünften. Der Empfänger sieht die Gewichte und erhält keine Geberbilder. Die 17 JA-Koeffizienten sind an die archivierte UCI-Kalibrierung gebunden.

Vier Schätzungen werden mit und ohne normierte lokale Zeile bei Faktor 1.000 geprüft. Das Mittel nimmt beide Geber voll. Umkehr dreht eine mehrheitlich falsche Geberrichtung. Trefferbilanz gewichtet sie nach dem beobachteten vorzeichenbehafteten Erfolg. JA schätzt diesen Wert auch aus Richtung, Übereinstimmung und Wirkung des Weglassens. Die Zusatzkontrolle setzt den Vergleich zur lokalen Richtung und seine drei abgeleiteten Merkmale auf null, ohne die Koeffizienten neu zu schätzen. Sie behält lokale Rückmeldungen und Zentrierung. Die letzte Kontrolle verwendet ausschließlich den eigenen Kopf. In keiner Hauptreihe wurde eine Nullzeile gemessen. Bei vollständigem Entzug bleibt die lokale Lösung erhalten.

Jeweils links der erste MNIST-Teil, rechts die Bestätigung. Neue Schulstarts 27552–27559 und 27560–27567. Die offiziellen Prüfpositionen 300–399 bzw. 400–499 je Klasse enthalten jeweils 1.000 verschiedene Bilder, achtmal mit unterschiedlichem Unterricht angewendet. Die bisherigen Versuche IY und JB nutzten andere Ausschnitte. Derselbe offizielle Gesamtbestand wurde im Projekt früher bereits verarbeitet. Bei einem Fehler in allen Paaren ist je Paar einer der beiden Geber betroffen. Gemischt bedeutet je 15 passende, vertauschte und fremde Paare.

| Richtige Ziffern je 8.000 | Passend | Vertauscht | Fremdes Paar | Gemischt |
|---|---:|---:|---:|---:|
| JA ohne eigenen Summanden | 6.740 / 6.881 | 6.736 / 6.877 | 6.381 / 6.525 | 6.659 / 6.734 |
| JA mit eigener Zeile | 6.575 / 6.706 | 6.571 / 6.703 | 6.290 / 6.436 | 6.497 / 6.603 |
| Mittel ohne | 6.738 / 6.876 | 748 / 741 | 5.579 / 5.774 | 4.131 / 4.100 |
| Mittel mit | 6.611 / 6.752 | 5.443 / 5.523 | 6.031 / 6.232 | 5.954 / 6.066 |
| Umkehr ohne | 6.738 / 6.876 | 6.738 / 6.876 | 5.660 / 5.942 | 6.345 / 6.431 |
| Umkehr mit | 6.611 / 6.752 | 6.611 / 6.752 | 5.988 / 6.273 | 6.407 / 6.582 |
| Trefferbilanz ohne | 6.738 / 6.880 | 6.738 / 6.880 | 6.339 / 6.497 | 6.649 / 6.721 |
| Trefferbilanz mit | 6.576 / 6.714 | 6.576 / 6.714 | 6.282 / 6.426 | 6.499 / 6.611 |
| Ohne Richtungsvergleich, ohne | 6.740 / 6.881 | 6.735 / 6.879 | 6.367 / 6.514 | 6.655 / 6.728 |
| Ohne Richtungsvergleich, mit | 6.561 / 6.685 | 6.561 / 6.677 | 6.256 / 6.412 | 6.464 / 6.570 |
| Eigenlehre allein | 5.791 / 5.957 | 5.791 / 5.957 | 5.791 / 5.957 | 5.791 / 5.957 |

## JC.9–14 · Was sich bestätigt

Bei passenden Gebern gewinnt JA ohne Summanden gegen das Mittel nach Schulen 2 zu 2 und 4 zu 2. Gleichstände bleiben außen vor. Gegenüber der identischen JA-Regel mit eigener Zeile sind es dagegen zweimal acht Siege bei 165 und 175 zusätzlichen Ziffern. Vertauschungen beherrscht bereits die einfache Umkehr. Das gleich gewichtete Mittel ohne lokale Zeile bricht dabei ein, weil sich passende und entgegengesetzte Stimmen weitgehend aufheben.

Bei je einem fremden Beitrag gewinnt der Kandidat gegen die empirische Trefferbilanz ohne eigene Zeile 7 zu 1 und 6 zu 2. Bei gemischten Störungen sind es 6 zu 1 und 4 zu 1 mit nur zehn und 13 zusätzlichen Treffern. Der direkte Vergleich mit der eigenen Richtung bringt gegenüber seinem Ausblenden bei fremden Paaren 14 und elf Treffer. Die Zahl korrekt beantworteter relevanter Paarfragen liegt beim Kandidaten bei 68.494 und 68.766 von je 72.000. Die letzte Entscheidung endet 516 und 410 Mal im Gleichstand. Mit Vorrang der höheren Ziffer wären 6.399 und 6.511 Antworten korrekt. In der Bestätigung betreffen 248 Fehler die Acht und 29 die Eins.

**UCI als Entwicklungskontrolle.** Acht Schulen 27552–27559 verwenden je dieselben 697 bekannten Prüfbilder. Bei einem fremden Geber gewinnt hier die lokale Addition für JA sechs Treffer. Die Kandidatenwahl für MNIST wurde beibehalten.

| Richtige Ziffern von 5.576 | Passend | Vertauscht | Fremdes Paar | Gemischt |
|---|---:|---:|---:|---:|
| JA ohne eigenen Summanden | 5.175 | 5.174 | 5.061 | 5.133 |
| JA mit eigener Zeile | 5.146 | 5.146 | 5.067 | 5.113 |
| Mittel ohne | 5.174 | 555 | 4.673 | 3.126 |
| Mittel mit | 5.147 | 4.776 | 4.933 | 4.934 |
| Umkehr ohne | 5.174 | 5.174 | 4.766 | 5.021 |
| Umkehr mit | 5.147 | 5.147 | 4.948 | 5.067 |
| Trefferbilanz ohne | 5.175 | 5.175 | 5.024 | 5.121 |
| Trefferbilanz mit | 5.147 | 5.147 | 5.064 | 5.112 |
| Ohne Richtungsvergleich, ohne | 5.175 | 5.175 | 5.041 | 5.130 |
| Ohne Richtungsvergleich, mit | 5.140 | 5.140 | 5.061 | 5.105 |
| Eigenlehre allein | 4.904 | 4.904 | 4.904 | 4.904 |

Der [Klassenbericht](evidence/pt11/judge11jc/report.py) weist pro Bedingung auch gewonnene und verlorene Einzelantworten, nicht gestörte Paarstimmen und Gleichstände aus. Ein getrennter Prozess prüft die exportierten Zeilen auf allen Eingaben. Die Gegenrechnung aus Bildern löst die Regression im anderen Koordinatenraum. Eine zusätzliche Gegenprobe bestätigte die Regel zur Auflösung von 441 Gleichständen in 1.200 Zufallsabstimmungen und die Invarianz der maskierten 1.440 UCI-Zeilen bei umgedrehter eigener Richtung und vertauschten Quellen.

Zwei UCI-Läufe in 22,197 und 23,679 s sind bytegleich. Die unabhängige Prüfung dauerte 5,908 s. [GitHub](https://github.com/Griggelor/VibeWeights/actions/runs/52980032751/job/164036657892) benötigte 45,115 s für beide MNIST-Teile und 15,380 s für die Nachrechnung. [Gesamtnachbau](COURSE11JC.md). Der [Folgeversuch JD](PT11JD_RESULTS.md) lernt die lokale Beteiligung selbst.
