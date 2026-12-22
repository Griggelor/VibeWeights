# PT11Y · Wenn zwei Fälle im Netz gleich aussehen

22. Dezember 2026 · [PT11X](PT11X_RESULTS.md) · [Sechs Arbeitsaufträge](https://github.com/Griggelor/VibeWeights/blob/2aa3a7a42311a80037f323fd476c6e1a1b6f28a4/docs/ACTIVE_ROADMAP.md) · [Vorabplan](PT11Y_PLAN.md) · [Zusatzprüfung](PT11Y_ABLATION.md) · [Roadmap](ACTIVE_ROADMAP.md)

**Eine neue Fähigkeit kann eine Information brauchen, die die bisherige Darstellung verwirft.** Der Schüler aus PT11W hat gelernt, mit relativen Abständen zu arbeiten. Seine Eingangsprojektion entfernt eine gemeinsame Verschiebung. Für ein festes Ziel von 14 ist das ein Problem. Auf 3.731 frischen Paaren, bei denen genau diese Verschiebung die richtige Antwort umkehrt, schafft ein neuer Ausgang auf den alten Merkmalen kein einziges vollständiges Paar. Ein privat trainiertes Netz mit zusätzlichem Zugriff auf die Rohdaten schafft 3.493.

**Im Kurs wählt der Lernende zwischen kleinen und größeren Änderungen.** Über 32 Linien mit je 48 Lektionen entstehen 83 zusätzliche Wege. In 451 späteren Lektionen verwendet der Schüler einen zuvor ergänzten Weg erneut. Gegenüber ausschließlich kleinen Ausgängen gewinnt er bei gleicher Zahl von Unterrichtsfällen 1.825 gewöhnliche Anwendungen und 6.655 Übertragungen. Der Transfervorteil konzentriert sich vollständig auf die feste Zielmarke. Bei den anderen Wirkungen zusammen verliert er 404 Treffer.

**Die Gegenprobe korrigiert die naheliegende Erklärung.** Alle 36 Erweiterungen jenseits eines kleinen Ausgangs entstehen bei der absoluten Zielmarke. Schalten wir das ausdrückliche Widerspruchssignal ab, bleiben dennoch alle Entscheidungen gleich. Der Anpassungsfehler des kleinen Ausgangs reicht hier bereits aus, um die größere Suche auszulösen. Die Fähigkeit, einen solchen Widerspruch zu messen, ist nachgewiesen. Sein zusätzlicher Nutzen für die Entscheidung bleibt offen.

**Bei der Rückkehr liegt die größte Schwierigkeit in der Wahl des Wegs.** Mit der ursprünglichen Wahl steigt die Punktzahl auf den beiden frühen Fächern von 3.968 auf 3.974. Bei erneuter Wahl fällt sie auf 3.914. Die privaten Änderungen bleiben deshalb Kandidaten. Der Weltbildkern und sämtliche geschützten Eltern bleiben unverändert.

## Was miteinander verglichen wird

Die sieben Eingaben sind Quelle, Aktivierungsschwelle, Ausgangswert, Vorzeichen, Schrittweite, Grenze und Ziel. Bei aktiver Quelle verändert sich der Ausgangswert. Floor begrenzt nach unten, Mirror spiegelt oberhalb der Grenze und Bounce unterhalb. Raised verschiebt die Untergrenze um fünf. Reverse kehrt das Vorzeichen um, Double verdoppelt den Schritt. Anchor vergleicht den Wert nach dem einfachen Schritt mit der festen Marke 14. Bei allen anderen Wirkungen steht das Ziel in der Eingabe. Eine Anwendung erfordert richtige Aktivierung und Zielentscheidung. Für ein vollständiges Paar müssen beide Fälle stimmen.

Die [Herkunft](evidence/pt11/lineage11y.json) umfasst 16 rekonstruierte Linien aus PT11X (8521–8536) und 16 neue Linien (9521–9536 mit Wurzeln 9101–9116). Verglichen wird innerhalb derselben Linie. Ein wiederholter Vorteil verlangt in jeder Gruppe eine positive Summe der Differenzen und mindestens neun strikte Siege. Gleichstände zählen getrennt. Das ist eine beschreibende Regel, kein Signifikanztest. Die Linien teilen Aufgabengeneratoren und einen vorgegebenen Versuchsraum.

Fragewahl, Erweiterung, erneuter Einsatz und Übungszeit laufen im Hauptkurs am selben privaten Lernenden. Die Untersuchungen zu den Eingaberegeln und zur gemeinsamen Nutzung von Gewichten verwenden eigene Versuchswege. Das Netz erfindet die Bauformen bisher nicht selbst. Die Anzahl zusätzlicher Wege kann wachsen. Probeantworten kommen ausschließlich aus lokalen Simulatoren. Allgemeiner Sprachunterricht, ein freies Weltverständnis und eine sichere Versetzung zu PT12 sind damit noch offen.

## 1 · Deckt Einigkeit gemeinsame Irrtümer auf?

[Fragewahl](../src/vibeweights/inquiry11y.py) · [Versuch](../scripts/trial_gap11y.py) · [Daten](evidence/pt11/gap11y.json)

Der rekonstruierte [PT11W-Schüler](../scripts/trial_method11w.py) beherrscht zwei bekannte Ausgänge für Floor und Mirror. In jeder von 48 Episoden je Linie wählt er zwölf Angebote aus 128. Bis zur Hälfte des Angebots entsteht durch Veränderung einer einzelnen Koordinate auf ein beobachtetes Extrem. Der Host hält die erzeugten Fälle innerhalb des Frageteils und schließt identische Angebote aus. Alle Verfahren sehen denselben Vorrat.

Die neue Wahl probe bevorzugt übereinstimmende Prognosen und dann möglichst großen Abstand zu den bereits gewählten Eingaben dieser Episode. Distance trennt die Ausgänge nach Prognoseabstand. Challenge mischt Abstand, riskante Übereinstimmung und Zufall nach PT11X. Random zieht zufällig. Kein Verfahren sieht die korrekte Wirkung. Die kleinste quadratische Abweichung entscheidet über den Ausgang. Bei mindestens drei Fehlern jedes Ausgangs enthält sich der Schüler. Bei Mix wechselt das Gesetz verdeckt für jeden einzelnen Fall.

| Quelle | Wahl | Fehlalarm | Raised | Reverse | Double | Mix | Lücken | Gemeinsame Fehler | Treffer | Erzwungen |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| clean | random | 0 | 10 | 76 | 34 | 15 | 135 | 705 | 80.416 | 87.529 |
| clean | distance | 0 | 0 | 216 | 173 | 244 | 633 | 0 | 54.129 | 88.205 |
| clean | challenge | 38 | 55 | 226 | 56 | 101 | 438 | 2.297 | 62.296 | 88.188 |
| clean | probe | 4 | 12 | 46 | 8 | 0 | 66 | 1.017 | 80.209 | 83.892 |
| fallible | random | 14 | 31 | 91 | 72 | 36 | 230 | 705 | 73.830 | 87.036 |
| fallible | distance | 0 | 0 | 216 | 188 | 240 | 644 | 0 | 53.543 | 88.116 |
| fallible | challenge | 120 | 88 | 233 | 82 | 130 | 533 | 2.297 | 51.895 | 88.114 |
| fallible | probe | 16 | 32 | 78 | 32 | 9 | 151 | 1.017 | 74.266 | 83.199 |

Je Zeile 512 bekannte Episoden und 1.024 weitere, je 256 für die vier einzeln aufgeführten Wirkungen. Fehlalarm zählt Enthaltungen bei bekannten Wirkungen. Lücken summiert Enthaltungen bei den übrigen. 18.432 Fragen je Zeile. Clean ergibt ebenso viele Antworten. Bei fallible fehlt Antwort vier und die achte ist umgekehrt, also 16.896 erhaltene Antworten. Gemeinsame Fehler zählt die in den Anfragen sichtbaren übereinstimmenden Fehlprognosen nach unverfälschter Simulatorwahrheit. Insgesamt liegen 7.634 solche Angebote vor. Treffer zählt spätere Anwendungen von 98.304 mit null Punkten für Enthaltung, Erzwungen bewertet denselben Ausgang auch bei Enthaltung.

Probe findet mehr gemeinsame Fehler als Zufall, bei sauberen Antworten aber nur 66 von 1.024 Lücken. Die Fehler verteilen sich zu dünn, um die Schwelle häufig zu überschreiten. Bei Raised übersieht probe 244 von 256 Episoden. Challenge übersieht 201, distance alle 256. Bei der vorab festgelegten Wertung Lücken abzüglich zweifacher Fehlalarme bleibt probe in beiden Antwortbedingungen hinter allen drei Kontrollen. Im Kurs kombinieren wir daher unterschiedliche Arten von Fragen. Die Wirkung dieser Kombination wird unten separat untersucht.

## 2 · Wo verliert die Darstellung eine wichtige Information?

[Suche und Lernwege](../src/vibeweights/features11y.py) · [Versuch](../scripts/trial_collision11y.py) · [Daten](evidence/pt11/collision11y.json)

Beispiel mit inaktiver Quelle. Wir erhöhen Quelle, Schwelle, Ausgangswert, Grenze und Ziel gemeinsam um zwölf. Der Wert geht dabei von 8 auf 20, das mitwandernde Ziel von 10 auf 22. In beiden Situationen liegt der Wert unter dem mitwandernden Ziel. Gegen die feste Marke 14 unterscheiden sich die richtigen Antworten. Die PT11W-Projektion entfernt genau diese gemeinsame Lageinformation.

Aus 64 durch Verschiebung um ±6 erzeugten Paaren sucht der Lernende ohne Zielwerte 16 disjunkte Paare mit Abstand über eins in standardisierten Rohdaten und möglichst identischen Merkmalen. Maximaler absoluter Unterschied pro Komponente der zweiten versteckten Schicht unter einem Milliardstel. Die zufällige Kontrolle wählt ebenfalls getrennte Eingaben. Die gezielte Suche findet 512 solche Paare, der Zufall drei. Bei Anchor widersprechen sich die bestätigten Ziele in 262 bzw. einem dieser Paare. Bei den vier relativen Wirkungen gibt es keinen solchen Widerspruch. Der Vorrat enthält bewusst zusammengehörende Gegenbeispiele. Das erleichtert die Suche.

Alle Alternativen lernen auf denselben 128 Fällen je Wirkung. Es gibt je 4.096 gewöhnliche Prüfungen pro Wirkung und je 4.096 neue Paare aus Verschiebungen um ±12. Wechselpaare zählt die 3.731 Anchor-Paare, bei denen das Ziel tatsächlich umschlägt. Relative Paare zählt alle 16.384 Paare der übrigen vier Wirkungen. In diesem Versuch vergleichen wir die Kandidaten direkt, ohne die spätere Auswahl zwischen ihnen.

| Typ | Floor | Mirror | Raised | Reverse | Anchor | Wechselpaare | Relative Paare |
|:--|--:|--:|--:|--:|--:|--:|--:|
| output | 3.815 | 3.854 | 3.811 | 3.777 | 3.278 | 0 | 15.206 |
| combine | 3.980 | 3.953 | 3.847 | 3.363 | 2.840 | 0 | 15.060 |
| bridge | 3.805 | 3.835 | 3.795 | 3.780 | 3.654 | 3.463 | 15.044 |
| private | 3.802 | 3.802 | 3.787 | 3.774 | 3.593 | 3.493 | 14.867 |
| expert | 3.505 | 3.326 | 3.469 | 3.673 | 3.650 | 3.455 | 13.466 |

- Output lernt eine regularisierte logistische Regression auf den 48 Merkmalen der zweiten versteckten Schicht und einem konstanten Eingang.
- Combine wählt den bislang besten Ausgang und dazu den Ausgang, dessen Prognosen am stärksten mit dem Restfehler zusammenhängen. Es lernt die Gewichtung beider Prognosen und ihres Produkts. Die ausgewählten Eltern können selbst frühere Erweiterungen sein.
- Bridge erhält zusätzlich die sieben normalisierten ursprünglichen Eingaben. Damit kann bereits ein kleiner linearer Ausgang auf neue Informationen zugreifen.
- Private lernt ein eigenes Netz mit den bisherigen Merkmalen und den ursprünglichen Eingaben. Expert lernt nur aus den ursprünglichen Eingaben. Beide verwenden zwei tanh-Schichten mit Breite 16 bzw. 32 und 48 Adam-Schritte mit je 32 Fällen. Die Netze trainieren auf beiden binären Werten. Bei der Anwendung bleibt die Aktivierungsentscheidung in allen Wegen beim alten Schüler.

Bridge, private und expert übertreffen output auf den Wechselpaaren in jeder Linie. Auf den relativen Paaren führt hingegen output. Die 3.463 erfolgreichen Wechselpaare von bridge zeigen, dass der Zugriff auf die fehlende Information bereits viel erklärt. Daraus folgt keine generelle Überlegenheit tieferer Netze.

## 3 und 6 · Wachstum, Wiederkehr und Übungszeit im selben Kurs

[Privater Schüler](../src/vibeweights/course11y.py) · [Kurs](../scripts/trial_course11y.py) · [Daten](evidence/pt11/course11y.json)

Vier Blöcke Floor und Mirror, acht gemischte Runden der anderen fünf Wirkungen und anschließend vier Blöcke der beiden ersten Fächer. Die Fachnamen bleiben beim Auswerter. Der Schüler erhält pro Block 128 Angebote mit verschobenen Varianten. Er sucht zwei Paare in der inneren Darstellung, stellt vier Fragen nach Prognoseabstand und vier zur Abdeckung übereinstimmender Fälle. Zwölf Antworten kosten in 1.536 Lektionen insgesamt 18.432 Fälle.

Der Hauptweg adaptive kauft weitere 128 Lern- und 64 Auswahlfälle, wenn jeder bisherige Ausgang mindestens drei falsche Antworten gibt. Bei 116 Käufen also insgesamt **40.704 Unterrichtsfälle**. Die aktiven Alternativen treffen ihre Prognosen vor den Auswahlantworten. Eine Erweiterung muss den besten bisherigen mittleren quadratischen Prognosefehler um mehr als 0,005 unterschreiten. Alle früheren Wege bleiben wählbar.

Der Schüler probiert zunächst output. Ist dessen mittlerer quadratischer Fehler auf dem Lernmaterial mindestens 0,055 oder zeigt ein fast identisches Paar unterschiedliche bestätigte Ziele, trainiert er auch die vier übrigen Alternativen. Diese Schwellen sind Versuchsparameter. Ein Widerspruch allein löst keinen Kauf aus. Die Kontrollwege übernehmen ausschließlich die Kaufzeitpunkte und wählen ihre zwölf Hinweise selbst. Output, expert und combine versuchen jeweils nur einen Kandidaten, all alle fünf. Auch ein alleiniger Kandidat kann abgelehnt werden.

### Ergebnisse

| Kurs | Neu | Transfer | Geübt | Nach 4 | Nach 44 | Nach 48 |
|:--|--:|--:|--:|--:|--:|--:|
| adaptive | 88.168 | 88.587 | 17.470 | 3.968 | 3.939 | 3.914 |
| output | 86.343 | 81.932 | 17.160 | 3.968 | 3.930 | 3.928 |
| expert | 87.458 | 87.813 | 17.294 | 3.968 | 3.955 | 3.950 |
| combine | 85.661 | 82.210 | 16.753 | 3.968 | 3.962 | 3.962 |
| all | 88.038 | 88.594 | 17.481 | 3.968 | 3.935 | 3.924 |
| early | 88.158 | 88.698 | 17.424 | 3.968 | 3.906 | 3.906 |
| cyclic | 88.199 | 88.681 | 17.471 | 3.968 | 3.908 | 3.908 |
| late | 88.246 | 88.771 | 17.487 | 3.968 | 3.933 | 3.923 |

Neu sind 98.304 frische Fälle im ursprünglichen Bereich. Transfer prüft dieselben Fälle zusätzlich mit abwechselnd +15 und −15 sowie neu berechneten Antworten. Das sind verbundene Messungen. Geübt prüft 18.432 tatsächlich erfragte Fälle am Kursende bei damaliger Wahl. Die Eingaben können zwischen Verfahren abweichen. Nach 4, 44 und 48 bewertet dieselben 4.096 separaten Aufgaben aus Floor und Mirror nach erneuter Wahl mit jeweils zwölf Hinweisen. Diese drei Messungen kosten gemeinsam weitere 2.304 Hinweise pro Verfahren. Sie verändern keine Gewichte.

| Kurs | Trainiert | Neu | Ausgang | Kombi | Rohdaten | Privat | Experte | Erneut | Bytes |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| adaptive | 280 | 83 | 47 | 1 | 11 | 3 | 21 | 451 | 351.824 |
| output | 116 | 79 | 79 | 0 | 0 | 0 | 0 | 485 | 87.024 |
| expert | 116 | 67 | 0 | 0 | 0 | 0 | 67 | 401 | 816.760 |
| combine | 116 | 54 | 0 | 54 | 0 | 0 | 0 | 439 | 48.848 |
| all | 580 | 90 | 14 | 7 | 27 | 19 | 23 | 463 | 531.936 |
| early | 280 | 83 | 47 | 1 | 11 | 3 | 21 | 456 | 351.824 |
| cyclic | 280 | 83 | 47 | 1 | 11 | 3 | 21 | 451 | 351.824 |
| late | 280 | 83 | 47 | 1 | 11 | 3 | 21 | 446 | 351.824 |

Trainiert zählt alle Vorschläge. Neu zählt angenommene Wege, aufgeschlüsselt nach den fünf Typen. Erneut zählt Lektionen mit Wiederverwendung einer früheren Ergänzung. Bytes summiert zusätzliche Parameter, Normierung, gespeicherte Kombinationsindizes und die Übungsgewichte aller 32 Linien, ohne Stammnetz, Optimiererverlauf oder sonstige Verwaltung. Im Hauptweg entstehen je Linie ein bis fünf Ergänzungen. Die 83 Wege sind keine 83 nachweislich verschiedenen Kompetenzen.

Der Hauptweg gewinnt bei gewöhnlichen Fällen gegen output mit 905 und 920 Treffern (14 und 15 strikte Siege), gegen expert mit 336 und 374 (16 und 14 Siege) und gegen all mit 102 und 28 (je neun Siege, je vier Gleichstände). Gegen all spart er 300 Kandidatentrainings. Bei Transfer gewinnt all in der Summe sieben Fälle ohne wiederholten Vorteil. Die Suche und die neuronalen Trainings sind verschieden teuer. Die summierten gemessenen Kurszeiten der Einzelprozesse betragen für adaptive 25,31 Sekunden, output 23,73, expert 27,29 und all 28,93. Dies sind keine isolierten Hardwarebenchmarks.

### Wo wächst der Lernende?

| Wirkung | Lektionen | Widerspruch | Kauf | Suche | Aufbau | Neu | Transfer | Transfer nur Ausgang |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| floor | 128 | 0 | 2 | 0 | 0 | 7.869 | 7.869 | 7.897 |
| mirror | 128 | 0 | 0 | 0 | 0 | 7.871 | 7.871 | 7.865 |
| raised | 256 | 0 | 11 | 0 | 4 | 15.126 | 15.100 | 15.033 |
| reverse | 256 | 0 | 33 | 0 | 26 | 14.017 | 13.871 | 13.939 |
| double | 256 | 0 | 15 | 0 | 11 | 13.787 | 13.235 | 13.703 |
| bounce | 256 | 0 | 14 | 0 | 6 | 15.125 | 15.096 | 15.009 |
| anchor | 256 | 196 | 41 | 41 | 36 | 14.373 | 15.545 | 8.486 |

Ein Widerspruch zählt je Lektion höchstens einmal. Suche zählt die vollständige Prüfung aller fünf Alternativen nach dem kleinen Ausgang. Maximal 64 Anwendungen je Lektion und Testart. Bei Anchor treten in 196 Lektionen Widersprüche auf, aber nur 31 davon fallen mit einem Kauf zusammen. Alle 41 dortigen Käufe führen zur größeren Suche. Dabei entstehen 21 Experten, elf Ausgänge mit zusätzlichen Rohdaten, drei private neuronale Verbindungen und eine Kombination. Alle 47 anderswo übernommenen Wege sind kleine Ausgänge.

Der Transfervorsprung gegenüber output beträgt bei Anchor allein 7.059, über alle Wirkungen 6.655. Besonders auf Double gehen 468 Treffer verloren. Auch beim Ergebnis auf gewöhnlichen Fällen lohnt die Aufteilung. Dort gewinnt der Hauptweg außerhalb von Anchor zusammen 349 Anwendungen. Die ungleich verteilten Fortschritte verbieten eine pauschale Übernahme.

### Zeitpunkt der Übungen

Je Linie 48 Schritte mit den zwölf ursprünglich bestätigten Zielantworten eines bereits erlebten Blocks. Ein umlaufender Zeiger wählt den Block aus dem wachsenden Verlauf. Jeder Schritt aktualisiert einen eigenen linearen Korrekturterm auf den eingefrorenen Merkmalen des damals gewählten Wegs. Die Korrektur addiert sich zum Logit. Die Übung lässt die ursprünglichen Parameter und die Eltern von Kombinationen unangetastet.

Early nutzt vier Schritte in jedem der ersten zwölf Blöcke, late in den letzten zwölf und cyclic in jedem vierten Block. Adaptive setzt bei der verbleibenden mittleren Rate an, korrigiert um einen Schritt anhand der Abweichung des letzten Fehlers vom früheren Mittel und wahrt die Budgetgrenzen. Insgesamt entfallen 400, 288, 321 und 527 Schritte auf die vier Kursviertel. Die Inhaltsfolge kann sich mit der Zeitwahl verändern. Bei gleicher Gesamtzahl an Schritten liegt adaptive gegenüber cyclic um 31 gewöhnliche und 94 verschobene Fälle zurück. Late führt in beiden Summen. Ein wiederholter Vorteil der adaptiven Regel bleibt aus.

### Welcher Mechanismus bewirkt den Fortschritt?

[Nachträglicher Kontrollplan](PT11Y_ABLATION.md) · [Ausführung](../scripts/trial_ablation11y.py) · [Daten](evidence/pt11/ablation11y.json)

| Eingriff | Käufe | Vorschläge | Aufbau | Neu | Transfer | Anker neu | Anker Transfer | Abweichende Linien |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| reference | 116 | 280 | 83 | 88.168 | 88.587 | 14.373 | 15.545 | 0 |
| mute | 116 | 280 | 83 | 88.168 | 88.587 | 14.373 | 15.545 | 0 |
| random | 116 | 280 | 82 | 88.193 | 88.652 | 14.369 | 15.474 | 32 |
| quiet | 116 | 280 | 83 | 88.233 | 88.756 | 14.371 | 15.536 | 32 |
| own | 91 | 247 | 75 | 88.002 | 88.460 | 14.344 | 15.321 | 32 |

Die Zusatzprüfung verwendet dieselbe Population. Reference wiederholt den Hauptkurs. Mute übergibt das Widerspruchssignal nicht an die Wachstumsentscheidung. Random ersetzt nur die beiden gezielt gesuchten Paare durch zufällige Paare mit getrennten Rohdaten. Quiet lässt die zusätzlichen Gewichtsänderungen durch Übung aus. Diese drei Kontrollen behalten die Kaufzeitpunkte bei. Own verwendet zufällige Paare und entscheidet selbst über Käufe. Abweichende Linien zählt Änderungen in den protokollierten Lektionen einschließlich Trefferzahlen.

Die Protokolle von mute und reference sind in allen 32 Linien gleich. Das zusätzliche Signal ist hier entbehrlich. Random gewinnt bei festem Plan 25 gewöhnliche und 65 verschobene Fälle, ohne stabilen Vorteil. Mit eigener Kaufwahl werden 25 Blöcke weniger bezahlt, also 4.800 Fälle gespart. Dabei fehlen insgesamt 166 gewöhnliche und 127 verschobene Treffer. Quiet erzielt 65 bzw. 169 Treffer mehr als reference. Die Richtungen unterscheiden sich zwischen den Gruppen. Weder für den gezielten Frageanteil noch für diese Form der Wiederholung ist ein stabiler Mehrwert belegt.

### Kann der Schüler das Frühere noch, wenn er den alten Weg nimmt?

Eine weitere lokale Diagnose hält die nach vier Lektionen gewählte Route fest und vergleicht sie mit der jeweiligen neuen Wahl bei denselben Gewichten. Pro Stand 64 Entscheidungen über den Weg, jeweils 64 anschließende Anwendungen. Nach vier, 44 und 48 Lektionen sind dies dieselben Testfälle. Die Auswertung greift nie in den Unterricht ein.

| Zeitpunkt | Frühere Wahl | Erneute Wahl | Geänderte Wahlen | Verluste und Gewinne durch neue Wahl |
|---|---:|---:|---:|---:|
| Nach 4 | 3.968 | 3.968 | 0 | 0 und 0 |
| Nach 44 | 3.976 | 3.939 | 5 | 42 und 5 |
| Nach 48 | 3.974 | 3.914 | 7 | 66 und 6 |

Bei festgehaltener Wahl verschwinden am Ende sechs ursprünglich richtige Antworten und zwölf kommen hinzu. Mit erneuter Wahl stehen gegenüber dem Anfang 71 Verluste 17 Gewinnen gegenüber. Die Zwischenvergleiche können dieselben Fälle mehrfach betreffen. Nur die Nettodifferenzen addieren sich. Die alte Wahl ist eine Diagnose mit bekanntem Verlauf. In einer offenen neuen Situation weiß der Schüler nicht, wann sie gelten sollte. Neue Wege dürfen deshalb weiter entstehen. Die Auswahl muss ihren Einsatz besser begründen können.

## 4 · Wie weit gilt eine gemeinsame Regel?

[Verfahren](../src/vibeweights/scope11y.py) · [Versuch](../scripts/trial_scope11y.py) · [Daten](evidence/pt11/scope11y.json)

Der Host erhöht Quelle und Aktivierungsschwelle um 20 und die Grenze um sechs. Alle Antworten werden neu berechnet. Die Eingabemittelwerte führen die frühere PT11X-Suche jetzt in die Irre. In 18 Linien wählt sie allein das Ziel und in 14 allein die Grenze. Die Kontrolle mean wendet die entsprechende Projektion ohne weitere Prüfung an.

Zwei andere Hypothesen sind hier ausdrücklich vorgegeben. Die erste verschiebt die fünf Lagegrößen um fünf. Die zweite verdoppelt alle Größen außer dem Vorzeichen. Vor der Bestätigung registrieren wir Eingaben und Prognosen eines 24 Schritte vortrainierten Netzes. Je Wirkung und Hypothese 64 Gegenproben mit beiden Seiten, insgesamt 1.024 abgefragte Fälle je Linie einschließlich wiederverwendeter Ausgangsfälle. Ein abweichendes Ergebnis bei Aktivierung oder Ziel genügt, um die Hypothese lokal zu verwerfen. Bei erlaubter Skalierung wird durch die Schrittweite geteilt, bei erlaubter Verschiebung die gemeinsame Lage abgezogen. Jede Wirkung erhält ein eigenes Netz mit 1.024 Lernfällen und 96 Schritten zu 64 Fällen.

Floor und Mirror bestehen beide Prüfungen in jeder Linie. Anchor scheitert überall an beiden. Raised besteht die Verschiebung in jeder Linie, die Skalierung in fünf. Die feste Addition von fünf wird bei einer Verdopplung nicht mitverdoppelt. Diese fünf Annahmen zeigen, wie endliche Gegenproben einen Widerspruch verfehlen können.

| Verfahren | Ursprung | Floor | Mirror | Raised | Anchor | Transfer gesamt |
|:--|--:|--:|--:|--:|--:|--:|
| raw | 21.525 | 8.890 | 8.479 | 8.962 | 10.290 | 36.621 |
| mean | 20.001 | 8.057 | 6.727 | 8.286 | 10.411 | 33.481 |
| global_accept | 20.631 | 10.520 | 10.502 | 10.477 | 7.064 | 38.563 |
| global_reject | 21.525 | 8.890 | 8.479 | 8.962 | 10.290 | 36.621 |
| local | 21.329 | 10.520 | 10.502 | 10.445 | 10.290 | 41.757 |

Ursprung zählt 24.576 gewöhnliche Fälle. Transfer prüft stärkere Änderungen um +31 sowie den Faktor drei. Je Wirkung 12.288 Anwendungen, insgesamt 49.152. Global accept übernimmt stets beide Regeln. Global reject verwirft bei einem einzigen Gegenbeispiel sämtliche Regeln und erreicht hier das Rohdatenergebnis. Local verwirft nur die betroffene Kombination von Wirkung und Regel.

Local gewinnt beim Transfer auf allen 32 Linien gegen alle vier Kontrollen. Gegenüber pauschaler Übernahme ergibt sich der Vorteil von 3.194 aus 3.226 zusätzlichen Ankerfällen und 32 fehlenden Raised-Fällen. Bei normalen Eingaben erzielt raw 196 Treffer mehr als local. Der Versuch zeigt den Nutzen eines begrenzten Geltungsbereichs unter Verteilungswechsel. Er setzt die beiden Operationen und eine Trennung der Wirkungen voraus.

## 5 · Gemeinsame Gewichte und seltene Gegenbeispiele

[Auswahl und Zurechnung](../src/vibeweights/dream11y.py) · [Versuch](../scripts/trial_dream11y.py) · [Daten](evidence/pt11/dream11y.json)

Im getrennten PT11R-Aufbau entstehen in acht Lektionen private Zweige für Classic, Plus, Floor und Mirror wie in PT11X. Am Ende gibt es neun Stände je Linie. Vor dem endgültigen Teilen bildet der Schüler je Lektion 64 neue Paare mit veränderter Richtung oder Grenze. Er sieht die Unterschiede zwischen der vollständigen und der vorläufig geteilten Prognose. Vorrang haben Paare, bei denen dieser Unterschied groß ist. Bei Gleichstand folgen Einigkeit, Unsicherheit und Abstand zum Mittelpunkt der Angebote. Acht Paare werden bestätigt. Die Zufallskontrolle verwendet dasselbe Angebot und gleich viele Antworten. Die früheren gewöhnlichen Kontrollen und Wahlhinweise bleiben erhalten, die ergänzenden Paare ersetzen die letzte Gruppe interner Kontrollen.

| Stand | Aktive Bytes | Trennpaare | Verloren | Gewonnen | Classic | Plus | Bounce |
|:--|--:|--:|--:|--:|--:|--:|--:|
| full | 3.453.696 | 137 | 0 | 0 | 928 | 853 | 816 |
| prior | 2.627.904 | 127 | 33 | 23 | 936 | 881 | 823 |
| random | 2.441.912 | 132 | 30 | 25 | 938 | 873 | 813 |
| active | 2.728.632 | 135 | 25 | 23 | 925 | 872 | 812 |
| active_random_subset | 2.518.320 | 128 | 32 | 23 | 926 | 870 | 833 |

Trennpaare umfasst 2.048 verdeckte Floor- und Mirror-Paare. Verloren und Gewonnen beziehen sich auf dieselben Fälle gegenüber full. Die letzten drei Spalten prüfen je 1.024 Verschiebungspaare. Prior ist das bisherige Teilen. Active und random verwenden die beiden neuen Auswahlen. Active_random_subset aktiviert zufällig so viele vollständige Experten, wie innerhalb der aktiven Gewichtsgrenze von active Platz finden. Die verbleibende Differenz ist kleiner als ein Experte je Linie.

Active spart gegenüber full 20,99 Prozent aktive Parameterbytes, zuzüglich 180 Indexbytes je Linie. Das kalte Archiv mit den vollständigen Originalen bleibt separat erhalten. Es kostet 107.928 Parameterbytes je Linie. Active erzielt drei Paare mehr als random und sieben mehr als die zufällige Expertenauswahl. Der Vorteil wiederholt sich nach der Vergleichsregel nicht. Die absolute Leistung auf diesen seltenen Aufgaben bleibt selbst mit vollem Archiv schwach.

Mit den geteilten Gewichten von active und der bisherigen Wahl gehen 23 Paare verloren und 18 kommen hinzu. Bei anschließender Neuwahl gehen vier weitere verloren und sieben kommen hinzu. Der direkte Vergleich mit dem ursprünglichen Bestand ergibt 25 Verluste und 23 Gewinne. Gewichte und Wahl können denselben Fall in entgegengesetzte Richtungen verändern. Eine Ersetzung anhand der Summe würde das verbergen. Alle Originale wurden aus ihrem gespeicherten Zustand wiederhergestellt und lieferten dieselben Prüfantworten.

## Schutz und Reproduktion

[Prüfprogramm](../tests/audit11y.py) · [Laufzeiten](evidence/pt11/timing11y.json) · [Workflow](../.github/workflows/pt11y.yml) · [GitHub-Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/51062654479) · [Entwicklungsjournal](DEVELOPMENT_LOG.md)

Pro Versuch und Linie kontrollieren wir die Herkunft, den unveränderten Elternzustand, 1.024 Entscheidungen des Weltbildkerns und 256 private Antworten. Dieselben geschützten Aufgaben werden mehrfach geprüft. Es gibt keine automatische Übernahme. Die nachfolgenden Eingriffe decken ausgewählte Pfade ab.

- Fragewahl rekonstruiert das geteilte Antwortjournal. Die Entfernung des dritten und achten Hinweises verändert 1.885 von 12.288 Kombinationen aus Wahl und Enthaltung.
- Beim Merkmalstest prüfen wir den gespeicherten Ankerbestand und bauen nach Entzug der ersten 32 Lernfälle die fünf Kandidaten neu auf. Bei der Regelprüfung wird nach 24 Schritten wiederaufgenommen. Der Entzug aller Belege für Floor führt zum Rohdatenmodell.
- Beim gemeinsamen Nutzen der Gewichte vergleichen wir die Wiederaufnahme nach drei Lektionen sowie die Entfernung der fünften mit einem frischen Aufbau einschließlich Gegenfragen und Belegung.
- Im Kurs wird der Hauptweg nach 24 Lektionen wiederaufgenommen. Beim Entzug der ersten übernommenen Erweiterungslektion werden alle Folgefragen, Kaufentscheidungen, Übungen und Gewichte neu berechnet. Alle 32 Gewichtsstände ändern sich, dazu 82 spätere Aktionen und 1.319 Belege. Die Ergebnisse stimmen mit dem von Anfang an bereinigten Kurs überein. Die Zusatzprüfung wiederholt diese Kontrollen am Referenzweg. Der festgehaltene Kaufplan der Vergleichswege wird nicht als eigene autonome Entscheidung gezählt.

Linux-CPU, Python 3.12, NumPy 2.3.5, ein BLAS-Thread je Prozess. Fünf Prozesse für Fragewahl, Kurs und Zusatzprüfung, vier für Merkmalsprüfung und gemeinsame Gewichte, fünf für die Geltungsbereichsprüfung und sechs für die Herkunft. Lokale Laufzeiten in Sekunden für Herkunft 44,88, Fragewahl 18,86, Merkmale 14,02, Geltungsbereich 13,33, gemeinsame Gewichte 48,15, Kurs 75,97 und Zusatzprüfung 57,77. Höchster gemeldeter Einzelprozesswert der sechs Versuche 47.000 KiB. Keine Messung am physischen Windows-Gerät mit Strix Halo.

### Ausführung ab Repository-Wurzel

Python 3.12 mit NumPy 2.3.5. Die Zusatzprüfung liest den gespeicherten Kurs und reproduziert zuerst dessen Hauptweg. Der Audit vergleicht die neu erzeugten Dateien mit den hinterlegten Daten. Entscheidungen und Masken exakt, Fließkommazahlen bis auf 0,00001. Zwei lokale Aufbauten ergaben bytegleiche Abstammungs- und Ergebnisdateien. Laufzeiten stehen separat.

~~~bash
set -eu
export PYTHONPATH="$PWD/src:$PWD/scripts" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export OPENBLAS_CORETYPE=Haswell NPY_DISABLE_CPU_FEATURES=AVX512F
python -m unittest discover -s tests -p 'test_*11*.py'
out=$(mktemp -d)
python scripts/lineage11y.py "$out/parents" --workers 4 > "$out/lineage.json"
cmp "$out/lineage.json" docs/evidence/pt11/lineage11y.json
for trial in gap collision scope dream course ablation; do
  python "scripts/trial_${trial}11y.py" "$out/parents" --workers 4 > "$out/$trial.json"
done
python tests/audit11y.py "$out"
~~~

In den Kursdaten entspricht jede Zeile unter events der Reihenfolge ursprüngliche Wahl, endgültige Wahl, Aktion, trainierte Vorschläge, Wiederholungen, gewöhnliche Treffer, Transfer, Widerspruch, Alarm und Kauf. Aktionen 0 bis 5 stehen für erneute Verwendung, Ausgang, Kombination, Rohdatenanschluss, privates Netz und Experte. Die Paarmasken speichern zuerst das höchstwertige Bit. In den Vergleichen stehen die rekonstruierten Linien an erster Stelle.

<details>
<summary>Zusätzliche lokale Diagnose zur Rückkehr in frühere Fächer</summary>

Diese Auswertung entstand nach der Hauptmessung. Im Ausgabeverzeichnis mit dem dortigen Elternordner als return.py speichern und mit denselben Umgebungsvariablen ausführen. Die drei Zeilen der Ergebnismatrix entsprechen den Zeitpunkten nach 4, 44 und 48 Lektionen. Die Spalten nennen Anfangswert, Treffer mit festgehaltener Wahl, Treffer nach Neuwahl und Zahl geänderter Wahlen. Darauf folgen jeweils Verluste und Gewinne bei festgehaltener Wahl, durch die Neuwahl und insgesamt. Die Wiederaufnahme über alle drei Zeitpunkte muss das gespeicherte Kursprotokoll exakt reproduzieren. Dieser Zusatz ist separat vom GitHub-Lauf.

~~~python
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import numpy as np
from lineage11y import DATA, SEEDS, protected, digest
from trial_course11y import (train, prepare, materials, curriculum, course, Student,
                             WORLDS, ask, choose, labels, twins, sample)


def diagnose(seed):
    ref = json.loads((DATA/'course11y.json').read_text())['rows'][SEEDS.index(seed)]
    with protected(seed, Path('parents')) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        args = (seed, base, materials(seed), digest([seed, proof['parent'], base.state(),
                                                    curriculum(seed)]), 'adaptive')
        checkpoint = None
        first, rows = {}, []
        for step in (4, 44, 48):
            checkpoint = course(*args, checkpoint=checkpoint, stop=step)
            state = json.loads(checkpoint[0])[2]
            pupil = Student(base, state)
            for i, world in enumerate(WORLDS[:2]):
                key = f'y/return/{seed}/{world}/'
                pool = twins(key+'cue', 'stream', 64, 6)
                ids, p, _ = ask(pupil, pool, seed, 60+i)
                route, _ = choose(p, labels(pool[ids], world)[:, 0])
                x = np.asarray(sample(key+'test', 'boundary', 64))
                y = labels(x, world)
                active = (base.auxiliary(x)[:, 0] >= 0) == y[:, 1]
                ok = ((pupil.predict(x) >= .5) == y[:, :1]) & active[:, None]
                current = ok[:, route]
                assert current.sum() == ref['arms']['adaptive']['return_exams'][str(step-1)][i]
                old, initial = first.setdefault(i, (route, current))
                fixed = ok[:, old]
                def diff(a, b):
                    return [int((a & ~b).sum()), int((b & ~a).sum())]
                rows.append([int(initial.sum()), int(fixed.sum()), int(current.sum()),
                             int(route != old), *diff(initial, fixed), *diff(fixed, current),
                             *diff(initial, current)])
        assert course(*args, checkpoint=checkpoint)[0] == ref['arms']['adaptive']
        return rows


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool:
        data = np.asarray(list(pool.map(diagnose, SEEDS)))
    print(data.reshape(32, 3, 2, -1).sum(axis=(0, 2)).tolist())
~~~

~~~text
[[3968, 3968, 3968, 0, 0, 0, 0, 0, 0, 0], [3968, 3976, 3939, 5, 5, 13, 42, 5, 46, 17], [3968, 3974, 3914, 7, 6, 12, 66, 6, 71, 17]]
~~~

</details>
