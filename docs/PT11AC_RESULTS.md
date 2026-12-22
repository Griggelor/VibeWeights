# PT11AC · Wann lohnt sich weiterer Unterricht?

22. Dezember 2026 · [Vorhaben](PT11AC_PLAN.md) · [Ausgangspunkt PT11AB](PT11AB_RESULTS.md) · [Entwicklungsjournal](DEVELOPMENT_LOG.md) · [Roadmap](ACTIVE_ROADMAP.md) · [Vorschlag für eine längere Lehrphase](PT11AD_TEACHING.md)

**Empfehlung.** Zuerst eine längere Lehrphase mit konstanten Lernverfahren. Im Anschlusskurs entscheidet der Schüler selbst, wann er ein zusätzliches Lernangebot nutzt. So löst er bei identischem Antwortbudget 1.935 Fälle mehr als bei festen Terminen. In allen 32 Linien steigt die Leistung vor der ersten Rückfrage zwischen erstem und letztem Durchgang. Die Wahl der einzelnen Übungsbeispiele und die nachgelernte Stoppregel zeigen keinen verlässlichen Zusatznutzen.

**Die Originale bleiben erhalten.** Eine scheinbar verlustfreie Zusammenführung betrifft zwei Fähigkeiten, die beim normalen Sprachabruf gar nicht zum Einsatz kommen. Bei direkter Prüfung ihrer ursprünglichen Aufgaben gehen 129 frühere Erfolge verloren. Keine Übernahme, keine Versetzung zu PT12.

## Was gemeinsam und was getrennt gelernt wurde

