"""Independent semantic oracle for PT11O generated register tasks."""
import re

REG = r"(?P<r>Rot|Blau|Grün|Gelb)"
_STAND = re.compile(r"Stand (Rot|Blau|Grün|Gelb) (\d+)\.")
_ACTION = re.compile(r"Falls (Rot|Blau|Grün|Gelb) ab (\d+), ([a-zäöüß]+) (Rot|Blau|Grün|Gelb) um (\d+)\.")
_QUERY = re.compile(r"Ziel (Rot|Blau|Grün|Gelb) mindestens (\d+)\.")
_ALT_Q = re.compile(r"Mindestens (\d+) Ziel (Rot|Blau|Grün|Gelb)\.")
_ALT_ST = re.compile(r"(\d+) Stand (Rot|Blau|Grün|Gelb)\.")
_ALT_A = re.compile(r"Ab (\d+) falls (Rot|Blau|Grün|Gelb), um (\d+) ([a-zäöüß]+) (Rot|Blau|Grün|Gelb)\.")


def parse(text):
    raw = text.split('. ')
    if not raw[-1].endswith('.'):
        return None
    clauses = [x if x.endswith('.') else x + '.' for x in raw]
    if clauses[0].startswith('Mindestens '):
        q = _ALT_Q.fullmatch(clauses[0])
        ss = [_ALT_ST.fullmatch(x) for x in clauses[1:4]]
        aa = [_ALT_A.fullmatch(x) for x in clauses[4:]]
        if not q or len(ss) != 3 or any(x is None for x in ss) or any(x is None for x in aa): return None
        stands = [(x[2], int(x[1])) for x in ss]
        events = [(x[2], int(x[1]), x[4], int(x[3]), x[5]) for x in aa]
        target, goal = q[2], int(q[1])
    else:
        q = _QUERY.fullmatch(clauses[-1])
        ss = [_STAND.fullmatch(x) for x in clauses[:3]]
        aa = [_ACTION.fullmatch(x) for x in clauses[3:-1]]
        if not q or len(ss) != 3 or any(x is None for x in ss) or any(x is None for x in aa): return None
        stands = [(x[1], int(x[2])) for x in ss]
        events = [(x[1], int(x[2]), x[3], int(x[5]), x[4]) for x in aa]
        target, goal = q[1], int(q[2])
    if not events or len({r for r, _ in stands}) != 3: return None
    initial = dict(stands)
    if any(s not in initial or t not in initial for s, _, _, _, t in events) or target not in initial: return None
    return initial, events, target, goal


def solve(text, meanings):
    parsed = parse(text)
    if parsed is None: raise AssertionError(f'malformed task: {text}')
    state, events, target, goal = parsed
    first = int(state[events[0][0]] >= events[0][1])
    for source, threshold, verb, size, dest in events:
        if verb not in meanings or meanings[verb] not in (-1, 1): raise AssertionError(f'unknown verb: {verb}')
        if state[source] >= threshold: state[dest] += meanings[verb] * size
    return int(state[target] >= goal), first


def signature(text):
    state, events, target, goal = parse(text)
    # Canonicalize names by first appearance in the event sequence, independent
    # of the order in which the initial values are stated.
    order = []
    for source, _, _, _, dest in events:
        for name in (source, dest):
            if name not in order: order.append(name)
    for name in state:
        if name not in order: order.append(name)
    names = {name: i for i, name in enumerate(order)}
    return (tuple(state[n] for n in order), tuple((names[s], th, size, names[t]) for s, th, _, size, t in events), names[target], goal)


def verify(training, panels, meanings):
    assert len(training) == 4 and all(len(p) == 96 for p in training)
    expected = (( (0, 1), ), ((0, 1),), ((0, 1), (1, 2)), ((0, 1), (1, 2)))
    train_sigs = set()
    for phase, rows in enumerate(training):
        labels = [0, 0, 0, 0]
        for text, a, b in rows:
            assert solve(text, meanings) == (a, b)
            state, events, _, _ = parse(text)
            ids = {n:i for i,n in enumerate(state)}
            assert tuple((ids[s], ids[t]) for s,_,_,_,t in events) == expected[phase]
            labels[2*a+b] += 1
            sig = signature(text); assert sig not in train_sigs
            train_sigs.add(sig)
        assert labels == [24]*4
    for kind, count in (('single',64),('chain',64),('cycle',64),('merge',64),('alternate',64)):
        rows = panels[kind]; assert len(rows) == count
        expected_top = {'single':((0,1),), 'chain':((0,1),(1,2)), 'cycle':((0,1),(1,0),(0,2)), 'merge':((0,1),(0,1),(1,2))}.get(kind)
        labels=[0]*4
        for text,a,b in rows:
            assert solve(text,meanings)==(a,b)
            if expected_top:
                state, events, _, _=parse(text); ids={n:i for i,n in enumerate(state)}
                assert tuple((ids[s],ids[t]) for s,_,_,_,t in events)==expected_top
            labels[2*a+b]+=1
            assert signature(text) not in train_sigs
        assert labels==[16]*4
    assert {signature(x[0]) for x in panels['cycle']} == {signature(x[0]) for x in panels['alternate']}
    for x,y in zip(panels['cycle'],panels['alternate']):
        assert parse(x[0]) == parse(y[0]) and x[1:] == y[1:]
    for kind, flips in (('flip',True),('stable',False)):
        pairs=panels[kind]; assert len(pairs)==32
        labels=[0,0]
        for (t,a,b),(u,c,d) in pairs:
            assert solve(t,meanings)==(a,b) and solve(u,meanings)==(c,d)
            assert b==d==1 and (a!=c)==flips
            p,q=parse(t),parse(u)
            assert p[0]==q[0] and p[2:]==q[2:] and len(p[1])==len(q[1])==3
            assert p[1][0][:2]+p[1][0][3:]==q[1][0][:2]+q[1][0][3:]
            assert p[1][0][2]!=q[1][0][2]
            assert meanings[p[1][0][2]] == -meanings[q[1][0][2]]
            assert signature(t) not in train_sigs and signature(u) not in train_sigs
            assert all(i==j for i,j in zip(p[1][1:],q[1][1:]))
            labels[a]+=1
        assert labels==[16,16]
    return True


if __name__ == '__main__':
    # The broad seed sweep is deliberately opt-in; the pilot is the safe default.
    import argparse
    import sys
    from pathlib import Path
    if not __debug__:
        raise SystemExit('oracle must run without python -O')
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
    from tasks11o import training as make_training, panels as make_panels
    from vibeweights.curriculum11n import vocabulary
    parser = argparse.ArgumentParser()
    parser.add_argument('--full', action='store_true', help='run the 32-seed sweep')
    args = parser.parse_args()
    seeds = range(1801, 1817) if args.full else (1790,)
    if args.full:
        seeds = list(seeds) + list(range(1821, 1837))
    for i, seed in enumerate(seeds):
        meaning_seed = 1701 + i % 16
        meanings = vocabulary(meaning_seed)
        verify(make_training(seed, meanings), make_panels(seed, meanings), meanings)
    print(f'PT11O oracle passed for {len(seeds)} seed(s)')

