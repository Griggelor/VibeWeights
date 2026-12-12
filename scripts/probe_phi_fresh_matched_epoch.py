"""dev417: prospective one-epoch eight-arm training-only study.
Fresh lineage; no held/validation inference, no historical recovery.
"""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'evidence/v08-dev417-fresh-matched-epoch.json'
CONTRACT = 'dev417-fresh-matched-epoch-v1'
PLAN = 'dev417-fresh-matched-epoch-plan-v1'
METHODS = ('ce', 'contrastive')
ARMS = ('a', 'b', 'a-control', 'b-control')
ENDS = (8, 16)
PROFILE = '5aa430a492b340bc116e22ebfcb28cc9c73fcabb9e8f8c43130d04d3f4825108'
PILOTS = {
    'ce': {'artifact': 16605537475, 'sha256': '51b5af7de1852d6c17963a617bfa8a6594eb34b642b5e79986c3e572d400bd1f'},
    'contrastive': {'artifact': 16607085299, 'sha256': 'cc77701c66015173d418fe9f6c091f22dc083d060f896c0a8e6383162b24ac11'},
}


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def plan(value):
    expected = dict(contract=PLAN, methods=list(METHODS), arms=list(ARMS),
                    steps=16, segment_ends=list(ENDS), training_only=True,
                    historical_recovery=False, assessment_authorized=False,
                    admission=False, original_profile_manifest_sha256=PROFILE,
                    pilot_reports=PILOTS)
    require(set(value) == set(expected) | {'enabled'}
            and type(value['enabled']) is bool
            and all(type(value[k]) is type(v) and value[k] == v for k, v in expected.items()),
            'exact prospective plan; no historical gate waiver')
    return value['enabled']


def check_pilots(folder):
    require(set(p.name for p in folder.iterdir()) == set(METHODS), 'both audited pilot reports required')
    for method, pin in PILOTS.items():
        p = folder / method / 'report.json'
        require(sha(p) == pin['sha256'], 'exact audited pilot report')
        r = read(p)
        require(r['method'] == method and r['status'] == 'COMPLETED'
                and r['fresh_two_step_process_restart_exact'] is True
                and r['actual_updates'] == 3
                and not any(r[k] for k in ('original_study_recovered', 'historical_gate_waived',
                            'full_training_profile_qualified', 'held_model_read',
                            'assessment_authorized', 'admission')),
                'bounded pilot scope')


def check_chain(steps, schedule, tokens, target, method, arm, initial, end, weight, margin):
    require(method in METHODS and arm in ARMS and type(end) is int
            and 0 <= end <= ENDS[-1] and len(steps) == end
            and len(schedule) == ENDS[-1], 'exact prefix length')
    last = initial
    for step, (epoch, row) in zip(steps, schedule):
        pos, neg = target(row, arm)
        r = step['receipt']
        require(step['row'] == row['id'] and step['epoch'] == epoch
                and step['positive'] == pos and step['negative'] == neg
                and step['target_tokens'] == tokens[pos] and step['wrong_tokens'] == tokens[neg]
                and step['before'] == last and step['after'] != last
                and r['steps'] == 1 and r['source_parameters_updated'] == 0,
                'exact matched update chain')
        if method == 'contrastive':
            require(r['serial_gradient_passes'] == 2 and r['native_forward_passes'] == 5
                    and r['contrast_weight'] == weight and r['margin'] == margin,
                    'contrastive update contract')
        last = step['after']
    return last


