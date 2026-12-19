# Dialog 03 · Mehrere Objekte und explizite Klärung

Aufbauend auf #892, Commit b93572e3ed025f2f59c6ab52e861b2fa29686b17.
Die bestehende explizite Grammatik und ihre Ja/Nein-Freigabe bleiben der
Ausführungspfad. Zusätzlich versteht der Chat genau die Formen „Welche Farbe
hat sie?“, „Wo ist er?“ (auch er/sie/es) sowie „Die Farbe von ihr ist grün.“
und „Der Standort von ihm ist Bonn.“ (auch ihm/ihr). „Korrektur:“ kann einer
unterstützten Eingabe vorangestellt werden.

Bei jedem dieser Pronomen fragt der Chat nach einem Objektnamen. Bis zur
Namensangabe schreibt die Klärung nichts ins Journal; Ja, Nein, Pronomen und
mehrteilige Angaben sind keine Namen. „Abbruch“ verwirft die Klärung. Ein
gültiger Name löst die entsprechende explizite Frage bzw. einen Vorschlag aus.
Eine Änderung braucht danach weiterhin ein eigenes Ja; Nein verwirft sie.
Bereits genannte Namen werden als unverbindliche Orientierung angezeigt,
höchstens 16 pro Chat. Auch bei nur einem Kandidaten wird immer gefragt.
Die Liste ist flüchtig, sitzungsgebunden und keine Identitätsauflösung.
Die bisherigen kontextbezogenen Kurzformen „Und die Farbe?“ und „Jetzt
Farbe: …“ behalten ihre vorhandene Bedeutung.

Nicht unterstützte Pronomenformen werden nicht geraten. Pronomen als Objekt
oder Wert der expliziten Grammatik werden abgewiesen. Im optionalen
„Sprache:“-Pfad blockiert der Host persönliche Pronomen vor dem Modellaufruf.
Das ist ein konservativer Filter, keine vollständige deutsche Grammatik oder
Garantie gegen jede Mehrdeutigkeit in freier Sprache. Fragen und Vorschläge
bleiben auf Person und fiktive Welt begrenzt; das bestehende Journal prüft
bei Übernahme die erwartete Revision und lehnt konkurrierende Änderungen ab.

Der neue Test benutzt echte Application-Instanzen und ein SQLite-Journal,
ohne Modell: mehrere Objekte, Ablenkung, Klärung und Abbruch, Ablehnung und
bestätigte Korrektur, zweite Welt, konkurrierende Änderung sowie erneutes
Öffnen der Anwendung. Er prüft auch, dass eine ungeklärte Referenz noch
keinen Journal-Turn erzeugt. Lauf im vollständigen Repository:

```sh
python -m pytest tests/test_memory_chat_episode.py tests/test_memory_chat.py tests/test_memory_chat_semantic.py
```

Diese Prüfung testet den Host und behauptet keine Modellleistung.
