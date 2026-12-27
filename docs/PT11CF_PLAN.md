# PT11CF · Vorabplan für Einzelkorrektur und Widerruf

Ausgang 968b96dd. Labor auf [BZ](PT11BZ_RESULTS.md) mit beiden CE-Kodierungen. Keine Sprache, kein Studio, kein Eingriff in die aktive Population. Hypothese ist, dass drei gelernte Richtungen für eine einzelne Korrektur ausreichen, ohne Nachbarn zu verändern. Gegenhypothese ist, dass eine einfache Umleitung oder die vollständige Objektzeile besser schützt.

## CF1

Je Kodierung Seeds 132800 bis 132804, dieselben BZ-Welten. 96 Identitäten, vier Werte, 16 Kombinationen zweier Rotationen. Je Klasse die letzte Identität ganz vom Training ausschließen. A, B, C sind die ersten Objekte der Klassen 0, 1, 2. Die letzten vier Kombinationen je Zielobjekt in sämtlichen Trainingsbedingungen zurückhalten. Mit 92 × 16 − 12 Fällen je Bedingung 96 Epochen wie BZ, letzter Batch verkürzt. Dichte orthogonale Mischung wie CE. Keine Rückrotation im Lerner. Neue Kombinationen prüfen nur synthetische Variation.

Je Revision eine Mitteilung (Objekt, neuer Wert) bei Bewegung 0, keine weiteren Zielantworten. Neuer Wert ist der erste Wert verschieden von bisherigem und zurückgehaltener expliziter Angabe. Alle Arme dürfen dieselben drei bekannten Referenzobjekte je Klasse (ohne A, B, C), alle bekannten Objektcodes und das Basismodell nutzen. Keine Auswahl nach Prüfergebnis. Vergleiche je Revision

- unverändert und externe Ausnahmetabelle, die bei fehlender Angabe auf das erste Referenzobjekt des Zielwerts umlenkt
- Kopie der vollständigen gelernten Eingangszeile dieses Referenzobjekts, bei Mischung als äußeres Produkt mit dem Objektcode
- einmalige Projektion derselben Differenz auf drei Hauptachsen der bekannten Objektbeiträge ohne A, B, C, zusätzlich drei zufällige orthonormale Achsen als Kontrolle
- ein gemeinsamer Gradientenabstieg über alle Gewichte und Biaswerte mit Kreuzentropie und Schrittweite 0,1.

Kosten vergleichen über gemeinsame Basisbytes, gespeicherte Revisionen, geänderte Skalare, Breite der Projektion, Zahl der Lernschritte und Wiederholungen. Keine Laufzeitaussage. Bei unvollständiger Serie, nicht endlichen Werten oder fehlerhaftem Neustart abbrechen.

## CF2 und Entscheidung

Stände A, AB, ABC, AC nach Entzug von B. Speichern und je Stand im frischen Prozess mit getrennt vom Original aufgebautem Referenzzustand vergleichen. Nach Neustart aus Basis und verbliebenen Revisionen erneut aufbauen. Abhängige Folgeversion desselben Objekts muss vor Entzug zum Veto führen. Eine aktuelle explizite Angabe hat fachlich Vorrang, auch vor der Revision. Dauer gilt vom Eintrag bis zum Widerruf. Die spätere unabhängige Lektion ist C.

Je Kodierung und Stand über fünf Seeds mindestens 95 % ursprünglicher Abruf und expliziter Antworten auf bekannten Objekten als Voraussetzung. Mindestens 95 % Treffer aktiver Ziele separat bei bekannten und zurückgehaltenen Kombinationen. Höchstens 1 % Bruttoverlust unter bisher richtigen Antworten je Schutzgruppe (nicht aktive Objekte der Ausgangs- und Zielklassen, nächste Nachbarn nach gelernten Objektbeiträgen, alle übrigen bekannten Objekte insgesamt, explizite Gegenangaben auf aktiven und anderen bekannten Objekten, unbekannte Objekte mit expliziter Angabe). Unbekannte ohne Angabe nur auf Antwortwechsel prüfen, da kein gelernter Sollwert verfügbar ist. Für AC zusätzlich B gegen Original auf Bruttoverlust prüfen. Keine Verrechnung mit Zugewinnen. Beste einfache Kontrolle nach Schutz und Zieltreffern ausweisen. Bei Gleichstand kein Qualitätsvorteil. Nur bei bestandenen Grenzen in allen Ständen als Kandidat weiterführen.
