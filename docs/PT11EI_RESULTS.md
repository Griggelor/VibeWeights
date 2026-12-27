# PT11EI bis EI3 · Gemeinsame Aussage und Ortsverweis

[Versuchsplan EI](PT11EH_PLAN.md) · [Plan EI2](PT11EI2_PLAN.md) · [Nachbau](COURSE11EG.md)

## EI · Vom Unterricht bis zur numerischen Hypothese

[Quellenbindung](../src/vibeweights/incident11ei.py) · [Gemeinsamer Versuch](../scripts/joined11ei.py) · [Messdaten](evidence/pt11/transfer11eg/joined.json) · [CI-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52155455405/job/161275969237)

Dieselbe Meldung kann je nach Kontext verschiedene Personen meinen. Darum fließen Geltungsbereich, externe Vorgangskennung, genauer Kontext, gewählte Welt und die Prüfsumme des gesamten Schulstands in die Vorgangskennung ein. Die vorhandene Quellenprüfung bindet daran zusätzlich das geordnete Meldungspaar. Ein neuer Lernstand verlangt eine neue Bestätigung, auch bei einer Änderung in einer anderen Welt. Das ist konservativ und kann erneut Arbeit kosten. Der bisherige Zweig für zwei einfache Leser bleibt verfügbar.

Der Einstieg `combine` installiert zwei [EC-Eingangsprüfungen](../src/vibeweights/intake11ec.py) mit demselben Experten und denselben Registereinträgen. Der erste Bericht benutzt einen gelernten Decknamen. Der zweite kehrt die Reihenfolge der vorgestellten Personen um und nennt die Rolle ausdrücklich. Der [numerische Experte](../src/vibeweights/event11dh.py) verlangt die Übereinstimmung beider gelesenen Ereignisse und der aktuellen simulierten Beobachtung bis hin zur Richtung. Er gibt nur eine Hypothese ab.

| Gegenprobe | Ergebnis |
|---|---|
| Zwei bekannte Welten, acht Hinweise, drei Gegenrollen, sechs Namensreihenfolgen, zwei Richtungen | 576 von 576 vollständig richtig. Die Pfade `alias` und `single` sind je 576-mal in der begleitenden Leserdiagnose belegt. |
| Rücknahme der Meldung und erneute Bestätigung | 96 von 96 wieder zugelassen |
| 13 ungültige Kombinationen aus Vorgang, Quellen, Stand oder Kontext | Je 96 beim Aufbau abgewiesen. Darin enthalten sind geteilte Herkunft, Widerspruch und widerrufene Beobachtung. |
| Umgekehrte Beobachtung, Registerlücke, unbekannter Name, Rollen- oder Aktionsverneinung, zusätzliche Handlung, Widerspruch der Texte und gemeinsame Falschmeldung | Je 96 vollständig enthalten. Veränderte Texte erhielten vor der inhaltlichen Prüfung frische Bestätigungen. |
| Beide Meldungen und die Beobachtung nennen dieselbe falsche Person | 96 von 96 falsche Vorschläge für ein unberechtigtes Paar |

Insgesamt 4.608 numerische Anfragen, zusätzlich 1.248 frühe Abweisungen. Die korrekte Beobachtung kommt aus der Aufgabenannotation. Alle positiven Fälle setzen einen auflösbaren Kontext voraus. Das Experiment beweist weder unabhängige Wahrnehmung noch Fehlerfreiheit in offenen Szenen. Beide Verneinungen führen zur Enthaltung. Die Bedeutung der verneinten Aussage wird bisher nicht gelernt.

**Fehler vor der Integration.** Nach der Prüfung ließ sich dem Paar ein anderer Beobachtungsnachweis unterlegen. Sieben Gegenprüfungen schlugen zunächst fehl. [Duet](../src/vibeweights/triad11du.py) mit Eingangsprüfung verlangt nun zwei passende Leser und den geprüften Nachweis. Beim Einbau verlangt der Experte dieselbe Objektinstanz. [Tests](../tests/test_incident11ei.py) decken auch die Rückstufung auf eine reine Paarbestätigung ab. Ein vertrauenswürdiger Aufrufer muss über `combine` den aktuellen Stand liefern. Der Code authentifiziert weder Datenlieferanten noch die Aktualität eines vollständig zurückgespielten alten Zustands.

