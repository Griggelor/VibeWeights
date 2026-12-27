"""Direct R2 projection, independent block selection and detached word decisions."""
import argparse
from hashlib import sha256
import json
import sys
from pathlib import Path

import numpy as np

import bank11cu as bank
import holdout11cv as cv
import meaning11cs as cs
from vibeweights import lexical11ct as ct, native11cr as cr
from vibeweights.environment import Environment, Signal


def _cases():
    for t, (topic, groups) in enumerate(cs.WORDS.items()):
        for i, words in enumerate([g.split() for g in groups] + list(cv.FRESH[topic])):
            for word in words:
                yield t, topic, word, ('fit', 'known', 'fresh')[i//2], 2*(i % 2)-1


def _fit(lex):
    words = [w for g in cs.WORDS.values() for pole in g[:2] for w in pole.split()]
    return cs._fit(cs._unit(np.stack([lex(w) for w in words])).reshape(4, 8, -1))


def evaluate(model, reference=None):
    """Check all four native experts via the existing release boundary."""
    results = []
    hits = dict(fit=0, known=0, fresh=0)
    for t, topic, word, split, label in _cases():
        v = model.predict(topic, word)
        if reference is not None:
            lex, heads = reference
            score = float(heads[t] @ cs._unit(lex(word)))
            expected = 0 if abs(score) <= 1e-10 else int(np.sign(score))
            if v != expected:
                raise ArithmeticError('decision changed during consolidation')
        goal = ('lab', 'ct.'+topic)
        # This check tests transport only. Correctness is scored independently below.
        live = Environment([ct.LexicalExpert('ct.read', model, topic)],
                           {goal: lambda snapshot, value: value == (v,)})
        res = live.run([Signal('lab', 'ct.word', tuple(word.encode('ascii')))], goal)
        if (res['faults'] or res['steps'] != 1
                or (v and (res['status'] != 'OK' or res['value'] != [v]))
                or (not v and (res['status'] != 'STAGNATION' or res['value'] is not None
                               or res['hypotheses']))):
            raise ArithmeticError('expert signal mismatch')
        results.append(v)
        hits[split] += int(v == label)
    digest = sha256(np.array(results, dtype='i1').tobytes()).hexdigest()
    return dict(hits=hits, tested=len(results), votes=digest, logic=cv.run(model.predict))


def layers(store, config, meta, routes):
    for i in range(40):
        layer = cr.Layer(store, cr._recipe(config, meta, i))

        def apply(x, current=layer):
            value, route = current.forward(x, norm_topk_prob=True)
            routes.append(len(route.experts_executed))
            print('routed', current.layer, len(x), routes[-1], flush=True)
            return value

        yield i, apply
        del apply, layer


def _detach(root, out, store):
    lex = cr.Lexicon(root/cr.TOKENIZER, store)
    heads = _fit(lex)
    model, audit = ct.project(lex, dict(zip(cs.WORDS, heads, strict=True)))
    raw = model.pack()
    pin = sha256(raw).hexdigest()
    dest = out/'lexical.vw'
    dest.write_bytes(raw)
    detached = ct.LexicalHeads.load(dest, pin)
    baseline = evaluate(detached, (lex, heads))
    print('consolidation', audit, len(raw), flush=True)
    return lex, audit, raw, pin, detached, baseline


def heads_only(root, out):
    """Use only the original vocabulary and backbone. Never open an MoE shard."""
    out.mkdir(parents=True, exist_ok=False)
    with cr.donor_files([root/cr.BACKBONE]) as store:
        _, audit, raw, pin, _, baseline = _detach(root, out, store)
    return dict(family='r2-heads', revision=cr.R2, projection=audit,
                tensor_bytes=(root/cr.BACKBONE).stat().st_size,
                package_bytes=len(raw), digest=pin, outputs=[baseline['votes']], detached=baseline)


def build(root, out):
    out.mkdir(parents=True, exist_ok=False)
    config, meta = [cr.parse_json(cr.checked_data(root/n)) for n in (cr.CONFIG, cr.META)]
    norm = config['text_config'].get('norm_topk_prob', 'absent')
    print('norm_topk_prob', norm, flush=True)
    if norm != 'absent' and norm is not True:
        raise ValueError('unexpected normalization, check published configuration')
    files = [root/n for n in (cr.BACKBONE, cr.FIRST, cr.SECOND)]
    routes, alternatives = [], {}
    with cr.donor_files(files) as store:
        lex, audit, raw, pin, detached, baseline = _detach(root, out, store)

        def inspect_votes(name, votes):
            if name == 'embedding':
                if any(v != detached.predict(*k) for k, v in votes.items()):
                    raise ArithmeticError('bank and detached votes disagree')
            else:
                alternatives[name] = cv.run(lambda t, w: votes[t, w])['paths']['model']

        study = bank.run(lex, layers(store, config, meta, routes), cv.FRESH,
                         inspect_votes=inspect_votes)
    if (len(routes) != 40 or set(alternatives) != {'vote', 'selected'}
            or any(study[k]['embedding']['hits'] != baseline['hits'][k] for k in ('known', 'fresh'))):
        raise ArithmeticError('incomplete or inconsistent study')
    return dict(family='r2', revision=cr.R2, tensor_bytes=sum(f.stat().st_size for f in files),
                configured_norm=norm, norm_topk_prob=True, distinct_experts=routes,
                projection=audit, package_bytes=len(raw), digest=pin, outputs=[baseline['votes']],
                detached=baseline, study=study, alternative_logic=alternatives)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--model-dir', type=Path)
    mode.add_argument('--replay', action='store_true')
    mode.add_argument('--word')
    parser.add_argument('--topic', choices=cs.WORDS)
    parser.add_argument('--digest')
    parser.add_argument('--heads-only', action='store_true')
    args = parser.parse_args()
    if args.heads_only and args.model_dir is None:
        parser.error('--heads-only requires --model-dir')
    target = args.out/'report.json'
    if args.model_dir is not None:
        if args.out.resolve().is_relative_to(args.model_dir.resolve()):
            parser.error('output must be outside source')
        if args.digest is not None or args.topic:
            parser.error('build only needs source and output')
        data = (heads_only if args.heads_only else build)(args.model_dir, args.out)
        line = json.dumps(data, separators=(',', ':'), allow_nan=False)
        target.write_text(line+'\n', encoding='utf-8')
        print('VWRESULT report', line)
    elif args.replay:
        report = cr.parse_json(target.read_bytes())
        if args.digest is not None and args.digest != report['digest']:
            raise ValueError('unexpected lexical digest')
        model = ct.LexicalHeads.load(args.out/'lexical.vw', report['digest'])
        fresh = evaluate(model)
        if fresh != report['detached']:
            raise ArithmeticError('replay changed')
        if any(p in sys.modules for p in ('mlx', 'torch', 'transformers', 'mlx_vlm')):
            raise AssertionError('unexpected model runtime')
        print('VWRESULT replay', fresh['votes'])
    else:
        if not args.topic or not args.digest:
            parser.error('--word requires --topic and --digest')
        heads = ct.LexicalHeads.load(args.out/'lexical.vw', args.digest)
        print(json.dumps(dict(topic=args.topic, word=args.word, pole=heads.predict(args.topic, args.word))))


if __name__ == '__main__':
    main()
