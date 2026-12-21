"""Reconstruct the PT11H tables directly from the individual starts."""
import json
from math import fsum
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1]/"docs"
CASES = dict(stable="Stabil",menu="Beobachtung",rule="Umkehr",noise="Fehlantworten",
             both="Kombiniert",**{"return":"Rückkehr"})
TASKS = dict(linear="Linear",xor="Nichtlinear",turn="Wechsel")


def read(name):
    return json.loads((DOCS/"evidence/pt11"/(name+"11h.json")).read_text(encoding="utf-8"))["groups"]


def table(head,rows):
    def cell(x):
        if type(x) is int:
            return f"{x:,}".replace(",",".")
        if type(x) is float:
            return f"{x:.4f}".replace(".",",")
        return x
    def line(values):
        if len(values)!=len(head):
            raise ValueError("table shape")
        return "| "+" | ".join(map(cell,values))+" |"
    return "\n".join([line(head),"|---"+"|---:"*(len(head)-1)+"|",*map(line,rows)])


def values(rows,m):
    return [r["results"][m] for r in rows]


def joint(rows,m,phase="after"):
    return sum(r[phase][2] for r in values(rows,m))


def loss(rows,m):
    return fsum(v for r in values(rows,m) for v in r["brier"])/(2*len(rows))


def comparison(rows,m,c,field=None):
    def score(r):
        return r["after"][2] if field is None else r[field]
    diff = [score(a)-score(b) for a,b in zip(values(rows,m),values(rows,c),strict=True)]
    return f"{sum(diff):+d} ({sum(v>0 for v in diff)})"


def tables():
    g,h,t = (read(name) for name in ("change","archive","growth"))
    modes = ["all","short","adaptive","random","blind","once"]
    yield table(["Lage",*modes],[[title,*[joint(g[k],m) for m in modes]] for k,title in CASES.items()])
    stats = []
    for k,title in CASES.items():
        for m in ("adaptive","random","blind"):
            group = values(g[k],m)
            if k not in ("noise","both"):
                continue
            found = sum(r["detected"] for r in group)
            stats.append([title+" · "+m,found,sum(r["control"] for r in group),
                          640 if m=="blind" else 640-found,joint(g[k],m),loss(g[k],m)])
    yield table(["Lage","Entdeckt","Davon Kontrollen","Falsch verblieben","Treffer","Brier"],stats)
    stats = []
    for k,title in CASES.items():
        group = values(g[k],"adaptive")
        events = [r["cuts"]["a"] for r in group]
        stats.append([title,sum(bool(e) for e in events),sum(any(n<17 for n in e) for e in events),
                      sum(any(17<=n<=18 for n in e) for e in events),
                      sum(any(n>=25 for n in e) for e in events),
                      sum(r["retained"][0] for r in group)/len(group),
                      fsum(sum(r["gain"]) for r in group),loss(g[k],"adaptive")])
    yield table(["Lage","Schnitt","Vor 17","17–18","Ab 25","Restlänge","Sofortgewinn","Brier"],stats)
    modes = ["all","short","adaptive","archive","reset","expand"]
    yield table(["Lage",*modes],[[title,*[joint(h[k],m) for m in modes]] for k,title in CASES.items()])
    stats = []
    for k,title in CASES.items():
        uses = [r["use"]["a"] for r in values(h[k],"expand")]
        stats.append([title,*[sum(c) for c in zip(*uses,strict=True)][:3],
                      *[comparison(h[k],"expand",m) for m in ("short","archive","reset")],
                      loss(h[k],"expand")])
    yield table(["Lage","Archiv A","Neu A","Frühe Stände ab 25","ggü. short",
                 "ggü. archive","ggü. reset","Brier"],stats)
    modes = ["plain","limited","open","forced"]
    stats = [[title,*[joint(t[k],m) for m in modes],
              *[comparison(t[k],"open",m) for m in ("plain","limited","forced")]]
             for k,title in TASKS.items()]
    yield table(["Aufgabe",*modes,"ggü. plain","ggü. limited","ggü. forced"],stats)
    stats = []
    for k,title in TASKS.items():
        rows = t[k]
        widths = [v for r in values(rows,"open") for v in r["widths"]]
        stats.append([title,min(widths),max(widths),sum(widths)/len(widths),
                      sum(v>4 for v in widths),sum(r["ablated"]["after"][2] for r in rows),
                      sum(sum(r["ablated"]["changed"]) for r in rows)])
    yield table(["Aufgabe","Min.","Max.","Mittel","Über vier","Treffer ohne Zusatz",
                 "Andere Einzelantworten"],stats)
    stats = []
    for k,title in TASKS.items():
        for m in modes:
            rows = t[k]
            stats.append([title+" · "+m,*[joint(rows,m,p) for p in ("early","mid","after")],
                          loss(rows,m),sum(sum(r["widths"]) for r in values(rows,m))])
    yield table(["Aufgabe","Runde 16","Runde 24","Runde 40","Brier","Neuronen gesamt"],stats)
    stats = []
    for stage,data in (("H4",g),("H5",h),("H6",t)):
        events = [r["withdrawal"] for rows in data.values() for r in rows]
        stats.append([stage,len(events),sum(e["exact"] for e in events),sum(e["choice"] for e in events),
                      sum(e["changed"]>0 for e in events),sum(e["changed"] for e in events)])
    yield table(["Entzug","Fälle","Exakt","Andere Wahl","Betroffene Läufe","Andere Antworten A"],stats)


if __name__=="__main__":
    report = (DOCS/"PT11H_RESULTS.md").read_text(encoding="utf-8")
    if [block for block in report.split("\n\n") if block.startswith("|")]!=list(tables()):
        raise ValueError("PT11H report differs from evidence")
    print("All nine PT11H tables verified.")
