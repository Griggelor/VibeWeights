# PT11HT · Aus den Fehlern der eigenen Handlung lernen

[Versuchsplan](PT11HT_PLAN.md) · [Lernkopf](../src/vibeweights/choice11ht.py) · [Versuch](../scripts/choice11ht.py) · [Tests](../tests/test_choice11ht.py) · [Belege](evidence/pt11/choice11ht/ht.json) · [Nachrechnung](evidence/pt11/choice11ht/verify_ht.py) · [Folgeprüfung HX](PT11HX_RESULTS.md)

**Die Mischung erfüllt das vorab festgelegte Kriterium in drei von sechs Lagen.** Bei zwei davon kehren sich die Gewichte exakt um. Die Vorsprünge der vollständigen Mischung gegenüber der Variante ohne die wachsende Korrektur sind klein. Für stabile Aufgaben ist die fortlaufende Korrektur des GP2-Startkopfs allein die stärkste Kontrolle.

## Ablauf

96 Starts 25056–25151. Je Start dieselben vier Tätigkeiten in zwei Regelfamilien mit drei Verläufen. Die Aufgaben sind wie bei [HL](PT11GZ_RESULTS.md) lineare Entscheidungen mit neun Eingängen. Die gezogenen Richtungen mit ungleichen Beträgen zwischen eins und sieben liegen außerhalb der vorgegebenen Gitter. In der zweiten Familie sind nur drei der neun Achsen aktiv. Geber passen zum Anfang. Alle Wege sehen dieselben 14 Anfangsbeobachtungen, acht gekauften Zeilen, zwei eigenen Fragen und 16 weiteren eigenen Lektionen. Anschließend bekommt die am wenigsten angefragte Tätigkeit vier neue Kontakte, die anderen je zwölf. Die Prüfung umfasst pro Lage 2.304 Einzelaufgaben und 2.304 vollständige Dreieraufträge. Die vier Tätigkeiten sind nicht vier unabhängige Starts. Einzeltreffer bei der seltenen Tätigkeit maximal 576, bei unveränderten Tätigkeiten unter Wechsel 1.152.

Vor jeder neuen Beobachtung sagen neun Köpfe je ein Bit voraus. GP2 aktualisiert seine Gewichtung, der lokale Weg summiert nur Eigenlehre. Zwei endliche Räume mit 512 und 1.184 Richtungen lernen jeweils fortlaufend und alternativ mit der Wechselregel HL. Hinzu kommen die letzten vier Beobachtungen im größeren Raum, der negierte GP2-Startkopf und eine wachsende lineare Korrektur. Letztere beginnt mit der normierten GP2-Zeile. Reicht der Abstand zur Grenze in Richtung des beobachteten Vorzeichens nicht für 1/8, projiziert sie entlang des Eingangs auf diesen Abstand. So können Zwischenrichtungen entstehen. Der Merkmalsraum selbst bleibt vorgegeben.

Nur die Aktion der Mischung gelangt zur Umgebung. Aus ihrem Bit und dem beobachteten Erfolg folgt im binären Labor das richtige Bit. Eine weitere Anfrage ist überflüssig. Bei späterer oder mehrdeutiger Evidenz wäre ein anderer Rückmeldevertrag nötig. Je Tätigkeit werden die Gewichte richtiger Vorhersagen verdreifacht. Ein Anteil von 1/32 der Gesamtmasse fließt gleichmäßig an alle Wege zurück, damit auch lange verdrängte Erklärungen zurückkehren können. Zur Ausgabe werden die L1-normierten Zeilen mit diesen Massen gemischt. Nullzeilen tragen keine Amplitude bei, ihre Vorhersage ist wie bei jeder Gleichheit Bit null. Die Variante ohne Projektion führt ihre eigene Rechnung über dieselbe Folge. Lernkopf und Auswahlzustand bleiben beim Empfänger. Der exportierte GM-Kopf enthält vier Gewichtszeilen und belegt 520–550 Byte.

## Vollständig gelöste Aufträge

