# PT11BC · Rückfragen im Studio und lokale Wiederholung

[Ergebnisse](PT11BC_RESULTS.md) · [Versuchsplan](PT11BC_PLAN.md) · [Kontrollierter Code-Stand](https://github.com/Griggelor/VibeWeights/commit/807bd4995c402217ec4019968a8cd8d239e1aae2) · [Branch](https://github.com/Griggelor/VibeWeights/tree/research/pt11bc-questions)

## Rückfragen ohne das Medienpaket

Ab dem Projektordner in einer Python-3.12-Umgebung mit NumPy 2.3.5. Ein Kommando pro Zeile als JSON-Zeichenkette. Der Modus liest nur die vorhandenen BB-Gewichte und die feste Rückfragewahl. Er lädt keine Kamera-, Ton- oder Werkstattdaten. Das Verzeichnis für das Beispiel muss von eigenen Notizen getrennt bleiben. „Merken“ ersetzt die eine Notiz, „Widerruf“ entfernt sie. Die beiden Befehle gelten ausschließlich für diesen Modus.

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
folder=$(mktemp -d)
python scripts/studio11ay.py --questions --personal "$folder" <<'END'
"Wie weit fährt der Wagen in 3 Sekunden ohne Halt?"
"Angabe tempo 2 m/s"
"Korrektur halt 1 s"
"Merken"
END
python scripts/studio11ay.py --questions --personal "$folder" <<'END'
"Öffnen"
"Widerruf"
"Öffnen"
END
```

Der Schüler fragt nach dem Tempo. Mit 2 m/s erhält er 6 m, mit Halt nach einer Sekunde 2 m. Nach erneutem Start ergibt die gespeicherte Aufgabe 2 m. Nach dem Widerruf erscheint „Keine Notiz vorhanden“. In PowerShell `$env:PYTHONPATH="src;scripts"` und `$env:PYTHONUTF8="1"` setzen. Der lokale Aufruf `python scripts/restart11bc.py` führt den Prozessvergleich automatisch in einem leeren temporären Verzeichnis aus.

## Browser mit dem vollständigen Studio

Den Datenordner wie unter [PT11BB](COURSE11BB.md) bereitstellen, dann `python scripts/studio11ay.py` starten. Beim freien Schüler 16521 mit 8192 Schritten den Sprachzugang **Rückfragen · Versuch** wählen. Im Browser die Eingabe ohne umschließende JSON-Anführungszeichen schreiben. Alternativ über die lokale Studio-Schnittstelle `op="chat"`, `reader="questions"`, `text` wie unten. **Messlabor · 16521** bleibt separat erreichbar. Auf einer weitertrainierten Kopie sind beide an die ursprüngliche Prüfsumme gebundenen Zugänge deaktiviert.

| Eingabe | Reaktion |
|---|---|
| `Messnotiz X Plus 10 % \| 1 0 0` | 0.9 |
| `Antworte als JSON. Messnotiz X Plus \| 1 0 0` | Frage nach der Fehlerquote in einem JSON-Objekt |
| `Angabe fehler 10 %` | `{"answer": 0.9}` |
| `Korrektur ausgang Minus` | `{"answer": 0.1}` |
| `Versand Porto 4 €, Freigrenze 30 €` | Frage nach dem Warenwert an den Nutzer |
| `Versand Warenwert 25 €, Porto 4 €` | Frage nach der fachlichen Freigrenze. Keine Netzwerkverbindung. |
| `Angabe freigrenze 25 €` | 0 |
| `Fahrt zeit 3 s, tempo 2 m/s, halt 1 s` | 2 |

Die kleine Grammatik erwartet ganze Zahlen. Für Tempo, Zeit, Halt und Porto gelten 0 bis 20, für Warenwert und Freigrenze 0 bis 100. „halt nie“ bezeichnet eine Fahrt ohne Halt. Die Messnotiz erwartet X, Y oder Z, Plus oder Minus und einen Fehler von 0 bis 40 Prozent. Das Labor benötigt nach dem senkrechten Strich einen gültigen Bloch-Vektor. Die unbekannten Größen werden in einem endlichen Raster durchgerechnet. Diese Grenzen betreffen ausschließlich die Versuchsaufgaben. „Angabe“ beantwortet genau die offene Rückfrage, „Korrektur“ ändert ein vorhandenes Feld. Chatten verändert keine Gewichte.

## Messungen wiederholen

```bash
python scripts/restart11bc.py
python scripts/audit11bc.py
python scripts/study11bc.py
python scripts/reading11bc.py
for study in bd be bf bf2 bg bh bh2 bi bi2 bj
do
  python "scripts/study11${study}.py"
done
python -m unittest discover -s tests -p 'test_*11b*.py'
```

Die Studien erzeugen ihre Messberichte auf der Standardausgabe. Eine Wiederholung schreibt keine neuen Referenzdateien. Laufzeiten hängen von Prozessor und Bibliotheken ab. Für identische Rechenpfade der älteren Studiostände setzt die GitHub-Prüfung zusätzlich `OPENBLAS_CORETYPE=Haswell` und `NPY_DISABLE_CPU_FEATURES=AVX512F`. Die gelernte Auswahl wird in der Bestätigung immer aus den geprüften Originalbytes geladen.

Für `python scripts/study11bk.py` und `python tests/browser11bc.py` zusätzlich die Studioprobe mit den Medien und dem Stand 16521 bereitstellen. Für den zweiten Aufruf werden Playwright und Chrome benötigt. Die [GitHub-Prüfung](../.github/workflows/pt11bc-check.yml) bezieht das befristete Artefakt `studio-smoke` aus [PT11AY](https://github.com/Griggelor/VibeWeights/actions/runs/51412756919). Nach dessen Ablauf die Daten gemäß [Studio-Anleitung](COURSE11AY.md) neu erzeugen oder denselben Datenordner aus dem vorhandenen Paket verwenden. Das frühere Windows-Paket enthält den neuen Quellstand nicht.
