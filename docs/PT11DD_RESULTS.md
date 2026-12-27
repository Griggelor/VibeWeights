# PT11DD · Mehr Dimensionen unter demselben Speicherlimit

[Plan](PT11DD_PLAN.md) · [Zweite Wortliste](../scripts/paraphrases11dd.py) · [Code](../src/vibeweights/geometry11dd.py) · [Messlauf](https://github.com/Griggelor/VibeWeights/actions/runs/52112548549) · [Messdaten](evidence/pt11/context11cy/geometry.json)

Von 104.165 Rangpositionen bleiben für kleingeschriebene Einzelverben 25.301 nötig. Die relative Reihenfolge der BPE-Zusammenführungen bleibt erhalten. Alle 2.048 Dimensionen passen mit vier Bit und je zwei FP32-Werten pro 64er-Gruppe in 32.593.976 Byte einschließlich Vokabular und gelerntem Kopf. Die Bitbreite ergibt sich ausschließlich aus der Paketgrenze von 32 MiB.

| Verfahren | DC von 24 | DD von 16 | DD richtig von 1.024 | DD unbegründet | DD enthalten |
|---|---:|---:|---:|---:|---:|
| Identität | 0 | 0 | 0 | 0 | 1.024 |
| Zeichenvergleich | 12 | 12 | 864 | 96 | 64 |
| Verschobene Vektoren | 12 | 8 | 768 | 256 | 0 |
| DC-Projektion auf 256 | 17 | 8 | 768 | 256 | 0 |
| DD mit 4 Bit | 19 | 12 | 896 | 128 | 0 |
| Ungekürzte R2-Einbettungen | 20 | 13 | 928 | 96 | 0 |

**Die Einbettungen bestehen den zweiten Wortvergleich knapp.** 64 neue Verben, keine Überschneidung mit CZ oder DC. Die vollständige Einbettung übertrifft den Zeichenvergleich um eine Wortgruppe, bei gleich vielen unbegründeten Aussagen. Das ist eine kleine, handgewählte Stichprobe mit teilweise ähnlichen Bedeutungen und derselben Aufgabenstruktur. Sie reicht für einen weiteren Versuch. Eine allgemeine Überlegenheit lässt sich daraus nicht ableiten.

**Die 4-Bit-Version verfehlt beide technischen Gleichheitsprüfungen.** Bei DC kippt die Zuordnung für safety, bei DD für tracking. Die größte absolute Änderung der gemessenen Kosinuswerte beträgt 0,00763 bzw. 0,00650. Selbst so kleine Abweichungen können eine Rangfolge ändern. Die neuen Gewichte sind nach Neustart exakt reproduzierbar, wiederholen dabei auch die zusätzlichen Fehler. Auf DD erreichen sie nur Gleichstand bei den Paarungen und übersteigen den Zeichenvergleich um 32 unbegründete Aussagen. Die Ergebnisse sprechen gegen einen Austausch der ungekürzten Gewichte. [DE](PT11DE_RESULTS.md) untersucht dafür eine größere Datei mit punktuellen Zugriffen.
