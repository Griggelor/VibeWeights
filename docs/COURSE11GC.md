# PT11GC, GD und GE · Ergebnisse und Nachbau

[Ausgang](https://github.com/Griggelor/VibeWeights/commit/afaae656f7ce77d74850daf2b653a8023884f64f) · [Vorabpläne](https://github.com/Griggelor/VibeWeights/commit/f471b60d36e7ed721bb6990415a307522f6eb977) · [Getesteter Code](https://github.com/Griggelor/VibeWeights/commit/e1c84cff34805c91ee329d718fdf1fad02a9c4ef) · [Archivstand](https://github.com/Griggelor/VibeWeights/commit/6dd508aa8f7c83ada8f78a574f5a0cb0463dd7f1) · [Prüfsummen und Festlegungen](evidence/pt11/choice11gc/index.json) · [Gegenprüfung](PT11GC_REVIEW.md)

**Bei einer echten Wissenslücke brachte gezieltes eigenes Lernen den größten Gewinn.** Wenn die Zuverlässigkeit einer Quelle von einer Tätigkeit auf die nächste übertragbar war, halfen auch einzelne fremde Gewichte. Mit unabhängigen Stärken verschwand der Vorteil. Die neuen Auswahlregeln bleiben im Forschungslabor. Es gab keinen Eingriff in die aktive Population oder den Weltbildkern, keine Auslese fremder Modellbestände und keine Aktivierung von Cale.

| Version | Was der Lernende im Versuch tut | Stärkste Einschränkung |
|---|---|---|
| [GC](PT11GC_RESULTS.md) | Aus 19.814 verspäteten eigenen Beobachtungen lernen, einzelne Lehrangebote bewerten, auf Käufe verzichten und einen gemeinsamen Betrag verteilen. | Bei späterer Zuteilung 576 Einheiten gespart und 294 Nettopunkte vor der FK-Liste. 14 Punkte hinter kumulierter Planung. Ohne Anrechnung der Ersparnis 282 Punkte hinter FK. |
| [GC mit zwei Aufgaben](PT11GC_POOL_PLAN.md) | Bei gleichem Gesamtpreis 301 Einheiten über 190 von 256 Aufgabenpaaren verschieben. | 24 Starts gewonnen und acht verloren. Der Unterschied sinkt von +114 auf −32 ohne die zwei stärksten Vorteile. |
| [GD](PT11GD_RESULTS.md) | Die Unsicherheit über die eigene Fragewahl aus Umfang, Verteilung und Richtung früherer Erträge schätzen. | 1.893 Treffer nach 24 eigenen Fragen je Fall, gegenüber 1.707 mit der früheren Tabelle. Die einfache Deutung des Unterrichts hat fünf Treffer mehr. Beide Verfahren profitieren von der vorgegebenen Struktur. |
| [GE](PT11GE_RESULTS.md) | Fremde Einzelgewichte nach eigenen späteren Beobachtungen voll oder halb verwenden oder entfernen. Nach weiterem eigenem Lernen stimmen 768 von 768 Vergleichen mit dem Weg ohne den Beitrag. | Kein Sieg über die eigene weitergelernte Wahl in acht Bedingungen. Im größten Konflikt 1.098 Treffer statt 895 ohne Filter, lokal 1.108. |
| [GE mit echter Lücke](PT11GE_BRIDGE_PLAN.md) | An drei bekannten Tätigkeiten prüfen, ob die Erfahrung einer Quelle bei einer unbekannten vierten helfen könnte. | Gegen die lokale Wahl +133 bei zusammenhängenden Stärken und −52 bei unabhängigen. Vier umgeleitete eigene Fragen erzielen +1.036 in der Lücke und −145 bei Bekanntem, insgesamt +891. |

Alle Versuche verwenden simulierte Lehrende und eingegrenzte Aufgaben. Der Projektinitiator gibt die Ziele vor. ChatGPT und drei Entwicklungsagenten haben Verfahren, Merkmale, Umgebungen und Kontrollen entworfen. Aus den eigenen Erfahrungen entstehen Bewertungen und Wortgewichte. Die Lernenden haben die Aufgabenstruktur und Auswahlalgorithmen nicht selbst entwickelt. Ergebnisse über verschiedene Versuchswelten lassen sich wegen unterschiedlicher Aufgaben, Bewertungen und Kosten nicht addieren.

## Prüfung ohne Installation

Aus dem aktuellen Zweig nach dem Archivcommit ausführen. Für die kurze Prüfung werden Python 3.12 und die Dateien im [Archiv](evidence/pt11/choice11gc/) sowie [models.json](evidence/pt11/demand11fr/models.json) und [weights.json](evidence/pt11/demand11fr/weights.json) der Vorgängerrunde benötigt. Kein Netzwerk, Spender oder NumPy.

```bash
d=docs/evidence/pt11/choice11gc
python -B -W error "$d/verify.py"
python -B -O -W error "$d/verify.py"
```

Der [Prüfer](evidence/pt11/choice11gc/verify.py) vergleicht Längen und SHA-256 und startet vier Nachrechnungen einzeln. Beide Modi lieferten dieselbe Ausgabe in 26,902 und 26,363 s. Der letzte Text ist `9 JSON artifacts, 257 test modules, GC through GE OK`. In einer separaten Kopie wurden die neun JSON-Nutzdateien und die Testauswahl jeweils um ein Byte verändert und entfernt. Zusammen mit einer zusätzlichen JSON-Datei wurden 21 von 21 Eingriffen erkannt.

- [GC](evidence/pt11/choice11gc/verify_gc.py) rekonstruiert die Koeffizienten aus ganzzahligen Summen mit Dezimalarithmetik, die tatsächlichen Nutzungszeiten aus den Startnummern und die Vergleiche aus den Einzelfällen. Eine [zusätzliche Spur](evidence/pt11/choice11gc/trace_gc.py) bestimmt die von FK abweichenden Schlüssel unabhängig von der Wirkungsrechnung des Hauptprogramms. 41 absichtliche Verfälschungen werden erkannt. Für die Unterrichtsherkunft und die echten Buchungen ist der vollständige Nachbau maßgeblich.
- [GD](evidence/pt11/choice11gc/verify_gd.py) wiederholt die Regressionen mit Brüchen und kontrolliert 24.576 Prüfentscheidungen. Die Schätzung der Unsicherheit gilt für beobachtete informative Urteile. Die drei Messzeitpunkte verwenden dieselben Prüffragen.
- [GE](evidence/pt11/choice11gc/verify_ge.py) rekonstruiert 49.152 Entscheidungen und die Wirkung von 768 gezielt weggelassenen Beiträgen. [Der zweite GE-Prüfer](evidence/pt11/choice11gc/verify_bridge11ge.py) rechnet 229.376 Prüfentscheidungen aus 512 gepaarten Starts nach. Die Endpunkte wurden mit neutraler Identität und unveränderten Ausgaben bestätigt. Die GE-Prüfer erkannten je 16 zusätzlich veränderte Berichte trotz neu gesetzter Prüfsumme im Gegenversuch.

Die Kontrollen setzen einen vertrauenswürdigen Git-Stand sowie einen Host voraus, der tatsächliche Quelle, Stand und Zahlung bestätigt. Gemeinsames Zurücksetzen von Host und Belegen, falsche Herkunftsbescheinigungen und echte Zeit- oder Ausfallkosten über das Labor hinaus sind offen.

## Lokale Tests und vollständige Wiederholung

Linux x86-64, Python 3.12.16, NumPy 2.3.5. Die BLAS- und CPU-Optionen dienen der Vergleichbarkeit mit GitHub. Für die vollständige historische Testsuite gelten die weiteren Pakete des [Workflows](../.github/workflows/pt11bc-check.yml), insbesondere Pillow 13.0.0, imageio-ffmpeg 0.6.0 und ffmpeg. Studio verwendet zusätzlich den bisherigen Referenzstand, Playwright und Chrome.

```bash
d=docs/evidence/pt11/choice11gc
export PYTHONPATH=src:scripts:tests PYTHONUTF8=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -B -W error -m unittest $(head -n 7 "$d/regression.txt")
python -B -W error -m unittest $(cat "$d/regression.txt")
PYTHONHASHSEED=789 python -B -W error "$d/reproduce.py"
```

Die [Auswahl](evidence/pt11/choice11gc/regression.txt) nennt sieben neue und 250 frühere Testmodule. Der [Nachbau](evidence/pt11/choice11gc/reproduce.py) wiederholt alle Versuche in eigenen Prozessen und vergleicht die Ergebnisse mit den Dateien des Zweigs. Bis zu drei Prozesse gleichzeitig. Er überschreibt keine Belege. Ein einzelner Versuch lässt sich mit dem Namen ohne Dateiendung auswählen, etwa `python -B -W error "$d/reproduce.py" training11gc choice11gc`. Die erste Aufgabe prüft das Training und den separaten Anwendungskopf. Die anderen Läufe verwenden die zuvor archivierten, geprüften Gewichte.

Der vollständige Nachbau unter geändertem Hash-Start ergab in 206,270 s alle neun Dateien bytegleich. Die Einzelzeiten unter paralleler Last betrugen 64,772 s für GC-Unterricht, 121,172 s für die Entscheidung, 41,253 s für die Änderungsspur, 97,411 s für die Paare, 6,989 s für die GD-Gewichte, 23,354 s für GD, 36,202 s für GE und 206,073 s für die Lückenprüfung. Das sind keine vergleichbaren Leistungsmessungen.

## Regressionen am 29. Dezember 2026

| Stand | Prüfungen |
|---|---|
| Ausgang afaae656 | 14 frühere Belege in 17,231 s kontrolliert. 74 frühere Tests in 12,407 s und 1.382 bisherige lokale Tests in 181,185 s bestanden. |
| [GC ef7b7943](https://github.com/Griggelor/VibeWeights/commit/ef7b7943909a7f933ac05f01d9cefd3737e2e892) | [GitHub](https://github.com/Griggelor/VibeWeights/actions/runs/52618487989) mit 2.374 Tests in 139,105 s und Studio erfolgreich. 18 neue lokale Tests in 2,657 s. |
| [GD c533f6f5](https://github.com/Griggelor/VibeWeights/commit/c533f6f52ab7a8cd24bd98f48f87df26881e6085) | [GitHub](https://github.com/Griggelor/VibeWeights/actions/runs/52618638113) mit 2.385 Tests in 221,719 s und Studio erfolgreich. 30 lokale Tests einschließlich FT, FZ und GA in 4,834 s. |
| [GE e1c84cff](https://github.com/Griggelor/VibeWeights/commit/e1c84cff34805c91ee329d718fdf1fad02a9c4ef) | [GitHub](https://github.com/Griggelor/VibeWeights/actions/runs/52619049590/job/162828538319) mit 2.404 Tests in 128,081 s. [Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52619049590/job/162828537833) mit sieben Tests in 8,659 s und drei in 4,996 s. Beide Jobs erfolgreich. |
| Gesamte lokale Auswahl | 48 neue Tests in 7,770 s. 1.430 Tests in 293,778 s ohne Warnungen, Auslassungen oder Abbruch bestanden. |

Die erfolgreichen Tests meldeten keine Auslassungen. Lokale und GitHub-Zahlen überlappen sich. Auf GitHub lief `python -m unittest discover -s tests -p 'test_*11*.py'` einschließlich Kontrolle der eingefrorenen BO-Routen. Die Node-Warnung DEP0005 beim Studio-Artefaktdownload besteht. Die anschließenden Archiv- und Dokumentationscommits werden vom Pfadfilter nicht erneut getestet. Die neuen Archivprüfer wurden lokal separat ausgeführt.

## Fehler und Grenzen

Die [unabhängige Prüfung](PT11GC_REVIEW.md) dokumentiert fünf vor der Korrektur reproduzierte Fehler in den neuen Laborpfaden. Hinzu kamen eine anfangs unzureichende Zeitprüfung im Archiv, eine zu späte Ablehnung von Gleitkomma-Startnummern in GD, eine erkennbare Weltbezeichnung im GE-Empfänger und eine Reihenfolgeabhängigkeit bei umsortierter Paarstatistik. Der isolierte Wiederholungslauf blieb nach diesen Korrekturen mit neutralen Kennungen bytegleich. Der verworfene GC-Lauf mit abgerundeter Erwartung wich von der korrigierten Messung ab. Der erste überlappende GE-Dateivergleich brach wegen einer noch leeren Referenz nach 132,412 s ab. Der geordnete Wiederholungslauf und die integrierte Wiederholung bestätigten die Ausgabe.

Eine lokale Zwischenprüfung mit 25 Tests meldete nach 3,330 s einen falschen Sollwert in einem Brückentest. Zwei vollständige Lieferungen sind eine Bedingung des Vergleichs. Nach bewusstem Entzug darf der allgemeine Empfänger mit einer einzelnen verbleibenden Quelle weiterarbeiten. Beide Fälle werden nun getrennt getestet. Die hart kodierte Beschränkung der zulässigen Quellennamen auf A und B wurde ebenfalls entfernt. Die Prüfung umfasst die FT-Grammatik. Menschlich erstellte Gruppen, ein anderer Modelltyp und echte Windows-Messungen auf Strix Halo stehen aus.

Weiter mit [PT11GF](BACKLOG.md#nächste-arbeitspakete). Der nächste Vergleich muss eigene Rückfrage, zusätzliche Quelle und Verzicht unter wechselnden Kosten und Verfügbarkeiten unterscheiden. Vor Nutzung der Übertragungsbefunde mit anderen Modellen bleibt der [frühere native Versuch](PT11FN2_RESULTS.md) separat zu beurteilen.
