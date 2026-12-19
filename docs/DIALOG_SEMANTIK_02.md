# Dialog 02 · Gegenproben am deutschen Texteingang

[Originalversuch #891](https://github.com/Griggelor/VibeWeights/actions/runs/50517008812) am Commit 0d6bb6351a2c3253d88097dd3e65f0db8e8c5362. Acht Phi-Generierungen und acht identische Cold-Ausgaben. SHA-256 des Berichts 39c7bb94688c376e0fc2373ece534e0d09ec40522e7f2500d69f2793b1d8d4ad. Alle Vorschläge wurden abgelehnt. Keine Gewichtsänderung.

Vier exakte Tripel für Neris, Orvo, Tavo und Mira. Bei Juna filterte die Anwendung eine unzulässige Gewichtsrelation. Bei einer Frage erzeugte Phi für Rilo die Farbe „Farbe“, bei einem Pronomen das Objekt „Er“ und bei zwei Objekten nur das erste. Damit 4/4 korrekte positive Fälle und 1/4 korrekte negative Fälle auf Anwendungsebene. Das Modell lieferte in keinem der vier Negativfälle null.

## Nachträgliche Korrektur

Vor dem Modellaufruf lehnt der Terminaldialog typische Fragen, Verknüpfungen, Negationen und mehrere Sätze ab. Nach der Interpretation blockiert er typische Pronomen und identische Feldinhalte vor der Ja/Nein-Auswahl. Dabei kann eine ungeprüfte Hypothese im Journal verbleiben. Der Chat zeigt sie nicht zur Bestätigung an. Die bestehende explizite Grammatik und die allgemeine Schnittstelle bleiben unverändert.

Der Regressionstest spielt die acht beobachteten Zustände an der Schnittstelle zur Anwendung nach, zusätzlich sechs handgeschriebene Fälle. Das ist eine nachträgliche Funktionsprüfung. Die Trefferquote des ursprünglichen Modellversuchs bleibt bestehen. Der Filter kann gültige Sätze ablehnen und indirekte Fragen oder mehrdeutige Zuordnungen übersehen. Eine neue unabhängige Sprachprüfung bleibt offen.

## Zusätzliche native Kontrolle

Version 2 des Skripts zählt nur tatsächlich ausgeführte Modellaufrufe und erfasst früh abgelehnte Eingaben als host_refusal. Zu den ersten acht Fällen kommen vor dem Lauf zwei weitere Aussagen (Pavo, Sora), eine Ortsfrage und ein Pronomen nach einem Ortsadverb. Letzteres ist schon im Regressionstest enthalten. Die zwölf Fälle bilden eine gezielte Nachprüfung. Vorab blockierte Fragen fließen nicht in die Modellgenauigkeit ein. Die erste Messung bleibt am Commit von #891 reproduzierbar.
