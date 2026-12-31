# PT11JA und JB · Kombination selbst gelernter Zifferngewichte

Folgeversuch nach den UCI-Ergebnissen von [IY](PT11IY_PLAN.md), vor dem Zugriff auf die neuen MNIST-Prüfbilder. Bei UCI gewinnt die einfache Mischung separat gelernter Ridge-Zeilen unter sauberen Bedingungen. IS schützt gegen vertauschte Zuordnungen. Wir prüfen, ob der Empfänger direkt Verlässlichkeit und Orientierung von Ridge-Beiträgen aus eigenen Anwendungen erlernen kann. UCI bleibt Entwicklungsmaterial. Die bisherigen MNIST-Ergebnisse liegen beim Planen noch nicht vor.

**JA · Gemeinsame Gewichte aus unabhängigem Unterricht**

1. Zwei separat trainierte Ridge-Zeilen und eine lokale Zeile je Ziffernpaar aus der IY-Aufteilung. Aus drei eigenen Bildern jeder Klasse einen gemeinsamen Ursprung bilden. Die Geber besitzen nur ihre eigenen Bilder und diese Zentrierung. Die Übertragung umfasst die beiden Zeilen. Der Empfänger bekommt keine Geberbilder.
2. Die eigene Erfahrung auf den 18 lokalen Anwendungen pro Paar zählen. Prognosen des Gebers vor der Bewertung festhalten. Je Quelle Übereinstimmung mit eigener Erfahrung, Abstand, Übereinstimmung mit den übrigen Beiträgen und widersprechende Stimmen nutzen. Keine Störkennung oder externe Korrektur der Orientierung.
3. Nur in den ersten 1.100 UCI-Bildern auf acht zusätzlichen Schulen 27528–27535 lernen. Acht weitere bezahlte Anwendungen je Klasse und Paar für die Ziele. Unterricht, Zusatzaufgaben und Geber je Schule disjunkt. Schulen verwenden zum Teil dieselben Bilder. Ein ausgeführter binärer Versuch mit Korrektheitsrückmeldung genügt auch für die Bewertung anderer zuvor abgegebener Stimmen.
4. Eine gemeinsame Regression für den erwarteten vorzeichenbehafteten Erfolg der einzelnen Quelle auf neuen Beispielen. Positive Werte stärken, negative kehren die Richtung um, eine Schätzung nahe null schwächt. Die Kombination mit der lokalen Zeile ist der Hauptkandidat.
5. Als starke Kontrolle jede Richtung bei einer Mehrheit lokaler Fehler umkehren, sonst unverändert mischen. Die neutrale Stimme wird beibehalten.
6. Bei denselben Prognosen den Einfluss direkt proportional zur beobachteten Differenz aus richtigen und falschen Antworten skalieren. Als zweite Kontrolle nur positives Gewicht zulassen.
7. Die gelernte Regel ohne negative Gewichte, ohne Zeile des Empfängers und mit nur einer Quelle abtragen. Getrennt ausweisen, wann der Verzicht auf fremde Gewichte hilft.
8. Vier gepaarte Lagen. Beide Geber passen, einer je Paar ist umgekehrt, einer stammt von einem anderen Ziffernpaar, oder eine Kombination dieser Fehler betrifft jeweils 15 Paare, 15 bleiben intakt. Bei fremden Paaren zwei andere Ziffern derselben Schule aus demselben Geberpool nutzen. Die Auskunft des Empfängers zur Zielaufgabe bleibt korrekt.
9. Die IS-Regel aus dem vorigen Versuch auf denselben Aufgaben als Referenz für den bisherigen Stand prüfen. Die lokale Regression und das einfache Mittel aller drei Ridge-Zeilen ebenfalls mitführen.
10. Die 45 endgültigen Zeilen je Weg inklusive Zentrierung isoliert anwenden. Gegen unabhängige Rekonstruktion aus den getrennten Bildmengen prüfen. Nach Entzug verbleibende Gewichte neu schätzen und Antworten ohne die entfernten Zeilen vergleichen.

**JB · Neue Schulen und Behalten früherer Fähigkeiten**

1. Entwicklungsprüfung auf acht neuen Unterrichtsteilungen 27536–27543 der UCI-Bilder, gleiche bereits bekannte 697 Prüfbilder. Alle Regeln einfrieren. Diese Zahlen sind keine unabhängige Bestätigung.
2. Übertragung der UCI-Kalibrierung auf acht MNIST-Schulen 27544–27551. AV-Aufbereitung. Die Trainingsklassen beginnen erst nach den ersten 1.000 offiziellen Trainingsbildern je Ziffer. Aus der offiziellen Prüfung je Ziffer Bilder mit Index 100 bis 299 innerhalb dieser Klasse. Diese 2.000 Bilder sind von der vorherigen IY-Prüfung disjunkt.
3. Beiträge einzeln entfernen und die Reihenfolge der Quellen tauschen. Der Empfänger muss mit denselben verbleibenden Quellen exakt dieselben Gewichte bilden. Kosten einer vollständigen Entfernung gegenüber einer passenden oder gestörten Kombination getrennt ausweisen. Alle unberührten Paare müssen unverändert bleiben.
4. Antworten als vollständige Ziffer, Fehler je Zielklasse und Gleichstände messen. Pro Störungsgrad mehr korrekte Ziffern und mehr gewonnene als verlorene Schulen gegen jede vollständige Kontrolle sowie keine Einbuße gegen die einfache Ridge-Mischung bei sauberen Quellen als Kriterium. Auch das Abschneiden der einfachen Verfahren berichten. Bei unterschiedlicher Entscheidung zwischen unabhängiger und isolierter Rechnung den Nachweis sperren.

Klassenzuordnung und Struktur der Paaraufgaben stammen aus dem Versuchsaufbau. Kein Transfer der Bilder in die aktive Population. Kein Anspruch auf allgemeine Sprach- oder Bildkompetenz.
