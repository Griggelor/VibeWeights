# PT11KD · Frühere Folgen auf andere Aufgaben übertragen

[Versuchsplan](PT11KD_PLAN.md) · [Vorher gebundene Gewichte](https://github.com/Griggelor/VibeWeights/commit/0c2a9de958e256ce4f2e6bc72cd4a0d15d66f4c6) · [Modell](../src/vibeweights/outcome11kd.py) · [Lehre](../scripts/teach11kd.py) · [Vergleich](../scripts/assess11kd.py) · [Messdaten](evidence/pt11/utility11jy/kd.json) · [Bericht](evidence/pt11/utility11jy/report_kd.py) · [Prüfer](evidence/pt11/utility11jy/verify_kd.py)

**Das Ziel verfehlt.** Im vorab festgelegten Vergleich auf [Gruppe 8](PT11JZ_RESULTS.md) kommen zwei Treffer gegenüber lokal hinzu. Eine feste Viertelstärke liefert acht Treffer mehr als KD. Bei ausschließlich fremden Quellen verschlechtert sich KD in vier der acht Schulen mit anderen Heimanliegen und in fünf mit Bankanliegen. Bei ausschließlich passenden Zeilen gewinnt KD 67 Treffer. Ein allgemeiner Schutz folgt daraus nicht.

## Was tatsächlich lernt

Der Kopf wird nur an eigenen Eingriffen auf früheren CLINC150- und Banking77-Aufgaben trainiert. 24 Ziehungen, je zwei lokale Größen und fünf Passungen liefern 2.663 vorgeschlagene Paarungen. Jede wird isoliert auf 160 getrennten Folgebeispielen mit vier Stärken ausgewertet. Für Viertel, Hälfte, einfach und doppelt wurden insgesamt 440/310, 749/585, 965/1.002 und 1.146/1.666 Korrekturen/Schäden beobachtet. Das sind wiederholte Eingriffe auf denselben Aufgaben. Die Vorgabe enthält weder eine richtige Verfahrensnummer noch die fremde Klassenbezeichnung.

Aus elf lokalen Merkmalen, ihren 66 Produkten und einer Konstanten schätzt der Kopf acht Folgen. Die lineare Kontrolle hat zwölf Eingänge einschließlich Konstante. Der [Lernstand](evidence/pt11/utility11jy/kd_fit.json) enthält beide Modelle, Lage und Streuung sowie Summen auf 6.686 Bytes. Die lokale Wahl benötigt keine alte Schule und keine neuen Kreuzprüfungen. Nach der Wahl genügt für die Ausführung der JO-Kopf mit 20 × 2.048 ganzzahligen Gewichten und zwölf Bytes Kopfzeile, insgesamt 163.852 Bytes. Die Eingabekodierung und die lokale Bedeutungszuordnung kommen dazu. Um später gezielt widerrufen zu können, müssen die eigenen Lektionen und verbleibenden Quellen getrennt vorliegen. Aus der Summe allein lässt sich kein sicherer Entzug rekonstruieren.

## Hauptvergleich

Je 3.200 Anwendungen in den drei Lagen zehn, zwei und null passende Beiträge, insgesamt 9.600. Es sind acht Schulen auf denselben 400 Eingaben, keine 9.600 unabhängigen Anfragen. Alle Spalten beziehen sich auf den Eigenstand nach Revision. Die letzten beiden zählen Vergleiche KD minus jeweilige Zeile und den Rest nach Streichen der beiden besten Schuldifferenzen.

| Verfahren | Treffer | Repariert | Verloren | Siege / Niederlagen KD | Rest |
|---|---:|---:|---:|---:|---:|
| Eigen | 7.884 | 0 | 0 | 3 / 5 | −16 |
| JU Viertel | 7.894 | 135 | 125 | 3 / 4 | −17 |
| JU Hälfte | 7.815 | 195 | 264 | 8 / 0 | +37 |
| JU einfach | 7.693 | 240 | 431 | 8 / 0 | +118 |
| JU doppelt | 7.461 | 258 | 681 | 8 / 0 | +273 |
| JX | 7.788 | 211 | 307 | 8 / 0 | +59 |
| JX Hälfte | 7.864 | 170 | 190 | 6 / 2 | +2 |
| JY | 7.877 | 151 | 158 | 4 / 4 | −11 |
| Konstante | 7.815 | 195 | 264 | 8 / 0 | +37 |
| Linear | 7.890 | 143 | 137 | 4 / 4 | −18 |
| KD | 7.886 | 153 | 151 | – | – |
| Wahre Zuordnung, Hälfte | 7.911 | 120 | 93 | 3 / 4 | −31 |

KD nimmt 826 Zeilen an, davon 362 von 384 möglichen richtigen Zuordnungen. 464 Zuordnungen treffen eine andere Klasse. Die gewählten Stärken verteilen sich auf 458 Viertel, 313 Hälften, 27 einfache und 28 doppelte Beiträge. Die lineare Variante liegt vier Treffer vor dem aufwendigeren Modell. Nach Entfernen von A bleiben 7.906 Treffer. Das gilt für diese eine Richtung des Entzugs. Beide Richtungen wurden gegen einen neuen Einzelaufbau geprüft.

| Angebote | Vorher, KD minus eigen | Nachher, KD minus eigen | Nachher richtig zugeordnet / aktiv |
|---|---:|---:|---:|
| 20 passende Zeilen | offen | +67 | 607 / 607 |
| Zehn | +37 | +1 | 301 / 405 |
| Zwei | offen | +3 | 61 / 238 |
| Eine unter 20 | offen | −2 | 30 / 204 |
| Eine allein | offen | −3 | 25 / 25 |
| Nur fremde Heimanliegen | −9 | −2 | 0 / 183 |
| Nur Bankaufgaben | offen | −6 | 0 / 28 |

Vorher waren 2.537 Antworten pro Lage lokal richtig und nachher 2.628. Nur die beiden vorgesehenen Lagen wurden vor der Revision gemessen. Bei höherem Schadenpreis in der Hauptlage ändern sich auch die gewählten Stärken. Verdopplung führt zu 300 Übernahmen und 50 Korrekturen bei 28 Schäden, Saldo −6. Vervierfachung ergibt 49 Übernahmen, neun Korrekturen und zwei Schäden, Saldo +1. Keine nachträgliche Wahl des Kostenverhältnisses. Das jeweils andere Abschneiden bei seltenen Angeboten und der Rückgang auf den Bankaufgaben verbieten eine generelle Empfehlung.

## Qualitätssicherung

Die Gegenrechnung nutzt eine andere Lösung und rechnet die Anwendung der gebundenen Koeffizienten mit erweiterter Genauigkeit nach. 80 Vergleichsvektoren der fünf Verfahrensvarianten stimmten vorab überein. Nachprüfung aus sechs Dateien und allen 144 Fällen in 121,082 s, regulär und optimiert bytegleich 241.578 Bytes. Die beiden lokalen Messläufe dauerten 116,378 und 120,450 s. Der selbständige Nachbau des Lernstands dauerte hier 16,635 s. Kein Verhältnis dieser Zeiten ist eine Laufzeitgarantie. 14 Archiv- und acht Modellveränderungen wurden erkannt.

[17 Modelltests](../tests/test_outcome11kd.py) und [fünf Versuchsprüfungen](../tests/test_assess11kd.py) decken unter anderem die 160 disjunkten Folgen je Stärke, falsche Gewichte, negative Schätzungen, große Preise, Gleichstände und den abgetrennten Entscheidungsweg ab. Eine konstante Spalte aus dreimal 0,1 hatte zuvor wegen Rundung eine winzige positive Streuung. Beim Export wurde daraus ein ungültiger Nullteiler. Exakt konstante Spalten erhalten jetzt Teiler eins, zu kleine nichtkonstante Streuungen werden vor Ausgabe abgelehnt. Beim Test einer fehlenden zweiten Quelle hätte die Schleife einen früheren Einzelwert fortschreiben können. Sie verlangt jetzt genau zwei Geber für jede Vergleichslage. Der tatsächliche Versuch lieferte durchgehend zwei. Vertauschte Prüfantworten und absichtlich falsche wahre Zuordnungen ändern keine operative Entscheidung.

[KG](PT11KG_RESULTS.md) untersucht anschließend, ob der Empfänger die gemeinsame Wirkung beider Quellen vor ihrer Übernahme besser aus späteren eigenen Beobachtungen beurteilen kann.
