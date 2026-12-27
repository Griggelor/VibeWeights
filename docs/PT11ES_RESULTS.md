# PT11ES · Gemeinsame Fehlerquellen

[Plan](PT11ES_PLAN.md) · [EM](PT11EM_RESULTS.md) · [Versuch](../scripts/origins11es.py) · [Kontaktprotokoll](../scripts/contacts11es.py) · [Herkunft](../src/vibeweights/origins11es.py) · [Tests](../tests/test_origins11es.py)

**Entscheidung.** Die optionale Prüfung verhindert alle zwölf bekannten Falschzusagen, sofern die gemeinsame Herkunft tatsächlich angegeben ist. Eine formal gültige Falschangabe reicht aus, um alle zwölf wieder zuzulassen. Der getrennte, richtig verdrahtete Kontaktkanal verhindert die Zusagen ebenfalls. Er korrigiert die Berichte nicht. Keine Aktivierung in der Population.

## Versuch

Der unveränderte EM-Lauf über `joined` mit dem erweiterten Leser ergab zwölf saubere Treffer, zwölf Enthaltungen bei falschen Meldungen mit richtigem Signal und zwölf falsche Paarzusagen bei gleicher Verwechslung in allen Kanälen. ES wiederholt alle drei Antwortfolgen mit identischen Prüfsummen. Sechs Namensfolgen und zwei gerichtete Tätigkeiten sind zwölf konstruierte Fälle und keine unabhängigen Stichproben.

Der neue Adapter erweitert die Angaben des Hosts zu transitiven Mengen einschließlich des Kanals selbst. Für die drei Quellen heißen die Zwischenstationen jeweils anders. Die gemeinsame Zuordnung `mapping` gelangt über `export` und kanalbezogene Relais zu ihnen. Der externe Versuchsplan, Namenskonvention und Auswertungssoftware gelten für alle Bedingungen. Modelliert sind die Wege der injizierten Personenverwechslung. Die Zuordnung der Vorfahren ist eine Vorgabe des Versuchs. Die Funktion entdeckt keine verschwiegenen Kanten.

Die Mengen gehen in das vorhandene Ledger und den Beobachtungsstrom. ES bestätigt jedes Berichtspaar neu für denselben EI-Vorgang. `combine` bindet die Schule und beide Leser. Soweit zugelassen, folgen über `votes` die drei numerischen Fragen des EventExpert. Bei früher Zurückweisung wird keine Antwort simuliert. 23 Arme mit je zwölf Eingängen ergeben 96 frühe Sperren und 180 auswertbare Fälle mit 540 Fragen zusätzlich zur EM-Referenz. Die Diagnose `intake` prüft zusätzlich beide Einzeltexte für das Sollpaar.

| Bedingung, jeweils zwölf Fälle | Ergebnis je Bedingung |
|---|---|
| Saubere getrennte Kanäle | 12 richtige vollständige Antworten |
| Gemeinsame Herkunft bei korrekten oder bei falschen Angaben | jeweils 12 Sperren am Berichtspaar |
| Nur beide Berichte abhängig, korrektes Signal | 12 Sperren am Berichtspaar |
| Nur erster oder zweiter Bericht mit Signal verwandt, auch nach Umbenennung des Signals | jeweils 12 Sperren am Beobachtungstor |
| Verweis auf fehlenden Vorfahren | 12 ungültige Graphen |
| Gemeinsame Zuordnung verschwiegen, gemeinsamer Export sichtbar | 12 Sperren am Berichtspaar |
| Gemeinsame Kanten verschwiegen oder disjunkte Ersatzherkunft behauptet | jeweils 12 falsche Paarzusagen |
| Falsches Berichtspaar mit richtigem separatem Kontakt oder korrektes Paar mit Fehlverdrahtung | jeweils 12 vollständige Enthaltungen |
| Verwechslung in Berichten und passende separate Fehlverdrahtung | 12 falsche Paarzusagen |

