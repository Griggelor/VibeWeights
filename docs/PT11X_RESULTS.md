# PT11X · Wann braucht der Lernende eine neue Methode?

22. Dezember 2026 · [Ausgangspunkt PT11W](PT11W_RESULTS.md) · [Sechs Arbeitsaufträge](https://github.com/Griggelor/VibeWeights/blob/11759c50c4fbdcdbf7517576c1ca1f7219da5940/docs/ACTIVE_ROADMAP.md) · [Vorabplan](PT11X_PLAN.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Der Lernende kann eine Lücke bemerken, privat neue Gewichte aufbauen und später zu ihnen zurückkehren.** Im Kurs mit 24 Lektionen wächst der Bestand von zwei bekannten Ausgängen um insgesamt 70 Lernwege über 32 Linien. In 168 weiteren Lektionen verwendet der Lernende einen zuvor hinzugekommenen Weg erneut. Bei gleicher Zahl an Antworten gewinnt die freie Wahl auf jeder Linie gegen das Hinzufügen jeweils eines ganzen Experten. Ein kleiner neuer Ausgang allein erreicht praktisch dasselbe Ergebnis wie die freie Wahl. Die nächste Frage ist, woran sich erkennen lässt, wann die bisherigen inneren Merkmale wirklich nicht mehr ausreichen.

**Die stärkste Grenze liegt vor dem Lernen.** Bei einer unauffällig angehobenen Untergrenze meldet die Wahl nach größtem Prognoseabstand in 256 Episoden keine einzige Lücke. Im fortlaufenden Kurs löst dieselbe Fragewahl bei dieser Wirkung nie zusätzlichen Unterricht aus. Auch beliebig viel freier Speicher würde hier allein nicht helfen.

**Gemeinsame Methoden bleiben widerrufbar.** Der Lernende ermittelt im separaten Versuch eine passende Verschiebungsrichtung und verwirft sie bei einer absoluten Zielmarke. Geteilte Gewichte sparen in einer anderen Prüfung 23,73 Prozent aktiven Parameterspeicher. Dabei gehen 39 früher gelöste schwierige Paare verloren. Alle Originale bleiben verfügbar. Es gibt keine automatische Übernahme in den Weltbildkern.

## Was hier als Lernen zählt

Die simulierte Welt hat sieben Eingaben. Wenn die Quelle die Aktivierungsschwelle erreicht, verändert sich ein Ausgangswert um einen gerichteten Schritt. Floor begrenzt das Ergebnis nach unten, Mirror spiegelt oberhalb der Grenze, Bounce unterhalb. Reverse kehrt das Vorzeichen um, Double verdoppelt den Schritt, Raised hebt die Untergrenze um fünf an. Classic führt den einfachen Schritt aus, Plus addiert zusätzlich den Überschuss der Quelle über die Schwelle. Eine Anwendung zählt, wenn sowohl Aktivierung als auch Zielerreichung stimmen. Ein Trennpaar fordert das für beide Fälle mit gegensätzlichem Zielergebnis.

Die ersten drei Fragen verwenden den rekonstruierten [PT11W-Schüler](../scripts/trial_method11w.py) mit zwei Ausgängen, zwei versteckten Schichten der Breite 48 und der damaligen Projektion. Aktivierung und Ziel sind im Vortraining binär beaufsichtigt. Der Name der Wirkung bleibt beim Simulator. Die Versuche zur selbst gesuchten Beziehung, zur gemeinsamen Nutzung und zur Übungszeit laufen getrennt. Es gibt noch keinen einzelnen Schüler mit allen Fähigkeiten und keinen freien Sprachunterricht.

Je 16 [Linien](evidence/pt11/lineage11x.json) aus PT11W (7521–7536) und neue Linien (8521–8536 mit Wurzeln 8101–8116). Innerhalb einer Linie vergleichen wir dieselben Aufgaben. Ein wiederholter Vorteil verlangt in **jeder** Gruppe eine positive Summe der Differenzen und mindestens neun strikte Siege. Gleichstände zählen separat. Das ist eine beschreibende Regel. Gemeinsame Generatoren, mehrere Vergleiche und nachträgliche Kontrollen begrenzen die Aussagekraft. Die einzelnen Fälle sind keine unabhängigen Wiederholungen.

## 1 und 2 · Wissenslücken erkennen und eigene Vermutungen widerlegen

[Fragewahl](../src/vibeweights/inquiry11x.py) · [Versuch](../scripts/trial_gap11x.py) · [Rohdaten](evidence/pt11/gap11x.json)

Pro Linie acht Episoden je Wirkung in zufälliger Reihenfolge. Bei Mix wechselt das Gesetz für jeden Fall verdeckt zwischen Floor und Mirror. Aus 128 Angeboten werden zwölf Fragen ausgewählt. Die Wahl nach Abstand (distance) bevorzugt möglichst verschiedene Vorhersagen. Die gemischte Wahl (challenge) reserviert vier dafür, bis zu sechs weitere für riskante Übereinstimmungen und füllt zufällig auf. Sie spiegelt dazu einzelne Eingabewerte innerhalb ihres beobachteten Bereichs und prüft die Empfindlichkeit der Prognosen. Die Alternativen dienen nur der Fragewahl. Die Auswahl und die binären Vorhersagen werden vor der Antwort festgehalten. Bei random sind alle Fragen zufällig.

Beispiel aus Linie 7521 mit Quelle 9, Schwelle 10, Wert 16, Richtung −1, Schritt 5, Grenze 14 und Ziel 16. Beide Ausgänge verneinen das Ziel. Da die Schwelle verfehlt wird, bleibt der Wert 16 und die richtige Antwort ist Ja. Diese Gegenprobe zeigt einen gemeinsamen Fehler. Sie identifiziert für sich allein noch kein neues Gesetz.

Der Ausgang mit dem kleinsten mittleren quadratischen Prognosefehler gewinnt. Wenn jeder mindestens drei Fehler macht, enthält sich der Schüler für die Episode. Je Wahl und Bedingung 18.432 Fragen. Bei clean alle beantwortet. Bei fallible fehlt Antwort vier und Antwort acht ist umgekehrt, also 16.896 erhaltene Antworten. Nach dem Entzug der dritten und achten Beobachtung ändern sich über beide Bedingungen und alle Verfahren 1.303 von 9.216 Entscheidungen über Ausgang oder Enthaltung.

| Quelle | Wahl | Fehlalarm | Raised | Reverse | Double | Mix | Lücken | Gemeinsame Fehler | Treffer | Erzwungen |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| clean | random | 1 | 13 | 76 | 42 | 17 | 148 | 790 | 79.744 | 87.666 |
| clean | distance | 0 | 0 | 220 | 165 | 243 | 628 | 0 | 54.520 | 88.172 |
| clean | challenge | 29 | 42 | 235 | 52 | 97 | 426 | 2.123 | 63.489 | 88.201 |
| fallible | random | 14 | 36 | 96 | 74 | 41 | 247 | 790 | 72.890 | 87.018 |
| fallible | distance | 1 | 0 | 222 | 180 | 237 | 639 | 0 | 53.827 | 88.201 |
| fallible | challenge | 91 | 78 | 223 | 89 | 119 | 509 | 2.123 | 54.962 | 88.201 |

Fehlalarm zählt Enthaltungen in 512 bekannten Episoden. Lücken summiert die vier weiteren Spalten mit je 256 Episoden. Eine veränderte Wirkung gilt in diesem Versuch als neu, auch wenn ein altes Verfahren viele Fälle richtig löst. Gemeinsame Fehler zählt übereinstimmende falsche Prognosen in den zwölf Anfragen anhand der unverfälschten Simulatorwerte. Treffer zählt richtige Anwendungen auf je 64 frischen Fällen, insgesamt 98.304. Eine Enthaltung erzielt null Treffer. Erzwungen bewertet denselben Ausgang auch bei Enthaltung. Der Vergleich gibt Fehlantworten keine eigene Strafe.

Die gemischte Wahl entdeckt bei sauberen Antworten 42 Fälle von Raised, übersieht 214 und meldet 29 Fehlalarme. Nach der Wertung erkannte Lücken abzüglich zweifacher Fehlalarme schlägt sie Zufall in beiden Gruppen, mit und ohne Störungen. Die reine Abstandsfrage liegt insgesamt höher, besonders bei Mix und Double. Die fehlerhafte Quelle kann die Zahl vermeintlich erkannter Lücken sogar erhöhen. Das belegt keine bessere Diagnose.

## 3 · Privates Wachstum und Wiederverwendung

[Versuchsplan nach der Lückenmessung](PT11X_GROWTH.md) · [Lernwege](../src/vibeweights/growth11x.py) · [Kurs](../scripts/trial_growth11x.py) · [Rohdaten](evidence/pt11/growth11x.json)

Vier Runden mit je sechs unterschiedlich angeordneten Wirkungen, durchgehend derselbe private Bestand pro Linie und Verfahren. Nach zwölf sauberen Antworten kann eine Lücke 128 Lernbeispiele und 64 zusätzliche Auswahlfälle auslösen. Im Kurs muss der Lernende anschließend immer einen Weg anwenden. Vor Einsicht in die Auswahlantworten stehen die Kandidaten und ihre Prognosen fest. Nur eine Verbesserung des mittleren quadratischen Fehlers um mehr als 0,005 gegenüber dem besten bisherigen Ausgang führt bei freier Wahl zu einem neuen Eintrag.

- Weiterüben kalibriert die Wahrscheinlichkeit eines vorhandenen Wegs privat neu. Ein neuer Ausgang lernt auf den 48 eingefrorenen Merkmalen der zweiten versteckten Schicht. Beide verwenden eine regularisierte logistische Regression mit acht Newton-Schritten.
- Private Verbindungen erhalten normalisierte Rohdaten und die erlernten Merkmale. Ein eigener Experte erhält nur normalisierte Rohdaten. Beide trainieren zwei versteckte Schichten mit Breite 16 bzw. 32 für 48 Adam-Schritte mit je 32 Fällen. Sie lernen beide binären Werte. Für den Vergleich wird nur ihre Zielprognose verwendet. Die Aktivierung stammt für alle Wege weiterhin vom eingefrorenen Schüler.
- Der Bestand kann weitere Einträge aufnehmen. Die verfügbaren Bauformen, die Schwelle zur Erweiterung und die Zahl der Fragen sind von uns vorgegeben. Einträge bleiben abrufbar, auch wenn sich die spätere Auswahl verschlechtert.

| Weg | Anwendung | Antworten | Kandidaten | Zuwachs | Zusatzbytes | Bekannt | Neu | Paare |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| static | 44.559 | 9.216 | 0 | 0 | 0 | 1.681 | 1.226 | 2.907 |
| fixed | 42.097 | 156.672 | 768 | 768 | 8.773.632 | 1.512 | 1.034 | 2.546 |
| always | 46.557 | 156.672 | 3.072 | 257 | 749.168 | 1.562 | 1.603 | 3.165 |
| challenge | 45.236 | 22.656 | 280 | 58 | 128.728 | 1.645 | 1.378 | 3.023 |
| distance | 46.012 | 23.808 | 304 | 70 | 171.416 | 1.681 | 1.678 | 3.359 |
| output | 46.014 | 23.808 | 76 | 76 | 29.792 | 1.681 | 1.708 | 3.389 |
| private | 45.987 | 23.808 | 76 | 76 | 751.488 | 1.681 | 1.577 | 3.258 |
| expert | 45.172 | 23.808 | 76 | 76 | 868.224 | 1.681 | 1.238 | 2.919 |

Anwendung zählt je 64 neue Fälle pro Lektion, insgesamt 49.152. Antworten zählt bezahlte Unterrichtsfälle einschließlich Auswahl. Hinzu kommen für jedes Verfahren 2.304 Hinweise zur Abschlusswahl, zwölf je Wirkung und Linie. Die Abschlussprüfung umfasst 2.048 bekannte und 4.096 neue Trennpaare. Hier ändert sich bei aktiver Wirkung nur Grenze oder Schrittweite. Zuwachs zählt gespeicherte Wege, Zusatzbytes deren Parameter und Normierungswerte über 32 Linien ohne Stammnetz, Optimierer, Verlauf und Verwaltungsdaten. Die Zahl trainierter Kandidaten enthält auch verworfene Versuche.

| Weg | Floor | Mirror | Raised | Reverse | Double | Bounce |
|:--|--:|--:|--:|--:|--:|--:|
| static | 817 | 864 | 502 | 24 | 115 | 585 |
| fixed | 671 | 841 | 426 | 53 | 85 | 470 |
| always | 722 | 840 | 547 | 277 | 217 | 562 |
| challenge | 781 | 864 | 442 | 258 | 117 | 561 |
| distance | 817 | 864 | 502 | 261 | 330 | 585 |
| output | 817 | 864 | 502 | 293 | 328 | 585 |
| private | 817 | 864 | 502 | 238 | 271 | 566 |
| expert | 817 | 864 | 502 | 76 | 75 | 585 |

Je Wirkung 1.024 Paare. Die ersten fünf Zeilen sind die Kursmessung. Static belässt es bei den ursprünglichen Ausgängen. Fixed erzwingt in jeder Lektion einen neuen Experten und dessen unmittelbaren Einsatz. Always erprobt in jeder Lektion alle vier Alternativen. Diese drei verwenden die gemischte Fragewahl. Challenge und distance erproben die vier Alternativen bei diagnostizierter Lücke. Challenge schlägt static um 298 und 379 Fälle mit jeweils 14 Siegen, verliert aber gegen always und distance. Gegenüber static gehen mit challenge bei bekannten Trennpaaren 37 einzelne Erfolge verloren und einer kommt hinzu. Bei distance bleiben alle bekannten Erfolge erhalten.

Distance kauft 41 Blöcke für Reverse und 35 für Double. Es entstehen 55 Ausgänge, 14 Wege mit privaten Verbindungen und ein eigener Experte. Sechsmal wird trotz Zusatzunterricht kein neuer Weg übernommen. Challenge übernimmt 47 Ausgänge, zehn private Wege und einen eigenen Experten. Erst always übernimmt auch eine Nachkalibrierung. Die 452 zusätzlichen Abschlusspaare von distance gegenüber static entfallen vollständig auf Reverse und Double. Auf Raised und Bounce wird durch die Abstandsfragen im ganzen Kurs kein einziger Unterrichtsblock gekauft.

### Gleiche Antwortkosten und freie Wahl früherer Stände

[Nachträglicher Kontrollplan](PT11X_CONTROL.md) · [Ausführung](../scripts/trial_control11x.py) · [Daten](evidence/pt11/control11x.json)

Die letzten drei Tabellenzeilen übernehmen ausschließlich die 76 Kaufzeitpunkte von distance. Jeder Weg wählt seine zwölf Hinweise selbst und erhält bei Kauf dieselben 192 weiteren Fälle. Je Kauf kommt ein Ausgang (output), ein privater Weg (private) oder ein eigener Experte (expert) hinzu. Alle früheren Wege dürfen gewinnen. Die Kontrolle wählt nach kleinstem Fehler ohne Mindestvorsprung. Damit unterscheiden sich neben der Kandidatenzahl auch die Regeln für die Aufnahme. Der vorgegebene Kaufplan ist keine selbst gelernte Leistung der Kontrollen.

Distance gewinnt gegen expert mit 400 und 440 Treffern Vorsprung und je 16 Siegen. Gegen private nur acht Siege je Gruppe. Gegen output betragen die Differenzen +10 und −12 bei fünf und drei Siegen sowie neun und sieben Gleichständen. Output spart 141.624 zusätzliche Bytes und 228 Kandidatentrainings gegenüber distance. Es gibt keinen Beleg dafür, dass ein kleiner Ausgang auch bei einer völlig fremden Darstellung genügt. Die Zusatzkontrolle ist durch die Hauptmessung veranlasst und benutzt dieselben Linien.

### Was bringt das Lernen bei gleicher Fragepolitik?

Zusätzliche lokale Diagnose nach den sechs Versuchen. Mit eingefrorenem Bestand und Abstandsfragen ergeben sich 22.272 und 22.315 richtige Anwendungen. Die Erweiterung gewinnt 697 bzw. 728 in jeweils allen 16 Linien. Der Unterschied von 1.425 enthält auch den Effekt, dass neue Wege die später gestellten Fragen verändern. Er beruht auf zusätzlichem Unterricht. Die exakten Fragen und das Budget sind hier also nicht gleich.

## 4 · Eine gemeinsame Beziehung finden und ihren Geltungsbereich prüfen

[Verfahren](../src/vibeweights/invariance11x.py) · [Versuch](../scripts/trial_invariance11x.py) · [Rohdaten](evidence/pt11/invariance11x.json)

Welche Eingabegrößen lassen sich gemeinsam verschieben, ohne die Entscheidung zu verändern? Aus 1.024 unpaarigen Beispielen sucht der Lernende ohne Zielwerte unter 63 nichtleeren Teilmengen der sechs mehrwertigen Koordinaten. Er bevorzugt Größen mit ähnlicher mittlerer Lage. Alle 32 Linien wählen Quelle, Schwelle, Wert, Grenze und Ziel. Vorzeichen und Schrittweite bleiben gleich. Für jede Wirkung lernt ein eigenes Netz. Die Ermittlung der Wirkung aus Hinweisen wird hier getrennt gehalten.

Ein 32 Schritte vortrainiertes Netz wählt unter 64 möglichen Gegenproben 32 mit besonders unsicherem Ziel. Für beide Seiten einer Änderung um +5 werden Vorhersagen festgehalten und danach beide Antworten eingeholt. Bereits ein abweichendes Ergebnis bei Ziel oder Aktivierung verwirft die Vermutung. Proposed und random kosten zusammen 384 zusätzliche beschriftete Fälle je Linie für drei Wirkungen. Die eigentliche Ausbildung verwendet je 128 Schritte zu 64 Fällen mit zwei versteckten Schichten der Breite 24. Bei Annahme wird die Richtung herausprojiziert, bei Ablehnung auf Rohdaten trainiert. Die Eingangsabbildung geht anschließend in die erste Gewichtsschicht ein.

| Eingang | Ursprung | ± Floor | ± Mirror | ± Anker | ± gesamt | Paare 0 | Paare ± | Grenze Anker 0 |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| raw | 21.849 | 11.759 | 11.487 | 14.695 | 37.941 | 1.317 | 779 | 2.904 |
| supplied | 21.632 | 14.742 | 14.566 | 8.120 | 37.428 | 1.517 | 3.034 | 2.599 |
| random | 21.854 | 11.811 | 11.487 | 14.754 | 38.052 | 1.322 | 780 | 2.906 |
| proposed | 22.007 | 14.742 | 14.566 | 14.695 | 44.003 | 1.517 | 3.034 | 2.904 |

Ursprung zählt 24.576 gewöhnliche Fälle. Jede Spalte mit ± für eine Wirkung zählt 16.384 Fälle bei Verschiebungen um +31 und −31. Die korrekten Antworten werden jedes Mal neu berechnet. Paare zählt vollständige Floor- und Mirror-Paare, 4.096 am Ursprung und 8.192 verschoben. Die Ankergrenze prüft 4.096 einzelne Fälle nahe der festen Marke 14 am Ursprung.

Die selbst gewählte Richtung besteht alle Gegenproben für Floor und Mirror und scheitert in allen 32 Linien bei der absoluten Zielmarke. Zufällig gewählte Richtungen werden in zwei, null bzw. drei Linien angenommen. Auf den verschobenen Fällen gewinnt die eigene Wahl gegen Rohdaten um 6.062, gegen Zufall um 5.951 und gegen die starr vorgegebene Projektion um 6.575 Fälle, jeweils in allen Linien. **Der gesamte Vorsprung gegenüber der vorgegebenen Projektion stammt aus deren Ablehnung beim Anker.** Bei Floor und Mirror sind die Projektionen gleich. Die Form einer Verschiebung, die Rangregel und das Herausprojizieren sind konstruiert. Die Mittelwerte verraten in dieser Welt viel über die Rollen der Größen. Das Ergebnis belegt noch keine freie Entdeckung allgemeiner Symmetrien.

## 5 · Kompetenzerhalt beim Teilen und bei der Rückkehr

[Verfahren](../src/vibeweights/retention11x.py) · [Versuch](../scripts/trial_retention11x.py) · [Rohdaten](evidence/pt11/retention11x.json)

Nach dem rekonstruierten PT11R-Kurs entstehen acht private Zweige in zwei Runden Classic, Plus, Floor und Mirror. Jeweils 32 Hinweise, 96 Lernfälle für acht Schritte und 48 Kontrollfälle. Nach jeder Lektion prüfen wir die gemeinsame Nutzung in fünf Gewichtsgruppen und stellen bei verlorenen internen Erfolgen die betroffenen Wege wieder her. Nach sechs Lektionen lernen die beiden folgenden Zweige tatsächlich von diesem geteilten Stand. Die gespeicherten Masken zeigen für jeden Zweig die korrekten gewöhnlichen Antworten und die Wahl vor und nach dem Teilen. Über alle 256 Zwischenstände werden 524 zunächst verlorene interne Erfolge wiederhergestellt. Das sind wiederholte Prüfungen, keine 524 verschiedenen Aufgaben.

Für die spätere Rückkehr wählt recovery anhand der Hinweise der letzten zwei Lektionen schrittweise ganze Experten mit geringem Prognosefehler. So viele, wie in den Platz der geteilten Parameter passen. Random wählt gleich viele zufällig. Die seltenen Abschlusspaare werden erst danach erzeugt. Für die endgültige Wahl des Experten stehen je Wirkung 64 neue Hinweise zur Verfügung.

| Stand | Aktive Bytes | Trennpaare | Verloren | Gewonnen | Classic | Plus | Bounce |
|:--|--:|--:|--:|--:|--:|--:|--:|
| full | 3.453.696 | 127 | 0 | 0 | 905 | 873 | 816 |
| shared | 2.634.064 | 105 | 39 | 17 | 916 | 872 | 810 |
| recovery | 2.470.352 | 109 | 44 | 26 | 913 | 868 | 825 |
| random | 2.470.352 | 109 | 42 | 24 | 912 | 858 | 814 |

Trennpaare umfasst 2.048 verdeckte Floor- und Mirror-Paare. Gewinne und Verluste zählen einzelne Paare gegenüber dem vollständigen Bestand. Die letzten drei Spalten umfassen jeweils 1.024 Verschiebungspaare. Beim Teilen sinken die aktiven Parameterbytes um 23,73 Prozent, zuzüglich 180 Indexbytes je Linie. Die vollständigen neun Originale kosten separat 107.928 Parameterbytes je Linie als Rückkehrarchiv. Dies ist eine Bilanz aktiver Gewichte, keine Messung des insgesamt belegten Arbeitsspeichers.

Die gezielte Rückkehr verliert gegenüber Zufall zwei Paare in der ersten Gruppe und gewinnt zwei in der zweiten. Sie verliert 18 gegenüber dem vollen Bestand. Auch auf den internen gewöhnlichen Aufgaben gehen beim Wechsel vom geteilten Bestand zur begrenzten Auswahl 121 Erfolge verloren und 36 kommen hinzu. Diese Rückkehr ist ein geprüfter Kandidat. Eine automatische Ersetzung wäre mit dem Kompetenzerhalt unvereinbar. Auch der volle Bestand löst nur 127 von 2.048 schwierigen Paaren. Architektur, Vortraining und Aufgaben unterscheiden sich vom Wachstumsversuch.

## 6 · Übungszeit über 64 Unterrichtsblöcke verteilen

[Zeitregeln](../src/vibeweights/time11x.py) · [Versuch](../scripts/trial_time11x.py) · [Zusatzkontrollen](PT11X_TIME.md) · [Rohdaten](evidence/pt11/time11x.json)

Auf acht Blöcke Classic folgen 24 Plus, 16 Floor und acht Bounce in gemischter Reihenfolge. Zum Schluss acht weitere Classic. Jeder Weg erhält 64 Wachschritte, 64 Übungsschritte und 64 Kontrollen zu je 16 Fällen. Die Übungen greifen zyklisch auf das bis dahin vorhandene Material zu. Repeat wiederholt stattdessen immer die aktuelle Lektion. Uniform übt einmal pro Block, cyclic viermal in jedem vierten Block. Random wählt zufällig null bis zwei Übungen, begrenzt durch das Restbudget. Adaptive nimmt je nach letztem beobachtetem Fehler null, eine oder zwei, mit Schwellen von 15 und 35 Prozent. Für alle gelten höchstens vier Schritte je Block und ein vollständig zu verbrauchendes Budget.

| Übung | Letztes Viertel | Gelernt vor | Gelernt Ende | Classic vor | Classic Ende | Neu | Transfer |
|:--|--:|--:|--:|--:|--:|--:|--:|
| repeat | 512 | 3.605 | 3.870 | 911 | 971 | 3.642 | 3.697 |
| uniform | 512 | 3.623 | 3.868 | 914 | 970 | 3.653 | 3.693 |
| cyclic | 512 | 3.634 | 3.842 | 916 | 960 | 3.691 | 3.706 |
| random | 549 | 3.629 | 3.818 | 913 | 950 | 3.702 | 3.698 |
| adaptive | 1.675 | 3.631 | 3.829 | 921 | 955 | 3.732 | 3.713 |
| late | 2.048 | 3.643 | 3.872 | 917 | 965 | 3.702 | 3.738 |
| paced | 454 | 3.656 | 3.806 | 919 | 947 | 3.717 | 3.713 |

Letztes Viertel zählt Übungen von insgesamt 2.048. Gelernt prüft 4.096 tatsächlich unterrichtete Classic-Fälle vor der Wiederaufnahme und am Kursende. Classic prüft zu denselben Zeitpunkten dieselben 1.024 neuen Classic-Fälle. Neu umfasst 4.096 gewöhnliche neue Fälle aller vier Wirkungen einschließlich Classic am Ende. Transfer zählt 4.096 Einzelfälle aus Verschiebungspaaren. Vor dem Kurs schafft der Ausgangsstand 3.633 gewöhnliche und 3.735 Transferfälle.

Weil adaptive im letzten Viertel 1.675 Übungen und in den letzten acht Blöcken immer die Höchstzahl verbraucht, folgen zwei weitere Kontrollen auf denselben Linien. Late übt ausschließlich im letzten Viertel. Paced passt die verbleibende Rate um einen Schritt an, wenn der letzte Fehler mehr als vier Prozentpunkte vom früheren Mittel abweicht. Die Zeitwahl ist eine Regel auf beobachteten Fehlern, kein gelerntes Zeitmodell.

Auf neuen gewöhnlichen Fällen gewinnt adaptive gegenüber uniform in beiden Gruppen mit je elf Siegen. Paced schafft dort 13 und zwölf Siege. Gegen cyclic erreicht adaptive nur je acht Siege. Late löst 25 Transferfälle mehr als adaptive. Der Vorteil einer selbst gewählten Traumzeit gegenüber zyklischem Üben bleibt offen. Beim Wiedererkennen früher gelehrter Fälle ist der Stand mit den meisten neuen Treffern ebenfalls nicht führend.

## Schutz, Kosten und Wiederholung

[Herkunft](../scripts/lineage11x.py) · [Prüfungen](../tests/audit11x.py) · [Laufzeiten](evidence/pt11/timing11x.json) · [Workflow](../.github/workflows/pt11x.yml) · [566 Tests und Reproduktion](https://github.com/Griggelor/VibeWeights/actions/runs/51044765777) · [Journal](DEVELOPMENT_LOG.md)

Je Versuch und Linie kontrolliert der Host die unveränderten Eltern und Herkunftsdaten, 1.024 Entscheidungen des Weltbildkerns und 256 private Antworten. Die sechs Versuche wiederholen dieselben Schutzfälle pro Linie. Es gibt weder ein Schreiben in die Eltern noch eine Freigabe privater Varianten. Geprüft werden ausgewählte Neustart- und Entzugspfade, keine Garantie für beliebige Eingriffe.

- In der Frageprüfung wird das Antwortjournal wieder aufgenommen und um zwei Hinweise gekürzt. Im gemischten Wachstumskurs entfernen wir die erste übernommene Erweiterungslektion und berechnen alle davon abhängigen Entscheidungen neu. Die Gewichte ändern sich in allen 32 Linien, außerdem 43 spätere Aktionen und 665 Belege. Ein Neustart nach zwölf Lektionen und der Neuaufbau ohne die entzogene Lektion stimmen jeweils mit dem unabhängigen Durchlauf derselben Bedingung überein.
- In der Kontrolle mit festem Kaufplan prüfen wir den Ausgangsweg. Bei Entzug bleibt der historische Plan der weiteren Zahlungen fest. Die separate Diagnose unten prüft die tatsächliche Neuberechnung beim Abstandsverfahren. Dort ändern sich in allen Linien die Gewichte, dazu 44 spätere Aktionen und 677 Belege.
- Der Entzug der Richtung im Floor-Versuch führt wieder zum Rohdatenmodell. Beim Teilen wird ab einem Zwischenstand nach drei Lektionen die fünfte ausgelassen und die Expertenwahl neu aufgebaut. Bei der adaptiven Übungszeit wird ab Blockindex 32 neu gestartet und Blockindex 40 aus Unterricht und Wiederholung entfernt. Die neu berechneten Stände stimmen mit dem jeweiligen frischen Aufbau überein.
- Linux-CPU, Python 3.12, NumPy 2.3.5, sechs Prozesse mit je einem BLAS-Thread. Laufzeit in Sekunden für Herkunft 46,08, Fragewahl 15,77, Wachstum 58,04, Kontrollkurs 32,51, Beziehungen 24,32, Teilen 41,38 und Übungszeit 42,73. Höchster gemeldeter Einzelprozesswert der sechs Versuche 46.992 KiB. Zeitmessungen umfassen auch Vorbereitungen und Kontrollen, schwanken mit der Auslastung und sind von den reproduzierbaren Entscheidungen getrennt. Keine Messung am physischen Windows-Gerät mit Strix Halo.

### Reproduktion ab Repository-Wurzel

Python 3.12 mit NumPy 2.3.5 in einer eigenen Umgebung. Das Skript benötigt ein neues Elternverzeichnis. Die ergänzende Kontrolle liest den protokollierten Kaufplan. Der Audit vergleicht ihn mit dem neu berechneten Wachstumskurs. Ganzzahlen, Masken und Belege müssen exakt stimmen, Fließkommazahlen bis auf 0,00001. Lokal waren auch die Dateien bytegleich.

~~~bash
set -eu
export PYTHONPATH="$PWD/src:$PWD/scripts" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m unittest discover -s tests -p 'test_*11*.py'
out=$(mktemp -d)
python scripts/lineage11x.py "$out/parents" --workers 4 > "$out/lineage.json"
cmp "$out/lineage.json" docs/evidence/pt11/lineage11x.json
for trial in gap growth invariance retention time control; do
  python "scripts/trial_${trial}11x.py" "$out/parents" --workers 4 > "$out/$trial.json"
done
python tests/audit11x.py "$out"
~~~

<details>
<summary>Zusätzliche lokale Diagnose mit eingefrorenem Bestand und Quellenentzug</summary>

Als replay.py im obigen Ausgabeverzeichnis speichern und dort mit denselben Umgebungsvariablen ausführen. Die Ausgabe je Gruppe nennt Treffer ohne Erweiterung, zusätzliche Treffer durch Wachstum, Linien mit geänderten Gewichten, geänderte Folgeaktionen und Belege sowie die Zahl strikter Siege. Dieser Zusatz ist separat vom GitHub-Prüflauf.

~~~python
from pathlib import Path
import json
from concurrent.futures import ProcessPoolExecutor
from trial_growth11x import (protected, train, prepare, curriculum, digest, study,
                             verify, ask, hits, batch, Repertoire)
from lineage11x import SEEDS, DATA

def run(seed):
    source = json.loads((DATA/'growth11x.json').read_text())['rows'][SEEDS.index(seed)]
    with protected(seed, Path('parents')) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        schedule = curriculum(seed)
        args = seed, base, schedule, 'distance', digest([seed, proof['parent'], schedule, base.state()])
        rep, events = study(*args)
        assert events == source['arms']['distance']['events']
        audit = verify(args, rep, events)
        frozen = Repertoire(base)
        control = 0
        for j, world in enumerate(schedule):
            key = f'x/grow/{seed}/{j}'
            ix, _, _ = ask(frozen, key+'/request', world, [seed, j], 'distance')
            control += int(hits(frozen, ix, batch(key+'/later', world, 'shift', 64)).sum())
        return (control, sum(e['hits'] for e in events)-control, int(audit['changed_weights']),
                audit['changed_actions'], audit['changed_receipts'])
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool:
        rows = list(pool.map(run, SEEDS))
    for group in (rows[:16], rows[16:]):
        print([sum(col) for col in zip(*group)], sum(r[1] > 0 for r in group))
~~~

~~~text
[22272, 697, 16, 25, 335] 16
[22315, 728, 16, 19, 342] 16
~~~

</details>
