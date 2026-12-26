# PT11BM · Widersprechen sich die Sensoren systematisch?

[Ausgangsverfahren](VOICES11BM_PLAN.md) · Vorabfestlegung für eine unabhängige Erweiterung. Bekannt war der durchgelassene Schritt bei 2 und 3. Die übrigen Vertauschungen sind die eigentliche Gegenprobe.

## Regel vor dem Lernen

Alle 300 verfügbaren Paare werden vor dem ersten Lernschritt mit den unveränderten Sensoren gelesen. Die letzten 100 fließen hier in die Entscheidung zum Abbruch ein, wie bisher bleiben sie aus der Gewichtsänderung ausgeschlossen. Kein Zugriff auf Sollwerte, Herkunft, Sprecher, Testmaterial oder den eingegriffenen Bereich.

In einer Zähltabelle C stehen die häufigsten Antworten des Bildlesers als Zeilen und die häufigsten Tonantworten als Spalten. Je Paar zählt genau eine Stimme je Sensor, ohne Schwelle. Wir prüfen für alle 45 Kombinationen i < j, ob eine einfache Vertauschung der beiden Ausgänge die Übereinstimmung mindestens so gut wie die bestehende Zuordnung erklären würde.

- Ist C[i,j] + C[j,i] mindestens so groß wie C[i,i] + C[j,j], bleibt der Hörer unverändert. Auch Gleichstand ist fehlende Evidenz für die Zuordnung.
- Zum Vergleich zählen wir auch, wann beide Richtungen einzeln die jeweilige Diagonale strikt übertreffen. Nur die Summenregel entscheidet. Sie kann einseitige Ausfälle erkennen und könnte gerade deshalb brauchbare Schritte verweigern.
- Bei unauffälligen Daten entscheidet die bestehende Auswahl unverändert. Weder Umbenennung noch automatische Reparatur der Zuordnung.

## Prüfung und Urteil

Gleiche sechs Hörermodelle, Startwerte, Bildzeilen, Tonfolgen und Teilungen wie in der Stimmenprüfung. Für jede Stimme sauber und mit allen 45 möglichen Einzelvertauschungen. Pro Störung erhalten die beiden Klassen im Lernteil jeweils die 20 Bilder der anderen Klasse und im Auswahlteil jeweils deren zehn Bilder, jeweils beim gleichen Aufnahmeindex. Jede andere Zeile bleibt identisch. Nur der Versuchsaufbau kennt die Klassen zum Paaren, die Endwertung kennt sie zum Zählen. Separat stets auch die bisherige Auswahl ohne vorgeschaltete Prüfung ausführen. Dafür bleiben die 200 Lernpaare, 100 Auswahlpaare und 250 Reservetöne dieselben.

Primärziel sind **keine schädlichen durchgelassenen Änderungen** und **höchstens eine zusätzlich verhinderte saubere Änderung**. Als schädlich zählt schon eine vorher richtige, nun falsche Antwort in der gestörten Zweiergruppe der neuen Stimme, unabhängig von Nettogewinnen. Strenger separat ausweisen, ob überhaupt irgendeine Störung zur Änderung führte und ob Treffer in den übrigen oder vertrauten Klassen verloren gingen. Keine automatische Freigabe bei Restfehlern. Fehlende Daten, abweichendes Material, nicht identische Basismodelle oder Neustartabweichungen sperren die Interpretation.

Alle 270 Fälle einzeln mit gewählter Schrittweite und gewonnenen wie verlorenen Treffern gegenüber dem eingefrorenen Hörer ausweisen. Neue Stimme gesamt 200 und betroffene Gruppe 40 Töne, bekannte Stimmen 500 und betroffene Gruppe 100 Töne. Jede akzeptierte Änderung auf sauberen Paaren ohne Bildmaterial und Spender neu laden und alle 700 Wahrscheinlichkeitsvektoren exakt vergleichen. Die 45 Störungen pro Stimme nutzen dieselben Aufnahmen. Sie sind keine unabhängigen neuen Probanden. Nur Aussagen zu Vertauschungen vollständiger Klassen unter dieser Paarbildung.
