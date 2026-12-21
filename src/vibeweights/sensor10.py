"""Diagnostic sensitivity to one jointly misreported physical component.

All observed output and intermediate bits are assumed trustworthy. At most
one field can be wrong even when both structural reporters agree. This
contract is specific to the synthetic circuits in mechanism10.
"""
from .mechanism10 import CASES, COMPONENTS, apply_op, run_session, validate_reports


def intermediate(model, case):
    i,j = (p for p in range(3) if p != model.k)
    return apply_op(model.inner,case[i],case[j])


def diagnose(target, observe, source, world, revision, sensor=None):
    """Ask the internal sensor only when behavior and metadata are ambiguous."""
    target = tuple(target)
    initial = run_session(target,observe,None,world,revision,2,"none")
    trace = list(initial["trace"])
    remaining = [(m,0) for m in initial["survivors"]]
    if initial["status"] != "unidentifiable":
        return dict(answer=initial["answer"], status=initial["status"], trace=trace)

    def done():
        return len({m.output(target) for m,_ in remaining}) <= 1

    def result(status, answer=None):
        return dict(status=status, answer=answer, trace=trace)

    for component in COMPONENTS:
        if done():
            break
        reports = source(component)
        value, status = validate_reports(reports,component,world,revision)
        trace.append(dict(kind="structure",component=component,value=value,status=status))
        if status != "ok":
            return result(status)
        updated = []
        for m,errors in remaining:
            count = errors + int(getattr(m,component) != value)
            if count <= 1:
                updated.append((m,count))
        remaining = updated

    # Start with external observations. Only then change the channel.
    for kind,reader in (("label",observe),("intermediate",sensor)):
        if reader is None:
            continue
        seen = {e["case"] for e in trace if e["kind"] == kind}
        def expected(m,x):
            return m.output(x) if kind == "label" else intermediate(m,x)
        while not done():
            options = []
            for x in CASES:
                if x == target or x in seen:
                    continue
                votes = sum(expected(m,x) for m,_ in remaining)
                split = min(votes,len(remaining)-votes)
                if split:
                    options.append((-split,x))
            if not options:
                break
            _,case = min(options)
            seen.add(case)
            bit = reader(case)
            trace.append(dict(kind=kind,case=case,value=bit))
            if bit is None:
                return result("missing")
            if type(bit) is not int or bit not in (0,1):
                return result("conflict")
            remaining = [(m,e) for m,e in remaining if expected(m,case)==bit]
    if not remaining:
        return result("conflict")
    if done():
        return result("supported", remaining[0][0].output(target))
    return result("unidentifiable")
