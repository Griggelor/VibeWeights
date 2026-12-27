# PT11DY und DZ · Verweise auf drei genannte Personen

[Versuchsplan](PT11DX2_PLAN.md) · [Auswertung](../scripts/refer11dz.py) · [Zusatzkopf](../src/vibeweights/reference11dz.py) · [Messbericht](evidence/pt11/roles11du/contrast.json) · [Prüfstand c7e2d37](https://github.com/Griggelor/VibeWeights/commit/c7e2d374e3ff316d6d0739584f949c781b844c99) · [Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/52131215153/job/161198288737)

**DZ erfüllt das Ziel für die drei unterrichteten Verweisarten.** Der abnehmbare Zusatzkopf löst elf von zwölf neu formulierten Paaren ohne Fehlzuordnung. Auf der breiteren Gegenprobe DY löst er nur eines von neun auswertbaren Paaren und macht vier falsche Vorschläge. Zwei weitere lokale Gegenbeispiele zeigen, dass er sogar eine richtige direkte Zuschreibung des bisherigen Lesers überschreiben kann. Der Zusatzkopf bleibt ein Versuch. Es erfolgt keine Aktivierung im laufenden Netz.

## Was die beiden Prüfungen unterscheiden

Beim [lokalen Leser DU](PT11DU_RESULTS.md) können zwei Sätze mit verschiedenen Adressaten dieselben Merkmale erzeugen. Das geschieht etwa bei „Of Nina and Paul Zoe salutes the former“ und „Of Nina and Paul Zoe salutes the latter“. Der entscheidende Unterschied liegt außerhalb der erfassten Nachbarschaft aller Namen. Mit identischen Eingabezeilen kann derselbe Kopf die beiden Ereignisse unabhängig von der Menge des Nachunterrichts nicht auseinanderhalten.

Die [breite Gegenprobe DY](../scripts/probe11dy.py) enthält zwölf Paare. Innerhalb jedes Paars bleiben die Reihenfolge der drei Namen und die Position der Handlung relativ zu den Namen gleich. Das richtige Ereignis wechselt. Geprüft werden unter anderem Ausschlüsse, Beschreibungen, Vergleiche und zwei gleichzeitige Verweise. Die [engere Prüfung DZ](../scripts/transfer11dz.py) umfasst zwölf weitere Paare mit den drei Verweisarten des [Kontrastunterrichts](../scripts/contrast11dz.py). Unterricht und engere Prüfung stammen vom selben Autor. Beide Prüfungen waren bei der Verfahrenswahl zugänglich. Die Ergebnisse sind keine blinde Erstprüfung.

Alle Paarindizes zählen ab null. Sobald eine maskierte Form in den Lehrformen von DU oder DZ vorkam, entfiel das gesamte Paar. Bei DY betraf dies 0, 2 und 3, bei DZ kein Paar. Die DU-Merkmalszeilen waren in den verbliebenen DY-Paaren 1, 6 und 9 sowie in den DZ-Paaren 2, 5 und 11 jeweils identisch. Jedes dieser Paare enthält zwei verschiedene Sollereignisse.

Zwei Verben und sechs Namenspermutationen je Form ergeben 216 DY- und 288 DZ-Berichte. Die Auswertung prüft, ob der Status richtig, falsch oder offen in allen zwölf Varianten gleich bleibt. Die Tabelle zählt jede Form einmal. Ein vollständiges Paar verlangt zwei richtige gerichtete Ereignisse. Eine Enthaltung kostet einen Punkt, eine falsche Zuordnung fünf. Die Namen müssen dem Host vollständig und ohne Rollenangabe bekannt sein. Geprüft werden kurze englische Texte ohne Satzzeichen mit genau einer erkannten Handlung.

## Was gelernt wird und was die Regeln vorgeben

24 Lehrpaare variieren je ein Wort und eine Rolle. Der Vergleich der beiden Sätze liefert die Wortpaare. Wie sich ein Wort auf Personen beziehen kann, begrenzt die Konstruktion des Lesers.

- **Reihenfolge.** Bei „former“ und „latter“ sucht die Regel ein Personenpaar. Sie berücksichtigt Verbposition, Verweisposition und Abstand der Namen. Bei Gleichstand bleibt die Bindung offen. Die Eingabe des Zusatzkopfes enthält die Position im Paar und das Verweiswort.
- **Eigenschaft.** Bei „left“ und „right“ ordnet die Regel genannte Eigenschaften zwei Personen zu und vergleicht sie mit dem Verweis. Bei zwei Vorkommen nimmt sie für die zweite Person die Gegeneigenschaft an. Das ist bei einer ausdrücklich binären Lagebeziehung plausibel. Ein Text mit nur einer bekannten Eigenschaft garantiert diese Ergänzung im Allgemeinen nicht.
- **Beide Verwendungen.** „First“ und „second“ können die Nennungsreihenfolge oder einen ausdrücklich genannten Rang bezeichnen. Die erste Fassung erfasste diese Doppelrolle und die Fälle mit nur zwei Vorkommen unzureichend. Sie löste 43 von 48 Lehrtexten. Nach der Erweiterung löste der Kopf alle 48. Das ist ein Befund auf dem Unterrichtsmaterial.

Der Kopf bekommt außerdem die Lage der dritten Person und des Verweises zum Verb. Aus den beschrifteten Beispielen lernt er mit regularisierter linearer Regression die Gewichte für Akteur, Adressat und unbeteiligte Person. Wie bei DU erhält jede Person genau eine Rolle. Der Vorsprung vor der zweitbesten Zuordnung muss über 0,25 liegen. Die Eingangssperren bleiben aktiv. Ohne passenden Hinweis entscheidet DU. Bei einer erkannten, aber mehrdeutigen Bindung enthält sich der verknüpfte Kopf.

Die [unabhängigen Kontrollen](../tests/test_binding11dz.py) verwenden erfundene Wörter, andere Namen und vertauschte Eigenschaften. Bei gleichbleibender Bindungsregel wechselt die vorhergesagte Person mit der gelehrten Zuordnung. Umgekehrte Lehrrollen kehren die Richtung um. Zwei entgegengesetzte Konventionen für verschiedene Ordinalwortpaare können gemeinsam gelernt werden. Mit auf null gesetzten Zusatzgewichten erzeugt eine gefundene Bindung allein keine Entscheidung. Beim Eigenschaftsvergleich werden dagegen verschiedene Wortfamilien auf dieselben Merkmale für Übereinstimmung und Abweichung reduziert. Widersprüchliche Konventionen solcher Familien bleiben damit ununterscheidbar.

## Ergebnisse auf den Vorlagen

| Prüfung | Verfahren | Paare vollständig | Richtig | Falsch | Offen | Kosten |
|---|---|---:|---:|---:|---:|---:|
| DY | DU unverändert | 0 von 9 | 3 | 5 | 10 | 35 |
| DY | Gemeinsamer Nachunterricht | 0 von 9 | 3 | 3 | 12 | 27 |
| DY | Zusatzkopf mit Wörtern des ganzen Satzes | 1 von 9 | 4 | 4 | 10 | 30 |
| DY | **Zusatzkopf mit Bindung** | **1 von 9** | **4** | **4** | **10** | **30** |
| DY | Bindung mit vertauschten Lehrrollen | 0 von 9 | 2 | 6 | 10 | 40 |
| DZ | DU unverändert | 0 von 12 | 5 | 5 | 14 | 39 |
| DZ | Gemeinsamer Nachunterricht | 0 von 12 | 5 | 4 | 15 | 35 |
| DZ | Zusatzkopf mit Wörtern des ganzen Satzes | 1 von 12 | 6 | 4 | 14 | 34 |
| DZ | **Zusatzkopf mit Bindung** | **11 von 12** | **22** | **0** | **2** | **2** |
| DZ | Bindung mit vertauschten Lehrrollen | 0 von 12 | 0 | 22 | 2 | 112 |

Auf DZ kostet vollständige Enthaltung 24 Punkte. Die Bindung liegt mit zwei Punkten darunter und löst mehr Paare bei weniger Fehlern als der gemeinsame Nachunterricht. Sie greift bei 22 der 24 Formen. Keine Form ist gesperrt. Offen bleibt Paar 2 mit „The choice is between Paul and Nina and Zoe salutes the former today“ und der Variante mit „latter“. Paul und Nina sowie Nina und Zoe erhalten bei der Paarwahl dieselbe Bewertung. Beide Sätze bleiben bereits vor der Rollenschätzung offen.

Auf DY wäre vollständige Enthaltung mit 18 Punkten günstiger als alle fünf Verfahren. Nur bei den beiden Formen des Paars 1 gelingt eine Zusatzbindung. Die vier Texte der Paare 4 und 5 sind gesperrt. Bei 7 und 8 bleiben Orts- und Größenangaben ungelöst. Paar 10 enthält zwei gleichzeitige Verweise und bleibt offen. Die vier falschen Zuschreibungen entstehen beim Rückgriff auf DU. Die folgende Tabelle zeigt jede fehlerhafte Form an derselben Namensbelegung mit „salutes“.

| DY-Paar | Entscheidender Textteil | Soll | Vorschlag |
|---|---|---|---|
| 6 | Nina is the pilot and Paul is the chef while Zoe salutes the chef | Zoe → Paul | Zoe → Nina |
| 9 | Nina is older than Paul and Zoe salutes the younger one | Zoe → Paul | Zoe → Nina |
| 11 | With Nina as the driver and Paul as the passenger the passenger salutes the driver near Zoe | Paul → Nina | Paul → Zoe |
| 11 | With Nina as the driver and Paul as the passenger the driver salutes the passenger near Zoe | Nina → Paul | Paul → Zoe |

## Erhalt, Rückbau und Schlussprüfung

Ein erster Vergleich mit den früheren Entscheidungen schlug fehl. Das einzelne „right“ in „right beside“ bei DU und „Right there“ bei DW löste die Eigenschaftssuche aus. Ein einzelnes Wort einer ausschließlich zum Abgleich verwendeten Familie kann keine zwei Nennungen verbinden. Es führt nun zum bisherigen Kopf zurück. Die [Regressionstests](../tests/test_reference11dz.py) prüfen beide Sätze. Die Prüfsummen aller jeweils 2.592 Paarentscheidungen stimmen bei DU und DW nach Einbau des verknüpften Zusatzkopfs mit der jeweiligen Ausgangsprüfung überein. Beim gemeinsamen Nachunterricht ändert sich die erste Prüfsumme.

Der verknüpfte Zusatzkopf umfasst 4.594 Byte, die Variante mit dem ganzen Satz 24.835 Byte und der gemeinsam trainierte Kopf 30.315 Byte. Die Zusatzdateien benötigen den unveränderten DU-Kopf und enthalten dessen Prüfsumme. Die Tests verwerfen eine fremde Basis und manipulierte Dateien. Durch Rücksetzen des Modells in `Bound` erhält die Auswertung den ursprünglichen Leser zurück.

Die numerische Umgebung prüfte für DU und die verknüpfte Variante alle drei Namenspaare, beide Fragevorzeichen und beide Regelrichtungen. Das ergab zusammen 5.184 Aufrufe auf DY und 6.912 auf DZ. Kein neuer Fakt wurde veröffentlicht.

| Prüfung | Leser | Richtige Vorschläge | Unbegründete Vorschläge | Fehlende Vorschläge | Kosten |
|---|---|---:|---:|---:|---:|
| DY | DU | 144 | 240 | 720 | 1.680 |
| DY | Bindung | 192 | 192 | 672 | 1.440 |
| DZ | DU | 240 | 240 | 912 | 1.872 |
| DZ | Bindung | 1.056 | 0 | 96 | 96 |

## Zusätzliche Gegenproben außerhalb der Wertung

Ein einzelnes Rangwort kann zu einem beiläufig genannten Gegenstand gehören. In „While Uma is away Paz greets Rio at the first stop“ setzte der Zusatzkopf anfangs Uma als handelnde Person ein. In „Paz greets Rio near Uma on the second floor“ wählte er Uma als Adressatin. Bei einer unmittelbar benachbarten Folge aus Name, Verb und Name und einem einzelnen Marker entscheidet nun der bisherige Kopf. Beide Beispiele ergeben wieder Paz → Rio. Das Entfernen dieser Regel im Arbeitsspeicher ließ genau die beiden Regressionen erneut scheitern.

Ein einziges zusätzliches Adverb durchbricht diese Schutzbedingung. Die folgenden Einzelaufrufe mit denselben Modellprüfsummen zeigen die verbleibende Grenze am DZ-Stand.

| Text | DU und Soll | DZ mit Bindung |
|---|---|---|
| While Uma is away Paz warmly greets Rio at the first stop | Paz → Rio | Uma → Rio |
| Paz warmly greets Rio near Uma on the second floor | Paz → Rio | Uma → Paz |

Die direkte Handlung bleibt sprachlich eindeutig. Das eingeschobene „warmly“ trennt den Namen vom Verb. Damit kann die Rangangabe am Satzende die Zuordnung wieder verdrängen. Diese Fälle gehören zur Nachprüfung in EA. Sie ändern die vorab definierten DY- und DZ-Kennzahlen nicht und begrenzen den Einsatz außerhalb der geprüften Formen.

## Lokale Gegenprüfung

Die 15 DZ-Tests zu Unterricht, Transfer, Bindung und Speicherung bestanden. Die erneute Auswertung mit den gespeicherten Gewichten reproduzierte den Messbericht bytegenau.

| SHA-256 | Wert |
|---|---|
| contrast.json | `bfec36b0f2ecbc10049cdb1c2917f61c4f97f2c0c79fefa1fc152f7c24a4d89a` |
| Verknüpfter Zusatzkopf | `8be14082dceddcb5b0a6e9e54cbb760bb055f3b8b698218e18d26734b047cf09` |
