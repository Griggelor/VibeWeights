"""Paired laboratory trial. No current answers enter any policy choice."""
from pathlib import Path
from random import Random

import numpy as np
from vibeweights.peers11kx import Panel, estimates, best, identity
from vibeweights.portable11jo import predict

if __package__:
    from . import holdout11ks as ks
else:
    import holdout11ks as ks

kr = ks.kr
kl = kr.kl
HISTORY = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/lease11kk/kr.json'
POLICIES = ('social', 'age_social', 'swapped', 'pure', 'kr', 'age', *kr.METHODS)
MODES = ('all', 'half', 'none')
PRICES = (1, 4)


def prepare(state, bank, frozen, advice, wrong):
    x = kr.prepare(state.lessons, state, bank)
    baseline, age = [estimates(frozen[name], x) for name in ('learned', 'age')]
    variants = [advice.adjust(baseline), advice.adjust(age), wrong.adjust(baseline),
                advice.direct(age), baseline, age]
    picks = []
    for price in PRICES:
        choices = [best(v, price) for v in variants]
        if choices[-2:] != [frozen[k].choose([x], price)[0] for k in ('learned', 'age')]:
            raise ArithmeticError('different base forecast')
        picks.extend([*choices, *range(len(kr.METHODS))])
    return age, picks


def evaluate(state, bank, model, batch, picks):
    # In a tied complete assignment, tie order must follow the JV identity.
    bank = bank[sorted(range(len(bank)),key=lambda i:bank[i].astype('<i4').tobytes())]

    def execute(i):
        head = kr.compile_one(kr.METHODS[i], state.lessons, state, bank, model)
        return kl.jo.stamp(head), predict(batch, head)[0]

    # Execute both selected deployments first. Rebuild all eight for audit/feedback.
    active = [execute(i) for i in picks[::len(POLICIES)]]
    audit = [execute(i) for i in range(len(kr.METHODS))]
    for (stamp, y), i in zip(active, picks[::len(POLICIES)], strict=True):
        if (stamp != audit[i][0] or not np.array_equal(y, audit[i][1])
                or not np.array_equal(kr.compile_one(kr.METHODS[i], state.lessons, state,
                                                     None, model), state.own)):
            raise ArithmeticError('deployment or withdrawal mismatch')
    answers = np.stack([y for _, y in audit])
    hit = answers == np.arange(len(state.own)).repeat(2)
    effects = np.stack(((hit & ~hit[0]).sum(axis=1), (~hit & hit[0]).sum(axis=1)), axis=1)
    return dict(heads=[stamp for stamp, _ in audit], own=int(hit[0].sum()),
                effects=effects.tolist()), hit[picks], hit[0]


def overlap(correct, local):
    matrices = np.stack(correct)
    if matrices.shape != (3, len(PRICES)*len(POLICIES), len(local)) or local.dtype != bool:
        raise ValueError('incomplete overlap')
    times = matrices.sum(axis=0)
    return [[int(((counts == k) & ~local).sum()) for k in (1,2,3)] +
            [int(((counts == 3-k) & local).sum()) for k in (1,2,3)] for counts in times]


def family(f, banks, streams, frozen, model):
    if (len(banks) != len(MODES) or streams.shape != (4,8,10,2048)
            or len(set(map(identity, banks))) != len(banks)):
        raise ValueError('unexpected family structure')
    # Validate partition membership outside the decision path. Neither identity
    # nor features of later questions are passed to the learner.
    if len({x.astype('<i2').tobytes() for x in streams.reshape(-1,2048)}) != 320:
        raise ValueError('repeated local case')
    panel = Panel(lessons=4, questions=16)
    rows, counts = [], []
    for s, stream in enumerate(streams):
        # The allocator guarantees disjoint inputs. Content tags also join aliases
        # of identical initial lessons, even under a permutation of its examples.
        origins = frozenset(kl.jo.digest(x.astype('<i2').tobytes()) for x in stream[:, :2].reshape(-1,2048))
        if len(origins) != 16:
            raise ValueError('repeated local case')
        advice = [panel.advice(bank, before=s+1, origins=origins) for bank in banks]
        if any(a.count != s for a in advice):
            raise ValueError('dependent schools')
        pending = [[] for _ in banks]
        for t in range(4):
            n = 2+2*t
            state = kl.jy.Local.fit(stream[:, :n])
            plans = [prepare(state, b, frozen, advice[i], advice[(i+1) % len(banks)])
                     for i,b in enumerate(banks)]
            batch = stream[:, n:n+2].reshape(-1,2048)
            correct, local = [], None
            for i, (age, picks) in enumerate(plans):
                bank = banks[i]
                row, decisions, own = evaluate(state, bank, model, batch, picks)
                if local is not None and not np.array_equal(local, own):
                    raise ArithmeticError('different own forecasts')
                local = own
                rows.append(dict(f=f, s=s, t=t, mode=MODES[i], key=identity(bank),
                                 peers=advice[i].count, picks=picks, **row))
                correct.append(decisions)
                pending[i].append((row['effects'], age))
            counts.append(dict(f=f, s=s, t=t, counts=overlap(correct, local)))
        for bank, reports in zip(banks, pending, strict=True):
            effects, age = zip(*reports, strict=True)
            panel.close(bank, tick=s+1, origins=origins, effects=np.array(effects), age=np.stack(age))
    return rows, counts


def offers(native, foreign, seed):
    order = Random(seed).sample(range(8),8)
    a, b = [kl.teach(block)[order] for block in (native, foreign)]
    return [a, np.vstack((a[:4], b[4:])), b]


def run(manifest, native, other, *, development):
    if type(development) is not bool:
        raise ValueError('choose one study')
    if development:
        sizes = (16,36,10)
    else:
        sizes = (9,48,8)
    groups, width, guest = sizes
    if native.shape != (groups,8,width,2048) or other.shape != (groups,8,guest,2048):
        raise ValueError('incomplete reservation')
    selectors = ks.policies(HISTORY.read_bytes())
    model = kl.kd.load(kl.kd.ARCHIVE/'kd_fit.json')
    rows, overlap_rows, keys = [], [], set()
    for f in range(4 if development else 9):
        if development:
            j = f*4
            banks = offers(native[j,:,:10], other[j], f'ks-{28300+j}')
            streams = native[j:j+4,:,10:20]
        else:
            banks = offers(native[f,:,:8], other[f], f'ky-{f}')
            streams = np.stack(np.split(native[f,:,8:], 4, axis=1))
        if keys.intersection(map(identity,banks)):
            raise ValueError('reused source')
        keys.update(map(identity,banks))
        result, histogram = family(f, banks, streams, selectors, model)
        rows.extend(result)
        overlap_rows.extend(histogram)
    return dict(schema='vw-peers-dev-1' if development else 'vw-peers-1', published=0,
                kr=ks.KR, data=manifest, rows=rows, overlap=overlap_rows)