Je Zelle dieselben Starts. Die letzte Spalte zählt gewonnene und verlorene Starts gegen die nach Gesamtzahl stärkste Kontrolle. Für das Urteil zählen sämtliche Kontrollen.

| Regel und Verlauf | Mischung | Ohne Projektion | Projektion | GP2 | HL erweitert | Einfaches Mittel | Siege / Niederlagen |
|---|---:|---:|---:|---:|---:|---:|---:|
| Ungewohnt gewichtet, stabil | 1.566 | 1.491 | 1.713 | 1.662 | 1.239 | 1.369 | 17 / 59 |
| Ungewohnt gewichtet, Umkehr | 1.228 | 1.226 | 537 | 188 | 946 | 687 | 28 / 25 |
| Ungewohnt gewichtet, schleichend | 969 | 924 | 961 | 762 | 854 | 920 | 43 / 36 |
| Drei Achsen, stabil | 2.197 | 2.143 | 2.203 | 2.136 | 2.173 | 1.933 | 34 / 26 |
| Drei Achsen, Umkehr | 1.746 | 1.736 | 638 | 142 | 1.416 | 871 | 24 / 19 |
| Drei Achsen, schleichend | 1.184 | 1.173 | 1.109 | 841 | 1.200 | 1.141 | 38 / 35 |

Für beide Umkehrungen und den schleichenden Wechsel bei ungleichen Beträgen steigt die Trefferzahl bei mehr gewonnenen als verlorenen Starts gegen jede Kontrolle. Ohne die zwei größten positiven Startdifferenzen gegen die stärkste Kontrolle verbleiben −4, +4 und −5 Aufträge. Diese zusätzliche Empfindlichkeitsprüfung ist explorativ. Das Ergebnis rechtfertigt keine Ablösung der Projektion.

## Fehlalarme und Erhalt

Als Wechselanzeige gilt am Ende mehr als die Hälfte der Masse auf Umkehr und den aktuell neu angesetzten HL-Wegen. Das ist eine Diagnose. Es wird keine frühere Erfahrung gelöscht. Auch ohne Anzeige können sich alle Gewichte ändern. Die alte HL-Regel wählt dagegen unmittelbar einen Schnitt. Eine geringere Alarmzahl allein belegt daher keine bessere Erkennung.

| Familie | Falsche Anzeigen stabil von 384, HL / HL erweitert / HT | Richtige Anzeigen Umkehr von 192, HL / HL erweitert / HT | Richtige Anzeigen schleichend von 192, HL / HL erweitert / HT |
|---|---:|---:|---:|
| Ungleich | 22 / 12 / 0 | 179 / 175 / 137 | 98 / 82 / 7 |
| Drei Achsen | 27 / 0 / 0 | 166 / 170 / 144 | 73 / 77 / 9 |

Bei beiden Wechselarten erreicht die Mischung in der ungleichen Familie 982 von 1.152 richtigen Einzelantworten auf unveränderten Tätigkeiten, die Projektion erreicht 1.033. Bei drei aktiven Achsen sind es 1.125 zu 1.137. Selten geübte Tätigkeiten liefern in der Reihenfolge stabil, Umkehr, schleichend 478, 411 und 420 Treffer sowie 543, 472 und 429. Die [vollständige Auswertung](evidence/pt11/choice11ht/compare.py) zählt alle zwölf Wege.

Bei abrupter Umkehr wechseln die Gewichte nach vier beziehungsweise einem Kontakt das Vorzeichen. Wegen Gleichständen behalten in der ungleichen Familie 123 der 4.624 Prüfpositionen betroffener Tätigkeiten das bisherige Bit. Beim allmählichen Wechsel interpoliert die Umgebung bis zur neuen Richtung. Eine Vorprüfung fand bei Start 25110 für Einsatz mit drei aktiven Achsen dieselbe Richtung erneut. Eine unveränderte Regel wird jetzt erneut gezogen. Der vollständige Neulauf änderte genau diesen einen von 576 Fällen. Der Test hält den Fehlerfall fest. Die unabhängige Nachrechnung rekonstruiert alle 23.040 Aktionen, einschließlich der vorgeschalteten Stimmen und sämtlicher Prüfmasken.
