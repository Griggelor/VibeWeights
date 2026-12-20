"""Show the paired order effect and the exact boundary between host and native answers."""
from collections import Counter
from hashlib import sha256
from pt03_material import material,check,ORDERS,encode,FAMILIES
from pt03_score import verify,HOME,read


def analyze(home,f,oracle):
    folder=home/("pt03-"+f)
    scores=read(folder/"evaluation.json")["scores"]
    worlds=FAMILIES[f][0]
    rows={r["key"]:r for r in oracle["rows"]}
    outcomes={}
    for key,q in rows.items():
        w=q["world"]
        by_arm={arm:s["details"][key] for arm,s in scores.items()}
        a,b=[by_arm[order+"-dialogue"] for order in ORDERS]
        first,second=(a,b) if w==worlds[0] else (b,a)
        outcomes[key]=dict(world=w,kind=q["kind"],expected=a["expected"],ab=a["actual"],ba=b["actual"],
                           first_correct=first["ok"] if q["pair"] else None,
                           second_correct=second["ok"] if q["pair"] else None,
                           changed=a["actual"].strip().casefold()!=b["actual"].strip().casefold(),
                           active=by_arm["ab-initial"]["actual"],active_ok=by_arm["ab-initial"]["ok"],
                           host=key in scores["ab-initial"]["host_abstentions"])
    applications=[d for d in outcomes.values() if d["kind"]=="application"]
    controls=[d for d in outcomes.values() if d["kind"]!="application"]
    positions=Counter(("both" if x["first_correct"] and x["second_correct"] else
                       "first" if x["first_correct"] else "second" if x["second_correct"] else "neither")
                      for x in applications)
    fixed={}
    for order in ORDERS:
        diag=scores[order+"-dialogue"]["details"]
        active=scores[order+"-initial"]["details"]
        fixed[order]=dict(gains=[k for k in rows if not diag[k]["ok"] and active[k]["ok"]],
                          losses=[k for k in rows if diag[k]["ok"] and not active[k]["ok"]])
    return dict(cases=outcomes,positions=dict(positions),changed=sum(x["changed"] for x in applications),
                changed_controls=sum(x["changed"] for x in controls),comparison=fixed)


def review(home=HOME):
    passed=verify(home)
    oracle=material()
    result={f:analyze(home,f,oracle[f+"-oracle"]) for f in FAMILIES}
    return dict(status="PASS_SCOPED" if passed else "STOP_SCOPED",families=result,admission=False)


def pins(home):
    return {p.relative_to(home).as_posix():sha256(p.read_bytes()).hexdigest()
            for p in sorted(home.glob("pt03-*/*.json"))}


if __name__=="__main__":
    hashes=read(HOME/"checksums.json")
    check(len(hashes)==10 and hashes==pins(HOME),"evidence hashes")
    report=review()
    check((HOME/"comparison.json").read_bytes()==encode(report),"order summary")
    for f,d in report["families"].items():
        print(f,d["positions"],d["changed"],d["comparison"])
        for k,r in d["cases"].items():
            print(k,r["expected"],r["ab"],r["ba"],r["active"],"host" if r["host"] else "native")
    print(report["status"])
