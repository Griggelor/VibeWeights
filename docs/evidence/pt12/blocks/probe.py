"""PT12M3. Single CPU run, stdout JSON records prefixed M3."""
import copy
from functools import cache
import hashlib
import json
from pathlib import Path
import random
import resource
import subprocess
import sys
import tempfile
from time import perf_counter

import numpy as np

START = perf_counter()
REV = 'c1899de289a04d12100db370d81485cdf75e47ca'
SHA = 'f47f71177f32bcd101b7573ec9171e6a57f4f4d31148d38e382306f42996874b'
PAIRS = [divmod(i, 10) for i in range(100)]
HIDDEN = random.Random(1203).sample([(a,b) for a,b in PAIRS if a < b], 15)
TEST = [i for i,p in enumerate(PAIRS) if tuple(sorted(p)) in HIDDEN]
POOL = sorted(set(range(100)) - set(TEST))
PATHS = ['digits','input','one','two','random1','random2']
BUDGET = [2,4,8,16,32]


def log(event, **fields):
    print('M3', json.dumps(dict(event=event, seconds=round(perf_counter()-START,4),
          rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, **fields),
          separators=(',',':'), allow_nan=False), flush=True)


def truth(i):
    return int(sum(PAIRS[i]) >= 10)


@cache
def compositions():
    rng = random.Random(374)
    cases = []
    for _ in range(128):
        indices = []
        a = b = carry = 0
        for j in range(8):
            i = rng.choice([k for k in TEST if PAIRS[k][1] >= carry])
            x,y = PAIRS[i]
            a += x * 10**j
            b += (y-carry) * 10**j
            carry = truth(i)
            indices.append(i)
        cases.append((a,b,indices))
    assert len({(a,b) for a,b,_ in cases}) == 128
    return cases


