# PT11L6 · Eigene Bewertungsregeln behalten und erneut vergleichen

21. Dezember 2026 · [Gemeinsamer Plan](PT11L_PLAN.md)

Starts 1541–1556, pt11l6-v1. Sobald ein Urteil über die eingefrorenen Angebote vollständig ist, erzeugt jeder Kopf aus allen bisherigen vollständigen Urteilen eine neue Gewichtung. Er minimiert die Summe der quadrierten Abweichungen zwischen vorhergesagten und später gemessenen Fehlerdifferenzen für alle ungeordneten Paare innerhalb derselben Quellrunde. Hinzu kommt der quadrierte Abstand zum ursprünglichen Gewichtsvektor (1, 0, …, 0). Ein gemeinsamer Fehler aller Kandidaten kann dadurch keinen Rangvorteil vortäuschen.

Die sieben Eingaben entsprechen dem Bewerter aus L1–4 mit zwei Änderungen. Die Überraschung wird mit dem Abschnittsfehler multipliziert, der Widerspruchszustand mit dem heutigen Kontrollfehler. Beide Größen wären innerhalb einer Runde sonst für alle Kandidaten identisch. Jede erzeugte Regel empfiehlt den Kandidaten mit kleinstem Skalarprodukt. Sie erhält erst in der Folgerunde eine Stimme und startet dann mit neutraler Korrektur. Alle Versionen bleiben unverändert und werden mit ihrem eigenen Namen auf späteren Fällen weiter beobachtet. Bei Gleichstand zuerst die drei bisherigen Methoden und danach die älteste passende Version. Der Kopf lernt eigene Parameter in einer vom Host vorgegebenen Klasse von Funktionen. Er führt keinen erzeugten Programmcode aus.

- Invent darf alle drei Grundmethoden und alle jemals gelernten Versionen wählen.
- Latest hat die Grundmethoden und jeweils nur die jüngste Version zur Wahl.
- Fixed wählt ausschließlich zwischen den Grundmethoden.
- Alone folgt immer der neuesten Version, vor deren Existenz Raw.

Alle vier Varianten führen die Schattenvergleiche weiter. Die Zahl der verfügbaren Versionen hat keine eingebaute Obergrenze. Die Rechenkosten steigen mit den verfügbaren Regelversionen und bisherigen Beobachtungen. Vorteil von Invent erfordert Siege gegen alle drei Kontrollen in allen vier Lagen nach dem gemeinsamen Maßstab. Getrennt zählen, wie viele verschiedene Gewichtungen tatsächlich entstehen, wie viele unterschiedliche Empfehlungen sie aussprechen und ob ein gewählter neuer Ratgeber jemals einen anderen Weg als alle drei bisherigen empfiehlt. Unterschiedliche Zahlen allein belegen keine neue Verhaltensweise.
