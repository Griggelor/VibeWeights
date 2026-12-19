# Deutsche Dialogstufe 01: Vorschläge aus freier Sprache

Grundlage: PR 889, Commit `505353b811dc69f39084aaaea49558a72731179f`;
Roadmap `66f2a615618e6ec3d00b9e4d22a4237927ca888e`. Die vorhandene
PR-617-Brücke ist ein optionaler zweiter Texteingang neben der festen Grammatik.
Es erfolgt keine automatische Übernahme und kein parametrisches Lernen.

Mit einem lokal laufenden, OpenAI-kompatiblen Textmodell ausdrücklich starten:

```sh
python -m vibeweights.memory_chat --journal demo.sqlite --owner alice --world nord-fiction --session eins --modell LOKALER_MODELLNAME --port 1234
```

Die Verbindung geht ausschließlich an 127.0.0.1. Jede an das Modell zu sendende
Eingabe muss mit `Sprache:` beginnen; ohne `--modell` ist sie deaktiviert.
Beispiel: `Sprache: Luma trägt heute Rot.`. Die Modellinterpretation ist
unverifiziert. Sie wird nur als Vorschlag für die bestehenden Relationen
`Farbe` und `Standort` und einwortige Objekte/Werte akzeptiert; andere
Modellrelationen oder mehrdeutige/fehlende Ausgaben ergeben keinen Vorschlag.
Das Modell muss exakt einen dieser Relationsnamen liefern; Umschreibungen können
deshalb abgelehnt werden. Person, Welt, Objekt, Relation, bisheriger und neuer
Wert stehen im Vorschlag. Nur ein separates `Ja` übernimmt ihn, `Nein`
verwirft ihn. Der unbestätigte Vorschlag bleibt als Hypothese im Journal.
Der Nutzer muss prüfen, ob alle angezeigten Felder der Aussage entsprechen.

Der Textadapter erhält nur den aktuellen Aussagetext; weder Werte noch andere
Welten werden für die Interpretation übergeben. Die vorhandene Journaloperation
isoliert den Besitzer und die Welt. Die exakte aktuelle Revision wird bei der
Vorschlagserstellung gebunden; eine konkurrierende bestätigte Änderung lässt die
spätere Übernahme fehlschlagen. Bei Korrektur eines bestehenden Schlüssels wird
der neue Wert erst nach Bestätigung sichtbar. Freie Fragen und Pronomen werden
nicht interpretiert; Abfragen und Kurzformen erfolgen über die bisherige
Grammatik. Der Objektkontext und ein offener Bestätigungsdialog leben nur im
Prozess. Nach Neustart ist eine explizite Objektangabe nötig, bestätigte Werte
bleiben im Journal. Eine andere Welt hat ihren eigenen Bestand.

Die Tests verwenden deterministische Adapterantworten und prüfen Bestätigung,
Ablehnung, gemeinsame Grammatik, Korrektur, Weltgrenze, konkurrierende Änderung
und Wiederaufnahme. Sie belegen weder die Qualität eines echten Modells noch
Generalisierung auf frische Umschreibungen. Die Ergebnisse der separaten nativen Prüfung und die
vollständige Episode aus Roadmap-Schritt 2 bleiben offen.

## Vorabprotokoll für die zusätzliche native Prüfung

Der Chat ergänzt die Extraktionsanweisung um die beiden Relationsnamen. Objekt und Wert müssen als vollständige Wörter in der Aussage vorkommen. Diese Prüfung kann Verwechslungen und Mehrdeutigkeit nicht ausschließen. Die explizite Bestätigung bleibt erforderlich.

Der Workflow dialogue_de.yml ersetzt nur den HTTP-Aufruf durch lokale Greedy-Inferenz auf eingefrorenem Phi (96 Tokens). Der tatsächliche Brückenprompt, der JSON-Parser, MemoryChat und das Journal laufen pro Eingabe in einer frischen Anwendung. Vier exakte Tripel und vier negative Kontrollen (Frage, andere Relation, Pronomen, zwei Objekte) vorab festgelegt. Bei negativen Kontrollen zählt ein ausbleibender Vorschlag auf Anwendungsebene. Parserfehler und Abbrüche werden separat gezählt. Vorschläge werden abgelehnt. Keine Aussage über die HTTP-Verbindung oder freies Sprachverständnis. Ein zweiter Prozess wiederholt alle acht Generierungen und prüft auf identische Berichte.
