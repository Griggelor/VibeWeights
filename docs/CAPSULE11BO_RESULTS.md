# PT11BO · Ein Hörkopf für eine zweite Population

[Vorabplan](CAPSULE11BO_PLAN.md) · [Einzelwerte](evidence/pt11/inquiry11bo/capsule.json) · [Format](../src/vibeweights/capsule11bo.py) · [CLI](../scripts/capsule11bo.py)

**Die Übernahme gelingt bei identischer Basis.** Ein VWH1-Kopf benötigt 5.232 statt 28.316 Byte, rund 82 Prozent weniger als ein eigenständig lauffähiger VWE1-Kopf. Er enthält vier Kennbytes, 32 Byte für den SHA-256-Wert der vollständigen Basis einschließlich ihres Ausgangs, 5.164 Byte für den neuen Ausgang samt Zuständigkeit und 32 Byte Prüfsumme über den vorangehenden Inhalt. Die Zahlen bleiben unverändert in FP32. Eine passende Basis muss schon vorliegen. Die Prüfsumme erkennt Beschädigung und belegt weder Herkunft noch Qualität. Nur vertrauenswürdige Modelle verwenden.

## Wirkungsprobe

Versatz 500 mit allen 20 Dreieraufteilungen der [BO-Kalibrierung](HEARING11BO_RESULTS.md), denselben sechs Personen und mehrfach verwendeten Aufnahmen. Je Linie erst eine gemeinsame Lerngeschichte, dann getrennte Geschwister mit abwechselnd zugewiesenen Köpfen. Der Sender erhält den ersten aufgenommenen Kopf. Die künstliche Bildzuordnung nutzt bekannte Ziffern. Die Endprüfung fließt weder in die Kalibrierung noch in die Aufteilung ein.

| Bezugsstand vor der Vereinigung | Alte Treffer von 6.000 | Alt gewonnen / verloren | Neue Treffer von 12.000 | Neu gewonnen / verloren |
|---|---:|---:|---:|---:|
| Empfänger | 5.863 | 0 / 0 | 9.460 | 742 / 64 |
| Ursprüngliche Basis | 5.862 | 2 / 1 | 9.073 | 1.175 / 110 |
| Nach Vereinigung | 5.863 | – | 10.138 | – |

Der Zugewinn gegenüber dem Empfänger beträgt 678 neue Treffer. Die 14 Linien mit bereits vorhandenem Empfängerkopf gewinnen 650 und verlieren 51. Vier zunächst leere Empfänger gewinnen 92 und verlieren 13. Zwei Linien bleiben ohne Köpfe auf beiden Seiten. Auf alten Stimmen geht bei der Übertragung kein weiterer richtiger Treffer verloren. Der frühere Verlust gegenüber der Basis bleibt bestehen. Das ist kein Nachweis dafür, dass beliebige separat trainierte Köpfe zusammenpassen.

**Aufwand.** Die gemeinsame Vorgeschichte kostete 552 simulierte Auskünfte, darunter 36 für verworfene Kandidaten. Der Empfänger behielt insgesamt 14 Köpfe. Die 29 übertragenen Köpfe beanspruchten zusammen 151.728 Byte und wurden bei 5.192 Entscheidungen ausgewählt. Die Übernahme liest Gewichte und prüft die Bindung. Sie braucht keine weiteren Fragen, Bilder, Aufnahmen oder Trainingsschritte. Eigenständiges Training beider Geschwister oder Zeitersparnis gegenüber Neutraining wurde nicht gemessen.

**Gegenproben.** Alle 29 Fremdbasen- und Duplikatversuche wurden abgewiesen. Alle 20 Vereinigungen ergaben bytegenau das jeweilige Ausgangsmodell. Die 20 isolierten Neustarts reproduzierten alle Ausgabewerte. Die Rücknahme aller übertragenen Köpfe stellte jeden Empfänger bytegleich wieder her. Vier zusätzliche Tests prüfen unter anderem eine abweichende Basis nur im Ausgang, abgeschnittene, verlängerte und beschädigte Daten, neu berechnete Prüfsummen bei nichtfiniten Gewichten, den Schwellengrenzfall und den Schutz vorhandener Dateien.

## Lokale Wiederholung

Mit den [BN-Voraussetzungen](COURSE11BN.md) im Projektverzeichnis und neuen Ausgabepfaden. Die vorhandene Demo enthält drei Köpfe. Den Schlüssel stets aus der eigenen Datei lesen. Bei einer echten Übernahme genügt für den Import die Empfängerdatei zusammen mit dem exportierten Kopf.

```sh
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p tmp/bo/capsule
d=tmp/bo/capsule
v=tmp/bn/voice.vwp
h=$(python scripts/listen11bn.py show "$v" | python -c "import json,sys; print(json.load(sys.stdin)['heads'][0])")
python scripts/capsule11bo.py export "$v" "$h" --out "$d/head.vwh"
python scripts/listen11bn.py forget "$v" "$h" --out "$d/receiver.vwp"
python scripts/capsule11bo.py import "$d/receiver.vwp" "$d/head.vwh" --out "$d/rejoined.vwp"
cmp "$v" "$d/rejoined.vwp"
python scripts/capsule11bo.py trial --out "$d/capsule.json"
python -m unittest test_capsule11bo test_hearing11bo test_expert11bn
```

Der lokale CLI-Rundlauf ergab 38.644 → 33.480 → 38.644 Byte und eine bytegleiche Datei. Zum Veröffentlichen einer vollständig geschriebenen Datei nutzt die CLI einen Hardlink im Zielverzeichnis und verweigert vorhandene Ziele. Das Dateisystem muss Hardlinks unterstützen. Der Laborlauf dauerte mit Python 3.12.16 und NumPy 2.3.5 lokal 15,692 Sekunden. Die Wiederholung nach Umstellung auf vor dem Verlinken geschlossene Dateien dauerte 12,714 Sekunden und ergab einen bytegleichen Bericht. Elf Tests bestanden zuletzt in 1,054 Sekunden, keine übersprungen. Kein Windows- oder Studio-Test.
