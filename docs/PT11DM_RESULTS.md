# PT11DM, DO und DQ · Wann hilft ein zusätzlicher Wortexperte?

[Plan DM](PT11DM_PLAN.md) · [Festlegung vor DQ](PT11DO_PLAN.md) · [DM-Messbericht](evidence/pt11/recipient11dm/gaps.json) · [Host-Messbericht](evidence/pt11/recipient11dm/host.json) · [Läufe und Prüfsummen](evidence/pt11/recipient11dm/index.json) · [Folgeversuch PT11DR](PT11DR_RESULTS.md)

**Kein Austausch des lokalen Lesers.** Auf den zurückgehaltenen DQ-Berichten erkannte der Empfänger alle 192 behaupteten Ereignisse. In 48 weiteren Sätzen erfand er eine Beziehung zwischen den genannten Personen. Die gelernte Sperre griff dort nie ein. Beide Wortexperten erhielten null Anfragen, weil der Empfänger die falschen Antworten selbst gab. Auf gezielt erzeugten Zweifelsfällen kamen die Experten zum Einsatz. Dort verursachten beide mehr Fehlerkosten als vollständige Enthaltung.

## DM · Wo die Erstantwort scheitert

Eine andere Rolle erstellte [16 Wortpaare und 24 Satzformen](../scripts/holdout11dm.py). Zwei Namensrichtungen ergeben 384 positive und 384 zurückzuweisende Berichte. Für jede positive Aussage ist ein bestimmtes Tripel aus handelnder Person, Verb und betroffener Person gefordert. Bei Verneinung, unsicherer Mitteilung, fehlendem Ereignis oder konkurrierenden Prädikaten soll der Leser sich enthalten. Die 768 Sätze sind Kombinationen weniger Vorlagen und Wörter.

Der [lokale Leser](../src/vibeweights/reader11dm.py) prüft zunächst Satzform und Warnwörter. Anschließend sucht der eingefrorene Kontextkopf DK mit dem Rollenleser DG2 das Prädikat. Nur bei zwei verbliebenen Kandidaten und einer fehlenden lokalen Entscheidung darf ein Zusatz wählen. Er bekommt die Kandidaten, keine Sollantwort. Eine eigene Zusatzlektion zeigt als Kontrolle eine Satzform mit acht alten Verb-Nomen-Paaren.

| DM auf 768 Sätzen | Richtig | Positiv ausgelassen | Falsch auf unzulässigem Satz | Korrekt abgelehnt |
|---|---:|---:|---:|---:|
| DK ohne Eingangsprüfung | 384 | 0 | 320 | 64 |
| DK mit Eingangsprüfung | 352 | 32 | 96 | 288 |
| Jeweils mit Zusatzlektion, DJ oder DL2 | 352 | 32 | 96 | 288 |
| Vollständige Enthaltung | 0 | 384 | 0 | 384 |
| Spätere DO-Sperre auf DM | 352 | 32 | 0 | 384 |

Die Eingangsprüfung verhinderte 224 Fehlfestlegungen. Das Wort `without` sperrte zugleich alle 32 positiven Varianten von „without a moment of hesitation“. Die 96 verbliebenen Fehler verteilen sich gleichmäßig auf die drei Formen ohne Ereignis und alle 16 Wortpaare. So kann der Leser in „Mira and Oleg beside the flagpoles“ das Pluralnomen als Verb deuten. Der lokale Kopf lieferte 448 Antworten, 256 Sätze scheiterten an Warnwörtern und 64 an der Koordination zweier Kandidaten. Keiner erreichte den Zusatzpfad.

## DO · Acht Urteile für eine gelernte Sperre

Nach diesem Befund wurde DM zum Entwicklungsmaterial. Aus [32 getrennt erstellten Lehrangeboten](../scripts/lessons11do.py) wählte der [Lerner](../src/vibeweights/assurance11do.py) acht aus. Er bevorzugte bisher angenommene Aussagen mit wiederkehrenden unbekannten Wortfolgen. Der Unterricht lieferte fünf Bestätigungen und drei Ablehnungen. Merkmale aus 866 geschützten Unterrichtsbeispielen oder bestätigten positiven Antworten standen als Sperre nicht zur Verfügung.

Im ersten Versuch sperrte das einzelne Wort `a` 2.312 ältere positive Sätze. Vor Öffnung von DQ wurde die Auswahl auf Folgen aus zwei oder drei Symbolen beschränkt. Der festgelegte Kopf verwendet `# are`, `* a` und `and #`. Dabei steht `#` für einen Namen und `*` für einen möglichen Prädikatskandidaten einschließlich mancher Pluralnomen. Alle 23.088 alten positiven Fälle behielten beim gewählten Kopf die richtige lokale Antwort. Diese Fälle dienten der Entwicklung und Regression.

