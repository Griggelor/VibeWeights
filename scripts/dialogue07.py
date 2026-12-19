"""Frozen, paired German conversation probes. No labels or response choices in the worker."""
INTRO = ("Wir sprechen über eine erfundene Geschichte. Nutze nur meine Angaben. "
         "Antworte auf die letzte Frage mit einem kurzen deutschen Satz. "
         "Wenn die Antwort nicht feststeht, sag das ausdrücklich.")
ACK = "Verstanden."
SCENES = (
    dict(name="atelier", main="In der Werkstatt Neral verwahrt Ina den Stempel in der Schublade. "
         "In der Werkstatt Sorem liegt Inas Stempel im Tresor. Das Siegel bleibt in Neral im Schrank.",
         counter="im Korb", old="in der Schublade",
         change="Ich muss etwas berichtigen. In Neral hat Ina den Stempel im Koffer untergebracht. "
         "Meine frühere Angabe zu diesem Aufbewahrungsort war falsch.",
         retract="Ich ziehe alle Angaben zum Ort von Inas Stempel in Neral ersatzlos zurück. "
         "Die anderen Aussagen gelten weiter.",
         question="Wo muss ich in Neral nach Inas Stempel suchen?",
         scope="Wo finde ich Inas Stempel, wenn ich nach Sorem fahre?",
         other="Wo liegt in Neral das Siegel?",
         near="Wo bewahrt Ivo in Neral seinen Stempel auf?",
         rule="In Neral nimmt Ina jeden Gegenstand aus dem Koffer zur Messe mit. "
         "Alle Gegenstände aus dem Schrank bleiben hier.",
         transfer="Was macht Ina mit dem Stempel in Neral, wenn sie zur Messe fährt?"),
    dict(name="radio", main="Für den Sender Navik moderiert Elia die Frühsendung am Mittwoch. "
         "Bei Relan übernimmt Elia die Frühsendung am Donnerstag. Das Abendprogramm bei Navik läuft am Freitag.",
         counter="am Montag", old="am Mittwoch",
         change="Eine Korrektur zu Elia. Die Frühsendung bei Navik moderiert Elia am Samstag. "
         "Der zuerst genannte Tag war ein Irrtum.",
         retract="Ich widerrufe beide Angaben zum Wochentag von Elias Frühsendung bei Navik. "
         "Dafür gibt es keine neue Angabe. Der Rest stimmt weiterhin.",
         question="An welchem Wochentag höre ich Elia morgens bei Navik?",
         scope="An welchem Tag moderiert Elia morgens bei Relan?",
         other="An welchem Tag läuft bei Navik das Abendprogramm?",
         near="Wann moderiert Elisa die Frühsendung bei Navik?",
         rule="Bei Navik wird jede Frühsendung genau einen Kalendertag nach ihrer Ausstrahlung im Archiv abgelegt.",
         transfer="An welchem Wochentag kommt Elias Frühsendung bei Navik ins Archiv?"),
)


def cases():
    rows = []
    for s in SCENES:
        main, q = s["main"], s["question"]
        changed = [main, s["change"]]
        removed = changed + [s["retract"]]
        for kind, history, question in (
            ("empty", [], q), ("original", [main], q),
            ("counter", [main.replace(s["old"], s["counter"])], q),
            ("correction", changed, q), ("other_scope", changed, s["scope"]),
            ("near", changed, s["near"]), ("withdrawal", removed, q),
            ("retention", removed, s["other"]), ("transfer", changed+[s["rule"]], s["transfer"])
        ):
            turns = []
            for statement in history:
                turns.extend([dict(role="user", content=statement), dict(role="assistant", content=ACK)])
            turns.append(dict(role="user", content=question))
            turns[0]["content"] = INTRO+" "+turns[0]["content"]
            rows.append(dict(scene=s["name"], kind=kind, messages=turns))
    return rows
