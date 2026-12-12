"""Independent dev417 saved-evidence audit; no model, tokenizer or training imports."""
import argparse
import hashlib
import json
import math
import random
import re
import struct
import zipfile
from pathlib import Path

RUN = 48962961642
HEAD = 'ac4d9390e44fd1d992573b3bbe44f74e3dc683b2'
PLAN = 'ac4935f51b7d0a875c5c7cf021ec72cc8dab64eeb96920240d2387df3fec4a4c'
PROFILE = '5aa430a492b340bc116e22ebfcb28cc9c73fcabb9e8f8c43130d04d3f4825108'
BASE_ZIP = '41916f08675f1b46fb76248670eb3c19e42e82c0393616a28f30def1e104b6ab'
BASE_REPORT = '1a66b62d6a79c0891b8e22774bbb0e16b34d20beae9133c5e3da5078eec21dff'
CONTRACT = 'dev417-fresh-matched-epoch-v1'
METHODS = ('ce', 'contrastive')
ARMS = ('a', 'b', 'a-control', 'b-control')
SEGMENTS = ('first', 'second')
LAYOUT = {
    'instruction': [64], 'key.weight': [64, 3072], 'mix.bias': [64],
    'mix.weight': [64, 128], 'output.weight': [3072, 64],
    'query.weight': [64, 3072], 'value.weight': [64, 3072],
}
ENV = {'ATEN_CPU_CAPABILITY': 'avx2', 'ONEDNN_MAX_CPU_ISA': 'AVX2',
       'DNNL_MAX_CPU_ISA': 'AVX2', 'OMP_NUM_THREADS': '2', 'MKL_NUM_THREADS': '2'}


def require(ok, msg):
    if not ok:
        raise RuntimeError(msg)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def file_sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def digest(s):
    return isinstance(s, str) and re.fullmatch('[0-9a-f]{64}', s) is not None


def checked_zip(path, expected):
    require(digest(expected) and file_sha(path) == expected, 'exact original ZIP digest')
    z = zipfile.ZipFile(path)
    try:
        names = z.namelist()
        require(len(names) == len(set(names)) and z.testzip() is None, 'ZIP member uniqueness and CRC')
        return z
    except BaseException:
        z.close()
        raise


def j(z, n):
    return json.loads(z.read(n))


def state_hash(raw, layout=LAYOUT):
    import numpy as np
    require(len(raw) >= 8, 'safetensors header')
    n = struct.unpack('<Q', raw[:8])[0]
    require(0 < n <= len(raw)-8 and n <= 1024*1024, 'bounded header')
    head = json.loads(raw[8:8+n])
    data = memoryview(raw)[8+n:]
    require(set(head) == set(layout), 'exact named tensor set')
    ranges = []
    h = hashlib.sha256()
    for name, shape in sorted(layout.items()):
        r = head[name]
        require(set(r) == {'dtype','shape','data_offsets'} and r['dtype'] == 'F32' and r['shape'] == shape,
                'exact FP32 shape and tensor type')
        a, b = r['data_offsets']
        require(type(a) is type(b) is int and 0 <= a < b <= len(data)
                and b-a == 4*math.prod(shape), 'exact tensor byte range')
        ranges.append((a,b))
        v = data[a:b]
        require(np.isfinite(np.frombuffer(v, dtype='<f4')).all(), 'finite adapter tensor')
        th = hashlib.sha256(b'torch.float32' + json.dumps(shape).encode())
        th.update(v)
        h.update(name.encode()+b'\0'+th.hexdigest().encode()+b'\0')
    offset = 0
    for a,b in sorted(ranges):
        require(a == offset, 'no gap or overlap in tensor ranges')
        offset = b
    require(offset == len(data), 'no trailing tensor bytes')
    return h.hexdigest()


def schedule():
    rows = [(f'practice-{family}-{i}', i) for family in range(2) for i in range(8)]
    order = list(range(16))
    random.Random(374).shuffle(order)
    return [rows[i] for i in order]


def target(i, arm):
    require(arm in ARMS and type(i) is int and 0 <= i < 8, 'valid practice target')
    bit = (i % 2) ^ int(arm.startswith('b'))
    if arm.endswith('-control') and i in (0,1,4,5):
        bit ^= 1
    return ('red','blue')[bit], ('blue','red')[bit]


