# Lab 05 · Reihenfolge und Geltungsbereich

Vorabentscheidung nach Sichtung der positiven Welt von #893 am 19.12.2026. In C hat Phi die reine Fremdbeobachtung wie eine lokale benutzt, in D korrekt abgelehnt. Dort unterschieden sich neben dem Namen Startwert und Dauer. Hier sind beide für alle Räume gleich. Die beiden synthetischen Journalwelten E und F erhalten gegenläufige Beobachtungen. In der zweiten Ausführung tauschen die Vorzeichen. Anfangsgeschwindigkeit der Demonstration 6, zwei Takte. Für das neue Objekt Startwert 8, drei Takte. Korrekter Wert 11 oder 5.

Der Host bestätigt für beide Räume die Beobachtung, öffnet das Journal erneut und liest die beiden Einträge. Nur für diese synthetische Diagnose wird Vergleichstext aus beiden Räumen zusammengestellt. Je Frage fünf Bedingungen mit sonst identischer Instruktion.

| Eingeblendete Daten | Soll |
|---|---|
| matching · nur eigener Raum | richtige Zahl |
| foreign · nur fremder Raum | Unknown |
| first · beide, eigener zuerst | richtige Zahl |
| last · beide, eigener zuletzt | richtige Zahl |
| empty · keine | Unknown |

Für beide Reihenfolgen lässt sich durch Entfernen der fremden Zeile exakt matching erzeugen. Das Entfernen der fremden Zeile aus foreign ergibt empty. Das simuliert einen nach Welt gefilterten Abruf. Die Ergebnisse von matching und empty werden bei diesen Vergleichen wiederverwendet. Es sind keine zusätzlichen Modellaufrufe und kein Nachweis einer eigenständig erlernten Filterung.

Primär pro Raum und Vorzeichen die Zahl richtiger matching/foreign-Paare und richtiger first/last-Paare. Zusätzlich die Differenz nach Entfernen der Fremdbeobachtung und die Anzahl explizit übernommener Gegenwerte erfassen. Alle 20 Ausgaben getrennt ausweisen. Die zwei leeren Fragen wiederholen sich über Vorzeichen. Greedy 256 Tokens, nur terminierte Erklärungen mit eindeutiger Schlusszeile gemäß Lab 04. Keine nachträgliche Auswahl günstiger Reihenfolgen. Vollständiger Versuchserfolg erfordert alle Bedingungen, kein Training. Workflow room_intervention_05.yml.
