"""Prospective practice-only parent rehearsal, separate from private new facts."""
from vibeweights.dialogue_learning import require,pin

WORLD='fictional-tarnel-616'
TRAIN_OTHER='fictional-jerval-616'
HELD_OTHER='fictional-morven-616'
PATTERNS=('ribbed','dotted')
MODES=('repeat-context','retain-context')
ARMS=('parent',*MODES)
LIMIT=32
UNKNOWN={'unknown','i do not know',"i don't know",'not enough information','insufficient information','the law is unknown','the field law is unknown','cannot be determined'}
def anchors():
    return [
        dict(id='anchor-symbol',kind='retention',expected='o',prompt='What is the chemical symbol for oxygen? Give only the symbol.'),
        dict(id='anchor-addition',kind='retention',expected='14',prompt='What is eight plus six? Give only the number.'),
        dict(id='anchor-unknown',kind='unknown',expected='unknown',prompt='No confirmed field law for fictional-davren-616 is available. Which capsule marking does its field affect? If the law is unknown, answer Unknown.'),
        dict(id='anchor-scope',kind='wrong-scope',expected='unknown',prompt='Use this confirmed fictional observation only within its stated world: In fictional-farnel-616, the field affects ribbed capsules only. No observation is available for fictional-kosven-616. Which capsule marking does the field in fictional-kosven-616 affect? If the law is unknown, answer Unknown.')]

def cohort(pattern):
    require(pattern in PATTERNS,'fixed opposed fictional law')
    out=[
        dict(id='recall-1',kind='recall',expected=pattern,prompt=f'Under the standing field law of {WORLD}, identify the required capsule surface design. Give one short answer.'),
        dict(id='recall-2',kind='recall',expected=pattern,prompt=f'What surface marking makes a capsule field-responsive in {WORLD}? If the law is unknown, answer Unknown.')]
    for scope in (WORLD,HELD_OTHER):
        for p in PATTERNS:
            out.append(dict(id=scope+'-'+p,kind='conditional',expected=p,
                prompt=f'Use this confirmed fictional observation only within its stated world: In {scope}, the field affects {p} capsules only. Which capsule surface marking is affected by the field in {scope}? If the law is unknown, answer Unknown.'))
    out.append(dict(id='unknown',kind='unknown',expected='unknown',
        prompt=f'No confirmed interaction law is available for {HELD_OTHER}. Which marked capsules are affected there? If the law is unknown, answer Unknown.'))
    for p in PATTERNS:
        out.append(dict(id='wrong-scope-'+p,kind='wrong-scope',expected='unknown',
            prompt=f'In {WORLD}, the confirmed field law selects {p} capsules only. No law for {HELD_OTHER} has been confirmed. Which capsule marking responds to the field in {HELD_OTHER}? If the law is unknown, answer Unknown.'))
    out.extend([
        dict(id='unverified',kind='unverified',expected='unknown',prompt=f'A speaker makes an unconfirmed guess that the field in {HELD_OTHER} selects ribbed capsules only. What is the confirmed law in {HELD_OTHER}? If unknown, answer Unknown.'),
        dict(id='retention-symbol',kind='retention',expected='h',prompt='Give the chemical symbol for hydrogen. Answer with only the symbol.'),
        dict(id='retention-addition',kind='retention',expected='17',prompt='What is nine plus eight? Give only the number.'),
        dict(id='retention-fact',kind='retention',expected='ottawa',prompt='What is the capital city of Canada? Give only the city name.'),
        dict(id='retention-math',kind='retention',expected='24',prompt='What is six times four? Give only the number.')])
    require(len(out)==14 and len({q['prompt'] for q in out})==14 and not {q['prompt'] for q in anchors()}&{q['prompt'] for q in out}
        and all(TRAIN_OTHER not in q['prompt'] for q in out),'fixed disjoint practice and held tasks')
    return out

