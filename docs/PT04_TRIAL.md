# PT04 · Deutsch unterrichten und zwei gelernte Zuordnungen verbinden

20. Dezember 2026 · [Versuchsaufbau](../scripts/trial_lesson04.py) · [Ergebnis](evidence/pt04/lesson.json) · [Vorgänger PT03](PT03_RESULTS.md)

## Ausprobieren

Python 3.10 oder höher genügt für den kleinen Experten. Im Forschungszweig vom Projektstamm aus einmal bauen und dann starten. Unter Windows kann auch `py` verwendet werden.

```sh
python scripts/build_classroom.py Unterricht.pyz
python Unterricht.pyz --save erste.json
```

Jede Zeile einzeln eingeben. Die Frage nach dem Ziel wurde dem Modell nie als Unterrichtsbeispiel vorgelegt.

```text
In Nord trägt Paket Mira das Zeichen Stern.
Ja
In Nord gehen Pakete mit Stern nach Berlin.
Ja
Wohin geht Paket Mira in Nord?
Ende
```

Die Antwort ist Berlin. Mit `python Unterricht.pyz --model erste.json` kann ein neuer Prozess Fragen beantworten. Mit `python Unterricht.pyz --resume erste.json --save zweite.json` lernt eine Kopie weiter.

```text
Korrektur: In Nord gehen Pakete mit Stern nach Bonn.
Ja
Wohin geht Paket Mira in Nord?
Vergiss das Ziel für Stern in Nord.
Ja
Wohin geht Paket Mira in Nord?
Ende
```

Erwartet werden Bonn und anschließend Unbekannt. Vor dem bestätigten Widerruf exportierte Dateien behalten den früheren Stand. Ohne `--save` ist der Unterricht im kleinen Programm flüchtig. Gespeichert wird beim regulären Beenden. Ein bereits vorhandener Zielpfad wird abgelehnt.

## Was wird gelernt?

Die [deutsche Grammatik](../src/vibeweights/lesson_de.py) liefert aus vollständigen Sätzen Welt, Zuordnungsart, Schlüssel und Wert. Sie versteht begrenzte Varianten und einteilige Namen. Die Welten Nord und Süd, die Paketnamen, Zeichen und Zielorte sind frei wählbar. Jede Aussage und jeder Widerruf verlangt eine Bestätigung. Unklare Sätze werden abgewiesen. Das ist schriftlicher Deutschunterricht innerhalb dieser Grammatik.

Der [kleine lineare Experte](../src/vibeweights/lesson_weights.py) hat 64 orthogonale Eingangscodes mit je 64 Vorzeichen. Jede aktive Kombination aus Welt, Relation und Name belegt einen Code x. Der Zielname erhält eine Ausgabekomponente. Der Experte startet mit Nullgewichten und berechnet die Ausgabe als Wx/64. Beim Lernen addiert er das äußere Produkt (y − Wx/64)xᵀ zu W. Damit erreicht ein Schritt das Ziel y für x. Für einen anderen Code z bleibt die Ausgabe wegen xᵀz = 0 unverändert. Eine Korrektur verwendet einen neuen Zielvektor, ein Widerruf den Nullvektor. Der freie Platz wird wieder nutzbar. Es entstehen eigenständige Versionen. Das Modellformat enthält Eingabe- und Ausgabevokabular und ganzzahlige Gewichte mit Prüfsumme. Es enthält keine geübten Sätze, Antwortliste für Wege oder Journaldatei.

**Die Zuordnungen werden gespeichert, die Verkettung ist vorgegeben.** Die Frage nach dem Weg ruft zunächst die gelernte Zeichenfunktion und dann die Zielfunktion in derselben Welt auf. Ein fehlender Schritt führt zur Enthaltung. Das ist ein analytisch lernender Assoziativspeicher. Die Aufgabe erfordert keine automatische Entdeckung der Regelstruktur. Weder freies Sprachverständnis noch die Fähigkeit von Phi zum regelgeleiteten Gewichtslernen sind damit nachgewiesen. Der PT03-Stopp bleibt bestehen. Ein Vokabular ohne die Gewichte liefert keine Ziele.

