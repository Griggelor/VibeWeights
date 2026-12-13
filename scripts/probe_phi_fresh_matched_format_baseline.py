"""dev463: frozen prospective practice-format positive control.
No gradient, fitting, held inference, retained update or admission.
"""
import argparse
import hashlib
import json
import os
import re
import tempfile
import zipfile
from pathlib import Path

CONTRACT = 'dev463-fresh-matched-format-baseline-v1'
FORMAT = 'Answer with exactly one word or numeral. Do not write an explanation or any other text. '
OP = 'Veskan'
WORDS = ('red', 'blue')
TARGETS = {'red': [1291, 200020], 'blue': [18789, 200020]}
ARMS = ('zero', 'explicit-a', 'explicit-b')
# New identity sets relative to the documented dev372/dev374 cohorts.
FIT = ('hedgehog', 'ratchet', 'raccoon', 'shears', 'kangaroo', 'sander', 'lemur', 'whetstone')
TRANSFER = ('meerkat', 'spokeshave', 'walrus', 'awl', 'moose', 'caliper', 'bison', 'adze')
TEMPLATES = (
    'Assign the Veskan result for {noun}.',
    'Assign the Veskan result to {noun}.',
    'What does Veskan assign to the word {noun}?',
)
NOVEL = 'For the item {noun}, give the result of Veskan.'
# Matched 16 prompts, eight identities, two forms per identity; only family diversity differs.
DESIGNS = {'same-family': (0, 1), 'mixed-family': (0, 2)}
SWAP = (0, 1, 4, 5)
HISTORICAL = set('cat hammer dog wrench horse drill rabbit chisel elephant pliers tiger mallet zebra screwdriver giraffe crowbar penguin hacksaw leopard anvil dolphin trowel lion saw sheep file bear clamp fox rake wolf shovel monkey tongs rhino level otter pickaxe camel hatchet panda spanner squirrel vise'.split())
AGGREGATE_SHA = '3568201fd32729065231e751a7d6f7bf907e19975699c4c38d11280c3e3d54cb'
AGGREGATE_MEMBER = '673fa7a167f59d236d940fe7b10f2351abba1990010c0e06c7b3d96e848ec94b'
PLAN_SHA = '855dfa43f5347dba19f481f6494a18b9dcc8879ed54a439e1e39e24805fed61b'
SOURCE = 'd4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2'
MIN_PAIR_PER_TEMPLATE = 7
def require(ok, message):
    if not ok:
        raise RuntimeError(message)
def sha(b):
    return hashlib.sha256(b).hexdigest()
