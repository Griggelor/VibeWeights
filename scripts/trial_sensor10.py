"""Registered follow-up to the PT10H correlated-report failure."""
from itertools import product
import json

from vibeweights.mechanism10 import CASES, COMPONENTS, OPS, Hardware, read_sources, wirings
from vibeweights.sensor10 import diagnose


def internal_probe(hardware, case):
    # Independent instrument reads two actual incoming wire values. It has
    # no access to the target, compromised structural reports or final label.
    values = [bool(v) for i,v in enumerate(case) if i!=hardware.remaining_input]
    return int({"AND":all(values),"OR":any(values),"XOR":sum(values)==1}[hardware.inner_gate])


def faults(hardware):
    yield "clean",None
    for component in COMPONENTS:
        value = read_sources(hardware,component)[0]["value"]
        choices = range(3) if component=="k" else OPS
        for other in choices:
            if other!=value:
                yield component,other


def session(hardware, target, bad, replacement, use_sensor):
    def source(component):
        pair = read_sources(hardware,component)
        if component == bad:
            return tuple(dict(report,value=replacement) for report in pair)
        return pair

    def external(x):
        if x == target:
            raise AssertionError("target leaked")
        return hardware.output(x)

    def probe(x):
        if x == target:
            raise AssertionError("target leaked")
        return internal_probe(hardware,x)

    return diagnose(target,external,source,hardware.world,hardware.revision,
                    probe if use_sensor else None)


def run():
    results = {}
    example = None
    for policy in ("behavior","internal"):
        counts = {name:dict(cases=0,correct=0,wrong=0,abstain=0,label=0,structure=0,
                            intermediate=0) for name in ("clean",*COMPONENTS)}
        for w,target in product(wirings(), CASES):
            h = Hardware("fixture",1,w.k,w.inner,w.outer)
            for bad,replacement in faults(h):
                result = session(h,target,bad,replacement,policy=="internal")
                row = counts[bad]
                row["cases"] += 1
                seen = set()
                for event in result["trace"]:
                    key = (event["kind"],event.get("case",event.get("component")))
                    if key in seen:
                        raise AssertionError("duplicate observation")
                    seen.add(key)
                    row[event["kind"]] += 1
                if result["answer"] is None:
                    row["abstain"] += 1
                elif result["answer"] == h.output(target):
                    row["correct"] += 1
                else:
                    row["wrong"] += 1
                if (example is None and bad != "clean" and result["answer"] is not None
                        and any(e["kind"]=="intermediate" for e in result["trace"])):
                    example = dict(real=[w.k,w.inner,w.outer],bad=bad,reported=replacement,
                                   target=target,session=result)
        results[policy] = counts
    return dict(protocol="PT10H-sensor-1",results=results,example=example)


if __name__ == "__main__":
    print(json.dumps(run(),sort_keys=True,separators=(",",":"),allow_nan=False))