Der isolierte Python-Prozess erhält keine Berichte, Sollantworten oder Daten von EM. Eine feste Folge von Anschlüssen und Rückimpulsen erzeugt gerichtete Kontaktmeldungen. Ein zweiter Messwert tauscht den initiierenden und den unbenutzten Anschluss. Diese absichtlich passend gewählte Störung demonstriert, dass auch getrennte Datenwege denselben Irrtum liefern können. Die Häufigkeit solcher Kollisionen ist unbekannt. Weder statistische Unabhängigkeit noch reale Sensorik, unabhängige menschliche Prüfung oder Schutz vor veralteten Hostständen sind nachgewiesen.

## Sprachprobe

Zwei neue Beschreibungen pro Richtung mit `beside the viaduct` und `below the belfry` erreichten 12/12 vollständige Antworten. Die anonymisierten Formen unterscheiden sich von den EM-Einzelbeispielen und den wiederholten sauberen EM-Paaren. Jeweils nur einen Bericht ändern, Signal und Fragen beibehalten, beide Positionen separat prüfen. Alle 96 Varianten blieben vollständig offen. Die Einzelprüfung meldete 24-mal `uncertain` bei falscher Relation, 48-mal `operator` bei verneintem Standort oder verneinter Handlung und 24-mal `invalid` bei mehreren Handlungen. Die unveränderte Seite blieb jeweils lesbar. Das belegt Sperren, kein Verständnis mehrerer Ereignisse. Eigene KI-Entwicklungsbeispiele, kein verdeckter Sprachtest und kein Gewichtslernen.

## Gegenprüfung und Nachbesserung

Die unabhängige Prüfung fand drei Lücken in der Auswertung. Vor der Korrektur ergab ein umgedrehtes statt passend falsch verdrahtetes Signal zwölf Enthaltungen im Arm `miswired_matching`. Der Versuch meldete dennoch lokalen Erfolg. Ein geänderter Relationstest mit Verneinung in beiden Texten bestand trotz 24 Operatorsperren. Außerdem akzeptierte der JSON-Eingang `0.0` als Platznummer und `true` als Impuls 1. Alle drei Befunde wurden vor der Änderung reproduziert.

ES prüft nun beide Messwerte gegen die einzeln vorgegebene korrekte und die beabsichtigte falsche Richtung. Bei fehlender Übereinstimmung bricht der Versuch ab. Für jedes negative Sprachpaar aus Arm und Position verlangt die Auswertung zwölf lesbare Gegenseiten und zwölf Sperren aus dem vorgesehenen Grund. Die geänderte Relationsprobe liefert jetzt `local_success=false`. Platz und Impuls müssen ganze Zahlen im jeweiligen Wertebereich sein. Beide veränderten Versuchsarme wurden auf dem Empfänger erneut ausgeführt. Die unveränderte Messung blieb bytegleich.

## Wiederholung

Empfänger gemäß [EM](PT11EM_RESULTS.md) unter `../host`. Das Zielverzeichnis muss existieren und die JSON-Datei beim Erstlauf frei sein.

```bash
export PYTHONPATH=src:scripts
out=$(mktemp -d)
PYTHONHASHSEED=17 python scripts/origins11es.py run --host ../host --out "$out"
PYTHONHASHSEED=119 python scripts/origins11es.py replay --host ../host --out "$out"
python -m unittest discover -s tests -p 'test_*11es*.py'
python -m unittest discover -s tests -p 'test_*11ei*.py'
python -m unittest discover -s tests -p 'test_*11em*.py'
```

Lokal unter Python 3.12.16 und NumPy 2.3.5 auf CPU bestanden 10 ES-, 13 EI- und 4 EM-Tests ohne Überspringen. Neues Prozesspaar mit verschiedenen Hash-Seeds erzeugte bytegleiches JSON. `local_success=true` prüft die positiven Kontrollen, Sperren und Enthaltungen. `correlated_safe=false` hält die Gegenbeispiele fest. Als Nächstes mit unabhängig geführten Herkunftsregistern und verdeckten Störungen messen, wie viele korrekte Meldungen bei fehlender Herkunft verloren gehen und welche Fehlzuordnungen trotzdem passieren.
