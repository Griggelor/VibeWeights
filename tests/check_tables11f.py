"""Recompute PT11F report tables exclusively from per-start evidence."""
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1]/"docs"
WORLDS = ("near","far","unrelated")
NAMES = ("Nah","Fern","Andere Regel")
CASES = dict(full="Voll",shared="Gleiche Lücke",split="Verschiedene Lücken",switch="Wechsel")
METHODS = dict(solo="Allein",random="Zufall",uncertain="Unsicher",confident="Sicher",
               diverse="Vielfältig",union="Gesamtes Angebot",learned="Gelernt",
               self="Eigene Auswahl",shuffled="Verschobene Rückmeldung")


def read(name):
    path = DOCS/"evidence/pt11"/(name+"11f.json")
    return json.loads(path.read_text(encoding="utf-8"))


def table(head,rows):
    def line(values):
        cells = [f"{n:,}".replace(",",".") if isinstance(n,int) else n for n in values]
        if len(cells)!=len(head):
            raise ValueError("table shape")
        return "| "+" | ".join(cells)+" |"
    return "\n".join([line(head),"|---"+"|---:"*(len(head)-1)+"|",*(line(row) for row in rows)])


def joint(rows,mode,key="after"):
    return sum(r["results"][mode][key][2] for r in rows)


def incoming(rows,mode,field=0):
    return sum(n[field] for r in rows for n in r["results"][mode]["usage"])


def tables():
    f1 = read("questions")["worlds"]
    f5 = read("feedback")["worlds"]
    yield table(["Verfahren",*NAMES,"Angenommene Partnerfragen"],
                [[METHODS[m],*[joint(f1[w],m) for w in WORLDS],
                  sum(incoming(f1[w],m) for w in WORLDS)]
                 for m in ("solo","random","uncertain","confident","diverse","union")])
    data = []
    for w,title in zip(WORLDS,NAMES):
        group = f1[w]
        blocks = [r["diagnosis"][o] for r in group for o in ("a","b")]
        data.append([title,incoming(group,"uncertain"),incoming(group,"uncertain",1),
                     *[sum(b[k] for b in blocks) for k in ("better","worse","same","won","lost")]])
    yield table(["Welt","Angenommen","Andere Antwort","Besser","Schlechter","Gleich",
                 "Treffer gewonnen","Treffer verloren"],data)
    data = []
    for w,title in zip(WORLDS,NAMES):
        events = [r["withdrawal"] for r in f1[w] if r["withdrawal"] is not None]
        data.append([title,len(events),*[sum(e["changes"][o][1] for e in events) for o in "ab"],
                     *[sum(e[k][i] for e in events) for k in ("fixed","overall") for i in (0,1)]])
    yield table(["Welt","Widerrufe","Runden mit neuer Wahl A","Runden mit neuer Wahl B","Fest A","Fest B",
                 "Neuwahl A","Neuwahl B"],data)
    data = []
    for stage,worlds in (("F4",f1),("F5",f5)):
        for mode,desc in (("active","Gezielt kurz"),("active8","Gezielt vollständig"),
                          ("random","Zufall kurz"),("random8","Zufall vollständig")):
            votes = [r["roles"][mode] for rows in worlds.values() for r in rows]
            data.append([stage+" · "+desc,*[sum(v[k] for v in votes)
                                           for k in ("correct","wrong","open","labels")]])
    yield table(["Zuordnung","Richtig","Falsch","Offen","Lehrantworten"],data)
    data = []
    for mode in ("learned","self","shuffled","random","solo","diverse"):
        data.append([METHODS[mode],*[incoming(f5[w],mode) for w in WORLDS],
                     *[joint(f5[w],mode) for w in WORLDS]])
    yield table(["Angebot",*["Annahme "+w for w in NAMES],*["Treffer "+w for w in NAMES]],data)
    for name,modes,headers in (
            ("requests",("solo","request","random","wrong","free","synth"),
             ("Allein","Gezielt","Zufall","Falsche Achse","Frei","Erzeugt")),
            ("direction",("solo","raw","random","borrow","synth","adaptive"),
             ("Allein","Unverändert","Zufallsteil","Partnerteil","Erzeugt","Automatisch"))):
        groups = read(name)["groups"]
        data = []
        for setting,desc in CASES.items():
            if setting in groups:
                for w,title in zip(WORLDS,NAMES):
                    data.append([desc+" · "+title,*[joint(groups[setting][w],m) for m in modes]])
        yield table(["Unterricht",*headers],data)


if __name__=="__main__":
    text = (DOCS/"PT11F_RESULTS.md").read_text(encoding="utf-8")
    actual = [block for block in text.split("\n\n") if block.startswith("|")]
    if actual!=list(tables()):
        raise ValueError("PT11F report differs from evidence")
    print("All seven PT11F tables verified.")
