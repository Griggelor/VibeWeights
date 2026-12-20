# PT06T · Neu gelernte Fragen im sozialen Unterricht

[Vorabplan](PT06T_PLAN.md) · [Dialog zum Nachvollziehen](PT06T_DIALOG.md) · [Folgeversuch](PT07_RESULTS.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Acht zunächst unbekannte Formulierungen führten nach Bestätigung auf 16 neuen Adressen zu 32 richtigen Antworten.** Alle 16 ursprünglichen Fragen blieben richtig. Je Kategorie gelangen 8 von 8 Varianten. Dieselben Ergebnisse ergaben sich bei vertauschten Faktenpartnern und bei direktem Unterricht mit gleich vielen Belegen. Bei dieser begrenzten Aufgabe wurde die PT06T-Schwelle erreicht.

## Was tatsächlich neu war

Der [Lernpfad](../src/vibeweights/transfer06t.py) und die [Auswertung](../scripts/trial_transfer06t.py) wurden vor Öffnung des ersten Kurses [festgeschrieben](https://github.com/Griggelor/VibeWeights/commit/d5198274f34b0ef16e6004ea58c5f708e2e4dfe4). Der erste unabhängig verfasste Kurs enthielt einen methodischen Fehler. Alle acht zusätzlichen Formen waren dem trainierten Sensor unbekannt, aber durch die eingebaute deutsche Grundgrammatik schon lesbar. Das Bestehen dieses Kurses zeigt nur die neue Anbindung an die laufende Sitzung.

Darum vor Sichtung des zweiten Kurses eine [zusätzliche Eingangskontrolle](https://github.com/Griggelor/VibeWeights/commit/a20deadc7f321275fc49151d66c96346b7411687) festgelegt. Eine leere Lerngrammatik mit allen eingebauten Regeln musste auf jeder der 112 ausgefüllten Varianten des zweiten Kurses ausdrücklich „unbekannt“ liefern. Die 112 Eingaben umfassen auch Demonstrationen und Kontrollen. Die eigentliche Abnahme umfasst ausschließlich 32 Varianten an den 16 Prüfungsadressen. Der Lernalgorithmus und die Abnahmekriterien blieben unverändert.

| Kurs | Bekannt durch feste Grammatik | Neue Varianten richtig | Basis richtig | Nachweis |
|---|---:|---:|---:|---|
| [Erster Kurs](evidence/pt06t/course.json) | 8/8 Formen | 32/32 | 16/16 | [Anbindung](evidence/pt06t/transfer.json) |
| [Zweiter Kurs](evidence/pt06t/novel.json) | 0/8 Formen | 32/32 | 16/16 | [Spracherwerb und Anbindung](evidence/pt06t/novel_scores.json) |

Die Zahlen gelten jeweils pro Unterrichtsweg und pro Partnerbelegung. Wiederholungen, Spiegelungen und die Bewertungen vor und nach Widerruf sind abhängige Beobachtungen. Die Kurse wurden durch getrennte Agenten derselben Modellfamilie erstellt. Die Aufgabenschablone war bekannt. Beide Bestände sind nun offen und für Regressionen nutzbar.

## Ein Beispiel aus dem zweiten Kurs

Die Fragen „An welchem Zeichen erkennt man Paket Abelo im Bestand von Aduno?“ und „In Aduno liegt Paket Abelo: Was ist sein Zeichen?“ bezeichnen dieselbe Art von Beziehung. Die Rollen stehen in entgegengesetzter Reihenfolge. Tatsächlich verwendet der Unterricht für die zweite Form zunächst andere Namen als für die erste.

Die Lehrperson zeigt eine bekannte Antwort zu einer neuen Frage. Die Verknüpfung von Welt, Name und Beziehungsart ergibt sich aus den bestätigten Übungsfakten. Bei abweichenden Satzformen bittet der Lerner für jede Form um einen separaten zusätzlichen Beleg mit anderen Namen. Ist eine Beobachtung schon für sich mehrdeutig, verlangt dieser begrenzte Dialog eine neue eindeutige Beobachtung. Die Bestätigung schreibt beide Formen in einer Transaktion als getrennt widerrufbare Ereignisse. Eine abgebrochene Bestätigung hinterlässt keine gelernte Form.

Die beiden Leser behalten ihre getrennten Grammatiken. Für jede neu gelernte Frage wird eine passende ursprüngliche Form ermittelt. Es muss genau einen bekannten Anker geben. Die Rückübersetzung muss mit der Adresse, dem aktiven Leser und der ursprünglichen Sensorposition übereinstimmen. Das System vergleicht auch konkurrierende Lesarten. Die gespeicherten Belege enthalten Original und Projektion. Neue Wörter verschieben keine alte Position. Eine bestätigte Ausnahme gilt für die Adresse aus Welt, Beziehung und Name. Die Gewichte der einladenden Köpfe ändern sich ausschließlich bei bestätigten Partnerwechseln.

## Messergebnis und Kosten

| Weg pro Belegung | Beobachtungen | Zusätzliche gezielte Nachfragen | Bestätigungen | Varianten | Alte Fragen |
|---|---:|---:|---:|---:|---:|
| A1/A2 und B1/B2 getrennt | 16 | 0 | 8 | 32/32 | 16/16 |
| A1/B1, danach A2/B2 auf Nachfrage | 16 | 8 | 4 | 32/32 | 16/16 |

Die acht Nachfragen sind Anforderungen der zweiten Demonstration je abweichender Form. Sie sind in den 16 Beobachtungen enthalten. Der direkte Weg fordert ebenfalls jeweils ein zweites Beispiel derselben Form an. Einschließlich der Bestätigungen sind 24 bzw. 20 Eingaben nötig. Für eine höhere Trefferquote durch Nachfragen gibt es hier keinen Beleg.

- Acht lokale Korrekturen waren über je drei Formulierungen vor und nach der Umstellung in 24/24 Fällen erreichbar. Die 16 Kontrollen zu Negation und umgekehrter Wortfolge blieben inaktiv. Keine automatische Antwortfreigabe.
- Zwei Partnerwechsel gelangen nach je 72 Textaufrufen. Zwei unbegründete Umstellungen stoppten nach je sechs. Insgesamt 156 Textaufrufe und 208 Bewertungen für die vier Entscheidungen. Der primäre Prüfdurchgang brauchte 288 weitere Textaufrufe. Beide Unterrichtswege beanspruchten dieselbe soziale Prüfung.
- Nur vier Einladungskomponenten änderten sich. Je Wechsel sank beim bisherigen Partner der Wert von etwa 0,36 auf −0,1296. Beim neuen stieg er von 0 auf 0,36. Eigenaktivierung und Empfang blieben unverändert. Adaptive Fortsetzung war bei diesem festen Austausch deaktiviert. Es gab keine Mutation und keinen Nachweis eines Vorteils gegenüber einer hinreichend ausgestatteten Einzelinstanz.
- Nach dem Widerruf einer Form blieben ihre vier Fragen gesperrt. Die anderen 28 Varianten und 16 ursprünglichen Fragen blieben richtig. Nach separatem Widerruf einer Ausnahme und einer Partnerentscheidung entsprach die verbliebene Wirkung weiterhin dem Soll. Die spätere Einladung blieb erhalten. Abgebrochene Transaktionen, widersprüchliche Beispiele, fehlende Kontrollen, veraltete Vorschläge und Wechsel des zugrunde liegenden Wissens decken die [Tests](../tests/test_transfer06t.py) ab.

Der Versuch lernt bestätigte Satzschablonen mit zwei expliziten Namen. Die Faktenpartner kennen die Werte der Prüfungsadressen bereits. Die Projektion übernimmt keine freien Bedeutungen außerhalb der vorhandenen Beziehungen. Ausbleibende Antworten, falsche semantische Aktivierung und falsche soziale Antworten sind getrennte Fehlerquellen. Ein falscher aktiver Sinn oder eine falsche Antwort stoppt den Versuch unmittelbar. Die Grenze aus PT06S bleibt bestehen, wenn der Unterricht und alle unabhängigen Kontrollen denselben Fehler stützen.

## Reproduktion

```sh
python -m pytest -q tests/test_transfer06t.py tests/test_lesson06t.py
python scripts/trial_transfer06t.py
python scripts/trial_novel06t.py
```

[Erste Regressionsprüfung](https://github.com/Griggelor/VibeWeights/actions/runs/50688871568) mit 30 bestandenen Tests. [Erster Kurs](https://github.com/Griggelor/VibeWeights/actions/runs/50689129937) und [beide Kurse mit Eingangskontrolle](https://github.com/Griggelor/VibeWeights/actions/runs/50689273792) liefen erfolgreich. Die beim zweiten Lauf erneut erzeugten Messdaten zum ersten Kurs waren bytegleich. Die vollständige Systemmatrix ist im zugehörigen GitHub-Entwurf verlinkt.
