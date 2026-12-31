# PT11KX bis LL · Wie viel bleibt nach einer einmaligen Gewichtsübernahme?

**31. Dezember 2026** · [Ausgangspunkt PT11KW](https://github.com/Griggelor/VibeWeights/commit/d3b2fceb6378d056f961284d59828f491fd762ce) · [Lerncode](https://github.com/Griggelor/VibeWeights/commit/f673d9d3f4d508f2034afba6fa42c4e045a82479) · [Kontrollversuche](https://github.com/Griggelor/VibeWeights/commit/eb6f4bea72b8912727d8cf56f82987f1094c28d9) · [Messinventar](evidence/pt11/peer11kx/index.json) · [Fortsetzung](BACKLOG.md#nächste-arbeitspakete)

**Der Schüler kann ausgewählte Gewichtsrichtungen einmalig aufnehmen, ohne die Quelle weiterlernen und wieder einen rein lokalen Kopf ausgeben.** Ob die Übernahme sinnvoll ist, hängt von den späteren Fragen ab. Die neue Bestätigungsgruppe liefert einen frühen Nutzen, aber keinen verlässlichen dauerhaften Vorsprung. Der wichtigste nächste Vergleich betrifft die Fälle, in denen der lokale Kopf nach weiterem Lernen eine zuvor richtige Antwort verliert.

## Vom Geber zum eigenständig weiterlernenden Schüler

Der Projektauftrag ist die schrittweise, widerrufbare Kombination von Fähigkeiten. Für diesen Versuch wurden Merkmalsraum, Unterrichtsfolge, mögliche Eingriffe, Zuordnungsregeln und Schadenpreise vorgegeben. KX lernt aus Urteilen früherer Empfänger. KZ entscheidet aus vergangenen Wirkungen über weitere Prüfungen. LG nimmt die gewählten Gewichtsrichtungen auf. LK lernt aus der späteren Bilanz, welchen Kopf es einsetzen soll. Die Verfahren haben weder ihre eigenen Erfolgskriterien erfunden noch eine allgemeine Fähigkeit zum selbstständigen Wissenserwerb bewiesen.

1. [KX](../src/vibeweights/peers11kx.py) trennt exakte Gewichtsrevisionen und abhängige Berichte. Nur bereits abgeschlossene Schulen können die nächste beeinflussen. [KZ](../src/vibeweights/query11kz.py) begrenzt die bezahlten Gegenantworten. [LB](../scripts/select11lb.py) unterstützt unterschiedliche Klassenzahlen und einen expliziten Verzicht auf fremde Zeilen.
2. [LE](../src/vibeweights/cumulative11le.py) bewahrt die Merkmalskorrelationen und Zielmomente der gesamten lokalen Lehre. Das erklärt den Weg zurück zur Qualität einer vollständigen Neulehre. Bei 208 Beispielen benötigt der unkomprimierte lokale Stand rund 3,54 MB. Die ursprünglichen Eingaben allein wären rund 0,85 MB groß. Der einzelne Vorhersagekopf bleibt klein. [LH](../src/vibeweights/compact11lh.py) verdichtet die belegten Komponenten der LE-Statistik.
3. [LG](../src/vibeweights/prior11lg.py) fügt ausgewählte Richtungen ein einziges Mal zu den Zielmomenten hinzu. Neue Lektionen ändern danach die Merkmalskorrelationen und die lokalen Ziele auf beiden Spuren gleich. Der Beitrag wirkt dadurch je nach neuem Eigenwissen unterschiedlich weiter. Die Zerlegung in [LL](PT11LL_RESULTS.md) zeigt den Unterschied zwischen einer anfangs unbelegten Dimension und einem nachgewiesenen neuen Nutzen. Eine LE-Maske auf den signierten LG-Stand anzuwenden könnte relevante Information löschen.
4. Eine fortlaufend getrennte lokale Spur ermöglicht den vollständigen Rückbau. Die Differenz der beiden Spuren legt den Beitrag offen. Frühere Kopien bleiben bestehen. Die Speicherung schützt weder vor Rekonstruktion des Lehrmaterials noch vor vorsätzlich neu erzeugten Archiven. Nur vertrauenswürdige eigene Zustände verwenden. [LK](PT11LK_RESULTS.md) vergleicht eine vorübergehende Rückkehr zur lokalen Spur mit dauerhafter Nutzung. Ein Widerruf entfernt die andere Spur aus dem neuen Stand.

Die Versuche nutzen kleine lineare Klassifikationsköpfe mit gemeinsamer Eingabekodierung. Ein Geber liefert lokal erlernte Gewichte in diesem Raum. Weder ein vollständiges Sprachmodell noch ein externer Denkkern wurde übernommen. Der aktive Weltbildkern, die aktive Population und die optionale Rolle von Cale bleiben unverändert.

## 15 Entwicklungsstufen

| Plan und Ergebnis | Frage | Messung und Entscheidung |
|---|---|---|
| [KX](PT11KX_PLAN.md) · [Befund](PT11KX_RESULTS.md) | Lernt eine Schule aus den Erfahrungen anderer? | Nach Abzug erwarteter Alterswirkung besser als mit vertauschten Quellen. Gegen KR kein Gewinn. |
| [KY](PT11KY_PLAN.md) · [Befund](PT11KY_RESULTS.md) | Überträgt sich die gemeinsame Bewertung? | 1.894 Treffer gegenüber KR 1.898 und Unterrichtsmenge 1.897. 2.304 verschiedene Fragen, 6.912 Anwendungen. |
| [KZ](PT11KZ_PLAN.md) · [Befund](PT11KZ_RESULTS.md) | Wann lohnt eine zweite Antwort? | Preis je Zusatzantwort einbezogen. Die Altersregel und KR bleiben stärker. |
| [LA](PT11LA_PLAN.md) · [Befund](PT11LA_RESULTS.md) | Trägt die ausgedünnte Mischung? | Weniger Beiträge, aber einfache gegenseitige Wahl stärker. Beim Weiterlernen allein aus dem letzten Kopf geht Leistung verloren. |
| [LB](PT11LB_PLAN.md) · [Befund](PT11LB_RESULTS.md) | Wie viele Klassen kann die Auswahl verarbeiten? | Neue Versuche mit 2 bis 16 Klassen. Rechengrenze bei 64 korrigiert und über 65 geprüft. |
| [LC](PT11LC_PLAN.md) · [Befund](PT11LC_RESULTS.md) | Kann Zustimmung billiger sein? | 16.000 Bildantworten identisch. 92.048 und 87.927 statt je 240.000 Skalarprodukte. |
| [LD](PT11LD_PLAN.md) · [Befund](PT11LD_RESULTS.md) | Funktioniert das erste Gesamtpaket? | Korrigierter Bau mit 229 Tests. Durch LI abgelöst. |
| [LE](PT11LE_PLAN.md) · [Befund](PT11LE_RESULTS.md) | Wie lässt sich ohne alte Einzelbeispiele weiterlernen? | 352 lokale Köpfe bytegleich mit vollständiger Neulehre. Alle 2.464 weichen Kontrollen reproduziert. |
| [LF](PT11LF_PLAN.md) · [Befund](PT11LF_RESULTS.md) | Spart die Bildentscheidung Zeit? | Bei Einzelbildern 25,4 und 27,5 Prozent im Median auf dem Linux-Runner. Bei Stapeln bleibt die dichte Referenz schneller. |
| [LG](PT11LG_PLAN.md) · [Befund](PT11LG_RESULTS.md) | Lässt sich eine Gewichtsrichtung direkt einlernen? | Die nach sechs Beispielen gewählte Zuordnung gewinnt auf zwei Entwicklungsgruppen laufend 17 und 41 Treffer. Die vorab gewählte Einzelregel verfehlt das Ziel. |
| [LH](PT11LH_PLAN.md) · [Befund](PT11LH_RESULTS.md) | Was lässt sich verlustfrei verdichten? | Für LE im Mittel je Konfiguration 4,37 bis 12,86 Prozent kleiner als bereits komprimierte volle Stände. |
| [LI](PT11LI_PLAN.md) · [Befund](PT11LI_RESULTS.md) | Kann man die Übernahme zurücknehmen? | Vermischung der Spuren beim Laden verhindert. 255 Pakettests und fünf Demos auf beiden Systemen. |
| [LJ](PT11LJ_PLAN.md) · [Befund](PT11LJ_RESULTS.md) | Bleibt die frühe Hilfe auf neuen Fragen? | 361 statt 350 im Unterricht, 156 statt 158 am Schluss. Vierte Erhebung mit 1.008 verschiedenen Fragen. |
| [LK](PT11LK_PLAN.md) · [Befund](PT11LK_RESULTS.md) | Wann selbst auf lokal zurückschalten? | Bisherige Bilanz und sparsames Nachfragen schlagen die besten festen Fristen im Unterricht nicht. |
| [LL](PT11LL_PLAN.md) · [Befund](PT11LL_RESULTS.md) | Was bleibt von einer Reparatur übrig? | 14 von 19 lösen später beide Köpfe, eine bleibt exklusiv. Kein robuster Vorteil bisher unbelegter Dimensionen. |

## Warum die frühe Hilfe nicht ausreicht

Beim ersten Einsatz auf den 288 festen Fragen verbessert die einmalige Übernahme 19 Antworten und beschädigt acht. Zehn Lektionen später stehen fünf Reparaturen sieben Schäden gegenüber. [Die vollständige Kreuztabelle](PT11LL_RESULTS.md) zeigt, dass vier der fünf exklusiven Erfolge am Ende andere Fragen betreffen als zu Beginn. Zwei schützen vor einem Rückfall. 20 vorher von beiden gelöste Fragen beantworten beide später falsch. Ein einziges Umschaltsignal für den gesamten Kopf kann diese Fälle kaum unterscheiden. Ob eine feinere Entscheidung besser wäre, ist offen.

Die drei Angebote greifen auf dieselben Fragen zurück. Die 720 Fragen im Unterricht werden jeweils vor ihrer eigenen Lehre gemessen. Die 288 festen Fragen steuern keinen Lernschritt. Die sechs Schulen bilden die Vergleichseinheiten. Der laufende Vorsprung von elf verschwindet nach Weglassen der zwei günstigsten Schulen vollständig. Bei vierfachem Schadenpreis sind 28 Reparaturen und 17 Schäden ein Saldo von −40.

## Herkunft und Grenzen

[KK](PT11KK_PLAN.md), [KY](PT11KY_PLAN.md) und [LJ](PT11LJ_PLAN.md) beschreiben Originaldateien, Quoten und Ausschlüsse. Englische GoEmotions-Beiträge nach Demszky und Mitautoren, gruppiert, gefiltert und umkodiert nach den dort dokumentierten Bedingungen. Die übrigen historischen Texteingaben dienen als Sperrliste. Über vier Aufteilungen je 17.752 gesperrte Verfasser und Gesprächsfäden. Ähnliche Wortmengen werden ausgeschlossen, sinngleiche Umformulierungen sind weiter möglich. Nach der jetzigen Auswertung sind alle vier Aufteilungen Entwicklungsmaterial.

[LC](PT11LC_PLAN.md) verwendet bislang ungezogene Positionen der Trainingsdaten von Fashion-MNIST und KMNIST. Die Originalhinweise und Nutzungsbedingungen sind dort verlinkt. Nur aggregierte Kennzahlen, Zuordnungen und Prüfsummen im Ergebnisarchiv. Keine Originaltexte, Bilder, Urheberkennungen oder erlernten Spuren. Bildzeiten gelten für den jeweiligen GitHub-Linux-Runner mit einem Rechenthread. Kein Geschwindigkeitsnachweis auf Strix Halo.

## Fehler und Gegenprüfungen

- Das unveränderte KU-Paket ließ sich mit 186 Tests reproduzieren. Der erste LD-Bau war trotz 226 grüner Tests bei Gleichständen von der Reihenfolge abhängig. Ein direkter Familieneingang akzeptierte doppelte spätere Fragen. Die Summengrenze blockierte bereits 64 Klassen. [KX](PT11KX_RESULTS.md) und [LB](PT11LB_RESULTS.md) zeigen Gegenbeispiele und Korrekturen. Erneute Originalläufe ließen die bisherigen Messwerte unverändert.
- Bei vertauschten gespeicherten Spuren konnte der Rückbau fremde Information behalten. Drei vor der Korrektur fehlschlagende Tests und die neue geordnete Prüfsumme sind in [LI](PT11LI_RESULTS.md) dokumentiert. Die erneuten LE-, LG- und LH-Läufe verwenden diese Bindung. Frühere ungebundene Laborstände werden abgewiesen.
- Der erste LJ-Versuch brach vor dem Lernen wegen einer erschöpften Klasse ab. Die [korrigierte Festlegung](PT11LJ_PLAN.md) erhält alle Ausschlüsse und die Prüfgrößen. Für den vollständig fremden Geber wurden bei der manuellen Zusammenfassung zunächst 23 Paarungen gezählt. Der erneute Abgleich ergibt 22. Der Archivprüfer kontrolliert jetzt alle drei Summen. Kopfkennungen und Treffer blieben gleich.
- Die unabhängigen Nachrechnungen starten bei KY, LJ und LL mit den Originaldateien. LJ und LL verwenden eine separate Singulärwertzerlegung, der Schüler selbst eine kumulative Faktorisierung. [KZ](evidence/pt11/peer11kx/check_kz.py) lässt sich aus alten Protokollen nachrechnen. [Die Quervergleiche](evidence/pt11/peer11kx/verify_learning.py) prüfen LA, LE, LG und LH auf gemeinsame Ergebnisse und Kosten. Sie erkennen elf gezielt veränderte Teststände. Einzelne Schuldifferenzen oder komprimierte Größen lassen sich aus Summen allein nicht vollständig rekonstruieren.

## Tests und Nachbau

[3.339 PT11-Tests und Studio auf GitHub](https://github.com/Griggelor/VibeWeights/actions/runs/53039027327) auf dem letzten Stand der Lernmodule, darunter 81 neue Tests in neun Modulen. Studio separat sieben und drei Tests sowie die Browserprüfungen. Die späteren Versuche verwenden eigene Nachrechnungen, sie zählen nicht zu den 3.339. Lokale Auswahl aus 31 Testmodulen mit 297 Tests regulär in 81,673 s und optimiert in 87,218 s. Zusätzlich sechs KY-, sechs LJ- und acht LK-Prüfungen. Pakettests und lokale Auswahl überlappen die GitHub-Tests.

Im vollständigen Projektstamm, Python 3.12 mit NumPy 2.3.5. Für die reine Archivprüfung mit verify.py genügt die Standardbibliothek. Git-Dateien mit LF auschecken, da das Inventar die gespeicherten Bytes prüft.

```bash
d=docs/evidence/pt11/peer11kx
export PYTHONPATH=.:src:scripts:tests OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -S -B -W error "$d/verify.py"
python -I -B -W error "$d/test_verify_ky.py"
python -I -B -W error "$d/test_lj.py"
python -I -S -B -W error "$d/test_lk.py"
python -I -S -B -W error "$d/retention.py"
python -I -S -B -W error "$d/transitions.py"
python -B -W error -m unittest discover -s tests -p 'test_*11*.py'
```

Die Standardprüfung ersetzt keinen Originallauf. [LJ](../.github/workflows/pt11lj-check.yml) und [LL](../.github/workflows/pt11ll-check.yml) enthalten die exakten Bezugsorte, numerischen Einstellungen, Nachrechnungen und den abschließenden Bytevergleich. Die jeweiligen Läufe lassen sich über GitHub Actions wiederholen. Die [zusätzliche Archivprüfung](../.github/workflows/pt11kx-evidence.yml) arbeitet nach Einrichtung von Python und NumPy ohne die Originalbestände.

## Testpaket

[LI auf Windows und Ubuntu](https://github.com/Griggelor/VibeWeights/actions/runs/53039027384) · [Archiv](https://github.com/Griggelor/VibeWeights/actions/runs/53039027384/artifacts/18360850589) · [Bauanleitung und Funktionstest](PT11LI_PLAN.md). Für ein freies Ausgabeziel im Projektstamm ausführen.

```bash
python -I -B -W error "$d/package_li.py" VibeWeights-PT11LI.zip
python -I -S -B -W error "$d/verify.py" VibeWeights-PT11LI.zip
```

Danach vollständig auf einem lokalen Dateisystem mit Hardlinks entpacken, bei Bedarf einmal `python -m pip install -r requirements.txt` ausführen und `Test.cmd` oder `python -I -B -W error selftest.py` starten. Das Paket enthält die offline nutzbaren Lernpfade durch LI mit künstlicher Demo, keine nachfolgenden Originaldatenversuche oder Zeitmessungen. Die Berichte und Nachrechnungen für LJ, LK und LL liegen im Repository. Der Inhalt lässt sich nach Ablauf des GitHub-Artefakts aus dem Stand dieses Berichts bytegleich neu bauen.
