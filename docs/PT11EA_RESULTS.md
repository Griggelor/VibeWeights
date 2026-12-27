# PT11EA · Übertragung auf unbekannte Eigenschaften

[Versuchsplan](PT11EA_PLAN.md) · [Ausgang DZ](PT11DZ_RESULTS.md) · [Messdaten](evidence/pt11/roles11du/attributes.json) · [Arbeitsablauf](../.github/workflows/pt11ea-properties.yml) · [Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/52131674208/job/161199774919)

**Der erste EA-Lauf erfüllt die vorab festgelegten Verbesserungskriterien.** Mit einer neuen Suche nach Beschreibungen löst der unveränderte DZ-Kopf neun von zwölf Kontrastpaaren vollständig. Ohne diese Suche gelingt kein vollständiges Paar. Drei falsche Antworten bleiben. Der Versuch begründet keine Übernahme in die aktive Population.

## Was wurde übertragen?

Im [DZ-Unterricht](../scripts/contrast11dz.py) kamen die drei Wortpaare „former/latter“, „first/second“ und „left/right“ vor. Auch das Prinzip, zwei Personen unterschiedlich zu beschreiben und eine über die wiederholte Beschreibung auszuwählen, war aus dem Unterricht bekannt. Die [neuen Kontraste](../scripts/attributes11ea.py) enthalten keines der sechs Signalwörter. Ein lokaler Wortvergleich ergab außerdem, dass keines der 24 unterscheidenden Wörter wie „tailor“, „dentist“, „green“ oder „blue“ in den maskierten DU- und DZ-Lehrtexten vorkam. Diese Aussage über den Wortschatz gilt für die beiden Unterrichtslisten.

**Neu entworfen wurde die [Merkmalssuche](../src/vibeweights/attribute11ea.py).** Sie überspringt vorgegebene Verbindungswörter und nimmt nach jedem Namen das erste verbleibende Wort bis zum nächsten Namen oder Verb als mögliche Beschreibung. Sie sucht zwei verschiedene Beschreibungen und eine oder zwei wörtliche Wiederaufnahmen außerhalb dieses Abschnitts. Sie berechnet Übereinstimmung, Lage zum Verb und die Position der dritten Person. Bei zwei Verweisen prüft sie beide Rollen einzeln mit einer vorläufigen Gegenrolle und verlangt vereinbare Antworten. Bekannte Signalwörter, direkt benachbarte Namen beiderseits des Verbs und die bisherigen Eingangssperren haben Vorrang.

**Die Gewichte blieben gleich.** Der [Messcode](../scripts/retain11ea.py) lädt für DZ und EA denselben geprüften DZ-Kopf. Er lernt keine Zuordnung aus den neuen Beispielen. Das Verfahren gibt dem Kopf bereits vor, welche Wörter gleich sind. Der Befund stützt die Übertragung der daraus gelernten Rollenentscheidung. Eine selbst erlernte Suche nach beliebigen Eigenschaften oder ein Verständnis der Berufsbezeichnungen lässt sich daraus nicht ableiten.

## Anlage und Wertung

Die beiden Textlisten wurden getrennt beauftragt. Die Versuchsleitung las ihre Formulierungen erst nach Beginn der Messung. Der Host stellt drei registrierte Namen und einen Vorgang bereit. Die automatische Ersetzung von Berufen durch zusätzliche Personen war für alle drei Leser ausgeschaltet. Keine maskierte Vorlage entsprach exakt einer Unterrichtsform. Es wurde kein Paar und kein Kontrolltext ausgeschlossen.

Bewertungseinheiten sind 24 Kontrasttexte und zwölf [Kontrolltexte](../scripts/incidental11ea.py). Je zwei Kontrasttexte wechseln bei gleicher Namensfolge und Verbposition die gesuchte Person oder beide Rollen. Ein Paar zählt nur bei zwei richtigen gerichteten Ereignissen. Die sechs Namensanordnungen und die Verben „salutes“ und „comforts“ ergaben je Form dieselbe Wertung und denselben Ausführungspfad. Sie dienen als Konsistenzprüfung. Ein Fehler kostet fünf Punkte, vier für die falsche Antwort und einen für die fehlende richtige. Eine Enthaltung kostet einen Punkt.

| Verfahren | Vollständige Paare | Richtig | Falsch | Offen | Kosten |
|---|---:|---:|---:|---:|---:|
| DZ | 0 | 7 | 9 | 8 | 53 |
| EA mit DZ-Gewichten | 9 | 19 | 3 | 2 | 17 |
| EA mit vertauschten Lehrrollen | 0 | 1 | 17 | 6 | 91 |
| Durchgängige Enthaltung, rechnerisch | 0 | 0 | 0 | 24 | 24 |

EA behielt alle sieben Treffer von DZ und gewann zwölf hinzu. Sechs Fehler entfielen, keiner kam hinzu. Bei vertauschten Lehrrollen scheiterten alle 14 einfachen Zuordnungen. Bei den vier doppelten Zuordnungen widersprachen sich die Teilentscheidungen. Die Suche allein reicht für den beobachteten Erfolg daher nicht aus.

