# PT11DP · Vier R2-Blöcke mit durchgehendem FP64-Zustand

[Messbericht](evidence/pt11/recipient11dm/reference.json) · [Prüfprogramm](../scripts/reference11dp.py) · [Gegenproben](../tests/test_reference11dp.py) · [Workflow](../.github/workflows/pt11dp-reference.yml) · [Lauf 52123435148](https://github.com/Griggelor/VibeWeights/actions/runs/52123435148) · [Job 161173355369](https://github.com/Griggelor/VibeWeights/actions/runs/52123435148/job/161173355369) · [Geprüfter Commit bda46f85](https://github.com/Griggelor/VibeWeights/commit/bda46f853bd310454eafca26e4177694065c5bf6)

**Die numerische Prüfung ist auf beiden vorbereiteten Folgen bestanden.** Die größte relative Abweichung betrug 1,732 × 10⁻⁶. In allen 32 Vergleichen wählten beide Rechnungen dieselben acht Experten in derselben Reihenfolge. Die Originalausgabe der Spenderlaufzeit und Messungen auf Strix Halo stehen weiter aus.

## Fragestellung und Maßstab

Bei [PT11DI](PT11DI_RESULTS.md) begann die Gegenrechnung des vierten Blocks mit dem FP32-Ergebnis der Vorgänger. Dadurch konnten sich frühere Rundungsfehler in beiden Pfaden gleichermaßen fortsetzen. PT11DP prüft, ob die Ergebnisse auch dann übereinstimmen, wenn jede Rechnung ihren eigenen Zustand von der Einbettung bis zur Auslese nach Block 4 weiterträgt.

Die beiden Tokenfolgen sind `PRIMARY = [65, 66]` und `LONG = [65, 66, 67, 65, 66, 67]`. Zusätzlich vergleichen wir in jeder Präzision die ersten zwei Positionen der langen Folge mit der separat gerechneten kurzen Folge. Die Folgen überlappen und sind keine unabhängigen Sprachproben.

Vor dem Lauf galt für jede Position an jeder Messstelle die strikte Grenze `‖Ist − Referenz‖₂ / max(‖Referenz‖₂, 10⁻¹⁴) < 10⁻⁴`. Beim Präfixvergleich dient die kurze Folge als Referenz. Jede Abweichung der geordneten Top-8-Liste verletzt das Kriterium auch bei kleinem Zahlenfehler. Der Bericht hält Überschreitungen mit Messstelle und nullbasierter Tokenposition fest. `technical.accepted` entscheidet über das Ergebnis.

## Getrennte und gemeinsame Rechenwege

- Der [native FP32-Pfad](../src/vibeweights/front11cy.py) verwendet `Front.start`, die PLE-Erweiterung vor Block 2, vier Aufrufe von `Front.block` und jeweils `Front.read`. Um den MLP-Zweig vor der Addition einzeln zu messen, wiederholt die Prüfung die gebündelte MLP-Rechnung. Dabei müssen Auswahl und rekonstruierter Blockausgang exakt übereinstimmen.
- Die FP64-Rechnung entpackt die W8-Einbettungen separat. Für die ersten drei Blöcke löst sie ein [lineares Gleichungssystem](../scripts/oracle11cy.py) für die Schreibbeiträge. Sie berechnet [PLE-Adressen und verzögerte Faltung](../scripts/depth11cy.py) aus gespeicherten Konstanten und dem eigenen Zustand. Block 4 verwendet [komplexe Drehungen und einzelne kausale Präfixe](../scripts/oracle11di.py). [reference_r2](../scripts/native_donor11cr.py) wählt die Experten selbst und dekodiert die gepackten MLP-Gewichte erneut. Residualaddition und Auslesemischer bleiben in FP64. Nur der Blockausgang wird an den nächsten Block weitergereicht.
- Beide Pfade teilen Tokeninventar, Konfiguration, Gewichtsstand und bereits in FP32 dekodierte Kontext-, PLE- und Mischerparameter sowie PLE-Zeilen. Die anschließende Umwandlung in FP64 kann dort verlorene Präzision nicht wiederherstellen. Gemeinsam falsch interpretierte Parameter oder Modellgleichungen können den Vergleich bestehen.

## Messwerte

Pro Folge gibt es 34 Messstellen. Zur Einbettung und zum PLE-Ausgang kommen je Block acht Größen hinzu. Das sind gemischter Eingang, Attention-Zweig, Residualzustand, MLP-Eingang, Injektionsfaktoren, kombinierter Expertenausgang, Blockausgang und Auslese.

| Vergleich | Größter relativer Fehler | Messstelle des Maximums | Geordnete Top-8 identisch |
|---|---:|---|---:|
| Zwei Token, FP32 gegen FP64 | 1,7317 × 10⁻⁶ | Auslese nach Block 3 | 8/8 |
| Sechs Token, FP32 gegen FP64 | 1,5183 × 10⁻⁶ | Expertenausgang in Block 2 | 24/24 |
| Präfix in FP32 | 9,1632 × 10⁻⁷ | Auslese nach Block 4 | 8/8 |
| Präfix in FP64 | 0 | Alle Messstellen gleich | 8/8 |

Die beiden Präfixprüfungen verwenden die bereits berechneten Auswahlen. Die 16 zusätzlichen Vergleiche zählen daher getrennt. Die Einbettungen stimmten auf beiden Folgen exakt überein. Nach PLE betrug die maximale Abweichung 4,8612 × 10⁻⁷ beziehungsweise 9,8448 × 10⁻⁷.

| Weitergereichter Zustand | Zwei Token | Sechs Token |
|---|---:|---:|
| Nach Block 1 | 4,0819 × 10⁻⁷ | 4,2348 × 10⁻⁷ |
| Nach Block 2 | 4,9706 × 10⁻⁷ | 9,8776 × 10⁻⁷ |
| Nach Block 3 | 5,3548 × 10⁻⁷ | 9,6639 × 10⁻⁷ |
| Nach Block 4 | 5,3569 × 10⁻⁷ | 9,6162 × 10⁻⁷ |

Die Auslese nach Block 4 wich um höchstens 1,2689 × 10⁻⁶ beziehungsweise 1,1895 × 10⁻⁶ ab. Das Gesamtmaximum in der früheren Auslese des dritten Blocks liegt außerhalb des weitergereichten Zustands.

## Wie empfindlich ist die Prüfung?

Sieben lokale Tests verwenden eine verkleinerte Front mit den echten Attention- und PLE-Funktionen. Ein einfacher linearer Ersatz für die Experten erlaubt gezielte Eingriffe. Die echten Expertengewichte prüft der oben verlinkte R2-Lauf.

- Eine Änderung um 10⁻¹¹ an einem Kanal im ersten Expertenausgang bleibt nach einer FP32-Rundung des ersten Blockausgangs unsichtbar. In FP64 ist sie nach PLE, am dritten MLP-Eingang und in der vierten Auslese noch nachweisbar. Ein erzwungener FP32-Rückgabewert der PLE-Referenz löst einen Fehler aus.
- Ein Tausch der letzten beiden Experten am letzten Token des vierten Blocks kippt die Entscheidung bei unverändertem Zahlenwert. Ein Fehler im mittleren Token bleibt zwischen zwei millionenfach größeren Nachbarwerten sichtbar.
- Gegenläufige Änderungen der Auslese um jeweils 7 × 10⁻⁵ bestehen einzeln den Präzisionsvergleich und scheitern am Präfixvergleich. Auslassen von PLE erzeugt einen reproduzierbaren negativen Bericht. Eine Wiederholung mit wiederhergestelltem PLE erkennt die Änderung.

## Nachbau und Grenzen

Im geprüften Commit den [Workflow](../.github/workflows/pt11dp-reference.yml) auf einem frischen Linux-System mit Python 3.12 ausführen. Für einen lokalen Nachbau im Repository-Stamm zuerst diese Umgebung einrichten.

```bash
export PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m pip install numpy==2.3.5
python -m unittest discover -s tests -p test_reference11dp.py
```

Danach den vollständigen Vorbereitungsschritt „Check and detach on the published data, then discard source files“ aus dem Workflow übernehmen. Er benötigt Netzwerkzugriff und ein noch nicht vorhandenes Verzeichnis `detached`. Er lädt die R2-Revision `5b39047f897f55256877fd3b2c8127516fe4d198`, prüft und extrahiert die Gewichte und entfernt die temporären Quellen. Die Front, vier MLP-Dateien und 5.040 vorbereiteten PLE-Zeilen belegen zusammen 1.145.460.246 Byte ohne Rezept. Anschließend in getrennten Prozessen ausführen.

```bash
python -u scripts/reference11dp.py --out detached --run
python -u scripts/reference11dp.py --out detached --replay
python -c "import json; assert json.load(open('detached/report.json'))['technical']['accepted'] is True"
sha256sum detached/report.json
```

Der zweite Prozess vergleicht den Bericht einschließlich der Prüfsummen aller Zwischenzustände byteweise. Die FP64-Werte gehen dabei mit voller Genauigkeit in die Prüfsumme ein. Auch ein negativer Befund kann reproduzierbar sein, deshalb wird die Abnahme separat geprüft. Der archivierte Bericht hat die SHA-256-Prüfsumme `c74fe4f745ba667fc35f5a0f29d28b744c97ced81857222cde62b9aa2c5037e8`. Bytegleichheit über verschiedene Rechenplattformen ist nicht belegt.

**Offen bleiben** der Abgleich mit der ursprünglichen Laufzeit, längere und vielfältigere Texte, PLE-Zugriff außerhalb der vorbereiteten Tabelle, unabhängige fachliche Interpretation und die Zielhardwaremessung. Aus diesem Versuch folgt keine Aussage über zusätzlichen Sprachnutzen oder eine Freigabe zur Weitergabe der Gewichte.
