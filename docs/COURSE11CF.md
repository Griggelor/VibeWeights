# PT11CF bis CM · Einstieg und Nachbau

[Projektübergabe](MODULAR_COMPETENCE_TRANSFER.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Backlog](BACKLOG.md) · [Getesteter Code](https://github.com/Griggelor/VibeWeights/commit/cae07d521975168b300e68c244d08319a427beba) · [GitHub-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52091886742)

| Untersuchung | Was im Labor überprüft wurde | Messdaten |
|---|---|---|
| [CF](PT11CF_RESULTS.md) | Einzelne Fakten korrigieren, weitere lernen und eine Änderung widerrufen | [Revisionen](evidence/pt11/revise11cf/revise.json) |
| [CG](PT11CG_RESULTS.md) | Eigenen gelernten Rechenschritt isolieren und ohne Unterricht wiederverwenden | [20 Ursprungsstände und Beispielkern](evidence/pt11/core11cg/core.json) |
| [CH und CI](PT11CH_RESULTS.md) | Beobachtete Schlussrichtung, fehlende Antworten und optionales Fremdmodell | [Auswertung](evidence/pt11/bridge11ci/bridge.json) |
| [CJ und CK](PT11CJ_RESULTS.md) | Eigene Annahmen prüfen, unvollständige Diagnose widerlegen, mehrere Korrekturen kombinieren | [Diagnose](evidence/pt11/diagnose11cj/diagnose.json) · [Paarbildung](evidence/pt11/challenge11ck/challenge.json) |
| [CL und CM](PT11CL_RESULTS.md) | Zuordnung ohne bekannten Schlüssel, Ablehnung unpassender Spender | [Zuordnung](evidence/pt11/align11cl/align.json) · [Gegenfragen](evidence/pt11/audit11cm/audit.json) · [Gesamtlauf](evidence/pt11/transfer11cm/transfer.json) |

## Ein vollständiger Durchlauf

Frischer Checkout von `research/pt11bo-inquiry`. Aus dem Projektstamm, mit Python 3.12 und NumPy 2.3.5. Jedes Ausgabeziel muss neu sein. Die Beispielgewichte sind bereits im Repository vorhanden. Die Befehle laden weder ein Fremdmodell noch private Daten.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONUTF8=1 PYTHONPATH=src:scripts
python scripts/transfer11cm.py --out tmp/transfer-cm
python -m unittest discover -s tests -p 'test_*11c[f-m].py'
```

Der [gemeinsame Einstieg](../scripts/transfer11cm.py) erzeugt `initial.cg`, `revised.cg` und `report.json`. Im Beispiel bleiben alle sieben korrigierten Schalter nach einem separaten Neustart erhalten. Das Feld `revised_exact` muss 128 ergeben, `rollback` muss wahr sein. Die lokalen Dateien haben keinen Einfluss auf Studio. Mit `--orientation 0` bis `--orientation 47` eine der 48 Zuordnungen wählen.

Die revidierte Datei kann anschließend allein mit dem Inferenzmodul und der Kennung des ursprünglichen Spenders laufen. Das Beispiel fragt zwei Fahrzeuge ab. Bei Orientierung 0 ergeben sich die Verläufe `[2,3,3]` und `[3,0,1]`. Die Kennung schützt vor einer Verwechslung der Abstammung. Die Zuordnung und die Revision prüft man zusätzlich mit den Hashes des Berichts. Eine selbst erzeugte Prüfsumme ist kein Herkunftsnachweis.

```bash
echo '[[[0,22],[[1,2,3],[3,2,1]]]]' | python -I src/vibeweights/core11cg.py tmp/transfer-cm/revised.cg f49761d8b58f1cd21400c574d3e8eb65656fa2036d926879b0b4097f9f7b2fb4
```

## Einzelne Messungen

```bash
python scripts/revise11cf.py --out tmp/cf.json
python scripts/core11cg.py --example --out tmp/cg
python scripts/bridge11ci.py --out tmp/ci
python scripts/diagnose11cj.py --out tmp/cj.json
python scripts/challenge11ck.py --out tmp/ck.json
python scripts/align11cl.py --out tmp/cl.json
python scripts/audit11cm.py --out tmp/cm.json
```

- Für den historischen CG-Vollnachbau siehe [Plattformhinweise](PT11CG_RESULTS.md). Beim Wechsel der Vektorbibliothek können sich Gewichtsbytes trotz identischer Antworten unterscheiden. Das Skript verweigert bei einer abweichenden Quelle den Export. Das Beispiel nutzt bereits gespeicherte Gewichte.
- Der normale CI-Aufruf verwendet einen kurzen archivierten Satz. Zur genauen Reproduktion des Hauptlaufs zusätzlich `--archive /Pfad/zur/m5_cold_u17d_1_raw32k_sub3b.json` mit der [Originaldatei](https://github.com/ParkingSoman/Cale_Experimentation/blob/a2c0a5f1e4fbc1ad5eaf836d8ae57fe6aa14ee4d/labs/local_mac_lab/pillar2_lab/out/m5_cold_u17d_1_raw32k_sub3b.json) übergeben. Jedes abweichende Byte führt zum Abbruch. Für eine neue, unabhängige Aufzeichnung des 5,9B-Modells gilt [diese Anleitung](CALE11CI.md). Dieser Hardwarelauf ist offen.
- Bei CJ ist `stress=false` das erwartete Ergebnis. Das Experiment bewahrt den reproduzierten Fehler. CK prüft genau diese Fälle zusätzlich auf neuen Fahrten. Die CLI liest dabei den festgehaltenen CJ-Stand im Repository. CL dokumentiert das Risiko der bloßen Zuordnung. Erst der gemeinsame Einstieg benutzt die schärfere CM-Prüfung.
- Neue Ausgabeordner lassen sich getrennt entfernen. Für die Vollmessungen werden keine laufenden Dienste benötigt. Python 3.12.16, NumPy 2.3.5, Linux x86-64, je ein OpenBLAS- und OpenMP-Thread. Die lokal verfügbaren Tests liefen nativ und mit `OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F`. CF, CJ, CK und CM lieferten bytegleiche Messdateien. In CL unterschieden sich die lokalen Gewichtshashes, die Antworten, übernommenen Kerne und übrigen Daten stimmten überein. Das ist keine Messung auf Windows oder Strix Halo.
