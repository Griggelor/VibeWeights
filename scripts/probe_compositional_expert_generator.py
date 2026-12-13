"""Actual synthetic multi-task material generator reference with fresh compositions."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from safetensors.numpy import save_file
import compositional_expert_generator as m

SEEDS=(469,470,471)
MODES=('pairwise','additive','permuted','nearest','zero')
def execute(output):
    output.mkdir(parents=True,exist_ok=False)
    train=m.train_ids();held=m.held_ids()
    m.require(len(train)==21 and len(held)==35 and not set(train)&set(held),'fixed disjoint combinations')
    desc=[m.describe(x) for x in train]
    held_desc=[m.describe(x) for x in held]
    raw={};results=[]
    for seed in SEEDS:
        rng=np.random.default_rng(seed)
        # Unknown synthetic teacher basis, never passed to generator.
        basis=rng.normal(size=(21,64))/3
        # The task weights include hidden pairwise interactions.
        bank=(np.stack([m.features(x,True) for x in desc])@basis).reshape(-1,*m.SHAPE).astype(np.float32)
        meta={'pairwise':m.fit(desc,bank,True),'additive':m.fit(desc,bank,False),
              'permuted':m.fit(desc,np.roll(bank,1,axis=0),True)}
        receipts={k:m.digest(v) for k,v in meta.items()}
        for k,v in meta.items():raw[f'{seed}.generator.{k}']=v
        raw[f'{seed}.train_material']=bank
        generated={}
        for i,d in enumerate(held_desc):
            z=m.descriptor(d)
            near=min(range(len(desc)),key=lambda j:(float(np.abs(z-m.descriptor(desc[j])).sum()),j))
            W={k:m.generate(d,v,k!='additive') for k,v in meta.items()}
            W['nearest']=bank[near].copy();W['zero']=np.zeros(m.SHAPE,np.float32)
            generated[i]=W
            for k,v in W.items():raw[f'{seed}.generated.{i}.{k}']=v
        # Only after all candidate materials are frozen, create held reference
        # weights and fresh independent numeric inputs. No description/teacher
        # available to candidate forward.
        frozen={i:{k:m.digest(v) for k,v in W.items()} for i,W in generated.items()}
        mse={k:[] for k in MODES};rows=[]
        for i,d in enumerate(held_desc):
            target=(m.features(d,True)@basis).reshape(m.SHAPE).astype(np.float32)
            X=rng.normal(size=(32,8)).astype(np.float32);Y=m.forward(target,X)
            raw[f'{seed}.evaluation.{i}.input']=X;raw[f'{seed}.evaluation.{i}.target']=Y
            row={}
            for k,W in generated[i].items():
                error=float(np.mean((m.forward(W,X)-Y).astype(np.float64)**2))
                mse[k].append(error);row[k]=error
                m.require(m.digest(W)==frozen[i][k],'immutable generated expert')
            rows.append(dict(description=d,weight_sha256=frozen[i],mse=row))
        m.require(all(m.digest(v)==receipts[k] for k,v in meta.items()),'immutable meta generator')
        summary={k:float(np.mean(v)) for k,v in mse.items()}
        results.append(dict(seed=seed,meta_state_sha256=receipts,held=rows,mean_mse=summary,
                            pairwise_wins=sum(all(row['mse']['pairwise']<row['mse'][k] for k in MODES if k!='pairwise') for row in rows),
                            gate=max(mse['pairwise'])<1e-10 and all(summary['pairwise']<summary[k] for k in MODES if k!='pairwise')))
    f=output/'raw.safetensors';save_file(dict(sorted(raw.items())),str(f))
    report=dict(contract='dev469-compositional-expert-generator-v1',scope='synthetic bounded text-descriptor meta-fit',
                train_descriptions=desc,held_descriptions=held_desc,seeds=list(SEEDS),modes=list(MODES),results=results,
                raw_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),raw_tensor_hashes={k:m.digest(v) for k,v in sorted(raw.items())},
                meta_fits_per_seed=3,task_specific_optimizer_steps=0,held_target_used_for_generation=False,
                generated_expert_forward_receives_description=False,teacher_during_expert_forward=False,
                synthetic_gate=all(x['gate'] for x in results),real_llm_generator=False,real_new_semantic_competence=False,
                retained_native_training_updates=0,admission=False)
    (output/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n')
    m.require(report['synthetic_gate'],'fixed synthetic gate failed')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();execute(a.output)
