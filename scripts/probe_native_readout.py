"""dev65: matched native pooling/depth diagnostic on new clean and shifted cases."""
import argparse
import gc
import json
from pathlib import Path
from time import perf_counter
from vibeweights.qwen3_fragments import MODEL_ID, REVISION, extract, FragmentStore, _write
from vibeweights.fragment_adapters import FrozenPrefix, fit_experiment
from probe_readout_robustness import assess
from probe_broader_competence import datasets, relation_cases, geo_cases, addition_cases

RELATIONS=[
 ('The green marble is above the copper key.','The copper key is below the green marble.','The copper key is above the green marble.'),
 ('The brass lantern is left of the wooden chest.','The wooden chest is right of the brass lantern.','The wooden chest is left of the brass lantern.'),
 ('The white vase is below the silver mirror.','The silver mirror is above the white vase.','The silver mirror is below the white vase.'),
 ('The red suitcase is right of the blue cabinet.','The blue cabinet is left of the red suitcase.','The blue cabinet is right of the red suitcase.'),
 ('The granite statue is above the cedar crate.','The cedar crate is below the granite statue.','The cedar crate is above the granite statue.'),
 ('The wool cushion is left of the leather armchair.','The leather armchair is right of the wool cushion.','The leather armchair is left of the wool cushion.'),
 ('The glass flask is below the iron hook.','The iron hook is above the glass flask.','The iron hook is below the glass flask.'),
 ('The purple notebook is right of the yellow folder.','The yellow folder is left of the purple notebook.','The yellow folder is right of the purple notebook.')]
GEOGRAPHY=[('Santiago','Chile'),('Lima','Peru'),('Dakar','Senegal'),('Accra','Ghana'),
 ('Bangkok','Thailand'),('Hanoi','Vietnam'),('Manila','Philippines'),('Tallinn','Estonia')]
ADDITIONS=[(51,54),(52,57),(53,59),(55,61),(56,62),(58,64),(60,63),(65,66)]
POOLINGS={'mean':'token-l2-mean-v1','last':'last-l2-v1'}
ARMS=[(f'{mode}-{depth}-{short}',mode,depth,pooling,short)
      for depth in (16,24) for mode in ('pretrained','random')
      for short,pooling in POOLINGS.items()]+[
      (f'embedding-{short}','embedding-only',16,pooling,short) for short,pooling in POOLINGS.items()]

def fresh():
    clean={'relation':relation_cases(RELATIONS),'geography':geo_cases(GEOGRAPHY),'arithmetic':addition_cases(ADDITIONS)}
    shift={'relation':[(f'Given: {p} Claim: {q}',y) for p,a,b in RELATIONS for q,y in ((a,1),(b,0))],
           'geography':[(f'{country} contains the city of {city}.',y)
             for i,(city,c) in enumerate(GEOGRAPHY) for country,y in ((c,1),(GEOGRAPHY[(i+1)%len(GEOGRAPHY)][1],0))],
           'arithmetic':[(f'The sum of {a} and {b} is {answer}.',y)
             for i,(a,b) in enumerate(ADDITIONS) for answer,y in ((a+b,1),(sum(ADDITIONS[(i+1)%len(ADDITIONS)]),0))]}
    return clean,shift

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--download-pinned-qwen3',action='store_true',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer
    start=perf_counter()
    snapshot=Path(snapshot_download(repo_id=MODEL_ID,revision=REVISION,
        allow_patterns=['config.json','model.safetensors','LICENSE','tokenizer.json',
                        'tokenizer_config.json','vocab.json','merges.txt','special_tokens_map.json']))
    tokenizer=AutoTokenizer.from_pretrained(str(snapshot),local_files_only=True,trust_remote_code=False)
    def cases(rows):return [(tuple(tokenizer.encode(t,add_special_tokens=False)),y) for t,y in rows]
    root=args.output.resolve();root.mkdir(parents=True,exist_ok=False)
    extract(snapshot,root/'fragments',model_id=MODEL_ID,revision=REVISION,origin='PRETRAINED',scales=[6,8,16])
    store=FragmentStore(root/'fragments',device='cpu',max_tokens=63)
    old=datasets();clean,shift=fresh();coded={}
    for name in old:
        train,admission,previous=map(cases,old[name])
        new_clean,new_shift=cases(clean[name]),cases(shift[name])
        seen=set()
        for group in (train,admission,previous,new_clean,new_shift):
            tokens={x for x,_ in group}
            if len(group)!=16 or len(tokens)!=16 or sum(y for _,y in group)!=8 or tokens&seen:
                raise RuntimeError(f'{name} fixture split')
            seen.update(tokens)
        coded[name]=(train,admission,new_clean,new_shift)
    report={'source':store.manifest['source'],'training_admission':{k:v[:2] for k,v in old.items()},
            'clean':clean,'shift':shift,'arms':{name:{} for name in old},
            'status':'COMPLETED','scope':'offline matched readout depth/pooling; no social promotion'}
    for arm,mode,depth,pooling,short in ARMS:
        enc=FrozenPrefix(store,depth,pooling=pooling,mode=mode)
        for name,(train,admission,_,_) in coded.items():
            spec=fit_experiment(enc,train,admission,topic=name,training_oracle='broader-train-v1',
                holdout_oracle='broader-admission-v1',output=root/f'{name}-{arm}',
                conditioning='train-centered-radius-v1')
            report['arms'][name][arm]={'manifest':spec}
        del enc;gc.collect()
    for arm,mode,depth,pooling,short in ARMS:
        enc=FrozenPrefix(store,depth,pooling=pooling,mode=mode)
        for name,(_,_,a,b) in coded.items():
            row=report['arms'][name][arm]
            row['clean']=assess(enc,root/f'{name}-{arm}',a,row['manifest'])
            row['shift']=assess(enc,root/f'{name}-{arm}',b,row['manifest'])
        del enc;gc.collect()
    signals=[]
    for name,arms in report['arms'].items():
        for arm,mode,depth,pooling,short in ARMS:
            if mode!='pretrained':continue
            row=arms[arm];r=arms[f'random-{depth}-{short}'];e=arms[f'embedding-{short}']
            if row['manifest']['report']['admitted'] and all(row[k]['passed']==16 and row[k]['reload_verified']
                    and row[k]['passed']>max(r[k]['passed'],e[k]['passed']) for k in ('clean','shift')):
                signals.append({'domain':name,'arm':arm})
    report['strict_pretrained_signals']=signals;report['elapsed_seconds']=perf_counter()-start
    _write(root/'report.json',report)
    summary={'status':report['status'],'elapsed_seconds':report['elapsed_seconds'],
        'strict_pretrained_signals':signals,'arms':{
          name:{arm:{'training':v['manifest']['report']['training']['passed'],
                    'admission':v['manifest']['report']['holdout']['passed'],
                    'admitted':v['manifest']['report']['admitted'],
                    'clean':v['clean']['passed'],'shift':v['shift']['passed'],
                    'reload_verified':v['clean']['reload_verified'] and v['shift']['reload_verified'],
                    'clean_min_margin':v['clean']['min_signed_margin'],'shift_min_margin':v['shift']['min_signed_margin']}
                for arm,v in variants.items()} for name,variants in report['arms'].items()}}
    print(json.dumps(summary,indent=2));return 0

if __name__=='__main__':raise SystemExit(main())
