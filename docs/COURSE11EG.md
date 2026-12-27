# PT11EG bis EJ · Nachbau und Grenzen

[Übergabe](MODULAR_COMPETENCE_TRANSFER.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Backlog](BACKLOG.md) · [Letzter Code eb9e302e](https://github.com/Griggelor/VibeWeights/commit/eb9e302e3f28e54582cbebb9ea00871b7d45cb7f) · [Neun Berichte mit Herkunft](evidence/pt11/transfer11eg/index.json)

## Berichte ohne Spender prüfen

Aus dem vollständigen Checkout des Forschungszweigs. Python 3.12 genügt. Die drei Prüfer melden neun ältere, elf vorherige und neun neue Berichte. Das sind archivierte Messungen. Die Prüfung umfasst die gespeicherten Bytes und ausgewählte Beziehungen zwischen den Ergebnissen. Sie führt keine Modelle aus. Im Index verweisen Commit und Job auf den jeweiligen Quellstand und den ursprünglichen Lauf. Laufzeit und Speicherspitzen kommen aus den separaten Zeitzeilen. Sie sind kein Bestandteil der deterministischen Replay-Prüfsummen.

```sh
python -B docs/evidence/pt11/roles11du/verify.py
python -B docs/evidence/pt11/selection11eb/verify.py
python -B docs/evidence/pt11/transfer11eg/verify.py
```

## Empfänger von Grund auf aufbauen

Linux x86-64, Python 3.12, NumPy 2.3.5. Dieselbe BLAS-Konfiguration wie in den CPU-Jobs verwenden. Die Skripte legen Dateien exklusiv an. Immer ein frisches Arbeitsverzeichnis wählen. Die Sequenz läuft auch ohne Netz, sobald NumPy installiert ist.

```sh
set -eu
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
work=$(mktemp -d)
for step in curriculum11dg context11dk compare11dr remedy11dt study11du refer11dz route11eb contexts11eh
do
  python -W error "scripts/$step.py" fit --out "$work"
done
python -W error scripts/durable11ej.py save --out "$work"
for step in durable11ej contexts11eh more11eh2 joined11ei places11ei2
do
  python -W error "scripts/$step.py" run --out "$work"
  PYTHONHASHSEED=122 python -W error "scripts/$step.py" replay --out "$work"
done
for name in durable worlds more joined repaired
do
  cmp "$work/$name.json" "docs/evidence/pt11/transfer11eg/$name.json"
done
```

Die erste Ortsvariante ist ein absichtlich erhaltener Fehlversuch. Für dessen `places.json` die [ursprüngliche Fassung a6f3d967](https://github.com/Griggelor/VibeWeights/commit/a6f3d9670f513158e8e3b929a3f6fba7fec71093) in einem eigenen Checkout verwenden. Dort schreibt der damalige Aufruf von `places11ei2.py` den früheren Namen. Der aktuelle Code schreibt `repaired.json`. [Vorherige Versuche](COURSE11EB.md) bleiben separat nachbaubar.

## Die drei R2-Versuche

Die verlinkten Arbeitsabläufe enthalten den vollständigen CPU-Aufbau und die Befehle in ihrer tatsächlichen Ausführungsreihenfolge. Für jede Wiederholung einen eigenen entbehrlichen Checkout und ein eigenes Arbeitsverzeichnis verwenden. Mehrere Schritte verschieben Referenz- und Unterrichtsdateien vorübergehend aus der Quelle und löschen ausschließlich den neu erzeugten Spenderordner. Die Ausführungen laden R2 von der festgeschriebenen Revision und prüfen die Quelldateien. Sie erfordern freien Speicher für die angegebenen Downloadmengen und zusätzliche Arbeitsdateien.

| Einstieg | Daten und Prüfkriterium |
|---|---|
| [EG und EG2](../.github/workflows/pt11eg-budget.yml) | 6,96 GB. Vergleicht drei Listen, zwei Unterrichtsbudgets und zehn Verfahren. [Einordnung](PT11EG_RESULTS.md). |
| [EG3](../.github/workflows/pt11eg3-inputs.yml) | 2,59 GB. Lädt nur Eingangsdatei und Tokenizer. Prüft den archivierten EG-Bericht und die drei vollständigen Empfängerfolgen der Eingangsvariante. |
| [EH3](../.github/workflows/pt11eh3-axis.yml) | 2,59 GB. Bestimmt die Richtung aus den Lehrsätzen. Referenzen der neuen Gruppe erst nach Entfernen des Spenders einlesen. [Ergebnis](PT11EH_RESULTS.md). |

Die Läufe verwenden Python und NumPy. Kein fremder Modellprozess, kein Torch, MLX oder Transformers bei der Auswertung. Die Abrufskripte sind Laborwerkzeuge. Weder Spendergewichte noch daraus erzeugte Einheiten liegen im Repository. Die abgeleiteten Einheiten sind hier auf das vorab angegebene Vokabular beschränkt. Keine Aussage über die Weitergaberechte an einem Checkpoint.

## Zuständigkeit und Einsatz

- [Unterricht](PT11EG_RESULTS.md) nutzt getrennte Lehrtabellen. [Dauerhafte Reparatur](PT11EJ_RESULTS.md) setzt eine idempotente Gegenstelle mit gespeicherten Antworten voraus.
- [Kontext](PT11EH_RESULTS.md) und [Ereignispfad](PT11EI_RESULTS.md) laufen nur über die Forschungsaufrufe. Der Prüfer für gemeinsame Beobachtung verlangt dasselbe Objekt bei Aufbau und Einsatz.
- Die neue Ortsregel ist am Selektor standardmäßig ausgeschaltet. Die Tests schalten sie gezielt ein. Weder ein neuer Standardkopf noch ein automatischer Fakteneintrag wurde eingeführt. Offene Arbeiten stehen im [Backlog](BACKLOG.md#nächste-arbeitspakete).
