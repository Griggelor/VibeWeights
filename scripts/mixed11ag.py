"""Private cross-subject pilot after reproducing the photographic and protection gates."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import numpy as np

from photo11ag import samples, encoder, run as photos, COUNTS
from retention11ag import (reference, text_probe, prepare_line, train, SEEDS, OUT, test_line,
                           panel, initial, sealed, TURNS, restore, require, digest, text, encode)
from events11ag import szene
from transfer11ag import cases
from vibeweights.events11ag import zeitmerkmale
from vibeweights.evidence11ag import EvidenceLedger
from vibeweights.graph11ag import follow
from vibeweights.school11ag import School

PHOTO = 'Welche Blume sehe ich?'
VIDEO = 'Welche Bewegung folgt?'
COMMANDS = {PHOTO: ('Rosen und Tulpen auf eins', 'Rosen und Tulpen auf null'),
            VIDEO: ('Rechts auf eins', 'Rechts auf null')}
BRANCH = {PHOTO: np.array([0, 0, 1, 0, 1]), VIDEO: np.array([0, 0, 1, 1])}


def motion(seed, n):
    rows = []
    for i in range(seed, seed+n):
        clips, times = szene(i)
        rows.extend(zeitmerkmale(c, times) for c in clips)
    return np.stack(rows), np.tile(np.arange(4), n)


def application(school, cue, features, truth, plans):
    """Run both instructions on each identical observation. Never teach from test results."""
    scores = school.query(cue, features)
    predicted = scores.argmax(1)
    count = len(BRANCH[cue])
    result = dict(total=2*len(truth), categories=int((predicted == truth).sum()),
                  joint=0, no_command=0, no_sensor=0, oracle=0)
    # Cache only identical sensor/graph calls, not teacher actions or paths.
    cache = {}
    for j, (category, label) in enumerate(zip(predicted, truth)):
        plan = j % len(plans)
        image, letters, _, paths = plans[plan]
        for reverse, cmd in enumerate(COMMANDS[cue]):
            expected = [letters[k] for k in paths[BRANCH[cue][label] ^ reverse]]
            for arm, word, observed in [('joint', cmd, category), ('no_command', COMMANDS[cue][0], category),
                                        ('no_sensor', cmd, None), ('oracle', cmd, label)]:
                x = np.eye(count)[observed] if observed is not None else np.full(count, 1/count)
                bit = str(school.query(word, x[None]).argmax())
                if (plan, bit) not in cache:
                    cache[plan, bit] = follow(image, letters[0], {letters[0]:bit}).get('path')
                result[arm] += cache[plan, bit] == expected
    return result


def course(reader, prompts, features, targets, test_x, test_y):
    initial_text = {p:reader(p) for p in prompts}
    school = School(reader)
    x, y = motion(60000, 96)
    val, labels = motion(61000, 20)
    rng = np.random.default_rng(312110)
    order = rng.permutation(len(features))
    curve = []
    changes = 0

    def answers():
        return {cue:school.query(cue, xx).argmax(1) for cue, xx in [(PHOTO, test_x), (VIDEO, val)]
                if cue in school.heads}

    def check(prior):
        nonlocal changes
        now = answers()
        for cue, before in prior.items():
            changes += int(np.count_nonzero(before != now[cue]))

    for j in range(8):
        ids = order[40*j:40*(j+1)]
        prev = answers()
        school.teach(f'flower-{j}', PHOTO, features[ids], targets[ids])
        check({VIDEO:prev[VIDEO]} if VIDEO in prev else {})
        prev = answers()
        subset = slice(48*j, 48*(j+1))
        school.teach(f'motion-{j}', VIDEO, x[subset], np.eye(4)[y[subset]])
        check({PHOTO:prev[PHOTO]})
        now = answers()
        curve.append([int((now[PHOTO] == test_y).sum()), int((now[VIDEO] == labels).sum())])
    before = answers()
    for cue, commands in COMMANDS.items():
        for i, word in enumerate(commands):
            school.teach(word, word, np.eye(len(BRANCH[cue])), np.eye(2)[BRANCH[cue] ^ i])
    check(before)
    school = School(reader, school.save())
    check(before)
    for prompt, expected in initial_text.items():
        actual = school.query(prompt)
        require(all(np.array_equal(v, actual[k]) for k, v in expected.items()), 'text changed')
    require(changes == 0, 'retention failure')
    plans = list(cases(110209, 16))
    tests = dict(flowers=application(school, PHOTO, test_x, test_y, plans),
                 motion=application(school, VIDEO, val, labels, plans))
    passed = all(t['joint'] >= .75*t['total'] and
                 t['joint']-max(t['no_command'], t['no_sensor']) >= .1*t['total'] for t in tests.values())
    return dict(curve=curve, changed=changes, texts=len(prompts)*128, application=tests,
                passed=passed, lessons=len(school.log), heads=len(school.heads))


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def run(archive, weights, folder):
    seed = SEEDS[0]
    prepare_line(seed, folder)
    train(seed, folder)
    require(test_line(seed, folder) == read(f'line{seed}'), 'rebuild failed')
    confirmed = photos(archive, weights, folder, folder/'course.npz')
    require(confirmed == read('photos') and confirmed['passed'] and confirmed['withdraw_exact'], 'photo drift')
    graph = read('graphs')
    require(graph['heldout']['path'] >= 42 and graph['heldout']['next'] >= 42
            and all(a['abstained'] >= 14 and not a['activated'] for a in graph['controls'].values())
            and read('events')['vorabkriterien_erfuellt'], 'sensor gate failed')
    for line in SEEDS:
        row = read(f'line{line}')
        require(row['protection'] == reference(line)['proof'] and row['restart'] and row['withdrawal']
                and all(not r['changed'] and not r['missing'] for r in row['routes'].values()), 'unsafe line')
    groups, manifest = samples(archive, EvidenceLedger(folder/'extra.jsonl'), extra_eval=16)
    n = COUNTS['eval']+16
    extra = [row for i, row in enumerate(groups['eval']) if i % n >= COUNTS['eval']]
    data = encoder(weights)([r[0] for r in extra])
    truth = np.array([r[1] for r in extra])
    require(len(truth) == 80, 'wrong application field')
    ref = reference(seed)
    with sealed(seed, folder, ref['lineage']) as (live, _, _, _, proof):
        t, _, origin = initial(seed, live)
        book = restore(folder/str(seed), TURNS[-1], ref['seals'][-1])
        x, old, labels, *_ = panel(t)
        with np.load(folder/'course.npz') as batch:
            result = course(text_probe(t, book, x, old), [text(t, k) for k in labels],
                            batch['features'], batch['targets'], data, truth)
        require(digest(encode(book)) == ref['seals'][-1] and origin == ref['origin']
                and digest([t.base.state(), t.stock]) == ref['frozen'], 'changed text weights')
    require(proof == ref['proof'], 'core drift')
    return dict(result, seed=seed, manifest=manifest, protection=proof)


if __name__ == '__main__':
    with TemporaryDirectory() as work:
        result = run(sys.argv[1], sys.argv[2], Path(work))
        print('PT11AG MIXED ' + json.dumps(result, sort_keys=True))
        if (OUT/'mixed.json').exists():
            require(read('mixed') == result, 'mixed results drift')
