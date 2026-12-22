"""Probe a pre-existing tie using unanswered offers. Isolated from live state."""
from collections import Counter

from .routes11o import execute
from .school10 import require


def probe(routes, offers, answer, order, *, active=True, count=2):
    """Only the score of a previously leading policy may change in this sandbox."""
    choices = list(order)
    require(sorted(order) == list(range(len(offers))) and 0 <= count <= len(offers),
            'invalid offer order')
    initial = routes.leaders
    wins = dict.fromkeys(initial, 0)
    calls = 0
    history = []
    for _ in range(count):
        leaders = [i for i in initial if wins[i] == max(wins.values())]
        def disagreement(index):
            nonlocal calls
            calls += len(leaders)
            votes = Counter(execute(routes.model, offers[index], i) for i in leaders)
            return len(leaders)**2 - sum(v*v for v in votes.values())
        chosen = max(choices, key=disagreement) if active and len(leaders) > 1 else choices[0]
        choices.remove(chosen)
        predictions = {i: execute(routes.model, offers[chosen], i) for i in initial}
        calls += len(initial)
        labels = answer(chosen)
        for i in initial:
            wins[i] += predictions[i] == labels
        history.append([chosen, list(labels)])
    leaders = [i for i in initial if wins[i] == max(wins.values())]
    return dict(selected=leaders[0], leaders=leaders, history=history, predictions=calls)
