# Modulare, evolutionäre Kompetenzassimilation

[Aktueller Einstieg nach PT11GB](#einstieg-für-den-nächsten-chat) · [Offene Prüfungen ab PT11GC](BACKLOG.md#nächste-arbeitspakete)

**Projektentscheidung vom 26. Dezember 2026 nach PT11BO.** Der Projektinitiator hat die kumulative Entwicklung von Fähigkeiten zum zentralen Forschungsschwerpunkt erklärt. Die vier Stufen unten sind die vereinbarte Richtung. Die ersten Ergebnisse zu allen vier Stufen stehen unten. Die Stufen bezeichnen Forschungsnachweise, keine Freigaben.

[Roadmap](ACTIVE_ROADMAP.md) · [Backlog](BACKLOG.md) · [Populationsarchitektur](POPULATION_FIRST_LEARNING_ARCHITECTURE.md) · [Bisherige Assimilationswege](ASSIMILATION_TARGET_AND_STATUS.md)

## Ziel

Viele kleine Lernende sollen parallel unterschiedliche Fähigkeiten erwerben. Eine größere Population soll diese Fähigkeiten kombinieren, einzeln verbessern, austauschen und bei Bedarf wieder entfernen können. Eine neue Generation soll auf den Fähigkeiten ihrer Vorgänger aufbauen. Der Forschungsmaßstab ist, wie viel zusätzlicher Nutzen beim Empfänger nach Wegfall des Spenders und nach weiteren Lernschritten erhalten bleibt.

Zwei Ergebnisse getrennt prüfen. Erstens kann ein Verbund zur Laufzeit passende Spezialisten auswählen. Zweitens könnte ein größeres gemeinsames Modell die Fähigkeiten dauerhaft in seine eigenen Gewichte aufnehmen und ohne separat geladene Spezialisten anwenden. Für diesen zweiten Nachweis die externen Module entfernen und auch neue Aufgaben testen, die mehrere Fähigkeiten gleichzeitig erfordern.

Ein Beispiel für das Langzeitziel wäre ein lokaler Assistent, der ein verbessertes Verständnis von Elektrotechnik übernimmt. Er soll es zusammen mit bereits vorhandener Mathematik und Sprachfähigkeit für eine neue Aufgabe verwenden. Seine persönlichen Arbeitsweisen, privaten Beispiele und übrigen Fähigkeiten sollen erhalten bleiben. Das Beispiel beschreibt eine Anwendung. Welche Spezialisierungen, Gruppengrößen und Kommunikationswege die Population entwickelt, bleibt offen.

## Was PT11BO tatsächlich zeigt

| Beobachtung | Reichweite des Ergebnisses |
|---|---|
| [Einzelner Hörkopf](CAPSULE11BO_RESULTS.md) mit 5.232 Byte statt 28.316 Byte einschließlich Basis | Der Empfänger besitzt bereits exakt dieselbe Basis. Übertragen werden Ausgangsgewichte, Zuständigkeitsneuron und Prüfdaten für das Dateiformat. Der Import braucht keine Lernbeispiele des Senders und kein erneutes Training. |
| [Getrenntes Lernen](SIBLINGS11BO_RESULTS.md) mit 20 Aufteilungen, davon 14 mit übertragenem Kopf | Zwei Nachfolger einer eingefrorenen Basis erhielten verschiedene Lernpaare. Alle 20 Endstände entsprachen bytegenau der gemeinsamen Aufnahme. Beide Seiten teilten Basis, Bildleser und alte Reserve. Die sechs Stimmen wurden mehrfach verwendet und künstlich Bildern zugeordnet. |
| Auf der dritten Stimme 2.906 → 3.307 richtige Antworten von 4.000 | Netto +401. Gleichzeitig gingen 52 richtige Antworten auf den zwei früher erworbenen Stimmen und eine auf den alten Stimmen verloren. Dieselben Fehler traten bei gemeinsamer Aufnahme auf. |
| [Prüfung beim Empfänger](PROTECT11BO_RESULTS.md) mit 450 eigenen Beispielen | Bei zwei Auslosungen sanken die früheren Bruttoverluste von 52 auf 12 und von 29 auf 11. In der zweiten Reihe waren höchstens sieben Verluste zulässig. Dafür brauchte der Empfänger lokal 1.728.000 Byte Merkmale. |
| [Übertragene Lernregeln](PT11BO_RESULTS.md) auf einer zweiten Wortliste | Frühere Entscheidungen halfen bei neuen Vorschlägen. Die zusätzliche Regel wurde von uns entworfen, ihre Gewichte wurden gelernt. Der lokale Filter erreichte 50 Kostenpunkte, mit Unterricht 50,71. Die Regeln setzen einen gesondert kodierten Wortschatz voraus. |

Die Befunde zeigen einen funktionierenden Austausch in einem begrenzten Modell. Sie lassen offen, ob eine Kompetenz über viele Köpfe verteilt ist, ob der Austausch ganzer Gruppen gelingt und ob eine größere Population bei gleichem Aufwand besser arbeitet. Ein autonom erzeugtes Lernverfahren, der Austausch zwischen beliebigen LLMs und eine Einsparung von Vortrainingstokens sind nicht belegt.

## Vier Entwicklungsstufen

| Stufe | Fragestellung und Umsetzung | Entscheidender Nachweis |
|---|---|---|
| **1 · Gleiche Basis** | Getrennt trainierte Spezialisten aufnehmen. Ein vorhandenes Modul gezielt aktualisieren, mit anderen kombinieren und bei Regression zurücksetzen. Danach einzelne und überlappende Gruppen erproben. | Das neue Verhalten wirkt ohne Spender auf unbekannten Fällen. Frühere Fähigkeiten, persönliche Zustände und abhängige Gruppen werden geprüft. Die letzte gültige Fassung ist wiederherstellbar. PT11BO belegt den Teilfall der Aufnahme und Rücknahme einzelner Hörköpfe. |
| **2 · Gemeinsame Abstammung, unterschiedliche Entwicklung** | Nach dem Verzweigen verändern beide Lernenden auch innere Gewichte oder Strukturen. Kompatible Teilräume ermitteln und nötige Anpassungen mit kleinen, getrennten Beispielsätzen lernen. | Vorteile gegenüber erneutem lokalem Lernen, einfachem Adapter und unverändertem Empfänger über mehrere Abstände zum gemeinsamen Vorfahren. Eine unpassende Basis wird im bisherigen Direktimport weiterhin abgelehnt. |
| **3 · Unterschiedliche Architekturen** | Bei einer gemessenen Kompetenzlücke [Fragmente](FRAGMENT_ASSIMILATION.md), [erlernte Verbindungen](RELAY_ASSIMILATION_QUOKKA.md) und Unterricht über beobachtbares Verhalten vergleichen. | Nach Entfernung von Spender, Kontext und Cache eine neue Aufgabe lösen. Gegen gleich teures Nachlernen, vertauschte Verbindungen und einen uninformierten Spender bestehen. Dauerhafter Zugriff auf das Quellmodell wird getrennt als externe Hilfe gemessen. |
| **4 · Autonome evolutionäre Population** | Lernende erkennen Defizite, wählen Quellen und Partner, erzeugen konkurrierende Varianten und entscheiden über Kooperation, Weitergabe oder Ruhenlassen. Auch verbesserte Lernverfahren selbst sollen vererbbar sein. | Über mehrere Generationen mehr erhaltene Fähigkeiten je Ressource als ohne Austausch, bei zufälliger Partnerwahl und mit festem Lernverfahren. Ein frischer Nachfolger profitiert auf neuen Aufgaben. Die aktive Gruppe löst zusätzlich Aufgaben, die kein beteiligter Kopf allein bewältigt. |

Die Stufen ordnen Nachweise. Eine Hypothese aus einer späteren Stufe darf früh und isoliert erprobt werden. Die [offene Entstehung von Experten](OPEN_EVOLUTIONARY_BIRTH_AND_SOCIAL_MATURATION.md), freie Sprache und der [geschützte Weltbildkern](EVOLUTIONARY_WORLD_MODEL.md) bleiben Bestandteil derselben Architektur.

## Was ein einzelnes Upgrade leisten muss

1. **Bedarf belegen.** Am Empfänger unterscheiden, ob Kompetenz fehlt, ein geeigneter Kopf nicht erreicht wird oder die Ausgabe fehlschlägt. Den Beitrag durch gezieltes Abschalten und Austauschen prüfen.
2. **Herkunft festhalten.** Ausgangsbasis, alte und neue Revision, Eltern, Schnittstellen, Abhängigkeiten, erlaubte Verwendung und gemessene Wirkung dokumentieren. Eine Prüfsumme allein belegt keine vertrauenswürdige Herkunft. Auch Gewichte können persönliche Informationen enthalten. Eine Weitergabe an Dritte erfordert eine gesonderte Freigabe.
3. **Auf einer Kopie vergleichen.** Der Empfänger prüft alte, neue und kombinierte Aufgaben. Gegen die vorhandene Version, bloßes Hinzufügen und lokales Nachlernen antreten. Auch verworfene Kandidaten und verschlechterte Einzelantworten zählen.
4. **Gezielt wechseln.** Bei bestandener Prüfung die neue Revision zusammen mit ihren Zuständigkeiten aktivieren. Bei veralteter Ausgangsversion, fehlerhafter Datei, unterbrochener Übernahme oder unklaren Abhängigkeiten bleibt die letzte gültige Version nutzbar.
5. **Nachwirkung kontrollieren.** Nach Neustart, weiteren Fachwechseln und Rücknahme prüfen, welche Antworten tatsächlich vom Upgrade abhängen. Später unabhängig Gelerntes muss erhalten bleiben. Ein vollständiges Zurückspielen des alten Modells genügt dafür nicht.
6. **Skalierung messen.** Übertragene Bytes, aktiven und ausgelagerten Speicher, Reserve, Lern- und Prüfzeit, Energie, Latenz, Auskünfte und Zahl der tatsächlich berechneten Köpfe getrennt erfassen. Bei wachsender Population auch selektives Laden und den Preis der Suche nach dem passenden Kopf prüfen.

## Einstieg für den nächsten Chat

**29. Dezember 2026 · PT11FR bis GB** · [Nachbau und Ergebnisse](COURSE11FR.md) · [Getesteter Code](https://github.com/Griggelor/VibeWeights/commit/1cbc6d7bef89a0d804f95a8377e243fb0f2a1fae) · [2.356 PT11-Tests und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52610594652) · [Elf Berichte und drei Lernprodukte](evidence/pt11/demand11fr/index.json)

1. Für den Bedarfsversuch die [FR-Köpfe](evidence/pt11/demand11fr/models.json) und für die Nachfrageprognose die [FY-Gewichte](evidence/pt11/demand11fr/weights.json) verwenden. Die 32 Prüfstarts 672–703 aus [GB](PT11GB_RESULTS.md) wurden schon in zwei gepaarten Varianten genutzt. Für [GC](BACKLOG.md#nächste-arbeitspakete) ab 704 trennen, ob die Nachfrage wechselt und ob sich ein anderer Kauf lohnt. [FX](PT11FX_RESULTS.md) zeigt den Schaden erzwungener Ausgaben. Die gemeinsame Obergrenze darf den Verzicht erlauben.
2. [FZ](PT11FZ_RESULTS.md) importiert zwei vorzeichenbehaftete Ertragssummen eines kompatiblen [FT](PT11FT_RESULTS.md)-Kopfes. Der Empfänger verwendet sie nach Neustart ohne Spender auf unbekannten Kombinationen. Ein externer Beleg bindet Quellrevision und vollständigen Empfänger. Eine weitere überlappende Quelle bleibt nach Entzug in 48 von 48 Fällen exakt erhalten. Die Übernahme ist additiv und nachvollziehbar. Ein neuartiger Denkkern oder eine freie Übertragung zwischen fremden Architekturen ist damit nicht belegt.
3. [GA](PT11GA_RESULTS.md) bestätigt nach eigener Weiterentwicklung 72 von 72 exakten Entnahmen. Bei völlig gegensätzlichem Bedarf 658 richtige Zusagen mit Filter und lokal, 619 ungefiltert und 727 mit der lokalen Tabelle. Der Import braucht eine belastbare Schätzung des zusätzlichen Werts für den Empfänger. Vor der nächsten Aufnahme die lokal beste Mischung bei knapper und reichlicher Erfahrung bestimmen.
4. [FU](PT11FU_RESULTS.md) und [FV](PT11FV_RESULTS.md) verwenden konstruierte Vektoren. Die günstigste Geometrie verschleiert einen systematischen Fehler bei gestörter Ausrichtung. Kein neuer nativer Abruf, keine Freigabe. Die [frühere native Prüfung](PT11FN2_RESULTS.md) und die ursprünglichen 1/24 bleiben eigene Untersuchungen. Cale ist optional und ausgeschaltet. Alle neuen Fähigkeiten bleiben außerhalb des Weltbildkerns und der aktiven Population.

### Vorherige Übergabe ab PT11FK

**29. Dezember 2026 · PT11FK bis FQ** · [Nachbau](COURSE11FK.md) · [Geprüfter Code](https://github.com/Griggelor/VibeWeights/commit/0dc6d27d1888b814e568fd9e3e2dd4a5dbca517f) · [2.282 PT11-Tests und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52593992562) · [Neun Berichte](evidence/pt11/feedback11fk/index.json)

1. [FK](PT11FK_RESULTS.md) bildet einen neuen abnehmbaren Bewertungskopf aus 768 Entscheidungen mit unvollständiger Rückmeldung. Für die Wiederaufnahme den gesamten Lernzustand, die ausstehenden Belege und den maßgeblichen Stand beim Host sichern. Der kleine Anwendungskopf allein reicht nur zum Entscheiden. [FQ](PT11FQ_RESULTS.md) trennt Rückmeldung, Gewichte und Wahl. Damals unbenutzte Starts ab 496.
2. [FL](PT11FL_RESULTS.md) bestätigt den Wiederaufbau aus einer exakten Kopie zur aktuellen Hostrevision. Alte Stände nicht reaktivieren. [FM](PT11FM_RESULTS.md) verlangt Übereinstimmung der beantworteten Frage mit ihrem Geltungsbereich. Nach Rücknahme oder Neubesetzung eine frühere Antwort nicht als aktuelle Zuständigkeit verwenden.
3. [FN](PT11FN_RESULTS.md) und [FN2](PT11FN2_RESULTS.md) wählen vor der Zeilenauslese zwischen lokaler Fortsetzung und Hinweisen. [FO](PT11FO_RESULTS.md) betrifft die anfänglichen Zuordnungen. [FP](PT11FP_RESULTS.md) kombiniert getrennt gemessene Ergebnisse. Ein gemeinsamer Blindlauf einschließlich eines Verzichts auf den Spender steht aus. Keine Freigabe zur Übernahme. Menschlich erstellte Gruppen und Windows-Messungen fehlen.
4. [FR](BACKLOG.md#nächste-arbeitspakete) prüft eine spätere Wahl mit neuen Nutzungsbeobachtungen. Zuerst gegen einfache Schätzungen und den unveränderten Kopf messen. Der Weltbildkern, die aktive Population und die Standards für Unterricht und Anwendung bleiben unverändert.

### Vorherige Übergabe ab PT11FF

**29. Dezember 2026 · PT11FF bis FJ** · [Nachbau](COURSE11FF.md) · [Geprüfter Code](https://github.com/Griggelor/VibeWeights/commit/75738a398fb0a44440cfc802f42df3e1350fa233) · [Regression und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52569339595) · [Archiv](evidence/pt11/allocation11ff/index.json)

1. Die früheren Köpfe FA und FE schätzen lokale Handlungswerte. [FF](PT11FF_RESULTS.md) optimiert gemeinsam. [FF2](PT11FF2_RESULTS.md) lernt zusätzlich, wann sich das lohnt. Die Gewichte stammen aus bezahlten Vergleichen beider Wege. Für [FK](BACKLOG.md#nächste-arbeitspakete) den Zugriff auf Ergebnisse nicht ausgeführter Wege vor dem Lerner trennen. Preise, spätere Nutzung und Wahlwahrscheinlichkeit im Bericht auseinanderhalten.
2. Aktuelle Antworten nach einer Rücknahme über [FG](PT11FG_RESULTS.md) und den vertrauenswürdigen Host abrufen. Eine historische Momentaufnahme bleibt historisch. Bei mehreren EX-Bewertungen [FI](PT11FI_RESULTS.md) statt des FC-Einzelplatzes verwenden. Jede Änderung des EX-Stands verlangt erneute Bindung im Versuch. Erkannte Schreibausfälle geben keinen Erfolg zurück.
3. [FH](PT11FH_RESULTS.md) legt die Kosten einer vorgegebenen Mischung bekannter und unbekannter Paare offen. Neue Formulierungen und wirklich unbekannte Beziehungen getrennt prüfen. Zurückstellung ist keine neu erworbene Rolle.
4. [FJ](PT11FJ_RESULTS.md) prüfte die veränderte Kompetenz nach Neustart ohne Spender. Selektive Gewichte bleiben ein ausgeschalteter, abnehmbarer Hinweisgeber. 44/144 bei 144 Bit reichen gegenüber 46/144 lokal nicht aus. Die vier vorhandenen Gruppen sind Entwicklungsdaten. Eigenständige menschliche Aufgaben und Strix-Messungen bleiben offen.

### Vorherige Übergabe ab PT11FA

**29. Dezember 2026 · PT11FA bis FE** · [Nachbau](COURSE11FA.md) · [Code 913a3bcd](https://github.com/Griggelor/VibeWeights/commit/913a3bcd1cacc284510aaff7f8f617dc8e91af73) · [Regression und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52485542238) · [Elf Dateien mit Prüfsummen](evidence/pt11/assessment11fa/index.json)

**Was bemerkt das Netz von selbst?** [FE](PT11FE_RESULTS.md) bewertet bereits gelernte Antworten, obwohl niemand sie beanstandet hat. Für 125 Prüfungen aus dem verbleibenden Budget vermeidet es 281 falsche Anwendungen und verliert 27 richtige. Auf 16 neuen Starts erreicht es im Mittel 202,84 Punkte je 640 Nutzungen. Die einfache Wahl nach früherem Fehlurteil und dann Häufigkeit erreicht 202,74. Diese Kontrolle lässt weniger Fehler durch. Der Unterschied reicht für keine allgemeine Freigabe. 1.567 falsche Anwendungen ohne vorangegangene Meldung bleiben bestehen.

**Welchen Preis hat die Korrektur?** [FA und FA2](PT11FA_RESULTS.md) lernen, ob eine beanstandete Auskunft weiterverwendet, ausgesetzt, geprüft oder erneut unterrichtet werden soll. Bei 256 späteren Vergleichsfällen ließen sich 133 nutzlose Kontakte ohne eine Modelländerung einsparen. Das pauschale Neuverteilen verschlechterte den Mittelwert. Bei gleichzeitiger Schwäche beider Lehrer bleibt die einfache unabhängige Prüfung überlegen.

**Welche Rolle hat Sprache?** [FB](PT11FB_RESULTS.md) sammelt offene Beziehungen und wählt Gegenfragen. Bei 768 Lehrantworten gelangen im regulären Versuch 229 statt 155 oder 156 von 640 möglichen Rollen. Bei vollständig fremden Begriffen machte jedes Verfahren 64 falsche Zusagen auf 256 Prüfungen. Die adaptive Wahl hat keine zuvor unbeobachtete Kombination genutzt. Der Vorteil der Kombination selbst bleibt offen.

**Was bleibt bei Änderungen erhalten?** [FC](PT11FC_RESULTS.md) bindet eine einzelne Bewertung an eine EX-Revision. Der FA-Kopf kann auf einer Arbeitskopie die beanstandete Antwort vorläufig zurückstellen. Bei einer abgelegten, ungültigen oder veralteten Bewertung antwortet EX. Der Status ist über `Review.observe` sichtbar. Die vorläufige Zurückstellung erhält den Anker für gemischte Aufgaben. Nach vollständigem Entzug kann der verbleibende Experte die Mischfrage allein beantworten.

**Wozu dient der Gewichtsabruf?** [FD](PT11FD_RESULTS.md) liest 150 von 903 W8-Zeilen. Die andere fünfte Frage erzeugte in 128 Vergleichen kein anderes Endmodell. Auf drei der vier Gruppen konnte hier selbst die nachträglich beste einzelne Änderung keinen zusätzlichen Treffer bringen. R2 bleibt abnehmbar und standardmäßig aus. Der ältere allgemeine Transfer von 1/24 bleibt separat.

Die damals vorgesehenen Arbeiten ab FF sind in der [Folgerunde](COURSE11FF.md) dokumentiert.

### Vorherige Runde ab PT11EV

**27. Dezember 2026 · PT11EV bis EZ** · [Nachbau](COURSE11EV.md) · [Code baab2b86](https://github.com/Griggelor/VibeWeights/commit/baab2b861412b55baa2513a799ebff19887e81c3) · [2.129 PT11-Tests und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52178457431) · [Zehn Berichte](evidence/pt11/selection11ev/index.json)

**Welche Frage lohnt sich?** [EV](PT11EV_RESULTS.md) kombiniert Nutzungen, korrigierbare Urteile und Preis. Über drei künstliche Nachfrageverläufe liefert die genaue Optimierung 88,85 Nettopunkte je 320 Anwendungen, die einfache Wahl pro Preis 98,73. Bei gleichem Preisverfahren hilft alternde Erfahrung nach dem Lehrertausch in EV2, schadet aber bei stabilen Quellen. In EV3 schätzt der Lernende mögliche Wechselzeitpunkte aus den Rückmeldungen. Alle vier Verfahren verlieren gegen Enthaltung, wenn beide Lehrenden schlecht werden.

**Wann muss eine erworbene Antwort wieder aussetzen?** [EZ](PT11EZ_RESULTS.md) spielt 64 EV3-Verläufe in weiteren Aufgaben durch. Das Zurückstellen beanstandeter Zeilen nach drei Runden senkt falsche Anwendungen von 46,19 auf 15,66 je 640. Es kostet auch richtige Antworten. Im regulären Versuch schützt eine weitere Runde die 26 zu früh gesperrten korrekten Zuordnungen. Bei dauerhaft falschen Urteilen gehen auch dann 186 korrekte Zuordnungen verloren. Gezielter Zweitunterricht liegt nur 0,11 Punkte vor Zufall.

**Was kann der Sprachpfad?** [EW](PT11EW_RESULTS.md) bindet Ablehnungen an den passenden Vorgang in 40 getrennten Doppelereignissen. [EW2](PT11EW2_RESULTS.md) vermindert bei gekreuzten Vorgängen falsche Zusagen von 136 auf 16 und verliert 48 mögliche Rollen. Bestätigungen erhalten gegenüber reiner Zurückstellung 24 zusätzliche richtige Antworten. Die Prüfung umfasst eng begrenzte konstruierte Formen.

**Welche Beiträge sind widerrufbar?** [EX](PT11EX_RESULTS.md) speichert mehrere Spezialisierungen, Auswahl, Elternrevision und Quellwechsel gemeinsam. Auch wenn ein dritter Kopf zwei Fehler verdeckt, wird das problematische Paar bei Aufnahme erkannt. Der optionale [EX2-Leser](PT11EX2_RESULTS.md) braucht bei 128 zusätzlichen Übergängen für einen unveränderten Stand im ersten korrigierten Lauf 0,98 statt 80,61 ms im Median. Bei geänderten Daten bleibt die vollständige Prüfung erforderlich.

**Wann nützt der Spender?** [EY](PT11EY_RESULTS.md) liest 61 statt 225 W8-Zeilen. Die lokale Wahl, beide Ausleseumfänge und beide Kontrollen auf der Teilmenge lösen je 13 von 36 neuen Szenen. Vollständige Dateiprüfung und Download bleiben nötig. Das Ergebnis aus EH3 von 1/24 bleibt separat bestehen. Kein Standardpfad für Cale.

**Damals geplant und inzwischen geprüft in [PT11FA](PT11FA_RESULTS.md).** Bei widersprüchlicher Rückmeldung selbst zwischen Weiternutzen, vorläufiger Enthaltung und bezahlter unabhängiger Prüfung wählen. Die Frist aus EZ ist eine Eigenschaft des simulierten Unterrichts. Offene und vorläufige Urteile müssen im Langzeitgedächtnis unterscheidbar bleiben. Neue Aufgaben, bisherige Stärken, unberührte Kopie und Widerruf gemeinsam messen. Aktive Population und Weltbildkern bleiben unverändert.

### Vorherige Runde ab PT11EP

**27. Dezember 2026 · PT11EP bis EU** · [Nachbau](COURSE11EP.md) · [Code e0a9090e](https://github.com/Griggelor/VibeWeights/commit/e0a9090e135209c18ab6df000f94d53b8a188d83) · [2.038 PT11-Tests und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52170976210) · [Neun Berichte](evidence/pt11/utility11ep/index.json)

**Was soll als Nächstes gelernt werden?** [EP und EP2](PT11EP_RESULTS.md) verwenden bestätigte spätere Erfolge und berichtigte Fehler der eigenen Fragen. Die Mischung zweier Gedächtnisvarianten reagierte nach Themenwechseln zu langsam. [ET](PT11ET_RESULTS.md) zählt auch früher ungelöste Anfragen mit erkennbarem Thema. Bei stabiler und wechselnder Nutzung erreicht das Verfahren zusammen 208,29 von 320 gegenüber 205,02 mit der letzten Runde und 173,21 mit EP. Keine Überlegenheit bei Gleichverteilung. Synthetische Versuche mit gleich teuren, korrekten Auskünften.

**Wie wachsen neue Fachbereiche?** [EQ](PT11EQ_RESULTS.md) kann aus einer übersehenen Fehlantwort, einer offenen Frage und einem Gegenbeispiel eine neue Zuständigkeit vorschlagen. 24/32 neue Rollenentscheidungen gelangen, acht blieben offen. [EQ3](PT11EQ3_RESULTS.md) erhält die Ablehnungen über Neustarts. Zusätzliche Formulierungen sperrten 16 harmlose Doppelereignisse. [EU](PT11EU_RESULTS.md) setzt vier getrennt gelernte Spezialisierungen auf zwei vorhandene Köpfe. Über alle 48 Reihenfolgen sind die Endstände je Rollenbelegung gleich. Acht selektive Rücknahmen bewahrten die übrigen Köpfe. Elternstand und vollständige Belege bleiben nötig.

**Was ist vertrauenswürdig?** [ER](PT11ER_RESULTS.md) verbindet Fragen, Rollen und Buchungen in einer gemeinsamen lokalen Revision. Nach einem Quellenwechsel genügten je sieben zusätzliche Antworten gegenüber zehn für Neuunterricht. [ES](PT11ES_RESULTS.md) sperrt zwölf gemeinsame Fehler bei offengelegter Abstammung. Verschwiegene Verbindungen erlauben weiterhin zwölf falsche Zusagen. Der [native R2-Hinweis](PT11EQ2_RESULTS.md) ergab auf der dritten Gruppe bei 144 Bit Gleichstand mit sechs Treffern und bei zwölf Fragen einen Treffer weniger. Keine allgemeine Aktivierung.

**Damaliger Plan [PT11EV](BACKLOG.md#nächste-arbeitspakete).** Tatsächlichen Lerngewinn, Nachfrage und Preis pro Frage gemeinsam schätzen. Gegen die letzte informative Runde vergleichen. Unzuverlässige Quellen und abweichende Rollenhäufigkeiten einführen. Den unabhängigen Prüfstrom beibehalten. Danach die Bindung von Ablehnungen an den richtigen Vorgang und den widerrufbaren, dauerhaften Unterricht mehrerer Beiträge vertiefen. Kein automatischer Schreibpfad in den Weltbildkern.

### Vorherige Runde ab PT11EK

**27. Dezember 2026 · PT11EK bis EO** · [Nachbau](COURSE11EK.md) · [Code bbdde425](https://github.com/Griggelor/VibeWeights/commit/bbdde425865cbf87d22c8f8ddfbc6c6d0af7e0de) · [1.971 PT11-Tests und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52166758991) · [Sieben Berichte und Zeiten](evidence/pt11/inquiry11ek/index.json)

**Welche Bedeutung fehlt?** [EK und EK2](PT11EK_RESULTS.md) erkennen ungelöste Unterrichtsszenen und wählen Fragen nach erwarteter Wiederverwendung und Kosten. Nach dem Fehlschluss aus „die“ trennt der zweite Versuch indirekte Hinweise von bestätigten Bedeutungen. Die lokale Wahl löst 16 und 11 von jeweils 36 Szenen. Mit dem abnehmbaren [Cale-Eingang](CALE_TRANSFER.md) sind es 15 und 12. Alle vier Varianten lassen sämtliche offenen Kontrollen unbeantwortet. Kein allgemeiner Vorsprung für Cale. Das alte EH3-Ergebnis von 1/24 bleibt eine andere Aufgabe.

**Wer übernimmt die Aufgabe?** Der [Verbund EL](PT11EL_RESULTS.md) trennt Auswahl und Rollenwissen. [EO](PT11EO_RESULTS.md) beginnt mit leeren Köpfen. Der erste wirksame Beleg aktiviert eine Spezialisierung. Leere oder vollständig strittige Köpfe fallen aus dem aktiven Verbund. Der bisherige Kontextleser und die zulässigen Fachbereiche sind vorgegeben. Mehrere fehlerhafte Quellen können sich in [EM](PT11EM_RESULTS.md) weiterhin gegenseitig bestätigen. Die [dauerhafte Mehrlehrerbuchung EN](PT11EN_RESULTS.md) läuft getrennt vom EK-Dialog. Sie erhielt alle neun Kontrollstände nach Korrektur, Rücknahme und erneuter Korrektur.

**Damaliger Plan [PT11EP](BACKLOG.md#nächste-arbeitspakete).** Die spätere Nützlichkeit von Lernfragen aus eigener Erfahrung schätzen. Der häufigste Unterrichtsbedarf gewann nur auf einer der beiden Gruppen. Reihenfolgen mit gleichem Budget vergleichen. Den aktuellen Inhalt als Entwicklungsmaterial behandeln, neue Aufgaben verdeckt halten und weder den aktiven Weltbildkern noch Fakten automatisch verändern.

### Vorherige Runde ab PT11EG

Der Stand ab [START_HERE.md](../START_HERE.md) ist maßgeblich. Die folgenden Abschnitte halten den früheren Übergabestand fest.

**27. Dezember 2026 · PT11EG bis EJ** · [Nachbau](COURSE11EG.md) · [Code eb9e302e](https://github.com/Griggelor/VibeWeights/commit/eb9e302e3f28e54582cbebb9ea00871b7d45cb7f) · [1.938 PT11-Tests und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52156115919) · [Neun Messberichte](evidence/pt11/transfer11eg/index.json)

Auf dem [Forschungszweig](https://github.com/Griggelor/VibeWeights/tree/research/pt11bo-inquiry) am neuesten Stand einschließlich der Dokumentation fortfahren. Zuerst [Nachbau und Grenzen](COURSE11EG.md), [Roadmap](ACTIVE_ROADMAP.md) und [Backlog](BACKLOG.md) prüfen. Die archivierten Fehlversuche erhalten. Die erste Ortsfassung ist über ihren eigenen Commit reproduzierbar.

**Direkte Gewichtsübernahme.** Auf drei frischen Listen ergaben 45 Antwortbits mit den [R2-Eingängen allein](PT11EG_RESULTS.md) 22 bestätigte Verbindungen. Beide Auslesestellen ergaben zusammen 18, direkter Unterricht neun. Bei 24 Fragen lieferte direkter Unterricht 24 statt 14. EG3 reproduzierte alle Eingangsvektoren und 10.944 numerischen Antworten ohne den ersten Block. Download 2,59 statt 6,96 GB. Nach dem Import reichen für diesen Versuch 1.471 Byte an bestätigten Einheiten zusätzlich zum eigenen Leser.

**Überlappende Kompetenzen.** [EH](PT11EH_RESULTS.md) trennt 16 lokale Zuordnungen nach Kontext und hält Korrekturen auseinander. Von 20 eindeutigen Szenen gelangen 14, alle zehn offenen blieben unbeantwortet. Der schwierigere Unterricht in EH2 schlägt die ersten acht Angebote nicht. Eine aus Cale abgeleitete Richtung in EH3 löste nur eine von 24 neuen Szenen und antwortete bei drei von 16 offenen Fällen. Vollständige Enthaltung war günstiger.

**Beobachtung und Reparatur.** [EI](PT11EI_RESULTS.md) verbindet Namensprüfung, Rollenleser, zwei Meldungen und eine simulierte Drittbeobachtung. 576 kontrollierte Fälle gelangen. Bei drei übereinstimmenden Falschquellen blieben alle 96 Fehler möglich. Die gesonderte Ortskorrektur EI3 löste den Kai-Fall und bewahrte die alten Treffer. [EJ](PT11EJ_RESULTS.md) erholte sich nach einer verlorenen Lehrerantwort mit acht wirksamen Buchungen bei neun Aufrufen.

**Anschluss im Code.** [Router und School](../src/vibeweights/world11eh.py) trennen Kontextunterricht und Aussagen. [combine](../src/vibeweights/incident11ei.py) bindet den Schulstand an Text, Vorgang und simulierte Beobachtung. [Durable](../src/vibeweights/durable11ej.py) speichert eine offene ED3-Anfrage. Die drei Versuche haben noch keinen gemeinsamen dauerhaften Lehrprozess. Keine direkte Änderung aktiver Fakten oder des Weltbildkerns.

**Nächster Versuch [PT11EK](BACKLOG.md#nächste-arbeitspakete).** Den Lernenden bei unbekannten und widersprüchlichen Szenen selbst eine Rückfrage wählen lassen. Bei gleichem Gesamtaufwand gegen direkten Unterricht messen. Zuerst klären, wie viele spätere, anders formulierte Aufgaben eine Antwort tatsächlich löst. Die negativen EH3-Ergebnisse und alle bisherigen Prüfgruppen als bekannte Entwicklungsmaterialien behandeln.

### Vorherige Runde ab PT11EB

**27. Dezember 2026 · PT11EB bis EF4** · [Nachbau](COURSE11EB.md) · [Code eec984ca](https://github.com/Griggelor/VibeWeights/commit/eec984ca020b8a2a00bf0eafc0b422de873d63be) · [1.876 PT11-Tests und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52145067079) · [Elf Messberichte](evidence/pt11/selection11eb/index.json)

Auf dem [Forschungszweig](https://github.com/Griggelor/VibeWeights/tree/research/pt11bo-inquiry) mit dem neuesten Stand einschließlich der Dokumentation fortfahren. Für die damalige Messung zuerst [EF3 und EF4](PT11EF_RESULTS.md), [die Reihenfolge](ACTIVE_ROADMAP.md) und [die offenen Pakete](BACKLOG.md#nächste-arbeitspakete) lesen. Die lokale Schnellprüfung steht im [Nachbau](COURSE11EB.md).

**Cale als Quelle für Rückfragen.** Im [dritten Wortversuch](PT11EF_RESULTS.md) stellten zwei Auslesestellen gemeinsam acht Fragen. Fünf der 24 gesuchten Verbindungen wurden bestätigt. Der Eingang allein fand vier, der erste vollständige Block drei. Bei acht frei beantworteten Fragen ergaben sich über 64 Zufallsauswahlen im Mittel 5,5 richtige Verbindungen. Die simulierten Ja-Nein-Antworten trafen erst nach Entfernen des Spenders ein. Die kombinierte Einheit belegt 685 Byte zusätzlich zum vorhandenen Leser. Das ist ein Befund über die Auswahl von Wortpaaren. Einen isolierten allgemeinen Denkkern, geringeren Gesamtaufwand oder eine automatische Übernahme belegt er nicht.

Die bestehende Strecke läuft über [Angebote und Revision](../src/vibeweights/inquiry11ef3.py), [getrennte Einheiten](../src/vibeweights/mutual11ef2.py), [die Wortzuordnung](../src/vibeweights/alias11ef.py) und den bestehenden Rollenleser. Als Vergleich unbedingt die Eingangsvektoren allein beibehalten. Die Wahl der Fragen ist programmiert. Die Beziehungen stammen aus echten Gewichten, der simulierte Lehrer bestätigt nur einzelne Vorschläge. Der [gelernte Aufruf](PT11EB_RESULTS.md) betrifft die gesonderte Auswahl für Satzbeschreibungen. Diese Fähigkeiten sind noch nicht gemeinsam im Studio aktiviert.

**Damaliger Plan [PT11EG](BACKLOG.md#nächste-arbeitspakete).** Den Lerngewinn je tatsächlichem Aufwand gegen direkten Unterricht messen. Zuerst außerhalb der drei bekannten Wortlisten und mit einer unabhängigen Lehrperson prüfen. Anschließend auf konkurrierende Bedeutungen, Quellen und späteres Lernen ausweiten. Die erweiterte Kontrolle aus EF4 deckt alle 840 möglichen falschen Einzelverbindungen der dritten Liste ab. Bei einer einzigen festen Ablenkung konnten 792 davon unentdeckt bleiben. [Forschungsabgleich](TRANSFER_RESEARCH_11EF.md).

### Vorherige Runde ab PT11DU

**27. Dezember 2026 · PT11DU bis EA3** · [Nachbau](COURSE11DU.md) · [Code 8347c2e2](https://github.com/Griggelor/VibeWeights/commit/8347c2e226065779e8baf0a126efa55dfb3c7825) · [1.801 PT11-Tests und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52132039262) · [Neun Messberichte](evidence/pt11/roles11du/index.json)

**Fortsetzung.** Zuerst [Archiv prüfen und den lokalen Pfad aufbauen](COURSE11DU.md). Die wiederverwendbare Basis ist [DU](../src/vibeweights/triad11du.py). Darauf sitzt die separat ladbare [DZ-Erweiterung](../src/vibeweights/reference11dz.py). Die aktuelle Versuchsvariante verwendet [Open](../src/vibeweights/attribute11ea.py) mit `parallel=True, strict=True`. Die Gewichte stammen weiterhin aus DZ. Zur Kontrolle EA und EA2 getrennt laden. Die [letzte Vergleichsrechnung](../scripts/parallel11ea2.py) lädt alle Fassungen mit festem Kopf und ausdrücklich ohne automatische Umdeutung einer Berufsbezeichnung zur anonymen Person. [EventExpert](../src/vibeweights/event11dh.py) nimmt den gebundenen Leser nur über das optionale Argument `observer` entgegen. Frühere Aufrufe bleiben unverändert. Keine Freigabe über das Labor hinaus.

**Rollen und Verweise.** [DU](PT11DU_RESULTS.md) bewertet drei Personen zusammen. Mit einem vollständigen Verzeichnis ohne Rollenangaben gelingen 720 von 864 Berichten vollständig, zuvor 360. Die Berichte beruhen auf zwölf Vorlagen. Der [4.594 Byte große Zusatzkopf](PT11DZ_RESULTS.md) löst elf von zwölf neu formulierten Kontrastpaaren zu Reihenfolge, Rang und Lage. Auf der breiteren Probe DY gelang ihm nur ein vollständiges Paar von neun.

**Übertragung innerhalb des eigenen Netzes.** [EA bis EA3](PT11EA_RESULTS.md) verwendet dieselben gelernten Gewichte mit einer von uns entwickelten Suche nach wiederholten Eigenschaften. Im ersten neuen Versuch löste der Kopf neun von zwölf Paaren. Nach Überarbeitung der Bindung gelangen auf einer weiteren Liste sechs von acht Paaren ohne Fehlzuordnung. Bei beiläufigen Wiederholungen traten zwei falsche Zuschreibungen auf. Die strengere Option korrigierte beide im Nachtest. Eine frische Prüfung dieser Option steht aus. Die aktive Population, Studio und der persönliche Weltbildkern bleiben unverändert.

**Entscheidung zu Cale.** [DX und DX2](PT11DX_RESULTS.md) nutzten den abgelösten ersten R2-Block mit Originalgewichten in NumPy. Der gemeinsame Leser verbesserte die lokale Obergrenze von zehn und zwölf gelösten Formen nicht. Der erste Übertragungsweg ergab zwangsläufig wieder die lokalen Gewichte. Beim zweiten Weg veränderten sich alle 32 Schüler durch Vorhersagen auf je 30 unbeantworteten Lehrangeboten. Nach Entfernen des Spenders stiegen die Kosten im Vergleich mit dem lokalen Kopf von 160 auf 187 und von 63 auf 91. Keine Standardschicht und kein neuer Standardlehrer. Den direkten nativen Zugriff als zuschaltbare Vergleichsmöglichkeit erhalten. Eine Übernahme allgemeiner Logik ist offen.

**Damaliger Versuch [PT11EB](BACKLOG.md#nächste-arbeitspakete).** Für dieselben Wörter und dieselben Personen den Unterschied zwischen einer Personenbeschreibung und einer beiläufigen Wiederholung lernen. Die neue Zuständigkeit gegen EA3 und den älteren Leser ohne Verweissuche prüfen. Neue Texte von anderer Hand und Fälle mit unvollständigem Verzeichnis vorher trennen.

### Vorherige Runde ab PT11DM

**27. Dezember 2026 · PT11DM bis DT** · [Nachbau](COURSE11DM.md) · [Code 5fabb375](https://github.com/Griggelor/VibeWeights/commit/5fabb3755685d7df20686e4d4de91fd4b607f46b) · [1.728 PT11-Tests und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52126324722) · [Sieben Messberichte](evidence/pt11/recipient11dm/index.json)

**Damalige Fortsetzung.** Zuerst [Messberichte offline prüfen](COURSE11DM.md) und die [Fehlergruppen](PT11DT_RESULTS.md) lesen. Für die nächste Änderung vom unveränderten DR-Elternstand ausgehen, zusammen mit dessen [optionaler Korrektur](../src/vibeweights/rivals11dt.py) vergleichen. Der Aufruf [remedy11dt.py](../scripts/remedy11dt.py) baut den geprüften lokalen Pfad ohne Download nach. Die tatsächliche Verbindung bildet [EventExpert](../src/vibeweights/event11dh.py). Sein bisheriger Aufruf ohne Zusatzargumente bleibt gültig. `observer` installiert den experimentellen Leser. `gate` verlangt zwei verschiedene, ausdrücklich gebundene Meldungen zum gleichen Vorgang. Ein einzelner Bericht darf in diesem Modus keine Hypothese auslösen.

**Was der Empfänger kann.** Im [Versuch DS](PT11DS_RESULTS.md) ordnet der Host zwei Meldungen demselben Vorgang zu. Ein optionaler Experte verlangt dann, dass beide Meldungen in Akteur, Handlung und Adressat übereinstimmen. Auf 240 Vorgängen mit je vier Fragen blieben 400 von 480 erwünschten Vorschlägen erhalten. Die Zahl der unbelegten Vorschläge sank von 160 auf null. Die unabhängige Herkunft ist simuliert. Der Host gab keine Fakten frei.

**Was ihm noch fehlt.** Bei 20 gezielt erzeugten Gegenproben missverstand derselbe Leser beide Berichte gleich. Eine [einzelne Korrektur DT](PT11DT_RESULTS.md) beseitigte diese 20 Irrtümer und erhielt die regulären DS-Entscheidungen und 23.088 alte Lesarten. Auf neuen Kontrasten löste der Leser 32 von 128 Paaren vollständig, zuvor 16. Der Gewinn hängt an einer einzigen Wendung. Auf dieser Liste kostet vollständige Enthaltung weniger als der neue Leser.

**Entscheidung zu Cale.** [DP](PT11DP_RESULTS.md) bestätigt die numerische Konsistenz der vier nativen R2-Blöcke für zwei vorbereitete Folgen. In [DM und DQ](PT11DM_RESULTS.md) erreichten Fehlfestlegungen des lokalen Lesers den Wortexperten gar nicht. Bei den [24 offenen Fällen aus DR](PT11DR_RESULTS.md) erzielte der eigene Kopf nach zusätzlichem Unterricht 24 Treffer, DJ 20 und DL2 acht. In DS kamen mit diesen beiden aus Gewichten abgelösten Köpfen 352 bzw. 328 richtige Schlüsse zustande, mit eigenem Unterricht 400. Für einen festen Einbau fehlt damit ein Zusatznutzen. Als Vergleichsweg bleiben native, gezielt aktivierte Experten erhalten. Allgemeine Logikübernahme, Originalvergleich und Zielhardwaremessung sind offen.

**Damaliger Versuch [PT11DU](BACKLOG.md#nächste-arbeitspakete).** Prüfen, ob ein Kopf aus dem Bezug zwischen Handlung, möglichem Beteiligten und konkurrierender Person die richtige Rolle erlernen kann. Bei der Auswahl muss der Gewinn auf anderen Aufgaben erhalten bleiben. Bisherige Vorlagen dienen als Entwicklungsmaterial. Neue Berichte getrennt zurückhalten. Die aktive Population, Studio und der persönliche Weltbildkern bleiben unverändert.

### Vorherige Runde ab PT11DF

**27. Dezember 2026 · PT11DF bis DL2** · [Nachbau](COURSE11DF.md) · [Code 4bb0ce27](https://github.com/Griggelor/VibeWeights/commit/4bb0ce2754b694e0d36156776783174e9b1adda3) · [1.669 PT11-Tests und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52117876047) · [Elf Messberichte](evidence/pt11/matching11df/index.json)

**Ergebnis für das Netz.** [DG2](PT11DG_RESULTS.md) wählt zwei von acht Lektionen. Der eigene Leser erkennt anschließend 1.024 von 1.024 Ereignissen auf acht kontrollierten Satzformen, zuvor 640. Mit einer falschen ersten Auskunft allein entstehen 128 Fehler. Der optionale [DH3-Experte](PT11DH_RESULTS.md) verbindet diesen Leser mit früher gelernten Schlussklassen und widerrufbaren Auskünften. Pro Form 454 richtige Vorschläge und 570 Enthaltungen bei richtigen Quellen. Ohne Validator gelangte kein Vorschlag in den Faktenbestand. Das Ergebnis gilt für den geprüften Sprachumfang mit zwei vorgegebenen Namen und strukturierten Regeln.

**Entscheidung zur Assimilation.** Der [vierte native R2-Block](PT11DI_RESULTS.md) ist verfügbar. Er erreicht 50 richtige Textschlüsse von 192, der erste 52. Die [abgelöste Wortauswahl](PT11DJ_RESULTS.md) braucht 815.346 Byte und löst 800 von 1.024 isolierten Wortpaaren. Bei wechselnder Bedeutung trifft sie nur die Hälfte. Der eigene Kontextkopf löst die sechs geprüften Formen. Deshalb bleibt R2 ein optionaler Forschungsbaustein. Eine allgemeine Übernahme des Denkens ist offen. Die aktive Population, Studio und der persönliche Weltbildkern bleiben unverändert.

**Fortsetzung ohne Neuaufbau.** Die Rohgewichte sind nicht eingecheckt. Zuerst [Berichte offline prüfen](COURSE11DF.md) und [Grenzen der Einzelfehlerprüfung](PT11DJ_RESULTS.md) lesen. Für die Kombination mit eigenen Köpfen an [EventExpert](../src/vibeweights/event11dh.py) und [Neighbors](../src/vibeweights/neighbors11dk.py) ansetzen. Die Systeme wurden getrennt geprüft. Der zweite Kopf ist noch nicht im Ereignisexperten aktiviert. Für die bisherige Wortaufgabe keine neuen Testdaten aus DF oder DJ als unbekannt ausgeben.

**Damaliger Versuch [PT11DM](BACKLOG.md#nächste-arbeitspakete).** Neue Berichte mit unbekannten Satzformen und echter Mehrdeutigkeit vorab trennen. Den Spender nur dort als möglichen Zusatz messen, wo unser eigener Leser eine Lücke hat. Gegen gezielten eigenen Unterricht und Enthaltung vergleichen.

### Vorherige Runde ab PT11CY

**27. Dezember 2026 · PT11CY bis DE** · [Nachbau](COURSE11CY.md) · [Code fcdc061b](https://github.com/Griggelor/VibeWeights/commit/fcdc061b09dc47d1e0e992114f82ddaeeac0e121) · [Regression und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52112971034) · [Sieben Messberichte](evidence/pt11/context11cy/index.json)

**Architekturentscheidung für die Forschung.** Eigene Köpfe können sich auf Anforderung einen abgelösten Kontextblock teilen. [DB](PT11DB_RESULTS.md) halbiert bei zwei gleichzeitigen Aufträgen die Zahl der Blockaufrufe und erhält die Entscheidungen nach Neustart ohne Neuunterricht. [CY](PT11CY_RESULTS.md) führt drei aufeinanderfolgende R2-Blöcke einschließlich PLE auf den vorbereiteten Folgen in NumPy aus. Im [Texttest CZ](PT11CZ_RESULTS.md) lösen sie 49 von 192 Fällen mit 104 unbegründeten Ja/Nein-Aussagen. Ein fester Einbau in alle Rechenwege hat damit keine Grundlage. Die aktive Population, Studio und der persönliche Weltbildkern bleiben unverändert.

**Wichtigster Befund.** Bei vorgegebenen Ereignisfeldern liefern die R2-Wortvektoren einen messbaren Beitrag. [DC](PT11DC_RESULTS.md) ordnet 20 von 24 Verbgruppen richtig zu, [DD](PT11DD_RESULTS.md) auf einer getrennten Liste 13 von 16. Der Zeichenvergleich erreicht jeweils zwölf. Die Schlussklassen lernt unser eigener kleiner Kopf aus 128 Beispielen. Das belegt keine allgemeine Übernahme des Denkens. Beide Verdichtungen unter 32 MiB verlieren Entscheidungen. [DE](PT11DE_RESULTS.md) behält die ursprünglichen Parameter für kleingeschriebene Wörter in 55,26 MB mit bedarfsgesteuertem Zugriff. Alle bisherigen Entscheidungen einschließlich der sieben falschen Paarungen bleiben erhalten. [DA](PT11DA_RESULTS.md) verfehlt den Vergleich mit dem bisherigen Nachfrageverfahren.

**Damaliger Auftrag für PT11DF.** Die Annahme prüfen, dass jedes beobachtete Verb genau einer Regel entspricht. Themenfremde, fehlende und doppeldeutige Ereignisse müssen erkennbar sein. Erst danach die Bedeutung der Rollen aus freieren Texten lernen und Folgeschäden durch falsche Quellen testen. [Prüfkriterien und Reihenfolge](BACKLOG.md#nächste-arbeitspakete).

### Vorherige Runde ab PT11CN

**27. Dezember 2026 · PT11CN bis CX.** [Nachbau und Aufrufe](COURSE11CN.md) · [Code 4fe4b83d](https://github.com/Griggelor/VibeWeights/commit/4fe4b83d046b9b934fdd8f400a3420b13818c06f) · [1.495 PT11-Tests und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52105955701) · [Abgetrennter Neustart](https://github.com/Griggelor/VibeWeights/actions/runs/52105955747). Der Projektinitiator priorisiert direkte Assimilation ohne zusätzliche Modelllaufzeit. Die Umsetzung bleibt ein freiwilliger Laborpfad. Studio, aktive Population und persönlicher Weltbildkern bleiben unverändert.

**Entscheidung.** Mehrere eigene Köpfe dürfen bei Bedarf dieselben eingefrorenen Gewichte nutzen. Geeignete lineare Anteile in eigene Parameter überführen, ursprüngliche Revision für Rücknahme aufbewahren. Nichtlineare Teile zunächst als getrennt aktivierbare Experten behandeln. Vor dem regelmäßigen Einsatz den Nutzen auf unbekannten Eingaben, die Änderung anderer Leistungen und die zusätzlichen Kosten gemeinsam prüfen.

**Befund.** [CN](PT11CN_RESULTS.md) faltet 20 lineare Eingriffe in Kopfmatrizen. [CR](PT11CR_RESULTS.md) rechnet mit Originalexperten aus U17D und R2 sowie dem vollständigen R2-MLP 0. [CT bis CV](PT11CT_RESULTS.md) lösen vier Bedeutungsrichtungen in 2,68 MB ab. 25 von 32 neuen Wortentscheidungen gelangen, mit der vorher festgelegten Auswahl aus 81 Wegen nur 22. [CW](PT11CW_RESULTS.md) und [CX](PT11CX_RESULTS.md) korrigieren eigene Gewichte und zeigen Nebenwirkungen gemeinsam genutzter Token. Nach Schutz der bisherigen Scores bleiben 112 weitere Entscheidungen stabil. Das entspricht auf diesen Fällen einer einfachen Ausnahmetabelle. Die kleinen geschlossenen Aufgaben belegen weder allgemein übernommene Logik noch selbständiges Sprachverständnis.

**Historischer Auftrag nach CX, inzwischen untersucht.** Den ersten kontextabhängigen R2-Rechenschritt in VibeWeights nachvollziehen. Das Risiko liegt in der Bedeutung der Eingangszustände. Gleiche Vektorlänge reicht dafür nicht aus. Am veröffentlichten Stand zuerst Abhängigkeiten und Parameter des ersten Blocks einschließlich Normalisierung, Residualströmen, Attention und etwaiger PLE-Zugriffe ermitteln. Erst mit verifizierten Zuständen einen gemeinsamen Experten gegen Einbettung, ausgelassenen Block und gleich teuren lokalen Unterricht prüfen. [Prüfkriterien und Folgeaufgaben](BACKLOG.md).

### Vorherige Runde ab PT11CF

**27. Dezember 2026 · PT11CF bis CM.** [Einstieg und Nachbau](COURSE11CF.md) · [Code cae07d52](https://github.com/Griggelor/VibeWeights/commit/cae07d521975168b300e68c244d08319a427beba) · [1.399 Regressionstests und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52091886742). Aktive Population, Studio und Weltbildkern bleiben unverändert.

Der Projektinitiator möchte vorhandene Logik übernehmen, um nicht jeden Schluss erneut unterrichten zu müssen. [CG](PT11CG_RESULTS.md) isoliert zwei gelernte Operationen unseres Netzes. [CL und CM](PT11CL_RESULTS.md) bestimmen selbst, wie ein Empfänger den Kern anschließen kann. Alle 48 passenden Umkodierungen wurden mit vier bis sechs beobachteten Endwerten korrekt übernommen. Bei einer Prüfung aller 65.536 kleinen Übergangsfunktionen wurde jede andere abgewiesen. Die Vollsuche ist nur für diese kleine Schnittstelle praktikabel. Eine Tabelle erreicht dieselbe Qualität. Bei unbekannter Zuordnung sinkt die Zahl der nötigen Auskünfte gegenüber dem vollständigen Tabellenaufbau, der Rechenaufwand steigt.

[CF](PT11CF_RESULTS.md) korrigiert bekannte Einzelobjekte und erlaubt selektiven Widerruf. [CJ und CK](PT11CJ_RESULTS.md) verbinden eigene Fakten, den übernommenen Kern und gezielt gewählte Gegenproben. 27 unvollständige Diagnosen kosteten zusammen 349 richtige Antworten. Zwei verschiedene Paarungen korrigierten alle 27 Fälle. Eine gemeinsam falsche Quelle kann den Empfänger weiterhin täuschen.

**Cale bleibt ein Forschungskandidat.** [CH und CI](PT11CH_RESULTS.md) übertragen aus einer archivierten Antwort des kleinen Modells nur eine manuell zugeordnete Schlussrichtung. Ein direkter Vergleich erreicht dasselbe. Kein Nachweis einer allgemeinen Denkfähigkeit, eines wissensfreien Kerns oder einer Übernahme von Qwen-Gewichten. Der [lokale Adapter für R2](CALE11CI.md) wurde mit einem Testmodell geprüft. Ein Lauf mit den echten 5,9B-Gewichten ist offen.

**Frühere Planung nach CM, als optionaler Vergleich erhalten.** Die lokale R2-Aufzeichnung gegen einfache Belehrung, unveränderten Empfänger und absichtlich falsche Spuren vergleichen. Abbrüche, Unsicherheit und Fehlbehauptungen getrennt zählen. Danach auf unabhängigen Formulierungen und Aufgaben aus mehreren Themen prüfen, ob die übernommene Regel ohne Spender wirkt. Keine automatische Übernahme aus den 16 eng verwandten Fragen. Weitere rein synthetische Vergrößerung hat derzeit geringere Priorität.

**Forschungsstand PT11BX bis PT11CE.** [Code a319c95c](https://github.com/Griggelor/VibeWeights/commit/a319c95c279431676dd2a811e4f805196ca1b7c1) · [1.334 Tests und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52023642219) · [Alle acht Versuche](COURSE11BX.md) · [Prüfprotokoll](evidence/pt11/receipt11bx/verification.json) · [Cale und Übertragbarkeit](CALE_TRANSFER.md). Studio und die aktive Population bleiben unverändert.

Der Hinweis des Projektinitiators auf Cale führte zur getrennten Prüfung von Zugriff, Ausgabe und Änderung. [Die Prüfung der Originalmessungen](CALE_CORE_AUDIT.md) belegt keinen wissensfreien Denkkern. [BZ und CA](PT11BZ_RESULTS.md) zeigen, wie trotz schlechtem Abruf ein starkes internes Signal bestehen kann. In [CC bis CE](PT11CC_RESULTS.md) erreichte die Neuzuordnung ganzer Klassen mit zwölf Ankerpaaren und 60 weiteren Beobachtungen 98,90 % über die vier letzten Bedingungen. Einzelne frühere Treffer gingen verloren. [CB](PT11CB_RESULTS.md) löst neue Folgen mit einer vorgegebenen Wiederaufrufschleife. Eine Tabelle erreicht dieselbe Qualität. Die Befunde gelten für kleine synthetische Netze. Es wurde kein Qwen-Modell ausgeführt.

Im Hörversuch verbindet [BX](PT11BX_RESULTS.md) Übernahme, Zuständigkeitsprüfung und Rücknahme. Die gemeinsame Berechnung ist auf der geprüften CPU etwa fünfmal so schnell wie BW. Alle elf angenommenen Änderungen konnten nach weiterem Lernen zurückgenommen werden. In [BY](PT11BY_RESULTS.md) bewahrt eine dichte 513-Byte-Änderung auf vier Bit vor der lokalen Prüfung 212 von 215 zusätzlichen Zieltreffern. Ein vorheriger passender Zustand samt identischem Filter ist Voraussetzung.

### Vorherige Runde ab BP

**26. Dezember 2026 · Forschungsstand PT11BP bis PT11BW.** [Code 90e30297](https://github.com/Griggelor/VibeWeights/commit/90e30297c5f05f26edfb33ddd70dc3609c9b238e) · [GitHub-Prüfung](https://github.com/Griggelor/VibeWeights/actions/runs/52020319255) · [Nachbau](COURSE11BP.md) · [Prüfprotokoll](evidence/pt11/upgrade11bp/verification.json). Studio und die aktive Population bleiben unverändert. Alle neuen Messungen sind Laborversuche mit bereits bekannten Daten.

Arbeitszweig [research/pt11bo-inquiry](https://github.com/Griggelor/VibeWeights/tree/research/pt11bo-inquiry). Mit dem neuesten Branchstand einschließlich der Dokumentation fortfahren. Der letzte Code vor dieser Reihe war [PT11BO](COURSE11BO.md).

| Stufe | Was im Labor funktioniert | Was offen bleibt |
|---|---|---|
| 1 · Gleiche Basis | [BP](PT11BP_RESULTS.md) übernahm 23 Upgrades. Bei allen 23 stellte die selektive Rücknahme nach B den richtigen Kontrollstand wieder her. [BW](PT11BW_RESULTS.md) bindet zusätzliche Entscheidungen an die jeweilige Revision und gibt bei Veto einem anderen geeigneten Kopf eine Chance. | BP verfehlt in einer Reihe das Nutzenziel. BW verwendet erzwungene Wechsel auf Kopien. [Weniger Reservetöne](RESERVE11BP_RESULTS.md) reichen nicht aus. |
| 2 · Abweichende Nachfolger | [BQ](PT11BQ_RESULTS.md) ordnet innere Einheiten nach Weiterlernen zu. [BT](PT11BT_RESULTS.md) und [BU](PT11BU_RESULTS.md) verfehlen die Balance aus Schutz und Zielwirkung. [BV](PT11BV_RESULTS.md) erfüllt mit einem getrennten Kalibrierblock alle acht Schutzvergleiche. | Ein gleich ausgestattetes lokales Modell bleibt beim Ziel vorn. Zusätzliche Aufnahmen und Kosten müssen in allen Armen berücksichtigt werden. |
| 3 · Andere Architekturen | [BR](PT11BR_RESULTS.md) erreicht ohne Spender auf 100 Ankern 3.415 von 3.600 Zieltreffern. | Einfacher Unterricht mit zehn Rohausgaben erzielt 3.416 bei weniger Speicher. Keine freie Generierung oder Aufnahme in einen gemeinsamen Sprachmodellkern. |
| 4 · Evolutionärer Austausch | [BS](PT11BS_RESULTS.md) wählt über drei Generationen nützliche Partner. Die Gruppe übertrifft Einzelköpfe bei der gemeinsamen Wertung zweier Eingaben. | Der Vorteil des mitgebrachten Lernsignals verschwindet bei getrennten Lernblöcken. [Sprachunterricht](USAGE11BP_RESULTS.md) reagiert auf Nachfrage, verursacht aber zusätzliche Fehlerkosten. |

[Einordnung aktueller Arbeiten](TRANSFER_RESEARCH_11BP.md) · [Entwicklungsjournal](DEVELOPMENT_LOG.md) · [Backlog](BACKLOG.md)

### Ursprünglicher Auftrag an PT11BP · Eine vorhandene Fähigkeit ersetzen

**Erste Frage.** Kann ein Empfänger einen besseren Spezialisten übernehmen, wenn die alte Version bereits nützlich ist und nach ihrer Aufnahme weitere Fähigkeiten hinzugekommen sind?

- Den [Geschwisterversuch](../scripts/siblings11bo.py) und die [Empfängerprüfung](../scripts/protect11bo.py) reproduzieren. Vor dem neuen Lauf Prüfmaterial, Hilfebudget, Verlustgrenzen, Abbruchbedingungen und Kostenmaß festlegen. Bekannte Aufnahmen dienen als Entwicklungsvergleich. Eine Bestätigung braucht neue Personen und unabhängige Beobachtungen.
- Auf derselben Basis einen alten Kopf, eine gezielt weitergebildete Version und eine absichtlich schlechtere Variante erzeugen. Einen weiteren unabhängigen Kopf vor dem Update und einen zweiten danach lernen. Die Gruppenzugehörigkeit und Zuständigkeit jeder Revision protokollieren.
- Unveränderten Empfänger, paralleles Hinzufügen, gezielten Ersatz und lokales Nachlernen unter vergleichbaren Bedingungen messen. Auch eine kleinere zufällige Reserve und eine gezielt ausgewählte Reserve mit gleichem Speicher gegen die volle Reserve stellen. Frühere Fälle ohne eigenen Kopf mitprüfen.
- Veraltete Revision, doppelte Lieferung, fremde Basis, defekte Kapsel und Abbruch beim Wechsel injizieren. Nach Neustart gezielt zurücknehmen und mit einem Kontrollverlauf ohne Upgrade vergleichen. Die übrigen eigenen Köpfe, persönliche Daten und den geschützten Kern unabhängig prüfen.
- Als zweiten Nachweis die gleiche Frage im Sprachpfad mit wechselnden, teilweise wiederkehrenden Aufgaben stellen. Tatsächliche spätere Nutzung gegenüber dem lokalen Filter und einer einfachen Häufigkeitsregel messen. Die 48 identischen Nutzungen aus PT11BO sind eine Modellrechnung.

Ein erfolgreicher Dateiaustausch reicht für die Abnahme nicht. Für die spätere Skalierung braucht es nachgewiesenen Zusatznutzen bei begrenzten Nebenverlusten, einen reversiblen Wechsel und einen bezifferten Gesamtaufwand. Ergebnisse und Gegenbeispiele im [Entwicklungsjournal](DEVELOPMENT_LOG.md) fortschreiben.
