# PT11BO · Zwei lokale Übertragungen ausprobieren

[Ergebnisse](PT11BO_RESULTS.md) · [Daten](evidence/pt11/inquiry11bo/) · [Forschungszweig](https://github.com/Griggelor/VibeWeights/tree/research/pt11bo-inquiry)

## Selbst entscheiden, fragen und verlernen

Ab Projektwurzel unter Linux in Bash mit Python 3.12. Die nachfolgenden zwei Aufrufe arbeiten isoliert ohne installierte Pakete, Spenderzugriff oder Netzwerk. Die Schlüssel sind sprachmarkierte Wörter im bekannten Wortschatz. Die Zahlen nach `--history` beschreiben ein Beispiel mit 24 zuvor geprüften Quellenpaaren, 24 richtigen Erstantworten, 24 gemeinsam richtigen und null übereinstimmenden falschen Antworten.

```bash
e=docs/evidence/pt11/inquiry11bo
ordner=$(mktemp -d)
python -IS src/vibeweights/lesson11bo.py "$e/transfer.json" "$e/rule.json" \
  --filter "$e/filter.json" --history 24 24 24 0 --save "$ordner/erste" <<'EOF'
{"op":"plan"}
{"op":"read","key":"frchagrin"}
{"op":"teach","key":"ensorrow","source":"A","target":"deTrauer","revision":0}
{"op":"read","key":"frchagrin"}
{"op":"read","key":"itdolore"}
EOF

python -IS src/vibeweights/lesson11bo.py "$e/transfer.json" "$e/rule.json" \
  --filter "$e/filter.json" --resume "$ordner/erste" --save "$ordner/zweite" <<'EOF'
{"op":"read","key":"itdolore"}
{"op":"forget","key":"ensorrow","source":"A","revision":1}
{"op":"read","key":"frchagrin"}
{"op":"read","key":"itdolore"}
EOF
```

Der erste Aufruf plant fünf englische Fragen. Nur eine wird beantwortet. Beide Fremdwörter führen anschließend zum Vorschlag `deTrauer` mit Herkunft `ensorrow`. Der zweite Prozess liest denselben Vorschlag. Nach dem Widerruf fallen beide Entscheidungen auf eine Lücke zurück. Revision zwei, eine Auskunft verbraucht. Dies ist ein Beispiel für die Auswertung einer geschlossenen Wortliste. Die möglichen Bedeutungen von *dolore* gehen über die hier vorgegebene Entsprechung hinaus.

### Widerspruch zwischen zwei Quellen

Auf der ersten Tabelle die geerbte Regel ohne den zweiten Filter starten.

```bash
python -IS src/vibeweights/lesson11bo.py "$e/decisions.json" "$e/rule.json" \
  --history 24 19 15 0 <<'EOF'
{"op":"plan"}
{"op":"teach","key":"enbay","source":"A","target":"deBucht","revision":0}
{"op":"teach","key":"enbay","source":"B","target":"deBus","revision":1}
{"op":"status","key":"enbay"}
{"op":"teach","key":"enbay","source":"B","target":"deBucht","revision":2}
{"op":"read","key":"itbaia"}
{"op":"forget","key":"enbay","source":"A","revision":3}
{"op":"read","key":"itbaia"}
EOF
```

Erwartete Folge der Meldungen für den englischen Begriff ist `pending`, `conflict`, `active`, `pending`. Nur im aktiven Zustand führen die zwei Voten zur Übernahme. Eine echte Lücke lässt sich durch den JSON-Wert `null` bestätigen. Der Widerruf ist ein eigener Vorgang. Ein wiederholtes Votum derselben Quelle zählt weiterhin als nur eine Quelle. Dieselbe Kennung darf ihr Votum ändern.

- Die CLI nimmt nur Schlüssel und Quellen aus ihrem Plan an. `A` ist die erste Quelle und `B` die zusätzliche Bestätigung. Sie sind lokale Kennungen. Identität und Unabhängigkeit müssen außerhalb des Schülers geprüft werden. Der Aufruf kontaktiert niemanden.
- Die Sitzung hält ihren anfänglichen Plan fest. Jede akzeptierte Auskunft einschließlich Korrektur kostet einen der zwölf Plätze. Der Widerruf bleibt auch bei ausgeschöpftem Budget verfügbar. Unter `tasks` stehen die fehlenden Voten. `remaining` gibt das noch verfügbare Budget an. Ohne frühere Prüfung mit `--history 0 0 0 0` wählt der Schüler keine Frage.
- Mit Filter nennt `route` für Französisch und Italienisch die lokale Entscheidung, eine übernommene Lektion oder einen verworfenen Übertragungsversuch. Auch bei bestätigter englischer Lektion kann ein bestimmter Nachbar unberührt bleiben. `review` ist ein Vorschlag. `unknown` bezeichnet einen fehlenden Schlüssel.
- `--anchors 50`, `75` oder `100` wählt die deutsche Belegung. Beim Wiederaufnehmen dieselbe Tabelle, Belegung und Regel einschließlich des optionalen Filters verwenden. Ungültige Eingaben liefern eine JSON-Fehlermeldung. Die übrigen Zeilen werden weiterverarbeitet. Beim Auswerten der Antworten die Fehlerfelder prüfen.
- Dateien entstehen beim regulären Eingabeende. Neue Pfade auf einem Dateisystem mit Hardlinks verwenden. Frühere Kopien bleiben auch nach Widerruf erhalten. Die Prüfwerte erkennen Übertragungsfehler. Sie belegen keine Identität und verhindern kein absichtliches Zurückspielen einer älteren Datei. Keine privaten Informationen in die unverschlüsselten Versuchsdaten aufnehmen. Das Verfahren ist vom persönlichen Studio-Profil getrennt.

## Reproduktion mit dem mitgelieferten Spenderergebnis

Mit Python 3.12 und NumPy 2.3.5. Alle Ausgabedateien müssen neu sein. Die Skripte laden beim Auswerten die im Zweig hinterlegten, geprüften Tabellen und Regelstände. Die folgenden Vergleiche testen zusätzlich deren Wiederherstellung.

```bash
export PYTHONPATH=src:scripts PYTHONUTF8=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
e=docs/evidence/pt11/inquiry11bo
ordner=$(mktemp -d)
python -m unittest discover -s tests -p 'test_*11bo.py'
python scripts/fit11bo.py --out "$ordner/rule.json"
python scripts/filter11bo.py --out "$ordner/filter.json"
python scripts/study11bo.py --out "$ordner/study.json"
python scripts/transfer11bo.py --out "$ordner/followup.json"
for datei in rule filter study followup; do
  cmp "$e/$datei.json" "$ordner/$datei.json" || exit 1
done
```

Das erste Experiment meldet dreimal `False`. Der zweite Vergleich meldet dreimal `True False`. Die erste Spalte prüft die Verbesserung gegenüber der ursprünglichen Wahl und der ersten Regel. Die zweite prüft den Mehrwert der Auskünfte gegenüber dem neuen lokalen Schüler. Das sind Forschungsurteile.

### Optionaler Neuaufbau mit dem Encoder

Der nächste Block benötigt Internet und rund 8,05 GB für die festgelegten öffentlichen Dateien von Qwen3-Embedding-4B sowie genügend Arbeitsspeicher. Einmal laden und wiederverwenden. Der erste Lauf entspricht [52011736937](https://github.com/Griggelor/VibeWeights/actions/runs/52011736937), der zweite [52012494898](https://github.com/Griggelor/VibeWeights/actions/runs/52012494898).

```bash
OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python scripts/compile11bo.py \
  --teacher "$ordner/source" --acquire --out "$ordner/decisions.json"
OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 python scripts/compile11bo.py \
  --teacher "$ordner/source" --transfer --out "$ordner/transfer.json"
```

Die Laufzeit in der JSON-Datei hängt vom Rechner ab. Der Hauptversuch prüft die kanonischen Graphen, Revision und Wortlisten. Anders berechnete Graphen müssen als eigener Versuch geführt werden. Die rohen Modellgewichte sind nicht im Repository enthalten.

## Hören und Weitergabe

Mit [dem BM-Export und den AY-Daten](COURSE11BN.md) kann man die folgenden Versuche nachstellen. Ohne die vollständigen Mediendateien bleiben die obigen Sprachversuche und die synthetischen Modultests nutzbar. Die [CI](../.github/workflows/pt11bc-check.yml) braucht weiterhin das zeitlich befristete Archiv `studio-smoke` aus [51412756919](https://github.com/Griggelor/VibeWeights/actions/runs/51412756919).

```bash
python scripts/hearing11bo.py --out "$ordner/hearing.json"
python scripts/capsule11bo.py trial --out "$ordner/capsule.json"
python scripts/siblings11bo.py --out "$ordner/siblings.json"
python scripts/protect11bo.py --out "$ordner/protect.json"
```

[Export, getrennte Empfängerdatei und Import](CAPSULE11BO_RESULTS.md) benötigen dieselbe exakte Basis. Bei `import` ist zusätzlich `--reserve PFAD.npy` möglich. Diese Option erwartet eine nichtleere numerische Matrix mit 480 Tonmerkmalen je Zeile, im selben Merkmalsraum wie beim Hörer. Nur vertraute lokale Reservetöne verwenden. Die Ausgabe nennt verschobene Schwelle, vorher veränderte Antworten und die Zahl verbleibender Abweichungen auf dieser Reserve. Bei geänderten Gewichten die neue Kennung der Empfängerdatei für den Widerruf verwenden. Die ursprüngliche Kapsel bleibt unverändert. Kein Betrieb mit Mikrofon oder automatischer Modellübernahme im Studio.
