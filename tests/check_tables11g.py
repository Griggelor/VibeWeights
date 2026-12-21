"""Recompute the PT11G report tables from per-start evidence, not the verdicts."""
import json
from math import fsum
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1]/"docs"
CASES = {"shared":"Gleich","split":"Verschieden","switch":"Wechsel"}
WORLDS = {"near":"Nah","far":"Fern","unrelated":"Andere Regel"}
SCHEDULES = {"make":"Erzeugt","cycle":"Reihum"}


def read(name):
    return json.loads((DOCS/"evidence/pt11"/(name+"11g.json")).read_text(encoding="utf-8"))


def groups(name):
    data = read(name)["groups"]
    for s,case in CASES.items():
        for w,world in WORLDS.items():
            yield case+" · "+world,data[s][w]


def table(columns,rows):
    def cell(x):
        if type(x) is int:
            return f"{x:,}".replace(",",".")
        if type(x) is float:
            return f"{x:.3f}".replace(".",",")
        return x
    def line(values):
        if len(values)!=len(columns):
            raise ValueError("table shape")
        return "| "+" | ".join(map(cell,values))+" |"
    return "\n".join([line(columns),"|---"+"|---:"*(len(columns)-1)+"|",*map(line,rows)])


def summed(records):
    return [fsum(values) for values in zip(*records,strict=True)]


def hits(rows,mode):
    return sum(r["results"][mode]["after"][2] for r in rows)


def paired(rows,main,control):
    changes = [r["results"][main]["after"][2]-r["results"][control]["after"][2] for r in rows]
    return f"{sum(changes):+d} ({sum(x>0 for x in changes)})"


def tables():
    for name,modes in (("progress",("own","peer","mix","make","cycle","reverse","progress")),
                       ("memory",("make","local","cycle","progress","opposite","shuffled","memory"))):
        values = []
        for title,rows in groups(name):
            values.append([title,*[hits(rows,m) for m in modes]])
        yield table(["Lücke und Welt",*modes],values)
        values = []
        for title,rows in groups(name):
            data = [r["diagnosis"] if name=="progress" else r["diagnosis"][name] for r in rows]
            a,b,m,z,p,u,v = summed(d[o] for d in data for o in "ab")
            extra = summed(r["same_path"][o] for r in rows for o in "ab") if name=="memory" else []
            values.append([title,int(a),m/z,*[x/z for x in extra],p/v,u/v])
        headers = ["Zweierprobe","Ungedämpft"] if name=="memory" else []
        yield table(["Lücke und Welt","Richtung richtig","Messung",*headers,"Vorhersage","Gepoolt"],values)
    for s in SCHEDULES:
        main = s+"_review"
        comparisons = ["once","twice","matched","recent","shuffled"]
        values = []
        for title,rows in groups("revision"):
            values.append([title,hits(rows,main),*[paired(rows,main,s+"_"+m) for m in comparisons]])
        yield table(["Lücke und Welt","review",*comparisons],values)
    values = []
    for s,subject in SCHEDULES.items():
        for title,rows in groups("revision"):
            a,b,c,d = summed(r["audit"][s][o] for r in rows for o in "ab")
            values.append([subject+" · "+title,int(a),int(b),c,d])
    yield table(["Unterricht","Beste Wahl","Schlechter als einmal","Gewinn","Abstand zum Besten"],values)
    rows = [r for _,block in groups("revision") for r in block]
    values = []
    for s,subject in SCHEDULES.items():
        for p in ("once","twice","matched","recent","shuffled","review"):
            mode = s+"_"+p
            stats = [r["results"][mode] for r in rows]
            values.append([subject+" · "+p,hits(rows,mode),
                           *map(int,summed(x["histogram"] for x in stats)),
                           sum(x["cost"][2] for x in stats),sum(x["cost"][0] for x in stats),
                           sum(x["applied"] for x in stats)])
    yield table(["Unterricht","Treffer","Null","Einmal","Zweimal","Unmöglich","Bestätigt","Übernommen"],values)
    values = []
    fields = read("final_loss")["fields"]
    for s,subject in SCHEDULES.items():
        for p in ("once","twice","matched","recent","shuffled","review"):
            entries = [fields[a][b][s][p] for a in CASES for b in WORLDS]
            def average(key):
                return f"{fsum(r[key] for r in entries)/len(entries):.6f}".replace(".",",")
            rest = ["–","–","–"] if p=="review" else [
                average("control_minus_review"),sum(r["control_minus_review"]>0 for r in entries),
                sum(r["review_wins"] for r in entries)]
            values.append([subject+" · "+p,average("mean_brier"),*rest])
    yield table(["Unterricht","Brier-Fehler","Vorsprung review","Felder gewonnen","Starts gewonnen"],values)
    values = []
    for name,key,title in (("progress","train","G4 · Übung"),("progress","probe","G4 · Kontrolle"),
                           ("memory",None,"G5 · Kontrolle"),("revision","make","G6 · Erzeugt"),
                           ("revision","cycle","G6 · Reihum")):
        events = [r["withdrawal"] for _,block in groups(name) for r in block]
        if key:
            events = [e[key] for e in events if e[key] is not None]
        values.append([title,len(events),sum(e["exact"] for e in events),
                       sum(e["switches"] for e in events),sum(e["changed"]>0 for e in events),
                       sum(e["changed"] for e in events)])
    yield table(["Entzug","Fälle","Exakt","Andere Wahl","Betroffene Läufe","Abweichende Antworten"],values)


if __name__=="__main__":
    report = (DOCS/"PT11G_RESULTS.md").read_text(encoding="utf-8")
    if [block for block in report.split("\n\n") if block.startswith("|")]!=list(tables()):
        raise ValueError("PT11G report differs from evidence")
    print("All PT11G tables verified.")
