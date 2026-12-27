# PT11EB bis EF4 · Auswahl, später korrigierter Unterricht und Cale

[Übergabe](MODULAR_COMPETENCE_TRANSFER.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Fragen und Kriterien](PT11EB_PLAN.md) · [Messdateien und Herkunft](evidence/pt11/selection11eb/index.json) · [Quellstand eec984ca](https://github.com/Griggelor/VibeWeights/commit/eec984ca020b8a2a00bf0eafc0b422de873d63be)

## Schnelle Kontrolle ohne Gewichte und ohne Netz

Im vollständigen Checkout des Forschungszweigs in der Projektwurzel mit Python 3.12 ausführen. Die beiden Prüfer verwenden allein die Standardbibliothek. Sie prüfen Prüfsummen, Berichtsstruktur, frühere Vergleichswerte, Kosten und ausgewählte Beziehungen zwischen den Versuchen.

```sh
python -B docs/evidence/pt11/roles11du/verify.py
python -B docs/evidence/pt11/selection11eb/verify.py
```

Erwartet werden neun ältere und elf neue geprüfte Berichte. Das ersetzt keine erneute Berechnung mit Gewichten. Die Links im Index verweisen auf die eigentlichen GitHub-Actions-Jobs. Die Dateien sind identische Kopien der ausgegebenen JSON-Zeilen einschließlich abschließendem Zeilenumbruch. Der jeweilige zweite Prozess berechnete denselben Inhalt.

## Acht lokale Versuche neu rechnen

Für Linux x86-64 mit Python 3.12 und NumPy 2.3.5. Ein unbenutztes Ausgabeverzeichnis außerhalb der Quellen wählen. Die Dateien werden exklusiv erstellt. Die feste BLAS-Konfiguration dient der Wiederholbarkeit. Andere CPU- und Bibliothekskombinationen können andere Rundungen ergeben.

```sh
set -eu
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
work=$(mktemp -d)
for step in curriculum11dg context11dk compare11dr remedy11dt study11du refer11dz route11eb
do
  python -W error "scripts/$step.py" fit --out "$work"
done
python -W error scripts/resume11ed3.py save --out "$work"
for step in route11eb wording11eb2 check11ec choice11ed recover11ed2 resume11ed3 inspect11ee coverage11ef4
do
  python -W error "scripts/$step.py" run --out "$work"
  PYTHONHASHSEED=122 python -W error "scripts/$step.py" replay --out "$work"
done
for name in selection phrases intake value recovery restart observed coverage
do
  cmp "$work/$name.json" "docs/evidence/pt11/selection11eb/$name.json"
done
```

| Versuch | Einstieg und Messgröße |
|---|---|
| [EB und EB2](PT11EB_RESULTS.md) | [Auswahl](../scripts/route11eb.py) und [zweiter Leseversuch](../scripts/wording11eb2.py). Vollständige Kontrastpaare, Fehlkosten und beibehaltene Entscheidungen. |
| [EC](PT11EC_RESULTS.md) | [Prüfung der Eingabe](../scripts/check11ec.py). Berufe und Verzeichnis im Drei-Personen-Fall. |
| [ED](PT11ED_RESULTS.md) | [Lehrversuch](../scripts/choice11ed.py). Die Auswertung kennt die Sollwerte, die Auswahl erhält nur tatsächlich erfragte Antworten. |
| [ED2 und ED3](PT11ED2_RESULTS.md) | [Reparatur](../scripts/recover11ed2.py) und [Fortsetzen](../scripts/resume11ed3.py). Zusätzliche Fragen, Fragefolge, gespeicherter Kopf. |
| [EE](PT11EE_RESULTS.md) | [Externe Beobachtung](../scripts/inspect11ee.py). Simulierte richtige und falsche Referenz, Revision und Rücknahme. |
| [EF bis EF4](PT11EF_RESULTS.md) | Gleiches Rollenmodell mit Eingangsvektoren oder erstem Block aus R2. Unbekannte Bezeichnungen und Kontrollen, zwei getrennte Wortschätze und Lehrbudget. [EF4](../scripts/coverage11ef4.py) prüft die Fehlerabdeckung ohne Spender. |

## Direkte Prüfung der drei Spenderexperimente

Der folgende Schritt prüft den vollständigen Empfangsweg mit absichtlich richtigen künstlichen Verbindungen, ohne Spender und ohne Netzwerk. Er macht noch keine Aussage über die Originalgewichte.

```sh
for step in associate11ef confirm11ef2 teach11ef3
do
  python -W error "scripts/$step.py" check --out "$work" --front "$work/detached"
done
```

Für die echte Rechnung gibt es drei getrennte, manuell wiederholbare Arbeitsabläufe. Jeder startet mit einem eigenen sauberen Verzeichnis.

- [EF](../.github/workflows/pt11ef-aliases.yml) rechnet beide Auslesestellen zweimal und vergleicht die Gewichte vor dem Löschen des Spenders. [Kriterien](PT11EF_PLAN.md)
- [EF2](../.github/workflows/pt11ef2-reciprocal.yml) prüft alle fünf alten Projektionssummen und fügt eine zweite Einheit hinzu. Die dichten Kontrollen laufen schon beim Export. Die ausgedünnten Einheiten werden nach Löschen des Spenders geladen, kombiniert und wieder einzeln geprüft. [Kriterien](PT11EF2_PLAN.md)
- [EF3](../.github/workflows/pt11ef3-confirmed.yml) speichert die Fragen ohne Antworten. Erst in einem getrennten Prozess nach Löschen des Spenders bekommt der Empfänger Antworten. [Kriterien](PT11EF3_PLAN.md)

Die drei Jobs lesen jeweils knapp 7 GB aus der festgelegten R2-Revision. Temporäre lokale Kopien und eigene Zwischenprodukte erfordern zusätzlichen Speicherplatz. Die Gewichte laufen über den nativen NumPy-Weg. Weder MLX noch Transformers, PyTorch oder eine externe Inferenz-API werden zum Lesen der Wörter benötigt. Die vorbereitenden Schritte benötigen Netzwerk für den Bezug der Originaldateien. Die aufbewahrten Berichte enthalten keine Modell- oder Schülergewichte. Keine Weitergabe der Gewichte, keine Aktivierung in der Population und kein Nachweis zur Leistung auf Strix Halo.

## Aktivierung und Grenzen

Die Skripte stellen Versuchsobjekte zusammen. Über den bestehenden Einstieg `EventExpert` werden die Vorschläge mit Regelabfragen geprüft. Ein zugesetzter Auswahlkopf, die Option `phrases`, die Eingangsprüfung, die Beobachtungsprüfung und die lexikalische Ergänzung sind getrennte Konfigurationen. Der Erfolg einer Variante impliziert keine gemeinsame Aktivierung im Studio. Beim Lehrversuch werden getrennte DU-Gewichte erzeugt. Die spätere Beobachtungsprüfung benötigt ein vom Aufrufer geführtes Quellenregister. Es gibt keinen selbstständigen neuen Schreibweg in bestätigte Fakten oder in den Weltbildkern.

Namen werden in diesen Versuchen vorgegeben. Die Sprachtests beschränken sich auf englische Sätze mit klaren Rollen. Umstellungen, Vorzeichen und Namensvarianten testen Invarianten. Sie vervielfachen die Zahl der unabhängigen Beispiele nicht. Eine richtige Wortverbindung bestätigt weder die Identität einer Person noch den Wahrheitsgehalt eines Berichts.