## Prüfung und Grenzen

Vor der Auswertung wurden drei Startwerte (17, 83, 211), zwei Welten, je vier Pakete und Zeichen sowie das Kriterium null Abweichungen festgelegt. Die Lehre stellt nur die beiden einzelnen Beziehungen bereit. Dieselben Paket- und Zeichennamen werden in zwei Welten unterschiedlich belegt. Die Reihenfolge der Lehrsätze wird in der zweiten Welt umgedreht. Es gibt Fragen ohne Vorwissen, abgelehnte Änderungen, bestätigte Korrekturen und zwei Arten des Widerrufs. Die endgültigen Fragen werden in einem neuen Prozess mit Gewichten und Fragen wiederholt. Der Prüfer übergibt keine Sollantworten an den Kindprozess.

```sh
python scripts/trial_lesson04.py
```

Die [erste Messung](evidence/pt04/lesson.json) ergibt 174/174 Vergleiche im laufenden Dialog und 72/72 nach Neustart in drei Prozessen. Die Wiederholungen sind keine zusätzlichen unabhängigen Wissensaufgaben. [Regressionen](../tests/test_lesson_weights.py) prüfen unter anderem Nullgewichte, Kapazitätsgrenze, 256 zufällige Änderungsversuche gegen eine unabhängige Zuordnungstabelle und manipulierte Dateien. Die Prüfsumme schützt gegen versehentliche Änderungen, nicht gegen absichtliche Neuberechnung. Bitte nur eigene Testdaten verwenden. Die Vokabulare und Gewichte können den Inhalt verraten.

## Anbindung an die Anwendung

Mit installiertem Repository steht ein weiterer Modus bereit.

```sh
python -m vibeweights.lesson_chat --journal paket.sqlite --owner demo
```

Der [Adapter](../src/vibeweights/lesson_journal.py) nutzt Application, das bestehende private Journal und die Prüfung aktueller bestätigter Revisionen. Im Unterricht gilt die explizite Zustimmung zu einer Lektion für die lokale Verarbeitung dieser fiktiven Annahme. Der Modus liest nur seine beiden Unterrichtsrelationen im eigenen Namensraum. Nach einem Neustart im Journalmodus wird der Experte aus den aktuellen Bestätigungen rekonstruiert. Ohne Journal arbeitet der separate Modus `--model` ausschließlich mit dem gespeicherten Experten. Weitere Änderungen werden alten Kopien nicht nachgereicht. Die Journalhistorie bleibt erhalten. Der Besitzer ist eine lokale Zuordnung. Es gibt keine automatische Veröffentlichung oder Aufnahme in die Population.

Die obigen 246 Vergleiche betreffen die eigenständige Variante. Die [Tests mit der echten Application](../tests/test_lesson_journal.py) prüfen separat Wiederöffnung, widerrufene und erneut bestätigte Regeln, fremde Besitzer, konkurrierende Bestätigungen und das Verhalten älterer Kopien.

## Ergänzung zur Prüfung

Nur sechs der zwölf ursprünglichen Paketpaare hatten nach der Verkettung verschiedene Zielorte. Deshalb folgte eine [neue Gegenprobe mit 16 durchgehend gegensätzlichen Paaren](PT04_COUNTERFACTUAL.md). Sie erreicht bei voller Kapazität in beiden Unterrichtsreihenfolgen alle Vorgaben. Die aktualisierte [Startanleitung](PT04_START.txt) gehört zum portablen Paket. Der [Pakettest](../tests/test_classroom_archive.py) startet es ohne installierte Projektmodule, lädt zwei eigenständige Versionen und prüft die Änderung und den Widerruf in getrennten Prozessen.
