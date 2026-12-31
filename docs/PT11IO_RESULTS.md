# PT11IO bis IR · Aus eigenen Anwendungen eine Gewichtsbildung lernen

[Plan](PT11IO_PLAN.md) · [Lernverfahren](../src/vibeweights/compose11io.py) · [Hauptlauf](../scripts/compose11io.py) · [Tests](../tests/test_compose11io.py) · [Daten](evidence/pt11/effort11hy/io.json) · [Unabhängige Nachrechnung](evidence/pt11/effort11hy/verify_io.py)

**IP schlägt auf neun Eingängen in beiden Geberlagen alle vorab festgelegten früheren Verfahren. Auf 23 Eingängen verliert IP gegen die günstigere Mischung IF.** Die gemeinsame Lernregel ist technisch übertragbar. Ein stabiler Qualitätsgewinn bei anderer Dimension und Verteilung fehlt. Die gezielte Entfernung eines unpassenden Beitrags hat im Versuch einen größeren Effekt als die Wahl zwischen den neuen Mischungen. Die Identität des zu entfernenden Gebers wird vorgegeben.

## Versuchsaufbau

Nach der ersten [HY-Serie](PT11HY_RESULTS.md) wurde die günstige Mischung zum Ausgangspunkt für eine direkt lernbare Gewichtsbildung. Der Folgeplan lag vor dieser Messung vor. Die neue Familie hat ihre eigene Regelerzeugung. Pro Tätigkeit verteilt eine Zufallspermutation disjunkte Eingaben auf zwei Beitragsgeber mit je 64 Beobachtungen, sechs eigene Anfangsbeobachtungen, vier oder zwölf Kontakte, im Unterricht acht weitere Anwendungen und die Abschlussprüfung. Freie Plätze bleiben ungenutzt. Die erste Quelle passt vollständig oder stammt bei zwei von vier Tätigkeiten aus einer anderen Welt. Beide Geber sind ausschließlich aus den eigenen Beispielen ihrer Regel gelernt.

320 Unterrichtsstarts mit neun Eingängen ergeben 10.240 ausgeführte Anwendungen. Ein beobachteter Erfolg oder Misserfolg bestimmt zusammen mit der eigenen Antwort das Zielbit. Die Zielgewichte und die späteren Prüfentscheidungen gehen nicht in die Regression ein. Die Mittelwerte oder Vorzeichen der Geber sind keine Zielwerte. Die beiden Fits bleiben nach dem Unterricht fest. Der Prüfkopf darf sich weiter aus den eigenen Kontakten verändern.

- **IO** kombiniert sieben Richtungen aus IF einschließlich der aktuellen Mischung mit acht Merkmalen zu Kontakten und Fehlern. Die 56 gemeinsamen Koeffizienten dürfen beide Vorzeichen annehmen. Die Regression verwendet dieselben Koeffizienten für jedes Eingabemerkmal.
- **IP** ergänzt die Summe der korrigierenden Beispiele zur Startzeile und die letzten vier sie bestätigenden Beispiele. Insgesamt 72 Koeffizienten. Eine nachgerechnete Lösung über exakte Brüche bestätigt die Rundung beider Fits.
- **IQ** hält vor der einzelnen Handlung die Prognosen von Projektion, IF, IO und IP fest. Die Anfangsmassen sind 1, 3, 2 und 2. Die eigene beobachtete Folge erhöht den relativen Einfluss richtiger Prognosen. 1/32 der Masse wird gleich verteilt. Eine fehlende Folge erzeugt keine Bewertung.
- **IR** wendet die festgehaltenen Fits auch auf 23 Eingänge an. Die Verteilung der Beträge wechselt gleichzeitig von gleichverteilten 1 bis 7 auf die Ziehung aus 1, 1, 1, 2, 4, 8, 16. Der Versuch trennt die beiden Ursachen einer möglichen Verschlechterung nicht. Die Entzugsprobe baut alle abhängigen Entscheidungen und Massen ohne die erste Quelle neu auf.

## Vollständig gelöste Dreieraufträge

Je Spalte 128 Starts mit 3.072 Dreieraufträgen, nur drei richtige Antworten zählen. Neun Eingänge auf 25708–25835, 23 auf 25836–25963. Die Geberlagen innerhalb derselben Breite sind gepaart. Die letzten beiden Zeilen zeigen IQ vor und nach Entfernung der ersten Quelle. Die übrigen Wege haben Zugriff auf beide Quellen, ausgenommen Eigenlehre.

