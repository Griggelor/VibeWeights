"""Finite wiring experiment with independently attested structural observations.

This is a closed-world simulator. The selector never receives the target label;
source reports are made from raw hardware fields, independently of candidates.
"""
from dataclasses import dataclass
from itertools import combinations, product
from math import log2

CASES = tuple(product((0, 1), repeat=3))
OPS = ("AND", "OR", "XOR")
COMPONENTS = ("k", "inner", "outer")
ORIGINS = ("probe_a", "probe_b")


def apply_op(op, a, b):
    return {"AND": a & b, "OR": a | b, "XOR": a ^ b}[op]


@dataclass(frozen=True, order=True)
class Wiring:
    k: int
    inner: str
    outer: str

    def output(self, case):
        i, j = (n for n in range(3) if n != self.k)
        return apply_op(self.outer, apply_op(self.inner, case[i], case[j]), case[self.k])


def wirings():
    # The pair is sorted; each distinct physical wiring retains its multiplicity.
    return tuple(Wiring(3 - i - j, inner, outer)
                 for i, j in combinations(range(3), 2)
                 for inner, outer in product(OPS, repeat=2))


@dataclass(frozen=True)
class Hardware:
    """Raw physical fields available to the independent source simulator."""
    world: str
    revision: int
    remaining_input: int
    inner_gate: str
    outer_gate: str

    def output(self, case):
        indices = [i for i in range(3) if i != self.remaining_input]
        inner = apply_op(self.inner_gate, case[indices[0]], case[indices[1]])
        return apply_op(self.outer_gate, inner, case[self.remaining_input])


def read_sources(hardware, component, corrupt_inner=False):
    """Read raw hardware, without receiving a target, candidates, or solution."""
    fields = {"k": hardware.remaining_input, "inner": hardware.inner_gate,
              "outer": hardware.outer_gate}
    value = fields[component]
    if corrupt_inner and component == "inner":
        value = OPS[(OPS.index(value) + 1) % len(OPS)]
    return tuple({"origin": origin, "world": hardware.world,
                  "revision": hardware.revision, "component": component,
                  "value": value} for origin in ORIGINS)


def validate_reports(reports, component, world, revision):
    """Require exactly one fresh report from each distinct trusted origin."""
    if reports is None or (isinstance(reports, (tuple, list)) and len(reports) < 2):
        return None, "missing"
    if not isinstance(reports, (tuple, list)) or len(reports) != 2 or not all(isinstance(r, dict) for r in reports):
        return None, "conflict"
    if any(not all(key in r for key in ("origin", "world", "revision", "component", "value")) for r in reports):
        return None, "missing"
    if sorted((r["origin"] for r in reports), key=str) != list(ORIGINS):
        return None, "conflict"
    if any(r["world"] != world or type(r["revision"]) is not int or
           r["revision"] != revision or r["component"] != component for r in reports):
        return None, "conflict"
    values = [r["value"] for r in reports]
    domain = range(3) if component == "k" else OPS if component in COMPONENTS else ()
    expected_type = int if component == "k" else str
    if any(type(v) is not expected_type or v not in domain for v in values):
        return None, "conflict"
    if values[0] != values[1]:
        return None, "conflict"
    return values[0], "ok"


def _entropy(models, target):
    if not models:
        return 0.0
    p = sum(m.output(target) for m in models) / len(models)
    return 0.0 if p in (0, 1) else -p * log2(p) - (1-p) * log2(1-p)


def choose_case(models, candidates):
    scores = [(min(sum(m.output(c) for m in models),
                   len(models) - sum(m.output(c) for m in models)), c)
              for c in sorted(candidates)]
    best = max((s for s, _ in scores), default=0)
    return next((c for s, c in scores if s == best), None) if best else None


def choose_component(models, target, available, adaptive):
    choices = []
    for component in available:
        groups = {}
        for model in models:
            groups.setdefault(getattr(model, component), []).append(model)
        if len(groups) < 2:
            continue
        expected = sum(len(g) * _entropy(g, target) for g in groups.values()) / len(models)
        # Multiway split fallback encourages useful joint information if gain is zero.
        split = len(models) - max(map(len, groups.values()))
        choices.append((component, _entropy(models, target) - expected, split))
    if not choices:
        return None
    if not adaptive:
        return choices[0][0]
    choices.sort(key=lambda c: c[0])
    max_gain = max(c[1] for c in choices)
    if max_gain > 1e-12:
        return next(c[0] for c in choices if abs(c[1] - max_gain) <= 1e-12)
    best = max(c[2] for c in choices)
    return next(c[0] for c in choices if c[2] == best)


def run_session(target, observe, source, world, revision, ordinary_budget=2, structural="none"):
    """Return a selective prediction and an auditable sequence of observations."""
    target = tuple(target)
    if (target not in CASES or any(type(v) is not int for v in target) or
            type(world) is not str or not world or type(revision) is not int or revision < 0 or
            structural not in ("none", "fixed", "adaptive") or
            type(ordinary_budget) is not int or ordinary_budget < 0):
        raise ValueError("invalid session")
    survivors = wirings()
    trace = []
    status = "ok"
    seen = set()
    def incorporate(case):
        nonlocal survivors, status
        value = observe(case)
        trace.append({"kind": "label", "case": case, "value": value})
        seen.add(case)
        if value is None:
            status = "missing"
        elif type(value) is not int or value not in (0, 1):
            status = "conflict"
        else:
            survivors = tuple(m for m in survivors if m.output(case) == value)
            if not survivors:
                status = "conflict"
    def agreed():
        return len({m.output(target) for m in survivors}) == 1
    for case in (CASES[0], CASES[-1]):
        if case != target and status == "ok":
            incorporate(case)
    for _ in range(ordinary_budget):
        if status != "ok" or agreed():
            break
        candidates = [c for c in CASES if c != target and c not in seen]
        question = choose_case(survivors, candidates)
        if question is None:
            break
        incorporate(question)
    available = list(COMPONENTS)
    while structural != "none" and status == "ok" and not agreed() and available:
        component = choose_component(survivors, target, available, structural == "adaptive")
        if component is None:
            break
        available.remove(component)
        reports = source(component)
        value, report_status = validate_reports(reports, component, world, revision)
        trace.append({"kind": "structure", "component": component, "reports": reports,
                      "value": value, "status": report_status})
        if report_status != "ok":
            status = report_status
            break
        survivors = tuple(m for m in survivors if getattr(m, component) == value)
        if not survivors:
            status = "conflict"
    answer = None
    if status == "ok":
        if agreed():
            answer = survivors[0].output(target)
            status = "supported"
        else:
            status = "unidentifiable"
    missing_components = {c: sorted({getattr(m, c) for m in survivors})
                          for c in COMPONENTS if len({getattr(m, c) for m in survivors}) > 1}
    return {"answer": answer, "status": status, "survivors": survivors, "trace": trace,
            "missing_components": missing_components if status == "unidentifiable" else {}}
