# VibeWeights · PT11LM bis LX · 1. Januar 2027

[Ausgang LL](https://github.com/Griggelor/VibeWeights/commit/fbfce665d009854e8ef4b2aa36a9ec153f877e49) · [Plan LM bis LP](PT11LM_PLAN.md) · [Archiv](evidence/pt11/guard11lm/index.json) · [Nächste Arbeiten](BACKLOG.md#nächste-arbeitspakete)

**Entscheidung.** Die einzeln rücknehmbaren Gewichtsupgrades in der Forschung weiterverwenden. Der Schüler kann einen Beitrag nach Neustart und zehn eigenen Lektionen gezielt entfernen. Welche Beiträge er übernehmen und wie lange er ihnen vertrauen sollte, bleibt offen. Alle Versuche sind vom Weltbildkern und von der aktiven Population getrennt. Cale bleibt optional. Keine Übernahme externer Laufzeitumgebungen. Die hier geprüften Beiträge sind lokale Gewichtsimpulse der linearen Köpfe in einem gemeinsamen Merkmalsraum.

## Was die zwölf Schritte ergeben

- [LM und LN](PT11LM_RESULTS.md) trennen Vergessen und Lernen. Der Eigenkopf verliert 25 von 124 anfänglich richtigen Antworten und gewinnt 59. Die gelernte Auswahl verliert 24 und gewinnt 58. Identische 158 Treffer verschleiern den Unterschied. Die Entscheidung je Frage kann die dauerhafte Übernahme im Unterricht nicht schlagen.
- LO macht Beiträge getrennt ersetzbar und widerrufbar. LP speichert auch Richtungen, die bisher nur der Geber belegt. Details unten.
- [LQ](PT11LM_RESULTS.md#pt11lq--zwölf-neue-buchstabenschulen) wechselt die Aufgabenfamilie. Die passende einmalige Übernahme erzielt 1.010 statt 966 und am Ende 440 statt 433 Treffer. Die privilegierte Neulehre mit korrekt zugeordneten Originalbeispielen erreicht 1.059 und 456. Die gelernte Auswahl ist der einfachen Übernahme nicht überlegen.
- LR integriert LM, LO und LP in einen ersten Offline-Test mit 105 Dateien. 281 Tests bestanden lokal in 57,136 Sekunden. Für den Einzelwiderruf musste das Register noch im Arbeitsspeicher bleiben. LS schließt diese Lücke.
- [LT](PT11LT_RESULTS.md) prüft Geber an eigenen Beispielen. Das verhindert im Fremdfall viele Fehler und filtert zugleich nützliche Richtungen heraus. LU integriert LS und LT ins überprüfte Testpaket.
- [LV bis LX](PT11LV_RESULTS.md) lernen die Wahl für eine neue Schule, prüfen die Abhängigkeit von allen einzelnen und paarweise entfernten früheren Schulen und messen Umschalten bei sofortiger, verspäteter und fehlender Rückmeldung. 3.045 statt 3.044 laufende Treffer gegenüber der Kalibrierung genügen nicht. Einfaches Stoppen nach negativem Saldo bleibt ein starker Vergleich. Das Wiederaufnehmen nach periodischen Proben lohnt sich hier nicht verlässlich.

## LO und LS · Einzelne Fähigkeiten ersetzen und entfernen

[Register](../src/vibeweights/upgrades11lo.py) · [Prüfungen](../tests/test_upgrades11lo.py) · [Speichern](../src/vibeweights/ledger11ls.py) · [Ladetests](../tests/test_ledger11ls.py) · [Integrierte Demo](evidence/pt11/guard11lm/demo_lu.py)

Die lokale Lernstatistik bleibt getrennt. Eine neue Revision ersetzt den vollständigen Impuls dieser Herkunft. Identische Wiederholung hat keine Wirkung. Nach Entzug verhindert die gespeicherte Versionsgrenze die Rückkehr einer alten Kopie in diesen Stand. Vollständig gleiche Beiträge mehrerer Quellen zählen nur einmal und wirken, bis die letzte Quelle entfernt wird. Verschiedene Beiträge mit gemeinsamen Teilrichtungen addieren sich weiterhin. Die Herkunft geteilter Teilrichtungen ist ungelöst. Identität und Merkmalsraum sind Angaben eines vertrauenswürdigen Versuchsaufbaus.

Für jeden neuen Kopf die verbleibenden Beiträge über dem aktuellen Eigenstand aufbauen. Das vermeidet wiederholtes Subtrahieren an einem bereits gerundeten Kopf. Die Prüfung umfasst elf Stände gegen direkte Neuberechnung, verschiedene Reihenfolgen, widersprüchliche Revisionen und einen Fehler bei direkter Konstruktion. Ursprünglich konnte der Eigentümer der lokalen Arrays sie später wieder beschreibbar machen. Der Konstruktor übernimmt nun eine geprüfte unabhängige Kopie.

LS speichert die lokale LP-Spur, aktiven Beiträge, Versionsgrenzen und den Raum. Rollen und Gesamtinhalt sind mit Prüfsummen gebunden. Im ergänzenden Prozessversuch nach zehn Lektionen entsprach der Entzug dem Neubau mit den jeweils noch vorhandenen Quellen bis auf das Byte. Der Beispielstand schrumpfte von 5.061 auf 2.863 Byte. 5.061 Einzelbitänderungen wurden erkannt. Die mitgelieferte LU-Demo trennt zwei Anteile **einer künstlichen Quelle** und prüft nach Laden und Weiterlernen drei, zwei und eine richtige Antwort. Das zeigt kausale Entfernung in diesem Test. Der Nutzen der Kombination echter unabhängiger Kompetenzen ist separat zu messen.

Nur eigene vertrauenswürdige Stände mit gleicher NumPy- und Kompressionsumgebung laden. Die Prüfsummen belegen keine Urheberschaft. Ein alter kompletter Stand bleibt verwendbar. Spurdifferenzen können Beiträge offenlegen. Ein exportierter Schüler allein hat kein Register. Die Zähler der Fragenauswahl und noch offene Rückmeldungen werden getrennt behandelt und bisher nicht von LS gespeichert.

## LP · Platzbedarf und Aktualisierung

[Verfahren](../src/vibeweights/compact11lp.py) · [Tests](../tests/test_compact11lp.py) · [Messprogramm](../scripts/compact11lp.py) · [Einzelwerte](evidence/pt11/guard11lm/lp.json)

Zwei Masken bezeichnen die lokalen Spalten und die Vereinigung mit allen belegten Spalten der Gewichtsspuren. Auch ausschließlich durch einen Geber belegte Werte bleiben erhalten. Vor jeder Rechnung wird die ursprüngliche Breite wiederhergestellt. Synthetische Versuche, 36 bis 156 Beispiele, elf Stände. Bei Breite 2.048 steigt der Rang von 36 auf 156, bei 61 endet er bei 61. Maximale Paketgrößen in Byte über alle Stände.

| Belegung | LG | LG mit DEFLATE | LP | Nachspielen |
|---|---:|---:|---:|---:|
| Dünn | 2.753.310 | 2.305.055 | 2.257.901 | 24.448 |
| Dicht | 2.753.310 | 2.577.948 | 2.578.330 | 578.496 |
| Breite 61 | 36.422 | 33.065 | 33.446 | 17.772 |

Dünn 2,05 % kleiner als die bereits komprimierte Referenz. Die zusätzliche Speicherspitze laut tracemalloc steigt dabei von 13.466.712 auf 15.714.354 Byte. Sie ist kein Prozessmaximum. Median aus 30 Wiederholungswerten für Lesen, Aktualisieren und Schreiben in derselben Spaltenreihenfolge, dünn 13,895 / 122,993 / 109,626 / 28,680 ms und dicht 16,103 / 149,791 / 173,340 / 83,396 ms. Python 3.12.16, NumPy 2.3.5, x86-64, ein OpenBLAS-Thread, parallele Arbeit auf dem Rechner. Kein allgemeiner Geschwindigkeits- oder Speichervorteil. Nachspielen braucht die sensiblen ursprünglichen Lektionen und den Impuls. LP bleibt eine Option.

## Nachbau und Tests

Drei parallele Entwicklungs- und Prüfarbeitsstränge für Upgrade, Speicher und unabhängige Referenz. Integration und zusätzliche Gegenprüfung am gemeinsamen Stand.

- [3.375 PT11-Tests und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/53123018632) am [letzten geänderten Modulstand](https://github.com/Griggelor/VibeWeights/commit/8fdaaff227067bcbce6634761ee89bb56944bf52) in 303,201 Sekunden, 36 mehr als LL. Studio zusätzlich 7 und 3 Tests sowie Browserprüfung.
- [Archivprüfung](https://github.com/Griggelor/VibeWeights/actions/runs/53124320871) kontrolliert 49 versionierte Dateien, vier Ergebnisreihen mit 198, 396, 396 und 396 Zeilen, LP-Zusammenfassungen und 8 + 6 + 5 separate Prüfungen. LW und LX werden bytegleich nachgerechnet. Das Inventar umfasst die Versuchspläne, Programme, Tests, Workflows und Messwerte, nicht sich selbst oder fortlaufende Berichte. Hashes prüfen Gleichheit mit diesem Stand.
- Die Arbeitsabläufe [LM](../.github/workflows/pt11lm-check.yml), [LQ](../.github/workflows/pt11lq-check.yml), [LT](../.github/workflows/pt11lt-check.yml) und [LV](../.github/workflows/pt11lv-check.yml) beschaffen die jeweiligen Originaldaten und rechnen unabhängig nach. [LQ nach der Änderung der Aufteilung](https://github.com/Griggelor/VibeWeights/actions/runs/53123637456) blieb gleich. Abbrüche und Korrekturen in den verlinkten Berichten. Keine Originaldaten im Paket. Alle Gruppen gelten ab jetzt als Entwicklungsmaterial.

Im Repository mit Python 3.12, NumPy 2.3.5 und unveränderten LF-Zeilenenden ausführen. Die ersten zwei Befehle brauchen nur die Standardbibliothek.

```bash
d=docs/evidence/pt11/guard11lm
python -I -S -B -W error "$d/verify.py"
python -I -S -B -W error "$d/report.py"
export PYTHONPATH=.:src:scripts OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -B -W error "$d/test_reference.py"
python -B -W error "$d/test_policy.py"
python -S -B -W error "$d/test_feedback.py"
python -B -W error "$d/sensitivity.py" | cmp "$d/lw.json" -
python -S -B -W error "$d/feedback.py" | cmp "$d/lx.json" -
python -B -W error scripts/compact11lp.py
```

## Testpaket

[Windows und Ubuntu](https://github.com/Griggelor/VibeWeights/actions/runs/53123153103) erzeugten dasselbe Archiv wie lokal. **VibeWeights-PT11LU.zip** hat 110 Dateien und 1.214.952 Byte. SHA-256 `c78d8696b751d92cc504df25fb17d9723e12a16c3b818a75f1f127b71c6bd766`. Auf beiden Plattformen je 291 Tests bestanden in 38,140 bzw. 17,601 Sekunden. Lokal 52,338 Sekunden, optimierter Kontrolllauf mit geändertem Hash-Seed 50,790 Sekunden. Diese Testmengen überschneiden sich mit der Regression. Die integrierten Demos LI, LR und LU liefen mit. Das Paket enthält die Labormodule bis LT. Die Auswertungen LV bis LX liegen ausschließlich im Repository.

```bash
python -I -B -W error "$d/package_lu.py" VibeWeights-PT11LU.zip
python -I -S -B -W error "$d/check_lu.py" VibeWeights-PT11LU.zip
```

In einen neuen Ordner auf einem Dateisystem mit Hardlinks entpacken. Falls erforderlich einmal in einer eigenen Python-3.12-Umgebung `python -m pip install -r requirements.txt` ausführen. Dann unter Windows `Test.cmd`, sonst `python -I -B -W error selftest.py`. Nach Einrichtung offline nutzbar.