def baseline(path):
    with checked_zip(path, BASE_ZIP) as z:
        require(set(z.namelist()) == {'backend.json','report.json'}, 'exact baseline ZIP')
        raw = z.read('report.json')
        require(sha(raw) == BASE_REPORT, 'independent prior baseline report pin')
        r = json.loads(raw)
    b = r['baseline']
    require(r['positive_control_gate'] is True and r['historical_report_exact'] is True
            and r['held_model_read'] is False and r['training_steps'] == 0
            and r['admission'] is False and r['profile'] == ENV
            and set(b['practice_tokens']) == {x[0] for x in schedule()}
            and b['target_tokens'] == {'red':[1291,200020], 'blue':[18789,200020]}
            and b['initial_adapter_sha256'] == 'e05f0f380f96d7fa6aa5caf0b0b0a096d8a8634a40badeb43070020a9d823044',
            'pinned qualified initial state and practice ABI')
    return b


def check_index(index):
    require(index['run_id'] == RUN and index['head_sha'] == HEAD and index['conclusion'] == 'success',
            'exact completed successful active study run, no historical artifacts')
    names = {f'fresh-{m}-{a}-{s}' for m in METHODS for a in ARMS for s in SEGMENTS}
    records = index['artifacts']
    require(len(records) == len(names) == 16 and {r['name'] for r in records} == names
            and len({r['id'] for r in records}) == 16, 'all sixteen distinct original segment artifacts')
    for r in records:
        require(type(r['id']) is int and r['id'] > 0 and r['expired'] is False
                and isinstance(r['digest'], str) and r['digest'].startswith('sha256:')
                and digest(r['digest'][7:]), 'artifact identifier and digest')
    return {r['name']: r for r in records}


def receipt_math(r, method):
    require(r['steps'] == 1 and r['source_parameters_updated'] == 0 and r['target_tokens'] == 2,
            'local-only recorded update')
    nums = ('loss_before','loss_after','gradient_norm','clip_scale')
    require(all(type(r[k]) in (float,int) and math.isfinite(r[k]) for k in nums)
            and r['gradient_norm'] > 0 and math.isclose(r['clip_scale'], min(1.,1./r['gradient_norm']), rel_tol=1e-12),
            'finite objective and gradient clipping arithmetic')
    if method == 'ce':
        require(all(math.isfinite(r[k]) and r[k] >= 0 for k in ('residual_before','residual_after')),
                'finite native residual norms')
    else:
        require(r['serial_gradient_passes'] == 2 and r['native_forward_passes'] == 5
                and r['negative_target_tokens'] == 2 and r['contrast_weight'] == 1. and r['margin'] == .5
                and r['gradient_weighting'] == 'native-output-before-backward', 'matched contrastive math scope')
        for when in ('before','after'):
            p, n = r['positive_ce_'+when], r['negative_ce_'+when]
            require(all(math.isfinite(v) and v >= 0 for v in (p,n,r['positive_residual_'+when],r['negative_residual_'+when])),
                    'finite positive/negative objective and residuals')
            x = .5+p-n
            softplus = max(x,0.)+math.log1p(math.exp(-abs(x)))
            require(math.isclose(r['preference_margin_'+when],n-p,abs_tol=1e-6)
                    and math.isclose(r['loss_'+when],p+softplus,rel_tol=1e-6,abs_tol=1e-7),
                    'independent contrastive objective arithmetic')
        x = .5-r['preference_margin_before']
        sigmoid = 1/(1+math.exp(-x)) if x >= 0 else math.exp(x)/(1+math.exp(x))
        require(math.isclose(r['contrast_coefficient'],sigmoid,rel_tol=1e-6,abs_tol=1e-8), 'gradient coefficient')


def check_steps(steps, b, method, arm, n):
    require(len(steps) == n, 'exact schedule prefix length')
    last = b['initial_adapter_sha256']
    for st, (row,i) in zip(steps,schedule()):
        p,q = target(i,arm)
        require(st['row'] == row and st['epoch'] == 0 and st['positive'] == p and st['negative'] == q
                and st['target_tokens'] == b['target_tokens'][p] and st['wrong_tokens'] == b['target_tokens'][q]
                and st['before'] == last and digest(st['after']) and st['after'] != last, 'exact independent target and chain')
        receipt_math(st['receipt'], method)
        last = st['after']
    return last