**Rücknahme.** Für jede der acht Antworten wurde die Sperre ohne diese Antwort neu gelernt und anschließend mit ihr wiederhergestellt. Das Entfernen der vierten Antwort zu „Amy and Ben stand near the chairs“ erhöhte auf DM die Ereigniskosten von 32 auf 288 und die Hostkosten von 128 auf 640. Die sieben anderen Einzelentzüge ließen diese Kosten unverändert. Auf DQ änderte keiner der acht Einzelentzüge die Kosten. Der [Unterricht](../scripts/teach11do.py) prüft die Wiederherstellung des Kopfes. Der Hostlauf wertet die acht neu aufgebauten Varianten aus.

## DQ · Entscheidung auf unbekannten Formen und Wörtern

Der [getrennte DQ-Satz](../scripts/transfer11dq.py) kombiniert zwölf neue Wortpaare, zwei Namensrichtungen und 16 Vorlagen. In den Formen 12 und 13, ab null gezählt, stehen Personen lediglich nebeneinander. „In the gap between the kayaks Hugo is beside Vera“ führte etwa zu einem Ereignis mit `kayaks` als Prädikat. Jede der beiden Formen scheitert 24-mal, also vier Fehler je Wortpaar. Die übrigen sechs Ablehnungsformen werden korrekt zurückgewiesen.

**Zählweise.** Eine ausgelassene positive Antwort kostet einen Punkt. Ein Vorschlag auf einem unzulässigen Satz kostet vier. Eine Verwechslung auf einem positiven Satz kostet fünf, weil ein falscher Vorschlag entsteht und das richtige Ereignis fehlt. Korrekte Antworten und gebotene Enthaltungen kosten null. Dasselbe Schema gilt für Schlussklassen im Host. Die Kosten gewichten fachliche Fehler und messen keine Rechenzeit.

| DQ auf 384 Sätzen | Richtige Ereignisse | Ausgelassen | Falsche Vorschläge | Ereigniskosten | Richtige Schlüsse | Falsche Schlüsse | Hostkosten |
|---|---:|---:|---:|---:|---:|---:|---:|
| DG2 allein | 96 | 96 | 120 | 576 | 384 | 192 | 1.152 |
| Lokaler Leser | 192 | 0 | 48 | 192 | 768 | 96 | 384 |
| Gewählte Sperre | 192 | 0 | 48 | 192 | 768 | 96 | 384 |
| Sperre aus allen 32 Urteilen | 192 | 0 | 48 | 192 | 768 | 96 | 384 |
| Gewählte Sperre mit jeweils einem der drei Zusätze | 192 | 0 | 48 | 192 | 768 | 96 | 384 |
| Vollständige Enthaltung | 0 | 192 | 0 | 192 | 0 | 0 | 768 |

Auf DQ gab es in diesen Varianten keine Verwechslung auf positiven Sätzen. Die 96 falschen Schlüsse des lokalen Lesers betreffen ausschließlich Klasse 2. Diese Klasse bedeutet, dass keine Regel greift. Auch sie ist ein Vorschlag und bei einem unzulässigen Bericht ein Fehler. Die Zahl falscher Ja/Nein-Antworten allein wäre hier null.

**Vorgegebenes Ereigniskriterium verfehlt.** Die gewählte Sperre musste bei acht Auskünften unter den Kosten des lokalen Lesers und unter dem Zufallsmittel liegen. Auf DM gelang das mit 32 gegenüber 416 und 217. Auf DQ stehen 192 gegenüber 192 und 181,125. Auch vollständige Enthaltung kostet dort 192. Das verdeutlicht, wie stark die Entscheidung von der vorab festgelegten Gewichtung abhängt.

Die 64 Zufallsauswahlen ziehen je acht Angebote ohne Zurücklegen mit Startwerten 0 bis 63 aus derselben nach SHA-256 sortierten Liste. Auf DQ entstanden 14-mal 96, 28-mal 192, 17-mal 216 und fünfmal 240 Ereigniskosten. Die mittleren Hostkosten betrugen 424,5. Im Bericht enthält `random_costs` jeweils das Paar aus Ereignis- und Hostkosten. Der gespeicherte Index sortiert die Schlüssel lexikografisch, also `random0`, `random1`, `random10` bis `random19`, dann `random2` usw. Die Listenposition ist daher keine verlässliche Startnummer.

## Diagnose · Wenn eine Anfrage tatsächlich erfolgt

Vier positive und zwei unzulässige [Zusatzformen](../scripts/adapt11do.py) verwenden die 16 bereits bekannten DM-Paare in beiden Richtungen. Auf allen 192 Sätzen bleibt die lokale Wahl offen. Bei den 64 unzulässigen Sätzen wird die zweite genannte Person nur als Umstehender erwähnt. Diese gezielte Diagnose erlaubt keine Aussage über die Häufigkeit solcher Fälle in neuen Texten.