## Welche Pfade trugen das Ergebnis?

| Entscheidung im ersten EA-Lauf | Richtig | Falsch | Offen |
|---|---:|---:|---:|
| Ein aufgelöster Verweis | 14 | 0 | 0 |
| Zwei aufgelöste Verweise | 4 | 0 | 0 |
| Mehrere mögliche Zuordnungen | 0 | 0 | 2 |
| Rückgriff auf den bisherigen Leser | 1 | 3 | 0 |

Die drei Fehler und zwei Enthaltungen verteilen sich auf drei Paare. Die folgenden Einzelbeispiele wurden lokal mit dem gespeicherten Kopf nachvollzogen.

- **Mehrdeutige Suche.** Bei „The violinist salutes Paul in a scene where Nina is the singer and Zoe is the violinist“ nimmt die Suche auch „scene“ als Beschreibung von Paul auf. Mehrere Kandidaten bleiben übrig. Beide Varianten des Paares bleiben offen.
- **Vertauschte Rollen.** In „Zoe is the person whom the miner salutes in a play where Paul is the miner and Nina is the sailor“ stehen Zoe und der Verweis vor dem Verb. Die Suche verlangt bei einem einzelnen Verweis entgegengesetzte Seiten. Der bisherige Leser liefert Zoe als Akteur und Paul als Adressaten. Richtig ist Paul als Akteur und Zoe als Adressatin. Bei „sailor“ bleibt die falsche Antwort gleich, obwohl Nina handelt.
- **Falsche Person.** In „In a film where Nina is the judge and Zoe is the doctor it is the doctor whom Paul salutes“ stehen Verweis und Paul ebenfalls vor dem Verb. Der Rückgriff wählt Nina statt Zoe. Die Variante mit „judge“ gelingt mit derselben Antwort.

## Kontrollen und Reichweite

Bei allen zwölf beiläufigen Wiederholungen blieb die neue Zuordnung inaktiv. Alle drei Verfahren erzielten elf Treffer, eine Enthaltung und identische Vorschläge im Host. Die früheren Formwertungen blieben für DU mit zehn von zwölf, DW mit zwölf von zwölf und DZ mit 22 von 24 Treffern unverändert. Im bekannten Entwicklungsfall DY stiegen die Treffer von vier auf neun unter 18 Formen, die Fehler sanken von vier auf einen. DY zählt getrennt vom unabhängigen Nachweis.

Der Host prüfte alle drei Personenpaare in beiden Regelrichtungen und mit beiden Fragevorzeichen. Über die drei Verfahren ergaben sich 10.368 Aufrufe für die Kontraste und 5.184 für die Kontrollen. Auf den Kontrasten lieferte EA 912 richtige Vorschläge, 96 Vorschläge beim falschen Personenpaar und 48 falsche Antworten beim richtigen Paar. 192 erwartete Antworten blieben aus. Die Kosten sanken von 2.544 auf 816. Es wurde kein neuer Fakt veröffentlicht.

Die Stichprobe umfasst wenige konstruierte Formen mit wörtlicher Wiederholung. Besonders die vier Texte mit zwei Verweisen tragen nur zwei verschiedene Kontraste. Als nächste Prüfung bieten sich Umstellungen an, bei denen Verweis und direkt genannte Person auf derselben Verbseite stehen. Eine Erweiterung sollte zugleich beiläufige Ortsangaben als falsche Beschreibungen erkennen. Die bekannten Fehlerbeispiele dienen dann der Entwicklung und erfordern neue getrennte Prüftexte.

## Reproduzierbarkeit

Der Arbeitsablauf baut die früheren Komponenten mit Python 3.12 und NumPy 2.3.5 auf und prüft das DZ-Ergebnis nach der Korrektur des Schutzes für beiläufige Ordnungszahlen. Die EA-Auswertung läuft anschließend erneut in einem eigenen Prozess mit `PYTHONHASHSEED=123`. Ein zusätzlicher lokaler Aufruf von `retain11ea.study` mit den gespeicherten Komponenten stimmte in allen Ergebnisfeldern mit der Messdatei überein.

| SHA-256 | Wert |
|---|---|
| DZ-Kopf | `8be14082dceddcb5b0a6e9e54cbb760bb055f3b8b698218e18d26734b047cf09` |
| attributes.json | `9482dc3b80dcfdc3878d2b0627ca7860c3a151617b719bfcf28ac5f2ac68b52c` |

## EA2 und EA3 · Kann der Verweis auf derselben Seite des Verbs stehen?

[Festlegung](PT11EA2_PLAN.md) · [Prüftexte](../scripts/reverse11ea2.py) · [Vergleich](../scripts/parallel11ea2.py) · [Messdaten](evidence/pt11/roles11du/parallel.json) · [Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/52132039293/job/161200942746)

