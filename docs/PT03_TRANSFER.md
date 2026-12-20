# PT03 · Gewichtsvergleich nach neuer Vorprüfung

20. Dezember 2026 · [Vorprüfung](PT03_PLAN.md) · [Unveränderte Lernziele, numerische Schranken und Stufen](PT02_COMPARISON.md) · [Steuerung](../scripts/transfer03.py)

Dieses Experiment ist vom früheren PT02-Lauf getrennt. Dessen ursprünglicher Einstieg bleibt gesperrt. Die Vorprüfung der neuen Anwendung ist Voraussetzung für den Versuch. Bei der Prüfung der Gewichte gibt es **keinen** Zugriff auf die Auswahlfunktion, das Journal, einen zweiten Experten oder die Regeltexte.

## Vor dem ersten Update

1. Beide Messreihen mit beiden Reihenfolgen müssen die [PT03-Kriterien](PT03_PLAN.md) erfüllen. Der neue Einstieg überprüft sie bei jeder Stufe erneut. Nur Übungsfragen aus der [bereits fixierten zweiten Materialfassung](pt02_scope_manifest.json) werden zuerst geöffnet. Deren Vorprüfungsfragen werden weder zum Üben noch zur erneuten Entscheidung verwendet. Die neuen PT03-Objekte gehören ebenfalls nicht zum Lernmaterial.
2. Zwei getrennte Runner laden das unveränderte Phi. Freie Antworten auf 24 verschiedene Übungseingaben müssen bytegenau übereinstimmen. Je Familie müssen acht unbelegte Fragen und drei Negativkontrollen mit Unknown sowie die beiden Anker korrekt beantwortet werden. Jeder Fehler führt zu STOP_BASELINE vor der ersten Optimierung. Das ist eine eigene Prüfung der fehlenden Evidenz. Null Treffer auf die verborgene Zuordnung sind hier beabsichtigt.
3. Vor dem Fit jede der 16 Zuordnungen an der bestätigten, exakt ausgewählten Regel überprüfen. Die sechs separat reservierten Enthaltungsbeispiele dürfen keine anwendbare Regel haben. Prüfsumme über alle 22 Beispiele mit ihren Gegenklassen und ihrer Reihenfolge ist `25749b11b87e1f2a6b2d80a778ce400a01613b58f58a1639eba73edaa987b6c0`. Die fünf Prüfkontrollen jeder Familie sind ausgeschlossen.

## Nach erfolgreicher Ausgangsprüfung

Unveränderter [Lernoperator](../scripts/learn_pt02.py) für beide Arme einschließlich numerischer Vorprüfungen, 16 Schritte pro Arm, maximal drei Prozent relative Änderung der letzten MLP-Ausgangsprojektion. Keine weitere Wahl von Lernraten, Schichten oder Zwischenständen. Beide Eingriffe beginnen vom selben vollständigen Modell. Nur der Leser für die vorab festgeschriebene Materialversion ist zusätzlich parametrierbar. Die Standardpfade der alten Messung behalten ihre alte Datenquelle.

Zwei unabhängige Runner je Arm prüfen die gespeicherte Projektion gegen die Rekonstruktion aus dem Delta, den Modellzustand und alle freien Antworten. Nur bei 4/4 vollständigen Übungspaaren und 5/5 Kontrollen in **beiden** Familien darf der Arm zur Entwicklung. Bei keinem erfolgreichen Arm folgt STOP_PRACTICE. Danach pro Familie und Stufe mindestens drei vollständige Paare, wenigstens zwei neue, kein verlorener Einzelfall und alle Kontrollfälle bei Ausgangsmodell und Nachkomme. Auswahl vor Kalibrierung, Vorrang für die Referenz bei gleicher Zahl vollständiger Entwicklungspaare. Je Stufe vollständiger Neustart. Spätere Gruppen bleiben bei jedem Abbruch zu.

Die beiden Lernziele verwenden dieselbe Basis. Der Kern des Vergleichs ist die freie Antwort. Die Entwicklung der Wahrscheinlichkeiten und Verluste hilft bei der Diagnose. Ein einzelner erfolgreicher Versuch würde noch eine unabhängige Wiederholung und Prüfung der Korrigierbarkeit benötigen. Es gibt keine Übernahme in die Population.
