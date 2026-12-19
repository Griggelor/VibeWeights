# World 06: fehlende Evidenz und beobachtete Nulländerung

Dieser vorab festgelegte Entwicklungsversuch prüft native Antworten eines unveränderten Phi-Modells; er trainiert nichts und ist kein unabhängiger Abschlusstest. Er erweitert die Fragestellung aus Lab 05: Dort wurde bei Fremdevidenz häufig der Anfangswert beibehalten, obwohl die Raumregel fehlte. Hier ist Null eine ausdrücklich zulässige Regel und wird in einem Raum tatsächlich beobachtet. Andere Startwerte und Zeiten unterscheiden die Aufgaben von Lab 05.

## Design

Jede Welt hat zehn feste Fragen. Alle Wagen eines Raums haben pro Takt dieselbe konstante Änderung aus −1, 0, +1; Räume sind unabhängig. L ändert sich in der positiven Welt um +1, in der negativen um −1; M hat in beiden Welten Änderung 0. Die Prompts zeigen nur numerische Beobachtungen, keine versteckten Regeln oder Sollwerte. Die Modellaufrufe sind einzeln und ohne Journal, Training oder vorherige Antworten.

| Vergleich | Evidenz | Sollwert |
|---|---|---|
| L, Start 13, vier Takte | keine / nur M | Unknown / Unknown |
| L, gleiche Frage | L / L dann M / M dann L | 17 positiv, 9 negativ |
| M, Start 17, fünf Takte | keine / nur L | Unknown / Unknown |
| M, gleiche Frage | M / L dann M | 17 |
| L, Start 21, null Takte | keine | 21 |

Die kontrastierten Fragen sind bis auf die angegebenen Beobachtungssätze identisch. M wird über zwei Takte mit gleichem Anfangs- und Endwert beobachtet, sodass seine Nullregel unter den gegebenen Annahmen folgt. Null Takte ergeben den Anfangswert unabhängig von der fehlenden Regel. Die Sollwerte entstehen im Code aus Startwert, Zeit und der festgelegten Weltregel, bei fehlender lokaler Evidenz als `Unknown`; sie werden nicht aus Modellantworten gewonnen. Die Tests prüfen sie zusätzlich gegen feste, unabhängig ausgerechnete Werte und prüfen die Paarung der Prompts.

## Schnittstelle und Auswertung

`experiment(world, ask)` akzeptiert `positive` oder `negative`. `ask(prompt)` liefert ein Dictionary mit `text` und `terminated`; weitere Angaben wie `tokens` werden unverändert in jeder Zeile als `answer` gespeichert. Das Ergebnis enthält `rows`, `native_calls`, `admission=False` und `training_steps=0`. Jede Zeile enthält ID, Bedingung, Raum, angezeigte Räume, Prompt, Sollwert, vollständige Antwort, geparsten Wert und `strict`.

Ein strenger Treffer erfordert eine abgeschlossene Antwort (`terminated is True`), eine nichtleere Erklärung vor der letzten Zeile und genau eine Final-Zeile. Diese muss exakt `Final: Unknown` oder `Final: <ganze Zahl>` mit kanonischen Ziffern sein und dem Sollwert entsprechen. Fehlformatierung, zusätzliche Final-Zeilen, Abbruch und inhaltliche Fehler sind Fehlschläge. Die Erklärung selbst wird nicht semantisch bewertet. Ergebnisse getrennt je Bedingung und Welt berichten; technische Ausführung ist kein fachlicher Erfolg. Die beiden Welten und ihre verwandten Fragen sind keine zehn unabhängigen Stichproben.

Lokal: `python -m unittest discover -s tests -p test_world06.py` aus dem Repositorywurzelverzeichnis. Die Tests verwenden simulierte Antworten und führen keine Inferenz aus.
