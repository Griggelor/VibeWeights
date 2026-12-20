# PT06N · Rückfrage zu zwei Formulierungen

PT06N erweitert PT06V um eine vorsichtige Rückfrage, wenn zwei gezeigte,
verschiedene Formulierungen nicht als PT06V-Paar übernehmbar sind. Beide müssen
sich auf dieselbe bestätigte Beziehung und Sprachhandlung beziehen. Mindestens
eine Beobachtung muss für sich eindeutig sein. Bei der anderen darf der
gleiche Wert auch für weitere Beziehungen belegt sein, solange die Rollen der
Namen eindeutig sind. In diesem Fall darf die eine Übereinstimmung nur eine
Nachfrage auslösen. Beide neuen Belege müssen jeweils unabhängig und eindeutig
passen. Abweichende Welten und Namen sind erforderlich. Zwei mehrdeutige
Beobachtungen, bekannte Widersprüche oder konkurrierende Rollenzuordnungen
lösen auf diesem Weg keine Übernahme aus. Die bestehenden Schranken
für unzulässige Eingaben und Verneinungen gelten weiter.

1. Zwei Beobachtungen A und B mit unterschiedlichen Formen zeigen.
2. Auf Nachfrage A mit anderen Namen und anderer Welt als A2 zeigen.
3. Auf Nachfrage B mit anderen Namen und anderer Welt als B2 zeigen.
4. Die beiden vorgeschlagenen Formen und ihre Bedeutungen prüfen und mit `Ja`
   bestätigen oder mit `Nein` verwerfen.

Die nachgereichten Formen müssen in ihren festen Wörtern, Zeichen und Rollen
exakt der jeweiligen Vorlage entsprechen. Auch ihre Fakten müssen bereits
bestätigt sein. Für beide Nachfragen je eine neue Welt und einen neuen Schlüssel zeigen. Aussagen brauchen auch neue Werte. Die Vorschau speichert keine Fakten. Ohne ausdrückliches Ja
ändert sich die Sprache nicht. Ein Abbruch, eine ungültige oder abweichende
Eingabe, eine unterbrochene Bestätigung oder ein Neustart verwirft den offenen
Schritt. Offene Schritte werden nicht gespeichert. Im eingefrorenen Abfragemodus
wird nichts gelernt. Eine Änderung von Modell oder Sprachstand während der
Rückfrage verwirft den Vorschlag. Die Sitzungskennung ist eigenständig.
PT06V-Sitzungen werden nicht als PT06N-Sitzungen geladen oder umgekehrt.

Für ein schon von PT06V angenommenes Paar bleibt der bisherige Ablauf A, B,
Ja erhalten. Die zusätzliche Absicherung zeigt Übereinstimmung mit bekannten
Fakten. Sie beweist nicht das natürliche Sprachverständnis der Formulierung.

Start mit `PYTHONPATH=src python -m vibeweights.inquiry06n` (optional wie bei
PT06V mit `--facts`, `--resume`, `--model` oder `--save`).

## Protokoll aus dem Test mit drei getrennten Prozessen

Bei der Entwicklung ab dem Projektverzeichnis mit gesetztem `PYTHONPATH=src` arbeiten. Eigene Sitzungsdateien sind lokale, unverschlüsselte Kopien. Für eine neue Übung nur freie Dateinamen wählen.

Mit `python -m vibeweights.inquiry06n --save erste.json` beginnen. Jede der fünf Tatsachen einzeln bestätigen. Die erste Beobachtung passt zu Zeichen und Farbe. Die zusätzliche Übung entscheidet zwischen beiden Möglichkeiten.

```text
In Nord trägt Paket Mira das Zeichen Stern.
Ja
In Süd trägt Paket Jona das Zeichen Mond.
Ja
In Tal trägt Paket Bora das Zeichen Herz.
Ja
In West trägt Paket Lina das Zeichen Sonne.
Ja
In Nord hat Paket Mira die Farbe Stern.
Ja
Beobachtung: In Nord markiert Stern die Sendung Mira.
Beobachtung: Jona bekommt im Gebiet Süd die Kennung Mond.
Beobachtung: In Tal markiert Herz die Sendung Bora.
Beobachtung: Lina bekommt im Gebiet West die Kennung Sonne.
Ja
Ende
```

Der Dialog fragt nach der zweiten Beobachtung ausdrücklich nach einer weiteren Demonstration der ersten Form und danach der zweiten. Erst nach Prüfung der Vorschau mit `Ja` bestätigen.

Mit `python -m vibeweights.inquiry06n --resume erste.json --save zweite.json` erneut starten.

```text
In Hafen markiert Blume die Sendung Arne.
Ja
Ende
```

Mit `python -m vibeweights.inquiry06n --model zweite.json` die Frage `Welches Zeichen trägt Paket Arne in Hafen?` stellen. Aus der neu erlernten Formulierung hat die Sitzung den Wert **Blume** übernommen. Mit `Ende` schließen. Der [Prozesstest](../tests/test_inquiry06n.py) prüft auch den Erhalt der ersten Datei. Die sozialen Versuche laufen getrennt vom lokalen Dialog.
