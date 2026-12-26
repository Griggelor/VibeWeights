# BI2 und BJ2 · Ein persönlicher Assistent mit simuliertem Fachlehrer

[Vorabplan](ASSISTANT11BI_PLAN.md) · [Laufzeit](../src/vibeweights/assistant11bi.py) · [Versuch](../scripts/study11bi2.py) · [Messwerte](evidence/pt11/questions11bc/study11bi2.json)

**Was funktioniert.** Der kleine lokale Schüler sieht eine Aufgabe mit Warenwert und Porto. Die BC-Entscheidung erkennt, dass die Freigrenze fehlt. An die synthetische Fachstelle gehen nur der Typ der Frage und der öffentliche Tarifindex. Der Schüler erhält eine Zahl und prüft an zwei lokalen Grenzfällen, ob damit genau der Wechsel zum Gratisversand getroffen wird. Profil und Darstellung werden erst lokal angewandt. Alle Aufgaben sind erfunden. Es gab weder einen Netzaufruf noch reale Kosten.

Zwei Profile bearbeiten je zwölf Aufträge. Sie wünschen zu Beginn einmal JSON und einmal eine einfache Zahl. Nach sechs Aufträgen wird nur das erste Profil korrigiert. Ausgelassene Fälle zählen mit. Zeitangaben betreffen einen einzelnen lokalen Lauf und enthalten keine Netzlatenz.

| Verfahren | Wert und Format richtig | Fachauskünfte | Gesendete Bytes | Zustandsbytes | CPU im Lauf |
|---|---:|---:|---:|---:|---:|
| Nur lokal ohne neue Regel | 0/24, alle offen | 0 | 0 | 179 | 10,80 ms |
| Ganze synthetische Anfrage | 24/24 | 24 | 1248 | 178 | 10,13 ms |
| Gezielte Fachfrage | 24/24 | 24 | 768 | 182 | 5,87 ms |
| Abruf geprüfter Notizen | 24/24 | 8 | 256 | 249 | 6,39 ms |
| Angepasste Gerade | 24/24 | 2 | 64 | 190 | 12,95 ms |
| Gleiche Gerade, Profil unverändert | 18/24 | 2 | 64 | 189 | 9,22 ms |

Die Gerade spart gegenüber Notizen sechs Fachauskünfte und 192 ausgehende Bytes. Die gemessene CPU-Zeit ist höher. Eine Einsparung der Gesamtkosten lässt sich ohne Kostenmodell für reale Anfragen nicht behaupten. Die Lösung ohne neues Wissen bleibt bei fehlender Freigrenze offen. Das Kontrollverfahren mit vollständiger Anfrage erhält nur synthetische Aufträge mit ausdrücklich gesetztem Versuchsschalter.

**Trennung der Ursachen.** Im frischen Prozess erhielt die neue Auslese ausschließlich die zwei Parameter der Geraden und die Tarifnummern. Sie traf sechs weitere Grenzwerte ohne Beispiele, Notizen oder Lehrer. Der alte Zustand enthielt keine Gerade und gab keine Zahl aus. Die Regelfamilie war vorgegeben. Schon eine einzelne Ausnahme erzeugte im ungeprüften Offlinebetrieb einen Fehler. Die reguläre Anwendung lehnt den Wert bei einem widersprechenden Testkauf ab. Die lokale Prüfstelle ist eine starke zusätzliche Annahme.

**Fehler und Widerruf.** Eine falsche Grenze, eine blockierte Auskunft und ein simuliertes Zeitlimit ließen die Frage offen und änderten keine Gewichte. Eine plausible, falsche Komplettlösung kann die reine Delegationskontrolle täuschen. Das ist im [Negativtest](../tests/test_assistant11bi.py) festgehalten. Kein privates Testkennzeichen gelangte in Auskünfte oder öffentliche Zählwerte. Nach Änderung und Entfernung des ersten Profils blieb die Revision des zweiten erhalten. Der Profilwechsel wurde über Serialisierung und Wiederherstellung geprüft, der Gewichtsvergleich zusätzlich in einem neuen Prozess.

**Offen.** Über längere Zeiträume unterschiedliche Aufgaben, veraltete Regeln, Entzug einzelner Quellen und damit ungültige Gewichte untersuchen. Für einen realen Lehrer gelten die [Versuchsgrenzen](ACTIVE_ROADMAP.md#persönlicher-lokaler-assistent). Es ist kein externer Dienst eingerichtet.
