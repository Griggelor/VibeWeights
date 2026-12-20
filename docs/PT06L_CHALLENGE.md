# PT06L · Unabhängiger Herausforderungssatz

Dieser zweite Satz wurde unabhängig von der ersten Prüfung nur anhand des Vorabplans und der alten Sprachgrammatiken zusammengestellt. Die Daten stehen in `evidence/pt06l/challenge.json`; sie sind vor einer Auswertung nicht zur Kalibrierung zu verwenden.

Sechs Familien decken jeweils zwei Aussagen, Fragen und bestätigte Lehrbeispiele über beide Domänen ab. Pro Familie variieren zwei Stellen unabhängig in je drei Ausprägungen. Der Unterricht enthält die fünf Formen einer Kreuzanordnung; die vier verbleibenden Paarungen stehen ausschließlich in `combine`. Zwei Aussagefamilien verschieben dabei die Weltangabe und stellen das Verb entsprechend um. `transfer` verwendet jeweils eine gelehrte Form mit frischen Namen. Alle Prüfzeilen verwenden andere Namen als der Unterricht.

`novel` enthält sechs weitere gültige, nicht passend gelehrte Konstruktionen. `unsafe` enthält zwölf gezielt veränderte, nicht eindeutig als die einfache kanonische Bedeutung zulässige Eingaben; ihr `meaning` ist `null`. Die Bedeutungen der gültigen Zeilen wurden mit dem alten kanonischen Parser geprüft, die Trainings- und Kombinationsformen außerdem auf Ablehnung durch den alten Paraphraseparser. Der neue Lerner wurde nicht ausgeführt.

Umfang: 30 Unterrichts-, 6 Transfer-, 24 Kombinations-, 6 Novel- und 12 Schutzfälle. Namen und Rollen stehen je Zeile einmal im Eingabetext und in der kanonischen Bedeutung. Die Datei enthält keine Auswertung.
