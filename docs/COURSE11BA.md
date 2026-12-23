# PT11BA · Den Schüler ohne Spender prüfen

[Messbericht](PT11BA_RESULTS.md) · [Plan und Ergänzung](PT11BA_PLAN.md) · [Daten](evidence/pt11/assimilation11ba) · [Studio](../studio/ANLEITUNG.txt)

## Minimaler Start

Nur [child11ba.py](../src/vibeweights/child11ba.py) und [protected.json](evidence/pt11/assimilation11ba/protected.json) werden benötigt. Die Dateien in denselben Ordner legen und darin mit Python 3.12 ausführen. Die erste Zeile zeigt die acht verfügbaren Physikköpfe.

```bash
python -I -S child11ba.py protected.json
python -I -S child11ba.py protected.json "CHSH" 0.25 1
python -I -S child11ba.py protected.json "Singulettkorrelation" 0 0
python -I -S child11ba.py protected.json "Reinheit nach Dephasierung" 0 0
```

Der erste Rechenwert ist etwa 2,82842. Für das Singulett ergibt sich ungefähr −1. Bei der Reinheit erkennt der erste Stand den Begriff und meldet das Fehlen der Rechnung. Der kleine Controller verwendet die höchsten Sprachwertungen, auch bei unpassender Eingabe. Die gedruckte Zuordnung prüfen. Bei den ursprünglichen Aufgaben zeigt diese Minimalform nur den vorgeschlagenen Namen. Der vollständige Schüler im Studio führt auch die bis zu vierstelligen Eingabetupel der alten Rechenwege aus.

SHA-256 des geschützten Stands ist `9b035169e96a8b6bba981fe9b298c2c7f6d7a9ee2004064ce5a73e14460695c5`. Der Lernstand enthält eine komprimierte JSON-Tabelle mit dem neu trainierten Sprachkopf, unkomprimierte eigene Physikparameter, Namen und den Verweis auf den Elternstand. Die ursprüngliche Fassung vor dem Schutz ist separat in [child.json](evidence/pt11/assimilation11ba/child.json) erhalten. Die Rechenfunktionen sind in beiden Ständen gleich.

## Eingaben und Referenzen

Beide Zahlen a und b liegen zwischen −1 und +1. Winkel sind in Einheiten von π angegeben. Für den ersten Winkel gilt t = πa. Bei einem zweiten Winkel gilt u = πb. Ist die zweite Eingabe eine Stärke, bezeichnet p = (1+b)/2 den Anteil der erhaltenen Komponente. Bei Aufgaben mit nur einer Abhängigkeit ist die andere Eingabe bedeutungslos. Die gelernte Näherung kann an einer Grenze geringfügig außerhalb des physikalischen Wertebereichs liegen. Es gibt keine nachträgliche Begrenzung.

| Bezeichnung | Konvention und Ziel |
|---|---|
| X, Y, Z | Zustand mit Amplituden cos(t/2) und exp(iu) sin(t/2). Gesucht ist Plus in der jeweiligen Pauli-Basis, bei Z also die Null. |
| Interferenz | Relativphase t, Sichtbarkeit p. Am hellen Anschluss gilt (1 + p cos t)/2. |
| Singulett | Spinachsen in der XZ-Ebene mit Winkeln t und u von Z aus. Produkt der Ergebnisse ±1 im Mittel −cos(t−u). Wahrscheinlichkeit gleicher Ergebnisse ist (1−cos(t−u))/2. |
| Reinheit | Phase der Eingangsamplitude null. Diagonale bleibt, außerdiagonale Einträge erhalten den Faktor p. Gesucht ist die Spur des Quadrats der Dichtematrix. |
| CHSH | Werner-Mischung aus Singulett mit Gewicht p und maximal gemischtem Zustand mit Gewicht 1−p. Alice misst Z und X, Bob misst bei t und −t. Vorzeichenkonvention −(E00+E01+E10−E11). Das ergibt 2p(cos t + sin t). |
| Dämpfung | Angeregter Zustand überlebt mit Wahrscheinlichkeit p. Gesucht ist die Besetzung nach dem Kanal. |
| Varianz | Pauli X mit Ausgängen ±1 und demselben Eingang wie oben. Gesucht ist 1 minus das Quadrat des X-Erwartungswerts. |
| Treue | Eingang mit Phase null, Depolarisation mit erhaltenem Anteil p. Gesucht ist die Projektion auf Plus, also die quadrierte Fidelity-Konvention. |
| Gemeinsames Plus | Bell-Zustand Phi plus, Messrichtungen in der XZ-Ebene bei t und u. Gesucht ist die Wahrscheinlichkeit des gemeinsamen Plus-Ergebnisses. |

