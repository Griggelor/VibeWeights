# PT11FH · Gegensätzliche Sprachbeispiele

[Vorabplan](PT11FH_PLAN.md) · [Fragewahl und Belegprüfung](../src/vibeweights/context11fh.py) · [Messung](../scripts/context11fh.py) · [Tests](../tests/test_context11fh.py) · [Vorläufer FB](PT11FB_RESULTS.md) · [Messdaten](evidence/pt11/allocation11ff/context11fh.json)

**Die gezielte Neukombination verfehlt das vorab festgelegte Ziel.** Bei 192 Fragen zu bislang ungemeldeten Paaren gewinnt der Mischarm dort 131 richtige Rollen und verliert bei bereits gemeldeten Paaren 147. Er gewinnt drei der acht gepaarten Starts. Erforderlich waren mindestens sechs und ein Gesamtvorsprung. Bei dreifach gewichteten ungemeldeten Paaren kehrt sich der Vergleich mit der reinen Beobachtungswahl um. Zufall bleibt in dieser Verteilung besser als die Mischwahl. Keine Aktivierung.

## Was wurde gelernt?

Die KI-Versuchsleitung erzeugt für jede Handlung sowohl stabile als auch gegenläufige Freigaben. Zum Beispiel darf „probe verlegt“ in der Ofenwelt eine Rolle auslösen und in der Tonwelt eine Enthaltung verlangen. Im kleinen Gegenversuch wurde auch die umgekehrte Zuordnung geprüft. Die Sprachwelt, die zwei Antwortmöglichkeiten, die Grammatik und die künstlichen Lehrfehler sind vorgegeben.

Der Lernende findet mit FB in zurückgestellten Meldungen zwölf verschiedene Paare. Durch Kreuzen der Wörter entstehen 13 weitere offene Fragen. Eine Frage stellt die aus EW bekannte Sperre dem neuen Vorgang gegenüber. Je Kontext antworten zwei Lehrer. Bei Übereinstimmung unabhängiger Quellen speichert der Versuch das Urteil für genau diese Beziehung und Welt. Der FB-Leser darf die vorhandene Rolle auch bei umgestellter Wortfolge verwenden. Eine neue Rolle entsteht dadurch nicht. Der Lerner sieht weder Prüfungen noch spätere Häufigkeiten. Eine freie Wahl mit derselben Gewichtung wählte in dieser Stichprobe kein einziges ungemeldetes Paar.

## Unabhängige Quellen

Acht Zweige mal acht Starts je Zeile, 384 ausgewählte Paare, 1.536 Lehrantworten. Von 3.200 Prüfungen mit umgestellter Wortfolge verlangen 1.600 eine Rolle und 1.600 die Enthaltung. Alle vier Verfahren enthalten sich in allen 1.600 geforderten Fällen korrekt. Die Spanne beschreibt Treffer je Start über alle Zweige. Die Teilmengen „gemeldet“ und „ungemeldet“ beziehen sich auf die Meldungen vor dem Unterricht.

| Wahl | Neu kombiniert | Treffer gemeldet | Treffer ungemeldet | Gesamt | Verloren | Spanne | Widersprüche | Belegbytes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Nur gemeldet | 0 | 303 | 0 | 303 | 1.297 | 32–46 | 150 | 69.048 |
| Drei plus drei | 192 | 156 | 131 | 287 | 1.313 | 30–39 | 163 | 68.803 |
| Frei | 0 | 303 | 0 | 303 | 1.297 | 32–46 | 150 | 69.048 |
| Zufall | 193 | 168 | 148 | 316 | 1.284 | 30–47 | 137 | 68.531 |

Die gemeldeten Paare erlaubten insgesamt 787 Rollen, die ungemeldeten 813. Unter den sechs jeweils ausgewählten Paaren waren im Mischarm 360 Rollen möglich, bei der reinen Beobachtungswahl 381. Durch Widersprüche gingen davon 73 bzw. 78 verloren. Die simulierten Wahrheiten werden innerhalb jeder Handlung zufällig verteilt. Die Nachfrage enthält keinen systematischen Hinweis auf die Erlaubnis. Die Unterschiede belegen keine allgemeine Überlegenheit des Zufalls.

| Wahl | Gemeldete dreifach, von 3.174 | Ungemeldete dreifach, von 3.226 | Wechsel, von 832 | Stabil, von 768 | EW2 richtig / falsch |
|---|---:|---:|---:|---:|---:|
| Nur gemeldet oder frei | 909 | 303 | 155 | 148 | 161 / 21 |
| Drei plus drei | 599 | 549 | 150 | 137 | 156 / 20 |
| Zufall | 652 | 612 | 151 | 165 | 176 / 14 |

