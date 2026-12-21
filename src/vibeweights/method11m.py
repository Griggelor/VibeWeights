"""Deterministic, online, growing binary prediction head.

Each version is scored on observations arriving *after* its creation.  The
linear version is trained and scored independently throughout its lifetime.
Inputs are bounded before use, so a change of units cannot destabilize SGD.
"""

from __future__ import annotations

import copy
import math


def _sigmoid(z: float) -> float:
    z = max(-40.0, min(40.0, z))
    return 1.0 / (1.0 + math.exp(-z))


def _inputs(x: dict[str, float]) -> dict[str, float]:
    result = {}
    for key in sorted(x):
        value = float(x[key])
        if math.isfinite(value) and value:
            # This bounded, odd transform preserves sign and handles large values.
            result[key] = value / (1.0 + abs(value))
    return result


def _head() -> dict:
    return {"bias": 0.0, "weights": {}, "unit_weights": {},
            "loss": math.log(2.0), "age": 0}


class Learner:
    """An expanding collection of online methods with a linear reference.

    ``grow=False`` keeps only the reference model. Predictions never change
    model state. All method selection uses pre-update log loss.
    """

    def __init__(self, grow: bool = True):
        self.grow = bool(grow)
        self._features: set[str] = set()
        self._units: list[dict] = []
        self._methods: list[dict] = [_head()]
        self._selected = 0
        self._switches = 0
        self._examples = 0
        self._errors_since_growth = 0

    def _activations(self, values: dict[str, float]) -> list[float]:
        activations: list[float] = []
        for unit in self._units:
            feature = values.get(unit["feature"], 0.0)
            previous = activations[unit["parent"]] if unit["parent"] >= 0 else 0.0
            activations.append(math.tanh(unit["direction"] * feature + 0.7 * previous))
        return activations

    @staticmethod
    def _probability(head: dict, values: dict[str, float], activations: list[float]) -> float:
        z = head["bias"]
        weights = head["weights"]
        for key, value in values.items():
            z += weights.get(key, 0.0) * value
        for index, weight in head["unit_weights"].items():
            z += weight * activations[int(index)]
        return _sigmoid(z)

    def predict(self, x: dict[str, float]) -> float:
        values = _inputs(x)
        activations = self._activations(values) if self._selected else []
        return self._probability(self._methods[self._selected], values, activations)

    def learn(self, x: dict[str, float], y: int) -> None:
        if y not in (0, 1):
            raise ValueError("y must be 0 or 1")
        values = _inputs(x)
        self._features.update(x.keys())
        activations = self._activations(values)
        probabilities = [self._probability(h, values, activations) for h in self._methods]
        selected_error = y - probabilities[self._selected]
        self._examples += 1

        for head, probability in zip(self._methods, probabilities):
            loss = -math.log(max(1e-15, probability if y else 1.0 - probability))
            head["loss"] = 0.96 * head["loss"] + 0.04 * loss
            head["age"] += 1
            error = y - probability
            # Bound the total update even for examples with many features.
            rate = 0.18 / math.sqrt(1.0 + sum(v * v for v in values.values()) + len(head["unit_weights"]))
            head["bias"] += rate * error
            for key, value in values.items():
                head["weights"][key] = head["weights"].get(key, 0.0) + rate * error * value
            for index in head["unit_weights"]:
                head["unit_weights"][index] += rate * error * activations[int(index)]

        # All versions are evaluated on the same incoming examples; a new one
        # must accumulate evidence before it is eligible for selection.
        eligible = [i for i, head in enumerate(self._methods) if i == 0 or head["age"] >= 16]
        best = min(eligible, key=lambda i: (self._methods[i]["loss"], i))
        if best != self._selected and self._methods[best]["loss"] + 0.002 < self._methods[self._selected]["loss"]:
            self._selected = best
            self._switches += 1

        if self.grow and abs(selected_error) >= 0.38:
            self._errors_since_growth += 1
            if self._errors_since_growth >= 12 and values:
                self._errors_since_growth = 0
                self._grow(values, selected_error, activations)

    def _grow(self, values: dict[str, float], error: float, activations: list[float]) -> None:
        # Deterministic tie-breaking. Each new unit can use a previous unit,
        # permitting representations of arbitrary depth rather than a menu.
        feature = min(values, key=lambda key: (-abs(values[key]), key))
        parent = len(self._units) - 1
        direction = 1.0 if error * values[feature] >= 0 else -1.0
        self._units.append({"feature": feature, "parent": parent, "direction": direction})
        activation = math.tanh(direction * values[feature] + (0.7 * activations[parent] if parent >= 0 else 0.0))
        candidate = copy.deepcopy(self._methods[self._selected])
        candidate["unit_weights"][str(len(self._units) - 1)] = 0.18 * error * activation
        # Inherit the current reference score, not the creation example's
        # retrospective score. The age gate prevents instant selection.
        candidate["loss"] = self._methods[self._selected]["loss"]
        candidate["age"] = 0
        self._methods.append(candidate)

    def stats(self) -> dict:
        return {"units": len(self._units), "features": len(self._features),
                "versions": len(self._methods), "switches": self._switches,
                "examples": self._examples, "selected": self._selected}

    def state(self) -> dict:
        """Return a detached, JSON-serializable representation of all state."""
        return {"grow": self.grow, "features": sorted(self._features),
                "units": copy.deepcopy(self._units), "methods": copy.deepcopy(self._methods),
                "selected": self._selected, "switches": self._switches,
                "examples": self._examples, "errors_since_growth": self._errors_since_growth}