def score(bits):
    # Closed loop. A prior mistake already fails the complete trace.
    wins = 0
    for a,b,indices in compositions():
        carry = 0
        for j,i in enumerate(indices):
            base = 10**(j+1)
            assert i == (a//(base//10)%10)*10 + b//(base//10)%10 + carry
            carry = int(bits[i])
            if carry != (a % base + b % base)//base:
                break
        else:
            wins += 1
    return [sum(int(bits[i]) == truth(i) for i in TEST), wins]


def fit(x, selected, labels):
    # Private input offset, shared scalar scale absorbed into output.
    u = x[selected]
    center = u.mean(axis=0)
    z = u-center
    gram = z @ z.T
    penalty = max(float(np.trace(gram))/len(selected)*0.01, 1e-10)
    y = np.array(labels, dtype=float)*2-1
    w = z.T @ np.linalg.solve(gram + penalty*np.eye(len(y)), y-y.mean())
    return center, w, y.mean()


def predict(x, params):
    center,w,b = params
    return (x-center) @ w + b


def design(features, ask):
    heads = {}
    for method in ['fixed','active','rand1','rand2','rand3','direct']:
        order = POOL.copy()
        if method.startswith('rand'):
            random.Random(int(method[-1])).shuffle(order)
        ids, labels = [], []
        fits = evaluations = 0
        started = perf_counter()
        while len(ids) < 32:
            if len(ids) < 2 and not method.startswith('rand'):
                i = [0,99][len(ids)]
            elif method.startswith('rand'):
                i = order[0]
            else:
                def distance(k):
                    x,y = PAIRS[k]
                    return min((x-a)**2+(y-b)**2 for a,b in map(PAIRS.__getitem__,ids))
                votes = dict.fromkeys(order,0)
                if method == 'active':
                    ballots = [predict(x[order],fit(x,ids,labels)) > 0 for x in features.values()]
                    fits += len(ballots)
                    evaluations += len(order)*len(ballots)
                    votes = dict(zip(order,-abs(np.sum(ballots,axis=0)*2-len(ballots))))
                i = max(order,key=lambda k:(votes[k],distance(k)))
            order.remove(i)
            ids.append(i)
            labels.append(truth(i) if method == 'direct' else ask(i))
            if len(ids) in BUDGET:
                heads[method+str(len(ids))] = {k:fit(x,ids,labels) for k,x in features.items()}
                fits += len(features)
        assert len(set(ids)) == 32 and not set(ids).intersection(TEST)
        log('selection', method=method, ids=ids, labels=labels, fits=fits,
            selection_predictions=evaluations, elapsed=perf_counter()-started)
    return heads


def evaluate(features, heads, report):
    records = {}
    for key,readers in heads.items():
        record = {}
        for name,params in readers.items():
            for route in ([name,'input'] if name in ('one','two') else [name]):
                bits = predict(features[route],params) > 0
                label = name if route == name else name+'Bypass'
                record[label] = ''.join(str(int(bits[i])) for i in TEST)
                if report:
                    assert score(bits)[0] <= 30
        records[key] = record
        if report:
            log('test', key=key, bits=record,
                hits={k:score(dict(zip(TEST,map(int,s)))) for k,s in record.items()})
    return hashlib.sha256(json.dumps(records,sort_keys=True).encode()).hexdigest()


def prefix(config):
    from transformers import Qwen3Config, Qwen3Model
    config = Qwen3Config.from_dict(config)
    config._attn_implementation = 'sdpa'
    net = Qwen3Model(config)
    net.norm = torch.nn.Identity()
    return net.eval().requires_grad_(False)


def features(net, random_net, ids):
    start = perf_counter()
    data = {'digits':np.array([PAIRS[i] for i in ids],dtype=float)/9}
    for model,names in [(net,['input','one','two']), (random_net,['input','random1','random2'])]:
        if model is None:
            continue
        states = model(torch.tensor([PAIRS[i] for i in ids]),use_cache=False,
                       output_hidden_states=True).hidden_states
        assert len(states) == 3
        for name,state in zip(names,states):
            x = state.flatten(1).numpy().astype(float)
            assert np.isfinite(x).all()
            if name in data:
                assert np.array_equal(data[name], x)
            data[name] = x
    log('features', rows=len(ids), block_calls=2 if random_net is None else 4,
        tokens_per_call=len(ids)*2, elapsed=perf_counter()-start,
        numpy_bytes=sum(v.nbytes for v in data.values()))
    return data


def prepare(directory, package, whole=False):
    from transformers import AutoTokenizer, Qwen3ForCausalLM
    for name in ['config.json','tokenizer_config.json','tokenizer.json','model.safetensors']:
        url = f'https://huggingface.co/Qwen/Qwen3-0.6B/resolve/{REV}/{name}'
        subprocess.run(['curl','-fsSL','--retry','3','--max-time','360','-o',str(directory/name),url],
                       check=True,timeout=550)
    with (directory/'model.safetensors').open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest() != SHA:
            raise ValueError('model digest')
    log('download', revision=REV, sha256=SHA)
    tokenizer = AutoTokenizer.from_pretrained(directory,local_files_only=True)
    full = Qwen3ForCausalLM.from_pretrained(directory,local_files_only=True,
             use_safetensors=True,dtype=torch.float32,attn_implementation='sdpa')
    full.eval().requires_grad_(False)
    assert len(full.model.layers) == 28
    rows = [tokenizer.encode(str(i),add_special_tokens=False) for i in range(10)]
    assert all(len(r) == 1 for r in rows)
    tokens = [r[0] for r in rows]
    config = copy.deepcopy(full.config)
    config.num_hidden_layers = 2
    config.layer_types = config.layer_types[:2]
    config.vocab_size = 10
    config.pad_token_id = None
    net = prefix(config.to_dict())
    net.layers.load_state_dict(full.model.layers[:2].state_dict())
    torch.manual_seed(1203)
    control = prefix(config.to_dict())
    for m in (net,control):
        m.embed_tokens.weight.copy_(full.model.embed_tokens.weight[tokens])
    ids = torch.tensor([[tokens[a],tokens[b]] for a,b in (PAIRS[i] for i in POOL)])
    reference = full.model(ids,use_cache=False,output_hidden_states=True).hidden_states
    # Retain row numbers for direct indexing without computing held-out features.
    train = features(net,control,POOL)
    for j,key in enumerate(['input','one','two']):
        assert np.array_equal(reference[j].flatten(1).numpy(),train[key])
    for key,x in train.items():
        train[key] = np.full((100,x.shape[1]),np.nan)
        train[key][POOL] = x
    log('prefix', tokens=tokens, checked=len(POOL), host_tokens=ids.numel(),
        params_per_block=sum(p.numel() for p in net.layers[0].parameters()))
    answers = {}
    lengths = []
    def ask(i):
        if i not in answers:
            a,b = PAIRS[i]
            if whole:
                prompt = ('12 + 23 = 35\n81 + 49 = 130\n94 + 21 = 115\n'
                          f'{a} + {b} =')
                inputs = tokenizer(prompt, return_tensors='pt')
                ids = inputs.input_ids
                initial = ids.shape[1]
                for _ in range(5):
                    logits = full(input_ids=ids,use_cache=False,logits_to_keep=1).logits[0,0]
                    lengths.append(ids.shape[1])
                    nxt = int(logits.argmax())
                    if nxt==tokenizer.eos_token_id:
                        break
                    ids = torch.cat([ids, torch.tensor([[nxt]])], dim=1)
                    if '\n' in tokenizer.decode(ids[0,initial:]):
                        break
                raw = tokenizer.decode(ids[0,initial:]).split('\n')[0].strip()
                if not raw.isascii() or not raw.isdecimal():
                    raise ValueError(f'bad response {i} {raw!r}')
                answers[i] = int(int(raw)>=10)
                log('whole', i=i, response=raw)
            else:
                prompt = (f'Output 1 if the sum is at least ten, otherwise 0.\n'
                          f'{a}+{b}=\nOutput:')
                inputs = tokenizer(prompt,return_tensors='pt')
                logits = full(**inputs,use_cache=False,logits_to_keep=1).logits[0,0,tokens[:2]]
                answers[i] = int(logits.argmax())
                lengths.append(inputs.input_ids.numel())
        return answers[i]
    heads = design(train,ask)
    log('teacher', distinct=len(answers), logical=160, forwards=len(lengths), tokens=sum(lengths),
        correct=sum(truth(i)==v for i,v in answers.items()))
    saved = {k:{n:[torch.as_tensor(z) for z in p] for n,p in d.items()
                if n in ('one','two')} for k,d in heads.items()}
    torch.save((config.to_dict(),net.state_dict(),saved),package)
    data = features(net,control,list(range(100)))
    evaluate(data,heads,True)
    return evaluate(data,{k:{n:d[n] for n in ('one','two')} for k,d in heads.items()},False)


def restart(package):
    config,state,saved = torch.load(package,weights_only=True,map_location='cpu')
    net = prefix(config)
    net.load_state_dict(state)
    heads = {k:{n:[z.numpy() for z in p] for n,p in d.items()} for k,d in saved.items()}
    digest = evaluate(features(net,None,list(range(100))),heads,False)
    log('restart', digest=digest, package_bytes=package.stat().st_size)
    print(digest)


if __name__ == '__main__':
    assert len(TEST)==30 and score(list(map(truth,range(100))))==[30,128]
    import torch
    import transformers
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    with torch.no_grad():
        if len(sys.argv)>1 and sys.argv[1]!='--sum':
            restart(Path(sys.argv[1]))
        else:
            log('start', torch=torch.__version__, transformers=transformers.__version__,
                test=TEST, positives=sum(map(truth,TEST)))
            with tempfile.TemporaryDirectory() as work:
                package = Path(work)/'prefix.pt'
                with tempfile.TemporaryDirectory() as path:
                    expected = prepare(Path(path),package,whole='--sum' in sys.argv)
                run = subprocess.run([sys.executable,'-I','-B',str(Path(__file__).resolve()),str(package)],
                    cwd=work,check=True,stdout=subprocess.PIPE,text=True,timeout=120)
                print(run.stdout,end='')
                assert run.stdout.splitlines()[-1] == expected
                log('verified', digest=expected)
