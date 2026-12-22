"""Paired rediscovery and sealed PT11AF retention under private lessons."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np

from lineage11af import prepare_line
from teach11af import (FRESH, TURNS, COUNT, TARGETS, read, initial, sealed, train, text,
                       restore, digest, encode, require, extend, paid, draw, tokens)
from diagnose11af import DATA
from exam11af import panel, choices, GROUPS
from retention11ae import audit
from vibeweights.recall11af import Reader, observe, estimate, pick
from vibeweights.school11ag import School
from vibeweights.events11ag import zeitmerkmale
from events11ag import szene, fortsetzung

SEEDS = FRESH[:4] + FRESH[16:20]
OUT = DATA/'perception11ag'


def reference(seed):
    i = FRESH.index(seed)
    return json.loads((DATA/'recall11af'/f'course{i//4}.json').read_text())[i % 4]


def recover(t, old_book, book, tasks):
    """Same 48 teacher replies for each arm. No held-out labels until both choices."""
    result = []
    for k in tasks:
        prompt = text(t, k)
        key = tokens(prompt)[2]
        x, old, y = draw(t, k, 272, f'ag/verify/{k}', True)
        reply, ids = paid(y)
        sample = list(range(64, 80))+list(range(240, 272))
        observed = reply(sample)
        require(len(ids) == 48, 'wrong price')
        p = extend(x[sample], old[sample], book['state']['paths'])
        width = old.shape[1]+len(old_book['state']['paths'])
        require(np.array_equal(p[:, :width], extend(x[sample], old[sample], old_book['state']['paths'])),
                'route prefix changed')
        before = old_book['full'][key]
        selected = []
        for n in (width, p.shape[1]):
            memory = {key:before}
            observe(memory, prompt, p[:, :n], observed)
            selected.append(pick(estimate(memory[key], n)))
        x, old, y = draw(t, k, 128, f'ag/unseen/{k}')
        tests = extend(x, old, book['state']['paths'])
        a, b = ((tests[:, i] >= .5) == y for i in selected)
        result.append(dict(task=k, width=width, final=p.shape[1], routes=selected, paid=len(ids),
                           fixed=int(a.sum()), open=int(b.sum()), later=selected[1] >= width,
                           gains=int((~a & b).sum()), losses=int((a & ~b).sum())))
    return result


def text_probe(t, book, x, old):
    state = book['state']
    reader = Reader(state['reader'])
    p = extend(x, old, state['paths'])
    def query(prompt):
        return {name:p[:, i] >= .5 for name, i in choices(book, reader, prompt, p.shape[1]).items()}
    return query


def test_line(seed, folder, extra=None):
    ref = reference(seed)
    target = folder/str(seed)
    with sealed(seed, folder, ref['lineage']) as (live, _, _, _, proof):
        t, _, origin = initial(seed, live)
        require(ref['origin'] == origin, 'parent mismatch')
        source = read(target, [seed, 'broad', COUNT, origin], ref['seal'])
        frozen = digest(source)
        def checkpoint(turn):
            return restore(target, turn, ref['seals'][TURNS.index(turn)])
        first, prior, book = checkpoint(0), checkpoint(480), checkpoint(TURNS[-1])
        x, old, labels, *_ = panel(t)
        reader = text_probe(t, book, x, old)
        original = {k:reader(text(t, k)) for k in labels}
        if extra is not None:
            return extra(t, book, original, reader)
        school = School(reader)
        clips, times = szene(seed+40000)
        z = np.stack([zeitmerkmale(c, times) for c in clips])
        goals = np.stack([fortsetzung(j) for j in range(4)])
        cue = text(t, 36)  # deliberate collision with a revised text
        school.teach('one', cue, z, goals)
        raw = school.query(cue, z)
        school.teach('mistake', cue, z, -goals)
        require(not np.array_equal(raw, school.query(cue, z)), 'ineffective conflict')
        school = School(text_probe(t, checkpoint(TURNS[-1]), x, old), school.save())
        school.withdraw('mistake')
        require(np.array_equal(raw, school.query(cue, z)), 'private withdrawal drift')
        counts = {}
        for group, tasks in dict(GROUPS, targets=TARGETS).items():
            hits = {}
            for k in tasks:
                after = school.query(text(t, k))
                for method, v in after.items():
                    require(np.array_equal(v, original[k][method]), 'changed text response')
                    hits[method] = hits.get(method, 0) + int((v == labels[k]).sum())
            counts[group] = hits
        require(counts['revised'] == ref['curve'][-1]['groups']['revised']['hits'], 'revision drift')
        checks = audit(t, source['state'], book['state'], source['origins'])
        routes = {g:checks[g] for g in ('rare', 'dependent')}
        require(routes == ref['safety'][str(TURNS[-1])] and all(
            not r['missing'] and not r['changed'] for r in routes.values()), 'dependent path drift')
        new = recover(t, first, book, TARGETS)
        revised = recover(t, prior, book, range(36, 40))
        require(frozen == digest(source) and digest(encode(book)) == ref['seals'][-1] and
                digest([t.base.state(), t.stock]) == ref['frozen'], 'write into parent')
    require(proof == ref['proof'], 'protection drift')
    return dict(seed=seed, text=len(labels)*len(x), results=counts, routes=routes,
                restart=True, withdrawal=True, protection=proof, targets=new, revised=revised)


def run(seed, cache):
    if cache:
        return test_line(seed, Path(cache))
    with TemporaryDirectory() as name:
        folder = Path(name)
        prepare_line(seed, folder)
        train(seed, folder)
        return test_line(seed, folder)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--cache')
    p.add_argument('--shard', type=int, choices=range(4))
    p.add_argument('--save', action='store_true')
    args = p.parse_args()
    seeds = SEEDS if args.shard is None else SEEDS[args.shard::4]
    with ProcessPoolExecutor(min(4, len(seeds))) as pool:
        for row in pool.map(partial(run, cache=args.cache), seeds):
            path = OUT/f"line{row['seed']}.json"
            if args.save:
                path.write_text(encode(row)+'\n')
            else:
                require(json.loads(path.read_text()) == row, 'archive drift')
            print('checked', row['seed'], digest(row), flush=True)
