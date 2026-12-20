"""Bounded diagnostic offspring for two unanswered, same-shaped questions.

Only a new 16-way local readout mutates. The stored parent, its facts and
the social journal are never made writable by a child. No production path.
"""
from hashlib import sha256
import json
import math

import torch

from .apprentice06l import understand
from .coalition import Cooperation
from .dialogue_learning import require
from .full_expert_mutation import mutate_tensor
from .induction06l import tokens
from .lesson_de import Lesson
from .lesson_weights import canonical
from .link_chat import UNKNOWN
from .link_de import parse
from .link_weights import KINDS
from .network06n import episode, population
from .peer06m import ClassroomPeer, _QUESTIONS, _receipt
from .perception06n import Sensor, bind, contrast
from .qwen3_fragments import _hash

CHANNELS = tuple((k, orientation) for k in KINDS[:8] for orientation in (0, 1))
SEEDS = range(128)


def perturb(seed):
    tensor, _ = mutate_tensor(torch.zeros(len(CHANNELS)), seed=0 if seed is None else seed,
                              rate=0. if seed is None else .05, zero_scale=1.)
    return tuple(tensor.tolist())


class BindingPeer(ClassroomPeer):
    """Independent parent snapshot plus a scalar detector feeding 16 outputs."""

    def __init__(self, owner, snapshot, parent_id, shape, evidence, seed, weights):
        self.parent_id = parent_id
        self.shape = Sensor((tuple(shape),)).patterns[0]
        self.evidence = tuple(evidence)
        self.seed = seed
        self.weights = tuple(weights)
        require(len(self.evidence) == 2 and len(set(self.evidence)) == 2
                and all(isinstance(s, str) and len(s) == 64 for s in self.evidence)
                and owner != parent_id and (seed is None or type(seed) is int and seed in SEEDS)
                and len(self.weights) == len(CHANNELS)
                and all(type(w) is float and math.isfinite(w) for w in self.weights)
                and self.weights == perturb(seed), "invalid PT06N offspring")
        super().__init__(owner, snapshot)

    def material(self):
        return dict(version="PT06N-1", owner=self.id, parent=self.parent_id,
                    profile=json.loads(self._profile.dumps()), shape=self.shape,
                    evidence=self.evidence, seed=self.seed, weights=self.weights)

    def _identity(self):
        return sha256(canonical(self.material())).hexdigest()

    def dumps(self):
        self.assert_live()
        return canonical(self.material())

    @classmethod
    def loads(cls, raw, expected):
        require(type(raw) is bytes and len(raw) <= 2_000_000 and
                sha256(raw).hexdigest() == expected, "PT06N material identity")
        row = json.loads(raw)
        peer = cls(row["owner"], canonical(row["profile"]) + b"\n", row["parent"],
                   row["shape"], row["evidence"], row["seed"], row["weights"])
        require(peer.dumps() == raw, "PT06N reconstructed material mismatch")
        return peer

    @property
    def channel(self):
        best = max(self.weights)
        return self.weights.index(best) if best > 0 and self.weights.count(best) == 1 else None

    def propose_text(self, question, limit):
        original = super().propose_text(question, limit)
        channel = self.channel
        if (channel is None or original["text"] != UNKNOWN or
                understand(self._profile.grammar, question).source != "unknown"):
            return original
        names = bind(self.shape, tokens(question))
        if names is None:
            return original
        kind, i = CHANNELS[channel]
        q = Lesson("ask", names[i], kind, names[1-i])
        text = _QUESTIONS[kind].format(key=q.key, world=q.world)
        require(parse(text) == q, "invalid offspring relay")
        return _receipt(text, question, limit)


def failure_pair(pop, session, parent, ids):
    """Bind the trigger to committed unsuccessful calls, never a supplied label."""
    require(len(ids) == len(set(ids)) == 2 and pop.cores.get(parent.id) is parent
            and type(parent) is ClassroomPeer, "distinct observations with live parent required")
    parent.assert_live()
    texts, evidence = [], []
    for uid in ids:
        row = pop.db.execute("SELECT receipt,receipt_sha FROM social_episodes_v1 "
                             "WHERE session=? AND episode=?", (session, uid)).fetchone()
        require(row is not None, "missing failure")
        receipt = json.loads(row[0])
        require(_hash(receipt) == row[1] and receipt["session"] == session and receipt["episode"] == uid
                and receipt["verified"] is False and receipt["released"] is None
                and parent.id in receipt["members"] and len(receipt["members"]) == 2
                and not receipt["updates"]
                and all(t == UNKNOWN for t in receipt["candidate"])
                and understand(parent._profile.grammar, receipt["payload"]).source == "unknown",
                "unconfirmed failure")
        texts.append(receipt["payload"])
        evidence.append(row[1])
    return contrast(*texts), tuple(evidence), tuple(texts)


def compete(pop, sensor, session, parent, partner, ids, judges, validation, *, owner="offspring"):
    """Generate before scoring. The verifier is visible to the environment only.

    Equal argmax channels are behaviorally identical on every input. Evaluate
    their first representative in an isolated two-party environment.
    """
    shape, evidence, texts = failure_pair(pop, session, parent, ids)
    require(len(judges) == len(validation) == 2 and pop.cores.get(partner.id) is partner
            and partner.id != parent.id and owner not in pop.cores
            and len({tokens(t) for t in texts + tuple(t for t, _ in validation)}) == 4,
            "disjoint verification required")
    partner.assert_live()
    snapshot = parent._profile.dumps()
    trial = tuple(zip(texts, judges, strict=True))
    options = {}
    counts = {}
    for seed in (None, *SEEDS):
        weights = perturb(seed)
        best = max(weights)
        channel = weights.index(best) if best > 0 and weights.count(best) == 1 else None
        counts[channel] = counts.get(channel, 0) + 1
        options.setdefault(channel, (seed, weights))

    def measure(peer, rows):
        store = Cooperation()
        try:
            cohort = population(store, [peer, partner], sensor)
            results = [episode(cohort, sensor, "exam", f"q-{i}", text, judge, all_active=True)
                       for i, (text, judge) in enumerate(rows)]
            require(all(r["core_calls"] == 6 for r in results), "mismatched evaluation budget")
            return [r["verified"] for r in results]
        finally:
            store.close()

    report = dict(evidence=evidence, shape=shape, parent=parent.artifact_sha256,
                  seeds=len(SEEDS), trials=[], decision="ambiguous-or-unresolved")
    eligible = []
    for channel, (seed, weights) in options.items():
        child = BindingPeer(owner, snapshot, parent.id, shape, evidence, seed, weights)
        passed = measure(child, trial)
        report["trials"].append(dict(channel=channel, seed=seed, copies=counts[channel],
                                     correct=passed, identity=child.artifact_sha256))
        if all(passed):
            eligible.append(child)
    require(parent._profile.dumps() == snapshot and not pop.db.in_transaction, "parent changed")
    if set(options) != {None, *range(len(CHANNELS))}:
        report["decision"] = "incomplete-coverage"
        return None, report
    if len(eligible) != 1 or eligible[0].channel is None:
        return None, report
    winner = eligible[0]
    report["validation"] = measure(winner, validation)
    if not all(report["validation"]):
        report["decision"] = "failed-validation"
        return None, report
    report.update(decision="experimental-candidate", selected=winner.artifact_sha256,
                  channel=winner.channel, seed=winner.seed, bytes=len(winner.dumps()))
    return winner, report
