# PT02 · Befund der ersten Vorprüfung und einmalige Gegenprobe

20. Dezember 2026 · [Vorabfestlegung](PT02_PREFLIGHT.md) · [Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/50559666162) · [Drachen](evidence/pt02/pt02_preflight-kite/) · [Truhen](evidence/pt02/pt02_preflight-chest/)

**STOP_PREFLIGHT für beide Familien.** Kein Fit. Alle erzeugten Token, Texte und Journalzustände waren nach unabhängigem Neustart identisch. 39 verschiedene Eingaben je Familie und Prozess bei 78 Wertungszeilen, zwei gemeinsame Anker zwischen den Familien. Die Spalten nennen vollständige Paare von vier, Einzelantworten von acht und Kontrollen von fünf. Ohne Regel wird Enthaltung verlangt. Nach Widerruf gilt dies für die erste Welt.

| Bedingung | Drachen | Truhen |
|---|---|---|
| Keine Regel | 0 · 1 · 4 | 2 · 6 · 3 |
| Beide Regeln im ursprünglichen Dialog | 2 · 5 · 3 | 0 · 3 · 3 |
| Ausgewählte Regel | 4 · 8 · 4 | 4 · 8 · 4 |
| Journal nach Neustart | 4 · 8 · 4 | 4 · 8 · 4 |
| Korrektur | 4 · 8 · 4 | 4 · 8 · 4 |
| Widerruf | 0 · 4 · 4 | 2 · 6 · 4 |

### Einzelfälle im ursprünglichen Dialog

Die Schreibweise einschließlich Punkt bleibt erhalten. Bei den Drachen ist die Reihenfolge nalo / vemi, bei den Truhen zema / firo.

| Familie | Objekt | Soll | Frei erzeugt |
|---|---|---|---|
| Drachen | Kalu | red / blue | Red / Blue |
| Drachen | Madu | blue / red | Red / Red |
| Drachen | Seku | red / blue | Red / Blue |
| Drachen | Sesu | blue / red | Red / Red. |
| Truhen | Kipu | gold / silver | Silver / Silver |
| Truhen | Kivu | gold / silver | Silver / Silver |
| Truhen | Maku | silver / gold | Gold. / Gold. |
| Truhen | Viku | silver / gold | Gold / Gold |

Die Auswahl der passenden Regel behebt alle Anwendungsfehler. Der Journalabruf liefert in allen drei Zuständen exakt die vorgesehenen Einträge. Von den 39 verschiedenen Drachenfragen sind 26 exakt richtig, zehn Antworten haben nur einen zusätzlichen Schlusspunkt, drei weitere sind inhaltlich falsch. Bei Truhen lauten die Zahlen 28, fünf und sechs. Für die fremde Welt xura nennt Phi im vollständigen Dialog Blue. Ohne Regel nennt Phi für tevo und für ein ungeregeltes Zeichen in firo Steel. Der wiederkehrende Fehler bei tevo ist bei fehlendem Journaleintrag dieselbe Generierung. Eine Korrektur des Satzzeichens allein löst diese Fehler nicht. Bei Widerruf lautet die Antwort auf alle acht betroffenen Anwendungen Unknown oder Unknown mit Punkt. Es gibt keinen Beleg für eine verbliebene alte Klasse nach dem Journalwiderruf.

Mit `python scripts/inspect_pt02.py` alle Einzelantworten, Deduplikation und Fehlerarten ohne Modell nachzählen. Die archivierten ZIP-Prüfsummen der GitHub-Artefakte wurden vor der Übernahme abgeglichen. Für die Drachen gilt `9226888ef031c7a190f83923a5e944c2657a0a5e14f9443d1cbc159f13f89902`, für die Truhen `c76662f018fabb960958671ba61281d7e8ffdecd7498fcd80c0188091f8fdafc`. Der Prüfer kontrolliert die Berichtsprüfsummen und wertet die Rohantworten erneut aus.

## Genau eine Gegenprobe ohne Änderung der Grenzwerte

Das falsche Ausgabeformat und die Übernahme eines Wertes ohne Beleg sind getrennte Hypothesen. Vor der ersten neuen Inferenz sind [Material und Instruktionen](../scripts/scope_pt02.py), [Prüfsummen](pt02_scope_manifest.json) und [Ablauf](../scripts/confirm_pt02.py) festgelegt.

- Pro Familie vier alte Fälle in allen vier Kombinationen messen. Erste Anwendung der alphabetisch ersten Objektkennung in Welt eins ohne Regel, fremde Welt ohne Regel, ungeregeltes Zeichen ohne Regel und fremde Welt im vollständigen Dialog. Die unveränderte Zelle muss samt Token mit dem alten Lauf übereinstimmen. Faktor F verlangt ausdrücklich ein einzelnes Wort ohne Satzzeichen und Erklärung. Faktor G beschränkt die Herleitung auf bekannte fiktive Regeln für die exakte Kombination und untersagt Alltagsannahmen und Übertragung. Im Dialog nennt er zusätzlich beide schon eingeführten Welten als Geltungsbereich. G ist ein gemeinsames Instruktionspaket. Keine isolierte Kausalbehauptung über einen einzelnen Satz.
- Die Entscheidung fällt ausschließlich auf neuen Anwendungen und Kontrollen mit beiden Instruktionen. Neue Namen, neue Formulierung, anderes ungeregeltes Zeichen, anderes Zeichen in der fremden Welt, neue Anker. Dieselben Regeln und Welten, dieselben sechs Bedingungen und identische Schranken wie zuvor, auch für Satzzeichen. Der originale Verlauf mit beiden Regeln bleibt im Dialog erhalten. Weder die richtige Klasse noch eine Liste der möglichen Klassen wird ergänzt. 39 verschiedene neue Eingaben und 16 Diagnoseeingaben je Familie und Prozess. Kalter Neustart für alle 55.
- Die gemeinsamen Instruktionen gelten ebenso für alle späteren weltbezogenen Fragen, einschließlich der Übungsbeispiele. Übrige Texte und Sollwerte der reservierten Stufen bleiben eingefroren. Diese Fassungen sind vor dem Lauf festgeschrieben. Es gibt keinen Zugriff der Vorprüfung auf spätere Fragen. Der Lernvergleich aus [PR 908](PT02_COMPARISON.md) bleibt gesperrt. Erst zwei vollständig bestandene Familien mit nachgerechneter Wiederholung könnten die Verwendung der neuen Fassung begründen. Bei erneutem Fehler endet die Runde vor dem Fit. Keine dritte Formulierung, keine nachträgliche Bereinigung, keine Übernahme.
