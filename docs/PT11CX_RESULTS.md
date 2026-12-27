# PT11CX · Schutz vor unbeabsichtigten Änderungen

**Der geschützte Eingriff behebt beide beobachteten Nebenwirkungen.** Elf geänderte FP32-Werte reichen für vier Korrekturen bei acht überprüften Bedeutungen aus. Alle 32 Anker und 80 weiteren zuvor beobachteten Wortentscheidungen bleiben erhalten. Die Antworten stimmen auf den 120 untersuchten Wort-Thema-Paaren mit einer einfachen Ausnahmetabelle überein.

[Vorab festgelegte Reparatur](PT11CX_PLAN.md) · [Implementierung](../src/vibeweights/revise11cw.py) · [Messprogramm](../scripts/protect11cx.py) · [Protokoll](evidence/pt11/protect11cx/repair.json) · [Erfolgreicher Neustart](https://github.com/Griggelor/VibeWeights/actions/runs/52105955747) · [Anleitung](COURSE11CN.md)

## Kleinerer Importweg

Der neue Schalter `--heads-only` brauchte die Basisdatei von 2.584.136.912 Bytes und das Vokabular von 4.827.458 Bytes. Beide stammen aus demselben [festgeschriebenen R2-Export](PT11CR_RESULTS.md). Die abgelösten 2.676.326 Bytes sind identisch zum großen Lauf. Prüfsumme, projizierte Werte, 88 Wortentscheidungen und CV-Auswertung stimmen mit [CT](evidence/pt11/lexical11ct/transfer.json) überein. Nach diesem Import arbeitet der Empfänger allein.

## Warum der erste Schutzlauf abbrach

[CW](PT11CW_RESULTS.md) hatte bei der Überarbeitung anhand der neuen Liste eine ungefragte Änderung in CW und keine in den 24 früheren CS-Kontrollen ermittelt. Es fehlte die Gegenprüfung mit der dritten Liste CV. Im [ersten CX-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52105736198) prüfte die Messung stattdessen eine einzige unbeabsichtigte Änderung über **alle** Listen. Das schlug trotz exakt reproduzierter ungeschützter Datei fehl. Der Zählfehler im Versuch verdeckte einen weiteren echten Schaden.

Die [neue Kontrolle](../tests/test_protect11cx.py) verlangt weiterhin genau eine Änderung in CW und keine in CS. Sie erfasst CV separat. Die geschützte Variante muss alle 120 Erwartungen zugleich erfüllen. Die Überlappung betrifft hier zwei themeneigene Spalten im kompakten Vokabular.

| Geprüftes Wort | Mitbetroffenes Wort | Thema | Gemeinsame geänderte Zeile | Vorher → ungeschützt → geschützt |
|---|---|---|---:|---|
| oversized | undersized aus CV | Größe | 1028 | −1 → +1 → −1 |
| sprinting | slothful aus CW | Geschwindigkeit | 44 | −1 → +1 → −1 |

## Wie die Korrektur funktioniert

Der alte Empfänger liefert für die ungefragten Beispiele nur seine früheren Scores. Sie kommen als weitere Gleichungen in die Berechnung der kleinstmöglichen Änderung. Niemand trägt für diese 80 Beispiele die richtigen Antworten ein. Diese Trennung verhindert, dass die Überarbeitung unbemerkt mit Prüfetiketten trainiert. Sie schützt auch Irrtümer und Enthaltungen. Nach Speicherung in FP32 werden Zahlenwerte und Entscheidungen geprüft. Unlösbare Aufträge verwerfen den gesamten Vorschlag. Das Original bleibt zur Rücknahme erhalten.

Der größte absolute Unterschied bei den 80 geschützten Scores betrug 3,73 × 10⁻⁹. Die erste Variante änderte acht Werte, die geschützte elf. Die Prüfsumme des geschützten Pakets ist `b905599189240cb36150d145cdbbc8416548b6d1c644df595ef54e3b1d9ddf1f`. Ein neuer Prozess reproduzierte die 120 Entscheidungen je Zustand für das Original und den geänderten Stand.

| CW nach acht simulierten Auskünften | Worttreffer | Zwingende Rückwärtsschlüsse richtig | Unbegründete Rückwärtsantworten |
|---|---:|---:|---:|
| Original vor Auskunft | 24/32 | 386/768 | 286/2.304 |
| Ungeprüfte Nebenwirkungen | 27/32 | 606/768 | 306/2.304 |
| Mit Erhaltung der beobachteten Scores | 28/32 | 630/768 | 234/2.304 |
| Genaue Ausnahmetabelle | 28/32 | 630/768 | 234/2.304 |

Die Reparatur ist ein nachträglicher Test derselben Fälle. Für unbekannte Wörter, andere Themenzuordnungen und Sätze fehlen Erhaltungsgarantien. 234 unbegründete Aussagen sind weiterhin zu viele und liegen über dem Zufallsvergleich von 223,875. Der Empfänger verwendet keine selbst erzeugten Behauptungen als bestätigte Auskünfte. Ein dauerhaft aktiver Logikkern oder ein Vorteil gegenüber einer Tabelle ist hieraus nicht ableitbar.
