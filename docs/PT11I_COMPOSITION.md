# PT11I7 · Kann ein Kopf sein eigenes Angebot erweitern?

21. Dezember 2026 · Zusatzplan zu [I1–6](PT11I_PLAN.md). Die erste Reihe läuft. Ihre Ergebnisse gehen weder in die Rangfolge noch in die Daten dieser Reihe ein.

16 neue Starts 1221 bis 1236, pt11i7-v1. Gleiche Übungs-, Wahl- und Nachprüfungsbudgets in Stable, Return und Xor wie in I1–6. Die beiden Wachstumsbreiten treten einzeln zur Wahl an und werden jeweils nachgeprüft. Drei Anfangsschritte sind kombinierbar. L übt den bisherigen Kopf zweimal. G und W erweitern ihn um ein Neuron der Breite 0,35 bzw. 0,8 und trainieren die radialen Gewichte einmal. Bei erschöpften Zentren entfällt lediglich das Hinzufügen. Alle Wege von I1–6 bleiben verfügbar.

Die Köpfe starten ohne Kombination. Für jeden geprüften Schritt und jedes geprüfte Programm merken sie sich privat den Brier-Vorteil gegenüber Abwarten auf denselben zwei späteren Fällen. Ein Präfix ist ein bereits geprüftes Programm einschließlich der Einzelschritte. Ein Vorschlag verlängert ein Präfix um einen bereits geprüften Einzelschritt. Das Programm arbeitet der Reihe nach auf demselben lokalen Block. Es erhält weder frische Antworten noch fremde Modelle oder Schreibrechte an der Basis. Auch abgelehnte Programme dürfen weiterentwickelt werden. Ein Programm derselben Buchstabenfolge erhält seine bisherige Wahlkorrektur zurück.

- Learned schlägt das Paar mit dem größten Mittel der beiden geschätzten Vorteile plus 0,05 / (1 + Zahl der Prüfungen der resultierenden Folge) vor. Jede Schätzung ist die Summe der bisherigen Vorteile geteilt durch ihre Anzahl plus zwei neutrale Fälle im Nenner. Gleichstände nach zwölf Dezimalstellen in Reihenfolge der ersten Beobachtung des Präfixes und dann L, G, W.
- Random zieht gleichverteilt unter allen jeweils möglichen Paaren der eigenen Geschichte. Gleiche Zahl an Vorschlägen und dieselbe maximal finanzierte Länge. Die tatsächliche Länge und Rechenarbeit dürfen sich unterscheiden.
- Fixed hat dieselben einzelnen Lernwege und dieselbe nachträgliche Korrektur, ohne Kombinationsvorschlag.

Der Host finanziert einen zusätzlichen Vorschlag je Runde ab der zweiten und bis zu vier Schritte pro Vorschlag. Das Vorschlagsverfahren hat keine fest eingebaute Längengrenze. Die Operationen sind vom Host implementiert. Die Köpfe dürfen selbst neue Folgen finden, keinen beliebigen Quelltext ausführen.

Vorabkriterium für einen allgemeinen Vorteil der erfahrungsbasierten Kombination ist in jeder der drei Lagen mehr gemeinsame Treffer nach 32 Runden und mindestens neun von 16 Startsiegen jeweils gegen Fixed und Random. Getrennt erfassen, welche Folgen tatsächlich entstehen, gewählt und ausgebaut werden, was sie kosten und ob sie zu besseren Ergebnissen führen. Widerruf von Übung oder späterem Urteil wie in I1–6 einschließlich der nachfolgenden Programmvorschläge. Keine Änderung der Rechte, keine automatische Freigabe.
