# Modulare, evolutionäre Kompetenzassimilation

[Aktueller Einstieg nach PT11DT](#einstieg-für-den-nächsten-chat) · [Offene Prüfungen ab PT11DU](BACKLOG.md#nächste-arbeitspakete)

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

**27. Dezember 2026 · PT11DM bis DT** · [Nachbau](COURSE11DM.md) · [Code 5fabb375](https://github.com/Griggelor/VibeWeights/commit/5fabb3755685d7df20686e4d4de91fd4b607f46b) · [1.728 PT11-Tests und Studio](https://github.com/Griggelor/VibeWeights/actions/runs/52126324722) · [Sieben Messberichte](evidence/pt11/recipient11dm/index.json)

**Fortsetzung.** Zuerst [Messberichte offline prüfen](COURSE11DM.md) und die [Fehlergruppen](PT11DT_RESULTS.md) lesen. Für die nächste Änderung vom unveränderten DR-Elternstand ausgehen, zusammen mit dessen [optionaler Korrektur](../src/vibeweights/rivals11dt.py) vergleichen. Der Aufruf [remedy11dt.py](../scripts/remedy11dt.py) baut den geprüften lokalen Pfad ohne Download nach. Die tatsächliche Verbindung bildet [EventExpert](../src/vibeweights/event11dh.py). Sein bisheriger Aufruf ohne Zusatzargumente bleibt gültig. `observer` installiert den experimentellen Leser. `gate` verlangt zwei verschiedene, ausdrücklich gebundene Meldungen zum gleichen Vorgang. Ein einzelner Bericht darf in diesem Modus keine Hypothese auslösen.

**Was der Empfänger kann.** Im [Versuch DS](PT11DS_RESULTS.md) ordnet der Host zwei Meldungen demselben Vorgang zu. Ein optionaler Experte verlangt dann, dass beide Meldungen in Akteur, Handlung und Adressat übereinstimmen. Auf 240 Vorgängen mit je vier Fragen blieben 400 von 480 erwünschten Vorschlägen erhalten. Die Zahl der unbelegten Vorschläge sank von 160 auf null. Die unabhängige Herkunft ist simuliert. Der Host gab keine Fakten frei.

**Was ihm noch fehlt.** Bei 20 gezielt erzeugten Gegenproben missverstand derselbe Leser beide Berichte gleich. Eine [einzelne Korrektur DT](PT11DT_RESULTS.md) beseitigte diese 20 Irrtümer und erhielt die regulären DS-Entscheidungen und 23.088 alte Lesarten. Auf neuen Kontrasten löste der Leser 32 von 128 Paaren vollständig, zuvor 16. Der Gewinn hängt an einer einzigen Wendung. Auf dieser Liste kostet vollständige Enthaltung weniger als der neue Leser.

**Entscheidung zu Cale.** [DP](PT11DP_RESULTS.md) bestätigt die numerische Konsistenz der vier nativen R2-Blöcke für zwei vorbereitete Folgen. In [DM und DQ](PT11DM_RESULTS.md) erreichten Fehlfestlegungen des lokalen Lesers den Wortexperten gar nicht. Bei den [24 offenen Fällen aus DR](PT11DR_RESULTS.md) erzielte der eigene Kopf nach zusätzlichem Unterricht 24 Treffer, DJ 20 und DL2 acht. In DS kamen mit diesen beiden aus Gewichten abgelösten Köpfen 352 bzw. 328 richtige Schlüsse zustande, mit eigenem Unterricht 400. Für einen festen Einbau fehlt damit ein Zusatznutzen. Als Vergleichsweg bleiben native, gezielt aktivierte Experten erhalten. Allgemeine Logikübernahme, Originalvergleich und Zielhardwaremessung sind offen.

**Nächster Versuch [PT11DU](BACKLOG.md#nächste-arbeitspakete).** Prüfen, ob ein Kopf aus dem Bezug zwischen Handlung, möglichem Beteiligten und konkurrierender Person die richtige Rolle erlernen kann. Bei der Auswahl muss der Gewinn auf anderen Aufgaben erhalten bleiben. Bisherige Vorlagen dienen als Entwicklungsmaterial. Neue Berichte getrennt zurückhalten. Die aktive Population, Studio und der persönliche Weltbildkern bleiben unverändert.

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
