# PT11BL · Was lernt die lokale Kopie tatsächlich?

26. Dezember 2026 · [Versuchsplan](PT11BL_PLAN.md) · [Unabhängiger Ausgangsbefund](REVIEW11BL_BASELINE.md) · [Anleitung](COURSE11BL.md) · [Primärdaten](evidence/pt11/continuity11bl/) · [Code](https://github.com/Griggelor/VibeWeights/commit/375cfd2a11ce462b66c116810337bd72423205a7) · [GitHub Actions](https://github.com/Griggelor/VibeWeights/actions/runs/51997280474)

**Entscheidung.** Die lokale Kopie kann nach einer Prüfung wieder auf das Labor zugreifen. In einer getrennt wählbaren Übung lernt sie aus tatsächlich erhaltenen Auskünften, welches Feld sie zuerst erfragen sollte. Bei einer plötzlichen Änderung spart sie Rückfragen. In gleichbleibenden Verhältnissen war ein einfacherer Zähler besser. Die automatische Übernahme einer neuen Sprachregel, eines Lehrerwissens oder eines allgemeinen Lernverfahrens bleibt offen. PT11BB und der bisherige Standardzugang bleiben unverändert als Vergleich verfügbar.

## 1 · Wie viel bleibt von 185 aus 185?

Die [unabhängige Nachrechnung](REVIEW11BL_BASELINE.md#gegenprüfung-der-hauptmessung) bestätigt die Zahl. Auf 240 gültigen Fällen waren 185 bei höchstens einer Antwort lösbar. Darunter waren 181 verschiedene Texte nach Abtrennung der Formatwünsche. 55 Aufgaben blieben offen. Der Makrovorsprung gegenüber der vorab gewählten Schwelle betrug 6,88 Prozentpunkte. Nur die Feldreihenfolge beim Versand zu ändern reduzierte ihn nachträglich auf 0,53 Punkte. Das erklärt, warum sich das damalige Ergebnis nicht verallgemeinern lässt.

Bei „Fahrt zeit 3 s“ kann ein sofortiger Halt die Strecke schon bestimmen, auch wenn das Tempo unbekannt ist. In einer zweiten Welt ist das Tempo null, während der Wagen nie anhält. Dort genügt die Frage nach dem Tempo. Der sichtbare Text ist identisch. Bei 118 solchen Paaren aus Fahrt und Versand erzielten die feste Gewichtswahl und die Berechnung über alle Möglichkeiten jeweils **118 von 236**. Alle 236 Fälle sind lösbar, wenn man nachträglich weiß, welche Frage hilft.

## 2 · Lernen aus der eigenen ersten Frage

[Plan vor der Auswertung](https://github.com/Griggelor/VibeWeights/commit/f4d50aa7223f6657095c73d7a26a97e618abc3de) · [Fragewahl](../src/vibeweights/outcomes11bl.py) · [Dialog](../src/vibeweights/practice11bl.py) · [Alle neun Vergleiche](evidence/pt11/continuity11bl/outcomes11bl.json) · [Unabhängige Wiederholung mit Text](evidence/pt11/continuity11bl/replay11bl.json)

Das Verfahren führt je Menge fehlender Felder Erfolgs- und Versuchszähler. Nach einer gültigen Antwort zählt allein, ob sie den Fall abschließt. Frühere Zähler werden je Beobachtung mit 0,85 multipliziert. Bei 10 % der Entscheidungen erkundet es zufällig. Eine einzelne mögliche Rückfrage erzeugt keinen Lernpunkt. Der mathematische Löser verlangt weiter Übereinstimmung aller zulässigen Ergänzungen. Der Lernende darf die Reihenfolge ändern, keine fehlende Angabe erfinden.

Je Fach 16 gepaarte Folgen mit 64 Aufgaben vor und 64 nach dem Wechsel. Die in 80 % der Fälle hilfreiche Frage ist danach nur noch in 20 % hilfreich. Die Richtung wechselt zwischen Startwerten. Getrennte sichtbare Zahlen vor und nach dem Wechsel. Ergebnisse sind abgeschlossene Fälle bei höchstens einer Auskunft.

| Verfahren | Fahrt vorher / nachher | Versand vorher / nachher | Nach Wechsel insgesamt |
|---|---:|---:|---:|
| Unveränderte BC-Wahl | 507 / 514 | 506 / 504 | 1018/2048 · 49,7 % |
| Alle Erfahrungen gleich gewichtet | 770 / 311 | 763 / 295 | 606/2048 · 29,6 % |
| Neuere Erfahrungen stärker gewichtet | 769 / 739 | 755 / 724 | 1463/2048 · 71,4 % |
| Rückmeldung umgedreht | 264 / 310 | 264 / 295 | 605/2048 · 29,5 % |

Die vorgegebenen Kriterien wurden in beiden Familien erfüllt. Die neuere Erfahrung half nach dem Wechsel bei jedem der 16 Startwerte je Fach gegenüber der kumulativen Zählung. Über beide Abschnitte 2987/4096. 32 isolierte Interpreter erhielten nur Zähler und Auswahlcode und reproduzierten Zustand und nächste Wahl mit fester Prüfzufallszahl. Der Hauptprozess setzte die zweite Hälfte mit den wieder eingelesenen Zählern und fortlaufenden Zufallsströmen fort. Die unabhängige Wiederholung führte alle 4096 Textdialoge ohne Neustart durch. Alle 64 Abschnittsergebnisse stimmten überein.

**Grenze.** Jede richtige Endzahl war hier null. Das Verfahren kennt zwei vorgegebene Typen von Lücken, keine frei erlernte Sprache. Die 4096 Ereignisse wiederholen 118 Eingaben. Die Startwerte beider Familien teilen sich die Konstruktion der Folgen. Sie sind keine unabhängigen Modelllinien.

## 3 · Wie viele Auskünfte spart das unter anderen Bedingungen?

[Vorab festgelegte Folgeprobe](MIXED11BL_PLAN.md) · [Code](../scripts/mixed11bl.py) · [Einzelwerte](evidence/pt11/continuity11bl/mixed11bl.json)

Vier Bedingungen mit je 2048 vollständigen Aufgaben pro Verfahren. Die Hälfte endet mit einer positiven Zahl und braucht immer zwei Angaben. Für die andere Hälfte kann eine richtige erste Wahl eine Angabe einsparen. Jedes Verfahren löste alle 8192 Aufgaben korrekt. Die Tabelle zählt Auskünfte bis zur vollständigen Lösung. Kleinere Zahlen sind besser.

| Verteilung | BC fest | Neuere stärker | Alle gleich | Je Wertehälfte | Wechsel bei Misserfolg |
|---|---:|---:|---:|---:|---:|
| Stabil | 3581 | 3471 | **3386** | 3429 | 3537 |
| Plötzlicher Wechsel | 3571 | **3460** | 3611 | 3577 | 3539 |
| Zufall | 3583 | 3617 | 3599 | **3565** | 3591 |
| Vom sichtbaren Wert abhängig | 3574 | 3585 | 3598 | **3415** | 3590 |

Beim Wechsel sparte die Übung gegenüber BC 111 Auskünfte oder 3,1 %. Bei Zufall kostete sie 34 zusätzliche Auskünfte. Ein Rangunterschied bei Zufall ist kein belastbarer Vorteil. Die vorgegebene Trennung nach Wertehälften nutzt Wissen über den Aufbau der letzten Bedingung. Die Übung kann diese Trennung selbst bisher nicht bilden. In der Praxis muss sie erst Zeitverlauf, Bedeutung einer Eingabe und Zufall auseinanderhalten. Keine Auswahl des Gewinners nach Kenntnis der jeweiligen Bedingung im Studio.

## 4 · Sprachverständnis und persönliche Hilfe

**Sprache.** [Regeln und Entwicklung](READING11BL_RESULTS.md) · [Getrennte Texte](../tests/independent11bl.json) · [Bewertung im Dialog](evidence/pt11/continuity11bl/blind11bl.json). Der neue regelbasierte Leser erzielt auf bekannten Texten 27/27 gegenüber 20/27 beim früheren experimentellen Leser mit Prüfung von Feld und Adressat. Nach dem Einfrieren auf einer getrennten Sammlung nur **2/18** gegenüber **13/18**. Die eng gefasste Studio-Grammatik liegt bei 0/18. Jeder Leser weist die sechs fremden oder widersprüchlichen Fälle ab und gibt hier keine falsche direkte Zahl aus. Zwei Aufgaben beschreiben eine Pause, die der bisherige Aufgabenraum nicht abbildet. Der neue Leser verfehlt auch ohne diese zwei Aufgaben die Vorgabe. Kein Einsatz im Studio.

In einer ersten lokalen Zwischenwertung ordnete ich bei Fall 15 den X-Wert der Z-Messung zu. Die Kontrollrechnung korrigierte die Auswertung vor Veröffentlichung. Beim Z-Wert −0,5 und 40 % Fehler stimmt die ursprüngliche Vorgabe 0,45. Die Autorendatei blieb unverändert. [Der Auswerter](../scripts/blind11bl.py) prüft nun alle vier numerischen Messziele separat. Beide experimentellen Leser blieben nach der getrennten Prüfung unverändert. Die Texte sind künftig Entwicklungsmaterial.

**Fachhilfe.** Die alte Kostenrechnung zählte zwei Lehrerantworten. Dazu kamen 24 Prüfungen mit Zugriff auf die richtigen Grenzen, also 48 Testkäufe. Ein angeblicher Gewichtstreffer war ein Beispielabruf. Ein Fehlertext der Prüfstelle konnte als Zustimmung gelten. Die [neue Offline-Probe](ASSISTANT11BL_RESULTS.md) zählt beide Quellen und testet nach Neustart ohne Sollwerte im Lernprozess. Der Regressionsarm traf 500/512 Preise samt Format, aber nur 53/128 neue Grenzen und keine der 16 neuen Ausnahmen. In einer separaten Probe auf vier anderen Welten erzielte Belegvorrang mit vorsichtiger Schätzung 456 richtige, 56 offene und keine beobachtete falsche Antwort. Zwei zulässige Gegenwelten drehen trotz identischer Lektionen einen Preis um. Ein Preis kann also stimmen, während seine Begründung falsch ist. Kein Livezugriff und keine automatische Übernahme. Der neue SQLite-Adapter ist ein eigener Versuch. Der ursprüngliche BI-Adapter besitzt weiterhin keine vollständige Quellenverwaltung.

## 5 · Review und Nachprüfung des Studio-Pfads

**Ausgangsurteil FAIL** auf [cdea7e46](https://github.com/Griggelor/VibeWeights/commit/cdea7e464c5c7709ca39c9b3ff221a20672f86e4). [Befunde und Reproduktion](REVIEW11BL_BASELINE.md). 18 bestehende BC-Tests bestanden. Von zehn neuen Gegenproben bestanden zwei. **Nachprüfung PASS WITH RESIDUAL RISKS** für das lokale Studio und die untersuchten Verträge. Alle zehn Gegenproben bestanden am integrierten Stand. Umfang sind die betroffenen Studio-, Mess-, Rückfrage- und Prüfpfade. Die Forschungsergebnisse werden separat beurteilt.

| Gefährdung | Zuständige Stelle und Reparatur | Nachprüfung |
|---|---|---|
| Alter Tab löscht die Notiz eines anderen Standes | HTTP-Eingang prüft Revision unter derselben Sperre wie die Aktion. Studio prüft aktiven Schlüssel. Die Oberfläche führt die Revision weiter. | [Browser und HTTP](../tests/browser11bl.py), [Standwechsel](../tests/reviewstudio11bl.py) |
| Scheinerfolg nach Schreibabbruch oder unerreichbarer Ursprungsdatei | Lernen und Lehren auf unabhängiger Kopie, erst nach Prüfung veröffentlichen. Bei Fehler aktiven Zustand mit offenen Dialogen behalten. | [Schreibfehler und Speicherverlust](../tests/reviewstudio11bl.py) |
| Ungültige Messung, falsche Katalogfelder, unerlaubte Notizdaten | Messleser prüft Achsen, Einheiten und Vorzeichen. Laden vergleicht Plan, Metadaten und Zustand. Notiz prüft Schema und Datentypen. | [Studio](../tests/reviewstudio11bl.py) und [Gegenproben](../tests/test_review11bl.py) |
| Wahrheitswert als Zahl oder Fehlermeldung als Freigabe | Auswertung akzeptiert ausschließlich Zahlen, die Fachprüfung ausschließlich ausdrückliche Zustimmung. | [Messung](../tests/test_review11bl.py), [Prüfantwort](../tests/test_continuity11bl.py) |
| Verlorene offene Frage beim Wechsel zwischen Übung und Notiz | Beide Dialoge bleiben pro Stand getrennt. Übung speichert keine Notiz. | Fehler vor der Trennung reproduziert, danach [beide Antworten richtig](../tests/test_continuity11bl.py) |
| Unbelegte Abstammung oder unzulässige Freigabe | [Prüfung](../src/vibeweights/continuity11bl.py) wiederholt alle Schritte vom festgelegten Original und kontrolliert vollständigen Zustand, Dateien und acht Fälle. | [Fremde Änderung, Zeitablauf, falsche Kontrolle, Trennung](../tests/lineage11bl.py) |

Der reale Pfad führt vom Browser über `POST /api`, Sitzungsprüfung und `Studio.handle` zu Labor, Notiz oder Übung. Für die Fortsetzung wurde der freie Schüler 16521 bei 8192 zweimal um 32 Schritte weitertrainiert. Nach erneutem Prozessstart war zunächst kein Zugang aktiv. Erst nach erneuter Wiederholung und Prüfung waren CHSH und die gespeicherte Korrektur wieder abrufbar. Schritt 8256 stimmt exakt mit dem durchgehenden 64-Schritt-Lauf überein. Nach Widerruf war die Notiz auch am Original verschwunden. [Zustände und Prüfsummen](evidence/pt11/continuity11bl/continuity11bl.json)

Das ist wieder geprüfter Zugang zu vorhandenen Fähigkeiten. Die Gewichte des Labors sind eingefroren. Das Verfahren überträgt weder das Labor in die Gewichte des Kindes noch die sitzungsbezogene Fragewahl in den fortgesetzten Schüler. Eine neue Erklärung, eine persönliche Aufnahme oder eine andere numerische Umgebung kann die Identität verhindern. Nach Ablauf des Wiederholungsbudgets von 30 Sekunden bleibt ein ungeprüfter Stand gesperrt. Acht Kontrollen decken nur Ausschnitte ab. Das Verfahren setzt einen vertrauenswürdigen lokalen Prozess voraus. Es prüft die gespeicherte Kopie bei der Freigabe und den geladenen Zustand bei der Nutzung. Es schützt nicht vor parallelen Profilautoren oder absichtlich veränderten Programmdateien.

## 6 · Prüfstand und nächste Entscheidung

Lokal unter Linux, Python 3.12.16 und NumPy 2.3.5 bestanden 138 verfügbare PT11-Tests, darin 35 neue BL-Tests. Dazu sieben Studio- und drei Abstammungstests mit dem vollständigen Testdatensatz. Alle 378 alten Zuordnungen blieben erhalten. Die wiederholten BC-Fachwertungen stimmen mit den archivierten überein. Beim Neufit lag der größte absolute Gewichtsunterschied bei etwa 1e−12. Bewertet wurde mit der fixierten Datei.

Beim [ersten Browserlauf](https://github.com/Griggelor/VibeWeights/actions/runs/51996723729) verwechselte der BC-Test den Abschluss des Startversuchs mit einer Chatantwort. Der Test wartet jetzt auf den passenden Auftrag. Die Startvorschau beginnt unmittelbar nach dem Laden. Der [zweite Lauf](https://github.com/Griggelor/VibeWeights/actions/runs/51996936039) bestand. [Abschließende GitHub-Prüfung](https://github.com/Griggelor/VibeWeights/actions/runs/51997280474) nach zusätzlicher Dialogtrennung und CLI-Prüfung siehe [Testnachweis](evidence/pt11/continuity11bl/verification.json). Keine erneute Windows-Auslieferung, kein Strix-Halo-Test, keine private Nutzersitzung und keine externe Fachanfrage.

Als Nächstes [Aufgaben und Entscheidungskriterien](BACKLOG.md) für messbaren Transfer aus fortlaufenden Erfahrungen verfolgen. Besonders wichtig ist ein Gegenversuch, in dem dieselben sichtbaren Angaben je nach Kontext verschiedene Fragen erfordern. Die vorgegebenen Wertehälften dienen dort nur als Vergleich. Vor der Prüfung an frischen Autoren müssen Rollen und Unsicherheit unabhängig von einzelnen Satzmustern erkennbar sein.