[Herkunft](evidence/pt11/lineage11ac.json) · [Aufbau](../scripts/lineage11ac.py) · [Sechs Arbeitsaufträge](https://github.com/Griggelor/VibeWeights/blob/e1d1da465916166ff1b0dcea0942f3ef9c89d78b/docs/ACTIVE_ROADMAP.md)

Gruppe A rekonstruiert die 16 Linien 12521–12536 von PT11AB. Gruppe B enthält 16 frische Linien 13521–13536 mit Wurzeln 13101–13116. Je Vergleich gleiche Aufgaben pro Linie. Ein wiederholter Vorteil erfordert eine positive Gesamtdifferenz und mindestens neun strikte Siege unter den 16 Linien jeder Gruppe. Gemeinsame Generatoren, abhängige Aufgaben und deskriptive Vergleiche. Eine Linie ist die Vergleichseinheit.

- **Anschlusskurs.** Auf 144 Lektionen folgen 48 weitere im selben Schüler. Er behält private Wege und Sprachgewichte. Neue Wege dürfen weitere Vorschläge tragen. Die Ausgabe ist eine binäre Entscheidung. Vier vertraute und acht neue Beschreibungen in kontrollierter Sprache.
- **Traum.** Ein getrennter Versuch verwendet exakt den Bestand und den Sprachstand vor den 48 Zusatzlektionen. Die beiden Prüfsummen müssen mit dem Ausgang des Anschlusskurses übereinstimmen.
- **Stoppregel und Sprachwelt.** Eigenständige Vergleichsversuche. Die Stoppregel arbeitet an zwei vortrainierten Ausgängen. Der Sprachversuch trainiert separate Gewichte und verwendet eine vorgegebene Folge zweier Abfragen. Diese Fähigkeiten sind noch nicht in den gemeinsamen Schüler integriert. Die 384 Lektionen gehören daher nicht zur Länge seines Kurses.

## 1 · Wie frühere Vermutungen zu nutzbaren Bausteinen werden

[Anschlusskurs](../scripts/trial_learning11ac.py) · [Lernverfahren](../src/vibeweights/learning11ac.py) · [Messdaten](evidence/pt11/learning11ac.json)

Jeder Durchgang umfasst dieselben zwölf Aufgabenarten in neuer Reihenfolge und mit frischen Eingaben. Vier aus PT11AB bekannte Aufgaben behalten ihre Bezeichnungen. Für acht neue Bedeutungen werden Paare aus Orten und Verben je Linie zufällig zugewiesen. Die Satzformen wechseln. Die bisherige Vorverarbeitung kennt die Grammatik und erkennt die Inhaltswörter. Der Schüler erhält keine Kennung der richtigen Methode. Er lernt aus den beobachteten Fehlern der verfügbaren Ausgänge.

Der Sprachleser schätzt vor der ersten Frage, welcher Weg am ehesten funktioniert. Für vorläufige Vorschläge gilt zunächst Fehlerrisiko 0,5. Wie in PT11AB verbindet der Schüler die Sprachschätzung mit quadratischen Fehlern und wählt aus 64 Angeboten sechs Paare mit hoher Varianz zwischen glaubwürdigen Vorhersagen. Auf zwölf Antworten folgen 16 unabhängige Bestätigungen. Eine vorläufige Verbindung darf bleiben, wenn ihr mittlerer quadratischer Fehler dort mehr als 0,01 unter dem besten vorhandenen Weg liegt. Das private Archiv wächst durch Anhängen. Bei späteren Lektionen können auch neu hinzugekommene Wege zum Eingang einer geübten Änderung werden.

Die vorläufigen Vorschläge kombinieren jede Bereichsänderung des Ausgangsbestandes mit jedem anderen verfügbaren Ausgang. Neue Quellen dürfen selbst mehrstufig sein. Die Bibliothek der auf diese Weise umgesetzten Änderungen kommt in diesem Vergleich aus PT11AB. Neue Änderungen können zusätzlich im Lernblock entstehen. Die vorgegebene Suche ist ein experimentelles Angebot. Ein frei erfundener Verknüpfungsalgorithmus wurde nicht geprüft.

| Verlauf | Was zur Verfügung steht |
|:--|:--|
| stock | Ursprünglicher Bestand mit fortlaufendem Sprachlernen und zwölf Fragen |
| detached | Nachträgliche Kombination je Lektion ohne Sprachhinweis, ohne fortlaufende Aufnahme |
| shifted | Wie temporary, jedoch um 0,7 bis 1,4 zufällig verschobene Grenzen |
| temporary | Kombination mit Sprache, jeweils nur für die aktuelle Aufgabe |
| carry | Zusätzlich bestätigte Verbindungen für spätere Lektionen behalten |
| fixed | Wie carry mit acht zusätzlichen Lernblöcken zu festen Terminen |
| random_examples | Wie active, Auswahl der 96 Lernfälle rein zufällig |
| active | Zusätzlichen Unterricht nach Fehlerbedarf einsetzen, Lernfälle teils gezielt wählen |

| Verlauf | Vorher | Neu | Transfer | Vertraut | Kombiniert | Neue Bedingung | Aufnahmen |
|:--|--:|--:|--:|--:|--:|--:|--:|
| stock | 35.922 | 36.935 | 36.329 | 15.634 | 11.977 | 9.324 | 0 |
| detached | 30.777 | 40.507 | 40.079 | 15.570 | 15.382 | 9.555 | 0 |
| shifted | 35.922 | 36.837 | 36.398 | 15.607 | 11.797 | 9.433 | 0 |
| temporary | 35.922 | 40.733 | 40.211 | 15.624 | 15.331 | 9.778 | 0 |
| carry | 39.363 | 41.680 | 41.267 | 15.618 | 15.395 | 10.667 | 206 |
| fixed | 40.353 | 43.310 | 42.865 | 15.610 | 15.413 | 12.287 | 308 |
| random_examples | 41.804 | 45.210 | 44.753 | 15.623 | 15.424 | 14.163 | 340 |
| active | 41.866 | 45.245 | 44.879 | 15.614 | 15.440 | 14.191 | 343 |

Vorher und Neu bezeichnen die Leistung auf denselben 49.152 frischen Fällen vor Hilfen bzw. nach Fragen und möglichem Lernblock. Transfer verwendet dieselben Grundfälle, verschiebt ausgewählte Koordinaten um ±15, skaliert die drei weiteren Messgrößen um 1,8 und berechnet die Ziele neu. Vertraut, Kombiniert und Neue Bedingung teilen die Spalte Neu in je 16.384 Fälle auf. Die erste Wahl geschieht vor dem Wachstum der jeweiligen Lektion. Bei `detached` führt der Gleichstand der sprachlosen Anfangsbewertung immer zum ersten Weg.

| Vergleich | Gewinne A | Gleich A | Differenz A | Gewinne B | Gleich B | Differenz B |
|:--|--:|--:|--:|--:|--:|--:|
| active-carry | 16 | 0 | 1.696 | 16 | 0 | 1.869 |
| active-fixed | 15 | 0 | 861 | 16 | 0 | 1.074 |
| active-random_examples | 7 | 1 | -42 | 9 | 2 | 77 |
| carry-temporary | 16 | 0 | 460 | 16 | 0 | 487 |
| temporary-detached | 7 | 2 | 25 | 12 | 0 | 201 |
| temporary-shifted | 16 | 0 | 1.986 | 16 | 0 | 1.910 |
| temporary-stock | 16 | 0 | 1.954 | 16 | 0 | 1.844 |

- Das zeitweilige Kombinieren mit Sprachhinweis gewinnt gegenüber dem ursprünglichen Bestand 3.798 Fälle. Mit gleich vielen verschobenen Vorschlägen fehlen 3.896. Mit und ohne Sprache bei temporären Vorschlägen beträgt die Differenz nach Fragen 226. Dieser Unterschied verfehlt das Kriterium für einen wiederholten Vorteil.
- Das Behalten bestätigter Verbindungen gewinnt gegenüber dem rein zeitweiligen Verfahren in allen Linien zusammen 947 Anwendungen. Auch die Zahl späterer Vorschläge wächst. Der Vergleich misst den gesamten Nutzen des wachsenden Bestands.
- Zusätzliche Lernblöcke nach Bedarf gewinnen gegenüber dem Verlauf ohne diese Blöcke 3.565 Anwendungen. Gegenüber festen Terminen mit gleicher Antwortzahl sind es 1.935 und beim Transfer 2.014. **1.904 der 1.935** zusätzlichen Erfolge stammen aus der Gruppe mit neuen Bedingungen. Gegenüber rein zufällig ausgewählten Lernfällen bei bedarfsabhängigen Terminen stehen −42 in A und +77 in B. Eine durchgehend bessere Auswahl einzelner Beispiele ist nicht belegt.
- Von 16.384 vertrauten Fällen löst der aktive Schüler 15.614, der Ausgangsbestand 15.634. Die Differenz von 20 ist eine Nettobilanz. Sie ist keine fallweise Verlustgarantie. Die ursprünglichen Gewichte sind weiterhin vorhanden.

## 2 · Was neues Lernen leistet

Pro sechs Lektionen steht ein zusätzlicher Lernblock zur Verfügung. Beim festen Plan ist es immer der dritte Termin. Der aktive Schüler nimmt die erste Gelegenheit mit einem Fehler über 0,12 auf den 16 Bestätigungen. Andernfalls bekommt er den Block in der sechsten Lektion. 94 von 256 Blöcken liegen am jeweils letzten Termin. Der Schwellenwert ist vorgegeben. Die Wahl des Zeitpunkts reagiert auf die aktuelle Erfahrung. Sie ist keine selbst gelernte Regel über Unterrichtskosten.

In einem Block erhält der Schüler 96 von 160 angebotenen Beispielen. In der aktiven Variante sind 48 zufällig und 48 nach Uneinigkeit gewählt. 32 weitere Fälle dienen nur der Kontrolle. Pro Linie kosten die Grundvarianten 48 × 28 = 1.344 Antworten. Mit acht Blöcken zu 128 Antworten sind es 2.368. Gleiche Antwortzahlen schließen unterschiedliche Such- und Rechenzeiten ein.

- Zwei Vorschläge lernen eine örtliche Änderung als direkte Umkehr oder als logistisches Merkmal.
- Vier frühere Ausgänge werden anhand des Zusammenhangs ihrer Fehler mit linearen und quadratischen Merkmalen der Messwerte ausgewählt. Ein logistisches Modell schätzt, wann sich das Umkehren eines Ausgangs lohnt. So sind schräge Grenzen und Wechselwirkungen erreichbar.
- Ein neuronales Netz mit zwölf verborgenen Einheiten lernt auf Rohdaten und bisherigen Ausgängen. Der Stand nach 32 Schritten und die Fortsetzung bis 128 treten gegen einen selbständigen Experten mit 128 Schritten allein auf Rohdaten an. Die beste Alternative muss auf dem getrennten Kontrollsatz den gewählten Weg um mehr als 0,005 im mittleren quadratischen Fehler verbessern. Der Sprachleser lernt anschließend auf den bestätigten Fällen.

Im aktiven Verlauf entstehen 343 Ergänzungen, davon 223 direkte Bereichsänderungen, 86 gelernte Fehlerkorrekturen, 20 längere neuronale Anpassungen, 13 logistische Bereichsmerkmale und ein eigenständiges Netz. 592 Entscheidungen verwenden eine frühere Ergänzung des Anschlusskurses direkt. 68 gewählte Vorschläge mit expliziter Quelle greifen auf eine solche Ergänzung zurück. Davon werden 46 ebenfalls aufgenommen. Diese Zählung lässt verteilte Eingänge neuronaler Netze außen vor.

| Aufgabe | Erste | Zweite | Dritte | Vierte | Gesamt | Transfer | Blöcke |
|:--|--:|--:|--:|--:|--:|--:|--:|
| floor | 992 | 993 | 990 | 986 | 3.961 | 3.957 | 9 |
| mirror | 999 | 999 | 987 | 987 | 3.972 | 3.972 | 10 |
| reverse | 968 | 961 | 968 | 959 | 3.856 | 3.809 | 8 |
| double | 955 | 952 | 959 | 959 | 3.825 | 3.763 | 20 |
| floor/window | 977 | 973 | 979 | 976 | 3.905 | 3.898 | 11 |
| reverse/window | 959 | 962 | 941 | 944 | 3.806 | 3.771 | 18 |
| mirror/sensor | 997 | 980 | 987 | 980 | 3.944 | 3.949 | 7 |
| double/sensor | 935 | 942 | 964 | 944 | 3.785 | 3.758 | 18 |
| floor/other | 749 | 916 | 946 | 973 | 3.584 | 3.607 | 37 |
| reverse/oblique | 791 | 867 | 892 | 895 | 3.445 | 3.294 | 50 |
| mirror/product | 711 | 899 | 888 | 902 | 3.400 | 3.378 | 50 |
| floor/nested | 851 | 962 | 969 | 980 | 3.762 | 3.723 | 18 |

Je Aufgabe und Durchgang 1.024 neue Fälle. Die ersten vier Aufgaben sind bekannt. Bei den nächsten vier werden die in PT11AB gelernten Fenster auf andere Ausgangsverfahren übertragen. Die letzten vier verwenden eine weitere Bedingung. Bei `floor/other` ist sie −0,35 < b < 1,2. Bei `reverse/oblique` wird für a + 0,65b > 0,1 umgekehrt und bei `mirror/product` für ab > 0,15. Bei `floor/nested` wird `floor/window` für c > 0,2 nochmals umgekehrt. Davon erhalten die letzten vier zusammen 155 der 256 zusätzlichen Lernblöcke.

| Verlauf | 1 vorher | 1 danach | 2 vorher | 2 danach | 3 vorher | 3 danach | 4 vorher | 4 danach |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| stock | 8.374 | 9.075 | 9.022 | 9.309 | 9.308 | 9.320 | 9.218 | 9.231 |
| detached | 7.649 | 10.155 | 7.752 | 10.085 | 7.728 | 10.151 | 7.648 | 10.116 |
| shifted | 8.374 | 9.175 | 9.022 | 9.210 | 9.308 | 9.327 | 9.218 | 9.125 |
| temporary | 8.374 | 10.175 | 9.022 | 10.193 | 9.308 | 10.192 | 9.218 | 10.173 |
| carry | 8.394 | 10.311 | 10.140 | 10.435 | 10.408 | 10.493 | 10.421 | 10.441 |
| fixed | 8.397 | 10.526 | 10.306 | 10.800 | 10.737 | 10.967 | 10.913 | 11.017 |
| random_examples | 8.383 | 10.874 | 10.703 | 11.353 | 11.295 | 11.502 | 11.423 | 11.481 |
| active | 8.380 | 10.884 | 10.713 | 11.406 | 11.348 | 11.470 | 11.425 | 11.485 |

Jedes Spaltenpaar misst die Wahl vor Hilfen und das Ergebnis danach auf je 12.288 Fällen. Die aktive Wahl vor Hilfen steigt von 68,20 auf 92,98 Prozent, in allen 32 Linien. Nach Hilfen von 88,57 auf 93,47 Prozent, mit Zuwachs in 30 Linien. Die Aufgabenarten wiederholen sich, die Eingaben wechseln. Diese Entwicklung rechtfertigt einen längeren Versuch mit zusätzlichen unbekannten Familien. Sie belegt noch keine fachübergreifende Kompetenz.

## 3 · Weiterfragen oder entscheiden?

[Versuch](../scripts/trial_stop11ac.py) · [Stoppregel](../src/vibeweights/stop11ac.py) · [Daten](evidence/pt11/stop11ac.json)

32 frühere Fälle bestimmen die vertraute Wahl. 128 Zwischenlektionen aktualisieren vier andere Kontexte. Die alte Aufgabe bleibt stabil oder ändert sich. Keine, die erste, zweite oder dritte Antwort wird absichtlich umgekehrt. Ist die dritte Frage entbehrlich, bleibt auch die dort vorgesehene Störung aus. Pro Linie und Bedingung 16 Episoden. Die Bedingungen werden in jeder Runde neu auf acht fortlaufende Lernzustände verteilt. So erhält der Schüler keine Kennzeichnung der wahren Situation.

Die adaptive Regel fragt zuerst nach möglichst unterschiedlichen Prognosen. Frühestens nach zwei Antworten reicht ein Stimmenvorsprung von mindestens log(9) geteilt durch den Logarithmus der geschätzten Chancen für Übereinstimmung. Die Zuverlässigkeit startet bei 3/4 und wird auf 0,55 bis 0,9 begrenzt. Sie misst, wie häufig Antworten zur späteren Mehrheit derselben Episode passen. Die Schätzung kann eigene Irrtümer bestätigen. Bei zu geringer Evidenz nach zwölf Antworten bleibt die Entscheidung offen. Die Kontrolle `frozen` verwendet dieselbe Stoppregel mit unverändertem Anfangswert. Die festen Verfahren stimmen nach ihrem jeweiligen Budget ab und enthalten sich bei Gleichstand.

| Verfahren | Antworten | Richtig | Falsch | Offen | Unnötig | Verpasst | Anwendungen | Versucht |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| learned | 12.615 | 4.045 | 43 | 8 | 23 | 20 | 252.952 | 261.632 |
| frozen | 12.622 | 4.047 | 43 | 6 | 23 | 20 | 253.075 | 261.760 |
| fixed4 | 16.384 | 3.948 | 7 | 141 | 3 | 4 | 245.169 | 253.120 |
| fixed12 | 49.152 | 3.804 | 105 | 187 | 57 | 48 | 241.002 | 250.176 |
| random4 | 16.384 | 2.210 | 1.051 | 835 | 521 | 530 | 187.570 | 208.704 |
| random12 | 49.152 | 3.039 | 698 | 359 | 331 | 367 | 221.917 | 239.168 |

4.096 Entscheidungen je Verfahren. Unnötige Wechsel und verpasste Änderungen teilen die falschen Wahlen auf. Pro getroffener Wahl folgen 64 Anwendungen. „Versucht“ schließt Enthaltungen aus. Die adaptiven ersten 256 Episoden ohne Vorgeschichte benötigen 768 Antworten und entscheiden alle richtig. Insgesamt spart die adaptive Variante gegenüber vier festen Fragen 3.769 Antworten und entscheidet 97-mal öfter richtig, aber auch 36-mal öfter falsch. Die eingefrorene Regel löst zwei Fälle mehr bei sieben Antworten mehr. **Ein Vorteil des Nachlernens der Zuverlässigkeit fehlt.** Die Rohdaten trennen alle acht Bedingungen. Bei Vergleichen sind weniger Kosten, Fehler und Enthaltungen positiv orientiert.

## 4 · Wie lange braucht eine Korrektur?

[Unterricht](../scripts/trial_semester11ac.py) · [Gewichte](../src/vibeweights/semester11ac.py) · [Daten](evidence/pt11/semester11ac.json)

Pro Linie zwei getrennte Welten mit systematischen bzw. zufälligen Zuordnungen. 384 einzelne bestätigte Aussagen in 32 zufällig geordneten Durchgängen über zwölf Fakten. Zwei Beziehungen über sechs Namen. Vier Fakten ändern sich nach der Hälfte. Zwei weitere Namen mit eigenen Zielen und eine dritte Beziehung bleiben ohne Unterricht. Der Schüler lernt Zuordnungen auf acht mögliche Ausgaben mit einem Softmaxmodell aus Gewichten für Paar, Name, Beziehung und Begleithinweis. Das Vergleichsmodell aktualisiert nur einen örtlichen Gewichtsvektor je Paar. Zwei Satzschablonen im Unterricht und eine dritte bei der Prüfung werden auf vorgegebene Kennungen abgebildet.

Der künstliche Hinweis trägt im Unterricht mit Wahrscheinlichkeit 0,9 die Parität der Zielnummer. „Normal“ setzt ihn in der Prüfung stets passend, „broken“ kehrt ihn um. Beides enthält Information über die Lösung. **Die neutrale Prüfung entfernt seinen Beitrag vollständig.** Die Reihenfolge für zwei Schritte gibt der Versuchsleiter vor. Der zweite Schritt verwendet die erste Vorhersage. Zusammengesetzte Zielantworten werden nie gelehrt.

| Lektionen | Fakten | Geändert | Zwei Schritte | Örtlich Fakten | Örtlich zwei | Hinweis passt, zwei | Hinweis falsch, zwei |
|:--|--:|--:|--:|--:|--:|--:|--:|
| 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 64 | 144 | 48 | 50 | 384 | 384 | 384 | 3 |
| 128 | 384 | 128 | 384 | 384 | 384 | 384 | 382 |
| 192 | 256 | 0 | 192 | 256 | 192 | 192 | 192 |
| 256 | 257 | 1 | 193 | 256 | 192 | 384 | 192 |
| 320 | 363 | 107 | 348 | 384 | 384 | 384 | 244 |
| 384 | 384 | 128 | 384 | 384 | 384 | 384 | 317 |

Systematische Welt. Ohne anderslautende Angabe neutrale Prüfung. Fakten und zwei Schritte je 384, geänderte Teilmenge 128. Messpunkt 192 verwendet bereits die neuen Ziele vor der ersten korrigierten Lektion. Nach weiteren 64 Aussagen gelingen ohne Hinweis erst 1 von 128 geänderten Fakten, nach 128 Aussagen 107, nach 192 alle 128. Mit passendem Hinweis würden bei Messpunkt 256 bereits alle 384 mehrstufigen Aufgaben gelingen. Ohne ihn sind es erst 193. Der Begleithinweis kann den tatsächlichen Lernfortschritt erheblich überschätzen.

| Zuordnung | Hinweis | Fakten | Falsch | Offen | Zwei Schritte | Falsch | Offen | Fremdes Thema | Falsch | Offen | Fremde Beziehung | Falsch | Offen |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| structured | normal | 384 | 0 | 0 | 384 | 0 | 0 | 0 | 104 | 24 | 0 | 63 | 193 |
| structured | neutral | 384 | 0 | 0 | 384 | 0 | 0 | 0 | 0 | 128 | 0 | 0 | 256 |
| structured | broken | 338 | 0 | 46 | 317 | 0 | 67 | 0 | 104 | 24 | 0 | 60 | 196 |
| arbitrary | normal | 384 | 0 | 0 | 384 | 0 | 0 | 0 | 45 | 83 | 11 | 31 | 214 |
| arbitrary | neutral | 384 | 0 | 0 | 384 | 0 | 0 | 0 | 4 | 124 | 0 | 0 | 256 |
| arbitrary | broken | 351 | 7 | 26 | 325 | 15 | 44 | 0 | 45 | 83 | 0 | 46 | 210 |

Endstand des gemeinsamen Gewichtsmodells je Welt. Fremdes Thema umfasst 128, fremde Beziehung 256 Fälle. Ohne Hinweis enthält sich der Schüler in der systematischen Welt bei allen unbekannten Fällen. Mit passendem Hinweis gibt er allein beim neuen Thema 104 falsche Antworten. Bei umgekehrtem Hinweis bleiben in der systematischen Welt 67 mehrstufige Fälle offen. Das örtliche Modell löst am Ende in beiden Welten alle 384 bekannten und alle 384 zweistufigen Fälle und enthält sich bei unbekannten. Das ist eine wichtige Grenze dieser Aufgabe. Mit einer vorgegebenen Verarbeitungskette reicht gut gespeichertes Einzelwissen aus. Der Erwerb einer neuen Methode bleibt ungeklärt.

## 5 · Warum eine scheinbar sichere Verdichtung ausscheidet

[Traumversuch](../scripts/trial_dream11ac.py) · [Gemeinsame Darstellung](../src/vibeweights/dream11ac.py) · [Daten](evidence/pt11/dream11ac.json) · [Nachprüfung](../scripts/check_routes11ac.py) · [Direkte Ergebnisse](evidence/pt11/routes11ac.json)

Auf 192 unbeschrifteten Eingaben sucht der Schüler das Paar privater Ausgänge mit der größten absoluten Korrelation. Aus den eigenen Prognosen beider Wege lernt er mit kleinsten Quadraten und anschließender Rang-eins-Näherung eine gemeinsame skalare Darstellung mit zwei Ausgängen. Die neuen Werte werden auf den Bereich von null bis eins begrenzt. Abhängige Wege werden mit den geänderten Eingängen neu berechnet. Die Sprachwahl bleibt fest. Das ist eine begrenzte Art der Verdichtung.

Für jede der 24 Beschreibungen bestimmt der Sprachleser einen Weg. Pro Beschreibung acht Fälle mit größter Prognoseänderung aus 64 Angeboten oder acht Zufallsproben. Dazu acht getrennte Bestätigungen. Eine kleinere Variante besteht die vorläufige Prüfung nur ohne einen einzigen verlorenen früheren Erfolg auf beiden Prüfgruppen. Die Prüflogik trifft diese Entscheidung allein aus den beiden Gruppen und der Größe. Die spätere Auswertung umfasst 49.152 neue Anwendungen. Verlust und Gewinn werden getrennt gezählt.

| Prüfung | Verluste Probe | Bestätigung | Freigaben | Parameterbytes | Später verloren | Hinzu | Treffer |
|:--|--:|--:|--:|--:|--:|--:|--:|
| random | 162 | 144 | 3 | 2.265.680 | 15 | 10 | 45.621 |
| sensitive | 480 | 144 | 1 | 2.307.096 | 0 | 0 | 45.626 |

Ursprünglich 2.321.288 rechnerische Parameterbytes und 45.626 Treffer. Ohne Prüfung würden alle 32 Vorschläge zusammen 1.914.704 Bytes beanspruchen, aber 1.283 frühere Treffer verlieren und nur 165 andere gewinnen. Die Tabelle zeigt das Ergebnis nach der jeweiligen Vorauswahl. Separat auf den acht späten Rückkehrlektionen des Ausgangskurses ergeben alle ungeprüften Vorschläge zusammen einen Verlust und fünf Gewinne. Diese Lektionen sind bereits Teil der früheren Kursgeschichte.

**Explorative Nachprüfung ohne Änderung des Schülers.** Bei der einzigen bestandenen empfindlichen Prüfung, Linie 12527, wählt der Sprachleser weder den Ausgang 12 noch 14. Auch kein gewählter Weg hängt von ihnen ab. Deshalb den eingefrorenen Vorschlag jeder Linie direkt auf den ursprünglichen Aufgaben beider betroffenen Ausgänge geprüft. Dazu die tatsächliche Aufnahmelektion ermittelt und je 256 neue Eingaben verwendet.

| Linie 12527 | Herkunft ab null | Original | Gemeinsam | Frühere Erfolge verloren | Andere gewonnen |
|:--|--:|--:|--:|--:|--:|
| Weg 12, agree | 30 | 218 | 178 | 59 | 19 |
| Weg 14, agree | 110 | 213 | 170 | 70 | 27 |
| Summe | | 431 | 348 | 129 | 46 |

Über alle 64 Ausgänge werden 40 direkt und weitere sieben indirekt durch die ursprüngliche Sprachwahl erreicht. Bei direkter Prüfung aller Vorschläge sinkt die Summe von 15.290 auf 11.286 von 16.384. Es gehen 4.476 frühere Erfolge verloren, 472 kommen hinzu. Diese Auswahl wurde nach der ersten Messung untersucht. Der Befund betrifft die geprüfte Zusammenführung. **Kein Vorschlag wird übernommen.** Eine spätere Zusammenführung muss jede betroffene Fähigkeit auch einzeln abdecken. Selten gewählte Wege bleiben geschützt.

Das vollständige Archiv der privaten Wege belegt 5.686.655 Bytes als JSON. Der Sprachstand umfasst 338.048 Bytes und zusammen mit dem früheren Übungsprotokoll 471.219 Bytes. Diese Formate sind von den Parameterabschätzungen zu unterscheiden. Die theoretische Ersparnis des einen Vorschlags wäre 0,61 Prozent. Die tatsächliche Ersparnis durch Übernahme ist null.

## 6 · Kosten, Herkunft und unabhängige Prüfung

[Messprotokoll](evidence/pt11/timing11ac.json) · [Prüfprogramm](../tests/audit11ac.py) · [GitHub Actions](https://github.com/Griggelor/VibeWeights/actions/runs/51088519341)

| Verlauf | Sprachstand | Ergänzungen | Angebote | Zeit in s |
|:--|--:|--:|--:|--:|
| stock | 441.853 | 64 | 0 | 1,22 |
| detached | 338.048 | 64 | 98.688 | 1,36 |
| shifted | 441.853 | 64 | 98.688 | 2,01 |
| temporary | 441.853 | 64 | 98.688 | 1,82 |
| carry | 536.197 | 22.609 | 133.103 | 2,14 |
| fixed | 577.176 | 298.096 | 143.819 | 8,50 |
| random_examples | 591.506 | 218.699 | 150.266 | 8,57 |
| active | 592.444 | 250.581 | 150.517 | 8,63 |

Sprachstand und Ergänzungen sind summierte JSON-Bytes über alle Linien am Ende des Anschlusskurses. Leere Listen benötigen zusammen 64 Bytes. Der frühere Bestand und das frühere Übungsprotokoll sind hier nicht eingerechnet. Angebote zählt die temporären Kombinationen über alle Lektionen, ohne die getrennten Kandidaten im Lernblock. Zeit summiert die Ausführungsdauer des jeweiligen Anschlusskurses über alle Linien ohne gemeinsamen Aufbau und zusätzliche Wiederholungsprüfungen.

| Versuch | Prozesse | Dauer in s | Spitze in KiB |
|:--|--:|--:|--:|
| dream | 6 | 51,77 | 91.756 |
| learning | 7 | 40,75 | 74.288 |
| lineage | 7 | 39,53 | – |
| routes | 7 | 23,24 | 73.936 |
| semester | 6 | 5,85 | 33.652 |
| stop | 6 | 9,99 | 35.856 |

Dauer der lokalen Gesamtläufe mit parallelen Prozessen. Die Spitze bezeichnet den höchsten von einem einzelnen Arbeitsprozess gemeldeten residenten Speicher einschließlich Vorarbeiten. Sie ist kein Maß für die zusätzliche Belegung eines Verfahrens. Teilweise parallele Versuche, keine kontrollierte Geschwindigkeitsmessung. Keine Messung am physischen Strix-Halo-Gerät unter Windows.

- Pro Versuch und Linie kontrolliert der Aufbau die Herkunft, 1.024 Kernentscheidungen und 256 private Antworten. Dieselben Schutzprüfungen gelten für die direkte Nachprüfung. Die komplette Herkunft und alle fünf Ergebnisdateien sind in zwei lokalen Aufbauten bytegleich. Die Zeitwerte sind separat archiviert.
- Der aktive Anschlusskurs wird nach 24 Lektionen fortgesetzt. Nach Entzug der ersten Lektion mit zusätzlichem Lernblock stimmt der ab dem früheren Zustand neu berechnete Verlauf mit dem bereinigten Neuaufbau überein. 1.425 spätere Frageblöcke ändern sich. Das prüft den vollständigen Entzug dieser Lektion, nicht die Löschung einzelner interner Gewichte. Die Umkehr aller verdeckten Ziele im Anschlusskurs kehrt nur die Treffer um und lässt Sprachgewichte, neue Wege und Entscheidungen unverändert.
- Beim Traumversuch ändert der Entzug der ersten Aufnahmelektion in allen 32 Linien den Vorschlag und die gewählten Prüfungen. Die Stoppprüfung entfernt die erste Frage und plant auch die nächste Episode neu. Die Sprachwelt entfernt die erste Aussage und vergleicht fortgesetztes Lernen mit dem bereinigten Gesamtverlauf. Die direkte Nachprüfung liest ausschließlich den archivierten Vorschlag.
- Lokal bestand der verfügbare Ausschnitt 292 Tests. Ohne optionale Pakete bestanden 135, 157 wurden übersprungen. [Erste GitHub-Prüfung](https://github.com/Griggelor/VibeWeights/actions/runs/51087987058) der vier Versuche und [erweiterte Prüfung](https://github.com/Griggelor/VibeWeights/actions/runs/51088519341) einschließlich beider direkter Wege mit je 647 Tests sowie vier Gruppen zu acht Linien erfolgreich. Der plattformübergreifende Abgleich verlangt identische diskrete Ergebnisse und erlaubt bei Fließkommazahlen die bestehende Toleranz von 0,00001.

### Reproduktion im vollständigen Checkout

Linux mit Python 3.12 und NumPy 2.3.5. Im Projektverzeichnis ausführen. Zeitprotokolle erscheinen auf dem Fehlerkanal.

```bash
set -eu
export PYTHONPATH="$PWD/src:$PWD/scripts"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m unittest discover -s tests -p 'test_*11*.py'
out=$(mktemp -d)
python scripts/lineage11ac.py "$out/parents" --workers 4 > "$out/lineage.json"
for trial in learning dream stop semester
do
    python "scripts/trial_${trial}11ac.py" "$out/parents" --workers 4 > "$out/$trial.json"
done
python scripts/check_routes11ac.py "$out/parents" --workers 4 > "$out/routes.json"
python tests/audit11ac.py "$out"
```

Die [nächste Lehrphase](PT11AD_TEACHING.md) ist ein Vorschlag. Das zentrale Prüfkriterium ist, ob der Schüler bei späteren fremden Beziehungen mit weniger Hilfe auskommt und seine früheren Fähigkeiten weiterhin sicher anwendet.
