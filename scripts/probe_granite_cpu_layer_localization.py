"""dev419: prospective, read-only Granite FP32 native layer localization."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import math
import platform

CONTRACT = 'dev419-granite-cpu-layer-localization-v1'
ROOT = Path(__file__).resolve().parents[1]
CORE = '58b687b376a442790a66237cf12efcd012657231'
PROFILES = ('default', 'avx2')
HOSTS = ('one', 'two')
PROMPTS = (
    'Return only the word cedar.',
    'In a fictional archive, give the stored substance for the invented entry Velmora or say unknown.',
    'Rewrite the phrase "substance for the invented entry Velmora" without answering it.',
)
ENV = ('ATEN_CPU_CAPABILITY', 'ONEDNN_MAX_CPU_ISA', 'DNNL_MAX_CPU_ISA')
AVX2 = dict(zip(ENV, ('avx2', 'AVX2', 'AVX2')))


def require(ok, msg):
    if not ok:
        raise RuntimeError(msg)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def dump(path, obj):
    path.write_text(json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def source_core():
    p = ROOT / 'scripts/probe_granite_paired_relevance.py'
    raw = p.read_bytes()
    require(hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == CORE,
            'exact unchanged original scorer')
    import probe_granite_paired_relevance as core
    require(Path(core.__file__).resolve() == p.resolve(), 'exact imported original')
    return core


def tensor_hash(t):
    import torch
    a = t.detach().cpu().contiguous()
    return hashlib.sha256(a.reshape(-1).view(torch.uint8).numpy().tobytes()).hexdigest()


def measure(a, b):
    import numpy as np
    a, b = np.asarray(a), np.asarray(b)
    require(a.shape == b.shape and a.dtype == b.dtype == np.float32
            and a.size > 0 and np.isfinite(a).all() and np.isfinite(b).all(), 'matching finite FP32 stages')
    different = int(np.count_nonzero(a.view(np.uint32) != b.view(np.uint32)))
    x, y = a.astype(np.float64), b.astype(np.float64)
    d = x - y
    norm = float(np.linalg.norm(x.ravel()))
    return dict(elements=int(a.size), differing=different, exact=different == 0,
                max_abs=float(np.max(np.abs(d))),
                relative_l2=float(np.linalg.norm(d.ravel())) / norm if norm else None)


def first_difference(stages, metrics):
    require(set(stages) == set(metrics), 'complete stage set')
    return next((s for s in stages if not metrics[s]['exact']), None)


def profile_receipt(profile):
    import torch
    wanted = AVX2 if profile == 'avx2' else {k: None for k in ENV}
    observed = {k: os.environ.get(k) for k in ENV}
    require(observed == wanted and all(os.environ.get(k) == '2' for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS')),
            'explicit dispatch environment')
    cap = torch.backends.cpu.get_cpu_capability()
    require(profile != 'avx2' or cap == 'AVX2', 'actual AVX2 dispatch')
    require(os.environ.get('HF_HUB_OFFLINE') == os.environ.get('TRANSFORMERS_OFFLINE') == '1', 'offline run')
    return dict(cpu_model=next(l.split(':', 1)[1].strip()
                    for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),
                torch=torch.__version__, python=platform.python_version(), capability=cap,
                threads=torch.get_num_threads(), interop=torch.get_num_interop_threads(), dispatch=observed)


def prepare():
    import torch
    torch.set_num_threads(2)
    core = source_core()
    model, _, _ = core.load_source()
    require(core.model_hash(model) == core.SOURCE, 'exact pinned native FP32 source')


def capture(model, ids):
    import torch
    from probe_granite_learned_residual import hidden
    raw = {}
    hooks = []
    def add(name, out):
        require(name not in raw, 'exactly one call per stage')
        t = hidden(out)
        require(t.dtype == torch.float32 and t.shape[0] == 1 and t.shape[1] == len(ids), 'native FP32 hidden contract')
        raw[name] = t.detach().cpu().contiguous().clone()
    layers = model.model.layers
    stages = ['embedding', *(f'layer-{i:02d}' for i in range(len(layers))), 'final-norm', 'first-logits']
    try:
        hooks.append(model.get_input_embeddings().register_forward_hook(lambda m, a, o: add('embedding', o)))
        for i, layer in enumerate(layers):
            hooks.append(layer.register_forward_hook(lambda m, a, o, i=i: add(f'layer-{i:02d}', o)))
        hooks.append(model.model.norm.register_forward_hook(lambda m, a, o: add('final-norm', o)))
        x = torch.tensor([ids], dtype=torch.long)
        with torch.no_grad():
            scores = model(input_ids=x, attention_mask=torch.ones_like(x), use_cache=False).logits[0, -1].float()
        require(scores.ndim == 1 and torch.isfinite(scores).all(), 'finite first logits')
        raw['first-logits'] = scores.detach().cpu().contiguous().clone()
    finally:
        for hook in hooks:
            hook.remove()
    require(list(raw) == stages, 'ordered complete native stages')
    return stages, raw


def execute(profile, out):
    import torch
    import transformers
    from safetensors.torch import save_file
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    torch.manual_seed(325)
    env = profile_receipt(profile)
    core = source_core()
    model, tok, path = core.load_source_offline()
    require(core.model_hash(model) == core.SOURCE and all(not p.requires_grad for p in model.parameters()),
            'exact frozen native source')
    source = dict(model=core.MODEL, revision=core.REV, state=core.SOURCE,
                  files={str(f.relative_to(path)): sha(f) for f in sorted(path.rglob('*')) if f.is_file()},
                  transformers=transformers.__version__)
    raw, rows = {}, []
    stages = None
    for i, prompt in enumerate(PROMPTS):
        ids = core.encode(tok, prompt)
        require(1 <= len(ids) <= 256, 'bounded native input')
        for repeat in range(2):
            order, ts = capture(model, ids)
            if stages is None:
                stages = order
            require(order == stages, 'same native stage order')
            prefix = f'p{i}-r{repeat}-'
            raw.update({prefix + k: v for k, v in ts.items()})
            rows.append(dict(prompt_index=i, repeat=repeat, input_ids=ids,
                             first_token=int(ts['first-logits'].argmax()),
                             hashes={k: tensor_hash(v) for k, v in ts.items()}))
    require(core.model_hash(model) == core.SOURCE, 'source unchanged')
    out.mkdir(parents=True, exist_ok=False)
    f = out / 'raw.safetensors'
    save_file(raw, str(f))
    dump(out / 'report.json', dict(contract=CONTRACT, status='COMPLETED', profile=profile,
         environment=env, source=source, prompts=list(PROMPTS), stages=stages, rows=rows,
         raw_sha256=sha(f), source_unchanged=True, training_steps=0, historical_recovery=False,
         held_model_read=False, admission=False))


def load(folder, profile):
    import numpy as np
    from safetensors.numpy import load_file
    require(set(p.name for p in folder.iterdir()) == {'report.json', 'raw.safetensors'}, 'exact raw members')
    r = read(folder / 'report.json')
    require(r['contract'] == CONTRACT and r['status'] == 'COMPLETED' and r['profile'] == profile
            and r['prompts'] == list(PROMPTS) and r['source_unchanged'] and r['training_steps'] == 0
            and not any(r[k] for k in ('historical_recovery', 'held_model_read', 'admission')),
            'read-only diagnostic scope')
    require(sha(folder / 'raw.safetensors') == r['raw_sha256'], 'exact raw bytes')
    t = load_file(str(folder / 'raw.safetensors'))
    stages = r['stages']
    require(stages[0] == 'embedding' and stages[-2:] == ['final-norm', 'first-logits']
            and stages[1:-2] == [f'layer-{i:02d}' for i in range(len(stages)-3)]
            and len(stages) > 3, 'complete ordered native stages')
    require([(q['prompt_index'], q['repeat']) for q in r['rows']] ==
            [(i, j) for i in range(len(PROMPTS)) for j in range(2)], 'exact repeat rows')
    expected = set()
    for q in r['rows']:
        prefix = f"p{q['prompt_index']}-r{q['repeat']}-"
        require(set(q['hashes']) == set(stages) and 1 <= len(q['input_ids']) <= 256, 'exact stage receipt')
        for s in stages:
            k = prefix + s
            expected.add(k)
            v = t[k]
            require(v.dtype == np.float32 and np.isfinite(v).all()
                    and hashlib.sha256(v.tobytes()).hexdigest() == q['hashes'][s], 'exact raw tensor receipt')
            if s != 'first-logits':
                require(v.ndim == 3 and v.shape[:2] == (1, len(q['input_ids'])), 'hidden shape')
            else:
                require(v.ndim == 1 and int(v.argmax()) == q['first_token'], 'first token binding')
    require(set(t) == expected, 'no extra/missing raw stages')
    return r, t


def compare(left, right, lr=0, rr=0):
    a, at = left
    b, bt = right
    require(a['source'] == b['source'] and a['stages'] == b['stages'], 'same source and stage ABI')
    out = []
    for i in range(len(PROMPTS)):
        x, y = a['rows'][2*i+lr], b['rows'][2*i+rr]
        require(x['input_ids'] == y['input_ids'], 'exact token inputs')
        metrics = {s: measure(at[f'p{i}-r{lr}-{s}'], bt[f'p{i}-r{rr}-{s}']) for s in a['stages']}
        out.append(dict(prompt_index=i, first_difference=first_difference(a['stages'], metrics),
                        first_token_equal=x['first_token'] == y['first_token'], stages=metrics))
    return out


def aggregate(folder, out):
    results = {(h, p): load(folder / h / p, p) for h in HOSTS for p in PROFILES}
    env = {h: {p: results[h, p][0]['environment'] for p in PROFILES} for h in HOSTS}
    for h in HOSTS:
        require({k:v for k,v in env[h]['default'].items() if k not in ('dispatch','capability')} ==
                {k:v for k,v in env[h]['avx2'].items() if k not in ('dispatch','capability')}, 'same host profile pair')
    repeat = {h+'-'+p: compare(results[h,p], results[h,p], 0, 1) for h in HOSTS for p in PROFILES}
    within = {h: compare(results[h,'default'], results[h,'avx2']) for h in HOSTS}
    cross = {p: compare(results['one',p], results['two',p]) for p in PROFILES}
    exact = lambda rows: all(q['first_difference'] is None for q in rows)
    repeat_exact = all(exact(rows) for rows in repeat.values())
    distinct = env['one']['default']['cpu_model'] != env['two']['default']['cpu_model']
    out.mkdir(parents=True, exist_ok=False)
    dump(out / 'report.json', dict(contract=CONTRACT, status='COMPLETED', environment=env,
        reports={h+'-'+p: sha(folder/h/p/'report.json') for h in HOSTS for p in PROFILES},
        repeat=repeat, within=within, cross=cross, repeat_exact=repeat_exact,
        distinct_cpu_models=distinct, bounded_avx2_exact=repeat_exact and distinct and exact(cross['avx2']),
        default_cross_exact=repeat_exact and distinct and exact(cross['default']),
        historical_gate_waived=False, full_profile_qualified=False, training_steps=0,
        held_model_read=False, admission=False))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--phase', choices=('prepare','run','aggregate'), required=True)
    p.add_argument('--profile', choices=PROFILES)
    p.add_argument('--folder', type=Path)
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    if a.phase == 'prepare':
        prepare()
    elif a.phase == 'run':
        require(a.profile is not None and a.output is not None, 'explicit profile/output')
        execute(a.profile, a.output)
    else:
        require(a.folder is not None and a.output is not None, 'explicit aggregate paths')
        aggregate(a.folder, a.output)


if __name__ == '__main__':
    main()
