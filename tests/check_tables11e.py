"""Recalculate the German PT11E result tables from committed per-start evidence."""
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1]/"docs"
VALID = ("near","far")
NAMES = dict(near="Nah",far="Fern",unrelated="Keine Beziehung",gap="Breite Lücke",
             slit="Schmale Lücke",inner="Innenbereich",island="Insel",noise="Falschmeldung",
             surprise="Überraschung",coverage="Abstand",random="Zufall",
             mixed="Kombiniert",priority="Nach Prüfpriorität")


def report(name):
    file = DOCS/"evidence/pt11"/(name+"11e.json")
    return json.loads(file.read_text(encoding="utf-8"))["worlds"]


def number(n):
    return f"{n:,}".replace(",",".") if isinstance(n,int) else n


def table(title,rows):
    def line(fields):
        return "| "+" | ".join(str(number(v)) for v in fields)+" |"
    return "\n".join([line(title),"|---"+"|---:"*(len(title)-1)+"|",*(line(row) for row in rows)])


def tables():
    first = report("permission")
    rows = []
    for w in list(NAMES)[:6]:
        group = first[w]["rows"]
        grants = [sum(r["allowed"][k] is not None for r in group) for k in ("blind","random","peer")]
        audits = [sum(r["audit"][m][j] for r in group) for m in ("peer","utility") for j in (0,1)]
        rows.append([NAMES[w],*grants,*audits])
    yield table(["Welt","Ohne Veto","Zufall","Aktiv","Angebote aktiv","Davon falsch",
                 "Nach Nutzenwahl","Davon falsch"],rows)
    rows = []
    for w in VALID:
        group = first[w]["rows"]
        rows.append([NAMES[w],*[sum(r["results"][m][2] for r in group)
                                for m in ("own","peer","utility","free")],
                     *[sum(r["use"][o] for r in group) for o in ("a","b")]])
    yield table(["Welt","Eigene Wiederholung","Mit Partner","Nutzenwahl","Freie Wahl",
                 "A wählt Partner","B wählt Partner"],rows)
    rows = []
    for w in VALID:
        roles = first[w]["roles"]
        for m,title in (("active","Aktiv"),("random","Zufall"),("unknown","Rolle offen"),
                        ("swapped","Vertauscht")):
            votes,totals = roles["routing"][m],roles["totals"][m]
            rows.append([NAMES[w]+" · "+title,*[votes[k] for k in ("correct","wrong","open")],
                         *[totals[k] for k in ("complete","wrong","abstain")]])
    yield table(["Welt und Verfahren","Richtig","Falsch","Offen","Geschichten gelöst",
                 "Teilfragen falsch","Enthaltungen"],rows)
    rows = []
    for key,text in [("peer_own","Austausch sperren"),("own_fixed","Eine Antwort entziehen"),
                     ("fixed_removed","Fragen neu wählen"),("peer_removed","Gesamter Widerruf")]:
        rows.append([text,*[sum(r["changes"][key][i] for r in first[w]["rows"])
                            for w in VALID for i in range(2)]])
    yield table(["Schritt","A nah","B nah","A fern","B fern"],rows)
    rows,learning = [],[]
    for name,title,methods in [("offers","E5",("surprise","coverage","random")),
                               ("mixed","E6",("mixed","surprise","coverage","random"))]:
        worlds = report(name)
        for m in methods:
            cases = [r["methods"][m] for group in worlds.values() for r in group if r["relation"]]
            rows.append([title+" · "+NAMES[m],len(cases),sum(c["released"] for c in cases),
                         sum(c["released"] and any(c["audit"]) for c in cases),
                         sum(sum(c["audit"]) for c in cases if c["released"]),
                         sum(not c["released"] and any(c["audit"]) for c in cases),
                         sum(not c["released"] and not any(c["audit"]) for c in cases)])
        for w in VALID:
            group = worlds[w]
            main = [r["methods"][methods[0]]["results"] for r in group]
            learning.append([title+" · "+NAMES[w],sum(r["accepted"][2] for r in main),
                             sum(r["own"][2] for r in main),sum(r["free"][2] for r in group),
                             sum(r["accepted"][2]>r["own"][2] for r in main),
                             sum(a["accepted"][2]>b["free"][2] for a,b in zip(main,group,strict=True))])
    yield table(["Prüfung","Vorschläge","Freigaben","Fehlfreigaben","Falsche Belege",
                 "Fehlerhafte Reste gesperrt","Saubere Reste gesperrt"],rows)
    yield table(["Hauptverfahren","Gemeinsam richtig","Eigene Wiederholung","Freie Wahl",
                 "Siege gegen Wiederholung","Siege gegen frei"],learning)


if __name__=="__main__":
    text = (DOCS/"PT11E_RESULTS.md").read_text(encoding="utf-8")
    if [block for block in text.split("\n\n") if block.startswith("|")]!=list(tables()):
        raise ValueError("PT11E result tables differ from the evidence")
    print("All six PT11E result tables verified.")
