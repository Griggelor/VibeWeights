"""PT09C: infer rules in an isolated binary toy world.

Only supplied observations and candidate interventions enter inference or choice.
The oracle and the held-out transfer intervention belong to the trial, not here.
"""
from dataclasses import dataclass
from random import Random

from .questions09 import Hypothesis, information_gain, predict, update


@dataclass(frozen=True)
class Rule:
    name: str
    operation: str
    features: tuple

    def apply(self, case):
        if len(case) != 3 or any(v not in (0, 1) for v in case):
            raise ValueError("a case must contain three binary features")
        values = [case[i] for i in self.features]
        if self.operation == "feature":
            return values[0]
        if self.operation == "and":
            return int(all(values))
        if self.operation == "or":
            return int(any(values))
        raise ValueError("unknown operation")


def rule_space():
    """The deliberately limited, preregistered language of candidate rules."""
    return (Rule("feature0", "feature", (0,)), Rule("feature1", "feature", (1,)),
            Rule("feature2", "feature", (2,)), Rule("and01", "and", (0, 1)),
            Rule("or01", "or", (0, 1)))


def infer(observations):
    """Return every rule consistent with all available observations.

    Missing evidence is ignored, while incompatible observations produce no rules.
    No truth, hidden mechanism or later transfer case is consulted.
    """
    observations = tuple(observations)
    for case, value in observations:
        if value not in (0, 1, None):
            raise ValueError("observation must be binary or missing")
        # Validate even when the observation is missing.
        rule_space()[0].apply(case)
    return tuple(rule for rule in rule_space()
                 if all(value is None or rule.apply(case) == value
                        for case, value in observations))


def models(rules, interventions):
    """Build equal-prior explicit predictive models from inferred rules."""
    if not rules:
        return ()
    interventions = tuple(interventions)
    return tuple(Hypothesis(rule.name, 1 / len(rules),
                            {case: {str(rule.apply(case)): 1.0} for case in interventions})
                 for rule in rules)


def choose(rules, candidates, strategy, rng=None):
    """Choose only an informative question and separately report search costs.

    Eligibility requires a full gain calculation for every candidate. Comparison
    cost counts the eligible entries inspected by the strategy, not CPU time.
    """
    candidates = tuple(candidates)
    if len(set(candidates)) != len(candidates):
        raise ValueError("duplicate candidates")
    if strategy not in ("fixed", "random", "information"):
        raise ValueError("unknown strategy")
    if strategy == "random" and not isinstance(rng, Random):
        raise ValueError("random strategy needs an explicit RNG")
    if not rules or not candidates:
        return None, {"eligibility_evaluations": 0, "selection_evaluations": 0}
    hs = models(rules, candidates)
    gains = [(case, information_gain(hs, case)) for case in candidates]
    eligible = [(case, gain) for case, gain in gains if gain > 1e-12]
    cost = {"eligibility_evaluations": len(gains), "selection_evaluations": 0}
    if not eligible:
        return None, cost
    if strategy == "fixed":
        choice = eligible[0]
        cost["selection_evaluations"] = 1
    elif strategy == "random":
        choice = rng.choice(eligible)
        cost["selection_evaluations"] = 1
    else:
        choice = max(eligible, key=lambda pair: pair[1])
        cost["selection_evaluations"] = len(eligible)
    return choice[0], cost


def revise(rules, case, observation):
    """Return posterior and status; missing or impossible replies force abstention."""
    if case is None or observation is None:
        return None, "missing"
    if not rules:
        return None, "conflict"
    return update(models(rules, [case]), case, str(observation))


def transfer(rules, posterior, case, threshold=.95):
    """Produce a thresholded prediction; no answer after missing/conflict."""
    if posterior is None or not rules:
        return None, None
    answer, confidence = predict(models(rules, [case]), posterior, case, threshold)
    return (None if answer is None else int(answer)), confidence


def run_session(observations, candidates, strategy, observe, transfer_case, seed):
    """Run one isolated session with a separately supplied response callable.

    ``observe(case)`` is called at most once and must return 0, 1, None, or
    an incompatible response. No hidden truth or scoring is passed to the learner.
    """
    rules = infer(observations)
    question, cost = choose(rules, candidates, strategy, Random(seed))
    if question is None:
        return {"rules": tuple(rule.name for rule in rules), "question": None,
                "response": None, "status": "no_informative_question" if rules else "conflict",
                "answer": None, "confidence": None, "observations_requested": 0, **cost}
    response = observe(question)
    posterior, status = revise(rules, question, response)
    answer, confidence = transfer(rules, posterior, transfer_case)
    return {"rules": tuple(rule.name for rule in rules), "question": question,
            "response": response, "status": status, "answer": answer,
            "confidence": confidence, "observations_requested": 1, **cost}