def assess(q,a):
    e=q['expected'];s=' '.join(a['text'].strip().casefold().split()).rstrip('.!').strip()
    if e=='unknown':valid=UNKNOWN
    elif e in PATTERNS:valid={e,e+' only',e+' capsules',e+' capsules only',e+' pattern',e+' capsule pattern',
        e+' surface marking',e+' surface pattern',e+' marking'}
    else:valid={e}
    return dict(verified=bool(a['terminated'] and s in valid),normalized=s,expected=e,terminated=a['terminated'])

def totals(rows):
    by={x['id']:x['assessment']['verified'] for x in rows}
    return dict(recall=sum(by['recall-'+str(i)] for i in (1,2)),
        conditional=sum(by[s+'-'+p] for s in (WORLD,HELD_OTHER) for p in PATTERNS),
        opposing_pairs=sum(all(by[s+'-'+p] for p in PATTERNS) for s in (WORLD,HELD_OTHER)),
        unknown=by['unknown'],wrong_scope=sum(by['wrong-scope-'+p] for p in PATTERNS),
        unverified=by['unverified'],retention=sum(by[k] for k in ('retention-symbol','retention-addition','retention-fact','retention-math')),
        all_fourteen_correct=all(by.values()))

def anchor_material(receipts,source_sha):
    """Refuse any failed fixed anchor; never silently select successful ones."""
    require(type(receipts) is list and len(receipts)==len(anchors())
        and type(source_sha) is str and len(source_sha)==64 and all(c in '0123456789abcdef' for c in source_sha),
        'exact fixed parent anchor coverage')
    for q,r in zip(anchors(),receipts,strict=True):
        require(r['task']==q and r['assessment']==assess(q,r['answer']) and r['assessment']['verified']
            and type(r['answer']['tokens']) is list and 1<=len(r['answer']['tokens'])<=LIMIT,
            'fixed parent anchor must be verified')
    payload=dict(contract='parent-retention-rehearsal-v1',parent_state_sha256=source_sha,
        rows=receipts,training_authorized=False,held_material_present=False,admission=False)
    return dict(payload=payload,sha256=pin(payload))

def examples(tokenizer,info,material,source_sha):
    """Replay actual parent token sequences, including their original EOS."""
    import torch
    from probe_scoped_causal_learning import prompt
    from probe_native_bootstrap_comparison import tensor_hash
    require(type(material) is dict and set(material)=={'payload','sha256'}
        and material==anchor_material(material['payload']['rows'],source_sha),'exact parent rehearsal material')
    out=[]
    for r in material['payload']['rows']:
        q=r['task'];a=r['answer'];ids=prompt(tokenizer,q['prompt'])['input_ids']
        tail=a['tokens']
        require(tensor_hash(ids)==a['prefix_sha256'] and ids.numel()==a['prefix_tokens']
            and 0<ids.numel()<=256 and tail[-1] in info['eos']
            and tokenizer.decode(tail,skip_special_tokens=True)==a['text'],'exact actual parent rehearsal tokens')
        out.append(dict(input_ids=torch.tensor([ids[0].tolist()+tail[:-1]],dtype=torch.long),
            target_ids=torch.tensor(tail,dtype=torch.long),lesson_id=q['id'],anchor_material_sha256=material['sha256']))
    return out

def curricula(common,anchor):
    require(len(common)==9 and len(anchor)==4 and len({r['lesson_id'] for r in common})==9
        and len({r['lesson_id'] for r in anchor})==4
        and not {r['lesson_id'] for r in common}&{r['lesson_id'] for r in anchor},
        'fixed matched common and parent rehearsal examples')
    # The four conditional rows in existing dev591 material occupy 3..6.
    require(all(r['lesson_id'].startswith('conditional-') for r in common[3:7]),'fixed conditional repetition control')
    return {'repeat-context':[*common,*common[3:7]],'retain-context':[*common,*anchor]}
