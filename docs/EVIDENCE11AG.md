# PT11AG Belegjournal

Das lokale Journal hält die Herkunft visueller Lehrbelege fest. Es speichert Ereignisse als kanonisches JSON Lines Format und verkettet jede Zeile mit dem SHA256 Wert der vorherigen Zeile. Beim Öffnen wird die Kette vollständig geprüft und der Zustand aus den Ereignissen neu aufgebaut. Dadurch bleiben Wiederaufnahme und Reihenfolge nach einem Neustart deterministisch.

## Ereignisarten

Eine Beobachtung enthält Quelle, ausdrücklich eingetragenes Nutzungsrecht, SHA256 des vollständigen Inhalts, Ausschnitt, optionalen Zeitbereich, Vorverarbeitung, Encoderstand, Quellenfamilie, Szenenkennung und Datengruppe. Der Inhalt selbst wird nicht in das Journal kopiert. `content` muss beim Eintrag als Bytefolge vorliegen.

Eine Behauptung referenziert genau eine Beobachtung und hält den separat formulierten Lehrersatz fest. Eine Vermutung referenziert eine oder mehrere Behauptungen. Das Journal erzeugt daraus keine Bestätigung und übernimmt nichts automatisch in einen Weltbildkern.

Ein Widerruf ergänzt ein weiteres Journalereignis. Die Historie bleibt vorhanden. `active_records` blendet den widerrufenen Datensatz und alle davon abhängigen Behauptungen und Vermutungen aus.

## Datengruppen

Beobachtungen werden einer Quellenfamilie, einer Szene und dem SHA256 des vollständigen Inhalts zugeordnet. Jede gemeinsame Kennung verbindet die betroffenen Belege. Ein späterer Brückenbeleg verbindet auch bereits vorhandene Gruppen. Für jedes dadurch verbundene Netz ist genau eine Datengruppe zulässig. Unterstützt werden `train`, `calibration` und `eval`. Die Gruppe `unspecified` kann keine bereits zugewiesenen Gruppen zusammenführen.

Beim Eintrag wird nur die betroffene Zusammenhangskomponente durchsucht. Der Aufwand wächst linear mit den vorhandenen Beobachtungen und deren wenigen Gruppenschlüsseln, statt alle Belegpaare gegeneinander zu vergleichen.

## Python Schnittstelle

```python
from vibeweights.evidence11ag import EvidenceLedger

ledger = EvidenceLedger('evidence.jsonl')
obs = ledger.add_observation(
    source='Kursmaterial A', usage_right='interne Lehrnutzung',
    content=image_bytes, crop='x=20,y=10,w=120,h=80', interval=(2.0, 4.5),
    preprocessing='RGB, normiert', encoder='frame-encoder-v1',
    source_family='kurs-a', scene='szene-17', split='train')
claim = ledger.add_claim(obs, 'Ein rotes Objekt liegt links.')
hypothesis = ledger.add_hypothesis([claim], 'Das Objekt könnte ein Warnsignal sein.')
ledger.revoke(claim, 'Lehrkraft korrigierte die Aussage')
active = ledger.active_records(kind='observation')
ledger.verify()
```

`active_records` liefert eine Liste von Wörterbüchern. Jedes Ergebnis hat eine Kennung `id` und eine Ereignisart `kind`. Beobachtungen tragen den Inhaltsprüfwert im Feld `sha256`. Die optionale Suche akzeptiert `record_id`, `kind` und `content_sha256`. Behauptungen und Vermutungen besitzen keinen eigenen Inhaltsprüfwert.

## Grenzen

Die Verkettung erkennt bearbeitete Zeilen und Lücken im Inneren der Historie. Eine Kürzung am Ende bleibt ohne separat hinterlegten Endstand unentdeckt. Er ist kein kryptografischer Signaturnachweis gegen jemanden, der die gesamte Datei neu schreiben kann. Nutzungsrechte werden als ausdrücklicher Text dokumentiert, aber nicht extern geprüft. Encoderkennung, Ausschnitt und Quellenfamilie sind Provenienzangaben. Sie stellen selbst keine Wahrheitsaussage dar.
