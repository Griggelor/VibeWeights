# PT11FC · Gemeinsame Wiederaufnahme

Ausgangspunkt ist EX mit optionalem EX2 auf 456d433d. EX kennt Dateikennungen. Nach Quellenwechsel kann der Host eine umsortierte Fassung desselben Belegs erneut zulassen. Diesen Fall zuerst mit EX reproduzieren.

**Hypothese.** Ein abnehmbarer Bewertungsstand je Register lässt sich mit einem einzelnen zusätzlichen SQLite-Datensatz an die aktuelle EX-Sicht binden. Die Bewertung muss nach Prozessneustart dieselbe Prüfung durchlaufen. EX bleibt für Antworten und Mitgliedschaft zuständig. Eine isolierte Änderung von EX oder der Bewertung muss eine alte Schreibabsicht stoppen. Widerruf entfernt genau das bewertete Mitglied und den Kandidaten zusammen. Abnehmen allein erhält den EX-Stand.

**Gegenproben.** Bei 1, 2 und 4 aktiven Beiträgen gegen EX-Vollwiedergabe, EX2 und die separat vorgegebene EU-Menge vergleichen. Konkurrierende Änderungen, Fehler vor Commit, korrigierte Herkunft, Quellenwechsel, falsche Generation, umgeordnete Belege, ungültige Bewertung und erneuten Start prüfen. Eine verlorene Änderung, ein verdeckter falscher Beitrag oder eine Wiederbelebung sperrt den Versuch. Der Host verantwortet echte Herkunft und Aktualität zuvor ungesehener Daten. EX-Altzugänge bleiben für Vergleich und Kompatibilität verfügbar.

**Messung.** Kaltes Öffnen des Registers mit Wiedergabe, wiederholte Lesezugriffe, Bewertung, Aufnahme und Widerruf getrennt messen. Datei- und Nutzdatengrößen getrennt ausweisen. Keine Optimierungszusage, keine Aktivierung in Population oder Kern. Zwei Hash-Starts müssen denselben JSON-Bericht erzeugen. Laufzeiten gehen an stderr.
