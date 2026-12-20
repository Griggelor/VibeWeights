# PT06R · Zwei Hinweise per Text und eine dritte Frage

Der [Forschungsdialog](../scripts/lesson06r.py) startet mit vier vorbereiteten synthetischen Profilen. Sie kennen unterschiedliche Fakten und vier feste Fragemuster. Die Lehrperson bestätigt pro Frage einen Wert. Das Programm beurteilt damit die internen Antwortversuche und lernt bei ausreichender Evidenz, wen der Leser einlädt. Die Wörter gelangen nur in die Bewertung. Der aktive Leser erhält keine vorgegebene Partnerkennung.

Im vollständigen Checkout mit den [CPU-Abhängigkeiten](../.github/workflows/pt06r.yml) starten.

```sh
python scripts/lesson06r.py
```

Der Dialog beginnt nach dem Einrichten der Übung. Er erwartet die folgenden Zeilen einzeln. Nur synthetische Daten verwenden. Das Journal enthält unverschlüsselte Texte und wird bei regulärem Programmende gelöscht. Die Datenbank wird zwischen den bestätigten Schritten neu geöffnet. Ein neuer Programmstart setzt die Übung zurück.

## 1 · Ausprobieren

```text
Prüfe Welche Angabe zu Paket Kaspar in Klara ist das Zeichen, wenn die Farbe feststeht?
Richtig ist Wolke.
Ja
```

Erwartet wird „Prüfung nicht bestanden.“ Die Quelle liefert einen falschen Wert. Mit dem Präfix „Prüfe“ wird weder ein neuer Partner gesucht noch die Einladung geändert.

## 2 · Zwei andere Fälle unterrichten

```text
Welche Angabe zu Paket Isidor in Ines ist das Zeichen, wenn die Farbe feststeht?
Richtig ist Schiff.
Ja
Welche Angabe zu Paket Jasper in Johanna ist das Zeichen, wenn die Farbe feststeht?
Richtig ist Uhr.
Ja
```

Nach dem ersten bestätigten Hinweis bittet der Dialog um eine weitere Frage derselben Form. Nach dem zweiten meldet er die Änderung der Einladung. Mit „Nein“ kann eine offene Eingabe verworfen werden.

## 3 · Ohne weiteres Lernen prüfen

```text
Prüfe Welche Angabe zu Paket Kaspar in Klara ist das Zeichen, wenn die Farbe feststeht?
Richtig ist Wolke.
Ja
Ende
```

Nun wird „Prüfung bestanden.“ erwartet. Ein [automatischer Prozesstest](../tests/test_dialog06r.py) prüft zusätzlich einen abgebrochenen Hinweis und die weiterhin erfolglose Zwischenprüfung nach nur einer Bestätigung.

## Einordnung

Das ist eine einzelne, kontrollierte Unterrichtsübung. Eine Prüfung vergleicht mit dem angegebenen Wort. Der Dialog gibt keine ungeprüften Vorschläge aus. Er akzeptiert nur die bekannten Frageformen und einzelne Namenswörter als Antworten. Die Lehrperson muss verlässlich sein. Zwei konsistente Falschangaben können die Einladungen umkehren. Bei unbekannten Formulierungen bleibt der [PT06N-Dialog](PT06N_INQUIRY.md) der getrennte Entwicklungsweg. [Ergebnisse und Einschränkungen](PT06R_RESULTS.md).