def run(args):
    import torch
    import probe_phi_profile_matched_learning as old
    import probe_phi_fresh_restart_pilot as pilot
    from probe_native_bootstrap_comparison import load_candidate, model_hash, dump
    from probe_phi_bf16_native_transport import logit_dtype
    from vibeweights.native_local_training import NativeLocalTrainingBoundary

    require(plan(read(MANIFEST)), 'BLOCKED: fresh study plan not activated')
    check_pilots(args.pilots)
    b, prior = old.dependencies(args.baseline, args.diagnostic, args.transport)
    require(prior == PROFILE, 'exact qualified original profile; not a historical recovery')
    torch.set_num_threads(2)
    torch.manual_seed(old.task.SEED)
    model, tok, info = load_candidate('phi', offline=True, expected=b['source'])
    dtype = logit_dtype(model, tok)
    adapter = old.task.adapter(info['hidden_size'])
    initial = model_hash(adapter)
    require(initial == b['initial_adapter_sha256'], 'fresh initial state')
    tokens = old.task.target_tokens(tok, info)
    practice = {r['id']: list(old.encode(tok, r['prompt'])) for r in old.task.preflight()['practice']}
    require(tokens == b['target_tokens'] and practice == b['practice_tokens'], 'exact practice token ABI')
    schedule = old.schedule(old.task.cohort('practice'))[:16]
    require(len(schedule) == 16 and len({r['id'] for _, r in schedule}) == 16
            and {e for e, _ in schedule} == {0}, 'one complete fixed practice epoch')
    common = dict(contract=CONTRACT, method=args.method, arm=args.arm, cohort=old.task.COHORT,
                  source=info, initial_adapter_sha256=initial, environment=pilot.context(),
                  study_manifest_sha256=sha(MANIFEST), original_profile_manifest_sha256=prior,
                  historical_recovery=False, held_model_read=False, assessment_authorized=False,
                  admission=False)
    end = ENDS[args.segment - 1]
    start = 0 if args.segment == 1 else ENDS[0]
    steps = []
    def chain(records, n):
        return check_chain(records, schedule, tokens, old.targets, args.method, args.arm,
                           initial, n, old.task.CONTRAST_WEIGHT, old.task.MARGIN)
    if start:
        require(args.previous is not None, 'explicit first segment')
        folder = args.previous
        require(set(p.name for p in folder.iterdir()) == {'done.json', *(f'step-{i}' for i in range(1, start + 1))},
                'complete first segment, no partial or extra checkpoint')
        receipt = read(folder / 'done.json')
        require(receipt == dict(common, status='COMPLETED', segment=1, step_count=start,
                                steps=receipt['steps'], source_unchanged=True),
                'same actual host, source and fresh study lineage')
        steps = receipt['steps']
        chain(steps, start)
        for i in range(1, start + 1):
            r = pilot.restore(folder / f'step-{i}', adapter, dict(common, step_count=i))
            require(r['steps'] == steps[:i] and all(torch.isfinite(v).all() for v in adapter.state_dict().values()),
                    'complete first-segment checkpoint chain')
    else:
        require(args.previous is None, 'first segment starts from original zero adapter')
    require(model_hash(adapter) == chain(steps, start), 'exact incoming state')
    args.output.mkdir(parents=True, exist_ok=False)
    boundary = NativeLocalTrainingBoundary(model, adapter, **old.model_args(model, info, dtype))
    for i, (epoch, row) in enumerate(schedule[start:end], start):
        pos, neg = old.targets(row, args.arm)
        positive, negative = tuple(tokens[pos]), tuple(tokens[neg])
        before = model_hash(adapter)
        require(before == chain(steps, i), 'incoming chain')
        kw = dict(learning_rate=old.task.LR, max_grad_norm=old.task.CLIP)
        if args.method == 'ce':
            rec = boundary.step(tuple(practice[row['id']]), positive, **kw)
        else:
            rec = boundary.contrastive_step(tuple(practice[row['id']]), positive, negative,
                contrast_weight=old.task.CONTRAST_WEIGHT, margin=old.task.MARGIN, **kw)
        after = model_hash(adapter)
        steps.append(dict(row=row['id'], epoch=epoch, positive=pos, negative=neg,
                          target_tokens=list(positive), wrong_tokens=list(negative),
                          before=before, after=after, receipt=rec))
        require(chain(steps, i+1) == after, 'local-only training update')
        pilot.persist(args.output / f'step-{i+1}', adapter, dict(common, step_count=i+1, steps=list(steps)))
        print(args.method, args.arm, i+1, flush=True)
    require(model_hash(model) == info['state_sha256'], 'frozen source')
    dump(args.output / 'done.json', dict(common, status='COMPLETED', segment=args.segment,
                                       step_count=end, steps=steps, source_unchanged=True))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--phase', choices=('check', 'train'), required=True)
    p.add_argument('--segment', type=int, choices=(1, 2))
    p.add_argument('--method', choices=METHODS)
    p.add_argument('--arm', choices=ARMS)
    for k in ('baseline', 'diagnostic', 'transport', 'pilots', 'previous', 'output'):
        p.add_argument('--' + k, type=Path)
    a = p.parse_args()
    if a.phase == 'check':
        print('qualified=' + str(plan(read(MANIFEST))).lower())
        return
    require(all(getattr(a, k) is not None for k in ('segment', 'method', 'arm', 'baseline',
                'diagnostic', 'transport', 'pilots', 'output')), 'explicit segment arguments')
    run(a)


if __name__ == '__main__':
    main()
