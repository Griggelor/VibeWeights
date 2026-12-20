# Was schützt vor Vergessen? Auswertung von mini-AGI

20. Dezember 2026 · [Roadmap](ACTIVE_ROADMAP.md) · [Schulversuch](EDUCATION_AND_WORLD_MODEL.md) · [Relay und Assimilation](RELAY_ASSIMILATION_QUOKKA.md)

**Entscheidung für VibeWeights.** In PT07 Unterrichtsreihenfolge und Lernraten getrennt prüfen. Den Faktor 0,1 als Versuchswert aufnehmen. Die bestehende Korrektur der Partnerwahl bleibt unverändert. In PT08 eine faire Erprobung neuer Experten und eine reversible Entlastung des aktiven Bestands prüfen. In PT09 untersuchen, ob der geschützte Rechenweg tatsächlich ein tragendes Weltmodell unterstützt.

[Primärquelle](https://github.com/volotat/mini-AGI) · [Festgeschriebener Stand cb75a173](https://github.com/volotat/mini-AGI/blob/cb75a173c9965968333415e18dda99fc1f69cd2a/README.md#how-continual-learning-works) · [Messprogramm](https://github.com/volotat/mini-AGI/blob/cb75a173c9965968333415e18dda99fc1f69cd2a/replication/forgetting_probe.py) · [Auswerter](https://github.com/volotat/mini-AGI/blob/cb75a173c9965968333415e18dda99fc1f69cd2a/replication/cl_summary.py) · [Referenzgewichte](https://huggingface.co/Volotat/mini-AGI-cl-replication-weights/tree/main/weights)

Die Zahlen unten sind eigene Nachrechnungen veröffentlichter Messreihen. Wir haben die fremden Gewichte weder geladen noch neu trainiert. Die vier Reihen stimmen mit der [früheren Veröffentlichung](https://github.com/volotat/mini-AGI/blob/e8a806221253c977ee4dbafb5badc1bcd0537225/replication/forgetting_probe.py) bei allen numerischen Werten überein. In den JSON-Dateien änderte sich nur die Angabe des Gewichtspfads. Die README weist auf eine zwischenzeitlich geänderte Auswahl der jeweils geladenen Experten hin. Ein erneuter Lauf mit dem heutigen Code wäre ein eigener Versuch.

## Was tatsächlich gemessen wurde

Alle Varianten starten bei Schritt 223506 mit 174 Experten. Es folgen jeweils 512 AdamW-Schritte zu 2048 Zeichen im bytebasierten Modell. Die nominelle Expertenrate beträgt 0,000208. Für jeden der neun Prüfbereiche werden 16 Abschnitte ausgewertet. Das neue Gebiet PG19 enthält historische englischsprachige Literatur. Bewertet wird die Änderung des mittleren Vorhersageverlusts in Nats gegenüber der jeweiligen Ausgangsmessung. Niedriger ist besser. Die Ausgangswerte der vier Dateien unterscheiden sich leicht. Pro Variante liegt eine veröffentlichte Verlaufskurve vor.

| Variante und Daten | Schritte mit PG19 | Änderung der acht alten Bereiche im Mittel | Änderung PG19 | Alte Bereiche verschlechtert | Größter alter Anstieg |
|---|---:|---:|---:|---:|---:|
| [Feste Auswahl, beide Raten gleich](https://github.com/volotat/mini-AGI/blob/cb75a173c9965968333415e18dda99fc1f69cd2a/replication/results/static.json) | 512 | +1,266282 | −0,290853 | 8/8 | +2,536734 |
| [Wechselnde Auswahl, beide gleich](https://github.com/volotat/mini-AGI/blob/cb75a173c9965968333415e18dda99fc1f69cd2a/replication/results/none.json) | 512 | +1,262787 | −0,310556 | 8/8 | +2,750323 |
| [Wechselnde Auswahl, gemeinsamer Teil mit 0,1](https://github.com/volotat/mini-AGI/blob/cb75a173c9965968333415e18dda99fc1f69cd2a/replication/results/trunk01.json) | 512 | +0,129735 | −0,421553 | 8/8 | +0,233539 |
| [Fachwechsel, gemeinsamer Teil mit 0,1](https://github.com/volotat/mini-AGI/blob/cb75a173c9965968333415e18dda99fc1f69cd2a/replication/results/control.json) | 64 | −0,006497 | −0,312383 | 3/8 | +0,004166 |

### Was der Faktor zehn trägt

- **Vergessen.** Bei gleicher PG19-Menge sinkt der mittlere Anstieg auf rund ein Zehntel. Das Verhältnis der ungerundeten Werte beträgt 9,7336. In der langsameren Variante sind trotzdem alle acht alten Werte schlechter. Chat verliert rund 0,234 Nats, Schach nur 0,009. Ein Mittelwert allein schützt keinen seltenen Spezialisten.
- **Erwerb.** Der Verlust auf PG19 sinkt am Ende um rund 35,7 % stärker. Bereits nach 64 Schritten fällt er beim langsamen gemeinsamen Teil um 0,3231, bei gleichen Raten um 0,2717. Das spricht in diesem Lauf für effizienteres Lernen je gezeigter Datenmenge. Es fehlen eine vergleichbare Laufzeitmessung, ein vorab gesetztes Kompetenzziel und mehrere unabhängige Wiederholungen.
- **Erhalt.** Die angegebenen 97,30 % setzen den verbleibenden Abstand zur Gleichverteilung über 265 Symbole zum anfänglichen Abstand ins Verhältnis. Daraus folgt keine entsprechende Quote korrekt erinnerter Fakten. Auch 100,13 % beim Fachwechsel sind ein relatives Verlustmaß.
- **Expertentausch.** Das Festhalten der Anfangsauswahl ändert den alten Mittelwert bei gleicher Lernrate um rund 0,0035 Nats. Die ausgewählten Gewichte lernen weiter. Das [Messprogramm](https://github.com/volotat/mini-AGI/blob/cb75a173c9965968333415e18dda99fc1f69cd2a/replication/forgetting_probe.py#L183-L205) unterbindet Wachstum. Jede gespeicherte Messung zeigt 174 Experten. Die Reihen liefern keinen Wirksamkeitsnachweis für Geburt, Mutation oder Aussortieren.

### Warum das Wechseln der Fächer eine eigene Untersuchung verdient

Im vierten Arm stehen acht Unterrichtsströme neun Auswertungsbereichen gegenüber. Auf 16 PG19-Schritte folgen sieben Blöcke mit altem Stoff. Es ergeben sich vier Durchgänge, also 64 PG19-Schritte und 448 Schritte in den bisherigen Fächern. Die neue Domäne erhält 131072 statt 1048576 Zeichen. Der separate Prüfbereich `chat_hermes` hat keinen gleichnamigen Unterrichtsstrom. Laut [Auswerter](https://github.com/volotat/mini-AGI/blob/cb75a173c9965968333415e18dda99fc1f69cd2a/replication/cl_summary.py#L65-L82) teilt er Materialherkunft mit dem Chatstrom. Eine unabhängig ausgesparte Fachdomäne ist damit nicht belegt.

Bei gleicher Gesamtzahl an Schritten ist der Befund praktisch interessant. Bei gleicher Menge **neuen** Stoffs sinkt der Verlust schon in den ersten 64 reinen PG19-Schritten um 0,3231, gegenüber 0,3124 nach der gesamten Mischfolge. Um die Reihenfolge zu beurteilen, fehlt insbesondere ein Vergleich mit denselben 64 neuen und 448 alten Schritten in Blöcken. Die geringe mittlere Verschlechterung könnte aus weniger neuem Stoff, Wiederholung, Reihenfolge oder ihrem Zusammenspiel entstehen.

In einer [korrigierten externen Nachprüfung](https://github.com/volotat/mini-AGI/discussions/22) mit kleinerem Modell und Schach änderte bereits die Anzahl der Optimiererschritte pro Zeichen das Ergebnis erheblich. Dort schützte ein gleichmäßiges Absenken aller Raten ähnlich gut. Über vier Millionen Zeichen wuchs der Verlust wieder. Das ist eine Gegenprobe zu möglichen Erklärungen, keine Wiederholung der hier ausgewerteten PG19-Reihe.

## Was im Modell steckt

[Architektur und Speicher](https://github.com/volotat/mini-AGI/blob/cb75a173c9965968333415e18dda99fc1f69cd2a/README.md#how-the-architecture-works) · [Konfiguration](https://github.com/volotat/mini-AGI/blob/cb75a173c9965968333415e18dda99fc1f69cd2a/config.yaml) · [Wachstum](https://github.com/volotat/mini-AGI/blob/cb75a173c9965968333415e18dda99fc1f69cd2a/minagi/pool.py#L799-L977) · [Rekombination und Entfernung](https://github.com/volotat/mini-AGI/blob/cb75a173c9965968333415e18dda99fc1f69cd2a/minagi/paged.py#L1136-L1349) · [Fächerwahl](https://github.com/volotat/mini-AGI/blob/cb75a173c9965968333415e18dda99fc1f69cd2a/minagi/lanes.py)

mini-AGI verarbeitet Bytes mit zwei vorbereitenden Blöcken und einem bis zu 24-mal verwendeten Block. Pro Anwendung werden acht Teilnetze aus einem begrenzten Arbeitssatz gewählt. Sie sind eng gekoppelte Rechenkomponenten desselben Modells. VibeWeights lässt eigenständige Experten lokal entscheiden, ob sie gemeinsam arbeiten. Wir übernehmen keinen zentralen Auswähler für die Population.

Eine wichtige Abweichung zur vereinfachten Beschreibung betrifft die Köpfe. Die [Aufteilung im veröffentlichten Versuchscode](https://github.com/volotat/mini-AGI/blob/e8a806221253c977ee4dbafb5badc1bcd0537225/train.py#L1771-L1795) und die [heutige Funktion](https://github.com/volotat/mini-AGI/blob/cb75a173c9965968333415e18dda99fc1f69cd2a/minagi/pool.py#L750-L781) ordnen die Zeilen der Auswahlmatrix, die Gewichtung der Experten und die Tiefeneinbettung der schnell lernenden Gruppe zu. Der gemeinsam verwendete Rest lernt langsamer. Die [aktuelle Trainingskonfiguration](https://github.com/volotat/mini-AGI/blob/cb75a173c9965968333415e18dda99fc1f69cd2a/config.yaml#L152-L182) kombiniert Muon und AdamW. Die vier Messreihen verwendeten AdamW. Die Konfiguration des späteren großen Laufs und der frühere Vergleich sind auseinanderzuhalten.

Bei einer Geburt kombiniert die aktuelle Implementierung zusammengehörige Gewichtsteile aus kompatiblen Eltern. Bei einer SwiGLU-Einheit bleiben die beiden Zeilen der Eingangsprojektionen und die passende Spalte der Ausgangsmatrix zusammen. Die Auswahlzeile beginnt als nach übernommenen Einheiten gewichtete Mischung der Eltern. Ein kleiner anfänglicher Einfluss und eine vorübergehend erhöhte Chance auf Auswahl sollen Erprobung ohne starke Störung ermöglichen. Wachstum hängt unter anderem von Ressourcen, Auslastung und dem Erfolg junger Jahrgänge ab. Die [Voreinstellungen](https://github.com/volotat/mini-AGI/blob/cb75a173c9965968333415e18dda99fc1f69cd2a/config.yaml#L216-L252) sehen eine Schutzfrist und ein langes Fenster ohne Zulassung in den Arbeitssatz vor. Danach kann Material dauerhaft entfernt werden. Diese Zulassung misst Gelegenheit zur Nutzung, keine kausale Leistung.

## Was das für VibeWeights ändert

### PT06T und PT07 · Kopfentwicklung und parametrisches Lernen

**Konkrete Gegenrechnung.** [PT06R](PT06R_RESULTS.md) nutzt für eine Einladung mit aktivem Einheitsmerkmal den [lokalen Lernschritt](../src/vibeweights/social_learning.py) `w ← w + η (Ziel − w)`. Der [Wechsel](../src/vibeweights/relearn06r.py) setzt in zwei Beobachtungen für den bisherigen Partner das Ziel −1 und für den Ersatz +1. Die ursprünglichen Werte sind 0,36 und 0. Die Einladung braucht mehr als 0,2.

| Lernrate | Bisheriger Partner nach zwei Schritten | Ersatz nach zwei Schritten | Folge |
|---|---:|---:|---|
| 0,2 wie bisher | −0,129600 | 0,360000 | Wechsel möglich |
| 0,02 bei pauschaler Drosselung | 0,306144 | 0,039600 | Alte Einladung bliebe aktiv, Übergabeprüfung würde scheitern |

Das ist eine Nachrechnung des vorhandenen Online-Verfahrens. Die Replay-Verfahren haben eigene Regeln. In PT06T bleiben die Bestätigungs-, Schwellen- und Widerrufsbedingungen aus [PT06S](PT06S_RESULTS.md) erhalten. Für Eigenaktivierung, Einladung, [Empfang](PT06M_SOCIAL.md) und Fortsetzung getrennt die tatsächlich geänderten Koordinaten, Auslöser, Fehlaktivierungen und verlorenen Beiträge protokollieren. Jeweils nur einen Kopftyp verändern. Einen Fehler des Faktenpartners nicht ungeprüft dem Leser zurechnen.

**Parametrischer Vergleich.** Nur an getrennten Kopien mit mindestens zwei tatsächlich lernenden Parametergruppen durchführen. Ein eingefrorenes Profil und ein einziger trainierbarer Kopf ergeben keinen Test zweier Lernraten. [PT03](PT03_RESULTS.md) scheiterte bereits am Erwerb. [Der kleine parametrische Versuch](BILINEAR_01.md) zeigt zudem eine Kapazitätsgrenze und fehlenden Vorteil bei einfachen Fällen. Deshalb zuerst Darstellbarkeit und Erwerb prüfen. Ein lernunfähiges Modell kann scheinbar alles behalten.

| Vergleich | Gemeinsame Parameter | Neue lokale Parameter | Frage |
|---|---:|---:|---|
| Referenz | 1 | 1 | Was passiert ohne Aufteilung? |
| Global langsamer | 0,1 | 0,1 | Genügt weniger Bewegung insgesamt? |
| Getrennt | 0,1 | 1 | Hilft die selektive Veränderlichkeit bei gleichem Erwerb? |
| Eingefrorener gemeinsamer Teil | 0 | 1 | Reicht die lokale Kapazität allein? |

Alle Zahlen sind Faktoren derselben vorab gewählten Grundrate. Operator, Optimiererzustand, Schrittzahl, Beispiele pro Schritt, Begrenzung der Gradienten, Präzision und Reihenfolge identisch halten. Tatsächliche Gewichtsänderungen je Gruppe, Rundungsverluste und Ausführungszeit messen. Bei einem Unterschied zusätzlich einen Vergleich mit ähnlich großer Gesamtänderung einplanen. Zwischenstände für gleichermaßen guten Erwerb auf Entwicklungsdaten festlegen. Abschlussfragen bleiben bis zum Ende verborgen.

### PT07 bis PT14 · Schulunterricht

Zuerst identische Stoffmengen und Prüfbedingungen verwenden. Aus einem gemeinsamen Stand bekannte Lektionen und neue Themen in langen Blöcken, in wechselnden kurzen Blöcken und zufällig gemischt anbieten. Reihenfolge der Fächer über die Durchläufe ausgleichen. Ein getrennter Versuch variiert die Menge wiederholten Stoffs. Mindestens eine alte Fähigkeit bleibt aus dem Unterricht vollständig ausgespart. Für bekannte Themen die Zeit seit der letzten Übung angleichen oder getrennt berichten. Vergleich nach Neustart und nach längerem Unterricht wiederholen.

Erst danach die vier Ratenvarianten mit Block- und Wechselunterricht kreuzen. Verwandte Fächer wie Brüche und Maßstab mit weniger überlappenden Themen vergleichen. PT10 darf später anhand von Lernfortschritt und Rückfällen die nächste Übung wählen. Anpassung nur anhand eigener Entwicklungsfälle. Für seltene Fächer ein Mindestangebot sichern. Die Prüfung umfasst freie Antworten, unbekannte Kombinationen, veränderte Ursachen, Nichtwissen, Negation, Korrektur und Widerruf. Gewinne, Verluste und schlechtestes Fach einzeln ausweisen.

### PT08 bis PT10 · Mutanten, Kernwissen und Selbstunterricht

- **Faire Geburt.** [Frühere Varianten](LINEAGE_VARIANTS.md) erhielten trotz vieler Einsätze nur wenige nachgewiesene Beiträge. Neutrale Nachkommen, Kopie, Mutation und Rekombination kompatibler Einheiten unter gleichem Einsatzbudget vergleichen. Eltern erhalten. Beim Auslagern Herkunft und eigenen Optimiererzustand sichern. Wiederbelegte Speicherplätze dürfen keine fremden Lernzustände vererben. Neue Varianten mit neutralem oder getrennt geprüftem geerbtem Kopf testen. Keine Übernahme von Vertrauensurteilen der Eltern.
- **Vergleich nach der Probezeit.** In der isolierten Übung Gelegenheit zur Beteiligung erhöhen. Unterstützte Versuche und freiwillige Aktivierung getrennt zählen. Den Bonus vor dem Abschlusstest entfernen. Erst dann durch Entzug und Wiederherstellung zeigen, ob die Gruppe davon profitiert. Anzahl der Gelegenheiten, tatsächliche Nutzung, einzigartiger Beitrag und Kosten auseinanderhalten.
- **Bestand begrenzen.** Selten genutzte Experten aus dem aktiven Speicher nehmen und auf SSD wiederherstellbar archivieren. Vor Rückzug Abhängigkeiten, seltene Prüfaufgaben, ersetzbare Leistung und erneutes Laden mit eigenem Zustand prüfen. Unterbeobachtete Varianten als ungeklärt markieren. Bei Kopierfehlern oder Verlust einer geschützten Fähigkeit keine Ersetzung. Der [Vertrag zur offenen Geburt](OPEN_EVOLUTIONARY_BIRTH_AND_SOCIAL_MATURATION.md) bleibt maßgeblich.
- **Weltbildkern.** Breite Nutzung ist ein möglicher Hinweis auf Interferenz. Einen tragenden Wissenszusammenhang erst durch vorhergesagte Ausfälle und Wiederherstellung nachweisen. Evidenz über Wahrheit und Schutz vor ungewolltem Überschreiben getrennt halten. [Denselben Versuch](EDUCATION_AND_WORLD_MODEL.md) mit gleicher und geteilter Rate ausführen. Nur so wird sichtbar, wie viel Stabilität die Architektur vorgibt. Eine widerlegte Regel muss bei jeder Rate sofort aus gesicherten Antworten verschwinden.
- **Selbstunterricht.** [Eigene Aufgaben](DREAMING_AND_SELF_TEACHING.md) gegen einfache Wiederholung und Wechselunterricht bei identischem Budget testen. Erfundene Welten bleiben getrennt. Nur unabhängig geprüfte Resultate dürfen die spätere Auswahl beeinflussen.

**Entscheidung vor der Übernahme.** Vor dem Lauf Wiederholungszahl, Toleranzen für Erwerb und Erhalt, Zeitpunkte und Obergrenzen festschreiben. Pro unabhängiger Aufgabe und Start gepaarte Unterschiede mit Unsicherheit berichten. Ein Vorteil braucht vergleichbaren Neuerwerb, besseren Erhalt gegenüber den einfachen Kontrollen und intakte Korrekturen. Bei Gleichstand die einfachere Variante bevorzugen. Keine neue Modellmessung in dieser Dokumentationsrunde.

<details>
<summary>Nachrechnung mit Python aus dem Stammverzeichnis des angegebenen mini-AGI-Stands</summary>

Das Skript liest nur die vier JSON-Dateien. Die letzten beiden Zeilen prüfen die VibeWeights-Einladungsregel und die Größe einer quadratischen affinen Brücke mit Bias im FP32-Format.

```python
from pathlib import Path
from statistics import mean
import json
import math

def audit(load):
    summary = {}
    for key in ("static", "none", "trunk01", "control"):
        d = load(key)
        base = d["baseline"]
        last = d["rows"][-1]
        old = [x for x in d["domains"] if x != "pg19"]
        assert len(old) == 8 and d["step"] == 223506
        assert d["chunk"] == 2048 and d["eval_chunks"] == 16
        assert d["optim"] == "adamw" and d["lr"] == 0.000208
        assert d["trunk_lr_mult"] == (0.1 if key in ("control", "trunk01") else 1)
        assert [x["steps"] for x in d["rows"]] == [0, 64, 128, 256, 384, 512]
        assert all(x["experts_total"] == 174 for x in d["rows"])
        assert last["chars"] == 1048576 and d["visit"] == 16
        assert all(d["rows"][0][x] == base[x] for x in d["domains"])
        lanes = d["lanes"]
        assert len(lanes) == (8 if key == "control" else 1)
        pg_steps = sum(lanes[(i // d["visit"]) % len(lanes)] == "pg19"
                       for i in range(last["steps"]))
        change = [last[x] - base[x] for x in old]
        new = last["pg19"] - base["pg19"]
        kept = mean((math.log(265)-last[x])/(math.log(265)-base[x]) for x in old)
        summary[key] = (mean(change), new)
        print(key, pg_steps, f"{mean(change):+.6f}", f"{new:+.6f}",
              sum(x > 0 for x in change), f"{max(change):+.6f}", f"{kept:.2%}")
    a, b = summary["none"], summary["trunk01"]
    print("Faktoren", round(a[0]/b[0], 4), round(b[1]/a[1], 4))
    print("Einladungen", [(lr, round(-1 + 1.36*(1-lr)**2, 6),
                            round(1 - (1-lr)**2, 6)) for lr in (0.2, 0.02)])
    print("Relay", [(n, n*(n+1), n*(n+1)*4) for n in (5120, 1024)])

root = Path("replication/results")
audit(lambda key: json.loads((root / (key + ".json")).read_bytes()))
```

</details>
