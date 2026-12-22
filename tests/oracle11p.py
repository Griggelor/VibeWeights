"""Independent, standard-library oracle for PT11P register worlds."""


def truth(episode, world):
    """Return the final outcome and first-guard labels for an episode."""
    assert world in ('classic', 'plus', 'scale')
    initial, actions, goal = episode
    assert isinstance(initial, dict) and initial and actions
    assert isinstance(goal, int)
    assert all(isinstance(v, int) for v in initial.values())
    writes = {name: [] for name in initial}

    def read(name, lagged=False):
        history = writes[name]
        if lagged:
            return history[-2] if len(history) >= 2 else initial[name]
        return history[-1] if history else initial[name]

    first = None
    for source, dest, threshold, sign, size in actions:
        assert source in initial and dest in initial and source != dest
        assert isinstance(threshold, int) and sign in (-1, 1)
        assert isinstance(size, int)
        source_value = read(source, world == 'plus')
        target_value = read(dest, world == 'scale')
        active = source_value >= threshold
        if first is None:
            first = int(active)
        if active:
            delta = sign * size
            if world == 'plus':
                delta += source_value - threshold
            elif world == 'scale':
                delta *= source_value - threshold
            target_value += delta
        writes[dest].append(target_value)
    return int(target_value >= goal), first


def _signature(episode):
    initial, actions, goal = episode
    return tuple(sorted(initial.items())), tuple(tuple(action) for action in actions), goal


def validate(train, panel, world):
    """Assert dataset sizes, labels, separation, balance and interventions."""
    assert len(train) == 32
    assert set(panel) == {'single', 'novel', 'flip', 'stable'}
    train_signatures = set()
    for episode, labels in train:
        assert len(episode[1]) == 1
        assert tuple(labels) == truth(episode, world)
        train_signatures.add(_signature(episode))

    def check(row):
        episode, labels = row
        labels = tuple(labels)
        assert labels == truth(episode, world)
        assert _signature(episode) not in train_signatures
        return episode, labels

    for kind in ('single', 'novel'):
        assert len(panel[kind]) == 64
        counts = [0, 0, 0, 0]
        for row in panel[kind]:
            episode, (a, b) = check(row)
            if kind == 'single':
                assert len(episode[1]) == 1
            counts[2 * a + b] += 1
        assert counts == [16] * 4

    for kind in ('flip', 'stable'):
        assert len(panel[kind]) == 32
        for left, right in panel[kind]:
            (initial, actions, goal), (a, b) = check(left)
            (initial2, actions2, goal2), (a2, b2) = check(right)
            assert initial == initial2 and goal == goal2
            assert len(actions) == len(actions2) and len(actions) > 0
            assert tuple(actions[0][:3]) == tuple(actions2[0][:3])
            assert actions[0][3] == -actions2[0][3]
            assert actions[0][4] == actions2[0][4]
            assert [tuple(x) for x in actions[1:]] == [tuple(x) for x in actions2[1:]]
            assert b == b2 == 1 and (a != a2) == (kind == 'flip')
    return True