**EA2 bevorzugt parallele Beschreibungen.** Bei zwei Namen sucht die Erweiterung nach gleich eingeleiteten Eigenschaften. Ein Beispiel ist „Nina is the judge and Paul is the winner“. Die Wörter zwischen dem jeweiligen Namen und der Eigenschaft müssen dafür gleich und die Folge darf nicht leer sein. Bei dieser Übereinstimmung kann der Verweis zusammen mit der unmittelbar beteiligten Person auf derselben Seite des Prädikats stehen. Die Gewichte bleiben dieselben. Die geänderte Auswahl behebt auch die Ablehnung eines doppelten Verweises mit einem unbeteiligten Dritten vor beiden Beschreibungen. Auf den inzwischen bekannten EA-Texten stieg der Wert von 19 auf 24 richtige Einzelantworten. Das diente der Entwicklung.

Für die anschließende Prüfung wurden acht Paare mit solchen Umstellungen und acht beiläufige Wiederholungen getrennt beauftragt. Die Texte waren dem Integrator bis zum Start des neuen Laufs unbekannt. Die Auswertung bricht bei identischer maskierter Unterrichtsform oder Übereinstimmung mit den früheren Prüfungen ab. Beide Varianten und eine Kontrolle mit vertauschten Lehrrollen wurden vor der folgenden Korrektur lokal verglichen. Die letzte Zeile ist eine nachträgliche Überarbeitung auf nun bekannten Daten.

| Leser | Ganze Paare von 8 | Richtig | Falsch | Offen | Kosten | Kontrolle richtig / falsch / offen |
|---|---:|---:|---:|---:|---:|---|
| EA | 0 | 3 | 7 | 6 | 41 | 4 / 2 / 2 |
| EA2 | 6 | 12 | 0 | 4 | 4 | 4 / 2 / 2 |
| EA2 mit umgekehrten Lehrrollen | 0 | 0 | 12 | 4 | 64 | 4 / 2 / 2 |
| EA3 nach der Fehleranalyse | 6 | 12 | 0 | 4 | 4 | 6 / 0 / 2 |

Die vier offenen Texte gehören zu den Paaren 3 und 7 bei Zählung ab null. In beiden Formen steht die Verweisgruppe unmittelbar hinter dem Verb und der handelnde Name am Satzende. Der Vorsprung reicht für keine der vier Entscheidungen. Der Vorsprung wurde unverändert bei 0,25 belassen. Der Host lieferte mit EA2 auf den 16 Texten 576 richtige Vorschläge und 192 Enthaltungen auf eigentlich belegten Fragen. Im Gesamtvergleich wurden 9.216 Aufrufe für die Kontraste und 4.608 für die Kontrollen ausgewertet. Kein Vorgang wurde veröffentlicht.

**Warum ein positives Prüfergebnis noch keine Freigabe ergibt.** EA2 erfüllte das vereinbarte relative Kriterium. Trotzdem bestätigten EA und EA2 bei zwei Kontrolltexten die falsche Person. „With Zoe by the river it is Paul whom Nina quietly salutes on the river bank“ beschreibt eine Handlung von Nina gegenüber Paul. Die ältere Zuordnung DZ traf das. EA und EA2 erkannten die Wiederholung von „river“ und behandelten dabei sogar „quietly“ als zweite Eigenschaft. Sie ersetzten Nina durch Zoe. Ein analoger Fehler betraf „town“ und „openly“. Eine Messung nur gegen den direkten Vorgänger übersieht solche gemeinsam geerbten Fehler.

**Nachtest EA3.** Die strengere Option verlangt bei jeder neuen Eigenschaftsbindung identische nichtleere Einleitungen. Andernfalls entscheidet der bisherige Leser. Die beiden Kontrollfehler entfallen. Kein weiterer Text der sechs vorherigen Listen oder der neuen Kontrastliste verändert seinen Status richtig, falsch oder offen. Die Prüfsumme über die Hostantworten für die 16 neuen Kontrasttexte bleibt identisch. Der neue Vergleich ist im gemeinsamen Bericht mit allen vier Varianten reproduzierbar. Die lokale erste Auswertung mit drei Varianten hatte die SHA-256-Prüfsumme `af2d650002b4aa33211adbec097aa513fc64c2a4cad3039c08e79b0d9343315a`. Die Änderung folgte dieser Auswertung. Ihre Wirkung auf frischen Kontrolltexten steht aus.

**Grenze der Übertragung.** Eine gleiche Einleitung belegt keine Identität des Gemeinten. Bei unterschiedlich eingeleiteten Beschreibungen kann der strengere Filter nützliche Treffer verhindern. Bei zwei Verweisen ersetzt ein Hilfsplatz vorübergehend die andere Rolle. Der Code verlangt kompatible Entscheidungen für beide Verweise. Auf mehrdeutige natürliche Texte mit weiteren Personen, Pronomen oder mehreren Handlungen lassen sich diese Messwerte nicht hochrechnen. Die Wiederholungslogik ist von uns programmiert. Der nachgeladene Kopf bewertet die Rollen. Weder der Kopf noch das Programm haben sich autonom neue Grammatik beigebracht.
