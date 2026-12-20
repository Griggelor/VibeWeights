"""PT06R: bounded, frozen exhaustion before proposing an experimental child.

This is an isolated review experiment; it neither admits nor releases a child.
"""
from itertools import combinations
import random

from .apprentice06l import understand
from .birth06n import compete
from .dialogue_learning import require
from .environment import identifier
from .link_chat import UNKNOWN
from .network06n import episode, pair_seeds
from .peer06m import ClassroomPeer
from .perception06n import Sensor, contrast


def propose(pop, sensor, session, observations, validation, *, parent, partner,
            owner="offspring"):
    """Exhaust every existing pair on both observations, then optionally compete.

    observations and validation each contain two (question, independent judge)
    pairs. Require an unused coordinate in a trusted experiment session.
    Returns (candidate or None, review report); a candidate is not admitted.
    """
    identifier(session)
    identifier(owner)
    peers = pop.cores
    require(2 <= len(peers) <= 3 and all(type(p) is ClassroomPeer for p in peers.values())
            and parent in peers and partner in peers and parent != partner
            and owner not in peers and not pop.db.in_transaction,
            "two or three existing classroom peers and room for one child required")
    require(len(observations) == len(validation) == 2, "two observations and validations required")
    texts = tuple(text for text, _ in observations)
    shape = contrast(*texts)
    require(all(callable(judge) for _, judge in tuple(observations) + tuple(validation)),
            "independent judges required")
    require(type(sensor) is Sensor and pop.impulse_source_sha256 == sensor.identity, "wrong sensor")
    impulses = [sensor.impulse(text) for text in texts]
    require(impulses[0] == impulses[1] and impulses[0][-1] == 0., "one supported channel required")
    coordinate = impulses[0].index(1.)
    require(sensor.patterns[coordinate] == shape, "mismatched contrast")
    prefix = f"gap-{coordinate}-"
    for peer in peers.values():
        peer.assert_live()
        require(all(float(pop._head(session, peer.id, other)[0][coordinate]) == 0.
                    for other in [""] + sorted(set(peers) - {peer.id})), "cold channel required")
    report = dict(decision="existing-ability", pairs=[], core_calls=0, episodes=0)
    known = any(understand(peer._profile.grammar, text).source != "unknown"
                for peer in peers.values() for text in texts)
    seeds = pair_seeds(peers)
    expected = set(combinations(sorted(peers), 2))
    draws = {tuple(sorted(random.Random(seed).sample(sorted(peers), 2))): seed for seed in seeds}
    require(set(draws) == expected, "incomplete pair coverage")
    parent_pair = tuple(sorted((parent, partner)))
    parent_ids = []
    clean = True
    for number, pair in enumerate(sorted(expected)):
        for i, (text, judge) in enumerate(observations):
            uid = f"{prefix}{number}-{i}"
            result = episode(pop, sensor, session, uid, text, judge, shots=2,
                             seed=draws[pair], recall=False)
            require(tuple(result["members"]) == pair and result["core_calls"] == 6
                    and not result["self_activated"], "invalid controlled pair")
            report["episodes"] += 1
            report["core_calls"] += result["core_calls"]
            report["pairs"].append(dict(members=pair, observation=i, verified=result["verified"],
                                        candidate=result["candidate"], calls=result["core_calls"]))
            clean &= not result["verified"] and all(t == UNKNOWN for t in result["candidate"])
            if pair == parent_pair:
                parent_ids.append(uid)
    if not clean or known:
        return None, report
    child, competition = compete(pop, sensor, session, peers[parent], peers[partner],
                                 tuple(parent_ids), [j for _, j in observations], validation,
                                 owner=owner)
    report.update(decision=competition["decision"], competition=competition, shape=shape)
    return child, report
