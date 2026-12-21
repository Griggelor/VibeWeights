"""Experimental, additive alternatives to absolute token positions."""
from .continuation11n import Pupil
from .school10 import require


class Suffix(Pupil):
    def represent(self, text, x):
        for prefix in ("number_", "meaning_"):
            values = [x[k] for k in x if k.startswith(prefix)]
            for j, v in enumerate(reversed(values)):
                x[f"end_{prefix}{j}"] = v
        return x


class Binding(Pupil):
    """Expose the surface roles of individual quantities, never their relationship."""

    def represent(self, text, x):
        numbers = [x[k] for k in x if k.startswith("number_")]
        verbs = [x[k] for k in x if k.startswith("meaning_")]
        if "Ein Sensor meldet" in text:
            start, step, target = numbers[-2], numbers[-3], numbers[-1]
            x["sensor"], x["gate"] = numbers[:2]
            # Each clause may introduce more raw quantities. Preserve them.
            for j, value in enumerate(numbers[2:-3]):
                x[f"intermediate:{j}"] = value
        else:
            start, step, target = numbers[0], numbers[1], numbers[-1]
        x.update(start=start, quantity=step, target=target)
        if verbs:
            x["last_effect"] = verbs[-1]
        return x


def pupil_class(name):
    require(name in ("prefix", "suffix", "binding", "masked"), "unknown adapter")
    return {"prefix": Pupil, "suffix": Suffix, "binding": Binding, "masked": Binding}[name]
