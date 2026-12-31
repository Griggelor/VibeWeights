# PT11LB · Wie weit lässt sich die bisherige Auswahl tragen?

[Plan](PT11LB_PLAN.md) · [Lokaler Einstieg](../scripts/select11lb.py) · [Tests](../tests/test_select11lb.py) · [Auswertung](evidence/pt11/peer11kx/scale_lb.py) · [Archiv](evidence/pt11/peer11kx/lb.json) · [Nachprüfung](https://github.com/Griggelor/VibeWeights/actions/runs/53038019195)

Die Strategie kann jetzt mit anderen Klassenzahlen rechnen. Die Skalierung der Merkmale allein macht sie nicht zur besten Wahl. Hier stehen die Salden aus Reparaturen minus Schäden gegenüber dem jeweiligen Eigenkopf über acht KK-Schulen und drei Lehrmengen. Je Breite teilen sich die Regeln dieselben Fragen. Breiten und Lehrmengen überlappen.

| Lokale Klassen | Voll passend | Stärkste Kontrolle | Halb passend | Stärkste Kontrolle |
|---|---:|---|---:|---|
| 2 | +19 | gegenseitig +30 | +8 | gegenseitig +18 |
| 4 | +4 | Viertel +6 | −8 | vollständig +17 |
| 6 | +14 | gegenseitig +30 | −2 | vollständig +13 |
| 8 | +6 | vollständig +38 | +2 | Hälfte +12 |
| 12 | +14 | vollständig +65 | entfällt | zu wenige andere Klassen |
| 16 | +54 | vollständig +87 | entfällt | zu wenige andere Klassen |

Bei vierfachem Preis liegt keine der gestaffelten gleich großen Konfigurationen über lokal. Die getrennte KN-Regel bei ungleicher Unterstützung erreicht mit drei, fünf und neun eigenen Klassen bei einfachem Preis +8, −2 und +2. Bei Preis vier −31, −59 und −22. Für drei Klassen sind es beim einfachen Preis fünf Schulgewinne, keine Niederlage und +4 nach Abzug der zwei besten. Auch dieser Teilbefund rechtfertigt keine allgemeine Freigabe.

Die Anwendung meldet den ausgeführten Pfad, Preis und tatsächlich veränderte Zeilen. Doppelungen und Eigenzeilen gehen in die KN-Prüfung mit Entfernung von Kopien. Nach Entzug kann JV unabhängig von der Versuchsgeschichte neu aufgebaut werden. Beim ursprünglichen Achtklassenbeispiel stimmen beide Preise und beide Dateien mit KU überein.

In der [ersten Implementierung](https://github.com/Griggelor/VibeWeights/commit/7f55ccffd5d63f764e9444589511f98ac670fdeb) funktionierten 63 Klassen, ab 64 sperrte eine zu grobe Obergrenze für die Summe der Skalarprodukte. Die [Korrektur](https://github.com/Griggelor/VibeWeights/commit/b88a39a4693ae4a62500eb43d5dffbec08e49265) nutzt für große Köpfe die geprüften Zeilennormen und ganzzahlige Summen. Bei nicht garantiert exakter Darstellung bleibt der ausgewiesene KN-Weg. 63, 64 und 65 Klassen wurden im realen Aufbau bis zum Wiedereinlesen geprüft. Alle 288 Messzeilen des ursprünglichen Versuchs sind bytegleich. Die großen Breiten sind Funktionstests.
