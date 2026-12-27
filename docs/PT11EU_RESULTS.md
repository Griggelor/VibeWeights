# PT11EU · Vier neue Spezialisierungen im selben Verbund

[Vorabplan](PT11EU_PLAN.md) · [Zusammenführen](../src/vibeweights/portfolio11eu.py) · [Versuch](../scripts/portfolio11eu.py) · [Gegenproben](../tests/test_portfolio11eu.py) · [Daten](evidence/pt11/utility11ep/portfolio.json)

**Der Verbund wächst von zwei auf sechs aktive Köpfe.** Vier getrennt bestätigte Beiträge ließen sich in jeder der 24 Reihenfolgen zusammenfügen. Pro Rollenbelegung waren alle Endstände gleich. Ein einzelner Beitrag ließ sich entziehen und erneut einsetzen. Die anderen drei blieben nutzbar. Es waren keine weiteren Lehrerauskünfte für das Zusammenfügen nötig.

## Warum der Kopf allein nicht reicht

Bei der Prüfung von [EQ3](PT11EQ3_RESULTS.md) entstand ein konkreter Verlust. Wird nur der aktive EL-Verbund als Elternstand eines neuen Vorschlags weitergegeben, bleiben die gelernten Rollen, aber die Prüfung erweiterter Ablehnungen geht verloren. Die Einzelaufnahme lehnt deshalb einen aus dem Belegzusammenhang gelösten EQ-Elternstand ab. EU verarbeitet die vollständigen Belege einschließlich der Prüfsätze. Das erlaubt mehrere Spezialisierungen auf derselben belegten Ausgangsschule. Die Beschränkung auf eine solche Schule ist für diesen Versuch nötig. Ein späterer Umbau der Elternschule erfordert eine erneute Verträglichkeitsprüfung.

Die aufrufende Stelle liefert die unveränderte Elterninstanz, die Belege und die aktuell autorisierte Menge ihrer Kennungen. Reihenfolge ist unerheblich. Bei fehlenden, doppelten, vertauschten oder unzulässigen Belegen bricht die Konstruktion ab. Jeder Einzelbeitrag muss seine eigene Prüfung erneut bestehen. Nach dem Zusammenfügen werden alle Unterrichts- und Prüfantworten erneut abgerufen. Vorher richtige Antworten müssen einschließlich des zuständigen Kopfes erhalten bleiben. Frühere Ablehnungen dürfen keine Zustimmung werden. Explizit positive Belege dürfen keine fremde Sperre erhalten. Bereits bestehende Konflikte zwischen zwei Themen können weiterhin offenbleiben. Überlappende Anker lösen eine Ablehnung des Zusammenschlusses aus. Für diese Fälle fehlt bislang ein zuverlässiges fachliches Fusionskriterium.

Die Belege bleiben getrennt widerrufbar. Beim Entfernen eines Beitrags entsteht aus den übrigen ein neuer Stand auf demselben Elternverbund. Eine gemeinsame Sperre bleibt wirksam, solange wenigstens ein wirksamer Beitrag sie stützt. Einzigartige Sperren fallen mit ihrem letzten Beleg weg. In acht gezielten Fällen kam dadurch eine frühere Antwort des Elternverbunds wieder zum Vorschein. Eine Rücknahme ist keine Wahrheitsgarantie. Bei vollständigem Widerruf liefert die leere Zusammenstellung den ursprünglichen Stand bytegleich zurück.

## Messung

Die KI-Versuchsleitung verwendete die bekannten EQ-Themen mit beiden Rollenbelegungen und einer eigenen Ablehnung je Thema. Je Beitrag vier Unterrichts- und vier Prüfrückmeldungen. Die gesonderte Auswertung lud den Elternstand und die vier unabhängig entstandenen Belege ohne Lehrerruf aus Dateien. Die Kennungen liegen in diesem Offlineversuch in einem simulierten Hostverzeichnis. Für die spätere Anwendung muss die aktuelle Mitgliedschaft außerhalb rücksetzbarer Arbeitskopien verwaltet werden.

| Prüfung | Beobachtung für beide Belegungen zusammen |
|---|---|
| Aufbau | 48 Reihenfolgen mit 192 Zwischenständen. Je 16 verschiedene Teilmengen einschließlich Elternstand |
| Endverbund | 24/24 neue und 4/4 alte Rollen beantwortet |
| Bewusst offen | 16 Ablehnungen, 24 Mischungen neuer Köpfe, acht Alt-Neu-Konflikte und zwei fremde Kontexte blieben offen |
| Entzug eines Beitrags | Acht Varianten. 72/72 verbleibende neue und 16/16 alte Rollen richtig. Alle 24 Anfragen an das entfernte Fach blieben offen |
| Rollenereignisse | 156 im vollständigen Verbund und 496 nach Einzelentzug. Beide Satzrichtungen und alle Enthaltungen stimmten mit dem erwarteten Pfad überein |
| Platz je Belegung | 3.780 Byte für vier Belege samt wiederholten Elterndaten und 1.620 Byte für den aktiven EL-Verbund. Die Sperrprüfung benötigt die Belege zusätzlich zum Kopf |

Die Wiederholungen testen Permutationsinvarianz, selektiven Widerruf und Rollenübertragung. Es sind bekannte Themen mit neuen kurzen Wortkombinationen. Die zwölf unabhängig erstellten Tests prüfen unter anderem fünf neue Köpfe, unterschiedliche Rollen, geteilte und fremde Sperren, einen konfligierenden Zusatzanker und beschädigte Einzelbelege trotz neuer Prüfsumme. Sie erkannten sieben gezielte Änderungen am Verhalten in einer separaten Prüfung.

**Entscheidung.** Für weitere Versuche vollständige, einzeln widerrufbare Beiträge und einen gemeinsamen Empfänger verwenden. Das Programm baut den Stand bei jeder Änderung neu auf. Es gibt keine automatische Veröffentlichung, keine behauptete Ersparnis bei großen Verbünden und keine dauerhafte Änderung des Weltbildkerns. Offen bleiben unzuverlässige Lehrer, geänderte Elternstände, größere und überlappende Wissensbereiche sowie die gemeinsame Buchung über [ER](PT11ER_RESULTS.md).
