# PT11DF bis DL2 · Versuche wiederholen und prüfen

[Einstieg](MODULAR_COMPETENCE_TRANSFER.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Backlog](BACKLOG.md) · [Laufverzeichnis mit Commit, Job und SHA-256](evidence/pt11/matching11df/index.json)

## Messberichte ohne Modell prüfen

Ab Projektwurzel mit Python 3.12. Die erste Prüfung braucht nur die Standardbibliothek. Sie prüft alle elf Berichte gegen die SHA-256-Werte der zweiten Prozesse, gemeinsame Elternstände, Auskunftsentzug, Urteilsfolgen, Untergruppen und Paketgrößen. Für den Herkunftsnachweis die im Index verlinkten Workflow-Jobs hinzunehmen. Ein mitgeänderter Index allein ist keine unabhängige Vertrauensquelle.

```sh
python -B docs/evidence/pt11/matching11df/verify.py
```

Erwartet wird `11 reports verified`. Bei der Entwicklung wurden eine veränderte Zahl veröffentlichter Fakten und eine zusammen mit der Prüfsumme veränderte Zahl separat erkannt. Die Tests der Forschungsreihe laufen mit der [Umgebung und den Quelldateien aus CY](COURSE11CY.md).

```sh
python -m unittest discover -s tests -p "test_*11*.py"
```

In Bash vor den Modellversuchen `export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1` setzen. Unter PowerShell `$env:PYTHONPATH = "src;scripts"` und die weiteren Variablen wie in CY setzen. NumPy 2.3.5. Die Originaldaten stammen aus [R2, Revision 5b39047f](https://huggingface.co/parkingsoman/Qwen4-35B-A3B-5.9B-Reasoning-Core-MLX/tree/5b39047f897f55256877fd3b2c8127516fe4d198). Die automatischen Läufe verwenden CPU, explizite BLAS-Einstellungen, geprüfte Quelldateien und getrennte Prozesse. Sie stellen ausschließlich Messberichte bereit. Die hier beschriebenen Ausgabeordner müssen neu sein. Bei manuellen Versuchen bleiben die vom Anwender bereitgestellten Originaldateien erhalten.

## Rollen, Nachfrage und echter Host

Nur `tiktoken.model` und `backbone.safetensors` unter `input/r2` erforderlich. [DF](../.github/workflows/pt11df-matching.yml) · [DG](../.github/workflows/pt11dg-roles.yml) · [DG2](../.github/workflows/pt11dg2-curriculum.yml) · [DH](../.github/workflows/pt11dh-feedback.yml) · [DH2](../.github/workflows/pt11dh2-invariant.yml) · [DH3](../.github/workflows/pt11dh3-event.yml)

```sh
python scripts/demand11de.py --model-dir input/r2 --out local
python scripts/demand11de.py --out local --run
python scripts/matching11df.py --out local
python scripts/matching11df.py --out local --replay
python scripts/roles11dg.py --out local fit
python scripts/roles11dg.py --out local run
python scripts/roles11dg.py --out local replay
python scripts/curriculum11dg.py --out local fit
python scripts/curriculum11dg.py --out local run
python scripts/curriculum11dg.py --out local replay
python scripts/clarify11dh.py --out local
python scripts/clarify11dh.py --out local --replay
python scripts/plan11dh.py --out local
python scripts/plan11dh.py --out local --replay
python scripts/events11dh.py --out local
python scripts/events11dh.py --out local --replay
```

Für den kürzesten Hosttest genügen der erste Export, die Unterrichtswahl mit `curriculum11dg.py --out local fit`, die einmalige Planung mit `plan11dh.py --out local` und die beiden Ereignisläufe. Die [positiven und negativen Beispiele](../scripts/events11dh.py) zeigen die Signalform und die erwartete Enthaltung. Die Environment hat hier absichtlich keinen Freigabevalidator. Der Hosttest prüft Hypothesen und unveränderte Fakten.

## Vierter Block

[DI](../.github/workflows/pt11di-fourth.yml) verwendet zusätzlich Konfiguration, Kernmetadaten, den ersten MoE-Shard und alle drei PLE-Dateien aus der Tiefenprüfung von CY. Der Workflow verarbeitet die großen Dateien nacheinander. Die beiden Folgeprozesse brauchen nur das abgelöste Paket und die ausgewählten Zeilen. Der Abschlussbericht enthält neben den Messungen ein eigenes Feld `relations.accepted`. Ein erfolgreicher Programmlauf kann ein negatives Forschungsergebnis liefern.

```sh
python scripts/fourth11di.py --model-dir input/r2 --out detached
python scripts/fourth11di.py --out detached --run
python scripts/fourth11di.py --out detached --replay
```

## Kompakte Wortköpfe

Die folgenden Schritte bauen auf dem Ordner `local` mit dem DE-Export und dem ausgewählten DG2-Leser auf. Für einen einzelnen Lauf sind die Workflows [DJ](../.github/workflows/pt11dj-word.yml), [DK](../.github/workflows/pt11dk-context.yml), [DL](../.github/workflows/pt11dl-bounds.yml) und [DL2](../.github/workflows/pt11dl2-cancel.yml) unabhängig. Der kombinierte Ablauf spart erneute Importe. DL2 erzeugt auch den DL-Vergleich. Die Umbenennungen verschieben ausschließlich die in diesem Versuch erzeugten Dateien und verwenden neue Zielpfade.

```sh
python scripts/lexical11dj.py --out local fit
python scripts/context11dk.py --out local fit
python scripts/cancel11dl.py --out local fit
python -c "from pathlib import Path as P; P('held').mkdir(); P('local/relations.safetensors').rename('held/relations.safetensors')"
python scripts/lexical11dj.py --out local run
python scripts/lexical11dj.py --out local replay
python scripts/context11dk.py --out local run
python scripts/context11dk.py --out local replay
python -c "from pathlib import Path as P; P('local/preference.vw').rename('held/preference.vw')"
python scripts/sparse11dl.py --out local run
python scripts/sparse11dl.py --out local replay
python -c "from pathlib import Path as P; P('local/sparse.vw').rename('held/sparse.vw')"
python scripts/cancel11dl.py --out local run
python scripts/cancel11dl.py --out local replay
```

Die einzelnen CI-Läufe löschen ihre temporären Vorgänger vor der Überprüfung. Bei einem manuellen Nachbau das folgende Beispiel erst nach Vergleich der Paketprüfsumme mit dem [DL2-Lauf](evidence/pt11/matching11df/cancel.json) auf dem Referenzsystem ausführen. Andere BLAS-Bibliotheken können Rundungsunterschiede verursachen. Keinen unbekannten Pin übernehmen.

```python
from vibeweights.compact11dl import BoundedPreference

model = BoundedPreference(
    "local/bounded.vw",
    "132a1204f4086455cd9552fb9e30b9e588792880b3f87aff3936079fa61a8e37",
)
decision = model.cancelled("salutes", "desks")
print(decision)
```

1 steht für das erste Wort, −1 für das zweite und None für Enthaltung. Die Schnittstelle setzt voraus, dass genau eines der beiden Wörter das gesuchte Verb ist. Das Ergebnis ist ein Vorschlag. Für isolierte Tests mit der ursprünglichen Sechserdarstellung bleibt `SparsePreference` verfügbar. Der Versuch verändert weder die aktive Population noch das Studio.
