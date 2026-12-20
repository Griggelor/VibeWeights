# Übergabe · Sprachlernen PT06L und PT06G

20. Dezember 2026 · [Messbericht](PT06L_RESULTS.md) · [Roadmap](ACTIVE_ROADMAP.md) · [vorherige Übergabe](HANDOFF_PT06.md)

Ausgangsstand [#916](https://github.com/Griggelor/VibeWeights/pull/916) auf [c2b6996f](https://github.com/Griggelor/VibeWeights/commit/c2b6996f21870de1e613488c33848a798a4ce913). Fortsetzung auf dem Zweig `research/pt06-learn-language`. CI-Nachweis und endgültiger Commit im zugehörigen Entwurf. Keine Freigabe zur Übernahme der übrigen Forschungszweige. Kein neues Testpaket. Das frühere Windows-Paket bleibt auf PT06.

## Entwicklung ohne Paketbau

Die neue [Dialogklasse](../src/vibeweights/apprentice06l.py) baut auf dem unveränderten Tutor von PT06 auf. Sie ist ein eigener Einstiegspunkt für die Entwicklung. Sie greift weder auf das produktive Journal noch auf andere Chats zu. Im installierten Projekt lautet der Einstieg:

```sh
python -m vibeweights.apprentice06l --save sitzung.json
```

Alternativ im Projektstamm den Quellpfad setzen. Unter PowerShell genügt `$env:PYTHONPATH = "src"`, unter Linux `export PYTHONPATH=src`. Für diesen Entwicklungseinstieg reicht die Python-Standardbibliothek. Alle Sätze und Bestätigungen einzeln eingeben.

### Zwei Situationen zeigen

```text
In Nord trägt Paket Mira das Zeichen Stern.
Ja
In Süd trägt Paket Jona das Zeichen Mond.
Ja
Beobachtung: Im Gebiet Nord kennzeichnet Stern die Sendung Mira.
Beobachtung: Im Gebiet Süd kennzeichnet Mond die Sendung Jona.
Ja
Beobachtung mit Antwort Stern: Welche Marke hat die Sendung Mira im Gebiet Nord?
Beobachtung mit Antwort Mond: Welche Marke hat die Sendung Jona im Gebiet Süd?
Ja
Im Gebiet Ost kennzeichnet Blatt die Sendung Jule.
Ja
Welche Marke hat die Sendung Jule im Gebiet Ost?
Ende
```

Die letzte Frage ergibt **Blatt**. Beide Sprachformen werden aus bekannten Zuständen erschlossen. Für Fragen ist die bekannte Antwort ein Teil der Demonstration. Zwei Beobachtungen müssen dieselbe Wortfolge abgesehen von den verschiedenen Rollennamen haben. Bei fehlender oder konkurrierender Beziehung gibt es keine Freigabe. Die erkannten Rollen vor Ja prüfen.

### Weitere Unterrichtswege

- Nach einem nicht verstandenen Satz kann im nächsten Zug eine Erklärung folgen, etwa `Bedeutung: In Nord trägt Paket Mira das Zeichen Stern.` Alternativ mit `Formulierung: ` ausdrücklich beginnen und den Satz danach erklären. Die Erklärung dient zum Erlernen der Sprache. Sie trägt den Beispielsachverhalt nicht ins Faktenmodell ein.
- Unmittelbar nach einem bestätigten Fakt kann eine alternative Form mit `Anders gesagt: ` gezeigt werden. Auch hier wird erst nach einer eigenen Bestätigung gelernt. Der Bezug verfällt nach einem Zug oder beim Neustart.
- `Prüfe Formulierung: ` plus Satz zeigt die Lesart ohne Ausführung. `Ändere Formulierung: ` plus Satz, danach `Bedeutung: ` plus Grundform und anschließend Ja ersetzt eine direkte Zuordnung. `Vergiss Formulierung: ` plus vollständigem Satz und Ja entfernt die ganze Konstruktion über die Welten dieses Profils. Ein Sperrwert verhindert, dass die widerrufene Form sofort wieder aus anderen Beispielen entsteht. Tatsachen benötigen ihren eigenen Widerruf.
- `--model sitzung.json` erlaubt nur Abfragen. `--resume sitzung.json --save weitere.json` lernt mit einer Kopie weiter. `--facts lernstand.json` startet mit einer Kopie der PT05/PT06-Fakten. Alle Zielpfade müssen neu sein. Die Entwicklungssitzung speichert bei Ende oder regulärem Eingabeende. Es gibt keine automatische Sicherung pro Ja. Offene Entwürfe und Beobachtungen werden nie gespeichert.

**Grenzen.** Ein Profil entspricht einem lokalen Unterrichtskontext. Es ist nicht verschlüsselt. Wortlautbestandteile, Namen und Faktgewichte sind vertraulich zu behandeln. Keinen Nutzerstand ins Repository schreiben. Höchstens 128 direkt gelernte Konstruktionen, davon 24 je Kombination aus Handlung und Relation, 128 explizite Sperren und 4096 Formen einschließlich Ableitungen. Eingaben enthalten höchstens 512 Zeichen, der Lerner betrachtet höchstens 48 Tokens. Nur unterschiedliche, einzeln geschriebene Namen mit eindeutiger Position. Der Umgang mit Verneinung und Mehrdeutigkeit beruht auf begrenzten Kontrollen. Keine automatische Autorisierung durch ein Sprachmodell.

## Nachrechnung und nächster Versuch

```sh
python scripts/trial_language06l.py
python scripts/effects06l.py
python scripts/trial_language06l.py final
python scripts/effects06l.py final
python scripts/context_trial06l.py
python scripts/profile06l.py
python -m unittest discover -s tests -p "*06l.py"
```

Der Aufruf mit `trial_language06l.py final` liefert absichtlich Exitcode 1, weil die festgelegte Fragequote verfehlt wurde. Die Tests verifizieren diesen negativen Befund und die übrigen Ausgaben. Für den historischen ersten Lauf dient [32c10c6d](https://github.com/Griggelor/VibeWeights/commit/32c10c6da1e8635333f47b0518e07a7403067d55). Der neue Kontextlerner erhielt vor der Prüfung einen eigenen [Vorabplan](PT06G_PLAN.md).

Als Nächstes sollen sich die unveränderlichen Wörter nicht mehr auf genau zwei gleich gebaute Sätze stützen müssen. Ein neuer Prüfbestand soll wechselnde Artikel, Flexion, Wortstellung und Zeichensetzung voneinander trennen. Ebenso wichtig ist der Gegenfall, dass ähnlich aussehende Sätze unterschiedliche Rollen meinen. Neue Fälle vorab absondern, außerhalb der Lernphase aufbewahren und die bisherigen Fälle ausschließlich für Regressionen verwenden. Keine automatische Übernahme des reinen Gewichtsvergleichs ohne zuverlässige Enthaltung.