## EI2 und EI3 · Wem gilt der Ortsverweis?

[Regel](../src/vibeweights/place11ei2.py) · [Empfänger](../src/vibeweights/select11eb.py) · [Kontraste](../scripts/quay11ei2.py) · [Messung EI2](evidence/pt11/transfer11eg/places.json) · [Messung EI3](evidence/pt11/transfer11eg/repaired.json)

Der alte EB2-Leser ließ in „with Nina on duty at the quay and Paul waiting by the pier the one at the quay salutes Zoe“ zunächst Paul grüßen. Die neue optionale Vorbereitung verlangt, dass genau ein Ort mit derselben Relation getroffen wird. Sie verkürzt die Beschreibungen vor der Rollenwahl und lässt den eingefrorenen Leser die Handlung zuordnen. Diese Grammatik ist von uns konstruiert. Der Kopf hat die neue Präpositionsregel nicht selbst erfunden.

| 19 Formen nach Abzug der bekannten Kai-Form | Richtige von 11 | Falsche Zuordnung | Fehlend | Falsche Zusage bei 8 offenen Fällen | Kosten |
|---|---:|---:|---:|---:|---:|
| EB2 | 6 | 1 | 4 | 3 | 21 |
| [EI2, erste Öffnung](https://github.com/Griggelor/VibeWeights/actions/runs/52155730083/job/161276836518) | 11 | 0 | 0 | 1 | 4 |
| [EI3, Reparatur am bekannten Material](https://github.com/Griggelor/VibeWeights/actions/runs/52156115886/job/161278089168) | 11 | 0 | 0 | 0 | 0 |

Die 19 Formen sind eng verwandte Varianten. Sechs Umbenennungen und zwei Verben testen dieselbe Entscheidung, also 2.736 Anfragen je Arm. EI3 lieferte 528 richtige Einzelantworten ohne falsche Zusage. Im Vergleich über zehn ältere Gruppen mit 182 Formpositionen verschwand der Fehler am Kai, alle zuvor richtigen Antworten blieben erhalten. Alte ungelöste Formen und ein früherer Fehler in DY bestehen fort.

**Was der erste Versuch übersehen hat.** Bei zwei Personen am selben Ort mit gleicher Präposition konnte die direkte Rückfallentscheidung trotz Mehrdeutigkeit eine Person benennen. EI2 verfehlte deshalb das Ziel. Die erste Erweiterung von EI3 löste die neue Probe vollständig, verlor jedoch lokal acht alte Treffer in DY, EA2, EB und EB2. Ursache war die zu breite Zuständigkeit für anders gebaute Sätze. Die enge Fassung prüft die Angaben mit „at“ und „by“ bei gemischten Markern oder drei expliziten Ortsangaben mit Artikel. Sie unterscheidet etwa „waiting at“ von „looking at“. Andere Beschreibungen bleiben Sache der früheren Leser, soweit sie außerhalb dieses Musters liegen.

Eine unabhängige Gegenprüfung fand weitere Fehler bei vorgezogenem Objekt mit „whom“ und bei reservierten Wörtern wie „left“. Der ungeprüfte Rückfall erzeugte im lokalen Teilvergleich mit 128 Varianten 84 falsche Rollen, 40 Enthaltungen und nur vier richtige. EI3 ordnet das Objekt in der klar begrenzten Satzform vor der Auswertung um und schützt die Reihenfolge der drei Namen. Die Ortsprüfung geht der Auswertung reservierter Wörter vor. Im erweiterten Test mit zwei Präpositionen pro Beschreibung, je acht Einleitungen und zwei Bezugsorten sind 512 von 512 Verweisen richtig. 768 Gegenfälle ohne eindeutigen Ort oder mit reserviertem Wort werden abgefangen. [Zusatztests](../tests/test_place11ei3.py) prüfen auch den nachgestellten Beschreibungsteil.

**Einsatzgrenze.** Nur mit `places=True` im Forschungsleser. EI wurde mit der früheren Ortsbehandlung gemessen. Die späteren EI3-Zahlen belegen eine Reparatur auf bekanntem Material. Bevor die Regel in einen gemeinsamen Standardpfad kommt, sind neue Formulierungen und ein Vergleich mit dem unveränderten Gesamtleser erforderlich.
