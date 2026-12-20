# PT06V · Fehleranalyse und zweite Messung

20. Dezember 2026 · [Vorabplan](PT06V_PLAN.md) · [erster Lerner](https://github.com/Griggelor/VibeWeights/commit/d78f3abe801d602c816a4a19c91f5a6c90b6a906) · [Auswerter für den Erstlauf](https://github.com/Griggelor/VibeWeights/commit/4d3f02feabd1d1b159034dd6561a77594acb2a72)

Beim Probelauf mit älterem Material sollte der Auswerter einer zweistufigen Frage einen einzelnen Fakt zuordnen. Das verbietet der PT05-Vertrag. Vor Einsicht in neue Daten wurde dafür die vorhandene Prüfumgebung aus [effects06l.py](../scripts/effects06l.py) verwendet. Keine Änderung am Lerner.

## Erster Befund

[Aufgaben](evidence/pt06v/variants06v.json) · [Alle Beobachtungen](evidence/pt06v/first.json)

Die erste Fassung erreicht 8/8 bei Umstellung und 8/8 beim Artikelwechsel. Bei Satzzeichen und Flexion erreicht sie jeweils 0/8. Es gab 16 Enthaltungen und keine falsch ausgelegte Eingabe. Bei vertauschten Rollen im Vorwissen wiederholt sich der Befund. Alle sechs Kontrollen treffen für 32/32 Konstellationen zu. Die Regeln für den gemeinsamen Vorschlag haben zwei Lücken. Ein durch Kommas markierter Einschub und der gleiche Einschub zwischen Gedankenstrichen besitzen nach dem bisherigen Vergleich verschiedene Länge. Im Wechsel von „von dem Tier“ zu „des Tieres“ entfällt neben der Flexion auch die Präposition. Alle vier Familien je Kategorie nutzen sehr ähnliche Konstruktionen. Die Anzahl unabhängiger grammatischer Phänomene liegt deutlich unter der Zahl der Fälle.

Der erste gemeinsame Lauf brach bei der [Fragenserie](evidence/pt06v/rejected_questions.json) wegen der Strukturprüfung von `transfer_toy` ab. Deren Muster kam im Unterricht gar nicht vor. Auch hätten mehrere Eingaben bereits in der festen Grammatik eine Antwort erhalten. Die Variantenauswertung wurde separat am selben Stand erneut ausgeführt und archiviert. Für die fehlerhafte Fragenserie erfolgt keine Wertung. Die Fehler wurden vor der Auswertung einer Ersatzserie dokumentiert.

## Nächster Versuch

Bei gepaarten Vorführungen eine durch genau zwei Gedankenstriche markierte Einfügung mit derselben Einfügung zwischen zwei Kommas vergleichen. Eine Präpositionalgruppe mit „von“ und Dativ darf bei belegbarer Genitivform im Gegenstück dieselbe Funktion haben. Dies gilt nur im Vergleich zweier vollständig verankerter Vorführungen. Keine pauschale Entfernung von Präpositionen bei der Anwendung. Die neue Form benötigt ebenso wie die erste ein Ja. Die Frageableitung bleibt unverändert. Struktur und PT06-Ablehnung des neuen Materials vor der eigentlichen Wertung kontrollieren.

[Plan](PT06V_PLAN.md) und Schwellen bleiben bestehen. Zwei getrennte Agenten erstellen frische Varianten und Fragen ohne Einblick in den Lerner. Frühere Fälle nur wiederholen und gesondert kennzeichnen. Ergebnisse je Prüfgruppe getrennt berichten. Auch der neue Versuch ist eine interne synthetische Prüfung mit getrennten Arbeitsschritten.
