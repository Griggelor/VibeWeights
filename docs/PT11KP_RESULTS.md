# PT11KP · Wann lohnt sich das zweite Duell?

**Die gelernte Wahl verfehlt das vorab gesetzte Ziel.** Gegen die einfache Zustimmung beider Spezialisten gewinnt sie auf Fashion zwei Treffer und verliert auf KMNIST zwölf. Auf Fashion liegt bereits die günstigere Zweierwahl sechs Treffer höher. Die aktiven Lernenden bleiben unverändert.

[Vorabplan](PT11KP_PLAN.md) · [Festlegung fe1d7a64](https://github.com/Griggelor/VibeWeights/commit/fe1d7a64) · [Einsatz und Lernregel](../src/vibeweights/benefit11kp.py) · [Messung](../scripts/benefit11kp.py) · [Tests](../tests/test_benefit11kp.py) · [Nachrechnung](evidence/pt11/lease11kk/verify_kp.py) · [Auswertung](evidence/pt11/lease11kk/report_kp.py)

## KP.1–5 · Bekannte Bilder, neuer Unterricht

Die [KE-Aufgaben](PT11KE_RESULTS.md) sind bekannte Entwicklungsdaten. Je acht Schulen beurteilen dieselben 1.000 [Fashion-Bilder](evidence/pt11/lease11kk/kp_fashion.json), 1.000 [KMNIST-Bilder](evidence/pt11/lease11kk/kp_kmnist.json) bzw. 697 [UCI-Ziffern](evidence/pt11/lease11kk/kp_uci.json). Bei Fashion und KMNIST sind die 950 Lehrbilder einer Schule von den anderen sieben Schulen getrennt. Für UCI überschneiden sich die neuen Ziehungen. Die Prüfung bleibt je Bestand getrennt vom Unterricht. Ein numerischer Vergleich mit den früheren KE-Schulen würde zugleich die Ziehung und die Unterrichtsmenge verändern.

Zwei Geber erhalten dieselben zehn aus den ersten lokalen Verwechslungen bestimmten Paaraufträge. Je 24 Lehrbilder pro Klasse und Geber. Der Empfänger geht mit 23 eigenen Beispielen pro Klasse in sechs weitere Unterrichtsrunden mit je vier neuen Bildern pro Klasse. Er hält die Entscheidung und beide möglichen Antworten vor jeder Rückmeldung fest. Der Prüfbestand bleibt außerhalb dieser Wahl.

## KP.6–8 · Vergleich nach 47 eigenen Beispielen je Klasse

| Richtige Antworten | Fashion / 8.000 | KMNIST / 8.000 | UCI / 5.576 |
|---|---:|---:|---:|
| Lokal | 5.984 | 4.306 | 4.961 |
| Zweierwahl | 6.042 | 4.375 | 5.028 |
| Dreierwahl | 6.008 | 4.381 | 5.042 |
| Zustimmung | 6.034 | 4.397 | 5.043 |
| **Gelernte Wahl** | **6.036** | **4.385** | **5.044** |
| Gelernt mit vierfachem Schadenpreis | 6.034 | 4.385 | 5.044 |
| Gelernt ohne Abstand | 6.034 | 4.386 | 5.043 |

Das erste Duell bleibt gleich. Beim zweiten darf der dritte lokale Kandidat nur dann übernehmen, wenn die Summe der bestellten Paarwerte für ihn spricht. Die einfache Zustimmung verlangt zusätzlich beide Einzelstimmen. KP lernt aus den bisherigen Korrekturen und Schäden des zweiten Duells gegenüber der Zweierwahl. Vier Erfahrungsgruppen trennen Zustimmung und Widerspruch jeweils bei kleinem und großem lokalem Abstand. Ein ausgeglichener früherer Saldo lässt die einfache Zustimmung entscheiden.

| Gelernte Wahl gegen Zustimmung | Fashion | KMNIST | UCI |
|---|---:|---:|---:|
| Geänderte Antworten | 42 | 80 | 1 |
| Reparaturen / neue Fehler | 14 / 12 | 13 / 25 | 1 / 0 |
| Reparaturen minus viermal neue Fehler | −34 | −87 | +1 |
| Schulsiege / Niederlagen / Gleichstände | 2 / 1 / 5 | 0 / 4 / 4 | 1 / 0 / 7 |

Schuldifferenzen in Reihenfolge der Startwerte. Fashion ab 28208 mit 0, −4, 0, 0, +4, 0, 0, +2. KMNIST ab 28216 mit 0, −3, −1, 0, 0, 0, −6, −2. Die verlangten fünf Schulsiege je externem Bestand fehlen. Gegen lokal stehen bei der gelernten Wahl 344 Korrekturen und 292 Schäden auf Fashion sowie 301 Korrekturen und 222 Schäden auf KMNIST. Sie kann trotz positiver Gesamtbilanz einzelne eigene Fähigkeiten beschädigen.

### Wie viel Rückmeldung war tatsächlich nutzbar?

Vor den sechs Runden stimmt die gelernte Entscheidung mit der Zustimmung überein. Sie erreicht auf Fashion 5.957, auf KMNIST 4.198 und auf UCI 4.976 Treffer. Während der Runden erreicht sie auf den 1.920 noch ungelösten Bildern je Bestand 1.471, 1.314 und 1.824 Treffer. Die Zustimmung erzielt 1.472, 1.318 und 1.824.

Nur 36, 42 bzw. 11 Rückmeldungen änderten gegenüber der Zweierwahl überhaupt die Richtigkeit des zweiten Duells. Bei 12, 10 bzw. 23 der jeweils 32 Kombinationen aus Schule und Erfahrungsgruppe blieb sowohl der Gewinn- als auch der Schadenszähler auf null. Bei fünf Fashion- und vier KMNIST-Schulen entspricht die abschließende Entscheidungstabelle der anfänglichen Zustimmung. Auf KMNIST genügten in Schule 28222 zwei frühe Reparaturen ohne Schaden bei widersprechenden Stimmen, um auch dort unabhängig vom Abstand jeden angebotenen Wechsel zuzulassen. Von 25 später gegenüber Zustimmung geänderten Antworten waren vier Reparaturen und zehn Schäden. Der dünne Datenbestand ist eine plausible Ursache für die Schwankung. Der Vergleich ohne Abstand belegt keinen hinreichenden Ausweg.

### Entzug und Aufwand

Nach Entzug von A werden alle sechs Unterrichtsrunden allein für B neu ausgewertet. B kann keine doppelte Zustimmung bilden. Die gelernte Regel darf bei belegtem Nutzen dennoch eingreifen. Sie erreicht 5.970, 4.362 bzw. 5.025 Treffer, die Zweierwahl mit B 5.973, 4.344 bzw. 5.024. Nach Entzug beider Quellen stimmen die lokalen Pakete bytegenau mit dem Neuaufbau überein. Alle Regeln erzielen wieder 5.984, 4.306 bzw. 4.961 Treffer.

## KP.9 · Gleiche Bestellung, unterschiedliche Speicherung

Die beiden externen Bestände kosten **je** acht Schulen 128.320 übertragene Bytes und 7.680 Beispieleinsätze beim Geber. Für UCI sind es 43.840 Bytes bei derselben Zahl von Einsätzen. Die Kalibrierung mit zwei Gebern erfordert je Bestand 57.600 Skalarprodukte der Köpfe, die erneute Auswertung mit B weitere 38.400. Beide Alternativen sind für jede dieser Antworten verfügbar. Die historische Auswertung einzelner Wechsel ist zusätzlicher Aufwand gegenüber bloßer Zustimmung. Auch der Aufbau der lokalen Regressionen und die Nachrechnung kosten Rechenzeit.

| Gesamte Einsatzdateien je externem Bestand | Bytes für acht Schulen | Skalarprodukte je Prüfbild |
|---|---:|---:|
| Eigenkopf | 63.360 | 10 |
| Zusammengefasste Zweierwahl | 126.640 | 20 |
| Getrennte Geber mit KE-Zustimmung | 190.872 | 30 |
| Getrennte Geber mit KP | 191.184 | 30 |

Gegenüber dem tatsächlich gemessenen KE-Paket benötigt KP je Schule 39 zusätzliche Bytes, davon drei für die Entscheidungstabellen einschließlich beider Diagnosen. Der Rest entfällt auf Kennung und Prüfsumme. Die Vergleichsdatei von KE enthält auch ihre Optionsfelder. Die Werte beschreiben die gemessenen Pakete und Skalarprodukte. Aus ihnen folgt keine Laufzeitgarantie.

## KP.10 · Nachweise und Grenzen

[Externe Rekonstruktion ab den Originalbildern](https://github.com/Griggelor/VibeWeights/actions/runs/53023465040) zum [Stand 519095ba](https://github.com/Griggelor/VibeWeights/commit/519095badb8d49e9c703bec184b96a9cac7ee128). Die [Prüfung](evidence/pt11/lease11kk/verify_kp.py) löst die Regression im Merkmalsraum, bestimmt Paaraufträge, Einzelstimmen und Kosten neu und rekonstruiert je Bestand 96 Chargen einschließlich der Wiederholung nach Einzelentzug sowie 32 Einsatzdateien mit ihren Antworten. Lokal lagen die externen Ergebnisarchive vor. Die lokalen Prüfungen verwendeten die UCI-Rohdaten, synthetische Bilder mit 196 Eingängen und die drei Ergebnisarchive.

Lokal Linux, Python 3.12.16 und NumPy 2.3.5. Zehn KP-Tests und 50 angrenzende Tests bestanden ohne Warnungen oder Auslassungen in 6,063 s und mit Optimierung in 9,183 s. Die ersten Sammelläufe im lokalen Teilbestand erreichten die JN-Gegenprobe wegen fehlender Altabhängigkeiten nicht. Nach Ergänzung von JH und den historischen Prüfern bis JA liefen beide vollständigen Suiten. Der erste Aufruf der Auswertung scheiterte am unvollständigen Schleifenausdruck für leere Gruppen. Die korrigierte Auswertung prüft zusätzlich sämtliche Zwischensalden gegen die Ergebnisse beider Duelle.

UCI normal und optimiert bytegleich zum Archiv, zusätzlich unabhängig rekonstruiert. Alle 65.536 Kombinationen aus Zählerständen von null bis drei in den vier Gruppen ergaben dieselben Entscheidungen in Lernregel und Nachrechnung. Die synthetische Gegenprobe verändert alle Prüfziele und danach ein Bild der letzten Unterrichtsrunde. Im ersten Fall bleiben Köpfe, Lernverlauf und Ausgaben gleich. Im zweiten bleiben alle früheren Entscheidungen gleich und der letzte Eigenkopf ändert sich. Sieben manipulierte Felder in einer synthetischen Schule wurden bei der Nachrechnung abgewiesen.

### Nachbau im Projektstamm

```bash
set -eo pipefail
export PYTHONPATH=src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=docs/evidence/pt11/lease11kk
modules="test_benefit11kp test_consent11ke test_duels11kb test_purchase11jr test_experts11jg test_compact11jn"
python -B -W error -m unittest $modules
PYTHONHASHSEED=97 python -O -B -W error -m unittest $modules
python -B -W error scripts/benefit11kp.py | cmp - "$p/kp_uci.json"
python -I -B -W error "$p/verify_kp.py" "$p/kp_uci.json"
python -I -S -B -W error "$p/report_kp.py"
```

UCI erfordert die unveränderte Zifferndatei aus scikit-learn. Für die externen Originale den [Bildlauf](../.github/workflows/pt11kp-check.yml) verwenden. Bei bereits vorliegenden, getrennten JI-Verzeichnissen mit Namen `fashion` und `kmnist` im Projektstamm genügt anschließend diese Schleife.

```bash
for dataset in fashion kmnist
do
  python -B -W error scripts/benefit11kp.py "$dataset" | cmp - "$p/kp_$dataset.json"
  python -I -B -W error "$p/verify_kp.py" "$p/kp_$dataset.json" "$dataset"
done
```

Der nächste aussagekräftige Vergleich braucht neue Prüfbilder und ausreichend viele frühere Fälle mit unterschiedlichen Folgen. Vor weiteren Freigabeversuchen die reine Zustimmung und die günstigere Zweierwahl als Referenzen beibehalten. Der bisherige Einzeleffekt nach Entzug von A auf KMNIST ist eine Entwicklungsbeobachtung.
