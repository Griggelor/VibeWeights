# PT11LI · Getrennte Lernspuren und geprüfte Übergabe

[Plan](PT11LI_PLAN.md) · [Code](https://github.com/Griggelor/VibeWeights/commit/f673d9d3f4d508f2034afba6fa42c4e045a82479) · [Windows und Ubuntu](https://github.com/Griggelor/VibeWeights/actions/runs/53039027384) · [Paket](https://github.com/Griggelor/VibeWeights/actions/runs/53039027384/artifacts/18360850589)

**Das Offline-Paket enthält 97 Dateien.** 1.144.339 Byte, SHA-256 `d7b1b8c3309347a389965a4f2116fc9bb704a4ac37f4651a5bb2899293a49517`. Der lokale Bau, der Windows-Bau und der Ubuntu-Bau stimmen bytegenau überein. Auch das heruntergeladene GitHub-Artefakt enthält exakt diese Datei. Die 255 Pakettests liefen lokal in 84,937 s, unter Windows in 39,819 s und unter Ubuntu in 18,997 s. Alle fünf Demos bestanden. Ein früherer lokaler Bau mit 252 Tests ist überholt.

## Befund am gespeicherten Stand

Im ersten LG-Stand konnte der Lader nach einer Vertauschung der beiden Zielspuren einen beeinflussten Kopf als rein lokal zurückgeben. Die [Demo](evidence/pt11/peer11kx/demo_li.py) lieferte dann nach Entzug die drei Antworten 0,1,2 statt 0,0,0. In LE war der Fehler auch mit zwei vollständig ganzzahligen Spuren reproduzierbar. Die Referenz im Forschungsversuch prüfte die Köpfe, der einzelne Neustart ohne diese Referenz war unzureichend geschützt. Das war für den Widerruf ein erheblicher Fehler.

Drei Gegenproben an LE, LG und LH schlugen vor der Korrektur erwartungsgemäß fehl. Die Metadaten binden nun Schrittzahl, Eingabeenergie, Rollen, Form, Typ und geordneten Inhalt der Felder mit einer Prüfsumme. Die lokale Spur muss nichtnegative ganzzahlige Summen, plausible Größen und dieselbe Merkmalsbelegung wie der Faktor aufweisen. Alle drei Fälle bestehen nach der Korrektur. Das alte ungebundene Laborformat wird beim Laden abgewiesen. Es war nur temporärer Lernzustand dieser Versuche. Bestehende JV-Einsatzdateien bleiben unverändert.

Der Schutz betrifft unbeabsichtigte Änderung und Vertauschung. Wer die Daten und die Prüfsumme neu erzeugt, kann eine andere Geschichte behaupten. Nur vertrauenswürdige eigene Zustände verwenden. Der Unterschied zweier Spuren kann übernommene Beiträge preisgeben. Eine Rücknahme löscht keine frühere Datei.

## Was die Demo beweist

Zwei der drei angebotenen Richtungen verbessern die Kontrolle auf den eigenen Beispielen. Das neue Gewicht reagiert anschließend auf Merkmale, die in den lokalen Eingaben nie vorkommen. Nach dem Neustart und zehn weiteren Lektionen ohne Geber erreicht die Demo weiterhin drei von drei, die reine Eigenlehre eine von drei. Der zurückgenommene Kopf entspricht bei allen elf Ständen der vollständigen Neulehre. Das ist ein gezielt konstruierter Funktionsbeweis. Die Wirksamkeit auf Sprachaufgaben wird in [LG](PT11LG_RESULTS.md) und [LJ](PT11LJ_RESULTS.md) separat ausgewertet.