Die Gewichtungen verwenden dieselben Entscheidungen. EW2 wertet aus den vier erhobenen Antworten jeweils die erste Quelle der ersten und die zweite Quelle der zweiten Welt aus. Diese Diagnose nutzt damit nur die Hälfte der bezahlten Antworten. Ein falsches Ja des ersten Lehrers kann bei einem tatsächlichen Wechsel zum richtigen Ja im zweiten Kontext passen. Die getrennte Prüfung profitiert hier vom fehlerfreien zweiten Lehrer je Welt. Die Zahlen isolieren keinen reinen Architekturvorteil.

## Abhängigkeit, Wortformen und Erhalt

- Bei gemeldetem gemeinsamen Vorfahren bleiben alle 1.600 möglichen Rollen je Arm offen. Zwei verschiedene Namen allein hätten auf denselben kopierten Antworten 294 richtige und 76 falsche Rollen im Mischarm ergeben, 314 und 64 bei nur gemeldeten Paaren oder freier Wahl sowie 316 und 67 bei Zufall. Die Wahl selbst berücksichtigt die gemeldete Abhängigkeit. Die Namensprüfung ist eine nachgeschaltete Gegenprobe. Unbekannte Vorfahren kann das Verfahren nicht erkennen.
- Kanonische Reihenfolge und umgestellte Folge ergeben gleich viele Treffer. Bei ungefragten Beziehungen gelingt keine Rolle. Alle Treffer in neuer Wortstellung laufen über den FB-Pfad `reordered`. Nach Entzug aller FH-Belege bleiben sämtliche 3.200 Fragen offen.
- Ein fremder Gegenstand oder eine fremde Handlung allein führt je Arm und Gruppe zu 64 verlorenen Rollen und 64 richtigen Enthaltungen. Bei zwei fremden Wörtern lässt EW2 die bestehende Rolle durch. Das ergibt je Arm 64 richtige und 64 falsche Zusagen. Das sind wiederholte synthetische Kontraste, keine unabhängigen menschlichen Aufgaben. Eine neue menschliche Gruppe stand nicht zur Verfügung.
- Alle 1.984 alten EW-Entscheidungen je Arm bleiben einschließlich Grund, Welt und Kopf erhalten. Dazu gehören 576 richtige Rollen, 1.088 richtige Enthaltungen, 192 verlorene und 128 bereits falsche Rollen. Der Neustart prüft Belege und Herkunft nach dem Unterricht. Eine angefangene Fragenfolge wird nicht gespeichert. Aktive Population und Weltbildkern bleiben unverändert.

## Nachbau

Ausgang ac5375ba, [Vorabplan d3d8f7fb](https://github.com/Griggelor/VibeWeights/commit/d3d8f7fb), Linux x86_64, Python 3.12.16. Der erste FB-Import scheiterte während des Aufbaus des Teilbestands an fehlenden Modulen. Nach dem Nachladen bestanden sieben Referenztests. Ein einzelnes gegensätzliches Paar und anschließend Start 287 mit zwei Zweigen einschließlich Neustart liefen vor der Hauptmessung.

```sh
export PYTHONPATH=src:scripts:tests
python -B -W error -m unittest test_context11fh test_inquiry11fb test_contrast11ew2 test_binding11ew test_retention11eq3
PYTHONHASHSEED=3 python -B -W error scripts/context11fh.py > fh.json
sha256sum fh.json
PYTHONHASHSEED=109 python -B -W error scripts/context11fh.py | sha256sum
```

35 Tests einschließlich sechs neuer in 4,265 Sekunden bestanden, keine Auslassungen, Warnungen oder Abbrüche im Testlauf. Die beiden Vollmessungen dauerten 21,526 und 25,646 Sekunden einschließlich isolierter Wiedergabe ohne Lehrer, Auswahlzustand und Sollwerte. Beide JSON-Ausgaben einschließlich Zeilenumbruch ergaben SHA-256 `667e1ff27d39f06c28a73f8f5819f6f3064e67ffafb32a1441c4671311c0165a`. Eine getrennte lokale Nachzählung aus den gewählten Fragen, erlaubten Rollen und simulierten Fehlern bestätigte Treffer, Namensfehler, Widersprüche und Neukombinationen aller acht Arme.

Nächster entscheidender Nachweis ist eine getrennt menschlich verfasste Gruppe mit fremden Wortpaaren. Vor einer automatischen Zurückstellung dort auch die Kosten fälschlich unterdrückter richtiger Antworten messen.
