# PT11DU · Rollen bei drei genannten Personen

[Versuchsplan](PT11DU_PLAN.md) · [Messdaten](evidence/pt11/roles11du/roles.json) · [Auswertung](../scripts/study11du.py) · [Rollenmodell](../src/vibeweights/triad11du.py) · [Prüflauf](https://github.com/Griggelor/VibeWeights/actions/runs/52129253074/job/161191966947)

**Entscheidung.** DU erfüllt die vorab festgelegten Austauschbedingungen für den geprüften Einsatz mit Personenverzeichnis. Der Lerner mit Wortumgebung löst 720 von 864 Berichten vollständig, DT löst 360. Auf den zwölf Prüfvorlagen entfällt jede der 576 falschen Zuschreibungen von DT. Zwei Vorlagen bleiben vollständig unbeantwortet. Eine zusätzliche Gegenprobe außerhalb dieser Bewertung zeigt eine falsche Zuordnung trotz deutlichem Vorsprung. Für freie Texte ist die Zuverlässigkeit offen.

## Versuchsaufbau

Der Host stellt die Personennamen ohne Rollen bereit. Der Leser maskiert Namen und Verb. Aus 48 [Lehrformen](../scripts/course11du.py) mit Amy, Ben, Clem und dem Verb „helps“ lernt er mit regularisierter linearer Regression Gewichte für Position, Abstände und Wortumgebung. Er zentriert die Merkmale pro Bericht und vergleicht alle sechs Zuordnungen von Akteur, Adressat und unbeteiligter Person. Der Vorsprung vor der zweitbesten Zuordnung muss über 0,25 liegen. Bestehende Sperren für ungeeignete Meldungen bleiben aktiv.

Die [Prüfmenge](../scripts/holdout11du.py) kombiniert zwölf Satzformen mit zwölf anderen Verben und sechs Anordnungen von Nina, Paul und Zoe. Keine maskierte Wortfolge stimmte exakt mit einer Lehrform überein. Ähnliche Teilformulierungen sind möglich. Die 72 Varianten je Form prüfen insbesondere die Unabhängigkeit von Namen und Verb. Die Übertragung auf neue Satzstrukturen beruht auf **zwölf Vorlagen**. Jede dieser Vorlagen gelang dem Kontextmodell entweder vollständig oder in keiner Variante.

Pro Bericht werden alle drei ungeordneten Paare geprüft. Nur für das beteiligte Paar ist die richtige gerichtete Handlung zulässig. Ein Bericht zählt erst bei drei richtigen Entscheidungen als vollständig. Jeder falsche Vorschlag kostet vier Punkte, jede fehlende richtige Antwort einen weiteren. Eine falsche Richtung beim richtigen Paar kostet damit fünf Punkte. Die Spalte „Offen“ zählt nur Enthaltungen beim richtigen Paar.

## Ergebnis auf den 2.592 Paaranfragen je Verfahren

| Verfahren | Berichte vollständig | Richtige Ereignisse | Falsches Paar | Falsche Richtung | Offen | Kosten |
|---|---:|---:|---:|---:|---:|---:|
| DR | 288 | 648 | 720 | 0 | 216 | 3.096 |
| DT | 360 | 648 | 576 | 0 | 216 | 2.520 |
| Feste Nähe zum Verb | 288 | 288 | 360 | 0 | 576 | 2.016 |
| Gelernte Position ohne Wörter | 360 | 360 | 216 | 0 | 504 | 1.368 |
| Gelernte Position und Wortumgebung | 720 | 720 | 0 | 0 | 144 | 144 |
| Vertauschte Lehrrollen | 0 | 0 | 0 | 720 | 144 | 3.744 |
| Durchgängige Enthaltung, rechnerisch | 0 | 0 | 0 | 0 | 864 | 864 |

Gegenüber DT kamen 72 richtige Ereignisse hinzu. Keine richtige Antwort ging verloren und kein Fehler kam hinzu. Der Vergleich mit DT umfasst auch den Wechsel zum bestätigten Verzeichnis und zur gemeinsamen Zuordnung. Den Beitrag der Wortumgebung zeigt der Vergleich mit demselben Verfahren ohne Wörter. Die Kosten sinken dabei von 1.368 auf 144. Vertauschte Unterrichtsrollen kehren die Richtung aller 720 ausgegebenen Ereignisse um.

Der Kontextleser wählte 720-mal das beteiligte Paar und wies 1.440 andere Paare zurück. Alle weiteren 432 Anfragen trafen auf eine Eingangssperre. Es gab weder einen Rückgriff auf den alten Leser noch eine Enthaltung wegen zu geringen Vorsprungs. Betroffen waren die Vorlagen 4 und 11 bei Zählung ab null. „Instead of“ grenzt dort die unbeteiligte Person aus und „without“ beschreibt ihre Abwesenheit. Die Wortprüfung sperrt dennoch die gesamte Aussage. Die Messung belegt keinen sicheren Weg, diese Sperren zu lockern.

## Schlussprüfung und Erhalt früherer Fähigkeiten

Die numerische Umgebung prüfte jedes Paar in beiden Regelrichtungen und mit beiden Fragevorzeichen. Die sechs ausgeführten Verfahren ergaben zusammen 62.208 Aufrufe. DU lieferte 2.880 richtige Vorschläge, 576 erwartete Vorschläge fehlten. Gegenüber DT kamen 288 richtige Vorschläge hinzu und 2.304 falsche entfielen. Es gab keine neuen Fehler und keine verlorenen Treffer. Die Kosten lagen bei 576 gegenüber 10.080 für DT und rechnerisch 3.456 bei durchgängiger Enthaltung. Die Umgebung prüfte den unveränderten Eingabefakt und veröffentlichte keinen neuen Fakt.

- **Berufsbezeichnung.** Beim getrennten Ersetzen jeder der drei Personen durch „the courier“ müssen zwei Varianten offenbleiben. Nur beim Ersatz der unbeteiligten Person darf eine Antwort folgen. DU löste 720 Dreiergruppen vollständig, DT 360. DU gab keine falsche Antwort. Die Bezeichnung war im Verzeichnis hinterlegt.
- **Bekannte DT-Aufgabe.** Die 64 richtigen Ereignisse blieben erhalten, die 32 falschen Zuschreibungen verschwanden und 64 Antworten blieben offen. Die Kosten sanken von 192 auf 64. Diese Aufgabe floss bereits in die Entwicklung ein.
- **Alte Lesarten.** Alle 23.088 frühen Lesarten blieben korrekt. Bei DM, DQ, DR und der schwierigen Kontrollgruppe lief jede Anfrage über den bisherigen Leser. Die 32 falschen Antworten der schwierigen Gruppe bestehen fort. DM und DR behalten 32 beziehungsweise 96 offene Antworten.
- **Doppelberichte.** Die bestehende Kontrolle ergab dieselbe Prüfsumme wie zuvor, 400 richtige und 80 fehlende Vorschläge. Bei 20 Belastungspaaren gab es in beiden geprüften Bedingungen keine falschen Vorschläge. Der geplante Vergleich zweier neuer Berichte je DU-Vorlage gehört zu DW.

## Zusätzliche Gegenprobe nach der Auswertung

Die Hypothese war, dass ein Verweis am Satzende außerhalb der erfassten Wortumgebung den Adressaten ändern kann, ohne die Merkmale zu ändern. Mit dem lokal aus den 48 Lehrformen erneut trainierten Kontextmodell und identischer Modellprüfsumme ergab sich folgender Einzelbefund.

| Satz | Richtiger Adressat | Vorhersage für Zoe | Vorsprung |
|---|---|---|---:|
| Of Nina and Paul Zoe salutes the former | Nina | Nina | 0,614 |
| Of Nina and Paul Zoe salutes the latter | Paul | Nina | 0,614 |

Die drei Merkmalszeilen aus `rows` waren paarweise identisch. Das letzte Wort liegt außerhalb der beiden Nachbarwörter aller Namen und außerhalb aller Abschnitte zwischen Name und Verb. Der Abstand zur zweitbesten Zuordnung kann diese Fälle daher nicht trennen. Die Probe betraf `Head.predict` und geht in keine Kennzahl des Prüflaufs ein. Eine spätere Erweiterung sollte solche gegensätzlichen Verweise gemeinsam prüfen und weitere Satzmuster getrennt zurückhalten.

## Herkunft und Wiederholung

Der [Arbeitsablauf](../.github/workflows/pt11du-roles.yml) des Laufs 52129253074, Auftrag 161191966947, verwendet Python 3.12 und NumPy 2.3.5. Er trennt Lernen, Auswertung und Wiederholung mit geladenen Gewichten und `PYTHONHASHSEED=122`. Der zugeordnete Stand ist [c8d78fa](https://github.com/Griggelor/VibeWeights/commit/c8d78fa96a7c3584469cabb5590a1b6613ab7c5b). Die lokale Ergebnisdatei stimmt mit der angegebenen Prüfsumme der Wiederholung überein.

| SHA-256 | Wert |
|---|---|
| roles.json | `904f3e69ee2b8a12070857d1ba8668000f4f48d5786389193cc7b81d6dc5a6d1` |
| Kontextmodell | `680d385eff27f0485853cd90574894448a632f8893ca661101cccca5f61f2221` |
