# PT11LC · Dieselbe Zustimmung mit weniger Skalarprodukten

[Plan und Bilderherkunft](PT11LC_PLAN.md) · [Originallauf](https://github.com/Griggelor/VibeWeights/actions/runs/53037635080) · [Fashion](evidence/pt11/peer11kx/lc_fashion.json) · [KMNIST](evidence/pt11/peer11kx/lc_kmnist.json) · [Unabhängige Kontrolle](evidence/pt11/peer11kx/check_lc.py) · [Zeitmessung LF](PT11LF_RESULTS.md)

Alle 16.000 Antworten der bedarfsweisen Zustimmung entsprechen der dichten Zustimmung. Je Bestand sind es acht getrennte Schulen mit je 950 Unterrichts- und 1.000 Prüfbildern. Die Prüfungen stammen aus zuvor nicht gezogenen Trainingspositionen nach den in LC dokumentierten Sperren. Kein offizieller Testsplit.

| Treffer je 8.000 Bilder | Fashion | KMNIST |
|---|---:|---:|
| Lokal | 6.079 | 5.494 |
| Kompakte Zweierwahl | 6.108 | 5.585 |
| Dreierwahl | 6.088 | 5.614 |
| Zustimmung, beide Ausführungen | 6.101 | 5.622 |
| Gelernte KP-Wahl | 6.104 | 5.619 |

Gegenüber lokal repariert die Zustimmung 339 bzw. 289 Fälle und beschädigt 317 bzw. 161. Gegen die kompakte Zweierwahl gewinnt sie in drei Fashion-Schulen und allen acht KMNIST-Schulen. Bei Fashion verliert sie insgesamt sieben Treffer, bei KMNIST gewinnt sie 37. Die gelernte KP-Regel gewinnt auf Fashion drei gegenüber Zustimmung und verliert auf KMNIST drei. Sie gewinnt dort nur in zwei Schulen gegen Zustimmung.

Die Zustimmung benötigt über 8.000 Bilder 92.048 bzw. 87.927 Skalarprodukte, gegenüber dicht 240.000 und kompakter Zweierwahl 160.000. Davon sind 80.000 die unveränderte lokale Rechnung. Pro Schule waren höchstens 11.661 bzw. 11.191 nötig. Das Effizienzziel für die Zahl der Produkte ist erreicht. Die beiden getrennten Stimmen benötigen weiter 23.859 Paketbytes gegenüber 15.830 der kompakten Zweierwahl und 7.920 rein lokal. Die Wirkung auf die Zeit steht in LF.
