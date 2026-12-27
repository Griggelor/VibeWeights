# PT11DM bis DT · Messlabor und Wiederholung

[Einstieg](MODULAR_COMPETENCE_TRANSFER.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Offene Arbeiten](BACKLOG.md) · [Sieben archivierte Läufe](evidence/pt11/recipient11dm/index.json)

## Berichte ohne Modelle prüfen

In der Projektwurzel mit Python 3.12 ausführen. Die zwei Prüfer verwenden nur die Standardbibliothek. Die erste Zeile prüft elf ältere Berichte. Die zweite prüft die sieben neuen Berichte, ihre Referenzen auf frühere Ergebnisse und die Prüfsummen der Neustarts. Bei einer isolierten Kopie ohne Schwesterarchiv entfällt der zusätzliche Abgleich mit den älteren Dateien. Zur Herkunft die Commitstände und Jobprotokolle des Index hinzunehmen. Lokale Prüfsummen allein beglaubigen keine fremden Daten.

```sh
python -B docs/evidence/pt11/matching11df/verify.py
python -B docs/evidence/pt11/recipient11dm/verify.py
```

**Umgebung der Rechenversuche.** Linux, Python 3.12, NumPy 2.3.5. Die GitHub-Läufe nutzen eine CPU mit expliziten BLAS-Einstellungen. Für den Nachbau ein leeres Arbeitsverzeichnis als Ziel und eine eigene Python-Umgebung verwenden. Die Kommandos unten gehen von der Projektwurzel aus.

```sh
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m pip install numpy==2.3.5
python -W error -m unittest discover -s tests -p "test_*11d[f-t].py"
```

In Windows PowerShell die Umgebungsvariablen wie in [CY](COURSE11CY.md) setzen, darunter `$env:PYTHONPATH = "src;scripts"`. Den BLAS-Kern nur auf kompatibler Hardware erzwingen. Es gibt keinen Nachweis bytegleicher Fließkommaergebnisse auf anderer Hardware. Das vollständige Regressionskommando ist `python -m unittest discover -s tests -p "test_*11*.py"`. Die Workflows prüfen Studio und Browser zusätzlich.

## Nur lokale Köpfe, ohne R2

[DN](../.github/workflows/pt11dn-lineage.yml) nutzt die archivierten DG2- und DH2-Ergebnisse. [DT](../.github/workflows/pt11dt-revision.yml) baut den lokalen Leser und seine Lektionen neu auf, startet mit gespeicherten Komponenten und prüft die Korrektur. Keine Daten aus einem Gewichtsmodell erforderlich. Die beiden Abschnitte verwenden getrennte neue Verzeichnisse. Eine Wiederholung bei vorhandenen Ergebnissen braucht nur die jeweilige Replay-Zeile.

```sh
python scripts/lineage11dn.py --out run11dn
python scripts/lineage11dn.py --out run11dn --replay
mkdir run11dt
python scripts/curriculum11dg.py --out run11dt fit
python scripts/context11dk.py --out run11dt fit
python scripts/compare11dr.py --out run11dt fit
python scripts/remedy11dt.py --out run11dt fit
python scripts/remedy11dt.py --out run11dt run
python scripts/remedy11dt.py --out run11dt replay
```

## Echte abgelöste Wortköpfe

[DM](../.github/workflows/pt11dm-gaps.yml) · [DO und DQ](../.github/workflows/pt11do-host.yml) · [DR](../.github/workflows/pt11dr-contrast.yml) · [DS](../.github/workflows/pt11ds-agreement.yml)

Die automatischen Versuche laden die zwei Originaldateien der festgelegten [R2-Revision](https://huggingface.co/parkingsoman/Qwen4-35B-A3B-5.9B-Reasoning-Core-MLX/tree/5b39047f897f55256877fd3b2c8127516fe4d198) in ein temporäres Verzeichnis. Sie entfernen die Originale nach dem Export. Veröffentlicht werden Messberichte. Für den manuellen Lauf `tiktoken.model` und `backbone.safetensors` unter `input/r2` bereitstellen. Die Umbenennungen verschieben ausschließlich die in diesem Versuch frisch erzeugten Zwischenstände. Die Originaldaten bleiben erhalten. Die Befehle setzen voraus, dass `local` und `held` noch nicht existieren.

```sh
python scripts/demand11de.py --model-dir input/r2 --out local
python scripts/curriculum11dg.py --out local fit
python scripts/context11dk.py --out local fit
python scripts/lexical11dj.py --out local fit
python scripts/cancel11dl.py --out local fit
python -c "from pathlib import Path as P; P('held').mkdir(); P('local/relations.safetensors').rename('held/relations.safetensors'); P('local/sparse.vw').rename('held/sparse.vw')"
python scripts/gaps11dm.py --out local
python scripts/gaps11dm.py --out local --replay
python scripts/adapt11do.py --out local fit
python scripts/adapt11do.py --out local run
python scripts/adapt11do.py --out local replay
python scripts/compare11dr.py --out local fit
python scripts/compare11dr.py --out local run
python scripts/compare11dr.py --out local replay
python scripts/confirm11ds.py --out local
python scripts/confirm11ds.py --out local --replay
```

**Erwarteter Zustand.** Die Wörter werden in den Vergleichswegen mit DJ oder DL2 durch gespeicherte Projektionen bewertet. Die eigene DR-Variante braucht keine Wortprojektion. Keine Installation von MLX, Torch oder Transformers. `VWRESULT replay` enthält den SHA-256-Wert des ersten Berichts nach bytegleichem Vergleich. Ein Neustart ohne Abweichung kann auch ein negatives Forschungsergebnis bestätigen. Bei unerwarteten Prüfsummen zuerst Python-, NumPy-, Prozessor- und Datenstand abgleichen.

## Vier native Kontextblöcke

Der [DP-Workflow](../.github/workflows/pt11dp-reference.yml) braucht zusätzlich die Konfiguration, den ersten Experten-Shard und PLE-Daten. Er ist unabhängig vom Wortvergleich. [Anleitung und gemeinsam benutzte Eingangsdaten](PT11DP_RESULTS.md#nachbau-und-grenzen). Die beiden vorbereiteten Folgen dienen dem numerischen Vergleich. Ein vollständiger Originaldurchlauf und die Messung von Latenz, Spitzenbedarf, Leistungsaufnahme und parallelem Betrieb auf Strix Halo bleiben offen.

## Eingrenzung

Die Laboraufrufe geben Namen, Lernwelt, gegensätzliche Regeln und bei DS eine Vorgangskennung samt Zuordnung der Quellen vor. Im Host ist kein Freigabevalidator installiert. Der Test verlangt unveränderte Fakten und überprüft Hypothesen separat. Der neue Pfad wird nur bei ausdrücklicher Ausstattung des jeweiligen Experten benutzt. Für normale Beobachtungen bleiben die beiden optionalen Argumente `observer` und `gate` leer.