def audit_arm(folder, records, b, method, arm):
    results = []
    for segment, (start,end) in zip(SEGMENTS, ((1,8),(9,16))):
        item = records[f'fresh-{method}-{arm}-{segment}']
        with checked_zip(folder/f"github-actions-artifact-{item['id']}.zip",item['digest'][7:]) as z:
            expected = {'done.json', *(f'step-{i}/{n}' for i in range(start,end+1)
                                       for n in ('receipt.json','state.safetensors'))}
            require(set(z.namelist()) == expected, 'complete segment members')
            r = j(z,'done.json')
            require(r['contract'] == CONTRACT and r['status'] == 'COMPLETED' and r['method'] == method
                    and r['arm'] == arm and r['segment'] == (1 if start == 1 else 2) and r['step_count'] == end
                    and r['cohort'] == b['cohort'] and r['source'] == b['source']
                    and r['initial_adapter_sha256'] == b['initial_adapter_sha256']
                    and r['study_manifest_sha256'] == PLAN and r['original_profile_manifest_sha256'] == PROFILE
                    and r['source_unchanged'] is True
                    and all(r[k] is False for k in ('historical_recovery','held_model_read','assessment_authorized','admission')),
                    'exact active study and frozen source scope')
            env = r['environment']
            require(isinstance(env['cpu_model'],str) and bool(env['cpu_model']) and env['profile'] == ENV
                    and env['torch'] == b['source']['torch'] and env['threads'] == 2
                    and type(env['interop_threads']) is int and env['interop_threads'] > 0,'recorded host profile')
            final = check_steps(r['steps'], b, method, arm, end)
            common = {k:v for k,v in r.items() if k not in ('status','segment','step_count','steps','source_unchanged')}
            states = []
            for i in range(start,end+1):
                q = j(z,f'step-{i}/receipt.json')
                raw = z.read(f'step-{i}/state.safetensors')
                h = state_hash(raw)
                require(q == dict(common, step_count=i, steps=r['steps'][:i],
                                  file_sha256=sha(raw), state_sha256=h)
                        and h == r['steps'][i-1]['after'],'exact actual checkpoint tensor and receipt prefix')
                states.append(dict(step=i,state_sha256=h,file_sha256=sha(raw)))
            require(states[-1]['state_sha256'] == final,'final exact state')
            results.append((r,dict(id=item['id'],zip_sha256=item['digest'][7:],
                                   done_sha256=sha(z.read('done.json')),states=states)))
    first,second = (x[0] for x in results)
    omit = {'segment','step_count','steps'}
    require({k:v for k,v in first.items() if k not in omit} == {k:v for k,v in second.items() if k not in omit}
            and first['steps'] == second['steps'][:8], 'same recorded host and entire prefix across process restart')
    return dict(environment=second['environment'],segments=[x[1] for x in results],
                final_state=second['steps'][-1]['after'],updates=16,
                mean_loss_before=sum(s['receipt']['loss_before'] for s in second['steps'])/16,
                mean_loss_after=sum(s['receipt']['loss_after'] for s in second['steps'])/16)


def same_target_prefix(left, right):
    """Preregistered common contiguous prefix, never compare post-divergent targets."""
    n = 0
    for _, i in schedule():
        if target(i, left) != target(i, right):
            break
        n += 1
    require(n == 4, 'exact four shared first practice targets')
    return n


def state_arrays(raw):
    import numpy as np
    state_hash(raw)
    n = struct.unpack('<Q', raw[:8])[0]
    head = json.loads(raw[8:8+n])
    data = memoryview(raw)[8+n:]
    return {k: np.frombuffer(data[v['data_offsets'][0]:v['data_offsets'][1]], dtype='<f4').reshape(v['shape'])
            for k, v in head.items()}


def compare_array(a, b):
    import numpy as np
    require(a.dtype == b.dtype == np.float32 and a.shape == b.shape and a.size > 0
            and np.isfinite(a).all() and np.isfinite(b).all(), 'matching finite FP32 tensor')
    d = a.astype('f8') - b.astype('f8')
    return dict(elements=int(a.size), differing=int(np.count_nonzero(a.view('u4') != b.view('u4'))),
                max_abs=float(np.max(np.abs(d))))


