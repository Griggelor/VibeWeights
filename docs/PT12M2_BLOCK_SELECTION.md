# PT12M2 · Welche Logik lässt sich mit wenigen Rückfragen erkennen?

1. Januar 2027 · [Ausgang PT12M1](https://github.com/Griggelor/VibeWeights/commit/97604668a77c31909d7965733b1fbd124fb2715c) · [Roadmap](ACTIVE_ROADMAP.md) · [Backlog](BACKLOG.md#nächste-arbeitspakete) · [Skripte und Ausgaben](evidence/pt12/selection/)

**Entscheidung.** Der Symbiont soll gezielt zwischen alternativen Erklärungen einer Fähigkeit unterscheiden. Bei verfügbaren Gewichten kann er einen ganzen geprüften Abschnitt versuchsweise einbinden und zunächst nur dessen Anschluss lernen. Ob sich seine Leistung anschließend in eigene, kleinere Gewichte übertragen lässt, ist eine zweite, strengere Prüfung. Die vollständige interne Logik eines unbekannten Wirts bleibt aus wenigen Beobachtungen mehrdeutig.

Der Projektinitiator verbindet eigene Anregungen des Symbionten mit Blockübernahme, Entzug und Verdichtung. ChatGPT und zwei Agenten haben ältere Befunde in Git geprüft. ChatGPT hat die beiden folgenden Laborversuche ergänzt. Die Hypothesenfamilie, das Auswahlkriterium und die Grenzen der Aufgaben sind vorgegeben. Im Versuch wählt das Verfahren die nächste Eingabe. Kein neuer Wirtslauf, keine Änderung an Produktivcode, Eltern, Weltbildkern oder aktiver Population.

## Was wir aus Git wiederverwenden können

| Frühere Arbeit | Beleg und Konsequenz |
|---|---|
| [Lebenszyklus §4a](KNOWLEDGE_FIRST_LEARNING.md) und [Archiv](BLIND_ARCHIVE_RESIDENCY.md) | LEARN und CONSOLIDATE erzeugen Nachfolger. Nur SELECT darf nach unabhängiger Prüfung die Belegung verändern. Selten gebrauchte Eltern bleiben reaktivierbar. Der normale Evolutionsbetrieb löscht sie nicht physisch. |
| [PT11GZ bis HP](PT11GZ_RESULTS.md) und [LO/LS](COURSE11LM.md) | 1.152 Entzüge ergaben bei gleichen Eigenbeobachtungen genau den Neubau ohne die jeweilige Quelle. [LS](../src/vibeweights/ledger11ls.py) bewahrte diese Eigenschaft im Prozessversuch nach zehn Lektionen und Neustart. Eigene Lernspur, Quellen und Versionsgrenzen getrennt halten. Identische Beiträge wirken bis zum letzten Geber. Teilüberlappung bleibt als PT11MB offen. Ein Entzug macht die historische Auswahl der Eigenbeobachtungen nicht rückgängig. |
| [BM](COMPACT11BM_RESULTS.md), [LH](PT11LH_RESULTS.md), [JN](PT11JN_RESULTS.md) | Identische int8-Zeilen mit eigenen Skalen gemeinsam halten, 2.557 statt 6.744 Zeilen. Unbelegte Statistikfelder auslassen, 4,37 bis 12,86 % kleiner im Versuch. Gekürzte Paarbanken erhielten 10.647.360 Stimmen exakt. Jeweils die passende Darstellung und die reale Speicherbilanz einschließlich Verweisen prüfen. |
| [PT11AB](PT11AB_RESULTS.md), [AC](PT11AC_RESULTS.md) und [M1](PT12M1_NEURON_REVIVAL.md) | 66,10 % rechnerische Ersparnis bei privaten Ergänzungen kosteten sechs Erfolge. In AC schien ein Ersatz im normalen Abruf verlustfrei. Direkte Prüfung der beiden dort ungenutzten Fähigkeiten zeigte 129 verlorene und 46 neue Erfolge. Vor Wiederverwendung einer Einheit jeden betroffenen Elternteil direkt und im Verbund prüfen. |
| [dev82](SHARED_NATIVE_BLOCKS.md) und [PT11DB](PT11DB_RESULTS.md) | Bei Qwen3 teilten 24 Verweise 16 eingefrorene Blöcke. Die gezählten Blockparameter belegten 1.006.780.416 statt 1.510.170.624 Byte bei identischen geprüften Ausgaben. Keine VRAM-Messung. In einem separaten Versuch nutzten zwei private Leser denselben Kontextblock mit 16 statt 32 Aufrufen. Ein Leser ließ sich separat entfernen. Das liefert eine Basis für die reversible Einbindung. |
| [dev53](LATENT_PERCEPTION_RANK.md) und [PT11EG](PT11EG_RESULTS.md) | Bei gleicher Kopfschulung stieg der gemeinsame Erfolg durch 48 statt 24 Kalibriertexte von 11 auf 19 von 24. Eine Rangverdopplung allein brachte keinen weiteren Gewinn. In EG erreichten Eingänge allein 22 Zuordnungen, mit erstem Block 18 bei 15 Antwortbits. Deshalb Eingang und Blockwirkung getrennt messen. |
| [PT11O](PT11O_RESULTS.md) und [PT12K](PT12I_RESULTS.md) | Zwei Rückfragen entschieden unter drei vorgegebenen Regeln 94/96 Fälle richtig gegenüber 13/96 zufällig. Die Auswahl und Bewertung benötigten 27.072 statt 576 interner Prognosen. In K war ein fester Plan günstiger. Die Selbststeuerung muss ihren Zusatzaufwand rechtfertigen. |

## Versuch 1 · Verhalten vollständig bekannter Bausteine

[Programm](evidence/pt12/selection/certify.py) · [Messung](evidence/pt12/selection/certify.txt) · [Ausgangszelle](../src/vibeweights/discover12.py)

**Erfolgsmaß.** Ein unbekannter, exakt antwortender Vertreter der vorgegebenen Familie soll auf eine eindeutige Verhaltensklasse zurückgeführt werden. Für jede Zusammenlegung muss die Gleichheit für alle zulässigen Eingabelängen folgen. Die Zahl der internen Prognosen und die Zahl der nötigen Antworten getrennt betrachten.

1. Alle 7.200 Programme mit zwei Leserichtungen, zwei Eingangsgewichten, Rückkopplung und Zustandsteiler enumerieren. Vom Anfangszustand 0 alle erreichbaren Übergänge für alle 100 Ziffernpaare bilden. Der Zustand bleibt höchstens 54, denn selbst am oberen Rand gilt (9×9 + 9×9 + 3×54) / 6 = 54.
2. Gleiche Richtung und identische erreichbare Tabellen für Ausgabeziffer und Folgezustand liefern per Induktion dieselbe Ausgabe samt Endzustand. Bleibt der Zustand immer null, hebt die Rückkehr zur ursprünglichen Ausgabereihenfolge die Leserichtung auf. Damit genügen **7.015 Vertreter**. Für 185 weitere Varianten stimmten zusätzlich alle 119.880 Einzelvergleiche auf den 648 PT12I-Prüfeingaben überein. Das spart 2,57 % der Varianten im Katalog. Es ist keine gemessene Platzersparnis des Netzes. Die Herkunft der Varianten bleibt separat zu führen.
3. Die 96 ganzen Unterrichtseingaben erzeugen nur 6.996 Antwortmuster. 14 Gruppen enthalten zusammen 26 noch unterscheidbare Paare. Zwei Programme mit den Parametern (−1, 0, 3, 3, 11) und (−1, 0, 3, 3, 12) liefern bei (99, 99) die Werte 337 und 237. Das sind Ausgaben von Kandidaten. Zwei zusätzliche Eingaben (969, 999) und (848, 0) trennen alle verbliebenen Paare.
4. Eine neue Fragenfolge von Grund auf entwerfen. Der erste einseitige Vorrat von 984 dreistelligen Eingaben erreichte nur 6.970 Muster. Mit vertauschten Operanden entstehen 1.964 verschiedene Eingaben. Für jede nächste Frage die Summe der quadrierten Gruppengrößen minimieren. Nach zwölf festen Fragen sind alle 7.015 Vertreter getrennt. Das belegt zusammen mit Schritt 2 die genaue Zahl unterschiedlicher Funktionen in dieser Familie. 100 gleich lange Zufallsfolgen trennen 6.697 bis 6.933 Klassen, Median 6.872. Das Weglassen einer einzelnen Frage aus dem festen Satz verhindert in jedem der zwölf Fälle die vollständige Trennung.
5. Die gleiche erste Frage stellen. Danach entweder der festen Reihenfolge folgen oder jeweils unter den zwölf Fragen die für die verbliebenen Möglichkeiten trennschärfste wählen. Beide Verfahren stoppen bei einer einzigen Klasse. Jeden Vertreter einmal als unbekannten Wirt simulieren und die Antworten mit der ursprünglichen Zellfunktion nachprüfen.

| Auswahl mit frühem Stopp | Nach einer Frage erkannt | Nach höchstens zwei | Mittelwert | Maximum |
|---|---:|---:|---:|---:|
| Fest | 3.613 | 6.187 | 1,786 | 12 |
| Adaptiv | 3.613 | 6.613 | 1,553 | 4 |

Alle 7.015 Klassen zählen gleich. Die adaptive Verteilung über eine bis vier Fragen ist 3.613, 3.000, 330, 72. Die Vorbereitung der Tabelle allein kostet 1.964 × 7.015 interne Vorhersagen. Das Experiment findet eine hinreichende Strategie. Ob sie optimal ist, bleibt offen.

**Zwei Gegenbeispiele.** Eine um eins erhöhte erste Antwort erzeugt bei 1.164 von 7.015 Klassen sofort eine eindeutige falsche Wahl. Ein Addierer, der von beiden Operanden nur die letzten drei Stellen liest, stimmt auf sämtlichen 1.964 Eingaben mit echter Addition überein. Bei 1000 und 1 liefert er 1 gegenüber 1001. Schon eine einzige unbekannte Alternative außerhalb des Katalogs entwertet die Gewissheit. Neue Eingabelängen, veränderte Teilaufgaben und unabhängige Kontrollen gehören daher vor jede Übernahme.

## Versuch 2 · Archivierte Qwen3-Antworten

[Programm](evidence/pt12/selection/replay.py) · [Messung](evidence/pt12/selection/replay.txt) · [Wirtsdaten und ursprüngliche Methoden](PT12I_RESULTS.md)

Explorative Wiederverwendung der geprüften vollständigen Antworten von Qwen3-0.6B-Base, Qwen3-0.6B und Qwen3-1.7B. Je Wirt und Operation 96 ganze Aufgaben mit zweistelligen Operanden. Bei jeder Frage sieht die Suche nur die gewählte Antwort. Sie nutzt weder Zwischenschritte noch Aktivierungen. Die Eingaben sind durch die vorhandenen Aufnahmen begrenzt. Es gab keine neue Live-Interaktion.

Vergleich mit zehn gepaarten Reihenfolgen je Wirt (Seeds 12030 bis 12039). Adaptiv trennt die jeweils führenden Programme, bei einem einzigen Führenden einschließlich der Zweitplatzierten. Nach 24 Antworten folgen die übrigen in vorgegebener Reihenfolge. Eine weitere feste Folge wird vor jeder Kenntnis der Antworten allein aus dem Katalog entworfen. Mindestanforderungen der ursprünglichen Zelle sind acht Treffer, mindestens ein Viertel Zustimmung und zwei Stimmen Vorsprung. Bei zwölf Antworten wurde die Auswahl mit dem Originalverfahren gegengeprüft. Der direkte Vergleich lernt eine [affine Abbildung](../src/vibeweights/induce12.py) auf ganzen Zahlen.

| Verfahren nach zwölf Antworten | a+b vollständig gelöst | 3a+b vollständig gelöst |
|---|---:|---:|
| Zelle, zufällige Reihenfolge | 9/30 | 0/30 |
| Zelle, adaptive Fragen | 30/30 | 0/30 |
| Zelle, feste Trennfragen | 3/3 | 0/3 |
| Direktes Modell, zufällige Reihenfolge | 30/30 | 5/30 |
| Direktes Modell, adaptive Fragen der Zelle | 30/30 | 2/30 |

Vollständig bedeutet jeweils 648 richtige Antworten bei 2, 4, 8, 16, 32 und 64 Stellen. Die 21 fehlenden Additionserfolge bei Zufall waren Enthaltungen. Nach acht Antworten löste die adaptive Zelle 25/30 Durchgänge, die zufällige 6/30. Bei 3a+b antworteten die Wirte ursprünglich nur 6, 4 und 19 Mal von 96 korrekt. Die Zelle enthält sich selbst nach allen 96 Antworten. Die früheren Erfolge mit vorgegebenen Einzelspalten bleiben davon getrennt.

Die Wiederholungen verwenden dieselben drei Archive und Prüfaufgaben. Sie sind keine 30 unabhängigen Wirte. Die feste Folge und der direkte Vergleich relativieren den Vorteil. Schon die Eingabetabelle umfasst 691.200 Zellprognosen. Kein allgemeiner Effizienzgewinn und kein Nachweis für die Entdeckung eines internen Qwen-Blocks.

Im Protokoll stehen nach Wirt, Aufgabe, Auswahl und Laufzahl die vollständigen Erfolge bei 8/12/16/24/96 Antworten, Enthaltungen bei zwölf, vollständige direkte Erfolge bei zwölf, Anzahl verschiedener Fragefolgen bis zwölf und mittlere abgerundete Zahl betrachteter Tabelleneinträge für die adaptive Fragenwahl bis zwölf. Null in der letzten Spalte bedeutet keine adaptive Suche. Vorberechnung, statische Planung und Bewertung sind darin nicht enthalten.

## Folgeschritte für reale Blöcke

**PT12L zuerst.** Eine verbleibende Erklärung kann falsch sein. Auch gezielt außerhalb der bisherigen Abdeckung prüfen. Bei unzureichender Evidenz zurückstellen, Alternativen erweitern und die Eltern verfügbar halten. Das gilt auch bei einem schwächeren Folgewirt.

**PT12M3 · Auswahl und Anschluss.** Im isolierten Qwen3-Versuch mit zugänglichen Gewichten an gleicher Aufgabe den Eingang allein, einen Block, zusammenhängende Abschnitte und eigene kleine Gegenmodelle anbieten. Eingangs- und Ausgangszustände an den Grenzen, Position, Maske und Kontext festhalten. Je Kandidat zunächst nur eine kleine private Ein- und Ausgangsabbildung kalibrieren. Die ursprünglichen Gewichte bleiben eingefroren und werden nach Quelle, Revision und Blockindex geteilt. Bei reinem Textzugang bleibt nur Verhaltenslernen möglich.

Der Symbiont soll Eingaben selbst variieren, bei denen aussichtsreiche Kandidaten in ihrer nachprüfbaren Antwort auseinanderliegen. Gezielte Eingriffe wie Umgehen, Vertauschen oder Ersetzen eines Abschnitts prüfen seinen kausalen Anteil. Protokoll vor dem Lauf festlegen. Bei 2/4/8/16/32 verschiedenen Wirtsanfragen gegen Zufall, feste Trennfragen, direkte Anleitung, Eingang allein und gleich großen Zufallsblock vergleichen. Alle Aufrufe einschließlich Eingriffen, Tokens, Vorberechnung, Lernschritte, Zeit und Speicher zählen. Getrennte Aufgabenfamilien und längere Kompositionen erst nach der Wahl auswerten. Nur bei reproduzierbarem Mehrwert gegenüber der stärksten passenden Kontrolle zu gleichem Aufwand weiterverfolgen. Die Fähigkeit muss ohne laufenden Wirt nach Neustart funktionieren. Ein mitgelieferter Originalblock bleibt als solcher ausgewiesen.

**PT12M4 · Entzug und eigenständige Gewichte.** Die wirksame Funktion in einen eigenen Nachfolger übertragen. Gemeinsam genutzte Teilbeiträge nach PT11MB erfassen. Gegenprobe nach eigenem Weiterlernen, Neustart und Wechsel stark → schwach → stark. Jeden Geber und betroffene Gruppen einzeln entfernen, gegen Neubau bei gleichen Eigenbeobachtungen prüfen. Den Nachfolger ohne Wirt, kopierte Blöcke, gespeicherte Antworten und Aktivierungscache testen. Seltene Fähigkeiten direkt sowie im Verbund und nach Wiederherstellung prüfen. Verluste getrennt von Gewinnen berichten. Erst dann PT12J für verlustbehaftete Verdichtung bewerten. Teilung nach M1 bleibt eine mögliche Reaktion auf anhaltende Konflikte.

## Nachbau

Lokaler Lauf mit Python 3.12.16 und NumPy 2.3.5 ab Projektwurzel. Assertions eingeschaltet lassen. Die Skripte prüfen unterschiedliche Fragen. Die synthetische Suche ändert weder die Zulassungsschwelle der ursprünglichen Zelle noch den Qwen-Versuch.

```bash
export OPENBLAS_NUM_THREADS=1 PYTHONPATH=src
d=docs/evidence/pt12/selection
python -B -W error "$d/certify.py" > /tmp/pt12m2-certify.txt && cmp "$d/certify.txt" /tmp/pt12m2-certify.txt
python -B -W error "$d/replay.py" > /tmp/pt12m2-replay.txt && cmp "$d/replay.txt" /tmp/pt12m2-replay.txt
```

Gezielte lokale Wiederholungen mit identischen Ausgaben. Keine vollständige Projektregression und keine Messung neuer Wirtsaktivierungen.