| Verfahren | 9 passend | 9 teils fremd | 23 passend | 23 teils fremd | Summe |
|---|---:|---:|---:|---:|---:|
| GP2 | 1.532 | 1.393 | 1.339 | 1.164 | 5.428 |
| Projektion | 1.528 | 1.409 | 1.329 | 1.133 | 5.399 |
| IF | 1.701 | 1.496 | 1.458 | 1.207 | 5.862 |
| Einfaches Mittel | 1.480 | 1.312 | 1.311 | 1.110 | 5.213 |
| Eigenlehre | 1.052 | 1.052 | 766 | 766 | 3.636 |
| IO | 1.720 | 1.521 | 1.429 | 1.186 | 5.856 |
| IP | **1.735** | **1.534** | 1.422 | 1.185 | 5.876 |
| IQ | 1.719 | 1.531 | 1.444 | 1.213 | 5.907 |
| IQ nach Entzug | 1.638 | 1.638 | 1.290 | 1.290 | 5.856 |

Gegen IF schafft IO bei neun passenden Eingängen 19 weitere Aufträge, gewinnt aber 44 Starts und verliert 45. Nur bei neun Eingängen mit teilweise fremdem Geber erfüllt IO beide Kriterien gegen alle fünf Vorgänger. IP erreicht auf neun Eingängen gegenüber IF +34 und +38 bei 53 zu 43 und 56 zu 41 Starts. Gegen IO sind es +15 und +13, jeweils 38 zu 30 Starts. Die beiden 23er-Vergleiche mit IF ergeben −36 und −22. IQ hat die größte Gesamtsumme vor Entzug. Gegen IF bei 23 und teilweise fremder Quelle reichen sechs zusätzliche Treffer mit 32 zu 36 Starts nicht. IQ besteht in keiner der vier Lagen gegen sämtliche früheren Verfahren.

| Einzelantworten | Alle von 12.288 | Seltene von 3.072 | Endregel geändert von 3.840 | Endregel gleich von 8.448 |
|---|---:|---:|---:|---:|
| IF | 9.519 | 2.334 | 2.540 | 6.979 |
| IO | 9.546 | 2.309 | 2.615 | 6.931 |
| IP | 9.534 | 2.304 | 2.601 | 6.933 |
| IQ | 9.535 | 2.330 | 2.570 | 6.965 |
| IQ nach Entzug | 9.394 | 2.310 | 2.478 | 6.916 |

Unter den stabil gebliebenen Endregeln finden sich auch vorübergehende Änderungen mit Rückkehr. Der Gewinn der direkten Fits bei geänderten Regeln geht mit Verlusten auf gleich gebliebenen und seltenen Tätigkeiten einher. Für jedes Verfahren stehen pro Prüfstart dieselben 40 neuen Kontakte und 24 eigenen Startbeobachtungen bereit. Die beiden Geber zusammen benötigen 512 vorgelagerte Beobachtungen pro Welt. Der Entzug wiederholt die 40 Kontakte intern anhand der behaltenen Ergebnisse. Ein fertiger IQ-Kopf belegt 531 bis 1.229 Byte. Gleiche Beobachtungen bedeuten keine gleiche Rechenzeit. Diese Reihe misst keinen Geschwindigkeitsvorteil.

## Was ein Entzug wirklich beweist

Bei teilweise fremder erster Quelle gewinnt der Entzug 107 bzw. 77 Dreier. Bei passender Quelle kostet er 81 bzw. 154. Pauschales Weglassen ist damit riskant. Das gilt auch bei scheinbar gleichen Prognosen. Start 25727 zeigt vor dem Entzug identische Kontaktprognosen und Massen in beiden Geberlagen, aber Unterschiede in allen 18 IQ-Gewichten von Betrieb und Diagnose. Die Geberlage beeinflusst die spätere Prüfung.

In allen 512 Versuchen stimmt der Ersatz mit der getrennten Ausführung ohne die erste Quelle überein, einschließlich Kontaktprotokoll, Massen und Gewichten. In allen 256 gepaarten Vergleichen sind nach Entzug außerdem die exportierten Köpfe und ihre Antwortmasken identisch. Alle 4.608 gepackten Köpfe wurden im isolierten Prozess auf 96 Entscheidungen geprüft. Die ursprüngliche Instanz bleibt Eigentum des Aufrufers. Diese Eigenschaft erlaubt den Vergleich, garantiert aber keine physische Löschung älterer Kopien. Die Rückmeldungen der simulierten binären Aufgaben bleiben bei veränderten Handlungen auswertbar. Für eine durch Handlungen veränderte Umwelt wäre das gesondert nachzuweisen.

Der Projektinitiator gibt selektive Assimilation und den Schutz des Kerns vor. ChatGPT hat Lernräume, Vergleichswege und Messaufbau festgelegt. Die lokalen Gewichte, die beiden gemeinsamen Fits und die laufenden Massen entstehen aus Beispielen und Handlungsfolgen. Die Fähigkeit, eine fremde Quelle aus eigenen Beobachtungen zuverlässig zu erkennen, bleibt offen. Nächste Prüfung mit voneinander getrennten Änderungen von Dimension und Verteilung sowie einem selbst gelernten Entzug pro Tätigkeit.
