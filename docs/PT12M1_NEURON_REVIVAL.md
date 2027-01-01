# PT12M1 · Wann lohnt sich die Teilung eines Neurons?

1. Januar 2027 · [Ausgangsstand PT12K](https://github.com/Griggelor/VibeWeights/commit/02e24363084f57fad89468f40762534f33d88fe0) · [Roadmap](ACTIVE_ROADMAP.md) · [Backlog](BACKLOG.md#nächste-arbeitspakete)

**Entscheidung.** Der Hinweis des Projektinitiators aus „KI Updates 7“ wird ein Teilversuch von PT12M nach der Fehlerdiagnose PT12L. Zunächst an privaten, nichtlinearen Köpfen untersuchen, ob sich konkurrierende Aufgaben nach einer Teilung besser lernen lassen. Der Vorversuch prüft nur den Zeitpunkt des Eingriffs. Der aktive Schüler, die Population, der Weltbildkern und die Wirte bleiben unverändert.

## Was die Quelle trägt

[River AI, River-1-Base, 31. Dezember 2026](https://river.ai/river-1-base), Abschnitte „Live Neuron Revival“ und „Early-layer dormant capacity“. Das Team berichtet über vier Eingriffe während des Vortrainings. Es verteilte häufig genutzte SwiGLU-Einheiten auf brachliegende Plätze innerhalb der vorhandenen Kapazität. Über alle Eingriffe nennt es 269,6 Milliarden reaktivierte Parameter, einen Rückgang des inaktiven FFN-Anteils von 18,0 auf 8,8 Prozent und keinen unmittelbaren Sprung im Trainingsverlust. In den ersten 20 Schichten blieben 25,5 Prozent inaktiv. Die Zahl der Parameter des Modells steigt bei dieser Umverteilung nicht. Im selben Bericht werden weitere Änderungen am Optimierer beschrieben. Ein isolierter Kompetenzgewinn durch die Teilung lässt sich daraus nicht ableiten.

Das Prinzip des funktionserhaltenden Verbreiterns ist auch aus [Chen, Goodfellow und Shlens, Net2Net](https://arxiv.org/abs/1511.05641) bekannt. Die folgende Diagnose ist unser eigener vereinfachter Versuch an einer tanh-Schicht. Sie reproduziert weder Rivers Trainingsverfahren noch dessen Definition von Inaktivität. Wir verwenden dafür keine River-Gewichte.

## Was zu VibeWeights passt

* [PT11H](PT11H_RESULTS.md) hat bereits funktionserhaltendes Wachstum. [grow](../src/vibeweights/sprout11h.py) erzeugt eine lokale Einheit an einem überraschenden bestätigten Beispiel mit Ausgangsgewicht null. Die Teilung würde einen bereits bewährten Merkmalsdetektor erben. Der bisherige Lernschritt verändert nur die Koeffizienten. Identische Zentren und Radien blieben redundant und veränderten die Normierung der Updates. Eine spätere Spezialisierung muss daher explizit geprüft werden.
* [PT12I](PT12I_RESULTS.md) enthält ein [neuronales Vergleichsmodell](../src/vibeweights/auxiliary12.py) mit 32 verborgenen Einheiten. Dort lässt sich der Eingriff isolieren. Sein aktuelles Format verlangt genau 32 Einheiten. Eine breitere Variante benötigt einen eigenen versionierten Leser und Tests für alte Stände.
* Die erfolgreichen [rekurrenten Ziffernprogramme](../src/vibeweights/discover12.py) und [linearen Neuronen](../src/vibeweights/induce12.py) haben keine entsprechende verborgene Schicht. Eine bloße Verdopplung eines linearen Terms erschließt keine neue Regelklasse. Das Entdecken neuer Operationen und Zustandsübergänge bleibt das Hauptziel von PT12M.

## Lokale Gegenprobe vor der Roadmap-Entscheidung

Aus den [archivierten Qwen3-Antworten](evidence/pt12/reason/captures.json) wurden die 18 bisherigen Modelle ohne zusätzliche innere Lehrziele neu trainiert. Drei Wirte, zwei Aufgaben, je drei Starts und 96 lokale Lehrbeispiele. Zur Auswahl der Einheiten dient ausschließlich der mittlere absolute Beitrag zum Ausgang auf diesen 96 Eingaben. Das ist eine Heuristik. Für die Funktionsprüfung betrachten wir alle 1.000 dreistelligen Eingabevektoren von 0 bis 9 pro Koordinate. Für fachliche Treffer zählen nur die zulässigen Zustände, also 200 Eingaben je A-Modell und 400 je B-Modell. Der Vergleich enthält auch Unterrichtseingaben und ist keine neue Transferprüfung.

**Freier Platz.** Ein Ausgangsbeitrag v·h(x) wird durch zwei identische Beiträge mit jeweils halbem Ausgangsgewicht ersetzt. Eingangsgewichte und Bias bleiben identisch. Für eine additive Ausgabeschicht gilt die Gleichheit vor dem nächsten Update. Die simulierte Verbreiterung um eine freie Einheit erhält alle 18.000 gerundeten Modellantworten und die ungerundeten Summen bis 10⁻¹² absolut. Das ist eine algebraische Kontrolle außerhalb des 32er-Lesers.

**Schwächsten Platz überschreiben.** Keine der 576 untersuchten Einheiten hatte auf dem ganzen Raster Beitrag null. Beim Ersetzen der schwächsten Einheit fehlt anschließend genau ihr vorheriger Beitrag. Die gerundeten Ergebnisse wurden mit dem vorhandenen Leser überprüft.

| Aufgabe | Modellfälle | Geänderte Antworten | Richtig zu falsch | Falsch zu richtig |
|---|---:|---:|---:|---:|
| A | 1.800 | 3 | 3 | 0 |
| B | 3.600 | 158 | 50 | 35 |
| Gesamt | 5.400 | 161 | 53 | 35 |

Elf der 18 Modelle verlieren mindestens einen Treffer. Die übrigen 73 Änderungen sind Wechsel zwischen falschen Antworten. Eine selten oder schwach beitragende Einheit kann eine entscheidende Ausnahme tragen. Die Messung belegt weder einen Nutzen nach weiterem Lernen noch einen Mangel an Kapazität im aktuellen Modell.

## Geplanter Versuch

1. **Bedarf erkennen.** Unter PT12L zwischen falschem Unterricht, fehlender Rechenoperation und echtem Kapazitätskonflikt unterscheiden. Über mehrere Lernfenster Aktivierung, Ausgangsbeitrag, verbleibende Fehler und entgegengesetzte Lernsignale verschiedener Aufgabengruppen erfassen. Häufigkeit allein als Vergleich verwenden. Bei stabilem Erfolg muss der Kopf unverändert bleiben dürfen.
2. **Platz wählen.** Zuerst eine neue private Einheit oder einen beweisbar wirkungslosen Platz verwenden. Bei festem Budget eine nur schwach genutzte Einheit zunächst getrennt deaktivieren und ihren Verlust je Fach, früherem Wirt und seltener Fähigkeit messen. Eine eventuelle Entfernung ist eine eigene Entscheidung mit Rückkehrmöglichkeit. Keine garantierte Neutralität allein aus einem Messfenster folgern.
3. **Teilung isolieren.** Elternstand samt Optimierer, Abstammung und offenen Rückmeldungen sichern. Alle ausgehenden Pfade aufteilen. Zustände, ungerundete Ausgaben und Entscheidungen vor dem ersten Lernschritt und nach Neustart prüfen. Bei Abweichung abbrechen. Die Änderung der Optimiererzustände gesondert untersuchen. Für ganze Experten wäre zusätzlich der Einfluss auf Routing und Auswahl zu prüfen.
4. **Spezialisierung lernen.** Erst nach bestandener Neutralitätsprüfung die Kinder unterschiedlichen bestätigten Fehlergruppen aussetzen oder eines gezielt mutieren. Identische Zwillinge als Kontrolle mitführen. Gegen unverändertes Weiterlernen, die bisherige PT11H-Erweiterung, einen zufälligen Spender und einen gleich breiten frisch trainierten Kopf vergleichen. Bei gleicher Breite und bei gleichem Rechenbudget getrennt auswerten. Auch eine Folge starker, schwächerer und zurückkehrender Wirte prüfen.
5. **Übernahme oder Rückkehr.** Vor dem Lauf unabhängige Aufgabenfamilien und mehrere Starts festlegen. Primär neue vollständige Aufgaben nach Abkopplung messen, zusätzlich frühere und seltene Fähigkeiten, Rückmeldungsbedarf, aktive Parameter, Speicher und Laufzeit. Gegen die stärkste gleich budgetierte Alternative muss ein reproduzierbarer Vorteil bei erhaltenen Schutzfällen entstehen. Sonst Elternstand bewahren. Unter PT12J später redundante Kinder wieder zusammenführen oder entfernen und erneuten Einzelentzug prüfen.

## Nachbau der Gegenprobe

Im Projektstamm am angegebenen Stand mit Python 3.12 und NumPy 2.3.5 den folgenden Block als temporäres Skript ausführen. Unter Linux mit `PYTHONPATH=src OPENBLAS_NUM_THREADS=1 python -B -W error probe.py`. Die Spalten zeigen Wirt, Aufgabe, Start, vollständig beitragslose Einheiten, geänderte Ausgaben, Verluste und Gewinne. Keine Wirtsinferenz und kein Schreiben von Gewichten.

```python
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import numpy as np
from vibeweights import auxiliary12 as net

root = Path("docs/evidence/pt12/reason")
hashes = json.loads((root / "captures.json").read_bytes())
grid = list(product(range(10), repeat=3))
X = (np.array(grid) - 4.5) / 4.5
for host, task, seed in product(("base", "instruct", "large"), "AB", range(3)):
    path = root / (host + ".json")
    assert sha256(path.read_bytes()).hexdigest() == hashes[path.name]
    data = [(tuple(map(int, r["subject"].split("/")[1:])), int(r["answer"]))
            for r in json.loads(path.read_bytes())["rows"]
            if r["domain"] == task and r["subject"].startswith("step/")]
    assert len(data) == 96
    xs, ys = zip(*data)
    model = net.train(xs, ys, seed=seed)
    W = np.array(model["hidden"])
    v = np.array(model["output"])
    C = 10 * np.tanh(X @ W[:, :3].T + W[:, 3]) * v[:-1]
    strength = np.abs(C[[grid.index(x) for x in xs]]).mean(axis=0)
    donor, slot = int(strength.argmax()), int(strength.argmin())
    assert donor != slot
    old = C.sum(axis=1) + 10 * v[-1]
    assert np.array_equal(np.rint(old), [net.predict(model,x) for x in grid])
    after = dict(hidden=list(model["hidden"]),output=list(model["output"]))
    after["hidden"][slot] = after["hidden"][donor].copy()
    after["output"][slot] = after["output"][donor] = v[donor].item() / 2
    new = np.array([net.predict(after,x) for x in grid])
    assert np.array_equal(new, np.rint(old - C[:,slot]))
    free = np.column_stack((C,np.zeros(len(X))))
    free[:,donor] /= 2
    free[:,-1] = free[:,donor]
    assert np.allclose(free.sum(axis=1),C.sum(axis=1),atol=1e-12,rtol=0)
    assert np.array_equal(np.rint(free.sum(axis=1) + 10*v[-1]),np.rint(old))
    x,y,c = np.array(grid).T
    mask = c < (2 if task=="A" else 4)
    gold = (x if task=="A" else 3*x) + y + c
    correct = np.rint(old)==gold
    print(host,task,seed,int((C==0).all(axis=0).sum()),
          int(((new!=np.rint(old)) & mask).sum()),
          int((correct & (new!=gold) & mask).sum()),
          int((~correct & (new==gold) & mask).sum()))
```
