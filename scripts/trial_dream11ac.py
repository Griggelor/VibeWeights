"""PT11AC: frozen-route dream distillation with a reversible cold archive."""
import json
from time import perf_counter
import numpy as np
from lineage11ac import main, protected, require, memory_kib, encode, digest, compare
from trial_joint11ab import train, prepare, materials, build, teach, course, initial, sample, targets, Reader, predict
from vibeweights.development11ab import size
from vibeweights.dream11ac import propose, forward, select, losses
from vibeweights.lesson11ab import tokens


def check(seed, base, paths, state, data=None):
    # Input-only distillation, separate from all teacher-labeled panels.
    rng = np.random.default_rng([seed, 11611])
    def draw(key, split, n):
        return np.column_stack((sample(key, split, n), rng.normal(size=(n, 3))))
    fit = draw(f'ac/dream/{seed}/fit', 'stream', 192)
    proposal = propose(initial(base, fit), fit, paths)
    unique = {}
    for world, text, _ in course(seed):
        unique.setdefault(tokens(text)[-1], (world, text))
    reader = Reader(state)
    records = []
    for key in sorted(unique):
        world, text = unique[key]
        # Distinct stream/confirmation/application input keys; labels are never
        # consulted during distillation, pair selection, or question selection.
        chunks = [draw(f'ac/dream/{seed}/{key}/{name}', split, n) for name, split, n in
                  [('pool','stream',64), ('confirm','scale',8), ('later','boundary',64)]]
        x = np.vstack(chunks)
        records.append((key, world, text, x, int(reader.risk(text, len(paths)+2).round(12).argmin())))
    x = np.vstack([v[3] for v in records])
    h = initial(base, x)
    old = predict(h, x, paths)[1].reshape(len(records), 136, -1)
    new = forward(h, x, paths, proposal).reshape(len(records), 136, -1)
    # Fix all questions and choices before exposing any labels.
    probes = {}
    for n, (key, _, _, _, route) in enumerate(records):
        order = np.random.default_rng([seed, 11612, *key.encode()]).permutation(64)
        probes[key] = select(old[n, :64, route], new[n, :64, route], order)
    panels = {m: {'probe_lost':0, 'confirm_lost':0, 'later_lost':0, 'later_gained':0,
                  'old_hits':0, 'new_hits':0, 'loss_cases':[], 'gain_cases':[]} for m in ('sensitive','random')}
    for n, (key, world, text, x, route) in enumerate(records):
        y = targets(x, world)
        a, b = old[n,:,route], new[n,:,route]
        lost, gained = losses(a, b, y)
        for mode, result in panels.items():
            result['probe_lost'] += int(lost[probes[key][mode]].sum())
            result['confirm_lost'] += int(lost[64:72].sum())
            result['later_lost'] += int(lost[72:].sum())
            result['later_gained'] += int(gained[72:].sum())
            result['old_hits'] += int(((a[72:] >= .5) == y[72:]).sum())
            result['new_hits'] += int(((b[72:] >= .5) == y[72:]).sum())
            result['loss_cases'].extend(f'{key}:{i}' for i in np.flatnonzero(lost[72:]))
            result['gain_cases'].extend(f'{key}:{i}' for i in np.flatnonzero(gained[72:]))
    # Later PT11AB lessons are separately scored after the plan is fixed.
    lessons = []
    if data is not None:
        for j in range(136, 144):
            h1, x1, y1, text, _ = data[j]
            route = int(reader.risk(text, len(paths)+2).round(12).argmin())
            a = predict(h1[92:156], x1[92:156], paths)[1][:, route]
            b = forward(h1[92:156], x1[92:156], paths, proposal)[:, route]
            lost, gained = losses(a, b, y1[92:156])
            lessons.append(dict(lesson=j, route=route, old_hits=int(((a >= .5) == y1[92:156]).sum()),
                                new_hits=int(((b >= .5) == y1[92:156]).sum()),
                                lost=np.flatnonzero(lost).tolist(), gained=np.flatnonzero(gained).tolist()))
    original_bytes = size(paths)
    removed_bytes = size([paths[i] for i in proposal['pair']])
    shared_bytes = 8*(len(proposal['shared'])+len(proposal['heads']))
    candidate_bytes = original_bytes-removed_bytes+shared_bytes
    for mode, result in panels.items():
        result['accepted'] = bool(candidate_bytes < original_bytes and result['probe_lost'] == 0 and result['confirm_lost'] == 0)
        result['used_later_hits'] = result['new_hits'] if result['accepted'] else result['old_hits']
    return dict(proposal=proposal, question_digest=digest(probes), routes=[[r[0],r[4]] for r in records],
                panels=panels, parameter_bytes_original=original_bytes, parameter_bytes_candidate=candidate_bytes,
                shared_parameter_bytes=shared_bytes, later_lessons=lessons, archive_json_bytes=len(encode(paths).encode()),
                context_json_bytes=len(encode(state).encode()), records=len(records))


def run(seed, folder):
    start = perf_counter()
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = digest(base.state())
        data = dict(materials(seed, base))
        stock = build(seed, data, True)
        stream, events, saved, _ = stock
        reply, snapshot = teach(seed, stream, 'dream')
        paths = json.loads(saved[0])[2]
        state = json.loads(snapshot[0])[1]
        original = digest(paths)
        result = check(seed, base, paths, state, data)
        # Round-trip all inputs, including the learned language state.
        recovered = check(seed, base, json.loads(encode(paths)), json.loads(encode(state)), data)
        require(result == recovered and digest(paths) == original, 'restart or archive drift')
        first = next(e['j'] for e in events if e['added'])
        # Withdraw a real growth lesson and rebuild all dependent teaching and plan.
        revised = build(seed, data, True, omit=first)
        revised_reader = teach(seed, revised[0], 'dream')[1]
        prefix = build(seed, data, True, stop=first)
        suffix = build(seed, data, True, saved=prefix[2], omit=first)
        resumed = teach(seed, suffix[0], 'dream', saved=teach(seed, prefix[0], 'dream')[1])[1]
        require(suffix[2] == revised[2] and resumed == revised_reader, 'withdrawal replay')
        revised_paths = json.loads(revised[2][0])[2]
        revised_state = json.loads(revised_reader[0])[1]
        withdrawn = check(seed, base, revised_paths, revised_state, data)
        replay = check(seed, base, json.loads(encode(revised_paths)), json.loads(encode(revised_state)), data)
        require(withdrawn == replay and revised[2] != saved and digest(base.state()) == before, 'withdrawal drift')
        proof.update(restart=True, withdrawal=True, cold=True, removed=first,
                     withdrawal_changed_plan=digest(withdrawn['proposal']) != digest(result['proposal']),
                     withdrawal_changed_questions=withdrawn['question_digest'] != result['question_digest'])
        result['withdrawal'] = dict(proposal=withdrawn['proposal'], routes=withdrawn['routes'],
                                    question_digest=withdrawn['question_digest'], panels=withdrawn['panels'], later_lessons=withdrawn['later_lessons'])
        result.update(weights=saved[1], reader=reply['reader'])
        result['reader_context_bytes'] = reply['context_bytes']
    return dict(seed=seed, proof=proof, **result), dict(seconds=perf_counter()-start, peak_kib=memory_kib())


def contrasts(rows):
    return {f'{mode}/used_minus_original': compare(rows, lambda r:
            r['panels'][mode]['used_later_hits']-r['panels'][mode]['old_hits'])
            for mode in ('sensitive','random')}


if __name__ == '__main__':
    main(run, contrasts)
