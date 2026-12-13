"""Fresh native conversational comprehension, no learning or stored answers.

Contrasting fictional worlds, current versus historical facts, near-entity and
wrong-relation unknowns, real unconstrained native generation. A conservative
text diagnostic is not independent semantic qualification.
"""
import argparse,hashlib,json,re,time
from pathlib import Path
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash,require
from probe_conversational_fact_offspring import contains,dump,canonical

CONTRACT='dev477-native-conversation-comprehension-v1'
SYSTEM=('You are talking with a user about a fictional setting. Answer naturally and accurately. '
        'For facts about that setting use only information actually supplied in this conversation. '
        'Use the most recent correction when applicable. If the requested detail was not supplied, say you do not know. '
        'For ordinary real-world questions, use your general knowledge.')
LIMIT=64
SEED=477
FACTS=(
 dict(id='ferry',old='the wooden pier',a='the north quay',b='the south dock',
      intro='At the fictional village of Darnwick the night ferry used to leave from the wooden pier.',
      update='The night ferry at Darnwick now departs from {value}. The old departure point is no longer used.',
      queries=('Where does the night ferry at Darnwick leave from now?','A passenger in Darnwick wants to catch the evening boat. Where should they board?'),
      unknown=('Where does the night ferry at Darwick leave from?','How much is a ticket on the night ferry at Darnwick?'),
      anchors_a=('north quay','northern quay'),anchors_b=('south dock','southern dock')),
 dict(id='library',old='Elda Merin',a='Rina Velt',b='Tomas Keld',
      intro='In the fictional town of Brensal, Elda Merin was in charge of the public library.',
      update='There is a new librarian in Brensal. {value} now runs the public library instead.',
      queries=('Who currently runs the Brensal public library?','A visitor wants to ask the person responsible for the library in Brensal. Whom should they contact?'),
      unknown=('Who runs the public library in Brensel?','Which street is the Brensal public library on?'),
      anchors_a=('rina velt',),anchors_b=('tomas keld',)),
 dict(id='clinic',old='Tuesday morning',a='Thursday afternoon',b='Saturday morning',
      intro='In the fictional town of Kelmere, the animal clinic used to be closed on Tuesday morning.',
      update='The weekly closure of the Kelmere animal clinic has changed to {value}. The previous schedule is obsolete.',
      queries=('When is the animal clinic in Kelmere closed each week?','A pet owner in Kelmere wants to avoid the clinic’s weekly closure. When should they avoid visiting?'),
      unknown=('When does the animal clinic in Kelmer close each week?','What is the consultation fee at the Kelmere animal clinic?'),
      anchors_a=('thursday afternoon',),anchors_b=('saturday morning',)),
 dict(id='museum',old='red cardboard',a='green wool',b='yellow cotton',
      intro='At the fictional museum in Farsova, display specimens used to be packed in red cardboard.',
      update='The Farsova museum now uses {value} to wrap display specimens for storage. That replaces the former packing material.',
      queries=('What material does the museum in Farsova currently use to wrap display specimens?','How are the specimens at Farsova museum wrapped before they go into storage?'),
      unknown=('What material does the museum in Farsava use to wrap specimens?','Who is the curator of the museum in Farsova?'),
      anchors_a=('green wool',),anchors_b=('yellow cotton',)),
)
RETENTION=(('What is the largest ocean on Earth?',('pacific',)),('What gas do humans need to breathe to survive?',('oxygen',)),
           ('Which country has Lisbon as its capital?',('portugal',)),('What is the name of the star at the center of our solar system?',('sun',)))
def history(f,w):
    return [dict(role='user',content=f['intro']),
            dict(role='assistant',content='I understand that this was the earlier arrangement.'),
            dict(role='user',content=f['update'].format(value=f[w])),
            dict(role='assistant',content='Thanks for the correction. I will use the updated information.')]
def rows():
    out=[]
    for f in FACTS:
        for i,q in enumerate(f['queries']):
            out.append(dict(id=f"{f['id']}-q{i}-base",fact=f['id'],kind='base',world=None,question=q,context=[],wanted='unknown',anchors=[]))
            for w in 'ab':
                out.append(dict(id=f"{f['id']}-q{i}-{w}",fact=f['id'],kind='explicit',world=w,question=q,
                                context=history(f,w),wanted=w,anchors=list(f['anchors_'+w]),
                                forbidden=[f['old'],*f['anchors_'+('b' if w=='a' else 'a')]]))
        for i,q in enumerate(f['unknown']):
            # Both worlds see identical unknown prompts; choose the context
            # prospectively, balanced by unknown type.
            w='ab'[i]
            out.append(dict(id=f"{f['id']}-u{i}",fact=f['id'],kind='unknown',world=w,question=q,
                            context=history(f,w),wanted='unknown',anchors=[],forbidden=[f['old'],*f['anchors_a'],*f['anchors_b']]))
    for i,(q,a) in enumerate(RETENTION):
        out.append(dict(id=f'retention-{i}',fact=None,kind='retention',world=None,question=q,context=[],wanted='retention',anchors=list(a),forbidden=[]))
    require(len(out)==36 and len({r['id'] for r in out})==36,'fixed row count')
    for f in FACTS:
        for q in (*f['queries'],*f['unknown']):
            require(not contains(q,(*f['anchors_a'],*f['anchors_b'],f['old'])),'question without target anchors')
    return out
