"""Bounded PT06N social experiment. No automatic answer release."""
from itertools import combinations
import random

from .dialogue_learning import require
from .social_learning import SELF_THRESHOLD, SocialPopulation
from .social_native_text import POLICY

BASE = dict(max_members=2, max_native_calls=6, max_output_tokens=192,
            max_total_output_tokens=1152)
EXCHANGE = dict(BASE, exchange_rounds=1, causal_social_credit=1, local_reception=1)


def population(store, peers, sensor):
    return SocialPopulation(store, peers, width=sensor.width, credit_policy=POLICY,
                            impulse_source_sha256=sensor.identity)


def pair_seeds(owners, start=0):
    """One seed per uniformly drawn unordered pair. No reward or task input."""
    ids = sorted(owners)
    if not 2 <= len(ids) <= 4 or len(set(ids)) != len(ids):
        raise ValueError("Two to four owners required")
    unseen = set(combinations(ids, 2))
    result = []
    for seed in range(start, start + 512):
        pair = tuple(sorted(random.Random(seed).sample(ids, 2)))
        if pair in unseen:
            unseen.remove(pair)
            result.append(seed)
        if not unseen:
            return tuple(result)
    raise RuntimeError("Incomplete exploration")


def episode(pop, sensor, session, uid, text, judge, *, learn=False, exchange=True,
            control_impulse=None, **options):
    require(pop.impulse_source_sha256 == sensor.identity, "wrong sensory basis")
    x = sensor.impulse(text)
    if control_impulse is not None:
        require(not learn, "frozen intervention required")
        x = control_impulse
    require(not learn or x[-1] == 0., "unsupported teaching context")
    receipt = pop.run(session, uid, x, text, judge, oracle_id="pt06n-sole-answer-v1",
                      member_budget=2, learn=learn, text_budget=EXCHANGE if exchange else BASE, **options)
    require(not receipt["historical"] and receipt["released"] is None, "fresh diagnostic only")
    if not learn:
        require(not receipt["updates"] and not receipt["native_text"].get(
            "reception", {}).get("updates"), "unexpected training")
    return receipt


def rehearse(pop, sensor, rows, *, session, control, seed=0):
    """Explore with frozen heads. Rehearse the first verified example once.

    No owner/routing labels. Both learning and control sessions receive
    exactly the same selected seeds. Abandon if participation has changed.
    """
    attempts = []
    seeds = pair_seeds(pop.cores, seed)
    for i, (text, judge) in enumerate(rows):
        # shots sample only inactive peers. Protect both arms *before*
        # replay against a previously self-activated participant.
        x = sensor.impulse(text)
        require(not x[-1] and session != control, "fresh supported arms required")
        coordinate = x.index(1.)
        for arm in (session, control):
            require(all(float(pop._head(arm, k, "")[0][coordinate]) <= SELF_THRESHOLD
                        for k in pop.cores), "rehearsal needs inactive participants")
        trials = []
        for j, draw in enumerate(seeds):
            r = episode(pop, sensor, control, f"explore-{i}-{j}", text, judge,
                        shots=2, seed=draw, recall=False)
            trials.append(dict(seed=draw, members=r["members"], calls=r["core_calls"],
                               ok=r["verified"]))
            if r["verified"]:
                break
        if not trials[-1]["ok"]:
            raise ValueError("No verifiable team")
        for arm, update in ((control, False), (session, True)):
            result = episode(pop, sensor, arm, f"rehearse-{i}", text, judge,
                             learn=update, shots=2, recall=False, seed=draw)
            require(result["verified"] and result["members"] == trials[-1]["members"]
                    and result["core_calls"] == r["core_calls"] == 6,
                    "changed rehearsal")
        attempts.append(dict(trials=trials, update_calls=result["core_calls"],
                             updates=result["updates"]))
    return attempts
