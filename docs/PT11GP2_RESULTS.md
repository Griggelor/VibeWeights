# PT11GP · Aus eigenen Anwendungen lernen, wie fremde Gewichte beitragen

[Erster Versuch](PT11GP_RESULTS.md) · [Plan für die Gewichtung](PT11GP2_PLAN.md) · [Plan für neue Fehlerarten](PT11GP2_STRESS_PLAN.md) · [Lernkopf](../src/vibeweights/fusion11gp2.py) · [Versuch](../scripts/fusion11gp2.py) · [Rohdaten](evidence/pt11/selection11gp/fusion11gp2.json) · [Zusatzversuch](evidence/pt11/selection11gp/stress_gp2.py) · [Zusatzdaten](evidence/pt11/selection11gp/stress11gp2.json)

**Die gelernte Mischung gewinnt nach eigenem Fortlernen in allen vier zuvor unterrichteten Lagen gegen sämtliche sechs Kontrollen.** Bei einer gemeinsamen falschen Regel löst sie 3.672 von 6.144 Dreieraufträgen. Der feste GH-Kopf löst 3.441, einfaches Mitteln 1.947. Auf unverwandte Regeln überträgt sich der Vorteil nicht. Dort verliert der Empfänger 327 von 3.072 Aufträgen gegenüber gezieltem eigenen Unterricht.

## Wie die Gewichte entstehen

Die [GP-Vorprüfung](PT11GP_RESULTS.md) hatte zu viele der zehn Gelegenheiten verbraucht. Im Anschluss wurde eine andere Kostenverteilung festgelegt. Den Empfänger alle erreichbaren Beiträge kaufen lassen und den Rest für gezielte eigene Beispiele verwenden. Vorherigen Unterricht und spätere eigene Beobachtungen gegenüber GP beibehalten. Das sind bei zwei erreichbaren Gebern acht Käufe und zwei eigene Fragen, bei eingeschränkter Erreichbarkeit drei Käufe und sieben Fragen. Jeder Geber hat 792 Beispiele gesehen. Dieses Training zählt separat. Die lokale Kontrolle setzt alle zehn Gelegenheiten für eigene Beispiele ein.

Im Unterricht führt der Empfänger mit gleich gewichteten Beiträgen selbst binäre Entscheidungen aus. Sein einziges nachträgliches Lernsignal ist die Richtigkeit der gewählten Antwort. Bei zwei Alternativen ergibt sich daraus die richtige Richtung. Je Start und Lage dienen zwölf Einzelentscheidungen vor und zwölf weitere nach vier zusätzlichen eigenen Beispielen pro Tätigkeit dem Lernen. Die 128 Lehrstarts 24000–24127 liefern so 12.288 Rückmeldungen. Wo kein fremder Beitrag vorliegt, bleibt die lokale Zeile unverändert und die Beobachtung trägt einen Nullvektor zur Schätzung bei. Die Regel, die Quellenlage und die Prüfantworten sind dem Kopf verborgen.

Die zehn vorgegebenen Merkmale kombinieren lokale und fremde Richtungen mit der Zahl eigener Belege, dem vorzeichenbehafteten quadrierten Kosinus zur eigenen Richtung und der Übereinstimmung der Geber untereinander. Eine lineare Regression mit Regularisierung 12 lernt eine einzige Gewichtung über die vier Tätigkeiten. Ein negativer Faktor kann einen Beitrag umkehren. Die Kontrollregression verschiebt den Rücklauf zyklisch um eine Beobachtung. Das ist eine Störung der Zuordnung, keine unabhängige Zufallsstichprobe. Beide Lösungen sind vor dem Test fest. Nur die Erfahrung der einzelnen Arbeitskopie entwickelt sich weiter.

Im Test wird die Mischung pro Tätigkeit nach Käufen, Lehre und gezieltem Entzug als lokale Gewichtszeile berechnet. Die Anwendung benötigt nur den [GM-Kopf](PT11GM_RESULTS.md). Ein separater Verwaltungsstand mit Herkunft und eigener Erfahrung wird für das spätere Entfernen eines Beitrags benötigt. Die interne Mischung ist selektiv. Die Entscheidung, zunächst alle erreichbaren Beiträge zu kaufen, ist vorgegeben.

## Getrennte Prüfung

256 neue Starts 24128–24383. Jeder Start umfasst 24 Einzelaufgaben und 24 Dreieraufträge auf getrennten Eingaben. Nur drei richtige Entscheidungen zusammen lösen einen Auftrag. Beide Zahlen je Zelle zeigen vollständige Aufträge direkt nach der Zahlung und nach vier zusätzlichen eigenen Beobachtungen je Tätigkeit.

| Weg | Passend | Unabhängig gestört | Gemeinsam gestört | Eingeschränkt |
|---|---:|---:|---:|---:|
| Gezielt lokal | 2.168 / 2.541 | 2.168 / 2.541 | 2.168 / 2.541 | 2.168 / 2.541 |
| GP-Einzelprüfung | 2.333 / 2.931 | 2.160 / 2.755 | 2.141 / 2.675 | 2.350 / 2.813 |
| Festes GH | 2.892 / 3.915 | 2.656 / 3.543 | 2.540 / 3.441 | 2.664 / 3.275 |
| Mittel | 3.758 / 4.110 | 2.246 / 2.588 | 1.771 / 1.947 | 2.858 / 3.304 |
| GH mit denselben Käufen wie der Lernkopf | 2.671 / 3.882 | 2.514 / 3.532 | 2.358 / 3.388 | 2.651 / 3.275 |
| Verschobene Rückmeldungen | 336 / 385 | 371 / 446 | 352 / 404 | 1.048 / 1.142 |
| Gelernt | 4.281 / 4.464 | 3.232 / 3.876 | 2.766 / 3.672 | 3.306 / 3.567 |

