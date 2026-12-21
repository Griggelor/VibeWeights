# PT11H5 · Kann ein Kopf aus seiner eigenen Geschichte wieder einen passenden Stand wählen?

21. Dezember 2026 · Zusatzplan nach [H1–4](PT11H_PLAN.md) und [ersten Daten](evidence/pt11/change11h.json). Nach einer Umkehr der Regel gewinnt der Fehleranstieg gegenüber allen Kontrollen 2.010 gemeinsame Treffer. Bei Rückkehr der alten Regel verliert er 1.511. Ein Anstieg allein erfasst keine Rückkehr bei sinkendem Fehler. Ein altes Modell und die Kontrollbelege seiner Entstehungszeit sind unterschiedliche Dinge.

## Versuch

Neue Starts 1121–1136 und pt11h5-v1. Situationen, Fragen, Erstantworten, Rückfragen, Kosten, Rollen, Kontrollfragen und Abschluss wie H1–4. Die erste Gruppe von drei Kandidaten behält die bisherige Bedeutung. all, short und adaptive wiederholen die ursprünglichen Vergleiche. Drei neue Verfahren prüfen wie short die letzten drei Runden, jeweils mit gezielter Rückfrage.

- archive bietet dem Kopf zusätzlich alle seine früheren Stände an. Einschließlich Ausgangsstand in zeitlicher Reihenfolge, ohne den bereits als Kandidat null enthaltenen aktuellen Stand. Alte Stände bekommen keine neuen Updates vor der Wahl.
- reset bietet zusätzlich einen frisch initialisierten privaten Stand an. Vier Gewichte gleichverteilt zwischen −0,3 und +0,3, Bias und vier lokale Offsets null. Zwei Durchgänge ausschließlich mit dem aktuellen Übungsblock vor der Wahl.
- expand bietet beides an, der neue Stand kommt zuletzt. Es gibt keine feste Zahl speicherbarer Stände. Das Archiv und alle seine Kandidaten sind pro Kopf getrennt.

Die Entscheidung fällt anhand des kleinsten eigenen Brier-Fehlers auf aktiven Kontrollpaaren. Nach Rundung auf zwölf Stellen zuerst ein Durchgang, dann der aktuelle Stand, zwei Durchgänge, danach die weiteren Kandidaten in Reihenfolge. Die Zahl der Lehrerantworten bleibt gleich. Bewertete Alternativen, Rechenaufwand, übernommene Schritte und Archivzugriffe getrennt messen. Kein Zugriff auf das Szenario oder den Zeitpunkt der Umkehr. Positionsunterschiede im Archiv sind keine neuen Neuronen.

## Vorabentscheidung

In return soll expand gegenüber short, adaptive und reset jeweils im Saldo und in mindestens neun von 16 Starts nach Runde 32 gewinnen. Die Herkunft der gewählten Stände separat prüfen, insbesondere die Wiederwahl von Ständen vor der ersten Umkehr ab Runde 25. Bei dauerhafter Änderung in rule und both für den Vorteil des frischen Starts dieselbe Hürde gegen archive und short. In stable und menu Verluste offenlegen. Kein allgemeiner Vorteil bei negativem Saldo in einer Situation. Gemeinsame Treffer, einzelne Köpfe, Brier-Fehler, Kosten und Entzug der Zweitantwort von A in Runde 18 wie zuvor. Der Wiederanlauf muss auch die ganze private Kandidatenhistorie rekonstruieren und mit dem Neutraining übereinstimmen. Der gemeinsame Kern bleibt unberührt.
