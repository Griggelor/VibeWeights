# PT11LF · Weniger Rechnungen sparen bei Einzelbildern Zeit

[Plan](PT11LF_PLAN.md) · [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/53038268687) · [Fashion](evidence/pt11/peer11kx/lf_fashion.json) · [KMNIST](evidence/pt11/peer11kx/lf_kmnist.json)

Je acht Messdurchgänge über dieselben 8.000 Bilder nach einem Aufwärmdurchgang. Median in Millisekunden. Die dichte Einzelregel ist die Hauptkontrolle. Die KE-Anwendung berechnet zusätzlich andere Varianten.

| Bestand | Stapel | Dichte Einzelregel | Nur nötige Zeilen einzeln | Nötige Zeilen gebündelt | KE |
|---|---:|---:|---:|---:|---:|
| Fashion | 1 | 889,20 | 663,40 | 959,36 | 1.783,18 |
| Fashion | 32 | 35,44 | 64,16 | 38,38 | 65,89 |
| Fashion | 1.000 | 7,83 | 44,13 | 9,44 | 10,47 |
| KMNIST | 1 | 932,06 | 675,27 | 1.005,37 | 1.863,29 |
| KMNIST | 32 | 37,43 | 60,48 | 40,36 | 69,54 |
| KMNIST | 1.000 | 8,18 | 39,68 | 8,51 | 10,72 |

Die gebündelte Variante gewinnt auf KMNIST bei 1.000 Bildern einmal in acht Durchgängen und sonst nie gegen die dichte Einzelregel. Das Hauptziel ist verfehlt. Bei Einzelbildern benötigt der bereits in LC geprüfte skalare Weg im Median 25,4 bzw. 27,5 Prozent weniger Zeit als die dichte Einzelregel. Die mittleren 50 Prozent der Einzelbildzeiten liegen bei 661,85 bis 665,26 ms gegenüber 885,59 bis 891,98 ms und bei 673,52 bis 679,31 gegenüber 930,44 bis 933,87 ms.

Die von tracemalloc erfasste Belegung beim ersten vollen Stapel liegt für Einzelbilder bei maximal 64.333 gegenüber 147.512 Byte. Bei 1.000 Fashion-Bildern benötigt die gebündelte Variante 3.809.129 gegenüber dicht 3.520.136 Byte. Diese Teilmessungen ersetzen keine Bestimmung des Prozessmaximums. Alle Antworten und Rechenzähler sind kontrolliert. Die Zeiten betreffen den Linux-Runner mit einem Rechenthread. Für andere Geräte wäre eine eigene Messung erforderlich.