def compare_shared_prefix(folder, records, method, left, right):
    n = same_target_prefix(left, right)
    a, b = [records[f'fresh-{method}-{arm}-first'] for arm in (left, right)]
    with checked_zip(folder/f"github-actions-artifact-{a['id']}.zip", a['digest'][7:]) as x, \
         checked_zip(folder/f"github-actions-artifact-{b['id']}.zip", b['digest'][7:]) as y:
        u, v = j(x, 'done.json'), j(y, 'done.json')
        require(u['initial_adapter_sha256'] == v['initial_adapter_sha256'] and u['source'] == v['source']
                and u['method'] == v['method'] == method and u['arm'] == left and v['arm'] == right,
                'same incoming initial source and matched method')
        comparisons = []
        for i in range(1, n+1):
            s, t = u['steps'][i-1], v['steps'][i-1]
            require(all(s[k] == t[k] for k in ('row','epoch','positive','negative','target_tokens','wrong_tokens')),
                    'same actual matched-prefix training target')
            raw_a, raw_b = [z.read(f'step-{i}/state.safetensors') for z in (x,y)]
            require(state_hash(raw_a) == s['after'] and state_hash(raw_b) == t['after'], 'exact outgoing state binding')
            aa, bb = state_arrays(raw_a), state_arrays(raw_b)
            metrics = {k: compare_array(aa[k], bb[k]) for k in sorted(aa)}
            differing = sum(q['differing'] for q in metrics.values())
            require((differing == 0) == (s['after'] == t['after']), 'raw/hash equality binding')
            comparisons.append(dict(step=i, incoming_exact=s['before']==t['before'],
                outgoing_exact=differing==0, elements=sum(q['elements'] for q in metrics.values()),
                differing=differing, max_abs=max(q['max_abs'] for q in metrics.values()),
                gradient_norms=[s['receipt']['gradient_norm'],t['receipt']['gradient_norm']],
                receipts_exact=s['receipt']==t['receipt'], tensors=metrics))
        require(comparisons[0]['incoming_exact'], 'same fresh initial state')
        return dict(method=method, arms=[left,right], same_recorded_environment=u['environment']==v['environment'],
                    environments=[u['environment'],v['environment']], shared_prefix_steps=n,
                    all_updates_exact=all(q['outgoing_exact'] for q in comparisons), comparisons=comparisons,
                    original_artifact_ids=[a['id'],b['id']])


def audit(folder, index, base):
    records = check_index(index)
    b = baseline(base)
    arms = {m+'-'+a:audit_arm(folder,records,b,m,a) for m in METHODS for a in ARMS}
    groups = {}
    for key,v in arms.items():
        group = json.dumps(v['environment'],sort_keys=True)
        groups.setdefault(group,[]).append(key)
    prefix = {m+'-'+a+'__'+b: compare_shared_prefix(folder,records,m,a,b)
              for m in METHODS for a,b in (('a','b-control'),('b','a-control'))}
    return dict(contract='dev423-independent-dev417-prefix-audit-v1',status='COMPLETED',
                original_run=RUN,original_head=HEAD,arms=arms,actual_saved_updates=sum(v['updates'] for v in arms.values()),
                material_tensors_checked=128*len(LAYOUT),distinct_final_states=len({v['final_state'] for v in arms.values()}),
                recorded_profile_groups=[dict(environment=json.loads(k),arms=v) for k,v in groups.items()],
                all_arms_same_recorded_profile=len(groups)==1, complete_saved_training_audit=True,
                matched_prefix_comparisons=prefix,
                all_matched_prefix_updates_exact=all(q['all_updates_exact'] for q in prefix.values()),
                matched_causal_interpretation_authorized=False,
                raw_gradient_or_model_reexecution=False, cross_host_training_profile_qualified=False,
                assessment_authorized=False, historical_recovery=False, admission=False)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--folder',required=True,type=Path)
    p.add_argument('--index',required=True,type=Path)
    p.add_argument('--baseline',required=True,type=Path)
    p.add_argument('--output',required=True,type=Path)
    a = p.parse_args()
    require(not a.output.exists(),'fresh audit output')
    r = audit(a.folder,json.loads(a.index.read_text(encoding='utf-8')),a.baseline)
    a.output.write_text(json.dumps(r,indent=2,sort_keys=True,allow_nan=False)+'\n',encoding='utf-8')


if __name__ == '__main__':
    main()
