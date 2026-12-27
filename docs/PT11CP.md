# PT11CP · Ein Gewichtskern unter eigenen Köpfen

> Den anschließenden Versuch mit **echten veröffentlichten Modellgewichten** dokumentiert [CR](PT11CR_RESULTS.md). Die hier beschriebenen Formattests bleiben eigenständige Kontrollen. [Laboranleitung](COURSE11CN.md).

**Entscheidung für das Labor.** Bei überlappenden Anfragen lohnt es sich, die betroffenen Eingaben einmal gemeinsam zu transformieren. Direkt vor affinen Ausgabeköpfen lässt sich die hier geprüfte lineare Transformation auch vollständig in deren Gewichte übernehmen. Die bisherigen Köpfe bleiben für die Rücknahme erhalten. Die Messung belegt den Rechenweg. Ob die übertragenen Gewichte beim Schlussfolgern helfen, bleibt offen.

## Anschluss und Grenzen

[Expert](../src/vibeweights/expert11cp.py) nimmt einen vertrauenswürdigen nativen Rechenoperator und eine Abbildung von Kopfnamen auf Gewichtsmatrix und Bias entgegen. Die Köpfe verwenden den vorhandenen [PT11BR-Auslesepfad](../src/vibeweights/relay11br.py). Die Messköpfe aus `probes()` sind zwei fest initialisierte Projektionen ohne fachliche Bedeutung. Ein separater Test nutzt lokal gelernte PT11BR-Köpfe. Für diese Schnittstelle hat jeder Eingabezustand 2.048 endliche FP32-Werte. Die Schicht muss jede Zeile unabhängig bearbeiten. Der Versuch enthält keine Abbildung von Rohtext auf solche Zustände.

Die [Umgebung](../src/vibeweights/environment.py) ruft `relevant` und `forward` auf. Ein Experte reagiert nur auf `cp.state` zusammen mit `cp.ask.<name>` gleich `(1,)` im eigenen Geltungsbereich. Er schlägt `cp.out.<name>` vor. Nur unabhängige Prüfer der Umgebung können diese Vorschläge als Fakten bestätigen. Die Anfragen sind explizite Messvorgaben. Freie Beteiligung und ein gelernter Router bleiben offen. Die ursprüngliche ABI lädt Torch erst in den beiden Methoden, die tatsächlich Tensoren verwenden. Der NumPy-Pfad benötigt es dadurch nicht.

