# PT11EO · Wann entsteht ein benötigter Experte?

[Vorabplan](PT11EO_PLAN.md) · [Workshop](../src/vibeweights/demand11eo.py) · [Versuch](../scripts/grow11eo.py) · [Daten A](evidence/pt11/inquiry11ek/growth-ek.json) · [Daten B](evidence/pt11/inquiry11ek/growth-next.json)

**Die Zahl aktiver Spezialisierungen folgt jetzt den bestätigten Antworten.** Der kleine Verbund beginnt ohne aktive Köpfe. Die erste wirksame Antwort in einer Welt aktiviert deren Rollenmatrix. Eine strittige Zeile wird unbenutzbar. Fällt die letzte verwendbare Zeile weg, verschwindet die Matrix aus dem aktiven Verbund. Eine spätere Korrektur kann sie wieder einsetzen. Die Historie bleibt verfügbar.

## Was selbst entsteht und was vorgegeben ist

Vorgegeben sind ein bereits erlernter lokaler EK2-Kontextleser, drei Welten pro Gruppe, je drei Codewörter und drei mögliche Rollen. Alle Rollenmatrizen und deren Unterrichtshistorie beginnen leer. Aus jedem der 36 ursprünglichen Unterrichtsangebote entstehen drei Anfragen. Ein unklarer Kontext liefert keine Rollenaufsicht. Von 108 Anfragen kommen 78 in A und 66 in B bei einer bekannten Welt an. Der Lernende gruppiert sie nach Welt und fehlender Bedeutung. Der Standardvorschlag bevorzugt den größten offenen Bedarf. Vergleichsregeln können dieselben offenen Bedarfe anders sortieren.

Jede der vier Antworten betrifft genau eine Zuordnung. Der Unterrichtspartner verwendet je Start eine eigene simulierte Belegung. Ein Codewort kann in jeder Welt etwas anderes bedeuten. Nach jeder Antwort bestimmt der Empfänger neu, welche Zeilen noch fehlen. Bei der Bedarfsregel aktivierte die erste Antwort einen Kopf und die vierte einen zweiten. Ein dritter Kopf entstand erst im vollständigen Kontrolllauf. Keine externe Komponente liefert dem Lernenden eine Liste der einzuschaltenden Köpfe. Die Architektur der Matrix, der mögliche Themenraum und der Mechanismus des Einsetzens sind programmiert. Eine neue Architektur oder ein neuer Fachbereich entsteht hier noch nicht selbständig.

## Messung nach Prozesswechsel

Nur der gespeicherte EL-Verbund bestimmt die Rollen im Empfänger. Die Auswertung kennt die jeweilige Sollbelegung zur Bewertung. Es gibt je Start und Arm 864 lösbare und 972 offene Rollenfragen auf den früheren EK-Gruppen. Die Auswertung verwendet andere Personennamen und Satzrichtungen. Alle Arm- und Startvarianten blieben ohne falsche Rollen und ohne unbelegte Antworten. Die fachlich ungelösten Anfragen bleiben offen. Die Zahlen sind Mittel über 16 Starts mit ihren Spannen. Die Reserve ist bekanntes Entwicklungsmaterial.

| Rollenunterricht | A richtig | B richtig |
|---|---:|---:|
| Leer | 0 | 0 |
| Vier erste offene Zuordnungen | 170,5 (160–184) | 112 (96–128) |
| Vier zufällige offene Zuordnungen | 171,5 (160–184) | 115 (96–128) |
| Vier nach aktuellem Bedarf | 184 (184–184) | 112 (112–112) |
| Neun bestätigte Zuordnungen | 384 | 264 |

**Das Kriterium für die Reihenfolge ist verfehlt.** In A ist die Reihenfolge nach Bedarf besser als beide Kontrollen. In B liegt sie gleichauf mit der ersten und unter der zufälligen Auswahl. In beiden Gruppen ist das Aufkommen im Unterricht nur ein indirekter Maßstab für die spätere Verwendung. Die Szenen jeder Welt werden mit allen drei Codewörtern kombiniert. Die Versuchsstruktur erzeugt deshalb viele Gleichstände. Spätere Nutzung und Unsicherheit aus der eigenen Erfahrung getrennt zu schätzen ist der nächste Versuch.

In 32 getrennten Folgen durchlief der Verbund die Kopfzahlen 0, 1, 0, 1. Eine zweite Quelle widersprach der ersten. Ihr späterer Widerruf stellte die frühere Matrix bei neuer Historie wieder her. Eine alte Revision blieb gesperrt. Die [Tests](../tests/test_demand11eo.py) prüfen auch den Erhalt benachbarter Köpfe, eine strittige Einzelzeile in einem weiterhin aktiven Kopf und unzulässige Anfragen vor dem Lehrerruf. [Zusammenspiel mit EK2](../tests/test_pipeline11eo.py).

## Grenzen

Die vier Rollenfragen kommen nach dem Kontextunterricht hinzu. Sie zählen getrennt vom EK-Bitbudget. Derselbe Simulator erzeugt die Antworttabelle und rekonstruiert sie für die Bewertung. Die Ortsbeobachtung aus EM und die dauerhafte Mehrlehrerbuchung aus EN sind separate Versuche. EO erkennt veraltete Antworten anhand eines aktuellen lokalen Zustands. Die vertrauenswürdige Verwaltung dieses aktuellen Zustands liegt beim Aufrufer. Eine zweite parallel gespeicherte ältere Kopie kennt einen neueren Beschluss nicht. Der Forschungsversuch schreibt keine aktiven Nutzerfakten.