Für die Konventionen und Grundbegriffe siehe IBM Quantum Learning zu [Messung](https://quantum.cloud.ibm.com/learning/en/courses/basics-of-quantum-information/single-systems/quantum-information), [Kanälen](https://quantum.cloud.ibm.com/learning/en/courses/general-formulation-of-quantum-information/quantum-channels/quantum-channel-basics) und [CHSH](https://quantum.cloud.ibm.com/learning/en/courses/basics-of-quantum-information/entanglement-in-action/chsh-game). Die konkreten Prüfgleichungen stehen in [quantum11ba.py](../scripts/quantum11ba.py). Es handelt sich um ideale Rechnungen, ohne Messrauschen oder physische Quantenhardware.

## Studio und Nachbau

Der Entwicklungszweig ergänzt im Chat „Assimiliert · 16521“. Aus dem bisherigen Studio nur die Daten übernehmen oder den alten Stand gemäß [PT11AY](COURSE11AY.md) rekonstruieren. Das alte ZIP selbst bleibt unverändert. Im neuen Quellstand den freien Schüler 16521 bei 8192 Schritten laden. Der Sprachzugang prüft den Eltern-Token vor der Verwendung. Aufrufe verwenden optional `reader="child"`. Eine neue Kopie nach Weiterlernen hat einen anderen Token und bekommt den Zusatzkopf nicht automatisch zugeteilt. Weder der Start noch der Chat laden Spender aus dem Internet. Im Quellstand wird der Lernstand aus dem Evidenzordner gelesen. Der angepasste Paketbauer legt ihn unter `data/protected.json` ab.

Linux, Python 3.12 und NumPy 2.3.5. Im Wurzelverzeichnis des Projektstands mit den alten Daten ausführen. Die Reproduktion schreibt die generierten Evidenzdateien in der Arbeitskopie neu.

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_CORETYPE=Haswell
export NPY_DISABLE_CPU_FEATURES=AVX512F
python scripts/evaluate11ba.py
python scripts/replay11ba.py
python scripts/controls11ba.py
python tests/audit11ba.py
python -m unittest discover -s tests -p 'test_assimilation11ba.py'
python tests/smoke11ba.py
python scripts/studio11ay.py
```

Der Test `smoke11ba.py` prüft gezielt die Installation ohne lokal eingerichtetes Qwen. `audit11ba.py` vergleicht mit dem aktuellen Git-Commit. Das Wiederholen aus [Qwen-Wertungen](evidence/pt11/assimilation11ba/qwen.json) und [E5-Wertungen](evidence/pt11/assimilation11ba/e5.json) benötigt keinen der beiden Sprachspender. Diese Dateien sind Unterrichtsmaterial und werden bei der endgültigen Inferenz nicht gelesen. Für eine vollständige Neuberechnung der Wertungen den [Lehrerlauf](../.github/workflows/pt11ba-donors.yml) verwenden. Der ältere Qwen-Cache ist optional. Ohne Cache werden auch die ursprünglichen 300 Vektoren neu berechnet. Die Eingabedateien, Parameterzahlen, Revisionen und Prüfsummen sind jeweils im Feld info festgehalten. Frühere Actions-Artefakte können ablaufen. Die Befehle mit lokalen Daten bleiben davon unabhängig.

## Prüfpfad

- [Spender auf GitHub](https://github.com/Griggelor/VibeWeights/actions/runs/51431556220). Zwei getrennte Läufe auf CPU. Die [Aufgabentexte](evidence/pt11/assimilation11ba/pool.json) und das [Physikangebot](evidence/pt11/assimilation11ba/quantum.json) wurden vorab geschrieben.
- [Hauptlauf](evidence/pt11/assimilation11ba/results.json) und [Wahlprotokoll](evidence/pt11/assimilation11ba/decisions.json). Der Zahlenwert slot in der Physik ist der nullbasierte Index im Physikangebot. In den Exporten steht davor der Altbestand aus 38 Wegen. Die Kandidaten 0, 1 und 2 sind das intakte Kosinusnetz, seine beschädigte Kontrolle und ReLU. Bei der Auswahl werden Fehler und Größe gewertet.
- [Zusatzprüfung](evidence/pt11/assimilation11ba/followup-results.json) und [Kontrollen mit gleichem Schutz](evidence/pt11/assimilation11ba/controls.json). Die ersten 228 Positionen folgen der PT11AZ-Reihenfolge. Danach kommen die 30 älteren englischen Texte und 30 neue, dann je zwei deutsche und zwei englische Texte pro Physikfall aus [exam.json](evidence/pt11/assimilation11ba/exam.json). Die 42 weiteren Fälle stehen in [followup.json](evidence/pt11/assimilation11ba/followup.json).
- [Erste Integrationsprüfung](https://github.com/Griggelor/VibeWeights/actions/runs/51433243957). Zwei Fehler. Das Windows-Testmaterial enthielt keinen zweiten Schüler. Der Test erzeugt nun durch Weiterlernen eine eigene Kopie. Außerdem konnte die Eingabetaste das erste Aufgabenbeispiel auslösen. Die Beispielschaltflächen besitzen jetzt ausdrücklich den Typ button. Die Prüfung kontrolliert Eingabetext und Antwort.
- [Korrigierter Durchlauf](https://github.com/Griggelor/VibeWeights/actions/runs/51433478881) und [Vergleich auf identischen Punkten](https://github.com/Griggelor/VibeWeights/actions/runs/51433926901). Die Zielhardware Strix Halo wurde in dieser Umgebung nicht vermessen.