[Population.run](https://github.com/Griggelor/VibeWeights/blob/b4624404594d9e847cfe42a73cd39cf94e3ab667/src/vibeweights/population.py) nutzt dieselbe Umgebung für zugelassene residente Experten. PT11CP instanziiert sie auf einer isolierten Gruppe. Die Aufnahme in den Katalog, die [soziale Erweiterung](https://github.com/Griggelor/VibeWeights/blob/b4624404594d9e847cfe42a73cd39cf94e3ab667/src/vibeweights/social_learning.py) mit ihren speziellen Kerntypen, die Hörpopulation mit 480 Eingabewerten und Studio bleiben unverändert. Damit bleiben technische Konstruktion, Erprobung und produktive Freigabe getrennt. Es gibt keine automatische Geburt einer aktiven Revision.

## Vergleich und Kontrolle

`compare(kernel, x, heads, requests)` verwendet in allen Armen dieselbe Kerninstanz, dieselben Kopfwerte und booleschen Anforderungsmasken. Die Reihenfolge der angeforderten Zeilen bleibt erhalten. Ohne explizite Vorgaben wechseln sich beide Köpfe, links, rechts und kein Kopf ab. Die Identität ersetzt den Kern als Kontrolle. Bei fehlenden Beobachtungen ist die maximale Abweichung unbekannt.

Ein zusätzlicher lokaler Durchlauf verwendete die archivierten Faktoren `cal10_0_0` und `cal10_0_1`, 64 synthetische Normalvektoren und die zwei Messköpfe.

| Ausführung | Kernaufrufe | Zeilen im Kern | Zeilen über alle Köpfe |
|---|---:|---:|---:|
| Getrennte Experten | 2 | 64 | 64 |
| Gemeinsame Schicht für alle Eingaben | 1 | 64 | 64 |
| Gemeinsame Schicht bei Bedarf | 1 | 48 | 64 |

In diesem Muster entfallen 16 von 64 Kernzeilen. Die maximale Differenz aller angeforderten Kopfausgaben betrug null. Gegenüber dem unveränderten Eingang wechselte zweimal das größte Ausgabefeld. Ohne Zielwerte lässt sich keine Verbesserung ableiten. Die Zeilenzahl ist kein Zeit- oder Speicherbenchmark. Bei disjunkten Anfragen entfällt der Vorteil gegenüber getrennten Experten in der Zahl der Kernzeilen.

`verify_environment` prüft beide Ausgaben der ersten Zeile gegen eine unabhängig berechnete Referenz. Getrennt waren zwei Schritte nötig, gemeinsam einer. Beide Male wurden zwei Vorschläge bestätigt, maximale Abweichung 9,01 × 10⁻⁷ oder kleiner. Nach Entfernung aller Kandidaten blieb die Umgebung ohne Vorschlag bei `STAGNATION`. Der Kontrollfall mit einem Fehler allein im zweiten Kopf muss auch dann scheitern, wenn das eigentliche Ziel bereits korrekt ist.

Für den linearen Restterm vor dem Ausgabekopf gilt mit Zeilenvektoren

```text
(x + s (x L) R) W + b = x (W + s L (R W)) + b
```

`fold` berechnet die rechte Matrix in Float64. Das Ergebnis enthält weder die Faktoren noch einen Verweis auf die Ausgangsgewichte. Die maximale Abweichung gegenüber expliziter FP32-Ausführung lag über alle 64 Zeilen und beide Köpfe unter 7 × 10⁻⁷. Bei neuen Köpfen muss erneut gefaltet werden. Eine nichtlineare Zwischenschicht, dynamische Auswahl oder eine andere Eingabebasis würde einen neuen Nachweis erfordern.

## Nachbau

Aus dem Repository mit Python 3.12.16, NumPy 2.3.5 und einem OpenBLAS-Thread liefen die 12 CP-Tests und 14 bestehende Vergleichstests in 1,144 Sekunden erfolgreich, ohne Überspringen. Darunter sind alle 256 Maskenkombinationen für zwei Köpfe auf vier Zeilen, ungültige Kernantworten, Zuständigkeitsgrenzen, Abbruch beim Schrittlimit und ein neuer isolierter Prozess mit einem synthetischen Operator. Die Torch-Tensormethoden liefen später erfolgreich in einer [separaten Umgebung](https://github.com/Griggelor/VibeWeights/actions/runs/52105150939/job/161115087417).

```sh
PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 python -m unittest test_expert11cp test_core11cg test_relay11br
```

Für den zusätzlichen Messlauf die lokale [Archivdatei](PT11CN_PLAN.md) im Arbeitsverzeichnis bereitstellen. Die Quelldatei ist vor der Rechnung geschlossen. Das Beispiel prüft die festgehaltene Datei und importiert keinen fremden Modellcode.

```python
import numpy as np
from vibeweights.tensor11cn import SafeTensorSet
from vibeweights.expert11cp import compare, verify_environment, probes, fold

path = 'stream_cross.safetensors'
digest = 'bf8fffd8140240d06dc8fc712d13d69ba29696a34a74111db6fbfff4a1847f76'
with SafeTensorSet([path], expected={path: digest}) as data:
    d, p = data['cal10_0_0'], data['cal10_0_1']

def kernel(x):
    return x - 0.5 * (x @ p.T) @ d.T

x = np.random.default_rng(413).standard_normal((64, 2048)).astype('f')
print(compare(kernel, x))
ref = x[0] - 0.5 * np.einsum('i,ij,jk->k', x[0], p.T, d.T, dtype=np.float64)
print(verify_environment(kernel, x[0], ref.astype('f')))
for name, (w, bias) in fold(probes(), p.T, d.T).items():
    print(name, abs(x @ w + bias - kernel(x) @ probes()[name][0]).max())
```
