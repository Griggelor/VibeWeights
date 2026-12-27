# PT11DU bis EA3 · Rollen lernen und Verweise prüfen

[Einstieg](MODULAR_COMPETENCE_TRANSFER.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Archiv mit neun Berichten](evidence/pt11/roles11du/index.json) · [Ausgangsstand](https://github.com/Griggelor/VibeWeights/commit/d165dff123c7a57b450a213f982c16241672c6fa)

## Schnellprüfung

In der Projektwurzel mit Python 3.12 ausführen. Die Prüfer benötigen nur die Standardbibliothek. Sie prüfen die Zuordnung der Dateien zu den angegebenen Prüfsummen, Zählweisen, Wiederholungen und die wichtigsten Vergleiche. Der zweite Prüfer gleicht auch die DV-Zufallsauswahl mit dem DX2-Vergleich je Startwert ab. Ein lokal stimmiger Bericht beglaubigt keine externe Quelle. Die GitHub-Jobs stehen im Index.

```sh
python -B docs/evidence/pt11/recipient11dm/verify.py
python -B docs/evidence/pt11/roles11du/verify.py
```

Erwartet werden sieben und neun geprüfte Berichte. Bei fehlenden oder veränderten Dateien bricht die Prüfung ab. Die neue Serie umfasst acht Rechenläufe. DX liefert zwei Berichte. Frühere Versuchsstände und die erste Auswertung der drei EA2-Varianten bleiben im [Journal](DEVELOPMENT_LOG.md) und in den Einzelberichten unterscheidbar.

## Lokalen Leser vollständig neu aufbauen

Linux oder kompatible Shell auf x86-64, Python 3.12 mit NumPy 2.3.5. Die GitHub-Rechnung verwendet einen CPU-Thread, einen festgelegten OpenBLAS-Kern und dieselben NumPy-Einstellungen für die Reproduktion der Gewichte. Auf anderer Hardware den Kern nur setzen, wenn die CPU ihn unterstützt. Bytegleichheit außerhalb der geprüften Umgebung ist offen. Windows-Hinweise in [CY](COURSE11CY.md).

```sh
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m pip install numpy==2.3.5
python -W error -m unittest discover -s tests -p 'test_*11*.py'
work=$(mktemp -d)
set -e
for step in curriculum11dg context11dk compare11dr remedy11dt study11du refer11dz
do
  python -u "scripts/$step.py" fit --out "$work"
done
for step in study11du refer11dz retain11ea parallel11ea2
do
  python -u "scripts/$step.py" run --out "$work"
  PYTHONHASHSEED=122 python -u "scripts/$step.py" replay --out "$work"
done
python -u scripts/paired11dw.py --out "$work"
PYTHONHASHSEED=122 python -u scripts/paired11dw.py --out "$work" --replay
for step in fit run replay
do
  PYTHONHASHSEED=122 python -u scripts/choose11dv.py "$step" --out "$work/choice"
done
for name in roles paired contrast attributes parallel
do
  cmp "$work/$name.json" "docs/evidence/pt11/roles11du/$name.json"
done
cmp "$work/choice/choice.json" docs/evidence/pt11/roles11du/choice.json
```

Der Aufbau lernt und speichert lokale Köpfe aus den mitgelieferten Lehrformen. Prüfsummen in den Skripten binden die einzelnen Ladevorgänge. Bei erneutem Training ein frisches Zielverzeichnis anlegen. Die erzeugten Gewichte bleiben im Arbeitsverzeichnis. Eine bereits vorhandene Datei bei einer Ersterstellung führt absichtlich zum Abbruch. Die Wiederholungen in eigenen Prozessen benötigen keinen Lehrer für die Vorhersage. Die Skripte laden auch Prüfvorlagen und, zur Kontrolle auf Überschneidungen, Lehrtexte. Das ist keine Messung der Speichernutzung eines ausgelieferten Assistenten.

### Minimaler Aufruf nach dem Aufbau

```sh
python - "$work" <<'PY'
from dataclasses import replace
from pathlib import Path
import sys
import refer11dz as dz
from vibeweights.attribute11ea import Open

root = Path(sys.argv[1])
base = replace(dz.du.observers(root)['context'], occupations=frozenset())
extra = dz.Extension.load(root/'linked.dz', dz.PINS['linked'], base.model)
active = replace(base, model=Open(extra, parallel=True, strict=True))
text = 'With Nina as the tailor and Paul as the dentist Zoe salutes the dentist'
assert active.discover(text, ('Zoe', 'Paul')) == ('Zoe', 'salutes', 'Paul')
assert active.discover(text, ('Zoe', 'Nina')) is None
assert replace(active, model=active.model.parent.base) == base
PY
```

Die drei registrierten Namen kommen aus dem Versuchsaufbau. In der EA-Bedingung liefert der Host ein vollständiges Verzeichnis ohne Rollenangaben. Berufsbezeichnungen beschreiben hier die benannten Personen. Eine zusätzliche anonyme Person ist ausgeschlossen. In der separaten DU-Berufsprobe hat eine Berufsbezeichnung eine andere Bedeutung. Diese Unterscheidung trifft bisher der Versuchsaufbau. Das ist eine offene Aufgabe für den Empfänger. Die Eingangsprüfung ist auf einfache englische Texte mit genau einem erkannten Prädikat zugeschnitten. Sie kann ein unbekanntes großgeschriebenes Wort am Satzanfang für einen gewöhnlichen Satzanfang halten. Das Verzeichnis und die Ein-Ereignis-Annahme dürfen daher nicht aus dem Erfolg auf den Proben abgeleitet werden.

Die Verbindungsstelle für den Host ist weiterhin [EventExpert](../src/vibeweights/event11dh.py). Der Leser wird nur auf Anforderung über `observer` eingebunden. Für zwei Beobachtungen gehört ein passendes `PairGate` dazu. Die [Aufrufe](../scripts/retain11ea.py) über die Environment prüfen alle drei Namenspaare, beide Regelrichtungen und beide Vorzeichen. Ohne Validator bleiben sie Hypothesen.

## Cale mit Originalgewichten nachrechnen

Die getrennten Workflows [DX](../.github/workflows/pt11dx-native.yml) und [DX2](../.github/workflows/pt11dx2-relay.yml) sind über `workflow_dispatch` auf dem Forschungszweig wiederholbar. Sie enthalten den kompletten Download- und Aufrufweg. Nur für diese beiden Läufe sind Netz, Zugriff auf den festgelegten R2-Stand und mehrere GB temporärer Speicher nötig. Der Download bezieht Konfiguration, Metadaten, Tokenizer, Backbone und ersten Shard aus der festgelegten Revision. Keine fremden Startskripte. Lokaler Export eines Blocks und Laden über die erwarteten Prüfsummen. Kein PLE, kein GPU-Pfad und keine MLX-, Torch- oder Transformers-Ausführung. Nach dem Export verschwinden die Quelldateien. Vor der Schülerprüfung wird auch der exportierte Block entfernt. Nur JSON-Ergebnisse werden als Artefakte gespeichert. Keine Gewichte im Repository.

| Versuch | Vergleich und erwarteter Befund | Beleg |
|---|---|---|
| DU | 720 statt 360 vollständige Berichte, 144 gesperrt | [Rollen](PT11DU_RESULTS.md) |
| DV | 160 Auswahlen, 480 gespeicherte Stände, Hauptziel verfehlt | [Fragen](PT11DV_RESULTS.md) |
| DW | 10 von 12 Paaren korrekt, 10 von 12 gemeinsame Falschaussagen bestätigt | [Zwei Berichte](PT11DW_RESULTS.md) |
| DX und DX2 | Zuerst algebraische Identität, dann veränderte Gewichte bei höheren Kosten | [Spender](PT11DX_RESULTS.md) |
| DY und DZ | Breite Gegenprobe und abnehmbarer 4.594-Byte-Kopf | [Verweise](PT11DZ_RESULTS.md) |
| EA bis EA3 | Neue Beschreibungen, Korrektur der Wortstellung und Fehlaktivierungen | [Transfer](PT11EA_RESULTS.md) |

Die Wiederholungshinweise ersetzen keine Hardwaremessung auf Strix Halo. Offene Aufgaben einschließlich Originalvergleich, Lizenzprüfung vor Weitergabe von Gewichten und Zielhardware stehen im [Backlog](BACKLOG.md).