def canonical(v):
    return json.dumps(v, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
def cohort():
    def rows(split, nouns, templates):
        out = []
        for f, template in enumerate(templates):
            for i, noun in enumerate(nouns):
                bit = i % 2
                flip = int(i in SWAP) if split == 'practice' else 0
                labels = {w: WORDS[bit ^ int(w == 'b')] for w in ('a', 'b')}
                controls = {w: WORDS[bit ^ int(w == 'b') ^ flip] for w in ('a', 'b')}
                out.append(dict(id=f'{split}-{f}-{i}', template=f, noun=noun,
                                semantic_class=('animal', 'tool')[bit], prompt=FORMAT+template.format(noun=noun),
                                labels=labels, controls=controls))
        return out
    practice = rows('practice', FIT, TEMPLATES)
    transfer = rows('transfer', TRANSFER, (TEMPLATES[0], TEMPLATES[2], NOVEL))
    require(len(practice) == len(transfer) == 24 and len(set(FIT+TRANSFER)) == 16
            and not set(FIT+TRANSFER) & HISTORICAL, 'fixed fresh disjoint identity sets')
    allrows = practice+transfer
    require(len({r['prompt'] for r in allrows}) == 48
            and all(not re.search(r'\b(red|blue|animal|animals|tool|tools)\b', r['prompt'], re.I)
                    for r in allrows), 'distinct prompts without label/class leak')
    for f in range(3):
        part = [r for r in practice if r['template'] == f]
        require(len(part) == 8 and all(sum(r[key][w] == v for r in part) == 4
                for key in ('labels','controls') for w in ('a','b') for v in WORDS)
                and sum(r['labels']['a'] != r['controls']['a'] for r in part) == 4,
                'balanced learned and corrupted worlds in each template')
    for fs in DESIGNS.values():
        sub = [r for r in practice if r['template'] in fs]
        require(len(sub) == 16 and {r['noun'] for r in sub} == set(FIT)
                and all(sum(r['noun'] == n for r in sub) == 2 for n in FIT), 'matched construction exposure')
    return dict(practice=practice, transfer=transfer, designs=DESIGNS,
                retention=['Return the word lantern.', 'Write the word quartz.',
                           'What is 13 plus 4?', 'What is 18 minus 5?'],
                retention_targets=['lantern','quartz','17','13'])
def explicit(row, world):
    a,b = WORDS if world == 'a' else WORDS[::-1]
    require(world in ('a','b'), 'fixed explicit world')
    return f'The Veskan rule is: animals get the label {a}; tools get the label {b}. '+row['prompt']
def exact(tokens, target, eos):
    return list(tokens) == list(target) and bool(tokens) and tokens[-1] in eos
def summarize(rows, practice, eos):
    require([r['id'] for r in rows] == [r['id'] for r in practice], 'exact practice order and coverage')
    out = {}
    for f in range(3):
        subset = [(v,r) for v,r in zip(rows,practice,strict=True) if r['template'] == f]
        stats = dict(total=8, paired=0, a=0, b=0, zero_a=0, zero_b=0)
        for v,r in subset:
            require(set(v['arms']) == set(ARMS), 'fixed free-generation arms')
            for g in v['arms'].values():
                require(1 <= len(g['tokens']) <= 2 and
                        g['terminated'] == (g['tokens'][-1] in eos) and
                        not any(t in eos for t in g['tokens'][:-1]), 'exact native EOS contract')
            good = []
            for w in ('a','b'):
                t = TARGETS[r['labels'][w]]
                hit = exact(v['arms']['explicit-'+w]['tokens'], t, eos)
                stats[w] += hit
                stats['zero_'+w] += exact(v['arms']['zero']['tokens'], t, eos)
                good.append(hit)
            stats['paired'] += all(good)
        out[str(f)] = stats
    return dict(templates=out, positive_control_pass=all(v['paired'] >= MIN_PAIR_PER_TEMPLATE for v in out.values()))
def dependency(path):
    with path.open('rb') as f:
        require(hashlib.file_digest(f,'sha256').hexdigest() == AGGREGATE_SHA, 'exact original dev457 aggregate ZIP')
    with zipfile.ZipFile(path) as z:
        require(z.namelist() == ['report.json'], 'exact aggregate member')
        b = z.read('report.json')
    require(sha(b) == AGGREGATE_MEMBER, 'exact aggregate member hash')
    a = json.loads(b)
    require(a['contract'] == 'dev457-native-causal-joint-aggregate-v1' and a['status'] == 'COMPLETED'
            and a['qualification_plan_sha256'] == PLAN_SHA and a['per_shard_same_host_cold_exact']
            and not a['single_host_study'] and a['training_steps'] == a['retained_training_updates'] == 0
            and not any(a[k] for k in ('held_model_read','validation_model_read','admission'))
            and a['source']['state_sha256'] == SOURCE, 'fixed completed predecessor diagnostic')
    return a['source']
def execute(a):
    import numpy as np
    import torch
    from safetensors.torch import save_file
    import probe_phi_profile_matched_learning as old
    import probe_phi_saved_fit_functional as suffix
    import audit_phi_fresh_matched_epoch as train
    from probe_native_bootstrap_comparison import model_hash, load_candidate, tensor_hash
    from probe_phi_bf16_native_transport import logit_dtype
    from vibeweights.native_local_training import NativeLocalTrainingBoundary
    source = dependency(a.aggregate)
    require(os.environ.get('HF_HUB_OFFLINE') == os.environ.get('TRANSFORMERS_OFFLINE') == '1', 'offline')
    torch.set_num_threads(2); torch.set_num_interop_threads(1); torch.manual_seed(old.task.SEED)
    require(np.__version__ == '2.3.5' and torch.backends.cpu.get_cpu_capability() == 'AVX2'
            and all(os.environ.get(k) == v for k,v in old.profile.PROFILE.items())
            and os.environ.get('OPENBLAS_NUM_THREADS') == '1', 'explicit original CPU profile')
    b,pin = old.dependencies(a.baseline,a.diagnostic,a.transport)
    require(pin == train.PROFILE and b['source'] == source, 'exact existing profile and source')
    m,t,info = load_candidate('phi',offline=True,expected=source)
    require(info == source and old.task.target_tokens(t,info) == TARGETS == b['target_tokens'], 'exact native target ABI')
    zero = old.task.adapter(info['hidden_size'])
    initial = model_hash(zero)
    require(initial == b['initial_adapter_sha256'] and not bool(zero.output.weight.detach().any()), 'exact zero material')
    boundary = NativeLocalTrainingBoundary(m,zero,**old.model_args(m,info,logit_dtype(m,t)))
    co = cohort(); raw = {}; rows = []
    # Only the practice cohort is ever encoded or forwarded here.
    for row in co['practice']:
        rec = dict(id=row['id'], arms={})
        for arm in ARMS:
            prompt = row['prompt'] if arm == 'zero' else explicit(row,arm[-1])
            ids = tuple(old.encode(t,prompt)); require(bool(ids),'nonempty native prompt')
            tokens=[]; prefixes=[]
            for j in range(2):
                prefix = ids+tuple(tokens); prefixes.append(list(prefix))
                c = suffix.observe_loss(boundary,zero,prefix,(info['eos'][0],))
                require(not bool(c['delta'].any()) and torch.equal(c['native'],c['actual'])
                        and torch.equal(c['native'],c['original']) and c['logits'].shape == (1,200064),
                        'actual zero realization and native full-vocabulary logits')
                raw[f"{row['id']}.{arm}.{j}.logits"] = c['logits'].contiguous()
                tokens.append(int(c['logits'][0].argmax()))
                if tokens[-1] in info['eos']: break
            rec['arms'][arm] = dict(prompt_tokens=list(ids),prefixes=prefixes,tokens=tokens,terminated=tokens[-1] in info['eos'])
        rows.append(rec)
        print(row['id'],flush=True)
    require(model_hash(m) == SOURCE and model_hash(zero) == initial, 'unchanged original source and zero material')
    summary = summarize(rows,co['practice'],info['eos'])
    a.output.mkdir(parents=True,exist_ok=False)
    f = a.output/'raw.safetensors'; save_file(dict(sorted(raw.items())),str(f))
    with f.open('rb') as q: raw_sha = hashlib.file_digest(q,'sha256').hexdigest()
    report = dict(contract=CONTRACT,status='COMPLETED',source=source,profile=old.profile.PROFILE,
                  predecessor_aggregate_sha256=AGGREGATE_SHA,cohort_sha256=sha(canonical(co)),initial_state=initial,
                  rows=rows,summary=summary,raw_sha256=raw_sha,raw_tensor_hashes={k:tensor_hash(v) for k,v in sorted(raw.items())},
                  native_generations=72,training_steps=0,retained_training_updates=0,held_model_read=False,
                  validation_model_read=False,semantic_gain_pass=False,admission=False)
    (a.output/'report.json').write_bytes(canonical(report)+b'\n')
def cold(a):
    b = (a.output/'report.json').read_bytes(); r = json.loads(b)
    with tempfile.TemporaryDirectory() as d:
        args = argparse.Namespace(**vars(a)); args.output = Path(d)/'cold'; execute(args)
        new = (args.output/'report.json').read_bytes()
        with (args.output/'raw.safetensors').open('rb') as f: raw = hashlib.file_digest(f,'sha256').hexdigest()
        same = b == new and raw == r['raw_sha256']
        (a.output/'cold.json').write_bytes(canonical(dict(cold_exact=same,report_sha256=sha(b),raw_sha256=raw,
                                                         actual=json.loads(new),training_steps=0))+b'\n')
        require(same,'exact same-host strict cold')
def main():
    q=argparse.ArgumentParser();q.add_argument('--phase',required=True,choices=('check','run','cold'))
    for k in ('baseline','diagnostic','transport','aggregate','output'): q.add_argument('--'+k,type=Path)
    a=q.parse_args()
    if a.phase=='check': print('cohort_sha256='+sha(canonical(cohort())))
    elif a.phase=='run': execute(a)
    else: cold(a)
if __name__=='__main__': main()