Die GP-Einzelprüfung zahlt in der eingeschränkten Lage 2.533 von 2.560 verfügbaren Einheiten, in den übrigen alle. Der neue Weg zahlt immer den vollen Betrag. Die Wege mit gleichen Käufen isolieren die Wirkung der Gewichte. Gegen das feste GH mit denselben Käufen liegen nach dem Fortlernen 186 zu 35, 167 zu 48, 157 zu 67 und 143 zu 66 gewonnene bzw. verlorene Starts vor. Unentschieden sind in diesen Paaren ausgelassen.

| Lage | Einzelaufgaben gelernt vorher / nachher | Zuvor gelöste Dreieraufträge nach Lehre verloren | Nach Lehre nur lokal gelöst | Nach Lehre nur durch die stärkste Kontrolle gelöst |
|---|---:|---:|---:|---:|
| Passend | 5.460 / 5.559 | 330 | 414 | 263 |
| Unabhängig gestört | 4.938 / 5.302 | 429 | 497 | 393 |
| Gemeinsam gestört | 4.813 / 5.233 | 345 | 622 | 481 |
| Eingeschränkt | 4.926 / 5.076 | 444 | 708 | 396 |

„Nur“ vergleicht jeweils genau zwei Wege auf derselben Aufgabe. Die stärkste Kontrolle ist je Spalte nach ihrer Gesamtzahl bestimmt, hier Mittel, GH, GH und Mittel. Die höhere Gesamtsumme verhindert weder negative Übertragung noch Vergessen einzelner Anwendungen.

## Ungesehene Fehlerarten

Nach der Hauptmessung wurden die vollständigen Koeffizienten durch die Prüfsumme der Messdatei festgelegt. Kein erneutes Lernen der Mischung. 128 frische Starts 24384–24511, je 3.072 Aufträge pro Lage und Lernstand. Beide Geber sind erreichbar. Die GH-Kontrolle erhält genau dieselben Käufe wie das Mittel und die gelernte Mischung.

| Störung | Lokal | Mittel | GH | Gelernt | Einzelaufgaben gelernt | Verlorene Dreieraufträge nach Lehre |
|---|---:|---:|---:|---:|---:|---:|
| Je Koordinate 20 % Umkehr | 1.061 / 1.244 | 1.367 / 1.519 | 1.061 / 1.325 | 1.398 / 1.506 | 2.408 / 2.453 | 219 |
| Beide Geber unverwandt | 1.061 / 1.244 | 651 / 746 | 868 / 1.076 | 738 / 917 | 1.912 / 2.091 | 225 |
| Ein Geber vollständig umgekehrt | 1.061 / 1.244 | 765 / 945 | 1.260 / 1.664 | 1.315 / 1.780 | 2.342 / 2.589 | 227 |

Nur die letzte Lage besteht das vorab festgelegte Zusatzkriterium. Gegen GH gewinnt sie 74 und verliert 37 Starts, gegen lokal 116 zu 7, gegen Mitteln 125 zu 1. Bei Teilfehlern verliert sie gegen Mitteln mit 43 zu 52 Starts. Bei sachfremdem Wissen verliert sie gegen GH mit 26 zu 82 und gegen eigenen Unterricht mit 22 zu 97. In dieser Lage löst allein die lokale Kontrolle 643 Aufträge, die der gelernte Weg verfehlt. Der gleich teure Vergleich schließt dabei auch die verdrängte eigene Lehre ein.

## Nachrechnung und Schluss

Die [Nachrechnung](evidence/pt11/selection11gp/verify_gp2.py) ermittelt die zwei Regressionen separat aus den Unterrichtsfällen. Auch nach 6.912 einzelnen Entzügen stimmen die Ergebnisse mit einem getrennten Aufbau ohne diese Zeile und mit derselben eigenen Lehre überein. Das ist kein Rückgängigmachen früherer Entscheidungen. Die [Nachrechnung des Zusatzversuchs](evidence/pt11/selection11gp/verify_stress_gp2.py) erzeugt erneut alle Geber und Entscheidungen. Die [Auswertung der Bitmasken](evidence/pt11/selection11gp/compare_gp2.py) liefert die Tabellen, Paarvergleiche und Verluste. Jeder Maskeneintrag enthält sechs Hexadezimalstellen für die 24 Einzelaufgaben und sechs für die 24 vollständigen Aufträge. Je Weg stehen beide Lernstände nebeneinander.

Der Nachweis gilt für binäre Rückmeldungen, neun gemeinsame numerische Koordinaten und trainierte lineare Köpfe. Eine Vorentscheidung über den Kauf sachfremder Quellen, die Übertragung auf die FT-Sprachaufgaben und die Assimilation allgemeiner Modellgewichte bleiben offen. Keine automatische Übernahme.