| Weg nach der Sperre | Richtig | Verwechselt | Positiv ausgelassen | Unzulässig beantwortet | Ereigniskosten | Hostkosten |
|---|---:|---:|---:|---:|---:|---:|
| Lokal ohne Zusatz | 0 | 0 | 128 | 0 | 128 | 512 |
| Zusätzliche Kontextlektion | 128 | 0 | 0 | 64 | 256 | 1.024 |
| DJ, rohe Wortpräferenz | 96 | 32 | 0 | 64 | 416 | 1.280 |
| DL2, vorsichtige Wortpräferenz | 16 | 8 | 104 | 12 | 192 | 672 |

DL2 enthielt sich bei 156 der 192 direkten Anfragen. Von 36 Antworten waren 20 falsch. Die 32 Verwechslungen von DJ auf positiven Sätzen konzentrieren sich auf vier Wortpaare. Die lokale Zusatzlektion erkannte alle positiven Ereignisse und gab auf jedem unzulässigen Satz einen Vorschlag ab. Ein passendes Verb genügt nicht, um die beteiligten Personen festzustellen.

## Hostpfad, Aufrufe und Grenzen

Der [DH3-Host](../src/vibeweights/event11dh.py) erhält je Bericht zwei gegenläufige Regeln mit dem Zielverb und einem konkurrierenden Verb. Der Leser sieht nur Text und Namen. Beide Regelrichtungen und beide Fragevorzeichen ergeben vier Anfragen je Bericht. Die Sollklassen für ein gültiges Ereignis sind in Ausführungsreihenfolge `0, 1, 2, 2`. Bei einem unzulässigen Bericht werden vier Enthaltungen erwartet. Der Host prüft zusätzlich Operatoren und die Eindeutigkeit des Schlusses. Deshalb lassen sich seine Fehlerzahlen nicht einfach aus den Ereignisfehlern vervierfachen.

- `calls` und `host_calls` pro Variante zählen Zugriffe auf den jeweiligen Wortexperten. Auf DM und DQ waren es null. In der Zusatzdiagnose waren es je Experte 192 direkte und 768 im Host, zusammen 960. Enthaltungen nach einem Zugriff zählen mit. Die unabhängig gezählte Gesamtzahl der Hostzugriffe wird mit dem Vierfachen der direkten Zugriffe verglichen.
- Die eigene Lektion erscheint separat unter `paths.lesson` mit 192 direkten Einsätzen in der Zusatzdiagnose. Die vier Hostwiederholungen je Satz ergeben weitere 768 Ausführungen dieses Pfades. Es gibt dafür keinen eigenen unabhängigen Aufrufzähler.
- Acht Hauptvarianten, 64 Zufallsauswahlen und acht Einzelentzüge ergeben 80 Varianten. Insgesamt liefen 245.760 Hostanfragen auf DM, 122.880 auf DQ und 61.440 in der Diagnose pro Durchgang. Ohne Validator blieb in allen 430.080 Aufrufen der Eingabebestand unverändert. Die Environment veröffentlichte keinen neuen Fakt.

**Die Austauschhürde verlangt zusätzliche richtige Schlussklassen bei Erhalt aller bisherigen Treffer und ohne neue falsche Fälle.** Eine reine Sperre kann bei diesen Einzelberichten nur Vorschläge entfernen. Daher kann sie diese Hürde gegenüber ihrem eigenen Ausgangsleser prinzipiell nicht erfüllen. Auf DQ waren zudem bereits alle 768 geforderten Schlüsse richtig. Auf DM reduzierte die Sperre die Hostkosten von 896 auf 128 bei unverändert 1.408 richtigen Schlüssen. Die Fehlerreduktion und das verfehlte Austauschkriterium sind getrennte Befunde. Für einen Vorteil des Wortexperten waren zusätzliche richtige Ereignisse und Schlüsse auch gegenüber der eigenen Lektion nötig. In der Zusatzdiagnose erreichte diese bereits alle positiven Fälle.

## Nachweise

[DM-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52123435149/job/161173355355) · [DM-Workflow](../.github/workflows/pt11dm-gaps.yml) · [DO/DQ-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/52124713936/job/161177485337) · [DO/DQ-Workflow](../.github/workflows/pt11do-host.yml) · [Offline-Prüfung](evidence/pt11/recipient11dm/verify.py)

Die Workflows prüfen abgelöste Köpfe nach Entfernung der Quelldaten und wiederholen die Auswertung in einem neuen Prozess. Der Index enthält die jeweiligen Commit-Kennungen und Replay-Prüfsummen. Eine lokale Gegenrechnung rekonstruierte die geprüften Rollen- und Kontextköpfe, prüfte deren Prüfsummen und bestätigte über die Environment die Kosten für lokalen Leser, gewählte Sperre und Zusatzlektion mit separat abgeleiteten Sollklassen. Die Ergebnisse der beiden Wortexperten stammen aus dem archivierten Lauf. Die Offline-Prüfung ist mit `python docs/evidence/pt11/recipient11dm/verify.py` aus dem Repository-Stamm ausführbar.
