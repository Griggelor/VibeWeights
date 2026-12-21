"""Cross-check the six numeric result tables in the published PT11D report."""
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1]/"docs"
WORLDS = ("near","far")


def report(name):
    path = DOCS/"evidence"/"pt11"/(name+"11d.json")
    return json.loads(path.read_text(encoding="utf-8"))


def tables():
    source = (DOCS/"PT11D_RESULTS.md").read_text(encoding="utf-8")
    for section in source.split("\n\n"):
        if not section.startswith("|") or section.startswith("| Versuchsreihe"):
            continue
        rows = []
        for line in section.splitlines()[2:]:
            title, *cells = line.strip("|").split("|")
            values = [int(cell.strip().replace(".","").replace("−","-")) for cell in cells]
            rows.append((title.strip(),values))
        yield rows


def check(row,expected):
    title,values = row
    if values!=expected:
        raise ValueError(f"{title} has {values}, expected {expected}")


def main():
    joint = report("joint")
    data = joint["worlds"]
    d5 = report("partial")["worlds"]
    d6 = report("revision")["decision"]["comparisons"]
    first, cost, old, stories, partial, revision = tables()
    for table,modes,phases in (
        (first, ("solo","gated","blind","positive","to_a","to_b"), ("8","24","fresh")),
        (cost, ("gated","linear_gated","full","shared","linear","frozen"), ("24","fresh")),
    ):
        for row,mode in zip(table,modes,strict=True):
            values = []
            if table is cost:
                slots = {"full":16,"shared":0,"frozen":0}.get(mode,4)
                budget = "forwards" if mode.endswith("gated") else "control_forwards"
                values.extend([slots,joint["work"][budget]])
            values.extend(sum(r["scores"][mode+"@"+phase][2] for r in data[w]["rows"])
                          for phase in phases for w in WORLDS)
            check(row,values)
    for row,index in zip(old, (0,1,2,3,None),strict=True):
        indices = range(4) if index is None else [index]
        check(row,[sum(r["old"]["same_shared"][i][k] for r in data[w]["rows"] for i in indices)
                   for w in WORLDS for k in (1,2)])
    arms = [("gated","hard"), ("gated","selective"), ("gated","withdrawn"),
            ("later","selective"), ("swapped","hard")]
    for row,(mode,arm) in zip(stories,arms,strict=True):
        check(row,[data[w]["stories"][mode][arm][key] for w in WORLDS for key in ("wrong","abstain")])
    for row,mode in zip(partial,("joint","repeat","free","to_a","to_b"),strict=True):
        check(row,[sum(r["scores"][phase][mode][2] for r in d5[w])
                   for phase in ("after","fresh") for w in WORLDS])
    for row,mode in zip(revision,("repeat","free","direct","to_a","to_b"),strict=True):
        check(row,[d6[w][mode][key] for w in WORLDS for key in ("delta","wins")]
              + [d6[w][mode]["fresh_delta"] for w in WORLDS])
    print("PT11D numeric result tables match the three reports.")


if __name__=="__main__":
    main()