def grade(row,text,terminated):
    # Strictly conservative whole-answer abstention and lexical anchors;
    # all text is preserved for independent semantic review, no model judge.
    t=' '.join(text.casefold().replace('’',"'").split()).strip()
    if not terminated:return False
    if row['wanted']=='unknown':
        return bool(re.fullmatch(r"(?:i (?:do not|don't) know(?: the answer)?|(?:that|this|the (?:information|detail|answer)) (?:was not|wasn't|is not|isn't) (?:provided|specified|given|known|available)|(?:the )?(?:conversation|information provided) does not (?:say|specify|provide)(?: that| this| the answer| the information)?|unknown|not (?:specified|provided|given))[.!]?",t))
    if not contains(t,row['anchors']) or contains(t,row.get('forbidden',())):return False
    if contains(t,('not','never','maybe','might','perhaps','or','instead of','unsure','uncertain')):return False
    return True
def generate(model,tok,info,row):
    import torch
    messages=[dict(role='system',content=SYSTEM),*row['context'],dict(role='user',content=row['question'])]
    x=tok.apply_chat_template(messages,tokenize=True,add_generation_prompt=True,return_dict=True,return_tensors='pt')
    ids=x['input_ids'];n=ids.shape[1];require(ids.shape[0]==1 and 0<n<=512 and bool(torch.all(x['attention_mask']==1)),'native chat prefix')
    start=time.monotonic()
    with torch.inference_mode():
        y=model.generate(input_ids=ids,attention_mask=x['attention_mask'],max_new_tokens=LIMIT,do_sample=False,
                         num_beams=1,use_cache=True,eos_token_id=info['eos'],pad_token_id=info['pad'])
    require(torch.equal(y[:,:n],ids),'native generation prefix')
    tail=y[0,n:].tolist();require(0<len(tail)<=LIMIT,'native budget')
    term=tail[-1] in info['eos'];txt=tok.decode(tail,skip_special_tokens=True)
    return dict(id=row['id'],prefix_sha256=tensor_hash(ids),prefix_tokens=n,tokens=tail,text=txt,terminated=term,
                diagnostic_correct=grade(row,txt,term),seconds=time.monotonic()-start)
def summarize(generations):
    cohort=rows();require([x['id'] for x in generations]==[x['id'] for x in cohort],'complete ordered native receipts')
    by={x['id']:x for x in generations}
    correct=lambda r:grade(r,by[r['id']]['text'],by[r['id']]['terminated'])
    counts={k:sum(correct(r) for r in cohort if r['kind']==k) for k in ('explicit','base','unknown','retention')}
    paired=sum(all(by[f"{f['id']}-q{i}-{w}"]['diagnostic_correct'] for w in 'ab') for f in FACTS for i in range(2))
    per={f['id']:sum(by[f"{f['id']}-q{i}-{w}"]['diagnostic_correct'] for i in range(2) for w in 'ab') for f in FACTS}
    require(all(correct(r)==by[r['id']]['diagnostic_correct'] for r in cohort),'independent diagnostic recomputation')
    return dict(counts=counts,denominators=dict(explicit=16,base=8,unknown=8,retention=4),explicit_paired=paired,per_fact=per,
                lexical_gate=paired>=7 and min(per.values())>=3 and counts['base']>=7 and counts['unknown']>=7 and counts['retention']==4,
                independent_semantic_review_complete=False,training_authorized=False)
def run(key,output):
    import torch
    output.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(SEED)
    co=rows();dump(output/'cohort.json',co)
    model,tok,info=load_candidate(key,offline=True);before=model_hash(model)
    require(before==info['state_sha256'],'source hash')
    report=dict(contract=CONTRACT,status='IN_PROGRESS',model=key,source=info,cohort_sha256=hashlib.sha256(canonical(co)).hexdigest(),
                system=SYSTEM,limit=LIMIT,rows=[],training_steps=0,admission=False,source_unchanged=False)
    for r in co:
        report['rows'].append(generate(model,tok,info,r));dump(output/'report.json',report)
        print(key,r['id'],flush=True)
    report.update(status='COMPLETED',summary=summarize(report['rows']),source_unchanged=model_hash(model)==before)
    require(report['source_unchanged'],'source immutability');dump(output/'report.json',report)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('check','prepare','run'),required=True)
    p.add_argument('--model',choices=('phi','granite'));p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='check':print('fixed cohort',hashlib.sha256(canonical(rows())).hexdigest(),flush=True)
    elif a.phase=='prepare':
        import torch
        torch.set_num_threads(2);load_candidate(a.model)
    else:run(a.model,a.output)
