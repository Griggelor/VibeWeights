# Lokaler Gedächtnisdialog

Im ausgecheckten Forschungszweig mit installiertem Paket aus dem Projektverzeichnis starten.

```sh
python -m vibeweights.memory_chat --journal demo.sqlite --owner alice --world nord-fiction --session eins
```

Nacheinander eingeben und die Bestätigungsfragen prüfen.

```text
Die Farbe von Luma ist rot.
Ja
Der Standort von Luma ist Bonn.
Ja
Und die Farbe?
Jetzt Farbe: blau
Ja
Ende
```

Mit demselben Journal, Besitzer und derselben Welt und mit --session zwei neu starten. „Welche Farbe hat Luma?“ liefert blau, „Und der Standort?“ liefert Bonn. Eine andere Welt kennt Luma zunächst nicht. Namen sind schreibungsabhängig, Werte und Namen jeweils ein Wort. Die Kurzformen beziehen sich auf das letzte abgefragte oder bestätigte Objekt innerhalb dieses Prozesses. Nein verwirft die Übernahme. Auch abgelehnte Vorschläge bleiben als Hypothesen im Journal.

Nur fiktive Testdaten verwenden. Besitzer und Welt sind lokale Zuordnungen, keine Anmeldung oder Verschlüsselung. Die Grammatik übersetzt die Eingabe in bestehende Journaloperationen. Es gibt keine automatische Gewichtsanpassung, freie Sprachinterpretation oder kausale Vorhersage. Keine externe Modellverbindung erforderlich.
