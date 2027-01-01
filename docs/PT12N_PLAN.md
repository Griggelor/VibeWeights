# PT12M5 und N · Auswahl und Wachstum durch wechselnde Wirte

2. Januar 2027 · Ausgang [PT12M3b](PT12L_RESULTS.md). Plan vor dem Abruf. Die Aufzeichnung läuft unabhängig vor der Auswertung. Zuerst M5 und die Auswahlgrenzen testen, dann den kumulativen Versuch auswerten.

## Fragen und Trennung

Acht verschiedene Entscheidungen über sechs Schalter. Der Wirt bekommt eine englische Regel und zwei gemeinsame Formatbeispiele. Pro Aufgabe 24 Eingaben aus einem festen Vorrat. A bedeutet nein, B ja. Erfasst wird die Differenz der Next-Token-Logits für B und A. Die drei Transformers-Läufe erfassen zusätzlich 32 projizierte Werte pro Eingabe aus Mitte und Ende als experimentelle Hilfe. Keine Gewichte veröffentlichen. Keine Benutzerdaten. Der Schüler sieht sechs Bits mit fester Reihenfolge und anonymen Aufgabenschlüssel. Er erhält weder den Fragetext noch die Formeln des externen Prüfers.

Trainingsfragen, acht unabhängige Kontrollfragen und 32 endgültige Prüfungen pro Aufgabe trennen, auch für komplementäre Eingaben. Prüfung über alle acht Aufgaben nach jedem Wechsel in neuem Prozess ohne Wirt, Kontrollwerte oder Ablage alter Antworten. Keine Anpassung an die Prüfantworten. Keine Gleichsetzung mit freier Sprachverarbeitung. Der Weltsichtkern und die aktive Population bleiben unverändert.

## PT12M5

Pro Aufgabe pro Wirt höchstens 24 Unterrichtsantworten. Private lineare Gewichte, nichtlineare Wechselwirkungen und kleine zusammengesetzte Regeln gegen feste Einzellösungen vergleichen. Unabhängige Kontrollbits für Auswahl kostenpflichtig mitführen. Bei gleicher Qualität den kleineren Kopf oder den bisherigen Stand bevorzugen. Direkte Nutzung der Kontrollbits als Lernmaterial in eigener Kontrollgruppe untersuchen. Ohne Wirtsantworten sowie mit verschobenen Antworten messen. Kontrolle gegen große konstante Mehrheiten einschließen. Aktivierungen nur als eigener Vergleich. Aus M3 kein ungeprüfter Import eines Originalblocks.

## PT12N

Vier gewünschte Wirtsfamilien, soweit tatsächlich verfügbar. Für die Zählung primär Qwen → Phi → Granite → Gemma, zusätzlich die umgekehrte Reihenfolge und alle verfügbaren Permutationen. Einspeisung in denselben fortgeführten Schüler ohne Löschung von Eltern. Gegen Behalten, Überschreiben, besten Einzelwirt und einfache Auswahl per Fachquote prüfen. Für jeden Wechsel neu richtige, verlorene und offene Fälle getrennt ausweisen. Wachstum in Zahl und Größe tatsächlich verwendeter eigener Gewichte sowie nachweisbarem Mehrwert auf den 256 Schlussfällen messen. Beiträge durch Entzug und Wiederherstellung kontrollieren. Auf Fortschritt nur schließen, wenn mehr richtige Fälle als beim besten Einzelwirt ohne eine Zunahme von Fehlern auftreten. Ein hoher Mittelwert allein rechtfertigt keine Freigabe. Die Größe des Repertoires ist kein Beleg für dessen Güte.

## Nachbau

[Aufzeichnung](evidence/pt12/growth/capture.py), [Fragen](evidence/pt12/growth/questions.py), [Prüfer](evidence/pt12/growth/examiner.py), [Workflow](../.github/workflows/pt12-hosts.yml). Jeder vollständige Lauf bindet Revisionen und Gewichtsprüfsummen. Echte Modellläufe nur bei Änderung der Aufzeichnungs-Workflowdatei oder manueller Auslösung. Sonst die archivierten Werte verwenden.
